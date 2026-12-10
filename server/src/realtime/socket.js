/**
 * Socket.IO wiring (paper §IV-D): rooms per user, per department and admins.
 * JWT is verified during the handshake — anonymous sockets are rejected.
 */
import { Server } from 'socket.io';
import { verifyToken } from '../middleware/auth.js';
import { logger } from '../utils/logger.js';

export function initRealtime(httpServer, { corsOrigins = '*' } = {}) {
  const io = new Server(httpServer, {
    cors: { origin: corsOrigins, credentials: true },
    path: '/socket.io',
  });

  io.use((socket, next) => {
    const token = socket.handshake.auth?.token;
    if (!token) return next(new Error('unauthorized'));
    try {
      const payload = verifyToken(token);
      socket.user = payload;
      next();
    } catch {
      next(new Error('unauthorized'));
    }
  });

  io.on('connection', (socket) => {
    const u = socket.user;
    socket.join(`user:${u.sub}`);
    if (u.role === 'officer' && u.department) socket.join(`dept:${u.department}`);
    if (u.role === 'admin') socket.join('admins');

    logger.info('socket connected', { user: u.sub, role: u.role });

    socket.on('ping:client', (cb) => cb?.({ ok: true, t: Date.now() }));
    socket.on('disconnect', (reason) => logger.info('socket disconnected', { user: u.sub, reason }));
  });

  return io;
}
