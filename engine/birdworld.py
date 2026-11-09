"""EP028 flock kit - the nest tree on the mountain ledge and the long flight south.

Elements:
  nest_tree(x, D, scale=1.0, shake=[(t0,t1)])  giant old pine-oak growing out of a rocky mountain ledge with 4 twig nests on its
      branches. birdworld.nest_spots(e) -> [(x, h)] = where a chick/egg sits INSIDE each nest (stand at D-0.2, rise to h).
      Solid r 0.6 (trunk only).
  flock_far(x0, x1, D, h, t0, t1, n=7)   tiny far-away V of bird silhouettes crossing the sky (decal).
  wind_lane(x0, x1, D, h, on=[(t0,t1)], dir=1)   swirling wind streaks + tumbling leaves = the visible tail-wind lane.
Items: goose_egg (var 0 still / 1 wobble / 2 cracked / 3 big cracks; +10 = speckled blue), egg_top (the flying shell top),
  shell_cap (eggshell hat - use as sp['head_items']), leaf_map (big leaf with the route: mountains -> warm sun lake), nest_front
  (front rim of a twig nest, draw 0.3 m nearer than the chick), flight_cap (small aviator cap, head item), seed_pile.
"""
import math, random
from .canvas import *
from .world import proj, frame
from .props import element, glow_at

BARK = (112, 82, 58)
TWIG = (150, 112, 70)


def nest_spots(e):
    sc = e.get('scale', 1.0)
    return [(e['x'] + dx * sc, h * sc) for (dx, h) in ((-1.9, 1.75), (1.95, 2.75), (-1.7, 3.75), (1.6, 4.7))]


def _nest(cv, x, y, w, col=TWIG):
    cv.poly(ell_pts(x, y, w, w * 0.32, 0, 20), shade(col, 0.7), OL, 0.03)
    cv.poly(ell_pts(x, y - w * 0.08, w * 0.8, w * 0.18, 0, 18), (90, 66, 44), None, 0)
    for k in range(9):
        a = -0.3 + k * 0.08
        cv.line([(x - w + k * w * 0.22, y + 0.05 + (k % 2) * 0.04), (x - w + 0.4 + k * w * 0.22, y - 0.04)], shade(col, 1.15), 0.025)


@element('nest_tree')
def el_nest_tree(e, t):
    sc = e.get('scale', 1.0)
    sh = 0.0
    for (a0, a1) in e.get('shake', ()):
        if a0 <= t < a1:
            sh = math.sin(t * 30) * 0.04

    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.push(); cv.sc(sc, sc)
        # rocky ledge roots
        cv.poly([(-2.2, 0.1), (2.4, 0.1), (1.6, -0.5), (0.6, -0.3), (-0.8, -0.55), (-1.8, -0.3)], (126, 120, 118), OL, 0.04)
        for (rx, rw) in ((-1.2, 0.4), (0.9, 0.5)):
            cv.limb([(0, -0.6), (rx, -0.1), (rx * 1.6, 0.05)], BARK, rw * 0.6)
        # trunk (slightly bent, thick)
        cv.limb([(0, 0), (0.15, -2.0), (-0.1, -4.2), (0.1 + sh, -5.8)], BARK, 0.62)
        for k in range(6):
            cv.line([(-0.12 + 0.05 * k, -0.4 - k * 0.8), (-0.05 + 0.05 * k, -0.9 - k * 0.8)], shade(BARK, 0.75), 0.04)
        # branches out to the nests
        for (dx, h) in ((-1.9, 1.75), (1.95, 2.75), (-1.7, 3.75), (1.6, 4.7)):
            s_ = 1 if dx > 0 else -1
            cv.limb([(0.05, -h + 0.55), (dx * 0.55, -h + 0.2), (dx + s_ * 0.5 + sh, -h + 0.05)], BARK, 0.2)
        # leafy crown (autumn tint) - behind the top nest
        cv.limb([(0.1 + sh, -5.4), (0.0 + sh, -6.6)], BARK, 0.4)
        for (cx, cy, r, c) in ((-1.3, -6.6, 1.2, (92, 138, 70)), (1.2, -6.8, 1.3, (110, 150, 74)), (0.0, -7.6, 1.5, (126, 160, 80)),
                               (-0.4, -6.4, 0.9, (196, 150, 74)), (0.9, -6.2, 0.7, (186, 132, 66))):
            cv.circ(cx + sh, cy, r, c, OL, 0.03, 24)
            cv.circ(cx - r * 0.3 + sh, cy - r * 0.3, r * 0.45, shade(c, 1.15), None, 0, 16)
        # nests
        for (dx, h) in ((-1.9, 1.75), (1.95, 2.75), (-1.7, 3.75), (1.6, 4.7)):
            _nest(cv, dx + sh, -h + 0.02, 0.62)
        cv.pop(); cv.pop()
    return [('stand', e['D'], fn)]


