"""Sea kit cast (EP021 'The Hippo Who Couldn't Swim'): Inky the Octopus and Pinchy the Crab.
Both are drawn by their own body functions (like the cloud): imported at the end of characters.py."""
import math
from .canvas import *
from .characters import eyes, brows, mouth, draw_prop


def _win(t, lst):
    for w in lst or ():
        if w[0] <= t < w[1]:
            return w
    return None


def _hand(cv, p, side, h, s, k=1.0):
    item = p['hold'].get(side) if p.get('hold') else None
    if item:
        draw_prop(cv, item, h[0] + s * 0.03, h[1] - 0.03, -s * 0.3, k)


def draw_octopus(cv, sp, p):
    """Inky: big round purple head-mantle with the face on it, 8 curly tentacles. The two front tentacles follow the arm
    gestures (they hold items); the other 6 curl and wiggle (faster while walking). sp['ink']=[(t0,t1)] puffs a little
    dark ink cloud behind. sp['point8']=[(t0,t1)] = all 8 tentacles point in 8 different directions (the 'which way?' gag)."""
    t = p['t']
    tu = p['turn']
    back = p['back'] > 0.5
    col = sp['fur']
    dark = shade(col, 0.78)
    H = sp['H']
    R = H * 0.3                 # head radius
    hy = -H + R * 1.05          # head centre
    walk = p['walk'] * (1.0 if p['wamt'] > 0.05 else 0.0)
    eight = _win(t, sp.get('point8'))
    ink = _win(t, sp.get('ink'))
    if ink:
        u = (t - ink[0]) / max(1e-6, ink[1] - ink[0])
        for j in range(7):
            a = j * 0.9
            cv.circ(math.cos(a) * R * (0.6 + 1.2 * u), hy + R * 0.4 + math.sin(a) * R * 0.7 * u - R * 0.4 * u,
                    R * (0.35 + 0.6 * u) * (1 - 0.5 * u), (46, 40, 70), None, 0, 16)
    # 6 back tentacles (below the head, curling out to the sides)
    base_y = hy + R * 0.75
    for j in range(6):
        s = -1 if j < 3 else 1
        q = j % 3
        sw = math.sin(t * 3.2 + j * 1.3 + walk * 1.5) * 0.12
        x0 = s * R * (0.15 + 0.22 * q)
        if eight:
            ang = (j + 1) * math.pi * 2 / 8 + math.pi / 8
            tip = (math.cos(ang) * R * 2.3, base_y - R * 0.3 + math.sin(ang) * R * 1.7)
            ctl = (math.cos(ang) * R * 1.2, base_y - R * 0.2 + math.sin(ang) * R * 0.9)
        else:
            tip = (x0 + s * R * (0.5 + 0.35 * q) + sw, -0.02)
            ctl = (x0 + s * R * (0.1 + 0.2 * q) - sw * 0.5, base_y + (0 - base_y) * 0.5)
        pts = qbez((x0, base_y - R * 0.1), ctl, tip, 12)
        cv.limb(pts, col, R * 0.24, OL, 0.02)
        # curl at the tip
        if not eight:
            cv.line(ell_pts(tip[0] + s * R * 0.08, tip[1] - R * 0.08, R * 0.1, R * 0.08, 0, 10, 0.0, math.pi * 1.6), dark, R * 0.06)
        for k_ in range(3, 11, 3):
            cv.circ(pts[k_][0], pts[k_][1] + R * 0.06, R * 0.045, (250, 200, 220), None, 0, 8)
    # head-mantle
    cv.ell(0, hy, R * 1.02, R * 1.12, col, OL, 0.026)
    cv.ell(-R * 0.35, hy - R * 0.55, R * 0.25, R * 0.18, shade(col, 1.12), None, 0, -0.4)
    for (ox, oy) in ((0.55, -0.6), (0.7, -0.2), (-0.7, -0.1)):
        cv.circ(ox * R, hy + oy * R, R * 0.08, dark, None, 0, 10)
    # two front 'arm' tentacles
    for s, key in ((-1, 'armL'), (1, 'armR')):
        a1, a2 = p[key]
        sx = s * R * 0.62
        shY = hy + R * 0.65
        al = sp['arm']
        e = (sx + s * math.sin(a1) * al * 0.55, shY + math.cos(a1) * al * 0.55)
        h = (e[0] + s * math.sin(a1 + a2) * al * 0.5, e[1] + math.cos(a1 + a2) * al * 0.5)
        if eight:
            ang = (0 if s < 0 else 7) * math.pi * 2 / 8 + math.pi / 8 - (0.4 if s < 0 else -0.4)
            h = (math.cos(ang) * R * 2.3 * (-1 if s < 0 else 1), base_y - R * 1.2)
            e = ((sx + h[0]) / 2, (shY + h[1]) / 2 - R * 0.2)
        cv.limb([(sx, shY), e, h], col, R * 0.22, OL, 0.02)
        cv.circ(h[0], h[1], R * 0.13, col, OL, 0.016, 12)
        _hand(cv, p, 'L' if s < 0 else 'R', h, s)
    if back:
        return
    fx = tu * R * 0.3
    eyes(cv, sp, p, fx, hy + R * 0.05, R * 0.4, R * 0.27, R * 0.33)
    brows(cv, sp, p, fx, hy - R * 0.45, R * 0.42, R * 0.2)
    for s_ in (-1, 1):
        cv.ell(fx + s_ * R * 0.72, hy + R * 0.42, R * 0.17, R * 0.1, (250, 150, 190), None, 0)
    mouth(cv, p, fx, hy + R * 0.6, R * 0.3)


