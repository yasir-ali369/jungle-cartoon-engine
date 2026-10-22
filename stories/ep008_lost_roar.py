"""EP008 — The Lion Who Lost His Roar  (~8:32)   SAVANNA

Festival morning on the savanna: proud Lion roars into his mirror... and only a tiny "chee-chee" squeak comes out.
Meeko Meerkat (his biggest fan) laughs so hard he falls over every time (running gag). Giraffe looks into Lion's
mouth - a butterfly flies out. Tonight is the ROAR CONTEST! Giraffe's cures: honey from the bee cliff in the
sunflower field (her long neck reaches the hive, bees chase Lion, he hides with his mane among the sunflowers, a
bee on his nose -> sneeze), shouting practice on the windmill hills (gust: Lion's mane becomes an afro, his crown lands
on Giraffe's head, Meeko clings to her leg), Doctor Owl's baobab clinic (magnifier, knee reflex kick, super-hot pepper
tea -> steam out of his ears), Lion runs and jumps into the river to cool his mouth, the current takes him, Giraffe
pulls him out with her long neck from the stone bridge. Wet and sad, Lion takes off his crown. At sunset Giraffe and
Meeko do a silly dance to cheer him up - Lion laughs and a tiny real roar slips out! At the night festival a gust tears
the lantern balloon loose with Meeko hanging on its rope; Lion climbs on Giraffe's back, grabs the rope and pulls with
all his strength: ROOOAAAR! His roar is back (party hats fly). Biggest laugh: Giraffe cheers... "chee-chee"!
Running gags: Lion's squeak, Meeko laughs and falls over, Giraffe's neck is a ladder / crane / periscope.
"""
import math
from engine import *
from engine.canvas import lerp

ANY = (-1e9, 1e9)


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


def splashes(s, a, t0, t1, every=0.5, scale=1.4):
    t, k = t0, 0
    while t < t1:
        s.on_actor('splash', t, t + 0.35, a, dh=0.15, scale=scale + 0.2 * (k % 2), var=k)
        s.sfx(t, 'splash', 0.3)
        t += every
        k += 1


def drips(s, a, t0, t1, dh=1.4, every=0.7):
    t, k = t0, 0
    while t < t1:
        s.on_actor('splash', t, t + 0.3, a, dh=dh, scale=0.8, var=k)
        t += every
        k += 1


def flutter(s, kind, t0, t1, frm, to, scale=1.6, seg=0.12, wob=0.15):
    """item moves smoothly from frm to to (x, D, h) and animates its var (wings / swarm)"""
    n = max(1, int((t1 - t0) / seg))
    for k in range(n):
        u0, u1 = k / n, (k + 1) / n
        p0 = tuple(lerp(a, b, u0) for a, b in zip(frm, to))
        p1 = tuple(lerp(a, b, u1) for a, b in zip(frm, to))
        p0 = (p0[0], p0[1], p0[2] + wob * math.sin(k * 1.3))
        p1 = (p1[0], p1[1], p1[2] + wob * math.sin((k + 1) * 1.3))
        s.drop(kind, t0 + (t1 - t0) * u0, t0 + (t1 - t0) * u1, p0, p1, arc=1e-9, scale=scale, var=k)


def follow_anim(s, kind, t0, t1, a, dh, dx=0.0, scale=1.6, seg=0.12, base=0):
    t, k = t0, 0
    while t < t1:
        s.on_actor(kind, t, min(t1, t + seg), a, dh=dh, dx=dx, scale=scale, var=base + k)
        t += seg
        k += 1


def squeak(s, a, t, big=True):
    """Lion tries to ROAR... only a tiny squeak"""
    a.squash(t - 1.0, 1.12, 0.9)
    F(a, t - 1.0, 'o', 'closed', 'angry')
    a.gesture(t - 1.0, t + 1.0, 'arms_up')
    F(a, t, 'wow', 'wide', 'angry')
    s.sfx(t, 'squeak', 1.1)
    if big:
        a.sp.setdefault('mane_puff', []).append((t - 0.1, t + 0.7))
    F(a, t + 0.6, 'o', 'wide', 'up', '!', 1.0)


def meeko_laughs(s, m, t, fall=True):
    m.laugh(t, t + 1.6)
    F(m, t, 'laugh', 'happy', 'up')
    s.sfx(t, 'giggle', 1.0)
    if fall:
        m.fall(t + 1.6, 1.6)
        s.sfx(t + 1.7, 'thump', 0.5)


def neck(g, t0, t1, ext=0.0, dx=0.0, sway=0.0):
    g.sp.setdefault('neckfx', []).append((t0, t1, ext, dx, sway))


def dip(s, t):
    s.fade(t - 0.4, 0.8, 'dip')


def hide_all(actors, t0, t1):
    for a in actors:
        a.hide(t0, t1)


TA = 0.0
TB = 72.0
TC = 150.0
TO = 212.0
TDD = TO + 52.0
TE = 334.0
TF = 390.0
TEND = 512.0


# ============================================================================= locations
def savanna(s, t0):
    loc = s.location(t0, name='savanna sunrise', sky='sunset', ground='savanna', seed=401, mountains='rocky', far_trees=False)
    loc.add('pride_rock', x=-6.4, D=12.6)
    loc.add('acacia', x=6.4, D=13.4, scale=1.2)
    loc.add('acacia', x=-12.0, D=16.0, scale=1.0)
    loc.add('acacia', x=14.0, D=18.0, scale=0.9)
    loc.add('poster', x=3.4, D=10.0, text='ROAR CONTEST')
    for (x, D, sc) in ((1.6, 8.2, 1.0), (-4.0, 9.8, 0.9), (8.6, 9.4, 1.0), (-8.6, 8.8, 1.1), (4.6, 12.6, 0.8), (-1.6, 12.8, 0.8)):
        loc.add('tall_grass', x=x, D=D, scale=sc)
    loc.add('rock', x=9.8, D=11.2, scale=0.7, moss=False)
    return loc


def sunflower_field(s, t0):
    loc = s.location(t0, name='sunflower field', sky='day', seed=402, mountains='green', far_trees=False)
    loc.add('sunflowers', x0=-16, x1=4.4, D=12.2, shake=[])
    loc.add('sunflowers', x0=-9.6, x1=-3.4, D=8.0, scale=0.72, shake=[(TB + 33.0, TB + 46.0, -7.6, -5.2)])
    loc.add('hive_cliff', x=6.6, D=12.9, h=5.4, hh=3.7, gone=TB + 25.0)
    loc.add('windmill', x=-9.0, D=22.0, scale=0.9)
    loc.add('acacia', x=13.0, D=15.0)
    loc.add('tall_grass', x=2.4, D=9.4)
    loc.add('tall_grass', x=10.6, D=9.0)
    loc.scatter_grass(40, avoid=[(0, 10.0, 99)])
    loc.grass = [g for g in loc.grass if g[1] < 7.6]
    return loc


def windmill_hills(s, t0):
    loc = s.location(t0, name='windmill hills', sky='day', seed=403, mountains='green', far_trees=False)
    gust = [(TC + 19.8, TC + 31.6)]
    loc.add('windmill', x=-3.4, D=14.0, scale=1.15, fast=gust)
    loc.add('windmill', x=7.6, D=19.0, scale=0.9, fast=gust)
    loc.add('windmill', x=-12.0, D=21.0, scale=0.8, fast=gust)
    loc.add('rock', x=2.8, D=10.5, scale=2.0, moss=True)
    loc.add('tree', x=10.4, D=12.0, scale=0.9)
    for (x, D) in ((-6.0, 9.2), (5.6, 9.0), (-1.0, 12.2), (8.4, 11.8), (-9.0, 11.4)):
        loc.add('tall_grass', x=x, D=D, wind=gust)
    loc.add('flowers', x=0.4, D=8.6, n=10, w=1.2)
    loc.scatter_grass(50, avoid=[(2.8, 10.5, 1.4)])
    return loc


def owl_clinic(s, t0):
    loc = s.location(t0, name='baobab clinic', sky='day', ground='savanna', seed=404, mountains='rocky', far_trees=False)
    loc.add('baobab', x=-2.0, D=12.6, scale=1.1)
    loc.add('stump', x=0.6, D=9.6)
    loc.add('acacia', x=8.6, D=14.0)
    loc.add('acacia', x=-11.0, D=15.0, scale=1.1)
    loc.add('sign', x=6.6, D=7.8, text='DR. OWL')
    loc.add('tall_grass', x=-6.4, D=9.0)
    loc.add('tall_grass', x=6.4, D=11.0)
    loc.add('flowers', x=-4.4, D=10.6, n=8, w=0.9)
    return loc


def river(s, t0):
    loc = s.location(t0, name='stone bridge river', sky='day', ground='savanna', seed=405, mountains='rocky', far_trees=False)
    loc.add('river', D0=10.0, D1=12.4, flow=1.1)
    loc.add('stone_bridge', x=3.6, D0=10.0, D1=12.4)
    loc.add('acacia', x=-6.4, D=13.6, scale=1.1)
    loc.add('acacia', x=10.4, D=14.0)
    loc.add('rock', x=-8.4, D=13.2, scale=0.8, moss=False)
    loc.add('rock', x=7.6, D=13.0, scale=0.7, moss=False)
    for (x, D) in ((-8.6, 9.2), (0.6, 9.6), (9.0, 9.0), (-2.0, 13.2)):
        loc.add('tall_grass', x=x, D=D)
    return loc


def sunset_meadow(s, t0):
    loc = s.location(t0, name='sunset meadow', sky='sunset', ground='savanna', seed=406, mountains='rocky', far_trees=False)
    loc.add('log', x=0.0, D=9.6, length=2.4)
    loc.add('bush', x=4.8, D=10.6, h=1.3, wide=1.6, flowers=True)
    loc.add('acacia', x=-6.6, D=13.4, scale=1.2, night=True)
    loc.add('acacia', x=9.0, D=15.0, night=True)
    for (x, D) in ((-3.6, 8.8), (2.6, 12.4), (-9.0, 10.4), (7.6, 9.0)):
        loc.add('tall_grass', x=x, D=D)
    return loc


