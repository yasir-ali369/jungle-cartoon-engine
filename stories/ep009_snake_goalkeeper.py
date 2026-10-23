"""EP009 — Nobody Picked the Snake (Snake Goalkeeper!)  (~8:40)   FOOTBALL JUNGLE

Jungle football day. Zebra is the referee (his stripes = a referee shirt) and blows his whistle at EVERYTHING - he even
shows a yellow card to a falling coconut. Silku the Snake wants to play, but everybody screams "SNAKE!" and runs - and
Silku looks behind himself and runs too (running gag). At team selection nobody picks him. Lion's super-kick sends the
only match ball far out of the stadium, and the final is at sunset! Zebra must fetch it; Silku begs to come along.
Autumn forest (ball stuck in a hollow log - only Silku fits inside; Zebra slips into a leaf pile), lotus lake (Silku
becomes a bridge, giggles when Zebra's hooves tickle him -> Zebra splashes in; a frog sits on the ball, Zebra shows him
a red card, Silku trades a lotus flower for the ball), temple ruins (baby monkeys play keep-away; Zebra cards a stone
statue; Silku's spring launches Zebra - bonk - then Silku's lasso tail gets the ball off a ledge), cactus desert at
sunset (the ball rolls towards a cactus - Silku's last-second dive saves it), ride home on Zebra's back. In the final the
goalkeeper Hippo fell asleep in the net, so Zebra makes Silku the keeper: last penalty, Lion's super-kick, Silku springs
up and SAVES it. Biggest laugh: Silku's tongue tickles Zebra's nose, ACHOO, the whistle flies into sleeping Hippo's mouth
and every snore goes "TWEET!".
Running gags: Zebra's cards for everything, "SNAKE!" + Silku looks behind him, Silku's body as a tool (bridge, spring,
lasso, muffler).
"""
import math
from engine import *
from engine.canvas import lerp

BALL = 'football'
BS = 1.6              # ball scale (radius 0.13 * 1.6 = 0.21 m)
BR = 0.13 * BS


def F(a, t, m=None, e=None, b=None, emo=None, d=1.2, look=None):
    kw = {k: v for k, v in (('mouth', m), ('eyes', e), ('brows', b), ('look', look)) if v is not None}
    if kw:
        a.expr(t, **kw)
    if emo:
        a.emote(t, t + d, emo)


def S(s, t, on, size='medium', move=0.0, **kw):
    s.shot(t, on=on if isinstance(on, list) else [on], size=size, move=move, **kw)


def dust(s, t0, t1, x0, x1, D, n=4, scale=1.6):
    for k in range(n):
        u = k / max(1, n - 1)
        tk = t0 + (t1 - t0) * u
        s.prop('dust', tk, tk + 0.55, x0 + (x1 - x0) * u, D + 0.05, 0.0, scale=scale * (0.8 + 0.3 * (k % 2)), var=k)


def splashes(s, a, t0, t1, every=0.5, scale=1.3):
    t, k = t0, 0
    while t < t1:
        s.on_actor('splash', t, t + 0.35, a, dh=0.15, scale=scale + 0.2 * (k % 2), var=k)
        s.sfx(t, 'splash', 0.3)
        t += every
        k += 1


def drips(s, a, t0, t1, dh=1.5, every=0.6):
    t, k = t0, 0
    while t < t1:
        s.on_actor('splash', t, t + 0.3, a, dh=dh, scale=0.8, var=k)
        t += every
        k += 1


def whistle(s, z, t, card=None, at=None, g=1.0):
    """Zebra blows the whistle (whistle in his LEFT hand) and optionally shows a card (RIGHT hand)"""
    z.gesture(t - 0.2, t + 0.8, 'cover_mouth', hand='L')
    z.squash(t, 1.06, 0.4)
    F(z, t, 'o', 'closed', 'angry')
    s.sfx(t, 'whistle', g)
    if card:
        z.hold(t + 0.8, t + 2.6, card, 'R')
        z.gesture(t + 0.8, t + 2.6, 'point' if at else 'hold_up', **({'at': at, 'hand': 'R'} if at else {'hand': 'R'}))
        F(z, t + 0.8, 'frown', 'open', 'angry')
        s.sfx(t + 0.9, 'ding', 0.6)


def scare(s, sn, t, runners, crowd=True):
    """everybody screams SNAKE! and runs; Silku looks behind himself... and runs too"""
    s.sfx(t, 'crowd_scream', 1.2)
    if crowd:
        s.crowd_react(t, t + 2.4, 'surprise', 'snake')
    for (a, to, d) in runners:
        F(a, t, 'wow', 'wide', 'up', '!', 1.0)
        a.jump(t + 0.05, 0.5, 0.4)
        a.run(t + 0.6, t + 0.6 + d, to)
    F(sn, t + 0.4, 'o', 'open', 'up', '?', 1.0)
    sn.face(t + 0.6, -0.9)
    sn.face(t + 1.2, 0.9)
    sn.face(t + 1.8, 0.0)
    F(sn, t + 2.0, 'wow', 'wide', 'up', '!', 1.0)
    s.sfx(t + 2.0, 'hiss', 0.6)


def ball_at(s, t0, t1, x, D, h=0.0, var=0):
    s.prop(BALL, t0, t1, x, D, h + BR, scale=BS, var=var)


def dip(s, t):
    s.fade(t - 0.4, 0.8, 'dip')


TA = 0.0
TB = 94.0
TC = TB + 66.0
TD = TC + 72.0
TE = TD + 70.0
TF = TE + 40.0
TEND = TF + 162.0


# ============================================================================= locations
def stadium(s, t0, sunset=False):
    loc = s.location(t0, name='jungle stadium' + (' sunset' if sunset else ''), sky='sunset' if sunset else 'day',
                     seed=511 if not sunset else 516, mountains='green')
    loc.add('pitch', x=0.0, D=10.4, w=10.0, d=2.4)
    loc.add('goal', x=6.8, D=12.9, shake=[(TF + 119.0, TF + 121.0)] if sunset else [])
    loc.add('goal', x=-8.6, D=12.9)
    loc.add('stands', x0=-15.0, x1=15.0, D=16.2, night=sunset)
    loc.add('scoreboard', x=-4.2, D=14.6, score=[(TF + 60.0, '1', '0'), (TF + 66.0, '1', '1')] if sunset else [])
    loc.add('palm', x=-11.6, D=12.0, coconuts=3 if not sunset else 2)
    loc.add('palm', x=12.2, D=12.4, bend=-1.0)
    if sunset:
        loc.add('lights', points=[(-13.0, 13.6), (-4.0, 14.2), (4.0, 14.2), (13.0, 13.6)], glow=0.3)
    return loc


def autumn_forest(s, t0):
    loc = s.location(t0, name='autumn forest', sky='day', seed=512, mountains='rocky')
    loc.add('autumn_tree', x=-7.4, D=11.4)
    loc.add('autumn_tree', x=7.6, D=13.6, scale=1.2)
    loc.add('autumn_tree', x=-1.2, D=15.6, scale=1.3)
    loc.add('autumn_tree', x=13.0, D=11.0)
    loc.add('hollow_log', x=-1.6, D=10.2, length=2.8)
    loc.add('leaf_pile', x=5.6, D=9.8, scale=1.2, burst=TB + 30.2)
    loc.add('leaf_pile', x=-9.6, D=9.0, scale=0.8)
    loc.add('mushroom', x=2.6, D=11.6)
    loc.add('falling_leaves', n=40)
    loc.scatter_grass(40, avoid=[(-1.6, 10.2, 1.8), (5.6, 9.8, 1.4)])
    return loc


STONES = [(-4.2, 10.3), (-2.8, 10.5), (1.4, 10.6), (2.8, 10.4)]


def lotus_lake(s, t0):
    loc = s.location(t0, name='lotus lake', sky='day', seed=513, mountains='green')
    loc.add('lotus_pond', x=-0.6, D=11.0, r=5.6, rd=2.2, lotus=10, stones=STONES)
    loc.add('banana_tree', x=-9.4, D=10.8)
    loc.add('palm', x=9.4, D=10.4, bend=-1.0)
    loc.add('bush', x=7.2, D=13.8, h=1.1, wide=1.4, flowers=True)
    loc.add('fern', x=-6.4, D=2.6)
    loc.add('fern', x=6.2, D=2.8)
    loc.scatter_grass(50, avoid=[(-0.6, 11.0, 6.4)])
    return loc


def ruins(s, t0):
    loc = s.location(t0, name='temple ruins', sky='day', ground='jungle', seed=514)
    loc.add('ruin_wall', x=-0.6, D=12.6, w=3.0, h=4.2, hh=2.8)
    loc.add('statue', x=5.2, D=10.2)
    loc.add('pillar', x=-6.4, D=10.6, h=2.6)
    loc.add('pillar', x=8.6, D=12.6, h=1.6)
    loc.add('big_tree', x=-10.6, D=14.0)
    loc.add('fern', x=-4.6, D=9.4)
    loc.add('fern', x=-6.4, D=2.6)
    loc.add('fern', x=6.2, D=2.8)
    loc.scatter_grass(40, avoid=[(-0.6, 12.6, 3.6)])
    return loc


def desert(s, t0):
    loc = s.location(t0, name='cactus desert', sky='sunset', ground='sand', seed=515, far_trees=False, mountains='rocky')
    loc.add('dunes', sunset=True)
    loc.add('cactus', x=4.6, D=9.6, h=2.4)
    loc.add('cactus', x=-7.0, D=12.6, h=3.0)
    loc.add('cactus', x=9.6, D=14.0, h=3.4)
    loc.add('rock', x=-3.4, D=11.6, scale=0.8, moss=False)
    return loc


