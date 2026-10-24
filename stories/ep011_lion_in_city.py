"""EP011 - Sheru in the City (A Lion in the City?!)  (~8:40)   CITY KIT

HOOK: Sheru the Lion snores in a jungle clearing... his mane wiggles... "YIP!" - a puppy pops out of his mane. Sheru
jumps into little Rabbit's arms. The puppy, Golu, is lost: his collar tag has a photo of a clock tower and a house with a
blue door and a red roof. Sheru puffs up his chest: he will take him home!
Railway: Sheru roars at a train - the train horn is louder, his mane puffs up and he falls over; Golu chases the train
(he chases EVERYTHING - running gag). They hide in a pumpkin truck to the city (Sheru hides his face behind a pumpkin).
Market street: people everywhere (background). A lion can't walk around like that - Rabbit takes a coat, hat and
sunglasses from a SALE rack (and leaves his carrot as payment). DISGUISE! Nobody notices the lion (running gag), but his
mane keeps POPPING out and lifting the hat (running gag). Golu chases pigeons into the fruit cart, oranges roll, the
three put them back. Zebra crossing: Sheru sniffs the stripes; Rabbit teaches red = wait, green = walk; Sheru dawdles,
the light turns red and he FREEZES in the middle of the road; the cars wait and honk; Rabbit pulls him across.
Park: Sheru reads a newspaper on a bench, a pigeon sits on his hat, mane pop; Golu runs around the fountain, Sheru
chases him and falls INTO the fountain (hat floats away, wet thin mane), shakes like a dog and soaks the others, the wind
dries his mane into a giant afro; Golu wears the hat over his eyes. Construction site: Golu runs over wet cement, Sheru
gets stuck, tug chain, POP! Rabbit on Sheru's shoulders spots the clock tower. Canal promenade: Golu grabs a balloon
from the balloon man, it lifts Rabbit up, Sheru pulls him down, the balloon flies away; they cross the bridge. Colony at
sunset: every house has a blue door (gag); Golu's ball rolls into the road, a car comes - Sheru steps into the road like
a traffic policeman, STOP, the car stops; Golu finds home (the house with the clock tower behind it); Mama Dog; she gives
Sheru a big bone (he doesn't know what to do with it). Night square: the signal is broken, cars honk, people can't
cross; Sheru (cap + whistle from Rabbit's pocket) stops the cars - people cross safely; the mane pops one last time and
the cap lands on Golu. Dance party.
Moral: A true hero learns the rules and helps others.
"""
import math
import random
from engine import *

TA = 0.0            # jungle clearing
TB = 48.0           # railway + country road
TC = TB + 40.0      # market street
TD = TC + 80.0      # park with fountain
TE = TD + 72.0      # construction site
TF = TE + 48.0      # canal promenade
TG = TF + 48.0      # colony at sunset
TH = TG + 104.0     # night square
TRUCK_DX = {'lion': -1.7, 'rabbit': -0.5, 'puppy': 0.35}
TRUCK_H = {'lion': 0.4, 'rabbit': 0.7, 'puppy': 0.75}

SKIN = [(244, 204, 170), (226, 180, 140), (196, 140, 100), (150, 100, 70), (250, 220, 196)]
SHIRT = [(220, 80, 70), (80, 150, 220), (250, 200, 60), (110, 190, 120), (200, 110, 200), (250, 140, 60), (90, 200, 200), (240, 240, 236)]
PANTS = [(60, 70, 110), (50, 50, 56), (140, 110, 80), (90, 110, 160), (110, 60, 60)]
HAIR = [(50, 34, 24), (30, 26, 24), (140, 90, 40), (220, 180, 90), (120, 120, 120)]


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


def dust(s, t0, t1, x, D, n=5, scale=2.0, h=0.0):
    for k in range(n):
        tk = t0 + (t1 - t0) * k / max(1, n - 1)
        s.prop('dust', tk, tk + 0.6, x + (k % 3 - 1) * 0.35, D - 0.1, h + 0.3 * (k % 2), scale=scale, var=k)


def splashes(s, a, t0, t1, every=0.45, scale=1.8, dh=0.2):
    t, k = t0, 0
    while t < t1:
        s.on_actor('splash', t, t + 0.35, a, dh=dh, scale=scale + 0.2 * (k % 2), var=k)
        s.sfx(t, 'splash', 0.3)
        t += every
        k += 1


def drips(s, a, t0, t1, dh=1.4, every=0.55):
    t, k = t0, 0
    while t < t1:
        s.on_actor('splash', t, t + 0.3, a, dh=dh, scale=0.8, var=k)
        t += every
        k += 1


def hop_off(a, t, frm, to, dur=0.6):
    """jump down from a ride: frm=(x, D, h) where it sits, to=(x, D) where it lands"""
    a.teleport(t - 0.05, frm[0], frm[1])
    a.rise(t, t + dur, frm[2], 0.0)
    a.slide(t, t + dur, to)
    a.squash(t + dur, 0.82, 0.16)


def bark(s, G, t, n=2, g=0.9):
    for k in range(n):
        s.sfx(t + k * 0.35, 'bark', g)
        G.squash(t + k * 0.35, 1.08, 0.2)


def walkers(s, t0, t1, lanes, seed, every=3.2, scene_end=None):
    """background people walking left/right along the given depth lanes (they never react to the animals)"""
    rng = random.Random(seed)
    end = scene_end or t1
    t = t0 + rng.uniform(0.0, 1.5)
    i = 0
    out = []
    while t < t1 - 1.0:
        D = lanes[i % len(lanes)]
        dr = 1 if (i + seed) % 2 == 0 else -1
        x0, x1 = -18.0 * dr, 18.0 * dr
        speed = rng.uniform(1.15, 1.6)
        dur = 36.0 / speed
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
        elif r < 0.4:
            e.hold(t, t + dur, 'newspaper', 'R')
        elif r < 0.48:
            e.hold(t, t + dur, 'balloon', 'L')
        out.append(e)
        t += every * rng.uniform(0.6, 1.3)
        i += 1
    return out


def car(s, t0, t1, D, x0, x1, var=0, stay=0.0):
    s.drop('car', t0, t1, (x0, D, 0.0), (x1, D, 0.0), var=(var % 6) + (10 if x1 < x0 else 0), stay=stay)


def traffic(s, t0, t1, seed, lanes=((10.6, 1), (12.0, -1)), every=4.0, gaps=()):
    """cars passing through on the lanes (skip any start time inside gaps=[(a, b)])"""
    rng = random.Random(seed)
    t = t0
    i = 0
    while t < t1:
        D, dr = lanes[i % len(lanes)]
        if not any(a - 3.0 <= t <= b for (a, b) in gaps):
            car(s, t, t + rng.uniform(2.6, 3.4), D, -22.0 * dr, 22.0 * dr, var=rng.randrange(6))
            if rng.random() < 0.25:
                s.sfx(t + 1.4, 'horn', 0.35)
        t += every * rng.uniform(0.5, 1.2)
        i += 1


# ============================================================================= locations
def jungle_clearing(s, t0):
    loc = s.location(t0, name='jungle clearing', sky='day', seed=701, mountains='green')
    loc.add('big_tree', x=4.6, D=13.2, rope=False)
    loc.add('tree', x=-8.6, D=12.6, fruit='mango')
    loc.add('bush', x=-4.6, D=11.6, h=1.1, wide=1.3, flowers=True)
    loc.add('bush', x=9.4, D=11.4, h=1.0, wide=1.2, flowers=True)
    loc.add('flowers', x=-3.0, D=8.4)
    loc.add('flowers', x=2.8, D=8.2)
    loc.add('fern', x=-6.4, D=2.6)
    loc.add('fern', x=6.2, D=2.8)
    loc.scatter_grass(50, avoid=[(4.6, 13.2, 1.6)])
    return loc


def railway(s, t0):
    loc = s.location(t0, name='railway + country road', sky='day', seed=702, mountains='rocky', far_style='pine')
    loc.add('rail', D=14.4)
    loc.add('train', D=14.4, passes=[(TB + 6.4, TB + 14.4, 1)])
    loc.add('road', D0=10.0, D1=11.6)
    loc.add('sign', x=8.6, D=9.2, text='CITY')
    loc.add('fence', x0=-16.0, x1=-6.0, D=12.6)
    loc.add('tree', x=-11.0, D=16.4, fruit=None)
    loc.add('tree', x=12.6, D=16.8, fruit=None)
    loc.add('bush', x=-8.4, D=9.0, h=0.9, wide=1.2, flowers=True)
    loc.add('flowers', x=4.4, D=8.0)
    loc.add('fern', x=-6.4, D=2.6)
    loc.add('fern', x=6.4, D=2.8)
    loc.scatter_grass(40, avoid=[(0, 11.0, 3.0)])
    loc.grass = [g for g in loc.grass if not 9.7 < g[1] < 15.4]
    return loc


def street(s, t0, night=False, name='market street', seed=703):
    loc = s.location(t0, name=name, sky='night' if night else 'day', ground='city', seed=seed, far_trees=False, fireflies=False)
    loc.add('skyline', D=44.0, night=night)
    return loc


def market(s, t0):
    loc = street(s, t0)
    for i, (x, w, h, aw, sign) in enumerate([(-16.0, 6.0, 11.0, (90, 180, 100), 'BOOKS'), (-9.6, 6.4, 10.0, (240, 80, 80), 'BAKERY'),
                                             (-3.0, 6.2, 13.0, (60, 140, 220), 'SHOES'), (3.4, 6.0, 9.0, (250, 190, 40), 'TOYS'),
                                             (9.8, 6.4, 12.0, (200, 110, 200), 'CAFE'), (16.4, 6.2, 10.0, (240, 140, 60), '')]):
        loc.add('building', x=x, D=17.4, w=w, h=h, c=i, awning=aw, sign=sign)
    loc.add('sidewalk', D0=12.8, D1=16.2)
    loc.add('road', D0=9.8, D1=12.8)
    loc.add('zebra', x=5.0, D0=9.8, D1=12.8, w=3.4)
    loc.add('sidewalk', D0=5.0, D1=9.8)
    loc.add('traffic_light', x=7.4, D=9.5, states=[(0.0, 'r'), (TC + 53.6, 'g'), (TC + 60.6, 'y'), (TC + 61.8, 'r')])
    loc.add('lamp_post', x=-6.8, D=13.4)
    loc.add('lamp_post', x=12.8, D=13.4)
    loc.add('bus_stop', x=-13.0, D=16.1)
    loc.add('clothes_rack', x=-4.6, D=9.4, taken=TC + 16.6)
    loc.add('fruit_cart', x=-0.4, D=9.3, spill=TC + 32.5, refill=TC + 40.6)
    loc.add('pigeons', x=1.8, D=7.9, n=6, fly=TC + 31.6)
    loc.add('flowers', x=-10.0, D=9.4)
    return loc


def park(s, t0):
    loc = s.location(t0, name='city park', sky='day', seed=704, far_trees=False, fireflies=False)
    loc.add('skyline', D=44.0)
    loc.add('path', points=[(-16.0, 14.2), (16.0, 14.2)], width=1.8)
    loc.add('fountain', x=0.6, D=11.6, r=2.2, rd=0.8)
    loc.add('bench', x=-6.0, D=12.8)
    loc.add('tree', x=-10.6, D=15.6, fruit=None)
    loc.add('tree', x=10.8, D=15.4, fruit='orange')
    loc.add('tree', x=4.8, D=17.6, fruit=None, scale=0.9)
    loc.add('lamp_post', x=-3.4, D=13.0)
    loc.add('lamp_post', x=6.2, D=13.0)
    loc.add('bush', x=8.6, D=10.8, h=1.0, wide=1.3, flowers=True)
    loc.add('bush', x=-11.4, D=11.2, h=1.0, wide=1.2, flowers=True)
    loc.add('flowers', x=-3.0, D=8.6)
    loc.add('flowers', x=4.2, D=8.4)
    loc.add('pigeons', x=3.6, D=9.4, n=4, fly=TD + 16.8, dir=-1)
    loc.add('fern', x=-6.4, D=2.6)
    loc.add('fern', x=6.4, D=2.8)
    loc.scatter_grass(40, avoid=[(0.6, 11.6, 3.0)])
    loc.grass = [g for g in loc.grass if not 13.2 < g[1] < 15.2]
    return loc


