/**
 * Human-friendly complaint identifiers: CMP-YYYY-XXX (paper §IV-C).
 * Sequence resets each calendar year; collision-guarded by the caller.
 */
const counters = new Map();

export function nextDisplayId(year = new Date().getFullYear(), existing = null) {
  if (!counters.has(year)) {
    // Resume sequence from persisted data if present
    let max = 0;
    if (existing) {
      for (const c of existing) {
        const m = /^CMP-(\d{4})-(\d+)$/.exec(c.display_id || '');
        if (m && Number(m[1]) === year) max = Math.max(max, Number(m[2]));
      }
    }
    counters.set(year, max);
  }
  const n = counters.get(year) + 1;
  counters.set(year, n);
  return `CMP-${year}-${String(n).padStart(3, '0')}`;
}

export function resetDisplayIds() {
  counters.clear();
}
