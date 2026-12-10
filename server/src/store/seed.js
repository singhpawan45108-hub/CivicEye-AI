/**
 * Deterministic demo seeding — Pune (Pimpri-Chinchwad / PMC) coordinates.
 * Users, complaints across all six categories & statuses, status history,
 * duplicates and notifications so every dashboard looks real on first boot.
 *
 *   npm run seed        (from repo root)
 */
import bcrypt from 'bcryptjs';
import { db } from './db.js';
import { CATEGORIES, computePriority } from '../constants.js';
import { resetDisplayIds } from '../utils/id.js';

const PUNE = { lat: 18.5204, lng: 73.8567 };
const WARDS = ['Ward 12 – Kothrud', 'Ward 08 – Shivajinagar', 'Ward 21 – Hadapsar', 'Ward 05 – Pimpri', 'Ward 17 – Viman Nagar'];
const ROADS = [
  'Karve Road', 'FC Road', 'JM Road', 'Baner Road', 'Sinhagad Road', 'MG Road',
  'Old Mumbai-Pune Highway', 'Paud Road', 'Nagar Road', 'Satara Road',
];

const rnd = mulberry32(20260701);
function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const pick = (arr) => arr[Math.floor(rnd() * arr.length)];
const jitter = (v, m = 0.02) => v + (rnd() - 0.5) * 2 * m;

const DESCRIPTIONS = {
  pothole: [
    'Deep pothole near the bus stop, two-wheelers skidding every morning.',
    'Large crater on the left lane after the flyover; water collects inside.',
    'Road surface completely broken for ~10 m stretch, car rim damaged.',
  ],
  garbage: [
    'Garbage dumped beside the compound wall; not cleared for four days.',
    'Overflowing community bin, stray dogs scattering waste on the road.',
    'Construction debris and plastic mixed on the footpath corner.',
  ],
  water_leak: [
    'Pipeline leaking continuously since yesterday, drinking water wasted.',
    'Valve broken and water gushing on the road, road surface eroding.',
    'Small leak near the meter box; wall damp and algae forming.',
  ],
  streetlight: [
    'Streetlight not working for a week, whole lane dark after 7 pm.',
    'Pole tilted after the storm, lamp hanging loose over the road.',
    'Lamp flickers all night and is now fully dead.',
  ],
  drainage: [
    'Drain blocked with silt, sewage backing up into the footpath.',
    'Storm drain choked with plastic; road floods after every shower.',
    'Open nala overflow near the market entrance, very strong smell.',
  ],
  footpath: [
    'Vendors have occupied the entire footpath, pedestrians walk on the road.',
    'Shop extension blocking the walkway, school children affected.',
    'Two-wheelers parked across the pavement, no space for wheelchairs.',
  ],
};

