/**
 * Notification fan-out behind a common interface (paper §IV-D).
 * Adapters: in-app (Socket.IO + persistent inbox) and console (demo).
 * Nodemailer / Twilio adapters plug into the same `notify()` contract.
 */
import { db } from '../store/db.js';
import { logger } from '../utils/logger.js';

const adapters = [];

export function registerAdapter(name, fn) {
  adapters.push({ name, fn });
}

export async function notify({ userId, type, title, body, meta = {} }) {
  const record = db.table('notifications').insert({
    user_id: userId,
    type,
    title,
    body,
    meta,
    read: false,
    created_at: new Date().toISOString(),
  });
  for (const a of adapters) {
    try {
      await a.fn({ ...record });
    } catch (e) {
      logger.warn('notification adapter failed', { adapter: a.name, message: e.message });
    }
  }
  return record;
}

export function markRead(userId, ids = null) {
  const rows = db.table('notifications').find({ user_id: userId });
  const target = ids ? rows.filter((r) => ids.includes(r.id)) : rows;
  for (const r of target) db.table('notifications').update(r.id, { read: true });
  return target.length;
}