# ============================================================================= A: stadium morning
def part_a(s, Z, SN, L, M, R, H, E, crowd):
    t = TA
    s.music(t, 'happy')
    s.title_card(t + 0.4, t + 3.4, 'Jungle Tales', 'Snake Goalkeeper!')
    # Monkey's kick -> BOING on Hippo's head
    M.run(t + 0.0, t + 1.2, (-1.6, 10.2))
    s.sfx(t + 1.2, 'kick', 1.0)
    s.drop(BALL, t + 1.2, t + 2.0, (-1.3, 10.2, BR), (1.6, 10.6, 2.0), arc=1.0, scale=BS)
    s.shot_rect(t, -4.0, 3.6, 10.4, -0.3, 3.0)
    s.sfx(t + 2.0, 'bonk', 1.0)
    s.sfx(t + 2.05, 'boing', 1.0)
    H.squash(t + 2.0, 0.8, 0.25)
    F(H, t + 2.0, 'wow', 'dizzy', 'up')
    H.fall(t + 2.1, 1.8)
    s.roll(BALL, t + 2.0, t + 3.4, [(1.6, 10.6), (3.4, 11.0)], scale=BS, radius=0.13, bounce=0.4, stay=4.0)
    M.gesture(t + 2.2, t + 3.4, 'cover_mouth')
    F(M, t + 2.2, 'wow', 'wide', 'up')
    # referee Zebra runs in: whistle!
    Z.run(t + 2.6, t + 4.0, (0.2, 9.4))
    S(s, t + 3.4, ['zebra'], 'full')
    whistle(s, Z, t + 4.4)
    S(s, t + 4.4, ['zebra'], 'close')
    # a coconut falls from the palm... Zebra gives it a yellow card
    s.sfx(t + 6.2, 'whoosh_down', 0.8)
    s.drop('coconut', t + 6.2, t + 6.8, (-11.4, 11.95, 5.3), (-10.6, 11.6, 0.0), scale=2.0, stay=86.0)
    s.sfx(t + 6.8, 'thump', 0.8)
    Z.look_at(t + 6.2, t + 10.6, (-10.6, 11.6, 0.2))
    s.shot_rect(t + 6.0, -13.0, -8.0, 11.8, -0.3, 6.0)
    Z.walk(t + 7.0, t + 9.0, (-9.2, 11.0))
    S(s, t + 7.0, ['zebra'], 'full', 0.5)
    whistle(s, Z, t + 9.4, card='ycard', at=(-10.6, 11.6, 0.2))
    S(s, t + 9.4, ['zebra'], 'medium')
    s.shot_rect(t + 11.2, -11.6, -8.0, 11.4, -0.3, 2.4)
    s.sfx(t + 11.4, 'giggle', 0.9)
    s.crowd_react(t + 11.4, t + 13.4, 'laugh', 'zebra')
    # ...and to Hippo for "sleeping on the pitch"
    Z.walk(t + 12.6, t + 15.0, (0.6, 10.2))
    S(s, t + 12.6, ['zebra'], 'full', 0.6)
    whistle(s, Z, t + 15.4, card='ycard', at='hippo')
    F(H, t + 16.0, 'innocent', 'open', 'up', 'sweat', 1.2)
    S(s, t + 15.4, ['zebra', 'hippo'], 'medium')
    # Silku up in the tree watching... he wants to play!
    s.music(t + 18.0, 'happy')
    S(s, t + 18.0, ['snake'], 'medium')
    F(SN, t + 18.0, 'grin', 'heart', 'up', 'heart', 1.4)
    SN.gesture(t + 19.6, t + 21.0, 'wave')
    F(SN, t + 19.6, 'laugh', 'happy', 'up')
    S(s, t + 19.6, ['snake'], 'close')
    SN.rise(t + 21.2, t + 22.6, 3.4, 0.0)
    SN.walk(t + 21.2, t + 22.6, (9.4, 11.0))
    s.sfx(t + 21.2, 'slide_down', 0.9)
    SN.walk(t + 22.8, t + 25.0, (5.6, 10.6))
    S(s, t + 21.2, ['snake'], 'full', 0.5)
    for a in (M, R, L, H):
        a.look_at(t + 24.4, t + 28.0, 'snake')
    S(s, t + 24.4, ['monkey', 'rabbit'], 'medium')
    scare(s, SN, t + 25.4, [(M, (-14.0, 10.0), 1.6), (R, (-15.0, 9.4), 1.4), (L, (-14.6, 11.0), 1.8), (H, (-14.0, 11.6), 2.2), (E, (15.0, 11.4), 2.0)])
    s.shot_rect(t + 25.4, -4.0, 8.0, 10.8, -0.3, 3.6)
    S(s, t + 27.0, ['snake'], 'close')
    SN.face(t + 28.4, -0.8)
    SN.run(t + 28.6, t + 30.0, (-2.0, 10.2))
    s.sfx(t + 28.6, 'whoosh', 0.8)
    s.shot_rect(t + 28.6, -6.0, 6.0, 10.6, -0.3, 3.2)
    # wait... HE is the snake
    SN.slide(t + 30.0, t + 30.4, (-2.4, 10.2))
    SN.face(t + 30.4, 0.0)
    F(SN, t + 30.6, 'o', 'open', 'up', '?', 1.4)
    SN.look_at(t + 30.6, t + 32.2, (-2.0, 9.6, 0.4))
    S(s, t + 30.4, ['snake'], 'close')
    F(SN, t + 32.4, 'innocent', 'open', 'up', 'sweat', 1.2)
    s.sfx(t + 32.6, 'giggle', 0.6)
    s.crowd_react(t + 32.6, t + 34.6, 'laugh', 'snake')
    S(s, t + 32.4, ['snake'], 'medium')
    # they come back slowly, Zebra blows the whistle: TEAMS!
    M.walk(t + 33.0, t + 36.0, (-4.6, 9.4))
    R.walk(t + 33.2, t + 36.2, (-3.4, 9.0))
    L.walk(t + 33.4, t + 36.4, (2.8, 9.6))
    H.walk(t + 33.6, t + 37.0, (-6.0, 10.0))
    E.walk(t + 33.6, t + 37.0, (5.0, 10.4))
    Z.walk(t + 33.0, t + 35.4, (0.4, 9.6))
    SN.walk(t + 33.4, t + 35.8, (-0.8, 11.4))
    for a in (M, R, L, H):
        F(a, t + 33.0, 'flat', 'open', 'sad')
        a.look_at(t + 36.0, t + 50.0, 'snake')
    s.shot_rect(t + 34.6, -7.6, 6.6, 10.4, -0.3, 3.4)
    whistle(s, Z, t + 37.4)
    S(s, t + 37.4, ['zebra'], 'medium')
    # team picking: captains Lion and Monkey point, friends run to their side
    L.gesture(t + 39.6, t + 40.8, 'point', at='elephant', hand='R')
    F(L, t + 39.6, 'grin', 'open', 'up')
    E.walk(t + 40.4, t + 41.6, (4.0, 10.0))
    s.sfx(t + 40.6, 'cheer', 0.5)
    S(s, t + 39.6, ['lion', 'elephant'], 'medium')
    M.gesture(t + 41.8, t + 43.0, 'point', at='rabbit', hand='L')
    R.hop(t + 42.6, t + 43.6, (-4.4, 9.2), height=0.3)
    s.sfx(t + 42.8, 'cheer', 0.5)
    S(s, t + 41.8, ['monkey', 'rabbit'], 'medium')
    SN.gesture(t + 43.6, t + 50.6, 'hold_up', hand='R')
    F(SN, t + 43.6, 'grin', 'wide', 'up')
    for k in range(4):
        SN.jump(t + 43.8 + k * 0.7, 0.25, 0.35)
    S(s, t + 43.6, ['snake'], 'medium')
    M.gesture(t + 45.6, t + 46.6, 'point', at='hippo', hand='L')
    H.walk(t + 46.2, t + 47.6, (-5.6, 9.8))
    S(s, t + 45.6, ['monkey', 'hippo'], 'medium')
    for a in (L, M):
        a.look_at(t + 48.0, t + 50.0, 'snake')
        a.shake_head(t + 48.2, t + 49.4)
    S(s, t + 48.0, ['lion'], 'medium')
    F(SN, t + 50.0, 'frown', 'cry', 'sad', 'sweat', 1.4)
    s.music(t + 50.0, 'sad')
    s.sfx(t + 50.2, 'aww', 0.9)
    SN.sit(t + 51.0, t + 56.0)
    S(s, t + 50.0, ['snake'], 'close')
    Z.look_at(t + 52.0, t + 56.0, 'snake')
    F(Z, t + 52.0, 'flat', 'open', 'sad')
    S(s, t + 52.0, ['zebra'], 'close')
    # match on - Lion's super kick... the ball flies out of the stadium!
    s.music(t + 55.0, 'happy')
    whistle(s, Z, t + 55.0)
    ball_at(s, t + 7.4, t + 58.6, 3.4, 11.0)
    L.walk(t + 54.4, t + 56.0, (2.0, 10.6))
    S(s, t + 55.6, ['lion'], 'full')
    L.squash(t + 57.0, 0.86, 0.5)
    F(L, t + 57.0, 'grin', 'angry', 'angry')
    L.run(t + 57.4, t + 58.6, (3.0, 10.9))
    s.sfx(t + 58.6, 'kick', 1.3)
    s.sfx(t + 58.7, 'whoosh_up', 1.2)
    s.drop(BALL, t + 58.6, t + 61.0, (3.4, 11.0, BR), (16.0, 40.0, 14.0), arc=1e-9, scale=BS)
    s.shake(t + 58.6, 6, 0.3)
    s.shot_rect(t + 58.4, -2.0, 14.0, 14.0, -0.3, 8.6)
    for a in (Z, SN, M, R, H, E):
        a.look_at(t + 59.0, t + 63.6, (16.0, 40.0, 14.0))
        F(a, t + 59.6, 'wow', 'wide', 'up')
    s.crowd_react(t + 59.4, t + 62.0, 'gasp', None)
    s.sfx(t + 61.6, 'ooh', 1.0)
    S(s, t + 61.4, ['zebra', 'lion'], 'medium')
    L.gesture(t + 62.4, t + 63.8, 'scratch', hand='L')
    F(L, t + 62.4, 'innocent', 'open', 'up', 'sweat', 1.2)
    S(s, t + 62.4, ['lion'], 'close')
    # only one ball! Zebra checks the bag... empty
    Z.hold(t + 64.0, t + 67.0, 'bucket', 'R')
    Z.gesture(t + 64.0, t + 67.0, 'hold_up', hand='R')
    F(Z, t + 64.6, 'frown', 'wide', 'sad', 'sweat', 1.4)
    s.sfx(t + 65.0, 'fail', 0.9)
    S(s, t + 64.0, ['zebra'], 'medium')
    # the final is tonight - sign
    s.caption(t + 66.6, t + 69.4, 'The FINAL is at sunset!')
    s.shot_rect(t + 66.4, -7.0, -1.4, 14.6, 0.4, 3.6)
    # referee duty: Zebra goes to find it. Silku wants to come!
    Z.gesture(t + 69.6, t + 71.0, 'thumbs_up', hand='R')
    F(Z, t + 69.6, 'grin', 'angry', 'angry')
    S(s, t + 69.6, ['zebra'], 'medium')
    SN.walk(t + 70.6, t + 72.4, (1.6, 10.0))
    SN.gesture(t + 72.6, t + 75.0, 'hold_up', hand='R')
    F(SN, t + 72.6, 'grin', 'wide', 'up', '!', 1.0)
    for k in range(3):
        SN.jump(t + 72.8 + k * 0.7, 0.3, 0.35)
    S(s, t + 72.4, ['snake', 'zebra'], 'medium')
    Z.gesture(t + 75.2, t + 76.6, 'think')
    F(Z, t + 75.2, 'flat', 'open', 'sly', '?', 1.2)
    S(s, t + 75.2, ['zebra'], 'close')
    F(SN, t + 76.6, 'cry', 'heart', 'sad')
    SN.squash(t + 76.8, 0.92, 1.2)
    s.sfx(t + 76.8, 'aww', 0.9)
    S(s, t + 76.6, ['snake'], 'close')
    Z.nod(t + 78.4, t + 79.4)
    F(Z, t + 78.4, 'smile', 'happy', 'up')
    S(s, t + 78.4, ['zebra'], 'close')
    SN.jump(t + 79.8, 0.9, 0.6)
    SN.gesture(t + 79.8, t + 81.4, 'cheer')
    F(SN, t + 79.8, 'laugh', 'happy', 'up', 'heart', 1.4)
    s.sfx(t + 79.8, 'tada', 0.9)
    S(s, t + 79.8, ['snake', 'zebra'], 'medium')
    Z.walk(t + 82.0, t + 92.0, (16.0, 10.6))
    SN.walk(t + 82.0, t + 92.0, (15.0, 10.0))
    s.music(t + 82.0, 'adventure')
    S(s, t + 82.0, ['zebra', 'snake'], 'full', 0.8)
    s.shot_rect(t + 86.4, 2.0, 16.0, 12.0, -0.3, 5.6, move=1.4)
    dip(s, TB)


