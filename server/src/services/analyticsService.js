/**
 * Governance analytics — KPI tiles, trends, workload, SLA compliance.
 * Read-heavy endpoints are memoised for 30 s (paper §IV-C Redis TTL parity).
 */
import { db } from '../store/db.js';
import {
  CATEGORIES,
  DEPARTMENT_LIST,
  FALLBACK_DEPARTMENT,
  PRIORITY_BANDS,
  isOpen,
} from '../constants.js';

const CACHE_TTL = 30_000;
let cache = { at: 0, value: null };

export function invalidateAnalytics() {
  cache = { at: 0, value: null };
}

const DAY = 86400_000;

export function summary() {
  if (Date.now() - cache.at < CACHE_TTL && cache.value) {
    return { ...cache.value, cached: true };
  }
  const all = db.table('complaints').find({});
  const now = Date.now();

  const open = all.filter((c) => !['Resolved', 'Closed'].includes(c.status));
  const resolved = all.filter((c) => ['Resolved', 'Closed'].includes(c.status));

  // MTTR = mean(resolved_at − created_at)
  const mttrHours =
    resolved.length === 0
      ? 0
      : Math.round(
          resolved.reduce(
            (a, c) => a + (new Date(c.resolved_at || c.updated_at) - new Date(c.created_at)),
            0
          ) /
            resolved.length /
            3600_000 *
            10
        ) / 10;

  const last7 = Array.from({ length: 7 }, (_, i) => {
    const day = new Date(now - (6 - i) * DAY);
    const key = day.toISOString().slice(0, 10);
    const created = all.filter((c) => c.created_at.slice(0, 10) === key).length;
    const closed = all.filter((c) => (c.resolved_at || '').slice(0, 10) === key).length;
    return { date: key, label: day.toLocaleDateString('en-IN', { weekday: 'short' }), created, closed };
  });

  const statusPie = ['Open', 'Assigned', 'In Progress', 'Resolved', 'Closed'].map((s) => ({
    name: s,
    value: all.filter((c) => c.status === s).length,
  }));

  // Every operating department is always listed, even at zero load, so the
  // admin monitoring grid is stable across refreshes.
  const departmentNames = [
    ...DEPARTMENT_LIST.map((d) => d.name),
    ...[...new Set(all.map((c) => c.department))].filter(
      (d) => !DEPARTMENT_LIST.some((x) => x.name === d)
    ),
  ];
  const workload = departmentNames
    .map((d) => {
      const rows = all.filter((c) => c.department === d);
      const assigned = rows.filter((c) => c.status === 'Assigned').length;
      return {
        department: d.replace(/ &.*/, ''),
        full: d,
        open: rows.filter((c) => isOpen(c.status)).length,
        assigned,
        unassigned: rows.filter((c) => c.pending_confirmation).length,
        resolved: rows.filter((c) => ['Resolved', 'Closed'].includes(c.status)).length,
        total: rows.length,
      };
    })
    .sort((a, b) => b.open - a.open);

  const priorityDist = PRIORITY_BANDS.map((b) => ({
    name: b.level,
    value: all.filter((c) => c.priority_level === b.level).length,
    color: b.color,
  }));

  const categories = Object.values(CATEGORIES).map((c) => ({
    key: c.key,
    name: c.label,
    value: all.filter((x) => x.category_key === c.key).length,
    color: c.color,
  }));

  // SLA compliance over resolved tickets
  const breached = all.filter((c) => {
    if (!['Resolved', 'Closed'].includes(c.status)) {
      const band = PRIORITY_BANDS.find((b) => b.level === c.priority_level) ?? PRIORITY_BANDS.at(-1);
      const sla = CATEGORIES[c.category_key]?.slaHours?.[(c.priority_level || 'Low').toLowerCase()] ?? band.slaFallback;
      return now > new Date(c.created_at).getTime() + sla * 3600_000;
    }
    return false;
  }).length;

  const duplicateReduction = all.length
    ? Math.round((all.filter((c) => c.is_duplicate).length / all.length) * 1000) / 10
    : 0;

  const value = {
    kpis: {
      total: all.length,
      open: open.length,
      inProgress: all.filter((c) => c.status === 'In Progress').length,
      resolved: resolved.length,
      critical: open.filter((c) => c.priority_level === 'Critical').length,
      slaBreaches: breached,
      slaCompliance: all.length ? Math.round(((all.length - breached) / all.length) * 1000) / 10 : 100,
      mttrHours,
      duplicatesMerged: all.filter((c) => c.is_duplicate).length,
      duplicateReduction,
      avgConfidence:
        all.length ? Math.round((all.reduce((a, c) => a + (c.confidence || 0), 0) / all.length) * 1000) / 10 : 0,
      // Auto-assignment instrumentation — the admin sees the pipeline, not a
      // backlog waiting for a human dispatcher.
      autoAssigned: all.filter((c) => c.routing?.assigned_at).length,
      autoAssignRate: all.length
        ? Math.round((all.filter((c) => c.routing?.assigned_at).length / all.length) * 1000) / 10
        : 0,
      pendingConfirmation: all.filter((c) => c.pending_confirmation).length,
      departmentCount: DEPARTMENT_LIST.length,
      feedbackAvg:
        all.filter((c) => c.feedback_rating).length
          ? Math.round(
              (all.reduce((a, c) => a + (c.feedback_rating || 0), 0) /
                all.filter((c) => c.feedback_rating).length) * 10
            ) / 10
          : null,
    },
    trend: last7,
    statusPie,
    workload,
    priorityDist,
    categories,
    wardHeatmap: buildWards(all),
    liveFeed: all
      .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
      .slice(0, 8)
      .map((c) => ({
        id: c.id,
        display_id: c.display_id,
        category: CATEGORIES[c.category_key]?.label ?? c.category_key,
        department: c.department,
        status: c.status,
        priority: c.priority_level,
        created_at: c.created_at,
        is_duplicate: c.is_duplicate,
        officer_name: c.officer_name || null,
        pending_confirmation: Boolean(c.pending_confirmation),
      })),
    generatedAt: new Date().toISOString(),
    cached: false,
  };
  cache = { at: Date.now(), value };
  return value;
}

