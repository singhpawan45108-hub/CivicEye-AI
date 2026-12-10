/**
 * CivicEye AI — Domain constants & taxonomy
 * Single source of truth shared across the AI engine, routing layer and UI.
 * @module constants
 */

/**
 * Municipal department master list.
 *
 * This is the *deployment* routing map requested for the live system: every
 * civic category is owned by exactly one operating department, so a complaint
 * never waits in an admin queue.
 *
 *   Pothole / road damage  → Road & Infrastructure
 *   Garbage / waste        → Road & Infrastructure
 *   Footpath encroachment  → Road & Infrastructure
 *   Broken streetlight     → Electrical & Streetlight
 *   Water leakage          → Water Supply
 *   Blocked drainage       → Drainage
 *
 * Order here drives the routing table, the admin monitoring grid, the officer
 * seed accounts and the client-side department chips, so all four always agree.
 */
export const DEPARTMENTS = {
  road: {
    key: 'road',
    name: 'Road & Infrastructure',
    short: 'Roads',
    scope: 'Potholes, road damage, garbage & waste, footpath encroachment',
    email: 'road@civiceye.in',
  },
  electrical: {
    key: 'electrical',
    name: 'Electrical & Streetlight',
    short: 'Streetlight',
    scope: 'Streetlights, lamp posts, dark stretches',
    email: 'electrical@civiceye.in',
  },
  water: {
    key: 'water',
    name: 'Water Supply',
    short: 'Water',
    scope: 'Pipeline leaks, valve bursts, supply outages',
    email: 'water@civiceye.in',
  },
  drainage: {
    key: 'drainage',
    name: 'Drainage',
    short: 'Drainage',
    scope: 'Blocked drains, sewage overflow, storm water',
    email: 'drainage@civiceye.in',
  },
};

export const DEPARTMENT_LIST = Object.values(DEPARTMENTS);
export const DEPARTMENT_NAMES = DEPARTMENT_LIST.map((d) => d.name);

/** Central pool that receives anything the routing table cannot place. */
export const FALLBACK_DEPARTMENT = 'Central Grievance Cell';

/** Supported civic categories (canonical taxonomy informed by PMC/ MoHUA datasets). */
export const CATEGORIES = {
  pothole: {
    key: 'pothole',
    label: 'Pothole / Road Damage',
    department: 'Road & Infrastructure',
    departmentKey: 'road',
    severity: 75,
    icon: 'cone',
    color: '#f97316',
    slaHours: { critical: 4, high: 12, medium: 48, low: 96 },
  },
  garbage: {
    key: 'garbage',
    label: 'Garbage / Waste',
    department: 'Road & Infrastructure',
    departmentKey: 'road',
    severity: 65,
    icon: 'trash',
    color: '#16a34a',
    slaHours: { critical: 4, high: 8, medium: 24, low: 72 },
  },
  footpath: {
    key: 'footpath',
    label: 'Footpath Encroachment',
    department: 'Road & Infrastructure',
    departmentKey: 'road',
    severity: 50,
    icon: 'footprints',
    color: '#a855f7',
    slaHours: { critical: 12, high: 36, medium: 96, low: 168 },
  },
  streetlight: {
    key: 'streetlight',
    label: 'Damaged Streetlight',
    department: 'Electrical & Streetlight',
    departmentKey: 'electrical',
    severity: 55,
    icon: 'lightbulb',
    color: '#eab308',
    slaHours: { critical: 6, high: 24, medium: 72, low: 120 },
  },
  water_leak: {
    key: 'water_leak',
    label: 'Water Leakage',
    department: 'Water Supply',
    departmentKey: 'water',
    severity: 85,
    icon: 'droplet',
    color: '#2563eb',
    slaHours: { critical: 2, high: 6, medium: 12, low: 24 },
  },
  drainage: {
    key: 'drainage',
    label: 'Blocked Drainage',
    department: 'Drainage',
    departmentKey: 'drainage',
    severity: 80,
    icon: 'waves',
    color: '#0891b2',
    slaHours: { critical: 3, high: 8, medium: 24, low: 48 },
  },
};

export const CATEGORY_LIST = Object.values(CATEGORIES);
export const CATEGORY_KEYS = Object.keys(CATEGORIES);

/**
 * Deterministic O(1) category → department routing map (pure function of category).
 * This is the table the auto-assignment pipeline consults on every submission —
 * no admin, no queue, no manual step.
 */
