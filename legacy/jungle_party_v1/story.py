import math
from eng import *
import world as Wd
from world import proj, CAM
from chars import spec, default_pose, draw_char, aim
from render import actor, shadow_item

DUR = 36.0
BEAT = 60.0 / 112.0

# ======================================================================= specs
SP = dict(
    g1=spec('rhino', vest=(30, 52, 112), band=(206, 40, 40)),
    g2=spec('rhino', vest=(34, 92, 52), band=(244, 204, 40)),
    mk=spec('monkey'), rb=spec('rabbit'),
    gm=spec('giraffe', acc='bow'), gf=spec('giraffe', female=True, acc='flower'),
    pm=spec('panda'), pf=spec('panda', female=True),
    em=spec('elephant', acc=(200, 60, 60)), ef=spec('elephant', female=True, acc=(250, 170, 210)),
    zm=spec('zebra', acc=(220, 60, 60)), zf=spec('zebra', female=True, acc=(250, 120, 180)),
    hm=spec('hippo', acc=(60, 120, 220)), hf=spec('hippo', female=True, acc=(250, 200, 70)),
    dm=spec('deer'), df=spec('deer', female=True),
    fm=spec('fox', acc=(60, 120, 220)), ff=spec('fox', female=True, acc=(250, 120, 180)),
    qm=spec('parrot', fur=(60, 140, 230), belly=(250, 220, 90)), qf=spec('parrot', female=True, fur=(230, 70, 70), belly=(250, 220, 90)),
)

# ======================================================================= tracks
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
            seg_l = L[i] - L[i - 1]
            k = 0 if seg_l < 1e-9 else (d - L[i - 1]) / seg_l
            return (lerp(pts[i - 1][0], pts[i][0], k), lerp(pts[i - 1][1], pts[i][1], k))
    return pts[-1]


class Track:
    def __init__(self, x, D, stride=0.7):
        self.p0 = (x, D)
        self.mv = []
        self.stride = stride
        self._cache = None

    def to(self, t0, t1, *pts):
        start = self.mv[-1][2][-1] if self.mv else self.p0
        self.mv.append((t0, t1, [start] + list(pts)))
        return self

    def pos(self, t):
        p = self.p0
        for t0, t1, pts in self.mv:
            if t < t0:
                return p
            if t >= t1:
                p = pts[-1]
                continue
            u = (t - t0) / (t1 - t0)
            u = lerp(u, sstep(u), 0.6)
            return along(pts, u)
        return p

    def vel(self, t):
        a = self.pos(t - 0.06)
        b = self.pos(t + 0.06)
        return ((b[0] - a[0]) / 0.12, (b[1] - a[1]) / 0.12)

    def phase(self, t):
        if self._cache is None:
            n = int(DUR * 60) + 2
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

    def face(self, t, turn0=0.0, back0=0.0):
        vx, vD = self.vel(t)
        sp = math.hypot(vx, vD)
        if sp < 0.12:
            return turn0, back0, 0.0
        w = clamp((sp - 0.12) / 0.3)
        turn = clamp(vx / sp * 1.25, -1, 1)
        back = 1.0 if vD / sp > 0.3 else 0.0
        return lerp(turn0, turn, w), (back if w > 0.4 else back0), clamp(sp / 0.9)


def walkpose(tr, t, sp, turn0=0.0, back0=0.0, **kw):
    turn, back, amt = tr.face(t, turn0, back0)
    p = default_pose(t=t, turn=turn, back=back, walk=tr.phase(t), wamt=amt,
                     bob=abs(math.sin(tr.phase(t))) * 0.025 * sp['H'] * amt)
    p.update(kw)
    return p

# ======================================================================= IK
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


REST = (0.16, 0.12)

# ======================================================================= gate events
G1POST = (-1.15, 5.9)
G2POST = (1.15, 5.9)
GUEST_D = 5.2
MEET_X = 0.82


class Ev:
    def __init__(self, ta, hm, both=True, st_gap=2.0, take=0.6):
        self.ta = ta
        self.tk0 = ta + 0.15
        self.tk1 = self.tk0 + take
        self.st = self.tk1 + st_gap
        self.r0 = self.st + 0.4
        self.r1 = self.r0 + 0.45
        self.end = self.r1 + 0.1
        self.hm = hm
        self.both = both


EVENTS = [
    Ev(-0.5, 1.5, st_gap=2.6),        # giraffes (already at gate in frame 1)
    Ev(6.0, 1.12, st_gap=0.4, take=0.45),   # pandas
    Ev(12.4, 1.38, st_gap=1.1),       # elephants
    Ev(16.8, 1.3, st_gap=0.8),        # zebras
    Ev(24.0, 1.0, st_gap=1.0),        # foxes (Rabbit waits beside G1)
    Ev(27.9, 1.3, both=False, st_gap=0.7),  # deer (G2 alone)
    Ev(34.8, 0.75, st_gap=1.0),       # parrots (end)
]
# giraffes: frame 1 already exchanging
EVENTS[0].tk0, EVENTS[0].tk1, EVENTS[0].st = 0.0, 0.7, 3.6
EVENTS[0].r0, EVENTS[0].r1 = 4.0, 4.35
EVENTS[0].end = 4.45


def guest_arm(sp, t, ev, side, gx):
    """arm angles + held item for a guest standing at gate (side -1 = male toward G1)"""
    mx = -MEET_X if side < 0 else MEET_X
    if ev.both is False and side < 0:
        mx = 0.2
    tgt = ik(sp, side, mx - gx, -ev.hm)
    hold = None
    w = 0.0
    if t < ev.tk0 - 0.6:
        hold = 'card'
        w = 0.0
    elif t < ev.tk1:
        w = seg(t, ev.tk0 - 0.3, ev.tk0 + 0.25)
        hold = 'card'
    elif t < ev.r0:
        w = 1 - seg(t, ev.tk1, ev.tk1 + 0.35)
    elif t < ev.r1:
        w = seg(t, ev.r0, ev.r0 + 0.3)
    else:
        w = 1 - seg(t, ev.r1, ev.r1 + 0.4)
        hold = 'card_st' if t < ev.r1 + 1.6 else None
    if ev.r0 <= t < ev.r1 and t > ev.r1 - 0.12:
        hold = 'card_st'
    hand_rest = (0.45, -0.9)
    a = blend(hand_rest if hold else REST, tgt, w)
    if t < ev.tk0 - 0.6 and hold:
        a = (0.4, -1.0)
    return a, hold


