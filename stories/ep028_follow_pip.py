"""EP028 - The Tiniest Bird Who Led the Flock  (~8:32)   FLOCK KIT (engine/birdchars.py + engine/birdworld.py)

Cast (all NEW): Captain Honk (alpha goose: leather flying cap + goggles, big HONK), Pip (tiniest gosling, eggshell cap, can't fly,
copies EVERYTHING the Captain does), goslings Bee / Tuft / Dot, geese Gus + Gwen, Stella Stork (gentle giant, carries Pip),
Zip Swallow (fast, loopy), two seed-stealing parrots.
Signature sound: 'goosehonk' (+ Pip's tiny 'peep'). Palette: NEW pan-pipe lead + NEW frame-drum 'wingbeat' drums, mood 'skyward'.
Running gag: Pip copies the Captain (chest puff + peep, salute, landing pose) - payoff: the whole flock, Captain first, copies Pip.

A  (0)    giant nest tree on a snowy-mountain ledge at sunrise: eggs crack one by one, Pip's egg wobbles to the edge - pop! Captain lands
          with a gust, HONK, shows the LEAF MAP (warm sun lake beyond the mountains); first snowflake. Tease: the V in a storm.
          First lessons: the goslings flutter down - Pip jumps... nest, nest, onto the Captain's back.
A2 (42)   flying school on the mountain meadow: Captain's take-off, goslings fly; Pip: bush flop, rock drop, leaf umbrella.
          Snow! The V leaves without him - Stella Stork lands and lets Pip ride on her back.
B  (104)  above the clouds: the V, honk chain (Pip: peep), Zip Swallow's loops; Pip sees a wind lane (leaves blowing the other
          way) - the proud Captain ignores him, everyone gets blown backwards.
C  (150)  waterfall lake: splash landings, Pip falls in - he can swim! Dive for food, the jumping fish; Pip jumps and hovers a second.
D  (200)  windy red canyon: headwind; Pip guides Stella + Zip into the wind lane - they zoom past the Captain; rest on a rock arch,
          mid SUBSCRIBE, map check.
E  (258)  autumn forest at night: two parrots steal the seeds - chase; Pip alone under the stars: the stars make the map's arrow;
          he practises flapping in the moonlight and hovers.
F  (318)  STORM above the clouds: rain, lightning; a lost kite's string tangles the Captain - he turns the WRONG way and everybody
          follows! Pip jumps off Stella... falls... FLIES; frees the Captain, leads the V into the wind lane.
G  (380)  warm lotus lake at sunset: landing, the Captain gives Pip his flying cap; the Captain copies Pip's peep + chest puff.
H  (440)  lake shore at dusk: more flocks arrive, big-HONK prank, dance (<= 28 s) + SUBSCRIBE, The End.
Moral: Even the smallest can show the way - watch, learn, and never give up.
"""
import math
from engine import *
from engine.canvas import lerp, clamp
from engine.birdworld import nest_spots

TA, TA2, TB, TC, TD, TE, TF, TG, TH = 0.0, 42.0, 104.0, 150.0, 200.0, 258.0, 318.0, 380.0, 440.0
TEND = 503.0
END = TEND + 6.0 + 3.0
FLOCK = ['honk', 'gus', 'gwen', 'bee', 'tuft', 'dot']
VIS = {}


def show(names, t0, t1):
    for n in names:
        VIS.setdefault(n, []).append((t0, t1))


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


def dip(s, t, d=0.8):
    s.fade(t - d / 2, d, 'dip')


def place(a, t, x, D, h=0.0):
    a.teleport(t, x, D)
    a.rise(t, t + 0.01, h, h)


def arc(s, kind, t0, t1, frm, to, height, scale=1.0, var=0, stay=0.0, spin=0.0):
    def f(t):
        u = clamp((t - t0) / max(1e-6, t1 - t0))
        return (lerp(frm[0], to[0], u), lerp(frm[1], to[1], u), lerp(frm[2], to[2], u) + height * 4 * u * (1 - u))
    rot = (lambda t: spin * 2 * math.pi * clamp((t - t0) / max(1e-6, t1 - t0))) if spin else None
    e = (t0, t1 + stay, kind, f, scale, var)
    s.props.append(e + ((rot,) if rot else ()))


def flaps(a, t0, t1, period=2.2, on=1.0, off=0.0):
    """wing beats in pulses (glide between them)"""
    t = t0 + off
    while t < t1 - 0.2:
        a.gesture(t, min(t1, t + on), 'flap')
        t += period


def fly(s, a, t0, t1, to, h0, h1, flap=True, snd=True):
    a.glide(t0, t1, to)
    a.rise(t0, t1, h0, h1)
    if flap:
        flaps(a, t0, t1, 1.6, 1.0)
    if snd:
        s.sfx(t0, 'wingwhoosh', 0.5)


def vform(s, C, names, t0, t1, x0, x1, D, h, d=1, bob=True, flap=True):
    """V formation: names[0] leads; the others trail behind, alternating near/far rows"""
    for k, n in enumerate(names):
        a = C[n]
        row = (k + 1) // 2
        side = 1 if k % 2 else -1
        dx = -d * row * 1.35
        dD = side * row * 0.55 if k else 0.0
        hh = h + row * 0.22
        a.teleport(t0, x0 + dx, D + dD)
        a.glide(t0 + 0.01, t1, (x1 + dx, D + dD))
        a.face(t0, 0.9 * d)
        if bob:
            tt, up = t0, k % 2
            while tt < t1 - 0.01:
                tn = min(t1, tt + 1.6)
                a.rise(tt, tn, hh + (0.12 if up else -0.08), hh + (-0.08 if up else 0.12))
                tt, up = tn, 1 - up
        else:
            a.rise(t0, t1, hh, hh)
        if flap:
            flaps(a, t0, t1, 2.4, 1.1, off=0.35 * k)
        a.no_shadow(t0, t1)


def ride(P, t0, t1, carrier, dx=-0.36, dD=0.12, h=1.22):
    """Pip sits on Stella's back"""
    P.attach.append((t0, t1, carrier, dx, dD, h, True))
    P.sit(t0, t1)
    P.no_shadow(t0, t1)


def honk(s, a, t, big=1.0):
    s.sfx(t, 'goosehonk', big)
    a.squash(t, 1.1, 0.25)
    F(a, t, 'o', 'wide', 'up')


def peep(s, P, t):
    s.sfx(t, 'peep', 0.9)
    P.squash(t, 1.12, 0.2)
    F(P, t, 'o', 'wide', 'up')


def puff(s, a, t, small=False):
    """the chest puff (Captain's signature pose) - Pip copies it"""
    a.gesture(t, t + 1.6, 'hips')
    a.squash(t, 1.14 if not small else 1.2, 0.5)
    F(a, t, 'smirk', 'wide', 'sly', 'sparkle', 1.0)
    s.sfx(t + 0.1, 'stretch', 0.4 if not small else 0.25)


