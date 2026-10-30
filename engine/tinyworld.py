"""Tiny garden kit (EP019 'Gappu Shrinks!'): the normal garden (prize sunflower, ant hill, sprinkler, glowing blue berry)
and the GIANT world seen by a shrunken elephant (giant grass, dew drops, ant city, puddle sea with a hose waterfall, giant
tulips, bee runway, shed toolbox, cobweb trampoline, giant sprinkler storm, the berry bush with the red grow-berry, the
toad's home and the leaf dam). Imported at the end of props.py."""
import math, random
from .canvas import *
from .world import proj, frame, LEAF
from .props import element, ground_poly, glow_at, _win, _grow
from . import items as IT

SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
GRASS = [(84, 160, 62), (64, 140, 52), (100, 176, 70), (56, 124, 46), (118, 186, 80)]


def _night(e):
    return e.get('night', False)


# =============================================================== normal-size garden
@element('prize_sunflower')
def el_prize_sunflower(e, t):
    """Gappu's GIANT prize sunflower (~3.8 m * scale): thick stem, two leaves, big yellow head with a smiling seed face.
    bob=[(t0,t1)] makes it nod happily. Solid r 0.2."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        nod = 0.06 * math.sin(t * 6) if _win(t, e.get('bob')) else 0.03 * math.sin(t * 1.3)
        sc_ = (70, 150, 60)
        cv.line(qbez((0, 0), (0.15, -1.8), (0.0, -3.2), 12), OL, 0.2)
        cv.line(qbez((0, 0), (0.15, -1.8), (0.0, -3.2), 12), sc_, 0.16)
        for (y, sx) in ((-1.1, -1), (-1.9, 1)):
            cv.poly([(0, y), (sx * 0.5, y - 0.35), (sx * 1.0, y - 0.15), (sx * 0.55, y + 0.1)], (80, 166, 66), OL, 0.018)
            cv.line([(0, y), (sx * 0.9, y - 0.16)], shade(sc_, 0.8), 0.015)
        cv.push(); cv.tr(0.0, -3.35); cv.rot(nod)
        for k in range(18):
            a = k * math.pi * 2 / 18
            cv.ell(math.cos(a) * 0.62, math.sin(a) * 0.62, 0.32, 0.12, (252, 200, 30), OL, 0.012, a)
        cv.circ(0, 0, 0.5, (130, 80, 40), OL, 0.02, 30)
        rng = random.Random(4)
        for k in range(26):
            a, r = rng.uniform(0, 6.28), rng.uniform(0.05, 0.44)
            cv.circ(math.cos(a) * r, math.sin(a) * r, 0.03, (96, 56, 28), None, 0, 6)
        for sx in (-1, 1):
            cv.ell(sx * 0.16, -0.08, 0.06, 0.08, (30, 20, 16), None, 0)
        cv.line(qbez((-0.2, 0.12), (0, 0.28), (0.2, 0.12), 8), (30, 20, 16), 0.04)
        cv.pop()
        if e.get('ribbon') is not None and t >= e['ribbon']:
            cv.push(); cv.tr(0.12, -2.4); cv.sc(1.6); IT.draw_item(cv, 'ribbon', 0); cv.pop()
        cv.pop()
    return [('stand', e['D'], fn)]


@element('show_poster')
def el_show_poster(e, t):
    """GARDEN SHOW poster on a post: a sunflower, a blue ribbon and a SUNSET sun (the goal + deadline as a picture). Solid 0.6"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        w = (150, 100, 60)
        for sx in (-0.7, 0.7):
            cv.poly([(sx - 0.06, 0), (sx + 0.06, 0), (sx + 0.06, -2.5), (sx - 0.06, -2.5)], w, OL, 0.014)
        cv.poly([(-1.0, -1.05), (1.0, -1.05), (1.0, -2.6), (-1.0, -2.6)], (90, 150, 210), OL, 0.022)
        cv.poly([(-0.88, -1.15), (0.88, -1.15), (0.88, -2.5), (-0.88, -2.5)], (252, 246, 226), OL, 0.012)
        cv.text(0, -2.33, e.get('text', 'GARDEN SHOW'), 0.2, (210, 60, 40))
        # sunflower doodle
        cv.push(); cv.tr(-0.48, -1.55); cv.sc(0.5)
        cv.line([(0, 0.6), (0, 0)], (70, 150, 60), 0.08)
        for k in range(10):
            a = k * 0.628
            cv.ell(math.cos(a) * 0.3, math.sin(a) * 0.3, 0.16, 0.07, (252, 200, 30), None, 0, a)
        cv.circ(0, 0, 0.22, (130, 80, 40), None, 0, 16)
        cv.pop()
        cv.push(); cv.tr(0.02, -1.5); cv.sc(1.2); IT.draw_item(cv, 'ribbon', 0); cv.pop()
        # setting sun with an arrow down = "at sunset"
        cv.push(); cv.tr(0.55, -1.6)
        cv.poly(ell_pts(0, 0, 0.22, 0.22, 0, 16, math.pi, 2 * math.pi), (250, 140, 60), None, 0)
        cv.line([(-0.32, 0.0), (0.32, 0.0)], (210, 90, 60), 0.03)
        for k in range(5):
            a = math.pi * (1.1 + k * 0.2)
            cv.line([(math.cos(a) * 0.27, math.sin(a) * 0.27), (math.cos(a) * 0.38, math.sin(a) * 0.38)], (250, 140, 60), 0.025)
        cv.line([(0.0, 0.06), (0.0, 0.22)], (210, 60, 40), 0.03)
        cv.poly([(-0.06, 0.18), (0.06, 0.18), (0.0, 0.27)], (210, 60, 40), None, 0)
        cv.pop()
        cv.text(0.55, -1.98, e.get('sub', 'SUNSET'), 0.11, (90, 60, 90))
        cv.pop()
    return [('stand', e['D'], fn)]


def _tiny_ant(cv, x, y, s, ph, col=(190, 64, 40), cargo=None, run=False):
    """little ant seen from the side, walking (local units, y up negative)"""
    cv.push(); cv.tr(x, y); cv.sc(s)
    k = math.sin(ph) * (0.12 if not run else 0.2)
    for j in (-1, 0, 1):
        cv.line([(j * 0.18, -0.25), (j * 0.18 + k * (1 if j % 2 else -1), 0.0)], shade(col, 0.6), 0.05)
    cv.ell(-0.32, -0.35, 0.2, 0.15, shade(col, 0.85), OL, 0.02)
    cv.ell(0.0, -0.33, 0.13, 0.1, col, OL, 0.02)
    cv.circ(0.25, -0.42, 0.14, col, OL, 0.02, 12)
    cv.circ(0.3, -0.45, 0.05, (255, 255, 255), None, 0, 8)
    cv.circ(0.32, -0.45, 0.025, (20, 20, 20), None, 0, 6)
    cv.line(qbez((0.28, -0.55), (0.35, -0.75), (0.48, -0.78), 6), shade(col, 0.5), 0.025)
    if cargo == 'crumb':
        cv.poly([(-0.2, -0.55), (0.25, -0.6), (0.3, -0.85), (-0.1, -0.95), (-0.28, -0.75)], (220, 170, 100), OL, 0.02)
    elif cargo == 'leaf':
        cv.ell(0.0, -0.78, 0.4, 0.16, (90, 170, 70), OL, 0.02, 0.2)
    elif cargo == 'seed':
        cv.ell(0.0, -0.72, 0.18, 0.12, (240, 220, 150), OL, 0.02)
    cv.pop()


