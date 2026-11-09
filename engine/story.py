"""Story: cast + locations + camera + music/sfx + titles. A story file builds one of these in build()."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from . import canvas as C
from .canvas import *
from .world import Location, CAM, proj, SKIES
from .characters import spec
from .actor import Actor, win
from . import props as P
from .cast import CAST, make_spec

SHOT_K = {'close': 1.45, 'medium': 2.1, 'full': 2.8, 'wide': 4.3, 'xwide': 7.0}


class Shot:
    def __init__(self, t, on=None, size='medium', move=0.0, dx=0.0, dy=0.0, rect=None, fixed=None, zoom=1.0):
        self.t, self.on, self.size, self.move = t, on, size, move
        self.dx, self.dy, self.rect, self.fixed, self.zoom = dx, dy, rect, fixed, zoom


class Story:
    def __init__(self, title='Jungle Tales', duration=60.0, seed=1, bpm=112):
        self.title = title
        self.duration = duration
        self.duration_hint = duration + 2
        self.seed = seed
        self.bpm = bpm
        self.cast = {}
        self.crowd = []
        self.scenes = []          # (t0, Location)
        self.shots = []
        self.shakes = []          # (t, amount, dur)
        self.music_cues = []      # (t, mood, gain)
        self.sfx_cues = []        # (t, name, gain, pan)
        self.cards = []           # (t0, t1, title, sub, style)
        self.fades = []           # (t, dur, kind) kind 'in'/'out'/'white'
        self.reacts = []          # crowd reactions (t0, t1, kind, target)
        self.thumb = None
        self.props = []           # (t0, t1, kind, fn(t)->(x,D,h), scale, var)
        self._t_check = 0.0
        self.sub_button_only = False   # EP023+: the small subscribe pop-ups show only the button animation (no character)
        self.eyes_open = False    # EP022+: squint/closed eyes only briefly, characters keep big OPEN eyes (actor.pose)
        self.music_fx = False     # EP022+: music transitions (fills / crashes / swells) + evolving long sections (see audio.py)
        self.music_lib = 0.0      # EP023+: share of music sections played by REAL library tracks (engine/musiclib.py)
        self.music_flow = False   # EP023+: fewer, crossfaded music changes - one smooth phase per location (effective_cues)
        self.soft_bass = False    # EP023+: soften deep bass of the procedural music (cartoon-friendly sound)
        self.ep_name = None       # set by run.py (epNNN) - used for the music log
        self.lighting = False     # v2 lighting (EP012+): body shading, long soft shadows, sun glow, soft background depth
        self.subs = []            # subscribe pop-ups: (t0, dur, actor name)

    def light_dir(self, t):
        """+1 = light comes from the right (sun), -1 = from the left (moon at night)"""
        return -1 if self.loc_at(t).sky == 'night' else 1

    def kite(self, t0, t1, kind, holder, keys=None, follow=None, off=(0.6, 0.0, 3.2), scale=1.0, var=0, hand='R', wobble=0.25):
        """a kite in the sky on a string held by `holder` (actor, or None = no string).
        keys=[(t, (x, D, h)), ...] keyframes (smooth) OR follow=actor + off=(dx, dD, dh) relative to it.
        The kite sways (wobble) and the string sags from the holder's hand to the kite."""
        def pos(t):
            if follow is not None:
                x, D, h = follow.world_pos(t)
                bx, bD, bh = x + off[0], D + off[1], h + off[2]
            else:
                ks = keys
                if t <= ks[0][0]:
                    bx, bD, bh = ks[0][1]
                elif t >= ks[-1][0]:
                    bx, bD, bh = ks[-1][1]
                else:
                    for i in range(len(ks) - 1):
                        if ks[i][0] <= t < ks[i + 1][0]:
                            u = sstep((t - ks[i][0]) / (ks[i + 1][0] - ks[i][0]))
                            a, b = ks[i][1], ks[i + 1][1]
                            bx, bD, bh = lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)
                            break
            return bx + math.sin(t * 1.7) * wobble, bD, bh + math.sin(t * 2.3) * wobble * 0.6

        def rot(t):
            return math.sin(t * 2.1) * 0.12
        self.props.append((t0, t1, kind, pos, scale, var, rot))
        if holder is not None:
            self.strings = getattr(self, 'strings', [])
            self.strings.append((t0, t1, holder, pos, hand))
        return pos

    def add_string(self, t0, t1, holder, pos_fn, hand='R'):
        """extra kite string from holder (hand 'R'/'L', or 'foot' = from the feet, e.g. tangled on a toe) to pos_fn(t)"""
        self.strings = getattr(self, 'strings', [])
        self.strings.append((t0, t1, holder, pos_fn, hand))

    def subscribe_full(self, t0, name=None, dur=3.0):
        """FULL-SCREEN funny subscribe screen (3 s) for the very end of the video"""
        self.subs_full = getattr(self, 'subs_full', [])
        self.subs_full.append((t0, dur, name))
        for (dt, snd, g) in ((0.0, 'whoosh_up', 0.7), (0.25, 'pop', 0.9), (1.25, 'pop', 1.0), (1.3, 'ding', 1.0), (1.45, 'cheer', 0.7),
                             (1.7, 'bell_soft', 0.9), (2.1, 'bell_soft', 0.8), (2.4, 'tada', 0.6)):
            self.sfx(t0 + dt, snd, g)

    def subscribe(self, t0, name=None, dur=6.6):
        """funny SUBSCRIBE pop-up at the bottom of the screen: `name` (a cast member) pops up, a hand clicks the
        red button (it turns grey SUBSCRIBED), the bell rings. Put it over the end card."""
        self.subs.append((t0, dur, name))
        for (dt, snd, g) in ((0.0, 'pop', 0.8), (0.1, 'boing', 0.6), (1.2, 'whoosh', 0.5), (2.1, 'pop', 1.0), (2.15, 'ding', 0.9),
                             (2.4, 'cheer', 0.5), (3.1, 'bell_soft', 0.8), (3.6, 'bell_soft', 0.7), (dur - 0.6, 'whoosh_down', 0.5)):
            self.sfx(t0 + dt, snd, g)

    # ---------------------------------------------------------------- building
    def location(self, t0=0.0, **kw):
        loc = Location(**kw)
        self.scenes.append((t0, loc))
        self.scenes.sort(key=lambda a: a[0])
        return loc

    def loc_at(self, t):
        cur = self.scenes[0][1]
        for t0, loc in self.scenes:
            if t >= t0:
                cur = loc
        return cur

    def add(self, name, x=0.0, D=6.0, turn=0.0, h=0.0, as_name=None, **overrides):
        """add a cast member by its locked name (see engine/cast.py) at (x, D)"""
        sp = make_spec(name, **overrides)
        a = Actor(self, as_name or name, sp, x, D, turn, h)
        self.cast[as_name or name] = a
        return a

    def extra(self, kind, x, D, style='dance', female=False, acc=None, react=True, **kw):
        """background crowd animal (not locked; any species)"""
        sp = spec(kind, female=female, acc=acc, **kw)
        a = Actor(self, 'crowd%d' % len(self.crowd), sp, x, D, 0, 0, crowd=True)
        a._crowd_style = style
        a._react = react
        self.crowd.append(a)
        return a

    def crowd_react(self, t0, t1, kind, target=None):
        """kind: surprise clap laugh cheer look gasp — all crowd extras react"""
        self.reacts.append((t0, t1, kind, target))

    def shot(self, t, on=None, size='medium', move=0.0, dx=0.0, dy=0.0, zoom=1.0):
        """camera shot from time t. on: list of actor names to frame (tracks them while they move).
        size: close | medium | full | wide | xwide. move: seconds of smooth camera move (0 = cut)"""
        if isinstance(on, str):
            on = [on]
        self.shots.append(Shot(t, on, size, move, dx, dy, zoom=zoom))
        self.shots.sort(key=lambda s: s.t)

    def shot_rect(self, t, x0, x1, D, h0=0.0, h1=4.0, move=0.0):
        """frame a world rectangle (establishing shots)"""
        self.shots.append(Shot(t, None, 'rect', move, rect=(x0, x1, D, h0, h1)))
        self.shots.sort(key=lambda s: s.t)

    def shot_fixed(self, t, camx, cy, Z, move=0.0):
        self.shots.append(Shot(t, None, 'fixed', move, fixed=(camx, cy, Z)))
        self.shots.sort(key=lambda s: s.t)

    def prop(self, kind, t0, t1, x, D, h=0.0, scale=1.0, var=0):
        """an item lying/standing in the world from t0 to t1 (e.g. a basket on the ground)"""
        self.props.append((t0, t1, kind, lambda t: (x, D, h), scale, var))

    def drop(self, kind, t0, t1, frm, to, arc=0.0, scale=1.0, var=0, stay=0.0):
        """item moves from frm=(x,D,h) to to=(x,D,h) like falling (accelerating); arc>0 throws it in an arc.
        stay: seconds it remains at `to` afterwards"""
        def f(t):
            u = clamp((t - t0) / max(1e-6, t1 - t0))
            k = u * u if arc == 0 else u
            return (lerp(frm[0], to[0], u), lerp(frm[1], to[1], u), lerp(frm[2], to[2], k) + arc * 4 * u * (1 - u))
        self.props.append((t0, t1 + stay, kind, f, scale, var))

    def roll(self, kind, t0, t1, pts, scale=1.0, radius=0.17, bounce=0.0, bounces=None, spin=1.0, rot0=None,
             stay=0.0, var=0, ease=False, tumble=None):
        """item rolls/tumbles along ground points pts=[(x,D),...] (first point = start) from t0 to t1.
        radius: rolling radius in metres (rotation = distance / radius * spin); bounce: hop height;
        bounces: number of hops (default ~1 per metre). The item sits radius*scale above the ground.
        stay: seconds it rests at the end. tumble=(half_length, half_thickness) in metres makes a long item
        tumble end over end with its tip touching the ground (height follows the rotation). Returns the end point."""
        P = [tuple(q) for q in pts]
        seglen = [math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]) for i in range(len(P) - 1)]
        total = sum(seglen) or 1e-6
        nb = bounces if bounces is not None else max(1, int(round(total)))
        r = radius * scale

        def at(u):
            d = u * total
            for i, L in enumerate(seglen):
                if d <= L or i == len(seglen) - 1:
                    k = clamp(d / L) if L > 0 else 1.0
                    return lerp(P[i][0], P[i + 1][0], k), lerp(P[i][1], P[i + 1][1], k), d, (P[i + 1][0] - P[i][0])
                d -= L
            return P[-1][0], P[-1][1], total, 1.0

        def uu(t):
            u = clamp((t - t0) / max(1e-6, t1 - t0))
            return sstep(u) if ease else u

        sign = 1.0 if P[-1][0] >= P[0][0] else -1.0
        if rot0 is None:
            rot0 = getattr(self, '_last_rot', {}).get(kind, 0.0)
        if tumble:
            # snap the spin so the item comes to rest lying flat (angle = k * pi)
            end = rot0 + sign * spin * total / radius
            tgt = round(end / math.pi) * math.pi
            spin = (tgt - rot0) / (sign * total / radius)
        self._last_rot = getattr(self, '_last_rot', {})
        self._last_rot[kind] = rot0 + sign * spin * total / radius

        def rot(t):
            x, D, d, dx = at(uu(t))
            return rot0 + sign * spin * d / max(1e-6, radius)

        def f(t):
            x, D, d, dx = at(uu(t))
            hop = abs(math.sin(math.pi * nb * uu(t))) * bounce if t < t1 else 0.0
            if tumble:
                a = rot(t)
                base = (abs(math.sin(a)) * tumble[0] + abs(math.cos(a)) * tumble[1]) * scale
            else:
                base = r
            return x, D, base + hop
        self.props.append((t0, t1 + stay, kind, f, scale, var, rot))
        return P[-1]

    def on_actor(self, kind, t0, t1, actor, dh=1.0, dx=0.0, scale=1.0, var=0, dD=-0.03):
        """item stuck to a character (follows it), e.g. cream on Monkey's face: dh = height above the feet
        (dD = depth offset, default just in front of the character; + puts it behind)"""
        def f(t, a=actor):
            x, D, h = a.world_pos(t)
            return x + dx, D + dD, h + dh
        self.props.append((t0, t1, kind, f, scale, var))
        self._follow = getattr(self, '_follow', set())
        self._follow.add(id(self.props[-1]))

    def float_item(self, kind, t0, t1, frm, to, scale=1.0, h=0.0, bob=0.05, rock=0.12, stay=0.0, var=0):
        """item drifts on water from frm=(x,D) to to=(x,D), bobbing and rocking"""
        def f(t):
            u = clamp((t - t0) / max(1e-6, t1 - t0))
            return lerp(frm[0], to[0], u), lerp(frm[1], to[1], u), h + math.sin(t * 3.1) * bob

        def rot(t):
            return math.sin(t * 2.3) * rock
        self.props.append((t0, t1 + stay, kind, f, scale, var, rot))

    def spin_drop(self, kind, t0, t1, frm, to, arc=0.0, scale=1.0, turns=1.0, rot0=0.0, stay=0.0, var=0):
        """like drop() but the item spins `turns` times on the way (rot0 = start angle, radians)"""
        self.drop(kind, t0, t1, frm, to, arc, scale, var, stay)
        self._last_rot = getattr(self, '_last_rot', {})
        self._last_rot[kind] = rot0 + 2 * math.pi * turns
        e = self.props.pop()
        self.props.append(e + ((lambda t: rot0 + 2 * math.pi * turns * clamp((t - t0) / max(1e-6, t1 - t0))),))

    def shake(self, t, amount=8.0, dur=0.35):
        self.shakes.append((t, amount, dur))

    def music(self, t, mood, gain=1.0, **var):
        """mood: any key of audio.MOODS. Optional variation (anti-repetition, EP017+):
        lead='steel'|'flute'|..., drums='bossa'|..., bass='slap'|..., scale='dorian'|...,
        key=+3 (semitone shift), bpm=+10 (tempo shift) or bpm_set=140, chords=[0,5,9,7].
        EP023+: lib=True (real library track for this section) | lib='Fun Vibe' (exact track) | lib=False (procedural);
        s.music_lib = 0.5 picks real tracks for ~half the sections automatically (engine/musiclib.py)."""
        self.music_cues.append((t, mood, gain, var) if var else (t, mood, gain))
        self.music_cues.sort(key=lambda a: a[0])

    def effective_cues(self):
        """the music cues that really play. music_flow=True (EP023+ owner: 'ik flow ho, bar bar mood na badle'): a new
        section only starts at a new location (scene start), after a 'none' pause, or when the current one has played
        >= FLOW_MIN s - all other cues are dropped (the running music just continues)."""
        cues = sorted(self.music_cues, key=lambda c: c[0])
        if not getattr(self, 'music_flow', False):
            return cues
        starts = [t for (t, _) in self.scenes]
        out = []
        for c in cues:
            if not out:
                out.append(c)
                continue
            at_scene = any(abs(c[0] - st) < 1.5 for st in starts)
            if c[1] == 'none' or out[-1][1] == 'none' or at_scene or c[0] - out[-1][0] >= self.FLOW_MIN:
                out.append(c)
        return out

    FLOW_MIN = 26.0

    def sfx(self, t, name, gain=1.0, pan=0.0):
        self.sfx_cues.append((t, name, gain, pan))

    def title_card(self, t0, t1, title, sub=None):
        self.cards.append((t0, t1, title, sub, 'title'))

    def title_banner(self, t0, t1, title, icon='leaf'):
        """EP023+ opening title (replaces the old 'Jungle Tales' banner): the EPISODE TITLE in a slim pill at the very top,
        a round animated badge with an episode icon (shark fish giraffe hippo turtle leaf star bubble sun moon) and a small
        'JUNGLE ZONE' tag. It slides in with a bounce. `python -m engine.qa` checks that no character's head is under it."""
        self.cards.append((t0, t1, title, icon, 'banner'))

    def end_card(self, t0, t1, text='The End', sub=None):
        self.cards.append((t0, t1, text, sub, 'end'))

    def caption(self, t0, t1, text):
        """small on-screen text (e.g. 'Next morning...')"""
        self.cards.append((t0, t1, text, None, 'caption'))

    def fade(self, t, dur=0.6, kind='out'):
        """kind: 'out' (to black), 'in' (from black), 'dip' (black dip centred on t)"""
        self.fades.append((t, dur, kind))

    def thumbnail(self, t, title, sub=None, color=(255, 214, 40), rect=None, faces=None):
        """rect=(x0, x1, D, h0, h1) frames the thumbnail with its own camera; faces={'monkey': dict(mouth='wow', ...)}
        sets thumbnail-only expressions (neither is used in the video)"""
        self.thumb = (t, title, sub, color)
        self.thumb_rect = rect
        self.thumb_faces = faces or {}

    # ---------------------------------------------------------------- helpers
    def shadow_color(self, x, D):
        loc = self.loc_at(self._t)
        base = (62, 104, 40)
        for e in loc.elements:
            k = e['kind']
            if k == 'floor' and math.hypot(x - e['x'], D - e['D']) < e.get('r', 4.7):
                base = (106, 152, 64)
            elif k == 'path':
                pts = e['points']
                for i in range(len(pts) - 1):
                    ax, aD = pts[i]
                    bx, bD = pts[i + 1]
                    vx, vD = bx - ax, bD - aD
                    L2 = vx * vx + vD * vD + 1e-9
                    u = clamp(((x - ax) * vx + (D - aD) * vD) / L2)
                    if math.hypot(x - (ax + u * vx), D - (aD + u * vD)) < e.get('width', 1.6) / 2:
                        base = (128, 92, 56)
            elif k == 'sand' and math.hypot(x - e['x'], D - e['D']) < e.get('r', 3):
                base = (200, 172, 116)
            elif k == 'bridge' and abs(x - e['x']) < e.get('width', 1.4) / 2 and e['D0'] - 0.4 < D < e['D1'] + 0.4:
                base = (110, 74, 42)
        if loc.ground == 'sand':
            base = mix(base, (200, 172, 116), 0.7)
        if loc.ground == 'seabed':
            base = (120, 140, 140)
        if loc.ground in ('city', 'mall', 'deck', 'metro'):
            base = {'city': (150, 148, 142), 'mall': (196, 186, 170), 'deck': (150, 110, 72), 'metro': (176, 172, 166)}[loc.ground]
            for e in loc.elements:
                if e['kind'] == 'pier' and e.get('x0', -60) < x < e['x1'] and e.get('D0', 1.0) < D < e['D1']:
                    base = (150, 110, 72)
                if e['kind'] == 'ice_rink' and ((x - e['x']) / e.get('r', 6.0)) ** 2 + ((D - e['D']) / e.get('rd', 2.2)) ** 2 < 1:
                    base = (150, 190, 214)
        if loc.ground == 'clouds':
            base = (126, 86, 52)
        if loc.ground == 'cloudland':
            base = (206, 196, 232) if loc.sky != 'sunset' else (226, 182, 196)
        if loc.ground == 'dry':
            base = (150, 116, 70)
        if loc.ground == 'rocky':
            base = (100, 94, 88)
        if loc.ground == 'cave':
            base = (52, 42, 62)
        if loc.ground == 'snow':
            base = (190, 206, 230)
            for e in loc.elements:
                if e['kind'] == 'ice_lake' and ((x - e['x']) / e.get('r', 4.0)) ** 2 + ((D - e['D']) / e.get('rd', 1.6)) ** 2 < 1:
                    base = (130, 180, 214)
        if loc.sky == 'night':
            base = shade(base, 0.6)
        return base

    # ---------------------------------------------------------------- camera
    def _frame_shot(self, sh, t):
        if sh.fixed:
            return sh.fixed
        if sh.rect:
            x0, x1, D, h0, h1 = sh.rect
            camx = (x0 + x1) / 2
            CAM.x = camx
            ax, ay, s = proj(x0, D, h1)
            bx, by, _ = proj(x1, D, h0)
            w, hgt = abs(bx - ax), abs(by - ay)
            Z = min(1280 / max(w, 1), 720 / max(hgt, 1)) * 0.95
            return camx, (ay + by) / 2, clamp(Z, 0.35, 12 if getattr(self, 'tight_rects', False) else 4)
        acts = [self.cast[n] for n in (sh.on or []) if n in self.cast] or list(self.cast.values())[:1]
        pts = [a.world_pos(t) for a in acts]
        camx = sum(p[0] for p in pts) / len(pts) + sh.dx
        CAM.x = camx
        x0 = y0 = 1e9
        x1 = y1 = -1e9
        for a, (x, D, h) in zip(acts, pts):
            bx, by, s = proj(x, D, h)
            ksz = a.size_at(t) if hasattr(a, 'size_at') else 1.0
            top = by - a.sp['H'] * s * ksz
            hw = max(a.sp['bw'], 0.35) * 0.7 * s * ksz
            x0, x1 = min(x0, bx - hw), max(x1, bx + hw)
            y0, y1 = min(y0, top), max(y1, by)
        hgt = max(y1 - y0, 10)
        wid = max(x1 - x0, 10)
        k = SHOT_K.get(sh.size, 2.4)
        vis_h = hgt * k
        vis_w = max(wid + hgt * (k - 1) * 0.9, wid * 1.25)
        Z = min(720 / vis_h, 1280 / vis_w) * sh.zoom
        zmax = 4.0 / max(0.25, min([a.size_at(t) for a in acts] or [1.0]))
        Z = clamp(Z, 0.4, zmax)
        if sh.size == 'close':
            cy = y0 + hgt * 0.42
        else:
            cy = (y0 + y1) / 2 - (720 / Z) * 0.04
        return camx, cy + sh.dy, Z

    def camera(self, t):
        if not self.shots:
            return 0.0, 330.0, 0.85
        idx = 0
        for i, sh in enumerate(self.shots):
            if sh.t <= t:
                idx = i
        cur = self.shots[idx]
        a = self._frame_shot(cur, t)
        if cur.move > 0 and idx > 0 and t < cur.t + cur.move:
            b = self._frame_shot(self.shots[idx - 1], t)
            u = sstep((t - cur.t) / cur.move)
            a = (lerp(b[0], a[0], u), lerp(b[1], a[1], u), math.exp(lerp(math.log(b[2]), math.log(a[2]), u)))
        sx = sy = 0.0
        for (ts, am, du) in self.shakes:
            if ts <= t < ts + du:
                k = 1 - (t - ts) / du
                sx += math.sin(t * 90) * am * k
                sy += math.cos(t * 77) * am * k
        return a[0], a[1] + sy, a[2], sx

    # ---------------------------------------------------------------- crowd behaviour
    def _crowd_items(self, t):
        out = []
        b = t / (60.0 / self.bpm) * math.pi
        for i, a in enumerate(self.crowd):
            if a.is_hidden(t):
                continue
            x, D, h = a.world_pos(t)
            if a.track.mv or a.modes or a.gest:
                out += a.items(t)
                continue
            rk = win(self.reacts, t) if a._react else None
            from .characters import default_pose as dp
            sp = a.sp
            ph = i * 0.9
            bb = b + ph
            p = dp(t=t, blink=1.0 if ((t + i * 0.71) % 3.3) < 0.12 else 0.0)
            p['turn'] = math.sin(bb * 0.5) * 0.25
            mood = rk[2] if rk else 'party'
            tgt = rk[3] if rk else None
            dx = 0.0
            if tgt is not None:
                tx = self.cast[tgt].world_pos(t)[0] if isinstance(tgt, str) else tgt[0]
                dx = tx - x
            st = a._crowd_style
            if mood in ('surprise', 'gasp'):
                p.update(turn=clamp(dx * 0.25, -0.7, 0.7), mouth='o', eyes='wide', brows='up', armL=(0.9, -0.3), armR=(0.9, -0.3),
                         look=(clamp(dx, -1, 1) * 0.6, -0.1), bob=0.03 * sp['H'] * seg(t, rk[0], rk[0] + 0.15))
            elif mood == 'clap' or (st == 'clap' and mood == 'party'):
                c = abs(math.sin(bb))
                p.update(armL=(0.6 + 0.25 * c, -1.6 + 0.6 * c), armR=(0.6 + 0.25 * c, -1.6 + 0.6 * c), mouth='grin',
                         bob=abs(math.sin(bb)) * 0.02 * sp['H'])
                if mood == 'clap':
                    p['turn'] = clamp(dx * 0.2, -0.6, 0.6)
            elif mood == 'laugh':
                p.update(mouth='laugh', eyes='happy', bob=abs(math.sin(t * 16 + ph)) * 0.03 * sp['H'], armL=(0.7, -1.9),
                         armR=(0.7, -1.9), turn=clamp(dx * 0.2, -0.6, 0.6), tilt=math.sin(t * 8) * 0.06)
            elif mood == 'cheer':
                s = math.sin(t * 10 + ph)
                p.update(armL=(2.8 + 0.15 * s, 0.2), armR=(2.8 - 0.15 * s, 0.2), mouth='grin', eyes='happy',
                         bob=abs(s) * 0.05 * sp['H'])
            elif mood == 'look':
                p.update(turn=clamp(dx * 0.25, -0.7, 0.7), look=(clamp(dx, -1, 1) * 0.6, 0), mouth='smile')
            elif st == 'dance':
                s = math.sin(bb)
                p.update(bob=abs(s) * 0.05 * sp['H'], armL=(2.4 + 0.4 * s, 0.3), armR=(2.4 - 0.4 * s, 0.3),
                         mouth='grin' if i % 2 else 'smile', eyes='happy' if (int(bb / math.pi) + i) % 4 == 0 else 'open',
                         lean=s * 0.06, walk=bb, wamt=0.35)
            elif st == 'sit':
                p.update(sit=1.0, mouth='smile', turn=math.sin(bb * 0.25) * 0.3)
            elif st == 'watch':
                p.update(mouth='smile', turn=0.0)
            else:
                s = math.sin(bb * 0.5)
                p.update(lean=s * 0.07, armL=(0.35 + 0.2 * s, -0.2), armR=(0.35 - 0.2 * s, -0.2), mouth='smile')

            def fn(cv, g, sp=sp, p=p, x=x, D=D):
                bx, by, s = proj(x, D, 0)
                cv.push()
                cv.tr(bx, by)
                cv.sc(s)
                from .characters import draw_char
                draw_char(cv, sp, p)
                cv.pop()

            def sh(cv, g, sp=sp, x=x, D=D):
                bx, by, s = proj(x, D, 0)
                cv.ell(bx, by, sp['bw'] * 0.7 * s, sp['bw'] * 0.2 * s, self.shadow_color(x, D), None, 0)
            out += [(D, fn), (D + 0.03, sh)]
        return out

    # ---------------------------------------------------------------- render one frame
    def render_frame(self, t, out_w=1920, ss=1.5):
        self._t = t
        k = out_w / 1280.0 * ss
        C.configure(k)
        loc = self.loc_at(t)
        cam = self.camera(t)
        CAM.x, CAM.cy, CAM.Z = cam[0], cam[1], cam[2]
        shx = cam[3] if len(cam) > 3 else 0.0
        img = Image.new('RGB', (int(1280 * k), int(720 * k)), (0, 0, 0))
        cv = Cv(img)
        cv.tr(640 + shx, 360)
        cv.sc(CAM.Z)
        cv.tr(-640, -CAM.cy)
        glow = []
        P.draw_background(cv, loc, t)
        if self.lighting and getattr(self, 'depth_blur', False):
            # optional soft focus on the far background (costs ~0.25 s per frame - off by default)
            small = img.resize((img.size[0] // 2, img.size[1] // 2), Image.BILINEAR).filter(ImageFilter.GaussianBlur(0.55 * k))
            img.paste(small.resize(img.size, Image.BILINEAR))
        decals, stands = P.location_items(loc, t, glow)
        decals.sort(key=lambda a: -a[0])
        for D, fn in decals:
            fn(cv, glow)
        items = list(stands)
        for a in self.cast.values():
            items += a.items(t)
        items += self._crowd_items(t)
        for pr in self.props:
            t0, t1, kind, f, sc, var = pr[:6]
            rotf = pr[6] if len(pr) > 6 else None
            if t0 <= t < t1 and (id(pr) in getattr(self, '_follow', ()) or self.loc_at(t) is self.loc_at(t0)):
                # world props stay in the scene they were placed in (they never leak into the next location)
                px, pD, ph = f(t)
                ang = rotf(t) if rotf else 0.0

                def pfn(cv, g, px=px, pD=pD, ph=ph, kind=kind, sc=sc, var=var, ang=ang):
                    from .items import draw_item
                    from .characters import draw_prop
                    bx, by, s = proj(px, pD, ph)
                    cv.push()
                    cv.tr(bx, by)
                    cv.sc(s * sc)
                    if ang:
                        cv.rot(ang)
                    if kind in ('card', 'card_st', 'clipboard', 'stamp', 'banana'):
                        draw_prop(cv, kind, 0, 0, 0)
                    else:
                        draw_item(cv, kind, var)
                    cv.pop()
                items.append((pD - 0.01, pfn))
        for (k0, k1, holder, kpos, hand) in getattr(self, 'strings', []):
            if k0 <= t < k1 and not holder.is_hidden(t) and self.loc_at(t) is self.loc_at(k0):
                hx, hD, hh = holder.world_pos(t)
                sd = 1 if hand == 'R' else -1
                if hand == 'foot':
                    hp = (hx, hD - 0.05, hh)
                else:
                    hp = (hx + sd * holder.sp['bw'] * 0.55, hD - 0.05, hh + holder.sp['H'] * 0.62)
                kp = kpos(t)

                def sfn(cv, g, hp=hp, kp=kp):
                    a = proj(*hp)
                    b = proj(*kp)
                    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + abs(b[0] - a[0]) * 0.12 + 6)
                    cv.line(qbez(a[:2], mid, b[:2], 16), (250, 250, 250), 1.6, cap=False)
                items.append((hD - 0.06, sfn))
        items.sort(key=lambda a: -a[0])
        for D, fn in items:
            if D < 0.35:
                continue
            fn(cv, glow)
        P.overlay_weather(cv, loc, t, glow)
        for (s0, sdur, sname) in self.subs:
            if s0 <= t < s0 + sdur:
                sp_ = None if getattr(self, 'sub_button_only', False) else (self.cast[sname].sp if sname in self.cast else None)
                draw_subscribe(Cv(img), t - s0, sdur, sp_)
        W2, H2 = int(1280 * out_w / 1280), int(720 * out_w / 1280)
        out = img.resize((W2, H2), Image.LANCZOS)
        roll = getattr(loc, 'roll', None)
        if roll:
            # ship rolling on the waves (EP018): roll = (degrees, period) or a function t -> degrees
            ang = roll(t) if callable(roll) else roll[0] * math.sin(2 * math.pi * t / roll[1])
            if abs(ang) > 0.02:
                ra = abs(math.radians(ang))
                zf = math.cos(ra) + math.sin(ra) * W2 / H2 + 0.01      # big enough that no black corner shows
                out = out.rotate(ang, resample=Image.BICUBIC, expand=False)
                cw, ch = int(W2 / zf), int(H2 / zf)
                out = out.crop(((W2 - cw) // 2, (H2 - ch) // 2, (W2 - cw) // 2 + cw, (H2 - ch) // 2 + ch)).resize((W2, H2), Image.BILINEAR)
        arr = np.asarray(out).astype(np.float32)
        # glow
        GL = 4
        gw, gh = img.size[0] // GL, img.size[1] // GL
        gimg = Image.new('RGBA', (gw, gh), (0, 0, 0, 0))
        gd = ImageDraw.Draw(gimg)
        for X, Y, R, c in glow:
            X, Y, R = X / GL, Y / GL, max(R / GL, 1.0)
            if X < -R or Y < -R or X > gw + R or Y > gh + R:
                continue
            for kk, al in ((1.0, 50), (0.6, 80), (0.3, 120)):
                r = R * kk
                gd.ellipse([X - r, Y - r, X + r, Y + r], fill=tuple(c) + (al,))
        gimg = gimg.filter(ImageFilter.GaussianBlur(max(0.6, 3.0 * gw / 640.0))).resize((W2, H2), Image.BILINEAR)
        g = np.asarray(gimg).astype(np.float32)
        fog = 0.0
        for (f0, f1, fa) in getattr(loc, 'fog', ()):
            if f0 <= t < f1:
                fog = max(fog, fa * min(1.0, (t - f0) / 1.5, (f1 - t) / 1.5))
        if fog > 0:
            yy = np.linspace(1.0, 0.75, H2, dtype=np.float32)[:, None, None]
            drift = 0.08 * np.sin(np.linspace(0, 6.0, W2, dtype=np.float32)[None, :, None] + t * 0.7)
            a = np.clip(fog * yy + drift * fog, 0, 0.92)
            arr = arr * (1 - a) + np.array([232, 236, 240], np.float32) * a
        if getattr(loc, 'sunbeams', False):
            if not hasattr(self, '_beams') or self._beams.shape[:2] != (H2, W2):
                yb, xb = np.mgrid[0:H2, 0:W2].astype(np.float32)
                u = (xb / W2 + yb / H2 * 0.45)
                m = np.zeros((H2, W2), np.float32)
                for c0, wdt in ((0.18, 0.05), (0.42, 0.08), (0.63, 0.04), (0.86, 0.07)):
                    m += np.clip(1 - np.abs(u - c0) / wdt, 0, 1) ** 1.5
                self._beams = (m * np.clip(1.2 - yb / H2, 0, 1))[..., None]
            arr = arr + self._beams * np.array([60, 52, 30], np.float32) * (0.85 + 0.15 * math.sin(t * 0.8))
        grade = np.array(SKIES[loc.sky]['grade'], np.float32)
        arr = arr * grade
        arr = arr + g[..., :3] * (g[..., 3:4] / 255.0) * (1.1 if loc.sky == 'night' else 0.85)
        if self.lighting:
            arr = arr * _sunlight(W2, H2, loc.sky)
        for tf in getattr(loc, 'flashes', ()):
            if tf <= t < tf + 0.35:
                a_ = 0.75 * (1 - (t - tf) / 0.35)
                arr = arr * (1 - a_) + 255.0 * a_
        arr = arr * _vignette(W2, H2)
        # fades
        for (tf, du, kind) in self.fades:
            if kind == 'out' and tf <= t < tf + du:
                arr *= 1 - (t - tf) / du
            elif kind == 'out' and t >= tf + du:
                arr *= 0
            elif kind == 'in' and tf <= t < tf + du:
                arr *= (t - tf) / du
            elif kind == 'in' and t < tf:
                arr *= 0
            elif kind == 'dip' and abs(t - tf) < du / 2:
                arr *= abs(t - tf) / (du / 2)
        frame_img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        self._draw_cards(frame_img, t)
        for (f0, fdur, fname) in getattr(self, 'subs_full', []):
            if f0 <= t < f0 + fdur:
                full = Image.new('RGB', (int(1280 * k), int(720 * k)), (0, 0, 0))
                draw_subscribe_full(Cv(full), t - f0, fdur, self.cast[fname].sp if fname in self.cast else None)
                frame_img = full.resize((W2, H2), Image.LANCZOS)
        return frame_img

    def _draw_cards(self, im, t):
        for (t0, t1, title, sub, style) in self.cards:
            if not (t0 <= t < t1):
                continue
            a = min(1.0, (t - t0) / 0.4, (t1 - t) / 0.4)
            draw_title(im, title, sub, style, a, t - t0)

    def thumbnail_image(self, w=1280):
        t, title, sub, color = self.thumb
        rect = getattr(self, 'thumb_rect', None)
        saved = self.shots
        if rect:
            self.shots = sorted(self.shots + [Shot(t - 1e-4, None, 'rect', 0.0, rect=tuple(rect))], key=lambda a: a.t)
            self.shots = [sh for sh in self.shots if not (sh.t > t - 1e-4 and sh.t <= t and not sh.rect == tuple(rect))]
        added = []
        for name, kw in getattr(self, 'thumb_faces', {}).items():
            a = self.cast[name]
            entry = (t - 1e-4, dict(kw))
            a.exprkeys.append(entry)
            a.exprkeys.sort(key=lambda q: q[0])
            added.append((a, entry))
        try:
            im = self.render_frame(t, out_w=w, ss=1.5)
        finally:
            self.shots = saved
            for a, entry in added:
                a.exprkeys.remove(entry)
        return make_thumb(im, title, sub, color)

    # ---------------------------------------------------------------- logic checks
    SOLID = {'nest_tree': 0.6, 'contest_stage': 3.4, 'photo_camera': 0.5, 'barber_pole': 0.3, 'barber_chair': 0.0, 'judges_table': 1.4, 'dj_booth': 2.6, 'photo_booth': 0.0, 'big_cake': 1.9, 'claw_machine': 1.0, 'reception': 2.3, 'revolving_door': 0.0, 'magpie_nest': 1.5, 'drop_pole': 0.5, 'count_screen': 0.0, 'arcade_row': 0.0, 'chandelier': 0.0, 'ball_hook': 0.0, 'snow_palm': 0.3, 'snow_banana': 0.3, 'snow_bamboo': 0.6, 'tall_bamboo': 0.15, 'snow_pile': 1.4, 'xmas_palm': 0.35, 'gift_pile': 0.5, 'ship_crashed': 0.0, 'treehouse': 1.4, 'glow_mushroom': 0.3, 'geyser': 0.5, 'giant_trunk': 1.2, 'icy_tree': 0.4, 'igloo': 1.6, 'snowdrift': 0.8, 'ice_crystals': 0.4, 'snow_sign': 0.1, 'cabin': 2.0, 'bamboo': 0.6, 'tree': 0.45, 'palm': 0.3, 'banana_tree': 0.3, 'big_tree': 1.0, 'stump': 0.45, 'rock': 0.5,
             'hut': 1.6, 'sign': 0.15, 'table': 0.6, 'campfire': 0.5, 'waterfall': 2.5,
             'blossom_tree': 0.4, 'acacia': 0.35, 'autumn_tree': 0.45, 'hollow_log': 1.4, 'ruin_wall': 3.0, 'statue': 0.5, 'pillar': 0.35, 'cactus': 0.35, 'scoreboard': 0.9, 'baobab': 1.4, 'pride_rock': 2.4, 'windmill': 0.8, 'hive_cliff': 1.9, 'poster': 0.9, 'drums': 0.8, 'stage': 2.2, 'red_mesa': 1.2, 'coral': 0.45, 'mural': 1.8, 'bell_tower': 1.3, 'traffic_light': 0.15, 'lamp_post': 0.12, 'bench': 1.0, 'building': 3.0,
             'house': 2.0, 'crane': 0.6, 'bricks': 0.6, 'clock_tower': 1.2, 'fruit_cart': 1.1, 'bus_stop': 1.4, 'clothes_rack': 0.9, 'lighthouse': 1.3, 'board': 1.0, 'sandbags': 1.5, 'palisade': 2.5, 'team_flag': 0.1, 'catapult': 1.0,
             'water_barrel': 0.5, 'old_mango_tree': 0.8, 'tent': 1.4,
             'container': 3.0, 'hydrant': 0.25, 'temp_sign': 0.12, 'plant_pot': 0.5, 'stall': 1.3,
             'post_office': 2.2, 'dam': 3.2, 'lodge': 1.5, 'hollow_tree': 0.9, 'big_mushroom': 0.35, 'berry_bush': 0.6, 'burrow': 1.4,
             'dry_tree': 0.4, 'lifeguard_tower': 1.2, 'redwood': 1.3, 'joshua_tree': 0.35, 'beach_umbrella': 0.12, 'smile_poster': 0.15, 'ship_deck': 0.25, 'tiki_torch': 0.08, 'cloud_house': 1.3, 'rain_fountain': 0.8, 'crystal': 0.4, 'stalagmite': 0.35, 'cloud_castle': 4.5,
             'prize_sunflower': 0.2, 'show_poster': 0.6, 'dew_drop': 0.55, 'giant_stem': 0.8, 'ant_city': 3.6, 'giant_tulip': 0.3, 'giant_daisy': 0.3,
             'toolbox': 3.4, 'giant_pot': 2.0, 'berry_tree': 1.2, 'toad_home': 1.6,
             'giraffe_house': 2.4, 'haystack': 0.9, 'stripe_fence': 0.0, 'termite_mound': 0.7, 'tall_tree': 0.4, 'cup_board': 0.9,
             'reef_coral': 0.5, 'sunken_boat': 1.4, 'stilt_hut': 1.4,
             'shell_house': 1.3, 'shoal_poster': 0.9, 'whale_stage': 0.0, 'bubble_lamp': 0.12,
             'picnic_food': 2.4, 'fest_board': 0.3, 'clover': 0.3, 'dandelion': 0.2, 'giant_dog': 3.6, 'flower_pot': 2.6,
             'ant_gate': 0.0, 'matchbox_stage': 0.0,
             'bridge_tower': 0.0, 'clock_face': 0.0, 'gondola': 0.0}
    WET_OK = ('stilt_hut', 'rowboat', 'coconut_island', 'jetty', 'open_sea', 'canal', 'hot_spring', 'canal_houses', 'cliff_village', 'volcano', 'island_turtle', 'lightning', 'red_bridge', 'bay_rail', 'ship', 'pier', 'lighthouse', 'dock', 'fireworks', 'stone_bridge', 'giant_trunk', 'rock', 'waterfall', 'bridge', 'river', 'pond', 'path', 'floor', 'sand', 'mud', 'carrot_patch',
              'flowers', 'fern', 'bigleaf', 'lights')

    def water_at(self, loc, x, D):
        """'river' / 'pond' if (x, D) is open water in loc (not on a bridge or a stepping lily pad), else None"""
        for e in loc.elements:
            if e['kind'] == 'log_bridge' and e.get('fall') and self._t_check >= e['fall'][1] and e['x0'] - 0.2 < x < e['x1'] + 0.2 and abs(D - e['D']) < 0.45:
                return None
            if e['kind'] == 'xbridge' and self._t_check >= e.get('built', -1) and e['x0'] - 0.2 < x < e['x1'] + 0.2 and abs(D - e['D']) < e.get('w', 1.2) / 2 + 0.2:
                return None
            if e['kind'] == 'jetty' and e['x0'] - 0.1 < x < e['x1'] + 0.1 and abs(D - e['D']) < e.get('w', 1.4) / 2 + 0.15:
                return None
            if e['kind'] == 'pier' and e.get('x0', -60.0) - 0.1 < x < e['x1'] + 0.1 and e.get('D0', 1.0) - 0.2 < D < e['D1'] + 0.2:
                return None
            if e['kind'] in ('bridge', 'stone_bridge') and abs(x - e['x']) < e.get('width', 1.4) / 2 and e['D0'] - 0.4 < D < e['D1'] + 0.4:
                gp = e.get('gap')
                if not (gp and gp[0] < D < gp[1]):
                    return None
        if loc.ground == 'cloudland':
            # cloud city: the whole floor is soft walkable cloud - except the holes (sky_gap) not covered by a cloud bridge
            for e in loc.elements:
                if e['kind'] == 'cloud_bridge' and e['x0'] - 0.1 < x < e['x1'] + 0.1 and abs(D - e['D']) < e.get('w', 1.2) / 2 + 0.1:
                    return None
            for e in loc.elements:
                if e['kind'] == 'sky_gap' and ((x - e['x']) / e.get('r', 2.0)) ** 2 + ((D - e['D']) / e.get('rd', 0.9)) ** 2 < 0.85:
                    return 'sky (hole in the clouds)'
            return None
        if loc.ground == 'clouds':
            # treetop scenes: only decks and rope bridges are solid floor - everything else is open sky
            on = False
            for e in loc.elements:
                if e['kind'] == 'deck' and abs(x - e['x']) < e.get('w', 3.0) + 0.1 and abs(D - e['D']) < e.get('d', 1.2) + 0.1:
                    on = True
                if e['kind'] == 'rope_bridge' and e['x0'] - 0.1 < x < e['x1'] + 0.1 and abs(D - e['D']) < e.get('width', 0.9) / 2 + 0.1:
                    on = True
            if not on:
                return 'sky (off the platform)'
        for e in loc.elements:
            k = e['kind']
            if k == 'river' and e['D0'] + 0.15 < D < e['D1'] - 0.15:
                return 'river'
            if k == 'open_sea' and D > e.get('D0', 11.6) + 0.1:
                return 'sea'
            if k == 'canal' and e['D0'] + 0.1 < D < e['D1'] - 0.1:
                return 'canal'
            if k == 'hot_spring' and ((x - e['x']) / e.get('r', 1.8)) ** 2 + ((D - e['D']) / e.get('rd', 0.7)) ** 2 < 0.85:
                return 'hot spring'
            if k == 'lotus_pond':
                r = e.get('r', 5.0)
                rd = e.get('rd', r * 0.4)
                if ((x - e['x']) / r) ** 2 + ((D - e['D']) / rd) ** 2 < 0.9:
                    if any(math.hypot(x - px, (D - pD) * 1.5) < 0.55 for (px, pD) in e.get('stones', [])):
                        return None
                    return 'pond'
            if k == 'stream' and e['x0'] + 0.1 < x < e['x1'] - 0.1 and e.get('D0', 4.0) < D < e.get('D1', 30.0):
                return 'stream'
            if k == 'fountain':
                r = e.get('r', 1.8)
                rd = e.get('rd', 0.7)
                if ((x - e['x']) / r) ** 2 + ((D - e['D']) / rd) ** 2 < 0.9:
                    return 'fountain'
            if k == 'paddy' and e['x0'] + 0.1 < x < e['x1'] - 0.1 and e['D0'] + 0.1 < D < e['D1'] - 0.1:
                return 'paddy'
            if k == 'ice_hole' and math.hypot(x - e['x'], (D - e['D']) * 2.2) < e.get('r', 0.45):
                return 'pond'
            if k == 'pond':
                r = e.get('r', 2.5)
                rd = e.get('rd', r * 0.75)
                if ((x - e['x']) / r) ** 2 + ((D - e['D']) / rd) ** 2 < 0.85:
                    if any(math.hypot(x - px, (D - pD) * 1.5) < 0.5 for (px, pD) in e.get('pads', [])):
                        return None
                    return 'pond'
        return None

    def logic_check(self, step=0.2):
        """common-sense problems: characters standing/walking on water, characters passing through
        solid things (trees, rocks, huts...) at the same depth, solid scenery placed in water,
        a river/pond that never moves. Use mode 'swim' (or an `ok_water` window) when wading is intended."""
        issues = []
        for t0, loc in self.scenes:
            for e in loc.elements:
                if e['kind'] in self.SOLID and e['kind'] not in self.WET_OK and self.water_at(loc, e['x'], e['D']):
                    issues.append('scenery %s at x=%.1f D=%.1f stands IN the water (scene from %.1fs)' % (e['kind'], e['x'], e['D'], t0))
                if e['kind'] == 'lights':
                    for (px, pD) in e.get('points', []):
                        if self.water_at(loc, px, pD):
                            issues.append('lights pole at x=%.1f D=%.1f stands IN the water (scene from %.1fs)' % (px, pD, t0))
        actors = list(self.cast.items()) + [('extra%d(%s)' % (i, a.sp['kind']), a) for i, a in enumerate(self.crowd)]
        for name, a in actors:
            last = {}
            t = 0.0
            while t < self.duration:
                if a.is_hidden(t):
                    t += step
                    continue
                loc = self.loc_at(t)
                self._t_check = t
                x, D, h = a.world_pos(t)
                ok_water = any(m[0] <= t < m[1] and m[2] in ('swim', 'float', 'carried') for m in a.modes) or \
                    any(w0 <= t < w1 for (w0, w1) in getattr(a, 'ok_water', []))
                if h < 0.08 and not ok_water:
                    w = self.water_at(loc, x, D)
                    if w:
                        if t - last.get('w', -9) > 1.0:
                            issues.append('%.1fs %s stands on %s water at x=%.1f D=%.1f (use a bridge/pads, or show splash+swim)' % (t, name, w, x, D))
                        last['w'] = t
                climbing = any(m[2] == 'climb' and m[0] - 1.0 <= t < m[1] + 1.0 for m in a.modes)
                on_top = max(a.world_pos(min(self.duration, max(0.0, t + dt)))[2] for dt in (-0.4, 0.0, 0.4)) > 0.3
                for e in ([] if (climbing or on_top) else loc.elements):
                    r = self.SOLID.get(e['kind'])
                    if e['kind'] == 'snow_pile' and e.get('burst') is not None and t >= e['burst']:
                        r = 0          # EP025: a burst snow pile is only flat lumps now
                    if r and abs(D - e['D']) < 0.35 and abs(x - e['x']) < r * e.get('scale', 1.0) * 0.8 and h < 1.5:
                        key = 's%d' % id(e)
                        if t - last.get(key, -9) > 1.5:
                            issues.append('%.1fs %s goes THROUGH %s at x=%.1f D=%.1f (walk around it / change D)' % (t, name, e['kind'], e['x'], e['D']))
                        last[key] = t
                t += step
        return issues

    def visible(self, t, name):
        """is actor `name` fully inside the frame at t (used by checks)"""
        a = self.cast[name]
        if a.is_hidden(t):
            return True
        cam = self.camera(t)
        CAM.x, CAM.cy, CAM.Z = cam[0], cam[1], cam[2]
        x, D, h = a.world_pos(t)
        bx, by, s = proj(x, D, h)
        top = by - a.sp['H'] * s * a.size_at(t)
        X0, Y0 = 640 + (bx - 640) * CAM.Z, 360 + (top - CAM.cy) * CAM.Z
        X1, Y1 = X0, 360 + (by - CAM.cy) * CAM.Z
        return -10 < X0 < 1290 and Y0 > -40 and Y1 < 760 + 40


_SUN = {}
def _sunlight(w, h, sky):
    """multiplicative light map: warm sun glow from the top-right (day/sunset), cool moonlight from the top-left (night),
    slightly darker bottom corners -> more depth"""
    key = (w, h, sky)
    if key not in _SUN:
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        if sky == 'night':
            cx, cy, col, st = 0.12 * w, -0.25 * h, (0.9, 0.95, 1.12), 0.10
        elif sky == 'sunset':
            cx, cy, col, st = 0.92 * w, -0.15 * h, (1.12, 1.0, 0.86), 0.16
        else:
            cx, cy, col, st = 0.88 * w, -0.2 * h, (1.08, 1.05, 0.96), 0.12
        d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / (1.25 * w)
        g = np.clip(1.0 - d, 0.0, 1.0) ** 1.6
        m = np.empty((h, w, 3), np.float32)
        for c in range(3):
            m[..., c] = 1.0 - 0.06 + g * (col[c] - 1.0 + st)
        _SUN[key] = m
    return _SUN[key]


def draw_subscribe(cv, lt, dur, sp=None):
    """the subscribe pop-up in the bottom-right corner (logical 1280x720 px). lt = time since start.
    A white sticker panel slides up; the episode's character pops up behind it, waves, points; a cartoon hand
    clicks the red SUBSCRIBE button (it turns grey SUBSCRIBED + tick), the bell rings; it all slides away."""
    from .characters import draw_char, default_pose
    from . import items as IT
    def back(u):
        u = clamp(u)
        c = 1.70158
        return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
    up = back(lt / 0.5) * (1.0 - sstep(clamp((lt - (dur - 0.6)) / 0.5)))
    oy = (1.0 - up) * 260
    clicked = lt >= 2.1
    press = 0.9 if 2.05 <= lt < 2.3 else 1.0
    if sp is None and lt < 2.05:
        press *= 1.0 + 0.07 * abs(math.sin(lt * 7))        # button-only version: the button 'breathes' to grab attention
    X0, X1, Y0, Y1 = 800.0, 1250.0, 588.0 + oy, 706.0 + oy
    bx, by = 1000.0, (Y0 + Y1) / 2
    # character popping up behind the panel
    if sp is not None:
        p = default_pose(t=lt, blink=1.0 if (lt % 2.7) < 0.12 else 0.0)
        if lt < 1.3:
            p.update(armR=(2.7 + 0.35 * math.sin(lt * 12), 0.3), mouth='grin', eyes='open', brows='up', turn=0.25)
        elif lt < 2.1:
            p.update(armR=(1.5, 0.05), mouth='o', eyes='wide', brows='up', turn=0.4)
        elif lt < 3.1:
            p.update(armL=(2.8, 0.2), armR=(2.8, 0.2), mouth='laugh', eyes='happy', brows='up', bob=0.06 * abs(math.sin(lt * 14)))
        else:
            p.update(armR=(2.7 + 0.35 * math.sin(lt * 12), 0.3), mouth='tongue' if int(lt * 2) % 2 else 'grin', eyes='happy', turn=0.25)
        H = sp['H']
        sc = 190.0 / max(1.1, H)
        vis = 128.0 + (sp['H'] < 1.3) * 20
        cv.push()
        cv.tr(880, Y0 - vis + H * sc + (1.0 - sstep(clamp((lt - 0.2) / 0.4))) * 150 + (1.0 - up) * 120)
        cv.sc(sc)
        draw_char(cv, sp, p)
        cv.pop()
    # sticker panel
    r = 26.0
    pts = (ell_pts(X0 + r, Y0 + r, r, r, 0, 8, math.pi, 1.5 * math.pi) + ell_pts(X1 - r, Y0 + r, r, r, 0, 8, 1.5 * math.pi, 2 * math.pi) +
           ell_pts(X1 - r, Y1 - r, r, r, 0, 8, 0, 0.5 * math.pi) + ell_pts(X0 + r, Y1 - r, r, r, 0, 8, 0.5 * math.pi, math.pi))
    cv.poly([(x + 4, y + 6) for x, y in pts], (30, 30, 40), None, 0)
    cv.poly(pts, (252, 252, 248), (40, 40, 50), 3.0)
    # button
    cv.push()
    cv.tr(bx, by)
    cv.sc(press)
    col = (130, 130, 136) if clicked else (228, 30, 40)
    w, h = 150, 34
    bp = ell_pts(-w + 34, 0, 34, h, 0, 16, math.pi / 2, 3 * math.pi / 2) + ell_pts(w - 34, 0, 34, h, 0, 16, -math.pi / 2, math.pi / 2)
    cv.poly([(x, y + 5) for x, y in bp], (90, 30, 30) if not clicked else (70, 70, 76), None, 0)
    cv.poly(bp, col, (255, 255, 255), 3.0)
    cv.text(14 if clicked else 8, 1, 'SUBSCRIBED' if clicked else 'SUBSCRIBE', 27, (255, 255, 255), FONT_SANS)
    if clicked:
        cv.line([(-130, 0), (-121, 10), (-105, -10)], (255, 255, 255), 5.0)
    else:
        cv.poly([(-126, -11), (-126, 11), (-110, 0)], (255, 255, 255), None, 0)
    cv.pop()
    # bell (rings after the click)
    ring = math.sin((lt - 3.0) * 18) * 0.35 * math.exp(-(lt - 3.0) * 1.5) if lt >= 3.0 else 0.0
    gx, gy = 1200.0, by
    cv.push()
    cv.tr(gx, gy)
    cv.circ(0, 0, 33, (255, 236, 160) if lt >= 3.0 else (240, 240, 244), (60, 60, 70), 2.5)
    cv.rot(ring)
    cv.tr(0, 16)
    cv.sc(44)
    IT.draw_bell(cv, 0)
    cv.pop()
    if 3.0 <= lt < 4.6:
        for j, a in enumerate((-1.0, -0.55, 0.55, 1.0)):
            r0 = 40 + 6 * math.sin(lt * 20 + j)
            cv.line([(gx + math.sin(a) * r0, gy - math.cos(a) * r0), (gx + math.sin(a) * (r0 + 15), gy - math.cos(a) * (r0 + 15))],
                    (250, 190, 30), 4.5)
    if sp is None and 2.1 <= lt < 3.6:
        # button-only version: a confetti burst after the click
        u = (lt - 2.1) / 1.5
        for j in range(18):
            an = j * 2 * math.pi / 18 + 0.3
            sp_ = 170 + 110 * ((j * 7) % 5) / 4.0
            px = bx + math.cos(an) * sp_ * u
            py = by - 10 + math.sin(an) * sp_ * u * 0.6 + 140 * u * u
            col_ = [(255, 90, 90), (255, 210, 60), (90, 200, 255), (140, 230, 110), (230, 130, 250)][j % 5]
            cv.poly([(px - 9, py - 4), (px + 9, py - 4), (px + 9, py + 4), (px - 9, py + 4)], col_, None, 0)
    # cartoon hand cursor glides in from the bottom and clicks
    if 1.0 <= lt < 3.4:
        u = sstep(clamp((lt - 1.2) / 0.8))
        hx = lerp(1150, bx + 50, u)
        hy = lerp(800, by + 26, u) + (7 if 2.05 <= lt < 2.3 else 0)
        cv.push()
        cv.tr(hx, hy)
        cv.rot(-0.35)
        cv.sc(1.15)
        cv.poly([(-9, -34), (9, -34), (10, 0), (22, 4), (22, 26), (-16, 26), (-18, 4), (-9, 0)], (255, 255, 255), (30, 30, 36), 2.5)
        cv.line([(-9, 2), (-9, 14)], (30, 30, 36), 1.6)
        cv.line([(4, 3), (4, 14)], (30, 30, 36), 1.6)
        cv.pop()
        if 2.05 <= lt < 2.7:
            rr = (lt - 2.05) * 140
            cv.line(ell_pts(bx + 40, by + 18, rr, rr * 0.6, 0, 24), (255, 210, 60), 3.5)


def draw_subscribe_full(cv, lt, dur, sp=None):
    """full-screen end subscribe screen (logical 1280x720): jungle-green burst background, JUNGLE ZONE title, the main
    character waving big, the hand clicks SUBSCRIBE -> SUBSCRIBED + tick, bell rings, confetti."""
    from .characters import draw_char, default_pose
    from . import items as IT
    def back(u):
        u = clamp(u)
        c = 1.70158
        return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
    # background: green gradient + rotating sun-burst
    for i in range(24):
        y0 = i * 30
        cv.poly([(0, y0), (1280, y0), (1280, y0 + 31), (0, y0 + 31)], mix((70, 170, 90), (24, 90, 50), i / 23.0), None, 0)
    cx, cy = 640, 420
    for j in range(16):
        a0 = j * math.pi / 8 + lt * 0.4
        cv.poly([(cx, cy), (cx + math.cos(a0) * 1500, cy + math.sin(a0) * 1500), (cx + math.cos(a0 + 0.18) * 1500, cy + math.sin(a0 + 0.18) * 1500)],
                (96, 190, 110), None, 0)
    cv.circ(cx, cy, 240, (110, 200, 120), None, 0, 48)
    for (lx, ly, r) in ((60, 60, 70), (1220, 80, 90), (80, 680, 90), (1210, 660, 70)):
        for k in range(5):
            a = k * 1.25 + 0.3
            cv.ell(lx + math.cos(a) * r * 0.6, ly + math.sin(a) * r * 0.6, r * 0.55, r * 0.22, (60, 150, 70), OL, 2.0, a)
    pop = back(lt / 0.45)
    # title
    cv.push()
    cv.tr(640, 92)
    cv.sc(max(0.01, pop))
    cv.text(4, 6, 'JUNGLE ZONE', 76, (40, 30, 10), FONT_SANS)
    cv.text(0, 0, 'JUNGLE ZONE', 76, (255, 214, 40), FONT_SANS)
    cv.pop()
    clicked = lt >= 1.25
    # character
    if sp is not None:
        p = default_pose(t=lt, blink=0.0)
        if lt < 0.9:
            p.update(armR=(2.7 + 0.4 * math.sin(lt * 12), 0.3), mouth='grin', eyes='open', brows='up', turn=0.2)
        elif lt < 1.25:
            p.update(armR=(1.5, 0.05), mouth='o', eyes='wide', brows='up', turn=0.4)
        else:
            p.update(armL=(2.8, 0.2), armR=(2.8, 0.2), mouth='laugh', eyes='happy', brows='up', bob=0.08 * abs(math.sin(lt * 12)))
        H = sp['H']
        sc = 400.0 / max(0.9, H)
        cv.push()
        cv.tr(330, 700 + (1.0 - clamp(pop)) * 300)
        cv.sc(sc)
        draw_char(cv, sp, p)
        cv.pop()
    # big button
    press = 0.9 if 1.2 <= lt < 1.42 else 1.0
    bx, by = 800, 400
    cv.push()
    cv.tr(bx, by)
    cv.sc(max(0.01, pop) * press * 1.55)
    col = (130, 130, 136) if clicked else (228, 30, 40)
    w, h = 150, 34
    bp = ell_pts(-w + 34, 0, 34, h, 0, 16, math.pi / 2, 3 * math.pi / 2) + ell_pts(w - 34, 0, 34, h, 0, 16, -math.pi / 2, math.pi / 2)
    cv.poly([(x, y + 6) for x, y in bp], (40, 20, 20), None, 0)
    cv.poly(bp, col, (255, 255, 255), 3.5)
    cv.text(14 if clicked else 8, 1, 'SUBSCRIBED' if clicked else 'SUBSCRIBE', 27, (255, 255, 255), FONT_SANS)
    if clicked:
        cv.line([(-130, 0), (-121, 10), (-105, -10)], (255, 255, 255), 5.0)
    else:
        cv.poly([(-126, -11), (-126, 11), (-110, 0)], (255, 255, 255), None, 0)
    cv.pop()
    # bell
    ring = math.sin((lt - 1.6) * 18) * 0.4 * math.exp(-(lt - 1.6) * 1.2) if lt >= 1.6 else 0.0
    gx, gy = 1130, 400
    cv.push()
    cv.tr(gx, gy)
    cv.sc(max(0.01, pop))
    cv.circ(0, 0, 52, (255, 236, 160) if lt >= 1.6 else (245, 245, 248), (40, 40, 50), 3.0)
    cv.rot(ring)
    cv.tr(0, 26)
    cv.sc(68)
    IT.draw_bell(cv, 0)
    cv.pop()
    if lt >= 1.6:
        for j, a in enumerate((-1.0, -0.55, 0.55, 1.0)):
            r0 = 62 + 8 * math.sin(lt * 20 + j)
            cv.line([(gx + math.sin(a) * r0, gy - math.cos(a) * r0), (gx + math.sin(a) * (r0 + 22), gy - math.cos(a) * (r0 + 22))], (255, 230, 60), 6.0)
    # tagline
    if lt >= 0.3:
        cv.text(863, 583, 'New funny cartoon every week!', 34, (20, 60, 30), FONT_SANS)
        cv.text(860, 580, 'New funny cartoon every week!', 34, (255, 255, 255), FONT_SANS)
    # hand cursor
    if 0.55 <= lt < 2.0:
        u = sstep(clamp((lt - 0.6) / 0.6)) * (1.0 - sstep(clamp((lt - 1.5) / 0.45)))
        hx = lerp(1120, bx + 90, u)
        hy = lerp(800, by + 40, u) + (8 if 1.2 <= lt < 1.42 else 0)
        cv.push()
        cv.tr(hx, hy)
        cv.rot(-0.35)
        cv.sc(1.8)
        cv.poly([(-9, -34), (9, -34), (10, 0), (22, 4), (22, 26), (-16, 26), (-18, 4), (-9, 0)], (255, 255, 255), (30, 30, 36), 2.5)
        cv.line([(-9, 2), (-9, 14)], (30, 30, 36), 1.6)
        cv.line([(4, 3), (4, 14)], (30, 30, 36), 1.6)
        cv.pop()
    # confetti after the click
    if clicked:
        rng = __import__('random').Random(7)
        for j in range(60):
            x0 = rng.uniform(450, 1250)
            vy = rng.uniform(180, 420)
            yy = 300 + (lt - 1.25) * vy - rng.uniform(0, 200)
            xx = x0 + math.sin(lt * 5 + j) * 20
            c = [(240, 80, 80), (250, 210, 60), (80, 160, 240), (255, 255, 255), (220, 110, 220)][j % 5]
            cv.poly([(xx, yy), (xx + 10, yy + 3), (xx + 7, yy + 12), (xx - 3, yy + 9)], c, None, 0)


_VIG = {}
def _vignette(w, h):
    if (w, h) not in _VIG:
        y, x = np.mgrid[0:h, 0:w]
        d = np.sqrt(((x - w / 2) / (w * 0.62)) ** 2 + ((y - h / 2) / (h * 0.62)) ** 2)
        v = np.clip(1.0 - 0.32 * np.clip(d - 0.55, 0, 1) ** 1.4, 0, 1)
        _VIG[(w, h)] = v[..., None].astype(np.float32)
    return _VIG[(w, h)]


def _outlined(d, xy, text, fnt, fill, stroke, sw, anchor='mm'):
    d.text(xy, text, font=fnt, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)


def draw_title(im, title, sub, style, alpha, lt):
    W, H = im.size
    k = W / 1920.0
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    a = int(255 * clamp(alpha))
    if style == 'title':
        # opening title = slim banner at the very TOP of the frame so it never covers a character's face
        pop = 1 + 0.08 * math.exp(-lt * 6) * math.sin(lt * 20)
        fnt = font(FONT_SANS, int(64 * k * pop))
        y = H * 0.075
        top = y - 52 * k
        bot = y + (82 if sub else 52) * k
        d.rounded_rectangle([W * 0.2, top, W * 0.8, bot], radius=int(30 * k), fill=(20, 60, 30, int(a * 0.55)))
        _outlined(d, (W / 2, y), title, fnt, (255, 214, 40, a), (60, 30, 10, a), int(6 * k))
        if sub:
            f2 = font(FONT_SANS, int(36 * k))
            _outlined(d, (W / 2, y + 56 * k), sub, f2, (255, 255, 255, a), (30, 60, 30, a), int(4 * k))
    elif style == 'banner':
        _draw_banner(d, W, H, k, title, sub or 'leaf', a, lt)
    elif style == 'end':
        pop = 1 + 0.08 * math.exp(-lt * 6) * math.sin(lt * 20)
        fnt = font(FONT_SANS, int(110 * k * pop))
        y = H * (0.42 if style == 'title' else 0.45)
        d.rounded_rectangle([W * 0.12, y - 120 * k, W * 0.88, y + (150 if sub else 90) * k], radius=int(40 * k),
                            fill=(20, 60, 30, int(a * 0.55)))
        _outlined(d, (W / 2, y), title, fnt, (255, 214, 40, a), (60, 30, 10, a), int(9 * k))
        if sub:
            f2 = font(FONT_SANS, int(52 * k))
            _outlined(d, (W / 2, y + 100 * k), sub, f2, (255, 255, 255, a), (30, 60, 30, a), int(5 * k))
    else:
        f2 = font(FONT_SANS, int(46 * k))
        d.rounded_rectangle([W * 0.3, H * 0.05, W * 0.7, H * 0.05 + 80 * k], radius=int(30 * k), fill=(0, 0, 0, int(a * 0.45)))
        _outlined(d, (W / 2, H * 0.05 + 40 * k), title, f2, (255, 255, 255, a), (0, 0, 0, a), int(3 * k))
    im.paste(Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'))


BANNER_BOTTOM = 0.135     # the banner covers the top 13.5 % of the frame (QA keeps faces below it)


def _draw_banner(d, W, H, k, title, icon, a, lt):
    """slim top pill: animated icon badge on the left, episode title, small JUNGLE ZONE tag"""
    def ease_back(u):
        u = clamp(u)
        c = 1.70158
        return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
    drop = (1.0 - ease_back(lt / 0.6)) * -160 * k
    fnt = font(FONT_SANS, int(54 * k))
    tw = d.textlength(title, font=fnt)
    bw = tw + 230 * k
    x0 = (W - bw) / 2
    y0 = 14 * k + drop
    y1 = y0 + 112 * k
    # shadow + pill
    d.rounded_rectangle([x0 + 6 * k, y0 + 8 * k, x0 + bw + 6 * k, y1 + 8 * k], radius=int(56 * k), fill=(10, 20, 40, int(a * 0.35)))
    d.rounded_rectangle([x0, y0, x0 + bw, y1], radius=int(56 * k), fill=(255, 250, 235, int(a * 0.95)), outline=(40, 30, 30, a),
                        width=int(5 * k))
    # badge
    cx, cy, r = x0 + 62 * k, (y0 + y1) / 2, 46 * k
    hue = {'shark': (70, 150, 230), 'fish': (250, 140, 60), 'giraffe': (250, 190, 60), 'hippo': (170, 150, 220),
           'turtle': (110, 190, 90), 'cheese': (230, 70, 60), 'bubble': (90, 200, 240), 'moon': (60, 70, 140), 'sun': (255, 170, 40)}.get(icon, (110, 200, 110))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=hue + (a,), outline=(40, 30, 30, a), width=int(4 * k))
    _banner_icon(d, cx, cy, r * 0.62, icon, a, lt)
    # title + tag
    tx = x0 + 128 * k + tw / 2
    _outlined(d, (tx, y0 + 46 * k), title, fnt, (255, 196, 30, a), (60, 30, 10, a), int(5 * k))
    f2 = font(FONT_SANS, int(24 * k))
    tag = 'JUNGLE ZONE'
    tgw = d.textlength(tag, font=f2) + 30 * k
    # eye-catching yellow-green tag (owner's wish): lime -> yellow gradient pill, white rim, moving shine, dark green text
    gx0, gx1, gy0, gy1 = tx - tgw / 2, tx + tgw / 2, y0 + 78 * k, y0 + 106 * k
    d.rounded_rectangle([gx0 - 2 * k, gy0 - 2 * k, gx1 + 2 * k, gy1 + 2 * k], radius=int(16 * k), fill=(255, 255, 255, a))
    tg = Image.new('RGBA', (int(gx1 - gx0) + 1, int(gy1 - gy0) + 1))
    tgd = ImageDraw.Draw(tg)
    W_ = tg.size[0]
    shine = ((lt * 0.45) % 1.0) * (W_ + 80) - 40
    for xx in range(W_):
        u = xx / max(1, W_ - 1)
        col = [int(150 + (255 - 150) * u), int(225 + (225 - 225) * u), int(30 + (40 - 30) * u)]
        s_ = max(0.0, 1 - abs(xx - shine) / 22.0)
        col = [int(c + (255 - c) * 0.6 * s_) for c in col]
        tgd.line([(xx, 0), (xx, tg.size[1])], fill=tuple(col) + (a,))
    msk = Image.new('L', tg.size, 0)
    ImageDraw.Draw(msk).rounded_rectangle([0, 0, tg.size[0] - 1, tg.size[1] - 1], radius=int(14 * k), fill=255)
    d._image.paste(tg, (int(gx0), int(gy0)), msk)
    d.text((tx, y0 + 92 * k), tag, font=f2, fill=(18, 78, 28, a), anchor='mm')
    # little sparkles around the pill
    for j in range(5):
        ph = (lt * 1.3 + j * 0.37) % 1.0
        sx = x0 + bw * (0.15 + 0.17 * j)
        sy = y1 + (6 + 30 * ph) * k
        rr = (5 - 4 * ph) * k
        if rr > 0.5:
            d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=(255, 230, 120, int(a * (1 - ph))))


def _banner_icon(d, cx, cy, r, icon, a, lt):
    w = math.sin(lt * 5) * 0.12
    W_ = (255, 255, 255, a)
    D_ = (40, 30, 30, a)
    lw = max(2, int(r * 0.09))
    if icon == 'cheese':
        # EP023: a bouncing Swiss cheese wedge
        by = -abs(math.sin(lt * 4)) * r * 0.18
        d.polygon([(cx - r * 0.7, cy + r * 0.45 + by), (cx + r * 0.7, cy + r * 0.45 + by), (cx + r * 0.7, cy - r * 0.05 + by),
                   (cx - r * 0.7, cy - r * 0.5 + by)], fill=(252, 206, 70, a), outline=D_)
        for (hx, hy, hr) in ((-0.3, 0.1, 0.16), (0.25, 0.2, 0.11), (0.35, -0.02, 0.08)):
            d.ellipse([cx + (hx - hr) * r, cy + (hy - hr) * r + by, cx + (hx + hr) * r, cy + (hy + hr) * r + by], fill=(226, 170, 40, a))
    elif icon == 'shark':
        dx = math.sin(lt * 3) * r * 0.25
        d.polygon([(cx - r * 0.45 + dx, cy + r * 0.35), (cx + r * 0.05 + dx, cy - r * 0.75), (cx + r * 0.45 + dx, cy + r * 0.35)],
                  fill=(90, 120, 160, a), outline=D_)
        d.line([(cx - r, cy + r * 0.4), (cx - r * 0.5, cy + r * 0.25), (cx, cy + r * 0.45), (cx + r * 0.5, cy + r * 0.25), (cx + r, cy + r * 0.4)],
               fill=W_, width=lw)
    elif icon == 'fish':
        dx = math.sin(lt * 4) * r * 0.15
        d.ellipse([cx - r * 0.6 + dx, cy - r * 0.38, cx + r * 0.45 + dx, cy + r * 0.38], fill=(255, 140, 40, a), outline=D_, width=lw)
        d.polygon([(cx + r * 0.4 + dx, cy), (cx + r * 0.85 + dx, cy - r * 0.35 - w * r), (cx + r * 0.85 + dx, cy + r * 0.35 + w * r)],
                  fill=(255, 140, 40, a), outline=D_)
        d.rectangle([cx - r * 0.15 + dx, cy - r * 0.36, cx + dx, cy + r * 0.36], fill=W_)
        d.ellipse([cx - r * 0.45 + dx, cy - r * 0.12, cx - r * 0.3 + dx, cy + r * 0.03], fill=D_)
    elif icon == 'giraffe':
        d.rounded_rectangle([cx - r * 0.12, cy - r * 0.3, cx + r * 0.12, cy + r * 0.9], radius=int(r * 0.1), fill=(250, 200, 70, a), outline=D_)
        d.ellipse([cx - r * 0.4, cy - r * 0.75 + w * r, cx + r * 0.3, cy - r * 0.25 + w * r], fill=(250, 200, 70, a), outline=D_, width=lw)
        d.ellipse([cx - r * 0.15, cy - r * 0.6 + w * r, cx, cy - r * 0.45 + w * r], fill=D_)
    elif icon == 'hippo':
        d.ellipse([cx - r * 0.7, cy - r * 0.6, cx + r * 0.7, cy + r * 0.7], fill=(170, 150, 220, a), outline=D_, width=lw)
        for s in (-1, 1):
            d.ellipse([cx + s * r * 0.55 - r * 0.15, cy - r * 0.8, cx + s * r * 0.55 + r * 0.15, cy - r * 0.5], fill=(170, 150, 220, a), outline=D_)
            d.ellipse([cx + s * r * 0.25 - r * 0.07, cy + r * 0.3, cx + s * r * 0.25 + r * 0.07, cy + r * 0.44], fill=D_)
    elif icon in ('bubble', 'turtle', 'moon', 'sun', 'star', 'leaf'):
        if icon == 'bubble':
            for j, (ox, oy, rr) in enumerate(((-0.3, 0.3, 0.3), (0.25, -0.1, 0.38), (-0.1, -0.6, 0.2))):
                yy = cy + oy * r - ((lt * 0.6 + j * 0.3) % 1.0) * r * 0.3
                d.ellipse([cx + ox * r - rr * r, yy - rr * r, cx + ox * r + rr * r, yy + rr * r], outline=W_, width=lw)
        elif icon == 'turtle':
            d.ellipse([cx - r * 0.7, cy - r * 0.45, cx + r * 0.6, cy + r * 0.5], fill=(150, 100, 60, a), outline=D_, width=lw)
            d.ellipse([cx + r * 0.45, cy - r * 0.25, cx + r * 0.95, cy + r * 0.2], fill=(120, 200, 90, a), outline=D_, width=lw)
        elif icon == 'moon':
            d.ellipse([cx - r * 0.6, cy - r * 0.6, cx + r * 0.6, cy + r * 0.6], fill=(250, 245, 210, a))
            d.ellipse([cx - r * 0.3, cy - r * 0.75, cx + r * 0.85, cy + r * 0.45], fill=(60, 70, 140, a))
        elif icon == 'sun':
            for j in range(8):
                an = j * math.pi / 4 + lt
                d.line([(cx + math.cos(an) * r * 0.55, cy + math.sin(an) * r * 0.55), (cx + math.cos(an) * r * 0.9, cy + math.sin(an) * r * 0.9)],
                       fill=(255, 240, 160, a), width=lw)
            d.ellipse([cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45], fill=(255, 220, 90, a), outline=D_, width=lw)
        else:
            pts = []
            for j in range(10):
                an = -math.pi / 2 + j * math.pi / 5 + w
                rr = r * (0.85 if j % 2 == 0 else 0.38)
                pts.append((cx + math.cos(an) * rr, cy + math.sin(an) * rr))
            if icon == 'leaf':
                pts = [(cx, cy - r * 0.85), (cx + r * 0.6, cy - r * 0.1), (cx, cy + r * 0.85), (cx - r * 0.6, cy - r * 0.1)]
            d.polygon(pts, fill=(255, 230, 90, a) if icon == 'star' else (90, 180, 80, a), outline=D_)
    else:
        d.ellipse([cx - r * 0.5, cy - r * 0.5, cx + r * 0.5, cy + r * 0.5], fill=W_)


def make_thumb(im, title, sub, color):
    im = im.convert('RGBA')
    W, H = im.size
    k = W / 1280.0
    # punchier colours
    arr = np.asarray(im).astype(np.float32)
    mean = arr[..., :3].mean(axis=2, keepdims=True)
    arr[..., :3] = np.clip(mean + (arr[..., :3] - mean) * 1.25, 0, 255)
    im = Image.fromarray(arr.astype(np.uint8), 'RGBA')
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    words = title.split()
    lines, cur = [], ''
    for w in words:
        if len(cur + ' ' + w) > 14 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + ' ' + w).strip()
    lines.append(cur)
    size = int(118 * k) if len(lines) <= 2 else int(92 * k)
    fnt = font(FONT_SANS, size)
    y = H * 0.16
    for ln in lines[:3]:
        _outlined(d, (W * 0.5, y), ln.upper(), fnt, tuple(color) + (255,), (30, 20, 10, 255), int(11 * k))
        y += size * 1.02
    if sub:
        f2 = font(FONT_SANS, int(54 * k))
        _outlined(d, (W * 0.5, H * 0.9), sub, f2, (255, 255, 255, 255), (20, 60, 30, 255), int(6 * k))
    d.rectangle([0, 0, W - 1, H - 1], outline=(255, 214, 40, 255), width=int(10 * k))
    return Image.alpha_composite(im, ov).convert('RGB')