# ============================================================================= A: the nest tree
def part_a(s, C):
    t = TA
    H, P, G1, G2, G3 = C['honk'], C['pip'], C['bee'], C['tuft'], C['dot']
    loc = s.location(t, name='giant nest tree on a snowy mountain ledge at sunrise', sky='sunset', ground='rocky', seed=2801,
                     mountains='snow', far_style='pine', fireflies=False)
    tree = loc.add('nest_tree', x=0.0, D=11.4, scale=1.0, shake=[(t + 13.8, t + 14.8)])
    loc.add('rock', x=4.2, D=9.6, scale=1.4)
    loc.add('rock', x=-5.0, D=10.0)
    loc.add('falling_leaves') if False else None
    spots = nest_spots(tree)
    eggs = [(G1, spots[0], 2.0, 0), (G2, spots[1], 4.6, 1), (G3, spots[2], 7.2, 2)]
    show(['pip', 'bee', 'tuft', 'dot'], t, 26.2)
    show(['pip', 'bee', 'tuft', 'dot'], 29.2, TA2)
    show(['honk'], t + 13.6, TA2)
    s.title_banner(t + 0.4, t + 4.0, 'The Tiniest Bird Who Led the Flock', icon='sun')
    for (x, h) in spots:
        s.prop('nest_front', t, TA2, x, 11.0, h - 0.02, scale=1.0)
    # eggs wobble and crack one by one
    for (a, (x, h), tc, k) in eggs:
        for j in range(int((tc - t) / 0.3)):
            s.prop('goose_egg', t + j * 0.3, t + j * 0.3 + 0.3, x, 11.15, h, scale=1.3, var=1 if (j + k) % 3 else 0)
        s.prop('goose_egg', tc - 0.6, tc, x, 11.15, h, scale=1.3, var=3)
        s.sfx(tc - 0.6, 'eggcrack', 0.8)
        arc(s, 'egg_top', tc, tc + 0.8, (x, 11.1, h + 0.5), (x + (0.8 if k % 2 else -0.8), 11.0, h - 0.1), 0.7, scale=1.3, spin=1.5)
        place(a, t, x, 11.15, h)
        a.hide(t, tc)
        a.no_shadow(t, TA2)
        a.rise(tc, tc + 0.35, h - 0.3, h)
        peep(s, a, tc + 0.2)
        F(a, tc + 0.6, 'grin', 'wide', 'up', 'heart', 1.0)
    G2.spin(4.6, 5.4, 1)
    G3.sp['head_items'] = [(7.2, 9.0, 'shell_cap', 0.6, 0.62, 0)]
    G3.shake_head(8.4, 9.0)
    s.sfx(8.6, 'pop', 0.5)
    G3.sp['head_items'].append((9.0, 9.0, 'shell_cap', 0.6, 0.62, 0))
    arc(s, 'egg_top', 9.0, 9.7, (spots[2][0], 11.0, spots[2][1] + 0.9), (spots[2][0] - 1.0, 10.9, spots[2][1] - 0.5), 0.5, scale=1.1, spin=2)
    R(s, t, -3.6, 3.6, 11.4, 0.6, 6.4)
    S(s, t + 1.6, ['bee'], 'close')
    S(s, t + 4.2, ['tuft'], 'close')
    S(s, t + 6.8, ['dot'], 'close')
    # Pip's egg (top nest, speckled) wobbles hard... rolls to the edge... POP!
    px, ph = spots[3]
    tp = 12.0
    for j in range(int((tp - 9.6) / 0.25)):
        tj = 9.6 + j * 0.25
        xx = px + min(0.42, 0.09 * j) * (1 if j % 4 < 3 else 0.7)
        s.prop('goose_egg', tj, tj + 0.25, xx, 11.15, ph, scale=1.0, var=11 if j % 2 else 10)
    s.prop('goose_egg', tp - 0.4, tp, px + 0.42, 11.15, ph, scale=1.0, var=13)
    s.sfx(9.8, 'creak', 0.4)
    s.sfx(10.8, 'eggcrack', 0.6)
    s.sfx(tp - 0.4, 'eggcrack', 0.9)
    for a in (G1, G2, G3):
        a.look_at(9.6, 12.4, (px, 11.1, ph))
        F(a, 10.4, 'wow', 'wide', 'up')
    R(s, 9.6, -3.0, 3.0, 11.4, 1.8, 5.6)
    S(s, 10.8, ['pip'], 'close')
    place(P, t, px + 0.42, 11.15, ph)
    P.hide(t, tp)
    P.no_shadow(t, TA2)
    P.sp['head_items'] = [(tp, TG + 20.0, 'shell_cap', 0.6, 0.62, 0)]
    P.rise(tp, tp + 0.4, ph - 0.3, ph + 0.15)
    P.rise(tp + 0.4, tp + 0.7, ph + 0.15, ph)
    peep(s, P, tp + 0.2)
    P.walk(tp + 0.7, tp + 1.2, (px, 11.15))
    F(P, tp + 0.8, 'grin', 'heart', 'up', 'heart', 1.2)
    s.sfx(tp + 0.4, 'boing', 0.4)
    # WHOOSH - the Captain lands on the rock with a big gust; the chicks tumble back
    th = 13.6
    place(H, th, 9.0, 10.0, 3.0)
    H.glide(th, th + 1.2, (4.2, 9.6))
    H.rise(th, th + 1.2, 3.0, 0.6)
    H.gesture(th, th + 1.2, 'flap')
    H.no_shadow(th, TA2)
    s.sfx(th, 'wingwhoosh', 0.9)
    s.sfx(th + 1.0, 'wind', 0.6)
    for a in (G1, G2, G3, P):
        a.squash(th + 1.0, 0.8, 0.3)
        F(a, th + 1.0, 'wow', 'wide', 'up')
    R(s, th, -2.4, 8.0, 10.8, 0.4, 5.6, move=0.6)
    # HONK! + chest puff... Pip copies (peep)
    honk(s, H, th + 2.2)
    puff(s, H, th + 3.0)
    S(s, th + 2.0, ['honk'], 'medium')
    puff(s, P, th + 5.0, small=True)
    peep(s, P, th + 5.6)
    S(s, th + 4.8, ['pip'], 'close')
    H.look_at(th + 6.2, th + 8.0, (px, 11.1, ph))
    F(H, th + 6.4, 'smile', 'wide', 'up')
    S(s, th + 6.4, ['honk'], 'close')
    # GOAL: the leaf map - over the mountains to the warm sun lake
    tm = th + 8.2
    H.hold(tm, tm + 5.0, 'leaf_map', 'R')
    H.gesture(tm, tm + 4.6, 'hold_up', hand='R')
    s.sfx(tm, 'rustle', 0.5)
    S(s, tm, ['honk'], 'close')
    s.sfx(tm + 1.4, 'sparkle', 0.6)
    # the first snowflake lands on the Captain's beak
    arc(s, 'snowball', tm + 2.6, tm + 4.6, (5.0, 9.5, 3.4), (4.3, 9.5, 1.9), 0.1, scale=0.15)
    F(H, tm + 4.6, 'wow', 'wide', 'up', '!', 1.0)
    s.sfx(tm + 4.6, 'ding', 0.5)
    S(s, tm + 4.0, ['honk'], 'close')
    # tease (3 s): the storm far ahead
    dip(s, 26.2, 0.6)
    tease = s.location(26.2, name='storm above the clouds (tease)', sky='night', ground='clouds', seed=2809, far_trees=False,
                       fireflies=False, rain=[(26.0, 29.6)])
    tease.storm_sky = True
    tease.add('sky_below', D0=12.0, speed=8.0, sky='night')
    tease.add('lightning', x=0.0, D=30.0, strikes=[(27.0, 4.0), (28.4, -6.0)])
    s.sfx(27.0, 'thunder', 0.8)
    show(['gus', 'gwen', 'stella'], 26.2, 29.2)
    vform(s, C, ['honk', 'gus', 'gwen', 'stella'], 26.2, 29.2, -1.0, 1.0, 10.0, 3.0)
    for n in ('honk', 'gus', 'gwen', 'stella'):
        F(C[n], 26.2, 'wow', 'wide', 'up', 'sweat', 2.0)
    R(s, 26.2, -6.5, 3.0, 10.4, 1.6, 6.2)
    dip(s, 29.2, 0.6)
    s.location(29.2, **{}) if False else None
    s.scenes.append((29.2, loc))
    s.scenes.sort(key=lambda a: a[0])
    # back at the tree - time for the first lesson: the goslings flutter down to the rock ledge
    t1 = 29.4
    place(H, t1, 4.2, 9.6, 0.6)
    H.gesture(t1, t1 + 1.6, 'come_here')
    honk(s, H, t1 + 0.3, 0.7)
    S(s, t1, ['honk'], 'medium')
    downs = [(G1, spots[0], (-1.4, 9.4)), (G2, spots[1], (0.6, 9.2)), (G3, spots[2], (2.2, 9.0))]
    for k, (a, (x, h), to) in enumerate(downs):
        tk = t1 + 1.8 + 1.3 * k
        fly(s, a, tk, tk + 1.3, to, h, 0.0, snd=False)
        s.sfx(tk, 'flap', 0.6)
        F(a, tk, 'grin', 'wide', 'up')
    G2.fall(t1 + 4.4, 1.0)
    s.sfx(t1 + 4.4, 'thump', 0.4)
    R(s, t1 + 1.8, -3.0, 4.0, 10.0, -0.3, 4.6)
    # Pip: flap flap... jumps - falls into the nest below - bounces - lands on the Captain's back
    tp2 = t1 + 6.4
    P.gesture(tp2, tp2 + 1.2, 'flap')
    s.sfx(tp2, 'flap', 0.5)
    F(P, tp2, 'grin', 'wide', 'angry')
    S(s, tp2, ['pip'], 'close')
    P.leap(tp2 + 1.3, tp2 + 2.0, (spots[2][0], 11.15), 0.5)
    P.rise(tp2 + 1.3, tp2 + 2.0, ph, spots[2][1])
    s.sfx(tp2 + 1.4, 'whoosh_down', 0.7)
    s.sfx(tp2 + 2.0, 'boing', 0.7)
    P.leap(tp2 + 2.0, tp2 + 2.8, (spots[1][0], 11.15), 0.6)
    P.rise(tp2 + 2.0, tp2 + 2.8, spots[2][1], spots[1][1])
    s.sfx(tp2 + 2.8, 'boing', 0.8)
    P.leap(tp2 + 2.8, tp2 + 3.8, (4.1, 9.55), 0.9)
    P.rise(tp2 + 2.8, tp2 + 3.8, spots[1][1], 1.65)
    s.sfx(tp2 + 3.8, 'thump', 0.6)
    F(P, tp2 + 1.4, 'wow', 'wide', 'up')
    R(s, tp2 + 1.3, -3.4, 5.6, 10.6, 0.6, 5.6)
    H.squash(tp2 + 3.8, 0.85, 0.3)
    F(H, tp2 + 3.9, 'wow', 'wide', 'up', '!', 1.0)
    P.sit(tp2 + 3.8, TA2)
    P.attach.append((tp2 + 3.8, TA2, H, -0.34, 0.12, 0.95, True))
    F(P, tp2 + 4.2, 'grin', 'wide', 'up', 'heart', 1.0)
    S(s, tp2 + 3.8, ['honk', 'pip'], 'medium')


# ============================================================================= A2: flying school
def part_a2(s, C):
    t = TA2
    H, P, ST = C['honk'], C['pip'], C['stella']
    G = [C['bee'], C['tuft'], C['dot']]
    dip(s, t)
    loc = s.location(t, name='flying school on the mountain meadow', sky='day', ground='grass', seed=2802, mountains='snow',
                     far_style='pine', fireflies=False, snow=False)
    loc.add('bush', x=-2.6, D=10.2, scale=1.3)
    loc.add('rock', x=4.6, D=10.6, scale=1.8)
    loc.add('flowers', x=0.0, D=9.0, n=14, w=10.0)
    loc.add('tree', x=-11.0, D=13.0)
    loc.add('tree', x=12.0, D=13.6)
    show(['honk', 'bee', 'tuft', 'dot'], t, 89.8)
    show(['pip'], t, TB)
    show(['gus', 'gwen'], t, 89.8)
    place(H, t, 0.0, 9.6)
    for k, (n, x) in enumerate((('bee', -5.0), ('tuft', -4.0), ('dot', -3.0), ('pip', -2.0))):
        place(C[n], t, x, 9.2)
        C[n].face(t, 0.6)
    place(C['gus'], t, -8.0, 11.4)
    place(C['gwen'], t, 8.0, 11.6)
    for n in ('gus', 'gwen'):
        C[n].face(t, 0.4 if C[n] is C['gus'] else -0.4)
    # the Captain's show-off take-off: waddle-run, flap, up, loop, landing pose
    H.waddle(t + 0.4, t + 2.2, (3.0, 9.6))
    s.sfx(t + 0.4, 'step', 0.4)
    S(s, t, ['honk'], 'medium', move=0.5)
    fly(s, H, t + 2.2, t + 4.4, (7.0, 10.0), 0.0, 3.4)
    H.spin(t + 4.4, t + 5.4, 1)
    s.sfx(t + 4.4, 'whoosh_up', 0.7)
    fly(s, H, t + 5.4, t + 7.4, (1.0, 9.6), 3.4, 0.0)
    H.gesture(t + 7.4, t + 9.0, 'arms_up')
    F(H, t + 7.4, 'grin', 'wide', 'up', 'sparkle', 1.0)
    s.sfx(t + 7.5, 'tada', 0.6)
    R(s, t + 2.2, -3.0, 9.0, 10.4, -0.3, 5.4, move=0.6)
    S(s, t + 7.2, ['honk'], 'medium')
    # Pip copies the landing pose (without flying)
    P.gesture(t + 9.0, t + 10.6, 'arms_up')
    peep(s, P, t + 9.2)
    S(s, t + 9.0, ['pip'], 'close')
    s.sfx(t + 9.6, 'giggle', 0.5)
    # goslings take off one by one and circle
    for k, a in enumerate(G):
        tk = t + 11.0 + 1.6 * k
        a.waddle(tk, tk + 0.8, (a.track.last()[0] + 1.2, 9.4))
        fly(s, a, tk + 0.8, tk + 3.0, (2.0 + 2.0 * k, 10.6), 0.0, 2.2 + 0.4 * k)
        F(a, tk, 'grin', 'wide', 'up')
        s.sfx(tk + 0.9, 'tiny_cheer', 0.4)
    R(s, t + 11.0, -6.0, 8.0, 10.4, -0.3, 5.0)
    for k, a in enumerate(G):
        tk = t + 16.0
        fly(s, a, tk, tk + 4.0, (-4.0 + 3.0 * k, 10.8), 2.2 + 0.4 * k, 2.6 + 0.3 * k, snd=False)
        fly(s, a, tk + 4.0, tk + 7.0, (-6.0 + 2.0 * k, 11.0), 2.6 + 0.3 * k, 0.0, snd=False)
    S(s, t + 16.0, ['bee', 'tuft', 'dot'], 'full')
    # attempt 1: waddle-run, flap... flop into the bush
    ta = t + 19.0
    P.waddle(ta, ta + 1.6, (-3.6, 9.6))
    P.gesture(ta, ta + 1.6, 'flap')
    s.sfx(ta, 'flap', 0.5)
    F(P, ta, 'grin', 'wide', 'angry')
    P.leap(ta + 1.6, ta + 2.3, (-2.7, 10.0), 0.4)
    P.hide(ta + 2.3, ta + 4.0)
    s.sfx(ta + 2.3, 'rustle', 0.9)
    S(s, ta - 0.2, ['pip'], 'medium', move=0.4)
    R(s, ta + 2.0, -5.0, 0.0, 10.2, -0.3, 2.6)
    place(P, ta + 4.0, -2.6, 9.7)
    P.rise(ta + 4.0, ta + 4.4, 0.6, 0.0)
    F(P, ta + 4.0, 'wavy', 'dizzy', 'up', 'stars', 1.4)
    s.sfx(ta + 4.0, 'pop', 0.6)
    C['bee'].laugh(ta + 4.4, ta + 5.8)
    S(s, ta + 4.0, ['pip'], 'close')
    # attempt 2: climbs the big rock, jumps flapping... drops like a stone
    tb = ta + 6.2
    P.waddle(tb, tb + 1.4, (4.0, 10.4))
    P.climb(tb + 1.4, tb + 3.0, 0.0, 0.95)
    s.sfx(tb + 1.6, 'scratch', 0.5)
    S(s, tb, ['pip'], 'medium', move=0.4)
    P.gesture(tb + 3.2, tb + 4.0, 'arms_up')
    F(P, tb + 3.2, 'grin', 'wide', 'up')
    P.leap(tb + 4.0, tb + 4.9, (3.0, 9.8), 0.6)
    P.rise(tb + 4.0, tb + 4.9, 0.95, 0.0)
    P.gesture(tb + 4.0, tb + 4.9, 'flap')
    s.sfx(tb + 4.1, 'whoosh_down', 0.8)
    s.sfx(tb + 4.9, 'thump', 0.8)
    P.fall(tb + 4.9, 1.4)
    R(s, tb + 3.0, 1.0, 6.0, 10.2, -0.3, 3.0)
    S(s, tb + 5.0, ['pip'], 'close')
    # attempt 3: a big leaf as umbrella - a breeze lifts him... and drops him on Gus
    tc = tb + 7.0
    P.hold(tc, tc + 4.2, 'leaf', 'R')
    P.gesture(tc, tc + 4.2, 'hold_up', hand='R')
    s.sfx(tc + 0.6, 'wind', 0.6)
    P.rise(tc + 0.8, tc + 2.4, 0.0, 1.4)
    P.glide(tc + 0.8, tc + 3.6, (-1.0, 10.4))
    F(P, tc + 1.0, 'laugh', 'wide', 'up', 'heart', 1.0)
    s.sfx(tc + 1.0, 'tiny_cheer', 0.5)
    P.rise(tc + 2.4, tc + 3.6, 1.4, 0.2)
    S(s, tc, ['pip'], 'medium', move=0.5)
    P.no_shadow(tc + 0.8, tc + 3.6)
    s.sfx(tc + 3.6, 'thump', 0.6)
    P.fall(tc + 3.6, 1.2)
    F(P, tc + 5.0, 'frown', 'open', 'sad')
    S(s, tc + 3.4, ['pip'], 'close')
    # snow starts - time to go! The V takes off... Pip is left behind
    tv = tc + 6.4
    s.prop('snowball', tv, tv + 0.01, 0, 9, 0, scale=0.0)
    honk(s, H, tv)
    H.gesture(tv + 0.4, tv + 1.8, 'point', at='right')
    S(s, tv, ['honk'], 'medium')
    vform(s, C, FLOCK, tv + 2.0, tv + 9.0, -2.0, 14.0, 10.4, 1.0)
    for n in FLOCK:
        C[n].rise(tv + 2.0, tv + 3.0, 0.0, 1.2)
    s.sfx(tv + 2.0, 'wingwhoosh', 0.8)
    s.sfx(tv + 2.6, 'goosehonk', 0.6)
    R(s, tv + 2.0, -6.0, 10.0, 10.8, -0.3, 6.0, move=0.8)
    place(P, tv + 2.0, -4.6, 9.4)
    P.waddle(tv + 4.0, tv + 6.4, (-0.6, 9.4))
    P.gesture(tv + 6.4, tv + 7.6, 'wave')
    peep(s, P, tv + 6.6)
    S(s, tv + 4.0, ['pip'], 'medium', move=0.4)
    P.cry(tv + 7.8, tv + 9.2)
    s.sfx(tv + 8.0, 'aww', 0.6)
    S(s, tv + 7.6, ['pip'], 'close')
    # Stella Stork glides in on her long wings, lands softly, kneels - hop on!
    ts = tv + 9.6
    show(['stella'], ts, TB)
    place(ST, ts, -12.0, 10.4, 4.0)
    ST.no_shadow(ts, ts + 3.0)
    fly(s, ST, ts, ts + 2.6, (1.6, 9.8), 4.0, 0.0, flap=False)
    ST.gesture(ts, ts + 2.6, 'arms_up')
    s.sfx(ts + 2.6, 'step', 0.4)
    R(s, ts, -10.0, 4.0, 10.6, -0.3, 6.6, move=0.6)
    F(P, ts + 2.0, 'wow', 'wide', 'up', '!', 1.0)
    S(s, ts + 2.6, ['stella', 'pip'], 'medium')
    ST.sit(ts + 3.6, ts + 6.2)
    ST.gesture(ts + 3.8, ts + 5.4, 'come_here')
    F(ST, ts + 3.8, 'smile', 'wide', 'up', 'heart', 1.0)
    P.hop(ts + 5.4, ts + 6.2, (1.5, 9.7), height=0.9)
    s.sfx(ts + 5.6, 'boing', 0.5)
    ride(P, ts + 6.2, TB, ST, h=1.15)
    S(s, ts + 5.0, ['stella', 'pip'], 'close')
    peep(s, P, ts + 6.6)
    P.gesture(ts + 6.6, ts + 8.0, 'arms_up')
    fly(s, ST, ts + 7.2, ts + 10.4, (12.0, 10.6), 0.0, 3.2)
    ST.no_shadow(ts + 7.2, TB)
    S(s, ts + 7.2, ['stella'], 'medium', move=0.6)
    s.sfx(ts + 7.4, 'wingwhoosh', 0.8)


