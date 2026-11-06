"""Santa's flying ship kit (EP025): the jungle under its FIRST SNOW - snowy palms and banana trees, snowy bamboo with one tall
stalk that can be pulled down and springs back, a frozen jungle waterfall, Santa's crash pile, a decorated palm tree, plus a
cloud sea seen from the deck of the flying ship and the ship itself as an item. Imported at the end of props.py.

Elements:
  sky_below(D0=11.6, speed=6.0, sky='day')   what you see over the rail of the flying ship: a sea of clouds rushing past
                                     with snowy jungle treetops in the gaps (use with ship_deck + loc.open_water=True)
  palm_peak(x, D, slide=(t0, t1, x0, x1), hit=t)   a giant snowy palm crown sticking up out of the clouds; it slides from x0 to
                                     x1 between t0 and t1 (the ship flies towards it); hit = the bonk (shakes, snow puffs)
  snow_palm(x, D, scale, bend, coconuts=0, dump=t)   palm tree with snow on the fronds (dump = snow falls off at t)
  snow_banana(x, D, scale, shake=[(t0, t1)], dump=t, gift=(t_end, var))   banana tree with snow on the big leaves; gift = a
                                     present hanging by its tangled parachute from the right leaf until t_end
  snow_bamboo(x, D, n)               clump of bamboo with snow on the leaves (solid)
  tall_bamboo(x, D, h, side=1, bend=(t0, t1, t2), gift=(t_end, var))   ONE very tall stalk: it is pulled down between t0 and
                                     t1 (tip comes down to ~1.8 m at x+side*h*0.75), held until t2, then springs back with a
                                     wobble. bamboo_tip(e, t) -> world point of the tip (for riders / the gift)
  frozen_falls(x, D, w, h)           rocky cliff with a FROZEN waterfall (blue ice + icicles) - background, D 16-30
  snow_pile(x, D, scale, boots=[(t0, t1)], burst=t)   big crash pile; boots = Santa's red legs + black boots kicking out of
                                     the top (he dived in head first); burst = pile flies apart (flat afterwards)
  xmas_palm(x, D, scale, lit=t, star=t)   big palm decorated with baubles + light garlands (lit from t), a gold star on top from t
  snow_cap(x, D, h, w)               lumpy snow cap (on hut roofs, rocks, fences)
  gift_pile(x, D, n)                 a little pile of presents (decor)
  ship_crashed(x, D, fixed=t)        the flying ship stuck nose-down in a snow pile (torn sail until fixed=t, then patched)
Items: sky_ship (var: +1 torn sail, +2 patched, +10*k wing phase k 0-3, +100 night lanterns, +1000 facing left), gift_box
  (var 0 Lion red, 1 Bobo blue, 2 Pingo green, 3 Turtle gold, 4-9 plain colours), gift_chute (gift under a parachute, same var),
  gift_sack, gift_list (var = how many names ticked 0-4), wool_hat, captain_hat, xmas_star, snow_lump, open_gift (var as box),
  specs, snow_burst
"""
import math, random
from .canvas import *
from .world import proj, frame, LEAF, H0, CAM
from .props import element, ground_poly, glow_at, _win, _grow
from . import items as IT

SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SNOW = (250, 252, 255)
SNOW_S = (206, 220, 240)
GIFT_COLS = [(214, 44, 52), (60, 120, 220), (60, 168, 90), (240, 190, 40), (170, 90, 200), (250, 130, 60), (240, 110, 170),
             (60, 190, 200), (130, 200, 70), (220, 70, 90)]
RIBBON = [(250, 214, 70), (250, 250, 250), (230, 50, 60), (214, 44, 52), (250, 214, 70), (250, 250, 250), (250, 250, 250),
          (250, 214, 70), (214, 44, 52), (250, 250, 250)]


def _lump(cv, x, y, w, h, n=4):
    """lumpy snow blob sitting at (x, y) (bottom), width w"""
    pts = []
    for k in range(n * 2 + 1):
        a = math.pi + math.pi * k / (n * 2)
        rr = 1.0 + 0.18 * math.sin(k * 2.1)
        pts.append((x + math.cos(a) * w * 0.5 * rr, y + math.sin(a) * h * rr))
    cv.poly(pts + [(x + w * 0.5, y + h * 0.15), (x - w * 0.5, y + h * 0.15)], SNOW, OL, 0.012)
    cv.ell(x - w * 0.12, y - h * 0.55, w * 0.18, h * 0.22, (255, 255, 255), None, 0)


