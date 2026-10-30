"""EP019 - Gappu Shrinks! (Tiny Gappu in the Giant Garden)  (~8:40)   TINY GARDEN KIT

Cast: Gappu Elephant (main, returning), Tiki the Ant (NEW - yellow hard hat, lifts things 50x his size: "Easy!"),
Sheldon the Snail (NEW - garden TAXI, painfully slow... then TURBO), Grandpa Snail (NEW - knows the garden, has the map),
Hopz the Grasshopper (NEW - red headphones, can't stop hopping to any beat), Big Bully Toad (NEW - grumpy guard of the
berry bush... it is his home). Owl = the Garden Show judge.
Goal (shown as pictures): the GARDEN SHOW poster (sunflower + ribbon + SUNSET) and Grandpa's leaf map: the RED grow-berry
on the old bush by the puddle, before the sun goes down.

HOOK (one thread): Gappu waters his giant prize sunflower; the poster = Garden Show at sunset; his happy stomp almost
flattens the ant hill (he doesn't notice); FLASH (3 s): tiny Gappu in a storm of giant drops; he finds a glowing blue berry,
eats it - hiccup - ZWIP ZWIP ZWIP - he shrinks to ant size; the sprinkler starts...
TINY WORLD: grass as tall as trees, a ladybug as big as a car, a giant drop - SPLOOSH - a wave washes him to ANT CITY,
right in front of the ants. Tiki shows him the giant footprint next to their city - Gappu's own! Sorry...
Grandpa Snail (slow running gag) unrolls the map. Tiki shows how strong he is (crumb: Easy!) and comes along.
Sheldon's taxi: too slow with an elephant on the shell... TURBO! -> grass jungle: crash into a dew drop, Tiki stops a rolling
dew ball (Easy!... it bursts on his head), turbo without riders (they hang in the air... fall). Hopz hops on a mushroom to his
beat and lands in front of them; he knows the way. Everyone hops to the beat.
PUDDLE SEA with a hose waterfall: Tiki lifts a leaf boat (Easy!); Hopz hops to the dripping beat - out of the boat - splash -
Gappu's trunk pulls him back; the hose current spins the boat; Gappu's EARS become a sail -> crash-landing on the far shore.
FLOWER FOREST (late afternoon): bee airport - Tiki is the marshal; a bee lands on Gappu's head; tulip catapult: Gappu flies,
ears = parachute, lands in a daisy (sticky nectar), slides down the stem. Mid SUBSCRIBE. SHED: cobweb trampoline - Gappu's
bounce sends him onto the giant toolbox, slide down the screwdriver - Sheldon is waiting (shortcut). SPRINKLER STORM at
sunset: drops crash like meteors, turbo slalom, ears = umbrella. BERRY BUSH: Big Toad blocks the way; tongue vs Tiki's
pebble shield (Easy!); tongue vs Hopz (misses every time - he hops on the beat). But the sprinkler water floods the toad's
home... Gappu chooses to help first: everyone builds a leaf dam (the toad too). The toad gives the red berry; it's too big
- Tiki lifts it to Gappu's mouth (Easy! payoff) - Gappu grows back. NORMAL GARDEN at sunset: the ant hill right next to his
foot - he remembers, tiptoes around it, switches the sprinkler off; Hopz's beat - Gappu can't help hopping - BOOM - every
tiny friend bounces (biggest laugh) - oops - tiptoe. GARDEN SHOW at night: the ribbon for the sunflower; the ants carry it
to Gappu, he lies on his tummy to take it; tiptoe dance party.
Moral: Big or small, everyone matters - watch where you step.
"""
import math
import random
from engine import *
from engine.canvas import lerp, clamp, sstep
from engine.tinyworld import tulip_cup

TA = 0.0            # Gappu's garden (hook)
TFL = 9.8           # flash-forward: sprinkler storm (tiny)
TA2 = 13.4          # back in the garden
TB = 25.0           # tiny world: the grass edge
TC = 35.0           # ANT CITY
TD = 100.6           # grass jungle (taxi ride, dew drops, Hopz)
TE = 150.2          # puddle sea + hose waterfall
TF = 204.6          # flower forest + bee airport (late afternoon)
TG = 256.0          # the garden shed
TH = 297.4          # sprinkler storm at sunset
TI = 317.8          # the berry bush + Big Toad
TK = 401.8          # normal garden at sunset (big again)
TL = 433.8          # Garden Show at night
TEND = 493.8
END = TEND + 6.0 + 3.0

K = 0.75            # Gappu's size in the tiny world (so the tiny cast stays big on screen)
TINY = 0.14         # tiny friends' size seen from the big garden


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


def size(a, t, k):
    a.grow(t, t + 0.001, k, k)


def ride_on(a, t0, t1, carrier, dx=0.0, dD=-0.05, h=0.45, smooth=True):
    a.attach.append((t0, t1, carrier, dx, dD, h, smooth))


def hop_off(a, t, carrier, dx=0.0, dD=-0.05, h=0.45):
    x, D, hh = carrier.world_pos(t)
    a.teleport(t, x + dx, D + dD)
    a.rise(t, t + 0.01, hh + h, hh + h)


def easy(s, A, t, item, dh=1.55, scale=1.0, var=0, dur=2.2, dx=0.0):
    """Tiki lifts something HUGE above his head - hup! - then the cool 'Easy!' smirk"""
    A.gesture(t, t + dur, 'hold_up')
    s.on_actor(item, t, t + dur, A, dh=dh, dx=dx, dD=-0.05, scale=scale, var=var)
    s.sfx(t, 'hup', 0.9)
    A.squash(t, 0.86, 0.25)
    F(A, t, 'flat', 'open', 'up')
    F(A, t + 0.6, 'smirk', 'happy', 'sly', 'sparkle', 1.0)
    s.sfx(t + 0.6, 'ding', 0.6)


def beat_hops(s, H, t, n=4, height=0.55, dur=0.5, x=None, D=None, sound=True):
    """Hopz hears a beat and CAN'T stop hopping (one hop per beat)"""
    if x is None:
        x, D, _ = H.world_pos(t)
    if sound:
        s.sfx(t, 'beat', 0.75)
    H.hop(t, t + n * dur, (x, D), height=height, hops=n)
    F(H, t, 'grin', 'happy', 'up', 'notes', n * dur)


def turbo(s, N, t0, t1, *pts):
    """Sheldon's TURBO: flame + zoom (no steps)"""
    N.sp['turbo'] = N.sp.get('turbo', []) + [(t0, t1)]
    N.slide(t0, t1, *pts)
    s.sfx(t0, 'turbo', 0.9)
    s.sfx(t0 + 0.3, 'whoosh', 0.7)
    F(N, t0, 'grin', 'wide', 'up')


def tongue(s, T, t0, t1, dx, dy):
    T.sp['tongue'] = T.sp.get('tongue', []) + [(t0, t1, dx, dy)]
    s.sfx(t0, 'thwip', 0.9)


def croak(s, T, t, d=0.8):
    T.sp['croak'] = T.sp.get('croak', []) + [(t, t + d)]
    s.sfx(t, 'croak', 0.9)


def ears(G, t0, t1):
    G.sp['ears_up'] = G.sp.get('ears_up', []) + [(t0, t1)]


def zwip(s, G, t, k0, k1):
    G.grow(t, t + 0.35, k0, k1)
    s.sfx(t, 'zwip', 0.9)
    G.squash(t, 1.15, 0.3)


def swirl(s, G, t0, t1, dh=0.0):
    k = 0
    tt = t0
    while tt < t1:
        s.on_actor('magic_swirl', tt, min(t1, tt + 0.2), G, dh=dh, scale=1.0, var=k, dD=-0.1)
        tt += 0.2
        k += 1


def tiny_world(s, t0, name, sky='day', seed=1900, rows=((36, 26, False), (24, 15, True)), sunset=False, night=False):
    loc = s.location(t0, name=name, sky=sky, ground='soil', seed=seed, far_trees=False, fireflies=False)
    for (D, h, dark) in rows:
        loc.add('giant_grass', x0=-46, x1=46, D=D, h=h, dark=dark, sunset=sunset, night=night)
    return loc


def drops(s, t0, t1, xs, D0, D1, seed, scale=1.6, step=1.1, shake=True):
    """giant water drops falling from the sky (sprinkler storm): drop -> SPLOOSH -> splash crown"""
    rng = random.Random(seed)
    t = t0
    while t < t1:
        x = rng.uniform(*xs)
        D = rng.uniform(D0, D1)
        s.drop('big_drop', t, t + 0.6, (x, D, 12.0), (x, D, 0.0), scale=scale)
        s.prop('big_drop', t + 0.6, t + 1.0, x, D, 0.0, scale=scale, var=1)
        s.sfx(t + 0.6, 'sploosh', 0.5, pan=clamp(x / 12.0, -1, 1))
        if shake:
            s.shake(t + 0.6, 0.6, 0.2)
        t += step * rng.uniform(0.7, 1.3)


# ============================================================================= locations
def garden(s, t0, sky='day', seed=1901, on=None, show=False):
    loc = s.location(t0, name='garden ' + sky, sky=sky, ground='grass', seed=seed, fireflies=False)
    loc.add('cabin', x=-11.0, D=17.0, lit=sky != 'day', smoke=sky == 'day')
    loc.add('fence', x0=-16.0, x1=16.0, D=13.2)
    loc.add('flowers', x=-6.0, D=10.4, n=9, w=3.0)
    loc.add('flowers', x=9.0, D=11.0, n=7, w=2.4)
    loc.add('prize_sunflower', x=1.6, D=8.8, bob=[(t0 + 1.4, t0 + 3.6)])
    if not show:
        loc.add('show_poster', x=6.4, D=9.8)
    loc.add('ant_hill', x=-1.3, D=7.2, panic=[(TA + 7.6, TA + 11.0)] if sky == 'day' else [(TK + 22.6, TK + 25.0)])
    loc.add('sprinkler', x=-5.2, D=9.6, on=on or [])
    loc.add('blueberry_bush', x=4.4, D=7.6, glow=TA2 - 0.2, gone=TA2 + 3.0)
    loc.add('berry_bush', x=10.4, D=8.6, scale=0.9)
    loc.add('pond', x=12.6, D=10.6, r=1.6, rd=0.6)
    return loc


# ============================================================================= A: the hook - Gappu's garden
def part_a(s, G):
    t = TA
    garden(s, t, on=[(TA + 23.6, TA + 60.0)])
    s.music(t, 'tiny', key=0)
    s.title_card(t + 0.4, t + 4.0, 'Jungle Tales', 'Gappu Shrinks!')
    # shot 1: WHERE + WHO - Gappu waters his giant prize sunflower
    place(G, t, -0.6, 8.5)
    G.face(t, 0.6)
    G.hold(t, t + 6.2, 'watering_can', 'R')
    s.sfx(t + 0.4, 'splash', 0.4)
    s.sfx(t + 1.2, 'drip', 0.5)
    F(G, t, 'grin', 'happy', 'up')
    R(s, t, -4.2, 4.4, 8.6, -0.3, 4.6)
    s.sfx(t + 1.6, 'sparkle', 0.7)
    G.gesture(t + 2.4, t + 4.0, 'hug')
    F(G, t + 2.6, 'grin', 'heart', 'up', 'heart', 1.2)
    S(s, t + 2.6, ['gappu'], 'medium', dx=0.8)
    # the GOAL as a picture: the Garden Show poster (sunflower, ribbon, sunset)
    R(s, t + 4.4, 5.0, 7.8, 9.8, 0.9, 2.8)
    s.sfx(t + 4.5, 'ding', 0.8)
    G.gesture(t + 4.6, t + 6.2, 'point', at=(6.4, 9.8, 1.8), hand='L')
    # proud happy stomp-dance... right next to the ant hill (he doesn't look down)
    s.music(t + 6.2, 'silly', lead='bassoon', drums='clock', bass='pizzbass', key=-2)
    G.walk(t + 6.2, t + 7.0, (-1.5, 7.9))
    G.face(t + 7.0, 0.0)
    G.jump(t + 7.2, height=0.35, dur=0.4)
    s.sfx(t + 7.6, 'step_heavy', 1.0)
    s.sfx(t + 7.6, 'thump', 0.8)
    s.shake(t + 7.6, 1.2, 0.3)
    F(G, t + 7.0, 'laugh', 'happy', 'up')
    S(s, t + 6.4, ['gappu'], 'full')
    # low close shot: the ant hill - tiny ants jump and scream (one giant foot right beside them)
    R(s, t + 7.8, -2.6, 0.2, 7.3, -0.05, 1.0)
    for k in range(4):
        s.sfx(t + 7.9 + k * 0.35, 'eek', 0.8, pan=-0.3 + k * 0.2)
    # ...and Gappu happily never notices
    G.gesture(t + 8.8, t + 9.8, 'thumbs_up')
    F(G, t + 8.8, 'grin', 'happy', 'up')
    S(s, t + 8.8, ['gappu'], 'close', dy=0.1)


def part_flash(s, G, A):
    """FLASH-FORWARD (3 s): tiny Gappu in a storm of giant drops"""
    t = TFL + 0.4
    dip(s, TFL)
    loc = tiny_world(s, t, 'flash storm', sky='sunset', seed=1909, sunset=True)
    loc.add('giant_sprinkler', x=14.0, D=32.0, on=[(t, t + 3.0)])
    s.music(t, 'tension', lead='harp', drums='taiko', key=1)
    size(G, t, K)
    place(G, t, -4.0, 8.4)
    G.walk(t, t + 2.8, (-1.0, 7.6), (2.0, 8.6), style='sprint')
    F(G, t, 'wow', 'wide', 'up')
    ears(G, t, t + 2.8)
    s.drop('big_drop', t + 0.2, t + 0.8, (0.2, 8.2, 12.0), (0.2, 8.2, 0.0), scale=1.8)
    s.prop('big_drop', t + 0.8, t + 1.3, 0.2, 8.2, 0.0, scale=1.8, var=1)
    s.sfx(t + 0.8, 'sploosh', 0.7)
    s.shake(t + 0.8, 0.9, 0.25)
    s.drop('big_drop', t + 1.4, t + 2.0, (3.0, 8.8, 12.0), (3.0, 8.8, 0.0), scale=1.8)
    s.prop('big_drop', t + 2.0, t + 2.5, 3.0, 8.8, 0.0, scale=1.8, var=1)
    s.sfx(t + 2.0, 'sploosh', 0.7)
    S(s, t, ['gappu'], 'full', move=0.6)
    dip(s, TA2 - 0.2)
    size(G, TA2 - 0.2, 1.0)


