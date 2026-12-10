/** Governance console (admin) — users, departments, system health, audit log. */
import React, { useEffect, useState } from 'react';
import { api } from '../lib/api.js';
import { useApp } from '../lib/store.jsx';
import Icon from '../components/Icons.jsx';
import { Skeleton, StatusBadge } from '../components/UI.jsx';
import { timeAgo } from '../lib/format.js';

export default function Governance() {
  const { toast } = useApp();
  const [health, setHealth] = useState(null);
  const [summary, setSummary] = useState(null);
  const [rows, setRows] = useState(null);

  useEffect(() => {
    (async () => {
      try {
        const [h, s, r] = await Promise.all([api.health(), api.summary(), api.listComplaints({ limit: 12 })]);
        setHealth(h); setSummary(s); setRows(r.data);
      } catch (e) { toast('Could not load governance data', e.message, 'warn'); }
    })();
  }, []); // eslint-disable-line

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <h1 className="page-title">Governance console</h1>
          <p className="page-sub">System health, department SLAs and platform audit surface.</p>
        </div>
      </div>

      <div className="grid" style={{ gridTemplateColumns: 'repeat(4,1fr)', marginBottom: 16 }}>
        {!health ? [1, 2, 3, 4].map((i) => <Skeleton key={i} h={100} />) : (
          <>
            <Kpi label="API uptime" value={`${Math.floor(health.uptime_s / 60)}m`} sub={`${health.requests} requests served`} />
            <Kpi label="Complaints stored" value={health.db.complaints.rows} sub="in-memory adapter" />
            <Kpi label="Users" value={health.db.users.rows} sub="citizens · officers · admins" />
            <Kpi label="Notifications" value={health.db.notifications.rows} sub={`${health.db.audit_log.rows} audit entries`} />
          </>
        )}
      </div>

      <div className="grid" style={{ gridTemplateColumns: 'minmax(0,1.25fr) minmax(0,1fr)', gap: 16, marginBottom: 16 }}>
        <div className="card">
          <div className="row" style={{ padding: '14px 18px', borderBottom: '1px solid var(--line)' }}>
            <b style={{ fontSize: 13.6 }}>Department SLA board</b>
            <div className="spacer" />
            <span className="tiny dim">target · open · resolved</span>
          </div>
          <table className="data">
            <thead><tr><th>Department</th><th className="right">Open</th><th className="right">Resolved</th><th>Load</th><th className="right">Share</th></tr></thead>
            <tbody>
              {(summary?.workload || []).map((w) => {
                const total = summary?.kpis.total || 1;
                const pct = Math.round((w.total / total) * 100);
                return (
                  <tr key={w.full}>
                    <td className="small" style={{ fontWeight: 600 }}>{w.full}</td>
                    <td className="right mono" style={{ color: w.open > 6 ? '#fb923c' : 'var(--txt-1)' }}>{w.open}</td>
                    <td className="right mono" style={{ color: '#6ee7b7' }}>{w.resolved}</td>
                    <td>
                      <div style={{ height: 6, borderRadius: 99, background: 'rgba(148,163,184,.14)', overflow: 'hidden' }}>
                        <div style={{ width: `${Math.min(100, (w.open / Math.max(1, w.open + w.resolved)) * 100)}%`, height: '100%', background: 'linear-gradient(90deg,#6366f1,#f97316)' }} />
                      </div>
                    </td>
                    <td className="right tiny dim">{pct}%</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        <div className="card card-pad">
          <div className="card-title">Platform guarantees</div>
          <div className="card-sub">What the system enforces at every request</div>
          {[
            ['JWT + bcrypt', 'Passwords hashed at cost 10; 7-day signed tokens; every route role-guarded.'],
            ['Validated transitions', 'Illegal lifecycle jumps are rejected server-side with a 400 and allowed set.'],
            ['Upload hardening', '8 MB cap, MIME allow-list, randomised filenames, static serving with cache headers.'],
            ['Audit trail', 'Every status change writes a status_history row with actor, remark, timestamps.'],
            ['Graceful degradation', 'If the AI engine is down, heuristic tier keeps the pipeline alive.'],
          ].map(([t, d]) => (
            <div key={t} className="row" style={{ gap: 9, alignItems: 'flex-start', padding: '8px 0', borderBottom: '1px solid rgba(148,163,184,.07)' }}>
              <Icon.shield size={14} style={{ color: '#5eead4', marginTop: 2, flex: 'none' }} />
              <div><div style={{ fontWeight: 650, fontSize: 12.7 }}>{t}</div><div className="tiny muted" style={{ lineHeight: 1.5 }}>{d}</div></div>
            </div>
          ))}
        </div>
      </div>

      <div className="card">
        <div className="row" style={{ padding: '14px 18px', borderBottom: '1px solid var(--line)' }}>
          <b style={{ fontSize: 13.6 }}>Recent audit surface</b>
          <div className="spacer" />
          <span className="tiny dim">latest 12 complaints</span>
        </div>
        <table className="data">
          <thead><tr><th>ID</th><th>Citizen</th><th>Department</th><th>Status</th><th>Tier</th><th className="right">Filed</th></tr></thead>
          <tbody>
            {(rows || []).map((c) => (
              <tr key={c.id}>
                <td className="mono dim">{c.display_id}</td>
                <td className="small">{c.citizen_name}</td>
                <td className="small muted">{c.department.replace(/ &.*/, '')}</td>
                <td><StatusBadge status={c.status} /></td>
                <td className="tiny dim mono">{c.ai_tier || '—'}</td>
                <td className="right tiny dim">{timeAgo(c.created_at)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function Kpi({ label, value, sub }) {
  return (
    <div className="card kpi">
      <div className="kpi-label">{label}</div>
      <div className="kpi-value" style={{ fontSize: 26 }}>{value}</div>
      <div className="kpi-hint">{sub}</div>
    </div>
  );
}
