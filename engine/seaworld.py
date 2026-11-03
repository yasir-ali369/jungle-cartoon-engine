"""Sea + mountain kit (EP021 'The Hippo Who Couldn't Swim'): UNDER THE SEA (ground='seabed': blue water all around, light
rays from the surface, far reef silhouettes, pale sandy floor), reef corals, kelp forest, fish schools, jellyfish, bubble
streams, a sea current, a sunken rowboat; on the coast: stilt huts over the water, a wooden jetty, a rowboat that sinks,
rocky tide pools, Coconut Island on the horizon (green peak, palms, party lights at night).
Items: message bottle, party poster, swim ring (pops), flippers, banana raft, seaweed hat, beach ball, lantern buoy.
Imported at the end of props.py."""
import math, random
from .canvas import *
from .world import proj, frame, LEAF, H0, CAM
from .props import element, ground_poly, glow_at, _win
from . import items as IT

SEA_TOP = {'day': (104, 196, 232), 'sunset': (96, 150, 200), 'night': (34, 58, 104)}
SEA_DEEP = {'day': (18, 84, 156), 'sunset': (28, 70, 132), 'night': (12, 26, 66)}
SAND = {'day': (232, 214, 160), 'sunset': (150, 156, 150), 'night': (60, 74, 100)}


def draw_seabed_background(cv, loc, t):
    """under the sea: water gradient (bright near the surface at the top), moving light rays, far reef humps, sandy floor"""
    sk = loc.sky if loc.sky in SEA_TOP else 'day'
    top, deep = SEA_TOP[sk], SEA_DEEP[sk]
    for i in range(14):
        ya, yb = lerp(-1600, H0 + 2, i / 14), lerp(-1600, H0 + 2, (i + 1) / 14) + 1
        cv.poly([(-3000, ya), (4300, ya), (4300, yb), (-3000, yb)], mix(top, deep, (i / 14) ** 0.8), None, 0)
    # far reef humps (two layers)
    for (Dd, sc, cc) in ((75, 1.0, mix(deep, (20, 60, 100), 0.4)), (45, 0.8, mix(deep, (40, 90, 110), 0.5))):
        pts = [proj(x, Dd, h * sc)[:2] for x, h in (loc.hills if Dd > 50 else loc.canopy)]
        pts = [(pts[0][0], H0 + 60)] + pts + [(pts[-1][0], H0 + 60)]
        cv.poly(pts, cc, None, 0)
    # sandy sea floor bands
    base = SAND[sk]
    depths = [40, 20, 12, 8, 5, 3, 1.0]
    prev = H0 - 4
    for i, D in enumerate(depths):
        y = proj(0, D, 0)[1]
        cv.poly([(-3000, prev), (4300, prev), (4300, y + 1), (-3000, y + 1)], mix(mix(top, deep, 0.45), mix(base, top, 0.15), (i / 6) ** 1.4), None, 0)
        prev = y
    cv.poly([(-3000, prev), (4300, prev), (4300, 3000), (-3000, 3000)], mix(base, top, 0.1), None, 0)
    # sand ripples + floating specks
    rng = random.Random(loc.seed)
    for k in range(60):
        D = rng.uniform(3.0, 30.0)
        x = rng.uniform(-40, 40)
        a, b = proj(x, D), proj(x + rng.uniform(0.6, 1.4), D)
        cv.line([a[:2], b[:2]], shade(base, 0.9), max(1.0, a[2] * 0.03))
    for k in range(50):
        x = rng.uniform(-30, 30) + math.sin(t * 0.4 + k) * 0.5
        D = rng.uniform(4, 25)
        h = (rng.uniform(0, 8) + t * 0.15) % 8
        bx, by, s_ = proj(x, D, h)
        cv.circ(bx, by, max(0.8, s_ * 0.03), mix(top, (255, 255, 255), 0.5), None, 0, 6)


