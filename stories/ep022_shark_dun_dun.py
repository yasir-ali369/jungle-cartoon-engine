"""EP022 - The Shark Who Hummed Dun-Dun  (~8:34)   REEF KIT (all under the sea)

Cast (all NEW, none from the last 2 episodes): Finn the Clownfish (main - choreographer of the Shoal Show), Bruno the Shark
(main - big, blue, scary-looking, very gentle; hums 'dun-dun' when he is happy), Sally the Seahorse (announcer, glasses),
Stella the Starfish (sticks to everything), Big Blue the whale (the stage), the lanternfish (the show lights), town fish.

Running gag / signature sound: the scary DUN-DUN theme plays and every fish flees... it is only Bruno humming happily.
Payoff: in the finale the shoal makes a GIANT SHARK shape - and Bruno is so scared he hides behind tiny Finn.

OPENING (never used before): CORAL TOWN under the sea - spiral shell houses, bubble street lamps, a shoal making shapes.
0:00 Finn conducts the shoal into a STAR - DUN-DUN - the fish flee - it's Bruno, humming and waving. Everyone hides.
     Flash: the lagoon at night, a heart of fish. Sally pins the poster: SHOAL SHOW TONIGHT (goal picture). Bruno wants in.
     Bruno tries to look small, Stella sticks on his nose, Finn gives him ONE try. On the way his hum empties the street.
SEAGRASS MEADOW: heart -> squashed heart around Bruno; star -> his tail swipe scatters it; wave -> a yawn, the fish swim
     into his mouth and out behind him. Stella's map: a COSTUME CHEST in the old shipwreck - make Bruno look friendly!
     Ride on Bruno's head; a bubble stream tickles him, Finn falls into the grass.
SUNKEN SHIP (inside): Bruno stuck in the doorway - pull - POP. The chest = an old boot (boot hat). Flower + sunglasses
     costume... he smiles, the fish flee anyway. Bruno hums sadly - the echo booms DUN-DUN - he jumps into tiny Finn's arms.
     They laugh together, dance the Shark Shuffle; this time he breathes in and slides out sideways.
SAND FLATS: Bruno sits on a 'sand bump' = a stingray that lifts off - rodeo ride - crash into a dune. Rays line-dance.
     Mid SUBSCRIBE. Town fish arrive for the rehearsal, scream SHARK and swim away; Sally sadly sends Bruno off.
SURFACE AT SUNSET (sea + snowy mountains): a lonely fin crosses the water (dun-dun)... it's sad Bruno. Finn pops up and
     says sorry. Sally: the show lights (lanternfish) are lost in the DARK TRENCH. Bruno: I'll go! - dive.
DARK TRENCH (night): glowing eyes - the lanternfish are scared of Bruno and switch off. He hums dun-dun as a soft lullaby:
     the lights come back one by one and follow him; he squeezes through a narrow gap; a comet of lights rises.
MOONLIGHT LAGOON (night, on Big Blue's back): no lights... a glow arrives - Bruno with the lanternfish. The show: star,
     circle, a big HEART around Bruno. Short dance (<= 30 s) + SUBSCRIBE. Finale: the giant SHARK shape + DUN-DUN -
     Bruno hides behind Finn. Everybody laughs. The End.
Moral: Don't judge a friend by how they look!
"""
import math
from engine import *
from engine.canvas import lerp, clamp, shade
from engine.reefworld import WHALE_TOP

TA = 0.0            # Coral Town (hook)
TFL = 15.6          # flash: the lagoon at night
TA2 = 19.0          # back in Coral Town
TB = 62.0           # seagrass meadow
TC = 140.0          # inside the sunken ship
TD = 220.0          # sand flats with stingrays
TE = 276.0          # the surface at sunset (sea + mountains)
TF = 318.0          # the dark trench
TG = 390.0          # Moonlight Lagoon - the show
TEND = 505.0
END = TEND + 6.0 + 3.0

ST = WHALE_TOP      # stage height on Big Blue's back
SD = 11.45          # stage depth
WD = 11.5           # whale depth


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


def ride(a, t0, t1, carrier, dx=0.0, dD=-0.08, h=1.0, sit=True):
    a.attach.append((t0, t1, carrier, dx, dD, h, True))
    if sit:
        a.sit(t0, t1)
    a.no_shadow(t0, t1)


def hop_off(a, t, carrier, dx=0.0, dD=-0.08, h=1.0):
    x, D, hh = carrier.world_pos(t)
    a.teleport(t, x + dx, D + dD)
    a.rise(t, t + 0.01, hh + h, hh + h)


def swim(a, t0, t1, *pts, h0=None, h1=None):
    """swimming above the sea floor: no steps, floating pose, optional height ramp"""
    a.slide(t0, t1, *pts)
    a.mode(t0, t1, 'float')
    a.no_shadow(t0, t1)
    if h0 is not None:
        a.rise(t0, t1, h0, h1)


def dundun(s, t, scary=True):
    s.sfx(t, 'dundun' if scary else 'dunhum', 1.0)


def hum(s, B, t, d=2.6):
    """Bruno hums his dun-dun happily (notes above his head)"""
    s.sfx(t, 'dunhum', 1.0)
    F(B, t, 'smile', 'open', 'up', 'notes', d)


def bling(s, t):
    s.sfx(t, 'bling', 0.8)


def flee_extras(s, fish, t, dirs, until):
    for i, a in enumerate(fish):
        x, D, _ = a.world_pos(t)
        a.sprint(t + 0.1 * i, t + 1.6 + 0.1 * i, (x + dirs[i % len(dirs)] * 14.0, D))
        a.hide(t + 1.6 + 0.1 * i, until)


def music(s, t, mood, **kw):
    s.music(t, mood, **kw)


# ============================================================================= locations
def coral_town(s, t0, seed=2201, shoal=None):
    loc = s.location(t0, name='coral town shell houses', sky='day', ground='seabed', seed=seed, far_trees=False, fireflies=False)
    loc.add('shell_house', x=-8.6, D=12.6, col=(250, 200, 170))
    loc.add('shell_house', x=-3.4, D=14.2, col=(240, 180, 220), scale=0.9)
    loc.add('shell_house', x=8.4, D=12.8, col=(200, 220, 250), flip=-1)
    loc.add('shell_house', x=14.6, D=14.6, col=(250, 230, 160), scale=0.85)
    loc.add('bubble_lamp', x=-5.2, D=10.4)
    loc.add('bubble_lamp', x=4.0, D=10.6)
    loc.add('shoal_poster', x=6.0, D=9.8)
    loc.add('reef_coral', x=-12.0, D=10.6, form=0, col=(250, 120, 140), scale=1.1)
    loc.add('reef_coral', x=11.4, D=10.4, form=2, col=(170, 120, 240))
    loc.add('bubble_stream', x=1.6, D=13.0)
    if shoal:
        loc.add('shoal', x=0, D=10.6, n=40, keys=shoal, size=0.85)
    return loc


def flash_lagoon(s, t0, seed=2202):
    loc = s.location(t0, name='flash lagoon', sky='night', ground='seabed', seed=seed, far_trees=False, fireflies=False)
    loc.add('whale_stage', x=0.0, D=WD, lights=True)
    loc.add('shoal', x=0, D=11.0, n=48, keys=[(t0, 'heart', 0.0, 11.0, ST + 1.8, 3.0)], size=0.72)
    loc.add('lanternfish', keys=[(t0, -1.5, 10.6, ST + 3.8)], n=8, spread=1.8)
    return loc


def meadow(s, t0, seed=2203, shoal=None):
    loc = s.location(t0, name='seagrass meadow', sky='day', ground='seabed', seed=seed, far_trees=False, fireflies=False)
    loc.add('seagrass', x0=-16.0, x1=16.0, D=12.6, rows=2, h=1.8, shake=[(TB + 38.0, TB + 44.0, -4.0, 2.0)])
    loc.add('seagrass', x0=-14.0, x1=-6.0, D=9.6, rows=1, h=1.2, shake=[(TB + 70.0, TB + 74.0, -14.0, -6.0)])
    loc.add('reef_coral', x=-8.6, D=11.2, form=1, col=(250, 150, 110))
    loc.add('reef_coral', x=8.2, D=11.0, form=0, col=(120, 210, 200), scale=1.2)
    loc.add('reef_coral', x=12.6, D=12.0, form=2, col=(250, 110, 170))
    loc.add('bubble_stream', x=-6.0, D=10.2, h=4.0)
    loc.add('jellyfish', x=6.0, D=16.0, h=5.0, n=3)
    loc.add('sand_mound', x=3.0, D=14.0, w=4.0, h=0.8)
    if shoal:
        loc.add('shoal', x=0, D=10.4, n=40, keys=shoal, size=0.85)
    return loc


DOOR_X, DOOR_D = 1.6, 9.8


def wreck(s, t0, seed=2204, shoal=None):
    loc = s.location(t0, name='inside the sunken pirate ship', sky='day', ground='seabed', seed=seed, far_trees=False,
                     fireflies=False)
    loc.add('wreck_hull', D=14.6, flag_x=7.0)
    loc.add('wreck_door', x=DOOR_X, D=DOOR_D, w=1.25, h=2.3)
    loc.add('bubble_stream', x=-7.0, D=13.0, h=5.0)
    if shoal:
        loc.add('shoal', x=0, D=11.0, n=34, keys=shoal, size=1.05)
    return loc


RAY = (-1.2, 9.2)


