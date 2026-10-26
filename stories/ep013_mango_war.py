"""EP013 - The Great Mango War (Aam Ki Jung)  (~8:20)   MANGO WAR KIT

Two teams split by a stream. TEAM LION (left bank): General Sheru the Lion (red cap), Gappu the Elephant (trunk water
tank), Kiki the Red Panda (quick spy). TEAM CROC (right bank): General Kaalu the Crocodile (GREEN, green cap), Pando the
Panda (mango catapult, eats when sad), Chhupa the purple Monkey (water balloons). Owl lives in the old mango tree.
All weapons are toys: water guns, water balloons, paint, mud balls, a mango catapult - nobody is hurt by them.

HOOK (0:00-0:34, non-stop): the battle is already raging - squirts, balloons, the trunk jet, catapult mangoes, a slide
into the stream, a mango in Gappu's mouth, balloons colliding mid-air... then the old tree CRACKS (teaser) - everyone
freezes - and the chaos goes on. "One day earlier...": everybody plays together; a GOLDEN mango glows on the old tree;
Sheru and Kaalu grab it at the same time - tug of war - it flies into the stream and floats away. Blame! Teams split
(Pando is lured by a mango basket). Lion camp: upside-down battle plan, Gappu tests his trunk tank on Sheru, Kiki's
water gun shoots backwards. Croc camp: Pando's catapult drops the mango on his own head (he eats it), Chhupa's balloon
pops in his face, wrong-hand salutes. THE BATTLE: standoff, charge, trunk jet vs balloon barrage, mango salvo, Kiki's
leap over the stream to paint Kaalu's back, the giant balloon, Gappu wades across as a 'tank', the mud fight - everybody
is covered in paint and mud. SUPER ATTACKS: Gappu's giant jet and Pando's watermelon both miss... and hit the old tree.
TRAGEDY: the tree cracks and falls, Owl's little house breaks, Owl is hurt (bandage). Silence. They drop their water
guns. The generals take off their caps, shake hands, hug. Everybody helps: a new birdhouse, a sapling from the mango
seed. Kiki comes back with the golden mango (it was stuck downstream) - they share it in 8 slices.
Night: a bridge over the stream, both flags tied together, dance party (subscribe pop-up), full-screen subscribe.
Moral: In a fight nobody wins - when we share, everybody wins.
"""
import math
import random
from engine import *

TA = 0.0            # hook: the battle (flash)
TB = 34.0           # one day earlier: the peaceful meadow
TC1 = 106.0         # Team Lion camp
TC2 = 154.0         # Team Croc camp
TD = 202.0          # the battle
TE = 338.0          # the tree falls (sunset)
TF = 428.0          # night: peace bridge party

TREE = (0.0, 23.0)
STREAM = (-1.4, 1.4)
LPOS = {'lion': (-4.4, 9.0), 'gappu': (-7.0, 9.6), 'redpanda': (-2.8, 9.1)}
CPOS = {'crocodile': (4.4, 9.0), 'panda': (7.0, 9.6), 'chhupa': (2.8, 9.1)}
SPLAT_END = TE + 62.0


def F(a, t, m=None, e=None, b=None, emo=None, d=1.2, look=None):
    kw = {k: v for k, v in (('mouth', m), ('eyes', e), ('brows', b), ('look', look)) if v is not None}
    if kw:
        a.expr(t, **kw)
    if emo:
        a.emote(t, t + d, emo)


def S(s, t, on, size='medium', move=0.0, **kw):
    if on in ('owl', ['owl']):                           # Owl is small - frame a tight box around him
        x, D, h = s.cast['owl'].world_pos(t + 0.3)
        s.shot_rect(t, x - 2.2, x + 2.2, D, h - 0.3, h + 2.2, move=move)
        return
    s.shot(t, on=on if isinstance(on, list) else [on], size=size, move=move, **kw)


def dip(s, t):
    s.fade(t - 0.4, 0.8, 'dip')


def hop_off(a, t, frm, to, dur=0.6):
    a.teleport(t - 0.05, frm[0], frm[1])
    a.rise(t, t + dur, frm[2], 0.0)
    a.slide(t, t + dur, to)
    a.squash(t + dur, 0.82, 0.16)


def pos(a, t):
    return a.world_pos(t)


def hand(a, t, side=1, up=0.55):
    x, D, h = a.world_pos(t)
    return (x + side * a.sp['bw'] * 0.7, D - 0.05, h + a.sp['H'] * up)


def target(a, t, up=0.6):
    x, D, h = a.world_pos(t)
    return (x, D - 0.05, h + a.sp['H'] * up)


def squirt(s, shooter, t, tgt, side=1, dur=0.5, n=7, scale=1.6, snd=True):
    """a stream of water drops from the shooter's hand to tgt=(x, D, h)"""
    frm = hand(shooter, t, side)
    for k in range(n):
        t0 = t + k * dur / n
        s.drop('water_jet', t0, t0 + dur, frm, tgt, arc=0.25, scale=scale, var=k)
    if snd:
        s.sfx(t, 'squirt', 0.9)
    s.prop('splash', t + dur, t + dur + 0.45, tgt[0], tgt[1] - 0.02, tgt[2], scale=2.2)
    return t + dur


def trunk_jet(s, G, t, tgt, dur=0.7):
    """Gappu's big trunk spray"""
    x, D, h = G.world_pos(t)
    frm = (x + (0.4 if tgt[0] > x else -0.4), D - 0.06, h + 1.75)
    for k in range(12):
        t0 = t + k * dur / 12
        s.drop('water_jet', t0, t0 + dur * 0.8, frm, tgt, arc=0.5, scale=2.6, var=k)
    s.sfx(t, 'trumpet', 0.8)
    s.sfx(t + 0.1, 'squirt', 1.0)
    s.prop('splash', t + dur, t + dur + 0.6, tgt[0], tgt[1] - 0.02, tgt[2], scale=3.2)
    s.sfx(t + dur, 'splash', 0.9)
    return t + dur


def throw(s, kind, frm, to, t, dur=0.8, var=0, arc=1.2, scale=1.8, burst=True):
    s.drop(kind, t, t + dur, frm, to, arc=arc, scale=scale, var=var)
    s.sfx(t, 'whoosh', 0.6)
    if burst:
        s.prop('splash', t + dur, t + dur + 0.5, to[0], to[1] - 0.02, to[2], scale=2.8, var=var)
        s.sfx(t + dur, 'splat' if kind != 'water_balloon' else 'splash', 0.9)
    return t + dur


def splat(s, a, t, var=0, up=0.55, dx=0.0, scale=1.6, until=None):
    up = min(up, 0.42) - 0.04 * (up > 0.5)     # splats land on the tummy - faces always stay visible
    scale = min(scale, 1.45)
    s.on_actor('paint_splat', t, until or SPLAT_END, a, dh=a.sp['H'] * up, dx=dx, scale=scale, var=var)
    a.squash(t, 0.88, 0.25)


# ============================================================================= locations
def battlefield(s, t0, sky='day', forts=True, night=False, bridge=None, fall=None, golden=None, seed=901):
    loc = s.location(t0, name='battlefield ' + sky, sky=sky, seed=seed, mountains='green', fireflies=False)
    loc.add('stream', x0=STREAM[0], x1=STREAM[1], D0=4.0, D1=21.6, flow=0.9)
    loc.add('old_mango_tree', x=TREE[0], D=TREE[1], scale=1.35, fall=fall, golden=golden)
    if forts:
        loc.add('palisade', x=-8.4, D=14.6, w=5.2)
        loc.add('palisade', x=8.4, D=14.6, w=5.2)
        loc.add('sandbags', x=-4.2, D=8.2, w=3.2)
        loc.add('sandbags', x=4.2, D=8.2, w=3.2)
        loc.add('team_flag', x=-11.0, D=13.4, emblem='lion')
        loc.add('team_flag', x=11.0, D=13.4, emblem='croc')
        loc.add('catapult', x=9.0, D=10.6, dir=-1, fire=s._cat_fire)
        loc.add('water_barrel', x=-9.4, D=10.8)
        loc.add('mud', x=5.6, D=6.6, r=1.3, rd=0.5)
        loc.add('mud', x=-5.0, D=6.4, r=1.1, rd=0.45)
    else:
        loc.add('flowers', x=-5.0, D=8.4, n=10)
        loc.add('flowers', x=5.0, D=8.6, n=10)
        loc.add('bush', x=-10.6, D=11.6, h=1.0, wide=1.3, flowers=True)
        loc.add('bush', x=10.6, D=11.4, h=1.0, wide=1.3, flowers=True)
    if bridge is not None:
        loc.add('xbridge', x0=STREAM[0] - 0.5, x1=STREAM[1] + 0.5, D=9.4, w=1.6, built=bridge)
    if night:
        loc.add('lights', points=[(-11.0, 15.4), (-4.0, 16.0), (4.0, 16.0), (11.0, 15.4)], glow=0.5)
        loc.add('campfire', x=-6.4, D=11.6)
        loc.add('team_flag', x=-2.4, D=12.4, emblem='lion')
        loc.add('team_flag', x=2.4, D=12.4, emblem='croc')
    loc.add('fern', x=-6.6, D=2.6)
    loc.add('fern', x=6.6, D=2.8)
    loc.scatter_grass(50, avoid=[(0.0, 12.0, 99)])
    loc.grass = [g for g in loc.grass if abs(g[0]) > 2.2]
    return loc


def lion_camp(s, t0):
    loc = s.location(t0, name='lion camp', sky='day', ground='jungle', seed=903, mountains='green')
    loc.add('tent', x=-6.0, D=13.0, col=(200, 90, 70), flag=(220, 50, 50))
    loc.add('tent', x=6.4, D=14.0, col=(210, 120, 80), flag=(220, 50, 50))
    loc.add('table', x=-1.4, D=10.8, style='fruit')
    loc.add('water_barrel', x=4.4, D=10.6)
    loc.add('team_flag', x=9.6, D=12.0, emblem='lion')
    loc.add('tree', x=-11.0, D=12.0)
    loc.add('fern', x=-6.4, D=2.6)
    loc.add('fern', x=6.4, D=2.8)
    loc.scatter_grass(40, avoid=[(-1.4, 10.8, 1.2)])
    return loc


