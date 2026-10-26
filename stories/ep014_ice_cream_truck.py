"""EP014 - The Runaway Ice Cream Truck (~8:44)   CITY KIT 2 (harbour, metro, mall, car wash, pier)

Cast: Pingo the Penguin (red scarf, belly-slides everywhere), Bobo the big Polar Bear (blue earmuffs, his big belly gets
stuck everywhere - running gag; payoff: his belly stops the runaway truck), Pando the Panda (owns the ice cream truck,
eats ice cream whenever he is nervous - running gag).

HOOK (0:00-0:34): the chase is already on - the ice cream truck rolls down Hill Street with Pingo in the serving window
licking ice cream, Bobo runs behind sweating, Pando zooms past on a scooter, a cone lands on Bobo's nose, Pando crashes into
him, Bobo belly-slides... FLASH of the big moment (Bobo's belly in front of the truck at the end of the pier) ... "That
morning..."
HARBOUR: a fridge container on a ship from the North: Pingo + Bobo come out of the cold mist - the city is 45 degrees!
The container doors close. The ice cream truck jingle! Queue, Pingo on Bobo's head, Pingo's cone melts at once, Bobo
gulps a giant cone, Pando drives on - they follow the cold truck.
HOT STREET: fan shop (the fans blow tiny Pingo away - into the hydrant - the hydrant sprays - fun shower - a worker closes
it). The truck is parked: Pingo sneaks into the cold freezer window; Bobo leans his belly on the truck to rest... it starts
ROLLING down the hill with Pingo inside! Pando and Bobo chase; Pando borrows a scooter (pays with an ice cream).
HILL STREET: scooter bump, Pando lands in Bobo's arms, Pingo shows the belly slide, Bobo belly-slides down the hill with Pando
on his back, fruit cart oranges, they slide to a stop at the METRO station.
METRO: Pando beeps through the gate, Bobo's belly gets stuck - POP! The train, the doors close on Bobo's belly - squeeze in.
Inside: they see the truck through the window, the cool air - Bobo falls asleep standing (mid-video subscribe pop-up),
MALL stop.
MALL: the automatic doors open for Pando and close on Bobo (BONK). Inside, the truck rolls onto the ice rink - Pingo hops
out and skates like a champion; Bobo slips and spins; the truck rolls on, Pingo leaps back in; Bobo slides after it.
CAR WASH: the truck rolls through the car wash, Bobo + Pando follow - two foam monsters; a lady screams; Bobo shakes off.
PIER AT SUNSET: the truck rolls toward the end of the pier and the sea! The freezer is getting warm, Pingo's ice cream
melts (sad). Bobo belly-slides past the truck, stands at the railing - BOING! His belly stops the truck. Hugs. Pando starts
the engine - the freezer works again. FESTIVAL on the pier: hot people, ice cream for everyone, Pingo juggles cones...
Pando turns round: Bobo has eaten a whole pile (biggest laugh) - Pando faints - Pingo saved one giant cone for him - Bobo
tries to grab it, Pingo slides between his legs, the cone lands on Bobo's head like a hat.
NIGHT BEACH: fireworks, string lights, the Ferris wheel - dance party. Subscribe pop-up, The End, full-screen subscribe.
Moral: Teamwork saves the day - and share your ice cream!
"""
import math
import random
from engine import *

TA = 0.0            # hook: chase on Hill Street (+ flash of the pier)
TB = 34.0           # harbour (morning)
TC = 92.0           # hot shopping street
TD = 170.0          # hill street chase
TE = 226.0          # metro station
TE2 = 256.0         # inside the metro
TF = 282.0          # mall (outside doors + inside)
TG = 338.0          # car wash
TH = 378.0          # pier at sunset (the rescue)
TI = 433.0          # festival on the pier
TJ = 473.0          # night beach party
END = TJ + 39.4

RD = 11.3           # truck lane (road) depth on the street scenes
WIN_DX, WIN_DD, WIN_H = -1.1, 0.12, 1.0     # Pingo standing in the serving window

SKIN = [(244, 204, 170), (226, 180, 140), (196, 140, 100), (150, 100, 70), (250, 220, 196)]
SHIRT = [(220, 80, 70), (80, 150, 220), (250, 200, 60), (110, 190, 120), (200, 110, 200), (250, 140, 60), (90, 200, 200), (240, 240, 236)]
PANTS = [(60, 70, 110), (50, 50, 56), (140, 110, 80), (90, 110, 160), (110, 60, 60)]
HAIR = [(50, 34, 24), (30, 26, 24), (140, 90, 40), (220, 180, 90), (120, 120, 120)]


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


def dust(s, t0, t1, x0, x1, D, n=5, scale=1.8, var=0):
    for k in range(n):
        u = k / max(1, n - 1)
        tk = t0 + (t1 - t0) * u
        s.prop('dust', tk, tk + 0.6, x0 + (x1 - x0) * u, D - 0.1, 0.1, scale=scale, var=var + k)


def sweat(a, t0, t1, every=2.6):
    t = t0
    while t < t1:
        a.emote(t, min(t1, t + 1.2), 'sweat')
        t += every


def walkers(s, t0, t1, lanes, seed, every=3.2, scene_end=None, x_span=18.0):
    """background people walking left/right along the given depth lanes (hidden outside their walk)"""
    rng = random.Random(seed)
    end = scene_end or t1
    t = t0 + rng.uniform(0.0, 1.5)
    i = 0
    while t < t1 - 1.0:
        D = lanes[i % len(lanes)]
        dr = 1 if (i + seed) % 2 == 0 else -1
        x0, x1 = -x_span * dr, x_span * dr
        speed = rng.uniform(1.15, 1.6)
        dur = 2 * x_span / speed
        fem = rng.random() < 0.5
        sh = rng.choice(SHIRT)
        e = s.extra('human', x0, D, female=fem, react=False, fur=rng.choice(SKIN), shirt=sh, sleeve=sh,
                    legcol=rng.choice(PANTS), hair=rng.choice(HAIR), hairstyle=rng.choice([0, 0, 1, 2]),
                    skirt=rng.choice(SHIRT), H=rng.uniform(1.62, 1.85))
        e.hide(0.0, t)
        e.hide(min(t + dur, end), 1e9)
        e.walk(t, t + dur, (x1, D))
        r = rng.random()
        if r < 0.3:
            e.hold(t, t + dur, 'shopping_bag', 'R' if dr > 0 else 'L')
        elif r < 0.45:
            e.hold(t, t + dur, 'umbrella', 'R')      # sun umbrella - it's hot!
        elif r < 0.55:
            e.hold(t, t + dur, 'ice_cream', 'L')
        e.emote(t + 1.0, t + 2.2, 'sweat')
        t += every * rng.uniform(0.6, 1.3)
        i += 1


def person(s, x, D, t_on, t_off, seed, style='watch', **kw):
    rng = random.Random(seed)
    sh = rng.choice(SHIRT)
    d = dict(female=rng.random() < 0.5, react=True, fur=rng.choice(SKIN), shirt=sh, sleeve=sh, legcol=rng.choice(PANTS),
             hair=rng.choice(HAIR), hairstyle=rng.choice([0, 1, 2]), skirt=rng.choice(SHIRT), H=rng.uniform(1.62, 1.85))
    d.update(kw)
    e = s.extra('human', x, D, style=style, **d)
    e.hide(0.0, t_on)
    e.hide(t_off, 1e9)
    return e


class Truck:
    """the ice cream truck = an invisible carrier the truck drawing follows (Pingo can stand in its serving window)"""
    def __init__(self, s):
        self.s = s
        self.c = s.extra('human', -40.0, RD, react=False)
        self.c.hide(0.0, 1e9)

    def show(self, t0, t1, var=0):
        self.s.on_actor('icecream_truck', t0, t1, self.c, dh=0.0, dD=0.35, var=var)

    def at(self, t, x, D=RD):
        self.c.teleport(t, x, D)

    def roll(self, t0, t1, x, D=RD):
        self.c.slide(t0, t1, (x, D))

    def pos(self, t):
        return self.c.world_pos(t)


def in_window(s, P, TR, t0, t1):
    """Pingo stands in the frosty serving window (the counter is drawn in front of his tummy)"""
    P.carried_by(t0, t1, TR.c, dx=WIN_DX, dD=WIN_DD, h=WIN_H)
    P.no_shadow(t0, t1)
    s.on_actor('truck_counter', t0 + 0.2, t1, TR.c, dh=0.0, dD=-0.05)


def eat(a, t0, t1, item='ice_cream', hand='R'):
    a.hold(t0, t1, item, hand)
    a.gesture(t0 + 0.2, t1, 'eat')
    a.expr(t0 + 0.2, mouth='chew', eyes='happy')


# ============================================================================= locations
def hill_street(s, t0, sky='day', seed=1401):
    loc = s.location(t0, name='hill street ' + sky, sky=sky, ground='city', seed=seed, far_trees=False, fireflies=False)
    loc.add('skyline', D=44.0)
    loc.add('hill_houses', D=24.0, drop=0.16, sign=(9.0, 13.6))
    loc.add('sidewalk', D0=12.8, D1=15.6)
    loc.add('road', D0=9.6, D1=12.8)
    loc.add('sidewalk', D0=4.0, D1=9.6)
    for x in (-12.0, -2.0, 8.0):
        loc.add('lamp_post', x=x, D=13.4)
    loc.add('palm', x=-6.6, D=16.2)
    loc.add('palm', x=4.0, D=16.4, bend=1.0)
    loc.add('temp_sign', x=-9.4, D=13.0, temp='45°')
    loc.add('fruit_cart', x=3.0, D=13.8, spill=TD + 20.4)
    loc.add('bench', x=-3.6, D=13.8)
    return loc


def harbour(s, t0):
    loc = s.location(t0, name='harbour', sky='day', ground='city', seed=1402, far_trees=False, fireflies=False, mountains='green')
    loc.add('river', D0=14.0, D1=70.0, flow=0.7)
    loc.add('dock', D0=1.0, D1=14.0, bollards=[-13.0, -1.0, 11.0])
    loc.add('ship', x=-4.0, D=26.0, name='POLAR STAR')
    loc.add('container', x=-6.6, D=12.0, fridge=True, open_t=TB + 1.6, close_t=TB + 12.4)
    loc.add('container', x=9.6, D=12.6, stack=2, col=(200, 70, 70))
    loc.add('container', x=16.0, D=12.6, stack=1, col=(60, 140, 90))
    loc.add('crane', x=13.0, D=13.0, h=12)
    loc.add('gulls', x=0.0, D=18.0, n=6, h0=6.0, h1=9.0)
    loc.add('temp_sign', x=1.6, D=12.6, temp='45°')
    return loc


def hot_street(s, t0):
    loc = s.location(t0, name='hot shopping street', sky='day', ground='city', seed=1403, far_trees=False, fireflies=False)
    loc.add('skyline', D=44.0)
    for i, (x, w, h, aw, sign) in enumerate([(-16.0, 6.0, 11.0, (90, 180, 100), 'JUICE'), (-9.6, 6.4, 10.0, (60, 140, 220), 'FANS'),
                                             (-3.0, 6.2, 13.0, (240, 80, 80), 'SUPERMARKET'), (3.4, 6.0, 9.0, (250, 190, 40), 'HATS'),
                                             (9.8, 6.4, 12.0, (200, 110, 200), 'COOL DRINKS'), (16.4, 6.2, 10.0, (240, 140, 60), '')]):
        loc.add('building', x=x, D=17.6, w=w, h=h, c=i + 2, awning=aw, sign=sign)
    loc.add('sidewalk', D0=12.8, D1=16.4)
    loc.add('road', D0=9.6, D1=12.8)
    loc.add('sidewalk', D0=4.0, D1=9.6)
    loc.add('fans', x=-8.4, D=7.6, n=4, dir=1, on=[(TC + 4.0, TC + 12.4, 0.6), (TC + 12.4, TC + 16.4, 1.6)])
    loc.add('hydrant', x=-1.4, D=7.6, spray=[(TC + 17.6, TC + 33.0)])
    loc.add('temp_sign', x=-13.0, D=13.0, temp='46°')
    loc.add('palm', x=-4.8, D=13.6)
    loc.add('palm', x=13.2, D=13.8, bend=-1.0)
    for x in (-11.0, 1.0, 11.0):
        loc.add('lamp_post', x=x, D=13.2)
    return loc


