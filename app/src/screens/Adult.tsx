import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Keypad } from '../components/Keypad';
import { useApp } from '../state/app';
import { XpBar } from './Home';

const AVATARS = ['robot', 'tractor', 'digger', 'car', 'rocket', 'star'];
const AV: Record<string, string> = { robot: '🤖', tractor: '🚜', digger: '🏗️', car: '🚗', rocket: '🚀', star: '⭐' };

export function AdultDashboard() {
  const { my, backend, curriculum, refresh, signOut } = useApp(); const nav = useNavigate();
  const [form, setForm] = useState({ username: '', pin: '', avatar: 'robot' }); const [creating, setCreating] = useState(false);
  const [reset, setReset] = useState<{ id: string; pin: string } | null>(null); const [err, setErr] = useState(''); const [note, setNote] = useState('');
  if (!my || my.role !== 'adult') return null;
  const run = async (fn: () => Promise<unknown>, ok?: string) => { setErr(''); try { await fn(); await refresh(); if (ok) setNote(ok); } catch (e) { setErr((e as Error).message); } };
  return (
    <div className="card wide">
      <h2>👪 Family</h2>
      <div className="panel"><small>Family code (kids need it to log in)</small><div className="familycode">{my.family_code}</div></div>
      {err && <p className="error">{err}</p>}{note && <p className="note">{note}</p>}
      {my.children.map((c) => {
        const lv = curriculum.levels.find((l) => l.order === c.level);
        return (
          <section className="panel child" key={c.id}>
            <h3>{AV[c.avatar] ?? '🤖'} {c.username}</h3>
            <p>Level {c.level}{lv ? `: ${lv.title}` : ''} · {c.completions.length}/{curriculum.activities.length} activities · {c.achievements.length} trophies</p>
            <XpBar s={c} />
            {c.last_activity_at && <small>Last played {new Date(c.last_activity_at).toLocaleDateString()}</small>}
            <div className="row">
              <button className="btn small" onClick={() => setReset({ id: c.id, pin: '' })}>Reset PIN</button>
              <button className="btn small danger" onClick={() => { if (confirm(`Delete ${c.username} and all progress? This cannot be undone.`)) void run(() => backend.deleteChild(c.id), 'Child deleted'); }}>Delete</button>
            </div>
            {reset?.id === c.id && <div className="panel"><p>New 6-digit PIN for {c.username}</p><Keypad value={reset.pin} onChange={(pin) => setReset({ id: c.id, pin })} />
              <button className="btn" disabled={reset.pin.length < 6} onClick={() => run(async () => { await backend.resetPin(c.id, reset.pin); setReset(null); }, 'PIN changed')}>Save PIN</button></div>}
          </section>);
      })}
      {my.children.length === 0 && <p className="note">No child profiles yet.</p>}
      {creating ? (
        <form className="panel" onSubmit={(e) => { e.preventDefault(); void run(async () => { await backend.createChild(form.username, form.pin, form.avatar); setCreating(false); setForm({ username: '', pin: '', avatar: 'robot' }); }, 'Child created'); }}>
          <h3>New child</h3>
          <label>Nickname (letters and digits, no real name needed)<input required minLength={3} maxLength={16} value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value.toLowerCase().replace(/[^a-z0-9]/g, '') })} /></label>
          <div className="row">{AVATARS.map((a) => <button type="button" key={a} className={'chip' + (form.avatar === a ? ' on' : '')} onClick={() => setForm({ ...form, avatar: a })}>{AV[a]}</button>)}</div>
          <p>6-digit PIN</p><Keypad value={form.pin} onChange={(pin) => setForm({ ...form, pin })} />
          <div className="row"><button className="btn" disabled={form.pin.length < 6 || form.username.length < 3}>Create</button><button type="button" className="btn alt" onClick={() => setCreating(false)}>Cancel</button></div>
        </form>
      ) : <button className="btn" onClick={() => setCreating(true)}>➕ Add child</button>}
      <section className="panel"><h3>Your data (GDPR)</h3>
        <div className="row">
          <button className="btn alt" onClick={() => run(async () => { const d = await backend.exportData();
            const url = URL.createObjectURL(new Blob([JSON.stringify(d, null, 2)], { type: 'application/json' }));
            const a = document.createElement('a'); a.href = url; a.download = 'mbot-data-export.json'; a.click(); URL.revokeObjectURL(url); }, 'Export downloaded')}>⬇️ Export all data</button>
          <button className="btn danger" onClick={() => { if (prompt('This deletes your account, all children and all progress forever. Type DELETE to confirm.') === 'DELETE') void run(async () => { await backend.deleteAccount(); await signOut(); nav('/'); }); }}>Delete account</button>
        </div>
        <small>Account type: {my.account_type} · consent {my.consent_version} given {new Date(my.consent_at).toLocaleDateString()}</small>
      </section>
    </div>
  );
}
