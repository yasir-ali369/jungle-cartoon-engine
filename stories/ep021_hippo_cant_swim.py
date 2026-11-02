"""EP021 - The Hippo Who Couldn't Swim  (~8:35)   SEA + MOUNTAIN KIT

Cast: Momo the Hippo (main - big, cheerful, sinks like a stone: real hippos can't swim, they WALK on the bottom) and Turtle
(main - slow on land, a rocket in the water, Momo's best friend). Supporting (none from the last 2 episodes): Wally Walrus
(grumpy fisherman with a rowboat), Pinchy Crab (NEW - pinches everything, then joins the team), Inky Octopus (NEW - 8 arms,
points 8 ways when asked for directions), island party guests.

The owner asked: start on a BEACH, sea in the background - and MOUNTAINS in between, locations keep changing.

HOOK (0:00-1:00) BEACH: Momo sprints and belly-flops into the sea - SPLASH - GLUG GLUG, only bubbles (signature sound + running
gag). He walks back out wearing seaweed. A swim ring: too tight - POP. A bottle floats in: MOON PARTY on COCONUT ISLAND tonight
(goal picture) - the island far across the sea. Flash: Momo walking on the sea floor among fish. Turtle zooms through the water;
Momo tries flippers (trips); Pinchy pinches his tail - he leaps into the sea - GLUG again.
TIDE POOLS under rocky cliffs: beach balls tied around Momo - he floats! - Pinchy pops them one by one - GLUG. Turtle scolds
Pinchy, Pinchy says sorry with a shell and rides along on Turtle's shell.
MOUNTAIN TRAIL + LOOKOUT (snowy peaks, pines): Momo carries the tower (Turtle + Pinchy) up; from the top the island is SO far...
Turtle spots a fishing village with boats - BOAT! Turtle shell-sleds down, Momo tumbles after him.
FISHING VILLAGE on stilts: Wally's rowboat sinks the moment Momo steps in (Wally swims, Momo GLUG); a banana raft sinks halfway.
Sad on the jetty... Turtle sees Momo's wet footprints coming OUT of the sea: he never swam - he WALKED! IDEA.
MOUNTAIN LAKE + waterfall: practice - a deep breath, Momo walks across the bottom of the lake (a bubble trail, a periscope
peek) and walks out the other side. YES!
UNDER THE SEA - REEF: Momo walks on the sea floor, fish part around him, Turtle swims above, Pinchy rides on his head.
Inky pops out with an ink puff; asked the way, he points 8 ways - everyone spins - then the right way.
KELP FOREST at dusk: Turtle gets tangled - Momo pulls the kelp apart. A strong CURRENT sweeps everyone away - only heavy Momo
stands firm and holds them all (his 'weakness' is his strength).
COCONUT ISLAND MOON PARTY (night): Momo walks out of the sea - the guests can't believe it - cheers. Inky drums with 8 arms.
Wally's hat blows into the deep water - Momo walks in and brings it back. Ending: the 'Hippo Bus' - friends stacked on Momo's back
to wade home... Wally jumps on top - GLUG - everyone pops up laughing.
Moral: You don't have to be like the others - find your own way!
"""
import math
from engine import *
from engine.canvas import lerp, clamp

TA = 0.0            # beach morning (hook)
TFL = 24.8          # flash-forward: under the sea
TA2 = 27.8          # back on the beach
TB = 60.0           # tide pools
TC = 112.0          # mountain trail
TC2 = 132.0         # lookout peak
TD = 166.0          # fishing village on stilts
TE = 238.0          # mountain lake
TF = 290.0          # under the sea: reef
TG = 350.0          # kelp forest + current (dusk)
TH = 398.0          # Coconut Island moon party (night)
TEND = 506.0
END = TEND + 6.0 + 3.0

SEA = 11.2          # where the sea starts (D) on the beach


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


def wet(a, t0, t1):
    a.ok_water = getattr(a, 'ok_water', []) + [(t0, t1)]


def bubbles(s, t0, t1, x, D, h=0.0, scale=1.6):
    k = 0
    t = t0
    while t < t1:
        s.prop('bubbles', t, min(t1, t + 0.25), x, D, h, scale=scale, var=k)
        t += 0.25
        k += 1


def bubble_trail(s, t0, t1, frm, to, scale=1.6):
    k = 0
    t = t0
    while t < t1:
        u = (t - t0) / (t1 - t0)
        s.prop('bubbles', t, t + 0.25, lerp(frm[0], to[0], u), lerp(frm[1], to[1], u), 0.0, scale=scale, var=k)
        t += 0.25
        k += 1


def glug(s, H, t, x, D, under=4.0):
    """Momo sinks like a stone: SPLASH, GLUG GLUG, bubbles; he is under water for `under` seconds"""
    s.prop('splash', t, t + 0.9, x, D, 0.0, scale=2.6)
    s.sfx(t, 'splash', 1.0)
    s.sfx(t + 0.25, 'glug', 1.0)
    s.shake(t, 0.8, 0.3)
    H.hide(t + 0.05, t + under)
    bubbles(s, t + 0.5, t + under, x, D)


def ride(a, t0, t1, carrier, dx=0.0, dD=-0.06, h=1.0, sit=True):
    a.attach.append((t0, t1, carrier, dx, dD, h, True))
    if sit:
        a.sit(t0, t1)
    a.no_shadow(t0, t1)


def hop_off(a, t, carrier, dx=0.0, dD=-0.06, h=1.0):
    x, D, hh = carrier.world_pos(t)
    a.teleport(t, x + dx, D + dD)
    a.rise(t, t + 0.01, hh + h, hh + h)


def swim(a, t0, t1, *pts, surface=False):
    """Turtle / Inky swimming: no steps; surface=True = in the water (water around the body), else floating (under water)"""
    a.slide(t0, t1, *pts)
    a.mode(t0, t1, 'swim' if surface else 'float')
    a.no_shadow(t0, t1)


def music(s, t, mood, **kw):
    s.music(t, mood, **kw)


# ============================================================================= locations
def beach(s, t0, sky='day', seed=2101):
    loc = s.location(t0, name='beach ' + sky, sky=sky, ground='sand', seed=seed, far_trees=False, mountains='green', fireflies=False)
    loc.add('river', D0=SEA, D1=60.0, flow=0.9)
    loc.add('coconut_island', x=9.0, D=48.0)
    loc.add('stilt_hut', x=-17.0, D=15.0, scale=0.9)
    loc.add('stilt_hut', x=19.0, D=16.0, scale=0.8, col=(190, 140, 90))
    loc.add('palm', x=-12.0, D=9.4, bend=1.0)
    loc.add('palm', x=13.6, D=10.2, bend=-1.0)
    loc.add('rock', x=6.4, D=9.6, scale=0.9, moss=False)
    loc.add('rock', x=-6.8, D=10.6, scale=0.7, moss=False)
    loc.add('starfish', x=-3.6, D=8.2)
    loc.add('gulls', x=4.0, D=30.0, n=5)
    return loc


def flash_sea(s, t0, seed=2102):
    loc = s.location(t0, name='flash under the sea', sky='day', ground='seabed', seed=seed, far_trees=False)
    loc.add('reef_coral', x=-4.6, D=11.0, form=0, col=(250, 120, 140))
    loc.add('reef_coral', x=4.4, D=11.4, form=2, col=(170, 120, 240))
    loc.add('fish_school', x=0.0, D=10.4, h=2.0, n=16, r=2.6)
    loc.add('bubble_stream', x=-2.0, D=12.0)
    return loc


def tide_pools(s, t0, seed=2103):
    loc = s.location(t0, name='tide pools', sky='day', ground='sand', seed=seed, far_trees=False, mountains='rocky', fireflies=False)
    loc.add('river', D0=13.0, D1=60.0, flow=0.8)
    loc.add('pond', x=0.0, D=9.8, r=2.2, rd=0.8, lilies=0)
    loc.add('rock', x=-3.4, D=9.2, scale=0.8, moss=True)
    loc.add('rock', x=3.6, D=10.4, scale=1.1, moss=True)
    loc.add('rock', x=-8.6, D=11.6, scale=1.6, moss=False)
    loc.add('rock', x=9.4, D=11.8, scale=1.8, moss=False)
    loc.add('starfish', x=-1.6, D=8.2)
    loc.add('starfish', x=5.4, D=8.6)
    loc.add('coconut_island', x=-6.0, D=48.0)
    loc.add('gulls', x=-2.0, D=28.0, n=4)
    return loc


def mountain_trail(s, t0, seed=2104):
    loc = s.location(t0, name='mountain trail', sky='day', ground='grass', seed=seed, mountains='snow', far_style='pine')
    loc.add('path', points=[(-14.0, 8.4), (-4.0, 9.0), (4.0, 8.6), (14.0, 9.2)], width=1.8)
    for (x, D, sc) in ((-9.0, 12.0, 1.3), (-2.4, 13.2, 1.1), (6.0, 12.4, 1.4), (12.6, 13.6, 1.0)):
        loc.add('tree', x=x, D=D, scale=sc)
    loc.add('rock', x=-6.0, D=10.4, scale=1.4, moss=True)
    loc.add('rock', x=8.8, D=10.0, scale=1.2, moss=True)
    loc.add('sign', x=2.4, D=10.2, text='LOOKOUT')
    loc.add('flowers', x=-1.0, D=7.6, n=6, w=2.0)
    return loc


def lookout(s, t0, seed=2105):
    loc = s.location(t0, name='lookout peak', sky='day', ground='grass', seed=seed, mountains='snow', far_trees=False)
    loc.add('river', D0=28.0, D1=80.0, flow=0.6)              # the sea far below
    loc.add('coconut_island', x=6.0, D=70.0, scale=1.2)
    loc.add('stilt_hut', x=-14.0, D=34.0, scale=1.0)
    loc.add('stilt_hut', x=-10.0, D=36.0, scale=1.0, col=(190, 140, 90))
    loc.add('rock', x=-7.0, D=9.6, scale=1.4, moss=False)
    loc.add('rock', x=8.0, D=10.2, scale=1.0, moss=False)
    loc.add('tree', x=-11.0, D=11.6, scale=1.2)
    return loc


JX0, JX1, JD = -16.0, 1.4, 11.9      # the jetty along the village