def active_event(t, lo=-1.0):
    for ev in EVENTS:
        if ev.ta - 0.6 <= t < ev.end + 0.2:
            return ev
    return None


def guard_state(t, which):
    """arms/hold/head for a guard doing the gate routine"""
    sp = SP[which]
    ev = active_event(t)
    p = {}
    if which == 'g1':
        tool_arm = 'armR'
        p['armR'] = (0.55, -1.45)
        p['hold'] = {'R': 'clipboard'}
        free = 'armL'
        fside = -1
        mx = -MEET_X
        gx = G1POST[0]
    else:
        p['armL'] = (0.5, -1.35)
        p['hold'] = {'L': 'stamp'}
        free = 'armR'
        fside = 1
        mx = MEET_X
        gx = G2POST[0]
    p[free] = REST
    p['mouth'] = 'flat'
    p['brows'] = 'neutral'
    p['look'] = (0.0, 0.2)
    if ev is None or (which == 'g1' and ev.both is False):
        return p
    hm = ev.hm
    if which == 'g2' and ev.both is False:
        mxs = [MEET_X, 0.2]
    reach = ik(sp, fside, mx - gx, -hm, 0, 1.0)
    holdpt_g2 = ik(sp, 1, -0.05, -1.25, 0, 1.0)
    # take
    if t < ev.tk1:
        w = seg(t, ev.tk1 - 0.4, ev.tk1 - 0.1)
        p[free] = blend(REST, reach, w)
        p['look'] = (0.5 * (1 if which == 'g1' else -1), 0.6)
        return p
    if t < ev.r0:
        if which == 'g1':
            p['hold'] = {'R': 'clipboard_card' if t < ev.st else 'clipboard_card_st'}
            w = 1 - seg(t, ev.tk1, ev.tk1 + 0.3)
            p[free] = blend(REST, reach, w)
            # tick/stamp with free hand
            tick = ik(sp, -1, 0.15, -1.15, 0, 1.0)
            k = seg(t, ev.st - 0.3, ev.st) * (1 - seg(t, ev.st + 0.1, ev.st + 0.3))
            if k > 0:
                p[free] = blend(p[free], tick, k)
        else:
            w = seg(t, ev.tk1, ev.tk1 + 0.3)
            p[free] = blend(reach, holdpt_g2, w)
            p['hold'] = {'L': 'stamp', 'R': 'card' if t < ev.st else 'card_st'}
            up = ik(sp, -1, 0.05, -1.55, 0, 1.0)
            down = ik(sp, -1, 0.02, -1.3, 0, 1.0)
            k = seg(t, ev.st - 0.35, ev.st - 0.1)
            k2 = seg(t, ev.st - 0.1, ev.st) * (1 - seg(t, ev.st + 0.1, ev.st + 0.3))
            p['armL'] = blend(blend((0.5, -1.35), up, k * (1 - seg(t, ev.st + 0.15, ev.st + 0.35))), down, k2)
        p['look'] = (0.3 * (1 if which == 'g1' else -1), 1.0)
        p['brows'] = 'flat'
        if t > ev.st:
            p['mouth'] = 'smile'
            p['brows'] = 'neutral'
        return p
    if t < ev.r1 + 0.3:
        w = seg(t, ev.r0, ev.r0 + 0.3) * (1 - seg(t, ev.r1, ev.r1 + 0.3))
        src = holdpt_g2 if which == 'g2' else REST
        p[free] = blend(src, reach, w)
        if t < ev.r1 - 0.12:
            if which == 'g1':
                p['hold'] = {'R': 'clipboard', 'L': 'card_st'}
            else:
                p['hold'] = {'L': 'stamp', 'R': 'card_st'}
        p['mouth'] = 'smile'
        p['look'] = (0.4 * (1 if which == 'g1' else -1), 0.5)
    return p


# ======================================================================= queue couples
def couple(t, key_m, key_f, ev, arrive0, queue_t, spots, enter_dur=1.7, queueD=3.9, step_dur=0.7, qx=0.0, gxs=(-0.45, 0.45)):
    """returns draw items for an arriving couple"""
    items = []
    for side, key in ((-1, key_m), (1, key_f)):
        sp = SP[key]
        gx = gxs[0] if side < 0 else gxs[1]
        tr = _tracks.get((key, ev.ta))
        if tr is None:
            tr = Track(gx * 1.2 + side * 0.15 + qx * 2.2, 0.9 + qx * 0.6, sp['leg'] * 2.2)
            if arrive0 is not None:
                tr.to(arrive0, arrive0 + 2.0, (gx + qx, queueD))
                tr.to(ev.ta - step_dur, ev.ta, (gx, GUEST_D))
            else:
                tr.p0 = (gx, GUEST_D)
            te = ev.r1 + 0.25
            tx, tD = spots[0 if side < 0 else 1]
            tr.to(te, te + enter_dur, (gx * 0.9, 6.6), (gx * 0.8 + (tx - gx) * 0.25, 7.6), (tx, tD))
            _tracks[(key, ev.ta)] = tr
        x, D = tr.pos(t)
        if D < 0.6 and t < (arrive0 or 0) + 0.2:
            continue
        te = ev.r1 + 0.25
        if t > te + enter_dur + 0.1:
            # joined the party: dance
            items.extend(dancer(t, sp, x, D, 'dance', hash(key) % 7, react=True))
            continue
        turn0 = side * -0.25 if D > 5 else 0
        p = walkpose(tr, t, sp, turn0, 0)
        if ev.ta - 0.1 <= t <= ev.end + 0.3 or (arrive0 is None and t < ev.end + 0.3):
            a, hold = guest_arm(sp, t, ev, side, x)
            k = 'armL' if side < 0 else 'armR'
            p[k] = a
            if hold:
                p['hold'] = {('L' if side < 0 else 'R'): hold}
            p['look'] = (side * 0.5, 0.2)
            p['mouth'] = 'smile'
        elif t < ev.ta - 0.1:
            p['hold'] = {('L' if side < 0 else 'R'): 'card'}
            k = 'armL' if side < 0 else 'armR'
            p[k] = (0.4, -1.0)
            p['look'] = (0, -0.4)
        else:
            if t < ev.r1 + 1.6:
                p['hold'] = {('L' if side < 0 else 'R'): 'card_st'}
                p['armL' if side < 0 else 'armR'] = (0.4, -1.0)
            p['mouth'] = 'grin'
        p['blink'] = blink(t, hash(key) % 5)
        items.append(actor(sp, x, D, 0, p))
        items.append(shadow_item(x, D, sp['bw'] * 0.7))
    return items


