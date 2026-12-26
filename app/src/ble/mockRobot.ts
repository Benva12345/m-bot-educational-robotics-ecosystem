// A simulated M-Bot implementing SPEC §4, used in demo mode, tests and the browser without hardware.
import { encode, FLAG, LineBuffer } from './protocol';
import type { DeviceInfo, RobotDriver, Transport } from './transport';

export interface MockOptions { timeScale?: number; hwid?: string; wallMm?: number }

export class MockRobot {
  hwid: string; name: string; fw = '1.0.0-mock';
  wall: number; distOverride: number | null = null;
  lineL = 3200; lineR = 3200; battMv = 5200; lowBatt = false; // 4xAA pack
  ledR = 0; ledG = 0; // rev B: red + green LED only
  armOn = false; armPos = 0; armTarget = 0; usb = false; button = false;
  l = 0; r = 0; lastM = 0; goUntil = 0; ledCount = 0;
  periodMs = 200; maxspd = 100; trimL = 0; trimR = 0; safestop = false;
  private timers: ReturnType<typeof setInterval>[] = [];
  private lb = new LineBuffer();
  private out: (s: string) => void = () => {};
  private t0 = Date.now();
  private lastSim = Date.now();
  private lastTel = 0;
  readonly scale: number;
  readonly log: string[] = [];

