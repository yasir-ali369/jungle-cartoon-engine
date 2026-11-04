"""Clock Tower kit (EP024 "Don't Look Down!"): high above the city - a window-cleaning gondola hanging on a glass skyscraper
with the whole city far BELOW, a suspension bridge tower with a ladder, the giant clock face at the top of the Clock Tower,
plus a city bus and window-cleaning items. Imported at the end of props.py.

Elements:
  city_below(night=False, sunset=False, cars=True)  the city seen from 50 floors up: covers everything below the horizon with
                                     rooftops, streets with tiny moving cars, a park and the river (use it instead of a ground)
  glass_facade(x0, x1, D, h0, h1, scroll=[(t0, t1, v)], clean=[(t0, t1, col, row)], dirty=True)
                                     the glass wall of the skyscraper (panels 2.4 x 2.8 m); scroll moves the panels UP at v m/s
                                     (gondola going down); clean wipes the smudge off panel (col, row) between t0 and t1
  gondola(x, D, w, sway=[(t0, t1, amp)], ropes=True)   window-cleaning platform: floor at h=0, rail 1.1 m; riders at D..D+0.5
  bridge_tower(x, D, h, sponge=(t0, t1))   steel tower of the suspension bridge with a ladder (climb it at x, D-0.3) and the
                                     cables going off to the far side; sponge = the yellow sponge stuck on the top beam
  clock_face(x, D, R, hands=[(t, minutes)], dirty=(t0, t1))   the giant clock at the top of the Clock Tower: stone wall,
                                     glass face, Roman numerals, hour + minute hand (minutes after 11:00; 60 = 12:00);
                                     dirty fades away between t0 and t1. clock_hand_tip(e, t) -> world point of the minute hand tip
  tower_ledge(x0, x1, D)            stone ledge at the top of the tower (floor at h=0, front lip drawn in front)
  confetti_rain(x0, x1, D, on=[(t0, t1)])   colourful confetti falling
Items: squeegee, sponge, city_bus (var 0 right / 10 left), parade_flyer, scarf_red, soap_bubble, wet_sign
"""
import math, random
from .canvas import *
from .world import proj, frame, LEAF, H0, CAM
from .props import element, ground_poly, glow_at, _win, _grow
from . import items as IT

SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'


