"""Reef kit world (EP022 'The Shark Who Hummed Dun-Dun'), all UNDER THE SEA (use ground='seabed'):
  shoal         - a school of little fish that flies into SHAPES (star, heart, circle, shark, line, swarm, point, flee)
  shell_house   - spiral conch-shell house of Coral Town (door, round window, bubble chimney)
  bubble_lamp   - street lamp with a glowing bubble
  shoal_poster  - the SHOAL SHOW poster on a coral board (the goal picture)
  seagrass      - meadow of tall swaying sea grass
  wreck_hull    - INSIDE a sunken pirate ship: plank walls, ribs, portholes with light beams, lantern, barrels
  wreck_door    - a narrow doorway in the wreck (posts + beam) - somebody big gets stuck
  stingray      - a ray half buried in the sand; keys=[(t, x, h, flap)] it lifts off and swims
  sand_mound    - low sand dune hump (decor)
  trench_wall   - tall dark rock walls of the deep trench (left/right) with glowing specks
  whale_stage   - Big Blue: a huge friendly whale lying on the sea floor, his flat back is the stage (top h 2.2)
  lanternfish   - little glowing fish with a light on a stalk; keys=[(t, x, D, h)] the group swims along
Items: chest (var 0 closed, 1 open with an old boot), mic (seashell microphone), show_flyer.
Imported at the end of props.py."""
import math, random
from .canvas import *
from .world import proj, frame, LEAF
from .props import element, ground_poly, glow_at, _win
from . import items as IT


# ============================================================ shoal shapes
def _shape_pts(shape, n, rng):
    """n points (u, v) of a shape in a unit box (u right, v up) centred at 0"""
    pts = []
    if shape == 'star':
        for i in range(n):
            u = i / n
            k = u * 10
            j = int(k)
            f = k - j
            a0 = math.pi / 2 + j * math.pi / 5
            a1 = math.pi / 2 + (j + 1) * math.pi / 5
            r0 = 1.0 if j % 2 == 0 else 0.42
            r1 = 1.0 if (j + 1) % 2 == 0 else 0.42
            pts.append((lerp(math.cos(a0) * r0, math.cos(a1) * r1, f), lerp(math.sin(a0) * r0, math.sin(a1) * r1, f)))
    elif shape == 'heart':
        for i in range(n):
            a = i / n * 2 * math.pi
            x = 16 * math.sin(a) ** 3
            y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
            pts.append((x / 17.0, y / 17.0 + 0.1))
    elif shape == 'circle':
        for i in range(n):
            a = i / n * 2 * math.pi
            pts.append((math.cos(a), math.sin(a)))
    elif shape == 'shark':
        # side-view shark silhouette outline (facing left)
        poly = [(-1.0, 0.0), (-0.75, 0.2), (-0.35, 0.32), (-0.15, 1.05), (0.15, 0.32), (0.6, 0.2), (0.82, 0.08), (1.15, 0.85),
                (1.0, 0.0), (1.15, -0.75), (0.82, -0.1), (0.4, -0.25), (0.2, -0.6), (0.0, -0.28), (-0.5, -0.25), (-0.85, -0.12)]
        L = [0.0]
        for i in range(1, len(poly) + 1):
            a, b = poly[i - 1], poly[i % len(poly)]
            L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        for i in range(n):
            d = i / n * L[-1]
            for j in range(1, len(L)):
                if d <= L[j]:
                    a, b = poly[j - 1], poly[j % len(poly)]
                    f = (d - L[j - 1]) / max(1e-6, L[j] - L[j - 1])
                    pts.append((lerp(a[0], b[0], f), lerp(a[1], b[1], f)))
                    break
        # the eye + a grinning mouth line
        pts[-1] = (-0.62, 0.08)
        pts[-2] = (-0.66, 0.1)
        for j, (u, v) in enumerate(((-0.92, -0.05), (-0.82, -0.08), (-0.72, -0.06))):
            pts[-3 - j] = (u, v)
    elif shape == 'line':
        for i in range(n):
            pts.append((-1 + 2 * i / max(1, n - 1), 0.0))
    elif shape == 'point':
        for i in range(n):
            pts.append((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05)))
    elif shape == 'flee':
        for i in range(n):
            a = rng.uniform(0, 2 * math.pi)
            pts.append((math.cos(a) * 9.0, math.sin(a) * 4.0))
    else:   # swarm
        for i in range(n):
            a = rng.uniform(0, 2 * math.pi)
            r = math.sqrt(rng.random())
            pts.append((math.cos(a) * r, math.sin(a) * r * 0.6))
    return pts


