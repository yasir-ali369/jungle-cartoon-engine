"""EP026 - Who Stole the Glitter Ball?  (~8:32)   NEW YEAR PARTY TOWER KIT (no year written anywhere - owner's wish)

Cast: Monkey (main - turns detective), Baby Monkey (copies everything), Owl (detective partner, DJ), and the party in PAIRS,
each with its own action: Elephants (party horns), Pandas (noodle contest), Giraffes (balloons on the ceiling), Hippos
(belly-bump dance -> pool), Parrot (DJ), Zebra + Deer (dance club), Foxes (photo booth -> arcade), Bear (sleepy night
guard in the lobby), NEW Magpie on the roof (the 'thief').

Signature: the party LIFT ('liftding' ding-dong + doors) - every time it opens on a floor it catches somebody at the wrong
moment (running gag). New palette: clavi (funky clavinet) + disco drums (four-on-the-floor), mood 'discoparty'.

HOOK: a drone camera flies over the night jungle city to the glowing Celebration Tower and in through the party window.
Pair by pair: monkeys swing on the chandelier throwing confetti, elephants toot party horns, pandas slurp noodles, giraffes
stick balloons on the ceiling, hippos belly-bump, Parrot + Owl DJ, Zebra + Deer dance, Foxes pose in the photo booth.
Goal picture: the GOLDEN GLITTER BALL + the screen 'MIDNIGHT IN 11:50'. Lights out... lights on: the ball is GONE.
Monkey becomes a detective (hat + magnifier), sparkly bird prints lead to the lift.
LOBBY: Night guard Bear snores, Baby Monkey rings the desk bell. The prints go round and round the revolving door.
KITCHEN: the lift opens on the Pandas slurping one noodle. Beak-shaped bite in the giant cake; Baby Monkey falls in the cake;
  everybody suspects Owl's beak (it isn't hers).
POOL: the lift opens - a belly-flop wave soaks the team. A shiny black-and-blue feather floats in the pool; a second flop
  pushes it to Monkey.
ARCADE: the lift opens - ball-pit balls pour in. The foxes are suspected (the token machine is empty). Baby Monkey vanishes in
  the ball pit, Monkey dives after him - a hidden pile of shiny tokens + another feather. (mid SUBSCRIBE)
DANCE CLUB: the lift opens on Zebra + Deer doing the robot - the team has to dance too. A bird with the glitter ball flies
  over the dancers to the ROOF door - chase across the flashing floor (Monkey knee-slides on glitter).
ROOF: the Magpie's nest on the water tank, full of shiny things - and the ball. She is crying: the party poster has
  everybody's face but hers - nobody invited her. Monkey draws her face on the poster and gives her a party hat. She gives
  the ball back - 11:59! The whole party comes up, the giraffes + Magpie put the ball on the pole, COUNTDOWN 10..1 - pair by
  pair - HAPPY NEW YEAR, fireworks. Dance (<= 28 s) + SUBSCRIBE. Last laugh: Magpie 'borrows' Monkey's shiny magnifier.
Moral: Include everyone - nobody should be left out.
"""
import math
from engine import *
from engine.canvas import lerp, clamp
from engine.partyworld import tower_window

TA = 0.0            # outside: the drone flies to the tower
TB = 6.6            # ballroom (floor 4)
T_DARK = 33.6       # lights out
T_GONE = 34.6       # the ball is gone
TD = 60.0           # lobby (G)
TE = 116.0          # kitchen (1)
TF = 176.0          # pool (2)
TG = 238.0          # arcade + ball pit (3)
TH = 306.0          # dance club (5)
TI = 348.0          # roof
T_DRAW = TI + 27.0  # Monkey draws Magpie's face on the poster
T_BACK = TI + 33.0  # Magpie gives the ball back
T_HANG = TI + 64.0  # the ball goes on the pole
T_COUNT = TI + 68.0  # 10..1
T_NY = T_COUNT + 10.0  # HAPPY NEW YEAR
T_DANCE = T_NY + 19.0
TEND = T_DANCE + 28.0 + 12.6
END = TEND + 6.0 + 3.0

LX, LD = 11.0, 12.2      # the lift on every floor (team stands inside at D=LD, hidden by the doors when shut)


# ============================================================================= helpers
def F(a, t, m=None, e=None, b=None, emo=None, d=1.2, look=None):
    kw = {k: v for k, v in (('mouth', m), ('eyes', e), ('brows', b), ('look', look)) if v is not None}
    if kw:
        a.expr(t, **kw)
    if emo:
        a.emote(t, t + d, emo)


def S(s, t, on, size='medium', move=0.0, **kw):
    s.shot(t, on=on if isinstance(on, list) else [on], size=size, move=move, **kw)


def R(s, t, x0, x1, D, h0, h1, move=0.0):
    s.shot_rect(t, x0, x1, D, h0, h1, move=move)


def dip(s, t, d=0.8):
    s.fade(t - d / 2, d, 'dip')


def place(a, t, x, D, h=0.0):
    a.teleport(t, x, D)
    a.rise(t, t + 0.01, h, h)


def move(s, kind, t0, t1, pts, scale=1.0, var=0, stay=0.0, rot=None):
    P = [tuple(q) for q in pts]
    L = [0.0]
    for i in range(len(P) - 1):
        L.append(L[-1] + max(1e-6, math.dist(P[i], P[i + 1])))

    def f(t):
        u = clamp((t - t0) / max(1e-6, t1 - t0)) * L[-1]
        for i in range(len(P) - 1):
            if u <= L[i + 1] or i == len(P) - 2:
                k = clamp((u - L[i]) / (L[i + 1] - L[i]))
                return tuple(lerp(P[i][j], P[i + 1][j], k) for j in range(3))
    e = (t0, t1 + stay, kind, f, scale, var)
    s.props.append(e + ((rot,) if rot else ()))


def arc(s, kind, t0, t1, frm, to, height, scale=1.0, var=0, stay=0.0, spin=0.0):
    def f(t):
        u = clamp((t - t0) / max(1e-6, t1 - t0))
        return (lerp(frm[0], to[0], u), lerp(frm[1], to[1], u), lerp(frm[2], to[2], u) + height * 4 * u * (1 - u))
    rot = (lambda t: spin * 2 * math.pi * clamp((t - t0) / max(1e-6, t1 - t0))) if spin else None
    e = (t0, t1 + stay, kind, f, scale, var)
    s.props.append(e + ((rot,) if rot else ()))


def fly(a, t0, t1, frm, to, peak=1.5):
    """a bird flies in an arc (flapping)"""
    n = 8
    for k in range(n):
        u0, u1 = k / n, (k + 1) / n
        h0 = lerp(frm[2], to[2], u0) + peak * 4 * u0 * (1 - u0)
        h1 = lerp(frm[2], to[2], u1) + peak * 4 * u1 * (1 - u1)
        a.slide(t0 + (t1 - t0) * u0, t0 + (t1 - t0) * u1, (lerp(frm[0], to[0], u1), lerp(frm[1], to[1], u1)))
        a.rise(t0 + (t1 - t0) * u0, t0 + (t1 - t0) * u1, h0, h1)
    a.gesture(t0, t1, 'flap')
    a.no_shadow(t0, t1)


TEAM_OFF = (-0.75, 0.05, 0.75)


def lift_out(s, team, t, lx=LX, to=None):
    """team stands inside the lift; doors open at t (ding), they step out"""
    for (a, dx) in zip(team, TEAM_OFF):
        place(a, t - 0.6, lx + dx, LD)
    s.sfx(t, 'liftding', 0.8)
    if to:
        for i, (a, p) in enumerate(zip(team, to)):
            a.walk(t + 1.0 + 0.2 * i, t + 2.6 + 0.2 * i, p)


def lift_in(s, team, t, lx=LX):
    """team walks into the open lift (t .. t+1.6); doors close at t+2.4"""
    for i, (a, dx) in enumerate(zip(team, TEAM_OFF)):
        a.walk(t + 0.15 * i, t + 1.6, (lx + dx, LD))
        a.face(t + 1.7, 0.0)


def room(s, t0, theme, name, label, open_=(), seed=2600, **kw):
    loc = s.location(t0, name=name, sky='day', ground='mall', seed=seed, far_trees=False, fireflies=False)
    loc.open_water = True
    loc.add('room_wall', D=13.0, theme=theme, **kw)
    loc.add('lift', x=LX, D=LD, open=list(open_), label=label)
    return loc


# music: one phase per floor (crossfaded) - funky clavinet + disco drums palette
PHASES = [
    (0.0, 'discoparty', {}),                                                   # drone + party pairs
    (32.0, 'tension', dict(lead='clavi', drums='disco')),                      # lights out - the ball is gone
    (40.0, 'sneaky', dict(lead='clavi', drums='snaps', lib=False)),                       # detective Monkey, prints to the lift
    (60.0, 'sneaky', dict(lead='pizz', drums='disco', key=-2, lib=False)),                # lobby: sleeping guard
    (80.0, 'silly', dict(lead='clavi', drums='disco', lib='Banjo Doops')),                        # revolving door spin
    (116.0, 'funky', dict(lead='clavi', drums='disco')),                       # kitchen
    (150.0, 'silly', dict(lead='kazoo', drums='disco', lib=False)),                       # cake fall, suspect Owl
    (176.0, 'calypso', dict(lead='clavi', drums='disco')),                     # pool
    (214.0, 'tension', dict(lead='clavi', drums='snaps', key=3)),              # the feather
    (238.0, 'carnival', dict(lead='clavi', drums='disco')),                    # arcade
    (262.0, 'peekaboo', dict(lead='clavi', drums='disco', lib='Rainbow Road')),                    # ball pit (mid SUBSCRIBE)
    (306.0, 'dance', dict(lead='clavi', drums='disco', lib='Carousel Canoodle')),                       # dance club
    (326.0, 'chase', dict(lead='clavi', drums='disco', lib='Duty Calls')),                       # chase across the dance floor
    (TI, 'sneaky', dict(lead='clavi', drums='snaps', key=2, lib=False)),                 # the roof - the nest
    (TI + 14.0, 'sad', dict(lead='clavi')),                                    # nobody invited her
    (T_DRAW, 'dreamy', dict(lead='clavi', drums='disco')),                     # her face on the poster
    (T_BACK + 3.0, 'heroic', dict(lead='clavi', drums='disco', lib='Portcullis')),               # 11:59 - everybody up!
    (T_NY, 'victory', dict(lead='clavi', drums='disco', lib='Treasure Hunt')),                      # HAPPY NEW YEAR + photo
    (T_DANCE, 'discoparty', dict(key=2, lib=False)),                                      # dance
    (TEND - 12.0, 'silly', dict(lead='clavi', drums='disco', key=-3, lib=False)),         # magnifier gag + The End
]