def sand_flats(s, t0, seed=2205, ray_keys=None, shoal=None):
    loc = s.location(t0, name='sand flats with stingrays', sky='day', ground='seabed', seed=seed, far_trees=False,
                     fireflies=False)
    loc.add('sand_mound', x=-9.0, D=12.0, w=3.6, h=0.9)
    loc.add('sand_mound', x=6.4, D=10.2, w=2.2, h=0.6)
    loc.add('sand_mound', x=12.0, D=13.0, w=4.4, h=1.1)
    loc.add('stingray', x=RAY[0], D=RAY[1], keys=ray_keys, scale=1.3)
    for (x, D, col, ks) in ((-6.0, 11.0, (150, 140, 170), [(0, -6.0, 0.0, 0), (TD + 34.0, -6.0, 0.0, 0), (TD + 35.0, -6.0, 1.2, 1),
                                                             (TD + 41.0, -2.0, 1.6, 1), (TD + 46.0, -6.0, 1.0, 1), (TD + 47.0, -6.0, 0.0, 0)]),
                            (4.6, 11.4, (170, 150, 130), [(0, 4.6, 0.0, 0), (TD + 34.6, 4.6, 0.0, 0), (TD + 35.6, 4.6, 1.4, 1),
                                                          (TD + 41.0, 1.0, 1.9, 1), (TD + 46.0, 4.6, 1.2, 1), (TD + 47.0, 4.6, 0.0, 0)])):
        loc.add('stingray', x=x, D=D, keys=ks, col=col, scale=1.1)
    loc.add('reef_coral', x=-13.0, D=11.0, form=0, col=(255, 170, 70))
    loc.add('reef_coral', x=10.0, D=11.6, form=1, col=(220, 140, 220))
    if shoal:
        loc.add('shoal', x=0, D=10.6, n=40, keys=shoal, size=1.1)
    return loc


def surface(s, t0, seed=2206):
    loc = s.location(t0, name='sea surface at sunset', sky='sunset', ground='sand', seed=seed, far_trees=False, mountains='snow',
                     fireflies=False)
    loc.add('river', D0=4.0, D1=80.0, flow=0.7)
    loc.add('gulls', x=2.0, D=30.0, n=4)
    loc.add('rock', x=-11.0, D=14.0, scale=1.6, moss=False)
    return loc


def trench(s, t0, seed=2207, lights=None):
    loc = s.location(t0, name='the dark trench', sky='night', ground='seabed', seed=seed, far_trees=False, fireflies=False)
    loc.add('trench_wall', x=-4.6, D=11.0, side=-1, h=10.0)
    loc.add('trench_wall', x=4.8, D=11.4, side=1, h=10.0, col=(30, 36, 60))
    loc.add('trench_wall', x=-1.4, D=16.0, side=-1, h=7.0, col=(26, 30, 52))
    loc.add('bubble_stream', x=0.6, D=13.0, h=6.0)
    if lights:
        loc.add('lanternfish', keys=lights, n=10, spread=1.4, hide=[(0.0, TF + 8.4), (TF + 11.6, TF + 20.4)])
    return loc


def lagoon(s, t0, seed=2208, shoal=None, lights=None):
    loc = s.location(t0, name='moonlight lagoon show', sky='night', ground='seabed', seed=seed, far_trees=False, fireflies=False)
    loc.add('whale_stage', x=0.0, D=WD, lights=True, wink=[(TG + 13.0, TG + 14.0), (TG + 103.0, TG + 104.0)])
    loc.add('bubble_lamp', x=-7.0, D=10.4)
    loc.add('bubble_lamp', x=7.4, D=10.4)
    loc.add('reef_coral', x=-11.0, D=11.6, form=2, col=(250, 110, 170))
    loc.add('reef_coral', x=11.0, D=11.4, form=0, col=(120, 210, 200))
    loc.add('jellyfish', x=-3.0, D=15.0, h=6.0, n=4)
    if shoal:
        loc.add('shoal', x=0, D=11.2, n=60, keys=shoal, size=0.68)
    if lights:
        loc.add('lanternfish', keys=lights, n=10, spread=1.6)
    return loc


# ============================================================================= A: Coral Town (hook)
def part_a(s, Fi, B, Sa, St, town):
    t = TA
    shoal = [(t, 'swarm', -1.0, 10.6, 3.3, 2.4), (t + 1.4, 'star', -1.0, 10.6, 3.4, 2.6), (t + 6.0, 'flee', -1.0, 10.6, 3.0, 1.0)]
    coral_town(s, t, shoal=shoal)
    music(s, t, 'reefjazz')
    s.title_card(t + 0.4, t + 4.0, 'Jungle Tales', 'The Shark Who Hummed Dun-Dun')
    # shot 1: WHERE + WHO - Finn conducts the shoal into a STAR
    place(Fi, t, -1.0, 8.6)
    Fi.face(t, 0.0, back=False)
    Fi.gesture(t, t + 2.6, 'wave_both')
    F(Fi, t, 'grin', 'wide', 'up')
    R(s, t, -6.0, 4.0, 9.6, -0.4, 5.0)
    bling(s, t + 2.4)
    Fi.gesture(t + 2.8, t + 4.6, 'cheer')
    F(Fi, t + 2.8, 'grin', 'open', 'up', 'sparkle', 1.2)
    S(s, t + 3.0, ['finn'], 'full', dy=-0.3)
    # DUN-DUN... the music stops, the fish freeze... and FLEE
    music(s, t + 5.2, 'none')
    dundun(s, t + 5.4)
    F(Fi, t + 5.6, 'wow', 'wide', 'up', '!', 1.0)
    Fi.mode(t + 5.6, t + 8.0, 'tremble')
    S(s, t + 5.6, ['finn'], 'close', dy=0.1)
    R(s, t + 6.2, -7.0, 5.0, 10.2, -0.3, 5.4)
    for a in town:
        a.look_at(t + 5.6, t + 8.0, (10.0, 9.0, 1.5))
    s.crowd_react(t + 5.8, t + 8.0, 'gasp', (10.0, 9.0, 1.5))
    # ...it's BRUNO walking in, humming dun-dun, waving hi
    music(s, t + 8.2, 'silly', lead='mutetpt', drums='swing', key=2)
    place(B, t, 13.0, 8.9)
    B.walk(t + 8.0, t + 10.6, (5.0, 8.9))
    B.face(t + 10.6, -0.3)
    hum(s, B, t + 8.4, 2.4)
    R(s, t + 8.2, 2.0, 12.0, 9.4, -0.4, 4.0, move=1.6)
    B.gesture(t + 10.8, t + 12.2, 'wave')
    F(B, t + 10.8, 'grin', 'wide', 'up')
    S(s, t + 10.8, ['bruno'], 'medium')
    # Finn screams and dives into a shell house; the town fish run inside
    F(Fi, t + 12.0, 'wow', 'wide', 'up', '!', 0.8)
    Fi.sprint(t + 12.4, t + 13.8, (-3.4, 13.0))
    Fi.hide(t + 13.8, TA2 + 4.0)
    flee_extras(s, town, t + 12.2, [-1, -1, 1, 1], TA2 + 8.0)
    s.sfx(t + 12.3, 'whoosh', 0.8)
    R(s, t + 12.2, -6.0, 6.0, 10.4, -0.4, 4.0)
    F(B, t + 14.0, 'frown', 'open', 'sad', '?', 1.2)
    B.gesture(t + 14.0, t + 15.4, 'shrug')
    S(s, t + 14.0, ['bruno'], 'close', dy=0.05)
    dip(s, TFL)


def part_flash(s, B):
    t = TFL
    flash_lagoon(s, t)
    music(s, t, 'dreamy', lead='glass', drums='swing', key=1)
    place(B, t, 0.0, SD, ST)
    B.no_shadow(t, TA2)
    B.gesture(t, TA2, 'arms_up')
    F(B, t, 'grin', 'heart', 'up')
    R(s, t, -4.6, 4.6, SD, ST - 0.3, ST + 4.4)
    dip(s, TA2)


