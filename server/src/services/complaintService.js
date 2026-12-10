/**
 * Complaint domain service — lifecycle, auto-routing, prioritisation, SLA.
 *
 * Flow (no admin in the loop):
 *
 *   citizen photo ──▶ AI analysis ──▶ routeComplaint()
 *                                        │
 *                       confident ───────┴─────── unsure
 *                           │                       │
 *                    status 'Assigned'        status 'Open'
 *                    officer + dept room       citizen confirms category
 *                           │                       │
 *                           └──────▶ officer works ─┘
 *                                      │
 *                        In Progress → Resolved → Closed
 *
 * Every mutation writes a status_history row (audit trail) and fans out a
 * Socket.IO event to the citizen, the department room and the admins room.
 */
import { db } from '../store/db.js';
import {
  CATEGORIES,
  CATEGORY_KEYS,
  FALLBACK_DEPARTMENT,
  PRIORITY_BANDS,
  STATUS_TRANSITIONS,
  computePriority,
  haversine,
} from '../constants.js';
import { HttpError } from '../utils/errors.js';
import { nextDisplayId } from '../utils/id.js';
import { analyzeComplaint } from './aiClient.js';
import { routeComplaint } from './routing.js';
import { notify } from './notifier.js';
import { logger } from '../utils/logger.js';

const complaints = () => db.table('complaints');
const history = () => db.table('status_history');

/** Strip heavy vectors before sending to clients. */
export function toPublic(c) {
  if (!c) return null;
  const { embedding, ...rest } = c;
  return {
    ...rest,
    category: CATEGORIES[c.category_key]?.label ?? c.category ?? 'Unclassified',
    department: CATEGORIES[c.category_key]?.department ?? c.department,
    sla_due_at: slaDueAt(c),
    sla_breached: isBreached(c),
  };
}

function slaDueAt(c) {
  const band = PRIORITY_BANDS.find((b) => b.level === c.priority_level) ?? PRIORITY_BANDS.at(-1);
  const sla = CATEGORIES[c.category_key]?.slaHours?.[c.priority_level?.toLowerCase()] ?? band.slaFallback;
  return new Date(new Date(c.created_at).getTime() + sla * 3600_000).toISOString();
}

function isBreached(c) {
  if (['Resolved', 'Closed'].includes(c.status)) return false;
  return Date.now() > new Date(slaDueAt(c)).getTime();
}

/** Which complaints may this user see? citizen → own, officer → own dept, admin → all. */
export function canSee(user, row) {
  if (user.role === 'admin') return true;
  if (user.role === 'officer') return row.department === user.department;
  return row.citizen_id === user.id;
}

export function listComplaints(user, query = {}) {
  const where = {};
  if (user.role === 'citizen') where.citizen_id = user.id;
  if (user.role === 'officer') where.department = user.department;
  if (query.status) where.status = query.status;
  if (query.category) where.category_key = query.category;
  if (query.priority) where.priority_level = query.priority;
  if (query.department && user.role === 'admin') where.department = query.department;

  let rows = complaints().find(where, { sort: 'created_at', dir: 'desc' });
  if (query.assigned === 'me') rows = rows.filter((r) => r.assigned_officer === user.id);
  if (query.pending === 'true') rows = rows.filter((r) => r.pending_confirmation);
  if (query.q) {
    const q = query.q.toLowerCase();
    rows = rows.filter(
      (r) =>
        (r.display_id || '').toLowerCase().includes(q) ||
        (r.description || '').toLowerCase().includes(q) ||
        (r.address || '').toLowerCase().includes(q)
    );
  }
  if (query.ward) rows = rows.filter((r) => r.ward === query.ward);
  if (query.duplicatesOnly === 'true') rows = rows.filter((r) => r.is_duplicate);

  const page = Math.max(1, Number(query.page) || 1);
  const limit = Math.min(100, Number(query.limit) || 50);
  const total = rows.length;
  const data = rows.slice((page - 1) * limit, page * limit).map(toPublic);
  return { data, page, limit, total, pages: Math.ceil(total / limit) || 1 };
}

