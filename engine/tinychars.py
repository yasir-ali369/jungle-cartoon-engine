"""Tiny garden cast (EP019 'Gappu Shrinks!'): ant, snail, grasshopper, toad heads + body extras.
Imported at the end of characters.py (registers HEADS)."""
import math
from .canvas import *
from .characters import HEADS, eyes, brows, mouth


def _win(t, lst):
    for w in lst or ():
        if w[0] <= t < w[1]:
            return w
    return None


def head_ant(cv, sp, p, hx, hy, R):
    """Tiki Ant: round red-brown head, two bouncy antennae with balls, little mandibles, big eyes, yellow hard hat"""
    t = p['turn']
    back = p['back'] > 0.5
    fur = sp['fur']
    bob = math.sin(p['t'] * 6) * 0.04
    for s in (-1, 1):
        base = (hx + s * R * 0.35 + t * R * 0.2, hy - R * 0.8)
        tip = (hx + s * R * 1.05 + t * R * 0.3, hy - R * 1.9 + bob * s)
        cv.line(qbez(base, (hx + s * R * 0.4, hy - R * 1.6), tip, 10), shade(fur, 0.55), R * 0.07)
        cv.circ(tip[0], tip[1], R * 0.14, shade(fur, 0.8), OL, 0.012, 12)
    cv.circ(hx, hy, R, fur, OL, 0.024)
    if back:
        if sp.get('hardhat'):
            _hardhat(cv, hx, hy, R, t)
        return
    fx = hx + t * R * 0.4
    # mandibles
    for s in (-1, 1):
        cv.poly([(fx + s * R * 0.18, hy + R * 0.72), (fx + s * R * 0.42, hy + R * 0.9), (fx + s * R * 0.12, hy + R * 1.02)],
                shade(fur, 0.7), OL, 0.01)
    cv.ell(fx, hy + R * 0.42, R * 0.5, R * 0.32, sp['belly'], None, 0)
    for s_ in (-1, 1):
        cv.ell(fx + s_ * R * 0.62, hy + R * 0.28, R * 0.13, R * 0.08, (250, 150, 150), None, 0)
    eyes(cv, sp, p, hx + t * R * 0.15, hy - R * 0.12, R * 0.4, R * 0.27)
    brows(cv, sp, p, hx + t * R * 0.15, hy - R * 0.56, R * 0.42, R * 0.2)
    mouth(cv, p, fx, hy + R * 0.5, R * 0.26)
    if sp.get('hardhat'):
        _hardhat(cv, hx, hy, R, t)


def _hardhat(cv, hx, hy, R, t):
    c = (252, 204, 40)
    cv.poly(ell_pts(hx, hy - R * 0.5, R * 0.86, R * 0.66, 0, 24, math.pi, 2 * math.pi), c, OL, 0.02)
    cv.line([(hx, hy - R * 1.14), (hx, hy - R * 0.55)], shade(c, 0.82), R * 0.12)
    cv.ell(hx + t * R * 0.3, hy - R * 0.5, R * 1.08, R * 0.15, shade(c, 0.9), OL, 0.016)


def head_snail(cv, sp, p, hx, hy, R):
    """snail: soft round head, two EYE STALKS with the eyes on top, wide smile; Grandpa: white brows, moustache, glasses"""
    t = p['turn']
    back = p['back'] > 0.5
    fur = sp['fur']
    cv.ell(hx, hy, R * 0.95, R * 0.9, fur, OL, 0.024)
    sway = math.sin(p['t'] * 2.4) * R * 0.08
    sep = R * 0.42
    ey = hy - R * 1.35
    ex0 = hx + t * R * 0.25
    for s in (-1, 1):
        cv.limb(qbez((ex0 + s * R * 0.25, hy - R * 0.6), (ex0 + s * R * 0.45, hy - R * 1.0), (ex0 + s * sep + sway * s, ey), 8),
                fur, R * 0.16, OL, 0.014)
        if back:
            cv.circ(ex0 + s * sep + sway * s, ey, R * 0.25, fur, OL, 0.014, 14)
    if back:
        return
    for s in (-1, 1):
        cv.circ(ex0 + s * sep + sway * s, ey, R * 0.29, fur, OL, 0.014, 14)
    q = dict(p)
    eyes(cv, sp, q, ex0 + sway * 0.0, ey, sep, R * 0.22, R * 0.24)
    if sp.get('grandpa'):
        for s in (-1, 1):
            cv.ell(ex0 + s * sep, ey - R * 0.36, R * 0.24, R * 0.09, (250, 250, 250), OL, 0.008, -s * 0.3)
        for s in (-1, 1):
            cv.circ(ex0 + s * sep, ey, R * 0.3, None, (60, 50, 40), R * 0.05, 16)
        cv.line([(ex0 - sep + R * 0.3, ey), (ex0 + sep - R * 0.3, ey)], (60, 50, 40), R * 0.05)
    else:
        brows(cv, sp, p, ex0, ey - R * 0.34, sep, R * 0.17)
    fx = hx + t * R * 0.35
    for s_ in (-1, 1):
        cv.ell(fx + s_ * R * 0.55, hy + R * 0.2, R * 0.15, R * 0.09, (246, 160, 170), None, 0)
    mouth(cv, p, fx, hy + R * 0.32, R * 0.32)
    if sp.get('grandpa'):
        for s in (-1, 1):
            cv.ell(fx + s * R * 0.22, hy + R * 0.15, R * 0.26, R * 0.1, (250, 250, 250), OL, 0.008, s * 0.35)


