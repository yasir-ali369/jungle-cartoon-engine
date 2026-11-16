"""3D EP002 - "Who Keeps Stealing the Monkey's Bananas?"  (~4:05)

Cast: Momo the monkey (NEW, main), Tukki the toucan (NEW), Bubbles the elephant (NEW), Slo the sloth (NEW, the secret thief).
(rotation: Pudding / Hopper / Zuzu from 3D-001 rest this time)
Place: a vine grove in the jungle - one giant tree with a long branch full of vines, a leaf pile, banana plants,
a tree-stump 'table', Tukki's berry rock and Bubbles' mud pool. Day -> golden afternoon.
Goal (picture bubble 0:18): a big bunch of bananas, all his.
Signature sound: 'monkeycall' (ook-ook-AAH). Palette: NEW lead balafon + NEW drums djembe, mood 'junglejam'.
Running gag: every time Momo looks up, the 'leafy clump' freezes - with fuller cheeks each time.
Rule (owner 2026-11-16): every expression gets a sound, every fall/bump gets a sound.

HOOK  0-17  Momo swings on a vine with the last banana, peels it, the vine SNAPS, he falls into the leaf pile - the banana
            flies up into the leaves of the tree (munch!). He pops out: only the empty peel in his hand. Who ate it?
GOAL  17-33 picture bubble: a bunch of bananas -> runs, climbs a banana plant, yanks the bunch, falls on his back, proud,
            puts 6 bananas on the stump and counts them.
S1    33-52 Tukki lands, shows off - behind them a leafy arm takes one (5). Momo suspects the beak (it looks like a banana!),
            grabs it, tries to peel it, bites it - ouch; Tukki flies off. Look-up gag 1.
S2/3  52-80 Bubbles stomps to his mud pool and lifts something yellow -> Momo runs over to accuse him -> it is a squash -> mud
            spray in the face. Two more vanish (3). Tantrum. Look-up gag 2.
S4    80-112 box trap over the stump -> it falls on Momo himself -> blind walk -> BONK into the tree (2). A peel lands on his
            head, Tukki flies past - blamed again. Look-up gag 3.
S5    112-131 fake sleep (peeks) -> really falls asleep (mid SUBSCRIBE) -> the leafy arm right above him (1 left).
SORRY 131-146 Tukki shows his berries, Bubbles his squash -> Momo says sorry -> Tukki's idea: a rope snare.
REVEAL 146-178 they hide behind the leaf pile, the leaves move above the stump, Momo runs - steps in the loop - YANKED up
            upside down -> bumps into the clump -> leaves fall -> SLO THE SLOTH with stuffed cheeks + a pile of peels raining down.
            Slo's picture bubble: he is too slow, Momo always grabs ALL the bananas first. Momo understands.
SHARE 178-208 Tukki cuts the rope, Bubbles catches Momo; Slo climbs down sooo slowly; Momo gives him the last banana;
            Bubbles shakes a banana plant - bananas for everyone (one bonks Momo); they eat together - Slo is still peeling.
END   208-245 a dance that fits the story: everybody dances fast, Slo in slow motion - in the end they all copy his slow-motion
            pose. The End "Sharing is the sweetest treat!", full-screen subscribe.
"""
import math
import numpy as np
from engine3d.story3d import Story3D
from engine3d import world3d as W
from engine3d.render import Ell, Cap, Camera, rot_y, rot_z, rot_x
from engine3d import cast3d

TREE = (0.0, -2.2)
BR0, BR1 = np.array([0.0, 3.5, -2.2]), np.array([3.6, 3.7, -1.4])


def branch_pt(x):
    u = x / 3.6
    return BR0 + (BR1 - BR0) * u


SX = 2.6
SP = branch_pt(SX)                       # where Slo hangs
SX, SY, SZ = SP
STUMP = (SX, SZ + 0.05)
STUMP_H = 0.55
VT = np.array([3.2, 3.678, -1.49])       # hook vine
VL = 1.85
PILE = (3.7, 1.3)
B1 = (-2.8, -1.2)
B2 = (6.2, -3.4)
B3 = (-4.6, -2.4)
POOL = (7.2, -0.1, 1.6, 1.1)
CRATE_HOME = (-2.6, -3.6)
BUSH = (-0.5, 1.9)
RESTF = (0.0, 0.0)
SKY_DAY = ((110, 186, 240), (210, 234, 250))
SKY_GOLD = ((236, 170, 110), (255, 222, 160))
SNARE = (2.0, -0.75)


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


def lerp3(a, b, u):
    return tuple(np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * u)


# ------------------------------------------------------------------ the set
def big_tree():
    out = [Cap((TREE[0], -0.2, TREE[1]), (TREE[0] + 0.05, 4.2, TREE[1]), 0.42, W.BARK, 0.1)]
    for (dx, dz, a) in ((0.5, 0.3, 0.4), (-0.5, 0.2, -0.5), (0.1, -0.5, 2.6)):
        out.append(Cap((TREE[0], 0.4, TREE[1]), (TREE[0] + dx * 1.6, 0.05, TREE[1] + dz * 1.6), 0.16, W.BARK, 0.1))
    canopy = [((0, 5.2, 0), 1.6, (66, 146, 64)), ((-1.3, 4.6, 0.2), 1.2, (80, 162, 70)), ((1.2, 4.9, -0.3), 1.2, (74, 154, 66)),
              ((-0.4, 5.9, -0.6), 1.1, (90, 172, 76))]
    for (d, r, c) in canopy:
        out.append(Ell((TREE[0] + d[0], d[1], TREE[1] + d[2]), np.eye(3) * r, c, 0.1))
    out.append(Cap(BR0, BR1, 0.15, W.BARK, 0.1))                           # the long vine branch
    for (x, r, c) in ((1.5, 0.55, (84, 166, 72)), (3.3, 0.6, (76, 158, 68)), (2.4, 0.42, (92, 176, 78))):
        p = branch_pt(x)
        out.append(Ell((p[0], p[1] + 0.55, p[2] - 0.15), np.diag([r * 1.3, r * 0.8, r]), c, 0.1))
    return out


def static_set():
    out = []
    out += W.hills(((112, 172, 104), (104, 164, 98), (122, 178, 110), (110, 168, 102)))
    out += W.far_trees([(-10, -13), (-6, -16), (5, -14), (11, -12), (-14, -9), (15, -15), (0.5, -18), (8, -18)])
    out += big_tree()
    for (x, ln) in ((0.8, 2.1), (1.8, 2.4)):                               # still hanging vines
        p = branch_pt(x)
        pr, _ = W.vine(p, ln, 0.0, 0.0)
        out += pr
    pr, _ = W.vine(SP, 2.0, 0.0, 0.0)                                       # Slo's vine (he climbs on it)
    out += pr
    out += W.banana_tree(B2[0], B2[1], 2.5)
    out += W.banana_tree(B3[0], B3[1], 2.3, 5)
    out += W.stump(STUMP[0], STUMP[1], 0.4, STUMP_H)
    out += W.rock(-6.2, -0.9, 0.7, 0.4, 0.55, (156, 150, 140))
    out += W.bush(-6.9, -1.9, 0.75, (70, 150, 64))
    for (x, z) in ((-6.6, -1.4), (-6.2, -1.6), (-7.2, -1.2), (-5.8, -1.3), (-6.9, -2.3)):    # Tukki's berries
        out.append(Ell((x, 0.9 + 0.2 * math.sin(x * 3), z + 0.3), np.eye(3) * 0.08, (150, 40, 150), 0.6))
    out += W.mud_pool(POOL[0], POOL[1], POOL[2], POOL[3])
    out += W.rock(9.4, -1.6, 0.9, 0.55, 0.7, (160, 150, 140))
    out += W.bush(BUSH[0], BUSH[1], 0.6, (84, 166, 72))
    out += W.bush(-3.6, 1.2, 0.5, (90, 170, 76))
    out += W.flowers([(-1.6, 2.4), (3.4, 2.4), (-2.6, 0.8), (4.4, 0.2), (-0.2, 2.9), (5.4, -0.9), (-4.6, -0.4), (2.6, 3.1),
                      (6.4, 2.4), (-5.4, 1.6), (8.8, 1.0)])
    return out


CASTERS = [((TREE[0], 5.2, TREE[1]), 1.9), ((B2[0], 2.5, B2[1]), 0.9), ((B3[0], 2.3, B3[1]), 0.9), ((STUMP[0], 0.3, STUMP[1]), 0.35),
           ((BUSH[0], 0.35, BUSH[1]), 0.55), ((-6.9, 0.45, -1.9), 0.6)]
GROUND = dict(col=(108, 174, 74), patches=[(PILE[0], PILE[1], 1.25, (150, 140, 80)), (STUMP[0], STUMP[1], 1.0, (128, 160, 80))])


