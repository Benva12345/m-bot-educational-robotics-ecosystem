import type { RobotLink } from '../ble/robot';
import type { RunSummary } from '../content/criteria';
import { ProgramAborted, runProgram, type RobotApi, type WorkspaceJSON } from './interpreter';

export function robotApi(link: RobotLink, speed: number): RobotApi {
  return {
    speed,
    go: async (l, r, ms) => { let left = ms; while (left > 0) { const c = Math.min(left, 10000); await link.go(l, r, c); left -= c; } },
    motors: (l, r) => link.drive(l, r), stop: () => link.stop(),
    led: (r, g, b) => link.led(r, g, b), beep: (hz, ms) => link.beep(hz, ms),
    distance: () => link.telemetry?.distMm ?? 0, lineL: () => link.telemetry?.lineL ?? 0, lineR: () => link.telemetry?.lineR ?? 0,
    battery: () => link.telemetry?.battPct ?? 0, button: () => link.button,
    armSet: async (pos) => { await link.arm(pos); }, armPosition: () => link.telemetry?.armPos ?? -1,
  };
}

/** Runs a workspace on a robot and returns a summary used for lesson criteria. STOP = controller.abort(). */
export async function runOnRobot(link: RobotLink, ws: WorkspaceJSON, speed: number, signal: AbortSignal, onHighlight?: (id: string | null) => void): Promise<RunSummary> {
  link.recorder.reset();
  const t0 = Date.now(); let error: string | undefined; let ran = false;
  const hasButtonWait = JSON.stringify(ws).includes('mbot_button');
  try { await runProgram(ws, { robot: robotApi(link, speed), signal, onHighlight }); ran = true; }
  catch (e) { if (!(e instanceof ProgramAborted)) error = (e as Error).message; }
  finally { link.stop(); link.abortPending(); }
  await new Promise((r) => setTimeout(r, 400)); // let the last telemetry arrive
  const stats = link.recorder.snapshot();
  return { ran, error, durationMs: Date.now() - t0, stats, finalDist: link.telemetry && link.telemetry.distMm > 0 ? link.telemetry.distMm : stats.lastDist,
    stoppedAtEnd: link.recorder.motorsStopped(), startedOnButton: hasButtonWait && stats.buttonPresses > 0 };
}