# ============================================================================= A: outside - the drone
def part_a(s, C):
    t = TA
    loc = s.location(t, name='night jungle city - the celebration tower', sky='night', ground='city', seed=2601, fireflies=False)
    loc.add('skyline', D=62.0, night=True)
    tw = loc.add('party_tower', x=0.0, D=40.0, scale=1.0, party_floor=4)
    loc.add('fireworks', D=70.0, bursts=[(0.6, -22.0, 34.0, 0), (1.6, 18.0, 38.0, 2), (2.8, -10.0, 42.0, 4), (3.6, 24.0, 30.0, 1),
                                         (4.6, -26.0, 30.0, 3), (5.4, 12.0, 44.0, 0)])
    for a in C.values():
        a.hide(t, TB)
    s.title_banner(t + 0.4, t + 4.0, 'Who Stole the Glitter Ball?', icon='star')
    wx, wD, wh = tower_window(tw, 4)
    R(s, t, -34.0, 34.0, 40.0, -1.0, 48.0)
    R(s, t + 1.2, -14.0, 14.0, 40.0, 14.0, 36.0, move=2.2)
    R(s, t + 3.6, -6.4, 6.4, 39.4, 20.6, 28.6, move=2.2)
    for k in (0.6, 1.6, 2.8, 3.6, 4.6, 5.4):
        s.sfx(t + k, 'firework', 0.6)
    s.sfx(t + 0.3, 'whoosh', 0.6)
    s.sfx(t + 2.0, 'partyhorn', 0.3)
    s.sfx(t + 4.0, 'cheer', 0.4)
    s.sfx(t + 5.8, 'whoosh', 0.8)
    s.fade(TB - 0.25, 0.5, 'dip')


# ============================================================================= B: the ballroom
def part_b(s, C):
    t = TB
    M, BM, O = C['monkey'], C['babymonkey'], C['owl']
    loc = s.location(t, name='party ballroom on floor 4', sky='day', ground='mall', seed=2602, far_trees=False, fireflies=False)
    loc.open_water = True
    loc.add('room_wall', D=13.0, theme='ballroom', screen_x=2.2, clock=(t, TD, 50, 52), dark=[(T_DARK, T_GONE + 0.4)])
    loc.add('lift', x=13.0, D=12.4, open=[(TB + 44.0, TB + 49.6)], label='4', arrow=-1)
    loc.add('chandelier', x=-2.0, D=10.6, h=3.0)
    loc.add('ball_hook', x=2.2, D=11.6, h=4.6, until=T_GONE)
    loc.add('dj_booth', x=-8.6, D=11.4)
    loc.add('photo_booth', x=9.4, D=12.5, flash=[t + 21.6, t + 22.8, t + 23.6])
    loc.add('table', x=-4.8, D=10.0, style='juice')
    loc.add('glitter_prints', pts=[(2.4 + k * 0.85, 10.6 + 0.12 * k) for k in range(12)])
    loc.add('confetti_rain', on=[(t, t + 6.0), (T_GONE + 0.4, T_GONE + 0.5)], x0=-8, x1=6)
    loc.add('balloons', x=-12.0, D=11.6, n=5)
    loc.add('balloons', x=6.6, D=12.2, n=5)
    pos = {'monkey': (-2.5, 10.62, 3.0), 'babymonkey': (-1.5, 10.62, 3.3), 'elephant': (5.6, 9.4, 0), 'elephant_f': (7.4, 9.6, 0),
           'panda': (-5.8, 9.0, 0), 'panda_f': (-3.8, 9.0, 0), 'giraffe': (3.4, 11.2, 0), 'giraffe_f': (5.4, 11.6, 0),
           'hippo': (-11.0, 8.4, 0), 'hippo_f': (-8.8, 8.4, 0), 'parrot': (-9.2, 11.9, 0.4), 'owl': (-8.0, 11.9, 0.4),
           'zebra': (8.6, 8.6, 0), 'deer': (10.4, 8.8, 0), 'fox': (8.8, 12.1, 0), 'fox_f': (10.0, 12.1, 0)}
    for n, (x, D, h) in pos.items():
        place(C[n], t, x, D, h)
    C['bear'].hide(t, TD)
    C['magpie'].hide(t, TH + 13.6)
    # 1) Monkey + Baby Monkey swing on the chandelier, throwing confetti
    for a in (M, BM):
        a.gesture(t, t + 21.4, 'arms_up')
        a.no_shadow(t, t + 22.6)
        F(a, t, 'laugh', 'wide', 'up')
    M.slide(t, t + 1.5, (-2.0, 10.62))
    M.slide(t + 1.5, t + 3.0, (-2.8, 10.62))
    BM.slide(t, t + 1.5, (-1.2, 10.62))
    BM.slide(t + 1.5, t + 3.0, (-1.9, 10.62))
    s.prop('confetti_popper', t + 0.8, t + 1.4, -1.5, 10.5, 2.9, scale=1.4, var=0)
    s.prop('snow_burst', t + 1.4, t + 2.2, -1.5, 10.4, 2.6, scale=2.0, var=7) if False else None
    s.sfx(t + 0.3, 'giggle', 0.7)
    s.sfx(t + 1.4, 'confetti', 0.8)
    S(s, t, ['monkey', 'babymonkey'], 'medium')
    # 2) Elephants toot party horns
    E1, E2 = C['elephant'], C['elephant_f']
    for k, a in enumerate((E1, E2)):
        a.hold(t, TD, 'party_horn#%d' % (1 + 10 * (k + 1)), 'R')
        a.gesture(t + 3.0 + 0.4 * k, t + 5.6, 'cover_mouth', hand='R')
        F(a, t + 3.0, 'grin', 'wide', 'up', 'notes', 1.2)
        a.dance(t + 5.6, t + 30.0, 'bounce')
    s.sfx(t + 3.2, 'partyhorn', 0.9)
    s.sfx(t + 3.8, 'partyhorn', 0.8)
    s.sfx(t + 4.6, 'trumpet', 0.5)
    S(s, t + 3.0, ['elephant', 'elephant_f'], 'medium')
    # 3) Pandas: noodle-slurping contest
    P1, P2 = C['panda'], C['panda_f']
    for a in (P1, P2):
        a.hold(t, t + 30.0, 'noodle_bowl', 'L')
        a.gesture(t + 6.0, t + 8.8, 'eat', hand='R')
        F(a, t + 6.0, 'chew', 'wide', 'up')
    s.sfx(t + 6.2, 'slurp', 0.8)
    s.sfx(t + 7.2, 'slurp', 0.8)
    s.sfx(t + 8.2, 'gulp', 0.7)
    F(P2, t + 8.4, 'grin', 'heart', 'up', 'heart', 1.0)
    F(P1, t + 8.4, 'wow', 'wide', 'up', 'sweat', 1.0)
    S(s, t + 6.0, ['panda', 'panda_f'], 'medium')
    # 4) Giraffes stick balloons on the ceiling
    G1, G2 = C['giraffe'], C['giraffe_f']
    for k, a in enumerate((G1, G2)):
        a.hold(t + 8.8, t + 10.4 + 0.5 * k, 'balloon', 'R')
        a.gesture(t + 9.0, t + 11.0 + 0.5 * k, 'hold_up', hand='R')
        x, D, _ = pos['giraffe' if k == 0 else 'giraffe_f']
        move(s, 'balloon', t + 10.4 + 0.5 * k, t + 11.4 + 0.5 * k, [(x + 0.4, D - 0.1, 4.0), (x + 0.5, D - 0.1, 7.2)], scale=1.3, stay=TD - t - 12.0)
        F(a, t + 9.0, 'grin', 'wide', 'up')
    s.sfx(t + 10.5, 'pop', 0.4)
    s.sfx(t + 11.0, 'boing', 0.4)
    R(s, t + 9.0, 1.0, 8.4, 11.4, 0.0, 7.6)
    # 5) Hippos: belly-bump dance
    H1, H2 = C['hippo'], C['hippo_f']
    for k in range(3):
        tb = t + 12.0 + k * 1.0
        H1.slide(tb, tb + 0.4, (-10.55, 8.4))
        H2.slide(tb, tb + 0.4, (-9.25, 8.4))
        H1.slide(tb + 0.4, tb + 0.9, (-11.0, 8.4))
        H2.slide(tb + 0.4, tb + 0.9, (-8.8, 8.4))
        s.sfx(tb + 0.4, 'boing', 0.7)
        H1.squash(tb + 0.4, 0.85, 0.2)
        H2.squash(tb + 0.4, 0.85, 0.2)
    for a in (H1, H2):
        F(a, t + 12.0, 'laugh', 'wide', 'up')
        a.gesture(t + 12.0, t + 15.0, 'hips')
    S(s, t + 12.0, ['hippo', 'hippo_f'], 'medium')
    # 6) Parrot + Owl at the DJ booth
    PR = C['parrot']
    for a in (PR, O):
        a.no_shadow(t, T_GONE + 1.0)
    O.rise(T_GONE + 0.9, T_GONE + 1.0, 0.4, 0.0)
    PR.gesture(t + 15.0, t + 18.0, 'drum')
    O.dance(t + 15.0, t + 18.0, 'bounce')
    F(PR, t + 15.0, 'grin', 'wide', 'up', 'notes', 1.4)
    F(O, t + 15.0, 'smile', 'wide', 'up')
    s.sfx(t + 15.2, 'scratch', 0.8)
    s.sfx(t + 16.4, 'scratch', 0.7)
    S(s, t + 15.0, ['parrot', 'owl'], 'medium')
    # 7) Zebra + Deer on the dance floor
    Z, DE = C['zebra'], C['deer']
    Z.dance(t + 18.0, t + 30.0, 'robot')
    DE.dance(t + 18.0, t + 30.0, 'twist')
    F(Z, t + 18.0, 'grin', 'wide', 'up')
    F(DE, t + 18.0, 'grin', 'wide', 'up', 'notes', 1.2)
    S(s, t + 18.0, ['zebra', 'deer'], 'medium')
    # 8) Foxes pose in the photo booth (flash!)
    F1, F2 = C['fox'], C['fox_f']
    F1.gesture(t + 21.0, t + 22.6, 'thumbs_up')
    F2.gesture(t + 21.0, t + 22.6, 'hips')
    F1.gesture(t + 22.7, t + 24.0, 'arms_up')
    F2.gesture(t + 22.7, t + 24.0, 'cheer')
    for a in (F1, F2):
        F(a, t + 21.0, 'grin', 'wide', 'up')
    F(F1, t + 23.6, 'tongue', 'wide', 'up')
    for k in (21.6, 22.8, 23.6):
        s.sfx(t + k, 'camflash', 0.8)
    S(s, t + 21.0, ['fox', 'fox_f'], 'medium')
    # monkeys jump down from the chandelier
    for a, x in ((M, -2.4), (BM, -1.2)):
        a.rise(t + 21.4, t + 22.2, 3.0, 0.0)
        a.slide(t + 21.4, t + 22.2, (x, 9.4))
    s.sfx(t + 22.2, 'thump', 0.5)
    # GOAL: the glitter ball + MIDNIGHT IN 11:50
    R(s, t + 24.0, -1.8, 6.2, 11.6, 2.4, 7.6)
    s.sfx(t + 24.2, 'sparkle', 0.8)
    for a in (M, BM, P1, P2):
        a.gesture(t + 25.6, t + 27.0, 'point', at=(2.2, 11.6, 4.6))
        F(a, t + 25.6, 'grin', 'wide', 'up')
    s.sfx(t + 25.8, 'cheer', 0.6)
    S(s, t + 25.4, ['monkey', 'babymonkey', 'panda', 'panda_f'], 'full')
    M.dance(t + 27.0, T_DARK - 0.2, 'hop')
    BM.dance(t + 27.0, T_DARK - 0.2, 'hop')
    S(s, t + 27.4, ['monkey', 'babymonkey'], 'medium')
    # LIGHTS OUT
    s.sfx(T_DARK, 'powerdown', 1.0)
    s.fade(T_DARK + 0.5, 1.6, 'dip')
    for a in C.values():
        F(a, T_DARK, 'wow', 'wide', 'up')
    s.sfx(T_GONE + 0.3, 'click' if False else 'ding', 0.3)
    # the ball is GONE
    R(s, T_GONE + 0.4, -0.6, 5.0, 11.6, 2.8, 7.4)
    s.sfx(T_GONE + 0.8, 'ooh', 0.8)
    s.sfx(T_GONE + 1.2, 'dundun' if False else 'fail', 0.6)
    for n, a in C.items():
        if n in ('bear', 'magpie'):
            continue
        F(a, T_GONE + 0.6, 'wow', 'wide', 'up', '!', 1.2)
    S(s, T_GONE + 2.8, ['monkey', 'babymonkey', 'owl'], 'medium')
    O.walk(T_GONE + 1.0, T_GONE + 3.0, (-5.0, 11.9), (-2.6, 11.0), (-3.0, 9.4))
    # Monkey becomes a detective
    t2 = T_GONE + 4.0
    F(M, t2, 'frown', 'wide', 'angry', 'anger', 1.0)
    O.hold(t2, t2 + 1.0, 'detective_hat', 'R')
    O.gesture(t2, t2 + 1.0, 'offer')
    M.sp.setdefault('head_items', []).append((t2 + 1.0, END, 'detective_hat', 1.1, 1.0))
    M.hold(t2 + 1.4, T_BACK + 2.4, 'magnifier', 'R')
    M.gesture(t2 + 1.4, t2 + 2.4, 'hold_up', hand='R')
    F(M, t2 + 1.4, 'grin', 'wide', 'angry', 'sparkle', 1.0)
    s.sfx(t2 + 1.0, 'tada', 0.7)
    BM.sp.setdefault('head_items', []).append((t2 + 2.6, END, 'detective_hat', 0.85, 1.0))
    BM.gesture(t2 + 2.6, t2 + 3.6, 'hold_up')
    F(BM, t2 + 2.6, 'grin', 'wide', 'angry')
    s.sfx(t2 + 2.6, 'pop', 0.5)
    S(s, t2, ['monkey', 'owl'], 'medium')
    S(s, t2 + 2.4, ['monkey', 'babymonkey'], 'close')
    # sparkly bird prints... to the lift
    M.walk(t2 + 3.8, t2 + 4.8, (2.4, 9.8))
    M.gesture(t2 + 4.8, t2 + 6.4, 'reach', at=(3.0, 10.6, 0.0))
    F(M, t2 + 5.0, 'o', 'wide', 'up', '?', 1.0)
    s.sfx(t2 + 5.0, 'sparkle', 0.7)
    R(s, t2 + 4.8, 1.0, 9.0, 10.6, -0.4, 3.0)
    # the others run off to search every floor
    for n, (x, D, h) in pos.items():
        if n in ('monkey', 'babymonkey', 'owl'):
            continue
        a = C[n]
        side = -18.0 if x < 2 else 20.0
        a.run(t2 + 7.0 + (abs(x) % 3) * 0.2, t2 + 10.4, (side, D))
        nxt = {'panda': TE, 'panda_f': TE, 'hippo': TF, 'hippo_f': TF, 'fox': TG, 'fox_f': TG, 'zebra': TH, 'deer': TH}.get(n, TI + 36.0)
        a.hide(t2 + 10.6, nxt)
    s.sfx(t2 + 7.2, 'whoosh', 0.6)
    s.sfx(t2 + 7.6, 'step', 0.5)
    R(s, t2 + 7.0, -12.0, 14.0, 11.0, -0.4, 7.0)
    team = (M, O, BM)
    M.tiptoe(t2 + 8.6, t2 + 11.6, (9.6, 10.6))
    BM.tiptoe(t2 + 8.8, t2 + 11.8, (8.6, 10.4))
    O.tiptoe(t2 + 9.0, t2 + 12.0, (7.6, 10.4))
    S(s, t2 + 9.6, ['monkey', 'babymonkey', 'owl'], 'medium')
    M.gesture(t2 + 12.0, t2 + 12.8, 'push')
    F(M, t2 + 12.0, 'grin', 'wide', 'angry')
    lift_in(s, team, TB + 44.6, lx=13.0)
    s.sfx(TB + 44.0, 'liftding', 0.8)
    S(s, TB + 44.0, ['monkey', 'babymonkey', 'owl'], 'medium')
    R(s, TB + 47.6, 9.0, 17.0, 12.4, -0.3, 5.4)
    s.sfx(TB + 49.4, 'zip', 0.4)


