"""EP024 - Don't Look Down!  (~8:28)   CLOCK TOWER KIT (high above the city)

Cast (all NEW): Bongo Gorilla (main - big, gentle window cleaner, blue overalls + yellow cap, SCARED OF HEIGHTS), Kip Koala
(main - tiny, brave, loves heights, red scarf), Mayor Moose (top hat + sash), city pigeons, parade people.

Running gag / signature: every time Bongo LOOKS DOWN his hair puffs up (new 'fearpuff') and his knees knock ('knees').
The squeegee squeaks across the glass (new 'squeegee'). Payoff: at the top of the Clock Tower, after saving Kip, Bongo looks
down... and SMILES and waves to the parade.

OPENING (never used before): a window-cleaning GONDOLA hanging high on a glass skyscraper - the whole city far below.
0:00 Bongo squeegees (squeak squeak), Kip blows soap bubbles. A bubble floats down, Bongo looks down: FEAR PUFF + knees.
     A paper flyer flies in: CLOCK PARADE 12:00 (goal picture) - Kip points at the Clock Tower far away. Bongo gulps.
     Flash (3 s): 11:59 at the top of the Clock Tower - Kip dangling from the minute hand, Bongo climbing.
GONDOLA: a gust - Kip's sponge flies off and falls 50 floors. Down we go! The gondola races down (Bongo covers his eyes, Kip
     cheers).
CITY STREET: the sponge sits on the roof of the CITY 24 bus - it drives off. Chase: Kip rides on Bongo's head, the bus stops,
     Bongo almost there... it leaves again, face-plant. Second stop: Bongo jumps on the back bumper, Kip climbs to the roof,
     grabs the sponge - BRAKES at the park - the sponge flies off.
PARK: the sponge floats in the fountain. Bongo holds Kip upside down over the water - a pigeon steals the 'cake' - Bongo
     topples into the fountain, SPLASH. The pigeons fly off to the river.
RIVER BRIDGE: the pigeon drops the sponge on top of the bridge tower. Bongo climbs, looks down - puff - climbs back down and
     sits sadly. Tiny Kip zooms up the ladder, gets it, jumps into Bongo's arms, hugs him. Mayor Moose gallops up: hurry!
AVENUE: Kip rides on the Mayor's antlers, Bongo knuckle-runs beside them, over a hydrant. The giant Clock Tower: puff.
GEAR ROOM (inside the tower): wooden stairs, huge turning gears, a swinging pendulum - Kip rides a gear, Bongo dodges.
CLOCK TOP: they clean the giant clock (mid SUBSCRIBE). A gust takes Kip's scarf onto the minute hand - Kip grabs it and is
     lifted higher and higher as the hand moves to 12. Bongo is scared... looks at Kip... and CLIMBS the clock face. Looks
     down once - puff - shakes it off, keeps going, saves Kip, wipes the last dirt: 12:00 DONG DONG DONG - it shines.
     Bongo looks down... and smiles and waves (payoff).
PARADE: confetti, balloons, the Mayor gives them medals; short dance (<= 30 s) + SUBSCRIBE. Last laugh: Bongo stands on a
     tiny box and fakes a fear puff - everybody laughs. The End.
Moral: Brave is doing it for a friend - even when you are scared.
"""
import math
from engine import *
from engine.canvas import lerp, clamp
from engine.towerworld import clock_hand_tip

TA = 0.0            # gondola high on the skyscraper (hook)
TFL = 18.6          # flash: 11:59 at the top of the Clock Tower
TA2 = 22.0          # gondola - the sponge falls, ride down
TB = 46.0           # city street - the bus chase
TC = 92.0           # park fountain
TD = 130.0          # river bridge tower
TE = 176.0          # avenue - the Mayor's antler ride
TF = 200.0          # inside the tower - gear room + stairs
TG = 242.0          # top of the Clock Tower
TH = 420.0          # the parade
TEND = 500.0
END = TEND + 5.5 + 3.0

GX, GDp = -2.6, 8.3     # gondola
RD = 8.6                # riders' depth on the gondola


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


def dip(s, t):
    s.fade(t - 0.4, 0.8, 'dip')


def place(a, t, x, D, h=0.0):
    a.teleport(t, x, D)
    a.rise(t, t + 0.01, h, h)


def attach(a, t0, t1, carrier, dx=0.0, dD=-0.08, h=1.0, sit=True):
    a.attach.append((t0, t1, carrier, dx, dD, h, True))
    if sit:
        a.sit(t0, t1)
    a.no_shadow(t0, t1)


def move(s, kind, t0, t1, pts, scale=1.0, var=0, stay=0.0):
    """item moves along 3D points [(x, D, h), ...] at constant speed (t0 -> t1)"""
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
    s.props.append((t0, t1 + stay, kind, f, scale, var))


def fear(s, B, t, d=1.6, big=True):
    """Bongo looks down: hair FEAR PUFF + knocking knees"""
    B.sp.setdefault('puff', []).append((t, t + d))
    B.mode(t, t + d, 'tremble')
    s.sfx(t, 'fearpuff', 0.9)
    if big:
        s.sfx(t + 0.2, 'knees', 0.8)
    F(B, t, 'wow', 'wide', 'up', 'sweat', d)


def squeak(s, t):
    s.sfx(t, 'squeegee', 0.8)


# one smooth music phase per story phase (crossfaded, s.music_flow) - harmonica + tick-tock palette for the whole episode
PHASES = [
    (0.0, 'clockwork', {}),                                                    # gondola, bubbles, flyer, flash
    (22.0, 'silly', dict(lead='harmonica', drums='ticktock')),                 # gust, sponge falls, ride down
    (46.0, 'city', dict(lead='harmonica', key=-2)),                            # street - where is it?
    (54.0, 'chase', dict(lead='harmonica', drums='ticktock', key=2)),          # bus chase
    (92.0, 'silly', dict(lead='bassoon', drums='ticktock', key=-2)),           # park fountain
    (130.0, 'sneaky', dict(lead='harmonica')),                                 # bridge tower - Bongo freezes
    (149.0, 'sad', dict(lead='harmonica')),                                    # on the bench
    (156.0, 'heroic', dict(lead='harmonica', drums='ticktock')),               # Kip zooms up
    (176.0, 'adventure', dict(lead='harmonica', drums='ticktock', key=3)),     # antler ride
    (200.0, 'clockwork', dict(lead='bell', key=-3)),                           # gear room
    (242.0, 'bossa', dict(lead='harmonica')),                                  # cleaning the clock
    (280.0, 'tension', dict(lead='harmonica', drums='ticktock')),              # Kip on the minute hand
    (330.0, 'heroic', dict(lead='harmonica', drums='ticktock', key=2)),        # Bongo climbs
    (398.0, 'victory', dict(lead='harmonica', drums='ticktock')),              # 12:00 - DONG
    (420.0, 'carnival', dict(lead='harmonica', drums='ticktock')),             # the parade + medals
    (470.0, 'party', dict(lead='harmonica', drums='ticktock')),                # dance
    (496.0, 'clockwork', dict(key=5)),                                         # last laugh + The End
]


# ============================================================================= locations
def gondola_view(s, t0, seed=2401, scroll=None, clean=None, sway=None):
    loc = s.location(t0, name='window cleaning gondola high on a glass skyscraper', sky='day', ground='city', seed=seed,
                     far_trees=False, fireflies=False)
    loc.add('city_below')
    loc.add('skyline', D=70)
    loc.add('clock_tower', x=34.0, D=60.0, scale=3.2, hour=11)
    loc.add('glass_facade', x0=-40.0, x1=1.4, D=9.6, h0=-40.0, h1=30.0, scroll=scroll or [], clean=clean or [])
    loc.add('gondola', x=GX, D=GDp, w=5.4, sway=sway or [])
    return loc


def flash_clock(s, t0, seed=2402):
    loc = s.location(t0, name='flash clock tower top at 11:59', sky='day', ground='city', seed=seed, far_trees=False, fireflies=False)
    loc.add('city_below')
    loc.add('clock_face', x=0.0, D=10.0, R=4.4, hands=[(0.0, 59.0)])
    loc.add('tower_ledge', D=9.0)
    return loc


def street(s, t0, seed=2403):
    loc = s.location(t0, name='busy city street', sky='day', ground='city', seed=seed, fireflies=False)
    loc.add('skyline', D=44)
    loc.add('sidewalk', D0=2.0, D1=9.6)
    loc.add('road', D0=9.6, D1=13.6)
    loc.add('glass_facade', x0=-40.0, x1=-7.0, D=14.6, h0=0.0, h1=40.0, dirty=False)
    loc.add('gondola', x=-10.4, D=8.0, w=5.4, ropes=True)
    for i, (x, c) in enumerate(((4.0, (230, 120, 90)), (16.0, (120, 170, 220)), (28.0, (240, 200, 110)), (42.0, (170, 140, 210)),
                                (56.0, (120, 190, 140)), (70.0, (230, 140, 160)), (84.0, (200, 170, 130)), (98.0, (130, 180, 210)))):
        loc.add('building', x=x, D=15.6, w=10.0, h=10.0 + (i % 3) * 3.0, col=c, awning=(230, 80, 70) if i % 2 == 0 else None)
    loc.add('bus_stop', x=40.0, D=7.6)
    loc.add('bus_stop', x=74.0, D=7.6)
    for x in (-2.0, 22.0, 52.0, 86.0):
        loc.add('lamp_post', x=x, D=9.2)
    loc.add('fruit_cart', x=12.0, D=5.6)
    return loc


