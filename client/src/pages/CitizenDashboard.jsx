/**
 * Citizen dashboard — simple, three things only:
 *   1. report an issue (one button)
 *   2. see my complaints and where each one is
 *   3. act on the one thing that needs me (confirm a category / rate a fix)
 */
import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { api } from '../lib/api.js';
import { useApp } from '../lib/store.jsx';
import Icon from '../components/Icons.jsx';
import { CategoryBadge, EmptyState, Skeleton, StatusBadge, Thumb } from '../components/UI.jsx';
import { cat, timeAgo, slaCountdown } from '../lib/format.js';

export default function CitizenDashboard() {
  const { user, toast } = useApp();
  const nav = useNavigate();
  const [data, setData] = useState(null);
  const [filter, setFilter] = useState('');

  const load = async () => {
    try { setData(await api.listComplaints({ limit: 50 })); }
    catch (e) { toast('Could not load your complaints', e.message, 'error'); }
  };
  useEffect(() => { load(); }, []); // eslint-disable-line

  const all = data?.data || [];
  const rows = all.filter((c) => !filter || c.status === filter);
  const pending = all.filter((c) => c.pending_confirmation);
  const open = all.filter((c) => !['Resolved', 'Closed'].includes(c.status));

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <h1 className="page-title">Hello, {user?.name?.split(' ')[0]}</h1>
          <p className="page-sub">
            {open.length === 0
              ? 'No open complaints. Spotted something on your street? One photo is enough.'
              : `${open.length} complaint${open.length > 1 ? 's' : ''} in progress · you will be notified at every step.`}
          </p>
        </div>
        <Link to="/app/report" className="btn btn-primary"><Icon.camera size={15} /> Report an issue</Link>
      </div>

      {pending.length > 0 && (
        <div className="card card-pad" style={{ marginBottom: 16, borderColor: 'rgba(245,158,11,.5)' }}>
          <div className="row" style={{ gap: 10, marginBottom: 8 }}>
            <Icon.alert size={17} style={{ color: '#fbbf24' }} />
            <b style={{ fontSize: 13.6 }}>One quick thing from you</b>
          </div>
          <p className="card-sub" style={{ marginBottom: 10 }}>
            We could not read {pending.length > 1 ? `${pending.length} photos` : 'one photo'} with confidence. Pick the category and it goes straight to the right department.
          </p>
          {pending.map((c) => (
            <button key={c.id} className="btn btn-ghost btn-sm" style={{ marginRight: 8 }} onClick={() => nav(`/app/complaints/${c.id}`)}>
              {c.display_id} — choose category <Icon.arrowRight size={12} />
            </button>
          ))}
        </div>
      )}

      <div className="grid" style={{ gridTemplateColumns: 'repeat(3,1fr)', marginBottom: 18 }}>
        {[
          { l: 'My reports', v: all.length, h: 'all time' },
          { l: 'Being fixed now', v: open.length, h: 'with the department', a: '#f59e0b' },
          { l: 'Resolved', v: all.filter((c) => ['Resolved', 'Closed'].includes(c.status)).length, h: 'done', a: '#34d399' },
        ].map((k) => (
          <div key={k.l} className="card kpi">
            <div className="kpi-label">{k.l}</div>
            <div className="kpi-value" style={k.a ? { color: k.a } : undefined}>{data ? k.v : <Skeleton h={30} w={44} />}</div>
            <div className="kpi-hint">{k.h}</div>
          </div>
        ))}
      </div>

      <div className="card">
        <div className="row" style={{ padding: '16px 18px', borderBottom: '1px solid var(--line)', flexWrap: 'wrap', gap: 8 }}>
          <div>
            <div className="card-title" style={{ marginBottom: 0 }}>My complaints</div>
            <div className="tiny dim">Newest first · status updates arrive live</div>
          </div>
          <div className="spacer" />
          <div className="row" style={{ gap: 6, flexWrap: 'wrap' }}>
            {[['', 'All'], ['Assigned', 'New'], ['In Progress', 'Being fixed'], ['Resolved', 'Resolved']].map(([k, label]) => (
              <button key={k || 'all'} className={`chip ${filter === k ? 'on' : ''}`} onClick={() => setFilter(k)}>{label}</button>
            ))}
          </div>
        </div>

        {!data && <div className="card-pad"><Skeleton h={64} style={{ marginBottom: 10 }} /><Skeleton h={64} /></div>}
        {data && rows.length === 0 && (
          <EmptyState
            title="Nothing here yet"
            body="Report a civic issue with one photo. We detect what it is and send it to the department that fixes it — you just watch the status."
            action={<Link to="/app/report" className="btn btn-primary"><Icon.camera size={15} /> Report your first issue</Link>}
          />
        )}

        {rows.map((c) => {
          const sla = slaCountdown(c.sla_due_at);
          const m = cat(c.category_key);
          return (
            <div key={c.id} onClick={() => nav(`/app/complaints/${c.id}`)} style={{
              display: 'flex', gap: 14, padding: '14px 18px', borderBottom: '1px solid rgba(148,163,184,.07)',
              cursor: 'pointer', alignItems: 'center',
            }}
              onMouseEnter={(e) => (e.currentTarget.style.background = 'rgba(99,102,241,.05)')}
              onMouseLeave={(e) => (e.currentTarget.style.background = 'transparent')}>
              <Thumb src={c.image_url} size={62} />
              <div style={{ flex: 1, minWidth: 0 }}>
                <div className="row" style={{ gap: 8 }}>
                  <span className="mono tiny dim">{c.display_id}</span>
                  <CategoryBadge categoryKey={c.category_key} size="sm" />
                  {c.pending_confirmation && <span className="badge" style={{ background: 'rgba(245,158,11,.13)', color: '#fbbf24', borderColor: 'rgba(245,158,11,.32)', fontSize: 10 }}>needs your answer</span>}
                </div>
                <div style={{ fontSize: 13.4, margin: '4px 0 3px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', fontWeight: 550 }}>
                  {c.description || m.label}
                </div>
                <div className="row wrap" style={{ gap: 12 }}>
                  <span className="tiny dim"><Icon.route size={11} style={{ verticalAlign: -1 }} /> {c.department}</span>
                  <span className="tiny dim"><Icon.clock size={11} style={{ verticalAlign: -1 }} /> {timeAgo(c.created_at)}</span>
                  {sla && !['Resolved', 'Closed'].includes(c.status) && (
                    <span className="tiny" style={{ color: sla.breached ? '#f87171' : 'var(--txt-2)', fontWeight: sla.breached ? 700 : 500 }}>
                      {sla.breached ? '⚠ ' : ''}{sla.label}
                    </span>
                  )}
                </div>
              </div>
              <div style={{ width: 118, textAlign: 'right' }}>
                <StatusBadge status={c.status} />
              </div>
            </div>
          );
        })}
      </div>

      <div className="card card-pad" style={{ marginTop: 16 }}>
        <div className="card-title">How it works</div>
        <div className="grid" style={{ gridTemplateColumns: 'repeat(4,1fr)', gap: 14, marginTop: 10 }}>
          {[
            ['1 · Photo', 'You photograph the issue. GPS is picked up automatically.'],
            ['2 · AI reads it', 'The model names the category and shows you its confidence.'],
            ['3 · Department gets it', 'It lands in that department\'s work queue as Assigned — no office, no phone call.'],
            ['4 · Live updates', 'In Progress, remarks and Resolved reach you the moment the officer acts.'],
          ].map(([t, d]) => (
            <div key={t}>
              <div style={{ fontWeight: 700, fontSize: 12.8 }}>{t}</div>
              <div className="tiny muted" style={{ lineHeight: 1.5, marginTop: 3 }}>{d}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