_tracks = {}


def blink(t, ph):
    u = (t + ph * 0.71) % 3.3
    return 1.0 if u < 0.12 else 0.0


# ======================================================================= crowd
CROWD = [
    ('zebra', 0, -2.9, 9.6, 'dance'), ('fox', 1, -3.6, 11.4, 'clap'), ('deer', 0, -2.6, 13.2, 'dance'),
    ('hippo', 0, -0.8, 14.3, 'sway'), ('parrot', 0, 0.6, 14.6, 'dance'), ('elephant', 0, 2.1, 14.0, 'sway'),
    ('panda', 0, 3.5, 12.7, 'dance'), ('smallmonkey', 0, 2.9, 10.0, 'dance'), ('giraffe', 1, -1.6, 15.0, 'sway'),
    ('parrot', 1, 4.6, 12.4, 'clap'), ('fox', 0, -1.6, 12.8, 'dance'), ('zebra', 1, 1.6, 12.1, 'dance'),
    ('deer', 1, -3.3, 10.3, 'clap'), ('smallmonkey', 1, -1.3, 9.0, 'dance'), ('hippo', 1, 4.2, 13.6, 'clap'),
    ('parrot', 0, -4.4, 10.8, 'dance'), ('elephant', 1, 0.7, 15.6, 'sway'),
]
CROWD_SPECS = []
for i, (k, f, x, D, st) in enumerate(CROWD):
    acc = [(220, 60, 60), (60, 120, 220), (250, 200, 70), (250, 120, 180)][i % 4]
    if k == 'giraffe':
        CROWD_SPECS.append(spec(k, female=bool(f), acc='flower' if f else 'bow'))
    else:
        CROWD_SPECS.append(spec(k, female=bool(f), acc=acc))

SURPRISE = (21.25, 22.3)
CLAP = (22.3, 24.3)
LAUGH = (30.1, 31.9)
LAND_T = 21.25


def dancer(t, sp, x, D, style, ph, react=True, near=None):
    b = t / BEAT * math.pi + ph * 0.9
    p = default_pose(t=t, blink=blink(t, ph))
    turn = math.sin(b * 0.5) * 0.25
    p['turn'] = turn
    mood = 'party'
    if react and SURPRISE[0] <= t < SURPRISE[1]:
        mood = 'surprise'
    elif react and CLAP[0] <= t < CLAP[1]:
        mood = 'clap'
    elif react and LAUGH[0] <= t < LAUGH[1]:
        mood = 'laugh'
    dx = Wd.PC[0] - x
    if mood == 'surprise':
        p['turn'] = clamp(dx * 0.25, -0.7, 0.7)
        p['mouth'] = 'o'
        p['eyes'] = 'wide'
        p['brows'] = 'up'
        p['armL'] = (0.9, -0.3)
        p['armR'] = (0.9, -0.3)
        p['bob'] = 0.03 * sp['H'] * seg(t, SURPRISE[0], SURPRISE[0] + 0.15)
        p['look'] = (clamp(dx, -1, 1) * 0.6, -0.1)
    elif mood == 'clap' or (style == 'clap' and mood == 'party'):
        c = abs(math.sin(b * 1.0))
        p['armL'] = (0.6 + 0.25 * c, -1.6 + 0.6 * c)
        p['armR'] = (0.6 + 0.25 * c, -1.6 + 0.6 * c)
        p['mouth'] = 'grin'
        p['bob'] = abs(math.sin(b)) * 0.02 * sp['H']
        if mood == 'clap':
            p['turn'] = clamp(dx * 0.2, -0.6, 0.6)
            p['look'] = (clamp(dx, -1, 1) * 0.5, 0)
    elif mood == 'laugh':
        p['mouth'] = 'laugh'
        p['eyes'] = 'happy'
        p['bob'] = abs(math.sin(t * 16 + ph)) * 0.03 * sp['H']
        p['armL'] = (0.7, -1.9)
        p['armR'] = (0.7, -1.9)
        p['turn'] = clamp(dx * 0.2, -0.6, 0.6)
        p['tilt'] = math.sin(t * 8) * 0.06
    elif style == 'dance':
        s = math.sin(b)
        p['bob'] = abs(s) * 0.05 * sp['H']
        p['armL'] = (2.4 + 0.4 * s, 0.3)
        p['armR'] = (2.4 - 0.4 * s, 0.3)
        p['mouth'] = 'grin' if (ph % 2) else 'smile'
        p['eyes'] = 'happy' if (int(b / math.pi) + ph) % 4 == 0 else 'open'
        p['lean'] = s * 0.06
        p['walk'] = b
        p['wamt'] = 0.35
    else:
        s = math.sin(b * 0.5)
        p['lean'] = s * 0.07
        p['armL'] = (0.35 + 0.2 * s, -0.2)
        p['armR'] = (0.35 - 0.2 * s, -0.2)
        p['mouth'] = 'smile'
    return [actor(sp, x, D, 0, p), shadow_item(x, D, sp['bw'] * 0.7)]


# ======================================================================= MONKEY
MK = Track(0.3, 0.9, 0.85)
MK.to(6.2, 7.3, (0.05, 3.5))          # arrive behind the pandas
MK.to(8.3, 8.85, (0.0, 5.05))          # pandas admitted -> step up
MK.to(11.4, 12.0, (-1.95, 4.75))       # step aside for elephants
MK.to(13.5, 15.2, (-3.2, 5.2), (-5.4, 5.75), (-6.75, 6.05))   # walk left to the tree
CLIMB0, CLIMB1, CLIMB2 = 15.3, 16.8, 17.8
BR_H = 5.72
ROPE_GRAB, LOOK_PARTY, STEP_BACK, PUSH, RELEASE, LAND = 18.45, 18.75, 19.15, 19.95, 20.6, LAND_T
ROPE_R = 2.8
TH0 = math.asin(-1.8 / ROPE_R)
TH1 = 0.62
TH_REL = 0.46
HAND_UP = 1.175