def metro_station(s, t0):
    loc = s.location(t0, name='metro station', sky='day', ground='metro', seed=1404, far_trees=False, fireflies=False)
    loc.add('skyline', D=44.0)
    loc.add('metro_station', edge=11.0, pillars=[-10.0, -1.6, 7.6], sign='HILL STREET', sign_x=1.6)
    loc.add('metro', D=12.8, runs=[(TE + 11.0, TE + 14.0, TE + 26.6, TE + 30.4, 1)])
    loc.add('turnstile', x=-5.0, D=7.0, n=3, opens=[(TE + 3.0, TE + 4.4, 0), (TE + 5.0, TE + 10.0, 1)])
    loc.add('plant_pot', x=4.6, D=7.2)
    return loc


def metro_inside(s, t0):
    loc = s.location(t0, name='inside the metro', sky='day', ground='metro', seed=1405, far_trees=False, fireflies=False)
    loc.add('metro_inside', D=11.0, speed=9.0, poles=[-3.6, 3.6], pole_D=8.2,
            truck=[(t0 + 3.0, t0 + 13.0, -14.0, 14.0)])
    return loc


def mall_doors(s, t0):
    loc = s.location(t0, name='mall front', sky='day', ground='city', seed=1406, far_trees=False, fireflies=False)
    loc.add('skyline', D=44.0)
    loc.add('mall_front', x=0.0, D=15.0, w=22.0, opens=[(t0 + 4.4, t0 + 6.0), (t0 + 9.6, t0 + 12.0)])
    loc.add('sidewalk', D0=4.0, D1=15.0)
    loc.add('plant_pot', x=-4.0, D=13.4)
    loc.add('plant_pot', x=4.0, D=13.4)
    return loc


def mall_inside(s, t0):
    loc = s.location(t0, name='mall inside', sky='day', ground='mall', seed=1407, far_trees=False, fireflies=False)
    loc.add('mall_wall', D=16.0)
    loc.add('ice_rink', x=2.0, D=10.8, r=6.6, rd=2.0)
    loc.add('escalator', x=-15.0, D=13.6, L=6.0, move=1)
    loc.add('plant_pot', x=-6.4, D=12.8)
    loc.add('plant_pot', x=11.0, D=12.8)
    loc.add('bench', x=-10.0, D=12.8)
    return loc


def carwash_street(s, t0):
    loc = s.location(t0, name='car wash street', sky='sunset', ground='city', seed=1408, far_trees=False, fireflies=False)
    loc.add('skyline', D=44.0)
    loc.add('building', x=-12.0, D=17.6, w=6.4, h=10.0, c=1, awning=(90, 180, 220), sign='GARAGE')
    loc.add('building', x=12.0, D=17.6, w=6.4, h=12.0, c=4, awning=(240, 140, 60), sign='SNACKS')
    loc.add('road', D0=9.6, D1=13.4)
    loc.add('sidewalk', D0=4.0, D1=9.6)
    loc.add('carwash', x0=-2.4, x1=4.4, D=11.2, foam=[(t0 + 2.0, t0 + 30.0)])
    loc.add('palm', x=-6.6, D=14.6)
    loc.add('palm', x=8.0, D=14.8, bend=-1.0)
    loc.add('lamp_post', x=-8.6, D=8.4)
    return loc


PIER_END = 8.0


def pier(s, t0, sky='sunset', festival=False, seed=1409):
    loc = s.location(t0, name='pier ' + sky, sky=sky, ground='deck', seed=seed, far_trees=False, fireflies=False)
    loc.add('river', D0=1.0, D1=80.0, flow=0.7)
    loc.add('pier', x0=-60.0, x1=PIER_END, D0=1.0, D1=15.4)
    loc.add('ferris_wheel', x=-8.0, D=24.0, r=6.4, night=(sky == 'night'))
    loc.add('gulls', x=8.0, D=20.0, n=5, h0=5.0, h1=8.0)
    loc.add('lighthouse', x=24.0, D=40.0)
    if festival:
        loc.add('stall', x=-11.0, D=13.6, col=(230, 70, 80), sign='POPCORN')
        loc.add('stall', x=-5.4, D=14.0, col=(70, 140, 220), sign='JUICE')
        loc.add('bunting', points=[(-14.0, 14.6), (-8.0, 14.8), (-2.0, 14.8), (3.0, 14.6)])
        loc.add('board', x=-1.6, D=14.4, text='SUMMER FEST')
    else:
        loc.add('stall', x=-12.0, D=13.6, col=(230, 70, 80), sign='POPCORN')
    return loc


def night_beach(s, t0):
    loc = s.location(t0, name='night beach', sky='night', ground='sand', seed=1410, far_trees=False, fireflies=False)
    loc.add('river', D0=15.6, D1=80.0, flow=0.6)
    loc.add('ferris_wheel', x=-12.0, D=30.0, r=6.4, night=True)
    loc.add('lights', points=[(-10.0, 12.6), (-3.4, 13.0), (3.4, 13.0), (10.0, 12.6)], glow=0.2)
    loc.add('palm', x=-11.4, D=11.6)
    loc.add('palm', x=11.6, D=11.8, bend=-1.0)
    loc.add('fireworks', D=46.0, bursts=[(TJ + 2.0 + k * 1.7, (-9.0, 4.0, -2.0, 9.0, 0.0, -6.0)[k % 6], (11.0, 13.0, 12.0, 14.0, 10.5, 12.5)[k % 6], k)
                                         for k in range(22)])
    return loc


# ============================================================================= A: HOOK - the chase is already on
def part_a(s, P, B, A, TR):
    t = TA
    s.music(t, 'chase')
    s.title_card(t + 0.4, t + 4.2, 'Jungle Tales', 'The Runaway Ice Cream Truck')
    # the truck rolls down the hill (left -> right) with Pingo in the window
    TR.at(t, -9.0)
    TR.show(t, t + 15.2, 0)
    TR.roll(t, t + 15.0, 14.0)
    in_window(s, P, TR, t, t + 15.2)
    eat(P, t + 0.2, t + 5.6, 'ice_cream', 'R')
    s.sfx(t + 0.2, 'jingle', 0.5)
    S(s, t, ['penguin'], 'full')
    # Bobo runs behind, sweating, tongue out
    B.teleport(t, -14.0, 9.4)
    B.run(t + 0.4, t + 8.0, (-1.0, 9.4))
    F(B, t + 0.4, 'tongue', 'wide', 'up')
    sweat(B, t + 0.6, t + 8.0, 1.8)
    S(s, t + 2.2, ['polarbear'], 'medium')
    # Pando zooms past him on a scooter
    A.teleport(t, -16.0, 8.4)
    A.slide(t + 2.6, t + 7.4, (-1.6, 8.4))
    A.no_shadow(0.0, 0.0)
    s.on_actor('scooter', t + 2.6, t + 8.6, A, dh=0.0, dD=-0.04, scale=1.5)
    A.rise(t + 2.6, t + 2.7, 0.0, 0.18)
    F(A, t + 2.8, 'grin', 'happy', 'up')
    s.sfx(t + 3.6, 'whoosh', 0.7)
    dust(s, t + 3.0, t + 7.2, -14.0, -2.0, 8.3, 6)
    S(s, t + 4.4, ['panda', 'polarbear'], 'full')
    B.spin(t + 4.6, t + 5.6, 1)
    F(B, t + 4.6, 'o', 'dizzy', None, 'stars', 1.2)
    # Pingo throws a cone back - it lands on Bobo's nose - he stops to lick it
    s.drop('ice_cream', t + 5.6, t + 6.6, (TR.pos(t + 5.6)[0] - 1.0, RD, 2.2), (-1.0 + 0.32, 9.3, 1.95), arc=1.4, scale=2.2)
    s.sfx(t + 5.6, 'whoosh_up', 0.5)
    S(s, t + 6.2, ['polarbear'], 'close')
    s.on_actor('ice_cream', t + 6.6, t + 10.2, B, dh=1.86, dx=0.3, scale=2.2)
    s.sfx(t + 6.6, 'pop', 0.8)
    F(B, t + 6.7, 'tongue', 'happy', 'up', 'heart', 1.4)
    B.gesture(t + 6.8, t + 8.4, 'eat')
    s.sfx(t + 7.2, 'slurp', 0.7)
    # ...Pando turns round on the scooter and crashes into him
    A.slide(t + 7.4, t + 8.4, (-1.9, 8.9))
    s.sfx(t + 8.4, 'bonk', 1.0)
    s.shake(t + 8.4, 6, 0.3)
    A.fall(t + 8.4, 1.3)
    B.fall(t + 8.5, 1.4)
    A.rise(t + 8.4, t + 8.6, 0.18, 0.0)
    s.prop('scooter', t + 8.6, t + 34.0, -3.6, 8.2, var=10, scale=1.5)
    S(s, t + 8.4, ['panda', 'polarbear'], 'full')
    F(A, t + 8.6, 'wavy', 'dizzy', None, 'stars', 1.6)
    F(B, t + 8.7, 'o', 'dizzy', None, 'stars', 1.6)
    # Pingo looks back from the window: shrug
    S(s, t + 10.2, ['penguin'], 'medium')
    P.gesture(t + 10.4, t + 11.8, 'shrug')
    F(P, t + 10.4, 'smirk', 'happy')
    # Bobo gets up... and BELLY-SLIDES down the street like a penguin - over-takes everyone
    S(s, t + 12.0, ['polarbear'], 'medium')
    F(B, t + 12.0, 'grin', None, 'angry', 'idea', 1.0)
    B.jump(t + 12.6, 0.5, 0.5)
    B.mode(t + 13.0, t + 15.0, 'bellyslide', dir=1)
    B.slide(t + 13.0, t + 15.0, (9.0, 9.4))
    s.sfx(t + 13.0, 'whoosh', 0.9)
    dust(s, t + 13.0, t + 15.0, -1.0, 9.0, 9.3, 5)
    F(B, t + 13.0, 'laugh', 'happy', 'up')
    S(s, t + 13.6, ['polarbear'], 'full')
    # FLASH: the biggest moment of the video - the belly in front of the truck at the end of the pier
    t2 = t + 15.2
    A.hide(t2, t + 18.2)
    s.sfx(t2, 'magic', 0.5)
    S(s, t2, ['polarbear', 'penguin'], 'full')
    B.teleport(t2, PIER_END - 1.0, 11.0)
    B.face(t2, -0.6)
    B.gesture(t2, t2 + 3.0, 'stop')
    F(B, t2, 'grin', 'wide', 'angry')
    TR.at(t2, -1.2, 11.0)
    TR.show(t2, t2 + 3.0, 0)
    TR.roll(t2, t2 + 1.0, 3.6, 11.0)
    in_window(s, P, TR, t2, t2 + 3.0)
    F(P, t2, 'wow', 'wide', 'up')
    B.squash(t2 + 1.0, 0.7, 0.4)
    s.sfx(t2 + 1.0, 'boing', 1.2)
    s.shake(t2 + 1.0, 8, 0.4)
    s.caption(t2 + 0.3, t2 + 2.6, 'Can a belly stop a truck?!')
    S(s, t2 + 1.6, ['polarbear'], 'close')
    # back to the chase
    t3 = t + 18.2
    A.teleport(t3, -6.0, 8.6)
    B.teleport(t3, -8.0, 9.4)
    B.face(t3, 0.0)
    TR.at(t3, -2.0)
    TR.show(t3, t + 34.0, 0)
    TR.roll(t3, t + 30.0, 22.0)
    in_window(s, P, TR, t3, t + 34.0)
    F(P, t3, 'wow', 'wide', 'up', '!', 1.2)
    P.gesture(t3 + 0.4, t3 + 3.0, 'wave_both')
    S(s, t3, ['penguin'], 'medium')
    A.run(t3 + 0.2, t3 + 7.0, (6.0, 8.6))
    B.run(t3 + 0.4, t3 + 7.4, (4.0, 9.4))
    sweat(A, t3 + 0.4, t3 + 7.0, 2.0)
    sweat(B, t3 + 0.6, t3 + 7.4, 2.0)
    S(s, t3 + 2.2, ['panda', 'polarbear'], 'full')
    # people jump out of the way
    for k, (x, D) in enumerate([(5.6, 7.6), (8.0, 8.0)]):
        e = person(s, x, D, t3 + 3.0, t3 + 7.6, 900 + k)
        e.jump(t3 + 4.8 + k * 0.4, 0.6, 0.6)
        e.emote(t3 + 4.8, t3 + 6.0, '!')
    s.sfx(t3 + 4.8, 'crowd_scream', 0.4)
    S(s, t3 + 4.6, ['panda'], 'medium')
    F(A, t3 + 4.6, 'o', 'wide', 'up')
    S(s, t3 + 6.6, ['penguin'], 'close')
    F(P, t3 + 6.6, 'cry', 'wide', 'up', 'sweat', 1.4)
    # both run out of breath... look at the camera... "That morning..."
    A.walk(t3 + 7.0, t3 + 9.0, (7.4, 8.6))
    B.walk(t3 + 7.4, t3 + 9.4, (5.6, 9.4))
    S(s, t3 + 8.8, ['panda', 'polarbear'], 'medium')
    F(A, t3 + 9.0, 'tongue', 'sleepy', 'sad')
    F(B, t3 + 9.0, 'tongue', 'sleepy', 'sad')
    A.face(t3 + 10.6, 0.0)
    B.face(t3 + 10.6, 0.0)
    A.gesture(t3 + 11.0, t3 + 13.0, 'shrug')
    B.gesture(t3 + 11.0, t3 + 13.0, 'facepalm')
    s.music(t + 30.0, 'none')
    s.sfx(t + 30.2, 'slide_down', 0.6)
    s.caption(t + 31.0, t + 34.0, 'That morning...')
    dip(s, t + 33.8)


