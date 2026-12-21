import { describe, expect, it } from 'vitest';
import { evalDriveCheck, evalProgramGoal, type RunSummary } from '../content/criteria';
import { Recorder } from './recorder';

describe('recorder + drive criteria', () => {
  it('counts turns, straight runs, time, colours', () => {
    let t = 1000; const rec = new Recorder(() => t);
    rec.reset();
    rec.onSend('G 50 50 1000'); rec.onSend('G -50 50 500'); rec.onSend('G 50 50 1000'); rec.onSend('G 50 -50 500');
    rec.onSend('L 255 0 0'); rec.onSend('L 0 255 0'); rec.onSend('B 440 100');
    const s = rec.snapshot();
    expect(s.turns).toBe(2); expect(s.straightRuns).toBe(2); expect(s.motorsRunMs).toBe(3000);
    expect(s.leftTurns).toBe(1); expect(s.rightTurns).toBe(1); expect(s.colours.size).toBe(2); expect(s.beeps).toBe(1);
    const items = evalDriveCheck({ turns: 2, leftAndRight: true, ledColours: 3 }, { stats: s, stopped: true, tel: null, connected: true });
    expect(items.map((i) => i.ok)).toEqual([true, true, false]);
  });
  it('integrates M streams over time and honours the deadman window', () => {
    let t = 0; const rec = new Recorder(() => t); rec.reset();
    for (let i = 0; i < 10; i++) { rec.onSend('M 30 30', t); t += 100; }
    rec.onSend('S', t);
    const s = rec.snapshot(t);
    expect(s.motorsRunMs).toBe(1000); expect(s.slowMs).toBe(1000); expect(s.straightRuns).toBe(1);
    rec.onSend('M 90 90', t); t += 5000; // robot stops itself after 600 ms without M
    expect(rec.snapshot(t).fastMs).toBe(600); expect(rec.motorsStopped(t)).toBe(true);
  });
  it('stopped + distance window', () => {
    const rec = new Recorder(() => 0); const tel: any = { distMm: 100 };
    const ok = evalDriveCheck({ distanceBelowMm: 150, distanceAboveMm: 50, stopped: true }, { stats: rec.snapshot(0), stopped: true, tel, connected: true });
    expect(ok.every((i) => i.ok)).toBe(true);
    const bad = evalDriveCheck({ distanceBelowMm: 150 }, { stats: rec.snapshot(0), stopped: true, tel: { distMm: 0 } as any, connected: true });
    expect(bad[0].ok).toBe(false);
  });
  it('program goals', () => {
    const rec = new Recorder(() => 0); rec.reset(); rec.onSend('G 50 50 1000');
    const run: RunSummary = { ran: true, durationMs: 3000, stats: rec.snapshot(0), finalDist: 120, stoppedAtEnd: true, startedOnButton: false };
    const items = evalProgramGoal({ usesBlocks: ['mbot_move'], maxBlocks: 3, stopsBeforeMm: 150, tests: 2, ranWithoutError: true },
      { blockTypes: ['mbot_move'], blockCount: 2, runs: [run] });
    expect(items.find((i) => i.key === 'stops')!.ok).toBe(false); // needs 2 passing runs
    const items2 = evalProgramGoal({ stopsBeforeMm: 150, tests: 2 }, { blockTypes: [], blockCount: 1, runs: [run, run] });
    expect(items2.find((i) => i.key === 'stops')!.ok).toBe(true);
  });
});
