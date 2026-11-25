"""Procedural kids music (seeded, so every episode gets its own tunes) + sound effects."""
import math, random
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 44100


class Mix:
    def __init__(self, dur, seed=1):
        self.N = int(SR * dur)
        self.L = np.zeros(self.N)
        self.R = np.zeros(self.N)
        self.rng = np.random.default_rng(seed)

    def add(self, sig, t0, gain=1.0, pan=0.0):
        i0 = int(t0 * SR)
        if i0 >= self.N or len(sig) == 0:
            return
        if i0 < 0:
            sig = sig[-i0:]
            i0 = 0
        n = min(len(sig), self.N - i0)
        gl = gain * math.cos((pan + 1) * math.pi / 4) * 1.414
        gr = gain * math.sin((pan + 1) * math.pi / 4) * 1.414
        self.L[i0:i0 + n] += sig[:n] * gl
        self.R[i0:i0 + n] += sig[:n] * gr


def tt(d):
    return np.arange(max(1, int(d * SR))) / SR


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype='band', fs=SR, output='sos'), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, btype='low', fs=SR, output='sos'), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, btype='high', fs=SR, output='sos'), x)


def note(m):
    return 440.0 * 2 ** ((m - 69) / 12)


_rng = np.random.default_rng(7)


def noise(n):
    return _rng.standard_normal(n)

# ======================================================================= instruments
def kick(g=1.0):
    t = tt(0.32)
    f = 48 + 90 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * 0.9 * g


def clap():
    t = tt(0.18)
    env = np.exp(-t * 30) + 0.5 * np.exp(-((t - 0.012) * 300) ** 2) + 0.4 * np.exp(-((t - 0.024) * 300) ** 2)
    return bp(noise(len(t)), 900, 3500) * env * 0.5


def snare():
    t = tt(0.2)
    return bp(noise(len(t)), 1200, 6000) * np.exp(-t * 22) * 0.45 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * 0.3


def shaker(acc=1.0):
    t = tt(0.07)
    return hp(noise(len(t)), 5000) * np.exp(-t * 60) * 0.12 * acc


def hat():
    t = tt(0.05)
    return hp(noise(len(t)), 7000) * np.exp(-t * 80) * 0.1


def bongo(f):
    t = tt(0.22)
    ff = f * (1 + 0.25 * np.exp(-t * 40))
    return np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t * 18) * 0.35


def tom(f):
    t = tt(0.4)
    ff = f * (1 + 0.4 * np.exp(-t * 20))
    return np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t * 8) * 0.5


def marimba(f, d=0.5, g=1.0):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 30) \
        + 0.12 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 60)
    return s * np.minimum(1, t * 600) * 0.3 * g


def musicbox(f, d=0.8, g=1.0):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 12)
    return s * np.exp(-t * 4) * np.minimum(1, t * 900) * 0.2 * g


def pluck(f, d=0.4, g=1.0):
    t = tt(d)
    s = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.3 for k in range(1, 6))
    return lp(s, 3500) * np.exp(-t * 9) * np.minimum(1, t * 900) * 0.22 * g


def bass(f, d, g=1.0):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.15 * np.sin(6 * np.pi * f * t)
    return lp(s, 900) * np.minimum(1, t * 300) * np.exp(-t * 3.5) * 0.42 * g


def tuba(f, d, g=1.0):
    t = tt(d)
    ph = 2 * np.pi * f * t
    s = np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)
    env = np.minimum(1, t * 30) * np.exp(-t * 5)
    return lp(s, 700) * env * 0.4 * g


def flute(f, d, vib=5.5, g=1.0):
    t = tt(d)
    fm = f * (1 + 0.008 * np.sin(2 * np.pi * vib * t) * np.minimum(1, t * 3))
    ph = 2 * np.pi * np.cumsum(fm) / SR
    s = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph) + 0.03 * lp(noise(len(t)), 3000)
    env = np.minimum(1, t * 18) * np.minimum(1, np.maximum(0, d - t) * 10)
    return s * env * 0.16 * g


def ney(f, d, g=1.0):
    """Blender EP1: breathy desert reed flute - pitch scoop into the note, slow wide vibrato, lots of breath"""
    t = tt(d)
    scoop = 1 - 0.03 * np.exp(-t * 14)
    fm = f * scoop * (1 + 0.012 * np.sin(2 * np.pi * 4.6 * t) * np.minimum(1, t * 2.5))
    ph = 2 * np.pi * np.cumsum(fm) / SR
    s = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.05 * np.sin(3 * ph)
    br = bp(noise(len(t)), f * 0.8, min(12000, f * 4.0), 1) * 0.45
    env = np.minimum(1, t * 9) * np.minimum(1, np.maximum(0, d - t) * 7)
    return (s + br) * env * 0.15 * g


def pad(f, d, g=1.0):
    t = tt(d)
    s = sum(np.sin(2 * np.pi * f * (1 + det) * t) for det in (-0.004, 0, 0.005))
    env = np.minimum(1, t * 2) * np.minimum(1, np.maximum(0, d - t) * 2)
    return lp(s, 1500) * env * 0.06 * g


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
    s = lp(2 * ((ph / (2 * np.pi)) % 1) - 1, 1400)
    env = np.minimum(1, t * 25) * np.minimum(1, np.maximum(0, d - t) * 12)
    return s * env * 0.22 * g

def bell(f, d=0.9, g=1.0):
    """glockenspiel / celesta-like bell"""
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6) \
        + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 14)
    return s * np.exp(-t * 3.2) * np.minimum(1, t * 1200) * 0.2 * g


def sleighbells(acc=1.0):
    t = tt(0.16)
    s = sum(np.sin(2 * np.pi * f * t + f) for f in (5200, 6300, 7400, 8100))
    return hp(s + noise(len(t)) * 0.6, 4000) * np.exp(-t * 26) * 0.05 * acc

def organ(f, d, g=1.0):
    """fairground calliope / organ"""
    t = tt(d)
    ph = 2 * np.pi * f * t * (1 + 0.004 * np.sin(2 * np.pi * 6.5 * t))
    s = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.33 * np.sin(3 * ph) + 0.2 * np.sin(4 * ph)
    env = np.minimum(1, t * 60) * np.minimum(1, np.maximum(0, d - t) * 20)
    return s * env * 0.12 * g


def accordion(f, d, g=1.0):
    """squeezebox / accordion: two slightly detuned reeds (musette) with bellows swell (EP018 sea shanty)"""
    t = tt(d)
    out = np.zeros(len(t))
    for det in (1.0, 1.006):
        ph = 2 * np.pi * f * det * t
        out += np.sign(np.sin(ph)) * 0.35 + np.sin(2 * ph) * 0.3 + np.sin(3 * ph) * 0.2
    out = lp(out, 3200)
    env = np.minimum(1, t * 25) * np.minimum(1, np.maximum(0, d - t) * 14) * (0.85 + 0.15 * np.sin(2 * np.pi * 3 * t))
    return out * env * 0.07 * g


def banjo(f, d=0.35, g=1.0):
    """bright twangy pluck"""
    t = tt(max(d, 0.3))
    s = np.sin(2 * np.pi * f * t) + 0.6 * np.sin(4 * np.pi * f * t) + 0.35 * np.sin(6 * np.pi * f * t) + 0.2 * np.sin(10 * np.pi * f * t)
    return s * np.exp(-t * 9) * 0.22 * g


def tambourine():
    t = tt(0.25)
    return hp(noise(len(t)), 5000) * np.exp(-t * 18) * 0.3


def steel(f, d=0.6, g=1.0):
    """steel drum (beach)"""
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 5) \
        + 0.3 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 9) + 0.15 * np.sin(2 * np.pi * f * 4.2 * t) * np.exp(-t * 14)
    return s * np.exp(-t * 4.5) * np.minimum(1, t * 800) * 0.2 * g


def vibes(f, d=0.9, g=1.0):
    t = tt(d)
    trem = 1 + 0.25 * np.sin(2 * np.pi * 5 * t)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 10)
    return s * trem * np.exp(-t * 2.8) * np.minimum(1, t * 900) * 0.2 * g


def slap(f, d, g=1.0):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + 0.7 * np.sin(4 * np.pi * f * t) * np.exp(-t * 20) + 0.3 * np.sin(6 * np.pi * f * t) * np.exp(-t * 30)
    return lp(s, 1600) * np.minimum(1, t * 900) * np.exp(-t * 7) * 0.5 * g


def rim():
    t = tt(0.05)
    return (bp(noise(len(t)), 1800, 5000) * 0.6 + np.sin(2 * np.pi * 1700 * t)) * np.exp(-t * 90) * 0.18


# ---- EP022 reef jazz instruments
def mutetpt(f, d, g=1.0):
    """muted 'wah' trumpet: bright saw through a moving band-pass (wah-wah), soft attack"""
    t = tt(d)
    fr = f * (1 + 0.008 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t * 3))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    saw = 2 * ((ph / (2 * np.pi)) % 1) - 1
    wah = bp(saw, 600, 2400, 2) * (0.6 + 0.4 * np.sin(2 * np.pi * min(6.0, 1.5 / max(d, 0.2)) * t - 1.5))
    env = np.minimum(1, t * 30) * np.minimum(1, np.maximum(0, d - t) * 14)
    return wah * env * 0.42 * g


def ride():
    t = tt(0.4)
    return (hp(noise(len(t)), 6000) * 0.5 + np.sin(2 * np.pi * 5200 * t) * 0.1) * np.exp(-t * 7) * 0.16


def upright(f, d, g=1.0):
    """plucked upright (double) bass for the walking bass line"""
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.08 * np.sin(6 * np.pi * f * t)
    return lp(s, 700) * np.minimum(1, t * 400) * np.exp(-t * 4.5) * 0.5 * g


# ---- EP021 sea + mountain instruments
def pennywhistle(f, d, g=1.0):
    """bright tin whistle (mountain feel): sine + 2nd harmonic, quick vibrato, breathy attack"""
    t = tt(d)
    fm = f * (1 + 0.01 * np.sin(2 * np.pi * 6.5 * t) * np.minimum(1, t * 4))
    ph = 2 * np.pi * np.cumsum(fm) / SR
    s = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.06 * bp(noise(len(t)), 2000, 6000, 1) * np.exp(-t * 20)
    env = np.minimum(1, t * 40) * np.minimum(1, np.maximum(0, d - t) * 12)
    return s * env * 0.15 * g


def glass(f, d=0.8, g=1.0):
    """glassy underwater bell (detuned sines, soft long decay, slow wobble)"""
    t = tt(max(d, 0.6))
    s = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.003 * t) + 0.25 * np.sin(2 * np.pi * f * 3.01 * t))
    s *= 1 + 0.15 * np.sin(2 * np.pi * 3.5 * t)
    return s * np.minimum(1, t * 120) * np.exp(-t * 3.2) * 0.16 * g


def conga(f):
    t = tt(0.25)
    ff = f * (1 + 0.15 * np.exp(-t * 30))
    return (np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t * 14) + bp(noise(len(t)), 300, 1200, 1) * np.exp(-t * 60) * 0.3) * 0.45


def clave():
    t = tt(0.07)
    return np.sin(2 * np.pi * 2500 * t) * np.exp(-t * 80) * 0.3


def swell(d):
    t = tt(d)
    return lp(noise(len(t)), 500) * np.sin(np.pi * t / d) ** 2 * 0.25


# ---- EP020 hide & seek instruments
def uke(f, d=0.45, g=1.0):
    """bright nylon ukulele strum (two quick strings)"""
    t = tt(max(d, 0.35))
    s = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (6 + 3 * k)) / k ** 1.1 for k in range(1, 7))
    return lp(s, 4200) * np.minimum(1, t * 1200) * 0.2 * g


def ocarina(f, d, g=1.0):
    """round breathy ocarina (almost pure tone + breath + slow vibrato)"""
    t = tt(d)
    fm = f * (1 + 0.006 * np.sin(2 * np.pi * 4.8 * t) * np.minimum(1, t * 2))
    ph = 2 * np.pi * np.cumsum(fm) / SR
    s = np.sin(ph) + 0.06 * np.sin(2 * ph) + 0.05 * bp(noise(len(t)), 800, 2500, 1)
    env = np.minimum(1, t * 14) * np.minimum(1, np.maximum(0, d - t) * 9)
    return s * env * 0.2 * g


def clarinet(f, d, g=1.0):
    """EP023: woody cartoon clarinet (odd harmonics, soft vibrato, gentle attack)"""
    t = tt(d)
    fm = f * (1 + 0.005 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t * 3))
    ph = 2 * np.pi * np.cumsum(fm) / SR
    s = np.sin(ph) + 0.42 * np.sin(3 * ph) + 0.2 * np.sin(5 * ph) + 0.08 * np.sin(7 * ph)
    env = np.minimum(1, t * 22) * np.minimum(1, np.maximum(0, d - t) * 10)
    return lp(s, 3600) * env * 0.12 * g


def toypiano(f, d=0.5, g=1.0):
    """EP023: plinky toy piano (metal tine: inharmonic partials, quick decay)"""
    t = tt(max(d, 0.5))
    s = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9) + 0.25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 16)
    return s * np.exp(-t * 4.2) * np.minimum(1, t * 900) * 0.2 * g


def harmonica(f, d, g=1.0):
    """EP024: friendly harmonica (reedy saw-ish tone, soft vibrato, breathy start)"""
    t = tt(d)
    fm = f * (1 + 0.008 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t * 2.5))
    ph = 2 * np.pi * np.cumsum(fm) / SR
    s = sum(np.sin(k * ph) / k ** 1.3 for k in range(1, 7)) + 0.08 * bp(noise(len(t)), 1200, 4000, 1)
    env = np.minimum(1, t * 18) * np.minimum(1, np.maximum(0, d - t) * 10)
    return lp(s, 3200) * env * 0.11 * g


def celesta(f, d=0.8, g=1.0):
    """EP025: soft sparkly celesta (warm sine + octave shimmer, gentle hammer, long soft tail) - snowy night sound"""
    t = tt(max(d, 0.6))
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 4) + 0.12 * np.sin(2 * np.pi * f * 4.02 * t) * np.exp(-t * 10)
    s *= 1 + 0.03 * np.sin(2 * np.pi * 5.5 * t)
    return s * np.exp(-t * 2.6) * np.minimum(1, t * 700) * 0.16 * g


def triangle(g=1.0):
    """EP025: orchestra triangle ting"""
    t = tt(0.6)
    s = np.sin(2 * np.pi * 4200 * t) + 0.5 * np.sin(2 * np.pi * 6650 * t) + 0.3 * np.sin(2 * np.pi * 9100 * t)
    return s * np.exp(-t * 6) * np.minimum(1, t * 2000) * 0.05 * g


def clavi(f, d=0.3, g=1.0):
    """EP026: funky clavinet - bright plucked pulse wave with a quick filter snap (party / disco lead)"""
    t = tt(max(d, 0.18))
    ph = (f * t) % 1.0
    s = np.where(ph < 0.3, 1.0, -0.45) + 0.4 * np.sin(2 * np.pi * f * 2 * t)
    s = lp(s, 2600) * np.exp(-t * 7.5) * np.minimum(1, t * 900)
    return s * 0.11 * g


def sitar(f, d=0.6, g=1.0):
    """EP027: bright plucked 'sitar-like' string - sharp twang with a buzzy bridge + shimmering sympathetic overtone"""
    t = tt(max(d, 0.5))
    bend = 1 + 0.015 * np.exp(-t * 12)
    ph = 2 * np.pi * f * np.cumsum(bend) / SR
    s = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph + 0.4) + 0.15 * np.sign(np.sin(ph)) * np.exp(-t * 6)
    s += 0.12 * np.sin(2 * np.pi * f * 4.01 * t) * np.exp(-t * 2)
    return lp(s, 3800) * np.exp(-t * 3.2) * np.minimum(1, t * 1500) * 0.08 * g


def kalimba(f, d=0.6, g=1.0):
    """3D pilot: thumb piano - bright metallic pluck with a soft woody knock"""
    t = tt(max(d, 0.5))
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + 0.35 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 14) + \
        0.2 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 8)
    return s * np.minimum(1, t * 300) * 0.16 * g


def balafon(f, d=0.4, g=1.0):
    """3D-002: West-African balafon - hollow wooden bar knock with a buzzing gourd resonator"""
    t = tt(max(d, 0.4))
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + 0.45 * np.sin(2 * np.pi * f * 3.9 * t) * np.exp(-t * 26)
    s += 0.18 * np.sign(np.sin(2 * np.pi * f * t)) * np.exp(-t * 14) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * t))
    return lp(s, 3400) * np.minimum(1, t * 900) * 0.15 * g


def djembe(kind='bass', g=1.0):
    """3D-002: djembe hand drum: 'bass' = deep palm boom, 'tone' = round open tone, 'slap' = sharp crack"""
    if kind == 'bass':
        t = tt(0.4)
        f = 75 + 45 * np.exp(-t * 16)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8) * 0.42 * g
    if kind == 'tone':
        t = tt(0.25)
        f = 260 + 30 * np.exp(-t * 30)
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.2 * bp(noise(len(t)), 300, 1500)) * np.exp(-t * 16) * 0.22 * g
    t = tt(0.1)
    return (bp(noise(len(t)), 1200, 5000) + 0.4 * np.sin(2 * np.pi * 420 * t)) * np.exp(-t * 50) * 0.3 * g


def panpipe(f, d=0.5, g=1.0):
    """EP028: breathy pan pipe - soft hollow tone with a chiff of breath at the start and a gentle vibrato"""
    t = tt(max(d, 0.25))
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t * 3)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    s = np.sin(ph) + 0.18 * np.sin(3 * ph) + 0.25 * bp(noise(len(t)), max(60.0, min(f * 0.8, 15000.0)), max(120.0, min(f * 2.5, 20000.0))) * (0.3 + np.exp(-t * 18))
    env = np.minimum(1, t * 25) * np.minimum(1, (len(t) / SR - t) * 8 + 0.02)
    return lp(s, 3000) * env * 0.09 * g


def framedrum(kind='low', g=1.0):
    """EP028: soft frame drum ('low' = round boom, 'rim' = papery rim tap) + 'flutter' = feathery shaker swish"""
    if kind == 'low':
        t = tt(0.4)
        f = 110 + 40 * np.exp(-t * 14)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * 0.4 * g
    if kind == 'rim':
        t = tt(0.1)
        return bp(noise(len(t)), 1500, 5000) * np.exp(-t * 45) * 0.22 * g
    t = tt(0.22)
    return bp(noise(len(t)), 3000, 9000) * np.sin(np.pi * t / 0.22) * (0.6 + 0.4 * np.sin(2 * np.pi * 40 * t)) * 0.12 * g