def part_a2(s, Fi, B, Sa, St, town):
    t = TA2
    shoal = [(t, 'flee', -1.0, 10.6, 3.0, 1.0), (t + 4.6, 'swarm', 1.0, 10.6, 3.6, 2.2), (t + 9.0, 'swarm', -2.0, 10.6, 3.4, 2.0),
             (t + 9.6, 'flee', -2.0, 10.6, 3.0, 1.0), (t + 26.0, 'swarm', 9.0, 10.6, 3.4, 2.0), (t + 31.0, 'line', 12.0, 10.6, 3.0, 3.0)]
    coral_town(s, t, seed=2209, shoal=shoal)
    music(s, t, 'reefjazz', lead='vibes', key=3)
    place(B, t, 3.8, 8.9)
    B.face(t, 0.4)
    # Sally floats in and pins the poster: SHOAL SHOW - TONIGHT (the goal picture)
    place(Sa, t, 12.0, 9.2)
    swim(Sa, t, t + 2.0, (7.4, 9.4))
    Sa.hold(t, t + 4.4, 'show_flyer', 'R')
    Sa.gesture(t + 2.2, t + 4.0, 'point', at=(6.0, 9.8, 1.8))
    F(Sa, t + 2.2, 'smile', 'open', 'up')
    s.sfx(t + 2.2, 'ding', 0.9)
    R(s, t + 1.0, 3.6, 9.6, 9.6, -0.3, 3.4)
    R(s, t + 2.8, 4.8, 7.2, 9.8, 0.9, 2.7)
    # Finn peeks out of the shell house, sees the poster - he needs his shoal!
    place(Fi, t + 4.0, -3.4, 13.0)
    Fi.walk(t + 4.0, t + 5.6, (-3.0, 10.4))
    F(Fi, t + 4.4, 'wow', 'heart', 'up', 'sparkle', 1.2)
    Fi.gesture(t + 4.6, t + 6.0, 'come_here')
    S(s, t + 4.6, ['finn'], 'full')
    s.sfx(t + 4.8, 'whoosh', 0.6)
    bling(s, t + 5.6)
    # Bruno sees the poster too: heart eyes, points at himself - ME TOO! (the fish flee again)
    B.look_at(t + 6.4, t + 8.4, (6.0, 9.8, 1.8))
    F(B, t + 6.6, 'grin', 'heart', 'up', 'heart', 1.4)
    B.gesture(t + 8.0, t + 9.4, 'point', at='bruno')
    B.jump(t + 8.4, 0.5, 0.5)
    S(s, t + 6.6, ['bruno'], 'medium')
    s.sfx(t + 9.0, 'thump', 0.7)
    s.shake(t + 9.0, 0.6, 0.25)
    R(s, t + 9.0, -6.0, 6.0, 10.2, -0.4, 4.6)
    # Finn stops him: too BIG! the fish come back slowly
    Fi.walk(t + 10.2, t + 11.6, (1.6, 8.7))
    Fi.face(t + 11.6, 0.6)
    Fi.gesture(t + 11.8, t + 13.0, 'stop')
    F(Fi, t + 11.8, 'frown', 'open', 'angry')
    Fi.gesture(t + 13.2, t + 14.6, 'point', at='up')
    S(s, t + 11.6, ['finn', 'bruno'], 'full')
    # Bruno makes himself SMALL: squashes down, tiptoes, sucks in his tummy
    B.squash(t + 15.0, 0.72, 2.6)
    B.tiptoe(t + 15.0, t + 17.6, (2.8, 8.9))
    F(B, t + 15.0, 'innocent', 'open', 'up', 'sweat', 1.6)
    S(s, t + 15.0, ['bruno'], 'full')
    Fi.gesture(t + 17.8, t + 19.0, 'facepalm')
    F(Fi, t + 17.8, 'flat', 'open', 'flat')
    # Stella pops out from behind the poster and STICKS to Bruno's nose
    music(s, t + 19.2, 'carnival', lead='mutetpt', drums='swing', key=-1)
    place(St, t + 19.2, 6.6, 9.4)
    St.jump(t + 19.4, 0.5, 0.4)
    F(St, t + 19.4, 'grin', 'wide', 'up')
    St.leap(t + 20.0, t + 20.8, (2.8, 8.75), 1.4)
    ride(St, t + 20.8, t + 25.0, B, dx=0.0, dD=-0.2, h=1.35, sit=False)
    s.sfx(t + 20.8, 'splat', 0.8)
    F(B, t + 21.0, 'wavy', 'dizzy', 'up')
    S(s, t + 20.4, ['bruno'], 'close', dy=0.1)
    B.shake_head(t + 22.6, t + 24.6)
    s.sfx(t + 22.8, 'boing', 0.6)
    hop_off(St, t + 25.0, B, dD=-0.2, h=1.35)
    St.leap(t + 25.0, t + 25.9, (1.6, 8.55), 1.0)
    St.rise(t + 25.0, t + 25.9, 1.35, 0.0)
    ride(St, t + 25.9, t + 30.0, Fi, dx=0.0, dD=-0.06, h=0.95, sit=False)
    s.sfx(t + 25.9, 'splat', 0.6)
    F(Fi, t + 26.0, 'o', 'wide', 'up')
    F(St, t + 26.0, 'laugh', 'happy', 'up')
    R(s, t + 25.0, -0.6, 4.4, 9.0, -0.3, 3.0)
    B.laugh(t + 26.4, t + 27.8)
    hop_off(St, t + 30.0, Fi, h=0.95)
    St.rise(t + 30.0, t + 30.4, 0.95, 0.0)
    St.walk(t + 30.4, t + 31.4, (0.4, 8.4))
    # Finn sighs... OK, ONE try! Bruno hugs him (squish)
    music(s, t + 30.6, 'funky', lead='mutetpt', drums='swing', bass='walking', key=-2)
    F(Fi, t + 30.4, 'flat', 'open', 'up')
    Fi.gesture(t + 31.0, t + 32.4, 'thumbs_up')
    F(Fi, t + 31.6, 'smirk', 'open', 'up')
    S(s, t + 30.6, ['finn'], 'medium')
    B.walk(t + 32.4, t + 33.2, (2.1, 8.95))
    B.gesture(t + 33.2, t + 35.0, 'hug')
    Fi.squash(t + 33.4, 0.7, 1.4)
    s.sfx(t + 33.4, 'squelch', 0.7)
    F(B, t + 33.2, 'grin', 'heart', 'up', 'heart', 1.4)
    F(Fi, t + 33.4, 'wow', 'wide', 'up', 'sweat', 1.2)
    S(s, t + 33.2, ['bruno', 'finn'], 'medium')
    # off to practise in the meadow - Bruno hums on the way: the whole street empties (and the fish flee too)
    Fi.gesture(t + 35.4, t + 36.6, 'point', at='right')
    Fi.walk(t + 36.6, TB - 0.6, (18.0, 8.8))
    B.skip(t + 37.0, t + 41.0, (11.0, 9.0))
    St.walk(t + 37.0, TB - 0.6, (16.0, 8.4))
    swim(Sa, t + 37.0, TB - 0.6, (18.0, 9.4))
    hum(s, B, t + 38.0)
    for i, a in enumerate(town[:2]):
        place(a, t + 37.8, 9.0 + i * 2.0, 9.6)
    flee_extras(s, town[:2], t + 39.0, [1, 1], TB)
    s.crowd_react(t + 38.6, t + 39.4, 'gasp', 'bruno')
    R(s, t + 37.4, 4.0, 16.0, 10.0, -0.4, 4.4, move=2.0)
    F(Fi, t + 40.4, 'flat', 'open', 'sad', 'sweat', 1.2)
    B.walk(t + 41.2, TB - 0.6, (20.0, 9.0))
    S(s, t + 41.2, ['bruno'], 'full', move=1.4)
    dip(s, TB)


