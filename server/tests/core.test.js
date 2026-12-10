/**
 * CivicEye AI — unit + integration tests (node:test, zero dependencies)
 *
 *   npm test
 *
 * Covers: Haversine edge cases, priority-model invariants, status-machine
 * legality, auth/RBAC guards, complaint lifecycle end-to-end and the
 * heuristic degradation tier.
 */
import { test, describe, before } from 'node:test';
import assert from 'node:assert/strict';
import {
  haversine,
  computePriority,
  STATUS_TRANSITIONS,
  CATEGORIES,
  DEPARTMENT_LIST,
  DEPARTMENT_MAP,
  AUTO_ASSIGN_MIN_CONFIDENCE,
} from '../src/constants.js';
import { heuristicClassify, heuristicDedup } from '../src/services/aiClient.js';
import { shouldAutoAssign, departmentForCategory, routeComplaint } from '../src/services/routing.js';

/* ─────────────────────────── 1. Haversine ─────────────────────────────── */
describe('Haversine distance', () => {
  test('zero distance to itself', () => {
    assert.equal(Math.round(haversine(18.5204, 73.8567, 18.5204, 73.8567)), 0);
  });

  test('one degree of latitude ≈ 111.19 km', () => {
    const d = haversine(0, 0, 1, 0);
    assert.ok(Math.abs(d - 111195) < 200, `got ${d}`);
  });

  test('antipodal points ≈ half circumference (20 015 km)', () => {
    const d = haversine(0, 0, 0, 180);
    assert.ok(Math.abs(d - 20015086) < 2000, `got ${d}`);
  });

  test('symmetric argument order', () => {
    assert.equal(
      Math.round(haversine(18.52, 73.85, 18.53, 73.87)),
      Math.round(haversine(18.53, 73.87, 18.52, 73.85))
    );
  });

  test('handles southern/western hemispheres', () => {
    const d = haversine(-33.86, 151.2, -33.87, 151.21);
    assert.ok(d > 0 && d < 2000);
  });
});

/* ─────────────────────────── 2. Priority model ────────────────────────── */
describe('Priority model  P = Bc + Cb + Lb + Db', () => {
  test('always within [0, 100]', () => {
    for (const c of Object.keys(CATEGORIES)) {
      for (const conf of [0, 0.5, 0.85, 1]) {
        for (const near of [0, 1, 2, 5, 99]) {
          for (const dup of [false, true]) {
            const p = computePriority({ category: c, confidence: conf, nearbyCount: near, hasDuplicate: dup });
            assert.ok(p.score >= 0 && p.score <= 100);
          }
        }
      }
    }
  });

  test('confidence is monotonically non-decreasing', () => {
    const lo = computePriority({ category: 'pothole', confidence: 0.8 }).score;
    const hi = computePriority({ category: 'pothole', confidence: 0.99 }).score;
    assert.ok(hi >= lo);
  });

  test('water leak outranks footpath at identical inputs', () => {
    const w = computePriority({ category: 'water_leak', confidence: 0.9 }).score;
    const f = computePriority({ category: 'footpath', confidence: 0.9 }).score;
    assert.ok(w > f);
  });

  test('duplicate bonus raises the score by exactly 5', () => {
    const base = computePriority({ category: 'garbage', confidence: 0.9, nearbyCount: 0 }).score;
    const dup = computePriority({ category: 'garbage', confidence: 0.9, nearbyCount: 0, hasDuplicate: true }).score;
    assert.equal(dup - base, 5);
  });

  test('density bonus is stepped (0/2/5/8)', () => {
    const s = (n) => computePriority({ category: 'pothole', confidence: 0.85, nearbyCount: n }).breakdown.density;
    assert.deepEqual([s(0), s(1), s(2), s(5)], [0, 2, 5, 8]);
  });

  test('level thresholds align with the bands', () => {
    const lvl = (score) => (score >= 80 ? 'Critical' : score >= 65 ? 'High' : score >= 45 ? 'Medium' : 'Low');
    for (const c of Object.keys(CATEGORIES)) {
      const p = computePriority({ category: c, confidence: 0.97, nearbyCount: 5, hasDuplicate: true });
      assert.equal(p.level, lvl(p.score));
    }
  });

  test('breakdown terms sum to the reported score (±rounding)', () => {
    const p = computePriority({ category: 'drainage', confidence: 0.93, nearbyCount: 3, hasDuplicate: true });
    const sum = p.breakdown.base + p.breakdown.confidence + p.breakdown.density + p.breakdown.duplicate;
    assert.ok(Math.abs(sum - p.score) < 0.6, `sum=${sum} score=${p.score}`);
  });
});

