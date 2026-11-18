"""3D-004 kit: snowy mountain road, frozen lake, snowy pine forest, igloo cafe at dusk, the ice-cream truck, and a desert oasis.

pine, snowbank, mountains, road, snowman, igloo, fishing_hut, ice_hole, lake, sled, lamp, string_lights, truck, crate_box,
dunes, palm, cactus, oasis, cart (ice-cream cart with umbrella), snow_puff (burst), snowflakes, steam, footprints.
"""
import math
import numpy as np
from .render import Ell, Cap, rot_x, rot_y, rot_z

SNOW = (246, 250, 255)
SNOW_S = (222, 234, 248)
ICE = (176, 220, 245)
BARK = (110, 76, 52)
PINE = ((40, 110, 80), (48, 124, 88), (36, 100, 74))
SKY_MORNING = ((150, 196, 240), (236, 244, 252))
SKY_LAKE = ((126, 178, 232), (226, 238, 250))
SKY_AFTERNOON = ((170, 190, 230), (246, 228, 214))
SKY_DUSK = ((60, 64, 128), (232, 150, 140))
SKY_DESERT = ((96, 170, 236), (252, 226, 170))
SKY_SUNSET = ((120, 90, 160), (255, 186, 120))
SAND = (236, 200, 132)
SAND_D = (214, 170, 104)


def pine(x, z, h=3.0, snow=True, shake=0.0, seed=0):
    """a pointy snowy pine: trunk + 4 stacked skirts (flat cone tiers) with snow lying on each tier"""
    out = [Cap((x, -0.1, z), (x, h * 0.25, z), 0.12 * h / 3, BARK, 0.1)]
    for k in range(4):
        y0 = h * (0.16 + 0.2 * k)
        r = h * (0.33 - 0.07 * k)
        sx = shake * math.sin(k * 2 + seed) * (k + 1) * 0.3
        col = PINE[(k + seed) % 3]
        out.append(Ell((x + sx, y0, z), np.diag([r, r * 0.28, r]), col, 0.1))
        out.append(Cap((x + sx, y0, z), (x + sx * 1.2, y0 + h * 0.3, z), r * 0.62, col, 0.1, r2=0.015))
        if snow:
            out.append(Ell((x + sx, y0 + r * 0.2, z), np.diag([r * 0.8, r * 0.12, r * 0.8]), SNOW, 0.25))
    if snow:
        out.append(Ell((x + shake * 1.2, h * 1.02, z), np.eye(3) * h * 0.035, SNOW, 0.25))
    return out


def snowbank(x, z, rx=1.2, rz=0.7, h=0.45, col=SNOW):
    return [Ell((x, 0.0, z), np.diag([rx, h, rz]), col, 0.25),
            Ell((x + rx * 0.35, h * 0.4, z + rz * 0.2), np.diag([rx * 0.5, h * 0.7, rz * 0.6]), SNOW_S, 0.25)]


def mountains(cx, cz, spots=((-40, -60, 22, 26), (-5, -75, 30, 34), (35, -62, 24, 28), (70, -70, 28, 30), (-80, -66, 26, 24))):
    out = []
    for (dx, dz, r, h) in spots:
        out.append(Cap((cx + dx, -2, cz + dz), (cx + dx, h, cz + dz), r, (140, 160, 196), 0.05, r2=1.5))
        out.append(Cap((cx + dx, h * 0.55, cz + dz + r * 0.25), (cx + dx, h + 0.4, cz + dz + 0.2), r * 0.48, SNOW, 0.1, r2=1.2))
    return out


def road(x0, x1, z, w=1.6, col=(120, 118, 124)):
    """a snowy mountain road strip with tyre tracks (along x)"""
    out = []
    n = max(2, int((x1 - x0) / 3))
    for k in range(n):
        xa = x0 + (x1 - x0) * (k + 0.5) / n
        out.append(Ell((xa, 0.005, z), np.diag([(x1 - x0) / n * 0.62, 0.01, w]), col, 0.1))
    for s in (-1, 1):
        for k in range(n):
            xa = x0 + (x1 - x0) * (k + 0.5) / n
            out.append(Ell((xa, 0.012, z + s * w * 0.45), np.diag([(x1 - x0) / n * 0.6, 0.008, 0.12]), (98, 96, 104), 0.1))
    return out