# ============================================================================= B: seagrass meadow
def part_b(s, Fi, B, Sa, St):
    t = TB
    shoal = [(t, 'swarm', 0.0, 10.4, 3.4, 2.2), (t + 2.0, 'circle', 0.0, 10.4, 3.4, 1.6),
             (t + 7.6, 'heart', 0.0, 10.4, 2.6, 2.4), (t + 9.6, 'heart', 0.0, 10.4, 1.6, 4.2, 1.1),
             (t + 15.0, 'star', 0.0, 10.4, 3.4, 2.6), (t + 19.0, 'flee', 0.0, 10.4, 3.0, 1.0),
             (t + 24.0, 'line', 0.0, 10.4, 2.2, 3.4), (t + 28.4, 'point', 1.0, 10.4, 1.95, 0.1),
             (t + 30.2, 'swarm', -3.6, 10.4, 2.2, 1.0), (t + 33.0, 'swarm', -2.0, 10.4, 3.6, 2.4),
             (t + 54.0, 'swarm', 4.0, 10.4, 4.0, 2.0), (t + 60.0, 'line', 14.0, 10.4, 3.6, 3.0)]
    meadow(s, t, shoal=shoal)
    music(s, t, 'reefjazz', lead='xylo', key=5)
    place(Fi, t, -2.4, 8.6)
    place(B, t, 3.4, 8.9)
    place(St, t, -4.0, 8.4)
    place(Sa, t, 5.6, 9.2)
    Sa.face(t, -0.4)
    St.face(t, 0.4)
    Fi.face(t, 0.4)
    # Finn conducts a circle... "now YOU!" - Bruno steps into the middle
    Fi.gesture(t + 0.6, t + 3.0, 'wave_both')
    F(Fi, t + 0.6, 'grin', 'open', 'up')
    bling(s, t + 2.8)
    R(s, t, -5.6, 5.6, 9.8, -0.4, 5.6)
    Fi.gesture(t + 4.0, t + 5.4, 'come_here')
    B.walk(t + 4.4, t + 7.0, (0.0, 9.0))
    F(B, t + 4.4, 'grin', 'wide', 'up')
    S(s, t + 4.6, ['bruno'], 'full')
    # heart around Bruno... he is too tall - it becomes a squashed, stretched heart
    bling(s, t + 8.6)
    R(s, t + 7.8, -4.0, 4.0, 9.8, -0.4, 4.8)
    s.sfx(t + 10.0, 'stretch', 0.8)
    F(B, t + 10.6, 'innocent', 'open', 'up', 'sweat', 1.2)
    F(Fi, t + 11.0, 'flat', 'open', 'flat')
    Fi.gesture(t + 11.2, t + 12.4, 'scratch')
    S(s, t + 11.0, ['finn'], 'medium')
    R(s, t + 12.6, -4.6, 4.6, 9.8, -0.4, 4.8)
    # STAR: Bruno lifts his arms like a star point... turns to look - his tail SWIPES the star apart
    music(s, t + 14.6, 'chase', lead='mutetpt', drums='swing', key=1)
    bling(s, t + 16.0)
    B.gesture(t + 15.2, t + 18.0, 'arms_up')
    F(B, t + 15.4, 'grin', 'happy', 'up')
    R(s, t + 15.0, -5.0, 5.0, 9.8, -0.4, 5.6)
    B.spin(t + 18.4, t + 19.4, 1)
    s.sfx(t + 18.8, 'whoosh', 1.0)
    s.sfx(t + 19.1, 'bonk', 0.7)
    s.shake(t + 19.0, 0.8, 0.3)
    F(B, t + 19.6, 'wow', 'wide', 'up', '!', 1.0)
    F(Fi, t + 19.4, 'wow', 'wide', 'up')
    Fi.fall(t + 19.6, 1.6)
    R(s, t + 19.2, -6.0, 6.0, 9.8, -0.4, 5.0)
    B.gesture(t + 21.4, t + 22.8, 'cover_mouth')
    F(B, t + 21.4, 'innocent', 'open', 'sad')
    S(s, t + 21.4, ['bruno'], 'medium')
    # WAVE: a long line of fish... Bruno YAWNS - the line swims into his mouth... and out behind him
    bling(s, t + 25.0)
    R(s, t + 24.0, -4.4, 4.4, 9.8, -0.4, 4.0)
    F(B, t + 26.6, 'o', 'closed', 'up')
    s.sfx(t + 26.8, 'inhale', 0.8)
    B.squash(t + 27.0, 1.08, 1.2)
    S(s, t + 27.0, ['bruno'], 'close', dy=0.05)
    F(B, t + 28.4, 'wow', 'wide', 'up', '!', 1.2)
    s.sfx(t + 28.6, 'whoosh_down', 0.8)
    s.sfx(t + 29.0, 'gulp', 0.8)
    R(s, t + 29.6, -6.0, 4.0, 9.8, -0.4, 4.4)
    s.sfx(t + 30.2, 'pop', 0.9)
    F(B, t + 30.6, 'innocent', 'open', 'up')
    B.look_at(t + 30.4, t + 32.0, (-3.6, 10.4, 2.2))
    F(Fi, t + 31.0, 'wavy', 'dizzy', 'up')
    Fi.fall(t + 31.0, 1.8)
    s.sfx(t + 31.2, 'thump', 0.6)
    St.laugh(t + 31.4, t + 33.0)
    F(St, t + 31.4, 'laugh', 'happy', 'up')
    s.sfx(t + 31.6, 'giggle', 0.6)
    # Bruno practises alone in the sea grass (robot moves) - the grass shakes, the fish giggle
    music(s, t + 34.6, 'bossa', lead='mutetpt', bass='walking', key=-3)
    B.walk(t + 34.6, t + 37.4, (-1.0, 12.4))
    B.dance(t + 38.0, t + 44.0, 'robot')
    F(B, t + 38.0, 'grin', 'open', 'up')
    s.sfx(t + 38.2, 'rustle', 0.8)
    s.sfx(t + 41.0, 'rustle', 0.8)
    R(s, t + 37.6, -5.0, 3.6, 12.0, -0.4, 4.4)
    for k in range(3):
        s.sfx(t + 39.0 + k * 1.4, 'giggle', 0.4)
    Sa.gesture(t + 40.0, t + 41.4, 'cover_mouth')
    F(Sa, t + 40.0, 'laugh', 'happy', 'up')
    S(s, t + 41.6, ['sally'], 'full')
    # Stella has an idea: a map! "COSTUME CHEST" in the old shipwreck - make Bruno look friendly
    St.walk(t + 44.4, t + 46.0, (-1.4, 8.4))
    St.hold(t + 46.0, t + 52.0, 'map', 'R')
    St.gesture(t + 46.0, t + 52.0, 'hold_up')
    F(St, t + 46.0, 'grin', 'wide', 'up', 'idea', 1.2)
    s.sfx(t + 46.2, 'ding', 0.9)
    S(s, t + 46.0, ['stella'], 'close', dy=-0.15)
    Fi.walk(t + 46.4, t + 47.6, (-2.4, 8.6))
    F(Fi, t + 48.4, 'grin', 'wide', 'up', 'idea', 1.2)
    s.caption(t + 48.6, t + 51.6, 'A costume will make him look friendly!')
    B.walk(t + 47.6, t + 49.6, (1.0, 9.0))
    F(B, t + 50.0, 'grin', 'heart', 'up')
    B.jump(t + 50.4, 0.6, 0.5)
    R(s, t + 48.0, -5.4, 3.4, 9.0, -0.4, 4.0)
    # ride on Bruno's head across the meadow - a bubble stream tickles Bruno - Finn falls into the grass
    music(s, t + 52.4, 'heroic', lead='mutetpt', drums='swing', key=0)
    Fi.leap(t + 52.6, t + 53.6, (1.0, 8.92), 2.6)
    ride(Fi, t + 53.6, t + 63.6, B, dx=0.0, dD=-0.12, h=2.22, sit=True)
    s.sfx(t + 53.6, 'boing', 0.5)
    B.walk(t + 54.0, t + 61.0, (-6.0, 10.0))
    St.walk(t + 54.0, t + 60.0, (-3.0, 8.6))
    swim(Sa, t + 54.0, t + 60.0, (-1.0, 9.4))
    Fi.gesture(t + 54.0, t + 63.6, 'cheer')
    F(Fi, t + 54.0, 'laugh', 'open', 'up')
    S(s, t + 54.2, ['bruno', 'finn'], 'full', move=1.4)
    B.laugh(t + 61.4, t + 63.6)
    F(B, t + 61.4, 'laugh', 'happy', 'up')
    s.sfx(t + 61.6, 'giggle', 0.8)
    B.mode(t + 61.4, t + 63.6, 'laugh')
    R(s, t + 61.0, -10.0, -2.0, 10.0, -0.4, 4.6)
    hop_off(Fi, t + 63.6, B, dD=-0.12, h=2.22)
    Fi.leap(t + 63.6, t + 64.6, (-8.4, 9.7), 0.8)
    Fi.rise(t + 63.6, t + 64.6, 2.22, 0.0)
    s.sfx(t + 64.6, 'rustle', 1.0)
    s.sfx(t + 64.7, 'thump', 0.6)
    Fi.hide(t + 64.8, t + 67.0)
    S(s, t + 64.2, ['bruno'], 'full')
    place(Fi, t + 67.0, -8.4, 9.7)
    Fi.jump(t + 67.0, 0.5, 0.4)
    s.on_actor('seaweed_hat', t + 67.0, TC, Fi, dh=0.98, scale=1.4)
    F(Fi, t + 67.2, 'grin', 'wide', 'up')
    s.sfx(t + 67.0, 'bloop', 0.8)
    R(s, t + 66.8, -11.0, -5.0, 9.6, -0.4, 2.6)
    B.laugh(t + 68.0, t + 69.6)
    Fi.laugh(t + 68.4, t + 70.0)
    s.sfx(t + 68.4, 'laugh', 0.5)
    Fi.walk(t + 70.4, TC - 0.6, (-20.0, 9.0))
    B.walk(t + 70.6, TC - 0.6, (-18.0, 9.2))
    St.walk(t + 70.4, TC - 0.6, (-19.0, 8.6))
    swim(Sa, t + 70.4, TC - 0.6, (-17.0, 9.4))
    S(s, t + 70.6, ['bruno', 'finn'], 'full', move=1.4)
    dip(s, TC)


