"""Reef kit cast (EP022 'The Shark Who Hummed Dun-Dun'): upright cartoon sea animals that walk on two little legs.
  fish      - round upright fish body, face on the front, dorsal fin on top, tail fin at the hip, fin-arms
              (stripes=True + orange = clownfish Finn)
  shark     - tall torpedo body, big dorsal fin on the head, gill slits, white belly, friendly toothy grin, crescent tail
  seahorse  - floats (no legs): crested head with a tube snout, ridged belly, curled tail; glasses=True
  starfish  - 5-point star: the two lower points are the legs, the side points the arms, face in the middle
Imported lazily from characters.draw_char."""
import math
from .canvas import *
from .characters import eyes, brows, mouth, draw_prop

REEF_KINDS = ('fish', 'shark', 'seahorse', 'starfish')


def _hand(cv, p, side, h, s, k=1.0):
    item = p['hold'].get(side) if p.get('hold') else None
    if item:
        draw_prop(cv, item, h[0] + s * 0.03, h[1] - 0.03, -s * 0.3, k)


def _arms(cv, sp, p, sx, shY, col, w, fin=True):
    """two fin-arms from (+-sx, shY) following the gesture angles; returns the hand points"""
    hands = {}
    for s, key in ((-1, 'armL'), (1, 'armR')):
        a1, a2 = p[key]
        al = sp['arm']
        x0 = s * sx
        e = (x0 + s * math.sin(a1) * al * 0.55, shY + math.cos(a1) * al * 0.55)
        h = (e[0] + s * math.sin(a1 + a2) * al * 0.5, e[1] + math.cos(a1 + a2) * al * 0.5)
        cv.limb([(x0, shY), e, h], col, w, OL, 0.016)
        if fin:
            ang = math.atan2(h[1] - e[1], h[0] - e[0])
            cv.push(); cv.tr(h[0], h[1]); cv.rot(ang)
            cv.poly([(0, -w * 0.9), (w * 2.2, -w * 1.3), (w * 1.6, 0), (w * 2.2, w * 1.3), (0, w * 0.9)], shade(col, 0.92), OL, 0.012)
            cv.pop()
        _hand(cv, p, 'L' if s < 0 else 'R', h, s)
        hands[s] = h
    return hands


def _legs(cv, sp, p, sep, col, foot):
    leg = sp['leg']
    w = sp['limb']
    ph = p['walk']
    wa = p['wamt']
    lift = p.get('liftfeet', 0.0)
    for s in (-1, 1):
        sw = math.sin(ph + (0 if s < 0 else math.pi)) * 0.12 * wa
        up = max(0.0, -math.cos(ph + (0 if s < 0 else math.pi))) * 0.08 * wa
        fx = s * sep + sw
        fy = -up - lift * leg * 0.5
        cv.limb([(s * sep * 0.8, -leg - 0.02), (fx, fy)], col, w, OL, 0.014)
        cv.ell(fx + s * w * 0.4, fy - w * 0.15, w * 1.15, w * 0.6, foot, OL, 0.012)


def _tail_fin(cv, x, y, s, size, col, wag):
    """forked fish tail fin pointing to side s"""
    cv.push(); cv.tr(x, y); cv.rot(s * (0.5 + wag))
    cv.poly([(0, 0), (s * size * 0.9, -size * 0.75), (s * size * 0.65, 0), (s * size * 0.9, size * 0.75)], col, OL, 0.014)
    cv.pop()