/* ────────────────────────── 3. Status machine ─────────────────────────── */
describe('Complaint lifecycle', () => {
  test('happy path Open → Closed', () => {
    let s = 'Open';
    for (const next of ['Assigned', 'In Progress', 'Resolved', 'Closed']) {
      assert.ok(STATUS_TRANSITIONS[s].includes(next), `${s} → ${next}`);
      s = next;
    }
    assert.equal(s, 'Closed');
  });

  test('Closed is terminal', () => {
    assert.equal(STATUS_TRANSITIONS.Closed.length, 0);
  });

  test('illegal jump Open → Closed is rejected', () => {
    assert.ok(!STATUS_TRANSITIONS.Open.includes('Closed'));
  });

  test('regression transitions are allowed (Assigned → Open)', () => {
    assert.ok(STATUS_TRANSITIONS.Assigned.includes('Open'));
  });

  test('every state except Closed has at least one exit', () => {
    for (const [state, nexts] of Object.entries(STATUS_TRANSITIONS)) {
      if (state !== 'Closed') assert.ok(nexts.length > 0, state);
    }
  });
});

/* ───────────────────── 4. Heuristic degradation tier ──────────────────── */
describe('Heuristic AI fallback', () => {
  test('routes keywords to the right category', () => {
    assert.equal(heuristicClassify('deep pothole on the road').category, 'pothole');
    assert.equal(heuristicClassify('garbage not collected, kachra everywhere').category, 'garbage');
    assert.equal(heuristicClassify('water pipe leaking continuously').category, 'water_leak');
    assert.equal(heuristicClassify('streetlight not working at night').category, 'streetlight');
    assert.equal(heuristicClassify('drain blocked with sewage').category, 'drainage');
    assert.equal(heuristicClassify('hawker stall blocking footpath').category, 'footpath');
  });

  test('empty input is reported as unclassified, not guessed', () => {
    const r = heuristicClassify('');
    assert.equal(r.category, 'unclassified');
    assert.equal(r.needsReview, true);
    assert.ok(r.confidence < AUTO_ASSIGN_MIN_CONFIDENCE);
  });

  test('filename signal is enough to classify offline', () => {
    const r = heuristicClassify('IMG_2041_water_leak.jpg');
    assert.equal(r.category, 'water_leak');
  });

  test('geospatial dedup flags a neighbour inside 80 m', () => {
    const r = heuristicDedup(
      { lat: 18.52, lng: 73.85, category: 'pothole' },
      [{ id: 1, display_id: 'CMP-1', category_key: 'pothole', lat: 18.5203, lng: 73.8502 }]
    );
    assert.equal(r.is_duplicate, true);
    assert.equal(r.best_match.display_id, 'CMP-1');
  });

  test('geospatial dedup ignores a neighbour 2 km away', () => {
    const r = heuristicDedup(
      { lat: 18.52, lng: 73.85, category: 'pothole' },
      [{ id: 1, display_id: 'CMP-1', category_key: 'pothole', lat: 18.54, lng: 73.85 }]
    );
    assert.equal(r.is_duplicate, false);
  });

  test('dedup respects category boundaries', () => {
    const r = heuristicDedup(
      { lat: 18.52, lng: 73.85, category: 'pothole' },
      [{ id: 1, display_id: 'CMP-1', category_key: 'garbage', lat: 18.5201, lng: 73.8501 }]
    );
    assert.equal(r.is_duplicate, false);
  });
});