def croc_camp(s, t0):
    loc = s.location(t0, name='croc camp', sky='day', seed=904, mountains='rocky')
    loc.add('mud', x=-3.0, D=11.6, r=2.4, rd=0.9)
    loc.add('reeds', x=-8.0, D=12.0, w=4.0)
    loc.add('reeds', x=8.0, D=12.6, w=4.0)
    loc.add('tent', x=6.0, D=14.6, col=(80, 150, 90), flag=(60, 160, 80), fdir=-1)
    loc.add('team_flag', x=-9.6, D=13.0, emblem='croc')
    loc.add('palm', x=11.0, D=11.4, bend=-1.0)
    loc.add('fern', x=-6.4, D=2.6)
    loc.add('fern', x=6.4, D=2.8)
    loc.scatter_grass(40, avoid=[(-3.0, 11.6, 3.0)])
    return loc


# ============================================================================= A: HOOK - the battle is already on
def part_a(s, L, G, K, C, P, M, O):
    t = TA
    s.music(t, 'snowfight')
    s.shot_rect(t, -9.0, 9.0, 10.4, -0.3, 6.6)
    s.title_card(t + 0.4, t + 3.4, 'Jungle Tales', 'The Great Mango War')
    # 1. Sheru squirts Chhupa
    L.gesture(t + 0.2, t + 1.4, 'point', at='chhupa', hand='R')
    squirt(s, L, t + 0.3, target(M, t + 0.8), 1)
    splat(s, M, t + 0.8, 1, until=t + 34.0)
    F(M, t + 0.8, 'wow', 'closed', 'up')
    # 2. Chhupa's balloon -> Gappu's belly
    throw(s, 'water_balloon', hand(M, t + 1.8, -1), target(G, t + 2.6, 0.45), t + 1.8, var=1)
    splat(s, G, t + 2.6, 1, 0.45, until=t + 34.0)
    F(G, t + 2.6, 'wow', 'wide', 'angry', 'anger', 1.0)
    S(s, t + 1.8, ['gappu'], 'medium')
    # 3. Gappu's trunk jet drenches Kaalu AND Pando
    trunk_jet(s, G, t + 3.6, target(C, t + 4.3))
    trunk_jet(s, G, t + 4.4, target(P, t + 5.1))
    for a in (C, P):
        F(a, t + 4.4, 'wow', 'closed', 'up')
        a.shiver(t + 5.2, t + 6.4)
    s.shot_rect(t + 3.6, -8.0, 8.6, 10.0, -0.3, 4.0)
    # 4. Pando's catapult mango - Kiki ducks - BONK on Sheru
    s.sfx(t + 6.4, 'boing', 0.9)
    throw(s, 'mango', (8.0, 10.6, 2.4), (-4.4, 8.95, 2.0), t + 6.4, dur=1.0, arc=2.0, burst=False)
    K.squash(t + 6.8, 0.55, 0.8)
    s.sfx(t + 7.4, 'bonk', 1.0)
    L.emote(t + 7.5, t + 9.0, 'stars')
    F(L, t + 7.4, 'flat', 'dizzy', 'up')
    S(s, t + 6.6, ['lion', 'redpanda'], 'medium')
    # 5. Kiki spins with two water guns
    K.spin(t + 8.6, t + 9.6, 2)
    K.hold(t + 8.4, t + 34.0, 'water_gun', 'L')
    squirt(s, K, t + 8.8, target(C, t + 9.3), 1, n=5)
    squirt(s, K, t + 9.2, target(M, t + 9.7), 1, n=5, snd=False)
    S(s, t + 8.4, ['redpanda'], 'full')
    # 6. Kaalu charges with a GIANT balloon... trips... it bursts on himself
    C.hold(t + 10.0, t + 12.2, 'water_balloon', 'R')
    C.gesture(t + 10.0, t + 12.2, 'hold_up', hand='R')
    C.run(t + 10.4, t + 11.8, (2.6, 8.9))
    F(C, t + 10.4, 'laugh', 'angry', 'angry')
    C.fall(t + 12.0, 1.6)
    s.prop('splash', t + 12.2, t + 12.9, 2.6, 8.85, 1.2, scale=4.0)
    s.sfx(t + 12.2, 'splash', 1.2)
    S(s, t + 10.4, ['crocodile'], 'full', 0.4)
    # 7. Sheru counter-charges... slips... SPLASH into the stream
    L.ok_water = [(t + 13.6, t + 18.6)]
    L.run(t + 13.2, t + 14.0, (-2.2, 9.2))
    L.slide(t + 14.0, t + 14.6, (-0.4, 9.4))
    L.spin(t + 14.0, t + 14.6, 1)
    s.sfx(t + 14.0, 'slide_up', 0.8)
    s.sfx(t + 14.6, 'splash', 1.2)
    L.mode(t + 14.6, t + 16.8, 'swim')
    s.prop('splash', t + 14.6, t + 15.2, -0.4, 9.3, 0.6, scale=3.0)
    F(L, t + 14.8, 'wow', 'closed', 'sad')
    S(s, t + 13.2, ['lion'], 'medium', 0.4)
    L.walk(t + 16.8, t + 17.8, (-2.6, 9.0))
    L.sp['mane_wet'] = [(t + 15.0, t + 34.0)]
    # 8. a catapult mango lands in laughing Gappu's mouth - gulp!
    G.laugh(t + 16.4, t + 17.6)
    s.sfx(t + 16.4, 'laugh', 0.8)
    throw(s, 'mango', (8.0, 10.6, 2.4), (-6.6, 9.55, 2.0), t + 16.8, dur=1.0, arc=2.0, burst=False)
    s.sfx(t + 17.8, 'gulp', 1.0)
    G.squash(t + 17.8, 1.15, 0.4)
    F(G, t + 18.0, 'chew', 'happy', 'up', 'heart', 1.0)
    S(s, t + 17.2, ['gappu'], 'close')
    # 9. Kiki and Chhupa throw at the same moment - the balloons collide over the stream
    throw(s, 'water_balloon', hand(K, t + 19.4, 1), (0.0, 9.3, 2.6), t + 19.4, dur=0.6, var=0, arc=0.6)
    throw(s, 'water_balloon', hand(M, t + 19.4, -1), (0.05, 9.3, 2.6), t + 19.4, dur=0.6, var=3, arc=0.6)
    s.shot_rect(t + 19.2, -4.0, 4.0, 9.2, -0.3, 3.6)
    for a in (K, M):
        F(a, t + 20.2, 'wow', 'wide', 'up', '!', 0.8)
    # 10. Pando opens an umbrella - Gappu's jet bounces back onto Gappu
    P.hold(t + 21.0, t + 24.0, 'umbrella', 'R')
    P.gesture(t + 21.0, t + 24.0, 'hold_up', hand='R')
    trunk_jet(s, G, t + 21.4, target(P, t + 22.0, 1.1))
    for k in range(8):
        s.drop('water_jet', t + 22.1 + k * 0.05, t + 22.7 + k * 0.05, target(P, t + 22.1, 1.1), target(G, t + 22.7, 0.75), arc=0.4, scale=2.4, var=k)
    F(G, t + 22.8, 'wow', 'closed', 'up')
    F(P, t + 22.4, 'grin', 'happy', 'sly')
    S(s, t + 21.0, ['panda'], 'medium')
    S(s, t + 22.6, ['gappu'], 'medium')
    # TEASER: the old mango tree CRACKS... everybody freezes
    s.music(t + 24.4, 'tension', 0.9)
    s.sfx(t + 24.4, 'crack', 1.2)
    s.shake(t + 24.4, 5, 0.6)
    s.shot_rect(t + 24.4, -6.0, 6.0, 23.0, 0.0, 10.5)
    for a in (L, G, K, C, P, M):
        a.look_at(t + 24.6, t + 28.4, (0.0, 23.0, 5.0))
        F(a, t + 24.8, 'o', 'wide', 'up', '!', 1.4)
    s.shot_rect(t + 26.4, -9.0, 9.0, 10.4, -0.3, 6.6)
    # ...shrug... and the chaos goes on
    for a in (L, C):
        a.gesture(t + 28.4, t + 29.4, 'shrug')
    s.music(t + 29.4, 'snowfight')
    squirt(s, L, t + 29.6, target(C, t + 30.1), 1)
    throw(s, 'water_balloon', hand(M, t + 29.8, -1), target(K, t + 30.6), t + 29.8, var=2)
    throw(s, 'mango', (8.0, 10.6, 2.4), (-7.0, 9.55, 2.4), t + 30.2, dur=1.0, arc=1.6, burst=False)
    s.sfx(t + 31.2, 'bonk', 0.8)
    s.shot_rect(t + 29.6, -9.0, 9.0, 10.4, -0.3, 6.6)
    S(s, t + 31.6, ['lion', 'crocodile'], 'medium')
    dip(s, TB)


