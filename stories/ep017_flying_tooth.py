"""EP017 - Snappy and the Flying Tooth  (~8:45)   CALIFORNIA KIT

Cast (all NEW): Snappy Crocodile (main - lime surfer, orange flower board shorts, one LOOSE front tooth -> gap tooth),
Coco Pigeon (grey city pigeon, shiny purple-green neck, collects shiny things, distracted by every crumb), Ranger Rex
(red-tailed hawk, park ranger hat - dive-bombs and ALWAYS crash-lands... until the end), Kiri (black kite with a forked
tail - glides in circles until she is dizzy), Coco's two grey chicks.
Running gags: Snappy's gap-tooth WHISTLE whenever he breathes hard (payoff: he wins the Big Smile Contest by whistling a
tune), Coco + crumbs, Rex crash-landings (payoff: he finally lands perfectly... then the trophy), Kiri's dizzy circles.

HOOK (0:00-0:47): Snappy surfs a huge wave, wipes out onto the beach; his loose tooth wobbles; a bite of corn -> OUCH;
pulling it doesn't work; Rex crash-lands; string from the tooth to Rex's foot - Rex takes off - POP! The tooth flies high.
FLASH: Snappy hanging from a cable of a giant red bridge, a pigeon flapping past with the tooth. The tooth lands in Coco's
beak - she loves shiny things and flies away. Snappy belly-flops into a sand castle; his gap WHISTLES; everybody laughs.
Poster: BIG SMILE CONTEST - SUNSET. Goal: get the tooth back before sunset!
SKATE PARK on the boardwalk: Rex dive-bombs Coco and swings back and forth in the half-pipe; Snappy rides a skateboard
up the ramp, flies off, lands on a palm, slides down - coconuts; Kiri bounces on a beach umbrella; Coco drops the tooth
for a crumb, the tooth rolls in the bowl, everybody scrambles - Coco snatches it from Snappy's hand.
CABLE CAR STREET: painted houses on a hill; Snappy skates in, jumps onto the cable car step; on the roof he slides off
when it brakes, in front of a honking car; Rex stops the traffic; Coco pecks a dropped sandwich, Kiri grabs the tooth
"to help", circles to show off - dizzy - Coco takes it back; tail-sled down the hill.
RED BRIDGE in the fog: fog rolls in - conga line in the fog - it clears: they are in the middle of the road (HONK);
Snappy climbs a bridge cable after Coco, hangs on by one hand in the wind, slides down; Kiri spreads her wings like a kite
and carries Snappy a few steps in the wind - drop.
GIANT REDWOODS (sunbeams): looking up too far -> falls on his back; Rex bonks a branch -> pine cones; a trail of shiny
things (bottle cap, spoon, button, key); Kiri scouts above the trees - dizzy - into the ferns; Coco is on a balloon.
VINEYARD: rows of vines, grapes on Snappy's head, he falls into the grape tub and stomps grapes; the balloon lifts off
with Snappy inside (scared of heights) - flight over the hills to the desert.
DESERT AT SUNSET: Joshua trees + the big SUNNY HILLS letters: Coco's nest on top of the S. Snappy climbs the ladder...
two chicks are scared of the dark - the shiny things are their night lights; they hug the tooth. Snappy lets them keep it,
Rex gives his ranger lantern, Kiri brings fireflies she caught circling. Back by balloon!
NIGHT BEACH: the Big Smile Contest - hippo's giant smile... Snappy is shy, smiles, WHISTLES - and turns it into a tune -
the crowd goes wild; Rex brings the trophy and for once lands perfectly - then trips; trophy lands in Snappy's hands.
Dance party; Coco pecks a crumb off Snappy's nose.
Moral: Your smile is perfect just the way it is!
"""
import math
import random
from engine import *
from engine.canvas import lerp, clamp, sstep
from engine.props import ramp_h, letter_top

TA = 0.0            # surf beach (hook)
TFL = 20.4          # flash: hanging on the bridge cable
TA2 = 23.0          # back on the beach
TB = 47.0           # skate park on the boardwalk
TC = 100.0          # cable car street
TD = 150.0          # red bridge (fog)
TE = 222.0          # giant redwoods
TF = 280.0          # vineyard + balloon
TG = 332.0          # desert at sunset, SUNNY HILLS
TG2 = 362.0         # same place after dark
TH = 414.0          # night beach: Big Smile Contest + party
TEND = 516.0
END = TEND + 6.0 + 3.0

TOOTH_OUT = 18.9
CABLE_X = -2.0      # near bridge hanger cable
RAIL_D = 3.2        # near bridge railing depth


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


def whistle(s, N, t, shy=True):
    """the running gag: air through the tooth gap -> FWEEE"""
    F(N, t, 'o', 'wide', 'up', 'notes', 1.0)
    s.sfx(t, 'gapwhistle', 1.0)
    N.squash(t, 0.93, 0.25)
    if shy:
        F(N, t + 0.8, 'innocent', 'open', 'sad')
        N.gesture(t + 0.8, t + 1.8, 'cover_mouth')


def fly(s, a, t0, t1, h0, h1, *pts, flap=True):
    """bird flight: flapping (or gliding) from height h0 to h1 along pts"""
    if pts:
        a.walk(t0, t1, *pts, style='glide')
    a.rise(t0, t1, h0, h1)
    if flap:
        a.gesture(t0, t1, 'flap')
        s.sfx(t0, 'flutter', 0.6)


def crash(s, X, t, to, h0, dur=0.7):
    """Rex's dive-bomb that always ends in a crash-landing"""
    X.leap(t, t + dur, to, height=0.2)
    X.rise(t, t + dur, h0, 0.0)
    X.gesture(t, t + dur, 'arms_up')
    s.sfx(t, 'kree', 0.9)
    s.sfx(t + 0.1, 'whoosh_down', 0.8)
    s.sfx(t + dur, 'thump', 1.0)
    s.sfx(t + dur + 0.05, 'crash', 0.5)
    s.shake(t + dur, 6, 0.3)
    X.fall(t + dur, 1.3)
    F(X, t, 'wow', 'wide', 'up')
    F(X, t + dur, 'wavy', 'dizzy', 'up', 'stars', 1.3)
    s.prop('dust', t + dur, t + dur + 0.6, to[0], to[1] - 0.1, 0.0, scale=0.9)


def peck(s, C, t, n=3):
    C.nod(t, t + 0.28 * n)
    for k in range(n):
        s.sfx(t + k * 0.28, 'peck', 0.8)


def beak(s, C, t0, t1, item='tooth', scale=1.25):
    s.on_actor(item, t0, t1, C, dh=0.74, dx=0.0, dD=-0.1, scale=scale)


def ride_on(a, t0, t1, carrier, dx=0.0, dD=-0.05, h=0.45, smooth=True):
    """stand on a moving thing (no 'carried' pose); dx / h may be functions of t"""
    a.attach.append((t0, t1, carrier.c if isinstance(carrier, Carrier) else carrier, dx, dD, h, smooth))


def hop_off(a, t, carrier, dx=0.0, dD=-0.05, h=0.45):
    """after ride_on ends: put the actor's own track where he is"""
    carrier = carrier.c if isinstance(carrier, Carrier) else carrier
    x, D, hh = carrier.world_pos(t)
    dx = dx(t) if callable(dx) else dx
    h = h(t) if callable(h) else h
    a.teleport(t, x + dx, D + dD)
    a.rise(t, t + 0.01, hh + h, hh + h)


def place(a, t, x, D, h=0.0):
    """scene start: position + height reset"""
    a.teleport(t, x, D)
    a.rise(t, t + 0.01, h, h)


def surf(s, t, dur=4.0, g=0.5):
    s.sfx(t, 'surf', g)


class Carrier:
    """invisible extra that moves a big item (cable car, balloon); riders use ride_on"""
    def __init__(self, s, x, D):
        self.s = s
        self.c = s.extra('human', x, D, react=False)
        self.c.hide(0.0, 1e9)

    def at(self, t, x, D, h=0.0):
        self.c.teleport(t, x, D)
        self.c.rise(t, t + 0.01, h, h)

    def move(self, t0, t1, *pts):
        self.c.slide(t0, t1, *pts)

    def lift(self, t0, t1, h0, h1):
        self.c.rise(t0, t1, h0, h1)


def walkers(s, t0, t1, n, D0, D1, seed, x0=-14.0, x1=14.0):
    """random people strolling along the sidewalk lanes (hidden outside their walk)"""
    rng = random.Random(seed)
    skins = [(232, 190, 150), (196, 140, 100), (150, 100, 70), (246, 210, 180)]
    shirts = [(220, 80, 70), (70, 130, 220), (250, 200, 60), (120, 190, 110), (200, 110, 220), (250, 150, 60)]
    for k in range(n):
        D = rng.uniform(D0, D1)
        st = t0 + rng.uniform(0, max(0.5, t1 - t0 - 7))
        dur = rng.uniform(7, 11)
        d = 1 if rng.random() < 0.5 else -1
        xa, xb = (x0, x1) if d > 0 else (x1, x0)
        h = s.extra('human', xa, D, react=False, fur=rng.choice(skins), shirt=rng.choice(shirts), sleeve=None,
                    legcol=rng.choice([(60, 70, 110), (80, 70, 60), (40, 40, 50)]), hairstyle=rng.choice([0, 1, 2]),
                    female=rng.random() < 0.4, hair=rng.choice([(50, 34, 24), (200, 150, 70), (30, 30, 30)]))
        h.hide(0.0, st)
        h.walk(st, st + dur, (xb, D))
        h.hide(st + dur, 1e9)


# ============================================================================= locations
def surf_beach(s, t0, sky='day', seed=1701):
    loc = s.location(t0, name='surf beach ' + sky, sky=sky, ground='sand', seed=seed, far_trees=False, mountains='green',
                     fireflies=False)
    loc.add('river', D0=11.5, D1=60.0, flow=0.9)       # the Pacific
    loc.add('palm', x=-9.0, D=9.5, bend=1.0)
    loc.add('palm', x=16.5, D=10.6, bend=-1.0)
    loc.add('lifeguard_tower', x=13.0, D=10.4)
    loc.add('beach_umbrella', x=-11.5, D=8.2)
    loc.add('beach_umbrella', x=18.6, D=8.0, blue=True)
    loc.add('stall', x=-3.2, D=10.0, col=(250, 190, 40), sign='CORN')
    loc.add('smile_poster', x=7.6, D=7.6)
    loc.add('gulls', x=2.0, D=30.0, n=5)
    loc.add('rock', x=-13.0, D=11.0, moss=False)
    return loc


def surf_beach_night(s, t0, seed=1708):
    loc = s.location(t0, name='night beach contest', sky='night', ground='sand', seed=seed, far_trees=False, mountains='green',
                     fireflies=False)
    loc.add('river', D0=12.0, D1=60.0, flow=0.7)
    loc.add('stage', x=0.0, D=10.2)
    loc.add('lights', points=[(-7.0, 9.0), (-3.0, 10.6), (3.0, 10.6), (7.0, 9.0)], glow=0.25)
    for x in (-8.5, -4.6, 4.6, 8.5):
        loc.add('tiki_torch', x=x, D=8.6)
    loc.add('campfire', x=-10.5, D=7.0)
    loc.add('palm', x=-12.5, D=10.0, bend=1.0)
    loc.add('palm', x=12.0, D=10.6, bend=-1.0)
    loc.add('smile_poster', x=10.4, D=8.0)
    return loc


def skate_park(s, t0, seed=1702):
    loc = s.location(t0, name='boardwalk skate park', sky='day', ground='sand', seed=seed, far_trees=False, mountains='green')
    loc.add('river', D0=18.0, D1=60.0, flow=0.8)
    loc.add('boardwalk', D0=4.0, D1=9.6)
    loc.add('skate_ramp', x=0.0, D=10.0, w=8.4, r=2.4)
    loc.add('palm', x=-8.0, D=9.0, bend=1.0)
    loc.add('palm', x=7.4, D=11.6, bend=-1.0)
    loc.add('palm', x=13.0, D=10.0)
    loc.add('beach_umbrella', x=9.2, D=8.0)
    loc.add('bench', x=-11.4, D=8.2)
    loc.add('lamp_post', x=-6.0, D=9.4)
    return loc


def cable_street(s, t0, seed=1703):
    loc = s.location(t0, name='cable car street', sky='day', ground='city', seed=seed, far_trees=False)
    loc.add('victorian_row', D=15.0, x0=-40.0, x1=60.0)
    loc.add('road', D0=8.2, D1=11.0)
    loc.add('cable_rails', D=9.6)
    loc.add('sidewalk', D0=3.0, D1=8.0)
    for x in (-12.0, -2.0, 8.0, 18.0, 28.0):
        loc.add('lamp_post', x=x, D=7.7)
    loc.add('bench', x=4.6, D=7.2)
    return loc


def red_bridge(s, t0, seed=1704, fog=None):
    loc = s.location(t0, name='red bridge', sky='day', ground='city', seed=seed, far_trees=False)
    loc.add('red_bridge', x=9.0, D=12.6)
    loc.add('road', D0=8.6, D1=12.4)
    loc.add('sidewalk', D0=2.0, D1=8.4)
    loc.add('bay_rail', D=RAIL_D, cables=[CABLE_X, CABLE_X + 16.0])
    loc.add('lamp_post', x=5.0, D=8.0)
    loc.add('lamp_post', x=-9.0, D=8.0)
    loc.fog = fog or []
    return loc


def redwoods(s, t0, seed=1705):
    loc = s.location(t0, name='giant redwoods', sky='day', ground='jungle', seed=seed, far_style='pine')
    for (x, D, sc) in ((-8.0, 10.4, 1.1), (-1.2, 13.6, 1.3), (5.6, 10.0, 1.0), (12.0, 12.4, 1.2), (-15.0, 14.0, 1.4),
                       (19.0, 10.6, 1.1)):
        loc.add('redwood', x=x, D=D, scale=sc)
    for (x, D) in ((-4.0, 6.0), (3.0, 5.6), (9.0, 6.4), (-11.0, 6.8), (15.0, 6.2)):
        loc.add('fern', x=x, D=D)
    loc.add('mushroom', x=1.0, D=9.0)
    loc.add('log', x=-4.8, D=9.0, length=1.8)
    loc.sunbeams = True
    loc.scatter_grass(40)
    return loc


def vineyard(s, t0, seed=1706):
    loc = s.location(t0, name='vineyard hills', sky='day', ground='grass', seed=seed, mountains='green', far_style='jungle')
    loc.add('vine_rows', Ds=[9.2, 12.4], x0=-26.0, x1=4.0)
    loc.add('vine_rows', Ds=[6.4], x0=-30.0, x1=-12.6, shake=[(TF + 0.8, TF + 5.0, -30.0, -11.0, 6.4)])
    loc.add('tree', x=18.0, D=13.0, fruit='orange')
    loc.add('fence', x0=6.0, x1=14.0, D=14.0)
    return loc


def desert_sign(s, t0, seed=1707, night=False):
    sky = 'night' if night else 'sunset'
    loc = s.location(t0, name='desert ' + sky, sky=sky, ground='canyon', seed=seed, far_trees=False, fireflies=night)
    loc.add('red_mesa', x=-26.0, D=34.0, h=9.0, w=6.0, dark=night)
    loc.add('red_mesa', x=22.0, D=38.0, h=11.0, w=8.0, dark=night)
    loc.add('hill_letters', x=-6.0, D=13.0, text='SUNNY HILLS', sunset=not night, night=night)
    loc.add('joshua_tree', x=-11.0, D=9.0, scale=1.1, night=night)
    loc.add('joshua_tree', x=9.0, D=8.4, night=night)
    loc.add('joshua_tree', x=22.0, D=11.0, scale=1.3, night=night)
    if night:
        loc.add('lantern_glow', x=-5.35, D=12.76, h=3.48, on=TG2 + 9.0, item='ranger_lantern', scale=1.5)
        loc.add('lantern_glow', x=-4.6, D=12.76, h=3.48, on=TG2 + 13.4, item='firefly_jar', scale=1.4)
        loc.fly_glow = 0.2
    loc.add('cactus', x=-15.0, D=8.0, h=2.0)
    loc.add('rock', x=4.0, D=7.0, moss=False)
    return loc


# ============================================================================= A: surf beach hook
def mouth_pos(N, t):
    x, D, h = N.world_pos(t)
    return (x, D - 0.1, h + 1.2)