# =============================================================== the view from the flying ship
@element('sky_below')
def el_sky_below(e, t):
    D0 = e.get('D0', 11.6)
    sp = e.get('speed', 6.0)
    sky = e.get('sky', 'day')
    night = sky == 'night'
    cbase = {'day': (240, 246, 255), 'sunset': (252, 222, 214), 'night': (110, 126, 176)}[sky]
    rng = random.Random(e['seed'])
    puffs = [(rng.uniform(0, 160), rng.uniform(D0 + 2, 90), rng.uniform(1.6, 4.5)) for _ in range(46)]
    gaps = [(rng.uniform(0, 160), rng.uniform(D0 + 8, 70)) for _ in range(10)]

    bo = e.get('boost')

    def off(k):
        # distance travelled: speed * t, plus the turbo boost window (t0, t1, mult)
        d = t * sp
        if bo and t > bo[0]:
            d += (min(t, bo[1]) - bo[0]) * sp * (bo[2] - 1.0)
        return d * k

    def fn(cv, g):
        ground_poly(cv, [(-200, D0), (200, D0), (200, 400), (-200, 400)], shade(cbase, 0.93))
        # gaps in the clouds: snowy jungle treetops far below
        for (gx, gD) in gaps:
            x = (gx - off(0.35)) % 160 - 80
            b = proj(x, gD, -6.0)
            r = b[2] * 3.2
            cv.ell(b[0], b[1], r * 1.6, r * 0.5, (70, 120, 90) if not night else (40, 60, 70), None, 0)
            for k in range(5):
                cv.circ(b[0] - r * 1.1 + k * r * 0.55, b[1] - r * 0.12, r * 0.3, (230, 240, 250) if not night else (150, 166, 206), None, 0, 10)
        for (px, pD, pr) in sorted(puffs, key=lambda a: -a[1]):
            x = (px - off(12.0 / pD)) % 160 - 80
            b = proj(x, pD, 0.3)
            r = b[2] * pr
            c = shade(cbase, 0.96 + 0.04 * math.sin(px))
            cv.circ(b[0], b[1] + r * 0.2, r, shade(c, 0.92), None, 0, 18)
            cv.circ(b[0] - r * 0.6, b[1] + r * 0.3, r * 0.7, c, None, 0, 16)
            cv.circ(b[0] + r * 0.5, b[1] + r * 0.25, r * 0.8, c, None, 0, 16)
            cv.circ(b[0], b[1], r * 0.85, c, None, 0, 18)
    return [('decal', 300.0, fn)]


@element('palm_peak')
def el_palm_peak(e, t):
    sl = e.get('slide')
    hit = e.get('hit')

    def xpos():
        if not sl:
            return e['x']
        u = clamp((t - sl[0]) / max(1e-6, sl[1] - sl[0]))
        return lerp(sl[2], sl[3], u)

    def fn(cv, g):
        x = xpos()
        frame(cv, x, e['D'])
        cv.sc(e.get('scale', 1.0))
        wob = 0.0
        if hit is not None and hit <= t < hit + 2.5:
            wob = math.sin((t - hit) * 14) * 0.25 * math.exp(-(t - hit) * 1.6)
        cv.rot(wob)
        # trunk rising out of the clouds
        cv.poly([(-0.45, 2.5), (0.45, 2.5), (0.3, -6.0), (-0.3, -6.0)], (140, 102, 64), OL, 0.04)
        for k in range(8):
            cv.line([(-0.4, 2.0 - k), (0.4, 1.8 - k)], (116, 82, 50), 0.05)
        for j in range(9):
            a = -math.pi + j * math.pi / 8 + math.sin(t * 0.9 + j) * 0.04
            ex, ey = math.cos(a) * 4.2, -6.0 + math.sin(a) * 1.3 + 2.0 * abs(math.cos(a))
            cv.poly(qbez((0, -6.0), (ex / 2, -7.4), (ex, ey), 10) + qbez((ex, ey), (ex / 2, -6.4), (0, -6.0), 10), LEAF[j % 4], OL, 0.03)
            if hit is None or t < hit:
                _lump(cv, ex * 0.55, -6.9 + (ey + 6.0) * 0.3, 1.2, 0.35)
        cv.pop()
        # cloud collar hiding the bottom of the trunk
        b = proj(x, e['D'] - 0.5, 0.0)
        for k in range(5):
            cv.circ(b[0] - b[2] * 2.2 + k * b[2] * 1.1, b[1], b[2] * 0.9, (246, 250, 255), None, 0, 14)
        if hit is not None and hit <= t < hit + 1.2:
            u = (t - hit) / 1.2
            rng = random.Random(7)
            for k in range(16):
                a = rng.uniform(0, math.pi * 2)
                p_ = proj(x + math.cos(a) * 4 * u, e['D'] - 0.6, 6.5 + math.sin(a) * 2 * u - 4 * u * u)
                cv.circ(p_[0], p_[1], p_[2] * 0.25 * (1 - u * 0.6), SNOW, None, 0, 8)
    return [('stand', e['D'], fn)]


# =============================================================== snowy jungle trees
@element('snow_palm')
def el_snow_palm(e, t):
    dump = e.get('dump')

    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        h = 5.5
        bend = e.get('bend', 0.6)
        pts = qbez((0, 0), (bend * 0.2, -h * 0.5), (bend, -h), 12)
        for i in range(len(pts) - 1):
            cv.limb([pts[i], pts[i + 1]], (150, 110, 70) if i % 2 else (136, 98, 60), 0.32 - i * 0.012, OL, 0.02)
            if i % 3 == 1:
                cv.ell(pts[i][0] - 0.12, pts[i][1], 0.12, 0.06, SNOW, None, 0)
        tx, ty = pts[-1]
        for j in range(e.get('coconuts', 0)):
            cv.circ(tx - 0.15 + j * 0.15, ty + 0.15, 0.14, (120, 80, 46), OL, 0.012)
        snowy = dump is None or t < dump
        for j in range(8):
            a = -math.pi + j * math.pi / 7 + math.sin(t * 0.9 + j) * 0.04
            ex, ey = tx + math.cos(a) * 2.6, ty + math.sin(a) * 0.9 + 1.4 * abs(math.cos(a))
            c = LEAF[j % 4]
            cv.poly(qbez((tx, ty), ((tx + ex) / 2, ty - 0.9), (ex, ey), 10) + qbez((ex, ey), ((tx + ex) / 2, ty - 0.25), (tx, ty), 10), c, OL, 0.02)
            if snowy:
                mx_, my_ = (tx + ex) / 2, ty - 0.55 + (ey - ty) * 0.25
                _lump(cv, mx_, my_ + 0.05, 0.9, 0.22, 3)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('snow_banana')