# =============================================================== the city far below
@element('city_below')
def el_city_below(e, t):
    """the city seen from very high up - drawn over the ground (decal), from the horizon down"""
    rng = random.Random(e['seed'])
    sun = e.get('sunset', False)
    night = e.get('night', False)
    rows = []
    y = H0 + 6
    k = 0
    while y < 1400:
        hgt = 10 + k * 4.5
        blocks = []
        x = -1600 + rng.uniform(0, 60)
        while x < 2900:
            w = rng.uniform(30, 70) * (1 + k * 0.25)
            blocks.append((x, w, rng.random(), rng.random()))
            x += w + rng.uniform(4, 10) * (1 + k * 0.2)
        rows.append((y, hgt, blocks, k))
        y += hgt + 6 + k * 3
        k += 1

    def fn(cv, g):
        base = (120, 132, 140) if not sun else (170, 140, 130)
        if night:
            base = (40, 44, 66)
        cv.poly([(-3000, H0 - 1), (4300, H0 - 1), (4300, 3000), (-3000, 3000)], base, None, 0)
        # haze near the horizon
        for i in range(6):
            cv.poly([(-3000, H0 + i * 4), (4300, H0 + i * 4), (4300, H0 + i * 4 + 5), (-3000, H0 + i * 4 + 5)],
                    mix((200, 214, 226) if not night else (70, 70, 100), base, i / 6), None, 0)
        for (y, hgt, blocks, k) in rows:
            # street under the row + moving cars
            cv.poly([(-3000, y + hgt), (4300, y + hgt), (4300, y + hgt + 6 + k * 3), (-3000, y + hgt + 6 + k * 3)],
                    (90, 94, 100) if not night else (30, 32, 44), None, 0)
            if e.get('cars', True):
                for c in range(14):
                    sp = (30 + c * 7) * (1 if (c + k) % 2 else -1)
                    cx = (c * 211 + t * sp) % 4400 - 1600
                    col = [(230, 70, 60), (250, 200, 50), (80, 150, 230), (250, 250, 250), (90, 200, 120)][c % 5]
                    if night:
                        col = (255, 230, 150)
                    ww = 3 + k * 0.8
                    cv.poly([(cx, y + hgt + 1.5), (cx + ww * 2, y + hgt + 1.5), (cx + ww * 2, y + hgt + 1.5 + ww),
                             (cx, y + hgt + 1.5 + ww)], col, None, 0)
            for (x, w, r1, r2) in blocks:
                if r1 < 0.12:
                    # little park
                    cv.poly([(x, y), (x + w, y), (x + w, y + hgt), (x, y + hgt)], (110, 170, 90) if not night else (40, 70, 50), None, 0)
                    for q in range(3):
                        cv.circ(x + w * (0.2 + 0.3 * q), y + hgt * 0.5, hgt * 0.3, (70, 140, 70) if not night else (30, 60, 40), None, 0, 8)
                    continue
                roof = [(214, 200, 180), (190, 180, 170), (220, 150, 120), (170, 180, 196), (236, 220, 196)][int(r2 * 5)]
                if sun:
                    roof = mix(roof, (250, 170, 120), 0.2)
                if night:
                    roof = shade(roof, 0.35)
                cv.poly([(x, y), (x + w, y), (x + w, y + hgt), (x, y + hgt)], roof, None, 0)
                cv.poly([(x, y + hgt * 0.75), (x + w, y + hgt * 0.75), (x + w, y + hgt), (x, y + hgt)], shade(roof, 0.78), None, 0)
                if r2 > 0.6:
                    cv.poly([(x + w * 0.2, y + hgt * 0.2), (x + w * 0.4, y + hgt * 0.2), (x + w * 0.4, y + hgt * 0.5), (x + w * 0.2, y + hgt * 0.5)],
                            shade(roof, 0.6), None, 0)
                if night and r1 > 0.5:
                    glow_at(cv, g, x + w * 0.5, y + hgt * 0.5, w * 0.3, (255, 210, 120))
    return [('decal', 0.0, fn)]


