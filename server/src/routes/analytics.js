/** /api/analytics — governance KPIs (30 s in-process cache) + routing health */
import { Router } from 'express';
import { authenticate, requireRole } from '../middleware/auth.js';
import { summary, departmentStats, routingSummary } from '../services/analyticsService.js';

const router = Router();

router.get('/summary', authenticate, (_req, res) => res.json(summary()));

router.get('/department', authenticate, requireRole('officer', 'admin'), (req, res) => {
  const dept = req.user.role === 'officer' ? req.user.department : req.query.department;
  if (!dept) return res.status(400).json({ error: { code: 'BAD_REQUEST', message: 'department required' } });
  res.json(departmentStats(dept));
});

/** Auto-assignment health — read-only proof that routing needs no admin. */
router.get('/routing', authenticate, requireRole('admin', 'officer'), (_req, res) => {
  res.json(routingSummary());
});

export default router;
