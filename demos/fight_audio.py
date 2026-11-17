"""Synthesized 'realistic' sound design for fight2d (roars, growls, hisses, chirps, swipes, thuds, steps, wind, drums)."""
import math, sys
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import fight2d as F

SR = 44100
DUR = F.DUR
rng = np.random.RandomState(11)
L = np.zeros(int(SR * DUR) + SR)
R = np.zeros_like(L)


def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo / (SR / 2), hi / (SR / 2)], 'band', output='sos'), x)


def lp(x, f, o=2):
    return sosfilt(butter(o, f / (SR / 2), 'low', output='sos'), x)


def hp(x, f, o=2):
    return sosfilt(butter(o, f / (SR / 2), 'high', output='sos'), x)


def add(sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    n = min(len(sig), len(L) - i)
    if n <= 0:
        return
    L[i:i + n] += sig[:n] * g * math.sqrt(0.5 * (1 - pan))
    R[i:i + n] += sig[:n] * g * math.sqrt(0.5 * (1 + pan))


def env(n, a, r, sus=1.0):
    e = np.ones(n) * sus
    na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, sus, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr) ** 1.5
    return e


def pulses(f0, n, jitter=0.03, rough=0.0, rough_f=28):
    """glottal pulse train with jitter (the 'throat' of a big cat)"""
    f = f0 * (1 + jitter * lp(rng.randn(n), 30) * 8)
    ph = np.cumsum(f / SR)
    x = (ph % 1.0)
    src = np.exp(-x * 9) - 0.12                      # sharp pulse, rich in harmonics
    if rough:
        src *= 1 + rough * np.sin(2 * np.pi * rough_f * np.arange(n) / SR + 2 * rng.randn(n) * 0.2)
    return src


def formant(src, fs, bws, gains):
    return sum(g * bp(src, f - b / 2, f + b / 2) for f, b, g in zip(fs, bws, gains))


def roar(d=1.8, f_hi=150, f_lo=85, big=1.0):
    n = int(d * SR)
    u = np.linspace(0, 1, n)
    f0 = f_lo + (f_hi - f_lo) * np.sin(np.pi * np.minimum(1, u * 1.3)) ** 0.7
    src = pulses(f0, n, 0.05, rough=0.55, rough_f=31)
    voc = formant(src, [320, 680, 1150, 2300], [180, 260, 380, 700], [1.0, 1.2, 0.7, 0.25])
    br = bp(rng.randn(n), 250, 2500) * 0.35 * (0.4 + u)
    sub = lp(src, 140) * 0.9 * big
    x = (voc + br + sub) * env(n, 0.12, d * 0.45)
    return np.tanh(x * 2.2) * 0.8


def growl(d=1.2, f0=62, g=1.0):
    n = int(d * SR)
    u = np.linspace(0, 1, n)
    src = pulses(f0 * (1 + 0.15 * np.sin(np.pi * u)), n, 0.08, rough=0.9, rough_f=24)
    x = formant(src, [260, 560, 950], [160, 220, 300], [1.0, 0.9, 0.4]) + lp(src, 120) * 0.7
    x += bp(rng.randn(n), 200, 1200) * 0.15
    return np.tanh(x * env(n, 0.08, d * 0.4) * 2.5) * 0.7 * g


def hiss(d=1.0, g=1.0):
    n = int(d * SR)
    x = bp(rng.randn(n), 2200, 8000, 3) + 0.5 * bp(rng.randn(n), 900, 2200)
    e = env(n, 0.03, d * 0.5) * (1 + 0.3 * np.sin(np.linspace(0, 25, n)))
    return x * e * 0.5 * g


def snarl(d=0.6, f0=170, g=1.0):
    n = int(d * SR)
    src = pulses(f0 * np.linspace(1.1, 0.85, n), n, 0.1, rough=0.8, rough_f=40)
    x = formant(src, [600, 1400, 2600], [300, 500, 900], [1.0, 0.7, 0.3]) + bp(rng.randn(n), 1500, 6000) * 0.5
    return np.tanh(x * env(n, 0.02, d * 0.5) * 3) * 0.6 * g


