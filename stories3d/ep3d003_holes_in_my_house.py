"""3D EP003 - "Who Keeps Digging Holes in the Rabbit's House?"  (~4:05)

Cast (NEW 2nd-generation 3D cast: real hands with fingers, teeth + tongue, irises, sharp shapes):
  Benny the rabbit (main), Digby the mole (owner's reference image: helmet + brass goggles, belt, shell backpack, big claws),
  Ember the fox (owner's reference image: orange, white cheeks, dark legs, black-tipped ears, bushy white-tipped tail).
Places: Benny's cosy burrow home under the ground -> mole tunnels with glowing worms -> Ember's den -> sunny meadow with a pond
        -> the burrow again, rebuilt with a skylight + a slide.
Signature sound: 'dirtburst' (the mole bursting out of the ground). Palette: NEW lead oboe + NEW drums 'dig', mood 'burrow'.
Running gag: every time Benny is about to enjoy his tea / cake, something bursts out of the ground. Pay-off at the end.
Owner's wishes (2026-11-17): rabbit falls FAST + head spins (dizzy), long ears bending forward, 2 front teeth always visible,
hands with fingers, teeth + tongue inside the mouth, a sound for every expression + every fall, clear actions.

HOOK   0-16   tea time -> the floor bulges -> BOOM, Benny flies up and hangs from a root by his ears, the cup lands on his
              head, the root snaps, FAST fall + dizzy head. A hole... and a 'sniff sniff' from inside it.
HOLES  16-48  armchair over the hole -> POP under the bed (pillow flies) -> the bath drains (the duck is gone) -> the soup pot
              falls into a hole -> idea: frying pan -> whack-a-mole, misses, whacks his own foot, falls, dizzy again.
DIGBY  48-66  the mole pops out nose-to-nose, Benny hides; Digby can't see (bows to the teapot); bubble: his lost goggles
              (they are on his helmet the whole time!); he smells the carrot cake, digs under the table, digs off through
              the wall - Benny follows (with the cake).
TUNNEL 66-96  glowing worms, dirt in the face, stuck between stones, cake bite interrupted, handshake = friends.
DEN    96-124 they break into Ember the fox's den - the fox wants the cake: sneak, lunge (trips over Digby), chase around
              the table, ear grab, the big pot trap - Digby unknowingly digs Benny out from under it.
REVEAL 124-140 dead end; Benny SEES the goggles on the helmet, pulls them down - Digby can see! He digs the floor away under
              the fox - Ember shoots out into the meadow and lands in the pond.
MEADOW 140-158 Digby sees the sunny world for the first time (mid SUBSCRIBE); Benny remembers his broken home; Digby, sorry,
              promises to fix it.
HOME   158-247 Digby fills the holes, digs a skylight and a slide; Benny slides into his armchair, Ember peeks in hungry,
              Benny shares the cake, finally sips his tea - POP: Digby with his own cup - clink! Slide party (fits the story).
"""
import math
import numpy as np
from engine3d.story3d import Story3D
from engine3d import world3d as W, burrow3d as B
from engine3d.render import Ell, Cap, Camera, rot_y, rot_z, rot_x
from engine3d import cast3d

# ------------------------------------------------------------------ places
CH = (0.0, -0.7)          # armchair
TB = (1.15, -0.35)        # table
BD = (2.8, -1.9)          # bed
TU = (-2.7, -1.5)         # bathtub
ST = (1.8, -3.15)         # stove
CB = (-1.3, -3.3)         # cupboard
H_BED = (2.25, -1.25)
H_POT = (1.25, -2.55)
WH = (0.6, 0.65, -5.3)    # tunnel hole in the back wall
WHACK = [(-1.3, 0.5), (1.5, 1.0), (-0.2, 1.8), (0.62, 0.85), (-0.35, 0.05)]
TX0 = 20.0                # tunnel
DEN = (50.0, 0.0)
DT = (51.0, -0.5)         # den table
MEAD = (80.0, 0.0)
POND = (83.2, -1.3, 1.4, 0.95)
SKY_DAY = ((110, 186, 240), (214, 236, 252))
PIL0 = np.array([BD[0], 0.0, BD[1]]) + rot_y(-0.5) @ np.array([0, 0.56, -0.72])


def room_static():
    o = []
    o += B.dirt_wall(0, -0.2, 6.6, 0, 350, n=36, seed=2)
    o += B.roots([(0.15, -0.7, 1.0), (-1.8, -1.2, 0.9), (0.6, -2.2, 1.2), (2.2, -0.8, 0.8), (-0.6, 0.6, 0.7), (1.6, 1.0, 1.0)])
    o += B.lantern(-1.2, 2.5, -2.2) + B.lantern(1.9, 2.4, -1.6)
    o += B.cupboard(CB[0], CB[1]) + B.round_door(-4.3, 0.9, -3.75, yaw=0.86) + B.frame_pic(-1.9, 1.9, -5.0, yaw=0.35)
    return o


def room2_static():
    """the rebuilt burrow (holes filled by Digby; the skylight + slide are added in dyn when he digs them)"""
    return room_static()


SLIDE_PTS = [np.array([-2.5, 3.4, -2.7]), np.array([-2.8, 2.4, -1.9]), np.array([-2.6, 1.4, -0.9]), np.array([-2.1, 0.7, -0.2]),
             np.array([-1.5, 0.32, 0.15])]
SKY_C = (-2.5, -2.7)


def skylight_slide(u=1.0):
    o = [Ell((SKY_C[0], 3.55, SKY_C[1]), np.diag([0.75 * u, 0.05, 0.75 * u]), (200, 236, 255), 0.0, None, True)]
    o += B.slide(SLIDE_PTS, 0.26, (240, 190, 70))
    return o


def tunnel_static():
    o = B.tunnel(TX0 - 1, TX0 + 19, 0.0, seed=4)
    o += B.tunnel(TX0 + 18.5, TX0 + 20, 0.0, seed=5)
    o += [Ell((TX0 + 19.4, 1.2, 0.0), np.diag([0.9, 1.4, 1.6]), B.DIRT_D, 0.05)]          # dead end
    o += B.roots([(TX0 + 2, -0.6, 0.9), (TX0 + 6, -0.8, 1.2), (TX0 + 11, -0.6, 0.8), (TX0 + 15, -0.7, 1.0)], y_top=3.0)
    for k in range(22):
        x = TX0 + 0.8 * k + 0.3 * math.sin(k * 3)
        o += B.worm_glow(x, 0.7 + 1.3 * ((k * 7) % 5) / 5, -1.35 + 0.1 * math.sin(k), k * 0.7,
                         (150, 255, 170) if k % 3 else (170, 220, 255))
    o += B.stones([(TX0 + 8.0, -0.55, 0.32), (TX0 + 3.5, -0.9, 0.2), (TX0 + 13, -0.8, 0.25)])
    return o


def den_static():
    cx, cz = DEN
    o = B.dirt_wall(cx, cz - 0.2, 6.3, 0, 350, n=36, seed=7, cols=((150, 92, 64), (128, 76, 52), (168, 108, 72)))
    o += B.fireplace(cx + 0.3, cz - 3.3)
    o += B.lantern(cx - 1.6, 2.4, cz - 2.0, glow=(255, 190, 110))
    o += [Ell((cx + 4.6, 0.75, cz - 3.2), rot_y(-0.9) @ np.diag([0.12, 0.6, 0.55]), (24, 16, 12), 0.0)]          # exit tunnel hole
    o += B.roots([(cx - 0.5, cz - 1.0, 0.8), (cx + 1.8, cz - 0.4, 0.9)])
    # Ember's shelf of 'collected' things: pans, a boot, an umbrella
    o += [Ell((cx - 2.6, 1.3, cz - 2.9), np.diag([0.8, 0.05, 0.3]), B.WOOD_D, 0.2),
          Ell((cx - 3.0, 1.45, cz - 2.9), np.diag([0.12, 0.1, 0.12]), (90, 90, 96), 0.6),
          Cap((cx - 2.5, 1.36, cz - 2.9), (cx - 2.5, 1.65, cz - 2.9), 0.07, (120, 60, 40), 0.3),
          Ell((cx - 2.1, 1.45, cz - 2.9), np.diag([0.1, 0.12, 0.1]), (60, 120, 200), 0.5)]
    o += B.table(DT[0], DT[1], top=(170, 110, 70), r=0.62) + B.plate_set(DT[0] + 0.15, 0.67, DT[1])
    o += [Cap((DT[0] + 0.75, 0.0, DT[1]), (DT[0] + 0.75, 0.42, DT[1]), 0.18, B.WOOD, 0.2)]                # Ember's stool
    return o


def meadow_static():
    cx, cz = MEAD
    o = [Ell((cx + x, 0, z), np.diag([rx, ry, rx * 0.5]), col, 0.0)
         for (x, z, rx, ry, col) in ((-30, -60, 30, 12, (112, 178, 104)), (20, -70, 36, 16, (104, 170, 96)),
                                      (50, -55, 26, 10, (124, 184, 112)), (-60, -50, 30, 14, (110, 172, 100)))]
    o += W.far_trees([(cx - 9, -12), (cx - 4, -15), (cx + 5, -13), (cx + 10, -11), (cx + 1, -17)])
    o += W.tree(cx - 3.6, cz - 2.6, 2.6) + W.tree(cx + 5.4, cz - 3.0, 2.8)
    o += W.pond(POND[0], POND[1], POND[2], POND[3])
    o += W.bush(cx - 1.8, cz - 1.6, 0.55) + W.bush(cx + 2.4, cz + 1.8, 0.5, (90, 170, 76))
    o += W.flowers([(cx - 2.4, 1.0), (cx - 0.6, 2.0), (cx + 1.0, 1.4), (cx + 2.2, -0.4), (cx - 3.2, -0.2), (cx + 0.4, 2.8),
                    (cx - 1.4, 2.8), (cx + 3.2, 0.8), (cx - 4.2, 1.6), (cx + 4.0, 2.2), (cx + 1.8, 3.0)])
    return o