def park(s, t0, seed=2404, fly=None):
    loc = s.location(t0, name='city park with a fountain', sky='day', ground='grass', seed=seed, fireflies=False)
    loc.add('skyline', D=46)
    loc.add('fountain', x=0.0, D=10.4, r=2.4, rd=1.0)
    loc.add('tree', x=-9.0, D=13.0, scale=1.2)
    loc.add('tree', x=9.6, D=13.6, scale=1.1)
    loc.add('bench', x=-7.0, D=12.6)
    loc.add('lamp_post', x=5.6, D=8.8)
    loc.add('flowers', x=-3.0, D=8.0, n=6, w=3.0)
    loc.add('pigeons', x=3.4, D=8.8, n=6, fly=fly, dir=1)
    return loc


def riverbank(s, t0, seed=2405, sponge=None):
    loc = s.location(t0, name='river bank under the suspension bridge', sky='day', ground='grass', seed=seed, fireflies=False)
    loc.add('skyline', D=60)
    loc.add('river', D0=11.0, D1=40.0, flow=0.7)
    loc.add('bridge_deck', D=26.0)
    loc.add('bridge_tower', x=2.0, D=9.8, h=9.0, sponge=sponge)
    loc.add('lamp_post', x=-10.0, D=9.0)
    loc.add('flowers', x=8.0, D=8.4, n=5, w=3.0)
    return loc


def avenue(s, t0, seed=2406):
    loc = s.location(t0, name='the avenue to the Clock Tower', sky='day', ground='city', seed=seed, fireflies=False)
    loc.add('skyline', D=44)
    loc.add('sidewalk', D0=2.0, D1=9.4)
    loc.add('road', D0=9.4, D1=13.4)
    for i, x in enumerate(range(-30, 70, 11)):
        loc.add('building', x=float(x), D=15.6, w=9.0, h=9.0 + (i % 4) * 2.5,
                col=[(220, 170, 130), (150, 180, 220), (230, 210, 150), (180, 160, 210)][i % 4], awning=(80, 160, 220) if i % 3 == 0 else None)
    loc.add('hydrant', x=10.0, D=8.4)
    loc.add('clock_tower', x=46.0, D=22.0, scale=2.6, hour=11)
    return loc


def gear_room(s, t0, seed=2407, spin=None):
    loc = s.location(t0, name='inside the clock tower - gear room', sky='day', ground='jungle', seed=seed, far_trees=False,
                     fireflies=False)
    loc.add('gear_room', D=12.0, spin=spin or [])
    loc.add('soil_floor', x0=-60.0, x1=60.0, D0=1.0, D1=12.0)
    loc.add('wood_stairs', x0=-1.0, x1=9.0, D=9.0, top=5.0, n=12)
    return loc


def clock_top(s, t0, seed=2408, hands=None, dirty=None):
    loc = s.location(t0, name='top of the Clock Tower', sky='day', ground='city', seed=seed, far_trees=False, fireflies=False)
    loc.add('city_below')
    loc.add('skyline', D=80)
    e = loc.add('clock_face', x=0.0, D=10.0, R=4.4, hands=hands or [(0.0, 40.0)], dirty=dirty)
    loc.add('tower_ledge', D=9.0)
    return loc


def parade_street(s, t0, seed=2409):
    loc = s.location(t0, name='parade street at the Clock Tower', sky='day', ground='city', seed=seed, fireflies=False)
    loc.add('skyline', D=44)
    loc.add('sidewalk', D0=2.0, D1=12.0)
    loc.add('clock_tower', x=0.0, D=20.0, scale=2.2, hour=12)
    loc.add('bunting', points=[(-14.0, 11.0), (-4.0, 11.0), (6.0, 11.0), (16.0, 11.0)])
    loc.add('balloons', x=-9.0, D=11.0, n=6)
    loc.add('balloons', x=9.0, D=11.4, n=6)
    loc.add('stage', x=0.0, D=11.6)
    loc.add('confetti_rain', x0=-12.0, x1=12.0, D=9.0, on=[(TH + 2.0, END)])
    return loc


def hang_on_hand(s, K, e, t0, t1, step=0.5):
    """Kip hangs from his scarf, which is caught on the minute hand tip (follows the moving hand)"""
    t = t0
    x, D, h = clock_hand_tip(e, t)
    place(K, t, x, D - 0.25, h - 1.45)
    K.no_shadow(t0, t1)
    K.gesture(t0, t1, 'hold_up')
    while t < t1 - 1e-6:
        tn = min(t1, t + step)
        x1, D1, h1 = clock_hand_tip(e, tn)
        K.slide(t, tn, (x1, D1 - 0.25))
        K.rise(t, tn, clock_hand_tip(e, t)[2] - 1.45, h1 - 1.45)
        t = tn

    def f(tt):
        x, D, h = clock_hand_tip(e, tt)
        return (x, D - 0.2, h - 0.62)
    s.props.append((t0, t1, 'scarf_red', f, 1.1, 0))


# ============================================================================= A: the gondola (hook)
def part_a(s, B, K):
    t = TA
    BX, KX = -4.0, -1.2
    gondola_view(s, t, clean=[(t + 0.6, t + 2.2, -2, -1), (t + 2.2, t + 3.4, -1, -1), (t + 3.6, t + 5.0, -2, -2)])
    s.title_banner(t + 0.4, t + 4.0, "Don't Look Down!", icon='star')
    place(B, t, BX, RD)
    place(K, t, KX, RD)
    for a in (B, K):
        a.no_shadow(t, TFL)
    B.face(t, 0.0, back=True)
    B.hold(t, TA2 + 2.0, 'squeegee', 'R')
    B.gesture(t + 0.4, t + 2.4, 'wave', hand='R')
    squeak(s, t + 0.6)
    squeak(s, t + 1.6)
    K.hold(t, t + 3.0, 'sponge', 'R')
    K.gesture(t + 2.0, t + 3.2, 'wave', hand='R')
    s.sfx(t + 2.2, 'squelch', 0.5)
    F(K, t, 'grin', 'wide', 'up')
    R(s, t, -6.6, 1.6, 9.0, -1.0, 2.9)
    # Kip blows soap bubbles - one floats down past the gondola
    K.hold(t + 3.2, t + 6.4, 'wand', 'R')
    K.face(t + 3.2, 0.3)
    K.gesture(t + 3.2, t + 4.6, 'point', at='up')
    for j in range(5):
        x0 = KX + 0.3 + 0.1 * j
        move(s, 'soap_bubble', t + 3.4 + 0.25 * j, t + 7.4 + 0.25 * j, [(x0, RD - 0.2, 1.2), (x0 + 0.8, RD - 0.3, 2.6 + 0.3 * j),
                                                                       (x0 + 1.6, RD - 0.3, 4.0 + 0.4 * j)], scale=2.0)
    s.sfx(t + 3.5, 'bloop', 0.5)
    s.sfx(t + 3.9, 'bloop', 0.4)
    F(K, t + 3.4, 'o', 'happy', 'up')
    F(K, t + 4.8, 'grin', 'wide', 'up', 'sparkle', 1.0)
    S(s, t + 3.2, ['kip'], 'close')
    move(s, 'soap_bubble', t + 5.0, t + 8.0, [(KX - 0.6, RD - 0.3, 1.8), (BX + 0.8, RD - 0.4, 0.8), (BX + 0.4, RD - 0.6, -3.0)], scale=2.4)
    B.face(t + 5.0, 0.2)
    B.look_at(t + 5.4, t + 8.0, (BX + 0.6, RD - 0.6, -2.0))
    F(B, t + 5.2, 'smile', 'open', 'up')
    S(s, t + 5.0, ['bongo'], 'medium')
    # ...he LOOKS DOWN - FEAR PUFF, knees knocking
    fear(s, B, t + 6.6, 1.8)
    R(s, t + 6.6, -7.0, 3.0, 10.0, -6.0, 3.0)
    S(s, t + 7.8, ['bongo'], 'close')
    K.laugh(t + 8.2, t + 9.4)
    s.sfx(t + 8.3, 'giggle', 0.6)
    K.walk(t + 9.0, t + 9.8, (BX + 1.0, RD))
    K.gesture(t + 9.8, t + 10.8, 'pat')
    B.gesture(t + 9.6, t + 11.0, 'hug')
    F(B, t + 9.8, 'wavy', 'open', 'sad')
    S(s, t + 9.4, ['bongo', 'kip'], 'medium')
    # a paper poster flies in and sticks on the glass: CLOCK PARADE 12:00 (the goal)
    move(s, 'parade_flyer', t + 10.8, t + 12.0, [(6.0, 9.0, 5.0), (2.0, 9.3, 3.0), (0.0, 9.45, 1.4)], scale=3.2)
    s.prop('parade_flyer', t + 12.0, TFL, 0.0, 9.45, 1.4, scale=3.2)
    s.sfx(t + 10.9, 'flutter', 0.7)
    s.sfx(t + 12.0, 'splat', 0.5)
    K.walk(t + 11.6, t + 12.6, (-0.9, RD))
    K.gesture(t + 12.8, t + 14.0, 'point', at=(0.0, 9.45, 2.0))
    F(K, t + 12.8, 'grin', 'wide', 'up', '!', 1.0)
    s.sfx(t + 13.0, 'ding', 0.8)
    R(s, t + 12.4, -1.8, 1.9, 9.4, 1.0, 3.4)
    # Kip points at the Clock Tower far away - so tall! Bongo gulps
    K.face(t + 14.4, 0.8)
    K.gesture(t + 14.6, t + 16.6, 'point', at=(34.0, 60.0, 16.0))
    R(s, t + 14.6, -4.0, 16.0, 14.0, -1.0, 8.0)
    s.sfx(t + 16.4, 'gulp', 0.8)
    F(B, t + 16.4, 'wavy', 'wide', 'sad', 'sweat', 1.4)
    S(s, t + 16.4, ['bongo'], 'close')
    dip(s, TFL)


