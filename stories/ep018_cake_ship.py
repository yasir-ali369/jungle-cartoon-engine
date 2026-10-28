"""EP018 - The Cake Ship  (~8:37)   SHIP KIT

Cast: Ollie Otter (NEW, main - deck helper, sailor shirt), Captain Bruno Bear (captain + baker), Captain Halfbeard (NEW raccoon,
the HALF pirate: half a hat, half a beard, one boot, an eye patch that slips), Postie (NEW white homing pigeon, postman cap,
brings a letter with a PICTURE of the next stop), Gigi Giraffe (lookout in the crow's nest - always shouts LAND HO at the wrong
thing), Grandma Turtle (100 today).
Goal (shown as a picture on the box label + Postie's map): bring Grandma Turtle's 100th birthday cake to Coconut Island.
Bruno bakes it on board; every port gives one layer (chocolate from the volcano island, strawberries from the canal city).

HOOK (HOOK CLARITY rules - one thread): the ship is at the white-and-blue cliff port; Bruno carries the cake box on board,
the label shows the goal; the ship sets sail; a barrel lid wobbles - Halfbeard peeks out, sees the shiny box, sneaks; his patch
slips, he walks into the mast; the ship rolls, the box slides to the open gangway - Ollie belly-slides and catches it.
Bruno gives Halfbeard a mop: now he's crew. Postie brings the map: 3 stops. FLASH (3 s): the storm night - the cake slides.
OPEN SEA: Gigi's LAND HO = a whale (spout soaks Halfbeard); dolphins - Ollie rides one, gets tossed back into the mop bucket;
Bruno bakes the sponge layer (flour cloud on Halfbeard); Halfbeard bumps the wheel - the ship swings; Postie's letter:
chocolate - LAND HO for real: the volcano.
VOLCANO PORT AT SUNSET: cocoa stall; volcano rumble - Halfbeard hides behind a palm (tail sticks out); Ollie floats in the hot
spring with the chocolate on his tummy - it melts; Halfbeard slips into the hot spring - out like a rocket, cools off in the sea foam.
NIGHT SEA (glowing waves): chocolate layer; all sleep; Halfbeard's night raid; steps on Ollie's tail, freezes; at the cake he
sees Grandma's photo... Postie wakes everyone - frosting on his nose. Ollie shares a slice instead of shouting (mid subscribe).
CANAL CITY: strawberry stall; Halfbeard carries the basket (helping!), trips on a mooring rope, saves the basket but falls in the
canal; Ollie swims him to a gondola; Bruno's thumbs up.
STORM NIGHT: the cake slides to the open gangway; Ollie slips; Halfbeard pushes his patch UP - two eyes! - dives and saves it,
his tail around the post. Storm clears to stars. Bruno salutes him.
SUNRISE: LAND HO for the 3rd time... nobody looks... it IS a turtle-shaped island!
COCONUT ISLAND: Grandma Turtle; the last layer + candles; Grandma knits the missing pink half of Halfbeard's hat; she blows the
candles - the wind blows Halfbeard's patch onto Gigi's eye: Pirate Gigi! Dance party.
Moral: Nobody is all bad - give everyone a chance to be part of the crew.
"""
import math
import random
from engine import *
from engine.canvas import lerp, clamp, sstep

TA = 0.0            # cliff port departure (hook)
TFL = 52.0          # flash: storm
TA2 = 55.4          # outside: the ship sails out
TB = 62.0           # open sea (day) on deck
TB2 = 150.0         # outside: arriving at the volcano island
TC = 156.0          # volcano port ashore at sunset
TD = 212.0          # night sea on deck
TD2 = 282.0         # outside: morning, canal city
TE = 288.0          # canal city
TF = 345.0          # storm night
TG = 405.0          # sunrise: LAND HO
TH = 428.0          # Coconut Island party
TEND = 508.0
END = TEND + 6.0 + 3.0

MX = -2.0           # mast x (deck)
NEST_H = 6.6        # crow's nest floor
WX = -8.2           # ship's wheel x
GAP = (6.0, 8.2)    # gangway gap in the far bulwark
RAIL = 11.4
BOX = (1.0, 8.4)    # cake box / cake table on deck


# ============================================================================= helpers
def F(a, t, m=None, e=None, b=None, emo=None, d=1.2, look=None):
    kw = {k: v for k, v in (('mouth', m), ('eyes', e), ('brows', b), ('look', look)) if v is not None}
    if kw:
        a.expr(t, **kw)
    if emo:
        a.emote(t, t + d, emo)


def S(s, t, on, size='medium', move=0.0, **kw):
    s.shot(t, on=on if isinstance(on, list) else [on], size=size, move=move, **kw)


def dip(s, t):
    s.fade(t - 0.4, 0.8, 'dip')


def place(a, t, x, D, h=0.0):
    a.teleport(t, x, D)
    a.rise(t, t + 0.01, h, h)


def fly(s, a, t0, t1, h0, h1, *pts, flap=True):
    if pts:
        a.walk(t0, t1, *pts, style='glide')
    a.rise(t0, t1, h0, h1)
    if flap:
        a.gesture(t0, t1, 'flap')
        s.sfx(t0, 'flap', 0.5)


def arrr(s, H, t):
    """Halfbeard's tiny squeaky pirate roar"""
    H.gesture(t, t + 0.9, 'arms_up')
    F(H, t, 'wow', 'angry', 'angry')
    s.sfx(t, 'arrr', 1.0)
    H.squash(t, 1.08, 0.3)


def patch(H, t, side):
    H.sp['patch_keys'] = H.sp.get('patch_keys', []) + [(t, side)]
    H.sp['patch_keys'].sort()


def land_ho(s, G, t, at='right'):
    """Gigi in the crow's nest: telescope, LAND HO! (ship bell + pointing)"""
    G.hold(t, t + 2.4, 'telescope', 'R')
    G.gesture(t + 0.9, t + 2.4, 'point', at=at, hand='L')
    F(G, t + 0.9, 'grin', 'wide', 'up', '!', 1.0)
    s.sfx(t + 0.9, 'shipbell', 0.9)


def deck(s, t0, sky='day', seed=1801, speed=3.0, glow=False, storm=False, roll=None, port=None):
    loc = s.location(t0, name='deck ' + sky, sky=sky, ground='deck', seed=seed, far_trees=False, fireflies=False)
    loc.add('open_sea', D0=11.6, sky=sky, speed=speed, glow=glow, storm=storm)
    loc.add('ship_deck', x=MX, D=10.3, mx=MX, wx=WX, gap=GAP, barrels=[(-6.0, 10.0), (-10.6, 9.6)], night=sky == 'night',
            spin=0.0)
    loc.roll = roll or ((1.2, 6.0) if not storm else (4.5, 3.2))
    loc.open_water = port is None
    return loc


def outside(s, t0, sky='day', seed=1810, var=0, x0=-18.0, x1=6.0, dur=6.0, extra=None):
    """establishing shot from outside: the cake ship sailing across the sea"""
    loc = s.location(t0, name='outside ' + sky, sky=sky if sky != 'storm' else 'night', ground='sand', seed=seed,
                     far_trees=False, fireflies=False)
    loc.add('open_sea', D0=1.0, sky=sky if sky != 'storm' else 'night', speed=0.6, storm=sky == 'storm')
    loc.open_water = True
    if extra:
        extra(loc)
    s.drop('sail_ship', t0, t0 + dur, (x0, 22.0, 0.0), (x1, 22.0, 0.0), var=var + (100 if sky in ('night', 'storm') else 0),
           scale=1.0)
    s.shot_rect(t0, -14.0, 14.0, 22.0, -2.0, 12.0)
    return loc


def walkers(s, t0, n, D0, D1, seed, x0=-16.0, x1=16.0, dur=(7, 10)):
    rng = random.Random(seed)
    skins = [(232, 190, 150), (196, 140, 100), (150, 100, 70), (246, 210, 180)]
    shirts = [(220, 80, 70), (70, 130, 220), (250, 200, 60), (120, 190, 110), (200, 110, 220), (250, 150, 60)]
    out = []
    for k in range(n):
        D = rng.uniform(D0, D1)
        st = t0 + k * rng.uniform(4.0, 7.0)
        d = rng.uniform(*dur)
        a, b = (x0, x1) if rng.random() < 0.5 else (x1, x0)
        h = s.extra('human', a, D, react=False, fur=rng.choice(skins), shirt=rng.choice(shirts), sleeve=None,
                    legcol=rng.choice([(60, 70, 110), (80, 70, 60), (40, 40, 50)]), hairstyle=rng.choice([0, 1, 2]),
                    female=rng.random() < 0.4, hair=rng.choice([(50, 34, 24), (200, 150, 70), (30, 30, 30)]))
        h.hide(0.0, st)
        h.walk(st, st + d, (b, D))
        h.hide(st + d, 1e9)
        out.append(h)
    return out


# ============================================================================= locations ashore
def volcano_port(s, t0, seed=1803):
    loc = s.location(t0, name='volcano port', sky='sunset', ground='sand', seed=seed, far_trees=False, fireflies=False)
    loc.add('river', D0=14.0, D1=60.0, flow=0.8)
    loc.add('volcano', x=8.0, D=52.0, sunset=True, puff=[t0 + 10.0])
    loc.add('hot_spring', x=-3.0, D=8.2, r=2.0, rd=0.8)
    loc.add('stall', x=6.0, D=9.6, col=(150, 90, 60), sign='COCOA')
    loc.add('palm', x=-9.0, D=9.2, bend=1.0)
    loc.add('palm', x=11.5, D=10.4, bend=-1.0)
    loc.add('rock', x=1.8, D=11.0, moss=False)
    loc.add('pier', x0=10.0, x1=15.0, D0=12.6, D1=16.0, rail=False)
    return loc


def canal_city(s, t0, seed=1805):
    loc = s.location(t0, name='canal city', sky='day', ground='city', seed=seed, far_trees=False, fireflies=False)
    loc.add('canal', D0=9.4, D1=15.0, flow=0.7)
    loc.add('canal_houses', D=15.2)
    loc.add('sidewalk', D0=2.0, D1=9.2)
    loc.add('stall', x=-5.0, D=8.4, col=(220, 60, 70), sign='BERRIES')
    loc.add('lamp_post', x=3.0, D=9.0)
    loc.add('lamp_post', x=-11.0, D=9.0)
    loc.add('plant_pot', x=8.6, D=8.6)
    return loc


def coconut_island(s, t0, seed=1808):
    loc = s.location(t0, name='coconut island', sky='day', ground='sand', seed=seed, far_trees=False, fireflies=False)
    loc.add('river', D0=13.0, D1=60.0, flow=0.7)
    for (x, D, b) in ((-10.0, 9.4, 1.0), (-6.0, 11.4, 0.6), (8.0, 11.0, -0.6), (12.0, 9.2, -1.0)):
        loc.add('palm', x=x, D=D, bend=b)
    loc.add('lights', points=[(-7.0, 10.0), (-2.5, 11.0), (2.5, 11.0), (7.0, 10.0)], glow=0.2)
    loc.add('table', x=0.0, D=9.0, style='fruit')
    loc.add('balloons', x=-4.6, D=10.4)
    loc.add('balloons', x=4.8, D=10.4)
    loc.add('flowers', x=-3.0, D=7.2, n=8, w=2.2)
    return loc


