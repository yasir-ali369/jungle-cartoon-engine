"""EP020 - Tito Can't Hide!  (~8:34)   HIDE & SEEK KIT

Cast: TWO giraffes as the main characters - Tito (giraffe, red bow tie: big, clumsy, can never hide) and his sister Gigi
(giraffe_f, flower: clever, graceful). Supporting cast (all new for the last 8 episodes): Felix Fox (the Cup referee /
seeker), Ziggy Zebra (stripes champion), Hilda Hippo (hides under water), Meeko Meerkat (pops out of holes), Chiku (tiny
baby monkey who loves hiding HIGH up), Tolu Parrot (thinks every giraffe head is a tree - running gag).

HOOK (0:00-1:04) - starts ON THE ROOF of the giraffes' tall jungle cabin: Gigi counts, Tito tries to hide behind the chimney
(neck sticks out) - CUCKOO, found! - then behind the tiny flower pot - CUCKOO. Tolu lands on his head and drops a flyer: the
HIDE & SEEK CUP, today at sunset (goal picture). Flash-forward: Tito disguised as a tree at sunset, the seeker walks right past.
Tito dashes DOWN THE STAIRS - BONK into the flower arch, ducks, tumbles off the last step; Gigi ducks gracefully. At the
bottom Felix Fox laughs: giraffes behind a notice board still stick out. One day to learn how to hide!
ZEBRA FARM: Ziggy vanishes against a striped fence; the giraffes fail behind a haystack, INSIDE a haystack (hay hat) and in the
corn field (two heads gliding over the corn like periscopes); Tolu lands on Tito's head again.
HIPPO POND: Hilda hides under water (only ears + eyes); the giraffes wade in and duck... a frog sits on Tito's head, a lily pad
hat; they lie down - Tolu thinks Tito's back is an island.
MEERKAT SAVANNA: Meeko pops out of holes everywhere (head bonk), termite mounds are too short, Tito's hoof gets stuck in a
hole - tug - pile-up. Tito gives up, sad.
PALM GROVE: sitting still and sad, a bird and a butterfly land on him - they think he's a TREE! IDEA. Leaf disguises; tiny
Chiku climbs 'palm tree' Tito, Tito giggles, Chiku slides down his neck - wheee. Chiku wants to hide HIGH up in the Cup.
THE CUP AT SUNSET: Felix finds Meeko, Hilda (bubbles) and Ziggy (tail swish); he leans on tree-Tito, Tolu lands on his head -
perfect disguise, Felix walks past twice. They're winning... CREAK: Chiku's thin branch bends far out of reach of everyone.
DUSK: Tito throws away his disguise (CUCKOO - found!) to reach Chiku: neck stretch, Chiku hops on, the giraffe 'elevator'
brings him down. Felix gives the Cup to the giraffes anyway.
NIGHT PARTY ON THE ROOF: up the stairs - this time Tito ducks under the arch and Gigi bonks; dance; Chiku counts... Tito hides
behind the chimney again - CUCKOO - everybody laughs.
Moral: Helping a friend is the real win!
"""
import math
from engine import *
from engine.canvas import lerp, clamp
from engine.hideworld import stair_points, branch_tip, HOUSE_ROOF

TA = 0.0            # roof of the giraffe house (hook)
TFL = 19.6          # flash-forward (sunset disguise)
TA2 = 22.8          # back on the roof -> down the stairs -> Felix at the bottom
TB = 64.0           # zebra farm
TC = 128.0          # hippo pond
TD = 186.0          # meerkat savanna
TE = 246.0          # palm grove by the river (idea + Chiku)
TF = 310.0          # THE CUP at sunset
TG = 400.0          # dusk: the rescue
TH = 448.0          # night party at the giraffe house
TEND = 505.0
END = TEND + 6.0 + 3.0

HX, HD = 0.0, 10.0            # giraffe house position
RD = HD - 0.15                # standing depth on the roof
SD = HD - 0.32                # standing depth on the stairs
ROOF = HOUSE_ROOF
HOUSE = dict(x=HX)
TREE = dict(x=9.0, D=11.6, bh=4.9, bl=2.6, dir=1)     # the tall tree at the Cup (Chiku's branch)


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


def neck(g, t0, t1, ext=0.0, dx=0.0, sway=0.0):
    g.sp.setdefault('neckfx', []).append((t0, t1, ext, dx, sway))


def head_pt(g, t):
    """world (x, D, h) of the TOP of a giraffe's head (follows neck stretches)"""
    x, D, h = g.world_pos(t)
    sp = g.sp
    ext, ndx = 0.0, 0.0
    for (a0, a1, e_, d_, sw) in sp.get('neckfx', ()):
        if a0 <= t < a1:
            u = min(1.0, (t - a0) / 0.45, (a1 - t) / 0.45)
            u = u * u * (3 - 2 * u)
            ext += e_ * u
            ndx += d_ * u
    m = None
    for md in g.modes:
        if md[0] <= t < md[1]:
            m = md[2]
    low = 0.0
    if m == 'swim':
        low = -(0.04 if g.kind == 'giraffe' else 0.12) * sp['H']
    elif m in ('sit', 'sleep'):
        low = -0.9 * sp['leg']
    return x + ndx, D, h + sp['H'] - 0.08 + ext + low


def hat(s, kind, t0, t1, g, var=0, scale=1.0, dh=-0.1, dx=0.0, dD=-0.03):
    """an item sitting on a giraffe's head (disguise crown, hay, frog, flower) - follows the neck"""
    def f(t, g=g):
        x, D, h = head_pt(g, t)
        return x + dx, D + dD, h + dh
    s.props.append((t0, t1, kind, f, scale, var))
    s._follow = getattr(s, '_follow', set())
    s._follow.add(id(s.props[-1]))


def perch(a, t0, t1, host, dD=-0.08, dh=0.0, dx=0.0, smooth=True):
    """a sits / stands on top of a giraffe's head (Tolu, Chiku)"""
    a.attach.append((t0, t1, host, (lambda t, host=host, dx=dx: head_pt(host, t)[0] - host.world_pos(t)[0] + dx), dD,
                     (lambda t, host=host, dh=dh: head_pt(host, t)[2] - host.world_pos(t)[2] + dh), smooth))
    a.no_shadow(t0, t1)


def leave_head(a, t, host, dx=0.0, dh=0.0):
    x, D, h = head_pt(host, t)
    a.teleport(t, x + dx, D - 0.08)
    a.rise(t, t + 0.01, h + dh, h + dh)


def found(s, seeker, t, at=None, hand=None):
    """the 'FOUND YOU!' moment: the seeker points + the CUCKOO call (signature sound)"""
    kw = dict(at=at) if at is not None else {}
    if hand:
        kw['hand'] = hand
    seeker.gesture(t, t + 1.4, 'point', **kw)
    F(seeker, t, 'grin', 'wide', 'up', '!', 0.9)
    s.sfx(t + 0.05, 'cuckoo', 0.95)


def stairs_down(s, a, t0, step, i0=0, i1=None, D=SD):
    """walk down the giraffe-house stairs tread by tread (i0..i1 = tread indices of stair_points); returns end time"""
    pts = stair_points(HOUSE)
    i1 = len(pts) - 1 if i1 is None else i1
    t = t0
    for i in range(i0 + 1, i1 + 1):
        (x0, h0), (x1, h1) = pts[i - 1], pts[i]
        a.walk(t, t + step, (x1, D))
        a.rise(t + step * 0.25, t + step * 0.85, h0, h1)
        s.sfx(t + step * 0.8, 'stair', 0.55)
        t += step
    return t


def stairs_up(s, a, t0, step, i0=None, i1=0, D=SD):
    pts = stair_points(HOUSE)
    i0 = len(pts) - 1 if i0 is None else i0
    t = t0
    for i in range(i0 - 1, i1 - 1, -1):
        (x0, h0), (x1, h1) = pts[i + 1], pts[i]
        a.walk(t, t + step, (x1, D))
        a.rise(t, t + step * 0.6, h0, h1)
        s.sfx(t + step * 0.5, 'stair', 0.5)
        t += step
    return t


def fly(a, t0, t1, frm, to, flaps=True):
    """Tolu flies: from (x, D, h) to (x, D, h)"""
    a.teleport(t0, frm[0], frm[1])
    a.slide(t0, t1, (to[0], to[1]))
    a.rise(t0, t1, frm[2], to[2])
    if flaps:
        a.gesture(t0, t1, 'flap')
    a.no_shadow(t0, t1)


def pop_up(s, M, t, x, D, sound=True):
    """Meeko pops out of a hole"""
    place(M, t, x, D)
    M.jump(t + 0.02, 0.4, 0.4)
    M.squash(t + 0.45, 0.8, 0.18)
    if sound:
        s.sfx(t, 'bloop', 0.85)


def pop_down(s, M, t, until):
    M.jump(t, 0.25, 0.25)
    M.hide(t + 0.25, until)
    s.sfx(t + 0.1, 'pop', 0.6)


def wet(a, t0, t1):
    a.ok_water = getattr(a, 'ok_water', []) + [(t0, t1)]


def music(s, t, mood, **kw):
    s.music(t, mood, **kw)


# ============================================================================= locations
def house_scene(s, t0, sky='day', seed=2001, party=False):
    lit = sky != 'day'
    loc = s.location(t0, name='giraffe house ' + sky, sky=sky, ground='grass', seed=seed, mountains='green',
                     fireflies=False)
    loc.add('giraffe_house', x=HX, D=HD, lit=lit, party=party, smoke=False)
    loc.add('cabin', x=-11.5, D=17.0, scale=0.8, lit=lit, smoke=not lit)
    loc.add('cabin', x=15.5, D=18.0, scale=0.7, roof=(60, 110, 170), lit=lit, smoke=not lit)
    loc.add('tree', x=-6.4, D=12.4, scale=1.2)
    loc.add('path', points=[(6.8, 9.4), (10.0, 8.6), (16.0, 8.0), (22.0, 7.6)], width=1.6)
    loc.add('bush', x=-4.4, D=8.6, h=0.9, wide=1.4)
    loc.add('flowers', x=-2.4, D=7.6, n=8, w=2.4)
    loc.add('fence', x0=-9.0, x1=-4.0, D=10.6)
    if not party:
        loc.add('cup_board', x=13.0, D=9.2)
        loc.add('bush', x=17.6, D=8.8, h=1.0, wide=1.5)
    else:
        loc.add('lights', points=[(5.6, 8.2), (9.0, 8.4), (12.4, 8.2), (15.8, 8.4)], glow=0.3)
        loc.add('campfire', x=11.0, D=7.0)
    loc.scatter_grass(70, avoid=[(HX, HD, 2.8), (4.6, 9.6, 2.4), (13.0, 9.2, 1.2)])
    return loc


def flash_scene(s, t0, seed=2002):
    loc = s.location(t0, name='flash cup field', sky='sunset', ground='savanna', seed=seed, mountains='green')
    loc.add('acacia', x=-4.2, D=12.0, scale=1.1)
    loc.add('acacia', x=5.2, D=12.4, scale=1.0)
    loc.add('tall_grass', x=0.0, D=8.0, scale=0.7)
    return loc


def farm_scene(s, t0, seed=2003):
    loc = s.location(t0, name='zebra farm', sky='day', ground='grass', seed=seed, mountains='green')
    loc.add('stripe_fence', x0=-8.5, x1=1.0, D=10.6)
    loc.add('haystack', x=4.2, D=9.4, burst=TB + 30.2, shake=[(TB + 30.2, TB + 31.4)])
    loc.add('haystack', x=7.2, D=11.2, scale=0.9)
    loc.add('corn_rows', x0=10.5, x1=22.0, D=10.2, rows=3, h=2.5,
            shake=[(TB + 42.0, TB + 52.0, 10.5, 22.0)])
    loc.add('cabin', x=-14.0, D=18.0, scale=0.9, roof=(190, 50, 50))
    loc.add('tree', x=-11.0, D=13.0)
    loc.add('flowers', x=-4.0, D=8.2, n=8, w=2.6)
    loc.add('fence', x0=2.0, x1=9.0, D=13.4)
    loc.scatter_grass(60, avoid=[(4.2, 9.4, 1.4), (16.0, 10.8, 6.5)])
    return loc


def pond_scene(s, t0, seed=2004):
    loc = s.location(t0, name='hippo pond', sky='day', ground='jungle', seed=seed, mountains='rocky', far_style='pine')
    loc.add('pond', x=1.0, D=10.6, r=5.2, rd=1.8, lilies=7)
    loc.add('waterfall', x=-2.0, D=24.0)
    loc.add('reeds', x=-5.8, D=9.2)
    loc.add('reeds', x=6.6, D=9.4)
    loc.add('rock', x=-7.4, D=8.6, scale=1.0, moss=True)
    loc.add('banana_tree', x=9.4, D=11.4)
    loc.add('palm', x=-9.8, D=12.6)
    loc.add('flowers', x=-8.0, D=7.4, n=6, w=1.6)
    loc.scatter_grass(50, avoid=[(1.0, 10.6, 5.6)])
    return loc


