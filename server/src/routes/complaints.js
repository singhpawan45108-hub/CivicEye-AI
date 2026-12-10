/** /api/complaints — submission, auto-routing, lifecycle, remarks, merge, feedback */
import { Router } from 'express';
import multer from 'multer';
import fs from 'node:fs';
import path from 'node:path';
import { config } from '../config.js';
import { authenticate, requireRole } from '../middleware/auth.js';
import { asyncHandler, HttpError } from '../utils/errors.js';
import {
  createComplaint,
  previewComplaint,
  confirmComplaint,
  listComplaints,
  getComplaint,
  transitionStatus,
  addRemark,
  mergeDuplicate,
  addFeedback,
  reopenComplaint,
} from '../services/complaintService.js';
import { invalidateAnalytics } from '../services/analyticsService.js';

const router = Router();

const storage = multer.diskStorage({
  destination: (_req, _file, cb) => {
    fs.mkdirSync(config.uploadDir, { recursive: true });
    cb(null, config.uploadDir);
  },
  filename: (_req, file, cb) => {
    const ext = path.extname(file.originalname).toLowerCase() || '.jpg';
    cb(null, `cmp-${Date.now()}-${Math.round(Math.random() * 1e6)}${ext}`);
  },
});
const upload = multer({
  storage,
  limits: { fileSize: config.maxUploadBytes, files: 1 },
  fileFilter: (_req, file, cb) => {
    const ok = ['image/jpeg', 'image/png', 'image/webp'].includes(file.mimetype);
    cb(ok ? null : HttpError.badRequest('Only JPEG, PNG or WebP images are accepted'), ok);
  },
});

/** Broadcast one event to every room that must see it (citizen, dept, admins). */
function fanout(io, event, payload) {
  if (!io || !payload?.complaint) return;
  const c = payload.complaint;
  io.to('admins').emit(event, payload);
  io.to(`dept:${c.department}`).emit(event, payload);
  io.to(`user:${c.citizen_id}`).emit(event, payload);
}

/** Shared multipart parsing for /analyze and /. */
function readUpload(req) {
  const { lat, lng, description, address, ward } = req.body || {};
  const latN = Number(lat);
  const lngN = Number(lng);
  if (!Number.isFinite(latN) || !Number.isFinite(lngN)) {
    throw HttpError.badRequest('lat and lng are required');
  }
  let imageB64 = null;
  let imageUrl = null;
  let filename = '';
  if (req.file) {
    const buf = fs.readFileSync(req.file.path);
    if (buf.length > config.maxUploadBytes) throw HttpError.tooLarge('Image exceeds 8 MB');
    imageB64 = buf.toString('base64');
    imageUrl = `/uploads/${req.file.filename}`;
    filename = req.file.originalname || '';
  }
  return {
    lat: latN,
    lng: lngN,
    description: (description || '').slice(0, 500),
    address: (address || '').slice(0, 200),
    ward: ward || req.user.ward || null,
    imageUrl,
    filename,
    imageB64,
  };
}

// POST /api/complaints/analyze  → classify + route decision, saves nothing.
// Used by the citizen app to show the detected category and, when the AI is
// unsure, to ask the citizen to confirm before anything is filed.
router.post(
  '/analyze',
  authenticate,
  requireRole('citizen', 'officer', 'admin'),
  upload.single('image'),
  asyncHandler(async (req, res) => {
    const input = readUpload(req);
    const preview = await previewComplaint(input, input.imageB64);
    res.json({ preview });
  })
);

