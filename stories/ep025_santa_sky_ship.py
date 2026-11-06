"""EP025 - Santa's Flying Ship  (~8:29)   SANTA'S FLYING SHIP KIT (the jungle's FIRST SNOW)

Cast: NEW Santa (big round jolly Santa - red suit, long white beard, floppy hat; things vanish into his beard), Pingo Penguin
(Santa's helper on the ship), Sheru Lion (has never seen snow), Turtle (slow, kind - the hero), Bobo Polar Bear (skater at the
frozen waterfall), village animals.

Running gag / signature: Santa's BEARD is a bottomless pocket - whatever is missing, he pulls out of his beard (new 'beardpull'
sound): the gift list, Lion's crown goes IN, a rope, a fish, Pingo himself (twice!), Lion's hat. Santa's belly laugh makes his
belly bounce (new 'bellyjiggle'). The flying ship rings with sleigh bells (new 'sleighbells').
PLANT + PAYOFF: in the hook, when the ship bonks the palm, Turtle's gold gift flies off the sack and disappears INTO Santa's
beard (only the viewer sees it). The whole day everybody searches - at sunset Santa laughs so hard that it pops out and bonks
Turtle on the head. It's a captain's hat: slow Turtle steers the flying ship... with the TURBO lever.

OPENING (never used before): the deck of Santa's flying ship above a sea of clouds, snow falling.
0:00 Santa steers, Pingo carries a wobbly gift tower. Santa can't find the gift list - pulls it out of his beard. The list
     (goal picture): 4 faces - Lion, Bobo, Pingo, Turtle. A giant snowy palm rises out of the clouds - BONK! The sack slides out,
     gifts parachute down over the jungle; Turtle's gift flies into Santa's beard. Santa dives the ship down - CRASH in the snow.
SNOWY BANANA GROVE: Lion's first snow (tongue out for snowflakes, shivering). Santa's boots kick out of a snow pile - Lion pulls,
     POP. Turtle slides in on his tummy, gives Lion his blue scarf. Lion's gift hangs in a banana tree: jumps fail, the shake dumps
     snow on Lion, Santa lifts Turtle - got it! Lion's gift: a woolly hat (Santa keeps the crown... in his beard).
FROZEN WATERFALL: Bobo the skater. Lion slips and spins, Santa's weight cracks the ice, Pingo belly-slides past the gift into a
     snowbank. Bobo sends Turtle sliding like a curling stone - he grabs the gift but stops at the fishing hole. Santa pulls a
     ROPE out of his beard - tug! Bobo's gift: a red sled. Bobo is hungry - a FISH from the beard.
SNOWY BAMBOO FOREST: the sled crashes into bamboo (snow on everyone). Pingo's gift is on the tallest bamboo. Lion slides down.
     Bobo bends the bamboo down, Pingo grabs the gift - Bobo sneezes, lets go - Pingo is launched... into Santa's beard!
     Pingo's gift: a gold star (mid SUBSCRIBE). Only Turtle's gift is missing - something golden rolls on the mountain.
SNOWY MOUNTAIN SLOPE: sled chase after the rolling golden snowball; jump, Lion's hat flies into Santa's beard; the snowball hits
     a pine: it's only a golden pinecone; the sled crashes into a snow pile, heads pop out. Turtle smiles anyway.
SUNSET PATH: pulling the ship to the village; it rolls back, chases Santa - tiny Turtle stops it.
VILLAGE AT SUNSET: gifts for every villager - Turtle delivers them; Pingo is thrown up to put his star on the palm tree, lights
     on. Turtle has nothing - he hugs Santa. Santa laughs... POP - the gold gift flies out of the beard and bonks Turtle. A
     captain's hat! Everybody boards - the ship takes off.
NIGHT FLIGHT under the northern lights: Captain Turtle pulls the TURBO lever - everybody is blown back (biggest laugh). Gifts
     parachute down to the village. The crown comes out of the beard. Dance (<= 30 s) + SUBSCRIBE. Last laugh: turbo again -
     Pingo flies into the beard again. The End.
Moral: The best gift is the joy of giving.
"""
import math
from engine import *
from engine.canvas import lerp, clamp
from engine.santaworld import bamboo_tip

TA = 0.0            # deck of the flying ship (hook)
TAO = 26.6          # outside: gifts parachute down over the jungle
TA3 = 30.6          # deck again - dive!
TA2 = 38.0          # outside: the crash
TB = 44.0           # snowy banana grove
TC = 130.0          # frozen jungle waterfall
TD = 212.0          # snowy bamboo forest
TE = 282.0          # snowy mountain slope
TE2 = 324.0         # sunset path - pulling the ship
TF = 356.0          # jungle village at sunset
TG = 442.0          # night flight on the deck
TGO = 454.0         # outside: gifts for the village at night
TG2 = 462.0         # deck again
TEND = 506.0
HAT_OFF = TE + 12.0          # Lion's woolly hat flies off at the sled jump...
HAT_BACK = TE + 30.8         # ...and comes back out of Santa's beard
END = TEND + 6.0 + 3.0

MX, WX = -3.0, 5.0                     # ship deck: mast x, wheel x
GAP = (6.4, 8.6)                       # gangway gap in the far rail
SAX, SAD = 5.9, 7.1                    # Santa at the wheel (in front of it, to the right)
BEARD = 1.5                            # height of Santa's beard (above his feet)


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


def path_fn(t0, t1, pts):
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
    return f


def move(s, kind, t0, t1, pts, scale=1.0, var=0, stay=0.0, rot=None):
    """item moves along 3D points [(x, D, h), ...] at constant speed (t0 -> t1)"""
    f = path_fn(t0, t1, pts)
    e = (t0, t1 + stay, kind, f, scale, var)
    s.props.append(e + ((rot,) if rot else ()))


def arc(s, kind, t0, t1, frm, to, height, scale=1.0, var=0, stay=0.0, spin=0.0):
    """item thrown in an arc from frm to to (peak `height` above the straight line)"""
    def f(t):
        u = clamp((t - t0) / max(1e-6, t1 - t0))
        return (lerp(frm[0], to[0], u), lerp(frm[1], to[1], u), lerp(frm[2], to[2], u) + height * 4 * u * (1 - u))
    rot = (lambda t: spin * 2 * math.pi * clamp((t - t0) / max(1e-6, t1 - t0))) if spin else None
    e = (t0, t1 + stay, kind, f, scale, var)
    s.props.append(e + ((rot,) if rot else ()))


def chute(s, t0, t1, frm, to, var=4, scale=1.6):
    """a present floating down under its little parachute (swaying)"""
    move(s, 'gift_chute', t0, t1, [frm, to], scale=scale, var=var, rot=lambda t, ph=t0: 0.18 * math.sin((t - ph) * 2.4))


def fly_ship(s, t0, t1, pts, scale=1.0, base=0, rot=None, step=0.14):
    """the flying ship item along a path, wings flapping (var cycles the wing phase)"""
    f = path_fn(t0, t1, pts)
    t = t0
    k = 0
    while t < t1 - 1e-6:
        tn = min(t1, t + step)
        e = (t, tn, 'sky_ship', f, scale, base + 10 * (k % 4))
        s.props.append(e + ((rot,) if rot else ()))
        t = tn
        k += 1


def belly(s, Sa, t, d=1.6, big=False):
    """Santa's belly laugh: belly bounces"""
    Sa.laugh(t, t + d)
    s.sfx(t + 0.05, 'bellyjiggle', 0.85)
    for k in range(3 if not big else 5):
        Sa.squash(t + 0.08 + k * 0.24, 0.88, 0.16)


def beard(s, Sa, t, item=None, hold=2.0, hand='R', emo='sparkle', up=True):
    """Santa rummages in his beard (it fluffs up) and pulls something out"""
    Sa.sp.setdefault('beard_puff', []).append((t, t + 0.75))
    Sa.gesture(t, t + 0.6, 'scratch', hand=hand)
    s.sfx(t, 'beardpull', 0.9)
    if item:
        Sa.hold(t + 0.6, t + 0.6 + hold, item, hand)
        if up:
            Sa.gesture(t + 0.65, t + 1.6, 'hold_up', hand=hand)
        F(Sa, t + 0.65, 'grin', 'wide', 'up', emo, 1.0)


def into_beard(s, Sa, t, d=0.7):
    """something disappears into the beard (fluff + pop)"""
    Sa.sp.setdefault('beard_puff', []).append((t, t + d))
    s.sfx(t, 'pop', 0.55)


def snow_on(s, a, t0, t1, frm_h=3.4, scale=1.5):
    """a lump of snow drops on a's head and stays there until t1"""
    x, D, h = a.world_pos(t0)
    H = a.head_height()
    s.drop('snow_lump', t0, t0 + 0.4, (x, D - 0.08, frm_h), (x, D - 0.08, H - 0.05), scale=scale)
    s.on_actor('snow_lump', t0 + 0.4, t1, a, dh=H - 0.05, scale=scale, dD=-0.09)
    s.sfx(t0 + 0.35, 'snowfall', 0.7)


def burst(s, t, x, D, h=0.4, scale=2.0, seed=1):
    s.prop('snow_burst', t, t + 0.5, x, D - 0.1, h, scale=scale, var=seed)
    s.prop('snow_burst', t + 0.5, t + 0.9, x, D - 0.1, h + 0.2, scale=scale * 1.3, var=seed + 1)


def sled_ride(s, t0, t1, pts, riders, sled_scale=3.4, hop=None):
    """riders (actor, dx) sit in a row on the sled moving along ground points [(x, D), ...] (same speed for everybody).
    hop = (ta, tb, height) - the sled + riders jump over a bump"""
    P3 = [(x, D, 0.0) for (x, D) in pts]
    f = path_fn(t0, t1, P3)
    hf = (lambda t: 0.0) if not hop else (lambda t: hop[2] * 4 * clamp((t - hop[0]) / (hop[1] - hop[0])) * (1 - clamp((t - hop[0]) / (hop[1] - hop[0]))))

    def sf(t):
        x, D, h = f(t)
        return (x, D + 0.12, hf(t))
    s.props.append((t0, t1, 'sled', sf, sled_scale, 0))
    for (a, dx) in riders:
        place(a, t0, pts[0][0] + dx, pts[0][1], 0.42)
        a.slide(t0, t1, *[(x + dx, D) for (x, D) in pts])
        a.sit(t0, t1)
        a.no_shadow(t0, t1)
        if hop:
            a.rise(hop[0], (hop[0] + hop[1]) / 2, 0.42, 0.42 + hop[2])
            a.rise((hop[0] + hop[1]) / 2, hop[1], 0.42 + hop[2], 0.42)
        a.rise(t1, t1 + 0.01, 0.42, 0.0)
    return sf


# one smooth music phase per story phase (crossfaded, s.music_flow) - celesta + sleigh-bell palette for the whole episode
PHASES = [
    (0.0, 'xmas', {}),                                                         # deck, gift tower, list
    (20.0, 'chase', dict(lead='celesta', drums='jingle')),                     # BONK, gifts fall, dive, crash
    (44.0, 'sneaky', dict(lead='celesta')),                                    # grove: Lion's first snow, kicking boots
    (62.0, 'silly', dict(lead='celesta', drums='jingle')),                     # pull out, Turtle slides in, scarf
    (88.0, 'winter', dict(lead='celesta', key=2)),                             # the gift in the banana tree, Lion's hat
    (130.0, 'bossa', dict(lead='celesta', drums='jingle')),                    # Bobo skating at the frozen falls
    (145.0, 'silly', dict(lead='bassoon', drums='jingle')),                    # slipping on the ice
    (163.0, 'tension', dict(lead='celesta', drums='jingle')),                  # Turtle at the fishing hole
    (172.0, 'heroic', dict(lead='celesta', drums='jingle')),                   # the rope, Bobo's sled, the fish
    (196.0, 'snowfight', dict(lead='celesta')),                                # sled to the bamboo
    (214.0, 'peekaboo', dict(lead='celesta', drums='jingle')),                 # bamboo: gift at the top
    (239.0, 'chase', dict(lead='celesta', drums='jingle', key=3)),             # Pingo launched - into the beard
    (249.0, 'dreamy', dict(lead='celesta')),                                   # the star (mid SUBSCRIBE)
    (282.0, 'adventure', dict(lead='celesta', drums='jingle')),                # sled chase on the slope
    (308.0, 'sad', dict(lead='celesta')),                                      # only a pinecone
    (324.0, 'heroic', dict(lead='celesta', drums='jingle', key=2)),            # pulling the ship, it rolls back
    (356.0, 'carnival', dict(lead='celesta', drums='jingle')),                 # village - gifts for everyone
    (390.0, 'dreamy', dict(lead='celesta', drums='jingle')),                   # star on the palm, lights on
    (398.0, 'sad', dict(lead='celesta', key=-2)),                              # Turtle has no gift
    (406.0, 'victory', dict(lead='celesta', drums='jingle')),                  # POP - out of the beard! captain's hat, take-off
    (442.0, 'xmas', dict(key=2)),                                              # night deck - Captain Turtle
    (446.0, 'chase', dict(lead='celesta', drums='jingle', key=5)),             # TURBO
    (454.0, 'dreamy', dict(lead='celesta', drums='jingle')),                   # gifts for the village, crown
    (468.0, 'party', dict(lead='celesta', drums='jingle')),                    # dance
    (496.0, 'xmas', dict(key=-3)),                                             # last laugh + The End
]


# ============================================================================= locations
def deck(s, t0, sky='day', seed=2501, peak=None, boost=None, roll=None):
    loc = s.location(t0, name='deck of the flying ship above the clouds ' + sky, sky=sky, ground='deck', seed=seed,
                     far_trees=False, fireflies=False, snow=True, aurora=sky == 'night')
    loc.add('sky_below', D0=11.6, speed=7.0, sky=sky, boost=boost)
    loc.add('ship_deck', x=MX, D=10.3, mx=MX, wx=WX, gap=GAP, sail=(214, 40, 48), emblem='gift', barrels=[(-9.4, 10.0)],
            buoys=(-7.0,), night=sky == 'night')
    if peak:
        loc.add('palm_peak', x=40.0, D=34.0, scale=1.5, slide=peak[0], hit=peak[1])
    loc.open_water = True
    loc.roll = roll or (lambda tt: 1.2 * math.sin(2 * math.pi * tt / 6.0))
    return loc