def village(s, t0, sky='day', seed=2106, boat_sink=None):
    loc = s.location(t0, name='fishing village ' + sky, sky=sky, ground='sand', seed=seed, far_trees=False, mountains='green',
                     fireflies=False)
    loc.add('river', D0=SEA, D1=60.0, flow=0.7)
    loc.add('stilt_hut', x=-12.0, D=13.4)
    loc.add('stilt_hut', x=-5.0, D=14.0, col=(190, 140, 90))
    loc.add('stilt_hut', x=12.0, D=15.0, scale=0.9)
    loc.add('jetty', x0=JX0, x1=JX1, D=JD, w=1.3)
    loc.add('rowboat', x=3.2, D=12.7, sink=boat_sink)
    loc.add('footprints', points=[(4.95, 11.0), (4.8, 10.6), (4.65, 10.2)], appear=TD + 50.4)
    loc.add('palm', x=10.4, D=9.6, bend=-1.0)
    loc.add('coconut_island', x=-2.0, D=50.0)
    loc.add('gulls', x=0.0, D=26.0, n=4)
    return loc


LAKE = (0.0, 11.6, 5.0, 1.3)          # x, D, r, rd


def mountain_lake(s, t0, seed=2107):
    loc = s.location(t0, name='mountain lake', sky='day', ground='grass', seed=seed, mountains='snow', far_style='pine')
    loc.add('pond', x=LAKE[0], D=LAKE[1], r=LAKE[2], rd=LAKE[3], lilies=2)
    loc.add('waterfall', x=1.0, D=22.0)
    loc.add('tree', x=-9.6, D=11.0, scale=1.2)
    loc.add('tree', x=9.8, D=12.0, scale=1.1)
    loc.add('rock', x=-6.8, D=9.0, scale=0.8, moss=True)
    loc.add('flowers', x=6.6, D=8.2, n=7, w=2.0)
    loc.scatter_grass(40, avoid=[(LAKE[0], LAKE[1], 5.4)])
    return loc


def reef(s, t0, seed=2108):
    loc = s.location(t0, name='coral reef', sky='day', ground='seabed', seed=seed, far_trees=False)
    for (x, D, f, c, sc) in ((-10.0, 11.0, 0, (250, 120, 140), 1.2), (-5.4, 12.2, 2, (170, 120, 240), 1.1), (1.6, 12.8, 0, (255, 170, 70), 1.0),
                             (6.6, 11.6, 1, (250, 150, 110), 1.1), (12.0, 12.4, 2, (250, 110, 170), 1.2), (17.0, 11.2, 0, (120, 210, 200), 1.1),
                             (22.0, 12.6, 1, (240, 200, 90), 1.0)):
        loc.add('reef_coral', x=x, D=D, form=f, col=c, scale=sc)
    loc.add('reef_coral', x=8.0, D=10.4, form=1, col=(200, 130, 220), scale=0.9)      # Inky hides behind this one
    loc.add('fish_school', x=-2.0, D=10.6, h=1.8, n=18, r=2.6, part=[(TF + 2.0, TF + 7.0)])
    loc.add('fish_school', x=14.0, D=13.0, h=3.0, n=10, r=2.0, col=(90, 180, 250), dir=-1)
    loc.add('jellyfish', x=4.0, D=13.0, h=3.6, n=3)
    loc.add('sunken_boat', x=-14.0, D=13.6)
    loc.add('bubble_stream', x=-7.0, D=12.6)
    loc.add('bubble_stream', x=10.0, D=13.0)
    return loc


def kelp_forest(s, t0, seed=2109):
    loc = s.location(t0, name='kelp forest', sky='sunset', ground='seabed', seed=seed, far_trees=False)
    loc.current = [(TG + 12.0, TG + 26.0, 1)]
    loc.add('kelp', x0=-14.0, x1=-4.0, D=12.4, n=12, h=5.0, current=[(TG + 12.0, TG + 26.0, 1)])
    loc.add('kelp', x0=-6.0, x1=4.0, D=10.9, n=9, h=4.6, current=[(TG + 12.0, TG + 26.0, 1)],
            tangle=(TG + 3.0, TG + 9.6, -1.6, 1.3))
    loc.add('kelp', x0=6.0, x1=16.0, D=13.0, n=10, h=5.2, current=[(TG + 12.0, TG + 26.0, 1)])
    loc.add('jellyfish', x=8.0, D=12.0, h=3.4, n=4, glow=True)
    loc.add('reef_coral', x=10.6, D=10.6, form=1, col=(220, 120, 120), scale=1.0)
    loc.add('bubble_stream', x=-10.0, D=12.0)
    return loc


def island(s, t0, seed=2110):
    loc = s.location(t0, name='coconut island night', sky='night', ground='sand', seed=seed, far_trees=False, mountains='green',
                     fireflies=False)
    loc.add('river', D0=12.0, D1=60.0, flow=0.6)
    loc.add('palm', x=-11.0, D=9.8, bend=1.0)
    loc.add('palm', x=11.6, D=10.0, bend=-1.0)
    loc.add('lights', points=[(-10.0, 9.4), (-4.0, 10.6), (4.0, 10.6), (10.0, 9.4)], glow=0.25)
    loc.add('drums', x=6.6, D=8.6)
    loc.add('stilt_hut', x=-16.0, D=15.0, lit=True)
    return loc


# ============================================================================= A: the beach (hook)
def part_a(s, H, T, C):
    t = TA
    beach(s, t)
    music(s, t, 'calypso', key=0)
    s.title_card(t + 0.4, t + 4.0, 'Jungle Tales', "The Hippo Who Couldn't Swim")
    # shot 1: WHERE + WHO - big Momo sprints across the sand towards the sea (Turtle watches from his rock)
    place(H, t, -9.6, 8.6)
    place(T, t, 5.4, 8.8)
    T.face(t, -0.6)
    F(H, t, 'grin', 'wide', 'up')
    H.sprint(t, t + 2.6, (-1.2, 10.4))
    R(s, t, -11.4, 1.6, 8.8, -0.6, 3.8, move=2.0)
    # big leap - SPLASH into the sea - GLUG GLUG - only bubbles
    H.leap(t + 2.6, t + 3.4, (0.4, 12.6), 1.1)
    wet(H, t + 3.0, t + 12.0)
    R(s, t + 2.6, -4.6, 6.6, 11.0, -0.6, 3.6)
    glug(s, H, t + 3.4, 0.4, 12.6, under=5.4)
    F(T, t + 3.6, 'wow', 'wide', 'up', '!', 1.2)
    T.walk(t + 4.4, t + 7.6, (2.4, 10.4))
    S(s, t + 5.0, ['turtle'], 'full')
    R(s, t + 6.6, -2.6, 4.4, 11.4, -0.4, 2.6)
    # Momo walks back OUT of the sea - seaweed on his head, embarrassed grin
    place(H, t + 8.8, 0.4, 12.8)
    H.mode(t + 8.8, t + 10.6, 'swim')
    H.walk(t + 8.8, t + 11.2, (0.8, 10.2))
    s.on_actor('seaweed_hat', t + 8.8, TFL, H, dh=1.78, scale=2.0)
    s.on_actor('seaweed_hat', TA2, TA2 + 26.2, H, dh=1.78, scale=2.0)
    s.on_actor('seaweed_hat', TA2 + 30.2, TB, H, dh=1.78, scale=2.0)
    F(H, t + 10.8, 'grin', 'closed', 'sad', 'sweat', 1.4)
    for k in range(3):
        s.sfx(t + 11.0 + k * 0.4, 'drip', 0.6)
    S(s, t + 9.4, ['hippo'], 'full')
    # Turtle brings a swim ring... too tight - POP!
    T.hold(t + 11.6, t + 13.2, 'swim_ring', 'R')
    T.gesture(t + 11.6, t + 13.2, 'offer')
    T.walk(t + 11.6, t + 12.8, (1.8, 9.9))
    S(s, t + 11.6, ['hippo', 'turtle'], 'full')
    s.on_actor('swim_ring', t + 13.2, t + 15.0, H, dh=0.95, scale=2.0)
    H.mode(t + 13.4, t + 15.0, 'tremble')
    F(H, t + 13.4, 'wavy', 'wide', 'up')
    s.sfx(t + 13.4, 'stretch', 0.7)
    S(s, t + 13.2, ['hippo'], 'medium')
    s.spin_drop('swim_ring', t + 15.0, t + 15.9, (0.8, 10.1, 1.0), (2.6, 10.0, 0.0), arc=1.2, scale=2.0, var=1, stay=8.0)
    s.sfx(t + 15.0, 'pop', 1.0)
    H.squash(t + 15.0, 1.12, 0.25)
    F(H, t + 15.0, 'o', 'wide', 'up', '!', 0.9)
    T.gesture(t + 16.0, t + 17.0, 'facepalm')
    # a bottle floats in... a message: MOON PARTY on COCONUT ISLAND - tonight! (the goal picture)
    music(s, t + 16.4, 'calypso', lead='glass', drums='calypso', key=3)
    s.float_item('bottle', t + 15.4, t + 18.4, (6.0, 15.0), (2.8, 11.5), scale=2.2)
    s.prop('bottle', t + 18.4, t + 19.0, 2.8, 11.0, 0.0, scale=2.2)
    s.sfx(t + 16.0, 'wave', 0.5)
    R(s, t + 16.6, -1.0, 6.6, 10.6, -0.4, 2.8)
    T.walk(t + 17.6, t + 18.8, (2.8, 10.6))
    T.hold(t + 19.0, t + 19.8, 'bottle', 'R')
    s.sfx(t + 19.8, 'pop', 0.7)
    T.hold(t + 19.8, TA2 + 14.0, 'party_poster', 'R')
    T.gesture(t + 19.9, t + 22.6, 'hold_up')
    S(s, t + 19.6, ['turtle'], 'close', dy=-0.1, zoom=1.2)
    s.sfx(t + 20.0, 'ding', 0.9)
    F(T, t + 20.2, 'grin', 'heart', 'up', 'sparkle', 1.2)
    # ...the island is FAR across the sea
    R(s, t + 22.6, 2.0, 16.0, 26.0, -0.5, 4.0)
    s.sfx(t + 22.8, 'gulls', 0.5)
    dip(s, TFL)


def part_flash(s, H):
    t = TFL
    flash_sea(s, t)
    music(s, t, 'deepsea', key=0)
    place(H, t, -5.0, 9.4)
    H.walk(t, t + 3.0, (-1.0, 9.6))
    F(H, t, 'grin', 'happy', 'up')
    s.on_actor('seaweed_hat', t, t + 3.0, H, dh=1.78, scale=2.0)
    R(s, t, -7.0, 3.6, 9.6, -0.4, 3.6)
    dip(s, TA2)


