"""Hide & seek kit (EP020 'Tito Can't Hide!'): the tall GIRAFFE HOUSE (two-storey log cabin with a flat roof deck, chimney,
outside staircase and a flower arch over the stairs), farm field bits (haystacks, corn rows, a black-and-white striped fence
a zebra disappears against), savanna termite mounds + meerkat holes, a thin tall tree whose branch bends, the HIDE & SEEK CUP
board, and items (cup flyer, leaf/palm/hay disguise crowns, lily-pad hat, hippo peeking out of the water).
Imported at the end of props.py."""
import math, random
from .canvas import *
from .world import proj, frame, LEAF
from .props import element, ground_poly, glow_at, _win
from . import items as IT

LOG = (156, 102, 60)

# geometry of the giraffe house (relative to its x, scale 1): roof deck height, staircase from the roof edge to the ground
HOUSE_ROOF = 3.4
STAIR_X0 = 2.45          # top step starts here (h = HOUSE_ROOF)
STAIR_RUN = 0.42         # horizontal step length
STAIR_N = 10             # number of steps (each 0.34 m lower)
ARCH = (3.7, 5.3, 4.95)  # flower arch over the stairs: x0, x1 (relative), bottom beam height


def stair_h(e, x):
    """height of the stair tread under world x for a giraffe_house element e (0 beyond the bottom)"""
    rx = x - e['x']
    if rx <= STAIR_X0:
        return HOUSE_ROOF
    k = int((rx - STAIR_X0) / STAIR_RUN) + 1
    return max(0.0, HOUSE_ROOF * (1 - k / STAIR_N))


def stair_points(e):
    """[(x, h)] centres of every tread from the top landing to the ground"""
    pts = [(e['x'] + STAIR_X0 - 0.3, HOUSE_ROOF)]
    for k in range(1, STAIR_N + 1):
        pts.append((e['x'] + STAIR_X0 + (k - 0.5) * STAIR_RUN, HOUSE_ROOF * (1 - k / STAIR_N)))
    pts.append((e['x'] + STAIR_X0 + STAIR_N * STAIR_RUN + 0.5, 0.0))
    return pts