# ============================================================================= B: above the clouds
def sky_scene(s, t, name, seed, sky='day', speed=5.0, storm=False, rain=None):
    loc = s.location(t, name=name, sky=sky, ground='clouds', seed=seed, far_trees=False, fireflies=False, mountains='snow',
                     rain=rain or False)
    loc.add('sky_below', D0=12.5, speed=speed, sky='night' if sky == 'night' else sky)
    if storm:
        loc.storm_sky = True
    return loc


def part_b(s, C):
    t = TB
    H, P, ST, Z = C['honk'], C['pip'], C['stella'], C['zip']
    dip(s, t)
    loc = sky_scene(s, t, 'high above the clouds - the long flight', 2803)
    loc.add('flock_far', x0=-30.0, x1=30.0, D=40.0, h=9.0, t0=t, t1=t + 40.0, n=7)
    loc.add('wind_lane', x0=-6.0, x1=10.0, D=10.4, h=2.0, on=[(t + 18.0, t + 34.0)], dir=-1)
    show(FLOCK + ['stella', 'pip'], t, TC)
    show(['zip'], t + 8.0, TC)
    vform(s, C, FLOCK, t, t + 40.0, 0.0, 4.0, 10.2, 3.2)
    place(ST, t, -12.0, 10.6, 2.4)
    ST.no_shadow(t, TC)
    fly(s, ST, t, t + 6.0, (-6.0, 10.8), 2.4, 3.4)
    ride(P, t - 0.05, TC, ST, h=1.15)
    R(s, t, -8.0, 6.0, 10.6, 0.6, 7.4)
    s.sfx(t + 0.4, 'wind', 0.5)
    # the honk chain: Captain, Gus, Gwen, goslings (tiny honks)... and Pip: peep
    th = t + 3.0
    honk(s, H, th)
    S(s, th, ['honk'], 'medium')
    for k, n in enumerate(('gus', 'gwen', 'bee', 'tuft', 'dot')):
        s.sfx(th + 1.0 + 0.5 * k, 'goosehonk', 0.5 - 0.06 * k)
        C[n].squash(th + 1.0 + 0.5 * k, 1.1, 0.2)
    S(s, th + 1.0, ['gus', 'gwen', 'bee'], 'medium')
    peep(s, P, th + 4.0)
    S(s, th + 3.8, ['stella', 'pip'], 'medium')
    F(H, th + 5.0, 'smirk', 'wide', 'sly')
    S(s, th + 5.0, ['honk'], 'close')
    # Zip Swallow zooms in: loop around Stella, upside-down, high five with Pip
    tz = t + 8.0
    place(Z, tz, -14.0, 9.6, 4.6)
    Z.no_shadow(tz, TC)
    fly(s, Z, tz, tz + 1.4, (-7.0, 9.6), 4.6, 3.6, flap=False)
    s.sfx(tz, 'whoosh', 0.8)
    Z.spin(tz + 1.4, tz + 2.4, 2)
    fly(s, Z, tz + 1.4, tz + 2.4, (-5.6, 9.8), 3.6, 4.4, flap=False)
    fly(s, Z, tz + 2.4, tz + 3.4, (-7.4, 9.9), 4.4, 3.4, flap=False)
    s.sfx(tz + 1.6, 'whoosh_up', 0.6)
    F(Z, tz, 'grin', 'wide', 'up')
    R(s, tz, -14.0, -2.0, 10.0, 1.4, 6.6, move=0.4)
    Z.gesture(tz + 3.6, tz + 4.6, 'high_five' if False else 'wave')
    P.gesture(tz + 3.6, tz + 4.6, 'wave')
    peep(s, P, tz + 3.8)
    S(s, tz + 3.4, ['zip', 'pip'], 'medium')
    flaps(Z, tz + 3.4, TC, 1.2, 0.8)
    Z.glide(tz + 3.4, t + 40.0, (-5.0, 9.9))
    Z.rise(tz + 3.4, t + 40.0, 3.4, 3.6)
    # Pip copies the Captain's salute from Stella's back - nearly falls off
    H.gesture(t + 14.0, t + 15.6, 'salute')
    S(s, t + 14.0, ['honk'], 'close')
    P.gesture(t + 15.8, t + 17.0, 'salute')
    P.squash(t + 16.6, 0.8, 0.3)
    s.sfx(t + 16.6, 'boing', 0.4)
    F(P, t + 16.6, 'wow', 'wide', 'up', 'sweat', 1.0)
    F(ST, t + 16.8, 'wow', 'wide', 'up')
    S(s, t + 15.6, ['pip'], 'close')
    # the wind lane: leaves blowing the other way down there - Pip points - the Captain ignores him
    R(s, t + 18.0, -6.0, 10.0, 10.4, 0.6, 4.4)
    s.sfx(t + 18.2, 'wind', 0.7)
    P.gesture(t + 20.4, t + 22.4, 'point', at=(2.0, 10.4, 2.0))
    peep(s, P, t + 20.6)
    peep(s, P, t + 21.4)
    S(s, t + 20.2, ['stella', 'pip'], 'medium')
    H.gesture(t + 22.6, t + 24.4, 'shake' if False else 'hips')
    H.shake_head(t + 22.6, t + 23.6)
    F(H, t + 22.6, 'smirk', 'open', 'sly')
    honk(s, H, t + 24.0, 0.6)
    S(s, t + 22.4, ['honk'], 'medium')
    # HEADWIND: everyone blown backwards, feathers fly
    tw = t + 26.0
    s.sfx(tw, 'stormwind', 0.9)
    for k, n in enumerate(FLOCK):
        a = C[n]
        x, D, h = a.world_pos(tw)
        a.glide(tw, tw + 3.0, (x - 6.0, D))
        F(a, tw, 'wow', 'wide', 'up', 'sweat', 2.0)
        arc(s, 'feather', tw + 0.2 * k, tw + 2.4 + 0.2 * k, (x, D - 0.1, h + 1.0), (x - 5.0, D - 0.1, h + 2.4), 0.6, scale=1.2, spin=2)
    R(s, tw, -8.0, 8.0, 10.6, 0.6, 7.0)
    S(s, tw + 2.6, ['honk', 'gus'], 'medium')
    for n in ('honk', 'gus', 'gwen', 'bee', 'tuft', 'dot'):
        x, D, h = C[n].world_pos(tw + 3.0)
        C[n].glide(tw + 3.1, t + 40.0, (x + 3.0, D))
    # the Captain signals: down to the lake!
    H.gesture(t + 32.0, t + 33.6, 'point', at=(0.0, 9.0, 0.0))
    honk(s, H, t + 32.2)
    S(s, t + 31.8, ['honk'], 'close')
    for n in FLOCK + ['stella', 'zip']:
        a = C[n]
        x, D, h = a.world_pos(t + 40.0)
        a.rise(t + 40.0, t + 46.0, h, h - 2.4)
    R(s, t + 34.0, -10.0, 8.0, 10.4, 0.6, 7.0, move=1.0)
    S(s, t + 38.0, ['tuft', 'dot', 'bee'], 'medium')
    S(s, t + 42.0, ['stella', 'pip', 'zip'], 'medium')