HOLES = [(-3.0, 8.4), (2.2, 8.2), (6.4, 8.6), (-7.0, 8.8), (9.6, 8.4)]
MOUNDS = [(-5.0, 10.0, 1.0), (0.4, 10.4, 1.05), (4.6, 10.1, 0.95)]


def savanna_scene(s, t0, seed=2005):
    loc = s.location(t0, name='meerkat savanna', sky='day', ground='savanna', seed=seed, mountains='rocky')
    for (x, D, sc) in MOUNDS:
        loc.add('termite_mound', x=x, D=D, scale=sc)
    for (x, D) in HOLES:
        loc.add('meerkat_hole', x=x, D=D)
    loc.add('acacia', x=-10.4, D=13.6, scale=1.2)
    loc.add('acacia', x=11.6, D=14.4, scale=1.0)
    loc.add('tall_grass', x=-12.0, D=9.0, scale=0.8)
    loc.add('tall_grass', x=13.0, D=9.4, scale=0.8)
    loc.add('rock', x=8.6, D=11.4, scale=0.9)
    return loc


def palm_scene(s, t0, seed=2006):
    loc = s.location(t0, name='palm grove river', sky='day', ground='grass', seed=seed, mountains='green')
    loc.add('river', D0=12.4, D1=16.0, flow=0.8)
    loc.add('palm', x=-2.6, D=9.6, bend=-0.1, coconuts=3)
    loc.add('palm', x=3.8, D=10.4, bend=0.12, coconuts=2)
    loc.add('palm', x=-8.0, D=10.8)
    loc.add('banana_tree', x=8.4, D=10.0)
    loc.add('bush', x=6.2, D=8.4, h=1.2, wide=1.6, flowers=True)
    loc.add('rock', x=-5.6, D=8.2, scale=0.8)
    loc.add('flowers', x=0.6, D=7.2, n=7, w=2.2)
    loc.scatter_grass(50, avoid=[(0, 9.0, 2.0)])
    return loc


ACACIAS = [(-1.6, 10.6, 1.05), (2.2, 10.9, 1.0), (5.4, 10.5, 1.1)]
TSPOT = (0.3, 10.15)       # Tito's tree spot (between acacias)
GSPOT = (3.8, 10.25)       # Gigi's tree spot


def cup_scene(s, t0, sky='sunset', seed=2007):
    night = sky == 'night'
    loc = s.location(t0, name='the cup ' + sky, sky=sky, ground='savanna', seed=seed, mountains='green', fireflies=False)
    loc.add('cup_board', x=-8.0, D=8.6, names='TODAY!')
    for (x, D, sc) in ACACIAS:
        loc.add('acacia', x=x, D=D, scale=sc, night=night)
    loc.add('tall_tree', x=TREE['x'], D=TREE['D'], bh=TREE['bh'], bl=TREE['bl'], dir=1,
            bend=[(TF + 72.0, TG + 14.0)])
    loc.add('stripe_fence', x0=-17.0, x1=-11.6, D=11.0)
    loc.add('pond', x=-12.6, D=8.4, r=2.3, rd=0.75, lilies=3)
    loc.add('termite_mound', x=15.0, D=10.0, scale=0.9)
    loc.add('meerkat_hole', x=13.6, D=8.6)
    loc.add('cabin', x=-6.0, D=19.0, scale=0.8, lit=night)
    loc.add('cabin', x=20.0, D=19.0, scale=0.7, roof=(60, 110, 170), lit=night)
    loc.add('lights', points=[(-9.4, 7.2), (-6.2, 7.0), (-3.4, 7.2)], glow=0.3) if night else None
    loc.add('tall_grass', x=-3.0, D=7.0, scale=0.55)
    return loc


# ============================================================================= A: the roof (hook)
def part_a(s, T, G, P):
    t = TA
    house_scene(s, t)
    music(s, t, 'peekaboo', key=0)
    s.title_card(t + 0.4, t + 4.0, 'Jungle Tales', "Tito Can't Hide!")
    place(T, t, -0.2, RD, ROOF)
    place(G, t, 1.4, RD, ROOF)
    T.face(t, 0.0)
    G.face(t, -0.4)
    for a in (T, G):
        a.no_shadow(t, TA2 + 30.0)
    # shot 1: WHERE + WHO: two giraffes on the roof of their tall cabin - Gigi covers her eyes and counts
    R(s, t, -4.6, 5.0, RD, 2.6, 8.4)
    G.gesture(t + 0.3, t + 4.4, 'cover_eyes')
    F(G, t, 'grin', 'closed', 'up')
    for k in range(4):
        s.sfx(t + 0.6 + k * 0.9, 'count', 0.7)
    F(T, t + 0.4, 'wow', 'wide', 'up', 'sweat', 1.6)
    T.look_at(t + 0.6, t + 1.4, (-3.0, RD, 4.5))
    T.look_at(t + 1.4, t + 2.2, (4.0, RD, 4.5))
    # tiptoe behind the chimney (the chimney is tiny, the giraffe is NOT)
    T.tiptoe(t + 2.2, t + 3.6, (-1.6, HD + 0.3))
    T.face(t + 3.6, 0.0)
    F(T, t + 3.6, 'innocent', 'closed', 'up')
    S(s, t + 2.4, ['giraffe'], 'medium', move=0.6)
    s.sfx(t + 3.0, 'step_soft' if False else 'tick', 0.4)
    # Gigi opens her eyes: CUCKOO - found!
    G.face(t + 4.4, -0.8)
    F(G, t + 4.4, 'grin', 'open', 'up')
    R(s, t + 4.4, -4.2, 3.4, RD, 2.8, 8.2)
    found(s, G, t + 4.7, at='giraffe', hand='L')
    F(T, t + 5.0, 'wow', 'wide', 'up', '?', 0.8)
    T.gesture(t + 5.9, t + 7.0, 'facepalm')
    F(T, t + 5.9, 'frown', 'closed', 'sad')
    G.laugh(t + 5.8, t + 7.4)
    F(G, t + 5.8, 'laugh', 'happy', 'up')
    S(s, t + 6.0, ['giraffe'], 'close', dy=0.1)
    # round 2: behind the tiny flower pot
    T.walk(t + 7.2, t + 8.6, (1.9, HD + 0.25))
    G.walk(t + 7.2, t + 8.4, (-0.6, RD))
    G.face(t + 8.4, -0.6)
    G.gesture(t + 8.5, t + 10.6, 'cover_eyes')
    for k in range(2):
        s.sfx(t + 8.7 + k * 0.9, 'count', 0.7)
    T.face(t + 8.6, 0.0)
    T.mode(t + 8.8, t + 11.6, 'sit')
    T.hold(t + 8.8, t + 11.8, 'flower', 'L')
    T.hold(t + 8.8, t + 11.8, 'flower', 'R')
    T.gesture(t + 8.8, t + 11.6, 'cover_eyes')
    F(T, t + 8.8, 'innocent', 'closed', 'up')
    R(s, t + 8.6, -2.4, 4.6, RD, 2.8, 7.4)
    G.face(t + 10.6, 0.8)
    found(s, G, t + 10.8, at='giraffe')
    T.gesture(t + 11.6, t + 12.4, 'shrug')
    F(T, t + 11.6, 'flat', 'open', 'sad')
    S(s, t + 11.2, ['giraffe'], 'medium')
    # Tolu the parrot flies in, lands on Tito's head (a tree?!) and drops a flyer into his hooves
    music(s, t + 12.2, 'peekaboo', lead='ocarina', drums='snaps', key=3)
    fly(P, t + 12.0, t + 13.6, (9.0, RD, 7.5), (2.0, RD - 0.1, 7.0))
    P.hold(t + 12.0, t + 14.2, 'flyer', 'R')
    perch(P, t + 13.6, t + 17.6, T)
    s.sfx(t + 12.4, 'squawk', 0.7)
    s.sfx(t + 13.7, 'flutter', 0.6)
    F(T, t + 13.8, 'o', 'wide', 'up', '!', 0.8)
    T.look_at(t + 13.0, t + 16.0, 'parrot')
    R(s, t + 12.6, -1.0, 5.6, RD, 3.0, 7.6, move=0.8)
    s.drop('flyer', t + 14.2, t + 14.9, (2.0, RD - 0.2, 6.6), (2.1, RD - 0.2, 5.0), scale=1.4)
    s.sfx(t + 14.3, 'whoosh_down', 0.6)
    T.hold(t + 14.9, t + 19.4, 'flyer', 'R')
    T.gesture(t + 14.9, t + 19.4, 'hold_up')
    # the GOAL as a picture: the flyer - HIDE & SEEK CUP - TODAY AT SUNSET
    s.sfx(t + 15.2, 'ding', 0.9)
    S(s, t + 15.0, ['giraffe'], 'close', dy=-0.25, zoom=1.15)
    F(T, t + 15.4, 'grin', 'heart', 'up', 'sparkle', 1.4)
    G.walk(t + 15.0, t + 16.2, (0.4, RD))
    F(G, t + 16.4, 'grin', 'wide', 'up', '!', 1.0)
    G.gesture(t + 16.6, t + 18.2, 'cheer')
    S(s, t + 17.0, ['giraffe', 'giraffe_f'], 'medium')
    fly(P, t + 17.6, t + 19.4, (2.0, RD - 0.1, 7.0), (-6.0, RD, 8.6))
    s.sfx(t + 17.7, 'flutter', 0.6)
    P.hide(t + 19.4, TB + 46.0)
    dip(s, TFL)


def part_flash(s, T, X, G):
    t = TFL
    flash_scene(s, t)
    music(s, t, 'tension', lead='ocarina', drums='snaps', key=-1)
    place(T, t, 0.4, 10.1)
    T.face(t, 0.0)
    hat(s, 'leaf_crown', t, TA2, T, scale=1.1, var=0)
    T.hold(t, TA2, 'twig_arms', 'L')
    T.hold(t, TA2, 'twig_arms', 'R')
    T.gesture(t, TA2, 'arms_up')
    F(T, t, 'innocent', 'closed', 'up')
    place(X, t, -4.0, 8.4)
    X.unhide = None
    X.tiptoe(t, t + 3.0, (4.6, 8.6))
    F(X, t, 'flat', 'open', 'sly', '?', 1.2)
    X.look_at(t + 0.6, t + 2.4, (0.4, 10.1, 3.0))
    s.sfx(t + 0.4, 'sneak' if False else 'tick', 0.4)
    R(s, t, -4.0, 5.2, 9.2, -0.4, 4.4)
    dip(s, TA2)