def draw_fish(cv, sp, p):
    t = p['t']
    tu = p['turn']
    back = p['back'] > 0.5
    col = sp['fur']
    H = sp['H']
    leg = sp['leg']
    ry = (H - leg) * 0.5
    rx = ry * sp.get('wide', 1.08)
    cy = -leg - ry
    wag = math.sin(t * 5 + H) * 0.18
    side = -1 if tu > 0.1 else 1
    stripes = sp.get('stripes')
    edge = (30, 24, 24)
    # tail fin at the hip (behind)
    _tail_fin(cv, side * rx * 0.75, cy + ry * 0.55, side, ry * 0.75, col, wag)
    if stripes:
        cv.line([(side * rx * 0.75 + side * ry * 0.45, cy + ry * 0.55 - ry * 0.45), (side * rx * 0.75 + side * ry * 0.62, cy + ry * 0.55)],
                (255, 255, 255), 0.03)
    _legs(cv, sp, p, rx * 0.35, sp['legcol'], sp['foot'])
    # dorsal fin on top
    fin = [(-rx * 0.45, cy - ry * 0.8), (-rx * 0.15, cy - ry * 1.35 - wag * 0.1), (rx * 0.3, cy - ry * 1.28), (rx * 0.5, cy - ry * 0.78)]
    cv.poly(fin, shade(col, 0.95), OL, 0.016)
    if stripes:
        cv.line(fin[1:3], edge, 0.025)
    # body
    cv.ell(0, cy, rx, ry, col, OL, 0.024)
    if not back and sp.get('belly'):
        cv.ell(tu * rx * 0.1, cy + ry * 0.38, rx * 0.62, ry * 0.45, sp['belly'], None, 0)
    if stripes:
        # clownfish: two white bands with black edges across the body
        for (yy, hw) in ((cy + ry * 0.12, ry * 0.12), (cy + ry * 0.62, ry * 0.1)):
            k = math.sqrt(max(0.0, 1 - ((yy - cy) / ry) ** 2))
            xw = rx * k * 0.98
            pts = [(-xw, yy - hw), (xw, yy - hw), (xw * 0.98, yy + hw), (-xw * 0.98, yy + hw)]
            cv.poly(pts, edge, None, 0)
            cv.poly([(x * 0.99, y + (0.022 if y > yy else -0.022)) for (x, y) in pts], (255, 255, 255), None, 0)
        cv.line(ell_pts(0, cy, rx, ry, 0, 36), OL, 0.024)
    if sp.get('spots'):
        for (ox, oy) in ((-0.5, -0.2), (0.55, -0.3), (-0.3, 0.5), (0.45, 0.45)):
            cv.circ(ox * rx, cy + oy * ry, ry * 0.09, shade(col, 0.8), None, 0, 8)
    # fin-arms
    _arms(cv, sp, p, rx * 0.9, cy + ry * 0.15, col, sp['limb'] * 0.9)
    if back:
        return
    fx = tu * rx * 0.3
    ey = cy - ry * 0.32
    R = ry
    eyes(cv, sp, p, fx, ey, R * 0.4, R * 0.31, R * 0.37)
    brows(cv, sp, p, fx, ey - R * 0.5, R * 0.4, R * 0.19)
    for s_ in (-1, 1):
        cv.ell(fx + s_ * R * 0.68, ey + R * 0.32, R * 0.14, R * 0.08, (250, 150, 160), None, 0)
    mouth(cv, p, fx, cy + R * (-0.02 if stripes else 0.02), R * 0.26)


def draw_shark(cv, sp, p):
    t = p['t']
    tu = p['turn']
    back = p['back'] > 0.5
    col = sp['fur']
    belly = sp['belly']
    H = sp['H']
    leg = sp['leg']
    ry = (H - leg) * 0.5
    rx = sp['bw'] * 0.62
    cy = -leg - ry
    wag = math.sin(t * 3.4) * 0.15
    side = -1 if tu > 0.1 else 1
    # crescent tail behind the hip
    cv.push(); cv.tr(side * rx * 0.7, cy + ry * 0.7); cv.rot(side * (0.35 + wag))
    cv.poly([(0, 0), (side * 0.7, -0.75), (side * 0.48, -0.05), (side * 0.6, 0.45)], shade(col, 0.92), OL, 0.018)
    cv.pop()
    _legs(cv, sp, p, rx * 0.38, sp['legcol'], sp['foot'])
    # torpedo body (rounded snout on top)
    body = ell_pts(0, cy + ry * 0.08, rx, ry * 0.95, 0, 40, math.pi * 0.0, math.pi) + \
        bez((-rx, cy + ry * 0.08), (-rx * 1.0, cy - ry * 0.7), (-rx * 0.45, cy - ry * 1.05), (0, cy - ry * 1.05), 10) + \
        bez((0, cy - ry * 1.05), (rx * 0.45, cy - ry * 1.05), (rx * 1.0, cy - ry * 0.7), (rx, cy + ry * 0.08), 10)
    # dorsal fin on top of the head
    cv.poly([(-rx * 0.35, cy - ry * 0.9), (-rx * 0.05 + wag * 0.05, cy - ry * 1.55), (rx * 0.45, cy - ry * 0.85)], shade(col, 0.93), OL, 0.02)
    cv.poly(body, col, OL, 0.026)
    if not back:
        cv.poly(ell_pts(tu * rx * 0.08, cy + ry * 0.35, rx * 0.7, ry * 0.6, 0, 30), belly, None, 0)
        # gill slits
        for s_ in (-1, 1):
            for j in range(3):
                gx = s_ * rx * (0.72 - j * 0.09) + tu * rx * 0.1
                cv.line([(gx, cy - ry * 0.12 + j * 0.02), (gx - s_ * 0.02, cy + ry * 0.1 + j * 0.02)], shade(col, 0.7), 0.025)
    _arms(cv, sp, p, rx * 0.92, cy + ry * 0.2, col, sp['limb'] * 0.95)
    if back:
        return
    fx = tu * rx * 0.3
    R = ry * 0.7
    ey = cy - ry * 0.48
    eyes(cv, sp, p, fx, ey, R * 0.42, R * 0.24, R * 0.3)
    brows(cv, sp, p, fx, ey - R * 0.38, R * 0.42, R * 0.17)
    # nose dots
    cv.circ(fx - R * 0.12, ey + R * 0.3, R * 0.035, OL, None, 0, 6)
    cv.circ(fx + R * 0.12, ey + R * 0.3, R * 0.035, OL, None, 0, 6)
    m = p['mouth']
    my = cy - ry * 0.05
    w = R * 0.62
    if m in ('grin', 'laugh', 'smile', 'wow', 'o'):
        # big friendly shark smile with a row of little triangle teeth
        h = w * (0.55 if m == 'smile' else 0.8 if m != 'laugh' else 1.0)
        if m in ('wow', 'o'):
            cv.ell(fx, my + h * 0.4, w * 0.45, h * 0.6, (110, 40, 50), OL, 0.016)
        else:
            pts = qbez((fx - w, my - w * 0.1), (fx, my + h * 1.5), (fx + w, my - w * 0.1), 14)
            cv.poly(pts, (110, 40, 50), OL, 0.016)
            n = 7
            for j in range(n):
                x0 = fx - w * 0.85 + j * (1.7 * w / n)
                cv.poly([(x0, my - w * 0.04), (x0 + 1.7 * w / n, my - w * 0.04), (x0 + 0.85 * w / n, my + w * 0.16)], (255, 255, 255), None, 0)
            cv.ell(fx, my + h * 0.65, w * 0.38, h * 0.2, (230, 110, 120), None, 0)
    else:
        mouth(cv, p, fx, my, w * 0.75)