@element('flock_far')
def el_flock_far(e, t):
    t0, t1 = e.get('t0', 0.0), e.get('t1', 10.0)
    if not (t0 <= t < t1):
        return []
    u = (t - t0) / max(1e-6, t1 - t0)
    n = e.get('n', 7)

    def fn(cv, g):
        x = lerp(e['x0'], e['x1'], u)
        d = 1 if e['x1'] > e['x0'] else -1
        for k in range(n):
            row = (k + 1) // 2
            side = 1 if k % 2 else -1
            bx = x - d * row * 1.1
            bh = e['h'] + side * row * 0.5 * (1 if k else 0)
            sx, sy, sk = proj(bx, e['D'], bh)
            fl = math.sin(t * 9 + k * 1.3)
            w = 0.5 * sk
            cv.line([(sx - w, sy - fl * w * 0.4), (sx, sy + w * 0.15), (sx + w, sy - fl * w * 0.4)], (60, 56, 70), 0.06 * sk)
    return [('decal', e['D'], fn)]


@element('wind_lane')
def el_wind_lane(e, t):
    on = e.get('on')
    if on and not any(a <= t < b for (a, b) in on):
        return []
    d = e.get('dir', 1)
    rng = random.Random(e['seed'])
    streaks = [(rng.uniform(0, 1), rng.uniform(-0.6, 0.6), rng.uniform(0.6, 1.4)) for _ in range(9)]
    leaves = [(rng.uniform(0, 1), rng.uniform(-0.5, 0.5), rng.randint(0, 3)) for _ in range(7)]

    def fn(cv, g):
        x0, x1 = e['x0'], e['x1']
        L = x1 - x0
        for (u0, dh, sp) in streaks:
            u = (u0 + t * 0.35 * sp) % 1.0
            u = u if d > 0 else 1 - u
            xa = x0 + u * L
            pts = []
            for k in range(8):
                xx = xa + d * k * 0.25
                pts.append(proj(xx, e['D'], e['h'] + dh + 0.12 * math.sin(xx * 1.4 + t * 3))[:2])
            cv.line(pts, (246, 250, 255), 0.04 * proj(xa, e['D'], 0)[2])
        for (u0, dh, c) in leaves:
            u = (u0 + t * 0.28) % 1.0
            u = u if d > 0 else 1 - u
            xx = x0 + u * L
            sx, sy, sk = proj(xx, e['D'], e['h'] + dh + 0.3 * math.sin(t * 4 + u0 * 9))
            col = [(220, 140, 50), (200, 90, 50), (240, 200, 70), (150, 170, 70)][c]
            cv.push(); cv.tr(sx, sy); cv.rot(t * 6 + u0 * 9)
            cv.ell(0, 0, 0.14 * sk, 0.07 * sk, col, OL, 0.01 * sk)
            cv.pop()
    return [('decal', e['D'], fn)]


# =============================================================== items
BIRD_ITEMS = ['goose_egg', 'egg_top', 'shell_cap', 'leaf_map', 'nest_front', 'flight_cap', 'seed_pile']


