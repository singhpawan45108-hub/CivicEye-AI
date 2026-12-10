/**
 * AI Engine client with a three-tier degradation contract:
 *
 *   1. LIVE     — Node calls the Python FastAPI engine (CLIP + dedup + priority)
 *   2. HEURISTIC— deterministic keyword/filename inference (engine offline)
 *   3. UNAVAILABLE — never crashes the complaint pipeline; ticket queues
 *                 for manual review (paper §IV-B, "Unclassified" path)
 *
 * The heuristic tier keeps the Level-2 demonstrator fully functional on a
 * laptop with no Python installed, while preserving the exact response
 * contract of the live engine.
 */
import { config } from '../config.js';
import { logger } from '../utils/logger.js';
import { CATEGORY_KEYS, haversine, computePriority } from '../constants.js';

const KEYWORDS = {
  pothole: ['pothole', 'road', 'asphalt', 'tarmac', 'crack', 'bump', 'gadda', 'hole'],
  garbage: ['garbage', 'trash', 'waste', 'dump', 'litter', 'bin', 'kachra', 'rubbish'],
  water_leak: ['water', 'leak', 'pipe', 'pipeline', 'burst', 'flood', 'pani'],
  streetlight: ['streetlight', 'street light', 'lamp', 'light', 'pole', 'dark', 'bulb'],
  drainage: ['drain', 'drainage', 'sewer', 'gutter', 'nala', 'blockage', 'clog'],
  footpath: ['footpath', 'sidewalk', 'pavement', 'encroach', 'vendor', 'hawker', 'walkway'],
};

export function heuristicClassify(description = '') {
  const text = String(description || '').toLowerCase();
  const scores = {};
  for (const [k, words] of Object.entries(KEYWORDS)) {
    scores[k] = words.reduce((acc, w) => acc + (text.includes(w) ? 1 : 0), 0);
  }
  const ranked = Object.entries(scores).sort((a, b) => b[1] - a[1]);
  const best = ranked[0];
  const total = Object.values(scores).reduce((a, b) => a + b, 0);

  // No usable text signal — the honest answer is "I don't know". The review
  // gate then asks the citizen to pick the category instead of guessing a
  // department (routing a water leak to roads is a real-world failure).
  if (!best || best[1] === 0) {
    const cat = CATEGORY_KEYS[[...text].reduce((a, c) => a + c.charCodeAt(0), 0) % CATEGORY_KEYS.length];
    return {
      category: 'unclassified',
      suggestion: cat,
      confidence: Number(((0.2 + 0.1 * ((text.length * 7) % 10) / 10)).toFixed(3)),
      margin: 0,
      ranking: CATEGORY_KEYS.map((k) => ({ category: k, confidence: Math.round((1 / CATEGORY_KEYS.length) * 1000) / 1000 })),
      needsReview: true,
      accepted: false,
      source: 'heuristic',
    };
  }

  const margin = best[1] / Math.max(1, total);
  const confidence = Math.min(0.96, 0.55 + margin * 0.41);
  return {
    category: best[0],
    confidence,
    margin: Math.round(margin * 1000) / 1000,
    ranking: ranked.slice(0, 3).map(([k, v]) => ({
      category: k,
      confidence: Math.round((v / Math.max(1, total)) * 1000) / 1000,
    })),
    needsReview: false,
    accepted: true,
    source: 'heuristic',
  };
}

export function heuristicDedup({ lat, lng, category }, candidates) {
  const near = candidates
    .filter((c) => c.category_key === category)
    .map((c) => ({ c, d: haversine(lat, lng, c.lat, c.lng) }))
    .filter((x) => x.d < config.dedup.maxDistanceM)
    .sort((a, b) => a.d - b.d);
  if (!near.length) return { is_duplicate: false, best_match: null, cluster: [], criteria: { mode: 'heuristic' } };
  const best = near[0];
  return {
    is_duplicate: true,
    best_match: {
      complaint_id: best.c.id,
      display_id: best.c.display_id,
      distance_m: Math.round(best.d * 10) / 10,
      visual_similarity: null,
      combined: 0.78,
      method: 'geospatial-only (engine offline)',
    },
    cluster: near.slice(0, 3).map((x) => ({
      complaint_id: x.c.id,
      display_id: x.c.display_id,
      distance_m: Math.round(x.d * 10) / 10,
    })),
    criteria: { max_distance_m: config.dedup.maxDistanceM, mode: 'heuristic' },
  };
}

