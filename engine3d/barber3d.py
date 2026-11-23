"""3D-005 kit "Half a Mane": cliff-top barber shop, sunflower valley with a beehive, sheep meadow, nest tree grove,
royal portrait rock at sunset.

rock_ledge, cliff_rim, far_valley, barber_hut, barber_pole, barber_chair, mirror, poster, cape_fly (flying cape), hair_tuft,
sunflower, beehive, bee, fence, haystack, wool_puff, nest_tree, nest, egg, throne, gold_frame, tripod_cam, lantern, flash,
petal, sparkle_ring; skies SKY_CLIFF / SKY_VALLEY / SKY_MEADOW / SKY_LATE / SKY_GOLDEN.
"""
import math
import numpy as np
from .render import Ell, Cap, rot_x, rot_y, rot_z

SKY_CLIFF = ((110, 176, 240), (226, 240, 252))
SKY_VALLEY = ((120, 190, 246), (250, 240, 200))
SKY_MEADOW = ((130, 196, 244), (236, 246, 236))
SKY_LATE = ((150, 170, 230), (252, 214, 170))
SKY_GOLDEN = ((96, 80, 160), (255, 170, 100))
ROCK = (168, 150, 136)
ROCK_D = (140, 124, 112)
WOOD = (150, 100, 60)
WOOD_D = (118, 78, 46)
RED = (226, 54, 60)
GOLD = (250, 200, 50)
GRASS = (110, 186, 80)


def rock_ledge(cx, cz):
    """rocky boulders around the barber ledge + big mountains far away"""
    out = []
    for (dx, dz, rx, ry, rz, k) in ((-6.5, -4.5, 1.6, 1.3, 1.2, 0), (-4.2, -6.0, 1.3, 1.8, 1.0, 1), (5.8, -5.2, 1.8, 1.5, 1.3, 0),
                                    (7.8, -2.5, 1.2, 0.9, 1.0, 1), (-8.0, 1.5, 1.0, 0.7, 0.9, 1), (8.4, 2.5, 1.1, 0.6, 0.8, 0)):
        out.append(Ell((cx + dx, 0.0, cz + dz), np.diag([rx, ry, rz]), ROCK if k else ROCK_D, 0.15))
    for (dx, dz, r, h, col) in ((-40, -70, 26, 30, (130, 150, 186)), (5, -85, 34, 40, (120, 142, 180)), (45, -72, 28, 32, (136, 156, 190)),
                                (-90, -80, 30, 26, (140, 160, 196))):
        out.append(Cap((cx + dx, -2, cz + dz), (cx + dx, h, cz + dz), r, col, 0.05, r2=1.5))
        out.append(Cap((cx + dx, h * 0.62, cz + dz + r * 0.25), (cx + dx, h + 0.4, cz + dz + 0.2), r * 0.4, (246, 250, 255), 0.1, r2=1.2))
    return out


def cliff_rim(cx, cz, x0, x1):
    """the edge of the ledge: a row of low rocks + a few tufts of grass; beyond it the valley far below (green + yellow)"""
    out = []
    n = int((x1 - x0) / 0.9)
    for i in range(n):
        x = x0 + i * 0.9 + 0.3 * math.sin(i * 2.1)
        out.append(Ell((cx + x, 0.0, cz - 0.2 * math.cos(i * 1.7)), np.diag([0.55, 0.32 + 0.1 * (i % 2), 0.4]), ROCK if i % 2 else ROCK_D, 0.15))
    return out


def far_valley(cx, cz, dist=26.0):
    """the valley far below the cliff: green fields + a yellow sunflower patch + tiny trees (sunk below the ground line)"""
    out = [Ell((cx, -6.0, cz - dist - 30), np.diag([80, 6.2, 30]), (120, 184, 96), 0.0),
           Ell((cx + 8, -5.7, cz - dist - 6), np.diag([9, 6.0, 4]), (250, 206, 50), 0.0),
           Ell((cx - 14, -5.6, cz - dist - 12), np.diag([10, 6.0, 5]), (150, 200, 110), 0.0)]
    for k in range(9):
        x = cx - 30 + k * 7.5
        z = cz - dist - 14 - 6 * math.sin(k * 1.3)
        out.append(Ell((x, 0.6, z), np.eye(3) * 1.4, (80, 150, 70), 0.05))
    return out