def sea_overlay(cv, loc, t):
    """sea current streaks over the whole frame (loc.current = [(t0, t1, dir)])"""
    w = _win(t, getattr(loc, 'current', None))
    if not w:
        return
    dr = w[2] if len(w) > 2 else 1
    u = min(1.0, (t - w[0]) / 1.0, (w[1] - t) / 1.0)
    rng = random.Random(7)
    for k in range(int(70 * u)):
        hw, hh = 700 / CAM.Z, 380 / CAM.Z
        y = CAM.cy + rng.uniform(-hh, hh)
        x = 640 - hw + ((rng.uniform(0, 2 * hw) + dr * t * 600 / CAM.Z * rng.uniform(0.8, 1.2)) % (2 * hw))
        L = rng.uniform(60, 160) / CAM.Z
        cv.line([(x, y), (x + dr * L, y + rng.uniform(-6, 6))], (210, 236, 250), 1.6)


@element('reef_coral')
def el_reef_coral(e, t):
    """bright reef coral: form 0 branching (antler), 1 round brain coral, 2 fan; col = colour; scale. Solid r 0.5 (kind 1: 0.7)."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        col = e.get('col', (250, 120, 120))
        kd = e.get('form', 0)
        sw = math.sin(t * 1.4 + e['seed']) * 0.04
        if kd == 0:
            # branching coral, drawn with an explicit stack (a recursive closure here made a reference cycle that kept
            # every frame's canvas alive -> the EP022 render ran out of memory)
            stack = [(0.0, 0.0, a, 0.55, 0) for a in (-0.5, 0.0, 0.5)]
            while stack:
                x, y, a, L, d = stack.pop()
                x2, y2 = x + math.sin(a + sw) * L, y - math.cos(a + sw) * L
                cv.line([(x, y), (x2, y2)], OL, 0.11 * (0.8 ** d) + 0.03)
                cv.line([(x, y), (x2, y2)], col, 0.11 * (0.8 ** d))
                if d < 3:
                    stack.append((x2, y2, a - 0.45, L * 0.75, d + 1))
                    stack.append((x2, y2, a + 0.45, L * 0.75, d + 1))
                else:
                    cv.circ(x2, y2, 0.06, shade(col, 1.15), None, 0, 8)
        elif kd == 1:
            cv.poly(ell_pts(0, 0.02, 0.8, 0.75, 0, 24, math.pi, 2 * math.pi) + [(0.8, 0.02), (-0.8, 0.02)], col, OL, 0.02)
            for j in range(5):
                cv.line(ell_pts(0, 0.02, 0.15 + 0.13 * j, 0.14 + 0.12 * j, 0, 16, math.pi * 1.1, math.pi * 1.9), shade(col, 0.8), 0.025)
        else:
            cv.line([(0, 0), (0, -0.3)], shade(col, 0.7), 0.06)
            pts = ell_pts(0, -0.9, 0.8, 0.7, 0, 22, math.pi * 1.0, math.pi * 2.0)
            cv.poly(pts + [(0.0, -0.3)], col, OL, 0.02)
            for j in range(7):
                a = math.pi * (1.0 + j / 6)
                cv.line([(0, -0.3), (math.cos(a) * 0.75, -0.9 + math.sin(a) * 0.65)], shade(col, 0.78), 0.02)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('kelp')
def el_kelp(e, t):
    """kelp forest: tall swaying brown-green ribbons from x0..x1 at D (n stalks, height h). current=[(t0,t1,dir)] bends
    them hard; tangle=(t0, t1, x, h) wraps a few around a point (somebody stuck)."""
    rng = random.Random(e['seed'])
    hh = e.get('h', 4.5)
    stalks = [(rng.uniform(e['x0'], e['x1']), rng.uniform(0.75, 1.15), rng.random()) for _ in range(e.get('n', 12))]

    def fn(cv, g):
        cur = _win(t, e.get('current'))
        bend = 0.0
        if cur:
            u = min(1.0, (t - cur[0]) / 0.8, (cur[1] - t) / 0.8)
            bend = (cur[2] if len(cur) > 2 else 1) * 1.3 * u
        for (x, k, ph) in sorted(stalks):
            frame(cv, x, e['D'])
            H = hh * k
            sw = math.sin(t * 1.1 + ph * 6) * 0.35 + bend
            pts = bez((0, 0), (sw * 0.2, -H * 0.35), (sw * 0.6, -H * 0.7), (sw, -H), 16)
            col = (110, 120, 44) if ph > 0.5 else (134, 132, 52)
            cv.line(pts, OL, 0.16)
            cv.line(pts, col, 0.12)
            for j in range(2, 16, 2):
                px, py = pts[j]
                a = 1 if j % 4 else -1
                cv.ell(px + a * 0.2, py, 0.24, 0.08, shade(col, 1.12), OL, 0.006, a * (0.5 + 0.2 * math.sin(t * 2 + j)))
            cv.pop()
        tg = e.get('tangle')
        if tg and tg[0] <= t < tg[1]:
            frame(cv, tg[2], e['D'] - 0.4, tg[3])
            for j in range(3):
                cv.line(ell_pts(0, -0.1 * j, 0.45, 0.16, 0.2 * j, 18), (100, 136, 58), 0.07)
            cv.pop()
    return [('stand', e['D'], fn)]


@element('fish_school')
def el_fish_school(e, t):
    """a school of small fish swimming in a loop around (x, D, h): n fish, col, r = loop radius, dir = +1/-1.
    part=[(t0, t1)] -> the school splits apart (makes room for somebody walking through)."""
    rng = random.Random(e['seed'])
    fish = [(rng.uniform(-1, 1), rng.uniform(-0.5, 0.5), rng.uniform(-0.6, 0.6), rng.random()) for _ in range(e.get('n', 14))]
    col = e.get('col', (250, 200, 60))
    r = e.get('r', 3.0)
    dr = e.get('dir', 1)

    def fn(cv, g):
        pw = _win(t, e.get('part'))
        pu = 0.0
        if pw:
            pu = min(1.0, (t - pw[0]) / 0.6, (pw[1] - t) / 0.6)
        for (fx, fd, fh, ph) in fish:
            a = dr * t * 0.5 + ph * 0.6
            x = e['x'] + math.cos(a) * r + fx * 0.9
            D = e['D'] + fd + math.sin(a) * 0.6
            h = e.get('h', 2.0) + fh + math.sin(t * 2 + ph * 9) * 0.1
            if pu:
                h += (1 if fh > 0 else -1) * 1.6 * pu
            frame(cv, x, D, h)
            fdir = -dr * (1 if math.sin(a) >= 0 else -1)
            cv.sc(fdir * 1.7, 1.7)
            cv.ell(0, 0, 0.22, 0.11, col, OL, 0.012)
            cv.poly([(-0.18, 0), (-0.34, -0.1), (-0.34, 0.1)], shade(col, 0.85), OL, 0.01)
            cv.line([(0.0, -0.1), (0.02, 0.1)], shade(col, 0.7), 0.02)
            cv.circ(0.12, -0.02, 0.025, OL, None, 0, 6)
            cv.pop()
    return [('stand', e['D'] - 0.6, fn)]


@element('jellyfish')
def el_jellyfish(e, t):
    """n soft pink jellyfish pulsing up and down around (x, D, h); glow=True = they shine (dusk / night sea)"""
    rng = random.Random(e['seed'])
    js = [(rng.uniform(-3, 3), rng.uniform(-0.8, 0.8), rng.uniform(-1, 1), rng.random()) for _ in range(e.get('n', 4))]

    def fn(cv, g):
        for (jx, jd, jh, ph) in js:
            pulse = math.sin(t * 2.2 + ph * 6)
            frame(cv, e['x'] + jx + math.sin(t * 0.3 + ph) * 0.5, e['D'] + jd, e.get('h', 3.0) + jh + math.sin(t * 0.7 + ph * 5) * 0.4)
            col = (246, 160, 214) if ph > 0.4 else (170, 190, 250)
            w = 0.38 * (1 + 0.08 * pulse)
            if e.get('glow'):
                glow_at(cv, g, 0, -0.2, 0.35, col)
            for k in range(5):
                xx = -w * 0.7 + k * w * 0.35
                cv.line(bez((xx, -0.1), (xx + 0.1 * pulse, 0.25), (xx - 0.1, 0.5), (xx + 0.05 * pulse, 0.8), 8), shade(col, 0.9), 0.025)
            cv.poly(ell_pts(0, -0.1, w, 0.36 * (1 - 0.06 * pulse), 0, 20, math.pi, 2 * math.pi) + [(w, -0.08), (-w, -0.08)],
                    col, OL, 0.012)
            cv.circ(-w * 0.35, -0.3, 0.06, (255, 240, 250), None, 0, 8)
            cv.pop()
    return [('stand', e['D'], fn)]


@element('bubble_stream')
def el_bubble_stream(e, t):
    """a little column of bubbles rising from the sea floor (decor)"""
    def fn(cv, g):
        for k in range(8):
            u = (t * 0.35 + k / 8) % 1.0
            frame(cv, e['x'] + math.sin(t * 2 + k) * 0.08, e['D'], u * e.get('h', 6.0))
            cv.circ(0, 0, 0.05 + 0.06 * u, None, (230, 246, 255), 0.018, 10)
            cv.pop()
    return [('stand', e['D'], fn)]


@element('sunken_boat')
def el_sunken_boat(e, t):
    """an old sunken rowboat half in the sand, tilted, with a little seaweed (solid r 1.4)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        cv.rot(-0.18)
        col = (118, 86, 64)
        cv.poly([(-1.6, -0.2), (1.6, -0.6), (1.3, 0.1), (-1.3, 0.3)], col, OL, 0.025)
        for j in range(4):
            cv.line([(-1.5 + j * 0.05, -0.1 + j * 0.1), (1.5 - j * 0.07, -0.5 + j * 0.1)], shade(col, 0.75), 0.025)
        cv.line([(0.2, -0.4), (0.4, -1.6)], shade(col, 0.8), 0.07)
        for j in range(3):
            cv.line(bez((-1.0 + j * 0.8, -0.2), (-0.9 + j * 0.8, -0.6), (-1.1 + j * 0.8, -0.9), (-1.0 + j * 0.8 + math.sin(t + j) * 0.1, -1.2), 8),
                    (90, 150, 70), 0.04)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('stilt_hut')