def monkey_items(t):
    sp = SP['mk']
    out = []
    bl = blink(t, 2)
    # -------------------------------------------------- scene 1 / early scene 2 (ground, front)
    if t < CLIMB0:
        x, D = MK.pos(t)
        if t < 6.2:
            return out
        p = walkpose(MK, t, sp, 0, 0, blink=bl, mouth='grin', brows='neutral')
        if 7.25 <= t < 8.3:          # sees the party: excited
            p.update(eyes='wide', mouth='grin', brows='up', look=(0, -0.8), bob=abs(math.sin(t * 14)) * 0.04)
            p['armL'] = (2.2, 0.4)
            p['armR'] = (2.2, 0.4)
        if 8.9 <= t < 9.5:           # search pockets
            k = (t - 8.9) / 0.6
            p['look'] = (0, 0.9)
            p['mouth'] = 'smirk'
            if k < 0.33:
                p['armL'] = ik(sp, -1, -0.12, -0.5)
                p['armR'] = REST
            elif k < 0.66:
                p['armR'] = ik(sp, 1, 0.12, -0.5)
                p['armL'] = REST
            else:
                p['armR'] = ik(sp, 1, -0.02, -0.62)
                p['armL'] = REST
            p['tilt'] = math.sin(t * 9) * 0.05
        elif 9.5 <= t < 10.3:         # empty paws
            w = seg(t, 9.5, 9.8)
            p['armL'] = blend(REST, (1.25, 0.5), w)
            p['armR'] = blend(REST, (1.25, 0.5), w)
            p['mouth'] = 'grin' if t < 9.9 else 'innocent'
            p['brows'] = 'up'
            p['look'] = (0.6 * math.sin(t * 3), -0.3)
        elif 10.3 <= t < 10.75:        # points at the party (over his shoulder)
            w = seg(t, 10.3, 10.45)
            p['armR'] = blend(REST, (2.75, 0.35), w)
            p['turn'] = 0.3
            p['mouth'] = 'grin'
            p['look'] = (0.6, -0.6)
        elif 10.75 <= t < 11.15:       # points at himself
            w = seg(t, 10.75, 10.9)
            p['armL'] = blend(REST, ik(sp, -1, 0.04, -0.62), w)
            p['mouth'] = 'grin'
            p['brows'] = 'up'
        elif 11.15 <= t < 11.4:
            p['mouth'] = 'innocent'
            p['eyes'] = 'wide'
            p['brows'] = 'up'
            p['armL'] = ik(sp, -1, 0.04, -0.62)
        elif 11.4 <= t < 13.5:
            if t < 12.0:
                p['mouth'] = 'frown'
                p['brows'] = 'sad'
            elif t < 12.6:      # looks at the busy guards
                p['turn'] = 0.45
                p['look'] = (0.8, 0)
                p['mouth'] = 'frown'
                p['brows'] = 'flat'
            else:                # looks left at the tree, slowly smiles
                p['turn'] = -lerp(0.2, 0.9, seg(t, 12.6, 12.9))
                p['look'] = (-0.9, -0.5)
                p['mouth'] = 'flat' if t < 13.0 else 'smirk'
                p['brows'] = 'flat' if t < 13.0 else 'sly'
                if 13.05 < t < 13.45:
                    p['armR'] = ik(sp, 1, 0.1, -0.95)   # rubs chin
                    p['tilt'] = -0.1
        elif t >= 13.5:
            p['mouth'] = 'smirk'
            p['brows'] = 'sly'
            if t > 15.0:
                p['turn'] = 0
                p['back'] = 1
        out.append(actor(sp, x, D, 0, p))
        out.append(shadow_item(x, D, 0.25))
        return out
    # -------------------------------------------------- climbing the trunk (back view)
    if t < CLIMB2 + 0.0:
        if t < CLIMB1:
            h = lerp(0, 3.0, sstep((t - CLIMB0) / (CLIMB1 - CLIMB0)) * 0.6 + 0.4 * lin(t, CLIMB0, CLIMB1))
        else:
            h = lerp(3.0, BR_H - 0.05, sstep((t - CLIMB1) / (CLIMB2 - CLIMB1)))
        cyc = h * 4.2
        x = -6.75 - 0.05 * math.sin(cyc)
        p = default_pose(t=t, back=1, walk=cyc, wamt=1.0)
        p['armL'] = (math.pi - 0.35 + 0.3 * math.sin(cyc), 0.15)
        p['armR'] = (math.pi - 0.35 - 0.3 * math.sin(cyc), 0.15)
        if CLIMB1 - 0.15 < t < CLIMB1 + 0.15:
            p['back'] = 0
            p['turn'] = 0.6
            p['mouth'] = 'grin'
            p['look'] = (0.8, -0.8)
        out.append(actor(sp, x, 6.45, h, p, sortD=6.45))
        return out
    # -------------------------------------------------- on the high branch
    if t < PUSH:
        p = default_pose(t=t, blink=bl)
        if t < ROPE_GRAB:
            x = lerp(-6.6, -4.45, sstep((t - CLIMB2 - 0.1) / (ROPE_GRAB - CLIMB2 - 0.25)))
            tr_turn = 1.0
            p.update(turn=tr_turn, walk=x * 4.5, wamt=0.9 if t < ROPE_GRAB - 0.12 else 0,
                     mouth='smirk', brows='sly', armL=(0.5, 0.3), armR=(0.9, 0.4))
            h = BR_H - (x + 6.6) * 0.05
            out.append(actor(sp, x, 6.45, h, p))
            return out
        # holding rope
        if t < STEP_BACK:
            x = -4.45
            p.update(turn=0.4, back=0, mouth='grin' if t > LOOK_PARTY else 'smirk', brows='sly',
                     armL=(math.pi - 0.15, 0.0), armR=(math.pi - 0.15, 0.0),
                     look=(0.9, -0.2) if t > LOOK_PARTY else (0.3, -0.9))
            if t > LOOK_PARTY:
                p['eyes'] = 'wide' if t < LOOK_PARTY + 0.25 else 'open'
        else:
            x = lerp(-4.45, -6.0, sstep((t - STEP_BACK) / (PUSH - 0.3 - STEP_BACK)))
            p.update(turn=0.6, walk=-x * 5, wamt=0.7 if t < PUSH - 0.3 else 0, mouth='smirk', brows='sly',
                     look=(0.8, 0))
            sq = seg(t, PUSH - 0.3, PUSH - 0.1) * (1 - seg(t, PUSH - 0.08, PUSH))
            p['squash'] = 1 - 0.18 * sq
        h = BR_H - (x + 6.6) * 0.05
        # arms reach up towards the rope direction
        bx, by, s = proj(x, 6.45, h)
        hx, hy = x, h + HAND_UP
        ang = math.atan2(Wd.PIVOT[0] - hx, Wd.PIVOT[1] - hy)
        a = math.pi - ang * 0.8
        p['armL'] = (math.pi - 0.1 - ang * 0.5, 0.0)
        p['armR'] = (math.pi + 0.1 + ang * 0.5, 0.0)
        hand = proj(hx, 6.45, hy)
        out.append(actor(sp, x, 6.45, h, p))
        out.append(rope_item((hand[0], hand[1], 1.5), t, D=6.46))
        return out
    # -------------------------------------------------- the swing
    if t < RELEASE:
        u = (t - PUSH) / (RELEASE - PUSH)
        th = lerp(TH0, TH_REL, sstep(u) * 0.75 + 0.25 * u)
        hx = Wd.PIVOT[0] + math.sin(th) * ROPE_R
        hh = Wd.PIVOT[1] - math.cos(th) * ROPE_R
        D = lerp(6.45, 8.0, u)
        p = default_pose(t=t, turn=0.7, mouth='grin', eyes='wide' if u < 0.5 else 'open', brows='up',
                         armL=(math.pi, 0), armR=(math.pi, 0), liftfeet=1.0)
        hand = proj(hx, D, hh)
        out.append(hang_item(sp, hx, D, hh, th, p, sortD=6.4))
        out.append(rope_item((hand[0], hand[1], 1.5), t, D=6.42))
        return out
    # rope after release
    if t < LAND + 3.0:
        out.append(rope_item(None, t))
    if t < LAND:
        u = (t - RELEASE) / (LAND - RELEASE)
        hx0 = Wd.PIVOT[0] + math.sin(TH_REL) * ROPE_R
        hh0 = Wd.PIVOT[1] - math.cos(TH_REL) * ROPE_R - HAND_UP
        x = lerp(hx0, Wd.PC[0], u)
        D = lerp(8.0, Wd.PC[1], u)
        h = lerp(hh0, 0, u) + 1.4 * 4 * u * (1 - u)
        p = default_pose(t=t, turn=0.5, mouth='grin', brows='up', eyes='wide',
                         armL=(2.4, 0.4), armR=(2.4, 0.4), liftfeet=0.6,
                         lean=math.sin(u * math.pi) * -0.15)
        if u > 0.75:
            p['armL'] = (1.5, 0.3)
            p['armR'] = (1.5, 0.3)
        out.append(actor(sp, x, D, max(h, 0), p, sortD=(6.4 if u < 0.7 else D)))
        out.append(shadow_item(x, D, 0.25 * (0.5 + 0.5 * u)))
        return out
    return out + monkey_party(t)


