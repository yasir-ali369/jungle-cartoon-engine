"""EP012 - The Panda Who Flew Away (Pando and the Flying Kite)  (~8:30)   KITE FESTIVAL

HOOK: Pando the Panda sleeps under a tree. A small kite dives down, its tail tangles on his toe... and lifts him up
UPSIDE DOWN - still snoring. Kiki the Red Panda (tiny, the best kite flier) gets him down.
The poster: KITE CONTEST on Windy Hill, a golden trophy. Pando needs a kite: try 1 a hankie (blows away), try 2 leaves
(falls apart), try 3 his blanket + bamboo = a GIANT patchwork kite with a panda face. Kaalu the Crocodile flies past with
his shiny dragon kite and laughs. Pando is sad... and eats (running gag: Pando eats when he is sad).
Peach orchard practice: crash into a peach tree, peaches bonk him, he eats them; the big kite lifts tiny Kiki (Pando
grabs her tail); Kiki shows how the petals blow - run AGAINST the wind; the kite flies! Pando looks up... and sits in
the peach basket.
Windy Hill contest at sunset: Owl the judge, crowd, Kaalu's perfect launch; everyone laughs at Pando's kite; then a
HUGE gust - the kite lifts PANDO into the sky! Kaalu laughs... and his own kite is pulled away too.
Floating market: Pando drifts over the fruit boats, drops into the melon boat (Hippo the boatman), eats a melon slice,
is lifted off again; Kiki runs along the shore.
Lighthouse beach: Kaalu's dragon kite is stuck on top of the lighthouse and Kaalu hangs upside down from the railing.
Pando forgets the contest and floats to him; Kaalu climbs on his back; the kite is too weak for two - they float down
softly to the sand; the dragon kite falls on Kaalu's head. Sorry + hug.
Night on Windy Hill: they join both kites into one giant lantern panda-dragon kite; Owl gives them the BEST TEAMWORK
trophy. Pando falls asleep hugging the trophy... and Kiki's kite tangles his toe again - up he goes (payoff).
Moral: Help even your rival - together we fly highest.
Small SUBSCRIBE pop-up at ~4:00, full-screen SUBSCRIBE screen (3 s) at the very end.
"""
import math
import random
from engine import *

TA = 0.0            # flower meadow (morning)
TB = 72.0           # peach orchard
TC = TB + 74.0      # Windy Hill contest (sunset)
TD = TC + 84.0      # floating market (flight)
TE = TD + 72.0      # lighthouse beach (rescue)
TF = TE + 88.0      # Windy Hill at night (finale)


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
        s.prop('dust', tk, tk + 0.6, x + (k % 3 - 1) * 0.4, D - 0.1, h + 0.3 * (k % 2), scale=scale, var=k)


def hop_off(a, t, frm, to, dur=0.6):
    a.teleport(t - 0.05, frm[0], frm[1])
    a.rise(t, t + dur, frm[2], 0.0)
    a.slide(t, t + dur, to)
    a.squash(t + dur, 0.82, 0.16)


def eat(s, P, t, item='peach', n=3, hand='R'):
    """Pando's running gag: when he is sad, he eats"""
    P.hold(t, t + n * 0.7 + 0.2, item, hand)
    P.gesture(t, t + n * 0.7 + 0.2, 'eat', hand=hand)
    F(P, t, 'chew', 'closed', 'sad')
    for k in range(n):
        s.sfx(t + 0.3 + k * 0.7, 'crunch', 0.7)
        P.squash(t + 0.3 + k * 0.7, 1.04, 0.2)
    s.sfx(t + n * 0.7, 'gulp', 0.7)


def gust(s, t, g=1.0):
    s.sfx(t, 'whoosh', 1.1 * g)
    s.sfx(t + 0.3, 'whoosh_up', 0.8 * g)
    s.shake(t + 0.2, 4, 0.4)


# ============================================================================= locations
def meadow(s, t0):
    loc = s.location(t0, name='flower meadow', sky='day', seed=801, mountains='green')
    loc.add('big_tree', x=3.6, D=12.6, rope=False)
    loc.add('board', x=-4.6, D=10.8, text='KITE CONTEST', sub='WINDY HILL')
    loc.add('bush', x=-9.6, D=11.6, h=1.0, wide=1.3, flowers=True)
    loc.add('bush', x=9.4, D=11.0, h=1.0, wide=1.2, flowers=True)
    loc.add('flowers', x=-2.0, D=8.4, n=10)
    loc.add('flowers', x=5.0, D=8.6, n=10)
    loc.add('flowers', x=-7.0, D=9.0, n=8)
    loc.add('fern', x=-6.4, D=2.6)
    loc.add('fern', x=6.2, D=2.8)
    loc.scatter_grass(50, avoid=[(3.6, 12.6, 1.8)])
    return loc


def orchard(s, t0):
    loc = s.location(t0, name='peach orchard', sky='day', seed=802, mountains='rocky', far_style='pine')
    for (x, D, sc) in ((-9.6, 12.6, 1.0), (-3.4, 14.4, 0.9), (2.4, 12.2, 1.0), (8.6, 14.0, 0.9), (13.6, 12.4, 1.0)):
        loc.add('tree', x=x, D=D, fruit='peach', scale=sc, gone={j: TB + 12.4 for j in range(3)} if x == 2.4 else {})
    loc.add('fence', x0=-16.0, x1=-6.0, D=10.6)
    loc.add('petals', n=40)
    loc.add('flowers', x=5.6, D=8.6)
    loc.add('sign', x=11.6, D=9.4, text='WINDY HILL')
    loc.add('fern', x=-6.4, D=2.6)
    loc.add('fern', x=6.4, D=2.8)
    loc.scatter_grass(50, avoid=[(2.4, 12.2, 1.2)])
    return loc


def windy_hill(s, t0, night=False):
    loc = s.location(t0, name='windy hill' + (' night' if night else ''), sky='night' if night else 'day', seed=803 if not night else 806,
                     mountains='snow', far_style='pine', fireflies=False)
    loc.add('bunting', points=[(-12.0, 13.6), (-5.0, 14.2), (2.0, 14.2), (9.0, 14.2), (15.0, 13.6)])
    loc.add('board', x=-9.4, D=11.6, text='KITE CONTEST', sub='WINDY HILL')
    loc.add('stage', x=6.4, D=13.0)
    loc.add('tree', x=12.6, D=11.2, fruit=None)
    loc.add('flowers', x=-3.0, D=8.4)
    loc.add('fern', x=-6.4, D=2.6)
    loc.add('fern', x=6.4, D=2.8)
    if night:
        loc.add('lights', points=[(-11.0, 15.4), (-3.0, 15.8), (5.0, 15.8), (13.0, 15.4)], glow=0.5)
    loc.scatter_grass(50, avoid=[(6.4, 13.0, 2.6)])
    return loc


BOATS = [(-7.0, 12.4, 'mango'), (0.4, 12.0, 'melon'), (7.4, 12.6, 'peach'), (14.0, 12.2, 'melon')]


def market_lake(s, t0):
    loc = s.location(t0, name='floating market', sky='sunset', seed=804, mountains='green', fireflies=False, far_trees=False)
    loc.add('river', D0=9.8, D1=17.0, flow=0.6)
    for i, (x, D, cargo) in enumerate(BOATS):
        loc.add('boat', x=x, D=D, cargo=cargo, gap=(i == 1), col=[(176, 112, 60), (150, 96, 60), (190, 130, 70), (160, 104, 66)][i])
    loc.add('cabin', x=-9.0, D=20.0, scale=0.9, roof=(196, 80, 64), lit=True)
    loc.add('cabin', x=4.0, D=21.0, scale=0.85, roof=(70, 110, 170), lit=True)
    loc.add('cabin', x=14.0, D=20.4, scale=0.9, roof=(90, 150, 90))
    loc.add('lights', points=[(-12.0, 9.2), (-4.0, 9.3), (4.0, 9.3), (12.0, 9.2)], glow=0.4)
    loc.add('fern', x=-6.4, D=2.6)
    loc.add('fern', x=6.4, D=2.8)
    loc.scatter_grass(30, avoid=[(0, 13.0, 99)])
    loc.grass = [g for g in loc.grass if g[1] < 9.4]
    return loc


LH = (6.4, 13.6)      # lighthouse
RAIL = (7.5, 13.3, 7.05)


def lighthouse_beach(s, t0):
    loc = s.location(t0, name='lighthouse beach', sky='sunset', ground='sand', seed=805, far_trees=False, fireflies=False)
    loc.add('river', D0=16.0, D1=60.0, flow=0.6)
    loc.add('lighthouse', x=LH[0], D=LH[1])
    loc.add('palm', x=-9.0, D=11.0)
    loc.add('palm', x=-4.6, D=13.4, bend=-1.0)
    loc.add('rock', x=-1.6, D=12.8, scale=0.8, moss=False)
    loc.add('gulls', x=2.0, D=14.0, n=6, h0=5.0, h1=9.0)
    return loc