CEMENT = (0.0, 10.0)


def construction(s, t0):
    loc = s.location(t0, name='construction site', sky='day', ground='sand', seed=705, far_trees=False, fireflies=False)
    loc.add('skyline', D=46.0)
    loc.add('clock_tower', x=-3.0, D=32.0, h=12.0)
    loc.add('crane', x=8.0, D=24.0, h=14.0)
    loc.add('building', x=-12.0, D=19.0, w=7.0, h=7.0, col=(200, 196, 186))
    loc.add('cement', x=CEMENT[0], D=CEMENT[1], r=1.8, rd=0.55, prints=[(-1.6, 10.0), (-0.8, 10.05), (0.0, 9.95), (0.8, 10.05), (1.6, 9.95)],
            prints_t=TE + 5.4)
    loc.add('sign', x=-3.4, D=10.9, text='WET!')
    loc.add('bricks', x=6.4, D=12.0)
    loc.add('bricks', x=-9.0, D=12.4)
    loc.add('barrier', x=-6.0, D=11.6, w=2.4)
    loc.add('barrier', x=10.4, D=10.8, w=2.0)
    return loc


def canal(s, t0):
    loc = s.location(t0, name='canal promenade', sky='sunset', ground='city', seed=706, far_trees=False, fireflies=False)
    loc.add('skyline', D=44.0)
    loc.add('clock_tower', x=7.0, D=26.0, h=11.0)
    for i, (x, w, h) in enumerate([(-14.0, 6.0, 9.0), (-7.6, 6.4, 11.0), (14.4, 6.0, 8.0)]):
        loc.add('building', x=x, D=20.0, w=w, h=h, c=i + 2)
    loc.add('river', D0=11.0, D1=13.4, flow=0.8)
    loc.add('stone_bridge', x=8.4, D0=11.0, D1=13.4, width=1.8)
    loc.add('sidewalk', D0=5.0, D1=10.8)
    loc.add('sidewalk', D0=13.6, D1=17.0)
    loc.add('lamp_post', x=-4.0, D=10.4)
    loc.add('lamp_post', x=4.0, D=10.4)
    loc.add('bench', x=-9.4, D=10.2)
    return loc


def colony(s, t0):
    loc = s.location(t0, name='colony street', sky='sunset', ground='city', seed=707, far_trees=False, fireflies=False)
    loc.add('skyline', D=44.0)
    loc.add('clock_tower', x=9.6, D=24.0, h=11.0)
    loc.add('road', D0=9.8, D1=11.8)
    loc.add('sidewalk', D0=11.8, D1=13.4)
    loc.add('sidewalk', D0=5.0, D1=9.8)
    roofs = [(70, 140, 90), (90, 110, 200), (200, 140, 60), (196, 80, 64)]
    walls = [(240, 220, 180), (236, 200, 200), (210, 230, 210), (240, 220, 180)]
    for i, x in enumerate((-13.2, -6.6, 0.0, 9.6)):
        loc.add('house', x=x, D=15.0, w=4.4, col=walls[i], roof=roofs[i], door=(50, 110, 220), win=(110, 150, 200), number=i + 1)
    loc.add('tree', x=4.8, D=16.6, fruit=None, scale=0.9)
    loc.add('lamp_post', x=-10.0, D=13.0)
    loc.add('lamp_post', x=3.6, D=13.0)
    loc.add('flowers', x=-3.4, D=13.0)
    return loc


def square(s, t0):
    loc = street(s, t0, night=True, name='night square', seed=708)
    loc.add('clock_tower', x=0.0, D=21.0, h=10.0, night=True, hour=8.0)
    for i, (x, w, h) in enumerate([(-13.0, 7.0, 12.0), (-7.4, 4.0, 9.0), (8.0, 5.0, 10.0), (14.0, 7.0, 13.0)]):
        loc.add('building', x=x, D=19.4, w=w, h=h, c=i + 1, night=True, awning=SHIRT[i])
    loc.add('sidewalk', D0=12.8, D1=17.0, night=True)
    loc.add('road', D0=9.8, D1=12.8, night=True)
    loc.add('zebra', x=-1.0, D0=9.8, D1=12.8, w=3.4)
    loc.add('sidewalk', D0=5.0, D1=9.8, night=True)
    loc.add('traffic_light', x=-3.6, D=9.5, states=[(0.0, 'y'), (TH + 0.6, 'r'), (TH + 1.2, 'y'), (TH + 1.8, 'r'), (TH + 2.4, 'y'),
                                                  (TH + 3.0, 'r'), (TH + 3.6, 'y'), (TH + 4.2, 'r'), (TH + 4.8, 'y'), (TH + 5.4, 'r'),
                                                  (TH + 6.0, 'y'), (TH + 6.6, 'r'), (TH + 7.2, 'y'), (TH + 7.8, 'r'), (TH + 8.4, 'y')])
    loc.add('lamp_post', x=-8.0, D=13.2, night=True)
    loc.add('lamp_post', x=6.0, D=13.2, night=True)
    loc.add('lights', points=[(-11.0, 16.4), (-4.0, 16.8), (4.0, 16.8), (11.0, 16.4)], glow=0.3)
    return loc


# ============================================================================= A: jungle clearing (hook)
def part_a(s, L, R, G):
    t = TA
    s.music(t, 'sleepy', 0.7)
    S(s, t, ['lion', 'rabbit'], 'medium', dy=-0.25)
    L.sleep(t, t + 2.7)
    s.sfx(t + 0.3, 'snore', 0.8)
    L.sp['mane_puff'] = [(t + 0.9, t + 1.2), (t + 1.6, t + 1.95)]
    s.sfx(t + 0.9, 'rustle', 0.8)
    s.sfx(t + 1.6, 'rustle', 0.8)
    s.title_card(t + 0.4, t + 3.4, 'Jungle Tales', 'Sheru in the City')
    R.sit(t, t + 2.9)
    R.hold(t, t + 3.1, 'book', 'R')
    R.gesture(t, t + 2.8, 'offer', hand='R')
    F(R, t, 'smile', 'open', 'neutral', look=(0.0, 0.3))
    # YIP! a puppy pops out of the mane
    G.hide(0.0, t + 2.25)
    G.teleport(t + 2.2, 0.62, 9.75)
    G.rise(t + 2.25, t + 2.55, 0.4, 0.72)
    F(G, t + 2.3, 'grin', 'happy', 'up')
    bark(s, G, t + 2.3, 1, 1.1)
    S(s, t + 2.3, ['lion'], 'close', dy=-0.2)
    F(L, t + 2.8, 'wow', 'wide', 'up', '!', 1.0)
    L.jump(t + 2.8, 0.6, 0.45)
    s.sfx(t + 2.8, 'boing', 1.0)
    # ...right into Rabbit's arms!
    L.carried_by(t + 3.3, t + 6.4, R, dx=0.0, dD=0.12, h=0.55)
    L.gesture(t + 3.3, t + 6.4, 'hug')
    F(L, t + 3.4, 'o', 'wide', 'sad', 'sweat', 1.6)
    R.gesture(t + 3.3, t + 6.4, 'carry')
    R.mode(t + 3.5, t + 6.4, 'tremble')
    R.squash(t + 3.4, 0.8, 0.4)
    F(R, t + 3.4, 'wavy', 'wide', 'up')
    s.sfx(t + 3.4, 'thump', 0.8)
    s.drop('book', t + 3.1, t + 3.6, (-1.9, 9.2, 0.6), (-1.5, 8.9, 0.0), stay=TB - 4.0, scale=1.4)
    G.rise(t + 3.0, t + 3.4, 0.72, 0.0)
    G.slide(t + 3.0, t + 3.4, (0.8, 9.3))
    G.fall(t + 3.4, 1.4)
    s.shot_rect(t + 3.4, -4.4, 2.6, 9.4, -0.3, 3.0)
    S(s, t + 4.8, ['rabbit'], 'medium')
    # down again, the puppy licks Sheru's face
    hop_off(L, t + 6.4, (-2.2, 9.32, 0.55), (-1.2, 9.5))
    G.run(t + 7.0, t + 8.0, (-0.4, 9.2))
    F(G, t + 7.0, 'tongue', 'happy', 'up')
    S(s, t + 6.6, ['lion', 'puppy'], 'medium')
    G.jump(t + 8.1, 0.7, 0.5)
    for k in range(3):
        L.squash(t + 8.4 + k * 0.4, 0.94, 0.2)
        s.sfx(t + 8.4 + k * 0.4, 'pop', 0.4)
    F(L, t + 8.4, 'flat', 'closed', 'angry')
    S(s, t + 8.4, ['lion'], 'close')
    L.laugh(t + 9.8, t + 11.6)
    s.sfx(t + 9.9, 'laugh', 0.8)
    F(L, t + 11.6, 'grin', 'happy', 'up')
    G.dance(t + 10.0, t + 11.6, 'hop')
    S(s, t + 10.2, ['lion', 'puppy'], 'medium')
    # the tag on the collar - a photo of home
    R.look_at(t + 11.8, t + 14.0, 'puppy')
    F(R, t + 11.8, 'o', 'open', 'up', '?', 1.0)
    R.walk(t + 12.2, t + 13.2, (-0.9, 9.0))
    R.gesture(t + 13.2, t + 13.9, 'reach', at='puppy', hand='R')
    S(s, t + 12.2, ['rabbit', 'puppy'], 'medium')
    R.hold(t + 13.8, t + 22.0, 'photo', 'R')
    R.gesture(t + 14.0, t + 21.6, 'hold_up', hand='R')
    F(R, t + 14.0, 'o', 'wide', 'up')
    s.shot_rect(t + 14.6, -1.5, 0.4, 9.0, 0.5, 1.7)
    s.sfx(t + 14.6, 'ding', 0.6)
    L.walk(t + 14.4, t + 15.2, (-1.8, 9.4))
    L.look_at(t + 15.4, t + 18.0, (-0.6, 9.0, 1.2))
    S(s, t + 17.0, ['lion', 'rabbit'], 'medium')
    # Golu misses his mum
    s.music(t + 18.6, 'sad', 0.8)
    G.cry(t + 18.6, t + 21.4)
    s.sfx(t + 18.8, 'aww', 0.9)
    S(s, t + 18.6, ['puppy'], 'close')
    # Sheru will take him home!
    s.music(t + 21.6, 'happy')
    F(L, t + 21.6, 'grin', 'open', 'angry', 'idea', 1.2)
    s.sfx(t + 21.6, 'ding', 0.8)
    L.squash(t + 22.0, 1.12, 0.7)
    L.gesture(t + 22.2, t + 23.6, 'brush_shoulders')
    S(s, t + 21.6, ['lion'], 'medium')
    L.gesture(t + 23.8, t + 25.0, 'thumbs_up')
    L.walk(t + 25.0, t + 25.8, (-0.6, 9.4))
    L.gesture(t + 25.8, t + 27.0, 'pat', hand='R')
    F(G, t + 26.0, 'grin', 'happy', 'up', 'heart', 1.0)
    S(s, t + 25.0, ['lion', 'puppy'], 'medium')
    G.jump(t + 27.0, 0.5, 0.45)
    bark(s, G, t + 27.0)
    L.gesture(t + 27.6, t + 28.8, 'point', at='right', hand='R')
    R.nod(t + 27.8, t + 28.8)
    # off they go... and Golu chases a butterfly (he chases EVERYTHING)
    s.music(t + 29.0, 'adventure')
    L.walk(t + 29.0, t + 31.2, (2.6, 9.6))
    R.hop(t + 29.2, t + 31.0, (1.6, 9.1))
    s.drop('butterfly', t + 29.4, t + 35.0, (6.0, 9.4, 1.4), (-10.0, 9.6, 1.8), scale=1.6)
    s.drop('butterfly', t + 35.0, t + 37.0, (-10.0, 9.6, 1.8), (-14.0, 10.0, 3.0), scale=1.6, var=1)
    G.look_at(t + 29.4, t + 30.2, (4.0, 9.4, 1.4))
    G.run(t + 30.2, t + 33.4, (-7.6, 9.4))
    bark(s, G, t + 30.2, 3)
    s.shot_rect(t + 29.4, -7.0, 4.0, 9.4, -0.3, 3.2, move=0.6)
    L.face(t + 31.4, -0.6)
    F(L, t + 31.4, 'o', 'open', 'up', '?', 1.0)
    S(s, t + 31.6, ['lion'], 'medium')
    R.gesture(t + 32.0, t + 33.2, 'facepalm')
    L.run(t + 33.0, t + 35.0, (-6.6, 9.6))
    S(s, t + 33.4, ['lion', 'puppy'], 'full', 0.6)
    G.carried_by(t + 35.2, TB, L, dx=0.36, dD=-0.12, h=0.42)
    L.gesture(t + 35.2, TB, 'carry')
    s.sfx(t + 35.2, 'boing', 0.6)
    F(G, t + 35.4, 'tongue', 'happy', 'up')
    S(s, t + 35.6, ['lion'], 'medium')
    L.walk(t + 36.6, t + 44.0, (12.0, 9.6))
    R.hop(t + 37.0, t + 43.6, (11.0, 9.1))
    S(s, t + 36.6, ['lion', 'rabbit'], 'full', 1.0)
    F(L, t + 39.0, 'laugh', 'happy', 'up')
    s.sfx(t + 39.2, 'giggle', 0.7)
    S(s, t + 41.0, ['lion'], 'full', 1.0)
    dip(s, TB)


