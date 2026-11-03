"""Ant City kit (EP023 'The Cheese Train'): the world seen at ANT size - a picnic table top with a checkered cloth and
giant picnic food, the side of the picnic table with a bendy straw slide, a clover meadow with a giant sleeping dog,
a garden path with flower pots, the gate of Red Ant City (ground level) and the city INSIDE (an underground cut-away
with tunnels, pantry, nursery and the Queen's hall). Imported at the end of props.py.

Elements:
  tablecloth(x0, x1, D0, D1, col, sq)    checkered picnic cloth (decal, red/white), crumbs
  picnic_food(food='sandwich|cup|apple|napkin|salt', scale)   giant food on the table (solid)
  fest_board(x, D)                       'QUEEN'S CHEESE FESTIVAL - TONIGHT' poster on a toothpick stand
  table_side(x0, x1, D, top, leg_x)      the picnic table seen from the lawn: slab + checkered drape + leg
  straw(x0, h0, x1, D)                   bendy striped drinking straw from the table top (x0, h0) down to the lawn (x1)
  clover(x, D, h, n)                     clover plants as tall as trees (3 heart leaves), white clover flowers
  dandelion(x, D, h)                     dandelion puff ball on a long stalk
  giant_dog(x, D, sniff=[(t0,t1)], eye=[(t0,t1)], tail=[(t0,t1)], scale)   huge sleeping dog (head on paws)
  flower_pot(x, D, col, plant, scale)    terracotta flower pot as big as a house
  paving(x0, x1, D0, D1)                 stone garden path (decal)
  ant_gate(x, D, door_r, night, lit)     Red Ant City gate: dirt mound, twig towers, leaf roofs, red flags, round door
  ant_tunnels(D, night)                  the city INSIDE (cut-away backdrop, use with ground='jungle' + soil_floor)
  soil_floor(x0, x1, D0, D1)             brown tunnel floor (decal)
  firefly_lamps(x0, x1, D, h, n)         hanging firefly lanterns (glow)
  matchbox_stage(x, D)                   festival stage made from a matchbox
Items: cheese (var = bites 0..5), cheese_ring (cheese stuck around Milo's head), cheese_cube, cheese_crumb, toy_whistle,
fest_flyer, bottlecap_boat (var 0 boat, 1 front rim only), matchstick, berry_lamp.
"""
import math, random
from .canvas import *
from .world import proj, frame, LEAF
from .props import element, ground_poly, glow_at, _win, _grow
from . import items as IT

SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
CHEESE = (252, 206, 70)
CHEESE_D = (226, 170, 40)


def _gpoly(cv, pts, col):
    ground_poly(cv, pts, col)


# =============================================================== table top
@element('tablecloth')
def el_tablecloth(e, t):
    """red/white checkered picnic cloth covering x0..x1, D0..D1 (flat decal). The far edge (D1) shows the table edge."""
    x0, x1, D0, D1 = e.get('x0', -30.0), e.get('x1', 30.0), e.get('D0', 2.0), e.get('D1', 26.0)
    sq = e.get('sq', 2.4)
    c1 = e.get('col', (222, 58, 56))
    c2 = (252, 246, 236)
    if e.get('sunset'):
        c1, c2 = mix(c1, (240, 120, 80), 0.15), mix(c2, (255, 200, 150), 0.2)

    def fn(cv, g):
        _gpoly(cv, [(x0, D0), (x1, D0), (x1, D1), (x0, D1)], c2)
        i0 = int(math.floor(x0 / sq))
        j0 = int(math.floor(D0 / sq))
        for i in range(i0, int(x1 / sq) + 1):
            for j in range(j0, int(D1 / sq) + 1):
                if (i + j) % 2:
                    continue
                a, b = max(x0, i * sq), min(x1, (i + 1) * sq)
                c, d = max(D0, j * sq), min(D1, (j + 1) * sq)
                if a < b and c < d:
                    _gpoly(cv, [(a, c), (b, c), (b, d), (a, d)], c1)
        # half-tone stripes between (gingham look)
        for i in range(i0, int(x1 / sq) + 1):
            a, b = max(x0, i * sq + sq * 0.42), min(x1, i * sq + sq * 0.58)
            if a < b:
                _gpoly(cv, [(a, D0), (b, D0), (b, D1), (a, D1)], mix(c1, c2, 0.55))
        rng = random.Random(e['seed'])
        for k in range(e.get('crumbs', 26)):
            cx, cD = rng.uniform(x0, x1), rng.uniform(D0 + 0.5, D1)
            r = rng.uniform(0.08, 0.2)
            _gpoly(cv, [(cx + r * math.cos(a), cD + r * 0.5 * math.sin(a)) for a in [q * math.pi / 4 for q in range(8)]],
                   (232, 188, 120))
    return [('decal', 0.0, fn)]