# ============================================================================= B: autumn forest
def part_b(s, Z, SN, L, M, R, H, E, crowd):
    t = TB
    Z.teleport(t, -12.4, 9.2)
    SN.teleport(t, -11.0, 8.8)
    s.music(t, 'adventure')
    s.shot_rect(t, -10.0, 10.0, 13.0, -0.4, 6.4)
    Z.walk(t + 0.6, t + 5.2, (-4.2, 9.0))
    SN.walk(t + 0.6, t + 5.0, (-5.4, 8.6))
    S(s, t + 2.6, ['zebra', 'snake'], 'full', 0.6)
    # the ball is inside the hollow log!
    ball_at(s, t, t + 17.4, -0.32, 10.0, 0.18)
    s.sfx(t + 5.4, 'ding', 0.8)
    Z.gesture(t + 5.4, t + 6.8, 'point', at=(-0.3, 10.0, 0.4), hand='R')
    F(Z, t + 5.4, 'wow', 'wide', 'up', '!', 1.0)
    S(s, t + 5.4, ['zebra'], 'medium')
    s.shot_rect(t + 6.8, -3.4, 0.6, 10.2, -0.2, 1.6)
    # Zebra tries to reach in... too narrow - bonk
    Z.walk(t + 8.4, t + 9.6, (0.2, 9.6))
    Z.face(t + 9.6, -0.6)
    Z.gesture(t + 9.8, t + 11.2, 'reach', at=(-0.3, 10.0, 0.4), hand='R')
    s.sfx(t + 10.6, 'bonk', 0.9)
    Z.squash(t + 10.6, 0.85, 0.2)
    F(Z, t + 10.6, 'wow', 'dizzy', 'up', 'stars', 1.4)
    S(s, t + 9.6, ['zebra'], 'medium')
    Z.fall(t + 11.2, 1.4)
    S(s, t + 11.4, ['zebra'], 'close')
    Z.walk(t + 13.0, t + 14.2, (1.8, 9.3))
    # Silku slides in from the other end
    SN.walk(t + 12.4, t + 13.8, (-3.4, 10.0))
    F(SN, t + 12.4, 'grin', 'happy', 'up')
    S(s, t + 12.4, ['snake'], 'full')
    SN.hide(t + 14.0, t + 18.0)
    SN.teleport(t + 14.0, -0.1, 9.9)
    for k in range(4):
        s.sfx(t + 14.2 + k * 0.6, 'rustle', 0.7)
    s.sfx(t + 14.0, 'slither', 0.6)
    s.shot_rect(t + 14.0, -3.6, 1.4, 10.2, -0.2, 1.8)
    # POP - ball out... and down the slope!
    s.sfx(t + 17.4, 'pop', 1.0)
    s.roll(BALL, t + 17.4, t + 20.4, [(-0.1, 9.9), (3.4, 9.6), (7.6, 9.2)], scale=BS, radius=0.13, bounce=0.2)
    SN.walk(t + 18.0, t + 18.6, (0.6, 9.7))
    F(SN, t + 18.2, 'laugh', 'happy', 'up', 'notes', 1.4)
    S(s, t + 17.6, ['snake'], 'medium')
    F(SN, t + 19.4, 'o', 'wide', 'up', '!', 1.0)
    s.shot_rect(t + 19.0, 0.0, 9.0, 9.6, -0.3, 2.6)
    s.prop(BALL, t + 20.4, t + 40.0, 7.6, 9.2, BR, scale=BS)
    # Zebra chases it... slips on the leaves... into the leaf pile!
    Z.run(t + 21.2, t + 23.6, (3.6, 9.6))
    s.sfx(t + 21.2, 'whoosh', 0.8)
    S(s, t + 21.2, ['zebra'], 'full', 0.4)
    Z.slide(t + 23.6, t + 25.0, (5.6, 9.75))
    Z.gesture(t + 23.6, t + 25.0, 'arms_up')
    F(Z, t + 23.6, 'wow', 'wide', 'up')
    s.sfx(t + 23.6, 'slide_up', 0.9)
    s.shot_rect(t + 23.4, 1.4, 8.6, 9.8, -0.3, 2.8)
    Z.hide(t + 25.0, t + 30.2)
    s.sfx(t + 25.0, 'rustle', 1.2)
    s.sfx(t + 25.05, 'thump', 0.8)
    s.shake(t + 25.0, 6, 0.3)
    S(s, t + 26.0, ['snake'], 'close')
    F(SN, t + 26.0, 'o', 'wide', 'up', '?', 1.4)
    s.shot_rect(t + 27.4, 3.6, 7.6, 9.8, -0.2, 2.2)
    s.sfx(t + 27.8, 'rustle', 0.6)
    s.sfx(t + 28.8, 'rustle', 0.6)
    # leaves EXPLODE - Zebra pops up with leaves all over him
    s.sfx(t + 30.2, 'pop', 1.1)
    s.sfx(t + 30.25, 'whoosh_up', 0.9)
    Z.jump(t + 30.2, 0.8, 0.6)
    for k, (dh, dx) in enumerate(((1.95, -0.05), (1.8, 0.15), (1.4, -0.2), (1.0, 0.2))):
        s.on_actor('autumn_leaf', t + 30.2, t + 41.0, Z, dh=dh, dx=dx, scale=1.8, var=k)
    F(Z, t + 30.8, 'flat', 'closed', 'flat')
    s.shot_rect(t + 30.0, 3.4, 7.8, 9.8, -0.3, 3.2)
    SN.laugh(t + 32.4, t + 34.6)
    F(SN, t + 32.4, 'laugh', 'happy', 'up')
    s.sfx(t + 32.4, 'giggle', 1.0)
    S(s, t + 32.4, ['snake'], 'close')
    Z.laugh(t + 34.8, t + 37.0)
    F(Z, t + 34.8, 'laugh', 'happy', 'up')
    s.sfx(t + 34.8, 'laugh', 0.9)
    SN.walk(t + 33.4, t + 34.6, (4.4, 9.2))
    SN.laugh(t + 35.0, t + 37.0)
    S(s, t + 34.8, ['zebra', 'snake'], 'medium')
    for k in range(4):
        s.spin_drop('autumn_leaf', t + 41.0, t + 42.0 + k * 0.2, (5.6 + k * 0.1, 9.7, 1.8), (5.2 + k * 0.3, 9.4, 0.02), arc=0.3, scale=1.8, turns=1, stay=12.0, var=k)
    # Silku picks up the ball with his tail - teamwork!
    SN.walk(t + 37.4, t + 39.6, (7.0, 9.0))
    SN.gesture(t + 39.6, t + 40.0, 'reach', at=(7.6, 9.2, 0.2), hand='R')
    SN.hold(t + 40.0, t + 44.0, BALL, 'R')
    SN.gesture(t + 40.0, t + 44.0, 'hold_up', hand='R')
    s.sfx(t + 40.0, 'pop', 0.8)
    F(SN, t + 40.2, 'grin', 'happy', 'up', 'sparkle', 1.2)
    S(s, t + 37.4, ['snake'], 'full', 0.4)
    S(s, t + 40.4, ['snake'], 'medium')
    Z.walk(t + 41.0, t + 42.6, (6.0, 9.5))
    Z.gesture(t + 42.8, t + 44.0, 'thumbs_up', hand='R')
    F(Z, t + 42.8, 'grin', 'happy', 'up')
    S(s, t + 42.6, ['zebra', 'snake'], 'medium')
    # ...the ball bounces off the tail, rolls away again - towards the lake!
    SN.gesture(t + 44.0, t + 45.4, 'arms_up')
    s.sfx(t + 44.2, 'boing', 0.9)
    F(SN, t + 44.2, 'wow', 'wide', 'up', '!', 1.0)
    s.roll(BALL, t + 44.0, t + 47.0, [(7.4, 9.0), (10.0, 9.4), (16.0, 10.4)], scale=BS, radius=0.13, bounce=0.5, bounces=3)
    s.shot_rect(t + 44.0, 3.0, 13.0, 9.6, -0.3, 3.0)
    for a in (Z, SN):
        a.look_at(t + 45.0, t + 48.0, (16.0, 10.4, 0.2))
    F(Z, t + 47.4, 'flat', 'closed', 'flat')
    Z.gesture(t + 47.6, t + 48.8, 'facepalm', hand='L')
    s.sfx(t + 47.6, 'fail', 0.7)
    S(s, t + 47.4, ['zebra'], 'close')
    Z.run(t + 49.2, t + 55.0, (16.0, 9.6))
    SN.run(t + 49.2, t + 55.0, (15.0, 9.2))
    S(s, t + 49.2, ['zebra', 'snake'], 'full', 0.6)
    s.shot_rect(t + 52.0, 2.0, 16.0, 12.0, -0.3, 6.0, move=1.2)
    # autumn shots of the walk (pad to keep rhythm)
    s.sfx(t + 55.2, 'bird', 0.8)
    dip(s, TC)


