import { describe, expect, it } from 'vitest';
import { encode, FLAG, LineBuffer, parseLine } from './protocol';

describe('protocol encode', () => {
  it('clamps and formats', () => {
    expect(encode.motors(150, -150)).toBe('M 100 -100');
    expect(encode.motors(10.6, 0)).toBe('M 11 0');
    expect(encode.go(50, 50, 99999)).toBe('G 50 50 10000');
    expect(encode.beep(10, 5000)).toBe('B 100 2000');
    expect(encode.led(300, -1, 5)).toBe('L 255 0 5');
    expect(encode.telemetry(0)).toBe('T 0');
    expect(encode.telemetry(10)).toBe('T 50');
    expect(encode.config('name', 'My bot')).toBe('C name My_bot');
    expect(encode.motors(NaN, 1)).toBe('M 0 1');
  });
  it('lines fit in 100 bytes', () => { expect(encode.go(-100, -100, 10000).length).toBeLessThan(100); });
});
describe('protocol parse', () => {
  it('telemetry + flags', () => {
    const m = parseLine('T 342 1200 3900 3987 78 ' + (FLAG.USB | FLAG.LOCKED | FLAG.BUTTON));
    expect(m.t).toBe('telemetry');
    if (m.t === 'telemetry') {
      expect(m.v).toMatchObject({ distMm: 342, lineL: 1200, lineR: 3900, battMv: 3987, battPct: 78, usb: true, locked: true, button: true, lowBatt: false, safestop: false });
    }
  });
  it('rejects malformed telemetry', () => { expect(parseLine('T 1 2').t).toBe('unknown'); expect(parseLine('T a b c d e f').t).toBe('unknown'); });
  it('ok / err / button / info', () => {
    expect(parseLine('OK G')).toEqual({ t: 'ok', cmd: 'G', args: [] });
    expect(parseLine('E 3 motors locked')).toEqual({ t: 'err', code: 3, info: 'motors locked' });
    expect(parseLine('K 1')).toEqual({ t: 'button', pressed: true });
    expect(parseLine('I a1b2c3d4e5f6 1.0.0 1 M-Bot-E5F6')).toEqual({ t: 'info', hwid: 'A1B2C3D4E5F6', fw: '1.0.0', hwRev: '1', name: 'M-Bot-E5F6' });
    expect(parseLine('zzz').t).toBe('unknown');
  });
});
describe('LineBuffer', () => {
  it('reassembles chunked notifications and CRLF', () => {
    const b = new LineBuffer();
    expect(b.push('T 1 2 3 ')).toEqual([]);
    expect(b.push('4 5 0\nOK')).toEqual(['T 1 2 3 4 5 0']);
    expect(b.push(' P\r\nK 1\n')).toEqual(['OK P', 'K 1']);
  });
});
describe('arm protocol', () => {
  it('parses 6- and 7-field telemetry', () => {
    const old = parseLine('T 100 1 2 5200 70 0');
    expect(old.t === 'telemetry' && [old.v.armPos, old.v.arm]).toEqual([-1, false]);
    const on = parseLine('T 100 1 2 5200 70 32 85');
    expect(on.t === 'telemetry' && [on.v.armPos, on.v.arm, on.v.battMv]).toEqual([85, true, 5200]);
    const off = parseLine('T 100 1 2 5200 70 0 -1');
    expect(off.t === 'telemetry' && off.v.armPos).toBe(-1);
    expect(parseLine('T 100 1 2 5200 70 32 x').t).toBe('unknown');
  });
  it('encodes A and C arm', () => {
    expect(encode.arm(150)).toBe('A 100'); expect(encode.arm(-3)).toBe('A 0'); expect(encode.config('arm', 1)).toBe('C arm 1');
  });
});