export function getComplaint(user, idOrDisplay) {
  const table = complaints();
  const row = table.findById(idOrDisplay) ?? table.findOne({ display_id: String(idOrDisplay) });
  if (!row) throw HttpError.notFound('Complaint not found');
  if (!canSee(user, row)) {
    throw HttpError.forbidden(
      user.role === 'officer' ? 'Complaint belongs to another department' : 'You can only view your own complaints'
    );
  }
  const timeline = history()
    .find({ complaint_id: row.id }, { sort: 'created_at' })
    .map((h) => ({
      ...h,
      actor: db.table('users').findById(h.actor_id)?.name ?? 'System',
    }));
  return { ...toPublic(row), timeline };
}

/* ────────────────────────────── creation ─────────────────────────────── */

/**
 * Persist a complaint and apply the routing decision in one step.
 * Shared by the normal submit path and the citizen-confirmation path.
 */
function persistComplaint({ user, input, ai, routing, categoryKey, confirmedByCitizen = false }) {
  const { lat, lng, description = '', address = '', ward = '' } = input;
  const now = new Date().toISOString();
  const displayId = nextDisplayId(new Date().getFullYear(), complaints().find({}));
  const aiPriority = ai.priority;
  const officer = routing.officer;

  const row = complaints().insert({
    display_id: displayId,
    citizen_id: user.id,
    citizen_name: user.name,
    category_key: categoryKey,
    department: routing.department,
    confidence: ai.classification.confidence,
    ai_source: ai.source,
    ai_tier: ai.tier,
    ai_latency_ms: ai.latency_ms,
    ai_ranking: ai.classification.ranking,
    needs_review: Boolean(ai.classification.needsReview),
    confusable_pair: ai.classification.confusablePair || null,
    priority_score: aiPriority.score,
    priority_level: aiPriority.level,
    priority_breakdown: aiPriority.breakdown ?? {
      base: aiPriority.base_severity,
      confidence: aiPriority.confidence_bonus,
      density: aiPriority.density_bonus,
      duplicate: aiPriority.duplicate_bonus,
    },
    description,
    lat,
    lng,
    address,
    ward,
    image_url: input.imageUrl || null,
    embedding: ai.embedding ?? null,
    phash: ai.fingerprint?.hash_hex ?? null, // hex string: avoids 2^53 precision loss
    status: routing.status,
    routing: {
      assigned_at: routing.assigned ? now : null,
      department: routing.department,
      reason: routing.reason,
      confirmed_by_citizen: confirmedByCitizen,
    },
    pending_confirmation: !routing.assigned,
    is_duplicate: Boolean(ai.deduplication.is_duplicate),
    duplicate_of: ai.deduplication.best_match?.display_id ?? null,
    duplicate_meta: ai.deduplication.best_match ?? null,
    dedup_cluster: ai.deduplication.cluster ?? [],
    created_at: now,
    updated_at: now,
    assigned_officer: officer?.id ?? null,
    officer_name: officer?.name ?? null,
  });

  // One audit row per event, always naming the department that owns the ticket.
  history().insert({
    complaint_id: row.id,
    from_status: null,
    to_status: routing.status,
    remark: confirmedByCitizen
      ? `Citizen confirmed "${CATEGORIES[categoryKey]?.label}" — auto-assigned to ${routing.department}`
      : routing.reason,
    actor_id: user.id,
    created_at: now,
  });

  return { row, displayId, now };
}