def part_flash(s, B, K):
    t = TFL
    flash_clock(s, t)
    e = dict(x=0.0, D=10.0, R=4.4, hands=[(0.0, 59.0)])
    hang_on_hand(s, K, e, t, TA2)
    F(K, t, 'wow', 'wide', 'up')
    place(B, t, -1.4, 9.7, 6.0)
    B.climb(t, TA2, 6.0, 6.5)
    B.no_shadow(t, TA2)
    s.sfx(t + 0.3, 'tick', 0.8)
    s.sfx(t + 1.3, 'tick', 0.8)
    R(s, t, -4.6, 4.6, 10.4, 4.0, 11.0)
    dip(s, TA2)


def part_a2(s, B, K):
    t = TA2
    BX, KX = -4.0, -1.2
    gondola_view(s, t, seed=2410, sway=[(t + 2.0, t + 7.0, 1.0)], scroll=[(t + 10.4, TB - 0.4, 6.5)])
    place(B, t, BX, RD)
    place(K, t, KX, RD)
    for a in (B, K):
        a.no_shadow(t, TB)
    B.face(t, 0.3)
    K.face(t, -0.3)
    K.hold(t, t + 2.6, 'sponge', 'R')
    K.gesture(t + 0.2, t + 1.6, 'hold_up')
    F(K, t + 0.2, 'grin', 'wide', 'up')
    S(s, t, ['kip', 'bongo'], 'medium')
    # WHOOSH - a gust, the gondola swings, the sponge flies out of Kip's paw... and falls 50 floors
    s.sfx(t + 2.0, 'wind', 0.9)
    s.sfx(t + 2.2, 'whoosh', 0.7)
    for a in (B, K):
        a.mode(t + 2.0, t + 4.4, 'tremble')
    move(s, 'sponge', t + 2.6, t + 3.6, [(KX + 0.3, RD - 0.1, 1.2), (1.6, RD - 0.2, 2.4), (3.0, RD - 0.4, 1.0)], scale=2.2)
    move(s, 'sponge', t + 3.6, t + 5.0, [(3.0, RD - 0.4, 1.0), (3.4, RD - 0.6, -9.0)], scale=2.2)
    F(K, t + 2.8, 'wow', 'wide', 'up', '!', 1.0)
    R(s, t + 2.2, -6.0, 5.0, 10.0, -2.0, 4.2)
    K.gesture(t + 3.2, t + 4.6, 'reach', at=(3.0, RD - 0.4, 0.6))
    s.sfx(t + 3.7, 'whoosh_down', 0.8)
    B.look_at(t + 4.4, t + 7.0, (3.2, RD - 0.6, -6.0))
    fear(s, B, t + 5.0, 1.8)
    R(s, t + 4.6, -6.0, 6.0, 11.0, -8.0, 2.6)
    S(s, t + 6.0, ['bongo'], 'close')
    # Kip: no problem - DOWN we go! (he pushes the big green button)
    K.gesture(t + 7.4, t + 8.8, 'point', at='down')
    F(K, t + 7.4, 'grin', 'wide', 'up', 'idea', 1.2)
    s.sfx(t + 7.5, 'ding', 0.7)
    S(s, t + 7.2, ['kip'], 'close')
    F(B, t + 8.8, 'wow', 'wide', 'up')
    B.shake_head(t + 8.8, t + 10.2)
    S(s, t + 8.8, ['bongo'], 'medium')
    s.sfx(t + 10.2, 'beep', 0.7)
    # the gondola races down the skyscraper - Bongo covers his eyes, Kip cheers
    td = t + 10.4
    s.sfx(td, 'whoosh_down', 0.9)
    s.sfx(td + 3.0, 'wind', 0.7)
    B.gesture(td, td + 6.0, 'cover_eyes')
    B.mode(td, td + 6.0, 'tremble')
    F(B, td, 'wavy', 'wide', 'sad')
    K.gesture(td + 0.4, td + 6.0, 'arms_up')
    K.jump(td + 1.0, 0.4, 0.4)
    F(K, td + 0.4, 'grin', 'wide', 'up', 'sparkle', 1.0)
    s.sfx(td + 1.0, 'tiny_cheer', 0.8)
    R(s, td, -7.0, 3.0, 10.0, -1.0, 4.0)
    S(s, td + 2.6, ['kip'], 'medium')
    S(s, td + 5.0, ['bongo'], 'close')
    B.gesture(td + 6.0, td + 8.0, 'hug')
    F(K, td + 8.4, 'grin', 'open', 'up')
    K.gesture(td + 8.4, td + 10.0, 'wave_both')
    R(s, td + 7.6, -7.0, 3.0, 10.0, -1.0, 4.0)
    S(s, td + 10.4, ['bongo', 'kip'], 'medium')
    dip(s, TB)


# ============================================================================= B: the street - bus chase
BUSD = 11.6
BUS = [(0.0, 4.0), (8.6, 4.0), (17.6, 40.0), (20.6, 40.0), (26.0, 74.0), (29.0, 74.0), (40.0, 112.0)]


def bus_x(t):
    u = t - TB
    if u <= BUS[0][0]:
        return BUS[0][1]
    for (a, xa), (b, xb) in zip(BUS, BUS[1:]):
        if a <= u < b:
            return lerp(xa, xb, (u - a) / (b - a))
    return BUS[-1][1]