def outside(s, t0, sky='day', seed=2502, name='sky over the snowy jungle'):
    loc = s.location(t0, name=name + ' ' + sky, sky=sky, ground='snow', seed=seed, snow=True, aurora=sky == 'night',
                     fireflies=False)
    loc.snow_caps = True
    for (x, D) in ((-14.0, 16.0), (-4.0, 19.0), (9.0, 15.0), (18.0, 18.0)):
        loc.add('snow_palm', x=x, D=D, scale=1.2)
    if sky == 'night':
        for (x, D) in ((-8.0, 14.0), (2.0, 13.0), (12.0, 14.5)):
            loc.add('hut', x=x, D=D, lit=True)
            loc.add('snow_cap', x=x, D=D, h=3.1, w=3.6)
    return loc


def grove(s, t0, seed=2503):
    loc = s.location(t0, name='snowy banana grove in the jungle', sky='day', ground='snow', seed=seed, snow=True, fireflies=False)
    loc.snow_caps = True
    banana = loc.add('snow_banana', x=-6.6, D=9.6, scale=1.35, gift=(TB + 54.6, 0), shake=[(TB + 46.8, TB + 48.4)], dump=TB + 47.6)
    loc.add('snow_banana', x=-10.6, D=11.6, scale=1.1)
    loc.add('snow_banana', x=11.0, D=12.6, scale=1.2)
    loc.add('snow_palm', x=8.4, D=13.0, bend=0.6)
    loc.add('snow_palm', x=-14.0, D=13.4, bend=-0.5)
    loc.add('ship_crashed', x=15.0, D=19.0, scale=0.7)
    loc.add('snow_pile', x=1.2, D=9.1, boots=[(t0, t0 + 12.6)], burst=t0 + 12.6)
    loc.add('snowdrift', x=5.2, D=7.4, feet=[(t0, t0 + 16.4)])
    loc.add('rock', x=-2.6, D=12.6, scale=1.3)
    loc.add('snow_cap', x=-2.6, D=12.6, h=0.95, w=1.8)
    return loc


def falls(s, t0, seed=2504):
    loc = s.location(t0, name='frozen jungle waterfall', sky='day', ground='snow', seed=seed, snow=True, fireflies=False)
    loc.snow_caps = True
    loc.add('frozen_falls', x=2.0, D=24.0, w=11.0, h=10.0)
    loc.add('ice_lake', x=1.2, D=12.4, r=8.4, rd=2.9, cracks=[[(-1.0, 11.0), (-0.2, 11.4), (0.4, 11.0)], [(2.0, 13.4), (2.8, 13.0)]])
    loc.add('ice_hole', x=6.4, D=11.6, r=0.5)
    loc.add('snow_palm', x=-13.0, D=12.6, bend=0.5)
    loc.add('snow_palm', x=13.6, D=13.4, bend=-0.6)
    loc.add('snowdrift', x=10.4, D=15.4, scale=1.3, feet=[(t0 + 29.0, t0 + 36.0)])
    loc.add('snow_banana', x=-9.6, D=10.6, scale=1.1)
    loc.add('rock', x=-7.4, D=10.4, scale=0.9)
    loc.add('snow_cap', x=-7.4, D=10.4, h=0.66, w=1.3)
    return loc


def bamboo_forest(s, t0, seed=2505):
    loc = s.location(t0, name='snowy bamboo forest', sky='day', ground='snow', seed=seed, snow=True, fireflies=False)
    loc.snow_caps = True
    tb = loc.add('tall_bamboo', x=4.4, D=9.7, h=7.4, side=-1, bend=(TD + 20.6, TD + 23.0, TD + 28.4), gift=(TD + 23.8, 2))
    for (x, D, n) in ((-6.4, 9.8, 7), (-11.0, 11.0, 8), (9.6, 10.8, 8), (13.4, 12.2, 6), (-2.0, 13.4, 6), (6.6, 14.0, 6)):
        loc.add('snow_bamboo', x=x, D=D, n=n)
    loc.add('snow_banana', x=-15.0, D=12.6, scale=1.1)
    return loc, tb


def slope(s, t0, seed=2506):
    loc = s.location(t0, name='snowy mountain slope with pines', sky='day', ground='snow', seed=seed, snow=True,
                     mountains='snow', far_style='pine', fireflies=False)
    for i, x in enumerate((-14.0, -4.0, 6.0, 16.0, 30.0, 40.0)):
        loc.add('icy_tree', x=x, D=12.0 + (i % 2) * 1.6, scale=1.1)
    loc.add('icy_tree', x=25.2, D=9.9, scale=1.4)
    loc.add('snowdrift', x=9.0, D=10.4, scale=0.7)
    loc.add('snow_pile', x=33.0, D=9.0, scale=1.6, boots=[(t0 + 20.4, t0 + 25.6)], burst=t0 + 25.6)
    return loc


def path_sunset(s, t0, seed=2507):
    loc = s.location(t0, name='snowy jungle path at sunset', sky='sunset', ground='snow', seed=seed, snow=True, fireflies=False)
    loc.snow_caps = True
    for (x, D) in ((-16.0, 12.0), (-6.0, 13.6), (5.0, 12.4), (16.0, 13.0), (27.0, 12.2)):
        loc.add('snow_palm', x=x, D=D, bend=0.5 if x < 0 else -0.5)
    loc.add('snow_banana', x=-11.0, D=10.8, scale=1.1)
    loc.add('snow_banana', x=21.0, D=10.8, scale=1.1)
    return loc


def village(s, t0, seed=2508):
    loc = s.location(t0, name='snowy jungle village at sunset', sky='sunset', ground='snow', seed=seed, snow=True, fireflies=False)
    loc.snow_caps = True
    for (x, D) in ((-12.6, 13.6), (12.8, 13.8), (-17.0, 15.0), (17.6, 15.4)):
        loc.add('hut', x=x, D=D, lit=True)
        loc.add('snow_cap', x=x, D=D, h=3.1, w=3.6)
    loc.add('xmas_palm', x=-4.2, D=12.4, scale=1.1, lit=TF + 39.0, star=TF + 38.6)
    loc.add('lights', points=[(-15.0, 12.0), (-8.0, 12.0), (0.5, 12.2), (8.0, 12.2), (15.0, 12.0)], glow=0.25)
    loc.add('log', x=0.6, D=9.4, length=1.6)
    loc.add('snow_palm', x=20.0, D=12.0, bend=-0.5)
    return loc


# ============================================================================= A: the deck (hook)
def deck_roll(tt):
    r = 1.2 * math.sin(2 * math.pi * tt / 6.0)
    if 21.0 <= tt < 25.0:
        r += 11.0 * math.sin((tt - 21.0) * 5.0) * math.exp(-(tt - 21.0) * 1.1)
    return r


def part_a(s, Sa, P, L, T, B):
    t = TA
    deck(s, t, peak=((t + 13.0, t + 21.0, 40.0, 10.0), t + 21.0), roll=deck_roll)
    s.title_banner(t + 0.4, t + 4.0, "Santa's Flying Ship", icon='star')
    for a in (L, T):
        a.hide(0.0, TB)
    B.hide(0.0, TC)
    place(Sa, t, SAX, SAD)
    place(P, t, -4.4, 8.4)
    Sa.face(t, -0.15)
    Sa.gesture(t, t + 4.4, 'reach', at=(WX, 7.4, 1.25))
    F(Sa, t, 'grin', 'wide', 'up')
    s.sfx(t + 0.2, 'sleighbells', 0.8)
    s.sfx(t + 2.2, 'sleighbells', 0.6)
    s.sfx(t + 0.5, 'wind', 0.4)
    S(s, t, ['santa'], 'medium')
    # Pingo waddles in with a wobbly tower of presents
    P.waddle(t + 2.0, t + 5.0, (2.6, 8.4))
    P.gesture(t + 2.0, t + 8.6, 'hold_up')
    F(P, t + 2.0, 'grin', 'wide', 'up')
    for k in range(4):
        def wob(tt, k=k):
            w = 0.04 * math.sin(tt * 5 + k) * (k + 1)
            if t + 5.6 <= tt < t + 7.4:
                w += 0.18 * math.sin((tt - t - 5.6) * 9) * (k + 1) * 0.4
            return w
        s.props.append((t + 2.0, t + 8.6, 'gift_box', (lambda tt, k=k: (P.world_pos(tt)[0] + 0.05 * k * math.sin(tt * 4), P.world_pos(tt)[1] - 0.12, 1.25 + 0.5 * k)),
                        1.25, 4 + k, wob))
    S(s, t + 2.4, ['penguin'], 'medium')
    # Santa waves and laughs - the belly bounces, the ship shakes, the tower wobbles
    Sa.gesture(t + 4.6, t + 5.4, 'wave', hand='L')
    belly(s, Sa, t + 5.2)
    s.shake(t + 5.4, 4.0, 0.6)
    P.spin(t + 6.0, t + 6.9, 1)
    F(P, t + 5.6, 'wow', 'wide', 'up', 'sweat', 1.4)
    s.sfx(t + 5.8, 'whoosh', 0.6)
    S(s, t + 5.0, ['santa', 'penguin'], 'full')
    S(s, t + 6.2, ['penguin'], 'close')
    F(P, t + 7.2, 'grin', 'wide', 'up')
    P.waddle(t + 7.6, t + 9.0, (1.2, 8.6))
    s.prop('gift_pile', t + 8.6, TAO, 0.6, 9.2, scale=1.0)
    # where is the gift list? ...out of the beard!
    Sa.gesture(t + 8.0, t + 9.0, 'pocket')
    Sa.gesture(t + 9.0, t + 9.8, 'shrug')
    F(Sa, t + 8.4, 'o', 'wide', 'up', '?', 1.2)
    S(s, t + 8.0, ['santa'], 'close')
    beard(s, Sa, t + 9.8, 'gift_list#0', hold=1.2)
    # the list (goal picture): Lion, Bobo, Pingo, Turtle
    s.prop('gift_list', t + 11.6, t + 15.2, SAX - 0.55, SAD - 0.5, 1.0, scale=2.6, var=0)
    Sa.gesture(t + 11.6, t + 15.2, 'offer')
    P.waddle(t + 9.6, t + 11.4, (3.3, 8.2))
    P.face(t + 11.4, 0.6)
    P.gesture(t + 12.2, t + 14.0, 'point', at=(SAX - 0.55, SAD - 0.5, 1.9))
    F(P, t + 12.2, 'grin', 'wide', 'up', 'heart', 1.2)
    s.sfx(t + 12.0, 'ding', 0.8)
    R(s, t + 11.6, 2.4, 6.0, 7.6, 0.3, 3.4)
    S(s, t + 14.0, ['santa', 'penguin'], 'medium')
    Sa.hold(t + 15.2, t + 21.2, 'gift_list#0', 'R')
    Sa.gesture(t + 15.2, t + 19.4, 'hold_up', hand='R')
    F(Sa, t + 15.2, 'smile', 'open', 'up')
    # a giant snowy palm rises out of the clouds ahead!
    P.face(t + 15.4, 0.8)
    F(P, t + 15.6, 'wow', 'wide', 'up', '!', 1.2)
    P.gesture(t + 15.8, t + 17.4, 'point', at=(22.0, 34.0, 7.0))
    s.sfx(t + 15.7, 'ooh', 0.5)
    R(s, t + 15.6, -1.0, 24.0, 18.0, -0.6, 10.0)
    P.gesture(t + 17.6, t + 19.6, 'flap')
    P.jump(t + 17.8, 0.45, 0.5)
    P.jump(t + 18.6, 0.45, 0.5)
    s.sfx(t + 17.9, 'squeak', 0.6)
    S(s, t + 17.6, ['santa', 'penguin'], 'medium')
    F(Sa, t + 19.4, 'wow', 'wide', 'up', '!', 1.2)
    s.sfx(t + 19.5, 'gulp', 0.7)
    Sa.gesture(t + 19.8, t + 21.0, 'push')
    S(s, t + 19.4, ['santa'], 'close')
    # BONK!
    tb = t + 21.0
    s.shake(tb, 16.0, 0.9)
    s.sfx(tb, 'bonk', 1.0)
    s.sfx(tb + 0.05, 'crash', 0.8)
    s.sfx(tb + 0.3, 'snowfall', 0.7)
    Sa.mode(tb + 0.1, tb + 1.4, 'tremble')
    F(Sa, tb + 0.1, 'wow', 'dizzy', 'up', 'stars', 1.4)
    P.fall(tb + 0.1, 1.5)
    R(s, tb, -7.0, 12.0, 12.0, -0.6, 8.4)
    # the sack slides out of the gap... presents spill over the side
    s.prop('gift_sack', 0.0, tb + 0.4, -4.4, 9.8, 0.0, scale=1.9)
    move(s, 'gift_sack', tb + 0.4, tb + 2.2, [(-4.4, 9.8, 0.0), (7.5, 11.2, 0.0)], scale=1.9)
    move(s, 'gift_sack', tb + 2.2, tb + 2.8, [(7.5, 11.2, 0.0), (7.5, 13.0, -5.0)], scale=1.9)
    s.sfx(tb + 0.5, 'slide_down', 0.7)
    for k in range(5):
        a0 = tb + 1.0 + 0.25 * k
        arc(s, 'gift_box', a0, a0 + 1.4, (-3.0 + k * 1.6, 10.0 + 0.2 * k, 1.0), (6.6 + 0.4 * k, 13.0, -4.0), 1.6, scale=1.3,
            var=4 + k, spin=0.8)
    # PLANT: Turtle's gold present flies up... and disappears into Santa's beard (nobody notices)
    arc(s, 'gift_box', tb + 1.2, tb + 2.4, (0.95, 10.4, 1.0), (SAX - 0.05, SAD - 0.12, BEARD), 2.4, scale=1.3, var=3, spin=1.0)
    into_beard(s, Sa, tb + 2.4, 0.8)
    Sa.look_at(tb + 1.4, tb + 3.4, (7.5, 11.2, 0.6))
    R(s, tb + 1.0, -1.6, 8.6, 10.0, -0.4, 4.8)
    S(s, tb + 2.0, ['santa'], 'close')
    # Santa belly-slides after the sack - too late
    Sa.mode(tb + 3.6, tb + 5.0, 'bellyslide', dir=1)
    Sa.slide(tb + 3.6, tb + 5.0, (7.5, 10.8))
    s.sfx(tb + 3.7, 'whoosh', 0.7)
    F(Sa, tb + 3.6, 'wow', 'wide', 'up')
    S(s, tb + 3.4, ['santa'], 'medium', move=1.0)
    Sa.face(tb + 5.0, 0.0, back=True)
    F(Sa, tb + 5.0, 'wow', 'wide', 'sad')