# =============================================================== the skyscraper
@element('glass_facade')
def el_glass_facade(e, t):
    """glass wall of the skyscraper: panels 2.4 x 2.8 with metal frames, sky reflections and smudges (cleanable)"""
    x0, x1, D = e.get('x0', -40.0), e.get('x1', 0.0), e['D']
    h0, h1 = e.get('h0', -40.0), e.get('h1', 30.0)
    PW, PH = 2.4, 2.8
    off = 0.0
    for (a, b, v) in e.get('scroll', ()):
        if t > a:
            off += (min(t, b) - a) * v
    clean = {}
    for (a, b, c, r) in e.get('clean', ()):
        clean[(c, r)] = (a, b)
    sun = e.get('sunset', False)

    def fn(cv, g):
        frame(cv, 0.0, D)
        glass = (150, 196, 226) if not sun else (230, 170, 150)
        frm = (200, 206, 214)
        top = -h1
        bot = -h0
        cv.poly([(x0, top), (x1, top), (x1, bot), (x0, bot)], glass, None, 0)
        # diagonal reflections
        for k in range(-6, 16):
            xx = x0 + k * 5.0 + (off * 0.3) % 5.0
            cv.poly([(xx, top), (xx + 1.2, top), (xx + 1.2 - (bot - top) * 0.35, bot), (xx - (bot - top) * 0.35, bot)],
                    mix(glass, (255, 255, 255), 0.25), None, 0)
        oy = off % PH
        r0 = int(math.floor((-h1 + oy) / PH)) - 1
        r1_ = int(math.ceil((-h0 + oy) / PH)) + 1
        c0 = int(math.floor(x0 / PW))
        c1 = int(math.ceil(x1 / PW))
        roff = int(off // PH)
        for r in range(r0, r1_):
            yy = r * PH - oy
            for c in range(c0, c1):
                xx = c * PW
                a = max(x0, xx)
                b = min(x1, xx + PW)
                if a >= b or yy + PH < top or yy > bot:
                    continue
                if e.get('dirty', True):
                    key = (c, r + roff)
                    w = clean.get(key)
                    amt = 1.0
                    if w:
                        amt = 1.0 - _grow(t, w)
                    if amt > 0.02 and ((c * 7 + (r + roff) * 13) % 3 != 0 or w):
                        dc = mix(glass, (150, 130, 100), 0.45 * amt)
                        cv.ell(a + (b - a) * 0.5, yy + PH * 0.55, (b - a) * 0.32, PH * 0.22, dc, None, 0)
                        cv.ell(a + (b - a) * 0.35, yy + PH * 0.35, (b - a) * 0.15, PH * 0.1, dc, None, 0)
                    if w and w[0] <= t < w[1] + 0.8:
                        sp_ = ((t - w[0]) * 3) % 1.0
                        cv.circ(a + (b - a) * 0.75, yy + PH * 0.25, 0.12 * (1 - sp_), (255, 255, 255), None, 0, 8)
        # frames
        for c in range(c0, c1 + 1):
            xx = c * PW
            if x0 <= xx <= x1:
                cv.line([(xx, top), (xx, bot)], frm, 0.14)
        for r in range(r0, r1_ + 1):
            yy = r * PH - oy
            if top <= yy <= bot:
                cv.line([(x0, yy), (x1, yy)], frm, 0.12)
        cv.line([(x1, top), (x1, bot)], shade(frm, 0.75), 0.3)
        cv.pop()
    return [('stand', D, fn)]


@element('gondola')
def el_gondola(e, t):
    """window-cleaning platform hanging on two ropes: floor at h=0, rails 1.1 m; riders stand at D .. D+0.5"""
    w = e.get('w', 5.0)
    sw = _win(t, e.get('sway'))
    amp = sw[2] if sw else 0.0

    def ang():
        return math.sin(t * 5.0) * 0.04 * amp

    def back(cv, g):
        frame(cv, e['x'], e['D'] + 0.6)
        cv.rot(ang())
        cv.poly([(-w / 2, 0.0), (w / 2, 0.0), (w / 2, -1.1), (-w / 2, -1.1)], None, (90, 96, 110), 0.05)
        if e.get('ropes', True):
            for s in (-1, 1):
                cv.line([(s * (w / 2 - 0.2), -1.1), (s * (w / 2 - 0.3), -40.0)], (60, 60, 70), 0.06)
        cv.pop()

    def front(cv, g):
        frame(cv, e['x'], e['D'] - 0.05)
        cv.rot(ang())
        c = (250, 190, 40)
        cv.poly([(-w / 2 - 0.1, -0.05), (w / 2 + 0.1, -0.05), (w / 2 + 0.1, 0.35), (-w / 2 - 0.1, 0.35)], (120, 126, 140), OL, 0.03)
        for k in range(9):
            xx = -w / 2 + k * w / 8
            cv.line([(xx, -1.1), (xx, 0.0)], c, 0.06)
        cv.line([(-w / 2, -1.1), (w / 2, -1.1)], c, 0.1)
        cv.line([(-w / 2, -0.55), (w / 2, -0.55)], c, 0.07)
        cv.poly([(-w * 0.25, 0.05), (w * 0.25, 0.05), (w * 0.25, 0.3), (-w * 0.25, 0.3)], (250, 250, 250), None, 0)
        cv.text(0, 0.17, 'SKY CLEAN', 0.2, (40, 90, 180), SANS)
        cv.pop()
    return [('stand', e['D'] + 0.6, back), ('stand', e['D'] - 0.05, front)]


# =============================================================== suspension bridge
@element('bridge_tower')
def el_bridge_tower(e, t):
    """red steel tower of the suspension bridge on the river bank: two legs, cross beams, a ladder in the middle
    (climb at x, D-0.3 up to h), the main cables going off to the far side. sponge=(t0, t1): yellow sponge on the top beam."""
    h = e.get('h', 9.0)
    red = (210, 64, 50)

    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        for s in (-1, 1):
            cv.poly([(s * 1.6 - 0.25, 0.0), (s * 1.6 + 0.25, 0.0), (s * 1.4 + 0.2, -h - 1.2), (s * 1.4 - 0.2, -h - 1.2)], red, OL, 0.04)
        for yb in (h * 0.45, h, h + 0.9):
            cv.poly([(-1.5, -yb), (1.5, -yb), (1.5, -yb + 0.35), (-1.5, -yb + 0.35)], shade(red, 0.9), OL, 0.03)
        # ladder
        for s in (-0.3, 0.3):
            cv.line([(s, 0.0), (s, -h)], (200, 200, 210), 0.05)
        for k in range(int(h / 0.4)):
            cv.line([(-0.3, -k * 0.4 - 0.2), (0.3, -k * 0.4 - 0.2)], (200, 200, 210), 0.04)
        # main cables off to the right, down and far away
        for s in (-1, 1):
            cv.line(qbez((s * 1.4, -h - 1.0), (12.0, -h * 0.2), (30.0, -h * 0.9), 20), (180, 60, 50), 0.12)
            for k in range(1, 12):
                xx = k * 2.5
                cy = -h - 1.0 + (h * 0.8) * math.sin(min(1.0, xx / 18.0) * math.pi / 2)
                cv.line([(xx + s * 0.1, cy), (xx + s * 0.1, -1.2)], (150, 60, 50), 0.03)
        sp = e.get('sponge')
        if sp and sp[0] <= t < sp[1]:
            cv.push(); cv.tr(0.9, -h - 0.2); cv.sc(2.4); draw_tower_item(cv, 'sponge'); cv.pop()
        cv.pop()
    return [('stand', e['D'], fn)]


@element('bridge_deck')
def el_bridge_deck(e, t):
    """the long bridge deck far behind (decor) with tiny cars"""
    def fn(cv, g):
        D = e.get('D', 26.0)
        a, b = proj(-80, D, 3.0), proj(80, D, 3.0)
        s = proj(0, D)[2]
        cv.poly([(a[0], a[1]), (b[0], b[1]), (b[0], b[1] + s * 0.8), (a[0], a[1] + s * 0.8)], (150, 60, 50), OL, 1.0)
        for k in range(10):
            cx = (k * 160 + t * 60) % 2400 - 600
            cv.poly([(cx, a[1] - s * 0.5), (cx + s * 1.6, a[1] - s * 0.5), (cx + s * 1.6, a[1]), (cx, a[1])],
                    [(230, 70, 60), (250, 200, 50), (80, 150, 230)][k % 3], None, 0)
    return [('stand', e.get('D', 26.0), fn)]


# =============================================================== the Clock Tower
def _minutes(e, t):
    ks = e.get('hands') or [(0.0, 0.0)]
    if t <= ks[0][0]:
        return ks[0][1]
    for (a, ma), (b, mb) in zip(ks, ks[1:]):
        if a <= t < b:
            return lerp(ma, mb, (t - a) / max(1e-6, b - a))
    return ks[-1][1]


def clock_hand_tip(e, t, frac=0.92):
    """world (x, D, h) of the minute hand tip at time t"""
    m = _minutes(e, t)
    a = (m / 60.0) * 2 * math.pi
    R = e.get('R', 4.4)
    cx, ch = e['x'], e.get('ch', 5.6)
    return (cx + math.sin(a) * R * frac, e['D'] - 0.2, ch + math.cos(a) * R * frac)


@element('clock_face')
def el_clock_face(e, t):
    R = e.get('R', 4.4)
    ch = e.get('ch', 5.6)
    stone = (214, 196, 166)
    if e.get('sunset'):
        stone = mix(stone, (240, 170, 120), 0.25)
    dt = e.get('dirty')

    def fn(cv, g):
        frame(cv, e['x'], e['D'] + 0.3)
        # stone wall
        cv.poly([(-R - 3.0, 0.6), (R + 3.0, 0.6), (R + 3.0, -ch - R - 3.0), (-R - 3.0, -ch - R - 3.0)], stone, OL, 0.06)
        rng = random.Random(e['seed'])
        for k in range(60):
            bx, by = rng.uniform(-R - 2.8, R + 2.6), rng.uniform(-ch - R - 2.8, 0.3)
            if math.hypot(bx, by + ch) > R + 0.5:
                cv.poly([(bx, by), (bx + 1.0, by), (bx + 1.0, by + 0.45), (bx, by + 0.45)], shade(stone, 0.92), None, 0)
        cv.circ(0, -ch, R + 0.45, (190, 150, 60), OL, 0.06, 60)
        cv.circ(0, -ch, R, (252, 248, 232), OL, 0.04, 60)
        if dt:
            amt = 1.0 - _grow(t, dt)
            if amt > 0.02:
                for (dx, dy, rr) in ((-1.6, -1.2, 1.5), (1.4, 0.8, 1.7), (0.4, -2.2, 1.1), (-1.2, 1.9, 1.2)):
                    cv.circ(dx, -ch + dy, rr, mix((252, 248, 232), (150, 130, 100), 0.5 * amt), None, 0, 24)
        nums = ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']
        for k in range(12):
            a = k / 12 * 2 * math.pi
            cv.text(math.sin(a) * R * 0.8, -ch - math.cos(a) * R * 0.8 + 0.1, nums[k], 0.55, (60, 40, 30), SERIF)
        for k in range(60):
            a = k / 60 * 2 * math.pi
            r0 = R * (0.9 if k % 5 else 0.86)
            cv.line([(math.sin(a) * r0, -ch - math.cos(a) * r0), (math.sin(a) * R * 0.95, -ch - math.cos(a) * R * 0.95)], (60, 40, 30), 0.04)
        m = _minutes(e, t)
        ah = ((11 + m / 60.0) / 12.0) * 2 * math.pi
        am = (m / 60.0) * 2 * math.pi
        cv.line([(0, -ch), (math.sin(ah) * R * 0.5, -ch - math.cos(ah) * R * 0.5)], (40, 30, 30), 0.22)
        cv.line([(0, -ch), (math.sin(am) * R * 0.88, -ch - math.cos(am) * R * 0.88)], (40, 30, 30), 0.14)
        cv.circ(0, -ch, 0.3, (190, 150, 60), OL, 0.02, 16)
        # glass shine
        cv.poly([(-R * 0.6, -ch - R * 0.55), (-R * 0.35, -ch - R * 0.75), (R * 0.2, -ch + R * 0.1), (-R * 0.05, -ch + R * 0.3)],
                (255, 255, 255), None, 0) if not dt or _grow(t, dt) > 0.9 else None
        cv.pop()
    return [('stand', e['D'] + 0.3, fn)]


@element('tower_ledge')
def el_tower_ledge(e, t):
    """stone ledge at the top of the Clock Tower: floor at h=0 from D-1 to D+1.2, front lip drawn in front"""
    x0, x1, D = e.get('x0', -20.0), e.get('x1', 20.0), e['D']
    stone = (200, 182, 150)

    def floor(cv, g):
        cv.poly([proj(x0, D - 1.0)[:2], proj(x1, D - 1.0)[:2], proj(x1, D + 1.4)[:2], proj(x0, D + 1.4)[:2]], stone, None, 0)

    def lip(cv, g):
        a, b = proj(x0, D - 1.0, 0.0), proj(x1, D - 1.0, -0.8)
        cv.poly([(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])], shade(stone, 0.85), OL, 1.2)
        for k in range(int((x1 - x0) / 1.2)):
            q = proj(x0 + k * 1.2, D - 1.0, 0.0)
            cv.line([(q[0], q[1]), (q[0], b[1])], shade(stone, 0.7), 1.0)
    return [('decal', D + 1.4, floor), ('stand', D - 1.05, lip)]