def build():
    s = Story3D("Who Keeps Stealing the Monkey's Bananas?", duration=245.0, seed=3002)
    s.scene(0.0, sky=SKY_DAY, sun=(-0.45, 0.8, 0.45), static=static_set, casters=CASTERS, ground=GROUND)
    M = s.add('momo', 'momo', x=0.9, z=-0.5)
    S = s.add('slo', 'slo', x=SX, y=SY, z=SZ, hang=1.0, yaw=0.25, acc=('leaves',))
    T = s.add('tukki', 'tukki', x=-12.0, y=4.0, z=0.0)
    B = s.add('bubbles', 'bubbles', x=14.0, z=0.8, yaw=-1.4)
    VOICE = {'momo': dict(shock='gasp', angry='grumble', grumpy='grumble', happy='monkeycall', grin='monkeycall', proud='tada',
                          laugh='giggle', sad='aww', worried='ooh', scared='eek', sneaky='tick', determined='hmm', love='aww',
                          relieved='aww', strain='stretch'),
             'tukki': dict(shock='squawk', angry='toucan', grumpy='toucan', happy='toucan', grin='toucan', laugh='toucan',
                           proud='toucan', worried='coo', scared='squawk', sneaky='tick', sad='aww', love='coo', determined='toucan'),
             'bubbles': dict(shock='trumpet', happy='trumpet', grin='trumpet', laugh='laugh', worried='ooh', angry='grumble',
                             proud='trumpet', sad='aww', sneaky='tick', love='aww', determined='hmm', scared='trumpet'),
             'slo': dict(happy='hmm', grin='hmm', shock='gasp', sad='aww', worried='hmm', love='hmm', laugh='giggle', sneaky='tick',
                         scared='gasp', proud='hmm')}

    def X(a, t, name, gain=0.8, snd=None, dur=0.2, **kw):
        """expression + its sound, always together (owner's rule)"""
        a.expr(t, name, dur, **kw)
        sn = snd if snd is not None else VOICE[a.kind].get(name)
        if sn:
            s.sfx(t + 0.05, sn, gain)
        return a

    # ================================================================ the clump (Slo) - steals + look-up gag
    count_ev = []            # (t, delta) bananas on the stump

    def steal(t0, low=2.3, eat=True):
        S.drive(t0, t0 + 2.0, lambda t, t0=t0: dict(y=SY + (low - SY) * (lambda u: u * u * (3 - 2 * u))((t - t0) / 2.0)))
        S.arms(t0 + 1.2, 'up', 0.6)
        S.drive(t0 + 2.0, t0 + 2.7, lambda t: dict(y=low))
        S.set(t0 + 2.3, 0.01, acc=('leaves', 'bananaR'))
        count_ev.append((t0 + 2.3, -1))
        s.sfx(t0 + 2.3, 'pop', 0.35)
        S.drive(t0 + 2.7, t0 + 4.7, lambda t, t0=t0: dict(y=low + (SY - low) * (lambda u: u * u * (3 - 2 * u))((t - t0 - 2.7) / 2.0)))
        S.arms(t0 + 2.8, 'down', 0.8)
        if eat:
            S.set(t0 + 4.8, 0.01, acc=('leaves',))
            S.set(t0 + 4.8, 0.3, puff=min(1.0, S.val('puff', t0) + 0.3))
            s.sfx(t0 + 4.9, 'munch', 0.3)

    # ---------------------------------------------------------------- icons for thought bubbles
    SKYI = ((150, 200, 245), (220, 236, 250))

    def icon_bunch():
        return W.bunch((0, 0.2, 0), 6, 1.6), Camera((0.0, 0.9, 2.0), (0.0, 0.55, 0.0), 40), SKYI

    def icon_crate():
        prims = W.crate((0.15, 0.25, 0.0), 1.0, 0.4) + [Cap((0.7, 0, 0.0), (0.7, 0.45, 0.0), 0.03, (120, 84, 50))]
        prims += W.bunch((0.0, 0.0, 0.0), 4, 1.2)
        return prims, Camera((0.3, 1.4, 3.2), (0.2, 0.6, 0.0), 42), SKYI

    def icon_snare():
        prims = []
        for k in range(14):
            a = k * 2 * math.pi / 14
            a2 = (k + 1) * 2 * math.pi / 14
            prims.append(Cap((math.cos(a) * 0.5, 0.03, math.sin(a) * 0.4), (math.cos(a2) * 0.5, 0.03, math.sin(a2) * 0.4), 0.025, (220, 190, 130)))
        prims.append(Cap((0.5, 0.03, 0.0), (0.5, 1.6, -0.2), 0.025, (220, 190, 130)))
        prims += W.banana((0, 0.06, 0), rot_z(0.0), 1.6)
        prims += cast3d.momo(dict(x=-0.4, y=0.0, z=-0.8, yaw=0.5, expr=None, smile=0.9, squint=0.4))
        return prims, Camera((0.0, 1.6, 3.0), (0.0, 0.5, 0.0), 44), SKYI

    def icon_slow():
        prims = cast3d.momo(dict(x=-0.35, y=0.0, z=0.0, yaw=0.4, armL=(1.2, 1.0), armR=(1.2, 1.0), smile=0.9, mouth=0.5, squint=0.3))
        prims += W.bunch((-0.1, 0.65, 0.45), 6, 1.0)
        prims += cast3d.slo(dict(x=0.55, y=0.0, z=-0.2, yaw=-0.5, armR=(1.4, 0.8), smile=-0.5, brow=-0.9))
        return prims, Camera((0.1, 1.2, 3.3), (0.1, 0.75, 0.0), 42), SKYI

    for k, fn in (('bunch', icon_bunch), ('crate', icon_crate), ('snare', icon_snare), ('slow', icon_slow)):
        s.icon(k, fn)

    # ================================================================ A: HOOK (0 - 17)
    s.title(0.4, 3.9, 'The Banana Thief')

    def swing_ang(t):
        if t < 6.75:
            return 0.85 * math.sin(2 * math.pi * t / 3.0) if t > 0.0 else 0.0
        return 0.85

    def on_vine(t):
        a = swing_ang(t)
        hand = VT + VL * np.array([0.0, -math.cos(a), math.sin(a)])
        return dict(x=hand[0] + 0.39, y=hand[1] - 1.24, z=hand[2] - 0.06, lean=-0.6 * a * math.cos(2 * math.pi * t / 3.0) * 0.4,
                    walk_amp=0.0, armL=(2.85, 0.1), sit=0.0)
    M.drive(0.0, 6.75, on_vine)
    M.arms(0.0, ((2.85, 0.1), (1.6, 0.6)), 0.01)
    M.set(0.0, 0.01, acc=('bananaR',))
    M.osc_add(0.0, 6.75, 'tail', 0.5, 4.2)
    X(M, 0.0, 'grin', 0.9)
    s.sfx(0.1, 'whoosh', 0.6)
    s.sfx(1.6, 'whoosh', 0.5)
    s.sfx(3.1, 'whoosh', 0.5)
    s.shot(0.0, 'fixed', pos=(-0.4, 1.9, 3.8), look=(3.4, 1.5, -1.0), fov=48)
    s.shot(2.6, 'medium', ['momo'], ang=20)
    M.set(3.4, 0.3, armR=(1.3, 1.0))
    s.sfx(3.6, 'zip', 0.5)                            # peels it
    X(M, 4.2, 'happy', 0.7, mouth=0.9, smile=0.9)
    s.shot(4.2, 'close', ['momo'], ang=-10)
    s.sfx(5.3, 'vinesnap', 1.0)
    X(M, 5.5, 'shock', 1.0)
    M.squash(5.5, 1.12, 0.4)
    s.shot(5.4, 'medium', ['momo'], ang=-25, dy=0.5)
    # the vine snaps at the front apex -> falls forward into the leaf pile; the banana fruit flies UP into the clump

    def fall(t, t0=6.75, t1=7.9):
        u = (t - t0) / (t1 - t0)
        p0 = on_vine(t0)
        return dict(x=p0['x'] + (PILE[0] - p0['x']) * u, z=p0['z'] + (PILE[1] - p0['z']) * u,
                    y=p0['y'] * (1 - u) + 0.6 * 4 * u * (1 - u) - 0.4 * u, roll=-1.0 * u, lean=0.8 * u, armL=(2.6, 0.4), armR=(2.6, 0.4))
    M.drive(6.75, 7.9, fall)
    M.set(6.8, 0.01, acc=('peelR',))
    X(M, 6.8, 'scared', 0.9, snd='whoosh_down')
    s.sfx(6.85, 'eek', 0.7)
    fruit_fly = (6.85, 8.3)
    s.sfx(6.9, 'whoosh_up', 0.6)
    s.shot(6.75, 'fixed', pos=(3.8, 1.6, 6.8), look=(1.6, 1.8, -0.6), fov=50)
    s.sfx(8.4, 'munch', 0.6)
    S.set(8.3, 0.3, puff=0.35)
    s.sfx(7.9, 'leafburst', 1.0)
    s.sfx(7.95, 'thump', 0.7)
    M.hide(7.9, 8.9)
    M.place(7.9, PILE[0], PILE[1], y=-0.75, yaw=0.0)
    M.set(7.9, 0.01, roll=0.0, lean=0.0, acc=('leaves', 'peelR'), armL=(0.35, 0.0), armR=(0.35, 0.0))
    M.rise(8.9, 9.4, 0.0)
    s.sfx(9.0, 'rustle', 0.8)
    X(M, 9.2, 'worried', 0.5, eyes_big=1.15)
    s.stars(9.4, 11.0, 'momo')
    s.sfx(9.4, 'sparkle', 0.5)
    M.osc_add(9.4, 11.0, 'head_roll', 0.14, 6.0)
    s.shot(7.9, 'fixed', pos=(PILE[0] + 0.8, 1.6, PILE[1] + 4.2), look=(PILE[0], 0.8, PILE[1]), fov=46)
    s.shot(9.4, 'close', ['momo'], ang=-10)
    # looks at his hand: just the empty PEEL
    M.arms(11.0, ((0.35, 0.0), (1.5, 1.2)), 0.3).look(11.0, (0.35, -0.25))
    s.shot(11.0, 'medium', ['momo'], ang=-25)
    X(M, 11.8, 'shock', 1.0)
    M.squash(11.8, 1.12, 0.4)
    s.sfx(11.9, 'dundun', 0.6)
    s.shot(11.8, 'close', ['momo'])
    M.look(13.2, (0.0, 0.0))
    M.osc_add(13.2, 14.6, 'head_turn', 0.7, 4.5)
    X(M, 13.2, 'determined', 0.6)
    s.shot(13.2, 'medium', ['momo'], ang=15)
    M.look(14.6, (0.0, 1.0)).set(14.6, 0.3, head_nod=-0.35)
    s.shot(14.6, 'fixed', pos=(SX - 0.4, 0.9, SZ + 3.2), look=(SX, 2.9, SZ), fov=44)
    s.sfx(15.2, 'tick', 0.5)
    M.set(16.0, 0.3, head_nod=0.0).look(16.0, (0.0, 0.0))
    X(M, 16.0, 'grumpy', 0.8)
    M.arms(16.6, ((0.35, 0.0), (2.7, -0.4)), 0.2).arms(17.0, 'down')
    M.set(16.9, 0.01, acc=('leaves',))
    peel_throw = 16.9
    s.sfx(16.95, 'whoosh', 0.5)
    s.shot(16.0, 'close', ['momo'], ang=10)

    # ================================================================ B: the goal - a whole bunch (17 - 33)
    s.bubble(17.6, 20.4, 'momo', 'bunch')
    X(M, 17.8, 'love', 0.6)
    s.sfx(17.7, 'ding', 0.7)
    s.shot(17.6, 'medium', ['momo'], ang=-15)
    M.walk(20.4, 22.2, (B1[0] + 0.05, B1[1] + 0.32), 'run')
    M.set(20.4, 0.01, acc=())
    s.sfx(20.5, 'monkeycall', 0.7)
    for k in range(5):
        s.sfx(20.5 + k * 0.36, 'step', 0.35)
    s.shot(20.4, 'full', ['momo'], ang=-40, zoom=1.25)
    M.face(22.2, math.pi, 0.2)
    M.arms(22.3, 'up', 0.2)
    M.rise(22.4, 23.8, 0.85)
    M.osc_add(22.4, 23.8, 'roll', 0.08, 14.0)
    for k in range(4):
        s.sfx(22.5 + 0.33 * k, 'scratch', 0.45)
    s.shot(22.2, 'fixed', pos=(B1[0] + 2.2, 1.4, B1[1] + 3.0), look=(B1[0], 1.4, B1[1]), fov=44)
    M.face(23.9, math.pi - 0.6, 0.2)
    X(M, 24.0, 'strain', 0.8)
    M.shake(24.0, 25.4, 0.03, 26)
    M.set(24.0, 0.2, puff=1.0)
    s.shot(24.0, 'fixed', pos=(B1[0] + 1.9, 1.6, B1[1] + 2.3), look=(B1[0] + 0.05, 1.75, B1[1] + 0.3), fov=40)
    s.sfx(25.4, 'pop', 0.9)
    M.set(25.4, 0.2, puff=0.0)
    M.drive(25.4, 26.3, lambda t: (lambda u: dict(y=0.85 * (1 - u) + 0.3 * 4 * u * (1 - u), z=B1[1] + 0.32 + 0.6 * u, lean=-1.3 * u))((t - 25.4) / 0.9))
    X(M, 25.5, 'shock', 0.8)
    s.sfx(26.3, 'thump', 0.9)
    s.sfx(26.35, 'boing', 0.4)
    M.drive(26.3, 27.0, lambda t: dict(y=0.0, z=B1[1] + 0.92, lean=-1.3 * (1 - (t - 26.3) / 0.7)))
    M.place(27.0, B1[0] + 0.05, B1[1] + 0.92, yaw=0.3)
    M.arms(25.4, 'hold_front', 0.2)
    carry_bunch = (25.4, 30.4)
    s.shot(25.4, 'full', ['momo'], ang=30, zoom=1.3)
    X(M, 27.0, 'proud', 0.6)
    s.sfx(27.3, 'monkeycall', 0.9)
    s.shot(27.0, 'close', ['momo'], ang=-15)
    M.walk(28.2, 30.2, (SX - 0.05, SZ + 0.62), 'walk')
    for k in range(4):
        s.sfx(28.3 + k * 0.5, 'step', 0.35)
    s.shot(28.2, 'full', ['momo'], ang=-20, zoom=1.2)
    M.face(30.2, math.pi, 0.2)
    count_ev.append((30.4, 6))
    s.sfx(30.4, 'thump', 0.4)
    M.arms(30.6, 'down')
    M.face(30.9, 0.6, 0.3)
    M.walk(30.9, 31.4, (SX - 0.55, SZ + 0.75), 'walk', face=False)
    M.arms(31.3, 'point', 0.2)
    for k in range(6):
        s.sfx(31.4 + 0.25 * k, 'tick', 0.5)
    X(M, 31.4, 'happy', 0.4, snd='')
    s.shot(30.8, 'medium', ['momo'], ang=35, dx=0.4)
    M.arms(33.0, 'down')

    # ================================================================ C: Tukki + steal 1 (33 - 52)
    T.place(33.0, -7.0, 0.6, y=3.5, yaw=1.4)
    T.osc_add(33.0, 35.8, 'flap', 1.0, 18.0)
    T.walk(33.0, 35.6, (0.2, -0.2), face=True)
    T.rise(33.0, 35.6, 0.0)
    s.sfx(33.3, 'toucan', 0.9)
    s.sfx(33.6, 'flap', 0.6)
    s.shot(33.0, 'full', ['tukki'], ang=30, zoom=1.4)
    M.face(34.2, -1.4, 0.3)
    T.face(35.6, 1.2, 0.2)
    X(M, 35.8, 'happy', 0.8).arms(35.8, 'wave')
    X(T, 36.0, 'proud', 0.8)
    s.shot(35.8, 'full', ['momo', 'tukki'], ang=-10)
    # Tukki shows off: a twirl and a flap dance - Momo watches and laughs
    T.osc_add(37.2, 40.2, 'yaw', 1.6, 6.0).osc_add(37.2, 40.2, 'flap', 1.0, 14.0)
    for k in range(3):
        T.jump(37.2 + k, 38.2 + k, None, 0.35)
        s.sfx(37.3 + k, 'flap', 0.5)
    M.arms(37.0, 'down')
    X(M, 38.0, 'laugh', 0.8).laugh(38.0, 40.0)
    s.shot(37.2, 'close', ['tukki'], ang=10)
    steal(34.6)
    s.shot(38.6, 'fixed', pos=(-0.6, 1.8, 6.2), look=(1.6, 1.5, -1.2), fov=52)         # the leafy arm behind them!
    s.sfx(38.7, 'tick', 0.4)
    T.face(40.4, 1.2)
    M.face(40.4, 0.4, 0.3).arms(40.4, 'point', 0.2)
    s.shot(40.4, 'medium', ['momo'], ang=25)
    X(M, 41.4, 'shock', 1.0)
    M.squash(41.4, 1.12, 0.4)
    s.sfx(41.5, 'dundun', 0.6)
    s.caption(41.4, 43.4, '6 ... 5 ?!')
    s.shot(41.4, 'close', ['momo'])
    M.arms(42.6, 'down').face(42.6, -1.3, 0.4)
    X(M, 42.8, 'sneaky', 0.6, snd='hmm')
    s.shot(42.6, 'close', ['tukki'], ang=-20)
    s.sfx(43.2, 'sparkle', 0.5)                     # that beak... it looks like a BANANA
    s.shot(43.6, 'close', ['momo'], ang=-30)
    M.walk(44.4, 45.4, (1.3, -0.25), 'tiptoe')
    s.shot(44.4, 'full', ['momo', 'tukki'], ang=5)
    M.face(45.4, -1.57, 0.15)
    M.arms(45.5, 'push', 0.15)
    s.sfx(45.6, 'pop', 0.5)
    X(T, 45.7, 'shock', 0.9)
    T.osc_add(45.8, 48.4, 'flap', 1.0, 24.0)
    X(M, 46.0, 'strain', 0.7)
    M.shake(46.0, 47.6, 0.03, 22)
    T.shake(46.0, 47.6, 0.04, 20)
    s.sfx(46.2, 'stretch', 0.6)
    s.shot(45.6, 'medium', ['momo', 'tukki'], ang=10)
    M.set(47.6, 0.15, mouth=0.9).set(47.9, 0.1, mouth=0.0)
    s.sfx(47.9, 'bonk', 0.9)
    X(M, 48.0, 'scared', 0.6, snd='ouch')
    M.arms(48.0, 'facepalm', 0.2)
    s.shot(47.6, 'close', ['momo'], ang=-40)
    X(T, 48.6, 'angry', 0.9)
    T.osc_add(48.6, 51.4, 'flap', 1.0, 18.0)
    T.walk(49.2, 51.4, (-6.3, -0.9), face=True)
    T.rise(49.2, 50.4, 1.4)
    T.rise(50.4, 51.4, 0.4)
    s.sfx(49.2, 'flap', 0.6)
    s.shot(48.6, 'full', ['tukki'], ang=-20, zoom=1.3)
    M.arms(50.4, 'down').face(50.4, 0.3, 0.3)
    M.look(50.6, (0.0, 1.0)).set(50.6, 0.3, head_nod=-0.3)
    X(M, 50.6, 'worried', 0.4, snd='hmm')
    s.shot(50.4, 'fixed', pos=(SX - 0.6, 1.0, SZ + 3.0), look=(SX, 3.0, SZ), fov=42)      # look-up gag 1
    s.sfx(51.2, 'tick', 0.5)

    # ================================================================ D: Bubbles + steals 2 & 3 (52 - 80)
    M.look(52.0, (0.0, 0.0)).set(52.0, 0.3, head_nod=0.0)
    M.arms(52.0, 'out', 0.3)
    s.sfx(52.1, 'tick', 0.4)
    M.walk(52.6, 53.4, (SX - 0.75, SZ + 0.85), 'walk')
    M.face(53.4, 0.2, 0.3)
    M.set(53.6, 0.5, sit=1.0, y=0.0)
    M.arms(53.8, ((0.75, -0.6), (0.75, -0.6)))
    X(M, 53.8, 'determined', 0.5)
    s.shot(52.4, 'medium', ['momo'], ang=-15)
    B.walk(53.6, 57.6, (POOL[0] - 1.4, POOL[1] + 1.3), 'stomp')
    for k in range(6):
        s.sfx(53.8 + 0.7 * k, 'step_heavy', 0.7)
    B.osc_add(53.6, 57.6, 'flap', 0.4, 6.0)
    s.sfx(55.4, 'trumpet', 0.9)
    B.set(55.2, 0.4, trunk=1.0).set(56.4, 0.5, trunk=0.0)
    X(B, 55.2, 'happy', 0.0)
    s.shot(53.6, 'full', ['bubbles'], ang=-30, zoom=1.2)
    M.osc_add(55.5, 56.5, 'y', 0.03, 30.0)           # the ground shakes
    s.shot(55.6, 'close', ['momo'], ang=20)
    B.face(57.6, -1.0, 0.4)
    B.set(57.8, 0.5, trunk=-0.4, head_nod=0.3)
    s.sfx(58.2, 'slurp', 0.4)
    B.set(58.6, 0.01, acc=('squash',))
    B.set(58.6, 0.6, trunk=0.9, head_nod=0.0)
    s.shot(57.6, 'medium', ['bubbles'], ang=-10)
    X(M, 59.4, 'shock', 1.0)
    M.squash(59.4, 1.12, 0.4)
    s.shot(59.4, 'close', ['momo'], ang=10)
    M.set(60.2, 0.3, sit=0.0)
    M.arms(60.2, 'down')
    M.walk(60.5, 62.8, (POOL[0] - 2.5, POOL[1] + 1.4), 'run')
    for k in range(6):
        s.sfx(60.6 + 0.36 * k, 'step', 0.35)
    steal(60.6)
    s.shot(60.5, 'fixed', pos=(4.5, 2.2, 8.2), look=(4.4, 1.3, -0.6), fov=56)          # Momo runs right, the arm comes down left
    M.face(62.8, 1.2, 0.2)
    X(M, 63.0, 'angry', 1.0)
    M.arms(63.0, 'point', 0.2)
    for k in range(3):
        M.jump(63.2 + 0.5 * k, 63.7 + 0.5 * k, None, 0.3)
        s.sfx(63.25 + 0.5 * k, 'stamp', 0.6)
    s.shot(63.0, 'full', ['momo', 'bubbles'], ang=-15)
    X(B, 64.6, 'worried', 0.7)
    B.set(65.0, 0.5, trunk=0.2)
    s.shot(64.6, 'close', ['bubbles'], ang=15)
    s.sfx(65.4, 'sparkle', 0.5)
    M.arms(65.6, 'push', 0.2)
    M.walk(65.6, 66.0, (POOL[0] - 2.25, POOL[1] + 1.4), 'tiptoe', face=False)
    M.look(65.8, (0.4, 0.3))
    X(M, 66.0, 'determined', 0.4, snd='sniff')
    s.shot(65.6, 'medium', ['momo', 'bubbles'], ang=20)
    B.set(66.4, 0.01, acc=())
    s.sfx(66.4, 'thump', 0.3)
    B.set(66.6, 0.4, trunk=-0.3, head_nod=0.3)
    s.sfx(66.9, 'slurp', 0.7)
    X(B, 67.0, 'sneaky', 0.6, snd='')
    B.set(67.6, 0.25, trunk=0.35, head_nod=0.0, head_turn=-0.4)
    s.sfx(67.8, 'squirt', 0.9)
    s.sfx(67.85, 'splash', 0.6)
    spray = (67.75, 68.6)
    M.set(68.2, 0.01, acc=('muddy',))
    X(M, 68.2, 'shock', 0.9)
    M.drive(68.3, 68.9, lambda t: dict(x=POOL[0] - 2.25 - 0.4 * (t - 68.3) / 0.6, sit=1.0 * (t - 68.3) / 0.6))
    s.sfx(68.9, 'thump', 0.8)
    s.shot(67.4, 'medium', ['momo', 'bubbles'], ang=-20)
    steal(66.6)
    X(B, 69.2, 'laugh', 0.9).laugh(69.2, 71.4)
    s.sfx(69.4, 'trumpet', 0.6)
    s.shot(69.2, 'close', ['bubbles'])
    M.place(69.0, POOL[0] - 2.65, POOL[1] + 1.4)
    M.set(70.6, 0.4, sit=0.0)
    M.shake(71.0, 72.2, 0.06, 30)
    s.sfx(71.1, 'splash', 0.4)
    drops = [(71.2, 'momo')]
    X(M, 71.0, 'grumpy', 0.9)
    s.shot(70.6, 'medium', ['momo'], ang=-20)
    s.shot(71.6, 'fixed', pos=(5.0, 2.0, 6.6), look=(3.6, 1.6, -1.0), fov=52)
    B.walk(72.6, 75.0, (POOL[0] + 0.6, POOL[1] - 0.2), 'waddle')
    B.set(75.0, 0.6, sit=1.0, y=-0.35)
    s.sfx(75.2, 'sploosh', 0.5)
    M.walk(72.4, 75.4, (SX - 0.25, SZ + 0.85), 'stomp')
    for k in range(5):
        s.sfx(72.5 + 0.6 * k, 'stamp', 0.4)
    s.shot(72.4, 'full', ['momo'], ang=-30, zoom=1.2)
    M.face(75.4, -0.4, 0.3)
    X(M, 75.8, 'shock', 1.0)
    M.squash(75.8, 1.15, 0.4)
    s.sfx(75.9, 'dundun', 0.8)
    s.caption(75.8, 77.6, '5 ... 3 ?!!')
    s.shot(75.6, 'close', ['momo'], ang=-15)
    # tantrum
    X(M, 77.4, 'angry', 1.0)
    for k in range(3):
        M.jump(77.6 + 0.45 * k, 78.05 + 0.45 * k, None, 0.35)
        s.sfx(77.65 + 0.45 * k, 'stamp', 0.7)
    M.arms(77.6, 'up', 0.15).osc_add(77.6, 79.0, 'roll', 0.12, 16.0)
    s.shot(77.4, 'full', ['momo'], ang=20, zoom=1.25)
    M.arms(79.0, 'down')
    M.look(79.2, (0.0, 1.0)).set(79.2, 0.3, head_nod=-0.3)
    X(M, 79.2, 'worried', 0.4, snd='hmm')
    s.shot(79.2, 'fixed', pos=(SX + 0.5, 1.0, SZ + 3.0), look=(SX, 3.0, SZ), fov=40)      # look-up gag 2: fuller cheeks
    s.sfx(79.9, 'tick', 0.5)

    # ================================================================ E: the box trap (81 - 112)
    M.look(80.8, (0.0, 0.0)).set(80.8, 0.3, head_nod=0.0)
    s.bubble(81.0, 84.0, 'momo', 'crate')
    X(M, 81.2, 'sneaky', 0.6)
    s.sfx(81.1, 'ding', 0.7)
    s.shot(80.8, 'medium', ['momo'], ang=15)
    M.walk(84.0, 86.6, (CRATE_HOME[0] + 0.1, CRATE_HOME[1] + 1.0), 'walk')
    for k in range(5):
        s.sfx(84.1 + 0.5 * k, 'step', 0.3)
    s.shot(84.0, 'full', ['momo'], ang=-35, zoom=1.2)
    M.face(86.6, math.pi, 0.2)
    M.arms(86.8, 'up', 0.3)
    X(M, 86.8, 'strain', 0.7)
    s.sfx(87.0, 'creak', 0.5)
    crate_lift = 87.0
    s.shot(86.6, 'full', ['momo'], ang=20, zoom=1.35)
    M.walk(87.6, 90.6, (SX + 0.05, SZ + 0.95), 'waddle')
    for k in range(5):
        s.sfx(87.7 + 0.6 * k, 'step', 0.45)
    s.shot(87.6, 'full', ['momo'], ang=-30, zoom=1.3)
    M.face(90.6, math.pi, 0.2)
    crate_set = 90.9
    s.sfx(91.0, 'thump', 0.5)
    s.sfx(91.3, 'knock', 0.5)
    M.arms(91.2, 'down')
    s.shot(90.6, 'full', ['momo'], ang=-30, zoom=1.35)
    # hides behind the bush with the string
    M.walk(91.8, 94.0, (BUSH[0] + 0.2, BUSH[1] + 0.75), 'tiptoe')
    X(M, 91.8, 'sneaky', 0.5)
    M.face(94.0, math.pi + 0.45, 0.3)
    M.set(94.2, 0.4, sit=1.0, y=-0.12)
    M.arms(94.4, 'hold_front', 0.2)
    s.shot(92.0, 'full', ['momo'], ang=40, zoom=1.3)
    s.shot(94.2, 'medium', ['momo'], ang=170)
    for k in range(4):
        s.sfx(95.0 + 0.6 * k, 'tick', 0.45)
    M.osc_add(95.0, 97.4, 'head_turn', 0.25, 5.0)
    X(M, 96.0, 'worried', 0.4, snd='hmm')
    s.shot(95.6, 'close', ['momo'], ang=160)
    # can't wait - creeps to check -> his tail knocks the stick -> the crate falls on HIMSELF
    M.set(97.4, 0.3, sit=0.0, y=0.0)
    M.arms(97.4, 'down')
    M.walk(97.6, 99.6, (SX + 0.05, SZ + 0.95), 'tiptoe')
    s.shot(97.6, 'full', ['momo'], ang=-20, zoom=1.25)
    M.face(99.6, math.pi, 0.2)
    M.set(99.8, 0.3, lean=0.45)
    s.sfx(100.2, 'twang', 0.6)
    crate_fall = 100.3
    s.sfx(100.4, 'crash', 0.8)
    X(M, 100.5, 'shock', 1.0)
    M.set(100.6, 0.3, lean=0.0)
    s.shot(99.8, 'full', ['momo'], ang=-35, zoom=1.35)
    M.face(101.0, 0.0, 0.3)
    s.shot(101.0, 'close', ['momo'])
    X(M, 102.0, 'grumpy', 0.8)
    # blind walk with the crate... BONK into the big tree
    M.walk(102.6, 105.0, (TREE[0] + 0.75, TREE[1] + 0.35), 'waddle')
    M.arms(102.6, 'push', 0.3)
    for k in range(4):
        s.sfx(102.7 + 0.6 * k, 'step', 0.4)
    steal(102.2)
    s.shot(102.6, 'fixed', pos=(1.8, 2.0, 5.4), look=(1.3, 1.4, -1.6), fov=56)
    s.sfx(105.0, 'bonk', 1.0)
    s.sfx(105.05, 'crash', 0.7)
    crate_off = 105.0
    M.squash(105.0, 0.8, 0.5)
    X(M, 105.1, 'worried', 0.6, snd='ouch', eyes_big=1.2)
    s.stars(105.2, 107.0, 'momo')
    M.osc_add(105.2, 107.0, 'head_roll', 0.14, 6.0)
    M.arms(105.2, 'down')
    s.shot(105.0, 'close', ['momo'], ang=30)
    # a PEEL falls on his head
    peel_drop = 107.2
    s.sfx(107.2, 'whoosh_down', 0.5)
    s.sfx(107.8, 'splat', 0.8)
    M.set(107.8, 0.01, acc=('peelhead',))
    M.squash(107.8, 0.9, 0.3)
    X(M, 108.0, 'shock', 0.8)
    s.shot(107.0, 'medium', ['momo'], ang=10)
    M.arms(109.0, 'facepalm', 0.3)
    M.set(109.3, 0.01, acc=('peelR',))
    M.arms(109.4, ((0.35, 0.0), (1.5, 1.2)), 0.3)
    M.look(109.6, (0.0, 1.0)).set(109.6, 0.3, head_nod=-0.3)
    X(M, 109.6, 'determined', 0.5)
    s.shot(109.4, 'close', ['momo'], ang=-15)
    # Tukki flies past right then -> blamed again
    T.place(109.8, -4.0, -0.4, y=3.1, yaw=1.57)
    T.osc_add(109.8, 112.2, 'flap', 1.0, 18.0)
    T.walk(109.8, 111.8, (9.2, -0.4))
    s.sfx(110.4, 'toucan', 0.8)
    s.shot(110.2, 'fixed', pos=(SX - 0.6, 1.0, SZ + 3.4), look=(SX, 2.95, SZ), fov=46)
    X(M, 111.4, 'angry', 1.0)
    M.look(111.4, (0.6, 0.6)).set(111.4, 0.3, head_nod=0.0)
    M.arms(111.4, ((0.35, 0.0), (2.6, 0.3)), 0.2)
    M.osc_add(111.6, 113.0, 'armR_wave', 0.3, 14.0)
    s.shot(111.4, 'medium', ['momo'], ang=-20)

    # ================================================================ F: fake sleep -> real sleep (113 - 131)
    M.set(113.2, 0.01, acc=())
    M.arms(113.2, 'down')
    M.look(113.2, (0.0, 0.0))
    M.walk(113.4, 114.6, (SX - 0.05, SZ + 0.85), 'walk')
    M.face(114.6, 0.0, 0.3)
    M.set(114.8, 0.5, sit=1.0, y=0.0)
    X(M, 115.0, 'sad', 0.6)
    s.caption(115.0, 116.8, 'Only 2 left...')
    s.shot(114.4, 'medium', ['momo'], ang=10)
    X(M, 117.0, 'yawn', 0.8, snd='yawn')
    M.arms(117.0, 'stretch', 0.4).arms(118.2, 'down')
    s.shot(117.0, 'close', ['momo'])
    X(M, 118.4, 'asleep', 0.0)
    s.sfx(118.8, 'snore', 0.4)
    s.zzz(118.6, 120.4, 'momo')
    X(M, 120.4, 'sneaky', 0.6)              # peeks!
    s.shot(118.4, 'close', ['momo'], ang=-25)
    X(M, 121.4, 'asleep', 0.0)
    s.sfx(121.6, 'snore', 0.5)
    s.shot(121.4, 'medium', ['momo'], ang=15)
    X(M, 122.6, 'yawn', 0.9, snd='yawn')
    X(M, 123.8, 'asleep', 0.0)
    M.set(123.8, 0.8, head_roll=0.3)
    s.zzz(124.2, 130.0, 'momo')
    for k in range(3):
        s.sfx(124.4 + 2.0 * k, 'snore', 0.6)
    s.subscribe(124.4)
    s.shot(123.8, 'close', ['momo'], move=0.15)
    steal(124.8)
    s.shot(125.6, 'fixed', pos=(SX + 1.6, 1.3, SZ + 4.2), look=(SX, 1.5, SZ), fov=50)
    s.sfx(127.6, 'snort' if False else 'snore', 0.9)
    s.shot(128.2, 'close', ['slo'], ang=-20)
    s.sfx(128.4, 'tick', 0.6)
    X(M, 130.0, 'neutral', 0.0)
    M.set(130.0, 0.4, head_roll=0.0)
    M.arms(130.2, 'stretch', 0.4).arms(131.0, 'down')
    s.sfx(130.2, 'yawn', 0.6)
    M.set(131.0, 0.4, sit=0.0)
    M.face(131.2, math.pi - 0.5, 0.3)
    s.shot(130.0, 'medium', ['momo'], ang=20)
    X(M, 132.0, 'shock', 1.0)
    M.squash(132.0, 1.15, 0.4)
    s.sfx(132.1, 'dundun', 0.9)
    s.caption(132.0, 133.8, 'ONE?!')
    s.shot(132.0, 'close', ['momo'], ang=150)

    # ================================================================ G: sorry (134 - 148)
    T.place(133.6, -6.0, 0.4, y=2.6)
    T.osc_add(133.6, 136.2, 'flap', 1.0, 18.0)
    T.walk(133.6, 136.0, (0.8, 0.5))
    T.rise(133.6, 136.0, 0.0)
    s.sfx(134.0, 'flap', 0.6)
    B.set(133.0, 0.5, sit=0.0, y=0.0)
    B.walk(133.6, 136.4, (4.5, 0.4), 'stomp')
    for k in range(4):
        s.sfx(133.8 + 0.7 * k, 'step_heavy', 0.6)
    M.face(134.0, 0.0, 0.3)
    s.shot(133.8, 'full', ['tukki', 'momo', 'bubbles'], ang=0)
    T.face(136.2, 0.9)
    B.face(136.4, -0.9)
    X(M, 136.6, 'angry', 1.0)
    M.arms(136.6, 'point', 0.2)
    M.walk(136.6, 136.9, (SX - 0.4, SZ + 1.0), 'walk', face=False)
    s.shot(136.6, 'close', ['momo'], ang=10)
    X(T, 137.8, 'grumpy', 0.8)
    T.set(138.0, 0.3, mouth=0.9).set(138.0, 0.01, acc=('berry',))
    T.set(139.6, 0.3, mouth=0.0).set(139.6, 0.01, acc=())
    s.sfx(138.1, 'pop', 0.5)
    s.shot(137.8, 'close', ['tukki'], ang=-15)
    B.set(139.6, 0.01, acc=('squash',))
    B.set(139.6, 0.5, trunk=0.9)
    X(B, 139.8, 'grumpy', 0.6, snd='grumble')
    s.shot(139.6, 'medium', ['bubbles'], ang=10)
    M.arms(141.2, 'down')
    X(M, 141.2, 'worried', 0.6)
    s.shot(141.2, 'close', ['momo'])
    X(M, 142.4, 'sad', 0.8)
    M.set(142.4, 0.4, head_nod=0.35)
    M.arms(142.8, 'offer', 0.3)
    s.shot(142.4, 'full', ['tukki', 'momo', 'bubbles'], ang=-10, zoom=1.1)
    B.set(143.6, 0.01, acc=())
    B.walk(143.6, 144.2, (3.9, 0.3), 'walk')
    B.set(144.2, 0.4, trunk=0.6, head_nod=0.25)
    s.sfx(144.5, 'boing', 0.4)
    X(B, 144.2, 'happy', 0.6)
    X(T, 144.4, 'happy', 0.6)
    X(M, 145.0, 'relieved', 0.5)
    M.set(145.0, 0.4, head_nod=0.0).arms(145.0, 'down')
    s.shot(144.2, 'full', ['momo', 'bubbles'], ang=-40)
    B.set(145.6, 0.4, trunk=0.0, head_nod=0.0)
    s.bubble(146.0, 149.0, 'tukki', 'snare')
    X(T, 146.2, 'sneaky', 0.6, snd='toucan')
    s.sfx(146.1, 'ding', 0.7)
    s.shot(146.0, 'medium', ['tukki'], ang=20)

    # ================================================================ H: the snare -> REVEAL (149 - 180)
    B.walk(149.0, 150.6, (SNARE[0] + 0.9, SNARE[1] + 1.2), 'walk')
    B.face(150.6, -0.6)
    B.set(150.8, 0.4, trunk=1.0)
    rope_up = 151.2
    s.sfx(151.2, 'whoosh_up', 0.6)
    s.sfx(151.9, 'twang', 0.6)
    s.shot(149.0, 'full', ['bubbles'], ang=-25, zoom=1.3)
    T.walk(150.4, 151.6, (SNARE[0] - 0.5, SNARE[1] + 0.3), 'walk')
    T.set(152.0, 0.3, head_nod=0.5).set(153.2, 0.3, head_nod=0.0)
    s.sfx(152.4, 'peck', 0.5)
    s.sfx(152.8, 'peck', 0.5)
    s.shot(152.0, 'close', ['tukki'], ang=20)
    B.set(152.4, 0.4, trunk=0.0)
    # all three hide behind the leaf pile
    T.walk(153.4, 155.0, (PILE[0] - 0.8, PILE[1] + 1.35), 'walk')
    B.walk(153.0, 155.4, (PILE[0] + 1.5, PILE[1] + 1.7), 'tiptoe')
    M.walk(153.2, 155.2, (PILE[0] + 0.1, PILE[1] + 1.4), 'tiptoe')
    for a_ in (M, T, B):
        a_.face(155.5, math.pi, 0.3)
    X(M, 153.2, 'sneaky', 0.5)
    s.shot(153.2, 'full', ['momo', 'bubbles'], ang=-15)
    M.set(155.6, 0.3, y=-0.25)
    T.set(155.6, 0.3, y=-0.1)
    B.set(155.6, 0.4, sit=0.6, y=-0.45)
    s.shot(155.6, 'fixed', pos=(PILE[0] - 1.4, 2.1, PILE[1] + 4.4), look=(SX, 1.3, SZ), fov=50)
    for k in range(3):
        s.sfx(156.0 + 0.7 * k, 'tick', 0.5)
    S.drive(156.6, 158.6, lambda t: dict(y=SY + (2.3 - SY) * (lambda u: u * u * (3 - 2 * u))((t - 156.6) / 2.0)))
    S.arms(157.6, 'up', 0.6)
    s.sfx(157.0, 'rustle', 0.5)
    s.shot(157.0, 'fixed', pos=(SX - 1.0, 1.4, SZ + 3.6), look=(SX, 1.8, SZ), fov=44)
    X(M, 158.2, 'shock', 1.0)
    M.set(158.2, 0.2, y=0.0)
    s.shot(158.2, 'close', ['momo'], ang=180)
    S.set(158.8, 0.01, acc=('leaves', 'bananaR'))
    count_ev.append((158.8, -1))
    s.sfx(158.8, 'pop', 0.4)
    S.drive(158.6, 160.4, lambda t: dict(y=2.3 + (2.9 - 2.3) * (lambda u: u * u * (3 - 2 * u))((t - 158.6) / 1.8)))
    S.drive(160.4, 190.0, lambda t: dict(y=2.9))
    S.arms(159.2, 'down', 0.5)
    M.walk(158.9, 160.0, (SNARE[0], SNARE[1]), 'run')
    s.sfx(159.0, 'step', 0.4)
    s.sfx(159.4, 'step', 0.4)
    s.shot(158.9, 'full', ['momo'], ang=-160, zoom=1.3)
    # steps into the loop -> YANKED up, upside down
    s.sfx(160.0, 'twang', 1.0)
    s.sfx(160.05, 'whoosh_up', 0.9)
    RX, RZ = SX - 0.85, SZ
    ROPE_TOP = branch_pt(RX)

    def hang_swing(t):
        if t < 162.6:
            return 0.25 * math.sin((t - 160.8) * 3.5) * max(0, 1 - (t - 160.8) / 2.0)
        if t < 163.6:
            u = (t - 162.6) / 1.0
            return 0.3 * math.sin(math.pi * u / 2)
        return 0.3 * max(0.0, 1 - (t - 163.6) / 0.5)

    def yanked(t):
        if t < 160.8:
            u = (t - 160.0) / 0.8
            u = u * u * (3 - 2 * u)
            return dict(x=SNARE[0] + (RX - SNARE[0]) * u, z=SNARE[1] + (RZ - SNARE[1]) * u, y=(ROPE_TOP[1] - 0.6 - 1.1) * u, roll=math.pi * u, hang=u, yaw=0.9 * u,
                        walk_amp=0.0, armL=(2.6, 0.2), armR=(2.6, 0.2))
        a = hang_swing(t)
        return dict(x=RX + 1.6 * math.sin(a), z=RZ, y=ROPE_TOP[1] - 0.6 - 1.1 - 0.15 * abs(a), roll=math.pi, hang=1.0, yaw=0.9 - 0.4 * min(1.0, max(0.0, t - 164.0)), walk_amp=0.0)
    M.drive(160.0, 181.6, yanked)
    X(M, 160.1, 'scared', 0.9)
    X(T, 160.4, 'shock', 0.9)
    X(B, 160.6, 'shock', 0.9)
    s.shot(160.0, 'fixed', pos=(SNARE[0] + 0.4, 1.6, SNARE[1] + 6.0), look=(SNARE[0], 1.8, SNARE[1]), fov=52)
    M.arms(161.6, 'down', 0.4)
    X(M, 161.6, 'worried', 0.6, eyes_big=1.15)
    s.shot(161.6, 'fixed', pos=(RX + 0.3, 1.95, RZ + 2.3), look=(RX, 1.85, RZ), fov=42)
    # swings into the clump -> BUMP -> the leaves fall off -> SLO!
    s.sfx(163.6, 'boing', 0.8)
    s.sfx(163.7, 'rustle', 1.0)
    leaves_fall = 163.7
    S.set(163.7, 0.01, acc=('bananaR',))
    S.face(163.7, -0.5, 0.3)
    s.shot(162.6, 'fixed', pos=(RX + 0.45, 1.7, RZ + 4.6), look=(RX + 0.45, 2.1, RZ), fov=44)
    X(M, 164.6, 'shock', 1.0)
    s.sfx(164.7, 'dundun', 1.0)
    X(S, 164.6, 'shock', 0.0, puff=1.0, mouth=0.0)
    s.shot(164.6, 'fixed', pos=(RX + 0.42, 1.95, RZ + 2.5), look=(RX + 0.42, 1.88, RZ), fov=44)
    S.set(166.4, 0.6, puff=1.0, smile=0.6)
    X(S, 166.6, 'happy', 0.0, puff=1.0)
    S.osc_add(166.8, 169.0, 'head_nod', 0.12, 4.0)
    s.sfx(166.8, 'munch', 0.8)
    s.sfx(167.8, 'munch', 0.6)
    s.shot(166.4, 'close', ['slo'], ang=-30)
    X(M, 169.2, 'angry', 1.0)
    M.arms(169.4, ((0.35, 0.0), (1.5, 0.8)), 0.2)
    s.shot(169.2, 'fixed', pos=(RX + 0.5, 1.95, RZ + 2.2), look=(RX, 1.85, RZ), fov=42)
    peel_rain = 170.4
    s.sfx(170.5, 'whoosh_down', 0.6)
    for k in range(5):
        s.sfx(171.0 + 0.18 * k, 'splat', 0.5)
    s.shot(170.4, 'fixed', pos=(RX + 0.3, 1.0, RZ + 5.2), look=(RX + 0.3, 1.2, RZ), fov=52)
    X(T, 171.8, 'shock', 0.8)
    X(B, 172.0, 'shock', 0.8)
    s.shot(171.8, 'full', ['tukki', 'bubbles'], ang=180)
    # Slo's side of the story: he's too slow - Momo always grabs every banana first
    S.set(173.6, 0.8, puff=0.0)
    X(S, 173.6, 'sad', 0.6)
    s.bubble(174.2, 178.0, 'slo', 'slow')
    s.sfx(174.3, 'slowmo', 0.7)
    s.shot(173.6, 'close', ['slo'], ang=-20)
    M.arms(176.0, 'down', 0.5)
    X(M, 176.6, 'sad', 0.8)
    s.shot(176.4, 'fixed', pos=(RX + 0.3, 1.95, RZ + 2.2), look=(RX, 1.85, RZ), fov=42)
    X(M, 178.4, 'happy', 0.7, snd='giggle')

    # ================================================================ I: rescue + sharing (179 - 210)
    T.walk(178.6, 180.2, (RX - 0.15, RZ + 0.35), face=True)
    T.rise(178.6, 180.2, ROPE_TOP[1] - 0.95)
    T.osc_add(178.6, 182.0, 'flap', 1.0, 18.0)
    B.set(178.4, 0.3, sit=0.0, y=0.0)
    B.walk(178.6, 180.4, (RX - 1.35, RZ + 0.6), 'walk')
    B.face(180.4, 1.1)
    B.set(180.6, 0.4, trunk=1.0)
    s.shot(178.6, 'full', ['momo', 'tukki'], ang=-25)
    s.sfx(180.8, 'snip', 0.9)
    s.sfx(180.9, 'peck', 0.6)

    def dropdown(t, t0=181.6, t1=183.0):
        u = (t - t0) / (t1 - t0)
        u = u * u * (3 - 2 * u)
        p0 = yanked(t0)
        return dict(x=p0['x'] + (RX + 0.3 - p0['x']) * u, z=RZ + 1.0 * u, y=p0['y'] * (1 - u), roll=math.pi * (1 - u), hang=1 - u, yaw=0.9 * (1 - u),
                    walk_amp=0.0)
    M.drive(181.6, 183.0, dropdown)
    s.sfx(181.7, 'whoosh_down', 0.6)
    s.sfx(182.4, 'boing', 0.6)
    s.sfx(183.0, 'thump', 0.4)
    X(M, 181.6, 'scared', 0.6)
    M.place(183.0, RX + 0.3, RZ + 1.0, yaw=0.0)
    M.set(183.0, 0.01, hang=0.0, roll=0.0)
    s.shot(181.4, 'fixed', pos=(3.6, 1.5, 3.2), look=(1.4, 1.0, -0.9), fov=50)
    B.set(183.0, 0.4, trunk=0.0)
    B.walk(183.6, 185.4, (-0.6, 0.2), 'walk')
    T.walk(182.4, 183.8, (RX - 1.6, RZ + 1.4))
    T.rise(182.4, 183.8, 0.0)
    X(M, 183.4, 'happy', 0.7)
    M.arms(183.4, 'thumbs', 0.3).arms(184.6, 'down')
    s.shot(183.4, 'close', ['momo'], ang=-10)
    # Slo climbs down the vine... sooo slowly
    S.drive(184.4, 191.0, lambda t: dict(y=2.9 + (1.8 - 2.9) * (t - 184.4) / 6.6))
    S.set(184.4, 0.01, acc=())
    s.sfx(184.6, 'slowmo', 0.8)
    s.sfx(188.0, 'slowmo', 0.6)
    s.shot(184.6, 'fixed', pos=(SX + 0.6, 1.1, SZ + 3.4), look=(SX, 1.4, SZ), fov=50)
    for a_ in (M, T, B):
        a_.face(186.0, 1.0 if a_ is not B else -1.2, 0.4)
    X(T, 186.4, 'worried', 0.4, snd='tick')
    s.shot(186.4, 'fixed', pos=(0.4, 1.5, 3.4), look=(2.0, 1.3, -1.2), fov=52)
    S.drive(191.0, 192.0, lambda t: (lambda u: dict(y=1.8 * (1 - u) + STUMP_H * u + 0.5 * 4 * u * (1 - u), hang=1.0 - u, roll=0.0))((t - 191.0) / 1.0))
    S.place(192.0, SX, SZ, y=STUMP_H, yaw=-1.1)
    S.set(192.0, 0.01, hang=0.0)
    s.sfx(192.0, 'thump', 0.5)
    S.arms(192.0, 'down', 0.4)
    s.shot(190.4, 'full', ['slo'], ang=-15, zoom=1.3)
    # Momo gives him the last banana
    M.set(192.6, 0.01, acc=('bananaR',))
    M.walk(192.6, 193.6, (SX - 0.85, SZ + 0.3), 'walk')
    M.face(193.6, 1.3, 0.3)
    M.arms(193.8, ((0.35, 0.0), (1.3, 1.0)), 0.3)
    X(M, 193.8, 'happy', 0.6)
    s.shot(192.6, 'medium', ['momo', 'slo'], ang=-10)
    S.arms(194.4, ((0.35, 0.0), (1.3, 1.0)), 2.2)
    X(S, 194.4, 'love', 0.6, dur=1.2)
    s.sfx(194.6, 'slowmo', 0.5)
    M.set(196.6, 0.01, acc=())
    S.set(196.6, 0.01, acc=('bananaR',))
    s.sfx(196.6, 'sparkle', 0.6)
    s.shot(195.2, 'medium', ['slo', 'momo'], ang=0)
    # Bubbles shakes a banana plant - bananas for everybody (one bonks Momo)
    B.walk(196.6, 198.6, (B2[0] - 1.25, B2[1] + 0.35), 'walk')
    B.face(198.6, 1.4, 0.3)
    B.set(198.8, 0.4, trunk=0.9)
    B.shake(199.2, 200.8, 0.05, 24)
    tree_shake = (199.2, 200.8)
    s.sfx(199.3, 'rustle', 1.0)
    s.shot(196.8, 'full', ['bubbles', 'momo'], ang=5, zoom=1.15)
    M.walk(197.0, 199.0, (B2[0] - 0.3, B2[1] + 1.5), 'walk')
    M.face(199.0, 0.3, 0.3).look(199.2, (0.3, 1.0))
    X(M, 199.2, 'love', 0.5)
    for k in range(5):
        s.sfx(200.7 + 0.15 * k, 'thump', 0.35)
    s.sfx(201.0, 'bonk', 0.8)
    M.squash(201.0, 0.85, 0.4)
    X(M, 201.1, 'shock', 0.6, snd='ouch')
    M.look(201.1, (0.0, 0.0))
    s.shot(200.6, 'full', ['momo', 'bubbles'], ang=10)
    X(M, 202.0, 'laugh', 0.8).laugh(202.0, 203.6)
    X(B, 202.2, 'laugh', 0.7).laugh(202.2, 203.6)
    s.shot(202.0, 'close', ['momo'], ang=20)
    # all of them sit in a row and eat together
    LINE = {'tukki': (0.9, -0.2), 'momo': (2.0, -0.1), 'slo': (3.1, 0.0), 'bubbles': (4.6, -0.3)}
    s.fade(204.0, 0.8)
    s.caption(204.4, 206.0, 'Banana picnic!')
    s.scene(204.0, sky=SKY_GOLD, sun=(-0.7, 0.45, 0.5), static=static_set, casters=CASTERS, ground=dict(col=(118, 168, 72), patches=GROUND['patches']))
    for a_, nm in ((M, 'momo'), (T, 'tukki'), (S, 'slo'), (B, 'bubbles')):
        a_.place(204.0, LINE[nm][0], LINE[nm][1], y=0.0, yaw=0.0)
        a_.set(204.0, 0.01, sit=1.0 if nm != 'tukki' else 0.0, trunk=0.0, lean=0.0, roll=0.0, squash=1.0, hang=0.0, head_nod=0.0)
    M.set(204.0, 0.01, acc=('bananaR',))
    B.set(204.0, 0.01, acc=('bananaT',), trunk=0.6)
    S.set(204.0, 0.01, acc=('bananaR',))
    M.arms(204.0, ((0.35, 0.0), (1.6, 1.0)), 0.01)
    S.arms(204.0, ((0.35, 0.0), (1.6, 1.0)), 0.01)
    for a_ in (M, T, B):
        X(a_, 204.6, 'happy', 0.0)
    s.sfx(204.8, 'munch', 0.7)
    s.sfx(205.6, 'munch', 0.6)
    s.shot(204.0, 'full', ['tukki', 'momo', 'slo', 'bubbles'], ang=0)
    M.set(206.0, 0.2, mouth=0.8).set(206.3, 0.2, mouth=0.0).set(206.6, 0.2, mouth=0.8).set(206.9, 0.2, mouth=0.0)
    M.set(207.0, 0.01, acc=('peelR',))
    B.set(207.0, 0.01, acc=())
    T.set(206.2, 0.3, mouth=0.8).set(206.6, 0.3, mouth=0.0)
    s.sfx(206.2, 'gulp', 0.7)
    s.sfx(206.9, 'gulp', 0.6)
    s.shot(206.0, 'medium', ['momo', 'slo'], ang=10)
    X(S, 207.4, 'happy', 0.5)
    S.arms(207.4, ((0.35, 0.0), (1.9, 1.2)), 2.0)
    s.sfx(207.6, 'slowmo', 0.6)
    s.caption(207.6, 209.4, 'Still peeling...')
    s.shot(207.4, 'close', ['slo'], ang=-15)
    for a_ in (M, T, B):
        X(a_, 209.6, 'laugh', 0.0).laugh(209.6, 211.6)
    s.sfx(209.7, 'laugh', 0.8)
    s.sfx(209.9, 'toucan', 0.5)
    s.shot(209.6, 'full', ['tukki', 'momo', 'slo', 'bubbles'], ang=-10)

    # ================================================================ J: the slow-motion dance (fits the story) (212 - 245)
    TD = 212.0
    DL = 24.0
    for a_ in (M, T, S, B):
        a_.set(TD - 0.4, 0.4, sit=0.0, y=0.0)
    M.set(TD, 0.01, acc=())
    S.set(TD, 0.01, acc=())
    M.arms(TD, 'cheer').expr(TD, 'grin')
    M.osc_add(TD, TD + DL - 4, 'roll', 0.18, 6.0).osc_add(TD, TD + DL - 4, 'tail', 0.9, 7.0).osc_add(TD, TD + DL - 4, 'head_roll', 0.2, 6.0)
    for k in range(int((DL - 4) / 0.6)):
        M.jump(TD + k * 0.6, TD + (k + 1) * 0.6, None, 0.22)
    T.osc_add(TD, TD + DL - 4, 'flap', 1.0, 14.0).osc_add(TD, TD + DL - 4, 'yaw', 0.8, 5.0).osc_add(TD, TD + DL - 4, 'y', 0.18, 6.0)
    T.expr(TD, 'grin')
    B.osc_add(TD, TD + DL - 4, 'flap', 0.8, 6.0).osc_add(TD, TD + DL - 4, 'trunk', 0.6, 4.0).osc_add(TD, TD + DL - 4, 'roll', 0.1, 3.0)
    B.arms(TD, 'cheer').expr(TD, 'grin')
    # Slo: everything in slow motion
    S.arms(TD, 'up', 3.0).arms(TD + 4.0, 'out', 3.0).arms(TD + 8.0, 'cheer', 3.0).arms(TD + 12.0, 'up', 3.0)
    S.osc_add(TD, TD + DL - 4, 'roll', 0.2, 0.9).osc_add(TD, TD + DL - 4, 'head_roll', 0.25, 0.9)
    X(S, TD + 0.5, 'happy', 0.5)
    s.sfx(TD, 'tada', 0.6)
    for k in range(4):
        s.sfx(TD + 2.0 + 4.0 * k, 'slowmo', 0.45)
    s.subscribe(TD + 3.0)
    dshots = [('full', ['tukki', 'momo', 'slo', 'bubbles'], 0), ('close', ['momo'], -10), ('close', ['slo'], 15), ('medium', ['tukki'], -15),
              ('medium', ['bubbles'], 15), ('close', ['slo'], -20), ('full', ['momo', 'slo'], 20)]
    for k, (kind, on, ang) in enumerate(dshots):
        s.shot(TD + k * (DL - 4) / len(dshots), kind, on, ang=ang)
    # final gag: everybody copies Slo's slow-motion pose
    TF = TD + DL - 4
    for a_ in (M, T, B):
        a_.arms(TF, 'up', 2.0)
        a_.set(TF, 2.0, roll=0.18, head_roll=0.2)
    s.sfx(TF, 'slowmo', 0.8)
    s.shot(TF, 'full', ['tukki', 'momo', 'slo', 'bubbles'], ang=-5)
    for a_ in (M, T, S, B):
        X(a_, TF + 2.4, 'laugh', 0.0).laugh(TF + 2.4, TF + 4.0)
    s.sfx(TF + 2.5, 'laugh', 0.8)
    s.sfx(TF + 2.6, 'monkeycall', 0.7)
    TE = TD + DL
    for a_ in (M, T, S, B):
        a_.set(TE, 0.5, roll=0.0, head_roll=0.0)
        a_.arms(TE, 'wave')
    s.end_card(TE + 0.3, TE + 6.0, 'The End', 'Sharing is the sweetest treat!')
    s.shot(TE, 'full', ['tukki', 'momo', 'slo', 'bubbles'], ang=0, zoom=1.15)
    s.subscribe_full(TE + 6.0, 'momo')
    s.duration = TE + 9.0

    # ---------------------------------------------------------------- dynamic props
    def bananas_on_stump(t):
        n = 0
        for (te, d) in sorted(count_ev):
            if t >= te:
                n = d if d > 1 else n + d
        return max(0, n)

    def held(a, t, fwd=0.42, up=0.82):
        q = a.pose(t)
        return np.array([q['x'] + math.sin(q['yaw']) * fwd, q['y'] + up, q['z'] + math.cos(q['yaw']) * fwd])

    def crate_now(t):
        if t < crate_lift:
            return (CRATE_HOME[0], 0.0, CRATE_HOME[1]), 0.0
        if t < crate_set:
            q = M.pose(t)
            return (q['x'], q['y'] + 1.3, q['z']), 0.0
        if t < crate_fall:
            return (STUMP[0] - 0.2, 0.25, STUMP[1]), 0.38
        if t < crate_off:
            q = M.pose(t)
            u = min(1.0, (t - crate_fall) / 0.2)
            return (q['x'], 0.25 * (1 - u), q['z']), 0.38 * (1 - u)
        u = min(1.0, (t - crate_off) / 0.5)
        return (TREE[0] + 0.75 - 2.4 * u, 0.6 * u * (1 - u) * 4, TREE[1] + 1.85 + 0.6 * u), 0.5 * u

    def dyn(t):
        prims, cast = [], []
        # the hook vine (swinging, then snapped)
        if t < 6.75:
            a = swing_ang(t)
            for k in range(8):
                p0 = VT + VL * k / 8 * np.array([0, -math.cos(a), math.sin(a)])
                p1 = VT + VL * (k + 1) / 8 * np.array([0, -math.cos(a), math.sin(a)])
                prims.append(Cap(p0, p1, 0.05, (84, 136, 56), 0.15))
        else:
            sw = 0.6 * math.exp(-(t - 6.75) * 1.5) * math.sin((t - 6.75) * 6)
            L = 0.7
            prims.append(Cap(VT, VT + L * np.array([0, -math.cos(sw), math.sin(sw)]), 0.035, (84, 136, 56), 0.15))
        # the flying banana fruit (hook)
        a0, a1 = fruit_fly
        if a0 <= t < a1:
            u = (t - a0) / (a1 - a0)
            p0 = np.array(lerp3((on_vine(6.75)['x'], on_vine(6.75)['y'] + 1.2, on_vine(6.75)['z']), (0, 0, 0), 0))
            p1 = np.array([SX, SY - 0.9, SZ + 0.15])
            p = p0 + (p1 - p0) * u + np.array([0, 1.2 * 4 * u * (1 - u), 0])
            prims += W.banana(p, rot_z(u * 12) @ rot_x(u * 5), 1.1, (250, 240, 200))
        # the thrown peel
        if peel_throw <= t < peel_throw + 0.9:
            u = (t - peel_throw) / 0.9
            q = M.pose(peel_throw)
            p = np.array([q['x'] - 1.6 * u, 1.4 + 1.0 * 4 * u * (1 - u) - 1.35 * u, q['z'] - 1.0 * u])
            prims += W.peel(p, rot_z(u * 9), 1.0)
        elif t >= peel_throw + 0.9:
            q = M.pose(peel_throw)
            prims += W.peel((q['x'] - 1.6, 0.05, q['z'] - 1.0), rot_x(1.4), 1.0)
        # banana plant B1 (bunch until Momo yanks it)
        prims += W.banana_tree(B1[0], B1[1], 2.2, 6 if t < 25.4 else 0, sway=t * 2 if 22.4 <= t < 25.4 else 0.0)
        cast.append(((B1[0], 2.2, B1[1]), 0.9))
        if carry_bunch[0] <= t < carry_bunch[1]:
            prims += W.bunch(held(M, t, 0.45, 0.7), 6, 1.0)
        n = bananas_on_stump(t)
        if n and not (crate_fall <= t < crate_fall + 0.01):
            prims += W.bunch((STUMP[0], STUMP_H, STUMP[1] + 0.05), n, 1.0)
        # the leaf pile (+ burst when Momo lands)
        bu = 0.0
        if 7.9 <= t < 9.4:
            bu = (t - 7.9) / 1.5
        if t < 204.0:
            prims += W.leaf_pile(PILE[0], PILE[1], 0.95, bu, t)
        # crate trap
        c, tilt = crate_now(t)
        if t < 204.0:
            prims += W.crate(c, 1.3, tilt)
        if crate_set <= t < crate_fall:
            prims.append(Cap((STUMP[0] + 0.55, 0.0, STUMP[1]), (STUMP[0] + 0.5, 0.62, STUMP[1]), 0.03, (120, 84, 50), 0.1))
            q = M.pose(t)
            hp = held(M, t, 0.4, 0.75)
            prims.append(Cap((STUMP[0] + 0.53, 0.3, STUMP[1]), hp if t > 94.4 else (STUMP[0] + 0.55, 0.05, STUMP[1] + 0.6), 0.01, (240, 230, 200), 0.1))
        if t >= crate_fall:
            st = 0.3 if t < crate_fall + 0.4 else 0.0
            prims.append(Cap((STUMP[0] + 0.9 + st, 0.03, STUMP[1] + 0.2), (STUMP[0] + 1.3, 0.05, STUMP[1] + 0.5), 0.03, (120, 84, 50), 0.1))
        # falling peel onto Momo's head
        if peel_drop <= t < peel_drop + 0.6:
            u = (t - peel_drop) / 0.6
            q = M.pose(t)
            prims += W.peel((q['x'] * u + SX * (1 - u), SY - 0.8 - (SY - 0.8 - q['y'] - 1.45) * u * u, q['z'] * u + SZ * (1 - u)), rot_z(u * 6), 1.3)
        # mud spray from the trunk
        if spray[0] <= t < spray[1]:
            u = (t - spray[0]) / (spray[1] - spray[0])
            bq = B.pose(t)
            mq = M.pose(spray[1])
            tip = np.array([bq['x'] - 0.8, 1.9, bq['z'] + 0.3])
            tgt = np.array([mq['x'], 1.05, mq['z'] + 0.2])
            for k in range(9):
                v = max(0.0, min(1.0, u * 1.6 - k * 0.08))
                p = tip + (tgt - tip) * v + np.array([0, 0.25 * 4 * v * (1 - v), 0])
                prims.append(Ell(p, np.eye(3) * (0.06 + 0.02 * (k % 3)), (126, 92, 60), 0.6))
        for (ts, who) in drops:
            q = s.actors[who].pose(ts)
            prims += W.droplets(t, ts, (q['x'], q['y'] + 1.0, q['z'] + 0.3), col=(130, 96, 62))
        # the snare rope
        if rope_up <= t < 160.0:
            u = min(1.0, (t - rope_up) / 0.7)
            top = branch_pt(SNARE[0])
            for k in range(12):
                a = k * 2 * math.pi / 12
                a2 = (k + 1) * 2 * math.pi / 12
                prims.append(Cap((SNARE[0] + math.cos(a) * 0.32, 0.03, SNARE[1] + math.sin(a) * 0.26),
                                 (SNARE[0] + math.cos(a2) * 0.32, 0.03, SNARE[1] + math.sin(a2) * 0.26), 0.02, (226, 196, 140), 0.1))
            prims.append(Cap((SNARE[0] + 0.32, 0.03, SNARE[1]), lerp3((SNARE[0] + 0.32, 0.03, SNARE[1]), top, u), 0.02, (226, 196, 140), 0.1))
        if 160.0 <= t < 181.0:
            q = M.pose(t)
            foot = np.array([q['x'], q['y'] + 1.1, q['z']])
            prims.append(Cap(branch_pt(SNARE[0]), foot, 0.02, (226, 196, 140), 0.1))
        elif 181.0 <= t < 204.0:
            prims.append(Cap(branch_pt(SNARE[0]), branch_pt(SNARE[0]) + np.array([0, -0.5, 0]), 0.02, (226, 196, 140), 0.1))
        # leaves falling off Slo at the reveal
        if leaves_fall <= t < leaves_fall + 1.6:
            u = (t - leaves_fall) / 1.6
            sq = S.pose(t)
            for k in range(6):
                a = k * 1.05
                p = (sq['x'] + math.cos(a) * (0.3 + u * 0.8), sq['y'] - 0.6 - 2.2 * u * u - 0.2 * k * u, sq['z'] + 0.3 + math.sin(a) * 0.4 * u)
                prims.append(Ell(p, rot_y(a + u * 4) @ rot_z(u * 3 + k) @ np.diag([0.22, 0.03, 0.13]), (80, 164, 66), 0.2))
        elif t >= leaves_fall + 1.6 and t < 204.0:
            for k in range(6):
                prims.append(W.leaf((SX - 0.6 + 0.25 * k, 0.03, SZ + 0.9 + 0.12 * (k % 2)), k * 1.1, 2.4, (80, 164, 66)))
        # rain of old peels from the clump
        if peel_rain <= t < 204.0:
            for k in range(5):
                tk = peel_rain + 0.18 * k
                u = min(1.0, max(0.0, (t - tk) / 0.6))
                if t < tk:
                    continue
                gx, gz = SX - 0.9 + 0.35 * k, SZ + 0.6 + 0.2 * (k % 2)
                p = (SX + (gx - SX) * u, (SY - 0.5) * (1 - u * u) + 0.05 * u * u, SZ + (gz - SZ) * u)
                prims += W.peel(p, rot_z(u * 5 + k) if u < 1 else rot_x(1.4), 1.0)
        # banana plant B2 shaking + bananas falling
        sh = 0.0
        if tree_shake[0] <= t < tree_shake[1]:
            sh = t * 9
        prims += W.banana_tree(B2[0], B2[1], 2.5, 0, sway=sh)
        if 200.6 <= t < 204.0:
            for k in range(5):
                tk = 200.6 + 0.15 * k
                if t < tk:
                    continue
                u = min(1.0, (t - tk) / 0.45)
                gx, gz = B2[0] - 0.9 + 0.35 * k, B2[1] + 1.4 + 0.25 * (k % 2)
                if k == 2:
                    q = M.pose(201.0)
                    gx, gz = q['x'], q['z']
                p = (B2[0] + (gx - B2[0]) * u, 2.0 * (1 - u * u) + (1.35 if k == 2 and u >= 1 else 0.06) * (u * u), B2[1] + (gz - B2[1]) * u)
                if k == 2 and u >= 1:
                    p = (gx + 0.3, 0.06, gz + 0.3)
                prims += W.banana(p, rot_y(k) @ rot_z(u * 4), 1.0)
        # picnic: peels pile up in front of the fast eaters
        if 207.0 <= t < 212.0:
            for k, (x, z) in enumerate(((1.0, 0.45), (1.5, 0.5), (2.2, 0.55), (4.2, 0.6), (4.9, 0.5))):
                if t >= 207.0 + 0.5 * k:
                    prims += W.peel((x, 0.05, z), rot_x(1.4), 1.0)
        return prims, cast
    s.dyn(dyn)
    M.acc = [(a, b, (tuple(v) + ('muddy',)) if 68.2 <= a < 204.0 and 'muddy' not in v else v) for (a, b, v) in M.acc]

    # ---------------------------------------------------------------- music: one phase per story part (balafon + djembe palette)
    for (tm, mood, kw) in [(0.0, 'junglejam', dict(lib=False)),
                           (17.6, 'adventure', dict(lead='balafon', drums='djembe', lib=False)),
                           (33.0, 'happy', dict(lead='balafon', drums='djembe', lib='Toys Are Us')),
                           (52.0, 'silly', dict(lead='balafon', drums='djembe', lib=False)),
                           (72.4, 'tension', dict(lead='balafon', lib=False)),
                           (81.0, 'sneaky', dict(lead='balafon', lib='Sneaky Spelunking')),
                           (113.2, 'sad', dict(lead='balafon', lib=False)),
                           (117.0, 'sleepy', dict(lead='balafon', drums='none', lib=False)),
                           (131.0, 'silly', dict(lead='balafon', drums='djembe', key=2, lib=False)),
                           (146.0, 'sneaky', dict(lead='balafon', drums='djembe', lib=False)),
                           (158.2, 'chase', dict(lead='balafon', drums='djembe', lib=False)),
                           (164.6, 'tension', dict(lead='balafon', lib=False)),
                           (173.6, 'dreamy', dict(lead='balafon', lib='Ghibli Station')),
                           (184.4, 'happy', dict(lead='balafon', drums='djembe', key=-2, lib=False)),
                           (204.0, 'junglejam', dict(key=2, lib=False)),
                           (TD, 'party', dict(lead='balafon', drums='djembe', lib='Carousel Canoodle'))]:
        s.music(tm, mood, **kw)
    s.thumbnail(164.8, 'WHO TOOK IT?!', 'HE WAS RIGHT THERE!')
    return s