# ============================================================================= C: inside the sunken ship
def part_c(s, Fi, B, Sa, St):
    t = TC
    shoal = [(t, 'swarm', 4.0, 11.0, 3.6, 1.6), (t + 40.0, 'swarm', -1.0, 11.0, 3.2, 1.8), (t + 44.6, 'flee', -1.0, 11.0, 3.0, 1.0),
             (t + 60.0, 'circle', 0.0, 11.0, 3.4, 1.6)]
    wreck(s, t, shoal=shoal)
    music(s, t, 'sneaky', lead='mutetpt', drums='swing', key=-3)
    # everyone comes through the narrow cabin door: Finn, Stella, Sally... Bruno gets STUCK
    for (a, x, dt) in ((Fi, 0.4, 0.0), (St, -0.6, 0.6), (Sa, -1.8, 1.2)):
        place(a, t, DOOR_X, 11.6)
        a.walk(t + dt, t + dt + 2.4, (DOOR_X, 9.6), (x, 8.6)) if a is not Sa else swim(a, t + dt, t + dt + 2.4, (DOOR_X, 9.6), (x, 8.8))
    R(s, t, -4.0, 6.0, 9.8, -0.4, 4.6)
    place(B, t, DOOR_X, 11.6)
    B.walk(t + 2.4, t + 3.8, (DOOR_X, 10.05))
    B.face(t + 3.8, 0.0)
    s.sfx(t + 3.9, 'thump', 0.9)
    s.sfx(t + 4.2, 'creak', 0.9)
    B.squash(t + 3.9, 0.9, 0.3)
    B.mode(t + 4.2, t + 9.0, 'tremble')
    F(B, t + 4.0, 'wow', 'wide', 'up', 'sweat', 2.0)
    S(s, t + 4.0, ['bruno'], 'medium')
    # Finn pulls... Stella pulls Finn... POP! Bruno flies in and tumbles
    Fi.walk(t + 5.0, t + 6.2, (DOOR_X + 0.2, 9.4))
    Fi.face(t + 6.2, 0.0, back=True)
    Fi.mode(t + 6.4, t + 9.4, 'pull', side=1)
    St.walk(t + 5.6, t + 6.6, (DOOR_X + 0.2, 8.9))
    St.mode(t + 6.8, t + 9.4, 'pull', side=1)
    for k in range(3):
        s.sfx(t + 6.6 + k * 0.8, 'stretch' if k == 0 else 'creak', 0.6)
    R(s, t + 6.2, -1.2, 4.6, 9.6, -0.4, 3.6)
    s.sfx(t + 9.4, 'pop', 1.0)
    Fi.face(t + 9.4, 0.0)
    B.walk(t + 9.4, t + 10.0, (DOOR_X - 0.4, 9.0))
    B.fall(t + 10.0, 1.8)
    s.sfx(t + 10.1, 'thump', 1.0)
    s.shake(t + 10.0, 1.0, 0.3)
    for a in (Fi, St):
        a.fall(t + 9.5, 1.6)
    R(s, t + 9.4, -2.4, 5.6, 9.4, -0.4, 4.0)
    # THE CHEST! drumroll... it's an old BOOT. Bruno wears it as a hat
    music(s, t + 13.0, 'carnival', lead='glass', drums='swing', key=2)
    s.prop('chest', t, t + 19.6, -4.6, 9.2, 0.0, scale=2.4, var=0)
    s.prop('chest', t + 19.6, TD, -4.6, 9.2, 0.0, scale=2.4, var=1)
    for a, x in ((Fi, -1.0), (St, -6.0), (Sa, -7.2)):
        a.walk(t + 12.4, t + 14.4, (x, 8.6)) if a is not Sa else swim(a, t + 12.4, t + 14.4, (x, 8.8))
    B.walk(t + 12.8, t + 15.0, (-2.8, 8.75))
    B.face(t + 15.0, 0.0)
    R(s, t + 13.0, -7.0, 0.6, 8.8, -0.4, 3.6)
    s.sfx(t + 16.0, 'drumroll', 0.8)
    for a in (Fi, St, Sa):
        F(a, t + 16.0, 'o', 'wide', 'up')
    B.gesture(t + 18.6, t + 19.8, 'lift')
    R(s, t + 18.4, -6.2, -3.0, 9.0, -0.3, 1.6)
    s.sfx(t + 19.6, 'creak', 0.7)
    s.sfx(t + 20.4, 'fail', 0.9)
    for a in (Fi, St, B):
        F(a, t + 20.4, 'flat', 'open', 'flat', '?', 1.2)
    S(s, t + 21.0, ['bruno'], 'medium')
    B.hold(t + 22.4, t + 23.2, 'old_boot', 'R')
    B.gesture(t + 22.4, t + 23.2, 'hold_up')
    s.on_actor('old_boot', t + 23.2, t + 34.0, B, dh=2.15, scale=2.0)
    s.sfx(t + 23.3, 'boing', 0.6)
    F(B, t + 23.4, 'grin', 'wide', 'up', 'sparkle', 1.2)
    St.laugh(t + 24.0, t + 25.6)
    Fi.laugh(t + 24.2, t + 25.8)
    s.sfx(t + 24.2, 'giggle', 0.7)
    R(s, t + 23.0, -7.0, 0.2, 8.8, -0.4, 3.6)
    # Finn dresses him up: flower + sunglasses = FRIENDLY shark?
    music(s, t + 26.4, 'funky', lead='vibes', drums='swing', bass='walking', key=1)
    Fi.hold(t + 26.6, t + 28.2, 'flower', 'R')
    Fi.gesture(t + 26.6, t + 28.2, 'offer')
    s.on_actor('flower', t + 28.4, t + 46.0, B, dh=1.75, dx=0.42, scale=1.6)
    s.sfx(t + 28.4, 'pop', 0.6)
    St.hold(t + 29.0, t + 30.4, 'sunglasses', 'R')
    St.gesture(t + 29.0, t + 30.4, 'hold_up')
    s.on_actor('sunglasses_big', t + 30.6, t + 46.0, B, dh=1.62, scale=2.3, dD=-0.2)
    s.sfx(t + 30.6, 'ding', 0.7)
    S(s, t + 28.0, ['bruno'], 'medium')
    B.gesture(t + 32.0, t + 34.0, 'hips')
    F(B, t + 32.0, 'smirk', 'open', 'sly', 'sparkle', 1.2)
    s.sfx(t + 32.2, 'sparkle', 0.7)
    S(s, t + 32.0, ['bruno'], 'close', dy=0.05)
    # test: the shoal swims in... Bruno gives his BEST smile (all teeth) - they flee anyway
    Fi.gesture(t + 38.0, t + 39.6, 'come_here')
    R(s, t + 39.6, -5.0, 3.0, 10.0, -0.4, 4.6)
    F(B, t + 42.6, 'grin', 'wide', 'up')
    B.gesture(t + 42.6, t + 44.2, 'wave')
    S(s, t + 42.6, ['bruno'], 'close', dy=0.05)
    s.sfx(t + 44.6, 'whoosh', 1.0)
    s.sfx(t + 44.8, 'ooh', 0.4)
    R(s, t + 44.6, -6.0, 4.0, 10.0, -0.4, 4.6)
    Fi.gesture(t + 46.0, t + 47.4, 'facepalm')
    F(B, t + 46.0, 'frown', 'cry', 'sad')
    # Bruno sits and hums sadly... the ECHO booms DUN-DUN through the ship - he jumps into tiny Finn's arms
    music(s, t + 47.6, 'tension', lead='glass', drums='swing', key=-2)
    B.sit(t + 47.6, t + 52.4)
    s.sfx(t + 48.0, 'dunhum', 0.6)
    F(B, t + 48.0, 'frown', 'open', 'sad', 'notes', 2.0)
    S(s, t + 47.8, ['bruno'], 'medium')
    dundun(s, t + 50.6)
    s.shake(t + 50.8, 0.4, 0.6)
    F(B, t + 51.2, 'wow', 'wide', 'up', '!', 1.0)
    F(Fi, t + 51.2, 'wow', 'wide', 'up', '!', 1.0)
    R(s, t + 50.6, -6.0, 4.0, 11.0, -0.4, 5.0)
    B.leap(t + 52.4, t + 53.2, (-2.2, 8.65), 1.0)
    ride(B, t + 53.2, t + 56.4, Fi, dx=0.1, dD=-0.06, h=0.35, sit=True)
    B.mode(t + 53.2, t + 56.4, 'tremble')
    Fi.squash(t + 53.2, 0.55, 3.2)
    Fi.gesture(t + 53.2, t + 56.4, 'lift')
    F(Fi, t + 53.4, 'wavy', 'wide', 'up', 'sweat', 2.0)
    F(B, t + 53.4, 'wow', 'wide', 'up')
    s.sfx(t + 53.3, 'thump', 0.9)
    s.sfx(t + 53.6, 'squeak', 0.8)
    S(s, t + 53.2, ['finn', 'bruno'], 'full')
    # they realise it was only the echo - and laugh together (friends!)
    hop_off(B, t + 56.4, Fi, dx=0.1, dD=-0.06, h=0.35)
    B.rise(t + 56.4, t + 56.8, Fi.world_pos(t + 56.3)[2] + 0.35, 0.0)
    B.slide(t + 56.4, t + 56.8, (-1.0, 8.9))
    for a in (Fi, B):
        a.laugh(t + 57.2, t + 59.4)
        F(a, t + 57.2, 'laugh', 'happy', 'up')
    s.sfx(t + 57.4, 'laugh', 0.6)
    R(s, t + 57.0, -4.6, 1.6, 9.0, -0.4, 3.6)
    # the SHARK SHUFFLE: they dance a few moves together, the shoal makes a circle around them
    music(s, t + 59.8, 'heroic', lead='mutetpt', drums='swing', key=4)
    Fi.dance(t + 60.0, t + 66.0, 'twist')
    B.dance(t + 60.0, t + 66.0, 'twist')
    bling(s, t + 61.0)
    St.dance(t + 61.0, t + 66.0, 'hop')
    R(s, t + 60.0, -5.0, 4.0, 10.0, -0.4, 5.0)
    S(s, t + 63.0, ['bruno', 'finn'], 'full')
    # out: this time Bruno breathes in and slides through the door sideways - success!
    for (a, dt) in ((Fi, 0.0), (St, 0.4)):
        a.walk(t + 66.4 + dt, t + 69.0 + dt, (DOOR_X, 9.6), (DOOR_X, 11.6))
    swim(Sa, t + 66.6, t + 69.6, (DOOR_X, 9.6), (DOOR_X, 11.6))
    B.walk(t + 66.4, t + 69.2, (DOOR_X, 9.3))
    B.face(t + 69.2, 0.0, back=True)
    s.sfx(t + 69.6, 'inhale', 0.9)
    B.squash(t + 69.8, 1.15, 2.6)
    B.face(t + 70.2, 0.9)
    B.slide(t + 70.4, t + 72.4, (DOOR_X, 11.6))
    F(B, t + 70.4, 'grin', 'closed', 'up')
    s.sfx(t + 71.0, 'slide_up', 0.8)
    R(s, t + 69.0, -2.0, 5.0, 9.8, -0.4, 3.8)
    s.sfx(t + 72.6, 'tada', 0.8)
    for a in (Fi, St, Sa):
        a.hide(t + 69.2, TD)
    B.hide(t + 72.6, TD)
    dip(s, TD)


