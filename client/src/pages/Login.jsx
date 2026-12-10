/** Login / registration — split hero with live product story + demo accounts. */
import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useApp } from '../lib/store.jsx';
import Icon from '../components/Icons.jsx';

const DEMO = [
  { role: 'Citizen', email: 'citizen@civiceye.in', password: 'citizen123', tone: '#6366f1' },
  { role: 'Officer · Roads', email: 'road@civiceye.in', password: 'officer123', tone: '#f97316' },
  { role: 'Officer · Streetlight', email: 'electrical@civiceye.in', password: 'officer123', tone: '#eab308' },
  { role: 'Officer · Water', email: 'water@civiceye.in', password: 'officer123', tone: '#3b82f6' },
  { role: 'Officer · Drainage', email: 'drainage@civiceye.in', password: 'officer123', tone: '#06b6d4' },
  { role: 'Administrator', email: 'admin@civiceye.in', password: 'admin123', tone: '#14b8a6' },
];

export default function Login() {
  const { login, register, toast } = useApp();
  const nav = useNavigate();
  const [mode, setMode] = useState('login');
  const [form, setForm] = useState({ email: '', password: '', name: '', department: 'Road & Infrastructure' });
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    try {
      if (mode === 'login') await login(form.email, form.password);
      else {
        await register({
          name: form.name, email: form.email, password: form.password,
          role: 'citizen', ward: 'Ward 12 – Kothrud',
        });
      }
      nav('/app');
    } catch (err) {
      toast('Could not sign in', err.message, 'error');
    } finally { setBusy(false); }
  };

  const quick = async (d) => {
    setBusy(true);
    try { await login(d.email, d.password); nav('/app'); }
    catch (err) { toast('Demo login failed', err.message, 'error'); }
    finally { setBusy(false); }
  };

  return (
    <div className="auth-wrap">
      <div className="auth-hero">
        <div>
          <div className="row" style={{ gap: 12, marginBottom: 40 }}>
            <div className="brand-mark" style={{ width: 44, height: 44 }}>
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2">
                <circle cx="12" cy="12" r="7.5" /><circle cx="12" cy="12" r="2.4" fill="#fff" stroke="none" />
                <path d="M12 1.5v3M12 19.5v3M1.5 12h3M19.5 12h3" strokeLinecap="round" />
              </svg>
            </div>
            <div>
              <div style={{ fontWeight: 800, fontSize: 19, letterSpacing: '-0.02em' }}>CivicEye AI</div>
              <div className="tiny dim" style={{ letterSpacing: '0.16em', textTransform: 'uppercase' }}>Smart Civic Intelligence</div>
            </div>
          </div>

          <h1 style={{ fontSize: 40, lineHeight: 1.12, fontWeight: 800, letterSpacing: '-0.035em', margin: '0 0 14px', maxWidth: 560 }}>
            One photo.<br />
            <span style={{ background: 'linear-gradient(90deg,#a5b4fc,#5eead4)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' }}>
              Zero paperwork.
            </span>
          </h1>
          <p style={{ color: 'var(--txt-2)', maxWidth: 470, fontSize: 15.2, margin: '0 0 38px' }}>
            Citizens report a civic issue with one photo. AI names the issue, scores its urgency and sends it
            straight to the department that fixes it — no admin, no queue, no phone call.
          </p>

          <div style={{ maxWidth: 460 }}>
            <Feat icon={<Icon.target size={16} />} title="Classifies in 6 civic categories" body="Zero-shot CLIP ViT-B/32 — pothole, garbage, water leak, streetlight, drainage, footpath." />
            <Feat icon={<Icon.copy size={16} />} title="Kills duplicate tickets" body="Fuses 512-d visual embeddings, perceptual hashing and an 80 m geofence to merge redundant reports." />
            <Feat icon={<Icon.route size={16} />} title="Routing needs no human" body="Category → department is a fixed table. The ticket lands in that department's work queue as Assigned in the same request." />
          </div>
        </div>

        <div className="row wrap" style={{ gap: 26, color: 'var(--txt-3)', fontSize: 12.5 }}>
          <span>◆ 73.6% top-1 accuracy (n = 87)</span>
          <span>◆ 166 ms p50 latency</span>
          <span>◆ 85.3% accuracy at 86.2% coverage</span>
        </div>
      </div>

      <div className="auth-panel">
        <div className="auth-card">
          <h2 style={{ margin: '0 0 4px', fontSize: 22, letterSpacing: '-0.02em' }}>{mode === 'login' ? 'Welcome back' : 'Create your account'}</h2>
          <p className="muted small" style={{ margin: '0 0 22px' }}>
            {mode === 'login' ? 'Sign in to your CivicEye workspace.' : 'Join CivicEye and start reporting civic issues.'}
          </p>

          <form onSubmit={submit}>
            {mode === 'register' && (
              <label className="field"><span>Full name</span>
                <input required value={form.name} onChange={set('name')} placeholder="e.g. Ayush Mahajan" />
              </label>
            )}
            <label className="field"><span>Email</span>
              <input required type="email" value={form.email} onChange={set('email')} placeholder="you@example.com" autoComplete="username" />
            </label>
            <label className="field"><span>Password</span>
              <input required type="password" value={form.password} onChange={set('password')} placeholder="••••••••" autoComplete="current-password" />
            </label>
            <button className="btn btn-primary" style={{ width: '100%', padding: '11px' }} disabled={busy}>
              {busy ? 'Signing in…' : mode === 'login' ? 'Sign in' : 'Create account'}
            </button>
          </form>

          <div className="center small muted" style={{ margin: '14px 0' }}>
            {mode === 'login' ? "New here? " : 'Already have an account? '}
            <a style={{ color: '#a5b4fc', cursor: 'pointer', fontWeight: 650 }} onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>
              {mode === 'login' ? 'Create an account' : 'Sign in'}
            </a>
          </div>

          <div className="divider" />
          <div className="tiny dim" style={{ letterSpacing: '0.12em', textTransform: 'uppercase', marginBottom: 10 }}>One-click demo roles</div>
          <div className="grid" style={{ gridTemplateColumns: '1fr 1fr', gap: 8 }}>
            {DEMO.map((d) => (
              <button key={d.email} className="btn btn-ghost btn-sm" disabled={busy} onClick={() => quick(d)}
                style={{ justifyContent: 'flex-start', borderColor: `${d.tone}55`, background: `${d.tone}14` }}>
                <span style={{ width: 7, height: 7, borderRadius: 99, background: d.tone, flex: 'none' }} />
                <span style={{ fontSize: 12, fontWeight: 650 }}>{d.role}</span>
              </button>
            ))}
          </div>
          <p className="tiny dim" style={{ marginTop: 14, lineHeight: 1.6 }}>
            Demo build for MIT-WPU B.Tech Capstone 2026-27. All data is local and synthetic; photos are illustrative civic imagery.
          </p>
        </div>
      </div>
    </div>
  );
}

function Feat({ icon, title, body }) {
  return (
    <div className="feat">
      <div className="feat-ico">{icon}</div>
      <div><h4>{title}</h4><p>{body}</p></div>
    </div>
  );
}
