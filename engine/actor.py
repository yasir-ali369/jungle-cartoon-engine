"""Actors: a character with a timeline of movements, expressions, gestures, props and emotes.
All times are absolute seconds on the episode clock."""
import math, zlib
from .canvas import *
from .world import proj, CAM
from .characters import spec, default_pose, draw_char, draw_prop
from . import items as IT

REST = (0.16, 0.12)
HEAVY = {'rhino', 'elephant', 'hippo', 'bear', 'giraffe', 'lion', 'crocodile', 'toad', 'shark'}


def along(pts, u):
    if len(pts) == 1:
        return pts[0]
    L = [0.0]
    for i in range(1, len(pts)):
        L.append(L[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    tot = L[-1]
    if tot < 1e-9:
        return pts[-1]
    d = u * tot
    for i in range(1, len(pts)):
        if d <= L[i] or i == len(pts) - 1:
            sl = L[i] - L[i - 1]
            k = 0 if sl < 1e-9 else (d - L[i - 1]) / sl
            return (lerp(pts[i - 1][0], pts[i][0], k), lerp(pts[i - 1][1], pts[i][1], k))
    return pts[-1]


class Track:
    def __init__(self, x, D, stride, dur):
        self.p0 = (x, D)
        self.mv = []          # (t0, t1, pts, style)
        self.stride = stride
        self.dur = dur
        self._cache = None

    def last(self):
        return self.mv[-1][2][-1] if self.mv else self.p0

    def to(self, t0, t1, pts, style='walk'):
        self.mv.append((t0, t1, [self.last()] + list(pts), style))
        self.mv.sort(key=lambda m: m[0])
        self._cache = None

    def pos(self, t):
        p = self.p0
        for t0, t1, pts, st in self.mv:
            if t < t0:
                return p
            if t >= t1:
                p = pts[-1]
                continue
            u = (t - t0) / (t1 - t0)
            u = lerp(u, sstep(u), 0.6 if st != 'slide' else 1.0)
            return along(pts, u)
        return p

    def style(self, t):
        for t0, t1, pts, st in self.mv:
            if t0 <= t < t1:
                return st
        return None

    def vel(self, t):
        a = self.pos(t - 0.06)
        b = self.pos(t + 0.06)
        return ((b[0] - a[0]) / 0.12, (b[1] - a[1]) / 0.12)

    def phase(self, t):
        if self._cache is None:
            n = int(self.dur * 60) + 4
            acc = [0.0]
            prev = self.pos(0)
            for i in range(1, n):
                p = self.pos(i / 60)
                acc.append(acc[-1] + math.hypot(p[0] - prev[0], (p[1] - prev[1]) * 0.8))
                prev = p
            self._cache = acc
        i = clamp(t * 60, 0, len(self._cache) - 1.001)
        k = int(i)
        d = lerp(self._cache[k], self._cache[k + 1], i - k)
        return d / self.stride * math.pi


def win(lst, t):
    """latest entry in [(t0, t1, ...)] active at t"""
    best = None
    for e in lst:
        if e[0] <= t < e[1]:
            best = e
    return best


def shoulder(sp, side, turn=0.0):
    bwx = sp['bw'] * (1 - 0.25 * abs(turn))
    topY = -(sp['leg'] + sp['bodyH'])
    shY = topY + sp['bodyH'] * (0.18 if sp['kind'] != 'giraffe' else 0.25)
    return side * bwx * 0.46, shY


def ik(sp, side, tx, ty, turn=0.0, bend=1.0):
    sx, sy = shoulder(sp, side, turn)
    dx, dy = tx - sx, ty - sy
    L = sp['arm']
    d = clamp(math.hypot(dx, dy), 0.15 * L, 0.985 * L)
    th = math.atan2(side * dx, dy)
    b = math.acos(clamp(d / L, -1, 1))
    return (th + b * bend, -2 * b * bend)


def blend(a, b, w):
    return (lerp(a[0], b[0], w), lerp(a[1], b[1], w))


def aim(side, dx, dy):
    return math.atan2(side * dx, dy)


class Actor:
    def __init__(self, story, name, sp, x, D, turn=0.0, h=0.0, crowd=False):
        self.story = story
        self.name = name
        self.sp = sp
        self.kind = sp['kind']
        self.crowd = crowd
        stride = sp['leg'] * 2.2
        self.track = Track(x, D, stride, story.duration_hint)
        self.h0 = h
        self.hev = []         # (t0, t1, fn(u)->h)        additive height events
        self.hset = []        # (t0, t1, h0, h1)           absolute height ramps
        self.facekeys = [(-1e9, turn, 0.0, False)]   # (t, turn, back, lock)
        self.exprkeys = [(-1e9, {})]
        self.looks = []       # (t0, t1, target)
        self.gest = []        # (t0, t1, name, kw)
        self.modes = []       # (t0, t1, name, kw)
        self.holds = []       # (t0, t1, side, item)
        self.emotes = []      # (t0, t1, kind)
        self.squashes = []    # (t, amount, dur)
        self.attach = []      # (t0, t1, carrier, dx, dD, h)
        self.hidden = []      # (t0, t1)
        self.tilts = []       # (t0, t1, fn)
        self.sizes = []       # (t0, t1, s0, s1)  EP019: size multiplier ramps (shrink / grow)
        self.dance_bpm = 112

    # ================================================================= movement
    def grow(self, t0, t1, s0, s1):
        """EP019: change the drawn size of the character from s0 to s1 (1 = normal) between t0 and t1 (stays after t1).
        Use for shrinking / growing magic; the camera framing follows the size."""
        self.sizes.append((t0, t1, s0, s1))
        self.sizes.sort(key=lambda a: a[0])
        return self

    def size_at(self, t):
        k = 1.0
        for (a0, a1, s0, s1) in self.sizes:
            if t >= a1:
                k = s1
            elif t >= a0:
                u = (t - a0) / max(1e-6, a1 - a0)
                e = u * u * (3 - 2 * u)
                k = s0 + (s1 - s0) * e
        return k

    def walk(self, t0, t1, *pts, style='walk'):
        """walk along points [(x, D), ...] between t0 and t1"""
        self.track.to(t0, t1, pts, style)
        return self

    def run(self, t0, t1, *pts):
        return self.walk(t0, t1, *pts, style='run')

    def tiptoe(self, t0, t1, *pts):
        return self.walk(t0, t1, *pts, style='tiptoe')

    # ---- more gaits (EP017 anti-repetition): each looks different
    def sprint(self, t0, t1, *pts):
        """panic sprint: arms windmilling, big forward lean, fast legs"""
        return self.walk(t0, t1, *pts, style='sprint')

    def waddle(self, t0, t1, *pts):
        """side-to-side waddle (short steps, body rocking, arms out)"""
        return self.walk(t0, t1, *pts, style='waddle')

    def skip(self, t0, t1, *pts):
        """happy skipping: bouncy steps, arms swinging high"""
        return self.walk(t0, t1, *pts, style='skip')

    def bobwalk(self, t0, t1, *pts):
        """pigeon walk: head bobs forward/back with every step, wings tucked"""
        return self.walk(t0, t1, *pts, style='bob')

    def ride(self, t0, t1, *pts):
        """standing on a board / riding: no steps, arms out for balance, gentle sway"""
        return self.walk(t0, t1, *pts, style='ride')

    def glide(self, t0, t1, *pts):
        """bird glide: wings spread wide and still, gentle bank (use with rise for height)"""
        return self.walk(t0, t1, *pts, style='glide')

    def slide(self, t0, t1, *pts):
        """move without stepping (sliding on ice / being pushed)"""
        return self.walk(t0, t1, *pts, style='slide')

    def hop(self, t0, t1, *pts, height=0.35, hops=None):
        """bunny hops along points"""
        self.track.to(t0, t1, pts, 'hop')
        dist = 0
        prev = self.track.mv[-1][2][0]
        for p in pts:
            dist += math.hypot(p[0] - prev[0], p[1] - prev[1])
            prev = p
        n = hops or max(1, int(round(dist / 0.7)))
        self.hev.append((t0, t1, lambda u, n=n, hh=height: abs(math.sin(u * n * math.pi)) * hh))
        return self

    def jump(self, t, height=0.7, dur=0.65):
        """jump in place (with squash before and after)"""
        self.squash(t - 0.12, 0.8, 0.14)
        self.hev.append((t, t + dur, lambda u, hh=height: 4 * u * (1 - u) * hh))
        self.squash(t + dur, 0.82, 0.16)
        return self

    def leap(self, t0, t1, to, height=1.2):
        """jump in an arc to a new point"""
        self.track.to(t0, t1, [to], 'leap')
        self.hev.append((t0, t1, lambda u, hh=height: 4 * u * (1 - u) * hh))
        self.squash(t0 - 0.12, 0.8, 0.14)
        self.squash(t1, 0.78, 0.18)
        return self

    def rise(self, t0, t1, h0, h1):
        """absolute height ramp (climb / float / lift)"""
        self.hset.append((t0, t1, h0, h1))
        self.hset.sort(key=lambda a: a[0])
        return self

    def teleport(self, t, x, D):
        """instant position change (use only across a scene cut)"""
        self.track.to(t, t + 1e-3, [(x, D)], 'slide')
        return self

    # ================================================================= facing / looking / face
    def face(self, t, turn=0.0, back=False, lock=False):
        """turn: -1 = facing left, 0 = facing camera, +1 = facing right. back=True shows the back."""
        self.facekeys.append((t, turn, 1.0 if back else 0.0, lock))
        self.facekeys.sort(key=lambda a: a[0])
        return self

    def look_at(self, t0, t1, target):
        """target: actor name, Actor, or (x, D[, h]) world point"""
        self.looks.append((t0, t1, target))
        return self

    def expr(self, t, **kw):
        """mouth: smile grin laugh smirk frown flat o wow talk cry tongue innocent chew wavy
           brows: neutral up angry sad flat sly
           eyes : open happy wide closed angry sleepy cry dizzy heart
           look : (dx, dy) eye direction"""
        self.exprkeys.append((t, kw))
        self.exprkeys.sort(key=lambda a: a[0])
        return self

    # ================================================================= actions
    def gesture(self, t0, t1, name, **kw):
        self.gest.append((t0, t1, name, kw))
        return self

    def mode(self, t0, t1, name, **kw):
        self.modes.append((t0, t1, name, kw))
        return self

    def dance(self, t0, t1, style='bounce'):
        return self.mode(t0, t1, 'dance', style=style)

    def talk(self, t0, t1, hands=True):
        """mouth moves + hand gestures (no voice)"""
        self.mode(t0, t1, 'talk', hands=hands)
        return self

    def laugh(self, t0, t1):
        return self.mode(t0, t1, 'laugh')

    def cry(self, t0, t1):
        return self.mode(t0, t1, 'cry')

    def shiver(self, t0, t1):
        return self.mode(t0, t1, 'shiver')

    def sit(self, t0, t1=1e9):
        return self.mode(t0, t1, 'sit')

    def sleep(self, t0, t1=1e9):
        self.emote(t0 + 0.3, t1, 'zzz')
        return self.mode(t0, t1, 'sleep')

    def spin(self, t0, t1, turns=1):
        return self.mode(t0, t1, 'spin', turns=turns)

    def shake_head(self, t0, t1):
        return self.mode(t0, t1, 'shake')

    def nod(self, t0, t1):
        return self.mode(t0, t1, 'nod')

    def fall(self, t, dur=1.4):
        """comic slip: falls on the bottom, dizzy, then gets up"""
        self.mode(t, t + dur, 'fall')
        self.emote(t + 0.25, t + dur, 'stars')
        return self

    def climb(self, t0, t1, h0, h1):
        """climb a trunk / wall facing away from camera"""
        self.rise(t0, t1, h0, h1)
        return self.mode(t0, t1, 'climb')

    def hide(self, t0, t1=1e9):
        self.hidden.append((t0, t1))
        return self

    def hold(self, t0, t1, item, hand='R'):
        """item: see engine.items.ITEM_KINDS; hand 'L' or 'R' (screen side)"""
        self.holds.append((t0, t1, hand, item))
        return self

    def emote(self, t0, t1, kind):
        """kind: ! ? heart idea zzz sweat anger notes stars sparkle"""
        self.emotes.append((t0, t1, kind))
        return self

    def squash(self, t, amount=0.8, dur=0.18):
        self.squashes.append((t, amount, dur))
        return self

    def no_shadow(self, t0, t1):
        """no ground shadow between t0 and t1 (e.g. standing inside a vehicle)"""
        self.noshadow = getattr(self, 'noshadow', []) + [(t0, t1)]
        return self

    def carried_by(self, t0, t1, carrier, dx=-0.48, dD=-0.12, h=0.45):
        """this actor is held by `carrier` (Actor) between t0 and t1 (carrier should use gesture 'carry')"""
        self.attach.append((t0, t1, carrier, dx, dD, h))
        self.mode(t0, t1, 'carried')
        return self

    # ================================================================= evaluation
    def _actor(self, target):
        if isinstance(target, Actor):
            return target
        if isinstance(target, str):
            return self.story.cast[target]
        return None

    def world_pos(self, t):
        for at in self.attach:
            t0, t1, car, dx, dD, hh = at[:6]
            if t0 <= t < t1:
                cx, cD, ch = car.world_pos(t)
                # EP017: offsets may be functions of time; 7th field False = no blend-in from the own track
                dx = dx(t) if callable(dx) else dx
                hh = hh(t) if callable(hh) else hh
                if len(at) > 6 and not at[6]:
                    return cx + dx, cD + dD, ch + hh
                k = seg(t, t0, t0 + 0.3)
                bx, bD, bh = self._free_pos(t0)
                return lerp(bx, cx + dx, k), lerp(bD, cD + dD, k), lerp(bh, ch + hh, k)
        return self._free_pos(t)

    def _free_pos(self, t):
        x, D = self.track.pos(t)
        h = self.h0
        for (t0, t1, h0, h1) in self.hset:
            if t >= t0:
                h = lerp(h0, h1, sstep((t - t0) / max(1e-6, t1 - t0))) if t < t1 else h1
        for (t0, t1, fn) in self.hev:
            if t0 <= t < t1:
                h += fn((t - t0) / (t1 - t0))
        return x, D, h

    def head_height(self):
        return self.sp['H']

    def is_hidden(self, t):
        return any(t0 <= t < t1 for t0, t1 in self.hidden)

    def target_point(self, target, t):
        a = self._actor(target)
        if a is not None:
            x, D, h = a.world_pos(t)
            return x, D, h + a.sp['H'] * 0.75
        if len(target) == 2:
            return target[0], target[1], 1.0
        return target

    def screen_dir(self, t, target):
        x, D, h = self.world_pos(t)
        bx, by, s = proj(x, D, h + self.sp['H'] * 0.7)
        tx, tD, th = self.target_point(target, t)
        tbx, tby, ts = proj(tx, tD, th)
        return tbx - bx, tby - by

    def pose(self, t):
        sp = self.sp
        x, D, h = self.world_pos(t)
        tr = self.track
        # facing
        fk = [k for k in self.facekeys if k[0] <= t][-1]
        turn0, back0, lock = fk[1], fk[2], fk[3]
        vx, vD = tr.vel(t)
        spd = math.hypot(vx, vD)
        style = tr.style(t)
        moving = spd > 0.12 and not any(a[0] <= t < a[1] for a in self.attach)
        turn, back, amt = turn0, back0, 0.0
        if moving:
            w = clamp((spd - 0.12) / 0.3)
            if not lock:
                turn = lerp(turn0, clamp(vx / spd * 1.25, -1, 1), w)
                back = 1.0 if (vD / spd > 0.3 and w > 0.4) else (0.0 if w > 0.4 else back0)
            amt = clamp(spd / 0.9)
        ph = tr.phase(t)
        p = default_pose(t=t, turn=turn, back=back, walk=ph, wamt=amt if style not in ('slide', 'leap', 'hop', 'ride', 'glide') else 0.0)
        p['bob'] = abs(math.sin(ph)) * 0.025 * sp['H'] * p['wamt']
        if style == 'run':
            p['lean'] = 0.12 * clamp(vx / max(spd, 1e-6)) if spd > 0.1 else 0
            p['armL'] = (0.6 + 0.5 * math.sin(ph), 0.9)
            p['armR'] = (0.6 - 0.5 * math.sin(ph), 0.9)
            p['bob'] *= 2.0
        elif style == 'tiptoe':
            p['armL'] = (1.2, -1.6)
            p['armR'] = (1.2, -1.6)
            p['bob'] = 0.03 + abs(math.sin(ph)) * 0.03
        elif style in ('hop', 'leap'):
            p['armL'] = (1.0, 0.3)
            p['armR'] = (1.0, 0.3)
        elif style == 'sprint' and moving:
            dirx = clamp(vx / max(spd, 1e-6))
            p['lean'] = 0.22 * dirx
            p['armL'] = (2.2 + 1.0 * math.sin(ph * 2), 0.4)
            p['armR'] = (2.2 + 1.0 * math.sin(ph * 2 + math.pi), 0.4)
            p['bob'] *= 2.6
            p['walk'] = ph * 1.4
        elif style == 'waddle' and moving:
            p['lean'] = math.sin(ph) * 0.14
            p['tilt'] = -math.sin(ph) * 0.08
            p['armL'] = (0.9 + 0.2 * math.sin(ph), 0.2)
            p['armR'] = (0.9 - 0.2 * math.sin(ph), 0.2)
            p['wamt'] *= 0.6
        elif style == 'skip' and moving:
            p['bob'] = -abs(math.sin(ph)) * 0.16 * sp['H']
            p['armL'] = (1.6 + 0.9 * math.sin(ph), 0.3)
            p['armR'] = (1.6 - 0.9 * math.sin(ph), 0.3)
        elif style == 'bob' and moving:
            p['tilt'] = 0.16 * math.sin(ph * 2) * clamp(vx / max(spd, 1e-6))
            p['lean'] = 0.08 * clamp(vx / max(spd, 1e-6))
            p['armL'] = (0.35, 0.1)
            p['armR'] = (0.35, 0.1)
        elif style == 'ride':
            p['armL'] = (1.5 + 0.12 * math.sin(t * 3.1), 0.25)
            p['armR'] = (1.5 - 0.12 * math.sin(t * 2.7), 0.25)
            p['lean'] = 0.06 * math.sin(t * 1.9)
            p['bob'] = 0.02 * sp['H'] * (1 + math.sin(t * 5.0))
        elif style == 'glide':
            dirx = clamp(vx / max(spd, 1e-6)) if spd > 0.1 else 0.0
            p['armL'] = (2.0, -0.1)
            p['armR'] = (2.0, -0.1)
            p['lean'] = 0.1 * dirx + 0.05 * math.sin(t * 1.3)
            p['liftfeet'] = 1.0
        # blink
        u = (t + (zlib.crc32(self.name.encode()) % 97) * 0.13) % 3.4
        p['blink'] = 1.0 if u < 0.11 else 0.0
        # expression (step keys)
        ek = [k for k in self.exprkeys if k[0] <= t]
        for _, kw in ek[-1:]:
            for kk, vv in kw.items():
                p[kk] = vv
        # look at
        lk = win(self.looks, t)
        if lk:
            dx, dy = self.screen_dir(t, lk[2])
            n = math.hypot(dx, dy) + 1e-6
            if not moving:
                p['turn'] = clamp(dx / 150.0, -0.85, 0.85)
                p['back'] = 0.0
            p['look'] = (clamp(dx / n * 1.2, -1, 1), clamp(dy / n, -1, 1))
        # modes
        md = win(self.modes, t)
        if md:
            self._apply_mode(p, md, t, x)
        # EP022+ (story.eyes_open): eyes stay big and OPEN - a squint / closed-eye expression only lasts ~1.4 s,
        # dancing never squints; sleeping, laughing and crying keep their own eyes
        if getattr(self.story, 'eyes_open', False) and p.get('eyes') in ('happy', 'closed', 'sleepy'):
            mname = md[2] if md else None
            age = t - ek[-1][0] if ek else 99.0
            if mname == 'dance' or (mname not in ('sleep', 'laugh', 'cry') and age > 1.4):
                p['eyes'] = 'open'
        # gestures
        gs = win(self.gest, t)
        if gs:
            self._apply_gesture(p, gs, t)
        # holds
        hold = {}
        for (t0, t1, side, item) in self.holds:
            if t0 <= t < t1:
                hold[side] = item
        if hold:
            p['hold'] = dict(p.get('hold') or {}, **hold)
            for side in hold:
                key = 'armL' if side == 'L' else 'armR'
                if p[key] == REST or p[key] == (0.18, 0.1):
                    p[key] = (0.45, -0.9)
        # squash
        for (ts, am, du) in self.squashes:
            if ts <= t < ts + du:
                k = math.sin((t - ts) / du * math.pi)
                p['squash'] = lerp(1.0, am, k)
        return p, (x, D, h)

    # ---------------------------------------------------------------- modes
    def _apply_mode(self, p, md, t, x):
        t0, t1, name, kw = md
        sp = self.sp
        lt = t - t0
        b = t / (60.0 / self.dance_bpm) * math.pi
        if name == 'dance':
            st = kw.get('style', 'bounce')
            s = math.sin(b)
            if st == 'bounce':
                p.update(bob=abs(s) * 0.06 * sp['H'], armL=(2.4 + 0.4 * s, 0.3), armR=(2.4 - 0.4 * s, 0.3),
                         lean=s * 0.06, walk=b, wamt=0.35, mouth=p.get('mouth', 'grin'))
            elif st == 'twist':
                p.update(bob=abs(s) * 0.03 * sp['H'], armL=(1.4, -1.2 + 0.4 * s), armR=(1.4, -1.2 - 0.4 * s),
                         turn=math.sin(b * 0.5) * 0.6, lean=math.sin(b * 0.5) * 0.08, walk=b * 0.5, wamt=0.5)
            elif st == 'arms':
                p.update(bob=abs(s) * 0.04 * sp['H'], armL=(2.9, 0.2 * s), armR=(2.9, -0.2 * s), lean=s * 0.1)
            elif st == 'hop':
                p.update(bob=abs(s) * 0.15 * sp['H'], armL=(1.6, 0.6), armR=(1.6, 0.6))
            elif st == 'robot':
                k = int(b / math.pi) % 4
                arms = [((1.6, 0.0), (0.2, 0.0)), ((0.2, 0.0), (1.6, 0.0)), ((1.6, -1.57), (1.6, -1.57)), ((2.9, 0.0), (0.2, 0.0))][k]
                p.update(armL=arms[0], armR=arms[1], turn=[-0.5, 0.5, 0, 0][k], bob=0.02)
            elif st == 'spin':
                a = (lt * 2.2) % 1 * 2 * math.pi
                p.update(turn=math.sin(a), back=1.0 if math.cos(a) < -0.2 else 0.0, armL=(1.8, 0.2), armR=(1.8, 0.2))
            if 'eyes' not in p or p['eyes'] == 'open':
                p['eyes'] = 'happy' if int(b / math.pi) % 4 == 0 else 'open'
        elif name == 'talk':
            p['mouth'] = 'talk'
            if kw.get('hands', True):
                k = math.sin(lt * 3.1)
                p['armR'] = (0.9 + 0.35 * k, -1.0 + 0.3 * math.sin(lt * 4.3))
                p['armL'] = (0.5 - 0.2 * k, -0.6) if k > 0 else REST
            p['tilt'] = math.sin(lt * 2.3) * 0.05
        elif name == 'laugh':
            p.update(mouth='laugh', eyes='happy', bob=abs(math.sin(t * 16)) * 0.03 * sp['H'],
                     armL=(0.7, -1.9), armR=(0.7, -1.9), tilt=math.sin(t * 8) * 0.06)
        elif name == 'cry':
            p.update(mouth='cry', eyes='cry', brows='sad', bob=abs(math.sin(t * 9)) * 0.01 * sp['H'],
                     armL=ik(sp, -1, -0.05, -(sp['H'] - sp['headR'] * 0.8)), armR=ik(sp, 1, 0.05, -(sp['H'] - sp['headR'] * 0.8)))
        elif name == 'shiver':
            p['lean'] = math.sin(t * 40) * 0.03
            p.update(mouth='wavy', brows='sad', armL=ik(sp, -1, 0.12, -(sp['leg'] + sp['bodyH'] * 0.7)),
                     armR=ik(sp, 1, -0.12, -(sp['leg'] + sp['bodyH'] * 0.7)))
        elif name == 'sit':
            p['sit'] = 1.0
        elif name == 'sleep':
            p.update(sit=1.0, eyes='closed', mouth='o' if math.sin(t * 1.5) > 0 else 'flat', tilt=0.25,
                     bob=math.sin(t * 1.5) * 0.01, armL=(0.4, -0.6), armR=(0.4, -0.6))
        elif name == 'spin':
            a = (lt / max(1e-6, t1 - t0)) * kw.get('turns', 1) * 2 * math.pi
            p.update(turn=math.sin(a), back=1.0 if math.cos(a) < -0.2 else 0.0, armL=(1.6, 0.2), armR=(1.6, 0.2))
        elif name == 'shake':
            p['turn'] = 0.35 * math.sin(lt * 24)
            p.setdefault('mouth', 'flat')
        elif name == 'nod':
            p['tilt'] = 0.0
            p['bob'] = -abs(math.sin(lt * 9)) * 0.02 * sp['H']
            p['look'] = (p['look'][0], 0.6 * abs(math.sin(lt * 9)))
        elif name == 'fall':
            u = lt / max(1e-6, t1 - t0)
            if u < 0.2:
                k = u / 0.2
                p.update(lean=-0.6 * k, armL=(2.6, 0.3), armR=(2.6, 0.3), mouth='wow', eyes='wide', brows='up')
                p['bob'] = 0.15 * math.sin(k * math.pi) * sp['H']
            elif u < 0.8:
                p.update(sit=1.0, eyes='dizzy', mouth='wavy', armL=(1.2, 0.3), armR=(1.2, 0.3), tilt=math.sin(t * 6) * 0.1)
                if u < 0.3:
                    p['squash'] = 0.8
            else:
                p.update(sit=1.0 - (u - 0.8) / 0.2, mouth='frown', brows='sad')
        elif name == 'climb':
            cyc = (self.world_pos(t)[2]) * 4.2
            p.update(back=1.0, turn=0.0, walk=cyc, wamt=1.0,
                     armL=(math.pi - 0.35 + 0.3 * math.sin(cyc), 0.15), armR=(math.pi - 0.35 - 0.3 * math.sin(cyc), 0.15))
        elif name == 'carried':
            p.update(liftfeet=1.0, armL=(1.55, 0.25), armR=(1.55, 0.25), turn=0.35, mouth=p.get('mouth', 'frown'))
        elif name == 'float':
            p.update(liftfeet=1.0, armL=(1.8 + 0.3 * math.sin(t * 3), 0.3), armR=(1.8 - 0.3 * math.sin(t * 3), 0.3))
        elif name == 'tremble':
            p['lean'] = math.sin(t * 50) * 0.02
            p.setdefault('eyes', 'wide')
        elif name == 'upside':
            # hanging upside down (feet stay at the actor's position, e.g. hooked on a bridge): body hangs below
            p['lean'] = math.pi
            p['liftfeet'] = 0.0
            sw = math.sin(t * 2.2) * 0.12
            p['lean'] += sw
        elif name == 'bellyslide':
            # sliding on the tummy like a penguin (dir +1 = head to the right): body flat, arms forward, feet up
            dr = kw.get('dir', 1)
            k = seg(t, t0, t0 + 0.25)
            p['lean'] = dr * 1.42 * k
            p['bob'] = sp['bw'] * 0.42 * k
            p.update(liftfeet=1.0, turn=dr * 0.6, armL=(2.9, 0.15), armR=(2.9, 0.15))
            p['look'] = (dr * 0.6, -0.4)
        elif name == 'swim':
            # wading/swimming in water: body low, arms paddling, ripples come from story.prop('splash')
            p.update(liftfeet=1.0, armL=(1.9 + 0.5 * math.sin(t * 7), 0.4), armR=(1.9 - 0.5 * math.sin(t * 7), 0.4))
            p['bob'] = -0.12 * sp['H'] + 0.02 * math.sin(t * 5)
            if sp['kind'] == 'giraffe':
                # EP020: giraffes only WADE (water to the knees) - long legs
                p['bob'] = -0.04 * sp['H'] + 0.015 * math.sin(t * 5)
                p['liftfeet'] = 0.0
        elif name == 'pull':
            # tugging something on screen side `side` (-1 left / +1 right): lean away, both arms reach, shake
            sd = kw.get('side', 1)
            k = seg(t, t0, t0 + 0.3)
            p['lean'] = -sd * 0.28 * k + math.sin(t * 45) * 0.025
            p['armL'] = (aim(-1, sd, 0.15), 0.1)
            p['armR'] = (aim(1, sd, 0.15), 0.1)
            p['turn'] = sd * 0.5
            p['squash'] = 1.0 - 0.04 * abs(math.sin(t * 9))

    # ---------------------------------------------------------------- gestures
    def _apply_gesture(self, p, gs, t):
        t0, t1, name, kw = gs
        sp = self.sp
        lt = t - t0
        w = seg(t, t0, t0 + 0.18) * (1 - seg(t, t1 - 0.15, t1))
        side = -1 if kw.get('hand', 'R') == 'L' else 1
        key = 'armL' if side < 0 else 'armR'
        okey = 'armR' if side < 0 else 'armL'
        chest = -(sp['leg'] + sp['bodyH'] * 0.6)
        headY = -(sp['H'] - sp['headR'])

        def setarm(k, a):
            p[k] = blend(p[k], a, w)
        if name == 'wave':
            setarm(key, (2.6 + 0.35 * math.sin(lt * 14), 0.5 + 0.3 * math.sin(lt * 14)))
        elif name == 'wave_both':
            a = (2.6 + 0.35 * math.sin(lt * 14), 0.5 + 0.3 * math.sin(lt * 14))
            setarm('armL', a)
            setarm('armR', a)
        elif name == 'point':
            tgt = kw.get('at')
            if isinstance(tgt, str) and tgt in ('left', 'right', 'up', 'down', 'back'):
                dx, dy = {'left': (-1, -0.15), 'right': (1, -0.15), 'up': (0.25, -1), 'down': (0.4, 1), 'back': (0.3, -1)}[tgt]
                if tgt == 'back':
                    setarm(key, (2.75, 0.35))
                    return
            elif tgt is not None:
                dx, dy = self.screen_dir(t, tgt)
            else:
                dx, dy = side, -0.1
            if dx * side < 0:     # pointing across the body: use the other arm
                side = -side
                key = 'armL' if side < 0 else 'armR'
            a = aim(side, dx, dy)
            setarm(key, (a + 0.05 * math.sin(lt * 20) * kw.get('urgent', 0), 0.08))
        elif name == 'clap':
            c = abs(math.sin(lt * 9))
            setarm('armL', (0.6 + 0.25 * c, -1.6 + 0.6 * c))
            setarm('armR', (0.6 + 0.25 * c, -1.6 + 0.6 * c))
        elif name == 'cheer':
            s = math.sin(lt * 10)
            setarm('armL', (2.8 + 0.15 * s, 0.2))
            setarm('armR', (2.8 - 0.15 * s, 0.2))
            p['bob'] = p['bob'] + abs(s) * 0.03 * sp['H']
            p.setdefault('mouth', 'grin')
        elif name == 'arms_up':
            setarm('armL', (2.5, 0.4))
            setarm('armR', (2.5, 0.4))
        elif name == 'shrug':
            setarm('armL', (0.9, -1.0))
            setarm('armR', (0.9, -1.0))
            p['tilt'] = 0.12 * w
        elif name == 'hips':
            setarm('armL', ik(sp, -1, -sp['bw'] * 0.5, -sp['leg'] - 0.02))
            setarm('armR', ik(sp, 1, sp['bw'] * 0.5, -sp['leg'] - 0.02))
        elif name == 'think':
            setarm(key, ik(sp, side, 0.03 * side, headY + sp['headR'] * 0.9))
            p['look'] = (0.5, -0.8)
            p['tilt'] = 0.08 * w
        elif name == 'scratch':
            setarm(key, ik(sp, side, side * sp['headR'] * 0.6, headY - sp['headR'] * 0.5 + 0.03 * math.sin(lt * 20)))
            p['tilt'] = -0.1 * side * w
        elif name == 'salute':
            # EP028: wing / hand to the brow, chin up
            setarm(key, ik(sp, side, side * sp['headR'] * 0.7, headY - sp['headR'] * 0.25))
            p['tilt'] = -0.06 * side
        elif name == 'bow':
            # EP028: polite bow - lean forward, wings out to the sides
            k_ = math.sin(math.pi * clamp(lt / max(1e-6, t1 - t0)))
            p['lean'] = 0.35 * k_
            setarm('armL', (0.9, 0.3))
            setarm('armR', (0.9, 0.3))
        elif name == 'facepalm':
            setarm(key, ik(sp, side, 0.0, headY + 0.02))
            p['eyes'] = 'closed'
        elif name == 'cover_eyes':
            setarm('armL', ik(sp, -1, -0.04, headY))
            setarm('armR', ik(sp, 1, 0.04, headY))
        elif name == 'cover_mouth':
            setarm(key, ik(sp, side, 0.0, headY + sp['headR'] * 0.5))
            p['eyes'] = 'happy'
            p['bob'] = p['bob'] + abs(math.sin(lt * 14)) * 0.015 * sp['H']
        elif name == 'offer':
            setarm(key, ik(sp, side, side * 0.3 + kw.get('dx', 0), chest - 0.05))
        elif name == 'reach':
            if 'at' in kw:
                tx, tD, th = self.target_point(kw['at'], t)
                x, D, h = self.world_pos(t)
                setarm(key, ik(sp, side, tx - x, -(th - h)))
            else:       # reach straight out in front
                setarm(key, ik(sp, side, side * sp['arm'] * 0.95, chest - 0.1))
        elif name == 'pocket':
            k = int(lt / 0.25) % 3
            pts = [(-0.12, chest + 0.1), (0.12, chest + 0.1), (-0.02, chest - 0.02)]
            px, py = pts[k]
            sd = -1 if px < 0 else 1
            setarm('armL' if sd < 0 else 'armR', ik(sp, sd, px, py))
            p['look'] = (0, 0.9)
        elif name == 'carry':
            setarm('armL', ik(sp, -1, -0.45, -0.9 * sp['H'] / 2.3))
        elif name == 'hug':
            setarm('armL', (1.5, -1.3))
            setarm('armR', (1.5, -1.3))
            p['eyes'] = 'happy'
        elif name == 'stop':
            setarm(key, (1.4, -0.9))
        elif name == 'tummy':
            setarm('armL', ik(sp, -1, 0.05, chest + 0.12))
            setarm('armR', ik(sp, 1, -0.05, chest + 0.12 + 0.03 * math.sin(lt * 8)))
        elif name == 'eat':
            k = (lt % 0.6) < 0.25
            setarm(key, ik(sp, side, 0.05 * side, headY + sp['headR'] * 0.6) if k else (0.9, -1.4))
            p['mouth'] = 'o' if k else 'chew'
        elif name == 'drum':
            setarm('armL', (1.0 + 0.3 * math.sin(lt * 18), -0.9))
            setarm('armR', (1.0 - 0.3 * math.sin(lt * 18), -0.9))
        elif name == 'flap':
            s = math.sin(lt * 16)
            setarm('armL', (1.6 + 0.6 * s, 0.2))
            setarm('armR', (1.6 + 0.6 * s, 0.2))
        elif name == 'brush_shoulders':
            k = (lt % 0.6) < 0.3
            if k:
                setarm('armR', ik(sp, 1, -sp['bw'] * 0.45, chest - sp['bodyH'] * 0.3))
            else:
                setarm('armL', ik(sp, -1, sp['bw'] * 0.45, chest - sp['bodyH'] * 0.3))
            p['mouth'] = 'smirk'
            p['brows'] = 'sly'
        elif name == 'push':
            setarm('armL', (1.5, -0.2))
            setarm('armR', (1.5, -0.2))
            p['lean'] = 0.15 * w
        elif name == 'hold_up':
            setarm(key, (2.9, 0.1))
        elif name == 'lift':
            setarm('armL', (2.8, -0.2))
            setarm('armR', (2.8, -0.2))
        elif name == 'pat':
            setarm(key, (1.3, -0.5 + 0.2 * math.sin(lt * 10)))
        elif name == 'come_here':
            setarm(key, (1.3, -1.5 + 0.6 * abs(math.sin(lt * 8))))
        elif name == 'thumbs_up':
            setarm(key, (1.2, -1.2))
            p.setdefault('mouth', 'grin')
        else:
            raise ValueError('unknown gesture ' + name)

    # ================================================================= drawing
    def items(self, t):
        if self.is_hidden(t):
            return []
        p, (x, D, h) = self.pose(t)
        p['h'] = h
        p['x'] = x
        sp = self.sp
        if any(a0 <= t < a1 for (a0, a1) in sp.get('fur_hot', ())):
            # EP018: red-hot after the hot spring (fades back over the window)
            sp = dict(sp)
            for k_ in ('fur', 'belly', 'legcol'):
                if sp.get(k_):
                    sp[k_] = mix(sp[k_], (250, 110, 110), 0.55)
        lit = getattr(self.story, 'lighting', False)
        if lit:
            p['light'] = self.story.light_dir(t)
        out = []
        sortD = D
        for at in self.attach:
            if at[0] <= t < at[1]:
                sortD = D - 0.05

        ksz = self.size_at(t)

        def body(cv, g):
            bx, by, s = proj(x, D, h)
            cv.push()
            cv.tr(bx, by)
            cv.sc(s * ksz)
            draw_char(cv, sp, p)
            cv.pop()
        out.append((sortD, body))
        swimming = any(m[0] <= t < m[1] and m[2] == 'swim' for m in self.modes)
        if swimming and not any(a0 <= t < a1 for (a0, a1, *_r) in self.attach):
            # water around the body: hides the legs so the swimmer sits IN the water, not on top of it
            wl = sp['leg'] + sp['bodyH'] * 0.25
            if sp['kind'] == 'giraffe':
                wl = sp['leg'] * 0.45 + 0.08 * sp['H']
            rx = sp['bw'] * 0.95

            def water(cv, g):
                bx, by, s = proj(x, D, 0)
                gw = sp['kind'] == 'giraffe'
                top = by - s * (wl - (0.04 if gw else 0.12) * sp['H'])
                k = math.sin(t * 6) * 0.03
                bot = by + s * (0.12 if gw else 0.12 * sp['H'] + 0.08)
                W = rx * s * 1.25
                wave = [(bx - W + 2 * W * j / 16, top + s * (0.04 + k) * math.sin(j * 1.3 + t * 4)) for j in range(17)]
                arc = [(bx + W * math.cos(a), top + (bot - top) * math.sin(a)) for a in [j * math.pi / 16 for j in range(17)]]
                cv.poly(wave + arc, (86, 166, 212), None, 0)
                cv.line(wave, (214, 238, 252), max(1.0, s * 0.035))
                rr = 0.5 + 0.5 * math.sin(t * 3)
                cv.line(ell_pts(bx, top + s * 0.02, W * (1.05 + 0.15 * rr), s * (0.06 + 0.03 * rr), 0, 24, 0.0, math.pi),
                        (190, 228, 248), max(1.0, s * 0.025))
            out.append((D - 0.04, water))
        if h < 3.0 and not swimming and not any(a <= t < b for (a, b) in getattr(self, 'noshadow', [])):
            r = sp['bw'] * 0.72 * (1 - clamp(h / 3.0) * 0.6) * ksz

            def shadow(cv, g):
                bx, by, s = proj(x, D, 0)
                c = self.story.shadow_color(x, D)
                if lit:
                    # long soft cast shadow away from the light + a darker contact shadow under the feet
                    ld = self.story.light_dir(t)
                    night = self.story.loc_at(t).sky == 'night'
                    sky = self.story.loc_at(t).sky
                    ln = 0.0 if night else (2.2 if sky == 'sunset' else 1.3)
                    soft = mix(c, (255, 255, 255), 0.12)
                    if ln:
                        cv.ell(bx - ld * r * s * ln * 0.75, by, r * s * (1.0 + ln * 0.6), r * s * 0.3, soft, None, 0)
                    cv.ell(bx, by, r * s * 0.82, r * s * 0.22, shade(c, 0.85), None, 0)
                else:
                    cv.ell(bx, by, r * s, r * s * 0.28, c, None, 0)
            out.append((D + 0.03, shadow))
        em = win(self.emotes, t)
        if em:
            kind = em[2]
            lt = t - em[0]

            def emo(cv, g):
                bx, by, s = proj(x, D, h + sp['H'] * ksz + 0.28 * ksz)
                cv.push()
                cv.tr(bx + s * 0.25, by)
                cv.sc(s)
                pop = min(1.0, lt / 0.15)
                cv.sc(0.6 + 0.4 * pop)
                draw_emote(cv, g, kind, t)
                cv.pop()
            out.append((sortD - 0.02, emo))
        return out


def draw_emote(cv, g, kind, t):
    bob = math.sin(t * 6) * 0.03
    cv.tr(0, bob)
    if kind in ('!', '?'):
        cv.circ(0, -0.2, 0.2, (255, 255, 255), OL, 0.02)
        cv.poly([(-0.06, -0.04), (0.04, -0.03), (-0.1, 0.06)], (255, 255, 255), None, 0)
        cv.text(0, -0.2, kind, 0.3, (220, 60, 50) if kind == '!' else (60, 110, 220), FONT_SANS)
    elif kind == 'heart':
        for k in range(2):
            y = -0.2 - ((t * 0.8 + k * 0.5) % 1) * 0.4
            hx = 0.1 * math.sin(t * 3 + k)
            pts = qbez((hx, y + 0.1), (hx - 0.18, y - 0.03), (hx - 0.07, y - 0.1), 6) + qbez((hx - 0.07, y - 0.1), (hx, y - 0.1), (hx, y - 0.04), 3) + \
                qbez((hx, y - 0.04), (hx, y - 0.1), (hx + 0.07, y - 0.1), 3) + qbez((hx + 0.07, y - 0.1), (hx + 0.18, y - 0.03), (hx, y + 0.1), 6)
            cv.poly(pts, (240, 70, 100), OL, 0.012)
    elif kind == 'idea':
        cv.circ(0, -0.25, 0.16, (255, 236, 120), OL, 0.018)
        cv.poly([(-0.07, -0.1), (0.07, -0.1), (0.06, -0.02), (-0.06, -0.02)], (180, 180, 190), OL, 0.012)
        for k in range(8):
            a = k * math.pi / 4 + t
            cv.line([(math.cos(a) * 0.22, -0.25 + math.sin(a) * 0.22), (math.cos(a) * 0.3, -0.25 + math.sin(a) * 0.3)], (255, 220, 80), 0.025)
        P = cv.ap([(0, -0.25)])[0]
        g.append((P[0], P[1], 0.22 * cv.sf() * K, (255, 230, 120)))
    elif kind == 'zzz':
        for k in range(3):
            u = (t * 0.6 + k / 3) % 1
            cv.text(0.1 + u * 0.3, -0.1 - u * 0.5, 'z', 0.12 + u * 0.12, (90, 110, 200), FONT_SANS)
    elif kind == 'sweat':
        cv.ell(0.18, -0.05 + ((t * 1.2) % 1) * 0.15, 0.05, 0.08, (120, 190, 250), (60, 120, 200), 0.012)
    elif kind == 'anger':
        for a in range(4):
            ang = a * math.pi / 2 + math.pi / 4
            cv.line([(math.cos(ang) * 0.05, -0.2 + math.sin(ang) * 0.05), (math.cos(ang) * 0.13, -0.2 + math.sin(ang) * 0.13)], (230, 40, 40), 0.04)
    elif kind == 'notes':
        for k in range(2):
            u = (t * 0.7 + k * 0.5) % 1
            x, y = -0.1 + k * 0.2 + 0.05 * math.sin(u * 6), -0.05 - u * 0.45
            cv.ell(x, y, 0.05, 0.04, OL, None, 0, -0.4)
            cv.line([(x + 0.045, y), (x + 0.045, y - 0.16)], OL, 0.02)
    elif kind == 'stars':
        for k in range(4):
            a = t * 5 + k * math.pi / 2
            sx, sy = math.cos(a) * 0.25, -0.05 + math.sin(a) * 0.07
            pts = []
            for j in range(10):
                r = 0.06 if j % 2 == 0 else 0.025
                aa = -math.pi / 2 + j * math.pi / 5
                pts.append((sx + math.cos(aa) * r, sy + math.sin(aa) * r))
            cv.poly(pts, (255, 220, 60), OL, 0.008)
    elif kind == 'sparkle':
        for k in range(5):
            a = k * 1.3 + t * 2
            r = 0.15 + 0.1 * math.sin(t * 4 + k)
            sx, sy = math.cos(a) * r, -0.15 + math.sin(a) * r * 0.6
            s = 0.04 + 0.02 * math.sin(t * 9 + k)
            cv.poly([(sx, sy - s * 2), (sx + s * 0.5, sy), (sx, sy + s * 2), (sx - s * 0.5, sy)], (255, 250, 200), None, 0)
            cv.poly([(sx - s * 2, sy), (sx, sy - s * 0.5), (sx + s * 2, sy), (sx, sy + s * 0.5)], (255, 250, 200), None, 0)
    else:
        raise ValueError('unknown emote ' + kind)