def part_a2(s, G):
    t = TA2
    garden(s, t, on=[(TA + 23.6, TA + 60.0)])
    s.music(t, 'silly', lead='kazoo', drums='clock', key=3)
    place(G, t, -0.6, 8.2)
    # a sparkle: the glowing blue berry
    s.sfx(t, 'sparkle', 0.9)
    G.look_at(t, t + 1.6, (4.6, 7.6, 0.6))
    F(G, t + 0.3, 'o', 'wide', 'up', '?', 1.0)
    S(s, t, ['gappu'], 'medium', dx=1.0)
    R(s, t + 0.8, 3.0, 5.8, 7.6, 0.1, 1.4)
    G.tiptoe(t + 1.6, t + 2.8, (3.6, 7.85))
    S(s, t + 1.8, ['gappu'], 'full', move=0.5)
    # sniff... pick it with the trunk... pop it in
    G.gesture(t + 2.8, t + 3.2, 'reach', at=(4.6, 7.6, 0.6))
    s.sfx(t + 2.8, 'whoosh_up', 0.4)
    G.hold(t + 3.2, t + 4.2, 'blue_berry', 'R')
    F(G, t + 3.2, 'grin', 'happy', 'up')
    G.gesture(t + 3.8, t + 4.4, 'eat')
    s.sfx(t + 4.3, 'gulp', 1.0)
    F(G, t + 4.4, 'chew', 'happy', 'up')
    S(s, t + 3.0, ['gappu'], 'close', dy=0.1)
    # hic! - sparkles swirl - ZWIP ZWIP ZWIP: he shrinks
    s.music(t + 5.2, 'dreamy', lead='harp', drums='clock', key=5)
    G.squash(t + 5.0, 1.12, 0.3)
    s.sfx(t + 5.0, 'boing', 0.4)
    F(G, t + 5.0, 'o', 'wide', 'up', '!', 0.8)
    swirl(s, G, t + 5.2, t + 8.4)
    s.sfx(t + 5.2, 'magic', 0.8)
    R(s, t + 5.2, 1.2, 6.2, 7.9, -0.2, 3.4)
    zwip(s, G, t + 5.8, 1.0, 0.6)
    F(G, t + 6.2, 'wow', 'wide', 'up')
    R(s, t + 6.6, 2.3, 5.0, 7.9, -0.1, 1.9)
    zwip(s, G, t + 6.8, 0.6, 0.32)
    R(s, t + 7.6, 2.95, 4.25, 7.9, -0.05, 0.85)
    zwip(s, G, t + 7.8, 0.32, 0.14)
    # tiny! he looks at his tiny hands... grass tufts are taller than him
    G.gesture(t + 8.6, t + 9.8, 'arms_up')
    F(G, t + 8.6, 'wow', 'wide', 'up', '!', 1.0)
    s.sfx(t + 8.6, 'eek', 1.0)
    S(s, t + 8.6, ['gappu'], 'full')
    G.look_at(t + 9.8, t + 11.0, (1.6, 8.8, 3.4))
    F(G, t + 9.8, 'o', 'wide', 'up')
    R(s, t + 9.8, 2.0, 5.0, 8.2, -0.05, 2.2)
    # the sprinkler clicks on... water arcs come over
    s.sfx(t + 10.0, 'tick', 0.7)
    s.sfx(t + 10.2, 'splash', 0.6)
    R(s, t + 10.4, -7.0, 5.0, 8.6, -0.2, 3.6)
    F(G, t + 10.6, 'wow', 'wide', 'up', 'sweat', 1.2)
    S(s, t + 11.0, ['gappu'], 'close', dy=0.1)
    s.sfx(t + 11.2, 'whoosh_down', 0.8)
    s.fade(TB - 0.4, 0.8, 'dip')


# ============================================================================= B: the tiny world - grass edge
def part_b(s, G):
    t = TB
    loc = tiny_world(s, t, 'grass edge', seed=1902)
    loc.add('giant_stem', x=7.5, D=17.0, w=2.2, leaf=-1)
    loc.add('giant_sprinkler', x=-22.0, D=36.0, on=[(t, t + 10.0)])
    loc.add('dew_drop', x=-6.5, D=9.4, r=0.7)
    loc.add('rock', x=5.0, D=11.0, scale=2.2)
    s.music(t, 'tiny', lead='harp', key=-2)
    size(G, t, K)
    place(G, t, 0.0, 8.0)
    G.sit(t, t + 2.2)
    F(G, t, 'o', 'dizzy', 'up', 'stars', 1.4)
    S(s, t, ['gappu'], 'full')
    # he looks up: grass as tall as trees, the sunflower stem like a giant tower
    G.look_at(t + 1.6, t + 4.0, (7.5, 17.0, 10.0))
    F(G, t + 1.8, 'wow', 'wide', 'up')
    s.sfx(t + 1.8, 'ooh', 0.6)
    R(s, t + 1.8, -9.0, 11.0, 12.0, -0.5, 13.0, move=1.2)
    G.rise(t + 2.2, t + 2.21, 0.0, 0.0)
    # a ladybug as big as a car walks past - he jumps back, then waves at it
    s.drop('ladybug', t + 3.6, t + 7.6, (-9.0, 9.6, 0.0), (8.0, 9.6, 0.0), scale=1.5)
    s.sfx(t + 3.8, 'step', 0.5)
    G.jump(t + 4.4, height=0.5, dur=0.5)
    F(G, t + 4.4, 'wow', 'wide', 'up', '!', 0.8)
    S(s, t + 3.8, ['gappu'], 'full', dx=-1.0)
    G.gesture(t + 5.4, t + 6.6, 'wave', hand='R')
    F(G, t + 5.4, 'grin', 'happy', 'up')
    # a GIANT drop from the sprinkler falls right next to him - SPLOOSH
    s.music(t + 7.2, 'chase', lead='xylo', drums='taiko', key=2)
    s.drop('big_drop', t + 7.4, t + 8.0, (-2.0, 8.3, 13.0), (-2.0, 8.3, 0.0), scale=1.8)
    s.prop('big_drop', t + 8.0, t + 8.5, -2.0, 8.3, 0.0, scale=1.8, var=1)
    s.sfx(t + 8.0, 'sploosh', 0.9)
    s.shake(t + 8.0, 1.2, 0.3)
    R(s, t + 7.2, -5.0, 3.0, 8.2, -0.2, 6.0)
    G.jump(t + 8.0, height=0.6, dur=0.5)
    F(G, t + 8.0, 'wow', 'wide', 'up', 'sweat', 1.0)
    # the splash wave scoops him up and carries him away...
    s.drop('water_wave', t + 8.4, t + 10.0, (-6.0, 8.0, 0.0), (12.0, 8.0, 0.0), scale=1.4)
    G.rise(t + 8.8, t + 9.2, 0.0, 0.55)
    G.slide(t + 8.9, t + 10.0, (10.0, 8.0))
    G.gesture(t + 8.9, t + 10.0, 'arms_up')
    s.sfx(t + 8.8, 'splash', 0.9)
    s.sfx(t + 9.0, 'whoosh', 0.7)
    S(s, t + 8.8, ['gappu'], 'full', move=0.8)


# ============================================================================= C: ANT CITY
def part_c(s, G, A, P, N, ants):
    t = TC
    loc = tiny_world(s, t, 'ant city', seed=1903)
    loc.add('ant_city', x=1.0, D=13.6)
    loc.add('ant_line', x0=-14.0, x1=14.0, D=10.8, n=10, speed=0.9, freeze=[(t + 2.2, t + 12.0)])
    loc.add('footprint', x=10.6, D=9.9, r=3.0)
    loc.add('dew_drop', x=-9.0, D=9.6, r=0.6)
    loc.add('rock', x=-6.0, D=12.0, scale=2.0)
    s.music(t, 'chase', lead='xylo', drums='taiko', key=2)
    # the wave arrives and drops him right in front of the city gate
    place(G, t, -12.0, 8.4, 0.55)
    s.drop('water_wave', t, t + 1.6, (-13.0, 8.4, 0.0), (0.0, 8.4, 0.0), scale=1.4)
    G.slide(t, t + 1.5, (-1.6, 8.4))
    G.gesture(t, t + 1.5, 'arms_up')
    G.rise(t + 1.5, t + 1.8, 0.55, 0.0)
    s.sfx(t + 1.8, 'thump', 0.8)
    G.sit(t + 1.8, t + 3.6)
    F(G, t + 1.8, 'wavy', 'dizzy', 'up', 'stars', 1.4)
    S(s, t, ['gappu'], 'full', move=0.8)
    # all the ants FREEZE and stare
    s.sfx(t + 2.4, 'ooh', 0.6)
    R(s, t + 2.4, -6.0, 6.0, 11.0, -0.3, 5.5)
    for a in ants:
        a.look_at(t + 2.2, t + 12.0, 'gappu')
    s.crowd_react(t + 2.4, t + 4.0, 'gasp')
    # Tiki marches up - hard hat, frown, hands on hips
    s.music(t + 3.6, 'heroic', lead='kazoo', drums='march', bass='pizzbass', key=-1)
    place(A, t, 5.0, 8.6)
    A.hide(t, t + 3.4)
    A.walk(t + 3.6, t + 5.4, (0.4, 8.5))
    s.sfx(t + 3.6, 'march', 0.7)
    A.gesture(t + 5.4, t + 7.0, 'hips')
    F(A, t + 5.4, 'frown', 'angry', 'angry', 'anger', 1.2)
    G.rise(t + 3.6, t + 3.61, 0.0, 0.0)
    F(G, t + 3.8, 'o', 'wide', 'up')
    S(s, t + 4.0, ['tiki'], 'full')
    S(s, t + 5.6, ['tiki', 'gappu'], 'medium')
    # he POINTS: the giant footprint crater next to their city
    A.gesture(t + 7.0, t + 9.6, 'point', at=(10.6, 9.9, 0.0))
    s.sfx(t + 7.2, 'whoosh', 0.5)
    R(s, t + 7.6, 5.0, 15.0, 9.8, -0.3, 4.0)
    s.sfx(t + 7.8, 'drumroll', 0.5)
    # Gappu looks at the crater... at his own foot... it's HIS footprint
    G.look_at(t + 8.0, t + 10.0, (10.6, 9.9, 0.0))
    F(G, t + 9.6, 'o', 'wide', 'sad', 'sweat', 1.4)
    S(s, t + 9.6, ['gappu'], 'close', dy=0.1)
    G.gesture(t + 11.2, t + 12.6, 'facepalm')
    s.sfx(t + 11.4, 'fail', 0.6)
    S(s, t + 11.2, ['gappu', 'tiki'], 'medium')
    # sorry...
    s.music(t + 12.8, 'sad', lead='harp', drums='clock', key=2)
    G.gesture(t + 12.8, t + 14.6, 'cover_mouth')
    F(G, t + 12.8, 'frown', 'sad', 'sad')
    G.gesture(t + 14.8, t + 16.4, 'offer', hand='R')
    S(s, t + 13.4, ['gappu'], 'close', dy=0.1)
    A.gesture(t + 15.2, t + 17.0, 'hips')
    F(A, t + 15.2, 'flat', 'open', 'angry')
    S(s, t + 15.4, ['tiki'], 'close', dy=0.1)
    # "I was BIG! The show is at SUNSET!" - big arms, pointing at the sky
    s.music(t + 17.0, 'silly', lead='bassoon', drums='bossa', key=0)
    G.gesture(t + 17.0, t + 18.6, 'arms_up')
    G.jump(t + 17.2, height=0.4, dur=0.45)
    F(G, t + 17.0, 'grin', 'wide', 'up')
    S(s, t + 17.0, ['gappu'], 'full')
    G.gesture(t + 18.8, t + 20.2, 'point', at='up')
    F(G, t + 18.8, 'talk', 'open', 'up')
    # the ants laugh at the tiny elephant
    for a in ants:
        a.laugh(t + 20.0, t + 22.0)
    A.laugh(t + 20.0, t + 22.0)
    s.sfx(t + 20.0, 'giggle', 0.8)
    s.sfx(t + 20.2, 'tiny_cheer', 0.4)
    R(s, t + 20.0, -6.0, 6.0, 9.6, -0.3, 4.2)
    F(G, t + 22.0, 'frown', 'sad', 'sad', 'sweat', 1.0)
    S(s, t + 22.0, ['gappu'], 'close', dy=0.1)
    # Grandpa Snail is coming... sloooowly (everyone waits)
    s.music(t + 23.4, 'sleepy', lead='bassoon', bass='pizzbass', key=-3)
    place(P, t, 6.6, 8.2)
    P.hide(t, t + 23.0)
    P.walk(t + 23.4, t + 30.0, (3.0, 8.3))
    P.face(t + 23.4, -0.6)
    F(P, t + 23.4, 'smile', 'sleepy', 'neutral')
    S(s, t + 23.4, ['grandpa'], 'full')
    for k in range(6):
        s.sfx(t + 24.0 + k * 0.5, 'tick', 0.4)
    S(s, t + 25.6, ['tiki'], 'medium')
    A.gesture(t + 25.6, t + 27.2, 'hips')
    F(A, t + 25.6, 'flat', 'sleepy', 'flat')
    S(s, t + 27.2, ['grandpa'], 'full')
    S(s, t + 28.8, ['gappu', 'tiki', 'grandpa'], 'full')
    # he adjusts his glasses... nods... and unrolls a LEAF MAP from his shell
    P.gesture(t + 30.0, t + 31.0, 'scratch')
    P.nod(t + 31.0, t + 31.8)
    F(P, t + 31.0, 'smile', 'open', 'up', 'idea', 1.0)
    S(s, t + 30.2, ['grandpa'], 'close', dy=0.1)
    P.gesture(t + 32.0, t + 40.0, 'hold_up')
    s.on_actor('garden_map', t + 32.2, t + 40.0, P, dh=1.0, dx=-0.95, dD=-0.2, scale=1.25)
    s.sfx(t + 32.2, 'rustle', 0.8)
    s.music(t + 32.2, 'bossa', lead='harp', key=4)
    # THE GOAL as a picture: the bush with the RED berry by the puddle - before the sun goes down
    R(s, t + 33.0, 0.4, 3.6, 8.1, 0.95, 2.35)
    s.sfx(t + 33.2, 'sparkle', 0.9)
    s.sfx(t + 34.4, 'ding', 0.7)
    F(G, t + 36.0, 'wow', 'wide', 'up', '!', 0.8)
    S(s, t + 36.0, ['gappu'], 'close', dy=0.1)
    R(s, t + 37.6, 0.4, 3.6, 8.1, 0.95, 2.35)
    # Grandpa mimes: eat the berry -> grow BIG again
    P.gesture(t + 40.2, t + 41.2, 'eat')
    P.gesture(t + 41.2, t + 42.4, 'arms_up')
    s.sfx(t + 41.2, 'grow_up', 0.5)
    S(s, t + 40.2, ['grandpa'], 'medium')
    F(G, t + 42.4, 'grin', 'wide', 'up', 'idea', 1.0)
    G.jump(t + 42.6, height=0.6, dur=0.5)
    s.sfx(t + 42.6, 'tada', 0.7)
    S(s, t + 42.4, ['gappu'], 'full')
    # ...but it's sooo far. Tiki rolls his eyes - then shows how STRONG he is: a giant crumb - Easy!
    s.music(t + 43.8, 'funky', lead='xylo', bass='pizzbass', drums='clock', key=1)
    G.gesture(t + 43.8, t + 45.0, 'point', at='right')
    F(G, t + 44.4, 'frown', 'open', 'sad')
    s.prop('big_crumb', t, t + 45.6, -4.2, 8.2, 0.0, scale=1.6)
    A.walk(t + 44.0, t + 45.4, (-3.6, 8.25))
    S(s, t + 44.4, ['tiki'], 'full')
    easy(s, A, t + 45.6, 'big_crumb', dh=1.5, scale=1.6, dur=2.4)
    S(s, t + 46.0, ['tiki'], 'medium', dy=-0.3)
    F(G, t + 46.2, 'wow', 'wide', 'up', '!', 0.8)
    s.prop('big_crumb', t + 48.0, t + 66.0, -6.4, 9.4, 0.0, scale=1.6)
    s.sfx(t + 48.0, 'thump', 0.7)
    A.gesture(t + 48.4, t + 49.6, 'thumbs_up')
    F(A, t + 48.4, 'grin', 'happy', 'up')
    S(s, t + 48.4, ['tiki', 'gappu'], 'medium')
    G.gesture(t + 48.8, t + 50.2, 'hug')
    F(G, t + 48.8, 'grin', 'happy', 'up', 'heart', 1.2)
    # HONK HONK: Sheldon's taxi arrives... slowly
    s.music(t + 50.4, 'sleepy', lead='kazoo', drums='clock', bass='pizzbass', key=2)
    place(N, t, -8.0, 8.6)
    N.hide(t, t + 50.0)
    N.walk(t + 50.4, t + 55.0, (-3.2, 8.6))
    N.face(t + 50.4, 0.7)
    s.sfx(t + 50.6, 'honk', 0.9)
    F(N, t + 50.6, 'grin', 'happy', 'up')
    S(s, t + 50.6, ['sheldon'], 'full')
    P.gesture(t + 52.6, t + 54.0, 'wave', hand='L')
    s.sfx(t + 54.6, 'honk', 0.7)
    S(s, t + 54.0, ['sheldon', 'gappu', 'tiki'], 'full')
    # they climb onto the shell
    G.walk(t + 55.0, t + 56.0, (-3.0, 8.4))
    A.walk(t + 55.0, t + 56.0, (-2.6, 8.4))
    G.jump(t + 56.2, height=0.9, dur=0.5)
    A.jump(t + 56.6, height=0.9, dur=0.5)
    ride_on(G, t + 56.6, TD, N, dx=-0.55, dD=-0.06, h=1.1)
    ride_on(A, t + 57.0, TD, N, dx=0.0, dD=-0.09, h=1.05)
    G.sit(t + 56.6, TD)
    A.sit(t + 57.0, TD)
    s.sfx(t + 56.7, 'thump', 0.8)
    N.squash(t + 56.7, 0.82, 0.4)
    F(N, t + 56.8, 'wavy', 'wide', 'up', 'sweat', 1.4)
    S(s, t + 56.4, ['sheldon'], 'full')
    # too heavy: he crawls... 20 cm...
    N.walk(t + 58.2, t + 61.4, (-2.7, 8.6))
    N.mode(t + 58.2, t + 61.4, 'tremble')
    F(N, t + 58.2, 'flat', 'closed', 'angry')
    S(s, t + 58.2, ['sheldon'], 'medium')
    F(G, t + 60.0, 'flat', 'sleepy', 'flat')
    S(s, t + 60.0, ['gappu', 'tiki'], 'close')
    # Tiki taps the shell - Sheldon winks... TURBO! ZOOM!
    A.gesture(t + 61.4, t + 62.2, 'pat')
    s.sfx(t + 61.6, 'knock', 0.6)
    F(N, t + 62.2, 'smirk', 'happy', 'sly')
    S(s, t + 62.2, ['sheldon'], 'close', dy=0.1)
    s.music(t + 63.2, 'chase', lead='kazoo', drums='chase', key=4, bpm=8)
    turbo(s, N, t + 63.4, t + 64.6, (16.0, 8.6))
    F(G, t + 63.4, 'wow', 'wide', 'up')
    F(A, t + 63.4, 'wow', 'wide', 'up')
    P.mode(t + 63.6, t + 65.0, 'tremble')
    F(P, t + 63.6, 'o', 'wide', 'up', 'sweat', 1.0)
    s.on_actor('dust', t + 63.6, t + 64.4, N, dh=0.2, dx=-1.0, scale=1.6)
    R(s, t + 63.2, -6.0, 8.0, 8.6, -0.3, 4.0)
    S(s, t + 64.6, ['grandpa'], 'medium')
    for a in [P] + ants:
        a.hide(TD, 1e9)