@element('giraffe_house')
def el_giraffe_house(e, t):
    """the giraffes' TALL two-storey log cabin: flat roof deck (stand at h 3.4, D-0.15, x-2.3..x+2.3), brick chimney on the left
    (x-1.6, 1.7 m above the roof - hide behind it), flower pot on the roof, outside wooden staircase on the right going DOWN to
    the right (10 steps from x+2.45/h 3.4 to x+6.65/h 0; use hideworld.stair_points), a flower arch over the stairs (beam at
    h 4.95 between x+3.7..x+5.3: duck under it!). lit=True windows glow, party=True string lights on the railing. Solid r 2.4."""
    lit = e.get('lit', False)

    def body(cv, g):
        frame(cv, e['x'], e['D'])
        R = HOUSE_ROOF
        # walls (two floors)
        cv.poly([(-2.4, 0.02), (2.4, 0.02), (2.4, -R), (-2.4, -R)], LOG, OL, 0.03)
        for k in range(12):
            y = -0.15 - k * 0.27
            cv.line([(-2.38, y), (2.38, y)], shade(LOG, 0.78), 0.035)
            for sx in (-2.45, 2.45):
                cv.circ(sx, y, 0.12, shade(LOG, 1.15), OL, 0.012, 10)
        cv.line([(-2.4, -1.75), (2.4, -1.75)], shade(LOG, 0.6), 0.06)
        # tall giraffe door (very tall + narrow - giraffe sized)
        cv.poly([(-0.42, 0.02), (0.42, 0.02), (0.42, -2.6), (-0.42, -2.6)], (90, 56, 34), OL, 0.025)
        cv.poly(ell_pts(0, -2.6, 0.42, 0.3, 0, 14, math.pi, 2 * math.pi) + [(0.42, -2.6), (-0.42, -2.6)], (90, 56, 34), OL, 0.025)
        cv.circ(0.27, -1.2, 0.05, (230, 190, 80), None, 0, 8)
        # windows: 2 down, 2 up
        for (wx, wy) in ((-1.5, -0.9), (1.5, -0.9), (-1.5, -2.55), (1.5, -2.55)):
            col = (255, 214, 120) if lit else (150, 200, 230)
            cv.poly([(wx - 0.38, wy + 0.3), (wx + 0.38, wy + 0.3), (wx + 0.38, wy - 0.3), (wx - 0.38, wy - 0.3)], col, OL, 0.025)
            cv.line([(wx, wy + 0.3), (wx, wy - 0.3)], OL, 0.02)
            cv.line([(wx - 0.38, wy), (wx + 0.38, wy)], OL, 0.02)
            cv.poly([(wx - 0.48, wy + 0.32), (wx + 0.48, wy + 0.32), (wx + 0.44, wy + 0.42), (wx - 0.44, wy + 0.42)], (110, 170, 80), OL, 0.012)
            for j in range(4):
                cv.circ(wx - 0.33 + j * 0.22, wy + 0.32, 0.07, (250, 120, 150) if j % 2 else (250, 210, 70), None, 0, 8)
            if lit:
                glow_at(cv, g, wx, wy, 0.8, (255, 200, 110))
        # sign with two giraffe heads
        cv.poly([(-0.85, -3.05), (0.85, -3.05), (0.85, -2.95 - 0.0), (-0.85, -2.95)], shade(LOG, 0.6), None, 0)
        # roof deck edge
        cv.poly([(-2.55, -R), (2.55, -R), (2.55, -R - 0.13), (-2.55, -R - 0.13)], shade(LOG, 0.7), OL, 0.02)
        # chimney on the roof (left)
        cx = -1.6
        cv.poly([(cx - 0.32, -R), (cx + 0.32, -R), (cx + 0.32, -R - 1.7), (cx - 0.32, -R - 1.7)], (176, 86, 66), OL, 0.025)
        for j in range(6):
            y = -R - 0.15 - j * 0.28
            cv.line([(cx - 0.3, y), (cx + 0.3, y)], (140, 64, 50), 0.02)
        cv.poly([(cx - 0.4, -R - 1.7), (cx + 0.4, -R - 1.7), (cx + 0.4, -R - 1.84), (cx - 0.4, -R - 1.84)], (120, 60, 50), OL, 0.02)
        if e.get('smoke', True) and not e.get('party'):
            for k in range(4):
                ph = (t * 0.35 + k / 4) % 1.0
                cv.circ(cx + math.sin(ph * 6 + k) * 0.2 + ph * 0.5, -R - 2.0 - ph * 1.8, 0.14 + ph * 0.3,
                        mix((236, 236, 240), (206, 214, 224), ph), None, 0, 14)
        # flower pot on the roof (right)
        px = 1.7
        cv.poly([(px - 0.28, -R), (px + 0.28, -R), (px + 0.36, -R - 0.42), (px - 0.36, -R - 0.42)], (200, 110, 70), OL, 0.02)
        for j in range(5):
            a = -0.9 + j * 0.45
            cv.line([(px, -R - 0.4), (px + math.sin(a) * 0.35, -R - 0.85 - math.cos(a) * 0.1)], (70, 140, 60), 0.03)
            cv.circ(px + math.sin(a) * 0.35, -R - 0.88 - math.cos(a) * 0.1, 0.1, (250, 90, 110) if j % 2 else (255, 200, 60), OL, 0.01, 10)
        cv.pop()

    def stairs(cv, g):
        # outside staircase on the right: stringer + treads + posts + handrail, then the flower arch
        frame(cv, e['x'], e['D'] - 0.1)
        R, X0, RUN, N = HOUSE_ROOF, STAIR_X0, STAIR_RUN, STAIR_N
        wood = (140, 92, 54)
        top = (X0, -R)
        bot = (X0 + N * RUN, 0.0)
        cv.poly([(X0 - 0.05, -R + 0.02), (X0 + 0.3, -R + 0.02), bot, (bot[0] - 0.55, 0.0)], shade(wood, 0.8), OL, 0.025)
        for k in range(N):
            hy = -R * (1 - (k + 1) / N)
            x0 = X0 + k * RUN
            cv.poly([(x0, hy), (x0 + RUN, hy), (x0 + RUN, hy + 0.1), (x0, hy + 0.1)], (186, 134, 84), OL, 0.018)
            cv.poly([(x0, hy - (R / N)), (x0 + 0.04, hy - (R / N)), (x0 + 0.04, hy), (x0, hy)], shade(wood, 0.7), None, 0)
        # handrail posts + rail
        for k in range(0, N + 1, 2):
            x = X0 + k * RUN
            hy = -R * (1 - k / N)
            cv.line([(x, hy), (x, hy - 0.9)], shade(wood, 0.9), 0.05)
        cv.line([(X0, -R - 0.9), (X0 + N * RUN, -0.9)], shade(wood, 1.05), 0.07)
        cv.line([(X0, -R - 0.9), (X0 + N * RUN, -0.9)], OL, 0.012)
        # flower arch over the stairs
        a0, a1, ah = ARCH
        for xx in (a0, a1):
            base = -max(0.0, R * (1 - int((xx - X0) / RUN + 1) / N))
            cv.line([(xx, base), (xx, -ah - 0.25)], (120, 84, 50), 0.08)
        cv.poly([(a0 - 0.2, -ah), (a1 + 0.2, -ah), (a1 + 0.2, -ah - 0.18), (a0 - 0.2, -ah - 0.18)], (130, 90, 56), OL, 0.02)
        rng = random.Random(7)
        for j in range(16):
            x = lerp(a0 - 0.1, a1 + 0.1, j / 15)
            cv.circ(x, -ah - 0.1 + rng.uniform(-0.12, 0.12), 0.13, (70 + 20 * (j % 3), 150, 64), None, 0, 10)
            if j % 2 == 0:
                cv.circ(x + 0.05, -ah - 0.12 + rng.uniform(-0.1, 0.1), 0.08, (250, 110, 150) if j % 4 else (255, 220, 80), OL, 0.008, 8)
        # bonk window: the arch shakes
        cv.pop()

    def rail(cv, g):
        frame(cv, e['x'], e['D'] - 0.3)
        R = HOUSE_ROOF
        rc = shade(LOG, 0.8)
        cv.line([(-2.45, -R - 0.42), (2.3, -R - 0.42)], rc, 0.07)
        for k in range(10):
            xx = -2.45 + k * 0.52
            cv.line([(xx, -R - 0.06), (xx, -R - 0.42)], rc, 0.05)
        if e.get('party'):
            for k in range(14):
                xx = -2.4 + k * 0.36
                sag = 0.08 * math.sin(math.pi * (k % 7) / 6)
                col = [(255, 90, 90), (255, 210, 70), (90, 200, 255), (140, 230, 110)][k % 4]
                tw = 0.75 + 0.25 * math.sin(t * 5 + k)
                cv.circ(xx, -R - 0.44 + sag, 0.07, shade(col, tw), OL, 0.008, 8)
        cv.pop()
    return [('stand', e['D'], body), ('stand', e['D'] - 0.1, stairs), ('stand', e['D'] - 0.3, rail)]


