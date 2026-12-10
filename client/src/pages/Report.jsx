/**
 * Citizen report flow.
 *
 * Three visible steps, nothing else:
 *   1. one photo            (auto GPS, optional note)
 *   2. AI reads it          → /analyze returns category + department, saves nothing
 *   3. submit               → auto-assigned to the department, status 'Assigned'
 *
 * If the AI cannot read the photo with confidence, step 2 asks ONE question —
 * "which of these is it?" — and the citizen's answer routes the complaint.
 * No admin, no queue, no dropdown by default.
 */
import React, { useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../lib/api.js';
import { useApp } from '../lib/store.jsx';
import Icon from '../components/Icons.jsx';
import MiniMap from '../components/MiniMap.jsx';
import { CATEGORY_LIST, departmentOf } from '../lib/departments.js';
import { cat, fmtPct } from '../lib/format.js';

const WARDS = ['Ward 12 – Kothrud', 'Ward 08 – Shivajinagar', 'Ward 21 – Hadapsar', 'Ward 05 – Pimpri', 'Ward 17 – Viman Nagar'];

export default function Report() {
  const { toast } = useApp();
  const nav = useNavigate();
  const fileRef = useRef(null);

  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [coords, setCoords] = useState({ lat: 18.5204, lng: 73.8567 });
  const [gpsState, setGpsState] = useState('idle');
  const [desc, setDesc] = useState('');
  const [ward, setWard] = useState(WARDS[0]);
  const [address, setAddress] = useState('');

  const [analysis, setAnalysis] = useState(null);   // /analyze result
  const [choice, setChoice] = useState('');         // citizen's pick when the AI is unsure
  const [busy, setBusy] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState(null);
  const [over, setOver] = useState(false);

  const onFile = async (f) => {
    if (!f) return;
    if (!/^image\/(jpeg|png|webp)$/.test(f.type)) return toast('Unsupported file', 'Use JPEG, PNG or WebP.', 'error');
    if (f.size > 8 * 1024 * 1024) return toast('File too large', 'Maximum upload size is 8 MB.', 'error');
    setFile(f);
    setPreview(URL.createObjectURL(f));
    setResult(null);
    setAnalysis(null);
    setChoice('');
    await analyze(f);
  };

  /** Step 2 — ask the AI what it sees. Saves nothing. */
  const analyze = async (f = file) => {
    if (!f) return;
    setBusy(true);
    try {
      const form = new FormData();
      form.append('image', f);
      form.append('lat', coords.lat);
      form.append('lng', coords.lng);
      form.append('description', desc);
      const r = await api.analyzeComplaint(form);
      setAnalysis(r.preview);
      setChoice(r.preview.will_auto_assign ? r.preview.classification.category : '');
      if (!r.preview.will_auto_assign) {
        toast('Not sure about this photo', 'Pick the category — we will route it instantly.', 'warn');
      }
    } catch (e) {
      toast('Could not read the photo', e.message, 'error');
    } finally { setBusy(false); }
  };

  const useMyLocation = () => {
    if (!navigator.geolocation) return toast('Geolocation unavailable', 'Enter coordinates manually.', 'warn');
    setGpsState('locating');
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setCoords({ lat: +pos.coords.latitude.toFixed(6), lng: +pos.coords.longitude.toFixed(6) });
        setGpsState('ok');
        toast('Location captured', `±${Math.round(pos.coords.accuracy)} m accuracy`, 'ok');
      },
      () => {
        setGpsState('error');
        toast('Could not get location', 'Using default Pune coordinates — adjust below.', 'warn');
      },
      { enableHighAccuracy: true, timeout: 8000 }
    );
  };

  /** Step 3 — submit. Category is included only when the citizen had to answer. */
  const submit = async (e) => {
    e.preventDefault();
    if (!file) return toast('Add a photo', 'A photograph is required.', 'warn');
    if (analysis && !analysis.will_auto_assign && !choice) {
      return toast('One thing left', 'Pick the category so it reaches the right department.', 'warn');
    }
    setSubmitting(true);
    try {
      const form = new FormData();
      form.append('image', file);
      form.append('lat', coords.lat);
      form.append('lng', coords.lng);
      form.append('description', desc);
      form.append('address', address);
      form.append('ward', ward);
      if (choice && analysis && !analysis.will_auto_assign) form.append('category', choice);
      const r = await api.createComplaint(form);
      setResult(r);
      toast(
        r.complaint.status === 'Assigned' ? 'Assigned automatically' : 'Filed — needs one confirmation',
        `${r.complaint.display_id} → ${r.complaint.department}`,
        'ok'
      );
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } catch (err) {
      toast('Submission failed', err.message, 'error');
    } finally { setSubmitting(false); }
  };

  const reset = () => {
    setFile(null); setPreview(null); setDesc(''); setResult(null); setAnalysis(null);
    setAddress(''); setChoice('');
  };

  /* ───────────────────────── success screen ───────────────────────── */
  if (result) {
    const c = result.complaint;
    const assigned = c.status === 'Assigned';
    return (
      <div className="page">
        <div className="page-head">
          <div>
            <div className="badge" style={{
              background: assigned ? 'rgba(52,211,153,.13)' : 'rgba(245,158,11,.13)',
              color: assigned ? '#6ee7b7' : '#fbbf24',
              borderColor: assigned ? 'rgba(52,211,153,.35)' : 'rgba(245,158,11,.4)',
              marginBottom: 8,
            }}>
              <Icon.check size={12} /> {assigned ? 'Auto-assigned' : 'Filed · one step left'}
            </div>
            <h1 className="page-title">{c.display_id} {assigned ? `is with ${c.department}` : 'needs your confirmation'}</h1>
            <p className="page-sub">
              {assigned
                ? 'The department team can already see it in their work queue. Every status change reaches you here.'
                : 'Choose the category below and it goes straight to the right department.'}
            </p>
          </div>
          <div className="row">
            <button className="btn btn-ghost" onClick={reset}><Icon.refresh size={15} /> Report another</button>
            <button className="btn btn-primary" onClick={() => nav(`/app/complaints/${c.id}`)}>
              Track complaint <Icon.arrowRight size={15} />
            </button>
          </div>
        </div>

        {!assigned && (
          <div className="card card-pad" style={{ marginBottom: 16, borderColor: 'rgba(245,158,11,.45)' }}>
            <div className="card-title">Which of these is it?</div>
            <p className="card-sub">Your answer routes the complaint immediately — no office visit, no call.</p>
            <ConfirmPicker
              value={choice}
              onChange={setChoice}
              onSubmit={async () => {
                setSubmitting(true);
                try {
                  const r = await api.confirmComplaint(c.id, choice);
                  toast('Assigned', `${c.display_id} → ${r.complaint.department}`, 'ok');
                  setResult({ ...result, complaint: r.complaint });
                } catch (e) { toast('Could not confirm', e.message, 'error'); }
                finally { setSubmitting(false); }
              }}
              busy={submitting}
            />
          </div>
        )}

        <div className="grid" style={{ gridTemplateColumns: 'minmax(0,1fr) 320px', gap: 16, alignItems: 'start' }}>
          <div className="card card-pad">
            <div className="card-title" style={{ marginBottom: 12 }}>What the AI decided</div>
            <div className="grid" style={{ gridTemplateColumns: 'repeat(3,1fr)', gap: 12 }}>
              <Fact label="Category" value={cat(c.category_key).label} />
              <Fact label="Routed to" value={c.department} />
              <Fact label="Priority" value={`${c.priority_level} · ${c.priority_score}`} />
              <Fact label="Confidence" value={fmtPct(c.confidence, 1)} />
              <Fact label="Officer" value={c.officer_name || 'Department queue'} />
              <Fact label="Status" value={c.status} />
            </div>
            <div className="divider" />
            <div className="small muted" style={{ lineHeight: 1.6 }}>
              <b style={{ color: 'var(--txt-0)' }}>What happens next:</b> the department officer opens the ticket,
              moves it to <i>In Progress</i> when work starts, adds remarks, and marks it <i>Resolved</i> when done.
              You see each of those changes live — and the admin sees the same queue for monitoring, not for assigning.
            </div>
          </div>
          <div className="grid" style={{ gap: 16 }}>
            <div className="card card-pad">
              <div className="card-title" style={{ marginBottom: 10 }}>Evidence</div>
              {preview && <img src={preview} alt="reported" style={{ width: '100%', borderRadius: 10, border: '1px solid var(--line-strong)' }} />}
              <div className="divider" />
              <Row k="Location" v={c.address || `${coords.lat.toFixed(4)}, ${coords.lng.toFixed(4)}`} />
              <Row k="Ward" v={c.ward} />
              <Row k="SLA due" v={new Date(c.sla_due_at).toLocaleString('en-IN')} />
            </div>
            <MiniMap complaints={[c]} height={230} highlight={c.id} />
          </div>
        </div>
      </div>
    );
  }

  /* ─────────────────────────── form ─────────────────────────── */
  const needsChoice = analysis && !analysis.will_auto_assign;
  const detected = analysis ? cat(analysis.classification.category) : null;
  const detectedDept = analysis ? analysis.department : null;

  return (
    <div className="page" style={{ maxWidth: 1100 }}>
      <div className="page-head">
        <div>
          <h1 className="page-title">Report a civic issue</h1>
          <p className="page-sub">One photo. We detect the issue and send it to the department that fixes it.</p>
        </div>
        <div className="row wrap small dim" style={{ gap: 14 }}>
          <span><b style={{ color: 'var(--txt-0)' }}>1</b> Photo</span>
          <Icon.arrowRight size={13} />
          <span><b style={{ color: 'var(--txt-0)' }}>2</b> AI detects</span>
          <Icon.arrowRight size={13} />
          <span><b style={{ color: 'var(--txt-0)' }}>3</b> Sent to department</span>
        </div>
      </div>

      <form onSubmit={submit} className="grid" style={{ gridTemplateColumns: 'minmax(0,1fr) 360px', gap: 18, alignItems: 'start' }}>
        <div className="grid" style={{ gap: 16 }}>
          {/* 1 · photo */}
          <div className="card card-pad">
            <div className="card-title">1 · Photograph the issue</div>
            <p className="card-sub">Straight-on framing, good light. JPEG, PNG or WebP up to 8 MB.</p>
            <div
              className={`dropzone ${over ? 'over' : ''}`}
              onDragOver={(e) => { e.preventDefault(); setOver(true); }}
              onDragLeave={() => setOver(false)}
              onDrop={(e) => { e.preventDefault(); setOver(false); onFile(e.dataTransfer.files?.[0]); }}
              onClick={() => fileRef.current?.click()}
            >
              <input ref={fileRef} type="file" accept="image/jpeg,image/png,image/webp" hidden onChange={(e) => onFile(e.target.files?.[0])} />
              {preview ? (
                <div>
                  <img src={preview} alt="preview" style={{ maxWidth: '100%', maxHeight: 280, borderRadius: 10, border: '1px solid var(--line-strong)' }} />
                  <div className="small muted" style={{ marginTop: 10 }}>{file.name} · {(file.size / 1024).toFixed(0)} KB — click to replace</div>
                </div>
              ) : (
                <div>
                  <div style={{ width: 52, height: 52, borderRadius: 14, background: 'rgba(99,102,241,.14)', border: '1px solid rgba(99,102,241,.3)', display: 'grid', placeItems: 'center', margin: '0 auto 12px', color: '#a5b4fc' }}>
                    <Icon.camera size={24} />
                  </div>
                  <div style={{ fontWeight: 700 }}>Drop a photo here, or click to choose</div>
                  <div className="small dim" style={{ marginTop: 4 }}>Pothole · garbage · streetlight · water leak · drain · footpath</div>
                </div>
              )}
            </div>
          </div>

          {/* 2 · AI verdict / confirmation */}
          {file && (
            <div className="card card-pad" style={{ borderColor: needsChoice ? 'rgba(245,158,11,.5)' : 'rgba(52,211,153,.4)' }}>
              <div className="row" style={{ justifyContent: 'space-between', marginBottom: 10 }}>
                <div className="card-title" style={{ marginBottom: 0 }}>2 · What the AI sees</div>
                {analysis && (
                  <span className="badge" style={{ background: 'rgba(148,163,184,.1)', color: 'var(--txt-2)', borderColor: 'var(--line)' }}>
                    {analysis.tier === 'L1-live-clip' ? 'CLIP model' : 'offline model'} · {analysis.latency_ms} ms
                  </span>
                )}
              </div>

              {busy && !analysis && <div className="small muted">Reading the photo…</div>}

              {analysis && !needsChoice && (
                <>
                  <div className="row" style={{ gap: 12 }}>
                    <div style={iconBox(detected.color)}>{detected.icon}</div>
                    <div style={{ flex: 1 }}>
                      <div style={{ fontWeight: 750, fontSize: 16 }}>{detected.label}</div>
                      <div className="tiny muted">{fmtPct(analysis.classification.confidence, 1)} confidence · will go to <b>{detectedDept}</b></div>
                    </div>
                    <span className="badge" style={{ background: 'rgba(52,211,153,.13)', color: '#6ee7b7', borderColor: 'rgba(52,211,153,.35)' }}>
                      <Icon.route size={12} /> auto-assigned
                    </span>
                  </div>
                  <div className="tiny dim" style={{ marginTop: 10 }}>
                    Not right? <a style={{ color: '#a5b4fc', cursor: 'pointer', fontWeight: 650 }} onClick={() => { setAnalysis({ ...analysis, will_auto_assign: false }); setChoice(analysis.classification.category); }}>Choose the category yourself</a>
                  </div>
                </>
              )}

              {needsChoice && (
                <>
                  <div className="row" style={{ gap: 10, alignItems: 'flex-start', marginBottom: 12 }}>
                    <Icon.alert size={18} style={{ color: '#fbbf24', marginTop: 1 }} />
                    <div className="small" style={{ color: 'var(--txt-1)', lineHeight: 1.55 }}>
                      <b>We could not read this photo confidently.</b> Pick the category — it routes the complaint
                      immediately, and the citizen never has to wait for a human to sort it.
                    </div>
                  </div>
                  <ConfirmPicker value={choice} onChange={setChoice} />
                </>
              )}
            </div>
          )}

          {/* 3 · where + note */}
          <div className="card card-pad">
            <div className="card-title">3 · Where is it?</div>
            <p className="card-sub">GPS is captured automatically — needed so the department crew can find it.</p>
            <div className="row" style={{ gap: 10, marginBottom: 12, flexWrap: 'wrap' }}>
              <button type="button" className="btn btn-primary btn-sm" onClick={useMyLocation} disabled={gpsState === 'locating'}>
                <Icon.target size={14} /> {gpsState === 'locating' ? 'Locating…' : 'Use my current location'}
              </button>
              <span className="tiny dim">or adjust manually</span>
            </div>
            <div className="grid" style={{ gridTemplateColumns: '1fr 1fr', gap: 10 }}>
              <label className="field"><span>Latitude</span>
                <input type="number" step="0.000001" value={coords.lat} onChange={(e) => setCoords({ ...coords, lat: +e.target.value })} />
              </label>
              <label className="field"><span>Longitude</span>
                <input type="number" step="0.000001" value={coords.lng} onChange={(e) => setCoords({ ...coords, lng: +e.target.value })} />
              </label>
              <label className="field"><span>Ward</span>
                <select value={ward} onChange={(e) => setWard(e.target.value)}>{WARDS.map((w) => <option key={w}>{w}</option>)}</select>
              </label>
              <label className="field"><span>Landmark / address</span>
                <input value={address} onChange={(e) => setAddress(e.target.value)} placeholder="e.g. Karve Road bus stop" />
              </label>
            </div>
            <label className="field" style={{ marginBottom: 0 }}><span>Note for the crew <span className="dim">(optional)</span></span>
              <textarea rows={2} maxLength={500} value={desc} onChange={(e) => setDesc(e.target.value)}
                placeholder="e.g. Deep pothole near the bus stop, two-wheelers skidding every morning." />
            </label>
            {file && (
              <button type="button" className="btn btn-ghost btn-sm" style={{ marginTop: 10 }} onClick={() => analyze()} disabled={busy}>
                <Icon.refresh size={13} /> {busy ? 'Re-reading…' : 'Re-read photo with this note'}
              </button>
            )}
          </div>
        </div>

        {/* summary rail */}
        <div className="grid" style={{ gap: 16, position: 'sticky', top: 78, minWidth: 0 }}>
          <div className="card card-pad hero-card">
            <div className="hero-glow" />
            <div className="row" style={{ justifyContent: 'space-between', marginBottom: 12 }}>
              <span className="card-title">What happens when you submit</span>
              <Icon.sparkle size={17} style={{ color: '#a5b4fc' }} />
            </div>
            <Step n={1} t="AI reads the photo" d="Six civic categories. You see the confidence." />
            <Step n={2} t="Category → department" d="A fixed table, no admin in the middle." />
            <Step n={3} t="Lands in the work queue" d="Status becomes Assigned; the officer is notified." />
            <Step n={4} t="You follow it live" d="In Progress → Resolved, with the officer's remarks." />
            <div className="divider" />
            <div className="small muted" style={{ lineHeight: 1.55, marginBottom: 12 }}>
              {analysis && !needsChoice
                ? <>Ready to send to <b style={{ color: 'var(--txt-0)' }}>{detectedDept}</b>.</>
                : needsChoice
                ? 'Pick a category above, then submit.'
                : 'Choose a photo — the AI reads it before you send anything.'}
            </div>
            <button className="btn btn-primary" style={{ width: '100%', padding: 12 }} disabled={submitting || busy || !file || (needsChoice && !choice)}>
              {submitting ? 'Sending…' : <><Icon.route size={16} /> {needsChoice ? 'Submit with my category' : 'Submit & auto-assign'}</>}
            </button>
          </div>

          <MiniMap complaints={[{ ...coords, id: 0, display_id: 'PIN', category_key: 'pothole', priority_level: 'Medium', description: 'Your reported location', address: address || 'Selected point' }]} height={200} highlight={0} />

          <div className="card card-pad">
            <div className="tiny dim" style={{ letterSpacing: '.1em', textTransform: 'uppercase', marginBottom: 8 }}>Where each issue goes</div>
            {CATEGORY_LIST.map((c) => (
              <div key={c.key} className="row" style={{ justifyContent: 'space-between', padding: '4px 0', gap: 8 }}>
                <span className="tiny" style={{ color: cat(c.key).color }}>{c.icon} {c.short}</span>
                <span className="tiny dim" style={{ textAlign: 'right' }}>{departmentOf(c.key)}</span>
              </div>
            ))}
          </div>
        </div>
      </form>
    </div>
  );
}