# ============================================================================= B: one day earlier
def part_b(s, L, G, K, C, P, M, O):
    t = TB
    for a, (x, D) in ((L, (-4.0, 9.4)), (G, (-7.4, 10.0)), (K, (-1.8, 8.6)), (C, (3.6, 9.2)), (P, (6.4, 10.0)), (M, (2.2, 8.6))):
        a.teleport(t, x, D)
    O.teleport(t, -1.6, 21.6)
    s.music(t, 'happy')
    s.caption(t + 0.4, t + 3.2, 'One day earlier...')
    s.shot_rect(t, -9.0, 9.0, 10.6, -0.3, 7.0)
    # everybody plays together (both banks): Gappu's fun shower, Kiki dances in it, cards, mangoes
    G.gesture(t + 1.0, t + 4.0, 'arms_up')
    for k in range(5):
        s.prop('splash', t + 1.2 + k * 0.5, t + 1.7 + k * 0.5, -7.2 + 0.3 * (k % 2), 9.95, 2.8, scale=2.6, var=k)
    K.dance(t + 1.0, t + 6.0, 'hop')
    P.hold(t + 1.0, t + 8.0, 'mango', 'R')
    P.gesture(t + 1.0, t + 8.0, 'eat', hand='R')
    F(P, t + 1.0, 'chew', 'happy', 'up')
    L.gesture(t + 1.0, t + 6.0, 'wave_both')
    C.gesture(t + 1.0, t + 6.0, 'wave_both')
    F(L, t + 1.0, 'grin', 'happy', 'up')
    F(C, t + 1.0, 'grin', 'happy', 'up')
    M.dance(t + 1.0, t + 6.0, 'twist')
    S(s, t + 3.4, ['gappu', 'redpanda'], 'medium')
    S(s, t + 5.4, ['panda', 'chhupa'], 'medium')
    O.sit(t, t + 9.4)
    O.hold(t, t + 9.4, 'book', 'R')
    O.gesture(t, t + 9.4, 'offer', hand='R')
    s.shot_rect(t + 7.2, -3.6, 1.4, 21.6, -0.3, 3.2)
    # a GOLDEN mango glows on the old tree!
    s.sfx(t + 9.4, 'sparkle', 1.0)
    s.sfx(t + 9.6, 'magic', 0.8)
    s.shot_rect(t + 9.4, -3.6, 4.4, 23.0, 3.0, 8.0)
    for a in (L, G, K, C, P, M, O):
        a.look_at(t + 9.6, t + 15.0, (0.4, 23.0, 5.4))
    for k, (a, nm) in enumerate(((L, 'lion'), (C, 'crocodile'), (P, 'panda'), (K, 'redpanda'))):
        F(a, t + 11.6 + k * 1.1, 'wow', 'heart', 'up', '!', 1.0)
        S(s, t + 11.6 + k * 1.1, [nm], 'close')
    # race to the tree: Sheru from the left, Kaalu from the right
    s.music(t + 16.0, 'adventure')
    L.run(t + 16.0, t + 19.6, (-2.2, 14.0), (-2.0, 22.0), (-1.1, 22.0))
    C.run(t + 16.0, t + 19.6, (2.2, 14.0), (2.0, 22.0), (1.1, 22.0))
    S(s, t + 16.0, ['lion', 'crocodile'], 'full', 0.6)
    O.walk(t + 16.4, t + 17.6, (-3.4, 21.0))
    # both grab it at once - tug of war!
    s.drop('golden_mango', t + 19.4, t + 20.0, (0.4, 23.0, 5.4), (0.0, 21.95, 1.4), scale=2.2)
    s.prop('golden_mango', t + 20.0, t + 26.0, 0.0, 21.95, 1.4, scale=2.2)
    for a, sd in ((L, 1), (C, -1)):
        a.mode(t + 20.2, t + 26.0, 'pull', side=-sd)
        F(a, t + 20.2, 'wavy', 'closed', 'angry')
    for tk in (21.0, 22.4, 23.8):
        s.sfx(t + tk, 'creak', 0.7)
    s.shot_rect(t + 20.0, -3.0, 3.0, 22.0, -0.3, 3.2)
    O.gesture(t + 22.0, t + 24.0, 'stop', hand='L')
    F(O, t + 22.0, 'frown', 'wide', 'angry')
    S(s, t + 22.0, ['owl'], 'medium')
    S(s, t + 24.0, ['lion', 'crocodile'], 'medium')
    # it slips... flies... SPLASH - and floats away down the stream
    s.sfx(t + 26.0, 'pop', 1.0)
    for a in (L, C):
        a.fall(t + 26.1, 1.6)
    s.drop('golden_mango', t + 26.0, t + 27.0, (0.0, 21.95, 1.4), (0.2, 19.0, 0.0), arc=1.6, scale=2.2)
    s.sfx(t + 27.0, 'splash', 0.9)
    s.float_item('golden_mango', t + 27.0, t + 37.0, (0.2, 19.0), (0.0, 3.6), scale=2.2, h=0.05)
    s.shot_rect(t + 26.0, -4.0, 4.0, 21.0, -0.3, 4.0)
    for a in (G, K, P, M):
        a.look_at(t + 28.0, t + 36.0, (0.0, 8.0, 0.0))
    s.shot_rect(t + 29.0, -4.0, 4.0, 9.6, -0.3, 3.2)
    for a in (K, M):
        F(a, t + 31.0, 'wow', 'wide', 'up', '!', 1.0)
    s.sfx(t + 33.0, 'aww', 1.0)
    s.music(t + 33.0, 'sad', 0.8)
    s.shot_rect(t + 33.0, -9.0, 9.0, 10.6, -0.3, 6.0)
    # BLAME!
    L.walk(t + 33.0, t + 36.0, (-2.3, 21.8), (-3.4, 9.4))
    C.walk(t + 33.0, t + 36.0, (2.3, 21.8), (3.4, 9.4))
    s.music(t + 36.6, 'tension')
    L.gesture(t + 36.6, t + 38.4, 'point', at='crocodile', hand='R')
    F(L, t + 36.6, 'frown', 'angry', 'angry', 'anger', 1.4)
    S(s, t + 36.6, ['lion'], 'close')
    C.gesture(t + 38.4, t + 40.2, 'point', at='lion', hand='L')
    F(C, t + 38.4, 'frown', 'angry', 'angry', 'anger', 1.4)
    S(s, t + 38.4, ['crocodile'], 'close')
    # left bank is MINE - right bank is MINE
    L.gesture(t + 40.6, t + 42.2, 'point', at='left', hand='L')
    C.gesture(t + 40.6, t + 42.2, 'point', at='right', hand='R')
    s.shot_rect(t + 40.6, -6.0, 6.0, 9.4, -0.3, 3.4)
    s.sfx(t + 40.8, 'stamp', 0.8)
    # picking teams: Gappu -> lion, Chhupa -> croc, Kiki -> lion, Pando torn... a mango basket lures him
    L.gesture(t + 43.0, t + 44.2, 'come_here', hand='L')
    G.walk(t + 43.4, t + 45.4, (-6.6, 9.6))
    S(s, t + 43.0, ['lion', 'gappu'], 'medium')
    C.gesture(t + 45.6, t + 46.8, 'come_here', hand='R')
    M.jump(t + 46.0, 0.6, 0.5)
    M.walk(t + 46.6, t + 47.8, (2.8, 9.0))
    S(s, t + 45.6, ['crocodile', 'chhupa'], 'medium')
    K.hop(t + 48.0, t + 49.2, (-2.6, 9.0), height=0.4)
    K.gesture(t + 49.2, t + 50.4, 'thumbs_up', hand='R')
    S(s, t + 48.0, ['redpanda'], 'medium')
    # Pando: left? right? left?...
    P.walk(t + 50.6, t + 51.6, (5.4, 9.8))
    for k, tr in enumerate((-0.8, 0.8, -0.8, 0.8)):
        P.face(t + 51.8 + k * 0.5, tr)
    F(P, t + 51.8, 'o', 'open', 'up', '?', 1.6)
    S(s, t + 50.6, ['panda'], 'medium')
    C.hold(t + 53.6, t + 56.0, 'basket_fruit', 'R')
    C.gesture(t + 53.6, t + 56.0, 'offer', hand='R')
    F(C, t + 53.6, 'smirk', 'open', 'sly')
    S(s, t + 53.6, ['crocodile'], 'medium')
    F(P, t + 55.0, 'grin', 'heart', 'up', 'heart', 1.0)
    P.run(t + 55.2, t + 56.4, (6.6, 9.8))
    P.hold(t + 56.0, t + 60.0, 'basket_fruit', 'R')
    S(s, t + 55.2, ['panda'], 'full', 0.4)
    L.gesture(t + 57.0, t + 58.2, 'facepalm')
    S(s, t + 57.0, ['lion'], 'medium')
    # the generals put on their caps... salute... WAR!
    s.on_actor('general_cap', t + 59.6, SPLAT_END, L, dh=1.6, scale=1.7, var=0)
    s.on_actor('general_cap', t + 59.6, SPLAT_END, C, dh=1.5, scale=1.7, var=1)
    L.sp['acc_off'] = [(t + 59.6, TF)]
    s.sfx(t + 59.6, 'pop', 0.7)
    s.sfx(t + 60.0, 'drumroll', 1.0)
    L.gesture(t + 60.2, t + 62.4, 'hold_up', hand='R')
    C.gesture(t + 60.2, t + 62.4, 'hold_up', hand='L')
    s.shot_rect(t + 59.6, -6.6, 6.6, 9.4, -0.3, 3.4)
    O.look_at(t + 62.6, t + 66.0, (0.0, 9.0, 1.0))
    O.shake_head(t + 63.0, t + 64.6)
    F(O, t + 62.6, 'frown', 'open', 'sad', 'sweat', 1.6)
    S(s, t + 62.6, ['owl'], 'medium')
    s.shot_rect(t + 66.0, -10.0, 10.0, 12.0, -0.3, 8.0, move=3.0)
    dip(s, TC1)