@element('ant_hill')
def el_ant_hill(e, t):
    """small ant hill in the normal garden (~0.35 m * scale) with little ants scurrying around it.
    panic=[(t0,t1)] = ants run away screaming (fast, jumping). Decal-ish (no collision)."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        c = (176, 124, 76)
        cv.poly(ell_pts(0, 0.0, 0.45, 0.32, 0, 24, math.pi, 2 * math.pi) + [(0.45, 0.02), (-0.45, 0.02)], c, OL, 0.012)
        cv.ell(0, -0.3, 0.06, 0.035, (60, 40, 30), None, 0)
        for k in range(6):
            cv.circ(-0.3 + k * 0.12, -0.05 - (k % 2) * 0.1, 0.02, shade(c, 0.8), None, 0, 6)
        pn = _win(t, e.get('panic'))
        rng = random.Random(e['seed'])
        for k in range(e.get('n', 7)):
            if pn:
                lt = t - pn[0]
                a = k * 0.9 + 0.3
                r = 0.25 + lt * (0.6 + 0.2 * (k % 3))
                x, y = math.cos(a) * r, -abs(math.sin(lt * 9 + k)) * 0.12
                _tiny_ant(cv, x, y, 0.16, t * 30 + k, run=True)
            else:
                ph = (t * 0.25 + k / 7.0) % 1.0
                a = ph * math.pi * 2
                x = math.cos(a) * (0.55 + 0.1 * (k % 2))
                y = 0.02
                if math.sin(a) < -0.1:
                    continue
                _tiny_ant(cv, x, y, 0.13, t * 14 + k, cargo='crumb' if k % 3 == 0 else None)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('sprinkler')
def el_sprinkler(e, t):
    """garden sprinkler: yellow base + spinning arm; on=[(t0,t1)] sprays water arcs. giant=True draws it HUGE for the tiny
    world (use scale ~10, place far back). Solid r 0.15*scale."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        cv.ell(0, -0.02, 0.18, 0.05, (250, 200, 40), OL, 0.01)
        cv.poly([(-0.03, -0.02), (0.03, -0.02), (0.03, -0.22), (-0.03, -0.22)], (230, 70, 60), OL, 0.008)
        on = _win(t, e.get('on'))
        a = t * (8.0 if on else 0.0)
        for sx in (-1, 1):
            cv.line([(0, -0.24), (sx * math.cos(a) * 0.14, -0.24 - 0.02 * math.sin(a) * sx)], (60, 120, 200), 0.025)
        if on:
            u = clamp((t - on[0]) / 0.5) * clamp((on[1] - t) / 0.5)
            for k in range(10):
                ang = -math.pi / 2 + (k - 4.5) * 0.28
                L = (1.6 + 0.2 * math.sin(t * 5 + k)) * u
                pts = []
                for j in range(9):
                    q = j / 8
                    pts.append((math.cos(ang) * L * q * 1.6, -0.25 + math.sin(ang) * L * q - (-L * 1.1) * q * q))
                for j, (px, py) in enumerate(pts[1:]):
                    if (j + int(t * 20)) % 2 == 0:
                        cv.circ(px, py, 0.025, (200, 230, 250), None, 0, 6)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('blueberry_bush')