# ============================================================================= A: meadow
def part_a(s, P, K, C):
    t = TA
    s.music(t, 'sleepy', 0.7)
    s.shot_rect(t, -1.2, 5.0, 10.0, -0.2, 3.4)
    P.sleep(t, t + 2.4)
    s.sfx(t + 0.4, 'snore', 0.8)
    s.sfx(t + 1.8, 'snore', 0.8)
    s.title_card(t + 0.4, t + 3.4, 'Jungle Tales', 'The Panda Who Flew Away')
    # Kiki's little kite dives down... its tail wraps around Pando's toe
    kp = s.kite(t, t + 2.4, 'mini_kite', K, keys=[(t, (6.0, 10.0, 5.0)), (t + 2.2, (1.7, 9.95, 0.3))], scale=1.6, wobble=0.15)
    s.sfx(t + 1.4, 'whoosh_down', 0.7)
    s.sfx(t + 2.2, 'zip', 0.8)
    # ...and lifts him up UPSIDE DOWN (still snoring!)
    P.mode(t + 2.4, t + 8.0, 'upside')
    P.rise(t + 2.4, t + 3.6, 0.0, 2.0)
    F(P, t + 2.4, 'o', 'closed', 'neutral')
    P.emote(t + 2.8, t + 7.8, 'zzz')
    kp2 = s.kite(t + 2.4, t + 8.4, 'mini_kite', K, follow=P, off=(0.4, 0.0, 1.5), scale=1.6, wobble=0.12)
    s.add_string(t + 2.4, t + 8.0, P, kp2, 'foot')
    s.sfx(t + 2.6, 'whoosh_up', 0.8)
    for tk in (3.8, 5.2, 6.6):
        s.sfx(t + tk, 'snore', 0.9)
    s.shot_rect(t + 3.6, -1.6, 5.0, 9.95, -0.3, 4.6)
    # Kiki runs in and tugs her kite down
    K.run(t + 4.4, t + 5.6, (3.2, 9.6))
    K.mode(t + 5.8, t + 7.6, 'pull', side=1)
    F(K, t + 5.8, 'wavy', 'closed', 'angry')
    s.shot_rect(t + 5.6, -0.4, 5.6, 10.0, -0.2, 4.2)
    s.sfx(t + 7.8, 'pop', 1.0)
    P.rise(t + 8.0, t + 8.35, 2.0, 0.0)
    s.sfx(t + 8.35, 'thump', 1.0)
    s.shake(t + 8.35, 5, 0.3)
    P.fall(t + 8.4, 1.6)
    F(P, t + 8.6, 'o', 'wide', 'up', '?', 1.4)
    S(s, t + 8.4, ['panda'], 'medium')
    s.kite(t + 8.4, t + 14.0, 'mini_kite', K, keys=[(t + 8.4, (2.4, 9.9, 3.0)), (t + 14.0, (4.4, 10.4, 5.0))], scale=1.6)
    # hello! Kiki giggles and waves
    K.laugh(t + 10.2, t + 11.8)
    s.sfx(t + 10.2, 'giggle', 0.9)
    S(s, t + 10.2, ['redpanda'], 'medium')
    K.gesture(t + 12.0, t + 13.2, 'wave', hand='L')
    F(K, t + 12.0, 'grin', 'happy', 'up')
    P.gesture(t + 13.2, t + 14.4, 'wave')
    F(P, t + 13.2, 'smile', 'sleepy', 'neutral')
    s.music(t + 13.0, 'happy')
    S(s, t + 13.2, ['panda', 'redpanda'], 'medium')
    # the poster: KITE CONTEST, a golden trophy!
    K.gesture(t + 14.6, t + 16.0, 'point', at=(-4.6, 10.8, 1.8), hand='L')
    P.look_at(t + 14.6, t + 19.0, (-4.6, 10.8, 1.8))
    K.look_at(t + 14.6, t + 19.0, (-4.6, 10.8, 1.8))
    s.shot_rect(t + 15.4, -6.2, -3.0, 10.8, 0.9, 2.7)
    s.sfx(t + 15.6, 'sparkle', 0.8)
    S(s, t + 17.6, ['panda'], 'close')
    F(P, t + 17.6, 'grin', 'heart', 'up', 'heart', 1.4)
    P.jump(t + 18.4, 0.5, 0.45)
    # but Pando has no kite... try 1: a hankie
    F(P, t + 19.6, 'frown', 'open', 'sad', '?', 1.2)
    P.gesture(t + 19.6, t + 20.8, 'shrug')
    S(s, t + 19.6, ['panda'], 'medium')
    F(P, t + 21.0, 'grin', 'open', 'up', 'idea', 1.0)
    s.sfx(t + 21.0, 'ding', 0.7)
    P.hold(t + 21.6, t + 24.0, 'card', 'R')
    P.gesture(t + 21.6, t + 24.0, 'hold_up', hand='R')
    s.sfx(t + 23.6, 'whoosh', 0.8)
    s.drop('card', t + 24.0, t + 26.0, (1.8, 9.95, 2.2), (14.0, 11.0, 6.0), scale=1.6)
    F(P, t + 24.0, 'o', 'wide', 'up')
    P.look_at(t + 24.0, t + 26.0, (10.0, 11.0, 5.0))
    S(s, t + 23.2, ['panda'], 'medium')
    # try 2: a leaf kite - falls apart
    P.hold(t + 27.0, t + 29.4, 'leaf', 'R')
    P.gesture(t + 27.0, t + 29.4, 'hold_up', hand='R')
    F(P, t + 27.0, 'grin', 'open', 'up')
    S(s, t + 27.0, ['panda'], 'medium')
    for k in range(4):
        s.drop('leaf', t + 29.4 + k * 0.1, t + 30.8 + k * 0.1, (1.9, 9.95, 2.3), (1.0 + k * 0.5, 9.6, 0.0), scale=1.6, stay=6.0)
    s.sfx(t + 29.4, 'fail', 0.8)
    F(P, t + 29.6, 'frown', 'open', 'sad')
    K.laugh(t + 30.2, t + 31.6)
    s.sfx(t + 30.4, 'giggle', 0.7)
    S(s, t + 30.0, ['panda', 'redpanda'], 'medium')
    # try 3: his picnic blanket + bamboo...
    F(P, t + 32.0, 'grin', 'wide', 'up', 'idea', 1.2)
    s.sfx(t + 32.0, 'ding', 0.9)
    P.walk(t + 32.6, t + 34.0, (0.2, 11.0))
    dust(s, t + 34.2, t + 38.0, 0.2, 11.0, n=7, scale=2.6, h=0.4)
    for tk, snd in ((34.4, 'knock'), (35.0, 'zip'), (35.6, 'knock'), (36.2, 'scratch'), (36.8, 'zip'), (37.4, 'knock')):
        s.sfx(t + tk, snd, 0.7)
    P.hide(t + 34.4, t + 37.8)
    s.shot_rect(t + 34.0, -3.0, 5.0, 11.0, -0.2, 3.6)
    s.sfx(t + 38.0, 'tada', 1.0)
    P.hold(t + 38.0, t + 47.0, 'big_kite', 'R')
    P.gesture(t + 38.0, t + 47.0, 'hold_up', hand='R')
    F(P, t + 38.0, 'grin', 'happy', 'up', 'sparkle', 1.2)
    S(s, t + 38.0, ['panda'], 'full')
    S(s, t + 40.0, ['redpanda'], 'medium')
    F(K, t + 40.0, 'wow', 'wide', 'up', '!', 1.0)
    K.gesture(t + 40.6, t + 41.8, 'facepalm')
    # Kaalu the Crocodile flies by with his perfect dragon kite... and laughs
    s.music(t + 42.0, 'sneaky', 0.8)
    C.walk(t + 42.0, t + 46.6, (6.0, 9.4))
    s.kite(t + 42.0, t + 56.0, 'dragon_kite', C, follow=C, off=(1.4, 0.8, 4.4), scale=1.3, wobble=0.2)
    F(C, t + 42.0, 'smirk', 'open', 'sly')
    s.shot_rect(t + 42.0, 2.0, 13.0, 10.4, -0.3, 7.0)
    S(s, t + 45.0, ['crocodile'], 'full', 0.4)
    C.look_at(t + 46.8, t + 52.0, 'panda')
    C.gesture(t + 47.4, t + 48.6, 'point', at='panda', hand='L')
    C.laugh(t + 48.6, t + 51.0)
    s.sfx(t + 48.8, 'laugh', 1.0)
    F(C, t + 51.0, 'tongue', 'happy', 'sly')
    S(s, t + 47.4, ['crocodile', 'panda'], 'medium')
    S(s, t + 50.0, ['crocodile'], 'close')
    C.walk(t + 51.6, t + 56.0, (16.0, 9.6))
    # Pando is sad... so he eats (bamboo)
    s.music(t + 52.0, 'sad', 0.8)
    S(s, t + 52.2, ['panda'], 'close')
    F(P, t + 52.2, 'frown', 'cry', 'sad', 'sweat', 1.4)
    s.sfx(t + 52.4, 'aww', 0.8)
    eat(s, P, t + 54.0, 'stick', 3, hand='L')
    S(s, t + 54.0, ['panda'], 'medium')
    F(K, t + 54.6, 'frown', 'angry', 'angry', 'anger', 1.2)
    K.gesture(t + 54.6, t + 55.8, 'hips')
    S(s, t + 56.4, ['redpanda'], 'medium')
    # Kiki cheers him up - let's practise!
    s.music(t + 58.0, 'happy')
    K.walk(t + 57.0, t + 58.4, (1.8, 9.9))
    K.gesture(t + 58.6, t + 59.8, 'pat', hand='L')
    F(P, t + 59.0, 'smile', 'open', 'up')
    K.gesture(t + 60.2, t + 61.4, 'point', at='right', hand='R')
    K.jump(t + 61.4, 0.5, 0.4)
    S(s, t + 58.4, ['panda', 'redpanda'], 'medium')
    P.nod(t + 61.6, t + 62.8)
    F(P, t + 62.0, 'grin', 'open', 'angry')
    P.walk(t + 63.2, t + 71.0, (16.0, 10.0))
    K.run(t + 63.4, t + 69.0, (16.0, 9.6))
    S(s, t + 63.2, ['panda', 'redpanda'], 'full', 1.0)
    S(s, t + 67.0, ['panda'], 'full', 1.0)
    dip(s, TB)