# ============================================================================= C: lotus lake
def part_c(s, Z, SN, L, M, R, H, E, crowd, babies):
    t = TC
    Z.teleport(t, -12.6, 9.0)
    SN.teleport(t, -11.2, 8.6)
    s.music(t, 'happy')
    s.float_item(BALL, t, t + 26.0, (0.6, 11.6), (0.05, 11.45), scale=BS, h=0.06)
    s.shot_rect(t, -9.0, 9.0, 13.0, -0.4, 6.0)
    Z.walk(t + 0.6, t + 5.6, (-5.6, 9.6))
    SN.walk(t + 0.6, t + 5.0, (-6.6, 9.2))
    S(s, t + 2.8, ['zebra', 'snake'], 'full', 0.6)
    for a in (Z, SN):
        a.look_at(t + 5.6, t + 8.0, (0.4, 11.5, 0.2))
    Z.gesture(t + 5.8, t + 7.0, 'point', at=(0.4, 11.5, 0.2), hand='R')
    F(Z, t + 5.8, 'o', 'wide', 'up', '!', 1.0)
    S(s, t + 5.8, ['zebra'], 'medium')
    s.shot_rect(t + 7.2, -5.6, 4.6, 11.0, -0.3, 2.4)
    # hop onto the stones... the gap is too big
    Z.leap(t + 9.4, t + 10.0, STONES[0], height=0.5)
    s.sfx(t + 10.0, 'thump', 0.6)
    S(s, t + 9.4, ['zebra'], 'full')
    Z.leap(t + 10.6, t + 11.2, STONES[1], height=0.5)
    s.sfx(t + 11.2, 'thump', 0.6)
    Z.mode(t + 11.6, t + 13.6, 'tremble')
    Z.look_at(t + 11.6, t + 13.6, STONES[2])
    F(Z, t + 11.6, 'wavy', 'wide', 'up', 'sweat', 1.8)
    s.shot_rect(t + 11.4, -4.0, 3.4, 10.6, -0.3, 2.6)
    # Silku becomes a BRIDGE
    SN.walk(t + 12.6, t + 13.8, (-4.6, 9.0))
    F(SN, t + 13.8, 'grin', 'wide', 'up', 'idea', 1.2)
    s.sfx(t + 13.8, 'ding', 0.9)
    S(s, t + 13.6, ['snake'], 'medium')
    SN.teleport(t + 15.0, -0.7, 10.6)
    SN.sp.setdefault('flat', []).append((t + 15.0, t + 26.0, 3.4, 1))
    SN.ok_water = [(t + 14.8, t + 26.2)]
    s.sfx(t + 15.0, 'slither', 0.8)
    s.sfx(t + 15.0, 'splash', 0.5)
    s.prop('splash', t + 15.0, t + 15.6, -0.7, 10.6, 0.0, scale=1.6)
    s.shot_rect(t + 14.8, -3.6, 2.8, 10.6, -0.3, 2.0)
    F(SN, t + 15.4, 'grin', 'closed', 'angry')
    # Zebra tip-toes across... his hooves TICKLE
    Z.ok_water = [(t + 16.4, t + 37.2)]
    Z.walk(t + 16.4, t + 17.0, (-2.3, 10.6))
    Z.rise(t + 16.4, t + 17.0, 0.0, 0.2)
    Z.tiptoe(t + 17.2, t + 20.8, (-0.4, 10.6))
    F(Z, t + 17.2, 'wavy', 'wide', 'up', 'sweat', 2.0)
    S(s, t + 17.0, ['zebra'], 'full', 0.6)
    s.sfx(t + 18.4, 'giggle', 0.8)
    F(SN, t + 18.4, 'laugh', 'closed', 'up')
    s.sfx(t + 19.6, 'giggle', 1.0)
    s.shot_rect(t + 19.2, -3.0, 2.4, 10.6, -0.3, 2.6)
    # the bridge wobbles... SPLASH
    Z.mode(t + 20.8, t + 22.0, 'tremble')
    F(Z, t + 21.0, 'wow', 'wide', 'up', '!', 1.0)
    s.sfx(t + 21.6, 'laugh', 1.0)
    Z.rise(t + 22.0, t + 22.4, 0.2, 0.0)
    Z.slide(t + 22.0, t + 22.4, (-0.3, 11.3))
    s.sfx(t + 22.4, 'splash', 1.4)
    s.prop('splash', t + 22.4, t + 23.1, -0.3, 11.3, 0.0, scale=3.0)
    Z.mode(t + 22.4, t + 34.4, 'swim')
    splashes(s, Z, t + 22.8, t + 34.4, every=0.55, scale=1.5)
    F(Z, t + 22.6, 'wavy', 'wide', 'sad', 'sweat', 2.6)
    s.shot_rect(t + 22.2, -2.8, 2.4, 11.0, -0.3, 2.6)
    S(s, t + 24.0, ['zebra'], 'close')
    # the frog has climbed onto the ball (his new throne!)
    FR = (0.0, 11.42)
    s.prop('frog', t + 26.0, t + 47.6, FR[0], FR[1], 2 * BR - 0.12, scale=1.6)
    s.prop(BALL, t + 26.0, t + 48.0, FR[0], FR[1] - 0.02, BR - 0.05, scale=BS)
    SN.teleport(t + 26.0, -4.8, 9.3)
    s.sfx(t + 26.0, 'boing', 0.6)
    s.shot_rect(t + 25.8, -1.4, 1.4, 11.4, -0.2, 1.6)
    Z.walk(t + 26.8, t + 29.4, (-0.7, 11.2))
    S(s, t + 27.4, ['zebra'], 'medium')
    Z.hold(t + 29.6, t + 31.6, 'rcard', 'R')
    Z.gesture(t + 29.6, t + 31.6, 'hold_up', hand='R')
    s.sfx(t + 29.8, 'tweet', 0.9)
    F(Z, t + 29.6, 'frown', 'angry', 'angry')
    S(s, t + 29.6, ['zebra'], 'close')
    s.prop('frog', t + 31.6, t + 34.0, FR[0], FR[1], 2 * BR - 0.12, scale=1.6, var=1)
    s.sfx(t + 31.8, 'pop', 0.6)
    s.shot_rect(t + 31.6, -1.0, 1.0, 11.4, 0.0, 1.4)
    Z.walk(t + 34.0, t + 36.6, (-1.6, 10.7), (-2.8, 10.5))
    F(Z, t + 34.0, 'frown', 'closed', 'sad')
    Z.shiver(t + 37.2, t + 39.0)
    drips(s, Z, t + 37.2, t + 41.0)
    S(s, t + 34.0, ['zebra'], 'full', 0.4)
    # Silku's idea: a lotus flower for the frog
    F(SN, t + 38.6, 'grin', 'wide', 'up', 'idea', 1.2)
    s.sfx(t + 38.6, 'ding', 0.9)
    S(s, t + 38.6, ['snake'], 'medium')
    SN.gesture(t + 40.0, t + 41.0, 'reach', at=(-3.6, 11.4, 0.1), hand='R')
    SN.hold(t + 41.0, t + 45.0, 'lotus', 'R')
    s.sfx(t + 41.0, 'sparkle', 0.8)
    SN.sp.setdefault('tailfx', []).append((t + 42.0, t + 45.4, 2.8))
    SN.gesture(t + 42.0, t + 45.4, 'reach', at=(0.0, 11.4, 0.6), hand='R')
    F(SN, t + 42.0, 'smile', 'happy', 'up')
    S(s, t + 41.0, ['snake'], 'full')
    s.shot_rect(t + 43.0, -3.6, 1.2, 11.0, -0.3, 2.2)
    s.prop('frog', t + 34.0, t + 45.0, FR[0], FR[1], 2 * BR - 0.12, scale=1.6)
    s.prop('frog', t + 45.0, t + 47.6, FR[0], FR[1], 2 * BR - 0.12, scale=1.6, var=2)
    s.sfx(t + 45.2, 'aww', 0.7)
    s.drop('frog', t + 47.6, t + 48.4, (FR[0], FR[1], 2 * BR - 0.12), (1.6, 11.8, 0.0), arc=0.8, scale=1.6, var=2, stay=30.0)
    s.sfx(t + 48.4, 'splash', 0.5)
    # the ball floats over - Silku catches it with the long tail
    s.float_item(BALL, t + 48.0, t + 50.6, (FR[0], FR[1] - 0.02), (-1.6, 11.0), scale=BS, h=0.06, stay=0.6)
    SN.sp['tailfx'].append((t + 49.0, t + 51.2, 2.2))
    SN.gesture(t + 49.0, t + 51.2, 'reach', at=(-1.6, 11.0, 0.2), hand='R')
    SN.hold(t + 51.2, t + 58.0, BALL, 'R')
    SN.gesture(t + 51.2, t + 54.0, 'hold_up', hand='R')
    s.sfx(t + 51.2, 'tada', 0.9)
    F(SN, t + 51.2, 'laugh', 'happy', 'up', 'sparkle', 1.4)
    s.shot_rect(t + 48.4, -3.8, 1.0, 11.0, -0.3, 2.4)
    S(s, t + 51.4, ['snake', 'zebra'], 'medium')
    Z.leap(t + 41.4, t + 42.0, STONES[0], height=0.5)
    Z.leap(t + 42.4, t + 43.0, (-5.6, 9.4), height=0.5)
    s.sfx(t + 43.0, 'thump', 0.6)
    Z.walk(t + 43.2, t + 44.6, (-3.4, 8.5))
    Z.gesture(t + 53.6, t + 55.2, 'thumbs_up', hand='R')
    F(Z, t + 53.6, 'grin', 'happy', 'up', 'heart', 1.4)
    S(s, t + 53.6, ['zebra'], 'close')
    # ...and a baby monkey swings down and SNATCHES it!
    s.music(t + 56.0, 'silly')
    s.sfx(t + 56.4, 'whoosh', 1.0)
    s.sfx(t + 57.4, 'giggle', 0.9)
    B1 = babies[0]
    B1.teleport(t + 56.0, -9.0, 9.6)
    B1.leap(t + 56.4, t + 58.0, (-4.0, 8.7), height=1.6)
    B1.leap(t + 58.0, t + 60.4, (14.0, 11.0), height=3.0)
    s.drop(BALL, t + 58.0, t + 60.4, (-4.0, 8.65, 0.9), (14.0, 10.95, 0.9), arc=3.0, scale=BS)
    F(SN, t + 58.0, 'wow', 'wide', 'up', '!', 1.0)
    SN.jump(t + 58.0, 0.4, 0.4)
    s.shot_rect(t + 57.6, -7.4, 8.0, 11.0, -0.3, 4.4)
    for a in (Z, SN):
        a.look_at(t + 58.4, t + 62.0, (14.0, 12.0, 4.0))
    F(Z, t + 60.6, 'frown', 'angry', 'angry', 'anger', 1.4)
    for k in range(3):
        s.sfx(t + 60.8 + k * 0.35, 'stamp', 0.8)
    S(s, t + 60.6, ['zebra', 'snake'], 'medium')
    Z.run(t + 62.4, t + 70.0, (-2.0, 8.4), (16.0, 8.4))
    SN.run(t + 62.4, t + 70.0, (-3.0, 8.3), (15.0, 8.3))
    S(s, t + 62.4, ['zebra', 'snake'], 'full', 0.6)
    s.shot_rect(t + 66.0, 0.0, 16.0, 12.0, -0.3, 6.0, move=1.2)
    dip(s, TD)