# ============================================================================= C1: Team Lion camp
def part_c1(s, L, G, K):
    t = TC1
    L.teleport(t, -2.6, 9.4)
    G.teleport(t, 2.8, 10.0)
    K.teleport(t, -0.4, 9.0)
    s.music(t, 'silly')
    s.caption(t + 0.4, t + 3.0, 'TEAM LION')
    s.shot_rect(t, -9.0, 9.0, 11.0, -0.3, 6.0)
    # the battle plan... upside down
    L.hold(t + 1.0, t + 10.0, 'map', 'R')
    L.gesture(t + 1.0, t + 6.4, 'hold_up', hand='R')
    F(L, t + 1.0, 'smirk', 'open', 'sly')
    S(s, t + 2.4, ['lion'], 'medium')
    G.nod(t + 4.0, t + 5.4)
    K.walk(t + 5.4, t + 6.4, (-1.6, 9.2))
    K.gesture(t + 6.6, t + 7.6, 'reach', at='lion', hand='L')
    s.sfx(t + 6.8, 'whoosh', 0.6)
    L.spin(t + 6.8, t + 7.4, 1)
    F(L, t + 7.6, 'innocent', 'open', 'up', 'sweat', 1.2)
    S(s, t + 6.6, ['lion', 'redpanda'], 'medium')
    K.gesture(t + 8.6, t + 9.8, 'facepalm')
    # Gappu fills his 'water tank' (trunk) at the barrel...
    G.walk(t + 10.4, t + 11.6, (3.6, 10.1))
    G.squash(t + 12.0, 1.2, 2.0)
    for k in range(4):
        s.sfx(t + 12.0 + k * 0.4, 'gulp', 0.6)
    F(G, t + 12.0, 'o', 'closed', 'up')
    S(s, t + 11.6, ['gappu'], 'medium')
    # ...and tests it - right on General Sheru
    G.face(t + 14.4, -0.7)
    L.walk(t + 13.0, t + 14.2, (0.6, 9.6))
    trunk_jet(s, G, t + 14.6, target(L, t + 15.2))
    L.sp['mane_wet'] = L.sp.get('mane_wet', []) + [(t + 15.4, t + 24.0)]
    F(L, t + 15.4, 'flat', 'closed', 'angry', 'anger', 1.4)
    L.shiver(t + 15.6, t + 17.2)
    S(s, t + 14.4, ['lion', 'gappu'], 'medium')
    S(s, t + 17.0, ['gappu'], 'close')
    F(G, t + 17.0, 'innocent', 'happy', 'up')
    s.sfx(t + 17.2, 'giggle', 0.8)
    # Kiki tests her water gun - backwards!
    K.hold(t + 19.0, t + 26.0, 'water_gun', 'R')
    K.gesture(t + 19.0, t + 21.0, 'point', at='right', hand='R')
    F(K, t + 19.0, 'smirk', 'open', 'sly')
    S(s, t + 19.0, ['redpanda'], 'medium')
    s.sfx(t + 21.2, 'squirt', 0.9)
    s.on_actor('splash', t + 21.2, t + 21.8, K, dh=0.85, scale=2.2)
    F(K, t + 21.3, 'wow', 'closed', 'up')
    K.squash(t + 21.3, 0.85, 0.3)
    S(s, t + 21.2, ['redpanda'], 'close')
    K.shake_head(t + 22.4, t + 23.6)
    L.laugh(t + 23.6, t + 25.4)
    G.laugh(t + 23.6, t + 25.4)
    s.sfx(t + 23.8, 'laugh', 0.8)
    S(s, t + 23.6, ['lion', 'gappu'], 'medium')
    # training march: left, right... Gappu trips
    s.music(t + 26.4, 'adventure')
    L.walk(t + 26.4, t + 27.2, (-4.0, 9.6))
    G.walk(t + 26.4, t + 27.2, (-7.0, 10.0))
    K.walk(t + 26.4, t + 27.2, (-5.6, 9.0))
    for a, dx in ((L, 7.0), (G, 7.0), (K, 7.0)):
        x, D, _ = a.world_pos(t + 27.2)
        a.walk(t + 27.6, t + 31.6, (x + dx, D))
        a.gesture(t + 27.6, t + 31.6, 'arms_up')
    for k in range(8):
        s.sfx(t + 27.8 + k * 0.5, 'thump', 0.35)
    s.shot_rect(t + 27.6, -8.0, 6.0, 10.0, -0.3, 4.6, move=2.0)
    G.fall(t + 31.8, 1.8)
    s.sfx(t + 31.9, 'thump', 1.0)
    s.shake(t + 31.9, 6, 0.4)
    L.jump(t + 31.9, 0.4, 0.4)
    K.jump(t + 31.9, 0.5, 0.4)
    S(s, t + 31.8, ['gappu'], 'medium')
    # SALUTE! Team Lion is ready
    for a in (L, G, K):
        a.gesture(t + 35.0, t + 38.0, 'cheer')
        F(a, t + 35.0, 'grin', 'angry', 'angry')
    s.sfx(t + 35.0, 'cheer', 0.8)
    s.music(t + 35.0, 'victory')
    s.shot_rect(t + 35.0, -2.6, 5.6, 9.8, -0.3, 3.8)
    S(s, t + 38.4, ['lion'], 'close')
    L.gesture(t + 38.4, t + 40.0, 'point', at='right', hand='R')
    F(L, t + 38.4, 'grin', 'angry', 'angry')
    s.shot_rect(t + 41.0, -9.0, 9.0, 11.0, -0.3, 6.0, move=2.0)
    dip(s, TC2)


# ============================================================================= C2: Team Croc camp
def part_c2(s, C, P, M):
    t = TC2
    C.teleport(t, 0.6, 9.6)
    P.teleport(t, 4.4, 10.2)
    M.teleport(t, 2.6, 9.2)
    s.music(t, 'sneaky')
    s.caption(t + 0.4, t + 3.0, 'TEAM CROC')
    s.shot_rect(t, -9.0, 9.0, 11.0, -0.3, 6.0)
    # General Kaalu marches up and down (drum)
    C.walk(t + 1.0, t + 3.0, (-1.6, 9.4))
    C.walk(t + 3.2, t + 5.4, (1.6, 9.4))
    for k in range(9):
        s.sfx(t + 1.0 + k * 0.5, 'thump', 0.3)
    F(C, t + 1.0, 'frown', 'angry', 'angry')
    S(s, t + 2.0, ['crocodile'], 'full', 0.4)
    # Pando builds the mango catapult...
    s.prop('dust', t + 6.0, t + 6.6, 5.6, 10.6, 0.4, scale=2.6)
    s.prop('dust', t + 6.6, t + 7.2, 6.0, 10.6, 0.6, scale=2.6, var=1)
    s.prop('dust', t + 7.2, t + 7.8, 5.4, 10.6, 0.4, scale=2.6, var=2)
    for tk in (6.0, 6.5, 7.0, 7.5):
        s.sfx(t + tk, 'knock', 0.7)
    P.walk(t + 5.6, t + 6.0, (5.0, 10.4))
    S(s, t + 5.6, ['panda'], 'medium')
    s.sfx(t + 8.2, 'tada', 0.8)
    F(P, t + 8.2, 'grin', 'happy', 'up', 'sparkle', 1.0)
    # ...test shot: straight UP... and down on his own head
    s.sfx(t + 10.0, 'boing', 1.0)
    s.drop('mango', t + 10.0, t + 11.4, (6.4, 10.6, 1.5), (6.4, 10.6, 9.0), arc=0.0, scale=2.0)
    P.walk(t + 10.2, t + 11.0, (6.2, 10.55))
    P.look_at(t + 10.0, t + 13.0, (6.4, 10.6, 8.0))
    F(P, t + 10.4, 'o', 'wide', 'up')
    s.drop('mango', t + 11.4, t + 12.6, (6.4, 10.6, 9.0), (6.25, 10.5, 1.65), scale=2.0)
    s.sfx(t + 12.6, 'bonk', 1.0)
    P.emote(t + 12.7, t + 14.4, 'stars')
    F(P, t + 12.7, 'flat', 'dizzy', 'up')
    s.shot_rect(t + 10.0, 3.4, 9.0, 10.6, -0.3, 9.4)
    S(s, t + 12.6, ['panda'], 'close')
    # sad Pando eats the mango (of course)
    P.hold(t + 14.4, t + 17.0, 'mango', 'R')
    P.gesture(t + 14.4, t + 17.0, 'eat', hand='R')
    F(P, t + 14.4, 'chew', 'closed', 'sad')
    for k in range(3):
        s.sfx(t + 14.8 + k * 0.6, 'crunch', 0.7)
    S(s, t + 14.4, ['panda'], 'medium')
    # Chhupa fills water balloons... bigger... bigger... POP in his face
    M.walk(t + 17.4, t + 18.4, (1.4, 9.0))
    M.hold(t + 18.6, t + 22.6, 'water_balloon', 'R')
    M.gesture(t + 18.6, t + 22.6, 'hold_up', hand='R')
    S(s, t + 18.6, ['chhupa'], 'medium')
    for k in range(3):
        s.sfx(t + 19.0 + k * 0.9, 'slide_up', 0.6)
    s.on_actor('water_balloon', t + 19.6, t + 22.6, M, dh=1.2, dx=0.35, scale=2.4, var=2)
    s.on_actor('water_balloon', t + 20.6, t + 22.6, M, dh=1.25, dx=0.35, scale=3.2, var=2)
    s.sfx(t + 22.6, 'pop', 1.2)
    s.on_actor('splash', t + 22.6, t + 23.4, M, dh=1.05, scale=3.0)
    F(M, t + 22.7, 'wow', 'closed', 'up')
    M.squash(t + 22.7, 0.8, 0.3)
    S(s, t + 22.4, ['chhupa'], 'close')
    C.laugh(t + 24.0, t + 25.6)
    s.sfx(t + 24.2, 'laugh', 0.8)
    S(s, t + 24.0, ['crocodile'], 'medium')
    # inspection: Chhupa salutes with the wrong hand, Pando salutes while eating
    C.walk(t + 26.4, t + 27.6, (1.0, 9.6))
    M.gesture(t + 27.8, t + 30.0, 'hold_up', hand='L')
    P.walk(t + 26.6, t + 28.0, (4.0, 9.8))
    P.hold(t + 28.0, t + 32.0, 'mango', 'L')
    P.gesture(t + 28.0, t + 30.0, 'hold_up', hand='R')
    P.gesture(t + 30.0, t + 32.0, 'eat', hand='L')
    s.sfx(t + 30.4, 'crunch', 0.6)
    s.shot_rect(t + 27.8, 0.0, 6.0, 9.6, -0.3, 3.6)
    C.gesture(t + 30.4, t + 31.6, 'facepalm')
    S(s, t + 30.4, ['crocodile'], 'medium')
    # Kaalu's war dance - everybody joins
    s.music(t + 32.6, 'dance')
    for a, st in ((C, 'twist'), (P, 'bounce'), (M, 'hop')):
        a.dance(t + 32.8, t + 39.0, st)
    s.shot_rect(t + 32.8, -1.0, 7.0, 9.8, -0.3, 3.8, move=1.0)
    S(s, t + 35.0, ['crocodile'], 'close')
    S(s, t + 37.0, ['panda', 'chhupa'], 'medium')
    for a in (C, P, M):
        a.gesture(t + 39.4, t + 42.0, 'cheer')
        F(a, t + 39.4, 'grin', 'angry', 'angry')
    s.sfx(t + 39.4, 'cheer', 0.8)
    s.shot_rect(t + 39.4, -1.0, 7.0, 9.8, -0.3, 3.8)
    s.caption(t + 43.6, t + 47.0, 'The next morning...')
    s.shot_rect(t + 42.4, -9.0, 9.0, 11.0, -0.3, 6.0, move=2.0)
    dip(s, TD)