def part_a2(s, T, G, X):
    t = TA2
    house_scene(s, t, seed=2010)
    # back on the roof: Tito dashes to the stairs
    music(s, t, 'chase', lead='uke', drums='skiffle', key=2, bpm=-6)
    place(T, t, 0.4, RD, ROOF)
    place(G, t, -0.8, RD, ROOF)
    T.hold(t, t + 12.0, 'flyer', 'L')
    T.walk(t, t + 0.9, (2.0, SD))
    F(T, t, 'grin', 'wide', 'up')
    G.gesture(t + 0.6, t + 2.0, 'stop')
    F(G, t + 0.6, 'o', 'wide', 'up', '!', 1.0)
    R(s, t, -2.4, 7.6, SD, 1.8, 8.0)
    # fast down 3 treads... BONK into the flower arch
    te = stairs_down(s, T, t + 0.9, 0.36, 0, 3)
    s.sfx(te - 0.05, 'bonk', 1.0)
    s.shake(te, 1.0, 0.3)
    T.squash(te, 0.85, 0.25)
    F(T, te, 'wavy', 'dizzy', 'up')
    T.emote(te + 0.1, te + 1.6, 'stars')
    for k in range(5):
        s.drop('flower', te + 0.05 + k * 0.12, te + 0.7 + k * 0.12, (3.8 + k * 0.25, SD - 0.1, 4.9), (3.3 + k * 0.2, SD - 0.1, 1.1),
               scale=1.0)
    hat(s, 'flower', te + 0.6, TB, T, scale=1.3, dh=-0.05)
    S(s, te - 0.6, ['giraffe'], 'medium', dy=0.2)
    # rubs his head, ducks the long neck way down and creeps on...
    T.gesture(te + 0.6, te + 1.6, 'scratch')
    neck(T, te + 1.8, te + 5.8, -0.95, 0.35)
    F(T, te + 1.8, 'flat', 'open', 'up')
    te2 = stairs_down(s, T, te + 1.9, 0.5, 3, 8)
    # ...misses the last two steps: tumble - lands on his bottom on the grass
    pts = stair_points(HOUSE)
    T.walk(te2, te2 + 0.6, (pts[-1][0] + 0.3, SD - 0.2))
    T.rise(te2, te2 + 0.5, pts[8][1], 0.0)
    T.fall(te2 + 0.5, 1.6)
    s.sfx(te2 + 0.1, 'whoosh_down', 0.7)
    s.sfx(te2 + 0.55, 'thump', 1.0)
    s.shake(te2 + 0.55, 0.9, 0.3)
    R(s, te2 - 0.4, 1.0, 9.6, SD, -0.6, 4.6)
    # Gigi comes down elegantly - ducks under the arch with a smirk
    tg = stairs_down(s, G, te + 3.6, 0.42, 0, 3)
    neck(G, tg - 0.3, tg + 2.6, -0.8, 0.3)
    F(G, tg, 'smirk', 'happy', 'sly')
    tg2 = stairs_down(s, G, tg, 0.42, 3, len(pts) - 1)
    S(s, te2 + 2.2, ['giraffe_f'], 'full', move=0.6)
    T.no_shadow(0, 0)
    G.walk(tg2, tg2 + 0.8, (pts[-1][0] - 0.4, SD - 0.5))
    G.gesture(tg2 + 1.0, tg2 + 2.0, 'offer')
    F(T, tg2 + 0.6, 'smile', 'happy', 'up')
    T.walk(tg2 + 1.6, tg2 + 2.4, (pts[-1][0] + 0.8, SD - 0.6))
    S(s, tg2 + 1.0, ['giraffe', 'giraffe_f'], 'medium')
    # --- at the bottom: Felix Fox nails the Cup board on the path
    t = tg2 + 2.6           # ~ 35.6
    music(s, t, 'silly', lead='ocarina', drums='snaps', key=-3)
    place(X, TA2, 11.6, 8.4)
    X.face(t, -0.6)
    X.hold(t, t + 8.0, 'clipboard', 'L')
    T.walk(t, t + 1.8, (9.4, 8.6))
    G.walk(t + 0.3, t + 2.0, (7.8, 8.9))
    s.sfx(t + 0.2, 'knock', 0.6)
    s.sfx(t + 0.6, 'knock', 0.6)
    S(s, t, ['fox', 'giraffe'], 'full', move=0.8)
    # Felix looks UP... UP... UP at the giraffes - and bursts out laughing
    X.look_at(t + 2.0, t + 4.0, (9.4, 8.6, 3.4))
    F(X, t + 2.0, 'o', 'wide', 'up')
    R(s, t + 2.2, 8.4, 12.8, 8.5, -0.3, 4.2)
    X.laugh(t + 3.6, t + 5.4)
    F(X, t + 3.6, 'laugh', 'happy', 'up')
    s.sfx(t + 3.7, 'laugh', 0.6)
    X.gesture(t + 5.4, t + 6.6, 'point', at=(9.4, 8.6, 3.4))
    F(T, t + 4.0, 'frown', 'open', 'sad')
    # Felix shows how easy hiding is: one step behind the board - gone
    X.tiptoe(t + 6.6, t + 7.6, (14.2, 8.7), (14.2, 9.75), (13.0, 9.75))
    F(X, t + 7.6, 'smirk', 'happy', 'sly')
    S(s, t + 6.4, ['giraffe', 'fox'], 'full')
    s.sfx(t + 7.6, 'pop', 0.5)
    # the giraffes try the same: behind the board... their long necks stick out high above it
    T.walk(t + 8.6, t + 9.8, (12.6, 9.75))
    G.walk(t + 8.8, t + 10.0, (13.6, 9.85))
    for a in (T, G):
        a.face(t + 10.0, 0.0)
        F(a, t + 10.0, 'innocent', 'closed', 'up')
    X.walk(t + 8.6, t + 9.8, (14.2, 9.75), (14.2, 8.6), (11.2, 8.2))
    X.face(t + 9.8, 0.6)
    R(s, t + 9.0, 9.4, 16.2, 9.0, -0.4, 4.6)
    found(s, X, t + 10.6, at='giraffe')
    F(X, t + 11.8, 'laugh', 'happy', 'up')
    # he writes them in anyway... "TWO giraffes? Good luck!" - and shows the sun: only until sunset!
    X.gesture(t + 12.4, t + 14.0, 'pocket')
    s.sfx(t + 12.6, 'scratch', 0.6)
    T.walk(t + 12.0, t + 13.0, (11.4, 9.2))
    G.walk(t + 12.0, t + 13.2, (14.6, 9.85), (14.6, 9.0))
    X.gesture(t + 14.0, t + 15.6, 'point', at='up')
    R(s, t + 12.4, 8.6, 16.4, 9.0, -0.4, 4.6)
    s.caption(t + 14.2, t + 17.4, 'One day to learn how to hide!')
    F(T, t + 14.4, 'wow', 'wide', 'up', 'sweat', 1.4)
    # Gigi gets an idea: let's learn from the best hiders in the jungle!
    F(G, t + 16.0, 'grin', 'wide', 'up', 'idea', 1.3)
    s.sfx(t + 16.0, 'ding', 0.8)
    G.gesture(t + 16.6, t + 18.0, 'point', at='right')
    S(s, t + 15.8, ['giraffe_f', 'giraffe'], 'medium')
    G.skip(t + 18.0, TB - 0.6, (26.0, 8.4))
    T.walk(t + 18.6, TB - 0.6, (11.8, 8.3), (24.4, 8.4))
    F(T, t + 18.6, 'smile', 'open', 'up')
    S(s, t + 18.2, ['giraffe', 'giraffe_f'], 'full', move=1.6)
    X.hide(TB, TF)
    dip(s, TB)


# ============================================================================= B: zebra farm
def part_b(s, T, G, Z, P):
    t = TB
    farm_scene(s, t)
    music(s, t, 'funky', lead='uke', drums='snaps', key=1)
    place(T, t, -14.0, 8.4)
    place(G, t, -12.6, 8.8)
    place(Z, t, -3.2, 10.25)
    Z.face(t, 0.0)
    T.walk(t, t + 2.6, (-7.4, 8.6))
    G.walk(t, t + 2.6, (-5.6, 8.9))
    S(s, t, ['giraffe', 'giraffe_f'], 'full', move=1.4)
    # where is Ziggy? ...the zebra stands RIGHT in front of the striped fence - invisible!
    for a in (T, G):
        F(a, t + 2.8, 'flat', 'open', 'up', '?', 1.2)
    T.look_at(t + 2.8, t + 4.0, (-12.0, 9.0, 1.5))
    G.look_at(t + 2.8, t + 4.4, (6.0, 9.0, 1.5))
    R(s, t + 3.0, -8.4, 0.6, 10.0, -0.4, 3.4)
    F(Z, t + 4.4, 'smirk', 'happy', 'sly')
    R(s, t + 5.0, -4.6, -1.8, 10.25, 1.0, 2.4)            # close: only the blinking eyes give him away
    F(Z, t + 5.0, 'smirk', 'closed', 'sly')
    F(Z, t + 5.4, 'smirk', 'happy', 'sly')
    # Ziggy steps out: TA-DA! the giraffes jump
    Z.walk(t + 6.6, t + 7.4, (-3.4, 9.4))
    Z.gesture(t + 7.0, t + 8.4, 'wave_both')
    s.sfx(t + 7.0, 'pop', 0.8)
    for a in (T, G):
        a.jump(t + 7.1, 0.5, 0.5)
        F(a, t + 7.0, 'wow', 'wide', 'up', '!', 1.0)
    s.sfx(t + 7.2, 'boing', 0.6)
    R(s, t + 6.6, -9.0, 0.0, 9.6, -0.4, 4.2)
    # he shows the trick again: back to the fence - gone. The giraffes clap.
    Z.walk(t + 9.4, t + 10.2, (-3.2, 10.25))
    Z.face(t + 10.2, 0.0)
    F(Z, t + 10.4, 'smirk', 'closed', 'sly')
    for a in (T, G):
        a.gesture(t + 10.8, t + 12.4, 'clap')
        F(a, t + 10.8, 'grin', 'happy', 'up')
    s.sfx(t + 10.9, 'cheer', 0.5)
    S(s, t + 10.4, ['giraffe', 'giraffe_f', 'zebra'], 'full')
    # practice! Ziggy counts, the giraffes hide
    music(s, t + 12.6, 'sneaky', lead='ocarina', drums='skiffle', key=-2)
    Z.walk(t + 12.6, t + 13.6, (-5.4, 8.4))
    Z.face(t + 13.6, -1.0)
    Z.gesture(t + 13.8, t + 18.6, 'cover_eyes')
    for k in range(5):
        s.sfx(t + 14.0 + k * 0.9, 'count', 0.6)
    # Tito: 'I'll be a zebra too!' - stands proud in front of the stripes (bright yellow!)
    T.tiptoe(t + 13.2, t + 15.2, (-1.4, 10.2))
    T.face(t + 15.2, 0.0)
    F(T, t + 15.4, 'innocent', 'closed', 'up')
    # Gigi behind the haystack (her neck towers above it)
    G.tiptoe(t + 13.4, t + 16.0, (4.3, 9.95))
    G.face(t + 16.0, 0.0)
    F(G, t + 16.2, 'innocent', 'closed', 'up')
    S(s, t + 13.2, ['giraffe'], 'medium', move=1.0)
    R(s, t + 15.6, -3.4, 6.6, 9.8, -0.4, 4.4)
    Z.face(t + 18.6, 0.8)
    F(Z, t + 18.6, 'o', 'open', 'up')
    R(s, t + 18.8, -6.6, 1.6, 9.4, -0.4, 4.2)
    found(s, Z, t + 19.4, at='giraffe')
    F(T, t + 19.8, 'wow', 'wide', 'up')
    S(s, t + 21.0, ['giraffe_f'], 'medium')
    found(s, Z, t + 21.4, at='giraffe_f', hand='R')
    G.gesture(t + 22.6, t + 23.6, 'facepalm')
    F(G, t + 22.6, 'frown', 'closed', 'sad')
    # round 2: Tito dives INTO the haystack - POOF! - hay everywhere, his head comes out with a hay hairdo
    music(s, t + 24.4, 'carnival', lead='uke', drums='skiffle', key=0)
    Z.gesture(t + 24.4, t + 29.4, 'cover_eyes')
    for k in range(4):
        s.sfx(t + 24.6 + k * 0.9, 'count', 0.6)
    G.walk(t + 24.0, t + 26.6, (8.6, 9.4))
    T.sprint(t + 25.0, t + 29.0, (2.4, 10.1), (4.2, 9.95))
    F(T, t + 25.0, 'grin', 'wide', 'up')
    R(s, t + 25.0, -3.6, 7.0, 9.8, -0.4, 4.4, move=1.0)
    T.jump(t + 29.4, 0.6, 0.6)
    T.walk(t + 29.4, t + 30.2, (4.2, 9.9))
    s.sfx(t + 30.2, 'rustle', 1.0)
    s.sfx(t + 30.3, 'crunch', 0.6)
    s.shake(t + 30.2, 0.8, 0.3)
    hat(s, 'leaf_crown', t + 30.4, TB + 64.0, T, scale=1.2, var=2)
    neck(T, t + 30.2, t + 35.6, -0.3, 0.0)
    F(T, t + 30.6, 'innocent', 'closed', 'up')
    R(s, t + 29.8, 0.6, 8.0, 9.6, -0.4, 4.2)
    # Ziggy tiptoes over... the haystack wobbles... a big hay-hair head sticks out on top
    Z.face(t + 30.0, 0.8)
    Z.tiptoe(t + 31.4, t + 33.8, (1.8, 9.0))
    F(Z, t + 31.4, 'smirk', 'open', 'sly')
    S(s, t + 31.6, ['zebra', 'giraffe'], 'full')
    found(s, Z, t + 34.0, at='giraffe')
    F(T, t + 34.2, 'flat', 'open', 'sad')
    T.gesture(t + 35.0, t + 36.2, 'shrug')
    F(Z, t + 35.4, 'laugh', 'happy', 'up')
    Z.laugh(t + 35.4, t + 37.0)
    S(s, t + 35.0, ['giraffe'], 'close', dy=0.15)
    # round 3: the corn field! two heads glide over the corn like periscopes...
    music(s, t + 37.4, 'sneaky', lead='uke', drums='snaps', key=4)
    T.walk(t + 37.0, t + 41.0, (10.0, 10.0))
    G.walk(t + 37.4, t + 41.0, (13.0, 10.6))
    s.sfx(t + 38.0, 'rustle', 0.6)
    Z.gesture(t + 38.2, t + 41.6, 'cover_eyes')
    S(s, t + 37.4, ['giraffe', 'giraffe_f'], 'full', move=1.0)
    T.tiptoe(t + 41.0, t + 52.0, (14.0, 10.75), (18.0, 10.75), (15.0, 10.75))
    G.tiptoe(t + 41.4, t + 52.0, (17.0, 11.25), (13.0, 11.25), (19.0, 11.25))
    neck(T, t + 41.0, t + 52.4, -0.3, 0.0, 0.08)
    for k in range(6):
        s.sfx(t + 42.0 + k * 1.6, 'rustle', 0.5, pan=0.4)
    Z.walk(t + 42.0, t + 44.0, (9.0, 8.4))
    F(Z, t + 44.0, 'o', 'wide', 'up', '?', 1.2)
    Z.look_at(t + 44.0, t + 50.0, 'giraffe')
    R(s, t + 42.4, 8.0, 21.0, 10.4, -0.4, 5.0)
    R(s, t + 45.6, 11.0, 20.0, 10.6, 1.0, 4.8, move=2.4)
    # Tolu sees a 'moving tree' - lands on Tito's head (running gag)
    P.unhide = None
    fly(P, t + 46.0, t + 47.8, (24.0, 10.4, 7.0), (16.0, 10.6, 4.0))
    s.sfx(t + 46.4, 'squawk', 0.6)
    perch(P, t + 47.8, t + 54.0, T)
    F(P, t + 48.0, 'grin', 'happy', 'up', 'heart', 1.0)
    F(T, t + 48.2, 'wow', 'wide', 'up', '!', 0.8)
    T.look_at(t + 48.2, t + 50.0, 'parrot')
    s.sfx(t + 48.6, 'peck', 0.7)
    s.sfx(t + 49.0, 'peck', 0.7)
    S(s, t + 48.0, ['giraffe'], 'close', dy=0.1)
    found(s, Z, t + 51.0, at='giraffe')
    R(s, t + 50.6, 7.6, 20.0, 10.0, -0.4, 4.8)
    F(T, t + 51.6, 'frown', 'open', 'sad')
    F(G, t + 51.6, 'frown', 'open', 'sad')
    # Ziggy laughs so hard he falls over; Tolu flies off
    Z.fall(t + 52.4, 1.8)
    F(Z, t + 52.2, 'laugh', 'happy', 'up')
    s.sfx(t + 52.6, 'thump', 0.6)
    s.sfx(t + 52.8, 'laugh', 0.4)
    S(s, t + 52.4, ['zebra'], 'full')
    fly(P, t + 54.0, t + 56.0, (15.0, 10.6, 4.2), (25.0, 10.0, 8.0))
    P.hide(t + 56.0, TC + 30.0)
    # out of the corn, sad... Ziggy waves: good luck!
    T.walk(t + 54.4, t + 57.6, (9.0, 8.8))
    G.walk(t + 54.8, t + 58.0, (10.6, 9.0))
    Z.gesture(t + 57.6, t + 59.0, 'thumbs_up')
    F(Z, t + 57.6, 'smile', 'happy', 'up')
    S(s, t + 56.0, ['giraffe', 'giraffe_f', 'zebra'], 'full')
    T.walk(t + 59.6, t + 63.6, (22.0, 8.6))
    G.walk(t + 59.4, t + 63.6, (24.0, 8.8))
    S(s, t + 60.0, ['giraffe', 'giraffe_f'], 'full', move=1.4)
    Z.hide(TC, TF)
    dip(s, TC)