def build():
    s = Story3D("Who Keeps Digging Holes in the Rabbit's House?", duration=247.0, seed=3003)
    GR_ROOM = dict(col=B.DIRT, patches=[(0, -0.3, 1.6, (170, 70, 70)), (0, -0.3, 1.25, (196, 90, 80))])
    s.scene(0.0, sky=B.SKY_UNDER, sun=(-0.15, 1.0, 0.35), static=room_static, ground=GR_ROOM,
            casters=[((-1.3, 0.9, -3.3), 0.5), ((ST[0], 0.5, ST[1]), 0.4)])
    s.scene(65.0, sky=B.SKY_TUNNEL, sun=(-0.2, 0.7, 0.6), static=tunnel_static, ground=dict(col=(112, 80, 54), patches=[]), casters=[])
    s.scene(96.0, sky=B.SKY_DEN, sun=(0.3, 0.7, 0.6), static=den_static,
            ground=dict(col=(136, 88, 60), patches=[(DT[0], DT[1], 1.3, (150, 60, 50))]), casters=[((DT[0], 0.6, DT[1]), 0.5)])
    s.scene(124.0, sky=B.SKY_TUNNEL, sun=(-0.2, 0.7, 0.6), static=tunnel_static, ground=dict(col=(112, 80, 54), patches=[]), casters=[])
    s.scene(130.4, sky=SKY_DAY, sun=(-0.45, 0.8, 0.45), static=meadow_static,
            ground=dict(col=(110, 178, 74), patches=[(MEAD[0] - 0.7, 0.6, 0.9, (150, 120, 80))]),
            casters=[((MEAD[0] - 3.6, 3.4, -2.6), 1.2), ((MEAD[0] + 5.4, 3.6, -3.0), 1.2)])
    s.scene(158.0, sky=B.SKY_UNDER, sun=(-0.15, 1.0, 0.35), static=room2_static, ground=GR_ROOM,
            casters=[((-1.3, 0.9, -3.3), 0.5), ((ST[0], 0.5, ST[1]), 0.4)])

    s.cam_face = True
    s.cam_face_off = [(65.0, 96.0), (124.0, 130.4)]
    s.cam_bounds = [(0.0, 65.0, 0.0, -0.2, 5.3), (158.0, 999.0, 0.0, -0.2, 5.3), (96.0, 124.0, DEN[0], DEN[1] - 0.2, 5.0)]
    BEN = s.add('benny', 'benny', x=CH[0], y=0.32, z=CH[1] + 0.05, sit=1.0)
    DIG = s.add('digby', 'digby', x=-0.35, y=-1.6, z=0.05)
    EMB = s.add('ember', 'ember', x=DT[0] + 0.75, y=0.4, z=DT[1], yaw=-1.57, sit=1.0)
    for (h0, h1) in ((0.0, 36.25), (37.1, 38.15), (39.0, 40.05), (40.9, 41.75), (42.45, 45.95)):
        DIG.hide(h0, h1)
    EMB.hide(0.0, 96.0)

    VOICE = {'benny': dict(shock='gasp', angry='grumble', grumpy='grumble', happy='squeak', grin='squeak', proud='tada', laugh='giggle',
                           sad='aww', worried='ooh', scared='eek', sneaky='tick', determined='hmm', love='aww', relieved='aww',
                           strain='stretch', yawn='yawn'),
             'digby': dict(shock='gasp', angry='grumble', grumpy='grumble', happy='hmm', grin='giggle', proud='tada', laugh='laugh',
                           sad='aww', worried='hmm', scared='eek', sneaky='sniff', determined='grumble', love='aww', relieved='aww'),
             'ember': dict(shock='gasp', angry='grumble', grumpy='grumble', happy='snicker', grin='snicker', sneaky='snicker',
                           laugh='snicker', sad='aww', worried='ooh', scared='eek', love='aww', determined='hmm', proud='tada')}

    def X(a, t, name, gain=0.8, snd=None, dur=0.2, **kw):
        """expression + its sound, always together (owner's rule)"""
        a.expr(t, name, dur, **kw)
        sn = snd if snd is not None else VOICE[a.kind].get(name)
        if sn:
            s.sfx(t + 0.05, sn, gain)
        return a

    def ffall(a, t0, y0, y1=0.0, dur=0.3, land='thump', **extra):
        """FAST fall (owner's wish): accelerate down, land with a squash + a sound"""
        a.drive(t0, t0 + dur, lambda t: dict(y=y0 + (y1 - y0) * ((t - t0) / dur) ** 2, **extra))
        a.set(t0 + dur, 0.01, y=y1)
        s.sfx(t0, 'whoosh_down', 0.6)
        s.sfx(t0 + dur, land, 0.9)
        a.squash(t0 + dur, 0.72, 0.35)

    def dizzy(a, t0, dur=1.6):
        """head spins + crossed eyes + stars + tweeting birds"""
        a.osc_add(t0, t0 + dur, 'head_roll', 0.32, 11.0).osc_add(t0, t0 + dur, 'head_turn', 0.3, 11.0)
        a.expr(t0, 'worried', 0.1, eyes_big=1.15, pupil=0.7)
        a.look(t0, ((0.7, 0.0), (-0.7, 0.0)), 0.1)
        a.look(t0 + dur, (0.0, 0.0), 0.2)
        s.stars(t0, t0 + dur, a.name)
        s.sfx(t0 + 0.05, 'dizzy', 0.8)

    holes = []       # (t_on, t_off, x, z, r)
    sprays = []      # (t, x, z, big, y0)

    def pop_up(t, x, z, full=False, big=1.0, hole=True, rise=0.3):
        """Digby bursts out of the ground (signature dirtburst)"""
        DIG.place(t - 0.01, x, z, y=-1.6)
        DIG.hide(t - 0.4, t - 0.01) if False else None
        DIG.rise(t, t + rise, 0.0 if full else -0.62)
        s.sfx(t, 'dirtburst', 0.9 * big)
        sprays.append((t, x, z, big, 0.1))
        if hole:
            holes.append((t, 1e9, x, z, 0.42 if full else 0.36))

    def sink(t, dur=0.25):
        DIG.rise(t, t + dur, -1.6)
        s.sfx(t, 'dig', 0.5)

    # ---------------------------------------------------------------- icons
    SKYI = ((236, 214, 180), (252, 240, 220))

    def icon_pan():
        pr = cast3d.benny(dict(x=0, y=0, z=0, yaw=0.4, armR=(2.7, 0.3), acc=('panR',), brow=0.8, smile=0.4))
        pr += B.hole(0.55, 0.45, 0.3)
        return pr, Camera((0.6, 1.4, 3.6), (0.2, 0.95, 0), 40), SKYI

    def icon_goggles():
        pr = cast3d.digby(dict(x=0, y=0, z=0, yaw=0.3, acc=('goggles_on',), smile=0.95, armR=(2.4, 0.3)))
        return pr, Camera((0.4, 1.1, 2.6), (0, 0.85, 0), 38), SKYI

    def icon_home():
        pr = B.armchair(0, -0.2) + B.hole(0.9, 0.4, 0.35) + B.hole(-0.9, 0.5, 0.3) + B.hole(0.1, 0.9, 0.3)
        pr += B.dirt_wall(0, 0, 2.2, 180, 0, n=8, seed=1, size=0.8)
        return pr, Camera((0, 2.2, 3.2), (0, 0.4, 0), 44), ((70, 48, 34), (120, 88, 60))

    for k, fn in (('pan', icon_pan), ('goggles', icon_goggles), ('home', icon_home)):
        s.icon(k, fn)

    # ================================================================ A: HOOK (0 - 16)
    s.title(0.4, 3.9, 'Holes in My House!')
    BEN.set(0.0, 0.01, acc=('cupR',)).arms(0.0, ((0.45, 0.2), (1.2, 1.0)), 0.01)
    X(BEN, 0.0, 'happy', 0.5)
    BEN.set(0.4, 0.3, mouth=0.22, smile=0.2).set(1.0, 0.2, mouth=0.0)
    s.sfx(0.45, 'shh', 0.35)                         # blowing on the tea
    s.shot(0.0, 'medium', ['benny'], ang=-15, zoom=1.1)
    s.sfx(0.9, 'rumble', 0.8)
    BEN.shake(1.0, 2.1, 0.02, 30)
    X(BEN, 1.2, 'worried', 0.7)
    BEN.look(1.3, (0.0, -0.8)).set(1.3, 0.3, head_nod=0.25)
    s.shot(1.3, 'fixed', pos=(1.3, 0.7, 1.6), look=(0.0, 0.45, -0.7), fov=44)
    # BOOM - launched up, ears catch a root

    def launch(t):
        u = (t - 2.1) / 0.5
        return dict(y=0.32 + (1.22 - 0.32) * (1 - (1 - u) ** 2), roll=2 * math.pi * u, sit=1 - u, x=0.1 * u, z=CH[1] + 0.05 - 0.05 * u)
    BEN.drive(2.1, 2.6, launch)
    s.sfx(2.1, 'dirtburst', 1.0)
    s.sfx(2.15, 'whoosh_up', 0.7)
    sprays.append((2.1, CH[0], CH[1], 1.3, 0.3))
    holes.append((2.1, 158.0, CH[0], CH[1], 0.45))
    X(BEN, 2.15, 'shock', 0.9)
    BEN.set(2.6, 0.01, y=1.22, roll=0.0, sit=0.0, x=0.1, z=CH[1], flap=1.0, head_nod=0.0)
    BEN.look(2.6, (0.0, 0.3))
    BEN.osc_add(2.6, 4.0, 'roll', 0.15, 5.0).osc_add(2.6, 4.0, 'walk', 2.0, 9.0)
    BEN.arms(2.6, 'up', 0.15)
    cup_fly = (2.1, 2.95)
    BEN.set(2.95, 0.01, acc=('cuphead',))
    s.sfx(2.95, 'clink', 0.6)
    s.sfx(3.05, 'splat', 0.6)
    s.shot(2.1, 'fixed', pos=(0.6, 1.2, 3.6), look=(0.05, 1.6, -0.7), fov=52)
    X(BEN, 3.1, 'worried', 0.6, eyes_big=1.25)
    s.shot(3.1, 'close', ['benny'], ang=15)
    s.sfx(3.95, 'vinesnap', 0.9)
    BEN.set(4.0, 0.01, flap=0.0)
    ffall(BEN, 4.0, 1.22, 0.0, 0.3)
    BEN.set(4.3, 0.15, sit=1.0)
    X(BEN, 4.0, 'scared', 0.6, snd='eek')
    s.shot(4.0, 'fixed', pos=(0.7, 1.3, 3.4), look=(0.1, 1.2, -0.7), fov=54)
    BEN.arms(4.3, 'down', 0.3)
    dizzy(BEN, 4.4, 1.7)
    s.shot(4.4, 'close', ['benny'], ang=-10)
    BEN.shake(6.2, 6.6, 0.05, 30)
    BEN.set(6.4, 0.01, acc=())
    s.sfx(6.4, 'clink', 0.5)
    X(BEN, 6.6, 'shock', 0.7)
    BEN.look(6.6, (0.0, -0.6))
    s.shot(6.6, 'fixed', pos=(0.9, 1.4, 1.9), look=(0.0, 0.2, -0.7), fov=46)
    BEN.set(7.2, 0.3, sit=0.0)
    BEN.walk(7.4, 7.9, (CH[0] + 0.05, CH[1] + 0.62), 'hop')
    s.sfx(7.5, 'boing', 0.3)
    BEN.face(7.9, math.pi, 0.2)
    BEN.set(8.1, 0.3, lean=0.45).look(8.1, (0.0, -0.8))
    X(BEN, 8.1, 'worried', 0.5, snd='hmm')
    s.shot(8.0, 'fixed', pos=(0.9, 0.7, -1.6), look=(0.0, 0.7, -0.2), fov=50)
    s.sfx(8.6, 'sniff', 0.9)
    s.sfx(9.1, 'sniff', 0.7)
    sprays.append((9.0, CH[0], CH[1], 0.35, 0.05))
    X(BEN, 9.5, 'scared', 0.9)
    BEN.set(9.5, 0.2, lean=0.0)
    BEN.jump(9.6, 10.1, (CH[0] + 0.1, CH[1] + 1.2), 0.4)
    s.sfx(9.6, 'boing', 0.5)
    s.shot(9.5, 'close', ['benny'], ang=-20)

    # ================================================================ B: the holes (10 - 48)
    BEN.face(10.3, 0.4, 0.3)
    X(BEN, 10.4, 'determined', 0.6)
    s.shot(10.3, 'medium', ['benny'], ang=-20)
    chair_fly = (2.1, 2.9)
    BEN.walk(11.0, 11.8, (0.55, -1.25), 'hop')
    BEN.arms(11.9, 'push', 0.2)
    X(BEN, 12.0, 'strain', 0.7)
    chair_upright = 12.4
    s.sfx(12.4, 'thump', 0.6)
    chair_slide = (12.6, 13.4)
    BEN.walk(12.6, 13.4, (0.25, -0.95), 'walk', face=False)
    s.sfx(12.7, 'scratch', 0.5)
    s.shot(11.0, 'full', ['benny'], ang=25, zoom=1.2)
    BEN.arms(13.5, 'down')
    BEN.jump(13.6, 14.1, (CH[0], CH[1] + 0.05), 0.35, y1=0.32)
    BEN.face(13.6, 0.0, 0.3)
    BEN.set(14.1, 0.2, sit=1.0)
    s.sfx(14.1, 'boing', 0.4)
    X(BEN, 14.2, 'proud', 0.6)
    BEN.arms(14.6, ((0.45, 0.2), (1.25, 0.6)), 0.3)
    BEN.set(14.9, 0.01, acc=('cupR',))
    s.sfx(14.9, 'clink', 0.4)
    BEN.arms(15.0, ((0.45, 0.2), (1.2, 1.0)), 0.3)
    BEN.set(15.5, 0.3, mouth=0.3, head_nod=0.1)
    s.shot(13.6, 'medium', ['benny'], ang=10)
    # POP under the bed - the bed jumps, the pillow flies
    s.sfx(16.0, 'dirtburst', 1.0)
    sprays.append((16.0, H_BED[0], H_BED[1], 1.0, 0.1))
    holes.append((16.0, 158.0, H_BED[0], H_BED[1], 0.4))
    bed_jump = 16.0
    pillow_fly = (16.0, 16.9)
    X(BEN, 16.2, 'shock', 1.0)
    BEN.set(16.2, 0.2, mouth=0.95, head_nod=0.0)
    s.sfx(16.3, 'splash', 0.4)
    s.shot(16.0, 'fixed', pos=(1.0, 1.6, 2.4), look=(2.2, 0.7, -1.6), fov=50)
    s.shot(16.7, 'close', ['benny'], ang=30)
    BEN.set(17.4, 0.01, acc=())
    BEN.set(17.4, 0.2, sit=0.0)
    BEN.arms(17.4, 'down')
    BEN.walk(17.6, 18.4, (1.35, 0.35), 'hop')
    s.sfx(17.7, 'boing', 0.3)
    s.sfx(18.1, 'boing', 0.3)
    BEN.set(18.5, 0.25, lean=0.6).arms(18.5, 'hold_front', 0.2)
    pillow_carry = (18.7, 19.9)
    BEN.set(18.8, 0.25, lean=0.0)
    BEN.walk(18.9, 19.9, (H_BED[0] - 0.15, H_BED[1] + 0.6), 'hop')
    s.shot(17.6, 'full', ['benny'], ang=-20, zoom=1.2)
    BEN.arms(20.0, 'push', 0.15)
    s.sfx(20.2, 'pop', 0.7)
    X(BEN, 20.5, 'proud', 0.6)
    BEN.arms(20.6, 'down')
    s.shot(19.9, 'medium', ['benny'], ang=-25)
    # the bath drains, the duck disappears
    s.sfx(21.4, 'drain', 1.0)
    drain = (21.4, 23.2)
    BEN.face(21.6, -2.2, 0.25)
    X(BEN, 21.7, 'shock', 0.8)
    s.shot(21.4, 'fixed', pos=(-1.6, 1.5, 0.8), look=(-2.7, 0.3, -1.5), fov=46)
    BEN.walk(22.3, 23.7, (TU[0] + 1.05, TU[1] + 0.25), 'hop')
    for k in range(3):
        s.sfx(22.4 + 0.46 * k, 'boing', 0.3)
    s.shot(22.3, 'full', ['benny'], ang=-30, zoom=1.2)
    BEN.face(23.7, -1.75, 0.2)
    BEN.set(23.8, 0.3, lean=0.45).look(23.8, (-0.3, -0.7))
    s.shot(23.8, 'fixed', pos=(-1.2, 1.5, 0.6), look=(-2.4, 0.4, -1.4), fov=42)
    X(BEN, 24.4, 'sad', 0.8)
    BEN.set(24.4, 0.6, flap=-1.0, lean=0.0)
    s.shot(24.6, 'close', ['benny'], ang=-30)
    # the soup pot falls into a hole
    pot_fall = 25.9
    s.sfx(25.9, 'dirtburst', 0.6)
    s.sfx(26.3, 'clang', 0.9)
    holes.append((25.9, 158.0, H_POT[0], H_POT[1], 0.36))
    sprays.append((25.9, H_POT[0], H_POT[1], 0.6, 0.1))
    BEN.face(26.0, 2.4, 0.3)
    s.shot(25.9, 'fixed', pos=(0.4, 1.6, -0.4), look=(1.6, 0.6, -2.8), fov=46)
    X(BEN, 26.7, 'angry', 1.0)
    BEN.set(26.7, 0.4, flap=1.0)
    for k in range(2):
        BEN.jump(27.0 + 0.4 * k, 27.4 + 0.4 * k, None, 0.2)
        s.sfx(27.35 + 0.4 * k, 'stamp', 0.7)
    s.shot(26.7, 'close', ['benny'], ang=-20)
    BEN.face(28.0, 0.2, 0.3)
    s.bubble(28.3, 31.0, 'benny', 'pan')
    X(BEN, 28.4, 'sneaky', 0.6)
    s.sfx(28.35, 'ding', 0.7)
    s.shot(28.3, 'medium', ['benny'], ang=10)
    BEN.walk(31.0, 32.2, (CB[0] + 0.15, CB[1] + 0.8), 'hop')
    BEN.face(32.2, math.pi, 0.2)
    BEN.arms(32.4, ((0.45, 0.0), (2.0, 0.9)), 0.2)
    BEN.set(32.6, 0.01, acc=('panR',))
    s.sfx(32.6, 'clang', 0.4)
    s.shot(31.0, 'fixed', pos=(-3.4, 1.5, 0.6), look=(-1.3, 0.8, -2.2), fov=52)
    BEN.walk(33.2, 34.4, (0.3, 0.75), 'hop')
    BEN.face(34.4, 0.0, 0.2)
    BEN.arms(34.5, ((0.5, 0.2), (2.7, 0.3)), 0.25)
    BEN.set(34.5, 0.3, squash=0.9)
    X(BEN, 34.6, 'determined', 0.7)
    BEN.look(35.0, (-0.8, 0.0)).look(35.5, (0.8, 0.0)).look(36.0, (0.0, 0.0))
    s.sfx(35.0, 'tick', 0.5)
    s.sfx(35.5, 'tick', 0.5)
    s.shot(33.2, 'full', ['benny'], ang=-10, zoom=1.25)
    s.shot(34.8, 'close', ['benny'], ang=0)
    # whack-a-mole: the snout pops up, Benny whacks... too late every time
    whack_t = [36.3, 38.2, 40.1]
    for k, tw in enumerate(whack_t):
        hx, hz = WHACK[k]
        pop_up(tw, hx, hz, full=False, big=0.6)
        s.sfx(tw + 0.35, 'sniff', 0.6)
        sink(tw + 0.75)
        BEN.face(tw + 0.15, math.atan2(hx - (0.3 if k == 0 else WHACK[k - 1][0] + 0.35), hz - (0.75 if k == 0 else WHACK[k - 1][1] + 0.3)), 0.12)
        BEN.jump(tw + 0.3, tw + 0.85, (hx + 0.35, hz + 0.3), 0.45)
        BEN.arms(tw + 0.7, ((0.5, 0.2), (1.2, 1.2)), 0.08).arms(tw + 1.2, ((0.5, 0.2), (2.7, 0.3)), 0.25)
        s.sfx(tw + 0.85, 'bonk', 0.8)
        X(BEN, tw + 1.0, 'grumpy', 0.5)
    s.shot(36.2, 'full', ['benny'], ang=10, zoom=1.35)
    s.shot(38.1, 'full', ['benny'], ang=-25, zoom=1.35)
    s.shot(40.0, 'full', ['benny'], ang=20, zoom=1.35)
    # the 4th pops right at his foot -> he whacks his own foot
    pos4 = (WHACK[2][0] + 0.35, WHACK[2][1] + 0.3)
    pop_up(41.8, pos4[0] + 0.28, pos4[1] + 0.12, full=False, big=0.5)
    sink(42.15)
    BEN.look(41.9, (0.4, -0.8))
    BEN.arms(42.2, ((0.5, 0.2), (1.0, 0.9)), 0.08)
    s.sfx(42.35, 'bonk', 1.0)
    X(BEN, 42.4, 'scared', 0.9, snd='ouch', eyes_big=1.3)
    BEN.set(42.5, 0.01, acc=())
    s.sfx(42.5, 'clang', 0.5)
    for k in range(3):
        BEN.jump(42.6 + 0.42 * k, 43.02 + 0.42 * k, None, 0.25)
        s.sfx(42.62 + 0.42 * k, 'boing', 0.4)
    BEN.arms(42.6, ((0.5, 0.2), (0.9, 1.2)), 0.1)
    s.shot(42.0, 'close', ['benny'], ang=-15)
    BEN.set(43.9, 0.15, lean=-0.6)
    ffall(BEN, 43.9, 0.3, 0.0, 0.25, sit=1.0, lean=-0.6)
    BEN.set(44.2, 0.4, lean=0.0, sit=1.0)
    BEN.arms(44.2, 'down')
    dizzy(BEN, 44.3, 1.5)
    s.shot(43.9, 'full', ['benny'], ang=10, zoom=1.3)

    # ================================================================ C: Digby (46 - 66)
    w5 = (pos4[0] - 0.55, pos4[1] - 0.55)
    pop_up(46.0, w5[0], w5[1], full=True, big=1.1, rise=0.6)
    DIG.face(46.0, 0.6, 0.01)
    DIG.osc_add(46.6, 47.6, 'head_turn', 0.3, 8.0)
    s.sfx(46.7, 'sniff', 0.8)
    s.sfx(47.1, 'sniff', 0.8)
    X(DIG, 46.6, 'happy', 0.3, snd='')
    s.shot(46.0, 'fixed', pos=((w5[0] + pos4[0]) / 2 + 0.4, 1.3, 4.9), look=((w5[0] + pos4[0]) / 2, 0.8, 1.9), fov=50)
    BEN.face(47.4, math.atan2(w5[0] - pos4[0], w5[1] - pos4[1]), 0.15)
    DIG.walk(47.2, 47.6, (w5[0] + 0.04, w5[1] + 0.04), 'scurry')
    _m = np.array([(pos4[0] + w5[0] + 0.18) / 2, (pos4[1] + w5[1] + 0.2) / 2])
    _d = np.array([pos4[0] - (w5[0] + 0.18), pos4[1] - (w5[1] + 0.2)])
    _p = np.array([-_d[1], _d[0]]) / np.linalg.norm(_d)
    if _p[1] < 0:
        _p = -_p
    nose_shot = 47.4      # camera placed after all moves are known (see the end of build)
    X(BEN, 47.8, 'shock', 1.0, snd='eek')
    BEN.set(47.9, 0.2, sit=0.0)
    BEN.jump(48.0, 48.9, (CH[0] - 0.05, CH[1] - 0.75), 1.1)
    BEN.arms(48.0, 'up', 0.1)
    s.sfx(48.0, 'whoosh', 0.6)
    s.sfx(48.9, 'thump', 0.5)
    BEN.face(48.9, 0.0, 0.2)
    BEN.set(48.9, 0.3, squash=0.62).arms(48.9, 'down')
    s.shot(48.0, 'fixed', pos=(0.3, 1.6, 4.6), look=(0.0, 0.9, 0.3), fov=60)
    # Digby can't see: walks with his claws out, bumps the table, bows to the teapot
    DIG.arms(48.6, 'push', 0.3)
    DIG.walk(48.6, 50.6, (TB[0] - 0.35, TB[1] + 0.75), 'scurry')
    for k in range(5):
        s.sfx(48.7 + 0.4 * k, 'step', 0.25)
    DIG.look(48.6, ((0.6, 0.3), (-0.6, -0.2)))
    s.shot(48.9, 'full', ['digby'], ang=25, zoom=1.2)
    s.sfx(50.6, 'bonk', 0.8)
    table_bump = 50.6
    X(DIG, 50.7, 'worried', 0.6, snd='ouch')
    DIG.face(50.9, 0.7, 0.3)
    DIG.set(51.3, 0.4, lean=0.45, head_nod=0.3).set(52.1, 0.4, lean=0.0, head_nod=0.0)
    X(DIG, 51.3, 'happy', 0.6, snd='hmm')
    DIG.arms(51.3, 'down')
    s.shot(50.6, 'medium', ['digby'], ang=-20)
    BEN.set(51.6, 0.4, squash=1.0, y=0.25)
    X(BEN, 52.0, 'sneaky', 0.6, snd='hmm')
    s.shot(51.6, 'close', ['benny'], ang=10)
    BEN.set(52.8, 0.3, y=0.0)
    BEN.walk(53.0, 54.0, (TB[0] - 0.9, TB[1] + 1.05), 'tiptoe')
    BEN.face(54.0, 1.0, 0.2)
    BEN.arms(54.1, ((0.45, 0.0), (1.4, 1.0)), 0.15).osc_add(54.2, 55.2, 'armR_wave', 0.35, 14.0)
    BEN.set(54.1, 0.01, acc=('openR',))
    s.sfx(54.3, 'whoosh', 0.3)
    X(BEN, 55.2, 'worried', 0.5, snd='hmm')
    BEN.arms(55.4, 'down').set(55.4, 0.01, acc=())
    DIG.face(54.0, -1.6, 0.4)
    s.shot(53.0, 'full', ['benny', 'digby'], ang=10)
    X(DIG, 55.6, 'sad', 0.8)
    s.bubble(55.8, 58.8, 'digby', 'goggles')
    s.sfx(55.9, 'ding', 0.5)
    s.shot(55.6, 'medium', ['digby'], ang=-75)
    s.caption(56.2, 58.6, 'He lost his goggles...?')
    # he smells the carrot cake -> digs under the table -> off through the wall
    DIG.face(59.0, 1.2, 0.3)
    s.sfx(59.1, 'sniff', 0.9)
    X(DIG, 59.3, 'love', 0.7)
    DIG.look(59.2, (0.6, 0.2))
    s.shot(59.0, 'close', ['digby'], ang=20)
    sink(60.0, 0.3)
    DIG.hide(60.35, 61.0)
    sprays.append((60.0, TB[0] - 0.35, TB[1] + 0.75, 0.7, 0.1))
    holes.append((60.0, 158.0, TB[0] - 0.35, TB[1] + 0.75, 0.36))
    table_flip = 60.6
    s.sfx(60.6, 'dirtburst', 1.0)
    sprays.append((60.6, TB[0], TB[1], 1.0, 0.2))
    s.sfx(60.8, 'crash', 0.6)
    X(BEN, 60.7, 'shock', 0.8)
    BEN.jump(60.9, 61.5, (TB[0] - 0.2, TB[1] + 0.9), 0.5)
    BEN.arms(61.0, 'hold_front', 0.1)
    BEN.set(61.45, 0.01, acc=('cakeL',))
    BEN.arms(61.5, ((1.15, 1.05), (0.45, 0.0)), 0.2)
    s.sfx(61.5, 'pop', 0.6)
    s.shot(59.9, 'fixed', pos=(TB[0] + 0.4, 1.3, TB[1] + 3.2), look=(TB[0], 0.9, TB[1]), fov=50)
    X(BEN, 62.0, 'relieved', 0.6)
    # Digby comes out at the table, digs off into the back wall
    DIG.place(61.0, TB[0] + 0.2, TB[1] - 0.2, y=0.0, yaw=math.pi)
    DIG.walk(61.6, 63.3, (WH[0], WH[2] + 0.6), 'scurry')
    DIG.arms(61.6, 'push', 0.2).osc_add(62.0, 63.4, 'roll', 0.12, 20.0)
    s.sfx(62.6, 'dig', 0.9)
    s.sfx(63.2, 'dirtburst', 0.8)
    wall_hole = 62.9
    DIG.hide(63.4, 65.0)
    ceiling_rain = (63.2, 65.0)
    s.sfx(63.4, 'rumble', 0.6)
    s.shot(61.6, 'fixed', pos=(2.8, 1.6, 1.2), look=(0.6, 0.8, -3.2), fov=52)
    BEN.face(63.6, math.pi - 0.2, 0.3)
    X(BEN, 63.8, 'worried', 0.7)
    s.shot(63.6, 'close', ['benny'], ang=0)
    X(BEN, 64.4, 'determined', 0.7)
    BEN.walk(64.4, 64.98, (WH[0], -1.0), 'hop')

    # ================================================================ D: the tunnels (65 - 96)
    BEN.place(65.0, TX0 - 0.6, 0.0, y=0.0, yaw=1.57)
    BEN.walk(65.2, 67.0, (TX0 + 2.0, 0.0), 'hop')
    for k in range(4):
        s.sfx(65.3 + 0.46 * k, 'boing', 0.25)
    s.sfx(65.4, 'drip', 0.5)
    s.shot(65.0, 'full', ['benny'], ang=0, zoom=1.3)
    DIG.place(65.0, TX0 + 3.6, -0.05, y=0.0, yaw=1.57)
    DIG.walk(65.0, 72.0, (TX0 + 6.2, -0.05), 'scurry')
    DIG.arms(65.0, 'push', 0.1).osc_add(65.0, 72.0, 'roll', 0.1, 20.0)
    for k in range(5):
        s.sfx(65.6 + 1.3 * k, 'dig', 0.6)
    dig_spray = [(65.0, 72.0), (83.0, 90.5)]
    s.shot(67.0, 'full', ['benny', 'digby'], ang=0)
    BEN.walk(67.2, 68.4, (TX0 + 3.3, 0.0), 'hop')
    BEN.set(68.6, 0.01, acc=('cakeL', 'dirt'))
    s.sfx(68.6, 'splat', 0.8)
    X(BEN, 68.7, 'grumpy', 0.8)
    BEN.arms(69.2, ((1.15, 1.05), (2.2, 1.2)), 0.2).arms(70.2, ((1.15, 1.05), (0.45, 0.0)), 0.2)
    s.sfx(69.4, 'rustle', 0.4)
    s.shot(68.4, 'close', ['benny'], ang=10)
    # squeeze between two stones - stuck at the hips
    BEN.walk(70.6, 72.4, (TX0 + 7.7, 0.0), 'hop')
    BEN.walk(72.4, 72.9, (TX0 + 8.0, 0.0), 'walk')
    BEN.set(72.9, 0.2, squash=0.8)
    X(BEN, 73.0, 'strain', 0.8)
    BEN.osc_add(73.0, 75.0, 'walk', 3.0, 14.0).osc_add(73.0, 75.0, 'roll', 0.1, 9.0)
    s.sfx(73.3, 'squeak', 0.5)
    s.sfx(74.0, 'stretch', 0.5)
    s.shot(72.4, 'fixed', pos=(TX0 + 9.0, 1.4, 2.6), look=(TX0 + 8.0, 1.0, -0.1), fov=48)
    s.sfx(75.0, 'pop', 1.0)
    BEN.set(75.0, 0.1, squash=1.0)
    BEN.jump(75.0, 75.5, (TX0 + 9.4, 0.0), 0.35, y1=0.0)
    BEN.set(75.5, 0.15, lean=1.2)
    s.sfx(75.55, 'thump', 0.9)
    BEN.squash(75.55, 0.7, 0.3)
    X(BEN, 75.6, 'worried', 0.5, snd='')
    BEN.set(76.0, 0.3, lean=0.0)
    dizzy(BEN, 76.0, 1.2)
    s.shot(75.0, 'full', ['benny'], ang=-10, zoom=1.3)
    # cake bite interrupted - Digby pops up under him
    BEN.set(77.4, 0.3, sit=1.0, y=0.22)
    BEN.arms(77.6, ((1.5, 1.2), (0.45, 0.0)), 0.3)
    X(BEN, 77.8, 'love', 0.5)
    BEN.set(78.2, 0.3, mouth=0.75)
    s.shot(77.4, 'close', ['benny'], ang=-15)
    DIG.hide(72.0, 79.0)
    pop_up(79.0, TX0 + 9.4, -0.05, full=True, big=0.9, rise=0.4)
    BEN.jump(79.0, 79.8, (TX0 + 10.2, 0.05), 0.9, y1=0.0)
    BEN.set(79.0, 0.1, sit=0.0, mouth=0.0)
    X(BEN, 79.05, 'shock', 0.9, snd='boing')
    s.shot(79.0, 'full', ['benny', 'digby'], ang=0, zoom=1.15)
    X(BEN, 80.0, 'grumpy', 0.9)
    BEN.face(80.0, -1.57, 0.3)
    DIG.face(80.0, 1.57, 0.3)
    # tap tap on the helmet - *tink* (the goggles!)... he doesn't notice yet; friends
    BEN.arms(80.8, ((1.15, 1.05), (2.3, 0.9)), 0.2)
    s.sfx(81.0, 'knock', 0.6)
    s.sfx(81.2, 'sparkle', 0.5)
    goggle_glint = [(81.2, 0.6), (123.4, 1.0)]
    X(DIG, 81.5, 'happy', 0.6, snd='giggle')
    s.shot(80.8, 'medium', ['benny', 'digby'], ang=15)
    BEN.arms(82.3, ((1.15, 1.05), (1.4, 1.2)), 0.2)
    DIG.arms(82.3, ((0.35, 0.0), (1.4, 1.2)), 0.2)
    BEN.osc_add(82.5, 83.5, 'armR_wave', 0.15, 16.0)
    s.sfx(82.6, 'pop', 0.4)
    X(BEN, 82.6, 'happy', 0.6)
    s.shot(82.4, 'medium', ['benny', 'digby'], ang=-30)
    BEN.arms(83.6, ((1.15, 1.05), (0.45, 0.0)), 0.2)
    DIG.arms(83.6, 'push', 0.2)
    # side-scroll: digging on together
    DIG.face(83.8, 1.57, 0.2)
    DIG.walk(84.0, 90.5, (TX0 + 16.6, -0.05), 'scurry')
    DIG.osc_add(84.0, 90.5, 'roll', 0.1, 20.0)
    BEN.walk(84.6, 90.6, (TX0 + 15.5, 0.0), 'hop')
    for k in range(5):
        s.sfx(84.4 + 1.3 * k, 'dig', 0.6)
    s.shot(84.0, 'full', ['benny', 'digby'], ang=10, zoom=1.1)
    s.shot(87.0, 'full', ['benny', 'digby'], ang=-20, zoom=1.1)
    X(BEN, 88.0, 'happy', 0.5)
    s.sfx(90.6, 'crash', 0.9)
    s.sfx(90.7, 'dirtburst', 0.9)
    s.shot(90.0, 'medium', ['digby'], ang=30)
    X(DIG, 91.0, 'shock', 0.7)
    s.fade(95.6, 0.8)
    s.caption(92.0, 94.6, 'Uh-oh... a fox den!')
    BEN.walk(91.0, 93.0, (TX0 + 16.2, 0.0), 'hop')
    s.shot(92.0, 'full', ['benny', 'digby'], ang=0, zoom=1.2)
    X(BEN, 93.4, 'worried', 0.6)

    # ================================================================ E: the fox den (96 - 124)
    BEN.place(96.0, DEN[0] - 3.0, DEN[1] - 0.9, y=0.0, yaw=1.0)
    DIG.place(96.0, DEN[0] - 3.4, DEN[1] - 1.5, y=0.0, yaw=1.2)
    BEN.set(96.0, 0.01, acc=('cakeL',), sit=0.0, squash=1.0)
    sprays.append((96.0, DEN[0] - 3.6, DEN[1] - 1.6, 1.0, 0.6))
    s.sfx(96.0, 'dirtburst', 0.9)
    BEN.set(96.0, 0.01, lean=0.9)
    BEN.set(96.4, 0.3, lean=0.0)
    s.shot(96.0, 'full', ['benny', 'digby'], ang=10, zoom=1.15)
    X(EMB, 96.0, 'neutral', 0.0)
    EMB.osc_add(96.0, 98.0, 'head_nod', 0.05, 3.0)
    s.sfx(97.6, 'sniff', 0.7)
    EMB.face(97.8, -2.6, 0.5).look(97.8, (-0.5, 0.0))
    X(EMB, 98.2, 'sneaky', 0.9)
    EMB.set(98.6, 0.3, mouth=0.35).set(99.4, 0.3, mouth=0.0)
    s.shot(97.6, 'close', ['ember'], ang=-40)
    X(BEN, 99.6, 'scared', 0.9)
    BEN.arms(99.6, ((1.15, 1.25), (1.15, 1.05)), 0.2)
    s.shot(99.6, 'close', ['benny'], ang=20)
    DIG.walk(99.6, 100.6, (DEN[0] - 3.1, DEN[1] - 2.3), 'scurry')
    X(DIG, 100.7, 'happy', 0.5)
    DIG.arms(100.7, 'wave')
    EMB.set(100.6, 0.4, sit=0.0, y=0.0)
    EMB.walk(101.0, 103.4, (DEN[0] - 1.5, DEN[1] - 0.6), 'sneak')
    EMB.arms(101.0, 'push', 0.3).set(101.0, 0.01, acc=('openL', 'openR'))
    s.sfx(101.4, 'snicker', 0.8)
    FRONT = dict(pos=(DEN[0] - 0.6, 1.7, DEN[1] + 4.6), look=(DEN[0] - 0.8, 0.7, DEN[1] - 0.8), fov=60)
    s.shot(100.6, 'fixed', **FRONT)
    s.shot(102.4, 'medium', ['ember'], ang=0)
    # lunge -> Benny hops out of the way -> the fox trips over Digby and lands on her bottom
    EMB.jump(103.6, 104.3, (DEN[0] - 2.75, DEN[1] - 1.7), 0.5)
    BEN.jump(103.6, 104.1, (DEN[0] - 2.4, DEN[1] + 0.5), 0.5)
    s.sfx(103.6, 'whoosh', 0.7)
    X(BEN, 103.6, 'scared', 0.6)
    DIG.arms(103.6, 'down')
    s.sfx(104.3, 'crash', 0.8)
    EMB.set(104.3, 0.15, sit=1.0, roll=0.25)
    ffall(EMB, 104.3, 0.25, 0.0, 0.18)
    EMB.set(104.5, 0.01, acc=())
    X(EMB, 104.5, 'shock', 0.6)
    dizzy(EMB, 104.7, 1.4)
    X(DIG, 104.6, 'worried', 0.6, snd='hmm')
    s.shot(103.6, 'fixed', **FRONT)
    s.shot(104.8, 'fixed', pos=(DEN[0] - 1.0, 1.1, DEN[1] - 0.1), look=(DEN[0] - 2.75, 0.55, DEN[1] - 1.7), fov=50)
    # chase: across the den, in front of the table, towards the exit tunnel
    EMB.set(106.2, 0.3, sit=0.0, roll=0.0)
    BEN.walk(106.2, 109.4, (DEN[0] + 1.6, DEN[1] + 1.0), 'hop')
    EMB.walk(106.6, 109.8, (DEN[0] + 0.6, DEN[1] + 0.9), 'dash')
    X(EMB, 106.6, 'sneaky', 0.6)
    X(BEN, 106.3, 'scared', 0.6)
    for k in range(7):
        s.sfx(106.3 + 0.46 * k, 'boing', 0.25)
        s.sfx(106.7 + 0.36 * k, 'step', 0.3)
    s.shot(106.2, 'fixed', pos=(DEN[0] + 0.2, 1.6, DEN[1] + 4.8), look=(DEN[0] + 0.2, 0.7, DEN[1] - 0.2), fov=62)
    s.shot(108.0, 'medium', ['ember'], ang=0)
    s.shot(109.0, 'medium', ['benny'], ang=0)
    # the big leap: Benny ducks, Ember flies over him and crashes into her own stool
    BEN.face(109.6, -1.57, 0.2)
    X(BEN, 109.8, 'worried', 0.6)
    EMB.set(110.2, 0.3, squash=0.85)
    X(EMB, 110.2, 'sneaky', 0.8)
    EMB.set(110.55, 0.05, squash=1.0)
    EMB.jump(110.6, 111.4, (DEN[0] + 2.7, DEN[1] + 0.9), 0.9)
    EMB.arms(110.6, 'push', 0.1)
    s.sfx(110.6, 'whoosh', 0.8)
    BEN.set(110.65, 0.12, squash=0.55)
    X(BEN, 110.65, 'scared', 0.8, blink=1.0)
    s.shot(110.2, 'fixed', pos=(DEN[0] + 1.9, 1.3, DEN[1] + 4.2), look=(DEN[0] + 1.9, 0.8, DEN[1] + 0.8), fov=56)
    s.sfx(111.4, 'crash', 1.0)
    EMB.set(111.4, 0.12, sit=1.0, roll=-0.3)
    ffall(EMB, 111.4, 0.25, 0.0, 0.18)
    dizzy(EMB, 111.7, 1.6)
    BEN.set(111.6, 0.3, squash=1.0)
    X(BEN, 111.8, 'shock', 0.6, snd='ooh')
    s.shot(111.6, 'fixed', pos=(DEN[0] + 2.2, 1.0, DEN[1] + 3.6), look=(DEN[0] + 2.7, 0.5, DEN[1] + 0.9), fov=46)
    # Digby pops up at the exit tunnel: 'this way!'
    DIG.hide(106.0, 113.4)
    pop_up(113.4, DEN[0] + 3.6, DEN[1] - 2.2, full=True, big=0.8, rise=0.4)
    DIG.face(113.5, -2.0, 0.2)
    DIG.arms(114.0, 'wave', 0.2)
    X(DIG, 114.0, 'happy', 0.7, snd='hmm')
    s.shot(113.4, 'medium', ['digby'], ang=0)
    BEN.walk(114.8, 116.4, (DEN[0] + 3.0, DEN[1] - 1.8), 'hop')
    s.sfx(114.9, 'boing', 0.4)
    s.sfx(115.5, 'boing', 0.4)
    X(BEN, 114.8, 'happy', 0.6)
    s.shot(114.8, 'fixed', pos=(DEN[0] + 1.6, 1.5, DEN[1] + 3.4), look=(DEN[0] + 3.2, 0.8, DEN[1] - 1.8), fov=54)
    EMB.set(116.0, 0.3, sit=0.0, roll=0.0)
    EMB.face(116.6, 1.4, 0.3)
    X(EMB, 116.8, 'angry', 1.0)
    s.shot(116.6, 'close', ['ember'], ang=30)
    BEN.walk(117.4, 118.6, (DEN[0] + 4.25, DEN[1] - 2.85), 'hop')
    DIG.walk(117.2, 118.8, (DEN[0] + 4.35, DEN[1] - 3.0), 'scurry')
    EMB.walk(118.0, 120.4, (DEN[0] + 3.9, DEN[1] - 2.6), 'dash')
    s.sfx(117.5, 'boing', 0.4)
    s.shot(117.4, 'fixed', pos=(DEN[0] + 1.0, 1.6, DEN[1] + 3.6), look=(DEN[0] + 3.3, 0.8, DEN[1] - 2.0), fov=58)
    BEN.hide(118.7, 124.0)
    DIG.hide(118.9, 124.0)
    EMB.hide(120.4, 124.6)
    s.subscribe(119.0)
    s.shot(119.6, 'fixed', pos=(DEN[0] + 1.6, 1.5, DEN[1] + 2.4), look=(DEN[0] + 4.2, 0.9, DEN[1] - 2.8), fov=46)

    # ================================================================ F: dead end -> the goggles! (124 - 131)
    DE = TX0 + 18.4
    BEN.place(124.0, DE - 2.4, 0.0, y=0.0, yaw=1.57)
    DIG.place(124.0, DE - 3.1, -0.05, y=0.0, yaw=1.57)
    BEN.walk(124.0, 124.9, (DE - 0.2, 0.05), 'hop')
    DIG.walk(124.0, 125.1, (DE - 0.85, -0.1), 'scurry')
    BEN.face(125.0, -1.3, 0.2)
    DIG.face(125.2, -1.3, 0.2)
    X(BEN, 125.1, 'scared', 0.9)
    EMB.place(124.6, DE - 4.2, 0.1, y=0.0, yaw=1.57)
    EMB.walk(124.6, 127.4, (DE - 2.3, 0.1), 'sneak')
    EMB.arms(124.6, 'push', 0.2).set(124.6, 0.01, acc=('openL', 'openR'))
    X(EMB, 125.0, 'sneaky', 1.0)
    s.shot(124.0, 'fixed', pos=(DE - 1.9, 1.35, 3.1), look=(DE - 1.9, 0.9, -0.2), fov=60)
    s.shot(125.6, 'close', ['ember'], ang=-20)
    # the glint on the goggles - Benny SEES them
    s.shot(126.6, 'close', ['digby'], ang=10, dy=0.12)
    s.sfx(126.8, 'sparkle', 1.0)
    X(BEN, 127.6, 'shock', 1.0)
    s.shot(127.4, 'close', ['benny'], ang=-15)
    BEN.arms(128.2, ((1.15, 1.05), (2.4, 1.0)), 0.15)
    s.sfx(128.5, 'zip', 0.8)
    DIG.set(128.55, 0.01, acc=('goggles_on',))
    s.sfx(128.6, 'magic', 0.7)
    X(DIG, 128.7, 'love', 0.8, snd='ooh', eyes_big=1.15)
    BEN.arms(128.8, ((1.15, 1.05), (0.45, 0.0)), 0.2)
    s.shot(128.4, 'close', ['digby'], ang=-10)
    DIG.face(129.4, -1.57, 0.2)
    X(DIG, 129.5, 'shock', 0.9)
    X(DIG, 130.0, 'determined', 1.0)
    s.shot(129.4, 'medium', ['digby', 'ember'], ang=10)
    # digs the floor away under the fox -> shot out into the meadow
    sink(130.2, 0.15)
    s.sfx(130.2, 'dig', 1.0)
    holes.append((130.25, 130.4, DE - 2.3, 0.1, 0.5))
    EMB.drive(130.25, 130.4, lambda t: dict(y=-1.6 * (t - 130.25) / 0.15))
    X(EMB, 130.25, 'scared', 0.9)
    s.shot(130.2, 'full', ['ember'], ang=0)

    # ================================================================ G: the meadow (130.4 - 158)
    EMB.place(130.4, MEAD[0] - 0.7, 0.6, y=-1.2, yaw=0.9)
    EMB.set(130.4, 0.01, acc=())
    holes.append((130.4, 158.0, MEAD[0] - 0.7, 0.6, 0.45))

    def fox_fly(t):
        u = (t - 130.4) / 1.5
        return dict(x=MEAD[0] - 0.7 + (POND[0] - MEAD[0] + 0.7) * u, z=0.6 + (POND[1] - 0.6) * u, y=-1.2 * (1 - u) + 3.2 * 4 * u * (1 - u) + 0.05 * u,
                    roll=2 * math.pi * u, lean=0.0)
    EMB.drive(130.4, 131.9, fox_fly)
    sprays.append((130.4, MEAD[0] - 0.7, 0.6, 1.4, 0.2))
    s.sfx(130.45, 'dirtburst', 1.0)
    s.sfx(130.5, 'whoosh_up', 0.8)
    s.sfx(130.6, 'eek', 0.6)
    s.shot(130.4, 'fixed', pos=(MEAD[0] + 1.3, 1.8, 6.6), look=(MEAD[0] + 1.3, 1.6, -0.4), fov=56)
    fox_splash = 131.9
    s.sfx(131.9, 'sploosh', 1.0)
    EMB.hide(131.9, 132.9)
    SHORE = (POND[0] - 2.0, POND[1] + 0.9)
    EMB.place(132.9, SHORE[0] + 0.3, SHORE[1] - 0.2, y=0.0, yaw=-0.9)
    EMB.set(132.9, 0.01, roll=0.0, lean=0.5)
    EMB.walk(132.9, 133.5, SHORE, 'walk', face=False)
    EMB.set(133.4, 0.3, lean=0.0)
    s.sfx(133.0, 'splash', 0.5)
    X(EMB, 133.0, 'sad', 0.6, flap=-1.0)
    s.shot(132.2, 'fixed', pos=(POND[0] - 0.6, 1.3, POND[1] + 3.6), look=(POND[0] - 0.9, 0.6, POND[1]), fov=52)
    s.shot(133.4, 'close', ['ember'], ang=0)
    s.sfx(133.8, 'achoo', 0.9)
    EMB.set(133.8, 0.2, head_nod=0.4).set(134.1, 0.2, head_nod=0.0)
    # Benny + Digby pop up into the sunshine; Digby SEES the world
    pop_up(135.0, MEAD[0] - 0.7, 0.6, full=True, big=0.6, hole=False, rise=0.5)
    BEN.place(135.4, MEAD[0] - 1.25, 0.95, y=-1.2, yaw=0.3)
    BEN.rise(135.4, 135.9, 0.0)
    BEN.set(135.4, 0.01, acc=('cakeL',))
    s.sfx(135.5, 'boing', 0.5)
    s.shot(135.0, 'full', ['digby', 'benny'], ang=10, zoom=1.15)
    DIG.walk(136.4, 137.4, (MEAD[0] - 0.1, 1.2), 'stroll')
    X(DIG, 137.0, 'love', 0.8, snd='ooh', eyes_big=1.2)
    DIG.osc_add(137.6, 140.6, 'yaw', 1.0, 3.0)
    DIG.arms(137.6, 'cheer', 0.3)
    s.sfx(137.8, 'sparkle', 0.8)
    s.sfx(139.2, 'tada', 0.6)
    s.shot(136.6, 'close', ['digby'], ang=0)
    s.shot(138.6, 'full', ['digby'], ang=-25, zoom=1.3)
    X(BEN, 139.4, 'laugh', 0.9).laugh(139.4, 141.0)
    s.shot(139.8, 'medium', ['benny', 'digby'], ang=5)
    DIG.arms(141.0, 'down')
    DIG.face(141.0, -0.8, 0.3)
    # Benny remembers his home full of holes
    BEN.laugh(141.0, 141.01)
    X(BEN, 141.6, 'sad', 0.8, flap=-1.0)
    s.bubble(142.0, 145.2, 'benny', 'home')
    s.sfx(142.1, 'ding', 0.4)
    s.shot(141.6, 'medium', ['benny'], ang=-10)
    X(DIG, 145.6, 'sad', 0.8)
    DIG.set(145.6, 0.4, head_nod=0.3)
    s.shot(145.6, 'close', ['digby'], ang=10)
    DIG.set(147.0, 0.3, head_nod=0.0)
    X(DIG, 147.0, 'determined', 0.8)
    DIG.arms(147.4, ((0.35, 0.0), (1.3, 1.0)), 0.2).set(147.4, 0.01, acc=('goggles_on', 'thumbR'))
    s.sfx(147.5, 'ding', 0.6)
    s.shot(147.0, 'medium', ['digby', 'benny'], ang=-15)
    X(BEN, 148.4, 'happy', 0.7, flap=1.0)
    DIG.set(149.0, 0.01, acc=('goggles_on',)).arms(149.0, 'push', 0.2)
    DIG.walk(149.2, 149.8, (MEAD[0] - 0.7, 0.6), 'scurry')
    sink(149.9, 0.4)
    s.sfx(150.0, 'dig', 0.9)
    DIG.hide(150.3, 158.0)
    sprays.append((149.9, MEAD[0] - 0.7, 0.6, 0.7, 0.1))
    s.shot(149.2, 'full', ['digby', 'benny'], ang=10)
    BEN.walk(150.6, 151.4, (MEAD[0] - 0.75, 0.62), 'hop')
    BEN.rise(151.5, 151.9, -1.6)
    BEN.hide(151.9, 158.0)
    s.sfx(151.5, 'whoosh_down', 0.5)
    # the wet fox watches from the pond ... and smells the cake
    EMB.set(151.4, 0.01, flap=0.0)
    EMB.shake(151.6, 152.6, 0.07, 30)
    s.sfx(151.7, 'splash', 0.4)
    drops_fox = 151.7
    s.sfx(153.6, 'sniff', 0.7)
    X(EMB, 153.8, 'love', 0.7)
    EMB.walk(155.0, 157.6, (MEAD[0] - 0.95, 0.85), 'sneak')
    s.shot(151.6, 'full', ['ember'], ang=10, zoom=1.2)
    s.shot(153.8, 'close', ['ember'], ang=-20)
    s.fade(157.6, 0.8)
    s.caption(158.4, 160.6, 'Back home...')
    EMB.hide(157.9, 171.0)

    # ================================================================ H: home again - Digby fixes everything (158 - 247)
    BEN.place(158.0, 0.9, 1.2, y=0.0, yaw=-0.3)
    BEN.set(158.0, 0.01, acc=('cakeL',), lean=0.0, sit=0.0)
    DIG.place(158.0, -1.3, 0.5, y=0.0, yaw=1.57)
    BEN.hide(158.0, 158.01)
    DIG.hide(158.0, 158.01)
    fill_t = [(158.6, CH), (159.6, H_BED), (160.6, H_POT), (161.6, (TB[0] - 0.35, TB[1] + 0.75)), (162.4, WHACK[0]), (163.1, WHACK[1]),
              (163.8, WHACK[2])]
    s.shot(158.0, 'fixed', pos=(0.3, 2.6, 4.6), look=(0.3, 0.4, -1.2), fov=58)
    DIG.walk(158.2, 164.4, (WHACK[2][0] + 0.2, WHACK[2][1] + 0.4), 'scurry')
    DIG.arms(158.2, 'push', 0.2).osc_add(158.2, 164.4, 'roll', 0.08, 22.0)
    for (tf, _) in fill_t:
        s.sfx(tf, 'dig', 0.5)
        s.sfx(tf + 0.3, 'pop', 0.4)
    X(BEN, 159.2, 'shock', 0.6, snd='ooh')
    s.shot(160.2, 'medium', ['digby'], ang=20)
    s.shot(161.8, 'close', ['benny'], ang=-10)
    X(BEN, 162.0, 'love', 0.6)
    s.shot(163.0, 'full', ['digby', 'benny'], ang=0)
    # a skylight + a slide
    DIG.walk(164.6, 165.6, (-2.0, -1.6), 'scurry')
    DIG.hide(165.9, 169.4)
    sink(165.6, 0.3)
    s.sfx(166.2, 'rumble', 0.6)
    s.sfx(167.0, 'dig', 0.8)
    s.sfx(167.8, 'magic', 0.8)
    sky_on = 167.8
    s.shot(165.6, 'fixed', pos=(0.4, 1.1, 2.4), look=(-2.4, 2.4, -2.4), fov=56)
    X(BEN, 168.2, 'love', 0.8, snd='ooh')
    s.shot(168.2, 'close', ['benny'], ang=-25)
    SL = [p_ - np.array([0, 0.3, 0]) for p_ in SLIDE_PTS]
    def slide_path(t0, dur, actor_y_off=0.32, spin=True):
        def f(t):
            u = (t - t0) / dur
            u = u * u * (3 - 2 * u)
            seg = min(3, int(u * 4))
            v = u * 4 - seg
            p = SL[seg] * (1 - v) + SL[seg + 1] * v
            return dict(x=p[0], y=p[1] + 0.02, z=p[2], yaw=(0.8 + 4 * math.pi * u) if spin else 0.6, sit=1.0, lean=-0.3)
        return f
    DIG.drive(169.4, 171.2, slide_path(169.4, 1.8))
    s.sfx(169.4, 'whee', 0.9)
    DIG.place(171.2, -1.1, 0.35, y=0.0, yaw=0.3)
    DIG.set(171.2, 0.01, sit=0.0, lean=0.0)
    s.sfx(171.2, 'thump', 0.5)
    X(DIG, 171.4, 'proud', 0.8)
    DIG.set(171.6, 0.4, lean=0.4, head_nod=0.3).set(172.3, 0.4, lean=0.0, head_nod=0.0)
    s.shot(169.4, 'fixed', pos=(0.9, 1.6, 3.4), look=(-2.0, 1.5, -1.0), fov=56)
    X(BEN, 172.0, 'laugh', 0.8).laugh(172.0, 173.4)
    BEN.arms(172.0, 'cheer', 0.2).arms(173.4, ((1.15, 1.05), (0.45, 0.0)), 0.2)
    s.shot(171.6, 'full', ['digby', 'benny'], ang=10)
    # Benny's turn: down the slide right into his armchair
    BEN.hide(174.0, 174.4)
    BEN.drive(174.4, 176.6, slide_path(174.4, 2.2))
    BEN.set(174.4, 0.01, acc=())
    s.sfx(174.4, 'whee', 1.0)
    s.sfx(174.5, 'squeak', 0.6)
    X(BEN, 174.4, 'grin', 0.0)
    BEN.set(174.4, 0.01, flap=1.0)
    s.shot(174.0, 'fixed', pos=(1.0, 1.7, 3.6), look=(-1.9, 1.5, -1.0), fov=58)
    BEN.place(176.6, -1.4, 0.2, y=0.0, yaw=1.0)
    BEN.set(176.6, 0.01, sit=0.0, lean=0.0, flap=0.0)
    BEN.jump(176.6, 177.3, (CH[0], CH[1] + 0.05), 0.6, y1=0.32)
    BEN.face(177.2, 0.0, 0.2)
    BEN.set(177.3, 0.15, sit=1.0)
    s.sfx(176.7, 'boing', 0.5)
    s.sfx(177.3, 'boing', 0.7)
    BEN.squash(177.3, 0.8, 0.3)
    X(BEN, 177.4, 'happy', 0.7)
    s.shot(176.6, 'medium', ['benny'], ang=-10)
    # tea at last... but someone peeks in through the skylight
    DIG.walk(177.0, 177.8, (TB[0] - 0.3, TB[1] + 0.6), 'scurry')
    DIG.face(177.8, -1.4, 0.2)
    DIG.arms(177.9, ((0.35, 0.0), (1.4, 1.1)), 0.2)
    BEN.arms(178.4, ((0.45, 0.2), (1.25, 1.0)), 0.25)
    BEN.set(178.5, 0.01, acc=('cupR',))
    s.sfx(178.5, 'clink', 0.5)
    s.shot(177.6, 'full', ['benny', 'digby'], ang=20)
    BEN.set(179.4, 0.3, mouth=0.3)
    s.sfx(179.8, 'sniff', 0.8)
    EMB.place(179.6, SKY_C[0], SKY_C[1], y=2.45, yaw=0.5)
    EMB.hide(171.0, 179.6)
    EMB.set(179.6, 0.01, hang=0.0, roll=math.pi, lean=0.0, acc=())
    X(EMB, 179.9, 'love', 0.6)
    BEN.look(180.1, (-0.6, 0.8)).set(180.1, 0.2, mouth=0.0)
    X(BEN, 180.2, 'shock', 0.6)
    s.shot(179.8, 'fixed', pos=(-0.4, 1.3, 1.0), look=(-2.4, 2.5, -2.4), fov=50)
    s.shot(181.0, 'close', ['benny'], ang=0)
    # share the cake
    X(BEN, 182.0, 'happy', 0.8)
    BEN.arms(182.2, ((2.4, 0.6), (1.25, 1.0)), 0.3).set(182.2, 0.01, acc=('cupR', 'cakeL'))
    s.sfx(182.3, 'ding', 0.5)
    s.shot(182.0, 'medium', ['benny'], ang=20)
    EMB.place(183.4, SKY_C[0], SKY_C[1], y=2.9, yaw=0.6)
    EMB.set(183.4, 0.01, roll=0.0)
    EMB.drive(183.4, 185.4, slide_path(183.4, 2.0))
    s.sfx(183.4, 'whee', 0.9)
    s.shot(183.4, 'fixed', pos=(1.0, 1.7, 3.6), look=(-1.9, 1.5, -1.0), fov=58)
    EMB.place(185.4, -0.85, 0.3, y=0.0, yaw=0.9)
    EMB.set(185.4, 0.01, sit=0.0, lean=0.0)
    s.sfx(185.4, 'thump', 0.4)
    EMB.arms(185.8, 'offer', 0.2)
    BEN.arms(185.8, ((1.3, 1.1), (1.25, 1.0)), 0.3)
    BEN.set(186.4, 0.01, acc=('cupR',))
    EMB.set(186.4, 0.01, acc=())
    cake_given = 186.4
    s.sfx(186.4, 'pop', 0.5)
    X(EMB, 186.6, 'love', 0.8)
    EMB.set(187.0, 0.2, mouth=0.6).set(187.3, 0.2, mouth=0.0).set(187.6, 0.2, mouth=0.6).set(187.9, 0.2, mouth=0.0)
    s.sfx(187.0, 'munch', 0.7)
    s.shot(185.6, 'medium', ['ember', 'benny'], ang=-20)
    s.shot(187.6, 'close', ['ember'], ang=-30)
    # FINALLY the tea ... POP - Digby with his own cup - clink!
    BEN.arms(189.0, ((0.45, 0.2), (1.2, 1.0)), 0.3)
    BEN.set(189.6, 0.3, mouth=0.25, head_nod=0.12)
    s.sfx(189.8, 'sip', 0.9)
    X(BEN, 190.4, 'relieved', 0.8)
    BEN.set(190.4, 0.3, mouth=0.0, head_nod=0.0)
    s.shot(189.0, 'close', ['benny'], ang=10)
    DIG.hide(191.0, 191.6)
    pop_up(191.6, CH[0] + 0.85, CH[1] + 0.55, full=True, big=0.6, hole=False, rise=0.35)
    DIG.face(191.6, -0.9, 0.01)
    digby_cup = 191.6
    X(BEN, 191.9, 'shock', 0.9)
    s.shot(191.6, 'fixed', pos=(0.7, 1.4, 2.4), look=(0.4, 1.0, -0.4), fov=52)
    X(DIG, 192.4, 'grin', 0.7)
    BEN.arms(193.0, ((0.45, 0.2), (1.4, 1.2)), 0.2)
    DIG.arms(193.0, ((0.35, 0.0), (1.5, 1.2)), 0.2)
    s.sfx(193.3, 'clink', 1.0)
    X(BEN, 193.6, 'laugh', 0.8).laugh(193.6, 195.4)
    X(DIG, 193.7, 'laugh', 0.8).laugh(193.7, 195.4)
    X(EMB, 193.8, 'laugh', 0.5).laugh(193.8, 195.4)
    s.shot(193.0, 'fixed', pos=(0.5, 1.45, 2.1), look=(0.35, 1.15, -0.4), fov=50)
    s.shot(194.6, 'full', ['ember', 'benny', 'digby'], ang=0)

    # ================================================================ I: the slide party (fits the story) (196 - 236)
    TP = 196.0
    BEN.set(TP, 0.01, acc=()).set(TP, 0.3, sit=0.0, y=0.0)
    BEN.place(TP + 0.3, 0.6, 0.9, y=0.0, yaw=0.0)
    DIG.place(TP, 1.4, 0.5, y=0.0, yaw=-0.3)
    EMB.place(TP, -0.6, 0.9, y=0.0, yaw=0.3)
    s.sfx(TP, 'tada', 0.7)
    s.subscribe(TP + 2.0)
    order = [(EMB, 0.0), (BEN, 4.0), (DIG, 8.0), (EMB, 12.0), (BEN, 16.0), (DIG, 20.0), (EMB, 24.0), (BEN, 28.0)]
    land = {'ember': (-1.1, 0.6), 'benny': (-0.1, 0.8), 'digby': (0.8, 0.5)}
    for a_, dt in order:
        t0 = TP + 1.0 + dt
        a_.hide(t0, t0 + 0.4)
        a_.drive(t0 + 0.4, t0 + 2.2, slide_path(t0 + 0.4, 1.8, spin=(dt % 8 == 0)))
        s.sfx(t0 + 0.4, 'whee', 0.7)
        lx, lz = land[a_.name]
        a_.place(t0 + 2.2, lx, lz, y=0.0, yaw=0.0)
        a_.set(t0 + 2.2, 0.01, sit=0.0, lean=0.0)
        a_.jump(t0 + 2.2, t0 + 2.7, None, 0.3)
        s.sfx(t0 + 2.25, 'boing', 0.5)
        X(a_, t0 + 2.3, 'laugh', 0.5)
        a_.arms(t0 + 2.3, 'cheer', 0.2).arms(t0 + 3.4, 'down', 0.3)
    for a_ in (BEN, DIG, EMB):
        a_.osc_add(TP + 1.0, TP + 32.0, 'head_roll', 0.08, 4.0)
    dshots = [('fixed', dict(pos=(1.0, 1.7, 3.6), look=(-1.6, 1.4, -0.8), fov=60)), ('fixed', dict(pos=(1.0, 1.7, 3.6), look=(-0.6, 0.9, 0.2), fov=62)),
              ('fixed', dict(pos=(-0.2, 1.2, 2.6), look=(-1.9, 1.4, -0.8), fov=52)), ('close', dict(on=['benny'], ang=-10)),
              ('fixed', dict(pos=(-0.2, 1.6, 3.8), look=(-0.4, 0.9, 0.2), fov=62)), ('fixed', dict(pos=(0.6, 1.6, 2.6), look=(-2.0, 1.6, -1.2), fov=58)),
              ('fixed', dict(pos=(1.0, 1.7, 3.6), look=(-1.6, 1.4, -0.8), fov=60)), ('close', dict(on=['ember'], ang=-15))]
    for k, (kind, kw) in enumerate(dshots):
        on = kw.pop('on', [])
        s.shot(TP + k * 4.0, kind, on, **kw)
    # last gag: all three come down together in a pile
    TL = TP + 33.0
    for a_, off in ((BEN, 0.0), (EMB, 0.25), (DIG, 0.5)):
        a_.hide(TL - 0.5, TL + off)
        a_.drive(TL + off, TL + off + 1.6, slide_path(TL + off, 1.6, spin=False))
        a_.place(TL + off + 1.6, -1.1 + off * 1.6, 0.4 + off * 0.4, y=0.0, yaw=0.0)
        a_.set(TL + off + 1.6, 0.01, sit=1.0, lean=0.0)
    s.sfx(TL, 'whee', 1.0)
    s.sfx(TL + 1.7, 'thump', 0.7)
    s.sfx(TL + 1.9, 'thump', 0.6)
    s.sfx(TL + 2.1, 'boing', 0.7)
    s.shot(TL - 0.5, 'fixed', pos=(1.0, 1.7, 3.6), look=(-1.6, 1.3, -0.8), fov=60)
    for a_ in (BEN, DIG, EMB):
        X(a_, TL + 2.3, 'laugh', 0.6).laugh(TL + 2.3, TL + 4.2)
    s.shot(TL + 2.2, 'full', ['ember', 'benny', 'digby'], ang=0, zoom=1.1)
    TE = TL + 4.6
    for a_ in (BEN, DIG, EMB):
        a_.arms(TE, 'wave')
    s.end_card(TE + 0.3, TE + 6.0, 'The End', 'Helping is the best way to make friends!')
    s.subscribe_full(TE + 6.0, 'benny')
    s.duration = TE + 9.0

    # ---------------------------------------------------------------- dynamic props
    def chair_now(t):
        if t < 0.9:
            return (CH[0], 0.0, CH[1]), 0.0
        if t < 2.1:
            return (CH[0], 0.12 * (t - 0.9) / 1.2, CH[1]), 0.06 * math.sin(t * 30)
        if t < chair_fly[1]:
            u = (t - 2.1) / 0.8
            return (CH[0] + 0.5 * u, 1.2 * 4 * u * (1 - u), CH[1] - 1.1 * u), -math.pi * u
        if t < chair_upright:
            return (CH[0] + 0.5, 0.0, CH[1] - 1.1), -math.pi
        if t < chair_slide[0]:
            return (CH[0] + 0.5, 0.0, CH[1] - 1.1), 0.0
        if t < chair_slide[1]:
            u = (t - chair_slide[0]) / (chair_slide[1] - chair_slide[0])
            return (CH[0] + 0.5 * (1 - u), 0.0, CH[1] - 1.1 * (1 - u)), 0.0
        return (CH[0], 0.0, CH[1]), 0.0

    def table_now(t):
        if t < table_flip:
            sh = 0.03 * math.sin(t * 40) if table_bump <= t < table_bump + 0.4 else 0.0
            return TB, sh, False
        return TB, 0.0, True

    def dyn(t):
        prims, cast = [], []
        room = t < 65.0 or t >= 158.0
        if room:
            # armchair (on the mound, flying, upside down, pushed back)
            c, tilt = chair_now(t)
            prims += B.armchair(c[0], c[2], 0.0, tilt=tilt, y=c[1])
            cast.append(((c[0], 0.4 + c[1], c[2]), 0.5))
            if 0.9 <= t < 2.2:
                prims += B.mound(CH[0], CH[1], 0.25 * min(1.0, (t - 0.9) / 1.2), 0.7)
            # table + teapot + cake
            tbp, sh, flipped = table_now(t)
            if t >= 158.0:
                flipped = False
            if not flipped:
                prims += B.table(tbp[0] + sh, tbp[1])
                prims += B.teapot(tbp[0] - 0.15 + sh, 0.67, tbp[1] - 0.05)
                if t < 61.45 or 174.4 <= t < 182.2:
                    prims += B.carrot_cake(tbp[0] + 0.2 + sh, 0.67, tbp[1] + 0.05)
            else:
                u = min(1.0, (t - table_flip) / 0.6)
                prims += [Cap((TB[0] + 0.6 * u, 0.0 + 0.5 * u, TB[1] - 0.3 * u), (TB[0] + 0.6 * u + 0.55 * u, 0.6 - 0.45 * u + 0.5 * u * (1 - u), TB[1] - 0.3 * u), 0.08, B.WOOD_D, 0.1)]
                prims += [Ell((TB[0] + 1.0 * u, 0.6 * (1 - u) + 1.0 * 4 * u * (1 - u) + 0.05 * u, TB[1] - 0.5 * u), rot_z(1.4 * u) @ np.diag([0.5, 0.05, 0.5]), (196, 150, 100), 0.25)]
                prims += B.teapot(TB[0] - 0.6 * u, max(0.0, 0.67 + 1.2 * 4 * u * (1 - u) - 0.67 * u), TB[1] + 0.3 * u)
                if t < 61.45:
                    v = min(1.0, (t - table_flip) / 0.85)
                    prims += B.carrot_cake(TB[0] + 0.2 - 0.4 * v, 0.67 + 1.6 * 4 * v * (1 - v) * 0.6, TB[1] + 0.05 + 1.0 * v)
            # bed (jumps), pillow (flies, carried, stuffed)
            lift = 0.0
            tl = 0.0
            if bed_jump <= t < bed_jump + 0.6 and t < 158:
                u = (t - bed_jump) / 0.6
                lift = 0.6 * 4 * u * (1 - u)
                tl = 0.25 * math.sin(math.pi * u)
            prims += B.bed(BD[0], BD[1], yaw=-0.5, lift=lift, tilt=tl)
            if t < pillow_fly[0] or t >= 158:
                prims += B.pillow(PIL0, rot_y(-0.5))
            elif t < pillow_fly[1]:
                u = (t - pillow_fly[0]) / (pillow_fly[1] - pillow_fly[0])
                p0 = PIL0
                p1 = np.array([1.4, 0.1, 0.0])
                prims += B.pillow(p0 + (p1 - p0) * u + np.array([0, 1.6 * 4 * u * (1 - u), 0]), rot_z(6 * u))
            elif t < pillow_carry[0]:
                prims += B.pillow(np.array([1.4, 0.1, 0.0]))
            elif t < pillow_carry[1]:
                q = BEN.pose(t)
                prims += B.pillow(np.array([q['x'] + math.sin(q['yaw']) * 0.45, q['y'] + 0.7, q['z'] + math.cos(q['yaw']) * 0.45]))
            else:
                prims += B.pillow(np.array([H_BED[0], 0.07, H_BED[1]]))
            # bathtub water + duck
            wl = 1.0
            if drain[0] <= t < 158:
                wl = max(0.0, 1 - (t - drain[0]) / (drain[1] - drain[0]))
            prims += B.bathtub(TU[0], TU[1], wl)
            if t < drain[0] + 1.1 or t >= 158:
                dk = 0.0 if t < drain[0] or t >= 158 else (t - drain[0]) / 1.1
                prims += B.duck((TU[0] + 0.25 * math.cos(dk * 9) * dk, 0.53 - 0.45 * dk * dk, TU[1] + 0.15 * math.sin(dk * 9) * dk))
            # stove + soup pot
            prims += B.stove(ST[0], ST[1], pot=(t < pot_fall or t >= 158))
            if pot_fall <= t < pot_fall + 0.5 and t < 158:
                u = (t - pot_fall) / 0.5
                prims += B.pot_item((ST[0] - 0.05 + (H_POT[0] - ST[0]) * u, 0.84 * (1 - u * u) - 0.3 * u, ST[1] + (H_POT[1] - ST[1]) * u))
            # cupboard frying pan hook (until Benny takes it) / dropped pan
            if t < 32.6:
                prims += [Cap((CB[0] + 0.45, 1.2, CB[1] + 0.35), (CB[0] + 0.45, 0.95, CB[1] + 0.35), 0.022, (80, 60, 50), 0.3),
                          Ell((CB[0] + 0.45, 0.75, CB[1] + 0.38), rot_x(1.57) @ np.diag([0.17, 0.17, 0.03]), (60, 60, 66), 0.7)]
            elif 42.5 <= t < 158:
                prims += [Ell((pos4[0] + 0.5, 0.03, pos4[1] + 0.3), np.diag([0.17, 0.02, 0.17]), (60, 60, 66), 0.7),
                          Cap((pos4[0] + 0.5, 0.03, pos4[1] + 0.3), (pos4[0] + 0.85, 0.03, pos4[1] + 0.45), 0.022, (80, 60, 50), 0.3)]
            # the tunnel hole in the back wall
            if wall_hole <= t < 158:
                prims += [Ell(WH, np.diag([0.6, 0.55, 0.2]), (22, 14, 10), 0.0)]
            # steam from the tea
            if t < 0.9 or 176.6 <= t < 190.0:
                q = BEN.pose(t)
                if 'cupR' in q['acc']:
                    for k in range(3):
                        ph = (t * 0.7 + k / 3) % 1.0
                        prims.append(Ell((q['x'] + 0.3 + 0.04 * math.sin(ph * 6 + k), q['y'] + 1.0 + 0.35 * ph, q['z'] + 0.45), np.eye(3) * (0.012 + 0.02 * ph),
                                         (250, 250, 250), 0.0))
            # the cup flying up and landing on Benny's head
            if cup_fly[0] <= t < cup_fly[1]:
                u = (t - cup_fly[0]) / (cup_fly[1] - cup_fly[0])
                q = BEN.pose(t)
                p = np.array([CH[0] + 0.3, 1.0 + 2.2 * u - 1.0 * u * u, CH[1] + 0.3]) * (1 - u) + np.array([q['x'], q['y'] + 1.55, q['z']]) * u
                prims += [Cap(p, p + rot_z(8 * u) @ np.array([0, 0.09, 0]), 0.05, (250, 250, 246), 0.6)]
            q = BEN.pose(t)
            if 'cuphead' in q['acc']:
                hp = np.array([q['x'], q['y'] + 1.45, q['z'] + 0.02])
                prims += [Cap(hp, hp + np.array([0, 0.1, 0]), 0.055, (250, 250, 246), 0.6),
                          Cap(hp + np.array([0.055, 0.05, 0]), hp + np.array([0.08, 0.02, 0]), 0.012, (250, 250, 246), 0.5)]
                prims += W.droplets(t, 2.95, (q['x'], q['y'] + 1.2, q['z'] + 0.2), col=(170, 110, 60))
            # dirt raining from the ceiling
            if ceiling_rain[0] <= t < ceiling_rain[1]:
                for k in range(12):
                    ph = ((t - ceiling_rain[0]) * 0.9 + k * 0.083) % 1.0
                    prims.append(Ell((-2.0 + k * 0.4, 3.2 - 3.0 * ph, -2.6 + (k % 3) * 0.6), np.eye(3) * 0.05, B.DIRT_L, 0.05))
            # skylight sunbeam sparkles (rebuilt home)
            if t >= sky_on:
                prims += skylight_slide(max(0.05, min(1.0, (t - sky_on) / 0.6)))
                if t < sky_on + 1.2:
                    prims += B.dirt_spray(t, sky_on, SKY_C[0], SKY_C[1], 0.8, 1.2, n=10, y0=3.2)
        # holes
        for (a, b_, x, z, r) in holes:
            if a <= t < b_:
                prims += B.hole(x, z, r)
        # filled holes in the rebuilt home (smoothed patches appear one by one)
        if t >= 158.0:
            for (tf, (hx, hz)) in fill_t:
                if t < tf:
                    prims += B.hole(hx, hz, 0.4)
                elif t < tf + 0.5:
                    prims += B.mound(hx, hz, 0.15 * (1 - (t - tf) / 0.5), 0.45)
        # dirt sprays (mole bursting out)
        for (t0, x, z, big, y0) in sprays:
            prims += B.dirt_spray(t, t0, x, z, big, 1.2, n=12, y0=y0)
        # digging spray behind Digby
        for (a, b_) in dig_spray:
            if a <= t < b_:
                q = DIG.pose(t)
                for k in range(5):
                    ph = (t * 2.5 + k / 5) % 1.0
                    prims.append(Ell((q['x'] - 0.5 - 1.0 * ph, 0.5 + 0.8 * ph - 1.2 * ph * ph, q['z'] + 0.15 * math.sin(k * 3)), np.eye(3) * 0.06, B.DIRT_L, 0.05))
        # goggle glint
        for (tg, big) in goggle_glint:
            if tg <= t < tg + 0.5 and not DIG.hidden(t):
                u = (t - tg) / 0.5
                hp = DIG.head_pos(t)
                q = DIG.pose(t)
                c = np.array(hp) + np.array([math.sin(q['yaw']) * 0.24 + 0.1, 0.3, math.cos(q['yaw']) * 0.24])
                r = 0.05 + 0.1 * math.sin(math.pi * u) * big
                prims += [Cap(c - np.array([r, 0, 0]), c + np.array([r, 0, 0]), 0.012, (255, 255, 230), 0.0),
                          Cap(c - np.array([0, r, 0]), c + np.array([0, r, 0]), 0.012, (255, 255, 230), 0.0)]
        # meadow: splash + water drops of the fox
        if 131.0 <= t < 158.0:
            prims += W.splash(t, fox_splash, POND[0], POND[1], 1.3)
            q = EMB.pose(drops_fox)
            prims += W.droplets(t, drops_fox, (q['x'], 1.0, q['z']), col=(190, 220, 250))
            # butterflies
            for k in range(3):
                bx = MEAD[0] - 1.0 + 1.6 * math.sin(t * 0.6 + k * 2)
                bz = 2.2 + 0.8 * math.cos(t * 0.5 + k)
                by = 1.3 + 0.3 * math.sin(t * 2 + k)
                fl = 0.6 + 0.6 * abs(math.sin(t * 14 + k))
                col = ((250, 200, 60), (240, 120, 200), (120, 200, 250))[k]
                for s_ in (-1, 1):
                    prims.append(Ell((bx + s_ * 0.035, by, bz), rot_z(s_ * fl) @ np.diag([0.04, 0.006, 0.03]), col, 0.3))
        # Digby's teacup at the end (balanced on his snout)
        if digby_cup <= t < TP:
            hp = DIG.head_pos(t)
            q = DIG.pose(t)
            c = np.array([hp[0] + math.sin(q['yaw']) * 0.48, hp[1] + 0.0, hp[2] + math.cos(q['yaw']) * 0.48])
            prims += [Cap(c, c + np.array([0, 0.09, 0]), 0.05, (250, 250, 246), 0.6),
                      Ell(c + np.array([0, 0.088, 0]), np.diag([0.045, 0.006, 0.045]), (150, 90, 50), 0.7)]
        return prims, cast
    s.dyn(dyn)
    # nose-to-nose shot: perpendicular to the line Benny-Digby, on the side towards the front of the room
    qb, qd = BEN.pose(47.7), DIG.pose(47.7)
    m_ = np.array([(qb['x'] + qd['x']) / 2, (qb['z'] + qd['z']) / 2])
    d_ = np.array([qb['x'] - qd['x'], qb['z'] - qd['z']])
    p_ = np.array([-d_[1], d_[0]]) / max(1e-6, np.linalg.norm(d_))
    if p_[1] < 0:
        p_ = -p_
    s.shot(nose_shot, 'fixed', pos=(m_[0] + p_[0] * 2.4, 1.05, m_[1] + p_[1] * 2.4), look=(m_[0], 0.85, m_[1]), fov=50)
    # tunnel shots: always a 3/4 view from the open (+z) side, towards the face of the first actor
    for i, (ts, kind, on, kw) in enumerate(s.shots):
        if any(a_ <= ts < b_ for (a_, b_) in s.cam_face_off) and kind in ('close', 'medium', 'full') and on:
            yw = s.actors[on[0]].pose(ts + 0.3)['yaw']
            kw = dict(kw)
            kw['ang'] = 38.0 if math.sin(yw) > 0 else -38.0
            s.shots[i] = (ts, kind, on, kw)

    # ---------------------------------------------------------------- music: one phase per story part (oboe + 'dig' palette)
    for (tm, mood, kw) in [(0.0, 'burrow', dict(lib=False)),
                           (16.0, 'silly', dict(lead='oboe', drums='dig', lib=False)),
                           (28.3, 'peekaboo', dict(lead='oboe', drums='dig', lib=False)),
                           (46.0, 'sneaky', dict(lead='oboe', drums='dig', lib=False)),
                           (65.0, 'cave', dict(lead='oboe', lib=False)),
                           (77.4, 'happy', dict(lead='oboe', drums='dig', key=2, lib=False)),
                           (96.0, 'sneaky', dict(lead='bassoon', drums='sneak', lib=False)),
                           (106.2, 'chase', dict(lead='oboe', drums='dig', lib=False)),
                           (124.0, 'tension', dict(lead='oboe', lib=False)),
                           (130.4, 'adventure', dict(lead='oboe', drums='dig', key=-2, lib='Treasure Hunt')),
                           (141.6, 'sad', dict(lead='oboe', lib=False)),
                           (147.0, 'heroic', dict(lead='oboe', drums='dig', lib=False)),
                           (158.0, 'burrow', dict(key=2, lib=False)),
                           (179.6, 'silly', dict(lead='oboe', lib=False)),
                           (189.0, 'dreamy', dict(lead='oboe', lib=False)),
                           (TP, 'party', dict(lead='oboe', drums='dig', lib='Pajama Party'))]:
        s.music(tm, mood, **kw)
    s.thumbnail(128.9, 'WHO DUG THIS?!', 'WATCH TILL THE END!')
    return s