/** Notification fan-out for a freshly created complaint. */
async function announceCreation({ row, user, ai, routing, displayId }) {
  const label = CATEGORIES[row.category_key]?.label ?? row.category_key;
  await notify({
    userId: user.id,
    type: 'complaint_created',
    title: routing.assigned ? `Complaint ${displayId} assigned to ${routing.department}` : `Complaint ${displayId} needs one confirmation`,
    body: routing.assigned
      ? `Classified as ${label} (${Math.round(ai.classification.confidence * 100)}% confidence). Priority ${row.priority_level}. Expected response by ${new Date(
          Date.now() + 4 * 3600_000
        ).toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })}.`
      : `We could not read the photo with confidence. Pick the category so it reaches the right department.`,
    meta: { complaint_id: row.id, display_id: displayId, department: row.department },
  });

  if (routing.assigned) {
    // Officer inbox entry (in addition to the live socket event).
    const officers = routing.officer ? [routing.officer] : db.table('users').find({ role: 'officer', department: row.department });
    for (const o of officers) {
      await notify({
        userId: o.id,
        type: 'assigned_to_you',
        title: `New ${row.priority_level} · ${label}`,
        body: `${displayId} auto-assigned to ${row.department}. ${row.address || row.ward || 'Pune'}.`,
        meta: { complaint_id: row.id, display_id: displayId },
      });
    }
  }

  if (row.is_duplicate && row.duplicate_meta?.complaint_id) {
    const parent = complaints().findById(row.duplicate_meta.complaint_id);
    if (parent) {
      complaints().update(parent.id, { duplicate_count: (parent.duplicate_count || 0) + 1 });
      await notify({
        userId: parent.citizen_id,
        type: 'duplicate_detected',
        title: `Report ${parent.display_id} gains a corroboration`,
        body: `Another citizen reported the same ${label.toLowerCase()} nearby (${row.duplicate_meta.distance_m} m). This raises its priority signal.`,
        meta: { complaint_id: parent.id, display_id: parent.display_id },
      });
    }
  }
}

/** Candidate set for de-duplication: still-open complaints from the last 30 days. */
function dedupCandidates(lat, lng) {
  const since = Date.now() - 30 * 24 * 3600_000;
  return complaints()
    .find({ status: (s) => s !== 'Closed' })
    .filter((c) => new Date(c.created_at).getTime() >= since)
    .filter((c) => haversine(lat, lng, c.lat, c.lng) <= 3000);
}

/**
 * Analyse a photo *without* saving anything. Powers the "confirm the category"
 * step: the citizen sees what the AI thinks (with the full top-3 ranking) and
 * either accepts it or picks the right category before the complaint is filed.
 */
export async function previewComplaint(input, imageB64) {
  const { lat, lng, description = '' } = input;
  if (!Number.isFinite(lat) || !Number.isFinite(lng)) {
    throw HttpError.badRequest('lat and lng are required numeric fields');
  }
  const ai = await analyzeComplaint({
    imageB64,
    description,
    filename: input.filename || '',
    lat,
    lng,
    candidates: dedupCandidates(lat, lng),
  });
  const decision = routeComplaint({
    category: ai.classification.category,
    confidence: ai.classification.confidence,
    needsReview: ai.classification.needsReview,
    source: ai.source,
  });
  return {
    classification: {
      category: ai.classification.category,
      confidence: ai.classification.confidence,
      margin: ai.classification.margin ?? null,
      ranking: ai.classification.ranking,
      needsReview: Boolean(ai.classification.needsReview),
      model: ai.classification.model,
    },
    tier: ai.tier,
    source: ai.source,
    latency_ms: ai.latency_ms,
    will_auto_assign: decision.assigned,
    department: decision.department,
    status_after_submit: decision.status,
    reason: decision.reason,
    categories: CATEGORY_KEYS.map((k) => ({
      key: k,
      label: CATEGORIES[k].label,
      department: CATEGORIES[k].department,
    })),
  };
}

/**
 * Create a complaint: AI analysis → auto-route → persist → notify.
 *
 * @param {object} user    authenticated citizen
 * @param {object} input   { imagePath, lat, lng, description, address, ward, imageUrl }
 * @param {string|null} imageB64  encoded image for the AI engine
 */
