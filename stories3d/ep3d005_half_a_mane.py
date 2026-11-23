"""3D EP005 - "What Happened to the Lion's Mane?!"  (~4:35)

Cast (NEW, 2nd-generation style with lips, engine3d/cast3d_d.py): Rocco the lion (main - proud of his huge mane),
Billy the goat (nervous barber), Kami the chameleon (royal photographer, changes colour), Woolly the sheep, Tiko the chick.
Places: cliff-top barber shop on a rocky mountain ledge (morning, spinning barber pole) -> sunflower valley with a beehive +
        pond (late morning) -> sheep meadow with a fence + haystack (afternoon) -> nest-tree grove (late afternoon) ->
        royal portrait rock with a throne, a giant gold frame + lanterns (sunset).
Signature sound: 'clipper' (electric clipper ZZZIP). Palette: NEW lead mandolin + NEW drums 'snipsnap' (scissor snips, brush,
comb scrape), NEW mood 'barbershop'.
Running gag: every time Kami's camera flashes, Rocco is caught in a silly pose (and Kami changes colour). Pay-off: the last
flash catches the whole gang with "half" looks - and Billy with half a beard.

HOOK    0-37   Rocco admires his mane in the barber mirror; his proud ROAR scares Billy - the clipper ZZZIPs half the mane
               off; double-take + shock; the poster = the goal: the King's Portrait at sunset; Kami appears out of the poster
               (camouflage) - FLASH - silly pose; the cape flies away; Billy's idea: sunflower petals.
VALLEY  37-96  petals from a giant sunflower (the flower ends up half bald too); proud pose; bees think his head is a flower ->
               chase through the sunflowers -> dive into the pond; wet shake; Billy's next idea: wool.
MEADOW  96-150 Billy gives Woolly a trim; wool mane; FLASH; Woolly thinks Rocco is a sheep -> playful headbutt -> haystack;
               she sees it's a lion -> runs; Kami camouflaged in the hay - FLASH; the sun is moving.
GROVE   150-205 a round nest = a mane? the egg on top hatches - Tiko thinks Rocco is mama (mid SUBSCRIBE); chick follows him;
               the sun goes down - Rocco gives up and walks off alone; the friends have an idea.
SUNSET  205-266 Rocco alone on the throne; Billy arrives with a half GRASS mane, Woolly half shorn with Tiko, Kami half
               orange; tears -> laughter; group portrait FLASH; thank-you beard trim - Tiko's PEEP - ZZZIP - half a beard;
               everybody laughs; short half-and-half dance (SUBSCRIBE); The End + subscribe.
"""
import math
import numpy as np
from engine3d.story3d import Story3D
from engine3d import world3d as W, barber3d as B, winter3d as V
from engine3d.render import Ell, Cap, Camera, rot_y, rot_z, rot_x
from engine3d import cast3d

cast3d.LIPS = True

# ------------------------------------------------------------------ places (each set has its own x region)
HUT = (0.5, -5.2)
POST = (1.55, 1.3, -3.9)          # the poster on the hut wall
CH = (-0.5, -1.2)                  # barber chair
CHY = 0.0
MIR = (-0.5, 3.0)                   # the mirror in front of the chair (behind the camera)
KAM0 = (-0.4, -4.03)               # Kami camouflaged on the hut wall
KAM1 = (-0.3, -3.2)
KAM2 = (-1.7, 0.4)
KAM2Y = 2.55
ROCKY = -0.6
POLE = (-1.7, -3.6)
SEAT_Y = 0.3

VAL = 60.0
FLW = [(57.0, -3.2, 2.5), (59.2, -3.6, 2.7), (61.6, -3.1, 2.4), (63.8, -3.8, 2.8), (66.0, -3.0, 2.5), (68.2, -3.6, 2.6),
       (55.4, 1.6, 2.4), (70.4, 1.2, 2.6), (64.6, -0.6, 2.2), (58.3, -0.9, 2.3)]
F1 = (61.0, 0.2, 2.1)              # the flower that loses its petals
HIVE = (55.8, -1.4)
PND = (66.8, 2.6, 1.8, 1.2)

MEA = 120.0
HAY = (116.6, -1.3, 1.0)
FENCE_Z = -3.6

GRO = 180.0
TREE = (179.0, -2.6)
NEST = (180.75, 1.85, -2.25)       # nest on the branch tip
STUMP = (180.75, -1.35)

SUN = 240.0
THR = (240.0, -1.6)
FRM = (240.0, 0.4)
TRI = (240.0, 5.2)


def static_cliff():
    o = B.rock_ledge(0, 0) + B.barber_hut(HUT[0], HUT[1]) + B.poster(POST[0], POST[1], POST[2])
    o += B.barber_chair(CH[0], CH[1], CHY) + B.mirror(MIR[0], MIR[1], math.atan2(CH[0] - MIR[0], CH[1] - MIR[1]))
    o += B.cliff_rim(0, -8.5, -12, 12)
    o += [Ell((-4.6, 0.0, -0.9), np.diag([0.45, 0.4, 0.4]), B.ROCK, 0.15), Ell((-6.4, 0.0, 0.1), np.diag([0.5, 0.5, 0.45]), B.ROCK_D, 0.15),
          Ell((-8.2, 0.0, 0.9), np.diag([0.55, 0.45, 0.5]), B.ROCK, 0.15), Ell((3.8, 0.0, -2.0), np.diag([0.5, 0.3, 0.45]), B.ROCK_D, 0.15)]
    o += B.grass_tufts(0, 0, 26, 9.0, 1, (120, 170, 80))
    o += W.flowers([(-3.0, 1.4), (2.8, 2.0), (-2.2, 2.6), (4.2, 0.8), (-5.2, 2.2)])
    return o


def static_valley():
    o = W.hills(((120, 184, 100), (110, 176, 96), (130, 190, 104), (118, 180, 100)))
    for i, (x, z, h) in enumerate(FLW):
        o += B.sunflower(x, z, h, face=0.15 * math.sin(i * 1.7), sway=0.05 * math.sin(i))
    o += B.beehive(HIVE[0], 1.6, HIVE[1]) + W.pond(PND[0], PND[1], PND[2], PND[3])
    o += W.far_trees([(VAL - 18, -14), (VAL - 8, -16), (VAL + 6, -15), (VAL + 18, -13), (VAL + 26, -16)])
    o += W.rock(PND[0] + 2.4, PND[1] - 0.6, 0.5, 0.3, 0.4) + W.bush(VAL - 7.5, 0.5, 0.7) + W.bush(VAL + 9.5, -1.0, 0.8)
    o += B.grass_tufts(VAL, 0.5, 30, 9.0, 2)
    return o


def static_meadow():
    o = W.hills(((126, 190, 100), (116, 182, 96), (136, 196, 108), (120, 186, 100)))
    o += B.fence(MEA - 9.0, MEA + 9.0, FENCE_Z) + B.haystack(HAY[0], HAY[1], HAY[2])
    o += W.tree(MEA - 7.5, -6.5, 2.8) + W.tree(MEA + 8.5, -7.2, 3.0)
    o += W.far_trees([(MEA - 16, -16), (MEA - 4, -18), (MEA + 12, -17), (MEA + 22, -15)])
    o += W.flowers([(MEA - 3.0, 1.8), (MEA + 2.8, 2.2), (MEA - 5.0, -1.0), (MEA + 4.6, 0.6), (MEA + 0.8, 2.8), (MEA - 1.6, -2.4)])
    o += B.grass_tufts(MEA, 0.0, 34, 9.0, 3, (96, 176, 64))
    return o


def static_grove():
    o = W.hills(((110, 168, 96), (100, 160, 90), (120, 176, 100), (108, 166, 94)))
    o += B.nest_tree(TREE[0], TREE[1], 3.2, 1.75, 1.0) + W.stump(STUMP[0], STUMP[1], 0.38, 0.55)
    o += W.tree(GRO + 6.5, -5.5, 2.9) + W.tree(GRO - 6.0, -6.2, 3.0) + W.bush(GRO + 4.2, -2.6, 0.7) + W.bush(GRO - 3.8, -1.2, 0.6, (90, 160, 70))
    o += W.flowers([(GRO - 1.5, 1.6), (GRO + 2.6, 1.8), (GRO + 4.4, 0.4), (GRO - 3.2, 2.4), (GRO + 0.6, 2.9)])
    o += W.rock(GRO + 3.6, 2.6, 0.5, 0.3, 0.4) + B.grass_tufts(GRO, 0.5, 30, 9.0, 4, (100, 160, 60))
    o += W.far_trees([(GRO - 14, -15), (GRO - 2, -17), (GRO + 12, -16)], leaf=((80, 140, 70), (96, 150, 76)))
    return o


def static_sunset():
    o = B.rock_ledge(SUN, 0) + B.throne(THR[0], THR[1]) + B.gold_frame(FRM[0], FRM[1], 0.0, 4.4, 2.4, 0.55)
    o += [Ell((SUN - 5.5, 0.0, -2.8), np.diag([0.9, 0.8, 0.8]), B.ROCK, 0.15), Ell((SUN + 5.0, 0.0, -2.2), np.diag([0.8, 0.6, 0.7]), B.ROCK_D, 0.15)]
    o += W.flowers([(SUN - 3.0, 2.4), (SUN + 3.0, 2.6), (SUN - 4.2, 0.8), (SUN + 4.4, 1.0)])
    o += B.grass_tufts(SUN, 1.0, 30, 9.0, 5, (120, 150, 70))
    return o