def tabla(kind='tin', g=1.0):
    """EP027: tabla-like hand drum: 'dha' = deep bending bass stroke, 'tin' = ringing high stroke, 'ka' = dry slap"""
    if kind == 'dha':
        t = tt(0.45)
        f = 90 + 60 * np.exp(-t * 9)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) * 0.45 * g
    if kind == 'ka':
        t = tt(0.08)
        return bp(noise(len(t)), 600, 2500) * np.exp(-t * 60) * 0.3 * g
    t = tt(0.3)
    return (np.sin(2 * np.pi * 720 * t) + 0.4 * np.sin(2 * np.pi * 1450 * t)) * np.exp(-t * 14) * 0.16 * g


def tock(f=1500.0, g=1.0):
    """EP024: clock tick / tock (short wooden click)"""
    t = tt(0.05)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 160) + 0.3 * bp(noise(len(t)), 2500, 7000) * np.exp(-t * 200)) * 0.3 * g


def chuff(acc=1.0):
    """EP023: little steam-train 'chuff' (soft filtered noise burst)"""
    t = tt(0.16)
    return bp(noise(len(t)), 900, 4200) * np.exp(-t * 26) * 0.32 * acc


def snap():
    t = tt(0.06)
    return (bp(noise(len(t)), 2000, 7000) * 0.7 + np.sin(2 * np.pi * 2400 * t) * 0.3) * np.exp(-t * 110) * 0.3


def brush():
    t = tt(0.16)
    return bp(noise(len(t)), 2500, 8000) * np.minimum(1, t * 80) * np.exp(-t * 18) * 0.18


# ---- EP019 tiny garden instruments
def kazoo(f, d, g=1.0):
    """buzzy comic kazoo (nasal sawtooth through a narrow band + wobble)"""
    t = tt(d)
    fr = f * (1 + 0.012 * np.sin(2 * np.pi * 6 * t))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    s = 2 * ((ph / (2 * np.pi)) % 1) - 1
    s = bp(s, 500, 3500, 2) + 0.15 * bp(noise(len(t)), 1000, 3000, 1)
    env = np.minimum(1, t * 30) * np.minimum(1, np.maximum(0, d - t) * 15)
    return s * env * 0.3 * g


def xylo(f, d=0.35, g=1.0):
    """bright wooden xylophone (harder and shorter than the marimba)"""
    t = tt(max(d, 0.25))
    s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 30) + 0.25 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 60)
    return s * np.exp(-t * 11) * np.minimum(1, t * 2000) * 0.3 * g


def harp(f, d=0.9, g=1.0):
    t = tt(max(d, 0.6))
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 4) + 0.12 * np.sin(6 * np.pi * f * t) * np.exp(-t * 7)
    return s * np.exp(-t * 2.6) * np.minimum(1, t * 600) * 0.22 * g


def bassoon(f, d, g=1.0):
    """woody, comic low reed (big & clumsy moments)"""
    t = tt(d)
    ph = 2 * np.pi * f * t * (1 + 0.006 * np.sin(2 * np.pi * 5 * t))
    s = np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.45 * np.sin(3 * ph) + 0.3 * np.sin(4 * ph)
    s = lp(s, 1400)
    env = np.minimum(1, t * 18) * np.minimum(1, np.maximum(0, d - t) * 10)
    return s * env * 0.16 * g


def oboe(f, d, g=1.0):
    """3D-003: nasal, cheeky double-reed (oboe) - bright odd/even harmonics with a reedy buzz"""
    t = tt(d)
    ph = 2 * np.pi * f * t * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * t))
    s = 0.6 * np.sin(ph) + 0.9 * np.sin(2 * ph) + 0.7 * np.sin(3 * ph) + 0.45 * np.sin(4 * ph) + 0.3 * np.sin(5 * ph)
    s = bp(s, 300, 3800)
    env = np.minimum(1, t * 25) * np.minimum(1, np.maximum(0, d - t) * 12)
    return s * env * 0.12 * g


def ocarina(f, d, g=1.0):
    """3D-004: soft round ocarina - almost pure sine + breath noise + gentle vibrato that grows"""
    t = tt(d)
    vib = 1 + 0.008 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t * 2.5)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    s = np.sin(ph) + 0.12 * np.sin(2 * ph) + 0.05 * np.sin(3 * ph)
    s += bp(noise(len(t)), f * 0.8, min(15000, f * 3.0)) * 0.08
    env = np.minimum(1, t * 14) * np.minimum(1, np.maximum(0, d - t) * 9)
    return s * env * 0.14 * g


def oud(f, d, g=1.0):
    """3D-004 desert ending: plucked oud - warm low pluck with a nasal buzz (Karplus-Strong)"""
    n = int(max(0.3, d) * SR)
    per = max(2, int(SR / f))
    buf = _rng.uniform(-1, 1, per)
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % per]
        buf[i % per] = 0.497 * (buf[i % per] + buf[(i + 1) % per])
    out = out + 0.25 * np.tanh(out * 4)
    return bp(out, 120, 4200) * np.exp(-np.arange(n) / SR * 2.2) * 0.32 * g


_MAND = {}


def _ks(pp, m):
    """one Karplus-Strong pluck (cached per period, so the tremolo re-uses it)"""
    key = (pp, m)
    if key not in _MAND:
        buf = np.random.default_rng(pp).uniform(-1, 1, pp)
        y = np.zeros(m)
        for i in range(m):
            y[i] = buf[i % pp]
            buf[i % pp] = 0.496 * (buf[i % pp] + buf[(i + 1) % pp])
        _MAND[key] = y * np.exp(-np.arange(m) / SR * 6.0)
    return _MAND[key]


def mandolin(f, d, g=1.0):
    """3D-005 barber shop: mandolin - bright double-string pluck with a tremolo on long notes (Karplus-Strong)"""
    n = int(max(0.25, d) * SR)
    out = np.zeros(n)
    hits = [0.0] if d < 0.45 else list(np.arange(0.0, d - 0.05, 1 / 13.0))
    per = max(2, int(SR / f))
    m = int(0.35 * SR)
    for k, st in enumerate(hits):
        i0 = int(st * SR)
        mm = min(n - i0, m)
        if mm <= 0:
            break
        for det in (1.0, 1.004):
            y = _ks(max(2, int(per / det)), m)
            out[i0:i0 + mm] += y[:mm] * (1.0 if k == 0 else 0.55)
    return bp(out, 260, 7000) * 0.2 * g


def scissor_snip(g=1.0):
    """3D-005 drum voice: barber scissors - two bright metallic snips"""
    out = np.zeros(int(0.14 * SR))
    for st, f in ((0.0, 3400), (0.055, 2900)):
        t = tt(0.04)
        x = (np.sin(2 * np.pi * f * t) * 0.6 + bp(noise(len(t)), 4000, 11000, 1)) * np.exp(-t * 150) * 0.3 * g
        i = int(st * SR)
        out[i:i + len(x)] += x[:len(out) - i]
    return out


def comb_scrape(g=1.0):
    """3D-005 drum voice: a comb run over a fingernail (a quick zipper of clicks)"""
    t = tt(0.18)
    clicks = (np.sin(2 * np.pi * 70 * t) > 0.85).astype(float)
    return bp(clicks * noise(len(t)) + 0.2 * noise(len(t)), 2500, 9000) * np.exp(-t * 9) * 0.18 * g


def snowstep(g=1.0):
    """3D-004 drum voice: a crunchy footstep in fresh snow"""
    t = tt(0.16)
    crack = (_rng.random(len(t)) < 0.05) * noise(len(t)) * 2.5
    return bp(noise(len(t)) * 0.5 + crack, 900, 7000) * np.exp(-t * 22) * 0.32 * g


def dig_scrape(g=1.0):
    """3D-003 drum voice: a short shovel-in-dirt scrape"""
    t = tt(0.12)
    return bp(noise(len(t)), 600, 3200) * np.exp(-t * 28) * (0.6 + 0.4 * np.sin(2 * np.pi * 90 * t)) * 0.35 * g


def taiko(f=70):
    t = tt(0.6)
    fr = f * (1 + 0.5 * np.exp(-t * 18))
    return (np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6) + lp(noise(len(t)), 900) * np.exp(-t * 25) * 0.4) * 0.6

# ======================================================================= moods
SCALES = {
    'major_pent': [0, 2, 4, 7, 9],
    'major': [0, 2, 4, 5, 7, 9, 11],
    'minor_pent': [0, 3, 5, 7, 10],
    'dorian': [0, 2, 3, 5, 7, 9, 10],
    'mixolydian': [0, 2, 4, 5, 7, 9, 10],
    'lydian': [0, 2, 4, 6, 7, 9, 11],
    'hijaz': [0, 1, 4, 5, 7, 8, 10],          # Blender EP1 (desert oasis): the classic desert sound
}

MOODS = {
    'happy':     dict(bpm=112, key=60, scale='major_pent', lead='marimba', drums='groove', chords=[0, 9, 5, 7], bass='bass', gain=1.0),
    'dance':     dict(bpm=122, key=62, scale='major_pent', lead='pluck', drums='four', chords=[0, 9, 5, 7], bass='bass', gain=1.0),
    'sneaky':    dict(bpm=100, key=48, scale='minor_pent', lead='pizz', drums='sneak', chords=[0, 0, 3, 5], bass='none', gain=0.85),
    'adventure': dict(bpm=128, key=57, scale='dorian', lead='flute', drums='toms', chords=[0, 8, 3, 10], bass='bass', gain=1.0),
    'sleepy':    dict(bpm=72, key=65, scale='major_pent', lead='musicbox', drums='none', chords=[0, 5, 9, 7], bass='pad', gain=0.8),
    'sad':       dict(bpm=78, key=57, scale='minor_pent', lead='flute', drums='none', chords=[0, 8, 3, 10], bass='pad', gain=0.8),
    'silly':     dict(bpm=118, key=58, scale='major', lead='marimba', drums='oompah', chords=[0, 7, 0, 7], bass='tuba', gain=1.0),
    'tension':   dict(bpm=96, key=45, scale='minor_pent', lead='none', drums='tick', chords=[0, 1, 0, 1], bass='pad', gain=0.8),
    'victory':   dict(bpm=116, key=60, scale='major_pent', lead='marimba', drums='groove', chords=[0, 5, 7, 0], bass='bass', gain=1.0, fanfare=True),
    'winter':    dict(bpm=116, key=62, scale='major_pent', lead='bell', drums='sleigh', chords=[0, 9, 5, 7], bass='bass', gain=1.0),
    'snowfight': dict(bpm=132, key=57, scale='major', lead='bell', drums='sleighfast', chords=[0, 5, 7, 0], bass='tuba', gain=1.0),
    'city':      dict(bpm=124, key=58, scale='major', lead='pizz', drums='groove', chords=[0, 9, 2, 7], bass='bass', gain=0.95),
    # EP014+: more exciting moods (one per situation)
    'funky':     dict(bpm=104, key=55, scale='minor_pent', lead='brass', drums='funk', chords=[0, 0, 5, 3], bass='slap', gain=1.0, stabs=True),
    'chase':     dict(bpm=156, key=57, scale='minor_pent', lead='brass', drums='chase', chords=[0, 0, 8, 10], bass='drive', gain=0.8),
    'carnival':  dict(bpm=138, key=60, scale='major', lead='organ', drums='oompah', chords=[0, 7, 5, 7], bass='tuba', gain=1.2),
    'heroic':    dict(bpm=124, key=55, scale='major', lead='brass', drums='march', chords=[0, 5, 9, 7], bass='drive', gain=1.0),
    'bossa':     dict(bpm=98, key=62, scale='major', lead='vibes', drums='bossa', chords=[0, 2, 7, 5], bass='bossa', gain=1.3),
    'party':     dict(bpm=126, key=60, scale='major_pent', lead='steel', drums='four', chords=[0, 9, 5, 7], bass='drive', gain=0.85, stabs=True),
    # EP015: dreamy sky music + mysterious cave music
    'dreamy':    dict(bpm=96, key=64, scale='major', lead='bell', drums='bossa', chords=[0, 5, 9, 7], bass='pad', gain=1.1),
    'cave':      dict(bpm=92, key=50, scale='minor_pent', lead='musicbox', drums='tick', chords=[0, 3, 8, 7], bass='pad', gain=0.95),
    'shanty':    dict(bpm=108, key=55, scale='dorian', lead='accordion', drums='shanty', chords=[0, 0, 10, 7], bass='tuba', gain=1.0),
    # EP019: tiny-world music (pizzicato + xylophone)
    # EP020: hide & seek music (ukulele + ocarina, skiffle brushes / finger snaps)
    'peekaboo':  dict(bpm=112, key=62, scale='major', lead='uke', drums='skiffle', chords=[0, 9, 2, 7], bass='bass', gain=1.05),
    # EP021: calypso coast (penny whistle + congas/claves) and the deep sea (glass bells + slow ocean swell)
    # EP022: reef jazz (muted trumpet + swing ride + walking bass)
    'sleepy':    dict(bpm=86, key=60, scale='major', lead='kalimba', drums='pillow', chords=[0, 5, 3, 4], bass='pizzbass', gain=0.95),
    'frosty':    dict(bpm=104, key=62, scale='major', lead='ocarina', drums='frost', chords=[0, 9, 5, 7], bass='pizzbass', gain=1.0),
    'barbershop': dict(bpm=114, key=60, scale='major', lead='mandolin', drums='snipsnap', chords=[0, 9, 2, 7], bass='pizzbass', gain=1.0),
    'burrow':    dict(bpm=108, key=57, scale='dorian', lead='oboe', drums='dig', chords=[0, 5, 3, 7], bass='pizzbass', gain=1.0),
    'junglejam': dict(bpm=116, key=62, scale='mixolydian', lead='balafon', drums='djembe', chords=[0, 10, 5, 0], bass='pizzbass', gain=1.0),
    'skyward':   dict(bpm=104, key=64, scale='lydian', lead='panpipe', drums='wingbeat', chords=[0, 2, 5, 4], bass='pizzbass', gain=1.0),
    'stripes':   dict(bpm=112, key=62, scale='mixolydian', lead='sitar', drums='tabla', chords=[0, 5, 3, 0], bass='pizzbass', gain=1.0),
    'discoparty': dict(bpm=118, key=62, scale='major', lead='clavi', drums='disco', chords=[0, 5, 3, 4], bass='slap', gain=1.0),
    'xmas':      dict(bpm=120, key=63, scale='major', lead='celesta', drums='jingle', chords=[0, 9, 5, 7], bass='pizzbass', gain=1.05),
    'clockwork': dict(bpm=112, key=62, scale='major', lead='harmonica', drums='ticktock', chords=[0, 7, 5, 7], bass='bass', gain=1.0),
    'cheesetrain': dict(bpm=118, key=60, scale='major', lead='toypiano', drums='chuff', chords=[0, 5, 7, 0], bass='bass', gain=1.0),
    'reefjazz':  dict(bpm=124, key=58, scale='dorian', lead='mutetpt', drums='swing', chords=[0, 5, 10, 3], bass='walking', gain=1.05),
    'calypso':   dict(bpm=116, key=60, scale='major', lead='whistle', drums='calypso', chords=[0, 5, 7, 0], bass='bossa', gain=1.05),
    'deepsea':   dict(bpm=84, key=57, scale='dorian', lead='glass', drums='waves', chords=[0, 3, 10, 5], bass='pad', gain=1.1),
    'tiny':      dict(bpm=120, key=62, scale='major', lead='xylo', drums='clock', chords=[0, 5, 7, 5], bass='pizzbass', gain=1.0),
    # Blender EP1 (oasis): NEW lead 'ney' (breathy desert reed flute) + NEW drums 'darbuka' (doum-tek-ka + riq jingles)
    'oasis':     dict(bpm=104, key=62, scale='hijaz', lead='ney', drums='darbuka', chords=[0, 1, 0, 10], bass='pizzbass', gain=1.0),
    'mirage':    dict(bpm=88, key=64, scale='hijaz', lead='ney', drums='none', chords=[0, 1, 8, 0], bass='pad', gain=1.0),
    'none':      dict(bpm=100, key=60, scale='major_pent', lead='none', drums='none', chords=[0], bass='none', gain=0.0),
}

RHYTHMS = [
    [(0, 0.5), (0.5, 0.5), (1, 1), (2, 0.5), (2.5, 0.5), (3, 1)],
    [(0, 1), (1, 0.5), (1.5, 0.5), (2, 1.5), (3.5, 0.5)],
    [(0, 0.5), (0.5, 0.5), (1, 0.5), (1.5, 0.5), (2, 2)],
    [(0, 0.75), (0.75, 0.25), (1, 0.5), (1.5, 0.5), (2, 0.5), (2.5, 0.5), (3, 1)],
    [(0, 1.5), (1.5, 0.5), (2, 1), (3, 1)],
]


def make_melody(seed, scale, bars=8):
    """motif-based melody: returns list of (beat, scale_degree, length)"""
    r = random.Random(seed)
    degs = SCALES[scale]
    n = len(degs)
    motifs = []
    for m in range(2):
        rh = r.choice(RHYTHMS)
        d = r.randint(n, n + 2)
        notes = []
        for (b, ln) in rh:
            d = max(n - 2, min(2 * n + 2, d + r.choice([-2, -1, -1, 1, 1, 2, 0])))
            notes.append((b, d, ln))
        motifs.append(notes)
    form = [0, 0, 1, 0, 0, 1, 1, 0][:bars]
    out = []
    for bar, f in enumerate(form):
        shift = [0, 2, 0, -1, 0, 1, 2, 0][bar % 8] if f == 0 and bar in (1, 4) else 0
        for (b, d, ln) in motifs[f]:
            dd = d + shift
            if bar == bars - 1 and b >= 2:
                dd = n          # resolve to the tonic
            out.append((bar * 4 + b, dd, ln))
    return out


def deg_to_midi(key, scale, d):
    degs = SCALES[scale]
    n = len(degs)
    o, i = divmod(d, n)
    return key + 12 * o + degs[i]