def hang_item(sp, hx, D, hh, th, p, sortD=None):
    def fn(cv, g):
        bx, by, s = proj(hx, D, hh)
        cv.push()
        cv.tr(bx, by)
        cv.sc(s)
        cv.rot(-th * 0.85)
        cv.tr(0, HAND_UP)
        draw_char(cv, sp, p)
        cv.pop()
    return (sortD if sortD is not None else D, fn)


def rope_item(hand, t, D=None):
    def fn(cv, g):
        if hand is None:
            sway = 0.0
            if t > RELEASE:
                k = t - RELEASE
                sway = 0.55 * math.exp(-k * 0.9) * math.cos(k * 2.4)
            Wd.draw_rope(cv, None, sway)
        else:
            Wd.draw_rope(cv, hand)
    return (D if D is not None else Wd.TREE[1] - 0.05, fn)


# ---------------------------------------------------- monkey in the party / scene 3
SPIN0, SEE = 28.6, 29.0
LIFT0, LIFT1 = 30.0, 30.6
G1_TRACK = Track(G1POST[0], G1POST[1], 1.3)
G1_TRACK.to(26.75, 26.95, (G1POST[0] - 0.12, G1POST[1] + 0.02))
G1_TRACK.to(27.2, 28.85, (-0.6, 7.2), (0.85, 10.8))
G1_TRACK.to(30.65, 32.55, (0.6, 7.6), (0.2, 6.3), (-0.2, 5.0))
G1_TRACK.to(33.2, 34.2, (-0.75, 5.5), G1POST)
PLACE0, PLACE1 = 32.55, 33.0
SIT = (-0.95, 4.62)