/** The one question — used both before submit and after filing. */
function ConfirmPicker({ value, onChange, onSubmit, busy }) {
  return (
    <>
      <div className="grid" style={{ gridTemplateColumns: '1fr 1fr', gap: 8 }}>
        {CATEGORY_LIST.map((c) => {
          const on = value === c.key;
          const meta = cat(c.key);
          return (
            <button
              type="button"
              key={c.key}
              onClick={() => onChange(c.key)}
              style={{
                display: 'flex', alignItems: 'center', gap: 9, padding: '10px 11px', borderRadius: 10, cursor: 'pointer',
                textAlign: 'left', fontFamily: 'inherit',
                background: on ? `${meta.color}1f` : 'rgba(148,163,184,.06)',
                border: `1px solid ${on ? `${meta.color}88` : 'var(--line)'}`,
                color: 'var(--txt-0)',
              }}
            >
              <span style={{ color: meta.color, fontSize: 14 }}>{c.icon}</span>
              <span style={{ minWidth: 0 }}>
                <span style={{ display: 'block', fontSize: 12.8, fontWeight: 650 }}>{c.short}</span>
                <span className="tiny dim" style={{ display: 'block' }}>{c.department}</span>
              </span>
            </button>
          );
        })}
      </div>
      {onSubmit && (
        <button type="button" className="btn btn-primary" style={{ width: '100%', marginTop: 12 }} disabled={!value || busy} onClick={onSubmit}>
          {busy ? 'Assigning…' : <><Icon.route size={15} /> Send to {value ? departmentOf(value) : 'department'}</>}
        </button>
      )}
    </>
  );
}

