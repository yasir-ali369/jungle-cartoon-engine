import math
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
import story as St

SR = 44100
DUR = St.DUR
N = int(SR * DUR)
L = np.zeros(N)
R = np.zeros(N)
rng = np.random.default_rng(3)
BEAT = St.BEAT


def add(sig, t0, gain=1.0, pan=0.0):
    i0 = int(t0 * SR)
    if i0 >= N:
        return
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    n = min(len(sig), N - i0)
    gl = gain * math.cos((pan + 1) * math.pi / 4) * 1.414
    gr = gain * math.sin((pan + 1) * math.pi / 4) * 1.414
    L[i0:i0 + n] += sig[:n] * gl
    R[i0:i0 + n] += sig[:n] * gr


def tt(d):
    return np.arange(int(d * SR)) / SR


def bp(x, lo, hi, order=2):
    sos = butter(order, [lo, hi], btype='band', fs=SR, output='sos')
    return sosfilt(sos, x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, btype='low', fs=SR, output='sos'), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, btype='high', fs=SR, output='sos'), x)


def note(f):
    return 440.0 * 2 ** ((f - 69) / 12)

# ------------------------------------------------------------------ instruments
def kick():
    t = tt(0.32)
    f = 48 + 90 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 9) * 0.9


def clap():
    t = tt(0.18)
    n = rng.standard_normal(len(t))
    env = np.exp(-t * 30) + 0.5 * np.exp(-((t - 0.012) * 300) ** 2) + 0.4 * np.exp(-((t - 0.024) * 300) ** 2)
    return bp(n, 900, 3500) * env * 0.5


def shaker(acc=1.0):
    t = tt(0.07)
    n = rng.standard_normal(len(t))
    return hp(n, 5000) * np.exp(-t * 60) * 0.12 * acc


def bongo(f):
    t = tt(0.22)
    ff = f * (1 + 0.25 * np.exp(-t * 40))
    ph = 2 * np.pi * np.cumsum(ff) / SR
    return np.sin(ph) * np.exp(-t * 18) * 0.35


def marimba(f, d=0.5, g=1.0):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 30) \
        + 0.12 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 60)
    a = np.minimum(1, t * 600)
    return s * a * 0.3 * g


def bass(f, d):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.15 * np.sin(6 * np.pi * f * t)
    env = np.minimum(1, t * 300) * np.exp(-t * 3.5)
    return lp(s, 900) * env * 0.42


def flute(f, d, vib=5.5, g=1.0):
    t = tt(d)
    fm = f * (1 + 0.008 * np.sin(2 * np.pi * vib * t) * np.minimum(1, t * 3))
    ph = 2 * np.pi * np.cumsum(fm) / SR
    s = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    s += 0.03 * lp(rng.standard_normal(len(t)), 3000)
    env = np.minimum(1, t * 18) * np.minimum(1, (d - t) * 10)
    return s * env * 0.16 * g


def pizz(f, d=0.22, g=1.0):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) + 0.2 * np.sin(6 * np.pi * f * t)
    return s * np.exp(-t * 16) * np.minimum(1, t * 900) * 0.3 * g


def woodblock(f=1200):
    t = tt(0.08)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 70) * 0.25