def snowman(x, z, yaw=0.0, head=True, head_pos=None, hat=True, s=1.0):
    out = [Ell((x, 0.36 * s, z), np.eye(3) * 0.4 * s, SNOW, 0.25), Ell((x, 0.9 * s, z), np.eye(3) * 0.28 * s, SNOW, 0.25)]
    fw = np.array([math.sin(yaw), 0, math.cos(yaw)])
    sd = np.array([math.cos(yaw), 0, -math.sin(yaw)])
    for k in range(3):
        out.append(Ell(np.array([x, (0.75 + 0.12 * k) * s, z]) + fw * 0.27 * s, np.eye(3) * 0.03 * s, (40, 40, 44), 0.3))
    for sg in (-1, 1):                                     # stick arms
        a = np.array([x, 0.95 * s, z]) + sd * sg * 0.25 * s
        out.append(Cap(a, a + sd * sg * 0.45 * s + np.array([0, 0.25 * s, 0]), 0.025, BARK, 0.1))
    if head:
        hp = np.array([x, 1.33 * s, z]) if head_pos is None else np.asarray(head_pos, float)
        out.append(Ell(hp, np.eye(3) * 0.2 * s, SNOW, 0.25))
        out.append(Cap(hp + fw * 0.17 * s, hp + fw * 0.36 * s, 0.035 * s, (250, 140, 40), 0.3, r2=0.005))
        for sg in (-1, 1):
            out.append(Ell(hp + fw * 0.17 * s + sd * sg * 0.07 * s + np.array([0, 0.06 * s, 0]), np.eye(3) * 0.025 * s, (30, 30, 34), 0.5))
        if hat:
            out.append(Cap(hp + np.array([0, 0.14 * s, 0]), hp + np.array([0, 0.36 * s, 0]), 0.13 * s, (40, 40, 48), 0.4))
            out.append(Ell(hp + np.array([0, 0.15 * s, 0]), np.diag([0.22, 0.02, 0.22]) * s, (40, 40, 48), 0.4))
    return out


def igloo(x, z, r=2.0, yaw=0.0, glow=False):
    out = [Ell((x, 0.0, z), np.diag([r, r * 0.85, r]), SNOW, 0.2, ((0, 1, 0), 0.0))]
    for k in range(1, 4):                                   # brick lines
        y = r * 0.85 * k / 4.2
        rr = r * math.sqrt(max(0.0, 1 - (k / 4.2) ** 2))
        out.append(Ell((x, y, z), np.diag([rr + 0.015, 0.012, rr + 0.015]), SNOW_S, 0.1))
    fw = np.array([math.sin(yaw), 0, math.cos(yaw)])
    d = np.array([x, 0, z]) + fw * r * 0.95
    out.append(Cap(d - fw * 0.3, d + fw * 0.4, 0.55, SNOW, 0.2))
    out.append(Ell(d + fw * 0.82 + np.array([0, 0.25, 0]), np.diag([0.4, 0.5, 0.05]) @ np.eye(3), (255, 200, 110) if glow else (60, 70, 90), 0.0, None, glow))
    return out


def fishing_hut(x, z, yaw=0.0):
    R = rot_y(yaw)
    out = [Ell((x, 0.6, z), R @ np.diag([0.8, 0.6, 0.7]), (196, 70, 60), 0.2),
           Ell((x, 1.25, z), R @ np.diag([0.95, 0.2, 0.85]), SNOW, 0.2),
           Ell(np.array([x, 0.55, z]) + R @ np.array([0, 0, 0.69]), R @ np.diag([0.26, 0.45, 0.03]), (110, 60, 46), 0.2)]
    return out


def ice_hole(x, z, r=0.32):
    return [Ell((x, 0.006, z), np.diag([r + 0.08, 0.02, r + 0.08]), SNOW, 0.3),
            Ell((x, 0.015, z), np.diag([r, 0.02, r]), (30, 80, 130), 0.8)]


def lake(cx, cz, rx, rz):
    """a frozen lake: shiny blue-white ice with lighter streaks + snowy rim"""
    out = [Ell((cx, -0.01, cz), np.diag([rx + 0.5, 0.04, rz + 0.5]), SNOW, 0.2),
           Ell((cx, 0.015, cz), np.diag([rx, 0.02, rz]), ICE, 0.95)]
    for k in range(5):
        a = k * 1.3
        out.append(Ell((cx + rx * 0.5 * math.cos(a), 0.034, cz + rz * 0.45 * math.sin(a)),
                       rot_y(a) @ np.diag([rx * 0.25, 0.004, 0.06]), (226, 244, 252), 0.9))
    return out


