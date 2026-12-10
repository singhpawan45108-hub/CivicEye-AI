/** /api/system — AI engine status, taxonomy, routing table, health, metrics */
import { Router } from 'express';
import {
  CATEGORIES,
  DEPARTMENT_LIST,
  DEPARTMENT_MAP,
  FALLBACK_DEPARTMENT,
  PRIORITY_BANDS,
  STATUSES,
  AUTO_ASSIGN_MIN_CONFIDENCE,
} from '../constants.js';
import { aiHealth } from '../services/aiClient.js';
import { db } from '../store/db.js';

const router = Router();
const started = Date.now();
let requestCount = 0;
export const metrics = { inc: () => { requestCount += 1; } };

/**
 * GET /api/system/taxonomy
 * The public contract between the taxonomy, the routing table and the UI:
 * every category lists the department that owns it, so nothing anywhere in the
 * stack hard-codes a department name.
 */
router.get('/taxonomy', (_req, res) => {
  res.json({
    categories: Object.values(CATEGORIES),
    departments: DEPARTMENT_LIST,
    routing: DEPARTMENT_MAP,
    fallbackDepartment: FALLBACK_DEPARTMENT,
    autoAssignThreshold: AUTO_ASSIGN_MIN_CONFIDENCE,
    priorityBands: PRIORITY_BANDS,
    statuses: STATUSES,
  });
});

router.get('/ai-health', async (_req, res) => {
  const engine = await aiHealth();
  res.json({ engine, fallbackTiers: ['L1-live-clip', 'L2-heuristic'] });
});

router.get('/health', (_req, res) => {
  res.json({
    status: 'ok',
    uptime_s: Math.round((Date.now() - started) / 1000),
    requests: requestCount,
    db: db.stats(),
    version: '2.1.0',
  });
});

export default router;