# ============================================================================= D: THE BATTLE
def part_d(s, L, G, K, C, P, M, O):
    t = TD
    for a, (x, D) in list(zip((L, G, K), LPOS.values())) + list(zip((C, P, M), CPOS.values())):
        a.teleport(t, x, D)
    O.teleport(t, -1.4, 21.8)
    s.music(t, 'tension')
    s.shot_rect(t, -10.0, 10.0, 11.0, -0.3, 7.0)
    # the standoff: close-ups
    for k, (a, nm) in enumerate(((L, 'lion'), (C, 'crocodile'), (G, 'gappu'), (P, 'panda'), (K, 'redpanda'), (M, 'chhupa'))):
        F(a, t + 2.4 + k * 0.9, 'flat', 'angry', 'angry')
        S(s, t + 2.4 + k * 0.9, [nm], 'close')
    s.sfx(t + 2.4, 'drumroll', 1.0)
    s.roll('leaf', t + 5.0, t + 9.0, [(-4.0, 7.0), (5.0, 7.4)], scale=2.0, radius=0.08)
    s.shot_rect(t + 7.8, -6.0, 6.0, 8.6, -0.3, 3.0)
    O.gesture(t + 8.4, t + 10.4, 'stop', hand='L')
    F(O, t + 8.4, 'frown', 'wide', 'up', 'sweat', 1.4)
    S(s, t + 8.4, ['owl'], 'medium')
    # CHARGE!
    L.hold(t + 10.6, t + 12.0, 'whistle', 'L')
    L.gesture(t + 10.6, t + 11.4, 'cover_mouth', hand='L')
    s.sfx(t + 10.8, 'whistle', 1.0)
    S(s, t + 10.6, ['lion'], 'close')
    s.music(t + 11.6, 'snowfight')
    L.hold(t + 11.6, TE + 18.4, 'water_gun', 'R')
    C.hold(t + 11.6, TE + 18.4, 'water_gun', 'L')
    K.hold(t + 11.6, TE + 18.4, 'water_gun', 'R')
    s.crowd_react(t + 11.6, t + 13.0, 'cheer', None)
    s.shot_rect(t + 11.6, -10.0, 10.0, 10.6, -0.3, 6.6)
    for a in (L, G, K, C, P, M):
        a.jump(t + 11.8, 0.5, 0.45)
        F(a, t + 11.8, 'laugh', 'angry', 'angry')
    # round 1: trunk jet vs balloon barrage - Chhupa hides behind big Pando
    trunk_jet(s, G, t + 13.6, target(M, t + 14.3))
    M.walk(t + 13.8, t + 14.4, (6.2, 9.9))
    s.prop('splash', t + 14.3, t + 14.9, 6.4, 9.5, 1.4, scale=3.0)
    splat(s, P, t + 14.3, 1, 0.55)
    F(P, t + 14.4, 'wow', 'closed', 'angry')
    S(s, t + 13.6, ['gappu'], 'medium')
    S(s, t + 14.6, ['panda', 'chhupa'], 'medium')
    for k in range(3):
        throw(s, 'water_balloon', hand(M, t + 16.0 + k * 0.6, -1), target(G, t + 16.8 + k * 0.6, 0.5 + 0.1 * k), t + 16.0 + k * 0.6, var=k)
    splat(s, G, t + 16.8, 0, 0.5)
    splat(s, G, t + 17.4, 3, 0.62, dx=0.2)
    F(G, t + 17.0, 'wow', 'closed', 'up')
    s.shot_rect(t + 16.0, -8.0, 7.0, 10.0, -0.3, 4.6)
    # round 2: the mango salvo - Kiki dodges everything
    s._cat_fire.extend([t + 19.6, t + 21.0, t + 22.4])
    for k in range(3):
        tk = t + 19.6 + k * 1.4
        s.sfx(tk, 'boing', 0.8)
        to = (-2.8 + (k - 1) * 1.0, 9.0, 0.0) if k != 2 else (-6.8, 9.5, 1.8)
        throw(s, 'mango', (8.4, 10.6, 2.4), to, tk, dur=1.0, arc=2.4, burst=False)
    K.leap(t + 20.4, t + 20.9, (-3.6, 9.2), height=0.8)
    K.leap(t + 21.8, t + 22.3, (-2.2, 9.0), height=0.8)
    K.spin(t + 21.8, t + 22.3, 1)
    F(K, t + 20.4, 'grin', 'happy', 'sly')
    S(s, t + 19.6, ['redpanda'], 'full')
    s.sfx(t + 23.4, 'bonk', 0.9)
    G.emote(t + 23.5, t + 25.0, 'stars')
    S(s, t + 23.2, ['gappu'], 'medium')
    # round 3: Kiki LEAPS over the stream and paints Kaalu's back
    K.leap(t + 25.6, t + 26.6, (2.0, 9.4), height=1.4)
    s.sfx(t + 25.6, 'whoosh_up', 0.8)
    s.shot_rect(t + 25.4, -4.0, 4.0, 9.2, -0.3, 3.6)
    K.tiptoe(t + 26.8, t + 28.2, (3.8, 9.6))
    F(K, t + 26.8, 'smirk', 'open', 'sly')
    S(s, t + 26.8, ['redpanda', 'crocodile'], 'medium')
    K.gesture(t + 28.4, t + 29.2, 'push', hand='R')
    splat(s, C, t + 28.8, 0, 0.55, dx=-0.15, scale=2.0)
    s.sfx(t + 28.8, 'splat', 1.0)
    F(C, t + 29.0, 'wow', 'wide', 'up', '!', 1.0)
    C.jump(t + 29.0, 0.5, 0.4)
    K.leap(t + 29.6, t + 30.6, (-2.6, 9.1), height=1.4)
    s.sfx(t + 29.6, 'whoosh_up', 0.8)
    S(s, t + 29.6, ['redpanda'], 'full', 0.4)
    F(K, t + 30.8, 'tongue', 'happy', 'sly')
    # round 4: the GIANT balloon (Kaalu + Pando) - lands on Team Lion
    C.walk(t + 31.6, t + 32.6, (5.4, 9.4))
    C.gesture(t + 32.8, t + 34.6, 'hold_up')
    P.gesture(t + 32.8, t + 34.6, 'hold_up')
    s.prop('water_balloon', t + 32.8, t + 34.6, 6.2, 9.4, 2.6, scale=6.0, var=1)
    S(s, t + 32.6, ['crocodile', 'panda'], 'medium')
    s.sfx(t + 34.6, 'whoosh', 1.0)
    s.drop('water_balloon', t + 34.6, t + 36.0, (6.2, 9.4, 2.6), (-5.4, 9.3, 1.8), arc=2.4, scale=6.0, var=1)
    s.prop('splash', t + 36.0, t + 37.0, -5.4, 9.2, 1.4, scale=6.0)
    s.sfx(t + 36.0, 'splash', 1.3)
    s.shake(t + 36.0, 8, 0.5)
    s.shot_rect(t + 34.6, -9.0, 8.0, 10.0, -0.3, 6.0)
    L.sp['mane_wet'] = L.sp.get('mane_wet', []) + [(t + 36.2, t + 70.0)]
    splat(s, L, t + 36.1, 1, 0.5)
    for a in (L, G):
        F(a, t + 36.2, 'wow', 'closed', 'up')
        a.shiver(t + 36.6, t + 38.0)
    S(s, t + 37.0, ['lion', 'gappu'], 'medium')
    # round 5: Gappu becomes a TANK - wades across the stream with Sheru on his back
    G.ok_water = [(t + 39.0, t + 50.2)]
    L.carried_by(t + 38.8, t + 47.6, G, dx=-0.2, dD=0.1, h=1.0)
    s.sfx(t + 38.8, 'boing', 0.6)
    G.walk(t + 39.4, t + 42.4, (0.0, 9.5))
    G.mode(t + 41.0, t + 44.6, 'swim')
    s.prop('splash', t + 41.0, t + 41.6, -0.6, 9.4, 0.6, scale=3.0)
    s.sfx(t + 41.0, 'splash', 0.9)
    S(s, t + 39.4, ['gappu'], 'full', 0.6)
    squirt(s, L, t + 42.6, target(M, t + 43.1), 1)
    splat(s, M, t + 43.1, 1, 0.55)
    trunk_jet(s, G, t + 43.4, target(C, t + 44.1))
    G.walk(t + 44.6, t + 46.0, (2.0, 9.4))
    S(s, t + 42.6, ['gappu', 'chhupa'], 'medium')
    # Chhupa's balloon rain from above - the tank retreats
    M.walk(t + 43.4, t + 44.0, (4.6, 8.9))
    M.leap(t + 44.0, t + 44.6, (4.2, 8.32), height=0.8)
    M.rise(t + 44.0, t + 44.6, 0.0, 0.5)
    for k in range(4):
        throw(s, 'water_balloon', (4.0, 8.3, 1.6), target(G, t + 46.4 + k * 0.4, 0.8), t + 45.6 + k * 0.4, dur=0.6, var=k, arc=0.4)
    M.leap(t + 48.0, t + 48.6, (3.0, 9.1), height=0.6)
    M.rise(t + 48.0, t + 48.6, 0.5, 0.0)
    F(G, t + 46.6, 'wow', 'closed', 'sad', 'sweat', 1.4)
    G.walk(t + 47.2, t + 50.0, (-0.2, 9.5), (-6.4, 9.6))
    s.shot_rect(t + 45.6, -2.0, 6.0, 9.6, -0.3, 4.6)
    gx, gD, gh = G.world_pos(t + 47.6)
    hop_off(L, t + 47.6, (gx - 0.2, gD + 0.1, gh + 1.0), (-2.8, 9.0))
    hop_off_pos = (gx, gD, gh)
    S(s, t + 48.4, ['gappu', 'lion'], 'full', 0.6)
    # mid-video SUBSCRIBE pop-up during the calm 'retreat' wide shot
    s.shot_rect(t + 50.6, -10.0, 10.0, 11.0, -0.3, 7.0)
    s.music(t + 50.6, 'sneaky', 0.8)
    # round 6: the MUD fight - everybody gets covered
    s.music(t + 56.4, 'snowfight')
    pairs = ((C, L, 4), (P, G, 4), (M, K, 4), (L, C, 4), (G, P, 4), (K, M, 4))
    for k, (a, b, v) in enumerate(pairs):
        tk = t + 56.6 + k * 1.3
        side = 1 if a.world_pos(tk)[0] < 0 else -1
        a.gesture(tk - 0.3, tk + 0.3, 'point', at=b.name, hand='R' if side > 0 else 'L')
        throw(s, 'mud_ball', hand(a, tk, side), target(b, tk + 0.8, 0.6), tk, var=0, arc=1.0)
        splat(s, b, tk + 0.8, 4, 0.6 + 0.08 * (k % 2), dx=0.1 * (k % 3 - 1), scale=1.8)
    shots = [(56.6, ['crocodile', 'lion'], 'medium'), (59.2, ['panda', 'gappu'], 'medium'), (61.8, ['chhupa', 'redpanda'], 'medium')]
    for sh in shots:
        S(s, t + sh[0], sh[1], sh[2], 0.6)
    s.shot_rect(t + 64.4, -9.0, 9.0, 10.0, -0.3, 5.0)
    for a in (L, G, K, C, P, M):
        F(a, t + 65.0, 'tongue', 'angry', 'angry')
    # round 6b: Chhupa steals Team Lion's flag... Kiki chases him... both slide into the mud
    s.music(t + 66.6, 'silly')
    M.walk(t + 66.6, t + 67.4, (2.0, 9.4))
    M.leap(t + 67.4, t + 68.4, (-2.0, 9.6), height=1.4)
    M.run(t + 68.4, t + 69.6, (-4.0, 10.0))
    s.sfx(t + 67.4, 'whoosh_up', 0.7)
    S(s, t + 66.6, ['chhupa'], 'full', 0.6)
    M.hold(t + 70.0, t + 76.4, 'card', 'R')
    M.gesture(t + 70.0, t + 76.4, 'hold_up', hand='R')
    F(M, t + 70.0, 'tongue', 'happy', 'sly')
    s.sfx(t + 70.0, 'giggle', 0.8)
    S(s, t + 70.0, ['chhupa'], 'medium')
    F(K, t + 70.6, 'wow', 'angry', 'angry', 'anger', 1.0)
    K.run(t + 71.0, t + 73.0, (-6.2, 8.4), (-5.2, 7.0))
    M.run(t + 71.0, t + 73.0, (-6.0, 8.8), (-4.6, 6.5))
    S(s, t + 71.0, ['redpanda', 'chhupa'], 'full', 0.4)
    for a in (M, K):
        a.fall(t + 73.2, 2.0)
        F(a, t + 73.2, 'wow', 'wide', 'up')
    s.sfx(t + 73.2, 'squelch', 1.2)
    s.sfx(t + 73.4, 'splat', 1.0)
    s.prop('dust', t + 73.2, t + 73.9, -4.9, 6.6, 0.2, scale=2.4)
    splat(s, M, t + 73.3, 4, 0.4, scale=2.2)
    splat(s, K, t + 73.3, 4, 0.45, scale=2.2)
    s.shot_rect(t + 73.0, -7.0, -2.0, 6.6, -0.3, 2.4)
    M.laugh(t + 75.4, t + 76.8)
    K.laugh(t + 75.4, t + 76.8)
    s.sfx(t + 75.4, 'laugh', 0.8)
    F(M, t + 77.0, 'frown', 'angry', 'angry')
    F(K, t + 77.0, 'frown', 'angry', 'angry')
    M.leap(t + 78.0, t + 79.4, (2.8, 9.1), height=1.6)
    K.walk(t + 78.0, t + 79.4, (-6.2, 8.6), (-2.8, 9.1))
    S(s, t + 77.0, ['redpanda', 'chhupa'], 'medium')
    # round 6c: Gappu vs Pando - BELLY BUMP in the middle of the stream
    s.music(t + 80.4, 'snowfight')
    for a in (G, P):
        a.ok_water = getattr(a, 'ok_water', []) + [(t + 80.6, t + 94.2)]
    G.walk(t + 80.4, t + 83.0, (-0.6, 11.6))
    P.walk(t + 80.4, t + 83.0, (0.6, 11.6))
    G.mode(t + 81.8, t + 93.0, 'swim')
    P.mode(t + 81.8, t + 93.0, 'swim')
    s.prop('splash', t + 81.8, t + 82.4, 0.0, 11.5, 0.5, scale=3.0)
    s.sfx(t + 81.8, 'splash', 0.9)
    s.shot_rect(t + 80.4, -4.0, 4.0, 11.6, -0.3, 3.6)
    for a in (G, P):
        F(a, t + 83.2, 'frown', 'angry', 'angry')
        a.squash(t + 83.4, 1.15, 0.8)
    S(s, t + 83.2, ['gappu', 'panda'], 'medium')
    s.sfx(t + 84.4, 'boing', 1.2)
    G.squash(t + 84.4, 0.85, 0.3)
    P.squash(t + 84.4, 0.85, 0.3)
    P.slide(t + 84.5, t + 85.4, (1.2, 12.2))
    P.spin(t + 84.5, t + 85.4, 1)
    s.prop('splash', t + 85.4, t + 86.2, 1.2, 12.1, 0.6, scale=4.0)
    s.sfx(t + 85.4, 'splash', 1.2)
    F(P, t + 85.6, 'flat', 'dizzy', 'up')
    G.laugh(t + 86.0, t + 87.6)
    s.sfx(t + 86.2, 'laugh', 0.8)
    S(s, t + 86.0, ['gappu'], 'close')
    # Pando spits a mouthful of stream water right back
    P.squash(t + 88.0, 1.1, 0.4)
    for k in range(6):
        s.drop('water_jet', t + 88.4 + k * 0.05, t + 89.0 + k * 0.05, (1.2, 12.1, 1.2), target(G, t + 89.0, 0.8), arc=0.3, scale=2.2, var=k)
    s.sfx(t + 88.4, 'squirt', 0.9)
    F(G, t + 89.1, 'wow', 'closed', 'up')
    S(s, t + 88.0, ['panda', 'gappu'], 'medium')
    G.walk(t + 90.0, t + 93.4, (-7.0, 9.6))
    P.walk(t + 90.0, t + 93.4, (7.0, 9.6))
    s.shot_rect(t + 90.4, -9.0, 9.0, 10.6, -0.3, 6.0)
    t = t + 28.4
    # Owl begs them to stop (nobody listens)
    O.gesture(t + 66.6, t + 69.0, 'stop', hand='L')
    O.jump(t + 67.0, 0.4, 0.4)
    F(O, t + 66.6, 'cry', 'cry', 'sad')
    S(s, t + 66.6, ['owl'], 'medium')
    # round 7: Kaalu and Sheru squirt duel at the stream - both empty! squeak squeak
    for a, x in ((L, -2.0), (C, 2.0)):
        a.walk(t + 69.6, t + 71.0, (x, 9.0))
    for k in range(3):
        squirt(s, L, t + 71.4 + k * 0.6, target(C, t + 71.9 + k * 0.6), 1, n=4, snd=(k == 0))
        squirt(s, C, t + 71.7 + k * 0.6, target(L, t + 72.2 + k * 0.6), -1, n=4, snd=False)
    S(s, t + 71.0, ['lion', 'crocodile'], 'medium')
    for tk in (73.8, 74.4, 75.0):
        s.sfx(t + tk, 'squeak', 0.7)
    F(L, t + 73.8, 'o', 'open', 'up', '?', 1.0)
    F(C, t + 73.8, 'o', 'open', 'up', '?', 1.0)
    L.look_at(t + 73.8, t + 76.0, (-1.4, 9.0, 1.0))
    S(s, t + 74.0, ['lion'], 'close')
    S(s, t + 75.4, ['crocodile'], 'close')
    # they call in the SUPER ATTACKS
    L.gesture(t + 76.8, t + 78.0, 'point', at='gappu', hand='L')
    C.gesture(t + 76.8, t + 78.0, 'point', at='panda', hand='R')
    for a, x in ((L, -4.0), (C, 4.0)):
        a.walk(t + 78.2, t + 79.4, (x, 9.0))
    s.shot_rect(t + 76.8, -8.0, 8.0, 9.6, -0.3, 4.4)
    # Gappu drinks the WHOLE barrel - huge
    G.walk(t + 79.0, t + 81.4, (-8.6, 10.2))
    G.squash(t + 81.6, 1.3, 4.0)
    for k in range(6):
        s.sfx(t + 81.6 + k * 0.5, 'gulp', 0.7)
    F(G, t + 81.6, 'o', 'closed', 'up')
    S(s, t + 81.6, ['gappu'], 'medium')
    # Pando loads a WATERMELON into the catapult
    P.hold(t + 81.6, t + 84.6, 'watermelon', 'R')
    P.gesture(t + 81.6, t + 84.6, 'hold_up', hand='R')
    P.walk(t + 82.0, t + 83.2, (8.0, 10.2))
    s.prop('watermelon', t + 84.6, t + 106.0, 9.9, 10.55, 1.5, scale=2.2)
    s.sfx(t + 84.6, 'thump', 0.7)
    S(s, t + 82.0, ['panda'], 'medium')
    # aim... the music builds... 3... 2... 1...
    s.music(t + 86.0, 'tension')
    s.sfx(t + 86.0, 'drumroll', 1.0)
    for k, nm in enumerate(('gappu', 'panda', 'lion', 'crocodile')):
        S(s, t + 86.0 + k * 1.0, [nm], 'close')
    for a in (G, P, L, C):
        F(a, t + 86.0, 'frown', 'angry', 'angry')
    s.shot_rect(t + 90.0, -10.0, 10.0, 10.4, -0.3, 6.0)
    G.face(t + 90.0, 0.7)
    # FIRE! The jet goes too high... the watermelon goes too high... both straight into the OLD TREE
    G.squash(t + 91.0, 0.85, 0.6)
    for k in range(16):
        s.drop('water_jet', t + 91.0 + k * 0.06, t + 92.4 + k * 0.06, (-8.2, 10.1, 2.2), (-0.6, 22.6, 5.0), arc=2.4, scale=3.0, var=k)
    s.sfx(t + 91.0, 'trumpet', 1.3)
    s.sfx(t + 91.1, 'squirt', 1.2)
    s._cat_fire.append(t + 91.0)
    s.sfx(t + 91.0, 'boing', 1.2)
    s.drop('watermelon', t + 91.0, t + 92.6, (9.0, 10.6, 2.6), (0.6, 22.6, 5.2), arc=3.0, scale=2.2)
    s.shot_rect(t + 91.0, -10.0, 10.0, 16.0, -0.3, 11.0)
    for a in (L, G, K, C, P, M):
        a.look_at(t + 91.2, t + 99.0, (0.0, 23.0, 5.0))
    s.sfx(t + 92.6, 'splat', 1.3)
    s.sfx(t + 92.6, 'splash', 1.3)
    s.prop('splash', t + 92.5, t + 93.3, 0.0, 22.6, 5.2, scale=7.0)
    s.prop('splash', t + 92.6, t + 93.4, 0.6, 22.5, 5.0, scale=6.0, var=2)
    s.shake(t + 92.6, 7, 0.4)
    s.shot_rect(t + 92.6, -6.0, 6.0, 23.0, 0.0, 11.0)
    for a in (L, G, K, C, P, M):
        F(a, t + 93.0, 'wow', 'wide', 'up', '!', 1.4)
    s.sfx(t + 94.4, 'crack', 1.3)
    s.music(t + 94.4, 'none')
    s.shake(t + 94.4, 4, 0.6)
    s.shot_rect(t + 96.0, -9.0, 9.0, 10.4, -0.3, 6.0)
    O.look_at(t + 94.4, t + 99.0, (0.0, 23.0, 6.0))
    F(O, t + 95.0, 'wow', 'wide', 'up', 'sweat', 1.6)
    S(s, t + 97.6, ['owl'], 'medium')
    s.sfx(t + 98.0, 'crack', 1.4)
    s.shake(t + 98.0, 6, 0.8)
    s.shot_rect(t + 99.6, -4.0, 8.0, 23.0, 0.0, 11.0)
    # Owl flies up to save his little house...
    O.rise(t + 101.0, t + 103.0, 0.0, 4.4)
    O.slide(t + 101.0, t + 103.0, (1.6, 22.4))
    O.gesture(t + 101.0, t + 104.0, 'flap')
    s.sfx(t + 101.0, 'flutter', 1.0)
    S(s, t + 102.0, ['owl'], 'close')
    s.shot_rect(t + 104.4, -4.0, 8.0, 23.0, 0.0, 11.0)
    return hop_off_pos