def head_hopper(cv, sp, p, hx, hy, R):
    """Hopz the Grasshopper: long green head, huge side eyes, long antennae, red headphones"""
    t = p['turn']
    back = p['back'] > 0.5
    fur = sp['fur']
    w = math.sin(p['t'] * 4) * 0.06
    for s in (-1, 1):
        cv.line(bez((hx + s * R * 0.25, hy - R * 0.9), (hx + s * R * 0.4, hy - R * 2.0), (hx + s * R * (1.3 + w), hy - R * 2.6),
                    (hx + s * R * (1.9 + w), hy - R * 2.2), 14), shade(fur, 0.6), R * 0.06)
    cv.ell(hx, hy + R * 0.05, R * 0.82, R * 1.05, fur, OL, 0.024)
    if not back:
        fx = hx + t * R * 0.3
        cv.ell(fx, hy + R * 0.55, R * 0.45, R * 0.35, sp['belly'], None, 0)
        eyes(cv, sp, p, hx + t * R * 0.15, hy - R * 0.2, R * 0.5, R * 0.3, R * 0.36)
        brows(cv, sp, p, hx + t * R * 0.15, hy - R * 0.72, R * 0.5, R * 0.2)
        mouth(cv, p, fx, hy + R * 0.58, R * 0.3)
    if sp.get('headphones'):
        hc = (226, 40, 52)
        cv.line(ell_pts(hx, hy - R * 0.2, R * 0.98, R * 1.0, 0, 18, math.pi * 1.05, math.pi * 1.95), (40, 40, 48), R * 0.12)
        for s in (-1, 1):
            cv.ell(hx + s * R * 0.92, hy - R * 0.05, R * 0.26, R * 0.36, hc, OL, 0.014)
            cv.ell(hx + s * R * 0.92, hy - R * 0.05, R * 0.12, R * 0.2, shade(hc, 0.75), None, 0)


