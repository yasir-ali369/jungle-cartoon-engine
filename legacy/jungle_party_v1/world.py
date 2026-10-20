import math, random
from eng import *

F = 510.0      # focal (px per m at 1 m)
H0 = 120.0     # horizon y (base coords)
HC = 4.3       # camera height (m)

class Cam:
    x = 0.0
    cy = 330.0
    Z = 0.8

CAM = Cam()

def proj(x, D, h=0.0):
    s = F / D
    return 640 + (x - CAM.x) * s, H0 + (HC - h) * s, s

def frame(cv, x, D, h=0.0):
    bx, by, s = proj(x, D, h)
    cv.push()
    cv.tr(bx, by)
    cv.sc(s)
    return s

GX = 0.0
PC = (0.0, 11.0)        # party centre (x, D)
RING = 5.0
GATE_D = 6.1
TREE = (-7.0, 6.6)
PIVOT = (-4.2, 9.0)     # rope pivot (x, h) on the tree plane

rng = random.Random(7)

LEAF = [(52, 120, 56), (40, 104, 50), (66, 140, 60), (30, 88, 46)]

# ---------------------------------------------------------------- precomputed decor
FAR_TREES = []
for i in range(46):
    FAR_TREES.append((rng.uniform(-40, 40), rng.uniform(19, 32), rng.uniform(7, 13), rng.random()))
FAR_TREES.sort(key=lambda a: -a[1])
HILLS = [(x, 18 + 9 * math.sin(x * 0.07) + 6 * math.sin(x * 0.19 + 1)) for x in range(-110, 111, 4)]
CANOPY = [(x, 10 + 4 * math.sin(x * 0.3) + 2.5 * math.sin(x * 0.77)) for x in range(-70, 71, 2)]
PETALS = []
for i in range(70):
    a = rng.uniform(0, 2 * math.pi)
    r = math.sqrt(rng.random()) * 4.3
    PETALS.append((PC[0] + r * math.cos(a), PC[1] + r * math.sin(a), rng.choice([(255, 220, 80), (250, 130, 160), (255, 255, 255), (250, 160, 60)])))
RING_BLOBS = []
for i in range(56):
    a = 2 * math.pi * i / 56
    x = PC[0] + RING * math.cos(a)
    D = PC[1] + RING * math.sin(a)
    if abs(x - GX) < 2.0 and D < 8:
        continue
    RING_BLOBS.append((x, D, rng.random()))
POLES = []
for adeg in (-38, 0, 35, 70, 110, 145, 180, 218):
    a = math.radians(adeg)
    POLES.append((PC[0] + (RING - 0.2) * math.cos(a), PC[1] + (RING - 0.2) * math.sin(a)))
TABLES = [(-3.1, 14.6, 'fruit'), (0.0, 15.7, 'juice'), (3.1, 14.7, 'fruit'), (-4.6, 10.6, 'juice'), (4.5, 10.4, 'fruit')]
BUSH_R = [(2.9, 5.9), (3.8, 6.2), (4.8, 5.7), (5.8, 6.3), (3.2, 4.4), (6.8, 5.2)]
FERNS = [(-5.6, 2.6), (-4.4, 2.2), (5.0, 2.4), (6.4, 2.9), (-7.5, 3.4), (8.5, 3.6)]
VINES = [(rng.uniform(-9, 9), rng.uniform(3.0, 4.2), rng.uniform(1.0, 2.6)) for _ in range(9)]
GRASS = []
while len(GRASS) < 110:
    gx, gD = rng.uniform(-12, 12), rng.uniform(2.0, 9)
    if abs(gx) < 2.4 and gD < 6.6:
        continue
    if -8 < gx < -1.2 and 4.9 < gD < 7.0:
        continue
    if math.hypot(gx - PC[0], gD - PC[1]) < 5.3:
        continue
    GRASS.append((gx, gD, rng.random()))

