"""3D-003 kit: underground world - the rabbit's burrow home, mole tunnels with glowing worms, the fox den, mole holes.
Underground trick: the sky gradient is a dark earth colour, so above the camera it reads as the dirt ceiling.
"""
import math
import numpy as np
from .render import Ell, Cap, rot_x, rot_y, rot_z
from . import world3d as W

DIRT = (150, 108, 72)
DIRT_D = (118, 84, 56)
DIRT_L = (176, 132, 90)
ROOT = (176, 136, 96)
WOOD = (160, 112, 70)
WOOD_D = (126, 86, 52)
SKY_UNDER = ((70, 48, 34), (120, 88, 60))
SKY_DEN = ((130, 76, 52), (210, 140, 96))
SKY_TUNNEL = ((40, 30, 26), (84, 62, 46))


def dirt_wall(cx, cz, R, a0, a1, h=3.2, n=14, seed=1, cols=(DIRT, DIRT_D, DIRT_L), size=1.25):
    """an arc of big overlapping dirt blobs = curved underground wall, angles in degrees (0 = +x, 90 = -z)"""
    rnd = np.random.RandomState(seed)
    out = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / max(1, n - 1))
        for row, y in enumerate((0.55, 1.6, 2.65)):
            if y > h:
                continue
            rr = size * (0.9 + 0.25 * rnd.rand())
            x = cx + math.cos(a) * (R + 0.25 * rnd.rand() + row * 0.1)
            z = cz - math.sin(a) * (R + 0.25 * rnd.rand() + row * 0.1)
            out.append(Ell((x, y, z), np.diag([rr, rr * 0.75, rr]), cols[(i + row) % len(cols)], 0.06))
    return out


def roots(spots, y_top=3.6):
    out = []
    for k, (x, z, L) in enumerate(spots):
        p = np.array([x, y_top, z])
        for i in range(4):
            q_ = p + np.array([0.05 * math.sin(k + i), -L / 4, 0.04 * math.cos(k * 2 + i)])
            out.append(Cap(p, q_, 0.05 - 0.009 * i, ROOT, 0.1))
            p = q_
    return out


def lantern(x, y, z, glow=(255, 214, 120)):
    return [Cap((x, y + 0.2, z), (x, y + 1.4, z), 0.012, (80, 60, 40), 0.1),
            Ell((x, y + 0.17, z), np.diag([0.09, 0.04, 0.09]), (90, 70, 50), 0.4),
            Ell((x, y, z), np.diag([0.13, 0.16, 0.13]), glow, 0.0, None, True),
            Ell((x, y - 0.17, z), np.diag([0.08, 0.03, 0.08]), (90, 70, 50), 0.4)]


def armchair(x, z, yaw=0.0, col=(196, 70, 70), tilt=0.0, y=0.0):
    R = rot_y(yaw) @ rot_x(tilt)
    c = np.array([x, y, z])
    P = lambda v: c + R @ np.array(v)
    out = [Ell(P((0, 0.3, 0)), R @ np.diag([0.55, 0.28, 0.48]), col, 0.2),
           Ell(P((0, 0.75, -0.38)), R @ np.diag([0.55, 0.5, 0.16]), col, 0.2),
           Ell(P((0, 0.47, 0.04)), R @ np.diag([0.42, 0.08, 0.36]), (230, 200, 160), 0.2)]
    for s_ in (-1, 1):
        out.append(Ell(P((s_ * 0.52, 0.55, -0.02)), R @ np.diag([0.12, 0.14, 0.42]), col, 0.2))
    return out


def table(x, z, top=(196, 150, 100), h=0.62, r=0.5):
    return [Cap((x, 0.0, z), (x, h - 0.05, z), 0.09, WOOD_D, 0.1),
            Ell((x, 0.05, z), np.diag([0.3, 0.05, 0.3]), WOOD_D, 0.1),
            Ell((x, h, z), np.diag([r, 0.05, r]), top, 0.25)]


def teapot(x, y, z, col=(110, 170, 210)):
    return [Ell((x, y + 0.12, z), np.diag([0.13, 0.11, 0.13]), col, 0.6),
            Ell((x, y + 0.23, z), np.diag([0.06, 0.03, 0.06]), col, 0.6),
            Cap((x + 0.1, y + 0.1, z), (x + 0.22, y + 0.2, z), 0.025, col, 0.6),
            Cap((x - 0.11, y + 0.16, z), (x - 0.17, y + 0.08, z), 0.02, col, 0.6)]