# ============================================================================= A: the hook - cliff port, set sail
def roll_hook(t):
    base = 1.0 * math.sin(2 * math.pi * t / 6.0)
    big = 0.0
    if TA + 27.6 <= t < TA + 32.5:
        u = (t - (TA + 27.6)) / 4.9
        big = 6.5 * math.sin(math.pi * u)
    return base + big


def part_a(s, N, H, P, B, G):
    t = TA
    loc = deck(s, t, port=True, speed=0.6, roll=roll_hook)
    loc.add('cliff_village', x=0.0, D=34.0, leave=(t + 10.5, 2.6))
    s.music(t, 'shanty', key=2)
    s.title_card(t + 0.4, t + 4.0, 'Jungle Tales', 'The Cake Ship')
    s.sfx(t + 0.3, 'shiphorn', 1.0)
    s.sfx(t + 0.6, 'gulls', 0.6)
    # shot 1: WHERE + WHO - Ollie on the deck of the ship, the white-and-blue port behind
    place(N, t, 2.6, 10.4)
    N.gesture(t + 0.4, t + 2.4, 'wave', hand='R')
    F(N, t, 'grin', 'happy', 'up')
    N.jump(t + 1.6, height=0.3, dur=0.4)
    s.shot_rect(t, -1.6, 6.8, 10.4, -0.7, 4.4)
    # Captain Bruno carries the big cake box on board
    place(B, t, -10.0, 7.8)
    B.walk(t + 2.4, t + 5.2, (0.0, 8.0))
    B.gesture(t + 2.4, t + 5.4, 'carry')
    s.on_actor('cake_box', t + 2.4, t + 5.4, B, dh=0.75, dD=-0.2, scale=1.0)
    F(B, t + 2.4, 'grin', 'open', 'up')
    S(s, t + 2.8, ['captainbear', 'ollie'], 'full', move=0.6)
    s.prop('cake_box', t + 5.4, t + 28.6, BOX[0], BOX[1], 0.0)
    s.sfx(t + 5.4, 'thump', 0.7)
    # THE GOAL as a picture: the label - a turtle, 100, an island
    s.shot_rect(t + 5.8, -0.2, 2.2, BOX[1], 0.0, 1.1)
    s.sfx(t + 6.0, 'sparkle', 0.8)
    N.walk(t + 3.0, t + 6.2, (2.2, 7.9))
    N.gesture(t + 8.2, t + 9.2, 'thumbs_up')
    F(N, t + 8.2, 'grin', 'happy', 'up', 'heart', 1.0)
    B.gesture(t + 8.2, t + 9.6, 'point', at='right')
    S(s, t + 8.2, ['ollie', 'captainbear'], 'medium')
    # set sail: Bruno to the wheel, anchor up, horn - the port slides away
    B.walk(t + 9.6, t + 11.0, (WX, 7.75))
    B.face(t + 11.0, 0.0, back=True)
    B.gesture(t + 11.0, t + 30.0, 'reach', at=(WX, 7.4, 1.3))
    s.sfx(t + 10.6, 'chain', 0.9)
    s.sfx(t + 11.4, 'shiphorn', 1.0)
    N.walk(t + 10.4, t + 12.0, (4.0, 10.9))
    N.face(t + 12.0, 0.0, back=True)
    N.gesture(t + 12.2, t + 14.0, 'wave_both')
    s.shot_rect(t + 10.6, -9.0, 9.0, 10.0, -0.3, 8.0)
    # a barrel... the lid wobbles: Halfbeard peeks out
    s.prop('barrel', t, t + 13.4, -4.5, 8.9, 0.0)
    s.prop('barrel_front', t + 13.4, t + 18.6, -4.5, 8.86, -0.06, scale=1.06)
    place(H, t, -4.5, 8.95)
    H.hide(t, t + 14.0)
    H.no_shadow(t + 14.0, t + 18.6)
    s.sfx(t + 13.4, 'knock', 0.7)
    s.sfx(t + 14.0, 'pop', 0.7)
    H.squash(t + 14.0, 1.1, 0.25)
    F(H, t + 14.0, 'smirk', 'open', 'sly')
    S(s, t + 13.4, ['halfbeard'], 'close', dy=0.2)
    # he sees the shiny box: TREASURE!
    H.look_at(t + 15.2, t + 18.4, (BOX[0], BOX[1], 0.5))
    F(H, t + 15.6, 'grin', 'wide', 'up', 'sparkle', 1.2)
    s.sfx(t + 15.6, 'sparkle', 0.8)
    s.shot_rect(t + 16.0, -5.6, 2.4, 8.8, -0.2, 2.4)
    arrr(s, H, t + 17.2)
    # climbs out and tiptoes behind Bruno's back
    H.leap(t + 18.6, t + 19.2, (-3.6, 8.4), height=0.6)
    s.prop('barrel', t + 18.6, TFL, -4.5, 8.9, 0.0)
    s.sfx(t + 18.6, 'boing', 0.5)
    H.tiptoe(t + 19.4, t + 22.6, (-1.8, 8.5))
    F(H, t + 19.4, 'smirk', 'open', 'sly')
    s.music(t + 19.4, 'sneaky', lead='accordion', drums='tick', key=-3)
    S(s, t + 19.4, ['halfbeard'], 'full', move=0.5)
    # the patch slips to the other eye... he turns the wrong way... BONK into the mast
    patch(H, t + 22.8, -1)
    s.sfx(t + 22.8, 'slide_down', 0.6)
    F(H, t + 22.9, 'flat', 'wide', 'flat', '?', 1.2)
    S(s, t + 22.8, ['halfbeard'], 'close', dy=0.15)
    H.walk(t + 24.2, t + 25.6, (MX + 0.05, 9.95))
    H.gesture(t + 24.2, t + 25.6, 'reach')
    S(s, t + 24.2, ['halfbeard'], 'full')
    s.sfx(t + 25.6, 'bonk', 1.0)
    H.fall(t + 25.6, 1.6)
    F(H, t + 25.6, 'wavy', 'dizzy', 'up', 'stars', 1.6)
    # a big wave rolls the ship: the box slides towards the open gangway!
    s.music(t + 27.4, 'chase', lead='accordion', drums='shanty', key=1, bpm=24)
    s.sfx(t + 27.6, 'wave', 1.0)
    s.sfx(t + 27.8, 'creak', 0.9)
    s.drop('cake_box', t + 28.6, t + 31.2, (BOX[0], BOX[1], 0.0), (7.1, 10.95, 0.0), stay=0.0)
    s.sfx(t + 28.8, 'scratch', 0.8)
    s.shot_rect(t + 28.6, -2.0, 10.0, 9.6, -0.3, 3.4)
    # Ollie sees it - SLIDES on his tummy - and catches it right at the edge
    N.face(t + 28.8, 0.0)
    F(N, t + 28.8, 'wow', 'wide', 'up', '!', 0.8)
    N.leap(t + 29.6, t + 30.0, (4.8, 10.5), height=0.3)
    N.mode(t + 30.0, t + 31.2, 'bellyslide', dir=1)
    N.slide(t + 30.0, t + 31.2, (6.5, 10.85))
    s.sfx(t + 30.0, 'slide_up', 0.8)
    s.prop('cake_box', t + 31.2, t + 34.8, 7.1, 10.95, 0.0)
    N.gesture(t + 31.0, t + 34.8, 'hug')
    s.sfx(t + 31.2, 'thump', 0.8)
    F(N, t + 31.4, 'wavy', 'wide', 'up', 'sweat', 1.4)
    s.shot_rect(t + 31.2, 4.4, 9.4, 10.9, -0.2, 2.4)
    # he carries it back to the middle of the deck
    N.walk(t + 34.8, t + 36.6, (BOX[0] + 0.9, BOX[1] - 0.25))
    N.gesture(t + 34.8, t + 36.8, 'carry')
    s.on_actor('cake_box', t + 34.8, t + 36.8, N, dh=0.2, dD=-0.15, scale=0.8)
    s.prop('cake_box', t + 36.8, TFL, BOX[0], BOX[1], 0.0)
    S(s, t + 34.8, ['ollie'], 'full', move=0.5)
    # Bruno turns around: what happened? Halfbeard smiles innocently - and gets a MOP: now he's crew
    s.music(t + 36.6, 'silly', lead='accordion', drums='oompah', key=4, bpm=-6)
    B.face(t + 36.6, 0.0)
    B.walk(t + 37.0, t + 38.6, (-0.6, 9.4))
    F(B, t + 37.0, 'frown', 'open', 'angry')
    B.gesture(t + 38.6, t + 39.6, 'hips')
    S(s, t + 37.6, ['captainbear', 'halfbeard'], 'medium')
    F(H, t + 38.8, 'innocent', 'open', 'up')
    H.gesture(t + 39.2, t + 40.2, 'wave', hand='R')
    S(s, t + 39.2, ['halfbeard'], 'close', dy=0.15)
    B.hold(t + 40.2, t + 41.4, 'mop', 'R')
    B.gesture(t + 40.4, t + 41.4, 'offer')
    H.hold(t + 41.4, TFL, 'mop', 'R')
    F(H, t + 41.6, 'frown', 'open', 'sad', 'sweat', 1.0)
    s.sfx(t + 41.6, 'fail', 0.6)
    N.laugh(t + 41.8, t + 43.2)
    S(s, t + 40.4, ['captainbear', 'halfbeard'], 'medium')
    # Postie flies in with the MAP: 3 stops - chocolate on the volcano, strawberries in the canal city, the island
    place(P, t, 16.0, 9.0, 5.0)
    P.hide(t, t + 42.6)
    fly(s, P, t + 42.6, t + 44.8, 5.0, 0.0, (2.0, 8.0))
    s.on_actor('mail_bag', t + 42.6, TFL, P, dh=0.42, dx=0.3, dD=-0.06, scale=0.6)
    s.sfx(t + 44.8, 'coo', 0.6)
    F(P, t + 44.8, 'grin', 'happy', 'up')
    S(s, t + 43.4, ['postie'], 'full', move=0.5)
    s.prop('post_letter', t + 45.6, TFL, BOX[0], BOX[1] - 0.15, 0.82, scale=2.6, var=0)
    s.sfx(t + 45.6, 'whoosh', 0.5)
    s.shot_rect(t + 45.8, -0.2, 2.2, BOX[1] - 0.15, 0.7, 2.1)
    s.sfx(t + 46.0, 'ding', 0.8)
    B.gesture(t + 47.6, t + 49.4, 'point', at=(BOX[0], BOX[1], 1.2))
    N.gesture(t + 48.0, t + 49.6, 'cheer')
    F(N, t + 48.0, 'grin', 'happy', 'up', '!', 0.8)
    S(s, t + 47.6, ['captainbear', 'ollie', 'postie'], 'full')
    s.sfx(t + 50.0, 'shiphorn', 0.9)
    # Gigi waits in the crow's nest (first seen here, waving)
    place(G, t, MX, 10.05, NEST_H)
    G.gesture(t + 50.0, t + 51.8, 'wave', hand='R')
    s.shot_rect(t + 50.0, -6.0, 2.0, 10.0, 4.0, 11.0)


