"""3D EP001 - "Just One Nap!"  (~4:10)   first 3D episode (engine3d)

Cast (LOCKED 3D cast): Pudding the hippo (main), Hopper the frog, Zuzu the bird.
Place: a sunny jungle glade - a striped hammock between two trees, a lily pond, Hopper's rock, a leafy bush (afternoon -> sunset).
Goal (picture bubble at 0:02): Pudding asleep in the hammock.
Signature sound: 'ribbit'. Palette: NEW kalimba lead + NEW 'pillow' lullaby drums, mood 'sleepy'.
Running gag: the hammock flips him out (3 times - hook, push, finale).

HOOK     yawn -> picture bubble (nap) -> flops in -> the hammock FLIPS -> face in the dirt, dizzy -> Hopper laughs ->
         pokes the hammock -> climbs in very carefully -> asleep.
TRY 1    RIBBIT! -> shh -> Hopper zips his mouth -> RIBBIT! -> idea bubble: leaves as ear plugs -> snores happily ->
         Zuzu wants the leaves for her nest and steals them -> RIBBIT! -> grumpy.
TRY 2    Hopper offers to rock the hammock -> gentle... harder... HARDER -> loop -> SPLASH into the pond -> lily pad hat, spits water.
TRY 3    idea bubble: tie it tight -> pulls the ropes -> the hammock is a trampoline -> boing boing BOING -> into the bush, dizzy.
         (mid SUBSCRIBE) Hopper says sorry, loosens the rope; Zuzu brings a leaf pillow.
PEACE    "A little later..." sunset, he finally sleeps; Hopper tiptoes away... looks at the big round belly -> bubble: trampoline!
TWIST    Hopper bounces on the sleeping belly (he still snores) -> lands on his face -> eyes pop open -> chase ->
         the hammock flips a 3rd time -> everybody in the pond (Zuzu too!) -> stacked heads -> laughing.
END      all three dozing in the warm pond... Hopper ribbits in his sleep -> eyes pop -> shrug, laugh -> shore dance + SUBSCRIBE,
         The End "Sweet dreams come to those who wait!", full-screen subscribe.
"""
import math
import numpy as np
from engine3d.story3d import Story3D
from engine3d import world3d as W
from engine3d.render import Ell, Cap, Camera, rot_y, rot_z
from engine3d import cast3d

TL, TR, TZ = -2.3, 2.3, -0.8            # trees + hammock line
ROCK = (-3.6, 0.6)
BUSH = (-4.4, -1.2)
POND = (4.6, 1.3, 1.9, 1.3)              # cx cz rx rz
PERCH = (-1.2, 2.05, -0.3)


def KF(keys):
    def f(t):
        if t <= keys[0][0]:
            return keys[0][1]
        for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
            if t < t1:
                u = (t - t0) / max(1e-6, t1 - t0)
                u = u * u * (3 - 2 * u)
                return v0 + (v1 - v0) * u
        return keys[-1][1]
    return f


# ------------------------------------------------------------------ the hammock's behaviour over time
SWINGS = []      # (t0, t1, amp0, amp1, freq)
FLIPS = []       # (t0, t1, turns)
BOUNCES = []     # (t0, t1, amp, freq)
TIGHT = [(0.0, 0.0)]
SAG = [(0.0, 0.0)]


def hstate(t):
    sw = 0.0
    for (a, b, A0, A1, f) in SWINGS:
        if a <= t < b:
            u = (t - a) / (b - a)
            sw += (A0 + (A1 - A0) * u) * math.sin((t - a) * f)
    fl = 0.0
    for (a, b, n) in FLIPS:
        if a <= t < b:
            u = (t - a) / (b - a)
            fl = 2 * math.pi * n * (u * u * (3 - 2 * u))
    bo = 0.0
    for (a, b, amp, f) in BOUNCES:
        if a <= t < b:
            bo += amp * math.sin((t - a) * f) * (1 - (t - a) / (b - a))
    return dict(swing=sw, flip=fl, tight=KF(TIGHT)(t), sag=KF(SAG)(t), bounce=bo)


HAM = W.Hammock(z=TZ, half=2.0, ay=1.75, state=hstate)


def seat_fn(dy=0.0, extra=None):
    def f(t):
        p, ang = HAM.seat(t)
        d = dict(x=p[0], y=p[1] + 0.2 + dy, z=p[2] + 0.12, lean=-0.32 + ang * 0.6, sit=1.0, roll=0.0, walk_amp=0.0)
        if extra:
            d.update(extra(t))
        return d
    return f


# ------------------------------------------------------------------ the set
def static_set():
    out = []
    out += W.hills()
    out += W.far_trees([(-9, -12), (-5.5, -15), (6, -13), (10, -10), (-13, -8), (14, -16), (1.5, -17)])
    out += W.tree(TL, TZ, 2.7)
    out += W.tree(TR, TZ, 2.8, canopy=((70, 150, 66), (96, 182, 80), (76, 160, 70), (88, 172, 74)))
    out.append(Cap((TL, 2.2, TZ), (PERCH[0] + 0.05, PERCH[1] - 0.06, PERCH[2]), 0.07, W.BARK, 0.1))     # Zuzu's branch
    out += W.rock(ROCK[0], ROCK[1], 0.55, 0.35, 0.45)
    out += W.rock(-6.0, -2.6, 0.8, 0.5, 0.6, (140, 136, 142))
    out += W.bush(5.6, -1.8, 0.7)
    out += W.bush(-6.6, 0.4, 0.55, (84, 164, 72))
    out += W.pond(POND[0], POND[1], POND[2], POND[3], pads=((3.6, 0.6, 0.22), (5.6, 1.9, 0.26), (5.0, 0.4, 0.18), (3.9, 2.0, 0.2)))
    out += W.flowers([(-1.2, 1.8), (1.6, 1.6), (-2.7, 1.4), (2.6, 0.9), (0.4, 2.4), (-0.7, -2.6), (1.9, -2.4), (-3.2, -0.6),
                      (-5.2, 1.6), (6.8, 0.2), (-1.8, 2.6)])
    return out


CASTERS = [((TL, 3.6, TZ), 1.4), ((TR, 3.7, TZ), 1.4), ((ROCK[0], 0.15, ROCK[1]), 0.45)]
SKY_DAY = ((120, 190, 245), (214, 236, 252))
SKY_SET = ((236, 150, 120), (255, 214, 150))