def festival(s, t0):
    loc = s.location(t0, name='roar festival night', sky='night', ground='savanna', seed=407, fireflies=False, far_trees=False)
    loc.add('stage', x=0.0, D=12.8)
    loc.add('lights', points=[(-7.0, 11.0), (-3.0, 13.6), (3.0, 13.6), (7.0, 11.0)], glow=0.3)
    loc.add('gate', x=-8.6, D=9.4, text='ROAR FESTIVAL')
    loc.add('drums', x=-4.4, D=11.4, play=[(t0, t0 + 26.0), (t0 + 100.0, t0 + 122.0)])
    loc.add('acacia', x=-11.6, D=15.0, night=True)
    loc.add('acacia', x=11.0, D=15.6, night=True)
    loc.add('balloons', x=3.4, D=12.4)
    loc.add('balloons', x=-3.0, D=12.6, n=4)
    return loc


# ============================================================================= A: savanna sunrise
def part_a(s, L, G, M, O, H, E, Z):
    t = TA
    s.music(t, 'silly')
    s.title_card(t + 0.4, t + 3.4, 'Jungle Tales', 'The Lion Who Lost His Roar')
    L.hold(t, t + 30.0, 'mirror', 'L')
    F(L, t, 'smirk', 'happy', 'up')
    L.look_at(t, t + 2.6, (-0.6, 8.0, 1.3))
    S(s, t, ['lion'], 'medium', dy=0.25)
    s.sfx(t + 0.3, 'whoosh_up', 0.7)
    squeak(s, L, t + 2.0)
    S(s, t + 2.0, ['lion'], 'close')
    L.look_at(t + 3.4, t + 6.0, (-0.6, 8.0, 1.3))
    F(L, t + 3.6, 'frown', 'open', 'angry')
    L.mode(t + 3.8, t + 4.6, 'tremble')
    S(s, t + 3.6, ['lion'], 'medium')
    squeak(s, L, t + 6.0)
    S(s, t + 5.6, ['lion'], 'close')
    # Meeko pops up and laughs
    M.walk(t + 6.6, t + 8.2, (1.8, 8.4))
    S(s, t + 7.2, ['meerkat'], 'medium')
    meeko_laughs(s, M, t + 8.4)
    S(s, t + 8.8, ['meerkat'], 'close')
    L.face(t + 9.6, 0.6)
    F(L, t + 9.6, 'frown', 'angry', 'angry', 'anger', 1.4)
    for k in range(3):
        s.sfx(t + 9.8 + k * 0.35, 'stamp', 0.8)
    S(s, t + 9.6, ['lion', 'meerkat'], 'medium')
    squeak(s, L, t + 12.2)
    S(s, t + 11.6, ['lion'], 'close')
    M.walk(t + 11.4, t + 11.8, (1.9, 8.4))
    meeko_laughs(s, M, t + 12.6)
    S(s, t + 13.0, ['meerkat', 'lion'], 'medium')
    L.face(t + 14.4, 0.0)
    L.gesture(t + 14.6, t + 16.0, 'facepalm', hand='R')
    F(L, t + 14.6, 'flat', 'closed', 'flat')
    S(s, t + 14.6, ['lion'], 'close')
    # Zebra passes by: Lion tries to scare him... squeak. Zebra yawns
    Z.walk(t + 15.0, t + 19.0, (2.6, 10.6))
    S(s, t + 16.4, ['zebra'], 'full', 0.4)
    L.face(t + 18.6, 0.6)
    L.look_at(t + 18.6, t + 22.0, 'zebra')
    squeak(s, L, t + 20.0)
    F(L, t + 19.0, 'smirk', 'angry', 'angry')
    S(s, t + 18.8, ['lion', 'zebra'], 'medium')
    Z.look_at(t + 20.4, t + 23.0, 'lion')
    F(Z, t + 20.6, 'o', 'sleepy', 'flat')
    s.sfx(t + 20.8, 'snore', 0.4)
    S(s, t + 21.2, ['zebra'], 'close')
    Z.walk(t + 22.4, t + 27.0, (12.0, 10.8))
    F(Z, t + 22.4, 'smile', 'happy', 'neutral', 'notes', 1.6)
    F(L, t + 22.6, 'frown', 'open', 'sad', 'sweat', 1.4)
    s.sfx(t + 22.8, 'fail', 0.7)
    S(s, t + 22.6, ['lion'], 'medium')
    # Giraffe arrives and looks into his mouth
    s.music(t + 24.4, 'happy')
    G.walk(t + 23.6, t + 28.0, (-3.0, 9.0))
    S(s, t + 24.4, ['giraffe_f'], 'full', 0.6)
    G.gesture(t + 28.2, t + 29.4, 'wave')
    F(G, t + 28.2, 'grin', 'happy', 'up')
    L.face(t + 28.4, -0.5)
    L.gesture(t + 29.6, t + 31.4, 'point', at=(-1.0, 8.2, 1.5), hand='L')
    F(L, t + 29.6, 'frown', 'open', 'sad', 'sweat', 1.6)
    S(s, t + 28.4, ['giraffe_f', 'lion'], 'full')
    S(s, t + 30.0, ['lion'], 'close')
    neck(G, t + 31.4, t + 36.8, ext=-1.3, dx=1.3)
    G.look_at(t + 31.6, t + 36.8, (-1.0, 8.2, 1.55))
    F(G, t + 32.2, 'o', 'open', 'up')
    L.face(t + 32.0, -0.3)
    F(L, t + 32.4, 'wow', 'closed', 'up')
    s.shot_rect(t + 31.6, -4.2, 1.6, 8.6, -0.3, 3.4)
    flutter(s, 'butterfly', t + 34.4, t + 37.6, (-0.95, 8.15, 1.55), (1.8, 7.8, 3.4), scale=2.2)
    s.sfx(t + 34.4, 'sparkle', 0.9)
    s.sfx(t + 34.6, 'ooh', 0.8)
    G.jump(t + 34.6, 0.25, 0.4)
    F(G, t + 34.6, 'wow', 'wide', 'up', '!', 1.0)
    F(L, t + 35.0, 'o', 'wide', 'up', '?', 1.4)
    s.shot_rect(t + 34.8, -2.6, 3.4, 8.2, -0.3, 3.8)
    meeko_laughs(s, M, t + 36.4)
    S(s, t + 36.8, ['meerkat'], 'close')
    G.walk(t + 37.0, t + 38.6, (-4.8, 9.8))
    # the butterfly lands on Lion's nose and stays with him (cute)
    flutter(s, 'butterfly', t + 37.6, t + 39.0, (1.8, 7.8, 3.4), (-0.9, 8.1, 1.7), scale=2.0)
    follow_anim(s, 'butterfly', t + 39.0, t + 44.0, L, dh=1.72, dx=0.08, scale=1.8)
    L.look_at(t + 39.0, t + 41.6, (-0.9, 8.0, 1.7))
    F(L, t + 39.0, 'o', 'dizzy', 'up')
    S(s, t + 39.0, ['lion'], 'close')
    # the poster: ROAR CONTEST tonight!
    G.gesture(t + 41.8, t + 43.4, 'point', at=(3.4, 10.0, 1.6), hand='R')
    F(G, t + 41.8, 'grin', 'wide', 'up')
    s.sfx(t + 42.0, 'ding', 0.9)
    S(s, t + 41.8, ['giraffe_f'], 'medium')
    for a in (L, M):
        a.look_at(t + 43.0, t + 47.0, (3.4, 10.0, 1.6))
    s.shot_rect(t + 43.0, 1.8, 5.0, 10.0, 0.6, 2.6)
    s.sfx(t + 43.2, 'drumroll', 0.6)
    s.sfx(t + 44.6, 'cymbal', 0.6)
    flutter(s, 'butterfly', t + 44.0, t + 46.6, (-0.9, 8.1, 1.7), (-6.0, 9.0, 5.0), scale=2.0)
    F(L, t + 46.0, 'wow', 'wide', 'up', '!', 1.0)
    S(s, t + 46.0, ['lion'], 'close')
    s.music(t + 47.4, 'sad')
    L.sit(t + 47.6, t + 54.6)
    F(L, t + 47.6, 'frown', 'cry', 'sad', 'sweat', 2.0)
    s.sfx(t + 47.8, 'aww', 0.9)
    S(s, t + 47.6, ['lion'], 'medium')
    M.walk(t + 49.0, t + 50.0, (0.6, 8.3))
    M.gesture(t + 50.2, t + 51.6, 'pat', hand='L')
    F(M, t + 50.2, 'frown', 'open', 'sad')
    S(s, t + 49.6, ['meerkat', 'lion'], 'medium')
    G.gesture(t + 51.8, t + 53.0, 'think')
    F(G, t + 51.8, 'flat', 'open', 'sly', '?', 1.2)
    S(s, t + 51.8, ['giraffe_f'], 'medium')
    F(G, t + 53.2, 'grin', 'wide', 'up', 'idea', 1.2)
    s.sfx(t + 53.2, 'ding', 1.0)
    s.music(t + 53.2, 'happy')
    G.gesture(t + 54.0, t + 56.0, 'eat', hand='R')
    G.hold(t + 54.0, t + 56.0, 'honey', 'R')
    S(s, t + 53.4, ['giraffe_f'], 'close')
    F(L, t + 56.2, 'smile', 'open', 'up')
    L.nod(t + 56.4, t + 57.4)
    S(s, t + 56.2, ['lion'], 'close')
    M.gesture(t + 57.6, t + 58.8, 'thumbs_up', hand='R')
    M.jump(t + 57.6, 0.4, 0.45)
    F(M, t + 57.6, 'grin', 'happy', 'up')
    S(s, t + 57.6, ['meerkat'], 'medium')
    # off to the sunflower field
    L.walk(t + 59.2, t + 67.0, (6.0, 8.6), (13.0, 8.8))
    G.walk(t + 59.4, t + 67.0, (0.0, 9.4), (4.4, 9.3), (11.6, 9.6))
    M.hop(t + 59.2, t + 66.0, (6.6, 8.2), (12.4, 8.2), height=0.3)
    S(s, t + 59.2, ['lion', 'giraffe_f'], 'full', 0.8)
    S(s, t + 62.4, ['meerkat', 'lion'], 'medium', 0.8)
    s.shot_rect(t + 65.0, 2.0, 16.0, 11.0, -0.4, 6.0, move=1.0)
    dip(s, TB)