@element('picnic_food')
def el_picnic_food(e, t):
    """giant picnic food standing on the table (ant scale): sandwich, cup (+straw), apple, napkin, salt shaker"""
    food = e.get('food', 'sandwich')

    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        if food == 'sandwich':
            cv.poly([(-4.0, 0.0), (4.0, 0.0), (4.1, -1.2), (-4.1, -1.2)], (230, 180, 110), OL, 0.06)
            cv.poly([(-4.4, -1.1), (4.4, -1.1)] + [(4.4 - k * 0.55, -1.5 - 0.25 * (k % 2)) for k in range(17)], (110, 190, 80), OL, 0.04)
            cv.poly([(-4.1, -1.5), (4.1, -1.5), (4.0, -2.0), (-4.0, -2.0)], (240, 120, 100), OL, 0.04)
            cv.poly([(-4.2, -2.0), (4.2, -2.0), (4.3, -2.5), (-4.3, -2.5)], CHEESE, OL, 0.04)
            cv.poly([(-4.1, -2.5), (4.1, -2.5), (3.8, -3.6)] + ell_pts(0, -3.6, 3.8, 0.7, 0, 20, 0, -math.pi)[1:] + [(-3.8, -3.6)],
                    (236, 190, 120), OL, 0.06)
            for (sx, sy) in ((-2.0, -3.9), (0.5, -4.0), (2.4, -3.8), (-0.8, -3.7)):
                cv.ell(sx, sy, 0.14, 0.06, (250, 236, 200), None, 0)
        elif food == 'cup':
            c = e.get('col', (90, 170, 240))
            cv.poly([(-2.2, 0.0), (2.2, 0.0), (2.8, -7.0), (-2.8, -7.0)], (252, 252, 250), OL, 0.06)
            for k in range(5):
                y = -1.0 - k * 1.3
                w0 = 2.2 + 0.6 * (-y / 7.0)
                cv.poly([(-w0, y), (w0, y), (w0 + 0.05, y - 0.5), (-w0 - 0.05, y - 0.5)], c, None, 0)
            cv.ell(0, -7.0, 2.8, 0.5, shade(c, 0.6), OL, 0.05)
            # straw
            cv.line([(0.6, -7.0), (1.4, -10.4), (2.6, -11.0)], (250, 250, 250), 0.42)
            for k in range(6):
                u = k / 6
                cv.line([(0.6 + 0.8 * u, -7.0 - 3.4 * u), (0.66 + 0.8 * u, -7.25 - 3.4 * u)], (240, 70, 90), 0.42)
        elif food == 'apple':
            cv.circ(0, -2.6, 2.6, (226, 46, 52), OL, 0.06, 40)
            cv.ell(-0.9, -3.6, 0.6, 0.35, (255, 170, 170), None, 0, -0.5)
            cv.line([(0.0, -5.0), (0.3, -6.0)], (110, 70, 40), 0.18)
            cv.ell(0.9, -5.6, 0.8, 0.32, (90, 170, 70), OL, 0.03, -0.4)
        elif food == 'napkin':
            cv.poly([(-3.0, 0.0), (3.0, 0.0), (2.6, -0.9), (-2.6, -0.9)], (250, 240, 170), OL, 0.04)
            cv.poly([(-2.6, -0.9), (2.6, -0.9), (1.8, -1.5), (-1.8, -1.5)], (252, 246, 200), OL, 0.04)
        elif food == 'salt':
            cv.poly([(-1.0, 0.0), (1.0, 0.0), (1.2, -3.2), (-1.2, -3.2)], (236, 240, 246), OL, 0.05)
            cv.ell(0, -3.4, 1.25, 0.5, (190, 196, 206), OL, 0.04)
            for (hx, hy) in ((-0.4, -3.45), (0.0, -3.35), (0.4, -3.45)):
                cv.circ(hx, hy, 0.08, (90, 90, 100), None, 0, 8)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('fest_board')