def el_stilt_hut(e, t):
    """fisherman's hut on stilts standing in the sea (thatched roof, round window, nets hanging); lit=True glows.
    Stands IN water on purpose (allowed)."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        wood = e.get('col', (170, 120, 70))
        for sx in (-1.3, -0.4, 0.5, 1.3):
            cv.line([(sx, 0.3), (sx, -1.4)], shade(wood, 0.6), 0.1)
        cv.poly([(-1.6, -1.4), (1.6, -1.4), (1.6, -1.55), (-1.6, -1.55)], shade(wood, 0.8), OL, 0.02)
        cv.poly([(-1.3, -1.55), (1.3, -1.55), (1.3, -2.9), (-1.3, -2.9)], wood, OL, 0.025)
        for j in range(6):
            cv.line([(-1.28, -1.75 - j * 0.2), (1.28, -1.75 - j * 0.2)], shade(wood, 0.82), 0.02)
        cv.poly([(-1.8, -2.8), (1.8, -2.8), (0.0, -4.1)], (214, 180, 100), OL, 0.03)
        for j in range(8):
            cv.line([(-1.6 + j * 0.45, -2.85), (-0.1 + j * 0.03, -3.95)], (186, 150, 80), 0.02)
        lit = e.get('lit')
        cv.circ(-0.6, -2.25, 0.3, (255, 214, 120) if lit else (150, 200, 230), OL, 0.02, 16)
        if lit:
            glow_at(cv, g, -0.6, -2.25, 0.9, (255, 200, 110))
        cv.poly([(0.3, -1.55), (0.95, -1.55), (0.95, -2.5), (0.3, -2.5)], shade(wood, 0.6), OL, 0.02)
        # fishing net
        for j in range(5):
            cv.line([(1.35, -2.6 + j * 0.15), (1.9, -2.2 + j * 0.15 + math.sin(t + j) * 0.03)], (230, 230, 220), 0.012)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('jetty')
def el_jetty(e, t):
    """long wooden walkway on posts over the sea from x0..x1 at D (width w). Characters may walk on it (dry)."""
    x0, x1, D, w = e['x0'], e['x1'], e['D'], e.get('w', 1.4)

    def deck(cv, g):
        ground_poly(cv, [(x0, D - w / 2), (x1, D - w / 2), (x1, D + w / 2), (x0, D + w / 2)], (186, 140, 90))
        x = x0
        while x < x1:
            a, b = proj(x, D - w / 2), proj(x, D + w / 2)
            cv.line([a[:2], b[:2]], (150, 108, 66), max(1.0, a[2] * 0.03))
            x += 0.45
        for xx in (x0, x1):
            pass
        y0 = proj(x0, D - w / 2)
        y1 = proj(x1, D - w / 2)
        cv.line([y0[:2], y1[:2]], (120, 84, 50), max(1.0, y0[2] * 0.06))
        x = x0 + 0.6
        while x < x1:
            a = proj(x, D - w / 2)
            b = proj(x, D - w / 2, -0.6)
            cv.line([a[:2], b[:2]], (110, 76, 46), max(1.0, a[2] * 0.12))
            x += 2.2
    return [('decal', D + w / 2 + 0.01, deck)]


@element('rowboat')
def el_rowboat(e, t):
    """little red rowboat on the water (bobs). sink=t -> from t it tips and goes down under the water (gone after ~1.6 s).
    A character can stand IN it (give ok_water). Hull drawn in front."""
    sk = e.get('sink')
    col = e.get('col', (200, 70, 60))

    def pose():
        bob = math.sin(t * 2.0 + e['seed']) * 0.04
        rk = math.sin(t * 1.6 + e['seed']) * 0.03
        if sk is not None and t >= sk:
            u = min(1.0, (t - sk) / 1.6)
            bob -= 1.0 * u
            rk += 0.35 * math.sin(min(1.0, u * 2) * math.pi / 2)
        return bob, rk

    def front(cv, g):
        if sk is not None and t >= sk + 1.6:
            return
        bob, rk = pose()
        frame(cv, e['x'], e['D'] - 0.25, bob)
        cv.rot(rk)
        w = e.get('w', 2.6)
        cv.poly([(-w / 2 - 0.2, -0.55), (w / 2 + 0.2, -0.55), (w / 2 - 0.15, 0.05), (-w / 2 + 0.15, 0.05)], col, OL, 0.025)
        cv.line([(-w / 2, -0.4), (w / 2, -0.4)], (250, 250, 250), 0.06)
        cv.pop()
        # water line in front of the hull
        a, b = proj(e['x'] - 1.8, e['D'] - 0.3), proj(e['x'] + 1.8, e['D'] - 0.3)
        cv.line([(a[0], a[1] + 2), (b[0], b[1] + 2)], (210, 236, 250), max(1.0, a[2] * 0.04))
    return [('stand', e['D'] - 0.25, front)]


@element('coconut_island')
def el_coconut_island(e, t):
    """Coconut Island on the sea horizon: sandy island with a green mountain peak and palms. night=True -> party lights
    + a bonfire glow; scale (default 1). Put it far (D 35-60)."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0) * 2.4
        cv.sc(s)
        night = e.get('night', False)
        sand = (236, 214, 150) if not night else (110, 110, 120)
        green = (90, 160, 80) if not night else (40, 70, 66)
        cv.poly(ell_pts(0, 0.05, 2.6, 0.5, 0, 26, math.pi, 2 * math.pi), sand, OL, 0.03)
        cv.poly([(-1.6, -0.2), (-0.5, -1.9), (0.1, -2.3), (0.7, -1.7), (1.7, -0.25)], green, OL, 0.03)
        cv.poly([(-0.2, -2.15), (0.1, -2.3), (0.35, -2.05), (0.1, -1.9)], shade(green, 1.2), None, 0)
        for (px, ph) in ((-2.0, 1.2), (1.9, 1.0), (2.3, 0.8)):
            cv.line([(px, -0.1), (px + 0.15, -ph)], (130, 90, 50) if not night else (60, 50, 50), 0.07)
            for k in range(5):
                a = -1.2 + k * 0.6
                cv.line(qbez((px + 0.15, -ph), (px + 0.15 + math.sin(a) * 0.3, -ph - 0.2), (px + 0.15 + math.sin(a) * 0.6, -ph + 0.1), 6),
                        green, 0.06)
        if night:
            for k in range(9):
                x = -1.8 + k * 0.45
                col = [(255, 90, 90), (255, 210, 70), (90, 200, 255)][k % 3]
                tw = 0.7 + 0.3 * math.sin(t * 4 + k)
                cv.circ(x, -0.35 - 0.08 * math.sin(k), 0.06, shade(col, tw), None, 0, 8)
                glow_at(cv, g, x, -0.35, 0.2, col)
            glow_at(cv, g, 0.4, -0.3, 0.7, (255, 160, 80))
        cv.pop()
    return [('stand', e['D'], fn)]


