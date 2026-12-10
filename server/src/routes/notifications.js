/** /api/notifications — in-app inbox */
import { Router } from 'express';
import { db } from '../store/db.js';
import { authenticate } from '../middleware/auth.js';
import { markRead } from '../services/notifier.js';

const router = Router();

router.get('/', authenticate, (req, res) => {
  const rows = db.table('notifications')
    .find({ user_id: req.user.id }, { sort: 'created_at', dir: 'desc', limit: 50 });
  res.json({ data: rows, unread: rows.filter((r) => !r.read).length });
});

router.post('/read', authenticate, (req, res) => {
  const n = markRead(req.user.id, req.body?.ids ?? null);
  db.persist();
  res.json({ marked: n });
});

export default router;