# ============================================================================= B: sunflower field + bee cliff
def part_b(s, L, G, M, O, H, E, Z):
    t = TB
    L.teleport(t, -9.4, 9.4)
    G.teleport(t, -11.2, 10.0)
    M.teleport(t, -8.0, 9.0)
    s.music(t, 'happy')
    s.shot_rect(t, -9.6, 10.6, 13.0, -0.4, 6.4)
    L.walk(t + 0.4, t + 7.0, (4.4, 10.4))
    G.walk(t + 0.4, t + 7.6, (2.6, 10.8))
    M.hop(t + 0.4, t + 6.6, (3.8, 9.6), height=0.3)
    S(s, t + 2.6, ['lion', 'giraffe_f'], 'full', 0.8)
    S(s, t + 5.2, ['meerkat'], 'medium', 0.6)
    G.gesture(t + 7.8, t + 9.4, 'point', at=(8.95, 12.9, 3.3), hand='R')
    F(G, t + 7.8, 'grin', 'open', 'up')
    s.shot_rect(t + 8.0, 4.8, 10.8, 12.9, -0.2, 5.8)
    s.sfx(t + 8.2, 'buzz', 0.7)
    for a in (L, M):
        a.look_at(t + 8.0, t + 10.0, (8.95, 12.9, 3.3))
    # Lion jumps... too short. And again.
    L.walk(t + 10.0, t + 11.6, (8.6, 11.9))
    S(s, t + 10.0, ['lion'], 'full', 0.4)
    L.jump(t + 12.0, 1.0, 0.7)
    L.gesture(t + 12.0, t + 12.7, 'reach', at=(8.95, 12.9, 3.3), hand='R')
    s.sfx(t + 12.0, 'boing', 0.8)
    s.shot_rect(t + 11.8, 6.0, 11.0, 12.4, -0.3, 4.6)
    L.jump(t + 13.6, 1.3, 0.8)
    L.gesture(t + 13.6, t + 14.4, 'reach', at=(8.95, 12.9, 3.3), hand='R')
    s.sfx(t + 13.6, 'boing', 1.0)
    L.fall(t + 14.4, 1.6)
    s.sfx(t + 14.4, 'thump', 0.9)
    meeko_laughs(s, M, t + 14.8)
    S(s, t + 15.0, ['meerkat'], 'close')
    # tries to climb the cliff... slides down
    L.walk(t + 16.4, t + 17.0, (8.4, 12.35))
    L.climb(t + 17.0, t + 18.8, 0.0, 1.2)
    s.sfx(t + 17.2, 'scratch', 0.8)
    S(s, t + 17.0, ['lion'], 'full')
    L.rise(t + 19.0, t + 19.6, 1.2, 0.0)
    s.sfx(t + 19.0, 'slide_down', 1.0)
    L.fall(t + 19.6, 1.4)
    s.sfx(t + 19.6, 'thump', 0.9)
    F(L, t + 19.0, 'wow', 'wide', 'up')
    s.shot_rect(t + 18.8, 6.2, 10.6, 12.4, -0.3, 3.4)
    # Giraffe's long neck reaches the hive
    G.walk(t + 20.2, t + 22.4, (7.4, 12.0))
    F(G, t + 22.4, 'smirk', 'happy', 'up')
    S(s, t + 20.4, ['giraffe_f'], 'full', 0.4)
    neck(G, t + 22.6, t + 27.4, ext=0.6, dx=1.45)
    G.look_at(t + 22.6, t + 27.0, (8.95, 12.9, 3.3))
    s.sfx(t + 22.8, 'slide_up', 0.8)
    s.shot_rect(t + 22.8, 5.0, 11.0, 12.4, -0.3, 5.8)
    s.sfx(t + 25.0, 'pop', 1.0)
    s.on_actor('beehive', t + 25.0, t + 27.2, G, dh=3.55, dx=1.5, scale=1.8)
    F(G, t + 25.2, 'grin', 'closed', 'up', 'sparkle', 1.2)
    s.drop('beehive', t + 27.2, t + 27.8, (8.9, 11.95, 3.5), (8.9, 11.85, 1.05), scale=1.8)
    L.walk(t + 21.2, t + 22.4, (8.4, 11.6))
    L.gesture(t + 27.4, t + 28.0, 'reach', at=(8.9, 11.9, 1.2), hand='R')
    L.hold(t + 27.8, t + 45.0, 'beehive', 'R')
    s.sfx(t + 27.8, 'thump', 0.5)
    F(L, t + 27.8, 'grin', 'heart', 'up', 'heart', 1.2)
    S(s, t + 27.6, ['lion'], 'medium')
    # BEES!
    s.music(t + 29.0, 'silly')
    for k in range(10):
        s.sfx(t + 29.0 + k * 0.9, 'buzz', 0.9)
    follow_anim(s, 'bees', t + 29.0, t + 33.6, L, dh=2.2, dx=0.1, scale=2.6)
    F(L, t + 29.2, 'wow', 'wide', 'up', '!', 1.0)
    S(s, t + 29.2, ['lion'], 'close')
    L.face(t + 30.0, -0.9)
    L.run(t + 30.2, t + 33.4, (3.0, 10.0), (-6.4, 8.3))
    dust(s, t + 30.3, t + 33.3, 7.6, -5.4, 9.2, n=5)
    s.sfx(t + 30.2, 'whoosh', 1.0)
    G.run(t + 30.6, t + 34.0, (-0.6, 10.8))
    neck(G, t + 30.6, t + 34.0, sway=0.3)
    M.run(t + 30.4, t + 33.6, (-2.2, 9.6))
    S(s, t + 30.2, ['lion'], 'full', 0.4)
    s.shot_rect(t + 31.6, -9.0, 4.0, 9.4, -0.4, 4.0, move=0.8)
    # Lion hides among the sunflowers: only his mane shows, like a flower
    L.face(t + 33.4, 0.0)
    F(L, t + 33.6, 'innocent', 'closed', 'up')
    s.sfx(t + 33.6, 'rustle', 1.0)
    flutter(s, 'bees', t + 33.6, t + 36.2, (-5.0, 8.6, 2.4), (-6.0, 8.4, 2.4), scale=2.6)
    S(s, t + 34.0, ['lion'], 'medium')
    # one bee lands on his nose
    flutter(s, 'bees', t + 36.2, t + 39.0, (-6.0, 8.4, 2.4), (-4.0, 8.6, 2.8), scale=2.6)
    s.prop('bees', t + 36.6, t + 39.6, -6.32, 8.25, 1.68, scale=1.4, var=100)
    F(L, t + 36.8, 'wavy', 'dizzy', 'up')
    L.squash(t + 38.2, 1.1, 1.0)
    s.sfx(t + 37.0, 'buzz', 0.5)
    S(s, t + 36.6, ['lion'], 'close')
    # ACHOO -> bees blown away
    s.sfx(t + 39.6, 'whoosh', 1.2)
    s.sfx(t + 39.65, 'pop', 1.1)
    s.shake(t + 39.6, 8, 0.3)
    L.jump(t + 39.6, 0.3, 0.4)
    F(L, t + 39.6, 'wow', 'closed', 'up')
    flutter(s, 'bees', t + 39.6, t + 41.6, (-4.0, 8.6, 2.8), (12.0, 10.0, 6.0), scale=2.6)
    s.prop('bees', t + 39.6, t + 40.4, -6.32, 8.25, 1.68, scale=1.4, var=101)
    s.shot_rect(t + 39.4, -9.0, -2.6, 8.6, -0.3, 3.2)
    L.walk(t + 41.4, t + 43.4, (-5.0, 7.4), (-1.6, 8.6))
    F(L, t + 42.0, 'grin', 'happy', 'up')
    S(s, t + 41.6, ['lion', 'meerkat'], 'medium')
    # honey time... and roar?
    G.walk(t + 41.0, t + 42.8, (1.6, 10.2))
    M.walk(t + 41.0, t + 42.0, (0.2, 8.5))
    L.hold(t + 45.0, t + 49.0, 'honey', 'R')
    L.gesture(t + 45.0, t + 49.0, 'eat', hand='R')
    F(L, t + 45.0, 'chew', 'happy', 'up')
    s.sfx(t + 45.4, 'gulp', 0.9)
    s.sfx(t + 46.6, 'gulp', 0.9)
    s.sfx(t + 48.0, 'sparkle', 0.7)
    S(s, t + 45.0, ['lion'], 'close')
    F(G, t + 49.2, 'o', 'open', 'up')
    F(M, t + 49.2, 'o', 'open', 'up')
    S(s, t + 49.2, ['giraffe_f', 'meerkat'], 'medium')
    squeak(s, L, t + 51.6)
    S(s, t + 50.8, ['lion'], 'close')
    meeko_laughs(s, M, t + 52.4)
    S(s, t + 52.8, ['meerkat'], 'medium')
    L.sit(t + 54.6, t + 58.4)
    F(L, t + 54.6, 'frown', 'closed', 'sad', 'sweat', 1.4)
    s.sfx(t + 54.8, 'fail', 0.8)
    S(s, t + 54.6, ['lion'], 'medium')
    # idea 2: practice up on the windmill hills
    G.gesture(t + 56.4, t + 58.2, 'point', at=(-9.0, 22.0, 4.0), hand='L')
    F(G, t + 56.4, 'grin', 'wide', 'up', 'idea', 1.2)
    s.sfx(t + 56.4, 'ding', 0.9)
    S(s, t + 56.4, ['giraffe_f'], 'medium')
    s.shot_rect(t + 58.4, -14.0, 2.0, 20.0, -0.3, 7.0)
    neck(G, t + 60.6, t + 63.6, ext=0.7)
    G.gesture(t + 60.8, t + 63.0, 'cover_mouth')
    F(G, t + 60.8, 'wow', 'closed', 'up')
    s.sfx(t + 61.2, 'ooh', 1.1)
    S(s, t + 60.6, ['giraffe_f'], 'full')
    L.nod(t + 63.2, t + 64.2)
    F(L, t + 63.2, 'grin', 'angry', 'angry')
    S(s, t + 63.2, ['lion'], 'close')
    L.walk(t + 65.0, t + 76.0, (-16.0, 9.4))
    G.walk(t + 65.0, t + 76.0, (-14.6, 10.0))
    M.hop(t + 65.0, t + 74.0, (-15.0, 9.0), height=0.3)
    S(s, t + 65.0, ['lion', 'giraffe_f'], 'full', 0.8)
    s.shot_rect(t + 70.0, -16.0, -2.0, 11.0, -0.4, 6.0, move=1.4)
    dip(s, TC)


