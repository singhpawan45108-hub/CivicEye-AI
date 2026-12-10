/**
 * CivicEye AI — application entry point.
 *
 *   Express 5 (REST) + Socket.IO (realtime) + static uploads + Vite build in prod.
 *
 * Ports:  API 5000 (also serves client/dist in production)
 */
import express from 'express';
import http from 'node:http';
import cors from 'cors';
import helmet from 'helmet';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { config } from './config.js';
import { db } from './store/db.js';
import { logger } from './utils/logger.js';
import { authenticate } from './middleware/auth.js';
import { errorHandler, requestLogger } from './middleware/error.js';
import { initRealtime } from './realtime/socket.js';
import { registerAdapter } from './services/notifier.js';
import authRoutes from './routes/auth.js';
import complaintRoutes from './routes/complaints.js';
import analyticsRoutes from './routes/analytics.js';
import notificationRoutes from './routes/notifications.js';
import systemRoutes, { metrics } from './routes/system.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, '..');

const app = express();
const server = http.createServer(app);

// ── hardening ────────────────────────────────────────────────────────────────
app.use(
  helmet({
    crossOriginResourcePolicy: { policy: 'cross-origin' },
    contentSecurityPolicy: false,
  })
);
app.use(cors({ origin: config.corsOrigins.includes('*') ? true : config.corsOrigins, credentials: true }));
app.use(express.json({ limit: '10mb' }));
app.use(express.urlencoded({ extended: true }));
app.use(requestLogger);
app.use((req, _res, next) => { metrics.inc(); next(); });

// ── realtime ────────────────────────────────────────────────────────────────
const io = initRealtime(server, { corsOrigins: config.corsOrigins.includes('*') ? true : config.corsOrigins });
app.set('io', io);
registerAdapter('socket', async (n) => io.to(`user:${n.user_id}`).emit('notification', n));

// ── static uploads (mounted with cache headers) ─────────────────────────────
const uploadPath = path.resolve(root, 'uploads');
fs.mkdirSync(uploadPath, { recursive: true });
app.use('/uploads', express.static(uploadPath, { maxAge: '7d', immutable: true }));

// ── API ─────────────────────────────────────────────────────────────────────
app.use('/api/auth', authRoutes);
app.use('/api/complaints', complaintRoutes);
app.use('/api/analytics', analyticsRoutes);
app.use('/api/notifications', notificationRoutes);
app.use('/api/system', systemRoutes);

app.get('/api', authenticate, (req, res) => {
  res.json({ ok: true, user: { id: req.user.id, role: req.user.role, name: req.user.name } });
});

// ── production static client ────────────────────────────────────────────────
const dist = path.resolve(root, '../client/dist');
if (fs.existsSync(dist)) {
  app.use(express.static(dist, { index: false, maxAge: '1h' }));
  app.get(/^\/(?!api|uploads|socket\.io).*/, (_req, res) => res.sendFile(path.join(dist, 'index.html')));
}

// ── 404 + errors ────────────────────────────────────────────────────────────
app.use((req, res) => res.status(404).json({ error: { code: 'NOT_FOUND', message: `No route ${req.method} ${req.path}` } }));
app.use(errorHandler);

// ── boot ────────────────────────────────────────────────────────────────────
if (!db.restore()) logger.info('starting with an empty store (run `npm run seed` for demo data)');

server.listen(config.port, '0.0.0.0', () => {
  logger.info(`CivicEye API listening on http://0.0.0.0:${config.port}`, {
    ai: config.ai.enabled ? config.ai.url : 'disabled',
    env: process.env.NODE_ENV || 'development',
  });
});

const shutdown = (sig) => {
  logger.info(`received ${sig}, flushing store…`);
  db.persist();
  server.close(() => process.exit(0));
  setTimeout(() => process.exit(0), 3000);
};
process.on('SIGTERM', () => shutdown('SIGTERM'));
process.on('SIGINT', () => shutdown('SIGINT'));

export { app, server, io };
