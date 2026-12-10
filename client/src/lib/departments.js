/**
 * Shared client-side taxonomy — mirrors server/src/constants.js exactly.
 * Any change to a department name or a category→department rule belongs in
 * both files (the server remains the authority; this copy only drives labels).
 */

export const DEPARTMENTS = {
  road: { key: 'road', name: 'Road & Infrastructure', short: 'Roads', email: 'road@civiceye.in' },
  electrical: { key: 'electrical', name: 'Electrical & Streetlight', short: 'Streetlight', email: 'electrical@civiceye.in' },
  water: { key: 'water', name: 'Water Supply', short: 'Water', email: 'water@civiceye.in' },
  drainage: { key: 'drainage', name: 'Drainage', short: 'Drainage', email: 'drainage@civiceye.in' },
};

export const DEPARTMENT_LIST = Object.values(DEPARTMENTS);

export const FALLBACK_DEPARTMENT = 'Central Grievance Cell';

/** Category catalogue — order drives the confirmation picker and the chips. */
export const CATEGORY_LIST = [
  { key: 'pothole', label: 'Pothole / Road Damage', short: 'Pothole', department: 'Road & Infrastructure', icon: '▲' },
  { key: 'garbage', label: 'Garbage / Waste', short: 'Garbage', department: 'Road & Infrastructure', icon: '◆' },
  { key: 'footpath', label: 'Footpath Encroachment', short: 'Footpath', department: 'Road & Infrastructure', icon: '▪' },
  { key: 'streetlight', label: 'Damaged Streetlight', short: 'Streetlight', department: 'Electrical & Streetlight', icon: '✦' },
  { key: 'water_leak', label: 'Water Leakage', short: 'Water Leak', department: 'Water Supply', icon: '●' },
  { key: 'drainage', label: 'Blocked Drainage', short: 'Drainage', department: 'Drainage', icon: '≈' },
];

export const CATEGORY_TO_DEPARTMENT = Object.fromEntries(
  CATEGORY_LIST.map((c) => [c.key, c.department])
);

export const departmentOf = (categoryKey) => CATEGORY_TO_DEPARTMENT[categoryKey] || FALLBACK_DEPARTMENT;
export const departmentShort = (name) => DEPARTMENT_LIST.find((d) => d.name === name)?.short || name;
export const isKnownCategory = (key) => Boolean(CATEGORY_TO_DEPARTMENT[key]);

/** Human sentence for the routing that just happened — used in success banners. */
export function routingSentence({ categoryKey, department, officerName, status }) {
  const cat = CATEGORY_LIST.find((c) => c.key === categoryKey);
  if (status === 'Open') return 'Waiting for you to confirm the category — that is the only step left.';
  return `${cat?.label || categoryKey} → ${department}${officerName ? ` · ${officerName}` : ''}. Straight to the department work queue.`;
}