def brass(f0, f1, d, g=1.0):
    t = tt(d)
    f = np.linspace(f0, f1, len(t)) * (1 + 0.02 * np.sin(2 * np.pi * 6 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = 2 * ((ph / (2 * np.pi)) % 1) - 1
    s = lp(s, 1400)
    env = np.minimum(1, t * 25) * np.minimum(1, (d - t) * 12)
    return s * env * 0.22 * g

# ------------------------------------------------------------------ music score
CHORDS = [(48, [60, 64, 67]), (45, [57, 60, 64]), (41, [57, 60, 65]), (43, [55, 59, 62])]  # C Am F G
MEL = [  # (beat offset within 8 bars, midi, len beats)
    (0, 72, 0.5), (0.5, 74, 0.5), (1, 76, 1), (2, 79, 0.5), (2.5, 76, 0.5), (3, 74, 1),
    (4, 72, 0.5), (4.5, 69, 0.5), (5, 72, 1), (6, 76, 0.5), (6.5, 74, 1.5),
    (8, 77, 0.5), (8.5, 76, 0.5), (9, 74, 0.5), (9.5, 72, 0.5), (10, 74, 1), (11, 76, 1),
    (12, 79, 0.5), (12.5, 81, 0.5), (13, 79, 0.5), (13.5, 76, 0.5), (14, 74, 2),
    (16, 72, 0.5), (16.5, 74, 0.5), (17, 76, 1), (18, 79, 0.5), (18.5, 81, 0.5), (19, 84, 1),
    (20, 81, 0.5), (20.5, 79, 0.5), (21, 76, 1), (22, 79, 0.5), (22.5, 77, 1.5),
    (24, 76, 0.5), (24.5, 74, 0.5), (25, 72, 0.5), (25.5, 74, 0.5), (26, 76, 1), (27, 74, 0.5), (27.5, 71, 0.5),
    (28, 72, 2), (30, 67, 0.5), (30.5, 69, 0.5), (31, 71, 1),
]

SNEAK0, SNEAK1 = 12.9, 19.9
LANDT = St.LAND


def section_gain(t):
    """melody gain (sneaky section quieter)"""
    if SNEAK0 + 0.3 < t < LANDT:
        return 0.25
    return 1.0


nbeats = int(DUR / BEAT) + 1
for b in range(nbeats):
    t = b * BEAT
    bar, bb = divmod(b, 4)
    sneaky = SNEAK0 < t < LANDT
    drop = 29.0 <= t < 29.55     # comedic stop accent: drums thin out for a moment
    # kick
    if bb in (0, 2) and not drop:
        add(kick(), t, 0.85 if not sneaky else 0.45)
    if bb == 3 and not sneaky and not drop:
        add(kick(), t + BEAT * 0.5, 0.5)
    # clap on 2 & 4
    if bb in (1, 3) and not sneaky and not drop:
        add(clap(), t, 0.7, 0.1)
    # shaker 16ths
    for k in range(4):
        add(shaker(1.4 if k == 2 else 0.8), t + k * BEAT / 4, 1.0 if not sneaky else 0.6, 0.4)
    # bongos
    if not drop:
        patt = [(0.0, 330), (0.75, 440), (1.5, 330), (2.5, 440), (3.0, 392), (3.5, 330)]
        for off, f in patt:
            if int(off) == bb or (off - bb >= 0 and off - bb < 1):
                pass
        for off, f in patt:
            if bb == int(off):
                add(bongo(f), t + (off - int(off)) * BEAT, 0.6 if not sneaky else 0.35, -0.35)
    # bass
    root, ch = CHORDS[bar % 4]
    if bb in (0, 2):
        add(bass(note(root), BEAT * 1.4), t, 1.0 if not sneaky else 0.6)
    if bb == 3:
        add(bass(note(root + 7), BEAT * 0.5), t + BEAT * 0.5, 0.7 if not sneaky else 0.4)
    # chord stabs (marimba off-beats)
    if not sneaky:
        for n_ in ch:
            add(marimba(note(n_), 0.35, 0.45), t + BEAT * 0.5, 0.5, 0.2)

# melody (loops every 8 bars = 32 beats)
loop = 32 * BEAT
k = 0
while k * loop < DUR:
    for off, m, ln in MEL:
        t = k * loop + off * BEAT
        if t >= DUR:
            continue
        g = section_gain(t)
        if 29.0 <= t < 29.5:
            g *= 0.3
        add(marimba(note(m), max(0.4, ln * BEAT * 1.2), 1.0), t, 0.9 * g, -0.15)
        if ln >= 1 and g > 0.5:
            add(flute(note(m + 12), ln * BEAT * 0.95, g=0.6), t, 0.55 * g, 0.25)
    k += 1

# sneaky tip-toe motif + woodblock
sn = [48, 50, 51, 52, 53, 52, 51, 50]
t = SNEAK0
i = 0
while t < LANDT - 0.4:
    add(pizz(note(sn[i % 8] + (0 if (i // 8) % 2 == 0 else 2))), t, 0.9, -0.2)
    if i % 2 == 0:
        add(woodblock(1400 if i % 4 == 0 else 1100), t + BEAT * 0.25, 0.8, 0.3)
    t += BEAT * 0.5
    i += 1
# suspense build during the rope swing
add(flute(note(79), 0.8, g=1.0), St.PUSH - 0.6, 0.6)
for j, m in enumerate([67, 69, 71, 72, 74, 76, 77, 79]):
    add(marimba(note(m), 0.25), St.PUSH + j * 0.075, 0.7)

# ------------------------------------------------------------------ SFX
def rustle(d=0.25, g=1.0):
    t = tt(d)
    n = rng.standard_normal(len(t))
    env = np.abs(np.sin(t * 2 * np.pi * 18)) * np.minimum(1, t * 40) * np.exp(-t * 6)
    return bp(n, 2500, 7000) * env * 0.25 * g


def stamp():
    t = tt(0.25)
    s = np.sin(2 * np.pi * 85 * t) * np.exp(-t * 25) * 0.8
    c = rng.standard_normal(len(t)) * np.exp(-t * 120) * 0.4
    return s + lp(c, 2500)


def step(heavy=False):
    t = tt(0.12 if not heavy else 0.2)
    n = rng.standard_normal(len(t))
    if heavy:
        return lp(n, 300) * np.exp(-t * 30) * 0.9 + np.sin(2 * np.pi * 60 * t) * np.exp(-t * 25) * 0.35
    return bp(n, 300, 2200) * np.exp(-t * 45) * 0.22


def boing():
    t = tt(0.7)
    f = 180 * (1 + 0.45 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4)) * (1 + 0.6 * np.exp(-t * 10))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 4) * 0.5


def whoosh(d, f0, f1, g=1.0):
    t = tt(d)
    n = rng.standard_normal(len(t))
    out = np.zeros(len(t))
    seg = 2048
    for i in range(0, len(t), seg):
        u = i / len(t)
        fc = f0 + (f1 - f0) * u
        out[i:i + seg] = bp(n[i:i + seg], max(80, fc * 0.6), min(15000, fc * 1.5), 1)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5
    return out * env * 0.5 * g


def creak(d=0.4, g=1.0):
    t = tt(d)
    f = 70 + 30 * np.sin(2 * np.pi * 3 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sign(np.sin(ph)) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t))
    return bp(s, 300, 2500) * np.sin(np.pi * t / d) * 0.15 * g


def scratch(d=0.15):
    t = tt(d)
    n = rng.standard_normal(len(t))
    return bp(n, 1500, 5000) * np.exp(-t * 25) * 0.3 * (0.5 + 0.5 * np.sin(2 * np.pi * 60 * t))


def slide_whistle(f0, f1, d):
    t = tt(d)
    f = f0 * (f1 / f0) ** (t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.minimum(1, t * 20) * np.minimum(1, (d - t) * 15) * 0.25


def thump():
    t = tt(0.35)
    return lp(rng.standard_normal(len(t)), 250) * np.exp(-t * 18) * 1.0 + np.sin(2 * np.pi * 55 * t) * np.exp(-t * 14) * 0.5


def crunch():
    t = tt(0.22)
    n = rng.standard_normal(len(t))
    crack = (rng.random(len(t)) < 0.02) * rng.standard_normal(len(t)) * 3
    return bp(n * 0.4 + crack, 800, 6000) * np.exp(-t * 14) * 0.45


def crowd_voice(kind, d=0.9):
    """soft 'ooh' or laugh from a group (formant-ish synth)"""
    out = np.zeros(int(d * SR))
    t = tt(d)
    for v in range(7):
        f0 = rng.uniform(170, 320)
        if kind == 'ooh':
            f = f0 * (1 + 0.25 * np.minimum(1, t * 3)) * (1 + 0.01 * np.sin(2 * np.pi * 5 * t + v))
            env = np.minimum(1, t * 8) * np.minimum(1, (d - t) * 3)
        else:  # laugh: ha-ha pulses
            f = f0 * (1 + 0.04 * np.sin(2 * np.pi * 5 * t))
            env = (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (5.5 + v * 0.3) * t + v))) * np.minimum(1, (d - t) * 3)
        ph = 2 * np.pi * np.cumsum(f) / SR
        s = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)
        out += s * env
    out = bp(out, 250, 1800) * 0.05
    return out


def run_up(t0, notes, dt=0.06, g=0.7):
    for j, m in enumerate(notes):
        add(marimba(note(m), 0.3), t0 + j * dt, g, 0.1)


# card events
for i, ev in enumerate(St.EVENTS):
    if ev.tk1 >= 0:
        add(rustle(0.25), ev.tk1 - 0.15, 0.6, -0.3)
        add(rustle(0.25), ev.tk1 - 0.1, 0.6, 0.3)
    add(stamp(), ev.st, 0.7, 0.3)
    if ev.both:
        add(woodblock(900), ev.st - 0.02, 0.35, -0.3)
    add(rustle(0.2), ev.r1 - 0.15, 0.5, 0.0)

# footsteps from tracks
def steps_from(track, t0, t1, heavy=False, pan=0.0, g=1.0):
    prev = track.phase(t0)
    t = t0
    while t < t1:
        ph = track.phase(t)
        if int(ph / math.pi) != int(prev / math.pi):
            add(step(heavy), t, g, pan)
        prev = ph
        t += 1 / 120


steps_from(St.MK, 6.2, St.CLIMB0, pan=0.0, g=0.8)
steps_from(St.RB, 24.5, 33.0, pan=0.0, g=0.7)
steps_from(St.G1_TRACK, 26.7, 34.3, heavy=True, pan=-0.1, g=0.7)

# monkey entrance cue + pocket search
run_up(6.25, [72, 76, 79, 84], 0.07, 0.8)
for k in range(3):
    add(rustle(0.18, 1.2), 8.95 + k * 0.2, 0.8, 0.0)
# comedic rejection sting (wah-wah)
add(brass(note(55), note(54), 0.35), 10.05, 0.8)
add(brass(note(54), note(52), 0.35), 10.42, 0.8)
add(brass(note(52), note(49), 0.7), 10.8, 0.8)
# sly idea
run_up(13.0, [79, 76, 72], 0.08, 0.5)
# bark climbing scratches
t = St.CLIMB0
while t < St.CLIMB2:
    add(scratch(), t, 0.6, -0.4)
    t += 0.17 + 0.05 * math.sin(t * 7)
# rope creak and tension
add(creak(0.5), St.ROPE_GRAB, 0.9, -0.3)
add(creak(0.7, 1.3), St.STEP_BACK + 0.2, 0.9, -0.3)
add(creak(0.4, 1.5), St.PUSH - 0.1, 1.0, -0.2)
add(whoosh(1.1, 300, 2500, 1.2), St.PUSH - 0.05, 1.0, -0.4)
add(whoosh(0.7, 2500, 700, 0.9), St.RELEASE, 1.0, 0.2)
add(boing(), St.LAND, 1.0)
add(crowd_voice('ooh', 1.0), St.LAND + 0.05, 1.0)
# crowd claps while monkey dances (scene 3 start)
t = St.CLAP[0]
while t < St.CLAP[1]:
    for v in range(4):
        add(clap(), t + rng.uniform(0, 0.03), 0.35, rng.uniform(-0.7, 0.7))
    t += BEAT
# rabbit's suspicious cue
add(flute(note(76), 0.25), 23.25, 0.8, 0.3)
add(flute(note(75), 0.25), 23.5, 0.8, 0.3)
add(flute(note(71), 0.6), 23.75, 0.8, 0.3)
add(pizz(note(47), 0.4), 23.75, 1.0)
# monkey notices the guard: stop accent
add(brass(note(43), note(43), 0.25, 1.6), St.SEE, 0.9)
add(kick(), St.SEE, 1.0)
add(slide_whistle(400, 900, 0.5), St.LIFT0 + 0.05, 0.9)
add(crowd_voice('laugh', 1.6), St.LAUGH[0] + 0.1, 1.2)
add(whoosh(0.5, 600, 1500, 0.8), St.PLACE0, 0.8)
add(thump(), St.PLACE1 - 0.03, 0.9)
# banana
add(rustle(0.2, 1.4), St.PLACE1 + 0.95, 0.8)
run_up(St.PLACE1 + 1.25, [84, 88], 0.08, 0.7)
tt0 = St.PLACE1 + 2.15
for b in range(4):
    tb = tt0 + b * 0.5 + 0.17
    if tb < DUR - 0.2:
        add(crunch(), tb, 0.9)
# final mischievous sting
ts = DUR - 1.35
run_up(ts, [84, 83, 81, 79, 77, 76, 74, 72], 0.045, 0.6)
add(pizz(note(55), 0.3, 1.5), ts + 0.5, 1.0)
add(pizz(note(60), 0.5, 1.5), ts + 0.75, 1.0)
add(marimba(note(72), 0.8, 1.2), ts + 0.75, 0.8)

# ambience: birds
for k in range(26):
    tb = rng.uniform(0, DUR - 1)
    f = rng.uniform(2500, 4200)
    d = 0.18
    t = tt(d)
    ch = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.3 * np.sin(2 * np.pi * 30 * t))) / SR) * np.sin(np.pi * t / d) * 0.04
    add(ch, tb, 1.0, rng.uniform(-0.8, 0.8))

# ------------------------------------------------------------------ master
mix = np.stack([L, R], 1)
mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.9
mix = np.tanh(mix * 1.15) / np.tanh(1.15)
fade = np.ones(N)
fl = int(0.4 * SR)
fade[-fl:] = np.linspace(1, 0, fl)
fade[:int(0.05 * SR)] = np.linspace(0, 1, int(0.05 * SR))
mix *= fade[:, None]
wavfile.write('audio.wav', SR, (mix * 32767).astype(np.int16))
print('audio ok', DUR)
