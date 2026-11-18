"""Actor3D - keyframed timeline for one 3D character (write the story in time order per actor).

Movement   place(t,x,z,y=0,yaw=None) walk(t0,t1,(x,z),style) jump(t0,t1,(x,z),h,y1=None) rise(t0,t1,y0,y1) face(t,yaw)
           drive(t0,t1,fn)  fn(t)->dict of channels (full control, e.g. riding the hammock)
Face       expr(t,name,dur) look(t,(lx,ly)|((l),(r)),dur) laugh(t0,t1) talk(t0,t1) blink is automatic
Body       arms(t,preset|((ra,fw),(ra,fw)),dur) squash(t,amt,dur) shake(t0,t1,amp) set(t,dur,**channels) hide(t0,t1)
Expression presets: neutral happy grin shock scared angry grumpy sad sleepy asleep yawn sneaky determined laugh relieved strain
                    love proud worried
Arm presets: down up out wave shh point_up point push hips hold_front stretch cheer cover_eyes facepalm thumbs
"""
import math
import random
from .cast3d import BASE, BUILDERS

FACE = ('blink', 'squint', 'brow', 'brow_h', 'eyes_big', 'pupil', 'mouth', 'mouth_w', 'smile', 'puff')
EXPR = {
    'neutral': {},
    'happy': dict(smile=0.95, squint=0.12, brow_h=0.03),
    'grin': dict(mouth=0.45, smile=0.9, squint=0.2, brow_h=0.03),
    'shock': dict(eyes_big=1.38, pupil=0.5, mouth=0.95, mouth_w=0.8, brow_h=0.11, brow=-0.25),
    'scared': dict(eyes_big=1.22, pupil=0.65, mouth=0.35, brow=-0.9, smile=-0.6, brow_h=0.05),
    'angry': dict(brow=1.0, smile=-0.85, puff=0.6, squint=0.18),
    'grumpy': dict(brow=0.7, smile=-0.6, squint=0.1),
    'sad': dict(brow=-1.0, smile=-0.8, pupil=1.12),
    'sleepy': dict(blink=0.62, smile=0.3, brow=-0.3),
    'asleep': dict(blink=1.0, smile=0.55),
    'yawn': dict(mouth=1.0, mouth_w=0.95, squint=0.85, brow=-0.45, blink=0.55),
    'sneaky': dict(squint=0.45, smile=0.95, brow=0.6),
    'determined': dict(brow=0.85, smile=0.35, squint=0.25),
    'laugh': dict(mouth=0.7, squint=0.65, smile=0.9),
    'relieved': dict(smile=0.9, blink=0.45, brow=-0.45),
    'strain': dict(squint=0.7, smile=-0.6, puff=1.0, brow=0.5),
    'love': dict(smile=0.95, eyes_big=1.15, pupil=1.25, brow=-0.3, brow_h=0.04),
    'proud': dict(smile=0.95, squint=0.35, brow_h=0.05, brow=0.2),
    'worried': dict(brow=-0.8, smile=-0.3, eyes_big=1.1, pupil=0.85),
}
D_ = (0.35, 0.0)
ARMS = {
    'down': (D_, D_), 'up': ((2.75, 0.15), (2.75, 0.15)), 'out': ((1.5, 0.1), (1.5, 0.1)),
    'wave': (D_, (2.6, 0.3)), 'shh': (D_, (1.95, 1.1)), 'point_up': (D_, (2.85, 0.35)), 'point': (D_, (1.45, 1.0)),
    'push': ((1.45, 1.25), (1.45, 1.25)), 'hips': ((0.75, -0.6), (0.75, -0.6)), 'hold_front': ((1.15, 1.05), (1.15, 1.05)),
    'stretch': ((2.9, -0.1), (2.9, -0.1)), 'cheer': ((2.5, 0.4), (2.5, 0.4)), 'cover_eyes': ((2.2, 1.25), (2.2, 1.25)),
    'facepalm': (D_, (2.25, 1.2)), 'thumbs': (D_, (1.3, 1.0)), 'offer': ((1.25, 1.1), D_),
}


def ease(u):
    u = 0.0 if u < 0 else 1.0 if u > 1 else u
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    if isinstance(a, (tuple, list)):
        return tuple(lerp(x, y, u) for x, y in zip(a, b))
    return a + (b - a) * u


def _norm_look(v):
    return v if isinstance(v[0], (tuple, list)) else (tuple(v), tuple(v))


