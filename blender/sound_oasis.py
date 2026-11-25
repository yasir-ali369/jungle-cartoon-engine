"""Soundtrack for the Blender episode 'Pebble's melting surprise' (run in the repo, not in Blender):
    python blender/sound_oasis.py  ->  blender/ep_oasis_soundtrack.wav   (copy to D:\\JungleZone3D\\soundtrack.wav)

Music: one flowing desert palette (NEW lead 'ney' + NEW drums 'darbuka', hijaz scale) in phases that follow the story,
crossfaded (music_flow), soft bass, 4 phases with real YouTube-Audio-Library tracks (no vocals).
SFX: every expression gets its voice sound (parsed from the X() calls in parts/ep_oasis.py), every walk gets steps,
every splash/puff its sound, plus the hand-placed action sounds below and the ambience of each place."""
import math
import os
import random
import re
import sys

import numpy as np
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from engine import audio as A          # noqa: E402
from engine import musiclib as ML      # noqa: E402

DUR = 296.0
SR = A.SR
EP = open(os.path.join(HERE, 'parts', 'ep_oasis.py'), encoding='utf-8').read()

PHASES = [  # (t0, mood, gain, variation)  - library tracks: ('lib', file, cat)
    (0.0, 'oasis', 1.0, dict(bpm=24)),                                    # hook: fast darbuka + ney
    (13.0, 'sneaky', 0.9, dict(lead='ney', drums='darbuka', scale='hijaz')),  # the secret cake
    (20.0, 'oasis', 1.0, dict(key=2)),
    (40.0, 'silly', 0.95, dict(lead='ney', drums='darbuka', scale='hijaz')),  # shade + hot pond gags
    (75.0, ('lib', 'sly_sky', 'funky'), 0.9, None),                       # fanning sand
    (95.0, 'mirage', 1.0, None),                                          # the mirage
    (112.0, 'funky', 0.9, dict(lead='ney', drums='darbuka', scale='hijaz')),  # map on the face
    (130.5, ('lib', 'wind_up_mountains', 'heroic'), 0.9, None),           # the journey starts
    (152.0, 'adventure', 1.0, dict(lead='ney', drums='darbuka', scale='hijaz', bpm=-18)),  # slog up the dune
    (171.5, 'chase', 0.85, dict(lead='ney', drums='darbuka', scale='hijaz')),  # frond sled!
    (188.0, 'tension', 0.9, dict(lead='ney', scale='hijaz')),            # sandstorm
    (210.0, 'oasis', 1.0, dict(bpm=30, key=2)),                           # canyon run (sunset)
    (230.0, 'cave', 1.0, dict(lead='glass')),                             # crystal cave
    (248.5, ('lib', 'yacoby', 'heroic'), 0.8, None),                      # the reveal + candles
    (261.5, 'victory', 1.0, dict(lead='ney', drums='darbuka', scale='hijaz')),  # SPLAT + laughs
    (268.0, ('lib', 'ghibli_station', 'calm'), 0.8, None),               # starry night
]

VOICE = {   # expression -> sound for each character (the 'sound for every expression' rule)
    'dune': dict(shock='gasp', angry='grumble', happy='camelgroan', sad='aww', worried='hmm', laugh='laugh', excited='cheer',
                 love='ooh', ouch='ouch', determined='lionhuff', proud='camelgroan', hot='inhale', dizzy='dizzy', sleep='snore',
                 cold='brrr'),
    'peb': dict(shock='eek', angry='grumble', happy='pengpeep', sad='aww', worried='hmm', laugh='giggle', excited='peep',
                love='ooh', ouch='ouch', determined='hup', proud='tiny_cheer', hot='inhale', dizzy='dizzy', sleep='yawn',
                cold='brrr'),
}
GAIN = dict(snore=0.35, inhale=0.5, yawn=0.6)