function buildWards(all) {
  const byWard = new Map();
  for (const c of all) {
    const w = c.ward || 'Unassigned';
    if (!byWard.has(w)) byWard.set(w, { ward: w, total: 0, open: 0, critical: 0 });
    const e = byWard.get(w);
    e.total += 1;
    if (!['Resolved', 'Closed'].includes(c.status)) e.open += 1;
    if (c.priority_level === 'Critical') e.critical += 1;
  }
  return [...byWard.values()].sort((a, b) => b.total - a.total);
}

/**
 * Routing health — proof for the admin (and the report) that assignment is
 * automatic: counts per department plus the share that never touched a human.
 */
export function routingSummary() {
  const all = db.table('complaints').find({});
  const byDepartment = DEPARTMENT_LIST.map((d) => {
    const rows = all.filter((c) => c.department === d.name);
    return {
      key: d.key,
      department: d.name,
      short: d.short,
      total: rows.length,
      open: rows.filter((c) => isOpen(c.status)).length,
      assigned: rows.filter((c) => c.status === 'Assigned').length,
      inProgress: rows.filter((c) => c.status === 'In Progress').length,
      resolved: rows.filter((c) => ['Resolved', 'Closed'].includes(c.status)).length,
      avgConfidence: rows.length
        ? Math.round((rows.reduce((a, c) => a + (c.confidence || 0), 0) / rows.length) * 1000) / 10
        : 0,
    };
  });
  const auto = all.filter((c) => c.routing?.assigned_at);
  return {
    table: Object.entries(CATEGORIES).map(([key, c]) => ({
      category: key,
      label: c.label,
      department: c.department,
      departmentKey: c.departmentKey,
    })),
    byDepartment,
    autoAssigned: auto.length,
    autoAssignRate: all.length ? Math.round((auto.length / all.length) * 1000) / 10 : 0,
    pendingConfirmation: all.filter((c) => c.pending_confirmation).length,
    fallbackDepartment: FALLBACK_DEPARTMENT,
  };
}

/** Officer-facing queue stats for the department command centre. */
export function departmentStats(department) {
  const all = db.table('complaints').find({ department });
  return {
    department,
    queue: all.filter((c) => isOpen(c.status)).length,
    assigned: all.filter((c) => c.status === 'Assigned').length,
    inProgress: all.filter((c) => c.status === 'In Progress').length,
    critical: all.filter((c) => c.priority_level === 'Critical' && !['Resolved', 'Closed'].includes(c.status)).length,
    resolvedToday: all.filter(
      (c) => (c.resolved_at || '').slice(0, 10) === new Date().toISOString().slice(0, 10)
    ).length,
    avgAgeHours: all.length
      ? Math.round(
          (all.reduce((a, c) => a + (Date.now() - new Date(c.created_at)), 0) / all.length / 3600_000) * 10
        ) / 10
      : 0,
  };
}