def barber_pole(x, z, t=0.0, h=1.8):
    """red-white-blue spiral pole; the stripes turn with time"""
    out = [Cap((x, 0, z), (x, h, z), 0.12, (250, 250, 252), 0.6),
           Ell((x, h + 0.08, z), np.diag([0.15, 0.08, 0.15]), GOLD, 0.8), Ell((x, 0.06, z), np.diag([0.16, 0.06, 0.16]), GOLD, 0.8)]
    for k in range(9):
        y = 0.15 + k * 0.18
        a = k * 1.1 + t * 3
        for j, col in ((0, RED), (1, (60, 110, 220))):
            aa = a + j * math.pi
            out.append(Ell((x + 0.11 * math.sin(aa), y, z + 0.11 * math.cos(aa)), np.diag([0.04, 0.06, 0.04]), col, 0.5))
    return out


def barber_hut(x, z, yaw=0.0):
    """small wooden hut with a red-white striped awning; front faces +z (rotated by yaw)"""
    R = rot_y(yaw)

    def L(v):
        return np.array([x, 0, z]) + R @ np.asarray(v, float)
    out = [Ell(L((0, 1.2, 0)), R @ np.diag([1.8, 1.25, 1.2]), (210, 160, 110), 0.15, ((0, -1, 0), -0.98)),
           Ell(L((0, 1.25, 0)), R @ np.diag([1.75, 1.2, 1.15]), (200, 150, 100), 0.15)]
    for k in range(5):                                     # log lines
        out.append(Cap(L((-1.6, 0.35 + 0.45 * k, 1.0 - 0.06 * k)), L((1.6, 0.35 + 0.45 * k, 1.0 - 0.06 * k)), 0.06, WOOD_D, 0.1))
    out.append(Ell(L((0, 2.55, 0)), R @ np.diag([2.1, 0.55, 1.5]), (180, 80, 60), 0.2))       # roof
    for k in range(7):                                     # striped awning over the front
        col = RED if k % 2 == 0 else (250, 250, 250)
        xx = -1.5 + k * 0.5
        out.append(Cap(L((xx, 2.25, 1.15)), L((xx, 1.95, 1.75)), 0.25, col, 0.2))
    out.append(Ell(L((0, 0.95, 1.12)), R @ np.diag([0.5, 0.85, 0.05]), WOOD_D, 0.2))           # door
    out.append(Ell(L((0.32, 0.95, 1.17)), R @ np.diag([0.05, 0.05, 0.03]), GOLD, 0.8))
    for s_ in (-1, 1):                                     # windows
        out.append(Ell(L((s_ * 1.05, 1.35, 1.1)), R @ np.diag([0.32, 0.28, 0.05]), (170, 220, 250), 0.9))
        out.append(Ell(L((s_ * 1.05, 1.35, 1.12)), R @ np.diag([0.35, 0.04, 0.04]), WOOD_D, 0.2))
    return out