# ============================================================================= B: railway, train, pumpkin truck
def part_b(s, L, R, G, TRK):
    t = TB
    L.teleport(t, -12.6, 8.8)
    R.teleport(t, -13.4, 8.4)
    G.teleport(t, -12.0, 8.6)
    s.music(t, 'adventure')
    L.walk(t + 0.2, t + 4.0, (-3.0, 8.8))
    R.hop(t + 0.4, t + 3.8, (-1.6, 8.4))
    G.run(t + 0.3, t + 3.2, (-0.2, 8.6))
    s.shot_rect(t, -10.0, 9.0, 11.6, -0.3, 5.0)
    S(s, t + 2.6, ['lion', 'puppy'], 'full', 0.6)
    # a train is coming!
    s.sfx(t + 5.0, 'train_horn', 0.5)
    for a in (L, R, G):
        a.look_at(t + 5.0, t + 15.0, (-6.0, 14.4, 2.0))
        F(a, t + 5.2, 'o', 'wide', 'up', '!', 1.0)
    S(s, t + 5.0, ['lion'], 'medium')
    for k in range(3):
        s.sfx(t + 6.4 + k * 2.6, 'chug', 0.9)
    s.shot_rect(t + 6.4, -10.0, 10.0, 12.6, -0.3, 5.4)
    # Sheru roars at the train... the train horn is LOUDER
    L.squash(t + 8.4, 1.12, 0.5)
    F(L, t + 8.4, 'laugh', 'angry', 'angry')
    s.sfx(t + 8.6, 'small_roar', 1.0)
    S(s, t + 8.4, ['lion'], 'medium')
    s.sfx(t + 9.6, 'train_horn', 1.5)
    s.shake(t + 9.6, 6, 0.5)
    L.sp['mane_puff'] = L.sp.get('mane_puff', []) + [(t + 9.7, t + 11.4)]
    F(L, t + 9.7, 'wow', 'wide', 'up')
    L.fall(t + 10.0, 1.8)
    S(s, t + 9.8, ['lion'], 'close')
    # Golu chases the train, Rabbit holds him by the tail
    G.run(t + 10.4, t + 12.0, (5.0, 9.0))
    bark(s, G, t + 10.4, 3, 1.0)
    R.run(t + 10.8, t + 12.2, (4.2, 8.7))
    G.mode(t + 12.2, t + 14.6, 'pull', side=1)
    R.mode(t + 12.3, t + 14.6, 'pull', side=1)
    F(R, t + 12.3, 'wavy', 'closed', 'angry')
    S(s, t + 11.8, ['rabbit', 'puppy'], 'medium')
    s.sfx(t + 13.0, 'creak', 0.6)
    S(s, t + 14.6, ['lion'], 'close')
    F(L, t + 14.8, 'innocent', 'open', 'up', 'sweat', 1.4)
    s.sfx(t + 15.0, 'giggle', 0.7)
    G.walk(t + 15.0, t + 16.4, (3.6, 8.8))
    # Rabbit sees the pumpkin truck going to the city
    F(R, t + 16.6, 'grin', 'open', 'up', 'idea', 1.2)
    s.sfx(t + 16.6, 'ding', 0.8)
    R.gesture(t + 16.8, t + 18.4, 'point', at=(3.0, 10.7, 1.0), hand='L')
    S(s, t + 16.6, ['rabbit'], 'medium')
    s.shot_rect(t + 18.0, -1.0, 10.4, 10.6, -0.3, 3.6)
    s.music(t + 19.6, 'sneaky')
    L.tiptoe(t + 19.6, t + 22.2, (1.3, 9.5))
    R.tiptoe(t + 19.8, t + 22.0, (2.5, 9.4))
    G.tiptoe(t + 19.8, t + 21.6, (3.3, 9.3))
    for a in (L, R, G):
        F(a, t + 19.6, 'smirk', 'open', 'sly')
    S(s, t + 19.6, ['lion', 'rabbit'], 'full', 0.6)
    # hop into the truck bed
    for a, tk in ((G, 22.4), (R, 23.0), (L, 23.6)):
        x = 3.0 + TRUCK_DX[a.name]
        a.leap(t + tk, t + tk + 0.7, (x, 10.82), height=1.3)
        a.carried_by(t + tk + 0.7, TC + 4.6, TRK, dx=TRUCK_DX[a.name], dD=0.12, h=TRUCK_H[a.name])
        s.sfx(t + tk + 0.7, 'thump', 0.6)
    s.shot_rect(t + 22.2, -0.6, 6.4, 10.6, -0.3, 3.4)
    # Sheru hides his face behind a pumpkin
    L.hold(t + 25.0, t + 32.0, 'pumpkin', 'R')
    L.gesture(t + 25.0, t + 32.0, 'cover_mouth', hand='R')
    F(L, t + 25.0, 'smirk', 'open', 'sly')
    S(s, t + 25.0, ['lion'], 'close')
    s.sfx(t + 26.6, 'horn', 0.6)
    s.sfx(t + 27.0, 'rumble', 0.8)
    TRK.slide(t + 27.4, t + 36.0, (24.0, 10.7))
    S(s, t + 27.4, ['lion', 'puppy'], 'medium', 1.0)
    F(G, t + 28.0, 'tongue', 'happy', 'up')
    F(R, t + 28.0, 'grin', 'happy', 'up')
    s.music(t + 28.0, 'happy')
    s.shot_rect(t + 31.0, 2.0, 18.0, 10.8, -0.3, 6.0, move=2.0)
    dip(s, TC)