def part_b(s, B, K, extras):
    t = TB
    street(s, t)
    s.props.append((t, TC, 'city_bus', lambda tt: (bus_x(tt), BUSD, 0.0), 1.0, 0))
    s.props.append((t, t + 34.0, 'sponge', lambda tt: (bus_x(tt) + 1.2, BUSD - 0.1, 3.12), 2.2, 0))
    # landing - THUMP - out of the gondola
    place(B, t, -11.6, 8.3)
    place(K, t, -9.4, 8.3)
    s.sfx(t + 0.2, 'thump', 0.9)
    s.shake(t + 0.2, 0.5, 0.25)
    B.leap(t + 0.8, t + 1.6, (-7.6, 7.4), 0.8)
    B.fall(t + 1.6, 1.4)
    K.hop(t + 1.0, t + 2.0, (-6.6, 7.0), height=0.5)
    R(s, t, -15.0, -4.0, 10.0, -0.4, 5.0)
    S(s, t + 1.8, ['bongo'], 'full')
    # where is the sponge? - on the roof of the CITY 24 bus!
    K.look_at(t + 2.6, t + 4.0, (8.0, BUSD, 3.0))
    K.gesture(t + 4.0, t + 5.4, 'point', at=(5.2, BUSD, 3.2))
    F(K, t + 4.0, 'grin', 'wide', 'up', '!', 1.0)
    s.sfx(t + 4.1, 'ding', 0.8)
    S(s, t + 3.0, ['kip'], 'medium')
    R(s, t + 4.6, 1.8, 8.4, 12.0, 1.4, 4.8)
    B.walk(t + 6.0, t + 8.4, (-2.4, 8.2))
    K.walk(t + 6.0, t + 8.4, (-1.0, 8.0))
    S(s, t + 6.0, ['bongo', 'kip'], 'full')
    # ding ding - the bus drives off!
    s.sfx(t + 8.2, 'cablebell', 0.8)
    s.sfx(t + 8.6, 'chug', 0.8)
    F(B, t + 8.8, 'wow', 'wide', 'up', '!', 1.0)
    R(s, t + 8.6, -4.0, 14.0, 13.0, -0.4, 5.6, move=1.0)
    # Kip hops onto Bongo's head - CHASE (knuckle gallop)
    K.leap(t + 9.0, t + 9.6, (-2.4, 8.15), 2.4)
    attach(K, t + 9.6, t + 21.0, B, dx=0.0, dD=-0.05, h=2.0)
    K.hop(t + 21.0, t + 21.8, (37.6, 9.0), height=0.6)
    K.rise(t + 21.0, t + 21.8, 2.0, 0.0)
    K.laugh(t + 21.8, t + 22.6)
    K.leap(t + 22.6, t + 23.2, (36.2, 9.35), 2.2)
    K.rise(t + 22.6, t + 23.2, 0.0, 2.0)
    attach(K, t + 23.2, t + 31.0, B, dx=0.0, dD=-0.05, h=2.0)
    B.sprint(t + 9.6, t + 19.2, (33.6, 9.4))
    s.sfx(t + 10.0, 'whoosh', 0.6)
    F(K, t + 10.0, 'grin', 'wide', 'angry')
    K.gesture(t + 10.0, t + 19.0, 'point', at='right')
    S(s, t + 10.4, ['bongo'], 'full', move=1.0)
    R(s, t + 13.4, 18.0, 44.0, 14.0, -0.4, 6.4, move=2.0)
    S(s, t + 16.2, ['bongo', 'kip'], 'medium', move=1.0)
    # the bus stops... he is almost there... it leaves again - FACE-PLANT
    s.sfx(t + 17.6, 'brake', 0.6)
    F(B, t + 19.2, 'grin', 'wide', 'up')
    B.gesture(t + 19.2, t + 20.6, 'reach', at=(36.0, BUSD, 1.5))
    s.sfx(t + 20.4, 'cablebell', 0.7)
    B.sprint(t + 20.4, t + 21.2, (36.2, 9.4))
    B.fall(t + 21.2, 1.6)
    s.sfx(t + 21.3, 'thump', 0.8)
    F(B, t + 21.4, 'wavy', 'dizzy', 'up', 'stars', 1.4)
    R(s, t + 19.0, 28.0, 44.0, 12.6, -0.4, 5.6)
    S(s, t + 21.4, ['bongo'], 'close')
    # up again - faster! second stop: he jumps on the back bumper
    B.sprint(t + 23.2, t + 28.2, (68.0, 9.5))
    s.sfx(t + 23.4, 'whoosh', 0.6)
    S(s, t + 23.2, ['bongo'], 'full', move=1.0)
    R(s, t + 26.0, 58.0, 80.0, 13.6, -0.4, 6.0, move=1.0)
    B.leap(t + 28.4, t + 29.0, (bus_x(t + 29.0) - 5.4, BUSD - 0.25), 0.8)
    B.ride(t + 29.0, t + 40.0, (112.0 - 5.4, BUSD - 0.25))
    B.gesture(t + 29.0, t + 40.0, 'arms_up')
    B.no_shadow(t + 29.0, t + 40.2)
    F(B, t + 29.2, 'grin', 'wide', 'up')
    s.sfx(t + 29.0, 'chug', 0.8)
    R(s, t + 29.0, 62.0, 84.0, 13.6, -0.4, 6.0, move=3.0)
    # Kip climbs onto the roof and grabs the sponge
    x31 = bus_x(t + 31.8)
    K.leap(t + 31.0, t + 31.8, (x31 + 0.4, BUSD - 0.05), 1.0)
    K.rise(t + 31.0, t + 31.8, 2.0, 3.1)
    K.ride(t + 31.8, t + 40.0, (112.0 + 0.4, BUSD - 0.05))
    K.no_shadow(t + 31.0, t + 41.0)
    S(s, t + 31.6, ['kip'], 'full')
    K.hold(t + 34.0, t + 40.2, 'sponge', 'R')
    K.gesture(t + 34.4, t + 36.0, 'hold_up')
    F(K, t + 34.2, 'grin', 'wide', 'up', 'sparkle', 1.2)
    s.sfx(t + 34.4, 'tiny_cheer', 0.8)
    S(s, t + 34.2, ['kip'], 'close', move=0.6)
    R(s, t + 36.4, 88.0, 110.0, 14.0, -0.4, 6.4, move=2.0)
    # SCREECH - brakes at the park: the sponge flies off... Kip lands on Bongo's head
    tb = t + 40.0
    s.sfx(tb, 'brake', 1.0)
    s.shake(tb, 0.4, 0.3)
    move(s, 'sponge', tb + 0.2, tb + 1.6, [(112.4, BUSD - 0.1, 4.0), (120.0, 10.0, 8.0), (130.0, 9.0, 4.0)], scale=2.2)
    s.sfx(tb + 0.3, 'whoosh_up', 0.8)
    B.leap(tb + 0.1, tb + 0.8, (107.2, 9.2), 0.6)
    B.rise(tb + 0.1, tb + 0.8, 0.0, 0.0)
    K.leap(tb + 0.2, tb + 1.2, (107.2, 9.15), 1.4)
    K.rise(tb + 0.2, tb + 1.2, 3.1, 2.0)
    attach(K, tb + 1.2, TC, B, dx=0.0, dD=-0.05, h=2.0)
    F(K, tb + 0.4, 'wow', 'wide', 'up', '!', 1.0)
    F(B, tb + 1.4, 'wow', 'wide', 'up')
    R(s, tb, 100.0, 124.0, 14.0, -0.4, 8.0)
    B.look_at(tb + 1.6, tb + 3.6, (130.0, 9.0, 3.0))
    S(s, tb + 2.4, ['bongo', 'kip'], 'medium')
    B.sprint(tb + 4.0, TC - 0.2, (122.0, 9.0))
    dip(s, TC)


# ============================================================================= C: the park fountain
def part_c(s, B, K):
    t = TC
    park(s, t, fly=t + 22.0)
    move(s, 'sponge', t, t + 1.4, [(-12.0, 9.0, 7.0), (-4.0, 9.8, 4.0), (0.7, 10.3, 0.15)], scale=2.2)
    s.float_item('sponge', t + 1.4, t + 12.0, (0.7, 10.3), (1.0, 10.4), scale=2.2, h=0.05, bob=0.04, rock=0.1)
    s.sfx(t + 1.4, 'splash', 0.8)
    place(B, t, -14.0, 8.6)
    attach(K, t, t + 3.4, B, dx=0.0, dD=-0.05, h=2.0)
    B.sprint(t, t + 3.0, (-2.8, 9.2))
    R(s, t, -12.0, 4.0, 11.6, -0.4, 4.6)
    K.hop(t + 3.4, t + 4.2, (-1.8, 8.9), height=0.6)
    K.rise(t + 3.4, t + 4.2, 2.0, 0.0)
    S(s, t + 4.2, ['bongo', 'kip'], 'full')
    # Kip tries a stick - too short
    K.hold(t + 4.6, t + 7.4, 'stick', 'R')
    K.gesture(t + 4.8, t + 7.0, 'reach', at=(0.8, 10.3, 0.3))
    F(K, t + 6.0, 'frown', 'wide', 'sad', 'sweat', 1.2)
    R(s, t + 4.8, -3.6, 2.6, 10.2, -0.4, 2.6)
    # Bongo holds Kip UPSIDE DOWN over the water by his feet
    F(B, t + 7.2, 'grin', 'wide', 'up', 'idea', 1.2)
    s.sfx(t + 7.3, 'ding', 0.7)
    S(s, t + 7.2, ['bongo'], 'medium')
    attach(K, t + 8.4, t + 13.0, B, dx=1.35, dD=0.45, h=1.0, sit=False)
    K.mode(t + 8.4, t + 13.0, 'upside')
    K.ok_water = [(t + 8.0, t + 30.0)]
    B.gesture(t + 8.4, t + 13.0, 'reach', at=(1.0, 10.3, 1.4))
    K.gesture(t + 9.0, t + 12.4, 'reach', at=(0.9, 10.35, 0.0))
    F(K, t + 9.0, 'grin', 'wide', 'up')
    R(s, t + 8.6, -3.6, 3.6, 10.6, -0.4, 3.0)
    # a pigeon swoops down and steals the 'cake'
    move(s, 'pigeon', t + 10.4, t + 12.0, [(6.0, 10.0, 5.0), (1.4, 10.3, 0.6)], scale=2.0, var=1)
    move(s, 'pigeon', t + 12.0, t + 15.0, [(1.4, 10.3, 0.6), (8.0, 11.0, 5.0), (18.0, 12.0, 9.0)], scale=2.0, var=1)
    move(s, 'sponge', t + 12.0, t + 15.0, [(1.2, 10.25, 0.4), (7.8, 10.95, 4.8), (17.8, 11.95, 8.8)], scale=2.2)
    s.sfx(t + 10.6, 'flutter', 0.8)
    s.sfx(t + 12.0, 'coo', 0.8)
    F(K, t + 12.0, 'wow', 'wide', 'up', '!', 1.0)
    S(s, t + 11.6, ['kip'], 'close')
    # Bongo lunges after it... SPLASH into the fountain (Kip ends up on his head)
    B.leap(t + 13.0, t + 13.8, (0.2, 10.3), 0.6)
    B.ok_water = [(t + 13.0, t + 20.0)]
    B.mode(t + 13.8, t + 19.0, 'swim')
    attach(K, t + 13.8, t + 19.6, B, dx=0.0, dD=-0.05, h=1.4)
    s.sfx(t + 13.8, 'splash', 1.0)
    s.prop('splash', t + 13.8, t + 14.8, 0.2, 10.2, 0.6, scale=3.0)
    s.shake(t + 13.8, 0.3, 0.25)
    F(B, t + 14.0, 'wavy', 'closed', 'sad')
    R(s, t + 13.6, -4.0, 4.0, 11.4, -0.4, 3.8)
    B.shiver(t + 15.4, t + 17.0)
    F(B, t + 15.6, 'frown', 'open', 'sad', 'sweat', 1.2)
    K.laugh(t + 16.0, t + 17.4)
    s.sfx(t + 16.1, 'giggle', 0.7)
    S(s, t + 15.4, ['bongo', 'kip'], 'medium')
    B.laugh(t + 17.6, t + 18.8)
    # out of the water - shake - the pigeons fly off to the river
    B.leap(t + 19.0, t + 19.8, (-3.4, 8.6), 0.6)
    attach(K, t + 19.6, TD, B, dx=0.0, dD=-0.05, h=2.0)
    B.shiver(t + 20.0, t + 21.4)
    s.sfx(t + 20.0, 'drip', 0.7)
    S(s, t + 19.8, ['bongo'], 'full')
    s.sfx(t + 22.0, 'flutter', 0.8)
    K.gesture(t + 22.4, t + 24.0, 'point', at=(20.0, 12.0, 6.0))
    F(K, t + 22.4, 'grin', 'wide', 'angry', '!', 1.0)
    R(s, t + 22.0, -6.0, 10.0, 12.0, -0.4, 6.0)
    B.sprint(t + 24.6, TD - 0.4, (16.0, 8.8))
    S(s, t + 24.6, ['bongo'], 'full', move=1.4)
    R(s, t + 30.0, 2.0, 18.0, 11.6, -0.4, 5.0, move=2.0)
    dip(s, TD)