# ============================================================================= C: waterfall lake
def part_c(s, C):
    t = TC
    H, P, ST, Z = C['honk'], C['pip'], C['stella'], C['zip']
    dip(s, t)
    loc = s.location(t, name='mountain lake under a waterfall', sky='day', ground='grass', seed=2804, mountains='green',
                     fireflies=False)
    loc.add('waterfall', x=2.0, D=24.0, scale=1.4)
    loc.add('pond', x=1.0, D=13.0, r=7.0, rd=2.6, lilies=0)
    loc.add('reeds', x=-7.4, D=10.6)
    loc.add('fern', x=8.6, D=10.4)
    loc.add('pine' if False else 'tree', x=-12.0, D=13.6)
    show(FLOCK + ['stella', 'pip', 'zip'], t, TD)
    swim = {'honk': (0.0, 12.0), 'gus': (-2.4, 12.8), 'gwen': (2.6, 13.2), 'bee': (-1.0, 13.8), 'tuft': (1.4, 14.2), 'dot': (3.6, 12.4)}
    for k, (n, (x, D)) in enumerate(swim.items()):
        a = C[n]
        tk = t + 0.4 * k
        place(a, t, x - 8.0, D, 3.0)
        a.no_shadow(t, TD)
        a.glide(tk, tk + 2.4, (x, D))
        a.rise(tk, tk + 2.4, 3.0, 0.0)
        a.gesture(tk, tk + 2.4, 'arms_up')
        a.mode(tk + 2.4, TD - 8.0, 'swim')
        a.ok_water = getattr(a, 'ok_water', []) + [(tk + 1.4, tk + 2.6)]
        s.sfx(tk + 2.4, 'splash', 0.6)
    s.prop('splash', t + 2.4, t + 3.0, 0.0, 11.9, 0.0, scale=1.6)
    R(s, t, -9.0, 7.0, 12.4, -0.3, 6.0)
    # the Captain's landing = water-ski slide; goslings = belly flops
    H.slide(t + 2.4, t + 3.6, (1.0, 12.0))
    S(s, t + 3.0, ['honk'], 'medium')
    for k, n in enumerate(('bee', 'tuft', 'dot')):
        C[n].squash(t + 4.4 + 0.4 * k, 0.7, 0.3)
        s.sfx(t + 4.4 + 0.4 * k, 'sploosh', 0.6)
    S(s, t + 4.4, ['bee', 'tuft', 'dot'], 'medium')
    # Stella lands on the shore (long legs), Pip slides off her back - SPLOOSH - and floats! He can swim!
    place(ST, t, -14.0, 10.4, 4.0)
    ST.no_shadow(t, t + 8.0)
    fly(s, ST, t + 2.0, t + 6.0, (-6.6, 10.2), 4.0, 0.0, flap=False)
    ST.gesture(t + 2.0, t + 6.0, 'arms_up')
    ride(P, t, t + 7.0, ST, h=1.15)
    S(s, t + 6.0, ['stella', 'pip'], 'medium')
    P.leap(t + 7.0, t + 8.0, (-4.6, 10.9), 0.8)
    P.rise(t + 7.0, t + 8.0, 1.3, 0.0)
    P.mode(t + 8.0, TD - 8.0, 'swim')
    P.no_shadow(t + 7.0, TD)
    s.sfx(t + 7.1, 'whoosh_down', 0.6)
    s.sfx(t + 8.0, 'sploosh', 0.9)
    s.prop('splash', t + 8.0, t + 8.6, -4.6, 10.8, 0.0, scale=1.2)
    F(P, t + 8.2, 'wow', 'wide', 'up', 'sweat', 1.0)
    R(s, t + 7.0, -8.0, -1.0, 10.8, -0.3, 3.0)
    F(P, t + 10.0, 'laugh', 'wide', 'up', 'heart', 1.4)
    peep(s, P, t + 10.2)
    P.glide(t + 10.6, t + 13.0, (-2.6, 11.4))
    S(s, t + 9.8, ['pip'], 'close')
    S(s, t + 12.0, ['pip'], 'medium', move=0.4)
    # dive for food: the Captain dips his head (tail up) - Pip copies - pops up with a weed beard
    H.glide(t + 13.0, t + 14.0, (-0.6, 11.8))
    H.squash(t + 14.0, 0.6, 1.4)
    s.sfx(t + 14.0, 'blub', 0.7)
    s.sfx(t + 15.4, 'bubbles', 0.5)
    S(s, t + 13.6, ['honk'], 'medium')
    P.squash(t + 16.0, 0.5, 1.2)
    s.sfx(t + 16.0, 'blub', 0.6)
    s.on_actor('seaweed_hat', t + 17.2, t + 22.0, P, dh=0.4, scale=1.0)
    F(P, t + 17.2, 'grin', 'wide', 'up')
    s.sfx(t + 17.2, 'pop', 0.6)
    S(s, t + 15.8, ['pip'], 'close')
    C['tuft'].laugh(t + 18.2, t + 19.6)
    C['gwen'].laugh(t + 18.2, t + 19.6)
    s.sfx(t + 18.4, 'giggle', 0.6)
    S(s, t + 18.2, ['tuft', 'gwen'], 'medium')
    # the big fish jumps over the Captain - SPLASH in his face
    tf = t + 21.0
    arc(s, 'fish', tf, tf + 1.4, (2.6, 12.1, 0.0), (-1.6, 11.9, 0.0), 2.4, scale=2.6, spin=0.6)
    s.sfx(tf, 'splash', 0.7)
    s.sfx(tf + 1.4, 'splash', 0.9)
    s.prop('splash', tf + 1.4, tf + 2.0, -0.6, 11.7, 0.0, scale=1.6)
    F(H, tf + 1.5, 'wow', 'closed', 'up', 'sweat', 1.2)
    H.shake_head(tf + 1.8, tf + 2.8)
    R(s, tf - 0.2, -4.0, 5.0, 12.0, -0.3, 3.8)
    S(s, tf + 1.6, ['honk'], 'close')
    for n in ('gus', 'gwen', 'bee', 'tuft', 'dot'):
        C[n].laugh(tf + 3.0, tf + 4.4)
    s.sfx(tf + 3.0, 'laugh', 0.6)
    S(s, tf + 3.0, ['gus', 'bee', 'dot'], 'medium')
    # Pip copies the fish jump: jumps out of the water flapping... and HOVERS for a second!
    tj = t + 27.0
    P.gesture(tj, tj + 3.0, 'flap')
    s.sfx(tj, 'flap', 0.7)
    P.rise(tj, tj + 0.8, 0.0, 0.9)
    P.rise(tj + 0.8, tj + 2.2, 0.9, 1.0)
    P.rise(tj + 2.2, tj + 3.0, 1.0, 0.0)
    s.sfx(tj + 3.0, 'sploosh', 0.7)
    F(P, tj + 0.8, 'wow', 'wide', 'up', '!', 1.2)
    S(s, tj, ['pip'], 'medium')
    place(Z, t, 6.0, 10.4)
    Z.hold(t, t + 0.01, 'seed_pile', 'R') if False else None
    Z.gesture(tj + 1.2, tj + 2.6, 'cheer')
    s.sfx(tj + 1.4, 'tiny_cheer', 0.7)
    F(Z, tj + 1.2, 'grin', 'wide', 'up')
    F(H, tj + 1.4, 'wow', 'wide', 'up', '?', 1.2)
    S(s, tj + 1.6, ['honk'], 'close')
    S(s, tj + 3.0, ['zip'], 'medium')
    # snow on the water - take off! running across the water, spray
    tt = t + 33.0
    honk(s, H, tt)
    S(s, tt, ['honk'], 'medium')
    for k, n in enumerate(FLOCK):
        a = C[n]
        x, D, h = a.world_pos(tt + 1.0)
        a.glide(tt + 1.0 + 0.3 * k, tt + 3.0 + 0.3 * k, (x + 3.0, D))
        a.gesture(tt + 1.0 + 0.3 * k, tt + 3.0 + 0.3 * k, 'flap')
        s.sfx(tt + 1.0 + 0.3 * k, 'squirt', 0.4)
        fly(s, a, tt + 3.0 + 0.3 * k, tt + 7.0 + 0.3 * k, (x + 12.0, D + 1.0), 0.0, 4.0, snd=False)
    s.sfx(tt + 1.0, 'wingwhoosh', 0.8)
    R(s, tt + 1.0, -6.0, 10.0, 12.4, -0.3, 5.6, move=0.8)
    P.walk(tt + 1.6, tt + 3.0, (-5.0, 10.4)) if False else None
    P.leap(tt + 2.0, tt + 3.0, (-6.4, 10.1), 0.4)
    ride(P, tt + 3.0, TD, ST, h=1.15)
    s.sfx(tt + 2.4, 'boing', 0.5)
    S(s, tt + 2.0, ['stella', 'pip'], 'medium')
    ST.sit(tt + 2.0, tt + 3.4)
    fly(s, ST, tt + 4.2, tt + 8.6, (8.0, 12.0), 0.0, 4.4)
    ST.no_shadow(tt + 4.2, TD)
    Z.waddle(tt + 4.0, tt + 4.8, (7.0, 10.4)) if False else None
    fly(s, Z, tt + 4.6, tt + 8.6, (10.0, 11.0), 0.0, 4.0)
    Z.no_shadow(tt + 4.6, TD)
    S(s, tt + 4.6, ['stella', 'pip'], 'medium', move=0.6)
    R(s, tt + 8.6, -6.0, 14.0, 14.0, 0.0, 9.0, move=1.2)