# ============================================================================= C: windmill hills
def part_c(s, L, G, M, O, H, E, Z):
    t = TC
    L.teleport(t, 9.6, 9.4)
    G.teleport(t, 11.4, 10.0)
    M.teleport(t, 10.6, 8.8)
    s.music(t, 'adventure')
    s.shot_rect(t, -9.0, 11.0, 14.0, -0.4, 7.0)
    L.walk(t + 0.6, t + 5.0, (3.6, 9.6))
    G.walk(t + 0.6, t + 5.6, (5.4, 10.4))
    M.hop(t + 0.6, t + 4.6, (1.4, 9.2), height=0.3)
    S(s, t + 2.6, ['lion', 'giraffe_f'], 'full', 0.6)
    # Lion jumps up onto the big rock
    L.leap(t + 5.4, t + 6.2, (2.8, 10.48), height=0.9)
    L.rise(t + 5.4, t + 6.2, 0.0, 1.22)
    s.sfx(t + 5.4, 'whoosh_up', 0.8)
    S(s, t + 5.4, ['lion'], 'full')
    L.gesture(t + 6.6, t + 8.2, 'hips')
    F(L, t + 6.6, 'smirk', 'happy', 'up')
    S(s, t + 6.6, ['lion'], 'medium')
    squeak(s, L, t + 9.4)
    for k in range(3):
        s.sfx(t + 10.0 + k * 0.6, 'squeak', 0.6 - k * 0.15)
    s.shot_rect(t + 10.0, -6.0, 8.0, 14.0, -0.3, 6.0)
    meeko_laughs(s, M, t + 11.0)
    S(s, t + 11.4, ['meerkat'], 'close')
    # Giraffe shows how: neck UP, big call (and a big echo)
    neck(G, t + 13.0, t + 17.2, ext=1.1)
    G.gesture(t + 13.4, t + 16.6, 'cover_mouth')
    F(G, t + 13.4, 'wow', 'closed', 'up')
    s.sfx(t + 13.8, 'ooh', 1.2)
    s.sfx(t + 14.4, 'ooh', 0.7)
    s.sfx(t + 15.0, 'ooh', 0.4)
    S(s, t + 13.0, ['giraffe_f'], 'full')
    F(L, t + 16.0, 'wow', 'wide', 'up', '!', 1.0)
    S(s, t + 16.0, ['lion'], 'close')
    # one more try - full power...
    L.mode(t + 17.4, t + 18.6, 'tremble')
    squeak(s, L, t + 19.0)
    S(s, t + 17.4, ['lion'], 'close')
    # ...and then a huge GUST
    for k in range(4):
        s.sfx(t + 19.8 + k * 0.8, 'whoosh', 1.1)
    s.music(t + 19.8, 'silly')
    L.sp.setdefault('mane_puff', []).append((t + 20.6, t + 31.4))
    L.mode(t + 20.6, t + 31.4, 'tremble')
    F(L, t + 20.6, 'wow', 'wide', 'up')
    s.shot_rect(t + 19.8, -6.0, 8.0, 13.4, -0.3, 6.2)
    S(s, t + 22.0, ['lion'], 'close')
    # his crown flies off... and lands on Giraffe's head!
    L.sp.setdefault('acc_off', []).append((t + 23.0, t + 35.6))
    s.spin_drop('crown', t + 23.0, t + 24.4, (2.8, 10.45, 3.12), (5.4, 10.35, 3.72), arc=1.4, scale=1.4, turns=2)
    s.sfx(t + 23.0, 'whoosh_up', 0.8)
    s.on_actor('crown', t + 24.4, t + 34.4, G, dh=3.68, dx=0.0, scale=1.4)
    s.sfx(t + 24.4, 'ding', 0.9)
    neck(G, t + 20.0, t + 24.2, sway=0.35)
    G.mode(t + 24.4, t + 31.4, 'tremble')
    F(G, t + 24.6, 'grin', 'happy', 'up', 'sparkle', 1.4)
    s.shot_rect(t + 23.0, 1.0, 7.0, 10.4, -0.3, 4.8)
    # Meeko gets blown away and clings to Giraffe's leg
    M.slide(t + 21.6, t + 23.6, (4.9, 10.2))
    M.gesture(t + 21.6, t + 23.6, 'arms_up')
    F(M, t + 21.6, 'wavy', 'wide', 'up', 'sweat', 2.0)
    M.carried_by(t + 23.6, t + 31.6, G, dx=-0.22, dD=-0.12, h=0.2)
    M.gesture(t + 23.6, t + 31.6, 'hug')
    S(s, t + 25.4, ['meerkat', 'giraffe_f'], 'full')
    S(s, t + 27.2, ['lion'], 'close')
    S(s, t + 28.8, ['giraffe_f'], 'medium')
    s.music(t + 31.6, 'happy')
    M.teleport(t + 31.6, 5.2, 10.3)
    M.fall(t + 31.6, 1.4)
    s.sfx(t + 31.6, 'thump', 0.6)
    # Lion jumps down - sees his crown on Giraffe
    L.leap(t + 32.0, t + 32.8, (3.6, 9.8), height=0.4)
    L.rise(t + 32.0, t + 32.8, 1.22, 0.0)
    s.sfx(t + 32.8, 'thump', 0.7)
    S(s, t + 32.0, ['lion', 'giraffe_f'], 'full')
    L.look_at(t + 33.0, t + 35.0, (5.4, 10.4, 3.7))
    L.gesture(t + 33.2, t + 34.4, 'hips')
    F(L, t + 33.2, 'frown', 'open', 'angry')
    F(G, t + 33.4, 'innocent', 'open', 'up', 'sweat', 1.0)
    S(s, t + 33.2, ['lion', 'giraffe_f'], 'medium')
    s.drop('crown', t + 34.4, t + 35.6, (5.4, 10.35, 3.72), (3.6, 9.77, 1.95), arc=0.6, scale=1.4)
    s.sfx(t + 35.6, 'pop', 0.9)
    F(L, t + 35.8, 'grin', 'happy', 'up')
    S(s, t + 35.0, ['lion'], 'medium')
    squeak(s, L, t + 38.0, big=False)
    S(s, t + 37.2, ['lion'], 'close')
    G.laugh(t + 38.6, t + 40.4)
    F(G, t + 38.6, 'laugh', 'happy', 'up')
    s.sfx(t + 38.6, 'giggle', 0.9)
    S(s, t + 38.6, ['giraffe_f'], 'medium')
    L.sit(t + 40.6, t + 46.0)
    F(L, t + 40.6, 'frown', 'cry', 'sad', 'sweat', 1.6)
    s.music(t + 40.6, 'sad')
    S(s, t + 40.6, ['lion'], 'medium')
    G.gesture(t + 42.6, t + 43.8, 'pat', hand='L')
    neck(G, t + 42.2, t + 44.4, ext=-0.8, dx=-0.9)
    F(G, t + 42.6, 'smile', 'open', 'sad')
    S(s, t + 42.4, ['giraffe_f', 'lion'], 'medium')
    # Meeko: "Doctor Owl!"
    M.walk(t + 44.0, t + 45.0, (4.4, 9.4))
    M.jump(t + 45.2, 0.4, 0.45)
    M.gesture(t + 45.2, t + 47.0, 'point', at=(-14.0, 12.0, 2.0), hand='L')
    F(M, t + 45.2, 'grin', 'wide', 'up', 'idea', 1.2)
    s.sfx(t + 45.2, 'ding', 1.0)
    s.music(t + 45.4, 'adventure')
    S(s, t + 45.0, ['meerkat'], 'medium')
    L.walk(t + 47.6, t + 60.0, (-15.0, 9.6))
    G.walk(t + 47.6, t + 60.0, (3.2, 11.4), (-13.6, 10.2))
    M.hop(t + 47.6, t + 58.0, (-14.4, 9.0), height=0.3)
    S(s, t + 47.6, ['lion', 'giraffe_f'], 'full', 0.8)
    s.shot_rect(t + 53.6, -14.0, 2.0, 12.0, -0.4, 6.4, move=1.4)
    dip(s, TO)


