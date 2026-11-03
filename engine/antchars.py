"""Ant City cast (EP023 'The Cheese Train'): red-ant extras + Milo the mouse.
  ant extras (sp flags on kind='ant'):
    backpack=(r,g,b)  little backpack (straps in front, bag behind)            - Rusty
    conductor=True    red-and-white striped train-conductor cap with a badge    - Captain Ruby
    queen=True        golden crown, two small shiny wings, purple cape          - Queen Rosa
  mouse  - round head with two BIG round pink ears, pink nose, whiskers, two buck teeth, long thin pink tail, white belly.
Imported at the end of characters.py (registers HEADS['mouse'] and wraps HEADS['ant'])."""
import math
from .canvas import *
from .characters import HEADS, eyes, brows, mouth
from . import items as IT

_ant_head = HEADS['ant']


def head_ant_city(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    _ant_head(cv, sp, p, hx, hy, R)
    if sp.get('conductor'):
        # striped conductor cap (red / white) with a black visor and a gold badge
        c1, c2 = (220, 40, 44), (252, 248, 240)
        cv.poly([(hx - R * 0.78, hy - R * 0.62), (hx + R * 0.78, hy - R * 0.62), (hx + R * 0.66, hy - R * 1.22),
                 (hx - R * 0.66, hy - R * 1.22)], c1, OL, 0.02)
        for j in range(-2, 3):
            x = hx + j * R * 0.26
            cv.poly([(x - R * 0.06, hy - R * 0.64), (x + R * 0.06, hy - R * 0.64), (x + R * 0.05, hy - R * 1.2),
                     (x - R * 0.05, hy - R * 1.2)], c2, None, 0)
        if not back:
            cv.ell(hx + t * R * 0.5, hy - R * 0.62, R * 0.62, R * 0.14, (30, 30, 36), OL, 0.014)
            cv.circ(hx + t * R * 0.25, hy - R * 0.92, R * 0.15, (250, 200, 50), OL, 0.012, 12)
    if sp.get('queen') and not any(a0 <= p['t'] < a1 for (a0, a1) in sp.get('crown_off', ())):
        cv.push(); cv.tr(hx, hy - R * 1.12); cv.sc(1.15); IT.draw_item(cv, 'crown'); cv.pop()


def ant_back(cv, sp, p, cx, hipY, topY, bwx, bH, back=False):
    """front view: drawn behind the body (queen wings + cape, backpack peeking out at the side);
    back view: drawn over the body (the backpack bag)"""
    t = p['turn']
    bp_ = sp.get('backpack')
    if back:
        if bp_:
            cv.poly([(cx - bwx * 0.48, topY + 0.04), (cx + bwx * 0.48, topY + 0.04), (cx + bwx * 0.44, hipY - 0.02),
                     (cx - bwx * 0.44, hipY - 0.02)], bp_, OL, 0.016)
            cv.poly([(cx - bwx * 0.3, topY + bH * 0.45), (cx + bwx * 0.3, topY + bH * 0.45), (cx + bwx * 0.28, hipY - 0.06),
                     (cx - bwx * 0.28, hipY - 0.06)], shade(bp_, 0.85), OL, 0.012)
        return
    if sp.get('queen'):
        fl = math.sin(p['t'] * 9) * 0.06
        for s in (-1, 1):
            cv.push(); cv.tr(cx + s * bwx * 0.2, topY + 0.08); cv.rot(s * (0.5 + fl))
            cv.ell(s * 0.32, -0.12, 0.34, 0.15, (220, 236, 255), (150, 170, 210), 0.012)
            cv.pop()
        cv.poly([(cx - bwx * 0.5, topY + 0.04), (cx + bwx * 0.5, topY + 0.04), (cx + bwx * 0.82, hipY + 0.22),
                 (cx - bwx * 0.82, hipY + 0.22)], (150, 70, 190), OL, 0.016)
    if bp_ and abs(t) > 0.2:
        sx = -1 if t > 0.2 else 1
        cv.poly([(cx + sx * 0.12 - bwx * 0.5, topY + 0.02), (cx + sx * 0.12 + bwx * 0.5, topY + 0.02),
                 (cx + sx * 0.12 + bwx * 0.46, hipY - 0.02), (cx + sx * 0.12 - bwx * 0.46, hipY - 0.02)], bp_, OL, 0.016)


def ant_front(cv, sp, p, cx, by, bwx, bH, hipY, topY):
    bp_ = sp.get('backpack')
    if bp_ and p['back'] < 0.5:
        for s in (-1, 1):
            cv.line([(cx + s * bwx * 0.3, topY + 0.02), (cx + s * bwx * 0.26, hipY - 0.04)], shade(bp_, 0.8), 0.04)
        cv.circ(cx, topY + bH * 0.5, 0.045, (250, 220, 70), OL, 0.008, 10)
    if sp.get('queen') and p['back'] < 0.5:
        # gold necklace with a little cheese-yellow gem
        cv.line(qbez((cx - bwx * 0.38, topY + 0.04), (cx, topY + 0.16), (cx + bwx * 0.38, topY + 0.04), 10), (240, 196, 60), 0.03)
        cv.circ(cx, topY + 0.15, 0.05, (255, 214, 70), OL, 0.008, 10)


def head_mouse(cv, sp, p, hx, hy, R):
    """Milo: round grey head, two BIG round pink ears, pointy snout with a pink nose, whiskers, buck teeth"""
    t = p['turn']
    back = p['back'] > 0.5
    fur = sp['fur']
    pink = (246, 160, 176)
    flop = math.sin(p['t'] * 3.0) * 0.04
    for s in (-1, 1):
        ex, ey = hx + s * R * 0.78 + t * R * 0.15, hy - R * 0.78
        cv.circ(ex, ey + flop * s * R, R * 0.6, fur, OL, 0.022, 24)
        if not back:
            cv.circ(ex, ey + flop * s * R + R * 0.04, R * 0.42, pink, None, 0, 20)
    cv.ell(hx, hy, R, R * 0.95, fur, OL, 0.024)
    if back:
        return
    fx = hx + t * R * 0.45
    # snout + cheeks
    cv.ell(fx, hy + R * 0.38, R * 0.52, R * 0.36, sp['belly'], None, 0)
    for s in (-1, 1):
        cv.ell(fx + s * R * 0.6, hy + R * 0.3, R * 0.14, R * 0.09, (250, 170, 180), None, 0)
    eyes(cv, sp, p, hx + t * R * 0.2, hy - R * 0.1, R * 0.38, R * 0.26)
    brows(cv, sp, p, hx + t * R * 0.2, hy - R * 0.5, R * 0.4, R * 0.2)
    cv.ell(fx, hy + R * 0.2, R * 0.14, R * 0.1, pink, OL, 0.012)
    cv.circ(fx - R * 0.04, hy + R * 0.17, R * 0.035, (255, 230, 236), None, 0, 6)
    # whiskers
    for s in (-1, 1):
        for j in (-1, 0, 1):
            cv.line([(fx + s * R * 0.22, hy + R * 0.32 + j * R * 0.05),
                     (fx + s * R * 0.95, hy + R * 0.26 + j * R * 0.14)], (90, 90, 100), R * 0.018)
    mouth(cv, p, fx, hy + R * 0.48, R * 0.24)
    if p['mouth'] not in ('o', 'wow', 'cry', 'chew'):
        for s in (-1, 1):
            cv.poly([(fx + s * R * 0.01, hy + R * 0.5), (fx + s * R * 0.1, hy + R * 0.5), (fx + s * R * 0.09, hy + R * 0.66),
                     (fx + s * R * 0.02, hy + R * 0.66)], (255, 255, 250), OL, 0.008)


def mouse_tail(cv, sp, p, cx, hipY, bwx):
    t = p['turn']
    sx = -1 if t > 0.2 else 1
    wag = math.sin(p['t'] * 2.4) * 0.25
    base = (cx + sx * bwx * 0.45, hipY - 0.05)
    pts = bez(base, (base[0] + sx * 0.6, base[1] + 0.3), (base[0] + sx * (1.1 + wag * 0.3), base[1] - 0.4),
              (base[0] + sx * (0.9 + wag), base[1] - 0.95), 22)
    cv.limb(pts, (246, 160, 176), 0.045)


HEADS['ant'] = head_ant_city
HEADS['mouse'] = head_mouse