def el_snow_banana(e, t):
    dump = e.get('dump')
    gift = e.get('gift')

    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        sh = _win(t, e.get('shake'))
        wob = math.sin(t * 30) * 0.06 if sh else 0.0
        cv.rot(wob)
        cv.poly([(-0.2, 0.05), (0.2, 0.05), (0.14, -2.6), (-0.14, -2.6)], (130, 160, 80), OL, 0.025)
        snowy = dump is None or t < dump
        for j in range(6):
            a = -2.6 + j * 0.42 + math.sin(t + j) * 0.04
            ex, ey = math.cos(a) * 1.8, -2.6 + math.sin(a) * 1.4
            cv.poly(qbez((0, -2.6), (ex * 0.5, ey - 0.6), (ex, ey), 10) + qbez((ex, ey), (ex * 0.5, ey - 0.1), (0, -2.6), 10), LEAF[j % 4], OL, 0.02)
            if snowy:
                _lump(cv, ex * 0.5, ey * 0.5 - 1.3 - 0.25, 0.8, 0.2, 3)
        for j in range(e.get('bananas', 4)):
            cv.poly(qbez((0.15, -2.35 + j * 0.1), (0.35, -2.2 + j * 0.1), (0.45, -2.4 + j * 0.1), 6) + [(0.4, -2.45 + j * 0.1)], (250, 214, 50), OL, 0.01)
        if gift and t < gift[0]:
            # tangled parachute on the right leaf + the present dangling under it
            cx, cy = 1.25, -3.55
            sw = math.sin(t * 2.0) * 0.1
            cv.poly(ell_pts(cx, cy, 0.55, 0.32, 0, 18, math.pi, 2 * math.pi) + [(cx + 0.55, cy), (cx - 0.55, cy)], (250, 250, 250), OL, 0.012)
            for k in range(3):
                cv.poly(ell_pts(cx - 0.36 + k * 0.36, cy - 0.12, 0.12, 0.2, 0, 10, math.pi, 2 * math.pi), (226, 60, 60) if k % 2 == 0 else (250, 250, 250), None, 0)
            gx, gy = cx + sw, cy + 0.9
            for s_ in (-1, 1):
                cv.line([(cx + s_ * 0.5, cy), (gx + s_ * 0.12, gy - 0.25)], (120, 120, 130), 0.012)
            cv.push(); cv.tr(gx, gy); cv.sc(1.6); draw_santa_item(cv, 'gift_box', gift[1]); cv.pop()
        cv.pop()
    return [('stand', e['D'], fn)]


@element('snow_bamboo')
def el_snow_bamboo(e, t):
    rng = random.Random(e['seed'])
    stems = [(e['x'] + rng.uniform(-0.6, 0.6), e['D'] + rng.uniform(-0.3, 0.3), rng.uniform(3.2, 4.8), rng.random()) for _ in range(e.get('n', 7))]
    out = []
    for (bx_, bD, H, ph) in stems:
        def fn(cv, g, bx_=bx_, bD=bD, H=H, ph=ph):
            frame(cv, bx_, bD)
            sw = math.sin(t * 0.9 + ph * 5) * 0.1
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
                    cv.ell(xx + a * 0.3, y - 0.11, 0.2, 0.045, SNOW, None, 0, a * 0.4)
            cv.ell(sw, -H - 0.04, 0.1, 0.06, SNOW, OL, 0.008)
            cv.pop()
        out.append(('stand', bD, fn))
    return out


def _bamboo_u(e, t):
    """0 = upright, 1 = pulled all the way down; springs back with a wobble after the release"""
    b = e.get('bend')
    if not b:
        return 0.0
    t0, t1, t2 = b
    if t < t0:
        return 0.0
    if t < t1:
        u = (t - t0) / max(1e-6, t1 - t0)
        return u * u * (3 - 2 * u)
    if t < t2:
        return 1.0
    d = t - t2
    if d < 0.18:
        return 1.0 - d / 0.18
    return -0.35 * math.sin((d - 0.18) * 11) * math.exp(-(d - 0.18) * 2.2)


def _bamboo_pts(e, t):
    """local points of the stalk (y up = negative); the tip of a fully bent stalk ends ~1.6 m above the ground"""
    h = e.get('h', 6.5)
    sd = e.get('side', 1)
    u = _bamboo_u(e, t)
    n = 14
    pts = [(0.0, 0.0)]
    for k in range(1, n + 1):
        f = k / n
        a = u * 2.05 * f ** 1.3
        px, py = pts[-1]
        pts.append((px + sd * math.sin(a) * h / n, py - math.cos(a) * h / n))
    return pts