  constructor(opts: MockOptions = {}) {
    this.scale = opts.timeScale ?? 1;
    this.hwid = opts.hwid ?? 'A1B2C3D4E5F6';
    this.name = 'M-Bot-' + this.hwid.slice(-4);
    this.wall = opts.wallMm ?? 1000;
  }
  now() { return this.t0 + (Date.now() - this.t0) * this.scale; }
  get distance() {
    const d = this.distOverride ?? this.wall;
    return d > 2000 || d < 20 ? 0 : Math.round(d);
  }
  attach(out: (s: string) => void) {
    this.out = out;
    this.lastSim = this.now();
    this.timers.push(setInterval(() => this.tick(), 20));
  }
  detach() { this.timers.forEach(clearInterval); this.timers = []; this.l = this.r = 0; }
  private send(s: string) { this.out(s + '\n'); }
  private effective(): [number, number] {
    const locked = this.usb || this.lowBatt;
    if (locked) return [0, 0];
    let [l, r] = [this.l, this.r];
    if (this.safestop && this.distance > 0 && this.distance < 80 && l > 0 && r > 0) return [0, 0];
    const k = this.maxspd / 100;
    return [l * k * (1 - this.trimL / 100), r * k * (1 - this.trimR / 100)];
  }
  private tick() {
    const now = this.now(); const dt = now - this.lastSim; this.lastSim = now;
    if (this.goUntil && now >= this.goUntil) { this.goUntil = 0; this.l = this.r = 0; this.send('OK G'); }
    if (!this.goUntil && this.lastM && Date.now() - this.lastM > 600) { this.l = this.r = 0; this.lastM = 0; } // deadman
    const [l, r] = this.effective();
    const fwd = (l + r) / 2, turn = (r - l) / 2;
    if (this.distOverride === null) {
      this.wall = Math.max(0, Math.min(2500, this.wall - fwd * 0.004 * dt)); // 100% ~ 400 mm/s
      if (Math.abs(turn) > 10 && dt > 0) this.wall = 300 + ((this.wall * 7 + dt * 13) % 1200); // new view after turning
    }
    this.battMv = Math.max(3600, this.battMv - (Math.abs(l) + Math.abs(r)) * dt * 1e-5);
    this.lowBatt = this.lowBatt ? this.battMv <= 4400 : this.battMv < 4200; // hysteresis as in firmware
    const step = dt * 0.1; // arm slews 100 %/s
    this.armPos += Math.max(-step, Math.min(step, this.armTarget - this.armPos));
    if (now - this.lastTel >= this.periodMs && this.periodMs > 0) { this.lastTel = now; this.telemetry(); }
  }
  pct() { return Math.max(0, Math.min(100, Math.round((this.battMv - 4200) / 14))); }
  telemetry() {
    let flags = 0;
    if (this.usb) flags |= FLAG.USB;
    if (this.lowBatt) flags |= FLAG.LOW_BATT;
    if (this.usb || this.lowBatt) flags |= FLAG.LOCKED;
    if (this.armOn) flags |= FLAG.ARM;
    if (this.safestop && this.distance > 0 && this.distance < 80) flags |= FLAG.SAFESTOP;
    if (this.button) flags |= FLAG.BUTTON;
    this.send(`T ${this.distance} ${Math.round(this.lineL)} ${Math.round(this.lineR)} ${Math.round(this.battMv)} ${this.pct()} ${flags} ${this.armOn ? Math.round(this.armPos) : -1}`);
  }
  pressButton(down: boolean) { this.button = down; this.send(`K ${down ? 1 : 0}`); }
  /** Handles chunked app->robot text. */
  receive(chunk: string) { for (const line of this.lb.push(chunk)) this.handle(line); }
  private handle(line: string) {
    this.log.push(line);
    const p = line.trim().split(/\s+/); const n = p.slice(1).map(Number);
    const bad = () => this.send(`E 2 ${p[0]}`);
    const locked = () => (this.usb ? (this.send('E 3 usb'), true) : this.lowBatt ? (this.send('E 4 battery'), true) : false);
    switch (p[0]) {
      case 'P': return this.send('OK P');
      case 'I': return this.send(`I ${this.hwid} ${this.fw} 1 ${this.name}`);
      case 'M': if (n.length !== 2 || n.some(isNaN)) return bad(); if (locked()) return;
        this.l = Math.max(-100, Math.min(100, n[0])); this.r = Math.max(-100, Math.min(100, n[1])); this.lastM = Date.now(); this.goUntil = 0; return;
      case 'G': if (n.length !== 3 || n.some(isNaN) || n[2] > 10000 || n[2] < 0) return bad(); if (locked()) return;
        this.l = n[0]; this.r = n[1]; this.goUntil = this.now() + n[2]; return;
      case 'S': this.l = this.r = 0; this.goUntil = 0; this.lastM = 0; return this.send('OK S');
      case 'B': if (n.length !== 2 || n[0] < 100 || n[0] > 5000 || n[1] > 2000) return bad(); return this.send('OK B');
      case 'L': if (n.length !== 3 || n.some((x) => isNaN(x) || x < 0 || x > 255)) return bad(); this.ledCount++; this.ledR = n[0]; this.ledG = n[1]; return this.send('OK L');
      case 'T': if (n.length !== 1 || isNaN(n[0]) || (n[0] !== 0 && (n[0] < 50 || n[0] > 2000))) return bad(); this.periodMs = n[0]; return this.send('OK T');
      case 'C': {
        const v = Number(p[2]);
        if (p[1] === 'trimL') this.trimL = v; else if (p[1] === 'trimR') this.trimR = v; else if (p[1] === 'maxspd') this.maxspd = v;
        else if (p[1] === 'safestop') this.safestop = v === 1; else if (p[1] === 'name') this.name = p[2] ?? this.name;
        else if (p[1] === 'arm' && (p[2] === '0' || p[2] === '1')) { this.armOn = v === 1; if (!this.armOn) this.armTarget = this.armPos; }
        else return bad();
        return this.send('OK C');
      }
      case 'A': if (!this.armOn) return this.send('E 5 arm'); if (n.length !== 1 || !(n[0] >= 0 && n[0] <= 100)) return bad(); this.armTarget = n[0]; return this.send('OK A');
      case 'W': return this.send('OK W');
      default: return this.send(`E 1 ${p[0]}`);
    }
  }
}

export class MockTransport implements Transport {
  readonly kind = 'mock' as const;
  private dataCb: (s: string) => void = () => {};
  private closeCb: () => void = () => {};
  constructor(public robot: MockRobot) { robot.attach((s) => queueMicrotask(() => this.dataCb(s))); }
  async write(text: string) { this.robot.receive(text.endsWith('\n') ? text : text + '\n'); }
  async disconnect() { this.robot.detach(); this.closeCb(); }
  onData(cb: (s: string) => void) { this.dataCb = cb; }
  onClose(cb: () => void) { this.closeCb = cb; }
}

export class MockDriver implements RobotDriver {
  readonly kind = 'mock' as const;
  robot: MockRobot;
  constructor(opts: MockOptions = {}) { this.robot = new MockRobot(opts); }
  async scan(onFound: (d: DeviceInfo) => void) {
    await new Promise((r) => setTimeout(r, 400));
    onFound({ id: 'MOCK', name: this.robot.name, rssi: -48 });
    onFound({ id: 'MOCK2', name: 'M-Bot-0F0F', rssi: -80 });
  }
  async open(id: string): Promise<Transport> {
    if (id !== 'MOCK') throw new Error('Robot out of range (demo)');
    return new MockTransport(this.robot);
  }
}
void encode;