export function seed({ reset = true } = {}) {
  if (reset) {
    for (const name of ['users', 'complaints', 'status_history', 'notifications', 'feedback', 'audit_log']) {
      db.tables[name] = Object.getPrototypeOf(db.tables[name]).constructor === Object ? db.tables[name] : db.tables[name];
    }
    db.restore && null;
    // hard reset
    for (const name of Object.keys(db.tables)) {
      const t = db.tables[name];
      t.rows.clear();
      t.seq = 0;
      for (const m of t.indexes.values()) m.clear();
      for (const s of t.uniqueSets.values()) s.clear();
    }
    resetDisplayIds();
  }

  const hash = (p) => bcrypt.hashSync(p, 10);
  const users = db.table('users');

  const citizen = users.insert({
    name: 'Mazin Ansari', email: 'citizen@civiceye.in', password_hash: hash('citizen123'),
    role: 'citizen', department: null, ward: WARDS[0], phone: '+91 98220 11001',
    created_at: iso(-60),
  });
  const citizen2 = users.insert({
    name: 'Sneha Deshpande', email: 'sneha@civiceye.in', password_hash: hash('citizen123'),
    role: 'citizen', department: null, ward: WARDS[2], phone: '+91 98220 11002',
    created_at: iso(-45),
  });
  // One officer per operating department — the same four departments the
  // routing table targets, so every seeded ticket has a real owner.
  const officerDefs = [
    ['Rahul Jadhav', 'road@civiceye.in', 'Road & Infrastructure'],
    ['Vikram Pawar', 'electrical@civiceye.in', 'Electrical & Streetlight'],
    ['Anjali More', 'water@civiceye.in', 'Water Supply'],
    ['Sandeep Gaikwad', 'drainage@civiceye.in', 'Drainage'],
  ];
  const officers = officerDefs.map(([name, email, department]) =>
    users.insert({
      name, email, password_hash: hash('officer123'), role: 'officer',
      department, ward: WARDS[1], phone: '+91 98220 2' + String(users.seq).padStart(4, '0'),
      created_at: iso(-60),
    })
  );
  users.insert({
    name: 'Dr. Vitthal Gutte', email: 'admin@civiceye.in', password_hash: hash('admin123'),
    role: 'admin', department: null, ward: null, phone: '+91 98220 30001', created_at: iso(-90),
  });

  const complaints = db.table('complaints');
  const history = db.table('status_history');
  const notes = db.table('notifications');
  const cats = Object.keys(CATEGORIES);

  let counter = 0;
  const N = 46;
  for (let i = 0; i < N; i++) {
    const pendingRow = i >= N - 2;
    const categoryKey = cats[i % cats.length];
    const department = pendingRow ? 'Central Grievance Cell' : CATEGORIES[categoryKey].department;
    const officer = officers.find((o) => o.department === department);
    const createdDaysAgo = 0.15 + rnd() * 11;
    const createdAt = iso(-createdDaysAgo * 24);
    // The two pending rows get a genuinely low score so the admin/report data
    // shows the review gate working, not just asserted.
    const confidence = i >= N - 2 ? 0.21 + (i - (N - 2)) * 0.04 : 0.72 + rnd() * 0.27;
    const nearby = Math.floor(rnd() * 6);
    const isDup = i % 9 === 4;
    const pr = computePriority({ category: categoryKey, confidence, nearbyCount: nearby, hasDuplicate: isDup });

    // Everything routed with confidence is born 'Assigned' — that is the whole
    // point of auto-assignment. The last two rows stay 'Open' to demo the
    // citizen-confirmation path (AI unsure → citizen picks the category).
    const pendingConfirmation = i >= N - 2;
    let status = 'Assigned';
    const r = rnd();
    if (!pendingConfirmation) {
      if (r < 0.28) status = 'Assigned';
      else if (r < 0.52) status = 'In Progress';
      else if (r < 0.9) status = 'Resolved';
      else status = 'Closed';
    } else {
      status = 'Open';
    }

    // ~35% of closed tickets resolve today (produces a live "resolved today" KPI)
    const resolvedAt = ['Resolved', 'Closed'].includes(status)
      ? rnd() < 0.35
        ? iso(-rnd() * 9)
        : iso(-Math.max(0.05, createdDaysAgo - (0.2 + rnd() * 2)) * 24)
      : null;

    const ward = pick(WARDS);
    const road = pick(ROADS);
    const row = complaints.insert({
      display_id: `CMP-${new Date().getFullYear()}-${String(++counter).padStart(3, '0')}`,
      citizen_id: i % 4 === 1 ? citizen2.id : citizen.id,
      citizen_name: i % 4 === 1 ? citizen2.name : citizen.name,
      category_key: categoryKey,
      department,
      confidence: Math.round(confidence * 1000) / 1000,
      ai_source: 'seed',
      ai_tier: 'L1-live-clip',
      ai_latency_ms: Math.round(260 + rnd() * 900),
      ai_ranking: buildRanking(categoryKey, confidence),
      needs_review: pendingConfirmation,
      confusable_pair: pendingConfirmation ? ['pothole', 'drainage'] : null,
      priority_score: pr.score,
      priority_level: pr.level,
      priority_breakdown: pr.breakdown,
      description: pick(DESCRIPTIONS[categoryKey]),
      lat: jitter(PUNE.lat),
      lng: jitter(PUNE.lng, 0.03),
      address: `${Math.floor(rnd() * 200) + 1}, ${road}, Pune`,
      ward,
      image_url: null,
      status,
      is_duplicate: isDup,
      duplicate_of: isDup ? `CMP-${new Date().getFullYear()}-${String(Math.max(1, counter - 3)).padStart(3, '0')}` : null,
      duplicate_count: i % 7 === 2 ? 2 : 0,
      assigned_officer: pendingConfirmation ? null : officer.id,
      officer_name: pendingConfirmation ? null : officer.name,
      routing: {
        assigned_at: pendingConfirmation ? null : createdAt,
        department,
        reason: pendingConfirmation
          ? 'Low confidence — citizen confirmation required before routing'
          : `Auto-assigned to ${department} · ${officer.name} (${Math.round(confidence * 100)}% confidence)`,
        confirmed_by_citizen: false,
      },
      pending_confirmation: pendingConfirmation,
      resolved_at: resolvedAt,
      feedback_rating: status === 'Closed' ? 4 : null,
      created_at: createdAt,
      updated_at: resolvedAt || createdAt,
    });

    history.insert({
      complaint_id: row.id,
      from_status: null,
      to_status: status === 'Open' ? 'Open' : 'Assigned',
      remark: pendingConfirmation
        ? 'AI confidence below threshold — waiting for citizen to confirm the category'
        : `Auto-assigned to ${department} by CivicEye AI (${Math.round(confidence * 100)}% confidence)`,
      actor_id: pendingConfirmation ? row.citizen_id : 0,
      created_at: createdAt,
    });
    if (['In Progress', 'Resolved', 'Closed'].includes(status)) {
      history.insert({
        complaint_id: row.id, from_status: 'Assigned', to_status: 'In Progress',
        remark: 'Site inspection completed, work order raised', actor_id: officer.id,
        created_at: iso(-createdDaysAgo * 24 + 20),
      });
    }
    if (['Resolved', 'Closed'].includes(status)) {
      history.insert({
        complaint_id: row.id, from_status: 'In Progress', to_status: 'Resolved',
        remark: 'Work completed and verified on site', actor_id: officer.id,
        created_at: resolvedAt || iso(-1),
      });
    }
    if (status === 'Closed') {
      history.insert({
        complaint_id: row.id, from_status: 'Resolved', to_status: 'Closed',
        remark: 'Citizen confirmed resolution', actor_id: row.citizen_id, created_at: resolvedAt,
      });
    }

    if (i < 8) {
      notes.insert({
        user_id: row.citizen_id, type: 'status_update', title: `${row.display_id} → ${status}`,
        body: 'Your complaint was updated.', meta: { complaint_id: row.id }, read: i < 4, created_at: createdAt,
      });
    }
  }

  db.persist();
  return {
    users: users.count(), complaints: complaints.count(),
    history: history.count(), notifications: notes.count(),
  };
}

