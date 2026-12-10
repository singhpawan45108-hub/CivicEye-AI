/**
 * Structured JSON logger (pino-style, dependency-free).
 * Levels: debug < info < warn < error
 */
const LEVELS = { debug: 10, info: 20, warn: 30, error: 40 };
const threshold = LEVELS[process.env.LOG_LEVEL || 'info'];

function emit(level, msg, meta = {}) {
  if (LEVELS[level] < threshold) return;
  const line = {
    t: new Date().toISOString(),
    level,
    msg,
    ...meta,
  };
  const out = level === 'error' || level === 'warn' ? console.error : console.log;
  out(JSON.stringify(line));
}

export const logger = {
  debug: (m, x) => emit('debug', m, x),
  info: (m, x) => emit('info', m, x),
  warn: (m, x) => emit('warn', m, x),
  error: (m, x) => emit('error', m, x),
  child: (bindings) => ({
    debug: (m, x) => emit('debug', m, { ...bindings, ...x }),
    info: (m, x) => emit('info', m, { ...bindings, ...x }),
    warn: (m, x) => emit('warn', m, { ...bindings, ...x }),
    error: (m, x) => emit('error', m, { ...bindings, ...x }),
  }),
};