SFX = [  # (t, name, gain, pan) - hand-placed action sounds
    (0.0, 'burner', 0.8, -0.4), (0.35, 'burner', 0.6, -0.3), (1.0, 'burner', 0.5, -0.2), (1.4, 'whoosh', 0.6, -0.2),
    (2.0, 'rustle', 1.0, 0.0), (2.1, 'pop', 1.0, 0.0), (2.2, 'deflate', 0.8, 0.0), (2.3, 'whoosh_down', 0.7, 0.1),
    (2.75, 'rustle', 0.9, 0.2), (3.3, 'rustle', 0.9, -0.1), (3.4, 'whoosh_down', 0.6, 0.0), (4.2, 'boing', 1.1, 0.0),
    (4.4, 'whoosh_up', 0.6, 0.2), (5.1, 'splash', 1.2, 0.3), (5.15, 'sploosh', 0.8, 0.3), (5.4, 'thump', 0.8, -0.2),
    (5.8, 'stretch', 0.5, 0.0), (6.3, 'blub', 0.8, 0.3), (6.5, 'spout', 0.8, 0.3), (6.6, 'drip', 0.5, 0.3),
    (8.2, 'bellyslide', 1.0, 0.0), (9.0, 'sniff', 0.8, -0.1), (9.5, 'thump', 0.6, 0.0), (12.4, 'tick', 0.6, 0.0),
    (13.5, 'tick', 0.6, 0.0), (14.45, 'creak', 0.6, 0.0), (14.5, 'magic', 0.6, 0.0), (16.3, 'bonk', 1.0, 0.0),
    (16.35, 'knock', 0.5, 0.0), (17.0, 'zip', 0.6, 0.0), (18.6, 'ding', 0.6, 0.2), (21.0, 'sizzle', 0.5, 0.0),
    (24.8, 'thump', 0.5, 0.0), (26.0, 'whoosh_down', 0.4, 0.2), (26.9, 'pop', 0.7, 0.2), (28.6, 'sizzle', 0.9, -0.2),
    (29.7, 'munch', 0.9, 0.2), (30.4, 'munch', 0.7, 0.2), (30.8, 'munch', 0.7, 0.2), (31.8, 'thump', 0.5, 0.0),
    (32.4, 'stretch', 0.6, 0.0), (32.6, 'squeak', 0.6, 0.0), (40.2, 'thump', 0.5, 0.0), (44.1, 'sizzle', 0.7, 0.0),
    (48.6, 'sizzle', 0.8, 0.0), (52.6, 'sizzle', 0.9, 0.0), (61.6, 'drip', 0.6, 0.2), (61.9, 'sizzle', 1.0, 0.2),
    (62.2, 'hotfoot', 0.9, 0.1), (62.5, 'hotfoot', 0.8, 0.1), (62.8, 'hotfoot', 0.8, 0.1), (63.1, 'hotfoot', 0.7, 0.1),
    (75.6, 'rustle', 0.9, 0.0), (75.8, 'chomp', 0.7, 0.0), (77.0, 'thump', 0.5, 0.0),
    (81.0, 'sandblast', 0.9, 0.1), (85.7, 'sandblast', 0.7, 0.0), (85.8, 'fearpuff', 0.6, 0.0),
    (95.0, 'sparkle', 0.8, 0.4), (95.3, 'magic', 0.5, 0.4), (97.0, 'whoosh', 0.6, 0.0), (102.0, 'whoosh_down', 0.8, 0.0),
    (102.4, 'crunch', 1.0, 0.0), (102.45, 'thump', 0.9, 0.0), (102.5, 'fail', 0.6, 0.0), (106.0, 'stretch', 0.8, 0.0),
    (106.4, 'pop', 0.8, 0.0), (107.2, 'thump', 0.6, 0.0), (112.0, 'flutter', 0.8, -0.4), (113.0, 'flutter', 0.7, -0.1),
    (114.5, 'splat', 0.9, 0.0), (117.0, 'rustle', 0.7, 0.0), (119.6, 'boing', 0.6, 0.0), (125.6, 'knees', 0.8, 0.0),
    (126.6, 'hup', 0.7, 0.0), (127.1, 'hup', 0.7, 0.0), (127.55, 'thump', 0.5, 0.0), (130.0, 'stretch', 0.6, 0.0),
    (143.0, 'wind', 0.5, 0.5), (166.5, 'ding', 0.6, 0.0), (167.5, 'whoosh', 0.5, 0.0), (169.5, 'rustle', 0.8, 0.0),
    (171.0, 'thump', 0.6, 0.0), (172.0, 'whee', 1.0, 0.0), (173.6, 'whee', 0.8, 0.0), (175.2, 'whee', 0.7, 0.0),
    (176.8, 'slide_down', 0.6, 0.0), (179.2, 'whoosh_up', 0.8, 0.0), (179.8, 'thump', 1.0, 0.0), (179.85, 'crunch', 0.7, 0.0),
    (178.6, 'whoosh', 0.7, 0.2), (180.6, 'ding', 0.6, 0.0), (186.0, 'stormwind', 0.9, 0.0), (192.0, 'stormwind', 1.0, 0.0),
    (198.0, 'stormwind', 0.9, 0.0), (204.0, 'stormwind', 0.6, 0.0), (194.0, 'rustle', 0.6, -0.6), (196.5, 'rustle', 0.6, 0.6),
    (203.0, 'sandblast', 0.6, 0.0), (208.2, 'sandblast', 1.0, 0.0), (208.6, 'bellyjiggle', 0.8, 0.0),
    (226.5, 'echo_ooh', 0.5, 0.0), (230.0, 'drip', 0.5, 0.3), (232.0, 'drip', 0.4, -0.3), (234.0, 'drip', 0.4, 0.2),
    (238.0, 'thump', 0.5, 0.0), (238.3, 'freeze', 0.6, 0.0), (241.0, 'sparkle', 0.7, 0.0), (248.6, 'creak', 0.6, 0.0),
    (249.0, 'magic', 0.8, 0.0), (249.6, 'tada', 0.8, 0.0), (253.4, 'drip', 0.5, 0.0), (258.0, 'ding', 0.5, 0.0),
    (258.3, 'ding', 0.5, 0.1), (258.6, 'ding', 0.5, -0.1), (260.0, 'inhale', 1.0, 0.0), (261.55, 'bigblow', 1.2, 0.0),
    (261.75, 'creamsplat', 1.2, 0.1), (262.4, 'drip', 0.5, 0.1), (264.4, 'slurp', 0.9, 0.1), (275.0, 'yawn', 0.5, 0.0),
    (288.0, 'tada', 0.7, 0.0), (292.2, 'bling', 0.7, 0.0), (292.6, 'bell_soft', 0.6, 0.0),
]