PALETTE = [(255, 206, 60), (110, 200, 250), (250, 130, 170), (150, 230, 140), (255, 160, 70), (190, 150, 250)]


def shoal_pos(e, t, i):
    """(x, D, h, visible) of fish i of a shoal element at time t"""
    keys = e['keys']
    n = e.get('n', 24)
    trans = e.get('trans', 1.0)
    cur = None
    prev = None
    for k in keys:
        if k[0] <= t:
            prev, cur = cur, k
    if cur is None:
        cur = keys[0]

    def at(k):
        t0, shape, x, D, h = k[:5]
        sx = k[5] if len(k) > 5 else 1.0
        sy = k[6] if len(k) > 6 else sx
        rng = random.Random(e['seed'] * 31 + hash(shape) % 1000 + int(t0 * 10))
        pts = _shape_pts(shape, n, rng)
        u, v = pts[i % len(pts)]
        wob = 0.06 if shape not in ('point', 'flee') else 0.0
        return (x + u * sx + math.sin(t * 2.3 + i) * wob, D + (i % 3 - 1) * 0.05, h + v * sy + math.cos(t * 2.0 + i * 1.7) * wob)
    b = at(cur)
    if prev is not None and t < cur[0] + trans:
        a = at(prev)
        f = (t - cur[0]) / trans
        f = f * f * (3 - 2 * f)
        delay = (i % 7) * 0.03
        f = clamp((f - delay) / (1 - 0.21))
        p = (lerp(a[0], b[0], f), lerp(a[1], b[1], f), lerp(a[2], b[2], f))
    else:
        p = b
    p = (p[0], p[1], max(0.35, p[2]))
    vis = True
    if cur[1] == 'point' and t >= cur[0] + trans * 0.8:
        vis = False
    return p[0], p[1], p[2], vis


@element('shoal')
def el_shoal(e, t):
    """a school of n little fish that moves into shapes: keys=[(t, shape, x, D, h, sx, sy), ...] (shape: star heart circle
    shark line swarm point flee; sx/sy = half size in metres). trans = seconds to change shape. size = fish size.
    hide=[(t0,t1)] not drawn. A fish at a 'point' key disappears (e.g. into a shark's mouth)."""
    def fn(cv, g):
        if _win(t, e.get('hide')):
            return
        n = e.get('n', 24)
        sz = e.get('size', 1.0)
        for i in range(n):
            x, D, h, vis = shoal_pos(e, t, i)
            if not vis:
                continue
            x2, _, h2, _ = shoal_pos(e, t + 0.08, i)
            dx = x2 - x
            fdir = (1 if dx > 0.002 else -1 if dx < -0.002 else (1 if i % 2 else -1))
            col = PALETTE[i % len(PALETTE)] if not e.get('col') else e['col']
            frame(cv, x, D, h)
            cv.sc(fdir * 1.8 * sz, 1.8 * sz)
            cv.rot(clamp((h2 - h) * 3.0, -0.6, 0.6) * -1)
            cv.ell(0, 0, 0.17, 0.09, col, OL, 0.012)
            wag = math.sin(t * 14 + i) * 0.03
            cv.poly([(-0.14, 0), (-0.27, -0.08 + wag), (-0.27, 0.08 + wag)], shade(col, 0.85), OL, 0.01)
            cv.line([(0.03, -0.08), (0.05, 0.08)], shade(col, 0.7), 0.018)
            cv.circ(0.09, -0.02, 0.022, OL, None, 0, 6)
            cv.pop()
    return [('stand', e['D'], fn)]