# ============================================================================= D: temple ruins
def part_d(s, Z, SN, L, M, R, H, E, crowd, babies):
    t = TD
    Z.teleport(t, -12.8, 9.2)
    SN.teleport(t, -11.4, 8.8)
    s.music(t, 'sneaky')
    B1, B2, B3 = babies
    for b in babies:
        b.hide(t + 62.0, 1e9)
        b.teleport(t, *{0: (-2.4, 10.6), 1: (0.6, 11.2), 2: (-5.0, 10.2)}[babies.index(b)])
    # baby monkeys toss the ball around
    tosses = [(B1, B2), (B2, B3), (B3, B1), (B1, B2), (B2, B3), (B3, B1), (B1, B3), (B3, B2), (B2, B1)]
    tt = t + 0.6
    for (a, b) in tosses:
        pa, pb = a.world_pos(tt), b.world_pos(tt)
        s.drop(BALL, tt, tt + 1.2, (pa[0] + 0.2, pa[1], 0.9), (pb[0] - 0.2, pb[1], 0.9), arc=1.2, scale=BS)
        s.sfx(tt, 'boing', 0.4)
        tt += 1.4
    s.shot_rect(t, -6.0, 6.0, 11.6, -0.3, 4.6)
    Z.walk(t + 2.0, t + 7.0, (-4.6, 9.2))
    SN.walk(t + 2.0, t + 6.6, (-5.8, 8.8))
    S(s, t + 4.6, ['zebra', 'snake'], 'full', 0.6)
    F(Z, t + 7.2, 'frown', 'angry', 'angry')
    S(s, t + 7.2, ['zebra'], 'medium')
    # whistle! ...they don't care
    whistle(s, Z, t + 8.6, card='ycard')
    S(s, t + 8.6, ['zebra'], 'close')
    s.shot_rect(t + 10.6, -3.0, 4.4, 10.2, -0.3, 2.6)
    s.sfx(t + 10.8, 'giggle', 1.0)
    F(Z, t + 12.4, 'flat', 'closed', 'flat', 'sweat', 1.2)
    S(s, t + 12.4, ['zebra'], 'close')
    # one monkey "stands still" - Zebra marches up to it... it's a STATUE
    for b in babies:
        b.hide(t + 13.4, t + 23.0)
    Z.walk(t + 14.0, t + 17.6, (4.0, 9.8))
    F(Z, t + 14.0, 'frown', 'angry', 'angry')
    S(s, t + 14.0, ['zebra'], 'full', 0.6)
    whistle(s, Z, t + 18.0, card='rcard', at=(5.2, 10.2, 1.3))
    s.shot_rect(t + 17.8, 2.8, 6.6, 10.2, -0.2, 2.4)
    Z.gesture(t + 20.6, t + 21.6, 'reach', at=(5.2, 10.2, 1.3), hand='R')
    s.sfx(t + 21.2, 'knock', 1.0)
    F(Z, t + 21.4, 'o', 'wide', 'up', '?', 1.4)
    S(s, t + 21.4, ['zebra'], 'close')
    SN.walk(t + 15.0, t + 18.6, (2.2, 9.4))
    SN.laugh(t + 22.4, t + 24.2)
    F(SN, t + 22.4, 'laugh', 'happy', 'up')
    s.sfx(t + 22.4, 'giggle', 1.0)
    S(s, t + 22.4, ['snake'], 'close')
    # monkeys are back - and kick the ball up onto the high ledge!
    s.sfx(t + 24.6, 'kick', 1.0)
    s.drop(BALL, t + 24.6, t + 25.6, (-0.6, 11.0, 0.4), (3.0, 12.5, 2.82 + BR), arc=1.6, scale=BS)
    ball_at(s, t + 25.6, t + 40.8, 3.0, 12.5, 2.82)
    s.sfx(t + 25.6, 'thump', 0.6)
    s.shot_rect(t + 24.4, -2.0, 5.0, 12.4, -0.3, 4.6)
    s.crowd_react(t + 25.8, t + 28.0, 'laugh', None)
    for a in (Z, SN):
        a.look_at(t + 25.4, t + 30.0, (3.0, 12.5, 3.0))
        F(a, t + 26.0, 'o', 'wide', 'up')
    S(s, t + 27.4, ['zebra', 'snake'], 'medium', dy=-0.4)
    # Silku = SPRING: Zebra stands on the coil... BOING... bonk on the ledge
    Z.walk(t + 29.6, t + 31.4, (2.6, 11.6))
    SN.walk(t + 29.6, t + 31.2, (2.6, 11.4))
    F(SN, t + 31.4, 'grin', 'wide', 'up', 'idea', 1.0)
    s.sfx(t + 31.4, 'ding', 0.8)
    S(s, t + 31.4, ['snake', 'zebra'], 'full')
    SN.squash(t + 32.6, 0.6, 1.0)
    F(SN, t + 32.6, 'grin', 'closed', 'angry')
    s.sfx(t + 33.6, 'boing', 1.3)
    Z.jump(t + 33.6, 2.0, 1.2)
    Z.gesture(t + 33.6, t + 34.8, 'reach', at=(3.0, 12.5, 3.0), hand='R')
    F(Z, t + 33.6, 'grin', 'wide', 'up')
    s.shot_rect(t + 33.4, 0.0, 5.4, 11.8, -0.3, 4.8)
    s.sfx(t + 34.2, 'bonk', 1.0)
    F(Z, t + 34.2, 'wow', 'dizzy', 'up', 'stars', 1.6)
    Z.fall(t + 34.8, 1.8)
    s.sfx(t + 34.8, 'thump', 0.9)
    s.shake(t + 34.8, 6, 0.3)
    S(s, t + 35.2, ['zebra'], 'close')
    # Silku = LASSO: the long tail reaches up and hooks the ball
    F(SN, t + 37.2, 'flat', 'open', 'angry')
    SN.sp.setdefault('tailfx', []).append((t + 37.6, t + 41.6, 3.4))
    SN.gesture(t + 37.6, t + 41.0, 'reach', at=(3.0, 12.5, 3.0), hand='R')
    s.sfx(t + 37.8, 'whoosh_up', 0.9)
    s.shot_rect(t + 37.4, 0.0, 5.4, 11.8, -0.3, 4.6)
    s.sfx(t + 40.6, 'pop', 1.0)
    SN.hold(t + 41.0, t + 70.0, BALL, 'R')
    SN.gesture(t + 41.6, t + 44.4, 'hold_up', hand='R')
    F(SN, t + 41.6, 'laugh', 'happy', 'up', 'sparkle', 1.4)
    s.sfx(t + 41.8, 'tada', 1.0)
    S(s, t + 41.6, ['snake'], 'medium')
    # the baby monkeys clap for Silku (and give back nothing - they wave bye)
    s.crowd_react(t + 43.0, t + 46.0, 'clap', 'snake')
    s.sfx(t + 43.0, 'cheer', 0.7)
    s.shot_rect(t + 43.0, -3.6, 4.4, 11.0, -0.3, 3.0)
    Z.walk(t + 45.6, t + 46.6, (2.0, 11.0))
    Z.gesture(t + 46.8, t + 48.4, 'hug')
    SN.gesture(t + 46.8, t + 48.4, 'hug')
    F(Z, t + 46.8, 'smile', 'happy', 'up', 'heart', 1.4)
    s.sfx(t + 47.0, 'aww', 0.9)
    S(s, t + 46.8, ['zebra', 'snake'], 'medium')
    # running back... the sun is going down!
    s.music(t + 49.4, 'adventure')
    Z.look_at(t + 49.4, t + 51.4, (20.0, 60.0, 10.0))
    F(Z, t + 49.6, 'wow', 'wide', 'up', 'sweat', 1.4)
    S(s, t + 49.4, ['zebra'], 'close')
    Z.run(t + 52.0, t + 60.0, (16.0, 10.2))
    SN.run(t + 52.0, t + 60.0, (15.0, 9.8))
    S(s, t + 52.0, ['zebra', 'snake'], 'full', 0.6)
    s.shot_rect(t + 56.0, 0.0, 16.0, 12.0, -0.3, 6.0, move=1.2)
    dip(s, TE)


