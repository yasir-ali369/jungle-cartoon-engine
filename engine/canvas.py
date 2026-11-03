import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720      # logical canvas (all scene maths happens here)
K = 2.0               # device pixels per logical pixel (out_scale * supersample)
FPS = 30


def configure(k):
    global K
    K = float(k)
OL = (48, 32, 24)

def clamp(v, a=0.0, b=1.0):
    return a if v < a else b if v > b else v

def lerp(a, b, t):
    return a + (b - a) * t

def sstep(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)

def seg(t, t0, t1):
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return sstep((t - t0) / (t1 - t0))

def lin(t, t0, t1):
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return clamp((t - t0) / (t1 - t0))

def keys(t, ks):
    """smooth piecewise interpolation; ks = [(time, value), ...] value float or tuple"""
    if t <= ks[0][0]:
        return ks[0][1]
    for i in range(len(ks) - 1):
        t0, v0 = ks[i]
        t1, v1 = ks[i + 1]
        if t < t1:
            u = sstep((t - t0) / (t1 - t0)) if t1 > t0 else 1
            if isinstance(v0, tuple):
                return tuple(lerp(a, b, u) for a, b in zip(v0, v1))
            return lerp(v0, v1, u)
    return ks[-1][1]

def mix(c1, c2, t):
    return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))

def shade(c, f):
    if f < 1:
        return tuple(int(v * f) for v in c)
    return tuple(int(v + (255 - v) * (f - 1)) for v in c)

def ell_pts(cx, cy, rx, ry, rot=0.0, n=36, a0=0.0, a1=2 * math.pi):
    out = []
    cr, sr = math.cos(rot), math.sin(rot)
    for i in range(n):
        a = a0 + (a1 - a0) * i / (n - 1 if a1 - a0 < 2 * math.pi - 1e-6 else n)
        x, y = rx * math.cos(a), ry * math.sin(a)
        out.append((cx + x * cr - y * sr, cy + x * sr + y * cr))
    return out

def bez(p0, p1, p2, p3, n=14):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0]
        y = u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]
        out.append((x, y))
    return out

def qbez(p0, p1, p2, n=12):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
                    u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]))
    return out


class Cv:
    def __init__(self, img):
        self.img = img
        self.d = ImageDraw.Draw(img)
        self.M = np.eye(3)
        self.stack = []

    def push(self):
        self.stack.append(self.M.copy())

    def pop(self):
        self.M = self.stack.pop()

    def tr(self, x, y):
        self.M = self.M @ np.array([[1, 0, x], [0, 1, y], [0, 0, 1.0]])

    def sc(self, sx, sy=None):
        if sy is None:
            sy = sx
        self.M = self.M @ np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1.0]])

    def rot(self, a):
        c, s = math.cos(a), math.sin(a)
        self.M = self.M @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])

    def sf(self):
        return math.sqrt(abs(np.linalg.det(self.M[:2, :2])))

    def ap(self, pts):
        a = np.asarray(pts, float)
        r = (a @ self.M[:2, :2].T + self.M[:2, 2]) * K
        return [tuple(p) for p in r]

    def wpx(self, w):
        return max(1, int(round(w * self.sf() * K)))

    def poly(self, pts, fill, ol=OL, w=0.022):
        P = self.ap(pts)
        if len(P) < 3:
            return
        if ol is not None and w > 0:
            self.d.polygon(P, fill=fill, outline=ol, width=self.wpx(w))
        else:
            self.d.polygon(P, fill=fill)

    def ell(self, cx, cy, rx, ry, fill, ol=OL, w=0.022, rot=0.0, n=36):
        self.poly(ell_pts(cx, cy, rx, ry, rot, n), fill, ol, w)

    def circ(self, cx, cy, r, fill, ol=OL, w=0.022, n=30):
        self.ell(cx, cy, r, r, fill, ol, w, 0, n)

    def line(self, pts, col, w, cap=True):
        P = self.ap(pts)
        px = self.wpx(w)
        self.d.line(P, fill=col, width=px, joint='curve')
        if cap and px > 2:
            r = px / 2
            for p in (P[0], P[-1]):
                self.d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)

    def limb(self, pts, col, w, ol=OL, olw=0.022):
        """thick outlined stroke"""
        if ol is not None:
            self.line(pts, ol, w + 2 * olw)
        self.line(pts, col, w)

    def text(self, x, y, s, size, fill, font_path='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'):
        P = self.ap([(x, y)])[0]
        px = int(size * self.sf() * K)
        if px < 4:
            return
        f = _font(font_path, px)
        self.d.text(P, s, fill=fill, font=f, anchor='mm')


_FONTS = {}
FONT_SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
FONT_SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def font(p, px):
    return _font(p, px)


def _font(p, px):
    """cached font. The cache is LIMITED (oldest sizes dropped) and big sizes are rounded: during camera zooms every
    frame asks for a new pixel size, and an unlimited cache grew ~20 MB per frame (EP022 render ran out of memory)."""
    if px > 40:
        px = int(round(px / 4.0) * 4)
    k = (p, px)
    f = _FONTS.pop(k, None)
    if f is None:
        f = ImageFont.truetype(p, px)
    _FONTS[k] = f
    while len(_FONTS) > 48:
        _FONTS.pop(next(iter(_FONTS)))
    return f