def render_section(mx, t0, t1, mood, seed, gain=1.0, var=None):
    M = dict(MOODS[mood])
    if var:
        for k in ('lead', 'drums', 'bass', 'scale', 'chords', 'stabs', 'fanfare'):
            if k in var:
                M[k] = var[k]
        M['key'] = M['key'] + int(var.get('key', 0))
        M['bpm'] = var.get('bpm_set', M['bpm'] + var.get('bpm', 0))
    if M['gain'] == 0 or t1 - t0 < 0.2:
        return
    g = gain * M['gain']
    bpm = M['bpm']
    beat = 60.0 / bpm
    key, scale = M['key'], M['scale']
    mel = make_melody(seed, scale)
    nb = int((t1 - t0) / beat) + 1
    if M.get('fanfare'):
        for j, m in enumerate([0, 4, 7, 12]):
            mx.add(brass(note(key + m), note(key + m), 0.28 if j < 3 else 0.9), t0 + j * 0.16, 0.9 * g)
        t0 += 0.9
    for b in range(nb):
        t = t0 + b * beat
        if t >= t1:
            break
        bar, bb = divmod(b, 4)
        root = key - 12 + M['chords'][bar % len(M['chords'])]
        dr = M['drums']
        if dr in ('groove', 'four'):
            if bb in (0, 2) or dr == 'four':
                mx.add(kick(), t, 0.85 * g)
            if bb in (1, 3):
                mx.add(clap(), t, 0.65 * g, 0.1)
            for k in range(4):
                mx.add(shaker(1.4 if k == 2 else 0.8), t + k * beat / 4, 0.9 * g, 0.4)
            for off, f in [(0.0, 330), (0.75, 440), (1.5, 330), (2.5, 440), (3.0, 392), (3.5, 330)]:
                if bb == int(off):
                    mx.add(bongo(f), t + (off - int(off)) * beat, 0.55 * g, -0.35)
            if dr == 'four':
                mx.add(hat(), t + beat * 0.5, 0.9 * g, 0.3)
        elif dr == 'sneak':
            if bb in (0, 2):
                mx.add(kick(0.5), t, 0.5 * g)
            mx.add(woodblock(1400 if bb % 2 == 0 else 1100), t + beat * 0.5, 0.7 * g, 0.3)
            mx.add(shaker(0.6), t, 0.6 * g, -0.3)
        elif dr == 'toms':
            mx.add(kick(), t, 0.7 * g)
            if bb == 3:
                for k, f in enumerate([180, 150, 120]):
                    mx.add(tom(f), t + k * beat / 3, 0.6 * g)
            mx.add(shaker(), t + beat / 2, g, 0.3)
            if bb in (1, 3):
                mx.add(snare(), t, 0.5 * g)
        elif dr == 'shanty':
            # stomping sea-shanty: big stomp on 1 and 3, tambourine shake on the off-beats, hand clap on 2 and 4
            if bb in (0, 2):
                mx.add(kick(1.0), t, 0.9 * g)
                mx.add(tom(90), t, 0.4 * g)
            else:
                mx.add(clap(), t, 0.55 * g, -0.1)
            mx.add(tambourine(), t + beat / 2, 0.8 * g, 0.35)
        elif dr == 'oompah':
            mx.add(kick(0.7), t, 0.6 * g) if bb % 2 == 0 else mx.add(snare(), t, 0.4 * g)
            mx.add(hat(), t + beat / 2, g)
        elif dr in ('sleigh', 'sleighfast'):
            if bb in (0, 2) or dr == 'sleighfast':
                mx.add(kick(0.8), t, 0.7 * g)
            if bb in (1, 3):
                mx.add(clap(), t, 0.5 * g, 0.1)
            for k in range(4 if dr == 'sleighfast' else 2):
                mx.add(sleighbells(1.3 if k == 0 else 0.8), t + k * beat / (4 if dr == 'sleighfast' else 2), g, 0.35)
        elif dr == 'funk':
            for off in (0.0, 1.75, 2.5):
                if bb == int(off):
                    mx.add(kick(), t + (off - int(off)) * beat, 0.85 * g)
            if bb in (1, 3):
                mx.add(snare(), t, 0.7 * g, 0.05)
            for k in range(4):
                mx.add(hat(), t + k * beat / 4, (1.1 if k == 2 else 0.7) * g, 0.3)
        elif dr == 'chase':
            mx.add(kick(), t, 0.8 * g)
            if bb in (1, 3):
                mx.add(snare(), t, 0.75 * g)
            mx.add(hat(), t + beat / 2, g, 0.3)
            mx.add(shaker(), t, 0.8 * g, -0.3)
            if bar % 4 == 3 and bb == 3:
                for k, f in enumerate([220, 180, 150, 120]):
                    mx.add(tom(f), t + k * beat / 4, 0.6 * g)
        elif dr == 'march':
            if bb in (0, 2):
                mx.add(kick(), t, 0.8 * g)
            mx.add(snare(), t, (0.55 if bb in (1, 3) else 0.25) * g)
            mx.add(snare(), t + beat / 2, 0.2 * g)
            if bb == 3:
                for k in range(4):
                    mx.add(snare(), t + k * beat / 4, 0.3 * g)
        elif dr == 'bossa':
            if bb in (0, 2):
                mx.add(kick(0.6), t, 0.6 * g)
            for off in ((0.0, 1.5, 3.0) if bar % 2 == 0 else (1.0, 2.5)):
                if bb == int(off):
                    mx.add(rim(), t + (off - int(off)) * beat, 0.8 * g, 0.2)
            for k in range(2):
                mx.add(shaker(0.9), t + k * beat / 2, 0.8 * g, -0.3)
        elif dr == 'clock':
            # tiny-world clockwork: woodblock ticks on 8ths, soft kick on 1, rim on 3
            mx.add(woodblock(1700 if bb % 2 == 0 else 1300), t, 0.45 * g, 0.25)
            mx.add(woodblock(1500), t + beat / 2, 0.3 * g, -0.25)
            if bb == 0:
                mx.add(kick(0.6), t, 0.6 * g)
            if bb == 2:
                mx.add(rim(), t, 0.7 * g)
        elif dr == 'hiphop':
            # boom-bap (Hopz's beat): heavy kick on 1 + the 'and' of 3, big snare on 2 and 4, swung hats
            if bb == 0:
                mx.add(kick(1.2), t, 0.95 * g)
            if bb == 2:
                mx.add(kick(1.0), t + beat * 0.5, 0.85 * g)
            if bb in (1, 3):
                mx.add(snare(), t, 0.85 * g)
                mx.add(clap(), t, 0.4 * g)
            mx.add(hat(), t, 0.7 * g, 0.3)
            mx.add(hat(), t + beat * 0.62, 0.5 * g, 0.3)
        elif dr == 'taiko':
            # big taiko drums (the sprinkler storm)
            mx.add(taiko(70), t, 0.9 * g)
            if bb in (1, 3):
                mx.add(taiko(110), t + beat * 0.5, 0.6 * g, 0.2)
            if bar % 2 == 1 and bb == 3:
                for k in range(4):
                    mx.add(taiko(140 - k * 15), t + k * beat / 4, 0.5 * g, -0.2)
            mx.add(shaker(0.8), t + beat / 2, 0.6 * g, 0.3)
        elif dr == 'swing':
            # EP022: jazz swing - ride 'ding ding-a ding', hi-hat on 2 and 4, soft kick feathering
            mx.add(ride(), t, 0.8 * g, 0.3)
            if bb in (1, 3):
                mx.add(ride(), t + beat * 0.66, 0.55 * g, 0.3)
                mx.add(hat(), t, 0.9 * g, -0.2)
            mx.add(kick(0.45), t, 0.35 * g)
            if bar % 4 == 3 and bb == 3:
                mx.add(snare(), t + beat * 0.66, 0.5 * g)
        elif dr == 'calypso':
            # EP021: congas + claves (3-2 clave), soft kick
            if bb in (0, 2):
                mx.add(kick(0.6), t, 0.6 * g)
            cl = {0: (0.0, 1.5), 1: (), 2: (0.5,), 3: (0.0,)} if bar % 2 == 0 else {0: (), 1: (0.0, 1.0), 2: (0.0,), 3: ()}
            for off in cl.get(bb, ()):
                mx.add(clave(), t + off * beat if off < 1 else t + (off - 1) * beat, 0.8 * g, 0.3)
            mx.add(conga(330 if bb % 2 else 250), t + beat * 0.5, 0.6 * g, -0.3)
            mx.add(conga(400), t + beat * 0.75, 0.35 * g, -0.3)
        elif dr == 'waves':
            # EP021: slow ocean swell every bar + soft rim, no kick (under the sea)
            if bb == 0:
                mx.add(swell(beat * 4), t, 0.9 * g, 0.0)
            if bb == 2:
                mx.add(rim(), t, 0.4 * g, 0.3)
            mx.add(shaker(0.5), t + beat * 0.5, 0.5 * g, -0.2)
        elif dr == 'skiffle':
            # EP020: swung brush snare + soft kick + a washboard tick
            if bb in (0, 2):
                mx.add(kick(0.7), t, 0.7 * g)
            mx.add(brush(), t, (0.9 if bb in (1, 3) else 0.5) * g, 0.2)
            mx.add(brush(), t + beat * 0.66, 0.5 * g, -0.2)
            mx.add(woodblock(2600), t + beat * 0.66, 0.18 * g, 0.4)
        elif dr == 'snipsnap':
            # 3D-005 barber groove: soft kick on 1+3, scissor snips on 2+4, brush offbeats, a comb scrape at the end of the bar
            if bb in (0, 2):
                mx.add(kick(0.6), t, 0.7 * g)
            if bb in (1, 3):
                mx.add(scissor_snip(), t, 1.0 * g, 0.2 if bb == 1 else -0.2)
            mx.add(brush(), t + beat * 0.5, 0.45 * g, -0.25 if bb % 2 else 0.25)
            if bb == 3:
                mx.add(comb_scrape(), t + beat * 0.5, 0.8 * g, 0.3)
        elif dr == 'frost':
            # 3D-004 snow groove: soft kick on 1+3, crunchy snow steps on 2+4, icy glass ticks on the offbeats
            if bb in (0, 2):
                mx.add(kick(0.6), t, 0.7 * g)
            if bb in (1, 3):
                mx.add(snowstep(), t, 1.0 * g, 0.15 if bb == 1 else -0.15)
            mx.add(glass(note(96 + (5 if bb % 2 else 0)), 0.25), t + beat * 0.5, 0.18 * g, 0.35 if bb % 2 else -0.35)
            if bb == 3:
                mx.add(shaker(0.45), t + beat * 0.75, 0.35 * g, 0.2)
        elif dr == 'dig':
            # 3D-003 burrow groove: low tom on 1+3, woodblock offbeats, shovel scrapes on 2+4, tambourine on the 'and' of 4
            if bb in (0, 2):
                mx.add(djembe('bass'), t, 0.8 * g, 0.0)
            mx.add(woodblock(900 if bb % 2 else 1200), t + beat * 0.5, 0.7 * g, 0.3 if bb % 2 else -0.3)
            if bb in (1, 3):
                mx.add(dig_scrape(), t, 0.9 * g, -0.15)
            if bb == 3:
                mx.add(tambourine(), t + beat * 0.5, 0.35 * g, 0.25)
        elif dr == 'djembe':
            # 3D-002: jungle djembe groove - bass on 1 and the 'a' of 2, open tones, slaps on 2 and 4, shaker 16ths
            if bb == 0:
                mx.add(djembe('bass'), t, 0.9 * g, -0.1)
            if bb == 1:
                mx.add(djembe('bass'), t + beat * 0.75, 0.55 * g, -0.1)
            if bb in (1, 3):
                mx.add(djembe('slap'), t, 0.75 * g, 0.25)
            mx.add(djembe('tone'), t + beat * 0.5, 0.55 * g, -0.25 if bb % 2 else 0.25)
            mx.add(shaker(0.45), t + beat * 0.25, 0.35 * g, 0.3)
            mx.add(shaker(0.45), t + beat * 0.75, 0.35 * g, 0.3)
        elif dr == 'pillow':
            # 3D pilot: soft lullaby swing - pillowy kick on 1, brush on 2 and 4, shaker triplet feel
            if bb == 0:
                mx.add(kick(0.45), t, 0.7 * g)
            if bb in (1, 3):
                mx.add(brush(), t, 0.7 * g, 0.2)
            mx.add(shaker(0.5), t + beat * 0.66, 0.5 * g, -0.3)
        elif dr == 'wingbeat':
            # EP028: frame drum like slow wing beats - boom on 1 and the 'a' of 2, rim taps, feathery flutter swishes
            if bb == 0:
                mx.add(framedrum('low'), t, 0.9 * g, -0.1)
            if bb == 1:
                mx.add(framedrum('low'), t + beat * 0.75, 0.6 * g, -0.1)
            if bb in (1, 3):
                mx.add(framedrum('rim'), t, 0.8 * g, 0.2)
            mx.add(framedrum('flutter'), t + beat * 0.5, 0.6 * g, -0.3 if bb % 2 else 0.3)
        elif dr == 'tabla':
            # EP027: tabla groove - dha on 1 and the 'and' of 2, tin on the off-beats, ka slaps, soft shaker
            if bb == 0:
                mx.add(tabla('dha'), t, 0.9 * g, -0.1)
            if bb == 1:
                mx.add(tabla('dha'), t + beat * 0.5, 0.7 * g, -0.1)
            mx.add(tabla('tin'), t + beat * 0.5, 0.8 * g, 0.25)
            if bb in (1, 3):
                mx.add(tabla('ka'), t, 0.8 * g, 0.1)
                mx.add(tabla('tin'), t + beat * 0.75, 0.5 * g, 0.3)
            mx.add(shaker(), t + beat * 0.25, 0.3 * g, -0.3)
        elif dr == 'darbuka':
            # Blender EP1: darbuka maqsum - DOUM (low) on 1 and the 'and' of 2, TEK (high slap) on 2/4, ka ghost notes, riq jingles
            if bb == 0:
                mx.add(framedrum('low'), t, 0.9 * g, -0.1)
            if bb == 1:
                mx.add(framedrum('low'), t + beat * 0.5, 0.7 * g, -0.1)
                mx.add(tock(1900, 0.8), t, 0.6 * g, 0.2)
            if bb == 3:
                mx.add(tock(1900, 0.8), t, 0.6 * g, 0.2)
                mx.add(tock(2300, 0.5), t + beat * 0.5, 0.45 * g, 0.25)
            if bb == 2:
                mx.add(tock(2300, 0.5), t + beat * 0.5, 0.4 * g, 0.25)
            mx.add(tambourine(), t + beat * 0.5, 0.35 * g, 0.4)
        elif dr == 'disco':
            # EP026: soft four-on-the-floor - kick on every beat, open hat on the off-beat, hand claps on 2 + 4, shaker 16ths
            mx.add(kick(0.55), t, 0.6 * g)
            mx.add(hat(), t + beat / 2, 1.1 * g, 0.35)
            if bb in (1, 3):
                mx.add(clap(), t, 0.6 * g, -0.1)
            for k in (1, 3):
                mx.add(shaker(), t + k * beat / 4, 0.4 * g, 0.4)
        elif dr == 'jingle':
            # EP025: sleigh-ride shuffle - sleigh bells on every 8th (swung), soft kick on 1 + 3, brush snare on 2 + 4,
            # a triangle ting at the start of every second bar
            if bb in (0, 2):
                mx.add(kick(0.55), t, 0.55 * g)
            if bb in (1, 3):
                mx.add(brush(), t, 0.8 * g, 0.1)
            mx.add(sleighbells(1.2), t, 0.9 * g, 0.35)
            mx.add(sleighbells(0.7), t + beat * 0.62, 0.9 * g, -0.3)
            if bb == 0 and bar % 2 == 0:
                mx.add(triangle(), t, 0.9 * g, 0.4)
        elif dr == 'ticktock':
            # EP024: clock tick-tock on the off-beats, soft kick on 1, a tiny chime every 2 bars
            if bb == 0:
                mx.add(kick(0.6), t, 0.6 * g)
            mx.add(tock(1700 if bb % 2 == 0 else 1250), t, 0.8 * g, -0.3)
            mx.add(tock(1700 if bb % 2 else 1250, 0.6), t + beat * 0.5, 0.6 * g, 0.3)
            if bb == 2:
                mx.add(snare(), t, 0.3 * g)
            if bb == 0 and bar % 2 == 0:
                mx.add(bell(note(key + 24), 0.6), t, 0.15 * g, 0.4)
        elif dr == 'chuff':
            # EP023: toy steam train - chuff-chuff on every 8th (accent on the beat), soft kick on 1 and 3, a tiny bell on bar 1
            if bb in (0, 2):
                mx.add(kick(0.6), t, 0.6 * g)
            mx.add(chuff(1.0 if bb % 2 == 0 else 0.75), t, 0.9 * g, -0.25)
            mx.add(chuff(0.5), t + beat * 0.5, 0.9 * g, 0.25)
            if bb == 0 and bar % 2 == 0:
                mx.add(bell(note(key + 24), 0.5), t, 0.18 * g, 0.4)
        elif dr == 'snaps':
            # EP020: finger snaps on 2 and 4, soft kick, bongo answer at the end of every second bar
            if bb == 0:
                mx.add(kick(0.75), t, 0.75 * g)
            if bb in (1, 3):
                mx.add(snap(), t, 0.9 * g, 0.25)
                mx.add(snap(), t + 0.012, 0.5 * g, -0.25)
            mx.add(shaker(0.7), t + beat * 0.5, 0.7 * g, -0.35)
            if bar % 2 == 1 and bb == 3:
                mx.add(bongo(440), t + beat * 0.25, 0.5 * g, -0.3)
                mx.add(bongo(330), t + beat * 0.5, 0.5 * g, -0.3)
                mx.add(bongo(330), t + beat * 0.75, 0.4 * g, -0.3)
        elif dr == 'tick':
            mx.add(woodblock(900), t, 0.5 * g)
            if bb == 0:
                mx.add(tom(70), t, 0.5 * g)
        # bass / harmony
        bs = M['bass']
        if bs == 'bass' and bb in (0, 2):
            mx.add(bass(note(root), beat * 1.4), t, g)
        elif bs == 'bass' and bb == 3:
            mx.add(bass(note(root + 7), beat * 0.5), t + beat * 0.5, 0.7 * g)
        elif bs == 'drive':
            for k in range(2):
                mx.add(bass(note(root + (12 if k else 0)), beat * 0.45), t + k * beat / 2, 0.85 * g)
        elif bs == 'slap':
            pat = {0: [(0.0, 0), (0.75, 12)], 1: [(0.5, 10)], 2: [(0.0, 0), (0.5, 0), (0.75, 7)], 3: [(0.5, 12)]}
            for off, iv in pat[bb]:
                mx.add(slap(note(root + iv), beat * 0.4), t + off * beat, 0.9 * g)
        elif bs == 'bossa':
            if bb in (0, 2):
                mx.add(bass(note(root if bb == 0 else root + 7), beat * 1.3), t, 0.8 * g)
            if bb in (1, 3):
                mx.add(bass(note(root + 7 if bb == 1 else root), beat * 0.5), t + beat * 0.5, 0.6 * g)
        elif bs == 'walking':
            # EP022: walking bass - one note per beat up the chord and back
            wk = [0, 4 if scale.startswith('major') else 3, 7, 10 if bar % 2 else 9]
            mx.add(upright(note(root + wk[bb]), beat * 0.9), t, 0.9 * g)
        elif bs == 'pizzbass':
            mx.add(pizz(note(root), 0.3, 1.4), t, 0.8 * g)
            if bb in (1, 3):
                mx.add(pizz(note(root + 7), 0.25, 1.2), t + beat * 0.5, 0.6 * g)
        elif bs == 'bassoon':
            if bb in (0, 2):
                mx.add(bassoon(note(root), beat * 0.8), t, 0.9 * g)
        elif bs == 'tuba':
            mx.add(tuba(note(root if bb % 2 == 0 else root + 7), beat * 0.7), t, g)
        elif bs == 'pad' and bb == 0:
            for iv in (0, 4 if scale.startswith('major') else 3, 7):
                mx.add(pad(note(root + 12 + iv), beat * 4.1), t, g)
        if M['lead'] in ('marimba', 'pluck', 'bell') and bs != 'pad':
            for iv in (0, 4 if scale.startswith('major') else 3, 7):
                mx.add(marimba(note(root + 24 + iv), 0.35, 0.4), t + beat * 0.5, 0.45 * g, 0.2)
        if M.get('stabs') and bb in (1, 3) and bar % 2 == 1:
            for iv in (0, 4 if scale.startswith('major') else 3, 7):
                mx.add(brass(note(root + 24 + iv), note(root + 24 + iv), beat * 0.3), t + beat * 0.5, 0.35 * g, 0.15)
        if M['lead'] == 'vibes' and bb == 0:
            for iv in (0, 4, 7, 11):
                mx.add(vibes(note(root + 24 + iv), beat * 3), t, 0.35 * g, 0.2)
        if mood == 'sneaky':
            sn = [0, 2, 3, 4, 5, 4, 3, 2]
            mx.add(pizz(note(key + sn[(b * 2) % 8])), t, 0.8 * g, -0.2)
            mx.add(pizz(note(key + sn[(b * 2 + 1) % 8])), t + beat / 2, 0.8 * g, -0.2)
    # melody
    lead = M['lead']
    if lead == 'none':
        return
    loop = 32 * beat
    k = 0
    while t0 + k * loop < t1:
        for (bt, d, ln) in mel:
            t = t0 + k * loop + bt * beat
            if t >= t1 - 0.05:
                continue
            m = deg_to_midi(key + (12 if lead in ('musicbox', 'pizz') else 12), scale, d)
            dur = max(0.3, ln * beat * 1.1)
            if lead == 'marimba':
                mx.add(marimba(note(m), dur), t, 0.9 * g, -0.15)
                if ln >= 1:
                    mx.add(flute(note(m + 12), ln * beat * 0.95, g=0.55), t, 0.5 * g, 0.25)
            elif lead == 'pluck':
                mx.add(pluck(note(m), dur), t, 1.0 * g, -0.1)
            elif lead == 'flute':
                mx.add(flute(note(m), ln * beat * 0.97, g=1.3), t, 0.9 * g, 0.1)
            elif lead == 'musicbox':
                mx.add(musicbox(note(m + 12), dur * 1.5), t, 0.9 * g, 0.1)
            elif lead == 'bell':
                mx.add(bell(note(m + 12), max(0.6, dur * 1.4)), t, 0.9 * g, -0.1)
                if ln >= 1:
                    mx.add(flute(note(m), ln * beat * 0.95, g=0.6), t, 0.45 * g, 0.2)
            elif lead == 'brass':
                mx.add(brass(note(m), note(m), max(0.18, ln * beat * 0.9), g=1.2), t, 0.8 * g, 0.1)
            elif lead == 'organ':
                mx.add(organ(note(m + 12), max(0.15, ln * beat * 0.85)), t, 0.9 * g, 0.1)
            elif lead == 'steel':
                mx.add(steel(note(m + 12), max(0.4, dur)), t, 0.9 * g, -0.1)
            elif lead == 'vibes':
                mx.add(vibes(note(m + 12), max(0.5, dur * 1.3)), t, 0.9 * g, -0.1)
            elif lead == 'accordion':
                mx.add(accordion(note(m), max(0.2, ln * beat * 0.95)), t, 0.9 * g, 0.05)
            elif lead == 'banjo':
                mx.add(banjo(note(m), dur), t, 0.9 * g, -0.1)
                if ln >= 1:
                    mx.add(banjo(note(m + 12), dur), t + beat * 0.25, 0.5 * g, 0.1)
            elif lead == 'kazoo':
                mx.add(kazoo(note(m), max(0.15, ln * beat * 0.9)), t, 0.85 * g, 0.05)
            elif lead == 'xylo':
                mx.add(xylo(note(m + 12), dur), t, 0.9 * g, -0.1)
                if ln >= 1:
                    mx.add(pizz(note(m), 0.3), t, 0.5 * g, 0.2)
            elif lead == 'harp':
                mx.add(harp(note(m + 12), max(0.8, dur * 1.5)), t, 0.9 * g, -0.1)
                mx.add(harp(note(m + 19), max(0.6, dur)), t + beat * 0.25, 0.35 * g, 0.2)
            elif lead == 'bassoon':
                mx.add(bassoon(note(m - 12), max(0.18, ln * beat * 0.9)), t, 1.0 * g, 0.0)
            elif lead == 'mutetpt':
                mx.add(mutetpt(note(m), max(0.18, ln * beat * 0.9)), t, 0.95 * g, 0.05)
            elif lead == 'whistle':
                mx.add(pennywhistle(note(m + 12), max(0.15, ln * beat * 0.92)), t, 0.95 * g, 0.05)
            elif lead == 'glass':
                mx.add(glass(note(m + 12), max(0.8, dur * 1.6)), t, 0.95 * g, -0.1)
            elif lead == 'uke':
                mx.add(uke(note(m), dur), t, 1.0 * g, -0.1)
                mx.add(uke(note(m + 7), dur), t + 0.025, 0.45 * g, 0.15)
            elif lead == 'ocarina':
                mx.add(ocarina(note(m + 12), max(0.2, ln * beat * 0.92)), t, 1.0 * g, 0.05)
            elif lead == 'mandolin':
                mx.add(mandolin(note(m + 12), max(0.25, ln * beat * 0.95)), t, 1.0 * g, -0.1)
            elif lead == 'oud':
                mx.add(oud(note(m), max(0.5, dur * 1.2)), t, 1.0 * g, -0.1)
                if ln >= 1:
                    mx.add(oud(note(m), 0.3), t + beat * 0.5, 0.4 * g, 0.15)
            elif lead == 'oboe':
                mx.add(oboe(note(m + 12), max(0.16, ln * beat * 0.85)), t, 1.0 * g, 0.05)
            elif lead == 'balafon':
                mx.add(balafon(note(m + 12), max(0.4, dur)), t, 1.0 * g, -0.1)
                if ln >= 1:
                    mx.add(balafon(note(m + 12), 0.3), t + beat * 0.5, 0.4 * g, 0.2)
            elif lead == 'kalimba':
                mx.add(kalimba(note(m + 12), max(0.5, dur)), t, 1.0 * g, 0.1)
            elif lead == 'panpipe':
                mx.add(panpipe(note(m + 12), max(0.25, dur * 0.95)), t, 1.0 * g, -0.1)
            elif lead == 'ney':
                mx.add(ney(note(m), max(0.3, ln * beat * 1.05)), t, 1.0 * g, 0.05)
            elif lead == 'sitar':
                mx.add(sitar(note(m + 12), max(0.5, dur * 1.2)), t, 1.0 * g, -0.1)
            elif lead == 'clavi':
                mx.add(clavi(note(m + 12), max(0.2, dur * 0.8)), t, 1.0 * g, -0.15)
                if ln >= 1:
                    mx.add(clavi(note(m + 12), 0.15), t + beat * 0.75, 0.45 * g, 0.15)
            elif lead == 'celesta':
                mx.add(celesta(note(m + 12), max(0.7, dur * 1.4)), t, 1.0 * g, -0.1)
                if ln >= 1:
                    mx.add(celesta(note(m + 24), 0.6), t + beat * 0.5, 0.3 * g, 0.2)
            elif lead == 'harmonica':
                mx.add(harmonica(note(m), max(0.18, ln * beat * 0.92)), t, 1.0 * g, 0.05)
            elif lead == 'clarinet':
                mx.add(clarinet(note(m), max(0.18, ln * beat * 0.92)), t, 1.0 * g, 0.05)
            elif lead == 'toypiano':
                mx.add(toypiano(note(m + 12), max(0.5, dur)), t, 0.95 * g, -0.1)
                if ln >= 1:
                    mx.add(toypiano(note(m + 19), 0.4), t + beat * 0.5, 0.35 * g, 0.2)
            elif lead == 'ocarina':
                mx.add(ocarina(note(m + 12), max(0.2, ln * beat * 0.95)), t, 0.9 * g, 0.05)
            elif lead == 'pizz' and mood != 'sneaky':
                mx.add(pizz(note(m)), t, 0.9 * g)
        k += 1