# ============================================================================= D: grass jungle - taxi ride, dew drops, Hopz
def part_d(s, G, A, N, H):
    t = TD
    loc = tiny_world(s, t, 'grass jungle', seed=1904, rows=((38, 28, False), (26, 17, True), (19, 11, False)))
    loc.add('dew_drop', x=9.2, D=9.0, r=0.95, burst=t + 3.9)
    loc.add('big_mushroom', x=-1.0, D=11.6, scale=1.2, color=(230, 120, 40), bounce=[(t + 31.0, t + 31.6)])
    loc.add('rock', x=-9.0, D=11.0, scale=2.4)
    loc.add('dew_drop', x=-5.0, D=12.6, r=0.6)
    loc.add('fern', x=12.0, D=3.0, scale=2.4)
    s.music(t, 'chase', lead='kazoo', drums='chase', key=4, bpm=8)
    # TURBO ride through the grass jungle
    place(N, t, -14.0, 8.6)
    N.face(t, 0.9)
    ride_on(G, t, t + 7.4, N, dx=-0.55, dD=-0.06, h=1.1)
    ride_on(A, t, t + 7.4, N, dx=0.0, dD=-0.09, h=1.05)
    G.sit(t, t + 7.4)
    A.sit(t, t + 7.4)
    turbo(s, N, t, t + 3.2, (7.6, 8.6))
    s.on_actor('dust', t, t + 3.2, N, dh=0.2, dx=-1.0, scale=1.6)
    S(s, t, ['sheldon'], 'full', move=0.4)
    s.sfx(t + 3.0, 'brake', 0.9)
    # can't stop - SPLASH into a giant dew drop - everyone soaked
    N.slide(t + 3.2, t + 3.9, (8.4, 8.6))
    s.sfx(t + 3.9, 'splash', 1.0)
    s.sfx(t + 4.0, 'sploosh', 0.6)
    s.shake(t + 3.9, 0.8, 0.25)
    for a in (G, A, N):
        a.shiver(t + 4.4, t + 6.4)
        F(a, t + 4.4, 'wavy', 'wide', 'sad', 'sweat', 1.4)
    R(s, t + 3.6, 4.6, 12.0, 8.6, -0.3, 3.6)
    S(s, t + 6.4, ['gappu', 'tiki'], 'close')
    # off the shell for a rest...
    hop_off(G, t + 7.4, N, dx=-0.55, dD=-0.06, h=1.1)
    hop_off(A, t + 7.4, N, dx=0.0, dD=-0.09, h=1.05)
    G.leap(t + 7.4, t + 8.0, (6.6, 8.2), height=0.6)
    A.leap(t + 7.4, t + 8.0, (5.6, 8.4), height=0.6)
    G.rise(t + 7.4, t + 8.0, G.world_pos(t + 7.39)[2], 0.0)
    A.rise(t + 7.4, t + 8.0, A.world_pos(t + 7.39)[2], 0.0)
    G.squash(t + 8.0, 1.2, 0.3)
    s.sfx(t + 8.0, 'thump', 0.6)
    S(s, t + 7.6, ['gappu', 'tiki', 'sheldon'], 'full')
    # ...a dew ball comes ROLLING down the slope at them!
    s.music(t + 9.0, 'funky', lead='xylo', drums='hiphop', bass='pizzbass', key=-2)
    s.roll('dew_ball', t + 9.2, t + 12.6, [(-6.0, 8.3), (4.6, 8.3)], scale=1.0, radius=0.7, var=0)
    s.sfx(t + 9.2, 'rumble', 0.6)
    F(G, t + 9.6, 'wow', 'wide', 'up', '!', 0.8)
    G.gesture(t + 9.6, t + 11.0, 'arms_up')
    R(s, t + 9.2, -6.0, 8.0, 8.4, -0.3, 3.4)
    G.walk(t + 10.4, t + 11.6, (8.0, 7.6), style='sprint')
    S(s, t + 11.0, ['tiki'], 'full', dx=-1.0)
    # Tiki STOPS it - lifts it over his head - Easy!...
    easy(s, A, t + 12.6, 'dew_ball', dh=1.5, scale=0.9, var=1, dur=2.8)
    S(s, t + 12.8, ['tiki'], 'medium', dy=-0.3)
    F(G, t + 13.4, 'wow', 'wide', 'up')
    # ...and it BURSTS on his head
    s.prop('splash', t + 15.4, t + 16.0, 4.6, 8.3, 1.4, scale=2.0)
    s.sfx(t + 15.4, 'splash', 1.0)
    A.shiver(t + 15.6, t + 17.0)
    F(A, t + 15.6, 'flat', 'closed', 'flat', 'sweat', 1.2)
    S(s, t + 15.6, ['tiki'], 'close', dy=0.1)
    G.laugh(t + 16.4, t + 18.0)
    N.laugh(t + 16.4, t + 18.0)
    s.sfx(t + 16.4, 'laugh', 0.7)
    S(s, t + 16.4, ['gappu', 'sheldon'], 'medium')
    # back on the taxi - TURBO again... but WITHOUT the riders: they hang in the air... then fall
    s.music(t + 18.4, 'silly', lead='kazoo', drums='hiphop', key=1)
    N.walk(t + 18.0, t + 19.0, (6.4, 8.6))
    N.face(t + 19.0, 0.8)
    G.walk(t + 18.4, t + 19.4, (6.0, 8.4))
    A.walk(t + 18.4, t + 19.4, (6.8, 8.4))
    G.jump(t + 19.6, height=0.9, dur=0.5)
    A.jump(t + 19.8, height=0.9, dur=0.5)
    ride_on(G, t + 20.0, t + 22.0, N, dx=-0.55, dD=-0.06, h=1.1)
    ride_on(A, t + 20.2, t + 22.0, N, dx=0.0, dD=-0.09, h=1.05)
    G.sit(t + 20.0, t + 24.0)
    A.sit(t + 20.2, t + 24.0)
    S(s, t + 19.6, ['sheldon'], 'full')
    F(N, t + 21.6, 'grin', 'happy', 'up')
    # ZOOM! - the snail is gone, the riders stay sitting in the air
    N.sp['turbo'] = N.sp.get('turbo', []) + [(t + 22.0, t + 22.6)]
    N.slide(t + 22.0, t + 22.6, (20.0, 8.6))
    s.sfx(t + 22.0, 'turbo', 0.8)
    s.sfx(t + 22.0, 'whoosh', 0.8)
    for a, dx, dD, hh in ((G, -0.55, -0.06, 1.1), (A, 0.0, -0.09, 1.05)):
        x0, D0, h0 = N.world_pos(t + 21.99)
        a.teleport(t + 22.0, x0 + dx, D0 + dD)
        a.rise(t + 22.0, t + 23.2, h0 + hh, h0 + hh)
        a.rise(t + 23.2, t + 23.7, h0 + hh, 0.0)
        F(a, t + 22.3, 'flat', 'open', 'flat')
        F(a, t + 22.9, 'o', 'wide', 'up', '!', 0.6)
    s.sfx(t + 23.0, 'slide_down', 0.8)
    s.sfx(t + 23.7, 'thump', 0.9)
    s.shake(t + 23.7, 0.8, 0.25)
    S(s, t + 22.0, ['gappu', 'tiki'], 'full')
    F(G, t + 23.8, 'wavy', 'dizzy', 'up', 'stars', 1.4)
    F(A, t + 23.8, 'wavy', 'dizzy', 'up', 'stars', 1.4)
    # Sheldon zooms back, very sorry
    N.face(t + 24.4, -0.8)
    turbo(s, N, t + 24.4, t + 25.4, (8.6, 8.6))
    F(N, t + 25.6, 'innocent', 'open', 'sad', 'sweat', 1.0)
    N.gesture(t + 25.6, t + 26.8, 'shrug')
    S(s, t + 25.0, ['sheldon', 'gappu'], 'full')
    # BOOM-BAP... a beat! Hopz hops on top of the big mushroom, headphones on, can't stop
    s.music(t + 27.0, 'party', lead='kazoo', drums='hiphop', bass='drive', key=-3)
    place(H, t, -1.0, 11.45, 2.64)
    H.hide(t, t + 26.8)
    for k in range(3):
        beat_hops(s, H, t + 27.0 + k * 2.0, n=4, height=0.6 + 0.3 * k, x=-1.0, D=11.45)
    s.sfx(t + 33.0, 'boing', 0.6)
    R(s, t + 27.0, -6.0, 4.0, 11.4, -0.3, 6.4)
    G.look_at(t + 27.2, t + 33.0, 'hopz')
    A.look_at(t + 27.2, t + 33.0, 'hopz')
    F(G, t + 27.4, 'o', 'wide', 'up', '?', 1.0)
    S(s, t + 29.0, ['hopz'], 'medium', dy=0.3)
    S(s, t + 31.0, ['gappu', 'tiki'], 'medium')
    # the last hop throws him off the mushroom - he lands right in front of Gappu, nose to nose
    H.leap(t + 33.0, t + 34.4, (5.2, 8.2), height=2.0)
    H.rise(t + 33.0, t + 34.4, 2.64, 0.0)
    s.sfx(t + 33.0, 'whoosh_up', 0.7)
    s.sfx(t + 34.4, 'thump', 0.6)
    R(s, t + 33.0, -3.0, 9.0, 9.6, -0.3, 6.0)
    F(G, t + 34.4, 'wow', 'wide', 'up', '!', 0.8)
    s.sfx(t + 34.5, 'eek', 0.8)
    S(s, t + 34.6, ['hopz', 'gappu'], 'close')
    H.gesture(t + 35.4, t + 36.8, 'wave', hand='L')
    F(H, t + 35.4, 'grin', 'happy', 'up')
    s.music(t + 36.0, 'bossa', lead='xylo', drums='hiphop', key=5)
    # Gappu shows where he must go (the map picture again) - Hopz knows the way: over the puddle!
    G.gesture(t + 37.0, t + 38.6, 'point', at='right')
    S(s, t + 37.0, ['gappu', 'hopz'], 'medium')
    H.nod(t + 38.6, t + 39.6)
    H.gesture(t + 39.6, t + 41.2, 'point', at='right', hand='R')
    F(H, t + 39.6, 'grin', 'open', 'up', 'idea', 1.0)
    S(s, t + 39.6, ['hopz'], 'close', dy=0.1)
    # Sheldon can't go on the water - he'll take a shortcut and meet them later
    N.gesture(t + 41.4, t + 43.0, 'wave', hand='R')
    s.sfx(t + 41.6, 'honk', 0.6)
    S(s, t + 41.4, ['sheldon'], 'medium')
    turbo(s, N, t + 43.2, t + 44.0, (-20.0, 8.6))
    N.face(t + 43.2, -1.0)
    N.hide(t + 44.0, TG + 31.0)
    # walking on with Hopz - every step is a hop to the beat, Gappu copies (THUMP, THUMP), Tiki bounces
    s.music(t + 44.2, 'adventure', lead='kazoo', drums='hiphop', bass='pizzbass', key=0)
    s.sfx(t + 44.2, 'beat', 0.6)
    s.sfx(t + 46.2, 'beat', 0.6)
    H.hop(t + 44.2, t + 48.2, (14.0, 8.4), height=0.55, hops=8)
    G.hop(t + 44.6, t + 48.6, (12.6, 8.2), height=0.45, hops=8)
    A.walk(t + 44.6, t + 48.6, (11.2, 8.6), style='skip')
    for k in range(8):
        s.sfx(t + 45.1 + k * 0.5, 'step_heavy', 0.5)
    F(G, t + 44.6, 'grin', 'happy', 'up', 'notes', 2.0)
    S(s, t + 44.4, ['gappu', 'hopz'], 'full', move=0.6)
    S(s, t + 47.0, ['tiki'], 'medium', move=0.4)