# ============================================================ Coral Town
@element('shell_house')
def el_shell_house(e, t):
    """spiral conch-shell house: col (shell colour), door (round), window, bubbles rising from the tip. Solid r 1.3."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('scale', 1.0)
        cv.sc(s * e.get('flip', 1), s)
        col = e.get('col', (250, 200, 170))
        cv.poly([(-1.4, 0.02), (1.3, 0.02), (1.0, -1.2), (0.45, -2.3), (0.0, -3.3), (-0.35, -2.4), (-1.0, -1.4)], col, OL, 0.03)
        for j in range(5):
            y = -0.35 - j * 0.6
            w = 1.3 - j * 0.24
            cv.line(qbez((-w, y + 0.12), (0, y - 0.18), (w * 0.95, y + 0.05), 10), shade(col, 0.82), 0.04)
        for k in range(5):
            cv.poly([(0.9 - k * 0.2, -1.2 - k * 0.45), (1.15 - k * 0.2, -1.45 - k * 0.45), (0.85 - k * 0.2, -1.5 - k * 0.45)],
                    shade(col, 0.9), OL, 0.01)
        cv.ell(-0.25, -0.55, 0.42, 0.55, (110, 70, 90), OL, 0.02)
        cv.circ(-0.05, -0.5, 0.04, (250, 220, 120), None, 0, 6)
        lit = e.get('lit')
        cv.circ(0.55, -1.45, 0.24, (255, 220, 130) if lit else (170, 220, 240), OL, 0.02, 14)
        if lit:
            glow_at(cv, g, 0.55, -1.45, 0.25, (255, 210, 120))
        for k in range(3):
            u = (t * 0.4 + k / 3) % 1.0
            cv.circ(0.05 + math.sin(u * 6 + k) * 0.1, -3.4 - u * 1.8, 0.07 + 0.06 * u, None, (230, 246, 255), 0.02, 10)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('bubble_lamp')
def el_bubble_lamp(e, t):
    """coral street lamp with a glowing bubble on top (h 2.6)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.line([(0, 0), (0.05, -1.2), (0, -2.4)], (230, 120, 130), 0.09)
        for j in range(3):
            cv.line([(0.02, -0.6 - j * 0.6), (0.2, -0.75 - j * 0.6)], (230, 120, 130), 0.05)
        pul = 0.5 + 0.5 * math.sin(t * 2 + e['x'])
        cv.circ(0, -2.65, 0.28, (210, 245, 255), (150, 210, 240), 0.03, 18)
        cv.circ(-0.08, -2.75, 0.07, (255, 255, 255), None, 0, 8)
        glow_at(cv, g, 0, -2.65, 0.13 + 0.03 * pul, (170, 230, 255))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('shoal_poster')