def build():
    s = Story3D('Just One Nap!', duration=250.0, seed=3001)
    s.scene(0.0, sky=SKY_DAY, sun=(-0.45, 0.8, 0.45), static=static_set, casters=CASTERS, ground=dict(col=(110, 178, 72)))
    P = s.add('pudding', 'pudding', x=-1.7, z=1.5)
    H = s.add('hopper', 'hopper', x=ROCK[0], z=ROCK[1], y=0.33, yaw=0.5)
    Z = s.add('zuzu', 'zuzu', x=9.0, z=0.0, y=4.0)
    bushshake = []
    leaves_fly = []       # (t0, t1, from, to)
    splashes = []         # (t, x, z, big)
    drops = []            # (t, (x,y,z))

    # ---------------------------------------------------------------- icons for thought bubbles
    def icon_nap():
        st = HAM.state
        HAM.state = lambda t: {}
        q = dict(x=0.0, y=0.68, z=TZ + 0.12, lean=-0.32, sit=1.0, blink=1.0, smile=0.6, yaw=0.0)
        prims = HAM.prims(0.0) + cast3d.pudding(q) + W.tree(TL, TZ) + W.tree(TR, TZ)
        HAM.state = st
        return prims, Camera((0.0, 1.6, 5.2), (0.0, 1.2, TZ), 40), ((150, 200, 245), (220, 236, 250))

    def icon_leaves():
        q = dict(x=0.0, y=0.0, z=0.0, acc=('leaves',), smile=0.95, squint=0.4, blink=0.5)
        return cast3d.pudding(q), Camera((0.0, 1.75, 2.6), (0.0, 1.62, 0.0), 34), ((150, 200, 245), (220, 236, 250))

    def icon_nest():
        out = []
        for k in range(12):
            a = k * math.pi / 6
            out.append(W.leaf((math.cos(a) * 0.35, 0.12 + 0.03 * (k % 2), math.sin(a) * 0.35), a, 2.2))
        out += cast3d.zuzu(dict(x=0.0, y=0.08, z=0.0, smile=0.95, squint=0.3))
        return out, Camera((0.0, 0.9, 1.6), (0.0, 0.15, 0.0), 40), ((150, 200, 245), (220, 236, 250))

    def icon_tight():
        st = HAM.state
        HAM.state = lambda t: dict(tight=1.0)
        prims = HAM.prims(0.0) + W.tree(TL, TZ) + W.tree(TR, TZ)
        HAM.state = st
        return prims, Camera((0.0, 1.6, 4.6), (0.0, 1.4, TZ), 42), ((150, 200, 245), (220, 236, 250))

    def icon_tramp():
        prims = cast3d.pudding(dict(x=0.0, y=0.0, z=0.0, blink=1.0, smile=0.6))
        prims += cast3d.hopper(dict(x=0.0, y=1.55, z=0.45, stretch=1.0, mouth=0.7, squint=0.5, armL=(2.6, 0.2), armR=(2.6, 0.2)))
        return prims, Camera((0.6, 1.4, 4.0), (0.0, 1.2, 0.2), 40), ((150, 200, 245), (220, 236, 250))
    for k, fn in (('nap', icon_nap), ('leaves', icon_leaves), ('nest', icon_nest), ('tight', icon_tight), ('tramp', icon_tramp)):
        s.icon(k, fn)

    # ================================================================ A: HOOK (0 - 26)
    s.title(0.4, 3.6, 'Just One Nap!')
    P.place(0.0, -1.7, 1.5, yaw=0.3)
    P.expr(0.0, 'yawn', 0.3).arms(0.0, 'stretch', 0.4)
    P.squash(0.2, 1.08, 1.4)
    s.sfx(0.2, 'yawn', 1.0)
    s.shot(0.0, 'full', ['pudding'], ang=10, zoom=1.3, dy=0.55)
    P.expr(1.6, 'sleepy').arms(1.6, 'down')
    s.bubble(2.0, 5.4, 'pudding', 'nap')
    s.sfx(2.1, 'sparkle', 0.6)
    s.shot(2.2, 'medium', ['pudding'], ang=-10)
    P.walk(4.4, 6.8, (0.0, 0.25), 'waddle')
    P.expr(4.4, 'sleepy')
    s.shot(4.4, 'full', ['pudding'], ang=20, zoom=1.3)
    for k in range(3):
        s.sfx(4.6 + k * 0.8, 'step', 0.4)
    # flops backwards into the hammock... it FLIPS
    P.face(6.8, 0.0, 0.2)
    P.jump(7.0, 7.6, None, 0.25)
    t_in = 7.6
    P.drive(7.0, 7.6, lambda t: dict(x=0.0, z=0.25 + (TZ + 0.12 - 0.25) * (t - 7.0) / 0.6))
    P.drive(t_in, 8.2, seat_fn())
    P.expr(7.0, 'relieved')
    s.sfx(7.5, 'ropecreak', 0.6)
    FLIPS.append((8.0, 9.0, 1.0))
    s.sfx(8.0, 'whoosh', 0.8)
    P.expr(8.1, 'shock')

    def thrown(t, t0=8.2, t1=9.1):
        u = (t - t0) / (t1 - t0)
        return dict(x=0.0, z=(TZ + 0.2) + (0.9 - TZ - 0.2) * u, y=1.0 * (1 - u) + 1.4 * 4 * u * (1 - u) * 0.6 - 0.25 * u, lean=-1.45 * u,
                    sit=1.0 - u, roll=0.0, yaw=-1.57 * u)
    P.drive(8.2, 9.1, thrown)
    P.drive(9.1, 10.8, lambda t: dict(x=0.0, z=0.9, y=-0.25, lean=-1.45, sit=0.0, yaw=-1.57))
    P.set(9.1, 0.01, acc=('dirt',))
    s.sfx(9.1, 'thump', 1.0)
    s.sfx(9.15, 'boing', 0.4)
    SWINGS.append((9.0, 14.0, 0.5, 0.0, 4.0))
    s.shot(7.0, 'full', ['pudding'], ang=-15, zoom=1.35)
    s.shot(9.3, 'fixed', pos=(1.2, 2.6, 5.6), look=(0.3, 0.4, 0.6), fov=50)
    # gets up - dizzy - dirt on his nose
    P.drive(10.8, 11.6, lambda t: dict(x=0.0, z=0.9, y=-0.25 * (1 - (t - 10.8) / 0.8), lean=-1.45 * (1 - (t - 10.8) / 0.8) ** 2, sit=0.0,
                                                      yaw=-1.57 * (1 - (t - 10.8) / 0.8)))
    P.place(11.6, 0.0, 0.9)
    P.set(11.6, 0.01, lean=0.0)
    P.expr(11.0, 'worried', eyes_big=1.15)
    s.stars(11.6, 13.6, 'pudding')
    P.osc_add(11.6, 13.6, 'head_roll', 0.12, 6.0)
    s.sfx(11.6, 'sparkle', 0.5)
    s.shot(11.6, 'close', ['pudding'])
    # Hopper laughs on his rock
    H.expr(13.4, 'laugh').laugh(13.4, 15.4)
    H.squash(13.4, 1.1, 0.4)
    s.sfx(13.5, 'giggle', 0.9)
    s.shot(13.4, 'close', ['hopper'])
    # Pudding glares at the hammock, pokes it
    P.set(13.6, 0.01, acc=())
    P.expr(15.4, 'grumpy').look(15.4, (0.0, 0.2))
    P.face(15.4, math.pi - 0.9, 0.4)
    s.shot(15.4, 'full', ['pudding'], ang=55, zoom=1.2)
    P.walk(16.2, 16.9, (0.0, 0.05), 'tiptoe', face=False)
    P.arms(17.0, 'point', 0.2).arms(17.6, 'down')
    s.sfx(17.2, 'pop', 0.5)
    s.sfx(17.3, 'ropecreak', 0.5)
    SWINGS.append((17.2, 19.0, 0.25, 0.0, 6.0))
    P.face(18.2, 0.0, 0.3)
    P.expr(18.2, 'sneaky')
    s.shot(18.2, 'medium', ['pudding'], ang=-20)
    # climbs in very, very carefully
    P.jump(19.4, 20.2, None, 0.15)
    P.drive(19.4, 20.2, lambda t: dict(x=0.0, z=0.05 + (TZ + 0.12 - 0.05) * (t - 19.4) / 0.8))
    P.drive(20.2, 26.0, seat_fn())
    s.sfx(20.0, 'ropecreak', 0.5)
    SAG.append((20.0, 0.0))
    SAG.append((20.4, 0.08))
    P.expr(20.6, 'relieved')
    s.shot(20.4, 'medium', ['pudding'], ang=8)
    P.expr(22.2, 'asleep')
    s.zzz(22.6, 26.0, 'pudding')
    s.sfx(23.0, 'snore', 0.6)
    s.sfx(24.8, 'snore', 0.6)
    s.shot(22.6, 'close', ['pudding'], move=0.15)

    # ================================================================ B: TRY 1 - the frog (26 - 70)
    H.expr(25.8, 'grin')
    H.set(26.0, 0.25, puff=1.0).set(26.6, 0.2, puff=0.0)
    s.sfx(26.1, 'ribbit', 1.0)
    s.shot(25.8, 'close', ['hopper'])
    P.drive(26.0, 34.0, seat_fn())
    BOUNCES.append((26.7, 27.6, 0.12, 18))
    P.expr(26.7, 'shock')
    P.squash(26.7, 1.15, 0.4)
    s.shot(26.8, 'close', ['pudding'])
    P.expr(28.4, 'angry').arms(28.8, 'shh')
    s.sfx(29.0, 'shh', 0.35)
    s.shot(28.4, 'medium', ['pudding'], ang=-25)
    P.arms(30.6, 'down')
    H.expr(30.8, 'grin').arms(31.0, ((0.35, 0.0), (1.9, 1.0)))
    H.arms(31.6, ((0.35, 0.0), (1.9, -0.2)))
    s.sfx(31.4, 'pop', 0.4)
    H.arms(32.4, 'down')
    H.expr(32.4, 'happy')
    s.shot(30.8, 'close', ['hopper'])
    P.expr(33.2, 'asleep')
    s.zzz(33.6, 38.0, 'pudding')
    s.sfx(34.2, 'snore', 0.6)
    s.shot(33.2, 'full', ['pudding', 'hopper'], ang=-5)
    P.drive(34.0, 43.0, seat_fn())
    H.expr(35.6, 'strain').osc_add(35.6, 37.8, 'puff', 0.5, 7.0)
    s.shot(35.6, 'close', ['hopper'])
    H.set(37.8, 0.15, puff=1.2).set(38.3, 0.2, puff=0.0)
    H.expr(37.8, 'grin')
    s.sfx(37.9, 'ribbit', 1.0)
    BOUNCES.append((38.0, 39.2, 0.2, 16))
    SWINGS.append((38.0, 41.0, 0.4, 0.0, 5.0))
    P.expr(38.0, 'shock')
    s.shot(38.0, 'full', ['pudding'], ang=10, zoom=1.25)
    P.expr(39.6, 'determined')
    s.bubble(39.8, 43.0, 'pudding', 'leaves')
    s.sfx(39.8, 'ding', 0.7)
    s.shot(39.6, 'medium', ['pudding'], ang=-12)
    # climbs out, gets two big leaves from the bush
    P.jump(43.0, 43.7, None, 0.3)
    P.drive(43.0, 43.7, lambda t: dict(x=0.0, z=TZ + 0.12 + (0.1 - TZ - 0.12) * (t - 43.0) / 0.7, sit=1 - (t - 43.0) / 0.7))
    P.place(43.7, 0.0, 0.1)
    P.walk(43.8, 46.4, (BUSH[0] + 1.1, BUSH[1] + 0.6), 'walk')
    s.shot(43.6, 'full', ['pudding'], ang=-20, zoom=1.2)
    P.face(46.4, -1.3, 0.3).arms(46.6, 'hold_front', 0.3)
    bushshake.append((46.8, 47.6))
    s.sfx(46.9, 'rustle', 0.8)
    P.set(47.4, 0.01, acc=('leaves',))
    P.arms(47.6, 'down')
    P.face(47.8, 0.2, 0.3)
    P.expr(47.8, 'proud')
    s.shot(47.6, 'close', ['pudding'])
    s.sfx(48.0, 'tada', 0.5)
    P.walk(48.8, 51.2, (0.0, 0.1), 'walk')
    s.shot(48.8, 'full', ['pudding'], ang=15, zoom=1.2)
    P.face(51.2, 0.0, 0.2)
    P.jump(51.4, 52.0, None, 0.2)
    P.drive(51.4, 52.0, lambda t: dict(x=0.0, z=0.1 + (TZ + 0.12 - 0.1) * (t - 51.4) / 0.6))
    P.drive(52.0, 70.4, seat_fn())
    s.sfx(51.9, 'ropecreak', 0.5)
    P.expr(52.6, 'asleep')
    s.zzz(52.8, 64.6, 'pudding')
    s.sfx(53.2, 'snore', 0.6)
    s.shot(52.4, 'medium', ['pudding'], ang=-8)
    H.set(54.6, 0.2, puff=1.1).set(55.1, 0.2, puff=0.0)
    s.sfx(54.7, 'ribbit', 1.0)
    s.shot(54.4, 'close', ['hopper'])
    s.sfx(56.2, 'snore', 0.7)
    s.shot(55.8, 'close', ['pudding'])
    H.expr(57.4, 'worried').set(57.4, 0.3, head_turn=0.4)
    H.set(58.6, 0.3, head_turn=0.0)
    s.shot(57.4, 'close', ['hopper'])
    # Zuzu flies in - sees the leaves - wants them for her nest - steals them
    Z.place(58.4, 7.0, 0.2, y=3.6)
    Z.osc_add(58.4, 62.2, 'flap', 1.0, 18.0)
    Z.walk(58.4, 60.4, (0.25, TZ + 0.5), face=True)
    Z.rise(58.4, 60.4, 2.15)
    Z.expr(58.4, 'happy')
    s.sfx(58.6, 'bird', 0.8)
    s.shot(58.8, 'fixed', pos=(2.8, 1.7, 5.2), look=(2.6, 2.4, 0.0), fov=52)
    Z.face(60.4, 0.0, 0.3)
    s.bubble(60.6, 63.0, 'zuzu', 'nest')
    Z.expr(60.6, 'love')
    s.shot(60.6, 'medium', ['zuzu', 'pudding'], ang=10)
    Z.expr(63.0, 'sneaky')
    P.set(63.2, 0.01, acc=())
    leaves_fly.append((63.2, 65.4, 'zuzu'))
    s.sfx(63.2, 'pop', 0.6)
    s.sfx(63.3, 'whoosh', 0.8)
    Z.osc_add(63.2, 65.6, 'flap', 1.0, 20.0)
    Z.walk(63.2, 65.4, (PERCH[0], PERCH[2]))
    Z.rise(63.2, 65.4, PERCH[1])
    s.shot(63.2, 'full', ['zuzu', 'pudding'], ang=-15, zoom=1.15)
    H.set(65.4, 0.2, puff=1.1).set(65.9, 0.2, puff=0.0)
    s.sfx(65.5, 'ribbit', 1.0)
    P.expr(65.6, 'shock')
    P.squash(65.6, 1.15, 0.4)
    s.shot(65.4, 'close', ['pudding'])
    P.expr(67.0, 'angry')
    s.sfx(67.2, 'grunt' if False else 'stretch', 0.4)
    P.expr(68.6, 'sad')
    s.sfx(68.8, 'aww', 0.5)
    Z.osc_add(66.0, 70.0, 'head_nod', 0.3, 9.0)
    s.shot(68.4, 'medium', ['zuzu'], ang=20)
    s.sfx(68.6, 'tick', 0.4)

    # ================================================================ C: TRY 2 - the push (70 - 110)
    H.jump(70.0, 70.8, (-2.6, 0.5), 0.5, y1=0.0)
    H.jump(70.8, 71.6, (-1.6, 0.3), 0.5)
    H.jump(71.6, 72.4, (-0.9, 0.1), 0.4)
    for k in range(3):
        s.sfx(70.2 + 0.8 * k, 'boing', 0.45)
    H.face(72.4, 0.4)
    s.shot(70.0, 'full', ['hopper', 'pudding'], ang=-10)
    P.drive(70.4, 86.4, seat_fn())
    H.expr(72.6, 'grin').arms(72.8, 'push').arms(73.6, 'down')
    s.shot(72.6, 'close', ['hopper'])
    P.expr(74.0, 'worried').set(74.0, 0.3, head_turn=-0.3)
    P.expr(74.8, 'happy').arms(75.0, 'thumbs').arms(76.0, 'down')
    s.sfx(75.0, 'ding', 0.5)
    s.shot(74.0, 'close', ['pudding'])
    P.set(76.0, 0.3, head_turn=0.0)
    H.face(76.2, 1.2)
    H.arms(76.4, 'push')
    SWINGS.append((76.4, 80.0, 0.12, 0.25, 3.0))
    SWINGS.append((80.0, 86.4, 0.3, 1.5, 4.2))
    for k in range(9):
        s.sfx(76.6 + k * 1.05, 'ropecreak', 0.35 + 0.05 * k)
    P.expr(76.6, 'relieved')
    s.shot(76.4, 'full', ['pudding', 'hopper'], ang=-20)
    H.expr(79.0, 'laugh').laugh(79.0, 84.0)
    s.shot(79.0, 'close', ['hopper'])
    P.expr(80.6, 'worried')
    s.shot(80.6, 'close', ['pudding'])
    s.shot(82.2, 'full', ['pudding'], ang=30, zoom=1.4)
    P.expr(83.6, 'scared').arms(83.6, 'up')
    s.sfx(83.8, 'eek', 0.6)
    s.shot(83.6, 'close', ['pudding'])
    s.shot(85.0, 'full', ['pudding', 'hopper'], ang=0, zoom=1.2)
    # the hammock loops - he flies into the pond
    FLIPS.append((86.0, 86.8, 1.0))
    t0 = 86.4

    def to_pond(t, t0=86.4, t1=88.4):
        u = (t - t0) / (t1 - t0)
        p0, _ = HAM.seat(t0)
        return dict(x=p0[0] + (POND[0] - p0[0]) * u, z=p0[2] + (POND[1] - p0[2]) * math.sqrt(u) + 0.9 * math.sin(math.pi * u),
                    y=p0[1] + 2.2 * 4 * u * (1 - u) - (p0[1] + 0.9) * u,
                    roll=-2 * math.pi * u, sit=0.6, lean=0.0)
    P.drive(t0, 88.4, to_pond)
    P.expr(t0, 'scared')
    s.sfx(t0, 'whoosh_up', 0.9)
    H.expr(86.6, 'shock').arms(86.6, 'down')
    s.shot(86.4, 'fixed', pos=(2.0, 2.2, 9.6), look=(2.4, 2.4, 0.4), fov=56)
    splashes.append((88.4, POND[0], POND[1], 1.3))
    s.sfx(88.4, 'sploosh', 1.0)
    s.sfx(88.5, 'splash', 0.8)
    P.hide(88.45, 90.2)
    P.place(88.45, POND[0], POND[1], y=-0.9)
    P.set(88.45, 0.01, acc=('lily',), roll=0.0, sit=0.0, lean=0.0, yaw=-0.4)
    s.shot(88.2, 'fixed', pos=(POND[0] - 0.4, 1.5, POND[1] + 5.0), look=(POND[0], 0.4, POND[1]), fov=40)
    P.rise(90.2, 90.8, -0.7)
    P.expr(90.4, 'grumpy')
    s.sfx(90.4, 'blub', 0.7)
    s.shot(90.4, 'close', ['pudding'])
    P.set(91.6, 0.1, mouth=0.4, puff=1.0).set(92.0, 0.3, mouth=0.0, puff=0.0)
    drops.append((91.8, 'pudding'))
    s.sfx(91.8, 'squirt', 0.8)
    H.face(92.6, 0.2)
    H.arms(92.8, 'cover_eyes').expr(92.8, 'worried')
    H.arms(93.8, 'down').expr(93.8, 'laugh').laugh(93.8, 96.4)
    s.sfx(94.0, 'giggle', 0.9)
    s.shot(92.8, 'close', ['hopper'])
    Z.expr(95.2, 'laugh').laugh(95.2, 97.2)
    s.sfx(95.3, 'bird', 0.7)
    s.shot(95.2, 'close', ['zuzu'])
    # wades out, shivers, idea: tie it tight
    P.walk(97.4, 100.4, (2.6, 0.9), 'walk')
    P.rise(97.4, 100.4, 0.0)
    s.shot(97.4, 'full', ['pudding'], ang=-65, zoom=1.15)
    P.shake(100.6, 102.0, 0.06, 30)
    P.set(100.6, 0.01, acc=())
    drops.append((100.8, 'pudding'))
    s.sfx(100.7, 'splash', 0.4)
    P.expr(102.0, 'determined')
    s.bubble(102.2, 105.4, 'pudding', 'tight')
    s.sfx(102.2, 'ding', 0.7)
    s.shot(102.0, 'medium', ['pudding'], ang=-15)
    P.walk(105.4, 106.6, (1.75, TZ + 0.45), 'stomp')
    P.face(106.6, math.pi * 0.5, 0.3)
    P.arms(106.8, 'push').expr(106.8, 'strain')
    P.shake(106.8, 109.6, 0.03, 24)
    TIGHT.append((106.8, 0.0))
    TIGHT.append((109.4, 1.0))
    for k in range(3):
        s.sfx(107.0 + k * 0.9, 'ropecreak', 0.7)
    s.sfx(107.2, 'stretch', 0.7)
    s.shot(106.6, 'full', ['pudding'], ang=40, zoom=1.3)

    # ================================================================ D: TRY 3 - trampoline (110 - 150)
    P.arms(109.8, 'hips').expr(109.8, 'proud').face(109.8, -0.3)
    s.sfx(110.0, 'tada', 0.5)
    s.shot(109.8, 'close', ['pudding'])
    P.walk(111.2, 112.0, (0.0, 0.1), 'walk')
    P.arms(111.2, 'down')
    P.face(112.0, 0.0, 0.2)

    def tramp(t):
        p, ang = HAM.seat(t)
        base = p[1] + 0.2
        bounces = [(112.2, 113.2, 1.0), (113.2, 114.4, 1.6), (114.4, 115.8, 2.3)]
        y = base
        for (a, b, h) in bounces:
            if a <= t < b:
                u = (t - a) / (b - a)
                y = base + h * 4 * u * (1 - u)
        return dict(x=0.0, z=TZ + 0.12, y=y, sit=1.0, lean=-0.2)
    P.jump(112.0, 112.2, None, 0.1)
    P.drive(112.0, 112.2, lambda t: dict(x=0.0, z=0.1 + (TZ + 0.12 - 0.1) * (t - 112.0) / 0.2))
    P.drive(112.2, 115.8, tramp)
    for (tb, g) in ((112.2, 0.8), (113.2, 0.9), (114.4, 1.0)):
        s.sfx(tb, 'boing', g)
        BOUNCES.append((tb, tb + 0.5, -0.35, 12))
    P.expr(112.3, 'shock')
    P.expr(113.3, 'scared')
    P.expr(114.5, 'shock')
    s.shot(112.0, 'fixed', pos=(0.3, 1.7, 6.8), look=(0.0, 2.3, TZ), fov=50)
    s.shot(113.2, 'close', ['pudding'])
    s.shot(114.4, 'fixed', pos=(-0.6, 1.6, 8.4), look=(-0.6, 2.6, TZ), fov=58)

    def to_bush(t, t0=115.8, t1=117.4):
        u = (t - t0) / (t1 - t0)
        p0 = np.array([0.0, 3.4, TZ + 0.12])
        return dict(x=p0[0] + (BUSH[0] - p0[0]) * u, z=p0[2] + (BUSH[1] - p0[2]) * u + 1.8 * math.sin(math.pi * u), y=p0[1] * (1 - u) + 1.2 * 4 * u * (1 - u) - 0.2 * u,
                    roll=2 * math.pi * u, sit=0.5)
    P.drive(115.8, 117.4, to_bush)
    s.sfx(115.9, 'whoosh', 0.9)
    s.shot(115.8, 'fixed', pos=(-1.8, 2.6, 7.6), look=(-2.4, 2.2, -0.6), fov=50)
    P.hide(117.4, 119.4)
    bushshake.append((117.4, 119.6))
    s.sfx(117.4, 'rustle', 1.0)
    s.sfx(117.45, 'thump', 0.8)
    P.place(117.4, BUSH[0] + 0.9, BUSH[1] + 0.8, yaw=0.3)
    P.set(117.4, 0.01, roll=0.0, sit=0.0, acc=('leaf',))
    P.rise(119.4, 119.9, 0.0)
    P.expr(119.4, 'worried', eyes_big=1.2)
    s.stars(119.6, 121.8, 'pudding')
    P.osc_add(119.6, 121.8, 'head_roll', 0.12, 6.0)
    s.shot(117.4, 'full', ['pudding'], ang=-25, zoom=1.3)
    s.shot(119.6, 'close', ['pudding'])
    H.expr(121.8, 'laugh').laugh(121.8, 124.0)
    Z.expr(121.8, 'laugh').laugh(121.8, 124.0)
    s.sfx(121.9, 'laugh', 0.8)
    s.sfx(122.2, 'bird', 0.6)
    s.shot(121.8, 'full', ['hopper', 'zuzu'], ang=20, zoom=1.1)
    # sits down, sad ; Hopper says sorry, loosens the rope ; Zuzu brings a pillow  (mid SUBSCRIBE)
    P.set(124.0, 0.6, sit=1.0, y=-0.3)
    P.expr(124.2, 'sad')
    s.sfx(124.4, 'aww', 0.5)
    s.shot(124.0, 'medium', ['pudding'], ang=15)
    s.subscribe(125.0)
    H.jump(124.6, 125.4, (-2.0, 0.7), 0.5)
    H.jump(125.4, 126.2, (-4.2, 0.4), 0.6)
    for k in range(2):
        s.sfx(124.8 + 0.8 * k, 'boing', 0.4)
    H.face(126.2, 1.0)
    H.expr(126.4, 'worried').arms(126.6, 'offer')
    P.face(126.4, -0.6, 0.4)
    s.shot(126.2, 'full', ['pudding', 'hopper'], ang=-10)
    P.expr(128.2, 'happy')
    H.expr(128.2, 'happy').arms(128.4, 'down')
    s.shot(128.2, 'close', ['pudding'])
    H.jump(129.4, 130.6, (-1.95, -0.4), 0.7)
    H.face(130.6, 2.4)
    H.arms(130.6, 'push').shake(130.4, 132.4, 0.03, 26)
    TIGHT.append((130.6, 1.0))
    TIGHT.append((132.4, 0.0))
    s.sfx(130.8, 'ropecreak', 0.7)
    s.sfx(131.8, 'ropecreak', 0.6)
    s.shot(130.2, 'full', ['hopper'], ang=-25, zoom=1.4)
    H.arms(132.6, 'cheer')
    s.sfx(132.8, 'tiny_cheer', 0.6)
    Z.osc_add(133.4, 137.2, 'flap', 1.0, 16.0)
    Z.walk(133.4, 135.8, (0.0, TZ + 0.3))
    Z.rise(133.4, 135.8, 1.3)
    leaves_fly.append((133.4, 136.0, 'zuzu_pillow'))
    s.sfx(133.6, 'bird', 0.6)
    s.shot(133.4, 'full', ['zuzu'], ang=10, zoom=1.4)
    Z.walk(136.2, 137.6, (PERCH[0], PERCH[2]))
    Z.rise(136.2, 137.6, PERCH[1])
    Z.osc_add(136.2, 137.8, 'flap', 1.0, 16.0)
    P.expr(136.0, 'love')
    s.shot(136.0, 'close', ['pudding'])

    # ================================================================ E: PEACE (sunset) (138 - 162)
    P.set(137.6, 0.6, sit=0.0, y=0.0)
    P.walk(138.4, 139.6, (0.0, 0.1), 'walk')
    P.face(139.6, 0.0, 0.2)
    P.jump(139.8, 140.4, None, 0.2)
    P.drive(139.8, 140.4, lambda t: dict(x=0.0, z=0.1 + (TZ + 0.12 - 0.1) * (t - 139.8) / 0.6))
    P.drive(140.4, 162.6, seat_fn(extra=lambda t: dict(head_roll=0.25)))
    s.sfx(140.3, 'ropecreak', 0.4)
    P.expr(140.6, 'relieved')
    s.shot(138.4, 'full', ['pudding'], ang=-10)
    s.fade(142.2, 0.9)
    s.scene(142.2, sky=SKY_SET, sun=(-0.75, 0.4, 0.5), static=static_set, casters=CASTERS, ground=dict(col=(118, 168, 70)))
    s.caption(142.8, 145.4, 'A little later...')
    P.expr(142.2, 'asleep')
    s.zzz(143.0, 162.4, 'pudding')
    for k in range(6):
        s.sfx(143.4 + 3.0 * k, 'snore', 0.55)
    s.shot(142.2, 'medium', ['pudding'], ang=5, move=0.2)
    # Hopper tiptoes back to his rock, shh to Zuzu ; Zuzu tucks her head in
    H.walk(145.6, 148.4, (ROCK[0] + 0.7, ROCK[1] + 0.2), 'tiptoe')
    H.expr(145.6, 'sneaky')
    s.shot(145.6, 'full', ['hopper'], ang=20, zoom=1.4)
    H.face(148.4, 0.4).arms(148.6, 'shh')
    s.sfx(148.8, 'shh', 0.25)
    s.shot(148.6, 'close', ['hopper'])
    H.arms(150.0, 'down')
    Z.expr(150.0, 'happy')
    Z.set(150.6, 0.6, head_nod=0.5)
    Z.expr(150.8, 'asleep')
    s.shot(150.0, 'close', ['zuzu'])
    s.shot(152.4, 'close', ['pudding'], move=0.2)
    # ...but that big round belly...
    H.expr(155.6, 'neutral').look(155.6, (0.6, 0.2))
    s.shot(155.6, 'close', ['hopper'])
    s.bubble(156.6, 159.8, 'hopper', 'tramp')
    H.expr(157.0, 'sneaky')
    s.sfx(156.8, 'ding', 0.6)

    # ================================================================ F: TWIST (160 - 196)
    H.walk(159.8, 161.6, (-0.6, 0.0), 'tiptoe')
    s.shot(159.8, 'full', ['hopper', 'pudding'], ang=-15)

    def belly(t):
        p, ang = HAM.seat(t)
        return np.array([p[0] + 0.05, p[1] + 0.2 + 0.72, p[2] + 0.12 + 0.62])
    H.drive(161.8, 162.6, lambda t: dict(zip(('x', 'y', 'z'), (lambda b, u: (-0.6 + (b[0] + 0.6) * u, b[1] * u + 0.6 * 4 * u * (1 - u), b[2] * u))(belly(t), (t - 161.8) / 0.8)), stretch=1.0))
    hops = [(162.6 + 1.0 * k, 163.6 + 1.0 * k, 0.4 + 0.18 * k) for k in range(7)]

    def on_belly(t):
        b = belly(t)
        y = b[1]
        st = 0.0
        for (a, c, h) in hops:
            if a <= t < c:
                u = (t - a) / (c - a)
                y = b[1] + h * 4 * u * (1 - u)
                st = math.sin(math.pi * u)
        return dict(x=b[0], y=y, z=b[2], stretch=st, yaw=0.0)
    H.drive(162.6, 169.6, on_belly)
    for (a, c, h) in hops:
        s.sfx(a, 'boing', 0.5 + 0.06 * hops.index((a, c, h)))
    P.drive(162.6, 171.6, seat_fn(extra=lambda t: dict(belly=1.0 - 0.12 * max(0.0, math.cos(((t - 162.6) % 1.0) * math.pi * 2)) ** 8,
                                                        head_roll=0.25)))
    H.expr(162.6, 'laugh').laugh(162.6, 169.6)
    H.arms(162.6, 'cheer')
    s.shot(162.6, 'full', ['pudding', 'hopper'], ang=10)
    s.shot(164.6, 'close', ['hopper'])
    s.shot(166.4, 'close', ['pudding'])
    s.sfx(166.6, 'snore', 0.6)
    s.shot(168.0, 'full', ['pudding', 'hopper'], ang=-20, zoom=1.15)
    # the BIG bounce - lands on his face
    H.drive(169.6, 171.6, lambda t: (lambda b, u: dict(x=b[0], z=b[2] + 0.05 * u, y=b[1] + 2.6 * 4 * u * (1 - u) + 0.62 * u, stretch=1.0,
                                                          lean=-0.3 * u))(belly(t), min(1.0, (t - 169.6) / 1.6)))
    s.sfx(169.6, 'boing', 1.0)
    s.sfx(169.7, 'whoosh_up', 0.7)
    s.shot(169.6, 'fixed', pos=(0.3, 1.0, 5.2), look=(0.0, 2.9, TZ + 0.6), fov=56)
    s.sfx(171.2, 'thump', 0.6)
    s.zzz(162.6, 171.2, 'pudding')
    P.expr(171.4, 'shock')
    H.expr(171.4, 'scared').arms(171.4, 'up')
    H.drive(171.6, 174.6, lambda t: (lambda b: dict(x=b[0], y=b[1] + 0.62, z=b[2] + 0.05, stretch=0.0, lean=-0.3))(belly(t)))
    s.sfx(171.5, 'dundun', 0.9)
    s.shot(171.4, 'close', ['pudding'])
    P.drive(171.6, 175.4, seat_fn())
    P.expr(173.0, 'angry')
    H.expr(173.2, 'grin', smile=0.3)
    s.sfx(173.4, 'gulp', 0.6)
    s.shot(173.0, 'close', ['hopper'])
    # chase -> the hammock flips a THIRD time -> everyone in the pond
    FLIPS.append((174.8, 175.6, 1.0))
    s.sfx(174.8, 'whoosh', 0.9)

    def fling(start, end, t0, t1, h, spin):
        def f(t):
            u = (t - t0) / (t1 - t0)
            sx, sy, sz = start(t0) if callable(start) else start
            return dict(x=sx + (end[0] - sx) * u, y=sy + h * 4 * u * (1 - u) + (end[1] - sy) * u, z=sz + (end[2] - sz) * u + 1.6 * math.sin(math.pi * u),
                        roll=spin * u, sit=0.5, lean=0.0)
        return f
    p0, _ = HAM.seat(175.4)
    P.drive(175.4, 177.6, fling((0.0, 1.2, TZ + 0.12), (POND[0] - 0.3, -0.5, POND[1]), 175.4, 177.6, 3.0, -2 * math.pi))
    H.drive(174.6, 177.8, fling((0.0, 2.0, TZ + 0.6), (POND[0] + 0.7, -0.3, POND[1] - 0.2), 174.6, 177.8, 3.6, 4 * math.pi))
    P.expr(175.4, 'scared')
    H.expr(174.6, 'scared')
    s.shot(174.6, 'fixed', pos=(2.2, 2.6, 9.4), look=(2.4, 1.6, 0.4), fov=48)
    splashes.append((177.6, POND[0] - 0.3, POND[1], 1.4))
    splashes.append((177.8, POND[0] + 0.7, POND[1] - 0.2, 0.6))
    s.sfx(177.6, 'sploosh', 1.0)
    s.sfx(177.85, 'splash', 0.7)
    P.hide(177.65, 181.4)
    H.hide(177.85, 181.4)
    s.shot(177.4, 'fixed', pos=(POND[0] - 0.6, 1.6, POND[1] + 5.6), look=(POND[0], 0.4, POND[1]), fov=42)
    # Zuzu laughs so hard she falls off the branch... into the pond too
    Z.expr(178.6, 'laugh').laugh(178.6, 180.2)
    s.sfx(178.7, 'bird', 0.8)
    s.shot(178.6, 'close', ['zuzu'])
    Z.drive(180.2, 181.4, fling(PERCH, (POND[0] + 0.1, -0.1, POND[1] + 0.2), 180.2, 181.4, 0.8, 2 * math.pi))
    Z.expr(180.2, 'shock')
    s.sfx(180.3, 'whoosh_down', 0.6)
    splashes.append((181.4, POND[0] + 0.1, POND[1] + 0.2, 0.4))
    s.sfx(181.4, 'splash', 0.6)
    Z.hide(181.45, 181.9)
    s.shot(180.2, 'fixed', pos=(0.6, 2.2, 8.6), look=(1.6, 1.4, 0.6), fov=50)
    # stacked heads pop up
    P.place(181.4, POND[0], POND[1], y=-0.75, yaw=0.0)
    P.set(181.4, 0.01, roll=0.0, sit=0.0, lean=0.0, acc=('lily',))
    H.drive(181.4, 199.0, lambda t: (lambda q: dict(x=q['x'], y=q['y'] + 1.55, z=q['z'] + 0.06, roll=0.0, lean=0.0, stretch=0.0, yaw=0.0))(P.pose(t)))
    Z.drive(181.9, 199.0, lambda t: (lambda q: dict(x=q['x'], y=q['y'] + 1.55 + 0.47, z=q['z'] + 0.06, roll=0.0, yaw=0.0))(P.pose(t)))
    P.rise(181.4, 182.0, -0.62)
    P.expr(181.6, 'grumpy')
    H.expr(181.6, 'worried')
    Z.expr(181.9, 'worried')
    s.sfx(181.6, 'blub', 0.7)
    s.shot(181.6, 'medium', ['pudding'], ang=0, dy=0.5)
    P.look(183.2, (0.0, 1.0))
    H.look(183.2, (0.0, 1.0)).look(184.0, (0.0, -1.0))
    Z.look(184.0, (0.0, -1.0))
    s.sfx(183.4, 'tick', 0.4)
    for a_ in (P, H, Z):
        a_.expr(185.0, 'laugh').laugh(185.0, 188.6)
    s.sfx(185.1, 'laugh', 0.9)
    s.sfx(185.4, 'giggle', 0.8)
    s.shot(185.0, 'full', ['pudding'], ang=-10, dy=0.4)

    # ================================================================ G: ENDING (188 - 250)
    P.expr(189.0, 'yawn')
    s.sfx(189.0, 'yawn', 0.9)
    H.expr(189.6, 'sleepy')
    Z.expr(189.6, 'sleepy')
    s.shot(189.0, 'close', ['pudding'])
    for a_ in (P, H, Z):
        a_.expr(191.2, 'asleep')
    s.zzz(191.6, 200.0, 'pudding')
    s.sfx(192.4, 'snore', 0.5)
    s.sfx(195.4, 'snore', 0.5)
    s.shot(191.2, 'full', ['pudding'], ang=10, dy=0.4, move=-0.3)
    # Hopper ribbits in his sleep -> eyes pop -> shrug -> laugh
    H.set(197.8, 0.2, puff=1.1).set(198.3, 0.2, puff=0.0)
    s.sfx(197.9, 'ribbit', 1.0)
    s.shot(197.6, 'medium', ['hopper'])
    P.expr(198.4, 'shock')
    s.shot(198.4, 'close', ['pudding'])
    P.look(200.0, (0.0, 0.0)).expr(200.0, 'happy').arms(200.2, 'out')
    s.sfx(200.2, 'tick', 0.5)
    P.laugh(201.4, 203.4)
    P.expr(201.4, 'laugh')
    s.sfx(201.5, 'laugh', 0.8)
    s.shot(200.0, 'medium', ['pudding'], ang=-10)
    # out of the pond -> shore dance (<= 28 s) + SUBSCRIBE
    P.walk(203.6, 206.6, (1.6, 1.4), 'walk')
    P.rise(203.6, 206.6, 0.0)
    P.set(206.4, 0.01, acc=())
    H.drive(199.0, 206.6, lambda t: (lambda q: dict(x=q['x'], y=q['y'] + 1.55, z=q['z'] + 0.06, roll=0.0, lean=0.0, stretch=0.0, yaw=0.0))(P.pose(t)))
    Z.drive(199.0, 206.6, lambda t: (lambda q: dict(x=q['x'], y=q['y'] + 2.02, z=q['z'] + 0.06, roll=0.0, yaw=0.0))(P.pose(t)))
    for a_ in (H, Z):
        a_.expr(203.6, 'happy')
    s.shot(203.6, 'full', ['pudding'], ang=20, zoom=1.2)
    H.place(206.6, 0.7, 1.9, y=0.0, yaw=0.0)
    H.jump(206.6, 207.2, (0.6, 1.9), 0.9)
    Z.place(206.6, 2.6, 1.8, y=1.2, yaw=0.0)
    TD = 207.4
    DL = 26.0
    P.face(TD, 0.0)
    P.osc_add(TD, TD + DL, 'bounce', 0.06, 7.0).osc_add(TD, TD + DL, 'roll', 0.12, 3.5).osc_add(TD, TD + DL, 'head_roll', 0.15, 3.5)
    P.arms(TD, 'cheer').expr(TD, 'grin')
    for k in range(int(DL / 0.75)):
        H.jump(TD + k * 0.75, TD + (k + 1) * 0.75, None, 0.35)
    H.arms(TD, 'cheer').expr(TD, 'grin')
    H.osc_add(TD, TD + DL, 'roll', 0.2, 4.2)
    Z.osc_add(TD, TD + DL, 'flap', 1.0, 16.0).osc_add(TD, TD + DL, 'y', 0.25, 4.0).osc_add(TD, TD + DL, 'roll', 0.2, 3.0)
    Z.expr(TD, 'grin')
    s.sfx(TD, 'tada', 0.6)
    s.subscribe(TD + 4.0)
    dshots = [('full', ['pudding', 'hopper', 'zuzu'], 0), ('close', ['pudding'], -10), ('medium', ['hopper'], 15),
              ('medium', ['zuzu'], -10), ('full', ['pudding', 'hopper'], 25), ('close', ['hopper'], 0), ('full', ['pudding', 'hopper', 'zuzu'], -15)]
    for k, (kind, on, ang) in enumerate(dshots):
        s.shot(TD + k * DL / len(dshots), kind, on, ang=ang)
    TE = TD + DL
    for a_ in (P, H, Z):
        a_.arms(TE, 'wave') if a_ is not Z else a_.osc_add(TE, TE + 6.0, 'flap', 1.0, 16.0)
    s.end_card(TE + 0.3, TE + 6.0, 'The End', 'Sweet dreams come to those who wait!')
    s.shot(TE, 'full', ['pudding', 'hopper', 'zuzu'], ang=0, zoom=1.15)
    s.subscribe_full(TE + 6.0, 'pudding')
    s.duration = TE + 9.0

    # ---------------------------------------------------------------- dynamic props
    def dyn(t):
        prims = HAM.prims(t)
        cast = []
        # pillow on the hammock once Zuzu brought it
        if t >= 136.0:
            p = HAM.bed_point(0.0, t)
            prims.append(Ell(p + np.array([0.0, 0.08, -0.25]), np.diag([0.42, 0.08, 0.16]), (120, 196, 90), 0.3))
        # bush shaking
        for (a, b) in bushshake:
            if a <= t < b:
                pass
        sh = 0.05 * math.sin(t * 30) if any(a <= t < b for (a, b) in bushshake) else 0.0
        prims += W.bush(BUSH[0], BUSH[1], 0.75, (78, 158, 68), sh)
        cast.append(((BUSH[0], 0.5, BUSH[1]), 0.7))
        # leaves flying away with Zuzu / the pillow leaf
        for (a, b, who) in leaves_fly:
            if a <= t < b:
                zp = Z.pose(t)
                c = np.array([zp['x'], zp['y'] - 0.05, zp['z'] + 0.05])
                if who == 'zuzu':
                    prims.append(W.leaf(c + np.array([-0.15, 0, 0]), 0.5, 2.0))
                    prims.append(W.leaf(c + np.array([0.15, 0, 0]), -0.5, 2.0))
                else:
                    prims.append(Ell(c + np.array([0, -0.12, 0]), np.diag([0.42, 0.08, 0.16]), (120, 196, 90), 0.3))
        # nest of leaves on the branch after the theft
        if t >= 65.4:
            for k in range(8):
                a = k * math.pi / 4
                prims.append(W.leaf((PERCH[0] + math.cos(a) * 0.17, PERCH[1] - 0.04, PERCH[2] + math.sin(a) * 0.17), a, 1.3))
        for (ts, x, z, big) in splashes:
            prims += W.splash(t, ts, x, z, big)
            prims += W.ripples(t, ts + 0.3, x, z, 3, 3.0)
        for (ts, who) in drops:
            q = s.actors[who].pose(ts)
            prims += W.droplets(t, ts, (q['x'], q['y'] + 1.3, q['z'] + 0.6))
        # gentle ripples around anyone in the water
        for a_ in (P,):
            q = a_.pose(t)
            if q['y'] < -0.2 and not a_.hidden(t):
                prims += W.ripples(t, math.floor(t / 2.0) * 2.0, q['x'], q['z'], 1, 2.0)
        return prims, cast
    s.dyn(dyn)

    # ---------------------------------------------------------------- music: one phase per story part (kalimba + pillow palette)
    for (tm, mood, kw) in [(0.0, 'sleepy', dict(lib=False)), (7.8, 'silly', dict(lead='kalimba', drums='pillow', lib=False)),
                           (20.2, 'sleepy', dict(key=2, lib=False)), (26.0, 'sneaky', dict(lead='kalimba', lib='Sneaky Spelunking')),
                           (58.4, 'happy', dict(lead='kalimba', drums='pillow', lib='Toys Are Us')),
                           (70.0, 'silly', dict(lead='kalimba', lib='Goofy Gubbins')),
                           (88.4, 'silly', dict(lead='kalimba', drums='pillow', key=-2, lib=False)),
                           (102.0, 'heroic', dict(lead='kalimba', drums='pillow', lib=False)),
                           (112.0, 'chase', dict(lead='kalimba', lib=False)),
                           (124.0, 'calm', dict(lead='kalimba', lib='Fireflies')),
                           (142.2, 'sleepy', dict(key=-3, lib=False)),
                           (159.8, 'sneaky', dict(lead='kalimba', drums='pillow', lib=False)),
                           (162.6, 'party', dict(lead='kalimba', lib='Pajama Party')),
                           (171.4, 'tension', dict(lead='kalimba', lib=False)),
                           (174.8, 'chase', dict(lead='kalimba', drums='pillow', key=2, lib=False)),
                           (188.6, 'sleepy', dict(key=2, lib=False)),
                           (TD, 'party', dict(lead='kalimba', drums='pillow', lib='Redding Rainbow'))]:
        s.music(tm, mood, **kw)
    s.thumbnail(27.2, 'JUST ONE NAP!', 'WATCH TILL THE END!')
    return s