def sled(x, y, z, yaw=0.0, col=(200, 60, 50)):
    R = rot_y(yaw)
    out = [Ell(np.array([x, y + 0.2, z]), R @ np.diag([0.3, 0.05, 0.62]), col, 0.4)]
    for s in (-1, 1):
        a = np.array([x, y + 0.04, z]) + R @ np.array([s * 0.24, 0, -0.6])
        b = np.array([x, y + 0.04, z]) + R @ np.array([s * 0.24, 0, 0.55])
        out.append(Cap(a, b, 0.02, (90, 90, 100), 0.7))
        out.append(Cap(b, b + R @ np.array([0, 0.18, 0.12]), 0.02, (90, 90, 100), 0.7))
        out.append(Cap(a + R @ np.array([0, 0.02, 0.2]), a + R @ np.array([0, 0.14, 0.2]), 0.02, (90, 90, 100), 0.7))
    return out


def lamp(x, z, h=2.4, on=True):
    return [Cap((x, 0, z), (x, h, z), 0.05, (60, 60, 70), 0.5),
            Ell((x, h + 0.1, z), np.diag([0.14, 0.18, 0.14]), (255, 226, 150) if on else (200, 200, 210), 0.0, None, on),
            Ell((x, h + 0.28, z), np.diag([0.18, 0.04, 0.18]), (60, 60, 70), 0.5)]


def string_lights(p0, p1, n=12, sag=0.4, t=0.0):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    cols = ((255, 90, 90), (255, 220, 90), (110, 220, 120), (110, 170, 255))
    out = []
    for k in range(n + 1):
        u = k / n
        p = p0 + (p1 - p0) * u - np.array([0, sag * 4 * u * (1 - u), 0])
        if k % 1 == 0:
            on = (int(t * 3) + k) % 4 != 0
            out.append(Ell(p, np.eye(3) * 0.05, cols[k % 4] if on else (90, 90, 100), 0.0, None, on))
    return out


TRUCK_W = (250, 248, 244)
TRUCK_P = (250, 150, 180)