def draw_bird_item(cv, kind, var=0):
    if '#' in kind:
        kind, v = kind.split('#')
        var = int(v)
    if kind == 'goose_egg':
        speck = var >= 10
        v = var % 10
        tilt = {1: 0.25 * math.sin(var * 1.7 + 1), 2: -0.12, 3: 0.08}.get(v, 0.0)
        base = (200, 228, 236) if speck else (250, 246, 232)
        cv.push(); cv.rot(tilt)
        cv.poly(ell_pts(0, -0.24, 0.17, 0.24, 0, 24), base, OL, 0.015)
        cv.ell(-0.05, -0.32, 0.05, 0.08, (255, 255, 255), None, 0, 0.3)
        if speck:
            for (px, py) in ((0.06, -0.16), (-0.08, -0.12), (0.02, -0.36), (0.09, -0.3)):
                cv.circ(px, py, 0.018, (120, 150, 170), None, 0, 6)
        if v >= 2:
            cv.line([(-0.16, -0.26), (-0.08, -0.31), (-0.02, -0.24), (0.05, -0.32), (0.12, -0.25), (0.16, -0.3)], OL, 0.014)
        if v >= 3:
            cv.line([(-0.02, -0.24), (0.0, -0.14), (-0.05, -0.08)], OL, 0.012)
            cv.line([(0.12, -0.25), (0.1, -0.15)], OL, 0.012)
        cv.pop()
    elif kind == 'egg_top':
        cv.poly(ell_pts(0, 0, 0.17, 0.2, 0, 18, math.pi, 2 * math.pi) +
                [(0.17, 0.0), (0.1, 0.05), (0.04, -0.01), (-0.03, 0.05), (-0.1, -0.01), (-0.17, 0.0)], (250, 246, 232), OL, 0.015)
    elif kind == 'shell_cap':
        # half an eggshell worn like a cap (zig-zag rim)
        pts = ell_pts(0, 0, 0.32, 0.36, 0, 18, math.pi, 2 * math.pi)
        rim = [(0.32 - k * 0.08, 0.06 if k % 2 else -0.02) for k in range(9)]
        cv.poly(pts + rim, (250, 246, 232), OL, 0.02)
        cv.ell(-0.12, -0.2, 0.06, 0.1, (255, 255, 255), None, 0, 0.4)
    elif kind == 'flight_cap':
        cv.poly(ell_pts(0, 0, 0.3, 0.3, 0, 16, math.pi, 2 * math.pi) + [(0.3, 0.05), (-0.3, 0.05)], (130, 82, 46), OL, 0.02)
        cv.line([(-0.28, -0.08), (0.28, -0.08)], (60, 50, 50), 0.04)
        for s_ in (-1, 1):
            cv.circ(s_ * 0.1, -0.1, 0.08, (150, 200, 230), OL, 0.012, 12)
    elif kind == 'leaf_map':
        # big green leaf with the route drawn on it: tree -> mountains -> sun over a lake
        cv.poly([(0, 0.1), (-0.32, -0.25), (-0.36, -0.6), (-0.15, -0.9), (0, -1.0), (0.15, -0.9), (0.36, -0.6), (0.32, -0.25)],
                (120, 180, 80), OL, 0.02)
        cv.line([(0, 0.1), (0, -0.95)], (90, 140, 60), 0.02)
        cv.circ(-0.18, -0.2, 0.06, (90, 70, 50), None, 0, 8)                        # home tree
        cv.poly([(-0.25, -0.45), (-0.12, -0.62), (0.0, -0.45)], (140, 130, 130), OL, 0.008)  # mountains
        cv.poly([(-0.05, -0.47), (0.08, -0.66), (0.2, -0.47)], (160, 150, 150), OL, 0.008)
        cv.ell(0.12, -0.82, 0.13, 0.05, (90, 170, 230), OL, 0.008)                   # warm lake
        cv.circ(0.12, -0.9, 0.05, (250, 200, 60), None, 0, 10)                       # sun
        cv.line([(-0.18, -0.24), (-0.2, -0.4), (0.0, -0.55), (0.1, -0.76)], (200, 50, 40), 0.018)
        cv.poly([(0.1, -0.8), (0.04, -0.72), (0.14, -0.73)], (200, 50, 40), None, 0)
    elif kind == 'nest_front':
        cv.poly(ell_pts(0, 0, 0.6, 0.16, 0, 18, 0, math.pi) + [(-0.6, -0.05), (0.6, -0.05)], shade(TWIG, 0.75), OL, 0.02)
        for k in range(8):
            cv.line([(-0.55 + k * 0.15, 0.08), (-0.4 + k * 0.15, -0.04)], shade(TWIG, 1.15), 0.025)
    elif kind == 'seed_pile':
        rng = random.Random(7)
        for k in range(14):
            cv.ell(rng.uniform(-0.25, 0.25), -rng.uniform(0.0, 0.12), 0.04, 0.025, (200, 160, 90), OL, 0.006, rng.uniform(0, 3))