# ============================================================================= O: Doctor Owl's baobab clinic
def part_o(s, L, G, M, O, H, E, Z):
    t = TO
    L.teleport(t, 9.4, 9.2)
    G.teleport(t, 11.2, 9.8)
    M.teleport(t, 10.2, 8.8)
    O.teleport(t, 0.6, 9.6)
    O.rise(t, t + 0.1, 0.5, 0.5)
    s.music(t, 'happy')
    s.shot_rect(t, -8.0, 10.0, 13.0, -0.4, 6.4)
    L.walk(t + 0.6, t + 4.6, (2.0, 9.2))
    G.walk(t + 0.6, t + 5.4, (4.8, 10.2))
    M.hop(t + 0.6, t + 4.0, (2.6, 8.6), height=0.3)
    F(O, t, 'smile', 'happy', 'neutral')
    O.gesture(t + 3.0, t + 4.4, 'wave')
    S(s, t + 2.6, ['owl'], 'medium')
    O.gesture(t + 4.8, t + 6.0, 'come_here')
    S(s, t + 4.8, ['lion', 'owl'], 'medium')
    # check up: magnifier
    O.hold(t + 6.4, t + 14.0, 'magnifier', 'R')
    O.look_at(t + 6.4, t + 14.0, (2.0, 9.2, 1.5))
    L.face(t + 6.4, -0.4)
    F(L, t + 7.0, 'tongue', 'closed', 'up')
    S(s, t + 6.4, ['owl', 'lion'], 'medium')
    S(s, t + 8.2, ['owl'], 'close')
    s.sfx(t + 8.4, 'ooh', 0.6)
    F(O, t + 8.4, 'o', 'wide', 'up', '?', 1.4)
    O.gesture(t + 10.0, t + 11.4, 'think')
    S(s, t + 10.0, ['lion'], 'close')
    # knee reflex: tap -> KICK (Meeko flies into the grass)
    O.hold(t + 14.0, t + 18.0, 'stick', 'R')
    O.gesture(t + 14.4, t + 15.0, 'reach', at=(2.0, 9.2, 0.5), hand='R')
    s.sfx(t + 14.8, 'knock', 0.8)
    s.shot_rect(t + 14.0, -0.4, 3.6, 9.2, -0.3, 2.4)
    L.jump(t + 15.0, 0.4, 0.4)
    L.gesture(t + 15.0, t + 15.6, 'arms_up')
    s.sfx(t + 15.1, 'boing', 1.0)
    M.walk(t + 12.0, t + 13.6, (2.9, 9.0))
    s.sfx(t + 15.2, 'bonk', 0.9)
    M.leap(t + 15.2, t + 16.4, (5.6, 9.6), height=1.6)
    F(M, t + 15.2, 'wow', 'dizzy', 'up')
    s.sfx(t + 16.4, 'rustle', 0.9)
    M.fall(t + 16.4, 1.8)
    s.shot_rect(t + 15.0, 0.6, 7.4, 9.4, -0.3, 3.4)
    F(L, t + 16.6, 'innocent', 'open', 'up', 'sweat', 1.2)
    G.laugh(t + 17.0, t + 18.6)
    s.sfx(t + 17.0, 'giggle', 0.8)
    S(s, t + 17.0, ['lion', 'giraffe_f'], 'medium')
    meeko_laughs(s, M, t + 18.6, fall=False)
    S(s, t + 18.8, ['meerkat'], 'close')
    # the medicine: super-hot pepper tea
    O.walk(t + 20.0, t + 20.2, (0.6, 9.6))
    O.hold(t + 20.4, t + 23.0, 'juice', 'R')
    O.gesture(t + 21.0, t + 23.0, 'offer', hand='R')
    F(O, t + 21.0, 'smile', 'happy', 'up')
    s.sfx(t + 21.0, 'sparkle', 0.7)
    S(s, t + 20.4, ['owl'], 'close')
    L.hold(t + 23.0, t + 26.4, 'juice', 'L')
    L.gesture(t + 23.4, t + 26.4, 'eat', hand='L')
    F(L, t + 23.4, 'chew', 'closed', 'up')
    s.sfx(t + 23.8, 'gulp', 1.0)
    s.sfx(t + 24.8, 'gulp', 1.0)
    S(s, t + 23.0, ['lion'], 'close')
    # ...HOT!!! steam out of his ears
    s.music(t + 26.6, 'none')
    F(L, t + 26.6, 'wavy', 'wide', 'up')
    L.mode(t + 26.6, t + 28.0, 'tremble')
    S(s, t + 26.6, ['lion'], 'close')
    s.sfx(t + 28.0, 'whoosh_up', 1.2)
    s.sfx(t + 28.1, 'buzz', 0.6)
    for k in range(8):
        for dx in (-0.32, 0.32):
            s.on_actor('dust', t + 28.0 + k * 0.4, t + 28.6 + k * 0.4, L, dh=1.85 + 0.1 * (k % 2), dx=dx, scale=0.5, var=k)
    L.jump(t + 28.0, 1.0, 0.6)
    F(L, t + 28.0, 'tongue', 'wide', 'up', '!', 1.4)
    L.sp.setdefault('mane_puff', []).append((t + 28.0, t + 32.0))
    s.shake(t + 28.0, 10, 0.4)
    s.music(t + 28.6, 'silly')
    S(s, t + 28.6, ['lion'], 'medium')
    # Lion runs in circles... then dashes off to the river
    L.run(t + 29.4, t + 32.6, (5.0, 8.0), (2.4, 7.6), (-0.6, 8.6), (1.6, 9.4))
    dust(s, t + 29.5, t + 32.6, 3.0, 1.4, 8.6, n=5)
    s.sfx(t + 29.4, 'whoosh', 0.9)
    s.sfx(t + 31.0, 'whoosh', 0.9)
    s.shot_rect(t + 29.4, -2.8, 7.4, 9.2, -0.4, 3.0)
    for a in (G, M, O):
        a.look_at(t + 29.4, t + 33.0, 'lion')
        F(a, t + 29.6, 'wow', 'wide', 'up')
    S(s, t + 32.6, ['giraffe_f', 'owl'], 'medium')
    L.run(t + 33.6, t + 35.4, (12.0, 9.8))
    s.sfx(t + 33.6, 'whoosh', 1.0)
    dust(s, t + 33.7, t + 35.4, 2.0, 10.0, 9.2)
    S(s, t + 33.6, ['lion'], 'full', 0.4)
    G.face(t + 35.6, 0.6)
    F(G, t + 35.6, 'o', 'wide', 'up', 'sweat', 1.2)
    G.run(t + 36.4, t + 42.0, (13.0, 10.0))
    M.run(t + 36.4, t + 41.0, (12.6, 9.0))
    neck(G, t + 36.4, t + 42.0, sway=0.2)
    S(s, t + 36.4, ['giraffe_f', 'meerkat'], 'full', 0.6)
    O.gesture(t + 38.6, t + 40.4, 'shrug')
    F(O, t + 38.6, 'innocent', 'open', 'up')
    s.sfx(t + 38.6, 'ooh', 0.5)
    S(s, t + 38.6, ['owl'], 'close')
    # pad: wide shot of the clinic as they leave
    s.shot_rect(t + 41.0, -6.0, 8.0, 12.6, -0.4, 6.0, move=1.6)
    O.gesture(t + 42.4, t + 44.6, 'wave')
    F(O, t + 42.4, 'smile', 'happy', 'up', 'notes', 1.6)
    S(s, t + 44.0, ['owl'], 'medium')
    # Owl tastes his own tea... steam out of HIS ears too
    O.hold(t + 45.4, t + 50.6, 'juice', 'R')
    O.gesture(t + 45.8, t + 47.2, 'eat', hand='R')
    s.sfx(t + 46.2, 'gulp', 0.8)
    F(O, t + 47.4, 'wow', 'wide', 'up', '!', 1.2)
    for k in range(5):
        for dx in (-0.2, 0.2):
            s.on_actor('dust', t + 47.6 + k * 0.4, t + 48.2 + k * 0.4, O, dh=0.95, dx=dx, scale=0.35, var=k)
    O.jump(t + 47.6, 0.5, 0.45)
    s.sfx(t + 47.6, 'whoosh_up', 1.0)
    S(s, t + 45.4, ['owl'], 'close')
    dip(s, TDD)


# ============================================================================= D: the river
def part_d(s, L, G, M, O, H, E, Z):
    t = TDD
    L.teleport(t, -10.0, 9.2)
    G.teleport(t, -14.0, 9.4)
    M.teleport(t, -13.0, 8.8)
    s.music(t, 'silly')
    # Lion bursts in, steaming, and jumps into the river
    L.run(t + 0.4, t + 2.6, (-1.6, 9.4))
    for k in range(5):
        for dx in (-0.32, 0.32):
            s.on_actor('dust', t + 0.4 + k * 0.45, t + 0.9 + k * 0.45, L, dh=1.85, dx=dx, scale=0.5, var=k)
    F(L, t + 0.4, 'tongue', 'wide', 'up', 'sweat', 2.0)
    s.sfx(t + 0.4, 'whoosh', 1.0)
    S(s, t + 0.4, ['lion'], 'full', 0.4)
    L.leap(t + 2.6, t + 3.4, (-1.0, 11.0), height=1.0)
    L.gesture(t + 2.6, t + 3.4, 'arms_up')
    L.ok_water = [(t + 3.0, t + 13.6)]
    s.sfx(t + 3.4, 'splash', 1.4)
    s.prop('splash', t + 3.4, t + 4.1, -1.0, 11.0, 0.0, scale=3.0)
    s.shake(t + 3.4, 8, 0.3)
    s.shot_rect(t + 2.6, -4.6, 2.6, 10.6, -0.4, 3.2)
    L.mode(t + 3.4, t + 12.2, 'swim')
    F(L, t + 4.2, 'smile', 'closed', 'up')
    s.sfx(t + 4.4, 'buzz', 0.4)
    s.on_actor('dust', t + 4.2, t + 5.2, L, dh=0.5, scale=1.0)
    S(s, t + 4.4, ['lion'], 'close')
    # ...but the current pulls him away!
    L.walk(t + 5.6, t + 11.6, (1.2, 11.2), (2.7, 11.3))
    splashes(s, L, t + 5.6, t + 12.2, every=0.4)
    F(L, t + 6.0, 'wavy', 'wide', 'up', 'sweat', 3.0)
    L.gesture(t + 6.0, t + 11.6, 'arms_up')
    s.music(t + 6.0, 'tension')
    S(s, t + 6.0, ['lion'], 'medium', 0.6)
    G.run(t + 4.0, t + 7.6, (-3.0, 9.4))
    M.run(t + 4.0, t + 7.0, (-2.6, 8.9))
    F(G, t + 7.6, 'wow', 'wide', 'up', '!', 1.0)
    S(s, t + 7.6, ['giraffe_f'], 'full')
    # Giraffe runs onto the stone bridge and reaches down with her neck
    G.run(t + 8.4, t + 10.6, (3.6, 9.6), (3.6, 10.8))
    S(s, t + 8.4, ['giraffe_f'], 'full', 0.4)
    neck(G, t + 10.8, t + 15.4, ext=-1.5, dx=-0.85)
    G.look_at(t + 10.8, t + 15.0, 'lion')
    F(G, t + 10.8, 'grin', 'angry', 'angry')
    s.shot_rect(t + 10.8, 0.4, 6.2, 11.2, -0.4, 4.0)
    L.gesture(t + 11.6, t + 12.2, 'reach', at=(2.75, 10.9, 2.2), hand='R')
    s.sfx(t + 12.2, 'pop', 0.9)
    L.carried_by(t + 12.2, t + 16.8, G, dx=-0.7, dD=0.15, h=1.0)
    L.gesture(t + 12.2, t + 16.8, 'hug')
    F(L, t + 12.4, 'wavy', 'wide', 'up')
    s.sfx(t + 12.4, 'slide_up', 0.8)
    S(s, t + 12.4, ['giraffe_f', 'lion'], 'medium')
    G.walk(t + 13.6, t + 16.6, (3.6, 9.4), (2.4, 9.2))
    drips(s, L, t + 12.4, t + 16.8, dh=0.6, every=0.35)
    S(s, t + 14.6, ['giraffe_f', 'lion'], 'full', 0.4)
    L.teleport(t + 16.8, 1.7, 9.35)
    L.sit(t + 16.8, t + 21.0)
    L.shiver(t + 17.0, t + 19.4)
    drips(s, L, t + 17.0, t + 21.0, dh=1.4)
    F(L, t + 17.0, 'flat', 'closed', 'sad')
    s.sfx(t + 17.0, 'aww', 0.7)
    s.music(t + 17.2, 'sad')
    S(s, t + 17.0, ['lion'], 'medium')
    M.walk(t + 17.4, t + 19.0, (0.8, 8.8))
    M.hold(t + 19.0, t + 22.0, 'leaf', 'R')
    M.gesture(t + 19.2, t + 21.6, 'offer', hand='R')
    F(M, t + 19.2, 'smile', 'open', 'sad')
    S(s, t + 19.0, ['meerkat', 'lion'], 'medium')
    # wet and sad: Lion takes off his crown
    L.gesture(t + 22.4, t + 23.4, 'lift', hand='R')
    L.sp.setdefault('acc_off', []).append((t + 23.4, TE + 30.0))
    L.hold(t + 23.4, t + 28.0, 'crown', 'R')
    F(L, t + 23.6, 'frown', 'cry', 'sad')
    S(s, t + 22.4, ['lion'], 'close')
    L.look_at(t + 23.6, t + 28.0, (2.1, 8.8, 1.1))
    s.sfx(t + 24.4, 'aww', 0.6)
    S(s, t + 25.6, ['lion'], 'medium')
    s.prop('crown', t + 28.0, t + 60.0, 2.4, 8.9, 0.02, scale=1.4)
    s.sfx(t + 28.2, 'thump', 0.4)
    L.cry(t + 28.6, t + 31.4)
    S(s, t + 28.4, ['lion'], 'close')
    for a in (G, M):
        a.look_at(t + 29.0, t + 34.0, 'lion')
        F(a, t + 29.2, 'frown', 'open', 'sad')
    S(s, t + 31.0, ['giraffe_f', 'meerkat'], 'medium')
    G.look_at(t + 34.0, t + 35.4, 'meerkat')
    F(G, t + 34.4, 'grin', 'wide', 'up', 'idea', 1.2)
    s.sfx(t + 34.4, 'ding', 0.9)
    S(s, t + 34.4, ['giraffe_f'], 'close')
    M.nod(t + 35.8, t + 36.8)
    M.gesture(t + 36.8, t + 38.0, 'thumbs_up', hand='R')
    F(M, t + 35.8, 'grin', 'happy', 'up')
    S(s, t + 35.8, ['meerkat'], 'close')
    G.tiptoe(t + 38.4, t + 42.6, (-6.0, 9.8))
    M.tiptoe(t + 38.4, t + 42.0, (-5.0, 9.0))
    G.gesture(t + 38.4, t + 42.6, 'cover_mouth')
    s.music(t + 38.4, 'sneaky', 0.8)
    S(s, t + 38.6, ['giraffe_f', 'meerkat'], 'full', 0.6)
    S(s, t + 41.4, ['lion'], 'close')
    s.shot_rect(t + 42.8, -6.0, 9.0, 12.0, -0.3, 6.0, move=2.0)
    s.caption(t + 43.4, t + 46.4, 'That evening...')
    dip(s, t + 47.2)
    return t + 47.2


