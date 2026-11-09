"""Location element library. Every element kind returns a list of (layer, sortD, fn(cv, glow)).
layer 'decal' = flat on the ground (drawn first), 'stand' = depth-sorted with the characters."""
import math, random
from .canvas import *
from .world import proj, frame, CAM, LEAF, SKIES, H0, HC
from . import items as IT

REG = {}


def element(kind):
    def deco(f):
        REG[kind] = f
        return f
    return deco


def glow_at(cv, glow, x, y, r_local, col):
    P = cv.ap([(x, y)])[0]
    glow.append((P[0], P[1], r_local * cv.sf() * K, col))

# ======================================================================= background
def draw_cave_background(cv, loc, t):
    """inside a mountain cave (EP015): dark violet rock all around, rough rock humps far back, dark stony floor"""
    for i in range(12):
        ya, yb = lerp(-1600, H0 + 2, i / 12), lerp(-1600, H0 + 2, (i + 1) / 12) + 1
        cv.poly([(-3000, ya), (4300, ya), (4300, yb), (-3000, yb)], mix((22, 18, 40), (58, 46, 84), i / 12), None, 0)
    pts = [proj(x, 75, h * 0.9)[:2] for x, h in loc.hills]
    pts = [(pts[0][0], H0 + 40)] + pts + [(pts[-1][0], H0 + 40)]
    cv.poly(pts, (50, 40, 74), None, 0)
    pts = [proj(x, 45, h * 0.8)[:2] for x, h in loc.canopy]
    pts = [(pts[0][0], H0 + 60)] + pts + [(pts[-1][0], H0 + 60)]
    cv.poly(pts, (44, 36, 64), None, 0)
    depths = [40, 20, 12, 8, 5, 3, 1.0]
    prev = H0 - 4
    for i, D in enumerate(depths):
        y = proj(0, D, 0)[1]
        cv.poly([(-3000, prev), (4300, prev), (4300, y + 1), (-3000, y + 1)], mix((62, 52, 80), (96, 82, 104), i / 6), None, 0)
        prev = y
    cv.poly([(-3000, prev), (4300, prev), (4300, 3000), (-3000, 3000)], (96, 82, 104), None, 0)


def draw_background(cv, loc, t):
    if loc.ground == 'cave':
        return draw_cave_background(cv, loc, t)
    if loc.ground == 'seabed':
        from .seaworld import draw_seabed_background
        return draw_seabed_background(cv, loc, t)
    sk = SKIES[loc.sky]
    bands = sk['bands'] + [(H0 + 2, sk['bands'][-1][1])]
    stormy = getattr(loc, 'storm_sky', None)
    if stormy is not None and (stormy is True or any(a <= t < b for (a, b) in stormy)):
        # EP018: heavy storm clouds - no moon, no stars
        bands = [(-1600, (26, 28, 40)), (-400, (40, 44, 58)), (0, (58, 62, 76)), (120, (74, 78, 90)), (H0 + 2, (74, 78, 90))]
    for i in range(len(bands) - 1):
        y0, c0 = bands[i]
        y1, c1 = bands[i + 1]
        n = 10
        for k in range(n):
            ya = lerp(y0, y1, k / n)
            yb = lerp(y0, y1, (k + 1) / n) + 1
            cv.poly([(-3000, ya), (4300, ya), (4300, yb), (-3000, yb)], mix(c0, c1, k / n), None, 0)
    if loc.sky == 'night' and not (stormy is not None and (stormy is True or any(a <= t < b for (a, b) in stormy))):
        for sx, sy, r in loc.stars:
            tw = 0.6 + 0.4 * math.sin(t * 2 + r * 20)
            c = int(200 + 55 * tw)
            cv.circ(sx - CAM.x * 2, sy, 1.2 + r * 1.6, (c, c, min(255, c + 20)), None, 0, 6)
        mx, my, _ = proj(-20 + 0 * t, 200, 45)
        cv.circ(mx, my, 34, (250, 248, 220), None, 0)
        cv.circ(mx + 12, my - 8, 30, bands[1][1], None, 0)
    elif sk['sun']:
        sx, sy, _ = proj(28, 200, 40 if loc.sky == 'day' else 8)
        cv.circ(sx, sy, 60, (255, 240, 200) if loc.sky == 'day' else (255, 190, 120), None, 0)
        cv.circ(sx, sy, 44, (255, 252, 230) if loc.sky == 'day' else (255, 220, 150), None, 0)
    if loc.sky != 'night':
        cc = {'day': (255, 250, 244), 'rainy': (206, 212, 222)}.get(loc.sky, (255, 210, 190))
        for i, (cx, ch) in enumerate([(-60, 55), (-20, 70), (25, 60), (70, 75)]):
            bx, by, s = proj(cx + t * 0.25, 160, ch)
            for (ox, oy, r) in [(-1.0, 0, 0.9), (0, -0.4, 1.2), (1.1, 0, 0.9), (0.4, 0.3, 0.8), (-0.5, 0.3, 0.8)]:
                cv.circ(bx + ox * 26, by + oy * 26, r * 26, cc, None, 0)
    if getattr(loc, 'aurora', False):
        draw_aurora(cv, loc, t)
    if getattr(loc, 'mountains', None):
        draw_mountains(cv, loc, sk)
    snowy = loc.ground == 'snow'
    hc, cc = sk['hills'], sk['canopy']
    if snowy:
        hc = mix(hc, (230, 238, 250) if loc.sky != 'night' else (120, 140, 180), 0.75)
        cc = mix(cc, (210, 224, 242) if loc.sky != 'night' else (96, 116, 160), 0.7)
    if loc.ground == 'canyon':
        nt = 0.45 if loc.sky == 'night' else 1.0
        hc = mix(hc, shade((196, 120, 90), nt), 0.7)
        cc = mix(cc, shade((176, 100, 74), nt), 0.75)
    if loc.ground == 'dry':
        hc = mix(hc, (196, 170, 120), 0.65)
        cc = mix(cc, (160, 140, 84), 0.6)
    if loc.ground == 'rocky':
        hc = mix(hc, (130, 126, 130), 0.55)
        cc = mix(cc, (104, 112, 96), 0.45)
    if loc.ground == 'cloudland':
        # far banks of big fluffy clouds instead of hills / forest
        hc = (246, 238, 252) if loc.sky != 'sunset' else (252, 214, 214)
        cc = (236, 230, 250) if loc.sky != 'sunset' else (246, 200, 206)
        for ph, Dd, base, amp in ((0.0, 75, 20, 6.0), (1.7, 45, 11, 3.0)):
            for x in range(-120, 121, 9 if Dd > 50 else 5):
                h = base + amp * math.sin(x * 0.11 + ph + loc.seed)
                bx, by, sc_ = proj(x, Dd, h)
                c = hc if Dd > 50 else cc
                cv.circ(bx, by + sc_ * 2.0, sc_ * (5.5 if Dd > 50 else 3.4), shade(c, 0.95), None, 0, 20)
                cv.circ(bx, by + sc_ * 1.6, sc_ * (5.0 if Dd > 50 else 3.0), c, None, 0, 20)
    if not getattr(loc, 'open_water', False):      # EP018: out on the open sea there are no hills, only the horizon
        pts = [proj(x, 75, h)[:2] for x, h in loc.hills]
        pts = [(pts[0][0], H0 + 40)] + pts + [(pts[-1][0], H0 + 40)]
        cv.poly(pts, hc, None, 0)
        pts = [proj(x, 45, h)[:2] for x, h in loc.canopy]
        pts = [(pts[0][0], H0 + 60)] + pts + [(pts[-1][0], H0 + 60)]
        cv.poly(pts, cc, None, 0)
    # ground bands
    gcols = sk['ground']
    if snowy:
        base = {'day': (244, 248, 255), 'sunset': (250, 226, 222), 'night': (150, 168, 210)}[loc.sky]
        gcols = [shade(base, 1.0 - 0.025 * i) for i in range(len(gcols))]
    elif loc.ground == 'clouds':
        base = {'day': (236, 244, 252), 'sunset': (252, 222, 210), 'night': (120, 136, 180)}[loc.sky]
        gcols = [shade(base, 1.0 - 0.03 * i) for i in range(len(gcols))]
    elif loc.ground == 'sand':
        gcols = [mix(c, (236, 210, 150), 0.75) for c in gcols]
    elif loc.ground == 'jungle':
        gcols = [shade(c, 0.85) for c in gcols]
    elif loc.ground == 'canyon':
        gcols = [mix(c, (214, 134, 92) if loc.sky != 'night' else (92, 62, 78), 0.82) for c in gcols]
    elif loc.ground == 'savanna':
        gcols = [mix(c, (206, 176, 96) if loc.sky != 'night' else (70, 70, 60), 0.6) for c in gcols]
    elif loc.ground == 'city':
        gcols = [mix(c, (186, 184, 178) if loc.sky != 'night' else (70, 74, 96), 0.72) for c in gcols]
    elif loc.ground in ('mall', 'metro'):
        base = (236, 228, 214) if loc.ground == 'mall' else (214, 210, 204)
        gcols = [shade(base, 1.0 - 0.02 * i) for i in range(len(gcols))]
    elif loc.ground == 'deck':
        gcols = [mix(c, (210, 168, 116) if loc.sky != 'night' else (90, 70, 70), 0.85) for c in gcols]
    elif loc.ground == 'tea':
        gcols = [mix(c, (120, 160, 70), 0.35) for c in gcols]
    elif loc.ground == 'dry':
        gcols = [mix(c, (206, 170, 110) if loc.sky != 'night' else (90, 76, 60), 0.78) for c in gcols]
    elif loc.ground == 'rocky':
        gcols = [mix(c, (140, 132, 122) if loc.sky != 'night' else (60, 60, 70), 0.72) for c in gcols]
    elif loc.ground == 'soil':
        gcols = [mix(c, (150, 130, 80) if loc.sky != 'night' else (60, 56, 60), 0.45) for c in gcols]
    elif loc.ground == 'cloudland':
        base = {'day': (214, 226, 250), 'sunset': (246, 206, 214), 'night': (110, 120, 176)}.get(loc.sky, (214, 226, 250))
        gcols = [shade(base, 1.0 - 0.025 * i) for i in range(len(gcols))]
    depths = [40, 20, 12, 8, 5, 3, 1.0]
    prev = H0 - 4
    for D, c in zip(depths, gcols):
        y = proj(0, D, 0)[1]
        cv.poly([(-3000, prev), (4300, prev), (4300, y + 1), (-3000, y + 1)], c, None, 0)
        prev = y
    cv.poly([(-3000, prev), (4300, prev), (4300, 3000), (-3000, 3000)], shade(gcols[-1], 0.95), None, 0)
    # far trees
    for x, D, h, r, is_palm in loc.far:
        if getattr(loc, 'far_style', 'jungle') == 'pine':
            far_pine(cv, loc, x, D, h, r)
        elif is_palm:
            far_palm(cv, loc, x, D, h + 2, r, t)
        else:
            far_tree(cv, loc, x, D, h, r)


def draw_aurora(cv, loc, t):
    """northern lights: soft waving green / teal / violet curtains in the night sky"""
    for k, col in enumerate(((80, 240, 170), (90, 210, 240), (190, 120, 240))):
        top, bot = [], []
        for i in range(41):
            x = -90 + i * 4.5
            wv = math.sin(x * 0.05 + t * 0.35 + k * 1.7) * 9 + math.sin(x * 0.13 - t * 0.5 + k) * 4
            h = 46 + k * 7 + wv
            top.append(proj(x, 160, h + 10 + 4 * math.sin(x * 0.2 + t * 0.8 + k))[:2])
            bot.append(proj(x, 160, h - 2)[:2])
        for j in range(4):
            a = 0.25 - j * 0.05
            pts = [(lerp(tp[0], bp[0], 0), lerp(bp[1], tp[1], j / 4.0)) for tp, bp in zip(top, bot)]
            c = mix((30, 40, 90), col, 0.75 - j * 0.12)
            cv.poly(pts + [(bp[0], bp[1] + 6) for bp in reversed(bot)], c, None, 0)


def draw_mountains(cv, loc, sk):
    """a big mountain range far behind the hills (loc.mountains = 'snow' | 'green' | 'rocky')"""
    style = loc.mountains
    base = {'snow': (120, 130, 160), 'green': (90, 140, 110), 'rocky': (150, 126, 110)}.get(style, (120, 130, 160))
    if loc.sky == 'sunset':
        base = mix(base, (170, 110, 120), 0.4)
    elif loc.sky == 'night':
        base = shade(base, 0.45)
    for i, (x, h, w) in enumerate(loc.peaks):
        c = mix(base, sk['bands'][-1][1], 0.15 + 0.06 * (i % 3))
        D = 140
        a = proj(x - w, D, 0)[:2]
        b = proj(x + w, D, 0)[:2]
        top = proj(x, D, h)[:2]
        sh = proj(x + w * 0.12, D, h * 0.62)[:2]
        cv.poly([a, (lerp(a[0], top[0], 0.55), lerp(a[1], top[1], 0.5)), top, (lerp(top[0], b[0], 0.4), lerp(top[1], b[1], 0.45)), b], c, None, 0)
        cv.poly([top, (lerp(top[0], b[0], 0.4), lerp(top[1], b[1], 0.45)), b, sh], shade(c, 0.88), None, 0)
        if style == 'snow':
            k = 0.3
            l = (lerp(top[0], a[0], k), lerp(top[1], a[1], k))
            r_ = (lerp(top[0], b[0], k), lerp(top[1], b[1], k))
            mid = (top[0], lerp(top[1], a[1], k * 0.8))
            cv.poly([top, r_, (lerp(mid[0], r_[0], 0.5), mid[1] + 6), mid, (lerp(l[0], mid[0], 0.5), mid[1] + 8), l],
                    (248, 250, 255) if loc.sky != 'night' else (170, 180, 210), None, 0)


def far_pine(cv, loc, x, D, h, r):
    frame(cv, x, D)
    lc = far_tint(loc, (44, 96, 62))
    cv.poly([(-0.3, 0), (0.3, 0), (0.25, -1.5), (-0.25, -1.5)], far_tint(loc, (90, 66, 46)), None, 0)
    for k in range(3):
        y0 = -1.2 - k * (h * 0.28)
        w = 2.4 - k * 0.6
        cv.poly([(-w, y0), (w, y0), (0, y0 - h * 0.45)], shade(lc, 1 + k * 0.05), None, 0)
        if loc.ground == 'snow':
            sc = (236, 242, 252) if loc.sky != 'night' else (150, 166, 206)
            cv.poly([(-w * 0.45, y0 - h * 0.25), (w * 0.45, y0 - h * 0.25), (0, y0 - h * 0.45)], sc, None, 0)
    cv.pop()


def far_tint(loc, c, k=0.35):
    if loc.ground == 'dry' and c[1] > c[0] + 20:
        c = mix(c, (176, 150, 80), 0.6)
    tgt = (120, 160, 130) if loc.sky in ('day', 'rainy') else ((170, 130, 120) if loc.sky == 'sunset' else (40, 60, 80))
    return mix(c, tgt, k)


def far_tree(cv, loc, x, D, h, r):
    frame(cv, x, D)
    cv.poly([(-0.35, 0), (0.35, 0), (0.25, -h), (-0.25, -h)], far_tint(loc, (96, 72, 50)), None, 0)
    lc = far_tint(loc, LEAF[int(r * 4) % 4])
    for j in range(5):
        a = j * 1.3 + r * 5
        cv.circ(math.cos(a) * 1.6, -h - 0.4 + math.sin(a) * 0.9, 1.9 + (j % 2) * 0.5, lc, None, 0, 18)
    cv.circ(0, -h - 1.2, 2.2, shade(lc, 1.08), None, 0, 18)
    if getattr(loc, 'snow_caps', False):
        # EP025: first snow in the jungle - white caps on the far tree crowns
        sc = (246, 250, 255) if loc.sky != 'night' else (170, 186, 226)
        if loc.sky == 'sunset':
            sc = (252, 232, 228)
        cv.poly(ell_pts(0, -h - 1.5, 2.1, 1.9, 0, 18, math.pi * 1.05, math.pi * 1.95), sc, None, 0)
        for j in range(3):
            a = j * 2.1 + r * 5
            cv.ell(math.cos(a) * 1.6, -h - 0.9 + math.sin(a) * 0.6, 1.2, 0.5, sc, None, 0)
    cv.pop()


def far_palm(cv, loc, x, D, h, r, t):
    frame(cv, x, D)
    tc = far_tint(loc, (120, 90, 60), 0.3)
    bend = (r - 0.5) * 2.0
    pts = qbez((0, 0), (bend * 0.3, -h * 0.5), (bend, -h), 10)
    cv.line(pts, tc, 0.45)
    lc = far_tint(loc, (60, 130, 60), 0.3)
    tx, ty = pts[-1]
    for j in range(7):
        a = -math.pi + j * math.pi / 6 + math.sin(t * 0.7 + j + r) * 0.05
        ex, ey = tx + math.cos(a) * 3.2, ty + math.sin(a) * 1.2 + 1.3 * abs(math.cos(a))
        cv.poly(qbez((tx, ty), ((tx + ex) / 2, ty - 1.0), (ex, ey), 8) + qbez((ex, ey), ((tx + ex) / 2, ty - 0.3), (tx, ty), 8), lc, None, 0)
        if getattr(loc, 'snow_caps', False):
            sc = (246, 250, 255) if loc.sky != 'night' else (170, 186, 226)
            cv.ell((tx + ex) / 2, ty - 0.8 + (ey - ty) * 0.2, 0.9, 0.3, sc, None, 0)
    cv.pop()


def grass_tuft(cv, x, D, r, loc):
    frame(cv, x, D)
    if loc.ground == 'cave':
        c = (120, 104, 124)
        cv.ell(0, -0.03, 0.07 + r * 0.06, 0.04 + r * 0.02, c, None, 0)
        cv.ell(0.14, -0.02, 0.04, 0.025, shade(c, 0.85), None, 0)
        cv.pop()
        return
    if loc.ground in ('dry', 'rocky'):
        if loc.ground == 'rocky' and r < 0.5:
            c = (150, 144, 140) if loc.sky != 'night' else (80, 80, 90)
            cv.ell(0, -0.04, 0.12 + r * 0.1, 0.06, c, OL, 0.012)
            cv.pop()
            return
        c = mix((196, 168, 90), (170, 140, 70), r) if loc.ground == 'dry' else (110, 140, 70)
        for j in range(4):
            a = -0.7 + j * 0.45
            cv.line([(j * 0.04 - 0.06, 0), (j * 0.04 - 0.06 + math.sin(a) * 0.2, -0.1 - r * 0.06)], c, 0.022)
        cv.pop()
        return
    if loc.ground in ('clouds', 'cloudland'):
        c = (255, 255, 255) if loc.sky != 'night' else (150, 166, 206)
        k = math.sin(r * 9 + D) * 0.2
        for j, (ox, rr) in enumerate(((-0.35, 0.28), (0.0, 0.38), (0.35, 0.26))):
            cv.circ(ox * (1.6 + r) + k, -0.06, rr * (0.9 + r * 0.6), c, None, 0, 14)
        cv.pop()
        return
    if loc.ground == 'snow':
        c = (226, 234, 248) if loc.sky != 'night' else (132, 150, 196)
        cv.ell(0, -0.02, 0.22 + r * 0.12, 0.06, c, None, 0)
        cv.ell(-0.05, -0.04, 0.1, 0.03, (255, 255, 255) if loc.sky != 'night' else (170, 186, 226), None, 0)
        cv.pop()
        return
    base = (60, 120, 44) if loc.sky != 'night' else (34, 70, 50)
    c = mix(base, shade(base, 1.4), r)
    if loc.ground == 'sand':
        c = mix(c, (200, 180, 110), 0.5)
    for j in range(4):
        a = -0.5 + j * 0.33
        cv.line([(j * 0.04 - 0.06, 0), (j * 0.04 - 0.06 + math.sin(a) * 0.16, -0.16 - r * 0.08)], c, 0.025)
    cv.pop()

# ======================================================================= decals
def ground_poly(cv, pts, col):
    cv.poly([proj(x, D)[:2] for x, D in pts], col, None, 0)


def circle_pts(cx, cD, r, n=64):
    return [(cx + r * math.cos(2 * math.pi * i / n), cD + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


@element('path')
def el_path(e, t):
    """points=[(x,D),...] centre line, width=1.6"""
    def fn(cv, g):
        pts = e['points']
        w = e.get('width', 1.6) / 2
        col = e.get('color', (168, 124, 78))
        L, R = [], []
        for i, (x, D) in enumerate(pts):
            if i < len(pts) - 1:
                dx, dD = pts[i + 1][0] - x, pts[i + 1][1] - D
            else:
                dx, dD = x - pts[i - 1][0], D - pts[i - 1][1]
            n = math.hypot(dx, dD) + 1e-9
            nx, nD = -dD / n, dx / n
            ww = w * (1 + 0.25 * (1 / max(D, 1)))
            L.append((x + nx * ww, D + nD * ww))
            R.append((x - nx * ww, D - nD * ww))
        ground_poly(cv, L + R[::-1], col)
        rng = random.Random(e['seed'])
        for i in range(int(len(pts) * 6)):
            k = rng.random() * (len(pts) - 1)
            j = int(k)
            u = k - j
            x = lerp(pts[j][0], pts[j + 1][0], u) + rng.uniform(-w, w) * 0.8
            D = lerp(pts[j][1], pts[j + 1][1], u)
            bx, by, s = proj(x, D)
            cv.ell(bx, by, s * 0.06, s * 0.025, shade(col, 0.82), None, 0)
    return [('decal', max(p[1] for p in e['points']), fn)]


@element('floor')
def el_floor(e, t):
    """round dance floor / clearing. r=4.7"""
    def fn(cv, g):
        x, D, r = e['x'], e['D'], e.get('r', 4.7)
        c = e.get('color', (132, 186, 84))
        cv.poly([proj(a, b)[:2] for a, b in circle_pts(x, D, r)], c, None, 0)
        cv.poly([proj(a, b)[:2] for a, b in circle_pts(x, D, r * 0.55, 48)], shade(c, 1.12), None, 0)
        cv.poly([proj(a, b)[:2] for a, b in circle_pts(x, D, r * 0.26, 40)], shade(c, 1.22), None, 0)
        if e.get('petals', True):
            rng = random.Random(e['seed'])
            for i in range(70):
                a = rng.uniform(0, 2 * math.pi)
                rr = math.sqrt(rng.random()) * r * 0.92
                bx, by, s = proj(x + rr * math.cos(a), D + rr * math.sin(a))
                col = rng.choice([(255, 220, 80), (250, 130, 160), (255, 255, 255), (250, 160, 60)])
                cv.ell(bx, by, s * 0.05, s * 0.022, col, None, 0, 0, 8)
    return [('decal', e['D'] + e.get('r', 4.7), fn)]


@element('sand')
def el_sand(e, t):
    def fn(cv, g):
        cv.poly([proj(a, b)[:2] for a, b in circle_pts(e['x'], e['D'], e.get('r', 3))], (232, 206, 150), None, 0)
    return [('decal', e['D'] + e.get('r', 3), fn)]


@element('pond')
def el_pond(e, t):
    """pond at (x, D), radius r (x-radius), lily pads"""
    def fn(cv, g):
        x, D, r = e['x'], e['D'], e.get('r', 2.5)
        rd = e.get('rd', r * 0.75)
        edge = [(x + r * 1.08 * math.cos(a), D + rd * 1.1 * math.sin(a)) for a in [2 * math.pi * i / 60 for i in range(60)]]
        cv.poly([proj(a, b)[:2] for a, b in edge], (150, 120, 80), None, 0)
        for k, col in enumerate([(70, 150, 200), (84, 168, 214), (104, 186, 226)]):
            q = 1 - k * 0.25
            pts = [(x + r * q * math.cos(a), D + rd * q * math.sin(a)) for a in [2 * math.pi * i / 60 for i in range(60)]]
            cv.poly([proj(a, b)[:2] for a, b in pts], col, None, 0)
        for k in range(3):
            ph = (t * 0.4 + k / 3) % 1
            rr = 0.3 + ph * r * 0.6
            pts = [(x - 0.6 + rr * math.cos(a), D + 0.3 + rr * 0.55 * math.sin(a)) for a in [math.pi * 0.1 + i * 0.12 for i in range(14)]]
            P = [proj(a, b)[:2] for a, b in pts]
            cv.line(P, mix((200, 230, 250), (104, 186, 226), ph), 2.0, cap=False)
        rng = random.Random(e['seed'])
        for i in range(e.get('lilies', 5)):
            a = rng.uniform(0, 2 * math.pi)
            q = rng.uniform(0.3, 0.8)
            bx, by, s = proj(x + r * q * math.cos(a), D + rd * q * math.sin(a))
            cv.ell(bx, by, s * 0.28, s * 0.1, (80, 160, 70), (50, 110, 50), 0.01)
            if i % 2 == 0:
                cv.circ(bx + s * 0.05, by - s * 0.06, s * 0.07, (250, 170, 200), None, 0, 10)
        # big stepping lily pads at exact world points (characters may stand/hop on these)
        for j, (px_, pD_) in enumerate(e.get('pads', [])):
            bx, by, s = proj(px_, pD_)
            sink = 0.02 * math.sin(t * 2.0 + j)
            cv.ell(bx, by + s * sink, s * 0.42, s * 0.15, (78, 160, 66), (44, 104, 44), 0.012)
            cv.poly([(bx, by + s * sink), (bx + s * 0.4, by - s * 0.05 + s * sink), (bx + s * 0.4, by + s * 0.05 + s * sink)],
                    (104, 186, 226), None, 0)
    return [('decal', e['D'] + e.get('rd', e.get('r', 2.5) * 0.75), fn)]


@element('river')
def el_river(e, t):
    """river running left-right between D0 and D1"""
    def fn(cv, g):
        D0, D1 = e['D0'], e['D1']
        pts = [(-60, D0), (60, D0), (60, D1), (-60, D1)]
        ground_poly(cv, [(-60, D0 - 0.25), (60, D0 - 0.25), (60, D1 + 0.25), (-60, D1 + 0.25)], (150, 120, 80))
        ground_poly(cv, pts, (70, 150, 200))
        ground_poly(cv, [(-60, D0 + (D1 - D0) * 0.2), (60, D0 + (D1 - D0) * 0.2), (60, D1 - (D1 - D0) * 0.2), (-60, D1 - (D1 - D0) * 0.2)], (90, 170, 215))
        rng = random.Random(e['seed'])
        flow = e.get('flow', 1.2)
        if abs(flow) < 0.6:
            flow = 0.6 if flow >= 0 else -0.6      # water must always visibly move
        # gentle wave bands drifting with the current
        for k in range(4):
            Dk = D0 + (D1 - D0) * (0.15 + 0.23 * k)
            pts = [(xx, Dk + 0.08 * math.sin(xx * 0.9 - t * flow * 1.6 + k)) for xx in range(-30, 31)]
            cv.line([proj(a, b)[:2] for a, b in pts], (120, 190, 232), max(1.0, proj(0, Dk)[2] * 0.025), cap=False)
        # moving streaks (current) - more and longer than before
        for i in range(120):
            D = rng.uniform(D0 + 0.1, D1 - 0.1)
            ln = rng.uniform(0.5, 1.1)
            x = ((rng.uniform(-30, 30) + t * flow * rng.uniform(0.8, 1.25) + 30) % 60) - 30
            a = proj(x, D)
            b = proj(x + ln * (1 if flow >= 0 else -1), D)
            cv.line([a[:2], b[:2]], (214, 238, 252), max(1.0, a[2] * 0.03), cap=False)
        # foam along both banks
        for Db in (D0 + 0.05, D1 - 0.05):
            for i in range(40):
                x = ((i * 1.5 + t * flow * 0.6 + 30) % 60) - 30
                bx, by, s_ = proj(x, Db)
                cv.ell(bx, by, s_ * 0.18, s_ * 0.03, (230, 245, 252), None, 0)
    return [('decal', e['D1'], fn)]


@element('bridge')
def el_bridge(e, t):
    """wooden bridge from D0 to D1 at x (crossing a river)"""
    x, D0, D1, w = e['x'], e['D0'], e['D1'], e.get('width', 1.4) / 2
    gap = e.get('gap')          # (Da, Db): broken middle part (missing planks, open water)

    def ingap(D):
        return gap is not None and gap[0] < D < gap[1]

    def deck(cv, g):
        segs = [(D0 - 0.4, D1 + 0.4)] if not gap else [(D0 - 0.4, gap[0]), (gap[1], D1 + 0.4)]
        for (a0, a1) in segs:
            ground_poly(cv, [(x - w, a0), (x + w, a0), (x + w, a1), (x - w, a1)], (150, 104, 60))
        n = int((D1 - D0 + 0.8) / 0.35)
        for i in range(n):
            D = D0 - 0.4 + i * 0.35
            if ingap(D):
                continue
            a, b = proj(x - w, D), proj(x + w, D)
            cv.line([a[:2], b[:2]], (110, 74, 42), max(1, a[2] * 0.03), cap=False)
        if gap:
            # splintered plank ends hanging down into the water
            for Dg, sg in ((gap[0], 1), (gap[1], -1)):
                for j in range(4):
                    xx = x - w * 0.8 + j * w * 0.53
                    a = proj(xx, Dg)
                    b = proj(xx + 0.05 * (j - 1.5), Dg + sg * 0.18, -0.12 - 0.05 * (j % 2))
                    cv.line([a[:2], b[:2]], (126, 86, 48), max(1, a[2] * 0.05))

    def rail(side):
        def fn(cv, g):
            xs = x + side * w
            run = []
            for i in range(6):
                D = lerp(D0 - 0.4, D1 + 0.4, i / 5)
                if ingap(D):
                    if run:
                        cv.line(run, (130, 88, 50), proj(xs, (D0 + D1) / 2)[2] * 0.07)
                    run = []
                    continue
                bx, by, s = proj(xs, D)
                bx2, by2, _ = proj(xs, D, 0.9)
                cv.line([(bx, by), (bx2, by2)], (110, 74, 42), s * 0.08)
                run.append((bx2, by2))
            if len(run) > 1:
                cv.line(run, (130, 88, 50), proj(xs, (D0 + D1) / 2)[2] * 0.07)
        return fn
    return [('decal', D1 - 0.002, deck), ('stand', D0, rail(-1)), ('stand', D0, rail(1))]


# ======================================================================= standing elements
def bush_draw(cv, x, D, r, h=0.75, flowers=True, wide=1.0, night=False):
    frame(cv, x, D)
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


@element('bush')
def el_bush(e, t):
    return [('stand', e['D'], lambda cv, g: bush_draw(cv, e['x'], e['D'], e.get('r', (e['seed'] % 10) / 10), e.get('h', 0.8) * e.get('scale', 1),
                                                     e.get('flowers', True), e.get('wide', 1.0) * e.get('scale', 1)))]


@element('hedge_ring')
def el_hedge_ring(e, t):
    """ring of flowering bushes around (x,D) radius r with a gap at the front (gap = half width)"""
    out = []
    x, D, r, gap = e['x'], e['D'], e.get('r', 5.0), e.get('gap', 2.0)
    n = e.get('n', 56)
    for i in range(n):
        a = 2 * math.pi * i / n
        bx, bD = x + r * math.cos(a), D + r * math.sin(a)
        if abs(bx - x) < gap and bD < D:
            continue
        rr = ((i * 37) % 10) / 10
        out.append(('stand', bD, (lambda bx=bx, bD=bD, rr=rr: (lambda cv, g: bush_draw(cv, bx, bD, rr, 0.7, True, 0.85)))()))
    return out


TREE_FRUITS = [(-1.1, -4.1), (0.6, -4.3), (-0.3, -5.0), (1.2, -5.1), (0.2, -4.0), (-0.9, -5.3)]
TREE_BRANCH = ((0.1, -2.45), (1.35, -3.3))


def tree_fruit(e, j):
    """world (x, D, h) of fruit j (0-5) on a 'tree' element"""
    s = e.get('scale', 1.0)
    fx, fy = TREE_FRUITS[j]
    return e['x'] + fx * s, e['D'] - 0.05, -fy * s


def tree_branch(e, u=1.0):
    """world (x, h) on the right-hand branch of a 'tree' (u=0 at trunk, 1 at tip); stand on it at D-0.15"""
    s = e.get('scale', 1.0)
    (ax, ay), (bx, by) = TREE_BRANCH
    return e['x'] + lerp(ax, bx, u) * s, -lerp(ay, by, u) * s + 0.08 * s


@element('tree')
def el_tree(e, t):
    def fn(cv, g):
        s = e.get('scale', 1.0)
        shake = any(a <= t < b for a, b in e.get('shake', []))
        frame(cv, e['x'] + (math.sin(t * 45) * 0.06 if shake else 0.0), e['D'])
        cv.sc(s)
        h = 4.2
        cv.poly([(-0.32, 0.05), (0.32, 0.05), (0.2, -h), (-0.2, -h)], (120, 82, 52), OL, 0.03)
        k = e['seed']
        for j, (ox, oy, r) in enumerate([(-1.0, -4.4, 1.3), (1.0, -4.6, 1.2), (0, -5.4, 1.5), (-0.3, -4.1, 1.0), (0.7, -5.9, 0.9)]):
            cv.circ(ox, oy, r, LEAF[(j + k) % 4], OL, 0.03, 22)
            cv.circ(ox - r * 0.3, oy - r * 0.3, r * 0.35, shade(LEAF[(j + k) % 4], 1.15), None, 0, 12)
        if e.get('branch', True):
            cv.poly([(0.05, -2.3), (1.4, -3.18), (1.42, -3.36), (0.05, -2.62)], (120, 82, 52), OL, 0.025)
            cv.circ(1.5, -3.3, 0.28, LEAF[k % 4], OL, 0.02, 14)
            cv.circ(1.25, -3.45, 0.2, LEAF[(k + 1) % 4], OL, 0.02, 12)
        fruit = e.get('fruit')
        if fruit:
            col = {'mango': (250, 170, 40), 'apple': (220, 50, 50), 'orange': (250, 140, 30), 'peach': (255, 160, 120)}.get(fruit, (250, 170, 40))
            gone = e.get('gone', {})
            for j, (ox, oy) in enumerate(TREE_FRUITS):
                if j in gone and t >= gone[j]:
                    continue
                if j < e.get('fruits', 6):
                    cv.circ(ox, oy, 0.13, col, OL, 0.012, 12)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('palm')
def el_palm(e, t):
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        h = 5.5
        bend = e.get('bend', 0.8)
        pts = qbez((0, 0), (bend * 0.2, -h * 0.5), (bend, -h), 12)
        for i in range(len(pts) - 1):
            cv.limb([pts[i], pts[i + 1]], (150, 110, 70) if i % 2 else (136, 98, 60), 0.32 - i * 0.012, OL, 0.02)
        tx, ty = pts[-1]
        if e.get('coconuts', 3):
            for j in range(e.get('coconuts', 3)):
                cv.circ(tx - 0.15 + j * 0.15, ty + 0.15, 0.14, (120, 80, 46), OL, 0.012)
        for j in range(8):
            a = -math.pi + j * math.pi / 7 + math.sin(t * 0.9 + j) * 0.04
            ex, ey = tx + math.cos(a) * 2.6, ty + math.sin(a) * 0.9 + 1.4 * abs(math.cos(a))
            c = LEAF[j % 4]
            cv.poly(qbez((tx, ty), ((tx + ex) / 2, ty - 0.9), (ex, ey), 10) + qbez((ex, ey), ((tx + ex) / 2, ty - 0.25), (tx, ty), 10), c, OL, 0.02)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('banana_tree')
def el_banana_tree(e, t):
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        cv.poly([(-0.2, 0.05), (0.2, 0.05), (0.14, -2.6), (-0.14, -2.6)], (130, 160, 80), OL, 0.025)
        for j in range(6):
            a = -2.6 + j * 0.42 + math.sin(t + j) * 0.04
            ex, ey = math.cos(a) * 1.8, -2.6 + math.sin(a) * 1.4
            cv.poly(qbez((0, -2.6), (ex * 0.5, ey - 0.6), (ex, ey), 10) + qbez((ex, ey), (ex * 0.5, ey - 0.1), (0, -2.6), 10), LEAF[j % 4], OL, 0.02)
        for j in range(e.get('bananas', 5)):
            cv.poly(qbez((0.15, -2.35 + j * 0.1), (0.35, -2.2 + j * 0.1), (0.45, -2.4 + j * 0.1), 6) + [(0.4, -2.45 + j * 0.1)], (250, 214, 50), OL, 0.01)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('rock')
def el_rock(e, t):
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        cv.poly(bez((-0.6, 0.02), (-0.7, -0.6), (0.2, -0.9), (0.65, 0.02), 14), (150, 150, 156), OL, 0.025)
        cv.ell(-0.15, -0.45, 0.2, 0.1, (176, 176, 182), None, 0, -0.3)
        if e.get('moss', True):
            cv.ell(0.2, -0.05, 0.3, 0.08, (90, 150, 70), None, 0)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('log')
def el_log(e, t):
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        L = e.get('length', 1.6) / 2
        cv.poly([(-L, -0.02), (L, -0.02), (L, -0.42), (-L, -0.42)], (130, 88, 52), OL, 0.022)
        cv.ell(L, -0.22, 0.12, 0.21, (190, 150, 100), OL, 0.02)
        cv.ell(L, -0.22, 0.06, 0.11, (160, 120, 76), None, 0)
        for k in range(4):
            cv.line([(-L + 0.2 + k * 0.35, -0.3), (-L + 0.4 + k * 0.35, -0.32)], (100, 66, 40), 0.02)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('mushroom')
def el_mushroom(e, t):
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        cv.poly([(-0.08, 0), (0.08, 0), (0.06, -0.3), (-0.06, -0.3)], (250, 240, 220), OL, 0.015)
        cv.poly(ell_pts(0, -0.3, 0.26, 0.2, 0, 16, math.pi, 2 * math.pi), (220, 50, 50), OL, 0.015)
        for (ox, oy) in [(-0.12, -0.38), (0.05, -0.44), (0.15, -0.36)]:
            cv.circ(ox, oy, 0.035, (255, 255, 255), None, 0, 8)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('stump')
def el_stump(e, t):
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        cv.poly([(-0.4, 0.02), (0.4, 0.02), (0.32, -0.5), (-0.32, -0.5)], (130, 88, 52), OL, 0.022)
        cv.ell(0, -0.5, 0.32, 0.09, (200, 160, 110), OL, 0.02)
        cv.line(ell_pts(0, -0.5, 0.18, 0.05, 0, 16), (160, 120, 76), 0.012)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('flowers')
def el_flowers(e, t):
    def fn(cv, g):
        rng = random.Random(e['seed'])
        for i in range(e.get('n', 12)):
            fx = e['x'] + rng.uniform(-1, 1) * e.get('w', 1.2)
            fD = e['D'] + rng.uniform(-0.4, 0.4)
            frame(cv, fx, fD)
            col = rng.choice([(255, 214, 60), (250, 120, 160), (255, 255, 255), (200, 120, 240)])
            cv.line([(0, 0), (0, -0.25)], (70, 140, 60), 0.02)
            for k in range(5):
                a = k * 1.256
                cv.circ(math.cos(a) * 0.05, -0.27 + math.sin(a) * 0.05, 0.04, col, None, 0, 8)
            cv.circ(0, -0.27, 0.03, (250, 160, 40), None, 0, 8)
            cv.pop()
    return [('stand', e['D'] + 0.4, fn)]


@element('fern')
def el_fern(e, t):
    def fn(cv, g):
        r = e['seed'] * 0.37
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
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
    return [('stand', e['D'], fn)]


@element('table')
def el_table(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        kind = e.get('style', 'fruit')
        cv.poly([(-0.9, -0.75), (0.9, -0.75), (0.85, -0.68), (-0.85, -0.68)], (150, 98, 56), OL, 0.02)
        cv.poly([(-0.95, -0.82), (0.95, -0.82), (0.95, -0.72), (-0.95, -0.72)], (176, 120, 70), OL, 0.02)
        for lx in (-0.75, 0.75):
            cv.poly([(lx - 0.05, -0.72), (lx + 0.05, -0.72), (lx + 0.05, 0), (lx - 0.05, 0)], (130, 86, 50), OL, 0.015)
        cloth = e.get('cloth', (236, 92, 80))
        cv.poly([(-0.95, -0.8), (0.95, -0.8), (0.9, -0.5), (-0.9, -0.5)], cloth, OL, 0.015)
        for k in range(6):
            cv.poly([(-0.9 + k * 0.3, -0.5), (-0.75 + k * 0.3, -0.5), (-0.825 + k * 0.3, -0.42)], (250, 220, 90), None, 0)
        if kind == 'fruit':
            cv.ell(-0.4, -0.86, 0.35, 0.07, (230, 230, 220), OL, 0.012)
            for j, (ox, c) in enumerate([(-0.6, (240, 80, 60)), (-0.45, (250, 170, 40)), (-0.3, (130, 200, 70)), (-0.5, (250, 220, 60)), (-0.35, (180, 60, 140))]):
                cv.circ(ox + 0.05 * j, -0.94 - (j > 2) * 0.08, 0.08, c, OL, 0.01, 12)
            cv.poly(qbez((0.15, -0.88), (0.45, -1.1), (0.75, -0.9), 8) + [(0.75, -0.85), (0.15, -0.84)], (252, 214, 50), OL, 0.012)
            cv.ell(0.45, -1.05, 0.16, 0.2, (60, 150, 60), OL, 0.012)
        elif kind == 'cake':
            cv.push(); cv.tr(0, -0.86); cv.sc(1.8); IT.draw_item(cv, 'cake'); cv.pop()
        else:
            for j, (ox, c) in enumerate([(-0.55, (250, 150, 40)), (-0.2, (230, 60, 90)), (0.15, (120, 200, 90)), (0.5, (250, 210, 60))]):
                cv.poly([(ox - 0.09, -0.82), (ox + 0.09, -0.82), (ox + 0.11, -1.08), (ox - 0.11, -1.08)], c, OL, 0.012)
                cv.line([(ox + 0.04, -1.1), (ox + 0.08, -1.25)], (250, 250, 250), 0.015)
        cv.pop()
    return [('stand', e['D'], fn)]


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
    glow_at(cv, glow, 0, 0.34, 0.75, col)
    cv.pop()


@element('lights')
def el_lights(e, t):
    """poles at points [(x,D)...] joined by string lights (h=3.6)"""
    pts = e['points']
    out = []
    for (x, D) in pts:
        def pole(cv, g, x=x, D=D):
            frame(cv, x, D)
            cv.poly([(-0.07, 0), (0.07, 0), (0.06, -3.6), (-0.06, -3.6)], (130, 88, 52), OL, 0.018)
            for k in range(5):
                cv.ell(0.03, -0.5 - k * 0.65, 0.12, 0.06, LEAF[k % 4], OL, 0.01, 0.6)
            cv.circ(0, -3.65, 0.09, (255, 230, 120), OL, 0.012)
            glow_at(cv, g, 0, -3.65, 0.5 * e.get('glow', 1.0), (255, 220, 120))
            cv.pop()
        out.append(('stand', D, pole))

    def strings(cv, glow):
        cols = [(255, 214, 90), (255, 120, 120), (120, 220, 255), (180, 255, 140)]
        for i in range(len(pts) - 1 + (1 if e.get('closed') else 0)):
            p0, p1 = pts[i], pts[(i + 1) % len(pts)]
            a = proj(p0[0], p0[1], 3.55)
            b = proj(p1[0], p1[1], 3.55)
            mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.6 * (a[2] + b[2]) / 2)
            line = qbez(a[:2], mid, b[:2], 16)
            cv.line(line, (70, 50, 40), 1.4, cap=False)
            for j in range(1, 16, 2):
                x, y = line[j]
                sz = (a[2] + b[2]) * 0.5 * 0.06
                c = cols[(j // 2 + i) % 4]
                tw = 0.75 + 0.25 * math.sin(t * 4 + j + i)
                cv.circ(x, y + sz, sz, c, None, 0, 10)
                P = cv.ap([(x, y + sz)])[0]
                glow.append((P[0], P[1], sz * 4.5 * e.get('glow', 1.0) * tw * cv.sf() * K, c))
    out.append(('stand', max(p[1] for p in pts) + 0.5, strings))
    return out


@element('gate')
def el_gate(e, t):
    x0, D0 = e['x'], e['D']
    text = e.get('text', 'JUNGLE CELEBRATION')

    def fn(cv, glow):
        s = frame(cv, x0, D0)
        wood, wood2 = (138, 92, 52), (112, 72, 40)
        for sx in (-1.7, 1.7):
            cv.poly([(sx - 0.22, 0.05), (sx + 0.22, 0.05), (sx + 0.18, -4.7), (sx - 0.18, -4.7)], wood, OL, 0.03)
            for k in range(6):
                cv.line([(sx - 0.1, -0.4 - k * 0.75), (sx + 0.05, -0.75 - k * 0.75)], wood2, 0.03)
            cv.ell(sx, -4.75, 0.26, 0.12, wood2, OL, 0.025)
        outer = qbez((-2.05, -4.5), (0, -6.3), (2.05, -4.5), 24)
        inner = qbez((1.75, -4.25), (0, -5.85), (-1.75, -4.25), 24)
        cv.poly(outer + inner, wood, OL, 0.03)
        cv.poly([(-1.95, -4.05), (1.95, -4.05), (1.95, -3.8), (-1.95, -3.8)], wood2, OL, 0.025)
        cv.poly([(-1.42, -4.72), (1.42, -4.72), (1.42, -4.1), (-1.42, -4.1)], (196, 146, 86), OL, 0.03)
        cv.poly([(-1.33, -4.66), (1.33, -4.66), (1.33, -4.16), (-1.33, -4.16)], (214, 166, 100), None, 0)
        cv.text(0, -4.41, text, min(0.2, 2.5 / max(1, len(text)) * 1.6), (92, 50, 24))
        for sx, sg in ((-1.7, 1), (1.7, -1)):
            pts = [(sx + 0.2 * math.sin(k * 0.9) * sg, -k * 0.25) for k in range(19)]
            cv.line(pts, (60, 120, 50), 0.05)
            for k in range(1, 19, 2):
                px, py = pts[k]
                cv.ell(px + 0.12 * (1 if k % 4 == 1 else -1), py, 0.13, 0.07, LEAF[k % 4], OL, 0.01, 0.5 * (1 if k % 4 == 1 else -1))
            for k in range(2, 19, 4):
                px, py = pts[k]
                for j in range(5):
                    a = j * 1.256
                    cv.circ(px + math.cos(a) * 0.06, py + math.sin(a) * 0.06, 0.05, (255, 214, 50), None, 0, 8)
                cv.circ(px, py, 0.035, (240, 140, 30), None, 0, 8)
        apts = qbez((-1.9, -4.4), (0, -6.2), (1.9, -4.4), 20)
        for k in range(0, 21):
            px, py = apts[k]
            cv.ell(px, py + 0.05, 0.14, 0.07, LEAF[k % 4], OL, 0.01, 0.6 * (1 if k % 2 else -1))
            if k % 3 == 1:
                for j in range(5):
                    a = j * 1.256
                    cv.circ(px + math.cos(a) * 0.07, py - 0.08 + math.sin(a) * 0.07, 0.055, (255, 214, 50), None, 0, 8)
                cv.circ(px, py - 0.08, 0.04, (240, 140, 30), None, 0, 8)
        ipts = qbez((-1.75, -4.25), (0, -5.85), (1.75, -4.25), 14)
        for k in range(1, 14):
            px, py = ipts[k]
            cv.circ(px, py + 0.08, 0.05, (255, 232, 140), OL, 0.008, 10)
            glow_at(cv, glow, px, py + 0.08, 0.32, (255, 220, 120))
        cv.pop()
        for lx, col, ph in ((-1.3, (240, 90, 60), 0.0), (1.3, (250, 180, 50), 1.7)):
            bx, by, s2 = proj(x0 + lx, D0 - 0.02, 3.8)
            lantern_draw(cv, glow, bx, by, s2, col, t, ph)
    return [('stand', D0, fn)]


def branch(cv, x0, y0, x1, y1, w0, w1, bend, col):
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - bend
    c = qbez((x0, y0), (mx, my), (x1, y1), 12)
    top, bot = [], []
    for i, (x, y) in enumerate(c):
        w = lerp(w0, w1, i / 12) / 2
        top.append((x, y - w))
        bot.append((x, y + w))
    cv.poly(top + bot[::-1], col, OL, 0.03)
    return c


def leafclump(cv, x, y, r, k):
    for j, (ox, oy, rr) in enumerate([(-0.6, 0.1, 0.7), (0.6, 0.15, 0.7), (0, -0.35, 0.85), (0, 0.3, 0.6)]):
        cv.circ(x + ox * r, y + oy * r, rr * r, LEAF[(j + k) % 4], OL, 0.025, 20)
    cv.circ(x - 0.25 * r, y - 0.5 * r, 0.3 * r, shade(LEAF[k % 4], 1.18), None, 0, 12)


def big_tree_geom(e):
    """useful world points of the big tree (for climbing / rope scripts)"""
    tx, D = e['x'], e['D']
    return dict(trunk_x=tx, D=D, low_branch=(tx + 0.6, tx + 2.2, 3.05), high_branch=(tx + 0.55, tx + 3.5, 5.72),
                pivot=(tx + 2.8, 9.0), rope_len=6.6, climb_D=D - 0.15)


@element('big_tree')
def el_big_tree(e, t):
    tx, D0 = e['x'], e['D']

    def fn(cv, g):
        frame(cv, 0, D0)
        bark = (112, 76, 48)
        for j, (ox, oy, r) in enumerate([(-3.0, -11.0, 2.6), (1.0, -11.8, 2.9), (3.8, -10.6, 2.2), (-1.0, -13.4, 2.8), (2.6, -13.2, 2.2), (-4.4, -12.6, 2.0), (5.2, -11.8, 1.6)]):
            cv.circ(tx + ox, oy, r, shade(LEAF[j % 4], 0.82), OL, 0.03, 26)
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
        branch(cv, tx + 0.6, -3.1, tx + 2.2, -3.05, 0.5, 0.18, 0.15, bark)
        leafclump(cv, tx + 2.3, -3.2, 0.42, 1)
        branch(cv, tx - 0.6, -3.6, tx - 2.0, -4.4, 0.45, 0.15, 0.2, bark)
        leafclump(cv, tx - 2.1, -4.5, 0.5, 2)
        branch(cv, tx + 0.55, -5.5, tx + 3.5, -5.45, 0.55, 0.22, 0.2, bark)
        leafclump(cv, tx + 3.7, -5.6, 0.5, 0)
        branch(cv, tx + 0.5, -8.9, tx + 3.4, -9.05, 0.5, 0.2, 0.25, bark)
        branch(cv, tx - 0.5, -9.4, tx - 3.0, -10.2, 0.5, 0.2, 0.3, bark)
        for j, (ox, oy, r) in enumerate([(-2.4, -10.0, 1.5), (3.6, -9.6, 1.25), (0.3, -11.0, 1.7), (-3.8, -10.6, 1.2), (1.9, -10.4, 1.3)]):
            leafclump(cv, tx + ox, oy, r, j)
        for j, vx in enumerate((-2.6, -1.1, 1.2, 2.9)):
            L2 = 2.2 + (j % 2) * 1.4
            sw = math.sin(t * 0.9 + j) * 0.1
            pts = qbez((tx + vx, -9.6), (tx + vx + sw, -9.6 + L2 * 0.5), (tx + vx + sw * 2, -9.6 + L2), 8)
            cv.line(pts, (56, 100, 44), 0.045)
            for k in range(1, 9, 2):
                px, py = pts[k]
                cv.ell(px + 0.08, py, 0.12, 0.055, LEAF[k % 4], OL, 0.008, 0.6)
        cv.pop()
    out = [('stand', D0, fn)]
    if e.get('rope', False):
        def rope(cv, g):
            busy = e.get('_rope_state')
            st = busy(t) if busy else None
            geo = big_tree_geom(e)
            px, py, s = proj(geo['pivot'][0], D0, geo['pivot'][1])
            green = (70, 128, 52)
            if st is None or st[0] == 'hang':
                sway = st[1] if st else math.sin(t * 0.8) * 0.03
                L = geo['rope_len']
                ex = px + math.sin(sway) * L * s
                ey = py + math.cos(sway) * L * s
                mid = ((px + ex) / 2 + math.sin(sway) * 0.3 * s, (py + ey) / 2)
                pts = qbez((px, py), mid, (ex, ey), 12)
                cv.line(pts, (40, 70, 30), 0.17 * s)
                cv.line(pts, green, 0.12 * s)
                cv.circ(ex, ey, 0.1 * s, green, (40, 70, 30), 0.02)
            else:
                hx, hy = st[1], st[2]
                cv.line([(px, py), (hx, hy)], (40, 70, 30), 0.17 * s)
                cv.line([(px, py), (hx, hy)], green, 0.12 * s)
                dx, dy = hx - px, hy - py
                n = math.hypot(dx, dy) + 1e-6
                tail = qbez((hx, hy), (hx + dx / n * 0.4 * s, hy + 0.6 * s), (hx + dx / n * 0.6 * s, hy + 1.3 * s), 8)
                cv.line(tail, (40, 70, 30), 0.17 * s)
                cv.line(tail, green, 0.12 * s)
        out.append(('stand', D0 - 0.05, rope))
    return out


@element('hut')
def el_hut(e, t):
    """thatched jungle hut with a door; door faces camera"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        wall = e.get('wall', (196, 150, 96))
        cv.poly([(-1.6, 0.02), (1.6, 0.02), (1.5, -2.2), (-1.5, -2.2)], wall, OL, 0.03)
        for k in range(9):
            cv.line([(-1.5 + k * 0.37, -0.05), (-1.48 + k * 0.37, -2.15)], shade(wall, 0.85), 0.03)
        cv.poly([(-0.45, 0.02), (0.45, 0.02), (0.45, -1.5), (-0.45, -1.5)], (110, 72, 42), OL, 0.025)
        cv.circ(0.3, -0.75, 0.05, (230, 190, 80), None, 0, 8)
        cv.poly([(1.0, -1.0), (1.35, -1.0), (1.35, -1.5), (1.0, -1.5)], (250, 230, 150) if e.get('lit') else (80, 60, 40), OL, 0.02)
        if e.get('lit'):
            glow_at(cv, g, 1.17, -1.25, 0.6, (255, 210, 120))
        roof = [(-2.2, -2.0), (0, -4.3), (2.2, -2.0)]
        cv.poly(roof, (214, 176, 90), OL, 0.03)
        for k in range(12):
            u = k / 11
            x = lerp(-2.1, 2.1, u)
            cv.line([(x, -2.05), (x * 0.15, -4.0)], (180, 140, 66), 0.03)
        for k in range(14):
            x = -2.15 + k * 0.33
            cv.line([(x, -2.0), (x + 0.05, -1.82)], (180, 140, 66), 0.05)
        if e.get('sign'):
            cv.poly([(-0.8, -2.55), (0.8, -2.55), (0.8, -2.15), (-0.8, -2.15)], (230, 190, 120), OL, 0.02)
            cv.text(0, -2.35, e['sign'], min(0.17, 2.0 / max(1, len(e['sign']))), (92, 50, 24))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('sign')
def el_sign(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        txt = e.get('text', 'HELLO')
        w = max(0.7, len(txt) * 0.11)
        cv.poly([(-0.06, 0), (0.06, 0), (0.06, -1.3), (-0.06, -1.3)], (120, 82, 50), OL, 0.02)
        # flips=[(t0, t1)]: someone turned the arrow around (points LEFT during that window); spin=t -> spinning
        fl = any(a <= t < b for (a, b) in e.get('flips', []))
        d = -1 if (e.get('left', False) != fl) else 1
        if any(a <= t < b for (a, b) in e.get('spin', [])):
            d = math.cos(t * 14)
        cv.poly([(-d * w / 2, -1.6), (d * w / 2, -1.6), (d * (w / 2 + 0.12), -1.38), (d * w / 2, -1.15), (-d * w / 2, -1.15)], (214, 166, 100), OL, 0.022)
        cv.text(0, -1.38, txt, 0.15, (92, 50, 24))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('fence')
def el_fence(e, t):
    def fn(cv, g):
        x0, x1, D = e['x0'], e['x1'], e['D']
        n = int(abs(x1 - x0) / 0.5) + 1
        tops = []
        for i in range(n):
            x = lerp(x0, x1, i / max(1, n - 1))
            a = proj(x, D)
            b = proj(x, D, 0.9)
            cv.line([a[:2], b[:2]], OL, a[2] * 0.12)
            cv.line([a[:2], b[:2]], (176, 124, 70), a[2] * 0.09)
            tops.append(b[:2])
        for hh in (0.35, 0.7):
            pts = [proj(lerp(x0, x1, i / max(1, n - 1)), D, hh)[:2] for i in range(n)]
            s = proj(x0, D)[2]
            cv.line(pts, OL, s * 0.08)
            cv.line(pts, (150, 104, 60), s * 0.055)
    return [('stand', e['D'], fn)]


@element('campfire')
def el_campfire(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        for a in (-0.5, 0.5):
            cv.push(); cv.rot(a)
            cv.poly([(-0.45, -0.05), (0.45, -0.05), (0.45, -0.17), (-0.45, -0.17)], (110, 70, 40), OL, 0.018)
            cv.pop()
        for k in range(7):
            a = k * 2 * math.pi / 7
            cv.ell(math.cos(a) * 0.55, math.sin(a) * 0.1, 0.12, 0.07, (140, 140, 146), OL, 0.012)
        for j, (col, sc) in enumerate([((240, 90, 30), 1.0), ((250, 170, 40), 0.7), ((255, 236, 140), 0.4)]):
            fl = []
            n = 9
            for i in range(n + 1):
                u = i / n
                x = lerp(-0.4, 0.4, u) * sc
                hgt = (math.sin(u * math.pi) * (0.9 + 0.25 * math.sin(t * 9 + i * 1.7 + j))) * sc
                fl.append((x, -0.1 - hgt * (1.0 if i % 2 else 0.65)))
            cv.poly([(-0.4 * sc, -0.08)] + fl + [(0.4 * sc, -0.08)], col, None, 0)
        glow_at(cv, g, 0, -0.5, 2.6, (255, 160, 60))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('stage')
def el_stage(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.poly([(-2.2, 0.02), (2.2, 0.02), (2.2, -0.55), (-2.2, -0.55)], (150, 98, 56), OL, 0.025)
        cv.poly([(-2.3, -0.55), (2.3, -0.55), (2.3, -0.65), (-2.3, -0.65)], (176, 120, 70), OL, 0.02)
        for k in range(8):
            c = [(240, 80, 80), (250, 200, 60), (80, 160, 240), (120, 210, 90)][k % 4]
            cv.poly([(-2.2 + k * 0.55, -3.6), (-1.65 + k * 0.55, -3.6), (-1.925 + k * 0.55, -3.2)], c, OL, 0.01)
        cv.line([(-2.2, -3.6), (2.2, -3.6)], (90, 60, 40), 0.03)
        for sx in (-2.2, 2.2):
            cv.poly([(sx - 0.08, -0.6), (sx + 0.08, -0.6), (sx + 0.08, -3.7), (sx - 0.08, -3.7)], (130, 88, 52), OL, 0.018)
        cv.pop()
    return [('stand', e['D'] + 0.1, fn)]


@element('balloons')
def el_balloons(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        for i in range(e.get('n', 5)):
            ox = (i - 2) * 0.22
            sw = math.sin(t * 1.3 + i) * 0.05
            col = IT.BALLOON_COLS[i % 5]
            cv.line(qbez((0, -0.9), (ox * 0.5, -1.4), (ox + sw, -1.9 - (i % 2) * 0.25), 8), (90, 90, 90), 0.01)
            cv.ell(ox + sw, -2.1 - (i % 2) * 0.25, 0.2, 0.25, col, OL, 0.015)
            cv.ell(ox + sw - 0.06, -2.18 - (i % 2) * 0.25, 0.05, 0.08, shade(col, 1.4), None, 0, 0.3)
        cv.poly([(-0.05, 0), (0.05, 0), (0.04, -0.9), (-0.04, -0.9)], (130, 88, 52), OL, 0.012)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('waterfall')
def el_waterfall(e, t):
    """background cliff + waterfall (place at D 18-30) feeding a pond/river"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        cv.poly([(-6, 0.05), (-4.5, -7), (-1.6, -8.5), (1.6, -8.5), (4.5, -7.5), (6, 0.05)], (130, 126, 120), OL, 0.04)
        for (ox, oy, r) in [(-3.5, -5, 1.0), (3.4, -4.4, 1.2), (-2.2, -2.0, 0.8), (2.6, -1.6, 0.9)]:
            cv.circ(ox, oy, r, (150, 146, 140), None, 0)
        for (ox, oy, r) in [(-4.4, -7.2, 1.2), (-2.4, -8.6, 1.1), (2.6, -8.6, 1.2), (4.4, -7.6, 1.0)]:
            cv.circ(ox, oy, r, LEAF[int(abs(ox)) % 4], OL, 0.03)
        cv.poly([(-1.2, -8.3), (1.2, -8.3), (1.5, 0.0), (-1.5, 0.0)], (150, 200, 240), None, 0)
        for k in range(8):
            x = -1.1 + k * 0.32
            ph = (t * 2.5 + k * 0.37) % 1
            cv.line([(x, -8.3 + ph * 2), (x + 0.04, -8.3 + ph * 2 + 2.5)], (230, 245, 255), 0.08)
            cv.line([(x, -4.5 + ph * 2), (x + 0.04, -4.5 + ph * 2 + 2.2)], (230, 245, 255), 0.08)
        for k in range(6):
            cv.circ(-1.4 + k * 0.56, -0.1 + 0.08 * math.sin(t * 6 + k), 0.38, (240, 250, 255), None, 0)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('bigleaf')
def el_bigleaf(e, t):
    """foreground framing leaves (use at D 2-3 near the edges)"""
    return el_fern(dict(e, scale=e.get('scale', 1.2)), t)


@element('mud')
def el_mud(e, t):
    """muddy puddle at (x, D), x-radius r, depth-radius rd; slow bubbles"""
    def fn(cv, g):
        x, D, r = e['x'], e['D'], e.get('r', 1.8)
        rd = e.get('rd', r * 0.6)
        rng = random.Random(e['seed'])
        wob = [1 + 0.12 * math.sin(i * 1.7 + e['seed']) for i in range(48)]
        for k, col in enumerate([(104, 74, 46), (122, 88, 54), (138, 102, 62)]):
            q = 1.08 - k * 0.28
            pts = [(x + r * q * wob[i] * math.cos(2 * math.pi * i / 48), D + rd * q * wob[i] * math.sin(2 * math.pi * i / 48)) for i in range(48)]
            cv.poly([proj(a, b)[:2] for a, b in pts], col, None, 0)
        for i in range(5):
            ph = (t * 0.5 + i * 0.37) % 1.0
            bx, by, s_ = proj(x + rng.uniform(-0.6, 0.6) * r, D + rng.uniform(-0.5, 0.5) * rd)
            rr = s_ * 0.06 * (0.4 + ph)
            if ph < 0.85:
                cv.ell(bx, by, rr, rr * 0.6, (160, 124, 84), (90, 62, 38), 0.01)
    return [('decal', e['D'] + e.get('rd', e.get('r', 1.8) * 0.6), fn)]


@element('carrot_patch')
def el_carrot_patch(e, t):
    """vegetable-garden rows of little carrot tops: rows x n, centred at (x, D), spacing sp"""
    def fn_rows(cv, g):
        x, D = e['x'], e['D']
        rows, n, spc = e.get('rows', 3), e.get('n', 7), e.get('sp', 0.7)
        for r_ in range(rows):
            dD = D + (r_ - (rows - 1) / 2) * 1.1
            pts = [(x - n * spc / 2 - 0.3, dD - 0.25), (x + n * spc / 2 + 0.3, dD - 0.25), (x + n * spc / 2 + 0.3, dD + 0.25), (x - n * spc / 2 - 0.3, dD + 0.25)]
            cv.poly([proj(a, b)[:2] for a, b in pts], (128, 92, 58), None, 0)
    out = [('decal', e['D'] + 2.0, fn_rows)]
    rows, n, spc = e.get('rows', 3), e.get('n', 7), e.get('sp', 0.7)
    for r_ in range(rows):
        dD = e['D'] + (r_ - (rows - 1) / 2) * 1.1
        for i in range(n):
            cx_ = e['x'] + (i - (n - 1) / 2) * spc

            def fn(cv, g, cx_=cx_, dD=dD, i=i):
                frame(cv, cx_, dD)
                sw = math.sin(t * 1.6 + i) * 0.05
                for k, a in enumerate((-0.4, 0.0, 0.4)):
                    cv.ell(math.sin(a + sw) * 0.08, -0.13, 0.03, 0.11, (66 + 14 * k, 160, 62), OL, 0.008, a + sw)
                cv.ell(0, -0.02, 0.06, 0.035, (252, 140, 36), OL, 0.008)
                cv.pop()
            out.append(('stand', dD, fn))
    return out


@element('cabin')
def el_cabin(e, t):
    """wooden log cabin: roof, door, windows (lit=True glows), chimney smoke. scale for far/background cabins"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        sc = e.get('scale', 1.0)
        cv.sc(sc)
        wood = e.get('wall', (150, 98, 58))
        roof = e.get('roof', (170, 60, 50))
        cv.poly([(-1.9, 0.02), (1.9, 0.02), (1.9, -2.0), (-1.9, -2.0)], wood, OL, 0.03)
        for k in range(7):
            y = -0.14 - k * 0.28
            cv.line([(-1.88, y), (1.88, y)], shade(wood, 0.78), 0.035)
            for sx in (-1.95, 1.95):
                cv.circ(sx, y, 0.13, shade(wood, 1.15), OL, 0.012, 10)
        # chimney + smoke
        cv.poly([(0.9, -2.4), (1.3, -2.4), (1.3, -3.4), (0.9, -3.4)], (130, 90, 80), OL, 0.025)
        if e.get('smoke', True):
            for k in range(4):
                ph = (t * 0.35 + k / 4) % 1.0
                cv.circ(1.1 + math.sin(ph * 6 + k) * 0.25 + ph * 0.6, -3.6 - ph * 2.2, 0.18 + ph * 0.35,
                        mix((230, 230, 235), (200, 210, 220), ph), None, 0, 14)
        cv.poly([(-2.3, -1.95), (2.3, -1.95), (0, -3.6)], roof, OL, 0.035)
        cv.poly([(-2.3, -1.95), (2.3, -1.95), (2.1, -2.2), (-2.1, -2.2)], shade(roof, 0.8), None, 0)
        cv.poly([(-0.4, 0.02), (0.4, 0.02), (0.4, -1.35), (-0.4, -1.35)], (96, 60, 36), OL, 0.025)
        cv.circ(0.25, -0.65, 0.05, (230, 190, 80), None, 0, 8)
        lit = e.get('lit', False)
        for wx in (-1.15, 1.15):
            col = (255, 214, 120) if lit else (150, 200, 230)
            cv.poly([(wx - 0.38, -0.85), (wx + 0.38, -0.85), (wx + 0.38, -1.45), (wx - 0.38, -1.45)], col, OL, 0.025)
            cv.line([(wx, -0.85), (wx, -1.45)], OL, 0.02)
            cv.line([(wx - 0.38, -1.15), (wx + 0.38, -1.15)], OL, 0.02)
            if lit:
                glow_at(cv, g, wx, -1.15, 0.9, (255, 200, 110))
        if e.get('sign'):
            cv.poly([(-0.6, -1.55), (0.6, -1.55), (0.6, -1.85), (-0.6, -1.85)], (230, 200, 140), OL, 0.015)
            cv.text(0, -1.7, e['sign'], 0.18, (90, 50, 30))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('sugarcane')
def el_sugarcane(e, t):
    """sugarcane (gannah) field: dense tall canes with long leaves; x centre, width w, rows from D to D+depth.
    shake=[(t0, t1, x0, x1), ...] makes the canes between x0..x1 rustle (someone hiding inside)"""
    rng = random.Random(e['seed'])
    w, depth, hh = e.get('w', 6.0), e.get('depth', 2.0), e.get('h', 2.6)
    out = []
    rows = max(1, int(depth / 0.45))
    for r_ in range(rows):
        D = e['D'] + r_ * 0.45
        canes = [(e['x'] + rng.uniform(-w / 2, w / 2), rng.uniform(0.85, 1.15), rng.random()) for _ in range(int(w * 3))]

        def fn(cv, g, D=D, canes=canes, r_=r_):
            for (cx_, k, ph) in sorted(canes):
                frame(cv, cx_, D)
                H = hh * k
                sw = math.sin(t * 1.3 + ph * 6 + cx_ * 0.3) * 0.08
                for (s0, s1, sx0, sx1) in e.get('shake', ()):
                    if s0 <= t < s1 and sx0 <= cx_ <= sx1:
                        sw += math.sin(t * 22 + ph * 9) * 0.22 * math.sin(math.pi * (t - s0) / (s1 - s0))
                stalk = (150, 170, 70) if (r_ + int(ph * 3)) % 2 else (130, 150, 64)
                cv.line([(0, 0), (sw * 0.5, -H * 0.5), (sw, -H)], OL, 0.11)
                cv.line([(0, 0), (sw * 0.5, -H * 0.5), (sw, -H)], stalk, 0.075)
                for j in range(1, 6):
                    y = -H * j / 6
                    cv.line([(sw * j / 6 - 0.05, y), (sw * j / 6 + 0.05, y)], shade(stalk, 0.7), 0.02)
                for j in range(4):
                    a = (-1 if (j + int(ph * 7)) % 2 else 1)
                    y = -H * (0.55 + j * 0.13)
                    tip = (sw + a * (0.7 + 0.15 * j), y + 0.25 + 0.1 * math.sin(t * 2 + j + ph))
                    cv.poly(qbez((sw, y), (sw + a * 0.35, y - 0.25), tip, 6) + qbez(tip, (sw + a * 0.3, y - 0.12), (sw, y + 0.05), 6),
                            (70 + 20 * (j % 2), 150, 60), OL, 0.008)
                cv.pop()
        out.append(('stand', D, fn))
    return out


@element('bamboo')
def el_bamboo(e, t):
    """bamboo clump: n tall jointed stems around (x, D)"""
    rng = random.Random(e['seed'])
    stems = [(e['x'] + rng.uniform(-0.6, 0.6), e['D'] + rng.uniform(-0.3, 0.3), rng.uniform(3.0, 4.6), rng.random()) for _ in range(e.get('n', 7))]
    out = []
    for (bx_, bD, H, ph) in stems:
        def fn(cv, g, bx_=bx_, bD=bD, H=H, ph=ph):
            frame(cv, bx_, bD)
            sw = math.sin(t * 0.9 + ph * 5) * 0.12
            col = (120, 170, 80) if ph > 0.5 else (100, 156, 70)
            cv.line([(0, 0), (sw * 0.4, -H * 0.5), (sw, -H)], OL, 0.15)
            cv.line([(0, 0), (sw * 0.4, -H * 0.5), (sw, -H)], col, 0.11)
            for j in range(1, int(H / 0.5)):
                y = -j * 0.5
                xx = sw * (j * 0.5 / H)
                cv.line([(xx - 0.07, y), (xx + 0.07, y)], shade(col, 0.65), 0.03)
                if j % 2 == 0:
                    a = 1 if j % 4 else -1
                    cv.ell(xx + a * 0.3, y - 0.05, 0.3, 0.07, (80 + 30 * (j % 3), 160, 70), OL, 0.008, a * 0.4)
            cv.pop()
        out.append(('stand', bD, fn))
    return out


@element('footprints')
def el_footprints(e, t):
    """little footprints on the ground along points=[(x,D),...] (step ~0.45 m); appear=t0 shows them only after t0"""
    pts = e['points']
    marks = []
    for i in range(len(pts) - 1):
        (ax, aD), (bx, bD) = pts[i], pts[i + 1]
        L = math.hypot(bx - ax, bD - aD)
        n = max(1, int(L / 0.45))
        for k in range(n):
            u = k / n
            side = 1 if (len(marks) % 2) else -1
            nx, nD = -(bD - aD) / (L or 1), (bx - ax) / (L or 1)
            marks.append((lerp(ax, bx, u) + nx * 0.09 * side, lerp(aD, bD, u) + nD * 0.09 * side))

    def fn(cv, g):
        if t < e.get('appear', -1):
            return
        col = e.get('color', (92, 70, 44))
        for (x, D) in marks:
            bx, by, s = proj(x, D)
            cv.ell(bx, by, s * 0.07, s * 0.025, col, None, 0)
            for j in (-1, 0, 1):
                cv.circ(bx + j * s * 0.045, by - s * 0.035, s * 0.016, col, None, 0, 6)
    return [('decal', max(D for _, D in pts) + 0.1, fn)]


def location_items(loc, t, glow):
    decals, stands = [], []
    for e in loc.elements:
        f = REG.get(e['kind'])
        if f is None:
            raise ValueError('unknown element kind: %s (known: %s)' % (e['kind'], sorted(REG)))
        for layer, D, fn in f(e, t):
            (decals if layer == 'decal' else stands).append((D, fn))
    for x, D, r in loc.grass:
        stands.append((D, (lambda x=x, D=D, r=r: (lambda cv, g: grass_tuft(cv, x, D, r, loc)))()))
    return decals, stands


def overlay_weather(cv, loc, t, glow):
    if getattr(loc, 'current', None):
        from .seaworld import sea_overlay
        sea_overlay(cv, loc, t)
    if loc.fireflies:
        for (x, D, h, ph) in loc.flies:
            xx = x + 0.6 * math.sin(t * 0.7 + ph)
            hh = h + 0.3 * math.sin(t * 1.3 + ph * 2)
            bx, by, s = proj(xx, D, hh)
            on = 0.5 + 0.5 * math.sin(t * 3 + ph * 4)
            if on > 0.3:
                cv.circ(bx, by, max(1.2, s * 0.03), (250, 255, 170), None, 0, 8)
                P = cv.ap([(bx, by)])[0]
                glow.append((P[0], P[1], max(6, s * 0.25 * getattr(loc, 'fly_glow', 1.0)) * cv.sf() * K * on, (220, 255, 140)))
    if getattr(loc, 'snow', False):
        rng = random.Random(loc.seed * 31)
        x0, y0, x1, y1 = -300, CAM.cy - 420 / CAM.Z, 1580, CAM.cy + 420 / CAM.Z
        for i in range(140):
            sp = rng.uniform(30, 70)
            ph = rng.uniform(0, 1)
            x = x0 + ((rng.uniform(0, 1) * (x1 - x0) + math.sin(t * 0.8 + i) * 18) % (x1 - x0))
            y = y0 + ((ph * (y1 - y0) + t * sp) % (y1 - y0))
            r = rng.uniform(1.4, 3.4)
            cv.circ(x, y, r, (255, 255, 255), None, 0, 8)
    rn = loc.rain
    if isinstance(rn, (list, tuple)):
        rn = any(a <= t < b for (a, b) in rn)
    if rn:
        rng = random.Random(int(t * 30))
        x0, y0, x1, y1 = -200, CAM.cy - 400 / CAM.Z, 1480, CAM.cy + 400 / CAM.Z
        for i in range(160):
            x = rng.uniform(x0, x1)
            y = rng.uniform(y0, y1)
            cv.line([(x, y), (x - 4, y + 22)], (200, 215, 240), 1.2, cap=False)


# ======================================================================= ice jungle (EP005)
SNOW_W = (250, 252, 255)
ICE = (176, 222, 246)


def snow_col(t_, night):
    return (150, 166, 206) if night else SNOW_W


@element('icy_tree')
def el_icy_tree(e, t):
    """snow-covered pine with hanging icicles (solid)"""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        shake = any(a <= t < b for a, b in e.get('shake', []))
        frame(cv, e['x'] + (math.sin(t * 45) * 0.05 if shake else 0.0), e['D'])
        cv.sc(s)
        cv.poly([(-0.22, 0.04), (0.22, 0.04), (0.16, -1.0), (-0.16, -1.0)], (110, 78, 54), OL, 0.025)
        green = (40, 104, 84)
        for k in range(4):
            y0 = -0.8 - k * 1.05
            w = 1.55 - k * 0.32
            pts = [(-w, y0), (w, y0), (0, y0 - 1.55)]
            cv.poly(pts, shade(green, 1 + k * 0.06), OL, 0.025)
            # snow on each layer
            cv.poly([(-w * 0.95, y0 - 0.05), (-w * 0.5, y0 - 0.38), (0, y0 - 1.5), (w * 0.5, y0 - 0.38), (w * 0.95, y0 - 0.05),
                     (w * 0.6, y0 - 0.2), (w * 0.3, y0 - 0.1), (0, y0 - 0.26), (-w * 0.3, y0 - 0.1), (-w * 0.6, y0 - 0.2)],
                    SNOW_W, OL, 0.015)
            for j in range(5):
                ix = -w * 0.8 + j * w * 0.4
                L = 0.16 + 0.12 * ((j + k + e['seed']) % 3)
                cv.poly([(ix - 0.04, y0 - 0.03), (ix + 0.04, y0 - 0.03), (ix, y0 + L)], (214, 240, 255), (120, 170, 210), 0.008)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('igloo')
def el_igloo(e, t):
    """ice-block igloo with a dark round doorway facing the camera (solid)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        R = 1.7
        cv.poly(ell_pts(0, 0, R, R * 0.95, 0, 40, math.pi, 2 * math.pi) + [(R, 0.03), (-R, 0.03)], (236, 246, 255), OL, 0.03)
        for k in range(1, 5):
            yy = -k * 0.36
            w = R * math.sqrt(max(0, 1 - (yy / (R * 0.95)) ** 2))
            cv.line([(-w, yy), (w, yy)], (170, 200, 228), 0.025)
            for j in range(-4, 5):
                xx = j * 0.55 + (0.27 if k % 2 else 0)
                if abs(xx) < w - 0.1:
                    cv.line([(xx, yy), (xx, yy + 0.36)], (170, 200, 228), 0.02)
        cv.poly(ell_pts(0.2, -0.0, 0.62, 0.95, 0, 24, math.pi, 2 * math.pi) + [(0.82, 0.03), (-0.42, 0.03)], (226, 240, 252), OL, 0.025)
        dark = (40, 54, 80) if not e.get('lit') else (255, 200, 110)
        cv.poly(ell_pts(0.2, 0.0, 0.4, 0.7, 0, 20, math.pi, 2 * math.pi) + [(0.6, 0.02), (-0.2, 0.02)], dark, OL, 0.02)
        if e.get('lit'):
            glow_at(cv, g, 0.2, -0.3, 1.2, (255, 190, 100))
        cv.poly(ell_pts(-0.5, -1.4, 0.5, 0.2, 0, 16, math.pi, 2 * math.pi), (255, 255, 255), None, 0)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('ice_lake')
def el_ice_lake(e, t):
    """frozen lake: shiny ice you can walk / slide on (NOT water)"""
    def fn(cv, g):
        x, D, r, rd = e['x'], e['D'], e.get('r', 4.0), e.get('rd', 1.6)
        ground_poly(cv, circle_pts(x, D, r * 1.04, 72)[:] if False else [(x + r * 1.04 * math.cos(a), D + rd * 1.08 * math.sin(a)) for a in [i * math.pi / 36 for i in range(72)]],
                    (226, 238, 252))
        ground_poly(cv, [(x + r * math.cos(a), D + rd * math.sin(a)) for a in [i * math.pi / 36 for i in range(72)]], ICE)
        ground_poly(cv, [(x - r * 0.2 + r * 0.6 * math.cos(a), D + rd * 0.1 + rd * 0.55 * math.sin(a)) for a in [i * math.pi / 18 for i in range(36)]],
                    (196, 234, 252))
        rng = random.Random(e['seed'])
        for i in range(14):
            px = x + rng.uniform(-0.8, 0.8) * r
            pD = D + rng.uniform(-0.6, 0.6) * rd
            ph = rng.uniform(0, 6)
            sh = 0.5 + 0.5 * math.sin(t * 1.5 + ph)
            a = proj(px, pD)
            b = proj(px + 0.6, pD - 0.15)
            cv.line([a[:2], b[:2]], mix((214, 242, 255), (255, 255, 255), sh), max(1.0, a[2] * 0.03), cap=False)
        for c in e.get('cracks', []):
            pts = [proj(px, pD)[:2] for (px, pD) in c]
            cv.line(pts, (90, 130, 170), max(1.0, proj(x, D)[2] * 0.02), cap=False)
    return [('decal', e['D'] + e.get('rd', 1.6), fn)]


@element('ice_hole')
def el_ice_hole(e, t):
    """small round fishing hole in the ice (water inside, gently rippling)"""
    def fn(cv, g):
        x, D, r = e['x'], e['D'], e.get('r', 0.45)
        ground_poly(cv, [(x + r * 1.25 * math.cos(a), D + r * 0.55 * math.sin(a)) for a in [i * math.pi / 16 for i in range(32)]], (214, 236, 252))
        ground_poly(cv, [(x + r * math.cos(a), D + r * 0.42 * math.sin(a)) for a in [i * math.pi / 16 for i in range(32)]], (40, 96, 150))
        k = (t * 0.6) % 1.0
        ground_poly(cv, [(x + r * k * 0.8 * math.cos(a), D + r * 0.34 * k * math.sin(a)) for a in [i * math.pi / 12 for i in range(24)]], (70, 130, 186))
    return [('decal', e['D'] + 0.3, fn)]


@element('snowdrift')
def el_snowdrift(e, t):
    """snow pile; feet=[(t0,t1)] -> orange penguin feet sticking out and kicking (someone dived in head first)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        for (a, b) in e.get('feet', []):
            if a <= t < b:
                for s_ in (-1, 1):
                    k = math.sin(t * 16 + s_) * 0.12
                    cv.line([(s_ * 0.12, -0.7), (s_ * 0.16 + k, -1.05)], (40, 44, 58), 0.1)
                    cv.ell(s_ * 0.18 + k, -1.12, 0.14, 0.07, (250, 156, 40), OL, 0.012, s_ * 0.3 + k)
        cv.poly(ell_pts(0, 0, 1.0, 0.85, 0, 30, math.pi, 2 * math.pi) + [(1.0, 0.03), (-1.0, 0.03)], SNOW_W, OL, 0.022)
        cv.ell(-0.3, -0.5, 0.3, 0.14, (255, 255, 255), None, 0)
        cv.line(ell_pts(0, 0, 0.92, 0.75, 0, 20, math.pi * 1.1, math.pi * 1.6), (190, 210, 232), 0.02)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('ice_crystals')
def el_ice_crystals(e, t):
    """cluster of glowing blue ice crystals"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        col = e.get('color', (120, 210, 255))
        for (ox, h, w, a) in ((-0.35, 0.9, 0.18, -0.25), (0.0, 1.4, 0.24, 0.0), (0.32, 1.0, 0.18, 0.3), (0.6, 0.6, 0.14, 0.45)):
            cv.push(); cv.tr(ox, 0); cv.rot(a)
            cv.poly([(-w, 0), (-w * 0.9, -h * 0.8), (0, -h), (w * 0.9, -h * 0.8), (w, 0)], col, OL, 0.015)
            cv.poly([(-w * 0.3, -h * 0.1), (-w * 0.25, -h * 0.75), (0, -h * 0.9), (0, -h * 0.1)], (220, 246, 255), None, 0)
            cv.pop()
        pul = 0.75 + 0.25 * math.sin(t * 2 + e['seed'])
        glow_at(cv, g, 0, -0.7, 1.2 * pul, col)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('cave_wall')
def el_cave_wall(e, t):
    """inside an ice cave: dark blue rock wall + ceiling with icicles framing the scene (place far, D 16-22)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        rock = (52, 70, 120)
        cv.poly([(-40, 0.05), (40, 0.05), (40, -40), (-40, -40)], rock, None, 0)
        for (ox, oy, r) in ((-9, -4, 3.5), (-3, -7, 4), (4, -5, 3.6), (10, -6, 4.2), (0, -1.5, 2.4), (-6, -1, 2.2), (7, -1.4, 2.0)):
            cv.circ(ox, oy, r, shade(rock, 1.12), None, 0)
        for j in range(30):
            ix = -15 + j * 1.05
            L = 0.8 + 1.4 * ((j * 7 + 3) % 5) / 5
            cv.poly([(ix - 0.3, -10.5), (ix + 0.3, -10.5), (ix, -10.5 + L)], (190, 230, 255), (120, 170, 220), 0.03)
        cv.poly([(-40, -10.5), (40, -10.5), (40, -40), (-40, -40)], shade(rock, 0.8), None, 0)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('cave_mouth')
def el_cave_mouth(e, t):
    """big ice cave entrance in a snowy cliff (background, D 13-20, solid)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        cv.poly([(-6, 0.05), (-5.4, -3.6), (-3.2, -5.6), (0, -6.2), (3.4, -5.4), (5.6, -3.2), (6.2, 0.05)], (150, 176, 214), OL, 0.04)
        cv.poly([(-5.6, -3.3), (-3.2, -5.6), (0, -6.2), (3.4, -5.4), (5.4, -3.0), (3.6, -3.8), (0, -4.6), (-3.4, -4.2)], SNOW_W, None, 0)
        cv.poly(ell_pts(0, 0.05, 2.3, 3.2, 0, 28, math.pi, 2 * math.pi) + [(2.3, 0.05), (-2.3, 0.05)], (30, 44, 84), OL, 0.03)
        for j in range(7):
            ix = -1.8 + j * 0.6
            yy = -3.2 * math.sqrt(max(0, 1 - (ix / 2.3) ** 2))
            cv.poly([(ix - 0.12, yy), (ix + 0.12, yy), (ix, yy + 0.4 + 0.2 * (j % 2))], (200, 236, 255), (120, 170, 220), 0.012)
        pul = 0.7 + 0.3 * math.sin(t * 1.6)
        glow_at(cv, g, 0, -1.2, 1.3 * pul, (90, 180, 255))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('snow_sign')
def el_snow_sign(e, t):
    """wooden contest sign / banner with a little snow cap"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        for s_ in (-1, 1):
            cv.poly([(s_ * 1.4 - 0.07, 0.03), (s_ * 1.4 + 0.07, 0.03), (s_ * 1.4 + 0.07, -2.2), (s_ * 1.4 - 0.07, -2.2)], (120, 80, 50), OL, 0.02)
        cv.poly([(-1.7, -1.5), (1.7, -1.5), (1.7, -2.3), (-1.7, -2.3)], (176, 124, 76), OL, 0.025)
        cv.poly([(-1.75, -2.3), (1.75, -2.3), (1.6, -2.42), (-1.6, -2.42)], SNOW_W, OL, 0.012)
        txt = e.get('text', 'SNOWMAN CONTEST')
        cv.text(0, -1.9, txt, min(0.3, 3.1 / max(1, len(txt))), (255, 250, 230))
        cv.pop()
    return [('stand', e['D'], fn)]


# ======================================================================= treetop jungle (EP006)
WOOD = (166, 116, 70)
WOOD_D = (120, 80, 46)


@element('giant_trunk')
def el_giant_trunk(e, t):
    """huge tree trunk rising out of the clouds with a big leafy crown (background, D 14-30)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        cv.poly([(-1.2, 0.5), (1.2, 0.5), (0.9, -9.0), (-0.9, -9.0)], (128, 92, 60), OL, 0.04)
        for k in range(6):
            cv.line([(-0.6 + 0.24 * k, 0.3), (-0.5 + 0.22 * k, -8.6)], (108, 76, 48), 0.05)
        for (ox, oy, r) in ((-3.2, -9.4, 2.6), (3.0, -9.8, 2.8), (0, -11.4, 3.2), (-1.6, -8.2, 2.0), (1.8, -8.4, 2.0)):
            cv.circ(ox, oy, r, LEAF[int(abs(ox * 3)) % 4], OL, 0.04, 24)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('deck')
def el_deck(e, t):
    """wooden treetop platform (walkable) x+-w, D+-d, with its posts going down into the clouds"""
    x, D, w, d = e['x'], e['D'], e.get('w', 3.0), e.get('d', 1.2)

    def under(cv, g):
        for px in (x - w * 0.8, x + w * 0.8):
            a = proj(px, D - d, 0)
            b = proj(px, D - d, -2.5)
            cv.line([a[:2], b[:2]], WOOD_D, a[2] * 0.22)
        a, b = proj(x - w, D - d), proj(x + w, D - d)
        c, dd = proj(x + w, D - d, -0.35), proj(x - w, D - d, -0.35)
        cv.poly([a[:2], b[:2], c[:2], dd[:2]], WOOD_D, OL, max(1, a[2] * 0.02))

    def top(cv, g):
        ground_poly(cv, [(x - w, D - d), (x + w, D - d), (x + w, D + d), (x - w, D + d)], WOOD)
        n = int(2 * w / 0.42)
        for i in range(1, n):
            xx = x - w + i * 2 * w / n
            a, b = proj(xx, D - d), proj(xx, D + d)
            cv.line([a[:2], b[:2]], WOOD_D, max(1, a[2] * 0.015), cap=False)
    return [('decal', D + d + 0.01, top), ('stand', D - d - 0.05, under)]


@element('rope_bridge')
def el_rope_bridge(e, t):
    """left-right rope bridge between two decks: x0..x1 at depth D (walkable); sway=[(t0,t1)] makes it wobble"""
    x0, x1, D, w = e['x0'], e['x1'], e['D'], e.get('width', 0.9) / 2
    sway = any(a <= t < b for a, b in e.get('sway', []))
    sx = math.sin(t * 12) * 0.08 if sway else 0.0

    def deck(cv, g):
        n = int((x1 - x0) / 0.32)
        for i in range(n + 1):
            xx = x0 + i * (x1 - x0) / n
            sag = math.sin(math.pi * i / n) * 0.0
            a, b = proj(xx, D - w + sx), proj(xx + 0.18, D + w + sx)
            c, d_ = proj(xx + 0.18, D - w + sx), proj(xx, D + w + sx)
            cv.poly([a[:2], c[:2], b[:2], d_[:2]], WOOD if i % 2 else shade(WOOD, 0.9), OL, max(1, a[2] * 0.01))

    def rail(side):
        def fn(cv, g):
            Dd = D + side * w + sx
            pts = [proj(x0 + (x1 - x0) * k / 20, Dd, 0.9 - 0.35 * math.sin(math.pi * k / 20))[:2] for k in range(21)]
            for k in range(0, 21, 4):
                xx = x0 + (x1 - x0) * k / 20
                a = proj(xx, Dd, 0)
                b = proj(xx, Dd, 0.9 - 0.35 * math.sin(math.pi * k / 20))
                cv.line([a[:2], b[:2]], (190, 160, 110), max(1, a[2] * 0.025))
            cv.line(pts, (200, 170, 120), max(1, proj(x0, Dd)[2] * 0.035))
        return fn
    return [('decal', D + w + 0.02, deck), ('stand', D - w, rail(-1)), ('stand', D + w, rail(1))]


@element('treehouse')
def el_treehouse(e, t):
    """wooden hut with a round window and a leafy roof; roof_hole=t -> a big broken hole from time t (solid)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        wall = e.get('wall', (190, 140, 88))
        cv.poly([(-1.4, 0.02), (1.4, 0.02), (1.3, -2.0), (-1.3, -2.0)], wall, OL, 0.03)
        for k in range(7):
            cv.line([(-1.3, -0.25 - k * 0.27), (1.3, -0.25 - k * 0.27)], shade(wall, 0.85), 0.02)
        cv.poly([(-0.4, 0.02), (0.4, 0.02), (0.4, -1.3), (-0.4, -1.3)], (110, 72, 42), OL, 0.025)
        cv.circ(0.25, -0.65, 0.05, (230, 190, 70), None, 0, 8)
        cv.circ(-0.9, -1.25, 0.28, (250, 230, 150) if e.get('lit') else (120, 170, 210), OL, 0.02)
        cv.line([(-1.18, -1.25), (-0.62, -1.25)], OL, 0.02)
        roof = e.get('roof', (70, 150, 70))
        cv.poly([(-1.9, -1.9), (1.9, -1.9), (0, -3.5)], roof, OL, 0.03)
        for k in range(5):
            cv.line(qbez((-1.7 + k * 0.85, -1.9), (-1.2 + k * 0.6, -2.4), (0, -3.4), 6), shade(roof, 0.85), 0.025)
        rh = e.get('roof_hole')
        if rh is not None and t >= rh:
            cv.poly([(-0.2, -2.05), (0.6, -2.1), (0.75, -2.5), (0.35, -2.95), (-0.1, -2.7), (-0.35, -2.35)], (60, 40, 30), OL, 0.02)
            for (ax, ay, bx, by) in ((0.6, -2.1, 0.9, -1.95), (-0.35, -2.35, -0.6, -2.3), (0.35, -2.95, 0.45, -3.2)):
                cv.line([(ax, ay), (bx, by)], shade(roof, 0.7), 0.04)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('cloud_puff')
def el_cloud_puff(e, t):
    """big soft cloud drifting slowly at ground level (in the cloud sea around treetops)"""
    def fn(cv, g):
        dx = math.sin(t * 0.25 + e['seed']) * 0.6
        frame(cv, e['x'] + dx, e['D'])
        cv.sc(e.get('scale', 1.0))
        c = (255, 255, 255)
        for (ox, oy, r) in ((-1.2, -0.3, 0.8), (-0.3, -0.7, 1.0), (0.8, -0.5, 0.9), (1.6, -0.2, 0.6), (0.2, -0.1, 0.9)):
            cv.circ(ox, oy, r, c, None, 0, 18)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('glow_mushroom')
def el_glow_mushroom(e, t):
    """giant glowing mushroom (bouncy cap). bounce=[(t0,t1)] squashes the cap"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        col = e.get('color', (90, 220, 255))
        sq = 1.0
        for (a, b) in e.get('bounce', []):
            if a <= t < b:
                u = (t - a) / (b - a)
                sq = 1 - 0.3 * math.sin(math.pi * u)
        cv.poly([(-0.22, 0.02), (0.22, 0.02), (0.16, -1.5), (-0.16, -1.5)], (236, 232, 214), OL, 0.025)
        cv.push(); cv.tr(0, -1.5); cv.sc(1.0 + (1 - sq) * 0.5, sq)
        cv.poly(ell_pts(0, 0, 1.15, 0.85, 0, 30, math.pi, 2 * math.pi) + [(1.15, 0.1), (-1.15, 0.1)], col, OL, 0.03)
        for (ox, oy, r) in ((-0.5, -0.35, 0.16), (0.2, -0.6, 0.13), (0.6, -0.25, 0.12), (-0.1, -0.15, 0.1)):
            cv.circ(ox, oy, r, mix(col, (255, 255, 255), 0.6), None, 0, 10)
        cv.pop()
        pul = 0.7 + 0.3 * math.sin(t * 1.8 + e['seed'])
        glow_at(cv, g, 0, -1.8, 0.9 * pul * s ** 0.2, col)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('geyser')
def el_geyser(e, t):
    """steaming geyser vent; erupt=[(t0,t1)] shoots a tall steam/water column"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        cv.poly(ell_pts(0, 0, 0.75, 0.22, 0, 20), (150, 140, 136), OL, 0.02)
        cv.poly(ell_pts(0, -0.02, 0.4, 0.1, 0, 16), (70, 120, 150), None, 0)
        for (a, b) in e.get('erupt', []):
            if a <= t < b:
                u = (t - a) / (b - a)
                hgt = 5.5 * min(1.0, u * 5) * (1 if u < 0.8 else (1 - u) * 5)
                for k in range(12):
                    yy = -hgt * k / 11
                    r = 0.3 + 0.25 * (k / 11) + 0.1 * math.sin(t * 20 + k)
                    cv.circ(math.sin(t * 13 + k) * 0.1, yy, r, (236, 246, 255), None, 0, 14)
                cv.poly([(-0.18, 0), (0.18, 0), (0.1, -hgt), (-0.1, -hgt)], (170, 220, 245), None, 0)
        for k in range(3):
            ph = (t * 0.5 + k / 3 + e['seed'] * 0.1) % 1.0
            cv.circ(math.sin(ph * 6 + k) * 0.2, -0.3 - ph * 2.2, 0.18 + ph * 0.35, mix((240, 246, 250), (255, 255, 255), ph), None, 0, 12)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('steam')
def el_steam(e, t):
    """soft steam wisps rising from hot water at (x, D)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        for k in range(4):
            ph = (t * 0.35 + k / 4 + e['seed'] * 0.07) % 1.0
            cv.circ(-0.8 + k * 0.5 + math.sin(ph * 5 + k) * 0.2, -ph * 2.0, 0.2 + ph * 0.4, (250, 252, 255), None, 0, 12)
        cv.pop()
    return [('stand', e['D'] - 0.2, fn)]


@element('nest')
def el_nest(e, t):
    """big twig nest (ostrich size) on the ground"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        cv.poly(ell_pts(0, -0.25, 1.5, 0.38, 0, 30), (150, 110, 64), OL, 0.03)
        cv.poly(ell_pts(0, -0.42, 1.05, 0.18, 0, 24), (90, 64, 40), None, 0)
        rng = random.Random(e['seed'])
        for k in range(40):
            a = rng.uniform(0, 2 * math.pi)
            x0 = math.cos(a) * rng.uniform(0.9, 1.5)
            y0 = -0.25 + math.sin(a) * 0.32
            cv.line([(x0, y0), (x0 + rng.uniform(-0.4, 0.4), y0 + rng.uniform(-0.12, 0.12))], (120, 84, 46), 0.03)
        cv.pop()
    return [('stand', e['D'], fn)]


# ======================================================================= rainbow trail kit (EP007)
RAINBOW = [(236, 64, 64), (250, 150, 50), (252, 222, 70), (96, 196, 90), (70, 150, 236), (90, 96, 210), (170, 100, 220)]


def _keyed(ks, t, default):
    """piecewise-smooth value from [(t, v), ...] keys (holds outside)"""
    if not ks:
        return default
    if t <= ks[0][0]:
        return ks[0][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if a <= t < b:
            return lerp(va, vb, sstep((t - a) / max(1e-6, b - a)))
    return ks[-1][1]


@element('rainbow')
def el_rainbow(e, t):
    """big rainbow arc far away. x/D = centre foot point, r = radius (m). moves=[(t, x)] slides it sideways
    (the 'rainbow keeps moving away' gag), appear=t draws it in over 1.6 s, glint=True sparkles at the right foot."""
    def fn(cv, g):
        ap = e.get('appear', -1e9)
        if t < ap:
            return
        grow = min(1.0, (t - ap) / 1.6)
        x = _keyed(e.get('moves', []), t, e['x'])
        D, r = e['D'], e.get('r', 14.0)
        frame(cv, x, D)
        bw = r * 0.045
        a1 = math.pi * grow
        night = False
        for k, col in enumerate(RAINBOW):
            ro, ri = r - k * bw, r - (k + 1) * bw
            c = mix(col, (220, 236, 246), 0.28)
            n = 40
            outer = [(-math.cos(a1 * i / n) * ro, -math.sin(a1 * i / n) * ro) for i in range(n + 1)]
            inner = [(-math.cos(a1 * i / n) * ri, -math.sin(a1 * i / n) * ri) for i in range(n + 1)]
            cv.poly(outer + inner[::-1], c, None, 0)
        if e.get('glint') and grow >= 1.0:
            fx = r - bw * 3.5
            for k in range(3):
                ph = (t * 1.3 + k / 3) % 1.0
                cv.circ(fx + (k - 1) * bw * 2.2, -ph * bw * 6, bw * (0.9 - ph * 0.6), (255, 240, 150), None, 0, 10)
            glow_at(cv, g, fx, -bw, bw * 1.6 * (0.8 + 0.2 * math.sin(t * 6)), (255, 220, 90))
        cv.pop()
    return [('decal', 999.0 + e['D'], fn)]


@element('tea_rows')
def el_tea_rows(e, t):
    """rows of round-topped tea hedges climbing a hill (x0..x1, rows from D0 to D1)"""
    out = []
    n = e.get('rows', 4)
    for i in range(n):
        D = lerp(e['D0'], e['D1'], i / max(1, n - 1))
        lift = e.get('lift', 0.0) * i

        def fn(cv, g, D=D, i=i, lift=lift):
            x0, x1 = e['x0'], e['x1']
            pts_top = []
            for j in range(61):
                xx = lerp(x0, x1, j / 60)
                hh = lift + 0.75 + 0.08 * math.sin(xx * 3.1 + i)
                pts_top.append(proj(xx, D, hh)[:2])
            base = [proj(x1, D, lift)[:2], proj(x0, D, lift)[:2]]
            col = LEAF[(i + 2) % 4] if i % 2 == 0 else shade(LEAF[2], 1.12)
            if lift > 0:
                cv.poly([proj(x0, D, 0)[:2], proj(x1, D, 0)[:2], proj(x1, D, lift)[:2], proj(x0, D, lift)[:2]], (150, 116, 76), None, 0)
            cv.poly(pts_top + base, col, OL, 1.2)
            rng = random.Random(e['seed'] + i)
            for k in range(40):
                xx = rng.uniform(x0, x1)
                bx, by, s = proj(xx, D, lift + rng.uniform(0.25, 0.7))
                cv.circ(bx, by, s * 0.05, shade(col, 1.22), None, 0, 8)
        out.append(('stand', D, fn))
    return out


@element('paddy')
def el_paddy(e, t):
    """flooded rice field: shallow water rectangle (x0..x1, D0..D1) with mud banks, rice tufts and ripples (water!)"""
    def fn(cv, g):
        x0, x1, D0, D1 = e['x0'], e['x1'], e['D0'], e['D1']
        ground_poly(cv, [(x0 - 0.35, D0 - 0.3), (x1 + 0.35, D0 - 0.3), (x1 + 0.35, D1 + 0.3), (x0 - 0.35, D1 + 0.3)], (140, 108, 70))
        ground_poly(cv, [(x0, D0), (x1, D0), (x1, D1), (x0, D1)], (96, 168, 190))
        ground_poly(cv, [(x0 + 0.3, D0 + 0.25), (x1 - 0.3, D0 + 0.25), (x1 - 0.3, D1 - 0.3), (x0 + 0.3, D1 - 0.3)], (122, 190, 212))
        flow = e.get('flow', 0.7)
        rng = random.Random(e['seed'])
        for i in range(70):
            D = rng.uniform(D0 + 0.2, D1 - 0.2)
            x = x0 + ((rng.uniform(0, 1) * (x1 - x0) + t * flow * rng.uniform(0.6, 1.1)) % (x1 - x0))
            a, b = proj(x, D), proj(min(x1, x + 0.6), D)
            cv.line([a[:2], b[:2]], (210, 236, 248), max(1.0, a[2] * 0.025), cap=False)
        # sky reflection streaks
        for k in range(3):
            Dk = lerp(D0, D1, 0.25 + 0.25 * k)
            pts = [(xx, Dk + 0.06 * math.sin(xx * 1.2 - t * 1.4 + k)) for xx in [lerp(x0, x1, j / 30) for j in range(31)]]
            cv.line([proj(a, b)[:2] for a, b in pts], (176, 222, 240), max(1.0, proj(0, Dk)[2] * 0.02), cap=False)
    return [('decal', e['D1'] + 0.3, fn)]


@element('rice')
def el_rice(e, t):
    """rice seedling tufts in rows inside a paddy (stand; purely decorative, nobody walks there)"""
    out = []
    x0, x1, D0, D1 = e['x0'], e['x1'], e['D0'], e['D1']
    rows = e.get('rows', 4)
    for i in range(rows):
        D = lerp(D0, D1, (i + 0.5) / rows)

        def fn(cv, g, D=D, i=i):
            n = int((x1 - x0) / 0.7)
            for j in range(n):
                xx = x0 + 0.35 + j * 0.7 + (0.2 if i % 2 else 0)
                if e.get('gap') and e['gap'][0] < xx < e['gap'][1]:
                    continue
                frame(cv, xx, D)
                sw = math.sin(t * 1.8 + xx * 0.7) * 0.05
                for k in range(5):
                    a = -0.5 + k * 0.25
                    cv.line(qbez((0, 0.02), (a * 0.2, -0.25), (a * 0.45 + sw, -0.5 - 0.05 * (k % 2)), 6),
                            LEAF[(k + i) % 4] if k % 2 else (120, 186, 80), 0.035)
                cv.pop()
        out.append(('stand', D, fn))
    return out


@element('petals')
def el_petals(e, t):
    """pink blossom petals drifting down through the whole frame (in front of everything)"""
    def fn(cv, g):
        rng = random.Random(e['seed'])
        x0, y0, x1, y1 = -300, CAM.cy - 420 / CAM.Z, 1580, CAM.cy + 420 / CAM.Z
        for i in range(e.get('n', 70)):
            sp = rng.uniform(35, 70)
            ph = rng.uniform(0, 1)
            x = x0 + ((rng.uniform(0, 1) * (x1 - x0) + t * 30 + math.sin(t * 1.1 + i) * 30) % (x1 - x0))
            y = y0 + ((ph * (y1 - y0) + t * sp) % (y1 - y0))
            a = t * 2 + i
            cv.ell(x, y, 5.0, 2.6, (250, 186, 210) if i % 3 else (255, 220, 232), None, 0, a)
    return [('stand', 0.5, fn)]


@element('blossom_tree')
def el_blossom_tree(e, t):
    """cherry blossom tree: dark curvy trunk, big PINK cloud canopy (solid trunk)"""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        tc = (96, 64, 56)
        cv.limb(bez((0, 0.05), (-0.2, -1.4), (0.3, -2.4), (0.1, -3.6), 12), tc, 0.36, OL, 0.025)
        cv.limb(qbez((0.15, -2.5), (0.9, -2.9), (1.4, -3.6), 8), tc, 0.16, OL, 0.02)
        cv.limb(qbez((0.1, -2.9), (-0.7, -3.2), (-1.2, -3.9), 8), tc, 0.14, OL, 0.02)
        pinks = [(250, 170, 200), (246, 150, 186), (252, 196, 216), (238, 136, 176)]
        k = e['seed']
        for j, (ox, oy, r) in enumerate([(-1.3, -4.0, 1.1), (1.3, -4.0, 1.1), (0, -4.9, 1.4), (-0.4, -3.7, 0.9),
                                         (0.8, -5.2, 0.9), (-1.0, -5.0, 0.8), (1.9, -3.4, 0.7)]):
            cv.circ(ox, oy, r, pinks[(j + k) % 4], OL, 0.03, 22)
            cv.circ(ox - r * 0.3, oy - r * 0.3, r * 0.35, (255, 226, 236), None, 0, 12)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('red_mesa')
def el_red_mesa(e, t):
    """tall flat-topped red rock pillar of a canyon (background, solid)"""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        h, w = e.get('h', 5.0), e.get('w', 1.6)
        c = (200, 104, 70) if not e.get('dark') else (176, 88, 62)
        cv.poly([(-w, 0.05), (w, 0.05), (w * 0.85, -h * 0.55), (w * 0.95, -h * 0.7), (w * 0.7, -h), (-w * 0.75, -h),
                 (-w * 0.9, -h * 0.6), (-w * 0.82, -h * 0.4)], c, OL, 0.03)
        for k in range(4):
            yy = -h * (0.2 + 0.2 * k)
            cv.line([(-w * 0.82, yy), (w * 0.85, yy + 0.08)], shade(c, 0.82), 0.06)
        cv.poly([(w * 0.2, 0.05), (w, 0.05), (w * 0.85, -h * 0.55), (w * 0.95, -h * 0.7), (w * 0.7, -h), (w * 0.35, -h)],
                shade(c, 0.86), None, 0)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('rock_arch')
def el_rock_arch(e, t):
    """huge red sandstone arch (background D 14-20); characters walk under it in front"""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        c = (206, 112, 74)
        W, H = 5.0, 5.4
        outer = [(-W, 0.05)] + [(-math.cos(a) * W, -math.sin(a) * H) for a in [math.pi * i / 30 for i in range(31)]] + [(W, 0.05)]
        inner = [(math.cos(a) * (W - 1.3), -math.sin(a) * (H - 1.4)) for a in [math.pi * i / 30 for i in range(31)]]
        cv.poly(outer + [(W - 1.3, 0.05)] + inner + [(-(W - 1.3), 0.05)], c, OL, 0.035)
        for k in range(5):
            a = math.pi * (0.15 + 0.17 * k)
            cv.line([(-math.cos(a) * (W - 0.2), -math.sin(a) * (H - 0.2)), (-math.cos(a) * (W - 1.1), -math.sin(a) * (H - 1.2))],
                    shade(c, 0.8), 0.07)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('coral')
def el_coral(e, t):
    """pink / orange coral rocks on the beach"""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        col = e.get('color', (250, 130, 120))
        cv.poly(bez((-0.6, 0.02), (-0.7, -0.5), (0.3, -0.7), (0.65, 0.02), 14), (196, 170, 150), OL, 0.02)
        for k in range(5):
            bx = -0.4 + k * 0.2
            cv.limb(qbez((bx, -0.3), (bx + 0.15 * math.sin(k), -0.7), (bx + 0.1 * (k - 2), -0.95 - 0.1 * (k % 2)), 6),
                    col, 0.09, OL, 0.012)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('starfish')
def el_starfish(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5
            r = 0.2 if k % 2 == 0 else 0.08
            pts.append((math.cos(a) * r, math.sin(a) * r * 0.45 - 0.01))
        cv.poly(pts, e.get('color', (250, 150, 60)), OL, 0.01)
        cv.pop()
    return [('decal', e['D'], fn)]


@element('rainbow_flowers')
def el_rainbow_flowers(e, t):
    """a garden bed of tall flowers in all 7 rainbow colours. grow=(t0,t1): sprouts grow from nothing"""
    def fn(cv, g):
        rng = random.Random(e['seed'])
        g0, g1 = e.get('grow', (-2, -1))
        u = clamp((t - g0) / max(0.01, g1 - g0))
        if u <= 0:
            return
        for i in range(e.get('n', 14)):
            fx = e['x'] + rng.uniform(-1, 1) * e.get('w', 1.6)
            fD = e['D'] + rng.uniform(-0.4, 0.4)
            col = RAINBOW[i % 7]
            hh = rng.uniform(0.55, 0.85) * e.get('scale', 1.0)
            frame(cv, fx, fD)
            sw = math.sin(t * 1.5 + i) * 0.03
            top = -hh * u
            cv.line([(0, 0), (sw, top)], (70, 140, 60), 0.035)
            cv.ell(0.08, top * 0.5, 0.09, 0.035, (90, 170, 60), None, 0, -0.5)
            if u > 0.6:
                q = (u - 0.6) / 0.4
                for k in range(6):
                    a = k * 1.047 + i
                    cv.circ(sw + math.cos(a) * 0.085 * q, top + math.sin(a) * 0.085 * q, 0.07 * q, col, OL, 0.008, 10)
                cv.circ(sw, top, 0.05 * q, (255, 230, 90), None, 0, 10)
            cv.pop()
    return [('stand', e['D'] + 0.4, fn)]


@element('mural')
def el_mural(e, t):
    """old stone wall with a painted picture: a rainbow ending at a golden pot (solid)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        W, H = 1.9, 2.1
        cv.poly([(-W, 0.05), (W, 0.05), (W, -H), (-W, -H)], (176, 168, 156), OL, 0.03)
        rng = random.Random(e['seed'])
        for row in range(6):
            yy = -H + row * 0.36
            cv.line([(-W, yy), (W, yy)], (150, 142, 132), 0.02)
            for k in range(6):
                xx = -W + (k + 0.5 * (row % 2)) * 0.75
                if -W < xx < W:
                    cv.line([(xx, yy), (xx, yy + 0.36)], (150, 142, 132), 0.02)
        cv.poly([(-W * 0.8, -0.3), (W * 0.8, -0.3), (W * 0.8, -H + 0.25), (-W * 0.8, -H + 0.25)], (226, 236, 240), OL, 0.02)
        r = 1.15
        for k, col in enumerate(RAINBOW):
            ro, ri = r - k * 0.085, r - (k + 1) * 0.085
            outer = [(-0.5 - math.cos(a) * ro, -0.45 - math.sin(a) * ro * 0.9) for a in [math.pi * i / 24 for i in range(25)]]
            inner = [(-0.5 - math.cos(a) * ri, -0.45 - math.sin(a) * ri * 0.9) for a in [math.pi * i / 24 for i in range(25)]]
            cv.poly(outer + inner[::-1], col, None, 0)
        # the golden pot at the right foot
        px = -0.5 + r - 0.3
        cv.poly([(px - 0.28, -0.75), (px + 0.28, -0.75), (px + 0.22, -0.4), (px - 0.22, -0.4)], (80, 70, 60), OL, 0.012)
        for k in range(5):
            cv.circ(px - 0.2 + k * 0.1, -0.78 - (k % 2) * 0.05, 0.06, (255, 206, 50), OL, 0.008, 10)
        sp = 0.6 + 0.4 * math.sin(t * 5)
        for k in range(4):
            a = k * math.pi / 2 + t
            cv.line([(px, -1.0), (px + math.cos(a) * 0.18 * sp, -1.0 + math.sin(a) * 0.18 * sp)], (255, 230, 120), 0.03)
        glow_at(cv, g, px, -0.8, 0.12 * sp, (255, 220, 100))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('mirage')
def el_mirage(e, t):
    """shimmering fake pond in the hot desert (NOT water - it vanishes). show=(t0, t1) visible window"""
    def fn(cv, g):
        a, b = e.get('show', (-1e9, 1e9))
        if not (a <= t < b):
            return
        fade = clamp(min(t - a, b - t) / 0.6)
        x, D, r = e['x'], e['D'], e.get('r', 1.8)
        rd = r * 0.3
        for k in range(3):
            q = 1 - k * 0.28
            wob = 0.06 * math.sin(t * 7 + k)
            pts = [(x + r * q * math.cos(u) + wob, D + rd * q * math.sin(u)) for u in [2 * math.pi * i / 40 for i in range(40)]]
            cv.poly([proj(aa, bb)[:2] for aa, bb in pts], mix((214, 134, 92), [(120, 190, 230), (150, 210, 240), (190, 230, 250)][k], fade), None, 0)
        for k in range(4):
            yy = 0.2 + k * 0.25
            pts = [proj(x - r + i * (2 * r / 20), D, yy + 0.05 * math.sin(i + t * 9 + k))[:2] for i in range(21)]
            cv.line(pts, mix((214, 134, 92), (236, 220, 200), fade * 0.6), 1.4, cap=False)
    return [('decal', e['D'] + 0.5, fn)]


@element('shine')
def el_shine(e, t):
    """twinkling golden shine at (x, D, h) during show=(t0, t1) (treasure glint)"""
    def fn(cv, g):
        a, b = e.get('show', (-1e9, 1e9))
        if not (a <= t < b):
            return
        frame(cv, e['x'], e['D'], e.get('h', 0.5))
        sc = e.get('scale', 1.0)
        p = 0.6 + 0.4 * math.sin(t * 6)
        for k in range(4):
            ang = k * math.pi / 4 + t * 0.8
            L = (0.5 if k % 2 == 0 else 0.3) * p * sc
            cv.line([(-math.cos(ang) * L, -math.sin(ang) * L), (math.cos(ang) * L, math.sin(ang) * L)], (255, 240, 160), 0.05 * sc)
        cv.circ(0, 0, 0.08 * sc, (255, 252, 220), None, 0, 10)
        glow_at(cv, g, 0, 0, 0.25 * p * sc, (255, 220, 100))
        cv.pop()
    return [('stand', e['D'] - 0.3, fn)]


# ======================================================================= savanna kit (EP008)
@element('acacia')
def el_acacia(e, t):
    """African acacia: thin forked trunk with a wide flat umbrella canopy (solid trunk)"""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        tc = (110, 76, 52)
        cv.limb([(0, 0.05), (0.05, -1.8), (-0.9, -3.4)], tc, 0.26, OL, 0.022)
        cv.limb([(0.05, -1.8), (1.0, -3.5)], tc, 0.2, OL, 0.02)
        cv.limb([(0.05, -1.4), (0.2, -3.6)], tc, 0.14, OL, 0.018)
        night = e.get('night', False)
        cs = [(96, 142, 62), (80, 126, 54), (110, 156, 70)]
        if night:
            cs = [shade(c, 0.5) for c in cs]
        cv.poly(ell_pts(0.05, -3.75, 2.9, 0.62, 0, 32), cs[1], OL, 0.03)
        for j, (ox, oy, rx) in enumerate([(-1.7, -3.9, 1.1), (0.0, -4.05, 1.4), (1.7, -3.9, 1.1), (-0.8, -3.55, 1.0), (1.0, -3.55, 1.0)]):
            cv.ell(ox, oy, rx, 0.36, cs[j % 3], None, 0)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('tall_grass')
def el_tall_grass(e, t):
    """golden savanna grass clump (waves in the wind; wind=[(t0,t1)] = strong gust)"""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        gust = any(a <= t < b for (a, b) in e.get('wind', []))
        rng = random.Random(e['seed'])
        for k in range(14):
            bx = rng.uniform(-0.7, 0.7)
            hh = rng.uniform(0.7, 1.2)
            sw = math.sin(t * 2 + k) * 0.06 + (0.35 if gust else 0.0) + 0.06 * math.sin(t * 9 + k) * (1 if gust else 0)
            col = [(214, 182, 96), (196, 164, 80), (226, 200, 120)][k % 3]
            cv.line(qbez((bx, 0.02), (bx + sw * 0.4, -hh * 0.5), (bx + sw, -hh), 6), col, 0.035)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('pride_rock')
def el_pride_rock(e, t):
    """big flat-topped sandstone rock jutting out (Lion's home; background, solid)"""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        c = (176, 144, 110)
        cv.poly([(-2.6, 0.05), (2.2, 0.05), (1.9, -1.8), (3.4, -2.5), (3.2, -2.9), (-0.6, -3.0), (-2.2, -2.2)], c, OL, 0.03)
        cv.poly([(1.9, -1.8), (3.4, -2.5), (3.2, -2.9), (2.0, -2.9)], shade(c, 1.12), None, 0)
        for (x0, y0, x1, y1) in ((-1.8, -1.0, -0.4, -1.3), (0.2, -0.6, 1.4, -0.9), (-0.8, -2.0, 0.6, -2.3)):
            cv.line([(x0, y0), (x1, y1)], shade(c, 0.8), 0.05)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('sunflowers')
def el_sunflowers(e, t):
    """a row of TALL sunflowers (1.4-1.9 m) from x0 to x1 at depth D. shake=[(t0,t1,x0,x1)] = someone hiding inside"""
    def fn(cv, g):
        rng = random.Random(e['seed'])
        n = int((e['x1'] - e['x0']) / e.get('sp', 0.55))
        night = e.get('night', False)
        for i in range(n):
            x = e['x0'] + i * e.get('sp', 0.55) + rng.uniform(-0.15, 0.15)
            hh = rng.uniform(1.4, 1.9) * e.get('scale', 1.0)
            sh = 0.0
            for (a, b, sx0, sx1) in e.get('shake', []):
                if a <= t < b and sx0 <= x <= sx1:
                    sh = math.sin(t * 40 + i) * 0.06
            sw = math.sin(t * 1.2 + i * 0.7) * 0.04 + sh
            frame(cv, x, e['D'] + rng.uniform(-0.15, 0.15))
            cv.line(qbez((0, 0.02), (sw * 0.5, -hh * 0.5), (sw, -hh), 8), (70, 130, 50), 0.05)
            for sgn in (-1, 1):
                cv.ell(sgn * 0.14 + sw * 0.4, -hh * 0.45, 0.16, 0.06, (80, 150, 60), OL, 0.008, sgn * -0.5)
            for k in range(12):
                a = k * math.pi / 6
                cv.ell(sw + math.cos(a) * 0.18, -hh + math.sin(a) * 0.18, 0.1, 0.045, (252, 200, 40) if not night else (150, 120, 40), OL, 0.006, a)
            cv.circ(sw, -hh, 0.13, (110, 70, 36), OL, 0.01)
            cv.circ(sw - 0.03, -hh - 0.03, 0.04, (140, 96, 52), None, 0)
            cv.pop()
    return [('stand', e['D'], fn)]


@element('windmill')
def el_windmill(e, t):
    """white wooden windmill tower with 4 turning sails; fast=[(t0,t1)] spins fast (gust)"""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        cv.poly([(-0.8, 0.05), (0.8, 0.05), (0.45, -3.8), (-0.45, -3.8)], (240, 236, 226), OL, 0.025)
        cv.poly(ell_pts(0, -3.8, 0.62, 0.5, 0, 20, math.pi, 2 * math.pi) + [(0.62, -3.8)], (200, 70, 60), OL, 0.02)
        cv.poly([(-0.2, 0.05), (0.2, 0.05), (0.2, -0.6), (-0.2, -0.6)], (130, 88, 52), OL, 0.015)
        cv.circ(0, -2.4, 0.16, (120, 170, 220), OL, 0.012)
        sp = 0.8
        for (a, b) in e.get('fast', []):
            if a <= t < b:
                sp = 6.0
        ang = t * sp + e['seed']
        for k in range(4):
            a = ang + k * math.pi / 2
            ca, sa = math.cos(a), math.sin(a)
            hx, hy = 0, -3.75
            tip = (hx + ca * 2.4, hy + sa * 2.4)
            cv.line([(hx, hy), tip], (130, 88, 52), 0.06)
            w = 0.32
            px, py = -sa * w, ca * w
            cv.poly([(hx + ca * 0.5, hy + sa * 0.5), tip, (tip[0] + px, tip[1] + py), (hx + ca * 0.5 + px, hy + sa * 0.5 + py)],
                    (250, 246, 236), OL, 0.012)
        cv.circ(0, -3.75, 0.12, (90, 60, 40), OL, 0.01)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('hive_cliff')
def el_hive_cliff(e, t):
    """tall sandstone cliff with a beehive hanging from a ledge at height hh; gone=t -> hive taken (solid)"""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        c = (186, 150, 110)
        H = e.get('h', 5.2)
        cv.poly([(-2.0, 0.05), (2.0, 0.05), (1.7, -H * 0.6), (2.1, -H * 0.62), (1.6, -H), (-1.6, -H), (-1.9, -H * 0.5)], c, OL, 0.03)
        for k in range(5):
            yy = -H * (0.15 + 0.17 * k)
            cv.line([(-1.8, yy), (1.7, yy + 0.06)], shade(c, 0.85), 0.05)
        hh = e.get('hh', 3.4)
        cv.poly([(1.6, -hh - 0.05), (2.7, -hh - 0.05), (2.7, -hh + 0.2), (1.6, -hh + 0.25)], shade(c, 0.92), OL, 0.02)
        if t < e.get('gone', 1e9):
            hive_draw(cv, 2.35, -hh + 0.25, 1.0)
            for k in range(5):
                a = t * 3 + k * 1.3
                bx, by = 2.35 + math.cos(a) * 0.5, -hh + 0.7 + math.sin(a * 1.3) * 0.3
                cv.circ(bx, by, 0.05, (250, 200, 40), OL, 0.008, 8)
        cv.pop()
    return [('stand', e['D'], fn)]


def hive_draw(cv, x, y, s):
    """beehive hanging DOWN from (x, y)"""
    for k in range(5):
        r = (0.32 - abs(k - 2) * 0.06) * s
        cv.ell(x, y + (0.1 + k * 0.16) * s, r, 0.1 * s, (226, 170, 60) if k % 2 else (240, 190, 80), OL, 0.012)
    cv.circ(x, y + 0.55 * s, 0.07 * s, (80, 50, 30), None, 0, 10)


@element('stone_bridge')
def el_stone_bridge(e, t):
    """grey stone arch bridge from D0 to D1 at x (walkable like 'bridge')"""
    x, D0, D1, w = e['x'], e['D0'], e['D1'], e.get('width', 1.6) / 2

    def deck(cv, g):
        ground_poly(cv, [(x - w, D0 - 0.4), (x + w, D0 - 0.4), (x + w, D1 + 0.4), (x - w, D1 + 0.4)], (160, 156, 150))
        n = int((D1 - D0 + 0.8) / 0.4)
        for i in range(n):
            D = D0 - 0.4 + i * 0.4
            a, b = proj(x - w, D), proj(x + w, D)
            cv.line([a[:2], b[:2]], (130, 126, 122), max(1, a[2] * 0.02), cap=False)

    def wall(side):
        def fn(cv, g):
            xs = x + side * w
            top = [proj(xs, lerp(D0 - 0.4, D1 + 0.4, i / 8), 0.55)[:2] for i in range(9)]
            bot = [proj(xs, lerp(D0 - 0.4, D1 + 0.4, i / 8), 0.0)[:2] for i in range(9)]
            cv.poly(top + bot[::-1], (176, 172, 166), OL, 1.2)
            for i in range(1, 8):
                cv.line([top[i], bot[i]], (146, 142, 138), 1.2, cap=False)
        return fn
    return [('decal', D1 - 0.002, deck), ('stand', D0, wall(-1)), ('stand', D0, wall(1))]


@element('poster')
def el_poster(e, t):
    """wooden notice board with a festival poster: a roaring lion head + text (solid post)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        for sx in (-0.7, 0.7):
            cv.poly([(sx - 0.06, 0.05), (sx + 0.06, 0.05), (sx + 0.06, -2.2), (sx - 0.06, -2.2)], (120, 82, 50), OL, 0.018)
        cv.poly([(-0.95, -2.4), (0.95, -2.4), (0.95, -0.9), (-0.95, -0.9)], (250, 236, 200), OL, 0.025)
        cv.poly([(-0.95, -2.4), (0.95, -2.4), (0.95, -2.15), (-0.95, -2.15)], (220, 70, 60), None, 0)
        for k in range(12):
            a = k * math.pi / 6
            cv.circ(math.cos(a) * 0.3, -1.6 + math.sin(a) * 0.3, 0.13, (196, 112, 44), None, 0, 10)
        cv.circ(0, -1.6, 0.26, (226, 170, 80), OL, 0.012)
        cv.ell(0, -1.48, 0.12, 0.09, (120, 40, 40), None, 0)
        for s_ in (-1, 1):
            cv.circ(s_ * 0.1, -1.68, 0.035, (40, 30, 24), None, 0, 8)
        cv.text(0, -1.06, e.get('text', 'ROAR CONTEST'), 0.13, (150, 40, 30))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('drums')
def el_drums(e, t):
    """two big festival drums on the ground (bounce when play=[(t0,t1)])"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        play = any(a <= t < b for (a, b) in e.get('play', []))
        for k, ox in enumerate((-0.45, 0.45)):
            b = abs(math.sin(t * 9 + k)) * 0.04 if play else 0.0
            cv.poly([(ox - 0.32, 0.02), (ox + 0.32, 0.02), (ox + 0.36, -0.75 - b), (ox - 0.36, -0.75 - b)], (196, 70, 50), OL, 0.018)
            for j in range(3):
                cv.line([(ox - 0.33, -0.15 - j * 0.25), (ox + 0.34, -0.1 - j * 0.25)], (250, 210, 80), 0.025)
            cv.ell(ox, -0.75 - b, 0.36, 0.09, (240, 226, 196), OL, 0.014)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('baobab')
def el_baobab(e, t):
    """huge fat baobab tree with stubby root-like branches and a round door (Doctor Owl's clinic; solid)"""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        c = (168, 132, 108)
        cv.poly(bez((-1.3, 0.05), (-1.6, -2.0), (-0.8, -3.6), (-0.7, -4.4), 14) + bez((0.7, -4.4), (0.8, -3.6), (1.6, -2.0), (1.3, 0.05), 14),
                c, OL, 0.03)
        for (x0, y0, x1, y1, w) in ((-0.6, -4.3, -1.6, -5.2, 0.22), (-0.2, -4.4, -0.4, -5.6, 0.2), (0.3, -4.4, 0.6, -5.5, 0.2),
                                    (0.6, -4.3, 1.7, -5.0, 0.22)):
            cv.limb([(x0, y0), (x1, y1)], c, w, OL, 0.02)
            cv.circ(x1, y1 - 0.2, 0.55, LEAF[int(x1 * 10) % 4], OL, 0.02, 18)
        for k in range(4):
            cv.line([(-0.9 + k * 0.5, -0.4), (-0.8 + k * 0.5, -3.2)], shade(c, 0.86), 0.04)
        if e.get('door', True):
            cv.poly(ell_pts(0, -0.95, 0.5, 0.95, 0, 24, math.pi, 2 * math.pi) + [(0.5, 0.02), (-0.5, 0.02)], (110, 70, 40), OL, 0.02)
            cv.circ(0.3, -0.5, 0.05, (250, 200, 60), None, 0, 8)
            cv.poly([(-0.42, -2.4), (0.42, -2.4), (0.42, -1.9), (-0.42, -1.9)], (250, 250, 250), OL, 0.014)
            cv.poly([(-0.06, -2.34), (0.06, -2.34), (0.06, -1.96), (-0.06, -1.96)], (220, 50, 50), None, 0)
            cv.poly([(-0.18, -2.21), (0.18, -2.21), (0.18, -2.09), (-0.18, -2.09)], (220, 50, 50), None, 0)
        cv.pop()
    return [('stand', e['D'], fn)]


# ======================================================================= football jungle kit (EP009)
@element('goal')
def el_goal(e, t):
    """white football goal (3.2 m wide, 1.6 m high) facing the camera at (x, D); net behind. side view not needed.
    shake=[(t0,t1)] makes the net bulge (a goal / a save)"""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        W, H = 1.6, 1.6
        bulge = 0.0
        for (a, b) in e.get('shake', []):
            if a <= t < b:
                bulge = 0.12 * math.sin((t - a) * 20) * (1 - (t - a) / (b - a))
        # net (behind the posts)
        nc = (230, 236, 240)
        for k in range(13):
            x = -W + k * 2 * W / 12
            cv.line([(x, 0.0), (x * 0.92, -H + 0.05 + bulge)], nc, 0.012)
        for k in range(9):
            y = -k * H / 8
            cv.line([(-W * 0.95, y + bulge * k / 8), (W * 0.95, y + bulge * k / 8)], nc, 0.012)
        for sx in (-1, 1):
            cv.poly([(sx * W - 0.06, 0.02), (sx * W + 0.06, 0.02), (sx * W + 0.06, -H), (sx * W - 0.06, -H)], (252, 252, 252), OL, 0.014)
        cv.poly([(-W - 0.06, -H - 0.1), (W + 0.06, -H - 0.1), (W + 0.06, -H + 0.02), (-W - 0.06, -H + 0.02)], (252, 252, 252), OL, 0.014)
        cv.pop()
    return [('stand', e['D'] + 0.3, fn)]


@element('pitch')
def el_pitch(e, t):
    """mowed football pitch stripes + white lines centred at (x, D), half-size w x d"""
    def fn(cv, g):
        x, D, w, d = e['x'], e['D'], e.get('w', 9.0), e.get('d', 3.0)
        n = 8
        for k in range(n):
            x0 = x - w + k * 2 * w / n
            ground_poly(cv, [(x0, D - d), (x0 + 2 * w / n, D - d), (x0 + 2 * w / n, D + d), (x0, D + d)],
                        (104, 170, 70) if k % 2 else (92, 156, 62))
        lc = (246, 248, 240)
        lw = max(1.0, proj(x, D)[2] * 0.03)
        cv.line([proj(a, b)[:2] for a, b in [(x - w, D - d), (x + w, D - d), (x + w, D + d), (x - w, D + d), (x - w, D - d)]], lc, lw, cap=False)
        cv.line([proj(x, D - d)[:2], proj(x, D + d)[:2]], lc, lw, cap=False)
        cv.line([proj(x + 1.4 * math.cos(a), D + 0.9 * math.sin(a))[:2] for a in [2 * math.pi * i / 40 for i in range(41)]], lc, lw, cap=False)
    return [('decal', e['D'] + e.get('d', 3.0), fn)]


@element('stands')
def el_stands(e, t):
    """bamboo bleachers (3 rows) from x0 to x1 at depth D (background)"""
    def fn(cv, g):
        x0, x1, D = e['x0'], e['x1'], e['D']
        night = e.get('night', False)
        for r in range(3):
            h = 0.5 + r * 0.55
            DD = D + r * 0.5
            col = (196, 170, 96) if r % 2 == 0 else (176, 150, 80)
            if night:
                col = shade(col, 0.6)
            a, b = proj(x0, DD, h), proj(x1, DD, h)
            c_, d_ = proj(x1, DD, h - 0.18), proj(x0, DD, h - 0.18)
            cv.poly([a[:2], b[:2], c_[:2], d_[:2]], col, OL, 1.2)
            for k in range(int((x1 - x0) / 1.5) + 1):
                xx = x0 + k * 1.5
                p0, p1 = proj(xx, DD, h - 0.18), proj(xx, DD, 0)
                cv.line([p0[:2], p1[:2]], shade(col, 0.75), max(1.0, p0[2] * 0.05), cap=False)
        # bunting
        pts = [proj(x0 + (x1 - x0) * i / 20, D + 1.0, 2.4 + 0.15 * math.sin(i * 0.8))[:2] for i in range(21)]
        cv.line(pts, (90, 70, 50), 1.2, cap=False)
        for i in range(20):
            p0 = pts[i]
            cols = [(240, 80, 80), (250, 200, 60), (80, 160, 240), (120, 210, 90)]
            cv.poly([p0, (p0[0] + 8, p0[1]), (p0[0] + 4, p0[1] + 9)], cols[i % 4], None, 0)
    return [('stand', e['D'] + 1.2, fn)]


@element('scoreboard')
def el_scoreboard(e, t):
    """wooden scoreboard: score=[(t, 'a', 'b')] changes over time"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        sc = ('0', '0')
        for (tt_, a, b) in e.get('score', []):
            if t >= tt_:
                sc = (a, b)
        for sx in (-0.8, 0.8):
            cv.poly([(sx - 0.07, 0.05), (sx + 0.07, 0.05), (sx + 0.07, -2.0), (sx - 0.07, -2.0)], (120, 82, 50), OL, 0.018)
        cv.poly([(-1.2, -3.1), (1.2, -3.1), (1.2, -1.9), (-1.2, -1.9)], (60, 90, 60), OL, 0.025)
        cv.text(-0.55, -2.5, sc[0], 0.45, (255, 230, 90))
        cv.text(0.0, -2.5, '-', 0.4, (255, 255, 255))
        cv.text(0.55, -2.5, sc[1], 0.45, (255, 230, 90))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('autumn_tree')
def el_autumn_tree(e, t):
    """tree with ORANGE / red / yellow autumn leaves (solid trunk)"""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        cv.poly([(-0.3, 0.05), (0.3, 0.05), (0.18, -4.2), (-0.18, -4.2)], (110, 74, 50), OL, 0.03)
        cv.limb([(0.05, -2.6), (1.0, -3.6)], (110, 74, 50), 0.14, OL, 0.02)
        cv.limb([(-0.05, -2.9), (-0.9, -3.8)], (110, 74, 50), 0.12, OL, 0.02)
        cols = [(236, 120, 40), (220, 70, 40), (250, 180, 50), (200, 90, 50)]
        k = e['seed']
        for j, (ox, oy, r) in enumerate([(-1.0, -4.4, 1.2), (1.0, -4.5, 1.2), (0, -5.3, 1.4), (-0.4, -4.0, 0.9), (0.8, -5.8, 0.9), (1.4, -3.8, 0.7)]):
            cv.circ(ox, oy, r, cols[(j + k) % 4], OL, 0.03, 22)
            cv.circ(ox - r * 0.3, oy - r * 0.3, r * 0.35, shade(cols[(j + k) % 4], 1.15), None, 0, 12)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('leaf_pile')
def el_leaf_pile(e, t):
    """big heap of autumn leaves; burst=t -> leaves fly up at t"""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        cols = [(236, 120, 40), (220, 70, 40), (250, 180, 50), (200, 90, 50)]
        rng = random.Random(e['seed'])
        cv.poly(ell_pts(0, -0.05, 1.0, 0.55, 0, 24, math.pi, 2 * math.pi) + [(1.0, 0.03), (-1.0, 0.03)], (210, 110, 50), OL, 0.02)
        for k in range(40):
            a = rng.uniform(math.pi, 2 * math.pi)
            r = rng.uniform(0.1, 0.9)
            cv.ell(math.cos(a) * r, -0.05 + math.sin(a) * r * 0.5, 0.09, 0.05, cols[k % 4], None, 0, rng.uniform(0, 3))
        b = e.get('burst')
        if b is not None and b <= t < b + 1.6:
            u = (t - b) / 1.6
            for k in range(24):
                a = rng.uniform(-2.6, -0.5)
                v = rng.uniform(1.5, 3.0)
                x = math.cos(a) * v * u * 1.2
                y = math.sin(a) * v * u * 1.6 + 3.5 * u * u
                cv.ell(x, y - 0.4, 0.09, 0.05, cols[k % 4], None, 0, t * 6 + k)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('falling_leaves')
def el_falling_leaves(e, t):
    """orange autumn leaves drifting down through the frame (in front)"""
    def fn(cv, g):
        rng = random.Random(e['seed'])
        x0, y0, x1, y1 = -300, CAM.cy - 420 / CAM.Z, 1580, CAM.cy + 420 / CAM.Z
        cols = [(236, 120, 40), (220, 70, 40), (250, 180, 50)]
        for i in range(e.get('n', 40)):
            sp = rng.uniform(25, 50)
            ph = rng.uniform(0, 1)
            x = x0 + ((rng.uniform(0, 1) * (x1 - x0) + t * 15 + math.sin(t * 1.3 + i) * 40) % (x1 - x0))
            y = y0 + ((ph * (y1 - y0) + t * sp) % (y1 - y0))
            cv.ell(x, y, 7.0, 3.6, cols[i % 3], None, 0, t * 2 + i)
    return [('stand', 0.5, fn)]


@element('hollow_log')
def el_hollow_log(e, t):
    """big fallen hollow log lying left-right with a dark opening facing the camera on the right end (solid)"""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        L, r = e.get('length', 2.6), 0.42
        cv.poly([(-L / 2, -r * 2), (L / 2, -r * 2), (L / 2, 0.02), (-L / 2, 0.02)], (140, 96, 60), OL, 0.025)
        for k in range(4):
            cv.line([(-L / 2 + 0.2, -r * 0.4 - k * 0.35), (L / 2 - 0.3, -r * 0.5 - k * 0.33)], (110, 74, 46), 0.03)
        cv.ell(-L / 2, -r, r * 0.4, r, (150, 106, 66), OL, 0.02)
        cv.ell(L / 2, -r, r * 0.45, r, (170, 120, 76), OL, 0.022)
        cv.ell(L / 2, -r, r * 0.3, r * 0.75, (50, 34, 24), None, 0)
        cv.ell(0.3, -r * 2, 0.4, 0.08, (90, 150, 70), None, 0)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('lotus_pond')
def el_lotus_pond(e, t):
    """big lotus lake (water!) with pink lotus flowers; stones=[(x,D),...] = round stepping stones (safe to stand)"""
    def fn(cv, g):
        x, D, r = e['x'], e['D'], e.get('r', 5.0)
        rd = e.get('rd', r * 0.4)
        edge = [(x + r * 1.06 * math.cos(a), D + rd * 1.1 * math.sin(a)) for a in [2 * math.pi * i / 60 for i in range(60)]]
        cv.poly([proj(a, b)[:2] for a, b in edge], (120, 110, 80), None, 0)
        for k, col in enumerate([(60, 140, 170), (76, 160, 190), (96, 180, 206)]):
            q = 1 - k * 0.22
            pts = [(x + r * q * math.cos(a), D + rd * q * math.sin(a)) for a in [2 * math.pi * i / 60 for i in range(60)]]
            cv.poly([proj(a, b)[:2] for a, b in pts], col, None, 0)
        for k in range(4):
            ph = (t * 0.3 + k / 4) % 1
            pts = [(x - r * 0.8 + ((ph + j / 30) % 1) * r * 1.6, D - rd * 0.5 + k * rd * 0.3) for j in range(4)]
            for (a, b) in pts:
                p0, p1 = proj(a, b), proj(a + 0.5, b)
                cv.line([p0[:2], p1[:2]], (190, 226, 240), max(1.0, p0[2] * 0.02), cap=False)
        rng = random.Random(e['seed'])
        for i in range(e.get('lotus', 9)):
            a = rng.uniform(0, 2 * math.pi)
            q = rng.uniform(0.35, 0.85)
            bx, by, s = proj(x + r * q * math.cos(a), D + rd * q * math.sin(a))
            cv.ell(bx, by, s * 0.3, s * 0.1, (70, 150, 66), (40, 100, 44), 0.01)
            if i % 2 == 0:
                for k in range(5):
                    aa = math.pi * (0.15 + 0.7 * k / 4)
                    cv.ell(bx - math.cos(aa) * s * 0.07, by - s * 0.05 - math.sin(aa) * s * 0.06, s * 0.035, s * 0.07,
                           (250, 160, 200), None, 0, -math.cos(aa))
        for (px_, pD_) in e.get('stones', []):
            bx, by, s = proj(px_, pD_)
            cv.ell(bx, by + s * 0.03, s * 0.42, s * 0.16, (110, 110, 116), OL, 0.012)
            cv.ell(bx, by, s * 0.4, s * 0.13, (170, 170, 176), None, 0)
            cv.ell(bx - s * 0.1, by - s * 0.03, s * 0.12, s * 0.04, (200, 200, 206), None, 0)
    return [('decal', e['D'] + e.get('rd', e.get('r', 5.0) * 0.4), fn)]


@element('ruin_wall')
def el_ruin_wall(e, t):
    """old stone temple wall with green vines and a high LEDGE at height hh on the right (solid; background D 12+)"""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        W, H = e.get('w', 3.0), e.get('h', 4.0)
        c = (150, 148, 130)
        cv.poly([(-W, 0.05), (W, 0.05), (W, -H), (W * 0.4, -H), (W * 0.3, -H - 0.4), (-W * 0.2, -H - 0.4), (-W * 0.3, -H), (-W, -H + 0.3)],
                c, OL, 0.03)
        for row in range(int(H / 0.5)):
            yy = -row * 0.5
            cv.line([(-W, yy), (W, yy)], shade(c, 0.82), 0.02)
            for k in range(int(W * 2 / 0.8) + 1):
                xx = -W + (k + 0.5 * (row % 2)) * 0.8
                if -W < xx < W:
                    cv.line([(xx, yy), (xx, yy - 0.5)], shade(c, 0.82), 0.02)
        # carved round face in the middle
        cv.circ(0, -H * 0.55, 0.55, shade(c, 0.9), OL, 0.02)
        for sx in (-1, 1):
            cv.circ(sx * 0.2, -H * 0.58, 0.08, shade(c, 0.6), None, 0, 10)
        cv.line(qbez((-0.2, -H * 0.45), (0, -H * 0.38), (0.2, -H * 0.45), 8), shade(c, 0.6), 0.04)
        hh = e.get('hh', 2.8)
        cv.poly([(W - 0.1, -hh), (W + 0.9, -hh), (W + 0.9, -hh + 0.22), (W - 0.1, -hh + 0.22)], shade(c, 1.05), OL, 0.02)
        rng = random.Random(e['seed'])
        for k in range(6):
            vx = rng.uniform(-W + 0.2, W - 0.2)
            pts = [(vx + 0.12 * math.sin(j * 0.9 + k), -H + 0.1 + j * 0.3) for j in range(int(rng.uniform(4, 10)))]
            cv.line(pts, (60, 130, 60), 0.05)
            for (px_, py_) in pts[1::2]:
                cv.ell(px_ + 0.08, py_, 0.09, 0.05, LEAF[k % 4], None, 0, 0.5)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('statue')
def el_statue(e, t):
    """mossy stone MONKEY statue on a block (solid) - looks a lot like a monkey from far away"""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        c = (156, 156, 146)
        cv.poly([(-0.45, 0.05), (0.45, 0.05), (0.45, -0.5), (-0.45, -0.5)], shade(c, 0.9), OL, 0.02)
        cv.ell(0, -0.85, 0.28, 0.36, c, OL, 0.02)
        cv.circ(0, -1.35, 0.25, c, OL, 0.02)
        for sx in (-1, 1):
            cv.circ(sx * 0.27, -1.38, 0.09, c, OL, 0.015)
            cv.circ(sx * 0.08, -1.4, 0.035, shade(c, 0.6), None, 0, 8)
            cv.limb([(sx * 0.22, -1.0), (sx * 0.34, -0.7)], c, 0.09, OL, 0.015)
        cv.ell(0, -1.27, 0.14, 0.09, shade(c, 1.1), None, 0)
        cv.line(qbez((-0.07, -1.25), (0, -1.21), (0.07, -1.25), 6), shade(c, 0.6), 0.02)
        cv.ell(-0.1, -0.52, 0.2, 0.06, (90, 150, 70), None, 0)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('pillar')
def el_pillar(e, t):
    """broken stone pillar (solid)"""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        h = e.get('h', 2.4)
        c = (160, 156, 140)
        cv.poly([(-0.32, 0.05), (0.32, 0.05), (0.32, -h), (0.1, -h - 0.2), (-0.15, -h + 0.05), (-0.32, -h)], c, OL, 0.02)
        for k in (-0.16, 0.0, 0.16):
            cv.line([(k, -0.1), (k, -h + 0.1)], shade(c, 0.85), 0.02)
        cv.line([(-0.3, -h * 0.4), (-0.1, -h * 0.55)], (60, 130, 60), 0.04)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('cactus')
def el_cactus(e, t):
    """tall green saguaro cactus with spines and a pink flower (solid, prickly!)"""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        c = (80, 160, 90)
        h = e.get('h', 2.6)
        cv.poly(ell_pts(0, -h / 2, 0.26, h / 2, 0, 24), c, OL, 0.02)
        for sx, y0, hh in ((-1, -1.0, 0.7), (1, -1.4, 0.6)):
            cv.limb([(sx * 0.2, y0), (sx * 0.55, y0), (sx * 0.55, y0 - hh)], c, 0.2, OL, 0.02)
        for k in (-0.1, 0.1):
            cv.line([(k, -0.1), (k, -h + 0.1)], shade(c, 0.8), 0.02)
        for k in range(12):
            yy = -0.2 - k * (h - 0.4) / 12
            for sx in (-1, 1):
                cv.line([(sx * 0.25, yy), (sx * 0.34, yy - 0.04)], (250, 250, 220), 0.012)
        cv.circ(0, -h - 0.02, 0.08, (250, 120, 160), OL, 0.01, 10)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('dunes')
def el_dunes(e, t):
    """soft sand dunes in the background (decal-like hills between D 14 and 30)"""
    def fn(cv, g):
        rng = random.Random(e['seed'])
        for k in range(4):
            D = 30 - k * 4
            col = mix((236, 186, 120), (250, 214, 150), k / 3)
            if e.get('sunset'):
                col = mix(col, (240, 150, 110), 0.35)
            xs = [(-40 + i * 2.0) for i in range(41)]
            pts = [proj(x, D, 1.2 + 0.9 * math.sin(x * 0.18 + k * 1.7 + rng.uniform(0, 0.2)))[:2] for x in xs]
            cv.poly(pts + [proj(40, D, -0.5)[:2], proj(-40, D, -0.5)[:2]], col, None, 0)
    return [('decal', 31.0, fn)]


# ======================================================================= bell hill kit (EP010)
def _in(t, ws):
    return any(a <= t < b for a, b in ws)


@element('bell_tower')
def el_bell_tower(e, t):
    """stone bell tower on the hill: two stone pillars, a red tiled roof, the big bell hanging at h~2.7-3.3 with a rope
    down to ~1.0 m. bell=[(t0,t1),...] = when the bell hangs there (default always); ring=[(t0,t1)] = bell swings;
    soft=t = from t the bell has the flower pad. Solid (r 1.3)."""
    def fn(cv, g):
        s_ = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s_)
        st = (176, 168, 150)
        H = 4.0
        # base platform
        cv.poly([(-1.5, 0.05), (1.5, 0.05), (1.4, -0.35), (-1.4, -0.35)], shade(st, 0.9), OL, 0.025)
        for sx in (-1, 1):
            cv.poly([(sx * 1.25, -0.35), (sx * 0.85, -0.35), (sx * 0.85, -H), (sx * 1.25, -H)], st, OL, 0.025)
            for j in range(6):
                y = -0.6 - j * 0.58
                cv.line([(sx * 1.25, y), (sx * 0.85, y)], shade(st, 0.8), 0.02)
            cv.line([(sx * 1.05, -1.0), (sx * 1.15, -1.6)], (80, 150, 70), 0.05)
        # beam + roof
        cv.poly([(-1.35, -H), (1.35, -H), (1.35, -H - 0.3), (-1.35, -H - 0.3)], (130, 88, 56), OL, 0.022)
        roof = (200, 70, 56)
        cv.poly([(-1.75, -H - 0.25), (1.75, -H - 0.25), (0.0, -H - 1.25)], roof, OL, 0.03)
        for k in range(1, 4):
            y = -H - 0.25 - k * 0.25
            w = 1.75 * (1 - k * 0.25)
            cv.line([(-w, y), (w, y)], shade(roof, 0.8), 0.025)
        cv.circ(0, -H - 1.3, 0.09, (250, 210, 60), OL, 0.012, 10)
        ws = e.get('bell')
        here = True if ws is None else _in(t, ws)
        if here:
            sw = 0.0
            for (a, b) in e.get('ring', []):
                if a <= t < b:
                    u = (t - a) / max(0.01, b - a)
                    sw = math.sin((t - a) * 9.0) * 0.45 * (1 - u * 0.6)
            soft = e.get('soft')
            var = 1 if (soft is not None and t >= soft) else 0
            hang = H - 0.62 * 1.3 - 0.05
            cv.push()
            cv.tr(0, -H + 0.02)
            cv.rot(sw)
            cv.line([(0, 0), (0, 0.07)], (90, 70, 50), 0.05)
            cv.tr(0, 0.62 * 1.3 + 0.07)
            cv.sc(1.3)
            IT.draw_bell(cv, var, sw * 2)
            cv.pop()
            # rope from the clapper down
            rx = math.sin(sw) * (H - hang) * 0.9
            cv.line(qbez((rx, -hang + 0.2), (rx * 0.6 + 0.05, -1.8), (rx * 0.3, -1.0), 10), (176, 140, 90), 0.04)
            cv.circ(rx * 0.3, -0.98, 0.06, (176, 140, 90), OL, 0.01, 10)
        else:
            cv.line([(0, -H + 0.02), (0, -H + 0.12)], (90, 70, 50), 0.05)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('hammock')
def el_hammock(e, t):
    """leafy hammock between two bamboo poles at height ~0.9 (baby bed). Put the sleeper at D-0.05 with rise(...,0.75).
    swing=[(t0,t1)] rocks it."""
    def back(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        for sx in (-1, 1):
            cv.line([(sx * 0.9, 0.0), (sx * 0.9, -1.5)], OL, 0.12)
            cv.line([(sx * 0.9, 0.0), (sx * 0.9, -1.5)], (120, 170, 80), 0.08)
            for j in (1, 2):
                cv.line([(sx * 0.9 - 0.05, -j * 0.5), (sx * 0.9 + 0.05, -j * 0.5)], (80, 120, 60), 0.025)
        cv.pop()

    def front(cv, g):
        frame(cv, e['x'], e['D'] - 0.12)
        cv.sc(e.get('scale', 1.0))
        sw = math.sin(t * 2.0) * 0.06 if _in(t, e.get('swing', [])) else 0.0
        pts = qbez((-0.9, -1.2), (sw, -0.45), (0.9, -1.2), 16)
        cv.limb(pts, (96, 170, 80), 0.16, OL, 0.02)
        for k in range(5):
            u = 0.15 + k * 0.17
            x = -0.9 + 1.8 * u
            y = -1.2 + (0.75) * 4 * u * (1 - u) * 0.98
            cv.ell(x + sw * 0.5, y + 0.06, 0.14, 0.06, (120, 200, 90), OL, 0.008, (u - 0.5) * 1.2)
        cv.pop()
    return [('stand', e['D'] + 0.02, back), ('stand', e['D'] - 0.12, front)]


# ======================================================================= city kit (EP011)
def _night(e):
    return e.get('night', False)


@element('skyline')
def el_skyline(e, t):
    """far city skyline (background silhouettes with window dots) at D ~ 40; night=True lights the windows"""
    rng = random.Random(e['seed'])
    blds = []
    x = -70.0
    while x < 70:
        w = rng.uniform(3.5, 7.0)
        h = rng.uniform(7, 20)
        blds.append((x + w / 2, w, h, rng.random()))
        x += w + rng.uniform(0.0, 1.2)
    D = e.get('D', 42.0)

    def fn(cv, g):
        night = _night(e)
        base = e.get('color', (150, 166, 190) if not night else (44, 54, 92))
        for (bx, w, h, r) in blds:
            frame(cv, bx, D)
            c = shade(base, 0.9 + 0.2 * r)
            cv.poly([(-w / 2, 0.5), (w / 2, 0.5), (w / 2, -h), (-w / 2, -h)], c, None, 0)
            if r > 0.7:
                cv.line([(0, -h), (0, -h - 2.0)], c, 0.25)
            wc = (255, 214, 120) if night else shade(c, 1.15)
            for row in range(int(h / 1.6)):
                for col in range(int(w / 1.3)):
                    if (row * 7 + col * 3 + int(r * 10)) % (3 if night else 2) == 0:
                        xx = -w / 2 + 0.6 + col * 1.3
                        yy = -1.2 - row * 1.6
                        cv.poly([(xx, yy), (xx + 0.5, yy), (xx + 0.5, yy - 0.7), (xx, yy - 0.7)], wc, None, 0)
            cv.pop()
    return [('stand', D, fn)]


@element('road')
def el_road(e, t):
    """asphalt road running left-right between D0 and D1, white kerbs + dashed centre line"""
    def fn(cv, g):
        D0, D1 = e['D0'], e['D1']
        ground_poly(cv, [(-60, D0 - 0.18), (60, D0 - 0.18), (60, D1 + 0.18), (-60, D1 + 0.18)], (206, 204, 198))
        ground_poly(cv, [(-60, D0), (60, D0), (60, D1), (-60, D1)], (74, 76, 84) if not _night(e) else (50, 52, 66))
        m = (D0 + D1) / 2
        for k in range(-20, 21):
            x = k * 3.0
            ground_poly(cv, [(x, m - 0.06), (x + 1.5, m - 0.06), (x + 1.5, m + 0.06), (x, m + 0.06)], (240, 236, 200))
    return [('decal', e['D1'] + 0.3, fn)]


@element('sidewalk')
def el_sidewalk(e, t):
    """grey paving stones between D0 and D1"""
    def fn(cv, g):
        D0, D1 = e['D0'], e['D1']
        c = (196, 190, 180) if not _night(e) else (110, 112, 130)
        ground_poly(cv, [(-60, D0), (60, D0), (60, D1), (-60, D1)], c)
        for k in range(-40, 41):
            x = k * 1.5
            a, b = proj(x, D0)[:2], proj(x, D1)[:2]
            cv.line([a, b], shade(c, 0.86), 1.0, cap=False)
        for D in (D0 + (D1 - D0) / 3, D0 + 2 * (D1 - D0) / 3):
            cv.line([proj(-60, D)[:2], proj(60, D)[:2]], shade(c, 0.86), 1.0, cap=False)
    return [('decal', e['D1'] + 0.2, fn)]


@element('zebra')
def el_zebra(e, t):
    """zebra crossing on a road: white bars between D0..D1, centred at x, total width w"""
    def fn(cv, g):
        w = e.get('w', 3.2)
        n = int(w / 0.7)
        for j in range(n):
            x = e['x'] - w / 2 + j * 0.7
            ground_poly(cv, [(x, e['D0'] + 0.1), (x + 0.4, e['D0'] + 0.1), (x + 0.4, e['D1'] - 0.1), (x, e['D1'] - 0.1)], (246, 246, 240))
    return [('decal', e['D1'] + 0.25, fn)]


@element('traffic_light')
def el_traffic_light(e, t):
    """traffic signal pole; states=[(t, 'r'|'y'|'g'), ...] (default red). Solid."""
    def fn(cv, g):
        st = 'r'
        for (ts, s_) in e.get('states', []):
            if t >= ts:
                st = s_
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        cv.poly([(-0.06, 0), (0.06, 0), (0.06, -2.6), (-0.06, -2.6)], (60, 64, 70), OL, 0.016)
        cv.poly([(-0.26, -2.5), (0.26, -2.5), (0.26, -3.75), (-0.26, -3.75)], (40, 42, 46), OL, 0.02)
        for j, (k, col) in enumerate((('r', (240, 50, 50)), ('y', (250, 196, 40)), ('g', (60, 210, 90)))):
            y = -3.55 + j * 0.4
            on = (k == st)
            cv.circ(0, y, 0.15, col if on else shade(col, 0.3), OL, 0.012, 16)
            if on:
                cv.circ(-0.04, y - 0.04, 0.05, (255, 255, 255), None, 0, 8)
                glow_at(cv, g, 0, y, 0.3, col)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('lamp_post')
def el_lamp_post(e, t):
    """street lamp; lit=True (or night) glows"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        c = (50, 60, 70)
        cv.poly([(-0.07, 0), (0.07, 0), (0.05, -3.8), (-0.05, -3.8)], c, OL, 0.014)
        cv.line(qbez((0, -3.8), (0.1, -4.2), (0.55, -4.15), 8), c, 0.07)
        cv.poly([(0.35, -4.12), (0.75, -4.12), (0.65, -3.95), (0.45, -3.95)], c, OL, 0.012)
        lit = e.get('lit', _night(e))
        cv.ell(0.55, -3.93, 0.12, 0.05, (255, 236, 160) if lit else (220, 220, 210), None, 0)
        if lit:
            glow_at(cv, g, 0.55, -3.85, 0.9, (255, 220, 140))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('bench')
def el_bench(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        w = (176, 112, 60)
        for sx in (-0.8, 0.8):
            cv.line([(sx, 0), (sx, -0.5)], (60, 60, 66), 0.06)
        cv.poly([(-1.0, -0.45), (1.0, -0.45), (1.0, -0.55), (-1.0, -0.55)], w, OL, 0.012)
        for y in (-0.75, -0.95):
            cv.poly([(-1.0, y), (1.0, y), (1.0, y - 0.12), (-1.0, y - 0.12)], w, OL, 0.012)
        cv.pop()
    return [('stand', e['D'], fn)]


BLD_COLS = [(232, 190, 150), (180, 200, 226), (236, 214, 150), (210, 160, 150), (190, 220, 190), (220, 206, 230)]


@element('building')
def el_building(e, t):
    """city building facade: w wide, h tall, colour col (or index c), window grid, ground-floor shop with
    awning colour `awning` and `sign` text. lit=True lights some windows. Solid (background, D 14+)."""
    rng = random.Random(e['seed'])
    lit_map = [rng.random() for _ in range(80)]

    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        w, h = e.get('w', 6.0), e.get('h', 9.0)
        col = e.get('col') or BLD_COLS[e.get('c', e['seed']) % len(BLD_COLS)]
        night = _night(e) or e.get('lit')
        cv.poly([(-w / 2, 0.05), (w / 2, 0.05), (w / 2, -h), (-w / 2, -h)], col, OL, 0.03)
        cv.poly([(-w / 2 - 0.15, -h), (w / 2 + 0.15, -h), (w / 2 + 0.15, -h - 0.35), (-w / 2 - 0.15, -h - 0.35)], shade(col, 0.8), OL, 0.025)
        cols = max(2, int((w - 0.6) / 1.3))
        rows = max(1, int((h - 2.8) / 1.5))
        gap = (w - 0.6) / cols
        i = 0
        for r_ in range(rows):
            for c_ in range(cols):
                x = -w / 2 + 0.3 + c_ * gap + gap * 0.18
                y = -3.2 - r_ * 1.5
                on = night and lit_map[i % 80] > 0.4
                wc = (255, 220, 130) if on else (150, 196, 230)
                cv.poly([(x, y), (x + gap * 0.64, y), (x + gap * 0.64, y - 0.95), (x, y - 0.95)], wc, OL, 0.015)
                cv.line([(x + gap * 0.32, y), (x + gap * 0.32, y - 0.95)], shade(col, 0.7), 0.025)
                if on:
                    glow_at(cv, g, x + gap * 0.32, y - 0.47, 0.35, (255, 210, 120))
                i += 1
        # ground floor: door + shop window + awning
        cv.poly([(-0.5, 0.05), (0.5, 0.05), (0.5, -2.1), (-0.5, -2.1)], shade(col, 0.6), OL, 0.02)
        cv.circ(0.32, -1.0, 0.05, (240, 200, 80), None, 0, 8)
        for sx in (-1, 1):
            x0 = sx * 0.8
            x1 = sx * (w / 2 - 0.3)
            cv.poly([(x0, -0.6), (x1, -0.6), (x1, -2.0), (x0, -2.0)], (170, 214, 236) if not night else (255, 214, 140), OL, 0.018)
        aw = e.get('awning')
        if aw:
            n = int(w / 0.5)
            for j in range(n):
                x = -w / 2 + j * (w / n)
                cv.poly([(x, -2.2), (x + w / n, -2.2), (x + w / n, -2.75), (x, -2.75)], aw if j % 2 else (250, 250, 246), None, 0)
            cv.line([(-w / 2, -2.2), (w / 2, -2.2)], OL, 0.025)
        if e.get('sign'):
            cv.poly([(-w * 0.3, -2.8), (w * 0.3, -2.8), (w * 0.3, -3.1), (-w * 0.3, -3.1)], (40, 60, 90), OL, 0.015)
            cv.text(0, -2.95, e['sign'], 0.24, (255, 236, 160))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('house')
def el_house(e, t):
    """colony house: coloured walls, sloped roof, 2 windows (window frame colour `win`), door; low front wall with a
    gate opening at D-0.9 (gate=True). Solid."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        w = e.get('w', 4.2)
        col = e.get('col', (240, 220, 180))
        roof = e.get('roof', (196, 80, 64))
        win = e.get('win', (110, 150, 200))
        night = _night(e)
        cv.poly([(-w / 2, 0.05), (w / 2, 0.05), (w / 2, -2.9), (-w / 2, -2.9)], col, OL, 0.025)
        cv.poly([(-w / 2 - 0.4, -2.85), (w / 2 + 0.4, -2.85), (0, -4.4)], roof, OL, 0.03)
        cv.circ(0, -3.45, 0.32, win, OL, 0.015, 18)
        cv.circ(0, -3.45, 0.22, (170, 214, 236) if not night else (255, 220, 140), None, 0, 16)
        for sx in (-1, 1):
            x = sx * w * 0.3
            cv.poly([(x - 0.5, -1.0), (x + 0.5, -1.0), (x + 0.5, -2.1), (x - 0.5, -2.1)], win, OL, 0.02)
            cv.poly([(x - 0.38, -1.12), (x + 0.38, -1.12), (x + 0.38, -1.98), (x - 0.38, -1.98)],
                    (170, 214, 236) if not night else (255, 220, 140), None, 0)
            cv.line([(x, -1.1), (x, -2.0)], win, 0.04)
            if night:
                glow_at(cv, g, x, -1.55, 0.5, (255, 214, 130))
        dc = e.get('door', shade(roof, 0.8))
        cv.poly([(-0.4, 0.05), (0.4, 0.05), (0.4, -1.9), (-0.4, -1.9)], dc, OL, 0.02)
        cv.circ(0.25, -0.95, 0.05, (250, 210, 70), None, 0, 8)
        if e.get('number'):
            cv.text(0, -2.3, str(e['number']), 0.22, (60, 40, 30))
        cv.pop()

    def front(cv, g):
        if not e.get('gate', True):
            return
        frame(cv, e['x'], e['D'] - 0.9)
        w = e.get('w', 4.2)
        wc = e.get('wall', (220, 214, 200))
        for sx in (-1, 1):
            cv.poly([(sx * 0.7, 0.03), (sx * (w / 2 + 0.3), 0.03), (sx * (w / 2 + 0.3), -0.7), (sx * 0.7, -0.7)], wc, OL, 0.018)
            cv.poly([(sx * 0.6, 0.03), (sx * 0.8, 0.03), (sx * 0.8, -0.95), (sx * 0.6, -0.95)], shade(wc, 0.85), OL, 0.016)
        cv.pop()
    return [('stand', e['D'], fn), ('stand', e['D'] - 0.9, front)]


@element('fountain')
def el_fountain(e, t):
    """round park fountain (WATER inside; r x-radius, rd depth radius) with a centre column and jets"""
    x0, D0, r = e['x'], e['D'], e.get('r', 1.8)
    rd = e.get('rd', 0.7)

    def water(cv, g):
        stone = (196, 190, 180)
        ground_poly(cv, [(x0 + r * 1.12 * math.cos(a), D0 + rd * 1.2 * math.sin(a)) for a in [2 * math.pi * i / 48 for i in range(48)]], stone)
        ground_poly(cv, [(x0 + r * math.cos(a), D0 + rd * math.sin(a)) for a in [2 * math.pi * i / 48 for i in range(48)]], (84, 168, 214))
        for k in range(3):
            ph = (t * 0.5 + k / 3) % 1
            rr = 0.2 + ph * r * 0.8
            pts = [(x0 + rr * math.cos(a), D0 + rr * rd / r * math.sin(a)) for a in [2 * math.pi * i / 30 for i in range(31)]]
            cv.line([proj(a, b)[:2] for a, b in pts], mix((220, 240, 255), (84, 168, 214), ph), 1.6, cap=False)

    def column(cv, g):
        frame(cv, x0, D0)
        stone = (196, 190, 180)
        cv.poly([(-0.18, 0), (0.18, 0), (0.12, -1.3), (-0.12, -1.3)], stone, OL, 0.016)
        cv.ell(0, -1.35, 0.6, 0.14, stone, OL, 0.016)
        for k in range(6):
            a = k * math.pi / 3 + 0.3
            ph = (t * 1.2 + k * 0.17) % 1
            for j in range(5):
                u = j / 4
                xx = math.cos(a) * 0.95 * u
                yy = -1.45 - 1.0 * 4 * u * (1 - u) * 0.6 + 1.3 * u * u * 0.3
                cv.circ(xx, yy, 0.05, (200, 230, 250), None, 0, 6)
            cv.circ(math.cos(a) * 0.95 * ph, -1.45 - 0.6 * 4 * ph * (1 - ph) + 0.4 * ph * ph, 0.06, (240, 250, 255), None, 0, 6)
        cv.line([(0, -1.4), (0, -2.2 - 0.05 * math.sin(t * 9))], (210, 236, 250), 0.07)
        cv.pop()

    def rim(cv, g):
        stone = (186, 180, 170)
        pts = [(x0 + r * 1.12 * math.cos(a), D0 + rd * 1.2 * math.sin(a)) for a in [math.pi * i / 24 for i in range(25)]]
        P = [proj(a, b, 0.0)[:2] for a, b in pts]
        Q = [proj(a, b, 0.4)[:2] for a, b in pts]
        cv.poly(P + Q[::-1], stone, OL, 0.02)
    return [('decal', D0 + rd * 1.3, water), ('stand', D0, column), ('stand', D0 - rd * 1.15, rim)]


@element('crane')
def el_crane(e, t):
    """yellow tower crane (background, D 18+), hook swings"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        y = (240, 190, 40)
        H = e.get('h', 13.0)
        for sx in (-0.45, 0.45):
            cv.line([(sx, 0), (sx, -H)], OL, 0.16)
            cv.line([(sx, 0), (sx, -H)], y, 0.12)
        for k in range(int(H / 0.9)):
            yy = -k * 0.9
            cv.line([(-0.45, yy), (0.45, yy - 0.9)], y, 0.06)
        cv.poly([(-4.0, -H), (9.0, -H), (9.0, -H - 0.5), (-4.0, -H - 0.5)], y, OL, 0.03)
        cv.poly([(-4.0, -H - 0.5), (-2.6, -H - 0.5), (-2.6, -H + 0.6), (-4.0, -H + 0.6)], (120, 120, 126), OL, 0.02)
        cv.poly([(-0.6, -H - 0.5), (0.6, -H - 0.5), (0, -H - 2.2)], y, OL, 0.02)
        cv.poly([(-0.7, -H + 0.2), (0.7, -H + 0.2), (0.7, -H + 1.4), (-0.7, -H + 1.4)], (90, 140, 200), OL, 0.02)
        sw = math.sin(t * 0.8) * 0.4
        hx = 6.0 + sw
        cv.line([(6.0, -H), (hx, -H + 6.0)], (60, 60, 60), 0.04)
        cv.poly([(hx - 0.15, -H + 6.0), (hx + 0.15, -H + 6.0), (hx + 0.1, -H + 6.4), (hx - 0.1, -H + 6.4)], (200, 60, 50), OL, 0.012)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('cement')
def el_cement(e, t):
    """patch of WET cement (grey, shiny) - not water; characters can get stuck in it (script it)"""
    def fn(cv, g):
        x, D, r = e['x'], e['D'], e.get('r', 1.4)
        rd = e.get('rd', 0.5)
        ground_poly(cv, [(x + r * 1.1 * math.cos(a), D + rd * 1.15 * math.sin(a)) for a in [2 * math.pi * i / 40 for i in range(40)]], (150, 146, 140))
        ground_poly(cv, [(x + r * math.cos(a), D + rd * math.sin(a)) for a in [2 * math.pi * i / 40 for i in range(40)]], (176, 174, 170))
        for k in range(3):
            bx, by, s = proj(x - r * 0.4 + k * r * 0.4, D - rd * 0.2 + k * 0.1)
            cv.ell(bx, by, s * 0.2, s * 0.04, (210, 210, 206), None, 0)
        for (px, pD) in e.get('prints', []):
            if t >= e.get('prints_t', 0):
                bx, by, s = proj(px, pD)
                cv.ell(bx, by, s * 0.08, s * 0.03, (120, 116, 110), None, 0)
                for j in (-1, 0, 1):
                    cv.circ(bx + j * s * 0.05, by - s * 0.04, s * 0.018, (120, 116, 110), None, 0, 6)
    return [('decal', e['D'] + e.get('rd', 0.5) + 0.1, fn)]


@element('bricks')
def el_bricks(e, t):
    """pile of red bricks (solid)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        c = (196, 90, 64)
        for row in range(4):
            n = 5 - row
            for j in range(n):
                x = -n * 0.25 + j * 0.5 + 0.02
                y = -row * 0.22
                cv.poly([(x, y), (x + 0.46, y), (x + 0.46, y - 0.2), (x, y - 0.2)], shade(c, 0.9 + 0.1 * ((j + row) % 2)), OL, 0.012)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('barrier')
def el_barrier(e, t):
    """red/white striped construction barrier on two legs"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        w = e.get('w', 2.0)
        for sx in (-w / 2 + 0.1, w / 2 - 0.1):
            cv.line([(sx, 0), (sx, -1.0)], (90, 90, 96), 0.06)
        n = 6
        for j in range(n):
            x = -w / 2 + j * w / n
            cv.poly([(x, -0.7), (x + w / n, -0.7), (x + w / n, -1.0), (x, -1.0)], (230, 50, 50) if j % 2 else (250, 250, 246), None, 0)
        cv.poly([(-w / 2, -0.7), (w / 2, -0.7), (w / 2, -1.0), (-w / 2, -1.0)], None, OL, 0.012)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('clock_tower')
def el_clock_tower(e, t):
    """tall stone clock tower with a big clock (hands move), pointed roof. Solid (r 1.2)."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        st = (206, 190, 160)
        H = e.get('h', 10.0)
        cv.poly([(-1.3, 0.05), (1.3, 0.05), (1.1, -H), (-1.1, -H)], st, OL, 0.03)
        for k in range(int(H / 0.8)):
            cv.line([(-1.2, -k * 0.8), (1.2, -k * 0.8)], shade(st, 0.9), 0.02)
        cv.poly([(-0.45, 0.05), (0.45, 0.05), (0.45, -1.6), (0, -2.0), (-0.45, -1.6)], (120, 80, 56), OL, 0.02)
        cv.poly([(-1.35, -H), (1.35, -H), (0, -H - 3.0)], (70, 110, 150), OL, 0.03)
        cv.circ(0, -H - 3.1, 0.12, (250, 210, 60), OL, 0.012, 10)
        cy = -H + 1.3
        cv.circ(0, cy, 0.9, (250, 246, 230), OL, 0.03, 36)
        for k in range(12):
            a = k * math.pi / 6
            cv.line([(math.sin(a) * 0.72, cy - math.cos(a) * 0.72), (math.sin(a) * 0.82, cy - math.cos(a) * 0.82)], OL, 0.04)
        hr = e.get('hour', 3.0) + t / 600.0
        am = (hr % 1) * 2 * math.pi
        ah = (hr / 12.0) * 2 * math.pi
        cv.line([(0, cy), (math.sin(ah) * 0.45, cy - math.cos(ah) * 0.45)], OL, 0.07)
        cv.line([(0, cy), (math.sin(am) * 0.68, cy - math.cos(am) * 0.68)], OL, 0.045)
        cv.circ(0, cy, 0.07, OL, None, 0, 8)
        if _night(e):
            glow_at(cv, g, 0, cy, 1.4, (255, 236, 170))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('rail')
def el_rail(e, t):
    """railway track running left-right at depth D (gravel bed, sleepers, two steel rails)"""
    def fn(cv, g):
        D = e['D']
        ground_poly(cv, [(-60, D - 0.75), (60, D - 0.75), (60, D + 0.75), (-60, D + 0.75)], (150, 136, 120))
        for k in range(-70, 71):
            x = k * 0.8
            ground_poly(cv, [(x - 0.12, D - 0.6), (x + 0.12, D - 0.6), (x + 0.12, D + 0.6), (x - 0.12, D + 0.6)], (110, 78, 52))
        for dD in (-0.38, 0.38):
            cv.line([proj(-60, D + dD)[:2], proj(60, D + dD)[:2]], (170, 176, 186), 2.6, cap=False)
    return [('decal', e['D'] + 0.8, fn)]


@element('train')
def el_train(e, t):
    """a train passing on the rails at depth D: passes=[(t0, t1, dir)] (dir +1 left->right). Engine + 3 coaches."""
    out = []
    for (t0, t1, dr) in e.get('passes', []):
        if not (t0 <= t < t1):
            continue
        L = 26.0
        u = (t - t0) / (t1 - t0)
        head = lerp(-30.0, 30.0 + L, u) if dr > 0 else lerp(30.0, -30.0 - L, u)

        def fn(cv, g, head=head, dr=dr):
            for j in range(4):
                cx = head - dr * (3.2 + j * 6.4)
                frame(cv, cx, e['D'])
                if dr < 0:
                    cv.sc(-1, 1)
                if j == 0:
                    body = (214, 52, 52)
                    cv.poly([(-3.0, -0.5), (2.6, -0.5), (3.2, -1.2), (3.2, -2.4), (-3.0, -2.4)], body, OL, 0.03)
                    cv.poly([(-3.0, -2.4), (0.0, -2.4), (0.0, -3.4), (-3.0, -3.4)], (40, 60, 120), OL, 0.03)
                    cv.poly([(-2.6, -2.6), (-0.4, -2.6), (-0.4, -3.2), (-2.6, -3.2)], (170, 214, 236), OL, 0.02)
                    cv.poly([(1.2, -2.4), (1.8, -2.4), (1.9, -3.4), (1.1, -3.4)], (50, 50, 56), OL, 0.02)
                    cv.circ(3.1, -1.6, 0.18, (255, 236, 150), OL, 0.015, 12)
                    for k in range(3):
                        ph = (t * 2.0 + k * 0.33) % 1
                        cv.circ(1.5 - dr * ph * 2.0 * (1 if dr > 0 else -1), -3.6 - ph * 2.0, 0.3 + ph * 0.5, (240, 240, 240), None, 0, 14)
                else:
                    body = [(60, 140, 90), (240, 190, 60), (70, 130, 210)][j - 1]
                    cv.poly([(-3.0, -0.5), (3.0, -0.5), (3.0, -3.0), (-3.0, -3.0)], body, OL, 0.03)
                    cv.poly([(-3.1, -3.0), (3.1, -3.0), (3.1, -3.3), (-3.1, -3.3)], shade(body, 0.75), OL, 0.02)
                    for k in range(4):
                        x = -2.5 + k * 1.35
                        cv.poly([(x, -1.6), (x + 0.9, -1.6), (x + 0.9, -2.6), (x, -2.6)], (170, 214, 236), OL, 0.018)
                for wx in (-2.0, -0.8, 0.8, 2.0):
                    cv.circ(wx, -0.4, 0.38, (50, 50, 56), OL, 0.02, 16)
                    a = t * 12
                    cv.line([(wx, -0.4), (wx + math.cos(a) * 0.3, -0.4 + math.sin(a) * 0.3)], (150, 150, 160), 0.05)
                cv.pop()
        out.append(('stand', e['D'], fn))
    return out


@element('fruit_cart')
def el_fruit_cart(e, t):
    """fruit seller's cart with an umbrella and a pile of oranges; spill=t -> half the oranges are gone after t. Solid."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        w = (150, 100, 60)
        cv.poly([(-1.2, -0.7), (1.2, -0.7), (1.2, -1.1), (-1.2, -1.1)], w, OL, 0.02)
        for sx in (-0.8, 0.8):
            cv.circ(sx, -0.35, 0.35, (70, 60, 56), OL, 0.02, 16)
            cv.circ(sx, -0.35, 0.1, (180, 170, 160), None, 0, 8)
        cv.line([(1.2, -1.0), (1.8, -0.6)], w, 0.06)
        n = 14 if (t < e.get('spill', 1e9) or t >= e.get('refill', 1e9)) else 6
        k = 0
        for row in range(4):
            for j in range(5 - row):
                if k < n:
                    cv.circ(-0.8 + row * 0.18 + j * 0.36, -1.22 - row * 0.28, 0.17, (250, 150, 40), OL, 0.012, 12)
                k += 1
        cv.line([(0, -1.1), (0, -2.7)], (90, 90, 96), 0.05)
        for j in range(8):
            a0 = math.pi * j / 8
            a1 = math.pi * (j + 1) / 8
            cv.poly([(0, -3.05), (math.cos(math.pi + a0) * -1.5 * -1, -2.55 + 0.0), (math.cos(math.pi + a1) * -1.5 * -1, -2.55)],
                    (240, 80, 80) if j % 2 else (250, 246, 236), OL, 0.01)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('pigeons')
def el_pigeons(e, t):
    """n grey pigeons pecking on the ground around (x, D); fly=t -> they flap up and away to the right"""
    rng = random.Random(e['seed'])
    birds = [(e['x'] + rng.uniform(-1.2, 1.2), e['D'] + rng.uniform(-0.3, 0.3), rng.random()) for _ in range(e.get('n', 5))]
    out = []
    for (bx, bD, ph) in birds:
        def fn(cv, g, bx=bx, bD=bD, ph=ph):
            fl = e.get('fly')
            h = 0.0
            x = bx
            if fl is not None and t >= fl:
                u = t - fl
                h = u * (2.0 + ph)
                x = bx + u * (2.5 + ph * 2) * e.get('dir', 1)
                if h > 12:
                    return
            frame(cv, x, bD, h)
            sc = 1.0 if e.get('dir', 1) > 0 else -1.0
            cv.sc(sc, 1.0)
            peck = 0.06 * max(0.0, math.sin(t * 6 + ph * 9)) if h == 0 else 0.0
            cv.ell(0, -0.16, 0.17, 0.1, (150, 156, 170), OL, 0.01)
            cv.circ(0.15, -0.28 + peck, 0.07, (120, 126, 140), OL, 0.01, 10)
            cv.circ(0.17, -0.3 + peck, 0.015, OL, None, 0, 6)
            cv.poly([(0.21, -0.29 + peck), (0.28, -0.27 + peck), (0.21, -0.26 + peck)], (230, 160, 60), None, 0)
            cv.ell(0.09, -0.21, 0.05, 0.03, (120, 190, 160), None, 0)
            if h > 0:
                fw = math.sin(t * 30 + ph * 5)
                cv.poly([(-0.05, -0.2), (0.08, -0.2), (0.0, -0.2 - 0.25 * fw)], (180, 186, 200), OL, 0.008)
            else:
                cv.line([(0.0, -0.07), (0.0, 0.0)], (220, 120, 100), 0.015)
            cv.poly([(-0.15, -0.18), (-0.3, -0.2), (-0.15, -0.12)], (110, 116, 130), None, 0)
            cv.pop()
        out.append(('stand', bD, fn))
    return out


@element('bus_stop')
def el_bus_stop(e, t):
    """bus stop shelter with a sign (solid)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        c = (60, 120, 190)
        for sx in (-1.3, 1.3):
            cv.line([(sx, 0), (sx, -2.4)], c, 0.08)
        cv.poly([(-1.5, -2.4), (1.5, -2.4), (1.5, -2.65), (-1.5, -2.65)], c, OL, 0.015)
        cv.poly([(-1.25, -0.6), (1.25, -0.6), (1.25, -2.3), (-1.25, -2.3)], (200, 226, 240), None, 0)
        cv.poly([(-1.0, -0.45), (1.0, -0.45), (1.0, -0.55), (-1.0, -0.55)], (176, 112, 60), OL, 0.01)
        cv.line([(1.9, 0), (1.9, -2.8)], (90, 90, 96), 0.06)
        cv.circ(1.9, -3.0, 0.3, (250, 210, 50), OL, 0.015, 16)
        cv.text(1.9, -3.0, 'BUS', 0.16, (40, 40, 60))
        cv.pop()
    return [('stand', e['D'], fn)]



@element('clothes_rack')
def el_clothes_rack(e, t):
    """shop rack on the pavement with a coat, hats and sunglasses + a SALE sign; taken=t -> coat/hat/glasses gone"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        m = (120, 120, 130)
        for sx in (-0.8, 0.8):
            cv.line([(sx, 0), (sx, -1.7)], m, 0.05)
        cv.line([(-0.85, -1.7), (0.85, -1.7)], m, 0.05)
        gone = t >= e.get('taken', 1e9)
        cols = [(220, 80, 90), (90, 160, 220), (206, 176, 120), (120, 190, 110)]
        for j, c in enumerate(cols):
            if gone and j == 2:
                continue
            x = -0.55 + j * 0.37
            cv.line([(x, -1.7), (x, -1.6)], OL, 0.015)
            cv.poly([(x - 0.17, -1.6), (x + 0.17, -1.6), (x + 0.2, -0.55), (x - 0.2, -0.55)], c, OL, 0.012)
        cv.poly([(1.0, -0.6), (1.6, -0.6), (1.6, -0.0), (1.0, -0.0)], (176, 112, 60), OL, 0.015)
        if not gone:
            cv.push(); cv.tr(1.3, -0.62); cv.sc(1.4); IT.draw_item(cv, 'hat'); cv.pop()
            cv.push(); cv.tr(1.15, -0.42); IT.draw_item(cv, 'sunglasses'); cv.pop()
        cv.poly([(-0.5, -2.2), (0.5, -2.2), (0.5, -1.8), (-0.5, -1.8)], (250, 230, 60), OL, 0.012)
        cv.text(0, -2.0, 'SALE', 0.22, (220, 40, 40))
        cv.pop()
    return [('stand', e['D'], fn)]



# ======================= kite festival kit (EP012)
@element('lighthouse')
def el_lighthouse(e, t):
    """red-and-white striped lighthouse on rocks (h ~9 m, balcony at h 7.0, railing out to +-1.3 m). Solid (r 1.3).
    The lamp glows; at night a beam sweeps."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        for (ox, r) in ((-1.4, 0.8), (1.3, 0.9), (0.0, 1.1)):
            cv.ell(ox, -0.2, r * 1.3, r * 0.5, (120, 116, 110), OL, 0.02)
        H = 7.0
        n = 6
        for k in range(n):
            y0, y1 = -k * H / n, -(k + 1) * H / n
            w0, w1 = 1.0 - 0.35 * k / n, 1.0 - 0.35 * (k + 1) / n
            cv.poly([(-w0, y0), (w0, y0), (w1, y1), (-w1, y1)], (230, 50, 50) if k % 2 == 0 else (250, 250, 246), OL, 0.02)
        cv.poly([(-0.3, 0.0), (0.3, 0.0), (0.3, -1.1), (0, -1.3), (-0.3, -1.1)], (90, 60, 40), OL, 0.016)
        for y in (-2.6, -4.4):
            cv.circ(0, y, 0.18, (170, 214, 236), OL, 0.012, 12)
        # balcony + railing
        cv.poly([(-1.35, -H), (1.35, -H), (1.35, -H - 0.12), (-1.35, -H - 0.12)], (60, 60, 66), OL, 0.016)
        for k in range(9):
            x = -1.3 + k * 0.325
            cv.line([(x, -H - 0.12), (x, -H - 0.62)], (60, 60, 66), 0.03)
        cv.line([(-1.33, -H - 0.62), (1.33, -H - 0.62)], (60, 60, 66), 0.05)
        # lamp room + roof
        night = e.get('night', False)
        lamp = (255, 236, 150)
        cv.poly([(-0.55, -H - 0.12), (0.55, -H - 0.12), (0.55, -H - 1.1), (-0.55, -H - 1.1)], lamp, OL, 0.02)
        for x in (-0.2, 0.2):
            cv.line([(x, -H - 0.12), (x, -H - 1.1)], (60, 60, 66), 0.03)
        cv.poly([(-0.75, -H - 1.1), (0.75, -H - 1.1), (0, -H - 1.8)], (230, 50, 50), OL, 0.02)
        cv.circ(0, -H - 1.85, 0.08, (250, 210, 60), OL, 0.01, 8)
        glow_at(cv, g, 0, -H - 0.6, 1.2 if night else 0.5, (255, 230, 140))
        if night:
            a = t * 1.2
            L = 18.0 * math.cos(a)
            cv.poly([(0, -H - 0.6), (L, -H - 0.6 - 1.4), (L, -H - 0.6 + 1.4)], (255, 246, 190), None, 0)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('boat')
def el_boat(e, t):
    """small wooden market boat on the water (bobs), loaded with fruit: cargo='melon'|'mango'|'peach'|None.
    A character can stand IN it at (x, D) (give the character ok_water for that time) - hull is drawn in front."""
    bob = math.sin(t * 2.0 + e['seed']) * 0.04
    rk = math.sin(t * 1.6 + e['seed']) * 0.03
    w = e.get('w', 3.0)
    col = e.get('col', (176, 112, 60))

    def back(cv, g):
        frame(cv, e['x'], e['D'] + 0.3, bob)
        cv.rot(rk)
        cv.poly([(-w / 2, -0.55), (w / 2, -0.55), (w / 2 - 0.1, -0.45), (-w / 2 + 0.1, -0.45)], shade(col, 0.7), OL, 0.015)
        cargo = e.get('cargo')
        if cargo:
            kind = {'melon': 'watermelon', 'mango': 'mango', 'peach': 'peach'}.get(cargo, cargo)
            for j in range(int(w / 0.45)):
                x = -w / 2 + 0.3 + j * 0.45
                if e.get('gap') and abs(x) < 0.6:
                    continue
                cv.push(); cv.tr(x, -0.5); cv.sc(2.4 if kind != 'watermelon' else 1.5); draw_item_safe(cv, kind); cv.pop()
        cv.pop()

    def front(cv, g):
        frame(cv, e['x'], e['D'] - 0.3, bob)
        cv.rot(rk)
        cv.poly([(-w / 2 - 0.3, -0.6), (w / 2 + 0.3, -0.6), (w / 2, 0.05), (-w / 2, 0.05)], col, OL, 0.02)
        cv.line([(-w / 2 - 0.2, -0.45), (w / 2 + 0.2, -0.45)], shade(col, 0.75), 0.03)
        cv.line([(-w / 2 - 0.3, -0.6), (w / 2 + 0.3, -0.6)], shade(col, 1.2), 0.05)
        cv.ell(0, 0.08, w * 0.55, 0.08, (180, 220, 240), None, 0)
        cv.pop()
    return [('stand', e['D'] + 0.3, back), ('stand', e['D'] - 0.3, front)]


def draw_item_safe(cv, kind):
    IT.draw_item(cv, kind)


@element('bunting')
def el_bunting(e, t):
    """festival flags: poles at points [(x, D)...], strings of coloured triangle flags between them (h ~3.4)"""
    pts = e['points']
    cols = [(240, 80, 80), (250, 200, 50), (80, 160, 240), (120, 200, 110), (220, 110, 220)]
    out = []
    for (x, D) in pts:
        def pole(cv, g, x=x, D=D):
            frame(cv, x, D)
            cv.poly([(-0.07, 0), (0.07, 0), (0.06, -3.6), (-0.06, -3.6)], (150, 104, 64), OL, 0.016)
            cv.poly([(0.06, -3.6), (0.7, -3.4 + 0.08 * math.sin(t * 5 + x)), (0.06, -3.2)], cols[int(abs(x)) % 5], OL, 0.012)
            cv.pop()
        out.append(('stand', D, pole))

    def flags(cv, g):
        for i in range(len(pts) - 1):
            a = proj(pts[i][0], pts[i][1], 3.4)
            b = proj(pts[i + 1][0], pts[i + 1][1], 3.4)
            sz = (a[2] + b[2]) * 0.5
            mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.5 * sz)
            line = qbez(a[:2], mid, b[:2], 18)
            cv.line(line, (90, 70, 50), 1.2, cap=False)
            for j in range(1, 17, 2):
                x, y = line[j]
                fl = 0.04 * sz * math.sin(t * 6 + j)
                cv.poly([(x - 0.13 * sz, y), (x + 0.13 * sz, y), (x + fl, y + 0.34 * sz)], cols[(j + i) % 5], OL, 0.01)
    out.append(('stand', max(p[1] for p in pts) + 0.4, flags))
    return out


@element('board')
def el_board(e, t):
    """wooden notice board on two posts with a poster: text lines + a kite doodle + trophy (solid)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        w = (150, 100, 60)
        for sx in (-0.75, 0.75):
            cv.poly([(sx - 0.07, 0), (sx + 0.07, 0), (sx + 0.07, -2.4), (sx - 0.07, -2.4)], w, OL, 0.014)
        cv.poly([(-1.0, -1.1), (1.0, -1.1), (1.0, -2.5), (-1.0, -2.5)], (176, 120, 70), OL, 0.02)
        cv.poly([(-0.85, -1.2), (0.85, -1.2), (0.85, -2.4), (-0.85, -2.4)], (252, 244, 220), OL, 0.012)
        cv.text(0, -2.25, e.get('text', 'KITE CONTEST'), 0.17, (200, 50, 50))
        cv.push(); cv.tr(-0.45, -1.3); cv.sc(0.9); IT.draw_item(cv, 'mini_kite', 0); cv.pop()
        cv.push(); cv.tr(0.45, -1.28); cv.sc(1.1); IT.draw_item(cv, 'trophy_big'); cv.pop()
        cv.text(0.0, -1.95, e.get('sub', 'WINDY HILL'), 0.11, (60, 60, 80))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('gulls')
def el_gulls(e, t):
    """seagulls flying across the sky in loose circles (n birds around (x, D) at heights h0..h1)"""
    rng = random.Random(e['seed'])
    birds = [(rng.uniform(-6, 6), rng.uniform(-1.0, 1.0), rng.uniform(e.get('h0', 4.0), e.get('h1', 8.0)), rng.random()) for _ in range(e.get('n', 5))]

    def fn(cv, g):
        for (bx, bD, bh, ph) in birds:
            a = t * 0.5 + ph * 6
            x = e['x'] + bx + math.cos(a) * 2.5
            h = bh + math.sin(a * 1.3) * 0.6
            frame(cv, x, e['D'] + bD, h)
            f = math.sin(t * 9 + ph * 8) * 0.18
            cv.line([(-0.45, -f), (-0.15, 0.05), (0.0, -0.02), (0.15, 0.05), (0.45, -f)], (250, 250, 250), 0.07)
            cv.line([(-0.45, -f), (-0.15, 0.05), (0.0, -0.02), (0.15, 0.05), (0.45, -f)], OL, 0.02)
            cv.pop()
    return [('stand', e['D'], fn)]



# ======================= mango war kit (EP013)
@element('stream')
def el_stream(e, t):
    """a stream running from far away (D1) towards the camera (D0) between x0 and x1 (WATER). flow > 0 = towards camera."""
    def fn(cv, g):
        x0, x1, D0, D1 = e['x0'], e['x1'], e.get('D0', 4.0), e.get('D1', 30.0)
        ground_poly(cv, [(x0 - 0.3, D0), (x1 + 0.3, D0), (x1 + 0.3, D1), (x0 - 0.3, D1)], (150, 120, 80))
        ground_poly(cv, [(x0, D0), (x1, D0), (x1, D1), (x0, D1)], (70, 150, 200))
        ground_poly(cv, [(x0 + (x1 - x0) * 0.2, D0), (x1 - (x1 - x0) * 0.2, D0), (x1 - (x1 - x0) * 0.2, D1), (x0 + (x1 - x0) * 0.2, D1)], (90, 170, 215))
        fl = e.get('flow', 0.8)
        rng = random.Random(e['seed'])
        for k in range(40):
            D = D1 - ((rng.uniform(0, 1) * (D1 - D0) + t * fl * 2.0) % (D1 - D0))
            x = rng.uniform(x0 + 0.2, x1 - 0.5)
            a, b = proj(x, D)[:2], proj(x + 0.3, D)[:2]
            cv.line([a, b], (214, 238, 252), max(1.0, proj(x, D)[2] * 0.03), cap=False)
    return [('decal', e.get('D1', 30.0) + 0.5, fn)]


@element('xbridge')
def el_xbridge(e, t):
    """plank bridge ACROSS a stream (from x0 to x1 at depth D, width w); built=t -> appears from t (walkable)"""
    def fn(cv, g):
        if t < e.get('built', -1):
            return
        x0, x1, D, w = e['x0'], e['x1'], e['D'], e.get('w', 1.2)
        n = int((x1 - x0) / 0.35)
        for k in range(n):
            x = x0 + k * (x1 - x0) / n
            ground_poly(cv, [(x, D - w / 2), (x + (x1 - x0) / n * 0.85, D - w / 2), (x + (x1 - x0) / n * 0.85, D + w / 2), (x, D + w / 2)],
                        (176, 122, 72) if k % 2 else (160, 110, 64))
        for dD in (-w / 2, w / 2):
            a, b = proj(x0, D + dD, 0.6), proj(x1, D + dD, 0.6)
            cv.line([a[:2], b[:2]], (130, 88, 52), max(1.0, a[2] * 0.06))
            for x in (x0, (x0 + x1) / 2, x1):
                p0, p1 = proj(x, D + dD, 0.0), proj(x, D + dD, 0.6)
                cv.line([p0[:2], p1[:2]], (130, 88, 52), max(1.0, p0[2] * 0.06))
    return [('decal', e['D'] + 0.7, fn)]


@element('sandbags')
def el_sandbags(e, t):
    """low wall of sandbags (fort front), width w, 3 rows; solid (r w/2) but low (characters can shoot over it)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        w = e.get('w', 3.0)
        for row in range(3):
            n = int(w / 0.42) - row
            for j in range(n):
                x = -n * 0.21 + j * 0.42 + 0.21
                y = -row * 0.17
                cv.ell(x, y - 0.09, 0.22, 0.1, (214, 190, 142) if (j + row) % 2 else (200, 176, 130), OL, 0.012)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('palisade')
def el_palisade(e, t):
    """wooden fort wall of pointed logs (width w, height h) with a flag pole; solid (background, D 12+)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        w, h = e.get('w', 5.0), e.get('h', 2.4)
        n = int(w / 0.34)
        for j in range(n):
            x = -w / 2 + j * w / n
            hh = h + 0.15 * math.sin(j * 1.7)
            cv.poly([(x, 0.05), (x + w / n, 0.05), (x + w / n, -hh), (x + w / n / 2, -hh - 0.25), (x, -hh)],
                    (150, 104, 62) if j % 2 else (136, 94, 56), OL, 0.015)
        cv.line([(-w / 2, -h * 0.35), (w / 2, -h * 0.35)], (110, 74, 44), 0.06)
        cv.line([(-w / 2, -h * 0.75), (w / 2, -h * 0.75)], (110, 74, 44), 0.06)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('team_flag')
def el_team_flag(e, t):
    """tall flag pole with a waving team flag: emblem='lion' (red) or 'croc' (green); torn=t -> soggy flag after t"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.poly([(-0.05, 0), (0.05, 0), (0.04, -4.6), (-0.04, -4.6)], (120, 120, 126), OL, 0.012)
        cv.circ(0, -4.65, 0.08, (250, 210, 60), OL, 0.01, 10)
        col = (220, 50, 50) if e.get('emblem') == 'lion' else (60, 160, 80)
        sd = 1 if e.get('emblem') == 'lion' else -1
        pts = []
        for k in range(9):
            u = k / 8
            pts.append((sd * u * 1.6, -4.5 + 0.12 * math.sin(t * 5 - u * 4) * u))
        bot = [(x, y + 0.95) for (x, y) in pts[::-1]]
        cv.poly(pts + bot, col, OL, 0.014)
        cx = sd * 0.8
        cy = -4.02 + 0.06 * math.sin(t * 5 - 2)
        if e.get('emblem') == 'lion':
            for k in range(10):
                a = k * math.pi / 5
                cv.circ(cx + math.cos(a) * 0.22, cy + math.sin(a) * 0.22, 0.1, (250, 170, 60), None, 0, 8)
            cv.circ(cx, cy, 0.2, (250, 210, 120), OL, 0.008, 14)
        else:
            cv.ell(cx, cy, 0.36, 0.14, (110, 200, 110), OL, 0.008)
            cv.circ(cx + 0.18 * sd, cy - 0.1, 0.06, (255, 255, 255), OL, 0.006, 8)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('catapult')
def el_catapult(e, t):
    """wooden mango catapult (Pando's); fire=[t, ...] -> the arm swings forward at each t; loaded with a mango between shots;
    facing: dir=-1 throws to the left. Solid."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        dr = e.get('dir', -1)
        cv.sc(-dr, 1)
        w = (150, 104, 62)
        cv.poly([(-0.9, -0.2), (0.9, -0.2), (0.9, -0.4), (-0.9, -0.4)], w, OL, 0.02)
        for x in (-0.6, 0.6):
            cv.circ(x, -0.2, 0.22, (110, 80, 50), OL, 0.015, 14)
        cv.poly([(-0.1, -0.4), (0.1, -0.4), (0.06, -1.2), (-0.06, -1.2)], w, OL, 0.015)
        ang = 1.0
        loaded = True
        for ft in e.get('fire', []):
            if ft <= t < ft + 0.25:
                ang = lerp(1.0, -0.5, (t - ft) / 0.25)
                loaded = False
            elif ft + 0.25 <= t < ft + 1.2:
                ang = lerp(-0.5, 1.0, (t - ft - 0.25) / 0.95)
                loaded = False
        cv.push()
        cv.tr(0, -1.1)
        cv.rot(ang)
        cv.line([(0, 0), (-1.2, 0)], (130, 90, 54), 0.08)
        cv.ell(-1.25, -0.06, 0.2, 0.08, (130, 90, 54), OL, 0.012)
        if loaded:
            cv.push(); cv.tr(-1.25, -0.1); cv.sc(1.6); IT.draw_item(cv, 'mango'); cv.pop()
        cv.pop()
        cv.pop()
    return [('stand', e['D'], fn)]


@element('water_barrel')
def el_water_barrel(e, t):
    """big wooden barrel full of water (Gappu's 'water tank'); solid"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.poly([(-0.45, 0), (0.45, 0), (0.5, -0.5), (0.45, -1.0), (-0.45, -1.0), (-0.5, -0.5)], (150, 100, 58), OL, 0.018)
        for y in (-0.2, -0.8):
            cv.line([(-0.48, y), (0.48, y)], (90, 90, 96), 0.04)
        cv.ell(0, -1.0, 0.45, 0.1, (100, 170, 220), OL, 0.012)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('old_mango_tree')
def el_old_mango_tree(e, t):
    """the huge old mango tree with Owl's little house on a branch; golden=(t0, t1) shows the golden mango;
    fall=t -> cracks and falls to the right over 2.2 s (then lies on the ground, house broken). Solid while standing."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        fall = e.get('fall')
        ang = 0.0
        if fall is not None and t >= fall:
            u = clamp((t - fall) / 2.2)
            ang = (u * u) * (math.pi / 2 - 0.08)
        bark = (110, 74, 46)
        if fall is not None and t >= fall:
            # stump stays
            cv.poly([(-0.75, 0.05), (0.75, 0.05), (0.6, -0.9), (0.1, -1.1), (-0.2, -0.85), (-0.6, -1.0)], bark, OL, 0.03)
        cv.push()
        cv.tr(0, -0.95 if ang else 0.0)
        cv.rot(ang)
        H = 4.8
        cv.poly([(-0.7, 0.05 if not ang else 0.0), (0.7, 0.05 if not ang else 0.0), (0.45, -H), (-0.45, -H)], bark, OL, 0.03)
        cv.line([(0.2, -1.0), (0.1, -2.6)], shade(bark, 0.8), 0.06)
        cv.poly([(0.2, -2.6), (2.0, -3.4), (2.0, -3.6), (0.2, -3.0)], bark, OL, 0.025)
        k = e['seed']
        for j, (ox, oy, r) in enumerate([(-1.8, -5.0, 1.7), (1.8, -5.2, 1.6), (0, -6.3, 2.0), (-0.6, -4.6, 1.3), (1.0, -6.9, 1.2), (2.6, -4.3, 1.0), (-2.7, -4.2, 1.0)]):
            cv.circ(ox, oy, r, LEAF[(j + k) % 4], OL, 0.03, 26)
            cv.circ(ox - r * 0.3, oy - r * 0.3, r * 0.35, shade(LEAF[(j + k) % 4], 1.15), None, 0, 12)
        for j, (ox, oy) in enumerate([(-2.0, -4.6), (-1.0, -5.6), (0.6, -5.0), (1.6, -6.0), (2.4, -4.6), (-0.4, -6.8), (1.2, -4.4), (-2.6, -5.4)]):
            cv.ell(ox, oy, 0.13, 0.17, (250, 170, 40), OL, 0.012, 0.4)
        g0 = e.get('golden')
        if g0 and g0[0] <= t < g0[1]:
            cv.push(); cv.tr(0.3, -4.0); cv.sc(2.0); IT.draw_item(cv, 'golden_mango'); cv.pop()
            glow_at(cv, g, 0.3, -4.2, 0.6, (255, 230, 120))
        # Owl's house on the branch
        broken = fall is not None and t >= fall + 1.6
        if not broken:
            cv.push(); cv.tr(1.6, -3.5); cv.sc(1.6)
            cv.poly([(-0.18, 0.0), (0.18, 0.0), (0.18, -0.32), (-0.18, -0.32)], (220, 170, 100), OL, 0.012)
            cv.poly([(-0.24, -0.3), (0.24, -0.3), (0.0, -0.52)], (196, 80, 64), OL, 0.012)
            cv.circ(0, -0.18, 0.07, (60, 40, 30), None, 0, 12)
            cv.pop()
        cv.pop()
        if broken:
            for (px, py, a) in ((3.6, -0.15, 0.4), (4.4, -0.1, -0.6), (3.0, -0.12, 1.2)):
                cv.push(); cv.tr(px, py); cv.rot(a)
                cv.poly([(-0.3, 0.0), (0.3, 0.0), (0.25, -0.12), (-0.25, -0.12)], (220, 170, 100) if a > 0 else (196, 80, 64), OL, 0.012)
                cv.pop()
        cv.pop()
    return [('stand', e['D'], fn)]


@element('tent')
def el_tent(e, t):
    """army camp tent (colour col), solid"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        c = e.get('col', (120, 150, 90))
        cv.poly([(-1.4, 0.05), (1.4, 0.05), (0.0, -2.0)], c, OL, 0.025)
        cv.poly([(-0.35, 0.05), (0.35, 0.05), (0.0, -1.1)], shade(c, 0.6), OL, 0.015)
        cv.line([(0, -2.0), (0, -2.5)], (90, 90, 96), 0.04)
        cv.poly([(0, -2.5), (0.5 * e.get('fdir', 1), -2.38), (0, -2.26)], e.get('flag', (220, 50, 50)), OL, 0.008)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('reeds')
def el_reeds(e, t):
    """swamp reeds / cattails along (x, D), width w"""
    rng = random.Random(e['seed'])
    stems = [(e['x'] + rng.uniform(-e.get('w', 3.0) / 2, e.get('w', 3.0) / 2), rng.uniform(1.0, 1.8), rng.random()) for _ in range(int(e.get('w', 3.0) * 5))]

    def fn(cv, g):
        for (x, h, ph) in stems:
            frame(cv, x, e['D'])
            sw = math.sin(t * 1.4 + ph * 6) * 0.08
            cv.line([(0, 0), (sw, -h)], (90, 140, 60), 0.035)
            if ph > 0.5:
                cv.ell(sw, -h + 0.1, 0.04, 0.12, (120, 80, 50), OL, 0.006)
            cv.pop()
    return [('stand', e['D'], fn)]


# ======================================================================= CITY KIT 2 (EP014): harbour, metro, mall, car wash, pier
def _box(cv, x0, y0, x1, y1, fill, ol=OL, w=0.02):
    cv.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, ol, w)


@element('dock')
def el_dock(e, t):
    """concrete harbour quay between D0 and D1 (front edge D1 meets the sea) with bollards + tyres along the edge"""
    D0, D1 = e.get('D0', 2.0), e['D1']
    out = []

    def fn(cv, g):
        ground_poly(cv, [(-60, D0), (60, D0), (60, D1), (-60, D1)], e.get('col', (178, 174, 166)))
        for k in range(-30, 31, 3):
            cv.line([proj(k, D0)[:2], proj(k, D1)[:2]], (160, 156, 150), 1.0, cap=False)
        a, b = proj(-60, D1)[:2], proj(60, D1)[:2]
        cv.line([a, b], (240, 200, 60), max(2.0, proj(0, D1)[2] * 0.08), cap=False)
    out.append(('decal', D1 + 0.01, fn))
    for i, x in enumerate(e.get('bollards', [-9.0, -3.0, 3.0, 9.0])):
        def bol(cv, g, x=x):
            frame(cv, x, D1 - 0.25)
            cv.poly([(-0.18, 0), (0.18, 0), (0.14, -0.45), (-0.14, -0.45)], (60, 64, 72), OL, 0.02)
            cv.ell(0, -0.48, 0.24, 0.08, (70, 74, 82), OL, 0.02)
            cv.circ(0.6, -0.15, 0.3, (40, 40, 44), OL, 0.02, 18)
            cv.circ(0.6, -0.15, 0.15, (178, 174, 166), None, 0, 14)
            cv.pop()
        out.append(('stand', D1 - 0.25, bol))
    return out


@element('ship')
def el_ship(e, t):
    """big cargo ship moored on the sea at depth D (bobs): red hull, white bridge tower, containers on deck. w ~22 m"""
    def fn(cv, g):
        bob = math.sin(t * 1.1 + e['seed']) * 0.08
        frame(cv, e['x'], e['D'], bob)
        w = e.get('w', 22.0)
        hull = e.get('col', (196, 56, 50))
        cv.poly([(-w / 2, -1.0), (w / 2 + 1.2, -1.0), (w / 2, 1.2), (-w / 2 + 0.8, 1.2)], hull, OL, 0.05)
        cv.poly([(-w / 2, -1.0), (w / 2 + 1.2, -1.0), (w / 2 + 1.1, -0.6), (-w / 2 + 0.05, -0.6)], (240, 240, 236), None, 0)
        cv.text(-w / 2 + 4.2, 0.3, e.get('name', 'POLAR STAR'), 0.7, (250, 250, 246))
        cv.poly([(-w / 2 + 0.5, -1.0), (-w / 2 + 4.0, -1.0), (-w / 2 + 4.0, -6.0), (-w / 2 + 0.5, -6.0)], (244, 244, 240), OL, 0.04)
        for r in range(3):
            for c in range(3):
                _box(cv, -w / 2 + 0.9 + c * 1.05, -2.0 - r * 1.3, -w / 2 + 1.6 + c * 1.05, -2.6 - r * 1.3, (120, 180, 220), OL, 0.02)
        cv.poly([(-w / 2 + 1.6, -6.0), (-w / 2 + 2.6, -6.0), (-w / 2 + 2.4, -7.6), (-w / 2 + 1.8, -7.6)], (60, 60, 70), OL, 0.03)
        cols = [(60, 120, 200), (230, 150, 40), (80, 160, 90), (200, 70, 70), (240, 210, 70)]
        rng = random.Random(e['seed'])
        for c in range(6):
            for r in range(rng.randint(1, 3)):
                x0 = -w / 2 + 5.0 + c * 2.6
                _box(cv, x0, -1.0 - r * 1.1, x0 + 2.5, -2.05 - r * 1.1, cols[(c * 3 + r) % 5], OL, 0.02)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('container')
def el_container(e, t):
    """shipping container (side view, 6 m x 2.6 m) at (x, D), stack = how many on top of each other, col = colour.
    fridge=True: white REEFER box with a blue snowflake and 'COLD'; doors on the right end open at open_t (cold mist).
    Solid."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        w, hh = e.get('w', 6.0), 2.6
        fridge = e.get('fridge')
        for r in range(e.get('stack', 1)):
            col = (246, 248, 252) if (fridge and r == 0) else e.get('col', (60, 120, 200)) if r == 0 else \
                [(230, 150, 40), (80, 160, 90), (200, 70, 70)][(r + e['seed']) % 3]
            y0 = -r * hh
            _box(cv, -w / 2, y0, w / 2, y0 - hh, col, OL, 0.035)
            for k in range(1, 20):
                x = -w / 2 + k * w / 20
                cv.line([(x, y0 - 0.15), (x, y0 - hh + 0.15)], shade(col, 0.85), 0.03)
            if fridge and r == 0:
                cv.circ(-0.9, -1.35, 0.75, (90, 170, 240), OL, 0.03, 30)
                for a in range(6):
                    an = a * math.pi / 3
                    cv.line([(-0.9, -1.35), (-0.9 + math.cos(an) * 0.6, -1.35 + math.sin(an) * 0.6)], (250, 250, 255), 0.07)
                cv.text(1.2, -1.35, 'COLD', 0.6, (60, 130, 210))
        if fridge:
            ot = e.get('open_t', 1e9)
            u = clamp((t - ot) / 0.8) * (1 - clamp((t - e.get('close_t', 1e9)) / 0.6))
            # dark cold inside + swinging doors on the right end
            if u > 0:
                _box(cv, w / 2 - 0.05, 0, w / 2 + 0.25, -hh, (40, 70, 110), OL, 0.02)
                cv.poly([(w / 2 + 0.2, 0), (w / 2 + 0.2 + 1.3 * u, 0.15 * u), (w / 2 + 0.2 + 1.3 * u, -hh - 0.15 * u), (w / 2 + 0.2, -hh)],
                        (236, 240, 248), OL, 0.03)
                # cold mist rolling out
                for k in range(6):
                    ph = ((t - ot) * 0.5 + k / 6) % 1
                    cv.circ(w / 2 + 0.3 + ph * 2.4, -0.3 - (k % 3) * 0.6 - ph * 0.6, 0.25 + ph * 0.45, (226, 238, 250), None, 0, 16)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('hydrant')
def el_hydrant(e, t):
    """red fire hydrant; spray=[(t0, t1)] -> a fountain of water shoots up (fun cooling shower). Solid (small)."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        red = (214, 50, 50)
        cv.poly([(-0.18, 0), (0.18, 0), (0.16, -0.6), (-0.16, -0.6)], red, OL, 0.02)
        cv.ell(0, -0.62, 0.2, 0.1, shade(red, 0.85), OL, 0.02)
        cv.circ(0, -0.72, 0.1, red, OL, 0.02, 14)
        for sx in (-1, 1):
            _box(cv, sx * 0.16, -0.36, sx * 0.28, -0.48, shade(red, 0.8), OL, 0.015)
        for (a, b) in e.get('spray', []):
            if a <= t < b:
                k = min(1.0, (t - a) / 0.3, (b - t) / 0.3)
                for j in range(26):
                    ph = (t * 1.6 + j / 26) % 1
                    side = (j % 2) * 2 - 1
                    x = side * ph * 1.6 * ((j * 7 % 5) / 5 + 0.5)
                    y = -0.8 - k * (3.4 * ph - 3.2 * ph * ph) * 1.4
                    cv.circ(x, y, 0.06 + 0.04 * (j % 3), (150, 210, 245), None, 0, 8)
                cv.line([(0, -0.8), (0, -0.8 - k * 1.6)], (170, 220, 250), 0.12)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('fans')
def el_fans(e, t):
    """row of standing electric fans (fan shop) at (x, D): n fans 0.9 m apart, on=[(t0, t1, power)] spin + wind lines
    blowing to dir (+1 right)"""
    out = []
    n = e.get('n', 4)
    dr = e.get('dir', 1)
    pw = 0.0
    for (a, b, p) in e.get('on', []):
        if a <= t < b:
            pw = p
    for i in range(n):
        x = e['x'] + (i - (n - 1) / 2) * 0.95

        def fn(cv, g, x=x, i=i):
            frame(cv, x, e['D'])
            if dr < 0:
                cv.sc(-1, 1)
            cv.line([(0, 0), (0, -1.0)], (90, 90, 100), 0.05)
            cv.ell(0, 0, 0.3, 0.07, (90, 90, 100), OL, 0.015)
            col = [(90, 170, 230), (240, 120, 150), (120, 200, 120), (250, 200, 70)][i % 4]
            cv.circ(0.05, -1.25, 0.38, (240, 244, 248), OL, 0.025, 28)
            sp = t * 25 * pw + i
            for k in range(3):
                a = sp + k * 2.094
                cv.ell(0.05 + math.cos(a) * 0.18, -1.25 + math.sin(a) * 0.18, 0.17, 0.08, col, OL, 0.012, a)
            cv.circ(0.05, -1.25, 0.06, shade(col, 0.7), OL, 0.012, 12)
            for k in range(6):
                cv.line([(0.05 + 0.38 * math.cos(k), -1.25 + 0.38 * math.sin(k)), (0.05, -1.25)], (150, 150, 160), 0.01)
            if pw > 0:
                for k in range(5):
                    ph = (t * 2.2 * pw + k / 5 + i * 0.13) % 1
                    y = -1.25 + (k - 2) * 0.18
                    cv.line([(0.5 + ph * 3.0, y), (0.9 + ph * 3.0, y + 0.03)], (230, 240, 250), 0.035)
            cv.pop()
        out.append(('stand', e['D'], fn))
    return out


@element('temp_sign')
def el_temp_sign(e, t):
    """digital street thermometer on a pole showing a hot temperature (blinks): temp='45°'"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.line([(0, 0), (0, -2.6)], (110, 110, 116), 0.08)
        _box(cv, -0.9, -2.5, 0.9, -3.5, (40, 40, 46), OL, 0.03)
        on = (t * 1.5) % 1 < 0.75
        cv.text(0.15, -3.0, e.get('temp', '45°'), 0.62, (255, 90, 60) if on else (140, 50, 40))
        cv.circ(-0.6, -3.0, 0.12, (255, 120, 60), None, 0, 10)
        cv.line([(-0.6, -2.85), (-0.6, -3.25)], (255, 120, 60), 0.06)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('hill_houses')
def el_hill_houses(e, t):
    """a steep hillside street in the background: colourful row houses climbing to the LEFT (x0 high) and dropping
    to the right, at depth D; each house sits a bit lower than the one before. + a STEEP HILL sign at sign=(x, D)"""
    def fn(cv, g):
        x0, x1, D = e.get('x0', -24.0), e.get('x1', 24.0), e['D']
        drop = e.get('drop', 0.16)              # metres per metre
        n = int((x1 - x0) / 3.2)
        cols = [(246, 196, 150), (180, 214, 236), (250, 222, 140), (236, 170, 170), (190, 226, 190), (222, 200, 240)]
        roofs = [(190, 80, 64), (70, 110, 170), (150, 90, 60), (90, 130, 90)]
        # hill slope (land under the houses)
        pts = [proj(x0, D, (x1 - x0) * drop * 0.5 + 0.6)[:2], proj(x1, D, -(x1 - x0) * drop * 0.5 + 0.6)[:2],
               proj(x1, D, 0)[:2], proj(x0, D, 0)[:2]]
        cv.poly(pts, (150, 168, 110) if not _night(e) else (60, 70, 80), None, 0)
        for i in range(n):
            x = x0 + 1.6 + i * 3.2
            base = -(x - (x0 + x1) / 2) * drop
            frame(cv, x, D, base)
            c = cols[(i + e['seed']) % 6]
            _box(cv, -1.55, 0.6, 1.55, -4.4, c, OL, 0.04)
            cv.poly([(-1.8, -4.3), (1.8, -4.3), (0, -5.6)], roofs[i % 4], OL, 0.04)
            for wy in (-1.6, -3.2):
                for wx in (-0.75, 0.75):
                    _box(cv, wx - 0.35, wy, wx + 0.35, wy - 0.8, (170, 214, 236) if not _night(e) else (255, 214, 140), OL, 0.02)
            _box(cv, -0.3, 0.6, 0.3, -0.9, shade(c, 0.6), OL, 0.02)
            cv.pop()
        # the street climbing up the hill (a sloped band in the background)
        a = proj(x0, D - 0.5, (x1 - x0) * drop * 0.5)
        b = proj(x1, D - 0.5, -(x1 - x0) * drop * 0.5)
        cv.poly([(a[0], a[1]), (b[0], b[1]), (b[0], b[1] + b[2] * 0.6), (a[0], a[1] + a[2] * 0.6)], (110, 110, 118), None, 0)
    out = [('stand', e['D'], fn)]
    if e.get('sign'):
        sx, sD = e['sign']

        def sg(cv, g):
            frame(cv, sx, sD)
            cv.line([(0, 0), (0, -2.4)], (110, 110, 116), 0.06)
            cv.poly([(0, -2.2), (0.7, -2.9), (0, -3.6), (-0.7, -2.9)], (250, 200, 40), OL, 0.03)
            cv.poly([(-0.42, -2.62), (0.42, -3.1), (0.42, -2.62)], (40, 40, 46), None, 0)
            cv.pop()
        out.append(('stand', sD, sg))
    return out


@element('metro_station')
def el_metro_station(e, t):
    """elevated metro station: platform floor (front, D < edge) with a yellow safety line, the track bed behind the edge,
    pillars + a canopy roof, a station sign. edge = depth of the platform edge (D). Trains: element 'metro'."""
    edge = e.get('edge', 12.0)
    out = []

    def floor(cv, g):
        ground_poly(cv, [(-60, 1.0), (60, 1.0), (60, edge), (-60, edge)], (206, 202, 196))
        for k in range(-30, 31, 2):
            cv.line([proj(k, 1.0)[:2], proj(k, edge)[:2]], (190, 186, 180), 1.0, cap=False)
        ground_poly(cv, [(-60, edge - 0.55), (60, edge - 0.55), (60, edge - 0.3), (-60, edge - 0.3)], (250, 210, 40))
        ground_poly(cv, [(-60, edge), (60, edge), (60, edge + 3.4), (-60, edge + 3.4)], (90, 84, 80))
        for D in (edge + 1.1, edge + 2.3):
            cv.line([proj(-60, D)[:2], proj(60, D)[:2]], (170, 170, 178), max(1.5, proj(0, D)[2] * 0.05), cap=False)
    out.append(('decal', edge + 3.4, floor))

    def back(cv, g):
        frame(cv, 0, edge + 4.2)
        cv.poly([(-40, 0), (40, 0), (40, -1.4), (-40, -1.4)], (150, 150, 158), OL, 0.03)
        cv.pop()
    out.append(('stand', edge + 4.2, back))
    for x in e.get('pillars', [-8.0, 0.0, 8.0]):
        def pil(cv, g, x=x):
            frame(cv, x, edge - 1.2)
            _box(cv, -0.25, 0, 0.25, -5.6, (220, 220, 226), OL, 0.03)
            cv.pop()
        out.append(('stand', edge - 1.2, pil))

    def roof(cv, g):
        a = proj(-40, edge - 1.2, 5.6)
        b = proj(40, edge - 1.2, 5.6)
        cv.poly([(a[0], a[1]), (b[0], b[1]), (b[0], b[1] - b[2] * 0.6), (a[0], a[1] - a[2] * 0.6)], (60, 110, 170), OL, 0.0)
        frame(cv, e.get('sign_x', -4.0), edge - 1.25, 4.2)
        _box(cv, -1.6, 0, 1.6, -0.7, (30, 80, 150), OL, 0.03)
        cv.text(0, -0.35, e.get('sign', 'CITY CENTRE'), 0.32, (255, 255, 255))
        cv.pop()
    out.append(('stand', edge - 1.25, roof))
    return out


@element('metro')
def el_metro(e, t):
    """sleek metro train on the track at depth D. runs=[(t_in, t_stop, t_go, t_out, dir)]: arrives from the side and
    slows down (t_in..t_stop), stands with OPEN doors (t_stop+0.6 .. t_go-0.6), leaves (t_go..t_out). Doors at x0 + k*4.5.
    passes=[(t0, t1, dir)] just rushes through."""
    out = []
    L = 4 * 8.4
    x0 = e.get('x', 0.0)
    for (ti, ts, tg, to, dr) in e.get('runs', []):
        if not (ti <= t < to):
            continue
        if t < ts:
            u = (t - ti) / (ts - ti)
            off = (1 - u) ** 2 * 50.0
        elif t < tg:
            off = 0.0
        else:
            u = (t - tg) / (to - tg)
            off = -u * u * 60.0
        head = x0 + L / 2 - dr * 0 - off * dr if dr > 0 else x0 - L / 2 + off
        ds = 0.0
        if ts + 0.2 < t < tg - 0.2:
            ds = clamp(min((t - ts - 0.2) / 0.5, (tg - 0.2 - t) / 0.5))
        out.append(('stand', e['D'], _metro_fn(e, t, head, dr, ds)))
    for (t0, t1, dr) in e.get('passes', []):
        if t0 <= t < t1:
            u = (t - t0) / (t1 - t0)
            head = lerp(-30.0, 30.0 + L, u) if dr > 0 else lerp(30.0, -30.0 - L, u)
            out.append(('stand', e['D'], _metro_fn(e, t, head, dr, 0.0)))
    return out


def _metro_fn(e, t, head, dr, door):
    def fn(cv, g):
        for j in range(4):
            cx = head - dr * (4.2 + j * 8.4)
            frame(cv, cx, e['D'])
            if dr < 0:
                cv.sc(-1, 1)
            body = (244, 246, 250)
            if j == 0:
                cv.poly([(-4.1, -0.4), (2.6, -0.4), (4.1, -1.4), (4.1, -2.6), (3.0, -3.5), (-4.1, -3.5)], body, OL, 0.04)
                cv.poly([(2.8, -2.0), (3.9, -2.0), (3.9, -2.55), (2.9, -3.3), (2.4, -3.3)], (60, 90, 130), OL, 0.02)
                cv.circ(3.9, -1.2, 0.14, (255, 240, 170), OL, 0.012, 12)
            else:
                _box(cv, -4.1, -0.4, 4.1, -3.5, body, OL, 0.04)
            _box(cv, -4.1, -1.0, 4.1 if j else 2.8, -1.3, (40, 120, 210), None, 0)
            for k in range(3):
                x = -3.2 + k * 2.3
                _box(cv, x, -1.7, x + 1.4, -2.9, (150, 196, 230), OL, 0.02)
            # door (two leaves)
            dx = 0.55 * door
            _box(cv, -0.55 - dx, -0.45, -dx, -3.1, (220, 224, 232), OL, 0.02)
            _box(cv, dx, -0.45, 0.55 + dx, -3.1, (220, 224, 232), OL, 0.02)
            if door > 0.05:
                _box(cv, -dx, -0.45, dx, -3.1, (250, 238, 200), None, 0)
            for wx in (-2.9, 2.9):
                cv.circ(wx, -0.3, 0.3, (60, 60, 66), OL, 0.02, 14)
            cv.pop()
    return fn


@element('turnstile')
def el_turnstile(e, t):
    """row of metro ticket gates at (x, D): n gates 1.1 m apart; flaps open at opens=[(t0, t1, gate_index)].
    A gate lane is the gap between two posts: lane k centre = x + (k - (n-1)/2) * 1.1. Solid posts."""
    n = e.get('n', 3)
    out = []
    for k in range(n + 1):
        px = e['x'] + (k - n / 2) * 1.1

        def fn(cv, g, px=px, k=k):
            frame(cv, px, e['D'])
            _box(cv, -0.15, 0, 0.15, -1.05, (200, 204, 212), OL, 0.02)
            _box(cv, -0.12, -0.85, 0.12, -1.0, (40, 40, 46), None, 0)
            go = any(a <= t < b and gi == k for (a, b, gi) in e.get('opens', []))
            cv.circ(0, -0.92, 0.04, (80, 230, 90) if go else (230, 60, 60), None, 0, 8)
            if k < n:
                op = any(a <= t < b and gi == k for (a, b, gi) in e.get('opens', []))
                L = 0.12 if op else 0.42
                cv.poly([(0.15, -0.55), (0.15 + L, -0.55), (0.15 + L, -0.8), (0.15, -0.8)], (240, 120, 60), OL, 0.012)
            cv.pop()
        out.append(('stand', e['D'], fn))
    return out


@element('metro_inside')
def el_metro_inside(e, t):
    """inside a metro carriage (fills the whole background): wall with big windows at depth D showing the city
    rushing past (speed m/s, 0 = standing), seats, grab poles; truck=[(t0, t1, x0, x1)] -> the ice cream truck is seen
    through the windows rolling along the road outside"""
    def fn(cv, g):
        D = e['D']
        sp = e.get('speed', 8.0)
        a = proj(-40, D, 9)
        b = proj(40, D, -1)
        cv.poly([(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])], (226, 232, 238), None, 0)
        # windows with the city outside
        for k in range(-5, 6):
            wx = k * 3.4
            frame(cv, wx, D)
            _box(cv, -1.4, -1.3, 1.4, -3.0, (150, 200, 236), OL, 0.04)
            cv.pop()
        # outside view: buildings + road (drawn clipped by window rectangles - drawn per window)
        for k in range(-5, 6):
            wx = k * 3.4
            frame(cv, wx, D)
            for j in range(-3, 4):
                bx = ((j * 1.1 - t * sp * 0.35) % 7.7) - 3.85
                if -1.4 < bx < 1.4:
                    hgt = 0.6 + ((j * 37) % 5) * 0.12
                    col = BLD_COLS[(j + k) % len(BLD_COLS)]
                    x0_, x1_ = max(-1.4, bx - 0.25), min(1.4, bx + 0.25)
                    if x1_ > x0_:
                        _box(cv, x0_, -1.75, x1_, -1.75 - hgt, col, None, 0)
            _box(cv, -1.4, -1.3, 1.4, -1.75, (120, 120, 128), None, 0)
            for (t0, t1, tx0, tx1) in e.get('truck', []):
                if t0 <= t < t1:
                    tx = lerp(tx0, tx1, (t - t0) / (t1 - t0)) - wx
                    if -0.75 < tx < 0.75:
                        cv.push(); cv.tr(tx, -1.32); cv.sc(0.22)
                        IT.draw_item(cv, 'icecream_truck', 0)
                        cv.pop()
            # window frame on top (hides the outside view overflow)
            cv.poly([(-1.7, -1.25), (1.7, -1.25), (1.7, -1.3), (-1.7, -1.3)], (226, 232, 238), None, 0)
            cv.poly([(-1.4, -1.3), (1.4, -1.3), (1.4, -3.0), (-1.4, -3.0)], None, (120, 130, 140), 0.08)
            cv.pop()
        # seats + poles
        for k in range(-5, 6):
            frame(cv, k * 3.4 + 1.7, D - 0.2)
            _box(cv, -0.8, -0.45, 0.8, -0.65, (40, 120, 210), OL, 0.02)
            _box(cv, -0.8, -0.65, 0.8, -1.2, (60, 140, 220), OL, 0.02)
            cv.pop()
        frame(cv, 0, D)
        cv.line([(-40, -3.6), (40, -3.6)], (190, 196, 204), 0.08)
        for k in range(-20, 21):
            cv.line([(k * 1.0, -3.6), (k * 1.0, -3.3)], (150, 150, 160), 0.02)
            cv.circ(k * 1.0, -3.22, 0.09, (250, 210, 40), None, 0, 10)
        cv.pop()
    out = [('stand', e['D'], fn)]
    for px in e.get('poles', [-4.0, 4.0]):
        def pole(cv, g, px=px):
            frame(cv, px, e.get('pole_D', 8.0))
            cv.line([(0, 0), (0, -6.0)], (220, 210, 120), 0.09)
            cv.pop()
        out.append(('stand', e.get('pole_D', 8.0), pole))
    return out


@element('mall_front')
def el_mall_front(e, t):
    """shopping-mall entrance (background facade at D): big glass front, MEGA MALL sign, automatic sliding doors at x
    opening at opens=[(t0, t1)]. Solid except the door gap."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        w = e.get('w', 16.0)
        _box(cv, -w / 2, 0.05, w / 2, -7.0, (236, 232, 226), OL, 0.04)
        for k in range(int(w / 1.6)):
            x = -w / 2 + 0.3 + k * 1.6
            if abs(x + 0.7) < 1.6:
                continue
            _box(cv, x, -0.3, x + 1.4, -4.2, (170, 214, 236), OL, 0.02)
        _box(cv, -w / 2, -4.5, w / 2, -5.6, (220, 70, 90), OL, 0.03)
        cv.text(0, -5.05, e.get('sign', 'MEGA MALL'), 0.8, (255, 240, 180))
        u = 0.0
        for (a, b) in e.get('opens', []):
            if a - 0.4 <= t < b + 0.4:
                u = clamp(min((t - a + 0.4) / 0.4, (b + 0.4 - t) / 0.4))
        _box(cv, -1.5, 0.05, 1.5, -3.2, (60, 60, 70), OL, 0.03)
        _box(cv, -1.4, 0.05, 1.4, -3.1, (250, 238, 210), None, 0)
        _box(cv, -1.4 - 1.3 * u, 0.05, -1.3 * u, -3.1, (180, 220, 240), OL, 0.02)
        _box(cv, 1.3 * u, 0.05, 1.4 + 1.3 * u, -3.1, (180, 220, 240), OL, 0.02)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('mall_wall')
def el_mall_wall(e, t):
    """inside a mall (fills the background at depth D): two floors of shop fronts with signs, a balcony railing at 4 m,
    ceiling lights and skylights"""
    def fn(cv, g):
        D = e['D']
        a = proj(-40, D, 40)
        b = proj(40, D, -1)
        cv.poly([(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])], (246, 238, 226), None, 0)
        frame(cv, 0, D)
        _box(cv, -40, -9.6, 40, -40, (236, 226, 212), None, 0)
        for k in range(-8, 9):
            _box(cv, k * 4.6 - 1.4, -10.2, k * 4.6 + 1.4, -11.4, (190, 226, 246), OL, 0.03)
        signs = e.get('signs', ['TOYS', 'SHOES', 'CAFE', 'BOOKS', 'SWEETS', 'SPORTS', 'MUSIC', 'FASHION'])
        cols = [(240, 120, 140), (90, 160, 230), (150, 110, 80), (90, 180, 120), (250, 170, 60), (140, 110, 210)]
        for fl in range(2):
            y0 = -fl * 4.4
            for k in range(-4, 5):
                x = k * 4.6
                c = cols[(k + fl * 3) % len(cols)]
                _box(cv, x - 2.1, y0, x + 2.1, y0 - 3.4, (200, 230, 244), OL, 0.03)
                _box(cv, x - 2.1, y0 - 3.4, x + 2.1, y0 - 4.0, c, OL, 0.03)
                cv.text(x, y0 - 3.7, signs[(k + 4 + fl * 5) % len(signs)], 0.34, (255, 255, 255))
                for j in range(3):
                    cv.circ(x - 1.2 + j * 1.2, y0 - 1.2 - (j % 2) * 0.4, 0.3, cols[(k + j) % len(cols)], OL, 0.015, 14)
            if fl == 0:
                _box(cv, -40, -4.0, 40, -4.4, (220, 214, 206), OL, 0.03)
                for k in range(-40, 41):
                    cv.line([(k * 1.0, -4.4), (k * 1.0, -5.3)], (190, 196, 204), 0.03)
                cv.line([(-40, -5.3), (40, -5.3)], (160, 166, 176), 0.06)
        for k in range(-6, 7):
            cv.ell(k * 3.4, -9.2, 0.6, 0.12, (255, 250, 220), OL, 0.015)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('plant_pot')
def el_plant_pot(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.poly([(-0.4, 0), (0.4, 0), (0.5, -0.7), (-0.5, -0.7)], (200, 120, 80), OL, 0.02)
        for k in range(7):
            a = -math.pi / 2 + (k - 3) * 0.32
            cv.ell(math.cos(a) * 0.5, -1.2 + math.sin(a) * 0.4, 0.14, 0.5, LEAF[k % 4], OL, 0.012, a + math.pi / 2)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('escalator')
def el_escalator(e, t):
    """moving staircase at (x, D) rising from x (ground) to x + dir*L (upper floor at 4 m); steps move up (move=+1) or
    down (move=-1). Characters ride it with rise()+slide() along the slope. Not solid (lane)."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        dr = e.get('dir', 1)
        L, H = e.get('L', 6.0), 4.0
        if dr < 0:
            cv.sc(-1, 1)
        side = (170, 176, 186)
        cv.poly([(-0.6, 0.05), (1.0, 0.05), (L + 0.6, -H), (L + 0.6, -H - 1.0), (L - 1.0, -H - 1.0), (-0.6, -1.0)], side, OL, 0.04)
        mv = e.get('move', 1) * dr
        n = 14
        for k in range(n + 1):
            u = ((k + (t * 0.6 * mv)) % n) / n
            x = lerp(0.4, L - 0.4, u)
            y = lerp(-0.1, -H - 0.1, u)
            cv.poly([(x - 0.25, y), (x + 0.25, y), (x + 0.25, y - 0.1), (x - 0.25, y - 0.1)], (80, 80, 90), None, 0)
        cv.line([(-0.6, -1.05), (0.6, -1.05), (L - 0.4, -H - 1.05), (L + 0.6, -H - 1.05)], (40, 40, 46), 0.1)
        cv.text(L * 0.5, -H * 0.5 - 0.6, '>' if mv > 0 else '<', 0.4, (250, 210, 40))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('ice_rink')
def el_ice_rink(e, t):
    """ice-skating rink inside the mall: smooth light-blue oval at (x, D) r x rd with skate lines and a low white
    board around it (ice, NOT water - you can stand on it)"""
    def fn(cv, g):
        x, D, r, rd = e['x'], e['D'], e.get('r', 6.0), e.get('rd', 2.2)
        cv.poly([proj(a, b)[:2] for a, b in circle_pts(x, D, 1, 64) and [(x + r * 1.04 * math.cos(q), D + rd * 1.04 * math.sin(q)) for q in [i * 2 * math.pi / 64 for i in range(64)]]],
                (250, 252, 255), None, 0)
        cv.poly([proj(x + r * math.cos(q), D + rd * math.sin(q))[:2] for q in [i * 2 * math.pi / 64 for i in range(64)]], (196, 228, 246), None, 0)
        cv.poly([proj(x + r * 0.6 * math.cos(q), D + rd * 0.55 * math.sin(q))[:2] for q in [i * 2 * math.pi / 48 for i in range(48)]], (214, 238, 252), None, 0)
        rng = random.Random(e['seed'])
        for k in range(14):
            a0 = rng.uniform(0, 6.28)
            rr = rng.uniform(0.3, 0.85)
            pts = [proj(x + r * rr * math.cos(a0 + q * 0.1), D + rd * rr * math.sin(a0 + q * 0.1))[:2] for q in range(10)]
            cv.line(pts, (240, 250, 255), 1.4, cap=False)
    return [('decal', e['D'] + e.get('rd', 2.2), fn)]


@element('carwash')
def el_carwash(e, t):
    """drive-through car wash tunnel along x (x0..x1) at depth D: back wall (D+1.4) with spinning brushes and a sign,
    front frame (D-1.6) with hanging strips; foam=[(t0, t1)] -> sprays + bubbles. Things at D pass between."""
    x0, x1, D = e['x0'], e['x1'], e['D']
    foam = any(a <= t < b for (a, b) in e.get('foam', []))

    def back(cv, g):
        frame(cv, (x0 + x1) / 2, D + 1.4)
        w = x1 - x0
        _box(cv, -w / 2, 0.05, w / 2, -4.2, (90, 160, 210), OL, 0.04)
        _box(cv, -w / 2 - 0.4, -4.2, w / 2 + 0.4, -5.2, (250, 210, 50), OL, 0.04)
        cv.text(0, -4.7, 'CAR WASH', 0.6, (40, 90, 160))
        for k in range(3):
            bx = -w / 2 + (k + 0.5) * w / 3
            _box(cv, bx - 0.55, -0.2, bx + 0.55, -3.6, (60, 200, 230), OL, 0.03)
            for j in range(9):
                yy = -0.4 - j * 0.38
                off = math.sin(t * 9 + j) * 0.25
                cv.line([(bx - 0.5 + off, yy), (bx + 0.5 + off, yy - 0.1)], (30, 150, 200), 0.06)
        if foam:
            for j in range(30):
                ph = (t * 0.8 + j / 30) % 1
                cv.circ(-w / 2 + (j * 0.77) % w, -3.8 + ph * 3.4, 0.15 + 0.1 * (j % 3), (250, 250, 255), OL, 0.01, 12)
        cv.pop()

    def front(cv, g):
        frame(cv, (x0 + x1) / 2, D - 1.6)
        w = x1 - x0
        for sx in (-1, 1):
            _box(cv, sx * w / 2 - 0.25, 0, sx * w / 2 + 0.25, -4.4, (60, 120, 180), OL, 0.04)
        _box(cv, -w / 2 - 0.25, -4.1, w / 2 + 0.25, -4.6, (60, 120, 180), OL, 0.04)
        if foam:
            for j in range(12):
                ph = (t * 1.3 + j / 12) % 1
                cv.circ(-w / 2 + 0.3 + (j * 1.37) % (w - 0.6), -4.0 + ph * 1.2, 0.12, (170, 220, 250), None, 0, 8)
        cv.pop()
    return [('stand', D + 1.4, back), ('stand', D - 1.6, front)]


@element('pier')
def el_pier(e, t):
    """wooden pier deck over the sea: x0..x1, D0..D1 (dry land - characters may stand on it), railing along the far
    edge D1 and along the end x1 (rail=True). Draw the sea first with river(D0, D1 big)."""
    x0, x1, D0, D1 = e.get('x0', -60.0), e['x1'], e.get('D0', 1.0), e['D1']
    out = []

    def deck(cv, g):
        ground_poly(cv, [(x0, D0), (x1, D0), (x1, D1), (x0, D1)], (196, 150, 100))
        D = D0 + 0.6
        while D < D1:
            cv.line([proj(x0, D)[:2], proj(x1, D)[:2]], (160, 116, 76), max(1.0, proj(0, D)[2] * 0.02), cap=False)
            D += 0.6
        cv.line([proj(x1, D0)[:2], proj(x1, D1)[:2]], (120, 84, 50), 3.0, cap=False)
    out.append(('decal', D1 + 0.5, deck))
    if e.get('rail', True):
        # railing along the pier end, cut into 1 m pieces so each piece sorts at its own depth
        for k in range(int(D1 - D0)):
            Da, Db = D0 + k, D0 + k + 1

            def piece(cv, g, Da=Da, Db=Db):
                frame(cv, x1 - 0.1, Db)
                cv.line([(0, 0), (0, -1.1)], (140, 96, 60), 0.07)
                cv.pop()
                for hh, w in ((1.1, 0.06), (0.6, 0.045)):
                    a, b = proj(x1 - 0.1, Da, hh), proj(x1 - 0.1, Db, hh)
                    cv.line([a[:2], b[:2]], (140, 96, 60), max(1.5, b[2] * w), cap=False)
            out.append(('stand', Db - 0.02, piece))
    return out


@element('ferris_wheel')
def el_ferris_wheel(e, t):
    """big turning Ferris wheel (radius r) on a stand at (x, D) with coloured gondolas; lit at night"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        r = e.get('r', 6.0)
        cy = -r - 1.4
        for sx in (-1, 1):
            cv.line([(sx * r * 0.5, 0), (0, cy)], (200, 70, 80), 0.18)
        cv.circ(0, cy, r, None, (220, 220, 230), 0.12, 60)
        cv.circ(0, cy, r * 0.96, None, (230, 230, 236), 0.05, 60)
        a0 = t * 0.18
        n = 10
        cols = [(240, 80, 90), (250, 200, 50), (80, 170, 240), (110, 200, 110), (200, 110, 220)]
        for k in range(n):
            a = a0 + k * 2 * math.pi / n
            px, py = math.cos(a) * r, cy + math.sin(a) * r
            cv.line([(0, cy), (px, py)], (210, 210, 220), 0.04)
            cv.line([(px, py), (px, py + 0.5)], (120, 120, 130), 0.04)
            cv.ell(px, py + 0.9, 0.55, 0.45, cols[k % 5], OL, 0.03)
            if _night(e):
                cv.circ(px, py, 0.14, (255, 240, 170), None, 0, 8)
        cv.circ(0, cy, 0.5, (200, 70, 80), OL, 0.04)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('stall')
def el_stall(e, t):
    """festival food stall: counter + striped canopy (col) + sign text. Solid."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        col = e.get('col', (230, 70, 80))
        _box(cv, -1.3, 0.05, 1.3, -1.1, (240, 220, 180), OL, 0.03)
        for sx in (-1, 1):
            cv.line([(sx * 1.2, -1.1), (sx * 1.2, -2.5)], (130, 90, 60), 0.07)
        for j in range(7):
            x = -1.5 + j * 3.0 / 7
            cv.poly([(x, -2.5), (x + 3.0 / 7, -2.5), (x + 3.0 / 7, -2.95), (x, -2.95)], col if j % 2 else (250, 250, 246), None, 0)
            cv.ell(x + 1.5 / 7, -2.5, 1.5 / 7, 0.12, col if j % 2 else (250, 250, 246), None, 0)
        cv.line([(-1.5, -2.95), (1.5, -2.95)], OL, 0.025)
        if e.get('sign'):
            cv.text(0, -0.55, e['sign'], 0.32, shade(col, 0.7))
        if _night(e):
            glow_at(cv, g, 0, -2.3, 0.35, (255, 220, 140))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('fireworks')
def el_fireworks(e, t):
    """firework bursts in the night sky: bursts=[(t, x, h, colour_index)] at far depth D (default 40)"""
    D = e.get('D', 40.0)

    def fn(cv, g):
        cols = [(255, 90, 90), (255, 220, 80), (110, 200, 255), (160, 255, 140), (240, 130, 255)]
        for (tb, x, h, ci) in e.get('bursts', []):
            u = t - tb
            if -0.8 < u < 0:
                # rocket trail going up
                p = proj(x, D, h + u * 12)
                cv.circ(p[0], p[1], max(3, p[2] * 0.2), (255, 240, 200), None, 0, 8)
            elif 0 <= u < 1.6:
                c = cols[ci % 5]
                p = proj(x, D, h)
                R = p[2] * (2.0 + 5.0 * math.sqrt(u / 1.6))
                fade = 1 - u / 1.6
                for k in range(18):
                    a = k * math.pi / 9
                    q = (p[0] + math.cos(a) * R, p[1] + math.sin(a) * R + u * u * p[2] * 1.2)
                    q2 = (p[0] + math.cos(a) * R * 0.75, p[1] + math.sin(a) * R * 0.75 + u * u * p[2] * 1.0)
                    cv.line([q2, q], c, max(1.5, p[2] * 0.12 * fade), cap=False)
                    cv.circ(q[0], q[1], max(2.0, p[2] * 0.22 * fade), (255, 250, 230), None, 0, 8)
                if u < 0.25:
                    cv.circ(p[0], p[1], p[2] * 1.2 * (1 - u * 4), (255, 250, 220), None, 0, 16)
    return [('stand', D, fn)]


# ======================================================================= cloud kingdom kit (EP015)
def _win(t, wins):
    for w in wins or ():
        if w[0] <= t < w[1]:
            return w
    return None


def _grow(t, w, dur=None):
    """0..1 progress of a (t0, t1) window (1 after it)"""
    if not w:
        return 0.0
    a, b = w[0], w[1]
    return clamp((t - a) / max(1e-6, b - a))


# ---------------------------------------------------------------- dry jungle
@element('cracks')
def el_cracks(e, t):
    """cracked dry earth patch (decal) x, D, r; wet=t -> darkens and the cracks fade (rain)"""
    def fn(cv, g):
        r = e.get('r', 2.0)
        rng = random.Random(e['seed'])
        wet = clamp((t - e['wet']) / 3.0) if e.get('wet') is not None else 0.0
        col = mix((150, 112, 70), (110, 90, 60), wet)
        for k in range(14):
            x0 = e['x'] + rng.uniform(-r, r)
            D0 = e['D'] + rng.uniform(-r * 0.45, r * 0.45)
            pts = [(x0, D0)]
            for j in range(4):
                x0 += rng.uniform(-0.5, 0.5)
                D0 += rng.uniform(-0.25, 0.25)
                pts.append((x0, D0))
            P = [proj(x, D)[:2] for x, D in pts]
            cv.line(P, mix(col, (150, 120, 80), wet), max(1.0, proj(x0, D0)[2] * 0.03 * (1 - wet * 0.7)))
    return [('decal', e['D'] + 0.3, fn)]


@element('dry_tree')
def el_dry_tree(e, t):
    """thirsty bare tree with a few brown leaves (solid r 0.4); green=t -> a big green crown grows back in 2.5 s"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        tc = (120, 86, 56)
        cv.poly([(-0.32, 0.02), (0.32, 0.02), (0.18, -2.6), (-0.18, -2.6)], tc, OL, 0.03)
        for (sx, y0, x1, y1) in ((-1, -2.2, -1.4, -3.4), (1, -2.4, 1.3, -3.6), (-1, -2.6, -0.5, -3.9), (1, -2.0, 1.6, -2.8)):
            cv.line([(0, y0), (x1, y1)], tc, 0.12)
            cv.line([(x1 * 0.7, (y0 + y1) / 2 - 0.2), (x1 * 0.9, y1 - 0.4)], tc, 0.06)
        u = clamp((t - e['green']) / 2.5) if e.get('green') is not None else 0.0
        if u > 0:
            for j, (ox, oy, r) in enumerate(((-1.2, -3.4, 1.1), (1.2, -3.5, 1.2), (0, -4.1, 1.4), (-0.4, -3.0, 0.9), (0.6, -3.0, 0.9))):
                cv.circ(ox, oy, r * u, LEAF[j % 4], OL, 0.03, 20)
            for j in range(5):
                if u > 0.8:
                    cv.circ(-1.0 + j * 0.5, -3.2 - (j % 2) * 0.7, 0.12, (240, 110, 130), OL, 0.012, 10)
        else:
            rng = random.Random(e['seed'])
            for k in range(6):
                cv.ell(rng.uniform(-1.3, 1.3), rng.uniform(-3.7, -2.6), 0.13, 0.07, (170, 120, 60), OL, 0.01, rng.uniform(-1, 1))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('wilt')
def el_wilt(e, t):
    """small plant: drooping and brown, green=t -> stands up green in 2 s. plant='banana'|'flower'|'bush'"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        u = clamp((t - e['green']) / 2.0) if e.get('green') is not None else 0.0
        kind = e.get('plant', 'banana')
        stem = mix((150, 120, 70), (80, 140, 60), u)
        leaf = mix((176, 140, 70), (70, 170, 70), u)
        if kind == 'banana':
            cv.poly([(-0.12, 0.02), (0.12, 0.02), (0.08, -1.6), (-0.08, -1.6)], stem, OL, 0.02)
            for j, sx in enumerate((-1, 1, -1, 1)):
                droop = lerp(1.2, 0.2, u)
                tip = (sx * (0.9 - 0.1 * j), -1.6 + droop * 0.9 - 0.25 * j)
                cv.poly(qbez((0, -1.55), (sx * 0.5, -2.1 + droop * 0.6), tip, 10) + qbez(tip, (sx * 0.4, -1.8 + droop * 0.7), (0, -1.45), 10),
                        shade(leaf, 1 + 0.06 * j), OL, 0.016)
            if u > 0.5:
                for k in range(4):
                    cv.ell(0.22 + 0.05 * k, -1.3 + k * 0.06, 0.05, 0.12, (250, 210, 60), OL, 0.008, -0.6)
        elif kind == 'flower':
            bend = lerp(0.6, 0.0, u)
            top = (bend * 0.35, -0.6 + bend * 0.25)
            cv.line(qbez((0, 0), (0, -0.4), top, 8), stem, 0.035)
            fc = mix((150, 110, 80), (240, 90, 140), u)
            for k in range(5):
                a = k * 1.256
                cv.circ(top[0] + math.cos(a) * 0.08, top[1] + math.sin(a) * 0.08, 0.06, fc, OL, 0.008, 10)
            cv.circ(top[0], top[1], 0.05, (250, 210, 60), OL, 0.008, 10)
        else:
            for k in range(5):
                a = -0.9 + k * 0.45
                cv.line(qbez((0, 0), (math.sin(a) * 0.2, -0.3), (math.sin(a) * (0.5 + 0.2 * (1 - u)), -0.55 * (0.5 + 0.5 * u)), 8), leaf, 0.05)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('riverbed')
def el_riverbed(e, t):
    """empty cracked river bed across the scene from D0 to D1 (decal); fill=(t0, t1) -> water flows in from the left
    and it becomes a moving river (flow). Counts as WATER for the logic check once it fills."""
    def fn(cv, g):
        D0, D1 = e['D0'], e['D1']
        ground_poly(cv, [(-60, D0 - 0.3), (60, D0 - 0.3), (60, D1 + 0.3), (-60, D1 + 0.3)], (176, 140, 92))
        ground_poly(cv, [(-60, D0), (60, D0), (60, D1), (-60, D1)], (150, 116, 76))
        rng = random.Random(e['seed'])
        for k in range(26):
            x = rng.uniform(-25, 25)
            D = rng.uniform(D0 + 0.2, D1 - 0.2)
            cv.line([proj(x, D)[:2], proj(x + rng.uniform(0.3, 0.9), D + rng.uniform(-0.2, 0.2))[:2]], (110, 84, 56), max(1.0, proj(x, D)[2] * 0.025))
        fw = e.get('fill')
        if fw and t >= fw[0]:
            u = clamp((t - fw[0]) / max(0.1, fw[1] - fw[0]))
            xr = lerp(-30, 60, u)
            pts = [(-60, D0), (xr, D0)] + [(xr + 0.6 * math.sin(k * 1.3 + t * 3), lerp(D0, D1, k / 6)) for k in range(7)] + [(-60, D1)]
            ground_poly(cv, pts, (74, 152, 204))
            fl = e.get('flow', 0.9)
            for k in range(50):
                x = ((rng.uniform(-30, 30) + t * fl * 2.0) % 60) - 30
                if x > xr:
                    continue
                D = rng.uniform(D0 + 0.15, D1 - 0.15)
                cv.line([proj(x, D)[:2], proj(x + 0.5, D)[:2]], (214, 238, 252), max(1.0, proj(x, D)[2] * 0.03), cap=False)
    return [('decal', e['D1'] + 0.5, fn)]


@element('puddle')
def el_puddle(e, t):
    """rain puddle (decal) that grows during grow=(t0, t1); rain ripples while it rains (ripple=[(t0,t1)])"""
    def fn(cv, g):
        u = _grow(t, e.get('grow')) if e.get('grow') else 1.0
        if u <= 0:
            return
        r = e.get('r', 0.8) * u
        ground_poly(cv, circle_pts(e['x'], e['D'], r, 30) and [(e['x'] + r * math.cos(a), e['D'] + r * 0.45 * math.sin(a)) for a in [i * math.pi / 15 for i in range(30)]],
                    (110, 170, 214))
        if _win(t, e.get('ripple')):
            rng = random.Random(e['seed'])
            for k in range(5):
                ph = (t * 1.4 + k * 0.21) % 1.0
                cx, cD = e['x'] + rng.uniform(-r * 0.6, r * 0.6), e['D'] + rng.uniform(-r * 0.2, r * 0.2)
                cv.line([proj(cx + ph * 0.3 * math.cos(a), cD + ph * 0.12 * math.sin(a))[:2] for a in [i * math.pi / 8 for i in range(17)]],
                        mix((220, 240, 255), (110, 170, 214), ph), 1.2)
    return [('decal', e['D'] + 0.5, fn)]


# ---------------------------------------------------------------- cloud city
CLOUD_W = (252, 250, 255)
CLOUD_S = (226, 222, 244)


def puff_blob(cv, puffs, col=CLOUD_W, ol=True, w=0.03):
    if ol:
        for (ox, oy, r) in puffs:
            cv.circ(ox, oy, r + w, OL, None, 0, 22)
    for (ox, oy, r) in puffs:
        cv.circ(ox, oy, r, col, None, 0, 22)


@element('cloud_castle')
def el_cloud_castle(e, t):
    """fluffy cloud palace: cloud towers with blue cone roofs, golden flags and round windows (background, D 16-30)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        roof = e.get('roof', (110, 150, 230))
        for (tx, th, tw) in ((-3.2, 5.0, 1.0), (3.2, 5.4, 1.0), (0.0, 7.6, 1.4), (-1.7, 4.0, 0.9), (1.8, 4.2, 0.9)):
            cv.poly([(tx - tw, 0.05), (tx + tw, 0.05), (tx + tw, -th), (tx - tw, -th)], CLOUD_W, OL, 0.035)
            puff_blob(cv, [(tx - tw * 0.8, -th, tw * 0.45), (tx, -th - 0.1, tw * 0.55), (tx + tw * 0.8, -th, tw * 0.45)])
            cv.poly([(tx - tw * 0.95, -th - 0.3), (tx + tw * 0.95, -th - 0.3), (tx, -th - 2.0 - tw)], roof, OL, 0.03)
            cv.line([(tx, -th - 2.0 - tw), (tx, -th - 2.7 - tw)], (120, 90, 60), 0.05)
            wv = math.sin(t * 4 + tx) * 0.1
            cv.poly([(tx, -th - 2.7 - tw), (tx + 0.7, -th - 2.55 - tw + wv), (tx, -th - 2.4 - tw)], (250, 200, 50), OL, 0.015)
            for k in range(2):
                cv.circ(tx, -th * (0.35 + 0.35 * k), tw * 0.28, (120, 170, 230), OL, 0.02, 16)
                cv.circ(tx - tw * 0.08, -th * (0.35 + 0.35 * k) - tw * 0.08, tw * 0.08, (230, 244, 255), None, 0, 8)
        cv.poly(ell_pts(0, 0.05, 1.0, 1.7, 0, 24, math.pi, 2 * math.pi) + [(1.0, 0.05), (-1.0, 0.05)], (250, 210, 120), OL, 0.03)
        puff_blob(cv, [(-4.5 + k * 1.5, 0.1 - (k % 2) * 0.2, 0.8) for k in range(7)])
        cv.pop()
    return [('stand', e['D'], fn)]


@element('cloud_house')
def el_cloud_house(e, t):
    """little round cloud house with a coloured door + window (solid r 1.3)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        dc = e.get('door', (250, 160, 190))
        puff_blob(cv, [(-1.0, -0.8, 0.8), (1.0, -0.8, 0.8), (0, -1.5, 1.1), (-0.5, -0.5, 0.7), (0.5, -0.5, 0.7), (0, -2.4, 0.6)])
        cv.poly(ell_pts(0, 0.02, 0.4, 0.9, 0, 18, math.pi, 2 * math.pi) + [(0.4, 0.02), (-0.4, 0.02)], dc, OL, 0.02)
        cv.circ(0.22, -0.4, 0.05, (250, 210, 60), None, 0, 8)
        cv.circ(-0.85, -1.2, 0.3, (130, 180, 236), OL, 0.02, 16)
        cv.line([(-1.15, -1.2), (-0.55, -1.2)], OL, 0.015)
        if e.get('lit'):
            glow_at(cv, g, -0.85, -1.2, 0.5, (255, 230, 150))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('cloud_tramp')
def el_cloud_tramp(e, t):
    """bouncy cloud cushion (top at h 0.45); bounce=[(t0,t1)] squashes it. Characters hop on it (rise to h 0.45)."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        sq = 1.0
        w = _win(t, e.get('bounce'))
        if w:
            u = (t - w[0]) / (w[1] - w[0])
            sq = 1 - 0.35 * math.sin(math.pi * u)
        cv.push()
        cv.sc(1 + (1 - sq) * 0.4, sq)
        col = e.get('color', (250, 236, 250))
        puff_blob(cv, [(-1.0, -0.25, 0.35), (-0.5, -0.32, 0.4), (0.0, -0.34, 0.42), (0.5, -0.32, 0.4), (1.0, -0.25, 0.35)], col)
        cv.ell(0, -0.45, 1.05, 0.12, shade(col, 1.04), None, 0)
        cv.pop()
        cv.pop()
    return [('stand', e['D'], fn)]


@element('rain_fountain')
def el_rain_fountain(e, t):
    """cloud-city fountain: a small happy cloud on a pillar rains into a round basin (solid r 0.8)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        on = e.get('dry') is None or t >= e['dry']
        if e.get('dry') is not None and e.get('wet') is not None:
            on = t >= e['wet']
        cv.ell(0, -0.1, 1.0, 0.28, (230, 226, 246), OL, 0.025)
        cv.ell(0, -0.22, 0.85, 0.18, (120, 180, 230) if on else (210, 206, 226), None, 0)
        cv.poly([(-0.12, -0.25), (0.12, -0.25), (0.1, -2.0), (-0.1, -2.0)], (236, 232, 250), OL, 0.02)
        puff_blob(cv, [(-0.45, -2.3, 0.3), (0, -2.5, 0.42), (0.45, -2.3, 0.3)], (252, 252, 255) if on else (196, 196, 210))
        cv.circ(-0.13, -2.45, 0.04, OL, None, 0, 8)
        cv.circ(0.13, -2.45, 0.04, OL, None, 0, 8)
        if on:
            cv.line(qbez((-0.12, -2.3), (0, -2.22), (0.12, -2.3), 6), OL, 0.02)
            for k in range(10):
                x = -0.5 + k * 0.11
                ph = (t * 2.0 + k * 0.37) % 1.0
                y = -2.2 + ph * 1.9
                cv.line([(x, y), (x, y + 0.12)], (110, 170, 236), 0.025)
        else:
            cv.line(qbez((-0.12, -2.25), (0, -2.33), (0.12, -2.25), 6), OL, 0.02)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('cloud_arch')
def el_cloud_arch(e, t):
    """big puffy cloud gate with a sign (solid at the two legs, x +- 2.2)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        for sx in (-1, 1):
            cv.poly([(sx * 2.2 - 0.45, 0.05), (sx * 2.2 + 0.45, 0.05), (sx * 2.2 + 0.35, -3.2), (sx * 2.2 - 0.35, -3.2)], CLOUD_W, OL, 0.03)
            puff_blob(cv, [(sx * 2.2, -0.2, 0.55)])
        puff_blob(cv, [(-2.3 + k * 0.77, -3.6 - 0.35 * math.sin(math.pi * k / 6), 0.6) for k in range(7)])
        txt = e.get('text', 'CLOUD CITY')
        cv.poly([(-1.7, -3.4), (1.7, -3.4), (1.7, -4.1), (-1.7, -4.1)], (130, 180, 240), OL, 0.025)
        cv.text(0, -3.75, txt, min(0.36, 3.0 / max(1, len(txt)) * 1.2), (255, 255, 255))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('sky_gap')
def el_sky_gap(e, t):
    """hole in the cloud floor (decal): blue sky and the tiny green jungle far below. Open sky for the logic check."""
    def fn(cv, g):
        r, rd = e.get('r', 2.0), e.get('rd', 0.9)
        pts = [(e['x'] + r * math.cos(a), e['D'] + rd * math.sin(a)) for a in [i * math.pi / 20 for i in range(40)]]
        ground_poly(cv, pts, (150, 200, 240))
        in_ = [(e['x'] + r * 0.75 * math.cos(a), e['D'] + rd * 0.6 * math.sin(a) + rd * 0.15) for a in [i * math.pi / 20 for i in range(40)]]
        ground_poly(cv, in_, (110, 170, 90) if not e.get('dry') else (190, 160, 100))
        rng = random.Random(e['seed'])
        for k in range(9):
            a = rng.uniform(0, 2 * math.pi)
            q = rng.uniform(0, 0.6)
            x, D = e['x'] + r * q * math.cos(a), e['D'] + rd * q * math.sin(a) * 0.6 + rd * 0.15
            P = proj(x, D)
            cv.circ(P[0], P[1], max(1.0, P[2] * 0.08), (60, 120, 60) if not e.get('dry') else (140, 110, 70), None, 0, 8)
        for k in range(40):
            a = k * math.pi / 20
            P = proj(e['x'] + r * math.cos(a), e['D'] + rd * math.sin(a))
            cv.circ(P[0], P[1] - P[2] * 0.05, P[2] * 0.22, CLOUD_W, None, 0, 12)
    return [('decal', e['D'] + e.get('rd', 0.9) + 0.2, fn)]


@element('cloud_bridge')
def el_cloud_bridge(e, t):
    """thin fluffy cloud bridge from x0 to x1 at depth D (walkable over a sky_gap); wobble=[(t0,t1)]"""
    def fn(cv, g):
        x0, x1, D, w = e['x0'], e['x1'], e['D'], e.get('w', 1.2)
        wb = 0.05 * math.sin(t * 10) if _win(t, e.get('wobble')) else 0.0
        n = int((x1 - x0) / 0.35) + 1
        for k in range(n + 1):
            x = x0 + (x1 - x0) * k / n
            P = proj(x, D + wb, 0)
            cv.circ(P[0], P[1], P[2] * w * 0.42, OL, None, 0, 14)
        for k in range(n + 1):
            x = x0 + (x1 - x0) * k / n
            P = proj(x, D + wb, 0)
            cv.circ(P[0], P[1], P[2] * w * 0.4, CLOUD_W, None, 0, 14)
    return [('decal', e['D'] + e.get('w', 1.2), fn)]


# ---------------------------------------------------------------- black hill + cave
@element('rock_cave_mouth')
def el_rock_cave_mouth(e, t):
    """dark-grey rocky cliff with a big black cave entrance (background-ish, D 12-20, solid wide)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        rc = (92, 88, 100)
        cv.poly([(-9, 0.05), (-8, -4.5), (-5.5, -7.2), (-2, -8.6), (2.4, -8.2), (5.8, -6.6), (8.4, -4.2), (9.4, 0.05)], rc, OL, 0.05)
        for (ox, oy, r) in ((-6, -2.4, 1.6), (6.2, -2.6, 1.8), (-3.8, -6.0, 1.4), (3.6, -6.1, 1.5)):
            cv.line(qbez((ox - r, oy + r * 0.3), (ox, oy - r * 0.4), (ox + r, oy + r * 0.2), 10), shade(rc, 0.82), 0.06)
        cv.poly(ell_pts(0, 0.05, 2.7, 3.7, 0, 30, math.pi, 2 * math.pi) + [(2.7, 0.05), (-2.7, 0.05)], (16, 12, 24), OL, 0.04)
        cv.poly(ell_pts(0, 0.05, 1.8, 2.7, 0, 24, math.pi, 2 * math.pi) + [(1.8, 0.05), (-1.8, 0.05)], (8, 6, 14), None, 0)
        for j in range(7):
            ix = -2.1 + j * 0.7
            yy = -3.7 * math.sqrt(max(0, 1 - (ix / 2.7) ** 2))
            cv.poly([(ix - 0.15, yy), (ix + 0.15, yy), (ix, yy + 0.45 + 0.2 * (j % 2))], shade(rc, 0.8), OL, 0.012)
        # moss + a crystal glint from inside
        for k in range(5):
            cv.ell(-7 + k * 3.4, -0.2, 0.9, 0.25, (90, 130, 70), None, 0)
        pul = 0.6 + 0.4 * math.sin(t * 1.6)
        glow_at(cv, g, 0, -1.0, 0.45 * pul, (170, 110, 255))
        cv.pop()
    return [('stand', e['D'], fn)]


CRYS = [(150, 110, 255), (90, 200, 255), (255, 120, 210), (120, 240, 200)]


def crystal_cluster(cv, g, sc_, col, t, seed):
    rng = random.Random(seed)
    for k in range(5):
        a = -0.6 + k * 0.3 + rng.uniform(-0.1, 0.1)
        L = (0.9 + rng.uniform(0, 0.9)) * (1.3 if k == 2 else 1.0)
        w = 0.16 + rng.uniform(0, 0.06)
        bx = (k - 2) * 0.15
        tip = (bx + math.sin(a) * L, -math.cos(a) * L)
        ca, sa = math.cos(a), math.sin(a)
        pts = [(bx - w * ca, -w * sa * 0.2), (bx + w * ca, w * sa * 0.2), (tip[0] + w * ca * 0.8, tip[1] + w * 0.4), tip, (tip[0] - w * ca * 0.8, tip[1] + w * 0.4)]
        cv.poly(pts, mix(col, (255, 255, 255), 0.15 + 0.1 * (k % 2)), shade(col, 0.6), 0.02)
        cv.line([(bx, 0), (tip[0] - w * ca * 0.3, tip[1] + w * 0.4)], mix(col, (255, 255, 255), 0.6), 0.03)
    pul = 0.7 + 0.3 * math.sin(t * 1.5 + seed)
    glow_at(cv, g, 0, -0.8, 0.38 * pul, col)


@element('crystal')
def el_crystal(e, t):
    """glowing crystal cluster (solid r 0.4*scale); color index or rgb"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        col = e.get('color', 0)
        col = CRYS[col % 4] if isinstance(col, int) else col
        crystal_cluster(cv, g, s, col, t, e['seed'])
        cv.pop()
    return [('stand', e['D'], fn)]


@element('stalagmite')
def el_stalagmite(e, t):
    """rock spike rising from the cave floor (solid r 0.35)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        h = e.get('h', 1.6)
        rc = (110, 94, 118)
        cv.poly([(-0.45, 0.03), (0.45, 0.03), (0.12, -h * 0.8), (0.0, -h), (-0.14, -h * 0.75)], rc, OL, 0.025)
        cv.line([(-0.15, -0.1), (-0.05, -h * 0.7)], shade(rc, 1.2), 0.05)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('cave_back')
def el_cave_back(e, t):
    """back wall of the crystal cave (place far, D 15-22): rock wall, glowing crystal veins, a ceiling band with
    stalactites at the top and water drops falling from them"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        rc = (66, 54, 88)
        cv.poly([(-45, 0.05), (45, 0.05), (45, -30), (-45, -30)], rc, None, 0)
        rng = random.Random(e['seed'])
        for k in range(26):
            cv.circ(rng.uniform(-30, 30), rng.uniform(-9, -1), rng.uniform(1.0, 3.0), shade(rc, rng.uniform(0.9, 1.15)), None, 0, 18)
        for k in range(e.get('veins', 9)):
            x = -24 + k * 6 + rng.uniform(-1, 1)
            y = -rng.uniform(1.0, 6.0)
            cv.push(); cv.tr(x, y); cv.sc(rng.uniform(0.8, 1.4))
            crystal_cluster(cv, g, 1.0, CRYS[k % 4], t, e['seed'] + k)
            cv.pop()
        cy = -e.get('ceil', 9.5)
        cv.poly([(-45, cy), (45, cy), (45, -30), (-45, -30)], shade(rc, 0.7), None, 0)
        for j in range(44):
            ix = -30 + j * 1.4
            L = 0.8 + 1.6 * ((j * 7 + 3) % 5) / 5
            cv.poly([(ix - 0.35, cy), (ix + 0.35, cy), (ix + 0.05, cy + L)], shade(rc, 0.85), OL, 0.03)
            if j % 5 == 2:
                ph = (t * 0.5 + j * 0.13) % 1.0
                cv.ell(ix + 0.05, cy + L + ph * (-cy - L), 0.08, 0.14, (150, 210, 250), None, 0)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('ceiling_rock')
def el_ceiling_rock(e, t):
    """low rock overhang (bats hang from its underside at height h); w = half width"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        h, w = e.get('h', 3.2), e.get('w', 2.5)
        rc = (66, 54, 88)
        cv.poly([(-w, -h), (-w * 0.6, -h + 0.25), (w * 0.6, -h + 0.25), (w, -h), (w * 1.6, -h - 8), (-w * 1.6, -h - 8)], rc, OL, 0.03)
        for k in range(int(w * 2)):
            ix = -w + 0.4 + k * 1.0
            cv.poly([(ix - 0.18, -h), (ix + 0.18, -h), (ix, -h + 0.35 + 0.2 * (k % 2))], shade(rc, 0.9), OL, 0.015)
        cv.pop()
    return [('stand', e['D'] + 0.02, fn)]


@element('boulder_wall')
def el_boulder_wall(e, t):
    """huge round boulder blocking a hollow in the cave wall (r 1.7*scale). wobble=[(t0,t1)] shakes it,
    roll=(t0, t1, dx) rolls it sideways out of the way (it turns while it rolls), stays at the end."""
    def fn(cv, g):
        s = e.get('scale', 1.0)
        x = e['x']
        rot = 0.0
        rl = e.get('roll')
        if rl and t >= rl[0]:
            u = sstep(clamp((t - rl[0]) / (rl[1] - rl[0])))
            x += rl[2] * u
            rot = rl[2] * u / (1.7 * s)
        dx = math.sin(t * 40) * 0.05 if _win(t, e.get('wobble')) else 0.0
        frame(cv, x + dx, e['D'])
        cv.sc(s)
        cv.tr(0, -1.6)
        cv.rot(rot)
        rc = (100, 86, 108)
        cv.ell(0, 0, 1.75, 1.65, rc, OL, 0.04)
        for (ox, oy, r) in ((-0.6, -0.5, 0.35), (0.5, 0.4, 0.3), (0.7, -0.7, 0.2), (-0.3, 0.8, 0.22)):
            cv.circ(ox, oy, r, shade(rc, 0.85), None, 0, 14)
        cv.line([(-1.2, -0.6), (-0.4, -1.3)], shade(rc, 1.2), 0.08)
        for (ox, oy) in ((0.1, 0.0), (0.9, 0.9)):
            cv.line([(ox, oy), (ox + 0.4, oy + 0.2), (ox + 0.3, oy + 0.6)], shade(rc, 0.7), 0.03)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('hollow')
def el_hollow(e, t):
    """dark round chamber in the cave wall (behind the boulder); glow=True -> soft blue glow of trapped clouds"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        cv.poly(ell_pts(0, 0.05, 3.2, 3.4, 0, 30, math.pi, 2 * math.pi) + [(3.2, 0.05), (-3.2, 0.05)], (26, 20, 40), OL, 0.04)
        cv.poly(ell_pts(0, 0.05, 2.6, 2.8, 0, 26, math.pi, 2 * math.pi) + [(2.6, 0.05), (-2.6, 0.05)], (40, 34, 64), None, 0)
        if e.get('glow'):
            glow_at(cv, g, 0, -3.0, 0.35, (150, 190, 255))
        cv.pop()
    return [('stand', e['D'], fn)]


# ======================================================================= mystery letter kit (EP016)
LOG_W = (156, 102, 60)


@element('post_office')
def el_post_office(e, t):
    """two-storey log cabin POST OFFICE with a FLAT roof deck (stand on it at h = 2.6*scale, D - 0.15) and a sloping
    lean-to roof on the right (from x+2.2, h 2.6 down to x+3.7, h 1.25 - slide down it). Solid r 2.2. lit=True glows."""
    sc = e.get('scale', 1.0)

    def body(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(sc)
        wood = LOG_W
        cv.poly([(-2.2, 0.02), (2.2, 0.02), (2.2, -2.6), (-2.2, -2.6)], wood, OL, 0.03)
        for k in range(9):
            y = -0.15 - k * 0.28
            cv.line([(-2.18, y), (2.18, y)], shade(wood, 0.78), 0.035)
            for sx in (-2.25, 2.25):
                cv.circ(sx, y, 0.13, shade(wood, 1.15), OL, 0.012, 10)
        # lean-to roof on the right
        cv.poly([(2.2, -2.6), (3.8, -1.2), (3.8, -1.05), (2.2, -2.42)], (176, 64, 52), OL, 0.025)
        cv.poly([(2.25, -2.4), (3.6, -1.22), (3.6, 0.02), (2.25, 0.02)], shade(wood, 0.9), OL, 0.025)
        # door + windows + sign
        cv.poly([(-0.45, 0.02), (0.45, 0.02), (0.45, -1.4), (-0.45, -1.4)], (100, 62, 36), OL, 0.025)
        cv.circ(0.28, -0.7, 0.05, (230, 190, 80), None, 0, 8)
        lit = e.get('lit', False)
        for wx in (-1.35, 1.35):
            col = (255, 214, 120) if lit else (150, 200, 230)
            cv.poly([(wx - 0.4, -0.75), (wx + 0.4, -0.75), (wx + 0.4, -1.4), (wx - 0.4, -1.4)], col, OL, 0.025)
            cv.line([(wx, -0.75), (wx, -1.4)], OL, 0.02)
            if lit:
                glow_at(cv, g, wx, -1.1, 0.7, (255, 200, 110))
        cv.poly([(-1.3, -1.75), (1.3, -1.75), (1.3, -2.25), (-1.3, -2.25)], (60, 110, 200), OL, 0.02)
        cv.text(0, -2.0, e.get('text', 'POST OFFICE'), 0.24, (255, 250, 230))
        # roof deck edge
        cv.poly([(-2.35, -2.6), (2.35, -2.6), (2.35, -2.72), (-2.35, -2.72)], shade(wood, 0.7), OL, 0.02)
        # flag pole + red mailbox on the roof (back)
        cv.line([(-1.9, -2.7), (-1.9, -4.3)], (120, 120, 126), 0.05)
        wv = math.sin(t * 4) * 0.1
        cv.poly([(-1.9, -4.3), (-1.1, -4.12 + wv), (-1.9, -3.9)], (226, 50, 60), OL, 0.012)
        cv.pop()

    def rail(cv, g):
        frame(cv, e['x'], e['D'] - 0.3)
        cv.sc(sc)
        rc = shade(LOG_W, 0.8)
        cv.line([(-2.2, -3.02), (2.2, -3.02)], rc, 0.07)
        for k in range(9):
            xx = -2.2 + k * 0.55
            if 0.2 < xx < 1.2 and e.get('gap', True):
                continue
            cv.line([(xx, -2.66), (xx, -3.02)], rc, 0.05)
        cv.pop()
    return [('stand', e['D'], body), ('stand', e['D'] - 0.3, rail)]


@element('dam')
def el_dam(e, t):
    """beaver dam: a wall of logs, sticks and mud (x +- w, height h) behind a pond. leak=[(t0,t1)] -> a water jet
    sprays out of a hole forward (towards the camera). Solid."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        w, h = e.get('w', 3.5), e.get('h', 1.3)
        rng = random.Random(e['seed'])
        cv.poly([(-w, 0.05), (w, 0.05), (w * 0.9, -h), (-w * 0.9, -h)], (120, 84, 54), OL, 0.03)
        for k in range(16):
            y = -rng.uniform(0.1, h - 0.1)
            x0 = rng.uniform(-w, w * 0.3)
            cv.line([(x0, y), (x0 + rng.uniform(0.8, 1.8), y + rng.uniform(-0.2, 0.2))], LOG_W if k % 2 else shade(LOG_W, 0.8), 0.09)
        for k in range(10):
            cv.ell(rng.uniform(-w, w), -rng.uniform(0.1, h), 0.25, 0.1, (96, 70, 46), None, 0)
        lk = _win(t, e.get('leak'))
        if lk:
            hx = e.get('hole', 0.6)
            cv.circ(hx, -h * 0.55, 0.12, (40, 30, 24), None, 0, 10)
            for k in range(9):
                ph = (t * 3.0 + k / 9) % 1.0
                cv.circ(hx + ph * 0.6, -h * 0.55 + ph * ph * 0.9 - ph * 0.5, 0.05 + 0.04 * ph, (170, 214, 245), (90, 150, 210), 0.006, 8)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('lodge')
def el_lodge(e, t):
    """beaver lodge: dome of sticks with a little door (solid r 1.5)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        cv.poly(ell_pts(0, 0.05, 1.6, 1.4, 0, 26, math.pi, 2 * math.pi) + [(1.6, 0.05), (-1.6, 0.05)], (126, 88, 56), OL, 0.03)
        rng = random.Random(e['seed'])
        for k in range(22):
            a = rng.uniform(math.pi * 1.05, math.pi * 1.95)
            q = rng.uniform(0.3, 0.95)
            x0, y0 = math.cos(a) * 1.6 * q, math.sin(a) * 1.4 * q
            cv.line([(x0 - 0.3, y0 + 0.05), (x0 + 0.3, y0 - 0.05)], LOG_W if k % 2 else shade(LOG_W, 0.75), 0.06)
        cv.poly(ell_pts(0, 0.05, 0.42, 0.55, 0, 16, math.pi, 2 * math.pi) + [(0.42, 0.05), (-0.42, 0.05)], (60, 40, 28), OL, 0.02)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('hollow_tree')
def el_hollow_tree(e, t):
    """fat old tree with round holes (squirrel houses): holes at (dx, h) list; door=True adds a round door at the bottom.
    shake=[(t0,t1)] wobbles the crown. Solid r 0.9*scale."""
    def fn(cv, g):
        sh = math.sin(t * 40) * 0.04 if _win(t, e.get('shake')) else 0.0
        frame(cv, e['x'] + sh, e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        tc = (126, 88, 58)
        cv.poly([(-1.0, 0.05), (1.0, 0.05), (0.75, -5.0), (-0.75, -5.0)], tc, OL, 0.04)
        for k in range(5):
            cv.line([(-0.6 + 0.3 * k, -0.2), (-0.5 + 0.25 * k, -4.7)], shade(tc, 0.85), 0.05)
        for (rx, sx) in ((-1.0, -1), (1.0, 1)):
            cv.poly([(rx, 0.05), (rx + sx * 0.6, 0.05), (rx, -0.6)], tc, OL, 0.03)
        for (hx, hh) in e.get('holes', [(-0.35, 1.4), (0.35, 2.4), (-0.3, 3.4), (0.3, 4.3)]):
            cv.ell(hx, -hh, 0.26, 0.32, (44, 30, 24), OL, 0.025)
            cv.ell(hx, -hh + 0.24, 0.3, 0.06, shade(tc, 1.15), None, 0)
        if e.get('door'):
            cv.poly(ell_pts(0, 0.03, 0.4, 0.6, 0, 16, math.pi, 2 * math.pi) + [(0.4, 0.03), (-0.4, 0.03)], (200, 70, 60), OL, 0.02)
        for j, (ox, oy, r) in enumerate(((-1.8, -5.4, 1.5), (1.8, -5.6, 1.6), (0, -6.6, 1.9), (-0.9, -4.8, 1.1), (1.0, -4.9, 1.1))):
            cv.circ(ox, oy, r, LEAF[j % 4], OL, 0.04, 22)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('big_mushroom')
def el_big_mushroom(e, t):
    """giant red toadstool with white spots (cap top at h ~ 2.2*scale; bounce=[(t0,t1)] squashes it). Solid stem r 0.35."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        col = e.get('color', (220, 54, 50))
        sq = 1.0
        w = _win(t, e.get('bounce'))
        if w:
            sq = 1 - 0.3 * math.sin(math.pi * (t - w[0]) / (w[1] - w[0]))
        cv.poly([(-0.3, 0.03), (0.3, 0.03), (0.22, -1.6), (-0.22, -1.6)], (246, 238, 214), OL, 0.025)
        cv.push(); cv.tr(0, -1.55); cv.sc(1.0 + (1 - sq) * 0.5, sq)
        cv.poly(ell_pts(0, 0, 1.3, 0.75, 0, 30, math.pi, 2 * math.pi) + [(1.3, 0.1), (-1.3, 0.1)], col, OL, 0.03)
        for (ox, oy, r) in ((-0.6, -0.3, 0.18), (0.15, -0.55, 0.16), (0.7, -0.25, 0.14), (-0.1, -0.15, 0.11), (0.45, -0.05, 0.09)):
            cv.circ(ox, oy, r, (255, 250, 240), None, 0, 12)
        cv.pop()
        cv.pop()
    return [('stand', e['D'], fn)]


@element('berry_bush')
def el_berry_bush(e, t):
    """round bush full of red and blue berries (solid r 0.6*scale); shake=[(t0,t1)] = something moving inside"""
    def fn(cv, g):
        sh = math.sin(t * 30) * 0.05 if _win(t, e.get('shake')) else 0.0
        frame(cv, e['x'] + sh, e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        rng = random.Random(e['seed'])
        for j, (ox, oy, r) in enumerate(((-0.55, -0.45, 0.5), (0.55, -0.45, 0.5), (0, -0.8, 0.6), (0, -0.35, 0.5))):
            cv.circ(ox, oy, r, LEAF[(j + e['seed']) % 4], OL, 0.025, 20)
        for k in range(16):
            a = rng.uniform(0, math.pi * 2)
            q = rng.uniform(0.2, 0.9)
            cv.circ(math.cos(a) * 0.9 * q, -0.6 + math.sin(a) * 0.5 * q, 0.06, [(220, 40, 60), (80, 60, 170)][k % 2], OL, 0.008, 10)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('log_bridge')
def el_log_bridge(e, t):
    """a tree standing at x0 (left bank) that is chewed down at fall=(t0, t1) and falls to the right across a stream at
    depth D, lying from x0 to x1 (walkable once it has fallen). chew=[(t0,t1)] wobbles it + chips."""
    x0, x1, D = e['x0'], e['x1'], e['D']
    L = x1 - x0

    def fn(cv, g):
        fw = e.get('fall')
        a = 0.0
        if fw and t >= fw[0]:
            u = clamp((t - fw[0]) / (fw[1] - fw[0]))
            a = (math.pi / 2) * u * u
        sh = math.sin(t * 50) * 0.03 if _win(t, e.get('chew')) else 0.0
        frame(cv, x0 + sh, D)
        cv.rot(a)
        tc = (132, 92, 60)
        cv.poly([(-0.22, 0.0), (0.22, 0.0), (0.18, -L), (-0.18, -L)], tc, OL, 0.03)
        for k in range(3):
            cv.line([(-0.1 + 0.1 * k, -0.2), (-0.08 + 0.08 * k, -L + 0.2)], shade(tc, 0.85), 0.03)
        if e.get('chew'):
            cv.poly([(-0.22, -0.25), (0.0, -0.4), (0.22, -0.25), (0.22, -0.55), (0.0, -0.4), (-0.22, -0.55)], (230, 190, 140), None, 0)
        for j, (ox, oy, r) in enumerate(((-0.6, -L - 0.3, 0.6), (0.6, -L - 0.4, 0.65), (0, -L - 0.9, 0.7))):
            cv.circ(ox, oy, r, LEAF[j % 4], OL, 0.03, 18)
        cv.pop()
    return [('stand', D, fn)]


@element('burrow')
def el_burrow(e, t):
    """Pip's home: grassy mound with a round green door + a little wooden board full of drawings (solid r 1.4)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        cv.poly(ell_pts(0, 0.05, 1.7, 1.25, 0, 26, math.pi, 2 * math.pi) + [(1.7, 0.05), (-1.7, 0.05)], (110, 150, 70), OL, 0.03)
        for k in range(7):
            cv.circ(-1.4 + k * 0.47, -0.1 - 0.9 * math.sin(math.pi * (k + 0.5) / 7), 0.18, (250, 220, 90) if k % 2 else (240, 130, 160), None, 0, 10)
        cv.circ(0, -0.5, 0.48, (90, 150, 90), OL, 0.025, 20)
        cv.circ(0.25, -0.5, 0.05, (240, 200, 80), None, 0, 8)
        cv.circ(1.0, -0.7, 0.2, (150, 200, 230), OL, 0.02, 12)
        # drawings board
        bx = e.get('board', 2.6)
        cv.line([(bx - 0.9, 0.02), (bx - 0.9, -1.5)], (120, 80, 50), 0.07)
        cv.line([(bx + 0.9, 0.02), (bx + 0.9, -1.5)], (120, 80, 50), 0.07)
        cv.poly([(bx - 1.0, -0.7), (bx + 1.0, -0.7), (bx + 1.0, -1.55), (bx - 1.0, -1.55)], (170, 120, 70), OL, 0.02)
        for k in range(3):
            cv.push(); cv.tr(bx - 0.62 + k * 0.62, -0.78); cv.rot(0.08 * (k - 1)); cv.sc(1.2)
            IT.draw_item(cv, 'drawing', 1 if k == 1 else 0)
            cv.pop()
        cv.pop()
    return [('stand', e['D'], fn)]


# ======================================================================= California kit (EP017)
@element('boardwalk')
def el_boardwalk(e, t):
    """wooden beach boardwalk planks (decal) from x0..x1, D0..D1"""
    x0, x1, D0, D1 = e.get('x0', -40.0), e.get('x1', 40.0), e['D0'], e['D1']

    def fn(cv, g):
        ground_poly(cv, [(x0, D0), (x1, D0), (x1, D1), (x0, D1)], (206, 164, 112))
        x = x0
        while x < x1:
            cv.line([proj(x, D0)[:2], proj(x, D1)[:2]], (170, 128, 84), max(1.0, proj(0, D0)[2] * 0.012), cap=False)
            x += 0.7
        for Dd in (D0, D1):
            cv.line([proj(x0, Dd)[:2], proj(x1, Dd)[:2]], (140, 100, 64), max(1.5, proj(0, Dd)[2] * 0.03), cap=False)
    return [('decal', D1 + 0.1, fn)]


@element('lifeguard_tower')
def el_lifeguard_tower(e, t):
    """beach lifeguard tower on stilts: blue-and-white hut (floor at 2.0 m), red cross, ramp to the left, flag on the roof.
    Solid (r 1.2)."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        wood = (196, 176, 150)
        for x in (-1.0, 1.0):
            cv.line([(x, 0.0), (x * 0.8, -2.0)], wood, 0.14)
        cv.line([(-1.0, -0.8), (1.0, -1.6)], wood, 0.07)
        cv.line([(1.0, -0.8), (-1.0, -1.6)], wood, 0.07)
        # ramp
        cv.poly([(-1.0, -2.0), (-1.0, -1.85), (-3.0, 0.0), (-2.7, 0.0)], (176, 150, 120), OL, 0.016)
        cv.poly([(-1.4, -2.1), (1.4, -2.1), (1.4, -1.9), (-1.4, -1.9)], (176, 150, 120), OL, 0.018)
        cv.poly([(-1.2, -2.1), (1.2, -2.1), (1.2, -3.6), (-1.2, -3.6)], (90, 170, 220), OL, 0.024)
        for k in range(5):
            cv.line([(-1.2, -2.3 - k * 0.3), (1.2, -2.3 - k * 0.3)], (250, 250, 250), 0.05)
        cv.poly([(-0.7, -2.5), (0.7, -2.5), (0.7, -3.3), (-0.7, -3.3)], (190, 230, 248), OL, 0.016)
        cv.poly([(-0.12, -2.65), (0.12, -2.65), (0.12, -3.15), (-0.12, -3.15)], (230, 50, 50), None, 0)
        cv.poly([(-0.3, -2.78), (0.3, -2.78), (0.3, -3.02), (-0.3, -3.02)], (230, 50, 50), None, 0)
        cv.poly([(-1.5, -3.6), (1.5, -3.6), (0.9, -4.1), (-0.9, -4.1)], (250, 210, 60), OL, 0.022)
        cv.line([(0.9, -4.1), (0.9, -5.0)], (90, 90, 96), 0.04)
        w = math.sin(t * 4) * 0.1
        cv.poly([(0.9, -5.0), (1.55 + w, -4.85), (0.9, -4.6)], (230, 50, 50), OL, 0.01)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('beach_umbrella')
def el_beach_umbrella(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        cols = [(240, 80, 80), (250, 250, 250)] if not e.get('blue') else [(70, 150, 230), (250, 230, 120)]
        cv.line([(0, 0.05), (0.15, -2.1)], (220, 220, 226), 0.05)
        pts = ell_pts(0.15, -2.1, 1.4, 0.6, 0, 20, math.pi, 2 * math.pi)
        cv.poly(pts + [(1.55, -2.1)], cols[0], OL, 0.02)
        for k in range(5):
            a0, a1 = math.pi + k * math.pi / 5, math.pi + (k + 0.5) * math.pi / 5
            cv.poly([(0.15, -2.7)] + ell_pts(0.15, -2.1, 1.4, 0.6, 0, 4, a0, a1), cols[1], None, 0)
        cv.poly(pts + [(1.55, -2.1)], None, OL, 0.02)
        cv.ell(0.4, 0.0, 0.9, 0.15, (220, 120, 160), None, 0)
        cv.pop()
    return [('stand', e['D'], fn)]


def ramp_h(e, x):
    """height of the skate half-pipe surface at x (for riding: rise(...) along it)"""
    w, r = e.get('w', 7.0), e.get('r', 2.2)
    dx = abs(x - e['x']) - (w / 2 - r)
    if dx <= 0:
        return 0.15
    dx = min(dx, r)
    return 0.15 + r - math.sqrt(max(0.0, r * r - dx * dx))


@element('skate_ramp')
def el_skate_ramp(e, t):
    """concrete skate half-pipe seen from the front: flat middle, curved walls left and right (width w, radius r) with
    metal coping and graffiti. Ride with ride()+rise(h=ramp_h(e,x)). Characters stand in front at D-0.1."""
    def fn(cv, g):
        w, r = e.get('w', 7.0), e.get('r', 2.2)
        frame(cv, e['x'], e['D'])
        c = (196, 196, 204)
        for sx in (-1, 1):
            pts = [(sx * (w / 2 - r), 0.0)]
            for k in range(13):
                a = k / 12 * math.pi / 2
                pts.append((sx * (w / 2 - r + math.sin(a) * r), -(r - math.cos(a) * r) - 0.15))
            pts += [(sx * (w / 2 + 0.3), -r - 0.15), (sx * (w / 2 + 0.3), 0.0)]
            cv.poly(pts, c, OL, 0.02)
            cv.line([(sx * (w / 2 - 0.02), -r - 0.15), (sx * (w / 2 + 0.3), -r - 0.15)], (150, 150, 160), 0.07)
            cv.circ(sx * (w / 2 - 0.35), -1.0, 0.35, (240, 110, 180), None, 0, 14)
            cv.text(sx * (w / 2 - 0.55), -0.5, 'SKATE' if sx < 0 else 'FUN!', 0.26, (60, 90, 200))
        cv.poly([(-(w / 2 - r), 0.0), (w / 2 - r, 0.0), (w / 2 - r, -0.15), (-(w / 2 - r), -0.15)], shade(c, 0.95), OL, 0.016)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('victorian_row')
def el_victorian_row(e, t):
    """pastel painted houses (bay windows, pointy gables, white trim) climbing a steep hill to the RIGHT, at depth D.
    rise = metres up per metre to the right."""
    def fn(cv, g):
        x0, x1, D = e.get('x0', -26.0), e.get('x1', 26.0), e['D']
        rise = e.get('rise', 0.12)
        cols = [(250, 190, 200), (170, 214, 236), (250, 226, 150), (190, 224, 170), (220, 190, 240), (250, 200, 150)]
        x = x0
        k = 0
        night = e.get('night', False)
        # the hill under the houses
        pts = [proj(x0 - 3, D + 0.5, (x0 - 3) * rise + 6)[:2], proj(x1 + 3, D + 0.5, (x1 + 3) * rise + 6)[:2],
               proj(x1 + 3, D + 0.5, -1)[:2], proj(x0 - 3, D + 0.5, -1)[:2]]
        while x < x1:
            w = 3.0
            base = max(0.0, (x - x0) * rise)
            frame(cv, x + w / 2, D, base)
            c = cols[k % len(cols)]
            h = 5.2 + (k % 2) * 0.6
            cv.poly([(-w / 2, 0.0 + base), (w / 2, 0.0 + base), (w / 2, -h), (-w / 2, -h)], c, OL, 0.025)
            cv.poly([(-w / 2 - 0.15, -h), (w / 2 + 0.15, -h), (0, -h - 1.4)], shade(c, 0.85), OL, 0.025)
            cv.circ(0, -h - 0.55, 0.28, (250, 250, 246), OL, 0.012, 14)
            # bay window
            cv.poly([(-0.9, -1.4), (0.9, -1.4), (0.7, -3.4), (-0.7, -3.4)], (250, 250, 246), OL, 0.018)
            for j in range(3):
                wx = -0.55 + j * 0.55
                lit = (255, 220, 140) if night else (170, 214, 236)
                cv.poly([(wx - 0.2, -1.7), (wx + 0.2, -1.7), (wx + 0.2, -3.1), (wx - 0.2, -3.1)], lit, OL, 0.012)
                if night:
                    glow_at(cv, g, wx, -2.4, 0.4, (255, 210, 130))
            cv.poly([(-0.45, -3.8), (0.45, -3.8), (0.45, -4.7), (-0.45, -4.7)], (170, 214, 236) if not night else (255, 220, 140), OL, 0.014)
            cv.poly([(-1.4, 0.0 + base), (-0.6, 0.0 + base), (-0.6, -1.3), (-1.4, -1.3)], shade(c, 0.65), OL, 0.014)
            for j in range(4):
                cv.line([(-1.5, base - j * 0.12 + 0.0), (-0.5, base - j * 0.12)], (250, 250, 246), 0.05)
            cv.pop()
            x += w
            k += 1
    return [('stand', e['D'], fn)]


@element('cable_rails')
def el_cable_rails(e, t):
    """street with cable-car tracks: two steel rails + the cable slot between them, along x at depth D"""
    def fn(cv, g):
        D = e['D']
        for dD in (-0.55, 0.0, 0.55):
            col = (90, 90, 96) if dD else (60, 60, 66)
            cv.line([proj(-60, D + dD)[:2], proj(60, D + dD)[:2]], col, max(1.0, proj(0, D + dD)[2] * (0.04 if dD else 0.025)), cap=False)
        for x in range(-40, 41, 2):
            cv.line([proj(x, D - 0.6)[:2], proj(x, D + 0.6)[:2]], (150, 146, 140), max(1.0, proj(0, D)[2] * 0.012), cap=False)
    return [('decal', e['D'] + 0.7, fn)]


@element('red_bridge')
def el_red_bridge(e, t):
    """standing ON a giant red suspension bridge: far bay (water moving) + far hills beyond D 14, far railing at D 12.9,
    a huge red tower (two legs, cross beams) at x, D 12.6, the main cable swooping from the tower top to both sides with
    vertical hangers down to the railing. Road D 9-12.4 is drawn by the story (road element)."""
    out = []
    tx, tD = e['x'], e.get('D', 12.6)
    red = (200, 72, 48)
    night = e.get('night', False)

    def far(cv, g):
        # bay water and far shore beyond the railing
        ground_poly(cv, [(-80, 13.0), (80, 13.0), (80, 60), (-80, 60)], (86, 150, 190))
        for k in range(30):
            x = ((k * 5.3 + t * 0.8) % 100) - 50
            D = 16 + (k * 7.1) % 30
            cv.line([proj(x, D)[:2], proj(x + 1.4, D)[:2]], (170, 210, 232), max(1.0, proj(0, D)[2] * 0.03), cap=False)
        pts = [proj(x, 50, 3.5 + 2.2 * math.sin(x * 0.12) + 1.2 * math.sin(x * 0.31))[:2] for x in range(-80, 81, 4)]
        cv.poly(pts + [proj(80, 50, -0.5)[:2], proj(-80, 50, -0.5)[:2]], (120, 150, 120), None, 0)
        # far second tower in the haze
        frame(cv, tx - 34, 40)
        for sx in (-1, 1):
            cv.poly([(sx * 2.0 - 0.6, 0), (sx * 2.0 + 0.6, 0), (sx * 1.8 + 0.5, -22), (sx * 1.8 - 0.5, -22)], mix(red, (200, 210, 220), 0.45), None, 0)
        cv.poly([(-2.4, -12), (2.4, -12), (2.4, -13), (-2.4, -13)], mix(red, (200, 210, 220), 0.45), None, 0)
        cv.pop()
    out.append(('decal', 59.0, far))

    def tower(cv, g):
        frame(cv, tx, tD)
        H = 26.0
        for sx in (-1, 1):
            cv.poly([(sx * 2.4 - 0.55, 0.2), (sx * 2.4 + 0.55, 0.2), (sx * 2.1 + 0.45, -H), (sx * 2.1 - 0.45, -H)], red, OL, 0.04)
            for y in range(2, int(H), 3):
                cv.line([(sx * 2.4 - 0.3, -y), (sx * 2.4 - 0.3, -y - 1.8)], shade(red, 0.82), 0.06)
        for y in (-7.0, -14.0, -20.5, -25.5):
            cv.poly([(-2.6, y), (2.6, y), (2.6, y - 0.9), (-2.6, y - 0.9)], red, OL, 0.03)
            for xx in (-1.2, 0.0, 1.2):
                cv.poly([(xx - 0.3, y - 0.15), (xx + 0.3, y - 0.15), (xx + 0.3, y - 0.75), (xx - 0.3, y - 0.75)], shade(red, 0.7), None, 0)
        if night:
            glow_at(cv, g, 0, -H - 0.2, 1.4, (255, 80, 60))
        cv.pop()
        # main cables from the tower top swooping left and right, down to the deck far away
        for side in (-1, 1):
            pts = []
            for k in range(41):
                u = k / 40
                x = tx + side * u * 60
                h = 2.0 + (26 - 2.0) * (1 - u) ** 2 * 0.95 + 26 * 0.05 * (1 - u)
                pts.append(proj(x, tD + 0.1, h)[:2])
            cv.line(pts, red, max(2.0, proj(0, tD)[2] * 0.22), cap=False)
            for k in range(1, 16):
                u = k / 16
                x = tx + side * u * 45
                h = 2.0 + (26 - 2.0) * (1 - u * 45 / 60) ** 2 * 0.95 + 26 * 0.05 * (1 - u * 45 / 60)
                cv.line([proj(x, tD + 0.1, h)[:2], proj(x, tD + 0.25, 1.1)[:2]], shade(red, 0.9), max(1.5, proj(0, tD)[2] * 0.08), cap=False)
    out.append(('stand', tD + 0.3, tower))

    def rail(cv, g):
        D = tD + 0.3
        for hh in (1.1, 0.6):
            cv.line([proj(-60, D, hh)[:2], proj(60, D, hh)[:2]], red, max(1.5, proj(0, D)[2] * 0.06), cap=False)
        for x in range(-40, 41):
            cv.line([proj(x, D, 0)[:2], proj(x, D, 1.1)[:2]], shade(red, 0.85), max(1.0, proj(0, D)[2] * 0.035), cap=False)
    out.append(('stand', tD + 0.32, rail))
    return out


@element('bay_rail')
def el_bay_rail(e, t):
    """the bridge's near railing (red, 1.1 m) along x at depth D (between the sidewalk and the bay) - with a near hanger
    cable going straight up at each x in cables=[...] (Snappy can hang on one)"""
    red = (200, 72, 48)
    D = e['D']

    def fn(cv, g):
        for hh in (1.1, 0.55):
            cv.line([proj(-60, D, hh)[:2], proj(60, D, hh)[:2]], red, max(2.0, proj(0, D)[2] * 0.05), cap=False)
        for x in range(-40, 41):
            cv.line([proj(x * 1.0, D, 0)[:2], proj(x * 1.0, D, 1.1)[:2]], shade(red, 0.85), max(1.0, proj(0, D)[2] * 0.03), cap=False)
        for cx in e.get('cables', []):
            cv.line([proj(cx, D, 0)[:2], proj(cx, D, 30)[:2]], shade(red, 0.9), max(2.0, proj(0, D)[2] * 0.12), cap=False)
    return [('stand', D, fn)]


@element('redwood')
def el_redwood(e, t):
    """GIANT redwood trunk (reddish-brown, deep vertical bark grooves, flared base) going far above the frame; a few
    short branches with dark green needles high up. Solid (r 1.3 * scale)."""
    def fn(cv, g):
        s_ = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s_)
        c = (150, 74, 50)
        H = 40.0
        cv.poly([(-1.9, 0.1), (1.9, 0.1), (1.2, -2.0), (1.0, -H), (-1.0, -H), (-1.2, -2.0)], c, OL, 0.04)
        rng = random.Random(e['seed'])
        for k in range(9):
            x = -0.85 + k * 0.21 + rng.uniform(-0.05, 0.05)
            cv.line([(x * 1.5, -0.2), (x * 1.15, -2.2), (x, -H)], shade(c, 0.75 if k % 2 else 0.85), 0.07)
        cv.ell(-0.4, -1.0, 0.35, 0.5, (70, 40, 30), None, 0)
        for (y, sx, L) in ((-9.5, -1, 2.8), (-12.0, 1, 3.4), (-15.5, -1, 3.0), (-18.0, 1, 2.6)):
            cv.line([(sx * 0.9, y), (sx * (0.9 + L), y - 0.6)], shade(c, 0.85), 0.16)
            for j in range(4):
                cv.ell(sx * (1.3 + j * L / 4), y - 0.8 + j * 0.05, 0.8, 0.45, (40, 96, 56) if j % 2 else (52, 112, 64), OL, 0.02)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('vine_rows')
def el_vine_rows(e, t):
    """vineyard: rows of grapevines on wooden posts + wire, running left-right at depths Ds=[...], each 1.3 m tall with
    leaves and purple grape bunches. gap=(x0, x1) leaves an opening in the front row. shake=[(t0,t1,x0,x1,D)] rustles a row."""
    out = []
    for i, D in enumerate(e.get('Ds', [7.0, 10.0, 13.0])):
        def fn(cv, g, D=D, i=i):
            x0, x1 = e.get('x0', -30.0), e.get('x1', 30.0)
            gp = e.get('gap')
            rng = random.Random(e['seed'] + i)
            x = x0
            while x < x1:
                if gp and i == 0 and gp[0] < x < gp[1]:
                    x += 0.6
                    continue
                sh = 0.0
                for (s0, s1, sx0, sx1, sD) in e.get('shake', ()):
                    if s0 <= t < s1 and sx0 <= x <= sx1 and abs(sD - D) < 0.5:
                        sh = math.sin(t * 30 + x) * 0.08
                frame(cv, x + sh, D)
                if int(round((x - x0) / 0.6)) % 5 == 0:
                    cv.line([(0, 0.05), (0, -1.45)], (130, 96, 60), 0.07)
                cv.ell(0, -0.95, 0.42, 0.5, (70, 140, 60) if rng.random() < 0.5 else (86, 156, 66), OL, 0.018)
                cv.ell(0.15, -1.2, 0.28, 0.25, (100, 170, 76), None, 0)
                if rng.random() < 0.45:
                    cv.push(); cv.tr(rng.uniform(-0.2, 0.2), -0.55); cv.sc(1.3); IT.draw_item(cv, 'grapes'); cv.pop()
                cv.pop()
                x += 0.6
            cv.line([proj(x0, D, 1.3)[:2], proj(x1, D, 1.3)[:2]], (90, 90, 96), max(1.0, proj(0, D)[2] * 0.01), cap=False)
        out.append(('stand', D, fn))
    return out


@element('joshua_tree')
def el_joshua_tree(e, t):
    """desert Joshua tree: shaggy trunk, crooked arms ending in spiky green pom-poms. Solid (r 0.35)."""
    def fn(cv, g):
        s_ = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s_)
        c = (120, 96, 70)
        night = e.get('night', False)
        if night:
            c = shade(c, 0.6)
        rng = random.Random(e['seed'])
        arms = [((0, -2.0), (-1.0, -2.8), (-1.3, -3.8)), ((0, -2.0), (0.9, -3.0), (1.0, -3.6)), ((0, -2.0), (0.2, -3.2), (-0.1, -4.4))]
        cv.limb([(0, 0.05), (0, -2.0)], c, 0.32, OL, 0.02)
        for (a, b, d) in arms:
            cv.limb([a, b, d], c, 0.2, OL, 0.018)
            for k in range(11):
                ang = -math.pi / 2 + (k - 5) * 0.28
                L = 0.55 + rng.uniform(-0.05, 0.08)
                cv.line([d, (d[0] + math.cos(ang) * L, d[1] + math.sin(ang) * L)], (110, 150, 70) if not night else (60, 90, 60), 0.06)
            cv.circ(d[0], d[1], 0.18, (100, 140, 64) if not night else (56, 84, 56), None, 0, 10)
        for k in range(6):
            cv.line([(-0.16, -0.3 - k * 0.3), (0.16, -0.45 - k * 0.3)], shade(c, 0.75), 0.03)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('hill_letters')
def el_hill_letters(e, t):
    """giant white letters on a hillside (e.g. SUNNY HILLS) at depth D: each letter 3.4 m tall on two little legs, a metal
    ladder behind the first letter (climb it at x+0.9). The hill slope is drawn behind them."""
    def fn(cv, g):
        x0, D = e['x'], e['D']
        txt = e.get('text', 'SUNNY HILLS')
        night = e.get('night', False)
        sunset = e.get('sunset', False)
        hill = (186, 150, 96) if not night else (70, 62, 70)
        if sunset:
            hill = (196, 136, 92)
        pts = [proj(x0 - 8, D + 0.6, -0.5)[:2], proj(x0 - 8, D + 0.6, 2.0)[:2]]
        for k in range(21):
            x = x0 - 8 + k * (len(txt) * 2.2 + 16) / 20
            pts.append(proj(x, D + 0.6, 2.0 + 3.0 * math.sin(k / 20 * math.pi) + 0.4 * math.sin(k * 1.7))[:2])
        pts.append(proj(x0 + len(txt) * 2.2 + 8, D + 0.6, -0.5)[:2])
        cv.poly(pts, hill, None, 0)
        x = x0
        white = (250, 250, 246) if not night else (200, 206, 226)
        for k, ch in enumerate(txt):
            if ch == ' ':
                x += 1.6
                continue
            frame(cv, x + 1.0, D)
            cv.line([(-0.5, 0.0), (-0.5, -0.5)], (110, 110, 118), 0.07)
            cv.line([(0.5, 0.0), (0.5, -0.5)], (110, 110, 118), 0.07)
            if k == 0:
                for j in range(9):
                    cv.line([(0.75, -0.4 * j), (1.15, -0.4 * j)], (140, 140, 150), 0.04)
                cv.line([(0.75, 0.0), (0.75, -3.8)], (140, 140, 150), 0.05)
                cv.line([(1.15, 0.0), (1.15, -3.8)], (140, 140, 150), 0.05)
            for (ox, oy) in ((-0.09, 0.0), (0.09, 0.0), (0.0, -0.09), (0.0, 0.09), (0.12, 0.12)):
                cv.text(ox, -2.1 + oy, ch, 3.6, (120, 110, 104) if not night else (40, 40, 60))
            cv.text(0, -2.1, ch, 3.6, white)
            cv.pop()
            x += 2.2
    return [('stand', e['D'], fn)]


def letter_top(e, k=0):
    """standing point on top of letter k of hill_letters e"""
    x = e['x']
    for j, ch in enumerate(e.get('text', 'SUNNY HILLS')):
        if j == k:
            return (x + 1.0, e['D'] - 0.15, 3.42)
        x += 1.6 if ch == ' ' else 2.2
    return (x, e['D'], 3.8)


@element('tiki_torch')
def el_tiki_torch(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.line([(0, 0.05), (0, -1.7)], (130, 90, 56), 0.06)
        cv.poly([(-0.12, -1.7), (0.12, -1.7), (0.1, -1.95), (-0.1, -1.95)], (170, 120, 70), OL, 0.012)
        f = 0.06 * math.sin(t * 13 + e['seed'])
        cv.poly([(-0.1, -1.95), (0.1, -1.95), (f, -2.35)], (255, 170, 50), None, 0)
        cv.poly([(-0.05, -1.95), (0.05, -1.95), (f * 0.5, -2.2)], (255, 240, 150), None, 0)
        glow_at(cv, g, 0, -2.1, 0.22, (255, 180, 80))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('smile_poster')
def el_smile_poster(e, t):
    """contest poster on a post: big grinning face with shiny teeth, a trophy, a setting sun and the text
    BIG SMILE CONTEST / TONIGHT (solid post)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        cv.line([(0, 0.05), (0, -1.3)], (140, 100, 60), 0.12)
        cv.poly([(-1.1, -1.2), (1.1, -1.2), (1.1, -3.2), (-1.1, -3.2)], (255, 246, 214), OL, 0.03)
        cv.text(0, -3.0, 'BIG SMILE', 0.36, (220, 60, 60))
        cv.text(0, -2.68, 'CONTEST', 0.3, (60, 90, 200))
        cv.circ(-0.45, -1.95, 0.42, (250, 210, 60), OL, 0.02, 24)
        cv.poly(ell_pts(-0.45, -1.88, 0.3, 0.2, 0, 16, 0, math.pi) + [(-0.75, -1.88)], (255, 255, 255), OL, 0.015)
        for sx in (-1, 1):
            cv.circ(-0.45 + sx * 0.15, -2.1, 0.05, OL, None, 0, 8)
        cv.push(); cv.tr(0.55, -1.55); cv.sc(2.2); IT.draw_item(cv, 'trophy'); cv.pop()
        cv.text(0, -1.38, 'SUNSET', 0.22, (200, 110, 40))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('lantern_glow')
def el_lantern_glow(e, t):
    """a glowing lantern item (kind=ranger_lantern | firefly_jar) standing at (x, D, h) from on=t (warm glow)"""
    def fn(cv, g):
        if t < e.get('on', -1):
            return
        frame(cv, e['x'], e['D'], e.get('h', 0.0))
        cv.sc(e.get('scale', 1.0))
        IT.draw_item(cv, e.get('item', 'ranger_lantern'))
        glow_at(cv, g, 0, -0.18, 0.14 if e.get('item') != 'firefly_jar' else 0.11,
                (255, 220, 130) if e.get('item') != 'firefly_jar' else (220, 255, 150))
        cv.pop()
    return [('stand', e['D'], fn)]


# ======================================================================= ship kit (EP018)
SEA_COLS = {'day': ((60, 140, 200), (90, 170, 220)), 'sunset': ((90, 110, 170), (230, 150, 120)),
            'night': ((20, 34, 80), (34, 56, 110)), 'rainy': ((60, 84, 110), (90, 110, 130)), 'storm': ((30, 40, 60), (50, 64, 84))}


@element('open_sea')
def el_open_sea(e, t):
    """the open sea seen beyond the ship's rail, from D0 to the horizon. speed = how fast the water rushes past (the ship
    sails to the RIGHT, so waves move LEFT); glow=True = glowing plankton sparkles (night); storm=True = big dark
    waves with white caps. Counts as WATER for the logic check (like river)."""
    D0 = e.get('D0', 11.6)
    sk = e.get('sky', 'day')

    def fn(cv, g):
        c0, c1 = SEA_COLS['storm' if e.get('storm') else sk]
        for k in range(8):
            Da = D0 + (80 - D0) * (k / 8) ** 1.6
            Db = D0 + (80 - D0) * ((k + 1) / 8) ** 1.6
            ground_poly(cv, [(-90, Da), (90, Da), (90, Db + 0.1), (-90, Db + 0.1)], mix(c1, c0, k / 8))
        rng = random.Random(e['seed'])
        sp = e.get('speed', 2.0)
        n = 160 if not e.get('storm') else 220
        for i in range(n):
            D = D0 + rng.random() ** 1.4 * 40
            ln = rng.uniform(0.6, 1.6) * (1.6 if e.get('storm') else 1.0)
            x = ((rng.uniform(-60, 60) - t * sp * rng.uniform(0.85, 1.15) + 60) % 120) - 60
            a = proj(x, D)
            b = proj(x + ln, D)
            col = (220, 236, 248) if sk != 'night' else (110, 140, 200)
            if e.get('storm'):
                col = (200, 210, 220)
            cv.line([a[:2], b[:2]], col, max(1.0, a[2] * (0.035 if e.get('storm') else 0.025)), cap=False)
        if e.get('storm'):
            for i in range(40):
                D = D0 + 1 + rng.random() * 25
                x = ((rng.uniform(-50, 50) - t * sp * 1.2 + 50) % 100) - 50
                hh = 0.6 + 0.6 * math.sin(t * 2.0 + i)
                bx, by, s_ = proj(x, D, 0)
                cv.poly([(bx - s_ * 1.4, by), (bx - s_ * 0.3, by - s_ * hh), (bx + s_ * 0.4, by - s_ * hh * 0.9), (bx + s_ * 1.3, by)],
                        (40, 54, 76), None, 0)
                cv.line([(bx - s_ * 0.4, by - s_ * hh), (bx + s_ * 0.5, by - s_ * hh * 0.85)], (220, 230, 240), max(1.0, s_ * 0.06))
        if e.get('glow'):
            for i in range(70):
                D = D0 + 0.3 + rng.random() ** 1.3 * 20
                x = ((rng.uniform(-40, 40) - t * sp + 40) % 80) - 40
                on = 0.5 + 0.5 * math.sin(t * 3 + i * 1.7)
                if on > 0.35:
                    bx, by, s_ = proj(x, D)
                    cv.circ(bx, by, max(1.2, s_ * 0.05), (140, 255, 230), None, 0, 8)
                    P = cv.ap([(bx, by)])[0]
                    g.append((P[0], P[1], max(5, s_ * 0.25) * cv.sf() * K * on * 0.5, (90, 240, 220)))
    return [('decal', 80.0, fn)]


def _shift(e, t):
    """x offset of a port background: leave=(t0, speed) slides it away to the LEFT (the ship sails off to the right),
    arrive=(t0, t1, dist) slides it in from the right"""
    dx = 0.0
    lv = e.get('leave')
    if lv and t > lv[0]:
        u = t - lv[0]
        dx -= lv[1] * u * u / (u + 4.0)          # slow start, then steady
    ar = e.get('arrive')
    if ar:
        if t < ar[0]:
            return dx + 1000.0          # not on the horizon yet
        u = clamp((t - ar[0]) / max(1e-6, ar[1] - ar[0]))
        dx += ar[2] * (1 - sstep(u))
    return dx


@element('cliff_village')
def el_cliff_village(e, t):
    """white cube houses with blue domes and doors stacked on a tan cliff, a windmill and a bell tower, beyond the water
    at depth D (background). leave/arrive = slide (see _shift)."""
    def fn(cv, g):
        D = e.get('D', 34.0)
        x0 = e.get('x', 0.0) + _shift(e, t)
        rng = random.Random(e['seed'])
        cliff = (214, 176, 126)
        pts = [proj(x0 - 30, D + 1, -0.5)[:2]]
        for k in range(31):
            x = x0 - 30 + k * 2.0
            pts.append(proj(x, D + 1, 7.0 + 3.0 * math.sin(k * 0.45) + 2.0 * math.sin(k * 1.3))[:2])
        pts.append(proj(x0 + 30, D + 1, -0.5)[:2])
        cv.poly(pts, cliff, OL, 0.6)
        for row in range(4):
            for c_ in range(9):
                if rng.random() < 0.18:
                    continue
                x = x0 - 22 + c_ * 5.0 + rng.uniform(-1.0, 1.0) + row * 1.4
                base = row * 2.2 + 0.4
                w, h = rng.uniform(2.4, 3.6), rng.uniform(1.8, 2.6)
                frame(cv, x, D, base)
                cv.poly([(-w / 2, 0), (w / 2, 0), (w / 2, -h), (-w / 2, -h)], (250, 250, 248), OL, 0.06)
                if rng.random() < 0.35:
                    cv.poly(ell_pts(0, -h, w * 0.32, w * 0.3, 0, 16, math.pi, 2 * math.pi) + [(w * 0.32, -h)], (40, 100, 200), OL, 0.06)
                cv.poly([(-0.3, 0), (0.3, 0), (0.3, -1.0), (-0.3, -1.0)], (40, 100, 200), None, 0)
                cv.poly([(w * 0.25, -1.2), (w * 0.4, -1.2), (w * 0.4, -1.6), (w * 0.25, -1.6)], (60, 130, 220), None, 0)
                cv.pop()
        # windmill on top
        frame(cv, x0 + 16, D, 9.5)
        cv.poly([(-0.9, 0), (0.9, 0), (0.7, -3.0), (-0.7, -3.0)], (250, 250, 246), OL, 0.06)
        cv.poly([(-0.85, -3.0), (0.85, -3.0), (0, -3.8)], (180, 110, 70), OL, 0.06)
        a0 = t * 0.6
        for k in range(4):
            a = a0 + k * math.pi / 2
            cv.line([(0, -2.8), (math.cos(a) * 2.6, -2.8 + math.sin(a) * 2.6)], (120, 90, 60), 0.12)
            cv.poly([(math.cos(a) * 0.6, -2.8 + math.sin(a) * 0.6), (math.cos(a) * 2.6, -2.8 + math.sin(a) * 2.6),
                     (math.cos(a + 0.3) * 2.4, -2.8 + math.sin(a + 0.3) * 2.4)], (250, 250, 240), OL, 0.04)
        cv.pop()
        # harbour wall + colourful fishing boats at the waterline
        ground_poly(cv, [(x0 - 26, D - 2.0), (x0 + 26, D - 2.0), (x0 + 26, D - 0.6), (x0 - 26, D - 0.6)], (200, 190, 170))
        for k in range(5):
            frame(cv, x0 - 18 + k * 8, D - 2.5)
            c = [(230, 70, 60), (60, 140, 220), (250, 200, 50), (90, 180, 110), (240, 140, 60)][k]
            cv.poly([(-1.6, -0.3), (1.6, -0.3), (1.2, 0.2), (-1.2, 0.2)], c, OL, 0.05)
            cv.line([(0, -0.3), (0, -2.4)], (120, 90, 60), 0.07)
            cv.pop()
    return [('decal', e.get('D', 34.0) + 1.5, fn)]


@element('volcano')
def el_volcano(e, t):
    """big background volcano at depth D with a smoke plume (puff=[t...] = extra big smoke puffs) + green slopes"""
    def fn(cv, g):
        D = e.get('D', 50.0)
        x0 = e.get('x', 0.0) + _shift(e, t)
        sunset = e.get('sunset', False)
        c = (120, 96, 90) if not sunset else (140, 90, 90)
        pts = [proj(x0 - 30, D, -1)[:2], proj(x0 - 5, D, 18)[:2], proj(x0 - 2.5, D, 19)[:2], proj(x0 + 2.5, D, 19)[:2], proj(x0 + 5, D, 18)[:2],
               proj(x0 + 30, D, -1)[:2]]
        cv.poly(pts, c, OL, 0.6)
        cv.poly([proj(x0 - 24, D, 1)[:2], proj(x0 - 9, D, 8)[:2], proj(x0 + 9, D, 8)[:2], proj(x0 + 24, D, 1)[:2], proj(x0 + 30, D, -1)[:2],
                 proj(x0 - 30, D, -1)[:2]], (90, 140, 80) if not sunset else (110, 120, 70), None, 0)
        for (a, b) in ((-3.0, -1.0), (1.0, 3.2)):
            cv.poly([proj(x0 + a, D, 18.6)[:2], proj(x0 + b, D, 18.6)[:2], proj(x0 + (a + b) / 2 + 1.0, D, 12.0)[:2]], (240, 110, 50), None, 0)
        for k in range(7):
            ph = (t * 0.08 + k / 7) % 1.0
            bx, by, s_ = proj(x0 + math.sin(ph * 4 + k) * 2 + ph * 8, D, 20 + ph * 14)
            cv.circ(bx, by, s_ * (1.5 + ph * 3.5), (200, 196, 200) if not sunset else (220, 180, 180), None, 0, 16)
        for tp in e.get('puff', ()):
            if tp <= t < tp + 4.0:
                u = (t - tp) / 4.0
                bx, by, s_ = proj(x0, D, 20 + u * 10)
                cv.circ(bx, by, s_ * (2 + u * 6), (110, 100, 104), None, 0, 20)
    return [('decal', e.get('D', 50.0) + 1, fn)]


@element('hot_spring')
def el_hot_spring(e, t):
    """steaming round hot-spring pool with rocks around (WATER for the logic check)"""
    def fn(cv, g):
        r, rd = e.get('r', 1.8), e.get('rd', 0.7)
        x, D = e['x'], e['D']
        for k in range(14):
            a = k / 14 * 2 * math.pi
            ground_poly(cv, circle_pts(x + math.cos(a) * r * 1.05, D + math.sin(a) * rd * 1.05, 0.35, 10), (140, 130, 126))
        ground_poly(cv, [(x + math.cos(a) * r, D + math.sin(a) * rd) for a in [k / 40 * 2 * math.pi for k in range(40)]], (110, 200, 210))
        ground_poly(cv, [(x + math.cos(a) * r * 0.6, D + math.sin(a) * rd * 0.6) for a in [k / 30 * 2 * math.pi for k in range(30)]], (150, 220, 226))
        for k in range(6):
            ph = (t * 0.7 + k / 6) % 1.0
            bx, by, s_ = proj(x + math.cos(k) * r * 0.5, D + math.sin(k) * rd * 0.5)
            cv.ell(bx, by, s_ * 0.1 * (1 + ph), s_ * 0.03 * (1 + ph), (220, 250, 250), None, 0)
    out = [('decal', e['D'] + e.get('rd', 0.7), fn)]

    def steam(cv, g):
        frame(cv, e['x'], e['D'])
        for k in range(6):
            ph = (t * 0.3 + k / 6 + e['seed'] * 0.1) % 1.0
            cv.circ(-e.get('r', 1.8) * 0.7 + k * 0.5 + math.sin(ph * 5 + k) * 0.2, -ph * 2.6, 0.2 + ph * 0.45,
                    mix((250, 252, 255), (255, 255, 255), ph), None, 0, 12)
        cv.pop()
    out.append(('stand', e['D'] - e.get('rd', 0.7) - 0.05, steam))
    return out


@element('canal_houses')
def el_canal_houses(e, t):
    """canal city: a row of tall pastel houses with arched windows, balconies with flowers and striped poles,
    standing at depth D right at the far side of a canal"""
    def fn(cv, g):
        D = e.get('D', 16.0)
        x0 = e.get('x0', -30.0) + _shift(e, t)
        rng = random.Random(e['seed'])
        cols = [(236, 170, 120), (240, 210, 150), (210, 120, 100), (230, 196, 170), (250, 226, 190), (200, 150, 120)]
        x = x0
        k = 0
        while x < x0 + 64:
            w = rng.uniform(3.6, 5.0)
            h = rng.uniform(7.5, 10.5)
            c = cols[k % len(cols)]
            frame(cv, x + w / 2, D)
            cv.poly([(-w / 2, 0.2), (w / 2, 0.2), (w / 2, -h), (-w / 2, -h)], c, OL, 0.04)
            cv.poly([(-w / 2 - 0.2, -h), (w / 2 + 0.2, -h), (w / 2 + 0.2, -h - 0.3), (-w / 2 - 0.2, -h - 0.3)], (170, 80, 60), OL, 0.03)
            for r_ in range(int((h - 1.5) / 2.0)):
                for c_ in range(2):
                    wx = -w / 4 + c_ * w / 2
                    y = -2.4 - r_ * 2.0
                    cv.poly([(wx - 0.4, y), (wx + 0.4, y)] + [(wx + math.cos(a) * 0.4, y - 0.9 + math.sin(a) * 0.4) for a in
                                                             [math.pi * j / 8 for j in range(0, -9, -1)]], (90, 130, 160), OL, 0.02)
                    if r_ == 0:
                        cv.poly([(wx - 0.6, y + 0.05), (wx + 0.6, y + 0.05), (wx + 0.6, y + 0.2), (wx - 0.6, y + 0.2)], (120, 90, 70), OL, 0.02)
                        for j in range(3):
                            cv.circ(wx - 0.4 + j * 0.4, y, 0.14, [(240, 80, 100), (250, 200, 60), (240, 120, 180)][j], None, 0, 8)
            cv.poly([(-0.55, 0.2), (0.55, 0.2), (0.55, -1.6), (-0.55, -1.6)], (80, 60, 50), OL, 0.02)
            cv.pop()
            # striped mooring pole in front of the house
            frame(cv, x + w * 0.85, D - 1.2)
            for j in range(6):
                cv.poly([(-0.08, -j * 0.4), (0.08, -j * 0.4), (0.08, -(j + 1) * 0.4), (-0.08, -(j + 1) * 0.4)],
                        (250, 250, 250) if j % 2 else (40, 90, 200), None, 0)
            cv.pop()
            x += w
            k += 1
    return [('stand', e.get('D', 16.0), fn)]


@element('canal')
def el_canal(e, t):
    """greenish-blue canal water between D0 and D1 with a stone edge on the near side (WATER, flows gently)"""
    def fn(cv, g):
        D0, D1 = e['D0'], e['D1']
        ground_poly(cv, [(-60, D0 - 0.3), (60, D0 - 0.3), (60, D0), (-60, D0)], (190, 180, 160))
        ground_poly(cv, [(-60, D0), (60, D0), (60, D1), (-60, D1)], (70, 150, 160))
        rng = random.Random(e['seed'])
        for i in range(60):
            D = rng.uniform(D0 + 0.2, D1 - 0.2)
            x = ((rng.uniform(-30, 30) + t * e.get('flow', 0.7) + 30) % 60) - 30
            cv.line([proj(x, D)[:2], proj(x + 0.7, D)[:2]], (150, 210, 214), max(1.0, proj(x, D)[2] * 0.025), cap=False)
    return [('decal', e['D1'] + 0.2, fn)]


@element('ship_deck')
def el_ship_deck(e, t):
    """ON the ship: wooden deck planks (decal), the far bulwark (wooden wall + rail, 1.1 m) at D_rail with an open
    gangway gap at gap=(x0, x1), round lifebuoys, a tall mast at mx (D 10.3) with a big sail (emblem: cake) and a
    crow's nest (floor h 6.6, basket rim h 7.6, Gigi stands in it), rope rigging, the ship's wheel at wx (D 7.4),
    barrels at barrels=[(x, D)], night=True dims everything and lights a lantern on the mast."""
    out = []
    DR = e.get('D_rail', 11.4)
    night = e.get('night', False)
    wood = (176, 124, 76) if not night else (96, 74, 70)
    dark = shade(wood, 0.72)
    gp = e.get('gap', (6.0, 8.2))
    mx = e.get('mx', -2.0)

    def deck(cv, g):
        ground_poly(cv, [(-60, 1.0), (60, 1.0), (60, DR), (-60, DR)], wood)
        D = 1.6
        while D < DR:
            cv.line([proj(-60, D)[:2], proj(60, D)[:2]], dark, max(1.0, proj(0, D)[2] * 0.02), cap=False)
            D += 0.55
        for x in range(-40, 41, 3):
            for D in (2.0, 4.6, 7.3, 9.8):
                a = proj(x + (D * 0.7) % 3, D)
                cv.circ(a[0], a[1], max(0.8, a[2] * 0.02), dark, None, 0, 6)
    out.append(('decal', DR + 0.05, deck))

    def bulwark(cv, g):
        segs = [(-60.0, gp[0]), (gp[1], 60.0)]
        for (a, b) in segs:
            p = [proj(a, DR, 0)[:2], proj(b, DR, 0)[:2], proj(b, DR, 1.1)[:2], proj(a, DR, 1.1)[:2]]
            cv.poly(p, shade(wood, 0.9), OL, 1.2)
            for hh in (0.35, 0.7):
                cv.line([proj(a, DR, hh)[:2], proj(b, DR, hh)[:2]], dark, max(1.0, proj(0, DR)[2] * 0.02), cap=False)
            cv.line([proj(a, DR, 1.12)[:2], proj(b, DR, 1.12)[:2]], shade(wood, 1.1), max(2.0, proj(0, DR)[2] * 0.08), cap=False)
        for x in e.get('buoys', (-9.0, 3.0)):
            bx, by, s_ = proj(x, DR - 0.02, 0.6)
            cv.circ(bx, by, s_ * 0.36, (250, 250, 250), OL, max(1.0, s_ * 0.02))
            for k in range(4):
                a = k * math.pi / 2 + 0.4
                cv.line([(bx + math.cos(a) * s_ * 0.22, by + math.sin(a) * s_ * 0.22), (bx + math.cos(a) * s_ * 0.36, by + math.sin(a) * s_ * 0.36)],
                        (230, 60, 60), max(2.0, s_ * 0.12), cap=False)
            cv.circ(bx, by, s_ * 0.2, wood, OL, max(1.0, s_ * 0.015))
        # gangway gap posts
        for x in gp:
            cv.line([proj(x, DR, 0)[:2], proj(x, DR, 1.3)[:2]], dark, max(2.0, proj(0, DR)[2] * 0.1), cap=False)
    out.append(('stand', DR, bulwark))

    def mast(cv, g):
        frame(cv, mx, 10.3)
        H = 13.5
        cv.poly([(-0.18, 0.05), (0.18, 0.05), (0.12, -H), (-0.12, -H)], (150, 104, 62) if not night else (90, 70, 66), OL, 0.03)
        # sail
        sc = e.get('sail', (246, 238, 214))
        if night:
            sc = mix(sc, (150, 150, 170), 0.55)
        sw = math.sin(t * 1.3) * 0.15
        cv.line([(-4.0, -11.2), (4.0, -11.2)], dark, 0.12)
        cv.line([(-3.4, -4.4), (3.4, -4.4)], dark, 0.1)
        cv.poly([(-3.9, -11.1), (3.9, -11.1), (3.4 + sw, -4.5), (-3.4 + sw, -4.5)], sc, OL, 0.04)
        for k in (-1.3, 0.0, 1.3):
            cv.line([(k * 1.0, -11.1), (k * 0.9 + sw * 0.6, -4.5)], shade(sc, 0.92), 0.04)
        if e.get('emblem') == 'gift':
            # EP025: white gift emblem on Santa's red sail
            cv.poly([(-1.0, -6.0), (1.0, -6.0), (1.0, -7.8), (-1.0, -7.8)], (250, 250, 250), OL, 0.03)
            cv.line([(0, -6.0), (0, -7.8)], sc, 0.16)
            cv.line([(-1.0, -6.9), (1.0, -6.9)], sc, 0.16)
            cv.ell(-0.35, -8.05, 0.42, 0.22, (250, 250, 250), OL, 0.03, 0.4)
            cv.ell(0.35, -8.05, 0.42, 0.22, (250, 250, 250), OL, 0.03, -0.4)
        else:
            # cake emblem on the sail
            cv.poly([(-0.9, -6.2), (0.9, -6.2), (0.9, -7.2), (-0.9, -7.2)], (250, 190, 200), OL, 0.03)
            cv.poly([(-0.65, -7.2), (0.65, -7.2), (0.65, -7.9), (-0.65, -7.9)], (250, 220, 120), OL, 0.03)
            cv.line([(0, -7.9), (0, -8.3)], (240, 80, 80), 0.06)
            cv.circ(0, -8.4, 0.09, (255, 200, 60), None, 0, 8)
        # flag
        fw = math.sin(t * 5) * 0.15
        cv.poly([(0.1, -H), (1.5 + fw, -H + 0.3), (0.1, -H + 0.7)], (230, 60, 60), OL, 0.02)
        # crow's nest back half
        cv.poly(ell_pts(0, -7.6, 0.85, 0.22, 0, 20), shade(wood, 0.6), OL, 0.03)
        if night:
            glow_at(cv, g, 0.3, -3.0, 0.16, (255, 210, 120))
            cv.circ(0.3, -3.0, 0.14, (255, 230, 150), OL, 0.02, 10)
        cv.pop()
        # rigging ropes
        for (x2, h2) in ((mx - 9.0, 1.1), (mx + 9.0, 1.1), (mx - 5.0, 1.1), (mx + 5.0, 1.1)):
            cv.line([proj(mx, 10.3, 12.6)[:2], proj(x2, DR, h2)[:2]], (110, 90, 70), max(1.0, proj(0, 10.3)[2] * 0.02), cap=False)
    out.append(('stand', 10.3, mast))

    def nest_front(cv, g):
        frame(cv, mx, 10.0)
        cv.poly([(-0.85, -6.6), (0.85, -6.6), (0.85, -7.6), (-0.85, -7.6)], wood, OL, 0.03)
        for y in (-6.85, -7.15, -7.45):
            cv.line([(-0.85, y), (0.85, y)], dark, 0.03)
        cv.poly([(-0.9, -6.55), (0.9, -6.55), (0.9, -6.7), (-0.9, -6.7)], dark, OL, 0.02)
        cv.pop()
    out.append(('stand', 9.95, nest_front))

    if e.get('wx') is not None:
        def wheel(cv, g):
            frame(cv, e['wx'], 7.4)
            cv.poly([(-0.12, 0.05), (0.12, 0.05), (0.1, -1.0), (-0.1, -1.0)], dark, OL, 0.02)
            spin = e.get('spin', 0.0) * t + math.sin(t * 0.7) * 0.2
            cv.circ(0, -1.25, 0.48, None, (120, 80, 46), 0.06, 24)
            for k in range(8):
                a = spin + k * math.pi / 4
                cv.line([(0, -1.25), (math.cos(a) * 0.68, -1.25 + math.sin(a) * 0.68)], (140, 96, 58), 0.05)
                cv.circ(math.cos(a) * 0.68, -1.25 + math.sin(a) * 0.68, 0.05, (140, 96, 58), OL, 0.01, 8)
            cv.circ(0, -1.25, 0.1, (240, 200, 70), OL, 0.012, 10)
            cv.pop()
        out.append(('stand', 7.4, wheel))
    for (bx_, bD_) in e.get('barrels', ()):
        def barrel(cv, g, bx_=bx_, bD_=bD_):
            frame(cv, bx_, bD_)
            draw_barrel(cv, night)
            cv.pop()
        out.append(('stand', bD_, barrel))
    return out


def draw_barrel(cv, night=False, open_top=False):
    c = (170, 116, 66) if not night else (100, 76, 66)
    cv.poly([(-0.42, 0.0), (0.42, 0.0), (0.48, -0.42), (0.42, -0.85), (-0.42, -0.85), (-0.48, -0.42)], c, OL, 0.02)
    for y in (-0.12, -0.72):
        cv.line([(-0.44, y), (0.44, y)], (90, 90, 96), 0.04)
    for x in (-0.22, 0.0, 0.22):
        cv.line([(x, -0.02), (x, -0.83)], shade(c, 0.8), 0.012)
    cv.ell(0, -0.85, 0.42, 0.09, shade(c, 0.6) if open_top else shade(c, 1.1), OL, 0.015)


@element('lightning')
def el_lightning(e, t):
    """zig-zag lightning bolts in the sky at times strikes=[(t, x)] (pair with s.flash + thunder)"""
    def fn(cv, g):
        for (ts, x) in e.get('strikes', ()):
            if ts <= t < ts + 0.25:
                rng = random.Random(int(ts * 10))
                pts = []
                xx, hh = x, 30.0
                while hh > 6:
                    pts.append(proj(xx, 45, hh)[:2])
                    xx += rng.uniform(-1.5, 1.5)
                    hh -= rng.uniform(2, 4)
                cv.line(pts, (255, 255, 230), 4.0)
                cv.line(pts, (255, 255, 255), 1.8)
    return [('decal', 79.0, fn)]


@element('island_turtle')
def el_island_turtle(e, t):
    """far-away island that looks like a giant turtle (palms on its 'shell', a rock 'head') at depth D;
    arrive=(t0,t1,dist) slides it in"""
    def fn(cv, g):
        D = e.get('D', 40.0)
        x0 = e.get('x', 0.0) + _shift(e, t)
        sc_ = e.get('scale', 1.0)
        green = (90, 160, 90)
        sand = (236, 214, 150)
        cv.poly([proj(x0 + a * sc_, D, h * sc_)[:2] for (a, h) in ((-12, -0.3), (-10, 0.6), (10, 0.6), (12, -0.3))], sand, None, 0)
        cv.poly([proj(x0 + 9.5 * math.cos(a) * sc_, D, 0.5 + 6 * math.sin(a) * sc_)[:2] for a in [math.pi * k / 20 for k in range(21)]], green, OL, 0.5)
        for k in range(5):
            a = math.pi * (0.25 + 0.12 * k)
            cv.poly([proj(x0 + 6 * math.cos(a) * sc_, D, 0.5 + 4 * math.sin(a) * sc_)[:2]] +
                    [proj(x0 + (6 * math.cos(a) + 1.4 * math.cos(b)) * sc_, D, 0.5 + (4 * math.sin(a) + 1.0 * math.sin(b)) * sc_)[:2]
                     for b in [math.pi * j / 3 for j in range(6)]], shade(green, 0.85), None, 0)
        hx = x0 + 11.5 * sc_
        cv.poly([proj(hx + 2.2 * math.cos(a) * sc_, D, 1.6 + 1.7 * math.sin(a) * sc_)[:2] for a in [2 * math.pi * k / 20 for k in range(20)]], (140, 180, 110), OL, 0.5)
        ex, ey, s_ = proj(hx + 1.0 * sc_, D, 2.3 * sc_)
        cv.circ(ex, ey, s_ * 0.35 * sc_, (40, 40, 40), None, 0, 10)
        for k in range(4):
            px = -6 + k * 4
            hb = 0.5 + 6 * math.sin(math.acos(max(-1, min(1, px / 9.5)))) * 0.95
            b0 = proj(x0 + px * sc_, D, hb * sc_)[:2]
            b1 = proj(x0 + (px + 0.6) * sc_, D, (hb + 3.0) * sc_)[:2]
            cv.line([b0, b1], (120, 90, 60), max(1.5, proj(0, D)[2] * 0.25 * sc_))
            for j in range(5):
                a = -math.pi * (0.1 + 0.2 * j)
                cv.line([b1, (b1[0] + math.cos(a) * proj(0, D)[2] * 1.5 * sc_, b1[1] - math.sin(a) * proj(0, D)[2] * 0.6 * sc_ + proj(0, D)[2] * 0.4 * sc_)],
                        (60, 140, 70), max(1.5, proj(0, D)[2] * 0.3 * sc_))
    return [('decal', e.get('D', 40.0) + 1, fn)]

from . import tinyworld as _tinyworld  # noqa: E402,F401  (EP019 tiny garden kit)

from . import hideworld as _hideworld  # noqa: E402,F401  (EP020 hide & seek kit)
from . import seaworld as _seaworld  # noqa: E402,F401  (EP021 sea + mountain kit)
from . import reefworld as _reefworld  # noqa: E402,F401  (EP022 reef kit)
from . import antworld as _antworld  # noqa: E402,F401  (EP023 ant city kit)
from . import towerworld as _towerworld  # noqa: E402,F401  (EP024 clock tower kit)
from . import santaworld as _santaworld  # noqa: E402,F401  (EP025 Santa's flying ship kit)
from . import partyworld as _partyworld  # noqa: E402,F401  (EP026 New Year party tower kit)
from . import stripeworld as _stripeworld  # noqa: E402,F401  (EP027 runaway stripes kit)
from . import birdworld as _birdworld  # noqa: E402,F401  (EP028 flock kit)