@element('haystack')
def el_haystack(e, t):
    """golden haystack dome (~1.9 m * scale). shake=[(t0,t1)] wobbles (someone inside), burst=t throws hay around. Solid r 0.9."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        wob = math.sin(t * 25) * 0.06 if _win(t, e.get('shake')) else 0.0
        col = (232, 192, 86)
        cv.poly(ell_pts(wob * 0.5, 0.05, 1.25, 1.9, 0, 30, math.pi, 2 * math.pi) + [(1.25, 0.05), (-1.25, 0.05)], col, OL, 0.03)
        rng = random.Random(e['seed'])
        for k in range(40):
            a = rng.uniform(math.pi * 1.08, math.pi * 1.92)
            q = rng.uniform(0.25, 0.95)
            x0, y0 = math.cos(a) * 1.25 * q + wob * q, math.sin(a) * 1.9 * q
            ang = rng.uniform(-0.6, 0.6)
            cv.line([(x0, y0), (x0 + math.sin(ang) * 0.3, y0 - math.cos(ang) * 0.3)], (196, 150, 54) if k % 2 else (250, 220, 120), 0.025)
        bt = e.get('burst')
        if bt is not None and bt <= t < bt + 1.6:
            u = (t - bt) / 1.6
            for k in range(26):
                a = -math.pi * (0.1 + 0.8 * rng.random())
                v = 2.2 + rng.random() * 1.6
                x = math.cos(a) * v * u
                y = -1.4 + math.sin(a) * v * u + 3.5 * u * u
                cv.line([(x, y), (x + 0.2, y - 0.12)], (240, 200, 90), 0.03)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('corn_rows')
def el_corn_rows(e, t):
    """corn field: rows of tall corn stalks (h ~2.4 m) with yellow cobs + tassels from x0..x1, starting at D, `rows` rows.
    shake=[(t0,t1,x0,x1)] rustles the stalks between x0..x1 (someone walking inside)."""
    rng = random.Random(e['seed'])
    hh = e.get('h', 2.4)
    out = []
    for r_ in range(e.get('rows', 3)):
        D = e['D'] + r_ * 0.5
        stalks = [(rng.uniform(e['x0'], e['x1']), rng.uniform(0.88, 1.12), rng.random()) for _ in range(int(abs(e['x1'] - e['x0']) * 2.4))]

        def fn(cv, g, D=D, stalks=stalks, r_=r_):
            for (cx_, k, ph) in sorted(stalks):
                frame(cv, cx_, D)
                H = hh * k
                sw = math.sin(t * 1.2 + ph * 6 + cx_ * 0.4) * 0.07
                for (s0, s1, sx0, sx1) in e.get('shake', ()):
                    if s0 <= t < s1 and sx0 <= cx_ <= sx1:
                        sw += math.sin(t * 20 + ph * 9) * 0.2 * math.sin(math.pi * (t - s0) / (s1 - s0))
                stalk = (110, 168, 66) if (r_ + int(ph * 3)) % 2 else (96, 150, 58)
                cv.line([(0, 0), (sw * 0.5, -H * 0.5), (sw, -H)], OL, 0.1)
                cv.line([(0, 0), (sw * 0.5, -H * 0.5), (sw, -H)], stalk, 0.07)
                for j in range(5):
                    a = (-1 if (j + int(ph * 7)) % 2 else 1)
                    y = -H * (0.25 + j * 0.15)
                    xx = sw * (0.25 + j * 0.15)
                    tip = (xx + a * 0.75, y + 0.35 + 0.08 * math.sin(t * 2 + j + ph))
                    cv.poly(qbez((xx, y), (xx + a * 0.4, y - 0.25), tip, 6) + qbez(tip, (xx + a * 0.3, y - 0.1), (xx, y + 0.06), 6),
                            (80 + 18 * (j % 2), 160, 64), OL, 0.008)
                # cob
                cy = -H * 0.55
                cv.ell(sw * 0.55 + 0.1, cy, 0.08, 0.2, (252, 210, 70), OL, 0.012, 0.3)
                cv.poly([(sw * 0.55 + 0.02, cy + 0.18), (sw * 0.55 + 0.2, cy + 0.12), (sw * 0.55 + 0.14, cy - 0.18)], (120, 180, 80), OL, 0.008)
                # tassel
                for j in range(3):
                    cv.line([(sw, -H), (sw + (j - 1) * 0.12, -H - 0.22)], (220, 190, 110), 0.02)
                cv.pop()
        out.append(('stand', D, fn))
    return out


@element('stripe_fence')
def el_stripe_fence(e, t):
    """tall fence of black-and-white striped boards (1.9 m) from x0..x1 at D - a zebra standing in front of it disappears.
    Solid like a wall: walk in front of it (D - 0.2)."""
    def fn(cv, g):
        x0, x1, D = e['x0'], e['x1'], e['D']
        hh = e.get('h', 1.9)
        n = int(abs(x1 - x0) / 0.22)
        for i in range(n):
            xa = lerp(x0, x1, i / n)
            xb = lerp(x0, x1, (i + 1) / n)
            a, b = proj(xa, D), proj(xb, D)
            top = hh + (0.08 if i % 2 else 0.0)
            c, d = proj(xb, D, top), proj(xa, D, top)
            col = (250, 250, 250) if i % 2 else (36, 36, 44)
            cv.poly([a[:2], b[:2], c[:2], d[:2]], col, OL, a[2] * 0.01)
        for hh2 in (0.45, 1.4):
            pts = [proj(x0, D, hh2)[:2], proj(x1, D, hh2)[:2]]
            cv.line(pts, (150, 110, 70), proj(x0, D)[2] * 0.07)
    return [('stand', e['D'], fn)]


@element('termite_mound')
def el_termite_mound(e, t):
    """tall orange-brown savanna termite mound (~2.2 m * scale) with bumpy towers. Solid r 0.7 - hide BEHIND it (D + 0.4)."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        col = (196, 118, 64)
        rng = random.Random(e['seed'])
        cv.poly([(-0.9, 0.05), (-0.75, -0.8), (-0.45, -1.6), (-0.2, -2.2), (0.05, -2.3), (0.25, -1.8), (0.5, -1.5),
                 (0.62, -1.75), (0.75, -1.4), (0.9, -0.6), (1.0, 0.05)], col, OL, 0.03)
        for k in range(14):
            y = -rng.uniform(0.2, 1.9)
            x = rng.uniform(-0.6, 0.6) * (1 - (-y) / 2.6)
            cv.ell(x, y, 0.1, 0.05, shade(col, 0.82), None, 0)
        cv.line([(-0.1, -2.1), (0.0, -0.4)], shade(col, 1.12), 0.08)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('meerkat_hole')
