/** City map — all complaints plotted with category filters and preview. */
import React, { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../lib/api.js';
import { useApp } from '../lib/store.jsx';
import MiniMap from '../components/MiniMap.jsx';
import { CategoryBadge, PriorityBadge, StatusBadge, Skeleton } from '../components/UI.jsx';
import { CATEGORY_META, cat, timeAgo } from '../lib/format.js';
import Icon from '../components/Icons.jsx';

export default function MapPage() {
  const { toast } = useApp();
  const nav = useNavigate();
  const [rows, setRows] = useState(null);
  const [active, setActive] = useState([]);
  const [sel, setSel] = useState(null);

  useEffect(() => {
    (async () => {
      try { const r = await api.listComplaints({ limit: 100 }); setRows(r.data); }
      catch (e) { toast('Map data failed', e.message, 'error'); }
    })();
  }, []); // eslint-disable-line

  const shown = useMemo(() => {
    if (!rows) return [];
    return active.length ? rows.filter((r) => active.includes(r.category_key)) : rows;
  }, [rows, active]);

  const selRow = rows?.find((r) => r.id === sel);

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <h1 className="page-title">City map</h1>
          <p className="page-sub">Geospatial distribution of complaints · {rows ? shown.length : '—'} plotted</p>
        </div>
      </div>

      <div className="row wrap" style={{ gap: 7, marginBottom: 14 }}>
        {Object.entries(CATEGORY_META).filter(([k]) => k !== 'unclassified').map(([k, m]) => {
          const on = active.includes(k);
          const count = rows?.filter((r) => r.category_key === k).length ?? 0;
          return (
            <button key={k} className={`chip ${on ? 'on' : ''}`}
              onClick={() => setActive((a) => (on ? a.filter((x) => x !== k) : [...a, k]))}
              style={{ borderColor: on ? m.color : undefined, color: on ? m.color : undefined }}>
              <i style={{ width: 8, height: 8, borderRadius: 99, background: m.color }} />{m.short} <b className="dim">{count}</b>
            </button>
          );
        })}
        {active.length > 0 && <button className="btn btn-ghost btn-sm" onClick={() => setActive([])}>Reset</button>}
      </div>

      {!rows ? <Skeleton h={470} /> : (
        <div style={{ display: 'grid', gridTemplateColumns: 'minmax(0, 1fr) 320px', gap: 16, alignItems: 'start' }}>
          <div style={{ minWidth: 0 }}><MiniMap complaints={shown} height={520} onSelect={(c) => setSel(c.id)} highlight={sel} /></div>
          <div style={{ display: 'grid', gap: 14, minWidth: 0, width: 320 }}>
            {selRow ? (
              <div className="card card-pad">
                {selRow.image_url && <img src={selRow.image_url} alt="" style={{ width: '100%', borderRadius: 10, marginBottom: 10, border: '1px solid var(--line)' }} />}
                <div className="row" style={{ gap: 8, marginBottom: 6 }}><span className="mono tiny dim">{selRow.display_id}</span><div className="spacer" /><PriorityBadge level={selRow.priority_level} /></div>
                <div style={{ fontWeight: 700, marginBottom: 6 }}>{cat(selRow.category_key).label}</div>
                <div className="small muted" style={{ marginBottom: 10 }}>{selRow.description}</div>
                <div className="row wrap" style={{ gap: 6, marginBottom: 10 }}><CategoryBadge categoryKey={selRow.category_key} size="sm" /><StatusBadge status={selRow.status} /></div>
                <button className="btn btn-primary btn-sm" style={{ width: '100%' }} onClick={() => nav(`/app/complaints/${selRow.id}`)}>Open complaint <Icon.arrowRight size={13} /></button>
              </div>
            ) : (
              <div className="card card-pad center">
                <div style={{ fontSize: 22, opacity: 0.35, marginBottom: 6 }}>◉</div>
                <div className="small muted">Click any pin to inspect a complaint. Critical tickets pulse red.</div>
              </div>
            )}
            <div className="card card-pad">
              <div className="card-title" style={{ marginBottom: 10 }}>Recent in view</div>
              {(shown || []).slice(0, 6).map((r) => (
                <div key={r.id} className="row" style={{ gap: 9, padding: '7px 0', borderBottom: '1px solid rgba(148,163,184,.07)', cursor: 'pointer' }} onClick={() => setSel(r.id)}>
                  <i style={{ width: 8, height: 8, borderRadius: 99, background: cat(r.category_key).color, flex: 'none' }} />
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div className="tiny" style={{ fontWeight: 600, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{r.description || cat(r.category_key).label}</div>
                    <div className="tiny dim">{r.display_id} · {timeAgo(r.created_at)}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
