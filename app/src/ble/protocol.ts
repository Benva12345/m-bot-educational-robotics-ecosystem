// M-Bot BLE protocol (SPEC §4). ASCII lines, '\n' terminated, <= 100 bytes.
export const NUS_SERVICE = '6e400001-b5a3-f393-e0a9-e50e24dcca9e';
export const NUS_RX = '6e400002-b5a3-f393-e0a9-e50e24dcca9e'; // app -> robot (write)
export const NUS_TX = '6e400003-b5a3-f393-e0a9-e50e24dcca9e'; // robot -> app (notify)
export const NAME_PREFIX = 'M-Bot';
export const MAX_LINE = 100;

export const FLAG = { USB: 1, LOW_BATT: 2, LOCKED: 4, SAFESTOP: 8, BUTTON: 16, ARM: 32 } as const;

export interface Telemetry {
  distMm: number; // 0 = no echo / out of range
  lineL: number; lineR: number; // 0..4095
  battMv: number; battPct: number; flags: number; // battMv: 4xAA pack, about 3600..6600
  armPos: number; arm: boolean; // servo arm 0..100 (-1 = disabled / old firmware)
  usb: boolean; lowBatt: boolean; locked: boolean; safestop: boolean; button: boolean;
}
export type RobotMsg =
  | { t: 'telemetry'; v: Telemetry }
  | { t: 'button'; pressed: boolean }
  | { t: 'ok'; cmd: string; args: string[] }
  | { t: 'err'; code: number; info: string }
  | { t: 'info'; hwid: string; fw: string; hwRev: string; name: string }
  | { t: 'unknown'; line: string };

const clamp = (n: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, Math.round(Number.isFinite(n) ? n : 0)));

export const encode = {
  ping: () => 'P',
  info: () => 'I',
  motors: (l: number, r: number) => `M ${clamp(l, -100, 100)} ${clamp(r, -100, 100)}`,
  go: (l: number, r: number, ms: number) => `G ${clamp(l, -100, 100)} ${clamp(r, -100, 100)} ${clamp(ms, 0, 10000)}`,
  stop: () => 'S',
  beep: (hz: number, ms: number) => `B ${clamp(hz, 100, 5000)} ${clamp(ms, 1, 2000)}`,
  led: (r: number, g: number, b: number) => `L ${clamp(r, 0, 255)} ${clamp(g, 0, 255)} ${clamp(b, 0, 255)}`,
  telemetry: (ms: number) => `T ${ms === 0 ? 0 : clamp(ms, 50, 2000)}`,
  config: (key: 'trimL' | 'trimR' | 'maxspd' | 'safestop' | 'name' | 'arm', value: string | number) => `C ${key} ${String(value).replace(/\s+/g, '_')}`,
  identify: () => 'W',
  arm: (pos: number) => `A ${clamp(pos, 0, 100)}`,
};

export function parseLine(raw: string): RobotMsg {
  const line = raw.trim();
  const p = line.split(/\s+/);
  const num = (i: number) => Number(p[i]);
  switch (p[0]) {
    case 'T': {
      if (p.length < 7 || p.slice(1, 8).some((x) => !/^-?\d+$/.test(x))) return { t: 'unknown', line };
      const flags = num(6);
      return { t: 'telemetry', v: {
        distMm: num(1), lineL: num(2), lineR: num(3), battMv: num(4), battPct: num(5), flags,
        usb: !!(flags & FLAG.USB), lowBatt: !!(flags & FLAG.LOW_BATT), locked: !!(flags & FLAG.LOCKED),
        safestop: !!(flags & FLAG.SAFESTOP), button: !!(flags & FLAG.BUTTON),
        arm: !!(flags & FLAG.ARM), armPos: p.length > 7 ? num(7) : -1 } };
    }
    case 'K': return p[1] === '0' || p[1] === '1' ? { t: 'button', pressed: p[1] === '1' } : { t: 'unknown', line };
    case 'OK': return p[1] ? { t: 'ok', cmd: p[1], args: p.slice(2) } : { t: 'unknown', line };
    case 'E': return { t: 'err', code: num(1) || 0, info: p.slice(2).join(' ') };
    case 'I': return p.length >= 4 ? { t: 'info', hwid: p[1].toUpperCase(), fw: p[2], hwRev: p[3], name: p.slice(4).join(' ') } : { t: 'unknown', line };
    default: return { t: 'unknown', line };
  }
}

/** Re-assembles notification chunks (any size) into complete lines. */
export class LineBuffer {
  private buf = '';
  push(chunk: string): string[] {
    this.buf += chunk;
    const out: string[] = [];
    let i: number;
    while ((i = this.buf.indexOf('\n')) >= 0) {
      const l = this.buf.slice(0, i).replace(/\r$/, '');
      this.buf = this.buf.slice(i + 1);
      if (l.length) out.push(l);
    }
    if (this.buf.length > 256) this.buf = ''; // garbage protection
    return out;
  }
}

export const deviceIdFromName = (name: string) => name.replace(/^M-Bot-/, '');