@element('gear_room')
def el_gear_room(e, t):
    """inside the Clock Tower: brick wall far back (D), big brass gears turning, a swinging pendulum, wooden stairs going up
    to the right (stair_top at x1). spin=[(t0, t1, k)] speeds the gears up (k x)."""
    D = e.get('D', 12.0)
    rng = random.Random(e['seed'])
    gears = [(-6.0, -6.5, 2.6, 14, 0.25), (-2.2, -8.2, 1.6, 10, -0.4), (2.6, -6.0, 3.2, 18, 0.18), (6.8, -8.8, 1.9, 12, -0.33),
             (-9.4, -3.8, 1.4, 9, 0.45), (9.4, -4.2, 2.2, 14, -0.22)]
    sp = _win(t, e.get('spin'))
    kk = sp[2] if sp else 1.0

    def fn(cv, g):
        frame(cv, 0.0, D)
        cv.poly([(-40, -30), (40, -30), (40, 0.5), (-40, 0.5)], (150, 92, 70), None, 0)
        for r in range(40):
            y = -r * 0.7
            for c in range(-30, 30):
                x = c * 1.4 + (0.7 if r % 2 else 0)
                cv.poly([(x, y), (x + 1.3, y), (x + 1.3, y - 0.62), (x, y - 0.62)], shade((170, 104, 78), 0.9 + 0.12 * ((c * 7 + r * 3) % 5) / 5), None, 0)
        for (gx, gy, R, n, w) in gears:
            a0 = t * w * kk
            pts = []
            for k in range(n * 2):
                a = a0 + math.pi * k / n
                rr = R * (1.0 if k % 2 == 0 else 0.84)
                pts.append((gx + math.cos(a) * rr, gy + math.sin(a) * rr))
            cv.poly(pts, (214, 170, 70), OL, 0.05)
            cv.circ(gx, gy, R * 0.6, (190, 146, 54), OL, 0.04, 30)
            for k in range(4):
                a = a0 + k * math.pi / 2
                cv.line([(gx, gy), (gx + math.cos(a) * R * 0.6, gy + math.sin(a) * R * 0.6)], (160, 120, 44), R * 0.1)
            cv.circ(gx, gy, R * 0.15, (120, 90, 40), OL, 0.03, 14)
        # pendulum
        sw = math.sin(t * 1.9) * 0.35
        px, py = -0.4 + math.sin(sw) * 7.0, -11.0 + math.cos(sw) * 7.0
        cv.line([(-0.4, -11.0), (px, py)], (140, 104, 40), 0.12)
        cv.circ(px, py, 0.8, (226, 180, 70), OL, 0.05, 24)
        cv.pop()
    return [('stand', D, fn)]


