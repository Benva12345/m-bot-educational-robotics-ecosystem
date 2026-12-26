import { encode, LineBuffer, parseLine, type RobotMsg, type Telemetry } from './protocol';
import { Recorder } from './recorder';
import type { RobotDriver, Transport } from './transport';

export type LinkStatus = 'disconnected' | 'connecting' | 'connected';
export interface RobotInfo { hwid: string; fw: string; hwRev: string; name: string }
type Pending = { cmd: string; resolve: (a: string[]) => void; reject: (e: Error) => void; timer: ReturnType<typeof setTimeout> };

/** One connection to a robot: command helpers, request/ack tracking, telemetry, recorder. UI subscribes via subscribe()/version. */
export class RobotLink {
  status: LinkStatus = 'disconnected';
  info: RobotInfo | null = null;
  telemetry: Telemetry | null = null;
  telemetryAt = 0;
  button = false;
  error: string | null = null;
  version = 0;
  readonly recorder: Recorder;
  private tr: Transport | null = null;
  private lb = new LineBuffer();
  private listeners = new Set<() => void>();
  private msgListeners = new Set<(m: RobotMsg) => void>();
  private pending: Pending[] = [];
  private writing: Promise<void> = Promise.resolve();

  constructor(private clock: () => number = Date.now) { this.recorder = new Recorder(clock); }

  subscribe = (fn: () => void) => { this.listeners.add(fn); return () => { this.listeners.delete(fn); }; };
  getVersion = () => this.version;
  onMessage(fn: (m: RobotMsg) => void) { this.msgListeners.add(fn); return () => { this.msgListeners.delete(fn); }; }
  private emit() { this.version++; this.listeners.forEach((f) => f()); }

  async connect(driver: RobotDriver, deviceId: string) {
    this.status = 'connecting'; this.error = null; this.emit();
    try {
      const tr = await driver.open(deviceId);
      this.tr = tr; this.lb = new LineBuffer();
      tr.onData((c) => this.onChunk(c));
      tr.onClose(() => this.onClosed());
      this.status = 'connected'; this.emit();
      const a = await this.request(encode.info(), 'I', 3000).catch(() => null);
      void a;
      this.send(encode.telemetry(200));
    } catch (e) {
      this.status = 'disconnected'; this.error = (e as Error).message ?? String(e); this.emit();
      throw e;
    }
  }
  async disconnect() {
    try { this.send(encode.stop()); await this.tr?.disconnect(); } catch { /* ignore */ }
    this.onClosed();
  }
  private onClosed() {
    this.tr = null; this.status = 'disconnected'; this.telemetry = null;
    this.pending.splice(0).forEach((p) => { clearTimeout(p.timer); p.reject(new Error('disconnected')); });
    this.emit();
  }
  private onChunk(chunk: string) {
    for (const line of this.lb.push(chunk)) this.onMsg(parseLine(line));
  }
  private onMsg(m: RobotMsg) {
    switch (m.t) {
      case 'telemetry': this.telemetry = m.v; this.telemetryAt = this.clock(); this.recorder.onTelemetry(m.v); this.button = m.v.button; break;
      case 'button': this.button = m.pressed; this.recorder.onButton(m.pressed); break;
      case 'info': this.info = { hwid: m.hwid, fw: m.fw, hwRev: m.hwRev, name: m.name };
        this.settle('I', []); break;
      case 'ok': this.settle(m.cmd, m.args); break;
      case 'err': { const p = this.pending.shift(); if (p) { clearTimeout(p.timer); p.reject(new Error(`E${m.code} ${m.info}`)); } this.error = `E${m.code} ${m.info}`; break; }
    }
    this.msgListeners.forEach((f) => f(m));
    this.emit();
  }
  private settle(cmd: string, args: string[]) {
    const i = this.pending.findIndex((p) => p.cmd === cmd);
    if (i >= 0) { const [p] = this.pending.splice(i, 1); clearTimeout(p.timer); p.resolve(args); }
  }
  /** fire-and-forget send (writes are serialised) */
  send(line: string) {
    if (!this.tr) return;
    this.recorder.onSend(line);
    const tr = this.tr;
    this.writing = this.writing.then(() => tr.write(line)).catch(() => {});
  }
  request(line: string, ackCmd: string, timeoutMs = 2000): Promise<string[]> {
    return new Promise((resolve, reject) => {
      if (!this.tr) return reject(new Error('not connected'));
      const p: Pending = { cmd: ackCmd, resolve, reject, timer: setTimeout(() => {
        this.pending = this.pending.filter((x) => x !== p); reject(new Error(`timeout waiting for OK ${ackCmd}`)); }, timeoutMs) };
      this.pending.push(p);
      this.send(line);
    });
  }
  // typed helpers
  drive(l: number, r: number) { this.send(encode.motors(l, r)); }
  stop() { this.send(encode.stop()); }
  go(l: number, r: number, ms: number) { return this.request(encode.go(l, r, ms), 'G', ms + 2500); }
  led(r: number, g: number, b: number) { this.send(encode.led(r, g, b)); }
  beep(hz: number, ms: number) { this.send(encode.beep(hz, ms)); }
  arm(pos: number) { return this.request(encode.arm(pos), 'A', 2000); }
  identify() { return this.request(encode.identify(), 'W', 3000); }
  config(key: Parameters<typeof encode.config>[0], v: string | number) { return this.request(encode.config(key, v), 'C', 2000); }
  /** abort in-flight requests (used by STOP) */
  abortPending() { this.pending.splice(0).forEach((p) => { clearTimeout(p.timer); p.reject(new Error('aborted')); }); }
}

/** Deadman-safe driver: sends M at 10 Hz only while active; releasing sends S. */
export class DriveLoop {
  private t: ReturnType<typeof setInterval> | null = null;
  private l = 0; private r = 0;
  constructor(private link: RobotLink) {}
  set(l: number, r: number) {
    this.l = l; this.r = r;
    if (l === 0 && r === 0) return this.release();
    if (!this.t) { this.link.drive(l, r); this.t = setInterval(() => this.link.drive(this.l, this.r), 100); }
  }
  release() {
    if (this.t) { clearInterval(this.t); this.t = null; }
    this.l = this.r = 0; this.link.stop();
  }
  get active() { return this.t !== null; }
}