def build():
    s = Story3D("What Happened to the Lion's Mane?!", duration=264, seed=3005)
    s.collide = True
    s.cam_face = True
    s.scene(0.0, sky=B.SKY_CLIFF, sun=(-0.45, 0.7, 0.55), static=static_cliff, ground=dict(col=(176, 166, 140), patches=[(-1.0, 1.5, 3.0, (150, 176, 110)), (5.0, 2.0, 2.4, (150, 176, 110))]),
            casters=[((HUT[0], 1.2, HUT[1]), 1.6)])
    s.scene(36.9, sky=B.SKY_VALLEY, sun=(0.4, 0.75, 0.5), static=static_valley, ground=dict(col=(124, 194, 92), patches=[(VAL, -2.0, 6.0, (140, 200, 96))]),
            casters=[((x, h, z), 0.35) for (x, z, h) in FLW])
    s.scene(83.9, sky=B.SKY_MEADOW, sun=(0.55, 0.55, 0.5), static=static_meadow, ground=dict(col=(120, 190, 88), patches=[]),
            casters=[((HAY[0], 0.8, HAY[1]), 1.0)], sun_col=(255, 238, 214))
    s.scene(127.9, sky=B.SKY_LATE, sun=(0.6, 0.38, 0.55), static=static_grove, ground=dict(col=(112, 172, 82), patches=[]),
            casters=[((TREE[0], 4.0, TREE[1]), 1.6)], sun_col=(255, 214, 170))
    s.scene(181.9, sky=B.SKY_LATE, sun=(0.6, 0.35, 0.55), static=static_meadow, ground=dict(col=(120, 184, 88), patches=[]),
            casters=[((HAY[0], 0.8, HAY[1]), 1.0)], sun_col=(255, 200, 150))
    s.scene(192.9, sky=B.SKY_GOLDEN, sun=(-0.6, 0.3, 0.55), static=static_sunset, ground=dict(col=(160, 150, 110), patches=[(SUN, 0.0, 4.0, (150, 160, 96))]),
            casters=[((THR[0], 1.0, THR[1]), 0.8)], sun_col=(255, 180, 120), fog=0.03)

    ROC = s.add('rocco', 'rocco', x=CH[0], y=SEAT_Y, z=CH[1], yaw=CHY, sit=1.0, acc=('cape',))
    BIL = s.add('billy', 'billy', x=0.25, y=0.0, z=-1.55, yaw=-1.19, acc=('clipperR', 'combL'))
    KAM = s.add('kami', 'kami', x=KAM0[0], y=0.5, z=KAM0[1], yaw=0.0, hue=5.0, acc=())
    WOO = s.add('woolly', 'woolly', x=MEA + 1.6, y=0.0, z=0.4, yaw=-0.8)
    TIK = s.add('tiko', 'tiko', x=GRO, y=0.0, z=0.0, acc=('shell',))
    WOO.hide(0.0, 83.9)
    TIK.hide(0.0, 999.0)          # Tiko appears when the egg hatches (shown again below)

    VOICE = {'rocco': dict(shock='gasp', angry='lionhuff', grumpy='lionhuff', happy='small_roar', grin='small_roar', proud='tada',
                           laugh='laugh', sad='aww', worried='ooh', scared='eek', sneaky='tick', determined='hmm', love='aww',
                           relieved='aww', strain='stretch'),
             'billy': dict(shock='gasp', angry='grumble', grumpy='grumble', happy='bleat', grin='bleat', proud='tada', laugh='laugh',
                           sad='aww', worried='bleat', scared='bleat', determined='hmm', love='aww', relieved='aww', sneaky='tick'),
             'kami': dict(shock='gasp', angry='grumble', grumpy='grumble', happy='giggle', grin='giggle', proud='tada', laugh='giggle',
                          sad='aww', worried='ooh', scared='eek', determined='hmm', love='aww', relieved='aww', sneaky='tick'),
             'woolly': dict(shock='gasp', angry='baa', grumpy='baa', happy='baa', grin='baa', proud='baa', laugh='giggle', sad='aww',
                            worried='baa', scared='eek', love='baa', relieved='aww', determined='baa'),
             'tiko': dict(shock='peep', happy='peep', grin='peep', love='peep', laugh='peep', sad='peep', worried='peep', scared='peep',
                          determined='peep', proud='peep')}
    ACC = {'rocco': ['cape'], 'billy': ['clipperR', 'combL'], 'kami': [], 'woolly': [], 'tiko': ['shell']}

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

    def dizzy(a, t0, dur=1.5):
        a.osc_add(t0, t0 + dur, 'head_roll', 0.3, 11.0).osc_add(t0, t0 + dur, 'head_turn', 0.3, 11.0)
        a.expr(t0, 'worried', 0.1, eyes_big=1.15, pupil=0.7)
        a.look(t0, ((0.7, 0.0), (-0.7, 0.0)), 0.1)
        a.look(t0 + dur, (0.0, 0.0), 0.2)
        s.stars(t0, t0 + dur, a.name)
        s.sfx(t0 + 0.05, 'dizzy', 0.7)

    def hraw(a, t):
        """head position without the collision push (safe inside drive functions)"""
        from engine3d.cast3d import HEAD, SIT_DROP
        q = a.pose_raw(t)
        return (q['x'], q['y'] + HEAD[a.kind] * q['squash'] - SIT_DROP.get(a.kind, 0.0) * q.get('sit', 0.0), q['z'])

    def hue(t, h, dur=0.4, snd=True):
        KAM.set(t, dur, hue=h)
        if snd:
            s.sfx(t, 'colorshift', 0.7)

    flashes = []                    # (t, x, y, z)

    def snap(t, cam_pos=None):
        """Kami's camera flash (running gag)"""
        p = cam_pos
        if p is None:
            q = KAM.pose(t)
            p = (q['x'] + 0.3 * math.sin(q['yaw']), q['y'] + 0.5, q['z'] + 0.3 * math.cos(q['yaw']))
        flashes.append((t, p))
        s.white_flash(t + 0.02, 0.3)
        s.sfx(t, 'camflash', 0.9)

    def fixed(t, pos, look, fov=48, pos2=None, look2=None):
        kw = dict(pos=pos, look=look, fov=fov)
        if pos2 is not None:
            kw['pos2'] = pos2
        if look2 is not None:
            kw['look2'] = look2
        s.shot(t, 'fixed', **kw)

    tufts = []                      # (t0, (x, y, z), n, col)  hair / wool / beard bursts
    straws = []                     # (t0, (x, y, z))
    splashes = []                   # (t0, x, z, big)

    # ---------------------------------------------------------------- icons (picture thought bubbles)
    GRN = [Ell((0, 0.0, 0), np.diag([60, 0.02, 60]), (130, 190, 96), 0.05)]

    def icon_portrait():
        pr = GRN + B.gold_frame(0, 0.6, 0.0, 2.6, 2.3, 0.3) + cast3d.rocco(dict(x=0, y=0, z=0, smile=1.0, acc=('crown',)))
        return pr, Camera((0.0, 1.5, 5.6), (0, 1.3, 0), 44), B.SKY_GOLDEN

    def icon_half():
        pr = GRN + B.gold_frame(0, 0.6, 0.0, 2.6, 2.3, 0.3) + cast3d.rocco(dict(x=0, y=0, z=0, mane=0.0, smile=-0.6, brow=-0.8))
        pr += cast3d.billy(dict(x=-1.9, y=0, z=0.9, yaw=0.5, mouth=0.7, squint=0.65, smile=0.9))
        pr += cast3d.kami(dict(x=1.8, y=0, z=1.0, yaw=-0.5, hue=1.0, mouth=0.7, squint=0.65, smile=0.9))
        return pr, Camera((0.0, 1.5, 6.4), (0, 1.1, 0), 50), B.SKY_GOLDEN

    def icon_sun():
        pr = GRN + B.sunflower(-0.9, -0.6, 1.6, 0.3) + cast3d.rocco(dict(x=0.4, y=0, z=0, mane=0.0, smile=1.0, acc=('sunmane',)))
        return pr, Camera((0.6, 1.4, 4.4), (0.2, 1.2, 0), 46), B.SKY_VALLEY

    def icon_wool():
        pr = GRN + cast3d.woolly(dict(x=-0.9, y=0, z=-0.4, yaw=0.4, smile=1.0)) + cast3d.rocco(dict(x=0.6, y=0, z=0, mane=0.0, smile=1.0, acc=('woolmane',)))
        return pr, Camera((0.2, 1.3, 4.8), (0.0, 1.0, 0), 48), B.SKY_MEADOW

    def icon_sunset():
        pr = GRN + B.throne(0, -0.8) + B.gold_frame(0, 0.6, 0.0, 2.6, 2.0, 0.3)
        pr += [Ell((2.4, 1.0, -6.0), np.eye(3) * 0.9, (255, 150, 60), 0.0, None, True)]
        return pr, Camera((0.0, 1.4, 5.6), (0.6, 1.0, -1.0), 50), B.SKY_GOLDEN

    for k, fn in (('portrait', icon_portrait), ('half', icon_half), ('sunmane', icon_sun), ('wool', icon_wool), ('sunset', icon_sunset)):
        s.icon(k, fn)

    # ================================================================ A: HOOK at the cliff-top barber shop (0 - 37)
    # The mirror stands in FRONT of Rocco (behind the camera), so when he looks at it he looks right at us.
    s.touch(0.0, 16.0, 'rocco', 'billy')
    X(ROC, 0.0, 'proud', 0.0, snd='')
    BIL.arms(0.0, ((0.35, 0.0), (1.9, 1.1)), 0.01)
    s.title(0.4, 3.9, 'Half a Mane?!')
    fixed(0.0, (2.0, 1.5, 2.5), (-0.1, 1.15, -1.3), 46, pos2=(1.6, 1.5, 2.1), look2=(-0.15, 1.2, -1.3))
    for k in range(4):
        s.sfx(0.3 + 0.9 * k, 'clipbuzz', 0.5)
    s.sfx(0.2, 'wind', 0.3)
    s.sfx(1.4, 'bird', 0.4)
    BIL.osc_add(0.4, 3.8, 'head_nod', 0.08, 5.0)
    BIL.drive(0.6, 3.6, lambda t: dict(armR=(1.9 + 0.12 * math.sin(t * 9), 1.1)))
    X(BIL, 0.5, 'worried', 0.0, snd='', eyes_big=1.15)
    acc(BIL, 0.5, add=('sweat',))
    # Rocco admires his mane in the mirror (= the camera)
    ROC.arms(2.0, 'hips', 0.3)
    X(ROC, 2.1, 'grin', 0.6)
    ROC.osc_add(2.2, 3.6, 'head_roll', 0.06, 6.0)
    s.shot(3.0, 'close', ['rocco'], ang=-12, zoom=1.05)
    # the proud ROAR
    X(ROC, 4.0, 'shock', 0.0, snd='', eyes_big=1.15, pupil=0.9, mouth=1.0, mouth_w=1.0, brow=0.8, brow_h=0.0)
    ROC.set(4.0, 0.15, head_nod=-0.2)
    ROC.shake(4.0, 4.9, 0.02, 30)
    s.sfx(4.05, 'roar', 1.0)
    # Billy jumps with fright - the clipper sweeps across the right half: ZZZIP
    fixed(4.6, (1.9, 1.7, 2.3), (-0.05, 1.25, -1.3), 48)
    BIL.jump(4.7, 5.35, None, 0.45)
    X(BIL, 4.7, 'shock', 0.9, snd='bleat', eyes_big=1.35, pupil=0.5)
    BIL.arms(4.75, ((2.4, 0.3), (1.2, 1.2)), 0.25)
    s.sfx(4.9, 'clipper', 1.0)
    ROC.set(5.0, 0.8, mane=0.0)
    tufts.append((5.05, 'mane', 14))
    ROC.set(4.95, 0.2, head_nod=0.0)
    X(ROC, 5.2, 'proud', 0.0, snd='', squint=0.85)
    # hair rains down - Rocco (eyes closed, proud) has no idea; Billy hides the clipper behind his back
    fixed(6.0, (0.9, 1.4, 1.7), (-0.25, 1.3, -1.2), 46)
    s.sfx(6.1, 'rustle', 0.5)
    BIL.arms(6.6, ((0.35, 0.0), (0.6, -0.9)), 0.3)
    X(BIL, 6.6, 'scared', 0.6, eyes_big=1.3)
    fixed(8.0, (2.1, 1.45, 0.3), (0.3, 1.3, -1.5), 36)
    s.sfx(8.4, 'gulp', 0.8)
    BIL.set(8.4, 0.12, head_nod=0.12).set(8.6, 0.12, head_nod=0.0)
    # double-take + SHOCK (he looks into the mirror = at us)
    s.shot(9.4, 'close', ['rocco'], ang=22, zoom=1.0)
    X(ROC, 9.4, 'happy', 0.4, snd='small_roar')
    ROC.set(10.1, 0.25, head_turn=0.5)
    s.sfx(10.4, 'whoosh', 0.5)
    ROC.set(10.5, 0.15, head_turn=0.0)
    X(ROC, 10.7, 'shock', 1.0, eyes_big=1.4, pupil=0.45)
    ROC.squash(10.7, 1.12, 0.4)
    s.shot(10.6, 'close', ['rocco'], ang=28, zoom=0.82)
    # touches the bald side - squeak - angry at Billy
    ROC.arms(12.3, ((0.35, 0.0), (2.6, 0.75)), 0.3)
    s.sfx(12.6, 'squeak', 0.8)
    s.sfx(12.9, 'squeak', 0.7)
    X(ROC, 13.2, 'sad', 0.6, eyes_big=1.15)
    ROC.set(14.0, 0.3, head_turn=0.85)
    X(ROC, 14.1, 'angry', 0.9)
    ROC.arms(14.1, 'down', 0.25)
    fixed(14.0, (1.3, 1.45, 2.0), (-0.1, 1.2, -1.4), 48)
    s.sfx(14.6, 'roar', 0.8)
    BIL.set(14.6, 0.2, head_roll=0.25, lean=-0.2)
    X(BIL, 14.6, 'scared', 0.7, eyes_big=1.3)
    # Billy steps out and points at the poster: the King's Portrait at sunset
    BIL.set(15.3, 0.25, head_roll=0.0, lean=0.0)
    BIL.walk(15.3, 16.0, (1.1, -0.5), 'stroll')
    BIL.face(16.0, 2.6, 0.3)
    BIL.arms(16.1, ((0.35, 0.0), (1.45, 0.95)), 0.25)
    acc(BIL, 16.1, add=('pointR',))
    ROC.set(15.8, 0.3, head_turn=0.0)
    ROC.face(16.0, 2.45, 0.5)
    s.sfx(16.2, 'ding', 0.6)
    fixed(16.4, (POST[0] + 0.1, 1.45, POST[2] + 2.5), (POST[0], 1.3, POST[2]), 40)
    s.bubble(17.8, 20.4, 'rocco', 'portrait')
    fixed(17.6, (1.45, 1.6, -2.9), (-0.45, 1.3, -1.2), 50)
    s.sfx(17.9, 'sparkle', 0.5)
    X(ROC, 17.9, 'love', 0.6, snd='aww')
    s.bubble(20.6, 23.0, 'rocco', 'half')
    X(ROC, 20.7, 'scared', 0.8, eyes_big=1.3)
    s.sfx(20.9, 'giggle', 0.5)
    ROC.shake(21.0, 22.6, 0.02, 25)
    # Kami appears OUT OF the hut wall (camouflage: eyes closed, wall colour) and jumps down with his camera
    KAM.hide(0.0, 23.0)
    KAM.set(0.0, 0.01, blink=1.0)
    fixed(23.0, (KAM0[0] + 0.5, 1.15, KAM0[1] + 2.6), (KAM0[0] + 0.1, 0.95, KAM0[1]), 40)
    KAM.set(23.3, 0.3, blink=0.0)
    s.sfx(23.3, 'pop', 0.5)
    hue(23.6, 0.0, 0.8)
    X(KAM, 24.0, 'grin', 0.6)
    KAM.jump(24.6, 25.2, (KAM1[0], KAM1[1]), 0.4, y1=0.0)
    s.sfx(25.2, 'thump', 0.5)
    acc(KAM, 25.2, add=('camera',))
    KAM.walk(25.3, 26.3, (KAM2[0], KAM2[1]), 'scurry')
    KAM.face(26.3, KAM2Y, 0.25)
    X(ROC, 24.2, 'shock', 0.5, snd='gasp')
    X(BIL, 24.2, 'shock', 0.5, snd='gasp')
    fixed(25.2, (2.2, 1.5, 2.6), (-0.9, 0.95, -0.6), 54)
    # FLASH - Rocco tries to hide the bald side: silly pose
    ROC.face(25.6, ROCKY, 0.4)
    ROC.arms(26.2, ((2.3, 0.5), (2.7, 0.7)), 0.2)
    ROC.set(26.2, 0.2, head_roll=-0.35, lean=0.15)
    X(ROC, 26.2, 'scared', 0.6, eyes_big=1.3, pupil=0.6)
    fixed(26.4, (0.7, 1.5, 1.7), (-0.5, 1.3, -1.2), 48)
    snap(26.9)
    # Kami looks at his picture - laughs - turns PINK
    fixed(27.8, (-0.2, 0.95, -0.5), (KAM2[0], 0.78, KAM2[1]), 40)
    KAM.set(27.8, 0.3, head_nod=0.25)
    KAM.set(28.4, 0.2, head_nod=0.0)
    X(KAM, 28.5, 'laugh', 0.8)
    KAM.laugh(28.5, 30.0, 12.0)
    hue(28.6, 1.0, 0.4)
    # the cape: Rocco tears it off - the wind takes it over the cliff
    ROC.set(29.9, 0.3, head_roll=0.0, lean=0.0)
    ROC.face(29.9, 0.0, 0.4)
    ROC.arms(29.9, 'down', 0.3)
    X(ROC, 30.0, 'grumpy', 0.7)
    ROC.arms(30.4, ((2.6, 0.4), (2.6, 0.4)), 0.25)
    acc(ROC, 30.65, rem=('cape',))
    s.sfx(30.6, 'whoosh_up', 0.8)
    s.sfx(30.7, 'wind', 0.8)
    cape_t = 30.65
    fixed(30.2, (2.6, 1.6, 2.4), (-1.2, 1.9, -2.6), 56)
    ROC.arms(31.5, ((0.6, 0.6), (0.6, 0.6)), 0.3)
    X(ROC, 31.8, 'sad', 0.7)
    ROC.set(31.8, 0.3, head_nod=0.25)
    # Billy's idea: sunflower petals!
    fixed(32.6, (2.8, 1.4, 1.6), (1.1, 1.2, -0.5), 40)
    acc(BIL, 32.6, rem=('pointR',))
    BIL.face(32.6, 0.6, 0.3)
    BIL.arms(32.8, 'point_up', 0.2)
    s.sfx(32.9, 'ding', 0.7)
    X(BIL, 32.9, 'grin', 0.6)
    s.bubble(33.1, 35.2, 'billy', 'sunmane')
    s.shot(34.2, 'medium', ['rocco'], ang=18, zoom=1.0)
    ROC.set(34.3, 0.3, head_nod=0.0)
    X(ROC, 34.4, 'determined', 0.7)
    ROC.set(34.8, 0.25, sit=0.0, y=0.0)
    ROC.place(34.8, CH[0] - 0.2, CH[1] + 0.9, y=0.0, yaw=-1.2)
    # off they go (Billy hops from rock to rock, Rocco tiptoes behind, Kami scurries)
    fixed(35.0, (-1.4, 1.6, 5.4), (-4.4, 0.9, -0.1), 58)
    BIL.arms(35.0, 'down', 0.2)
    BIL.place(35.0, -2.6, -0.2, y=0.0, yaw=-1.3)
    BIL.jump(35.2, 35.75, (-4.6, -0.9), 0.6, y1=0.38)
    s.sfx(35.75, 'stamp', 0.5)
    BIL.jump(35.9, 36.5, (-6.4, 0.1), 0.6, y1=0.45)
    s.sfx(36.5, 'stamp', 0.5)
    s.sfx(35.4, 'bleat', 0.4)
    ROC.walk(35.0, 36.9, (-3.6, 0.9), 'tiptoe')
    KAM.place(35.0, -1.2, 1.5, yaw=-1.4)
    KAM.walk(35.0 + 0.05, 36.9, (-2.8, 1.7), 'scurry')
    s.fade(36.9, 0.7)

    # ================================================================ B: the sunflower valley (37 - 96)
    VX = VAL
    ROC.place(37.0, VX - 5.0, 2.9, yaw=1.7)
    BIL.place(37.0, VX - 6.4, 3.1, y=0.0, yaw=1.7)
    BIL.arms(37.0, 'down', 0.01)
    KAM.place(37.0, VX - 7.4, 3.6, yaw=1.7)
    hue(37.0, 0.0, 0.01, snd=False)
    X(ROC, 37.0, 'neutral', 0.0, snd='')
    fixed(37.0, (VX - 2.5, 2.0, 7.4), (VX - 1.5, 1.3, -1.6), 56)
    s.sfx(37.3, 'bird', 0.5)
    s.sfx(38.0, 'buzz', 0.25)
    ROC.walk(37.3, 40.2, (F1[0] - 0.95, F1[1] + 0.65), 'sneak')
    BIL.walk(37.6, 40.6, (F1[0] - 1.6, F1[1] + 1.5), 'stroll')
    KAM.walk(37.6, 40.6, (F1[0] - 2.5, F1[1] + 1.9), 'scurry')
    X(ROC, 37.6, 'sneaky', 0.4)
    # picking petals: Billy plucks them, sticks them on the bald half one by one
    fixed(40.3, (F1[0] + 2.0, 1.7, F1[1] + 4.2), (F1[0] - 0.6, 1.1, F1[1] + 0.9), 50)
    ROC.face(40.3, 2.4, 0.3)
    BIL.walk(40.6, 41.4, (F1[0] - 0.15, F1[1] + 0.95), 'stroll')
    BIL.face(41.4, 3.0, 0.2)
    pluck_t = [42.0, 42.7, 43.4, 44.1, 44.8, 45.5, 46.2]
    for k, tp in enumerate(pluck_t):
        BIL.arms(tp - 0.3, ((0.35, 0.0), (2.4, 0.6)), 0.2)
        s.sfx(tp, 'pop', 0.6)
        BIL.arms(tp + 0.1, ((0.35, 0.0), (1.6, 1.1)), 0.2)
    s.touch(40.4, 50.0, 'rocco', 'billy')
    fixed(42.0, (F1[0] + 1.3, 2.1, F1[1] + 3.6), (F1[0] - 0.4, 1.7, F1[1]), 44)
    s.shot(44.0, 'close', ['rocco'], ang=40, zoom=1.05)
    X(ROC, 44.2, 'worried', 0.4, snd='ooh')
    acc(ROC, 45.0, add=('sunmane',))
    s.sfx(45.0, 'sparkle', 0.6)
    # the flower is half bald now too!
    fixed(46.4, (F1[0] + 0.5, 2.0, F1[1] + 2.8), (F1[0], 2.0, F1[1]), 38)
    s.sfx(46.6, 'boing', 0.5)
    X(BIL, 47.0, 'grin', 0.5, snd='giggle')
    # Rocco: proud reveal
    BIL.walk(47.2, 47.8, (F1[0] - 0.6, F1[1] + 2.1), 'stroll')
    BIL.walk(47.8, 48.5, (F1[0] - 2.1, F1[1] + 1.3), 'stroll')
    BIL.face(48.5, 1.2, 0.2)
    s.shot(47.8, 'close', ['rocco'], ang=34, zoom=0.95)
    ROC.face(47.8, 0.3, 0.3)
    X(ROC, 48.0, 'proud', 0.9)
    ROC.arms(48.2, 'hips', 0.3)
    ROC.squash(48.2, 1.08, 0.5)
    s.sfx(48.3, 'sparkle', 0.6)
    BIL.arms(48.6, 'thumbs', 0.3)
    acc(BIL, 48.6, add=('thumbR',))
    # Kami pops out from behind a sunflower (yellow -> green), FLASH - a bee lands on Rocco's nose at that moment
    KAM.place(49.5, F1[0] + 0.6, F1[1] + 3.3, yaw=-2.6)
    KAM.set(49.5, 0.01, hue=4.0)
    acc(KAM, 49.5, add=('camera',))
    fixed(49.6, (F1[0] + 3.0, 1.4, F1[1] + 5.4), (F1[0] + 0.1, 1.0, F1[1] + 1.8), 50)
    hue(49.8, 0.0, 0.5)
    X(KAM, 50.0, 'grin', 0.6)
    bee_nose = (50.6, 53.8)
    s.sfx(50.6, 'buzz', 0.7)
    s.shot(51.0, 'close', ['rocco'], ang=10, zoom=0.85)
    X(ROC, 51.3, 'shock', 0.6, snd='gasp', eyes_big=1.25)
    ROC.look(51.3, ((0.35, -0.55), (-0.35, -0.55)))
    snap(52.0)
    s.shot(52.8, 'close', ['kami'], ang=0, zoom=1.35)
    X(KAM, 52.9, 'laugh', 0.8)
    KAM.laugh(52.9, 54.4, 12.0)
    hue(53.0, 1.0, 0.4)
    # the bees think his head is a flower - SWARM - chase through the sunflowers
    ROC.look(53.8, (0.0, 0.0))
    fixed(53.8, (F1[0] - 3.0, 2.4, F1[1] + 5.2), (HIVE[0] + 2.0, 1.6, HIVE[1]), 52)
    swarm0 = 54.0
    s.sfx(54.0, 'buzz_big', 0.9)
    s.shot(55.6, 'close', ['rocco'], ang=20, zoom=0.9)
    X(ROC, 55.7, 'shock', 1.0, eyes_big=1.4, pupil=0.45)
    ROC.squash(55.7, 1.12, 0.35)
    acc(BIL, 56.0, rem=('thumbR',))
    BIL.arms(56.0, 'cover_eyes', 0.2)
    X(BIL, 56.0, 'scared', 0.5)
    ROC.arms(56.6, 'up', 0.2)
    s.sfx(56.6, 'eek', 0.8)
    # zig-zag panic dash between the rows (paths bend around the stems)
    CX, CZ = VX + 3.0, 0.9
    path = [(VX + 0.4, 2.5), (VX + 1.6, 1.6), (VX + 2.0, 2.7), (CX, CZ + 1.15)]
    tt0 = 56.9
    BIL.walk(57.9, 59.6, (CX, CZ), 'dash')
    s.touch(56.0, 66.0, 'rocco', 'billy')
    for k, p in enumerate(path):
        ROC.walk(tt0 + k * 0.85, tt0 + (k + 1) * 0.85, p, 'dash')
    for k in range(4):
        s.sfx(tt0 + 0.2 + 0.85 * k, 'step', 0.4)
    s.sfx(57.4, 'eek', 0.6)
    fixed(56.9, (VX - 1.0, 1.7, 6.2), (VX - 1.0, 1.0, 0.8), 54, pos2=(VX + 3.0, 1.7, 6.0), look2=(VX + 3.4, 1.0, 0.8))
    s.shot(59.0, 'medium', ['rocco'], ang=-60, zoom=1.15)
    # around Billy twice - Billy spins dizzy
    BIL.face(59.6, 0.0, 0.2)
    BIL.arms(59.7, 'down', 0.2)
    circ0 = tt0 + 4 * 0.85

    def circle_billy(t):
        u = (t - circ0) / 2.4
        a = u * 4 * math.pi
        return dict(x=CX + 1.15 * math.sin(a), z=CZ + 1.15 * math.cos(a), yaw=a + math.pi / 2, walk=t * 17, walk_amp=1.4, lean=0.3)
    ROC.drive(circ0, circ0 + 2.4, circle_billy)
    ROC.place(circ0 + 2.4, CX, CZ + 1.15, yaw=1.57)
    BIL.drive(circ0, circ0 + 2.4, lambda t: dict(yaw=(t - circ0) / 2.4 * 4 * math.pi))
    BIL.face(circ0 + 2.4, 0.0, 0.1)
    s.sfx(circ0, 'whoosh', 0.6)
    s.sfx(circ0 + 1.2, 'whoosh', 0.6)
    fixed(circ0, (CX + 0.4, 3.6, CZ + 4.4), (CX, 0.8, CZ), 52)
    dizzy(BIL, circ0 + 2.4, 1.6)
    # dash for the pond and DIVE in
    ROC.walk(circ0 + 2.4 + 0.05, circ0 + 3.4, (PND[0] - 2.2, PND[1] - 0.2), 'dash')
    dive = circ0 + 3.5
    ROC.jump(dive, dive + 0.6, (PND[0], PND[1]), 0.8, y1=-0.95)
    ROC.arms(dive, 'up', 0.15)
    s.sfx(dive, 'whoosh', 0.6)
    s.sfx(dive + 0.6, 'splash', 1.0)
    splashes.append((dive + 0.6, PND[0], PND[1], 1.3))
    fixed(dive - 0.6, (PND[0] - 1.0, 1.6, PND[1] + 4.6), (PND[0] - 0.4, 0.5, PND[1]), 50)
    acc(ROC, dive + 0.62, add=('wet',), rem=('sunmane',))
    petals_float = dive + 0.62
    # under water: only the head pops up - the bees give up and fly home
    ROC.arms(dive + 0.7, 'down', 0.2)
    X(ROC, dive + 1.4, 'worried', 0.5, snd='blub')
    ROC.set(dive + 1.4, 0.3, y=-0.8)
    s.sfx(dive + 1.6, 'bubbles', 0.6)
    s.shot(dive + 1.6, 'close', ['rocco'], ang=10, zoom=0.95)
    s.sfx(dive + 2.4, 'buzz', 0.5)
    bees_home = dive + 2.0
    # out of the pond: wet, the petals float away. Big wet shake - sprays Billy + Kami
    out0 = dive + 4.2
    ROC.jump(out0, out0 + 0.7, (PND[0] - 2.25, PND[1] - 0.3), 0.6, y1=0.0)
    s.sfx(out0, 'splash', 0.6)
    s.touch(out0 - 0.2, out0 + 1.0, 'rocco')
    BIL.place(out0, PND[0] - 3.7, PND[1] - 0.6, y=0.0, yaw=1.2)
    KAM.place(out0, PND[0] - 3.5, PND[1] + 0.6, yaw=1.6)
    acc(KAM, out0, rem=('camera',))
    hue(out0, 0.0, 0.01, snd=False)
    fixed(out0, (PND[0] - 2.6, 1.5, PND[1] + 4.0), (PND[0] - 2.8, 0.8, PND[1]), 50)
    shake0 = out0 + 1.3
    ROC.face(shake0 - 0.3, -1.5, 0.2)
    ROC.osc_add(shake0, shake0 + 1.2, 'head_turn', 0.6, 30.0).osc_add(shake0, shake0 + 1.2, 'roll', 0.12, 30.0)
    s.sfx(shake0, 'splash', 0.7)
    s.sfx(shake0 + 0.5, 'drip', 0.6)
    acc(ROC, shake0 + 1.3, rem=('wet',))
    X(BIL, shake0 + 0.4, 'shock', 0.6, snd='bleat')
    X(KAM, shake0 + 0.4, 'grumpy', 0.6)
    hue(shake0 + 0.6, 3.0, 0.4)
    BIL.shake(shake0 + 1.4, shake0 + 2.2, 0.03, 28)
    # sad on the bank
    s.shot(shake0 + 1.6, 'medium', ['rocco'], ang=20, zoom=1.0)
    ROC.face(shake0 + 1.6, 0.4, 0.3)
    ROC.set(shake0 + 1.9, 0.3, sit=1.0)
    X(ROC, shake0 + 2.0, 'sad', 0.8)
    ROC.set(shake0 + 2.0, 0.4, head_nod=0.3)
    # Billy's next idea: wool! (sheep on the hill)
    t_idea = shake0 + 4.4
    s.shot(t_idea, 'medium', ['billy'], ang=10, zoom=1.1)
    BIL.face(t_idea, 0.4, 0.3)
    BIL.arms(t_idea + 0.2, 'point_up', 0.2)
    s.sfx(t_idea + 0.3, 'ding', 0.7)
    X(BIL, t_idea + 0.3, 'grin', 0.6)
    s.bubble(t_idea + 0.6, t_idea + 3.0, 'billy', 'wool')
    s.sfx(t_idea + 1.2, 'baa', 0.5)
    s.shot(t_idea + 2.2, 'close', ['rocco'], ang=25, zoom=1.0)
    ROC.set(t_idea + 2.3, 0.3, head_nod=0.0)
    X(ROC, t_idea + 2.5, 'grin', 0.8)
    ROC.set(t_idea + 3.2, 0.25, sit=0.0)
    hue(t_idea + 3.0, 0.0, 0.5)
    ROC.walk(t_idea + 3.4, t_idea + 5.2, (PND[0] - 2.4, PND[1] + 2.0), 'stroll')
    ROC.walk(t_idea + 5.2, 83.9, (PND[0] + 2.2, PND[1] + 2.6), 'stroll')
    BIL.walk(t_idea + 3.6, t_idea + 5.6, (PND[0] - 3.6, PND[1] + 2.2), 'stroll')
    BIL.walk(t_idea + 5.6, 83.9, (PND[0] + 0.8, PND[1] + 3.0), 'stroll')
    KAM.walk(t_idea + 3.6, t_idea + 6.0, (PND[0] - 4.4, PND[1] + 2.9), 'scurry')
    KAM.walk(t_idea + 6.0, 83.9, (PND[0] - 0.6, PND[1] + 3.7), 'scurry')
    fixed(t_idea + 3.4, (PND[0] - 1.6, 2.6, PND[1] + 9.4), (PND[0] - 0.6, 0.8, PND[1] + 1.8), 50)
    s.fade(83.9, 0.7)

    # ================================================================ C: the sheep meadow (96 - 150)
    MX = MEA
    ROC.place(84, MX - 4.6, 1.2, yaw=1.57)
    ROC.arms(84, 'down', 0.01)
    BIL.place(84, MX - 5.6, 0.7, y=0.0, yaw=1.57)
    BIL.arms(84, 'down', 0.01)
    acc(BIL, 84, add=('scissorsR',), rem=('clipperR', 'combL', 'sweat'))
    KAM.place(84, MX - 6.4, 1.6, yaw=1.57)
    WOO.set(84, 0.01, head_nod=0.35)
    WOO.osc_add(84, 88, 'head_nod', 0.08, 7.0)
    fixed(84, (MX - 1.6, 1.8, 6.6), (MX - 0.2, 0.9, 0.4), 56)
    for k in range(4):
        s.sfx(84.3 + 0.9 * k, 'munch', 0.5)
    s.sfx(85, 'baa', 0.6)
    s.sfx(84.4, 'bird', 0.4)
    ROC.walk(84.2, 86.6, (MX - 1.2, 1.4), 'tiptoe')
    BIL.walk(84.3, 86.8, (MX - 0.6, 0.4), 'stroll')
    KAM.walk(84.3, 87, (MX - 2.3, 2.0), 'scurry')
    # Billy the barber offers Woolly a trim (snips in the air); she loves it
    fixed(87, (MX + 1.0, 1.4, 4.4), (MX + 1.1, 1.0, 0.4), 46)
    WOO.set(87, 0.3, head_nod=0.0)
    WOO.face(87.1, -0.9, 0.3)
    X(WOO, 87.3, 'happy', 0.6)
    BIL.face(87, 1.57, 0.2)
    BIL.arms(87.4, ((0.35, 0.0), (1.9, 0.9)), 0.2)
    BIL.osc_add(87.5, 89, 'head_roll', 0.08, 6.0)
    for k in range(3):
        s.sfx(87.6 + 0.4 * k, 'snip', 0.6)
    X(BIL, 87.6, 'grin', 0.6)
    s.touch(88, 108, 'billy', 'woolly')
    BIL.walk(88.8, 89.4, (MX + 0.7, 0.45), 'stroll')
    snip_t = [89.8, 90.4, 91, 91.6]
    for tp in snip_t:
        s.sfx(tp, 'snip', 0.8)
        BIL.arms(tp - 0.15, ((0.35, 0.0), (1.4, 1.2)), 0.15)
        BIL.arms(tp + 0.15, ((0.35, 0.0), (1.7, 0.9)), 0.15)
        tufts.append((tp, 'wool', 3))
    fixed(89.6, (MX + 1.15, 1.35, 2.75), (MX + 1.6, 1.15, 0.4), 34)
    X(WOO, 90, 'laugh', 0.6)
    WOO.laugh(90, 91.6, 10.0)
    acc(BIL, 92, add=('woolballL',))
    # the wool mane
    fixed(92.2, (MX - 0.4, 1.5, 4.6), (MX - 0.9, 1.1, 0.9), 46)
    ROC.face(92.0, 0.6, 0.4)
    BIL.walk(92.3, 93.3, (MX - 0.55, 0.55), 'stroll')
    s.touch(93, 97, 'rocco', 'billy')
    BIL.face(93.3, -1.0, 0.2)
    BIL.arms(93.4, ((2.5, 0.8), (1.5, 1.0)), 0.25)
    acc(BIL, 94, rem=('woolballL',))
    acc(ROC, 94, add=('woolmane',))
    s.sfx(94, 'rustle', 0.6)
    s.sfx(94.2, 'sparkle', 0.6)
    s.shot(94.4, 'close', ['rocco'], ang=34, zoom=0.95)
    X(ROC, 94.6, 'proud', 0.8)
    ROC.arms(94.6, ((0.35, 0.0), (2.6, 0.7)), 0.3)
    ROC.osc_add(95, 96.4, 'head_roll', 0.05, 6.0)
    BIL.walk(95, 96, (MX - 1.7, -0.5), 'stroll')
    BIL.face(96, 0.6, 0.2)
    # FLASH - Rocco poses ... with his eyes closed. Kami turns yellow (happy anyway)
    acc(KAM, 96.4, add=('camera',))
    KAM.face(96.4, 0.9, 0.2)
    ROC.face(96.6, -1.0, 0.3)
    ROC.arms(96.8, ((2.6, -0.2), (2.6, -0.2)), 0.25)
    X(ROC, 96.9, 'proud', 0.0, snd='', squint=0.8)
    fixed(96.6, (MX - 0.3, 1.4, 5.4), (MX - 1.6, 1.0, 1.6), 50)
    snap(97.6)
    s.shot(98.4, 'close', ['kami'], ang=0, zoom=1.4)
    X(KAM, 98.5, 'grin', 0.7)
    hue(98.6, 4.0, 0.4)
    KAM.arms(98.9, 'thumbs', 0.2)
    acc(KAM, 98.9, rem=('camera',), add=('thumbR',))
    # Woolly sees the wool - thinks Rocco is ANOTHER SHEEP - love! playful run-up and headbutt
    s.shot(100, 'close', ['woolly'], ang=-10, zoom=1.0)
    WOO.face(100, -1.4, 0.3)
    X(WOO, 100.3, 'love', 0.9)
    WOO.set(100.3, 0.3, flap=1.0)
    s.sfx(100.9, 'baa', 0.8)
    WOO.walk(101.6, 102.4, (MX + 1.9, 0.9), 'stroll')
    ROC.arms(101.6, 'down', 0.2)
    ROC.face(101.4, 1.57, 0.3)
    X(ROC, 101.6, 'worried', 0.6, snd='ooh')
    fixed(102.4, (MX + 0.2, 1.5, 5.4), (MX - 0.3, 0.9, 0.6), 56)
    WOO.walk(102.6, 103.25, (MX - 0.55, 1.2), 'dash')
    s.sfx(102.6, 'step', 0.5)
    s.touch(103, 106, 'rocco', 'woolly')
    s.sfx(103.25, 'bonk', 1.0)
    # Rocco flies back into the haystack (the haystack is behind him, toward -x?)
    ROC.jump(103.3, 104.3, (HAY[0] - 0.05, HAY[1] + 0.35), 1.2, y1=0.55)
    ROC.drive(103.3, 104.3, lambda t: dict(roll=-2 * math.pi * (t - 103.3) / 1.0))
    X(ROC, 103.3, 'shock', 0.7, snd='eek', eyes_big=1.35)
    s.touch(103.3, 112, 'rocco')
    tufts.append((103.3, 'woolhead', 8))
    acc(ROC, 103.35, rem=('woolmane',))
    s.sfx(104.3, 'crunch', 0.9)
    s.sfx(104.35, 'rustle', 0.8)
    straws.append((104.3, (HAY[0], 1.0, HAY[1] + 0.3)))
    fixed(103.3, (MX + 0.6, 1.8, 5.8), (MX - 2.0, 1.0, 0.0), 56)
    ROC.set(104.3, 0.1, sit=1.0)
    acc(ROC, 104.4, add=('hay',))
    ROC.set(104.35, 0.2, yaw=0.3)
    dizzy(ROC, 104.6, 1.6)
    fixed(104.6, (HAY[0] + 0.7, 1.6, HAY[1] + 3.6), (HAY[0], 1.35, HAY[1] + 0.35), 44)
    # Woolly: wait ... a LION?! - runs away; Billy facepalms
    s.shot(106.4, 'close', ['woolly'], ang=-5, zoom=0.95)
    WOO.face(106.2, 1.4, 0.3)
    X(WOO, 106.5, 'shock', 0.9, eyes_big=1.4, pupil=0.45)
    WOO.squash(106.5, 1.1, 0.3)
    s.sfx(107.3, 'eek', 0.7)
    WOO.walk(107.6, 108.6, (MX - 1.2, 3.4), 'dash')
    WOO.walk(108.6, 110.6, (MX - 7.5, 3.6), 'dash')
    WOO.hide(110.6, 163)
    fixed(107.4, (MX - 1.0, 1.6, 6.0), (MX - 3.0, 0.8, 1.0), 56)
    BIL.arms(108.6, 'facepalm', 0.25)
    s.sfx(108.7, 'knock', 0.5)
    acc(KAM, 108.6, rem=('thumbR',))
    X(BIL, 108.8, 'grumpy', 0.6)
    # Kami camouflages in the hay (yellow), pops up next to Rocco - FLASH: hay-head lion
    KAM.place(109.8, HAY[0] - 1.05, HAY[1] + 1.0, yaw=0.7)
    KAM.set(109.8, 0.01, hue=4.0)
    acc(KAM, 109.8, add=('camera',))
    s.shot(110.2, 'medium', ['rocco'], ang=-30, zoom=1.0)
    X(ROC, 110.3, 'grumpy', 0.6)
    ROC.shake(110.3, 111, 0.02, 28)
    s.sfx(110.4, 'rustle', 0.6)
    KAM.face(111.4, 1.0, 0.2)
    X(KAM, 111.5, 'grin', 0.6)
    s.shot(111.4, 'full', ['kami', 'rocco'], ang=-50, zoom=1.0)
    X(ROC, 112, 'shock', 0.6, snd='gasp', eyes_big=1.3)
    ROC.arms(112, 'out', 0.15)
    snap(112.4)
    hue(112.9, 0.0, 0.4)
    X(KAM, 113, 'laugh', 0.6)
    KAM.laugh(113, 114.4, 12.0)
    # out of the hay, shaking straw off; the sun has moved - time is running out
    ROC.set(114.2, 0.3, sit=0.0, y=0.0)
    ROC.place(114.6, HAY[0] - 0.45, HAY[1] + 1.55, yaw=0.0)
    s.touch(112, 118, 'rocco', 'kami')
    straws.append((114.8, (HAY[0] - 0.45, 1.4, HAY[1] + 1.55)))
    ROC.osc_add(114.8, 115.8, 'head_turn', 0.5, 28.0)
    s.sfx(114.8, 'rustle', 0.8)
    acc(ROC, 115.8, rem=('hay',))
    fixed(114.4, (HAY[0] - 0.8, 1.6, HAY[1] + 5.4), (HAY[0] - 0.6, 1.1, HAY[1] + 1.0), 48)
    s.shot(116.4, 'medium', ['rocco'], ang=10, zoom=1.0)
    ROC.set(116.4, 0.4, head_nod=-0.35)
    ROC.look(116.4, (0.3, 0.8))
    X(ROC, 116.6, 'worried', 0.7, eyes_big=1.2)
    s.bubble(117, 119.6, 'rocco', 'sunset')
    s.sfx(117.2, 'tick', 0.5)
    s.sfx(117.8, 'tick', 0.5)
    s.sfx(118.4, 'tick', 0.5)
    ROC.look(119.4, (0.0, 0.0))
    ROC.set(119.4, 0.3, head_nod=0.0)
    # Billy pulls him along: on to the woods
    s.shot(120, 'full', ['billy', 'rocco'], ang=0, zoom=1.0)
    BIL.arms(120, 'down', 0.2)
    BIL.walk(120.2, 121.4, (HAY[0] - 1.0, HAY[1] + 2.2), 'stroll')
    s.touch(121, 138, 'rocco', 'billy')
    BIL.arms(121.4, ((0.35, 0.0), (1.4, 0.9)), 0.2)
    X(BIL, 121.5, 'determined', 0.6)
    ROC.face(121.8, 1.57, 0.3)
    ROC.walk(122.4, 126.4, (MX + 9.5, 2.2), 'stroll')
    BIL.walk(122.2, 126.4, (MX + 9.0, 2.8), 'stroll')
    KAM.walk(122.6, 126.4, (MX + 7.0, 2.8), 'scurry')
    fixed(122.2, (MX + 1.0, 1.7, 7.0), (MX + 4.0, 0.9, 1.6), 54, pos2=(MX + 3.0, 1.7, 7.0), look2=(MX + 6.0, 0.9, 1.8))
    s.caption(124.6, 127.6, 'Later...')
    s.fade(127.9, 0.7)

    # ================================================================ D: the nest-tree grove (140 - 205)
    GX = GRO
    T0 = 128
    ROC.place(T0, GX - 3.4, 1.6, yaw=1.4)
    ROC.arms(T0, 'down', 0.01)
    BIL.place(T0, GX - 4.4, 1.0, y=0.0, yaw=1.4)
    acc(BIL, T0, rem=('scissorsR',))
    KAM.place(T0, GX - 5.0, 2.1, yaw=1.4)
    acc(KAM, T0, rem=('camera',))
    hue(T0, 0.0, 0.01, snd=False)
    X(ROC, T0, 'sad', 0.0, snd='')
    ROC.set(T0, 0.01, head_nod=0.25)
    fixed(T0, (GX - 1.0, 1.8, 6.8), (GX - 1.0, 1.1, -0.6), 56)
    s.sfx(T0 + 0.3, 'bird', 0.5)
    s.sfx(T0 + 1.6, 'tweet', 0.4)
    ROC.walk(T0 + 0.2, T0 + 3.6, (STUMP[0] - 1.6, STUMP[1] + 1.9), 'walk')
    BIL.walk(T0 + 0.4, T0 + 3.8, (STUMP[0] - 3.0, STUMP[1] + 2.0), 'stroll')
    KAM.walk(T0 + 0.4, T0 + 3.8, (STUMP[0] - 3.7, STUMP[1] + 2.8), 'scurry')
    # he spots the round nest - it looks just like a mane!
    s.shot(T0 + 3.8, 'medium', ['rocco'], ang=-20, zoom=1.05)
    ROC.set(T0 + 3.8, 0.3, head_nod=-0.3)
    ROC.look(T0 + 3.8, (0.2, 0.7))
    X(ROC, T0 + 4.0, 'shock', 0.5, snd='ooh', eyes_big=1.2, mouth=0.4)
    fixed(T0 + 4.8, (NEST[0] - 0.6, 1.7, NEST[2] + 2.6), (NEST[0], 1.8, NEST[2]), 40)
    s.sfx(T0 + 5.0, 'sparkle', 0.5)
    s.shot(T0 + 6.4, 'close', ['rocco'], ang=20, zoom=1.0)
    ROC.look(T0 + 6.4, (0.0, 0.0))
    ROC.set(T0 + 6.4, 0.3, head_nod=0.0)
    X(ROC, T0 + 6.5, 'grin', 0.8)
    # onto the stump, lift the nest onto the bald half
    ROC.walk(T0 + 7.6, T0 + 8.6, (STUMP[0] - 0.75, STUMP[1] + 0.45), 'tiptoe')
    s.touch(T0 + 8.4, T0 + 13.0, 'rocco')
    ROC.jump(T0 + 8.7, T0 + 9.2, (STUMP[0], STUMP[1]), 0.45, y1=0.55)
    s.sfx(T0 + 9.2, 'stamp', 0.6)
    ROC.face(T0 + 9.3, 0.0, 0.3)
    fixed(T0 + 8.6, (STUMP[0] + 0.6, 1.8, STUMP[1] + 4.6), (STUMP[0], 1.7, STUMP[1] - 0.4), 48)
    ROC.arms(T0 + 9.6, 'up', 0.35)
    ROC.set(T0 + 9.6, 0.3, head_nod=-0.3)
    s.sfx(T0 + 10.1, 'rustle', 0.7)
    nest_take = T0 + 10.2
    ROC.arms(nest_take + 0.4, ((2.6, 0.2), (2.6, 0.2)), 0.3)
    ROC.set(nest_take + 0.4, 0.3, head_nod=0.0)
    acc(ROC, nest_take + 0.8, add=('nest',))
    s.sfx(nest_take + 0.8, 'pop', 0.6)
    ROC.arms(nest_take + 1.0, 'down', 0.3)
    ROC.jump(nest_take + 1.4, nest_take + 1.9, (STUMP[0] + 0.15, STUMP[1] + 1.1), 0.35, y1=0.0)
    s.sfx(nest_take + 1.9, 'thump', 0.6)
    # proud pose + FLASH - the egg in the nest wobbles on top of his head
    s.shot(nest_take + 2.0, 'close', ['rocco'], ang=34, zoom=1.0)
    X(ROC, nest_take + 2.2, 'proud', 0.8)
    ROC.arms(nest_take + 2.3, 'hips', 0.3)
    acc(KAM, nest_take + 2.0, add=('camera',))
    KAM.place(nest_take + 2.0, STUMP[0] - 1.6, STUMP[1] + 2.9, yaw=0.5)
    snap(nest_take + 3.4)
    s.shot(nest_take + 3.6, 'close', ['kami'], ang=0, zoom=1.0)
    X(KAM, nest_take + 3.8, 'shock', 0.6, eyes_big=1.3)
    acc(KAM, nest_take + 4.2, rem=('camera',), add=('pointR',))
    KAM.arms(nest_take + 4.2, 'point_up', 0.2)
    egg_wob = nest_take + 4.6
    s.shot(egg_wob, 'close', ['rocco'], ang=10, zoom=1.2, dy=0.25)
    s.sfx(egg_wob, 'knock', 0.5)
    s.sfx(egg_wob + 0.6, 'knock', 0.6)
    ROC.look(egg_wob + 0.3, ((0.25, 0.75), (-0.25, 0.75)))
    X(ROC, egg_wob + 0.3, 'worried', 0.5, snd='ooh', eyes_big=1.2)
    hatch = egg_wob + 1.4
    s.sfx(hatch, 'eggcrack', 1.0)
    s.sfx(hatch + 0.3, 'peep', 0.9)
    TIK.hides[:] = [(0.0, hatch)]
    # Tiko on the nest on Rocco's head (follows the head) until he hops down onto the nose
    nose_hop = hatch + 2.2

    def tiko_on_head(t):
        hp = np.array(hraw(ROC, t))
        q = ROC.pose_raw(t)
        yw = q['yaw']
        side = np.array([math.cos(yw), 0, -math.sin(yw)])
        p = hp + side * 0.15 + np.array([0, 0.36, 0])
        return dict(x=p[0], y=p[1], z=p[2], yaw=yw)
    TIK.drive(hatch, nose_hop, tiko_on_head)
    TIK.set(hatch, 0.01, eyes_big=1.2)
    TIK.set(hatch + 0.5, 0.2, flap=1.0).set(hatch + 1.0, 0.2, flap=0.0)
    X(TIK, hatch + 0.4, 'happy', 0.0, snd='')
    X(ROC, hatch + 0.2, 'shock', 0.8, eyes_big=1.38, pupil=0.45)
    s.shot(hatch + 0.2, 'close', ['rocco'], ang=0, zoom=1.25, dy=0.3)
    acc(TIK, hatch + 1.6, rem=('shell',))
    s.sfx(hatch + 1.6, 'pop', 0.5)

    def tiko_nose(t):
        hp = np.array(hraw(ROC, t))
        q = ROC.pose_raw(t)
        yw = q['yaw']
        fw = np.array([math.sin(yw), 0, math.cos(yw)])
        u = min(1.0, (t - nose_hop) / 0.45)
        top = hp + np.array([0, 0.36, 0])
        nose = hp + fw * 0.38 + np.array([0, -0.05, 0])
        p = top + (nose - top) * u + np.array([0, 0.25 * 4 * u * (1 - u), 0])
        return dict(x=p[0], y=p[1] - 0.12, z=p[2], yaw=yw + math.pi)
    nose_end = nose_hop + 4.6
    TIK.drive(nose_hop, nose_end, tiko_nose)
    s.sfx(nose_hop + 0.45, 'boing', 0.4)
    ROC.look(nose_hop + 0.5, ((0.3, -0.5), (-0.3, -0.5)))
    X(ROC, nose_hop + 0.5, 'shock', 0.6, snd='gasp', eyes_big=1.25)
    s.shot(nose_hop + 0.2, 'close', ['rocco'], ang=35, zoom=1.0)
    X(TIK, nose_hop + 1.0, 'love', 0.9, eyes_big=1.25)
    s.sfx(nose_hop + 1.4, 'peep', 0.8)
    s.sfx(nose_hop + 1.9, 'peep', 0.7)
    TIK.set(nose_hop + 1.2, 0.2, flap=1.0).set(nose_hop + 2.4, 0.2, flap=0.0)
    TIK.osc_add(nose_hop + 1.2, nose_hop + 3.0, 'roll', 0.12, 9.0)
    X(ROC, nose_hop + 2.4, 'love', 0.6, snd='aww')
    # mid-video SUBSCRIBE (calm moment: Rocco gently takes the chick back)
    s.subscribe(nose_hop + 2.6)
    s.shot(nose_hop + 2.8, 'medium', ['rocco'], ang=-25, zoom=1.0)
    ROC.arms(nose_hop + 3.2, ((0.35, 0.0), (1.4, 1.25)), 0.4)
    ROC.look(nose_hop + 3.4, (0.0, 0.0))
    # put the nest back on the branch (Tiko into it)
    back0 = nose_end
    TIK.hide(back0, back0 + 3.6)
    ROC.walk(back0, back0 + 0.8, (STUMP[0] - 0.5, STUMP[1] + 0.7), 'tiptoe')
    ROC.jump(back0 + 0.9, back0 + 1.4, (STUMP[0], STUMP[1]), 0.45, y1=0.55)
    s.sfx(back0 + 1.4, 'stamp', 0.5)
    ROC.face(back0 + 1.5, 0.0, 0.3)
    fixed(back0, (STUMP[0] + 0.6, 1.8, STUMP[1] + 4.8), (STUMP[0], 1.6, STUMP[1] - 0.4), 50)
    ROC.arms(back0 + 1.8, ((2.6, 0.2), (2.6, 0.2)), 0.3)
    nest_back = back0 + 2.3
    acc(ROC, nest_back, rem=('nest',))
    s.sfx(nest_back, 'rustle', 0.6)
    ROC.arms(nest_back + 0.4, 'down', 0.3)
    X(ROC, nest_back + 0.4, 'relieved', 0.6)
    ROC.jump(nest_back + 0.8, nest_back + 1.3, (STUMP[0] + 0.9, STUMP[1] + 1.2), 0.35, y1=0.0)
    s.sfx(nest_back + 1.3, 'thump', 0.5)
    # ... Tiko flutters down out of the nest and follows him
    flut = nest_back + 1.3
    TIK.place(flut, NEST[0], NEST[2], y=NEST[1] + 0.05, yaw=0.6)
    TIK.set(flut, 0.01, flap=1.0)
    TIK.osc_add(flut, flut + 1.2, 'flap', 0.6, 30.0)
    TIK.jump(flut + 0.05, flut + 1.2, (STUMP[0] + 0.5, STUMP[1] + 2.1), 0.3, y1=0.0)
    TIK.set(flut + 1.2, 0.1, flap=0.0)
    s.sfx(flut, 'flap', 0.6)
    s.sfx(flut + 1.2, 'peep', 0.8)
    fixed(flut - 0.2, (STUMP[0] + 2.6, 1.3, STUMP[1] + 5.0), (STUMP[0] + 0.6, 0.9, STUMP[1] + 0.6), 54)
    s.touch(flut, 193, 'tiko')
    s.touch(flut, 193, 'rocco', 'tiko')
    # Rocco walks on - stops - the chick bumps into his leg; walks faster - the chick runs faster
    w0 = flut + 1.6
    ROC.face(w0, 1.57, 0.3)
    ROC.walk(w0, w0 + 1.6, (GX + 2.8, 0.6), 'stroll')
    TIK.walk(w0 + 0.4, w0 + 1.9, (GX + 2.0, 0.65), 'scurry')
    s.sfx(w0 + 0.6, 'peep', 0.6)
    s.sfx(w0 + 1.2, 'peep', 0.6)
    s.shot(w0, 'full', ['rocco', 'tiko'], ang=-40, zoom=1.0)
    ROC.face(w0 + 2.0, -1.57, 0.3)
    s.shot(w0 + 2.0, 'close', ['rocco'], ang=0, zoom=1.0)
    X(ROC, w0 + 2.1, 'grumpy', 0.6)
    s.shot(w0 + 3.0, 'close', ['tiko'], ang=0, zoom=1.0)
    X(TIK, w0 + 3.1, 'happy', 0.8, eyes_big=1.25)
    TIK.set(w0 + 3.2, 0.2, flap=1.0).set(w0 + 3.8, 0.2, flap=0.0)
    ROC.face(w0 + 4.0, 1.57, 0.25)
    ROC.walk(w0 + 4.2, w0 + 5.4, (GX + 5.0, 1.0), 'dash')
    TIK.walk(w0 + 4.5, w0 + 5.6, (GX + 4.25, 1.05), 'scurry')
    s.sfx(w0 + 4.5, 'peep', 0.6)
    s.shot(w0 + 4.2, 'full', ['rocco', 'tiko'], ang=-50, zoom=1.0)
    # he gives in: picks Tiko up; Tiko snuggles into the bald half of the mane (a cosy nest!)
    s.touch(w0 + 5.4, 193, 'rocco', 'tiko')
    ROC.face(w0 + 5.8, -1.57, 0.3)
    ROC.set(w0 + 6.2, 0.3, sit=1.0)
    X(ROC, w0 + 6.4, 'relieved', 0.6)
    s.shot(w0 + 6.2, 'medium', ['rocco'], ang=20, zoom=1.0)
    cosy = w0 + 7.0

    def tiko_cosy(t):
        hp = np.array(hraw(ROC, t))
        q = ROC.pose_raw(t)
        yw = q['yaw']
        side = np.array([math.cos(yw), 0, -math.sin(yw)])
        u = min(1.0, (t - cosy) / 0.6)
        p0 = np.array(TIK.val('pos', cosy))
        start = np.array([p0[0], 0.0, p0[1]])
        end = hp + side * 0.2 + np.array([0, 0.18, -0.05])
        p = start + (end - start) * u + np.array([0, 0.5 * 4 * u * (1 - u), 0])
        return dict(x=p[0], y=p[1], z=p[2], yaw=yw)
    TIK.drive(cosy, 193, tiko_cosy)
    TIK.set(cosy, 0.2, flap=1.0).set(cosy + 0.6, 0.2, flap=0.0)
    s.sfx(cosy, 'flap', 0.6)
    s.sfx(cosy + 0.7, 'peep', 0.6)
    X(TIK, cosy + 1.0, 'happy', 0.0, snd='', squint=0.6)
    s.shot(cosy + 0.8, 'close', ['rocco'], ang=30, zoom=1.0)
    X(ROC, cosy + 1.2, 'happy', 0.5)
    # Kami: FLASH (lion with a chick in his bald patch) -> pink laugh
    KAM.place(cosy + 1.0, GX + 3.8, 2.4, yaw=-0.2)
    acc(KAM, cosy + 1.0, add=('camera',), rem=('pointR',))
    KAM.arms(cosy + 1.0, 'down', 0.01)
    s.shot(cosy + 2.6, 'full', ['kami', 'rocco'], ang=-30, zoom=1.0)
    ROC.arms(cosy + 2.8, 'out', 0.2)
    X(ROC, cosy + 2.8, 'shock', 0.5, snd='gasp', eyes_big=1.25)
    snap(cosy + 3.2)
    X(KAM, cosy + 3.8, 'laugh', 0.6)
    KAM.laugh(cosy + 3.8, cosy + 5.2, 12.0)
    hue(cosy + 3.9, 1.0, 0.4)
    ROC.arms(cosy + 4.0, 'down', 0.3)
    # the sun goes down - Rocco gives up: hands Tiko to Billy and walks away alone
    sg = cosy + 5.6
    s.shot(sg, 'medium', ['rocco'], ang=-10, zoom=1.05)
    ROC.set(sg, 0.4, head_nod=-0.3)
    ROC.look(sg, (-0.6, 0.6))
    X(ROC, sg + 0.2, 'worried', 0.7, eyes_big=1.2)
    s.sfx(sg + 0.3, 'tick', 0.5)
    s.sfx(sg + 0.9, 'tick', 0.5)
    ROC.look(sg + 1.8, (0.0, 0.0))
    ROC.set(sg + 1.8, 0.4, head_nod=0.3)
    X(ROC, sg + 2.0, 'sad', 0.9)
    BIL.walk(cosy, cosy + 3.2, (GX + 3.6, -1.2), 'stroll')
    BIL.face(cosy + 3.2, 0.57, 0.3)
    BIL.arms(sg, 'down', 0.01)
    acc(BIL, sg, rem=('sweat',))
    s.touch(sg + 2.5, sg + 6.5, 'billy', 'tiko')
    ROC.set(sg + 2.6, 0.3, sit=0.0)
    ROC.face(sg + 2.8, -2.57, 0.3)
    ROC.walk(sg + 2.9, sg + 3.35, (GX + 4.4, -0.05), 'walk')
    ROC.arms(sg + 3.0, ((0.35, 0.0), (1.4, 1.2)), 0.3)
    tiko_give = sg + 3.4
    TIK.drive(tiko_give, 193, lambda t: dict(x=GX + 3.82, y=0.0, z=-0.86, yaw=-2.57))
    TIK.place(tiko_give, GX + 3.82, -0.86, y=0.0, yaw=-2.57)
    s.sfx(tiko_give, 'peep', 0.6)
    s.shot(sg + 2.6, 'full', ['rocco', 'billy'], ang=10, zoom=1.0)
    ROC.arms(sg + 3.8, 'down', 0.3)
    ROC.walk(sg + 4.2, sg + 9.0, (GX + 9.5, 2.0), 'walk')
    for k in range(5):
        s.sfx(sg + 4.4 + 0.9 * k, 'step_soft', 0.35)
    X(BIL, sg + 4.4, 'sad', 0.6)
    X(KAM, sg + 4.4, 'sad', 0.0, snd='')
    hue(sg + 4.4, 3.0, 0.8)
    fixed(sg + 4.2, (GX + 1.0, 1.4, 6.0), (GX + 6.0, 1.0, 1.0), 54)
    # the friends look at each other - Billy has an idea - huddle - they rush off the other way
    idea = sg + 7.6
    s.shot(idea, 'full', ['billy', 'kami'], ang=0, zoom=1.0)
    KAM.walk(idea - 1.0, idea, (GX + 2.7, -0.4), 'scurry')
    acc(KAM, idea, rem=('camera',))
    BIL.face(idea, 0.6, 0.3)
    BIL.arms(idea + 0.4, 'point_up', 0.2)
    s.sfx(idea + 0.5, 'ding', 0.8)
    X(BIL, idea + 0.5, 'determined', 0.7)
    hue(idea + 0.8, 0.0, 0.4)
    X(KAM, idea + 0.9, 'grin', 0.6)
    X(TIK, idea + 1.0, 'happy', 0.7)
    s.touch(idea, 193, 'billy', 'kami')
    BIL.arms(idea + 1.4, 'down', 0.2)
    BIL.set(idea + 1.6, 0.3, lean=0.4, head_nod=0.3)
    KAM.set(idea + 1.6, 0.3, lean=0.4)
    for k in range(4):
        s.sfx(idea + 1.8 + 0.3 * k, 'tick', 0.3)
    s.shot(idea + 1.6, 'close', ['billy'], ang=-20, zoom=1.2)
    BIL.set(idea + 3.0, 0.2, lean=0.0, head_nod=0.0)
    KAM.set(idea + 3.0, 0.2, lean=0.0)
    BIL.walk(idea + 3.3, idea + 4.8, (GX - 3.0, 2.0), 'dash')
    KAM.walk(idea + 3.3, idea + 4.8, (GX - 2.4, 2.8), 'scurry')
    TIK.drive(idea + 3.3, 193, lambda t: dict(x=GX + 3.82 - (min(t, idea + 4.8) - idea - 3.3) * 4.0, y=0.0, z=-0.86 + 1.6 * (min(t, idea + 4.8) - idea - 3.3), yaw=-1.2, walk=t * 20, walk_amp=0.8))
    s.sfx(idea + 3.3, 'whoosh', 0.6)
    fixed(idea + 3.3, (GX + 1.0, 1.4, 6.4), (GX - 1.0, 0.8, 1.2), 54)
    # ---------------------------------------------------------------- D2: the secret plan, back at the meadow (sunset light)
    P0 = 182.0
    s.fade(181.9, 0.7)
    WOO.place(P0, MX + 1.0, -2.4, y=0.0, yaw=1.2)
    WOO.set(P0, 0.01, head_nod=0.35, head_turn=0.0)
    X(WOO, P0, 'happy', 0.0, snd='')
    WOO.osc_add(P0, P0 + 1.8, 'head_nod', 0.08, 7.0)
    s.sfx(P0 + 0.2, 'munch', 0.5)
    s.sfx(P0 + 1.0, 'munch', 0.5)
    BIL.place(P0, MX + 5.6, 0.6, y=0.0, yaw=-1.9)
    acc(BIL, P0, add=('scissorsR',))
    BIL.arms(P0, 'down', 0.01)
    KAM.place(P0, MX + 6.6, 1.2, yaw=-1.9)
    KAM.arms(P0, 'down', 0.01)
    acc(KAM, P0, rem=('camera', 'pointR', 'thumbR'))
    TIK.drive(P0, 193, lambda t: dict(x=MX + 6.2 - 3.2 * min(1.0, (t - P0) / 1.6), y=0.0,
                                     z=1.6 - 1.4 * min(1.0, (t - P0) / 1.6), yaw=-1.9,
                                     walk=t * 20 if t < P0 + 1.6 else 0.0, walk_amp=0.8 if t < P0 + 1.6 else 0.0))
    fixed(P0, (MX + 2.0, 1.5, 3.2), (MX + 1.9, 0.9, -1.8), 52)
    BIL.walk(P0 + 0.2, P0 + 1.6, (MX + 2.35, -1.65), 'dash')
    KAM.walk(P0 + 0.3, P0 + 1.8, (MX + 3.3, -0.6), 'scurry')
    s.sfx(P0 + 0.3, 'step', 0.4)
    # Billy shows his plan: "half!" (points at the side of his head) - Woolly nods
    WOO.set(P0 + 1.8, 0.3, head_nod=0.0)
    WOO.face(P0 + 1.8, 1.0, 0.3)
    X(WOO, P0 + 1.9, 'shock', 0.5, snd='baa', eyes_big=1.2)
    BIL.face(P0 + 1.7, -2.06, 0.2)
    BIL.arms(P0 + 2.0, ((0.35, 0.0), (2.7, 0.3)), 0.2)
    X(BIL, P0 + 2.0, 'determined', 0.6)
    s.shot(P0 + 2.4, 'medium', ['woolly'], ang=-35, zoom=1.0)
    X(WOO, P0 + 2.8, 'happy', 0.8)
    WOO.osc_add(P0 + 2.9, P0 + 3.8, 'head_nod', 0.15, 12.0)
    # snip snip: half of her wool comes off
    fixed(P0 + 3.4, (MX + 2.6, 1.4, 1.6), (MX + 1.4, 0.95, -2.2), 46)
    s.touch(P0, 193, 'billy', 'woolly')
    for k in range(4):
        tp = P0 + 3.6 + 0.45 * k
        s.sfx(tp, 'snip', 0.8)
        BIL.arms(tp - 0.15, ((0.35, 0.0), (1.4, 1.2)), 0.12)
        BIL.arms(tp + 0.12, ((0.35, 0.0), (1.7, 0.9)), 0.12)
        tufts.append((tp, 'prepwool', 3))
    acc(WOO, P0 + 5.3, add=('halfshorn',))
    WOO.face(P0 + 5.4, -1.57, 0.4)
    WOO.set(P0 + 5.5, 0.3, head_turn=0.5)
    X(WOO, P0 + 5.6, 'laugh', 0.7)
    WOO.laugh(P0 + 5.6, P0 + 6.6, 10.0)
    # Billy sticks green grass on his head: his own "half a mane"
    BIL.arms(P0 + 6.2, 'down', 0.2)
    acc(BIL, P0 + 6.2, rem=('scissorsR',))
    BIL.set(P0 + 6.3, 0.3, lean=0.5)
    BIL.arms(P0 + 6.4, ((0.35, 0.0), (0.2, 0.9)), 0.2)
    s.sfx(P0 + 6.6, 'rustle', 0.7)
    BIL.set(P0 + 7.0, 0.3, lean=0.0)
    BIL.arms(P0 + 7.0, ((0.35, 0.0), (2.7, 0.6)), 0.2)
    acc(BIL, P0 + 7.3, add=('grassmane',))
    s.sfx(P0 + 7.3, 'tada', 0.6)
    X(BIL, P0 + 7.4, 'proud', 0.0, snd='')
    BIL.arms(P0 + 7.6, 'hips', 0.2)
    s.shot(P0 + 7.2, 'medium', ['billy'], ang=20, zoom=1.0)
    # Tiko hops onto Woolly's head; Kami grins (his surprise stays a secret) - off to the sunset
    s.touch(P0, 193, 'tiko')
    tk0 = P0 + 8.6

    def tiko_up(t):
        hp = np.array(hraw(WOO, t))
        st = np.array([MX + 3.0, 0.0, 0.2])
        end = hp + np.array([0, 0.03, 0.02])
        u = min(1.0, (t - tk0) / 0.6)
        p = st + (end - st) * u + np.array([0, 0.5 * 4 * u * (1 - u), 0])
        return dict(x=p[0], y=p[1], z=p[2], yaw=WOO.pose_raw(t)['yaw'])
    TIK.drive(tk0, 193, tiko_up)
    s.sfx(tk0, 'flap', 0.6)
    s.sfx(tk0 + 0.7, 'peep', 0.8)
    fixed(tk0 - 0.2, (MX + 3.2, 1.5, 3.6), (MX + 2.0, 0.9, -1.4), 54)
    X(KAM, tk0 + 0.6, 'sneaky', 0.6)
    WOO.set(tk0 + 0.6, 0.2, head_turn=0.0)
    for a, to in ((BIL, (MX + 7.5, 0.4)), (WOO, (MX + 7.0, -1.0)), (KAM, (MX + 7.8, 1.4))):
        a.walk(tk0 + 1.4, 192.9, to, 'stroll' if a is not KAM else 'scurry')

    s.fade(192.9, 0.7)

    # ================================================================ E: sunset at the royal portrait rock (205 - end)
    SX = SUN
    E0 = 193
    ROC.place(E0, SX - 4.6, 1.8, yaw=1.0)
    ROC.arms(E0, 'down', 0.01)
    X(ROC, E0, 'sad', 0.0, snd='')
    ROC.set(E0, 0.01, head_nod=0.3)
    fixed(E0, (SX + 3.6, 2.2, 8.2), (SX - 1.0, 1.0, -0.6), 54)
    s.sfx(E0 + 0.2, 'crickets', 0.4)
    s.sfx(E0 + 1.0, 'wind', 0.3)
    ROC.walk(E0 + 0.3, E0 + 2.6, (THR[0] - 1.3, FRM[1] + 1.1), 'walk')
    ROC.walk(E0 + 2.6, E0 + 3.6, (THR[0] - 0.9, FRM[1] - 0.8), 'walk')
    ROC.walk(E0 + 3.6, E0 + 4.4, (THR[0], THR[1] + 0.5), 'walk')
    s.touch(E0 + 3.4, 268, 'rocco')
    ROC.face(E0 + 4.4, 0.0, 0.3)
    ROC.set(E0 + 4.6, 0.3, sit=1.0, y=0.32)
    s.sfx(E0 + 4.8, 'thump', 0.4)
    ROC.arms(E0 + 5.2, ((0.35, 0.0), (2.6, 0.75)), 0.4)
    s.shot(E0 + 5.0, 'close', ['rocco'], ang=25, zoom=1.0)
    X(ROC, E0 + 5.4, 'sad', 0.8, snd='aww')
    s.sfx(E0 + 6.4, 'aww', 0.4)
    # Kami comes back to his tripod, wants a smile - Rocco can't
    KAM.place(E0 + 6.8, TRI[0] + 2.8, TRI[1] - 0.4, yaw=-1.57)
    KAM.set(E0 + 6.8, 0.01, hue=0.0)
    KAM.hide(E0, E0 + 6.8)
    KAM.walk(E0 + 6.8 + 0.05, E0 + 8.2, (TRI[0] + 0.7, TRI[1] - 0.6), 'scurry')
    KAM.face(E0 + 8.2, math.pi, 0.3)
    fixed(E0 + 7.0, (TRI[0] + 1.8, 1.1, TRI[1] + 2.6), (TRI[0] + 1.4, 0.7, TRI[1] - 0.5), 48)
    KAM.arms(E0 + 8.6, 'thumbs', 0.2)
    acc(KAM, E0 + 8.6, add=('thumbR',))
    X(KAM, E0 + 8.7, 'grin', 0.6)
    s.shot(E0 + 9.4, 'close', ['rocco'], ang=0, zoom=1.0)
    ROC.set(E0 + 9.6, 0.3, head_nod=0.0)
    ROC.osc_add(E0 + 9.8, E0 + 11.2, 'head_turn', 0.25, 6.0)
    X(ROC, E0 + 9.8, 'sad', 0.6, snd='lionhuff')
    # Billy arrives with HALF A GRASS MANE
    E1 = E0 + 11.6
    BIL.hide(E0, E1)
    BIL.place(E1, SX - 5.8, 0.8, y=0.0, yaw=1.57)
    acc(BIL, E1, add=('grassmane',))
    X(BIL, E1, 'proud', 0.0, snd='')
    BIL.walk(E1 + 0.05, E1 + 2.0, (THR[0] - 1.45, THR[1] + 0.95), 'stroll')
    s.touch(E1, 268)
    s.sfx(E1 + 0.3, 'bleat', 0.6)
    fixed(E1, (SX - 1.0, 1.7, 5.4), (SX - 2.4, 1.1, -0.4), 54)
    BIL.face(E1 + 2.1, 0.3, 0.3)
    BIL.arms(E1 + 2.3, 'hips', 0.3)
    X(BIL, E1 + 2.4, 'proud', 0.8)
    s.shot(E1 + 2.3, 'close', ['billy'], ang=-20, zoom=1.0)
    s.sfx(E1 + 2.5, 'sparkle', 0.6)
    s.shot(E1 + 4.0, 'close', ['rocco'], ang=-15, zoom=1.0)
    ROC.face(E1 + 3.8, -0.4, 0.3)
    X(ROC, E1 + 4.1, 'shock', 0.8, eyes_big=1.35)
    ROC.arms(E1 + 4.1, 'down', 0.3)
    # Woolly arrives HALF SHORN with Tiko riding on her head
    E2 = E1 + 5.6
    WOO.hide(E0, E2)
    WOO.place(E2, SX + 5.8, 0.8, y=0.0, yaw=-1.57)
    acc(WOO, E2, add=('halfshorn',))
    X(WOO, E2, 'happy', 0.0, snd='')
    WOO.walk(E2 + 0.05, E2 + 2.0, (THR[0] + 1.5, THR[1] + 0.95), 'stroll')
    s.sfx(E2 + 0.3, 'baa', 0.7)
    TIK.hide(E0, E2)

    def tiko_ride(t):
        hp = np.array(hraw(WOO, t))
        q = WOO.pose_raw(t)
        return dict(x=hp[0], y=hp[1] + 0.03, z=hp[2] + 0.02, yaw=q['yaw'])
    TIK.drive(E2, 268, tiko_ride)
    s.touch(E2, 268, 'tiko')
    s.touch(E2, 268, 'woolly', 'tiko')
    fixed(E2, (SX + 1.2, 1.6, 5.4), (SX + 2.6, 1.0, -0.2), 54)
    WOO.face(E2 + 2.1, -0.3, 0.3)
    X(WOO, E2 + 2.3, 'proud', 0.6)
    X(TIK, E2 + 2.4, 'happy', 0.7)
    TIK.set(E2 + 2.4, 0.2, flap=1.0).set(E2 + 3.0, 0.2, flap=0.0)
    s.shot(E2 + 2.2, 'medium', ['woolly'], ang=25, zoom=1.0)
    s.sfx(E2 + 2.6, 'sparkle', 0.6)
    # Kami steps in and turns HALF ORANGE
    E3 = E2 + 4.2
    acc(KAM, E3, rem=('thumbR',))
    KAM.arms(E3, 'down', 0.2)
    KAM.walk(E3, E3 + 1.6, (THR[0] + 0.15, THR[1] + 1.5), 'scurry')
    KAM.face(E3 + 1.6, 0.0, 0.3)
    fixed(E3, (SX + 1.8, 1.3, 3.0), (SX + 0.2, 0.8, -0.4), 50)
    acc(KAM, E3 + 2.2, add=('halfhue',))
    s.sfx(E3 + 2.2, 'colorshift', 0.9)
    fixed(E3 + 2.0, (THR[0] + 0.5, 1.05, FRM[1] + 0.9), (THR[0] + 0.15, 0.75, THR[1] + 1.5), 40)
    X(KAM, E3 + 2.5, 'proud', 0.6)
    KAM.arms(E3 + 2.6, 'cheer', 0.2)
    # Rocco understands: tears of joy -> laughter. Everybody laughs
    E4 = E3 + 4.0
    s.shot(E4, 'close', ['rocco'], ang=10, zoom=0.95)
    X(ROC, E4, 'love', 0.9, snd='aww', eyes_big=1.25)
    tear_t = E4 + 0.6
    s.sfx(E4 + 0.8, 'sniff', 0.6)
    X(ROC, E4 + 2.2, 'laugh', 0.9)
    ROC.laugh(E4 + 2.2, E4 + 4.0, 10.0)
    fixed(E4 + 2.2, (SX, 1.5, 4.2), (SX, 1.0, THR[1] + 0.6), 54)
    X(BIL, E4 + 2.6, 'laugh', 0.6)
    BIL.laugh(E4 + 2.6, E4 + 4.2, 11.0)
    X(WOO, E4 + 2.7, 'laugh', 0.6)
    WOO.laugh(E4 + 2.7, E4 + 4.2, 10.0)
    X(KAM, E4 + 2.8, 'laugh', 0.6)
    KAM.laugh(E4 + 2.8, E4 + 4.2, 12.0)
    X(TIK, E4 + 2.9, 'laugh', 0.6)
    # group portrait: Rocco stands proud, lets go of the bald half; Kami sets the timer and runs in; FLASH
    E5 = E4 + 4.6
    ROC.set(E5, 0.3, sit=0.0, y=0.0)
    ROC.place(E5 + 0.3, THR[0], THR[1] + 0.75, y=0.0, yaw=0.0)
    ROC.arms(E5, 'down', 0.3)
    X(ROC, E5 + 0.4, 'proud', 0.8)
    ROC.arms(E5 + 0.6, 'hips', 0.3)
    KAM.walk(E5, E5 + 1.4, (TRI[0] + 0.3, TRI[1] - 0.8), 'scurry')
    KAM.face(E5 + 1.4, math.pi, 0.2)
    KAM.arms(E5 + 1.6, ((0.35, 0.0), (1.4, 1.1)), 0.2)
    for k in range(3):
        s.sfx(E5 + 1.8 + 0.45 * k, 'beep', 0.6)
    s.shot(E5 + 1.2, 'medium', ['kami'], ang=-40, zoom=1.0)
    KAM.walk(E5 + 2.3, E5 + 3.6, (THR[0] + 0.3, THR[1] + 1.65), 'scurry')
    KAM.face(E5 + 3.6, 0.0, 0.2)
    BIL.arms(E5 + 3.0, 'cheer', 0.2)
    WOO.arms(E5 + 3.0, 'cheer', 0.2)
    KAM.arms(E5 + 3.7, 'cheer', 0.2)
    X(BIL, E5 + 3.0, 'grin', 0.0, snd='')
    X(WOO, E5 + 3.0, 'grin', 0.0, snd='')
    X(KAM, E5 + 3.7, 'grin', 0.0, snd='')
    X(ROC, E5 + 3.4, 'grin', 0.6)
    TIK.set(E5 + 3.4, 0.2, flap=1.0)
    snap_t = E5 + 4.2
    fixed(E5 + 2.3, (TRI[0], 1.5, TRI[1] + 0.6), (THR[0], 1.15, THR[1] + 0.8), 46)
    snap(snap_t, (TRI[0] + 0.12, 1.33, TRI[1] + 0.1))
    s.sfx(snap_t + 0.1, 'tada', 0.8)
    group_snap = snap_t
    TIK.set(snap_t + 1.0, 0.2, flap=0.0)
    # thank-you: Rocco gives BILLY a beard trim ... Tiko's loud PEEP - ZZZIP - half a beard!
    E6 = snap_t + 2.4
    for a in (BIL, WOO, KAM):
        a.arms(E6 - 0.6, 'down', 0.3)
    X(WOO, E6, 'happy', 0.0, snd='')
    X(KAM, E6, 'happy', 0.0, snd='')
    BIL.walk(E6, E6 + 1.2, (THR[0] - 0.05, THR[1] + 0.25), 'stroll')
    ROC.walk(E6, E6 + 1.0, (THR[0] + 1.05, THR[1] + 1.0), 'stroll')
    s.touch(E6, 268, 'rocco', 'billy')
    s.touch(E6, 268, 'billy')
    BIL.face(E6 + 1.2, 0.0, 0.3)
    BIL.set(E6 + 1.5, 0.3, sit=1.0, y=0.32)
    X(BIL, E6 + 1.8, 'relieved', 0.6, squint=0.8)
    ROC.face(E6 + 1.1, -2.2, 0.3)
    acc(ROC, E6 + 1.6, add=('clipperR',))
    ROC.arms(E6 + 1.8, ((0.35, 0.0), (1.6, 1.15)), 0.3)
    X(ROC, E6 + 2.0, 'grin', 0.5)
    fixed(E6 + 1.4, (THR[0] - 1.4, 1.4, FRM[1] - 0.3), (THR[0] + 0.5, 1.1, THR[1] + 0.6), 50)
    s.sfx(E6 + 2.3, 'clipbuzz', 0.6)
    s.sfx(E6 + 3.1, 'clipbuzz', 0.6)
    # Woolly walks over with Tiko; Tiko hops onto Rocco's shoulder ... PEEP!!!
    WOO.walk(E6 + 1.0, E6 + 2.4, (THR[0] + 1.5, THR[1] + 2.55), 'stroll')
    WOO.face(E6 + 2.4, -1.0, 0.2)
    peep_t = E6 + 4.0
    hop_t = E6 + 3.0

    def tiko_shoulder(t):
        q = ROC.pose_raw(t)
        yw = q['yaw']
        side = np.array([-math.cos(yw), 0, math.sin(yw)])          # Rocco's left shoulder
        hp = np.array(hraw(ROC, t))
        end = hp + side * 0.36 + np.array([0, -0.26, 0])
        w = hraw(WOO, hop_t)
        start = np.array([w[0], w[1] + 0.03, w[2]])
        u = min(1.0, (t - hop_t) / 0.5)
        p = start + (end - start) * u + np.array([0, 0.3 * 4 * u * (1 - u), 0])
        return dict(x=p[0], y=p[1], z=p[2], yaw=yw - 1.4)
    TIK.drive(hop_t, 268, tiko_shoulder)
    s.sfx(hop_t, 'flap', 0.5)
    fixed(hop_t - 0.2, (THR[0] - 1.3, 1.45, FRM[1] - 0.3), (THR[0] + 0.6, 1.15, THR[1] + 0.7), 46)
    X(TIK, peep_t - 0.2, 'shock', 0.0, snd='', mouth=1.0, eyes_big=1.2)
    s.sfx(peep_t, 'peep', 1.4)
    s.sfx(peep_t + 0.05, 'peep', 1.2)
    ROC.jump(peep_t + 0.05, peep_t + 0.55, None, 0.35)
    X(ROC, peep_t + 0.05, 'shock', 0.6, snd='', eyes_big=1.4, pupil=0.45)
    ROC.arms(peep_t + 0.1, ((0.35, 0.0), (1.2, 1.35)), 0.15)
    s.sfx(peep_t + 0.15, 'clipper', 1.0)
    acc(BIL, peep_t + 0.4, add=('halfbeard',))
    tufts.append((peep_t + 0.35, 'beard', 6))
    fixed(peep_t + 0.6, (THR[0] + 0.3, 1.45, FRM[1] - 0.2), (THR[0] - 0.05, 1.4, THR[1] + 0.25), 44)
    # Billy feels his chin ... SHOCK ... looks at Rocco's half mane ... laughs! everybody laughs
    BIL.arms(peep_t + 1.2, ((0.35, 0.0), (2.0, 1.2)), 0.3)
    X(BIL, peep_t + 1.6, 'shock', 1.0, eyes_big=1.4, pupil=0.45)
    BIL.squash(peep_t + 1.6, 1.1, 0.35)
    fixed(peep_t + 2.6, (THR[0] - 0.4, 1.55, FRM[1] + 0.2), (THR[0] + 1.0, 1.4, THR[1] + 1.0), 46)
    ROC.face(peep_t + 2.4, -0.7, 0.3)
    acc(ROC, peep_t + 2.6, rem=('clipperR',))
    X(ROC, peep_t + 2.7, 'scared', 0.6, snd='eek', eyes_big=1.3)
    ROC.arms(peep_t + 2.7, ((0.35, 0.0), (0.35, 0.0)), 0.2)
    lt = peep_t + 4.0
    fixed(lt, (THR[0] + 0.6, 1.6, THR[1] + 4.8), (THR[0] + 0.4, 1.05, THR[1] + 0.6), 50)
    BIL.arms(lt, 'down', 0.2)
    X(BIL, lt, 'laugh', 0.9)
    BIL.laugh(lt, lt + 3.0, 11.0)
    X(ROC, lt + 0.4, 'laugh', 0.9)
    ROC.laugh(lt + 0.4, lt + 3.2, 10.0)
    X(WOO, lt + 0.6, 'laugh', 0.6)
    WOO.laugh(lt + 0.6, lt + 3.0, 10.0)
    X(KAM, lt + 0.7, 'laugh', 0.6)
    KAM.laugh(lt + 0.7, lt + 3.0, 12.0)
    X(TIK, lt + 0.8, 'laugh', 0.6)
    # a short half-and-half dance in front of the gold frame (+ SUBSCRIBE), max ~12 s
    D0 = lt + 3.4
    BIL.set(D0, 0.3, sit=0.0, y=0.0)
    BIL.place(D0 + 0.3, THR[0] - 1.6, FRM[1] + 1.4, y=0.0, yaw=0.0)
    ROC.place(D0 + 0.3, THR[0] - 0.2, FRM[1] + 1.6, y=0.0, yaw=0.0)
    WOO.place(D0 + 0.3, THR[0] + 1.3, FRM[1] + 1.4, y=0.0, yaw=0.0)
    KAM.place(D0 + 0.3, THR[0] + 0.6, FRM[1] + 2.4, y=0.0, yaw=0.0)
    s.touch(D0, 268)
    fixed(D0 + 0.3, (THR[0] - 0.4, 1.5, FRM[1] + 4.6), (THR[0] - 0.4, 1.05, FRM[1] + 1.4), 60)
    for k, a in enumerate((ROC, BIL, WOO, KAM)):
        a.arms(D0 + 0.4, 'cheer', 0.2)
        X(a, D0 + 0.4, 'happy', 0.0, snd='')
        a.osc_add(D0 + 0.5, D0 + 11.5, 'roll', 0.12, 6.0 + k)
        a.osc_add(D0 + 0.5, D0 + 11.5, 'y', 0.12, 6.0 + k)
        a.osc_add(D0 + 0.5, D0 + 11.5, 'head_roll', 0.1, 6.0 + k)
        a.walk(D0 + 4.0, D0 + 5.0, (a.val('pos', D0 + 1.0)[0] + 0.3, a.val('pos', D0 + 1.0)[1]), 'hop')
        a.walk(D0 + 6.5, D0 + 7.5, (a.val('pos', D0 + 1.0)[0], a.val('pos', D0 + 1.0)[1]), 'hop')
    TIK.osc_add(D0 + 0.5, D0 + 11.5, 'flap', 0.8, 20.0)
    s.shot(D0 + 3.0, 'medium', ['rocco'], ang=-20, zoom=1.15)
    fixed(D0 + 5.0, (THR[0] + 2.4, 1.4, FRM[1] + 4.4), (THR[0] - 0.2, 1.05, FRM[1] + 1.4), 56)
    s.shot(D0 + 7.5, 'close', ['billy'], ang=15, zoom=1.0)
    s.subscribe(D0 + 5.0)
    s.sfx(D0 + 0.5, 'cheer', 0.6)
    TE = D0 + 11.4
    fixed(TE - 0.6, (THR[0] - 0.2, 2.0, THR[1] + 8.2), (THR[0] - 0.2, 1.3, THR[1]), 54)
    s.end_card(TE + 0.3, TE + 6.0, 'The End', 'True friends stand by you - even on a bad hair day!')
    s.subscribe_full(TE + 6.0, 'rocco')
    END = TE + 9.0

    # ---------------------------------------------------------------- solids
    s.solid(HUT[0], HUT[1], 1.7, 0.0, 37.0, 'hut')
    s.solid(POLE[0], POLE[1], 0.25, 0.0, 37.0, 'pole')
    s.solid(3.8, -2.0, 0.5, 0.0, 37.0, 'rock')
    s.solid(-4.6, -0.9, 0.45, 0.0, 34.0, 'rock')
    for (x, z, h) in FLW:
        s.solid(x, z, 0.2, 37.0, 84, 'sunflower')
    s.solid(F1[0], F1[1], 0.2, 37.0, 84, 'sunflower')
    s.solid(HIVE[0], HIVE[1], 0.2, 37.0, 84, 'hive post')
    s.solid(HAY[0], HAY[1], 1.0, 84, 103.2, 'haystack')
    s.solid(TREE[0], TREE[1], 0.45, 128, 193, 'tree')
    s.solid(GRO + 4.2, -2.6, 0.7, 128, 193, 'bush')
    s.solid(TRI[0], TRI[1], 0.4, 193, 268, 'tripod')
    for xx in (FRM[0] - 2.2, FRM[0] + 2.2):
        s.solid(xx, FRM[1] - 0.05, 0.12, 193, 268, 'frame leg')

    # ================================================================ dyn: moving props + effects
    def dyn(t):
        prims, cast = [], []
        if t < 37.0:
            prims += B.barber_pole(POLE[0], POLE[1], t)
            prims += B.cape_fly(t, cape_t, (CH[0], 1.6, CH[1]))
            # the cut-off mane falling to the ground
            if t >= 5.0:
                for k in range(14):
                    a = k * 2.39
                    u = min(1.0, (t - 5.05 - 0.04 * k) / 1.4)
                    if u < 0:
                        continue
                    p0 = np.array([CH[0] + 0.25 + 0.2 * math.cos(a), 1.75 + 0.25 * math.sin(a), CH[1] + 0.15 * math.sin(a * 1.3)])
                    p1 = np.array([CH[0] + 0.35 + 0.6 * math.cos(a), 0.04, CH[1] + 0.35 + 0.5 * math.sin(a)])
                    p = p0 + (p1 - p0) * u + np.array([0.15 * math.sin(u * 7 + k), 0.25 * 4 * u * (1 - u), 0])
                    prims += B.hair_tuft(p, a + u * 4, 1.0)
        if 37.0 <= t < 84:
            # the half-bald sunflower
            gone = tuple([0, 1, 12, 2, 11, 3, 10][:sum(1 for tp in pluck_t if t >= tp)])
            prims += B.sunflower(F1[0], F1[1], F1[2], face=0.2, gone=gone)
            # petals flying from the flower to Rocco's head
            for i, tp in enumerate(pluck_t):
                if tp <= t < tp + 0.5:
                    u = (t - tp) / 0.5
                    hp = np.array(ROC.head_pos(tp + 0.5))
                    p0 = np.array([F1[0], F1[2], F1[1] + 0.1])
                    p = p0 + (hp + np.array([0.2, 0.1, 0]) - p0) * u + np.array([0, 0.3 * 4 * u * (1 - u), 0])
                    prims += B.petal(p, t * 6 + i)
            # bees: one lands on his nose, then the swarm
            if bee_nose[0] <= t < bee_nose[1]:
                hp = np.array(ROC.head_pos(t))
                q = ROC.pose(t)
                fw = np.array([math.sin(q['yaw']), 0, math.cos(q['yaw'])])
                u = min(1.0, (t - bee_nose[0]) / 0.7)
                land = hp + fw * 0.33 + np.array([0, -0.02, 0])
                start = np.array([HIVE[0] + 0.4, 1.6, HIVE[1]])
                p = start + (land - start) * u + np.array([0, 0.3 * math.sin(u * 9) * (1 - u), 0])
                prims += B.bee(p, t, 0)
            if swarm0 <= t < bees_home + 3.0:
                for k in range(9):
                    lag = 0.25 + 0.06 * k
                    if t < swarm0 + 1.6:
                        u = (t - swarm0) / 1.6
                        tgt = np.array(ROC.head_pos(t)) + np.array([0, 0.5, 0])
                        c = np.array([HIVE[0] + 0.4, 1.6, HIVE[1]]) + (tgt - np.array([HIVE[0] + 0.4, 1.6, HIVE[1]])) * u
                    elif t < bees_home:
                        c = np.array(ROC.head_pos(max(swarm0, t - lag))) + np.array([0, 0.45, 0])
                        c[1] = max(c[1], 0.8)
                    else:
                        u = min(1.0, (t - bees_home) / 3.0)
                        st = np.array([PND[0], 0.9, PND[1]])
                        c = st + (np.array([HIVE[0] + 0.4, 1.6, HIVE[1]]) - st) * u
                    a = t * (5 + k) + k * 0.7
                    c = c + np.array([0.35 * math.cos(a), 0.15 * math.sin(a * 1.7), 0.35 * math.sin(a)])
                    prims += B.bee(c, t, k)
            for (t0, x, z, big) in splashes:
                prims += W.splash(t, t0, x, z, big)
                prims += W.ripples(t, t0 + 0.3, x, z, 3, 4.0)
            # petals floating on the pond after the dive (drift)
            if t >= petals_float:
                for k in range(6):
                    a = k * 1.05
                    d = min(1.6, (t - petals_float) * 0.25)
                    p = np.array([PND[0] + math.cos(a) * (0.3 + d * 0.5) - d * 0.3, 0.06, PND[1] + math.sin(a) * (0.2 + d * 0.3)])
                    prims += [Ell(p, rot_y(a + t * 0.3) @ np.diag([0.12, 0.012, 0.045]), (255, 206, 40), 0.3)]
            if shake0 <= t < shake0 + 1.6:
                q = ROC.pose(t)
                prims += W.droplets(t, shake0, (q['x'], 1.4, q['z']), 1.4, 16)
            if dive + 0.62 <= t < dive + 4.2:
                prims += W.ripples(t, dive + 1.4, PND[0], PND[1], 2, 2.4)
        if 84 <= t < 128:
            # wool puffs: snipped from Woolly into Billy's hands; flying off Rocco's head at the bonk
            for (t0, kind, n) in tufts:
                if kind == 'wool' and t0 <= t < t0 + 0.7:
                    u = (t - t0) / 0.7
                    w = np.array(WOO.head_pos(t0)) + np.array([0.0, -0.4, 0.0])
                    bq = BIL.pose(t0)
                    end = np.array([bq['x'], 0.9, bq['z']]) + np.array([0.15, 0, 0.15])
                    for k in range(n):
                        p = w + (end - w) * u + np.array([0.08 * k, 0.2 * 4 * u * (1 - u) + 0.05 * k, 0.05 * k])
                        prims += B.wool_puff(p, 0.7)
                if kind == 'woolhead' and t0 <= t < t0 + 1.6:
                    u = (t - t0) / 1.6
                    hp = np.array(ROC.head_pos(t0))
                    for k in range(n):
                        a = k * 0.8
                        p = hp + np.array([0.3 + (0.6 + 0.12 * k) * u * math.cos(a), 0.2 + (0.8 + 0.12 * (k % 4)) * u - 1.6 * u * u, (0.5 + 0.1 * k) * u * math.sin(a * 1.7)])
                        p[1] = max(0.08, p[1])
                        prims += B.wool_puff(p, 0.8)
                if kind == 'woolhead' and t >= t0 + 1.6:
                    hp = np.array(ROC.head_pos(t0))
                    prims += B.wool_puff((hp[0] + 1.1, 0.09, hp[2] + 0.4), 1.3) + B.wool_puff((hp[0] + 0.6, 0.08, hp[2] + 0.9), 1.0)
            for (t0, p) in straws:
                prims += B.straw_burst(t, t0, p)
        if 181.9 <= t < 193:
            for (t0, kind, n) in tufts:
                if kind == 'prepwool' and t0 <= t < t0 + 1.0:
                    u = (t - t0) / 1.0
                    w = np.array(WOO.head_pos(t0)) + np.array([0.3, -0.35, 0.1])
                    for k in range(n):
                        p = w + np.array([0.25 * k * u + 0.3 * u, 0.4 * u - 1.0 * u * u + 0.05 * k, 0.2 * u * (k - 1)])
                        p[1] = max(0.08, p[1])
                        prims += B.wool_puff(p, 0.7)
                if kind == 'prepwool' and t >= t0 + 1.0:
                    w = np.array(WOO.head_pos(t0))
                    prims += B.wool_puff((w[0] + 0.7 + 0.15 * (t0 % 1.0), 0.08, w[2] + 0.4), 0.9)
        if 128 <= t < 181.9:
            # the nest: on the branch, on Rocco's head (drawn by the lion), back on the branch
            if t < nest_take + 0.8 or t >= nest_back:
                prims += B.nest(NEST, 1.0)
            if t < hatch:
                if t < nest_take + 0.8:
                    prims += B.egg((NEST[0], NEST[1] + 0.09, NEST[2]))
                else:
                    hp = np.array(ROC.head_pos(t))
                    q = ROC.pose(t)
                    side = np.array([math.cos(q['yaw']), 0, -math.sin(q['yaw'])])
                    wob = 0.0 if t < egg_wob else 0.3 * math.sin((t - egg_wob) * 18)
                    prims += B.egg(hp + side * 0.15 + np.array([0, 0.47, 0]), 1.0, wob, 1.0 if t > egg_wob + 0.6 else 0.0)
            elif t < hatch + 1.2:                         # eggshell top flies off
                u = (t - hatch) / 1.2
                hp = np.array(ROC.head_pos(hatch))
                p = hp + np.array([0.6 * u, 0.6 + 0.8 * u - 1.6 * u * u, 0.3 * u])
                prims += [Ell(p, rot_z(u * 8) @ np.diag([0.075, 0.045, 0.075]), (250, 246, 232), 0.4, ((0, 1, 0), 0.0))]
        if t >= 193:
            prims += B.tripod_cam(TRI[0], TRI[1], math.pi, flash=any(f0 <= t < f0 + 0.25 for (f0, p) in flashes))
            for k, (lx, lz) in enumerate(((SX - 3.4, -2.4), (SX + 3.4, -2.4), (SX - 4.2, 1.4), (SX + 4.4, 1.6))):
                prims += B.lantern(lx, lz, 1.5, t + k)
            prims += [Ell((SX + 18.0, 2.5, -40.0), np.eye(3) * 4.0, (255, 150, 70), 0.0, None, True)]
            if tear_t <= t < tear_t + 1.6:                 # happy tears
                hp = np.array(ROC.head_pos(t))
                for sg in (-1, 1):
                    u = ((t - tear_t) * 1.2 + 0.5 * (sg > 0)) % 1.0
                    prims.append(Ell(hp + np.array([sg * 0.12, 0.12 - 0.25 * u, 0.24]), np.diag([0.022, 0.03, 0.02]), (170, 220, 255), 0.9))
            for (t0, kind, n) in tufts:
                if kind == 'beard' and t0 <= t < t0 + 1.4:
                    u = (t - t0) / 1.4
                    hp = np.array(BIL.head_pos(t0))
                    for k in range(n):
                        a = k * 1.1
                        p = hp + np.array([0.1 + 0.5 * u * math.cos(a), -0.25 - 1.1 * u * u + 0.4 * u, 0.25 + 0.4 * u * math.sin(a)])
                        p[1] = max(0.05, p[1])
                        prims.append(Ell(p, np.eye(3) * 0.045, (252, 252, 250), 0.15))
        for (f0, p) in flashes:
            prims += B.flash(t, f0, p)
        return prims, cast
    s.dyn(dyn)

    # ---------------------------------------------------------------- music: one phase per story part (mandolin + snipsnap palette)
    for (tm, mood, kw) in [(0.0, 'barbershop', dict(lib=False)),
                           (4.6, 'chase', dict(lead='mandolin', drums='snipsnap', bpm=-10, lib=False)),
                           (10.4, 'tension', dict(lead='mandolin', lib=False)),
                           (23.0, 'silly', dict(lead='mandolin', drums='snipsnap', lib=False)),
                           (29.6, 'sad', dict(lead='mandolin', lib=False)),
                           (32.4, 'barbershop', dict(key=2, bpm=6, lib=False)),
                           (37.0, 'silly', dict(lib='Banjo Doops')),
                           (54.0, 'chase', dict(lib='Duty Calls')),
                           (dive + 1.0, 'sad', dict(lead='mandolin', key=-2, lib=False)),
                           (t_idea, 'barbershop', dict(key=-3, lib=False)),
                           (84, 'happy', dict(lib='The Girl from Saint-Anne-des-Plaines')),
                           (103.2, 'silly', dict(lead='mandolin', drums='snipsnap', key=3, lib=False)),
                           (116.4, 'tension', dict(lead='mandolin', key=1, lib=False)),
                           (120, 'barbershop', dict(key=5, bpm=-4, lib=False)),
                           (128, 'sad', dict(lead='mandolin', lib=False)),
                           (T0 + 6.4, 'sneaky', dict(lead='mandolin', drums='snipsnap', lib=False)),
                           (hatch, 'dreamy', dict(lead='mandolin', lib=False)),
                           (flut, 'silly', dict(lead='mandolin', drums='snipsnap', key=-1, lib=False)),
                           (sg, 'sad', dict(lib='Dew on the Roses')),
                           (181.9, 'sneaky', dict(lead='mandolin', drums='snipsnap', key=4, lib=False)),
                           (193, 'sad', dict(lead='mandolin', key=-3, lib=False)),
                           (E1, 'heroic', dict(lead='mandolin', drums='snipsnap', bpm=-8, lib=False)),
                           (E4, 'victory', dict(lead='mandolin', drums='snipsnap', lib=False)),
                           (E6, 'sneaky', dict(lead='mandolin', key=2, lib=False)),
                           (lt, 'party', dict(lead='mandolin', drums='snipsnap', lib=False))]:
        s.music(tm, mood, **kw)
    s.duration = END
    s.thumbnail(10.9, 'HALF A MANE?!', 'WATCH TILL THE END!')
    return s