# ============================================================================= E: sunset meadow - the silly dance
def part_e(s, L, G, M, O, H, E, Z, t):
    L.teleport(t, 0.0, 9.3)
    G.teleport(t, 5.8, 11.4)
    M.teleport(t, 4.4, 11.4)
    L.sit(t, t + 30.0)
    L.hold(t, t + 30.0, 'crown', 'R')
    F(L, t, 'frown', 'open', 'sad')
    L.look_at(t, t + 8.0, (0.4, 9.0, 0.9))
    s.music(t, 'sad', 0.7)
    s.shot_rect(t, -4.0, 6.4, 10.0, -0.4, 4.0)
    S(s, t + 2.6, ['lion'], 'close')
    # peeking from behind the bush
    M.walk(t + 3.4, t + 4.4, (4.0, 11.2))
    F(M, t + 4.4, 'smirk', 'happy', 'sly')
    F(G, t + 4.4, 'smirk', 'happy', 'sly')
    S(s, t + 4.4, ['meerkat', 'giraffe_f'], 'medium')
    s.music(t + 6.0, 'none')
    # JUMP OUT - silly dance!
    G.walk(t + 6.4, t + 7.6, (3.0, 10.4))
    M.hop(t + 6.4, t + 7.4, (1.8, 9.8), height=0.4)
    s.sfx(t + 6.6, 'tada', 1.0)
    s.music(t + 7.4, 'silly')
    G.dance(t + 7.6, t + 11.6, 'twist')
    neck(G, t + 7.6, t + 11.6, sway=0.45)
    M.dance(t + 7.6, t + 11.6, 'robot')
    F(G, t + 7.6, 'grin', 'happy', 'up')
    F(M, t + 7.6, 'grin', 'happy', 'up')
    S(s, t + 7.6, ['giraffe_f', 'meerkat'], 'full')
    S(s, t + 9.6, ['giraffe_f'], 'medium')
    L.look_at(t + 8.0, t + 30.0, 'giraffe_f')
    F(L, t + 10.6, 'o', 'open', 'up')
    S(s, t + 10.6, ['lion'], 'close')
    # long legs get tangled -> CRASH
    G.mode(t + 12.0, t + 13.2, 'tremble')
    F(G, t + 12.0, 'wow', 'wide', 'up', '!', 1.0)
    G.fall(t + 13.2, 2.0)
    s.sfx(t + 13.2, 'thump', 1.2)
    s.shake(t + 13.2, 10, 0.4)
    s.prop('dust', t + 13.2, t + 13.9, 3.0, 10.45, 0.0, scale=2.6)
    s.shot_rect(t + 12.0, 0.6, 5.4, 10.4, -0.3, 4.4)
    F(L, t + 14.4, 'smile', 'open', 'up')
    S(s, t + 14.4, ['lion'], 'close')
    # Meeko climbs Giraffe's neck and slides down like a slide
    M.walk(t + 15.6, t + 16.4, (2.9, 10.3))
    M.climb(t + 16.6, t + 18.8, 0.0, 2.6)
    s.sfx(t + 16.6, 'scratch', 0.7)
    s.shot_rect(t + 16.4, 0.4, 5.4, 10.4, -0.3, 4.6)
    M.rise(t + 19.2, t + 20.2, 2.6, 0.0)
    M.slide(t + 19.2, t + 20.2, (1.4, 9.6))
    M.gesture(t + 19.2, t + 20.2, 'arms_up')
    s.sfx(t + 19.2, 'slide_down', 1.0)
    F(M, t + 19.2, 'laugh', 'happy', 'up')
    M.fall(t + 20.2, 1.4)
    s.sfx(t + 20.2, 'boing', 0.8)
    s.shot_rect(t + 19.0, -1.0, 4.6, 9.8, -0.3, 3.8)
    s.sfx(t + 21.0, 'giggle', 0.7)
    F(L, t + 21.0, 'grin', 'happy', 'up')
    S(s, t + 21.0, ['lion'], 'close')
    # Giraffe's helicopter spin -> dizzy into the bush
    G.spin(t + 22.4, t + 24.8, 3)
    neck(G, t + 22.4, t + 24.8, ext=0.3, sway=0.3)
    s.sfx(t + 22.4, 'whoosh', 0.9)
    s.sfx(t + 23.4, 'whoosh', 0.9)
    S(s, t + 22.4, ['giraffe_f'], 'full')
    G.slide(t + 24.8, t + 25.6, (4.4, 11.2))
    F(G, t + 24.8, 'wow', 'dizzy', 'up')
    s.sfx(t + 25.6, 'rustle', 1.1)
    s.sfx(t + 25.65, 'boing', 0.8)
    G.fall(t + 25.6, 2.2)
    s.shot_rect(t + 24.8, 1.6, 7.6, 11.0, -0.3, 4.8)
    # Lion LAUGHS out loud... and a tiny REAL roar slips out!
    L.laugh(t + 26.4, t + 29.4)
    F(L, t + 26.4, 'laugh', 'happy', 'up')
    s.sfx(t + 26.4, 'laugh', 1.0)
    S(s, t + 26.4, ['lion'], 'close')
    s.music(t + 29.4, 'none')
    s.sfx(t + 29.6, 'small_roar', 1.2)
    F(L, t + 29.6, 'wow', 'wide', 'up')
    L.squash(t + 29.6, 1.1, 0.4)
    L.sp.setdefault('mane_puff', []).append((t + 29.6, t + 30.6))
    S(s, t + 29.6, ['lion'], 'close')
    for a in (G, M):
        F(a, t + 30.4, 'wow', 'wide', 'up', '!', 1.2)
    s.sfx(t + 30.4, 'ooh', 1.0)
    S(s, t + 30.4, ['giraffe_f', 'meerkat'], 'medium')
    L.face(t + 31.6, 0.0)
    L.gesture(t + 31.8, t + 33.0, 'reach', at=(0.0, 9.3, 1.6), hand='L')
    F(L, t + 31.8, 'o', 'wide', 'up', 'sparkle', 1.4)
    S(s, t + 31.8, ['lion'], 'close')
    # he puts his crown back on - the king is back
    L.gesture(t + 33.4, t + 34.4, 'lift', hand='R')
    s.music(t + 33.4, 'victory')
    s.sfx(t + 34.4, 'tada', 0.9)
    L.jump(t + 35.0, 0.6, 0.55)
    L.gesture(t + 35.0, t + 36.6, 'cheer')
    F(L, t + 35.0, 'laugh', 'happy', 'up')
    S(s, t + 34.0, ['lion'], 'medium')
    G.walk(t + 36.0, t + 37.2, (2.4, 10.2))
    M.walk(t + 36.0, t + 37.0, (1.0, 9.4))
    for a in (G, M):
        a.gesture(t + 37.4, t + 38.8, 'cheer')
        F(a, t + 37.4, 'laugh', 'happy', 'up')
    s.sfx(t + 37.4, 'cheer', 0.9)
    S(s, t + 37.4, ['lion', 'giraffe_f', 'meerkat'], 'medium')
    # practice: the roar grows... (Meeko covers his ears)
    L.squash(t + 39.4, 1.08, 0.6)
    s.sfx(t + 40.0, 'small_roar', 1.0)
    L.sp.setdefault('mane_puff', []).append((t + 40.0, t + 40.8))
    F(L, t + 40.0, 'wow', 'closed', 'angry')
    S(s, t + 39.4, ['lion'], 'medium')
    M.gesture(t + 40.4, t + 44.6, 'cover_mouth')
    F(M, t + 40.4, 'grin', 'closed', 'up')
    S(s, t + 40.6, ['meerkat'], 'close')
    s.sfx(t + 42.2, 'small_roar', 1.5)
    L.sp.setdefault('mane_puff', []).append((t + 42.2, t + 43.2))
    neck(G, t + 42.2, t + 44.0, sway=0.4)
    s.shot_rect(t + 42.0, -2.6, 4.4, 10.0, -0.3, 4.6)
    # ...but when he tries the BIG one: squeak again!
    squeak(s, L, t + 46.0, big=False)
    S(s, t + 45.0, ['lion'], 'close')
    meeko_laughs(s, M, t + 46.8)
    S(s, t + 47.2, ['meerkat'], 'medium')
    L.laugh(t + 48.6, t + 50.2)
    F(L, t + 48.6, 'laugh', 'happy', 'up')
    s.sfx(t + 48.6, 'giggle', 0.9)
    S(s, t + 48.6, ['lion', 'giraffe_f'], 'medium')
    G.gesture(t + 50.4, t + 52.2, 'point', at=(12.0, 30.0, 6.0), hand='R')
    S(s, t + 50.4, ['giraffe_f'], 'medium')
    s.caption(t + 52.0, t + 55.0, 'That night... the ROAR FESTIVAL!')
    s.shot_rect(t + 52.0, -6.0, 8.0, 11.0, -0.4, 6.0, move=2.0)
    dip(s, t + 55.8)
    return t + 55.8