# ============================================================================= E: the puddle sea
POND = (0.0, 12.2, 8.6, 3.0)    # x, D, r, rd


def part_e(s, G, A, H, boat):
    t = TE
    loc = tiny_world(s, t, 'puddle sea', seed=1905, rows=((40, 28, False), (28, 16, True)))
    loc.add('pond', x=POND[0], D=POND[1], r=POND[2], rd=POND[3])
    loc.add('hose_fall', x=2.0, D=17.4, scale=1.0)
    loc.add('dew_drop', x=-11.4, D=9.6, r=0.6)
    loc.add('rock', x=11.0, D=9.8, scale=1.8)
    loc.add('rock', x=-12.6, D=12.4, scale=2.2)
    s.music(t, 'dreamy', lead='harp', drums='bossa', key=-1)
    s.sfx(t, 'rain', 0.4)
    for a, x in ((H, -11.6), (G, -10.4), (A, -9.2)):
        place(a, t, x - 2.0, 8.2)
        a.walk(t, t + 2.0, (x, 8.2))
    R(s, t, -12.0, 12.0, 12.0, -0.5, 12.0)
    # the hose waterfall pours into the puddle sea
    s.sfx(t + 0.4, 'splash', 0.6)
    s.sfx(t + 2.6, 'ooh', 0.5)
    R(s, t + 3.0, -13.0, -6.0, 8.4, -0.3, 3.2)
    F(G, t + 3.2, 'wow', 'wide', 'sad', 'sweat', 1.2)
    G.gesture(t + 3.4, t + 4.8, 'point', at=(0.0, 12.0, 0.0))
    # a big curled leaf on the beach - Tiki lifts it: Easy! - and launches it as a boat
    s.music(t + 5.0, 'funky', lead='kazoo', drums='clock', bass='pizzbass', key=3)
    s.prop('leaf_boat', t, t + 7.4, -7.0, 8.5, 0.0, scale=1.0)
    A.walk(t + 5.0, t + 6.4, (-7.0, 8.3))
    S(s, t + 5.0, ['tiki'], 'full')
    easy(s, A, t + 7.4, 'leaf_boat', dh=1.5, scale=0.9, dur=2.6)
    S(s, t + 7.6, ['tiki'], 'medium', dy=-0.3)
    A.walk(t + 10.0, t + 11.0, (-7.2, 8.9))
    A.gesture(t + 10.0, t + 11.0, 'hold_up')
    s.on_actor('leaf_boat', t + 10.0, t + 11.0, A, dh=1.5, dD=-0.05, scale=0.9)
    s.drop('leaf_boat', t + 11.0, t + 11.6, (-7.2, 9.9, 1.5), (-6.6, 10.0, 0.0), scale=1.0)
    s.sfx(t + 11.6, 'splash', 0.9)
    R(s, t + 10.0, -11.0, -3.0, 9.6, -0.3, 3.4)
    # the boat (a hidden carrier) - everyone jumps in, it wobbles
    place(boat, t, -6.6, 10.0)
    s.on_actor('leaf_boat', t + 11.6, TF, boat, dh=0.0, dD=0.08, scale=1.35, var=0)
    s.on_actor('leaf_boat', t + 11.6, TF, boat, dh=0.0, dD=-0.12, scale=1.35, var=1)
    for a, dx, tj in ((A, 0.95, t + 12.2), (G, -0.15, t + 13.2), (H, -1.0, t + 14.0)):
        a.leap(tj - 0.5, tj, (-6.6 + dx, 9.95), height=0.8)
        ride_on(a, tj, t + 44.0 if a is not H else t + 22.0, boat, dx=dx, dD=-0.05, h=0.55)
        a.sit(tj, t + 44.0 if a is not H else t + 18.4)
        a.no_shadow(tj, t + 44.0)
        s.sfx(tj, 'thump', 0.5)
    s.sfx(t + 13.2, 'splash', 0.6)
    G.squash(t + 13.2, 0.85, 0.4)
    F(A, t + 13.3, 'wow', 'wide', 'up', 'sweat', 1.0)
    S(s, t + 12.0, ['gappu', 'tiki'], 'full')
    # sailing - the boat drifts out over the puddle sea
    s.music(t + 15.0, 'dreamy', lead='harp', drums='clock', bass='pizzbass', key=2)
    boat.slide(t + 15.0, t + 26.0, (-2.0, 10.0))
    S(s, t + 15.0, ['gappu', 'tiki', 'hopz'], 'full', move=0.8)
    F(G, t + 15.4, 'grin', 'happy', 'up')
    # drip... drip... drip... drip - a BEAT - Hopz starts hopping... right out of the boat - SPLASH
    for k in range(6):
        s.sfx(t + 18.0 + k * 0.5, 'drip', 0.8)
    S(s, t + 18.0, ['hopz'], 'medium')
    F(H, t + 18.4, 'grin', 'happy', 'up', 'notes', 1.6)
    H.mode(t + 18.4, t + 21.8, 'tremble')
    F(G, t + 19.6, 'o', 'wide', 'up', '!', 0.8)
    S(s, t + 19.6, ['gappu', 'hopz'], 'medium')
    hop_off(H, t + 22.0, boat, dx=-1.0, dD=-0.05, h=0.55)
    H.leap(t + 22.0, t + 22.8, (-4.4, 10.6), height=0.9)
    H.rise(t + 22.0, t + 22.8, 0.55, 0.0)
    H.ok_water = getattr(H, 'ok_water', []) + [(t + 22.0, t + 27.0)]
    H.mode(t + 22.8, t + 25.6, 'swim')
    s.prop('splash', t + 22.8, t + 23.4, -4.4, 10.6, 0.0, scale=1.6)
    s.sfx(t + 22.8, 'splash', 1.0)
    F(H, t + 23.0, 'wow', 'wide', 'up', 'sweat', 1.2)
    R(s, t + 22.0, -7.0, 1.0, 10.4, -0.4, 3.0)
    # Gappu's TRUNK + hand pulls him back in
    G.gesture(t + 24.0, t + 25.8, 'reach', at=(-4.4, 10.6, 0.4))
    F(G, t + 24.0, 'flat', 'open', 'angry')
    S(s, t + 24.0, ['gappu'], 'close', dx=-0.5)
    H.leap(t + 25.6, t + 26.2, (-3.0, 9.95), height=0.7)
    H.rise(t + 25.6, t + 26.2, 0.0, 0.55)
    ride_on(H, t + 26.2, t + 44.0, boat, dx=-1.0, dD=-0.05, h=0.55)
    H.sit(t + 28.0, t + 44.0)
    s.sfx(t + 26.2, 'thump', 0.6)
    # he shakes off like a dog - all over Tiki
    H.shiver(t + 26.6, t + 27.8)
    s.prop('splash', t + 26.8, t + 27.4, -1.0, 9.9, 0.7, scale=1.2)
    s.sfx(t + 26.8, 'splash', 0.7)
    F(A, t + 27.0, 'flat', 'closed', 'flat', 'sweat', 1.2)
    S(s, t + 26.4, ['hopz', 'gappu', 'tiki'], 'medium')
    # the hose current grabs the boat - it SPINS - towards the waterfall!
    s.music(t + 28.4, 'chase', lead='harp', drums='taiko', key=-2)
    boat.slide(t + 28.4, t + 34.0, (0.6, 11.0), (2.6, 11.6))
    s.sfx(t + 28.4, 'rumble', 0.7)
    s.sfx(t + 29.0, 'splash', 0.6)
    loc.roll = lambda tt: (5.0 * math.sin((tt - (t + 28.4)) * 3.0) if t + 28.4 <= tt < t + 34.4 else 0.0)
    for a in (G, A, H):
        F(a, t + 28.6, 'wow', 'wide', 'up', 'sweat', 1.2)
    R(s, t + 28.4, -5.0, 7.0, 11.4, -0.6, 4.4)
    A.gesture(t + 30.0, t + 33.0, 'drum')
    H.gesture(t + 30.0, t + 33.0, 'drum')
    s.sfx(t + 30.0, 'splash', 0.4)
    S(s, t + 31.0, ['tiki', 'hopz'], 'medium')
    # IDEA: Gappu's big ears = a SAIL - the spray wind fills them - the boat ZOOMS to the far shore
    F(G, t + 33.0, 'grin', 'wide', 'up', 'idea', 1.0)
    s.sfx(t + 33.0, 'ding', 0.7)
    S(s, t + 33.0, ['gappu'], 'close', dy=0.1)
    ears(G, t + 34.0, t + 41.0)
    s.sfx(t + 34.0, 'flap', 0.8)
    s.sfx(t + 34.4, 'wind', 0.8)
    s.music(t + 34.4, 'heroic', lead='xylo', drums='taiko', bass='pizzbass', key=4)
    boat.slide(t + 35.0, t + 39.8, (6.4, 10.6))
    S(s, t + 34.6, ['gappu'], 'full', move=0.5)
    F(A, t + 36.0, 'grin', 'happy', 'up')
    F(H, t + 36.0, 'laugh', 'happy', 'up')
    R(s, t + 37.0, -3.0, 11.0, 10.6, -0.3, 4.0, move=1.0)
    # CRASH-landing on the far beach: the boat stops, everybody tumbles out
    boat.slide(t + 39.8, t + 40.4, (8.6, 9.2))
    s.sfx(t + 40.4, 'crash', 0.8)
    s.shake(t + 40.4, 1.0, 0.3)
    for a, x, dx in ((A, 11.4, 0.95), (G, 10.4, -0.15), (H, 9.4, -1.0)):
        hop_off(a, t + 40.4, boat, dx=dx, dD=-0.05, h=0.55)
        a.leap(t + 40.4, t + 41.2, (x, 8.4), height=0.9)
        a.rise(t + 40.4, t + 41.2, a.world_pos(t + 40.39)[2], 0.0)
        a.attach = [at for at in a.attach if not (at[2] is boat and at[0] < t + 40.4 < at[1])] + \
            [(at[0], t + 40.4) + tuple(at[2:]) for at in a.attach if at[2] is boat and at[0] < t + 40.4 < at[1]]
        a.modes = [m for m in a.modes if not (m[2] == 'sit' and m[0] < t + 40.4 < m[1])] + \
            [(m[0], t + 40.4) + tuple(m[2:]) for m in a.modes if m[2] == 'sit' and m[0] < t + 40.4 < m[1]]
        a.fall(t + 41.2, 1.2)
        F(a, t + 41.2, 'wavy', 'dizzy', 'up', 'stars', 1.2)
    s.sfx(t + 41.2, 'thump', 0.8)
    R(s, t + 40.2, 5.0, 13.5, 9.0, -0.3, 3.6)
    # the ears flop back down... everybody laughs
    G.laugh(t + 43.4, t + 45.0)
    H.laugh(t + 43.4, t + 45.0)
    A.laugh(t + 43.4, t + 45.0)
    s.sfx(t + 43.4, 'laugh', 0.8)
    S(s, t + 43.4, ['gappu', 'hopz', 'tiki'], 'medium')
    # ...but the sun is getting lower! no time!
    s.music(t + 45.6, 'tension', lead='bassoon', drums='clock', key=0)
    R(s, t + 45.6, -12.0, 12.0, 12.0, -0.5, 9.0)
    s.caption(t + 45.8, t + 48.6, 'Hurry! The sun is going down...')
    s.sfx(t + 45.8, 'tick', 0.7)
    s.sfx(t + 46.3, 'tick', 0.7)
    s.sfx(t + 46.8, 'tick', 0.7)
    F(G, t + 47.6, 'wow', 'wide', 'sad', 'sweat', 1.2)
    S(s, t + 47.6, ['gappu'], 'close', dy=0.1)
    G.gesture(t + 49.0, t + 50.4, 'come_here')
    S(s, t + 49.0, ['gappu', 'tiki', 'hopz'], 'full')
    G.walk(t + 50.4, t + 54.0, (16.0, 8.2), style='sprint')
    A.walk(t + 50.6, t + 54.0, (16.0, 8.6), style='sprint')
    H.hop(t + 50.6, t + 54.0, (16.0, 8.4), height=0.6, hops=6)
    S(s, t + 50.4, ['gappu'], 'full', move=0.6)
    s.music(t + 50.4, 'adventure', lead='xylo', drums='clock', bass='pizzbass', key=6)
    dip(s, TF)