# ============================================================================= D: the windy canyon
def part_d(s, C):
    t = TD
    H, P, ST, Z = C['honk'], C['pip'], C['stella'], C['zip']
    dip(s, t)
    loc = s.location(t, name='windy red rock canyon', sky='day', ground='canyon', seed=2805, fireflies=False, far_trees=False)
    loc.add('red_mesa', x=-14.0, D=20.0)
    loc.add('red_mesa', x=16.0, D=22.0)
    loc.add('rock_arch', x=14.0, D=12.6)
    loc.add('cactus', x=-6.0, D=10.0)
    loc.add('wind_lane', x0=-16.0, x1=16.0, D=10.0, h=1.4, on=[(t + 12.0, t + 36.0)], dir=1)
    show(FLOCK + ['stella', 'pip', 'zip'], t, TE)
    vform(s, C, FLOCK, t, t + 30.0, -6.0, -3.0, 11.2, 3.6)
    place(ST, t, -14.0, 10.6, 2.6)
    ST.no_shadow(t, TE)
    ST.glide(t, t + 12.0, (-12.0, 10.6))
    ST.rise(t, t + 12.0, 2.6, 2.8)
    flaps(ST, t, t + 12.0, 2.6, 1.0)
    ride(P, t, TE, ST, h=1.15)
    place(Z, t, -15.4, 10.2, 3.4)
    Z.no_shadow(t, TE)
    Z.glide(t, t + 12.0, (-13.4, 10.2))
    Z.rise(t, t + 12.0, 3.4, 3.4)
    flaps(Z, t, t + 12.0, 1.2, 0.8)
    s.sfx(t + 0.2, 'stormwind', 0.8)
    s.sfx(t + 4.0, 'wind', 0.7)
    R(s, t, -12.0, 4.0, 11.0, 0.6, 7.4)
    # the headwind: the Captain's cheeks flap, goggles slide, he hardly moves
    for n in FLOCK:
        F(C[n], t + 2.0, 'wavy', 'wide', 'up', 'sweat', 2.0)
    S(s, t + 3.0, ['honk'], 'close')
    H.gesture(t + 5.0, t + 8.0, 'flap')
    s.sfx(t + 5.0, 'flap', 0.7)
    S(s, t + 6.0, ['bee', 'tuft', 'dot'], 'medium')
    F(C['dot'], t + 7.0, 'cry', 'cry', 'sad')
    s.sfx(t + 7.2, 'aww', 0.4)
    # Pip spots the wind lane low down: leaves and dust zoom FORWARD there
    R(s, t + 10.0, -14.0, 4.0, 10.2, 0.0, 4.6)
    s.sfx(t + 12.2, 'whoosh', 0.6)
    F(P, t + 12.6, 'grin', 'wide', 'up', 'idea', 1.2)
    s.sfx(t + 12.6, 'ding', 0.6)
    S(s, t + 12.4, ['stella', 'pip'], 'close')
    P.gesture(t + 14.0, t + 15.6, 'point', at=(0.0, 9.0, 0.0))
    peep(s, P, t + 14.2)
    F(ST, t + 15.0, 'smile', 'wide', 'up')
    ST.nod(t + 15.0, t + 15.8)
    S(s, t + 14.0, ['stella', 'pip'], 'medium')
    # Stella + Pip + Zip drop into the lane - and ZOOM past the whole flock
    tz = t + 16.6
    ST.glide(tz, tz + 1.0, (-11.0, 10.2))
    ST.rise(tz, tz + 1.0, 2.8, 1.4)
    Z.glide(tz, tz + 1.0, (-12.0, 9.9))
    Z.rise(tz, tz + 1.0, 3.4, 1.8)
    ST.glide(tz + 1.0, tz + 6.0, (8.0, 10.2))
    Z.glide(tz + 1.0, tz + 6.0, (6.6, 9.9))
    ST.gesture(tz + 1.0, tz + 6.0, 'arms_up')
    s.sfx(tz + 1.0, 'whoosh', 0.9)
    s.sfx(tz + 1.4, 'wingwhoosh', 0.6)
    F(P, tz + 1.0, 'laugh', 'wide', 'up', 'heart', 1.4)
    F(Z, tz + 1.0, 'laugh', 'wide', 'up')
    R(s, tz, -12.0, 6.0, 10.6, 0.0, 6.6, move=1.0)
    S(s, tz + 3.0, ['stella', 'pip'], 'medium')
    # the Captain's beak drops... the flock looks at him... he puffs his chest - and follows
    F(H, tz + 5.0, 'wow', 'wide', 'up', '!', 1.2)
    S(s, tz + 4.8, ['honk'], 'close')
    for n in ('gus', 'gwen', 'bee'):
        C[n].look_at(tz + 6.4, tz + 8.0, (-3.0, 11.2, 3.6))
    S(s, tz + 6.4, ['gus', 'gwen'], 'medium')
    puff(s, H, tz + 8.0)
    honk(s, H, tz + 9.0, 0.6)
    S(s, tz + 8.0, ['honk'], 'medium')
    vform(s, C, FLOCK, t + 30.0, t + 36.0, -3.0, 10.0, 10.4, 1.6)
    s.sfx(t + 30.0, 'whoosh', 0.7)
    R(s, t + 30.0, -6.0, 14.0, 10.8, 0.0, 6.6, move=1.0)
    # rest on the rock arch
    tr = t + 36.0
    arch_top = 3.0
    for k, n in enumerate(FLOCK):
        a = C[n]
        x, D, h = a.world_pos(tr)
        to = (11.6 + 0.8 * k, 12.3)
        a.glide(tr, tr + 2.0, to)
        a.rise(tr, tr + 2.0, h, arch_top)
        a.rise(tr + 2.0, TE, arch_top, arch_top)
    ST.glide(tr, tr + 2.4, (10.6, 12.3))
    ST.rise(tr, tr + 2.4, 1.4, arch_top)
    ST.rise(tr + 2.4, TE, arch_top, arch_top)
    Z.glide(tr, tr + 2.4, (9.6, 12.3))
    Z.rise(tr, tr + 2.4, 1.8, arch_top)
    Z.rise(tr + 2.4, TE, arch_top, arch_top)
    R(s, tr, 6.0, 18.0, 12.4, 1.6, 7.6, move=0.8)
    # mid SUBSCRIBE - calm: the Captain checks the leaf map; Pip copies with a leaf upside-down
    s.subscribe(tr + 4.0, 'honk')
    H.hold(tr + 3.0, tr + 9.0, 'leaf_map', 'R')
    H.gesture(tr + 3.0, tr + 9.0, 'hold_up', hand='R')
    F(H, tr + 3.0, 'frown', 'wide', 'up')
    S(s, tr + 3.0, ['honk'], 'medium')
    P.hold(tr + 5.0, tr + 10.0, 'leaf', 'L')
    P.gesture(tr + 5.0, tr + 10.0, 'hold_up', hand='L')
    F(P, tr + 5.0, 'frown', 'wide', 'up')
    S(s, tr + 5.0, ['pip'], 'close')
    H.look_at(tr + 8.0, tr + 10.0, (10.6, 12.3, 4.0))
    F(H, tr + 8.0, 'smile', 'wide', 'up')
    S(s, tr + 8.0, ['honk', 'pip'], 'medium')
    s.sfx(tr + 8.6, 'giggle', 0.4)
    S(s, tr + 11.0, ['zip', 'stella'], 'medium')
    Z.gesture(tr + 11.0, tr + 13.0, 'wave')
    F(Z, tr + 11.0, 'grin', 'wide', 'up', 'notes', 1.4)
    s.sfx(tr + 11.4, 'bird', 0.6)
    S(s, tr + 14.0, ['bee', 'tuft', 'dot'], 'medium')
    for n in ('bee', 'tuft', 'dot'):
        C[n].gesture(tr + 14.0, tr + 16.0, 'flap')
    s.sfx(tr + 14.2, 'flutter', 0.5)
    honk(s, H, tr + 17.0)
    S(s, tr + 16.8, ['honk'], 'medium')
    R(s, tr + 19.0, 4.0, 20.0, 12.6, 0.6, 9.0)


# ============================================================================= E: autumn forest night
def part_e(s, C):
    t = TE
    H, P, ST, Z = C['honk'], C['pip'], C['stella'], C['zip']
    PA, PB = C['parrot'], C['parrot2']
    dip(s, t)
    loc = s.location(t, name='autumn forest clearing at night', sky='night', ground='grass', seed=2806, fireflies=False, far_trees=False, mountains='rocky')
    for (x, D, sc) in ((-9.0, 12.4, 1.2), (8.0, 12.8, 1.3), (-15.0, 14.0, 1.0), (15.0, 13.6, 1.1)):
        loc.add('autumn_tree', x=x, D=D, scale=sc)
    loc.add('leaf_pile', x=3.6, D=9.8)
    loc.add('stump', x=-4.0, D=10.0)
    loc.add('falling_leaves')
    show(FLOCK + ['stella', 'pip', 'zip'], t, TF)
    show(['parrot', 'parrot2'], t + 8.0, t + 26.0)
    spots = {'honk': (-1.0, 10.8), 'gus': (-2.6, 11.4), 'gwen': (0.8, 11.6), 'bee': (-0.4, 10.2), 'tuft': (1.2, 10.4),
             'dot': (2.4, 10.6), 'stella': (-6.0, 11.0), 'zip': (-4.0, 10.0)}
    for k, (n, (x, D)) in enumerate(spots.items()):
        a = C[n]
        place(a, t, x - 6.0, D, 3.0)
        a.no_shadow(t, t + 3.0)
        a.glide(t, t + 2.6 + 0.2 * k, (x, D))
        a.rise(t, t + 2.6 + 0.2 * k, 3.0, 0.0 if n != 'zip' else 0.95)
    Z.rise(t + 4.6, TF, 0.95, 0.95)
    Z.no_shadow(t, TF)
    ride(P, t, t + 3.4, ST, h=1.15)
    place(P, t + 3.4, -5.0, 10.4)
    P.hop(t + 3.4, t + 4.0, (-4.8, 10.4), height=0.6)
    s.prop('seed_pile', t + 3.0, t + 18.0, 0.4, 9.8, 0.0, scale=2.0)
    s.sfx(t + 0.4, 'crickets', 0.6)
    s.sfx(t + 2.0, 'wingwhoosh', 0.5)
    R(s, t, -9.0, 6.0, 10.8, -0.3, 6.0)
    # everyone yawns... the Captain tucks his head - sleep
    for n in FLOCK + ['stella']:
        C[n].sleep(t + 6.0, t + 12.0)
    S(s, t + 5.0, ['honk', 'bee', 'tuft'], 'medium')
    s.sfx(t + 6.4, 'snore', 0.5)
    # two parrots tiptoe in and grab the seeds
    place(PA, t + 8.0, -14.0, 9.6)
    place(PB, t + 8.0, -15.2, 9.8)
    PA.tiptoe(t + 8.0, t + 11.0, (-0.2, 9.6))
    PB.tiptoe(t + 8.0, t + 11.4, (-1.0, 9.8))
    F(PA, t + 8.0, 'smirk', 'wide', 'sly')
    F(PB, t + 8.0, 'smirk', 'wide', 'sly')
    s.sfx(t + 8.4, 'sneak' if False else 'tick', 0.3)
    S(s, t + 8.0, ['parrot', 'parrot2'], 'medium', move=0.4)
    PA.hold(t + 11.4, t + 18.0, 'seed_pile', 'R')
    PA.gesture(t + 11.4, t + 18.0, 'carry')
    s.props[:] = [p for p in s.props if not (p[2] == 'seed_pile' and p[0] == t + 3.0)]
    s.prop('seed_pile', t + 3.0, t + 11.4, 0.4, 9.8, 0.0, scale=2.0)
    s.sfx(t + 11.4, 'crunch', 0.5)
    F(Z, t + 12.0, 'wow', 'wide', 'up', '!', 1.0)
    s.sfx(t + 12.0, 'eek', 0.6)
    S(s, t + 11.6, ['zip'], 'close')
    # chase round the trees (Zip zig-zags in the air, the parrots run)
    tc = t + 13.0
    PA.run(tc, tc + 4.0, (6.0, 10.4), (9.6, 10.0), (6.4, 9.2))
    PB.run(tc, tc + 4.0, (5.0, 10.0), (10.4, 9.8), (7.0, 9.0))
    Z.glide(tc + 0.4, tc + 4.4, (7.0, 10.2), (10.0, 9.8), (6.8, 9.2))
    Z.rise(tc + 0.4, tc + 4.4, 0.95, 2.0)
    flaps(Z, tc, tc + 8.0, 0.8, 0.6)
    s.sfx(tc, 'squawk', 0.7)
    s.sfx(tc + 1.6, 'squawk', 0.6)
    S(s, tc, ['parrot', 'parrot2'], 'full')
    S(s, tc + 2.6, ['parrot', 'zip'], 'full')
    # the parrots trip over the stump - the seeds rain onto the sleeping Captain
    PA.run(tc + 4.0, tc + 6.0, (-2.8, 9.7))
    PB.run(tc + 4.2, tc + 6.2, (-2.2, 9.7))
    PA.fall(tc + 6.0, 1.4)
    s.sfx(tc + 6.0, 'bonk', 0.7)
    for k in range(5):
        arc(s, 'berry', tc + 6.0 + 0.1 * k, tc + 7.0 + 0.1 * k, (-3.2, 10.1, 1.0), (-1.2 + 0.2 * k, 10.7, 1.5), 1.4, scale=0.6)
    s.sfx(tc + 7.0, 'crunch', 0.6)
    F(H, tc + 7.2, 'wow', 'wide', 'up', '!', 1.0)
    S(s, tc + 6.0, ['parrot', 'honk'], 'medium')
    H.shake_head(tc + 7.6, tc + 8.6)
    PA.walk(tc + 8.4, tc + 10.0, (-2.6, 9.0), (-14.0, 9.0))
    PB.walk(tc + 8.4, tc + 10.0, (-2.0, 8.8), (-15.0, 8.8))
    PA.gesture(tc + 8.4, tc + 9.4, 'wave')
    F(PA, tc + 8.4, 'grin', 'wide', 'sad')
    for n in ('gus', 'gwen', 'bee', 'tuft', 'dot', 'stella'):
        C[n].laugh(tc + 8.6, tc + 10.0)
    s.sfx(tc + 8.8, 'laugh', 0.6)
    S(s, tc + 8.6, ['gwen', 'bee', 'dot'], 'medium')
    Z.glide(tc + 8.0, tc + 10.0, (-4.0, 10.0))
    Z.rise(tc + 8.0, tc + 10.0, 2.0, 0.95)
    # everyone sleeps; Pip is awake, looking at the stars: they make the map's arrow
    for n in FLOCK + ['stella', 'zip']:
        C[n].sleep(t + 25.0, TF)
    ts = t + 25.0
    s.sfx(ts, 'snore', 0.5)
    s.sfx(ts + 2.0, 'crickets', 0.6)
    S(s, ts, ['pip'], 'medium')
    P.look_at(ts + 1.0, ts + 6.0, (6.0, 30.0, 14.0))
    F(P, ts + 1.0, 'o', 'wide', 'up')
    for k, (x, h) in enumerate(((-2.0, 7.4), (0.6, 8.2), (3.2, 7.6), (1.2, 6.4), (1.0, 8.8))):
        s.prop('xmas_star', ts + 2.0 + 0.3 * k, ts + 8.0, x, 30.0, h + 6.0, scale=3.0)
    s.sfx(ts + 2.0, 'sparkle', 0.7)
    R(s, ts + 2.0, -7.0, 7.0, 30.0, 10.0, 17.0)
    P.hold(ts + 4.6, ts + 10.0, 'leaf_map', 'R')
    P.gesture(ts + 4.6, ts + 9.0, 'hold_up', hand='R')
    F(P, ts + 5.8, 'grin', 'wide', 'up', 'idea', 1.2)
    s.sfx(ts + 6.0, 'ding', 0.7)
    S(s, ts + 4.8, ['pip'], 'close')
    # practice in the moonlight: flap, hop... hover... hover longer... plop into the leaf pile
    tp = ts + 10.0
    P.waddle(tp, tp + 1.6, (1.6, 9.8))
    S(s, tp, ['pip'], 'medium', move=0.4)
    for k in range(3):
        tk = tp + 2.0 + 3.0 * k
        P.gesture(tk, tk + 2.0 + 0.4 * k, 'flap')
        s.sfx(tk, 'flap', 0.6)
        P.rise(tk, tk + 0.6, 0.0, 0.4 + 0.3 * k)
        P.rise(tk + 0.6, tk + 1.6 + 0.4 * k, 0.4 + 0.3 * k, 0.5 + 0.3 * k)
        P.rise(tk + 1.6 + 0.4 * k, tk + 2.2 + 0.4 * k, 0.5 + 0.3 * k, 0.0)
        F(P, tk + 0.6, 'grin', 'wide', 'up', 'sparkle' if k == 2 else None, 1.0)
    S(s, tp + 5.0, ['pip'], 'close')
    S(s, tp + 8.0, ['pip'], 'medium')
    P.leap(tp + 11.0, tp + 11.8, (3.6, 9.9), 0.6)
    P.hide(tp + 11.8, tp + 13.6)
    s.sfx(tp + 11.8, 'rustle', 0.8)
    place(P, tp + 13.6, 3.6, 9.7)
    P.rise(tp + 13.6, tp + 14.0, 0.5, 0.0)
    F(P, tp + 13.6, 'laugh', 'wide', 'up', 'heart', 1.2)
    s.sfx(tp + 13.8, 'giggle', 0.5)
    R(s, tp + 11.0, 0.0, 7.0, 10.0, -0.3, 3.2)
    S(s, tp + 13.6, ['pip'], 'close')
    # Zip saw it all - opens one eye - thumbs up
    F(Z, tp + 16.0, 'smile', 'open', 'up')
    Z.gesture(tp + 16.4, tp + 18.0, 'thumbs_up')
    S(s, tp + 16.0, ['zip'], 'close')
    S(s, tp + 18.6, ['pip'], 'medium')
    P.sleep(tp + 19.0, TF)
    F(P, tp + 19.0, 'smile', 'closed', 'flat', 'zzz', 3.0)