def part_a_out(s, Sa, P):
    t = TAO
    dip(s, t)
    outside(s, t)
    for a in (Sa, P):
        a.hide(t, TA3)
    fly_ship(s, t, TA3, [(-6.0, 32.0, 13.0), (4.0, 32.0, 13.5)], scale=0.9, base=1)
    for k in range(7):
        x = -9.0 + k * 3.0
        chute(s, t + 0.1 * k, t + 4.0 + 0.1 * k, (x - 1.0, 26.0, 11.0 - 0.3 * k), (x + 1.0, 22.0, 3.0 - 0.2 * k), var=[0, 1, 2, 4, 5, 6, 7][k],
              scale=2.4)
    chute(s, t + 0.4, t + 4.0, (2.0, 24.0, 11.0), (3.5, 21.0, 5.0), var=8, scale=2.0)
    s.sfx(t + 0.3, 'wind', 0.6)
    s.sfx(t + 1.0, 'whoosh_down', 0.5)
    R(s, t, -14.0, 14.0, 26.0, 2.0, 17.0)
    R(s, t + 2.0, -10.0, 10.0, 24.0, 1.0, 13.0, move=2.0)


def part_a3(s, Sa, P):
    t = TA3
    dip(s, t)

    def roll3(tt):
        r = 1.2 * math.sin(2 * math.pi * tt / 6.0)
        if tt >= t + 4.0:
            r += -9.0 * clamp((tt - t - 4.0) / 1.2)
        return r
    deck(s, t, roll=roll3)
    place(Sa, t, 7.5, 10.8)
    Sa.face(t, 0.0)
    F(Sa, t, 'frown', 'open', 'sad')
    place(P, t, 3.4, 8.6)
    P.hold(t, t + 2.6, 'gift_list#0', 'R')
    P.waddle(t + 0.3, t + 1.8, (6.2, 10.0))
    P.gesture(t + 1.8, t + 2.6, 'offer')
    F(P, t + 0.3, 'grin', 'wide', 'up')
    S(s, t, ['santa', 'penguin'], 'medium')
    F(Sa, t + 2.4, 'grin', 'wide', 'angry', '!', 1.0)
    Sa.gesture(t + 2.6, t + 3.6, 'point', at='down')
    s.sfx(t + 2.6, 'ding', 0.7)
    S(s, t + 2.2, ['santa'], 'close')
    Sa.walk(t + 3.6, t + 4.8, (SAX, SAD))
    Sa.gesture(t + 4.8, t + 7.4, 'push')
    s.sfx(t + 5.0, 'whoosh_down', 0.9)
    s.sfx(t + 5.2, 'sleighbells', 0.7)
    # Pingo floats up in the dive and hangs on to Santa's beard
    P.walk(t + 2.8, t + 4.6, (SAX + 0.7, SAD - 0.1))
    P.mode(t + 5.2, t + 7.4, 'float')
    P.rise(t + 5.2, t + 6.0, 0.0, 1.0)
    P.gesture(t + 5.2, t + 7.4, 'hold_up')
    F(P, t + 5.2, 'wow', 'wide', 'up', 'sweat', 1.6)
    belly(s, Sa, t + 6.0)
    S(s, t + 4.6, ['santa', 'penguin'], 'medium')
    S(s, t + 6.0, ['penguin'], 'close')


def part_a2(s, Sa, P):
    t = TA2
    dip(s, t)
    loc = outside(s, t, seed=2509, name='snowy jungle - the crash')
    loc.add('snow_pile', x=4.0, D=18.0, scale=2.6, burst=t + 3.7)
    Sa.hide(t, TB + 12.6)
    P.hide(t, TB + 16.4)
    fly_ship(s, t, t + 3.6, [(-14.0, 22.0, 12.0), (-4.0, 20.0, 6.0), (4.0, 18.2, 0.6)], scale=0.9, base=0,
             rot=lambda tt: 0.45)
    s.props.append((t + 3.6, TB, 'sky_ship', lambda tt: (4.0, 18.2, 0.4), 0.9, 1, lambda tt: 0.45))
    s.prop('snow_burst', t + 3.6, t + 4.4, 4.0, 17.6, 0.6, scale=6.0, var=3)
    s.prop('snow_burst', t + 4.0, t + 5.2, 4.0, 17.6, 1.6, scale=8.0, var=5)
    s.sfx(t + 0.2, 'sleighbells', 0.7)
    s.sfx(t + 0.6, 'whoosh_down', 0.8)
    s.sfx(t + 3.6, 'crash', 1.0)
    s.sfx(t + 3.7, 'snowfall', 0.9)
    s.shake(t + 3.6, 14.0, 0.8)
    R(s, t, -16.0, 10.0, 22.0, -0.5, 14.0)
    R(s, t + 2.0, -6.0, 12.0, 19.0, -0.5, 9.0, move=1.4)


# ============================================================================= B: snowy banana grove
def part_b(s, Sa, P, L, T):
    t = TB
    dip(s, t)
    grove(s, t)
    s.sfx(t + 0.2, 'bird', 0.4)
    s.sfx(t + 0.6, 'rustle', 0.5)
    R(s, t, -10.0, 9.0, 12.0, -0.6, 7.0)
    # Lion's first snow
    place(L, t, 10.6, 8.6)
    L.tiptoe(t + 2.4, t + 6.0, (7.0, 8.7))
    L.mode(t + 2.4, t + 6.0, 'tremble')
    F(L, t + 2.4, 'wow', 'wide', 'up', '?', 1.4)
    s.sfx(t + 3.0, 'snowcrunch', 0.6)
    s.sfx(t + 4.0, 'snowcrunch', 0.6)
    s.sfx(t + 5.0, 'snowcrunch', 0.6)
    S(s, t + 2.6, ['lion'], 'medium')
    L.look_at(t + 6.0, t + 8.4, (7.0, 8.5, 4.0))
    F(L, t + 6.2, 'tongue', 'open', 'up', 'sparkle', 1.4)
    s.sfx(t + 6.6, 'ding', 0.4)
    s.sfx(t + 7.4, 'ding', 0.4)
    S(s, t + 6.0, ['lion'], 'close')
    L.shiver(t + 8.4, t + 9.6)
    F(L, t + 8.4, 'wavy', 'wide', 'sad', 'sweat', 1.2)
    s.sfx(t + 8.5, 'knees', 0.6)
    # kicking boots in the snow pile...
    L.face(t + 9.6, -0.8)
    F(L, t + 9.8, 'o', 'wide', 'up', '?', 1.2)
    s.sfx(t + 9.6, 'rustle', 0.7)
    R(s, t + 9.6, -1.4, 6.6, 9.0, -0.4, 3.8)
    L.tiptoe(t + 11.0, t + 11.9, (2.8, 8.8))
    L.gesture(t + 11.6, t + 13.0, 'reach', at=(1.4, 9.1, 1.8))
    L.mode(t + 12.0, t + 12.6, 'pull', side=1)
    # POP! Santa flies out of the pile
    tp = t + 12.6
    place(Sa, tp, 1.2, 9.2, 1.2)
    Sa.rise(tp, tp + 0.4, 1.2, 2.6)
    Sa.rise(tp + 0.4, tp + 0.9, 2.6, 0.0)
    Sa.sit(tp + 0.9, tp + 3.2)
    F(Sa, tp, 'wow', 'wide', 'up')
    s.sfx(tp, 'pop', 0.9)
    s.sfx(tp + 0.05, 'snowfall', 0.8)
    s.sfx(tp + 0.9, 'thump', 0.8)
    burst(s, tp, 1.2, 9.1, 0.8, 3.0, 11)
    L.fall(tp + 0.1, 1.6)
    snow_on(s, L, tp + 0.5, tp + 6.0, scale=1.6)
    R(s, tp - 0.4, -2.0, 6.0, 9.4, -0.4, 4.4)
    belly(s, Sa, tp + 1.2)
    F(Sa, tp + 3.0, 'grin', 'wide', 'up')
    S(s, tp + 1.4, ['santa', 'lion'], 'medium')
    # ...and pulls Pingo out of the snowdrift by his feet
    Sa.walk(tp + 3.2, tp + 4.8, (3.6, 8.0))
    Sa.gesture(tp + 4.6, tp + 5.4, 'reach', at=(5.2, 7.4, 1.0))
    td = t + 16.4
    place(P, td, 5.2, 7.0, 1.0)
    P.rise(td, td + 0.6, 1.0, 0.0)
    P.slide(td, td + 0.6, (4.4, 6.8))
    P.spin(td, td + 0.8, 2)
    F(P, td + 0.6, 'wow', 'dizzy', 'up', 'stars', 1.4)
    P.face(td + 0.8, 0.0)
    s.sfx(td, 'pop', 0.8)
    s.sfx(td + 0.6, 'boing', 0.6)
    S(s, td - 1.0, ['santa', 'penguin'], 'medium')
    # Lion meets Santa
    F(L, t + 18.4, 'o', 'wide', 'up')
    Sa.face(t + 18.4, 0.6)
    Sa.gesture(t + 18.6, t + 20.0, 'wave_both')
    F(Sa, t + 18.6, 'grin', 'wide', 'up', 'heart', 1.0)
    L.gesture(t + 19.4, t + 20.4, 'wave', hand='L')
    S(s, t + 18.4, ['lion', 'santa'], 'medium')
    L.shiver(t + 20.4, t + 22.4)
    F(L, t + 20.4, 'wavy', 'wide', 'sad', 'sweat', 1.4)
    s.sfx(t + 20.5, 'knees', 0.6)
    S(s, t + 20.4, ['lion'], 'close')
    # Turtle slides in on his tummy - right into Lion's legs
    place(T, t, -8.0, 8.6)
    s.on_actor('neck_scarf', t, t + 22.0, T, dh=0.82, scale=1.05, var=0, dD=-0.08)
    s.on_actor('neck_scarf', t + 24.6, t + 28.4, T, dh=0.82, scale=1.05, var=0, dD=-0.08)
    T.mode(t + 22.0, t + 24.6, 'bellyslide', dir=1)
    T.slide(t + 22.0, t + 24.6, (2.2, 8.7))
    s.sfx(t + 22.0, 'slide_up', 0.6)
    s.sfx(t + 22.4, 'whoosh', 0.5)
    F(T, t + 22.0, 'grin', 'wide', 'up')
    S(s, t + 22.0, ['turtle'], 'medium')
    s.sfx(t + 24.6, 'bonk', 0.8)
    L.fall(t + 24.6, 1.5)
    F(L, t + 24.6, 'wow', 'wide', 'up', 'stars', 1.2)
    S(s, t + 24.4, ['turtle', 'lion'], 'medium')
    # Turtle gives Lion his own blue scarf
    F(T, t + 26.2, 'o', 'wide', 'sad')
    L.shiver(t + 26.2, t + 28.8)
    F(L, t + 26.4, 'wavy', 'wide', 'sad')
    F(T, t + 27.4, 'grin', 'wide', 'up', 'idea', 1.0)
    s.sfx(t + 27.4, 'ding', 0.7)
    S(s, t + 26.2, ['turtle'], 'close')
    T.hold(t + 28.4, t + 29.8, 'neck_scarf#0', 'R')
    T.gesture(t + 28.4, t + 29.8, 'hold_up')
    T.jump(t + 29.4, 0.9, 0.6)
    arc(s, 'neck_scarf', t + 29.8, t + 30.4, (2.5, 8.6, 1.6), (2.8, 8.7, 1.06), 0.4, scale=1.4)
    s.on_actor('neck_scarf', t + 30.4, END, L, dh=1.06, scale=1.4, var=0, dD=-0.12)
    s.sfx(t + 29.9, 'whoosh_up', 0.5)
    S(s, t + 28.2, ['turtle', 'lion'], 'medium')
    F(L, t + 30.6, 'grin', 'heart', 'up', 'heart', 1.4)
    s.sfx(t + 30.8, 'sparkle', 0.7)
    L.gesture(t + 31.6, t + 33.0, 'hug')
    T.gesture(t + 31.6, t + 33.0, 'hug')
    S(s, t + 30.6, ['lion'], 'close')
    S(s, t + 31.8, ['lion', 'turtle'], 'medium')
    # the list... out of the beard. All the presents are gone!
    beard(s, Sa, t + 33.6, 'gift_list#0', hold=3.6)
    F(Sa, t + 35.2, 'frown', 'open', 'sad')
    Sa.gesture(t + 36.0, t + 37.2, 'shrug')
    S(s, t + 33.4, ['santa'], 'medium')
    # Lion spots a present hanging in the banana tree
    L.face(t + 37.8, -0.8)
    L.gesture(t + 38.2, t + 39.8, 'point', at=(-5.3, 9.6, 4.4))
    F(L, t + 38.2, 'wow', 'wide', 'up', '!', 1.0)
    s.sfx(t + 38.3, 'ding', 0.8)
    S(s, t + 37.6, ['lion'], 'medium')
    R(s, t + 39.6, -9.6, -2.6, 9.6, 0.4, 6.4)
    L.sprint(t + 41.6, t + 43.0, (-5.2, 8.9))
    s.sfx(t + 41.8, 'whoosh', 0.5)
    L.jump(t + 43.4, 1.0, 0.7)
    L.jump(t + 44.6, 1.2, 0.7)
    s.sfx(t + 43.5, 'boing', 0.6)
    s.sfx(t + 44.7, 'boing', 0.7)
    F(L, t + 45.4, 'frown', 'open', 'angry')
    R(s, t + 42.6, -9.6, -1.6, 9.2, -0.4, 6.0)
    # Santa shakes the tree... the snow lands on Lion
    Sa.walk(t + 41.0, t + 46.2, (-5.9, 9.0))
    T.walk(t + 41.0, t + 52.0, (-4.0, 8.5))
    Sa.gesture(t + 46.8, t + 48.4, 'push')
    s.sfx(t + 46.9, 'rustle', 0.8)
    snow_on(s, L, t + 47.6, t + 49.6, frm_h=3.2, scale=2.0)
    F(L, t + 48.0, 'wavy', 'wide', 'sad')
    L.shake_head(t + 49.6, t + 50.6)
    burst(s, t + 49.6, -5.2, 8.9, 1.7, 2.2, 21)
    s.sfx(t + 49.7, 'whoosh', 0.5)
    R(s, t + 46.6, -9.6, -2.0, 9.2, -0.4, 5.4)
    S(s, t + 48.4, ['lion'], 'close')
    # Turtle's idea: Santa lifts him up high
    F(T, t + 51.0, 'grin', 'wide', 'up', 'idea', 1.0)
    s.sfx(t + 51.0, 'ding', 0.7)
    S(s, t + 50.8, ['turtle', 'santa'], 'medium')
    T.walk(t + 52.0, t + 52.8, (-5.6, 8.9))
    Sa.gesture(t + 52.8, t + 56.6, 'hold_up')
    attach(T, t + 53.0, t + 56.6, Sa, dx=0.15, dD=-0.1, h=2.3, sit=False)
    T.gesture(t + 53.4, t + 54.6, 'reach', at=(-5.35, 9.6, 4.1))
    s.sfx(t + 53.0, 'whoosh_up', 0.5)
    T.hold(t + 54.6, t + 60.6, 'gift_box#0', 'R')
    T.gesture(t + 54.8, t + 56.4, 'hold_up', hand='R')
    s.sfx(t + 54.7, 'pop', 0.6)
    F(T, t + 54.8, 'grin', 'wide', 'up', 'sparkle', 1.0)
    R(s, t + 53.0, -8.6, -3.6, 9.3, 0.6, 4.8)
    Sa.mode(t + 55.2, t + 56.6, 'tremble')
    F(Sa, t + 55.2, 'wow', 'wide', 'up', 'sweat', 1.4)
    Sa.fall(t + 56.6, 1.6)
    s.sfx(t + 56.8, 'thump', 0.8)
    # Turtle lands on Santa's soft belly - boing - and down
    tt_ = t + 56.6
    place(T, tt_, -6.2, 8.9, 2.3)
    T.rise(tt_, tt_ + 0.4, 2.3, 1.2)
    T.rise(tt_ + 0.4, tt_ + 0.8, 1.2, 1.8)
    T.rise(tt_ + 0.8, tt_ + 1.3, 1.8, 0.0)
    T.slide(tt_ + 0.4, tt_ + 1.3, (-4.6, 8.7))
    s.sfx(tt_ + 0.4, 'boing', 0.8)
    S(s, tt_ - 0.2, ['santa', 'turtle'], 'full')
    # the tag: Lion's face! Lion's present is a woolly hat (Santa keeps the crown... in his beard)
    F(T, t + 58.2, 'grin', 'wide', 'up')
    R(s, t + 58.2, -5.6, -3.6, 8.7, 0.2, 1.6)
    L.walk(t + 58.8, t + 59.8, (-3.0, 8.6))
    T.gesture(t + 59.8, t + 60.6, 'offer')
    L.hold(t + 60.6, t + 62.2, 'gift_box#0', 'R')
    L.hold(t + 62.2, t + 64.6, 'open_gift#0', 'R')
    s.sfx(t + 62.2, 'pop', 0.7)
    S(s, t + 59.6, ['lion', 'turtle'], 'medium')
    arc(s, 'wool_hat', t + 62.3, t + 63.2, (-2.6, 8.5, 1.3), (-3.0, 8.48, 1.56), 0.8, scale=1.5, spin=1.0)
    L.sp['acc_off'] = [(t + 63.0, END + 1.0)]
    L.hold(t + 63.0, t + 64.4, 'crown', 'L')
    L.sp.setdefault('head_items', []).extend([(t + 63.2, HAT_OFF, 'wool_hat', 1.5, 0.55), (HAT_BACK, END, 'wool_hat', 1.5, 0.55)])
    s.sfx(t + 63.2, 'tada', 0.8)
    F(L, t + 63.2, 'grin', 'heart', 'up', 'heart', 1.4)
    S(s, t + 62.4, ['lion'], 'close')
    L.gesture(t + 64.0, t + 64.8, 'offer', hand='L')
    Sa.walk(t + 62.6, t + 64.0, (-4.5, 8.8))
    Sa.gesture(t + 64.6, t + 65.4, 'reach', at=(-3.0, 8.6, 1.2))
    into_beard(s, Sa, t + 65.4, 0.8)
    Sa.hold(t + 64.8, t + 65.4, 'crown', 'R')
    F(Sa, t + 65.6, 'grin', 'wide', 'up', 'sparkle', 1.0)
    S(s, t + 64.2, ['santa', 'lion'], 'medium')
    L.skip(t + 66.4, t + 68.6, (0.6, 8.6))
    s.sfx(t + 66.6, 'giggle', 0.5)
    S(s, t + 66.4, ['lion'], 'medium', move=0.8)
    # tick!
    Sa.hold(t + 68.6, t + 71.6, 'gift_list#1', 'R')
    s.prop('gift_list', t + 69.0, t + 71.4, -4.95, 8.3, 1.0, scale=2.4, var=1)
    s.sfx(t + 69.4, 'ding', 0.8)
    R(s, t + 69.0, -6.6, -3.2, 8.3, 0.6, 3.6)
    # another parachute far away - over to the waterfall!
    P.walk(t + 60.0, t + 66.0, (-1.4, 8.2))
    P.face(t + 71.6, 0.8)
    P.gesture(t + 71.8, t + 73.6, 'point', at=(22.0, 32.0, 8.0))
    F(P, t + 71.8, 'grin', 'wide', 'up', '!', 1.0)
    chute(s, t + 70.6, t + 77.0, (14.0, 30.0, 12.0), (24.0, 34.0, 0.0), var=1, scale=2.6)
    S(s, t + 71.6, ['penguin'], 'medium')
    R(s, t + 73.2, -4.0, 22.0, 18.0, -0.5, 11.0)
    # off we go: Lion carries Turtle, Santa waddles... and falls face first into the snow
    tg = t + 75.6
    L.walk(tg, tg + 0.8, (-3.8, 8.6))
    L.gesture(tg + 0.6, TC + 9.6, 'carry')
    T.carried_by(tg + 0.8, TC + 9.6, L, dx=-0.45, dD=-0.12, h=0.55)
    L.walk(tg + 1.2, tg + 9.0, (14.0, 8.8))
    P.waddle(tg + 0.6, tg + 8.4, (14.0, 8.4))
    Sa.walk(tg + 0.4, tg + 3.0, (-0.4, 9.0))
    Sa.fall(tg + 3.2, 1.6)
    s.sfx(tg + 3.3, 'snowfall', 0.8)
    burst(s, tg + 3.3, -0.2, 8.9, 0.4, 2.0, 31)
    F(Sa, tg + 4.4, 'laugh', 'open', 'up')
    belly(s, Sa, tg + 4.6)
    Sa.walk(tg + 5.2, tg + 9.4, (12.0, 9.0))
    S(s, tg, ['lion', 'turtle', 'penguin'], 'full')
    S(s, tg + 3.0, ['santa'], 'medium')
    S(s, tg + 5.8, ['santa'], 'full', move=1.0)