# ============================================================================= B: peach orchard practice
def part_b(s, P, K):
    t = TB
    P.teleport(t, -13.0, 9.8)
    K.teleport(t, -12.0, 9.2)
    s.music(t, 'happy')
    s.shot_rect(t, -12.0, 10.0, 12.6, -0.3, 6.0)
    P.walk(t + 0.2, t + 4.4, (-4.0, 9.8))
    K.run(t + 0.2, t + 3.0, (-1.6, 9.2))
    P.hold(t, t + 7.6, 'big_kite', 'R')
    P.gesture(t, t + 7.6, 'hold_up', hand='R')
    S(s, t + 2.6, ['panda', 'redpanda'], 'full', 0.6)
    # Kiki shows him: run, let go, the kite climbs
    K.run(t + 4.0, t + 5.6, (-5.6, 9.0))
    s.kite(t + 4.4, t + 13.0, 'mini_kite', K, keys=[(t + 4.4, (-4.8, 9.0, 0.8)), (t + 7.0, (-3.0, 9.6, 5.0)), (t + 13.0, (-2.0, 9.8, 5.6))], scale=1.6)
    s.sfx(t + 4.6, 'whoosh_up', 0.8)
    F(K, t + 5.6, 'grin', 'happy', 'up')
    K.face(t + 5.8, 0.0)
    s.shot_rect(t + 4.0, -8.0, 0.0, 9.4, -0.2, 6.4)
    K.gesture(t + 7.0, t + 8.4, 'thumbs_up', hand='L')
    S(s, t + 7.0, ['redpanda'], 'medium')
    # Pando's turn... BONK into the peach tree, peaches rain down
    s.music(t + 8.6, 'silly')
    P.run(t + 8.6, t + 11.6, (2.0, 11.6))
    s.kite(t + 8.6, t + 11.6, 'big_kite', P, follow=P, off=(-1.4, 0.2, 0.6), scale=1.0, wobble=0.1)
    S(s, t + 8.6, ['panda'], 'full', 0.4)
    s.sfx(t + 11.6, 'bonk', 1.1)
    s.shake(t + 11.6, 6, 0.4)
    P.squash(t + 11.6, 0.82, 0.3)
    for j, dt in enumerate((0.8, 1.4, 2.0)):
        s.drop('peach', t + 11.6 + dt - 0.6, t + 11.6 + dt, (2.0 + (j - 1) * 0.6, 12.1, 4.6), (2.0, 11.55, 1.6), scale=1.8)
        s.sfx(t + 11.6 + dt, 'bonk', 0.7)
        P.squash(t + 11.6 + dt, 0.9, 0.2)
        s.prop('peach', t + 11.6 + dt, t + 23.0, 1.6 + j * 0.4, 11.3, 0.0, scale=1.8)
    P.emote(t + 12.4, t + 14.4, 'stars')
    s.prop('big_kite', t + 11.6, t + 22.6, 3.2, 11.9, 0.0, scale=1.0)
    s.shot_rect(t + 11.4, -1.0, 5.6, 11.6, -0.3, 5.2)
    F(P, t + 13.6, 'flat', 'dizzy', 'up')
    S(s, t + 14.6, ['panda'], 'close')
    # sad again... so he eats the peaches
    F(P, t + 16.2, 'frown', 'open', 'sad')
    eat(s, P, t + 17.0, 'peach', 3)
    S(s, t + 17.0, ['panda'], 'medium')
    K.walk(t + 16.0, t + 19.0, (0.4, 10.8))
    K.gesture(t + 19.4, t + 20.6, 'facepalm')
    S(s, t + 19.4, ['redpanda'], 'medium')
    # try again - the big kite lifts tiny Kiki! Pando grabs her tail
    P.walk(t + 21.0, t + 22.4, (2.8, 11.0))
    P.gesture(t + 22.6, t + 24.6, 'hold_up', hand='R')
    K.walk(t + 22.6, t + 23.6, (2.0, 10.6))
    K.hold(t + 24.6, t + 29.6, 'big_kite', 'R')
    K.gesture(t + 24.6, t + 29.6, 'hold_up', hand='R')
    P.hold(t + 22.6, t + 24.6, 'big_kite', 'R')
    gust(s, t + 25.0, 0.7)
    K.rise(t + 25.2, t + 26.6, 0.0, 1.6)
    K.mode(t + 25.2, t + 29.6, 'float')
    F(K, t + 25.2, 'wow', 'wide', 'up', 'sweat', 1.4)
    S(s, t + 25.0, ['redpanda'], 'full')
    P.run(t + 26.4, t + 27.2, (2.2, 10.65))
    P.jump(t + 27.2, 0.6, 0.5)
    P.gesture(t + 27.4, t + 29.6, 'hold_up')
    K.rise(t + 27.8, t + 29.4, 1.6, 0.0)
    s.sfx(t + 27.6, 'boing', 0.7)
    s.shot_rect(t + 26.4, -1.0, 5.0, 10.6, -0.3, 4.6)
    F(P, t + 27.4, 'frown', 'closed', 'angry')
    s.prop('big_kite', t + 29.6, t + 33.0, 3.4, 10.9, 0.0, scale=1.0)
    K.squash(t + 29.4, 0.85, 0.3)
    F(K, t + 30.0, 'innocent', 'happy', 'up')
    K.gesture(t + 30.2, t + 31.6, 'hug')
    S(s, t + 30.0, ['panda', 'redpanda'], 'medium')
    # Kiki shows the petals: the wind blows THAT way - run against it
    K.gesture(t + 32.0, t + 33.4, 'point', at='up', hand='L')
    K.look_at(t + 32.0, t + 33.4, (0.0, 12.0, 6.0))
    S(s, t + 32.0, ['redpanda'], 'medium')
    s.shot_rect(t + 33.4, -4.0, 6.0, 11.0, 1.0, 6.0)
    K.gesture(t + 35.6, t + 37.0, 'point', at='left', hand='L')
    F(K, t + 35.6, 'grin', 'open', 'up')
    S(s, t + 35.6, ['redpanda', 'panda'], 'medium')
    P.nod(t + 37.0, t + 38.2)
    # it FLIES!
    P.walk(t + 38.4, t + 39.6, (6.0, 10.4))
    P.hold(t + 38.4, t + 39.8, 'big_kite', 'R')
    P.run(t + 40.0, t + 44.6, (-4.0, 10.0))
    s.kite(t + 39.8, t + 57.0, 'big_kite', P, keys=[(t + 39.8, (6.4, 10.6, 0.6)), (t + 42.0, (4.0, 11.4, 3.6)), (t + 45.0, (1.0, 12.0, 6.6)),
                                                    (t + 48.6, (-1.0, 12.4, 7.0)), (t + 52.4, (-4.2, 10.6, 0.0))], scale=1.1)
    P.gesture(t + 39.8, t + 48.6, 'hold_up', hand='R')
    s.sfx(t + 41.6, 'whoosh_up', 1.0)
    s.music(t + 41.6, 'adventure')
    S(s, t + 40.0, ['panda'], 'full', 0.6)
    s.shot_rect(t + 43.0, -6.0, 6.0, 11.0, -0.3, 8.0)
    F(P, t + 43.0, 'grin', 'heart', 'up')
    K.jump(t + 43.6, 0.6, 0.5)
    K.gesture(t + 44.0, t + 46.0, 'cheer')
    s.sfx(t + 44.0, 'cheer', 0.6)
    # ...he looks up at it while walking backwards... and sits in the peach basket
    s.prop('basket_fruit', TB, t + 60.0, -6.4, 9.8, 0.0, scale=2.6)
    P.walk(t + 45.0, t + 48.4, (-6.2, 9.85))
    P.look_at(t + 45.0, t + 48.4, (-1.0, 12.4, 7.0))
    S(s, t + 45.0, ['panda'], 'medium', 0.6)
    P.sit(t + 48.6, t + 52.0)
    s.sfx(t + 48.6, 'splat', 1.0)
    P.squash(t + 48.6, 0.8, 0.3)
    F(P, t + 48.6, 'wow', 'wide', 'up', '!', 1.0)
    for k in range(4):
        s.drop('peach', t + 48.6, t + 49.4, (-6.2, 9.8, 0.4), (-7.6 + k * 0.9, 9.6, 0.0), arc=0.8, scale=1.8, stay=10.0)
    S(s, t + 48.6, ['panda'], 'close')
    K.laugh(t + 49.6, t + 51.6)
    s.sfx(t + 49.6, 'laugh', 0.8)
    S(s, t + 49.8, ['redpanda'], 'medium')
    F(P, t + 51.6, 'laugh', 'happy', 'up')
    P.laugh(t + 51.8, t + 53.4)
    # time for the contest!
    s.sfx(t + 54.0, 'bell_big', 0.5)
    K.look_at(t + 54.0, t + 56.0, (11.6, 9.4, 1.0))
    K.gesture(t + 54.6, t + 56.0, 'point', at=(11.6, 9.4, 1.0), hand='R')
    F(K, t + 54.6, 'wow', 'wide', 'up', '!', 1.0)
    s.shot_rect(t + 55.0, 8.0, 14.0, 9.4, -0.2, 3.0)
    P.hold(t + 57.0, t + 74.0, 'big_kite', 'R')
    P.gesture(t + 57.0, t + 74.0, 'hold_up', hand='R')
    P.run(t + 57.4, t + 64.0, (16.0, 10.0))
    K.run(t + 57.6, t + 63.0, (16.0, 9.6))
    s.music(t + 57.4, 'adventure')
    S(s, t + 57.4, ['panda'], 'full', 0.8)
    S(s, t + 61.0, ['panda'], 'full', 0.8)
    s.caption(t + 66.0, t + 69.6, 'Windy Hill...')
    s.shot_rect(t + 64.0, -6.0, 14.0, 13.0, -0.3, 9.0, move=4.0)
    dip(s, TC)