# ============================================================================= C: market street
def part_c(s, L, R, G, TRK):
    t = TC
    TRK.teleport(t, -26.0, 11.3)
    TRK.slide(t + 0.0, t + 4.2, (-10.0, 11.3))
    s.music(t, 'city')
    s.shot_rect(t, -16.0, 10.0, 12.0, -0.3, 9.0)
    s.sfx(t + 0.6, 'horn', 0.5)
    s.sfx(t + 0.0, 'rumble', 0.6)
    S(s, t + 3.0, ['lion', 'rabbit'], 'full', 0.6)
    # jump off
    for a, tk, to in ((G, 4.6, (-8.4, 8.8)), (R, 5.0, (-9.4, 8.5)), (L, 5.4, (-10.6, 9.0))):
        hop_off(a, t + tk, (-10.0 + TRUCK_DX[a.name], 11.42, TRUCK_H[a.name]), to)
    L.face(t + 5.0, 0.0)
    TRK.slide(t + 7.0, t + 12.0, (26.0, 11.3))
    s.sfx(t + 7.0, 'horn', 0.5)
    # wow, the city!
    for a in (L, R, G):
        F(a, t + 6.4, 'wow', 'wide', 'up', '!', 1.2)
        a.look_at(t + 6.4, t + 9.0, (0.0, 17.0, 6.0))
    s.shot_rect(t + 6.2, -13.0, -6.0, 9.0, -0.3, 3.4)
    S(s, t + 8.2, ['lion'], 'close')
    F(L, t + 8.2, 'grin', 'heart', 'up')
    S(s, t + 9.6, ['puppy'], 'close')
    F(G, t + 9.6, 'tongue', 'happy', 'up')
    # Sheru waves at the people... nobody notices a LION
    L.gesture(t + 10.8, t + 12.4, 'wave_both')
    F(L, t + 10.8, 'grin', 'happy', 'up')
    s.shot_rect(t + 10.8, -14.0, -4.0, 12.0, -0.3, 4.4)
    R.walk(t + 12.4, t + 13.2, (-9.8, 8.6))
    R.gesture(t + 12.6, t + 14.0, 'stop')
    R.shake_head(t + 12.8, t + 14.0)
    F(R, t + 12.6, 'frown', 'wide', 'angry')
    S(s, t + 12.6, ['rabbit', 'lion'], 'medium')
    F(R, t + 14.2, 'grin', 'open', 'up', 'idea', 1.2)
    s.sfx(t + 14.2, 'ding', 0.8)
    R.gesture(t + 14.2, t + 15.2, 'point', at=(-4.6, 9.4, 1.0), hand='R')
    # the SALE rack: hat, coat, sunglasses... Rabbit pays with his carrot
    R.hop(t + 15.2, t + 16.2, (-5.0, 8.8))
    R.gesture(t + 16.2, t + 16.8, 'reach', at=(-4.6, 9.4, 1.0), hand='R')
    R.hold(t + 16.6, t + 20.6, 'hat', 'R')
    R.hold(t + 16.6, t + 20.6, 'sunglasses', 'L')
    S(s, t + 15.2, ['rabbit'], 'medium')
    R.gesture(t + 17.2, t + 18.0, 'offer', hand='L')
    s.prop('carrot', t + 17.8, TD, -3.3, 9.39, 0.6, scale=1.3)
    s.sfx(t + 17.8, 'pop', 0.6)
    F(R, t + 17.8, 'smile', 'happy', 'up')
    s.shot_rect(t + 17.2, -6.2, -2.8, 9.2, -0.2, 2.4)
    R.hop(t + 18.8, t + 20.0, (-9.6, 8.6))
    S(s, t + 18.8, ['rabbit', 'lion'], 'medium')
    # whirlwind dress-up!
    L.spin(t + 20.4, t + 22.0, 3)
    R.jump(t + 20.4, 0.6, 0.4)
    R.jump(t + 21.1, 0.6, 0.4)
    dust(s, t + 20.4, t + 22.0, -10.6, 9.0, n=6, scale=2.4, h=0.6)
    for tk in (20.5, 21.0, 21.5):
        s.sfx(t + tk, 'whoosh', 0.7)
    s.sfx(t + 21.4, 'zip', 0.7)
    L.sp['disguise'] = [(t + 21.0, TD + 22.9)]
    s.sfx(t + 22.2, 'tada', 0.9)
    L.gesture(t + 22.2, t + 23.8, 'hips')
    F(L, t + 22.2, 'smirk', 'open', 'sly')
    L.emote(t + 22.2, t + 23.4, 'sparkle')
    S(s, t + 22.2, ['lion'], 'close')
    R.gesture(t + 22.6, t + 23.8, 'thumbs_up')
    # cat-walk... the people don't notice at all
    s.music(t + 24.0, 'city')
    L.walk(t + 24.0, t + 27.0, (-6.6, 8.8))
    R.hop(t + 24.2, t + 27.0, (-5.4, 8.4))
    G.run(t + 24.4, t + 26.6, (-4.2, 8.6))
    s.shot_rect(t + 24.0, -13.0, -2.0, 11.0, -0.3, 4.6, move=1.0)
    # mane POP #1 - the hat flies up, Rabbit pats it down
    L.gesture(t + 27.0, t + 28.4, 'brush_shoulders')
    s.sfx(t + 27.2, 'tweet', 0.6)
    L.sp['mane_pop'] = [(t + 28.0, t + 28.9)]
    s.sfx(t + 28.0, 'boing', 1.0)
    F(L, t + 28.0, 'wow', 'wide', 'up')
    R.jump(t + 28.3, 0.7, 0.5)
    R.gesture(t + 28.4, t + 29.0, 'pat', hand='L')
    s.sfx(t + 28.9, 'pop', 0.7)
    S(s, t + 27.4, ['lion', 'rabbit'], 'medium')
    S(s, t + 29.2, ['lion'], 'close')
    F(L, t + 29.2, 'innocent', 'open', 'up', 'sweat', 1.2)
    # Golu chases the pigeons... BONK into the fruit cart
    G.look_at(t + 30.4, t + 31.6, (1.8, 7.9, 0.2))
    F(G, t + 30.4, 'grin', 'wide', 'up', '!', 0.8)
    S(s, t + 30.4, ['puppy'], 'full')
    G.run(t + 31.2, t + 32.4, (-0.2, 8.5))
    bark(s, G, t + 31.2, 2)
    s.sfx(t + 31.6, 'flutter', 1.0)
    s.shot_rect(t + 31.4, -3.6, 5.0, 8.6, -0.3, 4.4)
    G.squash(t + 32.4, 0.75, 0.3)
    s.sfx(t + 32.4, 'bonk', 1.0)
    G.fall(t + 32.5, 1.4)
    oranges = [(-2.6, 7.6), (-1.4, 7.0), (0.6, 7.4), (1.8, 7.9), (-0.6, 6.7)]
    for k, (ox, oD) in enumerate(oranges):
        s.roll('orange', t + 32.5 + k * 0.1, t + 33.8 + k * 0.1, [(-0.6 + k * 0.2, 9.1), (ox, oD)], scale=1.6, radius=0.07, bounce=0.1,
               stay=[3.4, 5.0, 6.4, 3.6, 5.6][k])
        s.sfx(t + 32.6 + k * 0.15, 'boing', 0.3)
    s.shot_rect(t + 32.6, -4.0, 3.0, 8.4, -0.3, 3.2)
    # everybody picks them up
    L.walk(t + 34.0, t + 35.4, (-2.4, 7.9))
    L.gesture(t + 35.4, t + 36.2, 'reach', at=(-2.6, 7.6, 0.1), hand='L')
    L.hold(t + 36.0, t + 40.4, 'orange', 'L')
    L.walk(t + 36.4, t + 37.2, (-1.4, 7.4))
    L.gesture(t + 37.2, t + 38.0, 'reach', at=(-0.6, 6.7, 0.1), hand='R')
    L.hold(t + 37.8, t + 40.4, 'orange', 'R')
    R.hop(t + 34.2, t + 35.4, (1.6, 7.3))
    R.gesture(t + 35.6, t + 36.4, 'reach', at=(0.6, 7.4, 0.1), hand='L')
    R.hold(t + 36.2, t + 40.4, 'orange', 'L')
    G.walk(t + 34.4, t + 35.6, (1.6, 8.2))
    s.on_actor('orange', t + 36.2, t + 40.4, G, dh=0.55, dx=0.0, scale=1.4)
    F(G, t + 36.2, 'innocent', 'happy', 'up')
    S(s, t + 35.0, ['lion'], 'medium')
    S(s, t + 36.8, ['rabbit', 'puppy'], 'medium')
    S(s, t + 38.2, ['puppy'], 'close')
    L.walk(t + 38.4, t + 39.6, (-0.8, 8.5))
    R.hop(t + 38.4, t + 39.6, (0.4, 8.4))
    G.walk(t + 38.4, t + 39.6, (1.0, 8.6))
    for a in (L, R):
        a.gesture(t + 39.8, t + 40.6, 'offer')
    s.sfx(t + 40.6, 'sparkle', 0.6)
    s.shot_rect(t + 39.6, -3.4, 2.8, 8.8, -0.3, 3.4)
    L.gesture(t + 41.0, t + 42.2, 'pat', hand='R')
    F(G, t + 41.0, 'grin', 'happy', 'up', 'heart', 1.0)
    S(s, t + 41.0, ['lion', 'puppy'], 'medium')
    # the zebra crossing
    L.walk(t + 42.6, t + 45.4, (3.3, 9.3))
    R.hop(t + 42.8, t + 45.0, (4.4, 9.2))
    G.run(t + 43.0, t + 44.6, (5.4, 9.0))
    S(s, t + 42.6, ['lion', 'rabbit'], 'full', 0.6)
    F(L, t + 45.6, 'o', 'wide', 'up', '?', 1.2)
    L.look_at(t + 45.6, t + 49.4, (4.6, 10.8, 0.0))
    s.shot_rect(t + 45.6, 1.0, 9.0, 11.0, -0.3, 3.2)
    # stripes... a ZEBRA? sniff sniff
    L.squash(t + 47.0, 0.86, 2.0)
    L.gesture(t + 47.0, t + 49.2, 'reach', at=(4.6, 10.4, 0.0), hand='R')
    for k in range(4):
        s.sfx(t + 47.2 + k * 0.45, 'pop', 0.35)
    F(L, t + 47.0, 'grin', 'open', 'sly')
    S(s, t + 47.0, ['lion'], 'medium')
    R.mode(t + 48.6, t + 49.8, 'pull', side=-1)
    F(R, t + 48.6, 'wow', 'wide', 'angry')
    L.slide(t + 49.0, t + 49.6, (2.8, 9.0))
    s.sfx(t + 49.2, 'horn', 0.9)
    car(s, t + 48.4, t + 51.0, 10.6, -22.0, 22.0, var=0)
    s.shot_rect(t + 48.6, -1.0, 8.4, 10.6, -0.3, 3.4)
    # Rabbit teaches: red = wait, green = walk
    R.gesture(t + 51.0, t + 52.4, 'point', at=(7.4, 9.5, 3.3), hand='R')
    s.shot_rect(t + 51.0, 5.6, 9.2, 9.5, 1.4, 4.4)
    R.gesture(t + 52.4, t + 53.6, 'stop')
    F(R, t + 52.4, 'flat', 'open', 'angry')
    S(s, t + 52.4, ['rabbit'], 'medium')
    s.shot_rect(t + 53.6, 5.6, 9.2, 9.5, 1.4, 4.4)
    s.sfx(t + 53.8, 'ding', 0.7)
    # cars stop at the crossing and wait
    car(s, t + 51.6, t + 54.2, 10.6, -22.0, 1.2, var=1, stay=14.6)
    car(s, t + 52.0, t + 54.4, 12.0, 22.0, 8.8, var=2, stay=14.4)
    R.gesture(t + 54.6, t + 55.8, 'come_here', hand='R')
    F(R, t + 54.6, 'grin', 'happy', 'up')
    S(s, t + 54.6, ['rabbit', 'lion'], 'medium')
    R.hop(t + 55.6, t + 58.4, (4.4, 13.6))
    G.run(t + 55.6, t + 57.4, (5.4, 13.4))
    L.walk(t + 55.8, t + 58.2, (4.8, 11.2))
    s.shot_rect(t + 56.0, -1.0, 11.0, 11.4, -0.3, 4.2)
    # ...but Sheru stops in the middle to sniff the stripes again
    L.squash(t + 58.4, 0.86, 2.4)
    L.gesture(t + 58.4, t + 60.8, 'reach', at=(5.0, 11.6, 0.0), hand='L')
    F(L, t + 58.4, 'grin', 'happy', 'sly')
    S(s, t + 58.4, ['lion'], 'medium')
    s.shot_rect(t + 60.4, 5.6, 9.2, 9.5, 1.4, 4.4)
    # RED! He freezes like a statue in the middle of the road
    L.gesture(t + 62.0, t + 66.0, 'hold_up', hand='R')
    L.mode(t + 62.0, t + 66.0, 'tremble')
    F(L, t + 62.0, 'flat', 'wide', 'neutral', '!', 1.0)
    s.sfx(t + 62.0, 'stamp', 0.8)
    S(s, t + 62.2, ['lion'], 'close')
    s.sfx(t + 63.2, 'horn', 0.8)
    s.sfx(t + 63.9, 'horn', 0.9)
    s.shot_rect(t + 63.2, -1.0, 11.0, 11.2, -0.3, 4.2)
    R.gesture(t + 63.6, t + 64.6, 'facepalm')
    R.run(t + 64.6, t + 65.4, (5.8, 11.3))
    R.mode(t + 65.6, t + 67.6, 'pull', side=1)
    L.slide(t + 65.8, t + 67.6, (5.0, 13.4))
    R.slide(t + 65.8, t + 67.6, (6.0, 13.6))
    F(R, t + 65.6, 'wavy', 'closed', 'angry')
    S(s, t + 65.6, ['lion', 'rabbit'], 'medium')
    car(s, t + 68.6, t + 71.4, 10.6, 1.2, 24.0, var=1)
    car(s, t + 68.8, t + 71.6, 12.0, 8.8, -24.0, var=2)
    s.shot_rect(t + 68.0, -2.0, 11.0, 12.0, -0.3, 4.0)
    S(s, t + 69.6, ['lion'], 'close')
    F(L, t + 69.6, 'innocent', 'happy', 'up', 'sweat', 1.2)
    s.sfx(t + 69.8, 'giggle', 0.8)
    G.dance(t + 69.6, t + 71.4, 'hop')
    traffic(s, t + 72.0, t + 80.0, 31)
    L.walk(t + 71.6, t + 78.0, (5.4, 13.0), (16.0, 13.0))
    R.hop(t + 71.8, t + 77.6, (6.4, 13.1), (15.0, 13.1))
    G.run(t + 72.0, t + 76.0, (6.0, 12.95), (16.0, 12.95))
    S(s, t + 71.6, ['lion', 'rabbit'], 'full', 1.0)
    S(s, t + 75.0, ['lion'], 'full', 1.0)
    dip(s, TD)


# ============================================================================= D: park with fountain
FOUNT = (0.6, 11.6)


