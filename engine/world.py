"""Projection, camera state and the Location container.

World coordinates (metres):
    x  : left (-) / right (+)
    D  : depth from the camera plane (bigger = further away). Keep standing things at D >= 2.
    h  : height above the ground
The camera always stays on the FRONT side of the scene (it never flips), so left/right never swap.
"""
import math, random
from .canvas import *

F = 510.0      # focal length (logical px per metre at D = 1)
H0 = 120.0     # horizon line (logical y)
HC = 4.3       # camera height (m)


class Cam:
    x = 0.0
    cy = 330.0
    Z = 0.8
    sx = 0.0     # shake offsets (logical px)
    sy = 0.0


CAM = Cam()


def proj(x, D, h=0.0):
    D = max(D, 0.3)
    s = F / D
    return 640 + (x - CAM.x) * s, H0 + (HC - h) * s, s


def unproj_x(bx, D):
    return (bx - 640) * D / F + CAM.x


def frame(cv, x, D, h=0.0):
    bx, by, s = proj(x, D, h)
    cv.push()
    cv.tr(bx, by)
    cv.sc(s)
    return s


def view_rect():
    """visible logical-space rectangle (x0, y0, x1, y1) for the current camera"""
    hw = 640 / CAM.Z
    hh = 360 / CAM.Z
    return 640 - hw, CAM.cy - hh, 640 + hw, CAM.cy + hh


LEAF = [(52, 120, 56), (40, 104, 50), (66, 140, 60), (30, 88, 46)]

SKIES = {
    'day': dict(bands=[(-1600, (110, 170, 220)), (-400, (140, 196, 232)), (0, (186, 222, 238)), (120, (240, 232, 200))],
                ground=[(126, 170, 84), (112, 160, 72), (104, 154, 66), (96, 148, 60), (88, 140, 56), (80, 132, 52), (74, 124, 48)],
                hills=(124, 168, 128), canopy=(80, 136, 92), grade=(1.03, 1.0, 0.95), sun=True),
    'sunset': dict(bands=[(-1600, (90, 90, 170)), (-400, (200, 120, 150)), (0, (250, 160, 110)), (120, (255, 200, 120))],
                   ground=[(150, 150, 80), (130, 142, 70), (118, 136, 64), (108, 128, 58), (98, 120, 54), (90, 112, 50), (84, 104, 46)],
                   hills=(150, 120, 120), canopy=(96, 110, 80), grade=(1.13, 0.94, 0.8), sun=True),
    'rainy': dict(bands=[(-1600, (120, 132, 150)), (-400, (150, 162, 178)), (0, (184, 194, 204)), (120, (210, 214, 214))],
                  ground=[(110, 150, 84), (100, 142, 74), (94, 136, 68), (88, 130, 62), (82, 124, 58), (76, 118, 54), (70, 110, 50)],
                  hills=(112, 146, 124), canopy=(76, 120, 90), grade=(0.97, 1.0, 1.03), sun=False),
    'night': dict(bands=[(-1600, (14, 18, 48)), (-400, (24, 34, 80)), (0, (40, 56, 110)), (120, (62, 80, 130))],
                  ground=[(50, 80, 70), (46, 76, 64), (42, 72, 60), (40, 68, 56), (36, 64, 52), (34, 60, 50), (30, 56, 46)],
                  hills=(40, 60, 80), canopy=(30, 56, 60), grade=(0.72, 0.78, 1.0), sun=False),
}


class Location:
    """A set of scene elements. Build one per scene with Story.location(...)."""

    def __init__(self, name='jungle', sky='day', ground='grass', seed=1, far_trees=True, rain=False, fireflies=None,
                 mountains=None, far_style='jungle', snow=False, aurora=False):
        self.name = name
        self.sky = sky
        self.ground = ground
        self.seed = seed
        self.rain = rain
        self.mountains = mountains          # None | 'snow' | 'green' | 'rocky' : big mountain range behind the hills
        self.far_style = far_style          # 'jungle' | 'pine' (far tree shapes)
        self.fireflies = (sky == 'night' and ground != 'snow') if fireflies is None else fireflies
        self.snow = snow                    # falling snowflakes
        self.aurora = aurora                # northern lights (night sky)
        self.elements = []       # dicts: kind, x, D, params...
        rng = random.Random(seed)
        self.rng = rng
        self.far = []
        if far_trees:
            for i in range(46):
                self.far.append((rng.uniform(-45, 45), rng.uniform(19, 34), rng.uniform(7, 13), rng.random(), rng.random() < 0.35))
            self.far.sort(key=lambda a: -a[1])
        self.peaks = [(rng.uniform(-150, 150), rng.uniform(26, 46), rng.uniform(22, 34)) for _ in range(9)]
        self.peaks.sort(key=lambda a: -a[1])
        ph = rng.uniform(0, 6)
        self.hills = [(x, 18 + 9 * math.sin(x * 0.07 + ph) + 6 * math.sin(x * 0.19 + 1 + ph)) for x in range(-130, 131, 4)]
        self.canopy = [(x, 10 + 4 * math.sin(x * 0.3 + ph) + 2.5 * math.sin(x * 0.77)) for x in range(-90, 91, 2)]
        self.grass = []
        self.stars = [(rng.uniform(-1500, 2800), rng.uniform(-1500, 100), rng.random()) for _ in range(160)]
        self.flies = [(rng.uniform(-10, 10), rng.uniform(4, 16), rng.uniform(0.4, 2.5), rng.random() * 6) for _ in range(40)]

    # ---------------------------------------------------------------- building
    def add(self, kind, x=0.0, D=8.0, **kw):
        e = dict(kind=kind, x=x, D=D, seed=len(self.elements) * 7 + self.seed)
        e.update(kw)
        self.elements.append(e)
        return e

    def scatter_grass(self, n=110, avoid=()):
        rng = self.rng
        tries = 0
        while len(self.grass) < n and tries < n * 30:
            tries += 1
            gx, gD = rng.uniform(-14, 14), rng.uniform(2.0, 14)
            bad = False
            for (ax, aD, r) in avoid:
                if math.hypot(gx - ax, (gD - aD)) < r:
                    bad = True
                    break
            if not bad:
                self.grass.append((gx, gD, rng.random()))

    def get(self, kind):
        for e in self.elements:
            if e['kind'] == kind:
                return e
        return None