# ============================================================== items
SEA_ITEMS = ['bubbles', 'bottle', 'party_poster', 'swim_ring', 'flippers', 'banana_raft', 'seaweed_hat', 'beach_ball', 'shell_pile']


def draw_sea_item(cv, kind, var=0):
    if kind == 'bubbles':
        # a little cluster of bubbles on / in the water (var = animation phase)
        for k in range(5):
            u = ((var * 0.23 + k * 0.21) % 1.0)
            cv.circ(math.sin(k * 2.1 + var) * 0.18, -0.05 - u * 0.4, 0.04 + 0.05 * (k % 3) * (1 - u * 0.5), None, (236, 248, 255), 0.02, 10)
    elif kind == 'bottle':
        g = (120, 200, 170)
        cv.poly([(-0.07, 0.0), (0.07, 0.0), (0.07, -0.22), (0.03, -0.3), (0.03, -0.38), (-0.03, -0.38), (-0.03, -0.3), (-0.07, -0.22)],
                g, OL, 0.012)
        cv.poly([(-0.035, -0.06), (0.035, -0.06), (0.035, -0.2), (-0.035, -0.2)], (250, 236, 200), None, 0)
        cv.poly([(-0.035, -0.38), (0.035, -0.38), (0.03, -0.43), (-0.03, -0.43)], (160, 110, 70), OL, 0.008)
    elif kind == 'party_poster':
        # rolled-open paper: Coconut Island + full moon + lanterns (the goal picture)
        cv.poly([(-0.42, 0.0), (0.42, 0.0), (0.42, -0.6), (-0.42, -0.6)], (252, 240, 210), OL, 0.012)
        cv.poly([(-0.36, -0.06), (0.36, -0.06), (0.36, -0.46), (-0.36, -0.46)], (40, 60, 120), None, 0)
        cv.circ(0.2, -0.36, 0.06, (250, 248, 220), None, 0, 12)
        cv.poly([(-0.3, -0.1), (-0.12, -0.24), (0.0, -0.3), (0.1, -0.22), (0.3, -0.1)], (70, 140, 80), None, 0)
        cv.ell(0.0, -0.1, 0.32, 0.04, (236, 214, 150), None, 0)
        for k in range(5):
            cv.circ(-0.24 + k * 0.12, -0.16, 0.018, [(255, 90, 90), (255, 210, 70), (90, 200, 255)][k % 3], None, 0, 6)
        cv.text(0, -0.53, 'MOON PARTY', 0.06, (200, 50, 50))
        cv.text(0, -0.03, 'COCONUT ISLAND', 0.035, (60, 60, 90))
    elif kind == 'swim_ring':
        if var == 1:
            for k in range(6):
                a = k * 1.05
                cv.ell(math.cos(a) * 0.25, -0.05 + math.sin(a) * 0.08, 0.12, 0.04, (240, 90, 90) if k % 2 else (250, 250, 250), OL, 0.008, a)
        else:
            cv.line(ell_pts(0, 0, 0.36, 0.12, 0, 30), OL, 0.13)
            for k in range(8):
                a0, a1 = k * math.pi / 4, (k + 1) * math.pi / 4
                cv.line(ell_pts(0, 0, 0.36, 0.12, 0, 6, a0, a1), (240, 80, 80) if k % 2 else (250, 250, 250), 0.11)
    elif kind == 'flippers':
        for s in (-1, 1):
            cv.poly([(s * 0.12 - 0.07, 0.0), (s * 0.12 + 0.07, 0.0), (s * 0.12 + 0.16, 0.04), (s * 0.12 + s * 0.3, 0.04),
                     (s * 0.12 + s * 0.3, 0.0), (s * 0.12 + 0.06, -0.06)], (60, 160, 240), OL, 0.01)
    elif kind == 'banana_raft':
        for k in range(6):
            cv.ell(-0.75 + k * 0.3, -0.08, 0.16, 0.1, (250, 214, 70), OL, 0.01)
        cv.line([(-0.9, -0.1), (0.9, -0.1)], (130, 90, 50), 0.03)
    elif kind == 'seaweed_hat':
        # wet seaweed draped on the head (base = head top): strands flop to the sides, the face stays free
        cv.ell(0, -0.02, 0.3, 0.09, (70, 136, 56), OL, 0.01)
        for s_ in (-1, 1):
            for k in range(3):
                x0 = s_ * (0.12 + k * 0.07)
                cv.line(bez((x0, -0.04), (x0 + s_ * 0.12, -0.12), (x0 + s_ * 0.22, 0.02), (x0 + s_ * 0.2, 0.16 + 0.04 * k), 8),
                        (80, 146, 62) if k % 2 else (64, 124, 50), 0.05)
        cv.line(bez((0.0, -0.06), (0.05, -0.25), (-0.1, -0.3), (-0.02, -0.4), 8), (80, 146, 62), 0.05)
    elif kind == 'beach_ball':
        cv.circ(0, -0.25, 0.25, (250, 250, 250), OL, 0.014, 24)
        for k, c in enumerate([(240, 70, 80), (250, 200, 50), (70, 150, 240)]):
            a0 = k * 2.1
            cv.poly(ell_pts(0, -0.25, 0.25, 0.25, 0, 10, a0, a0 + 1.0) + [(0, -0.25)], c, None, 0)
        cv.line(ell_pts(0, -0.25, 0.25, 0.25, 0, 30), OL, 0.014)
    elif kind == 'shell_pile':
        for k in range(5):
            cv.ell(-0.2 + k * 0.1, -0.04 - (k % 2) * 0.05, 0.08, 0.06, [(250, 200, 190), (250, 230, 200), (230, 180, 220)][k % 3], OL, 0.008)
    else:
        cv.circ(0, -0.03, 0.06, (200, 200, 200), OL, 0.012)