# ============================================================================= C: lobby
def part_d(s, C):
    t = TD
    dip(s, t)
    M, BM, O, BR = C['monkey'], C['babymonkey'], C['owl'], C['bear']
    team = (M, O, BM)
    loc = room(s, t, 'lobby', 'tower lobby at night', 'G', open_=[(t + 0.4, t + 4.0), (t + 46.0, t + 51.6)], seed=2603)
    door = loc.add('revolving_door', x=-6.6, D=12.3, spin=[(t + 22.0, t + 30.0, 7.0)])
    loc.add('reception', x=-0.4, D=11.3)
    loc.add('plant_pot', x=-11.0, D=11.6)
    loc.add('plant_pot', x=6.2, D=11.8)
    ring = [(-6.6 + math.cos(a) * 2.1, 11.2 + math.sin(a) * 0.9) for a in [k * 0.55 for k in range(12)]]
    loc.add('glitter_prints', pts=[(9.0 - k * 0.9, 10.8) for k in range(8)] + ring + [(-9.0 - k * 0.7, 10.4 - 0.1 * k) for k in range(6)])
    lift_out(s, team, t + 0.4, to=[(8.0, 10.2), (6.8, 10.4), (9.2, 9.8)])
    # the night guard snores behind the desk
    place(BR, t, 3.4, 10.9)
    BR.sp.setdefault('head_items', []).append((t, TD + 56.0, 'police_cap', 1.2, 1.0))
    BR.sit(t, t + 16.0)
    BR.sleep(t, t + 16.0)
    for k in range(4):
        s.sfx(t + 2.0 + 3.0 * k, 'snore', 0.6)
    R(s, t, 2.0, 14.0, 11.6, -0.3, 6.0)
    S(s, t + 2.6, ['monkey', 'owl', 'babymonkey'], 'medium')
    S(s, t + 5.0, ['bear'], 'medium')
    # Monkey tiptoes past... Baby Monkey rings the desk bell
    M.tiptoe(t + 6.0, t + 9.6, (-1.8, 9.8))
    O.tiptoe(t + 6.2, t + 9.8, (-0.6, 10.0))
    BM.walk(t + 6.4, t + 8.6, (1.2, 10.3))
    F(M, t + 6.0, 'o', 'wide', 'up')
    M.gesture(t + 6.0, t + 9.0, 'cover_mouth', hand='L')
    S(s, t + 6.4, ['monkey', 'owl'], 'medium')
    BM.gesture(t + 9.6, t + 10.4, 'reach', at=(1.0, 11.3, 1.4))
    F(BM, t + 9.4, 'grin', 'wide', 'up')
    s.sfx(t + 10.2, 'ding', 1.0)
    s.sfx(t + 10.6, 'ding', 1.0)
    S(s, t + 9.2, ['babymonkey'], 'medium')
    # the guard wakes up with a jump!
    BR.jump(t + 16.2, 0.8, 0.6)
    F(BR, t + 16.2, 'wow', 'wide', 'up', '!', 1.2)
    s.sfx(t + 16.2, 'whistle', 0.8)
    for a in team:
        F(a, t + 16.4, 'wow', 'wide', 'up')
        a.jump(t + 16.4, 0.5, 0.45)
    S(s, t + 15.8, ['bear'], 'close')
    S(s, t + 17.4, ['bear', 'monkey', 'owl', 'babymonkey'], 'medium')
    BR.gesture(t + 18.2, t + 19.4, 'thumbs_up')
    M.gesture(t + 18.4, t + 19.6, 'hold_up', hand='R')
    F(BR, t + 18.2, 'grin', 'wide', 'up')
    # the prints go round and round the revolving door - so does Monkey
    M.gesture(t + 19.8, t + 21.2, 'point', at=(-6.6, 11.2, 0.0))
    R(s, t + 19.8, -10.6, -2.0, 11.4, -0.3, 4.4)
    s.sfx(t + 19.9, 'sparkle', 0.6)
    M.walk(t + 21.0, t + 22.0, (-4.6, 11.4))
    path = []
    for k in range(17):
        a = -0.2 - k * 0.75
        path.append((-6.6 + math.cos(a) * 1.0, 12.3 + math.sin(a) * 0.15))
    M.slide(t + 22.0, t + 28.0, *path)
    M.spin(t + 22.0, t + 28.0, 6)
    s.sfx(t + 22.2, 'whoosh', 0.7)
    s.sfx(t + 24.0, 'whoosh', 0.7)
    s.sfx(t + 26.0, 'whoosh', 0.7)
    F(M, t + 22.4, 'wow', 'dizzy', 'up')
    S(s, t + 22.0, ['monkey'], 'medium')
    M.slide(t + 28.0, t + 29.0, (-4.2, 10.6))
    M.fall(t + 29.0, 1.6)
    F(M, t + 29.0, 'wavy', 'dizzy', 'up', 'stars', 1.6)
    s.sfx(t + 29.0, 'boing', 0.7)
    S(s, t + 28.8, ['monkey'], 'close')
    # Baby Monkey loves it: round and round again
    BM.walk(t + 29.6, t + 31.0, (-4.8, 11.6))
    BM.slide(t + 31.0, t + 35.0, *[(-6.6 + math.cos(-0.2 - k * 0.8) * 1.0, 12.3) for k in range(11)])
    BM.spin(t + 31.0, t + 35.0, 4)
    F(BM, t + 31.0, 'laugh', 'wide', 'up')
    s.sfx(t + 31.2, 'giggle', 0.8)
    O.gesture(t + 31.6, t + 33.0, 'facepalm')
    S(s, t + 31.0, ['babymonkey', 'owl'], 'medium')
    BM.slide(t + 35.0, t + 35.8, (-3.4, 10.6))
    # Bear points: he saw something shiny fly up!
    BR.walk(t + 33.0, t + 35.4, (-1.6, 10.2))
    BR.gesture(t + 35.6, t + 37.6, 'point', at='up')
    F(BR, t + 35.6, 'o', 'wide', 'up', 'sparkle', 1.2)
    S(s, t + 35.2, ['bear', 'monkey'], 'medium')
    M.gesture(t + 37.8, t + 38.8, 'thumbs_up')
    F(M, t + 37.8, 'grin', 'wide', 'angry', 'idea', 1.0)
    s.sfx(t + 37.8, 'ding', 0.7)
    S(s, t + 37.6, ['monkey'], 'close')
    # up we go! (the lift)
    M.walk(t + 40.0, t + 44.0, (8.2, 10.2))
    O.walk(t + 40.2, t + 44.2, (7.2, 10.4))
    BM.walk(t + 40.4, t + 44.4, (9.4, 9.9))
    BR.gesture(t + 44.0, t + 50.0, 'wave')
    S(s, t + 40.0, ['monkey', 'owl', 'babymonkey'], 'full')
    lift_in(s, team, t + 46.4)
    s.sfx(t + 46.0, 'liftding', 0.8)
    R(s, t + 46.0, 6.0, 15.0, 12.2, -0.3, 5.4)
    S(s, t + 50.6, ['bear'], 'medium')
    BR.sleep(t + 52.0, TD + 56.0)
    s.sfx(t + 52.4, 'snore', 0.6)
    BR.hide(TD + 56.0, TI + 36.0)