def el_shoal_poster(e, t):
    """coral notice board with the SHOAL SHOW poster: moon over a lagoon, a heart made of fish, 'TONIGHT' (goal picture)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        for sx in (-0.8, 0.8):
            cv.line([(sx, 0), (sx, -2.4)], (230, 120, 130), 0.1)
        cv.poly([(-1.05, -1.0), (1.05, -1.0), (1.05, -2.6), (-1.05, -2.6)], (230, 140, 150), OL, 0.02)
        cv.poly([(-0.9, -1.1), (0.9, -1.1), (0.9, -2.5), (-0.9, -2.5)], (24, 44, 96), OL, 0.012)
        cv.circ(0.45, -2.15, 0.16, (250, 248, 220), None, 0, 14)
        for i in range(16):
            a = i / 16 * 2 * math.pi
            x = 16 * math.sin(a) ** 3 / 17 * 0.42
            y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 17 * 0.42
            cv.ell(-0.2 + x, -1.75 + y, 0.05, 0.03, PALETTE[i % 6], None, 0)
        cv.text(0, -2.38, e.get('text', 'SHOAL SHOW'), 0.17, (255, 220, 90))
        cv.text(0, -1.22, e.get('sub', 'TONIGHT - MOONLIGHT LAGOON'), 0.075, (230, 240, 255))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('seagrass')
def el_seagrass(e, t):
    """meadow of tall swaying sea grass from x0..x1 at D (rows, h). shake=[(t0,t1,x0,x1)] rustles part of it."""
    rng = random.Random(e['seed'])
    hh = e.get('h', 1.6)
    out = []
    for r_ in range(e.get('rows', 2)):
        D = e['D'] + r_ * 0.5
        blades = [(rng.uniform(e['x0'], e['x1']), rng.uniform(0.7, 1.2), rng.random()) for _ in range(int(abs(e['x1'] - e['x0']) * 6))]

        def fn(cv, g, D=D, blades=blades, r_=r_):
            for (x, k, ph) in blades:
                frame(cv, x, D)
                H = hh * k
                sw = math.sin(t * 1.4 + ph * 6 + x * 0.3) * 0.25
                for (s0, s1, sx0, sx1) in e.get('shake', ()):
                    if s0 <= t < s1 and sx0 <= x <= sx1:
                        sw += math.sin(t * 18 + ph * 9) * 0.3
                col = (70 + int(40 * ph), 160, 90) if r_ % 2 == 0 else (60, 140, 80)
                cv.poly(qbez((-0.04, 0), (sw * 0.4, -H * 0.5), (sw, -H), 8) + qbez((sw, -H), (sw * 0.4 + 0.03, -H * 0.5), (0.05, 0), 8),
                        col, None, 0)
                cv.pop()
        out.append(('stand', D, fn))
    return out


# ============================================================ inside the sunken ship
@element('wreck_hull')
def el_wreck_hull(e, t):
    """the INSIDE of a sunken pirate ship (back wall at D, put it ~ D 13): plank wall, curved ribs, portholes with
    green-blue light beams, hanging lantern, barrels and a flag on the wall"""
    def fn(cv, g):
        x0, x1, D = e.get('x0', -30.0), e.get('x1', 30.0), e['D']
        wood = (104, 74, 56)
        a, b = proj(x0, D, 0), proj(x1, D, 9.0)
        cv.poly([(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])], wood, None, 0)
        for j in range(18):
            h = j * 0.5
            p0, p1 = proj(x0, D, h), proj(x1, D, h)
            cv.line([p0[:2], p1[:2]], shade(wood, 0.78), max(1.0, p0[2] * 0.035))
        x = x0
        k = 0
        while x < x1:
            p0, p1 = proj(x, D, 0), proj(x, D, 9.0)
            cv.line([p0[:2], p1[:2]], shade(wood, 0.62), max(1.0, p0[2] * 0.28))
            if k % 2 == 0:
                c = proj(x + 2.0, D, 3.4)
                r = c[2] * 0.45
                cv.circ(c[0], c[1], r * 1.2, (150, 120, 70), OL, max(1, c[2] * 0.02), 18)
                cv.circ(c[0], c[1], r, (90, 170, 200), None, 0, 18)
                cv.circ(c[0] - r * 0.3, c[1] - r * 0.3, r * 0.25, (200, 240, 250), None, 0, 10)
                bot = proj(x + 3.4, D - 3.0, 0)
                cv.poly([(c[0] - r * 0.7, c[1]), (c[0] + r * 0.7, c[1]), (bot[0] + r * 2.2, bot[1]), (bot[0] - r * 0.6, bot[1])],
                        (120, 190, 210), None, 0)
            x += 4.0
            k += 1
        # flag on the wall
        f = proj(e.get('flag_x', 6.0), D - 0.05, 3.6)
        s = f[2]
        cv.poly([(f[0], f[1]), (f[0] + s * 1.2, f[1] + s * 0.05), (f[0] + s * 1.15, f[1] + s * 0.8), (f[0], f[1] + s * 0.75)], (30, 30, 36), OL, 1)
        cv.circ(f[0] + s * 0.58, f[1] + s * 0.32, s * 0.15, (240, 240, 230), None, 0, 10)
        cv.line([(f[0] + s * 0.4, f[1] + s * 0.55), (f[0] + s * 0.75, f[1] + s * 0.6)], (240, 240, 230), max(1, s * 0.05))
    return [('decal', e['D'] + 0.5, fn)]


@element('wreck_door')
def el_wreck_door(e, t):
    """a narrow wooden doorway inside the wreck (opening w, posts + top beam at h). The frame is drawn in front."""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        w = e.get('w', 1.2)
        h = e.get('h', 2.1)
        wood = (126, 88, 60)
        for sx in (-1, 1):
            cv.poly([(sx * w / 2, 0.02), (sx * (w / 2 + 0.3), 0.02), (sx * (w / 2 + 0.3), -h), (sx * w / 2, -h)], wood, OL, 0.02)
        cv.poly([(-w / 2 - 0.4, -h), (w / 2 + 0.4, -h), (w / 2 + 0.4, -h - 0.3), (-w / 2 - 0.4, -h - 0.3)], shade(wood, 0.9), OL, 0.02)
        shk = _win(t, e.get('shake'))
        if shk:
            cv.line([(-w / 2 - 0.3, -h - 0.35), (w / 2 + 0.3, -h - 0.35)], (200, 200, 200), 0.02)
        cv.pop()
    return [('stand', e['D'] - 0.4, fn)]


# ============================================================ sand flats
@element('stingray')
def el_stingray(e, t):
    """a stingray: lying flat, half buried in sand (only eyes + outline) until it lifts off. keys=[(t, x, h, flap 0/1)]
    (it glides between keys, flapping its wings when flap=1). Without keys it just lies at (x, D)."""
    keys = e.get('keys') or [(0.0, e['x'], 0.0, 0)]

    def pos():
        k0 = keys[0]
        for k in keys:
            if k[0] <= t:
                k0 = k
        i = keys.index(k0)
        if i + 1 < len(keys) and t >= k0[0]:
            k1 = keys[i + 1]
            f = clamp((t - k0[0]) / max(1e-6, k1[0] - k0[0]))
            f = f * f * (3 - 2 * f)
            return lerp(k0[1], k1[1], f), lerp(k0[2], k1[2], f), k0[3]
        return k0[1], k0[2], k0[3]

    def fn(cv, g):
        x, h, flap = pos()
        frame(cv, x, e['D'], h)
        cv.sc(e.get('scale', 1.0))
        col = e.get('col', (130, 150, 170))
        buried = h < 0.05 and not flap
        f = math.sin(t * 6) * 0.35 if flap else 0.0
        body = [(0, -0.35), (1.3, -0.12 - f), (0.25, 0.12), (0, 0.18), (-0.25, 0.12), (-1.3, -0.12 - f)]
        if buried:
            cv.poly(body, mix(col, (226, 210, 160), 0.6), None, 0)
            for k in range(6):
                cv.circ(-1.0 + k * 0.4, -0.05, 0.12, (226, 210, 160), None, 0, 10)
        else:
            cv.poly(body, col, OL, 0.02)
            cv.line([(0, 0.15), (0.15, 0.5), (0.05, 0.9)], shade(col, 0.8), 0.03)
            cv.ell(0, 0.0, 0.3, 0.1, mix(col, (255, 255, 255), 0.4), None, 0)
        for s in (-1, 1):
            cv.circ(s * 0.16, -0.22, 0.07, (255, 255, 255), OL, 0.01, 10)
            cv.circ(s * 0.16, -0.21, 0.035, OL, None, 0, 8)
        if not buried:
            cv.line(qbez((-0.12, -0.08), (0, 0.0), (0.12, -0.08), 6), OL, 0.02)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('sand_mound')
def el_sand_mound(e, t):
    """a low sand dune hump (decor, w wide, h high)"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        w, h = e.get('w', 3.0), e.get('h', 0.7)
        cv.poly(ell_pts(0, 0.03, w, h, 0, 26, math.pi, 2 * math.pi), e.get('col', (226, 208, 158)), None, 0)
        cv.line(ell_pts(0, 0.03, w * 0.7, h * 0.55, 0, 16, math.pi * 1.2, math.pi * 1.8), (240, 228, 190), 0.03)
        cv.pop()
    return [('stand', e['D'], fn)]