# ============================================================================= C: Windy Hill contest
def part_c(s, P, K, C, O, crowd):
    t = TC
    P.teleport(t, -13.6, 9.6)
    K.teleport(t, -12.6, 9.2)
    C.teleport(t, 2.6, 10.0)
    O.teleport(t, 6.4, 12.95)
    O.rise(t, t + 0.01, 0.65, 0.65)
    s.music(t, 'happy')
    for k, (x, D, h, v) in enumerate(((-6.0, 16.0, 7.0, 0), (1.0, 18.0, 9.0, 1), (9.0, 17.0, 8.0, 2))):
        s.kite(t, TD, 'mini_kite', None, keys=[(t, (x, D, h)), (TD, (x + 2.0, D, h + 1.0))], scale=2.0, var=v)
    s.shot_rect(t, -12.0, 12.0, 13.0, -0.3, 8.0)
    s.crowd_react(t, t + 4.0, 'cheer', None)
    s.sfx(t + 0.4, 'cheer', 0.8)
    P.walk(t + 0.4, t + 5.0, (-4.6, 9.6))
    K.run(t + 0.4, t + 4.0, (-3.0, 9.2))
    S(s, t + 3.4, ['panda', 'redpanda'], 'full', 0.6)
    # Pando warms up: stretch... touch the toes... BOOM, on his bottom
    P.gesture(t + 5.2, t + 6.6, 'arms_up')
    F(P, t + 5.2, 'grin', 'closed', 'up')
    S(s, t + 5.2, ['panda'], 'full')
    P.squash(t + 6.8, 0.8, 1.2)
    P.gesture(t + 6.8, t + 8.0, 'reach', at=(-4.6, 9.4, 0.0))
    F(P, t + 6.8, 'wavy', 'closed', 'angry')
    s.sfx(t + 7.0, 'creak', 0.7)
    P.fall(t + 8.2, 1.6)
    s.sfx(t + 8.3, 'thump', 0.9)
    s.crowd_react(t + 8.4, t + 10.6, 'laugh', 'panda')
    s.sfx(t + 8.6, 'giggle', 0.8)
    S(s, t + 8.4, ['panda'], 'medium')
    K.gesture(t + 10.0, t + 11.4, 'cover_mouth', hand='L')
    F(K, t + 10.0, 'laugh', 'happy', 'up')
    S(s, t + 10.0, ['redpanda'], 'medium')
    P.gesture(t + 11.6, t + 13.4, 'brush_shoulders')
    F(P, t + 11.6, 'innocent', 'happy', 'up', 'sweat', 1.2)
    S(s, t + 11.6, ['panda'], 'medium')
    t = t + 10.0
    # Owl the judge: feather test for the wind... whistle!
    O.hold(t + 5.4, t + 8.0, 'leaf', 'R')
    O.gesture(t + 5.4, t + 8.0, 'hold_up', hand='R')
    s.drop('leaf', t + 8.0, t + 10.0, (6.7, 12.9, 1.8), (12.0, 13.4, 4.0), scale=1.4)
    F(O, t + 6.0, 'smile', 'open', 'up')
    S(s, t + 5.4, ['owl'], 'medium')
    O.hold(t + 9.4, t + 64.0, 'whistle', 'L')
    O.gesture(t + 9.6, t + 10.6, 'cover_mouth', hand='L')
    s.sfx(t + 9.8, 'whistle', 1.0)
    S(s, t + 9.6, ['owl'], 'close')
    # Kaalu's perfect launch
    C.gesture(t + 11.0, t + 30.0, 'hold_up', hand='R')
    s.kite(t + 11.0, t + 46.0, 'dragon_kite', C, keys=[(t + 11.0, (3.6, 10.2, 1.0)), (t + 13.6, (4.6, 11.4, 5.0)), (t + 46.0, (5.6, 12.0, 7.0))], scale=1.3)
    s.sfx(t + 11.4, 'whoosh_up', 0.9)
    S(s, t + 11.0, ['crocodile'], 'full')
    s.crowd_react(t + 13.6, t + 16.0, 'clap', 'crocodile')
    s.sfx(t + 13.8, 'cheer', 0.7)
    C.gesture(t + 14.4, t + 15.8, 'brush_shoulders', hand='L')
    F(C, t + 14.4, 'smirk', 'open', 'sly')
    S(s, t + 14.4, ['crocodile'], 'medium')
    # Kiki's neat little kite
    s.kite(t + 16.6, t + 46.0, 'mini_kite', K, keys=[(t + 16.6, (-2.6, 9.4, 0.8)), (t + 18.6, (-1.6, 10.6, 4.6)), (t + 46.0, (-1.0, 11.0, 5.4))], scale=1.8)
    K.gesture(t + 16.6, t + 46.0, 'hold_up', hand='R')
    s.sfx(t + 16.8, 'whoosh_up', 0.7)
    S(s, t + 16.6, ['redpanda'], 'full')
    s.crowd_react(t + 18.6, t + 20.6, 'clap', 'redpanda')
    # Pando's turn... everybody laughs at the patchwork kite
    P.walk(t + 21.0, t + 22.6, (-1.8, 9.6))
    S(s, t + 21.0, ['panda'], 'full')
    s.crowd_react(t + 23.0, t + 26.0, 'laugh', 'panda')
    s.sfx(t + 23.0, 'laugh', 1.0)
    C.laugh(t + 23.2, t + 25.6)
    S(s, t + 23.2, ['crocodile'], 'medium')
    F(P, t + 25.8, 'frown', 'open', 'sad', 'sweat', 1.4)
    S(s, t + 25.8, ['panda'], 'close')
    K.gesture(t + 27.4, t + 28.8, 'thumbs_up', hand='L')
    F(K, t + 27.4, 'grin', 'happy', 'up')
    S(s, t + 27.4, ['redpanda'], 'medium')
    F(P, t + 29.0, 'grin', 'angry', 'angry')
    P.squash(t + 29.2, 1.1, 0.6)
    S(s, t + 29.0, ['panda'], 'medium')
    # run against the wind... the kite rises...
    s.music(t + 30.4, 'adventure')
    P.run(t + 30.6, t + 33.0, (-6.6, 9.6))
    kp = s.kite(t + 30.6, t + 37.0, 'big_kite', P, keys=[(t + 30.6, (-1.0, 9.8, 0.6)), (t + 33.0, (-3.6, 10.6, 4.0)), (t + 37.0, (-3.0, 11.0, 5.6))], scale=1.1)
    s.sfx(t + 32.0, 'whoosh_up', 0.9)
    S(s, t + 30.6, ['panda'], 'full', 0.6)
    s.crowd_react(t + 33.4, t + 36.0, 'surprise', 'panda')
    s.sfx(t + 33.6, 'ooh', 0.9)
    s.shot_rect(t + 33.4, -9.0, 2.0, 10.6, -0.3, 6.6)
    F(P, t + 34.0, 'grin', 'happy', 'up')
    # A HUGE GUST - the kite lifts PANDO into the sky!
    gust(s, t + 37.0, 1.4)
    s.music(t + 37.0, 'tension')
    P.rise(t + 37.4, t + 44.0, 0.0, 6.0)
    P.slide(t + 37.4, t + 44.0, (-3.6, 10.6), (4.0, 12.0))
    P.mode(t + 38.0, TD, 'float')
    F(P, t + 37.4, 'wow', 'wide', 'up', '!', 1.4)
    s.kite(t + 37.0, TD, 'big_kite', P, follow=P, off=(0.5, 0.1, 2.9), scale=1.1, wobble=0.25)
    s.shot_rect(t + 37.4, -9.0, 6.0, 11.0, -0.3, 9.6)
    s.crowd_react(t + 38.0, t + 43.0, 'gasp', 'panda')
    s.sfx(t + 38.6, 'ooh', 1.0)
    O.gesture(t + 39.0, t + 40.0, 'cover_eyes')
    S(s, t + 40.0, ['owl'], 'medium')
    F(O, t + 40.0, 'wow', 'wide', 'up', '!', 1.0)
    K.jump(t + 40.4, 0.6, 0.5)
    F(K, t + 40.4, 'wow', 'wide', 'up', '!', 1.0)
    S(s, t + 41.2, ['redpanda'], 'medium')
    S(s, t + 42.6, ['panda'], 'full', 0.8)
    P.gesture(t + 42.6, TD, 'hold_up', hand='R')
    # Kaalu laughs... and the gust takes HIS kite too!
    C.laugh(t + 45.0, t + 47.0)
    s.sfx(t + 45.2, 'laugh', 0.8)
    S(s, t + 45.0, ['crocodile'], 'medium')
    gust(s, t + 47.0, 1.0)
    s.kite(t + 47.0, t + 52.0, 'dragon_kite', C, keys=[(t + 47.0, (5.6, 12.0, 7.0)), (t + 52.0, (18.0, 13.0, 9.0))], scale=1.3)
    C.mode(t + 47.4, t + 50.0, 'pull', side=1)
    F(C, t + 47.4, 'wow', 'wide', 'up', '!', 1.0)
    C.run(t + 50.0, t + 54.0, (18.0, 10.4))
    s.sfx(t + 50.2, 'whoosh', 0.8)
    S(s, t + 47.4, ['crocodile'], 'full', 0.6)
    # Kiki runs after Pando
    K.gesture(t + 52.0, t + 53.0, 'point', at='right', hand='R')
    F(K, t + 52.0, 'frown', 'angry', 'angry')
    K.run(t + 53.4, t + 58.0, (18.0, 9.4))
    S(s, t + 53.0, ['redpanda'], 'full', 0.8)
    s.crowd_react(t + 54.0, t + 58.0, 'look', 'redpanda')
    # Pando floats away over the hill...
    P.rise(t + 50.0, t + 70.0, 6.0, 7.0)
    P.slide(t + 50.0, t + 76.0, (20.0, 12.4))
    S(s, t + 58.4, ['panda'], 'medium', 1.0)
    F(P, t + 58.4, 'wavy', 'wide', 'up', 'sweat', 1.6)
    s.shot_rect(t + 62.0, -4.0, 16.0, 14.0, 2.0, 12.0, move=3.0)
    S(s, t + 66.0, ['panda'], 'medium', 1.0)
    F(P, t + 68.0, 'grin', 'heart', 'up')
    P.gesture(t + 68.0, t + 70.0, 'wave', hand='L')
    s.shot_rect(t + 70.0, 8.0, 26.0, 16.0, 3.0, 13.0, move=3.0)
    dip(s, TD)