# ============================================================================= D: kitchen
def part_e(s, C):
    t = TE
    dip(s, t)
    M, BM, O = C['monkey'], C['babymonkey'], C['owl']
    P1, P2 = C['panda'], C['panda_f']
    team = (M, O, BM)
    loc = room(s, t, 'kitchen', 'party kitchen on floor 1', '1', open_=[(t + 0.4, t + 4.0), (t + 50.0, t + 56.0)], seed=2604)
    loc.add('big_cake', x=-3.6, D=10.4)
    loc.add('table', x=4.0, D=10.6, style='fruit')
    loc.add('glitter_prints', pts=[(-1.6 + k * 0.9, 10.2 + 0.1 * (k % 2)) for k in range(12)])
    place(P1, t, 9.8, 9.6)
    place(P2, t, 12.2, 9.6)
    P1.face(t, 0.7)
    P2.face(t, -0.7)
    # GAG: the lift opens on the pandas slurping ONE noodle from both ends
    lift_out(s, team, t + 0.4)

    def noodle_mid(tt):
        u = clamp((tt - t) / 3.4)
        return (11.0, 9.5, 1.3 - 0.0 * u)
    for a in (P1, P2):
        a.gesture(t, t + 3.6, 'eat')
        F(a, t, 'chew', 'wide', 'up')
    P1.slide(t + 0.6, t + 3.2, (10.5, 9.6))
    P2.slide(t + 0.6, t + 3.2, (11.5, 9.6))
    s.add_string(t, t + 3.4, P1, lambda tt: (11.0, 9.55, 1.32), hand='R')
    s.add_string(t, t + 3.4, P2, lambda tt: (11.0, 9.55, 1.32), hand='L')
    s.sfx(t + 0.6, 'slurp', 0.9)
    s.sfx(t + 1.6, 'slurp', 0.9)
    for a in (P1, P2):
        F(a, t + 3.4, 'wow', 'wide', 'up', 'sweat', 1.2)
        a.face(t + 3.4, 0.0)
    for a in team:
        F(a, t + 3.4, 'wow', 'wide', 'up')
    s.sfx(t + 3.5, 'gulp', 0.8)
    S(s, t + 0.2, ['panda', 'panda_f'], 'medium')
    R(s, t + 3.0, 8.0, 14.0, 10.6, -0.3, 4.2)
    P1.walk(t + 4.2, t + 5.8, (8.6, 9.4))
    P2.walk(t + 4.2, t + 5.8, (13.6, 9.4))
    for (a, p) in zip(team, [(7.2, 10.0), (6.0, 10.2), (8.4, 9.8)]):
        a.walk(t + 5.0, t + 6.8, p)
    # the beak-shaped bite in the cake + glitter crumbs
    M.walk(t + 7.0, t + 9.0, (-1.6, 9.6))
    M.gesture(t + 9.2, t + 11.4, 'hold_up', hand='R')
    F(M, t + 9.2, 'o', 'wide', 'up', '?', 1.2)
    s.sfx(t + 9.4, 'sparkle', 0.7)
    S(s, t + 7.0, ['monkey'], 'medium')
    R(s, t + 10.0, -5.8, -1.2, 10.4, 1.2, 4.4)
    # Monkey suspects the pandas: magnifier on a panda face - noodles!
    M.walk(t + 12.6, t + 14.6, (7.6, 9.4))
    P1.walk(t + 12.0, t + 13.2, (8.8, 9.4))
    M.gesture(t + 14.6, t + 16.6, 'reach', at=(8.8, 9.4, 1.5))
    F(M, t + 14.6, 'frown', 'wide', 'angry')
    F(P1, t + 14.8, 'chew', 'wide', 'up', 'sweat', 1.2)
    s.sfx(t + 15.0, 'slurp', 0.6)
    S(s, t + 14.4, ['monkey', 'panda'], 'close')
    P1.hold(t + 16.6, t + 19.0, 'noodle_bowl', 'R')
    P1.gesture(t + 16.6, t + 18.0, 'offer')
    P2.walk(t + 15.4, t + 16.8, (10.2, 9.6))
    P2.gesture(t + 17.0, t + 18.6, 'point', at=(-3.0, 10.4, 3.2))
    P2.shake_head(t + 18.6, t + 19.6)
    F(P2, t + 17.0, 'smile', 'wide', 'up')
    S(s, t + 16.6, ['panda', 'panda_f'], 'medium')
    F(M, t + 19.6, 'o', 'wide', 'up', '?', 1.2)
    M.gesture(t + 19.6, t + 21.0, 'think')
    S(s, t + 19.6, ['monkey'], 'close')
    # Baby Monkey climbs up to taste the cake... and falls IN
    BM.walk(t + 20.0, t + 23.4, (-2.2, 9.9))
    BM.leap(t + 23.6, t + 24.4, (-3.4, 10.3), 1.6)
    s.sfx(t + 23.6, 'whoosh_up', 0.6)
    BM.hide(t + 24.4, t + 27.0)
    s.sfx(t + 24.4, 'splat', 1.0)
    R(s, t + 23.0, -7.0, 0.0, 10.2, -0.3, 5.0)
    place(BM, t + 27.0, -3.4, 9.9, 2.2)
    BM.rise(t + 27.0, t + 27.6, 2.2, 0.0)
    BM.slide(t + 27.0, t + 27.6, (-2.0, 9.6))
    s.on_actor('cake_face', t + 27.0, t + 37.0, BM, dh=0.95, scale=1.5, dD=-0.1)
    s.sfx(t + 27.6, 'squelch', 0.8)
    F(BM, t + 27.6, 'grin', 'wide', 'up')
    BM.gesture(t + 27.8, t + 29.6, 'arms_up')
    S(s, t + 27.4, ['babymonkey'], 'medium')
    for a in (M, O, P1, P2):
        a.laugh(t + 29.6, t + 31.4)
    s.sfx(t + 29.8, 'laugh', 0.7)
    S(s, t + 29.6, ['monkey', 'owl', 'babymonkey'], 'medium')
    # wait... a BEAK bite. Everybody looks at Owl!
    O.walk(t + 30.0, t + 32.0, (0.6, 10.0))
    for a in (M, BM, P1, P2):
        a.look_at(t + 32.6, t + 36.0, 'owl')
        F(a, t + 32.6, 'frown', 'wide', 'angry', '?', 1.2)
    s.sfx(t + 32.8, 'dundun', 0.6)
    S(s, t + 32.6, ['owl'], 'close')
    F(O, t + 33.4, 'wow', 'wide', 'up', 'sweat', 1.2)
    O.shake_head(t + 34.4, t + 35.6)
    O.gesture(t + 35.6, t + 37.4, 'point', at=(-3.0, 10.4, 3.2))
    F(O, t + 35.6, 'frown', 'wide', 'angry')
    S(s, t + 34.4, ['owl', 'monkey'], 'medium')
    R(s, t + 37.0, -5.0, -1.4, 10.4, 2.2, 4.0)
    s.sfx(t + 37.2, 'sparkle', 0.6)
    F(M, t + 38.6, 'o', 'wide', 'up', 'idea', 1.0)
    M.gesture(t + 38.6, t + 40.0, 'facepalm')
    s.sfx(t + 38.8, 'ding', 0.6)
    S(s, t + 38.4, ['monkey', 'owl'], 'medium')
    # the glitter trail goes back to the lift
    M.walk(t + 41.0, t + 43.0, (2.4, 9.6))
    M.gesture(t + 43.0, t + 44.6, 'point', at=(LX, LD, 0.0))
    R(s, t + 42.0, -2.0, 13.0, 10.6, -0.4, 5.0)
    BM.walk(t + 41.0, t + 46.0, (8.0, 9.8))
    for (a, p) in zip((M, O), [(7.0, 10.0), (6.0, 10.2)]):
        a.walk(t + 44.6, t + 48.6, p)
    P2.gesture(t + 48.0, t + 52.0, 'wave')
    P1.hold(t + 48.0, t + 56.0, 'noodle_bowl', 'L')
    P1.gesture(t + 48.0, t + 52.0, 'eat', hand='R')
    S(s, t + 45.0, ['monkey', 'owl', 'babymonkey'], 'full')
    lift_in(s, team, t + 50.4)
    s.sfx(t + 50.0, 'liftding', 0.8)
    R(s, t + 50.0, 5.0, 15.0, 12.0, -0.3, 5.6)
    for a in (P1, P2):
        a.hide(t + 60.0, TI + 36.0)