def part_a(s, N, C, X, K):
    t = TA
    s.music(t, 'chase', lead='steel', bass='slap', key=2, bpm=-12)          # surf-rock
    s.title_card(t + 0.3, t + 4.0, 'Jungle Tales', 'Snappy and the Flying Tooth')
    surf(s, t, g=0.6)
    s.sfx(t + 0.2, 'gulls', 0.7)
    # --- surfing a huge wave
    place(N, t, -0.5, 12.6, 0.25)
    N.ok_water = [(t, t + 4.0)]
    N.face(t, 1.0)
    N.ride(t, t + 3.0, (3.6, 12.6))
    for k in range(25):
        a, b = t + k * 0.12, t + (k + 1) * 0.12
        s.on_actor('wave_curl', a, b, N, dh=-0.25, dx=-0.9, dD=0.45, scale=1.15, var=k % 10)
    s.on_actor('surfboard', t, t + 3.0, N, dh=0.0, dD=-0.06, scale=1.0)
    F(N, t, 'grin', 'happy', 'up', 'notes', 1.2)
    N.sp['wobble'] = [(t + 1.0, t + 2.4), (t + 5.8, t + 7.2), (t + 11.2, t + 12.8), (t + 17.4, TOOTH_OUT)]
    S(s, t, ['snappy'], 'full', dy=0.6)
    S(s, t + 1.2, ['snappy'], 'close', dy=0.2)
    F(N, t + 1.2, 'grin', 'wide', 'up')
    s.sfx(t + 1.2, 'boing', 0.5)
    S(s, t + 2.2, ['snappy'], 'medium', move=0.6)
    # --- WIPEOUT: the wave crashes, he flips onto the beach face first
    s.sfx(t + 2.0, 'wave', 1.0)
    s.prop('splash', t + 3.0, t + 3.6, 3.6, 12.4, 0.0, scale=2.4)
    N.leap(t + 3.0, t + 3.9, (4.6, 8.2), height=2.2)
    N.rise(t + 3.0, t + 3.01, 0.25, 0.25)
    N.rise(t + 3.9, t + 3.91, 0.0, 0.0)
    N.spin(t + 3.0, t + 3.9, 2)
    F(N, t + 3.0, 'wow', 'wide', 'up')
    s.spin_drop('surfboard', t + 3.0, t + 4.0, (3.6, 12.4, 0.3), (6.2, 8.8, 0.0), arc=2.5, turns=2, var=1, stay=40.0)
    s.sfx(t + 3.0, 'splash', 0.9)
    s.sfx(t + 3.0, 'whoosh_up', 0.7)
    N.fall(t + 3.9, 1.2)
    N.squash(t + 3.9, 0.7, 0.25)
    s.sfx(t + 3.9, 'thump', 1.0)
    s.prop('dust', t + 3.9, t + 4.5, 4.6, 8.1, 0.0, scale=1.0)
    s.shot_rect(t + 3.0, 0.4, 8.4, 9.0, -0.3, 4.0)
    F(N, t + 3.9, 'wavy', 'dizzy', 'up', 'stars', 1.2)
    S(s, t + 4.4, ['snappy'], 'medium')
    N.mode(t + 5.1, t + 5.8, 'shake')
    s.sfx(t + 5.1, 'rustle', 0.7)
    # the loose tooth
    F(N, t + 5.8, 'grin', 'wide', 'up', '!', 0.8)
    S(s, t + 5.8, ['snappy'], 'close', dy=0.15)
    s.sfx(t + 5.9, 'boing', 0.6)
    N.gesture(t + 6.6, t + 7.4, 'cover_mouth')
    F(N, t + 6.6, 'frown', 'closed', 'sad')
    s.sfx(t + 6.7, 'ouch', 0.8)
    # --- corn! skip to the stall
    s.music(t + 7.6, 'silly', lead='pluck', drums='funk', bpm=6)
    F(N, t + 7.6, 'grin', 'heart', 'up', 'heart', 1.0)
    N.skip(t + 7.6, t + 9.0, (-0.8, 8.7))
    S(s, t + 7.6, ['snappy'], 'full', move=1.0)
    place(C, t, -4.6, 8.7)
    C.face(t, 0.5)
    for k in range(4):
        s.prop('crumb', t, t + 11.0, -4.3 + k * 0.12, 8.6, 0.0, scale=1.3)
    peck(s, C, t + 8.2, 3)
    s.sfx(t + 8.4, 'coo', 0.6)
    s.prop('corn_cob', t, t + 9.2, -2.2, 9.2, 1.08, scale=1.6)
    N.gesture(t + 9.0, t + 9.3, 'reach', at=(-2.2, 9.2, 1.1))
    N.hold(t + 9.2, t + 10.2, 'corn_cob', 'L')
    N.gesture(t + 9.4, t + 10.0, 'eat')
    s.sfx(t + 9.6, 'chomp', 0.9)
    F(N, t + 9.4, 'chew', 'happy', 'up')
    S(s, t + 9.2, ['snappy', 'coco'], 'medium')
    # OUCH!
    N.jump(t + 10.1, height=0.9, dur=0.6)
    s.sfx(t + 10.1, 'ouch', 1.0)
    F(N, t + 10.1, 'wow', 'wide', 'up', 'stars', 1.2)
    S(s, t + 10.1, ['snappy'], 'close', dy=0.1)
    s.spin_drop('corn_cob', t + 10.2, t + 11.0, (-1.1, 8.6, 1.3), (-3.9, 8.6, 0.0), arc=1.2, turns=2, var=1, stay=12.0, scale=1.6)
    F(C, t + 11.0, 'grin', 'heart', 'up', 'heart', 1.0)
    C.bobwalk(t + 11.0, t + 11.6, (-4.2, 8.65))
    peck(s, C, t + 11.6, 3)
    S(s, t + 11.0, ['coco'], 'close')
    # pull it out by hand... slip
    N.face(t + 11.2, 0.0)
    N.mode(t + 11.4, t + 12.8, 'pull', side=1)
    F(N, t + 11.4, 'frown', 'closed', 'angry', 'sweat', 1.2)
    s.sfx(t + 11.6, 'creak', 0.7)
    s.sfx(t + 12.2, 'creak', 0.7)
    S(s, t + 11.8, ['snappy'], 'medium')
    N.fall(t + 12.8, 1.0)
    s.sfx(t + 12.8, 'thump', 0.9)
    # --- Ranger Rex dive-bombs in... and crash-lands
    place(X, t, 8.0, 8.4, 9.0)
    X.hide(t, t + 13.0)
    crash(s, X, t + 13.2, (1.4, 8.5), 9.0, dur=0.9)
    s.shot_rect(t + 13.2, -3.0, 8.0, 8.5, -0.3, 6.0)
    S(s, t + 14.1, ['rex', 'snappy'], 'full')
    F(N, t + 14.1, 'o', 'wide', 'up', '!', 0.8)
    X.jump(t + 15.6, height=0.4, dur=0.4)
    X.gesture(t + 16.0, t + 16.8, 'thumbs_up')
    F(X, t + 15.6, 'grin', 'open', 'up')
    S(s, t + 15.6, ['rex'], 'close')
    # idea: tie the tooth to Rex's foot
    F(N, t + 16.2, 'grin', 'wide', 'up', 'idea', 1.0)
    s.sfx(t + 16.2, 'ding', 0.8)
    N.gesture(t + 16.6, t + 17.2, 'offer')
    S(s, t + 16.4, ['snappy', 'rex'], 'medium')
    s.add_string(t + 16.9, TOOTH_OUT, X, lambda tt_, N=N: mouth_pos(N, tt_), hand='foot')
    s.sfx(t + 16.9, 'zip', 0.6)
    # Kiri arrives gliding in circles over them
    place(K, t, 5.0, 8.8, 4.0)
    K.hide(t, t + 16.4)
    pts = [(2.0 + 2.6 * math.sin(k * 0.8), 8.8 + 0.4 * math.cos(k * 0.8)) for k in range(1, 9)]
    K.glide(t + 16.4, t + 19.6, *pts)
    K.rise(t + 16.4, t + 19.6, 4.0, 3.2)
    s.sfx(t + 16.6, 'kite_call', 0.7)
    F(K, t + 16.4, 'grin', 'happy', 'up')
    # Rex takes off - the string pulls - POP!
    fly(s, X, t + 17.4, t + 18.9, 0.0, 3.6, (4.6, 8.4))
    N.slide(t + 17.6, t + 18.8, (-0.2, 8.6))
    N.mode(t + 17.6, t + 18.8, 'pull', side=1)
    F(N, t + 17.6, 'wow', 'wide', 'up', 'sweat', 1.0)
    S(s, t + 17.4, ['snappy', 'rex'], 'full')
    N.sp['tooth_out'] = TOOTH_OUT
    s.sfx(TOOTH_OUT, 'pop', 1.2)
    s.sfx(TOOTH_OUT + 0.05, 'sparkle', 0.9)
    s.spin_drop('tooth', TOOTH_OUT, TFL - 0.1, (-0.1, 8.5, 1.25), (2.6, 8.5, 6.5), arc=1.0, turns=3, scale=1.7)
    fly(s, X, TOOTH_OUT, TOOTH_OUT + 1.0, 3.6, 6.5, (8.0, 8.4))
    X.spin(TOOTH_OUT, TOOTH_OUT + 0.6, 1)
    N.fall(TOOTH_OUT + 0.05, 1.0)
    S(s, TOOTH_OUT, ['snappy'], 'medium')
    # the gap - first WHISTLE
    S(s, TOOTH_OUT + 0.9, ['snappy'], 'close', dy=0.1)
    whistle(s, N, TOOTH_OUT + 1.0, shy=False)


def part_flash(s, N, C):
    """FLASH: Snappy hanging from the red bridge cable, the pigeon with the tooth flaps past"""
    t = TFL
    dip(s, t)
    s.music(t, 'tension', lead='brass', drums='chase', key=3)
    place(N, t, CABLE_X + 0.25, RAIL_D + 0.15, 2.4)
    N.mode(t, t + 2.6, 'float')
    N.gesture(t, t + 2.6, 'hold_up', hand='L')
    F(N, t, 'wow', 'wide', 'up', 'sweat', 2.4)
    place(C, t, -6.5, 4.4, 3.0)
    fly(s, C, t, t + 2.6, 3.0, 3.4, (3.0, 4.4))
    beak(s, C, t, t + 2.6)
    F(C, t, 'grin', 'happy', 'up')
    s.sfx(t + 0.3, 'horn', 0.6)
    s.sfx(t + 0.2, 'wind', 0.6)
    for k, (x0, x1, D, v) in enumerate(((-16.0, 16.0, 9.6, 2), (16.0, -16.0, 11.4, 14))):
        s.drop('car', t, t + 2.6, (x0, D, 0.0), (x1, D, 0.0), var=v)
    s.shot_rect(t, -5.6, 2.6, RAIL_D + 0.2, 0.8, 4.4)
    s.shot_rect(t + 1.3, -3.0, 3.4, RAIL_D + 0.2, 1.2, 4.6, move=1.0)


def part_a2(s, N, C, X, K):
    t = TA2
    dip(s, t)
    s.music(t, 'sneaky', lead='steel', drums='bossa', key=-2)
    surf(s, t, g=0.5)
    place(N, t, -0.2, 8.6)
    place(C, t, -4.2, 8.65)
    place(X, t, 8.0, 8.4, 6.5)
    place(K, t, 2.0, 8.8, 3.2)
    N.sit(t, t + 1.6)
    N.look_at(t, t + 1.4, (2.0, 8.5, 4.0))
    F(N, t, 'o', 'wide', 'up')
    N.gesture(t + 0.2, t + 1.2, 'point', at='up')
    # the tooth falls... right into Coco's beak
    s.spin_drop('tooth', t, t + 1.3, (2.6, 8.5, 6.5), (-4.2, 8.55, 0.74), arc=0.0, turns=2, scale=1.7)
    C.look_at(t, t + 1.3, (0.0, 8.5, 4.0))
    S(s, t, ['snappy'], 'medium')
    s.shot_rect(t + 0.7, -6.6, -1.6, 8.6, -0.2, 2.8)
    beak(s, C, t + 1.3, TB)
    s.sfx(t + 1.3, 'sparkle', 1.0)
    s.sfx(t + 1.35, 'pop', 0.6)
    F(C, t + 1.3, 'grin', 'heart', 'up', 'sparkle', 1.4)
    C.jump(t + 1.5, height=0.3, dur=0.35)
    S(s, t + 1.5, ['coco'], 'close')
    s.sfx(t + 1.8, 'coo', 0.9)
    # give it back! - no way
    N.jump(t + 2.4, height=0.2, dur=0.3)
    N.gesture(t + 2.6, t + 3.6, 'come_here')
    F(N, t + 2.6, 'frown', 'open', 'sad')
    S(s, t + 2.6, ['snappy', 'coco'], 'medium')
    C.shake_head(t + 3.2, t + 4.0)
    F(C, t + 3.2, 'smirk', 'happy', 'sly')
    # she flies away over his head
    fly(s, C, t + 4.2, t + 7.0, 0.0, 4.6, (1.0, 8.4), (9.0, 8.4), (16.0, 8.0))
    F(N, t + 4.2, 'wow', 'wide', 'up', '!', 0.8)
    S(s, t + 4.2, ['coco', 'snappy'], 'full', move=0.8)
    # he dives after her - BELLY FLOP into a sand castle
    s.prop('sand_castle', t, t + 4.9, 2.6, 8.4, 0.0, scale=1.4)
    N.leap(t + 4.3, t + 4.9, (2.6, 8.45), height=0.9)
    N.mode(t + 4.9, t + 5.6, 'bellyslide', dir=1)
    N.slide(t + 4.9, t + 5.6, (3.0, 8.45))
    s.sfx(t + 4.9, 'crunch', 1.0)
    s.sfx(t + 4.95, 'thump', 0.8)
    s.prop('dust', t + 4.9, t + 5.6, 2.8, 8.35, 0.0, scale=1.1)
    s.shot_rect(t + 4.4, 0.0, 5.6, 8.4, -0.2, 2.6)
    # stands up wearing the castle as a hat
    s.on_actor('sand_castle', t + 5.6, t + 9.8, N, dh=1.78, dx=0.0, scale=0.55)
    F(N, t + 5.8, 'flat', 'dizzy', 'flat', 'stars', 1.2)
    S(s, t + 5.8, ['snappy'], 'medium')
    # Kiri lands next to him and laughs
    K.glide(t + 5.0, t + 6.6, (4.8, 8.8))
    K.rise(t + 5.0, t + 6.6, 3.2, 0.0)
    K.laugh(t + 6.8, t + 8.4)
    s.sfx(t + 6.8, 'kite_call', 0.6)
    s.sfx(t + 6.9, 'giggle', 0.8)
    S(s, t + 6.8, ['kiri', 'snappy'], 'medium')
    # Rex comes back down - trips over the surfboard
    fly(s, X, t + 6.0, t + 7.6, 6.5, 0.0, (7.6, 8.5))
    X.walk(t + 7.8, t + 8.4, (6.4, 8.75))
    X.fall(t + 8.4, 1.0)
    s.sfx(t + 8.4, 'bonk', 0.8)
    F(X, t + 8.4, 'wow', 'dizzy', 'up', 'stars', 1.0)
    S(s, t + 8.2, ['rex', 'kiri'], 'medium')
    # the gap WHISTLES again - the whole beach laughs
    S(s, t + 9.6, ['snappy'], 'close', dy=0.1)
    F(N, t + 9.4, 'innocent', 'open', 'up')
    whistle(s, N, t + 9.8)
    s.drop('sand_castle', t + 9.8, t + 10.4, (3.0, 8.45, 1.78), (3.5, 8.3, 0.0), scale=0.55, stay=20.0)
    s.crowd_react(t + 10.2, t + 12.2, 'laugh')
    s.sfx(t + 10.2, 'laugh', 0.9)
    K.laugh(t + 10.2, t + 11.8)
    s.shot_rect(t + 10.8, -9.0, 9.0, 8.4, -0.3, 4.0)
    # sad... sits down, mouth covered
    s.music(t + 12.4, 'sad', lead='vibes', drums='bossa', key=4, bpm=6)
    N.sit(t + 12.4, t + 17.0)
    N.gesture(t + 12.6, t + 15.0, 'cover_mouth')
    F(N, t + 12.4, 'frown', 'cry', 'sad')
    S(s, t + 12.4, ['snappy'], 'medium')
    # Kiri points at the poster: BIG SMILE CONTEST at SUNSET
    K.gesture(t + 13.6, t + 15.0, 'point', at=(7.6, 7.6, 2.4))
    s.sfx(t + 14.2, 'ding', 0.8)
    s.shot_rect(t + 14.2, 5.4, 9.8, 7.6, 0.0, 3.4)
    F(N, t + 15.2, 'wow', 'wide', 'up', '!', 0.8)
    S(s, t + 15.4, ['snappy'], 'close', dy=0.15)
    N.look_at(t + 15.2, t + 16.6, (7.6, 7.6, 2.4))
    # determined: get the tooth back before sunset!
    s.music(t + 17.0, 'heroic', lead='steel', drums='four', key=1)
    N.jump(t + 17.0, height=0.5, dur=0.5)
    N.gesture(t + 17.6, t + 18.8, 'hips')
    F(N, t + 17.6, 'grin', 'open', 'angry', 'anger', 1.0)
    S(s, t + 17.6, ['snappy', 'rex', 'kiri'], 'full')
    X.jump(t + 17.4, height=0.3, dur=0.4)
    X.gesture(t + 18.2, t + 19.2, 'thumbs_up')
    K.gesture(t + 18.2, t + 19.2, 'cheer')
    s.sfx(t + 18.4, 'kree', 0.6)
    N.gesture(t + 19.2, t + 20.4, 'point', at='right')
    S(s, t + 19.2, ['snappy'], 'medium')
    # GO! - Snappy sprints after her, Rex flies, Kiri glides
    N.face(t + 20.4, 1.0)
    N.sprint(t + 20.6, t + 23.6, (14.0, 8.7))
    fly(s, X, t + 20.4, t + 23.6, 0.0, 2.6, (14.0, 8.9))
    K.glide(t + 20.8, t + 23.6, (13.0, 9.2))
    K.rise(t + 20.8, t + 22.0, 0.0, 3.0)
    s.sfx(t + 20.6, 'whoosh', 0.8)
    S(s, t + 20.6, ['snappy', 'rex'], 'full', move=0.8)
    S(s, t + 22.2, ['snappy'], 'medium', move=0.5)
    # props of this beach visit (world props never cross scenes)
    s.prop('surfboard', t, TB, 6.2, 8.8, var=1)
    s.prop('corn_cob', t, TB, -3.9, 8.6, 0.0, scale=1.6, var=1)