/** Confidence-shaped category ranking for seeded rows (rest sums to 1−conf). */
function buildRanking(categoryKey, confidence) {
  const others = Object.keys(CATEGORIES).filter((k) => k !== categoryKey).slice(0, 2);
  const rest = 1 - confidence;
  const w = [0.62, 0.38];
  return [
    { category: categoryKey, confidence: Math.round(confidence * 1000) / 1000 },
    ...others.map((k, i) => ({ category: k, confidence: Math.round(rest * w[i] * 1000) / 1000 })),
  ];
}

function iso(offsetHours) {
  return new Date(Date.now() + offsetHours * 3600_000).toISOString();
}

export const SEED_ACCOUNTS = [
  { role: 'Citizen', email: 'citizen@civiceye.in', password: 'citizen123' },
  { role: 'Officer · Road & Infrastructure', email: 'road@civiceye.in', password: 'officer123' },
  { role: 'Officer · Electrical & Streetlight', email: 'electrical@civiceye.in', password: 'officer123' },
  { role: 'Officer · Water Supply', email: 'water@civiceye.in', password: 'officer123' },
  { role: 'Officer · Drainage', email: 'drainage@civiceye.in', password: 'officer123' },
  { role: 'Administrator', email: 'admin@civiceye.in', password: 'admin123' },
];

if (import.meta.url === `file://${process.argv[1]}`) {
  const stats = seed();
  console.log('Seeded CivicEye demo data:', stats);
  console.table(SEED_ACCOUNTS);
}