# ============================================================================= E: pool
def part_f(s, C):
    t = TF
    dip(s, t)
    M, BM, O = C['monkey'], C['babymonkey'], C['owl']
    H1, H2 = C['hippo'], C['hippo_f']
    team = (M, O, BM)
    loc = room(s, t, 'pool', 'indoor pool on floor 2', '2', open_=[(t + 0.4, t + 5.0), (t + 54.0, t + 59.6)], seed=2605)
    loc.add('pool', x0=-11.0, x1=4.0, D0=9.2, D1=12.4)
    loc.add('plant_pot', x=6.0, D=12.0)
    loc.add('plant_pot', x=-13.0, D=12.0)
    loc.add('glitter_prints', pts=[(4.6 + k * 0.9, 9.6 + 0.08 * k) for k in range(6)])
    place(H1, t, 3.4, 10.0)
    place(H2, t, -4.0, 10.8)
    H2.mode(t, t + 62.0, 'swim')
    s.on_actor('swim_ring', t, t + 62.0, H2, dh=0.6, scale=2.4, var=0, dD=-0.15)
    # GAG: the lift opens - a belly-flop wave soaks the team
    lift_out(s, team, t + 0.4)
    H1.leap(t + 0.6, t + 1.6, (0.6, 10.6), 1.6)
    F(H1, t + 0.6, 'grin', 'wide', 'up')
    s.sfx(t + 1.6, 'sploosh', 1.0)
    H1.mode(t + 1.6, t + 62.0, 'swim')
    for k in range(3):
        s.prop('splash', t + 1.6 + 0.2 * k, t + 2.4 + 0.2 * k, 0.6 + k * 1.2, 10.4, 0.4 + 0.3 * k, scale=2.2)
    for k in range(4):
        s.prop('splash', t + 2.6 + 0.1 * k, t + 3.4 + 0.1 * k, LX - 1.0 + k * 0.6, LD - 0.4, 1.2, scale=2.0)
    s.sfx(t + 2.6, 'splash', 0.9)
    for a in team:
        F(a, t + 2.8, 'wavy', 'wide', 'sad')
        a.shiver(t + 3.2, t + 4.6)
    S(s, t + 0.2, ['hippo'], 'full')
    R(s, t + 2.2, 7.0, 15.0, 12.0, -0.3, 4.6)
    for (a, p) in zip(team, [(7.6, 9.8), (6.4, 10.0), (8.8, 9.6)]):
        a.walk(t + 5.0, t + 6.8, p)
    # the hippos having fun
    F(H2, t + 7.0, 'laugh', 'wide', 'up')
    H2.slide(t + 7.0, t + 14.0, (-6.0, 11.2), (-3.0, 10.6))
    S(s, t + 7.0, ['hippo_f'], 'medium')
    # a shiny black-and-blue feather floats in the pool
    s.float_item('shiny_feather', t, t + 22.4, (-2.6, 10.6), (3.9, 9.9), h=0.05, bob=0.04, rock=0.2)
    M.gesture(t + 10.0, t + 11.6, 'point', at=(-2.0, 10.5, 0.0))
    F(M, t + 10.0, 'o', 'wide', 'up', '!', 1.0)
    s.sfx(t + 10.2, 'sparkle', 0.7)
    S(s, t + 9.8, ['monkey'], 'medium')
    R(s, t + 11.6, -5.0, 3.0, 10.6, -0.3, 2.4)
    M.walk(t + 13.0, t + 14.8, (4.6, 9.6))
    M.gesture(t + 15.0, t + 17.2, 'reach', at=(1.0, 10.2, 0.2))
    M.mode(t + 15.0, t + 17.2, 'tremble')
    F(M, t + 15.0, 'frown', 'wide', 'up', 'sweat', 1.4)
    S(s, t + 14.8, ['monkey'], 'medium')
    # Baby Monkey holds Monkey's tail... Owl holds Baby Monkey... wobble!
    BM.walk(t + 15.2, t + 16.4, (5.4, 9.6))
    O.walk(t + 15.4, t + 16.8, (6.2, 9.7))
    BM.gesture(t + 16.4, t + 19.0, 'pull' if False else 'reach', at=(4.8, 9.6, 0.8))
    O.mode(t + 17.0, t + 19.0, 'pull', side=1)
    BM.mode(t + 17.0, t + 19.0, 'pull', side=1)
    S(s, t + 16.6, ['monkey', 'babymonkey', 'owl'], 'medium')
    # the second hippo flop sends a wave - the feather drifts right to Monkey
    H1.leap(t + 19.4, t + 20.4, (-1.0, 10.8), 1.4)
    s.sfx(t + 20.4, 'sploosh', 1.0)
    s.prop('splash', t + 20.4, t + 21.2, -1.0, 10.8, 0.4, scale=2.6)
    s.sfx(t + 21.0, 'wave', 0.6)
    M.hold(t + 22.4, t + 40.0, 'shiny_feather', 'L')
    M.gesture(t + 22.4, t + 24.0, 'hold_up', hand='L')
    F(M, t + 22.4, 'grin', 'wide', 'up', 'sparkle', 1.2)
    s.sfx(t + 22.5, 'tada', 0.7)
    R(s, t + 19.2, -4.0, 6.0, 10.6, -0.3, 3.6)
    S(s, t + 22.2, ['monkey'], 'close')
    # do hippos have feathers? NO - they laugh
    for a in (H1, H2):
        F(a, t + 25.0, 'laugh', 'wide', 'up')
        a.laugh(t + 25.6, t + 27.4)
    s.sfx(t + 25.8, 'laugh', 0.6)
    M.look_at(t + 24.4, t + 26.0, 'hippo')
    F(M, t + 24.4, 'frown', 'wide', 'angry', '?', 1.0)
    S(s, t + 24.4, ['hippo', 'hippo_f'], 'medium')
    # Owl studies the feather: a bird that loves shiny things?
    O.walk(t + 28.0, t + 29.0, (5.6, 9.7))
    O.gesture(t + 29.2, t + 31.4, 'think')
    F(O, t + 29.2, 'o', 'wide', 'up', '?', 1.4)
    S(s, t + 29.0, ['owl', 'monkey'], 'medium')
    BM.gesture(t + 31.6, t + 33.4, 'flap')
    F(BM, t + 31.6, 'grin', 'wide', 'up')
    s.sfx(t + 31.8, 'flutter', 0.6)
    S(s, t + 31.4, ['babymonkey'], 'medium')
    F(O, t + 33.6, 'grin', 'wide', 'up', 'idea', 1.0)
    O.nod(t + 33.6, t + 34.8)
    s.sfx(t + 33.6, 'ding', 0.7)
    S(s, t + 33.4, ['owl'], 'close')
    # wet glitter prints to the lift
    M.gesture(t + 36.4, t + 38.0, 'point', at=(9.0, 9.9, 0.0))
    s.sfx(t + 36.6, 'sparkle', 0.6)
    R(s, t + 36.4, 3.0, 13.0, 10.0, -0.3, 4.6)
    for (a, p) in zip(team, [(9.2, 9.8), (8.0, 10.0), (10.4, 9.6)]):
        a.walk(t + 39.0, t + 43.0, p)
    H1.slide(t + 38.0, t + 50.0, (-4.0, 11.0))
    H2.slide(t + 38.0, t + 50.0, (-6.6, 10.6))
    for a in (H1, H2):
        a.gesture(t + 50.0, t + 56.0, 'wave')
    S(s, t + 40.0, ['monkey', 'owl', 'babymonkey'], 'full')
    S(s, t + 45.0, ['hippo', 'hippo_f'], 'medium')
    M.hold(t + 40.0, t + 60.0, 'shiny_feather', 'L')
    S(s, t + 49.0, ['monkey', 'owl'], 'medium')
    lift_in(s, team, t + 54.4)
    s.sfx(t + 54.0, 'liftding', 0.8)
    R(s, t + 54.0, 5.0, 15.0, 12.0, -0.3, 5.6)
    for a in (H1, H2):
        a.hide(t + 62.0, TI + 36.0)


# ============================================================================= F: arcade + ball pit
def part_g(s, C):
    t = TG
    dip(s, t)
    M, BM, O = C['monkey'], C['babymonkey'], C['owl']
    F1, F2 = C['fox'], C['fox_f']
    team = (M, O, BM)
    loc = room(s, t, 'arcade', 'arcade and ball pit on floor 3', '3', open_=[(t + 0.4, t + 5.0), (t + 60.0, t + 66.0)], seed=2606)
    loc.add('arcade_row', x=-12.6, D=12.2, n=4)
    loc.add('claw_machine', x=-4.6, D=11.4, grab=(t + 9.0, t + 12.0))
    loc.add('ball_pit', x=3.2, D=9.8, w=5.0, d=1.8)
    loc.add('glitter_prints', pts=[(-1.0 + k * 0.9, 9.0 + 0.06 * k) for k in range(5)])
    # GAG: the lift opens - a flood of ball-pit balls rolls in
    lift_out(s, team, t + 0.4)
    for k in range(18):
        col = k % 6
        s.roll('ball', t + 0.6 + 0.08 * k, t + 2.6 + 0.08 * k, [(LX - 2.0 - (k % 5) * 0.3, 9.6 + (k % 3) * 0.4), (LX + (k % 5) * 0.4 - 0.8, LD - 0.3)],
               scale=0.9, radius=0.15, var=col, stay=4.0)
    s.sfx(t + 0.8, 'bloop', 0.7)
    s.sfx(t + 1.4, 'bloop', 0.7)
    for a in team:
        F(a, t + 1.4, 'wow', 'wide', 'up')
    R(s, t + 0.2, 6.0, 15.0, 12.0, -0.3, 4.6)
    for (a, p) in zip(team, [(8.0, 9.4), (6.8, 9.6), (9.0, 9.0)]):
        a.walk(t + 5.0, t + 6.8, p)
    # the foxes at the claw machine
    place(F1, t, -5.6, 10.6)
    place(F2, t, -3.6, 10.6)
    F1.gesture(t + 7.0, t + 12.0, 'push')
    F(F1, t + 7.0, 'frown', 'wide', 'angry')
    s.sfx(t + 9.0, 'clawwhirr', 0.8)
    s.sfx(t + 11.8, 'fail', 0.6)
    F(F1, t + 12.0, 'wavy', 'wide', 'sad')
    F2.laugh(t + 12.2, t + 13.6)
    S(s, t + 7.0, ['fox', 'fox_f'], 'medium')
    R(s, t + 9.6, -7.0, -2.0, 11.4, -0.3, 3.6)
    S(s, t + 12.0, ['fox', 'fox_f'], 'medium')
    # the token machine is empty - Monkey suspects the clever foxes
    M.walk(t + 13.0, t + 15.4, (-1.6, 10.2))
    M.gesture(t + 15.6, t + 17.4, 'reach', at=(-3.6, 10.6, 1.4))
    F(M, t + 15.6, 'frown', 'wide', 'angry', '?', 1.0)
    S(s, t + 15.0, ['monkey', 'fox_f'], 'medium')
    F2.gesture(t + 17.6, t + 19.4, 'pocket')
    F1.gesture(t + 17.6, t + 19.4, 'shrug')
    F(F2, t + 17.6, 'innocent', 'wide', 'up')
    S(s, t + 17.4, ['fox', 'fox_f'], 'medium')
    # (mid SUBSCRIBE) Baby Monkey jumps in the ball pit... and vanishes
    s.subscribe(t + 18.0, 'monkey')
    BM.walk(t + 20.0, t + 22.0, (3.6, 9.4))
    BM.leap(t + 22.2, t + 23.0, (3.4, 10.6), 1.0)
    BM.hide(t + 23.0, t + 33.0)
    s.sfx(t + 23.0, 'bloop', 0.9)
    F(BM, t + 22.2, 'laugh', 'wide', 'up')
    S(s, t + 20.0, ['babymonkey'], 'medium')
    R(s, t + 22.6, 0.0, 7.0, 10.0, -0.3, 3.0)
    F(M, t + 24.8, 'wow', 'wide', 'up', '!', 1.0)
    M.look_at(t + 24.8, t + 26.6, (3.4, 10.6, 0.6))
    S(s, t + 24.6, ['monkey'], 'close')
    # Monkey dives in after him
    M.walk(t + 26.6, t + 28.0, (3.0, 9.4))
    M.leap(t + 28.2, t + 29.0, (2.6, 10.6), 1.0)
    M.hide(t + 29.0, t + 33.0)
    s.sfx(t + 29.0, 'bloop', 0.9)
    for k in range(6):
        s.prop('ball', t + 29.2 + 0.4 * k, t + 29.6 + 0.4 * k, 1.6 + (k % 3) * 1.2, 10.4, 1.0 + 0.4 * (k % 2), scale=0.9, var=k)
        s.sfx(t + 29.3 + 0.4 * k, 'bloop', 0.5)
    O.gesture(t + 29.4, t + 32.0, 'cover_eyes')
    S(s, t + 28.0, ['monkey'], 'medium')
    R(s, t + 29.2, -0.4, 7.4, 10.0, -0.3, 3.2)
    # they pop up: a hidden pile of shiny tokens + another feather!
    for a, x in ((M, 2.4), (BM, 4.2)):
        place(a, t + 33.0, x, 10.7, 0.0)
        a.rise(t + 33.0, t + 33.4, 0.0, 0.5)
        a.no_shadow(t + 33.0, t + 38.0)
    s.sfx(t + 33.0, 'pop', 0.8)
    s.sfx(t + 33.3, 'pop', 0.7)
    M.hold(t + 33.4, t + 44.0, 'shiny_pile', 'R')
    M.gesture(t + 33.6, t + 35.4, 'hold_up', hand='R')
    F(M, t + 33.6, 'grin', 'wide', 'up', 'sparkle', 1.4)
    BM.hold(t + 33.4, t + 44.0, 'shiny_feather', 'R')
    BM.gesture(t + 33.6, t + 35.4, 'hold_up', hand='R')
    F(BM, t + 33.6, 'grin', 'wide', 'up')
    s.sfx(t + 33.8, 'bling', 0.8)
    S(s, t + 33.0, ['monkey', 'babymonkey'], 'medium')
    for a, x in ((M, 1.4), (BM, 5.4)):
        a.rise(t + 37.0, t + 37.6, 0.5, 0.0)
        a.slide(t + 37.0, t + 37.6, (x, 9.2))
    S(s, t + 37.0, ['monkey', 'owl'], 'medium')
    O.walk(t + 36.0, t + 37.6, (0.2, 9.4))
    O.gesture(t + 38.0, t + 40.0, 'think')
    F(O, t + 38.0, 'o', 'wide', 'up', '?', 1.2)
    # the foxes gasp: so who took our tokens?
    for a in (F1, F2):
        F(a, t + 40.0, 'wow', 'wide', 'up', '!', 1.0)
    F1.walk(t + 39.6, t + 41.0, (-2.8, 10.2))
    S(s, t + 40.0, ['fox', 'fox_f', 'monkey'], 'medium')
    M.hold(t + 44.0, t + 46.0, 'shiny_pile', 'R')
    M.gesture(t + 44.0, t + 45.0, 'offer')
    F2.hold(t + 45.0, t + 70.0, 'shiny_pile', 'R')
    F(F2, t + 45.0, 'grin', 'heart', 'up', 'heart', 1.2)
    s.sfx(t + 45.2, 'aww', 0.6)
    S(s, t + 44.0, ['monkey', 'fox_f'], 'medium')
    # a feather and glitter on the lift button - UP to the dance club
    M.walk(t + 47.0, t + 51.0, (9.6, 9.8))
    M.gesture(t + 51.0, t + 52.4, 'point', at='up')
    F(M, t + 51.0, 'grin', 'wide', 'angry', '!', 1.0)
    S(s, t + 47.0, ['monkey'], 'medium', move=0.8)
    S(s, t + 50.6, ['monkey'], 'close')
    O.walk(t + 52.0, t + 56.0, (8.4, 10.0))
    BM.walk(t + 52.0, t + 56.0, (10.6, 9.6))
    F1.gesture(t + 56.0, t + 62.0, 'wave')
    S(s, t + 53.4, ['owl', 'babymonkey', 'monkey'], 'medium')
    lift_in(s, team, t + 60.4)
    s.sfx(t + 60.0, 'liftding', 0.8)
    R(s, t + 60.0, 5.0, 15.0, 12.0, -0.3, 5.6)
    for a in (F1, F2):
        a.hide(t + 68.0, TI + 36.0)