def poster(x, y, z, yaw=0.0, s=1.0):
    """the goal poster: a lion with a full mane in a gold frame + a setting sun + a crown (no words needed)"""
    R = rot_y(yaw)

    def L(v):
        return np.array([x, y, z]) + R @ (np.asarray(v, float) * s)
    out = [Ell(L((0, 0, 0)), R @ np.diag([0.55 * s, 0.7 * s, 0.03 * s]), (252, 244, 220), 0.2),
           Ell(L((0, 0, 0.01)), R @ np.diag([0.58 * s, 0.73 * s, 0.02 * s]), (200, 70, 60), 0.2, ((0, 0, -1), 0.0)),
           Ell(L((0, 0.08, 0.035)), R @ np.diag([0.34 * s, 0.38 * s, 0.01 * s]), GOLD, 0.8),       # gold frame
           Ell(L((0, 0.08, 0.045)), R @ np.diag([0.27 * s, 0.31 * s, 0.01 * s]), (250, 200, 150), 0.2)]
    for i in range(12):                                    # tiny lion: mane ring + face
        a = 2 * math.pi * i / 12
        out.append(Ell(L((0.16 * math.sin(a), 0.1 + 0.18 * math.cos(a), 0.06)), R @ np.diag([0.07 * s, 0.07 * s, 0.01 * s]), (186, 92, 36), 0.1))
    out.append(Ell(L((0, 0.1, 0.07)), R @ np.diag([0.11 * s, 0.12 * s, 0.01 * s]), (230, 170, 74), 0.1))
    for s2 in (-1, 1):
        out.append(Ell(L((s2 * 0.04, 0.13, 0.08)), R @ np.diag([0.018 * s, 0.022 * s, 0.005 * s]), (34, 26, 30), 0.1))
    out.append(Ell(L((0, 0.08, 0.08)), R @ np.diag([0.025 * s, 0.018 * s, 0.005 * s]), (120, 58, 52), 0.1))
    for k in range(3):                                     # crown on the tiny lion
        out.append(Cap(L((-0.07 + 0.07 * k, 0.33, 0.07)), L((-0.07 + 0.07 * k, 0.4, 0.07)), 0.02 * s, GOLD, 0.8, r2=0.006 * s))
    out.append(Ell(L((0, -0.45, 0.04)), R @ np.diag([0.2 * s, 0.11 * s, 0.01 * s]), (255, 140, 60), 0.0, ((0, -1, 0), 0.0), True))   # sunset
    out.append(Ell(L((0, -0.52, 0.05)), R @ np.diag([0.42 * s, 0.02 * s, 0.01 * s]), (120, 80, 60), 0.1))
    return out


def barber_chair(x, z, yaw=0.0):
    R = rot_y(yaw)

    def L(v):
        return np.array([x, 0, z]) + R @ np.asarray(v, float)
    return [Cap(L((0, 0, 0)), L((0, 0.38, 0)), 0.07, (190, 194, 204), 0.8), Ell(L((0, 0.04, 0)), R @ np.diag([0.32, 0.04, 0.32]), (190, 194, 204), 0.8),
            Ell(L((0, 0.45, 0.02)), R @ np.diag([0.42, 0.1, 0.38]), (200, 40, 50), 0.4),
            Ell(L((0, 0.95, -0.32)), R @ np.diag([0.4, 0.5, 0.09]), (200, 40, 50), 0.4),
            Cap(L((-0.42, 0.62, -0.25)), L((-0.42, 0.62, 0.3)), 0.05, (190, 194, 204), 0.8),
            Cap(L((0.42, 0.62, -0.25)), L((0.42, 0.62, 0.3)), 0.05, (190, 194, 204), 0.8)]


def mirror(x, z, yaw=0.0, crack=False):
    """standing mirror on a wooden stand, facing +z rotated by yaw"""
    R = rot_y(yaw)

    def L(v):
        return np.array([x, 0, z]) + R @ np.asarray(v, float)
    out = [Cap(L((-0.4, 0, 0)), L((-0.4, 1.0, 0)), 0.04, WOOD, 0.2), Cap(L((0.4, 0, 0)), L((0.4, 1.0, 0)), 0.04, WOOD, 0.2),
           Ell(L((0, 1.45, 0)), R @ np.diag([0.48, 0.62, 0.05]), WOOD, 0.3),
           Ell(L((0, 1.45, 0.02)), R @ np.diag([0.42, 0.56, 0.04]), (200, 230, 246), 1.0)]
    out.append(Ell(L((-0.15, 1.65, 0.05)), R @ np.diag([0.06, 0.18, 0.01]), (250, 252, 255), 0.0, None, True))
    return out


def cape_fly(t, t0, p0, life=2.4):
    """the barber cape flying away in the wind: flapping white sheet with blue stripes"""
    if not (t0 <= t < t0 + life):
        return []
    u = (t - t0) / life
    p = np.asarray(p0, float) + np.array([-6.0 * u, 3.5 * u + 0.6 * math.sin(u * 9), -5.0 * u])
    a = t * 9
    R = rot_z(0.6 * math.sin(a)) @ rot_x(0.5 * math.cos(a * 0.7))
    out = [Ell(p, R @ np.diag([0.55, 0.05, 0.45]), (250, 250, 252), 0.3)]
    for k in (-1, 0, 1):
        out.append(Ell(p + R @ np.array([k * 0.25, 0.03, 0]), R @ np.diag([0.04, 0.03, 0.42]), (90, 150, 230), 0.3))
    return out


