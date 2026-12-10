/**
 * Officer command centre — the departmental work queue.
 *
 * Everything here arrived automatically: complaints are routed by category, so
 * this page has no "accept / assign" step. The officer's job is to move the
 * ticket forward (Assigned → In Progress → Resolved) and leave remarks.
 */
import React, { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../lib/api.js';
import { useApp } from '../lib/store.jsx';
import Icon from '../components/Icons.jsx';
import { CategoryBadge, StatusBadge, Skeleton, Thumb, EmptyState } from '../components/UI.jsx';
import { cat, timeAgo, slaCountdown, PRIORITY_META } from '../lib/format.js';
import { departmentOf } from '../lib/departments.js';

const SORTS = {
  priority: (a, b) => (b.priority_score || 0) - (a.priority_score || 0),
  newest: (a, b) => new Date(b.created_at) - new Date(a.created_at),
  oldest: (a, b) => new Date(a.created_at) - new Date(b.created_at),
  sla: (a, b) => new Date(a.sla_due_at) - new Date(b.sla_due_at),
};

const FILTERS = [
  { key: '', label: 'All open', test: (c) => !['Resolved', 'Closed'].includes(c.status) },
  { key: 'Assigned', label: 'New', test: (c) => c.status === 'Assigned' },
  { key: 'In Progress', label: 'In progress', test: (c) => c.status === 'In Progress' },
  { key: 'Resolved', label: 'Resolved', test: (c) => ['Resolved', 'Closed'].includes(c.status) },
  { key: 'all', label: 'Everything', test: () => true },
];

/** Quick action → status + a sensible default remark (officer can edit it). */
const QUICK = {
  Assigned: { to: 'In Progress', label: 'Start work', remark: 'Crew dispatched to the site' },
  'In Progress': { to: 'Resolved', label: 'Mark resolved', remark: 'Work completed and verified on site' },
  Resolved: { to: 'Closed', label: 'Close ticket', remark: 'Citizen confirmed the fix' },
};

export default function OfficerDashboard() {
  const { user, toast, socket } = useApp();
  const nav = useNavigate();
  const [rows, setRows] = useState(null);
  const [stats, setStats] = useState(null);
  const [filter, setFilter] = useState('');
  const [sort, setSort] = useState('priority');
  const [q, setQ] = useState('');
  const [acting, setActing] = useState(null);
  const [remark, setRemark] = useState('');
  const [busy, setBusy] = useState(false);

  const load = async () => {
    try {
      const [r, s] = await Promise.all([api.listComplaints({ limit: 100 }), api.departmentStats()]);
      setRows(r.data);
      setStats(s);
    } catch (e) { toast('Load failed', e.message, 'error'); }
  };
  useEffect(() => { load(); }, []); // eslint-disable-line
  useEffect(() => {
    if (!socket) return;
    const h = () => load();
    socket.on('new_complaint', h); socket.on('status_update', h);
    return () => { socket.off('new_complaint', h); socket.off('status_update', h); };
  }, [socket]); // eslint-disable-line

  const visible = useMemo(() => {
    const f = FILTERS.find((x) => x.key === filter) || FILTERS[0];
    const term = q.trim().toLowerCase();
    return (rows || [])
      .filter(f.test)
      .filter((c) => !term || `${c.display_id} ${c.description} ${c.address} ${c.category_key}`.toLowerCase().includes(term))
      .slice()
      .sort(SORTS[sort]);
  }, [rows, filter, sort, q]);

  const openAction = (c) => {
    const step = QUICK[c.status];
    if (!step) return;
    setActing({ complaint: c, ...step });
    setRemark(step.remark);
  };

  const commit = async () => {
    if (!acting) return;
    setBusy(true);
    try {
      await api.updateStatus(acting.complaint.id, acting.to, remark.trim() || acting.remark);
      toast(`${acting.complaint.display_id} → ${acting.to}`, 'Citizen notified in realtime', 'ok');
      setActing(null); setRemark('');
      load();
    } catch (e) { toast('Update failed', e.message, 'error'); }
    finally { setBusy(false); }
  };

  const newCount = (rows || []).filter((c) => c.status === 'Assigned').length;

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <div className="badge" style={{ background: 'rgba(99,102,241,.14)', color: '#c7d2fe', borderColor: 'rgba(99,102,241,.3)', marginBottom: 8 }}>
            <Icon.shield size={12} /> {user?.department} · officer portal
          </div>
          <h1 className="page-title">Work queue</h1>
          <p className="page-sub">
            Complaints routed to your department by AI — newest first by urgency. Nothing here needs an admin to assign it.
          </p>
        </div>
        <button className="btn btn-ghost btn-sm" onClick={load}><Icon.refresh size={14} /> Refresh</button>
      </div>

      <div className="grid" style={{ gridTemplateColumns: 'repeat(4,1fr)', marginBottom: 18 }}>
        <div className="card kpi"><div className="kpi-label">Open tickets</div><div className="kpi-value">{stats ? stats.queue : '—'}</div><div className="kpi-hint">assigned + in progress</div></div>
        <div className="card kpi"><div className="kpi-label">New for you</div><div className="kpi-value" style={{ color: '#a78bfa' }}>{rows ? newCount : '—'}</div><div className="kpi-hint">not started yet</div></div>
        <div className="card kpi"><div className="kpi-label">Critical</div><div className="kpi-value" style={{ color: '#ef4444' }}>{stats ? stats.critical : '—'}</div><div className="kpi-hint">SLA ≤ 4 h</div></div>
        <div className="card kpi"><div className="kpi-label">Resolved today</div><div className="kpi-value" style={{ color: '#34d399' }}>{stats ? stats.resolvedToday : '—'}</div><div className="kpi-hint">closed by your team</div></div>
      </div>

      <div className="card">
        <div className="row wrap" style={{ padding: '14px 18px', borderBottom: '1px solid var(--line)', gap: 10 }}>
          {FILTERS.map((f) => (
            <button key={`f-${f.key || 'all'}`} className={`chip ${filter === f.key ? 'on' : ''}`} onClick={() => setFilter(f.key)}>
              {f.label}{f.key === 'Assigned' && newCount ? ` · ${newCount}` : ''}
            </button>
          ))}
          <div className="spacer" />
          <div className="search" style={{ minWidth: 200, maxWidth: 260 }}>
            <Icon.search size={14} />
            <input placeholder="Filter this queue…" value={q} onChange={(e) => setQ(e.target.value)} />
          </div>
          <select value={sort} onChange={(e) => setSort(e.target.value)} style={{ width: 168, padding: '7px 10px', fontSize: 12.5 }}>
            <option value="priority">Sort: priority score</option>
            <option value="sla">Sort: SLA urgency</option>
            <option value="newest">Sort: newest first</option>
            <option value="oldest">Sort: oldest first</option>
          </select>
        </div>

        {!rows && <div className="card-pad"><Skeleton h={70} style={{ marginBottom: 10 }} /><Skeleton h={70} style={{ marginBottom: 10 }} /><Skeleton h={70} /></div>}
        {rows && visible.length === 0 && (
          <EmptyState
            title="Queue is clear"
            body={`No complaints in this view. Anything a citizen reports as ${['pothole', 'garbage', 'footpath'].map((k) => cat(k).short).join(' / ')} for your department appears here the second it is submitted.`}
          />
        )}

        {visible.map((c) => {
          const sla = slaCountdown(c.sla_due_at);
          const pm = PRIORITY_META[c.priority_level] || PRIORITY_META.Low;
          const crit = c.priority_level === 'Critical';
          const step = QUICK[c.status];
          return (
            <div key={c.id} style={{
              display: 'grid', gridTemplateColumns: '62px 1fr 112px 126px 150px', gap: 14, alignItems: 'center',
              padding: '13px 18px', borderBottom: '1px solid rgba(148,163,184,.07)',
              borderLeft: crit ? '3px solid rgba(239,68,68,.7)' : '3px solid transparent',
            }}>
              <div onClick={() => nav(`/app/complaints/${c.id}`)} style={{ cursor: 'pointer' }}><Thumb src={c.image_url} size={62} /></div>
              <div style={{ minWidth: 0, cursor: 'pointer' }} onClick={() => nav(`/app/complaints/${c.id}`)}>
                <div className="row" style={{ gap: 8 }}>
                  <span className="mono tiny dim">{c.display_id}</span>
                  <CategoryBadge categoryKey={c.category_key} size="sm" />
                  {c.is_duplicate && <span className="badge" style={{ background: 'rgba(245,158,11,.13)', color: '#fbbf24', borderColor: 'rgba(245,158,11,.32)', fontSize: 10 }}>↳ {c.duplicate_of}</span>}
                </div>
                <div style={{ fontSize: 13.2, margin: '3px 0 2px', fontWeight: 550, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                  {c.description || cat(c.category_key).label}
                </div>
                <div className="row wrap" style={{ gap: 12 }}>
                  <span className="tiny dim"><Icon.pin size={11} style={{ verticalAlign: -1 }} /> {c.address || c.ward || 'Pune'}</span>
                  <span className="tiny dim">{timeAgo(c.created_at)}</span>
                  <span className="tiny dim">conf {(c.confidence * 100).toFixed(0)}%</span>
                  {c.last_remark && <span className="tiny dim" style={{ maxWidth: 260, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>“{c.last_remark}”</span>}
                </div>
              </div>
              <div>
                <div className="row" style={{ gap: 6 }}>
                  <div style={{ flex: 1, height: 6, borderRadius: 99, background: 'rgba(148,163,184,.15)', overflow: 'hidden' }}>
                    <div style={{ width: `${c.priority_score}%`, height: '100%', background: pm.color }} />
                  </div>
                  <span className="mono tiny" style={{ fontWeight: 700, color: pm.color }}>{c.priority_score}</span>
                </div>
                <div className="tiny dim" style={{ marginTop: 3 }}>{c.priority_level}</div>
              </div>
              <div>
                <StatusBadge status={c.status} />
                {sla && !['Resolved', 'Closed'].includes(c.status) && (
                  <div className="tiny" style={{ marginTop: 4, color: sla.breached ? '#f87171' : 'var(--txt-3)', fontWeight: sla.breached ? 700 : 400 }}>{sla.label}</div>
                )}
              </div>
              <div className="row" style={{ gap: 6, justifyContent: 'flex-end' }}>
                {step ? (
                  <button className="btn btn-primary btn-sm" style={{ whiteSpace: 'nowrap' }} onClick={() => openAction(c)}>{step.label}</button>
                ) : (
                  <button className="btn btn-ghost btn-sm" onClick={() => nav(`/app/complaints/${c.id}`)}>View</button>
                )}
                <button className="btn btn-ghost btn-sm" style={{ padding: '6px 8px' }} onClick={() => nav(`/app/complaints/${c.id}`)} title="Open detail">
                  <Icon.arrowRight size={13} />
                </button>
              </div>
            </div>
          );
        })}
      </div>

      {/* inline action sheet — status + remark in one place */}
      {acting && (
        <div
          onClick={() => !busy && setActing(null)}
          style={{ position: 'fixed', inset: 0, background: 'rgba(4,8,16,.66)', zIndex: 90, display: 'grid', placeItems: 'center', padding: 20 }}
        >
          <div className="card card-pad" onClick={(e) => e.stopPropagation()} style={{ width: '100%', maxWidth: 460 }}>
            <div className="row" style={{ justifyContent: 'space-between', marginBottom: 6 }}>
              <div className="card-title" style={{ marginBottom: 0 }}>{acting.label}</div>
              <button className="btn btn-ghost btn-sm" style={{ padding: 6 }} onClick={() => setActing(null)}><Icon.x size={14} /></button>
            </div>
            <p className="card-sub">
              {acting.complaint.display_id} · {cat(acting.complaint.category_key).label} → {departmentOf(acting.complaint.category_key)}
            </p>
            <label className="field"><span>Remark for the citizen (they see this live)</span>
              <textarea rows={3} value={remark} onChange={(e) => setRemark(e.target.value)} />
            </label>
            <div className="row" style={{ gap: 8 }}>
              <button className="btn btn-ghost" style={{ flex: 1 }} onClick={() => setActing(null)} disabled={busy}>Cancel</button>
              <button className="btn btn-primary" style={{ flex: 2 }} onClick={commit} disabled={busy}>
                {busy ? 'Saving…' : `Set status: ${acting.to}`}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
