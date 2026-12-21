import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Telemetry } from '../components/Telemetry';
import type { DeviceInfo } from '../ble/transport';
import { useRobot } from '../state/app';
import { useLink } from '../state/hooks';
import { MockControls } from '../components/MockControls';

export function RobotScreen() {
  const { link, driver, driverKind, setDriverKind, bleOk, connect, disconnect } = useRobot(); useLink(link);
  const [devs, setDevs] = useState<DeviceInfo[]>([]); const [scanning, setScanning] = useState(false); const [err, setErr] = useState('');
  async function scan() {
    setErr(''); setDevs([]); setScanning(true);
    try { await driver.scan((d) => setDevs((x) => (x.some((y) => y.id === d.id) ? x : [...x, d]).sort((a, b) => (b.rssi ?? -100) - (a.rssi ?? -100)))); }
    catch (e) { setErr((e as Error).message || 'Scan failed. Is Bluetooth on?'); } finally { setScanning(false); }
  }
  async function join(d: DeviceInfo) { setErr(''); try { await connect(d.id); } catch (e) { setErr(`Could not connect: ${(e as Error).message}`); } }
  const connected = link.status === 'connected';
  return (
    <div className="card">
      <h2>🤖 My robot</h2>
      {connected ? (
        <>
          <div className="panel ok"><b>Connected to {link.info?.name ?? 'robot'}</b>{link.info && <small> · firmware {link.info.fw} · id {link.info.hwid}</small>}</div>
          <Telemetry />
          <div className="row">
            <button className="btn" onClick={() => link.identify().catch((e) => setErr(e.message))}>👋 Identify (blink + chirp)</button>
            <Link className="btn alt" to="/drive">🎮 Drive</Link>
            <button className="btn danger" onClick={() => disconnect()}>Disconnect</button>
          </div>
          <MockControls />
        </>
      ) : (
        <>
          <p>1. Switch your M-Bot on. 2. Turn on Bluetooth. 3. Tap <b>Scan</b>, pick the robot named <b>M-Bot-XXXX</b> that blinks when you tap <b>Identify</b>.</p>
          <div className="row">
            <button className="btn huge" disabled={scanning || link.status === 'connecting'} onClick={scan}>{scanning ? 'Looking…' : '🔍 Scan'}</button>
          </div>
          <ul className="devlist">{devs.map((d) => (
            <li key={d.id}><span>🤖 <b>{d.name}</b> {d.rssi !== undefined && <small>signal {d.rssi} dBm</small>}</span>
              <button className="btn small" disabled={link.status === 'connecting'} onClick={() => join(d)}>{link.status === 'connecting' ? '…' : 'Connect'}</button></li>))}
            {!scanning && devs.length === 0 && <li className="note">No robots found yet.</li>}</ul>
        </>
      )}
      {err && <p className="error">{err}</p>}
      {link.error && !connected && <p className="error">{link.error}</p>}
      <details className="panel"><summary>Advanced</summary>
        <label className="row"><input type="checkbox" checked={driverKind === 'mock'} disabled={connected} onChange={(e) => setDriverKind(e.target.checked ? 'mock' : 'ble')} />
          Use the practice robot (simulator){!bleOk && ' — Bluetooth is not available in this browser, use Chrome/Edge or the app'}</label>
      </details>
    </div>
  );
}