def head_toad(cv, sp, p, hx, hy, R):
    """Big Toad: wide flat head, bulging eyes on top, warts, huge wide mouth, sticky pink tongue (sp['tongue'])"""
    t = p['turn']
    back = p['back'] > 0.5
    fur = sp['fur']
    cv.ell(hx, hy + R * 0.1, R * 1.25, R * 0.82, fur, OL, 0.026)
    ex0 = hx + t * R * 0.3
    for s in (-1, 1):
        cv.circ(ex0 + s * R * 0.55, hy - R * 0.55, R * 0.42, fur, OL, 0.022, 20)
    for (ox, oy, r) in ((-0.9, 0.2, 0.08), (0.95, 0.15, 0.07), (-0.6, 0.55, 0.06), (0.7, 0.55, 0.07), (0.0, -0.2, 0.06), (-0.3, -0.05, 0.05)):
        cv.circ(hx + ox * R, hy + oy * R, r * R, shade(fur, 0.8), None, 0, 10)
    if back:
        return
    eyes(cv, sp, p, ex0, hy - R * 0.55, R * 0.55, R * 0.3, R * 0.32)
    brows(cv, sp, p, ex0, hy - R * 1.02, R * 0.55, R * 0.24)
    fx = hx + t * R * 0.4
    for s_ in (-1, 1):
        cv.circ(fx + s_ * R * 0.16, hy + R * 0.0, R * 0.04, shade(fur, 0.5), None, 0, 8)
    # wide mouth line + mouth shape
    m = p['mouth']
    if m in ('o', 'wow', 'laugh') or _win(p['t'], sp.get('tongue')):
        cv.ell(fx, hy + R * 0.42, R * 0.6, R * 0.26, (120, 40, 50), OL, 0.018)
        cv.ell(fx, hy + R * 0.52, R * 0.32, R * 0.1, (230, 110, 130), None, 0)
    else:
        curve = {'frown': -0.18, 'flat': 0.0, 'angry': -0.15}.get(m, 0.2)
        cv.line(qbez((fx - R * 0.85, hy + R * 0.35), (fx, hy + R * (0.35 + curve)), (fx + R * 0.85, hy + R * 0.35), 12), OL, R * 0.07)
        if m in ('grin', 'smile', 'tongue'):
            cv.line(qbez((fx - R * 0.5, hy + R * 0.42), (fx, hy + R * 0.62), (fx + R * 0.5, hy + R * 0.42), 10), (230, 110, 130), R * 0.06)
    w = _win(p['t'], sp.get('tongue'))
    if w:
        t0, t1, dx, dy = w[0], w[1], w[2], w[3]
        u = (p['t'] - t0) / max(1e-6, t1 - t0)
        k = math.sin(math.pi * clamp(u)) ** 0.6
        tx, ty = fx + dx * k, hy + R * 0.45 + dy * k
        cv.limb(qbez((fx, hy + R * 0.45), ((fx + tx) / 2, (hy + ty) / 2 + R * 0.25 * k), (tx, ty), 12), (240, 110, 140), R * 0.2, OL, 0.012)
        cv.circ(tx, ty, R * 0.2, (246, 130, 160), OL, 0.012, 14)


HEADS.update(ant=head_ant, snail=head_snail, hopper=head_hopper, toad=head_toad)