# ============================================================ the deep trench
@element('trench_wall')
def el_trench_wall(e, t):
    """tall dark rock cliff (one side of the trench): x, D, side=-1 (left wall) / +1 (right wall), h height, glowing specks"""
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        s = e.get('side', -1)
        hh = e.get('h', 9.0)
        col = e.get('col', (34, 40, 66))
        rng = random.Random(e['seed'])
        edge = [(0.0, 0.02)]
        for j in range(12):
            edge.append((rng.uniform(-0.6, 0.6) + s * 0.1 * j, -hh * (j + 1) / 12))
        far = s * 12.0
        cv.poly(edge + [(far, -hh), (far, 0.02)], col, OL, 0.03)
        for j in range(10):
            y = -rng.uniform(0.4, hh - 0.5)
            x = s * rng.uniform(0.6, 4.0)
            cv.line([(x, y), (x + s * rng.uniform(0.5, 1.5), y + rng.uniform(-0.3, 0.3))], shade(col, 0.75), 0.05)
        for j in range(14):
            y = -rng.uniform(0.3, hh)
            x = s * rng.uniform(0.3, 5.0)
            on = 0.5 + 0.5 * math.sin(t * 2.5 + j * 1.9)
            cv.circ(x, y, 0.035, mix((60, 120, 160), (160, 250, 255), on), None, 0, 6)
            if on > 0.7:
                glow_at(cv, g, x, y, 0.07, (120, 230, 255))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('lanternfish')