@element('wood_stairs')
def el_wood_stairs(e, t):
    """wooden stairs climbing to the right from (x0, 0) to (x1, top) at depth D - stand on step k at
    x = x0 + k * step, h = k * rise"""
    x0, x1, D, top = e['x0'], e['x1'], e['D'], e.get('top', 6.0)
    n = e.get('n', 14)

    def fn(cv, g):
        sx = (x1 - x0) / n
        sh = top / n
        for k in range(n):
            a = proj(x0 + k * sx, D + 0.3, k * sh + sh)
            b = proj(x0 + (k + 1) * sx, D + 0.3, 0.0)
            cv.poly([(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])], (150, 104, 64) if k % 2 else (140, 96, 58), OL, 1.0)
        p0, p1 = proj(x0, D + 0.35, 1.1), proj(x1, D + 0.35, top + 1.1)
        cv.line([(p0[0], p0[1]), (p1[0], p1[1])], (110, 74, 44), proj(0, D)[2] * 0.08)
    return [('stand', D + 0.3, fn)]


@element('confetti_rain')
def el_confetti_rain(e, t):
    w = _win(t, e.get('on'))
    rng = random.Random(e['seed'])
    bits = [(rng.uniform(e.get('x0', -10), e.get('x1', 10)), rng.uniform(0, 8), rng.random()) for _ in range(e.get('n', 70))]

    def fn(cv, g):
        if not w:
            return
        u = t - w[0]
        for (x, h0, ph) in bits:
            h = (h0 + 9 - (u * (1.5 + ph)) % 9) % 9
            frame(cv, x + math.sin(u * 2 + ph * 9) * 0.4, e['D'], h)
            c = [(250, 80, 90), (250, 210, 60), (80, 170, 240), (120, 210, 110), (220, 120, 230)][int(ph * 5)]
            cv.rot(u * 4 + ph * 6)
            cv.poly([(-0.08, -0.04), (0.08, -0.04), (0.08, 0.04), (-0.08, 0.04)], c, None, 0)
            cv.pop()
    return [('stand', e['D'], fn)]


