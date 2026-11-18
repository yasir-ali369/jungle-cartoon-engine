"""3D EP004 - "How Did a Camel End Up in the Snow?"  (~4:12)

Cast (NEW, 2nd-generation style with lips): Dune the camel (main - a desert camel lost in the snow), Pebble the penguin (helper,
blue bobble hat + red scarf), Bruno the polar bear (ice-cream truck driver).
Places: snowy mountain road (morning) -> frozen lake with an ice-fishing hole -> deep-snow pine forest + sled hill (afternoon)
        -> igloo cafe with string lights at dusk (the parked ice-cream truck) -> inside the freezer -> the drive south ->
        desert oasis with palms + an ice-cream cart.
Signature sound: 'brrr' (teeth chattering). Palette: NEW lead ocarina + NEW drums 'frost' (snow steps + icy glass ticks), mood
'frosty'; the desert ending switches to a NEW oud lead.
Running gag: every time Dune gets warm, something makes him cold again - icicle on his nose + 'brrr'. Pay-off: home in the hot
desert he finally is warm ... bites his ice cream - brain freeze - the icicle pops out one last time.
Owner (2026-11-17): winter background, collisions (nobody passes through anything, bump sounds), lips on open mouths.

HOOK   0-20    the truck bumps, the back door flies open, a crate falls out, a CAMEL in sunglasses slides down the bank into a
               snowbank; the truck drives away; he runs, slips, the cold hits (brrr, icicle); his postcard = the goal: home.
LAKE   20-62   he slides helplessly over the frozen lake into Pebble the penguin (ice fishing) - the fish lands in his mouth;
               Pebble laughs at the icicle; the postcard -> Pebble knows that truck! scarf + hat for Dune; belly slide vs
               camel spin -> snowbank.
FOREST 62-108  deep snow (Dune sinks, Pebble walks on top), a pine dumps its snow on him, waddle lesson, he hugs a snowman for
               warmth (head falls on him), sled ride through the pines, jump, landing - the cafe lights below.
CAFE   108-170 the truck with the DESERT sign = his postcard!  Bruno comes out: hide - Dune behind a thin lamp post, he plays a
               statue, Bruno thinks it is an ice sculpture and leaves his hot cocoa in its hand; warm for a moment; sneak into
               the truck (hump bumps the lamp, stuck in the door); Bruno loads a box, closes, drives off (mid SUBSCRIBE).
FREEZER 170-181 Pebble loves it; Dune freezes into an ice block.
SOUTH  181-189 the drive all night -> the desert.
DESERT 189-246 the ice block slides out, melts in the sun - Dune is HOME; Pebble hops out: the sand burns, he sweats; shades +
               palm shade don't help -> he dives into the oasis pond (happy); goodbye hug, Pebble rides home in the freezer;
               Dune's ice cream: brain freeze, icicle, brrr - laugh. The End + subscribe.
"""
import math
import numpy as np
from engine3d.story3d import Story3D
from engine3d import world3d as W, winter3d as V
from engine3d.render import Ell, Cap, Camera, rot_y, rot_z, rot_x
from engine3d import cast3d

cast3d.LIPS = True

# ------------------------------------------------------------------ places (each set has its own x region)
LAKE = (60.0, 0.0)
LK = (61.0, -1.2, 5.6, 3.6)        # lake cx, cz, rx, rz
HOLE = (61.9, -0.7)
HUT = (65.2, -3.6)
FOR = (120.0, 0.0)
PINES = [(116.5, -3.5, 3.6), (119.0, -5.5, 4.0), (122.8, -3.8, 3.4), (125.5, -6.0, 4.2), (113.0, -1.5, 3.2), (115.6, 4.6, 3.0),
         (129.0, -3.0, 3.6), (131.5, -6.5, 3.2), (134.0, -1.6, 3.6), (137.0, -6.8, 3.0), (138.5, -2.8, 3.8), (141.0, -6.0, 3.2),
         (127.2, -7.0, 3.4), (145.5, -3.5, 3.4)]
DUMP_PINE = (119.8, 1.4, 3.4)      # the pine that drops its snow on Dune
SNOWMAN = (124.6, 0.2)
SLED0 = (127.6, -0.6)
CAFE = (180.0, 0.0)
IGLOO = (177.0, -4.6)
TRK = (183.2, -1.4)                # parked truck (faces +x); back door at x = TRK[0] - 2.15
BACK = (TRK[0] - 2.15, TRK[1])
SM1 = (178.2, 1.8)                 # cafe snowman
LP1 = (184.4, 2.3)                 # thin lamp post
LP2 = (175.0, 1.5)
FRZ = (300.0, 0.0)                 # inside the freezer box
DES = (250.0, 0.0)
DTRK = (252.0, 0.4)
OASIS = (246.0, -3.4, 2.0, 1.3)
PALM1 = (243.2, -0.6)
PALM2 = (249.0, -5.6)
CART = (256.6, 2.4)
SKY_FRZ = ((60, 110, 170), (150, 200, 235))


def road_static():
    o = V.mountains(0, 0) + V.road(-45, 45, 0.0)
    for (x, z, h, sd) in ((-12, -5.5, 3.6, 0), (-6, -7.5, 4.2, 1), (1, -5.0, 3.4, 2), (6, -8.0, 4.4, 0), (12, -5.5, 3.6, 1),
                          (-17, -8, 4.0, 2), (18, -7, 4.0, 0), (-12, 6.5, 3.4, 1), (2.5, 6.5, 3.2, 2), (9, 7.2, 3.6, 0),
                          (24, -6, 3.8, 1), (30, -8, 4.2, 2)):
        o += V.pine(x, z, h, seed=sd)
    o += V.snowbank(-6.4, 6.3, 1.6, 0.8, 0.55) + V.snowbank(-1.0, 2.6, 1.0, 0.5, 0.3) + V.snowbank(4.5, -2.6, 1.6, 0.6, 0.4)
    o += V.snowbank(-12.0, 2.8, 1.3, 0.6, 0.35)
    # a road sign: arrow + a little sun (the way south)
    o += [Cap((-1.6, 0, -1.9), (-1.6, 1.7, -1.9), 0.04, (90, 90, 96), 0.4),
          Ell((-1.6, 1.75, -1.85), np.diag([0.45, 0.22, 0.04]), (60, 140, 90), 0.3),
          Ell((-1.45, 1.75, -1.8), np.diag([0.1, 0.1, 0.02]), (255, 210, 60), 0.2)]
    return o


def lake_static():
    cx, cz = LAKE
    o = V.mountains(cx, cz) + V.lake(LK[0], LK[1], LK[2], LK[3]) + V.ice_hole(HOLE[0], HOLE[1]) + V.fishing_hut(HUT[0], HUT[1], 0.3)
    for (x, z, h, sd) in ((cx - 8, -6.5, 3.8, 0), (cx - 4, -7.6, 4.2, 1), (cx + 4, -7.8, 3.6, 2), (cx + 9, -6.4, 4.0, 0),
                          (cx + 12, -2.0, 3.4, 1), (cx - 10, -2.0, 3.6, 2), (cx - 11, 4.5, 3.2, 0), (cx + 12, 5.2, 3.4, 2)):
        o += V.pine(x, z, h, seed=sd)
    o += V.snowbank(cx + 7.2, 1.6, 1.4, 0.8, 0.55) + V.snowbank(cx - 7.5, 2.8, 1.3, 0.6, 0.3)
    return o


def forest_static():
    cx, cz = FOR
    o = V.mountains(cx, cz)
    for i, (x, z, h) in enumerate(PINES):
        o += V.pine(x, z, h, seed=i)
    o += V.snowbank(cx + 23.7, 2.0, 1.1, 0.7, 0.5) + V.snowbank(cx - 6, 2.0, 1.2, 0.6, 0.4)
    # the cafe far away at the bottom of the hill (glowing door, string lights) - seen from the landing
    o += V.igloo(cx + 40, -16, 2.4, yaw=-0.4, glow=True) + V.truck(cx + 45, -15.0, 0.0)
    o += V.string_lights((cx + 37, 2.4, -14), (cx + 43, 2.4, -13.0), n=10, sag=0.4)
    return o


def cafe_static():
    o = V.mountains(CAFE[0], CAFE[1]) + V.igloo(IGLOO[0], IGLOO[1], 2.4, yaw=0.35, glow=True)
    o += V.lamp(LP1[0], LP1[1]) + V.lamp(LP2[0], LP2[1])
    for (x, z, h, sd) in ((170, -6, 3.8, 0), (172.5, -9, 4.4, 1), (188.5, -7, 3.8, 2), (191, -4, 3.4, 0), (169, 3, 3.2, 1),
                          (193, 3.2, 3.4, 2), (186, -9.5, 4.2, 1)):
        o += V.pine(x, z, h, seed=sd)
    o += V.snowman(SM1[0], SM1[1], yaw=0.3) + V.snowbank(188, 2.5, 1.2, 0.6, 0.35)
    o += V.crate_box(186.6, 0.0, -3.2, 0.3, 0.9, (130, 200, 240)) + V.crate_box(187.4, 0.0, -2.6, -0.2, 0.8, (130, 200, 240))
    return o


def freezer_static():
    cx, cz = FRZ
    blue, blue2 = (150, 196, 230), (176, 214, 240)
    o = [Ell((cx, 1.3, cz - 1.9), np.diag([3.0, 1.6, 0.1]), blue, 0.4),            # back wall
         Ell((cx - 2.6, 1.3, cz), np.diag([0.1, 1.6, 2.4]), blue2, 0.4),            # side walls
         Ell((cx + 2.6, 1.3, cz), np.diag([0.1, 1.6, 2.4]), blue2, 0.4)]
    for k in range(4):                                                              # shelves with ice-cream boxes
        x = cx - 2.0 + 1.3 * k
        o += [Ell((x, 1.6, cz - 1.6), np.diag([0.55, 0.03, 0.3]), (220, 230, 240), 0.5)]
        o += V.crate_box(x - 0.18, 1.62, cz - 1.6, 0.0, 0.45, ((250, 180, 200), (250, 230, 160), (170, 220, 250))[k % 3])
        o += V.crate_box(x + 0.25, 1.62, cz - 1.6, 0.2, 0.4, ((170, 220, 250), (250, 180, 200), (250, 230, 160))[k % 3])
    for k in range(9):                                                              # icicles on the ceiling edge
        x = cx - 2.4 + 0.6 * k
        o.append(Cap((x, 2.85, cz - 1.75), (x, 2.45 - 0.1 * (k % 3), cz - 1.75), 0.05, (220, 240, 255), 0.9, r2=0.004))
    o += V.crate_box(cx + 1.6, 0.0, cz + 0.2, 0.4, 0.9, (130, 200, 240))
    return o


def desert_static():
    o = V.dunes(DES[0], DES[1]) + W.pond(OASIS[0], OASIS[1], OASIS[2], OASIS[3])
    o += V.palm(PALM1[0], PALM1[1], 3.4, 0.25) + V.palm(PALM2[0], PALM2[1], 3.8, -0.2) + V.palm(244.0, -6.4, 3.0, 0.3)
    o += V.palm(260.5, -5.5, 3.6, -0.25) + V.cactus(259.0, -1.0, 1.5) + V.cactus(238.0, 1.5, 1.2) + V.cart(CART[0], CART[1], -0.5)
    o += W.rock(262.0, 1.0, 0.6, 0.35, 0.5, (210, 170, 120)) + W.rock(240.0, -2.0, 0.5, 0.3, 0.4, (214, 176, 126))
    o += V.road(200, 300, 4.6, 1.4, (190, 160, 110))
    return o