def el_meerkat_hole(e, t):
    """little sandy hole with a dirt rim (decal) - a meerkat pops out of it"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        r = e.get('r', 0.45)
        cv.ell(0, 0, r * 1.35, r * 0.42, (206, 168, 104), None, 0)
        cv.ell(0, 0, r, r * 0.3, (60, 40, 26), None, 0)
        cv.pop()
    return [('decal', e['D'], fn)]


@element('tall_tree')
def el_tall_tree(e, t):
    """very tall thin tree (trunk ~7 m) with a big crown and ONE long branch to the right (or left with dir=-1) at h `bh`
    (default 4.9) reaching out `bl` m (default 2.6). bend=[(t0,t1)] makes the branch dip + wobble (someone heavy at the tip);
    creaks are up to the story. hideworld.branch_tip(e, t) = (x, h) of the tip. Solid r 0.4."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        dr = e.get('dir', 1)
        trunk = (120, 84, 54)
        cv.poly([(-0.3, 0.05), (0.3, 0.05), (0.18, -7.0), (-0.18, -7.0)], trunk, OL, 0.03)
        for k in range(8):
            cv.line([(-0.2, -0.6 - k * 0.8), (0.1, -0.9 - k * 0.8)], shade(trunk, 0.75), 0.03)
        bx, bh = branch_tip(e, t)
        bx -= e['x']
        y0 = -e.get('bh', 4.9) - 0.4
        cv.line([(0, y0), (bx * 0.5, y0 - 0.15 + (-bh - y0 + 0.4) * 0.3), (bx, -bh)], OL, 0.17)
        cv.line([(0, y0), (bx * 0.5, y0 - 0.15 + (-bh - y0 + 0.4) * 0.3), (bx, -bh)], trunk, 0.13)
        for j in range(3):
            cv.ell(bx * (0.45 + j * 0.25), -bh - 0.15 - (2 - j) * 0.05 + (y0 + bh) * (0.55 - j * 0.25), 0.22, 0.12,
                   LEAF[j % 4], OL, 0.008, dr * 0.3)
        rng = random.Random(e['seed'])
        for k in range(16):
            a = rng.uniform(0, math.pi * 2)
            q = rng.uniform(0.2, 1.0)
            cv.circ(math.cos(a) * 1.6 * q, -7.3 + math.sin(a) * 1.1 * q, rng.uniform(0.5, 0.8), LEAF[k % 4], OL, 0.012, 16)
        cv.pop()
    return [('stand', e['D'], fn)]