# ============================================================================= B: skate park on the boardwalk
RAMP = dict(x=0.0, w=8.4, r=2.4)
RAMP_D = 9.9


def ramp_ride(a, t0, t1, xs, D=RAMP_D, lift=0.0, sfx=None, s=None):
    """ride/slide along the half-pipe surface through the x waypoints (height follows the curve)"""
    segs = [abs(xs[i + 1] - xs[i]) for i in range(len(xs) - 1)]
    tot = sum(segs) or 1.0
    t = t0
    for i, L in enumerate(segs):
        dt = (t1 - t0) * L / tot
        n = max(2, int(dt / 0.12))
        for k in range(n):
            ta, tb = t + dt * k / n, t + dt * (k + 1) / n
            xa = lerp(xs[i], xs[i + 1], k / n)
            xb = lerp(xs[i], xs[i + 1], (k + 1) / n)
            a.slide(ta, tb, (xb, D))
            a.rise(ta, tb, ramp_h(RAMP, xa) + lift, ramp_h(RAMP, xb) + lift)
        if s is not None and sfx:
            s.sfx(t, sfx[i % len(sfx)], 0.6)
        t += dt


def part_b(s, N, C, X, K):
    t = TB
    dip(s, t)
    s.music(t, 'funky', lead='pluck', bass='slap', key=-3)
    s.sfx(t + 0.5, 'surf', 0.3)
    place(C, t, -4.4, 9.95, 2.55)
    C.face(t, 0.4)
    beak(s, C, t, t + 28.2)
    F(C, t, 'grin', 'heart', 'up', 'sparkle', 1.6)
    s.sfx(t + 0.6, 'sparkle', 0.7)
    s.shot_rect(t, -9.0, 9.0, 10.0, -0.3, 4.6)
    place(N, t, -16.0, 7.2)
    place(X, t, -16.5, 8.6, 2.5)
    place(K, t, -17.0, 9.0, 3.0)
    # skid stop
    N.sprint(t + 1.0, t + 2.4, (-9.2, 7.6))
    N.slide(t + 2.4, t + 3.0, (-7.4, 8.2))
    s.sfx(t + 2.4, 'scratch', 0.9)
    s.prop('dust', t + 2.4, t + 3.0, -8.4, 8.1, 0.0, scale=0.8)
    F(N, t + 2.4, 'grin', 'wide', 'angry')
    fly(s, X, t + 1.2, t + 3.0, 2.5, 0.0, (-8.6, 8.6))
    K.glide(t + 1.4, t + 3.2, (-5.9, 8.9))
    K.rise(t + 1.4, t + 3.2, 3.0, 0.0)
    S(s, t + 2.4, ['snappy', 'rex', 'kiri'], 'full')
    N.gesture(t + 3.2, t + 4.4, 'point', at='coco')
    F(N, t + 3.2, 'frown', 'open', 'angry', '!', 0.8)
    # Coco teases with the shiny tooth
    s.shot_rect(t + 4.4, -6.4, -2.4, 9.95, 1.8, 4.2)
    C.nod(t + 4.6, t + 5.6)
    s.sfx(t + 4.8, 'coo', 0.9)
    F(C, t + 4.6, 'smirk', 'happy', 'sly')
    # Ranger Rex: "leave it to me!" - up, up... DIVE
    X.gesture(t + 5.8, t + 6.6, 'thumbs_up')
    F(X, t + 5.8, 'grin', 'open', 'angry')
    s.sfx(t + 6.0, 'kree', 0.8)
    S(s, t + 5.8, ['rex'], 'close')
    fly(s, X, t + 6.6, t + 8.2, 0.0, 6.0, (-1.4, 9.4))
    s.music(t + 8.2, 'chase', lead='organ', drums='funk', key=1, bpm=-8)
    s.shot_rect(t + 7.0, -6.0, 2.0, 9.6, 0.0, 7.4)
    X.leap(t + 8.4, t + 9.0, (-3.2, RAMP_D), height=0.1)
    X.rise(t + 8.4, t + 9.0, 6.0, ramp_h(RAMP, -3.2))
    s.sfx(t + 8.4, 'kree', 0.9)
    s.sfx(t + 8.5, 'whoosh_down', 0.9)
    F(X, t + 8.4, 'wow', 'wide', 'up')
    C.rise(t + 8.5, t + 8.9, 2.55, 3.6)
    C.gesture(t + 8.5, t + 9.6, 'flap')
    s.sfx(t + 8.5, 'flutter', 0.7)
    C.rise(t + 9.4, t + 9.8, 3.6, 2.55)
    s.sfx(t + 9.0, 'thump', 1.0)
    s.sfx(t + 9.05, 'crash', 0.5)
    # ...and swings back and forth in the half-pipe
    X.sit(t + 9.0, t + 13.6)
    ramp_ride(X, t + 9.0, t + 13.4, [-3.2, 3.2, -2.6, 2.0, -1.2, 0.5, 0.0], s=s, sfx=['slide_up', 'slide_down'])
    F(X, t + 9.2, 'wavy', 'dizzy', 'up', 'stars', 4.0)
    s.shot_rect(t + 9.0, -5.6, 5.6, RAMP_D, -0.3, 4.0)
    S(s, t + 11.6, ['rex'], 'medium')
    K.laugh(t + 11.6, t + 13.4)
    s.sfx(t + 11.8, 'giggle', 0.7)
    S(s, t + 12.6, ['kiri', 'snappy'], 'medium')
    X.walk(t + 13.8, t + 14.6, (0.0, 9.2))
    X.mode(t + 13.8, t + 14.8, 'tremble')
    # Snappy's turn: grab a skateboard - drop into the half-pipe
    s.music(t + 14.6, 'dance', lead='steel', drums='chase', bpm=12)
    s.prop('skateboard', t, t + 16.2, -5.4, 8.3, 0.0)
    F(N, t + 14.6, 'grin', 'wide', 'up', 'idea', 1.0)
    s.sfx(t + 14.6, 'ding', 0.7)
    N.waddle(t + 14.8, t + 16.0, (-5.4, 8.25))
    S(s, t + 14.8, ['snappy'], 'full')
    s.on_actor('skateboard', t + 16.2, t + 22.0, N, dh=0.0, dD=-0.04)
    N.ride(t + 16.4, t + 17.6, (0.0, RAMP_D))
    N.rise(t + 16.2, t + 16.4, 0.0, 0.1)
    s.sfx(t + 16.4, 'skate', 0.9)
    ramp_ride(N, t + 17.6, t + 22.0, [0.0, 3.9, -3.0, 4.1, -4.2], lift=0.1, s=s, sfx=['skate'])
    N.mode(t + 17.6, t + 22.0, 'float')
    F(N, t + 17.6, 'grin', 'happy', 'up', 'notes', 1.4)
    s.shot_rect(t + 17.6, -6.0, 6.0, RAMP_D, -0.3, 4.4)
    S(s, t + 19.0, ['snappy'], 'full')
    s.shot_rect(t + 20.6, -7.4, 3.6, RAMP_D, -0.3, 4.6)
    # Coco flutters up - he flies out over the lip... onto the palm tree
    C.rise(t + 21.2, t + 21.8, 2.55, 4.4)
    C.walk(t + 21.2, t + 22.6, (-1.6, 10.2), style='glide')
    C.gesture(t + 21.2, t + 22.6, 'flap')
    s.sfx(t + 21.2, 'flutter', 0.7)
    N.leap(t + 22.0, t + 23.0, (-7.7, 8.85), height=1.4)
    N.rise(t + 22.0, t + 23.0, ramp_h(RAMP, -4.2) + 0.1, 2.4)
    s.spin_drop('skateboard', t + 22.0, t + 23.2, (-4.2, RAMP_D, 2.6), (-6.4, 8.6, 0.0), arc=1.0, turns=2, stay=30.0)
    s.sfx(t + 22.0, 'whoosh_up', 0.9)
    F(N, t + 22.0, 'wow', 'wide', 'up', '!', 0.8)
    s.shot_rect(t + 22.0, -10.0, -2.0, 9.0, -0.3, 5.2)
    N.gesture(t + 23.0, t + 25.2, 'hug')
    N.mode(t + 23.0, t + 25.2, 'float')
    s.sfx(t + 23.0, 'thump', 0.8)
    N.rise(t + 23.6, t + 25.0, 2.4, 0.0)
    s.sfx(t + 23.6, 'slide_down', 0.9)
    F(N, t + 23.2, 'wavy', 'wide', 'up', 'sweat', 1.2)
    S(s, t + 23.4, ['snappy'], 'full')
    # coconuts!
    s.drop('coconut', t + 25.2, t + 25.7, (-7.9, 8.9, 6.2), (-7.7, 8.8, 1.85), scale=1.6)
    s.drop('coconut', t + 25.7, t + 26.3, (-7.7, 8.8, 1.85), (-6.6, 8.6, 0.0), arc=0.6, scale=1.6, stay=20.0)
    s.drop('coconut', t + 25.9, t + 26.4, (-8.1, 8.9, 6.2), (-7.7, 8.8, 1.85), scale=1.6)
    s.drop('coconut', t + 26.4, t + 27.0, (-7.7, 8.8, 1.85), (-8.8, 8.5, 0.0), arc=0.6, scale=1.6, stay=20.0)
    s.sfx(t + 25.7, 'bonk', 1.0)
    s.sfx(t + 26.4, 'bonk', 1.0)
    N.squash(t + 25.7, 0.85, 0.2)
    N.squash(t + 26.4, 0.85, 0.2)
    F(N, t + 25.7, 'wavy', 'dizzy', 'flat', 'stars', 1.6)
    S(s, t + 25.4, ['snappy'], 'medium')
    # Coco can't resist crumbs on the boardwalk
    s.music(t + 27.0, 'sneaky', lead='pizz', drums='tick', key=2)
    fly(s, C, t + 26.4, t + 28.0, 4.4, 0.0, (3.9, 7.0))
    for k in range(6):
        s.prop('crumb', t, t + 31.4, 4.2 + k * 0.13, 6.95 + 0.04 * (k % 2), 0.0, scale=1.3)
    s.prop('tooth', t + 28.2, t + 33.4, 2.6, 7.0, 0.0, scale=1.7)
    C.face(t + 28.2, 0.6)
    peck(s, C, t + 28.4, 8)
    s.sfx(t + 29.2, 'coo', 0.7)
    F(C, t + 28.2, 'chew', 'heart', 'up', 'heart', 1.0)
    S(s, t + 28.2, ['coco'], 'close')
    # Kiri chases, circles... dizzy... boing on the beach umbrella
    pts = [(6.6 + 2.0 * math.sin(k * 0.9), 8.3 + 0.3 * math.cos(k * 0.9)) for k in range(1, 9)]
    K.glide(t + 27.0, t + 31.0, *pts)
    K.rise(t + 27.0, t + 28.0, 0.0, 3.6)
    s.sfx(t + 27.4, 'kite_call', 0.6)
    F(K, t + 30.0, 'wavy', 'dizzy', 'up', 'stars', 1.0)
    K.walk(t + 31.0, t + 31.5, (9.2, 7.95), style='glide')
    K.rise(t + 31.0, t + 31.5, 3.6, 2.7)
    for k, (ta, h0, h1) in enumerate(((31.5, 2.7, 3.7), (31.9, 3.7, 2.7), (32.3, 2.7, 3.2), (32.6, 3.2, 2.7))):
        K.rise(t + ta, t + ta + (0.4 if k < 2 else 0.3), h0, h1)
        if h1 < h0:
            s.sfx(t + ta + 0.35, 'boing', 0.8)
    K.walk(t + 33.0, t + 33.6, (10.2, 7.9), style='glide')
    K.rise(t + 33.0, t + 33.6, 2.7, 0.0)
    K.fall(t + 33.6, 1.2)
    s.sfx(t + 33.6, 'thump', 0.7)
    s.shot_rect(t + 31.0, 6.4, 12.0, 8.0, -0.3, 4.6)
    # Snappy and Rex sneak up on the tooth from both sides...
    N.tiptoe(t + 27.6, t + 32.6, (1.6, 7.3))
    F(N, t + 27.6, 'smirk', 'open', 'sly')
    X.waddle(t + 29.0, t + 32.6, (3.9, 7.6))
    F(X, t + 29.0, 'smirk', 'open', 'sly')
    S(s, t + 30.0, ['snappy', 'coco', 'rex'], 'full')
    # ...both dive - BONK - the tooth flips into the half-pipe
    N.leap(t + 32.8, t + 33.3, (2.25, 7.05), height=0.4)
    X.leap(t + 32.8, t + 33.3, (2.95, 7.1), height=0.4)
    s.sfx(t + 33.3, 'bonk', 1.0)
    s.shake(t + 33.3, 5, 0.3)
    N.fall(t + 33.3, 1.2)
    X.fall(t + 33.3, 1.2)
    F(N, t + 33.3, 'wavy', 'dizzy', 'up', 'stars', 1.2)
    F(X, t + 33.3, 'wavy', 'dizzy', 'up', 'stars', 1.2)
    C.jump(t + 33.3, height=0.5, dur=0.4)
    F(C, t + 33.3, 'wow', 'wide', 'up', '!', 0.6)
    s.shot_rect(t + 32.8, 0.0, 5.4, 7.2, -0.3, 2.6)
    s.spin_drop('tooth', t + 33.4, t + 34.4, (2.6, 7.0, 0.1), (0.0, RAMP_D, 0.15), arc=1.6, turns=3, scale=1.7)
    for k, (xa, xb) in enumerate(((0.0, 2.6), (2.6, -2.0), (-2.0, 1.2), (1.2, -0.5), (-0.5, 0.2))):
        ta = t + 34.4 + k * 0.5
        s.drop('tooth', ta, ta + 0.5, (xa, RAMP_D, ramp_h(RAMP, xa)), (xb, RAMP_D, ramp_h(RAMP, xb)), arc=0.001, scale=1.7)
    s.prop('tooth', t + 36.9, t + 37.0, 0.2, RAMP_D, 0.15, scale=1.7)
    s.sfx(t + 34.4, 'tick', 0.6)
    s.sfx(t + 35.4, 'tick', 0.6)
    s.shot_rect(t + 34.4, -4.6, 4.6, RAMP_D, -0.3, 3.4)
    # Snappy grabs it! ...for one second
    N.sprint(t + 35.0, t + 36.6, (0.4, RAMP_D - 0.05))
    N.gesture(t + 36.6, t + 37.0, 'reach', at=(0.2, RAMP_D, 0.2))
    N.hold(t + 37.0, t + 39.8, 'tooth', 'R')
    N.gesture(t + 37.2, t + 39.8, 'hold_up', hand='R')
    s.music(t + 37.0, 'victory', lead='steel', key=-2)
    F(N, t + 37.2, 'grin', 'happy', 'up', 'sparkle', 1.4)
    S(s, t + 37.2, ['snappy'], 'medium')
    place(C, t + 37.0, 3.9, 7.0)
    fly(s, C, t + 37.6, t + 39.8, 0.0, 1.6, (1.2, RAMP_D - 0.2))
    s.sfx(t + 39.8, 'whoosh', 0.9)
    beak(s, C, t + 39.8, TC)
    fly(s, C, t + 40.0, t + 42.6, 1.6, 5.0, (6.0, 9.6), (15.0, 9.6))
    F(C, t + 39.8, 'grin', 'happy', 'sly')
    S(s, t + 39.4, ['snappy', 'coco'], 'medium')
    F(N, t + 40.0, 'flat', 'wide', 'flat', '?', 1.0)
    s.sfx(t + 40.2, 'fail', 0.8)
    S(s, t + 40.4, ['snappy'], 'close', dy=0.1)
    s.music(t + 41.0, 'silly', lead='organ', bass='slap', key=3)
    whistle(s, N, t + 41.6)
    s.crowd_react(t + 42.0, t + 43.8, 'laugh')
    s.sfx(t + 42.0, 'laugh', 0.8)
    # back on the board - after her!
    N.waddle(t + 43.6, t + 45.4, (-6.2, 8.6))
    S(s, t + 43.6, ['snappy'], 'full', move=0.6)
    X.walk(t + 43.6, t + 44.6, (1.0, 8.0))
    K.walk(t + 43.0, t + 44.4, (8.0, 8.2))
    s.music(t + 45.6, 'party', lead='pluck', drums='funk', key=-1)
    s.on_actor('skateboard', t + 45.6, TC, N, dh=0.0, dD=-0.04)
    N.rise(t + 45.4, t + 45.6, 0.0, 0.1)
    N.ride(t + 46.0, t + 52.8, (16.0, 7.2))
    s.sfx(t + 46.0, 'skate', 0.9)
    s.sfx(t + 47.6, 'skate', 0.8)
    s.sfx(t + 51.0, 'skate', 0.8)
    N.jump(t + 49.4, height=0.9, dur=0.55)             # ollie over the plant pot
    s.sfx(t + 49.4, 'boing', 0.5)
    s.prop('plant_pot', t, TC, 6.6, 7.4, 0.0, scale=1.0)
    F(N, t + 46.0, 'grin', 'happy', 'angry')
    fly(s, X, t + 46.0, t + 52.8, 0.0, 2.8, (16.0, 8.4))
    K.glide(t + 46.4, t + 52.8, (15.0, 8.8))
    K.rise(t + 46.4, t + 48.0, 0.0, 3.4)
    S(s, t + 46.0, ['snappy', 'rex'], 'full', move=0.8)
    S(s, t + 49.0, ['snappy'], 'medium', move=0.4)
    S(s, t + 51.0, ['snappy', 'kiri'], 'full', move=0.6)