# ============================================================================= E: the tree falls (sunset)
def part_e(s, L, G, K, C, P, M, O):
    t = TE
    s.music(t, 'tension', 0.9)
    O.teleport(t, 1.8, 22.4)
    O.rise(t, t + 0.01, 4.4, 4.4)
    O.gesture(t, t + 2.0, 'reach', at=(2.2, 23.0, 4.4))
    s.shot_rect(t, -4.0, 8.0, 23.0, 0.0, 11.0)
    s.sfx(t + 0.6, 'crack', 1.5)
    s.sfx(t + 1.4, 'creak', 1.2)
    # CRAAACK... it falls
    s.sfx(t + 2.2, 'crash', 1.5)
    s.sfx(t + 4.0, 'thump', 1.4)
    s.shake(t + 4.2, 12, 0.8)
    O.rise(t + 2.2, t + 4.2, 4.4, 0.0)
    O.slide(t + 2.2, t + 4.2, (3.4, 21.8))
    O.spin(t + 2.2, t + 4.2, 2)
    s.prop('dust', t + 4.2, t + 5.4, 3.6, 22.8, 0.6, scale=6.0)
    s.prop('dust', t + 4.4, t + 5.6, 5.4, 22.8, 0.8, scale=6.0, var=1)
    O.fall(t + 4.4, 3.0)
    for k in range(4):
        s.drop('book', t + 4.4, t + 5.2, (3.4, 21.8, 1.0), (2.2 + k * 0.9, 21.4 + 0.1 * k, 0.0), arc=0.8, scale=1.4, stay=TF - t - 6.0)
    s.shot_rect(t + 4.4, -4.0, 9.0, 22.0, -0.3, 5.0)
    # silence... everybody stares
    s.music(t + 6.0, 'sad', 0.9)
    for k, (a, nm) in enumerate(((L, 'lion'), (C, 'crocodile'), (G, 'gappu'), (P, 'panda'), (K, 'redpanda'), (M, 'chhupa'))):
        F(a, t + 6.0, 'o', 'wide', 'sad')
        S(s, t + 6.0 + k * 1.2, [nm], 'close')
    # Owl is hurt (bandage on his wing), his house is broken
    s.on_actor('bandage', t + 13.4, TF + 60.0, O, dh=0.45, dx=0.22, scale=1.6)
    O.sit(t + 7.6, t + 40.0)
    O.cry(t + 13.4, t + 18.0)
    s.sfx(t + 13.6, 'aww', 0.9)
    S(s, t + 13.4, ['owl'], 'close')
    # they drop their water guns...
    for a in (L, C, K):
        x, D, h = a.world_pos(t + 18.4)
        s.drop('water_gun', t + 18.4, t + 18.9, (x + 0.4, D - 0.05, 0.9), (x + 0.5, D - 0.1, 0.0), scale=1.4, stay=TF - t - 20.0)
    s.sfx(t + 18.9, 'thump', 0.6)
    s.shot_rect(t + 18.2, -6.0, 6.0, 9.4, -0.3, 3.0)
    # ...and run to Owl (wading through the stream)
    for a, to in ((L, (-2.4, 20.4)), (G, (-4.6, 20.0)), (K, (2.0, 20.4)), (C, (4.6, 20.4)), (P, (6.6, 20.0)), (M, (5.6, 19.2))):
        x, D, h = a.world_pos(t + 20.0)
        a.ok_water = getattr(a, 'ok_water', []) + [(t + 20.0, t + 26.0)]
        a.run(t + 20.0, t + 25.0, (x * 0.5, 15.0), to)
    s.shot_rect(t + 20.0, -9.0, 9.0, 15.0, -0.3, 6.0, move=3.0)
    s.prop('splash', t + 22.0, t + 22.6, -0.4, 15.0, 0.6, scale=2.6)
    s.prop('splash', t + 22.2, t + 22.8, 0.6, 15.0, 0.6, scale=2.6, var=1)
    s.sfx(t + 22.0, 'splash', 0.8)
    s.shot_rect(t + 25.4, -4.0, 7.0, 21.0, -0.3, 4.4)
    for a in (L, G, K, C, P, M):
        a.look_at(t + 25.4, t + 32.0, 'owl')
        F(a, t + 25.6, 'frown', 'cry', 'sad', 'sweat', 1.6)
    K.walk(t + 26.0, t + 27.0, (2.6, 21.2))
    K.gesture(t + 27.2, t + 29.4, 'hug')
    S(s, t + 27.0, ['redpanda', 'owl'], 'medium')
    # the generals look at each other... ashamed... caps off... handshake... HUG
    s.music(t + 31.0, 'sleepy', 0.8)
    L.walk(t + 30.6, t + 32.0, (-2.0, 22.0), (-0.7, 22.0))
    C.walk(t + 30.6, t + 32.0, (2.0, 22.0), (0.7, 22.0))
    L.face(t + 31.8, 0.6)
    C.face(t + 31.8, -0.6)
    S(s, t + 31.8, ['lion', 'crocodile'], 'medium')
    F(L, t + 32.4, 'frown', 'open', 'sad')
    F(C, t + 32.4, 'frown', 'open', 'sad')
    L.gesture(t + 34.0, t + 35.4, 'reach', at=(-0.7, 21.95, 2.1), hand='R')
    C.gesture(t + 34.0, t + 35.4, 'reach', at=(0.7, 21.95, 1.9), hand='L')
    s.sfx(t + 34.6, 'pop', 0.5)
    S(s, t + 34.0, ['lion', 'crocodile'], 'close')
    L.gesture(t + 36.0, t + 37.6, 'offer', hand='R')
    C.gesture(t + 36.0, t + 37.6, 'offer', hand='L')
    L.gesture(t + 38.0, t + 41.0, 'hug')
    C.gesture(t + 38.0, t + 41.0, 'hug')
    F(L, t + 38.0, 'smile', 'closed', 'up', 'heart', 1.6)
    F(C, t + 38.0, 'smile', 'closed', 'up', 'heart', 1.6)
    s.sfx(t + 38.2, 'aww', 0.8)
    s.music(t + 38.4, 'happy', 0.8)
    for a in (G, K, P, M):
        a.gesture(t + 39.0, t + 41.0, 'clap')
        F(a, t + 39.0, 'smile', 'happy', 'up')
    s.shot_rect(t + 39.0, -4.0, 7.0, 21.0, -0.3, 4.4)
    # everybody helps: a new birdhouse (Kiki + Chhupa), a sapling (Pando + Kaalu), Gappu carries planks, Sheru paints
    s.music(t + 42.0, 'happy')
    G.hold(t + 42.0, t + 47.0, 'plank_item', 'R')
    G.gesture(t + 42.0, t + 47.0, 'carry')
    G.walk(t + 42.0, t + 45.0, (-2.0, 19.6))
    S(s, t + 42.0, ['gappu'], 'full', 0.6)
    for tk in (46.0, 46.5, 47.0, 47.5):
        s.sfx(t + tk, 'knock', 0.7)
    K.gesture(t + 45.6, t + 48.6, 'drum')
    M.gesture(t + 45.6, t + 48.6, 'drum')
    s.prop('dust', t + 46.0, t + 46.6, 2.6, 20.4, 0.5, scale=2.4)
    s.prop('dust', t + 47.0, t + 47.6, 3.0, 20.4, 0.7, scale=2.4, var=1)
    S(s, t + 45.6, ['redpanda', 'chhupa'], 'medium')
    s.prop('birdhouse', t + 48.6, TF + 200.0, 2.8, 20.6, 0.0, scale=2.4)
    s.sfx(t + 48.6, 'tada', 0.8)
    P.gesture(t + 49.4, t + 51.0, 'reach', at=(4.6, 20.4, 0.0), hand='R')
    C.gesture(t + 49.4, t + 51.0, 'reach', at=(4.6, 20.4, 0.0), hand='R')
    C.walk(t + 48.4, t + 49.4, (3.6, 20.2))
    s.prop('sapling', t + 50.6, TF + 200.0, 4.6, 20.6, 0.0, scale=2.4)
    s.sfx(t + 50.8, 'sparkle', 0.8)
    S(s, t + 49.4, ['panda', 'crocodile'], 'medium')
    O.gesture(t + 52.4, t + 54.0, 'thumbs_up', hand='R')
    F(O, t + 52.4, 'grin', 'happy', 'up', 'heart', 1.4)
    S(s, t + 52.4, ['owl'], 'close')
    # Kiki has a surprise - she runs off downstream... and comes back with the GOLDEN MANGO!
    K.run(t + 55.0, t + 58.0, (6.0, 8.0))
    S(s, t + 55.0, ['redpanda'], 'full', 0.6)
    K.hold(t + 60.4, t + 66.4, 'golden_mango', 'R')
    K.gesture(t + 61.0, t + 66.4, 'hold_up', hand='R')
    K.run(t + 60.4, t + 63.6, (2.2, 19.6))
    s.sfx(t + 63.8, 'sparkle', 1.0)
    for a in (L, G, C, P, M, O):
        a.look_at(t + 63.8, t + 66.0, 'redpanda')
        F(a, t + 64.0, 'wow', 'heart', 'up', '!', 1.0)
    S(s, t + 63.6, ['redpanda'], 'medium')
    s.shot_rect(t + 65.0, -4.0, 7.0, 20.6, -0.3, 4.4)
    # share it: 8 slices, one for everyone
    s.prop('golden_mango', t + 66.4, t + 70.0, 2.4, 19.4, 0.0, scale=2.2)
    L.gesture(t + 66.6, t + 68.6, 'drum')
    s.sfx(t + 67.0, 'crunch', 0.7)
    s.sfx(t + 67.6, 'crunch', 0.7)
    s.shot_rect(t + 66.4, 0.6, 4.2, 19.4, -0.3, 2.4)
    for a in (L, G, K, C, P, M, O):
        a.hold(t + 70.0, t + 80.0, 'mango_slice', 'R')
    s.sfx(t + 70.0, 'tada', 0.8)
    for a in (L, G, K, C, P, M):
        a.gesture(t + 70.4, t + 72.4, 'eat', hand='R')
        F(a, t + 70.4, 'chew', 'happy', 'up')
    s.shot_rect(t + 70.0, -4.0, 7.0, 20.6, -0.3, 4.4)
    # Pando already finished... he looks at the others' slices...
    F(P, t + 73.0, 'innocent', 'open', 'up', '?', 1.2)
    S(s, t + 73.0, ['panda'], 'close')
    G.gesture(t + 75.0, t + 76.4, 'offer', hand='R')
    C.gesture(t + 75.0, t + 76.4, 'offer', hand='R')
    s.sfx(t + 75.4, 'laugh', 1.0)
    for a in (L, G, K, C, M, O):
        a.laugh(t + 75.4, t + 78.0)
    F(P, t + 76.4, 'grin', 'heart', 'up', 'heart', 1.4)
    s.shot_rect(t + 75.0, -4.0, 7.0, 20.6, -0.3, 4.4)
    s.caption(t + 82.0, t + 86.0, 'That night...')
    s.shot_rect(t + 80.0, -6.0, 8.0, 21.0, 0.0, 10.0, move=4.0)
    dip(s, TF)