# ============================================================================= G: dance club
def part_h(s, C):
    t = TH
    dip(s, t)
    M, BM, O, MG = C['monkey'], C['babymonkey'], C['owl'], C['magpie']
    Z, DE = C['zebra'], C['deer']
    team = (M, O, BM)
    loc = room(s, t, 'disco', 'dance club on floor 5', '5', open_=[(t + 0.4, t + 6.0)], seed=2607, roof_x=-11.7, roof_open=t + 33.4)
    loc.add('disco_floor', x0=-10.0, x1=8.0, D0=8.0, D1=12.6)
    loc.add('glitter_prints', pts=[(6.0 + k * 0.6, 9.8 - 0.05 * k) for k in range(5)])
    # GAG: the lift opens on Zebra + Deer doing the robot - so the team has to dance too
    place(Z, t, 9.8, 10.4)
    place(DE, t, 12.2, 10.4)
    Z.dance(t, t + 7.4, 'robot')
    DE.dance(t, t + 7.4, 'robot')
    for a in (Z, DE):
        F(a, t, 'grin', 'wide', 'up')
    lift_out(s, team, t + 0.4)
    for a in team:
        F(a, t + 1.2, 'wow', 'wide', 'up')
        a.dance(t + 2.6, t + 6.8, 'robot')
    s.sfx(t + 1.4, 'beep', 0.5)
    s.sfx(t + 2.8, 'beep', 0.5)
    S(s, t + 0.2, ['zebra', 'deer'], 'medium')
    R(s, t + 2.6, 7.0, 15.0, 11.4, -0.3, 4.8)
    for (a, p) in zip(team, [(6.2, 9.4), (5.0, 9.8), (7.2, 9.0)]):
        a.walk(t + 7.2, t + 9.0, p)
    Z.walk(t + 7.4, t + 9.4, (2.0, 10.6))
    DE.walk(t + 7.4, t + 9.4, (-1.0, 10.8))
    Z.dance(t + 9.4, t + 60.0, 'twist')
    DE.dance(t + 9.4, t + 60.0, 'hop')
    S(s, t + 7.4, ['monkey', 'owl', 'babymonkey'], 'medium')
    # Monkey shows the feather: did you see a bird? Zebra shrugs, dancing
    M.hold(t + 9.6, t + 12.4, 'shiny_feather', 'L')
    M.gesture(t + 9.6, t + 11.2, 'hold_up', hand='L')
    Z.gesture(t + 11.0, t + 12.4, 'shrug')
    S(s, t + 9.6, ['monkey', 'zebra'], 'medium')
    # a BIRD flies over the dancers - carrying the glitter ball - to the ROOF door!
    tb = t + 13.6
    place(MG, tb, 14.0, 11.6, 5.0)
    MG.hold(tb, tb + 4.0, 'glitter_ball', 'R')
    fly(MG, tb, tb + 4.0, (14.0, 11.6, 5.0), (-11.7, 12.6, 3.6), peak=1.2)
    MG.hide(tb + 4.0, TI)
    F(MG, tb, 'grin', 'wide', 'up')
    s.sfx(tb, 'flap', 0.8)
    s.sfx(tb + 1.0, 'flutter', 0.7)
    s.sfx(tb + 3.8, 'creak', 0.6)
    R(s, tb, -14.0, 12.0, 11.4, -0.3, 8.0)
    for a in team:
        F(a, tb + 1.0, 'wow', 'wide', 'up', '!', 1.0)
        a.look_at(tb + 1.0, tb + 4.0, (5.0, 12.0, 5.0))
    S(s, tb + 2.6, ['monkey', 'owl', 'babymonkey'], 'medium')
    # CHASE across the flashing dance floor (to the ROOF door on the left)
    tc = tb + 4.4
    M.sprint(tc, tc + 2.0, (1.0, 9.4))
    M.slide(tc + 2.0, tc + 3.4, (-3.0, 9.6))
    M.spin(tc + 2.0, tc + 3.4, 2)
    F(M, tc + 2.0, 'wow', 'wide', 'up')
    s.sfx(tc + 2.0, 'slide_up', 0.8)
    s.sfx(tc + 2.6, 'whoosh', 0.6)
    S(s, tc, ['monkey'], 'medium', move=0.6)
    S(s, tc + 2.2, ['monkey'], 'medium')
    F(M, tc + 3.6, 'frown', 'dizzy', 'up', 'stars', 1.0)
    M.shake_head(tc + 3.8, tc + 4.6)
    BM.run(tc + 1.0, tc + 3.4, (-1.6, 9.2))
    BM.gesture(tc + 3.6, tc + 5.0, 'point', at=(-11.7, 12.6, 1.6))
    S(s, tc + 3.6, ['babymonkey', 'monkey'], 'medium')
    # dancers in the way: Monkey dances past them
    Z.walk(tc + 4.4, tc + 5.4, (-5.0, 10.0))
    M.walk(tc + 5.4, tc + 7.0, (-4.0, 9.6))
    M.dance(tc + 7.0, tc + 9.0, 'twist')
    M.slide(tc + 7.0, tc + 9.0, (-6.4, 10.4))
    F(M, tc + 7.0, 'grin', 'wide', 'up')
    S(s, tc + 5.4, ['monkey', 'zebra'], 'medium')
    DE.walk(tc + 8.2, tc + 9.2, (-7.4, 11.0))
    M.dance(tc + 9.4, tc + 11.4, 'spin')
    M.slide(tc + 9.4, tc + 11.4, (-9.4, 11.4))
    S(s, tc + 9.2, ['monkey', 'deer'], 'medium')
    O.hop(tc + 5.6, tc + 11.6, (-8.2, 10.6), height=0.5)
    BM.run(tc + 5.6, tc + 11.6, (-7.6, 10.0))
    # the ROOF door is locked!
    M.walk(tc + 11.6, tc + 12.4, (-11.4, 12.2))
    M.gesture(tc + 12.4, tc + 13.8, 'push')
    M.mode(tc + 12.4, tc + 13.8, 'pull', side=1)
    s.sfx(tc + 12.5, 'knock', 0.8)
    s.sfx(tc + 13.1, 'knock', 0.8)
    F(M, tc + 13.0, 'frown', 'wide', 'angry', 'anger', 1.2)
    s.caption(tc + 12.6, tc + 15.6, '11:57')
    S(s, tc + 11.6, ['monkey'], 'medium')
    # Zebra + Deer: a double dance-KICK bursts it open
    Z.walk(tc + 12.4, tc + 14.0, (-9.6, 11.6))
    DE.walk(tc + 12.4, tc + 14.0, (-8.2, 11.2))
    for a in (Z, DE):
        F(a, tc + 14.0, 'grin', 'wide', 'angry', '!', 0.8)
        a.dance(tc + 14.0, tc + 15.2, 'robot')
    S(s, tc + 13.8, ['zebra', 'deer'], 'medium')
    M.walk(tc + 14.2, tc + 15.0, (-10.0, 10.8))
    for a in (Z, DE):
        a.jump(tc + 15.2, 0.7, 0.5)
        a.gesture(tc + 15.2, tc + 15.8, 'push')
    s.sfx(tc + 15.4, 'bonk', 0.9)
    s.sfx(tc + 15.5, 'crash', 0.7)
    s.shake(tc + 15.4, 5.0, 0.4)
    R(s, tc + 14.8, -15.0, -5.0, 12.0, -0.3, 5.6)
    for a in (M, BM, O):
        F(a, tc + 15.8, 'grin', 'wide', 'up')
    # up the stairs to the ROOF
    for i, a in enumerate((M, BM, O, Z, DE)):
        a.walk(tc + 16.4 + 0.5 * i, tc + 18.0 + 0.5 * i, (-11.7, 12.4))
        a.climb(tc + 18.0 + 0.5 * i, tc + 19.4 + 0.5 * i, 0.0, 1.2)
        a.hide(tc + 19.4 + 0.5 * i, TI)
    for a in (Z, DE):
        a.hide(TI, TI + 36.0)
    s.sfx(tc + 18.2, 'stair', 0.7)
    s.sfx(tc + 19.0, 'stair', 0.7)
    s.sfx(tc + 19.8, 'stair', 0.7)
    S(s, tc + 16.4, ['monkey', 'babymonkey', 'owl'], 'medium')
    R(s, tc + 18.6, -16.0, -6.0, 12.2, -0.3, 5.0)


