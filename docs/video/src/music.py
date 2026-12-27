"""Original background track for the CODEBOTS x M-Bot video (synthesised, no samples).
108 BPM, Am-F-C-G. Usage: python3 music.py out.wav"""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt

SR, DUR, BPM = 44100, 132.5, 108
BEAT = 60 / BPM; BAR = 4 * BEAT; G0 = 18.3 - 4 * BAR          # grid zero: bar 4 starts at the M-Bot reveal
N = int(SR * DUR); L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(7)
mtof = lambda m: 440 * 2 ** ((m - 69) / 12)
bar_t = lambda b: G0 + b * BAR
B_BREAK, B_BACK, B_OUT = 20, 24, 49                          # 70.7 s break, 79.6 s back in, 104.0 s outro
CH = [[57, 60, 64], [53, 57, 60], [55, 60, 64], [55, 59, 62]]   # Am F C G
ROOT = [45, 41, 48, 43]
lp = lambda x, f, o=2: sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
hp = lambda x, f, o=2: sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def saw(f, n, ph=0.0): t = np.arange(n) / SR; return 2 * ((f * t + ph) % 1) - 1
def put(buf, t0, x, g=1.0):
    i = int(t0 * SR)
    if i >= N or i + len(x) <= 0: return
    a, b = max(i, 0), min(i + len(x), N); buf[a:b] += g * x[a - i:b - i]
def env(n, a, d_or_none=None, rel=0.0):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    if rel: nr = int(rel * SR); e[-nr:] *= np.linspace(1, 0, nr)
    return e

def section(b):
    if b < 4: return 'intro'
    if b < B_BREAK: return 'full'
    if b < B_BACK: return 'break'
    if b < B_OUT: return 'full'
    return 'outro'

nbars = int((DUR - G0) / BAR) + 2
for b in range(-1, nbars):
    t0 = bar_t(b); c = b % 4; sec = section(b)
    # --- pad: detuned saws, slow attack, wide
    n = int(BAR * SR * 1.15)
    for m in CH[c]:
        for det, side in [(-0.11, 'L'), (0.0, 'C'), (0.12, 'R')]:
            x = saw(mtof(m + det), n, rng.random())
            x = lp(x, 900 if sec in ('intro', 'outro', 'break') else 1300) * env(n, 0.5, rel=0.6) * 0.045
            if side != 'R': put(L, t0, x)
            if side != 'L': put(R, t0, x)
    # --- arpeggio: 16ths, pluck, ping-pong
    if sec != 'intro' or b >= 1:
        notes = CH[c] + [CH[c][0] + 12, CH[c][1] + 12, CH[c][2] + 12, CH[c][1] + 12, CH[c][0] + 12]
        steps = 16 if sec in ('full', 'break') else 8
        for s in range(steps):
            tt = t0 + s * BAR / steps; m = notes[s % len(notes)] + 12
            n = int(0.35 * SR); e = np.exp(-np.arange(n) / SR * 11)
            x = lp(saw(mtof(m), n) * 0.6 + np.sin(2 * np.pi * mtof(m) * np.arange(n) / SR) * 0.5, 3200) * e
            g = 0.05 if sec == 'full' else 0.04
            put(L if s % 2 == 0 else R, tt, x, g); put(R if s % 2 == 0 else L, tt, x, g * 0.45)
    # --- drums + bass
    if sec in ('full', 'break'):
        for q in range(4):
            tb = t0 + q * BEAT
            if sec == 'full':   # kick
                n = int(0.4 * SR); tt = np.arange(n) / SR
                f = 45 + 75 * np.exp(-tt * 28); k = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
                put(L, tb, k, 0.55); put(R, tb, k, 0.55)
            if q in (1, 3) and sec == 'full':  # clap
                n = int(0.2 * SR); x = bp(rng.standard_normal(n), 900, 3200) * np.exp(-np.arange(n) / SR * 22)
                put(L, tb, x, 0.16); put(R, tb + 0.006, x, 0.16)
            for h in (0, 1):     # hats (8ths, offbeat louder)
                n = int(0.06 * SR); x = hp(rng.standard_normal(n), 7500) * np.exp(-np.arange(n) / SR * 70)
                gh = (0.05 if h else 0.025) * (1 if sec == 'full' else 0.8)
                put(R if h else L, tb + h * BEAT / 2, x, gh); put(L if h else R, tb + h * BEAT / 2, x, gh * 0.5)
        for e8 in range(8):      # bass: 8ths, ducked after each kick
            tt0 = t0 + e8 * BEAT / 2; n = int(BEAT / 2 * SR * 0.95); tt = np.arange(n) / SR
            f = mtof(ROOT[c] + (12 if e8 % 2 else 0) * 0)
            x = np.sin(2 * np.pi * f * tt) + 0.35 * np.sign(np.sin(2 * np.pi * f * tt))
            x = lp(x, 420) * env(n, 0.012, rel=0.05) * (0.55 if e8 % 2 else 0.25)
            g = 0.16 if sec == 'full' else 0.09
            put(L, tt0, x, g); put(R, tt0, x, g)
# --- risers into the drops (filtered noise sweep, 1 bar)
for bd in (4, B_BACK):
    n = int(BAR * SR); x = rng.standard_normal(n); out = np.zeros(n)
    for k in range(8):           # stepped band sweep
        a, b = k * n // 8, (k + 1) * n // 8; out[a:b] = bp(x, 400 + k * 500, 900 + k * 900)[a:b]
    out *= np.linspace(0, 1, n) ** 2 * 0.12
    put(L, bar_t(bd) - BAR, out); put(R, bar_t(bd) - BAR, out[::-1] * 0 + out)
# --- simple stereo echo on the whole mix (dotted 8th), master fades + soft clip
d = int(0.75 * BEAT * SR)
for buf, other in ((L, R), (R, L)):
    pass
L2, R2 = L.copy(), R.copy(); L2[d:] += 0.22 * R[:-d]; R2[d:] += 0.22 * L[:-d]
fade = np.ones(N); fi = int(1.5 * SR); fo = int(5.0 * SR)
fade[:fi] = np.linspace(0, 1, fi); fade[-fo:] = np.linspace(1, 0, fo) ** 1.5
mix = np.stack([L2, R2], 1) * fade[:, None]
mix = np.tanh(mix * 1.6) / np.tanh(1.6); mix *= 0.89 / np.abs(mix).max()
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('ok', DUR, 's')