def truck(x, z, yaw=0.0, door=0.0, bump=0.0, wheel=0.0, lights=False):
    """the ice-cream truck (faces +x when yaw=0): cab in front, freezer box behind with a DESERT sign (sand, sun, palm),
    a giant cone on the roof; door = 0 closed .. 1 wide open (back door swings around its left hinge)"""
    R = rot_y(yaw + math.pi / 2)        # local +z = driving direction
    P0 = np.array([x, 0.0, z])

    def L(v):
        return P0 + R @ np.array(v, float) + np.array([0, bump, 0])
    out = []
    out.append(Ell(L((0, 1.25, -0.5)), R @ np.diag([1.05, 0.95, 1.65]), TRUCK_W, 0.35))         # freezer box
    out.append(Ell(L((0, 0.62, -0.5)), R @ np.diag([1.08, 0.12, 1.7]), TRUCK_P, 0.3))         # pink stripe
    out.append(Ell(L((0, 0.95, 1.55)), R @ np.diag([0.95, 0.75, 0.6]), TRUCK_P, 0.4))         # cab
    out.append(Ell(L((0, 1.25, 1.95)), R @ np.diag([0.75, 0.35, 0.18]), (150, 210, 245), 0.9))   # windscreen
    for s in (-1, 1):
        out.append(Ell(L((s * 0.96, 1.2, 1.55)), R @ np.diag([0.04, 0.3, 0.35]), (150, 210, 245), 0.9))
        out.append(Ell(L((s * 0.6, 0.75, 2.1)), R @ np.diag([0.14, 0.12, 0.05]), (255, 240, 180) if lights else (230, 230, 220), 0.5, None, lights))
        # desert sign on both sides: sand dune + sun + palm
        sx = s * 1.06
        out.append(Ell(L((sx, 1.2, -0.5)), R @ np.diag([0.03, 0.55, 0.95]), (120, 190, 240), 0.3))
        out.append(Ell(L((sx * 1.01, 0.9, -0.5)), R @ np.diag([0.03, 0.22, 0.9]), (240, 196, 110), 0.2))
        out.append(Ell(L((sx * 1.015, 1.45, -0.05)), R @ np.diag([0.02, 0.17, 0.17]), (255, 200, 40), 0.1, None, True))
        out.append(Cap(L((sx * 1.015, 0.95, -0.85)), L((sx * 1.015, 1.45, -0.75)), 0.04, (130, 90, 50), 0.1))
        for k in range(4):
            a = k * math.pi / 3.5 - 0.2
            out.append(Ell(L((sx * 1.02, 1.5, -0.75 + 0.18 * math.cos(a))), R @ rot_x(a) @ np.diag([0.015, 0.05, 0.2]), (60, 160, 70), 0.1))
        for wz in (-1.4, 1.5):                                                                   # wheels
            c = L((s * 0.9, 0.35, wz))
            out.append(Ell(c, R @ rot_x(wheel) @ np.diag([0.18, 0.35, 0.35]), (40, 40, 46), 0.3))
            out.append(Ell(c + R @ np.array([s * 0.12, 0, 0]), R @ np.diag([0.08, 0.16, 0.16]), (200, 200, 210), 0.7))
    # roof cone
    out.append(Cap(L((0, 2.25, -0.4)), L((0, 2.95, -0.4)), 0.05, (214, 150, 80), 0.2, r2=0.32))
    out.append(Ell(L((0, 3.15, -0.4)), R @ np.diag([0.36, 0.3, 0.36]), (250, 190, 210), 0.4))
    out.append(Ell(L((0, 3.4, -0.4)), R @ np.diag([0.08, 0.08, 0.08]), (220, 40, 60), 0.5))
    # back door (hinged at local x=-1.0, z=-2.15), opens outwards
    hinge = np.array([-1.0, 1.25, -2.15])
    a = -door * 1.9
    Rd = rot_y(a)
    dc = hinge + Rd @ np.array([1.0, 0, 0])
    out.append(Ell(L(dc), R @ Rd @ np.diag([0.98, 0.9, 0.05]), (236, 236, 232), 0.4))
    out.append(Ell(L(hinge + Rd @ np.array([1.6, 0, -0.06])), R @ Rd @ np.diag([0.05, 0.12, 0.03]), (90, 90, 100), 0.6))
    if door > 0.2:                                                                                  # cold blue inside + mist
        out.append(Ell(L((0, 1.25, -2.12)), R @ np.diag([0.9, 0.82, 0.02]), (170, 220, 250), 0.0, None, True))
    return out


def crate_box(x, y, z, yaw=0.0, s=1.0, col=(176, 132, 84)):
    R = rot_y(yaw)
    return [Ell((x, y + 0.3 * s, z), R @ np.diag([0.38, 0.3, 0.32]) * s, col, 0.15),
            Ell((x, y + 0.3 * s, z), R @ np.diag([0.39, 0.06, 0.33]) * s, (140, 100, 62), 0.15)]


def ice_block(x, y, z, s=1.0, melt=0.0):
    """a big see-through-looking ice block (Dune frozen inside is drawn separately, a bit smaller)"""
    k = max(0.05, 1 - melt)
    return [Ell((x, y + 1.0 * s * k, z), np.diag([0.7, 1.05 * k, 0.6]) * s, (200, 236, 255), 0.95)]


# ------------------------------------------------------------------ desert
def dunes(cx, cz):
    out = []
    for (dx, dz, rx, ry, col) in ((-30, -50, 30, 6, SAND), (15, -60, 34, 8, SAND_D), (45, -45, 24, 5, SAND), (-60, -40, 26, 7, SAND_D),
                                  (0, -35, 20, 3, (242, 210, 146))):
        out.append(Ell((cx + dx, 0, cz + dz), np.diag([rx, ry, rx * 0.4]), col, 0.05))
    return out


def palm(x, z, h=3.2, lean=0.25, sway=0.0):
    out = []
    pts = [np.array([x + lean * h * (k / 5) ** 2 + sway * (k / 5) ** 2, h * k / 5, z]) for k in range(6)]
    for k in range(5):
        out.append(Cap(pts[k], pts[k + 1], 0.17 - 0.015 * k, (150, 104, 62) if k % 2 else (130, 90, 54), 0.1))
    top = pts[-1]
    for k in range(7):
        a = k * 2 * math.pi / 7
        d = np.array([math.cos(a), 0, math.sin(a)])
        out.append(Ell(top + d * 0.75 + np.array([0, -0.15, 0]), rot_y(-a) @ rot_z(-0.35) @ np.diag([0.8, 0.05, 0.2]),
                       (70, 160, 70) if k % 2 else (60, 140, 60), 0.15))
    for k in range(3):
        out.append(Ell(top + np.array([0.1 * math.cos(k * 2), -0.2, 0.1 * math.sin(k * 2)]), np.eye(3) * 0.1, (120, 80, 40), 0.3))
    return out