def part_d(s, L, R, G):
    t = TD
    L.teleport(t, -14.0, 12.2)
    R.teleport(t, -14.6, 11.8)
    G.teleport(t, -13.6, 11.4)
    s.music(t, 'happy')
    s.shot_rect(t, -12.0, 10.0, 12.6, -0.3, 6.0)
    L.walk(t + 0.2, t + 5.0, (-6.0, 12.25))
    R.hop(t + 0.4, t + 4.8, (-3.8, 11.8))
    G.run(t + 0.6, t + 3.6, (-1.8, 10.2))
    S(s, t + 2.6, ['lion'], 'full', 0.6)
    # Sheru reads the newspaper on the bench like a real gentleman
    L.sit(t + 5.4, t + 15.4)
    L.hold(t + 5.6, t + 15.4, 'newspaper', 'R')
    L.gesture(t + 5.6, t + 15.4, 'offer', hand='R')
    F(L, t + 5.6, 'smirk', 'open', 'sly')
    S(s, t + 5.6, ['lion'], 'medium')
    R.sit(t + 5.6, t + 15.6)
    F(R, t + 6.4, 'smile', 'happy', 'up')
    S(s, t + 7.6, ['rabbit'], 'medium')
    # a pigeon lands on his hat... peck peck... POP!
    s.drop('pigeon', t + 9.0, t + 10.0, (-2.0, 12.0, 4.0), (-6.0, 12.2, 1.45), scale=1.6, var=1)
    s.sfx(t + 9.0, 'flutter', 0.7)
    s.on_actor('pigeon', t + 10.0, t + 13.4, L, dh=1.45, dx=0.05, scale=1.6)
    S(s, t + 9.4, ['lion'], 'close', dy=-0.2)
    for k in range(3):
        s.sfx(t + 10.8 + k * 0.5, 'knock', 0.5)
        L.squash(t + 10.8 + k * 0.5, 0.97, 0.15)
    F(L, t + 10.8, 'flat', 'open', 'angry', 'anger', 1.4)
    L.look_at(t + 10.8, t + 13.2, (-6.0, 12.2, 3.0))
    L.sp['mane_pop'] = L.sp['mane_pop'] + [(t + 13.4, t + 14.4)]
    s.sfx(t + 13.4, 'boing', 1.0)
    s.drop('pigeon', t + 13.4, t + 15.0, (-5.95, 12.17, 1.6), (2.0, 12.0, 7.0), scale=1.6, var=1)
    s.sfx(t + 13.5, 'flutter', 0.9)
    F(L, t + 13.4, 'wow', 'wide', 'up')
    s.shot_rect(t + 13.4, -9.0, 0.0, 12.2, -0.3, 4.6)
    R.laugh(t + 14.0, t + 15.6)
    s.sfx(t + 14.0, 'giggle', 0.8)
    # Golu chases pigeons round and round the fountain... Sheru chases Golu
    s.sfx(t + 16.8, 'flutter', 1.0)
    G.run(t + 16.4, t + 19.0, (-2.8, 11.0), (-2.2, 10.2), (1.0, 10.0))
    bark(s, G, t + 16.6, 3)
    F(G, t + 16.4, 'grin', 'wide', 'up')
    s.shot_rect(t + 16.4, -6.0, 6.0, 11.4, -0.3, 4.4)
    L.walk(t + 16.0, t + 16.4, (-5.6, 12.0))
    L.run(t + 17.4, t + 20.4, (-3.0, 11.0), (-2.4, 10.2))
    F(L, t + 17.4, 'frown', 'wide', 'angry')
    G.run(t + 19.2, t + 21.4, (3.6, 10.6), (3.6, 12.6))
    S(s, t + 18.8, ['lion', 'puppy'], 'full', 0.6)
    # Sheru trips on the rim... SPLASH into the fountain!
    L.ok_water = [(t + 20.6, t + 31.6)]
    L.leap(t + 20.6, t + 21.4, (FOUNT[0] - 0.4, FOUNT[1] - 0.1), height=0.9)
    L.spin(t + 20.6, t + 21.4, 1)
    F(L, t + 20.6, 'wow', 'wide', 'up')
    s.sfx(t + 21.4, 'splash', 1.3)
    s.shake(t + 21.4, 6, 0.4)
    for k in range(5):
        s.prop('splash', t + 21.4 + k * 0.12, t + 21.9 + k * 0.12, FOUNT[0] - 0.4 + (k - 2) * 0.5, FOUNT[1] - 0.2, 0.6 + 0.3 * (k % 2), scale=2.6, var=k)
    L.mode(t + 21.4, t + 30.2, 'swim')
    s.float_item('hat', t + 22.9, t + 30.0, (FOUNT[0] - 0.4, FOUNT[1] - 0.1), (FOUNT[0] + 1.2, FOUNT[1] + 0.2), scale=1.5, stay=16.8)
    s.shot_rect(t + 21.0, -3.6, 4.8, 11.6, -0.3, 3.8)
    L.sp['mane_wet'] = [(t + 22.9, t + 37.4)]
    drips(s, L, t + 23.0, t + 36.0, dh=1.6)
    F(L, t + 23.4, 'frown', 'closed', 'sad')
    S(s, t + 23.6, ['lion'], 'close')
    # Golu and Rabbit laugh (the people still don't notice anything)
    G.laugh(t + 24.6, t + 27.0)
    R.walk(t + 23.6, t + 25.0, (-1.8, 10.0))
    R.laugh(t + 25.2, t + 27.4)
    s.sfx(t + 24.8, 'laugh', 0.9)
    S(s, t + 24.6, ['rabbit', 'puppy'], 'medium')
    S(s, t + 27.4, ['lion'], 'medium')
    F(L, t + 27.4, 'flat', 'open', 'angry')
    L.walk(t + 30.2, t + 31.4, (FOUNT[0] - 0.2, 9.8))
    L.jump(t + 30.2, 0.4, 0.4)
    s.sfx(t + 30.3, 'splash', 0.7)
    L.shiver(t + 31.6, t + 33.0)
    s.sfx(t + 31.8, 'buzz', 0.4)
    S(s, t + 31.4, ['lion'], 'medium')
    # he shakes like a dog... and soaks everybody
    L.spin(t + 33.4, t + 34.6, 3)
    s.sfx(t + 33.4, 'whoosh', 0.8)
    for k in range(6):
        s.on_actor('splash', t + 33.5 + k * 0.18, t + 33.9 + k * 0.18, L, dh=1.0, dx=(-1.0 if k % 2 else 1.0), scale=2.2, var=k)
    for a in (R, G):
        F(a, t + 33.8, 'wow', 'closed', 'angry')
        drips(s, a, t + 34.0, t + 38.0, dh=0.9)
    s.sfx(t + 33.9, 'splash', 0.8)
    s.shot_rect(t + 33.4, -3.6, 3.0, 10.0, -0.3, 3.2)
    G.spin(t + 35.4, t + 36.4, 3)
    s.sfx(t + 35.4, 'whoosh', 0.6)
    s.on_actor('splash', t + 35.5, t + 36.2, G, dh=0.5, scale=1.6)
    S(s, t + 35.4, ['puppy'], 'medium')
    # a gust of wind dries the mane... into a GIANT afro!
    s.sfx(t + 37.0, 'whoosh', 1.2)
    s.sfx(t + 37.4, 'whoosh_up', 0.8)
    L.sp['mane_puff'] = L.sp.get('mane_puff', []) + [(t + 37.4, t + 50.0)]
    F(L, t + 37.6, 'o', 'wide', 'up', '!', 1.0)
    S(s, t + 37.4, ['lion'], 'close')
    R.fall(t + 39.0, 2.0)
    s.sfx(t + 39.0, 'laugh', 1.0)
    G.laugh(t + 39.0, t + 41.4)
    S(s, t + 39.0, ['rabbit', 'puppy'], 'medium')
    S(s, t + 41.2, ['lion'], 'medium')
    L.gesture(t + 41.4, t + 42.8, 'shrug')
    F(L, t + 41.4, 'grin', 'happy', 'up')
    L.laugh(t + 43.0, t + 44.6)
    s.sfx(t + 43.0, 'laugh', 0.7)
    # the hat floats to the edge - Sheru puts it on Golu... way too big!
    L.walk(t + 45.0, t + 46.2, (1.6, 10.0))
    L.gesture(t + 46.2, t + 47.0, 'reach', at=(FOUNT[0] + 1.2, FOUNT[1] + 0.2, 0.1), hand='R')
    L.hold(t + 46.8, t + 48.6, 'hat', 'R')
    s.sfx(t + 46.8, 'splash', 0.4)
    S(s, t + 45.0, ['lion'], 'full', 0.4)
    G.run(t + 46.4, t + 47.6, (2.6, 9.6))
    L.gesture(t + 47.8, t + 48.6, 'offer', hand='R')
    s.on_actor('hat', t + 48.6, t + 52.0, G, dh=0.88, scale=1.9)
    s.sfx(t + 48.6, 'pop', 0.7)
    S(s, t + 48.4, ['puppy'], 'close')
    F(G, t + 48.8, 'o', 'closed', 'up')
    # Golu can't see! He bumps into Rabbit
    G.walk(t + 50.0, t + 51.6, (0.4, 9.4))
    R.walk(t + 49.0, t + 50.4, (-0.6, 9.4))
    s.sfx(t + 51.6, 'bonk', 0.8)
    G.squash(t + 51.6, 0.8, 0.3)
    R.fall(t + 51.7, 1.4)
    G.fall(t + 51.7, 1.4)
    s.shot_rect(t + 49.8, -2.6, 3.6, 9.6, -0.3, 3.0)
    s.drop('hat', t + 52.0, t + 52.6, (0.4, 9.37, 0.88), (0.9, 9.2, 0.0), stay=6.0, scale=1.9)
    S(s, t + 53.4, ['lion'], 'medium')
    L.laugh(t + 53.4, t + 55.0)
    s.sfx(t + 53.6, 'giggle', 0.8)
    # sniff, sniff - Golu knows the way!
    G.look_at(t + 55.6, t + 57.6, (16.0, 12.0, 0.5))
    F(G, t + 55.6, 'grin', 'wide', 'up', 'idea', 1.0)
    bark(s, G, t + 56.0, 2)
    S(s, t + 55.6, ['puppy'], 'medium')
    s.music(t + 57.6, 'adventure')
    G.run(t + 57.8, t + 62.0, (16.0, 10.4))
    L.run(t + 58.2, t + 64.0, (16.0, 10.0))
    R.run(t + 58.4, t + 63.6, (16.0, 9.6))
    S(s, t + 58.2, ['lion', 'rabbit'], 'full', 0.8)
    S(s, t + 61.0, ['lion'], 'full', 0.8)
    S(s, t + 64.0, ['lion'], 'full', 0.8)
    dip(s, TE)