# ============================================================================= C: frozen waterfall
def part_c(s, Sa, P, L, T, B):
    t = TC
    dip(s, t)
    falls(s, t)
    s.sfx(t + 0.3, 'wind', 0.4)
    # Bobo the skater
    place(B, t, -4.0, 12.6)
    B.slide(t, t + 7.0, (2.0, 11.2), (5.0, 12.8), (1.0, 13.8), (-3.0, 12.2))
    B.spin(t + 3.0, t + 4.2, 1)
    B.gesture(t, t + 3.0, 'wave_both')
    B.gesture(t + 4.2, t + 7.0, 'arms_up')
    F(B, t, 'grin', 'wide', 'up', 'notes', 1.6)
    for k in (0.4, 2.4, 5.0):
        s.sfx(t + k, 'skate', 0.7)
    S(s, t, ['polarbear'], 'full')
    S(s, t + 2.6, ['polarbear'], 'medium')
    R(s, t + 4.6, -9.0, 11.0, 15.0, -0.5, 10.0)
    S(s, t + 7.2, ['polarbear'], 'medium')
    # the friends arrive
    place(Sa, t, -15.0, 8.7)
    place(L, t, -16.6, 8.4)
    place(P, t, -13.6, 8.0)
    Sa.walk(t + 5.8, t + 9.8, (-5.8, 8.7))
    L.walk(t + 5.8, t + 9.6, (-3.4, 8.4))
    P.waddle(t + 5.8, t + 9.6, (-1.8, 8.0))
    tl = t + 9.6
    place(T, tl, -2.6, 8.1)
    # Bobo skids to a stop - snow spray into Lion's face
    B.slide(t + 8.6, t + 10.6, (-2.4, 9.6))
    s.sfx(t + 10.2, 'skate', 0.9)
    s.sfx(t + 10.4, 'whoosh', 0.7)
    burst(s, t + 10.6, -3.2, 8.4, 1.3, 2.0, 41)
    F(L, t + 10.7, 'wow', 'wide', 'up')
    L.shake_head(t + 11.4, t + 12.2)
    B.gesture(t + 11.0, t + 12.4, 'wave_both')
    Sa.gesture(t + 11.2, t + 12.4, 'wave')
    F(B, t + 11.0, 'grin', 'wide', 'up')
    S(s, t + 9.4, ['polarbear', 'lion'], 'medium')
    S(s, t + 11.6, ['santa', 'polarbear'], 'medium')
    # the blue present on the ice
    s.prop('gift_box', t, t + 36.6, 3.6, 12.0, 0.0, scale=1.7, var=1)
    P.gesture(t + 13.0, t + 14.6, 'point', at=(3.6, 12.0, 0.3))
    F(P, t + 13.0, 'grin', 'wide', 'up', '!', 1.0)
    s.sfx(t + 13.1, 'ding', 0.7)
    R(s, t + 13.4, -2.6, 8.0, 12.2, -0.4, 3.6)
    # Lion on the ice: slip, spin, slide away
    L.walk(t + 15.6, t + 16.6, (-0.8, 9.8))
    L.slide(t + 16.8, t + 19.0, (4.2, 13.6))
    L.spin(t + 16.8, t + 18.8, 3)
    F(L, t + 16.8, 'wow', 'dizzy', 'up')
    s.sfx(t + 16.8, 'slide_up', 0.7)
    s.sfx(t + 17.4, 'whoosh', 0.6)
    L.fall(t + 19.0, 1.4)
    s.sfx(t + 19.0, 'thump', 0.7)
    S(s, t + 15.6, ['lion'], 'full', move=0.6)
    S(s, t + 19.0, ['lion'], 'medium')
    L.sit(t + 20.4, t + 29.0)
    L.gesture(t + 21.0, t + 22.2, 'reach', at=(3.6, 12.0, 0.3))
    L.squash(t + 22.2, 0.8, 0.2)
    F(L, t + 22.2, 'frown', 'open', 'sad', 'sweat', 1.2)
    # Santa is too heavy - CREAK - tiptoe back
    Sa.walk(t + 22.6, t + 23.6, (-4.2, 9.7))
    s.sfx(t + 23.6, 'icecreak', 0.9)
    Sa.mode(t + 23.8, t + 25.0, 'tremble')
    F(Sa, t + 23.8, 'wow', 'wide', 'up', 'sweat', 1.4)
    Sa.tiptoe(t + 25.0, t + 26.4, (-5.8, 8.7))
    S(s, t + 22.6, ['santa'], 'medium')
    # Pingo belly-slides... right past the present, into the snowbank
    P.mode(t + 26.6, t + 29.0, 'bellyslide', dir=1)
    P.slide(t + 26.6, t + 29.0, (9.6, 14.9))
    s.sfx(t + 26.6, 'slide_up', 0.7)
    F(P, t + 26.6, 'grin', 'wide', 'up')
    P.hide(t + 29.0, t + 36.0)
    s.sfx(t + 29.0, 'snowcrunch', 0.9)
    s.sfx(t + 29.1, 'thump', 0.6)
    S(s, t + 26.4, ['penguin'], 'medium')
    R(s, t + 28.4, 5.0, 14.0, 15.4, -0.4, 4.2)
    # Lion wobbles back to the shore
    L.slide(t + 29.0, t + 32.0, (-0.6, 9.5))
    L.mode(t + 29.0, t + 32.0, 'tremble')
    # Bobo is heavy too... everybody looks at little Turtle - idea!
    B.walk(t + 30.4, t + 31.2, (-1.4, 9.9))
    s.sfx(t + 31.2, 'icecreak', 0.8)
    F(B, t + 31.2, 'wow', 'wide', 'up', 'sweat', 1.2)
    B.walk(t + 31.8, t + 32.6, (-1.6, 9.0))
    S(s, t + 30.2, ['polarbear'], 'medium')
    F(T, t + 32.6, 'grin', 'wide', 'up', 'idea', 1.0)
    s.sfx(t + 32.6, 'ding', 0.7)
    S(s, t + 32.4, ['turtle'], 'close')
    # curling: Bobo sends Turtle sliding
    T.walk(t + 33.0, t + 33.8, (-1.0, 9.2))
    B.gesture(t + 33.6, t + 34.4, 'push')
    T.mode(t + 34.2, t + 36.6, 'bellyslide', dir=1)
    T.slide(t + 34.2, t + 36.6, (3.4, 11.8))
    s.sfx(t + 34.2, 'slide_up', 0.6)
    s.sfx(t + 34.4, 'skate', 0.6)
    S(s, t + 33.4, ['turtle'], 'medium', move=0.8)
    T.hold(t + 36.6, t + 48.4, 'gift_box#1', 'R')
    s.sfx(t + 36.6, 'pop', 0.6)
    T.mode(t + 36.6, t + 38.4, 'bellyslide', dir=1)
    T.slide(t + 36.6, t + 38.4, (5.6, 11.6))
    T.mode(t + 38.4, t + 41.2, 'tremble')
    F(T, t + 38.4, 'wow', 'wide', 'up', 'sweat', 1.6)
    s.sfx(t + 38.5, 'icecreak', 0.7)
    R(s, t + 37.6, 2.0, 8.4, 11.6, -0.4, 2.6)
    # Pingo climbs out of the snowbank and waddles round the lake
    place(P, t + 36.0, 10.2, 14.6)
    P.rise(t + 36.0, t + 36.6, 0.6, 0.0)
    s.sfx(t + 36.0, 'pop', 0.4)
    P.waddle(t + 37.0, t + 46.0, (11.2, 9.2), (1.6, 8.4))
    # a ROPE out of the beard!
    beard(s, Sa, t + 41.0, 'rope', hold=0.8)
    S(s, t + 40.8, ['santa'], 'medium')
    Sa.walk(t + 41.4, t + 42.0, (-3.0, 9.0))
    arc(s, 'rope', t + 42.0, t + 42.8, (-2.6, 9.0, 1.4), (5.4, 11.5, 0.6), 1.2, scale=1.2, spin=1.0)
    s.sfx(t + 42.0, 'whoosh', 0.7)

    def turtle_pt(tt):
        x, D, h = T.world_pos(tt)
        return (x, D - 0.1, h + 0.6)
    s.add_string(t + 42.8, t + 46.4, Sa, turtle_pt, hand='R')
    T.gesture(t + 42.8, t + 46.4, 'hold_up', hand='L')
    R(s, t + 42.6, -6.0, 7.6, 10.6, -0.4, 3.8)
    for a, x in ((Sa, -3.0), (B, -4.4), (L, -5.8)):
        a.walk(t + 42.4, t + 43.2, (x, 9.0))
        a.face(t + 43.2, 0.7)
        a.mode(t + 43.4, t + 46.2, 'pull', side=-1)
    F(Sa, t + 43.4, 'frown', 'wide', 'angry')
    s.sfx(t + 43.6, 'stretch', 0.6)
    T.mode(t + 43.6, t + 46.0, 'bellyslide', dir=-1)
    T.slide(t + 43.6, t + 46.0, (-1.6, 9.4))
    s.sfx(t + 43.8, 'slide_down', 0.6)
    S(s, t + 44.0, ['turtle'], 'medium', move=0.8)
    for a in (Sa, B, L):
        a.fall(t + 46.2, 1.6)
    s.sfx(t + 46.2, 'thump', 0.8)
    s.sfx(t + 46.5, 'cheer', 0.6)
    T.gesture(t + 46.4, t + 48.0, 'hold_up', hand='R')
    F(T, t + 46.4, 'grin', 'wide', 'up', 'sparkle', 1.2)
    R(s, t + 46.0, -7.4, 1.0, 9.6, -0.4, 3.6)
    # the tag: Bobo! A red sled
    S(s, t + 48.4, ['turtle', 'polarbear'], 'medium')
    T.walk(t + 47.6, t + 48.4, (-2.4, 9.2))
    T.gesture(t + 48.4, t + 49.2, 'offer')
    B.hold(t + 49.2, t + 50.6, 'gift_box#1', 'R')
    F(B, t + 49.2, 'o', 'wide', 'up', '!', 1.0)
    B.hold(t + 50.6, t + 52.0, 'open_gift#1', 'R')
    s.sfx(t + 50.6, 'pop', 0.7)
    arc(s, 'sled', t + 50.8, t + 51.6, (-3.0, 9.3, 1.2), (-4.6, 8.9, 0.0), 1.2, scale=3.4)
    s.prop('sled', t + 51.6, t + 66.0, -4.6, 8.9, 0.0, scale=3.4)
    s.sfx(t + 51.6, 'tada', 0.8)
    F(B, t + 51.6, 'grin', 'heart', 'up', 'heart', 1.6)
    B.dance(t + 52.2, t + 55.0, 'bounce')
    S(s, t + 51.0, ['polarbear'], 'close')
    S(s, t + 53.0, ['polarbear'], 'full')
    Sa.hold(t + 54.0, t + 56.0, 'gift_list#2', 'R')
    s.prop('gift_list', t + 54.2, t + 56.0, -5.2, 8.6, 1.0, scale=2.4, var=2)
    s.sfx(t + 54.4, 'ding', 0.8)
    R(s, t + 54.2, -6.8, -3.4, 8.6, 0.6, 3.6)
    # Bobo's tummy rumbles - a FISH out of the beard
    B.gesture(t + 55.6, t + 57.0, 'tummy')
    s.sfx(t + 55.8, 'rumble', 0.8)
    F(B, t + 55.8, 'wavy', 'wide', 'sad')
    S(s, t + 55.6, ['polarbear'], 'medium')
    beard(s, Sa, t + 57.2, 'fish', hold=1.4)
    Sa.gesture(t + 58.4, t + 59.0, 'offer')
    B.hold(t + 58.8, t + 59.6, 'fish', 'L')
    B.gesture(t + 58.8, t + 59.6, 'eat', hand='L')
    s.sfx(t + 59.6, 'gulp', 0.9)
    F(B, t + 59.7, 'grin', 'heart', 'up', 'heart', 1.2)
    S(s, t + 57.0, ['santa', 'polarbear'], 'medium')
    for a in (Sa, L, T, P):
        a.laugh(t + 60.0, t + 61.6)
    s.sfx(t + 60.1, 'laugh', 0.6)
    belly(s, Sa, t + 60.0)
    S(s, t + 60.0, ['santa', 'lion', 'turtle', 'penguin'], 'medium')
    # Pingo: what about my present? There - over the bamboo hills!
    F(P, t + 62.0, 'frown', 'open', 'sad')
    P.face(t + 62.6, 0.8)
    P.gesture(t + 63.0, t + 64.8, 'point', at=(24.0, 40.0, 8.0))
    F(P, t + 63.0, 'grin', 'wide', 'up', '!', 1.0)
    chute(s, t + 62.4, t + 68.0, (18.0, 38.0, 12.0), (26.0, 42.0, 4.0), var=2, scale=3.0)
    S(s, t + 62.0, ['penguin'], 'close')
    R(s, t + 64.6, -4.0, 26.0, 22.0, -0.5, 12.0)
    # on Bobo's new sled! (too heavy...)
    ts = t + 66.0
    sled_ride(s, ts, ts + 4.0, [(-4.6, 8.9), (-4.6, 8.9)], [(Sa, -0.6), (L, 0.5), (T, 1.25)])
    place(P, ts, -3.4, 8.4)
    B.walk(ts, ts + 0.6, (-1.6, 8.9))
    B.face(ts + 0.6, 0.6)

    def sled_front(tt):
        return (-3.0, 8.95, 0.2)
    s.add_string(ts + 0.6, ts + 4.0, B, sled_front, hand='L')
    B.mode(ts + 0.8, ts + 3.4, 'pull', side=1)
    F(B, ts + 0.8, 'frown', 'wide', 'angry', 'sweat', 1.6)
    s.sfx(ts + 1.0, 'stretch', 0.6)
    S(s, ts, ['santa', 'lion', 'turtle', 'polarbear'], 'medium')
    # Pingo jumps on the back: whoosh!
    P.waddle(ts + 2.4, ts + 3.4, (-5.6, 8.6))
    F(P, ts + 3.0, 'grin', 'wide', 'up')
    s.sfx(ts + 4.0, 'whoosh', 0.8)
    s.sfx(ts + 4.1, 'sleighbells', 0.5)
    tr = ts + 4.0
    sled_ride(s, tr, tr + 6.0, [(-4.6, 8.9), (16.0, 9.0)], [(Sa, -0.6), (L, 0.5), (T, 1.25), (P, -1.5)])
    B.run(tr - 0.2, tr + 6.0, (19.4, 9.0))

    def sled_front2(tt, tr=tr):
        x = lerp(-4.6, 16.0, clamp((tt - tr) / 6.0)) + 1.6
        return (x, 8.95, 0.2)
    s.add_string(tr, tr + 6.0, B, sled_front2, hand='L')
    F(Sa, tr, 'laugh', 'open', 'up')
    S(s, tr, ['santa', 'lion', 'polarbear'], 'medium', move=0.6)
    S(s, tr + 3.0, ['turtle', 'penguin', 'santa'], 'medium', move=0.6)


