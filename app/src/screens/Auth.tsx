import { useState, type FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Keypad } from '../components/Keypad';
import { CONSENT_VERSION } from '../config';
import { useApp } from '../state/app';

const msg = (e: unknown) => (e as Error).message ?? String(e);

export function Welcome() {
  const { backend } = useApp(); const nav = useNavigate();
  return (
    <div className="center welcome">
      <h1>🤖 M-Bot</h1><p className="big">Build it. Drive it. Program it.</p>
      <Link className="btn huge" to="/child/login">I'm a kid</Link>
      <Link className="btn huge alt" to="/adult/login">I'm a parent or teacher</Link>
      {backend.mode === 'demo' && <><p className="note">Demo mode: no server needed. Progress is saved on this device only. Use any name; the demo explorer is called <b>explorer</b>.</p>
        <button className="btn" onClick={async () => { await backend.childSignIn('DEMO42', 'explorer', '000000', true); nav('/home'); }}>▶ Start demo</button></>}
    </div>
  );
}

export function ChildLogin() {
  const { backend, refresh } = useApp(); const nav = useNavigate();
  const [code, setCode] = useState(localStorage.getItem('mbot.family') ?? ''); const [name, setName] = useState(localStorage.getItem('mbot.child') ?? '');
  const [pin, setPin] = useState(''); const [remember, setRemember] = useState(true); const [err, setErr] = useState(''); const [busy, setBusy] = useState(false);
  async function go(p = pin) {
    if (busy) return; setErr(''); setBusy(true);
    try { await backend.childSignIn(code, name, p, remember); localStorage.setItem('mbot.family', code.toUpperCase()); localStorage.setItem('mbot.child', name.toLowerCase()); await refresh(); nav('/home'); }
    catch (e) { setErr(msg(e)); setPin(''); } finally { setBusy(false); }
  }
  return (
    <div className="center card narrow">
      <h2>Hi! Who is playing?</h2>
      <label>Family code<input value={code} onChange={(e) => setCode(e.target.value.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 6))} placeholder="ABC123" autoCapitalize="characters" inputMode="text" className="code" /></label>
      <label>My name<input value={name} onChange={(e) => setName(e.target.value.toLowerCase().replace(/[^a-z0-9]/g, '').slice(0, 16))} placeholder="robofan" autoCapitalize="none" /></label>
      <p className="big">My secret number</p>
      <Keypad value={pin} onChange={setPin} onEnter={() => { if (code.length === 6 && name.length >= 3) void go(); }} />
      <label className="row"><input type="checkbox" checked={remember} onChange={(e) => setRemember(e.target.checked)} /> Remember me on this device</label>
      {err && <p className="error">{err}</p>}
      <button className="btn huge" disabled={busy || pin.length < 6 || !name || code.length < 6} onClick={() => go()}>Let's go!</button>
      <Link to="/">Back</Link>
    </div>
  );
}

export function AdultLogin() {
  const { backend, refresh } = useApp(); const nav = useNavigate();
  const [email, setEmail] = useState(''); const [pw, setPw] = useState(''); const [remember, setRemember] = useState(true); const [err, setErr] = useState(''); const [busy, setBusy] = useState(false);
  async function submit(e: FormEvent) { e.preventDefault(); setBusy(true); setErr('');
    try { await backend.adultSignIn(email, pw, remember); await refresh(); nav('/adult'); } catch (x) { setErr(msg(x)); } finally { setBusy(false); } }
  return (
    <form className="center card narrow" onSubmit={submit}>
      <h2>Parent / teacher login</h2>
      <label>Email<input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" /></label>
      <label>Password<input type="password" required value={pw} onChange={(e) => setPw(e.target.value)} autoComplete="current-password" /></label>
      <label className="row"><input type="checkbox" checked={remember} onChange={(e) => setRemember(e.target.checked)} /> Remember this device</label>
      {err && <p className="error">{err}</p>}
      <button className="btn" disabled={busy}>Log in</button>
      <Link to="/adult/forgot">Forgot password?</Link><Link to="/adult/register">Create an account</Link><Link to="/">Back</Link>
    </form>
  );
}