def part_a2(s, H, T, C):
    t = TA2
    beach(s, t, seed=2111)
    music(s, t, 'funky', lead='whistle', drums='calypso', key=-2)
    place(H, t, 0.8, 10.2)
    place(T, t, 2.8, 10.6)
    H.face(t, 0.4)
    # Momo looks at the far island... his smile drops
    F(H, t, 'grin', 'open', 'up')
    F(H, t + 1.2, 'frown', 'open', 'sad')
    S(s, t, ['hippo'], 'medium')
    # Turtle: 'just SWIM there!' - zooms through the water like a rocket and back
    T.gesture(t + 2.4, t + 3.4, 'point', at=(9.0, 40.0, 1.0))
    T.walk(t + 3.4, t + 4.6, (3.4, 11.6))
    swim(T, t + 4.6, t + 7.6, (9.0, 13.6), (5.0, 15.0), (2.6, 12.0), surface=True)
    wet(T, t + 3.6, t + 8.6)
    for k in range(3):
        s.prop('splash', t + 4.6 + k * 1.0, t + 5.3 + k * 1.0, [3.6, 8.6, 4.6][k], [11.8, 13.6, 14.8][k], 0.0, scale=1.4)
    s.sfx(t + 4.6, 'whoosh', 0.8)
    s.sfx(t + 5.6, 'splash', 0.5)
    R(s, t + 4.4, -2.0, 12.0, 13.0, -0.5, 3.4)
    T.walk(t + 7.8, t + 8.8, (2.4, 10.4))
    H.gesture(t + 8.0, t + 9.2, 'clap')
    F(H, t + 8.0, 'grin', 'happy', 'up')
    # ...but Momo can't swim
    F(H, t + 9.4, 'frown', 'cry', 'sad', 'sweat', 1.6)
    H.shake_head(t + 9.6, t + 10.8)
    S(s, t + 9.4, ['hippo'], 'close', dy=0.1)
    s.caption(t + 10.4, t + 13.6, 'The party is tonight... but Momo can\'t swim!')
    S(s, t + 10.6, ['hippo', 'turtle'], 'full')
    # flippers! he waddles... and trips flat on his face
    music(s, t + 13.8, 'silly', lead='whistle', drums='calypso', key=1)
    T.gesture(t + 13.8, t + 15.0, 'offer')
    s.on_actor('flippers', t + 15.0, t + 21.6, H, dh=0.02, scale=2.6, dD=-0.08)
    s.sfx(t + 15.0, 'pop', 0.4)
    H.waddle(t + 15.4, t + 18.0, (-3.0, 9.6))
    for k in range(4):
        s.sfx(t + 15.6 + k * 0.6, 'squelch', 0.5)
    F(H, t + 15.4, 'grin', 'open', 'up')
    S(s, t + 15.4, ['hippo'], 'full', move=0.8)
    H.fall(t + 18.0, 1.8)
    s.sfx(t + 18.2, 'thump', 1.0)
    s.shake(t + 18.2, 0.8, 0.3)
    T.laugh(t + 18.6, t + 20.2)
    # Pinchy pops out of the sand... SNIP! - Momo jumps up and leaps straight into the sea - GLUG again
    music(s, t + 20.4, 'chase', lead='whistle', drums='calypso', key=2, bpm=-12)
    place(C, t + 20.4, -4.8, 9.2)
    C.jump(t + 20.4, 0.4, 0.4)
    s.sfx(t + 20.4, 'bloop', 0.7)
    F(C, t + 20.6, 'smirk', 'open', 'sly')
    C.walk(t + 20.8, t + 22.2, (-3.6, 9.5))
    R(s, t + 20.4, -7.0, 0.0, 9.4, -0.4, 2.6)
    C.sp['pinch'] = [(t + 22.2, t + 23.0)]
    C.gesture(t + 22.2, t + 23.0, 'reach', at='hippo')
    s.sfx(t + 22.4, 'snip', 1.0)
    H.jump(t + 22.6, 1.2, 0.7)
    F(H, t + 22.6, 'wow', 'wide', 'up', '!', 1.0)
    s.sfx(t + 22.7, 'whoosh_up', 0.8)
    S(s, t + 22.4, ['hippo', 'pinchy'], 'full')
    H.sprint(t + 23.4, t + 25.4, (-2.0, 10.6))
    H.leap(t + 25.4, t + 26.2, (-1.6, 12.6), 1.0)
    wet(H, t + 25.6, t + 33.0)
    glug(s, H, t + 26.2, -1.6, 12.6, under=4.0)
    R(s, t + 24.0, -6.4, 3.6, 11.0, -0.4, 3.4)
    C.laugh(t + 26.4, t + 28.4)
    F(C, t + 26.4, 'laugh', 'happy', 'up')
    s.sfx(t + 26.6, 'giggle', 0.6)
    T.shake_head(t + 27.0, t + 28.4)
    F(T, t + 27.0, 'frown', 'angry', 'angry')
    place(H, t + 30.2, -1.6, 12.8)
    H.mode(t + 30.2, t + 31.8, 'swim')
    H.walk(t + 30.2, t + 32.6, (-1.0, 10.0))
    F(H, t + 31.0, 'frown', 'open', 'sad')
    S(s, t + 30.4, ['hippo'], 'full')
    C.walk(t + 29.0, t + 30.6, (-8.0, 9.0))
    C.hide(t + 30.6, TB)
    # Turtle doesn't give up: 'let's practise over there!' - off along the coast
    music(s, t + 32.4, 'peekaboo', lead='whistle', drums='calypso', key=-1)
    T.walk(t + 31.0, t + 32.4, (0.6, 10.2))
    T.gesture(t + 32.6, t + 34.2, 'point', at='right')
    F(T, t + 32.6, 'grin', 'wide', 'up', 'idea', 1.2)
    s.sfx(t + 32.6, 'ding', 0.7)
    S(s, t + 32.6, ['turtle', 'hippo'], 'full')
    H.walk(t + 34.6, TB - 0.6, (16.0, 9.6))
    T.walk(t + 34.4, TB - 0.6, (13.6, 9.4))
    F(H, t + 35.0, 'smile', 'open', 'up')
    S(s, t + 34.8, ['hippo', 'turtle'], 'full', move=1.4)
    dip(s, TB)


# ============================================================================= B: tide pools
def part_b(s, H, T, C):
    t = TB
    tide_pools(s, t)
    music(s, t, 'silly', lead='glass', drums='calypso', key=0)
    place(H, t, -9.0, 8.8)
    place(T, t, -7.4, 8.4)
    H.hold(t, t + 4.6, 'beach_ball', 'L')
    H.hold(t, t + 4.6, 'beach_ball', 'R')
    H.walk(t, t + 3.4, (-2.6, 8.6))
    T.walk(t, t + 3.6, (-1.0, 8.2))
    S(s, t, ['hippo', 'turtle'], 'full', move=1.0)
    # tie the beach balls all around his tummy
    H.face(t + 3.6, 0.0)
    T.gesture(t + 4.0, t + 6.4, 'lift')
    s.sfx(t + 4.6, 'pop', 0.4)
    s.sfx(t + 5.2, 'pop', 0.4)
    balls = [(-0.75, -0.05), (0.75, -0.05), (-0.35, -0.12), (0.35, -0.12)]
    for i, (dx, dD) in enumerate(balls):
        s.on_actor('beach_ball', t + 4.6 + i * 0.3, t + 16.0 + i * 0.9, H, dh=0.45, dx=dx, dD=dD, scale=1.5)
    F(H, t + 6.6, 'grin', 'happy', 'up', 'sparkle', 1.0)
    S(s, t + 4.6, ['hippo'], 'full')
    # into the tide pool... he FLOATS!
    H.walk(t + 7.2, t + 8.8, (-0.2, 9.8))
    H.mode(t + 8.8, t + 22.0, 'swim')
    wet(H, t + 8.4, t + 29.0)
    s.prop('splash', t + 8.8, t + 9.6, -0.2, 9.8, 0.0, scale=2.0)
    s.sfx(t + 8.8, 'splash', 0.8)
    H.rise(t + 9.0, t + 10.0, 0.0, 0.35)
    F(H, t + 10.0, 'grin', 'wide', 'up', '!', 1.0)
    H.gesture(t + 10.4, t + 12.0, 'thumbs_up')
    T.gesture(t + 10.4, t + 12.0, 'cheer')
    s.sfx(t + 10.4, 'tada', 0.7)
    R(s, t + 8.6, -4.6, 4.6, 9.4, -0.5, 3.4)
    # Pinchy sneaks along the rocks... SNIP - POP! SNIP - POP! SNIP - POP! SNIP - POP!
    music(s, t + 12.4, 'sneaky', lead='whistle', drums='waves', key=-3)
    place(C, t + 12.4, 4.6, 9.0)
    C.tiptoe(t + 12.4, t + 15.6, (1.8, 9.0))
    F(C, t + 12.6, 'smirk', 'open', 'sly')
    S(s, t + 12.6, ['pinchy'], 'full')
    C.sp['pinch'] = [(t + 15.8, t + 19.6)]
    for i in range(4):
        tp = t + 16.0 + i * 0.9
        s.sfx(tp - 0.1, 'snip', 0.8)
        s.sfx(tp, 'pop', 1.0)
        s.prop('swim_ring', tp, tp + 0.4, -0.2 + balls[i][0], 9.7, 0.8, scale=1.4, var=1)
        H.squash(tp, 0.9, 0.15)
    R(s, t + 15.8, -3.6, 4.0, 9.6, -0.5, 3.0)
    H.rise(t + 19.4, t + 20.0, 0.35, 0.0)
    F(H, t + 19.0, 'wow', 'wide', 'up', 'sweat', 1.2)
    glug(s, H, t + 20.2, -0.2, 9.8, under=2.6)
    place(H, t + 22.8, -0.2, 9.8)
    H.mode(t + 22.8, t + 26.0, 'swim')
    s.on_actor('shell', t + 22.8, t + 26.6, H, dh=1.6, dx=0.25, scale=2.2)
    s.on_actor('shell', t + 26.6, t + 40.0, H, dh=1.82, dx=0.25, scale=2.2)
    F(H, t + 23.0, 'wavy', 'open', 'sad')
    S(s, t + 22.8, ['hippo'], 'medium')
    # Turtle scolds Pinchy - Pinchy sees Momo's sad face... and says sorry with a shell
    music(s, t + 25.6, 'dreamy', lead='whistle', drums='waves', key=2)
    T.walk(t + 24.0, t + 26.0, (1.0, 8.6))
    T.face(t + 26.0, 1.0)
    T.gesture(t + 26.0, t + 28.0, 'stop')
    F(T, t + 26.0, 'frown', 'angry', 'angry', 'anger', 1.2)
    C.face(t + 26.2, -1.0)
    F(C, t + 26.6, 'frown', 'open', 'sad')
    S(s, t + 26.0, ['turtle', 'pinchy'], 'full')
    H.walk(t + 26.6, t + 28.4, (-2.0, 8.8))
    C.look_at(t + 28.4, t + 30.4, 'hippo')
    F(C, t + 29.0, 'frown', 'cry', 'sad')
    C.walk(t + 30.4, t + 32.0, (-1.0, 8.6))
    C.hold(t + 32.0, t + 34.0, 'shell', 'R')
    C.gesture(t + 32.0, t + 34.0, 'offer')
    F(C, t + 32.0, 'innocent', 'open', 'sad')
    R(s, t + 30.6, -4.0, 1.6, 8.7, -0.4, 2.6)
    H.gesture(t + 34.0, t + 35.4, 'reach', at='pinchy')
    F(H, t + 34.4, 'grin', 'happy', 'up', 'heart', 1.2)
    H.hold(t + 34.0, t + 40.0, 'shell', 'R')
    s.sfx(t + 34.4, 'aww', 0.5)
    F(C, t + 35.0, 'grin', 'happy', 'up')
    C.dance(t + 35.4, t + 37.0, 'hop')
    S(s, t + 34.0, ['hippo', 'pinchy'], 'medium')
    # Pinchy joins the team: hops onto Turtle's shell
    C.leap(t + 37.4, t + 38.2, (1.0, 8.55), 0.8)
    ride(C, t + 38.2, TD - 2.0, T, dx=0.0, dD=-0.04, h=1.0, sit=False)
    s.sfx(t + 38.2, 'boing', 0.5)
    T.gesture(t + 38.8, t + 40.0, 'thumbs_up')
    F(T, t + 38.8, 'grin', 'happy', 'up')
    S(s, t + 38.0, ['turtle', 'pinchy'], 'full')
    # Where is the way to the island? Turtle points UP the mountain: let's look from the top!
    music(s, t + 40.4, 'adventure', lead='whistle', drums='calypso', key=4)
    R(s, t + 40.4, -12.0, 2.0, 18.0, -0.4, 5.0)
    T.gesture(t + 42.4, t + 44.2, 'point', at='up')
    F(T, t + 42.4, 'grin', 'wide', 'up', 'idea', 1.2)
    S(s, t + 42.4, ['turtle', 'hippo'], 'full')
    F(H, t + 44.4, 'wow', 'wide', 'up', 'sweat', 1.2)
    H.walk(t + 45.6, TC - 0.6, (14.0, 9.0))
    T.walk(t + 45.2, TC - 0.6, (12.0, 8.8))
    S(s, t + 45.6, ['hippo', 'turtle'], 'full', move=1.4)
    dip(s, TC)