# ---------------------------------------------------------------- background (base coords)
def draw_sky_ground(cv, t):
    # sky bands
    top = -1600
    bands = [(-1600, (110, 170, 220)), (-400, (140, 196, 232)), (0, (186, 222, 238)), (120, (250, 222, 170)), (H0 + 2, (252, 206, 140))]
    for i in range(len(bands) - 1):
        y0, c0 = bands[i]
        y1, c1 = bands[i + 1]
        n = 10
        for k in range(n):
            ya = lerp(y0, y1, k / n)
            yb = lerp(y0, y1, (k + 1) / n) + 1
            cv.poly([(-3000, ya), (4300, ya), (4300, yb), (-3000, yb)], mix(c0, c1, k / n), None, 0)
    # sun
    sx, sy, _ = proj(28, 200, 40)
    cv.circ(sx, sy, 60, (255, 240, 200), None, 0)
    cv.circ(sx, sy, 44, (255, 252, 230), None, 0)
    # clouds
    for i, (cx, ch) in enumerate([(-60, 55), (-20, 70), (25, 60), (70, 75)]):
        bx, by, s = proj(cx + t * 0.25, 160, ch)
        for j, (ox, oy, r) in enumerate([(-1.0, 0, 0.9), (0, -0.4, 1.2), (1.1, 0, 0.9), (0.4, 0.3, 0.8), (-0.5, 0.3, 0.8)]):
            cv.circ(bx + ox * 26, by + oy * 26, r * 26, (255, 250, 244), None, 0)
    # hills
    pts = [proj(x, 75, h)[:2] for x, h in HILLS]
    pts = [(pts[0][0], H0 + 40)] + pts + [(pts[-1][0], H0 + 40)]
    cv.poly(pts, (124, 168, 128), None, 0)
    pts = [proj(x, 45, h)[:2] for x, h in CANOPY]
    pts = [(pts[0][0], H0 + 60)] + pts + [(pts[-1][0], H0 + 60)]
    cv.poly(pts, (80, 136, 92), None, 0)
    # ground bands by depth
    gb = [(40, (126, 170, 84)), (20, (112, 160, 72)), (12, (104, 154, 66)), (8, (96, 148, 60)), (5, (88, 140, 56)), (3, (80, 132, 52)), (1.0, (74, 124, 48))]
    prev = H0 - 4
    for D, c in gb:
        y = proj(0, D, 0)[1]
        cv.poly([(-3000, prev), (4300, prev), (4300, y + 1), (-3000, y + 1)], c, None, 0)
        prev = y
    cv.poly([(-3000, prev), (4300, prev), (4300, 3000), (-3000, 3000)], (70, 118, 46), None, 0)


def palm(cv, x, D, h, r, t):
    s = frame(cv, x, D)
    tc = mix((120, 90, 60), (130, 150, 130), 0.3)
    bend = (r - 0.5) * 2.0
    pts = qbez((0, 0), (bend * 0.3, -h * 0.5), (bend, -h), 10)
    cv.line(pts, tc, 0.45)
    lc = mix((60, 130, 60), (120, 160, 130), 0.3)
    tx, ty = pts[-1]
    for j in range(7):
        a = -math.pi + j * math.pi / 6 + math.sin(t * 0.7 + j + r) * 0.05
        ex, ey = tx + math.cos(a) * 3.2, ty + math.sin(a) * 1.2 + 1.3 * abs(math.cos(a))
        cv.poly(qbez((tx, ty), ((tx + ex) / 2, ty - 1.0), (ex, ey), 8) + qbez((ex, ey), ((tx + ex) / 2, ty - 0.3), (tx, ty), 8), lc, None, 0)
    cv.pop()


def draw_far_trees(cv, t):
    for i, (x, D, h, r) in enumerate(FAR_TREES):
        if i % 3 == 1:
            palm(cv, x, D, h + 2, r, t)
            continue
        s = frame(cv, x, D)
        tc = mix((96, 72, 50), (120, 140, 120), 0.35)
        cv.poly([(-0.35, 0), (0.35, 0), (0.25, -h), (-0.25, -h)], tc, None, 0)
        lc = mix(LEAF[int(r * 4) % 4], (120, 160, 130), 0.35)
        for j in range(5):
            a = j * 1.3 + r * 5
            cv.circ(math.cos(a) * 1.6, -h - 0.4 + math.sin(a) * 0.9, 1.9 + (j % 2) * 0.5, lc, None, 0, 18)
        cv.circ(0, -h - 1.2, 2.2, shade(lc, 1.08), None, 0, 18)
        cv.pop()