def bamboo_tip(e, t):
    """world point (x, D, h) of the tall bamboo tip"""
    tx, ty = _bamboo_pts(e, t)[-1]
    return (e['x'] + tx, e['D'] - 0.05, max(0.2, -ty))


@element('tall_bamboo')
def el_tall_bamboo(e, t):
    gift = e.get('gift')

    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        sd = e.get('side', 1)
        u = _bamboo_u(e, t)
        ang = u * 2.05
        pts = _bamboo_pts(e, t)
        cv.line(pts, OL, 0.2)
        cv.line(pts, (110, 166, 74), 0.15)
        for k in range(1, len(pts) - 1):
            px, py = pts[k]
            cv.circ(px, py, 0.09, shade((110, 166, 74), 0.7), None, 0, 8)
        tx, ty = pts[-1]
        for j in range(4):
            a = -math.pi / 2 + (j - 1.5) * 0.6 + sd * ang
            cv.ell(tx + math.cos(a) * 0.35, ty + math.sin(a) * 0.35, 0.38, 0.09, LEAF[j % 4], OL, 0.01, a)
        if u < 0.05 and t < e.get('snow_until', 1e9):
            cv.ell(tx, ty - 0.08, 0.28, 0.12, SNOW, OL, 0.01)
        if gift and t < gift[0]:
            sw = math.sin(t * 2.2) * 0.08
            cv.poly(ell_pts(tx + 0.1, ty - 0.1, 0.5, 0.3, 0, 18, math.pi, 2 * math.pi) + [(tx + 0.6, ty - 0.1), (tx - 0.4, ty - 0.1)],
                    (250, 250, 250), OL, 0.012)
            gx, gy = tx + 0.1 + sw, ty + 0.75
            for s_ in (-1, 1):
                cv.line([(tx + 0.1 + s_ * 0.45, ty - 0.1), (gx + s_ * 0.12, gy - 0.25)], (120, 120, 130), 0.012)
            cv.push(); cv.tr(gx, gy); cv.sc(1.6); draw_santa_item(cv, 'gift_box', gift[1]); cv.pop()
        cv.pop()
    return [('stand', e['D'], fn)]


# =============================================================== frozen waterfall, crash pile, decorations
@element('frozen_falls')
def el_frozen_falls(e, t):
    w = e.get('w', 8.0)
    h = e.get('h', 9.0)

    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        rock = (120, 118, 134)
        for s_ in (-1, 1):
            cv.poly([(s_ * w * 0.22, 0.2), (s_ * w * 0.75, 0.2), (s_ * w * 0.7, -h * 0.7), (s_ * w * 0.5, -h * 1.02), (s_ * w * 0.22, -h)],
                    rock, OL, 0.05)
            cv.poly([(s_ * w * 0.5, -h * 1.02), (s_ * w * 0.7, -h * 0.7), (s_ * w * 0.6, -h * 0.66), (s_ * w * 0.42, -h * 0.94)], SNOW, None, 0)
            for k in range(3):
                cv.ell(s_ * w * (0.35 + k * 0.12), -h * (0.3 + k * 0.2), w * 0.06, h * 0.03, shade(rock, 0.8), None, 0)
        ice = (170, 214, 244)
        cv.poly([(-w * 0.23, -h), (w * 0.23, -h), (w * 0.3, 0.2), (-w * 0.3, 0.2)], ice, OL, 0.04)
        for k in range(7):
            x = -w * 0.2 + k * w * 0.066
            cv.line([(x, -h * 0.95), (x + 0.1 * math.sin(k), -h * 0.05)], (226, 244, 255), 0.12)
        for k in range(9):
            x = -w * 0.22 + k * w * 0.055
            ln = 0.6 + 0.5 * ((k * 7) % 3)
            cv.poly([(x - 0.12, -h + 0.05), (x + 0.12, -h + 0.05), (x, -h + 0.05 + ln)], (236, 248, 255), OL, 0.012)
        cv.poly(ell_pts(0, -h - 0.05, w * 0.26, 0.3, 0, 20, math.pi, 2 * math.pi), SNOW, OL, 0.02)
        sp_ = 0.5 + 0.5 * math.sin(t * 2.3)
        cv.circ(-w * 0.08, -h * 0.55, 0.12 + 0.08 * sp_, (255, 255, 255), None, 0, 8)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('snow_pile')