# ============================================================================= D: the river bridge tower
TWX, TWD = 2.0, 9.8


def part_d(s, B, K, M):
    t = TD
    riverbank(s, t, sponge=(t + 4.0, t + 27.0))
    move(s, 'pigeon', t, t + 4.0, [(-14.0, 11.0, 10.0), (-4.0, 10.6, 10.4), (TWX + 0.9, TWD, 9.4)], scale=2.0, var=1)
    move(s, 'pigeon', t + 4.0, t + 7.0, [(TWX + 0.9, TWD, 9.4), (14.0, 14.0, 12.0)], scale=2.0, var=1)
    move(s, 'sponge', t, t + 4.0, [(-14.0, 10.95, 9.7), (-4.0, 10.55, 10.1), (TWX + 0.9, TWD - 0.05, 9.1)], scale=2.2)
    s.sfx(t + 0.4, 'flutter', 0.7)
    s.sfx(t + 4.0, 'coo', 0.7)
    R(s, t, -8.0, 8.0, 11.0, 0.0, 12.0, move=2.0)
    place(B, t, -14.0, 8.8)
    attach(K, t, t + 5.2, B, dx=0.0, dD=-0.05, h=2.0)
    B.sprint(t + 1.0, t + 4.6, (0.2, 9.0))
    K.hop(t + 5.2, t + 5.8, (-1.0, 8.8), height=0.5)
    K.rise(t + 5.2, t + 5.8, 2.0, 0.0)
    B.look_at(t + 5.0, t + 7.0, (TWX, TWD, 9.0))
    K.look_at(t + 5.4, t + 7.0, (TWX, TWD, 9.0))
    S(s, t + 5.0, ['bongo', 'kip'], 'medium')
    s.sfx(t + 6.4, 'gulp', 0.8)
    F(B, t + 6.4, 'wavy', 'wide', 'sad', 'sweat', 1.2)
    # Bongo climbs the ladder... looks down... PUFF - back down
    B.walk(t + 7.4, t + 8.2, (TWX, TWD - 0.35))
    B.climb(t + 8.2, t + 12.2, 0.0, 2.6)
    B.no_shadow(t + 8.2, t + 16.6)
    s.sfx(t + 8.4, 'stair', 0.6)
    R(s, t + 8.2, -3.0, 7.0, 10.4, -0.4, 6.0)
    B.face(t + 12.4, 0.3)
    B.look_at(t + 12.4, t + 14.4, (TWX, TWD - 1.0, -1.0))
    fear(s, B, t + 12.6, 2.0)
    S(s, t + 12.8, ['bongo'], 'close')
    B.climb(t + 14.8, t + 16.4, 2.6, 0.0)
    B.walk(t + 16.6, t + 18.6, (-6.0, 8.5))
    B.face(t + 18.6, 0.0)
    B.sit(t + 18.8, t + 28.8)
    F(B, t + 18.8, 'frown', 'open', 'sad')
    S(s, t + 18.6, ['bongo'], 'medium')
    # tiny Kip zooms up the ladder, grabs the sponge, jumps into Bongo's arms
    K.walk(t + 20.0, t + 21.4, (TWX, TWD - 0.35))
    K.climb(t + 21.6, t + 25.6, 0.0, 8.7)
    K.no_shadow(t + 21.6, t + 31.0)
    s.sfx(t + 21.8, 'stair', 0.6)
    s.sfx(t + 23.4, 'stair', 0.6)
    R(s, t + 21.6, -3.0, 7.0, 10.4, -0.4, 11.0, move=3.0)
    K.face(t + 26.0, 0.0)
    K.hold(t + 27.0, t + 34.6, 'sponge', 'R')
    K.gesture(t + 27.0, t + 28.4, 'wave_both')
    F(K, t + 27.0, 'grin', 'wide', 'up', 'sparkle', 1.2)
    s.sfx(t + 27.1, 'tiny_cheer', 0.7)
    R(s, t + 26.4, -1.0, 5.0, 10.4, 6.8, 11.2)
    F(B, t + 28.0, 'wow', 'wide', 'up')
    B.gesture(t + 28.6, t + 33.0, 'carry')
    K.slide(t + 28.8, t + 30.4, (-5.6, 8.35))
    K.rise(t + 28.8, t + 30.4, 8.7, 1.2)
    K.carried_by(t + 30.4, t + 33.0, B)
    s.sfx(t + 29.0, 'whoosh_down', 0.7)
    s.sfx(t + 30.4, 'boing', 0.6)
    R(s, t + 28.8, -9.0, 4.0, 10.6, -0.4, 10.0)
    # Kip hugs his big friend
    K.gesture(t + 31.0, t + 33.0, 'hug')
    F(K, t + 31.0, 'grin', 'heart', 'up', 'heart', 1.4)
    F(B, t + 31.4, 'smile', 'open', 'sad')
    S(s, t + 31.0, ['bongo', 'kip'], 'close')
    K.walk(t + 33.2, t + 34.0, (-4.6, 8.2))
    K.gesture(t + 34.0, t + 35.4, 'offer', hand='R')
    s.on_actor('sponge', t + 35.0, END, B, dh=1.1, dx=0.6, scale=2.0)
    s.sfx(t + 34.4, 'aww', 0.6)
    S(s, t + 33.6, ['kip'], 'medium')
    # Mayor Moose gallops up: the parade - HURRY!
    place(M, t + 35.6, 14.0, 8.9)
    M.skip(t + 35.6, t + 38.6, (-2.2, 8.9))
    M.hold(t + 35.6, t + 43.0, 'parade_flyer', 'R')
    s.sfx(t + 35.8, 'step_heavy', 0.6)
    S(s, t + 37.0, ['mayor'], 'full')
    M.gesture(t + 38.8, t + 40.4, 'point', at='left')
    F(M, t + 38.8, 'wow', 'wide', 'up', '!', 1.2)
    F(B, t + 39.6, 'wow', 'wide', 'up')
    F(K, t + 39.6, 'wow', 'wide', 'up')
    S(s, t + 39.4, ['mayor', 'bongo'], 'medium')
    M.sit(t + 41.0, t + 43.6)
    K.leap(t + 41.4, t + 42.2, (-2.2, 8.85), 2.6)
    attach(K, t + 42.2, t + 43.6, M, dx=0.0, dD=-0.05, h=2.1)
    attach(K, t + 43.6, TE, M, dx=0.0, dD=-0.05, h=2.75)
    F(K, t + 42.4, 'grin', 'wide', 'up')
    S(s, t + 41.4, ['mayor', 'kip'], 'full')
    dip(s, TE)