def monkey_party(t):
    sp = SP['mk']
    x, D = Wd.PC
    p = default_pose(t=t, blink=blink(t, 2))
    if t < LAND + 0.25:            # landing squash
        k = seg(t, LAND, LAND + 0.12) * (1 - seg(t, LAND + 0.12, LAND + 0.25))
        p.update(squash=1 - 0.3 * k, mouth='grin', brows='up', armL=(1.5, 0.3), armR=(1.5, 0.3))
        return [actor(sp, x, D, 0, p), shadow_item(x, D, 0.25)]
    if t < LAND + 0.55:
        p.update(mouth='smirk', brows='sly')
        return [actor(sp, x, D, 0, p), shadow_item(x, D, 0.25)]
    if t < LAND + 1.15:            # brushes shoulders proudly
        k = (t - LAND - 0.55) / 0.6
        if k < 0.5:
            p['armR'] = ik(sp, 1, -0.17, -0.7)
            p['tilt'] = 0.1
        else:
            p['armL'] = ik(sp, -1, 0.17, -0.7)
            p['tilt'] = -0.1
        p.update(mouth='smirk', brows='sly', eyes='happy' if k > 0.3 else 'open')
        return [actor(sp, x, D, 0, p), shadow_item(x, D, 0.25)]
    if t < SPIN0:                  # dancing
        b = t / BEAT * math.pi
        s = math.sin(b)
        if CLAP[0] <= t < CLAP[1]:
            # two exaggerated side steps
            k = (t - CLAP[0]) / (CLAP[1] - CLAP[0])
            ox = 0.55 * math.sin(k * 2 * math.pi)
            p.update(armL=(2.2 + 0.6 * s, 0.4), armR=(2.2 - 0.6 * s, 0.4), mouth='grin', eyes='happy' if s > 0.3 else 'open',
                     lean=-0.15 * math.cos(k * 2 * math.pi), walk=k * 12, wamt=0.9, turn=0.6 * math.cos(k * 2 * math.pi),
                     bob=abs(s) * 0.08)
            x = x + ox
        else:
            p.update(armL=(2.5 + 0.4 * s, 0.6), armR=(2.5 - 0.4 * s, 0.6), mouth='grin', bob=abs(s) * 0.07,
                     lean=s * 0.1, walk=b, wamt=0.6, eyes='happy' if (int(b / math.pi)) % 3 == 0 else 'open',
                     turn=math.sin(b * 0.5) * 0.3, tail=b)
        return [actor(sp, x, D, 0, p), shadow_item(x, D, 0.25)]
    if t < SEE:                    # spin
        k = (t - SPIN0) / (SEE - SPIN0)
        a = k * 2 * math.pi
        p.update(turn=math.sin(a), back=1 if math.cos(a) < -0.2 else 0, armL=(2.0, 0.3), armR=(2.0, 0.3), mouth='grin')
        return [actor(sp, x, D, 0, p), shadow_item(x, D, 0.25)]
    if t < LIFT0:                  # sees the guard
        p.update(turn=0.5, look=(1, -0.8), mouth='o', eyes='wide', brows='up')
        if t < SEE + 0.15:
            p['squash'] = 1.08
            p['armL'] = (2.0, 0.3)
            p['armR'] = (2.0, 0.3)
        elif t < SEE + 0.35:
            pass
        else:                      # points to the others, pretending
            w = seg(t, SEE + 0.35, SEE + 0.5)
            p['armL'] = blend(REST, (1.6, 0.1), w)
            p['turn'] = 0.2
            p['mouth'] = 'grin'
            p['brows'] = 'up'
            p['look'] = (-0.8 if (t * 2) % 1 < 0.5 else 0.9, -0.3)
            if t > SEE + 0.75:
                p['armR'] = (1.8 + 0.4 * math.sin(t * 10), 0.3)
                p['bob'] = abs(math.sin(t * 12)) * 0.04
        return [actor(sp, x, D, 0, p), shadow_item(x, D, 0.25)]
    # lifted / carried / placed
    gx, gD = G1_TRACK.pos(t)
    if t < PLACE0:
        lift = seg(t, LIFT0, LIFT1) * 0.45
        p.update(turn=0.4, mouth='frown' if t < 31.2 else 'o', brows='sad' if t < 31.2 else 'up',
                 armL=(1.55, 0.25), armR=(1.55, 0.25), liftfeet=1.0 if t > LIFT0 + 0.2 else 0)
        # while carried he looks back toward the party
        if t > 30.8:
            p.update(look=(0.2, -1.0), tilt=0.15, eyes='open', mouth='frown', brows='sad')
            p['armL'] = (1.2 + 0.3 * math.sin(t * 6), 0.3)
        mx = lerp(x, gx - 0.48, seg(t, LIFT0 - 0.1, LIFT0 + 0.2))
        mD = lerp(D, gD - 0.12, seg(t, LIFT0 - 0.1, LIFT0 + 0.2))
        return [actor(sp, mx, mD, lift, p, sortD=mD - 0.05)]
    if t < PLACE1:
        k = sstep((t - PLACE0) / (PLACE1 - PLACE0))
        mx = lerp(gx - 0.48, SIT[0], k)
        mD = lerp(gD - 0.12, SIT[1], k)
        h = 0.45 * (1 - k)
        p.update(sit=k, armL=(1.3, 0.2), armR=(1.3, 0.2), mouth='o', eyes='wide', brows='up')
        return [actor(sp, mx, mD, h, p), shadow_item(mx, mD, 0.25)]
    # sitting outside with the banana
    mx, mD = SIT
    p.update(sit=1.0)
    tt = t - PLACE1
    if tt < 0.3:
        p.update(squash=1 - 0.12 * math.sin(tt / 0.3 * math.pi), mouth='frown', brows='sad')
    elif tt < 0.7:            # looks at guard
        p.update(turn=0.5, look=(0.9, -0.9), mouth='flat', brows='flat')
    elif tt < 1.0:            # reaches into vest
        p.update(armR=ik(sp, 1, -0.03, -0.62 + 0.3), look=(0.2, 1), mouth='smirk')
    elif tt < 1.3:            # pulls out banana
        w = seg(tt, 1.0, 1.25)
        p.update(armR=blend(ik(sp, 1, -0.03, -0.32), (0.9, -1.4), w), hold={'R': 'banana'}, mouth='smirk', look=(0.6, 0))
    elif tt < 1.6:            # looks at it
        p.update(armR=(0.9, -1.4), hold={'R': 'banana'}, look=(0.7, 0.2), eyes='wide', mouth='grin')
    elif tt < 1.9:            # looks at guard
        p.update(armR=(0.9, -1.4), hold={'R': 'banana'}, turn=0.5, look=(0.9, -0.9), mouth='flat', brows='up')
    elif tt < 2.15:           # same innocent smile as before
        p.update(armR=(0.9, -1.4), hold={'R': 'banana'}, turn=0.2, mouth='innocent', eyes='wide', brows='up')
    else:                     # eats the banana
        bite = int((tt - 2.15) / 0.5)
        chew = (tt - 2.15) % 0.5
        reach = chew < 0.18
        arm = ik(SP['mk'], 1, 0.05, -1.0) if reach else (0.9, -1.4)
        p.update(armR=arm, hold={'R': 'banana' if bite < 1 else 'banana_bit'}, mouth='chew' if not reach else 'o',
                 eyes='happy' if not reach else 'open', brows='neutral', turn=0.15, tilt=0.05 * math.sin(tt * 6))
    return [actor(sp, mx, mD, 0, p), shadow_item(mx, mD, 0.3)]