# ======================================================================= transitions (EP022+, story.music_fx)
MOOD_ENERGY = {'barbershop': 'mid', 'reefjazz': 'mid', 'chase': 'hot', 'party': 'hot', 'heroic': 'hot', 'funky': 'hot', 'carnival': 'hot', 'dance': 'hot',
               'victory': 'hot', 'snowfight': 'hot', 'calypso': 'mid', 'peekaboo': 'mid', 'happy': 'mid', 'adventure': 'mid',
               'silly': 'mid', 'city': 'mid', 'shanty': 'mid', 'tiny': 'mid', 'winter': 'mid',
               'cheesetrain': 'mid', 'clockwork': 'mid', 'xmas': 'mid', 'discoparty': 'party', 'stripes': 'mid', 'skyward': 'mid', 'junglejam': 'mid', 'burrow': 'mid', 'sleepy': 'calm',
               'sleepy': 'calm', 'sad': 'calm', 'dreamy': 'calm', 'deepsea': 'calm', 'bossa': 'calm', 'cave': 'calm',
               'sneaky': 'sneak', 'tension': 'sneak'}


def transition_fx(kind):
    """short musical bridge played just before a new music section: 'hot' = tom fill + crash, 'mid' = snare roll + bell,
    'calm' = harp-like glissando, 'sneak' = two low pizzicato hits, 'lift' = riser into the evolved second half"""
    out = np.zeros(int(1.4 * SR))

    def put(x, st, g=1.0):
        i = int(st * SR)
        n = min(len(x), len(out) - i)
        if n > 0:
            out[i:i + n] += x[:n] * g
    if kind == 'hot':
        for k, f in enumerate([240, 200, 165, 130]):
            put(tom(f), k * 0.1, 0.8)
        t = tt(1.0)
        put(hp(noise(len(t)), 4000) * np.exp(-t * 3.5) * 0.35, 0.42)
        put(kick(1.0), 0.42, 0.8)
    elif kind == 'mid':
        for k in range(6):
            put(snare(), k * 0.06, 0.25 + 0.1 * k)
        put(bell(note(84), 0.8), 0.42, 0.6)
    elif kind == 'calm':
        for k, m in enumerate([72, 76, 79, 84, 88]):
            put(harp(note(m), 0.8), k * 0.07, 0.5)
    elif kind == 'sneak':
        put(pizz(note(43), 0.4, 1.4), 0.2, 1.0)
        put(pizz(note(42), 0.4, 1.4), 0.42, 1.0)
    elif kind == 'lift':
        t = tt(0.55)
        put(bp(noise(len(t)), 800, 6000, 1) * (t / 0.55) ** 2 * 0.25, 0.0)
        put(tom(180), 0.45, 0.5)
    return out