def el_lanternfish(e, t):
    """n little dark fish with glowing lights on a stalk. keys=[(t, x, D, h), ...] = where the group is (glides between
    keys); the fish swirl around that point. hide=[(t0,t1)]. Bright glow - the lights of the show."""
    keys = e['keys']
    rng = random.Random(e['seed'])
    fish = [(rng.uniform(-1.2, 1.2), rng.uniform(-0.4, 0.4), rng.uniform(-0.8, 0.8), rng.random()) for _ in range(e.get('n', 8))]

    def centre():
        k0 = keys[0]
        for k in keys:
            if k[0] <= t:
                k0 = k
        i = keys.index(k0)
        if i + 1 < len(keys) and t >= k0[0]:
            k1 = keys[i + 1]
            f = clamp((t - k0[0]) / max(1e-6, k1[0] - k0[0]))
            f = f * f * (3 - 2 * f)
            return lerp(k0[1], k1[1], f), lerp(k0[2], k1[2], f), lerp(k0[3], k1[3], f), k1[1] - k0[1]
        return k0[1], k0[2], k0[3], 0.0

    def fn(cv, g):
        if _win(t, e.get('hide')):
            return
        cx, cD, ch, mv = centre()
        sc = e.get('spread', 1.0)
        for (fx, fd, fh, ph) in fish:
            x = cx + fx * sc + math.sin(t * 1.3 + ph * 7) * 0.3
            h = ch + fh * sc + math.cos(t * 1.7 + ph * 5) * 0.2
            d = 1 if (mv > 0 or (mv == 0 and ph > 0.5)) else -1
            frame(cv, x, cD + fd, h)
            cv.sc(d * 1.6, 1.6)
            cv.ell(0, 0, 0.16, 0.09, (40, 50, 80), OL, 0.012)
            cv.poly([(-0.13, 0), (-0.25, -0.07), (-0.25, 0.07)], (50, 60, 96), OL, 0.01)
            cv.circ(0.08, -0.02, 0.03, (255, 255, 255), None, 0, 6)
            cv.line(qbez((0.1, -0.08), (0.18, -0.25), (0.26, -0.18), 6), (60, 70, 100), 0.015)
            on = 0.75 + 0.25 * math.sin(t * 4 + ph * 9)
            cv.circ(0.26, -0.18, 0.05, mix((255, 230, 120), (255, 255, 220), on), None, 0, 8)
            glow_at(cv, g, 0.26, -0.18, 0.06 * on, (255, 230, 140))
            cv.pop()
    return [('stand', keys[0][2] - 0.3, fn)]


