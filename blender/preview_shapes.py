"""quick proportion check of jz_shapes without Blender: side + front silhouettes (capsules between skin joints)"""
import sys, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '.')
import jz_shapes

def draw(J, B, extra, ax, W=500, sc=220, oz=40):
    im = Image.new('RGB', (W, W), (150, 150, 150)); d = ImageDraw.Draw(im)
    def P(p):
        h = p[1] if ax == 'side' else p[0]
        return (W / 2 + h * sc, W - oz - p[2] * sc)
    for (b, par, h, t, *opt) in B:
        if opt and opt[0] is False: continue
        (p0, r0), (p1, r1) = J[h], J[t]
        for u in np.linspace(0, 1, 30):
            p = [a + (c - a) * u for a, c in zip(p0, p1)]; r = (r0[0] + (r1[0] - r0[0]) * u) * sc
            x, y = P(p); d.ellipse((x - r, y - r, x + r, y + r), fill=(190, 140, 90))
    for (p, r, col) in extra:
        x, y = P(p); rr = r * sc; d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col)
    d.line((0, W - oz, W, W - oz), fill=(60, 60, 60))
    return im

J, B, _ = jz_shapes.dune()
hb = J['headb'][0]
head = [((hb[0], hb[1] + 0.02, hb[2] + 0.06), 0.15, (200, 150, 95)), ((hb[0], hb[1] - 0.17, hb[2] - 0.02), 0.115, (225, 185, 130)),
        ((hb[0] + 0.095, hb[1] - 0.08, hb[2] + 0.11), 0.085, (255, 255, 255))]
Jp, Bp, _ = jz_shapes.pebble()
S = Image.new('RGB', (2000, 500))
for i, im in enumerate((draw(J, B, head, 'side'), draw(J, B, head, 'front'), draw(Jp, Bp, [], 'side', sc=420), draw(Jp, Bp, [], 'front', sc=420))):
    S.paste(im, (i * 500, 0))
S.save('/tmp/prev.png')