def part_flash(s, N, H, P, B, G):
    """FLASH (3 s): the storm night - the cake slides towards the gangway and Halfbeard dives"""
    t = TFL
    dip(s, t)
    loc = deck(s, t, sky='night', seed=1809, storm=True, speed=6.0)
    loc.rain = True
    loc.storm_sky = True
    loc.flashes = [t + 0.5]
    loc.add('lightning', strikes=[(t + 0.5, 6.0)])
    s.music(t, 'tension', lead='brass', drums='shanty', key=-5)
    s.sfx(t + 0.5, 'thunder', 0.9)
    s.sfx(t, 'stormwind', 0.7)
    s.drop('big_cake', t, t + 2.8, (3.0, 9.6, 0.0), (6.6, 11.0, 0.0), var=3)
    place(H, t, 2.6, 8.2)
    H.leap(t + 1.0, t + 2.2, (6.4, 10.6), height=0.5)
    F(H, t, 'wow', 'wide', 'angry')
    for a in (N, P, B, G):
        a.hide(t, TA2)
    s.shot_rect(t, 0.0, 9.0, 9.6, -0.3, 3.6)
    dip(s, TA2)


def part_a2(s, N, H, P, B, G):
    t = TA2
    s.music(t, 'shanty', lead='banjo', key=-1)
    s.sfx(t + 0.3, 'shiphorn', 0.7)
    s.sfx(t + 1.0, 'surf', 0.5)
    outside(s, t, 'day', seed=1811, x0=-22.0, x1=8.0, dur=6.6)
    for a in (N, H, P, B, G):
        a.hide(t, TB)


# ============================================================================= B: the open sea (day)
def part_b(s, N, H, P, B, G):
    t = TB
    dip(s, t)
    loc = deck(s, t, seed=1802, speed=3.0)
    loc.add('volcano', x=0.0, D=60.0, arrive=(t + 74.0, t + 80.0, 40.0))
    s.music(t, 'dance', lead='accordion', drums='bossa', key=3)
    s.sfx(t + 0.5, 'surf', 0.5)
    s.sfx(t + 1.0, 'gulls', 0.5)
    place(G, t, MX, 10.05, NEST_H)
    place(N, t, 0.6, 7.2)
    place(B, t, WX, 7.75)
    B.face(t, 0.0, back=True)
    place(H, t, -4.0, 8.2)
    H.hold(t, TB2, 'mop', 'R')
    H.mode(t, t + 6.0, 'talk', hands=False)
    H.walk(t, t + 6.0, (-1.0, 8.6), (-3.6, 8.2))
    s.prop('cake_box', t, TB2, BOX[0] + 1.2, BOX[1] - 1.6, 0.0)
    P.hide(t, t + 50.0)
    s.shot_rect(t, -10.0, 10.0, 10.0, -0.3, 9.6)
    # Gigi: LAND HO!
    S(s, t + 3.0, ['giraffe_f'], 'medium')
    land_ho(s, G, t + 3.0, at='right')
    # everybody rushes to the rail... it's a WHALE
    N.skip(t + 5.6, t + 7.4, (3.4, 10.9))
    H.waddle(t + 5.8, t + 7.6, (1.6, 10.9))
    for a in (N, H):
        a.face(t + 7.6, 0.0, back=True)
    S(s, t + 5.6, ['ollie', 'halfbeard'], 'full')
    s.drop('whale', t + 8.0, t + 9.6, (6.0, 16.0, -1.4), (6.0, 16.0, 0.0), scale=1.2, stay=0.0)
    s.prop('whale', t + 9.6, t + 13.0, 6.0, 16.0, 0.0, scale=1.2)
    s.prop('whale', t + 11.0, t + 12.4, 6.0, 16.0, 0.0, scale=1.2, var=1)
    s.drop('whale', t + 13.0, t + 14.6, (6.0, 16.0, 0.0), (6.0, 16.0, -1.6), scale=1.2)
    s.sfx(t + 8.0, 'splash', 0.8)
    s.shot_rect(t + 8.0, -1.0, 12.0, 14.0, -0.3, 5.0)
    for a in (N, H):
        a.face(t + 9.8, 0.0)
        F(a, t + 9.8, 'wow', 'wide', 'up', '!', 0.8)
    # SPOUT - and the water lands on Halfbeard
    s.sfx(t + 11.0, 'spout', 1.0)
    s.drop('splash', t + 11.6, t + 12.4, (6.8, 16.0, 3.0), (1.6, 10.85, 1.4), arc=1.0, scale=2.2)
    s.on_actor('splash', t + 12.4, t + 13.2, H, dh=1.0, scale=2.0)
    s.sfx(t + 12.4, 'splash', 1.0)
    H.mode(t + 12.6, t + 14.0, 'shiver')
    F(H, t + 12.4, 'flat', 'closed', 'sad')
    S(s, t + 12.4, ['halfbeard'], 'medium')
    N.laugh(t + 13.4, t + 15.0)
    s.sfx(t + 13.6, 'giggle', 0.7)
    G.gesture(t + 14.2, t + 15.6, 'facepalm')
    S(s, t + 14.2, ['giraffe_f'], 'medium')
    # dolphins jump next to the ship - Ollie dives in and RIDES one
    s.music(t + 16.0, 'party', lead='banjo', drums='shanty', key=-2)
    for k in range(3):
        a = t + 16.4 + k * 1.1
        s.spin_drop('dolphin', a, a + 1.4, (-6.0 + k * 2.0, 15.0, -0.2), (-1.0 + k * 2.0, 15.0, -0.2), arc=2.2, turns=0.0, scale=1.3)
        s.sfx(a + 0.2, 'dolphin', 0.7)
        s.sfx(a + 1.3, 'splash', 0.5)
    S(s, t + 16.2, ['ollie'], 'full')
    F(N, t + 17.0, 'grin', 'wide', 'up', 'idea', 1.0)
    N.face(t + 18.8, 0.0, back=True)
    N.leap(t + 19.6, t + 20.6, (3.6, 17.5), height=2.2)
    N.rise(t + 19.6, t + 20.6, 0.0, -0.3)
    s.sfx(t + 19.6, 'whoosh_up', 0.7)
    s.sfx(t + 20.6, 'splash', 1.0)
    s.prop('splash', t + 20.6, t + 21.2, 3.6, 17.5, 0.0, scale=2.6)
    N.ok_water = [(t + 19.6, t + 31.0)]
    s.shot_rect(t + 19.6, -2.0, 9.0, 12.0, -0.3, 4.4)
    # on the dolphin's back, keeping up with the ship
    s.prop('dolphin', t + 21.6, t + 28.0, 3.6, 17.55, 0.25, scale=1.8)
    N.rise(t + 21.6, t + 22.0, -0.3, 0.55)
    N.mode(t + 22.0, t + 28.0, 'float')
    N.gesture(t + 22.4, t + 27.6, 'wave_both')
    F(N, t + 22.4, 'laugh', 'happy', 'up', 'notes', 1.6)
    s.sfx(t + 22.6, 'dolphin', 0.8)
    s.shot_rect(t + 21.6, 0.0, 7.2, 17.5, -0.4, 3.6)
    S(s, t + 24.4, ['ollie'], 'medium')
    # the dolphin flips him back onto the deck - right into the mop bucket
    s.prop('bucket', t, TB2, 2.4, 9.3, 0.0, scale=1.6)
    s.spin_drop('dolphin', t + 28.0, t + 29.2, (3.6, 17.55, 0.25), (5.0, 19.0, -0.3), arc=1.4, turns=0.0, scale=1.8)
    s.sfx(t + 28.0, 'dolphin', 0.8)
    N.leap(t + 28.0, t + 29.4, (2.4, 9.25), height=2.6)
    N.rise(t + 28.0, t + 29.4, 0.55, 0.3)
    N.spin(t + 28.0, t + 29.2, 2)
    s.sfx(t + 29.4, 'splash', 0.8)
    s.sfx(t + 29.45, 'bonk', 0.6)
    s.shot_rect(t + 28.0, -1.0, 6.0, 10.6, -0.3, 4.0)
    N.sit(t + 29.4, t + 31.4)
    N.rise(t + 31.4, t + 31.6, 0.3, 0.0)
    F(N, t + 29.6, 'grin', 'dizzy', 'up', 'stars', 1.2)
    H.laugh(t + 30.0, t + 31.6)
    S(s, t + 29.6, ['ollie', 'halfbeard'], 'medium')
    # Bruno starts the cake: plate on the table, a flour sack... POOF onto Halfbeard
    s.music(t + 32.0, 'bossa', lead='accordion', key=-4)
    B.face(t + 30.6, 0.0)
    B.walk(t + 30.6, t + 34.0, (-0.6, 8.0))
    s.prop('big_cake', t + 34.2, t + 46.0, BOX[0] - 1.4, BOX[1] + 0.2, 0.0, var=0)
    s.sfx(t + 34.2, 'thump', 0.5)
    S(s, t + 33.0, ['captainbear'], 'full')
    B.hold(t + 34.6, t + 37.0, 'basket', 'R')
    B.gesture(t + 36.4, t + 37.0, 'push')
    H.walk(t + 33.0, t + 35.6, (-1.6, 8.4))
    F(H, t + 35.6, 'grin', 'open', 'up')
    s.sfx(t + 37.0, 'whoosh', 0.8)
    s.on_actor('flour', t + 37.0, t + 38.6, H, dh=0.8, scale=1.6, var=3)
    s.on_actor('cream', t + 37.0, t + 52.0, H, dh=0.95, dD=-0.12, scale=1.3)
    F(H, t + 37.2, 'flat', 'closed', 'flat')
    s.sfx(t + 37.2, 'pop', 0.6)
    S(s, t + 37.0, ['halfbeard'], 'close', dy=0.15)
    N.laugh(t + 38.4, t + 39.8)
    B.laugh(t + 38.4, t + 39.8)
    S(s, t + 38.4, ['captainbear', 'halfbeard', 'ollie'], 'full')
    # the sponge layer appears (Bruno mixes like crazy)
    B.mode(t + 40.0, t + 44.0, 'spin', turns=3)
    s.sfx(t + 40.0, 'whoosh', 0.6)
    s.sfx(t + 42.0, 'whoosh', 0.6)
    s.prop('flour', t + 40.0, t + 44.0, BOX[0] - 1.4, BOX[1] + 0.1, 0.3, scale=2.0, var=7)
    s.prop('big_cake', t + 44.0, TB2, BOX[0] - 1.4, BOX[1] + 0.2, 0.0, var=1)
    s.sfx(t + 44.0, 'tada', 0.7)
    F(B, t + 44.2, 'grin', 'happy', 'up', 'sparkle', 1.2)
    S(s, t + 44.0, ['captainbear'], 'medium')
    # Halfbeard eyes the cake... patch slips again... he walks into the WHEEL - the ship swings around
    s.music(t + 47.0, 'sneaky', lead='banjo', drums='tick', key=2)
    patch(H, t + 47.0, 1)
    F(H, t + 47.2, 'smirk', 'open', 'sly')
    H.tiptoe(t + 47.2, t + 49.6, (-0.8, 8.9))
    S(s, t + 47.2, ['halfbeard'], 'full')
    B.walk(t + 47.0, t + 48.4, (-3.0, 7.0))
    patch(H, t + 50.0, -1)
    s.sfx(t + 50.0, 'slide_down', 0.6)
    F(H, t + 50.1, 'flat', 'wide', 'flat', '?', 1.0)
    H.walk(t + 50.8, t + 53.0, (WX - 0.2, 7.0))
    H.gesture(t + 50.8, t + 53.0, 'reach')
    S(s, t + 51.0, ['halfbeard'], 'full', move=0.6)
    s.sfx(t + 53.0, 'bonk', 0.8)
    s.sfx(t + 53.2, 'creak', 1.0)
    loc.roll = lambda tt, t0=t + 53.2: 1.2 * math.sin(2 * math.pi * tt / 6.0) + (7.0 * math.sin(math.pi * clamp((tt - t0) / 3.6)) if t0 <= tt < t0 + 3.6 else 0.0)
    H.spin(t + 53.0, t + 54.4, 2)
    for a in (N, B):
        F(a, t + 53.4, 'wow', 'wide', 'up', '!', 0.8)
    N.slide(t + 53.4, t + 55.2, (0.4, 7.6))
    B.slide(t + 53.4, t + 55.2, (-4.4, 7.4))
    G.mode(t + 53.4, t + 56.4, 'tremble')
    s.shot_rect(t + 53.2, -8.0, 8.0, 9.0, -0.3, 9.0)
    # Bruno grabs the wheel and straightens the ship
    B.walk(t + 55.4, t + 58.2, (WX, 7.75))
    B.face(t + 58.2, 0.0, back=True)
    s.sfx(t + 58.4, 'creak', 0.7)
    H.fall(t + 57.0, 1.4)
    F(H, t + 57.0, 'wavy', 'dizzy', 'up', 'stars', 1.4)
    S(s, t + 57.0, ['halfbeard'], 'medium')
    # Postie brings the next letter: CHOCOLATE
    s.music(t + 60.0, 'shanty', lead='banjo', drums='bossa', key=5)
    place(P, t + 50.0, 16.0, 9.0, 5.0)
    fly(s, P, t + 60.0, t + 62.4, 5.0, 0.0, (2.6, 7.6))
    s.on_actor('mail_bag', t + 60.0, TB2, P, dh=0.42, dx=0.3, dD=-0.06, scale=0.6)
    s.sfx(t + 62.4, 'coo', 0.7)
    S(s, t + 60.4, ['postie'], 'full', move=0.5)
    N.walk(t + 61.0, t + 62.6, (1.4, 7.4))
    P.gesture(t + 62.8, t + 63.6, 'offer')
    N.hold(t + 63.4, t + 70.0, 'post_letter', 'R')
    N.gesture(t + 63.6, t + 68.0, 'hold_up', hand='R')
    s.prop('post_letter', t + 64.2, t + 67.8, 1.6, 7.0, 1.2, scale=2.0, var=1)
    s.shot_rect(t + 64.2, 0.6, 2.6, 7.0, 0.9, 2.1)
    s.sfx(t + 64.4, 'ding', 0.7)
    F(N, t + 68.0, 'grin', 'happy', 'up', 'heart', 1.0)
    S(s, t + 68.0, ['ollie', 'postie'], 'medium')
    # Gigi: LAND HO! ...everybody looks... this time it's REALLY land: the volcano island
    S(s, t + 71.0, ['giraffe_f'], 'medium')
    land_ho(s, G, t + 71.0, at='right')
    for a in (N, H):
        F(a, t + 72.4, 'flat', 'open', 'flat')
    N.gesture(t + 72.6, t + 73.6, 'facepalm')
    S(s, t + 72.4, ['ollie', 'halfbeard'], 'medium')
    s.shot_rect(t + 74.4, -10.0, 10.0, 12.0, -0.3, 6.0)
    s.sfx(t + 76.0, 'shiphorn', 0.9)
    for a in (N, H, P):
        a.face(t + 77.6, 0.0)
    N.gesture(t + 78.0, t + 80.0, 'cheer')
    H.gesture(t + 78.0, t + 80.0, 'cheer')
    F(N, t + 78.0, 'grin', 'happy', 'up', '!', 0.8)
    S(s, t + 78.0, ['ollie', 'halfbeard', 'postie'], 'full')
    G.dance(t + 80.0, t + 86.0, 'bounce')
    S(s, t + 81.6, ['giraffe_f'], 'medium')
    S(s, t + 84.4, ['ollie', 'halfbeard'], 'medium')