const iconBox = (color) => ({
  width: 46, height: 46, borderRadius: 12, display: 'grid', placeItems: 'center', flex: 'none',
  background: `${color}1f`, color, fontSize: 20, border: `1px solid ${color}45`,
});

function Step({ n, t, d }) {
  return (
    <div className="row" style={{ gap: 11, alignItems: 'flex-start', marginBottom: 11 }}>
      <div style={{ width: 22, height: 22, borderRadius: 7, background: 'rgba(99,102,241,.16)', border: '1px solid rgba(99,102,241,.34)', display: 'grid', placeItems: 'center', fontSize: 11, fontWeight: 800, color: '#a5b4fc', flex: 'none' }}>{n}</div>
      <div><div style={{ fontWeight: 650, fontSize: 13 }}>{t}</div><div className="tiny muted" style={{ lineHeight: 1.45 }}>{d}</div></div>
    </div>
  );
}

function Fact({ label, value }) {
  return (
    <div style={{ padding: '9px 11px', borderRadius: 10, background: 'rgba(148,163,184,.06)', border: '1px solid var(--line)' }}>
      <div className="tiny dim">{label}</div>
      <div style={{ fontWeight: 700, fontSize: 13.2, marginTop: 2 }}>{value}</div>
    </div>
  );
}

function Row({ k, v }) {
  return (
    <div className="row" style={{ justifyContent: 'space-between', padding: '4px 0', gap: 10 }}>
      <span className="dim tiny" style={{ textTransform: 'uppercase', letterSpacing: '.08em' }}>{k}</span>
      <span style={{ textAlign: 'right', fontSize: 12.6 }}>{v}</span>
    </div>
  );
}
