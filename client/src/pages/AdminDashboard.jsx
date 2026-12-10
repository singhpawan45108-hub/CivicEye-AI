/** Administrator analytics suite — governance KPIs, trends, workload, SLA. */
import React, { useEffect, useState } from 'react';
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, BarChart, Bar, Legend, RadialBarChart, RadialBar, PolarAngleAxis,
} from 'recharts';
import { api } from '../lib/api.js';
import { useApp } from '../lib/store.jsx';
import Icon from '../components/Icons.jsx';
import { CategoryBadge, PriorityBadge, StatusBadge, Skeleton } from '../components/UI.jsx';
import { PRIORITY_META, timeAgo, CATEGORY_META } from '../lib/format.js';

const AXIS = { stroke: '#475569', fontSize: 11 };
const TOOLTIP = {
  contentStyle: { background: '#111a2e', border: '1px solid rgba(148,163,184,.25)', borderRadius: 10, fontSize: 12 },
  labelStyle: { color: '#e2e8f0', fontWeight: 700 },
};

export default function AdminDashboard() {
  const { toast } = useApp();
  const [s, setS] = useState(null);
  const [routing, setRouting] = useState(null);
  const load = async () => {
    try {
      const [summary, rt] = await Promise.all([api.summary(), api.routingHealth().catch(() => null)]);
      setS(summary);
      setRouting(rt);
    } catch (e) { toast('Analytics failed', e.message, 'error'); }
  };
  useEffect(() => { load(); const t = setInterval(load, 15000); return () => clearInterval(t); }, []); // eslint-disable-line

  if (!s) return <div className="page"><Skeleton h={110} style={{ marginBottom: 16 }} /><div className="grid" style={{ gridTemplateColumns: '1fr 1fr' }}><Skeleton h={300} /><Skeleton h={300} /></div></div>;
  const k = s.kpis;

  const slaGauge = [{ name: 'SLA', value: k.slaCompliance, fill: k.slaCompliance >= 80 ? '#34d399' : k.slaCompliance >= 60 ? '#f59e0b' : '#ef4444' }];

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <div className="badge" style={{ background: 'rgba(20,184,166,.13)', color: '#5eead4', borderColor: 'rgba(20,184,166,.32)', marginBottom: 8 }}>
            <Icon.chart size={12} /> Pune Municipal Corporation · monitoring
          </div>
          <h1 className="page-title">City monitoring</h1>
          <p className="page-sub">
            Assignment is automatic — this console watches the pipeline, it does not dispatch tickets.
            Auto-refreshes every 15 s · generated {timeAgo(s.generatedAt)}{s.cached ? ' (cached)' : ''}
          </p>
        </div>
        <button className="btn btn-ghost btn-sm" onClick={load}><Icon.refresh size={14} /> Refresh</button>
      </div>

      <div className="grid" style={{ gridTemplateColumns: 'repeat(6,1fr)', marginBottom: 16 }}>
        <Kpi label="Total reports" value={k.total} hint="all time" icon={<Icon.list size={16} />} />
        <Kpi label="Open" value={k.open} hint={`${k.inProgress} in progress`} color="#60a5fa" icon={<Icon.clock size={16} />} />
        <Kpi label="Resolved" value={k.resolved} hint="incl. closed" color="#34d399" icon={<Icon.check size={16} />} />
        <Kpi label="Critical" value={k.critical} hint="open & urgent" color="#ef4444" icon={<Icon.alert size={16} />} />
        <Kpi label="Auto-assigned" value={`${k.autoAssignRate}%`} hint={`${k.autoAssigned} routed by AI`} color="#a78bfa" icon={<Icon.route size={16} />} />
        <Kpi label="MTTR" value={`${k.mttrHours}h`} hint="mean time to resolve" color="#fbbf24" icon={<Icon.trend size={16} />} />
      </div>

      <div className="grid" style={{ gridTemplateColumns: 'minmax(0,1.6fr) minmax(0,1fr)', gap: 16, marginBottom: 16 }}>
        <div className="card card-pad">
          <div className="row" style={{ marginBottom: 4 }}>
            <div><div className="card-title">7-day intake vs closure</div><div className="card-sub">Daily complaint volume and resolutions</div></div>
            <div className="spacer" />
            <span className="badge" style={{ background: 'rgba(99,102,241,.13)', color: '#c7d2fe', borderColor: 'rgba(99,102,241,.3)' }}>Trend</span>
          </div>
          <ResponsiveContainer width="100%" height={252}>
            <AreaChart data={s.trend} margin={{ left: -16, right: 8, top: 8 }}>
              <defs>
                <linearGradient id="gCreate" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#6366f1" stopOpacity={0.45} /><stop offset="100%" stopColor="#6366f1" stopOpacity={0.02} />
                </linearGradient>
                <linearGradient id="gClose" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#14b8a6" stopOpacity={0.4} /><stop offset="100%" stopColor="#14b8a6" stopOpacity={0.02} />
                </linearGradient>
              </defs>
              <CartesianGrid stroke="rgba(148,163,184,.09)" vertical={false} />
              <XAxis dataKey="label" tickLine={false} axisLine={false} tick={AXIS} />
              <YAxis tickLine={false} axisLine={false} tick={AXIS} allowDecimals={false} />
              <Tooltip {...TOOLTIP} />
              <Area type="monotone" dataKey="created" name="Reported" stroke="#818cf8" strokeWidth={2.2} fill="url(#gCreate)" />
              <Area type="monotone" dataKey="closed" name="Resolved" stroke="#2dd4bf" strokeWidth={2.2} fill="url(#gClose)" />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        <div className="card card-pad">
          <div className="card-title">Status distribution</div>
          <div className="card-sub">Where every ticket currently sits</div>
          <ResponsiveContainer width="100%" height={190}>
            <PieChart>
              <Pie data={s.statusPie} dataKey="value" nameKey="name" innerRadius={52} outerRadius={78} paddingAngle={3} stroke="none">
                {s.statusPie.map((d, i) => (
                  <Cell key={d.name} fill={['#60a5fa', '#a78bfa', '#f59e0b', '#34d399', '#94a3b8'][i]} />
                ))}
              </Pie>
              <Tooltip {...TOOLTIP} />
            </PieChart>
          </ResponsiveContainer>
          <div className="row wrap" style={{ gap: 10, justifyContent: 'center' }}>
            {s.statusPie.map((d, i) => (
              <span key={d.name} className="row" style={{ gap: 5, fontSize: 11 }}>
                <i style={{ width: 8, height: 8, borderRadius: 2, background: ['#60a5fa', '#a78bfa', '#f59e0b', '#34d399', '#94a3b8'][i] }} />
                {d.name} <b>{d.value}</b>
              </span>
            ))}
          </div>
        </div>
      </div>

      <div className="grid" style={{ gridTemplateColumns: 'repeat(3,1fr)', gap: 16, marginBottom: 16 }}>
        <div className="card card-pad">
          <div className="card-title">Department queues</div>
          <div className="card-sub">Open vs resolved · assignment is automatic, this is monitoring only</div>
          <ResponsiveContainer width="100%" height={230}>
            <BarChart data={s.workload} layout="vertical" margin={{ left: 8, right: 8 }}>
              <CartesianGrid stroke="rgba(148,163,184,.08)" horizontal={false} />
              <XAxis type="number" tick={AXIS} axisLine={false} tickLine={false} allowDecimals={false} />
              <YAxis type="category" dataKey="department" tick={{ ...AXIS, fontSize: 10 }} width={86} axisLine={false} tickLine={false} />
              <Tooltip {...TOOLTIP} />
              <Bar dataKey="open" name="Open" stackId="a" fill="#6366f1" radius={[0, 0, 0, 0]} barSize={13} />
              <Bar dataKey="resolved" name="Resolved" stackId="a" fill="#14b8a6" radius={[0, 5, 5, 0]} barSize={13} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="card card-pad">
          <div className="card-title">Priority mix</div>
          <div className="card-sub">Distribution of computed urgency</div>
          <div className="grid" style={{ gap: 10, marginTop: 8 }}>
            {s.priorityDist.map((p) => {
              const max = Math.max(1, ...s.priorityDist.map((x) => x.value));
              return (
                <div key={p.name}>
                  <div className="row" style={{ justifyContent: 'space-between', marginBottom: 4 }}>
                    <span className="small" style={{ fontWeight: 600 }}>{p.name}</span>
                    <span className="mono tiny dim">{p.value}</span>
                  </div>
                  <div style={{ height: 9, borderRadius: 99, background: 'rgba(148,163,184,.12)', overflow: 'hidden' }}>
                    <div style={{ width: `${(p.value / max) * 100}%`, height: '100%', background: p.color, borderRadius: 99 }} />
                  </div>
                </div>
              );
            })}
          </div>
          <div className="divider" />
          <div className="row" style={{ gap: 12 }}>
            <ResponsiveContainer width={96} height={96}>
              <RadialBarChart innerRadius="70%" outerRadius="100%" data={slaGauge} startAngle={90} endAngle={-270}>
                <PolarAngleAxis type="number" domain={[0, 100]} tick={false} />
                <RadialBar dataKey="value" cornerRadius={8} background={{ fill: 'rgba(148,163,184,.12)' }} />
              </RadialBarChart>
            </ResponsiveContainer>
            <div>
              <div className="tiny dim">SLA compliance</div>
              <div style={{ fontSize: 24, fontWeight: 800, color: slaGauge[0].fill }}>{k.slaCompliance}%</div>
              <div className="tiny dim">{k.slaBreaches} ticket(s) breaching</div>
            </div>
          </div>
        </div>

        <div className="card card-pad">
          <div className="card-title">Category breakdown</div>
          <div className="card-sub">Intake by civic category</div>
          <ResponsiveContainer width="100%" height={252}>
            <BarChart data={s.categories} margin={{ left: -22, right: 6 }}>
              <CartesianGrid stroke="rgba(148,163,184,.08)" vertical={false} />
              <XAxis dataKey="name" tick={{ ...AXIS, fontSize: 9 }} interval={0} angle={-16} textAnchor="end" height={44} axisLine={false} tickLine={false}
                tickFormatter={(v) => v.split(/[ /]/)[0]} />
              <YAxis tick={AXIS} axisLine={false} tickLine={false} allowDecimals={false} />
              <Tooltip {...TOOLTIP} />
              <Bar dataKey="value" name="Reports" radius={[5, 5, 0, 0]} barSize={24}>
                {s.categories.map((c) => <Cell key={c.key} fill={c.color} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <RoutingMonitor routing={routing} pending={k.pendingConfirmation} />

      <div className="grid" style={{ gridTemplateColumns: 'minmax(0,1.5fr) minmax(0,1fr)', gap: 16 }}>
        <div className="card">
          <div className="row" style={{ padding: '14px 18px', borderBottom: '1px solid var(--line)' }}>
            <b style={{ fontSize: 13.6 }}>Live feed</b>
            <div className="spacer" />
            <span className="badge" style={{ background: 'rgba(52,211,153,.12)', color: '#6ee7b7', borderColor: 'rgba(52,211,153,.3)' }}>
              <span className="dot" style={{ width: 6, height: 6 }} /> streaming
            </span>
          </div>
          <table className="data">
            <thead><tr><th>ID</th><th>Category</th><th>Department</th><th>Assigned to</th><th>Status</th><th className="right">When</th></tr></thead>
            <tbody>
              {s.liveFeed.map((f) => (
                <tr key={f.id}>
                  <td className="mono dim">{f.display_id}</td>
                  <td><CategoryBadge categoryKey={labelToKey(f.category)} size="sm" /></td>
                  <td className="small">{f.department.replace(/ &.*/, '')}</td>
                  <td className="small muted">{f.pending_confirmation ? <span style={{ color: '#fbbf24' }}>awaiting citizen</span> : (f.officer_name || 'queue')}</td>
                  <td><StatusBadge status={f.status} /></td>
                  <td className="right tiny dim">{timeAgo(f.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="card card-pad">
          <div className="card-title">Ward hotspots</div>
          <div className="card-sub">Complaint concentration by ward</div>
          {s.wardHeatmap.map((w) => {
            const max = Math.max(1, ...s.wardHeatmap.map((x) => x.total));
            return (
              <div key={w.ward} style={{ marginBottom: 11 }}>
                <div className="row" style={{ justifyContent: 'space-between', marginBottom: 3 }}>
                  <span className="small">{w.ward}</span>
                  <span className="tiny dim">{w.open} open · {w.total} total</span>
                </div>
                <div style={{ height: 7, borderRadius: 99, background: 'rgba(148,163,184,.12)', overflow: 'hidden' }}>
                  <div style={{ width: `${(w.total / max) * 100}%`, height: '100%', background: w.critical > 2 ? 'linear-gradient(90deg,#f59e0b,#ef4444)' : 'linear-gradient(90deg,#6366f1,#14b8a6)' }} />
                </div>
              </div>
            );
          })}
          <div className="divider" />
          <div className="row" style={{ justifyContent: 'space-between' }}>
            <span className="small muted">Avg AI confidence</span>
            <b style={{ color: '#5eead4' }}>{k.avgConfidence}%</b>
          </div>
          <div className="row" style={{ justifyContent: 'space-between', marginTop: 6 }}>
            <span className="small muted">Citizen satisfaction</span>
            <b style={{ color: '#fbbf24' }}>{k.feedbackAvg ?? '—'} / 5</b>
          </div>
        </div>
      </div>
    </div>
  );
}

/**
 * Auto-assignment monitor — the whole point of the new pipeline, visible to the
 * administrator: which category goes where, and how much never needed a human.
 */
function RoutingMonitor({ routing, pending }) {
  if (!routing) return <div className="card card-pad" style={{ marginBottom: 16 }}><Skeleton h={120} /></div>;
  return (
    <div className="grid" style={{ gridTemplateColumns: 'minmax(0,1.35fr) minmax(0,1fr)', gap: 16, marginBottom: 16 }}>
      <div className="card">
        <div className="row" style={{ padding: '14px 18px', borderBottom: '1px solid var(--line)' }}>
          <b style={{ fontSize: 13.6 }}>Automatic routing table</b>
          <div className="spacer" />
          <span className="tiny dim">category → department → queue</span>
        </div>
        <table className="data">
          <thead><tr><th>Category</th><th>Owning department</th><th className="right">Open</th><th className="right">In queue</th><th className="right">Resolved</th></tr></thead>
          <tbody>
            {routing.byDepartment.map((d) => {
              const cats = routing.table.filter((t) => t.department === d.department);
              return (
                <tr key={d.key}>
                  <td className="small">{cats.length ? cats.map((c) => c.label.replace(/ \/.*/, '')).join(' · ') : '—'}</td>
                  <td className="small" style={{ fontWeight: 600 }}>{d.department}</td>
                  <td className="right mono" style={{ color: d.open > 6 ? '#fb923c' : 'var(--txt-1)' }}>{d.open}</td>
                  <td className="right mono">{d.assigned}</td>
                  <td className="right mono" style={{ color: '#6ee7b7' }}>{d.resolved}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
        <div className="row" style={{ padding: '11px 18px', gap: 18, flexWrap: 'wrap' }}>
          <span className="tiny dim">Unassigned tickets awaiting a citizen answer: <b style={{ color: pending ? '#fbbf24' : 'var(--txt-1)' }}>{pending ?? 0}</b></span>
          <span className="spacer" />
          <span className="tiny dim">Fallback pool: {routing.fallbackDepartment}</span>
        </div>
      </div>

      <div className="card card-pad">
        <div className="card-title">Assignment health</div>
        <div className="card-sub">How much of intake reached a department without a human</div>
        <div style={{ fontSize: 40, fontWeight: 850, letterSpacing: '-.03em', lineHeight: 1, color: '#a78bfa' }}>
          {routing.autoAssignRate}<span style={{ fontSize: 16, color: 'var(--txt-3)' }}> %</span>
        </div>
        <div className="tiny dim" style={{ marginTop: 4 }}>{routing.autoAssigned} of {routing.byDepartment.reduce((a, d) => a + d.total, 0)} complaints auto-routed</div>
        <div className="divider" />
        {routing.byDepartment.map((d) => {
          const max = Math.max(1, ...routing.byDepartment.map((x) => x.total));
          return (
            <div key={d.key} style={{ marginBottom: 10 }}>
              <div className="row" style={{ justifyContent: 'space-between', marginBottom: 3 }}>
                <span className="tiny">{d.department}</span>
                <span className="tiny dim mono">{d.total}</span>
              </div>
              <div style={{ height: 7, borderRadius: 99, background: 'rgba(148,163,184,.12)', overflow: 'hidden' }}>
                <div style={{ width: `${(d.total / max) * 100}%`, height: '100%', background: 'linear-gradient(90deg,#6366f1,#14b8a6)' }} />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

/** The API's live feed carries the human label; map back to the canonical key. */
const LABEL_TO_KEY = Object.fromEntries(
  Object.entries(CATEGORY_META).map(([k, v]) => [v.label, k])
);
const labelToKey = (label) => LABEL_TO_KEY[label] || 'pothole';

function Kpi({ label, value, hint, color, icon }) {
  return (
    <div className="card kpi">
      <div className="row" style={{ justifyContent: 'space-between' }}>
        <div className="kpi-label">{label}</div>
        <div style={{ color: color || 'var(--brand)' }}>{icon}</div>
      </div>
      <div className="kpi-value" style={{ color: color || undefined, fontSize: 26 }}>{value}</div>
      <div className="kpi-hint">{hint}</div>
    </div>
  );
}