# ============================================================================= B: HARBOUR
def part_b(s, P, B, A, TR):
    t = TB
    s.music(t, 'funky')
    s.shot_rect(t, -12.0, 4.0, 11.0, -0.3, 6.4)
    s.sfx(t + 0.2, 'train_horn', 0.6)      # ship horn
    # the fridge container doors open - cold mist - Pingo belly-slides out, Bobo stretches
    P.teleport(t, -3.8, 11.0)
    B.teleport(t, -4.4, 11.6)
    P.hide(t, t + 2.2)
    B.hide(t, t + 3.2)
    s.sfx(t + 1.6, 'creak', 0.8)
    P.mode(t + 2.2, t + 4.0, 'bellyslide', dir=1)
    P.slide(t + 2.2, t + 4.0, (-0.6, 9.6))
    s.sfx(t + 2.4, 'whoosh', 0.8)
    F(P, t + 2.2, 'laugh', 'happy', 'up')
    B.walk(t + 3.2, t + 4.6, (-2.6, 10.4))
    B.gesture(t + 4.6, t + 6.4, 'arms_up')
    F(B, t + 4.6, 'o', 'closed', None)
    s.sfx(t + 4.8, 'snore', 0.4)
    S(s, t + 3.0, ['penguin', 'polarbear'], 'full')
    # ...and the heat hits them: 45 degrees!
    S(s, t + 6.4, ['polarbear', 'penguin'], 'medium')
    F(B, t + 6.6, 'o', 'wide', 'up', '!', 1.0)
    F(P, t + 6.6, 'wow', 'wide', 'up', '!', 1.0)
    s.sfx(t + 6.6, 'ding', 0.5)
    s.shot_rect(t + 8.0, -0.6, 3.8, 12.6, 1.8, 4.0)        # the street thermometer: 45 degrees
    s.sfx(t + 8.0, 'tick', 0.8)
    S(s, t + 9.6, ['polarbear', 'penguin'], 'medium')
    for a in (P, B):
        F(a, t + 9.6, 'tongue', 'dizzy', 'sad')
        sweat(a, t + 9.6, t + 24.0, 2.2)
    B.gesture(t + 9.8, t + 12.0, 'wave_both')      # fanning himself
    P.shiver(t + 9.8, t + 11.4)
    # Pingo runs back to the cold container... a worker closes the doors in his face
    W = person(s, -1.6, 12.4, t, t + 30.0, 911, style='watch', hairstyle=1, capc=(250, 200, 40), shirt=(240, 140, 40), sleeve=(240, 140, 40))
    P.run(t + 11.0, t + 12.4, (-2.4, 11.6))
    W.gesture(t + 11.8, t + 12.8, 'push')
    s.sfx(t + 12.6, 'bonk', 1.0)
    s.shake(t + 12.6, 4, 0.3)
    S(s, t + 11.4, ['penguin'], 'medium')
    P.squash(t + 12.6, 0.7, 0.3)
    P.walk(t + 12.6, t + 13.4, (-2.0, 11.0))
    F(P, t + 12.8, 'cry', 'dizzy', 'sad', 'stars', 1.4)
    W.walk(t + 13.4, t + 18.0, (-16.0, 12.4))
    # Bobo tries to cool down on a bollard in the shade... sits down - the bollard is HOT! jumps up
    B.walk(t + 12.4, t + 14.2, (-1.0, 12.8))
    B.sit(t + 14.2, t + 15.0)
    S(s, t + 14.0, ['polarbear'], 'medium')
    s.sfx(t + 15.0, 'boing', 0.9)
    B.jump(t + 15.0, 0.9, 0.7)
    F(B, t + 15.0, 'wow', 'wide', 'up', 'anger', 1.0)
    # JINGLE! The ice cream truck arrives
    s.sfx(t + 17.6, 'jingle', 0.6)
    s.music(t + 17.6, 'happy')
    for a in (P, B):
        F(a, t + 17.8, 'wow', 'wide', 'up', '!', 1.2)
        a.look_at(t + 17.8, t + 22.0, (8.0, 10.6, 1.4))
    S(s, t + 17.8, ['penguin', 'polarbear'], 'medium')
    TR.at(t, 22.0, 10.6)
    TR.show(t + 17.0, t + 44.0, 1)
    TR.roll(t + 17.6, t + 21.6, 6.0, 10.6)
    s.shot_rect(t + 19.4, 0.0, 12.0, 10.6, -0.3, 4.6)
    s.sfx(t + 21.4, 'brake', 0.6)
    # Pando hops out of the cab and opens the window (now the cab is empty)
    TR.show(t + 22.0, t + 44.0, 0)
    A.teleport(t, 8.0, 10.0)
    A.hide(t, t + 22.0)
    A.rise(t + 22.0, t + 22.5, 0.6, 0.0)
    A.walk(t + 22.5, t + 23.6, (5.4, 9.8))
    F(A, t + 22.6, 'grin', 'happy', 'up')
    A.gesture(t + 23.6, t + 25.0, 'wave')
    S(s, t + 22.0, ['panda'], 'medium')
    # a queue of hot people forms in front of Pando - Pingo + Bobo are last, Pingo can't see
    Q = []
    for k in range(3):
        e = person(s, 3.6 - k * 1.1, 9.4, t + 21.0, t + 46.0, 920 + k, style='watch')
        Q.append(e)
        e.teleport(t + 21.0, -10.0 - k * 2.0, 9.4)
        e.walk(t + 21.4, t + 24.0, (3.6 - k * 1.1, 9.4))
    P.run(t + 23.0, t + 24.8, (-0.4, 9.4))
    B.run(t + 23.0, t + 24.8, (0.4, 9.8))
    S(s, t + 24.4, ['penguin', 'polarbear'], 'full')
    P.hop(t + 25.0, t + 26.0, (-0.4, 9.4), height=0.5, hops=2)
    F(P, t + 25.0, 'frown', 'wide', 'sad')
    # Pingo climbs onto Bobo's head to see
    P.leap(t + 26.4, t + 27.2, (0.4, 9.7), height=1.0)
    P.carried_by(t + 27.2, t + 32.0, B, dx=0.0, dD=-0.05, h=1.92)
    s.sfx(t + 27.2, 'boing', 0.6)
    F(B, t + 27.2, 'frown', 'wide', 'up')
    F(P, t + 27.4, 'grin', 'happy', 'up', 'heart', 1.4)
    S(s, t + 27.2, ['penguin', 'polarbear'], 'medium')
    # the people get their cones and leave; Pingo jumps down
    for k, e in enumerate(Q):
        e.hold(t + 27.0 + k * 0.6, t + 46.0, 'ice_cream', 'R')
        e.walk(t + 28.0 + k * 0.6, t + 32.0 + k * 0.6, (16.0, 8.4 + k * 0.4))
    A.gesture(t + 27.0, t + 29.0, 'offer')
    hop_off(P, t + 32.0, (0.4, 9.7, 1.92), (2.6, 9.3))
    B.walk(t + 32.2, t + 33.6, (3.6, 9.6))
    # Pingo gets a cone... it MELTS at once in the heat
    A.hold(t + 33.0, t + 34.2, 'ice_cream', 'R')
    A.gesture(t + 33.0, t + 34.2, 'offer')
    P.hold(t + 34.2, t + 36.2, 'ice_cream', 'R')
    F(P, t + 34.3, 'grin', 'happy', 'up', 'heart', 1.0)
    S(s, t + 34.0, ['penguin', 'panda'], 'medium')
    S(s, t + 35.4, ['penguin'], 'close')
    s.sfx(t + 36.0, 'slide_down', 0.7)
    s.prop('melt', t + 36.2, t + 50.0, 2.9, 9.2, scale=1.4)
    F(P, t + 36.3, 'cry', 'sad', 'sad')
    P.cry(t + 36.6, t + 38.6)
    # Bobo gets a GIANT cone... and gulps it in ONE bite
    A.hold(t + 38.0, t + 39.2, 'big_cone', 'R')
    A.gesture(t + 38.0, t + 39.2, 'offer')
    B.hold(t + 39.2, t + 40.6, 'big_cone', 'R')
    F(B, t + 39.3, 'grin', 'wide', 'up')
    S(s, t + 38.4, ['polarbear', 'panda'], 'medium')
    S(s, t + 40.0, ['polarbear'], 'close')
    B.gesture(t + 40.0, t + 40.6, 'eat')
    s.sfx(t + 40.6, 'gulp', 1.2)
    B.squash(t + 40.6, 1.15, 0.4)
    F(B, t + 40.8, 'smile', 'happy', None, 'heart', 1.4)
    S(s, t + 41.4, ['panda'], 'close')
    F(A, t + 41.4, 'wow', 'wide', 'up', '!', 1.0)
    # Pando laughs, waves bye, drives on into the city
    A.laugh(t + 42.4, t + 44.0)
    A.walk(t + 44.0, t + 45.0, (8.0, 10.0))
    A.hide(t + 45.0, TC + 24.0)
    TR.show(t + 44.0, t + 54.0, 1)
    s.sfx(t + 45.2, 'horn', 0.6)
    TR.roll(t + 45.6, t + 51.0, 26.0, 10.6)
    S(s, t + 45.0, ['penguin', 'polarbear'], 'full')
    P.gesture(t + 45.2, t + 46.6, 'wave')
    # Pingo + Bobo: the truck is COLD inside... idea! follow it!
    S(s, t + 47.6, ['penguin', 'polarbear'], 'medium')
    F(P, t + 47.8, 'grin', 'wide', 'up', 'idea', 1.4)
    F(B, t + 48.4, 'grin', 'wide', 'up', 'idea', 1.4)
    P.gesture(t + 49.0, t + 50.4, 'point')
    P.run(t + 50.6, t + 54.0, (12.0, 9.4))
    B.run(t + 50.8, t + 54.2, (11.0, 10.0))
    s.sfx(t + 50.6, 'whoosh', 0.6)
    S(s, t + 51.0, ['penguin', 'polarbear'], 'full')
    dip(s, TC - 0.2)