def carrot_cake(x, y, z, s=1.0, slices=0):
    out = [Ell((x, y + 0.08 * s, z), np.diag([0.17 * s, 0.09 * s, 0.17 * s]), (240, 160, 70), 0.3),
           Ell((x, y + 0.16 * s, z), np.diag([0.165 * s, 0.035 * s, 0.165 * s]), (252, 246, 240), 0.4)]
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        out.append(Cap((x + math.cos(a) * 0.09 * s, y + 0.2 * s, z + math.sin(a) * 0.09 * s),
                       (x + math.cos(a) * 0.09 * s, y + 0.26 * s, z + math.sin(a) * 0.09 * s), 0.018 * s, (250, 130, 40), 0.3, r2=0.006 * s))
    return out


def bed(x, z, yaw=0.0, lift=0.0, tilt=0.0):
    R = rot_y(yaw) @ rot_z(tilt)
    c = np.array([x, lift, z])
    P = lambda v: c + R @ np.array(v)
    out = [Ell(P((0, 0.22, 0)), R @ np.diag([0.55, 0.16, 1.0]), WOOD, 0.2),
           Ell(P((0, 0.4, 0.05)), R @ np.diag([0.52, 0.1, 0.92]), (240, 236, 220), 0.2),
           Ell(P((0, 0.47, 0.25)), R @ np.diag([0.53, 0.07, 0.66]), (90, 140, 210), 0.2),
           Ell(P((0, 0.6, -1.0)), R @ np.diag([0.55, 0.42, 0.08]), WOOD_D, 0.2)]
    return out


def pillow(p, R=None):
    R = np.eye(3) if R is None else R
    return [Ell(p, R @ np.diag([0.3, 0.09, 0.2]), (252, 250, 244), 0.2)]


def bathtub(x, z, water=1.0):
    """open-top tub: the shell is clipped at the rim, white inner floor + water surface inside"""
    out = [Ell((x, 0.36, z), np.diag([0.78, 0.4, 0.5]), (240, 244, 248), 0.6, ((0, -1, 0), -0.5)),
           Ell((x, 0.1, z), np.diag([0.6, 0.02, 0.36]), (226, 232, 238), 0.4)]
    for k in range(16):                     # rolled rim
        a0, a1 = k * math.pi / 8, (k + 1) * math.pi / 8
        out.append(Cap((x + 0.68 * math.cos(a0), 0.56, z + 0.435 * math.sin(a0)), (x + 0.68 * math.cos(a1), 0.56, z + 0.435 * math.sin(a1)),
                       0.045, (250, 252, 252), 0.6))
    for s_ in (-1, 1):
        out.append(Cap((x + s_ * 0.5, 0.0, z - 0.25), (x + s_ * 0.5, 0.1, z - 0.25), 0.05, (210, 170, 70), 0.6))
        out.append(Cap((x + s_ * 0.5, 0.0, z + 0.25), (x + s_ * 0.5, 0.1, z + 0.25), 0.05, (210, 170, 70), 0.6))
    if water > 0.02:
        out.append(Ell((x, 0.12 + 0.38 * water, z), np.diag([0.62 - 0.12 * (1 - water), 0.02, 0.38 - 0.08 * (1 - water)]), (140, 200, 236), 0.9))
        if water > 0.6:
            for k in range(7):
                a = k * 0.9
                out.append(Ell((x + math.cos(a) * 0.38, 0.12 + 0.38 * water + 0.02, z + math.sin(a) * 0.2), np.eye(3) * (0.06 + 0.025 * (k % 2)),
                               (250, 252, 255), 0.7))
    else:
        out.append(Ell((x + 0.1, 0.115, z), np.diag([0.1, 0.01, 0.08]), (26, 18, 14), 0.0))
    return out


def duck(p, s=1.0):
    p = np.asarray(p, float)
    return [Ell(p, np.diag([0.08, 0.06, 0.1]) * s, (250, 216, 40), 0.6),
            Ell(p + np.array([0, 0.07, 0.06]) * s, np.eye(3) * 0.045 * s, (250, 216, 40), 0.6),
            Ell(p + np.array([0, 0.065, 0.11]) * s, np.diag([0.025, 0.012, 0.03]) * s, (250, 140, 40), 0.6)]