# ============================================================================= F: flower forest + bee airport (late afternoon)
def part_f(s, G, A, H):
    t = TF
    loc = tiny_world(s, t, 'flower forest', sky='sunset', seed=1906, sunset=True, rows=((40, 30, False), (28, 18, True)))
    tul = loc.add('giant_tulip', x=-5.2, D=9.6, col=(236, 70, 100), bend=(t + 24.0, t + 26.0), fling=t + 30.0, dir=1)
    loc.add('giant_tulip', x=-10.0, D=12.0, col=(250, 180, 50), scale=1.1)
    loc.add('giant_daisy', x=9.0, D=10.4, scale=1.0)
    loc.add('giant_daisy', x=14.0, D=13.0, scale=1.2, col=(250, 200, 230))
    loc.add('giant_tulip', x=4.0, D=14.0, col=(170, 90, 230), scale=1.2)
    loc.add('bee_runway', x=-2.0, D=11.4, w=12.0)
    s.music(t, 'adventure', lead='xylo', drums='clock', bass='pizzbass', key=6)
    for a, x, D in ((G, -14.0, 8.2), (A, -15.0, 8.6), (H, -16.0, 8.4)):
        place(a, t, x, D)
    G.walk(t, t + 2.2, (-8.0, 8.2))
    A.walk(t, t + 2.2, (-9.0, 8.6))
    H.hop(t, t + 2.2, (-10.2, 8.4), height=0.5, hops=4)
    R(s, t, -14.0, 12.0, 12.0, -0.4, 10.0)
    # BZZZZ - a bee as big as a car zooms in low over their heads - DUCK!
    s.drop('big_bee', t + 2.4, t + 4.2, (-18.0, 8.6, 2.6), (6.0, 11.4, 0.3), scale=1.4, var=1)
    s.drop('big_bee', t + 4.2, t + 6.8, (6.0, 11.4, 0.3), (4.0, 11.4, 0.0), scale=1.4, var=0)
    s.sfx(t + 2.4, 'buzz_big', 0.9)
    for a in (G, A, H):
        a.squash(t + 3.0, 0.7, 0.6)
        a.gesture(t + 3.0, t + 3.8, 'cover_eyes')
    S(s, t + 2.6, ['gappu', 'tiki', 'hopz'], 'full')
    # it's a BEE AIRPORT: bees landing on the leaf runway one after another
    s.music(t + 5.0, 'carnival', lead='kazoo', drums='clock', bass='pizzbass', key=2)
    R(s, t + 5.0, -9.0, 6.0, 11.4, -0.3, 5.0)
    for k in range(3):
        t0 = t + 6.0 + k * 2.4
        s.drop('big_bee', t0, t0 + 1.6, (-20.0 - k * 3, 11.4, 4.0), (-6.0 + k * 3.0, 11.4, 0.0), scale=1.2, var=1)
        s.prop('big_bee', t0 + 1.6, t + 22.0, -6.0 + k * 3.0, 11.4, 0.0, scale=1.2, var=0)
        s.sfx(t0, 'buzz_big', 0.6)
    # Tiki becomes the marshal: two leaf paddles - STOP - the bees wait - everybody crosses
    A.walk(t + 10.0, t + 11.4, (-3.0, 9.6))
    A.gesture(t + 11.4, t + 13.6, 'wave_both')
    A.hold(t + 11.4, t + 16.6, 'leaf', 'L')
    A.hold(t + 11.4, t + 16.6, 'leaf', 'R')
    s.sfx(t + 11.4, 'whistle', 0.7)
    F(A, t + 11.4, 'flat', 'open', 'angry')
    S(s, t + 11.4, ['tiki'], 'full')
    s.drop('big_bee', t + 12.4, t + 13.8, (-20.0, 11.0, 3.2), (-8.0, 10.6, 2.0), scale=1.2, var=1)
    s.prop('big_bee', t + 13.8, t + 16.8, -8.0, 10.6, 2.0, scale=1.2, var=1)
    s.sfx(t + 12.4, 'buzz_big', 0.6)
    A.gesture(t + 13.6, t + 15.4, 'stop')
    s.sfx(t + 13.8, 'brake', 0.5)
    R(s, t + 13.6, -11.0, -1.0, 10.0, -0.3, 4.0)
    G.walk(t + 14.4, t + 17.0, (0.6, 8.4))
    H.hop(t + 14.4, t + 17.0, (-0.6, 8.6), height=0.5, hops=4)
    F(G, t + 14.4, 'innocent', 'open', 'up')
    S(s, t + 15.0, ['gappu', 'hopz'], 'full', move=0.6)
    A.gesture(t + 16.6, t + 17.6, 'thumbs_up')
    s.drop('big_bee', t + 16.8, t + 18.0, (-8.0, 10.6, 2.0), (2.0, 11.4, 0.0), scale=1.2, var=1)
    # ...but one little bee lands right on Gappu's head
    s.drop('big_bee', t + 18.2, t + 19.4, (-6.0, 8.4, 5.0), (0.6, 8.38, 1.85), scale=0.5, var=1)
    s.on_actor('big_bee', t + 19.4, t + 21.6, G, dh=1.85, dD=-0.02, scale=0.5, var=0)
    s.sfx(t + 18.2, 'buzz', 0.8)
    F(G, t + 19.4, 'flat', 'dizzy', 'up')
    G.look_at(t + 19.4, t + 21.6, (0.6, 8.0, 3.0))
    S(s, t + 19.4, ['gappu'], 'close', dy=0.2)
    s.drop('big_bee', t + 21.6, t + 22.6, (0.6, 8.38, 1.85), (10.0, 12.0, 6.0), scale=0.5, var=1)
    s.sfx(t + 21.6, 'buzz', 0.6)
    H.laugh(t + 21.8, t + 23.0)
    s.sfx(t + 21.8, 'giggle', 0.6)
    S(s, t + 21.8, ['hopz'], 'medium')
    # which way? Hopz has an idea: the TULIP catapult! Tiki pulls the stem down - Easy!
    s.music(t + 23.0, 'funky', lead='bassoon', drums='hiphop', bass='pizzbass', key=-1)
    G.walk(t + 22.4, t + 24.0, (-2.6, 9.2))
    A.walk(t + 22.4, t + 24.0, (-1.4, 9.4))
    H.hop(t + 22.4, t + 24.0, (-3.8, 9.0), height=0.4, hops=3)
    A.gesture(t + 24.0, t + 30.0, 'reach', at=(-1.4, 9.6, 1.2))
    A.mode(t + 24.0, t + 26.0, 'pull', side=1)
    s.sfx(t + 24.0, 'stretch', 0.9)
    s.sfx(t + 24.2, 'hup', 0.9)
    F(A, t + 24.0, 'flat', 'closed', 'angry')
    R(s, t + 24.0, -8.0, 2.0, 9.6, -0.3, 6.6)
    # Gappu climbs into the cup...
    cx, cD, ch = tulip_cup(tul, t + 26.0)
    G.walk(t + 26.0, t + 26.8, (cx - 0.3, 9.2))
    G.leap(t + 26.8, t + 27.4, (cx, cD - 0.1), height=0.6)
    G.rise(t + 26.8, t + 27.4, 0.0, ch - 0.6)
    F(G, t + 26.8, 'grin', 'wide', 'up')
    F(A, t + 27.0, 'smirk', 'happy', 'sly', 'sparkle', 1.0)
    s.sfx(t + 27.2, 'ding', 0.6)
    S(s, t + 26.8, ['gappu', 'tiki'], 'full')
    F(G, t + 28.6, 'o', 'wide', 'up', 'sweat', 1.0)
    S(s, t + 28.6, ['gappu'], 'close', dy=0.1)
    # ...Tiki lets go: TWANG! - Gappu FLIES over the flower forest
    s.music(t + 30.0, 'heroic', lead='kazoo', drums='taiko', bass='pizzbass', key=3)
    s.sfx(t + 30.0, 'twang', 1.0)
    s.sfx(t + 30.1, 'whoosh_up', 0.9)
    G.rise(t + 30.0, t + 31.4, ch - 0.6, 9.0)
    G.slide(t + 30.0, t + 31.4, (1.2, 9.8))
    G.rise(t + 31.4, t + 35.4, 9.0, 6.25)
    G.slide(t + 31.4, t + 35.4, (8.9, 10.38))
    F(G, t + 30.0, 'wow', 'wide', 'up')
    G.gesture(t + 30.0, t + 31.4, 'arms_up')
    R(s, t + 30.0, -8.0, 4.0, 10.0, -0.3, 11.0)
    # his ears = a PARACHUTE - he floats down... into a giant daisy
    ears(G, t + 31.4, t + 35.4)
    s.sfx(t + 31.4, 'flap', 0.7)
    F(G, t + 31.6, 'grin', 'happy', 'up', 'notes', 1.6)
    S(s, t + 31.6, ['gappu'], 'full', move=0.6)
    s.sfx(t + 35.4, 'squelch', 1.0)
    s.on_actor('nectar', t + 35.4, t + 43.0, G, dh=0.5, dD=-0.12, scale=1.6)
    F(G, t + 35.6, 'flat', 'wide', 'up', '!', 0.8)
    R(s, t + 35.0, 6.0, 12.0, 10.4, 3.0, 9.0)
    # sticky nectar! - he slides down the daisy stem like a fire pole
    G.slide(t + 37.4, t + 38.8, (9.6, 10.0))
    G.rise(t + 37.4, t + 38.8, 6.25, 0.0)
    s.sfx(t + 37.4, 'slide_down', 0.9)
    s.sfx(t + 38.8, 'thump', 0.7)
    R(s, t + 37.4, 6.0, 12.0, 10.2, -0.3, 7.0)
    F(G, t + 39.0, 'grin', 'happy', 'up')
    G.gesture(t + 39.0, t + 40.2, 'tummy')
    S(s, t + 39.0, ['gappu'], 'full')
    # his friends arrive: Hopz in big leaps, Tiki riding on Hopz's back
    H.leap(t + 39.0, t + 40.6, (5.0, 8.6), height=2.2)
    H.leap(t + 40.6, t + 42.0, (7.6, 8.8), height=1.4)
    ride_on(A, t + 39.0, t + 42.0, H, dx=0.0, dD=-0.08, h=0.95)
    A.sit(t + 39.0, t + 42.0)
    s.sfx(t + 40.6, 'boing', 0.6)
    s.sfx(t + 42.0, 'boing', 0.6)
    S(s, t + 39.4, ['hopz', 'tiki'], 'full', move=0.5)
    hop_off(A, t + 42.0, H, dx=0.0, dD=-0.08, h=0.95)
    A.leap(t + 42.0, t + 42.5, (6.4, 8.6), height=0.5)
    A.rise(t + 42.0, t + 42.5, A.world_pos(t + 41.99)[2], 0.0)
    G.laugh(t + 42.4, t + 43.8)
    S(s, t + 42.4, ['gappu', 'tiki', 'hopz'], 'medium')
    # from up there he saw it: the bush is behind the SHED - this way!
    s.music(t + 44.0, 'adventure', lead='harp', drums='hiphop', bass='pizzbass', key=-4)
    G.gesture(t + 44.0, t + 46.0, 'point', at='right')
    F(G, t + 44.0, 'grin', 'open', 'up', 'idea', 1.0)
    S(s, t + 44.0, ['gappu'], 'close', dy=0.1)
    G.walk(t + 47.0, t + 51.0, (18.0, 8.4), style='skip')
    A.walk(t + 47.2, t + 51.0, (18.0, 8.8), style='sprint')
    H.hop(t + 47.2, t + 51.0, (18.0, 8.6), height=0.5, hops=6)
    S(s, t + 47.0, ['gappu'], 'full', move=0.6)
    dip(s, TG)