# ============================================================================= C: HOT STREET
def part_c(s, P, B, A, TR):
    t = TC
    s.music(t, 'funky')
    P.teleport(t, -14.0, 7.8)
    B.teleport(t, -15.6, 8.6)
    P.walk(t + 0.2, t + 3.6, (-9.0, 7.8))
    B.walk(t + 0.2, t + 3.6, (-10.6, 8.8))
    for a in (P, B):
        F(a, t + 0.2, 'tongue', 'sleepy', 'sad')
        sweat(a, t + 0.2, t + 14.0, 2.4)
    s.shot_rect(t, -16.0, -2.0, 8.6, -0.3, 6.0)
    walkers(s, t, t + 76.0, (14.4, 15.6), 1411, every=2.8, scene_end=TD)
    # the fan shop - aaah! cool wind
    S(s, t + 3.4, ['polarbear', 'penguin'], 'medium')
    B.walk(t + 3.6, t + 4.8, (-6.4, 8.8))
    P.walk(t + 3.6, t + 4.6, (-6.2, 7.8))
    s.sfx(t + 4.0, 'fan', 0.6)
    B.face(t + 4.8, -0.9)
    P.face(t + 4.6, -0.9)
    F(B, t + 5.0, 'smile', 'closed', None, 'heart', 1.6)
    F(P, t + 5.0, 'smile', 'closed', None, 'notes', 1.6)
    B.gesture(t + 5.2, t + 8.0, 'arms_up')
    S(s, t + 6.0, ['polarbear'], 'close')
    # the shopkeeper turns the fans up to MAX - tiny Pingo is blown away... BONK into the hydrant
    SK = person(s, -10.4, 9.6, t, t + 30.0, 931, style='watch', shirt=(60, 140, 220), sleeve=(60, 140, 220))
    SK.gesture(t + 7.8, t + 8.8, 'point')
    S(s, t + 8.0, ['penguin'], 'medium')
    s.sfx(t + 12.4, 'fan', 1.0)
    s.sfx(t + 12.6, 'whoosh', 1.0)
    F(P, t + 12.4, 'wow', 'wide', 'up', '!', 0.8)
    P.spin(t + 12.6, t + 14.6, 3)
    P.slide(t + 12.6, t + 14.6, (-1.9, 7.6))
    P.rise(t + 12.6, t + 13.4, 0.0, 0.6)
    P.rise(t + 13.8, t + 14.6, 0.6, 0.0)
    S(s, t + 12.8, ['penguin'], 'full')
    s.sfx(t + 14.6, 'bonk', 1.0)
    P.squash(t + 14.6, 0.7, 0.3)
    F(P, t + 14.7, 'wavy', 'dizzy', None, 'stars', 1.6)
    B.face(t + 13.0, 0.0)
    F(B, t + 13.0, 'o', 'wide', 'up')
    # the hydrant cap pops: a fountain of cold water - fun shower!
    s.sfx(t + 17.6, 'pop', 1.0)
    s.sfx(t + 17.8, 'splash', 0.9)
    S(s, t + 17.4, ['penguin'], 'medium')
    P.walk(t + 16.4, t + 17.4, (-2.4, 8.2))
    F(P, t + 18.0, 'laugh', 'happy', 'up', 'notes', 2.0)
    P.dance(t + 18.6, t + 26.0, 'bounce')
    B.run(t + 17.8, t + 19.6, (-0.4, 8.4))
    F(B, t + 19.8, 'laugh', 'happy', 'up', 'heart', 1.6)
    B.dance(t + 20.0, t + 30.0, 'twist')
    s.music(t + 18.0, 'party')
    S(s, t + 19.8, ['penguin', 'polarbear'], 'medium')
    S(s, t + 22.6, ['polarbear'], 'close')
    S(s, t + 25.0, ['penguin', 'polarbear'], 'full')
    # a city worker comes and closes the hydrant... sad faces, and they are dry again in 2 seconds
    WK = person(s, 6.0, 8.8, t + 24.0, t + 50.0, 932, style='watch', hairstyle=1, capc=(250, 200, 40), shirt=(240, 140, 40), sleeve=(240, 140, 40))
    WK.teleport(t + 24.0, 16.0, 8.8)
    WK.walk(t + 24.4, t + 30.4, (-0.6, 8.0))
    WK.mode(t + 30.6, t + 33.0, 'pull', side=-1)
    P.walk(t + 26.0, t + 27.0, (-3.6, 8.0))
    S(s, t + 30.4, ['penguin', 'polarbear'], 'medium')
    s.sfx(t + 32.8, 'squeak', 0.7)
    s.music(t + 33.0, 'none')
    F(P, t + 33.2, 'cry', 'sad', 'sad')
    F(B, t + 33.2, 'frown', 'sad', 'sad')
    for a in (P, B):
        s.on_actor('dust', t + 34.0, t + 35.0, a, dh=1.0, scale=2.4)
    s.sfx(t + 34.0, 'magic', 0.4)
    WK.walk(t + 34.0, t + 40.0, (16.0, 8.8))
    # JINGLE: the ice cream truck is parked on the road! Pando serves the people on the sidewalk
    s.music(t + 35.0, 'sneaky')
    TR.at(t, 7.0)
    TR.show(t + 24.0, t + 48.0, 0)
    A.teleport(t + 24.0, 6.4, 9.2)
    s.sfx(t + 35.2, 'jingle', 0.5)
    for a in (P, B):
        F(a, t + 35.4, 'grin', 'wide', 'up', '!', 1.0)
        a.look_at(t + 35.4, t + 37.0, (7.0, RD, 1.6))
    s.shot_rect(t + 36.0, -2.0, 10.0, 10.0, -0.3, 4.6)
    for k in range(3):
        e = person(s, 9.0 + k * 1.1, 8.8, t + 24.0, t + 76.0, 940 + k, style='watch')
        e.hold(t + 38.0 + k * 1.4, t + 76.0, 'ice_cream', 'R')
    A.face(t + 36.0, 0.9)
    A.gesture(t + 37.4, t + 42.0, 'offer')
    A.hold(t + 37.0, t + 42.4, 'ice_cream', 'R')
    # Pingo sneaks (tiptoe) behind Pando ... and jumps into the frosty freezer window
    P.tiptoe(t + 37.6, t + 40.4, (4.4, 10.4))
    S(s, t + 37.6, ['penguin'], 'medium')
    F(P, t + 37.6, 'smirk', 'happy', 'sly')
    P.leap(t + 40.6, t + 41.4, (7.0 + WIN_DX, RD + WIN_DD), height=1.6)
    in_window(s, P, TR, t + 41.4, t + 48.0)
    s.sfx(t + 40.6, 'boing', 0.6)
    s.sfx(t + 41.4, 'sparkle', 0.6)
    S(s, t + 41.4, ['penguin'], 'close')
    F(P, t + 41.6, 'smile', 'closed', None, 'heart', 1.6)
    P.shiver(t + 42.6, t + 43.6)
    eat(P, t + 43.6, t + 48.0, 'ice_cream', 'R')
    # Bobo is tired: he leans his big belly against the back of the truck to rest...
    B.walk(t + 38.0, t + 41.6, (2.9, RD + 0.15))
    B.face(t + 41.6, -0.4)
    S(s, t + 43.6, ['polarbear'], 'medium')
    F(B, t + 43.8, 'smile', 'sleepy', None, 'zzz', 1.6)
    B.gesture(t + 44.0, t + 46.0, 'tummy')
    # creak... the truck starts ROLLING down the hill!
    s.sfx(t + 46.0, 'creak', 1.0)
    s.music(t + 46.0, 'tension')
    TR.show(t + 48.0, t + 78.0, 0)
    in_window(s, P, TR, t + 48.0, t + 78.0)
    TR.roll(t + 46.2, t + 50.0, 9.4)
    TR.roll(t + 50.0, t + 54.0, 16.0)
    TR.roll(t + 54.0, t + 58.0, 30.0)
    B.fall(t + 46.6, 1.4)
    s.sfx(t + 47.0, 'thump', 0.8)
    F(B, t + 47.0, 'o', 'dizzy', None, 'stars', 1.4)
    S(s, t + 46.6, ['polarbear', 'penguin'], 'full')
    S(s, t + 48.4, ['panda'], 'close')
    A.face(t + 48.4, 0.0)
    F(A, t + 48.6, 'wow', 'wide', 'up', '!', 1.2)
    A.hold(t + 48.4, t + 49.6, 'ice_cream', 'R')
    s.drop('ice_cream', t + 49.6, t + 50.2, (6.8, 9.2, 1.2), (6.9, 9.1, 0.0))
    S(s, t + 49.8, ['penguin'], 'medium')
    F(P, t + 50.0, 'wow', 'wide', 'up', '!', 1.4)
    P.gesture(t + 50.4, t + 53.6, 'wave_both')
    s.sfx(t + 50.2, 'squeak', 0.6)
    s.music(t + 50.4, 'chase')
    # the chase begins - Pando runs, Bobo runs
    A.run(t + 50.8, t + 56.0, (16.0, 9.6))
    B.run(t + 51.2, t + 57.0, (14.0, 10.2))
    sweat(A, t + 51.0, t + 56.0, 1.8)
    S(s, t + 52.2, ['panda', 'polarbear'], 'full')
    # ... Pando sees a parked kick scooter (a girl is standing by it) - he pays with an ice cream!
    A.teleport(t + 57.0, -12.0, 8.6)
    B.teleport(t + 57.0, -15.0, 9.2)
    GIRL = person(s, -0.4, 9.2, t + 56.0, t + 78.0, 950, style='watch', female=True, H=1.55)
    s.prop('scooter', t + 56.0, t + 63.2, -2.2, 8.2, scale=1.5)
    A.run(t + 57.2, t + 59.6, (-3.4, 8.6))
    B.run(t + 57.2, t + 61.4, (-7.0, 9.2))
    s.shot_rect(t + 57.0, -9.0, 3.0, 8.6, -0.3, 4.2)
    A.gesture(t + 59.8, t + 61.0, 'offer')
    A.hold(t + 59.6, t + 61.0, 'big_cone', 'R')
    GIRL.hold(t + 61.0, t + 78.0, 'big_cone', 'R')
    GIRL.emote(t + 61.2, t + 62.6, 'heart')
    S(s, t + 60.0, ['panda'], 'medium')
    A.walk(t + 61.2, t + 62.4, (-2.2, 8.3))
    s.on_actor('scooter', t + 63.2, t + 78.0, A, dh=0.0, dD=-0.04, scale=1.5)
    A.rise(t + 62.6, t + 63.2, 0.0, 0.18)
    A.slide(t + 63.4, t + 66.4, (16.0, 8.4))
    s.sfx(t + 63.4, 'whoosh', 0.8)
    F(A, t + 63.4, 'grin', 'happy', 'angry')
    dust(s, t + 63.4, t + 66.0, -2.0, 12.0, 8.3, 5)
    S(s, t + 63.0, ['panda'], 'full')
    # Bobo - left behind, puffing - runs after them
    S(s, t + 66.4, ['polarbear'], 'medium')
    F(B, t + 66.4, 'tongue', 'sleepy', 'sad', 'sweat', 1.6)
    B.run(t + 67.0, t + 72.0, (16.0, 9.2))
    s.sfx(t + 67.0, 'step_heavy', 0.8)
    S(s, t + 68.0, ['polarbear'], 'full')
    # meanwhile in the truck window Pingo eats happily... he hasn't noticed!
    s.shot_rect(t + 70.0, 18.0, 26.0, RD, 0.0, 3.6)
    TR.at(t + 69.8, 18.0 + 2.8)
    TR.roll(t + 70.0, t + 74.0, 25.6)
    eat(P, t + 70.0, t + 74.0, 'ice_cream', 'R')
    F(P, t + 70.0, 'chew', 'happy', 'up', 'notes', 2.0)
    s.sfx(t + 70.4, 'slurp', 0.6)
    s.sfx(t + 72.4, 'jingle', 0.4)
    dip(s, TD - 0.2)
    return GIRL


