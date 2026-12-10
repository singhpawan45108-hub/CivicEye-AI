/**
 * The "AI explainability" card shown after a complaint is analysed.
 * Surfaces all three tasks: classification distribution, duplicate match with
 * its fused score components, and the itemised priority breakdown.
 */
import React from 'react';
import { cat, PRIORITY_META, fmtPct } from '../lib/format.js';
import Icon from './Icons.jsx';

export default function AIResult({ result, compact = false }) {
  if (!result) return null;
  const { complaint: c, ai } = result;
  const cls = ai?.classification;
  const dedup = ai?.deduplication;
  const pri = ai?.priority;
  const meta = cat(c.category_key);
  const pm = PRIORITY_META[c.priority_level] || PRIORITY_META.Low;
  const breakdown = c.priority_breakdown || {};
  const terms = [
    { k: 'Base', v: breakdown.base ?? pri?.base_severity ?? 0, c: '#94a3b8' },
    { k: 'Confidence', v: breakdown.confidence ?? pri?.confidence_bonus ?? 0, c: '#818cf8' },
    { k: 'Density', v: breakdown.density ?? pri?.density_bonus ?? 0, c: '#5eead4' },
    { k: 'Duplicate', v: breakdown.duplicate ?? pri?.duplicate_bonus ?? 0, c: '#fbbf24' },
  ];

  return (
    <div className="grid" style={{ gridTemplateColumns: compact ? '1fr' : '1fr 1fr', gap: 14 }}>
      {/* 1 · Classification */}
      <div className="card card-pad" style={{ borderColor: `${meta.color}45` }}>
        <div className="row" style={{ justifyContent: 'space-between', marginBottom: 10 }}>
          <span className="card-title">① Classification</span>
          <span className="badge" style={{ background: 'rgba(99,102,241,.14)', color: '#c7d2fe', borderColor: 'rgba(99,102,241,.3)' }}>
            {ai?.tier === 'L1-live-clip' ? 'CLIP ViT-B/32 · live' : 'heuristic fallback'}
          </span>
        </div>
        <div className="row" style={{ gap: 12 }}>
          <div style={{
            width: 46, height: 46, borderRadius: 12, display: 'grid', placeItems: 'center', flex: 'none',
            background: `${meta.color}1f`, color: meta.color, fontSize: 20, border: `1px solid ${meta.color}45`,
          }}>{meta.icon}</div>
          <div style={{ flex: 1, minWidth: 0 }}>
            <div style={{ fontWeight: 750, fontSize: 16 }}>{meta.label}</div>
            <div className="tiny muted">Routed → {c.department}</div>
          </div>
          <div style={{ textAlign: 'right' }}>
            <div style={{ fontSize: 22, fontWeight: 800, letterSpacing: '-0.02em' }}>{fmtPct(c.confidence, 1)}</div>
            <div className="tiny dim">confidence</div>
          </div>
        </div>

        <div className="divider" />
        <div className="tiny dim" style={{ marginBottom: 8, letterSpacing: '0.08em', textTransform: 'uppercase' }}>Category distribution</div>
        {(cls?.ranking || [{ category: c.category_key, confidence: c.confidence }]).map((r) => {
          const m = cat(r.category);
          return (
            <div key={r.category} className="row" style={{ marginBottom: 7 }}>
              <span style={{ width: 96, fontSize: 12, color: 'var(--txt-1)' }}>{m.short}</span>
              <div className="conf-bar" style={{ flex: 1 }}><i style={{ width: `${Math.max(1.5, r.confidence * 100)}%`, background: m.color }} /></div>
              <span className="mono tiny" style={{ width: 48, textAlign: 'right', color: 'var(--txt-2)' }}>{(r.confidence * 100).toFixed(1)}%</span>
            </div>
          );
        })}
      </div>

      {/* 2 · Deduplication */}
      <div className="card card-pad" style={{ borderColor: c.is_duplicate ? 'rgba(245,158,11,.45)' : 'rgba(52,211,153,.35)' }}>
        <div className="row" style={{ justifyContent: 'space-between', marginBottom: 10 }}>
          <span className="card-title">② Duplicate detection</span>
          {c.is_duplicate
            ? <span className="badge" style={{ background: 'rgba(245,158,11,.15)', color: '#fbbf24', borderColor: 'rgba(245,158,11,.4)' }}><Icon.copy size={12} /> Duplicate merged</span>
            : <span className="badge" style={{ background: 'rgba(52,211,153,.13)', color: '#6ee7b7', borderColor: 'rgba(52,211,153,.35)' }}><Icon.check size={12} /> Unique report</span>}
        </div>

        {c.is_duplicate && c.duplicate_meta ? (
          <>
            <div className="row" style={{ justifyContent: 'space-between', padding: '9px 11px', borderRadius: 10, background: 'rgba(245,158,11,.07)', border: '1px solid rgba(245,158,11,.22)' }}>
              <div>
                <div className="tiny dim">Linked to</div>
                <div className="mono" style={{ fontWeight: 700 }}>{c.duplicate_of}</div>
              </div>
              <div className="right">
                <div className="tiny dim">Combined score</div>
                <div style={{ fontWeight: 800, fontSize: 17, color: '#fbbf24' }}>{c.duplicate_meta.combined}</div>
              </div>
            </div>
            <div className="grid" style={{ gridTemplateColumns: 'repeat(3,1fr)', gap: 8, marginTop: 10 }}>
              <Metric label="Visual (CLIP)" value={c.duplicate_meta.visual_similarity} />
              <Metric label="pHash" value={c.duplicate_meta.phash_similarity} />
              <Metric label="Distance" value={c.duplicate_meta.distance_m} unit="m" raw />
            </div>
            <div className="tiny dim" style={{ marginTop: 10, lineHeight: 1.5 }}>
              Criteria: visual ≥ 0.65 · distance &lt; 80 m · combined ≥ 0.65 →
              <b style={{ color: '#fbbf24' }}> flag & merge into cluster</b>
            </div>
          </>
        ) : (
          <div style={{ padding: '8px 0' }}>
            <div className="row" style={{ gap: 10 }}>
              <Icon.search size={16} style={{ color: 'var(--brand-2)' }} />
              <span className="small muted">
                {dedup?.candidates_evaluated != null
                  ? `${dedup.candidates_evaluated} nearby report(s) evaluated — none matched the visual + geospatial criteria.`
                  : 'No visually and geographically matching open complaint found.'}
              </span>
            </div>
            <div className="grid" style={{ gridTemplateColumns: 'repeat(3,1fr)', gap: 8, marginTop: 12 }}>
              <Metric label="Visual (CLIP)" value={0} hintText="best match" />
              <Metric label="pHash" value={0} hintText="hamming" />
              <Metric label="Distance" value="80+" unit="m" raw hintText="threshold" />
            </div>
          </div>
        )}
      </div>

      {/* 3 · Priority (spans both columns) */}
      <div className="card card-pad" style={{ gridColumn: compact ? 'auto' : '1 / -1', borderColor: pm.ring }}>
        <div className="row" style={{ justifyContent: 'space-between', marginBottom: 12 }}>
          <span className="card-title">③ Priority score & routing</span>
          <div className="row" style={{ gap: 8 }}>
            <span className="badge" style={{ background: pm.bg, color: pm.color, borderColor: pm.ring }}>{c.priority_level}</span>
            <span className="badge" style={{ background: 'rgba(148,163,184,.1)', color: 'var(--txt-1)', borderColor: 'var(--line)' }}>
              <Icon.route size={12} /> {c.department}
            </span>
          </div>
        </div>

        <div className="row" style={{ gap: 18, alignItems: 'flex-start', flexWrap: 'wrap' }}>
          <div style={{ minWidth: 128 }}>
            <div style={{ fontSize: 40, fontWeight: 850, letterSpacing: '-0.04em', lineHeight: 1, color: pm.color }}>
              {c.priority_score}
              <span style={{ fontSize: 15, color: 'var(--txt-3)', fontWeight: 600 }}> /100</span>
            </div>
            <div className="tiny dim" style={{ marginTop: 4 }}>P = Bc + Cb + Lb + Db</div>
          </div>
          <div style={{ flex: 1, minWidth: 260 }}>
            <div style={{ display: 'flex', height: 14, borderRadius: 99, overflow: 'hidden', background: 'rgba(148,163,184,.12)' }}>
              {terms.map((t) => (
                <div key={t.k} title={`${t.k}: ${t.v}`} style={{
                  width: `${t.v}%`, background: t.c, opacity: 0.9,
                  borderRight: '1px solid rgba(7,11,20,.55)',
                }} />
              ))}
            </div>
            <div className="row wrap" style={{ gap: 14, marginTop: 9 }}>
              {terms.map((t) => (
                <span key={t.k} className="row" style={{ gap: 6, fontSize: 11.5, color: 'var(--txt-2)' }}>
                  <i style={{ width: 8, height: 8, borderRadius: 2, background: t.c }} />{t.k} <b style={{ color: 'var(--txt-0)' }}>+{t.v}</b>
                </span>
              ))}
            </div>
          </div>
          <div style={{ minWidth: 150, paddingLeft: 16, borderLeft: '1px solid var(--line)' }}>
            <div className="tiny dim">SLA target</div>
            <div style={{ fontWeight: 750, fontSize: 15 }}>{(pri?.sla_hours || 4)} h</div>
            <div className="tiny dim" style={{ marginTop: 8 }}>AI latency</div>
            <div className="mono small" style={{ fontWeight: 650 }}>{ai?.latency_ms ? `${ai.latency_ms} ms` : '—'}</div>
          </div>
        </div>
      </div>
    </div>
  );
}

function Metric({ label, value, unit = '', raw = false, hintText }) {
  return (
    <div style={{ padding: '8px 10px', borderRadius: 9, background: 'rgba(148,163,184,.06)', border: '1px solid var(--line)' }}>
      <div className="tiny dim">{label}</div>
      <div className="mono" style={{ fontWeight: 700, fontSize: 13.4 }}>
        {value == null ? '—' : raw ? `${value}${unit}` : value.toFixed(3)}
      </div>
      {hintText && <div className="tiny dim" style={{ fontSize: 9.5 }}>{hintText}</div>}
    </div>
  );
}
