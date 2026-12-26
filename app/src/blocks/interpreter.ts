// Async interpreter for serialized Blockly workspaces (Blockly.serialization JSON). No Blockly/DOM dependency => unit-testable.
export interface BNode { type: string; id?: string; fields?: Record<string, any>; inputs?: Record<string, { block?: BNode; shadow?: BNode }>; next?: { block?: BNode } }
export interface WorkspaceJSON { blocks?: { blocks?: BNode[] } }

export interface RobotApi {
  go(l: number, r: number, ms: number): Promise<void>;
  motors(l: number, r: number): void;
  stop(): void;
  led(r: number, g: number, b: number): void;
  beep(hz: number, ms: number): void;
  distance(): number; lineL(): number; lineR(): number; battery(): number; button(): boolean;
  armSet(pos: number): Promise<void>; armPosition(): number;
  speed: number;
}
export interface RunOptions { robot: RobotApi; onHighlight?: (id: string | null) => void; signal: AbortSignal; sleepScale?: number; maxSteps?: number; armTimeoutMs?: number }
export class ProgramAborted extends Error { constructor() { super('stopped'); } }

export function sleep(ms: number, signal: AbortSignal): Promise<void> {
  return new Promise((resolve, reject) => {
    if (signal.aborted) return reject(new ProgramAborted());
    const t = setTimeout(() => { signal.removeEventListener('abort', onAbort); resolve(); }, ms);
    const onAbort = () => { clearTimeout(t); reject(new ProgramAborted()); };
    signal.addEventListener('abort', onAbort, { once: true });
  });
}
const hex = (c: string) => { const m = /^#?([0-9a-f]{6})$/i.exec(c ?? ''); const n = m ? parseInt(m[1], 16) : 0xffffff; return [(n >> 16) & 255, (n >> 8) & 255, n & 255] as const; };
const block = (n: BNode, name: string): BNode | undefined => n.inputs?.[name]?.block ?? n.inputs?.[name]?.shadow;

export function collectBlocks(ws: WorkspaceJSON): BNode[] {
  const out: BNode[] = []; const walk = (b?: BNode) => { if (!b) return; out.push(b);
    for (const i of Object.values(b.inputs ?? {})) walk(i.block ?? i.shadow); walk(b.next?.block); };
  (ws.blocks?.blocks ?? []).forEach(walk); return out;
}
/** Types of real (non-shadow) blocks, and their count. */
export function programInfo(ws: WorkspaceJSON) {
  const out: BNode[] = []; const walk = (b?: BNode) => { if (!b) return; out.push(b); for (const i of Object.values(b.inputs ?? {})) walk(i.block); walk(b.next?.block); };
  (ws.blocks?.blocks ?? []).forEach(walk);
  return { blockTypes: [...new Set(out.map((b) => b.type))], blockCount: out.length };
}

/** Runs the program (top blocks whose type is not a value block; first stack found = main). */
export async function runProgram(ws: WorkspaceJSON, o: RunOptions): Promise<void> {
  const { robot, signal } = o; let steps = 0; const maxSteps = o.maxSteps ?? 200000;
  const tick = async () => { if (signal.aborted) throw new ProgramAborted(); if (++steps > maxSteps) throw new Error('Program ran too long'); await sleep(20, signal); };
  const hl = (b: BNode) => o.onHighlight?.(b.id ?? null);
  const dist = () => { const d = robot.distance(); return d > 0 ? d : 2000; };

  const val = (b: BNode | undefined): any => {
    if (!b) return 0;
    switch (b.type) {
      case 'math_number': return Number(b.fields?.NUM ?? 0);
      case 'logic_boolean': return b.fields?.BOOL === 'TRUE';
      case 'logic_negate': return !val(block(b, 'BOOL'));
      case 'logic_operation': { const a = !!val(block(b, 'A')), c = !!val(block(b, 'B')); return b.fields?.OP === 'OR' ? a || c : a && c; }
      case 'logic_compare': { const a = val(block(b, 'A')), c = val(block(b, 'B'));
        switch (b.fields?.OP) { case 'EQ': return a === c; case 'NEQ': return a !== c; case 'LT': return a < c; case 'LTE': return a <= c; case 'GT': return a > c; case 'GTE': return a >= c; } return false; }
      case 'math_arithmetic': { const a = val(block(b, 'A')), c = val(block(b, 'B'));
        switch (b.fields?.OP) { case 'ADD': return a + c; case 'MINUS': return a - c; case 'MULTIPLY': return a * c; case 'DIVIDE': return c === 0 ? 0 : a / c; case 'POWER': return Math.pow(a, c); } return 0; }
      case 'mbot_distance': return dist();
      case 'mbot_line_left': return robot.lineL();
      case 'mbot_line_right': return robot.lineR();
      case 'mbot_battery': return robot.battery();
      case 'mbot_arm_position': return robot.armPosition();
      case 'mbot_button': return robot.button();
      case 'mbot_obstacle': return dist() < Number(b.fields?.MM ?? 150);
    }
    throw new Error(`Unknown value block: ${b.type}`);
  };

  /** send A <pos>, then wait until telemetry says the arm got there */
  const arm = async (pos: number) => {
    const target = Math.max(0, Math.min(100, Math.round(pos)));
    try { await race(robot.armSet(target), signal); }
    catch (e) { if (/^E5\b/.test((e as Error).message)) throw new Error('The arm is not enabled. Switch on "Arm module attached" in Me.'); throw e; }
    const t0 = Date.now();
    while (robot.armPosition() < 0 || Math.abs(robot.armPosition() - target) > 2) {
      if (Date.now() - t0 > (o.armTimeoutMs ?? 4000)) throw new Error('The arm did not get there in time');
      await sleep(50, signal);
    }
  };

  const stack = async (b: BNode | undefined): Promise<void> => {
    for (let cur = b; cur; cur = cur.next?.block) { await exec(cur); }
  };
  const exec = async (b: BNode): Promise<void> => {
    if (signal.aborted) throw new ProgramAborted();
    hl(b);
    const p = robot.speed;
    switch (b.type) {
      case 'mbot_move': {
        const ms = Number(b.fields?.MS ?? 1000);
        const [l, r] = { FWD: [p, p], BACK: [-p, -p], LEFT: [-p, p], RIGHT: [p, -p] }[b.fields?.DIR as string] ?? [p, p];
        await race(robot.go(l, r, ms), signal); return;
      }
      case 'mbot_motors': await race(robot.go(Number(b.fields?.L), Number(b.fields?.R), Number(b.fields?.MS)), signal); return;
      case 'mbot_move_until': {
        const sign = b.fields?.DIR === 'BACK' ? -1 : 1; const limit = Number(b.fields?.MM ?? 150); const t0 = Date.now();
        try {
          while (robot.distance() === 0 || robot.distance() >= limit) {
            if (Date.now() - t0 > 15000 * (o.sleepScale ?? 1)) break;
            robot.motors(sign * p, sign * p); await sleep(100, signal);
          }
        } finally { robot.stop(); }
        return;
      }
      case 'mbot_stop': robot.stop(); return;
      case 'mbot_arm_set': await arm(Number(b.fields?.POS ?? 0)); return;
      case 'mbot_arm_grab': await arm(100); return;
      case 'mbot_arm_drop': await arm(0); return;
      case 'mbot_wait': await sleep(Number(b.fields?.MS ?? 0), signal); return;
      case 'mbot_led': robot.led(...hex(b.fields?.COLOUR)); return;
      case 'mbot_beep': { const ms = Number(b.fields?.MS ?? 300); robot.beep(Number(b.fields?.HZ ?? 440), ms); await sleep(ms + 50, signal); return; }
      case 'controls_repeat_ext': { const n = Math.min(1000, Math.floor(val(block(b, 'TIMES')))); const body = b.inputs?.DO?.block;
        for (let i = 0; i < n; i++) { hl(b); await stack(body); await tick(); } return; }
      case 'controls_whileUntil': { const until = b.fields?.MODE === 'UNTIL'; const body = b.inputs?.DO?.block;
        while (true) { hl(b); const c = !!val(block(b, 'BOOL')); if (until ? c : !c) break; await stack(body); await tick(); } return; }
      case 'controls_if': {
        for (let i = 0; b.inputs?.[`IF${i}`] || b.inputs?.[`DO${i}`]; i++) {
          if (val(block(b, `IF${i}`))) { await stack(b.inputs?.[`DO${i}`]?.block); return; }
        }
        if (b.inputs?.ELSE) await stack(b.inputs.ELSE.block); return;
      }
    }
    throw new Error(`Unknown block: ${b.type}`);
  };
  const tops = (ws.blocks?.blocks ?? []);
  const main = tops.find((b) => !['mbot_distance', 'mbot_line_left', 'mbot_line_right', 'mbot_battery', 'mbot_button', 'mbot_obstacle', 'mbot_arm_position', 'math_number', 'logic_boolean', 'logic_compare', 'logic_operation', 'logic_negate', 'math_arithmetic'].includes(b.type));
  if (!main) throw new Error('Add some blocks first!');
  try { await stack(main); } finally { o.onHighlight?.(null); }
}

function race<T>(p: Promise<T>, signal: AbortSignal): Promise<T> {
  return new Promise((resolve, reject) => {
    if (signal.aborted) return reject(new ProgramAborted());
    const onAbort = () => reject(new ProgramAborted());
    signal.addEventListener('abort', onAbort, { once: true });
    p.then((v) => { signal.removeEventListener('abort', onAbort); resolve(v); }, (e) => { signal.removeEventListener('abort', onAbort); reject(e); });
  });
}