# ============================================================================= D: HILL STREET CHASE
def part_d(s, P, B, A, TR):
    t = TD
    s.music(t, 'chase')
    TR.at(t, -14.0)
    TR.show(t, t + 56.0, 0)
    in_window(s, P, TR, t, t + 56.0)
    TR.roll(t, t + 22.0, 10.0)
    TR.roll(t + 22.0, t + 30.0, 28.0)
    P.hold(t, t + 2.0, 'ice_cream', 'R')
    S(s, t, ['penguin'], 'medium')
    F(P, t + 0.4, 'wow', 'wide', 'up', '!', 1.2)
    s.sfx(t + 0.4, 'ding', 0.5)
    P.gesture(t + 2.0, t + 5.6, 'wave_both')
    F(P, t + 2.2, 'cry', 'wide', 'up', 'sweat', 1.6)
    walkers(s, t, t + 50.0, (14.2, 15.2), 1412, every=3.4, scene_end=TE)
    # Pando zooms in on the scooter, Bobo puffs behind
    A.teleport(t, -24.0, 8.6)
    A.slide(t + 1.0, t + 6.0, (-6.0, 8.6))
    A.rise(t, t + 0.1, 0.18, 0.18)
    B.teleport(t, -26.0, 9.4)
    B.run(t + 2.0, t + 10.0, (-10.0, 9.4))
    sweat(B, t + 2.0, t + 10.0, 2.0)
    S(s, t + 3.0, ['panda'], 'full')
    F(A, t + 3.0, 'grin', 'happy', 'angry')
    # BUMP! a pothole - the scooter stops, Pando flies... right into Bobo's arms
    s.sfx(t + 6.0, 'bonk', 0.9)
    A.rise(t + 6.0, t + 6.6, 0.18, 1.6)
    A.slide(t + 6.0, t + 7.6, (-8.4, 9.2))
    A.spin(t + 6.0, t + 7.6, 1)
    s.prop('scooter', t + 6.0, t + 56.0, -5.8, 8.4, scale=1.5, var=0)
    B.walk(t + 6.0, t + 7.4, (-8.6, 9.4))
    S(s, t + 6.0, ['panda', 'polarbear'], 'full')
    s.sfx(t + 6.4, 'whoosh_up', 0.7)
    A.carried_by(t + 7.6, t + 10.4, B, dx=0.2, dD=-0.25, h=0.6)
    B.gesture(t + 7.6, t + 10.4, 'carry')
    s.sfx(t + 7.6, 'thump', 0.8)
    F(A, t + 7.8, 'grin', 'happy', 'up', 'heart', 1.2)
    F(B, t + 7.8, 'frown', 'wide', 'up')
    S(s, t + 8.0, ['panda', 'polarbear'], 'medium')
    hop_off(A, t + 10.4, (-8.4, 9.15, 0.6), (-7.4, 8.8))
    # Pingo (far ahead in the window) shows how a penguin goes fast: the BELLY SLIDE
    s.shot_rect(t + 11.0, TR.pos(t + 12.0)[0] - 4.0, TR.pos(t + 12.0)[0] + 2.0, RD, 0.0, 3.6)
    P.gesture(t + 11.2, t + 13.6, 'point')
    F(P, t + 11.2, 'grin', 'happy', 'up', 'idea', 1.4)
    P.squash(t + 12.4, 0.8, 0.3)
    S(s, t + 13.8, ['polarbear'], 'close')
    F(B, t + 13.8, 'grin', 'wide', 'angry', 'idea', 1.2)
    # Bobo dives on his belly - Pando jumps on his back - WHOOSH down the hill
    B.jump(t + 15.2, 0.5, 0.5)
    B.mode(t + 15.8, t + 31.0, 'bellyslide', dir=1)
    A.leap(t + 15.2, t + 15.9, (-7.6, 9.3), height=0.8)
    A.carried_by(t + 15.9, t + 31.0, B, dx=-0.2, dD=-0.05, h=0.55)
    A.sit(t + 15.9, t + 31.0)
    B.slide(t + 15.8, t + 22.0, (6.0, 9.4))
    B.slide(t + 22.0, t + 28.0, (20.0, 9.4))
    s.sfx(t + 15.8, 'whoosh', 1.0)
    s.sfx(t + 19.4, 'whoosh', 0.8)
    dust(s, t + 15.8, t + 22.0, -8.0, 6.0, 9.3, 7)
    for a in (A, B):
        F(a, t + 16.0, 'laugh', 'happy', 'up')
    S(s, t + 16.0, ['polarbear', 'panda'], 'full')
    S(s, t + 18.2, ['panda'], 'medium')
    A.gesture(t + 18.4, t + 20.0, 'cheer')
    # past the fruit cart: oranges rain down - one lands in Pando's open mouth
    S(s, t + 20.0, ['polarbear', 'panda'], 'full')
    s.sfx(t + 20.4, 'crash', 0.5)
    for k in range(5):
        s.roll('orange', t + 20.4 + k * 0.1, t + 22.6 + k * 0.15, [(3.0 + k * 0.2, 13.4, 1.4), (4.0 + k * 0.6, 8.0 - k * 0.3, 0.0)], scale=1.8)
    s.drop('orange', t + 20.4, t + 21.2, (3.2, 13.4, 1.4), (5.0, 9.3, 1.1), arc=1.0, scale=1.8)
    s.sfx(t + 21.2, 'gulp', 0.9)
    F(A, t + 21.3, 'chew', 'happy', 'up', 'heart', 1.0)
    # they slide... and slide... and slowly stop: the truck is too far - but the METRO runs along this street!
    s.shot_rect(t + 23.0, 4.0, 22.0, 9.4, -0.3, 6.0)
    B.slide(t + 28.0, t + 31.0, (23.0, 9.4))
    S(s, t + 28.0, ['polarbear', 'panda'], 'medium')
    hop_off(A, t + 31.0, (22.8, 9.35, 0.55), (24.4, 9.0))
    B.rise(t + 31.4, t + 31.6, 0.0, 0.0)
    F(B, t + 31.0, 'tongue', 'dizzy', 'sad', 'stars', 1.6)
    F(A, t + 31.6, 'frown', 'sad', 'sad')
    A.look_at(t + 32.0, t + 34.0, (40.0, RD, 1.0))
    A.gesture(t + 32.4, t + 33.8, 'shrug')
    S(s, t + 31.8, ['panda', 'polarbear'], 'medium')
    # a metro train passes up on the bridge behind them - idea!
    s.sfx(t + 34.6, 'train_horn', 0.6)
    F(A, t + 35.0, 'grin', 'wide', 'up', 'idea', 1.4)
    A.gesture(t + 35.4, t + 37.4, 'point')
    F(B, t + 36.0, 'grin', 'wide', 'up', '!', 1.0)
    S(s, t + 35.0, ['panda'], 'close')
    S(s, t + 37.4, ['panda', 'polarbear'], 'medium')
    A.run(t + 38.0, t + 42.0, (36.0, 9.0))
    B.run(t + 38.2, t + 42.6, (35.0, 9.6))
    s.caption(t + 40.0, t + 43.6, 'The metro!')
    S(s, t + 38.4, ['panda', 'polarbear'], 'full')
    # the metro (elevated, behind the houses) - drawn by a passing train element on this street
    # meanwhile: Pingo in the window, the truck rolls on and on...
    s.shot_rect(t + 44.0, 18.0, 30.0, RD, 0.0, 4.2)
    TR.at(t + 43.8, 22.0)
    TR.roll(t + 44.0, t + 56.0, 40.0)
    F(P, t + 44.0, 'wow', 'wide', 'up', 'sweat', 1.8)
    P.gesture(t + 44.4, t + 47.0, 'cover_eyes')
    S(s, t + 47.4, ['penguin'], 'close')
    P.gesture(t + 47.6, t + 50.0, 'wave_both')
    s.sfx(t + 47.6, 'squeak', 0.6)
    s.shot_rect(t + 50.4, 26.0, 40.0, RD, -0.2, 4.6)
    dip(s, TE - 0.2)


# ============================================================================= E: METRO
def part_e(s, P, B, A, TR):
    t = TE
    s.music(t, 'adventure')
    A.teleport(t, -14.0, 5.8)
    B.teleport(t, -15.6, 5.8)
    A.run(t + 0.2, t + 2.6, (-7.8, 5.8))
    B.run(t + 0.2, t + 3.4, (-9.6, 5.8))
    s.shot_rect(t, -12.0, 0.0, 7.0, -0.3, 4.4)
    # Pando taps his card: beep - through the gate
    A.walk(t + 2.6, t + 3.0, (-6.1, 6.2))
    A.gesture(t + 2.6, t + 3.0, 'reach')
    s.sfx(t + 3.0, 'beep', 0.8)
    A.walk(t + 3.0, t + 4.6, (-6.1, 8.4))
    S(s, t + 2.6, ['panda'], 'medium')
    # Bobo: beep... the gate opens... his BELLY is stuck between the posts!
    B.walk(t + 3.6, t + 5.0, (-5.0, 6.4))
    s.sfx(t + 5.0, 'beep', 0.8)
    B.walk(t + 5.2, t + 5.8, (-5.0, 7.0))
    B.squash(t + 5.8, 0.85, 0.5)
    s.sfx(t + 5.8, 'squeak', 0.9)
    F(B, t + 5.9, 'wow', 'wide', 'up', 'sweat', 1.6)
    S(s, t + 5.6, ['polarbear'], 'medium')
    B.gesture(t + 6.0, t + 7.6, 'wave_both')
    # Pando pulls... and pulls... POP!
    A.walk(t + 5.0, t + 6.2, (-5.0, 7.9))
    A.face(t + 6.2, 0.0, back=True)
    A.mode(t + 6.4, t + 8.4, 'pull', side=1)
    S(s, t + 6.6, ['panda', 'polarbear'], 'medium')
    F(A, t + 6.6, 'frown', 'closed', 'angry')
    s.sfx(t + 8.4, 'pop', 1.2)
    B.walk(t + 8.4, t + 8.9, (-5.0, 8.3))
    A.slide(t + 8.4, t + 8.9, (-5.0, 9.6))
    A.fall(t + 8.9, 1.2)
    B.fall(t + 9.0, 1.2)
    s.shake(t + 8.9, 5, 0.3)
    F(A, t + 9.0, 'wavy', 'dizzy', None, 'stars', 1.4)
    F(B, t + 9.0, 'laugh', 'dizzy', None)
    S(s, t + 8.6, ['panda', 'polarbear'], 'full')
    # the train arrives - doors open
    s.sfx(t + 11.0, 'chug', 0.5)
    s.sfx(t + 13.6, 'brake', 0.5)
    s.shot_rect(t + 11.4, -10.0, 6.0, 10.0, -0.3, 5.4)
    s.sfx(t + 14.6, 'ding', 0.6)
    # Pando gets in at the middle door
    A.walk(t + 15.0, t + 17.4, (-4.2, 10.4))
    A.walk(t + 17.4, t + 18.0, (-4.2, 11.6))
    A.hide(t + 18.0, TE2)
    S(s, t + 15.0, ['panda'], 'full')
    # Bobo is last... the doors close on his belly! squeeeeze... in he goes
    B.walk(t + 15.4, t + 19.6, (-4.2, 10.8))
    B.walk(t + 19.6, t + 20.8, (-4.2, 11.5))
    s.sfx(t + 24.0, 'ding', 0.6)
    s.sfx(t + 24.6, 'squeak', 1.0)
    B.squash(t + 24.6, 0.8, 0.6)
    S(s, t + 20.8, ['polarbear'], 'medium')
    F(B, t + 21.0, 'grin', 'happy', 'up')
    B.face(t + 21.0, 0.0)
    B.gesture(t + 21.2, t + 22.8, 'wave')
    F(B, t + 24.6, 'wow', 'wide', 'up', 'sweat', 1.4)
    B.face(t + 25.4, 0.0, back=True)
    B.walk(t + 25.6, t + 26.2, (-4.2, 12.0))
    s.sfx(t + 26.0, 'pop', 0.9)
    B.hide(t + 26.2, TE2)
    s.sfx(t + 26.8, 'chug', 0.6)
    s.shot_rect(t + 26.4, -14.0, 10.0, 10.0, -0.3, 6.0)
    dip(s, TE2 - 0.2)


def part_e2(s, P, B, A, TR):
    t = TE2
    s.music(t, 'bossa')
    s.sfx(t, 'chug', 0.5)
    A.teleport(t, -2.0, 9.0)
    B.teleport(t, 1.4, 9.2)
    B.gesture(t, t + 6.0, 'hold_up')       # holding the grab handle
    S(s, t, ['panda', 'polarbear'], 'medium')
    # through the window: the truck! (on the road outside)
    F(A, t + 3.4, 'wow', 'wide', 'up', '!', 1.2)
    A.face(t + 3.4, 0.0, back=True)
    A.gesture(t + 3.8, t + 6.0, 'point')
    s.shot_rect(t + 4.0, -4.0, 6.0, 11.0, 0.6, 3.6)
    s.sfx(t + 4.4, 'jingle', 0.25)
    B.face(t + 5.0, 0.0, back=True)
    F(B, t + 5.4, 'grin', 'wide', 'up')
    B.gesture(t + 6.2, t + 8.4, 'wave_both')
    S(s, t + 8.0, ['panda', 'polarbear'], 'medium')
    A.face(t + 9.0, 0.0)
    B.face(t + 9.0, 0.0)
    # the cool air-conditioning... Bobo falls asleep standing up (calm moment: subscribe pop-up)
    F(B, t + 10.0, 'smile', 'closed', None, 'heart', 1.4)
    S(s, t + 10.0, ['polarbear'], 'close')
    B.gesture(t + 11.0, t + 18.6, 'hold_up')
    F(B, t + 12.0, 'smile', 'closed', None)
    s.sfx(t + 12.4, 'snore', 0.6)
    s.sfx(t + 15.0, 'snore', 0.6)
    B.emote(t + 12.4, t + 18.4, 'zzz')
    S(s, t + 12.6, ['panda', 'polarbear'], 'medium')
    A.gesture(t + 13.0, t + 15.0, 'facepalm')
    eat(A, t + 15.0, t + 18.0, 'ice_cream', 'R')      # Pando eats when he is nervous
    S(s, t + 15.2, ['panda'], 'close')
    # MALL station! Pando wakes Bobo (he tickles his nose)
    s.sfx(t + 18.4, 'ding', 0.7)
    s.caption(t + 18.4, t + 20.8, 'Next stop: MEGA MALL')
    A.walk(t + 18.6, t + 19.4, (0.5, 9.0))
    A.gesture(t + 19.4, t + 20.4, 'reach')
    S(s, t + 19.0, ['panda', 'polarbear'], 'medium')
    s.sfx(t + 20.4, 'boing', 0.8)
    B.jump(t + 20.4, 0.8, 0.6)
    F(B, t + 20.4, 'wow', 'wide', 'up', '!', 1.0)
    A.run(t + 21.6, t + 24.6, (-12.0, 9.0))
    B.run(t + 21.8, t + 25.0, (-12.0, 9.4))
    S(s, t + 21.6, ['panda', 'polarbear'], 'full')
    dip(s, TF - 0.2)