def el_blueberry_bush(e, t):
    """small bush with ONE glowing magic blue berry (h ~0.9). glow=t0 starts the sparkle, gone=t the berry is picked."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        for j, (ox, oy, r) in enumerate(((-0.32, -0.32, 0.32), (0.32, -0.3, 0.3), (0, -0.58, 0.36))):
            cv.circ(ox, oy, r, LEAF[(j + 1) % 4], OL, 0.018, 18)
        if not (e.get('gone') is not None and t >= e['gone']):
            gl = 0.5 + 0.5 * math.sin(t * 5)
            if e.get('glow') is None or t >= e['glow']:
                glow_at(cv, g, 0.18, -0.62, 0.1 + 0.03 * gl, (120, 180, 255))
                for k in range(4):
                    a = t * 2 + k * 1.57
                    cv.circ(0.18 + math.cos(a) * 0.2, -0.62 + math.sin(a) * 0.14, 0.02 + 0.015 * gl, (230, 240, 255), None, 0, 6)
            cv.circ(0.18, -0.62, 0.09, (70, 110, 240), OL, 0.012, 14)
            cv.circ(0.15, -0.65, 0.03, (200, 220, 255), None, 0, 8)
        cv.pop()
    return [('stand', e['D'], fn)]


# =============================================================== the GIANT tiny world
@element('giant_grass')
def el_giant_grass(e, t):
    """a row of HUGE grass blades (h metres tall) from x0 to x1 at depth D - the tiny-world forest. sway=amount.
    Not solid (use it as a wall behind/beside the path). dark=True for shadowy rows."""
    rng = random.Random(e['seed'])
    blades = []
    x = e.get('x0', -30.0)
    while x < e.get('x1', 30.0):
        blades.append((x + rng.uniform(-0.3, 0.3), rng.uniform(0.7, 1.15) * e.get('h', 8.0), rng.uniform(0.5, 1.0), rng.uniform(-1, 1),
                       rng.choice(GRASS), rng.random() * 6))
        x += rng.uniform(0.6, 1.3) * e.get('gap', 1.0)
    night = e.get('night', False)
    sunset = e.get('sunset', False)

    def fn(cv, g):
        frame(cv, 0.0, e['D'])
        for (bx, h, w, bend, col, ph) in blades:
            if e.get('dark'):
                col = shade(col, 0.72)
            if sunset:
                col = mix(col, (230, 150, 90), 0.25)
            if night:
                col = mix(shade(col, 0.45), (40, 50, 90), 0.4)
            sw = math.sin(t * 1.2 + ph) * 0.15 * e.get('sway', 1.0)
            tip = (bx + bend * h * 0.18 + sw, -h)
            mid = (bx + bend * h * 0.05, -h * 0.55)
            L = qbez((bx - w * 0.5, 0.1), (mid[0] - w * 0.35, mid[1]), tip, 12)
            R = qbez(tip, (mid[0] + w * 0.35, mid[1]), (bx + w * 0.5, 0.1), 12)
            cv.poly(L + R, col, OL, 0.03)
            cv.line(qbez((bx, 0.0), (mid[0], mid[1]), tip, 10), shade(col, 0.82), 0.05)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('dew_drop')
def el_dew_drop(e, t):
    """giant shiny dew drop (glass ball, r metres) sitting on the ground (or at h). burst=t pops it into a splash.
    Solid r."""
    def fn(cv, g):
        r = e.get('r', 0.6)
        bt = e.get('burst')
        if bt is not None and t >= bt:
            u = (t - bt) / 0.6
            if u > 1:
                return
            frame(cv, e['x'], e['D'], e.get('h', 0.0))
            for k in range(12):
                a = k * math.pi / 6
                cv.circ(math.cos(a) * r * (0.5 + u * 1.6), -r + math.sin(a) * r * (0.3 + u * 1.0) + u * u * r, r * 0.16 * (1 - u),
                        (190, 230, 252), None, 0, 8)
            cv.pop()
            return
        frame(cv, e['x'], e['D'], e.get('h', 0.0))
        wob = 1 + 0.03 * math.sin(t * 4 + e['seed'])
        cv.ell(0, -r * 0.95, r * wob, r * 0.95 / wob, (196, 230, 250), (120, 170, 210), 0.03, 0, 30)
        cv.ell(0, -r * 0.62, r * 0.75, r * 0.45, (220, 242, 255), None, 0, 24)
        cv.ell(-r * 0.35, -r * 1.35, r * 0.22, r * 0.14, (255, 255, 255), None, 0, -0.5, 14)
        cv.circ(r * 0.4, -r * 0.5, r * 0.08, (255, 255, 255), None, 0, 10)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('giant_stem')
def el_giant_stem(e, t):
    """a GIANT flower stem (the prize sunflower seen from below): green column w metres wide going out of the frame, hairs,
    one huge leaf. Solid r w/2."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        w = e.get('w', 1.6)
        c = e.get('col', (78, 156, 62))
        if e.get('sunset'):
            c = mix(c, (220, 150, 90), 0.25)
        cv.poly([(-w * 0.6, 0.1), (w * 0.6, 0.1), (w * 0.5, -40), (-w * 0.5, -40)], c, OL, 0.04)
        cv.poly([(-w * 0.15, 0.0), (w * 0.05, 0.0), (w * 0.0, -40), (-w * 0.2, -40)], shade(c, 1.15), None, 0)
        for k in range(14):
            y = -0.8 - k * 1.1
            sx = 1 if k % 2 else -1
            cv.line([(sx * w * 0.5, y), (sx * (w * 0.5 + 0.25), y - 0.15)], shade(c, 0.8), 0.04)
        lf = e.get('leaf', 1)
        cv.poly([(w * 0.4 * lf, -7.0), (lf * 4.0, -9.5), (lf * 7.5, -8.4), (lf * 4.5, -6.8)], (86, 168, 70), OL, 0.04)
        cv.line([(w * 0.4 * lf, -7.0), (lf * 7.0, -8.5)], (64, 136, 54), 0.06)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('footprint')
def el_footprint(e, t):
    """GIANT elephant footprint crater pressed into the soil (decal): big oval + 3 toe dents (r metres)"""
    def fn(cv, g):
        x, D, r = e['x'], e['D'], e.get('r', 4.0)
        c = (120, 94, 60)
        ground_poly(cv, [(x + r * 1.08 * math.cos(a), D + r * 0.5 * math.sin(a)) for a in [i * math.pi / 20 for i in range(40)]], shade(c, 1.15))
        ground_poly(cv, [(x + r * math.cos(a), D + r * 0.45 * math.sin(a)) for a in [i * math.pi / 20 for i in range(40)]], c)
        ground_poly(cv, [(x + r * 0.8 * math.cos(a), D + 0.1 + r * 0.33 * math.sin(a)) for a in [i * math.pi / 20 for i in range(40)]], shade(c, 0.85))
        for j in (-1, 0, 1):
            tx, tD = x + j * r * 0.5, D - r * 0.5
            ground_poly(cv, [(tx + r * 0.2 * math.cos(a), tD + r * 0.11 * math.sin(a)) for a in [i * math.pi / 10 for i in range(20)]], shade(c, 0.75))
    return [('decal', e['D'] + e.get('r', 4.0) * 0.5, fn)]