# ============================================================================= F: the night festival
def part_f(s, L, G, M, O, H, E, Z, t):
    L.teleport(t, -11.0, 8.6)
    G.teleport(t, -12.6, 9.0)
    M.teleport(t, -10.2, 8.2)
    O.teleport(t, -0.8, 12.6)
    O.rise(t, t + 0.1, 0.6, 0.6)
    H.teleport(t, 6.6, 10.2)
    E.teleport(t, -6.6, 10.6)
    Z.teleport(t, 9.6, 9.6)
    T0 = t
    s.music(t, 'dance')
    # crowd (party hats)
    crowd = []
    for (kind, x, D, st, kw) in (('panda', -2.6, 9.6, 'clap', {}), ('fox', 2.6, 9.4, 'clap', {}), ('deer', 4.6, 10.4, 'sway', {}),
                                 ('zebra', -4.6, 9.2, 'sway', {}), ('fox', -1.0, 10.2, 'clap', dict(female=True)),
                                 ('panda', 1.2, 10.6, 'sway', dict(female=True)), ('deer', 8.0, 9.0, 'clap', dict(female=True))):
        e = s.extra(kind, x, D, style=st, **kw)
        e.hide(0, t)
        crowd.append(e)
    hat_t = t + 74.6
    for i, e in enumerate(crowd):
        s.on_actor('party_hat', t, hat_t, e, dh=e.sp['H'] - 0.02, scale=1.6, var=i)
    s.shot_rect(t, -10.0, 10.0, 13.0, -0.4, 6.4)
    L.walk(t + 2.6, t + 7.6, (-4.6, 8.4))
    G.walk(t + 2.6, t + 8.4, (-6.4, 8.9))
    M.hop(t + 2.6, t + 7.0, (-3.4, 8.0), height=0.3)
    s.crowd_react(t + 7.6, t + 10.0, 'clap', 'lion')
    s.sfx(t + 7.8, 'cheer', 0.9)
    S(s, t + 3.4, ['lion', 'giraffe_f'], 'full', 0.6)
    F(L, t + 7.8, 'innocent', 'open', 'up', 'sweat', 1.6)
    S(s, t + 7.8, ['lion'], 'close')
    # Owl the host
    O.talk(t + 9.6, t + 12.0)
    O.gesture(t + 12.0, t + 13.4, 'point', at='hippo', hand='R')
    F(O, t + 9.6, 'grin', 'happy', 'up')
    s.prop('trophy', t, t + 82.0, 1.4, 12.75, 0.6, scale=2.0)
    S(s, t + 9.6, ['owl'], 'medium')
    # contestant 1: Hippo
    H.walk(t + 12.4, t + 14.6, (1.4, 12.2))
    H.rise(t + 14.4, t + 14.8, 0.0, 0.6)
    H.walk(t + 14.8, t + 15.4, (0.6, 12.6))
    S(s, t + 12.6, ['hippo'], 'full', 0.5)
    H.squash(t + 15.8, 1.12, 0.9)
    H.gesture(t + 16.6, t + 18.0, 'arms_up')
    F(H, t + 16.6, 'wow', 'closed', 'angry')
    s.sfx(t + 16.6, 'rumble', 1.1)
    s.sfx(t + 16.7, 'ooh', 0.9)
    S(s, t + 16.4, ['hippo'], 'close')
    s.crowd_react(t + 18.2, t + 20.0, 'clap', 'hippo')
    s.sfx(t + 18.2, 'cheer', 0.7)
    F(H, t + 18.4, 'grin', 'happy', 'up')
    S(s, t + 18.4, ['hippo'], 'medium')
    H.walk(t + 19.6, t + 20.4, (1.8, 12.6))
    H.rise(t + 20.4, t + 20.8, 0.6, 0.0)
    H.walk(t + 20.8, t + 22.4, (6.0, 11.0))
    # contestant 2: Elephant trumpets
    E.walk(t + 20.0, t + 22.6, (-1.6, 10.6), (-1.6, 12.2))
    E.rise(t + 22.6, t + 23.0, 0.0, 0.6)
    E.walk(t + 23.0, t + 23.6, (0.2, 12.6))
    S(s, t + 21.0, ['elephant'], 'full', 0.4)
    E.gesture(t + 24.2, t + 26.0, 'cheer')
    F(E, t + 24.2, 'wow', 'closed', 'up')
    s.sfx(t + 24.2, 'ooh', 1.2)
    s.sfx(t + 24.3, 'whoosh_up', 0.8)
    S(s, t + 24.2, ['elephant'], 'close')
    s.crowd_react(t + 26.2, t + 28.0, 'clap', 'elephant')
    s.sfx(t + 26.2, 'cheer', 0.8)
    E.walk(t + 27.4, t + 28.0, (-1.8, 12.6))
    E.rise(t + 28.0, t + 28.4, 0.6, 0.0)
    E.walk(t + 28.4, t + 30.4, (-1.8, 10.6), (-6.8, 10.6))
    S(s, t + 27.0, ['owl'], 'medium')
    # Meeko holds the rope of the big lantern balloon (helper job)
    M.walk(t + 13.0, t + 15.0, (4.4, 11.0))
    M.hold(t + 15.0, t + 66.0, 'rope', 'R')
    M.gesture(t + 15.4, t + 30.0, 'hold_up', hand='R')
    s.prop('lantern_balloon', t, t + 15.4, 4.65, 10.97, 0.95, scale=1.0)
    s.on_actor('lantern_balloon', t + 15.4, t + 66.0, M, dh=0.95, dx=0.25, scale=1.0)
    F(M, t + 15.4, 'grin', 'happy', 'up')
    S(s, t + 28.4, ['meerkat'], 'full')
    # Lion's turn!
    O.gesture(t + 30.2, t + 31.8, 'point', at='lion', hand='L')
    O.talk(t + 30.2, t + 31.8)
    s.sfx(t + 30.4, 'drumroll', 0.9)
    S(s, t + 30.2, ['owl'], 'close')
    s.crowd_react(t + 31.0, t + 33.0, 'look', 'lion')
    L.walk(t + 31.4, t + 34.4, (-1.4, 11.6), (-0.6, 12.2))
    L.rise(t + 34.2, t + 34.6, 0.0, 0.6)
    L.walk(t + 34.6, t + 35.2, (-0.4, 12.6))
    F(L, t + 31.4, 'flat', 'open', 'angry')
    S(s, t + 31.4, ['lion'], 'full', 0.5)
    L.squash(t + 36.0, 1.1, 1.0)
    F(L, t + 36.0, 'o', 'closed', 'angry')
    S(s, t + 36.0, ['lion'], 'close')
    # ...GUST! the lantern balloon tears loose with Meeko on its rope
    s.music(t + 37.2, 'tension')
    for k in range(4):
        s.sfx(t + 37.2 + k * 0.7, 'whoosh', 1.2)
    s.crowd_react(t + 37.4, t + 40.0, 'gasp', 'meerkat')
    s.sfx(t + 38.0, 'creak', 1.0)
    s.sfx(t + 38.6, 'pop', 1.0)
    M.rise(t + 38.6, t + 43.6, 0.0, 4.2)
    M.walk(t + 38.6, t + 50.0, (3.6, 11.2), (2.2, 11.0))
    M.gesture(t + 38.6, t + 58.0, 'hold_up', hand='R')
    M.mode(t + 39.4, t + 58.0, 'tremble')
    F(M, t + 38.8, 'wavy', 'wide', 'up', 'sweat', 4.0)
    s.shot_rect(t + 38.4, -1.0, 8.0, 11.0, -0.4, 7.8)
    S(s, t + 41.0, ['meerkat'], 'medium')
    F(L, t + 41.8, 'wow', 'wide', 'up', '!', 1.0)
    S(s, t + 41.8, ['lion'], 'close')
    # Giraffe stretches as far as she can... not enough
    G.run(t + 40.0, t + 44.6, (-2.0, 9.6), (2.0, 10.8))
    S(s, t + 42.8, ['giraffe_f'], 'full', 0.4)
    neck(G, t + 44.8, t + 62.0, ext=0.5, dx=0.1)
    G.look_at(t + 44.8, t + 62.0, 'meerkat')
    F(G, t + 45.0, 'grin', 'angry', 'angry', 'sweat', 1.6)
    s.shot_rect(t + 44.8, -1.4, 6.0, 11.0, -0.4, 7.6)
    # Lion runs, jumps onto Giraffe's back and grabs the rope
    L.walk(t + 43.0, t + 43.6, (-0.4, 12.0))
    L.rise(t + 43.6, t + 44.0, 0.6, 0.0)
    L.run(t + 44.0, t + 46.4, (1.6, 10.6))
    s.sfx(t + 44.0, 'whoosh', 0.9)
    L.jump(t + 46.6, 0.8, 0.5)
    L.carried_by(t + 47.0, t + 63.0, G, dx=0.0, dD=-0.08, h=2.1)
    s.sfx(t + 47.2, 'thump', 0.7)
    S(s, t + 46.4, ['lion', 'giraffe_f'], 'full')
    L.gesture(t + 48.0, t + 50.0, 'reach', at='meerkat', hand='R')
    F(L, t + 48.0, 'grin', 'angry', 'angry')
    s.sfx(t + 49.6, 'pop', 0.9)
    s.shot_rect(t + 48.0, -0.6, 5.0, 10.8, 1.0, 6.6)
    # PULL... with all his strength... ROOOAAARRR!
    L.gesture(t + 50.0, t + 55.6, 'hold_up', hand='R')
    L.mode(t + 50.4, t + 53.6, 'tremble')
    F(L, t + 50.4, 'grin', 'closed', 'angry', 'sweat', 2.6)
    S(s, t + 50.4, ['lion'], 'close')
    s.music(t + 53.4, 'none')
    tR = t + 54.0
    s.sfx(tR, 'roar', 1.6)
    s.sfx(tR + 0.05, 'rumble', 1.0)
    L.sp.setdefault('mane_puff', []).append((tR, tR + 2.4))
    L.squash(tR, 1.15, 0.8)
    F(L, tR, 'wow', 'angry', 'angry')
    s.shake(tR, 18, 1.4)
    S(s, tR, ['lion'], 'close')
    # party hats fly everywhere
    for i, e in enumerate(crowd):
        x0, D0, _ = e.world_pos(tR)
        s.spin_drop('party_hat', tR + 0.2, tR + 1.6, (x0, D0, e.sp['H']), (x0 + 1.5 + i * 0.4, D0 - 0.3, 0.02), arc=2.2,
                    scale=1.6, turns=2, stay=30.0, var=i)
    s.crowd_react(tR + 0.2, tR + 3.0, 'surprise', 'lion')
    s.shot_rect(tR + 1.2, -6.0, 6.0, 10.6, -0.4, 6.4)
    O.fall(tR + 0.4, 1.8)
    S(s, tR + 2.8, ['owl'], 'close')
    # Meeko is pulled down safely
    M.rise(t + 55.6, t + 59.6, 4.2, 2.6)
    s.shot_rect(t + 56.6, -0.6, 5.0, 10.8, 1.0, 6.6, move=1.0)
    M.carried_by(t + 59.6, t + 63.0, L, dx=0.25, dD=-0.06, h=0.6)
    M.gesture(t + 59.6, t + 63.0, 'hug')
    L.gesture(t + 59.6, t + 63.0, 'carry')
    F(M, t + 59.8, 'cry', 'happy', 'up', 'heart', 1.6)
    s.sfx(t + 59.8, 'aww', 0.9)
    S(s, t + 59.6, ['lion', 'meerkat'], 'medium')
    # the empty lantern balloon floats away into the stars
    s.drop('lantern_balloon', t + 66.0, t + 74.0, (3.25, 10.17, 0.95), (8.0, 30.0, 18.0), arc=1e-9, scale=1.0)
    s.music(t + 63.2, 'victory')
    s.crowd_react(t + 63.2, t + 66.0, 'cheer', 'lion')
    s.sfx(t + 63.2, 'cheer', 1.2)
    L.teleport(t + 63.0, 2.2, 10.7)
    M.teleport(t + 63.0, 2.6, 10.6)
    L.leap(t + 63.0, t + 63.8, (1.6, 10.2), height=0.6)
    L.rise(t + 63.0, t + 63.8, 2.1, 0.0)
    M.leap(t + 63.0, t + 63.8, (3.0, 10.2), height=0.6)
    M.rise(t + 63.0, t + 63.8, 0.6, 0.0)
    s.sfx(t + 63.8, 'thump', 0.8)
    S(s, t + 63.0, ['lion', 'meerkat', 'giraffe_f'], 'full')
    s.shot_rect(t + 65.0, -8.0, 12.0, 20.0, -0.4, 12.0)
    for a in (L, M, G):
        a.look_at(t + 65.0, t + 68.0, (8.0, 30.0, 18.0))
        F(a, t + 65.2, 'smile', 'happy', 'up')
    # the trophy: "loudest roar"
    O.walk(t + 68.0, t + 68.4, (-0.6, 12.6))
    O.hold(t + 68.4, t + 71.4, 'trophy', 'R')
    O.rise(t + 69.0, t + 70.0, 0.6, 1.4)
    O.walk(t + 69.0, t + 70.4, (1.4, 10.6))
    O.gesture(t + 69.0, t + 70.4, 'flap')
    O.rise(t + 70.4, t + 70.8, 1.4, 0.0)
    O.gesture(t + 70.8, t + 71.6, 'offer', hand='R')
    s.sfx(t + 68.4, 'sparkle', 0.8)
    S(s, t + 68.4, ['owl'], 'full', 0.4)
    L.hold(t + 71.4, t + 122.0, 'trophy', 'R')
    L.gesture(t + 71.6, t + 73.4, 'hold_up', hand='R')
    F(L, t + 71.6, 'laugh', 'happy', 'up')
    s.sfx(t + 71.6, 'tada', 1.0)
    s.crowd_react(t + 71.6, t + 74.0, 'cheer', 'lion')
    S(s, t + 71.6, ['lion'], 'medium')
    # thank-you hug for Giraffe
    neck(G, t + 74.4, t + 77.6, ext=-1.2, dx=-0.6)
    L.walk(t + 73.6, t + 74.4, (1.4, 10.4))
    L.gesture(t + 74.6, t + 77.0, 'hug')
    F(L, t + 74.6, 'smile', 'happy', 'up', 'heart', 1.6)
    F(G, t + 74.8, 'smile', 'happy', 'up', 'heart', 1.6)
    s.sfx(t + 74.8, 'aww', 1.0)
    S(s, t + 74.4, ['lion', 'giraffe_f'], 'medium')
    # BIGGEST LAUGH: Giraffe cheers... "chee-chee"!
    s.music(t + 77.6, 'none')
    neck(G, t + 77.8, t + 80.4, ext=0.6)
    G.gesture(t + 77.8, t + 79.0, 'cheer')
    F(G, t + 77.8, 'wow', 'closed', 'up')
    s.sfx(t + 78.4, 'squeak', 1.3)
    S(s, t + 77.8, ['giraffe_f'], 'medium')
    F(G, t + 79.2, 'o', 'wide', 'up', '!', 1.2)
    G.gesture(t + 79.4, t + 81.0, 'cover_mouth')
    S(s, t + 79.2, ['giraffe_f'], 'close')
    for a in (L, M):
        F(a, t + 80.6, 'wow', 'wide', 'up')
    S(s, t + 80.6, ['lion', 'meerkat'], 'medium')
    meeko_laughs(s, M, t + 81.8)
    L.laugh(t + 82.2, t + 85.0)
    F(L, t + 82.2, 'laugh', 'happy', 'up')
    s.sfx(t + 82.2, 'laugh', 1.1)
    s.crowd_react(t + 82.2, t + 86.0, 'laugh', 'giraffe_f')
    S(s, t + 82.0, ['lion', 'meerkat'], 'medium')
    s.sfx(t + 84.2, 'squeak', 1.0)
    G.laugh(t + 84.6, t + 87.0)
    F(G, t + 84.6, 'laugh', 'happy', 'up')
    S(s, t + 84.2, ['giraffe_f'], 'close')
    # big dance party
    s.music(t + 87.6, 'dance')
    for a, st in ((L, 'bounce'), (G, 'twist'), (M, 'robot'), (O, 'hop'), (H, 'arms'), (E, 'bounce'), (Z, 'spin')):
        a.dance(t + 87.6, t + 112.0, st)
    neck(G, t + 87.6, t + 112.0, sway=0.35)
    for a in (H, E, Z):
        a.walk(t + 86.0, t + 87.4, (a.world_pos(t + 86.0)[0] * 0.7, 10.4))
    O.walk(t + 86.0, t + 87.4, (-1.6, 10.2))
    shots = [(87.6, ['lion', 'giraffe_f'], 'medium'), (90.0, ['meerkat'], 'close'), (92.2, 'rect'), (94.6, ['hippo', 'elephant'], 'medium'),
             (97.0, ['giraffe_f'], 'medium'), (99.2, ['owl', 'zebra'], 'medium'), (101.4, ['lion'], 'close'),
             (103.6, ['meerkat', 'giraffe_f'], 'full'), (106.0, 'rect'), (108.4, ['lion', 'meerkat'], 'medium'), (110.2, ['giraffe_f'], 'close')]
    for sh in shots:
        if sh[1] == 'rect':
            s.shot_rect(t + sh[0], -7.0, 7.0, 10.6, -0.4, 5.6, move=0.8)
        else:
            S(s, t + sh[0], sh[1], sh[2], 0.6)
    for k in range(6):
        s.sfx(t + 88.0 + k * 4.0, 'whoosh', 0.5)
    s.sfx(t + 106.4, 'squeak', 0.9)
    s.sfx(t + 106.9, 'small_roar', 0.9)
    s.crowd_react(t + 106.4, t + 108.6, 'laugh', 'giraffe_f')
    # The End
    tE = t + 112.0
    s.music(tE, 'happy', 0.8)
    for a in (L, G, M, O):
        a.gesture(tE, tE + 18.0, 'wave_both')
        F(a, tE, 'grin', 'happy', 'up')
    s.shot_rect(tE, -5.0, 5.4, 10.4, -0.4, 5.0, move=0.8)
    s.end_card(tE + 0.6, tE + 17.6, 'The End', 'True strength is a good friend by your side!')
    s.fade(tE + 16.8, 1.2, 'out')
    return tE + 18.0