# ============================================================================= C: mountain trail + lookout
def part_c(s, H, T, C):
    t = TC
    mountain_trail(s, t)
    music(s, t, 'heroic', lead='whistle', drums='calypso', key=-2)
    # Momo carries the tower up the trail: Turtle on his back, Pinchy on Turtle
    place(H, t, -14.0, 8.5)
    place(T, t, -14.0, 8.4)
    ride(T, t, t + 18.0, H, dx=0.0, dD=0.08, h=1.45, sit=True)
    T.gesture(t, t + 18.0, 'cheer')
    F(T, t, 'grin', 'happy', 'up')
    H.walk(t, t + 9.0, (-2.0, 9.0))
    F(H, t, 'grin', 'open', 'up')
    for k in range(9):
        s.sfx(t + 0.4 + k * 1.0, 'step_heavy', 0.5)
    S(s, t, ['hippo'], 'full', move=1.6)
    F(H, t + 6.0, 'flat', 'open', 'sad', 'sweat', 2.0)
    s.sfx(t + 7.0, 'inhale', 0.5)
    R(s, t + 9.0, -6.0, 4.0, 9.4, -0.5, 4.0)
    H.walk(t + 10.0, t + 17.0, (8.0, 8.8), (14.0, 9.2))
    S(s, t + 10.0, ['hippo'], 'full', move=1.4)
    dip(s, TC2)
    # --- the LOOKOUT peak: the sea far below... the island is SO far
    t = TC2
    lookout(s, t)
    music(s, t, 'dreamy', lead='whistle', drums='snaps', key=-4)
    place(H, t, -3.0, 9.4)
    place(T, t, -1.0, 9.0)
    for a in (H, T):
        a.face(t, 0.0, back=True)
    R(s, t, -8.0, 10.0, 12.0, -0.5, 6.0)
    s.sfx(t + 0.4, 'wind', 0.6)
    s.sfx(t + 1.2, 'gulls', 0.4)
    R(s, t + 3.2, 0.0, 12.0, 30.0, -0.4, 4.0)
    for a in (H, T):
        a.face(t + 6.0, 0.0)
    F(H, t + 6.2, 'frown', 'open', 'sad')
    S(s, t + 6.0, ['hippo'], 'close', dy=0.1)
    # Turtle spots the fishing village with boats far below - a BOAT!
    F(T, t + 9.0, 'wow', 'wide', 'up', 'idea', 1.2)
    s.sfx(t + 9.0, 'ding', 0.9)
    T.gesture(t + 9.4, t + 11.0, 'point', at=(-12.0, 35.0, 1.0))
    S(s, t + 9.0, ['turtle'], 'medium')
    R(s, t + 11.0, -18.0, -6.0, 32.0, -0.4, 3.0)
    s.caption(t + 11.2, t + 13.6, 'A boat!')
    H.jump(t + 14.0, 0.6, 0.55)
    F(H, t + 14.0, 'grin', 'wide', 'up')
    s.sfx(t + 14.2, 'boing', 0.5)
    S(s, t + 13.8, ['hippo', 'turtle'], 'full')
    # down the mountain: Turtle shell-sleds (spinning on his shell), Momo runs after him and tumbles
    music(s, t + 16.0, 'chase', lead='glass', drums='calypso', key=1)
    C.attach[-1] = C.attach[-1][:1] + (t + 16.4,) + C.attach[-1][2:]
    T.mode(t + 16.6, t + 21.0, 'spin', turns=6)
    T.slide(t + 16.6, t + 21.0, (14.0, 9.0))
    s.sfx(t + 16.6, 'slide_down', 0.8)
    s.sfx(t + 17.6, 'whoosh', 0.6)
    F(T, t + 16.6, 'laugh', 'happy', 'up')
    hop_off(C, t + 16.4, T, h=1.0)
    C.rise(t + 16.4, t + 16.8, 1.0, 0.0)
    C.walk(t + 16.8, t + 21.0, (12.4, 8.6))
    S(s, t + 16.6, ['turtle'], 'full', move=0.8)
    H.sprint(t + 18.0, t + 21.6, (11.0, 9.2))
    H.fall(t + 21.6, 1.8)
    s.sfx(t + 21.8, 'thump', 1.0)
    s.shake(t + 21.8, 0.9, 0.3)
    R(s, t + 20.4, 7.0, 16.0, 9.0, -0.5, 3.4)
    F(H, t + 23.8, 'laugh', 'happy', 'up')
    s.sfx(t + 24.0, 'laugh', 0.4)
    H.walk(t + 25.0, TD - 0.6, (24.0, 9.4))
    T.walk(t + 25.0, TD - 0.6, (22.0, 9.2))
    C.walk(t + 25.0, TD - 0.6, (23.0, 8.8))
    S(s, t + 25.2, ['hippo', 'turtle'], 'full', move=1.4)
    dip(s, TD)