def branch_tip(e, t):
    dr = e.get('dir', 1)
    bl = e.get('bl', 2.6)
    bh = e.get('bh', 4.9)
    dip = 0.0
    for (t0, t1) in e.get('bend', ()):
        if t0 <= t < t1 + 0.6:
            k = min(1.0, (t - t0) / 0.6) * (1.0 if t < t1 else max(0.0, 1 - (t - t1) / 0.6))
            dip = max(dip, k * (0.35 + 0.06 * math.sin(t * 9)))
    return e['x'] + dr * bl, bh - dip


@element('cup_board')
def el_cup_board(e, t):
    """the HIDE & SEEK CUP notice board (goal picture): golden cup, a setting sun, a peeking eye, text lines. Solid r 0.9."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        w = (150, 100, 60)
        for sx in (-0.85, 0.85):
            cv.poly([(sx - 0.07, 0), (sx + 0.07, 0), (sx + 0.07, -2.5), (sx - 0.07, -2.5)], w, OL, 0.014)
        cv.poly([(-1.1, -1.0), (1.1, -1.0), (1.1, -2.6), (-1.1, -2.6)], (176, 120, 70), OL, 0.02)
        cv.poly([(-0.95, -1.1), (0.95, -1.1), (0.95, -2.5), (-0.95, -2.5)], (252, 244, 220), OL, 0.012)
        draw_flyer_art(cv, 0.0, -1.8, 1.0)
        cv.text(0, -2.36, e.get('text', 'HIDE & SEEK CUP'), 0.15, (200, 50, 50))
        cv.text(0, -1.2, e.get('sub', 'TODAY AT SUNSET'), 0.1, (60, 60, 90))
        if e.get('names'):
            cv.text(0, -1.02, e['names'], 0.08, (90, 60, 40))
        cv.pop()
    return [('stand', e['D'], fn)]


def draw_flyer_art(cv, x, y, s):
    """trophy cup in front of a setting sun + a big peeking eye (the goal picture)"""
    cv.push(); cv.tr(x, y); cv.sc(s)
    cv.poly(ell_pts(0.35, 0.28, 0.42, 0.42, 0, 20, math.pi, 2 * math.pi), (255, 150, 70), None, 0)
    cv.line([(-0.85, 0.28), (0.85, 0.28)], (120, 170, 90), 0.05)
    # cup
    gold = (246, 194, 52)
    cv.poly([(-0.32, -0.38), (0.0, -0.38), (-0.04, -0.05), (-0.28, -0.05)], gold, OL, 0.012)
    cv.ell(-0.16, -0.38, 0.17, 0.05, shade(gold, 1.15), OL, 0.01)
    for sx in (-1, 1):
        cv.line(qbez((-0.16 + sx * 0.15, -0.34), (-0.16 + sx * 0.3, -0.28), (-0.16 + sx * 0.12, -0.16), 8), gold, 0.03)
    cv.poly([(-0.2, -0.05), (-0.12, -0.05), (-0.1, 0.12), (-0.22, 0.12)], gold, OL, 0.01)
    cv.poly([(-0.3, 0.12), (-0.02, 0.12), (-0.02, 0.2), (-0.3, 0.2)], (150, 100, 60), OL, 0.01)
    # peeking eye behind a bush
    cv.circ(0.55, -0.15, 0.2, (252, 252, 252), OL, 0.012, 16)
    cv.circ(0.6, -0.14, 0.09, (40, 40, 50), None, 0, 12)
    cv.circ(0.63, -0.17, 0.03, (255, 255, 255), None, 0, 6)
    for k in range(4):
        cv.circ(0.32 + k * 0.16, 0.06, 0.13, (90, 160, 70), OL, 0.008, 10)
    cv.pop()


# ============================================================== items
HIDE_ITEMS = ['flyer', 'leaf_crown', 'lily_hat', 'hippo_peek', 'twig_arms']


def draw_hide_item(cv, kind, var=0):
    if kind == 'flyer':
        # handheld cup flyer (paper ~0.7 x 0.55)
        cv.poly([(-0.36, 0.0), (0.36, 0.0), (0.36, -0.56), (-0.36, -0.56)], (252, 246, 224), OL, 0.012)
        draw_flyer_art(cv, 0.0, -0.3, 0.36)
        cv.text(0, -0.5, 'HIDE & SEEK CUP', 0.055, (200, 50, 50))
        cv.text(0, -0.05, 'SUNSET', 0.04, (60, 60, 90))
    elif kind == 'leaf_crown':
        # disguise worn on the head (base = head top). var 0 leafy tree crown, 1 palm fronds, 2 messy hay
        if var == 1:
            for k in range(7):
                a = -1.4 + k * 0.47
                tip = (math.sin(a) * 0.75, -0.1 - math.cos(a) * 0.55 + 0.25 * abs(math.sin(a)))
                cv.poly(qbez((0, -0.05), (math.sin(a) * 0.4, -0.4 - math.cos(a) * 0.2), tip, 8) +
                        qbez(tip, (math.sin(a) * 0.3, -0.25 - math.cos(a) * 0.1), (0, 0.02), 8), (70 + 12 * (k % 3), 150, 60), OL, 0.01)
            cv.circ(0, -0.05, 0.08, (120, 80, 46), OL, 0.01, 10)
        elif var == 2:
            rng = random.Random(3)
            cv.ell(0, -0.08, 0.32, 0.14, (232, 192, 86), None, 0)
            for k in range(26):
                x = rng.uniform(-0.38, 0.38)
                y = rng.uniform(-0.25, 0.02)
                a = rng.uniform(-1.2, 1.2)
                cv.line([(x, y), (x + math.sin(a) * 0.22, y - math.cos(a) * 0.22)], (240, 204, 100) if k % 2 else (200, 156, 60), 0.022)
        else:
            rng = random.Random(9)
            for k in range(13):
                a = rng.uniform(0, math.pi * 2)
                q = rng.uniform(0.2, 1.0)
                cv.circ(math.cos(a) * 0.45 * q, -0.35 + math.sin(a) * 0.32 * q, rng.uniform(0.17, 0.26), LEAF[k % 4], OL, 0.008, 12)
            for k in range(4):
                cv.circ(rng.uniform(-0.3, 0.3), rng.uniform(-0.55, -0.2), 0.05, (240, 110, 120), None, 0, 8)
    elif kind == 'lily_hat':
        cv.ell(0, -0.02, 0.32, 0.08, (80, 170, 80), OL, 0.01)
        cv.poly([(0, -0.02), (0.3, -0.06), (0.3, 0.0)], (60, 130, 70), None, 0)
        cv.circ(-0.08, -0.08, 0.06, (250, 170, 200), OL, 0.008, 10)
    elif kind == 'hippo_peek':
        # hippo hiding under the water: two ears, two eyes, nostrils + ripples (base = water line). var 1 = bubbles
        fur = (150, 140, 196)
        cv.ell(0, 0.0, 0.62, 0.1, (120, 180, 220), None, 0)
        for sx in (-1, 1):
            cv.ell(sx * 0.22, -0.13, 0.12, 0.13, fur, OL, 0.012)
            cv.circ(sx * 0.22, -0.16, 0.07, (255, 255, 255), OL, 0.008, 10)
            cv.circ(sx * 0.22, -0.15, 0.035, (40, 40, 50), None, 0, 8)
            cv.ell(sx * 0.38, -0.32, 0.07, 0.09, fur, OL, 0.01)
            cv.ell(sx * 0.38, -0.31, 0.035, 0.05, (240, 170, 190), None, 0)
            cv.ell(sx * 0.62 + sx * 0.18, -0.02, 0.1, 0.05, fur, OL, 0.01)
            cv.circ(sx * 0.82, -0.04, 0.015, OL, None, 0, 6)
        cv.line(ell_pts(0, 0.02, 0.75, 0.13, 0, 30), (220, 240, 255), 0.015)
        if var == 1:
            for k in range(4):
                cv.circ(0.7 + 0.08 * k, -0.15 - 0.18 * k, 0.04 + 0.01 * k, None, (220, 240, 255), 0.012, 10)
    elif kind == 'twig_arms':
        # two leafy twigs (held like branches)
        cv.line([(0, 0.1), (0, -0.7)], (120, 80, 46), 0.04)
        cv.line([(0, -0.4), (0.18, -0.6)], (120, 80, 46), 0.025)
        for (x, y) in ((0, -0.72), (0.18, -0.62), (-0.08, -0.5)):
            cv.circ(x, y, 0.1, LEAF[1], OL, 0.008, 10)
    else:
        cv.circ(0, -0.03, 0.06, (200, 200, 200), OL, 0.012)