def ft(s):
    return float(s)


def parsed_cues():
    """sounds that come straight from the animation code: expressions, walks, splashes/puffs"""
    out = []
    for who, nm in (('df', 'dune'), ('pf', 'peb')):
        last = {}
        for m in re.finditer(r"X\(%s, ([\d.]+), '(\w+)'" % who, EP):
            t, ex = ft(m.group(1)), m.group(2)
            snd = VOICE[nm].get(ex)
            if snd and t - last.get(snd, -9) > 1.2:
                out.append((t + 0.03, snd, GAIN.get(snd, 0.85), 0.15 if nm == 'peb' else -0.15))
                last[snd] = t
    # walks: dune_walk(F(a), F(b) ...), dune_trot/slog(a, b ...), peb_waddle_t(a, b ...), peb_waddle(F(a), F(b) ...)
    for m in re.finditer(r"dune_walk\(F\(([\d.]+)\), F\(([\d.]+)\)[^)]*?speed=([\d.]+)", EP):
        a, b, sp = ft(m.group(1)), ft(m.group(2)), ft(m.group(3))
        t = a
        while t < b:
            out.append((t, 'step_heavy', 0.45, -0.1))
            t += 1.0 / (2 * sp)
    for m in re.finditer(r"dune_(trot|slog)\(([\d.]+), ([\d.]+)", EP):
        a, b = ft(m.group(2)), ft(m.group(3))
        step = 0.22 if m.group(1) == 'trot' else 0.55
        t = a
        while t < b:
            out.append((t, 'step_heavy', 0.4, -0.1))
            t += step
    for m in re.finditer(r"peb_waddle(?:_t)?\((?:F\()?([\d.]+)\)?, (?:F\()?([\d.]+)", EP):
        a, b = ft(m.group(1)), ft(m.group(2))
        t = a
        while t < b:
            out.append((t, 'step_soft', 0.5, 0.15))
            t += 0.23
    for m in re.finditer(r"splash\(([\d.]+),", EP):
        out.append((ft(m.group(1)), 'splash', 1.0, 0.2))
    for m in re.finditer(r"sweat\([pd]r, ([\d.]+)", EP):
        out.append((ft(m.group(1)), 'drip', 0.35, 0.1))
    return out