def part_b2(s, N, H, P, B, G):
    t = TB2
    dip(s, t)
    s.music(t, 'dreamy', lead='accordion', drums='bossa', key=-2)
    s.sfx(t + 0.3, 'shiphorn', 0.8)
    outside(s, t, 'sunset', seed=1812, x0=-20.0, x1=-2.0, dur=6.0,
            extra=lambda loc: loc.add('volcano', x=10.0, D=50.0, sunset=True))
    for a in (N, H, P, B, G):
        a.hide(t, TC)


# ============================================================================= C: the volcano port at sunset
def part_c(s, N, H, P, B, G):
    t = TC
    dip(s, t)
    volcano_port(s, t)
    s.music(t, 'carnival', lead='banjo', drums='bossa', key=-3, bpm=-20)
    s.sfx(t + 0.4, 'surf', 0.5)
    s.prop('sail_ship', t, TD, 13.0, 19.0, 0.0, var=2, scale=0.85)
    G.hide(t, TD)
    # off the pier onto the beach
    place(B, t, 13.4, 13.4)
    place(N, t, 12.4, 14.4)
    place(H, t, 14.2, 15.4)
    place(P, t, 12.0, 13.0, 3.0)
    B.walk(t + 0.4, t + 4.2, (9.4, 10.6), (7.6, 9.0))
    N.skip(t + 0.6, t + 4.0, (9.6, 10.0), (4.6, 8.4))
    H.waddle(t + 1.0, t + 5.4, (10.2, 11.6), (8.6, 8.2))
    fly(s, P, t + 0.6, t + 4.0, 3.0, 0.0, (3.4, 7.6))
    s.shot_rect(t, -2.0, 16.0, 11.0, -0.3, 8.0)
    S(s, t + 3.0, ['ollie', 'captainbear'], 'full', move=0.6)
    # the cocoa stall: a meerkat sells a big bar of chocolate
    seller = s.extra('meerkat', 6.0, 10.05, style='watch', react=False)
    seller.hide(0.0, t)
    seller.hide(TD, 1e9)
    seller.gesture(t + 5.6, t + 6.6, 'wave', hand='R')
    seller.gesture(t + 7.6, t + 8.6, 'offer')
    B.gesture(t + 6.6, t + 7.6, 'point', at=(6.0, 9.6, 1.4))
    B.hold(t + 8.4, t + 9.6, 'cake', 'R')
    B.gesture(t + 8.4, t + 9.6, 'offer')
    N.walk(t + 6.0, t + 7.8, (5.4, 8.6))
    N.hold(t + 8.6, t + 26.0, 'choco', 'R')
    s.sfx(t + 8.6, 'sparkle', 0.7)
    F(N, t + 8.8, 'grin', 'happy', 'up', 'heart', 1.0)
    S(s, t + 5.6, ['captainbear', 'ollie'], 'medium')
    s.shot_rect(t + 8.4, 3.4, 8.4, 9.0, -0.2, 2.8)
    # RUMBLE! the volcano puffs - Halfbeard hides behind a palm, his striped tail sticking out
    s.music(t + 10.0, 'tension', lead='flute', drums='toms', key=3)
    s.sfx(t + 10.0, 'rumble', 1.0)
    s.shake(t + 10.0, 6, 1.2)
    s.shot_rect(t + 10.0, -10.0, 16.0, 30.0, -0.3, 22.0)
    for a in (N, B):
        F(a, t + 10.4, 'wow', 'wide', 'up', '!', 0.8)
    H.sprint(t + 11.8, t + 13.6, (7.1, 10.25))
    F(H, t + 11.8, 'wow', 'wide', 'up', 'sweat', 1.2)
    S(s, t + 11.8, ['halfbeard'], 'full', move=0.5)
    H.mode(t + 13.6, t + 17.4, 'tremble')
    s.shot_rect(t + 14.4, 3.6, 9.4, 9.8, -0.2, 3.0)
    s.sfx(t + 14.6, 'giggle', 0.6)
    P.laugh(t + 15.0, t + 16.4)
    # Ollie floats on his back in the hot spring, the chocolate on his tummy... it MELTS
    s.music(t + 17.4, 'dreamy', lead='vibes', drums='bossa', key=-4)
    N.walk(t + 15.4, t + 17.6, (-1.2, 7.8))
    N.leap(t + 17.8, t + 18.4, (-3.0, 8.2), height=0.5)
    N.rise(t + 17.8, t + 18.4, 0.0, -0.1)
    s.sfx(t + 18.4, 'splash', 0.8)
    N.ok_water = getattr(N, 'ok_water', []) + [(t + 17.8, t + 27.6)]
    N.mode(t + 18.4, t + 25.0, 'sleep')
    N.rise(t + 18.6, t + 19.0, -0.1, 0.0)
    s.on_actor('splash', t + 18.4, t + 19.0, N, dh=0.2, scale=1.6)
    F(N, t + 19.0, 'smile', 'closed', 'up', 'notes', 2.0)
    s.shot_rect(t + 18.4, -5.6, -0.4, 8.2, -0.3, 2.4)
    s.sfx(t + 20.0, 'bubbles', 0.6)
    s.on_actor('melt', t + 21.6, t + 27.6, N, dh=0.65, dD=-0.12, scale=0.8)
    s.sfx(t + 21.6, 'sizzle', 0.6)
    B.walk(t + 19.0, t + 21.4, (-0.2, 7.4))
    F(B, t + 22.0, 'wow', 'wide', 'up', '!', 0.8)
    B.gesture(t + 22.4, t + 24.0, 'point', at='ollie')
    S(s, t + 22.0, ['captainbear', 'ollie'], 'medium')
    N.mode(t + 25.0, t + 25.6, 'shake')
    F(N, t + 25.0, 'wow', 'wide', 'up', 'sweat', 1.0)
    N.leap(t + 25.6, t + 26.2, (-0.4, 7.2), height=0.6)
    N.gesture(t + 26.4, t + 27.6, 'shrug')
    F(N, t + 26.4, 'innocent', 'open', 'sad')
    s.on_actor('choco', t + 26.2, t + 33.0, N, dh=0.62, dD=-0.12, scale=0.9)
    S(s, t + 26.2, ['ollie', 'captainbear'], 'medium')
    # Halfbeard grabs for the chocolate... slips on a wet rock... SPLASH into the hot spring - OUT like a rocket!
    s.music(t + 28.0, 'silly', lead='banjo', drums='funk', key=-6)
    H.tiptoe(t + 28.0, t + 30.4, (8.0, 8.6), (2.0, 6.9), (-1.4, 7.4))
    F(H, t + 28.0, 'smirk', 'open', 'sly')
    S(s, t + 28.2, ['halfbeard', 'ollie'], 'full')
    H.gesture(t + 30.4, t + 30.9, 'reach', at='ollie')
    N.jump(t + 30.6, height=0.5, dur=0.4)
    H.leap(t + 30.9, t + 31.6, (-3.0, 8.2), height=0.4)
    H.rise(t + 30.9, t + 31.6, 0.0, -0.2)
    H.ok_water = [(t + 30.9, t + 34.0)]
    s.sfx(t + 31.6, 'splash', 1.0)
    s.prop('splash', t + 31.6, t + 32.2, -3.0, 8.2, 0.0, scale=2.0)
    H.mode(t + 31.6, t + 32.4, 'swim')
    F(H, t + 31.8, 'wow', 'wide', 'up', 'sweat', 0.8)
    s.shot_rect(t + 31.4, -6.0, 0.0, 8.2, -0.3, 2.8)
    s.sfx(t + 32.4, 'sizzle', 1.0)
    s.sfx(t + 32.5, 'whoosh_up', 1.0)
    H.leap(t + 32.4, t + 33.6, (-6.4, 8.6), height=2.6)
    H.rise(t + 32.4, t + 33.6, -0.2, 0.0)
    H.sp['fur_hot'] = [(t + 32.4, t + 40.0)]
    H.sprint(t + 33.6, t + 36.4, (-2.0, 12.6), (4.0, 12.8))
    F(H, t + 33.6, 'wow', 'wide', 'up', 'anger', 1.4)
    S(s, t + 33.6, ['halfbeard'], 'full', move=0.8)
    # cools down in the sea foam - PSSSH
    H.sit(t + 36.4, t + 40.0)
    H.ok_water = H.ok_water + [(t + 36.0, t + 40.4)]
    H.rise(t + 36.4, t + 36.6, 0.0, -0.25)
    s.sfx(t + 36.4, 'sizzle', 1.0)
    s.prop('steam', t + 36.4, t + 39.0, 4.0, 13.0, 0.0)
    s.on_actor('splash', t + 36.4, t + 37.0, H, dh=0.2, scale=1.4)
    F(H, t + 36.8, 'smile', 'closed', 'up')
    s.sfx(t + 37.0, 'aww', 0.4)
    S(s, t + 36.6, ['halfbeard'], 'medium')
    for a in (N, B, P):
        a.laugh(t + 38.0, t + 39.6)
    s.sfx(t + 38.2, 'laugh', 0.6)
    S(s, t + 38.0, ['ollie', 'captainbear', 'postie'], 'full')
    # back to the ship before dark (horn)
    s.music(t + 41.0, 'shanty', lead='accordion', drums='bossa', key=-1, bpm=-10)
    s.sfx(t + 41.2, 'shiphorn', 0.9)
    H.rise(t + 40.0, t + 40.2, -0.25, 0.0)
    for a, dest, st in ((B, (12.6, 13.6), 'walk'), (N, (12.0, 14.4), 'skip'), (H, (13.6, 15.2), 'waddle')):
        a.walk(t + 41.6, t + 47.0, (5.0, 11.4), (10.8, 12.4), dest, style=st)
    fly(s, P, t + 42.0, t + 46.0, 0.0, 3.0, (12.0, 13.0))
    S(s, t + 41.6, ['ollie', 'captainbear', 'halfbeard'], 'full', move=1.0)
    s.shot_rect(t + 47.0, 2.0, 20.0, 14.0, -0.3, 9.0)
    s.caption(t + 51.0, t + 54.6, 'That night...')


