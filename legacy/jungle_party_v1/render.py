import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from eng import *
import world as Wd
from world import CAM, proj, frame
from chars import draw_char

GL = 4  # glow layer downscale relative to SS image

_vig = None
def vignette():
    global _vig
    if _vig is None:
        y, x = np.mgrid[0:H, 0:W]
        d = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H / 2) / (H * 0.62)) ** 2)
        v = np.clip(1.0 - 0.32 * np.clip(d - 0.55, 0, 1) ** 1.4, 0, 1)
        _vig = v[..., None].astype(np.float32)
    return _vig


def render(t, actors, cam):
    """actors: list of (sortD, fn(cv, glow))"""
    CAM.x, CAM.cy, CAM.Z = cam
    img = Image.new('RGB', (W * SS, H * SS), (0, 0, 0))
    cv = Cv(img)
    Z = CAM.Z
    cv.tr(640, 360)
    cv.sc(Z)
    cv.tr(-640, -CAM.cy)
    glow = []

    Wd.draw_sky_ground(cv, t)
    Wd.draw_far_trees(cv, t)
    Wd.draw_path(cv)
    Wd.draw_floor(cv, t)

    items = []
    for x, D, r in Wd.GRASS:
        items.append((D, lambda cv, g, x=x, D=D, r=r: Wd.draw_grass(cv, x, D, r)))
    for x, D, r in Wd.RING_BLOBS:
        items.append((D, lambda cv, g, x=x, D=D, r=r: Wd.bush(cv, x, D, r, 0.7, True, 0.85)))
    for x, D in Wd.POLES:
        items.append((D, lambda cv, g, x=x, D=D: Wd.pole(cv, x, D)))
    items.append((17.0, lambda cv, g: Wd.string_lights(cv, g, t)))
    for x, D, k in Wd.TABLES:
        items.append((D, lambda cv, g, x=x, D=D, k=k: Wd.table(cv, x, D, k)))
    items.append((Wd.GATE_D, lambda cv, g: Wd.draw_gate(cv, g, t)))
    items.append((Wd.TREE[1], lambda cv, g: Wd.draw_tree(cv, t)))
    for i, (x, D) in enumerate(Wd.BUSH_R):
        items.append((D, lambda cv, g, x=x, D=D, i=i: Wd.bush(cv, x, D, i * 0.17 + 0.1, 0.9, True, 1.1)))
    for i, (x, D) in enumerate(Wd.FERNS):
        items.append((D, lambda cv, g, x=x, D=D, i=i: Wd.fern(cv, x, D, i * 0.7)))
    items.extend(actors)
    items.sort(key=lambda a: -a[0])
    for D, fn in items:
        if D < 0.35:
            continue
        fn(cv, glow)

    out = img.resize((W, H), Image.LANCZOS)
    # glow layer
    gw, gh = W * SS // GL, H * SS // GL
    gimg = Image.new('RGBA', (gw, gh), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gimg)
    for X, Y, R, c in glow:
        X, Y, R = X / GL, Y / GL, max(R / GL, 1.0)
        if X < -R or Y < -R or X > gw + R or Y > gh + R:
            continue
        for k, a in ((1.0, 50), (0.6, 80), (0.3, 120)):
            r = R * k
            gd.ellipse([X - r, Y - r, X + r, Y + r], fill=c + (a,))
    gimg = gimg.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)
    arr = np.asarray(out).astype(np.float32)
    g = np.asarray(gimg).astype(np.float32)
    ga = g[..., 3:4] / 255.0
    arr = arr + g[..., :3] * ga * 0.85          # additive glow
    # warm grade + vignette
    arr = arr * np.array([1.03, 1.0, 0.95], np.float32)
    arr = arr * vignette()
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def actor(sp, x, D, h, pose, sortD=None, ox=0.0):
    """make a draw item for a character standing at world (x, D, h)"""
    def fn(cv, g):
        bx, by, s = proj(x, D, h)
        cv.push()
        cv.tr(bx + ox * s, by)
        cv.sc(s)
        draw_char(cv, sp, pose)
        cv.pop()
    return (sortD if sortD is not None else D, fn)


def shadow_item(x, D, r):
    def fn(cv, g):
        bx, by, s = proj(x, D, 0)
        dd = math.hypot(x - Wd.PC[0], D - Wd.PC[1])
        if abs(x) < 1.5 and D < 7.6 or (D > 5.0 and D < 6.8 and x < -1.3 and x > -7.6):
            c = (128, 92, 56)
        elif dd < 4.7:
            c = (106, 152, 64)
        else:
            c = (62, 104, 40)
        cv.ell(bx, by, r * s, r * s * 0.28, c, None, 0)
    return (D + 0.02, fn)