# ======================================================================= GUARDS
def guard_items(t):
    out = []
    # ------------ G2 always at post
    sp = SP['g2']
    st = guard_state(t, 'g2')
    p = default_pose(t=t, blink=blink(t, 4), **st)
    x2 = G2POST[0]
    # step aside when guests pass
    for ev in EVENTS:
        if ev.r1 < t < ev.r1 + 2.2:
            x2 += 0.32 * seg(t, ev.r1, ev.r1 + 0.3) * (1 - seg(t, ev.r1 + 1.7, ev.r1 + 2.1))
    # reactions to Monkey (scene 1)
    if 9.85 <= t < 11.4:
        p.update(turn=-0.35, look=(-0.8, 0.5), mouth='flat', brows='angry')
        if 10.0 <= t < 10.5:
            p['turn'] = -0.3 + 0.3 * math.sin((t - 10.0) * 26)
    if 9.6 <= t < 9.85:
        p.update(turn=-0.4, look=(-1, 0.4))
    if 11.4 <= t < 12.4:
        p.update(look=(-0.6, 0.6))
    out.append(actor(sp, x2, G2POST[1], 0, p))
    out.append(shadow_item(x2, G2POST[1], 0.6))

    # ------------ G1
    sp = SP['g1']
    gx, gD = G1_TRACK.pos(t)
    if t < 26.75:
        st = guard_state(t, 'g1')
        p = default_pose(t=t, blink=blink(t, 1), **st)
        for ev in EVENTS:
            if ev.r1 < t < ev.r1 + 2.2:
                gx -= 0.32 * seg(t, ev.r1, ev.r1 + 0.3) * (1 - seg(t, ev.r1 + 1.7, ev.r1 + 2.1))
        if 9.6 <= t < 10.0:          # looks at G2
            p.update(turn=0.6, look=(1, 0), brows='up', mouth='flat')
        elif 10.0 <= t < 10.5:       # shakes head
            p.update(turn=0.3 * math.sin((t - 10.0) * 26), look=(0.3, 0.6), mouth='flat', brows='angry')
        elif 10.5 <= t < 11.4:      # points back to the road
            w = seg(t, 10.5, 10.7)
            p['armL'] = blend(REST, (0.55, -0.15), w)
            p.update(turn=0.25, look=(0.4, 0.8), mouth='flat', brows='angry')
            p['tilt'] = -0.05
        if 24.0 < t < 26.75:        # Rabbit waiting beside: glance after finishing
            if t > 26.6:
                p.update(turn=0.5, look=(1, 0.3), brows='up', mouth='flat')
        out.append(actor(sp, gx, gD, 0, p))
        out.append(shadow_item(gx, gD, 0.6))
        return out
    # scene 3: off post
    p = walkpose(G1_TRACK, t, sp, 0.4, 0, blink=blink(t, 1), mouth='flat', brows='flat',
                 hold={'R': 'clipboard'}, armR=(0.55, -1.45))
    if t < 27.2:
        # turns toward the centre
        p.update(back=1 if t > 27.0 else 0, turn=0.3, look=(0.5, -0.8))
    if 28.85 <= t < LIFT0:
        p.update(turn=-0.35, look=(-0.6, 0.5), mouth='flat', brows='flat', back=0)
        if t > SEE + 0.4:
            p['brows'] = 'angry'
        if t > 29.6:
            p['tilt'] = -0.08
    if LIFT0 <= t < PLACE1:
        reach = ik(sp, -1, -0.45, -0.9)
        w = seg(t, LIFT0 - 0.15, LIFT0 + 0.15) * (1 - seg(t, PLACE0 + 0.2, PLACE1))
        p['armL'] = blend(REST, reach, w)
        p.update(mouth='flat', brows='angry', look=(-0.5, 0.3))
        if 30.6 <= t < PLACE0 and p['back'] > 0.5:
            p['back'] = 0
        if t >= 30.6:
            p['back'] = 0
            p['turn'] = clamp(p['turn'], -0.3, 0.3)
    if PLACE1 <= t < 33.2:
        p.update(turn=-0.4, look=(-0.8, 1), mouth='flat', brows='angry')
    if t >= 34.2:
        p.update(turn=0.4, look=(1, 0.3))
        p.update(guard_state(t, 'g1'))
    out.append(actor(sp, gx, gD, 0, p))
    out.append(shadow_item(gx, gD, 0.6))
    return out


# ======================================================================= RABBIT
RB_HOME = (0.6, 8.6)
RB = Track(RB_HOME[0], RB_HOME[1], 0.55)
RB.to(24.6, 25.5, (0.0, 7.4), (-0.62, 6.35))
RB.to(27.55, 29.1, (-0.5, 7.6), (-0.65, 10.3))
RB.to(30.85, 32.5, (-0.3, 8.0), (-0.55, 6.5))