# ============================================================================= E: cactus desert at sunset
def part_e(s, Z, SN, L, M, R, H, E, crowd):
    t = TE
    Z.teleport(t, -12.4, 9.8)
    SN.teleport(t, -11.0, 9.4)
    SN.hold(t, t + 7.0, BALL, 'R')
    s.music(t, 'adventure')
    s.shot_rect(t, -9.0, 10.0, 13.0, -0.4, 6.0)
    Z.run(t + 0.4, t + 4.6, (-4.0, 9.8))
    SN.run(t + 0.4, t + 4.4, (-5.2, 9.4))
    S(s, t + 2.4, ['zebra', 'snake'], 'full', 0.5)
    # Silku trips on a stone... the ball rolls down the dune towards the CACTUS
    s.sfx(t + 5.0, 'bonk', 0.7)
    SN.fall(t + 5.0, 1.6)
    F(SN, t + 5.0, 'wow', 'dizzy', 'up')
    S(s, t + 5.0, ['snake'], 'medium')
    s.sfx(t + 7.0, 'pop', 0.7)
    s.roll(BALL, t + 7.0, t + 13.8, [(-4.6, 9.6), (-1.0, 9.6), (2.6, 9.4), (4.1, 9.35)], scale=BS, radius=0.13, ease=False)
    s.music(t + 7.0, 'tension')
    s.shot_rect(t + 7.0, -5.6, 6.0, 9.8, -0.3, 3.2)
    for a in (Z, SN):
        a.look_at(t + 7.4, t + 13.0, (4.6, 9.6, 1.0))
    F(Z, t + 8.4, 'wow', 'wide', 'up', '!', 1.2)
    S(s, t + 8.6, ['zebra'], 'close')
    s.shot_rect(t + 9.8, 0.6, 6.4, 9.6, -0.2, 2.6)
    s.sfx(t + 10.2, 'tick', 0.8)
    s.sfx(t + 11.0, 'tick', 0.9)
    # Silku DIVES...
    SN.run(t + 9.4, t + 11.8, (2.4, 9.5))
    s.sfx(t + 9.4, 'whoosh', 1.0)
    SN.leap(t + 11.8, t + 12.8, (3.4, 9.4), height=0.6)
    SN.sp.setdefault('tailfx', []).append((t + 12.0, t + 14.6, 1.8))
    SN.gesture(t + 12.0, t + 13.8, 'reach', at=(4.1, 9.35, 0.2), hand='R')
    F(SN, t + 11.8, 'grin', 'angry', 'angry')
    s.shot_rect(t + 11.6, 0.4, 5.8, 9.6, -0.3, 2.4)
    # ...and catches it 1 cm before the spines!
    SN.hold(t + 13.8, t + 40.0, BALL, 'R')
    SN.gesture(t + 13.8, t + 15.6, 'reach', at=(4.1, 9.35, 0.4), hand='R')
    s.sfx(t + 13.8, 'pop', 1.0)
    s.music(t + 13.8, 'none')
    s.shot_rect(t + 13.8, 2.8, 5.2, 9.5, -0.1, 1.4)
    s.sfx(t + 15.0, 'sparkle', 0.9)
    SN.fall(t + 14.0, 1.6)
    F(SN, t + 15.6, 'grin', 'closed', 'up', 'sweat', 1.4)
    S(s, t + 15.6, ['snake'], 'close')
    s.music(t + 17.0, 'victory')
    SN.gesture(t + 17.0, t + 19.0, 'hold_up', hand='R')
    F(SN, t + 17.0, 'laugh', 'happy', 'up')
    s.sfx(t + 17.0, 'tada', 1.0)
    S(s, t + 17.0, ['snake'], 'medium')
    Z.run(t + 15.0, t + 18.6, (1.8, 9.6))
    Z.gesture(t + 19.2, t + 22.0, 'hug')
    SN.gesture(t + 19.2, t + 22.0, 'hug')
    F(Z, t + 19.2, 'cry', 'happy', 'up', 'heart', 1.6)
    F(SN, t + 19.2, 'smile', 'heart', 'up')
    s.sfx(t + 19.4, 'aww', 1.0)
    S(s, t + 19.2, ['zebra', 'snake'], 'medium')
    # the sun is low - no time! Silku rides on Zebra's back
    Z.look_at(t + 22.4, t + 24.0, (30.0, 120.0, 8.0))
    F(Z, t + 22.6, 'wow', 'wide', 'up', 'sweat', 1.2)
    s.shot_rect(t + 22.4, -6.0, 12.0, 20.0, -0.3, 8.0)
    Z.gesture(t + 24.4, t + 25.6, 'come_here')
    F(Z, t + 24.4, 'grin', 'open', 'up')
    S(s, t + 24.4, ['zebra', 'snake'], 'medium')
    SN.jump(t + 26.0, 0.8, 0.5)
    SN.carried_by(t + 26.4, t + 40.0, Z, dx=-0.35, dD=0.08, h=0.9)
    SN.gesture(t + 27.0, t + 38.0, 'cheer')
    F(SN, t + 27.0, 'laugh', 'happy', 'up')
    s.music(t + 26.6, 'adventure')
    Z.run(t + 27.0, t + 34.0, (3.0, 8.8), (14.0, 8.8))
    dust(s, t + 27.2, t + 34.0, 2.4, 13.0, 8.9, n=7)
    s.sfx(t + 27.0, 'whoosh', 0.9)
    S(s, t + 27.0, ['zebra', 'snake'], 'full', 0.4)
    S(s, t + 29.4, ['snake'], 'close')
    s.shot_rect(t + 31.6, -2.0, 16.0, 13.0, -0.3, 6.0, move=1.0)
    Z.run(t + 34.0, t + 38.4, (22.0, 8.8))
    s.caption(t + 35.0, t + 38.0, 'Back at the stadium...')
    s.shot_rect(t + 34.2, 4.0, 18.0, 11.0, -0.3, 5.0, move=1.6)
    dip(s, TF)