def el_fest_board(e, t):
    """the GOAL picture: a big poster on two toothpicks - cheese wedge + crown + moon: QUEEN'S CHEESE FESTIVAL TONIGHT"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        for sx in (-1.0, 1.0):
            cv.line([(sx * 1.0, 0.0), (sx * 1.0, -2.6)], (220, 190, 140), 0.1)
        cv.poly([(-1.5, -0.9), (1.5, -0.9), (1.5, -3.2), (-1.5, -3.2)], (255, 248, 226), OL, 0.04)
        cv.poly([(-1.5, -2.75), (1.5, -2.75), (1.5, -3.2), (-1.5, -3.2)], (214, 40, 48), None, 0)
        cv.text(0, -2.97, "QUEEN'S", 0.24, (255, 255, 255), SANS)
        IT_cheese(cv, -0.45, -1.35, 0.9, 0)
        cv.push(); cv.tr(0.75, -2.0); cv.sc(1.1); IT.draw_item(cv, 'crown'); cv.pop()
        cv.circ(0.95, -1.35, 0.22, (250, 236, 150), OL, 0.015, 14)
        cv.circ(1.04, -1.4, 0.18, (255, 248, 226), None, 0, 14)
        cv.text(0, -1.05, 'CHEESE FESTIVAL', 0.2, (150, 60, 30), SANS)
        cv.text(0, -2.45, 'TONIGHT!', 0.26, (214, 40, 48), SANS)
        cv.pop()
    return [('stand', e['D'], fn)]


# =============================================================== the picnic table from the lawn
@element('table_side')
def el_table_side(e, t):
    """the picnic table seen from the lawn (ant scale): wooden slab (top at h=top, front face at D), a checkered
    cloth drape over the front edge, the table leg at leg_x going down to the lawn. Ants stand ON it at h=top,
    D slightly behind the front face (D+0.3 .. D+1.5)."""
    x0, x1, D, top = e.get('x0', -40.0), e.get('x1', 2.0), e['D'], e.get('top', 6.0)
    leg_x = e.get('leg_x', x1 - 3.0)
    wood = (186, 132, 82)

    def back(cv, g):
        # table top surface (thin strip seen almost edge-on) + the cloth on it
        _gpoly_h(cv, [(x0, D), (x1, D), (x1, D + 3.0), (x0, D + 3.0)], top, (250, 246, 236))
        sq = 1.6
        for i in range(int(x0 / sq) - 1, int(x1 / sq) + 1):
            if i % 2 == 0:
                a, b = max(x0, i * sq), min(x1, (i + 1) * sq)
                if a < b:
                    _gpoly_h(cv, [(a, D), (b, D), (b, D + 3.0), (a, D + 3.0)], top, (222, 58, 56))
        # the far table leg (behind)
        a, b = proj(leg_x - 0.5, D + 2.6, top), proj(leg_x + 0.5, D + 2.6, 0)
        cv.poly([(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])], shade(wood, 0.7), OL, 1.2)

    def front(cv, g):
        # the near leg
        a, b = proj(leg_x - 0.6, D + 0.2, top - 0.5), proj(leg_x + 0.6, D + 0.2, 0)
        cv.poly([(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])], wood, OL, 1.5)
        for k in range(3):
            yy = lerp(a[1], b[1], 0.25 + k * 0.25)
            cv.line([(a[0] + 4, yy), (b[0] - 4, yy + 6)], shade(wood, 0.82), 1.2)
        # slab front face
        p0, p1 = proj(x0, D, top), proj(x1, D, top - 0.5)
        cv.poly([(p0[0], p0[1]), (p1[0], p0[1]), (p1[0], p1[1]), (p0[0], p1[1])], shade(wood, 0.9), OL, 1.5)
        # checkered drape hanging over the front edge (scalloped hem)
        dr = e.get('drape', 1.1)
        sq = 0.8
        for i in range(int(x0 / sq) - 1, int(x1 / sq) + 1):
            a_, b_ = max(x0, i * sq), min(x1, (i + 1) * sq)
            if a_ >= b_:
                continue
            for j in range(2):
                h0, h1 = top + 0.02 - j * dr / 2, top + 0.02 - (j + 1) * dr / 2
                col = (222, 58, 56) if (i + j) % 2 == 0 else (252, 246, 236)
                q0, q1 = proj(a_, D - 0.05, h0), proj(b_, D - 0.05, h1)
                cv.poly([(q0[0], q0[1]), (q1[0], q0[1]), (q1[0], q1[1]), (q0[0], q1[1])], col, None, 0)
        q0, q1 = proj(x0, D - 0.05, top + 0.02), proj(x1, D - 0.05, top - dr)
        cv.line([(q0[0], q0[1]), (q1[0], q0[1])], OL, 1.4)
        cv.line([(q0[0], q1[1]), (q1[0], q1[1])], shade((222, 58, 56), 0.6), 1.2)
    return [('stand', D + 3.0, back), ('stand', D - 0.1, front)]


def _gpoly_h(cv, pts, h, col):
    cv.poly([proj(x, D, h)[:2] for (x, D) in pts], col, None, 0)


@element('straw')
def el_straw(e, t):
    """bendy striped drinking straw lying from the table top (x0, h0) down to the lawn at x1 (depth D)"""
    x0, h0, x1, D = e['x0'], e['h0'], e['x1'], e['D']

    def fn(cv, g):
        n = 14
        pts = [proj(lerp(x0, x1, k / n), D, lerp(h0, 0.15, k / n) + 0.25)[:2] for k in range(n + 1)]
        s = proj(0, D)[2]
        cv.line(pts, OL, s * 0.62)
        cv.line(pts, (252, 252, 250), s * 0.52)
        for k in range(n):
            if k % 2 == 0:
                cv.line([pts[k], pts[k + 1]], (240, 70, 90), s * 0.52, False)
        # bendy part near the top
        b = pts[1]
        for j in range(4):
            cv.line([(b[0] - s * 0.25 + j * s * 0.12, b[1] - s * 0.22), (b[0] - s * 0.25 + j * s * 0.12, b[1] + s * 0.22)],
                    (200, 200, 210), s * 0.03)
    return [('stand', D, fn)]


# =============================================================== meadow
@element('clover')
def el_clover(e, t):
    """clover plants as tall as trees (ant scale): thin stems with 3 heart leaves, white clover flower balls"""
    rng = random.Random(e['seed'])
    n = e.get('n', 3)
    plants = [(rng.uniform(-1.6, 1.6), e.get('h', 4.0) * rng.uniform(0.7, 1.1), rng.uniform(-0.5, 0.5), rng.random() < 0.4)
              for _ in range(n)]
    sh = _win(t, e.get('shake'))

    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        for (dx, h, lean, flower) in plants:
            sway = math.sin(t * 1.3 + dx) * 0.08 + (math.sin(t * 20) * 0.15 if sh else 0)
            top = (dx + lean + sway, -h)
            cv.line(qbez((dx, 0), (dx + lean * 0.3, -h * 0.5), top, 10), (70, 140, 60), 0.12)
            if flower:
                cv.circ(top[0], top[1] - 0.3, 0.55, (250, 248, 240), OL, 0.03, 20)
                for k in range(10):
                    a = k * 0.63
                    cv.circ(top[0] + math.cos(a) * 0.36, top[1] - 0.3 + math.sin(a) * 0.36, 0.14, (255, 236, 244), None, 0, 8)
            else:
                for k in range(3):
                    a = -math.pi / 2 + (k - 1) * 2.1
                    cx_, cy_ = top[0] + math.cos(a) * 0.62, top[1] + math.sin(a) * 0.5
                    cv.push(); cv.tr(cx_, cy_); cv.rot(a + math.pi / 2)
                    lc = LEAF[k % len(LEAF)]
                    cv.poly([(0, 0.55)] + ell_pts(-0.32, -0.15, 0.36, 0.42, 0, 12, math.pi * 0.3, math.pi * 1.6)
                            + ell_pts(0.32, -0.15, 0.36, 0.42, 0, 12, math.pi * 1.4, math.pi * 2.7), shade((96, 176, 76), 0.9 + 0.05 * k), OL, 0.03)
                    cv.line([(0, 0.5), (0, -0.3)], (200, 236, 180), 0.03)
                    cv.pop()
        cv.pop()
    return [('stand', e['D'], fn)]


@element('dandelion')
def el_dandelion(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        h = e.get('h', 6.0)
        sway = math.sin(t * 1.1 + e['seed']) * 0.15
        cv.line(qbez((0, 0), (0.2, -h * 0.5), (sway, -h), 10), (110, 160, 80), 0.14)
        cv.circ(sway, -h - 0.9, 1.0, (250, 250, 252), (200, 200, 210), 0.02, 30)
        for k in range(20):
            a = k * math.pi / 10
            cv.line([(sway, -h - 0.9), (sway + math.cos(a) * 1.0, -h - 0.9 + math.sin(a) * 1.0)], (220, 220, 230), 0.02)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('giant_dog')
def el_giant_dog(e, t):
    """a huge friendly dog asleep in the grass (seen from the ant world): head resting on the front paws, floppy ears,
    big black nose. sniff=[(t0,t1)] nose sniffs (nostrils flare, wind lines), eye=[(t0,t1)] one eye opens,
    tail=[(t0,t1)] the tail far back wags / thumps. The muzzle points to -x (the nose is at x - 3.6*scale)."""
    sniff = _win(t, e.get('sniff'))
    eye = _win(t, e.get('eye'))
    tail = _win(t, e.get('tail'))
    fur = e.get('col', (226, 170, 100))

    def body(cv, g):
        frame(cv, e['x'], e['D'] + 4.0)
        cv.sc(e.get('scale', 1.0))
        cv.poly(ell_pts(4.5, -3.0, 7.5, 3.4, 0, 40), shade(fur, 0.92), OL, 0.08)
        # tail
        wag = math.sin(t * 9) * 0.5 if tail else math.sin(t * 0.6) * 0.05
        cv.push(); cv.tr(11.4, -4.5); cv.rot(-0.6 + wag)
        cv.poly(ell_pts(1.8, 0, 2.0, 0.55, 0, 20), fur, OL, 0.06)
        cv.pop()
        cv.pop()

    def head(cv, g):
        frame(cv, e['x'], e['D'])
        sc = e.get('scale', 1.0)
        cv.sc(sc)
        breathe = math.sin(t * 1.4) * 0.08
        # front paws
        for px in (-1.6, 1.4):
            cv.ell(px, -0.55, 1.6, 0.7, shade(fur, 1.05), OL, 0.06)
            for k in range(3):
                cv.line([(px - 1.2 + k * 0.4, -0.2), (px - 1.2 + k * 0.4, -0.55)], OL, 0.05)
        # head
        cv.poly(ell_pts(0.6, -2.6 + breathe, 3.2, 2.3, 0, 36), fur, OL, 0.07)
        # muzzle to the left
        cv.poly(ell_pts(-2.4, -1.9 + breathe, 1.9, 1.1, 0, 30), (250, 230, 200), OL, 0.06)
        nose_s = 1.0 + (0.15 * abs(math.sin(t * 14)) if sniff else 0.0)
        cv.ell(-3.9, -2.3 + breathe, 0.6 * nose_s, 0.45 * nose_s, (40, 32, 34), OL, 0.04)
        cv.ell(-4.05, -2.45 + breathe, 0.18, 0.1, (140, 130, 140), None, 0)
        if sniff:
            for k in range(3):
                u = ((t - sniff[0]) * 2.0 + k / 3) % 1.0
                xx = -4.6 - 3.0 * (1 - u)
                cv.line([(xx, -2.6 + k * 0.3), (xx + 0.9, -2.6 + k * 0.3)], (255, 255, 255), 0.07)
        cv.line(qbez((-3.2, -1.4 + breathe), (-2.6, -1.1), (-1.8, -1.4 + breathe), 8), OL, 0.05)
        # eyes: closed (sleepy arcs) or one open
        for ex in (-0.6, 0.9):
            if eye and ex < 0:
                cv.circ(ex, -3.2 + breathe, 0.46, (255, 255, 255), OL, 0.04, 20)
                cv.circ(ex - 0.12, -3.2 + breathe, 0.24, (40, 30, 30), None, 0, 14)
            else:
                cv.line(qbez((ex - 0.4, -3.1 + breathe), (ex, -2.85 + breathe), (ex + 0.4, -3.1 + breathe), 8), OL, 0.07)
        # floppy ear
        flop = math.sin(t * 0.8) * 0.05
        cv.push(); cv.tr(2.4, -4.2 + breathe); cv.rot(0.4 + flop)
        cv.poly(ell_pts(0.6, 1.4, 1.0, 1.9, 0, 24), shade(fur, 0.7), OL, 0.06)
        cv.pop()
        cv.circ(1.6, -1.2 + breathe, 0.5, (220, 60, 60), OL, 0.04, 16)        # red collar tag
        cv.circ(1.6, -1.2 + breathe, 0.2, (250, 200, 60), None, 0, 10)
        cv.pop()
    return [('stand', e['D'] + 4.0, body), ('stand', e['D'], head)]


# =============================================================== garden path
@element('flower_pot')
def el_flower_pot(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        c = e.get('col', (210, 110, 70))
        if e.get('sunset'):
            c = mix(c, (240, 130, 90), 0.2)
        cv.poly([(-2.4, 0.0), (2.4, 0.0), (3.0, -4.6), (-3.0, -4.6)], c, OL, 0.06)
        cv.poly([(-3.3, -4.4), (3.3, -4.4), (3.3, -5.4), (-3.3, -5.4)], shade(c, 1.08), OL, 0.06)
        cv.line([(-2.2, -1.4), (2.2, -1.4)], shade(c, 0.85), 0.06)
        pl = e.get('plant', 'flower')
        if pl == 'flower':
            for (dx, fc) in ((-1.4, (250, 90, 140)), (0.4, (255, 200, 60)), (1.8, (160, 110, 240))):
                cv.line([(dx, -5.4), (dx * 1.1, -9.0)], (80, 150, 70), 0.14)
                for k in range(6):
                    a = k * math.pi / 3 + t * 0.2
                    cv.circ(dx * 1.1 + math.cos(a) * 0.55, -9.0 + math.sin(a) * 0.55, 0.45, fc, OL, 0.03, 14)
                cv.circ(dx * 1.1, -9.0, 0.35, (250, 220, 90), OL, 0.03, 12)
        elif pl == 'cactus':
            cv.poly(ell_pts(0, -7.4, 1.2, 2.4, 0, 24), (90, 170, 90), OL, 0.05)
            cv.poly(ell_pts(1.6, -7.8, 0.5, 1.0, 0, 16), (90, 170, 90), OL, 0.04)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('paving')
def el_paving(e, t):
    x0, x1, D0, D1 = e.get('x0', -30.0), e.get('x1', 30.0), e.get('D0', 2.0), e.get('D1', 14.0)
    c = e.get('col', (200, 190, 176))
    if e.get('sunset'):
        c = mix(c, (240, 170, 130), 0.25)
    rng = random.Random(e['seed'])

    def fn(cv, g):
        _gpoly(cv, [(x0, D0), (x1, D0), (x1, D1), (x0, D1)], shade(c, 0.78))
        w = 3.0
        for j, D in enumerate([D0 + k * 2.4 for k in range(int((D1 - D0) / 2.4) + 1)]):
            off = (j % 2) * w / 2
            x = x0 - off
            while x < x1:
                a, b = max(x0, x + 0.12), min(x1, x + w - 0.12)
                if a < b:
                    _gpoly(cv, [(a, D + 0.1), (b, D + 0.1), (b, min(D1, D + 2.3)), (a, min(D1, D + 2.3))],
                           shade(c, rng.uniform(0.94, 1.06)))
                x += w
    return [('decal', 0.0, fn)]


# =============================================================== Red Ant City
@element('ant_gate')
def el_ant_gate(e, t):
    """the gate of RED ANT CITY at ground level: wide dirt mound, two twig towers with leaf roofs, red flags, a round
    doorway (door_r, centre at x, bottom at the ground) with a wooden frame, firefly lamps, sign. night=True: lit windows."""
    night = e.get('night', False)
    dr = e.get('door_r', 1.1)

    def back(cv, g):
        frame(cv, e['x'], e['D'] + 0.6)
        c = (180, 120, 74) if not night else (110, 76, 56)
        if e.get('sunset'):
            c = mix(c, (220, 130, 90), 0.25)
        cv.poly(ell_pts(0, 0.05, 9.0, 5.2, 0, 48, math.pi, 2 * math.pi) + [(9.0, 0.1), (-9.0, 0.1)], c, OL, 0.07)
        rng = random.Random(e['seed'])
        for k in range(50):
            a, r = rng.uniform(math.pi, 2 * math.pi), rng.uniform(0.6, 8.0)
            cv.circ(math.cos(a) * r, math.sin(a) * r * 0.58, 0.09, shade(c, 0.85), None, 0, 6)
        # towers
        for tx in (-5.2, 5.2):
            cv.poly([(tx - 0.9, -2.0), (tx + 0.9, -2.0), (tx + 0.7, -6.6), (tx - 0.7, -6.6)], (150, 104, 64), OL, 0.05)
            for k in range(5):
                cv.line([(tx - 0.8, -2.4 - k * 0.9), (tx + 0.8, -2.4 - k * 0.9)], (120, 84, 50), 0.05)
            cv.poly([(tx - 1.6, -6.4), (tx + 1.6, -6.4), (tx, -8.4)], (90, 170, 70), OL, 0.05)
            cv.line([(tx, -8.4), (tx, -9.6)], (90, 60, 40), 0.06)
            wv = math.sin(t * 4 + tx) * 0.1
            cv.poly([(tx, -9.6), (tx + 1.0, -9.35 + wv), (tx, -9.05)], (226, 50, 42), OL, 0.02)
            wc = (255, 214, 110) if night else (250, 236, 180)
            cv.circ(tx, -4.6, 0.36, (80, 54, 36), OL, 0.02, 14)
            cv.circ(tx, -4.6, 0.26, wc, None, 0, 12)
            if night:
                glow_at(cv, g, tx, -4.6, 0.4, (255, 200, 110))
        # windows in the mound
        for (wx, wy) in ((-2.6, -3.4), (2.8, -3.0), (-7.0, -1.6), (7.2, -1.4), (0.0, -4.4)):
            wc = (255, 214, 110) if night else (250, 236, 180)
            cv.circ(wx, wy, 0.34, (80, 54, 36), OL, 0.02, 14)
            cv.circ(wx, wy, 0.25, wc, None, 0, 12)
            if night:
                glow_at(cv, g, wx, wy, 0.35, (255, 200, 110))
        cv.pop()

    def front(cv, g):
        frame(cv, e['x'], e['D'])
        # round door with frame + sign
        cv.poly(ell_pts(0, -dr, dr + 0.32, dr + 0.32, 0, 30, math.pi, 2 * math.pi) + [(dr + 0.32, 0.02), (dr, 0.02)]
                + ell_pts(0, -dr, dr, dr, 0, 30, 2 * math.pi, math.pi)[::1] + [(-dr, 0.02), (-dr - 0.32, 0.02)],
                (150, 100, 60), OL, 0.04)
        cv.poly([(-2.0, -2 * dr - 0.55), (2.0, -2 * dr - 0.55), (2.0, -2 * dr - 1.35), (-2.0, -2 * dr - 1.35)],
                (226, 50, 42), OL, 0.03)
        cv.text(0, -2 * dr - 0.95, 'RED ANT CITY', 0.34, (255, 250, 230), SANS)
        cv.pop()
    def hole(cv, g):
        frame(cv, e['x'], e['D'])
        cv.poly(ell_pts(0, -dr, dr, dr, 0, 30, math.pi, 2 * math.pi) + [(dr, 0.0), (-dr, 0.0)], (46, 30, 22), None, 0)
        if night or e.get('lit'):
            glow_at(cv, g, 0, -dr * 0.6, dr * 0.45, (255, 190, 100))
        cv.pop()
    return [('stand', e['D'] + 0.6, back), ('stand', e['D'] + 0.55, hole), ('stand', e['D'] - 0.02, front)]


@element('ant_tunnels')
def el_ant_tunnels(e, t):
    """RED ANT CITY inside: an underground cut-away wall far back (D ~ 13) - soil layers, tunnels, the pantry (seeds),
    the nursery (eggs in leaf cradles), the Queen's hall (arch + throne) in the middle, roots, firefly lamps."""
    D = e.get('D', 13.0)
    night = e.get('night', False)

    def fn(cv, g):
        frame(cv, 0.0, D)
        for i in range(10):
            y0, y1 = -30 + i * 3.1, -30 + (i + 1) * 3.1 + 0.05
            cv.poly([(-60, y0), (60, y0), (60, y1), (-60, y1)], mix((110, 70, 44), (150, 100, 62), i / 9), None, 0)
        rng = random.Random(e['seed'])
        for k in range(160):
            cv.circ(rng.uniform(-50, 50), rng.uniform(-28, 1), rng.uniform(0.06, 0.18), (96, 62, 40), None, 0, 6)
        tun = (196, 146, 98)
        # winding tunnels
        for path in ([(-40, -12), (-22, -14), (-14, -9), (-6, -10)], [(6, -10), (14, -9), (22, -14), (40, -12)],
                     [(-30, -20), (-18, -22), (-8, -18), (0, -20), (8, -18), (20, -22), (34, -19)],
                     [(-12, -9), (-10, -4), (-8, 0)], [(12, -9), (10, -4), (9, 0)]):
            cv.line(path, OL, 1.15)
            cv.line(path, tun, 0.95)
        # rooms
        def room(x, y, w, h):
            cv.poly(ell_pts(x, y, w, h, 0, 30), tun, OL, 0.06)
        room(-20, -13.5, 4.4, 2.6)          # pantry
        for k in range(7):
            cv.ell(-22.6 + k * 0.85, -12.0, 0.4, 0.26, (230, 190, 110), OL, 0.02)
            cv.ell(-22.2 + k * 0.85, -12.5, 0.4, 0.26, (200, 150, 90), OL, 0.02)
        room(20, -13.5, 4.4, 2.6)           # nursery
        for k in range(4):
            cv.ell(17.6 + k * 1.6, -12.6, 0.9, 0.3, (110, 170, 80), OL, 0.02)
            cv.ell(17.6 + k * 1.6, -13.0, 0.36, 0.5, (255, 252, 240), OL, 0.02)
        room(0, -20.5, 3.6, 2.2)            # store
        IT_cheese(cv, 0.0, -18.8, 1.2, 3)
        # roots from the top
        for (rx, ln) in ((-34, 6), (-8, 4), (16, 5), (30, 7)):
            cv.line(qbez((rx, -30), (rx + 1, -30 + ln * 0.6), (rx - 0.6, -30 + ln), 8), (150, 104, 70), 0.25)
        # firefly lamps
        for (lx, ly) in ((-28, -14), (-10, -16), (10, -16), (28, -14), (-16, -6), (16, -6), (-4, -23), (4, -23)):
            cv.line([(lx, ly - 1.2), (lx, ly - 0.4)], (90, 60, 40), 0.05)
            cv.circ(lx, ly, 0.4, (255, 240, 150), OL, 0.03, 14)
            glow_at(cv, g, lx, ly, 0.3, (255, 220, 120))
        cv.pop()
    return [('stand', D, fn)]


