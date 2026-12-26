import { useRef, useState } from 'react';
import { useRobot } from '../state/app';
import { useLink } from '../state/hooks';

/** Add-on grab-and-lift arm: two big buttons + position slider; position comes from telemetry. */
export function ArmControls() {
  const { link } = useRobot(); useLink(link);
  const [want, setWant] = useState(0); const [err, setErr] = useState(''); const last = useRef(0);
  const pos = link.telemetry?.armPos ?? -1;
  const send = (p: number) => { setWant(p); setErr(''); last.current = Date.now(); link.arm(p).catch((e) => { if (/^E5/.test(e.message)) setErr('The arm is not switched on. Turn on "Arm module attached" in Me.'); }); };
  return (
    <div className="armctl">
      <div className="row center-row">
        <button className="btn huge go" onClick={() => send(100)}>Grab ↑</button>
        <button className="btn huge alt" onClick={() => send(0)}>Drop ↓</button>
      </div>
      <label className="speed">Arm position: <b>{pos >= 0 ? `${pos}%` : 'not enabled'}</b>
        <input type="range" min={0} max={100} step={5} value={want} aria-label="Arm position"
          onChange={(e) => { const v = +e.target.value; setWant(v); if (Date.now() - last.current > 150) send(v); }}
          onPointerUp={(e) => send(+e.currentTarget.value)} onKeyUp={(e) => send(+e.currentTarget.value)} /></label>
      {err && <p className="error">{err}</p>}
    </div>
  );
}