# ============================================================================= C: hippo pond
def part_c(s, T, G, H, P):
    t = TC
    pond_scene(s, t)
    music(s, t, 'bossa', lead='ocarina', drums='snaps', key=2)
    place(T, t, -13.0, 7.6)
    place(G, t, -11.6, 7.7)
    T.walk(t, t + 3.0, (-6.6, 8.2))
    G.walk(t, t + 3.0, (-4.8, 8.5))
    S(s, t, ['giraffe', 'giraffe_f'], 'full', move=1.2)
    # the pond is calm... two ears and two eyes on the water (Hilda is under)
    H.hide(0.0, t + 9.0)
    s.prop('hippo_peek', t, t + 9.0, 1.4, 10.4, 0.0, scale=1.8, var=0)
    for a in (T, G):
        F(a, t + 3.2, 'flat', 'open', 'up', '?', 1.0)
    R(s, t + 3.4, -7.6, 4.6, 9.4, -0.6, 4.0)
    R(s, t + 5.4, -0.2, 3.0, 10.4, -0.3, 1.0)
    s.sfx(t + 5.6, 'bubbles', 0.6)
    # Hilda bursts up - SPLASH - the giraffes jump back
    place(H, t + 9.0, 1.4, 10.4)
    H.mode(t + 9.0, t + 52.0, 'swim')
    wet(H, t + 9.0, TD)
    H.jump(t + 9.0, 0.6, 0.5)
    s.prop('splash', t + 9.0, t + 9.8, 1.4, 10.3, 0.0, scale=2.4)
    s.sfx(t + 9.0, 'splash', 1.0)
    F(H, t + 9.0, 'grin', 'happy', 'up')
    H.gesture(t + 9.6, t + 11.0, 'wave_both')
    for a in (T, G):
        F(a, t + 9.1, 'wow', 'wide', 'up', '!', 1.0)
        a.jump(t + 9.2, 0.5, 0.5)
    s.sfx(t + 9.3, 'boing', 0.5)
    R(s, t + 8.8, -7.6, 4.0, 9.2, -0.6, 4.0)
    # Hilda's trick: under - only ears and eyes - bubbles... and a water spout right in Tito's face
    s.sfx(t + 12.0, 'bloop', 0.7)
    H.hide(t + 12.0, t + 16.8)
    s.prop('hippo_peek', t + 12.0, t + 16.8, -2.6, 9.6, 0.0, scale=1.8, var=1)
    s.sfx(t + 13.4, 'bubbles', 0.7)
    T.walk(t + 12.0, t + 13.4, (-4.4, 8.6))
    T.face(t + 13.4, 0.4)
    neck(T, t + 13.6, t + 16.6, -0.8, 0.6)
    F(T, t + 13.6, 'o', 'open', 'up', '?', 1.0)
    R(s, t + 12.4, -6.6, 0.8, 9.2, -0.4, 3.8)
    s.prop('water_jet', t + 15.6, t + 16.4, -2.8, 9.4, 0.6, scale=2.0)
    s.sfx(t + 15.6, 'squirt', 0.9)
    T.squash(t + 15.8, 0.85, 0.2)
    F(T, t + 15.8, 'wavy', 'closed', 'up', 'sweat', 1.2)
    place(H, t + 16.8, -2.6, 9.6)
    F(H, t + 16.8, 'laugh', 'happy', 'up')
    H.laugh(t + 16.8, t + 18.4)
    s.sfx(t + 16.9, 'laugh', 0.4)
    S(s, t + 16.6, ['hippo_f', 'giraffe'], 'full')
    # the giraffes try it: wade in (splash) and duck down... they are still HUGE
    music(s, t + 19.0, 'silly', lead='uke', drums='snaps', key=-1)
    H.slide(t + 19.0, t + 21.0, (4.4, 11.6))
    T.walk(t + 19.0, t + 21.4, (-1.0, 10.3))
    G.walk(t + 19.4, t + 21.8, (2.4, 10.5))
    for a, x in ((T, -1.0), (G, 2.0)):
        a.mode(t + 21.4, t + 45.2, 'swim')
        wet(a, t + 19.0, t + 46.0)
    s.prop('splash', t + 20.6, t + 21.4, -1.0, 10.2, 0.0, scale=2.0)
    s.prop('splash', t + 21.0, t + 21.8, 2.4, 10.4, 0.0, scale=2.0)
    s.sfx(t + 20.7, 'splash', 0.8)
    s.sfx(t + 21.1, 'splash', 0.8)
    S(s, t + 19.4, ['giraffe', 'giraffe_f'], 'full', move=0.8)
    neck(T, t + 22.6, t + 31.0, -1.1, 0.4)
    neck(G, t + 23.0, t + 31.0, -1.0, -0.3)
    for a in (T, G):
        a.face(t + 22.4, 0.0)
        F(a, t + 22.8, 'innocent', 'closed', 'up')
    R(s, t + 22.6, -4.4, 6.4, 10.2, -0.4, 4.2)
    # a frog hops onto Tito's head, a lily pad lands as a hat
    s.drop('frog', t + 24.0, t + 24.8, (-3.6, 9.6, 0.1), (-0.6, 10.27, 1.9), arc=1.2, scale=1.6)
    hat(s, 'frog', t + 24.8, t + 31.2, T, scale=1.6, dh=-0.05)
    s.sfx(t + 24.2, 'croak', 0.7)
    s.sfx(t + 24.8, 'boing', 0.5)
    hat(s, 'lily_hat', t + 25.6, t + 33.0, G, scale=1.6, dh=-0.06)
    s.sfx(t + 25.6, 'splat', 0.5)
    S(s, t + 24.6, ['giraffe'], 'close', dy=-0.25)
    F(T, t + 25.4, 'flat', 'open', 'up', 'sweat', 1.2)
    T.look_at(t + 25.4, t + 27.0, (-0.6, 9.9, 2.8))
    H.slide(t + 26.0, t + 28.0, (0.6, 11.8))
    F(H, t + 27.4, 'grin', 'happy', 'up')
    S(s, t + 27.2, ['hippo_f', 'giraffe', 'giraffe_f'], 'full')
    found(s, H, t + 28.6, at='giraffe')
    H.laugh(t + 30.0, t + 31.6)
    F(H, t + 30.0, 'laugh', 'happy', 'up')
    # ...Tolu thinks Tito's head is a little island tree - lands on it and dances: tickly! Tito giggles - CUCKOO
    P.unhide = None
    fly(P, t + 32.4, t + 34.4, (-9.0, 9.6, 6.0), (-1.0, 10.2, 3.6))
    s.sfx(t + 32.8, 'squawk', 0.6)
    perch(P, t + 34.4, t + 39.4, T)
    P.dance(t + 35.4, t + 38.6, 'hop')
    F(P, t + 34.6, 'grin', 'happy', 'up', 'notes', 2.0)
    S(s, t + 34.0, ['parrot', 'giraffe'], 'medium')
    F(T, t + 35.0, 'wavy', 'wide', 'up', 'sweat', 1.4)
    T.mode(t + 37.0, t + 39.0, 'tremble')
    s.sfx(t + 37.2, 'giggle', 0.8)
    F(T, t + 38.0, 'laugh', 'happy', 'up')
    fly(P, t + 39.4, t + 41.4, (-0.6, 10.2, 3.4), (-10.0, 9.6, 7.0))
    s.sfx(t + 39.5, 'flutter', 0.6)
    P.hide(t + 41.4, TE + 4.0)
    found(s, H, t + 39.8, at='giraffe')
    R(s, t + 39.4, -4.6, 6.0, 10.8, -0.4, 4.2)
    # out of the pond: dripping wet, shivering; Hilda waves
    for a in (T, G):
        a.walk(t + 43.6, t + 46.4, (a is T and -6.0 or -4.2, 7.7))
        a.shiver(t + 46.6, t + 48.6)
        F(a, t + 46.6, 'wavy', 'open', 'sad')
    s.prop('splash', t + 44.0, t + 44.8, -2.0, 9.4, 0.0, scale=1.6)
    s.sfx(t + 44.0, 'splash', 0.6)
    for k in range(4):
        s.sfx(t + 46.6 + k * 0.5, 'drip', 0.5)
    S(s, t + 45.0, ['giraffe', 'giraffe_f'], 'full')
    H.gesture(t + 49.0, t + 50.6, 'wave')
    F(H, t + 49.0, 'smile', 'happy', 'up')
    R(s, t + 49.0, -8.6, 2.0, 9.2, -0.4, 3.8)
    T.walk(t + 51.0, t + 57.6, (-17.0, 7.6))
    G.walk(t + 51.2, t + 57.6, (-15.4, 7.5))
    S(s, t + 51.2, ['giraffe', 'giraffe_f'], 'full', move=1.6)
    H.hide(TD, TF)
    dip(s, TD)