@element('queen_hall')
def el_queen_hall(e, t):
    """the Queen's hall at the bottom of the city (front, ground level): big arch frame, throne with a red cushion"""
    def back(cv, g):
        frame(cv, e['x'], e['D'] + 1.0)
        cv.sc(e.get('scale', 0.62))
        cv.poly(ell_pts(0, -3.0, 8.0, 6.2, 0, 40, math.pi, 2 * math.pi) + [(8.0, 0.1), (-8.0, 0.1)], (200, 150, 100), OL, 0.06)
        cv.poly([(-1.4, 0.0), (1.4, 0.0), (1.4, -2.6), (-1.4, -2.6)], (176, 126, 70), OL, 0.05)
        cv.poly(ell_pts(0, -2.6, 1.4, 1.6, 0, 20, math.pi, 2 * math.pi), (226, 180, 70), OL, 0.05)
        cv.poly([(-1.2, -0.9), (1.2, -0.9), (1.2, -1.4), (-1.2, -1.4)], (214, 40, 48), OL, 0.03)
        for sx in (-1, 1):
            cv.circ(sx * 1.4, -4.2, 0.35, (255, 210, 80), OL, 0.03, 12)
        for (bx, bc) in ((-5.0, (226, 50, 42)), (5.0, (250, 200, 60))):
            cv.poly([(bx - 0.8, -6.0), (bx + 0.8, -6.0), (bx + 0.8, -3.2), (bx, -3.7), (bx - 0.8, -3.2)], bc, OL, 0.03)
        cv.pop()
    return [('stand', e['D'] + 1.0, back)]