def build():
    s = Story3D('How Did a Camel End Up in the Snow?', duration=252.6, seed=3004)
    s.collide = True
    s.cam_face = True
    SNOWG = dict(col=V.SNOW, patches=[])
    s.scene(0.0, sky=V.SKY_MORNING, sun=(-0.45, 0.65, 0.5), static=road_static, ground=SNOWG,
            casters=[((x, h * 0.55, z), h * 0.3) for (x, z, h) in ((1, -5.0, 3.4), (-12, 6.5, 3.4), (2.5, 6.5, 3.2))])
    s.scene(19.9, sky=V.SKY_LAKE, sun=(0.4, 0.7, 0.5), static=lake_static, ground=SNOWG, casters=[((HUT[0], 0.7, HUT[1]), 0.8)])
    s.scene(61.9, sky=V.SKY_AFTERNOON, sun=(0.55, 0.45, 0.55), static=forest_static, ground=SNOWG,
            casters=[((x, h * 0.5, z), h * 0.3) for (x, z, h) in PINES[:8]] + [((DUMP_PINE[0], 1.6, DUMP_PINE[1]), 1.0)],
            sun_col=(255, 226, 200))
    s.scene(107.9, sky=V.SKY_DUSK, sun=(-0.3, 0.5, 0.6), static=cafe_static, ground=dict(col=(214, 222, 246), patches=[]),
            casters=[((IGLOO[0], 1.0, IGLOO[1]), 2.0)], sun_col=(255, 200, 190), fog=0.03)
    s.scene(169.9, sky=SKY_FRZ, sun=(0.0, 1.0, 0.3), static=freezer_static, ground=dict(col=(190, 220, 240), patches=[]), casters=[])
    s.scene(180.9, sky=((30, 34, 80), (110, 100, 160)), sun=(-0.3, 0.6, 0.6), static=road_static,
            ground=dict(col=(196, 206, 236), patches=[]), casters=[], sun_col=(200, 210, 255), fog=0.035)
    s.scene(184.9, sky=V.SKY_DESERT, sun=(0.35, 0.8, 0.45), static=desert_static,
            ground=dict(col=V.SAND, patches=[(DTRK[0] - 3.0, DTRK[1], 1.6, (226, 188, 120))]),
            casters=[((PALM1[0] + 0.8, 3.2, PALM1[1]), 1.2), ((PALM2[0] - 0.7, 3.6, PALM2[1]), 1.2)], sun_col=(255, 236, 200))

    DUN = s.add('dune', 'dune', x=-7.2, y=0.15, z=1.4, sit=1.0, acc=('shades', 'coneR'))
    PEB = s.add('pebble', 'pebble', x=HOLE[0] - 0.85, y=0.0, z=HOLE[1] + 0.25, yaw=1.4, acc=('scarf', 'rodR'))
    BRU = s.add('bruno', 'bruno', x=IGLOO[0] + 0.9, y=0.0, z=IGLOO[1] + 2.4, yaw=0.3, acc=('mugR',))
    DUN.hide(0.0, 1.95)
    PEB.hide(0.0, 19.9)
    BRU.hide(0.0, 117.0)

    VOICE = {'dune': dict(shock='gasp', angry='grumble', grumpy='grumble', happy='camelgroan', grin='camelgroan', proud='tada',
                          laugh='laugh', sad='aww', worried='ooh', scared='eek', sneaky='tick', determined='hmm', love='aww',
                          relieved='aww', strain='stretch', yawn='yawn'),
             'pebble': dict(shock='gasp', angry='pengpeep', grumpy='pengpeep', happy='pengpeep', grin='giggle', proud='tada',
                            laugh='giggle', sad='aww', worried='ooh', scared='eek', sneaky='tick', determined='hmm', love='aww',
                            relieved='aww'),
             'bruno': dict(shock='gasp', angry='grumble', grumpy='grumble', happy='hmm', grin='laugh', laugh='laugh', sad='aww',
                           worried='hmm', scared='eek', yawn='yawn', love='aww', proud='tada', determined='hmm', sleepy='yawn')}
    ACC = {'dune': ['shades', 'coneR'], 'pebble': ['scarf', 'rodR'], 'bruno': ['mugR']}

    def acc(a, t, add=(), rem=()):
        cur = ACC[a.kind]
        for r in rem:
            if r in cur:
                cur.remove(r)
        for x in add:
            if x not in cur:
                cur.append(x)
        a.set(t, 0.01, acc=tuple(cur))

    def X(a, t, name, gain=0.8, snd=None, dur=0.2, **kw):
        """expression + its sound, always together (owner's rule)"""
        a.expr(t, name, dur, **kw)
        sn = snd if snd is not None else VOICE[a.kind].get(name)
        if sn:
            s.sfx(t + 0.05, sn, gain)
        return a

    def ffall(a, t0, y0, y1=0.0, dur=0.3, land='thump', **extra):
        a.drive(t0, t0 + dur, lambda t: dict(y=y0 + (y1 - y0) * ((t - t0) / dur) ** 2, **extra))
        a.set(t0 + dur, 0.01, y=y1)
        s.sfx(t0, 'whoosh_down', 0.6)
        s.sfx(t0 + dur, land, 0.9)
        a.squash(t0 + dur, 0.75, 0.35)

    def dizzy(a, t0, dur=1.5):
        a.osc_add(t0, t0 + dur, 'head_roll', 0.3, 11.0).osc_add(t0, t0 + dur, 'head_turn', 0.3, 11.0)
        a.expr(t0, 'worried', 0.1, eyes_big=1.15, pupil=0.7)
        a.look(t0, ((0.7, 0.0), (-0.7, 0.0)), 0.1)
        a.look(t0 + dur, (0.0, 0.0), 0.2)
        s.stars(t0, t0 + dur, a.name)
        s.sfx(t0 + 0.05, 'dizzy', 0.7)

    puffs = []                 # (t, x, z, big, y)

    def brrr(t, dur=1.4, ice=True, gain=0.9):
        """the running gag: shiver + teeth chatter + (icicle grows on the nose)"""
        DUN.shake(t, t + dur, 0.025, 26)
        DUN.osc_add(t, t + dur, 'mouth', 0.12, 18.0)
        s.sfx(t, 'brrr', gain)
        if ice:
            acc(DUN, t + 0.3, add=('icicle',))
            s.sfx(t + 0.3, 'freeze', 0.6)

    def fixed(t, pos, look, fov=48, pos2=None, look2=None):
        kw = dict(pos=pos, look=look, fov=fov)
        if pos2 is not None:
            kw['pos2'] = pos2
        if look2 is not None:
            kw['look2'] = look2
        s.shot(t, 'fixed', **kw)

    # ---------------------------------------------------------------- icons (picture thought bubbles)
    SKYI = ((236, 214, 180), (252, 240, 220))

    def icon_home():
        pr = [Ell((0, 0.0, 0), np.diag([60, 0.02, 60]), V.SAND, 0.05)] + V.dunes(0, -15) + V.palm(-1.0, -1.0, 2.0, 0.2)
        pr += V.palm(1.6, -1.6, 2.4, -0.2)
        pr += cast3d.dune(dict(x=0.3, y=0, z=0.3, yaw=0.3, smile=1.0, acc=('shades',)))
        pr += [Ell((2.6, 3.0, -3.0), np.eye(3) * 0.6, (255, 210, 60), 0.0, None, True)]
        return pr, Camera((0.5, 1.6, 5.2), (0.3, 1.1, 0), 50), V.SKY_DESERT

    def icon_truck():
        pr = [Ell((0, 0.0, 0), np.diag([60, 0.02, 60]), (214, 222, 246), 0.05)] + V.truck(0, 0, 0.0) + V.igloo(-4.2, -1.5, 1.8, yaw=0.5, glow=True)
        return pr, Camera((-0.5, 2.6, 8.5), (-1.0, 1.2, 0), 48), V.SKY_DUSK

    def icon_plan():
        pr = [Ell((0, 0.0, 0), np.diag([60, 0.02, 60]), (214, 222, 246), 0.05)] + V.truck(0, 0, 0.0, door=1.0)
        pr += cast3d.pebble(dict(x=-2.9, y=0.0, z=-0.6, yaw=1.2, smile=1.0, mouth=0.4, armR=(1.45, 1.0), acc=('nohat',)))
        pr += cast3d.dune(dict(x=-3.6, y=0.0, z=-1.4, yaw=1.0, smile=1.0, acc=('scarf', 'pebhat')))
        return pr, Camera((-7.6, 1.9, -4.6), (-2.6, 1.0, -0.4), 46), V.SKY_DUSK

    for k, fn in (('home', icon_home), ('truck', icon_truck), ('plan', icon_plan)):
        s.icon(k, fn)

    # ================================================================ A: HOOK on the mountain road (0 - 20)
    truck_x = lambda t: -16.0 + 7.0 * t
    door_open = 1.25
    crate_fly = (1.45, 1.95)
    fixed(0.0, (-17.5, 2.0, 8.5), (-13.0, 1.3, 0.0), 50, pos2=(-9.5, 2.0, 8.5), look2=(-6.0, 1.2, 0.0))
    s.title(0.4, 3.9, 'A Camel in the Snow?!')
    s.sfx(0.0, 'engine', 0.7)
    s.sfx(1.2, 'boing', 0.5)
    s.sfx(1.22, 'clang', 0.5)
    s.sfx(door_open, 'creak', 0.6)
    s.sfx(1.45, 'whoosh', 0.6)
    s.sfx(1.95, 'crash', 0.9)
    puffs.append((1.95, -7.2, 1.4, 1.0, 0.1))
    fixed(1.9, (-3.6, 1.4, 6.8), (-7.0, 0.6, 2.6), 52)
    # Dune bursts out of the crate sitting on its lid, sunglasses on, ice cream in hand
    X(DUN, 1.95, 'shock', 1.0, eyes_big=1.3, pupil=0.6)
    DUN.arms(1.95, 'up', 0.1)

    def lid_slide(t):
        u = (t - 2.25) / 1.35
        return dict(x=-7.2 + 0.8 * u, z=1.4 + 3.75 * u, yaw=4 * math.pi * u * u, y=0.15)
    DUN.drive(2.25, 3.6, lid_slide)
    DUN.place(3.6, -6.4, 5.15, y=0.0, yaw=0.0)
    s.sfx(2.25, 'bellyslide', 0.8)
    s.sfx(2.4, 'camelgroan', 0.8)
    s.sfx(3.6, 'thump', 0.9)
    s.sfx(3.62, 'snowcrunch', 0.9)
    s.touch(3.4, 4.0, 'dune')
    puffs.append((3.6, -6.4, 5.7, 1.5, 0.3))
    acc(DUN, 3.62, add=('snowcov',), rem=('coneR',))
    cone_fly = (3.6, 4.4)
    DUN.arms(3.62, 'down', 0.3)
    dizzy(DUN, 3.75, 1.0)
    s.shot(3.6, 'medium', ['dune'], ang=10, zoom=1.0)
    # the truck drives away without him
    fixed(4.75, (-8.6, 1.8, 7.8), (0.0, 1.0, 1.5), 54)
    DUN.shake(4.8, 5.1, 0.05, 30)
    puffs.append((4.85, -6.4, 5.15, 0.6, 1.4))
    acc(DUN, 4.9, rem=('snowcov',))
    s.sfx(4.85, 'snowcrunch', 0.6)
    DUN.face(4.9, 2.0, 0.25)
    X(DUN, 5.0, 'shock', 1.0, eyes_big=1.3, pupil=0.6)
    s.sfx(5.1, 'engine', 0.4)
    DUN.set(5.3, 0.25, sit=0.0)
    DUN.walk(5.6, 7.0, (-1.4, 1.0), 'dash')
    DUN.arms(5.6, 'up', 0.2)
    X(DUN, 5.6, 'worried', 0.7, snd='camelgroan')
    s.shot(5.5, 'medium', ['dune'], ang=-55, zoom=1.15)
    # slips on the icy road
    s.sfx(7.0, 'skate', 0.7)
    DUN.drive(7.0, 7.35, lambda t: dict(roll=0.5 * math.sin((t - 7.0) / 0.35 * math.pi), lean=-0.3 * (t - 7.0) / 0.35))
    DUN.set(7.35, 0.01, lean=0.0, roll=0.0)
    ffall(DUN, 7.35, 0.0, 0.0, 0.2)
    DUN.set(7.4, 0.15, sit=1.0)
    X(DUN, 7.4, 'scared', 0.6, snd='eek')
    DUN.arms(7.4, 'out', 0.2)
    fixed(7.0, (1.8, 1.0, 4.8), (-1.3, 0.7, 0.9), 46)
    # the cold hits him: shiver, frost, icicle
    DUN.face(8.0, 0.0, 0.3)
    DUN.arms(8.0, 'hold_front', 0.3)
    X(DUN, 8.2, 'worried', 0.6, snd='ooh', eyes_big=1.2)
    brrr(8.4, 1.6)
    acc(DUN, 8.6, add=('frosty',))
    s.shot(8.0, 'close', ['dune'], ang=8, zoom=0.95)
    X(DUN, 10.1, 'shock', 0.9, eyes_big=1.35, pupil=0.55)
    DUN.look(10.1, ((0.25, -0.5), (-0.25, -0.5)))          # cross-eyed look at the icicle
    s.shot(10.0, 'close', ['dune'], ang=-15, zoom=0.82)
    # the goal: his postcard of home
    DUN.look(11.2, (0.0, 0.0))
    acc(DUN, 11.3, add=('postcardR',))
    DUN.arms(11.3, ((0.4, 0.0), (1.3, 1.25)), 0.35)
    X(DUN, 11.5, 'sad', 0.7)
    DUN.set(11.5, 0.3, head_nod=0.25)
    s.bubble(11.8, 15.0, 'dune', 'home')
    s.shot(11.2, 'medium', ['dune'], ang=-20, zoom=1.1)
    s.sfx(11.9, 'sparkle', 0.4)
    # determined: follow the tyre tracks
    DUN.set(15.2, 0.3, head_nod=0.0)
    acc(DUN, 15.3, rem=('postcardR',))
    DUN.arms(15.3, 'down', 0.3)
    DUN.set(15.4, 0.3, sit=0.0)
    X(DUN, 15.6, 'determined', 0.7)
    DUN.face(15.6, 1.57, 0.3)
    fixed(15.2, (1.6, 1.5, 4.6), (-1.4, 1.0, 1.1), 50)
    DUN.walk(16.4, 19.6, (3.0, 1.4), 'tiptoe')
    for k in range(7):
        s.sfx(16.5 + 0.45 * k, 'snowcrunch', 0.4)
    brrr(17.6, 1.0, ice=False, gain=0.6)
    fixed(17.0, (4.6, 1.5, 4.4), (0.6, 1.0, 1.2), 50, pos2=(6.4, 1.5, 4.2), look2=(2.8, 1.0, 1.3))
    s.fade(19.9, 0.7)

    # ================================================================ B: the frozen lake (20 - 62)
    LX, LZ = LAKE
    DUN.place(20.0, LX - 7.4, 0.7, yaw=1.57)
    acc(DUN, 20.0, rem=('frosty',))
    PEB.arms(20.0, ((0.4, 0.0), (1.1, 1.0)), 0.01)
    X(PEB, 20.1, 'happy', 0.4, snd='')
    PEB.osc_add(20.0, 24.0, 'head_roll', 0.08, 3.0)
    fixed(20.0, (LX - 4.0, 2.6, 7.6), (LX - 0.5, 0.6, -0.4), 54)
    s.sfx(20.3, 'pengpeep', 0.5)
    DUN.walk(20.2, 22.4, (LX - 5.6, 0.6), 'tiptoe')
    for k in range(4):
        s.sfx(20.4 + 0.5 * k, 'snowcrunch', 0.35)
    # onto the ice: legs slide away
    s.shot(22.4, 'medium', ['dune'], ang=40, zoom=1.15)
    X(DUN, 22.6, 'worried', 0.7, snd='ooh', eyes_big=1.2)
    DUN.arms(22.8, 'out', 0.2)

    def ice_slide(t):
        u = (t - 23.0) / 2.4
        x = LX - 5.6 + (HOLE[0] - 1.65 - (LX - 5.6)) * u
        return dict(x=x, z=0.6 - 0.6 * u, roll=0.22 * math.sin(t * 9), walk=t * 14, walk_amp=0.8)
    DUN.drive(23.0, 25.4, ice_slide)
    DUN.place(25.4, HOLE[0] - 1.65, 0.0, yaw=1.57)
    s.sfx(23.0, 'skate', 0.8)
    s.sfx(23.6, 'camelgroan', 0.7)
    fixed(23.0, (LX - 3.0, 1.5, 6.2), (LX - 2.0, 0.8, 0.0), 56, pos2=(LX + 0.6, 1.5, 6.0), look2=(LX + 0.2, 0.8, -0.2))
    # Pebble catches a fish at the same moment
    PEB.set(24.0, 0.15, armR=(1.6, 1.0))
    s.sfx(24.0, 'twang', 0.5)
    acc(PEB, 24.5, add=('fishR',))
    s.sfx(24.5, 'splash', 0.4)
    X(PEB, 24.6, 'happy', 0.6)
    # BONK - the camel slides into the penguin; the fish flies into Dune's mouth
    s.touch(25.2, 26.4, 'dune', 'pebble')
    s.sfx(25.4, 'bonk', 1.0)
    acc(PEB, 25.4, rem=('fishR', 'rodR'))
    PEB.jump(25.4, 26.2, (HOLE[0] + 1.4, HOLE[1] + 1.6), 0.9)
    PEB.drive(25.4, 26.2, lambda t: dict(roll=2 * math.pi * (t - 25.4) / 0.8))
    X(PEB, 25.45, 'shock', 0.8)
    ffall(DUN, 25.45, 0.0, 0.0, 0.15)
    DUN.set(25.5, 0.15, sit=1.0)
    X(DUN, 25.5, 'shock', 0.6, snd='', mouth=0.9)
    fish_fly = (25.4, 26.3)
    s.shot(25.3, 'full', ['dune', 'pebble'], ang=20, zoom=1.0)
    s.sfx(26.2, 'thump', 0.6)
    PEB.set(26.2, 0.15, sit=1.0)
    s.sfx(26.35, 'gulp', 0.8)
    DUN.set(26.35, 0.1, mouth=0.0, puff=1.0)
    s.shot(26.3, 'close', ['dune'], ang=10, zoom=0.9)
    X(DUN, 26.9, 'grumpy', 0.6, snd='grumble', eyes_big=1.25)
    DUN.set(27.4, 0.1, puff=0.0, mouth=0.8)
    s.sfx(27.4, 'pop', 0.7)
    fish_spit = (27.4, 28.0)
    s.sfx(28.0, 'splash', 0.6)
    X(DUN, 27.7, 'relieved', 0.5)
    # Pebble is angry ... then laughs at the icicle
    PEB.set(28.2, 0.2, sit=0.0)
    X(PEB, 28.3, 'angry', 0.8)
    PEB.walk(28.5, 29.6, (HOLE[0] - 0.6, 0.85), 'waddle')
    PEB.arms(29.6, 'hips', 0.2)
    s.shot(28.3, 'medium', ['pebble'], ang=0, zoom=1.2)
    X(DUN, 29.8, 'worried', 0.6, snd='ooh')
    DUN.face(29.8, 1.9, 0.3)
    brrr(30.4, 1.2)
    s.shot(29.8, 'close', ['dune'], ang=-25, zoom=0.95)
    PEB.arms(31.4, ((0.35, 0.0), (1.5, 1.2)), 0.2)
    X(PEB, 31.5, 'laugh', 0.9)
    PEB.laugh(31.5, 33.0, 11.0)
    PEB.osc_add(31.5, 33.0, 'lean', 0.12, 10.0)
    fixed(31.4, (60.9, 1.3, 3.8), (60.8, 0.75, 0.4), 50)
    # the postcard: Pebble knows that truck!
    acc(DUN, 33.2, add=('postcardR',))
    DUN.set(33.0, 0.3, sit=0.0)
    DUN.arms(33.3, 'offer', 0.3)
    DUN.face(33.3, 1.3, 0.3)
    X(DUN, 33.4, 'sad', 0.6)
    PEB.arms(33.2, 'down', 0.3)
    X(PEB, 33.6, 'determined', 0.6, snd='hmm')
    PEB.set(33.6, 0.3, lean=0.25)
    s.shot(33.2, 'medium', ['dune', 'pebble'], ang=30, zoom=1.0)
    s.bubble(34.4, 37.4, 'pebble', 'truck')
    PEB.set(37.4, 0.3, lean=0.0)
    X(PEB, 37.5, 'happy', 0.8)
    PEB.arms(37.6, 'point', 0.2)
    PEB.face(37.6, 1.57, 0.3)
    s.shot(37.4, 'medium', ['pebble'], ang=-20, zoom=1.15)
    acc(DUN, 38.2, rem=('postcardR',))
    DUN.arms(38.2, 'cheer', 0.2)
    X(DUN, 38.2, 'happy', 0.9)
    DUN.jump(38.5, 39.0, None, 0.35)
    s.sfx(39.0, 'thump', 0.4)
    s.shot(38.2, 'medium', ['dune'], ang=10, zoom=1.15)
    DUN.arms(39.3, 'hold_front', 0.3)
    brrr(39.3, 1.0, ice=False, gain=0.6)
    # Pebble gives his scarf and his hat
    PEB.face(39.6, -1.4, 0.3)
    PEB.arms(39.8, 'offer', 0.3)
    acc(PEB, 40.0, rem=('scarf',))
    s.shot(39.6, 'full', ['pebble', 'dune'], ang=20, zoom=0.95)
    s.sfx(40.2, 'zip', 0.5)
    acc(DUN, 40.6, add=('scarf',))
    X(DUN, 40.7, 'love', 0.7)
    PEB.arms(40.8, 'down', 0.2)
    DUN.set(41.4, 0.4, lean=0.45, head_nod=0.3)
    s.touch(41.0, 43.0, 'dune', 'pebble')
    PEB.jump(41.6, 42.2, None, 0.45)
    PEB.arms(41.6, 'up', 0.15)
    s.sfx(41.6, 'boing', 0.4)
    acc(PEB, 42.0, add=('nohat',))
    acc(DUN, 42.0, add=('pebhat',))
    s.sfx(42.0, 'pop', 0.5)
    fixed(41.4, (61.0, 1.3, 3.9), (60.8, 1.0, 0.4), 48)
    DUN.set(42.4, 0.3, lean=0.0, head_nod=0.0)
    X(DUN, 42.6, 'grin', 0.8)
    acc(DUN, 42.6, rem=('icicle',))
    s.sfx(42.6, 'thaw', 0.4)
    PEB.arms(42.6, 'down', 0.2)
    X(PEB, 42.8, 'proud', 0.6)
    s.shot(42.6, 'medium', ['dune', 'pebble'], ang=0, zoom=1.0)
    # follow me! belly slide vs camel spin
    PEB.face(44.0, 1.4, 0.3)
    PEB.arms(44.0, ((1.2, -0.4), (1.2, -0.4)), 0.2)
    X(PEB, 44.0, 'grin', 0.6)
    PEB.set(44.4, 0.3, lean=1.4, y=-0.06)
    s.sfx(44.6, 'bellyslide', 0.9)
    s.sfx(44.7, 'pengpeep', 0.6)
    PEB.walk(44.7, 47.0, (LX + 5.6, 1.2), 'walk', face=False)
    PEB.set(44.7, 0.01, walk_amp=0.0)
    fixed(44.0, (LX + 1.0, 1.4, 5.6), (LX + 1.0, 0.4, 0.5), 56, pos2=(LX + 4.8, 1.4, 5.6), look2=(LX + 4.8, 0.4, 0.8))
    PEB.set(47.0, 0.3, lean=0.0, y=0.0)
    PEB.face(47.2, -1.57, 0.3)
    X(PEB, 47.4, 'happy', 0.6)
    PEB.arms(47.4, 'wave', 0.2)
    s.shot(47.0, 'medium', ['pebble'], ang=0, zoom=1.2)
    # Dune tries: run-up, dive ... sits and spins across the lake into the snowbank
    DUN.face(48.0, 1.45, 0.25)
    X(DUN, 48.0, 'determined', 0.7)
    DUN.walk(48.3, 49.0, (LX - 0.4, 0.5), 'dash')
    s.shot(48.0, 'medium', ['dune'], ang=-40, zoom=1.2)
    DUN.jump(49.0, 49.4, (LX + 0.3, 0.6), 0.5)
    s.sfx(49.0, 'whoosh', 0.6)
    DUN.set(49.4, 0.1, sit=1.0)
    s.sfx(49.4, 'thump', 0.7)

    def spin_slide(t):
        u = (t - 49.4) / 2.9
        return dict(x=LX + 0.3 + (LX + 6.3 - LX - 0.3) * u, z=0.6 + 1.0 * u, yaw=1.45 + 8 * math.pi * u * (1 - 0.4 * u))
    DUN.drive(49.4, 52.3, spin_slide)
    DUN.place(52.3, LX + 6.3, 1.6, yaw=-1.0)
    s.sfx(49.5, 'skate', 0.8)
    X(DUN, 49.5, 'scared', 0.9, snd='camelgroan', eyes_big=1.3)
    DUN.arms(49.5, 'up', 0.2)
    fixed(49.4, (LX + 2.0, 1.3, 6.0), (LX + 2.0, 0.6, 1.0), 54, pos2=(LX + 4.8, 1.3, 6.0), look2=(LX + 5.4, 0.6, 1.4))
    s.touch(51.8, 53.0, 'dune')
    s.sfx(52.3, 'crash', 0.8)
    s.sfx(52.32, 'snowcrunch', 0.9)
    puffs.append((52.3, LX + 6.9, 1.7, 1.6, 0.3))
    acc(DUN, 52.35, add=('snowcov',))
    DUN.arms(52.35, 'down', 0.3)
    dizzy(DUN, 52.5, 1.3)
    s.shot(52.4, 'close', ['dune'], ang=-10, zoom=1.0)
    PEB.walk(52.6, 53.9, (LX + 5.6, 2.45), 'waddle')
    X(PEB, 53.9, 'laugh', 0.8)
    PEB.laugh(53.9, 55.2, 11.0)
    s.shot(53.9, 'medium', ['pebble', 'dune'], ang=-30, zoom=1.0)
    # get up, shake the snow off, and off to the forest
    DUN.set(55.4, 0.3, sit=0.0)
    DUN.shake(55.6, 56.0, 0.05, 30)
    puffs.append((55.65, LX + 6.3, 1.6, 0.6, 1.4))
    acc(DUN, 55.8, rem=('snowcov',))
    s.sfx(55.65, 'snowcrunch', 0.6)
    brrr(56.2, 1.1, ice=False, gain=0.6)
    s.shot(55.4, 'full', ['dune', 'pebble'], ang=10, zoom=1.0)
    PEB.walk(57.0, 61.6, (LX + 11.5, 3.8), 'waddle')
    DUN.walk(57.4, 61.6, (LX + 10.4, 3.0), 'tiptoe')
    fixed(57.2, (LX + 4.0, 1.8, 8.4), (LX + 7.0, 0.8, 2.4), 52, pos2=(LX + 7.0, 1.8, 8.4), look2=(LX + 9.6, 0.8, 3.0))
    s.fade(61.9, 0.7)

    # ================================================================ C: the snowy forest + sled hill (62 - 108)
    FX, FZ = FOR
    DUN.place(62.0, FX - 9.0, 1.2, y=-0.32, yaw=1.45)
    PEB.place(62.0, FX - 7.8, 1.5, yaw=1.45)
    s.caption(62.4, 65.0, 'Deep snow...')
    fixed(62.0, (FX - 4.2, 2.4, 7.4), (FX - 7.4, 0.8, 1.0), 54)
    PEB.walk(62.2, 65.0, (FX - 4.6, 1.8), 'waddle')
    DUN.walk(62.2, 65.0, (FX - 6.2, 1.2), 'stomp')
    for k in range(5):
        s.sfx(62.4 + 0.55 * k, 'step_heavy', 0.45)
        s.sfx(62.45 + 0.55 * k, 'snowcrunch', 0.5)
    X(DUN, 63.2, 'strain', 0.6)
    # stuck! pull - pop - bump into the pine - the snow dumps on him
    DUN.set(65.0, 0.2, y=-0.42)
    X(DUN, 65.2, 'worried', 0.7, snd='ooh', eyes_big=1.2)
    DUN.shake(65.4, 66.8, 0.03, 14)
    s.sfx(65.6, 'stretch', 0.6)
    s.shot(65.0, 'medium', ['dune'], ang=-30, zoom=1.15)
    PEB.walk(65.4, 66.2, (FX - 5.4, 1.65), 'waddle')
    PEB.arms(66.3, 'push', 0.2)
    s.touch(66.2, 67.6, 'dune', 'pebble')
    X(PEB, 66.4, 'strain', 0.5, snd='hmm')
    s.sfx(67.0, 'pop', 0.9)
    DUN.jump(67.0, 67.6, (DUMP_PINE[0] - 0.3, DUMP_PINE[1] + 1.0), 0.6, y1=0.0)
    s.sfx(67.0, 'whoosh', 0.5)
    s.touch(67.0, 74.0, 'dune')
    s.sfx(67.6, 'bonk', 1.0)
    X(DUN, 67.6, 'shock', 0.6, snd='', eyes_big=1.3)
    DUN.set(67.65, 0.15, sit=1.0)
    pine_shake = 67.6
    snow_dump = (68.1, 68.6)
    s.sfx(68.1, 'snowfall', 0.9)
    acc(DUN, 68.55, add=('snowcov', 'frosty'))
    puffs.append((68.55, DUMP_PINE[0] - 0.3, DUMP_PINE[1] + 1.0, 1.4, 0.4))
    s.sfx(68.55, 'thump', 0.7)
    fixed(67.0, (122.6, 1.6, 5.8), (119.4, 1.4, 2.4), 52)
    brrr(69.2, 1.3)
    s.shot(69.0, 'close', ['dune'], ang=-10, zoom=0.95)
    PEB.arms(70.2, 'facepalm', 0.2)
    X(PEB, 70.3, 'grumpy', 0.5, snd='hmm')
    s.shot(70.2, 'medium', ['pebble'], ang=-20, zoom=1.2)
    # the penguin waddle lesson: small steps on top of the snow
    DUN.set(71.6, 0.3, sit=0.0)
    acc(DUN, 71.7, rem=('snowcov',))
    puffs.append((71.7, DUMP_PINE[0] - 0.3, DUMP_PINE[1] + 1.0, 0.5, 1.4))
    PEB.arms(71.8, ((1.2, -0.4), (1.2, -0.4)), 0.2)
    X(PEB, 72.0, 'proud', 0.6)
    PEB.walk(72.1, 74.0, (FX - 1.8, 2.3), 'waddle')
    fixed(71.8, (121.6, 1.5, 6.4), (119.6, 0.9, 2.4), 52)
    DUN.arms(73.2, ((1.2, -0.4), (1.2, -0.4)), 0.3)
    X(DUN, 73.3, 'determined', 0.6)
    DUN.walk(73.6, 76.6, (FX + 1.4, 2.5), 'waddle')
    for k in range(6):
        s.sfx(73.8 + 0.5 * k, 'snowcrunch', 0.35)
    s.sfx(74.5, 'giggle', 0.5)
    s.shot(74.0, 'medium', ['dune'], ang=-60, zoom=1.2)
    X(DUN, 75.5, 'grin', 0.7)
    PEB.walk(74.2, 76.4, (FX + 2.4, 2.3), 'waddle')
    # a snowman! cold camel thinks: a hug will warm us both
    DUN.arms(76.6, 'down', 0.2)
    DUN.face(76.6, 1.9, 0.3)
    X(DUN, 76.8, 'love', 0.7)
    s.shot(76.6, 'medium', ['dune'], ang=10, zoom=1.15)
    DUN.walk(77.6, 78.8, (SNOWMAN[0] - 0.85, SNOWMAN[1] + 0.25), 'walk')
    s.touch(78.4, 81.6, 'dune')
    DUN.arms(78.9, 'hold_front', 0.3)
    DUN.set(78.9, 0.3, lean=0.25)
    s.sfx(79.2, 'aww', 0.6)
    fixed(78.6, (SNOWMAN[0] + 0.4, 1.5, 3.6), (SNOWMAN[0] - 0.5, 1.1, 0.3), 50)
    head_fall = (79.8, 80.3)
    s.sfx(79.8, 'whoosh_down', 0.5)
    s.sfx(80.3, 'thump', 0.8)
    acc(DUN, 80.3, add=('snowcov',))
    puffs.append((80.3, SNOWMAN[0] - 0.85, SNOWMAN[1] + 0.25, 0.8, 1.8))
    DUN.squash(80.3, 0.8, 0.35)
    DUN.set(80.4, 0.2, lean=0.0)
    X(DUN, 80.5, 'shock', 0.6, snd='', eyes_big=1.3, pupil=0.6)
    brrr(81.0, 1.1)
    s.shot(80.5, 'close', ['dune'], ang=-5, zoom=0.92)
    PEB.face(81.0, -1.2, 0.3)
    X(PEB, 81.2, 'laugh', 0.9)
    PEB.laugh(81.2, 82.8, 11.0)
    s.shot(81.8, 'medium', ['pebble'], ang=0, zoom=1.2)
    # the sled
    acc(DUN, 83.2, rem=('snowcov',))
    DUN.shake(83.0, 83.3, 0.05, 30)
    puffs.append((83.05, SNOWMAN[0] - 0.85, SNOWMAN[1] + 0.25, 0.4, 1.6))
    PEB.face(83.0, 1.2, 0.3)
    X(PEB, 83.2, 'happy', 0.7)
    PEB.walk(83.4, 84.6, (SLED0[0] - 0.5, SLED0[1] + 0.9), 'waddle')
    PEB.arms(84.7, 'push', 0.2)
    sled_drag = (84.8, 86.2)
    PEB.walk(84.8, 86.2, (SLED0[0] + 0.2, SLED0[1] + 1.5), 'waddle', face=False)
    s.sfx(84.9, 'scratch', 0.5)
    s.shot(83.2, 'full', ['pebble'], ang=-30, zoom=1.1)
    DUN.walk(84.6, 86.4, (SLED0[0] - 1.0, SLED0[1] + 1.6), 'walk')
    X(DUN, 86.4, 'worried', 0.6, snd='ooh')
    # both hop on
    SLED_A = (SLED0[0] + 0.5, SLED0[1] + 1.6)
    s.touch(86.4, 101.0, 'dune', 'pebble')
    PEB.jump(86.8, 87.2, (SLED_A[0] + 0.35, SLED_A[1]), 0.3, y1=0.24)
    PEB.face(86.8, 1.57, 0.2)
    PEB.set(87.2, 0.15, sit=1.0)
    DUN.jump(87.3, 87.8, (SLED_A[0] - 0.3, SLED_A[1]), 0.4, y1=0.24)
    DUN.face(87.3, 1.57, 0.2)
    DUN.set(87.8, 0.15, sit=1.0)
    s.sfx(87.8, 'thump', 0.5)
    PEB.arms(87.9, 'push', 0.2)
    DUN.arms(87.9, 'hold_front', 0.2)
    s.shot(86.8, 'full', ['dune', 'pebble'], ang=-20, zoom=1.0)
    X(PEB, 88.2, 'grin', 0.6)
    X(DUN, 88.4, 'scared', 0.6, snd='eek')
    # the ride (path bends AROUND the pines), a bump, a jump, landing in the snowbank
    RIDE = [(SLED_A[0], SLED_A[1]), (130.2, 0.6), (132.4, -0.2), (134.8, 0.9), (136.6, 0.4), (138.6, 1.2), (140.4, 1.0), (142.2, 1.4)]
    R0, R1 = 88.6, 96.2
    seg = np.array(RIDE, float)
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(seg, axis=0), axis=1))])

    def ride_pos(t):
        u = max(0.0, min(1.0, (t - R0) / (R1 - R0)))
        u = u * (0.75 + 0.25 * u)
        d = cum[-1] * min(1.0, u)
        i = int(np.searchsorted(cum, d, 'right') - 1)
        i = min(i, len(seg) - 2)
        f = (d - cum[i]) / max(1e-6, cum[i + 1] - cum[i])
        p = seg[i] + (seg[i + 1] - seg[i]) * f
        dv = seg[i + 1] - seg[i]
        return p, math.atan2(dv[0], dv[1])

    JUMP = (94.7, 95.95)

    def ride_y(t):
        if JUMP[0] <= t < JUMP[1]:
            u = (t - JUMP[0]) / (JUMP[1] - JUMP[0])
            return 1.6 * 4 * u * (1 - u)
        return 0.0

    def ride_fn(off):
        def f(t):
            p, yw = ride_pos(t)
            sd = np.array([math.cos(yw), -math.sin(yw)])
            fw = np.array([math.sin(yw), math.cos(yw)])
            q = p + fw * off
            return dict(x=q[0], z=q[1], yaw=yw, y=0.24 + ride_y(t), roll=-0.15 * math.sin(t * 2.2))
        return f
    DUN.drive(R0, R1, ride_fn(-0.3))
    PEB.drive(R0, R1, ride_fn(0.35))
    s.sfx(R0, 'whee', 0.8)
    s.sfx(R0 + 0.1, 'bellyslide', 0.7)
    s.sfx(91.0, 'bellyslide', 0.6)
    s.sfx(93.0, 'whee', 0.7)
    X(DUN, 89.4, 'shock', 0.8, snd='camelgroan', eyes_big=1.3)
    DUN.arms(89.4, 'up', 0.2)
    X(PEB, 89.6, 'laugh', 0.6, snd='pengpeep')
    PEB.arms(89.6, 'cheer', 0.2)
    fixed(88.6, (128.6, 1.5, 4.6), (128.4, 0.7, 0.9), 54, pos2=(131.6, 1.5, 4.4), look2=(131.0, 0.6, 0.3))
    fixed(90.6, (135.6, 1.3, 2.6), (131.5, 0.9, 0.4), 50, pos2=(136.4, 1.3, 2.8), look2=(134.0, 0.9, 0.6))
    X(DUN, 91.2, 'laugh', 0.8)
    DUN.laugh(91.2, 92.6, 10.0)
    fixed(92.6, (135.0, 1.4, 5.2), (134.6, 0.7, 0.8), 52, pos2=(138.6, 1.4, 5.4), look2=(138.2, 0.8, 1.0))
    s.sfx(94.2, 'whoosh', 0.6)
    s.sfx(JUMP[0], 'boing', 0.7)
    s.sfx(JUMP[0] + 0.1, 'slowmo', 0.6)
    X(DUN, JUMP[0] + 0.1, 'shock', 0.8, snd='gasp', eyes_big=1.35)
    X(PEB, JUMP[0] + 0.2, 'shock', 0.6, snd='')
    fixed(94.6, (139.6, 2.3, 7.6), (140.0, 1.6, 1.0), 58)
    s.sfx(JUMP[1], 'crash', 0.8)
    s.sfx(JUMP[1] + 0.02, 'snowcrunch', 0.9)
    puffs.append((JUMP[1], 141.8, 1.5, 1.8, 0.3))
    acc(DUN, JUMP[1] + 0.05, add=('snowcov',))
    DUN.place(R1, 141.9, 1.3, y=0.0, yaw=-0.3)
    DUN.set(R1, 0.01, sit=1.0, roll=0.0)
    PEB.place(R1, 142.4, 1.9, y=0.0, yaw=-0.5)
    PEB.set(R1, 0.01, sit=0.0, roll=0.0)
    DUN.arms(R1, 'down', 0.3)
    dizzy(DUN, 98.1, 1.3)
    s.shot(98.0, 'close', ['dune'], ang=10, zoom=1.0)
    # the cafe lights down the hill!
    PEB.face(99.6, -2.6, 0.3)
    PEB.arms(99.7, 'point', 0.2)
    X(PEB, 99.8, 'happy', 0.8)
    fixed(99.6, (144.2, 1.3, 0.0), (142.3, 0.8, 1.8), 50)
    DUN.set(100.6, 0.3, sit=0.0)
    acc(DUN, 100.8, rem=('snowcov', 'frosty'))
    puffs.append((100.8, 141.9, 1.3, 0.5, 1.6))
    DUN.face(101.0, -2.4, 0.3)
    fixed(101.0, (139.6, 2.0, 4.0), (157.0, 1.0, -13.0), 46)
    X(DUN, 101.6, 'happy', 0.9)
    DUN.arms(101.8, 'cheer', 0.2)
    s.shot(103.6, 'close', ['dune'], ang=-20, zoom=1.0)
    DUN.arms(104.4, 'down', 0.3)
    PEB.walk(104.6, 107.6, (146.5, -1.6), 'waddle')
    DUN.walk(105.0, 107.6, (145.6, -0.8), 'walk')
    fixed(104.6, (141.0, 1.8, 5.0), (144.0, 0.9, 0.0), 52)
    s.fade(107.9, 0.7)

    # ================================================================ D: the igloo cafe at dusk (108 - 170)
    CX, CZ = CAFE
    for (x, z, r, nm) in ((TRK[0] - 1.1, TRK[1], 1.05, 'truck'), (TRK[0] + 0.3, TRK[1], 1.05, 'truck'), (TRK[0] + 1.7, TRK[1], 1.05, 'truck'),
                          (IGLOO[0], IGLOO[1], 1.9, 'igloo'), (SM1[0], SM1[1], 0.45, 'snowman'), (LP1[0], LP1[1], 0.08, 'lamp'),
                          (LP2[0], LP2[1], 0.08, 'lamp')):
        s.solid(x, z, r, 108.0, 165.6 if nm == 'truck' else 170.0, nm)
    DUN.place(108.0, CX - 6.5, 2.6, y=0.0, yaw=1.57)
    PEB.place(108.0, CX - 5.4, 3.2, yaw=1.57)
    fixed(108.0, (CX - 8.0, 2.8, 10.0), (CX - 1.5, 1.0, 0.0), 56)
    PEB.walk(108.2, 111.0, (CX - 1.0, 3.6), 'waddle')
    DUN.walk(108.4, 111.2, (CX - 1.6, 3.0), 'stroll')
    s.sfx(108.6, 'bell_soft', 0.3)
    # the sign = his postcard!
    DUN.face(111.4, 2.6, 0.3)
    X(DUN, 111.6, 'shock', 0.8, snd='gasp', eyes_big=1.3)
    s.shot(111.4, 'medium', ['dune'], ang=-20, zoom=1.15)
    acc(DUN, 112.6, add=('postcardR',))
    DUN.arms(112.6, ((0.4, 0.0), (2.0, 0.9)), 0.3)
    fixed(112.6, (177.2, 1.9, 5.2), (182.6, 1.3, -1.0), 50)
    s.sfx(113.0, 'ding', 0.6)
    X(DUN, 114.2, 'happy', 1.0)
    acc(DUN, 114.6, rem=('postcardR',))
    DUN.arms(114.6, 'cheer', 0.2)
    DUN.jump(114.8, 115.3, None, 0.4)
    s.sfx(115.3, 'snowcrunch', 0.5)
    DUN.jump(115.4, 115.9, None, 0.4)
    s.sfx(115.9, 'snowcrunch', 0.5)
    s.shot(114.2, 'medium', ['dune'], ang=10, zoom=1.15)
    PEB.face(115.6, -1.0, 0.3)
    PEB.arms(115.8, 'shh', 0.2)
    s.sfx(115.9, 'shh', 0.7)
    X(PEB, 115.9, 'worried', 0.6, snd='')
    s.shot(115.8, 'close', ['pebble'], ang=0, zoom=1.05)
    # Bruno comes out of the cafe
    s.sfx(116.8, 'creak', 0.5)
    BRU.place(117.0, IGLOO[0] + 0.9, IGLOO[1] + 2.4, yaw=0.3)
    BRU.walk(117.2, 119.0, (IGLOO[0] + 1.6, IGLOO[1] + 4.3), 'stroll')
    X(BRU, 117.4, 'yawn', 0.6)
    s.shot(117.0, 'full', ['bruno'], ang=0, zoom=1.0)
    s.sfx(118.6, 'sip', 0.6)
    BRU.arms(118.4, ((0.35, 0.0), (1.9, 1.1)), 0.3)
    # hide! (Pebble behind the snowman, Dune behind a very thin lamp post)
    X(DUN, 118.8, 'scared', 0.7, snd='eek', eyes_big=1.3)
    DUN.arms(118.8, 'down', 0.2)
    PEB.walk(119.0, 119.9, (SM1[0] + 0.35, SM1[1] + 0.75), 'scurry')
    DUN.walk(119.0, 119.6, (179.4, 3.9), 'sneak')
    DUN.walk(119.6, 120.2, (LP1[0] + 0.45, LP1[1] + 0.55), 'sneak')
    s.sfx(119.1, 'zip', 0.5)
    fixed(119.0, (CX + 1.0, 2.4, 8.6), (CX + 2.0, 0.9, 1.6), 54)
    DUN.face(120.3, -2.6, 0.2)
    DUN.arms(120.4, 'up', 0.2)
    X(DUN, 120.5, 'worried', 0.4, snd='', eyes_big=1.25, puff=1.0)
    s.sfx(120.6, 'inhale', 0.6)
    fixed(120.4, (183.0, 1.6, 5.6), (184.6, 1.3, 2.6), 48)
    # Bruno looks, sniffs, walks over, knocks on the 'ice sculpture'
    BRU.arms(120.8, 'down', 0.3)
    BRU.walk(121.2, 124.0, (LP1[0] - 0.95, LP1[1] - 0.25), 'stroll')
    BRU.look(122.0, (0.6, 0.0)).look(122.8, (-0.5, 0.0)).look(123.6, (0.0, 0.0))
    s.sfx(122.4, 'sniff', 0.7)
    s.sfx(123.0, 'sniff', 0.6)
    s.shot(121.2, 'full', ['bruno', 'dune'], ang=40, zoom=1.0)
    BRU.face(124.1, 1.0, 0.3)
    X(BRU, 124.3, 'worried', 0.6, snd='hmm')
    fixed(124.1, (183.6, 1.6, 5.6), (184.1, 1.4, 2.4), 46)
    X(DUN, 124.9, 'worried', 0.4, snd='', eyes_big=1.3, puff=1.0)
    DUN.look(124.9, (-0.4, 0.0))
    brrr(125.2, 0.9, gain=0.35)
    s.touch(125.8, 131.0, 'bruno', 'dune')
    BRU.arms(126.2, 'point', 0.2)
    s.sfx(126.5, 'knock', 0.8)
    s.sfx(126.8, 'knock', 0.7)
    fixed(126.0, (LP1[0] - 0.6, 1.9, LP1[1] + 3.6), (LP1[0] - 0.1, 1.3, LP1[1] + 0.2), 54)
    X(BRU, 127.3, 'happy', 0.6, snd='ooh')
    # he leaves his hot cocoa in the 'statue's' raised hand
    acc(BRU, 128.0, rem=('mugR',))
    acc(DUN, 128.0, add=('mugR',))
    s.sfx(128.0, 'clink', 0.6)
    X(BRU, 128.4, 'proud', 0.5, snd='hmm')
    BRU.arms(128.4, 'down', 0.2)
    fixed(128.0, (183.4, 1.7, 5.6), (184.2, 1.3, 2.4), 48)
    BRU.walk(129.4, 130.9, (180.2, 1.4), 'stroll')
    BRU.walk(130.9, 132.6, (IGLOO[0] + 0.9, IGLOO[1] + 2.4), 'stroll')
    s.sfx(132.6, 'creak', 0.5)
    BRU.hide(132.8, 154.6)
    # warm cocoa: steam, the icicle melts
    DUN.arms(132.6, ((0.4, 0.0), (1.6, 1.4)), 0.4)
    DUN.set(132.6, 0.2, puff=0.0)
    s.sfx(133.0, 'sip', 0.8)
    s.sfx(133.6, 'sip', 0.6)
    acc(DUN, 134.2, rem=('icicle',))
    s.sfx(134.2, 'thaw', 0.7)
    X(DUN, 134.4, 'love', 0.8, snd='aww')
    DUN.osc_add(134.6, 136.2, 'roll', 0.08, 8.0)
    s.shot(132.8, 'close', ['dune'], ang=-10, zoom=0.95)
    PEB.walk(135.0, 136.2, (LP1[0] - 0.6, LP1[1] + 1.2), 'waddle')
    X(PEB, 136.4, 'grin', 0.7)
    s.shot(136.2, 'medium', ['pebble', 'dune'], ang=10, zoom=1.0)
    # the plan: hide in the truck
    DUN.arms(137.4, 'down', 0.3)
    acc(DUN, 137.4, rem=('mugR',))
    mug_put = 137.4
    X(PEB, 137.6, 'sneaky', 0.6)
    s.bubble(137.8, 140.8, 'pebble', 'plan')
    X(DUN, 141.0, 'determined', 0.6)
    DUN.set(141.2, 0.2, head_nod=0.3).set(141.5, 0.2, head_nod=0.0)
    s.shot(140.8, 'medium', ['dune'], ang=-20, zoom=1.15)
    # sneak to the back door (around the snowman), the hump bumps the lamp post
    PEB.walk(141.8, 144.4, (BACK[0] - 0.4, BACK[1] + 1.9), 'sneak')
    DUN.walk(142.0, 143.4, (LP1[0] - 0.05, LP1[1] + 0.32), 'sneak')
    X(DUN, 142.0, 'sneaky', 0.5)
    fixed(141.8, (CX + 5.6, 2.0, 6.2), (CX + 2.2, 0.9, 1.0), 52)
    s.touch(142.6, 146.0, 'dune')
    s.sfx(143.4, 'bonk', 1.0)
    lamp_wobble = 143.4
    X(DUN, 143.5, 'shock', 0.5, snd='', eyes_big=1.3)
    DUN.squash(143.4, 0.85, 0.3)
    PEB.face(144.0, 2.2, 0.2)
    X(PEB, 144.0, 'scared', 0.6, snd='')
    s.shot(143.3, 'medium', ['dune'], ang=30, zoom=1.15)
    fixed(144.4, (179.2, 1.0, 2.8), (180.6, 0.6, 0.5), 50)
    X(PEB, 145.4, 'relieved', 0.5)
    DUN.walk(145.4, 147.0, (BACK[0] - 1.2, BACK[1] + 1.3), 'sneak')
    fixed(145.4, (177.6, 1.9, 5.0), (181.0, 0.9, 0.8), 52)
    # Pebble opens the back door, hops in
    PEB.face(147.0, -1.57, 0.2)
    PEB.walk(147.0, 147.5, (BACK[0] - 0.4, BACK[1] + 0.9), 'waddle')
    PEB.arms(147.5, 'push', 0.2)
    door_open2 = (147.6, 148.2)
    s.sfx(147.6, 'creak', 0.7)
    s.sfx(148.0, 'wind', 0.4)
    fixed(147.2, (BACK[0] - 4.2, 1.6, BACK[1] + 2.0), (BACK[0] - 0.4, 1.0, BACK[1]), 50)
    s.touch(147.0, 156.0, 'pebble', 'dune', 'truck')
    PEB.jump(148.6, 149.1, (BACK[0] + 0.2, BACK[1]), 0.4, y1=0.55)
    PEB.face(148.6, 1.57, 0.2)
    s.sfx(149.1, 'thump', 0.4)
    PEB.walk(149.2, 149.6, (BACK[0] + 0.9, BACK[1]), 'waddle', face=False)
    PEB.hide(149.6, 170.0)
    X(DUN, 149.4, 'worried', 0.6, snd='hmm')
    DUN.face(149.4, 1.57, 0.2)
    DUN.walk(149.8, 150.4, (BACK[0] - 0.75, BACK[1]), 'walk')
    # Dune is too tall - he ducks, squeezes, gets stuck, pop!
    DUN.set(150.5, 0.3, lean=0.55, y=0.25)
    fixed(150.0, (178.2, 1.6, 1.4), (180.4, 1.1, -1.4), 50)
    DUN.walk(150.8, 151.6, (BACK[0] - 0.2, BACK[1]), 'walk', face=False)
    DUN.set(151.6, 0.2, squash=0.85)
    X(DUN, 151.7, 'strain', 0.7)
    DUN.shake(151.8, 153.4, 0.03, 16)
    s.sfx(152.0, 'stretch', 0.7)
    s.sfx(152.6, 'squelch', 0.5)
    fixed(151.6, (BACK[0] - 2.8, 1.5, BACK[1] + 2.6), (BACK[0] - 0.2, 0.9, BACK[1]), 50)
    s.sfx(153.5, 'pop', 1.0)
    DUN.walk(153.5, 153.8, (BACK[0] + 0.7, BACK[1]), 'walk', face=False)
    DUN.hide(153.8, 170.0)
    s.sfx(153.9, 'thump', 0.6)
    # Bruno brings a box, doesn't look, closes the door, drives off (mid SUBSCRIBE here)
    s.sfx(154.4, 'creak', 0.5)
    BRU.place(154.6, IGLOO[0] + 0.9, IGLOO[1] + 2.4, yaw=0.6)
    acc(BRU, 154.6, add=('box',))
    X(BRU, 154.8, 'yawn', 0.6)
    BRU.walk(155.0, 158.6, (BACK[0] - 1.25, BACK[1] + 0.1), 'stroll')
    s.shot(154.6, 'full', ['bruno'], ang=-20, zoom=1.0)
    s.subscribe(155.6)
    BRU.face(158.7, 1.57, 0.2)
    BRU.arms(158.8, 'push', 0.2)
    acc(BRU, 159.0, rem=('box',))
    s.sfx(159.0, 'thump', 0.5)
    box_in = 159.0
    door_close2 = (159.6, 160.0)
    s.sfx(160.0, 'bonk', 0.8)
    s.sfx(160.05, 'crash', 0.3)
    fixed(158.6, (182.6, 1.8, 2.8), (180.0, 1.1, -1.0), 52)
    BRU.arms(160.2, 'down', 0.2)
    X(BRU, 160.4, 'happy', 0.5)
    BRU.walk(160.6, 161.4, (180.4, 0.5), 'stroll')
    BRU.walk(161.4, 163.8, (TRK[0] + 1.4, 0.5), 'stroll')
    s.shot(160.6, 'full', ['bruno'], ang=-30, zoom=1.0)
    BRU.hide(164.0, 189.6)
    s.sfx(164.2, 'thump', 0.4)
    s.sfx(164.6, 'engine', 0.9)
    truck_go = 165.6
    s.sfx(165.6, 'engine', 0.9)
    s.sfx(166.0, 'horn', 0.5)
    fixed(164.2, (TRK[0] + 3.0, 2.2, 8.6), (TRK[0] + 1.0, 1.0, TRK[1]), 54, pos2=(TRK[0] + 9.0, 2.2, 8.6), look2=(TRK[0] + 9.0, 1.0, TRK[1]))
    s.fade(169.9, 0.7)

    # ================================================================ E: inside the freezer (170 - 181)
    QX, QZ = FRZ
    PEB.place(170.0, QX + 0.6, 0.3, y=0.0, yaw=-0.3)
    DUN.place(170.0, QX - 0.9, 0.0, y=0.0, yaw=0.3)
    DUN.set(170.0, 0.01, lean=0.0, squash=1.0)
    acc(DUN, 170.0, add=('frosty',))
    acc(PEB, 170.0, add=('coneR',))
    s.cam_face_off = [(169.9, 181.0)]
    fixed(170.0, (QX, 1.5, 4.0), (QX, 1.0, 0.0), 58)
    s.sfx(170.1, 'engine', 0.4)
    X(PEB, 170.3, 'happy', 0.8)
    PEB.arms(170.3, 'cheer', 0.2)
    PEB.osc_add(170.4, 173.0, 'roll', 0.12, 6.0)
    s.sfx(171.0, 'slurp', 0.6)
    brrr(170.6, 2.0)
    X(DUN, 170.7, 'worried', 0.6, snd='ooh', eyes_big=1.25)
    DUN.arms(170.7, 'hold_front', 0.3)
    s.shot(172.2, 'close', ['dune'], ang=0, zoom=0.95)
    brrr(173.0, 1.6)
    s.shot(173.9, 'close', ['pebble'], ang=0, zoom=1.0)
    X(PEB, 174.0, 'love', 0.6)
    s.sfx(174.4, 'slurp', 0.6)
    # FREEZE: Dune turns into an ice block - only his eyes move
    frozen = 175.6
    fixed(175.4, (QX - 0.5, 1.6, 3.6), (QX - 0.9, 1.2, 0.0), 52)
    X(DUN, 175.5, 'shock', 0.4, snd='', eyes_big=1.3, pupil=0.6)
    s.sfx(frozen, 'freeze', 1.0)
    acc(DUN, frozen, add=('icecrust',))
    s.sfx(frozen + 0.1, 'crack', 0.6)
    DUN.look(176.6, (0.7, 0.0)).look(177.4, (-0.7, 0.0)).look(178.2, (0.0, 0.3))
    PEB.face(176.4, -1.0, 0.3)
    X(PEB, 176.6, 'shock', 0.7)
    s.shot(177.0, 'medium', ['pebble'], ang=0, zoom=1.15)
    X(PEB, 178.4, 'laugh', 0.8)
    PEB.laugh(178.4, 180.0, 11.0)
    fixed(178.8, (QX - 0.2, 1.4, 3.8), (QX - 0.2, 1.0, 0.0), 56)
    s.fade(180.9, 0.7)

    # ================================================================ F: the drive south (181 - 189)
    s.caption(181.6, 184.2, 'All night long...')
    fixed(181.0, (-6.0, 3.2, 12.0), (0.0, 1.0, 0.0), 58)
    s.sfx(181.0, 'engine', 0.8)
    s.caption(185.4, 188.2, 'Next morning... somewhere HOT!')
    fixed(184.9, (232.0, 2.0, 10.0), (240.0, 1.2, 4.6), 52, pos2=(242.0, 2.2, 10.5), look2=(250.0, 1.2, 1.0))
    s.sfx(185.0, 'engine', 0.8)
    s.sfx(188.6, 'brake', 0.8)

    # ================================================================ G: the desert oasis (189 - 246)
    for (x, z, r, nm) in ((DTRK[0] - 1.1, DTRK[1], 1.05, 'truck'), (DTRK[0] + 0.3, DTRK[1], 1.05, 'truck'), (DTRK[0] + 1.7, DTRK[1], 1.05, 'truck'),
                          (PALM1[0], PALM1[1], 0.28, 'palm'), (PALM2[0], PALM2[1], 0.28, 'palm'), (CART[0], CART[1], 0.75, 'cart')):
        s.solid(x, z, r, 189.0, 236.0 if nm == 'truck' else 260.0, nm)
    DBK = (DTRK[0] - 2.15, DTRK[1])
    BRU.place(189.6, DTRK[0] + 1.6, DTRK[1] + 1.95, yaw=-1.57)
    s.sfx(189.6, 'thump', 0.4)
    X(BRU, 189.8, 'worried', 0.6, snd='hmm')
    BRU.walk(190.0, 191.6, (249.4, 2.35), 'stroll')
    BRU.walk(191.6, 192.4, (DBK[0] - 1.0, DBK[1] + 1.2), 'stroll')
    s.shot(189.6, 'full', ['bruno'], ang=20, zoom=1.0)
    BRU.face(192.5, 1.57, 0.2)
    BRU.arms(192.6, 'push', 0.2)
    door_open3 = (192.8, 193.4)
    s.sfx(192.8, 'creak', 0.7)
    s.sfx(193.1, 'wind', 0.4)
    # the ice block slides out - THUD
    block_out = (193.6, 194.4)
    s.sfx(193.6, 'whoosh', 0.6)
    s.sfx(194.4, 'crash', 1.0)
    s.sfx(194.45, 'thump', 0.8)
    s.touch(193.0, 200.0, 'bruno')
    s.touch(193.0, 195.0, 'dune', 'truck')
    s.touch(208.8, 210.6, 'pebble', 'truck')
    s.touch(233.4, 241.0, 'pebble', 'truck')
    fixed(192.6, (DBK[0] - 4.2, 1.6, DBK[1] + 4.0), (DBK[0] - 1.0, 0.9, DBK[1]), 52)
    BRU.jump(194.5, 195.0, (DBK[0] - 1.6, DBK[1] + 2.0), 0.4)
    X(BRU, 194.5, 'shock', 0.9, eyes_big=1.35, pupil=0.55)
    BRU.arms(194.5, 'up', 0.15)
    s.shot(194.9, 'close', ['bruno'], ang=0, zoom=1.0)
    # the sun melts the block
    BX = (DBK[0] - 1.25, DBK[1] + 0.2)
    DUN.place(193.6, BX[0], BX[1], y=0.0, yaw=0.6)
    DUN.drive(block_out[0], block_out[1], lambda t: dict(x=DBK[0] + 0.4 + (BX[0] - DBK[0] - 0.4) * (t - block_out[0]) / 0.8,
                                                       y=0.55 * (1 - ((t - block_out[0]) / 0.8) ** 2)))
    acc(DUN, 193.6, add=('icecrust',))
    melt = (196.0, 199.6)
    s.sfx(196.0, 'thaw', 0.9)
    s.sfx(197.4, 'thaw', 0.8)
    s.sfx(198.8, 'drip', 0.6)
    fixed(196.0, (BX[0] + 0.4, 1.5, BX[1] + 3.6), (BX[0], 1.1, BX[1]), 50)
    DUN.look(196.4, (0.6, 0.3)).look(197.6, (-0.4, 0.3))
    acc(DUN, 199.6, rem=('frosty', 'icicle', 'icecrust'))
    DUN.set(199.6, 0.01, acc=tuple(ACC['dune']))
    X(DUN, 199.8, 'relieved', 0.8)
    DUN.arms(200.0, 'stretch', 0.4)
    s.sfx(200.0, 'stretch', 0.7)
    DUN.look(200.0, (0.0, 0.0))
    s.shot(199.8, 'medium', ['dune'], ang=0, zoom=1.15)
    # HOME! palms + sand = the postcard
    DUN.arms(201.6, 'down', 0.3)
    DUN.face(201.6, -0.9, 0.4)
    X(DUN, 201.8, 'shock', 0.6, snd='gasp')
    fixed(201.6, (BX[0] + 2.4, 1.9, BX[1] + 4.0), (PALM1[0], 1.6, PALM1[1] - 1.6), 54)
    acc(DUN, 202.8, add=('postcardR',))
    DUN.arms(202.8, ((0.4, 0.0), (2.0, 0.9)), 0.3)
    s.sfx(203.0, 'ding', 0.6)
    X(DUN, 203.4, 'happy', 1.0)
    s.shot(202.8, 'medium', ['dune'], ang=20, zoom=1.1)
    acc(DUN, 204.2, rem=('postcardR',))
    DUN.arms(204.2, 'cheer', 0.2)
    DUN.jump(204.4, 204.9, None, 0.45)
    s.sfx(204.9, 'thump', 0.4)
    DUN.jump(205.0, 205.5, None, 0.45)
    s.sfx(205.5, 'thump', 0.4)
    s.sfx(204.4, 'tada', 0.6)
    s.shot(204.2, 'full', ['dune'], ang=-20, zoom=1.0)
    # he hugs the confused polar bear
    s.touch(205.6, 209.6, 'dune', 'bruno')
    DUN.walk(205.7, 206.6, (DBK[0] - 1.2, DBK[1] + 1.75), 'hop')
    DUN.arms(206.6, 'hold_front', 0.2)
    X(DUN, 206.7, 'love', 0.8)
    X(BRU, 206.9, 'worried', 0.6, snd='hmm', eyes_big=1.25)
    s.shot(206.6, 'medium', ['dune', 'bruno'], ang=30, zoom=1.0)
    X(BRU, 208.0, 'grin', 0.6)
    DUN.arms(208.4, 'down', 0.3)
    DUN.walk(208.6, 209.2, (DBK[0] - 2.0, DBK[1] + 2.4), 'walk', face=False)
    # Pebble hops out - the sand is HOT
    PEB.place(209.0, DBK[0] + 0.3, DBK[1], y=0.55, yaw=-1.57)
    acc(PEB, 209.0, rem=('coneR',))
    PEB.jump(209.4, 209.9, (DBK[0] - 0.7, DBK[1] + 0.3), 0.4, y1=0.0)
    s.sfx(209.9, 'sizzle', 0.9)
    X(PEB, 210.0, 'shock', 0.8, snd='eek', eyes_big=1.35, pupil=0.55)
    PEB.osc_add(210.0, 212.4, 'y', 0.06, 9.0)
    PEB.arms(210.0, 'up', 0.15)
    s.sfx(210.5, 'sizzle', 0.6)
    s.sfx(211.1, 'eek', 0.5)
    fixed(209.2, (DBK[0] - 2.8, 1.0, DBK[1] + 2.4), (DBK[0] - 0.6, 0.6, DBK[1] + 0.3), 50)
    acc(PEB, 212.0, add=('sweat',))
    X(PEB, 212.2, 'worried', 0.6, snd='aww')
    PEB.arms(212.4, 'down', 0.3)
    PEB.shake(212.4, 213.4, 0.02, 8)
    s.shot(212.2, 'close', ['pebble'], ang=0, zoom=1.0)
    # Dune helps: his sunglasses ... the palm shade ... still too hot
    DUN.face(213.4, 1.0, 0.3)
    X(DUN, 213.6, 'worried', 0.6, snd='ooh')
    DUN.walk(213.8, 214.8, (DBK[0] - 1.45, DBK[1] + 1.0), 'walk')
    s.touch(214.6, 222.0, 'dune', 'pebble')
    acc(DUN, 215.0, rem=('shades',))
    shades_give = 215.3
    DUN.arms(215.0, 'offer', 0.2)
    s.sfx(215.3, 'pop', 0.5)
    X(PEB, 215.6, 'happy', 0.5)
    fixed(214.8, (249.8, 1.4, 4.2), (248.8, 1.0, 1.0), 48)
    DUN.arms(216.4, 'point', 0.2)
    X(DUN, 216.4, 'happy', 0.5, snd='hmm')
    PEB.walk(216.8, 218.8, (PALM1[0] + 0.7, PALM1[1] + 0.3), 'waddle')
    DUN.walk(217.0, 218.8, (PALM1[0] + 1.6, PALM1[1] + 0.8), 'walk')
    s.shot(216.8, 'full', ['pebble'], ang=30, zoom=1.0)
    X(PEB, 219.2, 'sad', 0.6)
    s.sfx(219.4, 'sizzle', 0.4)
    PEB.shake(219.2, 220.2, 0.02, 8)
    fixed(219.0, (244.3, 1.0, 2.6), (243.9, 0.6, -0.3), 50)
    # the oasis pond! Pebble dives in - happy
    PEB.face(220.6, -2.0, 0.3)
    X(PEB, 220.8, 'shock', 0.6, snd='gasp')
    PEB.look(220.8, (0.0, -0.3))
    fixed(220.6, (244.8, 1.1, 2.8), (244.0, 0.7, -0.4), 50)
    X(PEB, 221.6, 'grin', 0.8, snd='pengpeep')
    PEB.walk(221.8, 222.8, (OASIS[0] + 1.4, OASIS[1] + 1.55), 'scurry')
    PEB.jump(222.9, 223.5, (OASIS[0] + 0.3, OASIS[1] + 0.4), 0.6, y1=-0.28)
    PEB.set(222.9, 0.2, lean=1.2)
    s.sfx(222.9, 'whoosh', 0.5)
    s.sfx(223.5, 'splash', 1.0)
    pond_splash = 223.5
    fixed(222.6, (OASIS[0] + 2.2, 1.6, OASIS[1] + 4.6), (OASIS[0] + 0.4, 0.4, OASIS[1]), 50)
    PEB.set(223.8, 0.3, lean=0.0)
    acc(PEB, 223.8, rem=('sweat',))
    X(PEB, 224.2, 'love', 0.8, snd='aww')
    PEB.osc_add(224.0, 230.0, 'x', 0.12, 1.4)
    PEB.osc_add(224.0, 230.0, 'roll', 0.08, 2.0)
    s.sfx(224.4, 'bubbles', 0.5)
    s.shot(224.0, 'close', ['pebble'], ang=0, zoom=1.0)
    DUN.walk(224.4, 225.6, (OASIS[0] + 1.9, OASIS[1] + 1.9), 'walk')
    X(DUN, 225.8, 'laugh', 0.8)
    DUN.laugh(225.8, 227.2, 9.0)
    s.shot(225.8, 'medium', ['dune'], ang=-20, zoom=1.1)
    PEB.arms(227.0, 'wave', 0.2)
    pebble_spout = 227.2
    s.sfx(227.2, 'spout', 0.6)
    X(PEB, 227.2, 'laugh', 0.7)
    s.shot(227.0, 'medium', ['pebble', 'dune'], ang=20, zoom=1.0)
    # goodbye: Bruno honks, a hug, Pebble rides home in the cold freezer
    s.sfx(229.0, 'horn', 0.8)
    X(BRU, 229.0, 'happy', 0.5, snd='')
    BRU.arms(229.0, 'wave', 0.2)
    s.shot(229.0, 'medium', ['bruno'], ang=-20, zoom=1.15)
    PEB.jump(230.0, 230.6, (OASIS[0] + 1.6, OASIS[1] + 1.4), 0.5, y1=0.0)
    s.sfx(230.0, 'splash', 0.5)
    s.touch(229.8, 236.0, 'dune', 'pebble')
    DUN.set(230.8, 0.4, lean=0.4, head_nod=0.2)
    DUN.arms(230.9, 'hold_front', 0.3)
    PEB.arms(230.9, 'hold_front', 0.3)
    X(PEB, 231.0, 'love', 0.6)
    acc(DUN, 231.6, rem=('scarf', 'pebhat'))
    acc(PEB, 231.6, add=('scarf',), rem=('nohat',))
    s.sfx(231.6, 'pop', 0.5)
    X(DUN, 231.1, 'love', 0.7, snd='aww')
    s.shot(230.7, 'medium', ['dune', 'pebble'], ang=10, zoom=0.95)
    DUN.set(232.4, 0.3, lean=0.0, head_nod=0.0)
    DUN.arms(232.4, 'wave', 0.2)
    PEB.arms(232.4, 'down', 0.2)
    PEB.walk(232.6, 234.0, (DBK[0] - 0.6, DBK[1] + 0.2), 'waddle')
    PEB.jump(234.0, 234.4, (DBK[0] - 0.1, DBK[1]), 0.4, y1=0.55)
    PEB.face(234.4, -1.57, 0.2)
    PEB.arms(234.5, 'wave', 0.2)
    X(PEB, 234.5, 'happy', 0.6)
    s.subscribe(232.6)
    fixed(232.6, (DBK[0] - 3.6, 1.6, DBK[1] + 4.4), (DBK[0], 1.0, DBK[1]), 50)
    BRU.walk(232.4, 233.4, (249.4, 2.4), 'stroll')
    BRU.walk(233.4, 234.4, (DTRK[0] + 1.6, DTRK[1] + 1.95), 'stroll')
    BRU.hide(234.6, 999.0)
    truck_leave = 235.4
    s.sfx(235.0, 'engine', 0.8)
    PEB.drive(truck_leave, 240.0, lambda t: dict(x=DBK[0] - 0.1 + 1.2 * (t - truck_leave) ** 1.7))
    PEB.hide(239.0, 999.0)
    fixed(234.8, (DBK[0] - 4.6, 1.5, DBK[1] + 3.2), (DBK[0] + 0.5, 1.0, DBK[1] - 0.3), 52)
    # alone in the warm sun with an ice cream: brain freeze - the icicle one last time!
    DUN.place(236.4, PALM1[0] + 1.2, PALM1[1] + 1.1, y=0.0, yaw=0.5)
    DUN.set(236.4, 0.01, sit=1.0)
    acc(DUN, 236.4, add=('coneR',))
    DUN.arms(236.4, ((0.4, 0.0), (1.2, 1.2)), 0.01)
    X(DUN, 236.6, 'relieved', 0.6)
    s.shot(236.4, 'medium', ['dune'], ang=0, zoom=1.1)
    s.sfx(237.6, 'munch', 0.8)
    DUN.set(237.6, 0.2, mouth=0.6).set(237.9, 0.2, mouth=0.0)
    X(DUN, 238.4, 'shock', 0.9, snd='gasp', eyes_big=1.4, pupil=0.5)
    brrr(238.6, 1.4, gain=1.0)
    acc(DUN, 238.7, add=('frosty',))
    s.shot(238.3, 'close', ['dune'], ang=-10, zoom=0.85)
    X(DUN, 240.4, 'laugh', 0.9)
    DUN.laugh(240.4, 242.4, 9.0)
    s.shot(240.4, 'medium', ['dune'], ang=15, zoom=1.15)
    TE = 243.0
    fixed(TE - 0.6, (PALM1[0] + 4.0, 2.4, PALM1[1] + 6.0), (PALM1[0] + 1.0, 1.4, PALM1[1]), 54)
    s.end_card(TE + 0.3, TE + 6.0, 'The End', 'A friend helps you find your way home!')
    s.subscribe_full(TE + 6.0, 'dune')

    # ---------------------------------------------------------------- solids + touch windows for scripted contacts
    for (x, z, h) in PINES:
        s.solid(x, z, 0.32 * h, 62.0, 108.0, 'pine')
    s.solid(DUMP_PINE[0], DUMP_PINE[1], 0.55, 62.0, 108.0, 'pine')
    s.solid(SNOWMAN[0], SNOWMAN[1], 0.45, 62.0, 79.8, 'snowman')
    s.solid(HUT[0], HUT[1], 0.95, 20.0, 62.0, 'hut')
    s.touch(86.4, 101.0)

    # ================================================================ dyn: moving props, effects
    def dyn(t):
        prims, cast = [], []
        # A: the truck on the road, the crate, the cone
        if t < 19.9:
            tx = truck_x(t)
            bump = 0.25 * math.sin(math.pi * (t - 1.2) / 0.3) if 1.2 <= t < 1.5 else 0.0
            dr = 0.0 if t < door_open else min(1.0, (t - door_open) / 0.2) * (0.85 + 0.15 * math.sin(t * 9))
            if tx < 60:
                prims += V.truck(tx, 0.0, 0.0, door=dr, bump=bump, wheel=t * 6)
                cast.append(((tx, 1.0, 0.0), 1.4))
            if crate_fly[0] <= t < crate_fly[1]:
                u = (t - crate_fly[0]) / (crate_fly[1] - crate_fly[0])
                p0 = np.array([truck_x(crate_fly[0]) - 2.4, 0.9, 0.0])
                p1 = np.array([-7.2, 0.0, 1.4])
                p = p0 + (p1 - p0) * u + np.array([0, 0.8 * 4 * u * (1 - u), 0])
                prims += V.crate_box(p[0], p[1], p[2], 3 * u, 1.3)
            elif t >= crate_fly[1]:
                u = min(1.0, (t - crate_fly[1]) / 0.6)
                for k in range(4):                         # crate planks scattered
                    a = k * 1.6
                    q = np.array([-7.2 + math.cos(a) * (0.6 + 0.6 * u), 0.05 + 0.6 * 4 * u * (1 - u) * (0.5 + 0.2 * k), 1.4 + math.sin(a) * 0.7 * u])
                    prims.append(Cap(q, q + rot_y(a) @ np.array([0.45, 0, 0]), 0.05, (176, 132, 84), 0.15))
                if t < 3.6:                              # the lid he sits on (moves with him)
                    q = DUN.pose(t)
                    prims.append(Ell((q['x'], 0.08, q['z']), rot_y(q['yaw']) @ np.diag([0.5, 0.05, 0.42]), (176, 132, 84), 0.15))
                else:
                    prims.append(Ell((-6.4, 0.05, 4.6), rot_y(0.4) @ np.diag([0.5, 0.05, 0.42]), (176, 132, 84), 0.15))
            if cone_fly[0] <= t < cone_fly[1]:
                u = (t - cone_fly[0]) / (cone_fly[1] - cone_fly[0])
                p = np.array([-6.0 + 0.8 * u, 1.3 + 1.2 * u - 2.4 * u * u, 5.2 - 0.6 * u])
                prims += [Cap(p, p + rot_z(7 * u) @ np.array([0, 0.14, 0]), 0.01, (210, 150, 80), 0.2, r2=0.05),
                          Ell(p + rot_z(7 * u) @ np.array([0, 0.18, 0]), np.eye(3) * 0.05, (250, 190, 210), 0.4)]
            elif t >= cone_fly[1]:
                prims += [Cap((-5.2, 0.05, 4.6), (-5.0, 0.03, 4.75), 0.01, (210, 150, 80), 0.2, r2=0.05),
                          Ell((-5.25, 0.04, 4.55), np.diag([0.08, 0.03, 0.08]), (250, 190, 210), 0.4)]
            prims += V.snowflakes(t, -4.0, 2.5, 30, 10.0, 4.5, 0)
        # B: lake - fishing line + fish flight
        if 19.9 <= t < 61.9:
            if fish_fly[0] <= t < fish_fly[1]:
                u = (t - fish_fly[0]) / (fish_fly[1] - fish_fly[0])
                p0 = np.array([HOLE[0] - 0.3, 0.9, HOLE[1] + 0.2])
                q = DUN.pose(fish_fly[1])
                p1 = np.array([q['x'] + 0.3, 1.25, q['z'] + 0.05])
                p = p0 + (p1 - p0) * u + np.array([0, 1.4 * 4 * u * (1 - u), 0])
                prims += [Ell(p, rot_z(8 * u) @ np.diag([0.09, 0.035, 0.03]), (150, 190, 220), 0.7)]
            if fish_spit[0] <= t < fish_spit[1]:
                u = (t - fish_spit[0]) / (fish_spit[1] - fish_spit[0])
                q = DUN.pose(fish_spit[0])
                p0 = np.array([q['x'] + 0.35, 1.25, q['z']])
                p1 = np.array([HOLE[0], 0.0, HOLE[1]])
                p = p0 + (p1 - p0) * u + np.array([0, 1.2 * 4 * u * (1 - u), 0])
                prims += [Ell(p, rot_z(-9 * u) @ np.diag([0.09, 0.035, 0.03]), (150, 190, 220), 0.7)]
            prims += W.splash(t, fish_spit[1], HOLE[0], HOLE[1], 0.5)
            prims += W.splash(t, 24.5, HOLE[0], HOLE[1], 0.35)
            if t < 25.4:                                  # rod line into the hole (bobbing)
                prims.append(Cap((HOLE[0] - 0.15, 0.55 + 0.03 * math.sin(t * 3), HOLE[1] + 0.05), (HOLE[0], 0.02, HOLE[1]), 0.004, (230, 230, 230), 0.1))
            else:
                prims.append(Cap((HOLE[0] + 0.6, 0.03, HOLE[1] + 0.9), (HOLE[0] + 1.2, 0.03, HOLE[1] + 1.0), 0.012, (140, 100, 60), 0.3))
            prims += V.snowflakes(t, LAKE[0], 0.0, 22, 12.0, 4.5, 3, 0.4)
        # C: forest - the dumping pine, falling snow, the snowman, the sled
        if 61.9 <= t < 107.9:
            sh = 0.0
            if pine_shake <= t < pine_shake + 1.2:
                sh = 0.35 * math.sin((t - pine_shake) * 22) * (1 - (t - pine_shake) / 1.2)
            prims += V.pine(DUMP_PINE[0], DUMP_PINE[1], DUMP_PINE[2], snow=t < snow_dump[1], shake=sh, seed=2)
            if snow_dump[0] <= t < snow_dump[1]:
                u = (t - snow_dump[0]) / (snow_dump[1] - snow_dump[0])
                for k in range(8):
                    prims.append(Ell((DUMP_PINE[0] - 0.3 + 0.3 * math.sin(k * 2.3), 3.0 - 1.4 * u - 0.3 * (k % 3), DUMP_PINE[1] + 1.0 + 0.25 * math.cos(k)),
                                     np.eye(3) * (0.16 + 0.05 * (k % 2)), V.SNOW, 0.2))
            # snowman (its head falls on Dune at head_fall)
            if t < head_fall[0]:
                prims += V.snowman(SNOWMAN[0], SNOWMAN[1], yaw=-1.2)
            else:
                prims += V.snowman(SNOWMAN[0], SNOWMAN[1], yaw=-1.2, head=False)
                if t < head_fall[1]:
                    u = (t - head_fall[0]) / (head_fall[1] - head_fall[0])
                    q = DUN.pose(head_fall[1])
                    p0 = np.array([SNOWMAN[0], 1.33, SNOWMAN[1]])
                    p1 = np.array([q['x'], 1.95, q['z']])
                    p = p0 + (p1 - p0) * u + np.array([0, 0.3 * 4 * u * (1 - u), 0])
                    prims += [Ell(p, np.eye(3) * 0.2, V.SNOW, 0.25)]
                elif t < 83.0:
                    q = DUN.pose(t)
                    hp = np.array(DUN.head_pos(t))
                    prims += [Ell(hp + np.array([0, 0.3, 0]), np.eye(3) * 0.2, V.SNOW, 0.25),
                              Cap(hp + np.array([0, 0.45, 0]), hp + np.array([0, 0.66, 0]), 0.13, (40, 40, 48), 0.4)]
                else:
                    prims += [Ell((SNOWMAN[0] - 1.2, 0.18, SNOWMAN[1] + 0.9), np.eye(3) * 0.2, V.SNOW, 0.25)]
            # the sled
            if t < sled_drag[0]:
                prims += V.sled(SLED0[0], 0.0, SLED0[1], 0.3)
            elif t < R0:
                u = min(1.0, (t - sled_drag[0]) / (sled_drag[1] - sled_drag[0]))
                prims += V.sled(SLED0[0] + (SLED_A[0] - SLED0[0]) * u, 0.0, SLED0[1] + (SLED_A[1] - SLED0[1]) * u, 0.3 + (1.57 - 0.3) * u)
            elif t < R1:
                p, yw = ride_pos(t)
                prims += V.sled(p[0], ride_y(t), p[1], yw)
                for k in range(4):                       # snow spray behind the sled
                    ph = (t * 3 + k / 4) % 1.0
                    bk = np.array([math.sin(yw), math.cos(yw)])
                    prims.append(Ell((p[0] - bk[0] * (0.7 + ph), 0.1 + 0.4 * ph * (1 - ph) + ride_y(t) * 0.5, p[1] - bk[1] * (0.7 + ph) + 0.2 * math.sin(k * 2)),
                                     np.eye(3) * (0.06 + 0.06 * ph), V.SNOW, 0.2))
            else:
                prims += V.sled(141.2, 0.0, 0.6, 2.4)
            prims += V.snowflakes(t, DUN.pose(t)['x'], 1.0, 24, 10.0, 4.5, 7, 0.35)
        # D: cafe - truck (doors), string lights, lamp wobble, mug on the snowman
        if 107.9 <= t < 169.9:
            dr = 0.0
            if door_open2[0] <= t < door_close2[0]:
                dr = min(1.0, (t - door_open2[0]) / (door_open2[1] - door_open2[0]))
            elif door_close2[0] <= t < door_close2[1]:
                dr = 1 - (t - door_close2[0]) / (door_close2[1] - door_close2[0])
            tx = TRK[0] + (0.0 if t < truck_go else 1.4 * (t - truck_go) ** 1.7)
            prims += V.truck(tx, TRK[1], 0.0, door=dr, wheel=max(0.0, t - truck_go) * 6, lights=t >= 164.6)
            cast.append(((tx, 1.0, TRK[1]), 1.4))
            if box_in <= t < truck_go and dr > 0.3:
                prims += V.crate_box(BACK[0] + 0.6, 0.55, BACK[1], 0.0, 0.7, (130, 200, 240))
            prims += V.string_lights((LP2[0], 2.45, LP2[1]), (IGLOO[0] + 1.0, 2.0, IGLOO[1] + 1.8), n=10, sag=0.35, t=t)
            prims += V.string_lights((IGLOO[0] + 1.6, 2.0, IGLOO[1] + 1.4), (LP1[0], 2.45, LP1[1]), n=16, sag=0.6, t=t + 0.5)
            if lamp_wobble <= t < lamp_wobble + 1.0:
                w = 0.12 * math.sin((t - lamp_wobble) * 20) * (1 - (t - lamp_wobble))
                prims.append(Ell((LP1[0] + w * 2.4, 2.5, LP1[1]), np.diag([0.16, 0.2, 0.16]), (255, 236, 170), 0.0, None, (t * 10) % 1 > 0.3))
            if t >= mug_put:                                 # the cocoa mug left on the snowman's head
                prims += [Ell((SM1[0], 1.6, SM1[1]), np.diag([0.075, 0.08, 0.075]), (240, 90, 70), 0.5),
                          Ell((SM1[0], 1.67, SM1[1]), np.diag([0.065, 0.008, 0.065]), (110, 60, 40), 0.5)]
            q = DUN.pose(t)
            if 'mugR' in q['acc'] or 'mugR' in BRU.pose(t)['acc']:
                a = DUN if 'mugR' in q['acc'] else BRU
                hp = np.array(a.head_pos(t))
                prims += V.steam(t, hp + np.array([0.35, -0.3, 0.3]), 4, 0.5)
            if 133.0 <= t < 136.0:                           # warm steam from Dune's ears
                hp = np.array(DUN.head_pos(t))
                prims += V.steam(t, hp + np.array([0.15, 0.2, 0]), 4, 0.6) + V.steam(t + 0.4, hp + np.array([-0.15, 0.2, 0]), 4, 0.6)
            prims += V.snowflakes(t, DUN.pose(t)['x'] if not DUN.hidden(t) else CAFE[0] + 2, 1.5, 26, 11.0, 4.5, 11, 0.35)
        # E: freezer - frost mist, the ice block
        if 169.9 <= t < 180.9:
            if t >= frozen:
                k = min(1.0, (t - frozen) / 0.4)
                prims += [Ell((DUN.pose(t)['x'], 0.95 * k, DUN.pose(t)['z']), np.diag([0.7, 1.05 * k + 0.02, 0.55]), (200, 236, 255), 0.95,
                              ((0, 0, -1), 0.05))]
        # F: night road + desert drive
        if 180.9 <= t < 184.9:
            tx = -14.0 + 7.0 * (t - 180.9)
            prims += V.truck(tx, 0.0, 0.0, wheel=t * 6, lights=True)
            prims += V.snowflakes(t, tx, 2.0, 30, 12.0, 5.0, 4, 0.5)
        if 184.9 <= t:
            if t < 189.0:
                u = min(1.0, (t - 184.9) / 3.7)
                tx = 232.0 + (DTRK[0] - 232.0) * (1 - (1 - u) ** 2)
                tz = 4.6 + (DTRK[1] - 4.6) * min(1.0, max(0.0, (u - 0.5) * 2))
                prims += V.truck(tx, tz, 0.0 - 0.2 * math.sin(math.pi * max(0.0, (u - 0.5) * 2)), wheel=t * 6)
                cast.append(((tx, 1.0, tz), 1.4))
            elif t < 260:
                dr = 0.0
                if t >= door_open3[0]:
                    dr = min(1.0, (t - door_open3[0]) / (door_open3[1] - door_open3[0]))
                tx = DTRK[0] + (0.0 if t < truck_leave else 1.2 * (t - truck_leave) ** 1.7)
                prims += V.truck(tx, DTRK[1], 0.0, door=dr, wheel=max(0.0, t - truck_leave) * 6)
                cast.append(((tx, 1.0, DTRK[1]), 1.4))
            # the ice block sliding out + melting
            if block_out[0] <= t < melt[1]:
                if t < block_out[1]:
                    u = (t - block_out[0]) / (block_out[1] - block_out[0])
                    bx = DBK[0] + 0.4 + (BX[0] - DBK[0] - 0.4) * u
                    by = 0.55 * (1 - u * u)
                    mlt = 0.0
                else:
                    bx, by = BX[0], 0.0
                    mlt = 0.0 if t < melt[0] else (t - melt[0]) / (melt[1] - melt[0])
                prims += [Ell((bx, by + 0.95 * (1 - mlt), BX[1]), np.diag([0.7 * (1 - 0.3 * mlt), 1.05 * (1 - mlt) + 0.03, 0.55 * (1 - 0.3 * mlt)]),
                              (200, 236, 255), 0.95, ((0, 0, -1), 0.05))]
                if mlt > 0:
                    prims += V.steam(t, (bx, 1.6 * (1 - mlt) + 0.4, BX[1]), 6, 0.9)
                    prims.append(Ell((bx, 0.01, BX[1]), np.diag([0.6 + 0.6 * mlt, 0.01, 0.5 + 0.5 * mlt]), (150, 190, 230), 0.9))
            if t >= melt[1]:
                prims.append(Ell((BX[0], 0.01, BX[1]), np.diag([max(0.05, 1.2 - 0.1 * (t - melt[1])), 0.01, max(0.05, 1.0 - 0.1 * (t - melt[1]))]), (150, 190, 230), 0.9))
            # Pebble's sunglasses (Dune's gift)
            if shades_give <= t and not PEB.hidden(t):
                hp = np.array(PEB.head_pos(t))
                q = PEB.pose(t)
                fw = np.array([math.sin(q['yaw']), 0, math.cos(q['yaw'])])
                sd = np.array([math.cos(q['yaw']), 0, -math.sin(q['yaw'])])
                for sg in (-1, 1):
                    prims.append(Ell(hp + fw * 0.2 + sd * sg * 0.065 + np.array([0, 0.03, 0]), rot_y(q['yaw']) @ np.diag([0.055, 0.038, 0.015]), (30, 30, 40), 0.9))
            prims += W.splash(t, pond_splash, OASIS[0] + 0.3, OASIS[1] + 0.4, 1.0)
            prims += W.ripples(t, pond_splash + 0.4, OASIS[0] + 0.3, OASIS[1] + 0.4, 3, 6.0)
            if pebble_spout <= t < pebble_spout + 1.2:
                q = PEB.pose(t)
                prims += W.droplets(t, pebble_spout, (q['x'], 0.8, q['z']), col=(190, 220, 250))
            # heat shimmer lines over the sand while Pebble suffers
            if 209.5 <= t < 222.0 and not PEB.hidden(t):
                q = PEB.pose(t)
                for k in range(3):
                    ph = (t * 1.5 + k / 3) % 1.0
                    prims.append(Ell((q['x'] - 0.3 + 0.3 * k, 0.9 + 0.6 * ph, q['z']), np.diag([0.012, 0.08, 0.012]), (255, 240, 210), 0.0, None, True))
        # snow puffs (all sets)
        for (t0, x, z, big, y0) in puffs:
            prims += V.snow_puff(t, t0, (x, y0, z), big * 0.6)
        return prims, cast
    s.dyn(dyn)
    DUN.hide(153.8, 170.0)
    # Dune is inside the ice block from 'frozen' (drawn in dyn) until the melt - keep him visible; hidden in the truck before
    DUN.hide(180.9, 193.6)
    PEB.hide(180.9, 209.0)

    # ---------------------------------------------------------------- music: one phase per story part (ocarina + frost palette)
    for (tm, mood, kw) in [(0.0, 'chase', dict(lead='ocarina', drums='frost', lib=False)),
                           (8.0, 'sad', dict(lead='ocarina', lib=False)),
                           (19.9, 'silly', dict(lib='Kitty Down the Stairs')),
                           (44.0, 'frosty', dict(key=2, bpm=8, lib=False)),
                           (61.9, 'winter', dict(lead='ocarina', drums='frost', lib=False)),
                           (76.6, 'silly', dict(lead='ocarina', key=-2, lib=False)),
                           (86.4, 'chase', dict(lib='Viaje en Tren')),
                           (107.9, 'frosty', dict(key=-3, bpm=-6, lib=False)),
                           (116.8, 'sneaky', dict(lead='ocarina', lib=False)),
                           (132.6, 'dreamy', dict(lead='ocarina', lib=False)),
                           (137.6, 'sneaky', dict(lib='Sly Sky')),
                           (164.2, 'adventure', dict(lead='ocarina', drums='frost', lib=False)),
                           (169.9, 'frosty', dict(key=4, lib=False)),
                           (180.9, 'dreamy', dict(lead='ocarina', key=-5, lib=False)),
                           (189.0, 'happy', dict(lead='oud', drums='tabla', key=-2, lib=False)),
                           (209.0, 'happy', dict(lib='Powdered Waltz')),
                           (236.4, 'party', dict(lead='oud', drums='frost', lib=False))]:
        s.music(tm, mood, **kw)
    s.thumbnail(10.4, 'LOST IN THE SNOW?!', 'WATCH TILL THE END!')
    return s