# ============================================================================= D: snowy bamboo forest
def part_d(s, Sa, P, L, T, B):
    t = TD
    dip(s, t)
    loc, tb = bamboo_forest(s, t)
    s.sfx(t + 0.2, 'sleighbells', 0.5)
    # the sled zooms in... and crashes into a bamboo clump - snow on everybody
    sled_ride(s, t, t + 2.4, [(-20.0, 9.0), (-7.6, 9.0)], [(Sa, -0.6), (L, 0.5), (T, 1.25), (P, -1.5)])
    place(B, t, -16.4, 9.0)
    B.run(t, t + 2.4, (-6.0, 9.2))
    s.sfx(t + 2.4, 'crash', 0.8)
    s.prop('sled', t + 2.4, t + 70.0, -7.6, 9.12, 0.0, scale=3.4)
    for a in (Sa, L, T, P):
        a.squash(t + 2.4, 0.8, 0.2)
    B.fall(t + 2.4, 1.4)
    for i, a in enumerate((Sa, L, T, P, B)):
        snow_on(s, a, t + 2.8 + 0.15 * i, t + 6.4, frm_h=4.4, scale=1.8)
    R(s, t, -14.0, -2.0, 9.6, -0.4, 5.6, move=1.6)
    S(s, t + 3.2, ['santa', 'lion', 'turtle', 'penguin'], 'medium')
    belly(s, Sa, t + 4.2)
    for a in (L, T, P):
        a.shake_head(t + 6.0, t + 6.8)
    burst(s, t + 6.4, -7.2, 8.8, 1.4, 2.6, 51)
    s.sfx(t + 6.4, 'whoosh', 0.5)
    # Pingo's present at the top of the tallest bamboo!
    for a, x in ((Sa, -4.8), (L, -2.6), (T, -1.4), (P, -0.2)):
        a.walk(t + 7.0, t + 8.4, (x, 8.6 if a is not Sa else 8.9))
    B.walk(t + 7.0, t + 8.6, (-3.8, 9.6))
    P.face(t + 8.6, 0.5)
    P.gesture(t + 8.8, t + 10.6, 'point', at=(4.4, 9.7, 7.4))
    F(P, t + 8.8, 'grin', 'wide', 'up', '!', 1.0)
    s.sfx(t + 8.9, 'ding', 0.8)
    S(s, t + 8.6, ['penguin'], 'medium')
    R(s, t + 10.4, -1.0, 8.0, 9.7, -0.4, 8.6)
    P.walk(t + 12.4, t + 13.2, (3.2, 9.3))
    for k in range(3):
        P.jump(t + 13.4 + 0.7 * k, 0.4, 0.5)
        s.sfx(t + 13.5 + 0.7 * k, 'squeak', 0.5)
    S(s, t + 13.2, ['penguin'], 'full')
    # Lion climbs... and slides down
    L.walk(t + 13.0, t + 14.6, (4.0, 9.5))
    L.climb(t + 15.0, t + 16.6, 0.0, 2.4)
    L.rise(t + 16.8, t + 17.3, 2.4, 0.0)
    s.sfx(t + 16.8, 'slide_down', 0.8)
    L.fall(t + 17.3, 1.4)
    s.sfx(t + 17.3, 'thump', 0.7)
    F(L, t + 16.8, 'wow', 'wide', 'up')
    S(s, t + 15.0, ['lion'], 'full')
    P.walk(t + 14.4, t + 15.4, (1.4, 8.8))
    L.walk(t + 18.8, t + 19.6, (2.2, 9.0))
    # Bobo bends the bamboo down
    F(B, t + 18.2, 'grin', 'wide', 'up', 'idea', 1.0)
    s.sfx(t + 18.2, 'ding', 0.6)
    S(s, t + 18.0, ['polarbear'], 'medium')
    B.walk(t + 18.8, t + 20.4, (3.6, 9.5))
    B.gesture(t + 20.4, t + 28.4, 'hold_up')
    tip_end = bamboo_tip(tb, t + 23.0)
    B.walk(t + 20.8, t + 23.0, (tip_end[0] + 2.8, 9.5))
    B.mode(t + 23.0, t + 28.4, 'pull', side=1)
    s.sfx(t + 20.8, 'creak', 0.8)
    s.sfx(t + 22.0, 'stretch', 0.6)
    R(s, t + 20.4, -4.6, 7.0, 9.8, -0.4, 7.6)
    # Pingo jumps up and grabs his present - and hangs on
    P.walk(t + 21.6, t + 23.0, (tip_end[0] + 0.2, 9.4))
    tg = t + 23.4
    gx, gD, gh = tip_end
    P.rise(tg, tg + 0.4, 0.0, gh - 1.55)
    P.slide(tg, tg + 0.4, (gx + 0.1, gD + 0.05))
    P.gesture(tg, t + 28.6, 'hold_up')
    P.no_shadow(tg, t + 32.0)
    s.sfx(tg + 0.3, 'pop', 0.6)
    F(P, tg + 0.4, 'grin', 'wide', 'up', 'sparkle', 1.0)

    def gift_on_tip(tt):
        x, D, h = bamboo_tip(tb, tt)
        return (x + 0.1, D - 0.1, h - 0.95)
    s.props.append((t + 23.8, t + 28.6, 'gift_box', gift_on_tip, 1.6, 2))
    S(s, tg, ['penguin'], 'medium')
    # Bobo's nose tickles... ACHOO - he lets go!
    F(B, t + 25.4, 'wavy', 'wide', 'up', '!', 0.8)
    S(s, t + 25.2, ['polarbear'], 'close')
    B.gesture(t + 27.6, t + 28.8, 'cover_mouth')
    s.sfx(t + 28.2, 'achoo', 0.9)
    B.squash(t + 28.2, 0.8, 0.3)
    F(P, t + 27.2, 'wow', 'wide', 'up', 'sweat', 1.2)
    # SPROING: Pingo is launched over the forest - right into Santa's beard
    tl = t + 28.6
    p0 = bamboo_tip(tb, tl)
    sx, sD = -4.8, 8.9
    P.mode(tl, tl + 3.0, 'float')
    P.spin(tl, tl + 3.0, 4)
    n = 14
    for k in range(n):
        a0 = tl + 3.0 * k / n
        a1 = tl + 3.0 * (k + 1) / n

        def ph(u, p0=p0):
            return (lerp(p0[0], sx, u), lerp(p0[1], sD - 0.15, u), lerp(p0[2] - 1.0, BEARD - 0.6, u) + 9.0 * 4 * u * (1 - u))
        u0, u1 = k / n, (k + 1) / n
        P.slide(a0, a1, ph(u1)[:2])
        P.rise(a0, a1, max(0.0, ph(u0)[2]), max(0.0, ph(u1)[2]))
    P.hold(tl, tl + 3.0, 'gift_box#2', 'R')
    s.sfx(tl, 'twang', 0.9)
    s.sfx(tl + 0.2, 'whoosh_up', 0.8)
    F(P, tl, 'wow', 'wide', 'up')
    R(s, tl - 0.2, -8.0, 9.0, 12.0, -0.4, 11.0)
    P.hide(tl + 3.0, t + 34.6)
    into_beard(s, Sa, tl + 3.0, 3.4)
    s.sfx(tl + 3.0, 'boing', 0.6)
    Sa.mode(tl + 3.0, tl + 4.0, 'tremble')
    S(s, tl + 2.6, ['santa'], 'close')
    # where's Pingo? Santa giggles - tickles!
    for a in (L, T, B):
        F(a, tl + 3.6, 'o', 'wide', 'up', '?', 1.4)
        a.look_at(tl + 3.6, tl + 5.4, (6.0, 9.0, 6.0))
    Sa.laugh(tl + 4.2, tl + 5.6)
    s.sfx(tl + 4.3, 'giggle', 0.7)
    S(s, tl + 3.8, ['lion', 'turtle', 'polarbear'], 'medium')
    S(s, tl + 4.8, ['santa'], 'medium')
    beard(s, Sa, t + 34.0, None)
    tp = t + 34.6
    place(P, tp, sx + 0.55, sD - 0.2, 1.3)
    P.rise(tp, tp + 0.5, 1.3, 0.0)
    P.slide(tp, tp + 0.5, (sx + 1.2, sD - 0.3))
    P.hold(tp, t + 40.4, 'gift_box#2', 'R')
    F(P, tp, 'grin', 'dizzy', 'up', 'stars', 1.4)
    s.sfx(tp + 0.5, 'boing', 0.6)
    S(s, tp - 0.2, ['santa', 'penguin'], 'medium')
    for a in (Sa, L, T, B, P):
        a.laugh(tp + 1.2, tp + 3.0)
    belly(s, Sa, tp + 1.2)
    s.sfx(tp + 1.3, 'laugh', 0.6)
    S(s, tp + 1.2, ['santa', 'lion', 'turtle', 'polarbear', 'penguin'], 'medium')
    # (mid SUBSCRIBE) Pingo's present: a golden star
    s.subscribe(t + 38.6, 'santa')
    P.hold(t + 40.4, t + 41.2, 'open_gift#2', 'R')
    s.sfx(t + 40.4, 'pop', 0.7)
    P.hold(t + 41.2, TF + 37.0, 'xmas_star', 'R')
    P.gesture(t + 41.2, t + 43.4, 'hold_up', hand='R')
    s.sfx(t + 41.3, 'sparkle', 0.8)
    F(P, t + 41.2, 'grin', 'heart', 'up', 'heart', 1.6)
    S(s, t + 38.6, ['penguin'], 'medium')
    S(s, t + 41.0, ['penguin'], 'close')
    Sa.hold(t + 44.0, t + 50.8, 'gift_list#3', 'R')
    s.prop('gift_list', t + 44.2, t + 46.8, sx - 0.55, sD - 0.5, 1.0, scale=2.4, var=3)
    s.sfx(t + 44.4, 'ding', 0.8)
    R(s, t + 44.2, sx - 2.2, sx + 1.4, sD - 0.5, 0.6, 3.6)
    # only Turtle's face is left on the list
    T.walk(t + 46.0, t + 47.2, (sx + 1.6, 8.6))
    T.look_at(t + 47.2, t + 49.4, (sx + 0.4, sD - 0.3, 1.4))
    F(T, t + 47.4, 'smile', 'wide', 'up', 'heart', 1.2)
    Sa.gesture(t + 48.4, t + 49.8, 'scratch', hand='L')
    F(Sa, t + 48.4, 'o', 'wide', 'up', '?', 1.2)
    S(s, t + 47.0, ['turtle', 'santa'], 'medium')
    # something golden rolls far away on the mountain
    P.face(t + 50.6, 0.8)
    P.gesture(t + 50.8, t + 52.6, 'point', at=(26.0, 40.0, 6.0))
    F(P, t + 50.8, 'wow', 'wide', 'up', '!', 1.0)
    s.sfx(t + 50.9, 'ooh', 0.5)
    S(s, t + 50.6, ['penguin', 'turtle'], 'medium')
    move(s, 'pinecone_gold', t + 51.0, t + 58.0, [(18.0, 34.0, 6.0), (30.0, 36.0, 2.0)], scale=6.0,
         rot=lambda tt: tt * 3.0)
    R(s, t + 52.6, -2.0, 28.0, 22.0, -0.5, 12.0)
    F(T, t + 55.2, 'grin', 'heart', 'up', 'heart', 1.2)
    S(s, t + 55.2, ['turtle'], 'close')
    # off up the mountain: Lion carries Turtle on his shoulders, Santa sweats
    L.walk(t + 56.4, t + 57.2, (sx + 2.6, 8.6))
    attach(T, t + 57.6, TE - 0.01, L, dx=0.0, dD=-0.06, h=1.62)
    L.walk(t + 58.0, t + 66.0, (16.0, 9.0))
    B.walk(t + 57.6, t + 66.0, (3.0, 8.8), (14.0, 9.0))
    P.waddle(t + 57.6, t + 66.0, (13.0, 8.4))
    Sa.walk(t + 58.4, t + 66.0, (6.0, 9.0))
    F(Sa, t + 60.0, 'wavy', 'wide', 'sad', 'sweat', 1.8)
    Sa.sit(t + 64.0, t + 70.0)
    belly(s, Sa, t + 66.0)
    S(s, t + 58.0, ['lion', 'turtle', 'polarbear'], 'full')
    S(s, t + 61.4, ['santa'], 'medium')
    S(s, t + 64.6, ['santa'], 'close')