# ============================================================================= build
def build():
    s = Story('The Lion Who Lost His Roar', duration=TEND, seed=88, bpm=112)
    savanna(s, TA)
    sunflower_field(s, TB)
    windmill_hills(s, TC)
    owl_clinic(s, TO)
    river(s, TDD)
    L = s.add('lion', x=-1.0, D=8.2, turn=-0.3)
    G = s.add('giraffe_f', x=-12.0, D=9.0)
    M = s.add('meerkat', x=7.0, D=8.4)
    O = s.add('owl', x=0.6, D=9.6)
    H = s.add('hippo', x=6.6, D=10.2)
    E = s.add('elephant', x=-6.6, D=10.6)
    Z = s.add('zebra', x=-10.0, D=10.4)
    O.hide(0, TO)
    H.hide(0, TEND)
    E.hide(0, TEND)
    Z.hide(0, TA + 15.0)
    Z.hide(TA + 27.0, TEND)
    O.hide(TDD, TEND)

    part_a(s, L, G, M, O, H, E, Z)
    part_b(s, L, G, M, O, H, E, Z)
    part_c(s, L, G, M, O, H, E, Z)
    part_o(s, L, G, M, O, H, E, Z)
    tE = part_d(s, L, G, M, O, H, E, Z)
    sunset_meadow(s, tE)
    tF = part_e(s, L, G, M, O, H, E, Z, tE)
    festival(s, tF)
    # festival cast becomes visible (re-hide windows set above are trimmed here)
    for a in (H, E, Z, O):
        a.hidden = [(a0, min(a1, tF)) for (a0, a1) in a.hidden if a0 < tF]
    end = part_f(s, L, G, M, O, H, E, Z, tF)
    s.duration = end
    s.thumbnail(TA + 13.0, 'NO ROAR?!', 'The Lion Who Lost His Roar', rect=(-2.6, 3.2, 8.3, -0.2, 2.6),
                faces={'lion': dict(mouth='wow', eyes='wide', brows='up'),
                       'meerkat': dict(mouth='laugh', eyes='happy', brows='up')})
    return s