# ============================================================================= D: meerkat savanna
def part_d(s, T, G, M):
    t = TD
    savanna_scene(s, t)
    music(s, t, 'adventure', lead='ocarina', drums='snaps', key=-2)
    place(T, t, -12.0, 8.4)
    place(G, t, -13.4, 8.7)
    M.hide(0.0, t + 4.4)
    T.walk(t, t + 3.6, (-1.0, 8.9))
    G.walk(t, t + 3.6, (-4.6, 9.0))
    S(s, t, ['giraffe', 'giraffe_f'], 'full', move=1.2)
    # BLOOP - Meeko pops out of a hole right between them
    pop_up(s, M, t + 4.4, *HOLES[0])
    F(M, t + 4.5, 'grin', 'wide', 'up')
    M.gesture(t + 4.9, t + 6.2, 'wave')
    for a in (T, G):
        F(a, t + 4.5, 'wow', 'wide', 'up', '!', 0.9)
        a.jump(t + 4.6, 0.4, 0.45)
    R(s, t + 4.2, -7.0, 1.6, 8.6, -0.4, 4.0)
    pop_down(s, M, t + 6.6, t + 8.0)
    # whack-a-mole: he pops up behind them... taps Tito's tail... gone... pops up there...
    music(s, t + 7.6, 'chase', lead='uke', drums='skiffle', key=1)
    pop_up(s, M, t + 8.0, *HOLES[1])
    M.gesture(t + 8.4, t + 9.0, 'pat')
    s.sfx(t + 8.6, 'tick', 0.6)
    F(T, t + 8.8, 'o', 'wide', 'up', '!', 0.8)
    T.face(t + 8.9, 1.0)
    S(s, t + 8.0, ['giraffe', 'meerkat'], 'full')
    pop_down(s, M, t + 9.2, t + 10.6)
    pop_up(s, M, t + 10.6, *HOLES[3])
    M.dance(t + 10.9, t + 12.2, 'hop')
    F(M, t + 10.9, 'laugh', 'happy', 'up')
    s.sfx(t + 11.0, 'giggle', 0.6)
    G.face(t + 11.0, -1.0)
    F(G, t + 11.2, 'o', 'wide', 'up', '?', 1.0)
    R(s, t + 10.6, -9.6, -1.0, 8.8, -0.4, 4.0)
    pop_down(s, M, t + 12.4, t + 14.0)
    # both turn to the middle at the same time... BONK - heads together
    T.walk(t + 12.6, t + 13.6, (-1.8, 8.95))
    G.walk(t + 12.6, t + 13.6, (-3.0, 9.0))
    T.face(t + 13.6, -1.0)
    G.face(t + 13.6, 1.0)
    neck(T, t + 13.6, t + 14.6, -0.2, -0.45)
    neck(G, t + 13.6, t + 14.6, -0.2, 0.45)
    s.sfx(t + 14.0, 'bonk', 1.0)
    s.shake(t + 14.0, 0.9, 0.3)
    for a in (T, G):
        a.fall(t + 14.2, 1.6)
        F(a, t + 14.2, 'wavy', 'dizzy', 'up')
    s.sfx(t + 14.6, 'thump', 0.8)
    R(s, t + 13.2, -5.8, 1.0, 8.9, -0.4, 4.0)
    pop_up(s, M, t + 15.0, *HOLES[2])
    F(M, t + 15.1, 'laugh', 'happy', 'up')
    M.laugh(t + 15.4, t + 17.0)
    S(s, t + 15.2, ['meerkat'], 'full')
    # Meeko's lesson: be SMALL, hide behind a termite mound
    music(s, t + 17.4, 'sneaky', lead='uke', drums='skiffle', key=-3)
    M.walk(t + 17.4, t + 19.0, (6.2, 9.4), (6.0, 10.6), (4.8, 10.55))
    F(M, t + 19.2, 'smirk', 'happy', 'sly')
    s.sfx(t + 19.2, 'pop', 0.5)
    R(s, t + 17.4, 1.0, 8.4, 9.6, -0.4, 3.0)
    for a in (T, G):
        F(a, t + 19.6, 'flat', 'open', 'up', '?', 1.0)
    # the giraffes try: Tito behind a mound - his head peeks over the top like a lookout
    T.walk(t + 20.6, t + 22.8, (2.0, 9.6), (2.0, 10.9), (0.4, 10.85))
    T.face(t + 22.8, 0.0)
    F(T, t + 23.0, 'innocent', 'closed', 'up')
    # Gigi bends her neck way down behind the other mound - but her bottom sticks up
    G.walk(t + 20.8, t + 23.0, (-6.6, 9.6), (-6.6, 10.5), (-5.0, 10.5))
    G.face(t + 23.0, 1.0)
    neck(G, t + 23.2, t + 31.0, -1.3, 0.9)
    F(G, t + 23.4, 'innocent', 'closed', 'up')
    R(s, t + 22.6, -7.6, 3.4, 10.4, -0.4, 4.2)
    pop_down(s, M, t + 23.4, t + 24.4)
    pop_up(s, M, t + 24.4, 2.2, 8.2)
    F(M, t + 24.5, 'smirk', 'open', 'sly')
    found(s, M, t + 25.6, at='giraffe')
    S(s, t + 25.4, ['meerkat', 'giraffe'], 'full')
    found(s, M, t + 27.4, at='giraffe_f')
    R(s, t + 27.2, -7.8, 3.2, 10.0, -0.4, 4.0)
    F(T, t + 26.2, 'frown', 'open', 'sad')
    # Tito tries a meerkat hole: one hoof in... STUCK! tug of war - POP - everybody tumbles
    music(s, t + 30.0, 'silly', lead='ocarina', drums='skiffle', key=2)
    T.walk(t + 30.0, t + 32.4, (6.4, 8.75))
    T.face(t + 32.4, 0.0)
    F(T, t + 32.6, 'grin', 'open', 'up')
    T.jump(t + 32.8, 0.3, 0.4)
    s.sfx(t + 33.2, 'thump', 0.7)
    T.squash(t + 33.2, 0.8, 0.3)
    T.mode(t + 33.6, t + 36.0, 'tremble')
    F(T, t + 33.6, 'wow', 'wide', 'up', 'sweat', 2.0)
    S(s, t + 33.0, ['giraffe'], 'full')
    pop_down(s, M, t + 30.4, t + 34.0)
    place(M, t + 34.0, 5.0, 8.4)
    M.walk(t + 34.0, t + 35.0, (5.4, 8.5))
    G.walk(t + 32.0, t + 35.4, (7.8, 8.9))
    G.face(t + 35.4, -1.0)
    G.mode(t + 35.6, t + 38.6, 'pull', side=-1)
    M.mode(t + 35.6, t + 38.6, 'pull', side=1)
    T.mode(t + 36.0, t + 38.6, 'pull', side=1)
    for k in range(3):
        s.sfx(t + 36.0 + k * 0.8, 'stretch' if k == 0 else 'creak', 0.5)
    R(s, t + 35.6, 3.0, 10.8, 8.7, -0.4, 4.0)
    s.sfx(t + 38.6, 'pop', 1.0)
    T.slide(t + 38.6, t + 39.2, (5.4, 8.75))
    G.slide(t + 38.6, t + 39.2, (8.8, 8.9))
    for a in (T, G, M):
        a.fall(t + 38.8, 1.8)
    s.sfx(t + 39.0, 'thump', 0.9)
    s.shake(t + 38.8, 1.2, 0.35)
    S(s, t + 38.8, ['giraffe', 'giraffe_f', 'meerkat'], 'full')
    # Tito gives up. He sits down, very sad. Gigi pats him.
    music(s, t + 42.0, 'sad', lead='ocarina', key=1)
    T.mode(t + 41.0, t + 48.0, 'sit')
    F(T, t + 41.2, 'frown', 'cry', 'sad')
    T.gesture(t + 42.0, t + 44.4, 'cover_eyes')
    S(s, t + 41.4, ['giraffe'], 'close', dy=0.1)
    G.walk(t + 42.6, t + 44.0, (7.0, 8.95))
    G.gesture(t + 44.4, t + 46.4, 'pat')
    F(G, t + 44.4, 'frown', 'open', 'sad')
    M.gesture(t + 45.0, t + 46.4, 'shrug')
    F(M, t + 45.0, 'frown', 'open', 'sad')
    R(s, t + 44.0, 3.4, 10.4, 8.8, -0.4, 3.8)
    T.walk(t + 48.6, t + 56.0, (18.0, 8.8))
    G.walk(t + 49.4, t + 56.0, (16.0, 9.0))
    F(T, t + 48.6, 'frown', 'open', 'sad')
    S(s, t + 49.0, ['giraffe', 'giraffe_f'], 'full', move=1.8)
    M.hide(t + 52.0, TF)
    dip(s, TE)


