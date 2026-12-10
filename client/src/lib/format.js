/** Shared formatting + presentation helpers (categories, priorities, SLA). */
export const CATEGORY_META = {
  pothole: { label: 'Pothole / Road Damage', short: 'Pothole', color: '#f97316', dept: 'Road & Infrastructure', icon: '▲' },
  garbage: { label: 'Garbage / Waste', short: 'Garbage', color: '#22c55e', dept: 'Road & Infrastructure', icon: '◆' },
  footpath: { label: 'Footpath Encroachment', short: 'Footpath', color: '#a855f7', dept: 'Road & Infrastructure', icon: '▪' },
  streetlight: { label: 'Damaged Streetlight', short: 'Streetlight', color: '#eab308', dept: 'Electrical & Streetlight', icon: '✦' },
  water_leak: { label: 'Water Leakage', short: 'Water Leak', color: '#3b82f6', dept: 'Water Supply', icon: '●' },
  drainage: { label: 'Blocked Drainage', short: 'Drainage', color: '#06b6d4', dept: 'Drainage', icon: '≈' },
  unclassified: { label: 'Needs your confirmation', short: 'Confirm', color: '#94a3b8', dept: 'Central Grievance Cell', icon: '?' },
};

/** Status copy — 'Assigned' is now the normal first state, not an exception. */
export const STATUS_META = {
  Open: { color: '#fbbf24', step: 0, hint: 'Waiting for you to confirm the category' },
  Assigned: { color: '#a78bfa', step: 1, hint: 'In the department work queue' },
  'In Progress': { color: '#f59e0b', step: 2, hint: 'Department crew is on it' },
  Resolved: { color: '#34d399', step: 3, hint: 'Work completed' },
  Closed: { color: '#94a3b8', step: 4, hint: 'Closed' },
};

export const PRIORITY_META = {
  Critical: { color: '#ef4444', bg: 'rgba(239,68,68,.14)', ring: 'rgba(239,68,68,.35)' },
  High: { color: '#f97316', bg: 'rgba(249,115,22,.14)', ring: 'rgba(249,115,22,.35)' },
  Medium: { color: '#eab308', bg: 'rgba(234,179,8,.13)', ring: 'rgba(234,179,8,.32)' },
  Low: { color: '#94a3b8', bg: 'rgba(148,163,184,.13)', ring: 'rgba(148,163,184,.3)' },
};

export const cat = (key) => CATEGORY_META[key] || CATEGORY_META.unclassified;

export const fmtPct = (v, digits = 0) => (v == null ? '—' : `${(Number(v) * 100).toFixed(digits)}%`);
export const fmtNum = (v) => (v == null ? '—' : Number(v).toLocaleString('en-IN'));

export function timeAgo(iso) {
  if (!iso) return '—';
  const s = Math.max(1, Math.floor((Date.now() - new Date(iso)) / 1000));
  if (s < 60) return `${s}s ago`;
  const m = Math.floor(s / 60);
  if (m < 60) return `${m}m ago`;
  const h = Math.floor(m / 60);
  if (h < 24) return `${h}h ago`;
  const d = Math.floor(h / 24);
  if (d < 30) return `${d}d ago`;
  return new Date(iso).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' });
}

export function fmtDate(iso) {
  if (!iso) return '—';
  return new Date(iso).toLocaleString('en-IN', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' });
}

export function slaCountdown(dueIso) {
  if (!dueIso) return null;
  const ms = new Date(dueIso) - Date.now();
  const abs = Math.abs(ms);
  const h = Math.floor(abs / 3_600_000);
  const m = Math.floor((abs % 3_600_000) / 60_000);
  const label = h > 0 ? `${h}h ${m}m` : `${m}m`;
  return { breached: ms < 0, label: ms < 0 ? `${label} overdue` : `${label} left` };
}

export const initials = (name = '') =>
  name.split(' ').filter(Boolean).slice(0, 2).map((w) => w[0]?.toUpperCase()).join('');