class Actor3D:
    def __init__(self, story, kind, name, **pose):
        self.s = story
        self.kind = kind
        self.name = name
        self.build = BUILDERS[kind]
        base = dict(BASE)
        base.update(pose)
        base['look'] = _norm_look(base['look'])
        self.keys = {k: [(0.0, v)] for k, v in base.items() if k not in ('acc',)}
        self.keys['pos'] = [(0.0, (base['x'], base['z']))]
        self.acc = [(0.0, 1e9, tuple(base.get('acc', ())))]
        self.walks = []          # (t0, t1, style)
        self.arcs = []           # (t0, t1, h)
        self.drives = []         # (t0, t1, fn)
        self.osc = []            # (t0, t1, channel, amp, freq)
        self.shakes = []         # (t0, t1, amp)
        self.hides = []
        self.no_blink = []
        rng = random.Random(hash(name) & 0xffff)
        self.blinks = []
        t = rng.uniform(0.5, 2.0)
        while t < 2000:
            self.blinks.append(t)
            t += rng.uniform(2.4, 4.2)

    # ---------------------------------------------------------------- keyframe core
    def val(self, ch, t):
        ks = self.keys[ch]
        if t <= ks[0][0]:
            return ks[0][1]
        for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
            if t < t1:
                return lerp(v0, v1, ease((t - t0) / max(1e-6, t1 - t0)))
        return ks[-1][1]

    def _key(self, ch, t, v, dur):
        if ch == 'look':
            v = _norm_look(v)
        ks = self.keys[ch]
        v0 = self.val(ch, t)
        ks[:] = [k for k in ks if k[0] < t] + [(t, v0), (t + max(dur, 1e-3), v)]

    def set(self, t, dur=0.25, **vals):
        for k, v in vals.items():
            if k == 'acc':
                self.acc.append((t, 1e9, tuple(v)))
                continue
            self._key(k, t, v, dur)
        return self

    # ---------------------------------------------------------------- movement
    def place(self, t, x, z, y=0.0, yaw=None):
        self._key('pos', t, (x, z), 0.001)
        self._key('y', t, y, 0.001)
        if yaw is not None:
            self._key('yaw', t, yaw, 0.001)
        return self

    def face(self, t, yaw, dur=0.3):
        self._key('yaw', t, yaw, dur)
        return self

    def walk(self, t0, t1, to, style='walk', face=True):
        x0, z0 = self.val('pos', t0)
        if face and (abs(to[0] - x0) + abs(to[1] - z0)) > 0.05:
            self._key('yaw', t0, math.atan2(to[0] - x0, to[1] - z0), 0.25)
        self._key('pos', t0, to, t1 - t0)
        self.walks.append((t0, t1, style))
        return self

    def jump(self, t0, t1, to=None, h=0.6, y1=None):
        if to is not None:
            self._key('pos', t0, to, t1 - t0)
        y0 = self.val('y', t0)
        self._key('y', t0, y0 if y1 is None else y1, t1 - t0)
        self.arcs.append((t0, t1, h))
        return self

    def rise(self, t0, t1, y1):
        self._key('y', t0, y1, t1 - t0)
        return self

    def drive(self, t0, t1, fn):
        self.drives.append((t0, t1, fn))
        return self

    def hide(self, t0, t1):
        self.hides.append((t0, t1))
        return self

    def hidden(self, t):
        return any(a <= t < b for a, b in self.hides)

    # ---------------------------------------------------------------- face / body
    def expr(self, t, name, dur=0.2, **extra):
        target = {k: BASE[k] for k in FACE}
        target.update(EXPR[name])
        target.update(extra)
        for k, v in target.items():
            self._key(k, t, v, dur)
        for w in self.no_blink:
            if w[0] < t < w[1]:
                w[1] = t
        if name == 'asleep':
            self.no_blink.append([t, 1e9])
        return self

    def look(self, t, v, dur=0.2):
        self._key('look', t, v, dur)
        return self

    def arms(self, t, preset, dur=0.25):
        L, R = ARMS[preset] if isinstance(preset, str) else preset
        self._key('armL', t, L, dur)
        self._key('armR', t, R, dur)
        if preset == 'wave':
            self.osc.append((t + dur, t + dur + 2.0, 'armR_wave', 0.35, 9.0))
        return self

    def squash(self, t, amt, dur=0.4):
        s0 = self.val('squash', t)
        ks = self.keys['squash']
        ks[:] = [k for k in ks if k[0] < t] + [(t, s0), (t + dur * 0.3, amt), (t + dur, 1.0)]
        return self

    def shake(self, t0, t1, amp=0.04, freq=22.0):
        self.shakes.append((t0, t1, amp, freq))
        return self

    def laugh(self, t0, t1, speed=10.0):
        self.osc.append((t0, t1, 'mouth', 0.32, speed))
        self.osc.append((t0, t1, 'bounce', 0.03, speed))
        return self

    def talk(self, t0, t1):
        self.osc.append((t0, t1, 'mouth', 0.3, 13.0))
        return self

    def osc_add(self, t0, t1, ch, amp, freq):
        self.osc.append((t0, t1, ch, amp, freq))
        return self

    # ---------------------------------------------------------------- evaluate
    def pose(self, t):
        q = self.pose_raw(t)
        if getattr(self.s, 'collide', False):
            self.s.push_apart(self, q, t)
        return q

    def pose_raw(self, t):
        q = {}
        for ch in self.keys:
            q[ch] = self.val(ch, t)
        q['x'], q['z'] = q.pop('pos')
        for (a, b, h) in self.arcs:
            if a <= t < b:
                u = (t - a) / (b - a)
                q['y'] += h * 4 * u * (1 - u)
        amp = 0.0
        for (a, b, style) in self.walks:
            if a <= t < b:
                amp = {'walk': 1.0, 'waddle': 1.0, 'tiptoe': 0.5, 'run': 1.4, 'stomp': 1.2, 'hop': 0.35, 'sneak': 0.8, 'scurry': 0.8, 'stroll': 1.0, 'dash': 1.5}.get(style, 1.0)
                per = {'walk': 0.8, 'waddle': 0.9, 'tiptoe': 1.1, 'run': 0.42, 'stomp': 0.7, 'hop': 0.46, 'sneak': 1.3, 'scurry': 0.3, 'stroll': 0.75, 'dash': 0.36}.get(style, 0.8)
                q['walk'] = (t - a) * 2 * math.pi / per
                q['walk_amp'] = amp
                q['squash'] *= 1 + 0.035 * math.sin(q['walk'] * 2) * amp
                if style == 'waddle':
                    q['roll'] += 0.07 * math.sin(q['walk'])
                if style == 'tiptoe':
                    q['y'] += 0.06 + 0.04 * abs(math.sin(q['walk']))
                    q['lean'] += 0.12
                if style == 'run':
                    q['lean'] += 0.15
                if style == 'stomp':
                    q['y'] += 0.05 * abs(math.sin(q['walk']))
                # 3D-003 styles: smoother, with body bob
                if style == 'hop':           # bunny hops: both feet together, squash on landing, stretch in the air
                    u = ((t - a) / per) % 1.0
                    q['y'] += 0.26 * math.sin(math.pi * u)
                    q['squash'] *= 1.0 + 0.12 * math.cos(2 * math.pi * u) * (1 if u > 0.15 and u < 0.85 else -1) * 0.6
                    q['lean'] += 0.18 * math.sin(math.pi * u)
                    q['walk'] = 0.0
                if style == 'stroll' or style == 'walk_b':
                    q['y'] += 0.03 * abs(math.sin(q['walk']))
                if style == 'sneak':         # long careful steps, crouched forward
                    q['lean'] += 0.3
                    q['y'] += 0.03 * abs(math.sin(q['walk']))
                if style == 'scurry':
                    q['y'] += 0.025 * abs(math.sin(q['walk']))
                    q['lean'] += 0.1
                if style == 'dash':
                    q['lean'] += 0.28
                    q['y'] += 0.05 * abs(math.sin(q['walk']))
        for (a, b, ch, amp_, f) in self.osc:
            if a <= t < b:
                w = math.sin((t - a) * f)
                if ch == 'mouth':
                    q['mouth'] = max(q['mouth'], 0.35) + amp_ * abs(w)
                elif ch == 'bounce':
                    q['squash'] *= 1 + amp_ * w
                elif ch == 'armR_wave':
                    ra, fw = q['armR']
                    q['armR'] = (ra + amp_ * w, fw)
                elif ch in ('roll', 'head_roll', 'head_turn', 'lean', 'y', 'flap', 'puff', 'head_nod', 'tail', 'trunk', 'x', 'yaw'):
                    q[ch] = q[ch] + amp_ * (abs(w) if ch in ('puff', 'y') else w)
        for (a, b, amp_, f) in self.shakes:
            if a <= t < b:
                q['roll'] += amp_ * math.sin(t * f)
                q['x'] += amp_ * 0.5 * math.sin(t * f * 1.3)
        for (a, b, fn) in self.drives:
            if a <= t < b:
                q.update(fn(t))
        # automatic blinks (not while asleep / eyes already closing)
        if q['blink'] < 0.5 and not any(a <= t < b for (a, b) in self.no_blink):
            for tb in self.blinks:
                if tb <= t < tb + 0.16:
                    q['blink'] = max(q['blink'], 1 - abs((t - tb) / 0.08 - 1))
                    break
                if tb > t:
                    break
        acc = ()
        for (a, b, v) in self.acc:
            if a <= t < b:
                acc = v
        q['acc'] = acc
        return q

    def head_pos(self, t):
        from .cast3d import HEAD
        q = self.pose(t)
        sq = q['squash']
        if q.get('hang', 0) > 0.5:          # hanging upside down: head below the feet
            from .cast3d import HANG_HEAD
            return (q['x'], q['y'] + HANG_HEAD.get(self.kind, -HEAD[self.kind]) + 0.1, q['z'])
        from .cast3d import SIT_DROP
        return (q['x'], q['y'] + HEAD[self.kind] * sq - SIT_DROP.get(self.kind, 0.0) * q.get('sit', 0.0), q['z'])

    def base_y(self, q):
        """lowest point of the body (feet, or the head when hanging upside down)"""
        from .cast3d import HEAD
        if q.get('hang', 0) > 0.5:
            from .cast3d import HANG_HEAD
            return q['y'] + HANG_HEAD.get(self.kind, -HEAD[self.kind]) - 0.35
        return q['y']