export function AdultRegister() {
  const { backend } = useApp();
  const [f, setF] = useState({ email: '', pw: '', pw2: '', type: 'parent' as 'parent' | 'teacher', name: '' }); const [consent, setConsent] = useState(false);
  const [err, setErr] = useState(''); const [done, setDone] = useState(false);
  async function submit(e: FormEvent) { e.preventDefault(); setErr('');
    if (f.pw !== f.pw2) return setErr('Passwords do not match');
    if (f.pw.length < 10) return setErr('Password needs at least 10 characters');
    if (!consent) return setErr('Please accept the consent to continue');
    try { const r = await backend.adultSignUp({ email: f.email, password: f.pw, accountType: f.type, displayName: f.name, consentVersion: CONSENT_VERSION }); setDone(r.needsEmailConfirmation); if (!r.needsEmailConfirmation) location.assign('/adult'); }
    catch (x) { setErr(msg(x)); } }
  if (done) return <div className="center card narrow"><h2>Check your email</h2><p>We sent a confirmation link to <b>{f.email}</b>. Open it, then log in.</p><Link className="btn" to="/adult/login">Go to login</Link></div>;
  return (
    <form className="center card narrow" onSubmit={submit}>
      <h2>Create adult account</h2>
      <label>I am a<select value={f.type} onChange={(e) => setF({ ...f, type: e.target.value as 'parent' | 'teacher' })}><option value="parent">Parent / guardian</option><option value="teacher">Teacher</option></select></label>
      <label>Your name (optional)<input value={f.name} onChange={(e) => setF({ ...f, name: e.target.value })} maxLength={60} /></label>
      <label>Email<input type="email" required value={f.email} onChange={(e) => setF({ ...f, email: e.target.value })} autoComplete="email" /></label>
      <label>Password (10+ characters)<input type="password" required minLength={10} value={f.pw} onChange={(e) => setF({ ...f, pw: e.target.value })} autoComplete="new-password" /></label>
      <label>Repeat password<input type="password" required value={f.pw2} onChange={(e) => setF({ ...f, pw2: e.target.value })} autoComplete="new-password" /></label>
      <label className="row consent"><input type="checkbox" checked={consent} onChange={(e) => setConsent(e.target.checked)} />
        <span>I am an adult and I agree that M-Bot stores my email and the learning progress of the child profiles I create (nickname, avatar, progress, saved programs). Children need no email or real name. I can export or delete all data any time. (Consent text {CONSENT_VERSION}; replace with your counsel-approved privacy notice.)</span></label>
      {err && <p className="error">{err}</p>}
      <button className="btn">Sign up</button><Link to="/adult/login">I already have an account</Link>
    </form>
  );
}

export function Forgot() {
  const { backend } = useApp(); const [email, setEmail] = useState(''); const [sent, setSent] = useState(false); const [err, setErr] = useState('');
  async function submit(e: FormEvent) { e.preventDefault(); try { await backend.requestPasswordReset(email); setSent(true); } catch (x) { setErr(msg(x)); } }
  return sent ? <div className="center card narrow"><h2>Email sent</h2><p>If an account exists for {email}, a reset link is on its way.</p><Link to="/adult/login">Back to login</Link></div> :
    <form className="center card narrow" onSubmit={submit}><h2>Reset password</h2>
      <label>Email<input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} /></label>
      {err && <p className="error">{err}</p>}<button className="btn">Send reset link</button><Link to="/adult/login">Back</Link></form>;
}

export function ResetPassword() {
  const { backend } = useApp(); const nav = useNavigate(); const [pw, setPw] = useState(''); const [err, setErr] = useState('');
  async function submit(e: FormEvent) { e.preventDefault(); if (pw.length < 10) return setErr('At least 10 characters');
    try { await backend.updatePassword(pw); nav('/adult'); } catch (x) { setErr(msg(x)); } }
  return <form className="center card narrow" onSubmit={submit}><h2>Choose a new password</h2>
    <label>New password<input type="password" required minLength={10} value={pw} onChange={(e) => setPw(e.target.value)} autoComplete="new-password" /></label>
    {err && <p className="error">{err}</p>}<button className="btn">Save</button></form>;
}