# ============================================================ the stage: Big Blue the whale
WHALE_TOP = 2.2


@element('whale_stage')
def el_whale_stage(e, t):
    """Big Blue: huge friendly blue whale lying on the sea floor (from x-5.4 to x+5.6), head on the LEFT (big eye that
    blinks, smile), tail fluke up on the right, white grooved belly, blowhole bubbles. His flat back (x-3..x+3) is the
    stage at h 2.2: characters stand at D - 0.05 there with rise(..., 2.2). wink=[(t0,t1)], lights=True -> string of
    glowing shells along his back. Solid."""
    def body(cv, g):
        frame(cv, e['x'], e['D'])
        col = e.get('col', (80, 120, 190))
        top = -WHALE_TOP
        cv.poly(bez((-5.4, -0.6), (-5.6, top - 0.2), (-3.5, top), (-3.0, top), 14) + [(3.0, top)] +
                bez((3.0, top), (4.6, top + 0.1), (5.2, -1.4), (5.6, -0.9), 10) + [(5.6, 0.02), (-5.0, 0.02)], col, OL, 0.03)
        cv.poly(bez((-5.3, -0.4), (-4.6, 0.02), (-1.0, 0.02), (3.0, 0.02), 12) + [(3.0, -0.5), (-4.8, -0.9)],
                (236, 240, 248), None, 0)
        for j in range(5):
            cv.line([(-4.4 + j * 0.9, -0.15), (-4.0 + j * 1.2, -0.75)], (200, 210, 226), 0.03)
        # tail fluke
        wav = math.sin(t * 1.2) * 0.15
        cv.push(); cv.tr(5.4, -1.0); cv.rot(-0.5 + wav)
        cv.poly([(0, 0), (0.4, -1.4), (1.6, -1.8), (0.9, -0.9), (1.9, -0.6), (0.6, -0.15)], shade(col, 0.95), OL, 0.025)
        cv.pop()
        # face
        wk = _win(t, e.get('wink'))
        blink = ((t * 0.37) % 3.0) < 0.12
        if wk or blink:
            cv.line(ell_pts(-4.2, -1.5, 0.32, 0.12, 0, 10, 0.2, math.pi - 0.2), OL, 0.07)
        else:
            cv.circ(-4.2, -1.5, 0.34, (255, 255, 255), OL, 0.03, 18)
            cv.circ(-4.1, -1.48, 0.18, (26, 22, 30), None, 0, 14)
            cv.circ(-4.17, -1.56, 0.06, (255, 255, 255), None, 0, 8)
        cv.line(qbez((-5.3, -0.75), (-4.6, -0.35), (-3.6, -0.7), 10), OL, 0.06)
        cv.ell(-3.7, -1.0, 0.25, 0.12, (250, 160, 180), None, 0)
        # blowhole bubbles
        for k in range(4):
            u = (t * 0.5 + k / 4) % 1.0
            cv.circ(-2.6 + math.sin(u * 5 + k) * 0.2, top - 0.3 - u * 2.5, 0.08 + 0.1 * u, None, (230, 246, 255), 0.02, 10)
        if e.get('lights'):
            for k in range(13):
                x = -2.9 + k * 0.48
                c = PALETTE[k % 6]
                tw = 0.7 + 0.3 * math.sin(t * 4 + k)
                cv.circ(x, top + 0.05, 0.07, shade(c, tw), OL, 0.008, 8)
        cv.pop()
    return [('stand', e['D'] + 0.3, body)]