# ============================================================================= F: the final at sunset
def part_f(s, Z, SN, L, M, R, H, E, crowd):
    t = TF
    Z.teleport(t, -14.0, 9.4)
    SN.carried_by(t, t + 8.6, Z, dx=-0.35, dD=0.08, h=0.9)
    for a, (x, D) in ((L, (3.0, 10.0)), (M, (-3.6, 9.6)), (R, (-2.0, 9.2)), (E, (-7.0, 10.6))):
        a.teleport(t, x, D)
    H.teleport(t, 6.8, 12.6)
    H.sleep(t, t + 62.0)
    s.music(t, 'adventure')
    s.shot_rect(t, -12.0, 8.0, 13.0, -0.4, 6.0)
    Z.run(t + 0.4, t + 6.0, (-5.8, 9.2))
    S(s, t + 2.6, ['zebra', 'snake'], 'full', 0.5)
    s.sfx(t + 6.2, 'whoosh', 0.6)
    # SNAKE!!! (again)
    SN.teleport(t + 8.6, -4.6, 8.9)
    SN.leap(t + 8.6, t + 9.2, (-4.6, 8.9), height=0.4)
    SN.rise(t + 8.6, t + 9.2, 0.9, 0.0)
    SN.hold(t, t + 26.0, BALL, 'R')
    for a in (L, M, R, E):
        a.look_at(t + 9.4, t + 13.0, 'snake')
    s.sfx(t + 9.6, 'crowd_scream', 1.3)
    s.crowd_react(t + 9.6, t + 12.4, 'surprise', 'snake')
    for a in (L, M, R, E):
        F(a, t + 9.6, 'wow', 'wide', 'up', '!', 1.0)
        a.jump(t + 9.7, 0.5, 0.4)
    s.shot_rect(t + 9.4, -7.0, 6.6, 10.6, -0.3, 3.6)
    F(SN, t + 10.4, 'o', 'open', 'up', '?', 1.0)
    SN.face(t + 10.6, -0.9)
    SN.face(t + 11.2, 0.9)
    SN.face(t + 11.8, 0.0)
    S(s, t + 10.6, ['snake'], 'close')
    # STOP! - Zebra's biggest whistle
    whistle(s, Z, t + 12.6, g=1.3)
    s.shake(t + 12.6, 6, 0.3)
    S(s, t + 12.6, ['zebra'], 'close')
    for a in (L, M, R, E):
        F(a, t + 13.4, 'o', 'open', 'up')
    s.shot_rect(t + 14.0, -7.0, 6.6, 10.6, -0.3, 3.6)
    # Zebra tells the whole adventure (pointing at Silku)
    Z.talk(t + 15.6, t + 21.0)
    Z.gesture(t + 16.0, t + 17.4, 'point', at='snake', hand='R')
    Z.gesture(t + 18.0, t + 19.2, 'arms_up')
    Z.gesture(t + 19.6, t + 21.0, 'point', at='snake', hand='R')
    F(Z, t + 15.6, 'talk', 'open', 'up')
    S(s, t + 15.6, ['zebra', 'snake'], 'medium')
    SN.gesture(t + 17.2, t + 19.4, 'hold_up', hand='R')
    F(SN, t + 17.2, 'innocent', 'happy', 'up')
    S(s, t + 18.0, ['snake'], 'close')
    for a in (L, M, R, E):
        F(a, t + 21.2, 'smile', 'happy', 'up')
    s.crowd_react(t + 21.2, t + 24.0, 'clap', 'snake')
    s.sfx(t + 21.2, 'cheer', 1.0)
    S(s, t + 21.2, ['monkey', 'rabbit'], 'medium')
    S(s, t + 23.0, ['lion'], 'medium')
    L.walk(t + 23.0, t + 24.8, (-2.8, 9.0))
    L.gesture(t + 25.0, t + 26.4, 'thumbs_up', hand='R')
    F(L, t + 25.0, 'grin', 'happy', 'up')
    S(s, t + 25.0, ['lion', 'snake'], 'medium')
    # the goalkeeper is asleep in his net!
    ball_at(s, t + 26.0, t + 56.0, 0.0, 10.4)
    M.walk(t + 26.6, t + 30.0, (5.0, 11.8))
    S(s, t + 26.6, ['monkey'], 'full', 0.6)
    s.shot_rect(t + 30.2, 4.6, 9.0, 12.6, -0.2, 2.6)
    s.sfx(t + 30.4, 'snore', 1.0)
    s.sfx(t + 32.4, 'snore', 1.0)
    M.gesture(t + 31.6, t + 33.4, 'reach', at='hippo', hand='R')
    M.mode(t + 31.8, t + 33.4, 'pull', side=-1)
    F(M, t + 31.6, 'grin', 'closed', 'angry', 'sweat', 1.6)
    S(s, t + 31.6, ['monkey', 'hippo'], 'medium')
    M.fall(t + 33.6, 1.6)
    s.sfx(t + 33.6, 'thump', 0.7)
    s.sfx(t + 34.2, 'snore', 1.1)
    M.gesture(t + 35.4, t + 37.0, 'shrug')
    M.walk(t + 37.2, t + 39.2, (1.0, 10.2))
    F(M, t + 35.4, 'innocent', 'open', 'up')
    S(s, t + 35.0, ['monkey'], 'close')
    # Zebra's decision: Silku goes in goal!
    Z.walk(t + 36.0, t + 37.4, (-0.6, 9.3))
    Z.gesture(t + 37.8, t + 39.6, 'point', at=(6.6, 12.2, 0.5), hand='R')
    F(Z, t + 37.8, 'grin', 'wide', 'up', 'idea', 1.2)
    s.sfx(t + 37.8, 'ding', 1.0)
    S(s, t + 37.8, ['zebra'], 'medium')
    s.crowd_react(t + 39.4, t + 41.6, 'gasp', 'snake')
    s.sfx(t + 39.6, 'ooh', 1.0)
    F(SN, t + 39.6, 'wow', 'wide', 'up', '!', 1.0)
    SN.jump(t + 39.6, 0.5, 0.4)
    S(s, t + 39.6, ['snake'], 'close')
    SN.gesture(t + 41.6, t + 42.8, 'thumbs_up', hand='R')
    F(SN, t + 41.6, 'grin', 'angry', 'angry')
    SN.walk(t + 43.0, t + 48.0, (6.4, 11.4), (5.6, 12.1))
    S(s, t + 43.0, ['snake'], 'full', 0.6)
    SN.hold(t + 48.2, t + 58.0, 'goal_gloves', 'R')
    SN.gesture(t + 48.2, t + 50.0, 'hold_up', hand='R')
    s.sfx(t + 48.4, 'sparkle', 0.8)
    S(s, t + 48.4, ['snake'], 'medium')
    # the match: quick montage
    s.music(t + 50.4, 'dance')
    whistle(s, Z, t + 50.6)
    S(s, t + 50.6, ['zebra'], 'medium')
    s.roll(BALL, t + 56.0, t + 58.4, [(0.0, 10.4), (-6.0, 11.4), (-8.6, 12.6)], scale=BS, radius=0.13, bounce=0.1)
    M.run(t + 52.4, t + 56.0, (-0.4, 10.4))
    s.sfx(t + 56.0, 'kick', 1.1)
    s.shot_rect(t + 52.4, -10.0, 1.4, 11.4, -0.3, 3.2)
    s.sfx(t + 58.4, 'cheer', 1.2)
    s.crowd_react(t + 58.4, t + 61.0, 'cheer', 'monkey')
    M.jump(t + 58.6, 0.8, 0.6)
    M.gesture(t + 58.6, t + 60.4, 'cheer')
    F(M, t + 58.6, 'laugh', 'happy', 'up')
    S(s, t + 58.6, ['monkey'], 'medium')
    s.shot_rect(t + 60.2, -6.0, -2.4, 14.6, 0.6, 3.6)
    # Lion's team scores too: 1 - 1 (the ball zooms past Silku before he's ready)
    ball_at(s, t + 58.4, t + 61.6, -8.6, 12.6)
    s.roll(BALL, t + 63.6, t + 65.6, [(1.0, 10.8), (6.0, 12.2), (6.8, 12.8)], scale=BS, radius=0.13, bounce=0.1, stay=3.0)
    L.run(t + 61.6, t + 63.6, (0.6, 10.8))
    s.sfx(t + 63.6, 'kick', 1.2)
    F(SN, t + 64.6, 'wow', 'wide', 'up', '!', 0.8)
    s.shot_rect(t + 63.2, 0.0, 8.6, 12.0, -0.3, 2.8)
    s.sfx(t + 65.6, 'ooh', 1.0)
    s.sfx(t + 65.8, 'cheer', 0.8)
    L.gesture(t + 66.0, t + 67.6, 'cheer')
    S(s, t + 66.0, ['lion'], 'medium')
    F(SN, t + 66.4, 'frown', 'closed', 'sad', 'sweat', 1.2)
    S(s, t + 66.4, ['snake'], 'close')
    # LAST PENALTY - the whole jungle holds its breath
    s.music(t + 68.4, 'tension')
    whistle(s, Z, t + 68.6)
    ball_at(s, t + 68.6, t + 78.8, 3.8, 11.4)
    L.walk(t + 68.6, t + 70.4, (2.0, 10.8))
    s.caption(t + 69.0, t + 71.6, 'Last penalty!')
    s.shot_rect(t + 68.6, 0.0, 9.0, 12.0, -0.3, 3.4)
    F(L, t + 71.8, 'grin', 'angry', 'angry')
    L.squash(t + 71.8, 0.86, 0.6)
    S(s, t + 71.8, ['lion'], 'close')
    F(SN, t + 73.0, 'flat', 'angry', 'angry', 'sweat', 1.4)
    SN.squash(t + 73.0, 0.85, 1.2)
    S(s, t + 73.0, ['snake'], 'close')
    for a in (M, R, E):
        a.gesture(t + 74.4, t + 76.6, 'cover_eyes')
        F(a, t + 74.4, 'wavy', 'closed', 'up')
    s.sfx(t + 74.4, 'drumroll', 1.0)
    S(s, t + 74.4, ['monkey', 'rabbit'], 'medium')
    s.crowd_react(t + 74.4, t + 77.0, 'look', 'lion')
    S(s, t + 76.0, ['zebra'], 'close')
    F(Z, t + 76.0, 'wavy', 'wide', 'up', 'sweat', 1.2)
    # the kick...
    L.run(t + 77.4, t + 78.8, (3.4, 11.3))
    s.sfx(t + 78.8, 'kick', 1.5)
    s.shake(t + 78.8, 8, 0.3)
    s.drop(BALL, t + 78.8, t + 79.6, (3.8, 11.4, BR), (5.8, 12.0, 1.7), arc=1e-9, scale=BS)
    s.shot_rect(t + 77.2, 1.6, 8.6, 11.6, -0.3, 3.4)
    # ...Silku SPRINGS: BOING! - SAVE!!!
    SN.squash(t + 78.6, 0.6, 0.3)
    s.sfx(t + 79.0, 'boing', 1.4)
    SN.jump(t + 79.0, 1.2, 0.9)
    SN.leap(t + 79.0, t + 79.9, (5.7, 12.1), height=0.0)
    SN.gesture(t + 79.0, t + 79.9, 'reach', at=(5.8, 12.0, 1.7), hand='R')
    s.sfx(t + 79.6, 'bonk', 1.3)
    s.drop(BALL, t + 79.6, t + 81.2, (5.8, 12.0, 1.7), (1.0, 9.0, BR), arc=1.6, scale=BS)
    s.roll(BALL, t + 81.2, t + 82.4, [(1.0, 9.0), (-1.0, 8.4)], scale=BS, radius=0.13, stay=40.0)
    s.music(t + 79.6, 'none')
    s.shot_rect(t + 79.4, 2.6, 8.6, 12.0, -0.3, 3.4)
    SN.fall(t + 80.0, 1.8)
    s.sfx(t + 80.0, 'thump', 0.8)
    F(SN, t + 80.0, 'wow', 'dizzy', 'up')
    # silence... then the jungle EXPLODES with cheers
    for a in (M, R, E, Z):
        a.look_at(t + 80.4, t + 82.6, 'snake')
        F(a, t + 80.4, 'wow', 'wide', 'up')
    S(s, t + 80.6, ['monkey', 'rabbit'], 'medium')
    s.music(t + 82.4, 'victory')
    s.sfx(t + 82.4, 'cheer', 1.4)
    s.sfx(t + 82.5, 'tada', 1.0)
    s.crowd_react(t + 82.4, t + 88.0, 'cheer', 'snake')
    for a in (M, R, E):
        a.jump(t + 82.6, 0.8, 0.6)
        a.gesture(t + 82.6, t + 85.0, 'cheer')
        F(a, t + 82.6, 'laugh', 'happy', 'up')
    s.shot_rect(t + 82.4, -4.0, 4.0, 10.0, -0.3, 3.0)
    SN.jump(t + 83.4, 0.9, 0.6)
    SN.gesture(t + 83.4, t + 86.0, 'cheer')
    F(SN, t + 83.4, 'laugh', 'heart', 'up', 'heart', 1.6)
    S(s, t + 83.4, ['snake'], 'medium')
    # friends run to him and lift him up
    M.run(t + 84.0, t + 86.6, (4.8, 11.3))
    R.run(t + 84.0, t + 86.8, (6.4, 11.2))
    E.walk(t + 84.0, t + 87.4, (2.6, 11.6))
    S(s, t + 86.0, ['monkey', 'snake'], 'full')
    SN.carried_by(t + 87.4, t + 93.0, M, dx=0.3, dD=-0.05, h=1.0)
    M.gesture(t + 87.4, t + 93.0, 'hold_up', hand='R')
    R.gesture(t + 87.4, t + 93.0, 'hold_up', hand='L')
    for k in range(4):
        SN.squash(t + 88.0 + k * 1.1, 1.1, 0.4)
        s.sfx(t + 88.0 + k * 1.1, 'cheer', 0.6)
    S(s, t + 87.6, ['snake', 'monkey', 'rabbit'], 'medium')
    # Lion is a good sport: tail-shake
    L.walk(t + 89.0, t + 91.6, (3.6, 10.6))
    SN.teleport(t + 93.0, 5.6, 11.0)
    L.gesture(t + 93.4, t + 95.4, 'reach', at='snake', hand='R')
    SN.gesture(t + 93.4, t + 95.4, 'reach', at='lion', hand='R')
    F(L, t + 93.4, 'smile', 'happy', 'up')
    F(SN, t + 93.4, 'grin', 'happy', 'up', 'heart', 1.4)
    s.sfx(t + 93.8, 'aww', 0.9)
    S(s, t + 93.4, ['lion', 'snake'], 'medium')
    # BIGGEST LAUGH: final whistle... tongue tickle... ACHOO... TWEET!
    Z.walk(t + 92.0, t + 95.6, (6.6, 10.5))
    Z.gesture(t + 96.0, t + 97.4, 'cover_mouth', hand='L')
    F(Z, t + 96.0, 'o', 'closed', 'angry')
    S(s, t + 96.0, ['zebra', 'snake'], 'medium')
    SN.look_at(t + 96.2, t + 98.6, 'zebra')
    SN.expr(t + 96.4, mouth='tongue', eyes='happy', brows='up')
    s.sfx(t + 96.6, 'hiss', 0.6)
    F(Z, t + 97.0, 'wavy', 'closed', 'up')
    Z.squash(t + 97.2, 1.12, 1.0)
    s.sfx(t + 97.4, 'ooh', 0.6)
    S(s, t + 97.2, ['zebra'], 'close')
    s.sfx(t + 98.4, 'whoosh', 1.3)
    s.sfx(t + 98.45, 'pop', 1.1)
    Z.jump(t + 98.4, 0.4, 0.4)
    F(Z, t + 98.4, 'wow', 'closed', 'up')
    s.shake(t + 98.4, 8, 0.3)
    Z.hold(t + 98.4, t + 98.41, 'whistle', 'L')
    s.spin_drop('whistle', t + 98.4, t + 99.6, (6.6, 10.5, 1.7), (6.75, 12.62, 1.25), arc=1.4, scale=2.0, turns=3)
    s.shot_rect(t + 98.2, 2.6, 8.6, 12.0, -0.3, 3.2)
    s.sfx(t + 99.6, 'gulp', 1.0)
    s.prop('whistle', t + 99.6, t + 100.4, 6.75, 12.62, 1.25, scale=2.0)
    # every snore now: TWEET!
    H.sleep(t + 62.0, t + 125.0)
    for k in range(6):
        tk = t + 101.0 + k * 1.6
        s.sfx(tk, 'snore', 0.7)
        s.sfx(tk + 0.6, 'tweet', 1.0)
        H.squash(tk + 0.6, 1.06, 0.3)
    S(s, t + 100.6, ['hippo'], 'close')
    for a in (Z, SN, L, M, R, E):
        a.look_at(t + 101.0, t + 106.0, 'hippo')
    s.shot_rect(t + 102.8, 2.0, 9.0, 12.0, -0.3, 3.6)
    for a in (Z, SN, L, M, R, E):
        a.laugh(t + 103.4, t + 108.0)
        F(a, t + 103.4, 'laugh', 'happy', 'up')
    s.sfx(t + 103.4, 'laugh', 1.2)
    s.crowd_react(t + 103.4, t + 108.0, 'laugh', 'hippo')
    S(s, t + 104.6, ['zebra', 'snake'], 'medium')
    S(s, t + 106.4, ['lion', 'monkey'], 'medium')
    for a in (M, L):
        a.fall(t + 105.0, 1.8)
    # dance party: everybody lines up
    for a, (x, D) in ((Z, (-4.0, 9.8)), (SN, (-2.0, 9.6)), (L, (0.2, 10.0)), (M, (2.2, 9.6)), (R, (3.8, 9.4)), (E, (-6.4, 10.4))):
        a.walk(t + 107.0, t + 109.2, (x, D))
    s.music(t + 109.0, 'dance')
    for a, st in ((Z, 'robot'), (SN, 'twist'), (L, 'bounce'), (M, 'hop'), (R, 'arms'), (E, 'bounce')):
        a.dance(t + 109.4, t + 140.0, st)
    for k in range(8):
        s.sfx(t + 110.0 + k * 3.2, 'tweet', 0.5)
    shots = [(109.4, ['zebra', 'snake'], 'medium'), (112.0, ['snake'], 'close'), (114.6, 'rect'), (117.0, ['lion', 'elephant'], 'medium'),
             (119.6, ['monkey', 'rabbit'], 'medium'), (122.2, ['zebra'], 'close'), (124.6, ['hippo'], 'close'), (127.0, 'rect'),
             (129.6, ['snake', 'zebra'], 'medium'), (132.2, ['snake'], 'close')]
    for sh in shots:
        if sh[1] == 'rect':
            s.shot_rect(t + sh[0], -7.6, 5.6, 11.0, -0.4, 4.6, move=0.8)
        else:
            S(s, t + sh[0], sh[1], sh[2], 0.6)
    s.crowd_react(t + 109.4, t + 140.0, 'cheer', 'snake')
    # The End
    tE = t + 134.0
    s.music(tE, 'happy', 0.8)
    for a in (Z, SN, L, M, R, E):
        a.gesture(tE, tE + 28.0, 'wave_both')
        F(a, tE, 'grin', 'happy', 'up')
    s.shot_rect(tE, -7.4, 5.2, 11.0, -0.4, 5.0, move=0.8)
    s.end_card(tE + 0.6, tE + 16.0, 'The End', 'Give everyone a chance - they might be your hero!')
    s.fade(tE + 15.2, 1.2, 'out')
    return tE + 16.4