def stove(x, z, pot=True, fire=True):
    out = [Ell((x, 0.4, z), np.diag([0.45, 0.4, 0.38]), (90, 90, 96), 0.4),
           Ell((x, 0.8, z), np.diag([0.42, 0.04, 0.36]), (60, 60, 66), 0.5),
           Cap((x + 0.25, 0.8, z - 0.2), (x + 0.25, 1.9, z - 0.25), 0.08, (70, 70, 76), 0.3)]
    if fire:
        out.append(Ell((x, 0.32, z + 0.33), np.diag([0.18, 0.1, 0.06]), (255, 160, 60), 0.0, None, True))
    if pot:
        out += [Cap((x - 0.05, 0.84, z), (x - 0.05, 1.0, z), 0.17, (180, 70, 50), 0.6),
                Ell((x - 0.05, 1.0, z), np.diag([0.16, 0.02, 0.16]), (230, 160, 60), 0.4)]
    return out


def pot_item(p):
    p = np.asarray(p, float)
    return [Cap(p, p + np.array([0, 0.16, 0]), 0.17, (180, 70, 50), 0.6)]


def cupboard(x, z, yaw=0.0):
    R = rot_y(yaw)
    c = np.array([x, 0, z])
    P = lambda v: c + R @ np.array(v)
    out = [Ell(P((0, 0.9, 0)), R @ np.diag([0.55, 0.92, 0.3]), WOOD, 0.2)]
    for s_ in (-1, 1):
        out.append(Ell(P((s_ * 0.24, 0.95, 0.24)), R @ np.diag([0.22, 0.6, 0.06]), (180, 130, 84), 0.2))
        out.append(Ell(P((s_ * 0.06, 0.95, 0.3)), R @ np.eye(3) * 0.03, (220, 180, 80), 0.8))
    return out


def round_door(x, y, z, yaw=0.0, r=0.75):
    R = rot_y(yaw)
    c = np.array([x, y, z])
    out = [Ell(c, R @ np.diag([r, r, 0.08]), (170, 120, 70), 0.2),
           Ell(c + R @ np.array([0, 0, 0.06]), R @ np.diag([r * 0.82, r * 0.82, 0.05]), (196, 146, 90), 0.2),
           Ell(c + R @ np.array([r * 0.55, 0, 0.12]), np.eye(3) * 0.06, (230, 190, 80), 0.8)]
    return out


def frame_pic(x, y, z, yaw=0.0):
    """framed carrot picture on the wall"""
    R = rot_y(yaw)
    c = np.array([x, y, z])
    out = [Ell(c, R @ np.diag([0.38, 0.3, 0.04]), (200, 160, 70), 0.6),
           Ell(c + R @ np.array([0, 0, 0.03]), R @ np.diag([0.31, 0.24, 0.03]), (250, 240, 220), 0.2)]
    out.append(Cap(c + R @ np.array([-0.12, -0.1, 0.07]), c + R @ np.array([0.12, 0.1, 0.07]), 0.05, (250, 140, 40), 0.3, r2=0.015))
    out.append(Cap(c + R @ np.array([0.12, 0.1, 0.07]), c + R @ np.array([0.18, 0.18, 0.07]), 0.02, (90, 170, 70), 0.2))
    return out


def hole(x, z, r=0.42, rim=True):
    out = [Ell((x, 0.004, z), np.diag([r, 0.01, r * 0.9]), (26, 18, 14), 0.0)]
    if rim:
        for k in range(9):
            a = k * 2 * math.pi / 9 + 0.3
            out.append(Ell((x + math.cos(a) * r * 1.1, 0.02, z + math.sin(a) * r), np.diag([0.17, 0.09, 0.14]) * (0.9 + 0.2 * (k % 2)),
                           DIRT_L if k % 2 else DIRT, 0.05))
    return out