# ======================================================================= SFX
def sfx_sound(name):
    n = name
    if n == 'boing':
        t = tt(0.7)
        f = 180 * (1 + 0.45 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4)) * (1 + 0.6 * np.exp(-t * 10))
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) * 0.5
    if n in ('whoosh', 'whoosh_up', 'whoosh_down'):
        d = 0.6
        t = tt(d)
        x = noise(len(t))
        out = np.zeros(len(t))
        f0, f1 = (400, 2500) if n != 'whoosh_down' else (2500, 500)
        for i in range(0, len(t), 2048):
            fc = f0 + (f1 - f0) * i / len(t)
            out[i:i + 2048] = bp(x[i:i + 2048], max(80, fc * 0.6), min(15000, fc * 1.5), 1)
        return out * np.sin(np.pi * t / d) ** 1.5 * 0.5
    if n == 'pop':
        t = tt(0.12)
        f = 600 + 900 * np.exp(-t * 40)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35) * 0.5
    if n == 'splash':
        t = tt(0.9)
        return bp(noise(len(t)), 400, 6000) * (np.exp(-t * 5) + 0.3 * np.exp(-((t - 0.15) * 20) ** 2)) * 0.6
    if n == 'crunch':
        t = tt(0.22)
        crack = (_rng.random(len(t)) < 0.02) * noise(len(t)) * 3
        return bp(noise(len(t)) * 0.4 + crack, 800, 6000) * np.exp(-t * 14) * 0.45
    if n in ('thump', 'bonk'):
        t = tt(0.35)
        s = lp(noise(len(t)), 250) * np.exp(-t * 18) + np.sin(2 * np.pi * 55 * t) * np.exp(-t * 14) * 0.5
        if n == 'bonk':
            s += np.sin(2 * np.pi * 700 * t) * np.exp(-t * 25) * 0.4
        return s
    if n == 'stamp':
        t = tt(0.25)
        return np.sin(2 * np.pi * 85 * t) * np.exp(-t * 25) * 0.8 + lp(noise(len(t)) * np.exp(-t * 120) * 0.4, 2500)
    if n == 'rustle':
        t = tt(0.25)
        env = np.abs(np.sin(t * 2 * np.pi * 18)) * np.minimum(1, t * 40) * np.exp(-t * 6)
        return bp(noise(len(t)), 2500, 7000) * env * 0.3
    if n == 'creak':
        t = tt(0.5)
        f = 70 + 30 * np.sin(2 * np.pi * 3 * t)
        s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t))
        return bp(s, 300, 2500) * np.sin(np.pi * t / 0.5) * 0.15
    if n == 'scratch':
        t = tt(0.15)
        return bp(noise(len(t)), 1500, 5000) * np.exp(-t * 25) * 0.3 * (0.5 + 0.5 * np.sin(2 * np.pi * 60 * t))
    if n in ('slide_up', 'slide_down'):
        d = 0.5
        t = tt(d)
        f0, f1 = (400, 1000) if n == 'slide_up' else (1000, 350)
        f = f0 * (f1 / f0) ** (t / d)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t * 20) * np.minimum(1, (d - t) * 15) * 0.25
    if n == 'fail':
        out = np.zeros(int(SR * 1.6))
        for i, (a, b, d, o) in enumerate([(55, 54, 0.35, 0), (54, 52, 0.35, 0.37), (52, 49, 0.7, 0.75)]):
            s = brass(note(a), note(b), d)
            j = int(o * SR)
            out[j:j + len(s)] += s
        return out
    if n in ('win', 'tada'):
        out = np.zeros(int(SR * 1.4))
        for i, m in enumerate([72, 76, 79, 84]):
            s = marimba(note(m), 0.8, 1.2)
            if i == 3:
                b = brass(note(m - 12), note(m - 12), 0.5)
                s[:len(b)] += b
            j = int(i * 0.09 * SR)
            n = min(len(s), len(out) - j)
            out[j:j + n] += s[:n]
        return out
    if n == 'ding':
        t = tt(1.0)
        return (np.sin(2 * np.pi * 1760 * t) + 0.4 * np.sin(2 * np.pi * 3520 * t)) * np.exp(-t * 4) * 0.25
    if n == 'sparkle':
        out = np.zeros(int(SR * 0.9))
        for i in range(8):
            s = musicbox(note(84 + [0, 4, 7, 12, 16, 12, 19, 24][i]), 0.4)
            j = int(i * 0.06 * SR)
            n = min(len(s), len(out) - j)
            out[j:j + n] += s[:n]
        return out
    if n == 'gulp':
        t = tt(0.25)
        f = 300 - 200 * t / 0.25
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.25) * 0.4
    if n == 'snore':
        t = tt(1.4)
        return lp(noise(len(t)), 400) * np.maximum(0, np.sin(np.pi * t / 1.4)) ** 2 * 0.5
    if n == 'buzz':
        t = tt(1.2)
        f = 220 + 20 * np.sin(2 * np.pi * 3 * t)
        s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR))
        return lp(s, 1500) * np.sin(np.pi * t / 1.2) * 0.08
    if n == 'drumroll':
        out = np.zeros(int(SR * 1.5))
        for i in range(36):
            s = snare()
            j = int(i * 0.04 * SR)
            n = min(len(s), len(out) - j)
            out[j:j + n] += s[:n] * (0.3 + i / 50)
        return out
    if n == 'cymbal':
        t = tt(1.4)
        return hp(noise(len(t)), 4000) * np.exp(-t * 3) * 0.35
    if n == 'zip':
        t = tt(0.25)
        f = 300 + 3000 * t / 0.25
        return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 6) * 0.08
    if n == 'magic':
        return sfx_sound('sparkle') * 1.2
    if n == 'bigblow':
        # Blender EP1 signature: a camel's HUGE birthday-candle blow (rising breath gust + lip flutter)
        t = tt(1.1)
        gust = bp(noise(len(t)), 300, 3000, 1) * np.minimum(1, t * 6) * np.exp(-np.maximum(0, t - 0.5) * 5)
        flutter = (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 34 * t))) * lp(noise(len(t)), 500) * 0.6 * np.exp(-t * 2.5)
        return (gust * 0.9 + flutter) * 0.6
    if n == 'creamsplat':
        t = tt(0.45)
        wet = lp(noise(len(t)), 1800) * np.exp(-t * 11)
        blob = np.sin(2 * np.pi * np.cumsum(220 - 120 * t) / SR) * np.exp(-t * 14) * 0.5
        return (wet + blob) * 0.75
    if n == 'sandblast':
        t = tt(0.8)
        grit = hp(noise(len(t)), 2500) * (_rng.random(len(t)) < 0.25)
        return (bp(noise(len(t)), 200, 2500, 1) * 0.7 + grit * 0.5) * np.sin(np.pi * t / 0.8) * 0.5
    if n == 'deflate':
        t = tt(1.4)
        f = 900 * np.exp(-t * 1.2) + 120
        buzz = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.15
        return (buzz + hp(noise(len(t)), 3000) * 0.25) * np.exp(-t * 1.5) * 0.6
    if n == 'hotfoot':
        t = tt(0.5)
        return (hp(noise(len(t)), 5000) * np.exp(-t * 6) * 0.3 + np.sin(2 * np.pi * np.cumsum(900 + 500 * t) / SR) * np.exp(-t * 8) * 0.3)
    if n == 'splat':
        t = tt(0.3)
        return lp(noise(len(t)), 1200) * np.exp(-t * 15) * 0.7
    if n == 'tick':
        return woodblock(1500)
    if n == 'knock':
        out = np.zeros(int(SR * 0.6))
        for i in range(3):
            s = woodblock(500) * 2
            j = int(i * 0.18 * SR)
            out[j:j + len(s)] += s
        return out
    if n == 'rumble':
        t = tt(1.0)
        return lp(noise(len(t)), 120) * np.sin(np.pi * t) * 1.2
    if n == 'bird':
        t = tt(0.25)
        f = 3200 * (1 + 0.3 * np.sin(2 * np.pi * 30 * t))
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.25) * 0.06
    if n in ('ooh', 'laugh', 'cheer', 'aww', 'giggle'):
        d = {'ooh': 1.0, 'laugh': 1.6, 'cheer': 1.6, 'aww': 1.2, 'giggle': 0.9}[n]
        t = tt(d)
        out = np.zeros(len(t))
        r = np.random.default_rng(len(n))
        for v in range(8):
            f0 = r.uniform(170, 330) * (1.4 if n == 'giggle' else 1)
            if n == 'ooh':
                f = f0 * (1 + 0.25 * np.minimum(1, t * 3))
                env = np.minimum(1, t * 8) * np.minimum(1, (d - t) * 3)
            elif n == 'aww':
                f = f0 * (1.2 - 0.3 * t / d)
                env = np.minimum(1, t * 6) * np.minimum(1, (d - t) * 3)
            elif n == 'cheer':
                f = f0 * (1.3 + 0.05 * np.sin(2 * np.pi * 7 * t + v))
                env = np.minimum(1, t * 10) * np.minimum(1, (d - t) * 2)
            else:
                f = f0 * (1 + 0.04 * np.sin(2 * np.pi * 5 * t))
                env = (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (5.5 + v * 0.3) * t + v))) * np.minimum(1, (d - t) * 3)
            ph = 2 * np.pi * np.cumsum(f) / SR
            out += (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * env
        out = bp(out, 250, 2000) * 0.05
        if n == 'cheer':
            out += hp(noise(len(t)), 2000) * np.minimum(1, t * 10) * np.minimum(1, (d - t) * 2) * 0.05
        return out
    if n == 'roar':
        # big lion ROAR: growly saw-tooth with vibrato + noise breath, swells and fades (2.2 s)
        d = 2.2
        t = tt(d)
        f = 92 + 30 * np.minimum(1, t * 2) - 18 * (t / d) + 6 * np.sin(2 * np.pi * 23 * t)
        ph = np.cumsum(f) / SR
        saw = 2 * (ph % 1.0) - 1
        env = np.minimum(1, t * 5) * np.minimum(1, (d - t) * 1.4)
        growl = (1 + 0.45 * np.sin(2 * np.pi * 31 * t))
        body = bp(saw * growl, 70, 1400) * 0.55 + bp(noise(len(t)), 200, 1800) * 0.25 * growl
        return lp(body, 2400) * env * 0.9
    if n == 'small_roar':
        t = tt(0.8)
        f = 150 + 8 * np.sin(2 * np.pi * 20 * t)
        ph = np.cumsum(f) / SR
        saw = 2 * (ph % 1.0) - 1
        env = np.minimum(1, t * 8) * np.minimum(1, (0.8 - t) * 4)
        return bp(saw, 100, 1600) * env * 0.35
    if n == 'squeak':
        # tiny "chee-chee": two quick high chirps
        out = np.zeros(int(SR * 0.42))
        for k in range(2):
            t = tt(0.14)
            f = 1900 + 900 * np.sin(np.pi * t / 0.14)
            sig = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.14) * 0.28
            j = int(k * 0.2 * SR)
            out[j:j + len(sig)] += sig[:len(out) - j]
        return out
    if n == 'slither':
        t = tt(3.0)
        env = 0.5 + 0.5 * np.sin(2 * np.pi * 2.2 * t) ** 2
        return bp(noise(len(t)), 2500, 7000) * env * np.minimum(1, t * 6) * np.minimum(1, (3.0 - t) * 4) * 0.12
    if n == 'whistle':
        # referee whistle: shrill trill (0.7 s)
        t = tt(0.7)
        f = 2900 + 140 * np.sign(np.sin(2 * np.pi * 28 * t))
        env = np.minimum(1, t * 40) * np.minimum(1, (0.7 - t) * 12)
        sig = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * bp(noise(len(t)), 2500, 4000)
        return sig * env * 0.22
    if n == 'tweet':
        t = tt(0.25)
        f = 3000 + 120 * np.sign(np.sin(2 * np.pi * 30 * t))
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t * 40) * np.minimum(1, (0.25 - t) * 20) * 0.2
    if n == 'kick':
        t = tt(0.25)
        return (np.sin(2 * np.pi * (140 - 200 * t) * t) * np.exp(-t * 22) * 0.8 + bp(noise(len(t)), 800, 3000) * np.exp(-t * 60) * 0.3)
    if n == 'hiss':
        t = tt(0.8)
        return bp(noise(len(t)), 3000, 8000) * np.minimum(1, t * 10) * np.minimum(1, (0.8 - t) * 5) * 0.2
    if n == 'crowd_scream':
        out = np.zeros(int(SR * 1.4))
        r = random.Random(5)
        for v in range(8):
            t = tt(1.2)
            f0 = r.uniform(400, 800)
            f = f0 * (1.25 - 0.2 * t) + 30 * np.sin(2 * np.pi * 9 * t + v)
            sig = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.minimum(1, t * 12) * np.minimum(1, (1.2 - t) * 3)
            j = int(r.uniform(0, 0.15) * SR)
            out[j:j + len(sig)] += sig[:len(out) - j]
        return bp(out, 300, 3000) * 0.05
    if n in ('step', 'step_heavy', 'step_soft'):
        t = tt(0.12 if n != 'step_heavy' else 0.2)
        if n == 'step_heavy':
            return lp(noise(len(t)), 300) * np.exp(-t * 30) * 0.9 + np.sin(2 * np.pi * 60 * t) * np.exp(-t * 25) * 0.35
        return bp(noise(len(t)), 300, 2200) * np.exp(-t * 45) * (0.22 if n == 'step' else 0.1)
    if n == 'bell_big':
        # big tower bell: TANNNG (low inharmonic partials, long ring, 3 s)
        t = tt(3.0)
        f = 196.0
        sig = (np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 1.2) +
               0.5 * np.sin(2 * np.pi * f * 2.4 * t) * np.exp(-t * 1.8) + 0.35 * np.sin(2 * np.pi * f * 3.0 * t) * np.exp(-t * 2.5) +
               0.25 * np.sin(2 * np.pi * f * 4.2 * t) * np.exp(-t * 4) + 0.4 * bp(noise(len(t)), 1500, 5000) * np.exp(-t * 40))
        return sig * np.exp(-t * 1.1) * (1 + 0.15 * np.sin(2 * np.pi * 3 * t)) * np.minimum(1, t * 800) * 0.32
    if n == 'bell_soft':
        # bell with a flower pad on the clapper: soft, sweet "ting"
        t = tt(1.6)
        f = 392.0
        sig = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 3)
        return lp(sig, 1800) * np.exp(-t * 2.2) * np.minimum(1, t * 60) * 0.22
    if n == 'trumpet':
        # elephant trunk trumpet: brassy rising blare with a wobble (1.1 s)
        t = tt(1.1)
        f = (300 + 420 * np.minimum(1, t * 3) - 120 * np.maximum(0, t - 0.7)) * (1 + 0.04 * np.sin(2 * np.pi * 11 * t))
        ph = 2 * np.pi * np.cumsum(f) / SR
        saw = 2 * ((ph / (2 * np.pi)) % 1) - 1
        sig = lp(saw, 2600) + 0.3 * np.sin(2 * ph)
        env = np.minimum(1, t * 18) * np.minimum(1, (1.1 - t) * 6)
        return sig * env * 0.35
    if n == 'squawk':
        # parrot squawk "RAAK!" (0.35 s)
        t = tt(0.35)
        f = 900 + 500 * np.sin(np.pi * t / 0.35) + 80 * np.sign(np.sin(2 * np.pi * 60 * t))
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = bp(2 * ((ph / (2 * np.pi)) % 1) - 1 + 0.4 * noise(len(t)), 600, 4000)
        return sig * np.minimum(1, t * 50) * np.minimum(1, (0.35 - t) * 14) * 0.3
    if n == 'horn':
        # car horn: two-tone "beep beep" (0.6 s)
        t = tt(0.6)
        gate = ((t < 0.22) | ((t > 0.3) & (t < 0.55))).astype(float)
        sig = np.sign(np.sin(2 * np.pi * 420 * t)) * 0.5 + np.sign(np.sin(2 * np.pi * 530 * t)) * 0.5
        return lp(sig, 2500) * gate * 0.14
    if n == 'train_horn':
        t = tt(1.6)
        sig = sum(np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) for f in (311, 370, 466))
        return lp(sig, 2000) * np.minimum(1, t * 10) * np.minimum(1, (1.6 - t) * 4) * 0.09
    if n == 'chug':
        t = tt(3.0)
        x = bp(noise(len(t)), 150, 1500) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3.2 * t)) ** 4)
        x += np.sin(2 * np.pi * 55 * t) * 0.3 * np.abs(np.sin(2 * np.pi * 3.2 * t))
        return x * np.minimum(1, t * 3) * np.minimum(1, (3.0 - t) * 2) * 0.35
    if n in ('bark', 'woof'):
        # small puppy "yip!" or a deeper mama "woof!"
        d = 0.22 if n == 'bark' else 0.32
        f0 = 900 if n == 'bark' else 420
        t = tt(d)
        f = f0 * (1 + 0.5 * np.exp(-t * 18)) * (1 - 0.3 * t / d)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * bp(noise(len(t)), 500, 3000)
        return sig * np.minimum(1, t * 80) * np.exp(-t * (9 if n == 'bark' else 6)) * 0.35
    if n == 'flutter':
        t = tt(0.8)
        return bp(noise(len(t)), 500, 4000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 18 * t))) * np.exp(-t * 2.5) * 0.3
    if n == 'squelch':
        t = tt(0.45)
        f = 160 + 300 * np.exp(-t * 8)
        return (lp(noise(len(t)), 600) * 0.6 + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5) * np.exp(-t * 6) * 0.45
    if n == 'squirt':
        # water-gun squirt (0.4 s)
        t = tt(0.4)
        return bp(noise(len(t)), 1500, 7000) * np.minimum(1, t * 60) * np.exp(-t * 5) * 0.35
    if n == 'crack':
        # wood cracking (tree)
        t = tt(0.9)
        clicks = (_rng.random(len(t)) < 0.01) * noise(len(t)) * 4
        return (bp(clicks, 300, 4000) * np.exp(-t * 3) + lp(noise(len(t)), 200) * np.exp(-t * 4) * 0.6) * 0.5
    if n == 'crash':
        t = tt(1.6)
        return (lp(noise(len(t)), 300) * np.exp(-t * 2.5) * 1.2 + bp(noise(len(t)), 1500, 6000) * np.exp(-t * 6) * 0.4 +
                np.sin(2 * np.pi * 50 * t) * np.exp(-t * 3) * 0.5) * 0.6
    if n == 'jingle':
        # ice cream truck tune (musicbox, 2.6 s)
        mel = [72, 76, 79, 76, 77, 74, 71, 74, 72]
        out = np.zeros(int(SR * 2.8))
        for i, m in enumerate(mel):
            x = musicbox(note(m + 12), 0.5, 1.6)
            i0 = int(i * 0.28 * SR)
            out[i0:i0 + len(x)] += x[:len(out) - i0]
        return out
    if n == 'brake':
        t = tt(0.9)
        f = 2400 + 300 * np.sin(2 * np.pi * 23 * t)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * bp(noise(len(t)), 2000, 5000)
        return x * np.minimum(1, t * 30) * np.exp(-t * 2.2) * 0.12
    if n == 'fan':
        t = tt(2.0)
        x = bp(noise(len(t)), 200, 1400) * (0.7 + 0.3 * np.sin(2 * np.pi * 18 * t))
        return x * np.minimum(1, t * 3) * np.minimum(1, (2.0 - t) * 3) * 0.25
    if n == 'firework':
        t = tt(1.8)
        up = np.sin(2 * np.pi * np.cumsum(900 + 900 * t) / SR) * (t < 0.7) * 0.1
        boom = (lp(noise(len(t)), 400) * 1.2 + bp(noise(len(t)), 2000, 7000) * 0.5) * np.exp(-np.maximum(0, t - 0.7) * 4) * (t >= 0.7)
        return (up + boom * 0.45) * 0.8
    if n == 'beep':
        t = tt(0.3)
        return np.sin(2 * np.pi * 1320 * t) * ((t < 0.12) | (t > 0.17)).astype(float) * np.exp(-t * 3) * 0.12
    if n == 'bubbles':
        out = np.zeros(int(SR * 1.2))
        r = random.Random(4)
        for k in range(14):
            f0 = r.uniform(500, 1400)
            t = tt(0.08)
            x = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 6 * t)) / SR) * np.exp(-t * 40) * 0.15
            i0 = int(r.uniform(0, 1.1) * SR)
            out[i0:i0 + len(x)] += x[:len(out) - i0]
        return out
    if n == 'slurp':
        t = tt(0.6)
        return bp(noise(len(t)), 600, 2400) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t)) * np.minimum(1, t * 10) * np.exp(-t * 3) * 0.3
    if n == 'achoo':
        # cute little sneeze "ah... ah... CHOO!" (1.1 s): two rising breaths + a bright noise burst
        out = np.zeros(int(SR * 1.1))
        for k, (st, d, f0) in enumerate(((0.0, 0.25, 520), (0.32, 0.25, 620))):
            t = tt(d)
            f = f0 * (1 + 0.5 * t / d)
            sig = (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.15 + bp(noise(len(t)), 1500, 4000) * 0.06) * np.sin(np.pi * t / d)
            j = int(st * SR)
            out[j:j + len(sig)] += sig
        t = tt(0.4)
        f = 900 * np.exp(-t * 3)
        sig = (bp(noise(len(t)), 1200, 7000) * 0.5 + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25) * np.exp(-t * 9)
        j = int(0.66 * SR)
        out[j:j + len(sig)] += sig[:len(out) - j]
        return out
    if n == 'thunder':
        # rumbling thunder with a crack at the start (3 s)
        t = tt(3.0)
        x = lp(noise(len(t)), 220) * 3.0
        env = np.exp(-t * 1.1) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.3 * t) ** 2)
        crack = hp(noise(len(t)), 1500) * np.exp(-t * 25) * 0.5
        return (x * env + crack) * 0.6
    if n == 'rain':
        # 4 s of steady rain (soft noise + random drop ticks)
        t = tt(4.0)
        x = bp(noise(len(t)), 900, 6000) * 0.12
        r = np.random.default_rng(3)
        for k in range(120):
            i0 = int(r.uniform(0, 3.9) * SR)
            d = tt(0.02)
            x[i0:i0 + len(d)] += np.sin(2 * np.pi * r.uniform(2000, 4500) * d) * np.exp(-d * 300) * 0.1
        return x * np.minimum(1, t * 3) * np.minimum(1, (4.0 - t) * 3)
    if n == 'drip':
        # water drop "plip" in a cave
        t = tt(0.3)
        f = 900 + 1400 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 18) * 0.35
    if n == 'baa':
        # goat bleat "meh-eh-eh" (0.9 s), shaky vibrato
        t = tt(0.9)
        f = (360 + 60 * np.sin(np.pi * t / 0.9)) * (1 + 0.06 * np.sign(np.sin(2 * np.pi * 11 * t)))
        ph = 2 * np.pi * np.cumsum(f) / SR
        saw = 2 * ((ph / (2 * np.pi)) % 1) - 1
        sig = bp(saw, 400, 2600) + 0.3 * np.sin(ph)
        return sig * np.minimum(1, t * 20) * np.minimum(1, (0.9 - t) * 6) * 0.3
    if n == 'screech':
        # eagle cry "KREEEE" (0.8 s)
        t = tt(0.8)
        f = 2300 - 600 * t + 120 * np.sin(2 * np.pi * 18 * t)
        sig = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * bp(noise(len(t)), 2000, 5000)
        return sig * np.minimum(1, t * 30) * np.minimum(1, (0.8 - t) * 5) * 0.16
    if n == 'echo_ooh':
        # a voice-like "hello?" hoot repeating with an echo (2.2 s)
        out = np.zeros(int(SR * 2.2))
        t = tt(0.4)
        f = 420 + 160 * np.sin(np.pi * t / 0.4)
        base = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.4) * 0.3
        for k in range(4):
            j = int(k * 0.5 * SR)
            out[j:j + len(base)] += lp(base, 2400 - k * 500) * (0.75 ** k)
        return out
    # ---------------- California kit (EP017)
    if n == 'gapwhistle':
        # breathy whistle through a tooth gap: "FWEEEE-oo" (0.7 s), slides up then down
        t = tt(0.7)
        f = 1500 + 900 * np.sin(np.pi * t / 0.7) + 30 * np.sin(2 * np.pi * 6 * t)
        tone = np.sin(2 * np.pi * np.cumsum(f) / SR)
        air = bp(noise(len(t)), 1800, 4200) * 0.35
        return (tone + air) * np.sin(np.pi * t / 0.7) ** 0.6 * 0.16
    if n == 'tune':
        # a happy whistled melody through the gap (3.2 s) - the contest winner
        notes = [76, 79, 84, 83, 79, 81, 79, 76, 74, 76, 79, 88]
        out = np.zeros(int(SR * 3.3))
        dd = 3.2 / len(notes)
        for k, m in enumerate(notes):
            t = tt(dd * 1.1)
            f = note(m) * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * t))
            sig = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.25 * bp(noise(len(t)), 2000, 4500)
            env = np.minimum(1, t * 30) * np.minimum(1, (dd * 1.1 - t) * 18)
            j = int(k * dd * SR)
            out[j:j + len(t)] += sig * env * 0.14
        return out
    if n == 'coo':
        # pigeon "coo-rrr-coo" (0.8 s)
        t = tt(0.8)
        f = 300 + 80 * np.sin(np.pi * t / 0.8) + 25 * np.sin(2 * np.pi * 22 * t) * (t > 0.3)
        sig = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
        env = np.sin(np.pi * np.clip(t / 0.35, 0, 1)) * (t < 0.35) + np.sin(np.pi * np.clip((t - 0.38) / 0.42, 0, 1)) * (t >= 0.38)
        return lp(sig, 1400) * env * 0.28
    if n == 'kree':
        # red-tailed hawk cry "KEEEE-rrr" (1.0 s)
        t = tt(1.0)
        f = 3200 - 1400 * t ** 0.7 + 200 * np.sin(2 * np.pi * 40 * t) * (t > 0.5)
        sig = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * bp(noise(len(t)), 2500, 6000)
        return sig * np.minimum(1, t * 40) * np.minimum(1, (1.0 - t) * 4) * 0.13
    if n == 'kite_call':
        # black kite whinny: fast falling trill (0.9 s)
        t = tt(0.9)
        f = 2400 - 900 * t + 300 * np.sign(np.sin(2 * np.pi * 14 * t))
        return lp(np.sin(2 * np.pi * np.cumsum(f) / SR), 4000) * np.minimum(1, t * 30) * np.minimum(1, (0.9 - t) * 5) * 0.12
    if n == 'wave':
        # ocean wave: rising roar, crash, hiss back (2.4 s)
        t = tt(2.4)
        x = bp(noise(len(t)), 200, 3000)
        env = np.minimum(1, t / 0.9) ** 2 * np.exp(-np.maximum(0, t - 0.9) * 2.2)
        crash = bp(noise(len(t)), 800, 7000) * np.exp(-np.maximum(0, t - 0.9) * 5) * (t > 0.9)
        return (x * env * 0.3 + crash * 0.22) * np.minimum(1, (2.4 - t) * 3)
    if n == 'surf':
        # 4 s of calm surf / waves washing in (ambience)
        t = tt(4.0)
        x = bp(noise(len(t)), 250, 2500) * (0.35 + 0.65 * np.sin(np.pi * t / 4.0) ** 2)
        return x * np.minimum(1, t * 2) * np.minimum(1, (4.0 - t) * 2) * 0.18
    if n == 'gulls':
        out = np.zeros(int(SR * 1.6))
        for k, (t0, f0) in enumerate(((0.0, 1500), (0.35, 1700), (0.9, 1400))):
            t = tt(0.45)
            f = f0 + 500 * np.sin(np.pi * t / 0.45)
            sig = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(6 * np.pi * np.cumsum(f) / SR)
            j = int(t0 * SR)
            out[j:j + len(t)] += lp(sig, 4000) * np.sin(np.pi * t / 0.45) * 0.08
        return out
    if n == 'foghorn':
        t = tt(2.4)
        sig = np.sign(np.sin(2 * np.pi * 98 * t)) * 0.6 + np.sin(2 * np.pi * 196 * t) * 0.4
        return lp(sig, 700) * np.minimum(1, t * 4) * np.minimum(1, (2.4 - t) * 3) * 0.22
    if n == 'skate':
        # skateboard wheels rolling on concrete (1.6 s) with little clacks
        t = tt(1.6)
        x = bp(noise(len(t)), 120, 900) * (0.8 + 0.2 * np.sin(2 * np.pi * 9 * t))
        for c in (0.3, 0.75, 1.2):
            j = int(c * SR)
            d = tt(0.03)
            x[j:j + len(d)] += np.sin(2 * np.pi * 900 * d) * np.exp(-d * 200) * 0.8
        return x * np.minimum(1, t * 8) * np.minimum(1, (1.6 - t) * 4) * 0.3
    if n == 'cablebell':
        # cable car bell "ding-ding" (0.9 s)
        out = np.zeros(int(SR * 0.95))
        for k in range(2):
            t = tt(0.55)
            sig = np.sin(2 * np.pi * 1320 * t) + 0.6 * np.sin(2 * np.pi * 2770 * t) + 0.3 * np.sin(2 * np.pi * 4150 * t)
            j = int(k * 0.28 * SR)
            out[j:j + len(t)] += sig * np.exp(-t * 7) * 0.11
        return out
    if n == 'clang':
        # cable rattling in its slot under the street (2.5 s)
        t = tt(2.5)
        x = bp(noise(len(t)), 300, 1800) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 2.0 * t)))
        return x * np.minimum(1, t * 3) * np.minimum(1, (2.5 - t) * 3) * 0.14
    if n == 'traffic':
        # passing traffic hum (3 s)
        t = tt(3.0)
        x = lp(noise(len(t)), 500) * (0.4 + 0.6 * np.sin(np.pi * t / 3.0))
        return x * 0.5 + np.sin(2 * np.pi * 70 * t) * 0.04 * np.sin(np.pi * t / 3.0)
    if n == 'burner':
        # hot-air balloon burner "FWOOOSH" (1.2 s)
        t = tt(1.2)
        x = bp(noise(len(t)), 150, 2200) * np.minimum(1, t * 10) * np.minimum(1, (1.2 - t) * 3)
        return x * 0.45
    if n == 'crickets':
        t = tt(3.0)
        chirp = (np.sin(2 * np.pi * 4.5 * t) > 0.6).astype(float)
        return np.sin(2 * np.pi * 4300 * t) * chirp * 0.035 * np.minimum(1, t * 2) * np.minimum(1, (3.0 - t) * 2)
    if n == 'wind':
        t = tt(3.0)
        x = bp(noise(len(t)), 300, 1400) * (0.4 + 0.6 * np.sin(np.pi * t / 3.0) ** 2)
        return x * 0.25
    if n == 'peck':
        t = tt(0.12)
        return np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 80) * 0.3
    if n == 'chomp':
        out = np.zeros(int(SR * 0.4))
        for k in range(2):
            t = tt(0.12)
            j = int(k * 0.2 * SR)
            out[j:j + len(t)] += bp(noise(len(t)), 600, 3000) * np.exp(-t * 40) * 0.6
        return out
    if n == 'ouch':
        # cartoon "OW!" yelp (0.5 s)
        t = tt(0.5)
        f = 520 + 300 * np.exp(-t * 8)
        sig = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + np.sin(2 * np.pi * np.cumsum(f) / SR)
        return lp(sig, 2400) * np.minimum(1, t * 50) * np.exp(-t * 4) * 0.14
    # ---------------- ship kit (EP018)
    if n == 'shiphorn':
        t = tt(2.2)
        sig = sum(np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) for f in (110, 138.6))
        return lp(sig, 900) * np.minimum(1, t * 6) * np.minimum(1, (2.2 - t) * 3) * 0.16
    if n == 'arrr':
        # Halfbeard's tiny squeaky 'ARRR!' - meant to be scary, sounds like a squeaky toy (0.7 s)
        t = tt(0.7)
        f = 900 + 250 * np.sin(np.pi * t / 0.7) + 120 * np.sign(np.sin(2 * np.pi * 34 * t))
        sig = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR))
        return lp(sig, 4000) * np.minimum(1, t * 30) * np.minimum(1, (0.7 - t) * 6) * 0.13
    if n == 'dolphin':
        out = np.zeros(int(SR * 1.0))
        for k in range(3):
            t = tt(0.22)
            f = 2600 + 1800 * np.sin(np.pi * t / 0.22)
            j = int(k * 0.28 * SR)
            out[j:j + len(t)] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.22) * 0.1
        return out
    if n == 'spout':
        t = tt(1.6)
        return bp(noise(len(t)), 300, 3000) * np.minimum(1, t * 8) * np.exp(-np.maximum(0, t - 0.3) * 2.2) * 0.5
    if n == 'shipbell':
        out = np.zeros(int(SR * 1.6))
        for k in range(2):
            t = tt(1.2)
            sig = np.sin(2 * np.pi * 880 * t) + 0.5 * np.sin(2 * np.pi * 2210 * t) + 0.25 * np.sin(2 * np.pi * 3470 * t)
            j = int(k * 0.35 * SR)
            out[j:j + len(t)] += sig * np.exp(-t * 4) * 0.12
        return out
    if n == 'chain':
        t = tt(1.8)
        x = np.zeros(len(t))
        r = np.random.default_rng(7)
        for k in range(30):
            j = int(r.uniform(0, 1.75) * SR)
            d = tt(0.04)
            x[j:j + len(d)] += np.sin(2 * np.pi * r.uniform(1800, 3200) * d) * np.exp(-d * 120) * 0.3
        return x
    if n == 'flap':
        t = tt(0.6)
        return bp(noise(len(t)), 150, 900) * (np.abs(np.sin(2 * np.pi * 9 * t)) ** 2) * np.minimum(1, (0.6 - t) * 5) * 0.5
    if n == 'stormwind':
        t = tt(4.0)
        x = bp(noise(len(t)), 200, 1200) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.5 * t) ** 2)
        x += np.sin(2 * np.pi * np.cumsum(500 + 200 * np.sin(2 * np.pi * 0.7 * t)) / SR) * 0.05
        return x * np.minimum(1, t * 2) * np.minimum(1, (4.0 - t) * 2) * 0.35
    if n == 'knit':
        out = np.zeros(int(SR * 1.2))
        for k in range(8):
            t = tt(0.05)
            j = int(k * 0.14 * SR)
            out[j:j + len(t)] += np.sin(2 * np.pi * 3000 * t) * np.exp(-t * 150) * 0.15
        return out
    if n == 'sizzle':
        t = tt(1.0)
        return bp(noise(len(t)), 3000, 9000) * np.exp(-t * 3) * 0.15
    # ---- EP019 tiny garden
    if n == 'zwip':
        # shrinking magic: fast falling-pitch zip with sparkle
        t = tt(0.45)
        f = 2400 * np.exp(-t * 5) + 300
        s_ = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) * 0.4
        return s_ + hp(noise(len(t)), 6000) * np.exp(-t * 8) * 0.08
    if n == 'grow_up':
        t = tt(1.6)
        f = 200 * np.exp(t * 1.6)
        s_ = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) * 0.15
        return s_ * np.minimum(1, t * 4) * np.minimum(1, (1.6 - t) * 3) + hp(noise(len(t)), 5000) * 0.06 * t
    if n == 'sploosh':
        # giant water drop hitting the ground
        t = tt(1.4)
        low = np.sin(2 * np.pi * np.cumsum(120 * np.exp(-t * 3) + 40) / SR) * np.exp(-t * 4) * 0.42
        return low + bp(noise(len(t)), 300, 5000) * (np.exp(-t * 3.5)) * 0.36
    if n == 'croak':
        t = tt(0.7)
        f = 95 + 25 * np.sin(2 * np.pi * 3 * t)
        ph = 2 * np.pi * np.cumsum(f) / SR
        s_ = np.sign(np.sin(ph)) * 0.5 + np.sin(2 * ph) * 0.3
        s_ = lp(s_, 900) * (0.6 + 0.4 * (np.sin(2 * np.pi * 22 * t) > 0))
        return s_ * np.minimum(1, t * 30) * np.minimum(1, (0.7 - t) * 8) * 0.6
    if n == 'thwip':
        t = tt(0.25)
        f = 300 + 2600 * t / 0.25
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6) * 0.35 + bp(noise(len(t)), 2000, 6000) * np.exp(-t * 20) * 0.2
    if n == 'march':
        # tiny ant feet marching (many quick light ticks), 2 s
        out = np.zeros(int(SR * 2.0))
        for k in range(32):
            t = tt(0.03)
            j = int(k * 0.0625 * SR)
            out[j:j + len(t)] += np.sin(2 * np.pi * (2600 + 400 * (k % 2)) * t) * np.exp(-t * 200) * 0.18
        return out
    if n == 'turbo':
        # snail turbo: engine rev up + zoom
        t = tt(1.4)
        f = 60 + 260 * (t / 1.4) ** 1.5
        ph = 2 * np.pi * np.cumsum(f) / SR
        s_ = lp(np.sign(np.sin(ph)), 1500) * 0.35 + bp(noise(len(t)), 800, 4000) * 0.15 * (t / 1.4)
        return s_ * np.minimum(1, t * 6) * np.minimum(1, (1.4 - t) * 6)
    if n == 'eek':
        t = tt(0.22)
        f = 3200 + 900 * np.sin(2 * np.pi * 14 * t)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t * 80) * np.exp(-t * 9) * 0.25
    if n == 'honk':
        # snail taxi horn: beep-beep
        out = np.zeros(int(SR * 0.55))
        for j0 in (0.0, 0.28):
            t = tt(0.2)
            j = int(j0 * SR)
            out[j:j + len(t)] += lp(np.sign(np.sin(2 * np.pi * 440 * t)) + np.sign(np.sin(2 * np.pi * 554 * t)), 2500) * 0.18 * np.minimum(1, (0.2 - t) * 40)
        return out
    if n == 'hup':
        # tiny effort grunt-squeak when Tiki lifts something
        t = tt(0.25)
        f = 700 + 500 * np.sin(np.pi * t / 0.25)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.25) * 0.3
    if n == 'beat':
        # one bar of boom-bap from Hopz's headphones (2 s)
        out = np.zeros(int(SR * 2.0))
        b = 0.5
        for k in range(4):
            j = int(k * b * SR)
            if k in (0, 2):
                x = kick(1.1)
                out[j:j + len(x)] += x * 0.9
            if k in (1, 3):
                x = snare()
                out[j:j + len(x)] += x * 0.8
            x = hat()
            jj = int((k * b + 0.3) * SR)
            out[jj:jj + len(x)] += x * 0.5
        return out
    if n == 'buzz_big':
        t = tt(1.5)
        f = 160 + 10 * np.sin(2 * np.pi * 7 * t)
        ph = 2 * np.pi * np.cumsum(f) / SR
        return lp(np.sign(np.sin(ph)), 1200) * np.minimum(1, t * 5) * np.minimum(1, (1.5 - t) * 5) * 0.2
    if n == 'stretch':
        # rubbery stretch (tulip bending)
        t = tt(0.8)
        f = 260 - 140 * t / 0.8
        return np.sin(2 * np.pi * np.cumsum(f + 20 * np.sin(2 * np.pi * 30 * t)) / SR) * np.minimum(1, t * 10) * np.exp(-t * 2) * 0.3
    if n == 'twang':
        t = tt(0.9)
        f = 180 * (1 + 0.3 * np.exp(-t * 6) * np.sin(2 * np.pi * 12 * t))
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) * 0.45
    if n == 'tiny_cheer':
        # many tiny voices cheering (high pitched crowd)
        t = tt(1.4)
        x = bp(noise(len(t)), 1800, 6000) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t) ** 2)
        for f0 in (1500, 1800, 2100, 2500):
            x += np.sin(2 * np.pi * np.cumsum(f0 + 200 * np.sin(2 * np.pi * (3 + f0 / 1000) * t)) / SR) * 0.06
        return x * np.minimum(1, t * 5) * np.minimum(1, (1.4 - t) * 3) * 0.4
    if n == 'cuckoo':
        # EP020 signature: the 'FOUND YOU!' cuckoo call (two hooting pipe notes, high -> low, twice)
        out = np.zeros(int(1.25 * SR))
        for k, (f, st) in enumerate([(784, 0.0), (659, 0.2), (784, 0.62), (659, 0.82)]):
            d = 0.17 if k % 2 == 0 else 0.3
            t = tt(d)
            fm = f * (1 - 0.03 * t / d)
            ph = 2 * np.pi * np.cumsum(fm) / SR
            x = (np.sin(ph) + 0.12 * np.sin(2 * ph) + 0.04 * bp(noise(len(t)), 900, 2600, 1)) * np.minimum(1, t * 60) * np.minimum(1, (d - t) * 25)
            i = int(st * SR)
            out[i:i + len(x)] += x * 0.42
        return out
    if n == 'bloop':
        # head pops up out of something (rising bubbly pop)
        t = tt(0.35)
        f = 220 + 700 * (t / 0.35) ** 1.5
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t * 80) * np.exp(-t * 7) * 0.45
    if n == 'stair':
        # hollow wooden stair step (clunk + small creak)
        t = tt(0.3)
        x = np.sin(2 * np.pi * np.cumsum(140 * (1 + 0.6 * np.exp(-t * 40))) / SR) * np.exp(-t * 18) * 0.55
        x += bp(noise(len(t)), 600, 1800, 1) * np.exp(-t * 30) * 0.25
        x += np.sin(2 * np.pi * np.cumsum(520 + 90 * np.sin(2 * np.pi * 23 * t)) / SR) * np.exp(-((t - 0.12) * 18) ** 2) * 0.08
        return x
    if n == 'count':
        # soft counting chime (seeker counts)
        t = tt(0.5)
        return (np.sin(2 * np.pi * 1046 * t) + 0.3 * np.sin(2 * np.pi * 2093 * t)) * np.exp(-t * 7) * 0.25
    if n in ('dundun', 'dunhum'):
        # EP022 signature: the scary 'dun-dun... dun-dun' (low strings, getting faster) / the same tune HUMMED by Bruno
        out = np.zeros(int(2.6 * SR))
        hits = [0.0, 0.55, 1.2, 1.55, 1.9, 2.1, 2.3]
        for k, st in enumerate(hits):
            f = note(40 if k % 2 == 0 else 41) if n == 'dundun' else note(52 if k % 2 == 0 else 53)
            d = 0.42 if k < 2 else 0.2
            t = tt(d)
            if n == 'dundun':
                ph = 2 * np.pi * f * t
                x = lp(2 * ((ph / (2 * np.pi)) % 1) - 1, 900) + 0.6 * np.sin(ph * 0.5)
                x *= np.minimum(1, t * 25) * np.exp(-t * 3)
                x *= 0.55
            else:
                fr = f * (1 + 0.01 * np.sin(2 * np.pi * 5 * t))
                ph = 2 * np.pi * np.cumsum(fr) / SR
                x = (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * np.minimum(1, t * 20) * np.minimum(1, (d - t) * 15) * 0.35
                x = lp(x, 1500)
            i = int(st * SR)
            out[i:i + len(x)] += x
        return out
    if n == 'squeegee':
        # EP024 signature: the window cleaner's rubber squeegee - squeak squeak across the glass
        out = np.zeros(int(0.7 * SR))
        for k, st in enumerate((0.0, 0.3)):
            t = tt(0.24)
            f = 1300 + 500 * np.sin(np.pi * t / 0.24) + 80 * np.sin(2 * np.pi * 38 * t)
            x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR)
            x = lp(x, 4000) * np.sin(np.pi * t / 0.24) * 0.13
            i = int(st * SR)
            out[i:i + len(x)] += x
        return out
    if n == 'stripezip':
        # EP027 signature: the stripes peel off and zip away - fast zipper rip + rising slide-whistle + springy boings
        out = np.zeros(int(1.4 * SR))
        t = tt(0.35)
        x = hp(noise(len(t)), 2500) * (0.5 + 0.5 * (np.sin(2 * np.pi * 60 * t) > 0)) * np.minimum(1, t * 40) * 0.35
        out[:len(x)] += x
        t = tt(0.6)
        f = 500 + 1600 * (t / 0.6) ** 1.5
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.6) * 0.3
        i = int(0.3 * SR)
        out[i:i + len(x)] += x
        for k in range(3):
            t = tt(0.25)
            f = 300 * (1 + 0.4 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 8)) + 80 * k
            x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10) * 0.25
            i = int((0.75 + 0.18 * k) * SR)
            out[i:i + len(x)] += x[:len(out) - i]
        return out / max(1e-6, np.abs(out).max()) * 0.5
    if n == 'goosehonk':
        # EP028 signature: Captain Honk's big goose HONK-HONK (nasal, brassy, with a little crack at the end)
        out = np.zeros(int(0.9 * SR))
        for k, st in enumerate((0.0, 0.34)):
            t = tt(0.26)
            f = (330 if k == 0 else 300) * (1 + 0.08 * np.sin(np.pi * t / 0.26)) * (1 - 0.06 * (t / 0.26) ** 3)
            ph = 2 * np.pi * np.cumsum(f) / SR
            x = 0.6 * np.sign(np.sin(ph)) + 0.4 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)
            x = bp(x, 400, 2600) * np.sin(np.pi * t / 0.26) ** 0.5
            i = int(st * SR)
            out[i:i + len(x)] += x[:len(out) - i]
        return out / max(1e-6, np.abs(out).max()) * 0.5
    if n == 'peep':
        # Pip's tiny peep (the little copy of the honk)
        t = tt(0.16)
        f = 2300 + 600 * np.sin(np.pi * t / 0.16)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.16) * 0.22
    if n == 'eggcrack':
        # egg shell cracking: three dry little cracks
        out = np.zeros(int(0.5 * SR))
        for k in range(3):
            t = tt(0.05)
            x = hp(noise(len(t)), 2500) * np.exp(-t * 90) * (0.4 - 0.08 * k)
            i = int(k * 0.12 * SR)
            out[i:i + len(x)] += x
        return out
    if n == 'wingwhoosh':
        # big wing flap gust (low whoosh + feather rustle)
        t = tt(0.5)
        x = lp(noise(len(t)), 700) * np.sin(np.pi * t / 0.5) ** 2 * 0.5 + bp(noise(len(t)), 3000, 8000) * np.sin(np.pi * t / 0.5) * 0.08
        return x
    if n == 'dirtburst':
        # 3D-003 signature: the mole bursting out of the ground - deep thud + crumbly dirt spray + a little 'pomf'
        t = tt(0.8)
        x = np.sin(2 * np.pi * np.cumsum(70 + 80 * np.exp(-t * 14)) / SR) * np.exp(-t * 7) * 0.8
        x += bp(noise(len(t)), 300, 2500) * np.exp(-t * 4) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 23 * t))) * 0.45
        x += np.sin(2 * np.pi * 520 * t) * np.exp(-t * 30) * 0.2
        return x * 0.55
    if n == 'dizzy':
        # cartoon dizzy: little birds tweeting in a circle
        out = np.zeros(int(1.3 * SR))
        for k in range(6):
            t = tt(0.12)
            f = 2600 + 500 * np.sin(np.pi * t / 0.12) + 300 * (k % 2)
            x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.12)
            i = int(k * 0.2 * SR)
            out[i:i + len(x)] += x * (0.6 + 0.4 * math.sin(k * 1.3))
        return out * 0.18
    if n == 'drain':
        # bath water gurgling down a hole
        t = tt(1.6)
        x = np.zeros(len(t))
        for k in range(14):
            st = int((0.05 + k * 0.1 + 0.03 * math.sin(k * 7)) * SR)
            tb = tt(0.09)
            fb = (300 + 250 * (k % 3)) * (1 + 1.5 * tb / 0.09)
            b_ = np.sin(2 * np.pi * np.cumsum(fb) / SR) * np.exp(-tb * 30)
            x[st:st + len(b_)] += b_[:max(0, min(len(b_), len(x) - st))]
        x += lp(noise(len(t)), 500) * np.sin(np.pi * t / 1.6) * 0.3
        return x * 0.35
    if n == 'dig':
        # fast digging: 6 quick dirt scrapes
        out = np.zeros(int(0.9 * SR))
        for k in range(6):
            x = dig_scrape(1.0) * 2.2
            i = int(k * 0.14 * SR)
            out[i:i + len(x)] += x
        return out * 0.7
    if n == 'snicker':
        # sly fox snicker 'heh-heh-heh'
        out = np.zeros(int(0.8 * SR))
        for k in range(4):
            t = tt(0.1)
            x = bp(noise(len(t)), 700, 2400) * np.sin(np.pi * t / 0.1) * 0.8 + np.sin(2 * np.pi * 260 * t) * np.sin(np.pi * t / 0.1) * 0.3
            i = int(k * 0.16 * SR)
            out[i:i + len(x)] += x
        return out * 0.35
    if n == 'clink':
        t = tt(0.6)
        return (np.sin(2 * np.pi * 2900 * t) + 0.6 * np.sin(2 * np.pi * 4100 * t)) * np.exp(-t * 9) * 0.22
    if n == 'sip':
        t = tt(0.5)
        return bp(noise(len(t)), 1500, 6000) * np.sin(np.pi * t / 0.5) ** 2 * 0.25
    if n == 'brrr':
        # 3D-004 signature: teeth chattering in the cold (fast clicks) + a shivery 'brrr' lip buzz
        t = tt(1.1)
        clicks = (np.sin(2 * np.pi * 16 * t) > 0.85) * bp(noise(len(t)), 1800, 6000) * 1.4
        f = 140 * (1 + 0.08 * np.sin(2 * np.pi * 30 * t))
        buzz = lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 1200) * 0.25 * (0.5 + 0.5 * np.sin(2 * np.pi * 30 * t))
        return (clicks + buzz) * np.sin(np.pi * t / 1.1) ** 0.6 * 0.2
    if n == 'camelgroan':
        # a big goofy camel 'hrrrooouh' (low wobbly grumble going up then down)
        t = tt(1.0)
        f = 95 + 70 * np.sin(np.pi * t / 1.0) ** 1.5
        ph = 2 * np.pi * np.cumsum(f * (1 + 0.04 * np.sin(2 * np.pi * 26 * t))) / SR
        x = np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.4 * np.sin(3 * ph) + 0.25 * np.sin(5 * ph)
        x = bp(x, 90, 1600) * (1 + 0.5 * np.sin(2 * np.pi * 24 * t))
        return np.tanh(x * 1.5) * np.sin(np.pi * t / 1.0) ** 0.5 * 0.35
    if n == 'pengpeep':
        # little penguin bray: two bright honky 'eh-eh!'
        out = np.zeros(int(0.5 * SR))
        for st, f0 in ((0.0, 900), (0.2, 1100)):
            t = tt(0.16)
            f = f0 * (1 + 0.15 * np.sin(np.pi * t / 0.16))
            ph = 2 * np.pi * np.cumsum(f) / SR
            x = bp(np.sign(np.sin(ph)) * 0.5 + np.sin(2 * ph), 600, 4000) * np.sin(np.pi * t / 0.16)
            i = int(st * SR)
            out[i:i + len(x)] += x
        return out * 0.3
    if n == 'engine':
        # truck engine idling/driving away (2.5 s low diesel putter)
        t = tt(2.5)
        f = 38 + 6 * np.sin(2 * np.pi * 0.4 * t)
        put = np.sin(2 * np.pi * np.cumsum(f) / SR)
        x = lp(np.sign(put) * 0.6 + noise(len(t)) * 0.3, 500) * (0.6 + 0.4 * np.sin(2 * np.pi * f * t / 2))
        return x * np.minimum(1, t * 3) * np.minimum(1, (2.5 - t) * 2) * 0.35
    if n == 'freeze':
        # instant freeze: crackling ice crystals spreading + glassy shimmer
        t = tt(0.9)
        cr = (_rng.random(len(t)) < 0.03 * (1 - t / 0.9)) * noise(len(t)) * 3
        sh = sum(np.sin(2 * np.pi * f * t) for f in (2100, 2650, 3170)) * np.exp(-t * 3) * 0.15
        return (bp(cr, 2000, 9000) + sh) * 0.15
    if n == 'thaw':
        # melting: steam hiss + drips
        t = tt(1.4)
        hs = bp(noise(len(t)), 3000, 9000) * np.exp(-t * 2) * 0.35
        dr = np.zeros(len(t))
        for k in range(5):
            i = int((0.2 + 0.24 * k) * SR)
            tt_ = tt(0.08)
            dr[i:i + len(tt_)] += np.sin(2 * np.pi * (1200 - 4000 * tt_) * tt_) * np.exp(-tt_ * 50)
        return hs + dr * 0.3
    if n == 'bellyslide':
        # sliding on the belly over ice/snow: smooth shhhh with a squeak
        t = tt(1.2)
        x = bp(noise(len(t)), 1500, 7000) * 0.4 + np.sin(2 * np.pi * (1400 + 300 * np.sin(6 * t)) * t) * 0.05
        return x * np.sin(np.pi * t / 1.2) * 0.5
    if n == 'whee':
        # sliding down a long slide: rising-falling slide whistle + rumble
        t = tt(1.6)
        f = 700 + 500 * np.sin(np.pi * t / 1.6)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + lp(noise(len(t)), 300) * 0.3
        return x * np.sin(np.pi * t / 1.6) * 0.3
    if n == 'monkeycall':
        # 3D-002 signature: monkey 'ook-ook-AAH!' (three hoots, the last one high)
        out = np.zeros(int(0.85 * SR))
        for k, (st, f0, d) in enumerate(((0.0, 380, 0.13), (0.18, 420, 0.13), (0.38, 640, 0.36))):
            t = tt(d)
            f = f0 * (1 + 0.35 * np.sin(np.pi * t / d)) * (1 + 0.03 * np.sin(2 * np.pi * 28 * t))
            ph = 2 * np.pi * np.cumsum(f) / SR
            x = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * np.sin(np.pi * t / d) ** 0.7
            i = int(st * SR)
            out[i:i + len(x)] += lp(x, 3000)
        return out / max(1e-6, np.abs(out).max()) * 0.42
    if n == 'gasp':
        # shocked gasp: sharp inhaled 'HUH!'
        t = tt(0.35)
        x = bp(noise(len(t)), 900, 3500) * np.exp(-t * 9) * np.minimum(1, t * 120)
        x += np.sin(2 * np.pi * np.cumsum(700 + 500 * t) / SR) * np.exp(-t * 12) * 0.3
        return x * 0.4
    if n == 'grumble':
        # angry 'grrr-mmph' grumble
        t = tt(0.7)
        f = 130 + 20 * np.sin(2 * np.pi * 3 * t)
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = np.sign(np.sin(ph)) * (0.6 + 0.4 * np.sin(2 * np.pi * 26 * t))
        return lp(x, 900) * np.sin(np.pi * t / 0.7) ** 0.6 * 0.25
    if n == 'hmm':
        # thinking 'hmmm?' (hummed, rising at the end)
        t = tt(0.9)
        f = 200 + 60 * np.maximum(0, t - 0.6) / 0.3
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)
        return lp(x, 1200) * np.minimum(1, t * 10) * np.minimum(1, (0.9 - t) * 6) * 0.2
    if n == 'toucan':
        # toucan croak: wooden 'grek-grek'
        out = np.zeros(int(0.5 * SR))
        for st in (0.0, 0.22):
            t = tt(0.16)
            f = 520 * (1 - 0.2 * t / 0.16)
            x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 70 * t)))
            x = bp(x, 400, 2600) * np.sin(np.pi * t / 0.16)
            i = int(st * SR)
            out[i:i + len(x)] += x
        return out * 0.3
    if n == 'munch':
        # loud happy crunchy munching, 4 bites
        out = np.zeros(int(SR * 0.9))
        for k in range(4):
            t = tt(0.14)
            j = int(k * 0.21 * SR)
            out[j:j + len(t)] += (bp(noise(len(t)), 500, 2500) * 0.7 + np.sin(2 * np.pi * 160 * t) * 0.3) * np.exp(-t * 30)
        return out * 0.55
    if n == 'vinesnap':
        # a vine/twig snapping: sharp crack + fibrous rip
        t = tt(0.45)
        x = bp(noise(len(t)), 1500, 7000) * np.exp(-t * 40) * 1.2
        x += bp(noise(len(t)), 400, 2000) * np.exp(-t * 7) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 45 * t))) * 0.4
        return x * 0.25
    if n == 'leafburst':
        # diving into a leaf pile: whump + big crunchy leaf scatter
        t = tt(0.9)
        x = np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 3)) / SR) * np.exp(-t * 10) * 0.6
        x += bp(noise(len(t)), 1500, 8000) * np.exp(-t * 3.5) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 37 * t))) * 0.35
        return x * 0.6
    if n == 'slowmo':
        # deep 'slooow-motion' wobble (pitch falling)
        t = tt(1.0)
        f = 160 - 90 * t
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.7 + 0.3 * np.sin(2 * np.pi * 4 * t))
        return lp(x, 800) * np.sin(np.pi * t) * 0.35
    if n == 'ribbit':
        # 3D pilot signature: a frog's double RIB-BIT (buzzy croak with a pitch bump)
        out = np.zeros(int(0.5 * SR))
        for k, st in enumerate((0.0, 0.2)):
            t = tt(0.13)
            f = (190 if k == 0 else 240) * (1 + 0.25 * np.sin(np.pi * t / 0.13))
            ph = 2 * np.pi * np.cumsum(f) / SR
            x = np.sign(np.sin(ph)) * (0.6 + 0.4 * np.sin(2 * np.pi * 34 * t))
            x = bp(x, 300, 2400) * np.sin(np.pi * t / 0.13) ** 0.6
            i = int(st * SR)
            out[i:i + len(x)] += x
        return out / max(1e-6, np.abs(out).max()) * 0.55
    if n == 'yawn':
        # a big sleepy yawn (breathy, falling)
        t = tt(1.3)
        f = 420 - 220 * (t / 1.3)
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = (0.4 * np.sin(ph) + 0.6 * bp(noise(len(t)), 300, 1800)) * np.sin(np.pi * t / 1.3) ** 0.7
        return lp(x, 2500) * 0.35
    if n == 'shh':
        t = tt(0.8)
        return hp(noise(len(t)), 2500) * np.sin(np.pi * t / 0.8) ** 0.5 * 0.25
    if n == 'ropecreak':
        out = np.zeros(int(0.6 * SR))
        for k in range(3):
            t = tt(0.12)
            f = 320 + 80 * k
            x = np.sign(np.sin(2 * np.pi * f * t)) * np.exp(-t * 18) * bp(noise(len(t)), 200, 1500)
            i = int(k * 0.16 * SR)
            out[i:i + len(x)] += x * 0.6
        return out * 0.5
    if n == 'netswish':
        # butterfly net swoosh + soft catch
        t = tt(0.45)
        x = bp(noise(len(t)), 800, 4000) * np.sin(np.pi * t / 0.45) ** 2 * 0.35
        x += np.sin(2 * np.pi * 220 * t) * np.exp(-((t - 0.38) * 40) ** 2) * 0.2
        return x
    if n == 'gluesplat':
        # gooey glue squish
        t = tt(0.4)
        f = 200 - 120 * t
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * 0.3 + lp(noise(len(t)), 900) * np.exp(-t * 12) * 0.25
        return x
    if n == 'liftding':
        # EP026 signature: the party lift arrives - two-tone ding-dong + doors sliding open
        out = np.zeros(int(1.3 * SR))
        for k, fq in enumerate((1318.5, 1046.5)):
            x = bell(fq, 0.7) * 0.8
            i = int(k * 0.28 * SR)
            out[i:i + len(x)] += x[:len(out) - i]
        t = tt(0.6)
        x = bp(noise(len(t)), 300, 1600) * np.sin(np.pi * t / 0.6) * 0.18
        i = int(0.6 * SR)
        out[i:i + len(x)] += x[:len(out) - i]
        return out
    if n == 'partyhorn':
        # party blower: buzzy kazoo-like toot that unrolls (pitch slides up a little)
        t = tt(0.7)
        f = 420 + 60 * np.minimum(1, t * 4)
        x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 2) / SR)
        x = bp(x, 400, 3000) * np.minimum(1, t * 30) * np.minimum(1, (0.7 - t) * 10) * 0.35
        return x
    if n == 'powerdown':
        # lights out: electric hum dropping in pitch + click
        t = tt(1.2)
        f = 120 * np.exp(-t * 1.6) + 30
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + 0.2 * np.sign(np.sin(2 * np.pi * np.cumsum(f * 2) / SR))
        x = lp(x, 900) * np.exp(-t * 1.2) * 0.5
        c = hp(noise(int(0.02 * SR)), 2000) * 0.5
        x[:len(c)] += c
        return x / max(1e-6, np.abs(x).max()) * 0.5
    if n == 'camflash':
        # photo booth camera: shutter click + flash whine
        t = tt(0.5)
        x = hp(noise(len(t)), 3000) * np.exp(-t * 60) * 0.5
        x += np.sin(2 * np.pi * (2000 + 3000 * t) * t) * np.exp(-t * 8) * 0.08
        return x / max(1e-6, np.abs(x).max()) * 0.4
    if n == 'clawwhirr':
        # claw machine motor whirr
        t = tt(1.0)
        x = np.sign(np.sin(2 * np.pi * 180 * t)) * 0.12 + bp(noise(len(t)), 600, 1400) * 0.08
        return lp(x, 1500) * np.sin(np.pi * t) * 2.5
    if n == 'confetti':
        # confetti popper: pop + paper flutter
        t = tt(0.8)
        x = np.sin(2 * np.pi * 180 * t) * np.exp(-t * 40) * 0.6
        x += bp(noise(len(t)), 2000, 7000) * np.exp(-t * 4) * 0.18
        return x
    if n == 'sleighbells':
        # EP025: Santa's flying ship - a shake of sleigh bells (1.6 s, rhythmic jingle-jingle)
        out = np.zeros(int(1.7 * SR))
        for k in range(12):
            x = sleighbells(1.4 if k % 4 == 0 else 0.9) * 2.0
            i = int((k * 0.125 + (0.03 if k % 2 else 0.0)) * SR)
            out[i:i + len(x)] += x[:len(out) - i]
        return out * np.linspace(1.0, 0.5, len(out))
    if n == 'beardpull':
        # EP025 signature: Santa pulls something out of his beard - fluffy rummage, then a cartoon POP + a little sparkle
        out = np.zeros(int(1.0 * SR))
        t = tt(0.45)
        x = bp(noise(len(t)), 600, 3000) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)) * np.minimum(1, t * 10) * 0.18
        out[:len(x)] += x
        t = tt(0.25)
        f = 300 + 900 * t / 0.25
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * 0.5
        i = int(0.45 * SR)
        out[i:i + len(x)] += x
        for k, fq in enumerate((1760, 2350, 2790)):
            x = bell(fq, 0.35) * 0.7
            i = int((0.58 + k * 0.06) * SR)
            out[i:i + len(x)] += x[:len(out) - i]
        return out
    if n == 'bellyjiggle':
        # EP025: Santa's round belly bounces when he laughs - three soft low wobbly boings
        out = np.zeros(int(1.0 * SR))
        for k in range(3):
            t = tt(0.3)
            f = (150 - k * 12) * (1 + 0.25 * np.sin(2 * np.pi * 12 * t) * np.exp(-t * 6))
            x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * 0.45
            i = int(k * 0.24 * SR)
            out[i:i + len(x)] += x
        return out
    if n == 'snowcrunch':
        # EP025: deep snow - soft crunchy footstep / landing
        t = tt(0.22)
        return (bp(noise(len(t)), 900, 5000) * (0.5 + 0.5 * (np.sin(2 * np.pi * 70 * t) > 0)) * np.exp(-t * 16)) * 0.3
    if n == 'snowfall':
        # EP025: a big lump of snow sliding off and landing - fwump
        t = tt(0.7)
        x = bp(noise(len(t)), 200, 2000) * np.exp(-t * 7) * 0.5
        x += np.sin(2 * np.pi * 70 * t) * np.exp(-t * 10) * 0.3
        return x
    if n == 'icecreak':
        # EP025: ice creaking under a heavy foot (low groan + crackles)
        t = tt(1.0)
        f = 90 + 30 * np.sin(2 * np.pi * 1.5 * t)
        x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.2 * np.sin(np.pi * t)
        x = lp(x, 700)
        rng = np.random.default_rng(3)
        for k in range(6):
            i = int(rng.uniform(0.1, 0.9) * SR)
            c = hp(noise(int(0.03 * SR)), 2500) * 0.4
            x[i:i + len(c)] += c[:len(x) - i]
        return x / max(1e-6, np.abs(x).max()) * 0.45
    if n == 'fearpuff':
        # Bongo's hair puffs up with fear: quick 'fwoomp' + tiny wobble boing
        t = tt(0.5)
        x = bp(noise(len(t)), 300, 2200) * np.exp(-t * 9) * 0.45
        f = 260 * (1 + 0.3 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 5))
        x += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6) * 0.22
        return x
    if n == 'knees':
        # knees knocking: fast double knocks
        out = np.zeros(int(0.8 * SR))
        for k in range(6):
            t = tt(0.05)
            x = np.sin(2 * np.pi * (520 + 60 * (k % 2)) * t) * np.exp(-t * 90) * 0.35
            i = int(k * 0.11 * SR)
            out[i:i + len(x)] += x
        return out
    if n == 'choochoo':
        # EP023 signature: Captain Ruby's little toy train whistle - two-tone CHOO-CHOO (breathy, bright)
        out = np.zeros(int(1.05 * SR))
        for st, d in ((0.0, 0.32), (0.42, 0.5)):
            t = tt(d)
            ph1 = 2 * np.pi * 784 * t
            ph2 = 2 * np.pi * 988 * t
            x = (np.sin(ph1) + np.sin(ph2) + 0.2 * np.sin(3 * ph1)) * (1 + 0.04 * np.sin(2 * np.pi * 9 * t))
            x = x + 0.5 * bp(noise(len(t)), 1500, 5000, 1)
            env = np.minimum(1, t * 30) * np.minimum(1, (d - t) * 12)
            i = int(st * SR)
            out[i:i + len(x)] += x * env * 0.16
        return out
    if n == 'nibble':
        # EP023 running gag: Rusty's tiny quick nibbles (nom-nom-nom)
        out = np.zeros(int(0.5 * SR))
        for k in range(4):
            t = tt(0.06)
            x = bp(noise(len(t)), 1800 + 300 * k, 6000) * np.exp(-t * 70) * 0.35
            i = int(k * 0.09 * SR)
            out[i:i + len(x)] += x
        return out
    if n == 'squeak':
        # mouse squeak (quick rising chirp)
        t = tt(0.22)
        f = 1800 + 1600 * t / 0.22
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t * 200) * np.exp(-t * 8) * 0.22
    if n == 'sniff':
        # big dog nose: two quick wet sniffs
        out = np.zeros(int(0.7 * SR))
        for st in (0.0, 0.26):
            t = tt(0.2)
            x = bp(noise(len(t)), 500, 2400) * np.sin(np.pi * t / 0.2) * 0.4
            i = int(st * SR)
            out[i:i + len(x)] += x
        return out
    if n == 'tailthump':
        # the sleeping dog's tail thumps the grass: soft low thuds
        out = np.zeros(int(1.0 * SR))
        for st in (0.0, 0.32, 0.64):
            t = tt(0.25)
            x = np.sin(2 * np.pi * (70 + 40 * np.exp(-t * 20)) * t) * np.exp(-t * 14) * 0.5
            i = int(st * SR)
            out[i:i + len(x)] += x
        return out
    if n == 'bling':
        # the shoal forms a shape: sparkly upward arpeggio
        out = np.zeros(int(0.9 * SR))
        for k, m in enumerate([84, 88, 91, 96]):
            t = tt(0.5)
            x = (np.sin(2 * np.pi * note(m) * t) + 0.3 * np.sin(2 * np.pi * note(m) * 3 * t)) * np.exp(-t * 8) * 0.25
            i = int(k * 0.07 * SR)
            out[i:i + len(x)] += x
        return out
    if n == 'glug':
        # EP021 signature: hippo sinks like a stone - gurgling GLUG GLUG + rising bubbles
        out = np.zeros(int(1.4 * SR))
        for k, st in enumerate((0.0, 0.32, 0.62)):
            t = tt(0.26)
            f = (260 - 40 * k) * (1 - 0.45 * t / 0.26)
            x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t * 60) * np.exp(-t * 9) * 0.55
            x += bp(noise(len(t)), 200, 900, 1) * np.exp(-t * 12) * 0.25
            i = int(st * SR)
            out[i:i + len(x)] += x
        for k in range(6):
            t = tt(0.08)
            f = 700 + 300 * k + 900 * t / 0.08
            x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40) * 0.18
            i = int((0.8 + k * 0.09) * SR)
            out[i:i + len(x)] += x
        return out
    if n == 'snip':
        # crab claw pinch: two sharp clicks
        out = np.zeros(int(0.25 * SR))
        for st in (0.0, 0.08):
            t = tt(0.05)
            x = (np.sin(2 * np.pi * 2200 * t) + bp(noise(len(t)), 3000, 8000, 1)) * np.exp(-t * 120) * 0.35
            i = int(st * SR)
            out[i:i + len(x)] += x
        return out
    if n == 'inhale':
        # big deep breath before diving
        t = tt(1.0)
        return bp(noise(len(t)), 400, 2200, 1) * np.sin(np.pi * t) ** 1.5 * 0.35 * (0.6 + 0.4 * t)
    if n == 'blub':
        t = tt(0.15)
        f = 400 + 900 * t / 0.15
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 25) * 0.35
    if n == 'clipper':
        # 3D-005 SIGNATURE: electric hair clipper - buzzing motor that ZZZIPs through hair (rising pitch + hair crunch)
        t = tt(1.1)
        f = 120 + 60 * np.minimum(1, t * 4) + 40 * np.sin(2 * np.pi * 7 * t)
        ph = np.cumsum(f) / SR
        motor = np.sign(np.sin(2 * np.pi * ph)) * 0.5 + np.sin(2 * np.pi * 2 * ph) * 0.3
        zip_ = bp(noise(len(t)), 2500, 9000, 1) * np.clip((t - 0.15) * 4, 0, 1) * np.exp(-np.maximum(0, t - 0.6) * 6)
        env = np.minimum(1, t * 30) * np.minimum(1, (1.1 - t) * 8)
        return bp(motor, 150, 5000, 1) * env * 0.28 + zip_ * 0.22
    if n == 'clipbuzz':
        # the clipper just humming (switched on, waiting)
        t = tt(0.8)
        ph = np.cumsum(130 + 4 * np.sin(2 * np.pi * 5 * t)) / SR
        return bp(np.sign(np.sin(2 * np.pi * ph)), 150, 4000, 1) * np.minimum(1, t * 20) * np.minimum(1, (0.8 - t) * 10) * 0.12
    if n == 'bleat':
        # goat: a wobbly nasal "meh-eh-eh"
        t = tt(0.75)
        f = 330 * (1 + 0.06 * np.sin(2 * np.pi * 11 * t)) * (1 - 0.15 * t)
        ph = np.cumsum(f) / SR
        x = np.sin(2 * np.pi * ph) + 0.6 * np.sin(4 * np.pi * ph) + 0.4 * np.sin(6 * np.pi * ph) + 0.25 * np.sin(10 * np.pi * ph)
        am = 0.65 + 0.35 * np.sin(2 * np.pi * 11 * t)
        return bp(x, 300, 3500) * am * np.sin(np.pi * np.minimum(1, t / 0.75)) ** 0.6 * 0.3
    if n == 'colorshift':
        # Kami changes colour: a soft rising shimmer
        t = tt(0.6)
        out = np.zeros(len(t))
        for k, f0 in enumerate((900, 1350, 1800, 2400)):
            out += np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.5 * t)) / SR) * np.exp(-np.maximum(0, t - 0.08 * k) * 6) * (t > 0.08 * k)
        return out * np.sin(np.pi * t / 0.6) * 0.12
    if n == 'lionhuff':
        # Rocco grumbles: a short low growl-huff
        t = tt(0.5)
        f = 95 + 25 * np.sin(2 * np.pi * 3 * t)
        x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.4 + bp(noise(len(t)), 200, 1200, 1) * 0.6
        return lp(x, 1400) * np.sin(np.pi * t / 0.5) * 0.35
    raise ValueError('unknown sfx ' + name)