# ============================================================================= F: the storm
def part_f(s, C):
    t = TF
    H, P, ST, Z = C['honk'], C['pip'], C['stella'], C['zip']
    dip(s, t)
    loc = sky_scene(s, t, 'storm above the clouds', 2807, sky='night', speed=8.0, storm=True, rain=[(t, t + 46.0)])
    loc.add('lightning', x=0.0, D=30.0, strikes=[(t + 2.0, 6.0), (t + 9.4, -8.0), (t + 18.0, 2.0), (t + 30.0, -4.0)])
    loc.fog = [(t + 4.0, t + 40.0, 0.25)]
    loc.add('wind_lane', x0=-8.0, x1=14.0, D=10.4, h=2.4, on=[(t + 34.0, t + 56.0)], dir=1)
    show(FLOCK + ['stella', 'pip', 'zip'], t, TG)
    vform(s, C, FLOCK, t, t + 14.0, -1.0, 1.0, 10.8, 3.4)
    place(ST, t, -8.0, 10.4, 3.0)
    ST.glide(t, t + 30.0, (-7.0, 10.4))
    ST.rise(t, t + 30.0, 3.0, 3.0)
    flaps(ST, t, t + 30.0, 2.6, 1.0)
    ST.no_shadow(t, TG)
    ride(P, t, t + 36.0, ST, h=1.15)
    place(Z, t, -10.0, 10.0, 3.6)
    Z.glide(t, t + 30.0, (-9.0, 10.0))
    Z.rise(t, t + 30.0, 3.6, 3.6)
    flaps(Z, t, t + 30.0, 1.2, 0.8)
    Z.no_shadow(t, TG)
    for n in FLOCK + ['stella', 'pip', 'zip']:
        F(C[n], t + 0.4, 'wavy', 'wide', 'up')
    s.sfx(t + 0.2, 'rain', 0.7)
    s.sfx(t + 2.0, 'thunder', 0.9)
    s.flash(t + 2.0, 0.3) if hasattr(s, 'flash') else None
    R(s, t, -10.0, 4.0, 10.8, 0.8, 7.6)
    S(s, t + 3.0, ['honk', 'gus'], 'medium')
    S(s, t + 5.6, ['stella', 'pip'], 'medium')
    P.shiver(t + 5.6, t + 7.6)
    s.sfx(t + 9.4, 'thunder', 0.8)
    F(C['dot'], t + 9.6, 'cry', 'cry', 'sad')
    S(s, t + 8.4, ['bee', 'tuft', 'dot'], 'medium')
    # a lost kite tumbles out of the clouds - its string wraps around the Captain
    tk = t + 12.0
    arc(s, 'big_kite', tk, tk + 2.0, (12.0, 10.6, 7.0), (1.6, 10.6, 4.6), 0.6, scale=1.6, spin=1.0)
    s.sfx(tk, 'whoosh', 0.7)
    s.sfx(tk + 2.0, 'twang', 0.8)
    s.add_string(tk + 2.0, t + 30.0, H, lambda tt: (C['honk'].world_pos(tt)[0] + 1.6, 10.6, C['honk'].world_pos(tt)[2] + 2.4), 'R')
    s.on_actor('big_kite', tk + 2.0, t + 30.0, H, dh=2.4, dx=1.6, scale=1.6)
    H.gesture(tk + 2.0, tk + 5.0, 'arms_up')
    F(H, tk + 2.0, 'wow', 'wide', 'up', '!', 1.2)
    R(s, tk, -3.0, 6.0, 10.8, 1.4, 7.4)
    S(s, tk + 2.4, ['honk'], 'close')
    # he spins round... and flies the WRONG way - everybody follows the leader!
    H.spin(tk + 4.0, tk + 5.4, 2)
    s.sfx(tk + 4.0, 'whoosh_up', 0.6)
    vform(s, C, FLOCK, tk + 5.6, t + 30.0, 2.0, -8.0, 10.8, 3.4, d=-1)
    honk(s, H, tk + 6.0, 0.6)
    s.sfx(tk + 6.6, 'goosehonk', 0.4)
    R(s, tk + 5.6, -6.0, 6.0, 10.8, 0.8, 7.4, move=1.0)
    S(s, tk + 9.0, ['gus', 'gwen', 'bee'], 'medium')
    # Pip sees it: the map points the OTHER way - he peeps and peeps - nobody hears in the storm
    F(P, tk + 11.0, 'wow', 'wide', 'up', '!', 1.2)
    P.hold(tk + 11.6, tk + 15.0, 'leaf_map', 'R')
    P.gesture(tk + 11.6, tk + 15.0, 'hold_up', hand='R')
    S(s, tk + 11.0, ['pip'], 'close')
    peep(s, P, tk + 13.0)
    peep(s, P, tk + 13.6)
    s.sfx(tk + 14.0, 'thunder', 0.8)
    F(P, tk + 15.4, 'frown', 'wide', 'angry')
    S(s, tk + 15.0, ['stella', 'pip'], 'medium')
    # Pip jumps off Stella's back... falls... flaps with all his might... and FLIES!
    tj = t + 31.0
    F(ST, tj - 0.6, 'wow', 'wide', 'up')
    P.attach[:] = [a for a in P.attach if not (a[0] >= t and a[2] is ST)]
    ride(P, t, tj, ST, h=1.15)
    x0, D0, h0 = ST.world_pos(tj)
    place(P, tj, x0, D0 - 0.1, h0 + 1.0)
    P.no_shadow(tj, TG)
    P.gesture(tj, tj + 1.0, 'arms_up')
    P.rise(tj, tj + 1.2, h0 + 1.0, 1.0)
    s.sfx(tj + 0.1, 'whoosh_down', 0.9)
    F(P, tj, 'wow', 'wide', 'up', 'sweat', 1.0)
    S(s, tj, ['pip'], 'medium')
    P.gesture(tj + 1.2, t + 60.0, 'flap')
    s.sfx(tj + 1.2, 'flap', 0.9)
    P.rise(tj + 1.2, tj + 3.0, 1.0, 3.6)
    P.glide(tj + 1.2, tj + 3.0, (x0 + 1.0, D0 - 0.2))
    F(P, tj + 2.0, 'grin', 'wide', 'angry', 'sparkle', 1.4)
    s.sfx(tj + 2.0, 'magic', 0.6)
    S(s, tj + 2.0, ['pip'], 'close')
    F(ST, tj + 3.0, 'laugh', 'heart', 'up', 'heart', 1.2)
    F(Z, tj + 3.0, 'grin', 'wide', 'up', '!', 1.0)
    Z.gesture(tj + 3.0, tj + 4.4, 'cheer')
    s.sfx(tj + 3.2, 'tiny_cheer', 0.8)
    S(s, tj + 3.0, ['stella', 'zip'], 'medium')
    # he flies to the Captain and pecks the kite string loose
    hx, hD, hh = H.world_pos(tj + 7.0)
    P.glide(tj + 4.6, tj + 7.0, (hx + 0.9, hD - 0.3))
    P.rise(tj + 4.6, tj + 7.0, 3.6, hh + 1.0)
    s.sfx(tj + 4.6, 'whoosh', 0.6)
    R(s, tj + 4.6, hx - 5.0, hx + 4.0, hD, hh - 1.6, hh + 4.0, move=0.6)
    for k in range(3):
        s.sfx(tj + 7.2 + 0.3 * k, 'peck', 0.8)
    P.squash(tj + 7.2, 0.9, 0.9)
    s.sfx(tj + 8.2, 'twang', 0.8)
    arc(s, 'big_kite', tj + 8.2, tj + 10.0, (hx + 1.6, hD, hh + 2.4), (hx + 8.0, hD + 2.0, hh + 7.0), 0.4, scale=1.6, spin=1.0)
    S(s, tj + 7.0, ['honk', 'pip'], 'close')
    F(H, tj + 8.6, 'wow', 'wide', 'up', 'heart', 1.2)
    # Pip turns round, flies to the FRONT and peeps the way: into the wind lane - the Captain... follows!
    tl = t + 42.0
    names = ['pip'] + FLOCK
    vform(s, C, names, tl, TG, -4.0, 10.0, 10.8, 3.0)
    P.gesture(tl, TG, 'flap')
    peep(s, P, tl + 0.4)
    R(s, tl, -8.0, 4.0, 10.8, 0.8, 7.0, move=0.8)
    ST.glide(t + 30.0, tl, (-8.0, 10.4))
    ST.glide(tl, TG, (2.0, 11.6))
    ST.rise(tl, TG, 3.0, 3.6)
    Z.glide(t + 30.0, tl, (-9.0, 10.0))
    Z.glide(tl, TG, (1.0, 11.2))
    Z.rise(tl, TG, 3.6, 4.4)
    flaps(ST, t + 30.0, TG, 2.6, 1.0)
    flaps(Z, t + 30.0, TG, 1.2, 0.8)
    F(H, tl + 3.0, 'smile', 'wide', 'up')
    H.nod(tl + 3.0, tl + 4.0)
    honk(s, H, tl + 4.2, 0.8)
    S(s, tl + 2.8, ['honk'], 'close')
    S(s, tl + 5.4, ['pip', 'honk', 'gus'], 'medium')
    for n in names:
        F(C[n], tl + 7.0, 'grin', 'wide', 'up')
    s.sfx(tl + 7.2, 'whoosh', 0.7)
    S(s, tl + 8.4, ['pip'], 'close')
    R(s, tl + 10.6, -6.0, 10.0, 11.0, 0.8, 7.6, move=1.0)
    S(s, tl + 14.0, ['bee', 'tuft', 'dot'], 'medium')
    S(s, tl + 16.6, ['pip', 'honk'], 'medium')


