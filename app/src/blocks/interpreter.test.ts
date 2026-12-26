import { describe, expect, it } from 'vitest';
import { MockRobot, MockTransport, MockDriver } from '../ble/mockRobot';
import { RobotLink } from '../ble/robot';
import { evalDriveCheck, evalProgramGoal } from '../content/criteria';
import { programInfo, ProgramAborted, runProgram, type WorkspaceJSON } from './interpreter';
import { robotApi, runOnRobot } from './runner';

const num = (n: number) => ({ shadow: { type: 'math_number', fields: { NUM: n } } });
const ws = (...b: any[]): WorkspaceJSON => ({ blocks: { blocks: b } });
async function setup(wall = 1000, scale = 20) {
  const drv = new MockDriver({ timeScale: scale, wallMm: wall }); const link = new RobotLink(drv.robot.now.bind(drv.robot));
  await link.connect(drv, 'MOCK'); return { drv, link };
}
describe('interpreter on mock robot', () => {
  it('repeat 4 { move, turn } counts turns and highlights', async () => {
    const { link } = await setup(); const hl: string[] = [];
    const prog = ws({ type: 'controls_repeat_ext', id: 'r', inputs: { TIMES: num(4), DO: { block: { type: 'mbot_move', id: 'm', fields: { DIR: 'FWD', MS: 1000 },
      next: { block: { type: 'mbot_move', id: 't', fields: { DIR: 'LEFT', MS: 500 } } } } } } });
    const s = await runOnRobot(link, prog, 60, new AbortController().signal, (id) => id && hl.push(id));
    expect(s.ran).toBe(true); expect(s.stats.turns).toBe(4); expect(s.stats.straightRuns).toBe(4); expect(hl).toContain('t');
    expect(programInfo(prog).blockTypes).toContain('controls_repeat_ext');
    await link.disconnect();
  });
  it('if distance < 200 -> stop; while-until stops before wall', async () => {
    const { link, drv } = await setup(900, 4);
    const prog = ws({ type: 'mbot_move_until', fields: { DIR: 'FWD', MM: 150 }, next: { block: { type: 'mbot_led', fields: { COLOUR: '#ff0000' } } } });
    const s = await runOnRobot(link, prog, 50, new AbortController().signal);
    expect(s.ran).toBe(true); expect(s.finalDist).not.toBeNull(); expect(s.finalDist!).toBeLessThan(160); expect(s.stoppedAtEnd).toBe(true);
    expect(drv.robot.ledCount).toBe(1);
    const prog2 = ws({ type: 'controls_if', inputs: { IF0: { block: { type: 'logic_compare', fields: { OP: 'LT' }, inputs: { A: { block: { type: 'mbot_distance' } }, B: num(5000) } } },
      DO0: { block: { type: 'mbot_beep', fields: { HZ: 440, MS: 100 } } } } });
    const s2 = await runOnRobot(link, prog2, 50, new AbortController().signal);
    expect(s2.stats.beeps).toBe(1);
    await link.disconnect();
  });
  it('STOP aborts a running program', async () => {
    const { link } = await setup(); const ac = new AbortController();
    const p = runOnRobot(link, ws({ type: 'controls_whileUntil', fields: { MODE: 'WHILE' }, inputs: { BOOL: { block: { type: 'logic_boolean', fields: { BOOL: 'TRUE' } } },
      DO: { block: { type: 'mbot_wait', fields: { MS: 100 } } } } }), 50, ac.signal);
    setTimeout(() => ac.abort(), 100); const s = await p; expect(s.ran).toBe(false); expect(s.error).toBeUndefined();
    await link.disconnect();
  });
  it('grab, drive, drop with the arm: criteria met', async () => {
    const { link, drv } = await setup(1500, 1); await link.config('arm', 1);
    const prog = ws({ type: 'mbot_arm_grab', next: { block: { type: 'mbot_move', fields: { DIR: 'FWD', MS: 600 }, next: { block: { type: 'mbot_arm_drop' } } } } });
    const s = await runOnRobot(link, prog, 50, new AbortController().signal);
    expect(s.error).toBeUndefined(); expect(s.stats.armGrabbed).toBe(true); expect(s.stats.deliveredMs).toBe(600); expect(drv.robot.armPos).toBeLessThanOrEqual(2);
    expect(evalProgramGoal({ armGrabbed: true, armDelivered: { driveMsMin: 500 }, usesBlocks: ['mbot_arm_grab'] }, { ...programInfo(prog), runs: [s] }).every((i) => i.ok)).toBe(true);
    expect(evalDriveCheck({ armDelivered: { driveMsMin: 2000 } }, { stats: s.stats, stopped: true, tel: null, connected: true })[0].ok).toBe(false);
    await link.disconnect();
  }, 10000);
  it('arm block without an enabled arm gives a friendly error (E 5)', async () => {
    const { link } = await setup();
    const s = await runOnRobot(link, ws({ type: 'mbot_arm_set', fields: { POS: 50 } }), 50, new AbortController().signal);
    expect(s.ran).toBe(false); expect(s.error).toMatch(/not enabled/);
    await link.disconnect();
  });
  it('rejects empty workspace and unknown blocks', async () => {
    const api = robotApi(new RobotLink(), 50);
    await expect(runProgram(ws(), { robot: api, signal: new AbortController().signal })).rejects.toThrow();
    await expect(runProgram(ws({ type: 'nope' }), { robot: api, signal: new AbortController().signal })).rejects.toThrow(/Unknown block/);
    void ProgramAborted; void MockRobot; void MockTransport;
  });
});