def hair_tuft(p, ang=0.0, s=1.0, col=(186, 92, 36)):
    R = rot_z(ang) @ rot_x(ang * 0.7)
    return [Ell(p, R @ np.diag([0.08 * s, 0.05 * s, 0.07 * s]), col, 0.15)]


def sunflower(x, z, h=2.4, face=0.0, sway=0.0, petals=13, gone=()):
    """giant sunflower: stem, two leaves, a big brown disc with yellow petals (face = yaw the flower looks to)"""
    top = np.array([x + sway, h, z])
    out = [Cap((x, 0, z), top, 0.05, (70, 140, 50), 0.2)]
    for s_ in (-1, 1):
        lc = np.array([x + s_ * 0.22, h * 0.45 + s_ * 0.1, z])
        out.append(Ell(lc, rot_z(-s_ * 0.6) @ np.diag([0.26, 0.07, 0.14]), (80, 160, 60), 0.2))
    R = rot_y(face)
    fw = R @ np.array([0, 0, 1.0])
    out.append(Ell(top + fw * 0.06, R @ np.diag([0.24, 0.24, 0.07]), (120, 76, 40), 0.2))
    for k in range(petals):
        if k in gone:
            continue
        a = 2 * math.pi * k / petals
        d = R @ np.array([math.cos(a), math.sin(a), 0])
        out.append(Cap(top + fw * 0.05 + d * 0.22, top + fw * 0.03 + d * 0.46, 0.065, (255, 206, 40), 0.3, r2=0.025))
    return out


def beehive(x, y, z):
    out = [Cap((x, 0, z), (x, y + 0.4, z), 0.06, WOOD, 0.2), Cap((x, y + 0.4, z), (x + 0.45, y + 0.4, z), 0.04, WOOD, 0.2),
           Cap((x + 0.4, y + 0.4, z), (x + 0.4, y + 0.22, z), 0.012, (90, 70, 50), 0.1)]
    for k in range(4):
        out.append(Ell((x + 0.4, y + 0.12 - 0.13 * k, z), np.diag([0.2 - 0.025 * abs(k - 1.5), 0.08, 0.2 - 0.025 * abs(k - 1.5)]), (240, 196, 90) if k % 2 else (226, 176, 70), 0.3))
    out.append(Ell((x + 0.4, -0.25 + y, z + 0.16), np.diag([0.05, 0.05, 0.03]), (60, 40, 30), 0.1))
    return out


def bee(p, t=0.0, k=0):
    p = np.asarray(p, float)
    w = 0.6 * math.sin(t * 60 + k)
    return [Ell(p, np.diag([0.06, 0.045, 0.045]), (255, 210, 40), 0.4),
            Ell(p + np.array([0.0, 0.0, 0.0]), np.diag([0.02, 0.047, 0.047]), (40, 30, 30), 0.3),
            Ell(p + np.array([0, 0.05, 0]), rot_x(w) @ np.diag([0.035, 0.012, 0.025]), (230, 240, 255), 0.9)]


def fence(x0, x1, z, h=0.8):
    out = []
    n = int((x1 - x0) / 1.1) + 1
    for i in range(n):
        x = x0 + i * 1.1
        out.append(Cap((x, 0, z), (x, h, z), 0.06, (176, 132, 84), 0.15))
    for y in (0.35, 0.65):
        out.append(Cap((x0, y * h / 0.8, z), (x0 + (n - 1) * 1.1, y * h / 0.8, z), 0.04, (190, 146, 96), 0.15))
    return out


def haystack(x, z, r=1.0, burst=0.0):
    col = (236, 200, 100)
    out = [Ell((x, r * 0.55, z), np.diag([r, r * 0.8, r]), col, 0.1), Ell((x, r * 1.15, z), np.diag([r * 0.65, r * 0.45, r * 0.65]), (226, 190, 90), 0.1)]
    for k in range(10):
        a = k * 2.3
        p = np.array([x + math.cos(a) * r * 0.85, r * (0.3 + 0.08 * (k % 4)), z + math.sin(a) * r * 0.85])
        out.append(Cap(p, p + np.array([math.cos(a) * 0.2, 0.05, math.sin(a) * 0.2]), 0.012, (220, 186, 90), 0.1))
    return out