# ============================================================================= H: the roof
def part_i(s, C):
    t = TI
    dip(s, t)
    M, BM, O, MG = C['monkey'], C['babymonkey'], C['owl'], C['magpie']
    loc = s.location(t, name='roof garden of the tower at night', sky='night', ground='deck', seed=2608, far_trees=False, fireflies=False)
    loc.open_water = True
    loc.add('skyline', D=50.0, night=True)
    loc.add('roof_floor', D1=13.6)
    loc.add('roof_rail', D=13.6)
    loc.add('fireworks', D=60.0, bursts=[(T_NY + k * 0.5, -24.0 + (k * 13) % 48, 26.0 + (k * 7) % 14, k % 5) for k in range(24)]
            + [(t + 4.0, -18.0, 30.0, 2), (t + 20.0, 20.0, 32.0, 4)])
    loc.add('magpie_nest', x=7.4, D=11.8, h=2.6, ball=T_BACK)
    loc.add('party_poster', x=4.0, D=12.6, h=0.9, magpie=T_DRAW)
    pole = loc.add('drop_pole', x=-3.4, D=11.6, h=6.2, ball=(T_HANG, T_COUNT, T_NY), sign=T_NY)
    loc.add('count_screen', x=-9.2, D=12.0, h=3.0, start=T_COUNT, n=10)
    loc.add('confetti_rain', on=[(T_NY, T_NY + 16.0)], x0=-12, x1=12, n=110)
    for x in (-13.0, -6.0, 1.0, 11.6):
        loc.add('plant_pot', x=x, D=12.4)
    loc.add('balloons', x=12.6, D=12.0, n=5)
    # the team bursts in from the stairs (left)
    team = (M, O, BM)
    for i, a in enumerate(team):
        place(a, t, -15.0 - i * 1.2, 9.6)
        a.tiptoe(t + 0.6, t + 5.0, (-4.6 + i * 1.2, 9.6 + 0.2 * i))
        F(a, t + 0.6, 'frown', 'wide', 'angry')
    s.sfx(t + 0.6, 'wind', 0.5)
    s.sfx(t + 1.0, 'crickets', 0.3)
    R(s, t, -16.0, 14.0, 12.0, -0.4, 9.0)
    S(s, t + 2.6, ['monkey', 'owl', 'babymonkey'], 'medium')
    # the nest with the glitter ball... and the magpie
    place(MG, t, 6.4, 11.4, 2.7)
    MG.no_shadow(t, T_BACK + 2.0)
    MG.sit(t, t + 24.0)
    MG.face(t, 0.4)
    F(MG, t, 'frown', 'open', 'sad')
    M.gesture(t + 5.4, t + 7.0, 'point', at=(7.4, 11.8, 3.0))
    F(M, t + 5.4, 'grin', 'wide', 'angry', '!', 1.0)
    s.sfx(t + 5.6, 'bling', 0.7)
    R(s, t + 5.2, 2.6, 11.6, 11.8, 0.0, 5.6)
    # Monkey sneaks up to catch the thief...
    M.tiptoe(t + 8.0, t + 11.6, (3.0, 10.2))
    F(M, t + 8.0, 'smirk', 'wide', 'sly')
    S(s, t + 8.0, ['monkey'], 'medium')
    # ...but she is crying
    MG.cry(t + 10.0, t + 18.0)
    s.sfx(t + 10.2, 'aww', 0.6)
    S(s, t + 11.4, ['magpie'], 'close')
    O.walk(t + 12.0, t + 13.6, (2.0, 10.0))
    O.gesture(t + 13.6, t + 15.0, 'stop')
    F(M, t + 13.6, 'o', 'wide', 'sad')
    S(s, t + 13.4, ['owl', 'monkey'], 'medium')
    # the party poster: everybody's face... but not hers
    O.gesture(t + 15.4, t + 17.4, 'point', at=(4.0, 12.6, 1.9))
    R(s, t + 16.0, 2.2, 5.8, 12.6, 0.6, 3.2)
    s.sfx(t + 16.2, 'sad' if False else 'fail', 0.4)
    F(M, t + 19.4, 'frown', 'open', 'sad')
    S(s, t + 19.2, ['monkey'], 'close')
    MG.gesture(t + 20.4, t + 22.4, 'point', at=(4.0, 12.6, 1.9))
    MG.shake_head(t + 22.4, t + 23.4)
    S(s, t + 20.2, ['magpie'], 'medium')
    # Monkey has an idea: a marker... he draws her face on the poster
    F(M, t + 23.6, 'grin', 'wide', 'up', 'idea', 1.0)
    s.sfx(t + 23.6, 'ding', 0.7)
    O.hold(t + 23.0, t + 24.4, 'marker', 'R')
    O.gesture(t + 23.6, t + 24.4, 'offer')
    M.hold(t + 24.4, T_DRAW + 1.0, 'marker', 'L')
    M.walk(t + 24.4, t + 25.6, (3.4, 12.0))
    M.face(t + 25.6, 0.0, back=True)
    M.gesture(t + 25.8, T_DRAW + 0.6, 'reach', at=(5.0, 12.6, 1.4), hand='L')
    s.sfx(t + 25.9, 'scratch', 0.6)
    s.sfx(T_DRAW, 'sparkle', 0.8)
    R(s, t + 25.6, 1.0, 7.0, 12.4, -0.2, 3.6)
    R(s, T_DRAW - 0.4, 2.2, 5.8, 12.6, 0.6, 3.2)
    # ...and gives her a party hat: come to the party!
    M.face(T_DRAW + 1.0, 0.3)
    M.walk(T_DRAW + 1.2, T_DRAW + 2.4, (5.2, 11.0))
    M.hold(T_DRAW + 2.4, T_DRAW + 3.6, 'party_hat', 'R')
    M.gesture(T_DRAW + 2.4, T_DRAW + 3.6, 'offer')
    F(M, T_DRAW + 2.4, 'smile', 'wide', 'up', 'heart', 1.0)
    MG.sit(t + 24.0, t + 24.01) if False else None
    F(MG, T_DRAW + 2.6, 'wow', 'wide', 'up', '!', 0.8)
    S(s, T_DRAW + 2.0, ['monkey', 'magpie'], 'medium')
    MG.sp.setdefault('head_items', []).append((T_DRAW + 3.8, END, 'party_hat', 1.2, 1.0))
    s.sfx(T_DRAW + 3.8, 'pop', 0.6)
    F(MG, T_DRAW + 3.9, 'grin', 'heart', 'up', 'heart', 1.4)
    MG.gesture(T_DRAW + 4.4, T_DRAW + 5.6, 'flap')
    s.sfx(T_DRAW + 4.4, 'tweet', 0.7)
    S(s, T_DRAW + 3.6, ['magpie'], 'close')
    # she gives the glitter ball back!
    MG.hold(T_BACK, T_BACK + 2.0, 'glitter_ball', 'R')
    fly(MG, T_BACK, T_BACK + 1.6, (6.4, 11.4, 2.7), (6.2, 10.8, 0.0), peak=0.6)
    MG.gesture(T_BACK + 1.6, T_BACK + 2.4, 'offer')
    M.hold(T_BACK + 2.4, T_HANG - 3.0, 'glitter_ball', 'R')
    M.gesture(T_BACK + 2.6, T_BACK + 4.0, 'hold_up', hand='R')
    s.sfx(T_BACK + 2.4, 'tada', 0.9)
    F(M, T_BACK + 2.6, 'laugh', 'wide', 'up')
    MG.gesture(T_BACK + 2.6, T_BACK + 4.0, 'hug')
    S(s, T_BACK, ['magpie', 'monkey'], 'medium')
    # 11:59!!! ...the whole party comes up to the roof
    R(s, T_BACK + 4.0, -11.6, -6.8, 12.0, 2.2, 6.4)
    s.sfx(T_BACK + 4.2, 'tick', 0.8)
    F(M, T_BACK + 5.4, 'wow', 'wide', 'up', '!', 1.0)
    S(s, T_BACK + 5.4, ['monkey', 'babymonkey'], 'medium')
    others = ['elephant', 'elephant_f', 'giraffe', 'giraffe_f', 'panda', 'panda_f', 'hippo', 'hippo_f', 'parrot', 'zebra', 'deer',
              'fox', 'fox_f']
    slots = {'elephant': (-12.0, 10.8), 'elephant_f': (-10.2, 11.2), 'giraffe': (-5.4, 11.0), 'giraffe_f': (-1.4, 11.0),
             'panda': (-7.6, 9.2), 'panda_f': (-6.0, 8.8), 'hippo': (0.4, 8.6), 'hippo_f': (2.4, 8.8), 'parrot': (-3.4, 9.0),
             'zebra': (9.8, 9.6), 'deer': (11.6, 9.8), 'fox': (5.2, 9.0), 'fox_f': (7.0, 8.8), 'bear': (-9.4, 9.4)}
    ta = T_BACK + 6.6
    for i, n in enumerate(others):
        a = C[n]
        x, D = slots[n]
        place(a, ta + 0.25 * i - 0.01, -17.0 - (i % 4) * 1.2, D)
        a.walk(ta + 0.25 * i, ta + 5.0 + 0.2 * i, (x, D))
        F(a, ta + 5.0, 'wow', 'wide', 'up')
    s.sfx(ta + 0.4, 'step', 0.6)
    s.sfx(ta + 1.0, 'cheer', 0.7)
    R(s, ta, -17.0, 1.0, 10.6, -0.4, 5.6, move=0.6)
    S(s, ta + 3.4, ['elephant', 'elephant_f', 'panda', 'panda_f'], 'medium')
    # everybody meets the magpie - pandas offer her noodles
    MG.gesture(ta + 6.6, ta + 8.0, 'wave')
    F(MG, ta + 6.6, 'smile', 'wide', 'up')
    C['panda_f'].hold(ta + 6.6, ta + 9.0, 'noodle_bowl', 'R')
    C['panda_f'].gesture(ta + 7.0, ta + 9.0, 'offer')
    s.sfx(ta + 7.2, 'aww', 0.6)
    S(s, ta + 6.4, ['magpie', 'panda_f'], 'medium')
    # she slurps the noodle... and pulls the panda along with it
    MG.walk(ta + 8.6, ta + 9.4, (-5.0, 9.2))
    MG.gesture(ta + 9.4, ta + 12.0, 'eat')
    s.add_string(ta + 9.4, ta + 12.0, C['panda_f'], (lambda tt: (MG.world_pos(tt)[0] + 0.3, 9.1, 1.0)), hand='R')
    C['panda_f'].slide(ta + 10.0, ta + 11.6, (-5.4, 8.9))
    s.sfx(ta + 9.6, 'slurp', 0.9)
    s.sfx(ta + 10.6, 'slurp', 0.9)
    F(C['panda_f'], ta + 10.0, 'wow', 'wide', 'up', 'sweat', 1.2)
    F(MG, ta + 11.8, 'grin', 'heart', 'up', 'heart', 1.0)
    s.sfx(ta + 12.0, 'gulp', 0.8)
    for n in ('panda', 'elephant', 'hippo'):
        C[n].laugh(ta + 12.2, ta + 13.8)
    S(s, ta + 9.0, ['magpie', 'panda_f'], 'medium')
    S(s, ta + 12.0, ['panda', 'panda_f', 'magpie'], 'medium')
    # ...and the night guard arrives last - sleepwalking, snoring
    BR = C['bear']
    place(BR, ta + 13.0, -17.0, 9.4)
    BR.walk(ta + 13.4, ta + 17.0, (-9.4, 9.4))
    F(BR, ta + 13.4, 'smile', 'closed', 'flat', 'zzz', 3.0)
    s.sfx(ta + 13.8, 'snore', 0.7)
    s.sfx(ta + 15.6, 'snore', 0.7)
    S(s, ta + 14.0, ['bear'], 'medium')
    BM.walk(ta + 14.0, ta + 16.4, (-7.6, 9.8))
    C['elephant'].hold(ta + 16.6, ta + 18.0, 'party_horn#11', 'R')
    C['elephant'].gesture(ta + 16.8, ta + 17.8, 'cover_mouth', hand='R')
    s.sfx(ta + 17.0, 'partyhorn', 1.0)
    BR.jump(ta + 17.2, 0.8, 0.5)
    F(BR, ta + 17.2, 'wow', 'wide', 'up', '!', 1.0)
    S(s, ta + 16.6, ['bear', 'elephant'], 'medium')
    # the giraffes + Magpie put the ball on top of the pole
    G1 = C['giraffe']
    M.walk(T_HANG - 6.0, T_HANG - 4.6, (-4.4, 10.6))
    M.gesture(T_HANG - 4.0, T_HANG - 3.0, 'offer')
    G1.hold(T_HANG - 3.0, T_HANG - 1.2, 'glitter_ball', 'R')
    G1.gesture(T_HANG - 3.0, T_HANG - 1.2, 'hold_up', hand='R')
    s.sfx(T_HANG - 3.0, 'stretch', 0.5)
    S(s, T_HANG - 6.0, ['monkey', 'giraffe'], 'full')
    place(MG, T_HANG - 3.0, -2.2, 11.4, 4.2)
    MG.no_shadow(T_HANG - 3.0, T_HANG + 3.0)
    fly(MG, T_HANG - 1.6, T_HANG, (-2.2, 11.4, 4.2), (-3.0, 11.4, 5.4), peak=0.8)
    MG.hold(T_HANG - 1.2, T_HANG, 'glitter_ball', 'R')
    s.sfx(T_HANG, 'clang', 0.7)
    R(s, T_HANG - 1.8, -8.0, 2.0, 11.6, 2.0, 8.4)
    fly(MG, T_HANG + 0.2, T_HANG + 2.0, (-3.0, 11.4, 5.4), (1.0, 10.2, 0.0), peak=0.4)
    # COUNTDOWN: one pair per number
    order = [['elephant', 'elephant_f'], ['panda', 'panda_f'], ['giraffe', 'giraffe_f'], ['hippo', 'hippo_f'], ['fox', 'fox_f'],
             ['zebra', 'deer'], ['parrot', 'owl'], ['bear'], ['monkey', 'babymonkey'], ['magpie']]
    for k, grp in enumerate(order):
        tk = T_COUNT + k
        s.sfx(tk, 'count', 0.8)
        for n in grp:
            C[n].jump(tk + 0.05, 0.5, 0.45)
            C[n].gesture(tk, tk + 0.9, 'arms_up')
            F(C[n], tk, 'wow', 'wide', 'up')
        S(s, tk, grp, 'medium')
    S(s, T_COUNT + 2.5, ['giraffe', 'giraffe_f'], 'medium') if False else None
    # HAPPY NEW YEAR!
    for n, a in C.items():
        F(a, T_NY, 'laugh', 'wide', 'up')
        a.gesture(T_NY, T_NY + 2.6, 'cheer')
        a.jump(T_NY + 0.1, 0.6, 0.5)
    s.sfx(T_NY, 'cymbal', 0.9)
    s.sfx(T_NY + 0.1, 'cheer', 1.0)
    s.sfx(T_NY + 0.4, 'partyhorn', 0.8)
    s.sfx(T_NY + 0.9, 'partyhorn', 0.7)
    s.sfx(T_NY + 0.6, 'confetti', 0.8)
    for k in range(8):
        s.sfx(T_NY + 1.0 + k * 1.1, 'firework', 0.7)
    R(s, T_NY, -14.0, 10.0, 12.0, -0.4, 9.6)
    R(s, T_NY + 3.0, -8.0, 2.0, 11.6, -0.4, 6.0)
    MG.gesture(T_NY + 3.0, T_NY + 5.0, 'hug')
    M.gesture(T_NY + 3.0, T_NY + 5.0, 'hug')
    S(s, T_NY + 5.0, ['monkey', 'magpie'], 'medium')
    # the foxes take a GROUP PHOTO - Magpie right in the middle
    F1, F2 = C['fox'], C['fox_f']
    tp = T_NY + 7.0
    F1.walk(tp, tp + 1.4, (4.0, 8.0))
    F1.face(tp + 1.4, -0.6)
    F1.gesture(tp + 1.6, tp + 3.6, 'come_here')
    F(F1, tp + 1.6, 'grin', 'wide', 'up')
    S(s, tp, ['fox'], 'medium')
    MG.walk(tp + 1.0, tp + 2.6, (-3.4, 10.0))
    M.walk(tp + 1.0, tp + 2.6, (-4.6, 9.8))
    BM.walk(tp + 1.0, tp + 2.6, (-2.2, 9.6))
    for n, a in C.items():
        if n in ('fox',):
            continue
        a.gesture(tp + 4.0, tp + 8.0, 'thumbs_up' if hash(n) % 2 else 'arms_up')
        F(a, tp + 4.0, 'grin', 'wide', 'up')
    F2.walk(tp + 1.4, tp + 3.0, (0.6, 9.2))
    R(s, tp + 3.6, -14.0, 10.0, 11.2, -0.4, 7.4)
    s.sfx(tp + 5.2, 'camflash', 0.9)
    s.sfx(tp + 7.2, 'camflash', 0.9)
    F(C['babymonkey'], tp + 6.8, 'tongue', 'wide', 'up')
    F(C['hippo'], tp + 6.8, 'tongue', 'wide', 'up')
    s.prop('photo', tp + 8.4, tp + 12.0, 4.2, 7.6, 1.3, scale=2.6)
    F1.gesture(tp + 8.2, tp + 9.6, 'hold_up')
    s.sfx(tp + 8.6, 'tada', 0.7)
    S(s, tp + 8.2, ['fox', 'monkey'], 'medium')
    # DANCE (<= 28 s) + SUBSCRIBE
    td = T_DANCE
    dl = 28.0
    styles = ['bounce', 'twist', 'arms', 'hop', 'robot', 'spin']
    for i, (n, a) in enumerate(C.items()):
        a.dance(td, td + dl, styles[i % 6])
    s.subscribe(td + 6.0, 'monkey')
    shots = [['monkey', 'magpie'], ['elephant', 'elephant_f'], ['panda', 'panda_f'], ['hippo', 'hippo_f'], ['giraffe', 'giraffe_f'],
             ['zebra', 'deer'], ['fox', 'fox_f'], ['parrot', 'owl', 'bear'], ['babymonkey', 'monkey']]
    for k, grp in enumerate(shots):
        S(s, td + k * 2.9, grp, 'medium')
    # last laugh: the magpie 'borrows' Monkey's shiny magnifier...
    tl = td + dl
    M.hold(T_BACK + 2.4, tl, 'magnifier', 'L')
    MG.hold(tl + 0.4, tl + 4.0, 'magnifier', 'R')
    fly(MG, tl + 0.4, tl + 2.4, (1.0, 10.2, 0.0), (6.6, 11.4, 2.7), peak=1.4)
    F(MG, tl + 0.4, 'smirk', 'wide', 'sly')
    s.sfx(tl + 0.4, 'zwip', 0.7)
    F(M, tl + 0.8, 'wow', 'wide', 'up', '!', 1.0)
    M.gesture(tl + 1.0, tl + 2.0, 'pocket')
    S(s, tl, ['monkey', 'magpie'], 'medium')
    R(s, tl + 2.2, 2.6, 11.6, 11.8, 0.0, 5.6)
    # ...she winks and drops it back - everybody laughs
    MG.gesture(tl + 3.4, tl + 4.0, 'thumbs_up')
    arc(s, 'magnifier', tl + 4.0, tl + 5.0, (6.6, 11.3, 3.4), (2.2, 10.2, 1.0), 1.2, scale=1.3, spin=1.0)
    M.hold(tl + 5.0, tl + 8.6, 'magnifier', 'R')
    M.gesture(tl + 8.0, tl + 8.8, 'offer')
    s.sfx(tl + 5.0, 'pop', 0.6)
    for a in C.values():
        a.laugh(tl + 5.2, TEND)
    s.sfx(tl + 5.4, 'laugh', 0.8)
    S(s, tl + 4.6, ['monkey', 'babymonkey', 'owl'], 'medium')
    R(s, tl + 6.4, -12.0, 12.0, 11.6, -0.4, 7.0)
    # and Baby Monkey, the new little detective, inspects Monkey with the magnifier
    BM.walk(tl + 8.0, tl + 9.0, (3.0, 9.6))
    BM.hold(tl + 9.0, END, 'magnifier', 'R')
    BM.gesture(tl + 9.2, tl + 11.4, 'reach', at=(2.2, 10.2, 1.4))
    F(BM, tl + 9.2, 'smirk', 'wide', 'sly')
    F(M, tl + 10.4, 'laugh', 'wide', 'up')
    s.sfx(tl + 9.4, 'giggle', 0.8)
    S(s, tl + 8.6, ['babymonkey', 'monkey'], 'medium')
    # The End
    for a in C.values():
        a.gesture(TEND + 0.4, END, 'wave')
    s.end_card(TEND + 0.3, TEND + 6.0, 'The End', 'Nobody should be left out!')
    R(s, TEND, -8.0, 8.0, 11.0, -0.5, 5.6)
    s.subscribe_full(TEND + 6.0, 'monkey')


