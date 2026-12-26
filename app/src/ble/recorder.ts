// Records what the app sent to the robot so lessons can evaluate completion criteria (content/STATUS.md CRITERIA).
import type { Telemetry } from './protocol';

export interface RunStats {
  motorsRunMs: number; slowMs: number; fastMs: number; turns: number; straightRuns: number;
  leftTurns: number; rightTurns: number; colours: Set<string>; beeps: number; pitches: Set<number>;
  trimSet: boolean; armGrabbed: boolean; deliveredMs: number | null; // longest drive carried between a grab and a drop
  buttonPresses: number; minDist: number | null; lastDist: number | null; startedAt: number;
}
type Cls = 'stop' | 'fwd' | 'back' | 'turn';
const cls = (l: number, r: number): Cls =>
  l === 0 && r === 0 ? 'stop' : l > 0 && r > 0 ? 'fwd' : l < 0 && r < 0 ? 'back' : 'turn';

export class Recorder {
  s!: RunStats;
  private m: { l: number; r: number; expiry: number } | null = null;
  private lastAcc = 0;
  private lastCls: Cls = 'stop';
  private carryFrom: number | null = null; // motorsRunMs when the arm grabbed
  constructor(private clock: () => number = Date.now) { this.reset(); }

  reset() {
    const now = this.clock();
    this.s = { motorsRunMs: 0, slowMs: 0, fastMs: 0, turns: 0, straightRuns: 0, leftTurns: 0, rightTurns: 0,
      colours: new Set(), beeps: 0, pitches: new Set(), trimSet: false, armGrabbed: false, deliveredMs: null, buttonPresses: 0, minDist: null, lastDist: null, startedAt: now };
    this.m = null; this.lastAcc = now; this.lastCls = 'stop'; this.carryFrom = null;
  }
  private addTime(l: number, r: number, ms: number) {
    if (ms <= 0) return;
    this.s.motorsRunMs += ms;
    const p = Math.max(Math.abs(l), Math.abs(r));
    if (p < 40) this.s.slowMs += ms;
    if (p > 80) this.s.fastMs += ms;
  }
  private accumulate(now: number) {
    if (this.m) {
      const to = Math.min(now, this.m.expiry);
      this.addTime(this.m.l, this.m.r, to - this.lastAcc);
      if (now >= this.m.expiry) this.m = null;
    }
    this.lastAcc = now;
  }
  private count(l: number, r: number) {
    const c = cls(l, r);
    if (c === 'fwd' || c === 'back') this.s.straightRuns++;
    if (c === 'turn') { this.s.turns++; if (r > l) this.s.leftTurns++; else this.s.rightTurns++; }
  }
  /** call for every line sent to the robot */
  onSend(line: string, now = this.clock()) {
    const p = line.trim().split(/\s+/); const n = p.slice(1).map(Number);
    this.accumulate(now);
    switch (p[0]) {
      case 'M': {
        const [l, r] = n; const c = cls(l, r);
        const cur: Cls = this.m ? this.lastCls : 'stop';
        if (c !== 'stop' && c !== cur) this.count(l, r);
        this.m = c === 'stop' ? null : { l, r, expiry: now + 600 };
        this.lastCls = c; break;
      }
      case 'G': { const [l, r, ms] = n; this.count(l, r); this.addTime(l, r, ms); this.m = null; this.lastCls = 'stop'; break; }
      case 'S': this.m = null; this.lastCls = 'stop'; break;
      case 'L': if (n[0] || n[1]) this.s.colours.add(`${n[0]},${n[1]}`); break; // blue has no LED (rev B)
      case 'B': this.s.beeps++; this.s.pitches.add(n[0]); break;
      case 'C': if (p[1] === 'trimL' || p[1] === 'trimR') this.s.trimSet = true; break;
    }
  }
  onTelemetry(t: Telemetry) {
    if (t.armPos >= 90) { this.accumulate(this.clock()); this.s.armGrabbed = true; this.carryFrom ??= this.s.motorsRunMs; }
    else if (t.armPos >= 0 && t.armPos <= 10 && this.carryFrom !== null) {
      this.accumulate(this.clock()); this.s.deliveredMs = Math.max(this.s.deliveredMs ?? 0, this.s.motorsRunMs - this.carryFrom); this.carryFrom = null;
    }
    this.s.lastDist = t.distMm > 0 ? t.distMm : null;
    if (t.distMm > 0) this.s.minDist = this.s.minDist === null ? t.distMm : Math.min(this.s.minDist, t.distMm);
  }
  onButton(pressed: boolean) { if (pressed) this.s.buttonPresses++; }
  motorsStopped(now = this.clock()) { this.accumulate(now); return this.m === null; }
  snapshot(now = this.clock()): RunStats { this.accumulate(now); return this.s; }
}
