/**
 * Auto-assignment: category → department → officer → status.
 *
 * This module is the one place in the system that decides *where a complaint
 * goes*. It has no manual step and no admin approval: given a classification it
 * returns a routing decision that the complaint service applies atomically.
 *
 *   classification(cat, conf, needsReview)
 *        │
 *        ├── confident  → department(row) → pick officer → status 'Assigned'
 *        └── unsure     → status 'Open', pending_confirmation = true
 *
 * Keeping this pure (no db writes, no sockets) is what lets the tests assert the
 * routing table exhaustively for all six categories × every department.
 *
 * @module routing
 */
import {
  AUTO_ASSIGN_MIN_CONFIDENCE,
  CATEGORIES,
  DEPARTMENTS,
  DEPARTMENT_MAP,
  FALLBACK_DEPARTMENT,
  departmentFor,
  isOperatingDepartment,
} from '../constants.js';
import { db } from '../store/db.js';
import { logger } from '../utils/logger.js';

/**
 * Should the AI's answer be trusted without asking the citizen?
 * @param {{category?:string, confidence?:number, needsReview?:boolean}} classification
 */
export function shouldAutoAssign(classification = {}) {
  const { category, confidence = 0, needsReview = false } = classification;
  if (!CATEGORIES[category]) return false;          // unknown / unclassified label
  if (needsReview) return false;                    // review gate fired in the engine
  return Number(confidence) >= AUTO_ASSIGN_MIN_CONFIDENCE;
}

/**
 * Department lookup. Always returns *some* department so a complaint can never
 * be stranded — unplaceable ones land in the Central Grievance Cell pool.
 */
export function departmentForCategory(categoryKey) {
  const dept = departmentFor(categoryKey);
  if (!isOperatingDepartment(dept)) {
    logger.warn('routing fell back to central pool', { category: categoryKey });
    return { department: dept, departmentKey: null, fallback: true };
  }
  const deptKey = DEPARTMENTS[Object.keys(DEPARTMENTS).find((k) => DEPARTMENTS[k].name === dept)]?.key ?? null;
  return { department: dept, departmentKey: deptKey, fallback: false };
}

/**
 * Least-loaded officer for a department (open tickets weighted highest).
 * Deterministic tie-break on id so the queue distribution is reproducible.
 * Returns null when the department has no registered officer — the complaint
 * still reaches the department room and any officer can claim it.
 */
export function pickOfficer(department) {
  const officers = db.table('users').find({ role: 'officer', department });
  if (!officers.length) return null;
  const complaints = db.table('complaints');
  const load = (o) => {
    const mine = complaints.find({ assigned_officer: o.id });
    const open = mine.filter((c) => ['Assigned', 'In Progress'].includes(c.status)).length;
    return open * 10 + mine.length; // open tickets dominate, history breaks ties
  };
  return officers
    .slice()
    .sort((a, b) => load(a) - load(b) || a.id - b.id)[0];
}

/**
 * Full routing decision for a freshly analysed complaint.
 *
 * @param {object} p
 * @param {string} p.category        AI (or citizen-confirmed) category key
 * @param {number} p.confidence      classifier confidence, 0..1
 * @param {boolean} [p.needsReview]  engine review gate result
 * @param {string} [p.source]        'engine' | 'heuristic' | 'citizen'
 * @returns {{
 *   assigned:boolean, department:string, departmentKey:string|null,
 *   status:'Assigned'|'Open', officer:object|null, reason:string
 * }}
 */
export function routeComplaint({ category, confidence = 0, needsReview = false, source = 'engine' }) {
  const auto = shouldAutoAssign({ category, confidence, needsReview });
  const place = departmentForCategory(category);

  if (!auto) {
    return {
      assigned: false,
      department: FALLBACK_DEPARTMENT,
      departmentKey: null,
      status: 'Open',
      officer: null,
      reason:
        source === 'citizen'
          ? 'Citizen has not confirmed a category yet'
          : `Low confidence (${Math.round(confidence * 100)}%) — citizen confirmation required before routing`,
    };
  }

  const officer = place.fallback ? null : pickOfficer(place.department);
  return {
    assigned: true,
    department: place.department,
    departmentKey: place.departmentKey,
    status: 'Assigned',
    officer,
    reason: `Auto-assigned to ${place.department}${officer ? ` · ${officer.name}` : ''} (${Math.round(
      confidence * 100
    )}% confidence)`,
  };
}

/** Exposed for the API and the tests. */
export const ROUTING_TABLE = DEPARTMENT_MAP;