# ============================================================================= F: MALL
def part_f(s, P, B, A, TR):
    t = TF
    s.music(t, 'happy')
    # outside: pink skid marks + dropped cones lead to the automatic doors... the truck rolled IN there!
    for k in range(4):
        s.prop('ice_cream', t, t + 14.0, -3.0 + k * 1.2, 11.2 + k * 0.9, scale=1.6)
    s.sfx(t + 0.8, 'jingle', 0.25)
    A.teleport(t, -14.0, 9.0)
    B.teleport(t, -15.6, 9.6)
    A.run(t + 0.4, t + 3.4, (-1.0, 11.6))
    B.run(t + 0.4, t + 4.0, (-2.6, 11.8))
    s.shot_rect(t, -10.0, 6.0, 11.0, -0.3, 6.0)
    F(A, t + 3.4, 'grin', 'wide', 'up')
    A.walk(t + 3.6, t + 4.4, (0.0, 12.6))
    # the doors open for Pando... he goes in
    A.walk(t + 4.6, t + 5.6, (0.0, 15.0))
    A.hide(t + 5.6, t + 14.0)
    S(s, t + 4.0, ['panda'], 'full')
    # ...and close just in front of Bobo: BONK!
    B.walk(t + 4.2, t + 6.4, (0.0, 13.8))
    s.sfx(t + 6.4, 'bonk', 1.2)
    s.shake(t + 6.4, 6, 0.3)
    B.squash(t + 6.4, 0.75, 0.4)
    B.walk(t + 6.5, t + 6.9, (0.0, 13.2))
    B.fall(t + 6.9, 1.4)
    S(s, t + 6.2, ['polarbear'], 'medium')
    F(B, t + 6.6, 'wavy', 'dizzy', None, 'stars', 1.8)
    # Pando comes back out, laughs; the doors open again for both
    A.teleport(t + 9.0, 0.0, 15.0)
    A.walk(t + 9.6, t + 10.4, (0.6, 13.6))
    A.laugh(t + 10.4, t + 11.4)
    S(s, t + 9.8, ['panda', 'polarbear'], 'medium')
    A.walk(t + 11.6, t + 12.6, (0.3, 15.2))
    B.walk(t + 11.4, t + 12.8, (-0.3, 15.2))
    A.hide(t + 12.8, t + 26.0)
    B.hide(t + 12.8, t + 26.0)
    dip(s, t + 13.8)
    # ---------------------------------------------------------------- inside the mall
    ti = t + 14.0
    s.music(ti, 'bossa')
    TR.at(ti, -16.0, 10.8)
    TR.show(ti, ti + 54.0, 0)
    in_window(s, P, TR, ti, ti + 6.6)
    TR.roll(ti, ti + 6.0, -3.0, 10.8)
    TR.roll(ti + 6.0, ti + 20.0, 2.6, 10.8)          # slowing on the ice
    s.shot_rect(ti, -10.0, 4.0, 10.8, -0.3, 5.4)
    walkers(s, ti, ti + 52.0, (13.8, 14.6), 1413, every=3.6, scene_end=TG, x_span=16.0)
    for k, (x, D) in enumerate([(-8.6, 12.4), (8.6, 12.6), (12.4, 12.2)]):
        e = person(s, x, D, ti, ti + 54.0, 960 + k, style='watch')
    s.sfx(ti + 1.0, 'jingle', 0.4)
    S(s, ti + 2.4, ['penguin'], 'medium')
    F(P, ti + 2.6, 'wow', 'wide', 'up', '!', 1.0)
    # ICE! Pingo hops out onto the rink and skates like a champion
    P.leap(ti + 6.6, ti + 7.4, (0.0, 9.6), height=1.0)
    s.sfx(ti + 6.6, 'boing', 0.6)
    F(P, ti + 7.6, 'laugh', 'happy', 'up', 'heart', 1.6)
    P.mode(ti + 8.0, ti + 18.0, 'slide')
    P.slide(ti + 8.0, ti + 10.6, (5.0, 10.2))
    P.slide(ti + 10.6, ti + 13.0, (-1.0, 11.4))
    P.spin(ti + 13.0, ti + 15.0, 3)
    P.slide(ti + 15.0, ti + 18.0, (3.4, 9.8))
    s.sfx(ti + 8.0, 'whoosh', 0.5)
    s.sfx(ti + 13.0, 'sparkle', 0.7)
    S(s, ti + 8.0, ['penguin'], 'full')
    S(s, ti + 11.0, ['penguin'], 'medium')
    S(s, ti + 13.0, ['penguin'], 'close')
    s.crowd_react(ti + 15.0, ti + 18.0, 'clap')
    s.sfx(ti + 15.2, 'cheer', 0.5)
    P.gesture(ti + 18.0, ti + 19.6, 'arms_up')
    # Pando + Bobo arrive from the left - Bobo steps on the ice... SLIP... splits... spins into Pando
    A.teleport(ti + 12.0, -16.0, 9.0)
    B.teleport(ti + 12.0, -17.6, 9.6)
    A.run(ti + 14.0, ti + 17.4, (-6.0, 9.0))
    B.run(ti + 14.4, ti + 18.6, (-5.0, 10.2))
    S(s, ti + 17.6, ['polarbear'], 'medium')
    F(B, ti + 18.6, 'wow', 'wide', 'up', '!', 0.8)
    B.mode(ti + 18.8, ti + 22.4, 'slide')
    B.slide(ti + 18.8, ti + 20.4, (-1.6, 10.0))
    B.spin(ti + 19.4, ti + 21.6, 2)
    B.slide(ti + 20.4, ti + 22.4, (-3.0, 9.2))
    s.sfx(ti + 19.0, 'slide_up', 0.8)
    S(s, ti + 19.4, ['polarbear', 'panda'], 'full')
    A.walk(ti + 18.0, ti + 19.6, (-4.6, 9.2))
    s.sfx(ti + 22.4, 'bonk', 1.0)
    A.fall(ti + 22.4, 1.4)
    B.fall(ti + 22.5, 1.4)
    F(A, ti + 22.6, 'wavy', 'dizzy', None, 'stars', 1.6)
    F(B, ti + 22.6, 'laugh', 'dizzy', None)
    s.crowd_react(ti + 22.6, ti + 25.0, 'laugh')
    s.sfx(ti + 22.8, 'laugh', 0.5)
    # the truck keeps rolling slowly to the far exit! Pingo sees it go... leaps back in
    TR.roll(ti + 20.0, ti + 30.0, 9.0, 10.8)
    S(s, ti + 24.4, ['penguin'], 'medium')
    F(P, ti + 24.6, 'wow', 'wide', 'up', '!', 1.2)
    P.look_at(ti + 24.6, ti + 26.0, (8.0, 10.8, 1.6))
    P.run(ti + 26.0, ti + 27.0, (5.6, 10.2))
    P.leap(ti + 27.0, ti + 27.8, (TR.pos(ti + 27.8)[0] + WIN_DX, 10.8 + WIN_DD), height=1.4)
    in_window(s, P, TR, ti + 27.8, ti + 54.0)
    s.sfx(ti + 27.0, 'boing', 0.7)
    S(s, ti + 27.0, ['penguin'], 'full')
    P.gesture(ti + 28.6, t + 46.0, 'come_here')
    F(P, ti + 28.6, 'grin', 'wide', 'up')
    # Bobo tries to run after it on the ice... runs on the spot (slipping) ... Pando eats an ice cream (nervous)
    S(s, ti + 30.0, ['polarbear'], 'medium')
    B.run(ti + 30.0, ti + 30.6, (-2.8, 9.3))
    B.run(ti + 30.6, ti + 31.2, (-3.2, 9.2))
    B.run(ti + 31.2, ti + 31.8, (-2.8, 9.3))
    B.run(ti + 31.8, ti + 32.4, (-3.2, 9.2))
    s.sfx(ti + 30.0, 'squeak', 0.5)
    s.sfx(ti + 31.2, 'squeak', 0.5)
    F(B, ti + 30.0, 'frown', 'wide', 'angry', 'sweat', 1.6)
    eat(A, ti + 30.4, ti + 33.6, 'ice_cream', 'R')
    S(s, ti + 32.6, ['panda'], 'close')
    # ...then he lies down on his belly and SLIDES across the ice - with Pando on his back - out after the truck
    F(B, ti + 33.6, 'grin', 'happy', 'up', 'idea', 1.2)
    S(s, ti + 33.6, ['polarbear', 'panda'], 'medium')
    B.mode(ti + 34.6, ti + 40.0, 'bellyslide', dir=1)
    A.leap(ti + 34.4, ti + 35.0, (-3.2, 9.2), height=0.8)
    A.carried_by(ti + 35.0, ti + 40.0, B, dx=-0.2, dD=-0.05, h=0.55)
    A.sit(ti + 35.0, ti + 40.0)
    B.slide(ti + 34.6, ti + 40.0, (16.0, 9.6))
    TR.roll(ti + 30.0, ti + 38.0, 24.0, 10.8)
    s.sfx(ti + 34.8, 'whoosh', 1.0)
    for a in (A, B):
        F(a, ti + 35.0, 'laugh', 'happy', 'up')
    S(s, ti + 35.2, ['polarbear', 'panda'], 'full')
    s.crowd_react(ti + 35.0, ti + 38.0, 'cheer')
    S(s, ti + 38.0, ['polarbear', 'panda'], 'medium')
    A.hide(ti + 40.0, TG + 10.5)
    B.hide(ti + 40.0, TG + 10.5)
    dip(s, TG - 0.2)