# ============================================================================= E: the avenue - antler ride
def part_e(s, B, K, M):
    t = TE
    avenue(s, t)
    place(M, t, -22.0, 8.0)
    place(B, t, -24.0, 8.9)
    attach(K, t, TF, M, dx=0.0, dD=-0.05, h=2.75)
    M.skip(t, t + 7.0, (6.0, 8.0))
    M.leap(t + 7.0, t + 8.2, (13.6, 8.0), 1.6)
    M.skip(t + 8.2, t + 16.0, (36.0, 8.0))
    B.sprint(t, t + 16.0, (33.4, 8.9))
    s.sfx(t + 7.2, 'whoosh_up', 0.6)
    K.gesture(t + 1.0, t + 15.0, 'arms_up')
    F(K, t + 1.0, 'grin', 'wide', 'up')
    s.sfx(t + 2.0, 'tiny_cheer', 0.6)
    s.sfx(t + 4.0, 'horn', 0.5)
    R(s, t, -26.0, -10.0, 11.0, -0.4, 6.0, move=3.0)
    S(s, t + 3.0, ['mayor', 'kip'], 'full')
    R(s, t + 6.4, 2.0, 18.0, 11.0, -0.4, 6.0)
    S(s, t + 9.0, ['bongo'], 'full', move=1.2)
    S(s, t + 12.0, ['kip', 'mayor'], 'full')
    # the giant Clock Tower - Bongo looks UP - puff
    M.face(t + 16.0, 0.6)
    B.face(t + 16.0, 0.6)
    B.look_at(t + 16.4, t + 20.0, (46.0, 22.0, 20.0))
    R(s, t + 16.4, 28.0, 56.0, 22.0, -0.4, 26.0)
    fear(s, B, t + 19.0, 1.6, big=False)
    S(s, t + 19.0, ['bongo'], 'close')
    K.gesture(t + 21.0, t + 22.6, 'thumbs_up')
    F(K, t + 21.0, 'grin', 'open', 'up')
    S(s, t + 21.0, ['kip', 'mayor'], 'medium')
    dip(s, TF)


# ============================================================================= F: inside the tower - gear room + stairs
def step(k):
    return (-1.0 + k * 10.0 / 12, 9.0, k * 5.0 / 12)


def part_f(s, B, K, M):
    t = TF
    gear_room(s, t, spin=[(t + 22.0, t + 28.0, 4.0)])
    place(B, t, -12.0, 8.6)
    place(K, t, -10.6, 8.4)
    M.hide(t, TH)
    B.walk(t, t + 3.0, (-3.0, 8.7))
    K.skip(t, t + 2.6, (-2.0, 8.6))
    R(s, t, -12.0, 8.0, 12.0, -0.4, 9.0)
    for k in range(4):
        s.sfx(t + 0.5 + 0.9 * k, 'tick', 0.5)
    B.look_at(t + 3.2, t + 6.0, (2.6, 12.0, 6.0))
    F(B, t + 3.4, 'o', 'wide', 'up')
    S(s, t + 3.4, ['bongo'], 'medium')
    # Kip skips up the stairs, Bongo climbs carefully, step by step
    def up(a, t0, k0, k1, dur, how='walk'):
        for k in range(k0, k1):
            ta = t0 + (k - k0) * dur
            x, D, h = step(k + 1)
            getattr(a, how)(ta, ta + dur, (x, D))
            a.rise(ta, ta + dur, step(k)[2], h)
    K.walk(t + 5.0, t + 5.6, (step(0)[0], 9.0))
    up(K, t + 5.6, 0, 12, 0.45, 'skip')
    K.no_shadow(t + 5.6, TG)
    for k in range(4):
        s.sfx(t + 5.8 + 1.2 * k, 'stair', 0.5)
    B.walk(t + 6.0, t + 7.0, (step(0)[0], 9.0))
    up(B, t + 7.0, 0, 6, 1.2)
    B.no_shadow(t + 7.0, TG)
    S(s, t + 6.0, ['kip'], 'full', move=1.0)
    S(s, t + 8.6, ['bongo'], 'full')
    K.face(t + 11.0, -0.6)
    K.gesture(t + 11.0, t + 12.6, 'come_here')
    F(K, t + 11.0, 'grin', 'wide', 'up')
    S(s, t + 11.0, ['kip'], 'medium')
    # halfway up he looks down - puff
    B.look_at(t + 14.4, t + 16.0, (2.0, 8.6, -1.0))
    fear(s, B, t + 14.6, 1.6)
    S(s, t + 14.6, ['bongo'], 'close')
    up(B, t + 17.0, 6, 9, 1.0)
    S(s, t + 17.4, ['bongo', 'kip'], 'full')
    # BONG! the quarter chime, the gears whirr - Bongo jumps into tiny Kip's arms
    s.sfx(t + 21.6, 'bell_big', 0.9)
    s.sfx(t + 22.0, 'whoosh', 0.6)
    for k in range(10):
        s.sfx(t + 22.0 + 0.3 * k, 'tick', 0.6)
    F(B, t + 21.8, 'wow', 'wide', 'up', '!', 0.8)
    xk, Dk, hk = step(9)
    xs, Ds, hs = step(12)
    B.leap(t + 22.4, t + 23.2, (xk, Dk), 1.2)
    B.carried_by(t + 23.2, t + 26.4, K, dx=0.0, dD=-0.05, h=0.7)
    K.walk(t + 21.0, t + 22.6, (xk, Dk))
    K.rise(t + 21.0, t + 22.6, hs, hk)
    K.gesture(t + 23.0, t + 26.4, 'carry')
    K.squash(t + 23.2, 0.55, 1.6)
    s.sfx(t + 23.2, 'thump', 0.8)
    F(K, t + 23.3, 'wavy', 'wide', 'up', 'sweat', 1.4)
    F(B, t + 23.6, 'innocent', 'wide', 'up')
    R(s, t + 22.2, xk - 4.0, xk + 4.0, 10.0, hk - 0.5, hk + 4.6)
    S(s, t + 24.6, ['kip', 'bongo'], 'medium')
    B.laugh(t + 26.6, t + 27.8)
    K.laugh(t + 26.6, t + 27.8)
    s.sfx(t + 26.7, 'giggle', 0.7)
    B.walk(t + 26.6, t + 27.0, (xk - 0.6, Dk))
    up(B, t + 28.0, 9, 12, 0.8)
    up(K, t + 28.4, 9, 12, 0.6, 'skip')
    S(s, t + 28.0, ['bongo', 'kip'], 'full', move=1.0)
    # the little door to the top - wind whistles in
    s.sfx(t + 32.6, 'creak', 0.8)
    s.sfx(t + 33.2, 'wind', 0.7)
    K.face(t + 33.0, 0.8)
    B.gesture(t + 33.4, t + 35.4, 'cover_eyes')
    B.mode(t + 33.4, t + 35.4, 'tremble')
    S(s, t + 33.0, ['bongo'], 'medium')
    K.gesture(t + 36.0, t + 38.0, 'reach', at='bongo')
    F(K, t + 36.0, 'smile', 'open', 'up', 'heart', 1.2)
    S(s, t + 36.0, ['kip', 'bongo'], 'medium')
    F(B, t + 38.2, 'smile', 'open', 'up')
    B.nod(t + 38.4, t + 39.6)
    dip(s, TG)


# ============================================================================= G: the top of the Clock Tower
LD = 9.4                # depth on the ledge / climbing the clock face