# ============================================================================= C: cable car street
def lin_fn(t0, t1, a, b):
    return lambda t: lerp(a, b, sstep(clamp((t - t0) / max(1e-6, t1 - t0))))


def part_c(s, N, C, X, K, CC):
    t = TC
    dip(s, t)
    s.music(t, 'city', lead='steel', drums='bossa', key=3)
    for k in range(12):
        s.sfx(t + k * 4.0, 'clang', 0.35)
    walkers(s, t, t + 50, 9, 3.6, 6.4, 1770, x0=-20.0, x1=40.0)
    # the cable car: -14 -> 4 (stop) ... 4 -> 26 (top of the hill)
    CC.at(t, -14.0, 9.6)
    CC.move(t, t + 11.0, (4.0, 9.6))
    CC.move(t + 27.6, t + 38.6, (26.0, 9.6))
    s.on_actor('cable_car', t, TD, CC.c, dh=0.0, dD=0.4)
    s.sfx(t + 0.6, 'cablebell', 0.9)
    place(C, t, -12.8, 9.9, 3.25)
    ride_on(C, t, t + 16.0, CC, dx=lin_fn(t + 7.2, t + 7.8, 1.2, 2.6), dD=0.3, h=3.25, smooth=False)
    beak(s, C, t, t + 17.6)
    F(C, t, 'grin', 'happy', 'up')
    S(s, t, ['coco'], 'full')
    # Snappy skates in on the sidewalk, jumps onto the rear step
    place(N, t, -20.0, 6.0, 0.1)
    s.on_actor('skateboard', t, t + 5.0, N, dh=-0.1, dD=-0.04)
    N.ride(t + 1.0, t + 5.0, (-8.8, 8.3))
    s.sfx(t + 1.0, 'skate', 0.9)
    s.sfx(t + 3.2, 'skate', 0.8)
    F(N, t + 1.0, 'grin', 'open', 'angry')
    place(X, t, -21.0, 6.6, 2.6)
    fly(s, X, t + 1.0, t + 6.0, 2.6, 2.8, (-6.0, 7.4))
    place(K, t, -22.0, 7.2, 3.4)
    K.glide(t + 1.6, t + 6.4, (-7.0, 7.8))
    S(s, t + 2.0, ['snappy'], 'full', move=0.6)
    s.drop('skateboard', t + 5.0, t + 7.0, (-8.8, 8.3, 0.0), (-4.2, 7.0, 0.0), stay=30.0)
    N.leap(t + 5.0, t + 5.6, (-14.0 + 18.0 * 5.6 / 11.0 - 2.9, 9.55), height=0.5)
    N.rise(t + 5.0, t + 5.6, 0.1, 0.45)
    ride_on(N, t + 5.6, t + 9.0, CC, dx=-2.9, dD=-0.05, h=0.45, smooth=False)
    s.on_actor('cable_front', t + 5.6, t + 9.0, N, dh=0.0, dD=-0.06)
    s.sfx(t + 5.6, 'thump', 0.7)
    s.sfx(t + 6.0, 'cablebell', 0.9)
    N.gesture(t + 6.0, t + 7.2, 'wave', hand='R')
    F(N, t + 6.0, 'grin', 'happy', 'up')
    S(s, t + 5.8, ['snappy'], 'medium')
    F(C, t + 7.0, 'wow', 'wide', 'up', '!', 0.8)
    S(s, t + 7.2, ['coco', 'snappy'], 'full')
    # climbs up onto the roof, sneaks towards her
    ride_on(N, t + 9.0, t + 11.0, CC, dx=lin_fn(t + 10.2, t + 11.0, -2.9, 0.6), dD=0.25,
            h=lin_fn(t + 9.0, t + 10.2, 0.45, 3.25), smooth=False)
    N.mode(t + 9.0, t + 10.2, 'climb')
    s.sfx(t + 9.2, 'creak', 0.6)
    F(N, t + 10.2, 'smirk', 'open', 'sly')
    S(s, t + 9.4, ['snappy', 'coco'], 'full')
    # BRAKE! - he flies off the front onto the road
    s.music(t + 11.0, 'chase', lead='brass', drums='chase', key=-1)
    s.sfx(t + 11.0, 'brake', 1.0)
    s.sfx(t + 11.1, 'cablebell', 0.8)
    s.shake(t + 11.0, 6, 0.3)
    N.teleport(t + 11.0, 4.6, 9.85)
    N.rise(t + 11.0, t + 11.9, 3.25, 0.0)
    N.leap(t + 11.0, t + 11.9, (9.0, 9.0), height=0.6)
    N.spin(t + 11.0, t + 11.8, 1)
    N.fall(t + 11.9, 1.0)
    s.sfx(t + 11.9, 'thump', 1.0)
    F(N, t + 11.0, 'wow', 'wide', 'up')
    s.shot_rect(t + 11.0, 0.0, 11.0, 9.4, -0.3, 4.6)
    C.laugh(t + 11.4, t + 13.0)
    # a car comes - HONK - Ranger Rex stops the traffic
    s.drop('car', t + 12.0, t + 13.6, (24.0, 8.7, 0.0), (12.6, 8.7, 0.0), var=13)
    s.prop('car', t + 13.6, t + 15.4, 12.6, 8.7, 0.0, var=13)
    s.drop('car', t + 15.4, t + 18.0, (12.6, 8.7, 0.0), (-30.0, 8.7, 0.0), var=13)
    s.sfx(t + 12.4, 'horn', 1.0)
    s.sfx(t + 13.0, 'horn', 1.0)
    F(N, t + 12.6, 'wow', 'wide', 'up', '!', 0.8)
    N.sprint(t + 13.0, t + 13.8, (7.6, 6.6))
    S(s, t + 12.4, ['snappy'], 'full')
    fly(s, X, t + 12.0, t + 13.2, 2.8, 0.0, (10.6, 7.8))
    X.gesture(t + 13.2, t + 14.6, 'stop', hand='R')
    s.sfx(t + 13.6, 'brake', 0.9)
    F(X, t + 13.2, 'frown', 'open', 'angry')
    s.shot_rect(t + 13.4, 6.0, 15.0, 8.2, -0.3, 3.6)
    X.gesture(t + 14.8, t + 15.6, 'point', at='left')
    F(X, t + 14.8, 'grin', 'open', 'up')
    s.sfx(t + 15.4, 'horn', 0.5)
    # Coco spots a dropped sandwich... and puts the tooth down (crumbs!)
    s.music(t + 16.0, 'sneaky', lead='marimba', drums='sneak', key=1)
    hop_off(C, t + 16.0, CC, dx=2.6, dD=0.3, h=3.25)
    fly(s, C, t + 16.0, t + 17.4, 3.25, 0.0, (2.2, 6.0))
    s.prop('sandwich', t, t + 21.0, 2.6, 5.9, 0.0, scale=1.6)
    for k in range(5):
        s.prop('crumb', t, t + 21.0, 2.9 + k * 0.12, 5.85, 0.0, scale=1.3)
    s.prop('tooth', t + 17.6, t + 21.6, 1.8, 5.9, 0.0, scale=1.7)
    C.face(t + 17.4, 0.6)
    peck(s, C, t + 17.8, 9)
    F(C, t + 17.6, 'chew', 'heart', 'up', 'heart', 1.0)
    s.sfx(t + 18.4, 'coo', 0.7)
    S(s, t + 17.6, ['coco'], 'close')
    N.tiptoe(t + 18.2, t + 21.0, (1.0, 6.6))
    F(N, t + 18.2, 'smirk', 'open', 'sly')
    S(s, t + 19.0, ['snappy', 'coco'], 'medium')
    # Kiri swoops in "to help" and grabs it first!
    place(K, t + 18.0, -8.0, 6.2, 4.0)
    K.glide(t + 20.2, t + 21.4, (1.8, 6.0))
    K.rise(t + 20.2, t + 21.4, 4.0, 0.2)
    s.sfx(t + 20.4, 'whoosh_down', 0.8)
    N.gesture(t + 21.0, t + 21.6, 'reach', at=(1.8, 5.9, 0.1))
    s.on_actor('tooth', t + 21.6, t + 26.4, K, dh=1.26, dD=-0.1, scale=1.3)
    K.glide(t + 21.6, t + 23.0, (5.0, 6.6))
    K.rise(t + 21.6, t + 23.0, 0.2, 3.8)
    F(K, t + 21.6, 'grin', 'happy', 'up', 'sparkle', 1.0)
    F(N, t + 21.6, 'flat', 'wide', 'flat', '?', 1.0)
    s.sfx(t + 21.8, 'fail', 0.6)
    S(s, t + 21.4, ['kiri', 'snappy'], 'full')
    # Kiri shows off: circle... circle... dizzy
    s.music(t + 23.0, 'carnival', lead='flute', key=-2, bpm=-10)
    pts = [(4.0 + 2.2 * math.sin(k * 0.85), 6.6 + 0.3 * math.cos(k * 0.85)) for k in range(1, 9)]
    K.glide(t + 23.0, t + 26.4, *pts)
    s.sfx(t + 23.2, 'kite_call', 0.8)
    F(K, t + 23.0, 'grin', 'happy', 'up', 'notes', 1.2)
    F(K, t + 25.4, 'wavy', 'dizzy', 'up', 'stars', 1.4)
    S(s, t + 23.0, ['kiri'], 'full')
    fly(s, C, t + 24.8, t + 26.4, 0.0, 3.8, (pts[-1][0] + 0.4, pts[-1][1] - 0.1))
    beak(s, C, t + 26.4, TD)
    s.sfx(t + 26.4, 'pop', 0.7)
    F(C, t + 26.4, 'grin', 'happy', 'sly')
    S(s, t + 25.6, ['kiri', 'coco'], 'full')
    K.walk(t + 26.6, t + 27.4, (4.6, 7.15), style='glide')
    K.rise(t + 26.6, t + 27.4, 3.8, 0.5)
    K.sit(t + 27.4, t + 29.0)
    s.sfx(t + 27.4, 'bonk', 0.8)
    N.gesture(t + 26.8, t + 28.0, 'facepalm')
    F(N, t + 26.8, 'flat', 'closed', 'flat')
    S(s, t + 27.0, ['snappy', 'kiri'], 'medium')
    # the cable car leaves - Coco hops back on its roof - Snappy RUNS and jumps on again
    def car_x(tt):
        return 4.0 + 22.0 * clamp((tt - (t + 27.6)) / 11.0)
    s.music(t + 27.6, 'chase', lead='pluck', drums='four', key=4, bpm=-6)
    s.sfx(t + 27.6, 'cablebell', 0.9)
    fly(s, C, t + 27.0, t + 28.6, 3.8, 3.25, (car_x(t + 28.6) + 1.2, 9.9))
    ride_on(C, t + 28.6, t + 35.0, CC, dx=1.2, dD=0.3, h=3.25)
    N.run(t + 28.0, t + 29.6, (car_x(t + 30.2) - 3.5, 8.6))
    N.leap(t + 29.6, t + 30.2, (car_x(t + 30.2) - 2.9, 9.55), height=0.5)
    N.rise(t + 29.6, t + 30.2, 0.0, 0.45)
    ride_on(N, t + 30.2, t + 38.6, CC, dx=-2.9, dD=-0.05, h=0.45, smooth=False)
    s.on_actor('cable_front', t + 30.2, t + 38.6, N, dh=0.0, dD=-0.06)
    S(s, t + 28.0, ['snappy'], 'full', move=0.5)
    fly(s, X, t + 29.0, t + 38.6, 0.0, 3.0, (24.0, 8.4))
    K.glide(t + 29.4, t + 38.6, (23.0, 9.0))
    K.rise(t + 29.4, t + 31.0, 0.5, 3.4)
    # downhill! the wind blows him flat on the step
    N.mode(t + 31.0, t + 34.6, 'float')
    N.gesture(t + 31.0, t + 34.6, 'hold_up', hand='R')
    F(N, t + 31.0, 'wavy', 'wide', 'up', 'sweat', 1.2)
    s.sfx(t + 31.0, 'wind', 0.9)
    s.sfx(t + 32.2, 'cablebell', 0.8)
    S(s, t + 31.0, ['snappy'], 'close', dy=0.1)
    S(s, t + 33.0, ['snappy', 'coco'], 'full')
    # Coco flies ahead towards the big bridge
    hop_off(C, t + 35.0, CC, dx=1.2, dD=0.3, h=3.25)
    fly(s, C, t + 35.0, t + 37.6, 3.25, 5.0, (40.0, 9.0))
    S(s, t + 35.2, ['coco'], 'full', move=0.6)
    # top of the hill: BRAKE - he's thrown off - TAIL SLED down the steep sidewalk
    s.music(t + 38.6, 'silly', lead='steel', key=5, bpm=8)
    s.sfx(t + 38.6, 'brake', 1.0)
    s.shake(t + 38.6, 5, 0.3)
    N.teleport(t + 38.6, car_x(t + 38.6) - 2.9, 9.5)
    N.rise(t + 38.6, t + 38.61, 0.45, 0.45)
    N.leap(t + 38.6, t + 39.6, (30.4, 7.4), height=1.0)
    N.rise(t + 39.6, t + 39.61, 0.0, 0.0)
    F(N, t + 38.6, 'wow', 'wide', 'up')
    s.shot_rect(t + 38.6, 20.0, 32.0, 8.4, -0.3, 4.6)
    N.sit(t + 39.6, t + 44.4)
    N.slide(t + 39.7, t + 44.4, (46.0, 7.0))
    N.gesture(t + 40.0, t + 44.0, 'cheer')
    F(N, t + 40.0, 'laugh', 'happy', 'up')
    s.sfx(t + 39.7, 'slide_down', 0.8)
    s.sfx(t + 41.0, 'scratch', 0.7)
    s.sfx(t + 42.6, 'scratch', 0.7)
    for k in range(9):
        x = 30.4 + k * 1.75
        s.prop('dust', t + 39.8 + k * 0.5, t + 40.4 + k * 0.5, x, 7.3, 0.0, scale=0.7)
    S(s, t + 39.8, ['snappy'], 'medium', move=0.3)
    S(s, t + 42.0, ['snappy'], 'full', move=0.3)
    # out of breath - whistle
    S(s, t + 44.4, ['snappy'], 'close', dy=0.1)
    whistle(s, N, t + 45.0)
    fly(s, X, t + 41.0, t + 44.6, 3.0, 0.0, (47.6, 7.4))
    K.glide(t + 41.4, t + 44.8, (44.6, 7.6))
    K.rise(t + 41.4, t + 44.8, 3.4, 0.0)
    X.laugh(t + 45.6, t + 46.8)
    K.laugh(t + 45.6, t + 46.8)
    s.sfx(t + 45.8, 'giggle', 0.7)
    S(s, t + 45.6, ['snappy', 'rex', 'kiri'], 'full')
    # Rex points the way - the bridge!
    s.music(t + 46.8, 'heroic', lead='pluck', drums='march', key=-2)
    X.gesture(t + 46.8, t + 48.0, 'point', at='right')
    s.sfx(t + 47.0, 'kree', 0.6)
    F(N, t + 47.6, 'grin', 'open', 'angry')
    N.sprint(t + 48.0, t + 50.0, (56.0, 7.4))
    fly(s, X, t + 48.2, t + 50.0, 0.0, 2.6, (56.0, 7.8))
    K.glide(t + 48.4, t + 50.0, (55.0, 8.0))
    K.rise(t + 48.4, t + 50.0, 0.0, 3.0)
    S(s, t + 48.0, ['snappy', 'rex'], 'full', move=0.5)


# ============================================================================= D: the giant red bridge in the fog
def traffic(s, t0, t1, seed, skip=()):
    """cars passing on both lanes (props)"""
    rng = random.Random(seed)
    t = t0
    while t < t1:
        lane = rng.random() < 0.5
        if not any(a <= t < b for (a, b) in skip):
            if lane:
                s.drop('car', t, t + 4.0, (-34.0, 9.6, 0.0), (34.0, 9.6, 0.0), var=rng.randint(0, 5))
            else:
                s.drop('car', t, t + 4.0, (34.0, 11.4, 0.0), (-34.0, 11.4, 0.0), var=10 + rng.randint(0, 5))
            if rng.random() < 0.4:
                s.sfx(t + 2.0, 'traffic', 0.5)
        t += rng.uniform(2.2, 4.0)