# ============================================================================= D: floating market (flight)
def part_d(s, P, K, HB, BR):
    t = TD
    P.teleport(t, -14.0, 13.4)
    P.rise(t, t + 0.01, 5.4, 5.4)
    P.mode(t, t + 26.4, 'float')
    P.mode(t + 37.4, TE, 'float')
    P.gesture(t, TE, 'hold_up', hand='R')
    s.kite(t, TE, 'big_kite', P, follow=P, off=(0.5, 0.1, 2.9), scale=1.1, wobble=0.25)
    K.teleport(t, -15.0, 8.6)
    s.music(t, 'adventure')
    s.shot_rect(t, -12.0, 12.0, 14.0, -0.3, 8.0)
    P.slide(t + 0.0, t + 8.0, (-4.0, 13.0))
    S(s, t + 3.0, ['panda'], 'medium', 0.8)
    F(P, t + 3.0, 'wow', 'wide', 'up')
    K.run(t + 2.0, t + 6.0, (-6.0, 8.6))
    S(s, t + 6.0, ['redpanda'], 'full', 0.6)
    F(K, t + 6.0, 'frown', 'wide', 'up', 'sweat', 1.2)
    # Pando waves at the fruit sellers
    P.gesture(t + 8.4, t + 9.8, 'wave', hand='L')
    F(P, t + 8.4, 'grin', 'happy', 'up')
    S(s, t + 8.4, ['panda'], 'medium')
    s.shot_rect(t + 10.0, -10.0, 2.0, 12.4, -0.3, 4.0)
    # he swoops low over the mango boat... and grabs a mango
    P.rise(t + 10.4, t + 13.0, 5.4, 1.2)
    P.slide(t + 10.4, t + 13.0, (-6.4, 12.9))
    s.music(t + 10.4, 'silly')
    S(s, t + 11.0, ['panda'], 'full', 0.6)
    P.gesture(t + 13.0, t + 13.8, 'reach', at=(-6.6, 12.5, 0.7), hand='L')
    P.hold(t + 13.6, t + 18.4, 'mango', 'L')
    s.sfx(t + 13.6, 'pop', 0.7)
    F(BR, t + 13.8, 'frown', 'angry', 'angry', 'anger', 1.4)
    BR.gesture(t + 13.8, t + 15.2, 'stop', hand='R')
    S(s, t + 13.6, ['panda'], 'medium')
    s.shot_rect(t + 14.4, -9.4, -3.6, 12.6, -0.3, 3.6)
    P.rise(t + 15.4, t + 18.0, 1.2, 5.4)
    P.slide(t + 15.4, t + 18.0, (-4.0, 13.0))
    s.sfx(t + 15.4, 'whoosh_up', 0.6)
    F(P, t + 15.6, 'innocent', 'happy', 'up')
    eat(s, P, t + 16.4, 'mango', 2, hand='L')
    BR.laugh(t + 16.6, t + 18.4)
    BR.gesture(t + 18.4, t + 19.6, 'wave_both')
    S(s, t + 16.6, ['panda'], 'medium', 0.6)
    t = t + 10.0
    # the wind drops... down... into the MELON boat
    s.music(t + 12.0, 'silly')
    P.ok_water = [(t + 12.0, t + 31.0)]
    P.rise(t + 12.0, t + 16.4, 5.4, 0.55)
    P.slide(t + 12.0, t + 16.4, (0.4, 12.05))
    F(P, t + 12.0, 'o', 'wide', 'up', '!', 1.0)
    S(s, t + 12.4, ['panda'], 'medium', 0.8)
    s.sfx(t + 16.4, 'splat', 1.1)
    s.sfx(t + 16.5, 'splash', 0.9)
    s.shake(t + 16.4, 6, 0.3)
    P.squash(t + 16.4, 0.8, 0.3)
    for k in range(3):
        s.drop('watermelon', t + 16.4, t + 17.4, (0.4 + (k - 1) * 0.4, 12.1, 1.0), (0.4 + (k - 1) * 0.5, 12.1, 2.6), arc=0.6, scale=1.5)
        s.drop('watermelon', t + 17.4, t + 18.2, (0.4 + (k - 1) * 0.5, 12.1, 2.6), (0.4 + (k - 1) * 0.6, 12.35, 0.55), scale=1.5, stay=12.0)
    s.sfx(t + 18.2, 'boing', 0.8)
    s.shot_rect(t + 16.2, -3.6, 4.4, 12.0, -0.3, 4.2)
    # Hippo the boatman is VERY surprised
    S(s, t + 18.6, ['hippo'], 'close')
    F(HB, t + 18.6, 'wow', 'wide', 'up', '!', 1.2)
    HB.jump(t + 18.8, 0.3, 0.4)
    S(s, t + 20.2, ['panda'], 'medium')
    F(P, t + 20.2, 'innocent', 'open', 'up', 'sweat', 1.2)
    P.gesture(t + 20.4, t + 21.6, 'wave', hand='L')
    # sorry... and a melon slice for the road (he eats when he's nervous)
    HB.laugh(t + 22.0, t + 23.6)
    s.sfx(t + 22.2, 'laugh', 0.7)
    HB.gesture(t + 23.8, t + 25.0, 'offer', hand='L')
    P.hold(t + 25.0, t + 44.0, 'watermelon', 'L')
    s.sfx(t + 25.0, 'pop', 0.6)
    S(s, t + 22.0, ['hippo', 'panda'], 'medium')
    F(P, t + 25.4, 'grin', 'heart', 'up', 'heart', 1.0)
    # another gust - up he goes again!
    gust(s, t + 27.0, 1.2)
    s.music(t + 27.0, 'adventure')
    P.rise(t + 27.4, t + 31.0, 0.55, 5.0)
    P.slide(t + 27.4, t + 40.0, (16.0, 12.6))
    F(P, t + 27.4, 'wow', 'wide', 'up', '!', 1.0)
    s.shot_rect(t + 27.4, -4.0, 8.0, 12.0, -0.3, 8.0)
    HB.gesture(t + 28.4, t + 31.0, 'wave_both')
    S(s, t + 31.0, ['panda'], 'medium', 0.8)
    F(P, t + 32.0, 'chew', 'happy', 'up')
    P.gesture(t + 32.0, t + 34.0, 'eat', hand='L')
    s.sfx(t + 32.4, 'crunch', 0.7)
    s.sfx(t + 33.2, 'crunch', 0.7)
    # Kiki runs along the shore, jumps over a lantern pole... keeps going
    K.run(t + 30.0, t + 40.0, (14.0, 8.6))
    S(s, t + 34.0, ['redpanda'], 'full', 0.8)
    S(s, t + 37.4, ['panda'], 'medium', 0.8)
    s.shot_rect(t + 40.0, 4.0, 18.0, 12.0, -0.3, 9.0, move=2.0)
    K.walk(t + 40.6, t + 41.8, (14.6, 8.6))
    K.mode(t + 42.0, t + 44.0, 'shiver')
    F(K, t + 42.0, 'frown', 'closed', 'sad', 'sweat', 1.2)
    S(s, t + 42.0, ['redpanda'], 'medium')
    # a fish jumps up and steals the melon slice!
    P.teleport(t + 44.0, 8.0, 13.2)
    P.rise(t + 44.0, t + 44.01, 4.4, 4.4)
    P.slide(t + 44.0, t + 56.0, (20.0, 13.6))
    s.drop('fish', t + 44.6, t + 45.6, (9.0, 13.2, 0.0), (9.5, 13.23, 4.0), arc=0.8, scale=1.8)
    s.sfx(t + 44.6, 'splash', 0.8)
    s.drop('fish', t + 45.6, t + 46.8, (9.5, 13.23, 4.0), (11.0, 13.2, 0.0), arc=0.8, scale=1.8)
    s.drop('watermelon', t + 45.6, t + 46.8, (9.6, 13.2, 4.6), (11.0, 13.2, 0.0), arc=0.8, scale=1.3)
    s.sfx(t + 46.8, 'splash', 0.8)
    F(P, t + 45.8, 'wow', 'wide', 'angry', 'anger', 1.4)
    S(s, t + 44.4, ['panda'], 'medium', 0.8)
    s.sfx(t + 46.0, 'gulp', 0.7)
    F(P, t + 48.0, 'laugh', 'happy', 'up')
    P.laugh(t + 48.0, t + 50.0)
    K.run(t + 46.0, t + 54.0, (24.0, 8.6))
    S(s, t + 50.0, ['redpanda'], 'full', 0.8)
    s.caption(t + 56.0, t + 59.6, 'Meanwhile, at the lighthouse...')
    s.shot_rect(t + 54.0, 6.0, 26.0, 13.0, 1.0, 11.0, move=2.0)
    dip(s, TE)


