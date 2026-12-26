// Evaluates completion criteria from content (vocabulary: content/STATUS.md CRITERIA). Only keys present are checked.
import type { Telemetry } from '../ble/protocol';
import type { RunStats } from '../ble/recorder';

export interface CheckItem { key: string; label: string; ok: boolean; detail?: string }
export interface DriveCtx { stats: RunStats; stopped: boolean; tel: Telemetry | null; connected: boolean }

const validDist = (t: Telemetry | null) => (t && t.distMm > 0 ? t.distMm : null);
const sec = (ms: number) => `${Math.round(ms / 100) / 10}s`;
/** armDelivered is `{driveMsMin: N}` (a bare number is accepted too) */
const driveMin = (v: unknown) => Number(typeof v === 'object' && v ? (v as { driveMsMin?: number }).driveMsMin : v) || 0;
const armLabel = (key: string, v: unknown) => key === 'armGrabbed' ? 'Grab something with the arm (lift to the top)' : `Grab, drive ${sec(driveMin(v))}, then drop`;
const armItem = (key: string, v: unknown, s: RunStats): CheckItem => ({ key, label: armLabel(key, v),
  ok: key === 'armGrabbed' ? s.armGrabbed : s.deliveredMs !== null && s.deliveredMs >= driveMin(v),
  detail: key === 'armDelivered' && s.deliveredMs !== null ? `carried ${sec(s.deliveredMs)}` : undefined });

export function evalDriveCheck(check: Record<string, any> | undefined, c: DriveCtx): CheckItem[] {
  const out: CheckItem[] = []; const s = c.stats; const d = validDist(c.tel);
  const add = (key: string, label: string, ok: boolean, detail?: string) => out.push({ key, label, ok, detail });
  for (const [k, v] of Object.entries(check ?? {})) {
    switch (k) {
      case 'motorsRunMs': add(k, `Drive for ${sec(v)} in total`, s.motorsRunMs >= v, `${sec(s.motorsRunMs)} / ${sec(v)}`); break;
      case 'slowMs': add(k, `Drive slowly (under 40%) for ${sec(v)}`, s.slowMs >= v, `${sec(s.slowMs)} / ${sec(v)}`); break;
      case 'fastMs': add(k, `Drive fast (over 80%) for ${sec(v)}`, s.fastMs >= v, `${sec(s.fastMs)} / ${sec(v)}`); break;
      case 'turns': add(k, `Make ${v} turns`, s.turns >= v, `${s.turns} / ${v}`); break;
      case 'straightRuns': add(k, `Make ${v} straight drives`, s.straightRuns >= v, `${s.straightRuns} / ${v}`); break;
      case 'leftAndRight': if (v) add(k, 'Turn left and turn right', s.leftTurns > 0 && s.rightTurns > 0); break;
      case 'ledColours': add(k, `Show ${v} different light colours`, s.colours.size >= v, `${s.colours.size} / ${v}`); break;
      case 'beeps': add(k, `Beep ${v} time${v > 1 ? 's' : ''}`, s.beeps >= v, `${s.beeps} / ${v}`); break;
      case 'trimSet': if (v) add(k, 'Set the wheel trim', s.trimSet); break;
      case 'distanceBelowMm': add(k, `Distance below ${v} mm`, d !== null && d < v, d ? `now ${d} mm` : 'no echo'); break;
      case 'distanceAboveMm': add(k, `Distance above ${v} mm`, d !== null && d > v, d ? `now ${d} mm` : 'no echo'); break;
      case 'stopped': if (v) add(k, 'Robot is stopped', c.stopped); break;
      case 'stopsBeforeMm': add(k, `Stopped closer than ${v} mm`, c.stopped && d !== null && d < v); break;
      case 'armGrabbed': case 'armDelivered': if (v !== false) out.push(armItem(k, v, s)); break;
      default: add(k, `${k}: ${JSON.stringify(v)} (not checked automatically)`, true);
    }
  }
  return out;
}

export function evalSensorGoal(goal: unknown, tel: Telemetry | null, connected: boolean): CheckItem[] | null {
  if (!goal || typeof goal !== 'object') return null; // plain text goal: nothing to check
  const g = goal as Record<string, any>; const out: CheckItem[] = [];
  const add = (key: string, label: string, ok: boolean, detail?: string) => out.push({ key, label, ok, detail });
  if (g.connected) add('connected', 'Robot connected and sending data', connected && !!tel);
  if (Array.isArray(g.betweenMm)) { const d = validDist(tel);
    add('betweenMm', `Distance between ${g.betweenMm[0]} and ${g.betweenMm[1]} mm`, d !== null && d >= g.betweenMm[0] && d <= g.betweenMm[1], d ? `now ${d} mm` : 'no echo'); }
  if (typeof g.below === 'number') {
    const l = tel?.lineL ?? 4095, r = tel?.lineR ?? 4095; const sides = g.sides ?? 'any';
    const ok = !!tel && (sides === 'both' ? l < g.below && r < g.below : sides === 'left' ? l < g.below : sides === 'right' ? r < g.below : l < g.below || r < g.below);
    add('below', `Line sensor value below ${g.below} (${sides})`, ok, tel ? `L ${l}  R ${r}` : 'no data');
  }
  if (!out.length && g.show) add('show', `Reading the ${g.show} sensor`, connected && !!tel);
  return out;
}