@element('soil_floor')
def el_soil_floor(e, t):
    x0, x1, D0, D1 = e.get('x0', -40.0), e.get('x1', 40.0), e.get('D0', 1.0), e.get('D1', 14.0)
    rng = random.Random(e['seed'])

    def fn(cv, g):
        _gpoly(cv, [(x0, D0), (x1, D0), (x1, D1), (x0, D1)], (176, 128, 84))
        for k in range(60):
            x, D = rng.uniform(x0, x1), rng.uniform(D0, D1)
            r = rng.uniform(0.05, 0.16)
            _gpoly(cv, [(x + r * math.cos(a), D + r * 0.5 * math.sin(a)) for a in [q * math.pi / 3 for q in range(6)]], (150, 104, 68))
    return [('decal', 0.0, fn)]


@element('firefly_lamps')
def el_firefly_lamps(e, t):
    """a string of glowing firefly lanterns hanging between x0 and x1 at height h"""
    n = e.get('n', 9)

    def fn(cv, g):
        x0, x1, D, h = e.get('x0', -10.0), e.get('x1', 10.0), e['D'], e.get('h', 5.0)
        pts = [proj(lerp(x0, x1, k / 20), D, h - 0.8 * math.sin(math.pi * k / 20))[:2] for k in range(21)]
        cv.line(pts, (60, 50, 40), proj(0, D)[2] * 0.04)
        for k in range(n):
            u = (k + 0.5) / n
            x = lerp(x0, x1, u)
            hh = h - 0.8 * math.sin(math.pi * u) - 0.35
            frame(cv, x, D, hh)
            fl = 0.85 + 0.15 * math.sin(t * 5 + k * 1.7)
            c = [(255, 230, 120), (255, 170, 150), (170, 230, 255), (220, 255, 150)][k % 4]
            cv.circ(0, 0, 0.28, c, OL, 0.02, 14)
            glow_at(cv, g, 0, 0, 0.1 * fl, c)
            cv.pop()
    return [('stand', e['D'], fn)]


