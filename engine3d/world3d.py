"""3D set pieces: trees, bushes, rocks, flowers, hills, pond (+ ripples, splashes, lily pads), hammock, leaves, mango."""
import math
import numpy as np
from .render import Ell, Cap, rot_x, rot_y, rot_z

BARK = (128, 88, 60)


def tree(x, z, h=2.7, shake=0.0, canopy=((76, 160, 70), (88, 172, 74), (70, 150, 66), (96, 182, 80))):
    out = [Cap((x, -0.2, z), (x + 0.05, h, z), 0.3, BARK, 0.1)]
    cs = [(0, h + 0.8, 0, 1.1), (-0.95, h + 0.45, 0.1, 0.85), (0.95, h + 0.5, 0.2, 0.9), (0.2, h + 1.4, -0.3, 0.85)]
    for i, (dx, dy, dz, r) in enumerate(cs):
        out.append(Ell((x + dx + shake * math.sin(dy * 3 + i), dy, z + dz), np.eye(3) * r, canopy[i % len(canopy)], 0.1))
    return out


def bush(x, z, r=0.6, col=(78, 158, 68), shake=0.0):
    return [Ell((x + shake, r * 0.6, z), np.eye(3) * r, col, 0.15),
            Ell((x + r * 0.6 + shake * 0.7, r * 0.45, z + 0.15), np.eye(3) * r * 0.7, tuple(min(255, int(c * 1.08)) for c in col), 0.15)]


def rock(x, z, rx=0.55, ry=0.35, rz=0.45, col=(150, 146, 150)):
    return [Ell((x, 0.0, z), np.diag([rx, ry, rz]), col, 0.2)]


def flowers(spots):
    out = []
    for i, (x, z) in enumerate(spots):
        col = [(250, 120, 140), (250, 220, 80), (190, 130, 240), (255, 160, 70)][i % 4]
        out.append(Cap((x, 0, z), (x, 0.22, z), 0.012, (70, 140, 60)))
        out.append(Ell((x, 0.25, z), np.eye(3) * 0.06, col, 0.2))
    return out


def hills(cols=((120, 176, 110), (110, 168, 104), (128, 182, 114), (116, 172, 108))):
    out = []
    for (x, z, rx, ry), col in zip(((-30, -60, 30, 12), (20, -70, 36, 16), (60, -55, 26, 10), (-70, -50, 30, 14)), cols):
        out.append(Ell((x, 0, z), np.diag([rx, ry, rx * 0.5]), col, 0.0))
    return out


def far_trees(spots, trunk=(120, 84, 58), leaf=((70, 150, 70), (84, 166, 76))):
    out = []
    for (x, z) in spots:
        out.append(Cap((x, 0, z), (x, 2.2, z), 0.22, trunk, 0.1))
        out.append(Ell((x, 2.8, z), np.eye(3) * 1.2, leaf[0], 0.1))
        out.append(Ell((x + 0.6, 2.3, z + 0.4), np.eye(3) * 0.8, leaf[1], 0.1))
    return out


# ------------------------------------------------------------------ pond
def pond(cx, cz, rx, rz, pads=()):
    out = [Ell((cx, -0.01, cz), np.diag([rx + 0.18, 0.03, rz + 0.18]), (150, 130, 100), 0.1),      # muddy rim
           Ell((cx, 0.02, cz), np.diag([rx, 0.03, rz]), (70, 150, 210), 0.9)]
    for (x, z, r) in pads:
        out.append(Ell((x, 0.052, z), np.diag([r, 0.012, r * 0.9]), (80, 170, 70), 0.3))
    return out


def ripples(t, t0, x, z, n=3, life=2.4):
    """expanding foam rings on the water (from t0)"""
    out = []
    u = t - t0
    if not (0 <= u < life):
        return out
    for k in range(n):
        uu = u - k * 0.35
        if uu < 0:
            continue
        r = 0.25 + uu * 0.9
        m = 12
        for j in range(m):
            a = j * 2 * math.pi / m + k
            s = 0.05 * (1 - uu / life)
            if s <= 0.005:
                continue
            out.append(Ell((x + math.cos(a) * r, 0.05, z + math.sin(a) * r * 0.75), np.diag([s * 1.6, 0.01, s]), (225, 240, 252), 0.3))
    return out


