import { useEffect, useMemo, useRef, useState } from 'react';
import { DriveLoop } from '../ble/robot';
import { useApp, useRobot } from '../state/app';
import { useLink } from '../state/hooks';
import { ArmControls } from './ArmControls';

const clampP = (n: number) => Math.max(-100, Math.min(100, Math.round(n)));

/** D-pad + tank sliders + speed + big STOP. Sends M at 10 Hz only while held (robot deadman stops it otherwise). */
export function DrivePad({ compact }: { compact?: boolean }) {
  const { link } = useRobot(); useLink(link);
  const { my, backend } = useApp();
  const saved = my && my.role === 'child' ? (my.settings?.robot?.speed as number | undefined) : undefined;
  const [speed, setSpeed] = useState(saved ?? 60);
  const [mode, setMode] = useState<'dpad' | 'tank'>('dpad');
  const loop = useMemo(() => new DriveLoop(link), [link]);
  const speedRef = useRef(speed); speedRef.current = speed;
  const connected = link.status === 'connected';
  const hasArm = !!link.telemetry?.arm || (my?.role === 'child' && !!my.settings?.robot?.arm);
  useEffect(() => {
    const stop = () => loop.release();
    document.addEventListener('visibilitychange', stop); window.addEventListener('blur', stop); window.addEventListener('pagehide', stop);
    return () => { stop(); document.removeEventListener('visibilitychange', stop); window.removeEventListener('blur', stop); window.removeEventListener('pagehide', stop); };
  }, [loop]);
  useEffect(() => { if (!connected) loop.release(); }, [connected, loop]);

  const hold = (l: number, r: number) => ({
    onPointerDown: (e: React.PointerEvent) => { (e.target as Element).setPointerCapture?.(e.pointerId); loop.set(clampP(l * speedRef.current / 100), clampP(r * speedRef.current / 100)); },
    onPointerUp: () => loop.release(), onPointerCancel: () => loop.release(), onLostPointerCapture: () => loop.release(),
    onContextMenu: (e: React.SyntheticEvent) => e.preventDefault(),
  });
  const tank = useRef({ l: 0, r: 0 });
  const slider = (side: 'l' | 'r') => ({
    onPointerDown: (e: React.PointerEvent<HTMLDivElement>) => { e.currentTarget.setPointerCapture(e.pointerId); move(e, side); },
    onPointerMove: (e: React.PointerEvent<HTMLDivElement>) => { if (e.buttons || e.pressure > 0) move(e, side); },
    onPointerUp: () => { tank.current[side] = 0; apply(); }, onPointerCancel: () => { tank.current[side] = 0; apply(); },
  });
  const [vis, setVis] = useState({ l: 0, r: 0 });
  function move(e: React.PointerEvent<HTMLDivElement>, side: 'l' | 'r') {
    const b = e.currentTarget.getBoundingClientRect(); const y = (e.clientY - b.top) / b.height; // 0 top .. 1 bottom
    let v = clampP((0.5 - y) * 200); if (Math.abs(v) < 8) v = 0;
    tank.current[side] = v; apply();
  }
  function apply() {
    const { l, r } = tank.current; setVis({ l, r });
    loop.set(clampP(l * speedRef.current / 100), clampP(r * speedRef.current / 100));
  }
  const stopAll = () => { tank.current = { l: 0, r: 0 }; setVis({ l: 0, r: 0 }); loop.release(); };

  return (
    <div className={'drivepad' + (compact ? ' compact' : '')}>
      {!connected && <div className="panel warn">Connect your robot first (Robot tab) — controls are disabled.</div>}
      <fieldset disabled={!connected} className="padset">
        <div className="row center-row">
          <button className={'chip' + (mode === 'dpad' ? ' on' : '')} onClick={() => setMode('dpad')}>Arrows</button>
          <button className={'chip' + (mode === 'tank' ? ' on' : '')} onClick={() => setMode('tank')}>Two sticks</button>
        </div>
        {mode === 'dpad' ? (
          <div className="dpad">
            <button className="dbtn up" {...hold(1, 1)}>▲</button>
            <button className="dbtn left" {...hold(-1, 1)}>◀</button>
            <button className="dbtn right" {...hold(1, -1)}>▶</button>
            <button className="dbtn down" {...hold(-1, -1)}>▼</button>
          </div>
        ) : (
          <div className="tank">
            {(['l', 'r'] as const).map((s) => (
              <div key={s} className="stick" {...slider(s)}><div className="knob" style={{ top: `${50 - vis[s] / 2}%` }} /><span>{s === 'l' ? 'LEFT' : 'RIGHT'}</span></div>
            ))}
          </div>
        )}
        <label className="speed">Speed: <b>{speed}%</b>
          <input type="range" min={20} max={100} step={5} value={speed}
            onChange={(e) => setSpeed(+e.target.value)} onPointerUp={() => { if (my?.role === 'child') void backend.updateSettings({ robot: { ...(my.settings?.robot ?? {}), speed } }).catch(() => {}); }} /></label>
        <button className="stop" onPointerDown={stopAll} onClick={stopAll}>STOP</button>
        {hasArm && <ArmControls />}
      </fieldset>
    </div>
  );
}