def draw_seahorse(cv, sp, p):
    """floats (no legs): bobbing curled seahorse"""
    t = p['t']
    tu = p['turn']
    back = p['back'] > 0.5
    col = sp['fur']
    H = sp['H']
    bob = math.sin(t * 2.2 + H) * 0.04
    s = 1 if tu >= 0 else -1
    R = H * 0.2
    hy = -H + R * 1.1 + bob
    by = hy + R * 1.95
    # curled tail
    pts = bez((0, by + R * 1.0), (R * 0.2, by + R * 2.4), (-s * R * 1.2, by + R * 2.6), (-s * R * 0.8, by + R * 1.9), 16)
    cv.limb(pts, col, R * 0.42, OL, 0.016)
    cv.line(ell_pts(-s * R * 0.55, by + R * 2.05, R * 0.3, R * 0.25, 0, 14), shade(col, 0.8), R * 0.14)
    # body
    cv.ell(0, by, R * 0.9, R * 1.25, col, OL, 0.022)
    if not back:
        cv.ell(s * R * 0.2, by + R * 0.1, R * 0.5, R * 0.95, sp['belly'], None, 0)
        for j in range(5):
            yy = by - R * 0.7 + j * R * 0.35
            cv.line([(s * R * 0.2 - R * 0.42, yy), (s * R * 0.2 + R * 0.42, yy)], shade(sp['belly'], 0.85), 0.018)
    # back fin
    cv.poly([(-s * R * 0.85, by - R * 0.3), (-s * R * 1.5, by - R * 0.05 + math.sin(t * 9) * 0.03), (-s * R * 0.9, by + R * 0.4)],
            shade(col, 1.1), OL, 0.012)
    _arms(cv, sp, p, R * 0.75, by - R * 0.2, col, sp['limb'] * 0.8, fin=False)
    # head + crest + snout
    for j in range(4):
        a = -math.pi / 2 - s * (0.5 - j * 0.32)
        cv.poly([(math.cos(a - 0.2) * R * 0.9, hy + math.sin(a - 0.2) * R * 0.9), (math.cos(a) * R * 1.45, hy + math.sin(a) * R * 1.45),
                 (math.cos(a + 0.2) * R * 0.9, hy + math.sin(a + 0.2) * R * 0.9)], shade(col, 0.9), OL, 0.012)
    sn0 = (s * R * 0.6, hy + R * 0.25)
    sn1 = (s * R * 1.75, hy + R * 0.45)
    cv.limb([sn0, sn1], col, R * 0.42, OL, 0.016)
    cv.ell(sn1[0], sn1[1], R * 0.18, R * 0.24, shade(col, 0.85), OL, 0.012)
    cv.circ(0, hy, R, col, OL, 0.022, 24)
    if back:
        return
    fx = tu * R * 0.2 - s * R * 0.05
    eyes(cv, sp, p, fx, hy - R * 0.05, R * 0.45, R * 0.3, R * 0.36)
    brows(cv, sp, p, fx, hy - R * 0.55, R * 0.45, R * 0.2)
    if sp.get('glasses'):
        for s_ in (-1, 1):
            ex = fx + s_ * R * 0.45 * (1 - 0.35 * abs(tu)) + tu * R * 0.27
            cv.circ(ex, hy - R * 0.05, R * 0.4, None, (60, 40, 50), R * 0.08, 16)
        cv.line([(fx - R * 0.08, hy - R * 0.08), (fx + R * 0.08, hy - R * 0.08)], (60, 40, 50), R * 0.08)
    cv.ell(fx + s * R * 0.45, hy + R * 0.42, R * 0.15, R * 0.09, (250, 150, 170), None, 0)
    mouth(cv, p, sn1[0] - s * R * 0.25, hy + R * 0.62, R * 0.22)