# ============================================================================= E: snowy mountain slope - the sled chase
def part_e(s, Sa, P, L, T, B):
    t = TE
    dip(s, t)
    slope(s, t)
    s.sfx(t + 0.3, 'wind', 0.6)
    # the golden snowball rolls by... and grows
    for k, (x0, x1, sc) in enumerate(((-8.0, 0.0, 1.0), (0.0, 8.0, 1.5), (8.0, 16.0, 2.0), (16.0, 25.0, 2.6))):
        a0 = t + 1.0 + k * 4.0
        s.roll('snowball', a0, a0 + 4.0, [(x0, 9.4), (x1, 9.4)], scale=sc, radius=0.1, var=1)
    s.sfx(t + 1.0, 'rumble', 0.4)
    # push off!
    riders = [(B, 1.6), (Sa, 0.4), (L, -0.8), (T, -1.6), (P, -2.4)]
    sled_ride(s, t, t + 2.4, [(-12.0, 9.0), (-12.0, 9.0)], riders)
    F(Sa, t + 0.4, 'grin', 'wide', 'up')
    R(s, t, -16.0, -4.0, 9.6, -0.4, 5.4)
    s.sfx(t + 2.4, 'sleighbells', 0.7)
    s.sfx(t + 2.5, 'whoosh', 0.8)
    tr = t + 2.4
    sled_ride(s, tr, tr + 15.6, [(-12.0, 9.0), (-2.0, 8.6), (6.0, 9.4), (14.0, 8.8), (22.0, 9.0)], riders, hop=(tr + 9.0, tr + 10.6, 1.6))
    for k in range(5):
        s.sfx(tr + 0.6 + 3.0 * k, 'whoosh', 0.5)
    s.sfx(tr + 9.0, 'whoosh_up', 0.8)
    s.sfx(tr + 10.6, 'thump', 0.7)
    for a in riders:
        F(a[0], tr, 'grin', 'wide', 'up')
    F(P, tr + 2.0, 'wow', 'wide', 'up')
    P.gesture(tr + 2.0, tr + 5.0, 'cover_eyes')
    Sa.sp.setdefault('beard_puff', []).append((tr + 3.0, tr + 5.0))
    belly(s, Sa, tr + 3.4)
    T.gesture(tr + 6.0, tr + 8.0, 'arms_up')
    S(s, tr, ['polarbear', 'santa', 'lion', 'turtle', 'penguin'], 'medium', move=0.6)
    S(s, tr + 2.4, ['penguin', 'turtle'], 'close', move=0.5)
    S(s, tr + 4.6, ['santa'], 'close', move=0.5)
    S(s, tr + 7.0, ['turtle', 'lion'], 'medium', move=0.5)
    R(s, tr + 8.6, 2.0, 16.0, 10.0, -0.4, 6.6, move=1.2)
    # the jump: Lion's woolly hat flies off... into Santa's beard
    hat_end = HAT_OFF
    move(s, 'wool_hat', hat_end, hat_end + 1.0, [(lerp(-12.0, 22.0, 0.6) - 0.8, 9.0, 3.6), (lerp(-12.0, 22.0, 0.66) + 0.4, 8.9, BEARD + 0.9)],
         scale=1.45, rot=lambda tt: tt * 6.0)
    s.sfx(hat_end, 'whoosh_up', 0.6)
    F(L, hat_end, 'wow', 'wide', 'up', '!', 1.0)
    L.gesture(hat_end + 0.2, hat_end + 1.4, 'scratch')
    s.sfx(hat_end + 1.0, 'pop', 0.6)
    Sa.sp.setdefault('beard_puff', []).append((hat_end + 1.0, hat_end + 1.6))
    S(s, tr + 10.8, ['lion', 'santa'], 'close', move=0.5)
    # the snowball hits the big pine
    S(s, tr + 12.6, ['polarbear', 'santa'], 'medium', move=0.6)
    tb = t + 17.0
    s.sfx(tb, 'crash', 0.8)
    s.sfx(tb + 0.1, 'snowfall', 0.8)
    s.prop('snow_burst', tb, tb + 0.6, 24.6, 9.2, 1.4, scale=5.0, var=61)
    s.prop('snow_burst', tb + 0.4, tb + 1.2, 24.6, 9.2, 2.4, scale=6.0, var=62)
    s.drop('pinecone_gold', tb + 0.2, tb + 0.9, (24.4, 9.0, 2.6), (24.2, 9.0, 0.0), scale=2.2, stay=TE2 - tb - 1.0)
    R(s, tb - 0.4, 19.0, 30.0, 10.0, -0.4, 6.0)
    # ...and the sled crashes into the snow pile
    tc = t + 18.0
    sled_ride(s, tc, tc + 2.4, [(22.0, 9.0), (32.0, 9.2)], riders)
    s.sfx(tc + 2.4, 'crash', 0.9)
    s.sfx(tc + 2.5, 'snowfall', 0.9)
    pops = {P: tc + 4.0, L: tc + 4.8, T: tc + 5.6, B: tc + 6.4, Sa: tc + 7.6}
    for a, _ in riders:
        a.hide(tc + 2.4, pops[a])
    R(s, tc, 22.0, 36.0, 10.0, -0.4, 5.4, move=1.4)
    # heads pop out one by one (Santa's boots kick, like this morning)
    for i, (a, dx) in enumerate(((P, -0.9), (L, 0.2), (T, 1.1), (B, -0.1))):
        tp = tc + 4.0 + 0.8 * i
        place(a, tp, 33.0 + dx, 9.5, 0.5)
        a.rise(tp, tp + 0.3, 0.2, 0.75)
        a.no_shadow(tp, tc + 7.6)
        F(a, tp, 'wow', 'wide', 'up')
        s.sfx(tp, 'pop', 0.7)
    R(s, tc + 3.6, 29.0, 37.0, 9.4, -0.4, 4.4)
    tbst = tc + 7.6
    place(Sa, tbst, 33.0, 9.0, 1.0)
    Sa.rise(tbst, tbst + 0.4, 1.0, 2.6)
    Sa.rise(tbst + 0.4, tbst + 0.9, 2.6, 0.0)
    Sa.sit(tbst + 0.9, tbst + 3.0)
    for i, (a, dx) in enumerate(((P, -2.0), (L, -1.0), (T, 1.4), (B, 2.6))):
        a.rise(tbst, tbst + 0.6, 0.75, 0.0)
        a.slide(tbst, tbst + 0.6, (33.0 + dx, 8.8))
        a.fall(tbst + 0.6, 1.3)
    burst(s, tbst, 33.0, 9.0, 0.8, 3.4, 71)
    s.sfx(tbst, 'pop', 0.9)
    s.sfx(tbst + 0.9, 'thump', 0.8)
    belly(s, Sa, tbst + 1.2)
    for a in (L, T, B, P):
        a.laugh(tbst + 1.6, tbst + 3.4)
    s.sfx(tbst + 1.7, 'laugh', 0.7)
    # Lion's hat comes back out of the beard
    beard(s, Sa, tbst + 3.6, 'wool_hat', hold=1.0)
    Sa.gesture(tbst + 4.6, tbst + 5.2, 'offer')
    S(s, tbst, ['santa', 'lion', 'turtle', 'polarbear', 'penguin'], 'medium')
    S(s, tbst + 3.4, ['santa', 'lion'], 'medium')
    s.sfx(HAT_BACK, 'tada', 0.6)
    F(L, HAT_BACK, 'grin', 'heart', 'up', 'heart', 1.2)
    # Turtle walks to the golden thing: only a pinecone
    T.walk(tbst + 5.4, tbst + 9.0, (24.8, 8.9))
    T.hold(tbst + 9.4, TE2 + 0.2, 'pinecone_gold', 'R')
    F(T, tbst + 9.6, 'frown', 'open', 'sad')
    S(s, tbst + 7.4, ['turtle'], 'medium')
    S(s, tbst + 9.4, ['turtle'], 'close')
    F(T, tbst + 11.4, 'smile', 'wide', 'up')
    T.gesture(tbst + 11.4, tbst + 12.4, 'shrug')
    L.walk(tbst + 9.6, tbst + 11.0, (26.0, 8.9))
    L.gesture(tbst + 12.4, tbst + 13.6, 'pat')
    F(L, tbst + 12.4, 'smile', 'open', 'sad')
    S(s, tbst + 11.2, ['turtle', 'lion'], 'medium')
    # the sun goes down - the village presents are still on the ship!
    Sa.walk(tbst + 11.0, tbst + 13.0, (28.0, 9.2))
    F(Sa, tbst + 14.0, 'wow', 'wide', 'up', '!', 1.0)
    Sa.gesture(tbst + 14.2, tbst + 15.6, 'point', at='left')
    s.sfx(tbst + 14.2, 'ding', 0.7)
    S(s, tbst + 14.0, ['santa'], 'close')