export interface RunSummary {
  ran: boolean; error?: string; durationMs: number; stats: RunStats; finalDist: number | null; stoppedAtEnd: boolean; startedOnButton: boolean;
}
export interface ProgramInfo { blockTypes: string[]; blockCount: number; runs: RunSummary[] }

export const runStopsOk = (g: Record<string, any>, r: RunSummary) =>
  r.ran && (g.stopsBeforeMm === undefined || (r.finalDist !== null && r.finalDist < g.stopsBeforeMm)) &&
  (g.minStopMm === undefined || (r.finalDist !== null && r.finalDist > g.minStopMm));

export function evalProgramGoal(goal: unknown, info: ProgramInfo): CheckItem[] {
  const out: CheckItem[] = []; if (!goal || typeof goal !== 'object') return out;
  const g = goal as Record<string, any>;
  const add = (key: string, label: string, ok: boolean, detail?: string) => out.push({ key, label, ok, detail });
  const last = info.runs[info.runs.length - 1];
  const okRuns = info.runs.filter((r) => r.ran);
  if (Array.isArray(g.usesBlocks)) for (const b of g.usesBlocks) add(`uses:${b}`, `Use the "${b.replace(/^mbot_/, '').replace(/_/g, ' ')}" block`, info.blockTypes.includes(b));
  if (g.maxBlocks) add('maxBlocks', `Use at most ${g.maxBlocks} blocks`, info.blockCount > 0 && info.blockCount <= g.maxBlocks, `${info.blockCount} blocks`);
  if (g.ranWithoutError) add('ranWithoutError', 'Run the program without errors', !!last && last.ran);
  if (!last || !last.ran) {
    for (const k of ['minTurns', 'ledColours', 'beepPitches', 'stopsBeforeMm', 'runSeconds', 'minDistanceMm', 'followLineMs', 'startsOnButton'])
      if (g[k] !== undefined) add(k, k === 'startsOnButton' ? 'Start the program with the button' : `${k}: ${g[k]}`, false);
    for (const k of ['armGrabbed', 'armDelivered']) if (g[k]) add(k, armLabel(k, g[k]), false);
    return out;
  }
  const s = last.stats;
  for (const k of ['armGrabbed', 'armDelivered']) if (g[k]) out.push(armItem(k, g[k], s));
  if (g.minTurns) add('minTurns', `Turn at least ${g.minTurns} times`, s.turns >= g.minTurns, `${s.turns}`);
  if (g.ledColours) add('ledColours', `Show ${g.ledColours} colours`, s.colours.size >= g.ledColours, `${s.colours.size}`);
  if (g.beepPitches) add('beepPitches', `Beep with ${g.beepPitches} different pitches`, s.pitches.size >= g.beepPitches, `${s.pitches.size}`);
  if (g.runSeconds) add('runSeconds', `Program runs for ${g.runSeconds} seconds`, last.durationMs >= g.runSeconds * 1000, sec(last.durationMs));
  if (g.minDistanceMm) add('minDistanceMm', `Never closer than ${g.minDistanceMm} mm`, s.minDist === null || s.minDist >= g.minDistanceMm, s.minDist ? `closest ${s.minDist} mm` : '');
  if (g.followLineMs) add('followLineMs', `Keep going for ${sec(g.followLineMs)}`, s.motorsRunMs >= g.followLineMs, sec(s.motorsRunMs));
  if (g.startsOnButton) add('startsOnButton', 'Program waited for the button', last.startedOnButton);
  if (g.stopsBeforeMm !== undefined || g.minStopMm !== undefined) {
    const need = g.tests ?? 1; const pass = okRuns.filter((r) => runStopsOk(g, r)).length;
    const lbl = `Stop ${g.minStopMm ? `${g.minStopMm}-` : ''}${g.stopsBeforeMm ?? ''} mm from the wall`;
    add('stops', g.tests ? `${lbl} in ${need} tests` : lbl, pass >= need, `${pass} / ${need} runs`);
  } else if (g.tests) add('tests', `Run ${g.tests} tests`, okRuns.length >= g.tests, `${okRuns.length} / ${g.tests}`);
  return out;
}
