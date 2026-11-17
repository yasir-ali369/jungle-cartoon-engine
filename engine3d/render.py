"""Tiny numpy 3D renderer for round 'clay toy' cartoon characters (Jungle-Beat-like look, our own characters).

Primitives (world space, y up):
  Ell(c, M, col, spec, clip=None, emit=False)   ellipsoid = c + M @ unit_sphere ; clip=(n_local, k) keeps local points with n.p > k
  Cap(a, b, r, col, spec)                       capsule (round limb)
Ground plane y=0 with a procedural grass texture, sky gradient, distant fog.
Lighting: warm sun with soft analytic sphere shadows, sphere AO (contact shadows), sky ambient, blinn spec, rim light.
"""
import math
import numpy as np


def nrm(v):
    return v / np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def lin(col):
    return (np.array(col, float) / 255.0) ** 2.2


class Ell:
    __slots__ = ('c', 'M', 'col', 'spec', 'clip', 'emit', 'rad')

    def __init__(self, c, M, col, spec=0.25, clip=None, emit=False):
        self.c = np.asarray(c, float)
        self.M = np.asarray(M, float)
        self.col = lin(col)
        self.spec = spec
        self.clip = clip
        self.emit = emit
        self.rad = float(np.linalg.norm(self.M, axis=0).max())


class Cap:
    """capsule; with r2 given = ROUND CONE (radius r at a, r2 at b) - smooth tapers for snouts, ears, claws (3D-003)"""
    __slots__ = ('a', 'b', 'r', 'r2', 'col', 'spec', 'c', 'rad')

    def __init__(self, a, b, r, col, spec=0.2, r2=None):
        self.a = np.asarray(a, float)
        self.b = np.asarray(b, float)
        self.r = float(r)
        self.r2 = None if r2 is None or abs(r2 - r) < 1e-6 else float(r2)
        if self.r2 is not None and abs(self.r - self.r2) >= np.linalg.norm(self.b - self.a) * 0.98:
            self.r2 = None
            self.r = max(r, r2)
        self.col = lin(col)
        self.spec = spec
        self.c = (self.a + self.b) / 2
        self.rad = np.linalg.norm(self.b - self.a) / 2 + max(self.r, self.r2 or 0.0)


class Camera:
    def __init__(self, pos, look, fov=40.0):
        self.pos = np.asarray(pos, float)
        self.look = np.asarray(look, float)
        self.fov = fov
        f = nrm(self.look - self.pos)
        r = nrm(np.cross(f, [0, 1, 0]))
        u = np.cross(r, f)
        self.f, self.r, self.u = f, r, u


