/**
 * Thin API client: JSON fetch + bearer token + typed error surfaces.
 * All calls go through the Vite proxy (/api → :5000) in dev and hit the same
 * origin in production, so no CORS handling is needed in the browser.
 */
const TOKEN_KEY = 'civiceye.token';


export const getToken = () => sessionStorage.getItem(TOKEN_KEY);
export const setToken = (t) => (t ? sessionStorage.setItem(TOKEN_KEY, t) : sessionStorage.removeItem(TOKEN_KEY));
export class ApiError extends Error {
  constructor(status, code, message, details) {
    super(message);
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

async function request(path, { method = 'GET', body, form, headers = {}, signal } = {}) {
  const opts = { method, headers: { ...headers }, signal };
  const token = getToken();
  if (token) opts.headers.Authorization = `Bearer ${token}`;
  if (form) {
    opts.body = form;
  } else if (body !== undefined) {
    opts.headers['Content-Type'] = 'application/json';
    opts.body = JSON.stringify(body);
  }
  const res = await fetch(`/api${path}`, opts);
  const text = await res.text();
  let data = null;
  try { data = text ? JSON.parse(text) : null; } catch { data = null; }
  if (!res.ok) {
    const e = data?.error || {};
    if (res.status === 401 && !path.startsWith('/auth/login')) {
      setToken(null);
      window.dispatchEvent(new CustomEvent('civiceye:logout'));
    }
    throw new ApiError(res.status, e.code || 'ERROR', e.message || `Request failed (${res.status})`, e.details);
  }
  return data;
}

export const api = {
  // auth
  login: (email, password) => request('/auth/login', { method: 'POST', body: { email, password } }),
  register: (payload) => request('/auth/register', { method: 'POST', body: payload }),
  me: () => request('/auth/me'),
  updateMe: (patch) => request('/auth/me', { method: 'PATCH', body: patch }),

  // complaints
  listComplaints: (params = {}) => {
    const q = new URLSearchParams(Object.entries(params).filter(([, v]) => v !== '' && v != null));
    return request(`/complaints?${q}`);
  },
  getComplaint: (id) => request(`/complaints/${id}`),
  // Dry-run classification + routing decision (nothing is saved).
  analyzeComplaint: (form) => request('/complaints/analyze', { method: 'POST', form }),
  createComplaint: (form) => request('/complaints', { method: 'POST', form }),
  // Citizen answers the "which category is this?" prompt.
  confirmComplaint: (id, category) => request(`/complaints/${id}/confirm`, { method: 'POST', body: { category } }),
  updateStatus: (id, status, remark) => request(`/complaints/${id}/status`, { method: 'PATCH', body: { status, remark } }),
  addRemark: (id, remark) => request(`/complaints/${id}/remarks`, { method: 'POST', body: { remark } }),
  mergeDuplicate: (id, parentId) => request(`/complaints/${id}/merge`, { method: 'POST', body: { parentId } }),
  feedback: (id, rating, comment) => request(`/complaints/${id}/feedback`, { method: 'POST', body: { rating, comment } }),
  reopen: (id, reason) => request(`/complaints/${id}/reopen`, { method: 'POST', body: { reason } }),

  // analytics & system
  summary: () => request('/analytics/summary'),
  departmentStats: (department) => request(`/analytics/department${department ? `?department=${encodeURIComponent(department)}` : ''}`),
  routingHealth: () => request('/analytics/routing'),
  notifications: () => request('/notifications'),
  markRead: (ids) => request('/notifications/read', { method: 'POST', body: { ids } }),
  taxonomy: () => request('/system/taxonomy'),
  aiHealth: () => request('/system/ai-health'),
  health: () => request('/system/health'),
};
