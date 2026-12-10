/** App chrome: sidebar navigation, top bar, live notifications and AI status. */
import React, { useState } from 'react';
import { NavLink, useLocation, useNavigate, Outlet } from 'react-router-dom';
import { useApp } from '../lib/store.jsx';
import Icon from './Icons.jsx';
import { initials, timeAgo } from '../lib/format.js';
import { Toasts } from './UI.jsx';

const NAV = {
  citizen: [
    { to: '/app', label: 'Dashboard', icon: 'dashboard', end: true },
    { to: '/app/report', label: 'Report Issue', icon: 'report' },
    { to: '/app/complaints', label: 'My Complaints', icon: 'list' },
    { to: '/app/map', label: 'City Map', icon: 'pin' },
    { to: '/app/insights', label: 'AI Insights', icon: 'sparkle' },
  ],
  officer: [
    { to: '/app', label: 'Work Queue', icon: 'layers', end: true },
    { to: '/app/complaints', label: 'Department Tickets', icon: 'list' },
    { to: '/app/map', label: 'Ward Map', icon: 'pin' },
    { to: '/app/insights', label: 'AI Insights', icon: 'sparkle' },
  ],
  admin: [
    { to: '/app', label: 'Monitoring', icon: 'chart', end: true },
    { to: '/app/queue', label: 'All Complaints', icon: 'list' },
    { to: '/app/map', label: 'City Map', icon: 'pin' },
    { to: '/app/insights', label: 'AI Insights', icon: 'sparkle' },
    { to: '/app/admin', label: 'Governance', icon: 'shield' },
  ],
};

export default function Layout() {
  const { user, logout, aiStatus, notifications, unread, markAllRead } = useApp();
  const [bell, setBell] = useState(false);
  const [q, setQ] = useState('');
  const nav = useNavigate();
  const loc = useLocation();
  const items = NAV[user?.role] || NAV.citizen;
  const roleLabel = { citizen: 'Citizen portal', officer: user?.department || 'Officer', admin: 'Administrator' }[user?.role];

  return (
    <>
      <div className="app-shell">
        <aside className="sidebar">
          <div className="brand">
            <div className="brand-mark">
              <svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2">
                <circle cx="12" cy="12" r="7.5" /><circle cx="12" cy="12" r="2.4" fill="#fff" stroke="none" />
                <path d="M12 1.5v3M12 19.5v3M1.5 12h3M19.5 12h3" strokeLinecap="round" />
              </svg>
            </div>
            <div>
              <div className="brand-name">CivicEye <span style={{ color: 'var(--brand-2)' }}>AI</span></div>
              <div className="brand-sub">Civic Intelligence</div>
            </div>
          </div>

          <div className="nav-label">{roleLabel}</div>
          {items.map((it) => {
            const I = Icon[it.icon];
            return (
              <NavLink key={it.to} to={it.to} end={it.end}
                className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
                <I size={17} /><span>{it.label}</span>
              </NavLink>
            );
          })}

          <div className="sidebar-foot">
            <div className="ai-pill">
              <span className={`dot ${aiStatus.available === false ? 'off' : 'pulse'}`} />
              <span>
                AI engine · {aiStatus.available === false ? 'heuristic mode' : aiStatus.load_ms ? `CLIP ${Math.round(aiStatus.load_ms)}ms` : 'online'}
              </span>
            </div>
            <div className="user-chip" style={{ marginTop: 8 }}>
              <div className="avatar">{initials(user?.name)}</div>
              <div style={{ minWidth: 0, flex: 1 }}>
                <div style={{ fontWeight: 700, fontSize: 12.8, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{user?.name}</div>
                <div className="tiny dim" style={{ textTransform: 'capitalize' }}>{user?.role}</div>
              </div>
              <button className="btn btn-ghost btn-sm" onClick={logout} title="Sign out" style={{ padding: 6 }}>
                <Icon.logout size={14} />
              </button>
            </div>
          </div>
        </aside>

        <div className="app-main">
          <div className="topbar">
            <div className="search">
              <Icon.search size={15} />
              <input
                placeholder="Search complaints, wards, CMP-IDs…"
                value={q}
                onChange={(e) => setQ(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && q.trim()) nav(`/app/queue?q=${encodeURIComponent(q.trim())}`);
                }}
              />
            </div>
            <div className="spacer" />
            <div className="row" style={{ gap: 10 }}>
              <span className="badge" style={{ background: 'rgba(52,211,153,.12)', color: '#6ee7b7', borderColor: 'rgba(52,211,153,.3)' }}>
                <span className="dot" style={{ width: 6, height: 6 }} /> Live
              </span>
              {user?.role === 'citizen' && (
                <button className="btn btn-primary btn-sm" onClick={() => nav('/app/report')}>
                  <Icon.camera size={14} /> Report an issue
                </button>
              )}
              <div style={{ position: 'relative' }}>
                <button className="btn btn-ghost btn-sm" style={{ padding: 8 }} onClick={() => setBell((b) => !b)}>
                  <Icon.bell size={16} />
                  {unread > 0 && (
                    <span style={{
                      position: 'absolute', top: 2, right: 2, background: 'var(--danger)', color: '#fff',
                      borderRadius: 99, fontSize: 9.5, fontWeight: 800, minWidth: 15, height: 15,
                      display: 'grid', placeItems: 'center', padding: '0 3px',
                    }}>{unread > 9 ? '9+' : unread}</span>
                  )}
                </button>
                {bell && (
                  <div className="card" style={{ position: 'absolute', right: 0, top: 44, width: 340, zIndex: 50, overflow: 'hidden' }}>
                    <div className="row" style={{ padding: '12px 14px', borderBottom: '1px solid var(--line)' }}>
                      <b style={{ fontSize: 13 }}>Notifications</b>
                      <div className="spacer" />
                      <button className="btn btn-ghost btn-sm" onClick={markAllRead}>Mark read</button>
                    </div>
                    <div style={{ maxHeight: 340, overflowY: 'auto' }}>
                      {notifications.length === 0 && <div className="empty small" style={{ padding: 24 }}>You're all caught up.</div>}
                      {notifications.map((n) => (
                        <div key={n.id} style={{
                          padding: '11px 14px', borderBottom: '1px solid rgba(148,163,184,.07)',
                          background: n.read ? 'transparent' : 'rgba(99,102,241,.06)',
                        }}>
                          <div style={{ fontWeight: 650, fontSize: 12.8 }}>{n.title}</div>
                          <div className="tiny muted" style={{ marginTop: 2 }}>{n.body}</div>
                          <div className="tiny dim" style={{ marginTop: 4 }}>{timeAgo(n.created_at)}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>

          <Outlet />
        </div>
      </div>
      <Toasts />
      {loc.pathname === '/app/report' && null}
    </>
  );
}