export const DEPARTMENT_MAP = Object.fromEntries(
  Object.entries(CATEGORIES).map(([k, v]) => [k, v.department])
);

/** Resolve a category key to the owning department name (fallback: central pool). */
export function departmentFor(categoryKey) {
  return CATEGORIES[categoryKey]?.department || FALLBACK_DEPARTMENT;
}

/** True when the given department is one of the four operating departments. */
export const isOperatingDepartment = (name) => DEPARTMENT_NAMES.includes(name);

/** Priority bands (paper Eq. 3 thresholds). */
export const PRIORITY_BANDS = [
  { level: 'Critical', min: 80, color: '#dc2626', slaFallback: 4 },
  { level: 'High', min: 65, color: '#ea580c', slaFallback: 12 },
  { level: 'Medium', min: 45, color: '#ca8a04', slaFallback: 48 },
  { level: 'Low', min: 0, color: '#64748b', slaFallback: 96 },
];

/**
 * Complaint lifecycle. Transitions are validated server-side.
 *
 * A complaint is born 'Assigned' whenever the AI routed it with confidence —
 * auto-assignment IS the assignment. 'Open' survives only for the rare case
 * where classification could not be trusted and the citizen must confirm the
 * category before routing (pending_confirmation = true).
 */
export const STATUSES = ['Open', 'Assigned', 'In Progress', 'Resolved', 'Closed'];
export const STATUS_TRANSITIONS = {
  Open: ['Assigned'],
  Assigned: ['In Progress', 'Open'],
  'In Progress': ['Resolved', 'Assigned'],
  Resolved: ['Closed', 'In Progress'],
  Closed: [],
};

/** Statuses that mean "still somebody's job". */
export const OPEN_STATUSES = ['Open', 'Assigned', 'In Progress'];
export const isOpen = (status) => OPEN_STATUSES.includes(status);

export const ROLES = { CITIZEN: 'citizen', OFFICER: 'officer', ADMIN: 'admin' };

/**
 * Auto-assignment contract.
 *
 *   confidence >= AUTO_ASSIGN_MIN_CONFIDENCE and gate not fired
 *        → route to department + status 'Assigned'
 *   otherwise
 *        → status 'Open', pending_confirmation = true, citizen asked to confirm
 *
 * The threshold is deliberately conservative: routing a water leak to the roads
 * department is worse than asking one question in the citizen app.
 */
export const AUTO_ASSIGN_MIN_CONFIDENCE = Number(process.env.AUTO_ASSIGN_MIN_CONFIDENCE || 0.45);

/**
 * Priority score — transparent additive model (paper Eq. 3):
 *   P = Bc + Cb + Lb + Db, bounded to [0,100]
 * @param {object} p
 * @param {string} p.category      canonical category key
 * @param {number} p.confidence    classifier confidence in [0,1]
 * @param {number} p.nearbyCount   open complaints of same category within 500 m
 * @param {boolean} p.hasDuplicate duplicate flagged in cluster
 * @returns {{score:number, level:string, breakdown:{base:number,confidence:number,density:number,duplicate:number}}}
 */
export function computePriority({ category, confidence = 0.9, nearbyCount = 0, hasDuplicate = false }) {
  const base = CATEGORIES[category]?.severity ?? 50;
  const confidenceBonus = Math.max(0, Math.min(10, (confidence - 0.85) * 40));
  const densityBonus = nearbyCount >= 5 ? 8 : nearbyCount >= 2 ? 5 : nearbyCount === 1 ? 2 : 0;
  const duplicateBonus = hasDuplicate ? 5 : 0;
  let score = base + confidenceBonus + densityBonus + duplicateBonus;
  score = Math.round(Math.max(0, Math.min(100, score)) * 10) / 10;
  const band = PRIORITY_BANDS.find((b) => score >= b.min) ?? PRIORITY_BANDS.at(-1);
  return {
    score,
    level: band.level,
    breakdown: {
      base,
      confidence: Math.round(confidenceBonus * 10) / 10,
      density: densityBonus,
      duplicate: duplicateBonus,
    },
  };
}

/** Haversine great-circle distance in metres (R = 6 371 000 m). */
export function haversine(lat1, lon1, lat2, lon2) {
  const R = 6371000;
  const toRad = (d) => (d * Math.PI) / 180;
  const dPhi = toRad(lat2 - lat1);
  const dLambda = toRad(lon2 - lon1);
  const a =
    Math.sin(dPhi / 2) ** 2 +
    Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLambda / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(a));
}