# ============================================================================= build
def build():
    s = Story('Snake Goalkeeper', duration=TEND, seed=99, bpm=118)
    stadium(s, TA)
    autumn_forest(s, TB)
    lotus_lake(s, TC)
    ruins(s, TD)
    desert(s, TE)
    stadium(s, TF, sunset=True)
    Z = s.add('zebra', x=-2.0, D=9.6)
    SN = s.add('snake', x=11.6, D=12.3)
    SN.rise(0.0, 0.1, 3.4, 3.4)
    L = s.add('lion', x=3.4, D=10.0)
    M = s.add('monkey', x=-4.0, D=10.2)
    R = s.add('rabbit', x=-3.0, D=9.0)
    H = s.add('hippo', x=1.6, D=10.6)
    E = s.add('elephant', x=6.0, D=10.4)
    Z.hold(0.0, TEND, 'whistle', 'L')
    SN.hide(0.0, TA + 18.0)
    for a in (L, M, R, H, E):
        a.hide(TB, TF)
    # stadium crowd (in front of the stands)
    crowd = []
    for (kind, x, D, st, kw) in (('panda', -11.0, 15.2, 'clap', {}), ('fox', -8.6, 15.4, 'sway', {}), ('deer', -6.4, 15.2, 'clap', {}),
                                 ('bear', -1.6, 15.4, 'sway', {}), ('fox', 1.4, 15.2, 'clap', dict(female=True)),
                                 ('panda', 3.6, 15.4, 'sway', dict(female=True)), ('deer', 9.4, 15.2, 'clap', dict(female=True)),
                                 ('bear', 11.6, 15.4, 'sway', {})):
        e = s.extra(kind, x, D, style=st, **kw)
        e.hide(TB, TF)
        crowd.append(e)
    babies = [s.extra('smallmonkey', x, D, style='dance') for (x, D) in ((-2.4, 10.6), (0.6, 11.2), (-5.0, 10.2))]
    babies[0].hide(0, TC + 56.2)
    babies[0].hide(TC + 60.6, TD)
    for b in babies[1:]:
        b.hide(0, TD)

    part_a(s, Z, SN, L, M, R, H, E, crowd)
    part_b(s, Z, SN, L, M, R, H, E, crowd)
    part_c(s, Z, SN, L, M, R, H, E, crowd, babies)
    part_d(s, Z, SN, L, M, R, H, E, crowd, babies)
    part_e(s, Z, SN, L, M, R, H, E, crowd)
    end = part_f(s, Z, SN, L, M, R, H, E, crowd)
    s.duration = end
    s.thumbnail(TF + 79.0, 'SNAKE IN GOAL?!', 'Snake Goalkeeper!', rect=(2.2, 8.4, 11.9, -0.3, 3.9),
                faces={'snake': dict(mouth='wow', eyes='wide', brows='up'),
                       'lion': dict(mouth='wow', eyes='wide', brows='up')})
    return s
