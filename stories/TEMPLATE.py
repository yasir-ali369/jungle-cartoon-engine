"""TEMPLATE for a new episode - copy to stories/epNNN_<slug>.py (structure only, never copy content/plots).

Rules live in CLAUDE.md (QUICK START). Keep: unique OPENING location (docs/OPENINGS.md), > 8:00, 55-80 beats, 5-7 locations,
music change every 20-40 s, final dance <= 30 s, 2 subscribe pop-ups + 1 full-screen, eyes big and open.
Check with:  python -m engine.qa stories/epNNN_<slug>.py
"""
import math
from engine import *
from engine.canvas import lerp, clamp

TA = 0.0            # opening (a place never used as an opening before)
TEND = 500.0
END = TEND + 6.0 + 3.0


# ----------------------------------------------------------------------------- helpers (used in every episode)
def F(a, t, m=None, e=None, b=None, emo=None, d=1.2, look=None):
    """face: mouth, eyes, brows (+ emote icon for d seconds). Prefer eyes 'open' / 'wide' / 'heart'."""
    kw = {k: v for k, v in (('mouth', m), ('eyes', e), ('brows', b), ('look', look)) if v is not None}
    if kw:
        a.expr(t, **kw)
    if emo:
        a.emote(t, t + d, emo)


def S(s, t, on, size='medium', move=0.0, **kw):
    s.shot(t, on=on if isinstance(on, list) else [on], size=size, move=move, **kw)


def R(s, t, x0, x1, D, h0, h1, move=0.0):
    s.shot_rect(t, x0, x1, D, h0, h1, move=move)


def dip(s, t):
    s.fade(t - 0.4, 0.8, 'dip')


def place(a, t, x, D, h=0.0):
    a.teleport(t, x, D)
    a.rise(t, t + 0.01, h, h)


def wet(a, t0, t1):
    """intended water contact (wading / swimming) - silences the water logic check for that window"""
    a.ok_water = getattr(a, 'ok_water', []) + [(t0, t1)]


def ride(a, t0, t1, carrier, dx=0.0, dD=-0.06, h=1.0, sit=True):
    """a sits / stands on carrier (h = height above the carrier's feet)"""
    a.attach.append((t0, t1, carrier, dx, dD, h, True))
    if sit:
        a.sit(t0, t1)
    a.no_shadow(t0, t1)


def part_a(s, A):
    t = TA
    loc = s.location(t, name='opening place', sky='day', ground='grass', seed=1)
    s.music(t, 'calypso', lead='whistle', drums='snaps', key=0)
    s.title_banner(t + 0.4, t + 4.0, 'Episode Title', icon='star')
    place(A, t, 0.0, 8.6)
    S(s, t, [A.name], 'full')


def build():
    s = Story('Episode Title', duration=END, seed=1234, bpm=112)
    s.lighting = True
    s.music_fx = True
    s.music_flow = True       # EP023+: smooth crossfaded music, one phase per location (no mood jumps)
    s.soft_bass = True        # EP023+: soft cartoon sound, no heavy club bass
    s.music_lib = 0.5         # EP023+: ~half the music sections = real YouTube Audio Library tracks (engine/musiclib.py)
    s.eyes_open = True
    s.sub_button_only = True
    A = s.add('rabbit', x=0.0, D=8.6)
    part_a(s, A)
    s.end_card(TEND, TEND + 6.0, 'The End', 'Moral line!')
    s.subscribe_full(TEND + 6.0, 'rabbit')
    return s