# ============================================================================= E: palm grove (idea + Chiku)
def part_e(s, T, G, P, C):
    t = TE
    palm_scene(s, t)
    music(s, t, 'dreamy', lead='uke', drums='snaps', key=-2)
    place(T, t, 0.4, 9.0)
    place(G, t, 6.4, 9.4)
    T.face(t, 0.0)
    neck(T, t, t + 12.0, -0.25, 0.0)
    F(T, t, 'frown', 'open', 'sad')
    G.face(t, -0.6)
    R(s, t, -4.6, 8.6, 9.0, -0.4, 4.4)
    # he sits SO still... a butterfly lands on his nose, Tolu lands on his head
    s.prop('butterfly', t + 1.0, t + 2.6, -2.4, 8.8, 2.6, scale=1.4, var=0)
    s.drop('butterfly', t + 2.6, t + 4.0, (-2.0, 8.8, 3.6), (0.5, 8.9, 3.0), scale=1.4, var=1, stay=4.0)
    S(s, t + 2.8, ['giraffe'], 'close', dy=0.05)
    P.unhide = None
    fly(P, t + 4.0, t + 5.8, (-8.0, 9.0, 6.0), (0.0, 8.95, 4.0))
    s.sfx(t + 4.3, 'squawk', 0.5)
    perch(P, t + 5.8, t + 13.6, T)
    F(P, t + 6.0, 'smile', 'happy', 'up', 'notes', 1.4)
    R(s, t + 5.4, -2.6, 3.6, 9.0, 0.6, 4.6)
    # Gigi sees it: they think he's a TREE! IDEA!
    F(G, t + 8.0, 'wow', 'wide', 'up', 'idea', 1.6)
    s.sfx(t + 8.0, 'ding', 1.0)
    s.sfx(t + 8.2, 'sparkle', 0.8)
    S(s, t + 8.0, ['giraffe_f'], 'close')
    G.walk(t + 9.6, t + 11.0, (1.8, 9.1))
    G.gesture(t + 11.0, t + 12.6, 'point', at=(-2.6, 9.6, 4.5))
    G.gesture(t + 12.6, t + 13.8, 'point', at='giraffe')
    F(T, t + 12.8, 'o', 'wide', 'up', 'idea', 1.2)
    s.sfx(t + 12.9, 'ding', 0.7)
    S(s, t + 11.0, ['giraffe', 'giraffe_f'], 'medium')
    fly(P, t + 13.6, t + 15.4, (0.0, 8.95, 4.0), (8.0, 9.6, 7.0))
    s.sfx(t + 13.7, 'flutter', 0.6)
    P.hide(t + 15.4, TF + 40.0)
    T.jump(t + 14.0, 0.4, 0.5)
    F(T, t + 14.0, 'grin', 'happy', 'up')
    # mid-video SUBSCRIBE (calm making-of moment)
    s.subscribe(t + 16.0, 'giraffe')
    # making the disguises: palm fronds for Tito, a leafy crown for Gigi, twigs as branch-arms
    music(s, t + 15.6, 'funky', lead='ocarina', drums='skiffle', key=3)
    G.walk(t + 15.6, t + 17.4, (-2.0, 9.0))
    G.gesture(t + 17.4, t + 18.6, 'reach', at=(-2.6, 9.6, 4.2))
    s.sfx(t + 17.8, 'rustle', 0.8)
    G.hold(t + 18.6, t + 20.6, 'leaf', 'R')
    G.walk(t + 18.8, t + 20.4, (-0.6, 9.0))
    S(s, t + 15.8, ['giraffe_f'], 'full', move=0.8)
    G.gesture(t + 20.6, t + 21.6, 'hold_up')
    s.sfx(t + 21.2, 'magic', 0.6)
    hat(s, 'leaf_crown', t + 21.4, TG + 0.6, T, scale=1.2, var=1)
    F(T, t + 21.6, 'grin', 'happy', 'up', 'sparkle', 1.2)
    S(s, t + 21.2, ['giraffe'], 'medium')
    T.gesture(t + 23.0, t + 24.2, 'reach', at=(-5.6, 8.2, 0.3))
    s.sfx(t + 23.4, 'crack', 0.5)
    T.hold(t + 24.2, t + 40.0, 'twig_arms', 'L')
    T.hold(t + 24.2, t + 40.0, 'twig_arms', 'R')
    T.gesture(t + 24.6, t + 40.0, 'arms_up')
    F(T, t + 24.6, 'innocent', 'closed', 'up')
    hat(s, 'leaf_crown', t + 25.4, TG + 3.4, G, scale=1.15, var=0)
    s.sfx(t + 25.4, 'rustle', 0.7)
    F(G, t + 25.6, 'smirk', 'happy', 'sly')
    S(s, t + 24.4, ['giraffe', 'giraffe_f'], 'medium')
    # TEST: Chiku the baby monkey drops from a palm... and climbs the 'palm tree' Tito
    music(s, t + 28.0, 'silly', lead='uke', drums='oompah', key=-1)
    place(C, t + 28.0, -2.6, 9.15, 3.6)
    C.rise(t + 28.0, t + 29.0, 3.6, 0.0)
    C.mode(t + 28.0, t + 29.0, 'carried')
    s.sfx(t + 28.2, 'whoosh_down', 0.6)
    s.sfx(t + 29.0, 'thump', 0.4)
    F(C, t + 29.2, 'grin', 'wide', 'up')
    R(s, t + 27.8, -5.6, 3.4, 9.2, -0.4, 4.6)
    C.skip(t + 29.4, t + 31.0, (0.2, 8.85))
    C.climb(t + 31.2, t + 33.6, 0.0, 2.2)
    C.face(t + 31.2, 0.0, back=True)
    for k in range(4):
        s.sfx(t + 31.3 + k * 0.6, 'scratch', 0.4)
    F(T, t + 31.6, 'wavy', 'wide', 'up', 'sweat', 2.0)
    T.mode(t + 32.0, t + 36.0, 'tremble')
    S(s, t + 31.4, ['giraffe', 'babymonkey'], 'medium')
    perch(C, t + 33.8, t + 38.8, T, dh=-0.05)
    C.face(t + 34.0, 0.0)
    C.mode(t + 34.0, t + 38.8, 'sit')
    F(C, t + 34.2, 'grin', 'happy', 'up', 'heart', 1.4)
    R(s, t + 34.0, -2.2, 3.2, 9.0, 1.6, 5.2)
    s.sfx(t + 35.0, 'tada', 0.5)
    # ...tickly! Tito giggles - the neck bends down - Chiku slides down it - WHEEE!
    T.laugh(t + 36.2, t + 38.6)
    F(T, t + 36.2, 'laugh', 'happy', 'up')
    s.sfx(t + 36.3, 'giggle', 0.8)
    neck(T, t + 37.0, t + 40.6, -1.5, 1.2)
    hx, hD, hh = head_pt(T, t + 38.8)
    C.teleport(t + 38.8, hx, hD - 0.08)
    C.rise(t + 38.8, t + 38.81, hh, hh)
    C.slide(t + 38.8, t + 39.6, (hx + 1.4, hD - 0.1))
    C.rise(t + 38.8, t + 39.6, hh, 0.0)
    C.mode(t + 38.8, t + 39.6, 'sit')
    C.gesture(t + 37.0, t + 39.6, 'cheer')
    C.no_shadow(t + 38.8, t + 39.6)
    F(C, t + 38.2, 'laugh', 'happy', 'up')
    s.sfx(t + 37.2, 'slide_down', 0.7)
    s.sfx(t + 38.9, 'whoosh_down', 0.7)
    s.sfx(t + 39.6, 'boing', 0.5)
    R(s, t + 37.6, -2.6, 5.4, 9.0, -0.4, 4.4)
    C.dance(t + 39.8, t + 41.4, 'hop')
    C.gesture(t + 41.4, t + 42.6, 'come_here')
    F(C, t + 41.4, 'grin', 'wide', 'up')
    S(s, t + 40.0, ['babymonkey'], 'full')
    # Chiku sees the Cup flyer: he wants to play too! He loves hiding HIGH up (points at the tallest tree)
    T.hold(t + 42.0, t + 45.0, 'flyer', 'R')
    T.gesture(t + 42.0, t + 44.6, 'offer')
    F(C, t + 43.0, 'wow', 'heart', 'up', '!', 1.0)
    C.jump(t + 43.4, 0.5, 0.5)
    S(s, t + 42.2, ['giraffe', 'babymonkey'], 'medium')
    C.gesture(t + 45.0, t + 47.0, 'point', at='up')
    F(C, t + 45.0, 'grin', 'happy', 'up')
    F(G, t + 45.8, 'flat', 'open', 'sad', 'sweat', 1.2)
    R(s, t + 45.0, -3.4, 6.2, 9.0, -0.4, 6.0)
    # it's getting late - off to the Cup! (Chiku rides on Gigi's back)
    music(s, t + 48.0, 'peekaboo', lead='uke', drums='snaps', key=5)
    C.attach.append((t + 48.6, t + 64.0, G, -0.1, -0.06, 2.0, True))
    C.mode(t + 48.6, t + 64.0, 'sit')
    C.no_shadow(t + 48.6, t + 64.0)
    G.walk(t + 47.0, t + 48.4, (1.6, 9.2))
    T.walk(t + 50.0, t + 63.0, (20.0, 8.6))
    G.walk(t + 50.4, t + 63.0, (18.0, 8.9))
    S(s, t + 49.0, ['giraffe', 'giraffe_f'], 'full', move=1.4)
    s.caption(t + 54.0, t + 57.0, 'The Hide & Seek Cup...')
    dip(s, TF)


# ============================================================================= F: THE CUP at sunset
def part_f(s, T, G, X, Z, H, M, C, P):
    t = TF
    cup_scene(s, t)
    music(s, t, 'heroic', lead='uke', drums='snaps', key=0)
    # everybody lines up at the board; Felix holds the golden cup
    place(X, t, -6.4, 8.0)
    X.face(t, 0.4)
    X.hold(t, t + 8.4, 'trophy_big', 'R')
    place(Z, t, -3.6, 8.6)
    place(H, t, -1.4, 8.9)
    place(M, t, 0.6, 8.4)
    place(C, t, 2.0, 8.3)
    place(T, t, 4.0, 9.0)
    place(G, t, 6.0, 9.2)
    for a in (Z, H, M, C, T, G):
        a.face(t, -0.3)
    F(C, t, 'grin', 'happy', 'up')
    R(s, t, -9.6, 1.4, 8.6, -0.4, 3.6)
    s.sfx(t + 0.8, 'tada', 0.6)
    X.gesture(t + 1.0, t + 2.8, 'hold_up')
    s.sfx(t + 1.2, 'sparkle', 0.8)
    for a in (Z, H, M, C):
        F(a, t + 1.6, 'wow', 'heart', 'up')
    s.caption(t + 2.6, t + 6.4, 'Stay hidden until the moon comes up!')
    S(s, t + 3.0, ['giraffe', 'giraffe_f'], 'medium')
    # everyone giggles at the giraffe 'trees'
    for a in (Z, M, H):
        a.laugh(t + 4.2, t + 5.6)
        F(a, t + 4.2, 'laugh', 'happy', 'up')
    s.sfx(t + 4.3, 'giggle', 0.6)
    T.gesture(t + 5.0, t + 6.4, 'brush_shoulders')
    F(T, t + 5.0, 'smirk', 'happy', 'sly')
    R(s, t + 4.0, -5.4, 7.6, 9.0, -0.4, 4.4)
    # Felix counts: everybody scatters to hide
    music(s, t + 7.0, 'chase', lead='ocarina', drums='skiffle', key=3, bpm=-10)
    X.walk(t + 7.0, t + 8.0, (-8.4, 7.6))
    X.face(t + 8.0, -1.0)
    X.prop_cup = None
    s.prop('trophy_big', t + 8.4, TG + 30.0, -6.9, 8.2, 0.0, scale=1.4)
    X.gesture(t + 8.4, t + 16.4, 'cover_eyes')
    for k in range(9):
        s.sfx(t + 8.6 + k * 0.85, 'count', 0.6)
    # Ziggy -> striped fence, Hilda -> pond, Meeko -> hole, Chiku -> up the tall tree, giraffes -> between the acacias
    Z.sprint(t + 8.4, t + 11.6, (-13.6, 10.65))
    H.waddle(t + 8.6, t + 12.0, (-6.0, 9.6), (-10.4, 9.4), (-11.6, 8.6))
    wet(H, t + 10.4, t + 13.0)
    M.walk(t + 8.4, t + 10.4, (13.6, 8.6))
    M.hide(t + 10.6, t + 25.0)
    s.sfx(t + 10.6, 'pop', 0.5)
    C.skip(t + 8.4, t + 11.4, (TREE['x'] - 0.05, TREE['D'] - 0.25))
    T.tiptoe(t + 8.6, t + 12.6, (TSPOT[0], TSPOT[1]))
    G.tiptoe(t + 8.8, t + 12.8, (GSPOT[0], GSPOT[1]))
    S(s, t + 8.4, ['zebra', 'hippo_f'], 'full', move=0.6)
    R(s, t + 10.6, -2.6, 8.4, 10.2, -0.4, 4.6)
    for a in (T, G):
        a.face(t + 13.0, 0.0)
        F(a, t + 13.0, 'innocent', 'closed', 'up')
    T.hold(t + 13.0, TG, 'twig_arms', 'L')
    T.hold(t + 13.0, TG, 'twig_arms', 'R')
    T.gesture(t + 13.0, TG, 'arms_up')
    G.gesture(t + 13.2, TG, 'arms_up')
    # Hilda sinks - only ears
    H.hide(t + 12.4, t + 33.4)
    s.prop('splash', t + 12.2, t + 13.0, -11.6, 8.5, 0.0, scale=2.0)
    s.sfx(t + 12.2, 'splash', 0.8)
    s.prop('hippo_peek', t + 12.4, t + 33.4, -12.4, 8.5, 0.0, scale=1.5, var=0)
    S(s, t + 12.0, ['hippo_f'], 'full')
    # Chiku climbs high and crawls out onto the long thin branch
    C.climb(t + 11.6, t + 15.4, 0.0, TREE['bh'])
    C.face(t + 11.6, 0.0, back=True)
    C.no_shadow(t + 11.6, TG + 20.0)
    bx, bh = branch_tip(TREE, t)
    C.walk(t + 15.6, t + 17.6, (bx - 0.25, TREE['D'] - 0.2))
    C.face(t + 17.6, 0.0)
    C.mode(t + 17.6, TG + 9.0, 'sit')
    F(C, t + 17.8, 'grin', 'happy', 'sly')
    R(s, t + 14.4, 6.0, 13.4, 11.4, -0.4, 6.8)
    # GO! Felix opens his eyes and starts seeking
    music(s, t + 17.0, 'sneaky', lead='ocarina', drums='snaps', key=1)
    X.face(t + 16.6, 0.6)
    F(X, t + 16.8, 'smirk', 'open', 'sly')
    X.gesture(t + 16.8, t + 18.0, 'scratch')
    S(s, t + 16.8, ['fox'], 'medium')
    # (1) Meeko: Felix kneels at the hole... BLOOP - CUCKOO
    X.tiptoe(t + 18.4, t + 23.6, (12.4, 8.2))
    S(s, t + 18.6, ['fox'], 'full', move=1.2)
    X.face(t + 23.6, 0.8)
    X.gesture(t + 24.0, t + 25.0, 'reach', at=(13.6, 8.6, 0.2))
    pop_up(s, M, t + 25.0, 13.6, 8.6)
    M.hide(0, 0)
    F(M, t + 25.1, 'wow', 'wide', 'up')
    found(s, X, t + 25.6, at='meerkat')
    F(M, t + 26.6, 'laugh', 'happy', 'up')
    M.laugh(t + 26.6, t + 28.0)
    R(s, t + 24.6, 10.4, 15.6, 8.4, -0.4, 2.6)
    M.walk(t + 28.4, t + 34.0, (-6.0, 7.8))
    # (2) Hilda: bubbles in the pond give her away
    X.walk(t + 28.4, t + 33.2, (-10.4, 7.6))
    S(s, t + 28.4, ['fox'], 'full', move=1.4)
    s.prop('hippo_peek', t + 33.2, t + 33.4, -12.4, 8.5, 0.0, scale=1.5, var=1)
    s.sfx(t + 33.2, 'bubbles', 0.8)
    place(H, t + 33.4, -12.4, 8.5)
    H.mode(t + 33.4, t + 36.0, 'swim')
    wet(H, t + 33.4, t + 39.0)
    H.jump(t + 33.4, 0.5, 0.5)
    s.prop('splash', t + 33.4, t + 34.2, -12.4, 8.4, 0.0, scale=2.0)
    s.sfx(t + 33.4, 'splash', 0.9)
    X.face(t + 33.4, -1.0)
    found(s, X, t + 34.0, at='hippo_f', hand='L')
    F(H, t + 34.4, 'laugh', 'happy', 'up')
    R(s, t + 32.8, -15.0, -7.4, 8.4, -0.4, 3.0)
    H.waddle(t + 37.0, t + 41.0, (-10.0, 7.5), (-4.6, 8.0))
    # (3) Ziggy: a fly buzzes around him... his tail swishes, his ear twitches
    X.walk(t + 36.6, t + 38.6, (-9.8, 9.9), (-13.4, 9.9))
    X.face(t + 38.6, -0.6)
    s.prop('fly', t + 38.0, t + 41.6, -13.8, 10.5, 1.7, scale=1.4)
    s.sfx(t + 38.2, 'buzz', 0.6)
    Z.mode(t + 39.2, t + 40.4, 'shake')
    F(Z, t + 39.2, 'wavy', 'closed', 'up')
    R(s, t + 38.0, -16.6, -10.6, 10.2, -0.4, 3.0)
    found(s, X, t + 40.6, at='zebra', hand='L')
    F(Z, t + 41.0, 'laugh', 'happy', 'up')
    Z.walk(t + 42.0, t + 45.6, (-3.0, 8.2))
    # (4) the 'trees': Felix strolls between the acacias... leans on Tito's leg, he doesn't move a muscle
    music(s, t + 43.4, 'sneaky', lead='uke', drums='skiffle', key=-4)
    X.walk(t + 43.0, t + 48.4, (-0.6, 9.6), (TSPOT[0] - 0.2, TSPOT[1] - 0.35))
    S(s, t + 43.4, ['fox'], 'full', move=1.4)
    X.face(t + 48.4, -0.6)
    X.gesture(t + 48.6, t + 52.0, 'hips')
    F(X, t + 48.6, 'flat', 'open', 'sly', '?', 1.4)
    R(s, t + 48.4, -2.6, 3.6, 10.0, -0.4, 4.6)
    F(T, t + 49.0, 'innocent', 'closed', 'up', 'sweat', 2.0)
    T.mode(t + 50.0, t + 52.0, 'tremble')
    # Tolu lands on Tito's head - a bird in a tree: perfectly normal! Felix walks on
    fly(P, t + 50.4, t + 52.2, (-6.0, 10.0, 7.0), (0.3, 10.1, 4.0))
    s.sfx(t + 50.6, 'squawk', 0.6)
    perch(P, t + 52.2, TG - 2.0, T)
    F(P, t + 52.4, 'smile', 'happy', 'up', 'notes', 1.4)
    X.look_at(t + 52.4, t + 54.0, (0.3, 10.1, 3.8))
    F(X, t + 53.0, 'smile', 'open', 'up')
    X.gesture(t + 54.0, t + 55.0, 'shrug')
    S(s, t + 52.4, ['giraffe', 'fox'], 'medium')
    X.walk(t + 55.2, t + 58.4, (GSPOT[0] + 0.1, GSPOT[1] - 0.45))
    # in Gigi's shade: he sits down to rest... Gigi drops a leaf on his nose
    X.mode(t + 58.6, t + 64.0, 'sit')
    F(X, t + 58.6, 'smile', 'closed', 'up')
    s.drop('leaf', t + 60.0, t + 61.6, (GSPOT[0] + 0.2, GSPOT[1], 3.0), (GSPOT[0] + 0.15, GSPOT[1] - 0.5, 0.9), scale=1.6, stay=2.0)
    s.sfx(t + 60.2, 'rustle', 0.4)
    F(G, t + 60.0, 'smirk', 'closed', 'sly')
    F(X, t + 61.8, 'o', 'wide', 'up', '?', 1.0)
    R(s, t + 58.6, 1.6, 6.4, 10.0, -0.4, 4.4)
    X.look_at(t + 62.0, t + 63.6, (GSPOT[0], GSPOT[1], 3.2))
    F(X, t + 63.6, 'smile', 'open', 'up')
    X.gesture(t + 64.0, t + 65.0, 'shrug')
    # he walks past the 'trees' AGAIN... the giraffes are winning! Inner smiles.
    X.walk(t + 65.0, t + 69.0, (-4.6, 8.6))
    S(s, t + 65.0, ['fox'], 'full', move=1.0)
    F(T, t + 68.0, 'smirk', 'closed', 'up')
    F(G, t + 68.0, 'smirk', 'closed', 'up')
    R(s, t + 68.4, -2.4, 6.4, 10.2, -0.4, 4.6)
    s.sfx(t + 69.0, 'sparkle', 0.5)
    X.face(t + 69.0, -0.4)
    X.gesture(t + 69.4, t + 72.0, 'think')
    F(X, t + 69.4, 'flat', 'open', 'sly', '?', 2.0)
    S(s, t + 70.0, ['fox'], 'medium')
    # CREAK... far up, Chiku's thin branch bends - he can't climb back
    music(s, t + 72.0, 'tension', lead='ocarina', drums='snaps', key=-2)
    s.sfx(t + 72.2, 'creak', 1.0)
    s.sfx(t + 74.0, 'crack', 0.4)
    F(C, t + 72.4, 'wow', 'wide', 'up', '!', 1.2)
    C.mode(t + 74.0, TG + 9.0, 'tremble')
    C.rise(t + 72.0, t + 72.6, TREE['bh'], TREE['bh'] - 0.35)
    R(s, t + 72.0, 8.0, 13.4, 11.4, 2.4, 6.6)
    C.gesture(t + 76.0, t + 79.0, 'wave_both')
    F(C, t + 76.0, 'cry', 'cry', 'sad')
    s.sfx(t + 76.2, 'aww', 0.4)
    # nobody down there can see him - but a giraffe can! Tito's eyes open
    F(T, t + 79.4, 'o', 'wide', 'up', '!', 1.2)
    T.look_at(t + 79.4, t + 84.0, (11.6, 11.4, 4.6))
    S(s, t + 79.2, ['giraffe'], 'close', dy=0.1)
    s.sfx(t + 80.4, 'creak', 0.9)
    R(s, t + 81.2, 8.0, 13.4, 11.4, 2.4, 6.6)
    # the cup... or Chiku? He looks at the cup by the board - then at Chiku
    s.caption(t + 82.2, t + 85.0, 'Win the cup... or help Chiku?')
    R(s, t + 83.0, -9.2, -4.4, 8.4, -0.3, 2.4)
    s.sfx(t + 83.2, 'sparkle', 0.7)
    T.look_at(t + 84.0, t + 86.0, (-6.9, 8.2, 0.6))
    S(s, t + 85.0, ['giraffe'], 'close', dy=0.1)
    F(T, t + 85.4, 'flat', 'open', 'sad')
    F(T, t + 87.2, 'grin', 'open', 'angry')
    T.nod(t + 87.6, t + 88.6)
    s.sfx(t + 88.0, 'ding', 0.6)
    dip(s, TG)