class Renderer:
    def __init__(self, W, H):
        self.W, self.H = W, H
        xs = (np.arange(W) + 0.5) / W * 2 - 1
        ys = 1 - (np.arange(H) + 0.5) / H * 2
        self.gx, self.gy = np.meshgrid(xs, ys * H / W)

    # ------------------------------------------------------------ projection helpers
    def bbox(self, cam, c, rad):
        v = c - cam.pos
        z = v @ cam.f
        if z < -rad:                      # completely behind the camera: invisible (was drawn full-screen = very slow)
            return 0, 0, 0, 0
        th = math.tan(math.radians(cam.fov) / 2)
        if z <= rad * 1.05:
            # near the camera plane: cull it if the bounding sphere is outside one of the 4 side planes of the view
            tv = th * self.H / self.W
            vx, vy = v @ cam.r, v @ cam.u
            for (a_, b_, tt_) in ((vx, 1, th), (vx, -1, th), (vy, 1, tv), (vy, -1, tv)):
                if (z * tt_ - b_ * a_) / math.sqrt(1 + tt_ * tt_) < -rad:
                    return 0, 0, 0, 0
            return 0, self.W, 0, self.H
        sx = (v @ cam.r) / (z * th)
        sy = (v @ cam.u) / (z * th)
        sr = rad / (math.sqrt(max(1e-9, z * z - rad * rad)) * th) * 1.08
        x0 = int((sx - sr + 1) / 2 * self.W) - 2
        x1 = int((sx + sr + 1) / 2 * self.W) + 2
        ar = self.H / self.W
        y0 = int((1 - (sy + sr) / ar) / 2 * self.H) - 2
        y1 = int((1 - (sy - sr) / ar) / 2 * self.H) + 2
        return max(0, x0), min(self.W, x1), max(0, y0), min(self.H, y1)

    def render(self, cam, prims, casters, sun=(-0.45, 0.8, 0.45), sky=((120, 190, 245), (214, 236, 252)), ground=None):
        W, H = self.W, self.H
        th = math.tan(math.radians(cam.fov) / 2)
        D = nrm(cam.f[None, None, :] + (self.gx[..., None] * cam.r + self.gy[..., None] * cam.u) * th)
        O = cam.pos
        Z = np.full((H, W), 1e9)
        N = np.zeros((H, W, 3))
        A = np.zeros((H, W, 3))
        SP = np.zeros((H, W))
        EM = np.zeros((H, W), bool)
        # ground plane
        dy = D[..., 1]
        tg = np.where(dy < -1e-4, -O[1] / np.minimum(dy, -1e-4), 1e9)
        hit = tg < 1e8
        Z[hit] = tg[hit]
        N[hit] = (0, 1, 0)
        P = O + D * tg[..., None]
        gx, gz = P[..., 0], P[..., 2]
        g = ground or {}
        base = lin(g.get('col', (110, 178, 72)))
        n1 = np.sin(gx * 1.7 + np.sin(gz * 1.3)) * np.sin(gz * 2.1 + gx * 0.4)
        n2 = np.sin(gx * 7.3 + gz * 5.1) * np.sin(gz * 6.7 - gx * 3.3)
        tex = 1 + 0.10 * n1 + 0.05 * n2
        A[hit] = base * tex[hit][:, None]
        for (px, pz, rr, col) in g.get('patches', ()):
            m = hit & (((gx - px) ** 2 + (gz - pz) ** 2) < rr * rr * (1 + 0.15 * n1))
            A[m] = lin(col) * tex[m][:, None]
        SP[hit] = 0.05
        # primitives
        for p in prims:
            x0, x1, y0, y1 = self.bbox(cam, p.c, p.rad)
            if x1 <= x0 or y1 <= y0:
                continue
            d = D[y0:y1, x0:x1]
            if isinstance(p, Ell):
                if abs(np.linalg.det(p.M)) < 1e-12:      # degenerate (zero-size) ellipsoid: nothing to draw
                    continue
                Mi = np.linalg.inv(p.M)
                o = Mi @ (O - p.c)
                dl = d @ Mi.T
                a = (dl * dl).sum(-1)
                b = 2 * (dl @ o)
                cc = o @ o - 1
                disc = b * b - 4 * a * cc
                ok = disc > 0
                sq = np.sqrt(np.where(ok, disc, 0))
                t = (-b - sq) / (2 * a)
                if p.clip is not None:
                    n_, k_ = p.clip
                    pl = o + dl * t[..., None]
                    ok &= (pl @ np.asarray(n_)) > k_
                ok &= t > 0.01
                zc = Z[y0:y1, x0:x1]
                ok &= t < zc
                if not ok.any():
                    continue
                pl = o + dl * t[..., None]
                nw = nrm(pl[ok] @ Mi)
            elif p.r2 is not None:            # round cone (iq's analytic intersection)
                ra, rb = p.r, p.r2
                ba = p.b - p.a
                oa = O - p.a
                ob = O - p.b
                rr = ra - rb
                m0 = ba @ ba
                m1 = ba @ oa
                m2 = d @ ba
                m3 = d @ oa
                m5 = oa @ oa
                m6 = d @ ob
                m7 = ob @ ob
                d2 = m0 - rr * rr
                k2 = d2 - m2 * m2
                k1 = d2 * m3 - m1 * m2 + m2 * rr * ra
                k0 = d2 * m5 - m1 * m1 + m1 * rr * ra * 2.0 - m0 * ra * ra
                h = k1 * k1 - k0 * k2
                okb = h > 0
                tb = (-np.sqrt(np.where(okb, h, 0)) - k1) / np.where(np.abs(k2) < 1e-12, 1e-12, k2)
                yb = m1 - ra * rr + tb * m2
                body = okb & (yb > 0) & (yb < d2)
                h1 = m3 * m3 - m5 + ra * ra
                h2 = m6 * m6 - m7 + rb * rb
                t1 = np.where(h1 > 0, -m3 - np.sqrt(np.maximum(h1, 0)), 1e9)
                t2 = np.where(h2 > 0, -m6 - np.sqrt(np.maximum(h2, 0)), 1e9)
                use2 = t2 < t1
                tc = np.where(use2, t2, t1)
                t = np.where(body, tb, tc)
                ok = (t > 0.01) & (t < 1e8)
                zc = Z[y0:y1, x0:x1]
                ok &= t < zc
                if not ok.any():
                    continue
                dd = d[ok]
                tt_ = t[ok][:, None]
                bo = body[ok]
                nb = d2 * (oa + tt_ * dd) - ba[None, :] * yb[ok][:, None]
                nc = np.where(use2[ok][:, None], (ob + tt_ * dd) / rb, (oa + tt_ * dd) / ra)
                nw = nrm(np.where(bo[:, None], nb, nc))
            else:
                ba = p.b - p.a
                oa = O - p.a
                baba = ba @ ba
                bard = d @ ba
                baoa = oa @ ba
                rdoa = d @ oa
                oaoa = oa @ oa
                a = baba - bard * bard
                b = baba * rdoa - baoa * bard
                c = baba * oaoa - baoa * baoa - p.r * p.r * baba
                h = b * b - a * c
                ok = h >= 0
                sq = np.sqrt(np.where(ok, h, 0))
                t = (-b - sq) / np.where(np.abs(a) < 1e-9, 1e-9, a)
                y = baoa + t * bard
                body = (y > 0) & (y < baba) & ok
                # caps (sphere at the nearer end)
                caps = []
                for e in (p.a, p.b):
                    oc = O - e
                    bb = d @ oc
                    hc = bb * bb - (oc @ oc - p.r * p.r)
                    caps.append((-bb - np.sqrt(np.maximum(hc, 0)), hc > 0))
                tcap = np.where(y <= 0, caps[0][0], caps[1][0])
                vcap = np.where(y <= 0, caps[0][1], caps[1][1])
                t = np.where(body, t, np.where(ok & vcap, tcap, 1e9))
                ok = (t > 0.01) & (t < 1e8)
                zc = Z[y0:y1, x0:x1]
                ok &= t < zc
                if not ok.any():
                    continue
                Pw = O + d[ok] * t[ok][:, None]
                w = np.clip(((Pw - p.a) @ ba) / baba, 0, 1)
                nw = nrm(Pw - (p.a + w[:, None] * ba))
            sub_ok = ok
            Zs = Z[y0:y1, x0:x1]
            Zs[sub_ok] = t[sub_ok]
            Ns = N[y0:y1, x0:x1]
            Ns[sub_ok] = nw
            As = A[y0:y1, x0:x1]
            As[sub_ok] = p.col
            SPs = SP[y0:y1, x0:x1]
            SPs[sub_ok] = p.spec
            EMs = EM[y0:y1, x0:x1]
            EMs[sub_ok] = getattr(p, 'emit', False)
        # ------------------------------------------------------------ shading
        L = nrm(np.asarray(sun, float))
        hitany = Z < 1e8
        P = O + D * np.minimum(Z, 200.0)[..., None]
        ndl = (N * L).sum(-1)
        sh = np.ones((H, W))
        ao = np.ones((H, W))
        for (c, r) in casters:
            c = np.asarray(c, float)
            oc = c - P
            dist2 = (oc * oc).sum(-1)
            proj = oc @ L
            perp = np.sqrt(np.maximum(dist2 - proj * proj, 0))
            inside = dist2 < (r * 1.06) ** 2
            soft = np.clip((perp - r * 0.55) / (r * 0.9 + proj * 0.12 + 1e-6), 0, 1)
            occl = np.where((proj > 0) & ~inside, 1 - soft, 0) * 0.85
            sh = np.minimum(sh, 1 - occl)
            dd = np.sqrt(dist2) + 1e-6
            occ = (r * r) / (dist2 + 1e-6) * np.clip((N * oc).sum(-1) / dd, 0, 1)
            ao *= 1 - np.clip(np.where(dd > r * 1.01, occ, 0), 0, 1) * 0.75
        diff = np.clip((ndl + 0.25) / 1.25, 0, 1) * sh
        skyc = lin(sky[0])
        hor = lin(sky[1])
        amb = (skyc * (0.5 + 0.5 * N[..., 1:2]) * 0.55 + lin((140, 120, 90)) * (0.5 - 0.5 * N[..., 1:2]) * 0.25) * ao[..., None]
        sunc = lin((255, 244, 222)) * 1.25
        Hh = nrm(L[None, None, :] - D)
        spec = np.clip((N * Hh).sum(-1), 0, 1) ** 40 * SP * sh * 2.0
        rim = np.clip(1 - np.clip(-(N * D).sum(-1), 0, 1), 0, 1) ** 3 * 0.35 * (Z < 60)
        col = A * (sunc * diff[..., None] + amb) + spec[..., None] + (rim * ao)[..., None] * lin((255, 250, 235))
        col = np.where(EM[..., None], A, col)
        # sky
        up = np.clip(D[..., 1], -1, 1)
        skyimg = hor + (skyc - hor) * np.clip(up * 2.2, 0, 1)[..., None]
        sund = np.clip((D * L).sum(-1), 0, 1)
        skyimg = skyimg + lin((255, 240, 200)) * (sund ** 200)[..., None] * 1.5
        fog = 1 - np.exp(-np.maximum(Z - 12, 0) * 0.025)
        col = col * (1 - fog[..., None]) + hor * fog[..., None]
        col = np.where(hitany[..., None], col, skyimg)
        img = np.clip(col, 0, 1) ** (1 / 2.2)
        return (img * 255 + 0.5).astype(np.uint8)
