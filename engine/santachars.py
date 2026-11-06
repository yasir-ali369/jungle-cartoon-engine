"""Santa cast (EP025 "Santa's Flying Ship"):
  santa - big round jolly Santa: red suit with white fur trim, black belt with a gold buckle, black boots, white gloves,
          rosy face, round red nose, BIG white beard down to the belly + curly moustache, floppy red hat with a white pompom.
          sp: skin=(r,g,b), glove=(r,g,b), cuff=(r,g,b), hat_off=[(t0,t1)] (no hat), captain=[(t0,t1)] (wears the captain hat
          instead - unused), beard_puff=[(t0,t1)] (beard fluffs up: something is being pulled out of it).
Santa is a friendly human-like cartoon figure (not an animal) but uses the generic body like every other character.
Imported at the end of characters.py (registers HEADS); body extras are called from tinychars.tiny_front / tiny_tail."""
import math
from .canvas import *
from .characters import HEADS, eyes, brows, mouth

KINDS = ('santa',)
SKIN = (252, 212, 184)
WHITE = (252, 252, 254)


def _win(t, lst):
    for w in lst or ():
        if w[0] <= t < w[1]:
            return w
    return None


def _puffs(cv, cx, cy, rx, ry, n, col, r, wob=0.0, a0=0.0, a1=2 * math.pi):
    for k in range(n):
        a = a0 + (a1 - a0) * k / max(1, n - 1)
        cv.circ(cx + math.cos(a) * rx, cy + math.sin(a) * ry + wob * math.sin(k * 1.7), r, col, None, 0, 14)


def head_santa(cv, sp, p, hx, hy, R):
    t = p['turn']
    tm = p['t']
    back = p['back'] > 0.5
    skin = sp.get('skin', SKIN)
    puff = 1.0 + (0.12 * (1 + math.sin(tm * 18)) if _win(tm, sp.get('beard_puff')) else 0.0)
    fx = hx + t * R * 0.35
    if back:
        # white hair + the beard edges peeking out at the sides
        cv.ell(hx, hy + R * 0.9, R * 1.05 * puff, R * 1.2, WHITE, OL, 0.02)
        cv.ell(hx, hy, R * 0.95, R, WHITE, OL, 0.022)
        _hat(cv, sp, p, hx, hy, R, t, True)
        return
    # ---- beard (behind the face, big and fluffy, down to the belly)
    bx, by = fx, hy + R * 1.0
    brx, bry = R * 1.08 * puff, R * 1.3 * puff
    pts = []
    n = 26
    for k in range(n + 1):
        a = math.pi * k / n
        rr = 1.0 + 0.06 * math.sin(k * 2.3 + 0.5)
        pts.append((bx + math.cos(a) * brx * rr, by + math.sin(a) * bry * rr * (1.0 + 0.25 * math.sin(a) ** 6)))
    pts = [(bx + brx, hy + R * 0.1)] + pts + [(bx - brx, hy + R * 0.1)]
    cv.poly(pts, WHITE, OL, 0.022)
    for k in range(5):
        a = math.pi * (0.25 + k * 0.125)
        cv.line(qbez((bx + math.cos(a) * brx * 0.35, by + math.sin(a) * bry * 0.2),
                     (bx + math.cos(a) * brx * 0.6, by + math.sin(a) * bry * 0.7),
                     (bx + math.cos(a) * brx * 0.75, by + math.sin(a) * bry * 1.05), 8), (214, 220, 232), R * 0.04)
    # side hair
    for s_ in (-1, 1):
        cv.ell(hx + s_ * R * 0.92 + t * R * 0.1, hy - R * 0.05, R * 0.28, R * 0.42, WHITE, OL, 0.016)
    # ---- face
    cv.ell(hx, hy, R * 0.86, R * 0.92, skin, OL, 0.02)
    for s_ in (-1, 1):
        cv.circ(fx + s_ * R * 0.52, hy + R * 0.18, R * 0.17, (250, 156, 156), None, 0, 12)
    eyes(cv, sp, p, fx, hy - R * 0.14, R * 0.33, R * 0.2)
    # bushy white brows (thick line + white tufts)
    brows(cv, sp, p, fx, hy - R * 0.42, R * 0.32, R * 0.2, col=(236, 236, 242))
    for s_ in (-1, 1):
        cv.ell(fx + s_ * R * 0.34, hy - R * 0.47, R * 0.17, R * 0.07, (246, 246, 250), OL, 0.008)
    # mouth (dark opening so smiles read on the white beard)
    mouth(cv, p, fx, hy + R * 0.56, R * 0.24)
    # curly moustache
    for s_ in (-1, 1):
        cv.ell(fx + s_ * R * 0.26, hy + R * 0.36, R * 0.3, R * 0.14, WHITE, OL, 0.014, s_ * 0.25)
        cv.circ(fx + s_ * R * 0.55, hy + R * 0.3, R * 0.09, WHITE, OL, 0.01, 10)
    # big round red nose
    cv.circ(fx, hy + R * 0.16, R * 0.17, (236, 96, 96), OL, 0.014, 14)
    cv.circ(fx - R * 0.05, hy + R * 0.11, R * 0.05, (255, 200, 200), None, 0, 8)
    _hat(cv, sp, p, hx, hy, R, t, False)