@element('matchbox_stage')
def el_matchbox_stage(e, t):
    """festival stage made from a matchbox (2 m high)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        cv.poly([(-3.4, 0.0), (3.4, 0.0), (3.4, -1.4), (-3.4, -1.4)], (60, 120, 200), OL, 0.05)
        cv.poly([(-3.4, -0.5), (3.4, -0.5), (3.4, -0.9), (-3.4, -0.9)], (250, 220, 70), None, 0)
        cv.text(0, -0.72, 'MATCHES', 0.3, (60, 120, 200), SANS)
        cv.poly([(-3.4, -1.4), (3.4, -1.4), (3.1, -1.7), (-3.1, -1.7)], (226, 180, 120), OL, 0.04)
        cv.pop()
    return [('stand', e['D'], fn)]


# =============================================================== items
ANT_ITEMS = ['cheese', 'cheese_ring', 'cheese_cube', 'cheese_crumb', 'toy_whistle', 'fest_flyer', 'bottlecap_boat', 'matchstick',
             'berry_lamp']


def IT_cheese(cv, x, y, s, bites=0):
    """Swiss cheese wedge seen from the side, base centre at (x, y), ~1.2 x 0.8 m at s=1. bites 0..5 nibble the
    top-right corner away (Rusty's running gag)."""
    cv.push(); cv.tr(x, y); cv.sc(s)
    b = min(5, max(0, int(bites)))
    cut = 0.1 * b
    pts = [(-0.6, 0.0), (0.6, 0.0), (0.6, -0.42 + cut * 0.9)]
    # scalloped bite marks along the top-right corner
    if b:
        x0, y0 = 0.6, -0.42 + cut * 0.9
        x1, y1 = 0.6 - cut * 1.6, -0.42 - (cut * 1.6) * 0.25
        for k in range(1, 3 * b + 1):
            u = k / (3 * b)
            px, py = lerp(x0, x1, u), lerp(y0, y1, u)
            bump = 0.05 * math.sin(math.pi * ((k % 3) / 3.0))
            pts.append((px - bump, py + bump))
        pts.append((x1 - 0.05, -0.42 - (cut * 1.6 + 0.05) * 0.25))
    else:
        pts.append((0.6, -0.42))
    pts.append((-0.6, -0.72))
    cv.poly(pts, CHEESE, OL, 0.03)
    cv.poly([(-0.6, -0.72), (0.6 - cut * 1.6, -0.42 - cut * 0.4), (0.6 - cut * 1.6, -0.36 - cut * 0.4), (-0.6, -0.64)],
            (255, 230, 130), None, 0)
    for (hx, hy, r) in ((-0.35, -0.3, 0.12), (0.05, -0.18, 0.08), (0.3, -0.12, 0.06), (-0.1, -0.45, 0.07), (0.25, -0.32, 0.05)):
        if hx < 0.6 - cut * 1.6 - 0.1:
            cv.ell(hx, hy, r, r * 0.8, CHEESE_D, None, 0)
    cv.pop()


def draw_ant_item(cv, kind, var=0):
    if kind == 'cheese':
        IT_cheese(cv, 0, 0, 1.0, var)
    elif kind == 'cheese_ring':
        # the cheese wedge stuck around Milo's head: centre (0, 0) = head centre, a round HOLE (r 0.45) shows his face
        r = 0.45
        outer = [(-0.95, 0.42), (0.95, 0.42), (0.95, -0.2), (-0.95, -0.85)]
        hole = [(r * math.cos(a), r * math.sin(a)) for a in [-math.pi / 2 - k * 2 * math.pi / 32 for k in range(33)]]
        # keyhole polygon: outer outline -> slit to the hole -> hole (reversed) -> back
        pts = outer + [(-0.95, -0.85), (0.0, -0.66)] + [(0.0, -r)] + hole + [(0.0, -0.66), (-0.95, -0.85)]
        cv.poly(outer[:3] + [(0.0, -0.53)] + hole + [(0.0, -0.53)] + [(-0.95, -0.85)], CHEESE, None, 0)
        cv.poly(outer, None, OL, 0.03)
        cv.circ(0, 0, r, None, OL, 0.03, 30)
        for (hx, hy, rr) in ((-0.7, 0.1, 0.12), (0.62, 0.22, 0.09), (-0.5, -0.45, 0.08), (0.6, -0.05, 0.06)):
            cv.ell(hx, hy, rr, rr * 0.8, CHEESE_D, None, 0)
    elif kind == 'cheese_cube':
        cv.poly([(-0.14, 0.0), (0.14, 0.0), (0.14, -0.26), (-0.14, -0.26)], CHEESE, OL, 0.012)
        cv.poly([(-0.14, -0.26), (0.14, -0.26), (0.2, -0.32), (-0.08, -0.32)], (255, 230, 130), OL, 0.01)
        cv.circ(-0.04, -0.12, 0.04, CHEESE_D, None, 0, 8)
    elif kind == 'cheese_crumb':
        cv.ell(0, -0.04, 0.07, 0.05, CHEESE, OL, 0.008)
    elif kind == 'toy_whistle':
        cv.poly([(-0.12, -0.02), (0.08, -0.02), (0.08, -0.1), (-0.12, -0.1)], (250, 200, 60), OL, 0.01)
        cv.circ(0.1, -0.06, 0.06, (250, 200, 60), OL, 0.01, 12)
        cv.line([(-0.12, -0.06), (-0.2, -0.06)], (220, 60, 50), 0.03)
    elif kind == 'fest_flyer':
        cv.poly([(-0.32, 0.0), (0.32, 0.0), (0.32, -0.46), (-0.32, -0.46)], (255, 248, 226), OL, 0.012)
        cv.poly([(-0.32, -0.38), (0.32, -0.38), (0.32, -0.46), (-0.32, -0.46)], (214, 40, 48), None, 0)
        IT_cheese(cv, -0.1, -0.08, 0.2, 0)
        cv.push(); cv.tr(0.16, -0.2); cv.sc(0.3); IT.draw_item(cv, 'crown'); cv.pop()
    elif kind == 'bottlecap_boat':
        # red bottle cap boat (~2.6 m wide). var 0 = whole cap + matchstick mast with a leaf sail, var 1 = front rim only
        c = (220, 50, 46)
        if var == 0:
            cv.ell(0, -0.5, 1.3, 0.3, shade(c, 0.6), OL, 0.02)
            cv.line([(0.1, -0.5), (0.1, -2.1)], (230, 200, 150), 0.07)
            cv.circ(0.1, -2.15, 0.09, (230, 70, 50), None, 0, 10)
            cv.poly([(0.16, -2.0), (1.0, -1.3), (0.16, -0.8)], (110, 190, 80), OL, 0.02)
            cv.line([(0.2, -1.4), (0.8, -1.35)], (80, 150, 60), 0.02)
        cv.poly([(-1.3, -0.5), (1.3, -0.5), (1.2, 0.05), (-1.2, 0.05)], c, OL, 0.025)
        for k in range(12):
            x = -1.2 + k * 0.22
            cv.line([(x, -0.45), (x + 0.02, 0.0)], shade(c, 0.8), 0.03)
    elif kind == 'matchstick':
        cv.line([(0, 0), (0, -0.9)], (230, 200, 150), 0.06)
        cv.ell(0, -0.95, 0.06, 0.09, (220, 50, 40), OL, 0.008)
    elif kind == 'berry_lamp':
        cv.circ(0, -0.14, 0.13, (255, 236, 140), OL, 0.012, 14)
        cv.line([(0, -0.27), (0, -0.36)], (90, 60, 40), 0.02)