# ============================================================================= G: CAR WASH
def part_g(s, P, B, A, TR):
    t = TG
    s.music(t, 'funky')
    TR.at(t, -14.0, 11.2)
    TR.show(t, t + 40.0, 0)
    in_window(s, P, TR, t, t + 40.0)
    TR.roll(t, t + 5.0, -2.0, 11.2)
    TR.roll(t + 5.0, t + 12.0, 6.0, 11.2)       # inside the car wash
    TR.roll(t + 12.0, t + 18.0, 26.0, 11.2)
    s.shot_rect(t, -10.0, 8.0, 11.0, -0.3, 6.0)
    s.sfx(t + 2.0, 'bubbles', 0.8)
    s.sfx(t + 5.0, 'splash', 0.6)
    s.sfx(t + 6.4, 'bubbles', 0.8)
    S(s, t + 5.4, ['penguin'], 'medium')
    # Pingo gets a foam beard
    s.on_actor('foam', t + 6.6, t + 40.0, P, dh=0.9, scale=1.6, var=1)
    F(P, t + 6.8, 'laugh', 'closed', 'up', 'notes', 1.4)
    S(s, t + 9.0, ['penguin'], 'close')
    # Bobo + Pando come running after it - straight through the car wash too
    A.teleport(t + 10.0, -14.0, 10.4)
    B.teleport(t + 10.0, -16.0, 10.8)
    A.run(t + 11.0, t + 14.0, (-3.0, 10.4))
    B.run(t + 11.4, t + 14.8, (-4.2, 10.8))
    s.shot_rect(t + 12.0, -10.0, 8.0, 10.8, -0.3, 6.0)
    A.walk(t + 14.0, t + 18.0, (5.6, 10.4))
    B.walk(t + 14.8, t + 19.0, (5.0, 10.8))
    s.sfx(t + 14.6, 'splash', 0.8)
    s.sfx(t + 15.4, 'bubbles', 1.0)
    s.sfx(t + 16.6, 'bubbles', 1.0)
    for a in (A, B):
        a.shiver(t + 15.0, t + 17.6)
    # ...out come two FOAM MONSTERS!
    for a, n in ((A, 4), (B, 5)):
        for k in range(n):
            s.on_actor('foam', t + 15.4 + k * 0.3, t + 30.0, a, dh=0.25 + k * (0.22 if a is B else 0.18), dx=0.35 * ((k % 3) - 1), scale=1.3 + 0.3 * (a is B), var=k + 3)
        s.on_actor('foam', t + 16.6, t + 30.0, a, dh=a.sp['H'] + 0.05, scale=1.1, var=20)      # a foam hat
    S(s, t + 18.4, ['panda', 'polarbear'], 'full')
    s.sfx(t + 18.6, 'boing', 0.6)
    A.walk(t + 19.0, t + 21.0, (8.4, 9.6))
    B.walk(t + 19.0, t + 21.0, (7.0, 10.2))
    for a in (A, B):
        a.gesture(t + 20.0, t + 22.4, 'arms_up')
    # a lady sees them... screams and runs
    LADY = person(s, 12.0, 9.0, t, t + 40.0, 970, style='watch', female=True)
    LADY.face(t + 20.0, -0.9)
    s.shot_rect(t + 21.0, 5.0, 14.0, 9.6, -0.3, 4.6)
    s.sfx(t + 21.6, 'crowd_scream', 0.8)
    LADY.emote(t + 21.4, t + 23.0, '!')
    LADY.jump(t + 21.4, 0.7, 0.6)
    LADY.run(t + 22.2, t + 25.6, (24.0, 9.0))
    S(s, t + 23.0, ['polarbear'], 'medium')
    F(B, t + 23.2, 'o', 'wide', 'up', '?', 1.2)
    # Bobo shakes like a wet dog - all his foam flies onto Pando!
    B.shake_head(t + 24.6, t + 26.4)
    s.sfx(t + 24.6, 'whoosh', 0.7)
    s.sfx(t + 25.4, 'splat', 0.9)
    for k in range(3):
        s.on_actor('foam', t + 25.4 + k * 0.2, t + 31.0, A, dh=0.5 + k * 0.3, dx=0.45 * (k - 1), scale=1.6, var=10 + k)
    S(s, t + 25.0, ['panda', 'polarbear'], 'medium')
    S(s, t + 26.8, ['panda'], 'close')
    F(A, t + 27.0, 'frown', 'closed', 'angry', 'anger', 1.4)
    F(B, t + 27.6, 'laugh', 'happy', 'up')
    B.laugh(t + 27.6, t + 29.0)
    # they shake off and look: the truck rolls toward the sea - the pier!
    for a in (A, B):
        s.on_actor('dust', t + 30.0, t + 30.8, a, dh=1.0, scale=3.0)
    s.sfx(t + 30.0, 'magic', 0.6)
    S(s, t + 30.4, ['panda', 'polarbear'], 'medium')
    F(A, t + 31.0, 'wow', 'wide', 'up', '!', 1.2)
    A.gesture(t + 31.4, t + 33.4, 'point')
    s.caption(t + 32.0, t + 35.4, 'Toward the pier... and the sea!')
    A.run(t + 34.0, t + 38.0, (22.0, 9.6))
    B.run(t + 34.2, t + 38.4, (21.0, 10.2))
    S(s, t + 34.4, ['panda', 'polarbear'], 'full')
    dip(s, TH - 0.2)


# ============================================================================= H: PIER AT SUNSET - the rescue
def part_h(s, P, B, A, TR):
    t = TH
    s.music(t, 'tension')
    TR.at(t, -22.0, 11.0)
    TR.show(t, t + 55.0, 0)
    in_window(s, P, TR, t, t + 32.0)
    TR.roll(t, t + 14.0, -6.0, 11.0)
    TR.roll(t + 14.0, t + 25.4, 2.6, 11.0)
    s.shot_rect(t, -14.0, 9.0, 11.0, -0.3, 6.0)
    s.sfx(t + 0.6, 'jingle', 0.3)
    # Pingo sees the end of the pier coming... and the freezer is getting warm: his ice cream melts
    S(s, t + 2.6, ['penguin'], 'medium')
    F(P, t + 2.8, 'wow', 'wide', 'up', 'sweat', 1.6)
    P.hold(t + 4.6, t + 9.6, 'ice_cream', 'R')
    S(s, t + 4.6, ['penguin'], 'close')
    s.music(t + 5.0, 'sad')
    F(P, t + 5.4, 'frown', 'sad', 'sad')
    s.sfx(t + 6.6, 'slide_down', 0.6)
    s.on_actor('melt', t + 7.0, t + 9.6, P, dh=1.2, dx=0.35, scale=0.6)
    P.cry(t + 7.4, t + 9.6)
    # Bobo + Pando run on the boards... too slow
    A.teleport(t, -24.0, 9.6)
    B.teleport(t, -26.0, 10.0)
    A.run(t + 6.0, t + 14.0, (-10.0, 9.6))
    B.run(t + 6.0, t + 14.6, (-12.0, 10.0))
    s.music(t + 10.0, 'chase')
    S(s, t + 10.0, ['panda', 'polarbear'], 'full')
    sweat(A, t + 10.0, t + 16.0, 1.6)
    sweat(B, t + 10.0, t + 16.0, 1.6)
    s.shot_rect(t + 12.4, -2.0, PIER_END + 4.0, 11.0, -0.3, 5.6)      # the railing and the open sea ahead
    s.sfx(t + 12.6, 'whoosh', 0.4)
    # Bobo: the belly slide! He dives... faster... faster... past the truck... to the very end of the pier
    S(s, t + 14.8, ['polarbear'], 'close')
    F(B, t + 14.8, 'grin', 'wide', 'angry', 'idea', 1.0)
    B.jump(t + 15.6, 0.5, 0.5)
    B.mode(t + 16.2, t + 21.6, 'bellyslide', dir=1)
    B.slide(t + 16.2, t + 21.6, (PIER_END - 1.0, 9.8))
    s.sfx(t + 16.2, 'whoosh', 1.2)
    s.music(t + 16.2, 'heroic')
    dust(s, t + 16.2, t + 21.6, -12.0, 6.0, 9.7, 8)
    S(s, t + 16.4, ['polarbear'], 'full')
    S(s, t + 18.6, ['polarbear', 'penguin'], 'full')
    F(P, t + 18.8, 'wow', 'wide', 'up', '!', 1.0)
    # he stands up at the railing, steps into the lane, sticks out his BIG BELLY
    B.walk(t + 21.8, t + 22.8, (PIER_END - 1.0, 11.0))
    B.face(t + 22.8, -0.8)
    B.gesture(t + 23.0, t + 26.4, 'hips')
    F(B, t + 23.0, 'grin', 'wide', 'angry')
    S(s, t + 23.0, ['polarbear'], 'medium')
    # BOING!!! the truck bounces off his belly and stops
    s.sfx(t + 25.4, 'boing', 1.4)
    s.sfx(t + 25.4, 'thump', 1.0)
    s.shake(t + 25.4, 10, 0.5)
    B.squash(t + 25.4, 0.65, 0.6)
    TR.roll(t + 25.4, t + 26.2, 1.6, 11.0)
    TR.roll(t + 26.2, t + 26.8, 2.1, 11.0)
    S(s, t + 25.2, ['polarbear', 'penguin'], 'full')
    F(B, t + 26.0, 'laugh', 'happy', 'up', 'stars', 1.4)
    # ...silence... then everybody cheers
    s.music(t + 26.6, 'none')
    S(s, t + 27.2, ['penguin'], 'close')
    F(P, t + 27.4, 'grin', 'wide', 'up', 'heart', 1.6)
    s.music(t + 28.6, 'victory')
    s.sfx(t + 28.8, 'tada', 0.8)
    # Pingo jumps out and hugs Bobo; Pando arrives and pulls the hand brake
    hop_off(P, t + 32.0, (TR.pos(t + 32.0)[0] + WIN_DX, 11.0 + WIN_DD, WIN_H), (5.6, 10.2), dur=0.8)
    P.walk(t + 32.8, t + 33.6, (6.2, 10.6))
    P.gesture(t + 33.6, t + 36.0, 'hug')
    B.gesture(t + 33.6, t + 36.0, 'hug')
    F(P, t + 33.6, 'smile', 'closed', None, 'heart', 2.0)
    F(B, t + 33.6, 'smile', 'closed', None, 'heart', 2.0)
    S(s, t + 33.6, ['penguin', 'polarbear'], 'medium')
    A.run(t + 16.0, t + 30.0, (-4.0, 9.6))
    A.walk(t + 30.0, t + 33.0, (3.4, 10.2))
    A.mode(t + 33.4, t + 35.0, 'pull', side=-1)
    s.sfx(t + 34.6, 'creak', 0.8)
    S(s, t + 36.2, ['panda'], 'medium')
    A.gesture(t + 36.4, t + 38.4, 'thumbs_up')
    F(A, t + 36.4, 'grin', 'happy', 'up')
    # but the ice cream is MELTING... Pando opens the window: drip drip. Sad.
    s.music(t + 39.0, 'sad')
    A.walk(t + 38.6, t + 39.8, (1.4, 10.4))
    s.prop('melt', t + 40.0, t + 55.0, 1.0, 10.6, scale=1.6)
    s.sfx(t + 40.0, 'slide_down', 0.6)
    S(s, t + 39.8, ['panda', 'penguin'], 'medium')
    for a in (A, P, B):
        F(a, t + 40.4, 'frown', 'sad', 'sad')
    A.cry(t + 41.0, t + 43.0)
    # Pingo has an idea: start the ENGINE - the freezer runs on the engine!
    F(P, t + 43.4, 'grin', 'wide', 'up', 'idea', 1.4)
    S(s, t + 43.4, ['penguin'], 'close')
    P.gesture(t + 44.0, t + 45.6, 'point')
    A.walk(t + 45.6, t + 46.6, (4.6, 10.4))
    A.hide(t + 46.8, TI)
    TR.show(t + 46.8, t + 55.0, 1)
    s.sfx(t + 47.4, 'rumble', 0.8)
    s.sfx(t + 48.6, 'sparkle', 0.8)
    s.shot_rect(t + 47.0, -2.0, 8.0, 11.0, -0.3, 4.4)
    s.music(t + 48.4, 'happy')
    # Pingo + Bobo ride in the window (Bobo just fits... squeeze) - off to the SUMMER FESTIVAL
    P.walk(t + 47.0, t + 48.6, (TR.pos(t + 48.6)[0] + WIN_DX - 0.4, 10.4))
    P.leap(t + 48.6, t + 49.4, (TR.pos(t + 49.4)[0] + WIN_DX - 0.4, 11.0 + WIN_DD), height=1.2)
    in_window(s, P, TR, t + 49.4, t + 55.0)
    B.walk(t + 47.0, t + 49.0, (TR.pos(t + 49.0)[0] + WIN_DX + 0.5, 10.4))
    B.leap(t + 49.4, t + 50.2, (TR.pos(t + 50.2)[0] + WIN_DX + 0.5, 11.0 + WIN_DD + 0.02), height=1.2)
    B.carried_by(t + 50.2, t + 55.0, TR.c, dx=WIN_DX + 0.5, dD=WIN_DD + 0.02, h=WIN_H - 0.3)
    B.no_shadow(t + 50.2, t + 55.0)
    s.sfx(t + 50.2, 'squeak', 0.8)
    B.squash(t + 50.2, 0.85, 0.4)
    S(s, t + 50.2, ['penguin', 'polarbear'], 'medium')
    F(P, t + 50.6, 'laugh', 'happy', 'up')
    F(B, t + 50.6, 'grin', 'happy', 'up', 'notes', 1.6)
    TR.roll(t + 51.4, t + 55.0, -16.0, 11.0)
    s.sfx(t + 51.4, 'horn', 0.6)
    dip(s, TI - 0.2)