export async function createComplaint(user, input, imageB64 = null) {
  const { lat, lng } = input;
  if (!Number.isFinite(lat) || !Number.isFinite(lng)) {
    throw HttpError.badRequest('lat and lng are required numeric fields');
  }
  if (Math.abs(lat) > 90 || Math.abs(lng) > 180) {
    throw HttpError.badRequest('Coordinates out of range');
  }

  const ai = await analyzeComplaint({
    imageB64,
    description: input.description || '',
    filename: input.filename || '',
    lat,
    lng,
    candidates: dedupCandidates(lat, lng),
  });
  const routing = routeComplaint({
    category: ai.classification.category,
    confidence: ai.classification.confidence,
    needsReview: ai.classification.needsReview,
    source: ai.source,
  });

  const { row, displayId } = persistComplaint({
    user,
    input,
    ai,
    routing,
    categoryKey: ai.classification.category,
  });
  await announceCreation({ row, user, ai, routing, displayId });
  db.persist();

  logger.info('complaint created', {
    display_id: displayId,
    category: row.category_key,
    department: row.department,
    status: row.status,
    tier: ai.tier,
    priority: row.priority_level,
    duplicate: row.is_duplicate,
  });

  return { complaint: toPublic(row), ai, routing };
}

/**
 * Citizen confirms (or corrects) the category of a low-confidence complaint.
 * This is the *only* human decision left in routing, and it belongs to the
 * citizen, never to an admin: the complaint is routed the moment they answer.
 */
export async function confirmComplaint(user, idOrDisplay, { category, aiMeta = null }) {
  const table = complaints();
  const row = table.findById(idOrDisplay) ?? table.findOne({ display_id: String(idOrDisplay) });
  if (!row) throw HttpError.notFound('Complaint not found');
  if (row.citizen_id !== user.id) throw HttpError.forbidden('Not your complaint');
  if (!row.pending_confirmation) throw HttpError.badRequest('This complaint is already routed');
  if (!CATEGORIES[category]) throw HttpError.badRequest(`Unknown category "${category}"`);

  const confidence = category === row.category_key ? row.confidence : 1;
  const ai = {
    classification: { category, confidence, needsReview: false, ranking: row.ai_ranking || [] },
    deduplication: { is_duplicate: row.is_duplicate, best_match: row.duplicate_meta, cluster: row.dedup_cluster || [] },
    priority: {
      ...computePriority({ category, confidence, nearbyCount: 0, hasDuplicate: row.is_duplicate }),
      department: CATEGORIES[category].department,
    },
    tier: row.ai_tier,
    source: 'citizen',
    latency_ms: 0,
    fingerprint: null,
    embedding: row.embedding ?? null,
  };
  const routing = routeComplaint({ category, confidence, needsReview: false, source: 'citizen' });
  const now = new Date().toISOString();

  const updated = table.update(row.id, {
    category_key: category,
    department: routing.department,
    status: routing.status,
    pending_confirmation: false,
    confidence,
    priority_score: ai.priority.score,
    priority_level: ai.priority.level,
    priority_breakdown: ai.priority.breakdown,
    assigned_officer: routing.officer?.id ?? null,
    officer_name: routing.officer?.name ?? null,
    routing: {
      assigned_at: now,
      department: routing.department,
      reason: `Citizen confirmed ${CATEGORIES[category].label} — auto-assigned to ${routing.department}`,
      confirmed_by_citizen: true,
    },
  });

  history().insert({
    complaint_id: row.id,
    from_status: 'Open',
    to_status: 'Assigned',
    remark: `Citizen confirmed "${CATEGORIES[category].label}" → ${routing.department}`,
    actor_id: user.id,
    created_at: now,
  });

  await notify({
    userId: user.id,
    type: 'complaint_created',
    title: `Complaint ${row.display_id} assigned to ${routing.department}`,
    body: `Thanks — your confirmation routed it straight to the department team.`,
    meta: { complaint_id: row.id, display_id: row.display_id, department: routing.department },
  });
  const officers = routing.officer ? [routing.officer] : db.table('users').find({ role: 'officer', department: routing.department });
  for (const o of officers) {
    await notify({
      userId: o.id,
      type: 'assigned_to_you',
      title: `New ${updated.priority_level} · ${CATEGORIES[category].label}`,
      body: `${row.display_id} confirmed by citizen and assigned to ${routing.department}.`,
      meta: { complaint_id: row.id, display_id: row.display_id },
    });
  }

  db.persist();
  return { complaint: toPublic(updated), routing };
}