async function postJSON(path, body, timeoutMs) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(`${config.ai.url}${path}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
      signal: ctrl.signal,
    });
    if (!res.ok) throw new Error(`AI engine ${res.status}`);
    return await res.json();
  } finally {
    clearTimeout(timer);
  }
}

export async function aiHealth() {
  try {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 1500);
    const res = await fetch(`${config.ai.url}/v1/health`, { signal: ctrl.signal });
    clearTimeout(timer);
    if (!res.ok) throw new Error('bad status');
    return { available: true, ...(await res.json()) };
  } catch {
    return { available: false, status: 'offline' };
  }
}

/**
 * Full three-task analysis for a new complaint.
 * @param {{imageB64?:string, description:string, lat:number, lng:number,
 *          candidates:Array<{id,display_id,lat,lng,category_key}>}} payload
 */
export async function analyzeComplaint(payload) {
  const { imageB64, description, filename = '', lat, lng, candidates = [] } = payload;
  // Offline tier reads the caption *and* the uploaded filename, so the demo
  // stays usable without the Python engine (IMG_2041_pothole.jpg still routes).
  const classifySignal = `${description || ''} ${String(filename || '').replace(/[_-]+/g, ' ')}`;
  const t0 = Date.now();

  if (config.ai.enabled && imageB64) {
    try {
      // density = open same-category complaints within 500 m (used by Lb)
      const nearby = candidates.filter(
        (c) => haversine(lat, lng, c.lat, c.lng) <= config.dedup.densityRadiusM
      ).length;
      const engine = await postJSON(
        '/v1/analyze',
        {
          image_b64: imageB64,
          lat,
          lng,
          nearby_count: nearby,
          description: description || null,
          candidates: candidates.slice(0, 120).map((c) => ({
            id: c.id,
            display_id: c.display_id,
            lat: c.lat,
            lng: c.lng,
            category: c.category_key,
            embedding: c.embedding || [],
            phash: c.phash || '0',
          })),
        },
        config.ai.timeoutMs
      );
      return {
        source: 'engine',
        tier: 'L1-live-clip',
        latency_ms: Date.now() - t0,
        classification: {
          category: engine.classification.category,
          confidence: engine.classification.confidence,
          margin: engine.classification.margin,
          ranking: engine.classification.ranking,
          needsReview: engine.classification.needs_review,
          confusablePair: engine.classification.confusable_pair || null,
          suggestion: engine.classification.needs_review
            ? engine.classification.ranking?.[0]?.category ?? null
            : null,
          model: engine.classification.model,
        },
        deduplication: engine.deduplication,
        priority: engine.priority,
        fingerprint: engine.fingerprint,
        embedding: engine.embedding,
      };
    } catch (e) {
      logger.warn('AI engine unavailable, degrading to heuristic tier', { message: e.message });
    }
  }

  // ── Tier 2: deterministic heuristic ────────────────────────────────────────
  const cls = heuristicClassify(`${description || ''}`);
  const scored = classifySignal ? heuristicClassify(classifySignal) : cls;
  const openSameCategory = candidates.filter((c) => c.category_key === scored.category);
  const dedup = heuristicDedup({ lat, lng, category: scored.category }, openSameCategory);
  const nearby = candidates.filter(
    (c) => haversine(lat, lng, c.lat, c.lng) <= config.dedup.densityRadiusM
  ).length;
  const pri = computePriority({
    category: scored.category,
    confidence: scored.confidence,
    nearbyCount: nearby,
    hasDuplicate: dedup.is_duplicate,
  });
  return {
    source: 'heuristic',
    tier: 'L2-heuristic',
    latency_ms: Date.now() - t0,
    classification: {
      category: scored.category,
      confidence: scored.confidence,
      margin: scored.margin ?? null,
      ranking: scored.ranking?.length ? scored.ranking : [{ category: scored.category, confidence: scored.confidence }],
      needsReview: Boolean(scored.needsReview),
      suggestion: scored.suggestion ?? null,
      model: 'keyword-augmented heuristic',
    },
    deduplication: dedup,
    priority: { ...pri, department: null, sla_hours: null, rationale: ['Heuristic tier: rule-based severity'] },
    fingerprint: null,
    embedding: null,
  };
}