# ============================================================================= E: lighthouse beach (the rescue)
def part_e(s, P, K, C):
    t = TE
    C.teleport(t, RAIL[0], RAIL[1])
    C.rise(t, t + 0.01, RAIL[2], RAIL[2])
    C.mode(t, t + 30.0, 'upside')
    C.ok_water = [(t, t + 34.0)]
    s.prop('dragon_kite', t, t + 40.0, LH[0] - 0.4, LH[1] - 0.1, 8.0, scale=1.3, var=1)
    s.music(t, 'tension', 0.8)
    s.shot_rect(t, -6.0, 14.0, 16.0, -0.3, 11.0)
    s.sfx(t + 1.0, 'squawk', 0.4)
    S(s, t + 3.4, ['crocodile'], 'medium')
    F(C, t + 3.4, 'cry', 'cry', 'sad', 'sweat', 1.6)
    s.sfx(t + 3.8, 'aww', 0.8)
    C.gesture(t + 5.0, t + 7.0, 'wave_both')
    # Pando floats in from the left
    P.teleport(t, -14.0, 13.2)
    P.rise(t, t + 0.01, 4.6, 4.6)
    P.mode(t, t + 42.0, 'float')
    P.gesture(t, t + 42.0, 'hold_up', hand='R')
    s.kite(t, t + 42.0, 'big_kite', P, follow=P, off=(0.5, 0.1, 2.9), scale=1.1, wobble=0.25)
    s.spin_drop('big_kite', t + 42.0, t + 43.0, (3.5, 11.3, 2.9), (4.4, 11.8, 0.0), scale=1.1, turns=0.0, stay=30.0)
    P.slide(t + 2.0, t + 10.0, (-3.0, 13.2))
    S(s, t + 7.4, ['panda'], 'medium', 0.6)
    F(P, t + 8.0, 'o', 'wide', 'up', '!', 1.0)
    P.look_at(t + 8.0, t + 12.0, 'crocodile')
    s.shot_rect(t + 9.6, -6.0, 10.0, 14.0, -0.3, 10.0)
    # the contest... or help Kaalu? (thinks... looks back at the hill... decides)
    S(s, t + 12.0, ['panda'], 'close')
    P.gesture(t + 12.0, t + 14.0, 'think', hand='L')
    P.emote(t + 12.0, t + 14.0, '?')
    P.face(t + 14.2, -0.8)
    F(P, t + 14.2, 'frown', 'open', 'sad')
    s.sfx(t + 14.6, 'tick', 0.6)
    P.face(t + 15.6, 0.6)
    F(P, t + 16.0, 'grin', 'angry', 'angry', 'idea', 1.2)
    s.sfx(t + 16.0, 'ding', 0.9)
    s.music(t + 16.4, 'adventure')
    # he leans and steers the kite to the lighthouse
    P.slide(t + 16.6, t + 24.0, (RAIL[0] - 0.05, RAIL[1] - 0.25))
    P.rise(t + 16.6, t + 24.0, 4.6, 3.75)
    S(s, t + 17.0, ['panda'], 'medium', 0.8)
    s.shot_rect(t + 20.6, 2.0, 11.0, 13.6, 2.0, 9.0)
    # Kaalu grabs him... lets go of the railing... climbs on his back
    C.gesture(t + 24.0, t + 26.0, 'reach', at='panda')
    P.gesture(t + 24.0, t + 26.0, 'hold_up')
    s.sfx(t + 25.0, 'boing', 0.7)
    S(s, t + 24.0, ['crocodile', 'panda'], 'medium')
    C.teleport(t + 29.9, RAIL[0] - 0.05, RAIL[1] - 0.25)
    C.carried_by(t + 30.0, t + 47.0, P, dx=-0.35, dD=0.12, h=0.6)
    C.gesture(t + 30.0, t + 47.0, 'hug')
    s.sfx(t + 30.0, 'whoosh', 0.7)
    F(C, t + 30.4, 'o', 'wide', 'up', 'sweat', 1.4)
    S(s, t + 30.4, ['panda'], 'full')
    # too heavy for one kite - they sink slowly... like a parachute
    s.music(t + 32.0, 'silly')
    P.rise(t + 32.0, t + 42.0, 3.75, 0.0)
    P.slide(t + 32.0, t + 42.0, (3.0, 11.2))
    F(P, t + 32.4, 'wavy', 'closed', 'angry')
    s.sfx(t + 32.4, 'slide_down', 0.8)
    s.shot_rect(t + 33.0, -2.0, 10.0, 12.0, -0.3, 9.0, move=2.0)
    S(s, t + 37.0, ['panda'], 'full', 0.8)
    s.sfx(t + 42.0, 'thump', 1.0)
    s.shake(t + 42.0, 4, 0.3)
    P.squash(t + 42.0, 0.85, 0.3)
    s.prop('dust', t + 42.0, t + 42.7, 3.0, 11.1, 0.2, scale=2.4)
    S(s, t + 42.4, ['panda', 'crocodile'], 'medium')
    hop_off(C, t + 47.0, (2.65, 11.32, 0.6), (1.6, 10.8))
    # the dragon kite slips off the lighthouse... BONK on Kaalu's head
    s.spin_drop('dragon_kite', t + 48.0, t + 49.6, (LH[0] - 0.4, LH[1] - 0.1, 8.0), (1.7, 10.75, 1.7), scale=1.3, turns=1, var=1)
    s.sfx(t + 49.6, 'bonk', 1.0)
    C.squash(t + 49.6, 0.8, 0.3)
    C.emote(t + 49.8, t + 51.8, 'stars')
    F(C, t + 49.8, 'flat', 'dizzy', 'up')
    s.shot_rect(t + 47.6, -2.0, 6.0, 11.0, -0.3, 6.0)
    P.laugh(t + 51.0, t + 53.0)
    s.sfx(t + 51.2, 'laugh', 0.8)
    S(s, t + 51.0, ['panda'], 'medium')
    # Kiki arrives, out of breath, and hugs Pando
    K.teleport(t, -16.0, 9.6)
    K.run(t + 52.0, t + 56.4, (4.2, 10.8))
    S(s, t + 54.0, ['redpanda'], 'full', 0.6)
    K.gesture(t + 56.6, t + 59.0, 'hug')
    P.gesture(t + 56.6, t + 59.0, 'hug')
    F(K, t + 56.6, 'smile', 'closed', 'up', 'heart', 1.6)
    s.music(t + 56.6, 'happy')
    S(s, t + 56.6, ['panda', 'redpanda'], 'medium')
    # Kaalu is sorry - he offers his paw. Hug!
    C.walk(t + 59.4, t + 60.6, (2.2, 10.9))
    S(s, t + 59.4, ['crocodile'], 'medium')
    F(C, t + 60.6, 'frown', 'open', 'sad', 'sweat', 1.4)
    C.gesture(t + 61.0, t + 62.6, 'offer', hand='R')
    s.sfx(t + 61.2, 'aww', 0.7)
    P.walk(t + 62.6, t + 63.2, (2.8, 11.1))
    P.gesture(t + 63.2, t + 65.6, 'hug')
    C.gesture(t + 63.2, t + 65.6, 'hug')
    F(C, t + 63.2, 'smile', 'closed', 'up', 'heart', 1.4)
    S(s, t + 63.2, ['panda', 'crocodile'], 'medium')
    # ...but the contest! It's getting dark.
    F(P, t + 66.4, 'frown', 'open', 'sad')
    P.look_at(t + 66.4, t + 69.0, (-20.0, 14.0, 4.0))
    S(s, t + 66.4, ['panda'], 'close')
    s.sfx(t + 66.8, 'tick', 0.6)
    F(C, t + 68.6, 'grin', 'wide', 'up', 'idea', 1.2)
    s.sfx(t + 68.6, 'ding', 0.9)
    C.hold(t + 69.4, t + 92.0, 'dragon_kite', 'L')
    C.gesture(t + 69.4, t + 71.6, 'hold_up', hand='L')
    s.prop('dragon_kite', t + 49.6, t + 69.4, 0.9, 10.6, 0.0, scale=1.3, var=1)
    P.gesture(t + 70.0, t + 71.6, 'hold_up', hand='R')
    S(s, t + 69.4, ['crocodile', 'panda'], 'medium')
    for a in (P, K, C):
        F(a, t + 72.0, 'grin', 'happy', 'up', 'notes', 1.2)
    s.music(t + 72.4, 'adventure')
    P.hold(t + 73.0, TF + 12.0, 'big_kite', 'R')
    P.walk(t + 73.0, t + 82.0, (-16.0, 9.9))
    K.run(t + 73.0, t + 80.0, (-16.0, 9.5))
    C.walk(t + 73.2, t + 82.0, (-16.0, 10.3))
    S(s, t + 73.0, ['panda', 'crocodile'], 'full', 0.8)
    s.caption(t + 82.0, t + 86.0, 'Back on Windy Hill, that night...')
    s.shot_rect(t + 80.0, -14.0, 4.0, 14.0, 1.0, 10.0, move=3.0)
    dip(s, TF)