SFX_NAMES = ['boing', 'whoosh', 'whoosh_up', 'whoosh_down', 'pop', 'splash', 'crunch', 'thump', 'bonk', 'stamp', 'rustle',
             'creak', 'scratch', 'slide_up', 'slide_down', 'fail', 'win', 'tada', 'ding', 'sparkle', 'gulp', 'snore', 'buzz',
             'drumroll', 'cymbal', 'zip', 'magic', 'splat', 'tick', 'knock', 'rumble', 'bird', 'ooh', 'laugh', 'cheer',
             'aww', 'giggle', 'step', 'step_heavy', 'bell_big', 'bell_soft', 'trumpet', 'squawk', 'horn', 'train_horn', 'chug', 'bark', 'woof', 'flutter', 'squelch', 'squirt', 'crack', 'crash',
             'jingle', 'brake', 'fan', 'firework', 'beep', 'bubbles', 'slurp',
             'achoo', 'thunder', 'rain', 'drip', 'baa', 'screech', 'echo_ooh',
             'gapwhistle', 'tune', 'coo', 'kree', 'kite_call', 'wave', 'surf', 'gulls', 'foghorn', 'skate', 'cablebell', 'clang',
             'traffic', 'burner', 'crickets', 'wind', 'peck', 'chomp', 'ouch', 'sizzle',
             'shiphorn', 'arrr', 'dolphin', 'spout', 'shipbell', 'chain', 'flap', 'stormwind', 'knit',
             'zwip', 'grow_up', 'sploosh', 'croak', 'thwip', 'march', 'turbo', 'eek', 'honk', 'hup', 'beat', 'buzz_big', 'stretch', 'twang', 'tiny_cheer',
             'cuckoo', 'bloop', 'stair', 'count', 'glug', 'snip', 'inhale', 'blub',
             'dundun', 'dunhum', 'bling',
             'choochoo', 'nibble', 'squeak', 'sniff', 'tailthump',
             'squeegee', 'fearpuff', 'knees',
             'sleighbells', 'beardpull', 'bellyjiggle', 'snowcrunch', 'snowfall', 'icecreak',
             'liftding', 'partyhorn', 'powerdown', 'camflash', 'clawwhirr', 'confetti',
             'stripezip', 'netswish', 'gluesplat',
             'goosehonk', 'peep', 'eggcrack', 'wingwhoosh',
             'ribbit', 'yawn', 'shh', 'ropecreak',
             'monkeycall', 'gasp', 'grumble', 'hmm', 'toucan', 'munch', 'vinesnap', 'leafburst', 'slowmo',
             'dirtburst', 'dizzy', 'drain', 'dig', 'snicker', 'clink', 'sip', 'whee',
             'brrr', 'camelgroan', 'pengpeep', 'engine', 'freeze', 'thaw', 'bellyslide']