def draw_starfish(cv, sp, p):
    t = p['t']
    tu = p['turn']
    back = p['back'] > 0.5
    col = sp['fur']
    H = sp['H']
    R = H * 0.46
    cy = -H * 0.52
    ph = p['walk']
    wa = p['wamt']
    lift = p.get('liftfeet', 0.0)
    w = R * 0.42

    def limb(tip, width):
        dx, dy = tip[0], tip[1] - cy
        L = math.hypot(dx, dy) + 1e-6
        nx, ny = -dy / L, dx / L
        pts = [(nx * width, cy + ny * width), tip, (-nx * width, cy - ny * width)]
        cv.poly(pts, col, OL, 0.018)

    # legs = lower points
    for s in (-1, 1):
        sw = math.sin(ph + (0 if s < 0 else math.pi)) * 0.1 * wa
        tip = (s * R * 0.62 + sw, -lift * 0.15)
        limb(tip, w)
    # top point (wobbles)
    limb((math.sin(t * 2.5) * 0.04, cy - R * 1.05), w)
    # arm points follow the gestures
    hands = {}
    for s, key in ((-1, 'armL'), (1, 'armR')):
        a1, a2 = p[key]
        ang = clamp(a1 + a2 * 0.5, 0.0, 3.1) + 0.9 * (1 - clamp(a1 / 2.6))
        tip = (s * math.sin(ang) * R * 1.05, cy + math.cos(ang) * R * 0.95)
        limb(tip, w)
        _hand(cv, p, 'L' if s < 0 else 'R', tip, s, 0.85)
        hands[s] = tip
    cv.circ(0, cy, R * 0.55, col, None, 0, 24)
    for (ox, oy) in ((-0.3, -0.5), (0.3, -0.45), (-0.55, 0.15), (0.55, 0.1), (0.0, 0.5), (0.0, -0.95), (-0.9, -0.2), (0.9, -0.25)):
        cv.circ(ox * R, cy + oy * R, R * 0.06, shade(col, 1.2), None, 0, 8)
    if sp.get('bow'):
        bw = sp['bow']
        by = cy - R * 0.95
        for s_ in (-1, 1):
            cv.poly([(0, by), (s_ * R * 0.32, by - R * 0.18), (s_ * R * 0.32, by + R * 0.16)], bw, OL, 0.012)
        cv.circ(0, by, R * 0.08, shade(bw, 0.8), OL, 0.01, 10)
    if back:
        return
    fx = tu * R * 0.2
    eyes(cv, sp, p, fx, cy - R * 0.12, R * 0.27, R * 0.2, R * 0.25)
    brows(cv, sp, p, fx, cy - R * 0.45, R * 0.27, R * 0.14)
    for s_ in (-1, 1):
        cv.ell(fx + s_ * R * 0.42, cy + R * 0.17, R * 0.1, R * 0.06, (250, 150, 150), None, 0)
    mouth(cv, p, fx, cy + R * 0.2, R * 0.2)


def draw_reef(cv, sp, p):
    k = sp['kind']
    {'fish': draw_fish, 'shark': draw_shark, 'seahorse': draw_seahorse, 'starfish': draw_starfish}[k](cv, sp, p)