# ---------------------------------------------------------------- body extras (called from draw_char's tail())
def tiny_tail(cv, sp, p, k, cx, hipY, topY, bwx, bH, back):
    t = p['turn']
    wag = math.sin(p['t'] * 3) * 0.05
    if k in ('tiger', 'chameleon'):
        from .tigerchars import tiger_tail
        tiger_tail(cv, sp, p, k, cx, hipY, topY, bwx, bH, back)
        return
    if k == 'santa':
        from .santachars import santa_back
        santa_back(cv, sp, p, cx, hipY, topY, bwx, bH, back)
        return
    if k in ('gorilla', 'koala', 'moose'):
        from .towerchars import tower_back
        tower_back(cv, sp, p, k, cx, hipY, topY, bwx, bH, back)
        return
    if k == 'mouse':
        from .antchars import mouse_tail
        mouse_tail(cv, sp, p, cx, hipY, bwx)
        return
    if k == 'ant':
        from .antchars import ant_back
        ant_back(cv, sp, p, cx, hipY, topY, bwx, bH, back)
        # thin waist + big round striped abdomen sticking out behind
        sx = -1 if t > 0.2 else 1
        gx, gy = cx + sx * (bwx * 0.55 + 0.12), hipY - 0.02 + wag * 0.3
        cv.ell(gx, gy, 0.3, 0.24, shade(sp['fur'], 0.85), OL, 0.018, sx * 0.4)
        for j in (-1, 0, 1):
            cv.line([(gx + j * 0.1 - 0.03, gy - 0.2), (gx + j * 0.1 + 0.03, gy + 0.2)], shade(sp['fur'], 0.65), 0.025)
    elif k == 'snail':
        # BIG spiral shell on the back (visible behind the body from the front)
        sx = -1 if t > 0.2 else 1
        r = 0.58 * sp.get('shell_r', 1.0)
        sc = sp.get('shell', (214, 140, 70))
        x0, y0 = cx + sx * (0.32 + 0.12 * abs(t)), (hipY + topY) / 2 - 0.2
        cv.circ(x0, y0, r, sc, OL, 0.024, 30)
        pts = []
        for j in range(60):
            a = j * 0.21 + 1.0
            rr = r * (1 - j / 66)
            pts.append((x0 + math.cos(a) * rr * 0.92, y0 + math.sin(a) * rr * 0.92))
        cv.line(pts[::-1], shade(sc, 0.7), 0.035)
        cv.circ(x0, y0, r * 0.12, shade(sc, 0.75), None, 0, 10)
        if sp.get('taxi'):
            # checker taxi band + roof sign
            for j in range(8):
                a0 = math.pi * (1.1 + j * 0.1)
                a1 = a0 + 0.1
                c = (30, 30, 34) if j % 2 else (252, 210, 40)
                cv.poly([(x0 + math.cos(a0) * r * 0.82, y0 + math.sin(a0) * r * 0.82), (x0 + math.cos(a1) * r * 0.82, y0 + math.sin(a1) * r * 0.82),
                         (x0 + math.cos(a1) * r * 0.98, y0 + math.sin(a1) * r * 0.98), (x0 + math.cos(a0) * r * 0.98, y0 + math.sin(a0) * r * 0.98)], c, None, 0)
            cv.poly([(x0 - 0.22, y0 - r - 0.02), (x0 + 0.22, y0 - r - 0.02), (x0 + 0.18, y0 - r - 0.2), (x0 - 0.18, y0 - r - 0.2)],
                    (252, 210, 40), OL, 0.012)
            cv.text(x0, y0 - r - 0.11, 'TAXI', 0.11, (30, 30, 34), '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
        tb = _win(p['t'], sp.get('turbo'))
        if tb:
            # turbo flame out of the back of the shell
            fl = 0.25 + 0.12 * math.sin(p['t'] * 40)
            sx2 = sx or -1
            fx = x0 - sx2 * 0.0
            cv.poly([(fx + sx2 * r * 0.7, y0 + 0.1), (fx + sx2 * r * 0.7, y0 + 0.3), (fx + sx2 * (r + 0.4 + fl), y0 + 0.2)], (255, 150, 40), None, 0)
            cv.poly([(fx + sx2 * r * 0.7, y0 + 0.15), (fx + sx2 * r * 0.7, y0 + 0.25), (fx + sx2 * (r + 0.2 + fl * 0.6), y0 + 0.2)], (255, 236, 120), None, 0)
    elif k == 'hopper':
        # long folded wings behind, pointing down past the hips
        for s in (-1, 1):
            cv.poly([(cx + s * bwx * 0.25, topY + 0.05), (cx + s * (bwx * 0.62), topY + 0.12), (cx + s * (bwx * 0.5 + 0.08 + wag), hipY + 0.4),
                     (cx + s * bwx * 0.2, hipY + 0.2)], shade(sp['fur'], 0.78), OL, 0.014)
    elif k == 'toad':
        pass


def tiny_front(cv, sp, p, k, cx, by, bwx, bH, hipY, topY, back):
    """drawn after the torso: belly marks, throat pouch, taxi seat etc."""
    if k in ('tiger', 'chameleon'):
        from .tigerchars import tiger_front
        tiger_front(cv, sp, p, k, cx, by, bwx, bH, hipY, topY, back)
        return
    if k == 'santa':
        from .santachars import santa_front
        santa_front(cv, sp, p, cx, by, bwx, bH, hipY, topY, back)
        return
    if back:
        return
    t = p['turn']
    if k in ('gorilla', 'koala', 'moose'):
        from .towerchars import tower_front
        tower_front(cv, sp, p, k, cx, by, bwx, bH, hipY, topY, back)
        return
    if k == 'ant':
        from .antchars import ant_front
        ant_front(cv, sp, p, cx, by, bwx, bH, hipY, topY)
    if k == 'toad':
        w = _win(p['t'], sp.get('croak'))
        if w:
            u = (p['t'] - w[0]) / max(1e-6, w[1] - w[0])
            k_ = math.sin(math.pi * clamp(u * 2 % 1.0))
            cv.ell(cx + t * bwx * 0.1, topY + 0.12, 0.28 + 0.28 * k_, 0.18 + 0.2 * k_, (246, 230, 190), OL, 0.016)
    if k == 'hopper':
        for j in range(3):
            y = by - bH * 0.2 + j * bH * 0.2
            cv.line([(cx - bwx * 0.25, y), (cx + bwx * 0.25, y)], shade(sp['belly'], 0.85), 0.018)
    if k == 'snail' and sp.get('scarf'):
        sc = sp['scarf']
        cv.poly([(cx - bwx * 0.42, topY + 0.02), (cx + bwx * 0.42, topY + 0.02), (cx + bwx * 0.4, topY + 0.13), (cx - bwx * 0.4, topY + 0.13)], sc, OL, 0.012)