def el_snow_pile(e, t):
    burst = e.get('burst')

    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        if burst is not None and t >= burst:
            for k in range(5):
                _lump(cv, -1.2 + k * 0.6, 0.0, 0.8, 0.25 + 0.1 * (k % 2), 3)
            cv.pop()
            return
        for (a, b) in e.get('boots', []):
            if a <= t < b:
                for s_ in (-1, 1):
                    k = math.sin(t * 14 + s_ * 1.3) * 0.14
                    cv.limb([(s_ * 0.2, -1.2), (s_ * 0.3 + k, -1.75)], (190, 30, 40), 0.17, OL, 0.015)
                    cv.ell(s_ * 0.32 + k, -1.88, 0.16, 0.12, (34, 30, 34), OL, 0.012, k)
                    cv.ell(s_ * 0.3 + k * 0.6, -1.55, 0.15, 0.07, SNOW, OL, 0.01)
        cv.poly(ell_pts(0, 0, 1.6, 1.35, 0, 34, math.pi, 2 * math.pi) + [(1.6, 0.03), (-1.6, 0.03)], SNOW, OL, 0.024)
        for k in range(4):
            cv.circ(-1.1 + k * 0.75, -1.0 - 0.15 * math.sin(k * 2), 0.38, SNOW, None, 0, 12)
        cv.ell(-0.45, -0.85, 0.42, 0.18, (255, 255, 255), None, 0)
        cv.line(ell_pts(0, 0, 1.45, 1.15, 0, 20, math.pi * 1.1, math.pi * 1.55), SNOW_S, 0.03)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('ship_crashed')
def el_ship_crashed(e, t):
    fixed = e.get('fixed')

    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(e.get('scale', 1.0))
        cv.push(); cv.tr(0, 0.6); cv.rot(0.14)
        var = 2 if (fixed is not None and t >= fixed) else 1
        draw_sky_ship(cv, var)
        cv.pop()
        # snow piled against the bow
        for k in range(6):
            cv.circ(2.6 + k * 0.55, -0.1 - 0.25 * math.sin(k * 1.4), 0.55, SNOW, OL, 0.015, 14)
        cv.poly(ell_pts(1.0, 0.05, 6.5, 0.5, 0, 26, math.pi, 2 * math.pi), SNOW, None, 0)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('xmas_palm')
def el_xmas_palm(e, t):
    lit = e.get('lit')
    star = e.get('star')

    def fn(cv, g):
        s = e.get('scale', 1.0)
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        h = 6.0
        cv.poly([(-0.3, 0.05), (0.3, 0.05), (0.18, -h), (-0.18, -h)], (140, 102, 64), OL, 0.03)
        for k in range(11):
            cv.line([(-0.28 + k * 0.01, -k * 0.55), (0.28 - k * 0.01, -k * 0.55 - 0.15)], (116, 82, 50), 0.05)
        for j in range(9):
            a = -math.pi + j * math.pi / 8 + math.sin(t * 0.8 + j) * 0.03
            ex, ey = math.cos(a) * 3.0, -h + math.sin(a) * 1.0 + 1.6 * abs(math.cos(a))
            cv.poly(qbez((0, -h), (ex / 2, -h - 1.0), (ex, ey), 10) + qbez((ex, ey), (ex / 2, -h - 0.3), (0, -h), 10), LEAF[j % 4], OL, 0.02)
            _lump(cv, ex * 0.5, -h - 0.62 + (ey + h) * 0.3, 0.8, 0.2, 3)
            # bauble at the frond tip
            bc = GIFT_COLS[j % 6]
            cv.line([(ex, ey), (ex, ey + 0.3)], (200, 200, 210), 0.015)
            cv.circ(ex, ey + 0.42, 0.14, bc, OL, 0.012, 12)
            cv.circ(ex - 0.04, ey + 0.38, 0.04, (255, 255, 255), None, 0, 6)
        # light garland spiralling down the trunk
        on = lit is not None and t >= lit
        for k in range(22):
            y = -h + 0.3 + k * 0.26
            x = 0.32 * math.sin(k * 1.3)
            c = [(255, 90, 90), (255, 220, 80), (110, 220, 120), (110, 170, 255)][k % 4]
            blink = 0.6 + 0.4 * math.sin(t * 4 + k)
            cc = c if on else shade(c, 0.5)
            cv.circ(x, y, 0.07, cc, OL, 0.006, 8)
            if on and blink > 0.75:
                glow_at(cv, g, x, y, 0.12, c)
        if star is not None and t >= star:
            k = min(1.0, (t - star) / 0.4)
            pts = []
            for i in range(10):
                a = -math.pi / 2 + i * math.pi / 5
                r = (0.55 if i % 2 == 0 else 0.24) * k
                pts.append((math.cos(a) * r, -h - 1.0 + math.sin(a) * r))
            cv.poly(pts, (255, 214, 60), OL, 0.02)
            glow_at(cv, g, 0, -h - 1.0, 0.6 * k, (255, 220, 120))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('snow_cap')