# ============================================================================= D: fishing village
def part_d(s, H, T, C, W):
    t = TD
    village(s, t, boat_sink=TD + 22.6)
    music(s, t, 'funky', lead='glass', drums='calypso', key=-1)
    place(W, t, 0.6, JD - 0.05)
    W.face(t, 0.4)
    W.mode(t, t + 6.0, 'sit')
    W.hold(t, t + 6.0, 'stick', 'R')
    F(W, t, 'flat', 'sleepy', 'flat')
    place(H, t, 14.0, 8.8)
    place(T, t, 12.6, 8.6)
    place(C, t, 13.4, 8.3)
    H.walk(t, t + 3.4, (4.4, 9.8))
    T.walk(t, t + 3.6, (6.0, 9.6))
    C.walk(t, t + 3.6, (5.2, 9.2))
    R(s, t, -4.0, 14.0, 11.0, -0.5, 4.0, move=2.0)
    # Turtle shows the poster to grumpy Wally - Wally laughs: a HIPPO in my little boat?!
    T.hold(t + 4.0, t + 7.0, 'party_poster', 'R')
    T.gesture(t + 4.0, t + 7.0, 'hold_up')
    W.walk(t + 6.2, t + 7.4, (1.4, JD - 0.05))
    W.face(t + 7.4, 0.6)
    F(W, t + 6.2, 'o', 'wide', 'up', '?', 1.0)
    S(s, t + 4.0, ['walrus', 'turtle'], 'full')
    W.laugh(t + 8.0, t + 9.6)
    F(W, t + 8.0, 'laugh', 'happy', 'up')
    s.sfx(t + 8.1, 'laugh', 0.5)
    W.gesture(t + 9.8, t + 11.0, 'point', at='hippo')
    F(H, t + 10.0, 'frown', 'open', 'sad')
    S(s, t + 9.8, ['walrus', 'hippo'], 'full')
    # ...ok, ok - he waves them on and hops into his rowboat
    W.gesture(t + 11.4, t + 12.6, 'come_here')
    F(W, t + 11.4, 'smile', 'open', 'up')
    W.leap(t + 13.0, t + 13.8, (3.2, 12.75), 0.6)
    wet(W, t + 13.0, t + 40.0)
    W.no_shadow(t + 13.8, t + 30.0)
    W.mode(t + 13.8, t + 22.6, 'sit')
    s.sfx(t + 13.8, 'thump', 0.5)
    s.sfx(t + 14.0, 'wave', 0.5)
    R(s, t + 12.8, -1.0, 7.6, 12.0, -0.5, 3.4)
    # Momo walks along the jetty... steps into the boat... it goes DOWN - GLUG
    H.walk(t + 14.0, t + 17.4, (1.0, 10.6), (1.1, JD - 0.05))
    for k in range(5):
        s.sfx(t + 14.4 + k * 0.6, 'stair', 0.4)
    S(s, t + 14.0, ['hippo'], 'full', move=0.8)
    H.face(t + 17.6, 0.6)
    F(H, t + 17.8, 'grin', 'open', 'up')
    H.leap(t + 20.4, t + 21.4, (3.2, 12.8), 0.5)
    wet(H, t + 20.6, t + 34.0)
    s.sfx(t + 21.4, 'thump', 0.9)
    F(W, t + 21.4, 'wow', 'wide', 'up', '!', 1.0)
    R(s, t + 19.8, -0.6, 7.0, 12.2, -0.5, 3.4)
    s.sfx(t + 22.0, 'creak', 0.9)
    W.mode(t + 22.6, t + 32.0, 'swim')
    W.slide(t + 22.6, t + 26.0, (5.6, 12.6))
    glug(s, H, t + 22.8, 3.2, 12.8, under=6.0)
    s.sfx(t + 23.0, 'splash', 0.8)
    F(W, t + 23.0, 'wavy', 'wide', 'up', 'sweat', 1.4)
    for a in (T, C):
        F(a, t + 22.8, 'wow', 'wide', 'up', '!', 1.0)
    R(s, t + 22.6, -0.6, 8.6, 12.2, -0.5, 3.4)
    S(s, t + 25.0, ['walrus'], 'full')
    # Wally climbs out, dripping - glares... then can't help laughing
    W.slide(t + 26.4, t + 28.0, (1.2, JD - 0.05))
    W.rise(t + 26.4, t + 28.0, 0.0, 0.0)
    W.mode(t + 28.0, t + 29.6, 'shiver')
    F(W, t + 28.0, 'frown', 'angry', 'angry', 'anger', 1.0)
    place(H, t + 28.8, 6.0, 12.8)
    H.mode(t + 28.8, t + 30.8, 'swim')
    H.walk(t + 28.8, t + 31.6, (6.4, 10.4))
    F(H, t + 30.4, 'innocent', 'closed', 'sad', 'sweat', 1.2)
    S(s, t + 29.0, ['hippo', 'walrus'], 'full')
    W.laugh(t + 31.0, t + 32.6)
    F(W, t + 31.0, 'laugh', 'happy', 'up')
    s.sfx(t + 31.1, 'laugh', 0.4)
    # plan B: a BANANA RAFT (Wally's banana crates)
    music(s, t + 33.0, 'carnival', lead='whistle', drums='waves', key=2)
    W.walk(t + 33.0, t + 35.0, (-2.0, JD - 0.05))
    T.walk(t + 32.6, t + 34.0, (5.0, 10.0))
    s.prop('banana_raft', t + 34.4, t + 38.6, 5.4, 10.6, 0.0, scale=1.9)
    T.gesture(t + 34.4, t + 36.0, 'lift')
    C.gesture(t + 34.4, t + 36.0, 'clap')
    s.sfx(t + 34.6, 'rustle', 0.7)
    s.sfx(t + 35.2, 'knock', 0.5)
    F(H, t + 36.0, 'grin', 'happy', 'up', 'idea', 1.0)
    S(s, t + 34.4, ['turtle', 'hippo'], 'full')
    # Momo pushes the raft into the water, climbs on, paddles... it sinks slowly under him - GLUG
    wet(H, t + 37.6, t + 52.0)
    raft = s.extra('human', 5.4, 10.6, react=False)
    raft.hide(0.0, 1e9)
    raft.slide(t + 38.6, t + 44.0, (5.8, 13.6))
    raft.rise(t + 41.2, t + 43.6, 0.0, -0.9)
    s.on_actor('banana_raft', t + 38.6, t + 43.6, raft, dh=0.0, scale=1.9, dD=0.02)
    H.walk(t + 37.0, t + 38.6, (5.4, 10.5))
    ride(H, t + 38.6, t + 43.6, raft, dx=0.0, dD=-0.05, h=0.12, sit=True)
    H.gesture(t + 39.0, t + 41.0, 'drum')
    F(H, t + 39.0, 'grin', 'wide', 'up')
    s.sfx(t + 39.2, 'splash', 0.5)
    R(s, t + 38.6, 1.6, 10.0, 12.6, -0.6, 3.2)
    F(H, t + 41.6, 'wow', 'wide', 'up', 'sweat', 1.4)
    s.sfx(t + 41.8, 'squelch', 0.8)
    s.sfx(t + 42.4, 'squelch', 0.8)
    hop_off(H, t + 43.6, raft, h=0.0)
    glug(s, H, t + 43.8, 5.8, 13.6, under=4.6)
    s.float_item('banana_raft', t + 44.0, t + 50.0, (5.8, 13.6), (9.0, 14.0), scale=2.2, h=-0.02)
    S(s, t + 44.0, ['turtle'], 'full')
    # he walks out again... and sits sad at the end of the jetty in the afternoon sun
    music(s, t + 48.0, 'sad', lead='glass', key=-2)
    place(H, t + 48.4, 5.8, 13.6)
    H.mode(t + 48.4, t + 51.0, 'swim')
    H.walk(t + 48.4, t + 51.8, (4.6, 10.4))
    footprints_t = t + 52.0
    H.walk(t + 52.2, t + 54.6, (1.0, 10.6), (0.6, JD - 0.05))
    H.face(t + 54.6, 0.0, back=True)
    H.mode(t + 55.0, t + 64.0, 'sit')
    F(H, t + 52.0, 'frown', 'cry', 'sad')
    S(s, t + 49.0, ['hippo'], 'full', move=0.8)
    T.walk(t + 52.8, t + 55.6, (2.2, 10.6))
    C.walk(t + 53.0, t + 56.0, (3.0, 10.2))
    R(s, t + 55.2, -2.0, 6.0, 11.0, -0.4, 3.0)
    # Turtle looks down: Momo's wet FOOTPRINTS - coming OUT of the sea. He never swam... he WALKED!
    s.sfx(t + 57.6, 'sparkle', 0.7)
    T.look_at(t + 57.0, t + 59.4, (5.0, 11.0, 0.0))
    R(s, t + 57.4, 2.2, 7.6, 10.8, -0.3, 1.4)
    F(T, t + 59.6, 'wow', 'wide', 'up', 'idea', 1.6)
    s.sfx(t + 59.6, 'ding', 1.0)
    S(s, t + 59.6, ['turtle'], 'close', dy=0.1)
    music(s, t + 61.0, 'funky', lead='glass', drums='snaps', key=4)
    T.walk(t + 61.0, t + 62.8, (1.6, 10.8))
    T.gesture(t + 63.0, t + 65.0, 'point', at=(5.0, 11.0, 0.0))
    H.face(t + 63.4, 0.4)
    H.mode(t + 64.0, t + 64.1, 'sit')
    F(H, t + 64.0, 'o', 'wide', 'up', '?', 1.0)
    S(s, t + 63.0, ['turtle', 'hippo'], 'full')
    # Momo isn't sure... Wally points to the calm mountain lake: practise there first!
    W.walk(t + 64.0, t + 66.0, (-1.4, JD - 0.05))
    W.gesture(t + 66.2, t + 68.0, 'point', at='up')
    F(W, t + 66.2, 'smile', 'open', 'up')
    F(H, t + 68.2, 'grin', 'wide', 'up')
    H.nod(t + 68.4, t + 69.6)
    S(s, t + 66.0, ['walrus', 'hippo'], 'full')
    H.walk(t + 69.6, TE - 0.6, (1.0, 10.6), (14.0, 9.8))
    T.walk(t + 69.4, TE - 0.6, (8.6, 9.0), (12.4, 9.4))
    C.walk(t + 69.6, TE - 0.6, (8.0, 8.8), (13.2, 9.0))
    S(s, t + 69.6, ['hippo', 'turtle'], 'full', move=1.0)
    return footprints_t


