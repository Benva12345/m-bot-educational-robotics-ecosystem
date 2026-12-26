import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { CloudBackend } from '../api/cloudBackend';
import { DemoBackend } from '../api/demoBackend';
import { cloudConfigured } from '../api/supabase';
import type { Backend, MyState, SessionInfo } from '../api/types';
import { loadCurriculum } from '../content/loader';
import type { Curriculum } from '../content/types';
import { BleDriver, bleSupported } from '../ble/bleDriver';
import { MockDriver } from '../ble/mockRobot';
import { RobotLink } from '../ble/robot';
import type { RobotDriver } from '../ble/transport';

interface AppCtx {
  backend: Backend; curriculum: Curriculum; session: SessionInfo | null; my: MyState | null; ready: boolean;
  refresh: () => Promise<void>; signOut: (everywhere?: boolean) => Promise<void>; pending: number; recovery: boolean; error: string | null;
}
const Ctx = createContext<AppCtx | null>(null);
export const useApp = () => useContext(Ctx)!;

export function AppProvider({ children }: { children: ReactNode }) {
  const [curriculum, setCur] = useState<Curriculum | null>(null);
  const [backend, setBackend] = useState<Backend | null>(null);
  const [session, setSession] = useState<SessionInfo | null>(null);
  const [my, setMy] = useState<MyState | null>(null);
  const [ready, setReady] = useState(false);
  const [pending, setPending] = useState(0);
  const [recovery, setRecovery] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => { loadCurriculum().then((c) => { setCur(c); setBackend(cloudConfigured ? new CloudBackend(c) : new DemoBackend(c)); }); }, []);

  const refresh = useCallback(async () => {
    if (!backend) return;
    try {
      const s = await backend.getSession(); setSession(s);
      setMy(s ? await backend.getMyState() : null); setError(null);
      setPending(await backend.pendingSync());
    } catch (e) { setError((e as Error).message); }
    setReady(true);
  }, [backend]);

  useEffect(() => {
    if (!backend) return;
    void refresh();
    return backend.onAuthChange((ev) => { if (ev === 'PASSWORD_RECOVERY') setRecovery(true); void refresh(); });
  }, [backend, refresh]);
  useEffect(() => {
    if (!backend) return;
    const t = setInterval(async () => { setPending(await backend.pendingSync()); }, 5000);
    const on = () => { void backend.syncNow().then(refresh); };
    window.addEventListener('online', on);
    return () => { clearInterval(t); window.removeEventListener('online', on); };
  }, [backend, refresh]);

  const signOut = useCallback(async (everywhere = false) => { await backend?.signOut(everywhere); setMy(null); setSession(null); }, [backend]);
  const value = useMemo(() => (backend && curriculum ? { backend, curriculum, session, my, ready, refresh, signOut, pending, recovery, error } : null),
    [backend, curriculum, session, my, ready, refresh, signOut, pending, recovery, error]);
  if (!value) return <div className="center big">Loading M-Bot…</div>;
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

// ---------------- robot ----------------
export type DriverKind = 'ble' | 'mock';
interface RobotCtx { link: RobotLink; driverKind: DriverKind; setDriverKind: (k: DriverKind) => void; driver: RobotDriver; mock: MockDriver; bleOk: boolean;
  connect: (deviceId: string) => Promise<void>; disconnect: () => Promise<void> }
const RCtx = createContext<RobotCtx | null>(null);
export const useRobot = () => useContext(RCtx)!;

export function RobotProvider({ children }: { children: ReactNode }) {
  const { backend, my } = useApp();
  const link = useMemo(() => new RobotLink(), []);
  const mock = useMemo(() => new MockDriver(), []);
  const ble = useMemo(() => new BleDriver(), []);
  const bleOk = bleSupported() && backend.mode !== 'demo';
  const [driverKind, setDriverKind] = useState<DriverKind>(bleOk ? 'ble' : 'mock');
  const driver: RobotDriver = driverKind === 'ble' ? ble : mock;
  const sessionId = useRef<string | null>(null);

  const connect = useCallback(async (id: string) => {
    await link.connect(driver, id);
    if (link.info) { const s = await backend.startRobotSession(link.info.hwid, link.info.fw).catch(() => null); sessionId.current = s?.sessionId ?? null; }
  }, [link, driver, backend]);
  const disconnect = useCallback(async () => {
    await link.disconnect();
    if (sessionId.current) { void backend.endRobotSession(sessionId.current); sessionId.current = null; }
  }, [link, backend]);

  // apply the child's robot preferences after connecting
  const status = link.status;
  const robotPrefs = (my && my.role === 'child' ? my.settings?.robot : null) as { trimL?: number; trimR?: number; safestop?: boolean; arm?: boolean } | null;
  useEffect(() => {
    if (status !== 'connected' || !robotPrefs) return;
    const p = robotPrefs;
    if (typeof p.trimL === 'number') link.config('trimL', p.trimL).catch(() => {});
    if (typeof p.trimR === 'number') link.config('trimR', p.trimR).catch(() => {});
    if (typeof p.safestop === 'boolean') link.config('safestop', p.safestop ? 1 : 0).catch(() => {});
    if (typeof p.arm === 'boolean') link.config('arm', p.arm ? 1 : 0).catch(() => {});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [status]);
  const value = useMemo(() => ({ link, driverKind, setDriverKind, driver, mock, bleOk, connect, disconnect }), [link, driverKind, driver, mock, bleOk, connect, disconnect]);
  return <RCtx.Provider value={value}>{children}</RCtx.Provider>;
}