def el_snow_cap(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        _lump(cv, 0, -e.get('h', 2.0), e.get('w', 2.0), e.get('hh', 0.35), 5)
        cv.pop()
    return [('stand', e['D'] - 0.4, fn)]


@element('gift_pile')
def el_gift_pile(e, t):
    rng = random.Random(e['seed'])
    boxes = [(rng.uniform(-0.6, 0.6), rng.randint(4, 9), rng.uniform(1.4, 2.2)) for _ in range(e.get('n', 5))]

    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        y = 0.0
        for k, (ox, var, sc) in enumerate(boxes):
            cv.push(); cv.tr(ox * (1 - k * 0.15), -k * 0.28 if k > 2 else 0.0); cv.sc(sc)
            draw_santa_item(cv, 'gift_box', var)
            cv.pop()
        cv.pop()
    return [('stand', e['D'], fn)]


# =============================================================== items
SANTA_ITEMS = ['sky_ship', 'gift_box', 'gift_chute', 'gift_sack', 'gift_list', 'wool_hat', 'captain_hat', 'xmas_star', 'snow_lump',
               'open_gift', 'specs', 'snow_burst', 'neck_scarf', 'pinecone_gold']


def _icon(cv, who, x, y, r):
    """tiny face icons on the gift tags and the gift list: 0 lion, 1 polar bear, 2 penguin, 3 turtle"""
    if who == 0:
        for k in range(10):
            a = k * math.pi / 5
            cv.circ(x + math.cos(a) * r * 0.85, y + math.sin(a) * r * 0.85, r * 0.4, (196, 110, 40), None, 0, 8)
        cv.circ(x, y, r * 0.7, (240, 180, 80), OL, r * 0.08, 12)
        cv.poly([(x - r * 0.4, y - r * 0.85), (x - r * 0.2, y - r * 1.2), (x, y - r * 0.9), (x + r * 0.2, y - r * 1.2), (x + r * 0.4, y - r * 0.85)],
                (250, 204, 50), None, 0)
    elif who == 1:
        for s_ in (-1, 1):
            cv.circ(x + s_ * r * 0.6, y - r * 0.6, r * 0.28, (250, 250, 252), OL, r * 0.06, 8)
        cv.circ(x, y, r * 0.85, (250, 250, 252), OL, r * 0.08, 12)
        cv.circ(x, y + r * 0.25, r * 0.15, (40, 40, 50), None, 0, 6)
    elif who == 2:
        cv.circ(x, y, r * 0.85, (40, 44, 58), OL, r * 0.08, 12)
        cv.ell(x, y + r * 0.1, r * 0.55, r * 0.6, (250, 250, 252), None, 0)
        cv.poly([(x - r * 0.18, y + r * 0.1), (x + r * 0.18, y + r * 0.1), (x, y + r * 0.4)], (250, 156, 40), None, 0)
    else:
        cv.circ(x, y, r * 0.8, (120, 190, 90), OL, r * 0.08, 12)
        cv.ell(x, y - r * 0.05, r * 0.5, r * 0.2, (250, 250, 250), None, 0)
    for s_ in (-1, 1):
        cv.circ(x + s_ * r * 0.25, y - r * 0.1, r * 0.1, (30, 30, 30), None, 0, 6)


def draw_gift_box(cv, var, lid=True):
    c = GIFT_COLS[var % 10]
    rb = RIBBON[var % 10]
    w, h = 0.2, 0.34
    cv.poly([(-w, 0.0), (w, 0.0), (w, -h), (-w, -h)], c, OL, 0.014)
    cv.poly([(-0.035, 0.0), (0.035, 0.0), (0.035, -h), (-0.035, -h)], rb, None, 0)
    if lid:
        cv.poly([(-w - 0.025, -h), (w + 0.025, -h), (w + 0.025, -h - 0.07), (-w - 0.025, -h - 0.07)], shade(c, 1.1), OL, 0.012)
        cv.poly([(-0.035, -h), (0.035, -h), (0.035, -h - 0.07), (-0.035, -h - 0.07)], rb, None, 0)
        cv.ell(-0.07, -h - 0.11, 0.075, 0.045, rb, OL, 0.01, 0.4)
        cv.ell(0.07, -h - 0.11, 0.075, 0.045, rb, OL, 0.01, -0.4)
        cv.circ(0, -h - 0.09, 0.03, shade(rb, 0.85), None, 0, 6)
    if var < 4:
        # name tag with the face icon
        cv.poly([(0.06, -0.08), (0.19, -0.08), (0.19, -0.2), (0.06, -0.2)], (255, 250, 236), OL, 0.008)
        _icon(cv, var, 0.125, -0.14, 0.045)


def draw_sky_ship(cv, var=0):
    """Santa's flying ship, flying RIGHT, keel at y=0, ~8 m long: red-and-gold hull, a big RED sail with a white gift emblem,
    small white feather wings on the side, lanterns. var: +1 torn sail, +2 patched sail, +10*k wing phase, +100 night, +1000 left"""
    cv.push()
    if var >= 1000:
        cv.sc(-1, 1)
        var -= 1000
    night = var >= 100
    var %= 100
    wing = (var // 10) % 4
    sail_state = var % 10
    hull = (176, 40, 44) if not night else (120, 34, 44)
    gold = (250, 200, 70)
    # mast + sail
    cv.line([(-0.4, -1.6), (-0.4, -7.6)], (120, 80, 46), 0.18)
    sc = (220, 44, 52) if not night else (170, 44, 60)
    sw = 0.25
    if sail_state == 1:
        cv.poly([(-3.0, -7.2), (2.2, -7.2), (1.8 + sw, -4.4), (0.4, -5.2), (-0.6, -3.9), (-2.6 + sw, -2.6), (-2.9, -4.6)], sc, OL, 0.05)
        cv.poly([(0.4, -5.2), (1.8 + sw, -4.4), (1.4, -3.2), (0.6, -3.6)], shade(sc, 0.8), OL, 0.03)
    else:
        cv.poly([(-3.0, -7.2), (2.2, -7.2), (1.9 + sw, -2.6), (-2.7 + sw, -2.6)], sc, OL, 0.05)
        # white gift emblem
        cv.poly([(-1.1, -3.9), (0.3, -3.9), (0.3, -5.2), (-1.1, -5.2)], (250, 250, 250), OL, 0.03)
        cv.line([(-0.4, -3.9), (-0.4, -5.2)], sc, 0.12)
        cv.line([(-1.1, -4.6), (0.3, -4.6)], sc, 0.12)
        cv.ell(-0.65, -5.4, 0.3, 0.16, (250, 250, 250), OL, 0.02, 0.4)
        cv.ell(-0.15, -5.4, 0.3, 0.16, (250, 250, 250), OL, 0.02, -0.4)
        if sail_state == 2:
            cv.poly([(0.6, -4.8), (1.6, -4.6), (1.5, -3.6), (0.5, -3.8)], (120, 190, 240), OL, 0.03)
            for k in range(4):
                cv.line([(0.6 + k * 0.28, -4.85), (0.55 + k * 0.28, -3.7)], (250, 250, 250), 0.03)
    cv.line([(-3.1, -7.25), (2.3, -7.25)], (120, 80, 46), 0.1)
    cv.poly([(-0.4, -7.6), (0.9, -7.95), (-0.4, -8.3)], gold, OL, 0.02)
    # gift sacks on deck
    cv.ell(-2.6, -1.95, 0.6, 0.5, (170, 120, 80), OL, 0.03)
    cv.ell(1.8, -1.9, 0.5, 0.4, (150, 104, 70), OL, 0.03)
    for k, x in enumerate((-1.4, 0.6, 2.7)):
        cv.push(); cv.tr(x, -1.6); cv.sc(2.4); draw_gift_box(cv, 4 + k); cv.pop()
    # hull (curly bow + stern)
    cv.poly([(-4.4, -1.7), (3.8, -1.7), (4.6, -2.4), (4.9, -2.9), (4.4, -2.6), (3.6, -0.3), (-3.6, 0.0), (-4.6, -1.0)], hull, OL, 0.06)
    cv.line([(-4.4, -1.6), (3.9, -1.6)], gold, 0.14)
    cv.line([(-4.0, -0.9), (3.7, -0.9)], gold, 0.07)
    for k in range(5):
        cv.circ(-3.0 + k * 1.4, -1.2, 0.16, (255, 230, 150) if night else (250, 214, 90), OL, 0.03, 10)
    cv.circ(4.6, -2.95, 0.18, gold, OL, 0.03, 10)
    # little feather wing on the side
    wa = [-0.5, -0.15, 0.25, -0.15][wing]
    cv.push(); cv.tr(-0.6, -1.0); cv.rot(wa)
    for k in range(4):
        cv.ell(-0.7 - k * 0.32, -0.6 - k * 0.18, 0.75 - k * 0.1, 0.18, (252, 252, 255), OL, 0.02, -0.5 - k * 0.12)
    cv.pop()
    # lantern at the stern
    cv.line([(-4.3, -1.7), (-4.3, -2.6)], (90, 70, 50), 0.05)
    cv.circ(-4.3, -2.75, 0.18, (255, 220, 130), OL, 0.03, 10)
    cv.pop()


def draw_santa_item(cv, kind, var=0):
    if '#' in kind:
        # 'gift_box#3' = held item with a variant (hold() has no var)
        kind, v = kind.split('#')
        var = int(v)
    if kind == 'sky_ship':
        draw_sky_ship(cv, var)
    elif kind == 'gift_box':
        draw_gift_box(cv, var)
    elif kind == 'open_gift':
        draw_gift_box(cv, var, lid=False)
        cv.poly([(-0.2, -0.34), (0.2, -0.34), (0.16, -0.38), (-0.16, -0.38)], (250, 250, 240), None, 0)
        for k in range(5):
            a = -math.pi / 2 + (k - 2) * 0.45
            cv.circ(math.cos(a) * 0.3, -0.42 + math.sin(a) * 0.22, 0.025, (255, 230, 120), None, 0, 6)
    elif kind == 'gift_chute':
        cv.poly(ell_pts(0, -1.05, 0.48, 0.34, 0, 20, math.pi, 2 * math.pi) + [(0.48, -1.05), (-0.48, -1.05)], (250, 250, 250), OL, 0.012)
        for k in range(3):
            cv.poly(ell_pts(-0.32 + k * 0.32, -1.13, 0.11, 0.2, 0, 10, math.pi, 2 * math.pi), (226, 60, 60) if k % 2 == 0 else (250, 250, 250), None, 0)
        for s_ in (-1, 1):
            cv.line([(s_ * 0.46, -1.05), (s_ * 0.13, -0.42)], (120, 120, 130), 0.01)
        cv.push(); cv.sc(1.0); draw_gift_box(cv, var); cv.pop()
    elif kind == 'gift_sack':
        c = (178, 120, 74)
        cv.poly(ell_pts(0, -0.45, 0.5, 0.48, 0, 22), c, OL, 0.016)
        cv.poly([(-0.18, -0.88), (0.18, -0.88), (0.3, -1.12), (-0.3, -1.12)], c, OL, 0.014)
        cv.line([(-0.2, -0.88), (0.2, -0.88)], (214, 40, 48), 0.05)
        for k in range(3):
            cv.push(); cv.tr(-0.18 + k * 0.18, -1.0 - 0.06 * (k % 2)); cv.sc(0.8); draw_gift_box(cv, 4 + k); cv.pop()
        cv.ell(-0.18, -0.55, 0.12, 0.2, shade(c, 1.12), None, 0)
    elif kind == 'gift_list':
        # long paper scroll with the 4 faces + gift boxes, ticks for delivered ones
        cv.poly([(-0.32, 0.0), (0.32, 0.0), (0.32, -0.95), (-0.32, -0.95)], (255, 250, 232), OL, 0.012)
        for y in (0.0, -0.95):
            cv.ell(0, y, 0.36, 0.05, (236, 222, 190), OL, 0.01)
        cv.text(0, -0.86, 'GIFTS', 0.07, (200, 40, 50), SANS)
        for k in range(4):
            y = -0.66 + k * 0.18
            _icon(cv, k, -0.17, y, 0.06)
            cv.push(); cv.tr(0.03, y + 0.06); cv.sc(0.35); draw_gift_box(cv, k, lid=True); cv.pop()
            if k < var:
                cv.line([(0.13, y), (0.17, y + 0.04), (0.26, y - 0.06)], (40, 160, 70), 0.025)
            else:
                cv.circ(0.2, y, 0.035, None, (200, 200, 200), 0.008, 10)
    elif kind == 'wool_hat':
        # red-and-white striped woolly hat with a big pompom (sits on the head top, base y=0)
        cv.poly(ell_pts(0, 0.0, 0.3, 0.36, 0, 22, math.pi, 2 * math.pi), (214, 44, 52), OL, 0.014)
        for y in (-0.1, -0.22):
            cv.line([(-0.27, y), (0.27, y)], (252, 252, 252), 0.04)
        cv.poly([(-0.32, 0.03), (0.32, 0.03), (0.32, -0.06), (-0.32, -0.06)], (252, 252, 252), OL, 0.01)
        cv.circ(0, -0.4, 0.1, (252, 252, 252), OL, 0.01, 12)
    elif kind == 'captain_hat':
        cv.poly([(-0.3, 0.0), (0.3, 0.0), (0.24, -0.16), (-0.24, -0.16)], (250, 250, 252), OL, 0.012)
        cv.poly(ell_pts(0, -0.16, 0.3, 0.1, 0, 18, math.pi, 2 * math.pi), (250, 250, 252), OL, 0.012)
        cv.poly([(-0.3, 0.0), (0.3, 0.0), (0.3, -0.06), (-0.3, -0.06)], (30, 40, 80), None, 0)
        cv.ell(0.12, 0.02, 0.22, 0.05, (30, 34, 50), OL, 0.01)
        cv.circ(0, -0.1, 0.05, (250, 200, 60), OL, 0.008, 10)
    elif kind == 'xmas_star':
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            r = 0.22 if i % 2 == 0 else 0.1
            pts.append((math.cos(a) * r, -0.22 + math.sin(a) * r))
        cv.poly(pts, (255, 214, 60), OL, 0.012)
        cv.circ(-0.04, -0.27, 0.03, (255, 250, 210), None, 0, 6)
    elif kind == 'snow_lump':
        _lump(cv, 0, 0.0, 0.6, 0.3, 3)
    elif kind == 'snow_burst':
        rng = random.Random(var)
        for k in range(14):
            a = rng.uniform(0, math.pi * 2)
            r = rng.uniform(0.2, 0.6)
            cv.circ(math.cos(a) * r, -0.3 + math.sin(a) * r * 0.7, rng.uniform(0.05, 0.12), SNOW, OL, 0.006, 8)
    elif kind == 'neck_scarf':
        # knitted scarf wrapped round a neck (centre at y=0) with one hanging end; var 0 blue, 1 green
        c = [(60, 120, 220), (60, 168, 90)][var % 2]
        cv.poly(ell_pts(0, 0.0, 0.3, 0.09, 0, 20), c, OL, 0.012)
        for k in range(5):
            cv.line([(-0.24 + k * 0.12, -0.06), (-0.24 + k * 0.12, 0.06)], shade(c, 0.8), 0.012)
        cv.poly([(0.08, 0.03), (0.2, 0.03), (0.23, 0.42), (0.1, 0.44)], c, OL, 0.012)
        for k in range(3):
            cv.line([(0.11, 0.42 + k * 0.0), (0.11 + k * 0.05, 0.5)], shade(c, 0.85), 0.012)
    elif kind == 'pinecone_gold':
        cv.poly(ell_pts(0, -0.16, 0.11, 0.16, 0, 16), (214, 170, 60), OL, 0.012)
        for k in range(4):
            cv.line([(-0.1, -0.06 - k * 0.07), (0.1, -0.03 - k * 0.07)], (170, 120, 40), 0.01)
        cv.circ(-0.03, -0.22, 0.03, (255, 236, 160), None, 0, 6)
    elif kind == 'specs':
        for s_ in (-1, 1):
            cv.circ(s_ * 0.07, -0.05, 0.055, None, (60, 50, 40), 0.014, 12)
        cv.line([(-0.015, -0.06), (0.015, -0.06)], (60, 50, 40), 0.012)
