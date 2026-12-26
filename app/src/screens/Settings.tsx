import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { rememberDevice } from '../api/supabase';
import { useApp, useRobot } from '../state/app';
import { useLink } from '../state/hooks';

export function Settings() {
  const { my, backend, signOut, refresh } = useApp(); const { link } = useRobot(); useLink(link); const nav = useNavigate();
  const child = my?.role === 'child' ? my : null; const robot = (child?.settings?.robot ?? {}) as { speed?: number; trimL?: number; trimR?: number; safestop?: boolean; arm?: boolean };
  const [remember, setRemember] = useState(rememberDevice()); const [note, setNote] = useState(''); const [name, setName] = useState('');
  const [trim, setTrim] = useState({ l: robot.trimL ?? 0, r: robot.trimR ?? 0 });
  const save = async (patch: Partial<typeof robot>) => { await backend.updateSettings({ robot: { ...robot, ...patch } }); await refresh(); };
  const connected = link.status === 'connected';
  return (
    <div className="card">
      <h2>⚙️ {child ? `Me (${child.username})` : 'Account'}</h2>
      {child && <section className="panel"><h3>Robot settings</h3>
        <label>Wheel trim left: {trim.l}%<input type="range" min={-20} max={20} value={trim.l} onChange={(e) => setTrim({ ...trim, l: +e.target.value })}
          onPointerUp={() => { void save({ trimL: trim.l }); if (connected) link.config('trimL', trim.l).catch(() => {}); }} /></label>
        <label>Wheel trim right: {trim.r}%<input type="range" min={-20} max={20} value={trim.r} onChange={(e) => setTrim({ ...trim, r: +e.target.value })}
          onPointerUp={() => { void save({ trimR: trim.r }); if (connected) link.config('trimR', trim.r).catch(() => {}); }} /></label>
        <p className="note">If M-Bot drifts to one side when driving straight, nudge the trim.</p>
        <label className="row"><input type="checkbox" checked={!!robot.safestop} onChange={(e) => { void save({ safestop: e.target.checked }); if (connected) link.config('safestop', e.target.checked ? 1 : 0).catch(() => {}); }} /> Safe-stop (robot refuses to drive forward into walls)</label>
        <label className="row"><input type="checkbox" checked={!!robot.arm} onChange={(e) => { const on = e.target.checked; void save({ arm: on }); if (connected) link.config('arm', on ? 1 : 0).catch((x) => setNote(x.message)); }} /> Arm module attached (add-on grab-and-lift claw)</label>
        <label>Robot name (up to 12 letters)<input value={name} maxLength={12} onChange={(e) => setName(e.target.value.replace(/[^A-Za-z0-9]/g, ''))} /></label>
        <button className="btn small" disabled={!connected || !name} onClick={() => link.config('name', name).then(() => setNote('Name saved on the robot')).catch((e) => setNote(e.message))}>Save name on robot</button>
      </section>}
      <section className="panel"><h3>This device</h3>
        <label className="row"><input type="checkbox" checked={remember} onChange={async (e) => { setRemember(e.target.checked); await backend.setRemember(e.target.checked); }} /> Remember this device (stay logged in)</label>
        <div className="row"><button className="btn" onClick={async () => { await signOut(false); nav('/'); }}>Log out</button>
          {backend.mode === 'cloud' && <button className="btn alt" onClick={async () => { await signOut(true); nav('/'); }}>Log out on all devices</button>}</div>
      </section>
      {note && <p className="note">{note}</p>}
    </div>
  );
}
