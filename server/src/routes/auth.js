/** /api/auth — registration, login, profile */
import { Router } from 'express';
import bcrypt from 'bcryptjs';
import { db } from '../store/db.js';
import { config } from '../config.js';
import { asyncHandler, HttpError } from '../utils/errors.js';
import { authenticate, signToken } from '../middleware/auth.js';

const router = Router();
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

router.post(
  '/register',
  asyncHandler(async (req, res) => {
    const { name, email, password, role = 'citizen', department = null, ward = null } = req.body || {};
    if (!name || !email || !password) throw HttpError.badRequest('name, email and password are required');
    if (!EMAIL_RE.test(email)) throw HttpError.badRequest('Invalid email address');
    if (String(password).length < 8) throw HttpError.badRequest('Password must be at least 8 characters');
    if (!['citizen', 'officer'].includes(role)) throw HttpError.forbidden('Only citizen/officer self-registration is allowed');
    if (role === 'officer' && !department) throw HttpError.badRequest('Officers must specify a department');

    const users = db.table('users');
    if (users.findOne({ email: email.toLowerCase() })) throw HttpError.conflict('Email already registered');

    const user = users.insert({
      name: name.trim(),
      email: email.toLowerCase(),
      password_hash: bcrypt.hashSync(password, config.bcryptRounds),
      role,
      department: role === 'officer' ? department : null,
      ward,
      created_at: new Date().toISOString(),
    });
    db.persist();
    const { password_hash, ...safe } = user;
    res.status(201).json({ token: signToken(safe), user: safe });
  })
);

router.post(
  '/login',
  asyncHandler(async (req, res) => {
    const { email, password } = req.body || {};
    if (!email || !password) throw HttpError.badRequest('email and password are required');
    const user = db.table('users').findOne({ email: String(email).toLowerCase() });
    if (!user || !bcrypt.compareSync(password, user.password_hash)) {
      throw HttpError.unauthorized('Invalid email or password');
    }
    const { password_hash, ...safe } = user;
    res.json({ token: signToken(safe), user: safe });
  })
);

router.get('/me', authenticate, (req, res) => {
  res.json({ user: req.user });
});

router.patch(
  '/me',
  authenticate,
  asyncHandler(async (req, res) => {
    const allowed = ['name', 'phone', 'ward'];
    const patch = Object.fromEntries(Object.entries(req.body || {}).filter(([k]) => allowed.includes(k)));
    const updated = db.table('users').update(req.user.id, patch);
    if (!updated) throw HttpError.notFound('User not found');
    db.persist();
    const { password_hash, ...safe } = updated;
    res.json({ user: safe });
  })
);

export default router;