// POST /api/complaints  (multipart: image + lat + lng + description + category?)
router.post(
  '/',
  authenticate,
  requireRole('citizen', 'officer', 'admin'),
  upload.single('image'),
  asyncHandler(async (req, res) => {
    const input = readUpload(req);
    const confirmed = (req.body?.category || '').trim();

    // Citizen answered the confirmation prompt before submitting: honour the
    // answer, route with confidence 1 and skip a second model call.
    if (confirmed) {
      const created = await createComplaint(req.user, input, input.imageB64);
      if (created.complaint.pending_confirmation) {
        const { routing } = await confirmComplaint(req.user, created.complaint.id, { category: confirmed });
        const fresh = getComplaint(req.user, created.complaint.id);
        invalidateAnalytics();
        const payload = { complaint: fresh, ai: created.ai, routing };
        fanout(req.app.get('io'), 'new_complaint', payload.complaint);
        req.app.get('io')?.to(`user:${req.user.id}`).emit('ai_result', payload);
        return res.status(201).json(payload);
      }
      invalidateAnalytics();
      fanout(req.app.get('io'), 'new_complaint', created.complaint);
      req.app.get('io')?.to(`user:${req.user.id}`).emit('ai_result', created);
      return res.status(201).json(created);
    }

    const result = await createComplaint(req.user, input, input.imageB64);
    invalidateAnalytics();

    // Realtime: the department room + admins + the citizen all get the ticket.
    fanout(req.app.get('io'), 'new_complaint', result.complaint);
    req.app.get('io')?.to(`user:${req.user.id}`).emit('ai_result', result);
    res.status(201).json(result);
  })
);

// POST /api/complaints/:id/confirm  → citizen answers the category question
router.post(
  '/:id/confirm',
  authenticate,
  requireRole('citizen'),
  asyncHandler(async (req, res) => {
    const { category } = req.body || {};
    if (!category) throw HttpError.badRequest('category is required');
    const result = await confirmComplaint(req.user, req.params.id, { category });
    invalidateAnalytics();
    fanout(req.app.get('io'), 'new_complaint', result.complaint);
    fanout(req.app.get('io'), 'status_update', { complaint: result.complaint, remark: 'Citizen confirmed category', actor: req.user.name });
    res.json(result);
  })
);

router.get(
  '/',
  authenticate,
  asyncHandler(async (req, res) => {
    res.json(listComplaints(req.user, req.query));
  })
);

router.get(
  '/:id',
  authenticate,
  asyncHandler(async (req, res) => {
    res.json({ complaint: getComplaint(req.user, req.params.id) });
  })
);

router.patch(
  '/:id/status',
  authenticate,
  requireRole('officer', 'admin'),
  asyncHandler(async (req, res) => {
    const { status, remark } = req.body || {};
    if (!status) throw HttpError.badRequest('status is required');
    const updated = await transitionStatus(req.user, req.params.id, { status, remark }, (evt, data) =>
      fanout(req.app.get('io'), evt, data)
    );
    invalidateAnalytics();
    res.json({ complaint: updated });
  })
);

// POST /api/complaints/:id/remarks  → officer field note without a status change
router.post(
  '/:id/remarks',
  authenticate,
  requireRole('officer', 'admin'),
  asyncHandler(async (req, res) => {
    const { remark } = req.body || {};
    const updated = await addRemark(req.user, req.params.id, remark, (evt, data) =>
      fanout(req.app.get('io'), evt, data)
    );
    res.json({ complaint: updated });
  })
);

router.post(
  '/:id/merge',
  authenticate,
  requireRole('officer', 'admin'),
  asyncHandler(async (req, res) => {
    const { parentId } = req.body || {};
    if (!parentId) throw HttpError.badRequest('parentId is required');
    const result = await mergeDuplicate(req.user, req.params.id, parentId, (evt, data) => {
      req.app.get('io')?.emit(evt, data);
    });
    invalidateAnalytics();
    res.json(result);
  })
);

router.post(
  '/:id/feedback',
  authenticate,
  requireRole('citizen'),
  asyncHandler(async (req, res) => {
    const { rating, comment } = req.body || {};
    if (!(rating >= 1 && rating <= 5)) throw HttpError.badRequest('rating must be 1–5');
    const fb = addFeedback(req.user, req.params.id, { rating, comment });
    invalidateAnalytics();
    res.status(201).json({ feedback: fb });
  })
);

router.post(
  '/:id/reopen',
  authenticate,
  requireRole('citizen'),
  asyncHandler(async (req, res) => {
    const { reason = 'Issue persists' } = req.body || {};
    const c = await reopenComplaint(req.user, req.params.id, reason, (evt, data) =>
      fanout(req.app.get('io'), evt, data)
    );
    invalidateAnalytics();
    res.json({ complaint: c });
  })
);

export default router;