def part_d(s, N, C, X, K, P1, P2, CC):
    t = TD
    dip(s, t)
    s.music(t, 'adventure', lead='steel', drums='toms', key=-4)
    s.sfx(t + 0.5, 'foghorn', 0.9)
    s.sfx(t + 1.0, 'wind', 0.6)
    traffic(s, t, t + 72.0, 1771, skip=[(t + 5.0, t + 17.0), (t + 44.0, t + 53.0)])
    LAMP = (5.3, 7.95, 4.18)
    place(C, t, *LAMP)
    beak(s, C, t, t + 22.6)
    place(N, t, -16.0, 6.0)
    place(X, t, -17.0, 6.4, 2.6)
    place(K, t, -18.0, 6.8, 3.2)
    N.walk(t, t + 3.2, (-3.0, 6.2))
    fly(s, X, t, t + 3.4, 2.6, 0.0, (-5.0, 6.6))
    K.glide(t + 0.3, t + 3.6, (-6.4, 7.0))
    K.rise(t + 0.3, t + 3.6, 3.2, 0.0)
    s.shot_rect(t, -14.0, 14.0, 9.0, -0.4, 9.0)
    S(s, t + 2.4, ['snappy', 'rex', 'kiri'], 'full', move=0.6)
    F(N, t + 2.4, 'frown', 'open', 'angry')
    S(s, t + 3.6, ['coco'], 'close')
    F(C, t + 3.6, 'smirk', 'happy', 'sly')
    s.sfx(t + 3.8, 'coo', 0.9)
    N.gesture(t + 4.6, t + 5.6, 'point', at='coco')
    S(s, t + 4.6, ['snappy', 'coco'], 'full')
    # FOG rolls in
    s.music(t + 6.0, 'cave', lead='steel', drums='tick', key=2)
    s.sfx(t + 6.2, 'foghorn', 1.0)
    F(N, t + 6.4, 'wow', 'wide', 'up', '?', 1.2)
    F(X, t + 6.4, 'wow', 'wide', 'up')
    S(s, t + 6.4, ['snappy', 'rex', 'kiri'], 'full')
    # conga line in the fog: Snappy, Rex holding his tail, Kiri holding Rex
    N.tiptoe(t + 8.0, t + 12.0, (1.5, 7.0), (4.6, 7.6))
    N.gesture(t + 8.0, t + 12.0, 'reach')
    X.waddle(t + 8.4, t + 12.2, (0.0, 6.9), (3.0, 7.4))
    X.gesture(t + 8.4, t + 12.2, 'reach')
    K.tiptoe(t + 8.8, t + 12.4, (-1.4, 6.9), (1.5, 7.3))
    K.gesture(t + 8.8, t + 12.4, 'reach')
    S(s, t + 8.2, ['snappy', 'rex', 'kiri'], 'full', move=0.8)
    F(N, t + 8.0, 'flat', 'wide', 'up')
    s.sfx(t + 9.0, 'foghorn', 0.7)
    # BONK into the lamp post - Coco giggles on top of it
    s.sfx(t + 12.0, 'bonk', 1.0)
    N.squash(t + 12.0, 0.85, 0.2)
    F(N, t + 12.0, 'wavy', 'dizzy', 'up', 'stars', 1.0)
    S(s, t + 12.0, ['snappy'], 'medium')
    C.laugh(t + 12.4, t + 13.8)
    s.sfx(t + 12.5, 'coo', 0.7)
    # ...and off they wander into the ROAD
    N.tiptoe(t + 13.0, t + 17.0, (6.0, 7.5), (7.8, 9.4), (10.6, 9.8))
    X.waddle(t + 13.2, t + 17.2, (6.2, 9.2), (9.0, 9.8))
    K.tiptoe(t + 13.4, t + 17.4, (4.6, 9.0), (7.4, 9.8))
    N.gesture(t + 13.0, t + 17.0, 'reach')
    S(s, t + 13.0, ['snappy', 'rex', 'kiri'], 'full', move=1.0)
    # the fog lifts: they're in the middle of the road - HONK!
    s.drop('car', t + 17.6, t + 22.6, (34.0, 10.1, 0.0), (-30.0, 10.1, 0.0), var=12)
    s.sfx(t + 18.0, 'horn', 1.0)
    s.sfx(t + 18.5, 'horn', 1.0)
    F(N, t + 17.8, 'wow', 'wide', 'up', '!', 0.8)
    F(X, t + 17.8, 'wow', 'wide', 'up', '!', 0.8)
    F(K, t + 17.8, 'wow', 'wide', 'up', '!', 0.8)
    s.shot_rect(t + 17.8, 2.0, 18.0, 9.8, -0.3, 4.4)
    N.sprint(t + 18.6, t + 19.6, (8.6, 6.2))
    fly(s, X, t + 18.6, t + 19.6, 0.0, 0.0, (6.8, 6.4))
    K.sprint(t + 18.7, t + 19.7, (5.0, 6.6))
    s.sfx(t + 19.2, 'whoosh', 1.0)
    S(s, t + 19.4, ['snappy', 'rex', 'kiri'], 'full')
    # panting -> WHISTLE; Coco laughs
    S(s, t + 20.6, ['snappy'], 'close', dy=0.1)
    whistle(s, N, t + 21.0, shy=False)
    C.laugh(t + 21.6, t + 22.6)
    # Coco flies to the near railing by the big cable
    fly(s, C, t + 22.6, t + 24.2, 4.18, 1.1, (CABLE_X + 0.6, RAIL_D + 0.05))
    beak(s, C, t + 22.6, TE)
    S(s, t + 23.0, ['coco'], 'full')
    s.music(t + 24.2, 'sneaky', lead='flute', drums='sneak', key=-3)
    N.tiptoe(t + 24.4, t + 26.0, (CABLE_X + 1.6, RAIL_D + 0.4))
    F(N, t + 24.4, 'smirk', 'open', 'sly')
    S(s, t + 24.4, ['snappy', 'coco'], 'medium')
    N.leap(t + 26.0, t + 26.6, (CABLE_X + 0.25, RAIL_D + 0.15), height=0.4)
    fly(s, C, t + 26.0, t + 26.8, 1.1, 3.8, (CABLE_X - 0.3, RAIL_D + 0.05))
    F(C, t + 26.0, 'grin', 'happy', 'sly')
    # he climbs the bridge cable...
    N.climb(t + 26.8, t + 29.0, 0.0, 2.4)
    s.sfx(t + 27.0, 'creak', 0.6)
    s.sfx(t + 28.0, 'creak', 0.6)
    s.shot_rect(t + 26.8, -6.0, 2.0, RAIL_D + 0.2, 0.0, 5.0)
    fly(s, C, t + 28.6, t + 29.4, 3.8, 4.8, (CABLE_X - 0.6, RAIL_D + 0.05))
    # ...and hangs by one hand in the wind (the moment from the start)
    s.music(t + 29.0, 'tension', lead='brass', drums='chase', key=3)
    N.mode(t + 29.0, t + 33.0, 'float')
    N.gesture(t + 29.0, t + 33.0, 'hold_up', hand='L')
    N.slide(t + 29.0, t + 30.0, (CABLE_X + 0.6, RAIL_D + 0.15))
    N.slide(t + 30.0, t + 31.2, (CABLE_X - 0.1, RAIL_D + 0.15))
    N.slide(t + 31.2, t + 33.0, (CABLE_X + 0.25, RAIL_D + 0.15))
    F(N, t + 29.0, 'wavy', 'wide', 'up', 'sweat', 2.0)
    s.sfx(t + 29.0, 'wind', 1.0)
    s.sfx(t + 30.4, 'horn', 0.5)
    s.shot_rect(t + 29.0, -4.4, 1.0, RAIL_D + 0.2, -0.2, 4.8)
    s.shot_rect(t + 31.0, -5.6, 2.6, RAIL_D + 0.2, -0.2, 5.6)
    # slides down the cable
    N.rise(t + 33.0, t + 34.4, 2.4, 0.0)
    N.gesture(t + 33.0, t + 34.4, 'hold_up', hand='L')
    s.sfx(t + 33.0, 'slide_down', 0.9)
    N.sit(t + 34.4, t + 35.6)
    s.sfx(t + 34.4, 'thump', 0.8)
    F(N, t + 34.4, 'wavy', 'dizzy', 'flat', 'stars', 1.0)
    S(s, t + 33.4, ['snappy'], 'full')
    fly(s, C, t + 35.0, t + 37.4, 4.8, 5.0, (14.0, 4.6))
    # Kiri's idea: spread the wings like a KITE - Snappy holds her feet
    F(K, t + 36.0, 'grin', 'wide', 'up', 'idea', 1.0)
    s.sfx(t + 36.0, 'ding', 0.8)
    K.walk(t + 35.0, t + 36.0, (CABLE_X + 2.4, RAIL_D + 0.4))
    S(s, t + 36.0, ['kiri', 'snappy'], 'medium')
    K.gesture(t + 36.8, t + 43.0, 'arms_up')
    s.sfx(t + 36.8, 'wind', 1.0)
    K.walk(t + 37.0, t + 43.0, (10.0, RAIL_D + 0.5), style='glide')
    K.rise(t + 37.0, t + 38.4, 0.0, 3.4)
    s.music(t + 37.2, 'dreamy', lead='steel', drums='bossa', key=5)
    N.carried_by(t + 37.2, t + 43.0, K, dx=0.0, dD=0.05, h=-2.25)
    N.gesture(t + 37.2, t + 43.0, 'arms_up')
    F(N, t + 37.4, 'grin', 'happy', 'up', 'notes', 1.4)
    F(K, t + 37.4, 'grin', 'happy', 'up')
    s.sfx(t + 37.4, 'kite_call', 0.7)
    S(s, t + 37.6, ['kiri', 'snappy'], 'full', move=0.8)
    S(s, t + 40.6, ['snappy'], 'medium', move=0.4)
    # the wind stops - DROP
    F(K, t + 42.6, 'wow', 'wide', 'up', '!', 0.6)
    F(N, t + 42.8, 'wow', 'wide', 'up')
    K.rise(t + 43.0, t + 43.6, 3.4, 0.0)
    N.teleport(t + 43.0, 10.0, RAIL_D + 0.55)
    N.rise(t + 43.0, t + 43.4, 1.15, 0.0)
    N.fall(t + 43.4, 1.2)
    K.fall(t + 43.6, 1.2)
    s.sfx(t + 43.4, 'thump', 1.0)
    s.sfx(t + 43.6, 'thump', 0.7)
    s.shot_rect(t + 43.0, 6.4, 13.6, RAIL_D + 0.5, -0.3, 3.4)
    # Rex dive-bombs Coco... lands on the roof of a passing car and rides away dizzy
    s.music(t + 45.0, 'chase', lead='flute', drums='funk', key=-5)
    CAR = Carrier(s, -30.0, 9.6)
    CAR.at(t + 44.0, -30.0, 9.6)
    CAR.move(t + 44.0, t + 52.0, (40.0, 9.6))
    s.on_actor('car', t + 44.0, t + 52.0, CAR.c, dh=0.0, dD=0.05, var=2)
    place(X, t + 44.0, 6.4, 6.6, 0.0)
    fly(s, X, t + 44.2, t + 45.6, 0.0, 5.4, (8.0, 8.0))
    place(C, t + 44.0, 2.0, 9.0, 5.0)
    fly(s, C, t + 44.0, t + 48.4, 5.0, 5.2, (14.0, 9.0), (22.0, 9.6))
    S(s, t + 44.2, ['rex', 'coco'], 'wide')
    car_x = lambda tt: -30.0 + 70.0 * clamp((tt - (t + 44.0)) / 8.0)
    crash(s, X, t + 46.2, (car_x(t + 47.0), 9.65), 5.4, dur=0.8)
    ride_on(X, t + 47.0, t + 52.0, CAR, dx=-0.3, dD=0.0, h=1.45, smooth=False)
    X.sit(t + 47.0, t + 52.0)
    X.gesture(t + 48.0, t + 51.0, 'wave', hand='R')
    s.sfx(t + 47.4, 'horn', 0.8)
    s.shot_rect(t + 46.2, -2.0, 14.0, 9.6, -0.3, 5.6)
    F(N, t + 47.4, 'o', 'wide', 'up')
    F(K, t + 47.4, 'o', 'wide', 'up')
    S(s, t + 48.6, ['snappy', 'kiri'], 'medium')
    S(s, t + 49.8, ['rex'], 'full', move=0.5)
    # Rex comes back flying, hat crooked
    hop_off(X, t + 52.0, CAR, dx=-0.3, dD=0.0, h=1.45)
    place(X, t + 52.0, 26.0, 7.0, 4.0)
    fly(s, X, t + 52.4, t + 55.0, 4.0, 0.0, (11.4, 6.6))
    F(X, t + 54.6, 'innocent', 'dizzy', 'sad', 'stars', 1.2)
    S(s, t + 54.4, ['rex', 'snappy', 'kiri'], 'full')
    N.gesture(t + 55.2, t + 56.2, 'facepalm')
    # all together: march along the bridge after her
    s.music(t + 56.4, 'heroic', lead='marimba', drums='march', key=4)
    N.walk(t + 57.0, t + 64.0, (34.0, 6.4))
    X.waddle(t + 57.2, t + 64.0, (32.4, 6.8))
    K.bobwalk(t + 57.4, t + 64.0, (30.8, 7.0))
    F(N, t + 57.0, 'grin', 'open', 'angry')
    S(s, t + 57.0, ['snappy', 'rex', 'kiri'], 'full', move=1.0)
    s.sfx(t + 59.0, 'foghorn', 0.7)
    s.shot_rect(t + 60.0, 4.0, 30.0, 10.0, -0.4, 10.0, move=2.0)
    # Coco loops in the air ahead and heads for the forest
    place(C, t + 60.0, 34.0, 8.0, 5.0)
    C.spin(t + 62.0, t + 63.0, 1)
    fly(s, C, t + 61.0, t + 66.0, 5.0, 7.0, (60.0, 9.0))
    S(s, t + 64.0, ['snappy', 'coco'], 'wide')
    N.gesture(t + 65.0, t + 66.4, 'point', at='right')
    F(N, t + 65.0, 'grin', 'open', 'angry', 'anger', 1.0)
    N.sprint(t + 66.6, t + 72.0, (60.0, 6.6))
    fly(s, X, t + 66.6, t + 72.0, 0.0, 2.6, (60.0, 7.0))
    K.glide(t + 66.8, t + 72.0, (59.0, 7.4))
    K.rise(t + 66.8, t + 68.0, 0.0, 3.2)
    S(s, t + 66.6, ['snappy'], 'full', move=0.6)


