"""Story3D - one 3D episode: actors, a set (static scenery + dynamic props), camera shots with auto framing, overlays, sound.

Camera  shot(t, kind, on=[names], ang=0, elev=0.25, zoom=1.0, move=0.0, dx=0, dy=0)
          kind: 'close' (face) | 'medium' (waist up) | 'full' (whole bodies) | 'wide' (whole set) | 'fixed' (pos=, look=, fov=)
          ang = degrees around the target (0 = from the front / +z), elev = camera height factor, move = dolly in over the shot
          (positive) or out (negative), zoom < 1 = tighter. Auto framing keeps every 'on' character fully in frame.
Set     scene(t, sky=..., ground=..., static=fn()->prims, casters=[...]) ; dyn(fn(t)->(prims, casters))
Overlay title(t0,t1,text) bubble(t0,t1,actor,icon) zzz(t0,t1,actor) stars(t0,t1,actor) caption(t0,t1,text)
        subscribe(t) end_card(t0,t1,text,sub) subscribe_full(t, actor) fade(t, dur)
Sound   sfx(t,name,gain) music(t,mood,**kw)  (built with the 2D engine's audio + music library)
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from . import render as R3
from .actor3d import Actor3D
from .cast3d import HEAD, SIZE

FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
_FONTS = {}


def font(px, path=FB):
    k = (px, path)
    if k not in _FONTS:
        _FONTS[k] = ImageFont.truetype(path, px)
    return _FONTS[k]


def ease(u):
    u = 0.0 if u < 0 else 1.0 if u > 1 else u
    return u * u * (3 - 2 * u)


class Story3D:
    def __init__(self, title, duration, seed=1):
        self.title_text = title
        self.duration = duration
        self.seed = seed
        self.actors = {}
        self.scenes = []          # (t, dict)
        self.dyns = []
        self.shots = []
        self.overlays = []
        self.sfx_list = []
        self.music_list = []
        self.music_lib = 0.35
        self.fades = []
        self.thumb = None
        self.icons = {}
        self._icon_cache = {}
        # COLLISIONS (owner 2026-11-17: nobody passes through a prop or another character, every bump has a sound)
        self.collide = False      # True in every new episode: bodies are pushed apart, props are solid
        self.solids = []          # (x, z, r, t0, t1, name) round solid footprint of a prop
        self.touch_ok = []        # (t0, t1, names) windows where bodies may touch on purpose (hug, carry, high five)
        self.bump_sfx = 'bonk'

    # ------------------------------------------------------------------ building
    def add(self, kind, name=None, **pose):
        name = name or kind
        a = Actor3D(self, kind, name, **pose)
        self.actors[name] = a
        return a

    def scene(self, t, sky=((120, 190, 245), (214, 236, 252)), sun=(-0.45, 0.8, 0.45), ground=None, static=None, casters=(),
              sun_col=(255, 244, 222), fog=0.025):
        self.scenes.append((t, dict(sky=sky, sun=sun, ground=ground or {}, static=static, casters=list(casters), prims=None,
                                    sun_col=sun_col, fog=fog)))
        self.scenes.sort(key=lambda a: a[0])

    def solid(self, x, z, r, t0=0.0, t1=1e9, name='prop'):
        """a prop nobody can walk through (footprint circle on the ground)"""
        self.solids.append((x, z, r, t0, t1, name))

    def touch(self, t0, t1, *names):
        """allow body contact between these actors (or any actor if none given) in [t0, t1)"""
        self.touch_ok.append((t0, t1, set(names)))

    def _touch_allowed(self, t, a, b=None):
        for (t0, t1, ns) in self.touch_ok:
            if t0 <= t < t1 and (not ns or (a in ns and (b is None or b in ns or len(ns) == 1))
                                 or (len(ns) == 1 and b in ns)):
                return True
        return False

    @staticmethod
    def body_r(kind):
        from .cast3d import SIZE
        return SIZE[kind] * 0.8

    def overlaps(self, a, q, t, raw=True):
        """list of (other_name, x, z, need) this actor overlaps at time t"""
        out = []
        ra = self.body_r(a.kind)
        if q.get('hang', 0) > 0.5:
            return out
        for (x, z, r, t0, t1, nm) in self.solids:
            if t0 <= t < t1 and q['y'] < 0.5 and not self._touch_allowed(t, a.name, nm):
                out.append((nm, x, z, ra + r))
        for b in self.actors.values():
            if b is a or b.hidden(t):
                continue
            qb = b.pose_raw(t)
            if qb.get('hang', 0) > 0.5 or abs(qb['y'] - q['y']) > 0.6 or self._touch_allowed(t, a.name, b.name):
                continue
            out.append((b.name, qb['x'], qb['z'], ra + self.body_r(b.kind)))
        return out

    def push_apart(self, a, q, t):
        """move this actor out of props and (half way) out of other characters - nothing passes through anything.
        A body that heads straight into something steps AROUND it (side-step), it never pops through."""
        if a.hidden(t):
            return
        q0 = a.pose_raw(max(0.0, t - 0.06))
        for (nm, x, z, need) in self.overlaps(a, q, t):
            rx, rz = q['x'] - x, q['z'] - z
            if math.hypot(rx, rz) >= need:
                continue
            vx, vz = q['x'] - q0['x'], q['z'] - q0['z']
            if nm in self.actors:
                qb1, qb0 = self.actors[nm].pose_raw(t), self.actors[nm].pose_raw(max(0.0, t - 0.06))
                vx -= qb1['x'] - qb0['x']
                vz -= qb1['z'] - qb0['z']
            vl = math.hypot(vx, vz)
            if vl > 1e-4:                      # split into along / sideways; force a side-step if head-on
                ux, uz = vx / vl, vz / vl
                nx, nz = -uz, ux
                al, e = rx * ux + rz * uz, rx * nx + rz * nz
                pen = 1 - math.hypot(rx, rz) / need          # 0 at first touch .. 1 at the centre -> smooth side-step
                emin = 0.45 * need * min(1.0, pen * 1.6)
                if abs(e) < emin:
                    e = (1 if e >= 0 else -1) * emin
                rx2, rz2 = al * ux + e * nx, al * uz + e * nz
            else:
                rx2, rz2 = (rx, rz) if math.hypot(rx, rz) > 1e-4 else (need, 0.0)
            d2 = math.hypot(rx2, rz2)
            if d2 < 1e-6:
                rx2, rz2, d2 = need, 0.0, need
            tx, tz = (rx2 * need / d2, rz2 * need / d2) if d2 < need else (rx2, rz2)
            share = 1.0 if nm not in self.actors else 0.5
            q['x'] += (tx - rx) * share
            q['z'] += (tz - rz) * share

    def contacts(self, step=1 / 15.0):
        """[(t, a, b)] moments where two bodies (or a body and a prop) START to collide on their planned paths"""
        res, on = [], set()
        t = 0.0
        while t < self.duration:
            now = set()
            for a in self.actors.values():
                if a.hidden(t):
                    continue
                q = a.pose_raw(t)
                for (nm, x, z, need) in self.overlaps(a, q, t):
                    if math.hypot(q['x'] - x, q['z'] - z) < need - 0.03:
                        key = tuple(sorted((a.name, nm)))
                        if key not in on and key not in now:
                            res.append((t, key[0], key[1]))
                        now.add(key)
            on = now
            t += step
        return res

    def auto_bumps(self):
        """a bump sound at every collision start (added once, before the audio is built)"""
        if getattr(self, '_bumped', False):
            return
        self._bumped = True
        for (t, a, b) in self.contacts():
            if not any(abs(t - ts) < 0.25 and n in (self.bump_sfx, 'bonk', 'thump', 'boing') for (ts, n, g) in self.sfx_list):
                self.sfx(t, self.bump_sfx, 0.7)

    def dyn(self, fn):
        self.dyns.append(fn)

    def shot(self, t, kind='full', on=(), **kw):
        self.shots.append((t, kind, list(on), kw))
        self.shots.sort(key=lambda a: a[0])

    def sfx(self, t, name, gain=1.0):
        self.sfx_list.append((t, name, gain))

    def music(self, t, mood, **kw):
        self.music_list.append((t, mood, kw))

    def title(self, t0, t1, text):
        self.overlays.append(('title', t0, t1, dict(text=text)))

    def bubble(self, t0, t1, actor, icon):
        self.overlays.append(('bubble', t0, t1, dict(actor=actor, icon=icon)))

    def zzz(self, t0, t1, actor):
        self.overlays.append(('zzz', t0, t1, dict(actor=actor)))

    def stars(self, t0, t1, actor):
        self.overlays.append(('stars', t0, t1, dict(actor=actor)))

    def caption(self, t0, t1, text):
        self.overlays.append(('caption', t0, t1, dict(text=text)))

    def subscribe(self, t):
        self.overlays.append(('sub', t, t + 6.6, {}))
        self.sfx(t + 2.5, 'pop', 0.7)
        self.sfx(t + 2.6, 'ding', 0.6)

    def end_card(self, t0, t1, text, sub=''):
        self.overlays.append(('end', t0, t1, dict(text=text, sub=sub)))

    def subscribe_full(self, t, actor):
        self.overlays.append(('subfull', t, t + 3.0, dict(actor=actor)))
        self.sfx(t + 1.2, 'pop', 0.8)
        self.sfx(t + 1.3, 'ding', 0.7)

    def white_flash(self, t, dur=0.3):
        """a photo-camera flash: the whole frame flashes white and fades back"""
        if not hasattr(self, 'white_flashes'):
            self.white_flashes = []
        self.white_flashes.append((t, dur))

    def fade(self, t, dur=0.6):
        self.fades.append((t, dur))

    def icon(self, key, fn):
        """fn() -> (prims, camera, sky) : a little 3D picture used inside thought bubbles"""
        self.icons[key] = fn

    # ------------------------------------------------------------------ camera
    def scene_at(self, t):
        cur = self.scenes[0][1]
        for (t0, sc) in self.scenes:
            if t >= t0:
                cur = sc
        return cur

    def shot_at(self, t):
        cur, t0, t1 = self.shots[0], self.shots[0][0], self.duration
        for i, sh in enumerate(self.shots):
            if t >= sh[0]:
                cur = sh
                t0 = sh[0]
                t1 = self.shots[i + 1][0] if i + 1 < len(self.shots) else self.duration
        return cur, t0, t1

    def camera(self, t):
        (ts, kind, on, kw), t0, t1 = self.shot_at(t)
        u = (t - t0) / max(1e-6, t1 - t0)
        if kind == 'fixed':
            p0, l0 = np.asarray(kw['pos'], float), np.asarray(kw['look'], float)
            p1, l1 = np.asarray(kw.get('pos2', kw['pos']), float), np.asarray(kw.get('look2', kw['look']), float)
            e = ease(u)
            return R3.Camera(p0 + (p1 - p0) * e, l0 + (l1 - l0) * e, kw.get('fov', 38) + (kw.get('fov2', kw.get('fov', 38)) - kw.get('fov', 38)) * e)
        pts = []
        for n in on:
            a = self.actors[n]
            for dt in (-0.25, 0.0, 0.25):          # smooth the follow a little
                q = dict(a.pose(t + dt))
                if q.get('hang', 0) > 0.5:          # hanging upside down: frame it as if the head were on top
                    q['y'] = a.head_pos(t + dt)[1] - HEAD[a.kind] * q['squash']
                from .cast3d import SIT_DROP
                hh = HEAD[a.kind] * q['squash'] - SIT_DROP.get(a.kind, 0.0) * q.get('sit', 0.0)
                sz = SIZE[a.kind]
                if kind == 'close':
                    pts += [(q['x'], q['y'] + hh - 0.62 * sz, q['z']), (q['x'], q['y'] + hh + 0.42 * sz, q['z'])]
                    pts += [(q['x'] - 0.55 * sz, q['y'] + hh, q['z']), (q['x'] + 0.55 * sz, q['y'] + hh, q['z'])]
                elif kind == 'medium':
                    pts += [(q['x'], q['y'] + hh * 0.35, q['z']), (q['x'], q['y'] + hh + 0.35 * sz, q['z'])]
                    pts += [(q['x'] - 0.7 * sz, q['y'] + hh * 0.6, q['z']), (q['x'] + 0.7 * sz, q['y'] + hh * 0.6, q['z'])]
                else:
                    pts += [(q['x'], q['y'] - 0.05, q['z']), (q['x'], q['y'] + hh + 0.4 * sz, q['z'])]
                    pts += [(q['x'] - 0.75 * sz, q['y'] + hh * 0.5, q['z']), (q['x'] + 0.75 * sz, q['y'] + hh * 0.5, q['z'])]
        if not pts:
            pts = [(0, 0, 0), (0, 2, 0)]
        P = np.array(pts)
        lo, hi = P.min(0), P.max(0)
        c = (lo + hi) / 2 + np.array([kw.get('dx', 0.0), kw.get('dy', 0.0), 0.0])
        fov = kw.get('fov', 30.0 if kind == 'close' else 36.0)
        th = math.tan(math.radians(fov) / 2)
        aspect = 16 / 9
        margin = {'close': 1.35, 'medium': 1.3, 'full': 1.2, 'wide': 2.2}.get(kind, 1.2)
        halfh = (hi[1] - lo[1]) / 2 * margin
        halfw = max(hi[0] - lo[0], (hi[2] - lo[2]) * 0.6) / 2 * margin
        dist = max(halfh / (th / aspect), halfw / th) * kw.get('zoom', 1.0)      # (the renderer's fov is horizontal)
        dist *= 1.0 - kw.get('move', 0.0) * ease(u)
        dist += (hi[2] - lo[2]) / 2
        dist += max(SIZE[self.actors[n].kind] for n in on) * (0.75 if kind in ('close', 'medium') else 0.4) if on else 0.0
        if kind == 'wide':
            dist = max(dist, kw.get('min_dist', 8.0))
        if on and kind in ('close', 'medium'):
            mins = {'dune': 3.0, 'pebble': 2.0, 'bruno': 3.2, 'benny': 2.6, 'ember': 2.7, 'digby': 2.5, 'pudding': 3.4, 'hopper': 2.8, 'zuzu': 1.9, 'momo': 2.6, 'tukki': 2.3, 'bubbles': 3.6, 'slo': 2.4}
            from .cast3d_d import CAM_MIN
            mins.update(CAM_MIN)
            dist = max(dist, max(mins.get(self.actors[n].kind, 2.0) for n in on) * (1.0 if kind == 'close' else 1.35) * kw.get('zoom', 1.0))
        ang = math.radians(kw.get('ang', 0.0))
        if getattr(self, 'cam_face', False) and on and not any(a_ <= t < b_ for (a_, b_) in getattr(self, 'cam_face_off', ())):
            ang += self.actors[on[0]].pose(t0 + 0.3)['yaw']
        elev = kw.get('elev', 0.18)
        d = np.array([math.sin(ang), elev, math.cos(ang)])
        d /= np.linalg.norm(d)
        pos = c + d * dist
        pos[1] = max(pos[1], 0.25)
        # keep the camera inside a round room (underground sets): pull it in along the view line
        for (b0, b1, bx, bz, bR) in getattr(self, 'cam_bounds', ()):
            if b0 <= t < b1 and math.hypot(pos[0] - bx, pos[2] - bz) > bR:
                lo_, hi_ = 0.0, 1.0
                for _ in range(20):
                    mid = (lo_ + hi_) / 2
                    pm = c + (pos - c) * mid
                    if math.hypot(pm[0] - bx, pm[2] - bz) > bR:
                        hi_ = mid
                    else:
                        lo_ = mid
                pos = c + (pos - c) * max(0.35, lo_)
        return R3.Camera(pos, c, fov)

    def project(self, cam, p, W, H):
        v = np.asarray(p, float) - cam.pos
        z = v @ cam.f
        if z <= 0.05:
            return None
        th = math.tan(math.radians(cam.fov) / 2)
        sx = (v @ cam.r) / (z * th)
        sy = (v @ cam.u) / (z * th)
        return ((sx + 1) / 2 * W, (1 - sy * W / H) / 2 * H, z)

    # ------------------------------------------------------------------ frame
    def render_frame(self, t, R):
        sc = self.scene_at(t)
        if sc['prims'] is None:
            sc['prims'] = sc['static']() if sc['static'] else []
        prims = list(sc['prims'])
        casters = list(sc['casters'])
        for a in self.actors.values():
            if a.hidden(t):
                continue
            q = a.pose(t)
            prims += a.build(q)
            q = dict(q)
            q['y'] = a.base_y(q)
            sz = SIZE[a.kind]
            hh = HEAD[a.kind] * q['squash']
            casters.append(((q['x'], q['y'] + hh * 0.48, q['z']), sz * 0.6))
            if a.kind == 'pudding':
                casters.append(((q['x'], q['y'] + hh * 0.92, q['z'] + 0.1), 0.45))
        for fn in self.dyns:
            p, c = fn(t)
            prims += p
            casters += c
        cam = self.camera(t)
        img = R.render(cam, prims, casters, sun=sc['sun'], sky=sc['sky'], ground=sc['ground'])
        im = Image.fromarray(img)
        im = self.draw_overlays(im, t, cam)
        for (tf, d) in self.fades:
            if tf - d / 2 <= t < tf + d / 2:
                k = 1 - abs((t - tf) / (d / 2))
                im = Image.blend(im, Image.new('RGB', im.size, (0, 0, 0)), max(0.0, min(1.0, k)))
        for (tf, d) in getattr(self, 'white_flashes', ()):          # 3D-005: camera flash = a quick white flash of the frame
            if tf <= t < tf + d:
                k = 0.85 * (1 - (t - tf) / d) ** 1.5
                im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 250)), k)
        return im

    # ------------------------------------------------------------------ overlays
    def icon_img(self, key, size):
        k = (key, size)
        if k not in self._icon_cache:
            prims, cam, sky = self.icons[key]()
            r = R3.Renderer(size, int(size * 0.75))
            self._icon_cache[k] = Image.fromarray(r.render(cam, prims, [], sky=sky))
        return self._icon_cache[k]

    def draw_overlays(self, im, t, cam):
        W, H = im.size
        S = W / 1920.0
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for (kind, t0, t1, kw) in self.overlays:
            if not (t0 <= t < t1):
                continue
            u = t - t0
            a = min(1.0, u / 0.3, (t1 - t) / 0.3)
            if kind == 'title':
                f = font(int(52 * S))
                tw = d.textlength(kw['text'], font=f)
                x, y = (W - tw) / 2, 26 * S - (1 - ease(u / 0.4)) * 80 * S
                d.rounded_rectangle((x - 40 * S, y - 12 * S, x + tw + 40 * S, y + 74 * S), int(40 * S), fill=(255, 255, 255, int(235 * a)),
                                    outline=(240, 140, 50, int(255 * a)), width=int(5 * S))
                d.text((x, y), kw['text'], font=f, fill=(240, 110, 40, int(255 * a)), stroke_width=int(3 * S), stroke_fill=(90, 50, 30, int(255 * a)))
                f2 = font(int(18 * S))
                tg = 'JUNGLE ZONE'
                d.text(((W - d.textlength(tg, font=f2)) / 2, y + 60 * S), tg, font=f2, fill=(60, 140, 60, int(255 * a)))
            elif kind in ('bubble', 'zzz', 'stars'):
                act = self.actors[kw['actor']]
                hp = act.head_pos(t)
                p = self.project(cam, (hp[0], hp[1] + 0.3 * SIZE[act.kind], hp[2]), W, H)
                if p is None:
                    continue
                hx, hy, z = p
                if kind == 'bubble':
                    pop = ease(u / 0.35)
                    bw, bh = 330 * S * pop, 250 * S * pop
                    side = 1 if hx < W * 0.6 else -1
                    q2 = self.project(cam, (hp[0] + cam.r[0] * 0.6 * SIZE[act.kind], hp[1], hp[2] + cam.r[2] * 0.6 * SIZE[act.kind]), W, H)
                    hr = abs(q2[0] - hx) if q2 else 100 * S
                    bx = hx + side * 160 * S
                    by = hy - 210 * S
                    if by - bh / 2 < 150 * S:          # no room above the head -> put the bubble beside it
                        by = max(150 * S + bh / 2, hy - 60 * S)
                        bx = hx + side * (hr + bw * 0.55 + 30 * S)
                        if bx + bw / 2 > W - 10 * S or bx - bw / 2 < 10 * S:
                            side = -side
                            bx = hx + side * (hr + bw * 0.55 + 30 * S)
                    bx = min(max(bx, bw / 2 + 20 * S), W - bw / 2 - 20 * S)
                    for (k, r) in ((0.25, 12), (0.5, 20)):
                        cx, cy = hx + (bx - hx) * k, hy + (by + bh * 0.4 - hy) * k
                        d.ellipse((cx - r * S, cy - r * S, cx + r * S, cy + r * S), fill=(255, 255, 255, int(240 * a)), outline=(80, 80, 90, int(200 * a)), width=int(3 * S))
                    for (ox, oy, rr) in ((-0.32, -0.1, 0.32), (0.3, -0.12, 0.34), (0.0, -0.3, 0.36), (-0.2, 0.22, 0.3), (0.22, 0.22, 0.3)):
                        r = rr * bw * 0.62
                        cx, cy = bx + ox * bw, by + oy * bh
                        if r > 2:
                            d.ellipse((cx - r, cy - r * 0.8, cx + r, cy + r * 0.8), fill=(255, 255, 255, int(245 * a)), outline=(80, 80, 90, int(210 * a)), width=int(4 * S))
                    for (ox, oy, rr) in ((-0.32, -0.1, 0.32), (0.3, -0.12, 0.34), (0.0, -0.3, 0.36), (-0.2, 0.22, 0.3), (0.22, 0.22, 0.3)):
                        r = rr * bw * 0.62 - 4 * S
                        cx, cy = bx + ox * bw, by + oy * bh
                        if r > 1:
                            d.ellipse((cx - r, cy - r * 0.8, cx + r, cy + r * 0.8), fill=(255, 255, 255, int(255 * a)))
                    if pop > 0.6:
                        ic = self.icon_img(kw['icon'], int(250 * S)).convert('RGBA')
                        iw, ih = ic.size
                        mask = Image.new('L', ic.size, 0)
                        ImageDraw.Draw(mask).ellipse((0, 0, iw, ih), fill=int(255 * a))
                        ov.paste(ic, (int(bx - iw / 2), int(by - ih / 2 - 10 * S)), mask)
                        d = ImageDraw.Draw(ov)
                elif kind == 'zzz':
                    for k in range(3):
                        ph = (u * 0.6 + k / 3) % 1.0
                        zx = hx + (40 + 90 * ph) * S
                        zy = hy - (30 + 170 * ph) * S
                        f = font(int((34 + 40 * ph) * S))
                        al = int(255 * a * (1 - ph) * min(1, ph * 5))
                        d.text((zx, zy), 'Z', font=f, fill=(90, 110, 220, al), stroke_width=int(3 * S), stroke_fill=(255, 255, 255, al))
                else:
                    for k in range(4):
                        ang = u * 5 + k * math.pi / 2
                        sx, sy = hx + math.cos(ang) * 110 * S, hy - 40 * S + math.sin(ang) * 30 * S
                        r = 22 * S
                        pts = []
                        for j in range(10):
                            rr = r if j % 2 == 0 else r * 0.45
                            aa = -math.pi / 2 + j * math.pi / 5
                            pts.append((sx + math.cos(aa) * rr, sy + math.sin(aa) * rr))
                        d.polygon(pts, fill=(255, 220, 60, int(255 * a)), outline=(160, 110, 20, int(255 * a)))
            elif kind == 'caption':
                f = font(int(46 * S))
                tw = d.textlength(kw['text'], font=f)
                d.text(((W - tw) / 2, H - 120 * S), kw['text'], font=f, fill=(255, 255, 255, int(255 * a)), stroke_width=int(4 * S),
                       stroke_fill=(40, 30, 30, int(255 * a)))
            elif kind == 'sub':
                self._sub_popup(d, W, H, S, u, a)
            elif kind == 'end':
                f = font(int(120 * S))
                tw = d.textlength(kw['text'], font=f)
                tw2_ = d.textlength(kw['sub'], font=font(int(44 * S)))
                bw_ = max(tw, tw2_)
                y = H * 0.28 - (1 - ease(u / 0.5)) * 60 * S
                d.rounded_rectangle(((W - bw_) / 2 - 60 * S, y - 20 * S, (W + bw_) / 2 + 60 * S, y + 230 * S), int(40 * S),
                                    fill=(255, 255, 255, int(200 * a)))
                d.text(((W - tw) / 2, y), kw['text'], font=f, fill=(250, 170, 40, int(255 * a)), stroke_width=int(6 * S), stroke_fill=(90, 50, 30, int(255 * a)))
                f2 = font(int(44 * S))
                tw2 = d.textlength(kw['sub'], font=f2)
                d.text(((W - tw2) / 2, y + 150 * S), kw['sub'], font=f2, fill=(60, 60, 70, int(255 * a)))
            elif kind == 'subfull':
                d.rectangle((0, 0, W, H), fill=(70, 180, 90, 255))
                for k in range(16):
                    aa = k * math.pi / 8 + u * 0.4
                    d.polygon([(W * 0.62, H * 0.55), (W * 0.62 + math.cos(aa) * W, H * 0.55 + math.sin(aa) * W),
                               (W * 0.62 + math.cos(aa + 0.18) * W, H * 0.55 + math.sin(aa + 0.18) * W)], fill=(90, 200, 110, 255))
                f = font(int(84 * S))
                tx = 'JUNGLE ZONE'
                d.text(((W - d.textlength(tx, font=f)) / 2 + 0 * S, 60 * S), tx, font=f, fill=(255, 210, 60, 255), stroke_width=int(6 * S),
                       stroke_fill=(90, 60, 20, 255))
                self._sub_button(d, W * 0.66, H * 0.56, S, u - 0.4, 1.0, big=1.5)
                f3 = font(int(40 * S))
                tx = 'New funny cartoon every week!'
                d.text((W * 0.66 - d.textlength(tx, font=f3) / 2, H * 0.74), tx, font=f3, fill=(255, 255, 255, 255), stroke_width=int(3 * S),
                       stroke_fill=(30, 80, 40, 255))
        im = Image.alpha_composite(im.convert('RGBA'), ov)
        for (kind, t0, t1, kw) in self.overlays:
            if kind == 'subfull' and t0 <= t < t1:
                pic = self.full_pic(kw['actor'], t - t0, W, H)
                im.alpha_composite(pic, (int(W * 0.04), int(H * 0.2)))
        return im.convert('RGB')

    def full_pic(self, actor, u, W, H):
        a = self.actors[actor]
        q = dict(a.pose(0.0))
        q.update(dict(x=0.0, y=0.0, z=0.0, yaw=0.25, lean=0.0, roll=0.0, squash=1.0 + 0.03 * math.sin(u * 8), blink=0.0, squint=0.2,
                      mouth=0.6, smile=0.9, armL=(0.35, 0.0), armR=(2.6 + 0.35 * math.sin(u * 10), 0.3), look=((0.3, 0.1), (0.3, 0.1)),
                      walk_amp=0.0, sit=0.0, acc=(), eyes_big=1.1))
        prims = a.build(q)
        r = R3.Renderer(int(W * 0.42), int(H * 0.78))
        hh = HEAD[a.kind]
        cam = R3.Camera((0.3 * hh, hh * 0.65, hh * 2.5), (0, hh * 0.58, 0), 36)
        img = r.render(cam, prims, [((0, hh * 0.45, 0), SIZE[a.kind] * 0.6)], sky=((70, 180, 90), (70, 180, 90)),
                       ground=dict(col=(70, 180, 90)))
        im = Image.fromarray(img).convert('RGBA')
        arr = np.asarray(im).copy()
        r_, g_, b_ = arr[..., 0].astype(int), arr[..., 1].astype(int), arr[..., 2].astype(int)
        arr[..., 3] = np.where((g_ > r_ + 35) & (g_ > b_ + 25), 0, 255)
        return Image.fromarray(arr)

    def _sub_button(self, d, cx, cy, S, u, a, big=1.0):
        clicked = u > 1.0
        w, h = 330 * S * big, 84 * S * big
        pulse = 1 + 0.05 * math.sin(u * 8) if not clicked else 1.0
        w *= pulse
        h *= pulse
        col = (220, 30, 40, int(255 * a)) if not clicked else (120, 120, 125, int(255 * a))
        d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), int(h / 2), fill=col, outline=(255, 255, 255, int(255 * a)),
                            width=int(4 * S))
        f = font(int(34 * S * big))
        tx = 'SUBSCRIBE' if not clicked else 'SUBSCRIBED'
        d.text((cx - d.textlength(tx, font=f) / 2, cy - 21 * S * big), tx, font=f, fill=(255, 255, 255, int(255 * a)))
        # bell
        bx, by = cx + w / 2 + 70 * S * big, cy
        r = 34 * S * big
        rot = math.sin(u * 20) * 0.3 if clicked and u < 2.0 else 0.0
        d.ellipse((bx - r, by - r, bx + r, by + r), fill=(255, 255, 255, int(255 * a)))
        d.polygon([(bx - 18 * S * big + rot * 20, by + 14 * S * big), (bx + 18 * S * big + rot * 20, by + 14 * S * big),
                   (bx + 12 * S * big, by - 14 * S * big), (bx - 12 * S * big, by - 14 * S * big)], fill=(250, 190, 30, int(255 * a)))
        # hand cursor clicking
        if 0.4 < u < 1.6:
            k = ease((u - 0.4) / 0.6)
            hx, hy = cx + 60 * S * big + (1 - k) * 140 * S, cy + 30 * S * big + (1 - k) * 120 * S
            d.polygon([(hx, hy), (hx + 26 * S, hy + 70 * S), (hx + 38 * S, hy + 44 * S), (hx + 66 * S, hy + 58 * S)],
                      fill=(255, 255, 255, int(255 * a)), outline=(30, 30, 30, int(255 * a)))
        if 1.0 < u < 2.0:
            for k in range(14):
                ang = k * 0.45
                rr = (u - 1.0) * 260 * S
                px, py = cx + math.cos(ang) * rr, cy + math.sin(ang) * rr * 0.6 - (u - 1) * 40 * S
                c = [(255, 90, 90), (255, 220, 60), (90, 200, 255), (140, 230, 120)][k % 4]
                d.rectangle((px - 7 * S, py - 4 * S, px + 7 * S, py + 4 * S), fill=c + (int(255 * a),))

    def _sub_popup(self, d, W, H, S, u, a):
        slide = ease(u / 0.5) * (1 - ease((u - 6.0) / 0.5))
        cx = W - 300 * S
        cy = H + 80 * S - slide * 230 * S
        self._sub_button(d, cx, cy, S, u - 1.5, a)

    # ------------------------------------------------------------------ helpers for stories
    def thumbnail(self, t, text, sub='WATCH TILL THE END!'):
        self.thumb = (t, text, sub)
