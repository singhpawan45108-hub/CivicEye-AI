/** Filterable complaint registry (citizen: mine · officer: department · admin: all). */
import React, { useEffect, useMemo, useState } from 'react';
import { useNavigate, useSearchParams, Link } from 'react-router-dom';
import { api } from '../lib/api.js';
import { useApp } from '../lib/store.jsx';
import Icon from '../components/Icons.jsx';
import { CategoryBadge, PriorityBadge, StatusBadge, Thumb, EmptyState, Skeleton } from '../components/UI.jsx';
import { cat, timeAgo, slaCountdown, CATEGORY_META } from '../lib/format.js';

export default function ComplaintList() {
  const { user, toast } = useApp();
  const nav = useNavigate();
  const [sp, setSp] = useSearchParams();
  const [data, setData] = useState(null);
  const [f, setF] = useState({
    q: sp.get('q') || '', status: sp.get('status') || '', category: sp.get('category') || '',
    priority: sp.get('priority') || '', duplicatesOnly: sp.get('duplicatesOnly') || '',
  });
  const [page, setPage] = useState(1);
  const [view, setView] = useState('table');

  const load = async () => {
    try {
      const qs = Object.fromEntries(Object.entries({ ...f, page, limit: 25 }).filter(([, v]) => v));
      setData(await api.listComplaints(qs));
    } catch (e) { toast('Load failed', e.message, 'error'); }
  };
  useEffect(() => { load(); /* eslint-disable-next-line */ }, [f, page]);

  const set = (k, v) => { setF((o) => ({ ...o, [k]: v })); setPage(1); };
  const title = user.role === 'citizen' ? 'My complaints' : user.role === 'officer' ? 'Department complaints' : 'All complaints';

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <h1 className="page-title">{title}</h1>
          <p className="page-sub">{data ? `${data.total} record(s)` : 'Loading…'} · AI-triaged and live-tracked</p>
        </div>
        <div className="row">
          <div className="row" style={{ border: '1px solid var(--line)', borderRadius: 10, overflow: 'hidden' }}>
            <button className={`chip ${view === 'table' ? 'on' : ''}`} style={{ borderRadius: 0, border: 0 }} onClick={() => setView('table')}>Table</button>
            <button className={`chip ${view === 'cards' ? 'on' : ''}`} style={{ borderRadius: 0, border: 0 }} onClick={() => setView('cards')}>Cards</button>
          </div>
          {user.role === 'citizen' && <Link to="/app/report" className="btn btn-primary"><Icon.camera size={15} /> New report</Link>}
        </div>
      </div>

      <div className="card card-pad" style={{ marginBottom: 14 }}>
        <div className="row wrap" style={{ gap: 10 }}>
          <div className="search" style={{ minWidth: 240, flex: 1 }}>
            <Icon.search size={15} />
            <input placeholder="Search ID, description, address…" value={f.q} onChange={(e) => set('q', e.target.value)} />
          </div>
          <select value={f.category} onChange={(e) => set('category', e.target.value)} style={{ width: 190 }}>
            <option value="">All categories</option>
            {Object.entries(CATEGORY_META).filter(([k]) => k !== 'unclassified').map(([k, m]) => <option key={k} value={k}>{m.label}</option>)}
          </select>
          <select value={f.priority} onChange={(e) => set('priority', e.target.value)} style={{ width: 150 }}>
            <option value="">All priorities</option>
            {['Critical', 'High', 'Medium', 'Low'].map((p) => <option key={p}>{p}</option>)}
          </select>
          <button className={`chip ${f.duplicatesOnly ? 'on' : ''}`} onClick={() => set('duplicatesOnly', f.duplicatesOnly ? '' : 'true')}>
            <Icon.copy size={12} /> Duplicates only
          </button>
        </div>
        <div className="row wrap" style={{ gap: 6, marginTop: 10 }}>
          {['', 'Open', 'Assigned', 'In Progress', 'Resolved', 'Closed'].map((s) => (
            <button key={s || 'all'} className={`chip ${f.status === s ? 'on' : ''}`} onClick={() => set('status', s)}>{s || 'All statuses'}</button>
          ))}
          <div className="spacer" />
          {(f.q || f.status || f.category || f.priority || f.duplicatesOnly) && (
            <button className="btn btn-ghost btn-sm" onClick={() => { setF({ q: '', status: '', category: '', priority: '', duplicatesOnly: '' }); setSp({}); }}>
              Clear filters
            </button>
          )}
        </div>
      </div>

      {!data && <div className="card card-pad"><Skeleton h={44} style={{ marginBottom: 8 }} /><Skeleton h={44} style={{ marginBottom: 8 }} /><Skeleton h={44} /></div>}

      {data && data.data.length === 0 && (
        <div className="card"><EmptyState title="No matching complaints" body="Try clearing filters or searching a different ward." /></div>
      )}

      {data && data.data.length > 0 && view === 'table' && (
        <div className="card" style={{ overflow: 'hidden' }}>
          <table className="data">
            <thead>
              <tr><th>Complaint</th><th>Category</th><th>Department</th><th>Priority</th><th>Status</th><th>SLA</th><th className="right">Filed</th></tr>
            </thead>
            <tbody>
              {data.data.map((c) => {
                const sla = slaCountdown(c.sla_due_at);
                return (
                  <tr key={c.id} onClick={() => nav(`/app/complaints/${c.id}`)} style={{ cursor: 'pointer' }}>
                    <td>
                      <div className="row" style={{ gap: 10 }}>
                        <Thumb src={c.image_url} size={40} />
                        <div style={{ minWidth: 0 }}>
                          <div className="mono tiny">{c.display_id}</div>
                          <div className="tiny dim" style={{ maxWidth: 260, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                            {c.description || cat(c.category_key).label}
                          </div>
                        </div>
                      </div>
                    </td>
                    <td><CategoryBadge categoryKey={c.category_key} size="sm" /></td>
                    <td className="small muted">{c.department.replace(/ &.*/, '')}</td>
                    <td><PriorityBadge level={c.priority_level} score={c.priority_score} /></td>
                    <td><StatusBadge status={c.status} /></td>
                    <td>{sla && !['Resolved', 'Closed'].includes(c.status)
                      ? <span className="tiny" style={{ color: sla.breached ? '#f87171' : 'var(--txt-2)' }}>{sla.label}</span>
                      : <span className="tiny dim">—</span>}</td>
                    <td className="right tiny dim">{timeAgo(c.created_at)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
          <Pager page={page} pages={data.pages} onPage={setPage} total={data.total} />
        </div>
      )}

      {data && data.data.length > 0 && view === 'cards' && (
        <>
          <div className="grid" style={{ gridTemplateColumns: 'repeat(auto-fill,minmax(310px,1fr))' }}>
            {data.data.map((c) => (
              <div key={c.id} className="card" style={{ cursor: 'pointer', overflow: 'hidden' }} onClick={() => nav(`/app/complaints/${c.id}`)}>
                {c.image_url && <img src={c.image_url} alt="" style={{ width: '100%', height: 140, objectFit: 'cover' }} />}
                <div className="card-pad">
                  <div className="row" style={{ gap: 7, marginBottom: 6 }}>
                    <span className="mono tiny dim">{c.display_id}</span>
                    <div className="spacer" />
                    <PriorityBadge level={c.priority_level} />
                  </div>
                  <div style={{ fontWeight: 650, fontSize: 13.4, marginBottom: 6, display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden' }}>
                    {c.description || cat(c.category_key).label}
                  </div>
                  <div className="row" style={{ gap: 6, flexWrap: 'wrap', marginBottom: 8 }}>
                    <CategoryBadge categoryKey={c.category_key} size="sm" />
                    <StatusBadge status={c.status} />
                  </div>
                  <div className="row" style={{ justifyContent: 'space-between' }}>
                    <span className="tiny dim">{c.ward || 'Pune'}</span>
                    <span className="tiny dim">{timeAgo(c.created_at)}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
          <div className="card" style={{ marginTop: 14 }}><Pager page={page} pages={data.pages} onPage={setPage} total={data.total} /></div>
        </>
      )}
    </div>
  );
}

function Pager({ page, pages, onPage, total }) {
  return (
    <div className="row" style={{ padding: '11px 16px' }}>
      <span className="tiny dim">Page {page} of {pages} · {total} records</span>
      <div className="spacer" />
      <button className="btn btn-ghost btn-sm" disabled={page <= 1} onClick={() => onPage(page - 1)}>← Prev</button>
      <button className="btn btn-ghost btn-sm" disabled={page >= pages} onClick={() => onPage(page + 1)}>Next →</button>
    </div>
  );
}