# ============================================================================= D: sand flats with stingrays
def part_d(s, Fi, B, Sa, St, crowd):
    t = TD
    rk = [(0, RAY[0], 0.0, 0), (t + 9.2, RAY[0], 0.0, 0), (t + 10.2, RAY[0], 0.9, 1), (t + 14.0, 5.0, 1.8, 1), (t + 17.4, -4.0, 1.4, 1),
          (t + 20.2, 2.0, 1.0, 1), (t + 21.0, 2.0, 1.0, 1), (t + 22.2, -2.4, 0.0, 0)]
    shoal = [(t, 'swarm', 2.0, 10.6, 3.6, 2.0), (t + 40.0, 'circle', 0.0, 10.6, 3.4, 1.8), (t + 46.0, 'heart', 0.0, 10.6, 3.2, 2.4),
             (t + 48.6, 'flee', 0.0, 10.6, 3.0, 1.0)]
    sand_flats(s, t, ray_keys=rk, shoal=shoal)
    music(s, t, 'reefjazz', lead='steel', key=1)
    for a, x, D in ((Fi, -9.0, 8.6), (B, -10.6, 8.9), (St, -8.0, 8.4)):
        place(a, t, x, D)
    place(Sa, t, -6.6, 9.0)
    Fi.walk(t, t + 4.0, (1.4, 8.6))
    St.walk(t, t + 4.0, (2.6, 8.4))
    swim(Sa, t, t + 4.0, (3.8, 9.0))
    B.walk(t, t + 4.4, (RAY[0], 9.0))
    S(s, t, ['bruno', 'finn'], 'full')
    # Bruno is tired - he sits on a sand bump... which is a STINGRAY
    F(B, t + 4.6, 'flat', 'sleepy', 'flat', 'sweat', 1.2)
    B.sit(t + 5.0, t + 9.2)
    place(B, t + 5.0, RAY[0], RAY[1] - 0.05, 0.1)
    s.sfx(t + 5.2, 'thump', 0.6)
    R(s, t + 5.0, -4.0, 2.0, 9.2, -0.4, 3.0)
    s.sfx(t + 7.6, 'blub', 0.6)
    R(s, t + 7.6, -2.6, 0.2, 9.2, -0.2, 1.2)
    # it lifts off - RODEO! Bruno rides the ray around the flats
    music(s, t + 9.0, 'chase', lead='steel', drums='swing', key=3)
    s.sfx(t + 9.4, 'whoosh_up', 0.9)
    seq = [(t + 9.2, t + 10.2, RAY[0], 0.9), (t + 10.2, t + 14.0, 5.0, 1.8), (t + 14.0, t + 17.4, -4.0, 1.4), (t + 17.4, t + 20.2, 2.0, 1.0)]
    for (a0, a1, x, h) in seq:
        B.slide(a0, a1, (x, RAY[1] - 0.05))
        B.rise(a0, a1, B.world_pos(a0 - 0.01)[2] if a0 > t + 9.2 else 0.1, h + 0.2)
    B.sit(t + 9.2, t + 20.4)
    B.gesture(t + 10.6, t + 20.0, 'wave')
    F(B, t + 9.4, 'wow', 'wide', 'up', '!', 1.0)
    F(B, t + 11.0, 'laugh', 'open', 'up')
    B.no_shadow(t + 9.2, t + 21.6)
    R(s, t + 9.2, -6.0, 8.0, 10.0, -0.4, 4.6)
    S(s, t + 12.4, ['bruno'], 'full', move=0.6)
    for a in (Fi, St, Sa):
        F(a, t + 12.0, 'wow', 'wide', 'up')
    R(s, t + 15.0, -8.0, 8.0, 10.0, -0.4, 4.6)
    # ...the ray stops - Bruno flies off and lands in the dune (sand cloud)
    B.leap(t + 20.4, t + 21.6, (6.2, 10.0), 1.4)
    B.rise(t + 20.4, t + 21.6, 1.2, 0.0)
    s.sfx(t + 21.6, 'thump', 1.0)
    s.sfx(t + 21.7, 'crunch', 0.6)
    s.shake(t + 21.6, 1.0, 0.3)
    B.fall(t + 21.6, 1.8)
    s.prop('dust', t + 21.6, t + 22.8, 6.2, 9.9, 0.0, scale=3.0)
    R(s, t + 20.4, 0.0, 9.0, 9.8, -0.4, 4.0)
    F(B, t + 23.6, 'laugh', 'open', 'up')
    s.sfx(t + 23.8, 'laugh', 0.5)
    S(s, t + 23.6, ['bruno'], 'medium')
    # the rays line-dance; mid-video SUBSCRIBE (calm happy moment)
    music(s, t + 26.0, 'dreamy', lead='mutetpt', drums='swing', key=2)
    B.walk(t + 25.6, t + 28.4, (2.4, 8.9))
    Fi.gesture(t + 30.0, t + 32.0, 'clap')
    F(Fi, t + 30.0, 'grin', 'open', 'up')
    s.subscribe(t + 34.4, 'bruno')
    R(s, t + 26.4, -6.0, 6.0, 10.0, -0.4, 4.4)
    s.sfx(t + 35.0, 'whoosh_up', 0.6)
    R(s, t + 34.8, -8.0, 7.0, 11.0, -0.4, 4.6)
    for a in (Fi, St, B):
        a.dance(t + 36.0, t + 40.0, 'arms')
    # the rehearsal - the town fish arrive to watch... they see the shark - scream - swim away
    music(s, t + 40.4, 'tension', lead='mutetpt', drums='swing', key=1)
    Fi.gesture(t + 40.4, t + 42.0, 'wave_both')
    bling(s, t + 41.4)
    B.walk(t + 41.0, t + 42.6, (0.0, 9.0))
    bling(s, t + 46.8)
    R(s, t + 40.4, -5.0, 5.0, 10.0, -0.4, 4.8)
    for i, a in enumerate(crowd):
        x0 = -14.0 + i * 1.2 if i % 2 == 0 else 14.0 - i * 1.2
        place(a, t + 43.0, x0, 8.4 + (i % 3) * 0.4)
        a.walk(t + 43.0, t + 46.4, (x0 * 0.55, 8.4 + (i % 3) * 0.4))
    s.crowd_react(t + 46.6, t + 48.6, 'gasp', 'bruno')
    s.sfx(t + 46.8, 'ooh', 0.6)
    s.sfx(t + 47.4, 'crowd_scream', 0.7)
    R(s, t + 46.6, -10.0, 10.0, 10.0, -0.4, 4.4)
    flee_extras(s, crowd, t + 48.4, [-1, 1], TG)
    s.sfx(t + 48.6, 'whoosh', 0.8)
    F(B, t + 49.4, 'frown', 'cry', 'sad')
    S(s, t + 49.4, ['bruno'], 'close', dy=0.05)
    # Sally sadly points: maybe the shark should watch from far away... Bruno leaves, swimming up
    music(s, t + 51.0, 'sad', lead='mutetpt', key=-1)
    Sa.gesture(t + 51.0, t + 52.6, 'point', at='up')
    F(Sa, t + 51.0, 'frown', 'open', 'sad')
    S(s, t + 51.0, ['sally'], 'medium')
    Fi.gesture(t + 53.0, t + 54.6, 'stop')
    F(Fi, t + 53.0, 'wow', 'wide', 'sad')
    swim(B, t + 53.4, TE - 0.4, (4.0, 10.0), h0=0.0, h1=6.0)
    R(s, t + 53.4, -4.0, 8.0, 10.0, -0.4, 6.0)


# ============================================================================= E: the surface at sunset (sea + mountains)
def part_e(s, Fi, B, Sa):
    t = TE
    surface(s, t)
    music(s, t, 'sad', lead='vibes', bass='walking', key=-2)
    for a in (Fi, B, Sa):
        a.hide(TE - 0.3, TE)
    Fi.hide(TE, TE + 16.0)
    Sa.hide(TE, TE + 25.0)
    # a lonely shark FIN crosses the water... dun-dun... (scary?) - no: it's sad Bruno
    s.float_item('shark_fin', t, t + 6.0, (-8.0, 10.0), (0.0, 10.0), scale=2.4, h=0.0, bob=0.03, rock=0.05)
    dundun(s, t + 0.6)
    R(s, t, -10.0, 4.0, 12.0, -0.4, 5.0)
    B.hide(t, t + 6.0)
    place(B, t + 6.0, 0.0, 10.0)
    B.mode(t + 6.0, t + 40.0, 'swim')
    B.ok_water = [(t, TF)]
    s.prop('splash', t + 6.0, t + 6.8, 0.0, 10.0, 0.0, scale=2.4)
    s.sfx(t + 6.0, 'splash', 0.8)
    F(B, t + 6.4, 'frown', 'cry', 'sad')
    S(s, t + 6.4, ['bruno'], 'medium')
    B.look_at(t + 9.0, t + 13.0, (6.0, 60.0, 8.0))
    R(s, t + 9.0, -6.0, 14.0, 30.0, -0.4, 8.0)
    s.sfx(t + 9.4, 'gulls', 0.4)
    s.sfx(t + 10.6, 'wave', 0.4)
    S(s, t + 13.0, ['bruno'], 'close', dy=0.05)
    F(B, t + 13.2, 'frown', 'cry', 'sad', 'sweat', 1.2)
    # Finn pops up next to him - he followed him! sorry... YOU are in my show!
    music(s, t + 16.0, 'dreamy', lead='vibes', drums='swing', bass='walking', key=4)
    place(Fi, t + 16.0, 1.6, 9.8)
    Fi.mode(t + 16.0, t + 40.0, 'swim')
    Fi.ok_water = [(t, TF)]
    Fi.jump(t + 16.0, 0.6, 0.4)
    s.sfx(t + 16.0, 'bloop', 0.9)
    F(Fi, t + 16.4, 'frown', 'open', 'sad')
    B.look_at(t + 16.4, t + 19.0, 'finn')
    S(s, t + 16.4, ['bruno', 'finn'], 'medium')
    Fi.gesture(t + 18.6, t + 20.6, 'hug')
    F(Fi, t + 18.6, 'innocent', 'open', 'sad', 'heart', 1.4)
    s.sfx(t + 18.8, 'aww', 0.6)
    Fi.gesture(t + 21.0, t + 22.4, 'point', at='bruno')
    Fi.gesture(t + 22.6, t + 24.0, 'thumbs_up')
    F(Fi, t + 21.0, 'grin', 'wide', 'up')
    F(B, t + 22.6, 'grin', 'heart', 'up', 'heart', 1.4)
    S(s, t + 21.0, ['finn'], 'close', dy=0.05)
    S(s, t + 23.0, ['bruno', 'finn'], 'medium')
    # SPLASH - Sally pops up: emergency! the show lights (lanternfish) are lost in the DARK TRENCH
    music(s, t + 25.0, 'tension', lead='vibes', drums='swing', key=-4)
    place(Sa, t + 25.0, -1.8, 9.8)
    Sa.mode(t + 25.0, t + 40.0, 'swim')
    Sa.ok_water = [(t, TF)]
    Sa.jump(t + 25.0, 0.6, 0.4)
    s.sfx(t + 25.0, 'splash', 0.7)
    F(Sa, t + 25.2, 'wow', 'wide', 'up', '!', 1.2)
    Sa.gesture(t + 26.0, t + 28.4, 'point', at='down')
    S(s, t + 25.0, ['sally'], 'medium')
    s.caption(t + 26.4, t + 29.6, 'Oh no! The show lights are lost in the Dark Trench!')
    for a in (Fi, B):
        F(a, t + 27.0, 'wow', 'wide', 'up')
    S(s, t + 29.0, ['finn', 'sally'], 'full')
    # Bruno: I'll go! (thumbs up), Finn climbs on his head - DIVE
    music(s, t + 31.0, 'heroic', lead='mutetpt', drums='swing', key=6)
    B.gesture(t + 31.0, t + 32.6, 'thumbs_up')
    F(B, t + 31.0, 'grin', 'open', 'angry', 'idea', 1.2)
    S(s, t + 31.0, ['bruno'], 'close', dy=0.05)
    Fi.leap(t + 33.0, t + 33.8, (0.0, 9.92), 1.6)
    ride(Fi, t + 33.8, t + 39.6, B, dx=0.0, dD=-0.12, h=2.1, sit=True)
    Fi.gesture(t + 33.8, t + 39.6, 'cheer')
    S(s, t + 34.0, ['bruno', 'finn'], 'medium')
    B.jump(t + 37.0, 1.0, 0.8)
    s.sfx(t + 37.8, 'splash', 1.0)
    s.prop('splash', t + 37.8, t + 38.8, 0.0, 10.0, 0.0, scale=3.0)
    for a in (Fi, B):
        a.hide(t + 38.0, TF)
    Sa.hide(t + 41.0, TG)
    R(s, t + 36.6, -5.0, 5.0, 10.0, -0.4, 4.6)
    s.sfx(t + 39.0, 'cheer', 0.4)
    dip(s, TF)