# ============================================================================= G: the warm lotus lake
def part_g(s, C):
    t = TG
    H, P, ST, Z = C['honk'], C['pip'], C['stella'], C['zip']
    dip(s, t)
    loc = s.location(t, name='warm lotus lake at sunset', sky='sunset', ground='sand', seed=2808, mountains='green', fireflies=False, far_trees=False)
    loc.add('lotus_pond', x=0.0, D=13.0, r=8.0, rd=2.8)
    for (x, D) in ((-11.0, 12.0), (12.0, 12.6), (-15.0, 14.0)):
        loc.add('palm', x=x, D=D)
    loc.add('reeds', x=8.6, D=10.6)
    loc.add('flowers', x=-6.0, D=9.4, n=10, w=5.0)
    show(FLOCK + ['stella', 'pip', 'zip'], t, TH)
    swim = {'pip': (-1.4, 11.6), 'honk': (0.6, 12.0), 'gus': (-3.4, 12.6), 'gwen': (2.8, 12.8), 'bee': (-1.6, 13.6),
            'tuft': (1.0, 14.0), 'dot': (3.6, 13.6)}
    for k, (n, (x, D)) in enumerate(swim.items()):
        a = C[n]
        tk = t + 0.6 + 0.35 * k
        place(a, t, x - 9.0, D, 3.4)
        a.no_shadow(t, TH)
        a.glide(tk, tk + 2.6, (x, D))
        a.rise(tk, tk + 2.6, 3.4, 0.0)
        a.mode(tk + 2.6, TH, 'swim')
        a.ok_water = getattr(a, 'ok_water', []) + [(tk + 1.6, tk + 2.8)]
        s.sfx(tk + 2.6, 'splash', 0.5)
    place(ST, t, -16.0, 10.2, 4.0)
    fly(s, ST, t + 1.0, t + 4.6, (-7.0, 10.0), 4.0, 0.0, flap=False)
    ST.gesture(t + 1.0, t + 4.6, 'arms_up')
    ST.no_shadow(t, t + 4.6)
    place(Z, t, -16.0, 9.6, 4.6)
    fly(s, Z, t + 1.4, t + 4.6, (-5.6, 9.6), 4.6, 0.0)
    Z.no_shadow(t, t + 4.6)
    R(s, t, -12.0, 6.0, 12.4, -0.3, 6.6)
    # Pip lands first - in the Captain's exact landing pose
    P.gesture(t + 3.2, t + 4.8, 'arms_up')
    F(P, t + 3.2, 'grin', 'wide', 'up', 'sparkle', 1.2)
    S(s, t + 3.4, ['pip'], 'close')
    s.sfx(t + 4.0, 'tada', 0.6)
    for n in FLOCK:
        F(C[n], t + 5.0, 'laugh', 'wide', 'up')
    s.sfx(t + 5.2, 'cheer', 0.7)
    S(s, t + 5.0, ['honk', 'gus', 'gwen'], 'medium')
    # warm water: the Captain's goggles steam up, everyone splashes
    F(H, t + 7.4, 'smile', 'closed', 'flat')
    s.sfx(t + 7.4, 'sizzle', 0.3)
    S(s, t + 7.4, ['honk'], 'close')
    for k, n in enumerate(('bee', 'tuft', 'dot')):
        C[n].squash(t + 9.0 + 0.3 * k, 0.7, 0.3)
        s.sfx(t + 9.0 + 0.3 * k, 'splash', 0.5)
    S(s, t + 9.0, ['bee', 'tuft', 'dot'], 'medium')
    # the Captain swims to Pip, takes off his flying cap... and puts it on Pip
    tc = t + 12.0
    H.glide(tc, tc + 2.0, (-0.2, 11.7))
    S(s, tc, ['honk', 'pip'], 'medium')
    H.sp['acc_off'] = [(tc + 2.6, END + 1.0)]
    H.gesture(tc + 2.2, tc + 3.6, 'offer')
    s.sfx(tc + 2.6, 'pop', 0.5)
    P.sp['head_items'] = [(0.0, tc + 3.6, 'shell_cap', 0.6, 0.62, 0), (tc + 3.6, END + 1.0, 'flight_cap', 0.72, 0.62, 0)]
    s.sfx(tc + 3.6, 'sparkle', 0.8)
    F(P, tc + 3.8, 'wow', 'heart', 'up', 'heart', 1.6)
    S(s, tc + 3.4, ['pip'], 'close')
    for n in FLOCK:
        C[n].gesture(tc + 5.4, tc + 7.4, 'cheer') if n != 'honk' else None
    s.sfx(tc + 5.6, 'cheer', 0.9)
    R(s, tc + 5.4, -6.0, 6.0, 12.6, -0.3, 4.4)
    H.gesture(tc + 7.8, tc + 9.4, 'bow')
    F(H, tc + 7.8, 'smile', 'heart', 'up')
    S(s, tc + 7.8, ['honk'], 'medium')
    # payoff of the running gag: now the CAPTAIN copies Pip - chest puff + a tiny 'peep'
    tp = t + 23.0
    puff(s, P, tp, small=True)
    peep(s, P, tp + 0.6)
    S(s, tp, ['pip'], 'close')
    puff(s, H, tp + 2.2)
    s.sfx(tp + 2.8, 'peep', 0.7)
    H.squash(tp + 2.8, 1.12, 0.2)
    S(s, tp + 2.2, ['honk'], 'close')
    for n in ('gus', 'gwen', 'bee', 'tuft', 'dot'):
        C[n].laugh(tp + 4.0, tp + 5.4)
    s.sfx(tp + 4.2, 'laugh', 0.7)
    R(s, tp + 4.0, -6.0, 6.0, 12.8, -0.3, 4.4)
    for k, n in enumerate(('gus', 'gwen', 'bee', 'tuft', 'dot')):
        puff(s, C[n], tp + 6.0 + 0.4 * k, small=True)
        s.sfx(tp + 6.3 + 0.4 * k, 'peep', 0.5)
    S(s, tp + 6.0, ['gus', 'gwen', 'bee'], 'medium')
    S(s, tp + 8.4, ['stella', 'zip'], 'medium')
    ST.laugh(tp + 8.4, tp + 9.8)
    Z.laugh(tp + 8.4, tp + 9.8)
    s.sfx(tp + 8.6, 'giggle', 0.6)
    # Stella + Zip bring lotus flowers - one lands on the Captain's head
    tl = t + 34.0
    ST.walk(tl, tl + 2.0, (-4.6, 10.2))
    ST.hold(tl, tl + 3.0, 'lotus', 'R')
    S(s, tl, ['stella'], 'medium')
    arc(s, 'lotus', tl + 3.0, tl + 4.0, (-4.2, 10.2, 1.8), (0.6, 12.0, 1.5), 1.2, scale=1.2, spin=1.0)
    s.on_actor('lotus', tl + 4.0, TH, H, dh=1.75, scale=1.2)
    s.sfx(tl + 4.0, 'bloop', 0.6)
    F(H, tl + 4.2, 'o', 'wide', 'up', '?', 1.2)
    S(s, tl + 3.6, ['honk'], 'close')
    for n in ('pip', 'bee', 'dot'):
        C[n].laugh(tl + 5.6, tl + 7.0)
    s.sfx(tl + 5.8, 'giggle', 0.6)
    S(s, tl + 5.6, ['pip', 'bee'], 'medium')
    H.gesture(tl + 7.4, tl + 9.0, 'shrug')
    F(H, tl + 7.4, 'grin', 'wide', 'up')
    S(s, tl + 7.4, ['honk'], 'medium')
    # the sun sinks... the family snuggles up on the water
    R(s, tl + 10.0, -6.0, 6.0, 13.0, -0.3, 4.4, move=1.2)
    s.sfx(tl + 10.2, 'aww', 0.5)
    for n in ('bee', 'tuft', 'dot', 'pip'):
        F(C[n], tl + 12.0, 'smile', 'heart', 'up')
    S(s, tl + 14.0, ['pip', 'honk'], 'medium')
    S(s, tl + 17.0, ['gwen', 'tuft'], 'medium')
    S(s, tl + 20.0, ['zip'], 'medium')
    F(Z, tl + 20.0, 'smirk', 'wide', 'sly', 'idea', 1.0)