# ============================================================================= E: mountain lake practice
def part_e(s, H, T, C):
    t = TE
    mountain_lake(s, t)
    music(s, t, 'adventure', lead='glass', drums='snaps', key=-2)
    lx, lD, lr, lrd = LAKE
    place(H, t, lx - lr - 2.6, lD - 1.4)
    place(T, t, lx - lr - 1.0, lD - 1.8)
    place(C, t, lx - lr - 0.4, lD - 2.0)
    H.walk(t, t + 2.4, (lx - lr - 0.8, lD))
    T.walk(t, t + 2.6, (lx - lr + 0.4, lD - 1.6))
    S(s, t, ['hippo', 'turtle'], 'full')
    # Turtle shows: a BIG breath... cheeks full
    T.face(t + 2.8, -0.8)
    s.sfx(t + 3.0, 'inhale', 0.7)
    F(T, t + 3.0, 'o', 'closed', 'up')
    T.squash(t + 3.4, 1.1, 0.6)
    S(s, t + 2.8, ['turtle'], 'medium')
    H.face(t + 4.6, 0.4)
    s.sfx(t + 4.8, 'inhale', 1.0)
    F(H, t + 4.8, 'o', 'closed', 'up')
    H.squash(t + 5.4, 1.15, 0.8)
    S(s, t + 4.8, ['hippo'], 'close', dy=0.05)
    # he walks into the lake... and down under the water
    H.walk(t + 7.0, t + 8.6, (lx - lr + 0.6, lD))
    H.mode(t + 7.6, t + 8.8, 'swim')
    wet(H, t + 7.0, t + 26.0)
    s.prop('splash', t + 8.6, t + 9.4, lx - lr + 0.6, lD, 0.0, scale=2.2)
    s.sfx(t + 8.6, 'splash', 0.8)
    s.sfx(t + 8.8, 'blub', 0.7)
    H.hide(t + 8.8, t + 19.6)
    R(s, t + 6.8, lx - lr - 3.0, lx + 1.0, lD, -0.5, 3.4)
    # a bubble trail moves across the lake... Turtle swims along on top
    bubble_trail(s, t + 9.2, t + 19.2, (lx - lr + 0.8, lD), (lx + lr - 0.8, lD))
    T.walk(t + 8.6, t + 9.4, (lx - lr + 0.4, lD - 0.8))
    T.mode(t + 9.4, t + 20.0, 'swim')
    T.slide(t + 9.4, t + 19.4, (lx + lr - 0.6, lD - 0.8))
    wet(T, t + 9.0, t + 21.0)
    for k in range(4):
        s.sfx(t + 10.0 + k * 2.2, 'blub', 0.5)
    R(s, t + 9.6, lx - lr - 1.0, lx + lr + 1.0, lD, -0.5, 3.6, move=1.0)
    # half way: a periscope peek - ears + eyes pop up, look around, BLINK, back down
    s.prop('hippo_peek', t + 13.4, t + 15.4, lx - 0.2, lD + 0.1, 0.0, scale=1.8)
    s.sfx(t + 13.4, 'bloop', 0.7)
    s.sfx(t + 15.4, 'blub', 0.6)
    R(s, t + 13.2, lx - 2.6, lx + 2.2, lD, -0.3, 1.6)
    C.walk(t + 12.0, t + 18.0, (lx + lr + 1.6, lD - 1.6))
    S(s, t + 15.8, ['turtle'], 'full')
    # ...and Momo WALKS OUT on the other side! YES!
    place(H, t + 19.6, lx + lr - 0.6, lD)
    H.mode(t + 19.6, t + 20.6, 'swim')
    H.walk(t + 19.6, t + 21.4, (lx + lr + 1.4, lD - 1.2))
    s.sfx(t + 19.7, 'splash', 0.7)
    F(H, t + 20.6, 'grin', 'wide', 'up', '!', 1.0)
    H.gesture(t + 21.6, t + 23.6, 'cheer')
    H.jump(t + 21.8, 0.7, 0.6)
    s.sfx(t + 21.9, 'tada', 0.9)
    s.sfx(t + 22.2, 'cheer', 0.6)
    T.walk(t + 20.0, t + 21.6, (lx + lr + 0.4, lD - 1.8))
    T.gesture(t + 22.0, t + 24.0, 'hug')
    C.dance(t + 22.0, t + 24.0, 'hop')
    F(T, t + 22.0, 'grin', 'happy', 'up', 'heart', 1.2)
    R(s, t + 19.4, lx + 0.6, lx + lr + 4.0, lD - 1.0, -0.5, 3.2)
    # mid-video SUBSCRIBE (calm, happy moment)
    s.subscribe(t + 25.0, 'hippo')
    music(s, t + 24.6, 'calypso', lead='whistle', drums='snaps', key=5)
    S(s, t + 24.6, ['hippo', 'turtle'], 'medium')
    # practice round 2: Pinchy rides on Momo's head; a big CANNONBALL in and a confident walk back
    C.leap(t + 27.0, t + 27.8, (lx + lr + 1.2, lD - 1.3), 0.9)
    ride(C, t + 27.8, t + 32.0, H, dx=0.0, dD=-0.05, h=1.66, sit=False)
    F(C, t + 28.0, 'grin', 'happy', 'up')
    s.sfx(t + 27.8, 'boing', 0.4)
    S(s, t + 27.4, ['hippo'], 'full')
    H.walk(t + 30.0, t + 31.0, (lx + lr - 0.4, lD))
    H.jump(t + 31.0, 0.8, 0.6)
    wet(H, t + 29.0, t + 44.0)
    hop_off(C, t + 32.0, H, h=1.66)
    C.hide(t + 32.0, t + 40.6)
    glug(s, H, t + 31.6, lx + lr - 0.6, lD, under=9.0)
    R(s, t + 30.4, lx + 0.6, lx + lr + 3.6, lD, -0.5, 3.4)
    bubble_trail(s, t + 32.4, t + 40.0, (lx + lr - 0.8, lD), (lx - lr + 0.8, lD))
    S(s, t + 33.0, ['turtle'], 'full')
    place(H, t + 40.6, lx - lr + 0.6, lD)
    place(C, t + 40.6, lx - lr + 0.6, lD)
    wet(C, t + 40.0, t + 42.0)
    ride(C, t + 40.6, t + 46.0, H, dx=0.0, dD=-0.05, h=1.66, sit=False)
    H.mode(t + 40.6, t + 41.6, 'swim')
    H.walk(t + 40.6, t + 42.6, (lx - lr - 1.6, lD - 1.0))
    F(H, t + 41.0, 'grin', 'happy', 'sly', 'sparkle', 1.2)
    F(C, t + 41.0, 'laugh', 'happy', 'up')
    s.sfx(t + 40.7, 'splash', 0.6)
    R(s, t + 40.4, lx - lr - 4.0, lx - 1.0, lD - 0.8, -0.5, 3.6)
    # the sun is going down - to the sea! the party starts at moonrise
    s.caption(t + 43.4, t + 46.4, 'The sun is going down... to the sea!')
    T.walk(t + 41.0, t + 44.0, (lx - lr - 3.0, lD - 1.8))
    H.walk(t + 46.0, TF - 0.6, (-18.0, lD - 1.6))
    T.walk(t + 46.2, TF - 0.6, (-17.0, lD - 2.2))
    hop_off(C, t + 46.0, H, h=1.66)
    C.rise(t + 46.0, t + 46.4, 1.8, 0.0)
    C.walk(t + 46.4, TF - 0.6, (-16.0, lD - 2.4))
    S(s, t + 46.0, ['hippo', 'turtle'], 'full', move=1.4)
    dip(s, TF)


# ============================================================================= F: under the sea - the reef
def part_f(s, H, T, C, O):
    t = TF
    reef(s, t)
    music(s, t, 'deepsea', key=0)
    place(H, t, -12.0, 9.6)
    place(T, t, -10.6, 9.4, 1.6)
    place(C, t, -12.0, 9.6)
    ride(C, t, t + 40.0, H, dx=0.0, dD=-0.05, h=1.66, sit=False)
    T.mode(t, t + 60.0, 'float')
    T.no_shadow(t, t + 60.0)
    # Momo walks on the sea floor; the fish school parts around him; Turtle swims above
    H.walk(t, t + 7.0, (0.0, 9.8))
    T.slide(t, t + 7.0, (1.6, 9.6))
    F(H, t, 'grin', 'wide', 'up')
    for k in range(6):
        s.sfx(t + 0.6 + k * 1.2, 'blub', 0.4)
    R(s, t, -14.0, 2.0, 10.0, -0.5, 5.0, move=6.0)
    S(s, t + 4.0, ['hippo'], 'full', move=1.0)
    F(H, t + 7.2, 'grin', 'heart', 'up', 'heart', 1.4)
    s.sfx(t + 7.4, 'sparkle', 0.7)
    S(s, t + 7.2, ['hippo'], 'close', dy=0.05)
    # a jellyfish drifts by and tickles Momo's nose - giggle bubbles
    H.walk(t + 10.0, t + 13.0, (3.6, 10.2))
    T.slide(t + 10.0, t + 13.0, (5.0, 9.8))
    F(H, t + 13.4, 'laugh', 'happy', 'up')
    H.laugh(t + 13.4, t + 15.0)
    s.sfx(t + 13.5, 'giggle', 0.7)
    bubbles(s, t + 13.5, t + 15.2, 3.7, 9.9, h=1.6, scale=1.2)
    R(s, t + 12.6, 0.6, 7.6, 10.4, -0.5, 4.4)
    # BOO! Inky shoots out from behind the coral with a puff of ink - Momo jumps (slow-motion under water)
    music(s, t + 16.0, 'silly', lead='glass', drums='waves', key=3)
    place(O, t, 8.0, 10.95)
    O.hide(0.0, t + 16.4)
    O.walk(t + 16.4, t + 17.0, (6.8, 10.95), (6.6, 10.0))
    O.sp['ink'] = [(t + 16.6, t + 18.4)]
    O.gesture(t + 16.4, t + 17.6, 'arms_up')
    F(O, t + 16.4, 'grin', 'wide', 'up')
    s.sfx(t + 16.5, 'bloop', 0.9)
    s.sfx(t + 16.7, 'whoosh', 0.6)
    H.jump(t + 16.8, 1.0, 1.4)
    F(H, t + 16.8, 'wow', 'wide', 'up', '!', 1.2)
    F(T, t + 16.8, 'wow', 'wide', 'up')
    R(s, t + 16.2, 2.0, 10.6, 10.4, -0.5, 4.0)
    O.laugh(t + 18.6, t + 20.2)
    F(O, t + 18.6, 'laugh', 'happy', 'up')
    s.sfx(t + 18.7, 'giggle', 0.6)
    O.gesture(t + 20.4, t + 21.8, 'wave_both')
    F(H, t + 20.4, 'grin', 'happy', 'up')
    S(s, t + 18.6, ['inky'], 'medium')
    # which way to Coconut Island? Inky points... EIGHT ways at once - everybody spins around
    T.hold(t + 22.4, t + 25.0, 'party_poster', 'R')
    T.gesture(t + 22.4, t + 25.0, 'hold_up')
    S(s, t + 22.4, ['turtle', 'inky'], 'full')
    O.sp['point8'] = [(t + 25.4, t + 28.0)]
    F(O, t + 25.4, 'grin', 'happy', 'up')
    s.sfx(t + 25.6, 'boing', 0.6)
    S(s, t + 25.4, ['inky'], 'medium')
    for a in (H, T):
        a.spin(t + 26.4, t + 28.4, 2)
        F(a, t + 26.4, 'wavy', 'dizzy', 'up')
    s.sfx(t + 26.6, 'whoosh', 0.6)
    s.sfx(t + 27.4, 'whoosh', 0.6)
    R(s, t + 26.2, 0.0, 10.4, 10.2, -0.5, 4.2)
    O.laugh(t + 28.4, t + 29.6)
    O.gesture(t + 29.8, t + 31.4, 'point', at='right')
    F(O, t + 29.8, 'smile', 'happy', 'up')
    s.sfx(t + 30.0, 'ding', 0.7)
    S(s, t + 29.8, ['inky', 'hippo'], 'full')
    # off they go: Inky crawls, Momo walks, Turtle swims, Pinchy rides - through the reef
    music(s, t + 31.6, 'adventure', lead='glass', drums='calypso', key=-3)
    O.walk(t + 31.6, t + 42.0, (20.0, 10.0))
    H.walk(t + 32.0, t + 42.0, (6.0, 9.4), (18.0, 9.6))
    T.slide(t + 32.0, t + 42.0, (19.4, 9.6))
    for k in range(5):
        s.sfx(t + 32.6 + k * 1.8, 'blub', 0.4)
    R(s, t + 32.0, 4.0, 18.0, 10.0, -0.5, 4.6, move=8.0)
    S(s, t + 37.0, ['hippo', 'inky'], 'full', move=1.0)
    # Momo puffs his cheeks... a tiny periscope breath? no - he can hold it! thumbs up
    F(H, t + 42.6, 'o', 'closed', 'up')
    H.gesture(t + 43.6, t + 45.0, 'thumbs_up')
    F(H, t + 44.0, 'grin', 'happy', 'up')
    S(s, t + 42.4, ['hippo'], 'close')
    H.walk(t + 45.4, TG - 0.6, (30.0, 9.8))
    O.walk(t + 45.4, TG - 0.6, (31.0, 10.0))
    T.slide(t + 45.4, TG - 0.6, (31.0, 9.6))
    S(s, t + 45.6, ['hippo', 'turtle'], 'full', move=1.4)
    dip(s, TG)