# ============================================================================= D: the night sea (glowing waves) - the night raid
def part_d(s, N, H, P, B, G):
    t = TD
    dip(s, t)
    deck(s, t, sky='night', seed=1804, speed=1.6, glow=True, roll=(0.8, 7.0))
    s.music(t, 'sleepy', lead='accordion', key=2, bpm=-8)
    s.sfx(t + 0.4, 'surf', 0.4)
    s.sfx(t + 6.0, 'surf', 0.3)
    place(G, t, MX, 10.05, NEST_H)
    CK = (BOX[0] - 1.4, BOX[1] + 0.2)
    # Bruno adds the CHOCOLATE layer
    s.prop('big_cake', t, t + 4.6, CK[0], CK[1], 0.0, var=1)
    s.prop('big_cake', t + 4.6, TD2, CK[0], CK[1], 0.0, var=2)
    place(B, t, CK[0] + 1.3, CK[1] - 0.6)
    B.face(t, -0.6)
    B.hold(t, t + 4.4, 'choco', 'R')
    B.gesture(t + 2.4, t + 4.4, 'reach', at=(CK[0], CK[1], 0.8))
    s.sfx(t + 4.6, 'magic', 0.7)
    F(B, t + 4.8, 'grin', 'happy', 'up', 'sparkle', 1.2)
    place(N, t, CK[0] + 2.6, CK[1] - 1.4)
    place(H, t, CK[0] - 2.6, CK[1] - 1.0)
    place(P, t, 4.0, RAIL - 0.12, 1.12)
    s.shot_rect(t, -6.0, 6.0, CK[1], -0.3, 3.6)
    S(s, t + 3.0, ['captainbear'], 'medium')
    N.gesture(t + 5.2, t + 6.4, 'clap')
    F(N, t + 5.2, 'grin', 'heart', 'up', 'heart', 1.0)
    S(s, t + 5.2, ['ollie', 'captainbear'], 'medium')
    # everybody yawns and goes to sleep (Ollie floats... no: curled up on a coil of rope; Bruno at the wheel)
    for a in (N, B, H):
        F(a, t + 7.4, 'o', 'sleepy', 'sad')
    s.sfx(t + 7.6, 'aww', 0.3)
    B.walk(t + 8.4, t + 10.4, (WX, 7.75))
    N.walk(t + 8.4, t + 9.8, (3.0, 6.4))
    N.sleep(t + 10.0, t + 27.0)
    B.sit(t + 10.6, t + 40.0)
    F(B, t + 11.0, 'smile', 'closed', 'up', 'zzz', 8.0)
    H.sleep(t + 9.4, t + 15.0)
    F(G, t + 9.0, 'smile', 'closed', 'up', 'zzz', 6.0)
    F(P, t + 9.6, 'smile', 'closed', 'up', 'zzz', 6.0)
    s.sfx(t + 11.0, 'snore', 0.3)
    s.sfx(t + 13.0, 'surf', 0.3)
    s.shot_rect(t + 9.0, -9.0, 9.0, 9.0, -0.3, 9.0)
    S(s, t + 12.0, ['ollie'], 'medium')
    # ONE eye opens... Halfbeard tiptoes in the moonlight
    s.music(t + 15.0, 'sneaky', lead='musicbox', drums='sneak', key=-2)
    F(H, t + 15.0, 'smirk', 'open', 'sly')
    s.sfx(t + 15.0, 'tick', 0.5)
    S(s, t + 15.0, ['halfbeard'], 'close', dy=0.15)
    H.tiptoe(t + 16.4, t + 20.4, (1.8, 6.9))
    S(s, t + 16.4, ['halfbeard'], 'full', move=0.6)
    # steps on Ollie's tail - SQUEAK - freezes like a statue
    s.sfx(t + 20.4, 'squeak', 0.9)
    N.squash(t + 20.4, 0.9, 0.2)
    F(N, t + 20.4, 'frown', 'closed', 'sad')
    H.mode(t + 20.6, t + 23.0, 'tremble')
    H.gesture(t + 20.6, t + 23.0, 'arms_up')
    F(H, t + 20.5, 'wow', 'wide', 'up', 'sweat', 1.4)
    S(s, t + 20.4, ['halfbeard', 'ollie'], 'medium')
    N.mode(t + 21.4, t + 22.4, 'shake')
    F(N, t + 22.4, 'smile', 'closed', 'up')
    s.sfx(t + 22.6, 'snore', 0.4)
    H.tiptoe(t + 23.4, t + 26.4, (CK[0] + 1.0, CK[1] - 0.25))
    S(s, t + 23.4, ['halfbeard'], 'full', move=0.5)
    # at the cake: a finger in the frosting... then he sees GRANDMA's photo on the table
    H.gesture(t + 26.6, t + 27.4, 'reach', at=(CK[0], CK[1], 0.8))
    s.on_actor('frosting', t + 27.6, t + 50.0, H, dh=0.95, dx=0.0, dD=-0.12, scale=1.3)
    H.gesture(t + 27.4, t + 28.4, 'eat')
    s.sfx(t + 27.6, 'slurp', 0.7)
    F(H, t + 27.6, 'chew', 'happy', 'up', 'heart', 1.0)
    S(s, t + 26.6, ['halfbeard'], 'close', dy=0.15)
    s.prop('post_letter', t, TD2, CK[0] + 0.95, CK[1] - 0.3, 0.0, scale=0.9, var=3)
    H.look_at(t + 28.8, t + 32.4, (CK[0] + 0.95, CK[1] - 0.3, 0.2))
    s.shot_rect(t + 29.0, CK[0] + 0.3, CK[0] + 1.6, CK[1] - 0.3, -0.05, 0.75)
    s.music(t + 29.0, 'sad', lead='accordion', drums='none', key=-5)
    F(H, t + 30.4, 'frown', 'open', 'sad')
    S(s, t + 30.4, ['halfbeard'], 'close', dy=0.15)
    # Postie wakes up: COO COO! - the mast lantern... everybody wakes up
    F(P, t + 32.6, 'wow', 'wide', 'up', '!', 0.8)
    P.gesture(t + 32.6, t + 34.0, 'flap')
    s.sfx(t + 32.6, 'coo', 1.0)
    s.sfx(t + 33.2, 'coo', 1.0)
    S(s, t + 32.6, ['postie'], 'medium')
    for a in (N, B):
        F(a, t + 34.0, 'wow', 'wide', 'up', '!', 0.8)
    N.leap(t + 34.0, t + 34.4, (3.0, 6.4), height=0.3)
    B.walk(t + 34.4, t + 36.6, (CK[0] + 1.4, CK[1] - 1.2))
    N.walk(t + 34.6, t + 36.8, (CK[0] + 2.4, CK[1] - 0.8))
    S(s, t + 34.4, ['halfbeard', 'captainbear', 'ollie'], 'full')
    # caught - frosting on his nose
    B.gesture(t + 37.0, t + 38.4, 'hips')
    F(B, t + 37.0, 'frown', 'open', 'angry', 'anger', 1.0)
    F(H, t + 37.4, 'innocent', 'open', 'sad', 'sweat', 1.2)
    H.gesture(t + 38.4, t + 39.6, 'cover_mouth')
    S(s, t + 37.0, ['captainbear', 'halfbeard'], 'medium')
    S(s, t + 39.4, ['halfbeard'], 'close', dy=0.15)
    # Ollie doesn't shout: he cuts a small slice from the back and offers it to him
    F(N, t + 41.0, 'smile', 'open', 'up', 'idea', 1.0)
    N.gesture(t + 41.6, t + 42.4, 'reach', at=(CK[0], CK[1], 0.8))
    s.sfx(t + 42.0, 'crunch', 0.4)
    N.hold(t + 42.4, t + 45.0, 'cake', 'R')
    N.gesture(t + 43.4, t + 45.0, 'offer')
    S(s, t + 41.0, ['ollie', 'halfbeard'], 'medium')
    H.hold(t + 45.0, t + 52.0, 'cake', 'R')
    F(H, t + 45.2, 'wow', 'wide', 'up')
    F(H, t + 46.4, 'smile', 'cry', 'up', 'heart', 1.6)
    s.sfx(t + 46.4, 'aww', 0.6)
    S(s, t + 45.2, ['halfbeard'], 'close', dy=0.15)
    # mid-video SUBSCRIBE while they share under the stars
    s.subscribe(t + 47.4, 'ollie')
    s.music(t + 47.4, 'dreamy', lead='musicbox', drums='bossa', key=4)
    B.hold(t + 47.6, t + 56.0, 'cake', 'R')
    N.hold(t + 47.6, t + 56.0, 'cake', 'L')
    for a in (N, B, H):
        a.gesture(t + 48.6, t + 54.0, 'eat')
        F(a, t + 48.6, 'chew', 'happy', 'up')
    for k in range(4):
        s.sfx(t + 49.0 + k * 1.2, 'chomp', 0.4)
    s.shot_rect(t + 47.4, -4.6, 5.0, 8.4, -0.3, 3.4)
    B.gesture(t + 54.4, t + 55.6, 'pat')
    F(B, t + 54.4, 'smile', 'happy', 'up')
    S(s, t + 54.4, ['captainbear', 'halfbeard'], 'medium')
    # they sit at the rail and watch the glowing waves; a shooting star
    for a, x in ((N, 2.2), (H, 0.8), (B, -0.8)):
        a.walk(t + 57.0, t + 59.4, (x, RAIL - 0.5))
        a.face(t + 59.4, 0.0, back=True)
        a.sit(t + 59.6, t + 70.0)
    s.drop('drop', t + 63.0, t + 64.4, (-8.0, 40.0, 14.0), (8.0, 40.0, 9.0), scale=6.0)
    s.sfx(t + 63.2, 'sparkle', 0.8)
    s.shot_rect(t + 59.6, -3.4, 4.6, 11.0, -0.3, 4.4)
    S(s, t + 65.0, ['halfbeard'], 'medium')
    F(H, t + 65.0, 'smile', 'happy', 'up', 'heart', 1.4)