def straw_burst(t, t0, p, n=14, life=1.2):
    if not (t0 <= t < t0 + life):
        return []
    u = (t - t0) / life
    out = []
    p = np.asarray(p, float)
    for k in range(n):
        a = k * 2.4
        v = np.array([math.cos(a) * 1.4, 2.2 + 0.4 * (k % 3), math.sin(a) * 1.2])
        q = p + v * u - np.array([0, 4.0 * u * u, 0])
        if q[1] < 0.02:
            q[1] = 0.02
        out.append(Cap(q, q + rot_y(a + t * 5) @ np.array([0.18, 0.05, 0]), 0.012, (236, 206, 110), 0.15))
    return out


def wool_puff(p, s=1.0):
    p = np.asarray(p, float)
    return [Ell(p, np.eye(3) * 0.11 * s, (252, 252, 248), 0.1), Ell(p + np.array([0.08 * s, 0.04 * s, 0]), np.eye(3) * 0.08 * s, (244, 244, 240), 0.1)]


def nest(p, s=1.0, eggs=0):
    p = np.asarray(p, float)
    out = []
    for i in range(14):
        a = 2 * math.pi * i / 14
        q = p + np.array([math.cos(a) * 0.22 * s, 0.03 * math.sin(a * 3), math.sin(a) * 0.22 * s])
        out.append(Cap(q, p + np.array([math.cos(a + 0.8) * 0.22 * s, 0.05, math.sin(a + 0.8) * 0.22 * s]), 0.045 * s, (150, 104, 60), 0.15))
    out.append(Ell(p + np.array([0, -0.01, 0]), np.diag([0.19 * s, 0.06 * s, 0.19 * s]), (120, 84, 50), 0.15))
    for k in range(eggs):
        out += egg(p + np.array([0.0 + 0.06 * k, 0.08, 0.0]), 1.0)
    return out


def egg(p, s=1.0, wob=0.0, crack=0.0):
    p = np.asarray(p, float)
    out = [Ell(p, rot_z(wob) @ np.diag([0.075 * s, 0.1 * s, 0.075 * s]), (250, 246, 232), 0.4)]
    if crack > 0:
        for k in range(4):
            a = -0.6 + 0.4 * k
            q = p + rot_z(wob) @ np.array([0.07 * math.sin(a) * s, 0.02 * s + 0.02 * (k % 2), 0.07 * s])
            out.append(Cap(q, q + rot_z(wob) @ np.array([0.03 * s, 0.025 * (1 if k % 2 else -1) * s, 0]), 0.005, (110, 90, 70), 0.1))
    return out


def nest_tree(x, z, h=3.2, branch_y=1.75, side=1.0):
    """a broad shady tree with one low branch reaching sideways (side = +1 / -1 in x)"""
    out = [Cap((x, -0.2, z), (x + 0.05, h, z), 0.34, (120, 84, 58), 0.1),
           Cap((x, branch_y - 0.2, z), (x + side * 1.5, branch_y, z + 0.35), 0.1, (120, 84, 58), 0.1, r2=0.06)]
    for i, (dx, dy, dz, r) in enumerate(((0, h + 0.8, 0, 1.3), (-1.1, h + 0.45, 0.1, 1.0), (1.1, h + 0.5, 0.2, 1.05), (0.2, h + 1.5, -0.3, 0.95))):
        out.append(Ell((x + dx, dy, z + dz), np.eye(3) * r, ((66, 150, 66), (82, 166, 72), (74, 158, 70), (92, 176, 78))[i], 0.1))
    return out


def throne(x, z, yaw=0.0):
    """a rock throne with a red cushion and gold knobs"""
    R = rot_y(yaw)

    def L(v):
        return np.array([x, 0, z]) + R @ np.asarray(v, float)
    return [Ell(L((0, 0.25, 0)), R @ np.diag([0.75, 0.3, 0.6]), ROCK, 0.15),
            Ell(L((0, 1.0, -0.5)), R @ np.diag([0.75, 0.9, 0.22]), ROCK_D, 0.15),
            Ell(L((0, 0.56, 0.05)), R @ np.diag([0.6, 0.08, 0.48]), (200, 40, 60), 0.3),
            Ell(L((-0.62, 1.75, -0.5)), R @ np.diag([0.12, 0.12, 0.12]), GOLD, 0.8),
            Ell(L((0.62, 1.75, -0.5)), R @ np.diag([0.12, 0.12, 0.12]), GOLD, 0.8),
            Ell(L((0, 1.92, -0.5)), R @ np.diag([0.16, 0.16, 0.12]), GOLD, 0.8)]