# ============================================================================= G: the garden shed
def part_g(s, G, A, H, N):
    t = TG
    loc = s.location(t, name='shed', sky='sunset', ground='deck', seed=1907, far_trees=False, fireflies=False)
    loc.add('shed_wall', D=34.0, sunset=True)
    loc.add('toolbox', x=4.6, D=12.6, sunset=True)
    loc.add('giant_pot', x=-11.0, D=14.0)
    loc.add('cobweb', x=-2.6, D=9.6, w=3.0, d=1.1, bounce=[(t + 13.0, t + 13.8), (t + 15.4, t + 16.2), (t + 17.8, t + 19.6)])
    loc.add('rock', x=-8.0, D=11.0, scale=1.4)
    s.music(t, 'sneaky', lead='harp', drums='clock', key=1)
    s.sfx(t, 'creak', 0.6)
    for a, x, D in ((G, -15.0, 8.4), (A, -16.0, 8.8), (H, -17.0, 8.6)):
        place(a, t, x, D)
    G.tiptoe(t, t + 4.0, (-8.6, 8.4))
    A.tiptoe(t, t + 4.0, (-9.6, 8.8))
    H.tiptoe(t, t + 4.0, (-10.6, 8.6))
    R(s, t, -15.0, 10.0, 12.0, -0.4, 9.0)
    S(s, t + 2.0, ['gappu', 'tiki', 'hopz'], 'full', move=0.6)
    # it's dark and quiet... Hopz's headphones echo: boom... boom...
    s.sfx(t + 4.6, 'beat', 0.4)
    s.sfx(t + 4.6, 'echo_ooh', 0.4)
    F(G, t + 4.6, 'o', 'wide', 'up', '?', 1.0)
    S(s, t + 4.6, ['gappu', 'hopz'], 'medium')
    # mid-video SUBSCRIBE (calm walking moment)
    s.subscribe(t + 6.0, 'gappu')
    # the giant toolbox blocks the way - the door gap to the bush is on the other side
    G.walk(t + 6.6, t + 8.6, (-5.0, 8.4))
    A.walk(t + 6.6, t + 8.6, (-6.0, 8.8))
    H.walk(t + 6.6, t + 8.6, (-7.0, 8.6))
    R(s, t + 7.0, -8.0, 9.0, 12.6, -0.3, 7.0)
    G.look_at(t + 8.6, t + 10.4, (4.6, 12.6, 4.0))
    F(G, t + 8.6, 'frown', 'open', 'sad')
    G.gesture(t + 8.8, t + 10.0, 'scratch')
    # Hopz finds the old empty cobweb - a TRAMPOLINE! He shows how: boing - flip - perfect
    s.music(t + 10.4, 'party', lead='xylo', drums='hiphop', bass='pizzbass', key=4)
    H.hop(t + 10.4, t + 12.8, (-2.6, 9.6), height=0.6, hops=3)
    H.rise(t + 12.8, t + 13.0, 0.0, 0.55)
    H.jump(t + 13.0, height=2.0, dur=0.8)
    H.spin(t + 13.0, t + 13.8, 1)
    s.sfx(t + 13.0, 'boing', 0.9)
    S(s, t + 12.4, ['hopz'], 'full', dy=0.6)
    H.jump(t + 15.4, height=2.2, dur=0.8)
    H.spin(t + 15.4, t + 16.2, 1)
    s.sfx(t + 15.4, 'boing', 0.9)
    H.leap(t + 16.4, t + 17.2, (-4.4, 9.0), height=1.2)
    H.rise(t + 16.4, t + 17.2, 0.55, 0.0)
    F(H, t + 17.2, 'grin', 'happy', 'up', 'sparkle', 1.0)
    # Gappu's turn: the web sags ALL the way down... and LAUNCHES him super high
    G.walk(t + 15.0, t + 16.8, (-2.6, 9.55))
    G.rise(t + 16.8, t + 17.0, 0.0, 0.55)
    G.rise(t + 17.8, t + 18.6, 0.55, 0.12)
    s.sfx(t + 17.8, 'stretch', 1.0)
    F(G, t + 17.9, 'flat', 'wide', 'up', 'sweat', 1.0)
    R(s, t + 17.2, -6.0, 1.0, 9.6, -0.3, 4.0)
    s.sfx(t + 19.6, 'twang', 1.0)
    s.sfx(t + 19.7, 'whoosh_up', 0.9)
    G.rise(t + 19.6, t + 20.6, 0.12, 9.0)
    G.slide(t + 19.6, t + 21.6, (3.6, 12.5))
    G.rise(t + 20.6, t + 21.6, 9.0, 4.0)
    G.gesture(t + 19.6, t + 21.6, 'arms_up')
    F(G, t + 19.6, 'wow', 'wide', 'up')
    R(s, t + 19.6, -6.0, 10.0, 11.0, -0.3, 11.0)
    # ...and lands on top of the giant toolbox - BANG
    s.sfx(t + 21.6, 'clang', 1.0)
    s.shake(t + 21.6, 1.2, 0.3)
    G.fall(t + 21.6, 1.4)
    F(G, t + 21.6, 'wavy', 'dizzy', 'up', 'stars', 1.4)
    R(s, t + 21.6, 0.0, 8.0, 12.5, 3.0, 7.0)
    # Tiki and Hopz bounce up after him (Tiki: a perfect landing - Easy)
    A.walk(t + 19.0, t + 21.0, (-2.6, 9.7))
    A.rise(t + 21.0, t + 21.2, 0.0, 0.55)
    A.jump(t + 23.2, height=1.0, dur=0.4)
    A.rise(t + 23.4, t + 24.8, 0.55, 4.0)
    A.slide(t + 23.4, t + 24.8, (5.0, 12.5))
    s.sfx(t + 23.2, 'boing', 0.8)
    H.walk(t + 21.0, t + 23.0, (-2.4, 9.7))
    H.rise(t + 23.0, t + 23.2, 0.0, 0.55)
    H.rise(t + 24.6, t + 26.0, 0.55, 4.0)
    H.slide(t + 24.6, t + 26.0, (2.4, 12.5))
    s.sfx(t + 24.6, 'boing', 0.8)
    R(s, t + 23.0, -4.0, 9.0, 11.6, -0.3, 8.0)
    F(A, t + 25.0, 'smirk', 'happy', 'sly', 'sparkle', 1.0)
    G.rise(t + 23.0, t + 23.01, 4.0, 4.0)
    S(s, t + 26.2, ['gappu', 'tiki', 'hopz'], 'full')
    # down the other side: slide down the giant screwdriver handle
    s.music(t + 27.6, 'carnival', lead='xylo', drums='clock', bass='pizzbass', key=-2)
    for a, d0 in ((G, 0.0), (A, 0.8), (H, 1.6)):
        a.walk(t + 27.6 + d0, t + 28.4 + d0, (7.0, 12.5))
        a.slide(t + 28.4 + d0, t + 29.6 + d0, (9.6, 9.4))
        a.rise(t + 28.4 + d0, t + 29.6 + d0, 4.0, 0.0)
        a.gesture(t + 28.4 + d0, t + 29.6 + d0, 'arms_up')
        s.sfx(t + 28.4 + d0, 'slide_down', 0.7)
        F(a, t + 28.4 + d0, 'laugh', 'happy', 'up')
    R(s, t + 27.6, 2.0, 13.0, 11.0, -0.3, 7.0)
    # HONK HONK - Sheldon is already there (he took the shortcut)
    s.music(t + 31.0, 'bossa', lead='kazoo', drums='hiphop', key=2)
    place(N, t, 13.4, 8.6)
    N.face(t + 31.0, -0.8)
    s.sfx(t + 31.2, 'honk', 0.9)
    F(N, t + 31.2, 'grin', 'happy', 'up')
    N.gesture(t + 31.4, t + 32.8, 'wave', hand='R')
    S(s, t + 31.0, ['sheldon'], 'full')
    for a in (G, A, H):
        a.gesture(t + 32.8, t + 34.0, 'cheer')
        F(a, t + 32.8, 'grin', 'happy', 'up')
    s.sfx(t + 32.8, 'cheer', 0.6)
    S(s, t + 32.8, ['gappu', 'tiki', 'hopz', 'sheldon'], 'full')
    # all aboard: Gappu, Tiki AND Hopz on the shell (he is sweating) - TURBO out of the shed
    G.walk(t + 34.4, t + 35.6, (12.0, 8.4))
    A.walk(t + 34.4, t + 35.6, (12.8, 8.4))
    H.walk(t + 34.4, t + 35.6, (14.2, 8.4))
    N.face(t + 35.6, 0.8)
    for a, dx, dD, hh, tj in ((G, -0.55, -0.06, 1.1, t + 36.0), (A, 0.0, -0.09, 1.05, t + 36.4), (H, 0.5, -0.12, 1.0, t + 36.8)):
        a.jump(tj - 0.4, height=0.9, dur=0.4)
        ride_on(a, tj, TI, N, dx=dx, dD=dD, h=hh)
        a.sit(tj, TI)
        s.sfx(tj, 'thump', 0.5)
    N.squash(t + 36.8, 0.8, 0.4)
    F(N, t + 37.0, 'wavy', 'wide', 'up', 'sweat', 1.2)
    S(s, t + 36.0, ['sheldon'], 'full')
    s.music(t + 38.6, 'chase', lead='xylo', drums='chase', bass='drive', key=5, bpm=6)
    turbo(s, N, t + 39.0, t + 41.0, (30.0, 8.6))
    s.on_actor('dust', t + 39.0, t + 40.4, N, dh=0.2, dx=-1.0, scale=1.6)
    R(s, t + 38.6, 6.0, 20.0, 8.6, -0.3, 4.6)
    dip(s, TH)


# ============================================================================= H: sprinkler storm at sunset
def part_h(s, G, A, H, N):
    t = TH
    loc = tiny_world(s, t, 'sprinkler storm', sky='sunset', seed=1908, sunset=True, rows=((40, 28, False), (26, 16, True)))
    loc.add('giant_sprinkler', x=14.0, D=32.0, on=[(t, t + 40.0)])
    loc.add('rock', x=-6.0, D=11.6, scale=2.0)
    loc.add('dew_drop', x=10.0, D=12.0, r=0.6)
    s.music(t, 'chase', lead='harp', drums='taiko', bass='drive', key=-3)
    s.sfx(t, 'rain', 0.6)
    s.sfx(t + 4.0, 'rain', 0.6)
    place(N, t, -16.0, 8.6)
    N.face(t, 0.9)
    # TURBO slalom between the falling drops (they crash like meteors)
    turbo(s, N, t, t + 8.0, (-8.0, 8.2), (-2.0, 9.2), (4.0, 8.0), (9.0, 9.0))
    drops(s, t + 0.6, t + 8.0, (-12.0, 12.0), 9.8, 12.0, 1908, step=0.9)
    s.drop('big_drop', t + 2.2, t + 2.8, (-4.2, 8.8, 12.0), (-4.2, 8.8, 0.0), scale=1.8)
    s.prop('big_drop', t + 2.8, t + 3.2, -4.2, 8.8, 0.0, scale=1.8, var=1)
    s.sfx(t + 2.8, 'sploosh', 0.8)
    for a in (G, A, H):
        F(a, t, 'wow', 'wide', 'up')
    S(s, t, ['sheldon'], 'full', move=0.4)
    S(s, t + 4.0, ['gappu', 'tiki', 'hopz'], 'medium', move=0.4)
    # the turbo sputters out: putt... putt... stop. Everybody off - RUN!
    N.sp['turbo'] = N.sp.get('turbo', []) + [(t + 8.6, t + 8.8), (t + 9.2, t + 9.3)]
    s.sfx(t + 8.6, 'pop', 0.6)
    s.sfx(t + 9.2, 'pop', 0.5)
    F(N, t + 9.6, 'frown', 'closed', 'sad', 'sweat', 1.0)
    S(s, t + 8.6, ['sheldon'], 'medium')
    for a, dx, dD, hh in ((G, -0.55, -0.06, 1.1), (A, 0.0, -0.09, 1.05), (H, 0.5, -0.12, 1.0)):
        a.attach = [at for at in a.attach if not (at[2] is N and at[0] < t + 10.4 < at[1])] + \
            [(at[0], t + 10.4) + tuple(at[2:]) for at in a.attach if at[2] is N and at[0] < t + 10.4 < at[1]]
        a.modes = [m for m in a.modes if not (m[2] == 'sit' and m[0] < t + 10.4 < m[1])] + \
            [(m[0], t + 10.4) + tuple(m[2:]) for m in a.modes if m[2] == 'sit' and m[0] < t + 10.4 < m[1]]
        hop_off(a, t + 10.4, N, dx=dx, dD=dD, h=hh)
        x0, D0, _ = a.world_pos(t + 10.41)
        a.leap(t + 10.4, t + 11.0, (x0 + 0.6, 8.4 + (0.4 if a is A else 0.0)), height=0.6)
        a.rise(t + 10.4, t + 11.0, a.world_pos(t + 10.39)[2], 0.0)
    # Gappu's ears = an UMBRELLA over everybody
    s.music(t + 11.4, 'heroic', lead='bassoon', drums='taiko', bass='pizzbass', key=1)
    ears(G, t + 11.6, t + 22.0)
    s.sfx(t + 11.6, 'flap', 0.7)
    F(G, t + 11.8, 'grin', 'wide', 'up', 'idea', 1.0)
    S(s, t + 11.6, ['gappu'], 'close', dy=0.2)
    G.walk(t + 13.0, t + 20.0, (17.0, 8.4))
    A.walk(t + 13.0, t + 20.0, (16.2, 8.2))
    H.walk(t + 13.0, t + 20.0, (17.8, 8.6))
    N.walk(t + 13.0, t + 20.0, (16.0, 8.9))
    for a in (A, H, N):
        F(a, t + 13.0, 'grin', 'happy', 'up')
    drops(s, t + 13.2, t + 20.0, (-4.0, 20.0), 9.6, 12.0, 1918, step=1.0)
    S(s, t + 13.0, ['gappu', 'tiki', 'hopz'], 'full', move=0.6)
    # a drop splashes right on the ear-umbrella - it pours down the ears onto Hopz... he laughs
    s.drop('big_drop', t + 16.0, t + 16.5, (G.world_pos(t + 16.5)[0], 8.4, 12.0), (G.world_pos(t + 16.5)[0], 8.4, 2.0), scale=1.0)
    s.prop('splash', t + 16.5, t + 17.1, G.world_pos(t + 16.5)[0], 8.4, 2.0, scale=1.4)
    s.sfx(t + 16.5, 'splash', 0.9)
    G.squash(t + 16.5, 0.85, 0.3)
    F(H, t + 16.8, 'laugh', 'happy', 'up')
    S(s, t + 16.4, ['gappu', 'hopz'], 'medium', move=0.5)
    S(s, t + 18.4, ['tiki', 'sheldon'], 'medium', move=0.5)
    # they reach the clearing of the old berry bush
    s.music(t + 20.0, 'tension', lead='harp', drums='clock', key=-1)
    dip(s, TI)