def part_d2(s, N, H, P, B, G):
    t = TD2
    dip(s, t)
    s.music(t, 'happy', lead='banjo', drums='bossa', key=6, bpm=-10)
    s.sfx(t + 0.3, 'shiphorn', 0.8)
    s.sfx(t + 0.8, 'gulls', 0.6)
    outside(s, t, 'day', seed=1813, x0=-20.0, x1=0.0, dur=6.0,
            extra=lambda loc: loc.add('canal_houses', x0=-10.0, D=46.0))
    for a in (N, H, P, B, G):
        a.hide(t, TE)


# ============================================================================= E: the canal city - strawberries
def part_e(s, N, H, P, B, G):
    t = TE
    dip(s, t)
    canal_city(s, t)
    s.music(t, 'bossa', lead='banjo', drums='funk', key=1)
    s.sfx(t + 0.5, 'bird', 0.5)
    s.sfx(t + 2.0, 'shipbell', 0.4)
    G.hide(t, TF)
    walkers(s, t, 7, 3.0, 6.0, 1880, x0=-18.0, x1=18.0)
    # a gondola glides past
    GON = s.extra('human', -26.0, 12.4, react=False, fur=(232, 190, 150), shirt=(250, 250, 250), sleeve=None,
                  legcol=(40, 40, 50), hairstyle=1, capc=(30, 30, 36))
    GON.hide(0.0, t)
    GON.hide(TF, 1e9)
    GON.walk(t, t + 22.0, (-2.4, 12.4))
    GON.walk(t + 37.0, t + 52.0, (20.0, 12.4))
    GON.ok_water = [(t, TF)]
    s.on_actor('gondola', t, TF, GON, dh=0.0, dx=0.6, dD=-0.06)
    place(N, t, 6.0, 6.4)
    place(H, t, 7.6, 6.8)
    place(B, t, 8.8, 5.8)
    place(P, t, 7.0, 6.0, 2.6)
    H.hold(t, t + 12.0, 'mop', 'R')
    N.walk(t, t + 3.6, (-3.4, 7.2))
    B.walk(t + 0.2, t + 3.8, (-1.8, 6.4))
    H.waddle(t + 0.4, t + 4.2, (-0.2, 7.0))
    fly(s, P, t + 0.2, t + 4.0, 2.6, 0.0, (-6.6, 7.4))
    S(s, t, ['ollie', 'captainbear', 'halfbeard'], 'full', move=0.8)
    # Postie's letter: STRAWBERRIES - the stall
    s.prop('post_letter', t + 4.6, t + 8.0, -5.4, 6.9, 0.9, scale=1.8, var=2)
    s.shot_rect(t + 4.6, -7.4, -4.2, 7.0, 0.0, 1.9)
    s.sfx(t + 4.8, 'ding', 0.7)
    seller = s.extra('panda', -5.0, 8.9, style='watch', react=False)
    seller.hide(0.0, t)
    seller.hide(TF, 1e9)
    seller.gesture(t + 8.4, t + 9.6, 'offer')
    B.gesture(t + 8.0, t + 9.0, 'point', at=(-5.0, 8.4, 1.2))
    S(s, t + 8.0, ['captainbear', 'ollie'], 'medium')
    # Halfbeard carries the big basket for them (he's helping!)
    H.walk(t + 9.6, t + 11.4, (-4.4, 7.4))
    F(H, t + 11.6, 'grin', 'happy', 'up')
    H.hold(t + 12.0, t + 20.8, 'strawberries', 'R')
    H.gesture(t + 12.0, t + 20.8, 'carry')
    F(B, t + 12.6, 'o', 'wide', 'up', '?', 1.0)
    F(N, t + 12.6, 'grin', 'happy', 'up', 'heart', 1.0)
    S(s, t + 12.0, ['halfbeard', 'captainbear'], 'medium')
    s.music(t + 14.0, 'party', lead='banjo', drums='bossa', key=-4)
    H.waddle(t + 14.0, t + 19.6, (3.0, 8.4))
    S(s, t + 14.0, ['halfbeard'], 'full', move=0.5)
    # trips over a mooring rope at the canal edge: the basket flies - he catches it - but falls IN
    s.prop('rope', t, TF, 3.4, 8.9, 0.0, scale=1.6, var=1)
    s.music(t + 19.6, 'chase', lead='banjo', drums='funk', key=3, bpm=10)
    s.sfx(t + 19.8, 'boing', 0.6)
    F(H, t + 19.8, 'wow', 'wide', 'up', '!', 0.8)
    s.spin_drop('strawberries', t + 20.8, t + 21.8, (3.4, 8.6, 1.4), (4.4, 9.0, 2.4), arc=0.6, turns=1, scale=1.6)
    H.leap(t + 20.2, t + 21.8, (4.4, 9.0), height=1.4)
    H.hold(t + 21.8, t + 30.0, 'strawberries', 'R')
    H.gesture(t + 21.8, t + 30.0, 'hold_up', hand='R')
    H.leap(t + 21.8, t + 22.6, (4.6, 10.6), height=0.3)
    H.rise(t + 21.8, t + 22.6, 0.0, -0.3)
    H.ok_water = getattr(H, 'ok_water', []) + [(t + 21.8, t + 36.0)]
    s.sfx(t + 22.6, 'splash', 1.0)
    s.prop('splash', t + 22.6, t + 23.2, 4.6, 10.6, 0.0, scale=2.2)
    H.mode(t + 22.6, t + 27.2, 'swim')
    F(H, t + 22.8, 'wow', 'wide', 'up', 'sweat', 1.2)
    s.shot_rect(t + 20.0, 0.0, 8.0, 9.4, -0.3, 3.4)
    # the basket stays DRY above his head
    S(s, t + 23.4, ['halfbeard'], 'medium')
    # Ollie the otter dives in and pushes him to the gondola
    F(N, t + 23.0, 'wow', 'wide', 'up', '!', 0.6)
    N.sprint(t + 23.4, t + 24.6, (3.8, 8.9))
    N.leap(t + 24.6, t + 25.4, (5.0, 10.9), height=0.8)
    N.rise(t + 24.6, t + 25.4, 0.0, -0.3)
    N.ok_water = getattr(N, 'ok_water', []) + [(t + 24.6, t + 36.0)]
    s.sfx(t + 25.4, 'splash', 0.9)
    N.mode(t + 25.4, t + 29.6, 'swim')
    S(s, t + 25.0, ['ollie', 'halfbeard'], 'full')
    N.slide(t + 26.4, t + 29.4, (-0.4, 11.9))
    H.slide(t + 26.4, t + 29.2, (-1.4, 12.2))
    s.sfx(t + 27.0, 'bubbles', 0.6)
    S(s, t + 27.2, ['ollie', 'halfbeard'], 'full', move=0.8)
    # the gondolier lifts them aboard
    H.rise(t + 29.4, t + 30.0, -0.3, 0.3)
    N.rise(t + 29.6, t + 30.2, -0.3, 0.3)
    ride_g = lambda a, t0, t1, dx: a.attach.append((t0, t1, GON, dx, -0.02, 0.3, False))
    H.teleport(t + 30.0, -1.2, 12.38)
    N.teleport(t + 30.2, -0.2, 12.38)
    ride_g(H, t + 30.0, t + 36.0, -1.2 + 2.4)
    ride_g(N, t + 30.2, t + 36.0, -0.2 + 2.4)
    H.sit(t + 30.2, t + 36.0)
    N.sit(t + 30.4, t + 36.0)
    s.on_actor('strawberries', t + 30.0, t + 36.0, H, dh=0.6, dD=-0.08, scale=1.2)
    GON.gesture(t + 30.0, t + 36.0, 'wave', hand='R')
    s.sfx(t + 30.4, 'laugh', 0.4)
    F(H, t + 30.6, 'grin', 'happy', 'up')
    s.music(t + 30.4, 'shanty', lead='banjo', drums='bossa', key=-6, bpm=-14)
    s.shot_rect(t + 30.2, -5.0, 3.0, 12.4, -0.3, 3.4)
    # Bruno waits at the edge - THUMBS UP for Halfbeard
    B.walk(t + 26.0, t + 30.0, (1.6, 8.6))
    B.face(t + 30.0, 0.0)
    S(s, t + 33.0, ['captainbear'], 'medium')
    B.gesture(t + 33.2, t + 34.8, 'thumbs_up')
    F(B, t + 33.2, 'grin', 'happy', 'up', 'heart', 1.0)
    # off the gondola: back on the sidewalk, wet, shiver - happy
    gx = lambda tt: GON.world_pos(tt)[0]
    H.teleport(t + 36.0, gx(t + 36.0) + 1.2, 12.38)
    N.teleport(t + 36.0, gx(t + 36.0) + 2.2, 12.38)
    H.leap(t + 36.0, t + 36.8, (3.0, 8.6), height=0.8)
    N.leap(t + 36.2, t + 37.0, (4.0, 8.4), height=0.8)
    H.rise(t + 36.0, t + 36.8, 0.3, 0.0)
    N.rise(t + 36.2, t + 37.0, 0.3, 0.0)
    H.hold(t + 37.0, t + 52.0, 'strawberries', 'R')
    H.mode(t + 37.4, t + 38.6, 'shiver')
    N.mode(t + 37.4, t + 38.6, 'shake')
    s.sfx(t + 37.4, 'squelch', 0.6)
    S(s, t + 37.0, ['ollie', 'halfbeard', 'captainbear'], 'full')
    B.gesture(t + 39.0, t + 40.4, 'pat')
    F(H, t + 39.4, 'smile', 'happy', 'up', 'heart', 1.4)
    S(s, t + 39.2, ['halfbeard'], 'close', dy=0.15)
    arrr(s, H, t + 41.6)
    for a in (N, B, P):
        a.laugh(t + 42.4, t + 44.0)
    s.sfx(t + 42.6, 'giggle', 0.7)
    S(s, t + 42.4, ['ollie', 'captainbear', 'postie', 'halfbeard'], 'full')
    # back to the ship - a dark cloud on the horizon
    s.music(t + 45.0, 'tension', lead='accordion', drums='tick', key=-3)
    for a, dest in ((B, (16.0, 6.4)), (N, (17.0, 7.0)), (H, (18.0, 7.4))):
        a.walk(t + 45.0, t + 52.0, dest)
    fly(s, P, t + 45.0, t + 50.0, 0.0, 3.0, (18.0, 7.2))
    S(s, t + 45.0, ['ollie', 'halfbeard'], 'full', move=0.8)
    s.sfx(t + 50.0, 'thunder', 0.4)
    s.caption(t + 52.6, t + 56.2, 'That night... a storm!')