# ============================================================================= I: FESTIVAL ON THE PIER
def part_i(s, P, B, A, TR):
    t = TI
    s.music(t, 'carnival')
    # hot people waiting at the festival
    crowd = []
    for k, (x, D) in enumerate([(-9.0, 8.4), (-7.6, 9.2), (-6.0, 8.0), (-4.6, 8.8), (-10.6, 9.4), (-3.2, 8.2)]):
        e = person(s, x, D, t, t + 40.0, 980 + k, style='watch')
        e.emote(t + 0.4 + k * 0.3, t + 2.0 + k * 0.3, 'sweat')
        crowd.append(e)
    TR.at(t, 18.0, 11.4)
    TR.show(t, t + 40.0, 1)
    TR.roll(t, t + 5.0, 0.6, 11.4)
    s.sfx(t + 0.4, 'jingle', 0.6)
    s.shot_rect(t, -12.0, 6.0, 10.4, -0.3, 6.4)
    s.crowd_react(t + 4.0, t + 7.0, 'cheer')
    s.sfx(t + 4.4, 'cheer', 0.7)
    # everyone gets out: Pando serves, Pingo throws cones (juggler!) to the people
    A.teleport(t + 5.6, 2.6, 10.6)
    TR.show(t + 5.6, t + 40.0, 0)
    in_window(s, P, TR, t, t + 40.0)
    B.carried_by(t, t + 6.4, TR.c, dx=WIN_DX + 0.5, dD=WIN_DD + 0.02, h=WIN_H - 0.3)
    B.no_shadow(t, t + 6.4)
    hop_off(B, t + 6.4, (0.6 + WIN_DX + 0.5, 11.4 + WIN_DD + 0.02, WIN_H - 0.3), (-1.6, 10.2), dur=0.7)
    A.walk(t + 5.6, t + 6.8, (1.8, 9.4))
    A.face(t + 6.8, -0.8)
    S(s, t + 6.0, ['panda', 'penguin'], 'medium')
    A.gesture(t + 7.0, t + 12.0, 'offer')
    A.hold(t + 7.0, t + 12.0, 'ice_cream', 'R')
    for k, e in enumerate(crowd):
        tk = t + 8.0 + k * 0.7
        s.drop('ice_cream', tk, tk + 0.8, (0.6 + WIN_DX, 11.5, 1.7), (e.world_pos(tk)[0] + 0.3, e.world_pos(tk)[1], 1.2), arc=1.2, scale=1.8)
        e.hold(tk + 0.8, t + 40.0, 'ice_cream', 'R')
        e.emote(tk + 0.9, tk + 2.0, 'heart')
        s.sfx(tk, 'whoosh_up', 0.3)
        s.sfx(tk + 0.8, 'pop', 0.4)
    P.gesture(t + 8.0, t + 12.4, 'wave_both')
    F(P, t + 8.0, 'laugh', 'happy', 'up')
    S(s, t + 8.4, ['penguin'], 'medium')
    s.shot_rect(t + 10.6, -12.0, 2.0, 9.0, -0.3, 4.6)
    s.crowd_react(t + 12.0, t + 15.0, 'clap')
    S(s, t + 13.4, ['panda'], 'medium')
    F(A, t + 13.4, 'grin', 'happy', 'up', 'heart', 1.4)
    A.gesture(t + 13.6, t + 15.2, 'thumbs_up')
    # Pando turns round... Bobo has eaten a WHOLE PILE of ice cream! (big round belly, empty cones)
    S(s, t + 15.6, ['panda'], 'close')
    A.face(t + 15.6, -0.9)
    s.prop('cone_stack', t + 10.0, t + 40.0, -2.6, 10.0, scale=2.2, var=9)
    B.sit(t + 10.0, t + 26.0)
    B.hold(t + 10.0, t + 16.6, 'big_cone', 'R')
    B.gesture(t + 10.4, t + 16.6, 'eat')
    F(B, t + 10.4, 'chew', 'happy', 'up')
    s.sfx(t + 16.0, 'gulp', 1.4)
    s.sfx(t + 16.6, 'cymbal', 0.4)
    S(s, t + 16.4, ['polarbear'], 'medium')
    B.gesture(t + 16.8, t + 19.6, 'tummy')
    F(B, t + 16.8, 'smile', 'happy', None, 'heart', 1.4)
    s.sfx(t + 17.4, 'snore', 0.0)
    s.sfx(t + 17.4, 'boing', 0.4)
    S(s, t + 18.6, ['panda'], 'close')
    F(A, t + 18.6, 'wow', 'wide', 'up', '!', 1.0)
    # Pando faints
    A.fall(t + 19.6, 1.6)
    s.sfx(t + 19.8, 'thump', 0.9)
    F(A, t + 19.8, 'wavy', 'dizzy', None, 'stars', 2.0)
    s.crowd_react(t + 20.0, t + 23.0, 'laugh')
    s.sfx(t + 20.0, 'laugh', 0.6)
    S(s, t + 20.0, ['panda', 'polarbear'], 'full')
    # Pingo saved one GIANT cone for Pando - he wakes up at once
    hop_off(P, t + 22.0, (0.6 + WIN_DX, 11.4 + WIN_DD, WIN_H), (-0.6, 10.0), dur=0.7)
    P.hold(t + 22.4, t + 26.6, 'big_cone', 'R')
    P.walk(t + 22.8, t + 24.0, (0.8, 9.4))
    S(s, t + 23.0, ['penguin', 'panda'], 'medium')
    F(P, t + 23.0, 'grin', 'happy', 'up', 'heart', 1.2)
    A.jump(t + 24.6, 0.6, 0.6)
    F(A, t + 24.6, 'grin', 'wide', 'up', 'heart', 1.4)
    s.sfx(t + 24.6, 'sparkle', 0.8)
    # Bobo wants it too! He reaches... Pingo belly-slides between his legs... the cone flies up... lands on Bobo's head!
    B.walk(t + 26.0, t + 26.8, (-0.5, 9.6))
    B.gesture(t + 26.6, t + 27.6, 'reach')
    F(B, t + 26.6, 'tongue', 'wide', 'up')
    S(s, t + 26.4, ['polarbear', 'penguin'], 'medium')
    P.mode(t + 27.2, t + 28.6, 'bellyslide', dir=-1)
    P.slide(t + 27.2, t + 28.6, (-3.6, 9.5))
    s.sfx(t + 27.2, 'whoosh', 0.8)
    s.spin_drop('big_cone', t + 26.6, t + 28.6, (0.6, 9.3, 1.0), (-0.45, 9.55, 2.2), arc=1.6, scale=1.6, turns=1.5, rot0=0.0)
    s.sfx(t + 28.6, 'splat', 1.0)
    S(s, t + 28.8, ['polarbear'], 'close')
    F(B, t + 28.8, 'o', 'wide', 'up', '!', 1.0)
    s.crowd_react(t + 29.4, t + 33.0, 'laugh')
    s.sfx(t + 29.4, 'laugh', 0.8)
    # Bobo licks the ice cream running down his face - happy; everyone laughs
    F(B, t + 30.6, 'tongue', 'happy', 'up', 'heart', 1.6)
    S(s, t + 30.6, ['polarbear', 'penguin', 'panda'], 'full')
    for a in (A, P):
        a.laugh(t + 30.8, t + 33.0)
    A.gesture(t + 33.4, t + 35.0, 'pat')
    S(s, t + 34.0, ['panda', 'polarbear'], 'medium')
    s.caption(t + 36.0, t + 39.4, 'That night...')
    dip(s, TJ - 0.2)
    return crowd


# ============================================================================= J: NIGHT BEACH PARTY
def part_j(s, P, B, A, TR):
    t = TJ
    s.music(t, 'party')
    s.prop('icecream_truck', t, END, 7.0, 12.8, var=0)
    P.teleport(t, -1.6, 9.0)
    B.teleport(t, 1.4, 9.4)
    A.teleport(t, 4.2, 9.0)
    dancers = []
    for k, (x, D) in enumerate([(-9.0, 11.0), (-4.0, 11.6), (-1.0, 12.0), (2.6, 11.8), (9.6, 10.6), (11.4, 11.4)]):
        e = person(s, x, D, t, END, 990 + k, style='dance')
        dancers.append(e)
    s.shot_rect(t, -10.0, 10.0, 10.0, -0.3, 7.0)
    s.sfx(t + 1.6, 'firework', 0.6)
    s.sfx(t + 5.0, 'firework', 0.5)
    for a, st in ((P, 'hop'), (B, 'twist'), (A, 'bounce')):
        a.dance(t + 2.0, t + 37.0, st)
    for a in (P, B, A):
        F(a, t + 2.0, 'laugh', 'happy', 'up')
    shots = [(2.6, ['penguin', 'polarbear', 'panda'], 'full'), (5.2, ['penguin'], 'close'), (7.6, ['polarbear'], 'close'),
             (10.0, ['panda'], 'close'), (12.6, 'rect'), (15.2, ['penguin', 'polarbear'], 'medium'), (17.8, ['panda', 'polarbear'], 'medium'),
             (20.4, ['polarbear'], 'close'), (23.0, 'rect'), (25.6, ['penguin', 'polarbear', 'panda'], 'full')]
    for sh in shots:
        if sh[1] == 'rect':
            s.shot_rect(t + sh[0], -8.0, 8.0, 10.0, -0.3, 6.6, move=0.8)
        else:
            S(s, t + sh[0], sh[1], sh[2], 0.6)
    for k in range(6):
        s.sfx(t + 8.0 + k * 3.4, 'firework', 0.35)
    # the ice cream cone on Bobo's head keeps dripping (running gag) - he licks it
    F(B, t + 20.6, 'tongue', 'happy', 'up', 'heart', 1.2)
    # SUBSCRIBE pop-up while everybody dances
    s.subscribe(t + 6.0, 'polarbear')
    tE = t + 30.0
    s.shot_rect(tE - 1.6, -9.0, 9.0, 10.0, -0.4, 7.0, move=1.2)
    s.end_card(tE, tE + 6.4, 'The End', 'Teamwork saves the day - and share your ice cream!')
    s.subscribe_full(tE + 6.4, 'polarbear')


def hop_off(a, t, frm, to, dur=0.6):
    """jump down from a ride: frm=(x, D, h) where it sits, to=(x, D) where it lands"""
    a.teleport(t - 0.05, frm[0], frm[1])
    a.rise(t, t + dur, frm[2], 0.0)
    a.slide(t, t + dur, to)
    a.squash(t + dur, 0.82, 0.16)


# ============================================================================= build
def build():
    s = Story('The Runaway Ice Cream Truck', duration=END, seed=114, bpm=124)
    s.lighting = True
    hill_street(s, TA)
    pier(s, TA + 15.2, sky='sunset', seed=1420)
    hill_street(s, TA + 18.2, seed=1421)
    harbour(s, TB)
    hot_street(s, TC)
    hill_street(s, TD, seed=1422)
    metro_station(s, TE)
    metro_inside(s, TE2)
    mall_doors(s, TF)
    mall_inside(s, TF + 14.0)
    carwash_street(s, TG)
    pier(s, TH, sky='sunset')
    pier(s, TI, sky='sunset', festival=True, seed=1423)
    night_beach(s, TJ)

    P = s.add('penguin', x=-3.0, D=11.0)
    B = s.add('polarbear', x=-4.0, D=11.6)
    A = s.add('panda', x=-16.0, D=8.6)
    TR = Truck(s)

    # Bobo has the big ice cream cone stuck on his head from the festival to the end (payoff)
    s.on_actor('big_cone', TI + 28.6, END, B, dh=1.92, dx=0.05, scale=1.4, var=1)

    part_a(s, P, B, A, TR)
    part_b(s, P, B, A, TR)
    part_c(s, P, B, A, TR)
    part_d(s, P, B, A, TR)
    part_e(s, P, B, A, TR)
    P.hide(TE, TF + 14.0)
    part_e2(s, P, B, A, TR)
    s.subscribe(TE2 + 6.4, 'panda')          # mid-video pop-up (calm ride in the metro)
    part_f(s, P, B, A, TR)
    part_g(s, P, B, A, TR)
    part_h(s, P, B, A, TR)
    part_i(s, P, B, A, TR)
    part_j(s, P, B, A, TR)

    s.thumbnail(TA + 17.95, 'STOP THE TRUCK!', 'The Runaway Ice Cream Truck', rect=(-1.2, 8.2, 11.0, -0.2, 4.4))
    return s