# ============================================================================= E: construction site
def part_e(s, L, R, G):
    t = TE
    L.teleport(t, -14.0, 9.4)
    R.teleport(t, -14.8, 8.8)
    G.teleport(t, -13.2, 10.0)
    s.music(t, 'adventure')
    s.shot_rect(t, -11.0, 10.0, 12.0, -0.3, 8.0)
    G.run(t + 0.2, t + 3.6, (-2.4, 10.0))
    L.walk(t + 0.4, t + 4.4, (-4.6, 9.6))
    R.hop(t + 0.6, t + 4.4, (-5.6, 8.8))
    S(s, t + 2.6, ['lion', 'rabbit'], 'full', 0.6)
    # Golu runs straight across the WET cement (paw prints!)
    G.run(t + 4.2, t + 5.6, (2.6, 10.0))
    for k in range(4):
        s.sfx(t + 4.3 + k * 0.3, 'squelch', 0.35)
    bark(s, G, t + 6.0, 2)
    s.shot_rect(t + 4.2, -4.0, 4.0, 10.0, -0.3, 2.8)
    G.face(t + 6.0, -0.6)
    # Rabbit points at the sign and goes around... Sheru doesn't look
    R.gesture(t + 7.0, t + 8.4, 'point', at=(-3.4, 10.9, 1.2), hand='R')
    F(R, t + 7.0, 'flat', 'open', 'up')
    S(s, t + 7.0, ['rabbit'], 'medium')
    R.hop(t + 8.6, t + 11.4, (-1.0, 8.6), (2.2, 8.6), (3.2, 9.4))
    L.walk(t + 8.8, t + 10.4, (-0.6, 10.0))
    F(L, t + 8.8, 'smirk', 'open', 'sly')
    S(s, t + 9.0, ['lion'], 'full', 0.4)
    # SQUELCH... stuck!
    s.sfx(t + 10.4, 'squelch', 1.0)
    L.squash(t + 10.4, 0.88, 0.4)
    F(L, t + 10.6, 'wow', 'wide', 'up', '!', 1.0)
    L.mode(t + 10.8, t + 13.0, 'tremble')
    for tk in (11.2, 12.0, 12.8):
        L.squash(t + tk, 1.08, 0.3)
        s.sfx(t + tk, 'squelch', 0.7)
    S(s, t + 10.6, ['lion'], 'close')
    F(L, t + 12.0, 'frown', 'closed', 'angry')
    # tug chain: Rabbit pulls Sheru, Golu pulls Rabbit
    R.hop(t + 13.0, t + 13.8, (2.0, 10.0))
    G.walk(t + 13.0, t + 14.0, (2.9, 10.0))
    R.mode(t + 14.2, t + 18.0, 'pull', side=1)
    G.mode(t + 14.4, t + 18.0, 'pull', side=1)
    L.mode(t + 14.2, t + 18.0, 'pull', side=-1)
    for a in (L, R, G):
        F(a, t + 14.2, 'wavy', 'closed', 'angry')
    s.shot_rect(t + 14.0, -2.0, 4.4, 10.0, -0.3, 2.8)
    for tk in (15.0, 16.0, 17.0):
        s.sfx(t + tk, 'creak', 0.8)
    S(s, t + 16.0, ['lion'], 'close')
    # POP! Sheru flies out - everybody tumbles
    s.sfx(t + 18.0, 'pop', 1.3)
    s.sfx(t + 18.0, 'squelch', 1.0)
    L.leap(t + 18.0, t + 18.9, (4.0, 9.6), height=1.2)
    L.spin(t + 18.0, t + 18.9, 1)
    R.slide(t + 18.1, t + 18.5, (2.6, 9.3))
    G.slide(t + 18.1, t + 18.5, (5.6, 9.7))
    R.fall(t + 18.5, 1.8)
    G.fall(t + 18.5, 1.8)
    L.fall(t + 18.9, 1.8)
    s.sfx(t + 18.9, 'thump', 1.0)
    s.shake(t + 18.9, 6, 0.4)
    s.shot_rect(t + 18.0, -2.0, 6.6, 10.0, -0.3, 3.4)
    # big lion footprints next to the little puppy prints
    s.prop('dust', t + 18.9, t + 19.6, 4.0, 9.6, 0.2, scale=2.2)
    S(s, t + 21.0, ['lion'], 'close')
    F(L, t + 21.0, 'laugh', 'happy', 'up')
    L.laugh(t + 21.2, t + 23.0)
    s.sfx(t + 21.4, 'laugh', 0.8)
    S(s, t + 23.0, ['rabbit', 'puppy'], 'medium')
    R.laugh(t + 23.0, t + 24.6)
    G.laugh(t + 23.0, t + 24.6)
    # where to now? Rabbit climbs on Sheru's shoulders and looks around
    R.gesture(t + 25.0, t + 26.4, 'think')
    R.emote(t + 25.0, t + 26.4, '?')
    S(s, t + 25.0, ['rabbit'], 'medium')
    R.hop(t + 26.4, t + 27.2, (3.6, 9.5))
    R.carried_by(t + 27.4, t + 38.6, L, dx=0.0, dD=0.05, h=1.9)
    s.sfx(t + 27.4, 'boing', 0.6)
    S(s, t + 27.4, ['lion'], 'full')
    R.gesture(t + 28.6, t + 30.4, 'think')
    R.look_at(t + 28.6, t + 33.0, (-3.0, 32.0, 10.0))
    s.shot_rect(t + 30.4, -7.0, 6.0, 13.0, 0.0, 10.0)
    s.sfx(t + 31.0, 'ding', 0.9)
    F(R, t + 31.0, 'wow', 'wide', 'up', '!', 1.2)
    R.gesture(t + 31.6, t + 33.6, 'point', at=(-3.0, 32.0, 10.0), hand='L')
    S(s, t + 32.6, ['rabbit'], 'close')
    R.hold(t + 34.0, t + 37.0, 'photo', 'R')
    R.gesture(t + 34.0, t + 37.0, 'hold_up', hand='R')
    F(R, t + 34.0, 'grin', 'happy', 'up')
    s.shot_rect(t + 34.2, 2.6, 5.0, 9.5, 1.6, 3.8)
    S(s, t + 36.0, ['lion'], 'medium')
    F(L, t + 36.0, 'grin', 'open', 'up')
    L.nod(t + 36.2, t + 37.4)
    G.jump(t + 36.4, 0.5, 0.4)
    bark(s, G, t + 36.4, 2)
    s.music(t + 37.6, 'adventure')
    hop_off(R, t + 38.6, (4.0, 9.65, 1.9), (5.2, 9.2))
    L.walk(t + 39.2, t + 44.6, (16.0, 9.6))
    R.hop(t + 39.4, t + 44.4, (16.0, 9.2))
    G.run(t + 38.8, t + 43.0, (16.0, 10.0))
    S(s, t + 38.6, ['lion', 'rabbit'], 'full', 0.8)
    S(s, t + 42.0, ['lion'], 'full', 0.8)
    dip(s, TF)


# ============================================================================= F: canal promenade at sunset
def part_f(s, L, R, G, BM):
    t = TF
    L.teleport(t, -14.6, 9.0)
    R.teleport(t, -15.2, 8.4)
    G.teleport(t, -13.8, 8.8)
    s.music(t, 'happy')
    s.shot_rect(t, -12.0, 10.0, 12.0, -0.3, 8.0)
    L.walk(t + 0.2, t + 4.6, (-6.0, 9.0))
    R.hop(t + 0.4, t + 4.2, (-7.4, 8.4))
    G.run(t + 0.4, t + 3.6, (-3.0, 8.8))
    S(s, t + 2.6, ['lion', 'puppy'], 'full', 0.6)
    # the balloon man - Golu grabs one balloon
    G.look_at(t + 4.0, t + 6.0, (1.8, 9.6, 1.6))
    F(G, t + 4.0, 'grin', 'wide', 'up', 'heart', 1.0)
    s.shot_rect(t + 4.0, -4.0, 4.0, 9.6, -0.3, 3.6)
    G.run(t + 6.0, t + 7.0, (0.6, 9.0))
    G.jump(t + 7.0, 0.5, 0.4)
    G.gesture(t + 7.0, t + 7.6, 'reach', at=(1.6, 9.4, 1.6), hand='R')
    G.hold(t + 7.4, t + 9.6, 'balloon', 'R')
    s.sfx(t + 7.4, 'pop', 0.5)
    bark(s, G, t + 8.0, 1)
    S(s, t + 7.0, ['puppy'], 'medium')
    # it pulls him up! Rabbit grabs it... and floats away instead
    G.rise(t + 8.4, t + 9.4, 0.0, 0.6)
    F(G, t + 8.4, 'wow', 'wide', 'up')
    R.run(t + 7.6, t + 9.2, (0.0, 8.8))
    R.gesture(t + 9.2, t + 9.8, 'reach', at='puppy', hand='R')
    G.rise(t + 9.6, t + 10.0, 0.6, 0.0)
    G.squash(t + 10.0, 0.8, 0.2)
    R.gesture(t + 9.8, t + 21.0, 'hold_up', hand='R')
    R.rise(t + 10.2, t + 13.0, 0.0, 1.6)
    R.slide(t + 10.2, t + 13.0, (1.2, 9.0))
    R.mode(t + 10.4, t + 14.6, 'float')
    F(R, t + 10.4, 'wow', 'wide', 'up', 'sweat', 1.6)
    s.sfx(t + 10.4, 'whoosh_up', 0.8)
    s.shot_rect(t + 10.2, -2.4, 4.0, 9.0, -0.3, 4.6)
    S(s, t + 12.2, ['rabbit'], 'close')
    # Sheru jumps and grabs Rabbit's feet
    L.run(t + 12.6, t + 14.0, (1.1, 8.95))
    L.jump(t + 14.0, 0.6, 0.5)
    L.gesture(t + 14.2, t + 16.6, 'hold_up')
    R.rise(t + 14.6, t + 16.6, 1.6, 0.0)
    s.sfx(t + 14.4, 'boing', 0.7)
    F(L, t + 14.2, 'frown', 'closed', 'angry')
    S(s, t + 14.0, ['lion', 'rabbit'], 'medium')
    # the balloon slips away into the sunset sky
    R.gesture(t + 17.0, t + 17.6, 'arms_up')
    s.drop('balloon', t + 17.0, t + 22.0, (1.4, 8.95, 2.2), (6.0, 11.0, 12.0), scale=1.2, var=0)
    R.hold(t + 9.6, t + 17.0, 'balloon', 'R')
    for a in (L, R, G):
        a.look_at(t + 17.2, t + 21.0, (5.0, 11.0, 9.0))
        F(a, t + 17.4, 'o', 'open', 'sad')
    s.sfx(t + 18.0, 'aww', 0.8)
    s.shot_rect(t + 17.4, -2.0, 9.0, 10.0, -0.3, 8.0, move=1.4)
    S(s, t + 20.4, ['puppy'], 'close')
    F(G, t + 20.4, 'frown', 'cry', 'sad')
    # the balloon man gives Golu a new one (people are kind!)
    BM.gesture(t + 22.0, t + 23.4, 'offer', hand='L')
    G.walk(t + 22.4, t + 23.4, (1.0, 9.2))
    G.hold(t + 23.4, TG, 'balloon', 'R')
    F(G, t + 23.6, 'grin', 'happy', 'up', 'heart', 1.4)
    s.sfx(t + 23.6, 'sparkle', 0.7)
    s.shot_rect(t + 22.0, -1.0, 3.6, 9.6, -0.3, 3.0)
    L.gesture(t + 24.6, t + 25.8, 'wave', hand='R')
    R.gesture(t + 24.6, t + 25.8, 'wave', hand='R')
    S(s, t + 24.6, ['lion', 'rabbit'], 'medium')
    # over the bridge
    s.music(t + 26.6, 'adventure')
    L.walk(t + 26.6, t + 29.6, (8.2, 10.6))
    R.hop(t + 26.8, t + 29.4, (7.6, 10.4))
    G.run(t + 27.0, t + 29.0, (8.8, 10.4))
    S(s, t + 26.6, ['lion', 'rabbit'], 'full', 0.8)
    L.walk(t + 29.8, t + 33.6, (8.2, 14.0))
    R.hop(t + 29.8, t + 33.4, (7.8, 13.9))
    G.walk(t + 30.0, t + 33.0, (8.8, 13.8))
    s.shot_rect(t + 29.8, 3.0, 13.6, 12.0, -0.3, 4.6)
    # Golu leans over the rail to wave at the fish... Sheru holds his tail
    s.drop('fish', t + 31.2, t + 32.4, (6.0, 12.4, 0.0), (7.0, 12.4, 0.0), arc=1.2, scale=1.6)
    s.sfx(t + 31.2, 'splash', 0.6)
    s.sfx(t + 32.4, 'splash', 0.6)
    F(G, t + 31.4, 'wow', 'wide', 'up', '!', 1.0)
    L.walk(t + 33.8, t + 45.0, (16.0, 14.4))
    R.hop(t + 34.0, t + 44.6, (16.0, 14.2))
    G.run(t + 34.0, t + 44.0, (16.0, 14.4))
    S(s, t + 34.0, ['lion', 'rabbit'], 'full', 0.8)
    # the clock tower is close now!
    s.shot_rect(t + 37.4, 2.0, 12.0, 20.0, 2.0, 15.0)
    s.sfx(t + 37.6, 'bell_big', 0.5)
    s.sfx(t + 39.2, 'bell_big', 0.4)
    for a in (L, R, G):
        F(a, t + 40.0, 'grin', 'wide', 'up', '!', 1.0)
    S(s, t + 40.0, ['lion', 'puppy'], 'full', 0.8)
    s.caption(t + 41.0, t + 44.4, 'Almost home...')
    dip(s, TG)


# ============================================================================= G: colony at sunset - home!
HOME = (9.6, 15.0)


