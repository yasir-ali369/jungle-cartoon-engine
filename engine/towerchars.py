"""Clock Tower cast (EP024 "Don't Look Down!"):
  gorilla - big dark-grey gorilla, light grey face mask with a wide muzzle, heavy brow, small ears, long arms.
            sp: overall=(r,g,b) window-cleaner overalls, cap=(r,g,b) cap with visor, puff=[(t0,t1)] FEAR PUFF (all hair
            stands up, spiky outline) - Bongo's "don't look down" running gag.
  koala   - small round grey koala: huge fluffy round ears with white tufts, big black oval nose, white tummy.
            sp: scarf=(r,g,b) long red scarf (tail flutters), scarf_off=[(t0,t1)] (scarf not worn)
  moose   - tall brown moose: long head with a big droopy nose, wide palmate antlers, dewlap; sp: tophat=True, sash=True (Mayor)
Imported at the end of characters.py (registers HEADS); bodies use the generic body + front/back extras."""
import math
from .canvas import *
from .characters import HEADS, eyes, brows, mouth

KINDS = ('gorilla', 'koala', 'moose')


def _win(t, lst):
    for w in lst or ():
        if w[0] <= t < w[1]:
            return w
    return None


def head_gorilla(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    fur = sp['fur']
    face = sp.get('face', (150, 140, 140))
    pf = _win(p['t'], sp.get('puff'))
    if pf:
        # fear puff: spiky hair all around the head
        u = min(1.0, (p['t'] - pf[0]) / 0.15)
        n = 18
        pts = []
        for k in range(n * 2):
            a = math.pi * 2 * k / (n * 2)
            rr = R * (1.05 if k % 2 else 1.05 + 0.45 * u)
            pts.append((hx + math.cos(a) * rr, hy - R * 0.05 + math.sin(a) * rr))
        cv.poly(pts, shade(fur, 0.9), OL, 0.02)
    # small ears
    for s in (-1, 1):
        cv.circ(hx + s * R * 0.95 + t * R * 0.1, hy, R * 0.22, face, OL, 0.018, 14)
    cv.ell(hx, hy - R * 0.05, R, R * 1.0, fur, OL, 0.024)
    if back:
        _cap(cv, sp, hx, hy, R, t, back)
        return
    fx = hx + t * R * 0.35
    # face mask (heart-ish) + heavy brow
    cv.ell(fx, hy + R * 0.05, R * 0.72, R * 0.66, face, None, 0)
    cv.ell(fx, hy - R * 0.36, R * 0.62, R * 0.17, shade(fur, 1.15), None, 0)
    eyes(cv, sp, p, fx, hy - R * 0.12, R * 0.3, R * 0.22)
    brows(cv, sp, p, fx, hy - R * 0.43, R * 0.32, R * 0.2)
    # wide muzzle with big nostrils
    cv.ell(fx, hy + R * 0.42, R * 0.52, R * 0.36, shade(face, 1.12), OL, 0.016)
    for s in (-1, 1):
        cv.ell(fx + s * R * 0.12, hy + R * 0.28, R * 0.08, R * 0.05, (60, 50, 50), None, 0)
    mouth(cv, p, fx, hy + R * 0.52, R * 0.3)
    _cap(cv, sp, hx, hy, R, t, back)


def _cap(cv, sp, hx, hy, R, t, back):
    c = sp.get('cap')
    if not c:
        return
    cv.poly(ell_pts(hx, hy - R * 0.55, R * 0.82, R * 0.5, 0, 24, math.pi, 2 * math.pi), c, OL, 0.02)
    if not back:
        vx = hx + t * R * 0.55
        cv.ell(vx, hy - R * 0.55, R * 0.62, R * 0.13, shade(c, 0.8), OL, 0.016)
        cv.circ(hx + t * R * 0.3, hy - R * 0.85, R * 0.12, (250, 250, 250), OL, 0.01, 10)


def head_koala(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    fur = sp['fur']
    for s in (-1, 1):
        ex, ey = hx + s * R * 0.92 + t * R * 0.1, hy - R * 0.55
        cv.circ(ex, ey, R * 0.55, fur, OL, 0.022, 22)
        cv.circ(ex + s * R * 0.04, ey + R * 0.04, R * 0.36, (250, 246, 246), None, 0, 18)
        for k in range(5):
            a = -math.pi / 2 + s * (0.4 + k * 0.35)
            cv.line([(ex + math.cos(a) * R * 0.4, ey + math.sin(a) * R * 0.4), (ex + math.cos(a) * R * 0.62, ey + math.sin(a) * R * 0.62)],
                    (250, 250, 252), R * 0.05)
    cv.ell(hx, hy, R * 1.0, R * 0.92, fur, OL, 0.024)
    if back:
        return
    fx = hx + t * R * 0.35
    eyes(cv, sp, p, fx, hy - R * 0.12, R * 0.42, R * 0.24)
    brows(cv, sp, p, fx, hy - R * 0.5, R * 0.42, R * 0.18)
    cv.ell(fx, hy + R * 0.2, R * 0.24, R * 0.32, (50, 46, 50), OL, 0.014)
    cv.ell(fx - R * 0.07, hy + R * 0.08, R * 0.06, R * 0.09, (140, 140, 150), None, 0)
    for s in (-1, 1):
        cv.ell(fx + s * R * 0.55, hy + R * 0.35, R * 0.13, R * 0.08, (250, 170, 180), None, 0)
    mouth(cv, p, fx, hy + R * 0.62, R * 0.22)


def head_moose(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    fur = sp['fur']
    ant = (226, 200, 150)
    # palmate antlers
    for s in (-1, 1):
        bx, by = hx + s * R * 0.55, hy - R * 0.7
        cv.line([(bx, by), (bx + s * R * 0.6, by - R * 0.25)], ant, R * 0.14)
        cv.poly([(bx + s * R * 0.45, by - R * 0.15), (bx + s * R * 1.6, by - R * 0.55), (bx + s * R * 1.75, by - R * 1.0),
                 (bx + s * R * 1.45, by - R * 0.85), (bx + s * R * 1.4, by - R * 1.25), (bx + s * R * 1.1, by - R * 0.95),
                 (bx + s * R * 0.95, by - R * 1.3), (bx + s * R * 0.75, by - R * 0.9), (bx + s * R * 0.5, by - R * 0.5)],
                ant, OL, 0.02)
    for s in (-1, 1):
        cv.ell(hx + s * R * 0.92, hy - R * 0.35, R * 0.28, R * 0.14, fur, OL, 0.016, s * 0.4)
    cv.ell(hx, hy, R * 0.85, R * 0.95, fur, OL, 0.024)
    if not back:
        fx = hx + t * R * 0.35
        # long droopy muzzle
        cv.ell(fx, hy + R * 0.55, R * 0.62, R * 0.48, shade(fur, 1.15), OL, 0.02)
        for s in (-1, 1):
            cv.ell(fx + s * R * 0.2, hy + R * 0.5, R * 0.08, R * 0.12, (60, 40, 30), None, 0)
        eyes(cv, sp, p, fx, hy - R * 0.2, R * 0.34, R * 0.22)
        brows(cv, sp, p, fx, hy - R * 0.55, R * 0.36, R * 0.18)
        mouth(cv, p, fx, hy + R * 0.8, R * 0.26)
    if sp.get('tophat'):
        c = (40, 36, 44)
        cv.poly([(hx - R * 0.45, hy - R * 0.8), (hx + R * 0.45, hy - R * 0.8), (hx + R * 0.4, hy - R * 1.75), (hx - R * 0.4, hy - R * 1.75)],
                c, OL, 0.02)
        cv.poly([(hx - R * 0.45, hy - R * 1.0), (hx + R * 0.45, hy - R * 1.0), (hx + R * 0.45, hy - R * 1.15), (hx - R * 0.45, hy - R * 1.15)],
                (214, 40, 48), None, 0)
        cv.ell(hx, hy - R * 0.8, R * 0.72, R * 0.12, c, OL, 0.016)


def tower_back(cv, sp, p, k, cx, hipY, topY, bwx, bH, back):
    """drawn behind the body (front view) or over it (back view)"""
    t = p['turn']
    if k == 'koala' and sp.get('scarf') and not _win(p['t'], sp.get('scarf_off')) and not back:
        sx = -1 if t > 0.2 else 1
        fl = math.sin(p['t'] * 7) * 0.06
        cv.poly([(cx + sx * bwx * 0.3, topY + 0.04), (cx + sx * (bwx * 0.6 + 0.32), topY + 0.12 + fl),
                 (cx + sx * (bwx * 0.6 + 0.36), topY + 0.24 + fl), (cx + sx * bwx * 0.35, topY + 0.16)], sp['scarf'], OL, 0.012)
    if k == 'moose' and not back:
        cv.ell(cx, hipY - 0.05, bwx * 0.4, 0.12, shade(sp['fur'], 0.85), None, 0)


def tower_front(cv, sp, p, k, cx, by, bwx, bH, hipY, topY, back):
    t = p['turn']
    if k == 'gorilla':
        oc = sp.get('overall')
        if oc:
            cv.poly([(cx - bwx * 0.5, hipY - bH * 0.25), (cx + bwx * 0.5, hipY - bH * 0.25), (cx + bwx * 0.48, hipY + 0.08),
                     (cx - bwx * 0.48, hipY + 0.08)], oc, OL, 0.018)
            if not back:
                bx0 = cx + t * bwx * 0.12
                cv.poly([(bx0 - bwx * 0.25, hipY - bH * 0.2), (bx0 + bwx * 0.25, hipY - bH * 0.2), (bx0 + bwx * 0.23, topY + bH * 0.35),
                         (bx0 - bwx * 0.23, topY + bH * 0.35)], oc, OL, 0.018)
                cv.poly([(bx0 - bwx * 0.15, topY + bH * 0.5), (bx0 + bwx * 0.15, topY + bH * 0.5), (bx0 + bwx * 0.14, topY + bH * 0.72),
                         (bx0 - bwx * 0.14, topY + bH * 0.72)], shade(oc, 0.85), OL, 0.012)
                cv.line([(bx0 - bwx * 0.1, topY + bH * 0.58), (bx0 + bwx * 0.1, topY + bH * 0.58)], (250, 220, 70), 0.03)
                for s in (-1, 1):
                    cv.circ(bx0 + s * bwx * 0.18, topY + bH * 0.42, 0.04, (250, 210, 60), OL, 0.008, 10)
            for s in (-1, 1):
                cv.line([(cx + s * bwx * 0.32, topY + 0.03), (cx + s * bwx * 0.2 + t * bwx * 0.12, topY + bH * 0.42)], shade(oc, 0.8), 0.06)
        elif not back:
            cv.ell(cx + t * bwx * 0.1, by - bH * 0.1, bwx * 0.36, bH * 0.36, sp.get('face', (150, 140, 140)), None, 0)
    if k == 'koala' and not back:
        cv.ell(cx + t * bwx * 0.1, by - bH * 0.08, bwx * 0.36, bH * 0.4, sp['belly'], None, 0)
        if sp.get('scarf') and not _win(p['t'], sp.get('scarf_off')):
            sc = sp['scarf']
            cv.poly([(cx - bwx * 0.45, topY + 0.0), (cx + bwx * 0.45, topY + 0.0), (cx + bwx * 0.42, topY + 0.1), (cx - bwx * 0.42, topY + 0.1)],
                    sc, OL, 0.012)
    if k == 'moose' and sp.get('sash') and not back:
        cv.poly([(cx - bwx * 0.45, topY + 0.05), (cx - bwx * 0.3, topY + 0.02), (cx + bwx * 0.48, hipY - 0.1), (cx + bwx * 0.33, hipY - 0.04)],
                (214, 40, 48), OL, 0.014)
        cv.circ(cx + bwx * 0.05, topY + bH * 0.5, 0.07, (250, 200, 60), OL, 0.01, 12)
        cv.ell(cx, topY + 0.12, bwx * 0.22, 0.14, shade(sp['fur'], 0.9), None, 0)


HEADS.update(gorilla=head_gorilla, koala=head_koala, moose=head_moose)
