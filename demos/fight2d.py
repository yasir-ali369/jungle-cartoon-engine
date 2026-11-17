"""DEMO (2D): CHEETAH vs LION - a 1-minute savanna fight, semi-realistic 2D, turn-taking attacks, no blood.
python fight2d.py sheet 1,5,9 out.png | python fight2d.py frames i0 i1 outdir"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/jungle-cartoon-engine')
from engine import canvas as C
from engine.canvas import Cv

LW, LH = 1280, 720
SS = 2.0
C.configure(SS)
FPS = 30
DUR = 61.0
GY = 600                                     # ground line (logical px)
OL = (36, 24, 18)
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def ss(u):
    u = 0.0 if u < 0 else 1.0 if u > 1 else u
    return u * u * (3 - 2 * u)


def track(keys):
    """keys: [(t, value)] -> smooth function"""
    def f(t):
        if t <= keys[0][0]:
            return keys[0][1]
        for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
            if t < t1:
                return v0 + (v1 - v0) * ss((t - t0) / max(1e-6, t1 - t0))
        return keys[-1][1]
    return f


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


# ------------------------------------------------------------------ species
LION = dict(SH=1.18, L=1.95, col=(204, 152, 86), belly=(232, 204, 150), dark=(150, 104, 56), muz=(236, 214, 170),
            top=(0.26, 0.21, 0.29), bot=(0.24, 0.27, 0.36), hr=0.27, mane=(122, 66, 30), mane2=(160, 92, 40),
            tail=1.0, tuft=(70, 42, 24), eye=(214, 160, 50))
CHEE = dict(SH=0.88, L=1.32, col=(226, 182, 106), belly=(246, 232, 206), dark=(176, 132, 70), muz=(246, 236, 220),
            top=(0.18, 0.13, 0.21), bot=(0.17, 0.09, 0.33), hr=0.16, spots=True, tail=0.85, tuft=(250, 248, 240), eye=(230, 170, 50))


def rotp(p, c, a):
    """rotate point p around c by a (a>0 lifts the +x side up; y is negative-up)"""
    dx, dy = p[0] - c[0], p[1] - c[1]
    ca, sa = math.cos(a), math.sin(a)
    return (c[0] + dx * ca + dy * sa, c[1] + dy * ca - dx * sa)


def seg_poly(cv, p0, p1, w0, w1, col, ol=OL, olw=0.012):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1e-6
    nx, ny = -dy / L, dx / L
    pts = [(p0[0] + nx * w0, p0[1] + ny * w0), (p1[0] + nx * w1, p1[1] + ny * w1), (p1[0] - nx * w1, p1[1] - ny * w1),
           (p0[0] - nx * w0, p0[1] - ny * w0)]
    cv.poly(pts, col, ol, olw)
    cv.circ(p1[0], p1[1], w1, col, None, 0)
    cv.circ(p0[0], p0[1], w0, col, None, 0)


def leg(cv, root, angs, lens, widths, col, sp, claws=False, ol=OL):
    """chain of segments: angs measured from straight down, + = towards the back (-x)"""
    pts = [root]
    a = 0.0
    for ang, ln in zip(angs, lens):
        a = ang
        p = pts[-1]
        pts.append((p[0] - math.sin(a) * ln, p[1] + math.cos(a) * ln))
    for i in range(len(pts) - 1):
        seg_poly(cv, pts[i], pts[i + 1], widths[i], widths[i + 1], col, ol)
    pw = (pts[-1][0] + 0.02 * sp['SH'] * (1 if True else -1), pts[-1][1])
    cv.ell(pts[-1][0] + sp['SH'] * 0.05, pts[-1][1] - sp['SH'] * 0.01, sp['SH'] * 0.08, sp['SH'] * 0.045, col, ol, 0.012,
           rot=-angs[-1] * 0.4)
    if claws:
        for k in range(3):
            cx = pts[-1][0] + sp['SH'] * (0.08 + 0.025 * k)
            cy = pts[-1][1] - sp['SH'] * 0.03 + 0.01 * k
            cv.line([(cx, cy), (cx + sp['SH'] * 0.05, cy + sp['SH'] * 0.03)], (250, 248, 236), sp['SH'] * 0.012)
    return pts


def cat(cv, sp, P, cam, t):
    SH, L = sp['SH'], sp['L']
    sc = cam['scale']
    x = P['x']
    sx = LW / 2 + (x - cam['x']) * sc + cam['sx']
    sy = GY - P['lift'] * sc + cam['sy']
    # ground shadow
    if P['lift'] < 2.5:
        sh = max(0.3, 1 - P['lift'] / 2.0)
        cv.ell(sx, GY + 6 + cam['sy'], L * 0.55 * sc * sh, 9 * sh, (120, 96, 58), None, 0)
    cv.push()
    cv.tr(sx, sy)
    cv.sc(sc * P['facing'], sc)
    cr = P['crouch']
    S = (L * 0.28, -SH * (0.8 - 0.22 * cr))
    Hp = (-L * 0.3, -SH * (0.76 - 0.12 * cr))
    piv = Hp
    rear = P['rear']
    ra = rear * 1.0 + P['tilt']
    S = rotp(S, piv, ra)
    Hp2 = Hp
    if P['spin']:
        cv.tr(0, -SH * 0.5)
        cv.rot(-P['spin'])
        cv.tr(0, SH * 0.5)
    ux, uy = S[0] - Hp2[0], S[1] - Hp2[1]
    ln = math.hypot(ux, uy)
    ux, uy = ux / ln, uy / ln
    nx, ny = uy, -ux                                   # 'up' normal of the spine
    col, bel, dark = sp['col'], sp['belly'], sp['dark']
    far = shade(col, 0.8)
    ph, ga = P['gait'], P['gamp']
    st = P['stretch']

    def front_angs(phase, swipe=0.0):
        a1 = 0.12 + 0.55 * math.sin(phase) * ga
        a2 = -0.15 + 0.35 * max(0, math.cos(phase)) * ga
        a3 = -0.6
        if rear > 0.01:
            a1 = a1 * (1 - rear) + (-1.9 - 0.4 * math.sin(t * 7 + phase)) * rear - ra * 0.0
            a2 = a2 * (1 - rear) + (-0.6) * rear
        if st > 0:
            a1 = a1 * (1 - st) + (-1.35) * st
            a2 = a2 * (1 - st) + (-1.2) * st
        if swipe > 0:
            a1 = a1 * (1 - swipe) + (-1.9) * swipe
            a2 = a2 * (1 - swipe) + (-1.75) * swipe
            a3 = -1.9
        return (a1 - ra, a2 - ra, a3 - ra * 0.5)

    def back_angs(phase):
        a1 = -0.5 + 0.5 * math.sin(phase) * ga - 0.35 * cr
        a2 = 0.75 - 0.2 * max(0, -math.cos(phase)) * ga + 0.5 * cr
        a3 = -0.2
        if rear > 0.01:
            a1 = a1 * (1 - rear) + (-0.2) * rear
            a2 = a2 * (1 - rear) + 0.35 * rear
        if st > 0:
            a1 = a1 * (1 - st) + 1.2 * st
            a2 = a2 * (1 - st) + 1.5 * st
        return (a1, a2, a3)

    FL = (0.42 * SH, 0.36 * SH, 0.16 * SH)
    FW = (0.19 * SH, 0.1 * SH, 0.07 * SH, 0.06 * SH)
    BL = (0.4 * SH, 0.44 * SH, 0.22 * SH)
    BW = (0.25 * SH, 0.12 * SH, 0.07 * SH, 0.06 * SH)
    # far legs
    leg(cv, (Hp2[0] + 0.05, Hp2[1] + 0.05 * SH), back_angs(ph + math.pi), BL, BW, far, sp)
    leg(cv, (S[0] - 0.04, S[1] + 0.1 * SH), front_angs(ph + math.pi, P['swipe2']), FL, FW, far, sp, claws=P['swipe2'] > 0.3)
    # tail
    tl = sp['tail']
    wag = P['tail']
    base = (Hp2[0] - nx * 0.0 - ux * 0.22 * SH, Hp2[1] - uy * 0.22 * SH - 0.05 * SH)
    pts = [base]
    for k in range(1, 9):
        u = k / 8
        pts.append((base[0] - tl * 0.85 * u, base[1] + tl * (0.55 * u - 0.75 * u * u) * (0.6 + 0.4 * math.sin(wag)) +
                    0.15 * math.sin(t * 3 + u * 3) * u - 0.3 * u * u * math.cos(wag)))
    for i in range(len(pts) - 1):
        w0 = SH * (0.055 - 0.03 * i / 8)
        w1 = SH * (0.055 - 0.03 * (i + 1) / 8)
        c_ = col
        if sp.get('spots') and i >= 5:
            c_ = (40, 30, 26) if i % 2 else col
        seg_poly(cv, pts[i], pts[i + 1], w0, w1, c_, OL, 0.01)
    cv.circ(pts[-1][0], pts[-1][1], SH * 0.06, sp['tuft'], OL, 0.012)
    # torso
    tops, bots = sp['top'], sp['bot']

    def prof(vals, s):
        if s < 0.5:
            return vals[0] + (vals[1] - vals[0]) * ss(s / 0.5)
        return vals[1] + (vals[2] - vals[1]) * ss((s - 0.5) / 0.5)
    up, dn = [], []
    n_ = 18
    for i in range(n_ + 1):
        s = i / n_
        cx_ = Hp2[0] + (S[0] - Hp2[0]) * s
        cy_ = Hp2[1] + (S[1] - Hp2[1]) * s
        up.append((cx_ + nx * prof(tops, s) * SH, cy_ + ny * prof(tops, s) * SH))
        dn.append((cx_ - nx * prof(bots, s) * SH, cy_ - ny * prof(bots, s) * SH))
    cv.circ(Hp2[0], Hp2[1], SH * tops[0] * 1.05, col, OL, 0.012)
    cv.circ(S[0], S[1] - ny * 0.0, SH * tops[2] * 1.12, col, OL, 0.012)
    cv.poly(up + dn[::-1], col, OL, 0.012)
    # belly shade + back highlight (volume)
    bl = [(p[0] * 0.55 + q[0] * 0.45, p[1] * 0.55 + q[1] * 0.45) for p, q in zip(dn, up)]
    cv.poly(dn[2:-2] + bl[2:-2][::-1], shade(col, 0.88), None, 0)
    hl = [(p[0] * 0.8 + q[0] * 0.2, p[1] * 0.8 + q[1] * 0.2) for p, q in zip(up, dn)]
    cv.poly(up[3:-3] + hl[3:-3][::-1], shade(col, 1.08), None, 0)
    cv.poly(dn[4:-3] + [(p[0] * 0.8 + q[0] * 0.2, p[1] * 0.8 + q[1] * 0.2) for p, q in zip(dn, up)][4:-3][::-1], bel, None, 0)
    if sp.get('spots'):
        rng = np.random.RandomState(7)
        for k in range(70):
            s = rng.rand() * 1.05 - 0.02
            h = rng.rand() * 1.6 - 0.75
            cx_ = Hp2[0] + (S[0] - Hp2[0]) * s
            cy_ = Hp2[1] + (S[1] - Hp2[1]) * s
            hh = (prof(tops, max(0, min(1, s))) if h > 0 else -prof(bots, max(0, min(1, s))) * 0.75) * abs(h) * 0.85
            cv.circ(cx_ + nx * hh * SH, cy_ + ny * hh * SH, SH * (0.018 + 0.01 * rng.rand()), (36, 28, 24), None, 0, n=8)
    # near legs
    leg(cv, (Hp2[0] - 0.03, Hp2[1] + 0.06 * SH), back_angs(ph), BL, BW, col, sp)
    fpts = leg(cv, (S[0] + 0.02, S[1] + 0.12 * SH), front_angs(ph, P['swipe']), FL, FW, col, sp, claws=P['swipe'] > 0.3)
    # neck + head
    hr = sp['hr']
    ht = P['head'] + ra * 0.85
    neck0 = (S[0] + ux * 0.1 * SH + nx * 0.12 * SH, S[1] + uy * 0.1 * SH + ny * 0.12 * SH)
    hd = (neck0[0] + math.cos(ht) * 0.22 * L * (0.8 if sp is LION else 1.0), neck0[1] - math.sin(ht) * 0.22 * L - 0.04 * SH)
    if 'mane' in sp:
        mpts = []
        mc = (hd[0] - hr * 0.55, hd[1] + hr * 0.25)
        for k in range(28):
            a = k * 2 * math.pi / 28
            rr = hr * (1.75 if k % 2 else 1.35) * (1.0 + 0.06 * math.sin(t * 2 + k))
            mpts.append((mc[0] + math.cos(a) * rr * 1.05, mc[1] + math.sin(a) * rr))
        cv.poly(mpts, sp['mane'], OL, 0.012)
        cv.poly([(neck0[0] - 0.25 * SH, neck0[1] + 0.05 * SH), mc, (hd[0] - hr * 0.2, hd[1] + hr * 1.3), (neck0[0] - 0.1 * SH, neck0[1] + 0.35 * SH)],
                sp['mane'], None, 0)
        inner = [(mc[0] + math.cos(k * 2 * math.pi / 20) * hr * (1.15 if k % 2 else 0.95), mc[1] + math.sin(k * 2 * math.pi / 20) * hr * (1.1 if k % 2 else 0.9))
                 for k in range(20)]
        cv.poly(inner, sp['mane2'], None, 0)
    else:
        seg_poly(cv, neck0, hd, 0.17 * SH, hr * 0.8, col, OL, 0.012)
    head(cv, sp, hd, hr, P, t, ht)
    cv.pop()


def head(cv, sp, hd, hr, P, t, ht):
    cv.push()
    cv.tr(hd[0], hd[1])
    cv.rot(-(ht * 0.45))
    col, muz = sp['col'], sp['muz']
    jaw = P['jaw']
    ears = P['ears']
    # ear (round, flattens back when angry)
    ea = 0.4 + 1.1 * ears
    ex, ey = -hr * 0.35, -hr * 0.62
    cv.push()
    cv.tr(ex, ey)
    cv.rot(ea)
    cv.ell(0, -hr * 0.22, hr * 0.24, hr * 0.32, col, OL, 0.012)
    cv.ell(0, -hr * 0.18, hr * 0.13, hr * 0.2, shade(col, 0.55) if 'mane' in sp else (40, 30, 26), None, 0)
    cv.pop()
    # lower jaw (opens) + mouth inside + teeth + tongue
    ja = jaw * 0.85
    hinge = (hr * 0.05, hr * 0.38)
    lj = [rotp(p, hinge, -ja) for p in [(hr * 0.0, hr * 0.32), (hr * 1.1, hr * 0.42), (hr * 1.05, hr * 0.62), (hr * 0.15, hr * 0.62)]]
    if jaw > 0.05:
        cv.poly([hinge, (hr * 1.18, hr * 0.38), lj[1], lj[2], lj[3]], (110, 24, 32), OL, 0.01)
        tg = [rotp(p, hinge, -ja * 0.8) for p in [(hr * 0.2, hr * 0.48), (hr * 0.9, hr * 0.5), (hr * 0.85, hr * 0.6), (hr * 0.25, hr * 0.58)]]
        cv.poly(tg, (226, 100, 120), None, 0)
        for fx in (hr * 0.95, hr * 0.7):        # upper fangs
            cv.poly([(fx, hr * 0.36), (fx + hr * 0.1, hr * 0.36), (fx + hr * 0.04, hr * 0.36 + hr * 0.24 * min(1, jaw * 2))], (252, 250, 240), OL, 0.006)
        for fx in (hr * 0.9, hr * 0.65):        # lower fangs
            b = rotp((fx, hr * 0.44), hinge, -ja)
            tip = rotp((fx + hr * 0.04, hr * 0.44 - hr * 0.2), hinge, -ja)
            b2 = rotp((fx + hr * 0.09, hr * 0.44), hinge, -ja)
            cv.poly([b, b2, tip], (252, 250, 240), OL, 0.006)
    cv.poly(lj, muz, OL, 0.012)
    # skull + forehead + muzzle
    cv.ell(0, 0, hr * 0.98, hr * 0.78, col, OL, 0.012)
    cv.ell(hr * 0.72, hr * 0.2, hr * 0.56, hr * 0.32, muz, OL, 0.012, rot=-0.08)
    cv.ell(hr * 0.1, hr * 0.28, hr * 0.45, hr * 0.3, shade(col, 1.06), None, 0)
    # snarl wrinkles when the mouth is open
    if jaw > 0.3:
        for k in range(3):
            cv.line([(hr * (0.5 + 0.12 * k), hr * 0.02), (hr * (0.58 + 0.12 * k), hr * 0.12)], OL, hr * 0.03)
    # nose
    cv.poly([(hr * 1.08, -hr * 0.02), (hr * 1.3, hr * 0.02), (hr * 1.24, hr * 0.15), (hr * 1.1, hr * 0.12)], (70, 40, 40) if 'mane' in sp else (30, 24, 24), OL, 0.008)
    # eye: amber, angry brow
    ex, ey = hr * 0.42, -hr * 0.18
    cv.ell(ex, ey, hr * 0.17, hr * 0.1, sp['eye'], OL, 0.01, rot=0.15)
    cv.ell(ex + hr * 0.03, ey, hr * 0.04, hr * 0.08, (20, 16, 14), None, 0)
    cv.circ(ex + hr * 0.07, ey - hr * 0.04, hr * 0.025, (255, 255, 240), None, 0)
    cv.line([(ex - hr * 0.22, ey - hr * 0.2 - 0.02 * hr), (ex + hr * 0.2, ey - hr * 0.08)], shade(col, 0.5), hr * 0.06)
    if 'spots' in sp:            # cheetah tear line + face spots
        cv.line([(ex + hr * 0.12, ey + hr * 0.06), (hr * 0.7, hr * 0.22), (hr * 0.82, hr * 0.42)], (30, 24, 22), hr * 0.07)
        for (a, b) in ((-0.2, -0.45), (0.05, -0.55), (-0.5, -0.2), (0.25, -0.5), (-0.45, 0.1)):
            cv.circ(hr * a, hr * b, hr * 0.045, (36, 28, 24), None, 0, n=8)
    # whisker dots + whiskers
    for k in range(3):
        cv.line([(hr * 0.85, hr * (0.22 + 0.06 * k)), (hr * 1.45, hr * (0.12 + 0.1 * k))], (250, 248, 240), hr * 0.015)
    cv.pop()


# ------------------------------------------------------------------ choreography (x in metres; lion starts right facing left)
def KF(*k):
    return track(list(k))


CH = dict(
    x=KF((0, -4.6), (4.0, -4.6), (8.5, -1.6), (10.4, -1.6), (10.9, 0.25), (11.4, 0.25), (12.0, -1.5), (15.4, -1.5), (16.4, -2.5),
         (19.1, -2.5), (19.4, -2.9), (20.0, -2.9), (21.2, 1.7), (21.6, 1.7), (21.9, 1.25), (22.3, 1.6), (24.9, 1.6), (25.8, 2.9),
         (29.6, 2.9), (30.2, 1.35), (36.1, 1.35), (36.9, 3.6), (40.0, 3.6), (40.6, -2.8), (41.2, 3.4), (41.8, -2.6), (42.4, 3.2),
         (43.0, -1.9), (43.4, -0.65), (43.9, -2.2), (46.0, -2.2), (49.0, -3.0), (52.4, -3.0), (55.4, -14.0)),
    lift=KF((0, 0), (20.0, 0), (20.6, 1.9), (21.2, 0), (36.1, 0), (36.5, 0.6), (36.9, 0), (40.0, 0), (40.3, 1.7), (40.6, 0), (40.9, 1.7), (41.2, 0), (41.5, 1.7), (41.8, 0), (42.1, 1.7), (42.4, 0), (42.7, 1.6), (43.0, 0)),
    facing=KF((0, 1), (22.2, 1), (22.3, -1), (40.0, -1), (40.05, 1), (40.59, 1), (40.6, -1), (41.19, -1), (41.2, 1), (41.79, 1), (41.8, -1),
              (42.39, -1), (42.4, 1), (42.99, 1), (43.0, -1), (43.05, 1), (52.3, 1), (52.4, -1)),
    crouch=KF((0, 0.35), (8.5, 0.35), (10.0, 0.35), (10.4, 0.9), (10.6, 0.2), (14.7, 0.2), (14.9, 1.0), (15.5, 1.0), (15.8, 0.3),
              (19.0, 0.3), (19.8, 0.8), (20.0, 0.0), (21.2, 0.6), (21.6, 0.2), (26.4, 0.2), (26.8, 0.5), (30.0, 0.0), (37.0, 0.6),
              (38.5, 0.3), (46.0, 0.3), (47.0, 0.9), (52.0, 0.9), (52.4, 0.2)),
    gamp=KF((0, 0), (4.0, 0), (4.2, 0.7), (8.3, 0.7), (8.5, 0), (40.0, 0), (40.05, 1.3), (43.3, 1.3), (43.5, 0), (52.4, 0), (52.6, 1.5),
            (56.0, 1.5)),
    gfreq=KF((0, 6.0), (40.0, 6.0), (40.05, 22.0), (52.4, 22.0)),
    swipe=KF((0, 0), (10.8, 0), (11.0, 1.0), (11.3, 0), (30.4, 0), (30.6, 1), (30.9, 0), (31.6, 0), (31.8, 1), (32.1, 0), (32.8, 0),
             (33.0, 1), (33.3, 0), (43.2, 0), (43.4, 1), (43.7, 0)),
    swipe2=KF((0, 0),),
    jaw=KF((0, 0), (2.2, 0), (2.4, 0.8), (3.8, 0.8), (4.0, 0.2), (6.0, 0.2), (6.2, 0.7), (6.9, 0.7), (7.1, 0.0), (8.6, 0.0), (8.8, 0.6),
           (9.2, 0.6), (9.4, 0.0), (11.0, 0), (11.1, 0.6), (11.4, 0.0), (16.8, 0), (17.0, 0.5), (18.4, 0.5), (18.6, 0.0), (21.7, 0),
           (21.9, 0.9), (22.1, 0.2), (27.0, 0.2), (27.2, 0.8), (28.5, 0.8), (28.7, 0.1), (30.4, 0.1), (30.6, 0.9), (33.4, 0.9), (33.6, 0.1),
           (47.0, 0.1), (47.2, 0.5), (49.0, 0.5), (49.2, 0.0)),
    head=KF((0, -0.2), (8.5, -0.2), (8.6, 0.0), (19.0, 0.0), (20.2, 0.0)),
    ears=KF((0, 0.3), (2.2, 1.0), (4.0, 0.6), (10.0, 0.8), (46.5, 0.8), (47.0, 1.0), (52.0, 1.0), (52.4, 0.3)),
    rear=KF((0, 0), (30.0, 0), (30.4, 0.95), (33.6, 0.95), (34.0, 0)),
    stretch=KF((0, 0), (20.0, 0), (20.2, 1.0), (21.0, 1.0), (21.2, 0), (52.4, 0), (52.6, 0.6), (56.0, 0.6)),
    spin=KF((0, 0), (15.6, 0), (16.4, -2 * math.pi), (16.41, 0), (25.0, 0), (25.9, -2 * math.pi), (25.91, 0)),
    tilt=KF((0, 0),),
    tail=KF((0, 0.0), (61, 0.0)),
)
LI = dict(
    x=KF((0, 4.6), (4.0, 4.6), (8.5, 1.6), (14.2, 1.6), (15.0, -0.95), (19.4, -0.95), (19.6, -1.4), (20.0, -1.0), (22.2, -1.0),
         (24.0, -0.1), (25.6, 0.8), (29.6, 0.8), (30.2, 0.55), (36.6, 0.55), (40.0, 0.4), (43.6, 0.4), (44.0, 0.1), (52.4, 0.1),
         (53.0, 0.6), (55.0, 3.2), (56.0, 3.6)),
    lift=KF((0, 0), (21.9, 0), (22.1, 0.35), (22.4, 0)),
    facing=KF((0, -1), (22.4, -1), (22.5, 1)),
    crouch=KF((0, 0.25), (8.5, 0.25), (14.0, 0.25), (14.2, 0.5), (14.4, 0.1), (24.0, 0.1), (25.6, 0.5), (26.0, 0.1), (43.6, 0.1),
              (43.8, 0.7), (45.0, 0.7), (46.0, 0.0)),
    gamp=KF((0, 0), (4.0, 0), (4.2, 0.6), (8.3, 0.6), (8.5, 0), (14.2, 0), (14.3, 1.1), (14.9, 1.1), (15.0, 0), (22.4, 0), (22.6, 0.6),
            (23.8, 0.6), (24.0, 0), (52.4, 0), (52.6, 1.1), (54.4, 1.1), (55.4, 0.4), (56.0, 0)),
    gfreq=KF((0, 5.0), (52.4, 5.0), (52.6, 9.0)),
    swipe=KF((0, 0), (14.8, 0), (15.0, 1.0), (15.4, 0), (31.0, 0), (31.2, 1), (31.5, 0), (32.2, 0), (32.4, 1), (32.7, 0), (35.8, 0),
             (36.0, 1.0), (36.3, 0)),
    swipe2=KF((0, 0), (25.1, 0), (25.3, 0.0)),
    jaw=KF((0, 0), (0.3, 1.0), (1.9, 1.0), (2.1, 0.1), (4.6, 0.1), (4.8, 0.6), (5.6, 0.6), (5.8, 0.0), (9.2, 0.0), (9.4, 0.7), (10.0, 0.7),
           (10.2, 0.0), (12.3, 0), (12.5, 1.0), (13.6, 1.0), (13.8, 0.0), (14.8, 0), (15.0, 0.8), (15.5, 0.0), (22.0, 0), (22.1, 0.9),
           (22.5, 0.0), (24.2, 0), (24.5, 1.0), (25.4, 1.0), (25.6, 0.0), (27.8, 0), (28.0, 0.8), (29.4, 0.8), (29.6, 0.0),
           (31.0, 0.1), (31.2, 0.9), (34.0, 0.9), (34.2, 0.0), (38.4, 0), (38.6, 1.0), (39.8, 1.0), (40.0, 0.0), (43.6, 0), (43.7, 0.8),
           (44.3, 0.0), (46.3, 0), (46.6, 1.0), (49.4, 1.0), (49.6, 0.0), (56.0, 0), (56.3, 1.0), (58.5, 1.0), (58.8, 0.0)),
    head=KF((0, 0.0), (11.1, 0.0), (11.25, 0.5), (11.8, 0.2), (12.5, 0.15), (13.8, 0.0), (20.2, 0.0), (20.6, 0.9), (21.2, 0.0),
            (40.0, 0.0), (40.3, 0.3), (40.9, -0.3), (41.5, 0.3), (42.1, -0.3), (42.7, 0.2), (43.3, 0.0), (46.5, 0.0), (46.8, 0.35),
            (49.4, 0.35), (49.8, 0.0), (56.2, 0.0), (56.5, 0.4), (58.6, 0.4)),
    ears=KF((0, 0.6), (13.8, 0.8)),
    rear=KF((0, 0), (24.0, 0), (24.6, 1.0), (25.2, 1.0), (25.6, 0), (30.0, 0), (30.4, 0.9), (34.0, 0.9), (34.4, 0)),
    stretch=KF((0, 0),),
    spin=KF((0, 0),),
    tilt=KF((0, 0), (43.6, 0), (43.8, -0.12), (45.5, -0.12), (46.0, 0)),
    tail=KF((0, 0.0),),
)


CONTACT = []          # (t, x) moments where the bodies touch -> bump sound + dust


def extent(P, sp, towards):
    """how far the body reaches towards the other animal (chest+head in front, hips behind)"""
    if P['facing'] == towards:
        return (0.28 * sp['L'] + sp['top'][2] * sp['SH'] + 0.22 * sp['SH'] * 1.2) * (1 - 0.45 * P['rear'])
    return 0.3 * sp['L'] + 0.42 * sp['SH']


def both(t):
    """the two cats never pass through each other: on the ground the cheetah is stopped at body distance"""
    ch, li = pose(CH, t, CHEE), pose(LI, t, LION)
    if ch['lift'] < 0.9:
        dx = ch['x'] - li['x']
        side = 1 if dx >= 0 else -1
        if 20.0 <= t < 21.4 or 40.0 <= t < 43.1:
            side = 1 if pose(CH, t + 0.15, CHEE)['x'] > li['x'] else -1
        dmin = extent(ch, CHEE, -side) + extent(li, LION, side)
        if abs(dx) < dmin:
            ch['x'] = li['x'] + side * dmin
            ch['touch'] = True
    return ch, li


def pose(tr, t, sp):
    P = {k: f(t) for k, f in tr.items()}
    P['facing'] = 1 if P['facing'] >= 0 else -1
    P['gait'] = t * P['gfreq']
    P['tail'] = 0.6 * math.sin(t * (1.5 if P['gamp'] < 0.5 else 4))
    return P


# ------------------------------------------------------------------ camera
SHAKE = [(11.15, 0.35, 6), (15.2, 0.3, 5), (25.6, 0.6, 14), (31.2, 0.25, 5), (32.4, 0.25, 5), (36.05, 0.4, 10), (43.45, 0.35, 7),
         (46.6, 2.8, 9), (21.2, 0.3, 6), (36.9, 0.3, 6)]
CAMK = [  # (t, mode, value)  modes: ('on', 'ch'|'li'|'mid', scale, dy)
    (0.0, 'li_head', 520), (2.2, 'ch_head', 560), (4.0, 'mid', 150), (8.5, 'ch_head', 430), (9.2, 'li_head', 430), (10.0, 'mid', 230),
    (12.2, 'li_head', 380), (14.0, 'mid', 220), (16.6, 'ch_head', 420), (18.6, 'mid', 190), (20.0, 'mid', 170), (21.6, 'mid', 230),
    (24.0, 'mid', 210), (26.8, 'ch_head', 420), (28.0, 'li_head', 400), (29.6, 'mid', 195), (34.0, 'mid', 220), (37.4, 'ch', 280),
    (38.4, 'li_head', 380), (40.0, 'mid', 150), (43.3, 'mid', 230), (46.3, 'li_head', 470), (49.4, 'ch_head', 430), (50.6, 'mid', 190),
    (52.4, 'mid', 140), (56.0, 'li_head', 360), (58.8, 'mid', 150)]


def camera(t):
    cur = CAMK[0]
    for k in CAMK:
        if t >= k[0]:
            cur = k
    ch, li = both(t)
    mode, scale = cur[1], cur[2]
    if mode == 'mid':
        lo, hi = min(ch['x'], li['x']), max(ch['x'], li['x'])
        if t >= 52.4 and t < 56.0:
            hi = min(hi, lo + 9)
        cx = (lo + hi) / 2
        scale = min(scale, LW * 0.8 / max(1.0, hi - lo + 2.6))
        cy = 0
    elif mode in ('ch', 'li'):
        P = ch if mode == 'ch' else li
        cx, cy = P['x'], 0
    else:
        P, sp = (ch, CHEE) if mode == 'ch_head' else (li, LION)
        cx = P['x'] + P['facing'] * sp['L'] * 0.55
        cy = sp['SH'] * 0.9 + P['lift']
    sx = sy = 0.0
    for (ts, dur, amp) in SHAKE:
        if ts <= t < ts + dur:
            k = 1 - (t - ts) / dur
            sx += amp * k * math.sin(t * 90)
            sy += amp * k * math.cos(t * 77)
    return dict(x=cx, scale=scale, sx=sx, sy=sy + cy * scale * 0.85 - (0 if mode == 'mid' else 40))


# ------------------------------------------------------------------ background
def background(img, cv, cam, t):
    W, H = img.size
    yy = np.linspace(0, 1, H)[:, None]
    top = np.array([236, 150, 80])
    bot = np.array([252, 222, 160])
    sky = (1 - yy) * top + yy * bot
    arr = np.repeat(sky[:, None, :], W, axis=1).astype(np.uint8)
    img.paste(Image.fromarray(arr.reshape(H, W, 3)))
    gy = GY + cam['sy']
    par = lambda k: (cam['x'] * cam['scale']) * k
    # sun
    cv.circ(980 - par(0.02), 260 + cam['sy'] * 0.2, 70, (255, 236, 180), None, 0)
    cv.circ(980 - par(0.02), 260 + cam['sy'] * 0.2, 56, (255, 248, 214), None, 0)
    # far hills + acacias
    for (hx, hr_, hc) in ((100, 420, (214, 160, 110)), (700, 520, (204, 150, 104)), (1250, 460, (218, 166, 116))):
        cv.ell(hx - par(0.05), gy - 10, hr_, 110, hc, None, 0)
    for k in range(9):
        ax = ((k * 233 + 80) % 1600) - 160 - par(0.12)
        ax = (ax + 200) % 1700 - 200
        ah = 70 + (k * 37) % 50
        cv.line([(ax, gy - 20), (ax + 4, gy - 20 - ah)], (90, 60, 44), 6)
        cv.ell(ax + 4, gy - 22 - ah, 70 + (k % 3) * 15, 16, (96, 110, 60), None, 0)
        cv.ell(ax + 10, gy - 30 - ah, 50, 12, (106, 122, 66), None, 0)
    # ground
    d = ImageDraw.Draw(img)
    d.rectangle([0, int(min(gy, LH) * SS), int(LW * SS), int(LH * SS) + 1], fill=(196, 160, 96))
    for k in range(60):
        gx = ((k * 97) % 1500) - par(1.0) % 1500
        gx = (gx % 1500) - 100
        yk = gy + 12 + (k * 37) % 110
        cv.ell(gx, yk, 30 + (k % 4) * 12, 4, (178, 142, 82), None, 0)
    # dry grass tufts on the horizon line
    for k in range(70):
        gx = ((k * 53) % 1400) - par(0.6) % 1400
        gx = (gx % 1400) - 60
        for j in range(3):
            cv.line([(gx + j * 4, gy + 2), (gx + j * 4 + 6 * math.sin(t * 2 + k + j), gy - 18 - (k * 13 + j * 7) % 16)], (176, 142, 70), 2.2)


def foreground(cv, cam, t, roar=0.0):
    gy = GY + cam['sy']
    for k in range(40):
        gx = ((k * 71) % 1500) - (cam['x'] * cam['scale'] * 1.5) % 1500
        gx = (gx % 1500) - 100
        h = 50 + (k * 29) % 60
        bend = 10 * math.sin(t * 2.2 + k) - 40 * roar
        cv.line([(gx, LH + 10), (gx + bend * 0.5, LH - h * 0.5), (gx + bend, LH - h)], (150, 110, 50), 5)


DUST = [(11.0, 0.25, 0.6), (15.0, -0.95, 0.8), (16.4, -2.5, 0.7), (19.6, -1.4, 0.6), (21.2, 1.7, 1.0), (25.6, 1.6, 1.4),
        (25.8, 2.9, 0.8), (36.9, 3.6, 1.0), (37.2, 3.4, 0.8), (43.4, -0.65, 0.8), (43.9, 0.1, 0.8), (52.6, -3.0, 1.0), (30.4, 0.9, 0.6),
        (33.6, 0.9, 0.6)]


def dust(cv, cam, t):
    for (t0, x, big) in DUST:
        u = t - t0
        if 0 <= u < 1.4:
            for k in range(9):
                a = k * 0.7
                r = (0.15 + u * 0.6) * big * (0.7 + 0.3 * (k % 3))
                px = LW / 2 + (x + math.cos(a) * u * 0.9 * big - cam['x']) * cam['scale'] + cam['sx']
                py = GY + cam['sy'] - (0.1 + abs(math.sin(a)) * u * 0.5) * cam['scale']
                cv.circ(px, py, r * cam['scale'] * 0.25, shade((214, 186, 140), 1.0 - 0.15 * (k % 2)), None, 0, n=12)


def speed_lines(cv, cam, P, sp, t):
    if P['gamp'] > 1.2 or P['stretch'] > 0.5 and P['gamp'] > 0.5:
        for k in range(6):
            yy = GY + cam['sy'] - sp['SH'] * cam['scale'] * (0.25 + 0.12 * k)
            x0 = LW / 2 + (P['x'] - cam['x']) * cam['scale'] - P['facing'] * sp['L'] * cam['scale'] * (0.4 + 0.1 * (k % 3))
            cv.line([(x0, yy), (x0 - P['facing'] * (120 + 40 * (k % 2)), yy)], (255, 250, 236), 3)


FLASH = [11.2, 15.25, 36.05, 43.45, 31.25, 32.45, 30.65, 31.85, 33.05]


def impact_flash(cv, cam, t):
    for tf in FLASH:
        u = t - tf
        if 0 <= u < 0.18:
            cx, cy = LW / 2 + cam['sx'], 330
            r = 40 + 300 * u
            pts = []
            for k in range(16):
                a = k * math.pi / 8
                rr = r * (1.0 if k % 2 else 0.45)
                pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
            cv.poly(pts, (255, 250, 220), None, 0)


TEXTS = [(0.5, 4.0, 'CHEETAH  vs  LION', 64, LW / 2, 90, (255, 255, 255)),
         (5.0, 7.6, 'CHEETAH: fastest land animal - 112 km/h', 30, LW / 2, 80, (255, 240, 200)),
         (7.6, 10.0, 'LION: up to 190 kg of power', 30, LW / 2, 80, (255, 240, 200)),
         (10.0, 11.6, 'SPEED ATTACK!', 44, LW / 2, 90, (255, 220, 80)),
         (14.0, 15.6, 'POWER SWIPE!', 44, LW / 2, 90, (255, 220, 80)),
         (19.2, 21.6, 'THE CHEETAH\'S TRICK...', 40, LW / 2, 90, (255, 220, 80)),
         (24.0, 25.8, 'THE LION RISES!', 44, LW / 2, 90, (255, 220, 80)),
         (30.2, 32.2, 'FACE TO FACE!', 44, LW / 2, 90, (255, 220, 80)),
         (40.2, 42.6, 'TOO FAST TO SEE!', 44, LW / 2, 90, (255, 220, 80)),
         (46.6, 49.2, 'THE KING ROARS!', 48, LW / 2, 90, (255, 220, 80)),
         (52.6, 55.4, '...AND NOBODY CATCHES A CHEETAH!', 38, LW / 2, 90, (255, 220, 80)),
         (57.0, 61.0, 'WHO WON?  COMMENT BELOW!', 50, LW / 2, 110, (255, 255, 255))]


def frame(t):
    img = Image.new('RGB', (int(LW * SS), int(LH * SS)))
    cv = Cv(img)
    cam = camera(t)
    background(img, cv, cam, t)
    ch, li = both(t)
    # roar shockwave rings
    roar = 1.0 if 46.6 <= t < 49.4 else 0.0
    if roar:
        hx = LW / 2 + (li['x'] + li['facing'] * 1.2 - cam['x']) * cam['scale'] + cam['sx']
        for k in range(3):
            r = ((t - 46.6) * 600 + k * 220) % 900
            cv.ell(hx, 330, r, r * 0.7, None if False else (255, 236, 190), None, 0) if False else None
            pts = [(hx + math.cos(a) * r, 330 + math.sin(a) * r * 0.7) for a in np.linspace(0, 2 * math.pi, 48)]
            cv.line(pts, (255, 240, 200), 4, cap=False)
    order = [(li, LION), (ch, CHEE)] if ch['lift'] < 0.3 else [(ch, CHEE), (li, LION)]
    if t >= 20.0 and t < 21.2:
        order = [(li, LION), (ch, CHEE)]
    dust(cv, cam, t)
    for P, sp in order:
        speed_lines(cv, cam, P, sp, t)
        cat(cv, sp, P, cam, t)
    impact_flash(cv, cam, t)
    foreground(cv, cam, t, roar)
    for (a, b, s, size, x, y, col) in TEXTS:
        if a <= t < b:
            k = min(1, (t - a) / 0.25) * min(1, (b - t) / 0.25)
            if k > 0.05:
                cv.text(x + 3, y + 3, s, size * (0.8 + 0.2 * k), (40, 20, 10), FB)
                cv.text(x, y, s, size * (0.8 + 0.2 * k), col, FB)
    # letterbox for the cinematic look
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, int(LW * SS), int(28 * SS)], fill=(0, 0, 0))
    d.rectangle([0, int((LH - 28) * SS), int(LW * SS), int(LH * SS)], fill=(0, 0, 0))
    return img.resize((1920, 1080), Image.LANCZOS)


if __name__ == '__main__':
    if sys.argv[1] == 'sheet':
        ts = [float(v) for v in sys.argv[2].split(',')]
        ims = [frame(t).resize((640, 360)) for t in ts]
        sh = Image.new('RGB', (1920, 360 * ((len(ims) + 2) // 3)))
        for i, im in enumerate(ims):
            ImageDraw.Draw(im).text((5, 30), 't=%.1f' % ts[i], fill=(255, 255, 255))
            sh.paste(im, ((i % 3) * 640, (i // 3) * 360))
        sh.save(sys.argv[3])
    else:
        i0, i1, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        os.makedirs(out, exist_ok=True)
        for i in range(i0, i1):
            fn = os.path.join(out, 'f%05d.png' % i)
            if not os.path.exists(fn):
                frame(i / FPS).save(fn, compress_level=1)