def part_g(s, L, R, G, MD):
    t = TG
    L.teleport(t, -15.0, 8.8)
    R.teleport(t, -15.6, 8.3)
    G.teleport(t, -14.4, 8.6)
    s.music(t, 'happy')
    s.shot_rect(t, -14.0, 12.0, 13.0, -0.3, 6.0)
    L.walk(t + 0.2, t + 4.4, (-8.0, 8.8))
    R.hop(t + 0.4, t + 4.2, (-9.0, 8.3))
    G.run(t + 0.6, t + 3.8, (-6.4, 8.6))
    S(s, t + 2.8, ['lion', 'puppy'], 'full', 0.6)
    # the photo: red roof + blue door. But EVERY door is blue!
    R.hold(t + 4.6, t + 9.6, 'photo', 'R')
    R.gesture(t + 4.6, t + 9.6, 'hold_up', hand='R')
    S(s, t + 4.6, ['rabbit'], 'medium')
    s.shot_rect(t + 6.2, -14.0, 3.0, 15.0, -0.3, 5.0, move=1.6)
    for a in (L, R, G):
        a.look_at(t + 6.2, t + 9.6, (-4.0, 15.0, 1.0))
    s.sfx(t + 8.4, 'fail', 0.7)
    S(s, t + 9.0, ['lion'], 'close')
    F(L, t + 9.0, 'o', 'wide', 'up', '?', 1.4)
    L.gesture(t + 9.6, t + 11.0, 'scratch', hand='L')
    S(s, t + 10.8, ['puppy'], 'medium')
    G.shake_head(t + 10.8, t + 12.0)
    F(G, t + 10.8, 'frown', 'open', 'sad')
    # Golu's ball rolls out of a gate onto the road... and he chases it
    s.music(t + 12.4, 'tension', 0.8)
    s.roll('ball', t + 12.4, t + 15.6, [(-3.0, 13.6), (-1.6, 12.4), (0.4, 10.6)], scale=1.6, radius=0.13, stay=6.0)
    s.sfx(t + 12.4, 'boing', 0.5)
    F(G, t + 13.0, 'grin', 'wide', 'up', '!', 1.0)
    G.look_at(t + 12.6, t + 14.2, (-1.6, 12.4, 0.2))
    s.shot_rect(t + 12.4, -6.0, 3.0, 11.4, -0.3, 3.6)
    G.run(t + 14.4, t + 16.4, (0.0, 10.7))
    bark(s, G, t + 14.6, 2)
    # a CAR is coming!
    car(s, t + 15.0, t + 18.4, 10.6, 24.0, 3.8, var=3, stay=8.6)
    s.sfx(t + 16.0, 'horn', 1.1)
    s.sfx(t + 16.6, 'horn', 1.1)
    F(R, t + 16.0, 'wow', 'wide', 'up', '!', 1.0)
    R.gesture(t + 16.2, t + 17.4, 'cover_eyes')
    S(s, t + 16.0, ['rabbit'], 'medium')
    # Sheru jumps into the road: STOP!
    L.leap(t + 16.4, t + 17.2, (1.0, 10.3), height=0.9)
    L.gesture(t + 17.2, t + 20.2, 'stop', hand='R')
    L.squash(t + 17.2, 1.12, 0.5)
    F(L, t + 17.2, 'frown', 'angry', 'angry')
    s.sfx(t + 17.4, 'whistle', 0.4)
    s.sfx(t + 17.6, 'slide_down', 0.9)
    s.shake(t + 18.4, 5, 0.3)
    s.shot_rect(t + 17.2, -1.4, 6.6, 10.6, -0.3, 3.4)
    S(s, t + 18.6, ['lion'], 'close')
    # phew... Rabbit grabs Golu and the ball, back to the pavement
    R.run(t + 18.6, t + 19.6, (0.6, 10.2))
    R.gesture(t + 19.6, t + 22.0, 'hug')
    G.carried_by(t + 19.8, t + 22.2, R, dx=0.0, dD=-0.12, h=0.35)
    R.walk(t + 20.2, t + 22.0, (0.4, 9.0))
    L.walk(t + 20.4, t + 22.0, (1.6, 9.2))
    s.music(t + 20.4, 'happy', 0.8)
    S(s, t + 20.0, ['rabbit', 'lion'], 'medium')
    # the driver waves thank you, the car drives on
    car(s, t + 27.0, t + 29.6, 10.6, 3.8, -24.0, var=3)
    s.sfx(t + 26.8, 'horn', 0.4)
    L.gesture(t + 22.4, t + 24.0, 'thumbs_up')
    F(L, t + 22.4, 'grin', 'happy', 'up')
    S(s, t + 22.4, ['lion'], 'medium')
    hop_off(G, t + 22.2, (0.4, 8.88, 0.35), (-0.4, 8.8))
    L.gesture(t + 24.4, t + 26.4, 'pat', hand='L')
    G.nod(t + 24.6, t + 26.0)
    F(G, t + 24.6, 'innocent', 'open', 'sad')
    S(s, t + 24.4, ['lion', 'puppy'], 'medium')
    s.shot_rect(t + 26.8, -4.0, 6.0, 10.6, -0.3, 3.4)
    # sniff sniff... Golu smells HOME - and sees the clock tower above the red roof
    G.look_at(t + 30.0, t + 34.0, (9.6, 24.0, 10.0))
    F(G, t + 30.0, 'wow', 'wide', 'up', '!', 1.2)
    s.sfx(t + 30.0, 'ding', 0.9)
    S(s, t + 30.0, ['puppy'], 'close')
    s.shot_rect(t + 31.4, 4.0, 15.0, 15.0, -0.3, 13.0)
    s.sfx(t + 31.6, 'bell_big', 0.4)
    bark(s, G, t + 33.4, 3, 1.1)
    # cross the road properly this time - look left, look right
    for a in (L, R, G):
        a.walk(t + 34.0, t + 35.4, (a.track.pos(t + 34.0)[0] + 2.4, 9.4))
    for k, tr in enumerate((-0.8, 0.8, -0.8)):
        for a in (L, R, G):
            a.face(t + 35.6 + k * 0.6, tr)
    for a in (L, R, G):
        a.face(t + 37.4, 0.0)
    S(s, t + 35.6, ['lion', 'rabbit'], 'medium')
    L.walk(t + 37.6, t + 40.4, (6.4, 12.6))
    R.hop(t + 37.8, t + 40.4, (5.2, 12.4))
    G.run(t + 37.8, t + 39.6, (8.8, 12.6))
    s.shot_rect(t + 37.6, 0.0, 12.0, 12.0, -0.3, 5.0)
    G.run(t + 40.0, t + 41.4, (HOME[0] - 0.2, HOME[1] - 1.5))
    bark(s, G, t + 41.6, 3, 1.2)
    S(s, t + 41.6, ['puppy'], 'full')
    # the door opens: MAMA!
    MD.walk(t + 43.0, t + 44.4, (HOME[0] + 0.3, HOME[1] - 1.2))
    F(MD, t + 44.2, 'wow', 'wide', 'up', '!', 1.0)
    s.sfx(t + 44.4, 'woof', 1.0)
    S(s, t + 44.0, ['mamadog'], 'medium')
    G.jump(t + 45.0, 0.6, 0.45)
    G.gesture(t + 45.6, t + 50.0, 'hug')
    MD.gesture(t + 45.6, t + 50.0, 'hug')
    G.walk(t + 45.4, t + 45.8, (HOME[0] - 0.2, HOME[1] - 1.35))
    for a in (G, MD):
        F(a, t + 45.6, 'smile', 'closed', 'up')
        a.emote(t + 46.0, t + 49.6, 'heart')
    s.music(t + 45.6, 'sleepy', 0.8)
    s.sfx(t + 45.8, 'aww', 1.0)
    s.shot_rect(t + 45.6, 7.6, 11.6, 13.6, -0.3, 2.4)
    S(s, t + 48.0, ['mamadog'], 'close')
    # Golu points at his heroes
    G.gesture(t + 50.4, t + 51.8, 'point', at='lion', hand='L')
    MD.look_at(t + 50.4, t + 53.0, 'lion')
    F(MD, t + 51.0, 'wow', 'wide', 'up', '!', 1.0)
    S(s, t + 50.4, ['puppy', 'mamadog'], 'medium')
    S(s, t + 52.0, ['lion'], 'medium')
    L.gesture(t + 52.2, t + 53.6, 'wave', hand='R')
    F(L, t + 52.2, 'grin', 'happy', 'up')
    # Mama Dog hugs Sheru and Rabbit
    s.music(t + 54.0, 'happy')
    L.walk(t + 53.8, t + 55.0, (8.0, 13.2))
    R.hop(t + 53.8, t + 55.0, (6.8, 13.0))
    MD.walk(t + 54.4, t + 55.6, (8.8, 13.6))
    MD.gesture(t + 55.6, t + 58.0, 'hug')
    L.gesture(t + 55.6, t + 58.0, 'hug')
    F(L, t + 55.8, 'innocent', 'happy', 'up', 'heart', 1.4)
    s.sfx(t + 56.0, 'aww', 0.7)
    s.shot_rect(t + 55.4, 5.0, 11.6, 13.2, -0.3, 2.6)
    # a THANK YOU gift: a giant bone!
    MD.hold(t + 58.6, t + 60.6, 'bone', 'R')
    MD.gesture(t + 58.6, t + 60.6, 'offer', hand='R')
    s.sfx(t + 58.8, 'tada', 0.7)
    S(s, t + 58.6, ['mamadog', 'lion'], 'medium')
    L.gesture(t + 60.8, t + 62.6, 'hold_up', hand='L')
    F(L, t + 60.8, 'o', 'wide', 'up', '?', 1.4)
    S(s, t + 60.8, ['lion'], 'close')
    # he tries a bite... CRUNCH... ouch, his teeth!
    L.gesture(t + 63.0, t + 64.0, 'eat')
    s.sfx(t + 63.6, 'crunch', 0.9)
    s.sfx(t + 63.8, 'bonk', 0.6)
    F(L, t + 63.8, 'wavy', 'dizzy', 'up', 'stars', 1.6)
    L.mode(t + 63.8, t + 65.2, 'tremble')
    S(s, t + 63.0, ['lion'], 'close')
    R.laugh(t + 65.0, t + 67.0)
    MD.laugh(t + 65.0, t + 67.0)
    s.sfx(t + 65.0, 'laugh', 0.8)
    S(s, t + 65.0, ['rabbit', 'mamadog'], 'medium')
    # ...and gives the bone to Golu, who LOVES it
    L.gesture(t + 67.2, t + 68.4, 'offer', hand='L')
    G.walk(t + 66.8, t + 67.8, (9.0, 13.0))
    s.on_actor('bone', t + 68.4, TH, G, dh=0.62, scale=1.4)
    L.hold(t + 60.6, t + 68.4, 'bone', 'L')
    F(G, t + 68.6, 'grin', 'heart', 'up', 'heart', 1.4)
    G.dance(t + 68.8, t + 72.0, 'hop')
    s.sfx(t + 68.6, 'sparkle', 0.7)
    S(s, t + 68.4, ['puppy'], 'close')
    L.laugh(t + 70.0, t + 72.0)
    S(s, t + 70.0, ['lion', 'puppy'], 'medium')
    # Mama Dog invites them to the city's evening festival (points to the clock tower)
    MD.gesture(t + 72.6, t + 74.2, 'point', at=(9.6, 24.0, 8.0), hand='R')
    F(MD, t + 72.6, 'grin', 'open', 'up')
    S(s, t + 72.6, ['mamadog'], 'medium')
    s.shot_rect(t + 74.4, 4.0, 15.0, 15.0, -0.3, 13.0)
    for a in (L, R, G):
        F(a, t + 75.0, 'grin', 'happy', 'up', 'notes', 1.4)
    s.sfx(t + 76.0, 'cheer', 0.6)
    S(s, t + 76.0, ['lion', 'rabbit'], 'medium')
    L.walk(t + 77.6, t + 84.0, (16.0, 12.8))
    R.hop(t + 77.8, t + 84.0, (16.0, 12.6))
    G.run(t + 78.0, t + 83.0, (16.0, 12.8))
    MD.walk(t + 78.0, t + 85.0, (16.0, 13.2))
    s.caption(t + 82.0, t + 85.0, 'That night...')
    s.shot_rect(t + 77.6, 0.0, 16.0, 13.0, -0.3, 6.0, move=3.0)
    dip(s, TH)