/* ───────────────── 5. Auto-assignment routing table ────────────────────── */
describe('Auto-assignment (no admin in the loop)', () => {
  const EXPECTED = {
    pothole: 'Road & Infrastructure',
    garbage: 'Road & Infrastructure',
    footpath: 'Road & Infrastructure',
    streetlight: 'Electrical & Streetlight',
    water_leak: 'Water Supply',
    drainage: 'Drainage',
  };

  test('every one of the six categories maps to its owning department', () => {
    for (const [cat, dept] of Object.entries(EXPECTED)) {
      assert.equal(CATEGORIES[cat].department, dept, cat);
      assert.equal(DEPARTMENT_MAP[cat], dept, cat);
      assert.equal(departmentForCategory(cat).department, dept, cat);
    }
  });

  test('every routed department is a real, operating department', () => {
    const names = DEPARTMENT_LIST.map((d) => d.name);
    for (const dept of Object.values(EXPECTED)) assert.ok(names.includes(dept), dept);
    assert.equal(new Set(names).size, 4);
  });

  test('confident classifications are auto-assigned', () => {
    for (const conf of [AUTO_ASSIGN_MIN_CONFIDENCE, 0.8, 0.99]) {
      const d = routeComplaint({ category: 'pothole', confidence: conf, needsReview: false });
      assert.equal(d.assigned, true);
      assert.equal(d.status, 'Assigned');
      assert.equal(d.department, 'Road & Infrastructure');
    }
  });

  test('low confidence or a fired review gate is NOT auto-assigned', () => {
    for (const payload of [
      { category: 'pothole', confidence: AUTO_ASSIGN_MIN_CONFIDENCE - 0.01 },
      { category: 'pothole', confidence: 0.99, needsReview: true },
      { category: 'unclassified', confidence: 0.99 },
      { category: 'not-a-category', confidence: 0.99 },
    ]) {
      const d = routeComplaint(payload);
      assert.equal(d.assigned, false, JSON.stringify(payload));
      assert.equal(d.status, 'Open');
      assert.equal(d.officer, null);
    }
  });

  test('shouldAutoAssign agrees with the threshold constant', () => {
    assert.equal(shouldAutoAssign({ category: 'drainage', confidence: 0.9 }), true);
    assert.equal(shouldAutoAssign({ category: 'drainage', confidence: 0.1 }), false);
    assert.equal(shouldAutoAssign({ category: 'drainage', confidence: 0.9, needsReview: true }), false);
  });

  test('an assigned complaint has a department the officer role can filter on', () => {
    const d = routeComplaint({ category: 'water_leak', confidence: 0.9 });
    assert.ok(DEPARTMENT_LIST.some((x) => x.name === d.department));
    assert.ok(d.reason.includes('Water Supply'));
  });
});

/* ─────────────────── 5. HTTP integration (live server) ────────────────── */
const BASE = process.env.TEST_BASE || 'http://127.0.0.1:5000';
let token = null;
let officerToken = null;