def part_g(s, B, K, M):
    t = TG
    t_catch = t + 38.6          # Kip grabs the scarf on the minute hand
    t_save = t + 150.0          # Bongo reaches Kip
    t_noon = t + 156.0          # 12:00 - DONG
    hands = [(t, 40.0), (t_catch, 45.0), (t_save, 58.9), (t_noon, 60.0)]
    clock_top(s, t, hands=hands, dirty=(t + 8.0, t_noon - 1.0))
    e = dict(x=0.0, D=10.0, R=4.4, hands=hands)
    place(B, t, -6.6, LD)
    place(K, t, -5.0, LD)
    B.walk(t, t + 2.6, (-3.4, LD))
    K.skip(t, t + 2.2, (-1.6, LD))
    B.mode(t, t + 3.0, 'tremble')
    F(B, t, 'wavy', 'wide', 'sad', 'sweat', 1.4)
    R(s, t, -9.0, 9.0, 12.0, -2.0, 11.0)
    S(s, t + 3.0, ['bongo', 'kip'], 'medium')
    # setting up (calm moment - mid SUBSCRIBE), then cleaning: Kip on Bongo's shoulders scrubs, Bongo squeegees
    s.subscribe(t + 6.0, 'bongo')
    K.hop(t + 6.0, t + 6.8, (-3.4, LD - 0.05), height=1.6)
    attach(K, t + 6.8, t_catch - 0.6, B, dx=0.0, dD=-0.05, h=2.05)
    B.face(t + 7.0, 0.0, back=True)
    K.face(t + 7.0, 0.0, back=True)
    B.hold(t + 7.0, t_catch, 'squeegee', 'R')
    K.hold(t + 7.0, t_catch - 1.0, 'sponge', 'R')
    for k in range(6):
        ta = t + 8.0 + 4.6 * k
        B.gesture(ta, ta + 2.0, 'wave', hand='R')
        K.gesture(ta + 1.6, ta + 3.6, 'wave', hand='R')
        squeak(s, ta + 0.3)
        s.sfx(ta + 1.8, 'squelch', 0.4)
        B.slide(ta + 3.6, ta + 4.6, (-3.4 + 0.5 * ((k + 1) % 3), LD))
    R(s, t + 8.0, -6.0, 3.0, 11.0, -0.6, 4.4)
    S(s, t + 13.0, ['kip'], 'medium')
    R(s, t + 17.0, -6.0, 6.0, 11.4, -0.6, 10.6)
    S(s, t + 21.6, ['bongo'], 'medium')
    B.face(t + 25.0, 0.3)
    F(B, t + 25.2, 'smile', 'open', 'up')
    K.face(t + 25.0, 0.3)
    F(K, t + 25.2, 'grin', 'wide', 'up', 'notes', 1.4)
    S(s, t + 25.0, ['bongo', 'kip'], 'medium')
    B.face(t + 28.0, 0.0, back=True)
    K.face(t + 28.0, 0.0, back=True)
    R(s, t + 30.0, -6.0, 3.0, 11.0, -0.6, 4.4)
    # a GUST - Kip's scarf flies off and catches on the minute hand - Kip jumps after it and hangs on
    s.sfx(t + 36.2, 'wind', 1.0)
    s.sfx(t + 36.4, 'whoosh', 0.8)
    K.sp['scarf_off'] = [(t + 36.4, END)]
    tip = clock_hand_tip(e, t_catch)
    move(s, 'scarf_red', t + 36.4, t_catch, [(-3.4, LD - 0.1, 3.0), (-4.6, 9.8, 4.6), (tip[0], tip[1] - 0.2, tip[2] - 0.62)], scale=1.1)
    F(K, t + 36.6, 'wow', 'wide', 'up', '!', 1.0)
    S(s, t + 36.4, ['kip'], 'close')
    K.leap(t_catch - 0.6, t_catch, (tip[0], tip[1] - 0.25), 1.0)
    K.rise(t_catch - 0.6, t_catch, 2.05, tip[2] - 1.45)
    hang_on_hand(s, K, e, t_catch, t_save)
    R(s, t_catch - 0.6, -7.0, 3.0, 11.4, -0.6, 7.6)
    F(B, t_catch + 0.4, 'wow', 'wide', 'up', '!', 1.2)
    B.face(t_catch + 0.2, -0.3)
    B.look_at(t_catch + 0.4, t_catch + 6.0, 'kip')
    B.gesture(t_catch + 1.0, t_catch + 3.0, 'reach', at='kip')
    B.jump(t_catch + 3.4, 0.6, 0.6)
    s.sfx(t_catch + 3.4, 'boing', 0.6)
    F(K, t_catch + 2.0, 'wow', 'wide', 'sad', 'sweat', 1.4)
    S(s, t_catch + 2.0, ['kip'], 'close')
    S(s, t_catch + 4.4, ['bongo'], 'medium')
    # the hand creeps higher... Bongo looks down: PUFF - he covers his eyes
    B.look_at(t_catch + 8.0, t_catch + 10.0, (-3.0, 7.0, -4.0))
    fear(s, B, t_catch + 8.2, 2.2)
    R(s, t_catch + 8.0, -8.0, 4.0, 12.0, -6.0, 5.0)
    B.gesture(t_catch + 10.6, t_catch + 14.0, 'cover_eyes')
    S(s, t_catch + 10.6, ['bongo'], 'close')
    for k in range(6):
        s.sfx(t_catch + 11.0 + 1.0 * k, 'tick', 0.7)
    R(s, t_catch + 14.0, -6.0, 3.0, 11.0, 1.0, 8.6)
    F(K, t_catch + 15.0, 'cry', 'wide', 'sad', 'sweat', 1.6)
    S(s, t_catch + 17.0, ['kip'], 'close')
    # Bongo peeks through his fingers... sees his little friend... takes a DEEP breath
    B.gesture(t_catch + 19.0, t_catch + 21.0, 'cover_eyes')
    F(B, t_catch + 21.2, 'frown', 'wide', 'sad')
    B.look_at(t_catch + 21.2, t_catch + 26.0, 'kip')
    S(s, t_catch + 21.0, ['bongo'], 'close')
    F(B, t_catch + 24.6, 'flat', 'open', 'angry')
    s.sfx(t_catch + 25.0, 'inhale', 0.9)
    B.squash(t_catch + 25.0, 1.08, 1.0)
    B.gesture(t_catch + 26.4, t_catch + 27.8, 'clap')
    s.sfx(t_catch + 26.6, 'thump', 0.5)
    F(B, t_catch + 26.4, 'grin', 'wide', 'angry', 'sparkle', 1.2)
    S(s, t_catch + 24.4, ['bongo'], 'medium')
    S(s, t_catch + 27.6, ['bongo', 'kip'], 'full')
    # he CLIMBS the clock face (the numbers are his steps)
    tc0 = t_catch + 30.0
    B.walk(tc0 - 1.4, tc0, (-3.6, LD + 0.45))
    pts = []
    tt = tc0
    hb = 0.0
    while tt < t_save - 0.01:
        tn = min(t_save, tt + 4.0)
        kx, kD, kh = clock_hand_tip(e, tn)
        target_h = clamp((tn - tc0) / (t_save - tc0)) * (kh - 1.45 - 2.2)
        x_to = lerp(-3.6, kx - 0.2, clamp((tn - tc0) / (t_save - tc0)))
        B.slide(tt, tn, (x_to, LD + 0.45))
        B.climb(tt, tn, hb, target_h)
        hb = target_h
        tt = tn
    B.no_shadow(tc0, t_save + 30.0)
    s.sfx(tc0 + 0.4, 'stair', 0.6)
    R(s, tc0, -7.0, 4.0, 12.0, -0.6, 11.0, move=2.0)
    S(s, tc0 + 6.0, ['bongo'], 'full', move=1.0)
    S(s, tc0 + 12.0, ['kip'], 'medium')
    # halfway: he looks down - PUFF... then shakes his head: NO! and keeps climbing
    B.face(tc0 + 17.0, 0.3)
    fear(s, B, tc0 + 17.4, 1.6)
    S(s, tc0 + 17.4, ['bongo'], 'close')
    B.shake_head(tc0 + 19.4, tc0 + 21.0)
    F(B, tc0 + 19.4, 'frown', 'wide', 'angry')
    s.sfx(tc0 + 19.6, 'whoosh', 0.5)
    F(B, tc0 + 21.4, 'grin', 'wide', 'angry', 'sparkle', 1.2)
    S(s, tc0 + 21.2, ['bongo'], 'medium', move=0.8)
    B.face(tc0 + 23.0, 0.0, back=True)
    R(s, tc0 + 25.0, -6.0, 4.0, 12.0, 1.0, 11.0, move=2.0)
    # another gust - he holds on tight
    s.sfx(tc0 + 32.0, 'wind', 1.0)
    B.mode(tc0 + 32.0, tc0 + 35.0, 'tremble')
    F(K, tc0 + 32.2, 'wow', 'wide', 'sad', 'sweat', 1.2)
    S(s, tc0 + 32.0, ['kip', 'bongo'], 'full')
    F(K, tc0 + 40.0, 'grin', 'wide', 'up')
    K.gesture(tc0 + 40.0, tc0 + 41.2, 'thumbs_up')
    S(s, tc0 + 40.0, ['kip'], 'close')
    R(s, tc0 + 44.0, -5.0, 5.0, 12.0, 3.0, 12.0, move=2.0)
    S(s, tc0 + 52.0, ['bongo', 'kip'], 'medium', move=0.8)
    # GOT YOU! - Kip on Bongo's shoulder, one big wipe... 12:00 - DONG DONG DONG
    K.sp['scarf_off'] = [(t + 36.4, t_save + 0.4)]
    attach(K, t_save, t_save + 26.0, B, dx=0.45, dD=-0.1, h=1.75)
    K.gesture(t_save + 0.2, t_save + 2.0, 'hug')
    F(K, t_save + 0.2, 'grin', 'heart', 'up', 'heart', 1.4)
    s.sfx(t_save + 0.2, 'aww', 0.7)
    B.face(t_save + 0.4, 0.2)
    F(B, t_save + 0.4, 'grin', 'wide', 'up')
    S(s, t_save, ['bongo', 'kip'], 'medium')
    B.face(t_save + 2.6, 0.0, back=True)
    B.gesture(t_save + 2.8, t_save + 5.4, 'wave', hand='R')
    squeak(s, t_save + 3.0)
    squeak(s, t_save + 4.2)
    R(s, t_save + 2.6, -4.6, 4.6, 11.6, 4.0, 11.4)
    for k in range(3):
        s.sfx(t_noon + 1.5 * k, 'bell_big', 1.0)
    s.sfx(t_noon + 0.2, 'sparkle', 0.8)
    s.sfx(t_noon + 1.0, 'cheer', 0.7)
    s.shake(t_noon, 0.3, 0.3)
    R(s, t_noon, -7.0, 7.0, 13.0, 0.0, 12.0)
    # Bongo LOOKS DOWN... and SMILES and waves to the parade (payoff)
    B.face(t_noon + 3.6, 0.3)
    B.look_at(t_noon + 4.0, t_noon + 9.0, (2.0, 6.0, -8.0))
    F(B, t_noon + 4.4, 'smile', 'wide', 'up')
    S(s, t_noon + 4.2, ['bongo'], 'close')
    S(s, t_noon + 6.0, ['bongo'], 'medium')
    F(B, t_noon + 7.6, 'grin', 'wide', 'up', 'sparkle', 1.4)
    B.gesture(t_noon + 7.8, t_noon + 11.0, 'wave_both')
    K.gesture(t_noon + 8.0, t_noon + 11.0, 'wave_both')
    s.sfx(t_noon + 8.0, 'cheer', 0.8)
    S(s, t_noon + 7.6, ['bongo', 'kip'], 'medium')
    B.climb(t_noon + 11.4, TH - 0.4, hb, max(0.0, hb - 3.0))
    R(s, t_noon + 11.4, -6.0, 6.0, 12.0, 0.0, 12.0)
    dip(s, TH)