# ============================================================================= F: night - the peace bridge party
def part_f(s, L, G, K, C, P, M, O):
    t = TF
    for a, (x, D) in ((L, (-3.0, 9.4)), (G, (-6.2, 10.0)), (K, (-1.8, 8.8)), (C, (3.0, 9.4)), (P, (6.2, 10.0)), (M, (1.8, 8.8)), (O, (-4.6, 8.4))):
        a.teleport(t, x, D)
    s.music(t, 'sleepy', 0.7)
    s.shot_rect(t, -10.0, 10.0, 11.0, -0.3, 7.0)
    # they build the bridge across the stream together
    G.hold(t + 1.0, t + 4.0, 'plank_item', 'R')
    G.gesture(t + 1.0, t + 4.0, 'carry')
    G.walk(t + 1.0, t + 3.6, (-2.4, 9.8))
    P.hold(t + 1.0, t + 4.0, 'plank_item', 'L')
    P.gesture(t + 1.0, t + 4.0, 'carry')
    P.walk(t + 1.0, t + 3.6, (2.4, 9.8))
    for tk in (4.0, 4.5, 5.0, 5.5):
        s.sfx(t + tk, 'knock', 0.7)
    s.prop('dust', t + 4.0, t + 4.6, 0.0, 9.4, 0.3, scale=2.6)
    s.shot_rect(t + 3.6, -5.0, 5.0, 9.6, -0.3, 4.0)
    s.sfx(t + 6.2, 'tada', 0.9)
    s.music(t + 6.2, 'happy')
    # Sheru and Kaalu meet in the middle of the bridge - both flags tied together
    L.walk(t + 7.0, t + 8.6, (-0.6, 9.4))
    C.walk(t + 7.0, t + 8.6, (0.6, 9.4))
    L.gesture(t + 8.8, t + 11.0, 'hug')
    C.gesture(t + 8.8, t + 11.0, 'hug')
    s.sfx(t + 9.0, 'cheer', 0.9)
    S(s, t + 8.8, ['lion', 'crocodile'], 'medium')
    for a in (G, K, P, M, O):
        a.gesture(t + 9.0, t + 11.0, 'cheer')
    s.shot_rect(t + 11.0, -6.0, 6.0, 12.4, -0.3, 6.0)
    # dance party on both banks and the bridge
    s.music(t + 13.6, 'dance')
    line = ((L, (-0.8, 9.4)), (C, (0.8, 9.4)), (G, (-4.4, 10.0)), (P, (4.4, 10.0)), (K, (-2.6, 8.8)), (M, (2.6, 8.8)), (O, (-6.4, 8.8)))
    for a, (x, D) in line:
        a.walk(t + 12.0, t + 13.4, (x, D))
    for a, st in ((L, 'bounce'), (C, 'twist'), (G, 'robot'), (P, 'bounce'), (K, 'hop'), (M, 'twist'), (O, 'arms')):
        a.dance(t + 13.6, t + 54.0, st)
    shots = [(13.6, 'rect'), (16.2, ['lion', 'crocodile'], 'medium'), (18.8, ['gappu', 'redpanda'], 'medium'), (21.4, ['panda', 'chhupa'], 'medium'),
             (24.0, ['gappu', 'lion', 'crocodile', 'panda'], 'full'), (26.6, ['owl'], 'medium'), (29.2, ['crocodile'], 'close'), (31.8, ['lion'], 'close'), (34.4, 'rect'),
             (37.0, ['panda'], 'close'), (39.6, ['gappu', 'lion', 'crocodile', 'panda'], 'full'), (42.2, ['chhupa', 'redpanda'], 'medium'), (44.8, ['gappu'], 'close'),
             (47.4, 'rect'), (50.0, ['lion', 'crocodile'], 'medium')]
    for sh in shots:
        if sh[1] == 'rect':
            s.shot_rect(t + sh[0], -7.4, 5.8, 10.0, -0.4, 4.6, move=0.8)
        else:
            S(s, t + sh[0], sh[1], sh[2], 0.6)
    # SUBSCRIBE pop-up while everybody dances
    s.subscribe(t + 24.4, 'lion')
    tE = t + 52.4
    s.music(tE, 'happy', 0.8)
    for a in (L, C, G, P, K, M, O):
        a.gesture(tE + 1.6, tE + 10.0, 'wave_both')
        F(a, tE + 1.6, 'grin', 'happy', 'up')
    s.shot_rect(tE, -9.0, 9.0, 10.4, -0.4, 7.0, move=0.8)
    s.end_card(tE + 0.8, tE + 6.4, 'The End', 'In a fight nobody wins - when we share, everybody wins!')
    s.subscribe_full(tE + 6.4, 'lion')
    return tE + 9.4