def splash(t, t0, x, z, big=1.0, life=1.1):
    out = []
    u = t - t0
    if not (0 <= u < life):
        return out
    for j in range(16):
        a = j * 2 * math.pi / 16
        sp = (0.9 + 0.5 * math.sin(j * 1.7)) * big
        px = x + math.cos(a) * sp * u * 1.4
        pz = z + math.sin(a) * sp * u * 0.9
        py = 0.1 + (2.6 * big + 0.5 * math.cos(j)) * u - 4.9 * u * u
        if py < 0:
            continue
        r = 0.07 * big * (1 - u / life * 0.5)
        out.append(Ell((px, py, pz), np.eye(3) * r, (200, 230, 252), 0.8))
    # central column
    if u < 0.5:
        out.append(Ell((x, 0.3 * big * (1 - u * 2), z), np.diag([0.25, 0.5 * (1 - u * 2) + 0.01, 0.25]) * big, (210, 236, 252), 0.8))
    return out


def droplets(t, t0, p, life=1.2, n=10, col=(200, 230, 252)):
    out = []
    u = t - t0
    if not (0 <= u < life):
        return out
    for j in range(n):
        a = j * 2 * math.pi / n
        px = p[0] + math.cos(a) * u * 1.2
        pz = p[2] + math.sin(a) * u * 0.6
        py = p[1] + 1.6 * u - 4.9 * u * u
        out.append(Ell((px, py, pz), np.eye(3) * 0.05, col, 0.8))
    return out


def leaf(p, ang=0.0, s=1.0, col=(90, 176, 70)):
    return Ell(p, rot_y(ang) @ rot_z(0.3 * math.sin(ang * 3)) @ np.diag([0.11, 0.025, 0.07]) * s, col, 0.25)