def gold_frame(x, z, yaw=0.0, w=3.4, h=2.2, y0=0.9):
    """a huge empty golden picture frame on two legs (everybody stands behind it for the portrait)"""
    R = rot_y(yaw)

    def L(v):
        return np.array([x, 0, z]) + R @ np.asarray(v, float)
    out = []
    corners = [(-w / 2, y0), (w / 2, y0), (w / 2, y0 + h), (-w / 2, y0 + h)]
    for i in range(4):
        a, b = corners[i], corners[(i + 1) % 4]
        out.append(Cap(L((a[0], a[1], 0)), L((b[0], b[1], 0)), 0.09, GOLD, 0.85))
    for (cx, cy) in corners:
        out.append(Ell(L((cx, cy, 0)), R @ np.eye(3) * 0.15, (255, 214, 80), 0.9))
    for s_ in (-1, 1):
        out.append(Cap(L((s_ * w / 2, 0, -0.1)), L((s_ * w / 2, y0, 0)), 0.06, WOOD, 0.2))
    return out


def tripod_cam(x, z, yaw=0.0, flash=False):
    R = rot_y(yaw)

    def L(v):
        return np.array([x, 0, z]) + R @ np.asarray(v, float)
    out = []
    for a in (0, 2.1, 4.2):
        out.append(Cap(L((0.3 * math.sin(a), 0, 0.3 * math.cos(a))), L((0, 1.0, 0)), 0.025, (60, 60, 66), 0.4))
    out += [Ell(L((0, 1.15, 0)), R @ np.diag([0.22, 0.16, 0.16]), (44, 44, 52), 0.6),
            Ell(L((0, 1.15, 0.17)), R @ np.diag([0.09, 0.09, 0.08]), (90, 90, 100), 0.9),
            Ell(L((0, 1.15, 0.24)), R @ np.diag([0.065, 0.065, 0.02]), (120, 170, 230), 0.95),
            Ell(L((0.12, 1.33, 0)), R @ np.diag([0.06, 0.04, 0.05]), (250, 250, 250) if flash else (210, 210, 220), 0.0 if flash else 0.8, None, flash)]
    return out


def lantern(x, z, h=1.6, t=0.0):
    fl = 0.9 + 0.1 * math.sin(t * 7 + x)
    return [Cap((x, 0, z), (x, h, z), 0.04, WOOD_D, 0.2),
            Ell((x, h + 0.15, z), np.diag([0.13, 0.17, 0.13]) * fl, (255, 200, 110), 0.0, None, True),
            Ell((x, h + 0.34, z), np.diag([0.15, 0.04, 0.15]), WOOD_D, 0.2)]


def petal(p, ang=0.0):
    p = np.asarray(p, float)
    return [Cap(p, p + rot_z(ang) @ rot_y(ang * 1.3) @ np.array([0.16, 0, 0]), 0.045, (255, 206, 40), 0.3, r2=0.018)]


def flash(t, t0, p, life=0.35):
    """camera flash burst (a bright glowing ball that shrinks)"""
    if not (t0 <= t < t0 + life):
        return []
    u = (t - t0) / life
    return [Ell(np.asarray(p, float), np.eye(3) * (0.16 * (1 - u) + 0.03), (255, 255, 240), 0.0, None, True)]


def grass_tufts(cx, cz, n=30, area=8.0, seed=0, col=(90, 170, 60)):
    out = []
    for k in range(n):
        a = math.sin(k * 12.9898 + seed) * 43758.5453
        b = math.sin(k * 78.233 + seed) * 12345.678
        x = cx + (a - math.floor(a) - 0.5) * area * 2
        z = cz + (b - math.floor(b) - 0.5) * area
        for j in (-1, 0, 1):
            out.append(Cap((x, 0, z), (x + 0.05 * j, 0.18 + 0.05 * (k % 3), z + 0.03 * j), 0.02, col, 0.1, r2=0.004))
    return out