# ============================================================================= I: the berry bush and Big Toad
def part_i(s, G, A, H, N, T):
    t = TI
    loc = tiny_world(s, t, 'berry bush', sky='sunset', seed=1910, sunset=True, rows=((40, 28, False), (28, 18, True)))
    bush = loc.add('berry_tree', x=1.0, D=13.6, sunset=True, gone=t + 68.6)
    loc.add('toad_home', x=-3.6, D=11.4, flood=(t + 27.0, t + 40.0), dry=t + 60.0)
    loc.add('runoff', x0=16.0, x1=-1.6, D=10.8, w=1.0, on=(t + 22.0, t + 200.0), cut=(t + 58.6, 6.4))
    loc.add('leaf_dam', x0=5.2, x1=7.8, D=10.8, built=(t + 48.0, t + 58.6))
    loc.add('giant_sprinkler', x=20.0, D=34.0, on=[(t, t + 90.0)])
    loc.add('rock', x=12.0, D=12.4, scale=1.6)
    s.music(t, 'tension', lead='harp', drums='clock', key=-1)
    for a, x, D in ((G, -2.0, 8.4), (A, -3.2, 8.8), (H, -4.4, 8.6), (N, -6.0, 8.9)):
        place(a, t, x - 8.0, D)
        a.walk(t, t + 3.0, (x, D))
    R(s, t, -11.0, 12.0, 13.0, -0.5, 9.0)
    # the RED grow-berry glows high up in the bush
    R(s, t + 3.0, -1.0, 5.0, 13.6, 1.8, 5.0)
    s.sfx(t + 3.2, 'sparkle', 1.0)
    G.look_at(t + 3.0, t + 6.0, (2.6, 13.6, 3.0))
    F(G, t + 3.4, 'grin', 'heart', 'up', 'heart', 1.2)
    S(s, t + 4.8, ['gappu'], 'close', dy=0.1)
    G.walk(t + 6.0, t + 7.0, (0.4, 8.6), style='sprint')
    # THUD! Big Toad jumps down out of the bush and blocks the way
    s.music(t + 7.0, 'funky', lead='bassoon', drums='taiko', bass='pizzbass', key=-4)
    place(T, t, 1.6, 10.0, 3.0)
    T.hide(t, t + 6.6)
    T.rise(t + 7.0, t + 7.6, 3.0, 0.0)
    s.sfx(t + 7.6, 'step_heavy', 1.0)
    s.sfx(t + 7.6, 'thump', 1.0)
    s.shake(t + 7.6, 1.4, 0.35)
    T.squash(t + 7.6, 0.75, 0.4)
    for a in (G, A, H, N):
        a.jump(t + 7.7, height=0.4, dur=0.4)
        F(a, t + 7.7, 'wow', 'wide', 'up', '!', 0.8)
    R(s, t + 6.8, -4.0, 6.0, 9.6, -0.3, 5.0)
    croak(s, T, t + 8.6, 1.0)
    T.gesture(t + 8.6, t + 10.6, 'stop')
    F(T, t + 8.6, 'frown', 'angry', 'angry', 'anger', 1.2)
    S(s, t + 8.6, ['toad'], 'medium')
    S(s, t + 10.6, ['gappu', 'toad'], 'medium')
    F(G, t + 10.6, 'o', 'wide', 'sad', 'sweat', 1.0)
    # Gappu tries to sneak around... THWIP - the tongue shoots at Tiki - Tiki lifts a PEBBLE shield: Easy!
    G.tiptoe(t + 11.6, t + 13.4, (-1.6, 9.0))
    A.walk(t + 11.6, t + 13.0, (-0.6, 8.6))
    F(G, t + 11.6, 'smirk', 'open', 'sly')
    S(s, t + 11.8, ['gappu', 'tiki'], 'full')
    s.prop('pebble', t, t + 13.6, -0.2, 8.4, 0.0, scale=1.2)
    easy(s, A, t + 13.6, 'pebble', dh=1.5, scale=1.2, dur=1.4)
    tongue(s, T, t + 14.6, t + 15.4, -2.4, 0.2)
    s.sfx(t + 15.0, 'squelch', 0.8)
    R(s, t + 14.4, -2.4, 3.4, 9.4, -0.2, 3.4)
    # the tongue sticks to the pebble and yanks it into the toad's mouth - he spits it out - PTOO
    s.drop('pebble', t + 15.0, t + 15.4, (-0.6, 8.6, 1.5), (1.4, 9.9, 1.8), scale=1.2)
    s.sfx(t + 15.6, 'gulp', 0.8)
    T.squash(t + 15.6, 1.15, 0.3)
    F(T, t + 15.6, 'o', 'wide', 'up', 'sweat', 1.0)
    s.drop('pebble', t + 16.4, t + 17.6, (1.6, 9.9, 1.8), (12.0, 12.0, 0.0), arc=2.0, scale=1.2, stay=40.0)
    s.sfx(t + 16.4, 'pop', 0.9)
    s.sfx(t + 17.6, 'bonk', 0.6)
    S(s, t + 15.6, ['toad'], 'close', dy=0.2)
    T.gesture(t + 16.6, t + 18.0, 'tummy')
    A.laugh(t + 16.8, t + 18.2)
    S(s, t + 17.6, ['tiki'], 'medium')
    # Hopz: the toad's angry croaks are a BEAT... he hops on every croak - the tongue misses him every time
    s.music(t + 18.4, 'party', lead='bassoon', drums='hiphop', bass='pizzbass', key=2)
    H.walk(t + 18.4, t + 19.4, (-0.4, 9.2))
    for k in range(3):
        tk = t + 19.6 + k * 1.6
        croak(s, T, tk, 0.6)
        H.jump(tk + 0.5, height=1.2, dur=0.6)
        tongue(s, T, tk + 0.6, tk + 1.1, -2.0, 0.6 - k * 0.1)
        s.sfx(tk + 0.5, 'boing', 0.6)
    F(H, t + 19.6, 'grin', 'happy', 'up', 'notes', 4.8)
    R(s, t + 19.4, -2.8, 3.6, 9.6, -0.3, 4.0)
    S(s, t + 22.6, ['toad'], 'close', dy=0.15)
    F(T, t + 23.2, 'wavy', 'dizzy', 'up', 'stars', 1.4)
    T.mode(t + 23.2, t + 24.6, 'tremble')
    # ...but look: the sprinkler water is running towards the bush - into the toad's little HOME
    s.music(t + 24.8, 'sad', lead='harp', drums='none', key=0)
    s.sfx(t + 24.8, 'rain', 0.4)
    R(s, t + 24.8, -6.0, 16.0, 11.0, -0.3, 4.0)
    G.walk(t + 25.0, t + 26.4, (1.6, 8.8))
    A.walk(t + 25.0, t + 26.4, (2.8, 8.5))
    H.walk(t + 25.0, t + 26.4, (3.8, 9.0))
    N.walk(t + 25.0, t + 26.4, (-7.4, 8.8))
    T.look_at(t + 26.4, t + 34.0, (-3.6, 11.4, 0.5))
    F(T, t + 27.0, 'wow', 'wide', 'sad', '!', 0.8)
    S(s, t + 27.0, ['toad'], 'close', dy=0.1)
    T.walk(t + 28.0, t + 30.0, (-2.0, 10.2))
    R(s, t + 29.0, -7.0, 1.0, 11.4, -0.3, 3.2)
    T.cry(t + 31.0, t + 35.0)
    s.sfx(t + 31.0, 'aww', 0.6)
    S(s, t + 31.0, ['toad'], 'medium')
    # Gappu understands: he wasn't mean - he was guarding his home. The berry... or help first?
    G.look_at(t + 34.0, t + 35.6, (2.6, 13.6, 3.0))
    S(s, t + 34.0, ['gappu'], 'close', dy=0.1)
    R(s, t + 35.0, -1.0, 5.0, 13.6, 1.8, 5.0)
    G.look_at(t + 36.0, t + 38.0, 'toad')
    F(G, t + 36.2, 'frown', 'open', 'sad')
    S(s, t + 36.0, ['gappu'], 'close', dy=0.1)
    F(G, t + 38.0, 'smile', 'happy', 'up', 'heart', 1.4)
    G.nod(t + 38.0, t + 39.0)
    s.sfx(t + 38.0, 'sparkle', 0.7)
    s.music(t + 39.4, 'heroic', lead='xylo', drums='march', bass='pizzbass', key=3)
    G.gesture(t + 39.4, t + 41.0, 'come_here')
    S(s, t + 39.4, ['gappu', 'tiki', 'hopz', 'sheldon'], 'full')
    # TEAMWORK: build a leaf dam across the water! (the toad helps too)
    for a, x, D in ((G, 4.8, 9.9), (A, 8.2, 10.0), (H, 6.4, 9.6), (N, 9.8, 10.4)):
        a.walk(t + 41.0, t + 43.4, (x, D))
    T.walk(t + 41.4, t + 44.0, (3.6, 10.2))
    S(s, t + 41.4, ['gappu', 'toad'], 'full', move=0.6)
    easy(s, A, t + 44.0, 'leaf_piece', dh=1.5, scale=1.4, dur=2.0)
    s.sfx(t + 46.0, 'rustle', 0.7)
    R(s, t + 44.0, 3.0, 10.4, 10.4, -0.3, 3.8)
    G.gesture(t + 46.0, t + 48.0, 'push')
    s.prop('pebble', t + 43.0, t + 46.0, 5.6, 9.6, 0.0, scale=1.3)
    s.roll('pebble', t + 46.0, t + 48.0, [(5.6, 9.6), (5.6, 10.6)], scale=1.3, radius=0.3, stay=60.0)
    s.sfx(t + 46.2, 'rumble', 0.5)
    H.hop(t + 48.0, t + 50.0, (6.4, 9.6), height=0.5, hops=4)
    H.hold(t + 48.0, t + 50.0, 'leaf_piece', 'R')
    s.sfx(t + 48.0, 'beat', 0.5)
    S(s, t + 48.0, ['hopz'], 'medium')
    turbo(s, N, t + 50.0, t + 51.0, (8.8, 10.4))
    s.on_actor('leaf_piece', t + 50.0, t + 51.4, N, dh=1.3, dD=-0.05, scale=1.4)
    S(s, t + 50.0, ['sheldon'], 'medium')
    tongue(s, T, t + 52.0, t + 53.4, 2.2, 0.3)
    s.sfx(t + 53.0, 'splat', 0.7)
    F(T, t + 53.4, 'grin', 'happy', 'up')
    S(s, t + 52.0, ['toad'], 'medium')
    R(s, t + 54.0, 2.0, 10.4, 10.4, -0.3, 3.6)
    for k in range(4):
        s.sfx(t + 54.2 + k * 1.0, 'thump', 0.5)
    # done! the water turns away... the toad's home drains
    s.music(t + 58.6, 'victory', lead='kazoo', drums='hiphop', bass='pizzbass', key=1)
    s.sfx(t + 58.6, 'tada', 0.9)
    for a in (G, A, H, N):
        a.gesture(t + 58.8, t + 60.4, 'cheer')
        F(a, t + 58.8, 'grin', 'happy', 'up')
    s.sfx(t + 58.8, 'cheer', 0.7)
    R(s, t + 58.6, -6.0, 11.0, 11.0, -0.3, 4.4)
    R(s, t + 60.6, -7.0, 1.0, 11.4, -0.3, 3.2)
    # the toad HUGS Gappu (big squishy hug) - friends now
    T.walk(t + 61.4, t + 63.0, (3.4, 9.6))
    T.gesture(t + 63.0, t + 65.0, 'hug')
    G.gesture(t + 63.0, t + 65.0, 'hug')
    s.sfx(t + 63.0, 'squelch', 0.6)
    F(T, t + 63.0, 'grin', 'happy', 'up', 'heart', 1.4)
    F(G, t + 63.4, 'grin', 'happy', 'up', 'heart', 1.2)
    S(s, t + 63.0, ['toad', 'gappu'], 'medium')
    # and with his tongue he picks the RED berry for Gappu
    T.walk(t + 65.4, t + 67.0, (1.6, 11.0))
    T.face(t + 67.0, 0.0)
    tongue(s, T, t + 67.6, t + 69.6, 1.2, -1.6)
    s.sfx(t + 68.6, 'pop', 0.9)
    R(s, t + 67.4, -1.0, 5.4, 12.4, -0.2, 5.2)
    s.drop('red_berry', t + 68.6, t + 69.6, (2.6, 13.4, 2.4), (2.2, 10.9, 0.0), scale=1.0)
    s.prop('red_berry', t + 69.6, t + 70.8, 2.2, 10.9, 0.0, scale=1.0)
    s.sfx(t + 69.6, 'thump', 0.6)
    T.gesture(t + 70.8, t + 72.6, 'offer')
    s.on_actor('red_berry', t + 70.8, t + 72.6, T, dh=0.9, dx=-0.9, dD=-0.2, scale=1.0)
    F(T, t + 70.8, 'grin', 'happy', 'up')
    S(s, t + 70.8, ['toad', 'gappu'], 'medium')
    # it's way too big to bite... Tiki lifts it to Gappu's mouth: EASY! (payoff)
    s.music(t + 72.6, 'funky', lead='kazoo', drums='clock', bass='pizzbass', key=5)
    A.walk(t + 71.0, t + 72.6, (2.2, 9.2))
    s.prop('red_berry', t + 72.6, t + 73.2, 2.3, 9.6, 0.0, scale=1.0)
    easy(s, A, t + 73.2, 'red_berry', dh=1.5, scale=1.0, dur=3.6, dx=-0.3)
    G.walk(t + 72.6, t + 73.6, (1.4, 9.1))
    S(s, t + 73.4, ['tiki', 'gappu'], 'medium')
    G.gesture(t + 75.0, t + 76.8, 'eat')
    for k in range(3):
        s.sfx(t + 75.2 + k * 0.5, 'chomp', 0.8)
    F(G, t + 75.2, 'chew', 'happy', 'up')
    s.sfx(t + 76.9, 'gulp', 1.0)
    S(s, t + 75.0, ['gappu'], 'close', dy=0.15)
    # ...hic! - he GROWS - bigger, bigger - everybody looks up, up, UP
    s.music(t + 77.6, 'dreamy', lead='harp', drums='taiko', key=2)
    swirl(s, G, t + 77.6, t + 81.6)
    s.sfx(t + 77.6, 'grow_up', 1.0)
    G.grow(t + 78.2, t + 81.6, K, 2.6)
    s.sfx(t + 79.6, 'grow_up', 0.8)
    for a in (A, H, N, T):
        a.look_at(t + 78.2, t + 84.0, (1.4, 9.1, 6.0))
        F(a, t + 78.4, 'wow', 'wide', 'up')
    R(s, t + 78.0, -4.0, 7.0, 10.0, -0.3, 8.0, move=2.6)
    s.fade(TK - 0.6, 1.0, 'dip')
    s.sfx(TK - 0.8, 'sparkle', 1.0)
    for a in (A, H, N, T):
        a.hide(TK, TK + 0.01)


