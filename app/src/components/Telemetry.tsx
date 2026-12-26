import { useRobot } from '../state/app';
import { useLink } from '../state/hooks';

export function BatteryIcon({ pct, usb, low }: { pct: number; usb?: boolean; low?: boolean }) {
  return <span className={'battery' + (low ? ' low' : '')} title={`${pct}%`}><span style={{ width: `${pct}%` }} /> <b>{usb ? '🔌' : ''}{pct}%</b></span>;
}
export function Telemetry({ compact }: { compact?: boolean }) {
  const { link } = useRobot(); useLink(link); const t = link.telemetry;
  if (link.status !== 'connected') return <div className="panel warn">Robot not connected</div>;
  if (!t) return <div className="panel">Waiting for data…</div>;
  return (
    <div className={'panel telem' + (compact ? ' compact' : '')}>
      <div><small>Distance</small><b>{t.distMm > 0 ? `${t.distMm} mm` : '— (no echo)'}</b></div>
      <div><small>Line L / R</small><b>{t.lineL} / {t.lineR}</b></div>
      <div><small>Battery</small><BatteryIcon pct={t.battPct} usb={t.usb} low={t.lowBatt} /></div>
      {t.arm && <div><small>Arm</small><b>{t.armPos}%</b></div>}
      {t.locked && <div className="warn wide">Motors are locked ({t.usb ? 'USB plugged in' : 'batteries low: change or recharge the AAs'}).</div>}
      {t.safestop && <div className="warn wide">Safe-stop: something is very close!</div>}
    </div>
  );
}
