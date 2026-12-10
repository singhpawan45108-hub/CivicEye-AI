/** JWT authentication + role-based access control (paper §V-B). */
import jwt from 'jsonwebtoken';
import { config } from '../config.js';
import { db } from '../store/db.js';
import { HttpError } from '../utils/errors.js';

export function signToken(user) {
  return jwt.sign(
    { sub: user.id, role: user.role, department: user.department ?? null, name: user.name },
    config.jwtSecret,
    { expiresIn: config.jwtExpiry }
  );
}

export function verifyToken(token) {
  return jwt.verify(token, config.jwtSecret);
}

/** Populates req.user from the bearer token; 401 on any failure. */
export function authenticate(req, _res, next) {
  const header = req.headers.authorization || '';
  const [scheme, token] = header.split(' ');
  if (scheme !== 'Bearer' || !token) return next(HttpError.unauthorized('Missing bearer token'));
  try {
    const payload = verifyToken(token);
    const user = db.table('users').findById(payload.sub);
    if (!user) return next(HttpError.unauthorized('User no longer exists'));
    const { password_hash, ...safe } = user;
    req.user = safe;
    next();
  } catch {
    next(HttpError.unauthorized('Invalid or expired token'));
  }
}

/** Route guard: requireRole('officer', 'admin') */
export function requireRole(...roles) {
  return (req, _res, next) => {
    if (!req.user) return next(HttpError.unauthorized());
    if (!roles.includes(req.user.role)) {
      return next(HttpError.forbidden(`Requires role: ${roles.join(' or ')}`));
    }
    next();
  };
}