def cactus(x, z, h=1.4):
    g = (80, 150, 80)
    return [Cap((x, 0, z), (x, h, z), 0.16, g, 0.2), Cap((x, h * 0.5, z), (x + 0.35, h * 0.55, z), 0.1, g, 0.2),
            Cap((x + 0.35, h * 0.55, z), (x + 0.35, h * 0.85, z), 0.1, g, 0.2), Cap((x, h * 0.4, z), (x - 0.3, h * 0.45, z), 0.09, g, 0.2),
            Cap((x - 0.3, h * 0.45, z), (x - 0.3, h * 0.7, z), 0.09, g, 0.2)]


def cart(x, z, yaw=0.0, umbrella=True):
    """ice-cream cart with a striped umbrella (desert oasis stand)"""
    R = rot_y(yaw)
    out = [Ell((x, 0.65, z), R @ np.diag([0.7, 0.35, 0.45]), (130, 200, 240), 0.4),
           Ell((x, 1.0, z), R @ np.diag([0.72, 0.05, 0.47]), (250, 250, 250), 0.4)]
    for s in (-1, 1):
        out.append(Ell(np.array([x, 0.3, z]) + R @ np.array([s * 0.5, 0, 0.42]), R @ np.diag([0.04, 0.22, 0.22]), (60, 60, 70), 0.3))
    for k, col in enumerate(((250, 190, 210), (250, 230, 160), (180, 120, 80))):
        out.append(Ell(np.array([x - 0.35 + 0.35 * k, 1.1, z]), np.eye(3) * 0.1, col, 0.3))
    if umbrella:
        out.append(Cap((x, 1.0, z), (x, 2.5, z), 0.03, (220, 220, 220), 0.4))
        for k in range(8):
            a = k * math.pi / 4
            out.append(Ell((x + 0.45 * math.cos(a), 2.42, z + 0.45 * math.sin(a)), rot_y(-a) @ rot_z(-0.25) @ np.diag([0.55, 0.03, 0.3]),
                           (230, 60, 70) if k % 2 else (250, 250, 250), 0.2))
    return out


# ------------------------------------------------------------------ effects
def snow_puff(t, t0, p, big=1.0, life=1.0, n=12):
    u = t - t0
    out = []
    if not (0 <= u < life):
        return out
    p = np.asarray(p, float)
    for k in range(n):
        a = k * 2.4
        sp = (0.8 + 0.4 * (k % 3)) * big
        q = p + np.array([math.cos(a) * sp * u, 1.6 * sp * u - 3.0 * u * u, math.sin(a) * sp * u * 0.8])
        if q[1] < 0:
            continue
        r = (0.07 + 0.05 * (k % 3)) * big * (1 - 0.5 * u / life)
        out.append(Ell(q, np.eye(3) * r, SNOW, 0.2))
    return out


def snowflakes(t, cx, cz, n=26, area=6.0, h=4.0, seed=0, speed=0.5):
    out = []
    for k in range(n):
        x = cx + ((k * 2.39 + seed) % area) - area / 2 + 0.3 * math.sin(t * 0.8 + k)
        z = cz + ((k * 1.71 + seed * 0.7) % area) - area / 2
        y = h - ((t * speed + k * 0.37) % h)
        out.append(Ell((x, y, z), np.eye(3) * 0.016, (255, 255, 255), 0.0, None, True))
    return out


def steam(t, p, n=5, rise=0.8, col=(250, 250, 250)):
    p = np.asarray(p, float)
    out = []
    for k in range(n):
        ph = (t * 0.8 + k / n) % 1.0
        out.append(Ell(p + np.array([0.08 * math.sin(ph * 6 + k), rise * ph, 0.05 * math.cos(k)]), np.eye(3) * (0.03 + 0.06 * ph), col, 0.0))
    return out


def footprints(spots, col=SNOW_S):
    return [Ell((x, 0.012, z), rot_y(a) @ np.diag([0.07, 0.006, 0.11]), col, 0.1) for (x, z, a) in spots]