def part_e2(s, Sa, P, L, T, B):
    """sunset path: pulling the ship on the sled to the village. It rolls back and chases Santa - tiny Turtle stops it"""
    t = TE2
    dip(s, t)
    path_sunset(s, t)
    # the ship sits on the long sled: Bobo + Lion pull with ropes, Santa pushes, Pingo rides on top
    ship_x = lambda tt: (lerp(-6.0, 2.0, clamp((tt - t) / 9.0)) if tt < t + 10.0 else
                         (lerp(2.0, -5.0, clamp((tt - t - 10.0) / 3.6)) if tt < t + 14.0 else
                          (-5.0 if tt < t + 18.0 else lerp(-5.0, 12.0, clamp((tt - t - 18.0) / 12.0)))))
    s.props.append((t, TF, 'sled', lambda tt: (ship_x(tt), 10.0, 0.0), 7.0, 0))
    s.props.append((t, TF, 'sky_ship', lambda tt: (ship_x(tt), 10.05, 0.35), 0.62, 1))
    for (a, dx) in ((B, 6.4), (L, 4.6)):
        place(a, t, -6.0 + dx, 9.2)
        a.face(t, 0.7)
    place(Sa, t, -10.6, 9.0)
    place(P, t, -6.0, 10.2, 0.0)
    P.hide(t, t + 30.0)
    place(T, t, -9.0, 8.6)
    for (a, dx) in ((B, 6.4), (L, 4.6)):
        a.walk(t + 0.4, t + 9.0, (2.0 + dx, 9.2))
        a.mode(t + 0.4, t + 9.0, 'pull', side=1)
        s.add_string(t, t + 10.0, a, (lambda tt: (ship_x(tt) + 3.2, 10.0, 0.9)), hand='L')
    Sa.walk(t + 0.4, t + 9.0, (-2.6, 9.4))
    Sa.gesture(t + 0.4, t + 9.0, 'push')
    T.walk(t + 0.4, t + 9.0, (-4.6, 8.6))
    F(Sa, t + 0.4, 'frown', 'wide', 'angry', 'sweat', 1.6)
    F(B, t + 0.4, 'frown', 'wide', 'angry')
    s.sfx(t + 1.0, 'creak', 0.7)
    s.sfx(t + 4.0, 'creak', 0.6)
    R(s, t, -14.0, 12.0, 11.0, -0.4, 7.0)
    S(s, t + 2.8, ['polarbear', 'lion'], 'medium', move=0.8)
    S(s, t + 5.6, ['santa'], 'medium')
    # the ropes slip - Bobo and Lion tumble, the ship rolls BACK... towards Santa
    tr = t + 10.0
    for a in (B, L):
        a.fall(tr, 1.4)
    s.sfx(tr, 'twang', 0.8)
    s.sfx(tr + 0.2, 'thump', 0.7)
    F(Sa, tr + 0.2, 'wow', 'wide', 'up', '!', 1.0)
    Sa.sprint(tr + 0.6, tr + 3.6, (-9.0, 9.2))
    s.sfx(tr + 0.6, 'slide_down', 0.8)
    s.sfx(tr + 1.2, 'rumble', 0.6)
    R(s, tr - 0.2, -14.0, 6.0, 10.6, -0.4, 6.4, move=1.0)
    # tiny Turtle steps in front of the runner... and it stops
    T.walk(tr + 0.6, tr + 2.6, (-7.6, 9.6))
    T.face(tr + 2.6, 0.7)
    T.gesture(tr + 3.0, tr + 6.0, 'stop')
    F(T, tr + 3.0, 'grin', 'wide', 'angry')
    s.sfx(tr + 3.6, 'bonk', 0.8)
    s.shake(tr + 3.6, 4.0, 0.3)
    S(s, tr + 2.6, ['turtle'], 'medium')
    F(Sa, tr + 4.0, 'wow', 'wide', 'up')
    S(s, tr + 4.4, ['santa', 'turtle'], 'medium')
    F(Sa, tr + 6.0, 'grin', 'heart', 'up', 'heart', 1.2)
    belly(s, Sa, tr + 6.4)
    Sa.gesture(tr + 6.2, tr + 7.4, 'thumbs_up')
    S(s, tr + 6.0, ['santa', 'turtle'], 'medium')
    # all together now - to the village
    tg = t + 18.0
    for (a, dx) in ((B, 6.6), (L, 4.8)):
        place(a, tg, -5.0 + dx, 9.2)
        a.face(tg, 0.7)
        a.walk(tg, tg + 12.0, (12.0 + dx, 9.2))
        s.add_string(tg, TF, a, (lambda tt: (ship_x(tt) + 3.2, 10.0, 0.9)), hand='L')
    Sa.walk(tg, tg + 12.0, (8.4, 9.4))
    Sa.gesture(tg, tg + 12.0, 'push')
    T.walk(tg, tg + 12.0, (6.0, 8.8))
    S(s, tg, ['polarbear', 'lion', 'santa'], 'full')
    S(s, tg + 4.0, ['turtle', 'santa'], 'medium', move=1.0)
    R(s, tg + 8.0, -6.0, 22.0, 13.0, -0.4, 8.0, move=2.0)


# ============================================================================= F: the village at sunset
def part_f(s, Sa, P, L, T, B, crowd):
    t = TF
    dip(s, t)
    village(s, t)
    s.sfx(t + 0.3, 'crickets', 0.3)
    for a in crowd:
        a.hide(0.0, t)
        a.hide(TG, END)
    # the ship arrives on the sled; everybody cheers
    shx = lambda tt: lerp(-16.0, 7.0, clamp((tt - t) / 5.0))
    s.props.append((t, TF + 72.0, 'sled', lambda tt: (shx(tt), 11.8, 0.0), 7.0, 0))
    s.props.append((t, TF + 39.4, 'sky_ship', lambda tt: (shx(tt), 11.85, 0.35), 0.62, 1))
    s.props.append((t + 39.4, TF + 74.0, 'sky_ship', lambda tt: (7.0, 11.85, 0.35), 0.62, 2))
    for (a, x0, x1, D) in ((B, -9.6, 13.4, 11.0), (L, -11.4, 11.6, 10.6), (Sa, -18.6, 4.2, 10.8), (T, -16.0, 1.2, 9.6), (P, -14.0, 2.4, 9.2)):
        place(a, t, x0, D)
        a.walk(t, t + 5.0, (x1, D))
    for a in (B, L):
        a.mode(t, t + 5.0, 'pull', side=1)
    s.sfx(t + 5.0, 'sleighbells', 0.7)
    s.crowd_react(t + 4.6, t + 7.0, 'cheer')
    s.sfx(t + 5.2, 'cheer', 0.8)
    R(s, t, -18.0, 16.0, 13.0, -0.4, 9.0)
    S(s, t + 3.0, ['santa', 'turtle', 'penguin'], 'medium', move=0.8)
    # the last sack from the ship: presents for everyone
    Sa.walk(t + 6.0, t + 7.0, (5.4, 10.8))
    Sa.gesture(t + 7.0, t + 7.8, 'reach', at=(6.4, 11.6, 1.6))
    s.prop('gift_sack', t + 7.8, t + 44.0, 2.8, 11.4, 0.0, scale=1.6)
    s.sfx(t + 7.8, 'pop', 0.6)
    belly(s, Sa, t + 8.2)
    for k in range(4):
        arc(s, 'gift_box', t + 8.6 + 0.3 * k, t + 9.4 + 0.3 * k, (2.8, 11.4, 1.6), (1.6 - 0.5 * k, 10.4, 0.0), 1.0, scale=1.4,
            var=5 + k, stay=0.0)
        s.sfx(t + 8.6 + 0.3 * k, 'pop', 0.5)
    S(s, t + 6.0, ['santa'], 'medium')
    # Turtle delivers the presents - slowly, happily
    vx = [(crowd[0], -9.0), (crowd[1], -6.8), (crowd[2], -2.2)]
    for k, (va, x) in enumerate(vx):
        t0 = t + 10.6 + k * 7.2
        T.walk(t0, t0 + 0.8, (2.0 - 0.5 * k, 9.6))
        T.hold(t0 + 0.8, t0 + 5.6, 'gift_box#%d' % (5 + k), 'R')
        T.walk(t0 + 1.0, t0 + 5.0, (x + 1.0, 10.0))
        T.gesture(t0 + 5.0, t0 + 5.6, 'offer')
        va.hold(t0 + 5.6, TG, 'gift_box#%d' % (5 + k), 'R')
        va.jump(t0 + 5.8, 0.6, 0.5)
        s.sfx(t0 + 5.8, 'cheer', 0.6)
        F(T, t0 + 5.8, 'grin', 'heart', 'up', 'heart', 1.0)
        S(s, t0, ['turtle'], 'medium', move=0.8)
        R(s, t0 + 4.4, x - 2.6, x + 3.0, 10.4, -0.4, 4.0)
    # meanwhile Bobo patches the sail (sleighbell sparkle) and Pingo wants the star on the palm top
    S(s, t + 31.6, ['polarbear'], 'medium')
    B.gesture(t + 31.6, t + 33.6, 'hold_up')
    s.sfx(t + 32.0, 'knit', 0.7)
    s.sfx(t + 33.4, 'sparkle', 0.6)
    # Bobo throws Pingo up to the top of the palm - star on, lights on!
    P.walk(t + 30.0, t + 33.0, (-2.6, 11.6))
    B.walk(t + 33.6, t + 35.6, (-1.6, 11.9))
    B.gesture(t + 35.8, t + 36.6, 'lift')
    tt0 = t + 36.0
    P.rise(tt0, tt0 + 0.8, 0.0, 6.0)
    P.slide(tt0, tt0 + 0.8, (-3.9, 12.2))
    P.mode(tt0, t + 41.0, 'float')
    P.gesture(tt0 + 0.8, t + 38.6, 'hold_up', hand='R')
    P.no_shadow(tt0, t + 42.0)
    s.sfx(tt0, 'whoosh_up', 0.8)
    F(P, tt0, 'wow', 'wide', 'up')
    R(s, tt0 - 0.4, -9.0, 2.0, 12.4, -0.4, 9.4)
    s.sfx(t + 38.6, 'magic', 0.8)
    s.sfx(t + 39.0, 'sparkle', 0.9)
    s.crowd_react(t + 39.0, t + 41.0, 'gasp')
    s.sfx(t + 39.2, 'ooh', 0.6)
    P.rise(t + 39.4, t + 41.0, 6.0, 0.0)
    P.slide(t + 39.4, t + 41.0, (-2.4, 11.6))
    s.sfx(t + 39.4, 'slide_down', 0.6)
    R(s, t + 38.4, -8.0, 0.0, 12.4, 3.0, 8.6)
    R(s, t + 40.0, -12.0, 4.0, 12.6, -0.4, 9.4)
    # Turtle sits alone with the list: all ticked... except him
    place(T, t + 42.0, 0.6, 9.3)
    T.sit(t + 42.4, t + 47.6)
    T.hold(t + 42.4, t + 47.6, 'gift_list#3', 'R')
    F(T, t + 42.6, 'frown', 'open', 'sad')
    S(s, t + 42.2, ['turtle'], 'medium')
    # Santa notices - shakes the sack: only snow
    place(Sa, t + 42.0, 4.4, 10.6)
    Sa.hold(t + 44.0, t + 46.4, 'gift_sack', 'R')
    Sa.gesture(t + 44.0, t + 46.4, 'hold_up', hand='R')
    s.prop('snow_burst', t + 45.0, t + 45.6, 4.6, 10.4, 1.0, scale=1.6, var=81)
    s.sfx(t + 45.0, 'fail', 0.7)
    F(Sa, t + 45.2, 'frown', 'open', 'sad')
    S(s, t + 44.0, ['santa'], 'medium')
    # Turtle smiles and hugs Santa's leg - giving was the best part
    T.walk(t + 47.6, t + 49.4, (3.6, 10.3))
    T.gesture(t + 49.4, t + 51.6, 'hug')
    F(T, t + 49.6, 'smile', 'heart', 'up', 'heart', 1.4)
    s.sfx(t + 49.8, 'aww', 0.6)
    S(s, t + 47.6, ['turtle', 'santa'], 'medium')
    F(Sa, t + 50.4, 'wavy', 'wide', 'sad')
    S(s, t + 50.4, ['santa'], 'close')
    # Santa laughs his BIGGEST laugh... POP! The gold present flies out of his beard and bonks Turtle
    tl = t + 52.0
    belly(s, Sa, tl, d=2.6, big=True)
    Sa.sp.setdefault('beard_puff', []).append((tl + 0.4, tl + 1.8))
    s.shake(tl + 0.4, 5.0, 0.8)
    s.sfx(tl + 0.6, 'beardpull', 0.9)
    s.sfx(tl + 1.6, 'pop', 0.9)
    arc(s, 'gift_box', tl + 1.6, tl + 2.4, (4.4, 10.5, BEARD), (3.75, 10.2, 1.25), 1.6, scale=1.4, var=3, spin=1.0)
    s.sfx(tl + 2.4, 'bonk', 0.9)
    T.squash(tl + 2.4, 0.75, 0.25)
    F(T, tl + 2.4, 'wow', 'dizzy', 'up', 'stars', 1.2)
    T.hold(tl + 2.8, tl + 9.6, 'gift_box#3', 'R')
    T.gesture(tl + 2.8, tl + 4.0, 'hold_up', hand='R')
    S(s, tl, ['santa', 'turtle'], 'medium')
    S(s, tl + 2.2, ['turtle'], 'close')
    s.caption(tl + 4.0, tl + 7.0, 'It was in his beard all along!')
    for a in (L, B, P):
        F(a, tl + 3.0, 'wow', 'wide', 'up', '!', 1.0)
    s.crowd_react(tl + 3.0, tl + 5.0, 'gasp')
    Sa.gesture(tl + 3.4, tl + 4.4, 'facepalm')
    belly(s, Sa, tl + 4.6)
    S(s, tl + 4.0, ['santa', 'turtle', 'lion', 'polarbear'], 'medium')
    # the tag: Turtle! A captain's hat
    F(T, tl + 6.4, 'grin', 'heart', 'up', 'heart', 1.4)
    R(s, tl + 6.6, 2.6, 4.8, 10.2, 0.2, 1.8)
    T.hold(tl + 9.6, tl + 10.4, 'open_gift#3', 'R')
    s.sfx(tl + 9.6, 'pop', 0.7)
    arc(s, 'captain_hat', tl + 9.8, tl + 10.6, (3.9, 10.2, 1.0), (3.6, 10.22, 1.14), 0.8, scale=1.05, spin=1.0)
    T.sp.setdefault('head_items', []).append((tl + 10.6, END, 'captain_hat', 1.05, 0.7))
    s.sfx(tl + 10.6, 'tada', 0.9)
    F(T, tl + 10.6, 'grin', 'wide', 'up', 'sparkle', 1.2)
    S(s, tl + 9.4, ['turtle'], 'close')
    Sa.gesture(tl + 11.6, tl + 13.2, 'point', at=(7.0, 11.8, 2.0))
    F(Sa, tl + 11.6, 'grin', 'wide', 'up')
    s.crowd_react(tl + 12.0, tl + 14.0, 'cheer')
    s.sfx(tl + 12.2, 'cheer', 0.8)
    L.walk(tl + 11.0, tl + 12.6, (2.4, 10.0))
    L.gesture(tl + 12.8, tl + 14.2, 'hug')
    S(s, tl + 11.6, ['santa', 'turtle', 'lion'], 'medium')
    Sa.hold(tl + 14.4, tl + 17.4, 'gift_list#4', 'R')
    s.prop('gift_list', tl + 14.6, tl + 17.2, 3.85, 10.1, 1.0, scale=2.4, var=4)
    s.sfx(tl + 14.8, 'ding', 0.9)
    s.sfx(tl + 15.4, 'win', 0.6)
    R(s, tl + 14.6, 2.3, 5.6, 10.1, 0.6, 3.6)
    # all aboard - the ship takes off
    tb = tl + 18.0
    for i, a in enumerate((T, Sa, L, B, P)):
        a.walk(tb + 0.3 * i, tb + 4.0 + 0.3 * i, (6.4 + 0.3 * i, 12.6))
        a.hide(tb + 4.0 + 0.3 * i, TG)
    s.crowd_react(tb, tb + 10.0, 'cheer')
    S(s, tb, ['turtle', 'santa', 'lion'], 'medium', move=1.0)
    tt = tb + 6.0
    s.sfx(tt, 'sleighbells', 0.9)
    s.sfx(tt + 0.4, 'magic', 0.8)
    s.sfx(tt + 1.8, 'sleighbells', 0.8)
    s.sfx(tt + 3.6, 'sleighbells', 0.6)
    fly_ship(s, tt, tt + 8.0, [(7.0, 11.85, 0.35), (9.0, 13.0, 4.0), (16.0, 18.0, 11.0)], scale=0.62, base=2)
    s.props[:] = [p for p in s.props if not (p[2] == 'sky_ship' and p[0] == t + 39.4)]
    s.props.append((t + 39.4, tt, 'sky_ship', lambda tt_: (7.0, 11.85, 0.35), 0.62, 2))
    for i, a in enumerate(crowd):
        a.gesture(tt, tt + 8.0, 'wave_both')
    R(s, tt - 0.4, -6.0, 18.0, 15.0, -0.4, 12.0)
    R(s, tt + 4.0, -2.0, 22.0, 17.0, 2.0, 15.0, move=2.0)


