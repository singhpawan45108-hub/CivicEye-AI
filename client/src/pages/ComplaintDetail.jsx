/**
 * Complaint detail — the single ticket view for all three roles.
 *
 * citizen  : sees the AI decision, the live status and can answer the category
 *            confirmation prompt / give feedback
 * officer  : moves the ticket forward and writes remarks (no assignment step —
 *            the ticket is already owned by their department)
 * admin    : read-only monitoring, with the routing decision visible
 */
import React, { useEffect, useState } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { api } from '../lib/api.js';
import { useApp } from '../lib/store.jsx';
import Icon from '../components/Icons.jsx';
import MiniMap from '../components/MiniMap.jsx';
import { CategoryBadge, PriorityBadge, StatusBadge, StatusStepper, Skeleton } from '../components/UI.jsx';
import { cat, fmtDate, timeAgo, PRIORITY_META, slaCountdown } from '../lib/format.js';
import { CATEGORY_LIST, departmentOf } from '../lib/departments.js';

const NEXT = { Open: ['Assigned'], Assigned: ['In Progress', 'Open'], 'In Progress': ['Resolved', 'Assigned'], Resolved: ['Closed', 'In Progress'], Closed: [] };

export default function ComplaintDetail() {
  const { id } = useParams();
  const { user, toast, socket } = useApp();
  const nav = useNavigate();
  const [c, setC] = useState(null);
  const [status, setStatus] = useState('');
  const [remark, setRemark] = useState('');
  const [note, setNote] = useState('');
  const [busy, setBusy] = useState(false);
  const [rating, setRating] = useState(5);
  const [pick, setPick] = useState('');

  const load = async () => {
    try {
      const r = await api.getComplaint(id);
      setC(r.complaint);
      setStatus(NEXT[r.complaint.status]?.[0] || '');
      setPick(r.complaint.category_key || '');
    } catch (e) {
      toast('Not found', e.message, 'error');
      nav('/app');
    }
  };
  useEffect(() => { load(); }, [id]); // eslint-disable-line

  useEffect(() => {
    if (!socket) return;
    const onUpdate = (d) => { if (String(d?.complaint?.id) === String(id)) load(); };
    socket.on('status_update', onUpdate);
    socket.on('new_complaint', onUpdate);
    return () => { socket.off('status_update', onUpdate); socket.off('new_complaint', onUpdate); };
  }, [socket, id]); // eslint-disable-line

  const changeStatus = async () => {
    setBusy(true);
    try {
      await api.updateStatus(c.id, status, remark);
      toast('Status updated', `${c.display_id} → ${status}`, 'ok');
      setRemark('');
      load();
    } catch (e) { toast('Update failed', e.message, 'error'); }
    finally { setBusy(false); }
  };

  const addNote = async () => {
    if (!note.trim()) return;
    setBusy(true);
    try {
      await api.addRemark(c.id, note.trim());
      toast('Remark added', 'Citizen notified', 'ok');
      setNote('');
      load();
    } catch (e) { toast('Could not add remark', e.message, 'error'); }
    finally { setBusy(false); }
  };

  const confirmCategory = async () => {
    setBusy(true);
    try {
      const r = await api.confirmComplaint(c.id, pick);
      toast('Assigned', `${c.display_id} → ${r.complaint.department}`, 'ok');
      load();
    } catch (e) { toast('Could not confirm', e.message, 'error'); }
    finally { setBusy(false); }
  };

  const giveFeedback = async () => {
    try {
      await api.feedback(c.id, rating, '');
      toast('Thanks for the feedback', `Rated ${rating}/5`, 'ok');
      load();
    } catch (e) { toast('Feedback failed', e.message, 'error'); }
  };

  const reopen = async () => {
    try {
      await api.reopen(c.id, 'Issue persists after resolution');
      toast('Complaint reopened', 'Officer notified', 'warn');
      load();
    } catch (e) { toast('Reopen failed', e.message, 'error'); }
  };

  if (!c) return <div className="page"><Skeleton h={120} style={{ marginBottom: 16 }} /><Skeleton h={380} /></div>;

  const meta = cat(c.category_key);
  const pm = PRIORITY_META[c.priority_level] || PRIORITY_META.Low;
  const sla = slaCountdown(c.sla_due_at);
  const pending = c.pending_confirmation;

  return (
    <div className="page">
      <div className="row" style={{ marginBottom: 12, gap: 8 }}>
        <Link to={user.role === 'citizen' ? '/app/complaints' : user.role === 'officer' ? '/app' : '/app/queue'} className="btn btn-ghost btn-sm">← Back</Link>
        <span className="mono tiny dim">{c.display_id}</span>
      </div>

      <div className="page-head" style={{ marginBottom: 18 }}>
        <div>
          <div className="row wrap" style={{ gap: 9, marginBottom: 8 }}>
            <CategoryBadge categoryKey={c.category_key} />
            <PriorityBadge level={c.priority_level} score={c.priority_score} />
            <StatusBadge status={c.status} />
            {c.is_duplicate && <span className="badge" style={{ background: 'rgba(245,158,11,.13)', color: '#fbbf24', borderColor: 'rgba(245,158,11,.32)' }}>↳ merged into {c.duplicate_of}</span>}
          </div>
          <h1 className="page-title" style={{ fontSize: 22, maxWidth: 760 }}>{c.description || meta.label}</h1>
          <p className="page-sub">
            <Icon.pin size={12} style={{ verticalAlign: -2 }} /> {c.address || c.ward || 'Pune'} · filed {timeAgo(c.created_at)} by {c.citizen_name}
            {' · '}<b style={{ color: 'var(--txt-1)' }}>{c.department}</b>
          </p>
        </div>
        {sla && !['Resolved', 'Closed'].includes(c.status) && (
          <div className="card card-pad" style={{ minWidth: 190, borderColor: sla.breached ? 'rgba(239,68,68,.45)' : 'var(--line)' }}>
            <div className="tiny dim">SLA target</div>
            <div style={{ fontWeight: 800, fontSize: 19, color: sla.breached ? '#f87171' : 'var(--txt-0)' }}>{sla.label}</div>
            <div className="tiny dim" style={{ marginTop: 2 }}>due {fmtDate(c.sla_due_at)}</div>
          </div>
        )}
      </div>

      <div className="card card-pad" style={{ marginBottom: 18 }}>
        <StatusStepper status={c.status} />
        <div className="tiny dim" style={{ marginTop: 10 }}>
          {pending
            ? 'Not routed yet — waiting for the citizen to confirm the category.'
            : `Auto-assigned to ${c.department}${c.officer_name ? ` · ${c.officer_name}` : ''} · no manual dispatch involved.`}
        </div>
      </div>

      {/* The one human question, only for the citizen, only when the AI was unsure */}
      {pending && user.role === 'citizen' && (
        <div className="card card-pad" style={{ marginBottom: 18, borderColor: 'rgba(245,158,11,.5)' }}>
          <div className="card-title">Which of these is it?</div>
          <p className="card-sub">Your answer sends it to the department straight away.</p>
          <div className="grid" style={{ gridTemplateColumns: 'repeat(3,1fr)', gap: 8, marginBottom: 12 }}>
            {CATEGORY_LIST.map((k) => {
              const on = pick === k.key;
              return (
                <button key={k.key} type="button" onClick={() => setPick(k.key)} style={{
                  display: 'flex', alignItems: 'center', gap: 8, padding: '9px 11px', borderRadius: 10, cursor: 'pointer',
                  textAlign: 'left', fontFamily: 'inherit',
                  background: on ? `${cat(k.key).color}1f` : 'rgba(148,163,184,.06)',
                  border: `1px solid ${on ? `${cat(k.key).color}88` : 'var(--line)'}`, color: 'var(--txt-0)',
                }}>
                  <span style={{ color: cat(k.key).color }}>{k.icon}</span>
                  <span><span style={{ display: 'block', fontSize: 12.8, fontWeight: 650 }}>{k.short}</span>
                    <span className="tiny dim">{k.department}</span></span>
                </button>
              );
            })}
          </div>
          <button className="btn btn-primary" onClick={confirmCategory} disabled={busy || !pick}>
            <Icon.route size={15} /> Send to {pick ? departmentOf(pick) : 'department'}
          </button>
        </div>
      )}

      <div className="grid" style={{ gridTemplateColumns: 'minmax(0,1fr) 350px', gap: 18, alignItems: 'start' }}>
        <div className="grid" style={{ gap: 16 }}>
          <div className="card" style={{ overflow: 'hidden' }}>
            <div className="row" style={{ padding: '14px 18px', borderBottom: '1px solid var(--line)' }}>
              <b style={{ fontSize: 13.6 }}>Evidence & routing</b>
              <div className="spacer" />
              <span className="tiny dim">{c.ai_tier} · {c.ai_latency_ms ? `${c.ai_latency_ms} ms` : '—'}</span>
            </div>
            <div style={{ padding: 18, display: 'grid', gridTemplateColumns: c.image_url ? '280px 1fr' : '1fr', gap: 18 }}>
              {c.image_url && (
                <img src={c.image_url} alt="evidence" style={{ width: '100%', borderRadius: 12, border: '1px solid var(--line-strong)', objectFit: 'cover', aspectRatio: '4/3' }} />
              )}
              <div>
                <div className="row" style={{ gap: 12, marginBottom: 14 }}>
                  <div style={{ width: 40, height: 40, borderRadius: 11, background: `${meta.color}1f`, color: meta.color, display: 'grid', placeItems: 'center', fontSize: 17, border: `1px solid ${meta.color}45` }}>{meta.icon}</div>
                  <div>
                    <div style={{ fontWeight: 750 }}>{meta.label}</div>
                    <div className="tiny dim">{pending ? 'Awaiting citizen confirmation' : `Auto-routed to ${c.department}`}</div>
                  </div>
                  <div style={{ flex: 1 }} />
                  <div className="right">
                    <div style={{ fontWeight: 800, fontSize: 20 }}>{(c.confidence * 100).toFixed(1)}%</div>
                    <div className="tiny dim">confidence</div>
                  </div>
                </div>
                {(c.ai_ranking || []).slice(0, 3).map((r) => {
                  const m = cat(r.category);
                  return (
                    <div key={r.category} className="row" style={{ marginBottom: 6 }}>
                      <span style={{ width: 88, fontSize: 12, color: 'var(--txt-2)' }}>{m.short}</span>
                      <div className="conf-bar" style={{ flex: 1 }}><i style={{ width: `${Math.max(1.5, r.confidence * 100)}%`, background: m.color }} /></div>
                      <span className="mono tiny" style={{ width: 46, textAlign: 'right', color: 'var(--txt-2)' }}>{(r.confidence * 100).toFixed(1)}%</span>
                    </div>
                  );
                })}
                <div className="divider" />
                <div className="row wrap" style={{ gap: 8 }}>
                  <span className="chip" style={{ cursor: 'default' }}>Bc base +{c.priority_breakdown?.base ?? '—'}</span>
                  <span className="chip" style={{ cursor: 'default' }}>Cb conf +{c.priority_breakdown?.confidence ?? 0}</span>
                  <span className="chip" style={{ cursor: 'default' }}>Lb density +{c.priority_breakdown?.density ?? 0}</span>
                  <span className="chip" style={{ cursor: 'default' }}>Db dup +{c.priority_breakdown?.duplicate ?? 0}</span>
                  <span className="chip on" style={{ cursor: 'default' }}>= P {c.priority_score}/100</span>
                </div>
                {c.routing?.reason && (
                  <div style={{ marginTop: 12, padding: '10px 12px', borderRadius: 10, background: 'rgba(99,102,241,.07)', border: '1px solid rgba(99,102,241,.22)' }}>
                    <div className="tiny dim">Routing decision</div>
                    <div className="small" style={{ marginTop: 2 }}>{c.routing.reason}</div>
                  </div>
                )}
                {c.is_duplicate && c.duplicate_meta && (
                  <div style={{ marginTop: 12, padding: '10px 12px', borderRadius: 10, background: 'rgba(245,158,11,.07)', border: '1px solid rgba(245,158,11,.24)' }}>
                    <div className="row" style={{ justifyContent: 'space-between' }}>
                      <span className="small"><b style={{ color: '#fbbf24' }}>Duplicate cluster</b> · linked to <span className="mono">{c.duplicate_of}</span></span>
                      <span className="mono tiny">score {c.duplicate_meta.combined}</span>
                    </div>
                    <div className="row wrap" style={{ gap: 14, marginTop: 6 }}>
                      <span className="tiny dim">visual {c.duplicate_meta.visual_similarity}</span>
                      <span className="tiny dim">pHash {c.duplicate_meta.phash_similarity}</span>
                      <span className="tiny dim">distance {c.duplicate_meta.distance_m} m</span>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>

          <div className="card card-pad">
            <b style={{ fontSize: 13.6 }}>History & remarks</b>
            <div style={{ marginTop: 14 }}>
              {(c.timeline || []).map((h, i) => (
                <div key={h.id || i} style={{ display: 'flex', gap: 12, paddingBottom: 16, position: 'relative' }}>
                  <div style={{ width: 26, flex: 'none', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                    <div style={{ width: 10, height: 10, borderRadius: 99, background: i === (c.timeline.length - 1) ? 'var(--brand-2)' : 'var(--brand)', marginTop: 4, boxShadow: '0 0 0 3px rgba(99,102,241,.16)' }} />
                    {i < c.timeline.length - 1 && <div style={{ width: 1.5, flex: 1, background: 'var(--line-strong)', marginTop: 4 }} />}
                  </div>
                  <div style={{ flex: 1 }}>
                    <div className="row" style={{ gap: 8 }}>
                      <b style={{ fontSize: 12.8 }}>{h.to_status}</b>
                      {h.from_status && h.from_status !== h.to_status && <span className="tiny dim">from {h.from_status}</span>}
                      <span className="spacer" />
                      <span className="tiny dim">{fmtDate(h.created_at)}</span>
                    </div>
                    <div className="tiny muted" style={{ marginTop: 2 }}>{h.remark}</div>
                    <div className="tiny dim" style={{ marginTop: 1 }}>by {h.actor}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="grid" style={{ gap: 16 }}>
          <MiniMap complaints={[c]} height={230} highlight={c.id} />

          {user.role === 'officer' && !pending && NEXT[c.status]?.length > 0 && (
            <div className="card card-pad">
              <div className="card-title">Update this ticket</div>
              <p className="card-sub">Your change reaches the citizen instantly.</p>
              <div className="row" style={{ gap: 6, marginBottom: 10, flexWrap: 'wrap' }}>
                {NEXT[c.status].map((s) => (
                  <button key={s} className={`chip ${status === s ? 'on' : ''}`} onClick={() => setStatus(s)}>{s}</button>
                ))}
              </div>
              <label className="field"><span>Remark (visible to the citizen)</span>
                <textarea rows={2} value={remark} onChange={(e) => setRemark(e.target.value)} placeholder="e.g. Site inspected, work order raised." />
              </label>
              <button className="btn btn-primary" style={{ width: '100%' }} onClick={changeStatus} disabled={busy || !status}>
                {busy ? 'Updating…' : `Mark as ${status}`}
              </button>
            </div>
          )}

          {(user.role === 'officer' || user.role === 'admin') && (
            <div className="card card-pad">
              <div className="card-title">Add a remark</div>
              <p className="card-sub">Field note, ETA or blocker — no status change.</p>
              <textarea rows={2} value={note} onChange={(e) => setNote(e.target.value)} placeholder="e.g. Material ordered; fix scheduled tomorrow 10 am." />
              <button className="btn" style={{ width: '100%', marginTop: 10 }} onClick={addNote} disabled={busy || !note.trim()}>
                Post remark
              </button>
            </div>
          )}

          {user.role === 'officer' && c.is_duplicate && (
            <div className="card card-pad" style={{ borderColor: 'rgba(245,158,11,.35)' }}>
              <div className="card-title">Duplicate handling</div>
              <p className="card-sub">This report is a suspected duplicate of <span className="mono">{c.duplicate_of}</span>. Merging boosts the parent's priority.</p>
              <button className="btn" style={{ width: '100%' }} onClick={async () => {
                try { await api.mergeDuplicate(c.id, c.duplicate_of); toast('Merged', 'Parent priority recalculated', 'ok'); load(); }
                catch (e) { toast('Merge failed', e.message, 'error'); }
              }}><Icon.copy size={14} /> Confirm merge</button>
            </div>
          )}

          {user.role === 'citizen' && (
            <>
              {['Resolved', 'Closed'].includes(c.status) && !c.feedback_rating && (
                <div className="card card-pad">
                  <div className="card-title">Was this resolved?</div>
                  <p className="card-sub">Your rating trains the next version of the priority model.</p>
                  <div className="row" style={{ gap: 6, marginBottom: 10 }}>
                    {[1, 2, 3, 4, 5].map((n) => (
                      <button key={n} onClick={() => setRating(n)} style={{
                        background: 'none', border: 0, cursor: 'pointer', padding: 0,
                        color: n <= rating ? '#fbbf24' : 'var(--txt-3)',
                      }}><Icon.star size={22} fill={n <= rating ? '#fbbf24' : 'none'} /></button>
                    ))}
                  </div>
                  <button className="btn btn-primary" style={{ width: '100%' }} onClick={giveFeedback}>Submit feedback</button>
                  {c.status === 'Resolved' && (
                    <button className="btn btn-ghost btn-sm" style={{ width: '100%', marginTop: 8 }} onClick={reopen}>Issue still exists — reopen</button>
                  )}
                </div>
              )}
              {c.feedback_rating && (
                <div className="card card-pad center">
                  <div className="tiny dim">Your rating</div>
                  <div style={{ marginTop: 4 }}>{'★'.repeat(c.feedback_rating)}<span style={{ color: 'var(--txt-3)' }}>{'★'.repeat(5 - c.feedback_rating)}</span></div>
                </div>
              )}
            </>
          )}

          <div className="card card-pad">
            <div className="card-title" style={{ marginBottom: 10 }}>Filing details</div>
            {[
              ['Complaint ID', c.display_id],
              ['Filed on', fmtDate(c.created_at)],
              ['Department', c.department],
              ['Assigned to', c.officer_name || (pending ? 'Awaiting your confirmation' : `${c.department} queue`)],
              ['Ward', c.ward || '—'],
              ['Last update', timeAgo(c.updated_at)],
            ].map(([k, v]) => (
              <div key={k} className="row" style={{ justifyContent: 'space-between', padding: '5px 0', gap: 10 }}>
                <span className="tiny dim">{k}</span>
                <span className="tiny" style={{ textAlign: 'right', fontWeight: 550 }}>{v}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
