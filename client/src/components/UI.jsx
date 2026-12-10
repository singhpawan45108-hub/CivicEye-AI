/** Reusable presentation primitives: badges, priority, stat cards, stepper, toasts. */
import React from 'react';
import { CATEGORY_META, PRIORITY_META, STATUS_META, cat, timeAgo } from '../lib/format.js';
import { useApp } from '../lib/store.jsx';
import Icon from './Icons.jsx';

export function CategoryBadge({ categoryKey, size = 'md' }) {
  const c = cat(categoryKey);
  return (
    <span className="badge" style={{ background: `${c.color}1f`, color: c.color, borderColor: `${c.color}45`, fontSize: size === 'sm' ? 10.5 : 11.5 }}>
      <span style={{ opacity: 0.9 }}>{c.icon}</span>{size === 'sm' ? c.short : c.label}
    </span>
  );
}

export function PriorityBadge({ level, score }) {
  const p = PRIORITY_META[level] || PRIORITY_META.Low;
  return (
    <span className="badge" style={{ background: p.bg, color: p.color, borderColor: p.ring }}>
      {level}{score != null ? ` · ${score}` : ''}
    </span>
  );
}

export function StatusBadge({ status }) {
  const s = STATUS_META[status] || { color: '#94a3b8' };
  return (
    <span className="badge" style={{ background: `${s.color}1c`, color: s.color, borderColor: `${s.color}42` }}>
      <span style={{ width: 6, height: 6, borderRadius: 99, background: s.color, display: 'inline-block' }} />
      {status}
    </span>
  );
}

export function ConfidenceBar({ value, showLabel = true }) {
  const pct = Math.round((value ?? 0) * 100);
  const color = pct >= 80 ? '#34d399' : pct >= 60 ? '#eab308' : '#f97316';
  return (
    <div style={{ minWidth: 110 }}>
      <div className="row" style={{ justifyContent: 'space-between', marginBottom: 4 }}>
        {showLabel && <span className="tiny dim">AI confidence</span>}
        {showLabel && <span className="tiny strong" style={{ color }}>{pct}%</span>}
      </div>
      <div className="conf-bar"><i style={{ width: `${Math.min(100, pct)}%`, background: color }} /></div>
    </div>
  );
}

export function StatCard({ label, value, hint, icon, accent, onClick, active }) {
  return (
    <div className="card kpi" onClick={onClick}
      style={{ cursor: onClick ? 'pointer' : 'default', outline: active ? '1px solid rgba(99,102,241,.6)' : 'none' }}>
      <div className="row" style={{ justifyContent: 'space-between' }}>
        <div className="kpi-label">{label}</div>
        {icon && <div style={{ color: accent || 'var(--brand)', opacity: 0.9 }}>{icon}</div>}
      </div>
      <div className="kpi-value" style={accent ? { color: accent } : undefined}>{value}</div>
      {hint && <div className="kpi-hint">{hint}</div>}
    </div>
  );
}

export function StatusStepper({ status }) {
  // 'Open' only exists while a citizen is confirming the category, so it is
  // rendered as the pre-routing state rather than a normal step.
  const steps = ['Open', 'Assigned', 'In Progress', 'Resolved', 'Closed'];
  const idx = STATUS_META[status]?.step ?? 0;
  return (
    <div className="stepper">
      {steps.map((s, i) => (
        <React.Fragment key={s}>
          <div className="step">
            <div className={`step-dot ${i < idx ? 'done' : ''} ${i === idx ? 'current' : ''}`}>
              {i < idx ? '✓' : i + 1}
            </div>
            <span className="tiny" style={{ color: i <= idx ? 'var(--txt-1)' : 'var(--txt-3)', fontWeight: i === idx ? 700 : 500 }}>
              {s === 'Open' ? 'Confirm' : s}
            </span>
          </div>
          {i < steps.length - 1 && <div className={`step-line ${i < idx ? 'done' : ''}`} />}
        </React.Fragment>
      ))}
    </div>
  );
}

export function Toasts() {
  const { toasts } = useApp();
  const tone = {
    info: { c: '#818cf8', i: <Icon.sparkle size={15} /> },
    ok: { c: '#34d399', i: <Icon.check size={15} /> },
    warn: { c: '#f59e0b', i: <Icon.alert size={15} /> },
    error: { c: '#ef4444', i: <Icon.alert size={15} /> },
  };
  return (
    <div className="toast-wrap">
      {toasts.map((t) => (
        <div className="toast" key={t.id} style={{ borderLeft: `3px solid ${(tone[t.tone] || tone.info).c}` }}>
          <div style={{ color: (tone[t.tone] || tone.info).c, marginTop: 1 }}>{(tone[t.tone] || tone.info).i}</div>
          <div>
            <div style={{ fontWeight: 700, fontSize: 13.2 }}>{t.title}</div>
            {t.body && <div className="small muted" style={{ marginTop: 2 }}>{t.body}</div>}
          </div>
        </div>
      ))}
    </div>
  );
}

export function EmptyState({ title, body, action }) {
  return (
    <div className="empty">
      <div style={{ fontSize: 30, marginBottom: 8, opacity: 0.6 }}>◍</div>
      <h4>{title}</h4>
      <p className="small" style={{ maxWidth: 380, margin: '0 auto 14px' }}>{body}</p>
      {action}
    </div>
  );
}

export function Skeleton({ h = 16, w = '100%', style }) {
  return <div className="skeleton" style={{ height: h, width: w, ...style }} />;
}

export function Thumb({ src, alt = '', size = 52 }) {
  if (!src) {
    return (
      <div className="thumb" style={{ display: 'grid', placeItems: 'center', color: 'var(--txt-3)' }}>
        <Icon.image size={16} />
      </div>
    );
  }
  return <img className="thumb" src={src} alt={alt} style={{ width: size, height: size * 0.78 }} loading="lazy" />;
}

export function AutoTag({ confidence, createdAt }) {
  return (
    <span className="tiny dim" title={createdAt}>
      <Icon.sparkle size={11} style={{ verticalAlign: '-1px' }} /> {(confidence * 100).toFixed(0)}% · {timeAgo(createdAt)}
    </span>
  );
}

export const CATEGORY_COLORS = Object.fromEntries(Object.entries(CATEGORY_META).map(([k, v]) => [k, v.color]));
