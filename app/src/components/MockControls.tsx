import { useState } from 'react';
import { useRobot } from '../state/app';
import { useLink } from '../state/hooks';

/** Simulator-only controls so lessons can be completed without hardware. */
export function MockControls() {
  const { link, mock, driverKind } = useRobot(); useLink(link);
  const [auto, setAuto] = useState(true); const [d, setD] = useState(500);
  if (driverKind !== 'mock' || link.status !== 'connected') return null;
  const r = mock.robot;
  return (
    <details className="panel mockctl"><summary>Practice robot controls</summary>
      <label className="row"><input type="checkbox" checked={auto} onChange={(e) => { setAuto(e.target.checked); r.distOverride = e.target.checked ? null : d; }} /> Wall in front moves with the robot</label>
      <label>Distance to the wall: {d} mm<input type="range" min={20} max={2100} value={d} disabled={auto} onChange={(e) => { setD(+e.target.value); r.distOverride = +e.target.value; }} /></label>
      <div>Lights: {r.ledR && r.ledG ? '🟡 yellow' : r.ledR ? '🔴 red' : r.ledG ? '🟢 green' : '⚫ off'}{r.armOn && ` · arm ${Math.round(r.armPos)}%`}</div>
      <div className="row">
        <button className="btn small" onPointerDown={() => { r.lineL = 600; }} onPointerUp={() => { r.lineL = 3200; }}>Left line: dark</button>
        <button className="btn small" onPointerDown={() => { r.lineR = 600; }} onPointerUp={() => { r.lineR = 3200; }}>Right line: dark</button>
        <button className="btn small" onPointerDown={() => r.pressButton(true)} onPointerUp={() => r.pressButton(false)}>Robot button</button>
      </div>
    </details>
  );
}