# ============================================================================= H: dusk on the shore
def part_h(s, C):
    t = TH
    H, P, ST, Z = C['honk'], C['pip'], C['stella'], C['zip']
    dip(s, t)
    loc = s.location(t, name='lake shore at dusk with fireflies', sky='night', ground='grass', seed=2810, mountains='green', far_trees=False,
                     fireflies=False)
    loc.add('lotus_pond', x=0.0, D=15.6, r=9.0, rd=2.4)
    loc.add('flock_far', x0=-30.0, x1=4.0, D=36.0, h=8.0, t0=t, t1=t + 14.0, n=9)
    loc.add('flock_far', x0=30.0, x1=-2.0, D=40.0, h=10.0, t0=t + 3.0, t1=t + 16.0, n=7)
    for (x, D) in ((-11.0, 12.6), (11.0, 12.0)):
        loc.add('palm', x=x, D=D)
    loc.add('tiki_torch', x=-6.4, D=10.2)
    loc.add('tiki_torch', x=6.4, D=10.0)
    show(FLOCK + ['stella', 'pip', 'zip'], t, END)
    pos = {'honk': (0.0, 10.6), 'pip': (-1.4, 10.0), 'gus': (-3.6, 11.0), 'gwen': (3.4, 11.2), 'bee': (-2.4, 9.4), 'tuft': (1.4, 9.2),
           'dot': (2.8, 9.6), 'stella': (-5.2, 11.6), 'zip': (5.2, 10.2)}
    for n, (x, D) in pos.items():
        place(C[n], t, x, D)
        C[n].face(t, 0.0)
        F(C[n], t, 'smile', 'wide', 'up')
    s.sfx(t + 0.4, 'crickets', 0.6)
    s.sfx(t + 2.0, 'goosehonk', 0.3)
    R(s, t, -8.0, 8.0, 12.0, -0.3, 8.0)
    S(s, t + 2.4, ['honk', 'pip'], 'medium')
    # more flocks arrive in the sky - everyone waves
    for n in ('bee', 'tuft', 'dot', 'pip'):
        C[n].gesture(t + 3.0, t + 5.0, 'wave')
    S(s, t + 3.0, ['bee', 'pip', 'tuft'], 'medium')
    s.sfx(t + 3.2, 'tiny_cheer', 0.6)
    # Zip's prank: Pip tries the big HONK - opens his beak wide - a HUGE honk comes out...
    tp = t + 6.0
    P.walk(tp, tp + 1.0, (-0.8, 9.8))
    P.gesture(tp + 1.2, tp + 2.4, 'hips')
    s.sfx(tp + 1.4, 'inhale', 0.6)
    P.squash(tp + 1.4, 1.2, 0.8)
    S(s, tp, ['pip'], 'close')
    s.sfx(tp + 2.6, 'goosehonk', 1.0)
    F(P, tp + 2.6, 'wow', 'wide', 'up')
    for n in ('gus', 'gwen', 'bee', 'tuft', 'dot', 'stella'):
        C[n].jump(tp + 2.7, 0.5, 0.4)
        F(C[n], tp + 2.7, 'wow', 'wide', 'up', '!', 0.8)
    s.shake(tp + 2.6, 4.0, 0.3)
    R(s, tp + 2.6, -7.0, 6.0, 10.8, -0.3, 4.6)
    # ...it was the Captain hiding behind him!
    S(s, tp + 4.6, ['honk', 'pip'], 'medium')
    H.laugh(tp + 4.8, tp + 6.6)
    s.sfx(tp + 5.0, 'laugh', 0.7)
    F(P, tp + 5.4, 'grin', 'wide', 'up')
    P.laugh(tp + 6.0, tp + 7.4)
    for n in ('gus', 'gwen', 'bee', 'tuft', 'dot', 'stella', 'zip'):
        C[n].laugh(tp + 6.6, tp + 8.0)
    s.sfx(tp + 6.8, 'giggle', 0.6)
    S(s, tp + 6.6, ['stella', 'zip', 'gwen'], 'medium')
    # group pose: the V on the ground - Pip at the tip
    tv = t + 16.0
    vpos = [('pip', (0.0, 9.4)), ('honk', (-1.4, 10.0)), ('gus', (1.4, 10.0)), ('bee', (-2.6, 10.6)), ('tuft', (2.6, 10.6)),
            ('gwen', (-3.8, 11.2)), ('dot', (3.8, 11.2)), ('stella', (-5.4, 11.8)), ('zip', (5.2, 11.8))]
    for k, (n, p) in enumerate(vpos):
        C[n].walk(tv + 0.1 * k, tv + 1.6 + 0.1 * k, p)
        C[n].face(tv + 1.8, 0.0)
    s.sfx(tv + 0.2, 'step', 0.4)
    R(s, tv, -8.0, 8.0, 11.0, -0.3, 6.0)
    for n, _ in vpos:
        C[n].gesture(tv + 2.4, tv + 4.0, 'arms_up')
        F(C[n], tv + 2.4, 'grin', 'wide', 'up')
    s.sfx(tv + 2.4, 'tada', 0.8)
    s.sfx(tv + 2.6, 'cheer', 0.8)
    S(s, tv + 3.4, ['pip'], 'close')
    # DANCE (<= 28 s) + SUBSCRIBE
    # Pip shows off: a real loop over the lake with Zip
    tl = t + 22.0
    for a, dx in ((P, 0.0), (Z, -1.4)):
        a.no_shadow(tl, tl + 12.0)
        fly(s, a, tl, tl + 3.0, (2.0 + dx, 12.0), 0.0, 3.6)
        a.spin(tl + 3.0, tl + 4.6, 1)
        fly(s, a, tl + 3.0, tl + 7.0, (-3.0 + dx, 12.4), 3.6, 4.4, snd=False)
    s.sfx(tl + 3.0, 'whoosh_up', 0.7)
    R(s, tl, -6.0, 6.0, 12.0, -0.3, 7.6, move=0.6)
    S(s, tl + 4.0, ['pip', 'zip'], 'medium')
    for n in ('honk', 'stella', 'gwen'):
        F(C[n], tl + 5.0, 'wow', 'heart', 'up', 'heart', 1.2)
    s.sfx(tl + 5.2, 'aww', 0.6)
    S(s, tl + 6.6, ['honk', 'stella'], 'medium')
    P.glide(tl + 7.4, tl + 10.0, (-1.4, 10.0)); P.rise(tl + 7.4, tl + 10.0, 4.4, 0.0)
    Z.glide(tl + 7.4, tl + 10.0, (5.2, 10.2)); Z.rise(tl + 7.4, tl + 10.0, 4.4, 0.0)
    P.gesture(tl + 10.0, tl + 11.6, 'arms_up')
    s.sfx(tl + 10.2, 'tada', 0.6)
    S(s, tl + 9.6, ['pip'], 'close')
    td = TEND - 28.4
    dl = TEND - td - 0.6
    styles = {'honk': 'twist', 'pip': 'hop', 'gus': 'bounce', 'gwen': 'arms', 'bee': 'hop', 'tuft': 'spin', 'dot': 'bounce',
              'stella': 'robot', 'zip': 'arms'}
    for n, st in styles.items():
        C[n].dance(td, td + dl, st)
        F(C[n], td, 'grin', 'wide', 'up')
    s.subscribe(td + 6.0, 'honk')
    shots = [['pip', 'honk'], ['bee', 'tuft', 'dot'], ['stella', 'gus'], ['gwen', 'zip'], ['pip'], ['honk'], ['pip', 'honk', 'gus']]
    for k, grp in enumerate(shots):
        S(s, td + k * (dl / len(shots)), grp, 'medium')
    for n in styles:
        C[n].gesture(TEND + 0.4, END, 'wave')
    s.end_card(TEND + 0.3, TEND + 6.0, 'The End', 'Even the smallest can show the way!')
    R(s, TEND, -8.0, 8.0, 11.0, -0.3, 6.0)
    s.subscribe_full(TEND + 6.0, 'honk')


# ============================================================================= build
PHASES = [
    (0.0, 'skyward', dict(lib=False)),                                         # nest tree - hatching
    (13.6, 'heroic', dict(lead='panpipe', drums='wingbeat')),                  # the Captain lands + map
    (29.2, 'silly', dict(lead='panpipe', drums='wingbeat', lib=False)),        # first lessons
    (TA2, 'happy', dict(lead='panpipe', drums='wingbeat', key=2)),             # flying school
    (TA2 + 19.0, 'silly', dict(lead='bassoon', drums='wingbeat', lib='Kitty Down the Stairs' if False else 'Summer Thyme')),  # attempts
    (TA2 + 47.0, 'sad', dict(lead='panpipe')),                                 # left behind
    (TB, 'skyward', dict(key=2, lib=False)),                                   # above the clouds
    (TB + 26.0, 'chase', dict(lead='panpipe', drums='wingbeat')),              # headwind
    (TC, 'calypso', dict(lead='panpipe', drums='wingbeat')),                   # waterfall lake
    (TC + 21.0, 'silly', dict(lead='panpipe', drums='wingbeat', lib='Lace Tablecloths')),  # fish + hover
    (TD, 'adventure', dict(lead='panpipe', drums='wingbeat', lib='Stick With It')),  # canyon
    (TD + 36.0, 'dreamy', dict(lead='panpipe', drums='wingbeat', key=-2)),     # rest on the arch
    (TE, 'sneaky', dict(lead='pizz', drums='wingbeat', lib=False)),            # night forest + parrots
    (TE + 13.0, 'chase', dict(lead='panpipe', drums='wingbeat', key=2, lib=False)),  # chase
    (TE + 25.0, 'dreamy', dict(lead='panpipe', lib='Glass Chinchilla')),       # stars + practice
    (TF, 'tension', dict(lead='panpipe', drums='wingbeat', lib=False)),        # storm
    (TF + 31.0, 'heroic', dict(lead='panpipe', drums='wingbeat', key=2, lib=False)),  # Pip flies
    (TG, 'victory', dict(lead='panpipe', drums='wingbeat')),                   # warm lake
    (TG + 23.0, 'happy', dict(lead='panpipe', drums='wingbeat', lib='Sol en mi Cara')),  # payoff
    (TH, 'skyward', dict(key=-2, lib=False)),                                  # dusk shore
    (TH + 22.0, 'party', dict(lead='panpipe', drums='wingbeat', lib=False)),   # dance
]


def build():
    s = Story('The Tiniest Bird Who Led the Flock', duration=END, seed=2828)
    s.lighting = True
    s.music_fx = True
    s.music_lib = 0.35
    s.music_flow = True
    s.FLOW_MIN = 6.0
    s.soft_bass = True
    s.eyes_open = True
    s.sub_button_only = True
    C = {}
    for n in ('honk', 'gus', 'gwen', 'stella', 'zip', 'pip'):
        C[n] = s.add(n, x=0.0, D=9.0)
    C['bee'] = s.add('pip', as_name='bee', x=0.0, D=9.0, H=0.74, fur=(250, 226, 120), belly=(254, 242, 190))
    C['tuft'] = s.add('pip', as_name='tuft', x=0.0, D=9.0, H=0.72, fur=(222, 210, 120), belly=(246, 238, 180))
    C['dot'] = s.add('pip', as_name='dot', x=0.0, D=9.0, H=0.7, fur=(240, 200, 110), belly=(252, 232, 170))
    C['parrot'] = s.add('parrot', x=0.0, D=9.0)
    C['parrot2'] = s.add('parrot', as_name='parrot2', x=0.0, D=9.0, fur=(230, 70, 60), belly=(250, 210, 80))
    part_a(s, C)
    part_a2(s, C)
    part_b(s, C)
    part_c(s, C)
    part_d(s, C)
    part_e(s, C)
    part_f(s, C)
    part_g(s, C)
    part_h(s, C)
    # hide everybody outside their scenes
    for n, a in C.items():
        wins = sorted(VIS.get(n, []))
        tt = 0.0
        for (w0, w1) in wins:
            if w0 > tt:
                a.hide(tt, w0)
            tt = max(tt, w1)
        if tt < END:
            a.hide(tt, END + 1.0)
    for (tm, mood, kw) in PHASES:
        s.music(tm, mood, **kw)
    s.thumbnail(TF + 33.4, 'HE FLEW?!', 'WATCH TILL THE END!', faces={'pip': dict(mouth='grin', eyes='wide', brows='up')})
    return s