# =============================================================== items
TOWER_ITEMS = ['squeegee', 'sponge', 'city_bus', 'parade_flyer', 'scarf_red', 'soap_bubble', 'wet_sign']


def draw_tower_item(cv, kind, var=0):
    if kind == 'squeegee':
        cv.line([(0, 0.0), (0, -0.42)], (230, 70, 60), 0.035)
        cv.poly([(-0.18, -0.42), (0.18, -0.42), (0.18, -0.48), (-0.18, -0.48)], (60, 60, 70), OL, 0.01)
        cv.line([(-0.18, -0.49), (0.18, -0.49)], (40, 40, 40), 0.02)
    elif kind == 'sponge':
        cv.poly([(-0.14, 0.0), (0.14, 0.0), (0.15, -0.16), (-0.13, -0.17)], (252, 222, 60), OL, 0.012)
        cv.poly([(-0.14, -0.1), (0.15, -0.1), (0.15, -0.17), (-0.13, -0.17)], (90, 190, 90), None, 0)
        for (ox, oy) in ((-0.07, -0.05), (0.05, -0.04), (0.0, -0.08)):
            cv.circ(ox, oy, 0.015, (220, 180, 40), None, 0, 6)
    elif kind == 'city_bus':
        cv.push()
        if var >= 10:
            cv.sc(-1, 1)
        c = (250, 196, 40)
        cv.poly([(-5.0, -0.5), (5.0, -0.5), (5.2, -1.2), (5.2, -3.1), (-5.0, -3.1)], c, OL, 0.05)
        cv.poly([(-5.0, -1.0), (5.2, -1.0), (5.2, -1.3), (-5.0, -1.3)], (230, 70, 60), None, 0)
        for k in range(6):
            x = -4.6 + k * 1.45
            cv.poly([(x, -1.6), (x + 1.2, -1.6), (x + 1.2, -2.7), (x, -2.7)], (170, 214, 236), OL, 0.03)
            cv.circ(x + 0.6, -2.0, 0.22, [(250, 220, 180), (160, 110, 80), (230, 200, 160)][k % 3], None, 0, 10)
        cv.poly([(4.2, -1.4), (5.1, -1.4), (5.1, -2.7), (4.4, -2.7)], (170, 214, 236), OL, 0.03)
        cv.text(0.0, -2.9, 'CITY 24', 0.18, (60, 40, 30), SANS)
        for wx in (-3.4, 3.2):
            cv.circ(wx, -0.5, 0.55, (40, 40, 46), OL, 0.04, 20)
            cv.circ(wx, -0.5, 0.22, (190, 190, 200), None, 0, 12)
        cv.pop()
    elif kind == 'parade_flyer':
        cv.poly([(-0.3, 0.0), (0.3, 0.0), (0.3, -0.44), (-0.3, -0.44)], (255, 250, 230), OL, 0.01)
        cv.circ(0, -0.25, 0.12, (252, 248, 232), OL, 0.01, 16)
        cv.line([(0, -0.25), (0, -0.34)], OL, 0.012)
        cv.line([(0, -0.25), (0.05, -0.24)], OL, 0.012)
        cv.poly([(-0.3, -0.36), (0.3, -0.36), (0.3, -0.44), (-0.3, -0.44)], (214, 40, 48), None, 0)
        cv.text(0, -0.4, 'PARADE', 0.05, (255, 255, 255), SANS)
        cv.text(0, -0.06, '12:00', 0.07, (214, 40, 48), SANS)
    elif kind == 'scarf_red':
        cv.poly([(-0.05, 0.0), (0.05, 0.0), (0.12, 0.55), (0.0, 0.6), (-0.04, 0.3)], (226, 50, 50), OL, 0.01)
    elif kind == 'soap_bubble':
        cv.circ(0, -0.1, 0.1, None, (200, 230, 255), 0.01, 16)
        cv.circ(-0.03, -0.13, 0.025, (255, 255, 255), None, 0, 6)
    elif kind == 'wet_sign':
        cv.poly([(-0.18, 0.0), (0.0, -0.6), (0.18, 0.0)], (250, 210, 40), OL, 0.012)
        cv.text(0, -0.2, '!', 0.18, (30, 30, 30), SANS)
