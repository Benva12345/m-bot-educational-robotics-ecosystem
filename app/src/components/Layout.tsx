import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useApp, useRobot } from '../state/app';
import { useLink } from '../state/hooks';
import { BatteryIcon } from './Telemetry';

export function Layout() {
  const { my, pending, backend } = useApp(); const { link } = useRobot(); useLink(link); const nav = useNavigate();
  const child = my?.role === 'child'; const t = link.telemetry;
  const items = child
    ? [['/home', '🏠', 'Home'], ['/map', '🗺️', 'Levels'], ['/robot', '🤖', 'Robot'], ['/drive', '🎮', 'Drive'], ['/code', '🧩', 'Code'], ['/achievements', '🏆', 'Trophies'], ['/settings', '⚙️', 'Me']]
    : [['/adult', '👪', 'Family'], ['/robot', '🤖', 'Robot'], ['/drive', '🎮', 'Drive'], ['/settings', '⚙️', 'Account']];
  return (
    <div className="app">
      <header className="top">
        <b className="logo" onClick={() => nav(child ? '/home' : '/adult')}>M-Bot</b>
        {backend.mode === 'demo' && <span className="tag">DEMO</span>}
        {pending > 0 && <span className="tag sync" title="Waiting to sync">⟳ {pending}</span>}
        <span className="spacer" />
        <NavLink to="/robot" className={'robot-pill ' + link.status}>{link.status === 'connected' ? <>🤖 {link.info?.name ?? 'Connected'} {t && <BatteryIcon pct={t.battPct} usb={t.usb} low={t.lowBatt} />}</> : '🤖 not connected'}</NavLink>
      </header>
      <main className="content"><Outlet /></main>
      <nav className="tabs">{items.map(([to, ic, label]) => <NavLink key={to} to={to} className={({ isActive }) => 'tab' + (isActive ? ' active' : '')}><span>{ic}</span>{label}</NavLink>)}</nav>
    </div>
  );
}