# ============================================================================= G: kelp forest + the current (dusk)
def part_g(s, H, T, C, O):
    t = TG
    kelp_forest(s, t)
    music(s, t, 'tension', lead='glass', drums='waves', key=-4)
    place(H, t, -9.0, 9.6)
    place(T, t, -6.6, 10.2, 1.4)
    place(O, t, -7.8, 9.2)
    ride(C, t, t + 12.0, H, dx=0.0, dD=-0.05, h=1.66, sit=False)
    T.mode(t, t + 48.0, 'float')
    T.no_shadow(t, t + 48.0)
    # into the kelp... Turtle swims ahead and gets TANGLED
    T.slide(t, t + 3.0, (-1.6, 10.5))
    T.rise(t, t + 3.0, 1.4, 1.3)
    H.walk(t, t + 3.0, (-5.4, 9.8))
    O.walk(t, t + 3.0, (-4.4, 9.3))
    R(s, t, -11.0, 2.0, 10.2, -0.5, 5.0)
    T.mode(t + 3.2, t + 9.6, 'tremble')
    F(T, t + 3.4, 'wow', 'wide', 'up', 'sweat', 2.0)
    s.sfx(t + 3.4, 'rustle', 0.8)
    S(s, t + 3.4, ['turtle'], 'medium')
    # Momo strides in and pulls the kelp apart - POP - Turtle is free
    H.walk(t + 4.6, t + 6.4, (-2.6, 10.3))
    H.face(t + 6.4, 1.0)
    H.mode(t + 6.6, t + 9.4, 'pull', side=-1)
    s.sfx(t + 6.8, 'stretch', 0.7)
    R(s, t + 6.4, -5.6, 1.6, 10.4, -0.5, 3.6)
    s.sfx(t + 9.6, 'pop', 1.0)
    T.slide(t + 9.6, t + 10.6, (-0.6, 10.2))
    F(T, t + 10.0, 'grin', 'happy', 'up', 'heart', 1.2)
    F(H, t + 10.0, 'grin', 'happy', 'up')
    S(s, t + 9.8, ['turtle', 'hippo'], 'full')
    # the CURRENT! everything is swept to the right... only heavy Momo stands firm and holds them
    music(s, t + 12.0, 'chase', lead='glass', drums='waves', key=1, bpm=8)
    s.sfx(t + 12.0, 'stormwind', 0.7)
    s.sfx(t + 12.2, 'whoosh', 0.8)
    hop_off(C, t + 12.0, H, h=1.66)
    C.rise(t + 12.0, t + 12.6, 1.8, 1.2)
    C.slide(t + 12.0, t + 13.4, (2.6, 10.0))
    T.slide(t + 12.0, t + 13.6, (3.4, 10.2))
    O.slide(t + 12.0, t + 13.6, (1.8, 9.6))
    O.mode(t + 12.0, t + 14.0, 'float')
    O.rise(t + 12.0, t + 13.6, 0.0, 0.8)
    for a in (C, T, O):
        F(a, t + 12.2, 'wow', 'wide', 'up', '!', 1.0)
    H.walk(t + 12.0, t + 12.6, (-1.6, 10.0))
    H.face(t + 12.6, 1.0)
    H.mode(t + 12.6, t + 26.0, 'pull', side=-1)
    F(H, t + 12.6, 'grin', 'open', 'angry')
    R(s, t + 12.0, -4.0, 6.0, 10.0, -0.5, 4.0)
    # the chain: Momo holds Turtle, Turtle holds Inky, Inky holds Pinchy - flapping in the current like flags
    H.gesture(t + 13.6, t + 26.0, 'reach', at=(4.0, 10.0, 1.3), hand='R')
    for i, (a, dx, hh) in enumerate(((T, 1.2, 1.3), (O, 2.4, 1.0), (C, 3.4, 1.1))):
        a.attach.append((t + 13.6, t + 26.0, H, (lambda tt, dx=dx, i=i: dx + 0.12 * math.sin(tt * 9 + i)), -0.05 + 0.05 * i,
                         (lambda tt, hh=hh, i=i: hh + 0.15 * math.sin(tt * 7 + i * 1.3)), True))
        a.mode(t + 13.6, t + 26.0, 'float')
        a.gesture(t + 13.6, t + 26.0, 'reach', at=(-3.0, 10.0, 1.3))
        a.no_shadow(t + 13.6, t + 26.0)
        F(a, t + 14.0, 'wavy', 'wide', 'up')
    S(s, t + 14.4, ['hippo'], 'medium')
    F(H, t + 16.0, 'grin', 'closed', 'angry', 'sweat', 2.0)
    R(s, t + 17.4, -3.6, 5.6, 10.0, -0.5, 3.6)
    s.sfx(t + 18.0, 'stormwind', 0.6)
    S(s, t + 20.6, ['hippo'], 'close', dy=0.05)
    R(s, t + 22.8, -3.6, 5.6, 10.0, -0.5, 3.6)
    # the current stops. Everyone is safe - group hug around the heaviest hero
    music(s, t + 26.4, 'heroic', lead='glass', drums='calypso', key=0)
    for (a, x, D, h) in ((T, 0.4, 10.0, 1.2), (O, 1.2, 9.6, 0.0), (C, 0.0, 9.5, 0.0)):
        a.teleport(t + 26.0, x, D)
        a.rise(t + 26.0, t + 26.6, (a.world_pos(t + 25.9)[2]), h)
    H.gesture(t + 27.0, t + 30.0, 'cheer')
    F(H, t + 27.0, 'grin', 'happy', 'up')
    for a in (T, O, C):
        a.gesture(t + 27.6, t + 30.6, 'hug')
        F(a, t + 27.6, 'grin', 'heart', 'up', 'heart', 1.4)
    s.sfx(t + 27.6, 'aww', 0.6)
    s.sfx(t + 28.0, 'cheer', 0.6)
    R(s, t + 26.6, -4.6, 4.6, 9.8, -0.5, 3.8)
    F(H, t + 31.0, 'smirk', 'happy', 'sly', 'sparkle', 1.2)
    H.gesture(t + 31.0, t + 32.4, 'brush_shoulders')
    S(s, t + 31.0, ['hippo'], 'medium')
    # moonlight shines down from above - the island is close
    music(s, t + 33.0, 'deepsea', lead='whistle', key=2)
    ride(C, t + 33.6, TH, H, dx=0.0, dD=-0.05, h=1.66, sit=False)
    H.walk(t + 34.0, TH - 0.6, (16.0, 9.8))
    T.slide(t + 34.0, TH - 0.6, (17.4, 9.6))
    O.walk(t + 34.0, TH - 0.6, (17.0, 10.0))
    R(s, t + 34.0, -4.0, 8.0, 10.0, -0.5, 5.0, move=3.0)
    S(s, t + 40.0, ['hippo', 'turtle'], 'full', move=1.4)
    dip(s, TH)


