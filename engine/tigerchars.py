"""Runaway-stripes cast (EP027 "The Tiger Whose Stripes Ran Away"):
  tiger     - big friendly orange tiger: white cheek ruffs + muzzle, round ears with black backs, pink nose, long striped tail.
              sp['stripes'] = [(t0, t1, style)] (last matching window wins; default sp.get('stripe0', 'normal')):
              normal | none | crooked (tilted) | upside (vertical bars) | polka (dots) | zigzag | half (only one side) | wavy
  chameleon - small shy chameleon: big turret eyes, crest on the head, curled tail. sp['tints'] = [(t0, t1, (r,g,b))] changes
              its colour (blends into the scenery); sp['stripes'] also works on it (the shared stripes at the end).
Imported at the end of characters.py (HEADS); body extras via tinychars.tiny_front / tiny_tail."""
import math
from .canvas import *
from .characters import HEADS, eyes, brows, mouth

KINDS = ('tiger', 'chameleon')
INK = (34, 26, 30)


def stripe_style(sp, t):
    st = sp.get('stripe0', 'normal')
    for (a, b, s_) in sp.get('stripes', ()):
        if a <= t < b:
            st = s_
    return st


def tint(sp, t):
    c = None
    for (a, b, col) in sp.get('tints', ()):
        if a <= t < b:
            u = min(1.0, (t - a) / 0.6, (b - t) / 0.6)
            c = mix(sp['fur0'], col, u)
    return c


def _band(cv, x, y, w, h, ang, col):
    """one tapered stripe centred at (x, y), length w, thickness h, rotated by ang"""
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for k in range(9):
        u = k / 8
        px = (u - 0.5) * w
        py = math.sin(u * math.pi) * h * 0.5
        pts.append((x + px * ca - py * sa, y + px * sa + py * ca))
    for k in range(8, -1, -1):
        u = k / 8
        px = (u - 0.5) * w
        py = -math.sin(u * math.pi) * h * 0.1
        pts.append((x + px * ca - py * sa, y + px * sa + py * ca))
    cv.poly(pts, INK, None, 0)


def draw_stripes(cv, style, cx, cy, rx, ry, n=4, side_in=True, seed=0):
    """stripes on an ellipse-shaped body part (centre cx, cy, radii rx, ry) in the given style"""
    if style == 'none':
        return
    if style == 'polka':
        for k in range(n * 2):
            a = k * 2.4 + seed
            r = 0.35 + 0.45 * ((k * 37 + seed * 11) % 10) / 10
            cv.circ(cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r, min(rx, ry) * 0.13, INK, None, 0, 10)
        return
    if style == 'upside':
        for k in range(n):
            x = cx - rx * 0.6 + k * rx * 1.2 / max(1, n - 1)
            _band(cv, x, cy, ry * 1.3, rx * 0.16, math.pi / 2, INK)
        return
    if style == 'zigzag':
        for k in range(n):
            y = cy - ry * 0.6 + k * ry * 1.2 / max(1, n - 1)
            w = rx * 0.9 * math.sqrt(max(0.1, 1 - ((y - cy) / ry) ** 2))
            pts = [(cx - w + j * w / 3, y + (0.06 if j % 2 else -0.06) * ry * 1.6) for j in range(7)]
            cv.line(pts, INK, ry * 0.08)
        return
    if style == 'wavy':
        for k in range(n):
            y = cy - ry * 0.6 + k * ry * 1.2 / max(1, n - 1)
            w = rx * 0.85 * math.sqrt(max(0.1, 1 - ((y - cy) / ry) ** 2))
            pts = [(cx - w + j * w / 6, y + math.sin(j * 1.3 + k) * ry * 0.07) for j in range(13)]
            cv.line(pts, INK, ry * 0.08)
        return
    ang = 0.0
    if style == 'crooked':
        ang = 0.6
    for k in range(n):
        y = cy - ry * 0.62 + k * ry * 1.24 / max(1, n - 1)
        ww = rx * math.sqrt(max(0.05, 1 - ((y - cy) / ry) ** 2))
        for s_ in ((-1, 1) if style != 'half' else (-1,)):
            if side_in:
                x = cx + s_ * ww * 0.62
                _band(cv, x, y, ww * 0.75, ry * 0.18, ang * s_ + s_ * 0.15, INK)
            else:
                _band(cv, cx, y, ww * 1.4, ry * 0.18, ang, INK)