@element('ant_city')
def el_ant_city(e, t):
    """ANT CITY: a big dirt mound (8 m * scale) with arched doors, round lit windows, little flags and a sign.
    Solid r 3.6*scale."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        c = (186, 132, 82)
        if e.get('sunset'):
            c = mix(c, (220, 140, 90), 0.2)
        if e.get('night'):
            c = shade(c, 0.55)
        cv.poly(ell_pts(0, 0.05, 4.4, 4.6, 0, 40, math.pi, 2 * math.pi) + [(4.4, 0.1), (-4.4, 0.1)], c, OL, 0.05)
        cv.poly(ell_pts(1.6, -0.2, 1.8, 2.2, 0, 24, math.pi * 1.1, math.pi * 1.9), shade(c, 1.1), None, 0)
        rng = random.Random(e['seed'])
        for k in range(40):
            a, r = rng.uniform(math.pi, 2 * math.pi), rng.uniform(0.5, 4.0)
            cv.circ(math.cos(a) * r, math.sin(a) * r * 1.0, 0.07, shade(c, 0.85), None, 0, 6)
        lit = (255, 220, 120) if e.get('night') else (250, 236, 170)
        for (wx, wy) in ((-2.2, -2.4), (-0.6, -3.4), (1.1, -2.9), (2.6, -2.0), (-3.0, -1.0), (0.4, -1.9)):
            cv.circ(wx, wy, 0.32, (80, 54, 36), OL, 0.02, 14)
            cv.circ(wx, wy, 0.24, lit, None, 0, 12)
            if e.get('night'):
                glow_at(cv, g, wx, wy, 0.8, (255, 210, 120))
        for (dx, dw, dh) in ((-1.0, 0.75, 1.5), (2.0, 0.55, 1.1)):
            cv.poly([(dx - dw, 0.05)] + ell_pts(dx, -dh + dw, dw, dw, 0, 14, math.pi, 2 * math.pi) + [(dx + dw, 0.05)], (60, 40, 28), OL, 0.03)
        for (fx, fy, fc) in ((-0.6, -4.4, (230, 60, 60)), (1.6, -3.9, (250, 200, 40)), (-2.4, -3.4, (70, 150, 230))):
            cv.line([(fx, fy), (fx, fy - 0.9)], (90, 60, 40), 0.05)
            wv = math.sin(t * 5 + fx) * 0.06
            cv.poly([(fx, fy - 0.9), (fx + 0.5, fy - 0.78 + wv), (fx, fy - 0.6)], fc, OL, 0.012)
        if e.get('sign', True):
            cv.poly([(2.9, -0.2), (4.9, -0.2), (4.9, -0.9), (2.9, -0.9)], (170, 120, 70), OL, 0.02)
            cv.line([(3.9, 0.05), (3.9, -0.2)], (120, 84, 50), 0.08)
            cv.text(3.9, -0.55, 'ANT CITY', 0.32, (255, 250, 230), SANS)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('ant_line')
def el_ant_line(e, t):
    """a busy line of worker ants (side view, ~0.7 m) marching from x0 to x1 at depth D carrying crumbs/leaves/seeds,
    looping. speed m/s; dir picks the direction; freeze=[(t0,t1)] = they all stop and stare."""
    n = e.get('n', 8)
    x0, x1 = e.get('x0', -10.0), e.get('x1', 10.0)
    L = abs(x1 - x0)

    def fn(cv, g):
        fz = _win(t, e.get('freeze'))
        tt_ = fz[0] if fz else t
        for k in range(n):
            u = ((tt_ * e.get('speed', 0.8)) / L + k / n) % 1.0
            x = lerp(x0, x1, u)
            frame(cv, x, e['D'])
            sx = 1 if x1 > x0 else -1
            cv.sc(sx * e.get('size', 1.0), e.get('size', 1.0))
            cargo = ['crumb', 'leaf', 'seed', None][k % 4]
            _tiny_ant(cv, 0, 0, 1.0, (0 if fz else t * 10) + k, cargo=cargo)
            if fz:
                cv.text(0.45, -1.15, '!', 0.4, (230, 40, 40), SANS)
            cv.pop()
    return [('stand', e['D'], fn)]


@element('hose_fall')
def el_hose_fall(e, t):
    """GIANT green garden hose coming down from the sky with water pouring out (a waterfall into the puddle sea).
    Place at D 18-26."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        hc = (70, 170, 80)
        cv.line(bez((-9.0, -30.0), (-6.0, -18.0), (-1.0, -16.0), (0.0, -11.0), 20), OL, 2.0)
        cv.line(bez((-9.0, -30.0), (-6.0, -18.0), (-1.0, -16.0), (0.0, -11.0), 20), hc, 1.8)
        cv.line(bez((-9.0, -30.0), (-6.0, -18.0), (-1.0, -16.0), (0.0, -11.0), 20), shade(hc, 1.2), 0.4)
        cv.poly([(-1.0, -11.4), (1.0, -11.4), (1.1, -10.2), (-1.1, -10.2)], (250, 200, 40), OL, 0.04)
        cv.poly([(-1.0, -10.2), (1.0, -10.2), (1.8, 0.0), (-1.8, 0.0)], (160, 210, 245), None, 0)
        for k in range(9):
            x = -0.9 + k * 0.22
            ph = (t * 2.4 + k * 0.31) % 1
            cv.line([(x * (1 + ph), -10.2 + ph * 4), (x * (1 + ph) * 1.05, -10.2 + ph * 4 + 3.0)], (232, 246, 255), 0.12)
            cv.line([(x * 1.6, -5.2 + ph * 4), (x * 1.7, -5.2 + ph * 4 + 2.5)], (232, 246, 255), 0.12)
        for k in range(8):
            cv.circ(-2.2 + k * 0.62, -0.15 + 0.12 * math.sin(t * 7 + k), 0.55, (240, 250, 255), None, 0, 14)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('giant_tulip')
def el_giant_tulip(e, t):
    """GIANT tulip (cup flower at h ~5.5*scale). bend=(t0,t1) the stem bows down until the cup is near the ground,
    fling=t it springs back up (with a wobble). Solid r 0.3."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        col = e.get('col', (236, 70, 90))
        Hs = 5.5
        bend = 0.0
        bw = e.get('bend')
        if bw and bw[0] <= t:
            bend = sstep(clamp((t - bw[0]) / max(1e-6, bw[1] - bw[0])))
        fl = e.get('fling')
        wob = 0.0
        if fl is not None and t >= fl:
            lt = t - fl
            bend = max(0.0, 1 - lt / 0.18) if lt < 0.18 else 0.0
            wob = math.sin(lt * 18) * math.exp(-lt * 2.5) * 0.35
        sway = math.sin(t * 1.1 + e['seed']) * 0.08 + wob
        ang = sway + bend * 1.25 * e.get('dir', 1)
        tip = (math.sin(ang) * Hs, -math.cos(ang) * Hs * (1 - bend * 0.15))
        mid = (tip[0] * 0.3, tip[1] * 0.5)
        sc_ = (70, 150, 60)
        cv.line(qbez((0, 0), mid, tip, 14), OL, 0.32)
        cv.line(qbez((0, 0), mid, tip, 14), sc_, 0.26)
        cv.poly([(0, -0.4), (-0.9, -2.2), (-0.3, -2.8), (0.08, -1.2)], (80, 166, 66), OL, 0.02)
        cv.push(); cv.tr(*tip); cv.rot(ang)
        for (ox, w, h, c) in ((-0.55, 0.55, 1.4, shade(col, 0.85)), (0.55, 0.55, 1.4, shade(col, 0.85)), (0.0, 0.7, 1.6, col)):
            cv.poly([(ox - w, 0.0), (ox - w * 0.9, -h * 0.6), (ox, -h), (ox + w * 0.9, -h * 0.6), (ox + w, 0.0), (ox, 0.25)], c, OL, 0.025)
        cv.pop()
        cv.pop()
    return [('stand', e['D'], fn)]


def tulip_cup(e, t):
    """world point (x, D, h) of the inside of a giant tulip's cup (for riders)"""
    s = e.get('scale', 1.0)
    Hs = 5.5
    bend = 0.0
    bw = e.get('bend')
    if bw and bw[0] <= t:
        bend = sstep(clamp((t - bw[0]) / max(1e-6, bw[1] - bw[0])))
    fl = e.get('fling')
    if fl is not None and t >= fl:
        lt = t - fl
        bend = max(0.0, 1 - lt / 0.18) if lt < 0.18 else 0.0
    ang = bend * 1.25 * e.get('dir', 1)
    return e['x'] + math.sin(ang) * Hs * s, e['D'], math.cos(ang) * Hs * (1 - bend * 0.15) * s