def dirt_spray(t, t0, x, z, big=1.0, life=1.2, n=14, col=DIRT_L, y0=0.1):
    """clods of dirt flying up and falling back (mole bursting out)"""
    u = t - t0
    if u < 0 or u > life:
        return []
    out = []
    for k in range(n):
        a = k * 2.399
        sp = (0.8 + 0.6 * ((k * 37) % 10) / 10) * big
        vx, vz = math.cos(a) * sp * 0.9, math.sin(a) * sp * 0.6
        vy = (3.0 + 1.5 * ((k * 13) % 7) / 7) * big
        y = y0 + vy * u - 4.9 * u * u
        if y < 0.02:
            y = 0.02
        out.append(Ell((x + vx * u, y, z + vz * u), np.diag([1.0, 0.75, 0.9]) * (0.025 + 0.018 * (k % 3)) * big, col if k % 3 else DIRT_D, 0.05))
    return out


def mound(x, z, h, r=0.5):
    if h <= 0.01:
        return []
    return [Ell((x, 0.0, z), np.diag([r, h, r * 0.9]), DIRT_L, 0.05), Ell((x + 0.15, h * 0.6, z + 0.1), np.diag([0.12, 0.08, 0.1]), DIRT, 0.05)]


def worm_glow(x, y, z, a=0.0, col=(150, 255, 170)):
    """a tiny glowing worm on the tunnel wall"""
    out = []
    p = np.array([x, y, z])
    for i in range(3):
        q_ = p + np.array([math.cos(a + i * 0.6) * 0.06, math.sin(a * 2 + i) * 0.02, 0.0])
        out.append(Cap(p, q_, 0.025, col, 0.0))
        p = q_
    out[-1] = Cap(out[-1].a, out[-1].b, 0.025, col, 0.0)
    return [Ell(x_.c, np.eye(3) * 0.03, col, 0.0, None, True) for x_ in out]


def tunnel(x0, x1, z, half=1.1, seed=3, cols=(DIRT_D, DIRT, (104, 76, 52))):
    """a straight tunnel along x: dirt blobs on both sides (the camera looks along it or from an opening)"""
    rnd = np.random.RandomState(seed)
    out = []
    n = int(abs(x1 - x0) / 0.9) + 1
    for i in range(n):
        x = x0 + (x1 - x0) * i / max(1, n - 1)
        for s_ in (-1,):            # back wall only (the front stays open for the camera)
            for y in (0.5, 1.5, 2.4):
                rr = 0.85 + 0.3 * rnd.rand()
                out.append(Ell((x + 0.2 * rnd.rand(), y, z + s_ * (half + 0.5 + 0.2 * rnd.rand())), np.diag([rr, rr * 0.8, rr]), cols[(i + int(y)) % 3], 0.05))
    return out


def stones(spots):
    return [Ell((x, 0.08, z), np.diag([r, r * 0.6, r * 0.8]), (140, 132, 126), 0.3) for (x, z, r) in spots]


def fireplace(x, z, yaw=0.0):
    R = rot_y(yaw)
    c = np.array([x, 0, z])
    P = lambda v: c + R @ np.array(v)
    out = []
    for k in range(9):
        a = math.pi * k / 8
        out.append(Ell(P((math.cos(a) * 0.75, 0.15 + math.sin(a) * 0.9, 0)), R @ np.diag([0.2, 0.18, 0.2]), (150, 140, 130) if k % 2 else (126, 118, 110), 0.2))
    out.append(Ell(P((0, 0.35, -0.05)), R @ np.diag([0.5, 0.4, 0.1]), (40, 24, 20), 0.0))
    out.append(Ell(P((0, 0.25, 0.05)), R @ np.diag([0.26, 0.22, 0.08]), (255, 150, 50), 0.0, None, True))
    out.append(Ell(P((0, 0.4, 0.06)), R @ np.diag([0.14, 0.18, 0.06]), (255, 220, 120), 0.0, None, True))
    return out


def plate_set(x, y, z):
    return [Ell((x, y + 0.02, z), np.diag([0.2, 0.015, 0.2]), (250, 250, 248), 0.6),
            Cap((x + 0.27, y + 0.02, z - 0.1), (x + 0.27, y + 0.02, z + 0.12), 0.012, (200, 200, 210), 0.8),
            Cap((x - 0.27, y + 0.02, z - 0.1), (x - 0.27, y + 0.02, z + 0.12), 0.012, (200, 200, 210), 0.8)]


def slide(points, w=0.32, col=(230, 200, 80)):
    """a slide chute along a polyline (round cones)"""
    out = []
    for a, b in zip(points[:-1], points[1:]):
        out.append(Cap(a, b, w, col, 0.5))
    return out