# ============================================================================= F: the dark trench
def part_f(s, Fi, B):
    t = TF
    lights = [(0, 2.6, 10.0, 1.2), (t + 9.0, 2.6, 10.0, 1.2), (t + 11.0, 3.6, 11.0, 3.6), (t + 18.0, 3.6, 11.0, 3.6),
              (t + 24.0, 0.8, 9.9, 2.2), (t + 32.0, 0.6, 9.9, 2.6), (t + 40.0, -0.6, 10.0, 2.8), (t + 52.0, -0.8, 10.0, 6.0),
              (t + 70.0, -1.0, 10.0, 12.0)]
    trench(s, t, lights=lights)
    music(s, t, 'deepsea', lead='mutetpt', drums='swing', bpm=-14)
    # Bruno sinks down between the dark walls, Finn holds on to his fin
    place(B, t, -0.8, 9.6, 4.0)
    swim(B, t, t + 6.0, (-0.6, 9.6), h0=4.0, h1=0.0)
    ride(Fi, t, t + 30.0, B, dx=0.0, dD=-0.12, h=2.22, sit=True)
    Fi.mode(t, t + 30.0, 'tremble')
    F(Fi, t, 'wavy', 'wide', 'sad', 'sweat', 2.0)
    F(B, t, 'flat', 'open', 'up')
    s.sfx(t + 0.6, 'blub', 0.6)
    R(s, t, -6.0, 6.0, 11.0, -0.4, 8.0, move=5.0)
    S(s, t + 6.4, ['bruno', 'finn'], 'medium')
    # glowing EYES in the dark... it's the lanternfish! they see a SHARK - and switch off / flee into a crack
    s.sfx(t + 8.6, 'sparkle', 0.6)
    R(s, t + 8.6, 0.6, 4.6, 10.0, 0.0, 2.6)
    for a in (Fi, B):
        F(a, t + 9.0, 'wow', 'wide', 'up', '!', 1.0)
    s.sfx(t + 10.6, 'whoosh_up', 0.7)
    s.sfx(t + 11.0, 'squeak', 0.6)
    R(s, t + 11.0, -2.0, 6.0, 10.6, -0.4, 5.2)
    F(B, t + 13.4, 'frown', 'open', 'sad')
    S(s, t + 13.4, ['bruno'], 'medium')
    # Bruno sits down and hums dun-dun... softly, like a lullaby - the lights peek out and come back, one by one
    music(s, t + 16.0, 'sleepy', lead='mutetpt', bass='walking', key=-5)
    B.sit(t + 16.0, t + 30.0)
    s.sfx(t + 17.0, 'dunhum', 0.55)
    s.sfx(t + 20.4, 'dunhum', 0.5)
    F(B, t + 17.0, 'smile', 'open', 'up', 'notes', 3.0)
    S(s, t + 16.4, ['bruno'], 'close', dy=0.05)
    R(s, t + 19.6, -3.0, 5.4, 10.4, -0.4, 4.4)
    for k in range(5):
        s.sfx(t + 21.0 + k * 0.6, 'ding', 0.25)
    F(Fi, t + 24.0, 'wow', 'heart', 'up', 'sparkle', 1.4)
    Fi.mode(t + 24.0, t + 24.1, 'sit')
    S(s, t + 24.4, ['bruno', 'finn'], 'medium')
    F(B, t + 27.0, 'grin', 'heart', 'up', 'heart', 1.4)
    s.sfx(t + 27.2, 'aww', 0.4)
    R(s, t + 27.0, -3.6, 3.4, 10.2, -0.4, 4.4)
    # he leads them UP; a narrow gap between rocks - breathe in, squeeze (callback) - out!
    music(s, t + 31.0, 'dreamy', lead='vibes', drums='swing', key=0)
    hop_off(Fi, t + 30.0, B, dD=-0.12, h=2.22)
    Fi.rise(t + 30.0, t + 30.6, 2.22, 0.0)
    Fi.slide(t + 30.0, t + 30.6, (0.6, 9.4))
    Fi.mode(t + 30.6, t + 50.0, 'float')
    swim(Fi, t + 32.0, t + 40.0, (-0.2, 9.4), h0=0.0, h1=1.6)
    swim(B, t + 32.0, t + 40.0, (-0.6, 9.6), h0=0.0, h1=0.9)
    S(s, t + 32.0, ['bruno', 'finn'], 'full')
    s.sfx(t + 40.4, 'inhale', 0.8)
    B.squash(t + 40.6, 1.15, 2.8)
    F(B, t + 40.6, 'innocent', 'closed', 'up')
    s.sfx(t + 41.6, 'creak', 0.7)
    s.sfx(t + 43.0, 'pop', 0.9)
    R(s, t + 40.4, -4.0, 3.0, 10.0, -0.4, 4.2)
    F(B, t + 43.4, 'grin', 'wide', 'up')
    # a comet of lights rising out of the trench
    music(s, t + 45.0, 'heroic', lead='xylo', drums='swing', key=5)
    ride(Fi, t + 46.0, t + 70.0, B, dx=0.0, dD=-0.12, h=2.22, sit=True)
    Fi.gesture(t + 46.0, t + 70.0, 'cheer')
    F(Fi, t + 46.0, 'laugh', 'open', 'up')
    swim(B, t + 46.0, t + 70.0, (-1.0, 10.0), h0=0.9, h1=11.0)
    B.gesture(t + 46.0, t + 70.0, 'arms_up')
    F(B, t + 46.4, 'grin', 'wide', 'up')
    s.sfx(t + 46.4, 'whoosh_up', 0.8)
    S(s, t + 46.0, ['bruno'], 'full', move=1.0)
    R(s, t + 56.0, -6.0, 6.0, 11.0, 2.0, 12.0)
    S(s, t + 62.0, ['bruno', 'finn'], 'full', move=1.0)
    dip(s, TG)