def chirp(g=1.0):
    """the cheetah's bird-like chirp (they really do this)"""
    out = []
    for k in range(3):
        n = int(0.11 * SR)
        u = np.linspace(0, 1, n)
        f = 1700 + 900 * np.sin(np.pi * u) - 300 * u
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
        out.append(x * np.sin(np.pi * u) ** 1.5)
        out.append(np.zeros(int(0.07 * SR)))
    return np.concatenate(out) * 0.35 * g


def swipe(d=0.28, g=1.0):
    n = int(d * SR)
    u = np.linspace(0, 1, n)
    x = rng.randn(n)
    out = np.zeros(n)
    for i in range(0, n, 512):            # sweeping band = air cut by a paw
        c = 600 + 3500 * u[i]
        out[i:i + 512] = bp(x[max(0, i - 2048):i + 512], c * 0.7, min(c * 1.4, 20000))[-len(out[i:i + 512]):]
    return out * np.sin(np.pi * u) ** 2 * 0.6 * g


def thud(g=1.0, f=55, d=0.5):
    n = int(d * SR)
    tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * (f * tt + 20 * (1 - np.exp(-tt * 30)) / 30)) * np.exp(-tt * 9)
    x += lp(rng.randn(n), 900) * np.exp(-tt * 35) * 0.8
    x += bp(rng.randn(n), 300, 2000) * np.exp(-tt * 12) * 0.25        # fur/dirt
    return np.tanh(x * 1.6) * 0.8 * g


def step(g=1.0):
    n = int(0.12 * SR)
    tt = np.arange(n) / SR
    return (lp(rng.randn(n), 500) * np.exp(-tt * 40) * 1.2 + bp(rng.randn(n), 800, 3000) * np.exp(-tt * 60) * 0.2) * g


def dustpuff(g=1.0):
    n = int(0.8 * SR)
    return bp(rng.randn(n), 400, 3000) * env(n, 0.02, 0.7) * 0.25 * g


def whoosh(d=0.45, g=1.0):
    n = int(d * SR)
    u = np.linspace(0, 1, n)
    return lp(rng.randn(n), 900) * np.sin(np.pi * u) ** 1.5 * 0.7 * g


def taiko(g=1.0, f=70):
    n = int(1.0 * SR)
    tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * tt * (1 + 0.3 * np.exp(-tt * 20))) * np.exp(-tt * 4) + lp(rng.randn(n), 400) * np.exp(-tt * 25) * 0.5
    return np.tanh(x * 1.5) * g


# ------------------------------------------------------------------ ambience: savanna wind + insects + far birds
n = len(L)
wind = lp(rng.randn(n), 400) * (0.6 + 0.4 * np.sin(np.arange(n) / SR * 0.4)) * 0.08
ins = bp(rng.randn(n), 4500, 6500) * (0.5 + 0.5 * np.sin(np.arange(n) / SR * 2 * np.pi * 7) ** 8) * 0.015
L += wind + ins
R += wind * 0.9 + np.roll(ins, 3000)
for tb in np.arange(3.0, DUR, 7.3):
    add(chirp(0.25) * 0.5, tb, 0.25, 0.8 if int(tb) % 2 else -0.8)

# ------------------------------------------------------------------ voices
LION_ROARS = [(0.3, 1.7, 1.0), (12.5, 1.3, 0.9), (24.5, 1.0, 1.0), (38.6, 1.3, 0.9), (46.6, 2.9, 1.25), (56.3, 2.4, 1.1)]
for t, d, g in LION_ROARS:
    add(roar(d, 160 if g > 1 else 145, 80), t, g)
for t, d in [(4.8, 0.9), (9.4, 0.7), (15.0, 0.5), (28.0, 1.5), (31.2, 1.0), (32.6, 1.3)]:
    add(growl(d, 60), t, 0.9, 0.2)
for t in (22.05, 43.7):          # the lion gets hit -> short pained grunt
    add(growl(0.35, 95, 1.1), t, 0.9)