/* ──────────────────────────── officer actions ─────────────────────────── */

/**
 * Status transition with validation, side effects and notifications.
 * Pipeline: Assigned → In Progress → Resolved → Closed
 */
export async function transitionStatus(user, idOrDisplay, { status, remark = '' }, emit) {
  const table = complaints();
  const row = table.findById(idOrDisplay) ?? table.findOne({ display_id: String(idOrDisplay) });
  if (!row) throw HttpError.notFound('Complaint not found');

  if (user.role === 'citizen') throw HttpError.forbidden('Citizens cannot change status');
  if (user.role === 'officer' && row.department !== user.department) {
    throw HttpError.forbidden('Complaint belongs to another department');
  }
  if (!STATUS_TRANSITIONS[row.status]?.includes(status)) {
    throw HttpError.badRequest(
      `Illegal transition ${row.status} → ${status}. Allowed: ${STATUS_TRANSITIONS[row.status].join(', ') || 'none'}`
    );
  }

  const now = new Date().toISOString();
  const patch = { status, updated_at: now, last_remark: remark || row.last_remark || '' };
  if (status === 'Assigned') {
    patch.assigned_officer = user.id;
    patch.officer_name = user.name;
  }
  if (status === 'In Progress' && !row.assigned_officer) {
    patch.assigned_officer = user.id;
    patch.officer_name = user.name;
    patch.routing = { ...(row.routing || {}), assigned_at: row.routing?.assigned_at || now };
  }
  if (status === 'In Progress') patch.started_at = row.started_at || now;
  if (status === 'Resolved') patch.resolved_at = now;
  const updated = table.update(row.id, patch);

  history().insert({
    complaint_id: row.id,
    from_status: row.status,
    to_status: status,
    remark: remark || `${status} by ${user.name}`,
    actor_id: user.id,
    created_at: now,
  });

  await notify({
    userId: row.citizen_id,
    type: 'status_update',
    title: `${row.display_id} → ${status}`,
    body: remark || `Your complaint moved to ${status}.`,
    meta: { complaint_id: row.id, display_id: row.display_id, status },
  });

  emit?.('status_update', { complaint: toPublic(updated), remark, actor: user.name });
  db.persist();
  return toPublic(updated);
}

/** Officer adds a remark without changing status (field note, ETA, blocker). */
export async function addRemark(user, idOrDisplay, remark, emit) {
  if (!remark || !remark.trim()) throw HttpError.badRequest('remark is required');
  const table = complaints();
  const row = table.findById(idOrDisplay) ?? table.findOne({ display_id: String(idOrDisplay) });
  if (!row) throw HttpError.notFound('Complaint not found');
  if (user.role === 'officer' && row.department !== user.department) {
    throw HttpError.forbidden('Complaint belongs to another department');
  }
  const now = new Date().toISOString();
  const updated = table.update(row.id, { last_remark: remark.trim(), updated_at: now });
  history().insert({
    complaint_id: row.id,
    from_status: row.status,
    to_status: row.status,
    remark: remark.trim(),
    actor_id: user.id,
    created_at: now,
  });
  await notify({
    userId: row.citizen_id,
    type: 'status_update',
    title: `${row.display_id} · note from ${user.name}`,
    body: remark.trim(),
    meta: { complaint_id: row.id, display_id: row.display_id, status: row.status },
  });
  emit?.('status_update', { complaint: toPublic(updated), remark: remark.trim(), actor: user.name });
  db.persist();
  return toPublic(updated);
}

/* ───────────────────────── duplicates & feedback ──────────────────────── */