# ============================================================================= F: the storm
def roll_storm(t):
    t0 = TF + 4.0
    base = 4.0 * math.sin(2 * math.pi * (t - t0) / 3.2)
    big = 0.0
    if TF + 15.0 <= t < TF + 20.0:
        big = 7.0 * math.sin(math.pi * (t - (TF + 15.0)) / 5.0)
    calm = clamp((t - (TF + 37.0)) / 5.0)
    return (base + big) * (1 - calm * 0.8)


def part_f(s, N, H, P, B, G):
    t = TF
    dip(s, t)
    # outside first: the little ship in the big storm (clear where we are)
    loc0 = outside(s, t, 'storm', seed=1814, var=1, x0=-8.0, x1=0.0, dur=4.0)
    loc0.rain = True
    loc0.storm_sky = True
    loc0.flashes = [t + 1.6]
    loc0.add('lightning', strikes=[(t + 1.6, 8.0)])
    s.music(t, 'chase', lead='brass', drums='shanty', key=-4, bpm=-6)
    s.sfx(t, 'stormwind', 0.9)
    s.sfx(t + 1.6, 'thunder', 1.0)
    for a in (N, H, P, B, G):
        a.hide(t, t + 4.0)
    t = TF + 4.0
    loc = deck(s, t, sky='night', seed=1806, storm=True, speed=6.0, roll=roll_storm)
    loc.rain = [(t, t + 29.0)]
    loc.storm_sky = [(t, t + 29.0)]
    strikes = [t + 2.0, t + 9.6, t + 17.4, t + 26.0]
    loc.flashes = strikes
    loc.add('lightning', strikes=[(a, 4.0 + (k % 2) * 8.0 - 6.0) for k, a in enumerate(strikes)])
    for k, a in enumerate(strikes):
        s.sfx(a, 'thunder', 1.0)
    for k in range(9):
        s.sfx(t + k * 4.0, 'stormwind', 0.6)
    CK = (BOX[0] - 1.4, BOX[1] + 0.2)
    place(G, t, MX, 10.05, NEST_H)
    G.gesture(t, t + 30.0, 'hug')
    G.mode(t, t + 30.0, 'tremble')
    F(G, t, 'wavy', 'wide', 'sad', 'sweat', 2.0)
    place(B, t, WX, 7.75)
    B.face(t, 0.0, back=True)
    B.gesture(t, t + 40.0, 'reach', at=(WX, 7.4, 1.3))
    place(N, t, CK[0] + 1.0, CK[1] - 0.4)
    N.gesture(t, t + 11.0, 'hug')
    F(N, t, 'frown', 'wide', 'sad', 'sweat', 1.4)
    place(H, t, -5.6, 7.6)
    H.gesture(t, t + 12.0, 'hug')
    F(H, t, 'wavy', 'wide', 'sad')
    place(P, t, -6.8, 9.0)
    P.hide(t, t + 36.0)
    s.prop('big_cake', t, t + 11.6, CK[0], CK[1], 0.0, var=3)
    s.shot_rect(t, -9.0, 9.0, 9.6, -0.3, 9.0)
    S(s, t + 2.8, ['captainbear'], 'medium')
    S(s, t + 5.0, ['ollie'], 'medium')
    S(s, t + 7.4, ['giraffe_f'], 'medium')
    S(s, t + 9.6, ['halfbeard'], 'medium')
    # the big wave: Ollie slips away from the cake... the cake slides to the open gangway
    s.sfx(t + 11.0, 'wave', 1.0)
    N.fall(t + 11.6, 1.6)
    N.slide(t + 11.6, t + 13.0, (-3.2, 7.4))
    F(N, t + 11.6, 'wow', 'wide', 'up', '!', 1.0)
    s.drop('big_cake', t + 11.6, t + 17.0, (CK[0], CK[1], 0.0), (6.4, 10.9, 0.0), var=3)
    s.prop('big_cake', t + 17.0, t + 18.2, 6.4, 10.9, 0.0, var=3)
    s.sfx(t + 12.0, 'scratch', 0.9)
    s.shot_rect(t + 11.6, -4.0, 9.0, 9.6, -0.3, 3.6)
    S(s, t + 13.4, ['ollie'], 'medium')
    # Halfbeard sees it... the patch is in the way... he pushes it UP: TWO EYES!
    s.music(t + 14.4, 'heroic', lead='accordion', drums='march', key=2)
    F(H, t + 14.4, 'wow', 'wide', 'up', '!', 0.8)
    S(s, t + 14.4, ['halfbeard'], 'close', dy=0.15)
    H.gesture(t + 15.4, t + 16.2, 'reach', at=(-5.6, 7.6, 1.2))
    patch(H, t + 15.8, 0)
    s.sfx(t + 15.8, 'pop', 0.8)
    F(H, t + 16.0, 'grin', 'wide', 'angry', 'sparkle', 1.0)
    s.sfx(t + 16.0, 'sparkle', 0.8)
    # SPRINT - DIVE - he catches the plate at the very edge, his tail wrapped around the post
    H.sprint(t + 16.4, t + 17.8, (4.6, 10.4))
    s.sfx(t + 16.4, 'whoosh', 0.9)
    S(s, t + 16.4, ['halfbeard'], 'full', move=0.5)
    H.leap(t + 17.8, t + 18.2, (6.2, 10.95), height=0.3)
    H.mode(t + 18.2, t + 23.6, 'bellyslide', dir=1)
    H.slide(t + 18.2, t + 18.3, (6.25, 10.98))
    s.sfx(t + 18.2, 'thump', 0.9)
    s.prop('big_cake', t + 18.2, t + 23.8, 6.9, 11.05, 0.0, var=3)
    s.shot_rect(t + 18.2, 3.8, 9.4, 10.9, -0.3, 2.6)
    F(H, t + 18.4, 'frown', 'closed', 'angry', 'sweat', 1.4)
    S(s, t + 20.0, ['halfbeard'], 'medium')
    # Ollie and Bruno pull him (and the cake) back
    N.waddle(t + 18.6, t + 21.0, (4.6, 10.6))
    B.sprint(t + 18.2, t + 21.4, (5.0, 10.0))
    N.mode(t + 21.2, t + 23.6, 'pull', side=-1)
    B.mode(t + 21.4, t + 23.6, 'pull', side=-1)
    s.sfx(t + 21.6, 'creak', 0.7)
    S(s, t + 21.2, ['halfbeard', 'ollie', 'captainbear'], 'full')
    H.slide(t + 23.6, t + 24.6, (4.4, 9.8))
    s.drop('big_cake', t + 23.8, t + 24.8, (6.9, 11.05, 0.0), (CK[0], CK[1], 0.0), var=3)
    s.prop('big_cake', t + 24.8, TG, CK[0], CK[1], 0.0, var=3)
    N.slide(t + 23.6, t + 24.6, (3.4, 9.6))
    B.slide(t + 23.6, t + 24.6, (5.6, 9.2))
    H.fall(t + 24.6, 1.4)
    s.sfx(t + 24.6, 'thump', 0.7)
    # the storm passes: rain stops, the clouds open, stars
    s.music(t + 30.0, 'dreamy', lead='accordion', drums='bossa', key=-1)
    S(s, t + 26.0, ['halfbeard'], 'medium')
    F(H, t + 26.2, 'smile', 'happy', 'up')
    s.shot_rect(t + 30.0, -9.0, 9.0, 10.0, -0.3, 9.0)
    s.sfx(t + 33.0, 'aww', 0.5)
    G.gesture(t + 31.0, t + 33.0, 'cheer')
    # Bruno salutes him - a real crew member; Halfbeard proudly says ARRR (still squeaky)
    B.walk(t + 33.0, t + 34.6, (3.0, 9.0))
    B.gesture(t + 35.0, t + 36.6, 'thumbs_up')
    F(B, t + 35.0, 'grin', 'happy', 'up', 'heart', 1.2)
    S(s, t + 35.0, ['captainbear', 'halfbeard'], 'medium')
    N.gesture(t + 37.0, t + 38.8, 'hug')
    H.gesture(t + 37.0, t + 38.8, 'hug')
    s.sfx(t + 37.2, 'aww', 0.6)
    S(s, t + 37.0, ['ollie', 'halfbeard'], 'medium')
    arrr(s, H, t + 40.4)
    S(s, t + 40.4, ['halfbeard'], 'close', dy=0.15)
    for a in (N, B):
        a.laugh(t + 41.2, t + 43.0)
    P.teleport(t + 36.0, -2.6, 9.6)
    P.laugh(t + 41.2, t + 43.0)
    s.sfx(t + 41.4, 'laugh', 0.6)
    S(s, t + 41.4, ['ollie', 'captainbear', 'halfbeard', 'postie'], 'full')
    s.caption(t + 52.0, t + 55.6, 'Next morning...')
    s.music(t + 44.0, 'sleepy', lead='banjo', key=3)
    for a in (N, H, B):
        a.sit(t + 45.0, TG)
        F(a, t + 46.0, 'smile', 'closed', 'up', 'zzz', 6.0)
    s.shot_rect(t + 45.0, -6.0, 8.0, 9.6, -0.3, 7.0)


# ============================================================================= G: sunrise - LAND HO (for real)
def part_g(s, N, H, P, B, G):
    t = TG
    dip(s, t)
    loc = deck(s, t, sky='sunset', seed=1807, speed=2.0, roll=(1.0, 6.0))
    loc.add('island_turtle', x=4.0, D=44.0, scale=1.5, arrive=(t + 6.0, t + 11.0, 40.0))
    s.music(t, 'dance', lead='flute', drums='bossa', key=-5)
    s.sfx(t + 0.4, 'gulls', 0.6)
    CK = (BOX[0] - 1.4, BOX[1] + 0.2)
    s.prop('big_cake', t, TH, CK[0], CK[1], 0.0, var=3)
    place(G, t, MX, 10.05, NEST_H)
    place(N, t, 2.0, 7.2)
    place(H, t, 0.4, 7.8)
    place(B, t, 4.0, 7.0)
    place(P, t, -2.6, 9.6)
    S(s, t, ['giraffe_f'], 'medium')
    land_ho(s, G, t + 0.6, at='right')
    # nobody even looks this time...
    for a in (N, H, B):
        F(a, t + 2.0, 'flat', 'sleepy', 'flat')
    N.gesture(t + 2.4, t + 3.6, 'facepalm')
    B.shake_head(t + 2.4, t + 3.6)
    S(s, t + 2.2, ['ollie', 'halfbeard', 'captainbear'], 'full')
    G.gesture(t + 4.2, t + 6.0, 'point', at='right', hand='L')
    s.sfx(t + 4.4, 'shipbell', 1.0)
    s.sfx(t + 4.9, 'shipbell', 1.0)
    S(s, t + 4.2, ['giraffe_f'], 'close')
    # ...it really IS land: an island shaped like a TURTLE
    s.shot_rect(t + 7.0, -8.0, 14.0, 14.0, -0.3, 8.0)
    for a in (N, H, B):
        a.face(t + 7.0, 0.0, back=True)
    for a in (N, H, B):
        a.face(t + 11.4, 0.0)
        F(a, t + 11.4, 'wow', 'wide', 'up', '!', 0.8)
    S(s, t + 11.4, ['ollie', 'halfbeard', 'captainbear'], 'full')
    N.gesture(t + 13.0, t + 15.4, 'cheer')
    H.gesture(t + 13.0, t + 15.4, 'cheer')
    B.gesture(t + 13.0, t + 15.4, 'wave_both')
    s.sfx(t + 13.0, 'shiphorn', 1.0)
    s.sfx(t + 13.4, 'cheer', 0.6)
    G.dance(t + 14.0, t + 18.0, 'bounce')
    S(s, t + 15.4, ['giraffe_f'], 'medium')
    # outside: the ship sails up to Coconut Island
    t2 = t + 17.0
    dip(s, t2)
    outside(s, t2, 'day', seed=1815, x0=-18.0, x1=-4.0, dur=6.0,
            extra=lambda loc2: loc2.add('island_turtle', x=8.0, D=34.0, scale=1.4))
    for a in (N, H, P, B, G):
        a.hide(t2, TH)
    s.music(t2, 'shanty', lead='accordion', drums='four', key=4)