def _hat(cv, sp, p, hx, hy, R, t, back):
    if _win(p['t'], sp.get('hat_off')):
        return
    red = (214, 34, 44)
    sw = math.sin(p['t'] * 2.2) * 0.08
    side = 1 if t <= 0.2 else -1
    tipx, tipy = hx + side * R * (1.25 + sw), hy - R * (1.05 - sw)
    cv.poly([(hx - R * 0.92, hy - R * 0.5), (hx - R * 0.55, hy - R * 1.2), (hx + R * 0.1, hy - R * 1.45),
             (tipx, tipy), (hx + R * 0.92, hy - R * 0.5)], red, OL, 0.02)
    cv.ell(hx - R * 0.15, hy - R * 1.05, R * 0.3, R * 0.15, shade(red, 1.15), None, 0, -0.3)
    cv.circ(tipx, tipy, R * 0.22, WHITE, OL, 0.014, 14)
    # white fur band
    cv.poly(ell_pts(hx, hy - R * 0.55, R * 1.0, R * 0.2, 0, 22), WHITE, OL, 0.018)
    for k in range(5):
        cv.circ(hx - R * 0.7 + k * R * 0.35, hy - R * 0.55, R * 0.12, (240, 242, 248), None, 0, 8)


def santa_back(cv, sp, p, cx, hipY, topY, bwx, bH, back):
    """behind the body: nothing yet (the beard is part of the head)"""
    return


def santa_front(cv, sp, p, cx, by, bwx, bH, hipY, topY, back):
    """red coat details: white fur down the middle + white hem, black belt with a big gold buckle"""
    t = p['turn']
    mx = cx + t * bwx * 0.12
    # white fur hem at the bottom of the coat
    cv.poly(ell_pts(cx, hipY - bH * 0.02, bwx * 0.47, bH * 0.1, 0, 22), WHITE, OL, 0.016)
    if not back:
        cv.poly([(mx - bwx * 0.07, topY + bH * 0.15), (mx + bwx * 0.07, topY + bH * 0.15), (mx + bwx * 0.07, hipY - bH * 0.05),
                 (mx - bwx * 0.07, hipY - bH * 0.05)], WHITE, OL, 0.012)
    # belt
    yb = hipY - bH * 0.26
    ww = bwx * 0.5 * math.sqrt(max(0.0, 1 - ((yb - by) / (bH * 0.58)) ** 2))
    cv.poly([(cx - ww, yb - 0.07), (cx + ww, yb - 0.07), (cx + ww, yb + 0.07), (cx - ww, yb + 0.07)], (34, 30, 34), OL, 0.012)
    if not back:
        cv.poly([(mx - 0.12, yb - 0.11), (mx + 0.12, yb - 0.11), (mx + 0.12, yb + 0.11), (mx - 0.12, yb + 0.11)], None, (250, 204, 60), 0.035)


HEADS.update(santa=head_santa)