# ============================================================================= E: giant redwoods
def part_e(s, N, C, X, K, P1, P2, CC):
    t = TE
    dip(s, t)
    s.music(t, 'dreamy', lead='marimba', drums='bossa', key=-3)
    s.sfx(t + 0.3, 'wind', 0.5)
    for k in range(10):
        s.sfx(t + 1.0 + k * 5.5, 'bird', 0.5)
    place(N, t, -15.0, 6.6)
    place(X, t, -16.2, 7.0, 2.0)
    place(K, t, -17.2, 7.3, 2.6)
    C.hide(t, t + 42.0)
    N.walk(t, t + 3.0, (-6.6, 6.6))
    fly(s, X, t, t + 3.0, 2.0, 0.0, (-8.4, 7.0))
    K.glide(t, t + 3.2, (-9.8, 7.3))
    K.rise(t, t + 3.2, 2.6, 0.0)
    s.shot_rect(t, -14.0, 4.0, 8.0, -0.4, 12.0)
    S(s, t + 1.8, ['snappy'], 'full', move=0.5)
    # looking up... and up... and falls on his back
    N.look_at(t + 3.0, t + 4.4, (-6.0, 9.0, 20.0))
    F(N, t + 3.0, 'wow', 'wide', 'up', '!', 0.8)
    s.sfx(t + 3.2, 'ooh', 0.4)
    S(s, t + 3.0, ['snappy'], 'medium')
    N.fall(t + 4.4, 1.4)
    s.sfx(t + 4.4, 'thump', 0.9)
    F(N, t + 4.4, 'wavy', 'dizzy', 'up', 'stars', 1.2)
    # Rex: "I'll look from the top!" - BONK in the branches - pine cones rain down
    X.gesture(t + 6.0, t + 6.8, 'thumbs_up')
    s.sfx(t + 6.2, 'kree', 0.7)
    S(s, t + 6.0, ['rex'], 'medium')
    fly(s, X, t + 6.6, t + 8.4, 0.0, 13.0, (-5.4, 7.6))
    s.shot_rect(t + 6.8, -11.0, 0.0, 8.0, -0.3, 9.0)
    s.sfx(t + 8.6, 'bonk', 1.0)
    s.sfx(t + 8.7, 'rustle', 0.9)
    for k in range(3):
        a = t + 9.0 + k * 0.45
        s.drop('acorn', a, a + 0.5, (-6.3 + k * 0.1, 6.55, 9.0), (-6.5, 6.55, 1.9), scale=2.2)
        s.drop('acorn', a + 0.5, a + 0.9, (-6.5, 6.55, 1.9), (-5.6 - k * 0.6, 6.4, 0.0), arc=0.5, scale=2.2, stay=30.0)
        s.sfx(a + 0.5, 'bonk', 0.8)
        N.squash(a + 0.5, 0.88, 0.15)
    F(N, t + 9.5, 'wavy', 'dizzy', 'flat', 'stars', 1.6)
    S(s, t + 9.0, ['snappy'], 'medium')
    crash(s, X, t + 10.6, (-4.0, 6.05), 13.0, dur=0.9)
    s.sfx(t + 11.5, 'rustle', 0.9)
    S(s, t + 11.4, ['rex', 'snappy'], 'full')
    # a trail of shiny things!
    s.music(t + 13.6, 'sneaky', lead='vibes', drums='bossa', key=6)
    trail = [('bottle_cap', -1.4, 6.4), ('spoon', 2.0, 6.8), ('button', 4.2, 7.3), ('key', 8.4, 7.0)]
    pick = [t + 15.2, t + 18.6, t + 26.8, t + 30.4]
    for (it, x, D), tp in zip(trail, pick):
        s.prop(it, t, tp, x, D, 0.0, scale=3.0)
    K.gesture(t + 13.8, t + 14.8, 'point', at=(-1.4, 6.4, 0.1))
    F(K, t + 13.8, 'wow', 'wide', 'up', '!', 0.8)
    s.sfx(t + 13.8, 'sparkle', 0.8)
    S(s, t + 13.8, ['kiri', 'snappy'], 'medium')
    N.walk(t + 14.0, t + 15.0, (-1.8, 6.5))
    N.gesture(t + 15.0, t + 15.4, 'reach', at=(-1.4, 6.4, 0.1))
    N.gesture(t + 15.6, t + 16.2, 'pocket')
    s.sfx(t + 15.2, 'sparkle', 0.7)
    s.shot_rect(t + 15.0, -4.0, 1.0, 6.5, -0.2, 2.4)
    # the spoon: he sees his gap in it... sad. Kiri pats his back.
    N.walk(t + 16.6, t + 18.4, (1.6, 6.85))
    N.gesture(t + 18.4, t + 18.8, 'reach', at=(2.0, 6.8, 0.1))
    N.hold(t + 18.6, t + 22.6, 'spoon', 'R')
    N.gesture(t + 18.8, t + 22.6, 'hold_up', hand='R')
    F(N, t + 19.0, 'grin', 'open', 'up')
    S(s, t + 19.0, ['snappy'], 'close', dy=0.15)
    F(N, t + 20.0, 'frown', 'cry', 'sad')
    s.sfx(t + 20.2, 'aww', 0.6)
    s.music(t + 20.0, 'sad', lead='musicbox', drums='bossa', key=-1)
    K.walk(t + 19.4, t + 20.6, (0.6, 7.0))
    K.gesture(t + 20.8, t + 22.4, 'pat')
    F(K, t + 20.8, 'smile', 'open', 'sad')
    X.walk(t + 19.6, t + 21.0, (3.0, 7.1))
    X.gesture(t + 21.2, t + 22.6, 'thumbs_up')
    S(s, t + 21.0, ['snappy', 'kiri', 'rex'], 'medium')
    N.gesture(t + 22.8, t + 23.4, 'pocket')
    F(N, t + 23.4, 'smile', 'open', 'up')
    s.music(t + 23.6, 'happy', lead='marimba', drums='bossa', key=-5, bpm=-14)
    N.walk(t + 24.2, t + 26.6, (3.8, 7.35))
    N.gesture(t + 26.6, t + 27.0, 'reach', at=(4.2, 7.3, 0.1))
    N.gesture(t + 27.2, t + 27.8, 'pocket')
    s.sfx(t + 26.8, 'sparkle', 0.7)
    S(s, t + 24.2, ['snappy'], 'full', move=0.6)
    N.walk(t + 28.0, t + 30.2, (8.0, 7.05))
    N.gesture(t + 30.2, t + 30.6, 'reach', at=(8.4, 7.0, 0.1))
    N.gesture(t + 30.8, t + 31.4, 'pocket')
    s.sfx(t + 30.4, 'sparkle', 0.7)
    X.walk(t + 26.0, t + 30.0, (6.6, 7.4))
    K.bobwalk(t + 25.0, t + 30.0, (5.4, 7.6))
    S(s, t + 29.0, ['snappy', 'rex'], 'medium')
    # a coo from far above - Kiri spirals up to scout
    s.sfx(t + 32.0, 'coo', 0.8)
    F(N, t + 32.0, 'o', 'wide', 'up', '?', 1.0)
    N.look_at(t + 32.0, t + 33.4, (10.0, 10.0, 12.0))
    pts = [(11.6 + 1.6 * math.sin(k * 0.9), 10.0 + 0.4 * math.cos(k * 0.9)) for k in range(1, 9)]
    K.glide(t + 32.6, t + 37.0, *pts)
    K.rise(t + 32.6, t + 37.0, 0.0, 9.0)
    s.sfx(t + 33.0, 'kite_call', 0.7)
    s.shot_rect(t + 33.0, 5.0, 18.0, 10.0, -0.3, 11.0)
    F(K, t + 36.0, 'wavy', 'dizzy', 'up', 'stars', 1.4)
    K.walk(t + 37.0, t + 38.0, (15.0, 6.3), style='glide')
    K.rise(t + 37.0, t + 38.0, 9.0, 0.0)
    K.fall(t + 38.0, 1.4)
    s.sfx(t + 38.0, 'rustle', 1.0)
    s.sfx(t + 38.05, 'thump', 0.7)
    S(s, t + 38.0, ['kiri'], 'full')
    # mid-video SUBSCRIBE (calm walk over to help her up)
    s.subscribe(t + 38.6, 'snappy')
    N.walk(t + 38.6, t + 41.0, (13.8, 6.5))
    X.walk(t + 38.8, t + 41.2, (16.4, 6.9))
    N.gesture(t + 41.2, t + 42.4, 'lift')
    s.sfx(t + 41.4, 'pop', 0.4)
    S(s, t + 40.0, ['snappy', 'kiri', 'rex'], 'full')
    # there she is - flying over the trees with the tooth!
    place(C, t + 42.0, 6.0, 12.0, 7.0)
    fly(s, C, t + 42.0, t + 46.0, 7.0, 7.6, (28.0, 12.0))
    K.gesture(t + 42.6, t + 44.0, 'point', at='coco')
    F(K, t + 42.6, 'grin', 'wide', 'up', '!', 0.8)
    s.shot_rect(t + 42.4, 6.0, 22.0, 12.0, 0.0, 10.0)
    # Snappy tries to climb a redwood for a better look... slips
    N.walk(t + 45.0, t + 46.4, (5.6, 8.85))
    N.climb(t + 46.6, t + 49.0, 0.0, 2.6)
    s.sfx(t + 47.0, 'scratch', 0.7)
    s.sfx(t + 48.2, 'scratch', 0.7)
    S(s, t + 46.6, ['snappy'], 'full')
    N.rise(t + 49.2, t + 49.8, 2.6, 0.0)
    s.sfx(t + 49.2, 'slide_down', 1.0)
    N.sit(t + 49.8, t + 51.0)
    s.sfx(t + 49.8, 'thump', 0.8)
    s.on_actor('wood_chips', t + 49.8, t + 52.0, N, dh=1.85, scale=1.6)
    F(N, t + 49.8, 'wavy', 'dizzy', 'flat', 'stars', 1.2)
    S(s, t + 49.8, ['snappy'], 'medium')
    # Rex points the way out of the forest
    s.music(t + 51.4, 'funky', lead='marimba', drums='four', key=2)
    X.walk(t + 50.4, t + 51.4, (7.6, 7.6))
    X.gesture(t + 51.6, t + 52.8, 'point', at='right')
    s.sfx(t + 51.8, 'kree', 0.6)
    S(s, t + 51.6, ['rex', 'snappy'], 'full')
    N.skip(t + 53.0, t + 58.0, (24.0, 6.8))
    fly(s, X, t + 53.2, t + 58.0, 0.0, 2.4, (24.0, 7.2))
    K.glide(t + 53.4, t + 58.0, (23.0, 7.6))
    K.rise(t + 53.4, t + 55.0, 0.0, 3.0)
    F(N, t + 53.0, 'grin', 'happy', 'up')
    S(s, t + 53.0, ['snappy', 'kiri'], 'full', move=0.8)


# ============================================================================= balloon helpers
def balloon(s, BL, t0, t1, var=0, flames=()):
    """draw the hot-air balloon on its carrier; flames = burner windows"""
    cuts = sorted({t0, t1} | {a for f in flames for a in f if t0 < a < t1})
    for a, b in zip(cuts[:-1], cuts[1:]):
        on = any(f0 <= a < f1 for (f0, f1) in flames)
        s.on_actor('air_balloon', a, b, BL.c, dh=0.0, dD=0.3, var=var + (10 if on else 0))
    s.on_actor('balloon_front', t0, t1, BL.c, dh=0.0, dD=-0.12)
    for (f0, f1) in flames:
        s.sfx(f0, 'burner', 1.0)


def bpos(BL, t):
    return BL.c.world_pos(t)


# ============================================================================= F: vineyard + the balloon
def part_f(s, N, C, X, K, P1, P2, CC):
    t = TF
    dip(s, t)
    s.music(t, 'bossa', lead='vibes', key=-4, bpm=-6)
    for k in range(6):
        s.sfx(t + 0.6 + k * 4.0, 'bird', 0.5)
    BL = Carrier(s, 8.0, 10.6)
    s._balloon = BL
    BL.at(t, 8.0, 10.6, 0.0)
    BL.lift(t + 18.4, t + 34.0, 0.0, 7.5)
    BL.move(t + 18.4, t + 52.0, (40.0, 10.6))
    balloon(s, BL, t, TG, var=0, flames=[(t + 26.6, t + 27.8), (t + 36.0, t + 37.0)])
    place(C, t, 8.55, 10.4, 1.1)
    ride_on(C, t, t + 21.4, BL, dx=0.55, dD=-0.2, h=1.1, smooth=False)
    beak(s, C, t, TG + 7.2)
    s.shot_rect(t, -14.0, 14.0, 9.0, -0.3, 8.0)
    # sneaking between the vine rows
    place(N, t, -24.0, 7.6)
    place(X, t, -25.0, 8.0)
    place(K, t, -26.0, 7.8)
    N.tiptoe(t + 0.8, t + 5.0, (-12.0, 7.6))
    X.waddle(t + 1.2, t + 5.4, (-13.6, 7.95))
    K.bobwalk(t + 1.4, t + 5.6, (-15.0, 7.75))
    F(N, t + 0.8, 'smirk', 'open', 'sly')
    s.sfx(t + 1.6, 'rustle', 0.6)
    s.sfx(t + 3.4, 'rustle', 0.6)
    S(s, t + 2.2, ['snappy', 'rex', 'kiri'], 'full', move=0.8)
    # pops up over the row with grapes on his head
    N.jump(t + 5.2, height=0.6, dur=0.5)
    s.on_actor('grapes', t + 5.2, t + 11.8, N, dh=1.92, scale=2.4)
    s.sfx(t + 5.2, 'rustle', 0.9)
    s.sfx(t + 5.3, 'pop', 0.6)
    F(N, t + 5.2, 'grin', 'wide', 'up', '?', 0.8)
    S(s, t + 5.2, ['snappy'], 'close', dy=0.15)
    # Rex + Kiri just eat the grapes
    X.hold(t + 6.4, t + 10.4, 'grapes', 'R')
    K.hold(t + 6.4, t + 10.4, 'grapes', 'L')
    X.gesture(t + 6.6, t + 10.0, 'eat')
    K.gesture(t + 6.8, t + 10.0, 'eat')
    F(X, t + 6.6, 'chew', 'happy', 'up')
    F(K, t + 6.8, 'chew', 'happy', 'up')
    for k in range(5):
        s.sfx(t + 6.8 + k * 0.6, 'chomp', 0.6)
    S(s, t + 6.6, ['rex', 'kiri'], 'medium')
    N.gesture(t + 8.0, t + 9.0, 'come_here')
    F(N, t + 8.0, 'frown', 'open', 'angry')
    S(s, t + 8.0, ['snappy', 'rex'], 'medium')
    # ...and trips into the grape tub
    s.prop('grape_tub', t, TG, -6.0, 7.5, 0.0, scale=1.4)
    N.tiptoe(t + 9.2, t + 11.6, (-6.9, 7.62))
    S(s, t + 9.2, ['snappy'], 'full', move=0.6)
    N.leap(t + 11.8, t + 12.4, (-6.0, 7.7), height=0.5)
    N.rise(t + 11.8, t + 12.4, 0.0, 0.35)
    s.sfx(t + 12.4, 'squelch', 1.0)
    s.sfx(t + 12.45, 'splat', 0.8)
    for k in range(5):
        s.drop('grapes', t + 12.4, t + 13.2, (-6.0, 7.5, 1.0), (-7.2 + k * 0.6, 7.2, 0.0), arc=1.0, scale=1.6, stay=18.0)
    s.on_actor('paint_splat', t + 12.4, TG2, N, dh=0.85, dD=-0.08, scale=1.1, var=3)
    F(N, t + 12.4, 'wow', 'wide', 'up')
    s.shot_rect(t + 11.8, -9.0, -3.0, 7.6, -0.3, 2.8)
    # grape stomping dance!
    s.music(t + 12.6, 'carnival', lead='steel', key=2)
    N.dance(t + 12.8, t + 16.6, 'hop')
    for k in range(8):
        s.sfx(t + 13.0 + k * 0.45, 'squelch', 0.6)
    F(N, t + 13.0, 'laugh', 'happy', 'up', 'notes', 1.6)
    X.gesture(t + 13.4, t + 16.0, 'clap')
    K.laugh(t + 13.4, t + 15.4)
    S(s, t + 13.0, ['snappy'], 'medium')
    S(s, t + 14.6, ['snappy', 'rex', 'kiri'], 'full')
    # Coco unties the balloon - it starts to rise!
    C.laugh(t + 15.4, t + 16.8)
    C.nod(t + 17.0, t + 18.2)
    s.sfx(t + 17.1, 'peck', 0.8)
    s.sfx(t + 17.6, 'peck', 0.8)
    s.shot_rect(t + 15.6, 4.6, 11.4, 10.6, -0.3, 6.4)
    s.sfx(t + 18.4, 'whoosh_up', 0.7)
    F(N, t + 18.4, 'wow', 'wide', 'up', '!', 0.8)
    N.leap(t + 18.6, t + 19.1, (-4.0, 7.6), height=0.6)
    N.rise(t + 18.6, t + 19.1, 0.35, 0.0)
    s.music(t + 19.0, 'chase', lead='vibes', drums='four', key=-6, bpm=-4)
    N.run(t + 19.2, t + 21.0, (5.0, 7.8), (bpos(BL, t + 21.6)[0] - 0.8, 10.3))
    S(s, t + 19.2, ['snappy'], 'full', move=0.5)
    bx, bD, bh = bpos(BL, t + 21.6)
    N.leap(t + 21.0, t + 21.6, (bx - 0.3, bD), height=0.9)
    N.rise(t + 21.0, t + 21.6, 0.0, bh + 0.45)
    ride_on(N, t + 21.6, TG + 3.4, BL, dx=-0.3, dD=0.0, h=0.45, smooth=False)
    # Coco flaps off - he's alone in a flying balloon
    hop_off(C, t + 21.4, BL, dx=0.55, dD=-0.2, h=1.1)
    fly(s, C, t + 21.4, t + 26.0, bpos(BL, t + 21.4)[2] + 1.1, 9.0, (30.0, 10.0))
    F(C, t + 21.4, 'wow', 'wide', 'up', '!', 0.6)
    s.shot_rect(t + 21.0, 5.0, 16.0, 10.6, -0.3, 8.0)
    X.walk(t + 17.0, t + 19.0, (-2.0, 8.0))
    fly(s, X, t + 21.0, t + 28.6, 0.0, 6.0, (bpos(BL, t + 28.6)[0] + 2.0, 10.2))
    K.glide(t + 21.4, t + 34.0, (bpos(BL, t + 34.0)[0] - 3.0, 10.4))
    K.rise(t + 21.4, t + 26.0, 0.0, 8.0)
    # scared of heights!
    F(N, t + 22.6, 'wavy', 'wide', 'up', 'sweat', 2.0)
    N.mode(t + 22.8, t + 26.2, 'tremble')
    S(s, t + 22.8, ['snappy'], 'close', dy=0.1)
    N.gesture(t + 26.2, t + 26.8, 'hold_up', hand='R')
    s.shake(t + 26.6, 4, 0.4)
    F(N, t + 26.6, 'wow', 'wide', 'up', '!', 0.8)
    S(s, t + 26.4, ['snappy'], 'full')
    # Rex tries to land on the rim... misses... hangs on - Snappy pulls him in
    ride_on(X, t + 28.6, t + 31.8, BL, dx=0.95, dD=-0.2, h=0.25)
    X.gesture(t + 28.6, t + 31.8, 'hold_up', hand='L')
    X.mode(t + 28.6, t + 31.8, 'float')
    s.sfx(t + 28.6, 'thump', 0.6)
    F(X, t + 28.6, 'wavy', 'wide', 'up', 'sweat', 1.6)
    S(s, t + 28.8, ['rex', 'snappy'], 'medium')
    N.mode(t + 30.8, t + 31.8, 'pull', side=1)
    F(N, t + 30.8, 'frown', 'closed', 'angry')
    ride_on(X, t + 31.8, TG + 3.4, BL, dx=0.5, dD=0.02, h=0.3)
    s.sfx(t + 31.8, 'pop', 0.6)
    X.gesture(t + 32.4, t + 33.4, 'thumbs_up')
    F(X, t + 32.4, 'grin', 'open', 'up')
    S(s, t + 32.2, ['snappy', 'rex'], 'medium')
    # Kiri loops in the wind beside them (happy, no dizzy this time)
    s.music(t + 34.0, 'dreamy', lead='pluck', drums='bossa', key=6)
    K.glide(t + 34.0, t + 52.0, (bpos(BL, t + 52.0)[0] - 3.0, 10.4))
    K.spin(t + 34.6, t + 35.6, 1)
    K.spin(t + 37.0, t + 38.0, 1)
    F(K, t + 34.0, 'grin', 'happy', 'up', 'notes', 1.4)
    s.sfx(t + 34.4, 'kite_call', 0.6)
    S(s, t + 34.0, ['kiri', 'snappy'], 'full', move=0.6)
    # he starts to enjoy it... a happy WHISTLE
    F(N, t + 38.0, 'smile', 'happy', 'up')
    N.gesture(t + 38.4, t + 40.0, 'wave_both')
    S(s, t + 38.4, ['snappy'], 'medium')
    whistle(s, N, t + 40.2, shy=False)
    K.laugh(t + 40.8, t + 42.0)
    s.sfx(t + 41.0, 'giggle', 0.5)
    S(s, t + 42.0, ['snappy', 'rex', 'kiri'], 'full', move=0.6)
    # Coco ahead, flying down towards the desert
    place(C, t + 44.0, bpos(BL, t + 44.0)[0] + 8.0, 11.0, 8.0)
    fly(s, C, t + 44.0, t + 50.0, 8.0, 6.0, (60.0, 11.0))
    N.gesture(t + 45.0, t + 46.4, 'point', at='coco')
    F(N, t + 45.0, 'grin', 'open', 'angry', '!', 0.8)
    s.shot_rect(t + 44.0, bpos(BL, t + 44.0)[0] - 4.0, bpos(BL, t + 44.0)[0] + 12.0, 11.0, 2.0, 12.0)
    S(s, t + 47.0, ['snappy', 'rex'], 'medium', move=0.5)
    s.caption(t + 48.6, t + 51.6, 'At sunset...')