for t, d in [(2.4, 1.4), (8.8, 0.6), (27.2, 1.3), (47.2, 1.8)]:
    add(hiss(d), t, 0.75, -0.2)
for t in (6.2, 11.1, 21.9, 30.6, 31.8, 33.0, 43.3):
    add(snarl(0.5), t, 0.85, -0.2)
for t in (17.0, 18.0, 52.5, 58.0):     # the sly cheetah chirps
    add(chirp(), t, 0.9, -0.3)
for t in (15.25, 15.45):              # cheetah yelps when hit
    add(snarl(0.25, 320), t, 0.8)

# ------------------------------------------------------------------ actions
for t in (11.0, 30.6, 31.8, 33.0, 43.35):
    add(swipe(), t - 0.05, 0.9, -0.3)
for t in (15.0, 31.2, 32.4, 36.0):
    add(swipe(0.35), t - 0.05, 1.0, 0.3)
for t in (20.0, 36.1, 40.0, 40.6, 41.2, 41.8, 42.4, 52.4):
    add(whoosh(), t, 0.8)
for t in F.FLASH:                       # every hit that lands = body thud
    add(thud(1.0), t, 0.9)
for t, g in ((16.4, 0.8), (21.2, 0.7), (25.6, 1.4), (36.9, 0.7), (37.2, 0.5), (19.6, 0.5)):
    add(thud(g, 45 if g > 1 else 60, 0.8 if g > 1 else 0.5), t, g)
for t0, x, big in F.DUST:
    add(dustpuff(big), t0, 0.8)
# contact bumps (bodies collide - never pass through)
prev = False
for i in range(int(DUR * 30)):
    tt = i / 30
    ch, li = F.both(tt)
    tc = ch.get('touch', False)
    if tc and not prev:
        add(thud(0.6, 80, 0.3), tt, 0.6)
    prev = tc
# footsteps from the gait
for tr, sp, g in ((F.CH, F.CHEE, 0.4), (F.LI, F.LION, 0.6)):
    last = -1
    for i in range(int(DUR * 120)):
        tt = i / 120
        P = F.pose(tr, tt, sp)
        if P['gamp'] > 0.2 and P['lift'] < 0.2:
            c = int(P['gait'] / math.pi)
            if c != last:
                add(step(g * min(1.3, P['gamp'])), tt, 1.0, -0.2 if sp is F.CHEE else 0.2)
                last = c

# ------------------------------------------------------------------ music: cinematic drums + low drone, no melody vocals
drone_t = np.arange(len(L)) / SR
drone = (np.sin(2 * np.pi * 55 * drone_t) + 0.5 * np.sin(2 * np.pi * 82.4 * drone_t) + 0.3 * np.sin(2 * np.pi * 110 * drone_t * 1.003))
drone = lp(drone * (1 + 0.2 * np.sin(drone_t * 0.7)), 300) * 0.05
fade = np.clip(np.minimum(drone_t / 3, (DUR - drone_t) / 2), 0, 1)
L += drone * fade
R += drone * fade
beats = []
for sec0, sec1, bpm, pat in ((4.0, 10.0, 90, 'x..x..x.'), (10.0, 30.0, 110, 'x.x.x..x'), (30.0, 46.4, 120, 'xx.x.xx.'), (49.6, 57.0, 132, 'x.xxx.x.')):
    stp = 60 / bpm / 2
    k = 0
    t = sec0
    while t < sec1:
        if pat[k % 8] == 'x':
            beats.append((t, 0.35 if k % 4 == 0 else 0.22))
        t += stp
        k += 1
for t, g in beats:
    add(taiko(g, 65 if g > 0.3 else 95), t, 1.0)
for t in (46.55, 57.0):
    add(taiko(0.8, 50), t, 1.0)

mix = np.stack([L, R], 1)[:int(DUR * SR)]
mix = np.tanh(mix / max(1e-6, np.percentile(np.abs(mix), 99.95)) * 0.9) * 0.89
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
print('ok', mix.shape)