def draw_path(cv):
    L = [(-1.35, 6.3), (-1.45, 5.0), (-1.7, 3.5), (-2.1, 2.2), (-2.6, 1.2), (-3.2, 0.6)]
    R = [(1.35, 6.3), (1.45, 5.0), (1.7, 3.5), (2.1, 2.2), (2.6, 1.2), (3.2, 0.6)]
    pts = [proj(x, D)[:2] for x, D in L] + [proj(x, D)[:2] for x, D in reversed(R)]
    cv.poly(pts, (168, 124, 78), None, 0)
    # side path to the tree
    side = [(-1.5, 5.3), (-3.0, 5.2), (-4.6, 5.4), (-6.2, 5.7), (-7.6, 6.1), (-7.6, 6.9), (-6.0, 6.6), (-4.4, 6.3), (-2.8, 6.2), (-1.4, 6.3)]
    cv.poly([proj(x, D)[:2] for x, D in side], (162, 120, 76), None, 0)
    # path inside the gate (into the floor)
    inside = [(-1.2, 6.2), (1.2, 6.2), (0.9, 7.6), (-0.9, 7.6)]
    cv.poly([proj(x, D)[:2] for x, D in inside], (168, 126, 80), None, 0)
    for i in range(40):
        x = math.sin(i * 12.9) * 1.6
        D = 1.0 + (i * 0.37) % 5.2
        bx, by, s = proj(x * (0.6 + D / 12), D)
        cv.ell(bx, by, s * 0.06, s * 0.025, (140, 100, 64), None, 0)


def draw_floor(cv, t):
    pts = []
    for i in range(64):
        a = 2 * math.pi * i / 64
        pts.append(proj(PC[0] + 4.7 * math.cos(a), PC[1] + 4.7 * math.sin(a))[:2])
    cv.poly(pts, (132, 186, 84), (96, 140, 60), 0.0)
    pts = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        pts.append(proj(PC[0] + 2.6 * math.cos(a), PC[1] + 2.6 * math.sin(a))[:2])
    cv.poly(pts, (150, 200, 98), None, 0)
    pts = []
    for i in range(40):
        a = 2 * math.pi * i / 40
        pts.append(proj(PC[0] + 1.2 * math.cos(a), PC[1] + 1.2 * math.sin(a))[:2])
    cv.poly(pts, (164, 210, 110), None, 0)
    for x, D, c in PETALS:
        bx, by, s = proj(x, D)
        cv.ell(bx, by, s * 0.05, s * 0.022, c, None, 0, 0, 8)


def draw_grass(cv, x, D, r):
    s = frame(cv, x, D)
    c = mix((60, 120, 44), (90, 150, 56), r)
    for j in range(4):
        a = -0.5 + j * 0.33
        cv.line([(j * 0.04 - 0.06, 0), (j * 0.04 - 0.06 + math.sin(a) * 0.16, -0.16 - r * 0.08)], c, 0.025)
    cv.pop()


def bush(cv, x, D, r, h=0.75, flowers=True, wide=1.0):
    s = frame(cv, x, D)
    c0 = LEAF[int(r * 4) % 4]
    for j, (ox, oy, rr) in enumerate([(-0.45, -0.25, 0.38), (0.45, -0.25, 0.38), (0, -0.42, 0.45), (-0.2, -0.15, 0.35), (0.25, -0.15, 0.35)]):
        cv.ell(ox * wide, oy * h / 0.75, rr * wide, rr * h / 0.75, shade(c0, 0.9 + 0.08 * j), OL, 0.018)
    if flowers:
        for j in range(5):
            fx = math.sin(j * 2.1 + r * 9) * 0.5 * wide
            fy = -0.25 - abs(math.cos(j * 1.7 + r * 4)) * 0.4
            col = [(255, 214, 60), (250, 120, 160), (255, 255, 255)][(j + int(r * 10)) % 3]
            for k in range(5):
                a = k * 1.256
                cv.circ(fx + math.cos(a) * 0.05, fy + math.sin(a) * 0.05, 0.04, col, None, 0, 8)
            cv.circ(fx, fy, 0.03, (250, 160, 40), None, 0, 8)
    cv.pop()