# ============================================================================= K: the garden at sunset - big again
def part_k(s, G, A, H, N, T):
    t = TK
    garden(s, t, sky='sunset', seed=1911, on=[(t, t + 15.0)])
    s.music(t, 'victory', lead='xylo', drums='clock', bass='pizzbass', key=-2)
    # Gappu pops back to his full size next to the berry bush
    place(G, t, 8.6, 8.2)
    G.grow(t, t + 1.6, 0.14, 1.0)
    s.sfx(t, 'grow_up', 0.9)
    swirl(s, G, t, t + 1.6)
    R(s, t, 4.0, 13.0, 8.4, -0.3, 4.0)
    G.gesture(t + 1.8, t + 3.4, 'arms_up')
    G.jump(t + 2.0, height=0.4, dur=0.45)
    s.sfx(t + 2.4, 'step_heavy', 0.9)
    F(G, t + 1.8, 'laugh', 'happy', 'up', 'notes', 1.4)
    S(s, t + 1.8, ['gappu'], 'full')
    # his tiny friends wave from the foot of the bush (and the toad's door)
    for a, x, D in ((A, 9.8, 8.0), (H, 10.3, 8.1), (N, 9.3, 8.2), (T, 10.9, 8.3)):
        size(a, t, TINY)
        place(a, t, x, D)
        a.gesture(t + 3.6, t + 6.2, 'wave', hand='R')
        F(a, t + 3.6, 'grin', 'happy', 'up')
    R(s, t + 3.6, 8.9, 11.4, 8.1, -0.02, 0.5)
    s.sfx(t + 3.8, 'tiny_cheer', 0.7)
    G.gesture(t + 5.0, t + 6.6, 'wave', hand='R')
    F(G, t + 5.0, 'grin', 'happy', 'up', 'heart', 1.2)
    S(s, t + 5.0, ['gappu'], 'medium')
    # he switches the sprinkler OFF (so the toad's home stays dry)
    s.music(t + 6.8, 'bossa', lead='kazoo', drums='clock', bass='pizzbass', key=4)
    G.walk(t + 6.8, t + 10.6, (3.0, 7.6), (-4.4, 9.2))
    S(s, t + 7.0, ['gappu'], 'full', move=0.6)
    G.gesture(t + 11.0, t + 12.6, 'reach', at=(-5.2, 9.6, 0.2))
    s.sfx(t + 12.4, 'tick', 0.9)
    s.sfx(t + 12.6, 'pop', 0.5)
    R(s, t + 11.0, -7.4, -2.0, 9.4, -0.2, 3.0)
    s.music(t + 15.0, 'silly', lead='xylo', drums='clock', bass='pizzbass', key=0)
    # off to the show! one big step... right ABOVE the ant hill - FREEZE. He remembers.
    G.walk(t + 13.0, t + 15.6, (-1.8, 7.7))
    S(s, t + 13.0, ['gappu'], 'full', move=0.6)
    R(s, t + 15.8, -2.8, 0.2, 7.3, -0.05, 1.0)
    s.sfx(t + 15.8, 'drumroll', 0.6)
    s.sfx(t + 16.0, 'eek', 0.8)
    F(G, t + 16.6, 'wow', 'wide', 'up', '!', 0.8)
    G.mode(t + 16.6, t + 17.6, 'tremble')
    S(s, t + 16.6, ['gappu'], 'close', dy=0.1)
    # he TIPTOES carefully around the ant hill - the tiny ants cheer
    G.tiptoe(t + 17.8, t + 20.6, (-2.6, 8.4), (-0.4, 8.6))
    F(G, t + 17.8, 'smirk', 'open', 'up')
    R(s, t + 17.8, -4.4, 1.6, 8.0, -0.2, 3.2)
    s.sfx(t + 20.8, 'tiny_cheer', 0.8)
    F(G, t + 21.0, 'grin', 'happy', 'up', 'heart', 1.0)
    # Hopz turns his beat up... Gappu just CAN'T resist: one big hop - BOOM - every tiny friend bounces into the air
    s.music(t + 22.0, 'party', lead='kazoo', drums='hiphop', bass='drive', key=3)
    s.sfx(t + 22.0, 'beat', 0.8)
    G.look_at(t + 22.0, t + 22.6, 'hopz')
    F(G, t + 22.0, 'grin', 'happy', 'up', 'notes', 1.0)
    G.jump(t + 22.4, height=0.8, dur=0.55)
    s.sfx(t + 22.95, 'step_heavy', 1.0)
    s.sfx(t + 22.95, 'thump', 1.0)
    s.shake(t + 22.95, 2.0, 0.4)
    S(s, t + 22.2, ['gappu'], 'full')
    for a in (A, H, N, T):
        a.jump(t + 23.0, height=0.12, dur=0.6)
        F(a, t + 23.0, 'wow', 'wide', 'up')
    R(s, t + 23.0, 8.9, 11.4, 8.1, -0.02, 0.6)
    s.sfx(t + 23.2, 'eek', 0.8)
    s.sfx(t + 23.4, 'boing', 0.5)
    F(T, t + 23.6, 'wavy', 'dizzy', 'up', 'stars', 1.2)
    # oops! - he covers his mouth... and tiptoes off to the show (big laugh from everyone)
    G.gesture(t + 24.6, t + 26.0, 'cover_mouth')
    F(G, t + 24.6, 'innocent', 'wide', 'up', 'sweat', 1.0)
    S(s, t + 24.6, ['gappu'], 'close', dy=0.1)
    for a in (A, H, N, T):
        a.laugh(t + 26.0, t + 28.0)
    s.sfx(t + 26.0, 'giggle', 0.8)
    R(s, t + 26.0, 8.9, 11.4, 8.1, -0.02, 0.5)
    s.music(t + 28.0, 'heroic', lead='xylo', drums='march', bass='pizzbass', key=-3)
    G.tiptoe(t + 28.0, t + 31.6, (-12.0, 8.4))
    S(s, t + 28.0, ['gappu'], 'full', move=0.6)
    s.caption(t + 29.4, t + 31.8, 'The Garden Show...')
    for a in (A, H, N, T):
        a.hide(t + 31.6, TL)
    dip(s, TL)


# ============================================================================= L: the Garden Show at night
def part_l(s, G, A, H, N, T, O):
    t = TL
    loc = garden(s, t, sky='night', seed=1912, show=True)
    loc.add('stage', x=-6.0, D=11.6)
    loc.add('lights', points=[(-12.0, 11.0), (-6.0, 12.4), (0.0, 12.0), (5.0, 12.4), (9.0, 12.0)], glow=0.25)
    loc.add('board', x=-10.0, D=12.6, text='GARDEN SHOW', sub='TONIGHT')
    loc.add('plant_pot', x=-2.6, D=9.2)
    loc.add('plant_pot', x=4.8, D=9.4)
    s.music(t, 'carnival', lead='kazoo', drums='clock', bass='pizzbass', key=2)
    s.sfx(t, 'crickets', 0.4)
    place(G, t, -0.6, 8.4)
    G.face(t, 0.4)
    R(s, t, -12.0, 12.0, 11.0, -0.4, 6.0)
    s.crowd_react(t + 0.5, t + 3.0, 'clap')
    s.sfx(t + 0.6, 'cheer', 0.6)
    # Owl the judge walks along the flowers with his clipboard... stops at Gappu's sunflower
    place(O, t, -6.0, 9.9)
    O.hold(t, t + 12.0, 'clipboard', 'L')
    O.walk(t + 2.0, t + 6.0, (0.4, 9.7))
    O.gesture(t + 6.0, t + 7.4, 'scratch')
    F(O, t + 6.0, 'flat', 'open', 'flat')
    S(s, t + 2.4, ['owl'], 'full', move=0.6)
    s.sfx(t + 6.4, 'drumroll', 0.8)
    F(G, t + 6.6, 'o', 'wide', 'up', 'sweat', 1.2)
    S(s, t + 6.6, ['gappu'], 'close', dy=0.1)
    S(s, t + 8.2, ['owl'], 'medium')
    # WINNER! the owl points at the sunflower - the crowd cheers
    O.gesture(t + 9.6, t + 11.6, 'point', at=(1.6, 8.8, 3.0))
    F(O, t + 9.6, 'grin', 'happy', 'up')
    s.sfx(t + 9.6, 'cymbal', 0.8)
    s.sfx(t + 9.8, 'tada', 0.9)
    s.crowd_react(t + 9.8, t + 12.0, 'cheer')
    s.sfx(t + 9.8, 'cheer', 0.8)
    R(s, t + 9.6, -3.0, 5.0, 8.8, -0.2, 4.8)
    G.gesture(t + 10.4, t + 12.4, 'cheer')
    F(G, t + 10.4, 'laugh', 'happy', 'up')
    # the blue ribbon... the ANTS carry it across the ground to Gappu - in a long line
    s.music(t + 12.6, 'bossa', lead='harp', drums='clock', bass='pizzbass', key=-2)
    O.gesture(t + 12.6, t + 13.8, 'offer')
    s.drop('ribbon', t + 13.4, t + 14.0, (0.2, 9.0, 0.6), (0.6, 8.0, 0.02), scale=1.2, stay=0.0)
    s.drop('ribbon', t + 14.0, t + 18.0, (0.6, 8.0, 0.04), (-0.6, 7.6, 0.04), scale=1.2, stay=3.6)
    loc.add('ant_line', x0=0.9, x1=-0.9, D=7.7, n=6, speed=0.45, size=0.22)
    R(s, t + 13.6, -1.6, 1.6, 7.8, -0.02, 1.2)
    s.sfx(t + 14.0, 'march', 0.6)
    s.sfx(t + 16.0, 'march', 0.6)
    # Gappu lies down on his tummy to take it from them - gently
    G.walk(t + 14.4, t + 15.6, (-1.4, 8.4))
    G.mode(t + 16.2, t + 22.0, 'bellyslide', dir=1)
    s.sfx(t + 16.2, 'thump', 0.5)
    S(s, t + 16.4, ['gappu'], 'medium')
    # his tiny friends are there too (on the flower pot)
    for a, x in ((A, -3.0), (H, -2.6), (N, -2.25), (T, -2.85)):
        a.hide(t, t + 16.0)
        place(a, t, x, 9.2 if a is not T else 9.3, 0.72)
        F(a, t + 16.0, 'grin', 'happy', 'up')
        a.gesture(t + 18.4, t + 20.0, 'wave', hand='R')
    R(s, t + 18.4, -3.6, -1.8, 9.2, 0.6, 1.4)
    s.sfx(t + 18.6, 'tiny_cheer', 0.8)
    F(G, t + 19.0, 'grin', 'cry', 'up', 'heart', 1.6)
    S(s, t + 20.4, ['gappu'], 'close', dy=0.1)
    G.gesture(t + 20.6, t + 21.6, 'reach', at=(-0.6, 7.6, 0.1))
    s.on_actor('ribbon', t + 22.0, TEND, G, dh=1.45, dx=0.18, dD=-0.2, scale=1.4)
    s.sfx(t + 22.0, 'sparkle', 0.9)
    s.crowd_react(t + 21.0, t + 23.0, 'clap')
    s.sfx(t + 21.0, 'cheer', 0.7)
    # DANCE PARTY: Hopz is the DJ (headphones on the flower pot) - everybody dances, Gappu on TIPTOE
    s.music(t + 23.0, 'party', lead='kazoo', drums='hiphop', bass='drive', key=5, bpm=6)
    s.sfx(t + 23.0, 'beat', 0.6)
    G.dance(t + 23.4, t + 56.0, 'hop')
    O.dance(t + 23.4, t + 56.0, 'arms')
    for a, st in ((A, 'robot'), (H, 'hop'), (N, 'twist'), (T, 'bounce')):
        a.dance(t + 23.4, t + 56.0, st)
    R(s, t + 23.4, -12.0, 12.0, 11.0, -0.4, 6.0)
    S(s, t + 26.6, ['gappu'], 'full')
    R(s, t + 29.6, -3.6, -1.8, 9.2, 0.6, 1.4)
    S(s, t + 32.6, ['gappu', 'owl'], 'full')
    s.subscribe(t + 34.0, 'gappu')
    R(s, t + 36.0, -9.0, 4.0, 11.0, -0.3, 5.0)
    R(s, t + 40.0, -3.6, -1.8, 9.2, 0.6, 1.4)
    S(s, t + 43.0, ['gappu'], 'medium')
    R(s, t + 46.0, -12.0, 12.0, 11.0, -0.4, 6.0)
    S(s, t + 49.0, ['gappu'], 'full')
    R(s, t + 52.0, -3.6, -1.8, 9.2, 0.6, 1.4)
    # goodbye wave
    for a in (G, A, H, N, T, O):
        a.gesture(t + 56.4, TEND, 'wave', hand='R')
        F(a, t + 56.4, 'grin', 'happy', 'up')
    S(s, t + 56.4, ['gappu'], 'full')
    s.sfx(t + 57.0, 'tiny_cheer', 0.6)
    s.end_card(TEND, TEND + 6.0, 'The End', 'Big or small, everyone matters!')
    s.subscribe_full(TEND + 6.0, 'gappu')
    s.fade(END - 0.4, 0.4, 'out')


# ============================================================================= build
def build():
    s = Story('Gappu Shrinks!', duration=END, seed=1919, bpm=116)
    s.lighting = True
    s.tight_rects = True     # EP019: close rect shots of tiny characters
    G = s.add('gappu', x=-0.6, D=8.5)
    A = s.add('tiki', x=5.0, D=8.6)
    P = s.add('grandpa', x=6.6, D=8.2)
    N = s.add('sheldon', x=-8.0, D=8.6)
    H = s.add('hopz', x=-1.0, D=11.45)
    T = s.add('toad', x=1.6, D=10.0)
    O = s.add('owl', x=-6.0, D=9.4)
    boat = s.extra('human', -6.6, 10.0, react=False)
    boat.hide(0.0, 1e9)
    for a in (A, N, H, T):
        size(a, 0.0, 1.0)
    # who is where (hidden outside their scenes)
    A.hide(0.0, TC)
    P.hide(0.0, TC)
    N.hide(0.0, TC)
    N.hide(TE, TG)
    H.hide(0.0, TD)
    T.hide(0.0, TI)
    O.hide(0.0, TL)
    # the ants of Ant City (extras, a bit smaller than Tiki)
    ants = []
    for (x, D, c) in ((-4.6, 9.6, (186, 60, 40)), (-3.4, 10.0, (170, 70, 50)), (3.6, 9.8, (196, 80, 50)), (5.0, 10.2, (160, 56, 40)),
                      (-5.8, 10.4, (200, 90, 60))):
        a = s.extra('ant', x, D, style='watch', react=True, fur=c, belly=(236, 150, 110))
        a.grow(0.0, 0.001, 0.78, 0.78)
        a.hide(0.0, TC)
        a.hide(TD, 1e9)
        ants.append(a)
    # Garden Show crowd
    for (sp, x, D) in (('fox', -9.6, 10.4), ('deer', 8.4, 10.6), ('zebra', -12.4, 11.6), ('panda', 10.8, 10.2), ('hippo', 13.4, 11.8),
                       ('giraffe', -14.0, 12.6), ('goat', 6.4, 10.2)):
        g = s.extra(sp, x, D, style='clap', react=True)
        g.hide(0.0, TL)
        g.hide(TL + 23.0, 1e9)
        g2 = s.extra(sp, x, D, style='dance', react=True)
        g2.hide(0.0, TL + 23.0)
    part_a(s, G)
    part_flash(s, G, A)
    part_a2(s, G)
    part_b(s, G)
    part_c(s, G, A, P, N, ants)
    part_d(s, G, A, N, H)
    part_e(s, G, A, H, boat)
    part_f(s, G, A, H)
    part_g(s, G, A, H, N)
    part_h(s, G, A, H, N)
    part_i(s, G, A, H, N, T)
    part_k(s, G, A, H, N, T)
    part_l(s, G, A, H, N, T, O)
    s.thumbnail(TC + 5.8, 'HE SHRANK?!', 'Jungle Tales', rect=(-4.4, 2.6, 8.5, -0.9, 2.9),
                faces={'gappu': dict(mouth='wow', eyes='wide', brows='up'), 'tiki': dict(mouth='frown', eyes='angry', brows='angry')})
    return s