@element('giant_daisy')
def el_giant_daisy(e, t):
    """GIANT daisy: white petals, yellow centre, h ~6*scale. Solid r 0.3"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        sway = math.sin(t * 0.9 + e['seed']) * 0.25
        tip = (sway, -6.0)
        cv.line(qbez((0, 0), (0.2, -3.0), tip, 12), OL, 0.3)
        cv.line(qbez((0, 0), (0.2, -3.0), tip, 12), (76, 150, 62), 0.24)
        cv.push(); cv.tr(*tip)
        col = e.get('col', (255, 255, 255))
        for k in range(16):
            a = k * math.pi / 8
            cv.ell(math.cos(a) * 1.05, math.sin(a) * 0.7, 0.62, 0.22, col, OL, 0.02, a)
        cv.circ(0, 0, 0.55, (252, 196, 40), OL, 0.03, 24)
        cv.pop()
        cv.pop()
    return [('stand', e['D'], fn)]


@element('bee_runway')
def el_bee_runway(e, t):
    """BEE AIRPORT: a long flat leaf as the runway (decal, w metres) with white dashes + blinking landing lights."""
    def fn(cv, g):
        x, D, w = e['x'], e['D'], e.get('w', 8.0)
        ground_poly(cv, [(x - w / 2, D), (x - w * 0.3, D - 1.0), (x + w * 0.3, D - 1.0), (x + w / 2, D), (x + w * 0.3, D + 1.0), (x - w * 0.3, D + 1.0)],
                    (96, 176, 72))
        for k in range(7):
            xx = x - w * 0.38 + k * w * 0.127
            ground_poly(cv, [(xx, D - 0.06), (xx + w * 0.07, D - 0.06), (xx + w * 0.07, D + 0.06), (xx, D + 0.06)], (250, 250, 240))
        for k in range(6):
            xx = x - w * 0.4 + k * w * 0.16
            on = int(t * 3 + k) % 6 == 0
            for dd in (-0.8, 0.8):
                bx, by, sc = proj(xx, D + dd, 0.05)
                cv.circ(bx, by, sc * (0.12 if on else 0.08), (255, 250, 170) if on else (220, 200, 140), None, 0, 8)
    return [('decal', e['D'] + 1.0, fn)]


@element('toolbox')
def el_toolbox(e, t):
    """GIANT red toolbox in the shed (7 m wide, 4 m tall * scale) with a handle, latches and a screwdriver sticking out.
    Its lid is a ledge at h 4.0*scale. Solid r 3.4*scale."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        c = (210, 50, 44)
        if e.get('sunset'):
            c = mix(c, (230, 110, 60), 0.2)
        cv.poly([(-3.5, 0.05), (3.5, 0.05), (3.5, -4.0), (-3.5, -4.0)], c, OL, 0.05)
        cv.poly([(-3.6, -3.6), (3.6, -3.6), (3.6, -4.2), (-3.6, -4.2)], shade(c, 0.85), OL, 0.04)
        cv.line([(-1.4, -4.2), (-1.4, -5.2), (1.4, -5.2), (1.4, -4.2)], (60, 60, 66), 0.25)
        for lx in (-2.4, 2.4):
            cv.poly([(lx - 0.3, -3.4), (lx + 0.3, -3.4), (lx + 0.3, -2.8), (lx - 0.3, -2.8)], (200, 200, 210), OL, 0.02)
        cv.line([(-3.5, -1.2), (3.5, -1.2)], shade(c, 0.8), 0.06)
        cv.line([(2.2, -4.2), (3.4, -7.4)], (250, 200, 40), 0.35)
        cv.line([(3.4, -7.4), (3.9, -8.8)], (190, 190, 200), 0.12)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('giant_pot')
def el_giant_pot(e, t):
    """GIANT terracotta flower pot (3.5 m tall * scale) with a big leafy plant. Solid r 2.0*scale."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s)
        c = (206, 112, 66)
        if e.get('night'):
            c = shade(c, 0.6)
        cv.poly([(-1.6, 0.05), (1.6, 0.05), (2.1, -3.0), (-2.1, -3.0)], c, OL, 0.04)
        cv.poly([(-2.3, -2.9), (2.3, -2.9), (2.3, -3.6), (-2.3, -3.6)], shade(c, 1.08), OL, 0.04)
        for (ox, oy, r) in ((-1.2, -4.6, 1.1), (1.1, -4.8, 1.2), (0.0, -5.6, 1.3)):
            cv.circ(ox, oy, r, LEAF[int(abs(ox * 3)) % 4] if not e.get('night') else shade(LEAF[0], 0.6), OL, 0.04, 20)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('cobweb')
def el_cobweb(e, t):
    """old EMPTY cobweb stretched like a trampoline between two pebbles at h 0.55 (w metres wide, depth d).
    bounce=[(t0,t1)] makes it dip and spring."""
    def fn(cv, g):
        x, D, w, d = e['x'], e['D'], e.get('w', 3.0), e.get('d', 1.0)
        dip = 0.0
        bw = _win(t, e.get('bounce'))
        if bw:
            u = (t - bw[0]) / max(1e-6, bw[1] - bw[0])
            dip = math.sin(math.pi * u) * 0.45
        h = 0.55
        for sx in (-1, 1):
            bx, by, sc = proj(x + sx * (w / 2 + 0.35), D, 0)
            cv.ell(bx, by - sc * 0.35, sc * 0.5, sc * 0.4, (150, 146, 140), OL, 1.5)
        rim = [proj(x + w / 2 * math.cos(a), D + d / 2 * math.sin(a), h)[:2] for a in [i * math.pi / 16 for i in range(33)]]
        cen = proj(x, D, h - dip)[:2]
        col = (236, 240, 246)
        for k in range(16):
            cv.line([rim[k * 2], cen], col, 1.4)
        for rr in (0.33, 0.66, 1.0):
            ring = [(lerp(cen[0], p[0], rr), lerp(cen[1], p[1], rr) + (1 - rr) * 0) for p in rim]
            cv.line(ring, col, 1.4)
    return [('stand', e['D'], fn)]


@element('shed_wall')
def el_shed_wall(e, t):
    """the inside wall of the garden shed far behind (wooden planks, a giant rake hanging, a sunbeam through a crack)"""
    def fn(cv, g):
        frame(cv, 0.0, e['D'])
        c = (150, 104, 64)
        if e.get('sunset'):
            c = mix(c, (200, 120, 80), 0.25)
        cv.poly([(-60, 0.1), (60, 0.1), (60, -40), (-60, -40)], c, None, 0)
        for k in range(-20, 21):
            cv.line([(k * 3.0, 0.1), (k * 3.0, -40)], shade(c, 0.8), 0.12)
        cv.line([(-12.0, -26.0), (-10.0, -6.0)], (176, 136, 90), 0.8)
        for j in range(9):
            cv.line([(-12.5 + j * 0.9, -6.5), (-12.3 + j * 0.9, -3.0)], (150, 150, 160), 0.25)
        cv.poly([(4.0, -40.0), (5.2, -40.0), (12.0, 0.1), (7.0, 0.1)], mix(c, (255, 236, 180), 0.35), None, 0)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('berry_tree')
def el_berry_tree(e, t):
    """the old GIANT berry bush (seen from the tiny world): thick woody stems, huge leaves, green berries and ONE big
    glowing RED grow-berry hanging at (x+1.6, h 3.4). gone=t = the red berry is taken. Solid r 1.2.
    Hollow between the roots at the front = the toad's home (see toad_home)."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        night = e.get('night', False)
        sunset = e.get('sunset', False)
        wc = (120, 80, 50)
        for (x0, x1, w) in ((-0.6, -3.5, 0.6), (0.2, 0.8, 0.8), (0.7, 4.0, 0.55), (-0.2, -1.6, 0.5)):
            cv.line([(x0, 0.1), (x1 * 0.5, -3.0), (x1, -7.5)], OL, w + 0.08)
            cv.line([(x0, 0.1), (x1 * 0.5, -3.0), (x1, -7.5)], wc, w)
        rng = random.Random(e['seed'])
        for k in range(18):
            lx, ly = rng.uniform(-6, 6), rng.uniform(-11, -5.5)
            c = LEAF[k % 4]
            if sunset:
                c = mix(c, (220, 140, 80), 0.25)
            if night:
                c = mix(shade(c, 0.5), (40, 50, 90), 0.3)
            cv.ell(lx, ly, 1.6, 0.9, c, OL, 0.04, rng.uniform(-0.8, 0.8))
        for k in range(6):
            bx, by = rng.uniform(-4, 4), rng.uniform(-6.5, -5.0)
            cv.line([(bx, by - 0.8), (bx, by)], (90, 120, 60), 0.06)
            cv.circ(bx, by + 0.3, 0.32, (140, 190, 80), OL, 0.03, 14)
        if not (e.get('gone') is not None and t >= e['gone']):
            bx, by = 1.6, -3.0
            cv.line([(1.2, -5.4), (bx, by - 0.7)], (90, 120, 60), 0.1)
            gl = 0.5 + 0.5 * math.sin(t * 4)
            glow_at(cv, g, bx, by, 0.35 + 0.1 * gl, (255, 120, 120))
            cv.circ(bx, by, 0.7, (230, 40, 50), OL, 0.04, 24)
            cv.circ(bx - 0.24, by - 0.26, 0.18, (255, 190, 190), None, 0, 10)
            cv.ell(bx, by - 0.7, 0.3, 0.1, (70, 150, 60), None, 0)
            for k in range(3):
                a = t * 1.5 + k * 2.1
                cv.circ(bx + math.cos(a) * 1.0, by + math.sin(a) * 0.6, 0.06 + 0.03 * gl, (255, 240, 220), None, 0, 8)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('toad_home')