# ============================================================================= G: desert sunset, SUNNY HILLS - the nest
NEST = (-5.0, 12.78, 3.42)


def part_g(s, N, C, X, K, P1, P2, CC):
    t = TG
    dip(s, t)
    s.music(t, 'tension', lead='flute', drums='toms', key=-2)
    s.sfx(t + 0.4, 'wind', 0.8)
    BL = s._balloon
    BL.at(t, 16.0, 10.0, 4.5)
    BL.lift(t, t + 3.0, 4.5, 0.0)
    balloon(s, BL, t, TG2, var=0)
    s.sfx(t + 3.0, 'thump', 1.0)
    s.shake(t + 3.0, 4, 0.3)
    S(s, t + 0.2, ['snappy', 'rex'], 'full')
    # tumble out of the basket
    hop_off(N, t + 3.4, BL, dx=-0.3, dD=0.0, h=0.45)
    N.leap(t + 3.4, t + 4.0, (13.8, 8.9), height=0.8)
    N.rise(t + 3.4, t + 4.0, 0.0, 0.0)
    N.fall(t + 4.0, 1.2)
    s.sfx(t + 4.0, 'thump', 0.9)
    F(N, t + 4.0, 'wavy', 'dizzy', 'up', 'stars', 1.2)
    hop_off(X, t + 3.4, BL, dx=0.5, dD=0.02, h=0.3)
    X.leap(t + 3.6, t + 4.2, (17.6, 9.0), height=0.6)
    X.rise(t + 3.6, t + 4.2, 0.0, 0.0)
    place(K, t, 10.0, 10.4, 6.0)
    K.glide(t + 1.0, t + 4.4, (12.4, 9.4))
    K.rise(t + 1.0, t + 4.4, 6.0, 0.0)
    s.shot_rect(t + 3.4, 10.0, 19.4, 9.0, -0.3, 5.0)
    # Coco flies to her nest on top of the big S
    s.prop('nest_shiny', t, TH, NEST[0], NEST[1], NEST[2], scale=0.85)
    place(C, t, 22.0, 13.0, 6.0)
    fly(s, C, t + 3.0, t + 6.6, 6.0, NEST[2], (NEST[0] - 0.75, 12.9))
    for P, dx in ((P1, -0.28), (P2, 0.28)):
        place(P, t, NEST[0] + dx, 12.9, 3.0)
        P.hide(t, t + 6.4)
        P.rise(t + 6.4, t + 6.8, 3.0, 3.4)
    s.sfx(t + 6.5, 'tweet', 0.9)
    s.sfx(t + 6.8, 'tweet', 0.8)
    s.shot_rect(t + 5.6, -7.6, -2.4, 12.9, 2.6, 5.6)
    F(P1, t + 6.6, 'grin', 'happy', 'up')
    F(P2, t + 6.6, 'grin', 'happy', 'up')
    # she gives the shiny tooth to her babies
    s.prop('tooth', t + 7.4, TH, NEST[0], 12.84, NEST[2] + 0.06, scale=1.5)
    s.sfx(t + 7.4, 'sparkle', 0.8)
    C.gesture(t + 7.0, t + 7.6, 'offer')
    P1.gesture(t + 7.6, t + 14.0, 'hug')
    P2.gesture(t + 7.6, t + 14.0, 'hug')
    F(C, t + 7.4, 'smile', 'happy', 'up', 'heart', 1.2)
    # Snappy sees her - sneaks to the ladder - climbs
    F(N, t + 8.4, 'frown', 'open', 'angry', '!', 0.8)
    S(s, t + 8.4, ['snappy'], 'medium')
    N.tiptoe(t + 9.4, t + 15.0, (-4.05, 12.92))
    X.walk(t + 9.8, t + 15.0, (-1.0, 11.6))
    K.bobwalk(t + 10.0, t + 15.0, (0.4, 11.9))
    S(s, t + 9.6, ['snappy', 'rex', 'kiri'], 'full', move=0.8)
    s.music(t + 15.0, 'sneaky', lead='flute', drums='tick', key=3)
    N.climb(t + 15.2, t + 19.2, 0.0, NEST[2])
    s.sfx(t + 15.6, 'creak', 0.6)
    s.sfx(t + 17.0, 'creak', 0.6)
    s.sfx(t + 18.4, 'creak', 0.6)
    s.shot_rect(t + 15.2, -7.4, -1.0, 12.9, -0.3, 5.6)
    s.shot_rect(t + 17.4, -6.6, -1.6, 12.9, 1.8, 5.8, move=1.0)
    # at the top: two little chicks hugging the tooth
    N.face(t + 19.3, -0.6)
    F(N, t + 19.4, 'smirk', 'open', 'sly')
    C.gesture(t + 20.2, t + 22.6, 'arms_up')
    F(C, t + 20.2, 'frown', 'wide', 'angry')
    s.sfx(t + 20.4, 'coo', 1.0)
    s.shot_rect(t + 19.6, -7.0, -2.8, 12.9, 3.0, 5.8)
    # the sun is going down - the chicks are scared of the dark
    s.music(t + 22.8, 'sleepy', lead='bell', key=2)
    P1.mode(t + 22.8, t + 30.0, 'tremble')
    P2.mode(t + 22.8, t + 30.0, 'tremble')
    F(P1, t + 22.8, 'wavy', 'wide', 'sad', 'sweat', 1.4)
    F(P2, t + 22.8, 'wavy', 'wide', 'sad', 'sweat', 1.4)
    s.sfx(t + 23.2, 'tweet', 0.5)
    F(N, t + 24.0, 'o', 'open', 'sad')
    s.shot_rect(t + 24.0, -6.2, -3.6, 12.9, 3.4, 5.9)
    s.sfx(t + 25.6, 'sparkle', 0.6)
    F(P1, t + 25.8, 'smile', 'open', 'sad')
    F(P2, t + 25.8, 'smile', 'open', 'sad')
    F(N, t + 26.6, 'frown', 'cry', 'sad')
    s.sfx(t + 26.8, 'aww', 0.6)
    S(s, t + 26.6, ['snappy'], 'close', dy=0.1)
    s.caption(TG2 + 0.4, TG2 + 2.8, 'After dark...')


def part_g2(s, N, C, X, K, P1, P2, CC):
    t = TG2
    dip(s, t)
    s.sfx(t + 0.5, 'crickets', 0.6)
    s.sfx(t + 10.0, 'crickets', 0.5)
    s.sfx(t + 30.0, 'crickets', 0.5)
    BL = s._balloon
    BL.at(t, 16.0, 10.0, 0.0)
    BL.lift(t + 26.6, t + 34.0, 0.0, 7.0)
    BL.move(t + 26.6, t + 52.0, (-40.0, 10.0))
    balloon(s, BL, t, TH, var=0, flames=[(t + 26.4, t + 27.8), (t + 40.0, t + 41.0)])
    letters = dict(x=-6.0, D=13.0, text='SUNNY HILLS')
    s.prop('nest_shiny', t, TH, NEST[0], NEST[1], NEST[2], scale=0.85)
    place(N, t, -4.3, 12.86, NEST[2])
    place(C, t, NEST[0] - 0.75, 12.9, NEST[2])
    for P, dx in ((P1, -0.28), (P2, 0.28)):
        place(P, t, NEST[0] + dx, 12.9, 3.4)
    ux, uD, uh = letter_top(letters, 1)
    place(X, t, ux, uD, uh)
    place(K, t, 0.4, 11.9, 0.0)
    N.face(t, -0.6)
    # in the dark the chicks tremble - only the shiny things glow a little
    P1.mode(t, t + 5.0, 'tremble')
    P2.mode(t, t + 5.0, 'tremble')
    F(P1, t, 'wavy', 'wide', 'sad')
    F(P2, t, 'wavy', 'wide', 'sad')
    for k in range(4):
        s.sfx(t + 0.8 + k * 1.6, 'sparkle', 0.5)
    s.shot_rect(t, -7.2, -2.8, 12.9, 2.8, 5.8)
    # Snappy pats a chick... and gives the tooth back to them: keep it
    N.sit(t + 2.6, t + 9.0)
    N.gesture(t + 3.2, t + 4.6, 'pat')
    F(N, t + 3.0, 'smile', 'open', 'up')
    s.sfx(t + 3.4, 'aww', 0.6)
    N.gesture(t + 5.0, t + 6.2, 'offer')
    s.sfx(t + 5.4, 'sparkle', 0.8)
    F(P1, t + 5.6, 'grin', 'happy', 'up', 'heart', 1.2)
    F(P2, t + 5.6, 'grin', 'happy', 'up', 'heart', 1.2)
    P1.gesture(t + 5.6, t + 9.0, 'hug')
    P2.gesture(t + 5.6, t + 9.0, 'hug')
    s.sfx(t + 5.8, 'tweet', 0.9)
    F(C, t + 6.0, 'smile', 'cry', 'up', 'heart', 1.4)
    s.shot_rect(t + 5.2, -6.0, -3.6, 12.9, 3.4, 5.9)
    s.music(t + 6.8, 'dreamy', lead='vibes', drums='none', key=-1)
    # Rex brings his ranger lantern - warm light in the nest
    X.hold(t + 6.6, t + 9.0, 'ranger_lantern', 'R')
    fly(s, X, t + 7.0, t + 8.6, uh, 4.7, (NEST[0] - 0.3, 12.6))
    X.gesture(t + 8.6, t + 9.0, 'offer')
    F(X, t + 8.8, 'smile', 'happy', 'up')
    s.sfx(t + 9.0, 'magic', 0.7)
    S(s, t + 7.2, ['rex'], 'medium')
    s.shot_rect(t + 9.0, -7.0, -3.0, 12.9, 3.0, 5.8)
    fly(s, X, t + 9.4, t + 10.8, 4.7, uh, (ux, uD))
    # Kiri caught fireflies flying circles - a firefly night light
    pts = [(-1.5 + 1.6 * math.sin(k * 0.9), 11.6 + 0.3 * math.cos(k * 0.9)) for k in range(1, 9)]
    K.glide(t + 9.6, t + 12.6, *pts)
    K.rise(t + 9.6, t + 11.0, 0.0, 4.2)
    K.hold(t + 10.6, t + 13.4, 'firefly_jar', 'L')
    s.sfx(t + 10.0, 'kite_call', 0.6)
    K.walk(t + 12.6, t + 13.2, (NEST[0] + 0.5, 12.6), style='glide')
    K.rise(t + 12.6, t + 13.2, 4.2, 4.8)
    K.gesture(t + 13.0, t + 13.4, 'offer')
    s.sfx(t + 13.4, 'sparkle', 0.8)
    F(K, t + 13.2, 'grin', 'happy', 'up', 'sparkle', 1.0)
    S(s, t + 10.6, ['kiri'], 'full')
    s.shot_rect(t + 13.2, -7.2, -2.8, 12.9, 3.0, 6.0)
    fly(s, K, t + 13.8, t + 15.0, 4.8, 0.0, (0.4, 11.9), flap=False)
    # Coco hugs Snappy
    N.gesture(t + 14.6, t + 16.8, 'hug')
    C.gesture(t + 14.6, t + 16.8, 'hug')
    F(C, t + 14.6, 'smile', 'happy', 'up', 'heart', 1.6)
    F(N, t + 14.6, 'smile', 'happy', 'up')
    s.shot_rect(t + 14.6, -6.6, -3.2, 12.9, 3.2, 5.9)
    # the CONTEST! - Coco: the balloon!
    F(N, t + 17.4, 'wow', 'wide', 'up', '!', 0.8)
    s.sfx(t + 17.4, 'ding', 0.9)
    N.gesture(t + 17.6, t + 18.6, 'point', at='left')
    C.gesture(t + 19.0, t + 20.0, 'point', at=(16.0, 10.0, 2.0))
    F(C, t + 19.0, 'grin', 'wide', 'up', 'idea', 0.8)
    s.music(t + 19.0, 'chase', lead='marimba', drums='funk', key=7, bpm=-16)
    # the chicks hop onto Snappy's head
    ride_on(P1, t + 19.8, TEND, N, dx=-0.14, dD=-0.03, h=1.72)
    ride_on(P2, t + 19.8, TEND, N, dx=0.14, dD=-0.03, h=1.72)
    s.sfx(t + 19.9, 'boing', 0.5)
    s.prop('tooth', t, TH, NEST[0], 12.84, NEST[2] + 0.06, scale=1.5)
    s.shot_rect(t + 19.8, -6.6, -2.8, 12.9, 3.0, 6.2)
    # slide down the ladder - sprint to the balloon - burner - UP!
    N.rise(t + 20.2, t + 21.6, NEST[2], 0.0)
    N.gesture(t + 20.2, t + 21.6, 'hold_up', hand='R')
    s.sfx(t + 20.2, 'slide_down', 0.9)
    S(s, t + 20.4, ['snappy'], 'full')
    N.sprint(t + 22.0, t + 25.4, (14.9, 9.9))
    S(s, t + 22.2, ['snappy'], 'full', move=0.6)
    fly(s, C, t + 20.4, t + 23.0, NEST[2], 1.1, (16.55, 9.8))
    ride_on(C, t + 23.0, t + 52.0, BL, dx=0.55, dD=-0.2, h=1.1)
    fly(s, X, t + 21.0, t + 24.4, NEST[2], 0.3, (16.5, 10.02))
    ride_on(X, t + 24.4, t + 52.0, BL, dx=0.5, dD=0.02, h=0.3)
    N.leap(t + 25.4, t + 26.0, (15.7, 10.0), height=0.9)
    N.rise(t + 25.4, t + 26.0, 0.0, 0.45)
    ride_on(N, t + 26.0, t + 52.0, BL, dx=-0.3, dD=0.0, h=0.45)
    K.glide(t + 26.0, t + 52.0, (-38.0, 10.6))
    K.rise(t + 26.0, t + 30.0, 0.0, 6.6)
    s.shot_rect(t + 25.4, 10.0, 20.0, 10.0, -0.3, 6.0)
    F(N, t + 26.4, 'grin', 'happy', 'up', 'notes', 1.0)
    # night flight back to the beach
    s.music(t + 28.0, 'bossa', lead='steel', key=-6)
    S(s, t + 28.0, ['snappy', 'coco'], 'full', move=0.8)
    for P in (P1, P2):
        P.gesture(t + 30.0, t + 32.0, 'wave')
    S(s, t + 31.0, ['snappy'], 'medium')
    # the chicks fall asleep on his head
    F(P1, t + 34.0, 'smile', 'closed', 'up', 'zzz', 4.0)
    F(P2, t + 34.4, 'smile', 'closed', 'up', 'zzz', 4.0)
    s.sfx(t + 34.6, 'snore', 0.3)
    F(N, t + 34.6, 'smile', 'happy', 'up')
    S(s, t + 34.0, ['snappy'], 'close', dy=0.2)
    S(s, t + 38.0, ['snappy', 'rex', 'kiri'], 'full', move=0.6)
    K.spin(t + 41.0, t + 42.0, 1)
    F(N, t + 45.0, 'grin', 'wide', 'up', '!', 0.8)
    N.gesture(t + 45.4, t + 46.8, 'point', at='left')
    F(P1, t + 45.4, 'grin', 'wide', 'up')
    F(P2, t + 45.4, 'grin', 'wide', 'up')
    S(s, t + 45.4, ['snappy', 'coco'], 'medium')
    s.shot_rect(t + 48.0, bpos(BL, t + 48.0)[0] - 8.0, bpos(BL, t + 48.0)[0] + 6.0, 10.0, 2.0, 12.0, move=2.0)


# ============================================================================= H: night beach - the Big Smile Contest + party
STAGE_D = 10.12
STAGE_H = 0.65