# ============================================================================= H: night square - Sheru the traffic helper
def part_h(s, L, R, G, MD, crowd):
    t = TH
    L.teleport(t, -6.4, 8.6)
    R.teleport(t, -5.0, 8.2)
    G.teleport(t, -7.8, 8.4)
    MD.teleport(t, -9.4, 8.8)
    s.music(t, 'tension', 0.7)
    s.shot_rect(t, -12.0, 10.0, 12.0, -0.3, 9.0)
    # the traffic light is broken (blinks yellow), cars honk, people can't cross
    for k in range(5):
        s.sfx(t + 1.0 + k * 1.1, 'horn', 0.6)
    car(s, t + 0.0, t + 2.6, 10.6, -22.0, -4.2, var=4, stay=26.0)
    car(s, t + 1.0, t + 3.4, 12.0, 22.0, 2.4, var=5, stay=25.2)
    s.shot_rect(t + 2.4, -6.0, 0.0, 9.5, 0.6, 4.6)
    S(s, t + 4.6, ['lion'], 'medium')
    F(L, t + 4.6, 'frown', 'open', 'up', '?', 1.2)
    for e in crowd[:3]:
        e.gesture(t + 5.0, t + 7.6, 'shrug')
    s.shot_rect(t + 6.0, -6.0, 6.0, 13.6, -0.3, 3.6)
    # Rabbit's pocket: a cap and a whistle!
    F(R, t + 8.0, 'grin', 'open', 'up', 'idea', 1.2)
    s.sfx(t + 8.0, 'ding', 0.8)
    R.gesture(t + 8.4, t + 9.2, 'pocket')
    R.hold(t + 9.2, t + 11.0, 'police_cap', 'R')
    R.hold(t + 9.2, t + 11.0, 'whistle', 'L')
    R.gesture(t + 9.4, t + 11.0, 'offer')
    S(s, t + 8.0, ['rabbit'], 'medium')
    L.sp['traffic_cap'] = [(t + 11.2, t + 41.4)]
    L.hold(t + 11.2, t + 40.0, 'whistle', 'L')
    s.sfx(t + 11.2, 'pop', 0.7)
    s.music(t + 11.6, 'victory')
    L.squash(t + 11.6, 1.1, 0.6)
    L.gesture(t + 11.8, t + 13.0, 'brush_shoulders')
    F(L, t + 11.8, 'grin', 'open', 'angry')
    S(s, t + 11.6, ['lion'], 'close')
    # Sheru, the traffic helper: whistle, STOP the cars, people cross safely
    L.walk(t + 13.4, t + 15.4, (-2.0, 8.9), (1.4, 11.2))
    S(s, t + 13.4, ['lion'], 'full', 0.6)
    L.gesture(t + 15.6, t + 19.6, 'stop', hand='R')
    L.gesture(t + 15.6, t + 16.6, 'cover_mouth', hand='L')
    s.sfx(t + 15.8, 'whistle', 1.0)
    L.face(t + 15.6, 0.0)
    S(s, t + 15.8, ['lion'], 'medium')
    # people cross on the zebra crossing behind him
    xing = []
    rng = random.Random(77)
    for k in range(4):
        sh = rng.choice(SHIRT)
        e = s.extra('human', -2.0 + k * 0.6, 14.0 + 0.0 * k, female=(k % 2 == 0), react=False, fur=rng.choice(SKIN), shirt=sh, sleeve=sh,
                    legcol=rng.choice(PANTS), hair=rng.choice(HAIR), hairstyle=k % 3, skirt=rng.choice(SHIRT))
        e.hide(0.0, t + 16.4)
        e.hide(t + 24.6 + k * 0.5, 1e9)
        e.walk(t + 17.0 + k * 0.5, t + 23.0 + k * 0.5, (-2.0 + k * 0.6, 8.6), (-6.0 - k * 1.6, 8.4))
        xing.append(e)
    s.shot_rect(t + 17.0, -6.0, 3.0, 11.0, -0.3, 4.0)
    S(s, t + 19.8, ['lion'], 'close')
    F(L, t + 19.8, 'grin', 'happy', 'up')
    xing[0].gesture(t + 21.0, t + 22.6, 'wave', hand='R')
    s.shot_rect(t + 21.0, -10.0, -2.0, 8.6, -0.3, 2.6)
    # now the cars may go - wave them on
    L.gesture(t + 24.0, t + 26.4, 'come_here', hand='L')
    s.sfx(t + 24.0, 'whistle', 0.8)
    S(s, t + 24.0, ['lion'], 'medium')
    car(s, t + 26.6, t + 29.4, 10.6, -4.2, 24.0, var=4)
    car(s, t + 26.4, t + 29.0, 12.0, 2.4, -24.0, var=5)
    s.sfx(t + 27.0, 'horn', 0.5)
    s.shot_rect(t + 26.4, -9.0, 9.0, 11.0, -0.3, 4.4)
    L.walk(t + 29.6, t + 31.2, (-1.0, 9.0))
    # everybody cheers - even the people!
    for e in crowd:
        e.gesture(t + 31.4, t + 34.0, 'clap')
    s.sfx(t + 31.4, 'cheer', 1.0)
    for a in (R, G, MD):
        a.gesture(t + 31.4, t + 34.0, 'cheer')
        F(a, t + 31.4, 'grin', 'happy', 'up')
    s.shot_rect(t + 31.4, -10.0, 3.0, 11.0, -0.3, 4.6)
    S(s, t + 33.6, ['lion'], 'close')
    L.squash(t + 33.8, 1.08, 0.6)
    F(L, t + 33.8, 'innocent', 'happy', 'up', 'heart', 1.4)
    # mane POP one last time - the cap flies... onto Golu!
    L.sp['mane_puff'] = L.sp['mane_puff'] + [(t + 41.4, t + 43.0)]
    s.sfx(t + 41.4, 'boing', 1.0)
    s.spin_drop('police_cap', t + 41.4, t + 42.6, (-1.0, 8.97, 2.1), (-2.6, 8.2, 0.88), arc=1.4, scale=2.0, turns=2)
    s.on_actor('police_cap', t + 42.6, t + 80.0, G, dh=0.88, scale=2.0)
    G.walk(t + 34.4, t + 35.8, (-2.6, 8.3))
    F(L, t + 41.4, 'wow', 'wide', 'up')
    S(s, t + 36.0, ['lion', 'puppy'], 'medium')
    L.gesture(t + 36.2, t + 39.0, 'pat', hand='L')
    F(G, t + 36.2, 'grin', 'happy', 'up')
    s.shot_rect(t + 41.2, -4.6, 1.0, 8.6, -0.3, 3.2)
    S(s, t + 43.0, ['puppy'], 'close')
    F(G, t + 43.0, 'grin', 'wide', 'up')
    G.gesture(t + 43.4, t + 44.6, 'cover_mouth', hand='L')
    s.sfx(t + 43.6, 'tweet', 0.8)
    for a in (L, R, MD):
        a.laugh(t + 44.6, t + 46.4)
    s.sfx(t + 44.6, 'laugh', 1.0)
    # dance party in the square
    s.music(t + 46.4, 'dance')
    line = ((L, (-1.0, 9.0)), (G, (-2.8, 8.6)), (R, (0.8, 8.6)), (MD, (-4.6, 9.0)))
    for a, (x, D) in line:
        a.walk(t + 46.4, t + 48.0, (x, D))
    for a, st in ((L, 'bounce'), (G, 'hop'), (R, 'twist'), (MD, 'arms')):
        a.dance(t + 48.2, t + 66.0, st)
    for e in crowd:
        e.dance(t + 48.2, t + 66.0, 'bounce')
    s.crowd_react(t + 48.2, t + 66.0, 'cheer', 'lion')
    shots = [(48.2, 'rect'), (50.8, ['lion'], 'medium'), (53.4, ['puppy', 'rabbit'], 'medium'), (56.0, ['mamadog'], 'medium'),
             (58.6, 'rect'), (61.2, ['lion'], 'close')]
    for sh in shots:
        if sh[1] == 'rect':
            s.shot_rect(t + sh[0], -8.0, 4.0, 10.0, -0.4, 5.0, move=0.8)
        else:
            S(s, t + sh[0], sh[1], sh[2], 0.6)
    tE = t + 63.4
    s.music(tE, 'happy', 0.8)
    for a in (L, G, R, MD):
        a.gesture(tE + 0.6, tE + 18.0, 'wave_both')
        F(a, tE + 0.6, 'grin', 'happy', 'up')
    s.shot_rect(tE, -9.0, 6.0, 10.6, -0.4, 8.0, move=0.8)
    s.end_card(tE + 0.8, tE + 15.0, 'The End', 'A true hero learns the rules and helps others!')
    s.fade(tE + 14.4, 1.2, 'out')
    return tE + 15.6


# ============================================================================= build
def build():
    s = Story('Sheru in the City', duration=TH + 90.0, seed=111, bpm=118)
    jungle_clearing(s, TA)
    railway(s, TB)
    market(s, TC)
    park(s, TD)
    construction(s, TE)
    canal(s, TF)
    colony(s, TG)
    square(s, TH)

    L = s.add('lion', x=0.0, D=9.6)
    R = s.add('rabbit', x=-2.2, D=9.2)
    G = s.add('puppy', x=0.5, D=9.5)
    MD = s.add('mamadog', x=HOME[0] + 0.3, D=HOME[1] - 0.5)
    L.sp['mane_pop'] = []
    MD.hide(0.0, TG + 43.0)

    # invisible "driver" for the pumpkin truck (the truck follows it, the riders sit in its bed)
    TRK = s.extra('human', 3.0, 10.7, react=False)
    TRK.hide(0.0, 1e9)
    s.on_actor('truck', TB, TB + 36.0, TRK, dh=0.0, scale=1.0, var=0)
    s.on_actor('truck', TC, TC + 12.0, TRK, dh=0.0, scale=1.0, var=0)

    # background people
    walkers(s, TC, TD, (14.0, 15.2), 11, every=2.6)
    walkers(s, TD, TE, (14.2,), 12, every=4.0)
    walkers(s, TF, TG, (15.0, 16.2), 13, every=3.0)
    walkers(s, TG, TG + 30.0, (12.6,), 14, every=5.0, scene_end=TG + 36.0)
    walkers(s, TH, TH + 46.0, (14.4, 15.6), 15, every=3.2, scene_end=TH + 46.0)
    # balloon man on the canal promenade
    BM = s.extra('human', 1.8, 9.6, react=False, style='watch', shirt=(250, 200, 60), sleeve=(250, 200, 60), hairstyle=1,
                 capc=(220, 60, 60), fur=SKIN[1])
    BM.idx = len(s.crowd) - 1
    BM.hide(0.0, TF)
    BM.hide(TG, 1e9)
    for k, hd in enumerate(('L', 'R')):
        BM.hold(TF, TG, 'balloon', hd)
    # people waiting at the night crossing (they cheer at the end)
    crowd = []
    for k, (x, D) in enumerate(((-4.2, 13.8), (-5.6, 14.2), (-7.0, 13.9), (3.6, 13.9), (5.2, 14.3))):
        sh = SHIRT[k + 2]
        e = s.extra('human', x, D, female=(k % 2 == 1), react=True, style='watch', shirt=sh, sleeve=sh, fur=SKIN[k % 5], hair=HAIR[k % 5],
                    hairstyle=k % 3, skirt=SHIRT[k])
        e.hide(0.0, TH)
        crowd.append(e)

    part_a(s, L, R, G)
    part_b(s, L, R, G, TRK)
    part_c(s, L, R, G, TRK)
    part_d(s, L, R, G)
    part_e(s, L, R, G)
    part_f(s, L, R, G, BM)
    part_g(s, L, R, G, MD)
    end = part_h(s, L, R, G, MD, crowd)
    s.duration = end
    s.thumbnail(TC + 28.4, 'LION IN TOWN?!', 'Sheru in the City', rect=(-9.6, -3.2, 9.0, -0.2, 3.0),
                faces={'lion': dict(mouth='wow', eyes='open', brows='up'),
                       'rabbit': dict(mouth='wow', eyes='wide', brows='up')})
    return s