/**
 * Officer "corroborate & merge": attach a duplicate report to its cluster parent,
 * close it as a duplicate and bump the parent's priority (feedback loop).
 */
export async function mergeDuplicate(user, duplicateId, parentIdOrDisplay, emit) {
  const table = complaints();
  const dup = table.findById(duplicateId);
  const parent =
    table.findById(parentIdOrDisplay) ?? table.findOne({ display_id: String(parentIdOrDisplay) });
  if (!dup || !parent) throw HttpError.notFound('Complaint not found');
  if (user.role === 'officer' && (dup.department !== user.department || parent.department !== user.department)) {
    throw HttpError.forbidden('Complaint belongs to another department');
  }
  if (dup.id === parent.id) throw HttpError.badRequest('A complaint cannot be merged into itself');

  const nearby = table
    .find({ status: (s) => s !== 'Closed' })
    .filter((c) => haversine(parent.lat, parent.lng, c.lat, c.lng) <= 500).length;
  const pr = computePriority({
    category: parent.category_key,
    confidence: parent.confidence ?? 0.9,
    nearbyCount: nearby,
    hasDuplicate: true,
  });

  table.update(dup.id, { is_duplicate: true, duplicate_of: parent.display_id, status: 'Closed' });
  table.update(parent.id, {
    duplicate_count: (parent.duplicate_count || 0) + 1,
    priority_score: pr.score,
    priority_level: pr.level,
  });

  const now = new Date().toISOString();
  history().insert({
    complaint_id: dup.id,
    from_status: dup.status,
    to_status: 'Closed',
    remark: `Merged into ${parent.display_id} by ${user.name}`,
    actor_id: user.id,
    created_at: now,
  });
  emit?.('status_update', { complaint: toPublic(table.findById(dup.id)), remark: 'merged', actor: user.name });
  db.persist();
  return { duplicate: toPublic(table.findById(dup.id)), parent: toPublic(table.findById(parent.id)) };
}

export function addFeedback(user, complaintId, { rating, comment = '' }) {
  const row = complaints().findById(complaintId) ?? complaints().findOne({ display_id: complaintId });
  if (!row) throw HttpError.notFound('Complaint not found');
  if (row.citizen_id !== user.id) throw HttpError.forbidden('Only the reporting citizen can give feedback');
  if (!['Resolved', 'Closed'].includes(row.status)) {
    throw HttpError.badRequest('Feedback is available after resolution');
  }
  const rec = db.table('feedback').insert({
    complaint_id: row.id,
    user_id: user.id,
    rating: Number(rating),
    comment,
    created_at: new Date().toISOString(),
  });
  complaints().update(row.id, { feedback_rating: Number(rating) });
  return rec;
}

/** A citizen may reopen a Resolved complaint within 7 days (dispute). */
export async function reopenComplaint(user, idOrDisplay, reason, emit) {
  const table = complaints();
  const row = table.findById(idOrDisplay) ?? table.findOne({ display_id: String(idOrDisplay) });
  if (!row) throw HttpError.notFound('Complaint not found');
  if (row.citizen_id !== user.id) throw HttpError.forbidden('Not your complaint');
  if (row.status !== 'Resolved') throw HttpError.badRequest('Only Resolved complaints can be reopened');
  if (Date.now() - new Date(row.resolved_at).getTime() > 7 * 86400_000) {
    throw HttpError.badRequest('Reopen window (7 days) has expired');
  }
  table.update(row.id, { status: 'In Progress', reopen_count: (row.reopen_count || 0) + 1 });
  history().insert({
    complaint_id: row.id,
    from_status: 'Resolved',
    to_status: 'In Progress',
    remark: `Citizen dispute: ${reason}`,
    actor_id: user.id,
    created_at: new Date().toISOString(),
  });
  emit?.('status_update', { complaint: toPublic(table.findById(row.id)), remark: reason, actor: user.name });
  db.persist();
  return toPublic(table.findById(row.id));
}

export { FALLBACK_DEPARTMENT };