def draw_crab(cv, sp, p):
    """Pinchy: wide red-orange shell body, eyes on two stalks, 6 little pointy legs that tap sideways, two BIG claws on the
    arms (follow arm gestures). sp['pinch']=[(t0,t1)] snaps the claws open/shut fast."""
    t = p['t']
    tu = p['turn']
    back = p['back'] > 0.5
    col = sp['fur']
    H = sp['H']
    W = sp['bw']
    by = -H * 0.48
    walk = p['walk'] * (1.0 if p['wamt'] > 0.05 else 0.0)
    # legs (3 each side)
    for s in (-1, 1):
        for j in range(3):
            ph = math.sin(walk * 2 + j * 1.6 + (0 if s < 0 else 1.5)) * 0.06
            x0 = s * W * (0.55 + 0.1 * j)
            knee = (s * W * (0.95 + 0.12 * j), by - H * 0.05 + ph)
            foot = (s * W * (1.05 + 0.14 * j) + ph, 0.0)
            cv.limb([(x0, by + H * 0.05), knee, foot], shade(col, 0.88), H * 0.05, OL, 0.012)
    # body shell
    cv.ell(0, by, W, H * 0.3, col, OL, 0.024)
    cv.ell(-W * 0.3, by - H * 0.14, W * 0.3, H * 0.08, shade(col, 1.15), None, 0, -0.2)
    for j in range(5):
        cv.circ(-W * 0.6 + j * W * 0.3, by - H * 0.2 + abs(j - 2) * H * 0.04, H * 0.025, shade(col, 0.75), None, 0, 8)
    # eye stalks
    fx = tu * W * 0.15
    ey = by - H * 0.62
    for s in (-1, 1):
        cv.limb([(fx + s * W * 0.18, by - H * 0.22), (fx + s * W * 0.24, ey)], col, H * 0.06, OL, 0.012)
    # claws (arms)
    pin = _win(t, sp.get('pinch'))
    for s, key in ((-1, 'armL'), (1, 'armR')):
        a1, a2 = p[key]
        sx = s * W * 0.8
        shY = by - H * 0.05
        al = sp['arm']
        e = (sx + s * math.sin(a1) * al * 0.5, shY + math.cos(a1) * al * 0.5)
        h = (e[0] + s * math.sin(a1 + a2) * al * 0.5, e[1] + math.cos(a1 + a2) * al * 0.5)
        cv.limb([(sx, shY), e, h], col, H * 0.07, OL, 0.012)
        open_ = 0.45 + (0.35 * abs(math.sin(t * 22)) if pin else 0.1 * math.sin(t * 2 + s))
        cR = H * 0.17
        ang = math.atan2(h[1] - e[1], h[0] - e[0])
        cv.push(); cv.tr(h[0], h[1]); cv.rot(ang)
        cv.poly(ell_pts(cR * 0.6, -cR * 0.15, cR * 0.9, cR * 0.55, 0, 16, math.pi + open_ * 0.5, 2 * math.pi + 0.2) + [(0, 0)],
                shade(col, 1.05), OL, 0.014)
        cv.poly(ell_pts(cR * 0.55, cR * 0.2, cR * 0.75, cR * 0.4, 0, 14, -0.2, math.pi - open_ * 0.6) + [(0, 0)],
                shade(col, 0.95), OL, 0.014)
        cv.pop()
        _hand(cv, p, 'L' if s < 0 else 'R', h, s, 0.8)
    if back:
        return
    q = dict(p)
    eyes(cv, sp, q, fx, ey, W * 0.24, H * 0.1, H * 0.12)
    brows(cv, sp, p, fx, ey - H * 0.16, W * 0.24, H * 0.08)
    mouth(cv, p, fx, by + H * 0.05, W * 0.3)
