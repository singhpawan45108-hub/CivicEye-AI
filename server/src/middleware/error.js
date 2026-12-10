/** Central error handler — normalises every failure to { error: {code, message} }. */
import { MulterError } from 'multer';
import { logger } from '../utils/logger.js';
import { HttpError } from '../utils/errors.js';

// eslint-disable-next-line no-unused-vars
export function errorHandler(err, req, res, _next) {
  if (err instanceof MulterError) {
    const map = { LIMIT_FILE_SIZE: 'File exceeds the 8 MB limit', LIMIT_UNEXPECTED_FILE: 'Unexpected file field' };
    return res.status(400).json({ error: { code: err.code, message: map[err.code] || err.message } });
  }
  if (err instanceof HttpError) {
    return res.status(err.status).json({
      error: { code: err.code, message: err.message, ...(err.details ? { details: err.details } : {}) },
    });
  }
  if (err?.code === '23505') {
    return res.status(409).json({ error: { code: 'CONFLICT', message: 'Duplicate value violates a unique constraint' } });
  }
  logger.error('unhandled error', { path: req.path, message: err?.message, stack: err?.stack?.split('\n')[1] });
  res.status(500).json({ error: { code: 'INTERNAL', message: 'Internal server error' } });
}

export function requestLogger(req, res, next) {
  const t0 = process.hrtime.bigint();
  res.on('finish', () => {
    const ms = Number(process.hrtime.bigint() - t0) / 1e6;
    logger.info('http', {
      method: req.method,
      path: req.originalUrl,
      status: res.statusCode,
      ms: Math.round(ms * 10) / 10,
      user: req.user?.id ?? null,
    });
  });
  next();
}