# ============================================================================= build
def build():
    s = Story('The Great Mango War', duration=TF + 100.0, seed=113, bpm=124)
    s.lighting = True
    s._cat_fire = []
    battlefield(s, TA, golden=None)
    battlefield(s, TB, forts=False, golden=(TB, TB + 19.4), seed=902)
    lion_camp(s, TC1)
    croc_camp(s, TC2)
    battlefield(s, TD, seed=905)
    battlefield(s, TE, sky='sunset', fall=TE + 2.2, seed=906)
    battlefield(s, TF, sky='night', forts=False, night=True, bridge=TF + 4.0, fall=0.0, seed=907)
    # the catapult in the hook fires too
    s._cat_fire.extend([TA + 6.4, TA + 16.8, TA + 30.2])

    L = s.add('lion', x=LPOS['lion'][0], D=LPOS['lion'][1])
    G = s.add('gappu', x=LPOS['gappu'][0], D=LPOS['gappu'][1])
    K = s.add('redpanda', x=LPOS['redpanda'][0], D=LPOS['redpanda'][1])
    C = s.add('crocodile', x=CPOS['crocodile'][0], D=CPOS['crocodile'][1])
    P = s.add('panda', x=CPOS['panda'][0], D=CPOS['panda'][1])
    M = s.add('chhupa', x=CPOS['chhupa'][0], D=CPOS['chhupa'][1])
    O = s.add('owl', x=-1.4, D=21.8)
    O.hide(0.0, TB)
    O.hide(TC1, TD)
    for a in (C, P, M):
        a.hide(TC1, TC2)
    for a in (L, G, K):
        a.hide(TC2, TD)
    # hook-only gear
    L.hold(TA, TA + 34.0, 'water_gun', 'R')
    C.hold(TA, TA + 34.0, 'water_gun', 'L')
    M.hold(TA, TA + 19.4, 'water_balloon', 'R')
    s.on_actor('general_cap', TA, TB, L, dh=1.6, scale=1.7, var=0)
    s.on_actor('general_cap', TA, TB, C, dh=1.5, scale=1.7, var=1)
    L.sp['acc_off'] = [(TA, TB)]

    part_a(s, L, G, K, C, P, M, O)
    part_b(s, L, G, K, C, P, M, O)
    L.sp['acc_off'] = [(TA, TB), (TB + 59.6, TF)]
    part_c1(s, L, G, K)
    part_c2(s, C, P, M)
    part_d(s, L, G, K, C, P, M, O)
    part_e(s, L, G, K, C, P, M, O)
    end = part_f(s, L, G, K, C, P, M, O)
    s.subscribe(TD + 50.8, 'lion')
    s.duration = end
    s.thumbnail(TA + 4.0, 'JUNGLE WAR?!', 'The Great Mango War', rect=(-8.6, 7.8, 9.6, -0.3, 4.4),
                faces={'lion': dict(mouth='laugh', eyes='angry', brows='angry'),
                       'crocodile': dict(mouth='wow', eyes='wide', brows='up')})
    return s