def table(cv, x, D, kind):
    s = frame(cv, x, D)
    cv.poly([(-0.9, -0.75), (0.9, -0.75), (0.85, -0.68), (-0.85, -0.68)], (150, 98, 56), OL, 0.02)
    cv.poly([(-0.95, -0.82), (0.95, -0.82), (0.95, -0.72), (-0.95, -0.72)], (176, 120, 70), OL, 0.02)
    for lx in (-0.75, 0.75):
        cv.poly([(lx - 0.05, -0.72), (lx + 0.05, -0.72), (lx + 0.05, 0), (lx - 0.05, 0)], (130, 86, 50), OL, 0.015)
    cv.poly([(-0.95, -0.8), (0.95, -0.8), (0.9, -0.5), (-0.9, -0.5)], (236, 92, 80), OL, 0.015)
    for k in range(6):
        cv.poly([(-0.9 + k * 0.3, -0.5), (-0.75 + k * 0.3, -0.5), (-0.825 + k * 0.3, -0.42)], (250, 220, 90), None, 0)
    if kind == 'fruit':
        cv.ell(-0.4, -0.86, 0.35, 0.07, (230, 230, 220), OL, 0.012)
        for j, (ox, c) in enumerate([(-0.6, (240, 80, 60)), (-0.45, (250, 170, 40)), (-0.3, (130, 200, 70)), (-0.5, (250, 220, 60)), (-0.35, (180, 60, 140))]):
            cv.circ(ox + 0.05 * j, -0.94 - (j > 2) * 0.08, 0.08, c, OL, 0.01, 12)
        cv.poly(qbez((0.15, -0.88), (0.45, -1.1), (0.75, -0.9), 8) + [(0.75, -0.85), (0.15, -0.84)], (252, 214, 50), OL, 0.012)
        cv.ell(0.45, -1.05, 0.16, 0.2, (60, 150, 60), OL, 0.012)
    else:
        for j, (ox, c) in enumerate([(-0.55, (250, 150, 40)), (-0.2, (230, 60, 90)), (0.15, (120, 200, 90)), (0.5, (250, 210, 60))]):
            cv.poly([(ox - 0.09, -0.82), (ox + 0.09, -0.82), (ox + 0.11, -1.08), (ox - 0.11, -1.08)], c, OL, 0.012)
            cv.poly([(ox - 0.11, -1.08), (ox + 0.11, -1.08), (ox + 0.11, -1.12), (ox - 0.11, -1.12)], (240, 250, 255), OL, 0.008)
            cv.line([(ox + 0.04, -1.1), (ox + 0.08, -1.25)], (250, 250, 250), 0.015)
    cv.pop()


def pole(cv, x, D):
    s = frame(cv, x, D)
    cv.poly([(-0.07, 0), (0.07, 0), (0.06, -3.6), (-0.06, -3.6)], (130, 88, 52), OL, 0.018)
    for k in range(5):
        cv.ell(0.03, -0.5 - k * 0.65, 0.12, 0.06, LEAF[k % 4], OL, 0.01, 0.6)
    cv.circ(0, -3.65, 0.09, (255, 230, 120), OL, 0.012)
    cv.pop()