def build_audio(story, path):
    from .actor import HEAVY
    dur = story.duration
    mx = Mix(dur, story.seed)
    cues = story.effective_cues() if hasattr(story, 'effective_cues') else story.music_cues
    cues = cues or [(0.0, 'happy', 1.0)]
    fx = getattr(story, 'music_fx', False)
    # EP023+: real YouTube Audio Library tracks for some sections (engine/musiclib.py)
    from . import musiclib
    lplan = {round(p[0], 3): p for p in musiclib.plan(story)}
    lb = Mix(dur, story.seed)
    story.lib_used = []
    flow = getattr(story, 'music_flow', False)
    XF = 1.2                                  # EP023+ (music_flow): crossfade length between sections

    def put(sec_fn, t0, t1, first):
        """flow mode: render a section into its own buffer and crossfade it in/out (no hard cuts)"""
        if not flow:
            sec_fn(mx, t0, t1 + 0.3)
            return
        pre = 0.0 if first else XF / 2
        L = (t1 - t0) + pre + XF / 2 + 0.05
        loc = Mix(L, story.seed)
        sec_fn(loc, 0.0, L)
        env = np.ones(loc.N)
        nf = int(XF * SR)
        if not first:
            env[:nf] = np.linspace(0, 1, min(nf, loc.N))[:min(nf, loc.N)]
        env[-nf:] *= np.linspace(1, 0, min(nf, loc.N))
        i0 = int((t0 - pre) * SR)
        n = min(loc.N, mx.N - i0)
        if n > 0:
            mx.L[i0:i0 + n] += loc.L[:n] * env[:n]
            mx.R[i0:i0 + n] += loc.R[:n] * env[:n]

    tfx = 0.35 if flow else 0.8
    for i, cue in enumerate(cues):
        t0, mood, g = cue[:3]
        var = cue[3] if len(cue) > 3 else None
        if var and 'lib' in var:
            var = {k: v for k, v in var.items() if k != 'lib'} or None
        t1 = cues[i + 1][0] if i + 1 < len(cues) else dur
        seed = story.seed * 31 + i * 7 + sum(map(ord, mood))
        lp_ = lplan.get(round(t0, 3))
        if lp_ is not None:
            x = musiclib.render_track(t0, t1, lp_[2], lp_[3], seed, fade_in=XF if flow else 0.35, fade_out=XF if flow else 0.6,
                                      pre=0.0 if (not flow or i == 0) else XF / 2)
            st = int((t0 - (0.0 if (not flow or i == 0) else XF / 2)) * SR)
            n = min(len(x), lb.N - st)
            lb.L[st:st + n] += x[:n, 0] * g
            lb.R[st:st + n] += x[:n, 1] * g
            story.lib_used.append(lp_[2]['file'][:-4])
            if fx and i > 0 and not flow:
                mx.add(transition_fx(MOOD_ENERGY.get(mood, 'mid')), max(0.0, t0 - 0.45), tfx)
            continue
        if fx and t1 - t0 > 22.0 and mood != 'none':
            # EP022+: long sections EVOLVE - the second half gets a new melody, brass stabs and a lift
            mid = t0 + (t1 - t0) * 0.5
            v2 = dict(var or {})
            v2['stabs'] = not flow
            v2['key'] = int(v2.get('key', 0)) + (2 if MOODS[mood]['bpm'] >= 110 else 0)
            put(lambda m, a, b, mood=mood, seed=seed, var=var: render_section(m, a, b, mood, seed, g, var), t0, mid, i == 0)
            put(lambda m, a, b, mood=mood, seed=seed, v2=v2: render_section(m, a, b, mood, seed + 101, g, v2), mid, t1, False)
            mx.add(transition_fx('lift'), mid - 0.5, 0.7 * g * (0.5 if flow else 1.0))
        else:
            put(lambda m, a, b, mood=mood, seed=seed, var=var: render_section(m, a, b, mood, seed, g, var), t0, t1, i == 0)
        if fx and i > 0 and mood != 'none':
            mx.add(transition_fx(MOOD_ENERGY.get(mood, 'mid')), max(0.0, t0 - 0.45), tfx)
    music_mx = mx
    mx = Mix(dur, story.seed)          # sound effects / steps / ambience in their own buffer (to duck the library music)
    for (t, name, g, pan) in story.sfx_cues:
        mx.add(sfx_sound(name), t, g, pan)
    # automatic footsteps for the named cast
    for a in story.cast.values():
        tr = a.track
        for (t0, t1, pts, st) in tr.mv:
            if st in ('slide', 'leap', 'ride', 'glide') or t1 - t0 < 0.2:
                continue
            if a.kind in ('cloud', 'seahorse'):          # floats: no footsteps
                continue
            if a.kind == 'snake':          # no feet: a soft slither hiss instead of steps
                mx.add(sfx_sound('slither')[:int(SR * min(t1 - t0, 3.0))], t0, 0.5, 0.0)
                continue
            prev = tr.phase(t0)
            t = t0
            heavy = a.kind in HEAVY
            while t < t1:
                ph = tr.phase(t)
                if int(ph / math.pi) != int(prev / math.pi):
                    nm = 'step_heavy' if heavy else ('step_soft' if st == 'tiptoe' else 'step')
                    mx.add(sfx_sound(nm), t, 0.7 if not heavy else 0.55, 0.0)
                prev = ph
                t += 1 / 120
        for (t0, t1, f) in a.hev:
            mx.add(sfx_sound('step'), t1, 0.6)
    # birds ambience in day scenes
    r = random.Random(story.seed)
    for k in range(int(dur / 2.5)):
        tb = r.uniform(0, dur - 1)
        if story.loc_at(tb).sky != 'night':
            mx.add(sfx_sound('bird'), tb, 0.8, r.uniform(-0.8, 0.8))
    if story.lib_used:
        musiclib.duck(lb.L, lb.R, mx.L, mx.R)
    if getattr(story, 'soft_bass', False):
        # EP023+ owner's wish: soft cartoon sound - no heavy bass in the procedural music either
        music_mx.L = musiclib.soft_bass(music_mx.L, 0.4)
        music_mx.R = musiclib.soft_bass(music_mx.R, 0.4)
    m = np.stack([music_mx.L + lb.L + mx.L, music_mx.R + lb.R + mx.R], 1)
    del lb, music_mx
    m = m / (np.max(np.abs(m)) + 1e-9) * 0.9
    m = np.tanh(m * 1.15) / np.tanh(1.15)
    fl = int(0.5 * SR)
    m[-fl:] *= np.linspace(1, 0, fl)[:, None]
    m[:int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))[:, None]
    wavfile.write(path, SR, (m * 32767).astype(np.int16))