# ============================================================================= H: the parade
def part_h(s, B, K, M, crowd):
    t = TH
    parade_street(s, t)
    for a in crowd:
        a.hide(0, t)
    place(M, t, 0.0, 11.5, 0.55)
    M.face(t, 0.0)
    M.no_shadow(t, END)
    place(B, t, -12.0, 8.6)
    place(K, t, -11.0, 8.4)
    K.sp['scarf_off'] = [(TG + 36.4, TG + 150.4)]
    B.walk(t, t + 4.0, (-1.6, 8.6))
    K.skip(t, t + 3.6, (0.6, 8.3))
    s.crowd_react(t + 0.6, t + 4.0, 'cheer')
    s.sfx(t + 0.8, 'cheer', 0.9)
    R(s, t, -12.0, 12.0, 13.0, -0.4, 7.0)
    S(s, t + 3.0, ['bongo', 'kip'], 'full')
    # medals from the Mayor
    M.hold(t + 5.0, t + 8.0, 'trophy_big', 'R')
    M.gesture(t + 6.0, t + 8.0, 'offer', hand='R')
    F(M, t + 5.0, 'grin', 'wide', 'up')
    S(s, t + 5.0, ['mayor'], 'medium')
    K.hold(t + 8.0, t + 30.0, 'trophy_big', 'R')
    K.gesture(t + 8.2, t + 10.4, 'hold_up')
    K.squash(t + 8.2, 0.8, 0.4)
    F(K, t + 8.2, 'grin', 'wide', 'up', 'sparkle', 1.2)
    s.sfx(t + 8.3, 'tada', 0.8)
    S(s, t + 8.0, ['kip'], 'medium')
    M.hold(t + 10.6, t + 13.0, 'ribbon', 'R')
    M.gesture(t + 11.0, t + 13.0, 'offer', hand='R')
    B.hold(t + 13.0, t + 30.0, 'ribbon', 'L')
    F(B, t + 13.0, 'grin', 'heart', 'up', 'heart', 1.4)
    s.crowd_react(t + 13.2, t + 15.0, 'clap')
    s.sfx(t + 13.4, 'cheer', 0.8)
    S(s, t + 12.6, ['bongo'], 'medium')
    # Bongo lifts Kip onto his shoulders - wave
    K.hop(t + 16.0, t + 16.8, (-1.6, 8.55), height=1.6)
    attach(K, t + 16.8, t + 76.0, B, dx=0.0, dD=-0.05, h=2.05)
    B.gesture(t + 17.0, t + 20.0, 'wave_both')
    K.gesture(t + 17.0, t + 20.0, 'hold_up')
    R(s, t + 16.4, -8.0, 6.0, 11.0, -0.4, 5.4)
    S(s, t + 20.0, ['bongo', 'kip'], 'medium')
    # the band marches past
    for i, a in enumerate(crowd[6:10]):
        place(a, t + 22.0, -18.0 - 2.0 * i, 10.6)
        a.walk(t + 22.0, t + 46.0, (20.0 - 2.0 * i, 10.6))
        a.hold(t + 22.0, t + 46.0, ['drum', 'trumpet', 'drum', 'trumpet'][i], 'R')
    s.sfx(t + 23.0, 'drumroll', 0.6)
    s.sfx(t + 26.0, 'trumpet', 0.6)
    R(s, t + 22.0, -12.0, 8.0, 12.6, -0.4, 6.0, move=2.0)
    S(s, t + 27.0, ['mayor'], 'medium')
    S(s, t + 31.0, ['bongo', 'kip', 'mayor'], 'medium')
    S(s, t + 36.0, ['bongo', 'kip'], 'medium')
    S(s, t + 41.0, ['bongo'], 'close')
    S(s, t + 45.0, ['bongo', 'kip', 'mayor'], 'medium')
    # DANCE (<= 26 s) + SUBSCRIBE
    tdn = t + 50.0
    B.dance(tdn, tdn + 26.0, 'arms')
    K.dance(tdn, tdn + 26.0, 'bounce')
    M.dance(tdn, tdn + 26.0, 'twist')
    for a in (B, K, M):
        F(a, tdn, 'grin', 'wide', 'up')
    for a in crowd[:6]:
        a.dance(tdn, tdn + 26.0, 'bounce')
    s.subscribe(tdn + 6.0, 'bongo')
    S(s, tdn, ['bongo', 'kip', 'mayor'], 'medium')
    S(s, tdn + 3.0, ['bongo', 'kip'], 'medium')
    S(s, tdn + 7.0, ['mayor'], 'medium')
    S(s, tdn + 10.0, ['bongo', 'kip'], 'medium')
    S(s, tdn + 14.0, ['kip'], 'close')
    S(s, tdn + 17.0, ['bongo'], 'medium')
    S(s, tdn + 20.0, ['mayor', 'bongo'], 'medium')
    S(s, tdn + 23.0, ['bongo', 'kip'], 'full')
    # last laugh: Bongo climbs onto a TINY box... and fakes a fear puff - everybody laughs
    tl = t + 76.0
    s.prop('gift', tl - 1.0, END, 2.0, 8.4, 0.0, scale=2.2)
    K.hop(tl, tl + 0.8, (0.4, 8.3), height=1.0)
    K.rise(tl, tl + 0.8, 2.05, 0.0)
    B.leap(tl + 0.6, tl + 1.2, (2.0, 8.45), 0.4)
    B.rise(tl + 0.6, tl + 1.2, 0.0, 0.42)
    B.look_at(tl + 1.4, tl + 2.4, (2.0, 8.0, -0.5))
    fear(s, B, tl + 1.6, 1.2)
    S(s, tl + 1.0, ['bongo'], 'full')
    K.gesture(tl + 2.6, tl + 3.6, 'facepalm')
    for a in (B, K, M):
        a.laugh(tl + 3.0, TEND)
    s.crowd_react(tl + 3.0, TEND, 'laugh')
    s.sfx(tl + 3.0, 'laugh', 0.8)
    S(s, tl + 2.6, ['bongo', 'kip'], 'medium')
    # The End
    K.hop(TEND - 1.4, TEND - 0.5, (3.8, 9.6), height=0.8)
    for a in (B, K, M):
        a.gesture(TEND + 0.4, END, 'wave')
        F(a, TEND + 0.4, 'grin', 'wide', 'up')
    s.end_card(TEND + 0.3, TEND + 5.5, 'The End', 'Brave is helping a friend - even when you are scared!')
    R(s, TEND, -8.0, 8.0, 11.6, -0.6, 8.4)
    s.subscribe_full(TEND + 5.5, 'bongo')


# ============================================================================= build
def build():
    s = Story("Don't Look Down!", duration=END, seed=2424)
    s.lighting = True
    s.music_fx = True
    s.music_lib = 0.35
    s.music_flow = True
    s.FLOW_MIN = 6.0          # the PHASES list is hand-made per story phase
    s.soft_bass = True
    s.eyes_open = True
    s.sub_button_only = True
    B = s.add('bongo', x=0.0, D=8.6)
    K = s.add('kip', x=0.0, D=8.6)
    M = s.add('mayor', x=0.0, D=9.0)
    crowd = []
    shirts = [(230, 80, 80), (80, 150, 230), (250, 200, 60), (120, 200, 120), (220, 120, 220), (250, 150, 70),
              (60, 60, 160), (200, 60, 60), (60, 60, 160), (200, 60, 60)]
    skins = [(240, 200, 170), (190, 140, 100), (150, 100, 70), (250, 220, 190)]
    xs = [-10.0, -7.4, -4.6, 4.8, 7.6, 10.4, 0, 0, 0, 0]
    for i in range(10):
        a = s.extra('human', xs[i], 10.6 + 0.4 * (i % 2), style='clap', react=True, fur=skins[i % 4], shirt=shirts[i],
                    hair=(60, 40, 30) if i % 2 else (230, 190, 90), female=i % 3 == 0)
        crowd.append(a)
    M.hide(0, TD + 35.6)
    part_a(s, B, K)
    part_flash(s, B, K)
    part_a2(s, B, K)
    part_b(s, B, K, crowd)
    part_c(s, B, K)
    part_d(s, B, K, M)
    part_e(s, B, K, M)
    part_f(s, B, K, M)
    part_g(s, B, K, M)
    part_h(s, B, K, M, crowd)
    for (tm, mood, kw) in PHASES:
        s.music(tm, mood, **kw)
    s.thumbnail(TG + 70.0, "DON'T LOOK DOWN!", 'WATCH TILL THE END!', rect=(-7.0, 3.0, 11.4, -0.6, 8.4),
                faces={'bongo': dict(mouth='wow', eyes='wide', brows='up'), 'kip': dict(mouth='wow', eyes='wide', brows='sad')})
    return s