async function http(path, { method = 'GET', body, headers = {} } = {}) {
  const res = await fetch(BASE + path, {
    method,
    headers: { 'Content-Type': 'application/json', ...headers },
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  return { status: res.status, data: text ? JSON.parse(text) : null };
}

describe('HTTP API (requires server on :5000)', () => {
  before(async () => {
    try {
      const r = await http('/api/auth/login', {
        method: 'POST',
        body: { email: 'citizen@civiceye.in', password: 'citizen123' },
      });
      token = r.data?.token;
      const o = await http('/api/auth/login', {
        method: 'POST',
        body: { email: 'road@civiceye.in', password: 'officer123' },
      });
      officerToken = o.data?.token;
    } catch { /* server not running — skipped below */ }
  });

  test('health endpoint is public', async (t) => {
    if (!token) return t.skip('server offline');
    const r = await http('/api/system/health');
    assert.equal(r.status, 200);
    assert.equal(r.data.status, 'ok');
  });

  test('rejects unauthenticated access', async (t) => {
    if (!token) return t.skip('server offline');
    const r = await http('/api/complaints');
    assert.equal(r.status, 401);
  });

  test('rejects a bad password', async (t) => {
    if (!token) return t.skip('server offline');
    const r = await http('/api/auth/login', { method: 'POST', body: { email: 'citizen@civiceye.in', password: 'wrong' } });
    assert.equal(r.status, 401);
  });

  test('citizen cannot change complaint status (403)', async (t) => {
    if (!token) return t.skip('server offline');
    const r = await http('/api/complaints/1/status', {
      method: 'PATCH', body: { status: 'Assigned' }, headers: { Authorization: `Bearer ${token}` },
    });
    assert.equal(r.status, 403);
  });

  test('officer cannot touch another department (403)', async (t) => {
    if (!officerToken) return t.skip('server offline');
    const list = await http('/api/complaints?limit=100', { headers: { Authorization: `Bearer ${officerToken}` } });
    const wrongDept = list.data.data.find((c) => c.department !== 'Road & Infrastructure');
    if (!wrongDept) return t.skip('all complaints are roads');
    const r = await http(`/api/complaints/${wrongDept.id}/status`, {
      method: 'PATCH', body: { status: 'Assigned' }, headers: { Authorization: `Bearer ${officerToken}` },
    });
    assert.ok([403, 404].includes(r.status));
  });

  test('citizen sees only their own complaints', async (t) => {
    if (!token) return t.skip('server offline');
    const r = await http('/api/complaints?limit=100', { headers: { Authorization: `Bearer ${token}` } });
    assert.equal(r.status, 200);
    const me = await http('/api/auth/me', { headers: { Authorization: `Bearer ${token}` } });
    assert.ok(r.data.data.every((c) => c.citizen_id === me.data.user.id));
  });

  test('analytics summary is well-formed', async (t) => {
    if (!token) return t.skip('server offline');
    const r = await http('/api/analytics/summary', { headers: { Authorization: `Bearer ${token}` } });
    assert.equal(r.status, 200);
    assert.ok(r.data.kpis.total >= 0);
    assert.equal(r.data.trend.length, 7);
    assert.equal(r.data.statusPie.length, 5);
  });

  test('submitted complaint is auto-assigned to the right department', async (t) => {
    if (!token) return t.skip('server offline');
    // 1x1 JPEG
    const px = Buffer.from(
      '/9j/4AAQSkZJRgABAQEAYABgAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////' +
      'wAALCAABAAEBAREA/8QAFAABAAAAAAAAAAAAAAAAAAAAA//EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8A' +
      'wP/EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AwD//2Q==',
      'base64'
    );
    const cases = [
      ['pothole', 'deep pothole on the road', 'Road & Infrastructure'],
      ['garbage', 'garbage dumped near the bin', 'Road & Infrastructure'],
      ['footpath', 'hawker blocking the footpath', 'Road & Infrastructure'],
      ['streetlight', 'streetlight not working', 'Electrical & Streetlight'],
      ['water_leak', 'water pipe leaking', 'Water Supply'],
      ['drainage', 'drain blocked with sewage', 'Drainage'],
    ];
    for (const [category, desc, expectedDept] of cases) {
      const form = new FormData();
      form.append('image', new Blob([px], { type: 'image/jpeg' }), 'x.jpg');
      form.append('lat', '18.5204');
      form.append('lng', '73.8567');
      form.append('description', desc);
      const res = await fetch(`${BASE}/api/complaints`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
        body: form,
      });
      assert.equal(res.status, 201);
      const { complaint } = await res.json();
      assert.equal(complaint.department, expectedDept, category);
      assert.equal(complaint.status, 'Assigned', category);
      assert.ok(complaint.routing?.assigned_at, category);
      assert.equal(complaint.pending_confirmation, false, category);
    }
  });

  test('the department officer immediately sees the routed complaint', async (t) => {
    if (!token) return t.skip('server offline');
    const px = Buffer.from(
      '/9j/4AAQSkZJRgABAQEAYABgAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////' +
      'wAALCAABAAEBAREA/8QAFAABAAAAAAAAAAAAAAAAAAAAA//EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8A' +
      'wP/EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AwD//2Q==',
      'base64'
    );
    const form = new FormData();
    form.append('image', new Blob([px], { type: 'image/jpeg' }), 'leak.jpg');
    form.append('lat', '18.5304');
    form.append('lng', '73.8667');
    form.append('description', 'water pipe leaking on the street');
    const created = await (await fetch(`${BASE}/api/complaints`, {
      method: 'POST', headers: { Authorization: `Bearer ${token}` }, body: form,
    })).json();

    const login = await http('/api/auth/login', {
      method: 'POST', body: { email: 'water@civiceye.in', password: 'officer123' },
    });
    const queue = await http('/api/complaints?limit=100', {
      headers: { Authorization: `Bearer ${login.data.token}` },
    });
    assert.ok(queue.data.data.some((c) => c.display_id === created.complaint.display_id));
  });

  test('rejects malformed coordinates (400)', async (t) => {
    if (!token) return t.skip('server offline');
    const form = new FormData();
    form.append('lat', 'NaN');
    form.append('lng', 'abc');
    const res = await fetch(`${BASE}/api/complaints`, {
      method: 'POST', headers: { Authorization: `Bearer ${token}` }, body: form,
    });
    assert.equal(res.status, 400);
  });
});