# ============================================================================= build
def build():
    s = Story('Who Stole the Glitter Ball?', duration=END, seed=2626)
    s.lighting = True
    s.music_fx = True
    s.music_lib = 0.35
    s.music_flow = True
    s.FLOW_MIN = 6.0
    s.soft_bass = True
    s.eyes_open = True
    s.sub_button_only = True
    C = {}
    for n in ('monkey', 'babymonkey', 'owl', 'elephant', 'elephant_f', 'panda', 'panda_f', 'giraffe', 'giraffe_f', 'hippo', 'hippo_f',
              'parrot', 'zebra', 'deer', 'fox', 'fox_f', 'bear', 'magpie'):
        C[n] = s.add(n, x=0.0, D=8.6)
    part_a(s, C)
    part_b(s, C)
    part_d(s, C)
    part_e(s, C)
    part_f(s, C)
    part_g(s, C)
    part_h(s, C)
    part_i(s, C)
    for (tm, mood, kw) in PHASES:
        s.music(tm, mood, **kw)
    s.thumbnail(T_BACK + 3.2, 'WHO TOOK IT?!', 'WATCH TILL THE END!', rect=(3.2, 8.8, 10.8, -0.3, 3.4),
                faces={'monkey': dict(mouth='wow', eyes='wide', brows='up'), 'magpie': dict(mouth='grin', eyes='wide', brows='sly')})
    return s