# ============================================================================= H: Coconut Island moon party
def part_h(s, H, T, C, O, W, guests):
    t = TH
    island(s, t)
    music(s, t, 'party', lead='whistle', drums='calypso', key=0)
    place(W, t, -3.4, 8.6)
    W.face(t, 0.4)
    W.dance(t, t + 6.0, 'bounce')
    R(s, t, -9.0, 9.0, 9.0, -0.5, 4.2)
    # bubbles in the sea... the music stops... something is rising...
    bubbles(s, t + 4.0, t + 7.0, 1.0, 14.0, scale=2.0)
    s.sfx(t + 4.2, 'blub', 0.8)
    music(s, t + 6.0, 'none')
    s.sfx(t + 6.2, 'record' if False else 'fail', 0.4)
    W.face(t + 6.0, 0.0, back=True)
    F(W, t + 6.2, 'o', 'wide', 'up', '?', 1.2)
    s.crowd_react(t + 6.2, t + 9.0, 'look', (1.0, 14.0, 0.5))
    R(s, t + 6.2, -4.0, 6.0, 12.6, -0.5, 3.2)
    # MOMO walks OUT of the sea onto the island (Pinchy on his head, Turtle + Inky beside him)
    place(H, t + 7.4, 1.0, 14.2)
    ride(C, t + 7.4, t + 16.0, H, dx=0.0, dD=-0.05, h=1.66, sit=False)
    place(T, t + 7.6, 2.6, 13.8)
    place(O, t + 7.6, -0.6, 13.8)
    for a in (H, T, O):
        a.mode(t + 7.4, t + 10.6, 'swim')
        wet(a, t + 7.4, t + 12.0)
    H.walk(t + 7.4, t + 11.6, (1.0, 10.4))
    T.walk(t + 7.6, t + 11.8, (2.8, 10.2))
    O.walk(t + 7.6, t + 11.8, (-0.8, 10.2))
    s.sfx(t + 7.6, 'splash', 0.8)
    F(H, t + 8.0, 'grin', 'happy', 'up')
    R(s, t + 7.4, -3.0, 5.6, 12.0, -0.5, 3.4, move=3.0)
    s.crowd_react(t + 10.0, t + 12.6, 'gasp', 'hippo')
    s.sfx(t + 10.2, 'ooh', 0.9)
    W.face(t + 10.0, 0.4)
    F(W, t + 10.2, 'wow', 'wide', 'up', '!', 1.0)
    S(s, t + 10.4, ['walrus', 'hippo'], 'full')
    # ...and then everybody CHEERS
    music(s, t + 12.8, 'party', lead='glass', drums='snaps', key=3)
    s.crowd_react(t + 12.8, t + 16.0, 'cheer', 'hippo')
    s.sfx(t + 12.8, 'cheer', 1.0)
    W.gesture(t + 13.0, t + 15.0, 'cheer')
    H.gesture(t + 13.0, t + 15.0, 'wave_both')
    F(H, t + 13.0, 'grin', 'heart', 'up', 'heart', 1.4)
    R(s, t + 12.8, -8.0, 8.0, 9.6, -0.5, 4.0)
    hop_off(C, t + 16.0, H, h=1.66)
    C.rise(t + 16.0, t + 16.5, 1.8, 0.0)
    C.walk(t + 16.5, t + 17.6, (2.2, 9.6))
    # the MOON PARTY: Inky plays the drums with all 8 arms; everybody dances
    O.walk(t + 16.0, t + 18.6, (6.6, 8.0))
    O.face(t + 18.6, 0.0)
    O.gesture(t + 18.8, t + 34.0, 'drum')
    O.sp['point8'] = [(t + 22.0, t + 23.0), (t + 26.0, t + 27.0), (t + 30.0, t + 31.0)]
    for k in range(12):
        s.sfx(t + 19.0 + k * 1.2, 'beat', 0.5)
    s.sfx(t + 22.0, 'cymbal', 0.4)
    S(s, t + 18.8, ['inky'], 'medium')
    tp = t + 20.0
    H.dance(tp, tp + 14.0, 'twist')
    T.dance(tp, tp + 14.0, 'hop')
    C.dance(tp, tp + 14.0, 'arms')
    W.dance(tp, tp + 14.0, 'robot')
    for a in (H, T, C, W):
        F(a, tp, 'grin', 'happy', 'up')
    R(s, tp + 2.0, -8.0, 8.0, 9.4, -0.5, 4.0)
    s.subscribe(tp + 4.0, 'hippo')
    S(s, tp + 6.0, ['hippo', 'turtle'], 'full')
    R(s, tp + 10.0, -2.0, 8.6, 9.0, -0.5, 3.6)
    # whoosh - a gust blows Wally's cap far out into the deep sea... Momo: I've got this!
    music(s, t + 34.4, 'heroic', lead='whistle', drums='snaps', key=-1)
    W.sp['acc_off'] = [(t + 34.6, t + 47.0)]
    s.sfx(t + 34.6, 'wind', 0.8)
    s.spin_drop('hat', t + 34.6, t + 36.6, (-3.4, 8.6, 1.8), (-1.0, 15.0, 0.0), arc=2.0, scale=1.6, turns=2.0)
    s.float_item('hat', t + 36.6, t + 41.4, (-1.0, 15.0), (0.4, 15.4), scale=1.6)
    F(W, t + 34.8, 'wow', 'wide', 'up', '!', 1.0)
    W.gesture(t + 35.4, t + 37.0, 'reach', at=(-1.0, 15.0, 0.0))
    R(s, t + 34.6, -6.0, 4.0, 12.0, -0.5, 3.4)
    H.gesture(t + 37.4, t + 38.6, 'thumbs_up')
    F(H, t + 37.4, 'smirk', 'happy', 'sly')
    S(s, t + 37.2, ['hippo'], 'medium')
    s.sfx(t + 38.6, 'inhale', 0.8)
    H.walk(t + 38.8, t + 40.6, (0.4, 13.6))
    H.mode(t + 39.6, t + 40.8, 'swim')
    wet(H, t + 39.2, t + 47.0)
    s.sfx(t + 40.6, 'blub', 0.7)
    H.hide(t + 40.8, t + 42.4)
    bubbles(s, t + 41.0, t + 42.4, 0.4, 14.6, scale=1.6)
    R(s, t + 38.8, -4.0, 5.0, 13.0, -0.5, 3.0)
    # ...the cap is lifted up OUT of the water - on Momo's head - he walks back with it
    place(H, t + 42.4, 0.4, 15.4)
    H.mode(t + 42.4, t + 45.2, 'swim')
    H.walk(t + 42.4, t + 46.0, (-2.4, 9.2))
    s.on_actor('hat', t + 42.4, t + 46.4, H, dh=1.78, scale=1.6)
    s.sfx(t + 42.5, 'splash', 0.7)
    F(H, t + 43.0, 'grin', 'happy', 'up')
    S(s, t + 43.0, ['hippo'], 'full', move=0.8)
    H.gesture(t + 46.4, t + 47.4, 'offer')
    W.hold(t + 46.4, t + 47.0, 'hat', 'R')
    F(W, t + 47.0, 'grin', 'happy', 'up', 'heart', 1.2)
    s.crowd_react(t + 47.0, t + 49.0, 'clap', 'hippo')
    s.sfx(t + 47.0, 'cheer', 0.8)
    S(s, t + 46.4, ['walrus', 'hippo'], 'full')
    # big dance under the moon
    music(s, t + 49.4, 'dance', lead='whistle', drums='calypso', key=2)
    for a in (H, T, C, W):
        a.dance(t + 49.4, t + 66.0, ['spin', 'bounce', 'hop', 'arms'][(H, T, C, W).index(a)])
    O.gesture(t + 49.4, t + 66.0, 'drum')
    R(s, t + 49.4, -9.0, 9.0, 9.4, -0.5, 4.4)
    S(s, t + 53.0, ['hippo'], 'medium')
    R(s, t + 56.0, -3.0, 9.0, 9.2, -0.5, 3.8)
    s.subscribe(t + 58.0, 'turtle')
    S(s, t + 61.0, ['turtle', 'pinchy'], 'full')
    # ENDING: the 'Hippo Bus' home - everybody climbs onto Momo's back... Wally jumps on top - GLUG!
    music(s, t + 66.4, 'peekaboo', lead='whistle', drums='calypso', key=5)
    H.walk(t + 66.4, t + 68.0, (0.4, 10.6))
    H.face(t + 68.0, 0.0)
    H.gesture(t + 68.0, t + 69.4, 'come_here')
    F(H, t + 68.0, 'grin', 'wide', 'up')
    s.sfx(t + 68.2, 'horn', 0.5)
    S(s, t + 68.0, ['hippo'], 'full')
    stack = ((T, 1.25, 0.25), (O, 1.25, -0.35), (C, 2.3, 0.0))
    for i, (a, hh, dx) in enumerate(stack):
        a.leap(t + 69.6 + i * 0.8, t + 70.3 + i * 0.8, (0.4 + dx, 10.5), 1.0)
        ride(a, t + 70.3 + i * 0.8, t + 79.0, H, dx=dx, dD=-0.05 - 0.02 * i, h=hh, sit=i < 2)
        s.sfx(t + 70.3 + i * 0.8, 'boing', 0.5)
        F(a, t + 70.4 + i * 0.8, 'grin', 'happy', 'up')
    R(s, t + 69.6, -3.6, 4.6, 10.4, -0.5, 4.4)
    W.walk(t + 71.0, t + 73.4, (-1.6, 10.2))
    W.leap(t + 73.6, t + 74.6, (0.4, 10.45), 1.6)
    ride(W, t + 74.6, t + 79.0, H, dx=0.0, dD=-0.1, h=2.9, sit=True)
    F(W, t + 74.0, 'grin', 'wide', 'up')
    s.sfx(t + 74.6, 'thump', 1.0)
    H.squash(t + 74.6, 0.75, 0.6)
    F(H, t + 74.8, 'wow', 'wide', 'up', 'sweat', 1.4)
    R(s, t + 73.4, -3.6, 4.6, 10.4, -0.5, 5.6)
    # ...they wade in together... and the whole tower sinks: GLUG GLUG GLUG
    H.walk(t + 76.0, t + 78.6, (0.6, 13.4))
    H.mode(t + 77.2, t + 79.0, 'swim')
    wet(H, t + 76.6, t + 90.0)
    for a in (T, O, C, W):
        wet(a, t + 76.0, t + 90.0)
    s.sfx(t + 78.6, 'creak', 0.6)
    R(s, t + 76.0, -3.6, 5.0, 12.0, -0.5, 5.0)
    for a in (H, T, O, C, W):
        a.hide(t + 79.2, t + 82.4)
    s.prop('splash', t + 79.0, t + 80.0, 0.6, 13.4, 0.0, scale=3.4)
    s.sfx(t + 79.0, 'splash', 1.0)
    s.sfx(t + 79.2, 'glug', 1.0)
    bubbles(s, t + 79.6, t + 82.4, 0.6, 13.4, scale=2.4)
    # ...everybody pops up laughing (Wally with seaweed on his head)
    for i, (a, x) in enumerate(((H, 0.6), (T, -1.6), (O, 2.6), (C, -0.4), (W, 1.8))):
        place(a, t + 82.4 + i * 0.25, x, 13.0)
        a.mode(t + 82.4 + i * 0.25, TEND, 'swim')
        a.jump(t + 82.4 + i * 0.25, 0.5, 0.4)
        s.sfx(t + 82.4 + i * 0.25, 'bloop', 0.7)
        F(a, t + 82.6 + i * 0.25, 'laugh', 'happy', 'up')
        a.laugh(t + 84.0, t + 88.0)
    s.on_actor('seaweed_hat', t + 82.4, TEND, W, dh=1.75, scale=2.0)
    s.sfx(t + 84.2, 'laugh', 0.7)
    s.sfx(t + 85.0, 'giggle', 0.6)
    R(s, t + 82.2, -4.6, 5.8, 12.6, -0.6, 3.6)
    # final: waving goodnight under the moon
    for a in (H, T, O, C, W):
        a.gesture(t + 89.0, TEND, 'wave_both')
        F(a, t + 89.0, 'grin', 'happy', 'up')
    s.crowd_react(t + 89.0, TEND, 'cheer', 'hippo')
    R(s, t + 89.0, -9.0, 9.0, 11.0, -0.6, 5.4, move=2.0)
    s.sfx(t + 89.2, 'cheer', 0.7)
    s.end_card(TEND, TEND + 6.0, 'The End', 'Find your own way!')
    s.subscribe_full(TEND + 6.0, 'hippo')


# ============================================================================= build
def build():
    s = Story("The Hippo Who Couldn't Swim", duration=END, seed=2121, bpm=112)
    s.lighting = True
    H = s.add('hippo', x=-9.6, D=8.6)
    T = s.add('turtle', x=5.4, D=8.8)
    C = s.add('pinchy', x=-4.8, D=9.2)
    W = s.add('walrus', x=0.6, D=JD)
    O = s.add('inky', x=9.2, D=10.9)
    # who is where
    C.hide(0.0, TA2 + 20.4)
    C.hide(TB, TB + 12.4)
    W.hide(0.0, TD)
    W.hide(TE, TH)
    O.hide(0.0, TF)
    T.hide(TFL, TA2)
    T.ok_water = [(TB - 0.2, TB + 0.3)]
    C.hide(TFL, TA2)
    for a in (H, T, C, W, O):
        a.hide(TEND, END)
    # Moon party guests (extras)
    guests = []
    for (sp, x, D, kw) in (('otter', -9.0, 9.0, {}), ('penguin', -6.4, 9.8, dict(fur=(66, 92, 150))), ('panda', 8.8, 9.6, {}),
                           ('deer', 10.6, 10.4, {}), ('monkey', -11.2, 10.4, {}), ('parrot', 3.0, 10.9, {})):
        g = s.extra(sp, x, D, style='dance', react=True, **kw)
        g.hide(0.0, TH)
        g.hide(TEND, END)
        guests.append(g)
    part_a(s, H, T, C)
    part_flash(s, H)
    part_a2(s, H, T, C)
    part_b(s, H, T, C)
    part_c(s, H, T, C)
    part_d(s, H, T, C, W)
    part_e(s, H, T, C)
    part_f(s, H, T, C, O)
    part_g(s, H, T, C, O)
    part_h(s, H, T, C, O, W, guests)
    s.thumbnail(TA + 14.2, 'HE CAN\'T SWIM?!', 'Jungle Tales', rect=(-3.6, 5.6, 10.0, -0.6, 4.6),
                faces={'hippo': dict(mouth='wow', eyes='wide', brows='up'), 'turtle': dict(mouth='o', eyes='wide', brows='up')})
    return s