# ============================================================================= G: night flight
def g_roll(tt):
    r = 1.2 * math.sin(2 * math.pi * tt / 6.0)
    for t0 in (TG + 4.0, TEND - 9.4):
        if t0 <= tt < t0 + 4.0:
            r += 6.0 * math.sin(math.pi * (tt - t0) / 4.0)
    return r


def part_g(s, Sa, P, L, T, B):
    t = TG
    dip(s, t)
    deck(s, t, sky='night', boost=(t + 4.0, t + 9.0, 4.0), roll=g_roll)
    s.prop('barrel', t, TGO, WX, SAD + 0.02, 0.0, scale=1.0)
    place(T, t, WX, SAD, 0.72)
    T.no_shadow(t, TGO)
    place(Sa, t, 2.6, 8.6)
    place(L, t, 0.8, 9.0)
    place(B, t, -1.2, 9.4)
    place(P, t, 0.0, 8.2)
    T.gesture(t, t + 3.6, 'reach', at=(WX, 7.4, 1.25))
    F(T, t, 'grin', 'wide', 'up', 'sparkle', 1.2)
    s.sfx(t + 0.2, 'sleighbells', 0.7)
    S(s, t, ['turtle'], 'medium')
    S(s, t + 2.0, ['santa', 'lion', 'polarbear', 'penguin'], 'medium')
    # Captain Turtle pulls the TURBO lever!
    T.gesture(t + 3.6, t + 4.4, 'push')
    F(T, t + 3.8, 'grin', 'wide', 'angry', '!', 0.8)
    tz = t + 4.0
    s.sfx(tz, 'turbo', 1.0)
    s.sfx(tz + 0.2, 'whoosh', 0.9)
    s.sfx(tz + 0.4, 'stormwind', 0.6)
    s.shake(tz, 8.0, 0.8)
    for a, dx in ((Sa, -2.6), (L, -2.4), (B, -2.0)):
        x, D, h = a.world_pos(tz)
        a.slide(tz + 0.1, tz + 1.4, (x + dx, D + 0.2))
        F(a, tz + 0.1, 'wow', 'wide', 'up')
        a.mode(tz + 1.4, tz + 4.6, 'tremble')
    L.sp['mane_puff'] = [(tz + 0.2, tz + 5.0)]
    Sa.sp.setdefault('beard_puff', []).append((tz + 0.2, tz + 4.8))
    Sa.sp['hat_off'] = [(tz + 0.6, tz + 7.0)]
    arc(s, 'red_hat', tz + 0.6, tz + 1.6, (2.6, 8.6, 2.4), (-2.9, 9.5, 2.0), 0.8, scale=1.6, spin=2.0)
    s.on_actor('red_hat', tz + 1.6, tz + 7.0, B, dh=1.95, scale=1.6, dD=-0.12)
    P.mode(tz + 0.1, tz + 1.4, 'float')
    P.rise(tz + 0.1, tz + 0.7, 0.0, 1.0)
    P.slide(tz + 0.1, tz + 1.4, (-2.6, 9.0))
    P.rise(tz + 0.7, tz + 1.4, 1.0, 0.0)
    F(P, tz + 0.1, 'wow', 'wide', 'up')
    T.laugh(tz + 0.4, tz + 3.0)
    s.sfx(tz + 0.6, 'giggle', 0.7)
    S(s, tz, ['turtle'], 'close')
    R(s, tz + 1.0, -6.0, 3.6, 9.4, -0.4, 4.0)
    S(s, tz + 3.0, ['santa'], 'close')
    S(s, tz + 4.4, ['polarbear', 'lion'], 'medium')
    # slowing down... calm flight under the northern lights
    T.gesture(t + 9.0, t + 9.8, 'push')
    F(T, t + 9.0, 'smile', 'wide', 'up')
    for a, x in ((Sa, 2.4), (L, 0.8), (B, -1.2)):
        a.walk(t + 9.4, t + 11.0, (x, 9.0 if a is not B else 9.4))
    Sa.gesture(t + 11.0, t + 12.0, 'thumbs_up')
    F(Sa, t + 11.0, 'grin', 'wide', 'up')
    belly(s, Sa, t + 11.2)
    S(s, t + 9.4, ['santa', 'turtle'], 'medium')


def part_g_out(s, Sa, P, L, T, B):
    t = TGO
    dip(s, t)
    outside(s, t, sky='night', seed=2510, name='snowy jungle village from the sky')
    for a in (Sa, P, L, T, B):
        a.hide(t, TG2)
    fly_ship(s, t, TG2, [(-14.0, 30.0, 14.0), (10.0, 30.0, 14.6)], scale=0.9, base=102)
    for k, (x0, x1) in enumerate(((-9.0, -8.0), (-4.0, -2.4), (0.0, 2.0), (4.0, 5.6), (8.0, 11.6))):
        chute(s, t + 0.6 + 1.2 * k, t + 6.0 + 1.0 * k, (x0, 26.0, 13.0), (x1, 14.2 if k % 2 else 13.4, 0.0), var=4 + k, scale=2.2)
    s.sfx(t + 0.3, 'sleighbells', 0.7)
    s.sfx(t + 3.0, 'sleighbells', 0.5)
    s.sfx(t + 5.4, 'sparkle', 0.5)
    R(s, t, -16.0, 16.0, 20.0, -0.5, 15.0)
    R(s, t + 3.8, -12.0, 12.0, 16.0, -0.5, 9.0, move=2.0)


def part_g2(s, Sa, P, L, T, B):
    t = TG2
    dip(s, t)
    deck(s, t, sky='night', seed=2511, boost=(TEND - 9.4, TEND - 5.4, 3.5), roll=g_roll)
    s.prop('barrel', t, END, WX, SAD + 0.02, 0.0, scale=1.0)
    place(T, t, WX, SAD, 0.72)
    T.no_shadow(t, END)
    place(Sa, t, 2.4, 9.0)
    place(L, t, 0.6, 8.8)
    place(B, t, -1.4, 9.4)
    place(P, t, -0.4, 8.2)
    # the crown comes back out of the beard - on top of the woolly hat!
    F(L, t + 0.4, 'o', 'wide', 'up')
    beard(s, Sa, t + 0.6, 'crown', hold=1.0)
    Sa.gesture(t + 1.6, t + 2.4, 'offer')
    arc(s, 'crown', t + 2.2, t + 2.8, (1.8, 8.9, 1.6), (0.6, 8.68, 2.1), 0.6, scale=1.4, spin=1.0)
    L.sp.setdefault('head_items', []).append((t + 2.8, END, 'crown', 1.4, 1.95))
    s.sfx(t + 2.8, 'tada', 0.8)
    F(L, t + 2.8, 'grin', 'heart', 'up', 'heart', 1.4)
    for a in (Sa, B, P, T):
        a.laugh(t + 3.4, t + 5.0)
    s.sfx(t + 3.5, 'laugh', 0.6)
    S(s, t, ['santa', 'lion'], 'medium')
    S(s, t + 2.6, ['lion'], 'close')
    S(s, t + 4.0, ['santa', 'lion', 'polarbear', 'penguin', 'turtle'], 'medium')
    # DANCE (<= 28 s) + SUBSCRIBE
    tdn = t + 6.0
    dl = 27.0
    Sa.dance(tdn, tdn + dl, 'bounce')
    L.dance(tdn, tdn + dl, 'twist')
    B.dance(tdn, tdn + dl, 'arms')
    P.dance(tdn, tdn + dl, 'hop')
    T.dance(tdn, tdn + dl, 'arms')
    for a in (Sa, L, B, P, T):
        F(a, tdn, 'grin', 'wide', 'up')
    for k in range(5):
        s.sfx(tdn + 2.0 + 5.0 * k, 'bellyjiggle', 0.5)
    s.subscribe(tdn + 6.0, 'santa')
    S(s, tdn, ['santa', 'lion', 'polarbear', 'penguin', 'turtle'], 'medium')
    S(s, tdn + 3.0, ['santa'], 'medium')
    S(s, tdn + 6.0, ['lion', 'penguin'], 'medium')
    S(s, tdn + 9.0, ['turtle'], 'close')
    S(s, tdn + 12.0, ['polarbear', 'lion'], 'medium')
    S(s, tdn + 15.0, ['santa', 'turtle'], 'medium')
    S(s, tdn + 18.0, ['penguin'], 'close')
    S(s, tdn + 21.0, ['santa', 'lion', 'polarbear'], 'medium')
    S(s, tdn + 24.0, ['santa', 'lion', 'polarbear', 'penguin', 'turtle'], 'full')
    # last laugh: Turtle bumps the TURBO lever again... Pingo flies into Santa's beard (again!)
    tz = TEND - 9.4
    T.gesture(tz - 0.4, tz + 0.4, 'push')
    s.sfx(tz, 'turbo', 0.9)
    s.sfx(tz + 0.2, 'whoosh', 0.8)
    s.shake(tz, 6.0, 0.6)
    F(T, tz, 'wow', 'wide', 'up', '!', 0.8)
    x0, D0, _ = P.world_pos(tz)
    P.mode(tz + 0.1, tz + 1.0, 'float')
    P.spin(tz + 0.1, tz + 1.0, 2)
    P.slide(tz + 0.1, tz + 1.0, (2.3, 8.85))
    P.rise(tz + 0.1, tz + 0.5, 0.0, 1.6)
    P.rise(tz + 0.5, tz + 1.0, 1.6, 0.9)
    P.hide(tz + 1.0, tz + 3.4)
    into_beard(s, Sa, tz + 1.0, 2.4)
    Sa.mode(tz + 1.0, tz + 2.2, 'tremble')
    F(Sa, tz + 1.0, 'wow', 'wide', 'up')
    S(s, tz - 0.4, ['turtle', 'santa', 'penguin'], 'medium')
    S(s, tz + 1.4, ['santa'], 'close')
    beard(s, Sa, tz + 3.0, None)
    place(P, tz + 3.4, 2.9, 8.8, 1.3)
    P.rise(tz + 3.4, tz + 3.9, 1.3, 0.0)
    F(P, tz + 3.4, 'grin', 'dizzy', 'up', 'stars', 1.2)
    for a in (Sa, L, B, P, T):
        a.laugh(tz + 4.2, TEND)
    belly(s, Sa, tz + 4.2)
    s.sfx(tz + 4.3, 'laugh', 0.8)
    S(s, tz + 3.2, ['santa', 'penguin'], 'medium')
    S(s, tz + 5.6, ['santa', 'lion', 'polarbear', 'penguin', 'turtle'], 'medium')
    # The End
    for a in (Sa, L, B, P, T):
        a.gesture(TEND + 0.4, END, 'wave')
        F(a, TEND + 0.4, 'grin', 'wide', 'up')
    s.end_card(TEND + 0.3, TEND + 6.0, 'The End', 'The best gift is the joy of giving!')
    R(s, TEND, -5.0, 7.4, 9.4, -0.6, 4.6)
    s.subscribe_full(TEND + 6.0, 'santa')


# ============================================================================= build
def build():
    s = Story("Santa's Flying Ship", duration=END, seed=2525)
    s.lighting = True
    s.music_fx = True
    s.music_lib = 0.35
    s.music_flow = True
    s.FLOW_MIN = 6.0          # the PHASES list is hand-made per story phase
    s.soft_bass = True
    s.eyes_open = True
    s.sub_button_only = True
    Sa = s.add('santa', x=0.0, D=8.6)
    L = s.add('lion', x=0.0, D=8.6)
    T = s.add('turtle', x=0.0, D=8.6)
    P = s.add('penguin', x=0.0, D=8.6)
    B = s.add('polarbear', x=0.0, D=8.6)
    crowd = []
    for (kind, x, D, kw) in (('zebra', -9.0, 10.6, {}), ('giraffe', -6.8, 11.0, {}), ('elephant', -2.2, 10.8, dict(baby=True, H=1.2)),
                             ('hippo', 10.6, 11.2, {}), ('deer', 13.6, 10.8, {}), ('giraffe', 16.4, 11.6, dict(female=True)),
                             ('zebra', -12.0, 11.4, {})):
        crowd.append(s.extra(kind, x, D, style='watch', react=True, **kw))
    part_a(s, Sa, P, L, T, B)
    part_a_out(s, Sa, P)
    part_a3(s, Sa, P)
    part_a2(s, Sa, P)
    part_b(s, Sa, P, L, T)
    part_c(s, Sa, P, L, T, B)
    part_d(s, Sa, P, L, T, B)
    part_e(s, Sa, P, L, T, B)
    part_e2(s, Sa, P, L, T, B)
    part_f(s, Sa, P, L, T, B, crowd)
    part_g(s, Sa, P, L, T, B)
    part_g_out(s, Sa, P, L, T, B)
    part_g2(s, Sa, P, L, T, B)
    for (tm, mood, kw) in PHASES:
        s.music(tm, mood, **kw)
    s.thumbnail(TD + 34.9, 'IN HIS BEARD?!', 'WATCH TILL THE END!', rect=(-7.4, -1.6, 8.9, -0.4, 3.0),
                faces={'santa': dict(mouth='laugh', eyes='wide', brows='up'), 'penguin': dict(mouth='wow', eyes='wide', brows='up')})
    return s