def string_lights(cv, glow, t):
    ps = POLES
    for i in range(len(ps) - 1):
        a = proj(ps[i][0], ps[i][1], 3.55)
        b = proj(ps[i + 1][0], ps[i + 1][1], 3.55)
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.6 * (a[2] + b[2]) / 2)
        pts = qbez(a[:2], mid, b[:2], 16)
        cv.line(pts, (70, 50, 40), 1.4, cap=False)
        cols = [(255, 214, 90), (255, 120, 120), (120, 220, 255), (180, 255, 140)]
        for j in range(1, 16, 2):
            x, y = pts[j]
            sz = (a[2] + b[2]) * 0.5 * 0.06
            c = cols[(j // 2 + i) % 4]
            tw = 0.75 + 0.25 * math.sin(t * 4 + j + i)
            cv.circ(x, y + sz, sz, c, None, 0, 10)
            P = cv.ap([(x, y + sz)])[0]
            glow.append((P[0], P[1], sz * 4.5 * tw * cv.sf() * SS, c))


def draw_gate(cv, glow, t):
    s = frame(cv, GX, GATE_D)
    wood, wood2 = (138, 92, 52), (112, 72, 40)
    for sx in (-1.7, 1.7):
        cv.poly([(sx - 0.22, 0.05), (sx + 0.22, 0.05), (sx + 0.18, -4.7), (sx - 0.18, -4.7)], wood, OL, 0.03)
        for k in range(6):
            cv.line([(sx - 0.1, -0.4 - k * 0.75), (sx + 0.05, -0.75 - k * 0.75)], wood2, 0.03)
        cv.ell(sx, -4.75, 0.26, 0.12, wood2, OL, 0.025)
    # arch beam
    outer = qbez((-2.05, -4.5), (0, -6.3), (2.05, -4.5), 24)
    inner = qbez((1.75, -4.25), (0, -5.85), (-1.75, -4.25), 24)
    cv.poly(outer + inner, wood, OL, 0.03)
    # cross beam
    cv.poly([(-1.95, -4.05), (1.95, -4.05), (1.95, -3.8), (-1.95, -3.8)], wood2, OL, 0.025)
    # sign
    cv.poly([(-1.42, -4.72), (1.42, -4.72), (1.42, -4.1), (-1.42, -4.1)], (196, 146, 86), OL, 0.03)
    cv.poly([(-1.33, -4.66), (1.33, -4.66), (1.33, -4.16), (-1.33, -4.16)], (214, 166, 100), None, 0)
    cv.text(0, -4.41, 'JUNGLE CELEBRATION', 0.2, (92, 50, 24))
    # vines on posts and arch
    for sx, sg in ((-1.7, 1), (1.7, -1)):
        pts = [(sx + 0.2 * math.sin(k * 0.9) * sg, -k * 0.25) for k in range(19)]
        cv.line(pts, (60, 120, 50), 0.05)
        for k in range(1, 19, 2):
            x, y = pts[k]
            cv.ell(x + 0.12 * (1 if k % 4 == 1 else -1), y, 0.13, 0.07, LEAF[k % 4], OL, 0.01, 0.5 * (1 if k % 4 == 1 else -1))
        for k in range(2, 19, 4):
            x, y = pts[k]
            for j in range(5):
                a = j * 1.256
                cv.circ(x + math.cos(a) * 0.06, y + math.sin(a) * 0.06, 0.05, (255, 214, 50), None, 0, 8)
            cv.circ(x, y, 0.035, (240, 140, 30), None, 0, 8)
    apts = qbez((-1.9, -4.4), (0, -6.2), (1.9, -4.4), 20)
    for k in range(0, 21):
        x, y = apts[k]
        cv.ell(x, y + 0.05, 0.14, 0.07, LEAF[k % 4], OL, 0.01, 0.6 * (1 if k % 2 else -1))
        if k % 3 == 1:
            for j in range(5):
                a = j * 1.256
                cv.circ(x + math.cos(a) * 0.07, y - 0.08 + math.sin(a) * 0.07, 0.055, (255, 214, 50), None, 0, 8)
            cv.circ(x, y - 0.08, 0.04, (240, 140, 30), None, 0, 8)
    # bulbs along arch
    ipts = qbez((-1.75, -4.25), (0, -5.85), (1.75, -4.25), 14)
    for k in range(1, 14):
        x, y = ipts[k]
        cv.circ(x, y + 0.08, 0.05, (255, 232, 140), OL, 0.008, 10)
        P = cv.ap([(x, y + 0.08)])[0]
        glow.append((P[0], P[1], 0.32 * cv.sf() * SS, (255, 220, 120)))
    cv.pop()
    # hanging lanterns below the cross beam
    for lx, col, ph in ((-1.3, (240, 90, 60), 0.0), (1.3, (250, 180, 50), 1.7)):
        bx, by, s2 = proj(lx, GATE_D - 0.02, 3.8)
        lantern_draw(cv, glow, bx, by, s2, col, t, ph)


def lantern_draw(cv, glow, x, y, s, col, t, ph):
    sw = math.sin(t * 1.6 + ph) * 0.07
    cv.push()
    cv.tr(x, y)
    cv.sc(s)
    cv.rot(sw)
    cv.line([(0, 0), (0, 0.18)], (60, 40, 30), 0.015)
    cv.ell(0, 0.34, 0.12, 0.16, col, OL, 0.015)
    cv.poly([(-0.07, 0.17), (0.07, 0.17), (0.07, 0.2), (-0.07, 0.2)], (90, 60, 40), None, 0)
    cv.poly([(-0.07, 0.48), (0.07, 0.48), (0.07, 0.51), (-0.07, 0.51)], (90, 60, 40), None, 0)
    cv.ell(0, 0.34, 0.05, 0.1, shade(col, 1.4), None, 0)
    P = cv.ap([(0, 0.34)])[0]
    cv.pop()
    glow.append((P[0], P[1], 0.75 * cv.sf() * SS, col))


def branch(cv, x0, y0, x1, y1, w0, w1, bend, col):
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - bend
    c = qbez((x0, y0), (mx, my), (x1, y1), 12)
    top, bot = [], []
    for i, (x, y) in enumerate(c):
        w = lerp(w0, w1, i / 12) / 2
        top.append((x, y - w))
        bot.append((x, y + w))
    cv.poly(top + bot[::-1], col, OL, 0.03)
    for i in range(2, 11, 3):
        x, y = c[i]
        cv.line([(x - 0.15, y - lerp(w0, w1, i / 12) * 0.2), (x + 0.2, y - lerp(w0, w1, i / 12) * 0.25)], shade(col, 0.8), 0.04)
    return c


def leafclump(cv, x, y, r, k):
    for j, (ox, oy, rr) in enumerate([(-0.6, 0.1, 0.7), (0.6, 0.15, 0.7), (0, -0.35, 0.85), (0, 0.3, 0.6)]):
        cv.circ(x + ox * r, y + oy * r, rr * r, LEAF[(j + k) % 4], OL, 0.025, 20)
    cv.circ(x - 0.25 * r, y - 0.5 * r, 0.3 * r, shade(LEAF[k % 4], 1.18), None, 0, 12)


def draw_tree(cv, t):
    s = frame(cv, 0, TREE[1])
    tx = TREE[0]
    bark = (112, 76, 48)
    # high canopy behind
    for j, (ox, oy, r) in enumerate([(-3.0, -11.0, 2.6), (1.0, -11.8, 2.9), (3.8, -10.6, 2.2), (-1.0, -13.4, 2.8), (2.6, -13.2, 2.2), (-4.4, -12.6, 2.0), (5.2, -11.8, 1.6)]):
        cv.circ(tx + ox, oy, r, shade(LEAF[j % 4], 0.82), OL, 0.03, 26)
    # trunk with root flares
    L = bez((tx - 0.75, -10.8), (tx - 0.55, -7.0), (tx - 1.05, -3.0), (tx - 0.95, -0.9), 14)
    Rr = bez((tx + 0.95, -0.9), (tx + 1.05, -3.0), (tx + 0.55, -7.0), (tx + 0.75, -10.8), 14)
    roots = bez((tx - 0.95, -0.9), (tx - 1.3, -0.3), (tx - 2.2, -0.05), (tx - 2.4, 0.08), 6) + \
        [(tx - 1.4, 0.08), (tx - 1.0, -0.2), (tx - 0.4, 0.08), (tx + 0.3, -0.25), (tx + 0.9, 0.08), (tx + 1.4, -0.15), (tx + 2.4, 0.08)] + \
        bez((tx + 2.3, 0.05), (tx + 2.0, -0.05), (tx + 1.3, -0.3), (tx + 0.95, -0.9), 6)
    cv.poly(L + roots + Rr, bark, OL, 0.035)
    for k in range(10):
        y = -1.0 - k * 0.95
        xo = tx - 0.5 + ((k * 37) % 9) / 9.0
        cv.line(qbez((xo, y), (xo + 0.15, y - 0.4), (xo - 0.05, y - 0.85), 6), (86, 56, 34), 0.06)
    cv.ell(tx + 0.15, -2.1, 0.2, 0.3, (58, 38, 24), OL, 0.02)
    cv.line(qbez((tx - 1.6, 0.0), (tx - 1.2, -0.25), (tx - 0.9, -0.6), 6), (86, 56, 34), 0.05)
    # low branch (h=3)
    branch(cv, tx + 0.6, -3.1, tx + 2.2, -3.05, 0.5, 0.18, 0.15, bark)
    leafclump(cv, tx + 2.3, -3.2, 0.42, 1)
    branch(cv, tx - 0.6, -3.6, tx - 2.0, -4.4, 0.45, 0.15, 0.2, bark)
    leafclump(cv, tx - 2.1, -4.5, 0.5, 2)
    # high branch (h=5.4) out to x=-3.6
    branch(cv, tx + 0.55, -5.5, tx + 3.5, -5.45, 0.55, 0.22, 0.2, bark)
    leafclump(cv, tx + 3.7, -5.6, 0.5, 0)
    # upper limb (h=9) carrying the rope
    branch(cv, tx + 0.5, -8.9, tx + 3.4, -9.05, 0.5, 0.2, 0.25, bark)
    branch(cv, tx - 0.5, -9.4, tx - 3.0, -10.2, 0.5, 0.2, 0.3, bark)
    cv.ell(PIVOT[0], -PIVOT[1], 0.13, 0.2, (64, 112, 50), OL, 0.015)
    # front canopy
    for j, (ox, oy, r) in enumerate([(-2.4, -10.0, 1.5), (3.6, -9.6, 1.25), (0.3, -11.0, 1.7), (-3.8, -10.6, 1.2), (1.9, -10.4, 1.3)]):
        leafclump(cv, tx + ox, oy, r, j)
    # hanging vines from the canopy
    for j, vx in enumerate((-2.6, -1.1, 1.2, 2.9)):
        L2 = 2.2 + (j % 2) * 1.4
        sw = math.sin(t * 0.9 + j) * 0.1
        pts = qbez((tx + vx, -9.6), (tx + vx + sw, -9.6 + L2 * 0.5), (tx + vx + sw * 2, -9.6 + L2), 8)
        cv.line(pts, (56, 100, 44), 0.045)
        for k in range(1, 9, 2):
            x, y = pts[k]
            cv.ell(x + 0.08, y, 0.12, 0.055, LEAF[k % 4], OL, 0.008, 0.6)
    cv.pop()


def draw_rope(cv, hand=None, sway=0.0):
    """rope from pivot. hand=(bx,by) base coords if held; else hangs with sway"""
    px, py, s = proj(PIVOT[0], TREE[1], PIVOT[1])
    green = (70, 128, 52)
    if hand is None:
        L = 6.6
        a = sway
        ex = px + math.sin(a) * L * s
        ey = py + math.cos(a) * L * s
        mid = ((px + ex) / 2 + math.sin(a) * 0.3 * s, (py + ey) / 2)
        pts = qbez((px, py), mid, (ex, ey), 12)
        cv.line(pts, (40, 70, 30), 0.17 * s)
        cv.line(pts, green, 0.12 * s)
        cv.circ(ex, ey, 0.1 * s, green, (40, 70, 30), 0.02)
    else:
        hx, hy, tail = hand
        cv.line([(px, py), (hx, hy)], (40, 70, 30), 0.17 * s)
        cv.line([(px, py), (hx, hy)], green, 0.12 * s)
        # dangling tail of rope below the hands
        if tail > 0:
            dx, dy = hx - px, hy - py
            n = math.hypot(dx, dy) + 1e-6
            ex = hx + dx / n * tail * s * 0.4
            ey = hy + tail * s * 0.9
            cv.line(qbez((hx, hy), (hx + dx / n * tail * s * 0.3, hy + tail * s * 0.4), (ex, ey), 8), (40, 70, 30), 0.17 * s)
            cv.line(qbez((hx, hy), (hx + dx / n * tail * s * 0.3, hy + tail * s * 0.4), (ex, ey), 8), green, 0.12 * s)


def fern(cv, x, D, r):
    s = frame(cv, x, D)
    for j in range(6):
        a = -1.15 + j * 0.46 + math.sin(r + j) * 0.1
        L = 1.0 + 0.35 * math.sin(j * 1.7 + r)
        ex, ey = math.sin(a) * L, -math.cos(a) * L * 0.85
        c = LEAF[(j + int(r * 3)) % 4]
        cx, cy = ex * 0.62, ey * 0.62
        cv.line(qbez((0, 0), (ex * 0.3, ey * 0.5), (cx, cy), 6), shade(c, 0.7), 0.04)
        cv.ell(cx, cy, 0.42 * L, 0.17 * L, c, OL, 0.018, math.atan2(ey, ex))
        cv.line([(cx - ex * 0.35, cy - ey * 0.35), (cx + ex * 0.35, cy + ey * 0.35)], shade(c, 0.75), 0.018)
    cv.pop()


def vine(cv, x, D, L, t):
    s = frame(cv, x, D, 0)
    top = -9.0
    sw = math.sin(t * 0.8 + x) * 0.12
    pts = qbez((0, top), (sw * L, top + L * 0.6), (sw * L * 1.4, top + L), 10)
    cv.line(pts, (56, 100, 44), 0.05)
    for k in range(1, 11):
        px, py = pts[k]
        sd = 1 if k % 2 else -1
        cv.ell(px + sd * 0.1, py, 0.13, 0.06, LEAF[k % 4], OL, 0.008, sd * 0.6)
    cv.pop()