def part_h(s, N, C, X, K, P1, P2, CC):
    t = TH
    dip(s, t)
    s.music(t, 'party', lead='steel', drums='bossa', key=-3, bpm=-14)
    for k in range(6):
        s.sfx(t + 0.5 + k * 9.0, 'surf', 0.3)
    s.sfx(t + 1.0, 'crickets', 0.5)
    BL = s._balloon
    BL.at(t, 12.6, 8.8, 4.0)
    BL.lift(t, t + 3.0, 4.0, 0.0)
    balloon(s, BL, t, END, var=0, flames=[(t + 0.2, t + 1.0)])
    s.sfx(t + 3.0, 'thump', 0.9)
    ride_on(N, t, t + 3.4, BL, dx=-0.3, dD=0.0, h=0.45, smooth=False)
    ride_on(X, t, t + 3.4, BL, dx=0.5, dD=0.02, h=0.3, smooth=False)
    ride_on(C, t, t + 3.4, BL, dx=0.55, dD=-0.2, h=1.1, smooth=False)
    S(s, t, ['snappy', 'coco'], 'full')
    hop_off(N, t + 3.4, BL, dx=-0.3, dD=0.0, h=0.45)
    N.leap(t + 3.4, t + 4.0, (9.6, 7.8), height=0.8)
    N.rise(t + 3.4, t + 4.0, 0.0, 0.0)
    hop_off(X, t + 3.4, BL, dx=0.5, dD=0.02, h=0.3)
    X.leap(t + 3.6, t + 4.2, (14.6, 8.0), height=0.6)
    X.rise(t + 3.6, t + 4.2, 0.0, 0.0)
    hop_off(C, t + 3.4, BL, dx=0.55, dD=-0.2, h=1.1)
    fly(s, C, t + 3.4, t + 4.6, 1.1, 0.0, (8.4, 7.6))
    place(K, t, 4.0, 9.0, 6.0)
    K.glide(t + 0.6, t + 4.4, (11.4, 7.4))
    K.rise(t + 0.6, t + 4.4, 6.0, 0.0)
    F(P1, t + 1.0, 'grin', 'wide', 'up')
    F(P2, t + 1.0, 'grin', 'wide', 'up')
    s.shot_rect(t + 3.4, 6.0, 16.0, 8.4, -0.3, 5.4)
    # the contestants: a giant hippo smile... a lion smile...
    s.shot_rect(t + 4.8, -4.0, 4.0, STAGE_D, -0.2, 4.0)
    s.crowd_react(t + 5.0, t + 7.0, 'clap')
    s.sfx(t + 5.0, 'cheer', 0.8)
    s.sfx(t + 7.6, 'ooh', 0.7)
    s.shot_rect(t + 7.6, -3.2, 0.6, STAGE_D, 0.2, 3.4)
    s.shot_rect(t + 9.0, -0.6, 3.2, STAGE_D, 0.2, 3.4)
    s.crowd_react(t + 9.2, t + 10.6, 'clap')
    # Snappy is shy... Coco gives him a push
    N.walk(t + 10.2, t + 12.4, (3.4, 9.6))
    N.gesture(t + 12.6, t + 14.4, 'cover_mouth')
    F(N, t + 12.6, 'frown', 'open', 'sad', 'sweat', 1.2)
    S(s, t + 12.4, ['snappy'], 'medium')
    C.bobwalk(t + 11.0, t + 13.6, (4.6, 9.3))
    C.gesture(t + 14.0, t + 14.8, 'push')
    s.sfx(t + 14.4, 'boing', 0.5)
    P1.gesture(t + 14.0, t + 15.4, 'cheer')
    P2.gesture(t + 14.0, t + 15.4, 'cheer')
    s.sfx(t + 14.2, 'tweet', 0.8)
    S(s, t + 14.0, ['snappy', 'coco'], 'medium')
    N.leap(t + 15.4, t + 16.2, (0.0, STAGE_D), height=0.8)
    N.rise(t + 15.4, t + 16.2, 0.0, STAGE_H)
    # silence... the gap smile... the crowd gasps... an accidental whistle
    s.music(t + 16.4, 'none')
    s.sfx(t + 16.6, 'crickets', 0.6)
    S(s, t + 16.6, ['snappy'], 'full')
    F(N, t + 17.0, 'grin', 'open', 'sad')
    S(s, t + 17.4, ['snappy'], 'close', dy=0.15)
    s.crowd_react(t + 18.0, t + 19.4, 'gasp')
    s.sfx(t + 18.0, 'ooh', 0.7)
    whistle(s, N, t + 19.4)
    s.sfx(t + 20.0, 'giggle', 0.6)
    C.nod(t + 21.0, t + 22.0)
    F(C, t + 21.0, 'grin', 'happy', 'up')
    S(s, t + 21.0, ['coco'], 'close')
    # ...he turns it into a TUNE!
    F(N, t + 22.4, 'grin', 'happy', 'angry')
    S(s, t + 22.4, ['snappy'], 'medium')
    F(N, t + 23.0, 'o', 'happy', 'up', 'notes', 6.6)
    s.sfx(t + 23.0, 'tune', 1.2)
    s.sfx(t + 26.3, 'tune', 1.2)
    N.dance(t + 23.0, t + 29.6, 'bounce')
    S(s, t + 24.8, ['snappy'], 'close', dy=0.1)
    s.shot_rect(t + 26.6, -9.0, 9.0, 9.0, -0.3, 5.0)
    s.crowd_react(t + 26.8, t + 29.6, 'clap')
    # the crowd goes wild
    s.music(t + 29.8, 'victory', lead='steel', drums='four', key=2)
    s.crowd_react(t + 29.8, t + 34.0, 'cheer')
    s.sfx(t + 29.8, 'cheer', 1.0)
    s.sfx(t + 31.2, 'cheer', 0.8)
    S(s, t + 29.8, ['snappy'], 'full')
    # Rex brings the trophy... a PERFECT landing for once...
    X.hold(t + 28.0, t + 34.9, 'trophy', 'R')
    fly(s, X, t + 31.0, t + 33.4, 0.0, STAGE_H, (1.6, STAGE_D))
    s.sfx(t + 33.4, 'tada', 0.6)
    X.gesture(t + 33.6, t + 34.6, 'brush_shoulders')
    F(X, t + 33.6, 'grin', 'happy', 'up', 'sparkle', 1.0)
    S(s, t + 33.4, ['rex', 'snappy'], 'medium')
    # ...then trips - the trophy flies right into Snappy's hands
    X.fall(t + 34.8, 1.4)
    s.sfx(t + 34.8, 'bonk', 0.9)
    s.spin_drop('trophy', t + 34.9, t + 35.8, (1.6, STAGE_D - 0.05, 1.3), (0.35, STAGE_D - 0.05, 1.25 + STAGE_H), arc=1.4, turns=2,
                scale=1.4)
    N.hold(t + 35.8, t + 60.0, 'trophy', 'R')
    N.gesture(t + 35.8, t + 38.0, 'hold_up', hand='R')
    s.sfx(t + 35.8, 'cymbal', 0.9)
    F(N, t + 35.8, 'grin', 'happy', 'up', 'sparkle', 1.6)
    S(s, t + 35.0, ['snappy', 'rex'], 'medium')
    S(s, t + 36.4, ['snappy'], 'close', dy=0.2)
    F(C, t + 36.6, 'smile', 'cry', 'up', 'heart', 1.4)
    K.gesture(t + 36.6, t + 38.0, 'cheer')
    S(s, t + 37.0, ['coco', 'kiri'], 'medium')
    # DANCE PARTY on the stage
    s.music(t + 38.0, 'party', lead='pluck', drums='four', key=5, bpm=4)
    N.dance(t + 38.0, t + 70.0, 'bounce')
    X.dance(t + 40.0, t + 70.0, 'robot')
    C.leap(t + 38.4, t + 39.0, (-1.4, STAGE_D), height=0.7)
    C.rise(t + 38.4, t + 39.0, 0.0, STAGE_H)
    C.dance(t + 39.2, t + 70.0, 'twist')
    K.leap(t + 38.6, t + 39.2, (2.6, STAGE_D + 0.05), height=0.7)
    K.rise(t + 38.6, t + 39.2, 0.0, STAGE_H)
    K.dance(t + 39.6, t + 48.0, 'spin')
    P1.mode(t + 38.0, t + 70.0, 'dance', style='hop')
    P2.mode(t + 38.0, t + 70.0, 'dance', style='hop')
    s.shot_rect(t + 38.0, -9.0, 9.0, 9.4, -0.3, 5.2)
    S(s, t + 40.4, ['snappy', 'coco'], 'medium')
    # he whistles along with the music
    for k in range(3):
        s.sfx(t + 43.0 + k * 1.2, 'gapwhistle', 0.8)
    N.emote(t + 43.0, t + 46.6, 'notes')
    S(s, t + 43.0, ['snappy'], 'close', dy=0.2)
    S(s, t + 45.4, ['rex', 'kiri'], 'medium')
    # Kiri spins... dizzy... into Rex's arms
    F(K, t + 47.0, 'wavy', 'dizzy', 'up', 'stars', 1.4)
    K.walk(t + 48.0, t + 48.4, (2.2, STAGE_D + 0.02))
    X.gesture(t + 48.4, t + 51.2, 'carry')
    K.carried_by(t + 48.4, t + 51.2, X, dx=0.35, dD=-0.05, h=0.55)
    s.sfx(t + 48.4, 'aww', 0.7)
    F(K, t + 48.6, 'smile', 'happy', 'up', 'heart', 1.4)
    F(X, t + 48.6, 'grin', 'wide', 'up')
    S(s, t + 48.4, ['rex', 'kiri'], 'medium')
    K.teleport(t + 51.2, 2.6, STAGE_D + 0.05)
    K.rise(t + 51.2, t + 51.21, STAGE_H, STAGE_H)
    K.dance(t + 51.4, t + 70.0, 'arms')
    # end-of-video subscribe pop-up while everybody dances
    s.subscribe(t + 52.0, 'snappy')
    s.shot_rect(t + 52.0, -6.0, 6.0, STAGE_D, -0.3, 4.4)
    S(s, t + 59.0, ['snappy'], 'medium')
    S(s, t + 62.0, ['coco', 'snappy', 'kiri'], 'full')
    S(s, t + 65.6, ['snappy'], 'close', dy=0.25)
    s.crowd_react(t + 58.0, t + 70.0, 'cheer')
    N.gesture(t + 60.0, t + 62.0, 'wave_both')
    s.prop('trophy', t + 60.0, END, -0.1, STAGE_D - 0.3, STAGE_H, scale=1.4)
    # final laugh: a crumb on his nose - Coco can't resist - PECK
    s.music(t + 70.0, 'silly', lead='steel', drums='funk', key=-4)
    s.drop('crumb', t + 70.0, t + 70.6, (0.3, STAGE_D - 0.1, 4.0), (0.0, STAGE_D - 0.15, 1.35 + STAGE_H), scale=2.0)
    s.on_actor('crumb', t + 70.6, t + 72.4, N, dh=1.33, dx=0.0, dD=-0.15, scale=2.0)
    F(N, t + 70.6, 'o', 'wide', 'up', '?', 1.0)
    S(s, t + 70.6, ['snappy'], 'close', dy=0.2)
    F(C, t + 71.0, 'grin', 'heart', 'up', 'heart', 0.8)
    C.walk(t + 71.0, t + 71.6, (-0.55, STAGE_D - 0.05))
    C.jump(t + 71.7, height=0.6, dur=0.4)
    peck(s, C, t + 72.0, 1)
    S(s, t + 71.0, ['snappy', 'coco'], 'medium')
    N.laugh(t + 72.6, t + 75.4)
    s.sfx(t + 72.6, 'gapwhistle', 1.0)
    s.sfx(t + 72.8, 'laugh', 0.9)
    s.crowd_react(t + 72.8, t + 75.4, 'laugh')
    X.laugh(t + 73.0, t + 75.0)
    K.laugh(t + 73.0, t + 75.0)
    S(s, t + 73.0, ['snappy', 'coco', 'rex', 'kiri'], 'full')
    # last dance + everybody waves goodbye
    s.music(t + 76.0, 'party', lead='steel', drums='four', key=0, bpm=8)
    N.dance(t + 76.0, t + 90.0, 'twist')
    C.dance(t + 76.0, t + 90.0, 'bounce')
    X.dance(t + 76.0, t + 90.0, 'hop')
    K.dance(t + 76.0, t + 90.0, 'bounce')
    s.shot_rect(t + 76.0, -9.0, 9.0, 9.4, -0.3, 5.2)
    S(s, t + 80.0, ['snappy'], 'medium')
    s.shot_rect(t + 84.0, -4.4, 4.4, STAGE_D, -0.2, 3.8)
    for a in (N, C, X, K):
        a.gesture(t + 90.4, TEND, 'wave', hand='R')
        F(a, t + 90.4, 'grin', 'happy', 'up')
    F(P1, t + 90.4, 'grin', 'happy', 'up')
    F(P2, t + 90.4, 'grin', 'happy', 'up')
    s.shot_rect(t + 90.4, -4.0, 4.0, STAGE_D, 0.0, 3.6)
    s.sfx(t + 92.0, 'gapwhistle', 0.8)
    # The End + the full-screen subscribe
    s.end_card(TEND, TEND + 6.0, 'The End', 'Your smile is perfect just the way it is!')
    s.subscribe_full(TEND + 6.0, 'snappy')
    s.fade(END - 0.4, 0.4, 'out')


# ============================================================================= build
def build():
    s = Story('Snappy and the Flying Tooth', duration=END, seed=1717, bpm=118)
    s.lighting = True
    surf_beach(s, TA)
    red_bridge(s, TFL, seed=1709)
    surf_beach(s, TA2)
    skate_park(s, TB)
    cable_street(s, TC)
    red_bridge(s, TD, fog=[(TD + 6.0, TD + 17.6, 0.72)])
    redwoods(s, TE)
    vineyard(s, TF)
    desert_sign(s, TG)
    desert_sign(s, TG2, seed=1710, night=True)
    surf_beach_night(s, TH)

    N = s.add('snappy', x=-5.0, D=12.6)
    C = s.add('coco', x=-3.4, D=8.7)
    X = s.add('rex', x=9.0, D=8.4)
    K = s.add('kiri', x=6.0, D=8.8)
    P1 = s.add('pchick', x=0.0, D=13.0, as_name='chick1')
    P2 = s.add('pchick', x=0.0, D=13.0, as_name='chick2', fur=(214, 210, 196))
    for a in (P1, P2):
        a.hide(0.0, TG)

    # beach sunbathers (day)
    for (sp, x, D, st) in (('hippo', -10.0, 9.0, 'sit'), ('giraffe', -14.5, 10.2, 'watch'), ('panda', 11.0, 9.2, 'sit'),
                           ('zebra', -12.4, 10.8, 'watch')):
        g = s.extra(sp, x, D, style=st, react=True)
        g.hide(TFL, TA2)
        g.hide(TB, 1e9)

    part_a(s, N, C, X, K)
    part_flash(s, N, C)
    part_a2(s, N, C, X, K)
    CC = Carrier(s, -14.0, 9.6)
    # skate park crowd
    for (sp, x, D, st) in (('fox', 10.6, 8.8, 'watch'), ('deer', -12.6, 9.0, 'clap'), ('meerkat', 11.8, 7.8, 'watch'),
                           ('dog', -10.4, 7.8, 'watch')):
        g = s.extra(sp, x, D, style=st, react=True)
        g.hide(0.0, TB)
        g.hide(TC, 1e9)
    part_b(s, N, C, X, K)
    part_c(s, N, C, X, K, CC)
    # night beach: contestants on the stage (they walk off before Snappy goes up), audience at the sides
    for (sp, x, x2) in (('hippo', -1.5, -3.4), ('lion', 1.6, 3.6)):
        g = s.extra(sp, x, STAGE_D, style='watch', react=True)
        g.hide(0.0, TH)
        g.rise(TH, TH + 0.01, STAGE_H, STAGE_H)
        g.walk(TH + 12.6, TH + 14.6, (x2, STAGE_D + 0.2))
        g.rise(TH + 14.6, TH + 14.9, STAGE_H, 0.0)
        g.hide(TH + 38.0, 1e9)
    aud = (('giraffe', -7.6, 9.6), ('zebra', -5.4, 8.4), ('panda', 6.2, 8.6), ('fox', 4.8, 9.4), ('elephant', -9.8, 10.0),
           ('deer', 8.2, 9.8), ('meerkat', -3.6, 7.6), ('dog', 6.8, 7.4))
    for (sp, x, D) in aud:
        g = s.extra(sp, x, D, style='clap', react=True)
        g.hide(0.0, TH)
        g.hide(TH + 38.0, 1e9)
        g2 = s.extra(sp, x, D, style='dance', react=True)
        g2.hide(0.0, TH + 38.0)
    for (sp, x2) in (('hippo', -3.4), ('lion', 3.6)):
        g2 = s.extra(sp, x2, STAGE_D + 0.2, style='dance', react=True)
        g2.hide(0.0, TH + 38.0)
    for f in ('part_d', 'part_e', 'part_f', 'part_g', 'part_g2', 'part_h'):
        if f in globals():
            globals()[f](s, N, C, X, K, P1, P2, CC)

    s.thumbnail(TA2 + 3.13, 'GIVE IT BACK!', 'Jungle Tales', rect=(-5.2, 0.6, 8.6, -0.2, 2.75),
                faces={'snappy': dict(mouth='wow', eyes='wide', brows='up'), 'coco': dict(mouth='grin', eyes='happy', brows='sly')})
    return s