# ============================================================================= F: Windy Hill at night (finale)
def part_f(s, P, K, C, O, crowd):
    t = TF
    P.teleport(t, -14.0, 9.8)
    K.teleport(t, -13.0, 9.2)
    C.teleport(t, -15.0, 10.4)
    O.teleport(t, 6.4, 12.95)
    O.rise(t, t + 0.01, 0.65, 0.65)
    s.music(t, 'sleepy', 0.6)
    s.shot_rect(t, -12.0, 12.0, 13.0, -0.3, 8.0)
    # they arrive with the joined kite: panda + dragon + lanterns
    P.hold(t, t + 10.6, 'big_kite', 'R')
    P.gesture(t, t + 10.6, 'hold_up', hand='R')
    P.walk(t + 0.4, t + 5.0, (-2.6, 9.8))
    K.run(t + 0.4, t + 4.0, (-1.0, 9.2))
    C.walk(t + 0.6, t + 5.4, (-4.6, 10.4))
    S(s, t + 3.4, ['panda', 'crocodile'], 'full', 0.6)
    s.crowd_react(t + 5.0, t + 8.0, 'surprise', 'panda')
    s.sfx(t + 5.2, 'ooh', 0.8)
    O.hold(t + 6.0, t + 9.0, 'whistle', 'L')
    O.gesture(t + 6.6, t + 7.4, 'cover_mouth', hand='L')
    s.sfx(t + 6.8, 'whistle', 0.9)
    S(s, t + 6.0, ['owl'], 'medium')
    # three of them launch it together - the giant lantern kite rises into the night
    s.music(t + 9.0, 'victory')
    for a, to in ((P, (-4.4, 9.8)), (K, (-2.8, 9.2)), (C, (-6.0, 10.4))):
        a.run(t + 9.0, t + 11.0, to)
    kp = s.kite(t + 10.6, t + 104.0, 'big_kite', P, keys=[(t + 10.6, (-1.0, 10.4, 0.6)), (t + 14.0, (0.0, 12.0, 6.0)), (t + 140.0, (1.0, 13.0, 8.0))],
                scale=1.8, var=1, wobble=0.3)
    s.add_string(t + 10.6, t + 30.0, K, kp, 'R')
    s.add_string(t + 10.6, t + 30.0, C, kp, 'L')
    for a, hd in ((P, 'R'), (K, 'R'), (C, 'L')):
        a.gesture(t + 11.0, t + 30.0, 'hold_up', hand=hd)
    s.sfx(t + 11.4, 'whoosh_up', 1.0)
    s.sfx(t + 12.4, 'magic', 0.8)
    s.shot_rect(t + 11.0, -8.0, 6.0, 11.0, -0.3, 10.0)
    s.crowd_react(t + 13.0, t + 18.0, 'cheer', None)
    s.sfx(t + 13.4, 'cheer', 1.0)
    S(s, t + 15.0, ['panda'], 'medium')
    F(P, t + 15.0, 'grin', 'heart', 'up', 'heart', 1.4)
    S(s, t + 16.8, ['crocodile', 'redpanda'], 'medium')
    F(C, t + 16.8, 'laugh', 'happy', 'up')
    F(K, t + 16.8, 'laugh', 'happy', 'up')
    s.shot_rect(t + 18.6, -6.0, 8.0, 13.0, 2.0, 11.0)
    # Owl gives them the BEST TEAMWORK trophy
    s.caption(t + 22.0, t + 25.6, 'BEST TEAMWORK!')
    O.rise(t + 22.0, t + 22.6, 0.65, 0.0)
    O.walk(t + 22.0, t + 25.0, (-3.0, 9.0))
    O.hold(t + 22.0, t + 26.4, 'trophy_big', 'R')
    S(s, t + 22.6, ['owl'], 'full', 0.6)
    O.gesture(t + 25.2, t + 26.4, 'offer', hand='R')
    P.hold(t + 26.4, t + 60.0, 'trophy_big', 'R')
    P.gesture(t + 30.2, t + 33.6, 'hold_up', hand='R')
    s.sfx(t + 26.6, 'tada', 1.0)
    s.crowd_react(t + 26.6, t + 31.0, 'clap', 'panda')
    s.sfx(t + 27.0, 'cheer', 0.9)
    S(s, t + 26.4, ['panda'], 'close')
    for a in (K, C):
        a.gesture(t + 30.2, t + 33.6, 'cheer')
    s.shot_rect(t + 30.2, -8.0, 0.0, 9.6, -0.3, 4.0)
    S(s, t + 33.8, ['crocodile'], 'medium')
    C.gesture(t + 33.8, t + 35.0, 'thumbs_up')
    F(C, t + 33.8, 'grin', 'happy', 'up')
    # everybody lets sky-lanterns float up; Kaalu lifts Kiki on his shoulders to see
    s.music(t + 35.6, 'sleepy', 0.8)
    for k, e in enumerate(crowd):
        x, D, _ = e.world_pos(t + 36.0)
        e.gesture(t + 36.0, t + 37.4, 'arms_up')
        s.drop('lantern_balloon', t + 36.4 + k * 0.4, t + 46.0 + k * 0.4, (x, D, 1.8), (x + 2.0, D + 6.0, 16.0), scale=0.7)
    s.sfx(t + 36.4, 'magic', 0.8)
    s.sfx(t + 38.0, 'aww', 0.8)
    s.shot_rect(t + 36.0, -10.0, 10.0, 14.0, -0.3, 8.0)
    C.walk(t + 37.0, t + 38.0, (-3.4, 9.3))
    K.carried_by(t + 38.4, t + 46.4, C, dx=0.0, dD=0.08, h=1.75)
    s.sfx(t + 38.4, 'boing', 0.6)
    F(K, t + 39.0, 'wow', 'heart', 'up', 'heart', 1.4)
    S(s, t + 39.0, ['crocodile'], 'full')
    s.shot_rect(t + 41.4, -8.0, 8.0, 15.0, 3.0, 13.0, move=2.0)
    S(s, t + 44.4, ['panda'], 'medium')
    F(P, t + 44.4, 'smile', 'heart', 'up')
    hop_off(K, t + 46.4, (-3.4, 9.38, 1.75), (-2.2, 9.0))
    t = t + 12.0
    # Pando sits down hugging the trophy... and falls asleep (of course)
    s.music(t + 36.0, 'sleepy', 0.7)
    P.walk(t + 36.0, t + 37.4, (-5.6, 9.4))
    P.sit(t + 37.6, t + 44.0)
    P.sleep(t + 39.0, t + 44.0)
    s.sfx(t + 39.6, 'snore', 0.8)
    s.sfx(t + 41.2, 'snore', 0.8)
    S(s, t + 37.6, ['panda'], 'medium')
    K.look_at(t + 39.0, t + 42.0, 'panda')
    K.gesture(t + 40.4, t + 41.6, 'cover_mouth', hand='L')
    s.sfx(t + 40.6, 'giggle', 0.6)
    S(s, t + 40.4, ['redpanda'], 'medium')
    # ...and Kiki's kite tangles his toe again - UP he goes!
    kp2 = s.kite(t + 42.0, t + 44.0, 'mini_kite', K, keys=[(t + 42.0, (-3.0, 9.6, 4.0)), (t + 43.4, (-5.2, 9.45, 0.3))], scale=1.6)
    s.sfx(t + 43.4, 'zip', 0.8)
    P.mode(t + 44.0, t + 50.0, 'upside')
    P.rise(t + 44.0, t + 45.4, 0.0, 2.1)
    F(P, t + 44.0, 'o', 'closed', 'neutral')
    P.emote(t + 44.4, t + 49.8, 'zzz')
    kp3 = s.kite(t + 44.0, t + 50.0, 'mini_kite', K, follow=P, off=(0.4, 0.0, 1.5), scale=1.6)
    s.add_string(t + 44.0, t + 50.0, P, kp3, 'foot')
    s.sfx(t + 44.4, 'whoosh_up', 0.8)
    for tk in (45.6, 47.0, 48.4):
        s.sfx(t + tk, 'snore', 1.0)
    s.shot_rect(t + 44.4, -8.4, -2.4, 9.4, -0.3, 4.8)
    s.crowd_react(t + 46.0, t + 49.0, 'laugh', 'panda')
    s.sfx(t + 46.0, 'laugh', 1.0)
    K.laugh(t + 46.0, t + 48.0)
    # Kaalu catches him gently this time
    C.walk(t + 47.0, t + 48.4, (-5.4, 9.3))
    C.gesture(t + 48.4, t + 52.0, 'hold_up')
    P.rise(t + 50.0, t + 50.6, 2.1, 0.0)
    s.sfx(t + 50.6, 'boing', 0.7)
    F(P, t + 50.8, 'o', 'wide', 'up', '?', 1.2)
    S(s, t + 49.4, ['crocodile', 'panda'], 'medium')
    F(P, t + 52.4, 'laugh', 'happy', 'up')
    P.laugh(t + 52.6, t + 54.4)
    s.sfx(t + 52.8, 'laugh', 0.8)
    # dance party under the lantern kite
    s.music(t + 55.0, 'dance')
    line = ((P, (-1.0, 9.6)), (K, (1.0, 9.2)), (C, (-3.2, 10.0)), (O, (2.8, 9.6)))
    for a, (x, D) in line:
        a.walk(t + 55.0, t + 57.0, (x, D))
    for a, st in ((P, 'bounce'), (K, 'hop'), (C, 'twist'), (O, 'arms')):
        a.dance(t + 57.2, t + 86.0, st)
    s.crowd_react(t + 57.2, t + 86.0, 'cheer', 'panda')
    shots = [(57.2, 'rect'), (59.8, ['panda'], 'medium'), (62.4, ['redpanda', 'owl'], 'medium'), (65.0, ['crocodile'], 'medium'),
             (67.6, 'sky'), (70.2, ['panda', 'crocodile'], 'medium'), (72.8, ['panda'], 'close'), (75.4, 'rect'),
             (78.0, ['owl', 'redpanda'], 'medium'), (80.6, 'sky')]
    for sh in shots:
        if sh[1] == 'rect':
            s.shot_rect(t + sh[0], -7.0, 6.0, 10.0, -0.4, 5.0, move=0.8)
        elif sh[1] == 'sky':
            s.shot_rect(t + sh[0], -6.0, 8.0, 13.0, 2.0, 11.0, move=0.8)
        else:
            S(s, t + sh[0], sh[1], sh[2], 0.6)
    tE = t + 83.4
    s.music(tE, 'happy', 0.8)
    for a in (P, K, C, O):
        a.gesture(tE + 0.6, tE + 16.0, 'wave_both')
        F(a, tE + 0.6, 'grin', 'happy', 'up')
    s.shot_rect(tE, -6.0, 6.0, 10.0, -0.4, 7.0, move=0.8)
    s.end_card(tE + 0.8, tE + 6.4, 'The End', 'Help even your rival - together we fly highest!')
    s.subscribe_full(tE + 6.4, 'panda')
    return tE + 9.4