def rabbit_items(t):
    sp = SP['rb']
    x, D = RB.pos(t)
    p = walkpose(RB, t, sp, -0.45, 0, blink=blink(t, 3), mouth='smile')
    if t < 21.2:
        b = t / BEAT * math.pi
        p.update(bob=abs(math.sin(b)) * 0.02, lean=math.sin(b * 0.5) * 0.04, look=(-0.6, -0.2))
        if 5.0 < t < 7.0:
            p['mouth'] = 'grin'
    elif t < 22.3:
        p.update(mouth='o', eyes='wide', brows='up', look=(-0.9, -0.3), turn=-0.6)
    elif t < 23.2:                 # enjoys first
        c = abs(math.sin(t / BEAT * math.pi))
        p.update(mouth='grin', armL=(0.6 + 0.2 * c, -1.6 + 0.6 * c), armR=(0.6 + 0.2 * c, -1.6 + 0.6 * c),
                 look=(-0.9, -0.2), turn=-0.6)
    elif t < 23.55:                # recognises Monkey: smile disappears
        p.update(mouth='flat', brows='flat', look=(-1, -0.2), turn=-0.6, eyes='open')
    elif t < 24.2:                 # points at Monkey
        w = seg(t, 23.55, 23.75)
        p.update(mouth='frown', brows='angry', look=(-1, -0.2), turn=-0.7)
        p['armL'] = blend(REST, (1.45, 0.1), w)
    elif t < 24.6:                # looks to the gate, then back
        p.update(mouth='frown', brows='angry')
        if t < 24.4:
            p.update(turn=-0.3, look=(-0.5, 0.8))
        else:
            p.update(turn=-0.8, look=(-1, -0.3))
    elif t < 25.5:                 # walks to gate (deliberate, not running)
        p.update(mouth='frown', brows='angry')
    elif t < 26.55:                # waits beside Guard 1, does not interrupt
        p.update(turn=-0.5, look=(-0.8, -0.3), mouth='flat', brows='flat',
                 armL=ik(sp, -1, 0.0, -0.45), armR=ik(sp, 1, 0.0, -0.45))
        p['bob'] = abs(math.sin(t * 6)) * 0.01
    elif t < 27.55:                # points urgently toward the centre
        p.update(turn=-0.3, mouth='frown', brows='angry', look=(-0.6, -0.4))
        w = seg(t, 26.55, 26.7)
        p['armR'] = blend(REST, (2.6 + 0.15 * math.sin(t * 22), 0.3), w)
        p['bob'] = abs(math.sin(t * 14)) * 0.02
    elif t < 29.1:                 # follows Guard 1
        p.update(mouth='frown', brows='angry')
    elif t < 30.85:
        p.update(turn=-0.6, look=(-1, -0.2), mouth='smirk' if t > 30.0 else 'flat', brows='flat')
        if t > LIFT0:
            p['eyes'] = 'happy'
            p['mouth'] = 'grin'
    elif t < 32.5:
        p.update(mouth='smile', brows='neutral')
    else:
        p.update(turn=-0.3, look=(-0.5, 0.6), mouth='smirk', brows='neutral')
        p['armL'] = ik(sp, -1, 0.1, -0.42)
        p['armR'] = ik(sp, 1, -0.1, -0.42)
    return [actor(sp, x, D, 0, p), shadow_item(x, D, 0.22)]


# ======================================================================= QUEUE / ARRIVALS
SPOTS = dict(
    giraffe=[(-2.4, 11.9), (-1.6, 13.9)], panda=[(2.25, 11.4), (3.35, 11.95)],
    elephant=[(-3.4, 13.6), (-4.25, 12.1)], zebra=[(1.2, 13.4), (2.7, 14.4)],
    fox=[(4.0, 9.6), (4.5, 11.0)], deer=[(-3.6, 9.0), (-2.4, 8.3)], hippo=[(0, 0), (0, 0)],
)


def queue_items(t):
    out = []
    out += couple(t, 'gm', 'gf', EVENTS[0], None, None, SPOTS['giraffe'], enter_dur=2.0)
    out += couple(t, 'pm', 'pf', EVENTS[1], -2.5, None, SPOTS['panda'], enter_dur=1.6, queueD=4.0, step_dur=0.8)
    out += couple(t, 'em', 'ef', EVENTS[2], 9.3, None, SPOTS['elephant'], enter_dur=1.8, queueD=3.9, qx=1.05, step_dur=0.8)
    out += couple(t, 'zm', 'zf', EVENTS[3], 13.6, None, SPOTS['zebra'], enter_dur=1.8)
    out += couple(t, 'fm', 'ff', EVENTS[4], 19.0, None, SPOTS['fox'], enter_dur=1.6, gxs=(-0.2, 0.5))
    out += couple(t, 'dm', 'df', EVENTS[5], 24.0, None, SPOTS['deer'], enter_dur=1.8, gxs=(-0.25, 0.45))
    out += couple(t, 'qm', 'qf', EVENTS[6], 32.2, None, SPOTS['hippo'], enter_dur=5.0, qx=0.7)
    return out


def crowd_items(t):
    out = []
    for i, ((k, f, x, D, st), sp) in enumerate(zip(CROWD, CROWD_SPECS)):
        out += dancer(t, sp, x, D, st, i, react=True)
    return out


# ======================================================================= CAMERA
CAMK = [
    (0.0, (0.0, 352, 1.16)), (4.4, (0.0, 350, 1.12)), (5.9, (0.0, 375, 0.95)), (6.6, (0.0, 395, 0.84)),
    (7.6, (-0.05, 392, 0.86)), (8.9, (0.0, 420, 1.12)), (11.5, (-0.3, 420, 1.12)), (12.5, (-0.9, 380, 0.95)),
    (13.6, (-2.4, 345, 0.86)), (15.2, (-5.9, 290, 1.0)), (16.6, (-6.0, 170, 1.05)),
    (17.9, (-5.5, 70, 1.0)), (19.2, (-4.9, 85, 0.95)), (19.95, (-4.7, 65, 1.0)),
    (20.6, (-3.3, 90, 0.95)), (21.25, (-0.8, 230, 1.05)), (22.4, (0.0, 268, 2.0)),
    (24.4, (0.0, 268, 2.0)), (25.4, (0.0, 330, 1.45)), (26.7, (0.0, 330, 1.45)),
    (27.6, (0.0, 295, 1.7)), (29.0, (0.0, 272, 2.0)), (30.5, (0.0, 275, 2.0)),
    (31.5, (0.0, 320, 1.5)), (32.7, (-0.35, 390, 1.1)), (33.6, (-0.55, 400, 1.22)), (35.4, (-0.55, 400, 1.22)), (36.0, (-0.45, 395, 1.12)),
]


def camera(t):
    return keys(t, CAMK)


def all_items(t):
    items = []
    items += crowd_items(t)
    items += queue_items(t)
    items += guard_items(t)
    items += monkey_items(t)
    items += rabbit_items(t)
    if t < 18.45 or t > LAND + 3.0:
        items.append(rope_item(None, t))
    return items