def head_tiger(cv, sp, p, hx, hy, R):
    t = p['turn']
    tm = p['t']
    back = p['back'] > 0.5
    fur = sp['fur']
    st = stripe_style(sp, tm)
    # ears
    for s_ in (-1, 1):
        ex = hx + s_ * R * 0.72 + t * R * 0.15
        cv.circ(ex, hy - R * 0.72, R * 0.26, fur, OL, 0.016, 14)
        cv.circ(ex, hy - R * 0.72, R * 0.14, INK if back else (250, 220, 200), None, 0, 10)
    # cheek ruffs
    for s_ in (-1, 1):
        cv.poly([(hx + s_ * R * 0.7, hy - R * 0.1), (hx + s_ * R * 1.12, hy + R * 0.2), (hx + s_ * R * 0.86, hy + R * 0.32),
                 (hx + s_ * R * 1.05, hy + R * 0.5), (hx + s_ * R * 0.6, hy + R * 0.6)], (252, 246, 236), OL, 0.014)
    cv.ell(hx, hy, R * 0.95, R * 0.9, fur, OL, 0.022)
    fx = hx + t * R * 0.4
    if back:
        draw_stripes(cv, st, hx, hy - R * 0.2, R * 0.8, R * 0.6, 3, side_in=False, seed=3)
        return
    # forehead + cheek stripes
    if st == 'normal' or st == 'crooked' or st == 'half':
        a = 0.5 if st == 'crooked' else 0.0
        for k, (dx, ln) in enumerate(((-0.22, 0.32), (0.0, 0.4), (0.22, 0.32))):
            if st == 'half' and dx > 0:
                continue
            _band(cv, fx + dx * R, hy - R * 0.62, R * ln, R * 0.12, math.pi / 2 + a, INK)
        for s_ in ((-1, 1) if st != 'half' else (-1,)):
            for k in range(2):
                _band(cv, hx + s_ * R * 0.78, hy + R * (0.0 + 0.22 * k), R * 0.32, R * 0.1, s_ * (0.15 + a), INK)
    elif st != 'none':
        draw_stripes(cv, st, fx, hy - R * 0.45, R * 0.5, R * 0.3, 3, side_in=False, seed=5)
    # muzzle
    cv.ell(fx, hy + R * 0.38, R * 0.5, R * 0.34, (252, 246, 236), None, 0)
    eyes(cv, sp, p, fx, hy - R * 0.12, R * 0.38, R * 0.18)
    brows(cv, sp, p, fx, hy - R * 0.4, R * 0.38, R * 0.18, (120, 60, 20))
    cv.poly([(fx - R * 0.16, hy + R * 0.16), (fx + R * 0.16, hy + R * 0.16), (fx, hy + R * 0.32)], (236, 120, 130), OL, 0.01)
    for s_ in (-1, 1):
        for k in range(3):
            cv.line([(fx + s_ * R * 0.3, hy + R * (0.34 + 0.06 * k)), (fx + s_ * R * 0.78, hy + R * (0.26 + 0.12 * k))], (90, 70, 60), R * 0.025)
    mouth(cv, p, fx, hy + R * 0.52, R * 0.24)