# ============================================================================= H: Coconut Island - the party
def part_h(s, N, H, P, B, G, T):
    t = TH
    dip(s, t)
    coconut_island(s, t)
    s.music(t, 'party', lead='accordion', drums='shanty', key=-2, bpm=6)
    s.sfx(t + 0.4, 'surf', 0.5)
    s.sfx(t + 1.0, 'cheer', 0.6)
    s.prop('sail_ship', t, END, 13.0, 20.0, 0.0, var=2, scale=0.8)
    # Grandma Turtle (100 today!) waits at the table, knitting
    place(T, t, -1.6, 8.6)
    T.hold(t, t + 30.0, 'knit_hat', 'R')
    T.gesture(t, t + 6.0, 'wave', hand='L')
    F(T, t, 'grin', 'happy', 'up')
    s.sfx(t + 2.0, 'knit', 0.5)
    S(s, t + 0.2, ['granny'], 'full')
    # the crew comes up the beach with the cake
    for a, st, en, d0 in ((B, (13.6, 8.2), (1.2, 8.2), 0.0), (N, (13.0, 8.6), (2.6, 7.4), 0.2), (H, (14.0, 9.0), (4.6, 8.0), 0.4)):
        place(a, t, *st)
        a.walk(t + 1.6 + d0, t + 6.8 + d0, en, style='walk' if a is not N else 'skip')
    B.gesture(t + 1.6, t + 6.8, 'carry')
    s.on_actor('big_cake', t + 1.6, t + 7.0, B, dh=0.7, dD=-0.2, scale=0.75, var=3)
    place(P, t, 10.0, 8.6, 3.0)
    fly(s, P, t + 1.8, t + 6.0, 3.0, 0.0, (-4.6, 8.2))
    place(G, t, 16.0, 10.0)
    G.walk(t + 2.0, t + 8.0, (7.4, 10.4))
    s.shot_rect(t + 1.6, -4.0, 14.0, 9.0, -0.3, 6.0)
    S(s, t + 5.0, ['captainbear', 'granny'], 'full')
    # last layer + candles
    s.prop('big_cake', t + 7.0, t + 11.0, 0.0, 8.95, 0.9, var=3)
    s.sfx(t + 7.0, 'thump', 0.5)
    B.gesture(t + 9.0, t + 10.8, 'reach', at=(0.0, 8.95, 2.0))
    s.sfx(t + 10.8, 'magic', 0.8)
    s.prop('big_cake', t + 11.0, t + 28.2, 0.0, 8.95, 0.9, var=4)
    T.gesture(t + 11.2, t + 13.0, 'clap')
    F(T, t + 11.2, 'grin', 'happy', 'up', 'heart', 1.4)
    s.shot_rect(t + 10.6, -2.4, 2.4, 8.95, 0.6, 2.6)
    S(s, t + 12.6, ['granny', 'ollie'], 'medium')
    # Halfbeard hides shyly behind a palm... Grandma waves him over
    s.music(t + 15.0, 'bossa', lead='accordion', key=3)
    H.walk(t + 13.0, t + 15.0, (7.4, 9.8))
    F(H, t + 15.0, 'innocent', 'open', 'sad')
    S(s, t + 15.0, ['halfbeard'], 'full')
    T.gesture(t + 16.0, t + 17.6, 'come_here')
    S(s, t + 16.0, ['granny'], 'medium')
    H.walk(t + 18.0, t + 20.6, (-0.4, 8.0))
    F(H, t + 20.6, 'o', 'wide', 'up')
    # she gives him the knitted pink half - his hat is complete!
    T.gesture(t + 21.0, t + 22.2, 'offer')
    s.sfx(t + 21.2, 'knit', 0.7)
    H.sp['knit_t'] = t + 22.4
    s.sfx(t + 22.4, 'sparkle', 1.0)
    s.sfx(t + 22.6, 'tada', 0.8)
    F(H, t + 22.6, 'grin', 'cry', 'up', 'heart', 1.6)
    S(s, t + 21.0, ['granny', 'halfbeard'], 'medium')
    S(s, t + 23.0, ['halfbeard'], 'close', dy=0.2)
    s.crowd_react(t + 24.0, t + 26.0, 'clap')
    s.sfx(t + 24.0, 'cheer', 0.7)
    # Grandma blows the candles: WHOOSH - the wind blows Halfbeard's eye patch... onto Gigi's eye!
    s.music(t + 27.0, 'tension', lead='banjo', drums='tick', key=1)
    T.squash(t + 27.4, 1.15, 0.6)
    F(T, t + 27.4, 'o', 'closed', 'up')
    S(s, t + 27.4, ['granny'], 'close', dy=0.1)
    s.sfx(t + 28.0, 'whoosh', 1.0)
    s.sfx(t + 28.2, 'wind', 0.7)
    s.prop('big_cake', t + 28.2, END, 0.0, 8.95, 0.9, var=5)
    patch(H, t + 28.6, 9)
    s.drop('eye_patch', t + 28.6, t + 29.6, (-0.4, 8.0, 1.0), (7.51, 10.25, 3.27), arc=1.2, scale=1.1)
    s.on_actor('eye_patch', t + 29.6, TEND, G, dh=3.27, dx=0.11, dD=-0.15, scale=1.1)
    s.sfx(t + 29.6, 'pop', 0.8)
    s.shot_rect(t + 28.4, -2.0, 9.0, 9.0, -0.2, 4.4)
    s.shot_rect(t + 29.8, 5.4, 9.4, 10.4, 1.6, 4.0)
    F(G, t + 30.0, 'wow', 'open', 'up', '?', 1.0)
    # PIRATE GIGI! - she does a big ARRR - with a giant voice... and everybody falls over laughing
    G.gesture(t + 31.6, t + 33.0, 'arms_up')
    F(G, t + 31.6, 'grin', 'angry', 'angry')
    s.sfx(t + 31.6, 'roar', 0.7)
    s.shot_rect(t + 31.6, 4.4, 10.4, 10.4, -0.2, 4.2)
    for a in (N, B, H, T, P):
        a.laugh(t + 33.0, t + 36.0)
    s.sfx(t + 33.0, 'laugh', 1.0)
    s.crowd_react(t + 33.0, t + 36.0, 'laugh')
    s.shot_rect(t + 33.0, -6.0, 9.0, 9.0, -0.3, 4.6)
    # cake for everybody
    s.music(t + 36.0, 'carnival', lead='accordion', drums='bossa', key=-4)
    for a in (N, B, H, T, P):
        a.hold(t + 36.4, t + 42.0, 'cake', 'R')
        a.gesture(t + 37.0, t + 41.6, 'eat')
        F(a, t + 37.0, 'chew', 'happy', 'up')
    for k in range(4):
        s.sfx(t + 37.2 + k * 1.1, 'chomp', 0.5)
    S(s, t + 36.4, ['ollie', 'halfbeard'], 'medium')
    S(s, t + 39.2, ['granny', 'captainbear'], 'medium')
    # DANCE PARTY on the beach
    s.music(t + 42.0, 'party', lead='banjo', drums='shanty', key=5, bpm=10)
    N.dance(t + 42.4, t + 72.0, 'bounce')
    H.dance(t + 42.4, t + 72.0, 'twist')
    B.dance(t + 42.4, t + 72.0, 'arms')
    T.dance(t + 42.4, t + 72.0, 'hop')
    P.dance(t + 42.4, t + 72.0, 'robot')
    G.dance(t + 42.4, t + 72.0, 'bounce')
    s.shot_rect(t + 42.4, -8.0, 9.0, 9.0, -0.3, 5.0)
    S(s, t + 45.6, ['ollie', 'halfbeard'], 'medium')
    s.subscribe(t + 48.0, 'ollie')
    S(s, t + 49.0, ['granny', 'captainbear'], 'full')
    S(s, t + 53.0, ['giraffe_f'], 'medium')
    S(s, t + 56.4, ['halfbeard'], 'close', dy=0.2)
    arrr(s, H, t + 57.0)
    S(s, t + 59.0, ['ollie', 'halfbeard', 'postie'], 'full')
    s.sfx(t + 60.0, 'shiphorn', 0.7)
    S(s, t + 63.0, ['ollie'], 'medium')
    s.shot_rect(t + 66.0, -6.0, 9.0, 9.0, -0.3, 4.8)
    # everybody waves goodbye
    for a in (N, H, B, T, P, G):
        a.gesture(t + 72.4, TEND, 'wave', hand='R')
        F(a, t + 72.4, 'grin', 'happy', 'up')
    s.shot_rect(t + 72.4, -5.0, 9.0, 9.0, -0.3, 4.6)
    s.sfx(t + 74.0, 'arrr', 0.7)
    s.end_card(TEND, TEND + 6.0, 'The End', 'Give everyone a chance to be part of the crew!')
    s.subscribe_full(TEND + 6.0, 'ollie')
    s.fade(END - 0.4, 0.4, 'out')


# ============================================================================= build
def build():
    s = Story('The Cake Ship', duration=END, seed=1818, bpm=112)
    s.lighting = True
    N = s.add('ollie', x=2.6, D=7.0)
    H = s.add('halfbeard', x=-4.5, D=8.95)
    P = s.add('postie', x=16.0, D=9.0)
    B = s.add('captainbear', x=-10.0, D=7.8)
    G = s.add('giraffe_f', x=MX, D=10.05)
    T = s.add('granny', x=-1.6, D=8.6)
    T.hide(0.0, TH)
    # Gigi only in the crow's nest scenes (and on the island)
    G.hide(TFL, TB)
    G.hide(TB2, TD)
    G.hide(TD2, TF + 4.0)
    G.hide(TG + 17.0, TH)
    # crowd on the island
    for (sp, x, D) in (('deer', -7.4, 8.4), ('fox', 6.0, 7.6), ('zebra', -9.6, 10.0), ('panda', 9.6, 8.6), ('hippo', -5.0, 10.6),
                       ('elephant', 10.6, 11.6)):
        g = s.extra(sp, x, D, style='clap', react=True)
        g.hide(0.0, TH)
        g.hide(TH + 42.0, 1e9)
        g2 = s.extra(sp, x, D, style='dance', react=True)
        g2.hide(0.0, TH + 42.0)
    part_a(s, N, H, P, B, G)
    part_flash(s, N, H, P, B, G)
    part_a2(s, N, H, P, B, G)
    part_b(s, N, H, P, B, G)
    part_b2(s, N, H, P, B, G)
    part_c(s, N, H, P, B, G)
    part_d(s, N, H, P, B, G)
    part_d2(s, N, H, P, B, G)
    part_e(s, N, H, P, B, G)
    part_f(s, N, H, P, B, G)
    part_g(s, N, H, P, B, G)
    part_h(s, N, H, P, B, G, T)
    s.thumbnail(TA + 16.2, 'SAVE THE CAKE!', 'Jungle Tales', rect=(-5.8, 2.0, 8.8, 0.0, 2.4),
                faces={'halfbeard': dict(mouth='grin', eyes='wide', brows='sly')})
    return s