# ============================================================================= G: dusk - the rescue
def part_g(s, T, G, X, Z, H, M, C, P):
    t = TG
    cup_scene(s, t, sky='night', seed=2008)
    music(s, t, 'heroic', lead='ocarina', drums='march', key=2)
    place(T, t, TSPOT[0], TSPOT[1])
    place(G, t, GSPOT[0], GSPOT[1])
    place(X, t, -4.6, 8.6)
    place(Z, t, -3.0, 8.2)
    place(H, t, -5.6, 8.9)
    place(M, t, -6.6, 7.8)
    for a in (X, Z, H, M):
        a.face(t, 0.6)
    perch(P, t, t + 1.6, T)
    # Tito throws the palm fronds away - CUCKOO! (Felix: found you!) - but Tito RUNS to the tall tree
    s.spin_drop('leaf_crown', t + 0.6, t + 1.8, (TSPOT[0], TSPOT[1] - 0.1, 3.4), (TSPOT[0] - 1.6, TSPOT[1] - 0.4, 0.0),
                arc=1.0, scale=1.2, turns=1.0, var=1, stay=30.0)
    s.sfx(t + 0.6, 'whoosh', 0.8)
    s.drop('twig_arms', t + 0.8, t + 1.6, (TSPOT[0] + 0.6, TSPOT[1] - 0.1, 2.2), (TSPOT[0] + 1.0, TSPOT[1] - 0.4, 0.0), scale=1.2,
           stay=30.0)
    fly(P, t + 1.6, t + 3.4, (TSPOT[0], TSPOT[1], 3.5), (-6.0, 9.6, 6.0))
    P.hide(t + 3.4, TH + 13.2)
    s.sfx(t + 1.7, 'squawk', 0.7)
    R(s, t, -6.0, 6.0, 9.6, -0.4, 4.6)
    found(s, X, t + 2.0, at='giraffe')
    T.sprint(t + 2.6, t + 6.6, (2.0, 9.5), (7.0, 9.6), (TREE['x'] + 2.4, TREE['D'] - 0.6))
    F(T, t + 2.6, 'grin', 'open', 'angry')
    S(s, t + 2.6, ['giraffe'], 'full', move=1.0)
    # Gigi drops her crown too and follows
    s.drop('leaf_crown', t + 3.4, t + 4.2, (GSPOT[0], GSPOT[1] - 0.1, 3.4), (GSPOT[0] + 0.6, GSPOT[1] - 0.4, 0.0), scale=1.15,
           stay=30.0)
    G.walk(t + 4.2, t + 7.6, (5.0, 9.7), (TREE['x'] + 1.0, TREE['D'] - 0.9))
    for a in (X, Z, H, M):
        F(a, t + 5.0, 'wow', 'wide', 'up', '?', 1.0)
    X.walk(t + 5.6, t + 9.6, (6.6, 9.4))
    Z.walk(t + 6.0, t + 10.0, (5.0, 9.0))
    M.walk(t + 6.0, t + 10.0, (7.6, 8.8))
    H.waddle(t + 6.4, t + 10.6, (4.0, 8.6))
    # neck STRETCH... the tip of the branch is just out of reach - Chiku jumps onto Tito's head!
    T.face(t + 6.8, 0.0)
    neck(T, t + 7.0, t + 16.0, 0.9, 0.0)
    s.sfx(t + 7.0, 'stretch', 0.8)
    F(T, t + 7.2, 'flat', 'open', 'up')
    R(s, t + 6.8, 7.8, 14.4, 11.2, -0.4, 6.6)
    C.gesture(t + 7.0, t + 9.0, 'reach', at='giraffe')
    F(C, t + 7.4, 'wow', 'wide', 'up')
    bx, bh = branch_tip(TREE, t + 9.0)
    C.walk(t + 8.0, t + 9.0, (bx - 0.05, TREE['D'] - 0.2))
    s.sfx(t + 9.2, 'creak', 0.8)
    C.jump(t + 9.2, 0.4, 0.45)
    perch(C, t + 9.6, t + 17.6, T, dh=-0.05)
    C.mode(t + 9.6, t + 17.6, 'sit')
    C.gesture(t + 9.6, t + 17.6, 'hug')
    s.sfx(t + 9.7, 'boing', 0.6)
    F(C, t + 9.8, 'grin', 'wide', 'up')
    S(s, t + 9.6, ['giraffe', 'babymonkey'], 'medium')
    # the giraffe 'elevator': Tito lowers his long neck slowly down... to Gigi's waiting hooves
    for k in range(3):
        neck(T, t + 13.8 + k * 1.0, t + 18.6, -0.5, 0.34)
    s.sfx(t + 14.0, 'slide_down', 0.6)
    F(T, t + 14.0, 'smile', 'open', 'up')
    R(s, t + 13.2, 7.8, 14.4, 11.0, -0.4, 5.4)
    hx, hD, hh = head_pt(T, t + 17.6)
    C.teleport(t + 17.6, hx, hD - 0.08)
    C.rise(t + 17.6, t + 17.61, hh, hh)
    C.leap(t + 17.7, t + 18.4, (TREE['x'] + 1.6, TREE['D'] - 1.0), 0.4)
    C.rise(t + 17.7, t + 18.4, hh, 0.0)
    C.face(t + 18.4, 0.0)
    G.gesture(t + 17.4, t + 21.0, 'hug')
    F(G, t + 18.4, 'grin', 'happy', 'up', 'heart', 1.4)
    F(C, t + 18.4, 'grin', 'happy', 'up', 'heart', 1.4)
    s.sfx(t + 18.4, 'tada', 0.8)
    S(s, t + 18.6, ['giraffe_f', 'babymonkey'], 'medium')
    # everybody cheers
    music(s, t + 20.0, 'victory', lead='uke', drums='skiffle', key=1)
    for a in (X, Z, H, M):
        a.gesture(t + 20.4, t + 23.0, 'cheer')
        F(a, t + 20.4, 'grin', 'happy', 'up')
    s.sfx(t + 20.4, 'cheer', 0.9)
    S(s, t + 20.4, ['fox', 'zebra', 'hippo_f', 'meerkat'], 'full')
    C.walk(t + 21.0, t + 22.4, (TREE['x'] + 2.0, TREE['D'] - 1.0))
    C.gesture(t + 22.6, t + 24.6, 'hug')
    F(C, t + 22.6, 'grin', 'happy', 'up', 'heart', 1.6)
    F(T, t + 22.8, 'grin', 'happy', 'up')
    S(s, t + 22.6, ['giraffe', 'babymonkey'], 'medium')
    # Felix fetches the Cup... and gives it to the giraffes! Tito: but we were found... Felix insists
    X.walk(t + 24.4, t + 27.4, (TREE['x'] + 0.6, TREE['D'] - 1.6))
    X.hold(t + 27.4, t + 31.4, 'trophy_big', 'R')
    X.gesture(t + 28.0, t + 31.4, 'offer')
    F(X, t + 28.0, 'grin', 'happy', 'up')
    T.walk(t + 26.0, t + 27.6, (TREE['x'] + 2.4, TREE['D'] - 1.2))
    T.shake_head(t + 28.4, t + 29.6)
    F(T, t + 28.4, 'flat', 'open', 'up')
    X.nod(t + 29.8, t + 30.8)
    S(s, t + 28.0, ['fox', 'giraffe'], 'medium')
    T.hold(t + 31.4, t + 38.0, 'trophy_big', 'R')
    T.gesture(t + 31.6, t + 38.0, 'hold_up')
    s.sfx(t + 31.6, 'win', 0.9)
    s.sfx(t + 31.8, 'cheer', 0.9)
    F(T, t + 31.6, 'grin', 'heart', 'up', 'sparkle', 1.6)
    G.gesture(t + 32.0, t + 34.0, 'cheer')
    C.dance(t + 32.0, t + 35.0, 'hop')
    R(s, t + 31.4, 6.4, 14.6, 10.4, -0.4, 5.4)
    s.caption(t + 34.0, t + 37.0, 'Best Hearts Award!')
    # the moon is up - home to the party! Chiku on Tito's head, holding the cup
    music(s, t + 38.4, 'peekaboo', lead='ocarina', drums='skiffle', key=-2)
    perch(C, t + 39.6, t + 48.0, T, dh=-0.05)
    C.mode(t + 39.6, t + 48.0, 'sit')
    C.hold(t + 39.6, t + 48.0, 'trophy_big', 'R')
    C.gesture(t + 39.6, t + 48.0, 'hold_up')
    s.sfx(t + 39.6, 'boing', 0.5)
    T.walk(t + 40.4, t + 47.6, (13.0, 9.0), (26.0, 8.8))
    G.walk(t + 40.8, t + 47.6, (12.6, 9.2), (24.0, 9.0))
    for a in (X, Z, H, M):
        a.walk(t + 41.4, t + 47.6, (a.world_pos(t + 41.0)[0] + 14.0, 8.6))
    S(s, t + 40.0, ['giraffe', 'giraffe_f'], 'full', move=1.6)
    dip(s, TH)