def head_chameleon(cv, sp, p, hx, hy, R):
    t = p['turn']
    tm = p['t']
    back = p['back'] > 0.5
    fur = sp['fur']
    # casque (helmet crest)
    cv.poly([(hx - R * 0.7, hy - R * 0.2), (hx - R * 0.2, hy - R * 1.25), (hx + R * 0.3, hy - R * 0.9), (hx + R * 0.7, hy - R * 0.1)],
            shade(fur, 0.9), OL, 0.02)
    cv.ell(hx, hy, R * 1.0, R * 0.85, fur, OL, 0.022)
    if back:
        return
    fx = hx + t * R * 0.35
    st = stripe_style(sp, tm)
    if st != 'none':
        draw_stripes(cv, st, fx, hy - R * 0.45, R * 0.5, R * 0.25, 3, side_in=False, seed=7)
    # big turret eyes (each rolls on its own)
    for s_ in (-1, 1):
        ex = fx + s_ * R * 0.55
        ey = hy - R * 0.15
        cv.circ(ex, ey, R * 0.36, shade(fur, 1.08), OL, 0.018, 16)
        cv.circ(ex, ey, R * 0.2, (255, 255, 255), OL, 0.01, 14)
        a = tm * (1.3 if s_ > 0 else -1.7) + s_
        lk = p.get('look') or (0, 0)
        px = ex + (math.cos(a) * 0.35 + lk[0] * 0.5) * R * 0.12
        py = ey + (math.sin(a) * 0.35 + lk[1] * 0.5) * R * 0.12
        if p['eyes'] in ('closed', 'happy'):
            cv.line([(ex - R * 0.16, ey), (ex + R * 0.16, ey)], OL, R * 0.05)
        else:
            cv.circ(px, py, R * (0.12 if p['eyes'] == 'wide' else 0.09), (20, 20, 20), None, 0, 10)
            cv.circ(px - R * 0.03, py - R * 0.03, R * 0.03, (255, 255, 255), None, 0, 6)
    cv.ell(fx, hy + R * 0.42, R * 0.45, R * 0.18, shade(fur, 0.85), None, 0)
    mouth(cv, p, fx, hy + R * 0.42, R * 0.22)
    if p['eyes'] in ('heart',):
        cv.circ(fx - R * 0.35, hy + R * 0.25, R * 0.12, (250, 150, 160), None, 0, 10)
        cv.circ(fx + R * 0.35, hy + R * 0.25, R * 0.12, (250, 150, 160), None, 0, 10)


def tiger_tail(cv, sp, p, k, cx, hipY, topY, bwx, bH, back):
    t = p['turn']
    tm = p['t']
    if k == 'chameleon':
        c = tint(sp, tm)
        if c is not None:
            sp['fur'] = c
        else:
            sp['fur'] = sp['fur0']
        sx = -1 if t > 0.2 else 1
        pts = [(cx + sx * bwx * 0.3, hipY - 0.05)]
        for j in range(1, 16):
            a = j * 0.42
            r = 0.36 * (1 - j / 18)
            pts.append((cx + sx * (bwx * 0.3 + 0.28 + math.sin(a) * r * 0.9), hipY + 0.05 - (1 - math.cos(a)) * r * 0.8))
        cv.limb(pts, sp['fur'], 0.06)
        return
    wag = math.sin(tm * 3) * 0.08
    sx = -1 if t > 0.2 else 1
    base = (cx + sx * bwx * 0.3, hipY - 0.02)
    pts = bez(base, (base[0] + sx * 0.4, base[1] + 0.3), (base[0] + sx * (0.75 + wag), base[1] - 0.1),
              (base[0] + sx * 0.6, base[1] - 0.6 - wag), 16)
    cv.limb(pts, sp['fur'], 0.075)
    st = stripe_style(sp, tm)
    if st != 'none':
        for j in (4, 7, 10, 13):
            x, y = pts[j]
            if st == 'polka':
                cv.circ(x, y, 0.035, INK, None, 0, 8)
            else:
                cv.circ(x, y, 0.045, INK, None, 0, 8)
    cv.circ(pts[-1][0], pts[-1][1], 0.06, INK if st != 'none' else sp['fur'], None, 0, 10)


def tiger_front(cv, sp, p, k, cx, by, bwx, bH, hipY, topY, back):
    st = stripe_style(sp, p['t'])
    if k == 'tiger' and not back:
        cv.ell(cx + p['turn'] * bwx * 0.1, by + bH * 0.06, bwx * 0.3, bH * 0.4, sp['belly'], None, 0)
    draw_stripes(cv, st, cx, by, bwx * 0.5, bH * 0.55, 4 if k == 'tiger' else 3, side_in=True, seed=1)


HEADS.update(tiger=head_tiger, chameleon=head_chameleon)