# ============================================================ items
REEF_ITEMS = ['chest', 'mic', 'show_flyer', 'old_boot', 'shark_fin']


def draw_reef_item(cv, kind, var=0):
    if kind == 'chest':
        wood = (150, 96, 56)
        cv.poly([(-0.42, 0.0), (0.42, 0.0), (0.42, -0.34), (-0.42, -0.34)], wood, OL, 0.014)
        for x in (-0.3, 0.3):
            cv.line([(x, 0.0), (x, -0.34)], (220, 180, 70), 0.04)
        if var == 1:
            cv.poly([(-0.42, -0.34), (0.42, -0.34), (0.38, -0.72), (-0.38, -0.72)], shade(wood, 0.85), OL, 0.014)
            cv.poly([(-0.36, -0.34), (0.36, -0.34), (0.3, -0.42), (-0.3, -0.42)], (40, 26, 20), None, 0)
            cv.push(); cv.tr(0.02, -0.34); cv.sc(0.8); draw_reef_item(cv, 'old_boot'); cv.pop()
        else:
            cv.poly(ell_pts(0, -0.34, 0.42, 0.2, 0, 14, math.pi, 2 * math.pi), shade(wood, 0.9), OL, 0.014)
            cv.poly([(-0.06, -0.38), (0.06, -0.38), (0.06, -0.26), (-0.06, -0.26)], (220, 180, 70), OL, 0.008)
    elif kind == 'old_boot':
        c = (110, 76, 50)
        cv.poly([(-0.1, 0.0), (0.26, 0.0), (0.26, -0.08), (0.08, -0.14), (0.06, -0.42), (-0.12, -0.42)], c, OL, 0.012)
        cv.line([(-0.1, -0.2), (0.05, -0.2)], shade(c, 0.7), 0.015)
        cv.line([(0.12, -0.02), (0.14, -0.06)], (90, 150, 70), 0.02)
    elif kind == 'shark_fin':
        # a lonely shark fin cutting through the water surface (the classic scary shot)
        cv.poly([(-0.35, 0.0), (0.05, -0.9), (0.3, 0.0)], (100, 132, 170), OL, 0.02)
        cv.line([(-0.6, 0.02), (0.55, 0.02)], (220, 240, 252), 0.03)
        cv.line(ell_pts(0.6, 0.04, 0.25, 0.04, 0, 10, 0, math.pi), (220, 240, 252), 0.02)
    elif kind == 'mic':
        cv.line([(0, 0), (0, -0.25)], (200, 200, 210), 0.03)
        cv.poly(ell_pts(0, -0.32, 0.09, 0.1, 0, 12), (250, 210, 220), OL, 0.01)
        for j in range(3):
            cv.line([(-0.07 + j * 0.07, -0.4), (-0.05 + j * 0.05, -0.24)], (220, 160, 180), 0.012)
    elif kind == 'show_flyer':
        cv.poly([(-0.32, 0.0), (0.32, 0.0), (0.32, -0.5), (-0.32, -0.5)], (24, 44, 96), OL, 0.012)
        cv.circ(0.15, -0.38, 0.05, (250, 248, 220), None, 0, 10)
        for i in range(12):
            a = i / 12 * 2 * math.pi
            x = 16 * math.sin(a) ** 3 / 17 * 0.14
            y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 17 * 0.14
            cv.circ(-0.08 + x, -0.22 + y, 0.015, PALETTE[i % 6], None, 0, 6)
        cv.text(0, -0.06, 'SHOAL SHOW', 0.05, (255, 220, 90))
    else:
        cv.circ(0, -0.03, 0.06, (200, 200, 200), OL, 0.012)
