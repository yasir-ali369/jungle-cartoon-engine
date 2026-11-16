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
