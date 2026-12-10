/**
 * Offline-safe vector map of Pune with plotted complaints.
 * Draws a lightweight coordinate grid + ward rings and complaint pins —
 * no tile server, no API key, works inside the sandboxed preview.
 */
import React, { useMemo, useState } from 'react';
import { CATEGORY_META, PRIORITY_META, cat } from '../lib/format.js';

const BOUNDS = { minLat: 18.44, maxLat: 18.60, minLng: 73.78, maxLng: 73.98 };

export default function MiniMap({ complaints = [], height = 420, onSelect, highlight }) {
  const [hover, setHover] = useState(null);
  const W = 900, H = height;
  const project = (lat, lng) => {
    const x = ((lng - BOUNDS.minLng) / (BOUNDS.maxLng - BOUNDS.minLng)) * (W - 60) + 30;
    const y = (1 - (lat - BOUNDS.minLat) / (BOUNDS.maxLat - BOUNDS.minLat)) * (H - 60) + 30;
    return [x, y];
  };
  const points = useMemo(() => complaints.map((c) => ({ c, xy: project(c.lat, c.lng) })), [complaints, H]);
  const active = hover || highlight;
  const hc = active ? points.find((p) => p.c.id === active || p.c.display_id === active) : null;

  return (
    <div style={{ position: 'relative', borderRadius: 14, overflow: 'hidden', border: '1px solid var(--line)', background: 'linear-gradient(160deg,#0a1120,#0e1830)' }}>
      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: '100%', display: 'block' }}>
        <defs>
          <pattern id="grid" width="46" height="46" patternUnits="userSpaceOnUse">
            <path d="M46 0H0V46" fill="none" stroke="rgba(148,163,184,.09)" strokeWidth="1" />
          </pattern>
          <radialGradient id="glow" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="rgba(99,102,241,.35)" /><stop offset="100%" stopColor="rgba(99,102,241,0)" />
          </radialGradient>
        </defs>
        <rect width={W} height={H} fill="url(#grid)" />
        {/* stylised river (Mula-Mutha) */}
        <path d="M60 300 C 240 250, 330 330, 470 300 S 720 240, 860 280" stroke="rgba(59,130,246,.28)" strokeWidth="10" fill="none" strokeLinecap="round" />
        <path d="M60 300 C 240 250, 330 330, 470 300 S 720 240, 860 280" stroke="rgba(59,130,246,.5)" strokeWidth="2" fill="none" strokeDasharray="6 10" />
        {/* ward rings */}
        {[
          ['Kothrud', 18.507, 73.816], ['Shivajinagar', 18.5308, 73.8504], ['Hadapsar', 18.5089, 73.926],
          ['Pimpri', 18.6295, 73.7997], ['Viman Nagar', 18.5679, 73.9143], ['Baner', 18.559, 73.7868],
        ].map(([name, la, ln]) => {
          const [x, y] = project(la, ln);
          return (
            <g key={name}>
              <circle cx={x} cy={y} r="46" fill="url(#glow)" />
              <circle cx={x} cy={y} r="26" fill="none" stroke="rgba(148,163,184,.22)" strokeDasharray="3 4" />
              <text x={x} y={y + 42} textAnchor="middle" fontSize="10.5" fill="#64748b" fontFamily="Inter, sans-serif">{name}</text>
            </g>
          );
        })}
        {points.map(({ c, xy: [x, y] }) => {
          const meta = cat(c.category_key);
          const isActive = active && (c.id === active || c.display_id === active);
          const r = isActive ? 9 : 5.5;
          return (
            <g key={c.id} onMouseEnter={() => setHover(c.id)} onMouseLeave={() => setHover(null)}
              onClick={() => onSelect?.(c)} style={{ cursor: onSelect ? 'pointer' : 'default' }}>
              {c.priority_level === 'Critical' && (
                <circle cx={x} cy={y} r={r + 8} fill="none" stroke={PRIORITY_META.Critical.color} strokeOpacity=".45">
                  <animate attributeName="r" values={`${r + 4};${r + 13};${r + 4}`} dur="2.2s" repeatCount="indefinite" />
                  <animate attributeName="stroke-opacity" values=".5;0;.5" dur="2.2s" repeatCount="indefinite" />
                </circle>
              )}
              <circle cx={x} cy={y} r={r} fill={meta.color} fillOpacity={isActive ? 1 : 0.86}
                stroke="#0b1220" strokeWidth="1.6" />
            </g>
          );
        })}
      </svg>

      <div style={{ position: 'absolute', left: 14, bottom: 12 }} className="row wrap" style2={{}}>
        {Object.entries(CATEGORY_META).filter(([k]) => k !== 'unclassified').map(([k, m]) => (
          <span key={k} className="row" style={{ gap: 5, fontSize: 10.5, color: 'var(--txt-2)' }}>
            <i style={{ width: 8, height: 8, borderRadius: 99, background: m.color, display: 'inline-block' }} />{m.short}
          </span>
        ))}
      </div>

      {hc && (
        <div className="card" style={{ position: 'absolute', top: 12, right: 12, width: 236, padding: 12 }}>
          <div className="row" style={{ justifyContent: 'space-between' }}>
            <span className="mono tiny dim">{hc.c.display_id}</span>
            <span className="tiny" style={{ color: PRIORITY_META[hc.c.priority_level]?.color, fontWeight: 700 }}>{hc.c.priority_level}</span>
          </div>
          <div style={{ fontWeight: 700, fontSize: 13, margin: '4px 0 2px' }}>{cat(hc.c.category_key).label}</div>
          <div className="tiny muted" style={{ lineHeight: 1.45 }}>{hc.c.description?.slice(0, 90)}…</div>
          <div className="tiny dim" style={{ marginTop: 6 }}>{hc.c.address}</div>
        </div>
      )}
      <div style={{ position: 'absolute', right: 12, top: 12, fontSize: 10.5, color: 'var(--txt-3)', textAlign: 'right' }}>
        Pune · {points.length} reports plotted
      </div>
    </div>
  );
}