def el_toad_home(e, t):
    """the toad's little home under the berry bush roots: a round door in a mossy mound with a tiny window + mailbox.
    flood=(t0,t1) water rises around it (+ floating things), dry=t the water drains away again. Solid r 1.6."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        c = (110, 90, 60)
        if e.get('night'):
            c = shade(c, 0.6)
        cv.poly(ell_pts(0, 0.05, 2.0, 2.2, 0, 24, math.pi, 2 * math.pi) + [(2.0, 0.1), (-2.0, 0.1)], c, OL, 0.04)
        for (ox, oy, r) in ((-1.2, -1.9, 0.6), (0.3, -2.3, 0.7), (1.3, -1.6, 0.5)):
            cv.circ(ox, oy, r, (90, 150, 70), None, 0, 14)
        cv.poly([(-0.7, 0.05)] + ell_pts(0, -0.9, 0.7, 0.7, 0, 14, math.pi, 2 * math.pi) + [(0.7, 0.05)], (80, 140, 90), OL, 0.03)
        cv.circ(0.45, -0.6, 0.07, (250, 200, 60), None, 0, 8)
        cv.circ(-1.3, -1.0, 0.25, (250, 236, 170), OL, 0.02, 12)
        cv.poly([(1.6, 0.05), (1.7, 0.05), (1.7, -1.0), (1.6, -1.0)], (120, 84, 50), None, 0)
        cv.poly([(1.4, -1.0), (1.95, -1.0), (1.95, -1.35), (1.4, -1.35)], (70, 120, 200), OL, 0.015)
        cv.pop()
    out = [('stand', e['D'], fn)]
    fw = e.get('flood')
    if fw:
        def water(cv, g):
            u = _grow(t, fw)
            dt = e.get('dry')
            if dt is not None and t >= dt:
                u *= max(0.0, 1 - (t - dt) / 2.5)
            if u <= 0.01:
                return
            x, D = e['x'], e['D']
            r = 3.4 * u + 0.5
            ground_poly(cv, [(x + r * 1.1 * math.cos(a), D - 0.4 + r * 0.42 * math.sin(a)) for a in [i * math.pi / 18 for i in range(36)]], (110, 170, 214))
            for k in range(4):
                ph = (t * 0.8 + k * 0.25) % 1.0
                cx, cD = x - r * 0.6 + k * r * 0.4, D - 0.5
                cv.line([proj(cx + ph * 0.5 * math.cos(a), cD + ph * 0.2 * math.sin(a))[:2] for a in [i * math.pi / 8 for i in range(17)]],
                        mix((220, 240, 255), (110, 170, 214), ph), 1.4)
        out.append(('decal', e['D'] + 2.0, water))
    return out


@element('runoff')
def el_runoff(e, t):
    """sprinkler water running across the ground towards x1 (a thin moving stream decal from x0 to x1 at D, width w).
    on=(t0,t1) flows; cut=(t, x) after t the water stops at x (dam) and turns away."""
    def fn(cv, g):
        on = e.get('on')
        if not on or t < on[0]:
            return
        x0, x1, D, w = e['x0'], e['x1'], e['D'], e.get('w', 0.8)
        u = clamp((t - on[0]) / 3.0)
        xe = lerp(x0, x1, u)
        ct = e.get('cut')
        if ct and t >= ct[0]:
            xe = min(xe, ct[1]) if x1 > x0 else max(xe, ct[1])
        if t >= on[1]:
            return
        pts = [(x0, D - w / 2), (xe, D - w / 2), (xe, D + w / 2), (x0, D + w / 2)]
        ground_poly(cv, pts, (120, 176, 216))
        for k in range(10):
            ph = (t * 1.5 + k * 0.1) % 1.0
            xx = lerp(x0, xe, ph)
            bx, by, sc = proj(xx, D + ((k % 3) - 1) * w * 0.25)
            cv.line([(bx - sc * 0.25, by), (bx + sc * 0.25, by)], (226, 244, 255), max(1.0, sc * 0.05))
        if ct and t >= ct[0]:
            # turned away: flows towards the camera (to the front) past the dam
            ground_poly(cv, [(ct[1] - w / 2, D), (ct[1] + w / 2, D), (ct[1] + 1.4, D - 4.0), (ct[1] + 0.2, D - 4.0)], (120, 176, 216))
    return [('decal', e['D'] + 0.6, fn)]


@element('leaf_dam')
def el_leaf_dam(e, t):
    """a little dam of big leaves + pebbles built across the runoff: leaves appear one by one during built=(t0,t1).
    Solid when finished (not in SOLID: keep characters next to it)."""
    def fn(cv, g):
        bw = e.get('built')
        u = _grow(t, bw) if bw else 1.0
        n = 7
        k_on = int(u * n + 0.001)
        for k in range(n):
            if k >= k_on:
                break
            dd = (k % 2) * 0.25
            frame(cv, lerp(e['x0'], e['x1'], (k + 0.5) / n), e['D'] + dd)
            cv.ell(0, -0.45 - 0.15 * (k % 3), 0.65, 0.42, LEAF[k % 4], OL, 0.03, (k % 2 - 0.5) * 0.5)
            cv.line([(-0.5, -0.45), (0.5, -0.55)], shade(LEAF[k % 4], 0.8), 0.03)
            cv.pop()
    return [('stand', e['D'] - 0.2, fn)]


@element('giant_sprinkler')
def el_giant_sprinkler(e, t):
    """the sprinkler seen from the tiny world: a yellow tower far back (D ~ 30) spraying giant drops; on=[(t0,t1)]"""
    return el_sprinkler(dict(e, scale=e.get('scale', 14.0)), t)


@element('string_lights')
def el_string_lights(e, t):
    """warm bokeh light dots far behind (night garden seen from the tiny world): a big blurred glow row"""
    def fn(cv, g):
        frame(cv, 0.0, e['D'])
        for k in range(-12, 13):
            x = k * 3.2
            y = -e.get('h', 10.0) - 2.0 * math.cos(k * 0.6)
            c = [(255, 210, 120), (255, 150, 150), (150, 220, 255), (255, 240, 150)][k % 4]
            glow_at(cv, g, x, y, 2.2, c)
            cv.circ(x, y, 0.5, c, None, 0, 14)
        cv.pop()
    return [('stand', e['D'], fn)]


# =============================================================== items
TINY_ITEMS = ['watering_can', 'blue_berry', 'red_berry', 'garden_map', 'big_crumb', 'leaf_boat', 'big_drop', 'ribbon', 'leaf_piece',
              'pebble', 'big_bee', 'ladybug', 'magic_swirl', 'nectar', 'water_wave', 'stick_oar', 'dandelion_seed', 'dew_ball']


def draw_tiny_item(cv, kind, var=0):
    if kind == 'watering_can':
        c = (70, 150, 220)
        cv.poly([(-0.18, 0.0), (0.18, 0.0), (0.16, -0.3), (-0.16, -0.3)], c, OL, 0.012)
        cv.line([(0.15, -0.08), (0.42, -0.32)], c, 0.04)
        cv.ell(0.44, -0.34, 0.05, 0.03, shade(c, 0.8), OL, 0.008, -0.6)
        cv.line(qbez((-0.14, -0.3), (0.0, -0.48), (0.14, -0.3), 8), shade(c, 0.8), 0.03)
        if var == 1:
            for k in range(6):
                cv.circ(0.5 + k * 0.05, -0.3 + k * 0.08, 0.018, (180, 220, 250), None, 0, 6)
    elif kind == 'blue_berry':
        cv.circ(0, -0.06, 0.07, (70, 110, 240), OL, 0.01, 14)
        cv.circ(-0.02, -0.09, 0.022, (200, 220, 255), None, 0, 8)
    elif kind == 'red_berry':
        # the big glowing grow-berry (r 0.5 at scale 1, base at the bottom)
        cv.circ(0, -0.5, 0.5, (230, 40, 50), OL, 0.04, 24)
        cv.circ(-0.17, -0.68, 0.13, (255, 190, 190), None, 0, 10)
        cv.ell(0, -1.0, 0.22, 0.08, (70, 150, 60), None, 0)
        cv.line([(0, -1.0), (0.05, -1.2)], (90, 120, 60), 0.05)
    elif kind == 'garden_map':
        # Grandpa Snail's drawing scratched into the soil, shown upright (1.6 m wide): bush with a red berry, the
        # puddle, a sun going down = before sunset
        cv.poly([(-0.85, 0.0), (0.85, 0.0), (0.8, -1.0), (-0.8, -1.0)], (150, 110, 70), (110, 80, 50), 0.02)
        ln = (90, 60, 40)
        cv.line([(-0.7, -0.15), (-0.3, -0.5), (0.1, -0.3), (0.5, -0.55)], ln, 0.02)
        cv.ell(-0.25, -0.2, 0.22, 0.08, (120, 170, 214), ln, 0.012)
        cv.circ(0.55, -0.55, 0.18, (70, 140, 60), ln, 0.012, 14)
        cv.circ(0.6, -0.5, 0.06, (230, 40, 50), None, 0, 8)
        cv.circ(-0.6, -0.15, 0.05, (138, 158, 196), ln, 0.008, 8)
        cv.poly(ell_pts(-0.45, -0.78, 0.14, 0.14, 0, 12, math.pi, 2 * math.pi), (250, 150, 60), None, 0)
        cv.line([(-0.62, -0.78), (-0.28, -0.78)], ln, 0.012)
        cv.line([(-0.45, -0.74), (-0.45, -0.6)], (210, 60, 40), 0.02)
        cv.poly([(-0.49, -0.62), (-0.41, -0.62), (-0.45, -0.56)], (210, 60, 40), None, 0)
    elif kind == 'big_crumb':
        cv.poly([(-0.45, 0.0), (0.5, 0.0), (0.6, -0.35), (0.3, -0.7), (-0.2, -0.65), (-0.55, -0.35)], (222, 172, 104), OL, 0.025)
        for (ox, oy) in ((-0.2, -0.3), (0.2, -0.45), (0.3, -0.15), (-0.05, -0.5)):
            cv.circ(ox, oy, 0.05, (120, 70, 40), None, 0, 8)
    elif kind == 'leaf_boat':
        # a big curled leaf used as a boat (~3 m). var 0 = whole boat, var 1 = only the front rim (draw in front of riders)
        c = (90, 170, 66)
        if var == 0:
            cv.poly([(-1.6, -0.5), (-1.2, -0.1), (1.2, -0.1), (1.7, -0.6), (1.2, 0.15), (-1.2, 0.15)], shade(c, 0.85), OL, 0.03)
            cv.line([(-1.4, -0.2), (1.5, -0.25)], shade(c, 0.7), 0.03)
        cv.poly([(-1.6, -0.6), (-1.1, -0.32), (1.1, -0.32), (1.7, -0.7), (1.25, 0.12), (-1.25, 0.12)], c, OL, 0.03)
        cv.line([(-1.3, 0.02), (1.4, 0.0)], shade(c, 0.75), 0.03)
        for k in range(5):
            x = -0.9 + k * 0.45
            cv.line([(x, 0.0), (x + 0.2, -0.12)], shade(c, 0.75), 0.02)
    elif kind == 'big_drop':
        # a giant falling water drop (~1.4 m), var 1 = splash crown on the ground
        if var == 1:
            for k in range(9):
                a = math.pi * (1.05 + k * 0.11)
                cv.line([(0, 0), (math.cos(a) * 1.2, math.sin(a) * 1.0)], (190, 230, 252), 0.16)
                cv.circ(math.cos(a) * 1.35, math.sin(a) * 1.15, 0.12, (210, 238, 255), None, 0, 8)
            cv.ell(0, 0.0, 1.2, 0.25, (160, 210, 240), None, 0)
        else:
            cv.poly([(0, -1.4)] + ell_pts(0, -0.45, 0.5, 0.5, 0, 20, -0.3, math.pi + 0.3)[::-1], (186, 226, 250), (110, 170, 214), 0.03)
            cv.ell(-0.18, -0.6, 0.1, 0.18, (255, 255, 255), None, 0, 0.3, 12)
    elif kind == 'ribbon':
        cv.circ(0, -0.1, 0.09, (60, 110, 220), OL, 0.01, 16)
        cv.circ(0, -0.1, 0.05, (250, 210, 60), None, 0, 12)
        for sx in (-1, 1):
            cv.poly([(sx * 0.02, -0.03), (sx * 0.07, 0.12), (sx * 0.04, 0.1), (sx * 0.01, 0.14)], (60, 110, 220), OL, 0.006)
    elif kind == 'leaf_piece':
        cv.ell(0, -0.3, 0.6, 0.35, (80, 160, 62), OL, 0.025, 0.2)
        cv.line([(-0.5, -0.22), (0.5, -0.4)], (60, 130, 50), 0.025)
    elif kind == 'pebble':
        cv.ell(0, -0.25, 0.4, 0.28, (160, 156, 150), OL, 0.025)
        cv.ell(-0.12, -0.35, 0.12, 0.06, (196, 192, 186), None, 0)
    elif kind == 'big_bee':
        # a bee as big as a car in the tiny world (~1.8 m long), wings buzzing (var = animation frame)
        f = var % 2
        cv.ell(0, -0.5, 0.85, 0.55, (250, 200, 40), OL, 0.03)
        for x in (-0.35, 0.05, 0.42):
            cv.line([(x, -1.0), (x + 0.05, -0.02)], (40, 34, 30), 0.16)
        cv.circ(0.85, -0.6, 0.38, (40, 34, 30), OL, 0.03, 18)
        cv.circ(0.98, -0.68, 0.12, (255, 255, 255), None, 0, 10)
        cv.circ(1.02, -0.68, 0.06, (10, 10, 10), None, 0, 8)
        cv.poly([(-0.9, -0.5), (-1.15, -0.45), (-0.9, -0.4)], (40, 34, 30), None, 0)
        for (ox, a) in ((-0.15, -1.2 if f else -0.6), (0.25, -1.0 if f else -0.4)):
            cv.ell(ox + math.cos(a) * 0.3, -0.95 + math.sin(a) * 0.3, 0.42, 0.22, (220, 240, 255), (150, 180, 210), 0.02, a)
        cv.line(qbez((0.95, -0.95), (1.05, -1.3), (1.25, -1.35), 6), (40, 34, 30), 0.04)
    elif kind == 'ladybug':
        cv.poly(ell_pts(0, -0.05, 0.9, 0.85, 0, 24, math.pi, 2 * math.pi), (226, 40, 40), OL, 0.03)
        cv.line([(0, -0.9), (0, -0.05)], OL, 0.03)
        for (ox, oy) in ((-0.45, -0.45), (0.45, -0.45), (-0.25, -0.2), (0.3, -0.2), (0.0, -0.65)):
            cv.circ(ox, oy, 0.12, (30, 26, 24), None, 0, 10)
        cv.circ(0.85, -0.2, 0.3, (30, 26, 24), OL, 0.02, 14)
        cv.circ(0.95, -0.28, 0.08, (255, 255, 255), None, 0, 8)
    elif kind == 'magic_swirl':
        # sparkly magic swirl around a character (var = phase step)
        ph = var * 0.4
        for k in range(14):
            a = k * 0.9 + ph
            r = 0.4 + k * 0.08
            cv.circ(math.cos(a) * r, -0.3 - k * 0.15, 0.05 + 0.02 * (k % 3), [(130, 190, 255), (255, 255, 255), (200, 160, 255)][k % 3], None, 0, 8)
    elif kind == 'nectar':
        for (ox, oy, r) in ((0.0, 0.0, 0.14), (0.12, 0.05, 0.1), (-0.12, 0.06, 0.09), (0.0, 0.14, 0.07)):
            cv.circ(ox, oy, r, (255, 200, 70), (220, 150, 40), 0.008, 12)
    elif kind == 'water_wave':
        # a rushing wave of sprinkler water (~2.4 m long) - carries things along
        cv.poly([(-1.2, 0.05), (-0.6, -0.5), (0.2, -0.75), (0.9, -0.5), (1.2, 0.05)], (140, 196, 236), (100, 160, 210), 0.03)
        for k in range(5):
            cv.circ(-0.8 + k * 0.4, -0.55 - 0.15 * math.sin(k * 1.7 + var), 0.14, (230, 246, 255), None, 0, 10)
    elif kind == 'stick_oar':
        cv.line([(0, 0.4), (0, -0.8)], (150, 110, 70), 0.06)
        cv.ell(0, 0.55, 0.1, 0.22, (150, 110, 70), OL, 0.012)
    elif kind == 'dew_ball':
        # a rolling dew drop ball, CENTRED on the origin (r 0.7) - use s.roll(..., radius=0.7) or hold it
        r = 0.7
        cy = 0.0 if var == 0 else -r
        cv.circ(0, cy, r, (196, 230, 250), (120, 170, 210), 0.03, 30)
        cv.ell(0, cy + r * 0.3, r * 0.75, r * 0.45, (220, 242, 255), None, 0, 0, 24)
        cv.ell(-r * 0.35, cy - r * 0.4, r * 0.22, r * 0.14, (255, 255, 255), None, 0, -0.5, 14)
    elif kind == 'dandelion_seed':
        cv.line([(0, 0.0), (0, -0.9)], (240, 236, 220), 0.03)
        cv.ell(0, 0.05, 0.05, 0.1, (160, 120, 70), None, 0)
        for k in range(11):
            a = math.pi * (1.0 + k * 0.1)
            cv.line([(0, -0.9), (math.cos(a) * 0.7, -0.9 + math.sin(a) * 0.5)], (250, 250, 250), 0.015)