def ambience(mx):
    r = random.Random(5)
    # oasis day (0-130): birds, palm rustle, little water lapping; dunes: wind; canyon: echoing wind; cave: drips; night: crickets
    for k in range(60):
        t = r.uniform(0, 128)
        mx.add(A.sfx_sound('bird'), t, 0.5, r.uniform(-0.8, 0.8))
    for t in np.arange(0, 128, 6.0):
        mx.add(A.sfx_sound('rustle'), t + r.uniform(0, 3), 0.25, r.uniform(-0.6, 0.6))
        mx.add(A.sfx_sound('wave'), t + r.uniform(0, 3), 0.12, 0.3)
    for t in np.arange(130, 228, 7.0):
        mx.add(A.sfx_sound('wind'), t, 0.35, r.uniform(-0.5, 0.5))
    for t in np.arange(230, 268, 2.3):
        mx.add(A.sfx_sound('drip'), t + r.uniform(0, 1), 0.3, r.uniform(-0.7, 0.7))
    for t in np.arange(268, 294, 3.0):
        mx.add(A.sfx_sound('crickets'), t, 0.45, r.uniform(-0.5, 0.5))


def main():
    out = os.path.join(HERE, 'ep_oasis_soundtrack.wav')
    lib = {tr['file'][:-4]: tr for tr in ML.ensure()}
    mus = A.Mix(DUR, 41)
    XF = 1.2
    for i, (t0, mood, g, var) in enumerate(PHASES):
        t1 = PHASES[i + 1][0] if i + 1 < len(PHASES) else DUR
        pre = 0.0 if i == 0 else XF / 2
        if isinstance(mood, tuple) and mood[1] in lib:
            x = ML.render_track(t0, t1, lib[mood[1]], mood[2], 100 + i, fade_in=XF, fade_out=XF, pre=pre)
            st = int((t0 - pre) * SR)
            n = min(len(x), mus.N - st)
            mus.L[st:st + n] += x[:n, 0] * g
            mus.R[st:st + n] += x[:n, 1] * g
            print('lib', mood[1], t0, t1)
            continue
        if isinstance(mood, tuple):
            mood, var = 'oasis', None
        L = (t1 - t0) + pre + XF / 2 + 0.05
        loc = A.Mix(L, 41)
        if t1 - t0 > 22:
            mid = L * 0.5
            A.render_section(loc, 0.0, mid + 0.3, mood, 300 + i * 7, g, var)
            v2 = dict(var or {})
            v2['key'] = int(v2.get('key', 0)) + 2
            A.render_section(loc, mid, L, mood, 400 + i * 7, g, v2)
            loc.add(A.transition_fx('lift'), max(0.0, mid - 0.5), 0.35 * g)
        else:
            A.render_section(loc, 0.0, L, mood, 300 + i * 7, g, var)
        env = np.ones(loc.N)
        nf = int(XF * SR)
        if i > 0:
            env[:nf] = np.linspace(0, 1, nf)
        env[-nf:] *= np.linspace(1, 0, nf)
        i0 = int((t0 - pre) * SR)
        n = min(loc.N, mus.N - i0)
        mus.L[i0:i0 + n] += loc.L[:n] * env[:n]
        mus.R[i0:i0 + n] += loc.R[:n] * env[:n]
        print('mood', mood, t0, t1)
    mus.L = ML.soft_bass(mus.L, 0.45)
    mus.R = ML.soft_bass(mus.R, 0.45)
    fx = A.Mix(DUR, 42)
    cues = SFX + parsed_cues()
    for (t, name, g, pan) in cues:
        fx.add(A.sfx_sound(name), t, g, pan)
    ambience(fx)
    ML.duck(mus.L, mus.R, fx.L, fx.R, depth=0.4)
    m = np.stack([mus.L * 0.85 + fx.L, mus.R * 0.85 + fx.R], 1)
    m = m / (np.max(np.abs(m)) + 1e-9) * 0.9
    m = np.tanh(m * 1.15) / np.tanh(1.15)
    fl = int(1.5 * SR)
    m[-fl:] *= np.linspace(1, 0, fl)[:, None]
    wavfile.write(out, SR, (m * 32767).astype(np.int16))
    print('wrote', out, '%d cues' % len(cues))


if __name__ == '__main__':
    main()