# ============================================================================= build
def build():
    s = Story('The Panda Who Flew Away', duration=TF + 100.0, seed=112, bpm=116)
    s.lighting = True
    meadow(s, TA)
    orchard(s, TB)
    windy_hill(s, TC)
    market_lake(s, TD)
    lighthouse_beach(s, TE)
    windy_hill(s, TF, night=True)

    P = s.add('panda', x=1.7, D=9.95)
    K = s.add('redpanda', x=7.0, D=9.4)
    C = s.add('crocodile', x=14.0, D=9.6)
    O = s.add('owl', x=6.4, D=12.95)
    HB = s.add('hippo', x=BOATS[1][0] + 1.1, D=BOATS[1][1] + 0.05)
    K.hide(0.0, TA + 4.2)
    C.hide(0.0, TA + 42.0)
    C.hide(TA + 56.0, TC)
    C.hide(TC + 66.0, TE)
    O.hide(0.0, TC)
    O.hide(TD, TF)
    HB.hide(0.0, TD)
    HB.hide(TE, 1e9)
    HB.ok_water = [(TD, TE)]
    K.hide(TE, TE + 52.0)
    # kite on Kiki at the very start (she flies it from off-screen right)
    K.gesture(TA, TA + 8.0, 'hold_up', hand='R')

    # the festival crowd (watching from behind the contest area)
    crowd = []
    for (kind, x, D, st, kw) in (('deer', -12.6, 14.6, 'clap', {}), ('zebra', -10.4, 15.0, 'sway', {}), ('fox', -7.6, 14.8, 'clap', {}),
                                 ('bear', -2.6, 15.2, 'sway', {}), ('fox', 0.4, 14.8, 'clap', dict(female=True)),
                                 ('giraffe', 10.6, 15.6, 'sway', {}), ('deer', 13.4, 14.8, 'clap', dict(female=True)),
                                 ('elephant', -14.8, 15.6, 'sway', {})):
        e = s.extra(kind, x, D, style=st, **kw)
        e.hide(0.0, TC)
        e.hide(TD, TF)
        crowd.append(e)
    # fruit sellers in the other boats
    sellers = []
    for (kind, (x, D, c)) in (('bear', BOATS[0]), ('panda', BOATS[2]), ('deer', BOATS[3])):
        e = s.extra(kind, x + 0.9, D + 0.05, style='watch', female=(kind == 'deer'))
        e.ok_water = [(0.0, 1e9)]
        e.hide(0.0, TD)
        e.hide(TE, 1e9)
        sellers.append(e)

    part_a(s, P, K, C)
    part_b(s, P, K)
    part_c(s, P, K, C, O, crowd)
    part_d(s, P, K, HB, sellers[0])
    part_e(s, P, K, C)
    end = part_f(s, P, K, C, O, crowd)
    # small subscribe pop-up in the middle of the video (~4 min)
    s.subscribe(TC + 72.4, 'panda')
    s.duration = end
    s.thumbnail(TC + 52.0, 'PANDA CAN FLY?!', 'The Panda Who Flew Away', rect=(-6.0, 6.0, 11.0, 2.2, 10.4),
                faces={'panda': dict(mouth='wow', eyes='wide', brows='up')})
    return s