# ------------------------------------------------------------------ hammock
class Hammock:
    """hammock between two trees at x=±half, anchors at height ay, depth z.
    state(t) -> dict(swing (rad around the anchor axis), flip (rad, full turn = 2pi), sag (m), tight 0..1, bounce)"""

    STRIPES = ((236, 84, 70), (250, 214, 90), (90, 170, 230))

    def __init__(self, z=-0.8, half=2.0, ay=1.75, state=None):
        self.z, self.half, self.ay = z, half, ay
        self.state = state or (lambda t: {})

    def st(self, t):
        s = dict(swing=0.0, flip=0.0, sag=0.0, tight=0.0, bounce=0.0)
        s.update(self.state(t))
        return s

    def _rot(self, p, ang):
        y, z = p[1] - self.ay, p[2] - self.z
        c, s = math.cos(ang), math.sin(ang)
        return np.array([p[0], self.ay + c * y - s * z, self.z + s * y + c * z])

    def bed_point(self, u, t, s=None):
        """point on the bed centre line, u in -1..1 (x direction), after swing/flip"""
        s = s or self.st(t)
        end_y = self.ay - 0.55 + 0.35 * s['tight']
        sag = (0.62 + s['sag']) * (1 - s['tight'] * 0.85) + s['bounce']
        x = u * self.half * 0.62
        y = end_y - sag * (1 - u * u)
        return self._rot(np.array([x, y, self.z]), s['swing'] + s['flip'])

    def seat(self, t, up=0.0):
        """where the sitter's origin (feet level) goes + the hammock rotation"""
        s = self.st(t)
        p = self.bed_point(0.0, t, s)
        ang = s['swing'] + s['flip']
        q = self._rot(np.array([0.0, p[1] - 0.0, self.z]), 0) if False else p
        return q + np.array([0, -0.45 + up, 0.0]), ang

    def prims(self, t):
        s = self.st(t)
        out = []
        ang = s['swing'] + s['flip']
        pts = [self.bed_point(-1 + 2 * i / 16, t, s) for i in range(17)]
        for i in range(16):
            a, b = pts[i], pts[i + 1]
            c = (a + b) / 2
            dx = b - a
            L = np.linalg.norm(dx)
            ex = dx / L
            ey = np.array([0, math.cos(ang), math.sin(ang)])
            ey = ey - ex * (ey @ ex)
            ey /= np.linalg.norm(ey)
            ez = np.cross(ex, ey)
            M = np.column_stack([ex * L * 0.85, ey * 0.06, ez * 0.5])
            out.append(Ell(c, M, self.STRIPES[(i // 2) % 3], 0.3))
        for sgn, e in ((-1, pts[0]), (1, pts[-1])):
            anchor = np.array([sgn * self.half, self.ay, self.z])
            for dz in (-0.3, 0.0, 0.3):
                ee = e + self._rot(np.array([0, self.ay, self.z + dz]), ang) - self._rot(np.array([0, self.ay, self.z]), ang)
                out.append(Cap(anchor, ee, 0.018, (230, 214, 170), 0.1))
            out.append(Ell(anchor, np.eye(3) * 0.09, (210, 190, 140), 0.1))
        return out


def mango(c, s=1.0, rot=0.0):
    c = np.asarray(c, float)
    top = c + rot_z(rot) @ np.array([0, 0.2, 0]) * s
    return [Ell(c, rot_z(rot) @ np.diag([0.15, 0.19, 0.15]) * s, (250, 176, 40), 0.6),
            Ell(c + rot_z(rot) @ np.array([0.05, 0.06, 0.1]) * s, rot_z(rot) @ np.diag([0.07, 0.09, 0.05]) * s, (240, 96, 52), 0.5),
            Cap(top, top + np.array([0, 0.06, 0]) * s, 0.015 * s, (110, 80, 40)),
            Ell(top + np.array([0.09, 0.05, 0]) * s, rot_z(0.5) @ np.diag([0.11, 0.035, 0.05]) * s, (80, 170, 60), 0.3)]


# ------------------------------------------------------------------ bananas (3D-002)
BAN = (252, 214, 60)
BAN_D = (120, 90, 40)


def banana(c, R=None, s=1.0, ripe=BAN):
    """one curved banana (centre c, rotation R), ~0.32 m long at s=1"""
    c = np.asarray(c, float)
    R = np.eye(3) if R is None else R
    out = []
    pts = []
    for k in range(5):
        u = k / 4 * 2 - 1
        pts.append(c + R @ (np.array([u * 0.14, 0.05 * (1 - u * u) - 0.03, 0]) * s))
    for a, b in zip(pts[:-1], pts[1:]):
        out.append(Cap(a, b, 0.038 * s, ripe, 0.45))
    out.append(Cap(pts[0], pts[0] + R @ np.array([-0.035, 0.02, 0]) * s, 0.014 * s, BAN_D, 0.1))
    out.append(Ell(pts[-1] + R @ np.array([0.02, -0.005, 0]) * s, np.eye(3) * 0.015 * s, BAN_D, 0.1))
    return out


def peel(c, R=None, s=1.0, open_=1.0):
    """an empty banana peel: stalk + 4 floppy petals hanging down"""
    c = np.asarray(c, float)
    R = np.eye(3) if R is None else R
    out = [Cap(c, c + R @ np.array([0, 0.08, 0]) * s, 0.018 * s, BAN_D, 0.1)]
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        d = np.array([math.cos(a) * 0.5 * open_, -1.0, math.sin(a) * 0.5 * open_])
        d /= np.linalg.norm(d)
        m = c + R @ (d * 0.07 * s)
        out.append(Ell(m, R @ rot_y(-a) @ rot_z(0.4 * open_) @ np.diag([0.025, 0.08, 0.04]) * s, BAN, 0.4))
    return out


def bunch(c, n=6, s=1.0):
    """a hand of bananas pointing up (on the stump / in the tree)"""
    c = np.asarray(c, float)
    out = [Cap(c + np.array([0, -0.05, 0]) * s, c + np.array([0, 0.3, 0]) * s, 0.03 * s, (110, 140, 60), 0.1)]
    for k in range(n):
        a = (k - (n - 1) / 2) * 0.32
        R = rot_y(a) @ rot_z(1.2)
        out += banana(c + rot_y(a) @ np.array([0.0, 0.08 + 0.03 * (k % 2), 0.12]) * s, R, s)
    return out


def banana_tree(x, z, h=2.4, fruit=0, sway=0.0):
    """banana plant: ringed soft trunk, big drooping paddle leaves, a hanging bunch (fruit = number of bananas left)"""
    out = []
    for k in range(6):
        y0, y1 = k * h / 6, (k + 1) * h / 6
        out.append(Cap((x, y0, z), (x, y1, z), 0.2 - 0.015 * k, (146, 160, 84) if k % 2 else (132, 150, 78), 0.15))
    for k in range(7):
        a = k * 2 * math.pi / 7 + 0.3
        tilt = 0.55 + 0.25 * (k % 2) + 0.05 * math.sin(sway + k)
        d = np.array([math.cos(a), 0, math.sin(a)])
        base = np.array([x, h, z])
        mid = base + d * 0.9 + np.array([0, 0.35 - tilt * 0.4, 0])
        R = rot_y(-a) @ rot_z(-tilt * 0.6)
        out.append(Ell(mid, R @ np.diag([0.95, 0.03, 0.26]), (70, 160, 70) if k % 2 else (92, 182, 80), 0.2))
        out.append(Cap(base, mid, 0.03, (120, 170, 80), 0.1))
    if fruit:
        out += bunch((x + 0.25, h - 0.55, z + 0.15), fruit, 1.1)
    return out


def vine(top, length, swing=0.0, sway_z=0.0, n=8, col=(84, 136, 56)):
    """a hanging vine from point top; swing = angle (rad) in the x-y plane; returns (prims, end point)"""
    top = np.asarray(top, float)
    pts = [top]
    for k in range(1, n + 1):
        u = k / n
        ang = swing * (0.7 + 0.3 * u)
        pts.append(top + np.array([math.sin(ang) * length * u, -math.cos(ang) * length * u, sway_z * u]))
    out = []
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        out.append(Cap(a, b, 0.035, col, 0.15))
        if i % 2 == 1:
            out.append(leaf(b + np.array([0.06, 0, 0.03]), i * 1.3, 1.1, (96, 180, 74)))
    return out, pts[-1]


def leaf_pile(x, z, r=0.9, burst=0.0, t=0.0):
    """a heap of fallen autumn leaves; burst 0..1 = leaves flying up (diving in)"""
    out = [Ell((x, 0.0, z), np.diag([r, 0.32, r * 0.8]), (196, 140, 60), 0.1)]
    cols = [(220, 150, 50), (200, 100, 40), (232, 190, 70), (180, 120, 50)]
    for k in range(22):
        a = k * 2.4
        rr = r * (0.2 + 0.75 * ((k * 37) % 10) / 10)
        px, pz = x + math.cos(a) * rr, z + math.sin(a) * rr * 0.8
        py = 0.25 * (1 - (rr / r) ** 2) + 0.06
        if burst > 0:
            sp = 1.0 + (k % 5) * 0.3
            px += math.cos(a) * burst * sp
            pz += math.sin(a) * burst * sp * 0.6
            py += (3.2 * burst - 3.8 * burst * burst) * sp
            py = max(py, 0.03)
        out.append(leaf((px, py, pz), a + burst * 6, 1.4, cols[k % 4]))
    return out


def stump(x, z, r=0.42, h=0.55):
    out = [Ell((x, y_, z), np.diag([r * (1.0 + 0.04 * (k % 2)), h * 0.2, r * (1.0 + 0.04 * (k % 2))]), (132, 92, 62) if k % 2 else (122, 84, 56), 0.1)
           for k, y_ in enumerate(np.linspace(0.08, h - 0.1, 4))]
    out += [Ell((x, h, z), np.diag([r * 0.97, 0.04, r * 0.97]), (214, 176, 120), 0.1),
           Ell((x, h + 0.005, z), np.diag([r * 0.5, 0.032, r * 0.5]), (190, 150, 100), 0.1)]
    for k in range(3):
        a = k * 2.1
        out.append(Cap((x + math.cos(a) * r * 0.9, 0.08, z + math.sin(a) * r * 0.9), (x + math.cos(a) * r * 1.5, 0.02, z + math.sin(a) * r * 1.5),
                       0.07, (124, 86, 58), 0.1))
    return out


def crate(c, s=1.0, tilt=0.0, open_side=True):
    """wooden box trap (upside down basket-crate) - c = centre of the bottom edge"""
    c = np.asarray(c, float)
    R = rot_z(tilt)
    out = []
    w = 0.5 * s
    for (dx, dz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        a = c + R @ np.array([dx * w, 0, dz * w])
        b = c + R @ np.array([dx * w, 2 * w, dz * w])
        out.append(Cap(a, b, 0.04 * s, (150, 104, 60), 0.1))
    for yy in (0.06, 0.5, 0.94):
        for (p0, p1) in (((-1, -1), (1, -1)), ((-1, 1), (1, 1)), ((-1, -1), (-1, 1)), ((1, -1), (1, 1))):
            a = c + R @ np.array([p0[0] * w, yy * 2 * w, p0[1] * w])
            b = c + R @ np.array([p1[0] * w, yy * 2 * w, p1[1] * w])
            out.append(Cap(a, b, 0.035 * s, (196, 146, 86), 0.1))
    out.append(Ell(c + R @ np.array([0, 2 * w, 0]), R @ np.diag([w, 0.03, w]), (176, 126, 72), 0.1))
    return out


def mud_pool(cx, cz, rx, rz):
    return [Ell((cx, -0.01, cz), np.diag([rx + 0.25, 0.04, rz + 0.25]), (120, 96, 66), 0.1),
            Ell((cx, 0.02, cz), np.diag([rx, 0.035, rz]), (150, 112, 74), 0.7)]