# ============================================================================= G: Moonlight Lagoon - the show
def part_g(s, Fi, B, Sa, St, aud):
    t = TG
    shoal = [(t, 'swarm', -9.0, 11.4, 6.0, 2.0), (t + 18.0, 'swarm', 0.0, 11.2, ST + 4.0, 3.0),
             (t + 19.6, 'star', 0.0, 11.2, ST + 3.0, 3.3), (t + 26.0, 'circle', 0.0, 11.2, ST + 2.8, 3.0),
             (t + 32.0, 'heart', 0.0, 11.2, ST + 1.8, 3.0), (t + 44.0, 'swarm', 0.0, 11.2, ST + 4.4, 4.0),
             (t + 74.0, 'shark', 0.0, 11.2, ST + 3.8, 5.2, 2.6), (t + 84.0, 'swarm', 0.0, 11.2, ST + 4.6, 4.4)]
    lights = [(0, -14.0, 10.6, 9.0), (t + 4.0, -14.0, 10.6, 9.0), (t + 9.0, -2.0, 10.6, ST + 4.4), (t + 12.0, -2.0, 11.0, ST + 5.0),
              (t + 30.0, 0.0, 11.0, ST + 5.2)]
    lagoon(s, t, shoal=shoal, lights=lights)
    music(s, t, 'tension', lead='mutetpt', drums='swing', key=1)
    # the stage is dark... the audience waits (Sally on stage, worried)
    place(Sa, t, -1.6, SD, ST)
    place(St, t, 2.0, SD, ST)
    Sa.hold(t, t + 44.0, 'mic', 'R')
    for a in (Sa, St):
        a.no_shadow(t, TEND)
    F(Sa, t, 'frown', 'open', 'sad')
    F(St, t, 'frown', 'open', 'sad')
    R(s, t, -12.0, 12.0, 11.0, -0.4, 6.4)
    s.sfx(t + 1.0, 'aww', 0.4)
    # a glow approaches - lights + Bruno! the audience gasps at the shark... then "OOOH" - the lights
    place(B, t, -14.0, 10.6, 8.0)
    place(Fi, t, -14.0, 10.6, 8.0)
    swim(B, t + 4.0, t + 9.0, (-4.0, 10.6), h0=8.0, h1=ST)
    ride(Fi, t + 4.0, t + 9.6, B, dx=0.0, dD=-0.12, h=2.22, sit=True)
    R(s, t + 4.0, -14.0, 2.0, 11.0, -0.4, 9.0)
    s.crowd_react(t + 6.0, t + 8.0, 'gasp', 'bruno')
    s.sfx(t + 6.2, 'ooh', 0.5)
    B.slide(t + 9.0, t + 10.6, (-1.0, SD))
    B.rise(t + 9.0, t + 10.6, ST, ST)
    B.no_shadow(t, TEND)
    hop_off(Fi, t + 9.6, B, dD=-0.12, h=2.22)
    Fi.leap(t + 9.6, t + 10.4, (0.6, SD - 0.05), 0.8)
    Fi.rise(t + 9.6, t + 10.4, ST + 2.22, ST)
    Fi.no_shadow(t, TEND)
    music(s, t + 10.0, 'reefjazz', key=7, bpm=6)
    s.crowd_react(t + 11.0, t + 14.0, 'clap', 'bruno')
    s.sfx(t + 11.2, 'ooh', 0.8)
    s.sfx(t + 11.6, 'sparkle', 0.8)
    R(s, t + 10.6, -7.0, 7.0, 11.4, ST - 1.4, ST + 5.0)
    F(Sa, t + 12.0, 'grin', 'heart', 'up', 'heart', 1.2)
    F(St, t + 12.0, 'grin', 'wide', 'up')
    # Big Blue winks, Sally announces - the SHOW begins
    R(s, t + 13.0, -6.4, -1.4, WD, 0.4, 3.4)
    Sa.talk(t + 15.0, t + 17.6)
    Sa.gesture(t + 15.0, t + 17.6, 'hold_up')
    S(s, t + 15.0, ['sally'], 'medium')
    # STAR (bling) - audience claps
    Fi.gesture(t + 18.0, t + 20.6, 'wave_both')
    bling(s, t + 20.6)
    s.crowd_react(t + 21.0, t + 23.0, 'clap', (0.0, 11.0, ST + 2.6))
    R(s, t + 18.6, -5.4, 5.4, 11.2, ST - 0.6, ST + 5.6)
    S(s, t + 23.4, ['finn'], 'medium')
    # CIRCLE
    bling(s, t + 26.8)
    R(s, t + 26.2, -5.0, 5.0, 11.2, ST - 0.6, ST + 5.4)
    # the big HEART - around BRUNO; he blushes, the audience goes AWWW
    music(s, t + 30.6, 'victory', lead='mutetpt', drums='swing', key=0)
    B.slide(t + 30.6, t + 32.0, (0.0, SD))
    B.face(t + 32.0, 0.0)
    bling(s, t + 33.0)
    F(B, t + 33.4, 'grin', 'heart', 'up', 'heart', 1.6)
    s.crowd_react(t + 33.6, t + 36.0, 'cheer', 'bruno')
    s.sfx(t + 33.8, 'aww', 0.8)
    s.sfx(t + 34.4, 'cheer', 0.8)
    R(s, t + 32.4, -4.6, 4.6, 11.2, ST - 0.6, ST + 4.6)
    S(s, t + 36.4, ['bruno'], 'close', dy=0.05)
    # the town fish who were scared now wave hearts at Bruno
    R(s, t + 38.6, -12.0, -3.0, 9.6, -0.4, 3.4)
    for a in aud[:3]:
        a.emote(t + 38.8, t + 41.0, 'heart')
    s.sfx(t + 39.0, 'aww', 0.5)
    # SHORT dance party on Big Blue's back (<= 30 s) + subscribe
    music(s, t + 42.0, 'party', lead='mutetpt', drums='swing', bass='walking', key=3)
    tp = t + 42.4
    styles = {Fi: 'twist', B: 'robot', Sa: 'bounce', St: 'hop'}
    for a, st in styles.items():
        a.dance(tp, tp + 26.0, st)
        F(a, tp, 'grin', 'open', 'up')
    Sa.hold(t + 44.0, TEND, 'mic', 'R')
    R(s, tp, -6.0, 6.0, 11.2, ST - 1.0, ST + 4.6)
    S(s, tp + 4.0, ['bruno', 'finn'], 'full')
    s.subscribe(tp + 6.0, 'finn')
    R(s, tp + 10.0, -13.0, 13.0, 11.0, -0.4, 7.4)
    S(s, tp + 15.0, ['finn'], 'medium')
    R(s, tp + 19.0, -6.0, 6.0, 11.2, ST - 1.0, ST + 4.6)
    S(s, tp + 23.0, ['stella', 'sally'], 'full')
    # FINALE: Finn signals - the shoal makes a GIANT SHARK... DUN-DUN... Bruno turns around, SCREAMS
    music(s, t + 70.0, 'none')
    Fi.gesture(t + 70.6, t + 73.4, 'wave_both')
    F(Fi, t + 70.6, 'smirk', 'open', 'sly')
    S(s, t + 70.6, ['finn'], 'medium')
    bling(s, t + 74.6)
    dundun(s, t + 75.0)
    R(s, t + 74.2, -6.4, 6.4, 11.2, ST - 0.4, ST + 6.4)
    B.face(t + 76.6, 0.0, back=True)
    S(s, t + 77.0, ['bruno'], 'full', dy=-0.4)
    B.face(t + 78.4, 0.0)
    F(B, t + 78.4, 'wow', 'wide', 'up', '!', 1.2)
    s.sfx(t + 78.6, 'screech', 0.6)
    B.jump(t + 78.6, 0.8, 0.5)
    S(s, t + 78.4, ['bruno'], 'close', dy=0.05)
    # ...and hides behind TINY Finn (trembling, peeking over him)
    B.walk(t + 79.4, t + 80.4, (1.0, SD + 0.12))
    B.squash(t + 80.4, 0.75, 3.6)
    B.mode(t + 80.4, t + 84.0, 'tremble')
    Fi.walk(t + 79.0, t + 79.8, (1.0, SD - 0.12))
    Fi.face(t + 80.0, 0.0)
    F(Fi, t + 80.6, 'o', 'wide', 'up', '?', 1.2)
    R(s, t + 80.4, -2.0, 4.0, SD, ST - 0.3, ST + 3.0)
    # the shark breaks into a swarm of little fish - it was them! everybody laughs - Bruno too
    music(s, t + 84.0, 'silly', lead='xylo', drums='swing', key=5)
    s.sfx(t + 84.2, 'pop', 0.9)
    s.sfx(t + 84.4, 'whoosh', 0.6)
    R(s, t + 84.0, -6.4, 6.4, 11.2, ST - 0.4, ST + 6.4)
    F(B, t + 86.0, 'innocent', 'open', 'up', 'sweat', 1.2)
    B.gesture(t + 86.0, t + 87.4, 'scratch')
    S(s, t + 86.0, ['bruno', 'finn'], 'medium')
    for a in (Fi, B, Sa, St):
        a.laugh(t + 88.0, t + 91.6)
        F(a, t + 88.0, 'laugh', 'open', 'up')
    s.crowd_react(t + 88.0, t + 92.0, 'laugh', 'bruno')
    s.sfx(t + 88.2, 'laugh', 0.8)
    s.sfx(t + 89.0, 'giggle', 0.6)
    R(s, t + 88.0, -7.0, 7.0, 11.2, ST - 1.0, ST + 4.6)
    # goodbye: everybody waves, Big Blue winks
    music(s, t + 92.4, 'dance', lead='mutetpt', drums='swing', key=2)
    for a in (Fi, B, Sa, St):
        a.gesture(t + 92.6, TEND, 'wave_both')
        F(a, t + 92.6, 'grin', 'wide', 'up')
    s.crowd_react(t + 92.6, TEND, 'cheer', 'bruno')
    R(s, t + 92.6, -12.0, 12.0, 11.0, -0.6, 8.0, move=2.4)
    S(s, t + 101.0, ['bruno', 'finn'], 'full')
    s.sfx(t + 92.8, 'cheer', 0.7)
    s.end_card(TEND, TEND + 6.0, 'The End', "Don't judge a friend by how they look!")
    s.subscribe_full(TEND + 6.0, 'bruno')


# ============================================================================= build
def build():
    s = Story('The Shark Who Hummed Dun-Dun', duration=END, seed=2222, bpm=112)
    s.lighting = True
    s.music_fx = True
    s.eyes_open = True
    Fi = s.add('finn', x=-1.0, D=8.6)
    B = s.add('bruno', x=13.0, D=8.9)
    Sa = s.add('sally', x=12.0, D=9.2)
    St = s.add('stella', x=6.6, D=9.4)
    Sa.hide(0.0, TA2)
    St.hide(0.0, TA2 + 19.2)
    St.hide(TE, TG)
    for a in (Fi, B, Sa, St):
        a.hide(TEND, END)
    Fi.hide(TFL, TA2)
    Sa.hide(TFL, TA2)
    # town fish (Coral Town)
    cols = [((110, 200, 250), (210, 240, 255)), ((250, 130, 170), (255, 210, 225)), ((150, 230, 140), (225, 250, 215)),
            ((190, 150, 250), (230, 215, 255))]
    town = []
    for i, (x, D) in enumerate(((-9.6, 9.6), (-6.2, 10.0), (9.4, 9.8), (12.0, 10.6))):
        c, b = cols[i]
        a = s.extra('fish', x, D, style='watch', react=True, fur=c, belly=b, legcol=shade(c, 0.85), foot=shade(c, 0.7))
        a.hide(TFL, TA2)
        a.hide(TB, END)
        town.append(a)
    # rehearsal crowd (sand flats)
    crowd = []
    for i in range(6):
        c, b = cols[i % 4]
        a = s.extra('fish', -14.0 + i * 5.0, 8.6, style='watch', react=True, fur=c, belly=b, legcol=shade(c, 0.85), foot=shade(c, 0.7),
                    spots=i % 2 == 0)
        a.hide(0.0, TD + 43.0)
        crowd.append(a)
    # show audience (lagoon)
    aud = []
    for i, (x, D) in enumerate(((-11.0, 9.4), (-9.0, 10.2), (-7.4, 9.0), (8.0, 9.2), (9.8, 10.0), (11.6, 9.4))):
        c, b = cols[i % 4]
        a = s.extra('fish', x, D, style='clap', react=True, fur=c, belly=b, legcol=shade(c, 0.85), foot=shade(c, 0.7),
                    spots=i % 3 == 0)
        a.hide(0.0, TG)
        a.hide(TEND, END)
        aud.append(a)
    for (x, D) in ((-5.6, 9.2), (6.0, 9.0)):
        a = s.extra('starfish', x, D, style='clap', react=True, fur=(250, 200, 90), belly=(255, 230, 160))
        a.hide(0.0, TG)
        a.hide(TEND, END)
        aud.append(a)
    part_a(s, Fi, B, Sa, St, town)
    part_flash(s, B)
    part_a2(s, Fi, B, Sa, St, town)
    part_b(s, Fi, B, Sa, St)
    part_c(s, Fi, B, Sa, St)
    part_d(s, Fi, B, Sa, St, crowd)
    part_e(s, Fi, B, Sa)
    part_f(s, Fi, B)
    part_g(s, Fi, B, Sa, St, aud)
    s.thumbnail(TA2 + 12.4, 'SCARY SHARK?!', 'Jungle Tales', rect=(-0.4, 6.0, 8.9, -0.3, 3.6),
                faces={'bruno': dict(mouth='grin', eyes='wide', brows='up'), 'finn': dict(mouth='wow', eyes='wide', brows='up')})
    return s