# ============================================================================= H: night party on the roof
def part_h(s, T, G, X, Z, H, M, C, P):
    t = TH
    house_scene(s, t, sky='night', seed=2009, party=True)
    music(s, t, 'party', lead='uke', drums='snaps', key=0)
    pts = stair_points(HOUSE)
    bx = pts[-1][0]
    # everyone at the bottom of the stairs; up we go! This time TITO ducks under the arch...
    place(T, t, bx + 0.6, SD)
    place(G, t, bx + 2.2, SD - 0.1)
    place(C, t, bx + 3.4, SD - 0.6)
    place(M, t, bx + 4.4, SD - 0.7)
    place(X, t, 10.6, 8.0)
    place(Z, t, 12.4, 8.2)
    place(H, t, 14.2, 8.4)
    for a in (X, Z, H):
        a.face(t, -0.5)
    T.hold(t, t + 11.6, 'trophy_big', 'R')
    R(s, t, -3.0, 13.6, 9.0, -0.4, 7.4)
    te = stairs_up(s, T, t + 1.0, 0.5, None, 4)
    neck(T, t + 1.8, te + 2.0, -0.95, -0.35)
    F(T, t + 2.0, 'smirk', 'happy', 'sly')
    S(s, t + 2.0, ['giraffe'], 'medium', dy=0.3)
    te2 = stairs_up(s, T, te, 0.42, 4, 0)
    T.walk(te2, te2 + 0.8, (0.6, RD))
    T.rise(te2, te2 + 0.4, ROOF, ROOF)
    # ...and GIGI forgets: BONK! flowers on her head - everybody laughs
    tg = stairs_up(s, G, t + 3.0, 0.4, None, 5)
    s.sfx(tg + 0.05, 'bonk', 1.0)
    s.shake(tg + 0.05, 0.8, 0.3)
    G.squash(tg, 0.85, 0.25)
    F(G, tg, 'wavy', 'dizzy', 'up')
    G.emote(tg + 0.1, tg + 1.5, 'stars')
    for k in range(4):
        s.drop('flower', tg + 0.05 + k * 0.12, tg + 0.7 + k * 0.12, (4.4 + k * 0.25, SD - 0.1, 4.9), (4.4 + k * 0.2, SD - 0.1, 1.9),
               scale=1.0)
    hat(s, 'flower', tg + 0.6, TEND, G, scale=1.3, dh=-0.05)
    R(s, tg - 0.8, 0.6, 8.6, SD, 0.6, 7.2)
    T.laugh(tg + 0.8, tg + 2.2)
    F(T, tg + 0.8, 'laugh', 'happy', 'up')
    s.sfx(tg + 0.9, 'laugh', 0.5)
    neck(G, tg + 1.4, tg + 4.0, -0.9, 0.35)
    F(G, tg + 1.6, 'smile', 'happy', 'up')
    tg2 = stairs_up(s, G, tg + 1.6, 0.42, 5, 0)
    G.walk(tg2, tg2 + 0.8, (-0.6, RD))
    tc = stairs_up(s, C, t + 7.4, 0.3)
    C.walk(tc, tc + 0.6, (1.6, RD - 0.1))
    tm = stairs_up(s, M, t + 8.0, 0.3)
    M.walk(tm, tm + 0.6, (2.2, RD - 0.12))
    for a in (T, G, C, M):
        a.no_shadow(t, TEND)
    # the ROOF PARTY: dancing under the string lights; the cup on the roof; friends dance on the grass below
    tp = max(te2, tg2, tc, tm) + 1.0
    music(s, tp, 'dance', lead='ocarina', drums='skiffle', key=2)
    T.gesture(t + 11.0, t + 11.8, 'offer')
    s.prop('trophy_big', t + 11.6, TEND, 1.15, RD - 0.05, ROOF, scale=1.4)
    T.dance(tp, tp + 16.0, 'twist')
    G.dance(tp, tp + 16.0, 'bounce')
    C.dance(tp, tp + 16.0, 'hop')
    M.dance(tp, tp + 16.0, 'arms')
    X.dance(tp, tp + 16.0, 'spin')
    Z.dance(tp, tp + 16.0, 'robot')
    H.dance(tp, tp + 16.0, 'bounce')
    for a in (T, G, C, M, X, Z, H):
        F(a, tp, 'grin', 'happy', 'up')
    P.unhide = None
    fly(P, tp + 1.0, tp + 3.0, (-8.0, RD, 8.0), (-1.6, RD - 0.1, 5.4))
    P.rise(tp + 3.0, tp + 3.01, 5.4, 5.4)
    P.dance(tp + 3.2, tp + 14.0, 'hop')
    P.no_shadow(tp + 1.0, TEND)
    R(s, tp, -4.0, 5.0, RD, 2.8, 8.4)
    S(s, tp + 3.0, ['giraffe', 'giraffe_f'], 'medium')
    R(s, tp + 6.0, 6.0, 16.0, 8.4, -0.4, 4.2)
    s.subscribe(tp + 6.0, 'giraffe_f')
    R(s, tp + 9.0, -4.6, 13.6, 9.0, -0.4, 8.4)
    S(s, tp + 12.0, ['babymonkey', 'meerkat'], 'full')
    # last game: Chiku counts... Tito hides behind the chimney AGAIN - head way above it, Tolu on top - CUCKOO!
    t2 = tp + 16.4
    music(s, t2, 'peekaboo', lead='uke', drums='skiffle', key=5, bpm=6)
    C.face(t2, 0.6)
    C.gesture(t2, t2 + 3.6, 'cover_eyes')
    for k in range(4):
        s.sfx(t2 + 0.2 + k * 0.8, 'count', 0.6)
    T.tiptoe(t2 + 0.2, t2 + 2.4, (-1.6, HD + 0.3))
    T.face(t2 + 2.4, 0.0)
    F(T, t2 + 2.4, 'innocent', 'closed', 'up')
    fly(P, t2 + 0.6, t2 + 2.4, (-1.6, RD - 0.1, 5.4), (-1.6, HD + 0.2, 7.0))
    perch(P, t2 + 2.4, TEND, T)
    s.sfx(t2 + 2.5, 'squawk', 0.5)
    S(s, t2 + 0.4, ['giraffe'], 'medium', move=0.6)
    C.face(t2 + 3.6, -0.8)
    R(s, t2 + 3.6, -4.2, 3.0, RD, 2.8, 8.4)
    found(s, C, t2 + 4.0, at='giraffe', hand='L')
    F(T, t2 + 4.4, 'wow', 'wide', 'up', '!', 0.8)
    T.gesture(t2 + 5.4, t2 + 6.6, 'shrug')
    F(T, t2 + 5.4, 'grin', 'happy', 'up')
    for a in (G, C, M):
        a.laugh(t2 + 5.6, t2 + 8.4)
        F(a, t2 + 5.6, 'laugh', 'happy', 'up')
    T.laugh(t2 + 6.8, t2 + 9.0)
    F(T, t2 + 6.8, 'laugh', 'happy', 'up')
    s.sfx(t2 + 5.8, 'laugh', 0.6)
    s.sfx(t2 + 6.6, 'giggle', 0.6)
    S(s, t2 + 6.2, ['giraffe', 'giraffe_f'], 'medium')
    # final wide: the tall house under the moon, everybody waving
    for a in (T, G, C, M, X, Z, H):
        a.gesture(t2 + 9.4, TEND, 'wave_both')
        F(a, t2 + 9.4, 'grin', 'happy', 'up')
    R(s, t2 + 9.4, -5.0, 15.0, 9.2, -0.6, 8.8, move=1.6)
    s.sfx(t2 + 9.6, 'cheer', 0.7)
    s.end_card(TEND, TEND + 6.0, 'The End', 'Helping a friend is the real win!')
    s.subscribe_full(TEND + 6.0, 'giraffe')


# ============================================================================= build
def build():
    s = Story("Tito Can't Hide!", duration=END, seed=2020, bpm=112)
    s.lighting = True
    T = s.add('giraffe', x=-0.2, D=RD, h=ROOF)
    G = s.add('giraffe_f', x=1.4, D=RD, h=ROOF)
    X = s.add('fox', x=11.6, D=8.4)
    Z = s.add('zebra', x=-3.2, D=10.25)
    H = s.add('hippo_f', x=1.4, D=10.4)
    M = s.add('meerkat', x=-3.0, D=8.4)
    C = s.add('babymonkey', x=-2.6, D=9.4)
    P = s.add('parrot', x=9.0, D=RD)
    # who is where (hidden outside their scenes)
    X.hide(0.0, TFL)
    X.hide(TA2, TA2 + 12.0)
    Z.hide(0.0, TB)
    H.hide(0.0, TC)
    M.hide(0.0, TD)
    C.hide(0.0, TE + 28.0)
    P.hide(0.0, TA + 12.0)
    for a in (T, G, X, Z, H, M, C, P):
        a.hide(TEND, END)
    # Felix in the flash only, then back at the board
    X.hide(TFL + 3.2, TA2 + 12.0)
    # Cup + party crowd extras (watching / dancing)
    for (sp, x, D) in (('deer', -6.0, 10.8), ('goat', -4.6, 11.4), ('panda', -3.0, 11.0)):
        e = s.extra(sp, x, D, style='clap', react=True)
        e.hide(0.0, TF)
        e.hide(TG, TH)
        e.hide(TEND, END)
    for (sp, x, D) in (('deer', 17.0, 9.4), ('goat', 8.6, 9.8), ('panda', 18.6, 10.0), ('elephant', -8.4, 12.0)):
        e = s.extra(sp, x, D, style='dance', react=True)
        e.hide(0.0, TH)
        e.hide(TEND, END)
    part_a(s, T, G, P)
    part_flash(s, T, X, G)
    part_a2(s, T, G, X)
    part_b(s, T, G, Z, P)
    part_c(s, T, G, H, P)
    part_d(s, T, G, M)
    part_e(s, T, G, P, C)
    part_f(s, T, G, X, Z, H, M, C, P)
    part_g(s, T, G, X, Z, H, M, C, P)
    part_h(s, T, G, X, Z, H, M, C, P)
    s.thumbnail(TF + 52.6, "CAN'T HIDE?!", 'Jungle Tales', rect=(-3.4, 7.0, 10.0, -0.6, 5.6),
                faces={'giraffe': dict(mouth='wow', eyes='wide', brows='up'), 'fox': dict(mouth='o', eyes='wide', brows='up')})
    return s
