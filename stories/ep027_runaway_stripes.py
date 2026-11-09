"""EP027 - The Tiger Whose Stripes Ran Away  (~8:35)   RUNAWAY STRIPES KIT

Cast: NEW Tiger (main), NEW Chameleon (shy, blends into every place - hidden in every scene as a hint), Zebra, the bees,
Crocodile, Panda, Hedgehog (village barber), Goat (photographer), Walrus (judge), winter crowd (arctic fox, deer, meerkat, ostrich).
Signature sound: 'stripezip' (the stripes peel off and zip away). Palette: NEW sitar-like lead + NEW tabla drums, mood 'stripes'.
Running gag: every time Tiger catches stripes and sticks them back, they end up WRONG - half, zig-zag, polka dots, crooked, wavy.

OPENING (winter - owner's wish): a snowy pine meadow with the 'BEST STRIPES' photo contest stage and the gold trophy (goal).
Tiger poses, flash! It is freezing... ACHOO! ZZZIP - all his stripes peel off and swim away through the air like little
ribbons with googly eyes. He is a plain orange cat! Contest at sunset - he grabs a butterfly net and sleds down the mountain.
SNOWY SLOPE: sled chase between the pines, catches 2 stripes, sticks them on: only half a tiger.
ZEBRA WATERHOLE: the stripes stuck on Zebra (dizzy double pattern). Tickle chase round the waterhole, net them from the water: zig-zag.
BEE CLIFF: the bees wear the stripes - super-bees! Tiger nets the hive by mistake - swarm chase, hides in a bush: polka dots.
MUD BANK: the stripes are on the back of a sleeping Crocodile. Tiptoe peel, croc rolls over, CHOMP - leap into the mud: crooked.
  (mid SUBSCRIBE)
SUGARCANE FIELD: hide and seek - the stripes look like cane shadows; Tiger finds them by their blinking eyes; he grabs a 'stripe'
  that is the Chameleon's tail! It squeaks and vanishes. Wavy stripes.
VILLAGE BARBER at sunset: Panda in the barber chair wears the last runaway stripes and LOVES them. Bamboo trade. The Hedgehog barber
  glues everything on properly - but a few stripes are still missing.
BAMBOO PUDDLE (dusk): the Chameleon wears the last stripes, admiring itself in a puddle - for once it feels special. It tries to
  vanish, but the stripes float in the air. Tiger smiles and SHARES: half for him, half for the Chameleon.
WINTER NIGHT CONTEST (aurora, lanterns): two half-striped friends on stage - 10, 10, 10! Both win. Last laugh: Tiger sneezes again,
  the stripes wobble... and stay (glued). Dance (<= 28 s) + SUBSCRIBE.
Moral: You are special just as you are - and sharing doubles the joy.
"""
import math
from engine import *
from engine.canvas import lerp, clamp

TA = 0.0            # snowy pine meadow - the contest stage
T_SNEEZE = 9.6
TA2 = 35.0          # snowy slope - sled chase
TB = 58.0           # zebra waterhole
TC = 125.0          # bee cliff
TD = 188.0          # mud bank with the crocodile
TE = 258.0          # sugarcane field
TF = 322.0          # village barber at sunset
TG = 388.0          # bamboo puddle at dusk - the chameleon
TH = 428.0          # winter night contest
TEND = 493.0
END = TEND + 6.0 + 3.0

WHITE_SNOW = (238, 244, 252)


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


def stripes_fly(s, t0, t1, frm, to, n=6, spread=1.0, seed=1, scale=1.6, wob=0.6):
    """n runaway stripes swim through the air from frm to to (each with its own wiggle + wobbly path)"""
    for i in range(n):
        ph = seed * 1.7 + i * 1.3
        ox, oD, oh = math.cos(ph) * spread, math.sin(ph * 0.7) * spread * 0.4, math.sin(ph * 1.3) * spread * 0.6
        a0 = t0 + 0.06 * i
        a1 = t1 + 0.06 * i
        flip = 10 if to[0] < frm[0] else 0

        def f(t, a0=a0, a1=a1, ox=ox, oD=oD, oh=oh, ph=ph):
            u = clamp((t - a0) / max(1e-6, a1 - a0))
            return (lerp(frm[0], to[0] + ox, u) + ox * (1 - u) * 0.5, lerp(frm[1], to[1] + oD, u),
                    lerp(frm[2] + oh * 0.3, to[2] + oh, u) + math.sin(u * 9 + ph) * wob * 0.3 + 1.2 * 4 * u * (1 - u))
        k = 0
        t = a0
        while t < a1 - 1e-6:
            tn = min(a1, t + 0.15)
            s.props.append((t, tn, 'runaway_stripe', f, scale * 0.65, flip + (k + i) % 8))
            t = tn
            k += 1


def stripes_wiggle(s, t0, t1, x, D, h, n=3, scale=1.5, seed=0):
    """n stripes wiggling in place around (x, D, h)"""
    for i in range(n):
        ph = seed + i * 2.1

        def f(t, ph=ph):
            return (x + math.cos(ph) * 0.35 + math.sin(t * 2 + ph) * 0.06, D - 0.05, h + math.sin(ph) * 0.25 + math.sin(t * 3 + ph) * 0.05)
        k = 0
        t = t0
        while t < t1 - 1e-6:
            tn = min(t1, t + 0.15)
            s.props.append((t, tn, 'runaway_stripe', f, scale * 0.65, (k + i) % 8 + (10 if i % 2 else 0)))
            t = tn
            k += 1


def set_stripes(a, t, style):
    a.sp.setdefault('stripes', []).append((t, END + 1.0, style))


def catch(s, T, t, n_style, frm, D):
    """Tiger swings the net, catches, sticks the stripes on (wrong again) - running gag"""
    T.hold(t, t + 2.4, 'stripe_net#1', 'R')
    s.sfx(t, 'netswish', 0.9)
    T.gesture(t + 0.6, t + 1.8, 'pat', hand='L')
    s.sfx(t + 0.9, 'gluesplat', 0.5)
    s.sfx(t + 1.2, 'stripezip', 0.4)
    set_stripes(T, t + 1.4, n_style)
    F(T, t + 1.6, 'grin', 'wide', 'up', 'sparkle', 1.0)


# music: one phase per place - sitar-like lead + tabla palette
PHASES = [
    (0.0, 'stripes', dict(lib=False)),                                         # contest stage, poses
    (T_SNEEZE, 'chase', dict(lead='sitar', drums='tabla')),                    # ACHOO - the stripes run away
    (22.0, 'winter', dict(lead='sitar', drums='tabla', lib=False)),            # net, sled
    (TA2, 'snowfight', dict(lead='sitar', drums='tabla')),                     # sled chase
    (TB, 'calypso', dict(lead='sitar', drums='tabla')),                        # zebra waterhole
    (TB + 34.0, 'silly', dict(lead='sitar', drums='tabla', lib='Baby Animals Playing')),  # tickle chase
    (TC, 'sneaky', dict(lead='sitar', drums='tabla', lib=False)),              # bee cliff
    (TC + 24.0, 'chase', dict(lead='sitar', drums='taiko', key=2, lib='Whirlpool')),            # swarm chase
    (TD, 'sneaky', dict(lead='pizz', drums='tabla', key=-2, lib=False)),       # tiptoe on the croc
    (TD + 34.0, 'tension', dict(lead='sitar', drums='tabla')),                 # croc rolls over / CHOMP
    (TD + 50.0, 'dreamy', dict(lead='sitar', drums='tabla')),                  # mud bath + subscribe
    (TE, 'peekaboo', dict(lead='sitar', drums='tabla')),                       # sugarcane hide and seek
    (TF, 'funky', dict(lead='sitar', drums='tabla')),                          # village barber
    (TF + 40.0, 'heroic', dict(lead='sitar', drums='tabla', lib=False)),       # glue + hurry
    (TG, 'sad', dict(lead='sitar')),                                           # the chameleon
    (TG + 22.0, 'dreamy', dict(lead='sitar', drums='tabla', key=2, lib='Dew on the Roses')),           # sharing
    (TH, 'stripes', dict(key=2, lib=False)),                                   # night contest
    (TH + 26.0, 'victory', dict(lead='sitar', drums='tabla', lib=False)),                 # 10 10 10!
    (TH + 44.0, 'party', dict(lead='sitar', drums='tabla', lib=False)),        # dance
]


# ============================================================================= A: the snowy contest
def contest_place(s, t0, night=False, seed=2701, lit=None):
    loc = s.location(t0, name='snowy pine meadow - stripes contest' + (' at night' if night else ''), sky='night' if night else 'day',
                     ground='snow', seed=seed, snow=True, mountains='snow', far_style='pine', aurora=night, fireflies=False)
    for (x, D, sc) in ((-13.0, 14.0, 1.2), (-9.5, 15.5, 1.0), (10.0, 15.0, 1.1), (14.0, 13.6, 1.3), (-16.0, 12.0, 1.0)):
        loc.add('icy_tree', x=x, D=D, scale=sc)
    loc.add('contest_stage', x=0.0, D=12.0, night=night, lit=lit)
    loc.add('photo_camera', x=-3.6, D=9.2, flash=[t0 + 1.0, t0 + 3.4, t0 + 11.2] if not night else [t0 + 30.0, t0 + 31.0])
    loc.add('judges_table', x=6.0, D=9.8)
    return loc


def part_a(s, C):
    t = TA
    T, CH, GT, WL = C['tiger'], C['chameleon'], C['goat'], C['walrus']
    contest_place(s, t)
    s.title_banner(t + 0.4, t + 4.0, 'The Tiger Whose Stripes Ran Away', icon='sun')
    place(T, t, 0.0, 11.85, 0.8)
    T.no_shadow(t, TA + 30.0)
    place(GT, t, -4.4, 9.9)
    GT.face(t, 0.6)
    place(WL, t, 6.0, 10.4)
    place(CH, t, -2.9, 11.8, 0.8)
    CH.sp['tints'] = [(t, TA + 34.0, WHITE_SNOW)]
    CH.no_shadow(t, TA + 34.0)
    for (h0, h1) in ((t, TA + 25.6), (TA + 29.0, TB + 46.1), (TB + 52.0, TC + 9.1), (TC + 16.0, TE + 17.1)):
        CH.hide(h0, h1)
    # 1) Tiger poses on the stage - flash!
    T.gesture(t, t + 2.4, 'arms_up')
    F(T, t, 'grin', 'wide', 'up', 'sparkle', 1.2)
    GT.gesture(t + 0.6, t + 1.2, 'push')
    s.sfx(t + 1.0, 'camflash', 0.9)
    s.sfx(t + 0.3, 'wind', 0.4)
    S(s, t, ['tiger'], 'medium')
    T.gesture(t + 2.6, t + 4.4, 'hips')
    F(T, t + 2.6, 'smirk', 'wide', 'sly')
    s.sfx(t + 3.4, 'camflash', 0.9)
    s.crowd_react(t + 3.6, t + 5.0, 'cheer')
    s.sfx(t + 3.8, 'cheer', 0.5)
    S(s, t + 2.6, ['tiger'], 'close')
    # GOAL: the gold trophy + BEST STRIPES banner
    R(s, t + 4.6, -2.0, 4.8, 12.0, 0.6, 5.0)
    s.sfx(t + 4.8, 'sparkle', 0.8)
    # it's freezing... nose twitches... ACHOO!
    T.shiver(t + 7.0, t + 8.6)
    F(T, t + 7.2, 'wavy', 'wide', 'up', 'sweat', 1.0)
    s.sfx(t + 7.4, 'knees', 0.5)
    S(s, t + 7.0, ['tiger'], 'close')
    s.sfx(t + 8.6, 'inhale', 0.8)
    T.squash(t + 8.8, 1.12, 0.6)
    F(T, t + 8.8, 'o', 'closed', 'up')
    ts = T_SNEEZE
    s.sfx(ts, 'achoo', 1.0)
    T.squash(ts, 0.8, 0.3)
    F(T, ts, 'wow', 'closed', 'up')
    s.shake(ts, 5.0, 0.4)
    # ZZZIP - all the stripes peel off and swim away
    s.sfx(ts + 0.1, 'stripezip', 1.0)
    set_stripes(T, ts + 0.15, 'none')
    stripes_wiggle(s, ts + 0.1, ts + 0.7, 0.0, 11.85, 1.9, n=6, scale=1.5, seed=1)
    stripes_fly(s, ts + 0.7, ts + 4.6, (0.0, 11.85, 2.0), (16.0, 14.0, 5.0), n=8, spread=2.0, seed=2)
    R(s, ts - 0.2, -4.0, 4.0, 11.9, 0.4, 4.0)
    R(s, ts + 1.6, -4.0, 14.0, 12.4, 0.0, 7.6)
    # a plain orange cat!
    F(T, ts + 3.4, 'wow', 'wide', 'up', '!', 1.2)
    T.look_at(ts + 3.4, ts + 5.0, (0.0, 11.0, 0.0))
    S(s, ts + 3.6, ['tiger'], 'medium')
    s.crowd_react(ts + 4.4, ts + 6.4, 'gasp')
    s.sfx(ts + 4.6, 'ooh', 0.7)
    s.sfx(ts + 1.6, 'camflash', 0.7)
    # the judge holds up a score card: 2
    WL.hold(ts + 5.4, ts + 8.4, 'score_card#2', 'R')
    WL.gesture(ts + 5.4, ts + 7.4, 'hold_up', hand='R')
    F(WL, ts + 5.4, 'frown', 'wide', 'flat')
    S(s, ts + 5.4, ['walrus'], 'medium')
    T.gesture(ts + 7.4, ts + 9.4, 'cover_eyes')
    F(T, ts + 7.4, 'cry', 'cry', 'sad')
    s.sfx(ts + 7.6, 'fail', 0.6)
    S(s, ts + 7.4, ['tiger'], 'close')
    # determined: Goat hands him a butterfly net - contest at sunset!
    T.rise(ts + 9.8, ts + 10.4, 0.8, 0.0)
    T.slide(ts + 9.8, ts + 10.4, (-1.6, 9.8))
    T.no_shadow(ts + 9.8, ts + 10.4)
    GT.walk(ts + 9.8, ts + 11.0, (-2.8, 10.0))
    GT.hold(ts + 11.0, ts + 12.0, 'stripe_net', 'R')
    GT.gesture(ts + 11.0, ts + 12.0, 'offer')
    T.hold(ts + 12.0, TA2, 'stripe_net', 'R')
    T.gesture(ts + 12.2, ts + 13.4, 'hold_up', hand='R')
    F(T, ts + 12.2, 'grin', 'wide', 'angry', '!', 1.0)
    s.sfx(ts + 12.3, 'tada', 0.6)
    S(s, ts + 10.4, ['goat', 'tiger'], 'medium')
    WL.gesture(ts + 13.4, ts + 15.0, 'point', at='up')
    s.caption(ts + 13.6, ts + 16.4, 'Contest at sunset!')
    S(s, ts + 13.4, ['walrus', 'tiger'], 'medium')
    # (hint) a white chameleon blinks on the snowy stage
    R(s, ts + 16.4, -4.4, -1.4, 11.8, 0.6, 2.6)
    s.sfx(ts + 16.8, 'bloop', 0.4)
    F(CH, ts + 16.6, 'smile', 'wide', 'up')
    # down the mountain on a sled!
    T.walk(ts + 18.8, ts + 21.0, (8.0, 9.0))
    S(s, ts + 18.8, ['tiger'], 'medium', move=0.8)
    s.prop('sled', t, ts + 21.4, 8.6, 9.0, 0.0, scale=1.8)


def part_a2(s, C):
    t = TA2
    T = C['tiger']
    dip(s, t)
    loc = s.location(t, name='snowy pine slope down the mountain', sky='day', ground='snow', seed=2702, snow=True,
                     mountains='snow', far_style='pine', fireflies=False)
    for i, x in enumerate(range(-20, 80, 9)):
        loc.add('icy_tree', x=float(x), D=11.0 + (i % 3) * 1.4, scale=1.0 + (i % 2) * 0.3)
    loc.add('snowdrift', x=60.4, D=9.6, scale=1.6)
    # sled ride: Tiger sits on the sled, chasing the stripes between the pines
    path = [(-12.0, 9.0), (6.0, 8.6), (24.0, 9.6), (42.0, 8.8), (58.0, 9.0)]
    place(T, t, -12.0, 9.0, 0.3)
    T.sit(t, t + 18.0)
    T.no_shadow(t, t + 18.0)
    T.slide(t, t + 18.0, *path)
    T.hold(t, t + 7.0, 'stripe_net', 'R')
    s.on_actor('sled', t, t + 18.0, T, dh=-0.25, scale=1.8, dD=0.05)
    stripes_fly(s, t, t + 18.0, (-6.0, 9.6, 2.0), (66.0, 10.0, 2.0), n=5, spread=1.2, seed=5, wob=1.2)
    F(T, t, 'grin', 'wide', 'angry')
    for k in range(5):
        s.sfx(t + 0.5 + 3.3 * k, 'whoosh', 0.6)
    s.sfx(t + 0.2, 'snowcrunch', 0.6)
    S(s, t, ['tiger'], 'medium', move=0.4)
    S(s, t + 3.0, ['tiger'], 'close', move=0.4)
    S(s, t + 5.6, ['tiger'], 'medium', move=0.4)
    # catch 2 stripes mid-air!
    catch(s, T, t + 7.0, 'half', None, None)
    T.gesture(t + 7.0, t + 7.8, 'arms_up')
    S(s, t + 7.4, ['tiger'], 'close', move=0.4)
    F(T, t + 9.6, 'frown', 'wide', 'up', '?', 1.2)
    T.look_at(t + 9.6, t + 11.0, (0, 0, 0))
    S(s, t + 9.4, ['tiger'], 'medium', move=0.4)
    s.sfx(t + 10.0, 'boing', 0.5)
    # wobbly ride - big bump - crash into the snowdrift at the bottom
    R(s, t + 12.0, 30.0, 52.0, 10.0, -0.4, 7.0, move=1.0)
    T.rise(t + 14.0, t + 14.8, 0.3, 1.6)
    T.rise(t + 14.8, t + 15.6, 1.6, 0.3)
    s.sfx(t + 14.0, 'whoosh_up', 0.7)
    R(s, t + 15.0, 38.0, 60.0, 9.6, -0.4, 6.0, move=0.6)
    S(s, t + 16.6, ['tiger'], 'medium', move=0.4)
    tc = t + 18.0
    T.slide(tc, tc + 0.6, (60.0, 9.0))
    T.hide(tc + 0.6, tc + 3.0)
    s.sfx(tc + 0.6, 'snowfall', 0.9)
    s.sfx(tc + 0.7, 'thump', 0.7)
    R(s, tc - 0.4, 52.0, 66.0, 9.6, -0.4, 4.6)
    place(T, tc + 3.0, 60.0, 8.6, 0.0)
    T.rise(tc + 3.0, tc + 3.5, 0.6, 0.0)
    F(T, tc + 3.0, 'wow', 'dizzy', 'up', 'stars', 1.4)
    T.shake_head(tc + 3.6, tc + 4.6)
    s.sfx(tc + 3.0, 'pop', 0.7)
    S(s, tc + 3.0, ['tiger'], 'medium')
    T.hold(tc + 3.0, TB, 'stripe_net', 'R')


# ============================================================================= B: zebra waterhole
def part_b(s, C):
    t = TB
    T, Z, CH = C['tiger'], C['zebra'], C['chameleon']
    dip(s, t)
    loc = s.location(t, name='zebra waterhole on the warm savanna', sky='day', ground='savanna', seed=2703, fireflies=False)
    loc.add('pond', x=1.0, D=11.6, r=3.4, rd=1.4, lilies=0)
    for x in (-11.0, 9.0, 14.0):
        loc.add('acacia', x=x, D=14.0 + (x > 0) * 1.0)
    loc.add('tall_grass', x=-6.0, D=9.6) if False else None
    loc.add('bush', x=-8.0, D=10.4)
    loc.add('bush', x=8.0, D=10.0)
    place(T, t, -14.0, 9.0)
    T.hold(t, TC, 'stripe_net', 'R')
    place(Z, t, 0.4, 9.6)
    Z.face(t, 0.0)
    s.on_actor('stripe_patch', t, t + 24.6, Z, dh=0.75, scale=0.9, var=0, dD=-0.12)
    s.sfx(t + 0.3, 'bird', 0.4)
    s.sfx(t + 0.8, 'bubbles', 0.3)
    # Zebra poses at the water - with WAY too many stripes
    Z.gesture(t, t + 3.0, 'hips')
    F(Z, t, 'grin', 'wide', 'up', 'sparkle', 1.0)
    R(s, t, -6.0, 6.0, 10.6, -0.4, 4.6)
    S(s, t + 2.6, ['zebra'], 'medium')
    T.walk(t + 2.0, t + 6.0, (-3.4, 9.2))
    F(T, t + 6.2, 'wow', 'dizzy', 'up', 'stars', 1.4)
    T.shake_head(t + 7.0, t + 8.0)
    s.sfx(t + 6.4, 'boing', 0.6)
    S(s, t + 6.0, ['tiger'], 'close')
    S(s, t + 8.0, ['zebra', 'tiger'], 'medium')
    # tiptoe... peel one stripe... Zebra giggles (tickles!)
    T.tiptoe(t + 9.0, t + 11.4, (-0.6, 9.4))
    T.gesture(t + 11.6, t + 13.0, 'reach', at=(0.4, 9.5, 1.3), hand='L')
    Z.laugh(t + 12.6, t + 14.4)
    s.sfx(t + 12.8, 'giggle', 0.8)
    F(Z, t + 12.6, 'laugh', 'wide', 'up')
    S(s, t + 11.4, ['tiger', 'zebra'], 'medium')
    # the tickle chase round the waterhole
    Z.run(t + 14.4, t + 20.0, (5.4, 10.4), (4.0, 13.4), (-2.6, 13.6))
    T.run(t + 15.0, t + 20.6, (5.8, 10.0), (4.8, 13.6), (-1.6, 13.8))
    F(T, t + 15.0, 'grin', 'wide', 'angry')
    for k in range(4):
        s.sfx(t + 15.0 + 1.4 * k, 'step', 0.5)
    R(s, t + 14.4, -6.0, 9.0, 11.8, -0.4, 4.6)
    S(s, t + 17.4, ['zebra', 'tiger'], 'full')
    Z.run(t + 20.0, t + 24.0, (-4.6, 11.0), (-2.4, 9.4))
    T.run(t + 20.6, t + 24.6, (-4.2, 11.4), (-3.6, 9.8))
    S(s, t + 20.6, ['zebra', 'tiger'], 'full')
    # Zebra jumps... the stripes fly off into the pond
    Z.jump(t + 24.4, 0.8, 0.6)
    s.sfx(t + 24.4, 'boing', 0.6)
    s.sfx(t + 24.6, 'stripezip', 0.8)
    stripes_fly(s, t + 24.6, t + 26.0, (-2.4, 9.4, 1.4), (1.0, 11.4, 0.1), n=3, spread=0.6, seed=7, wob=0.3)
    stripes_wiggle(s, t + 26.0, t + 30.0, 1.0, 11.4, 0.05, n=3, scale=1.4, seed=2)
    s.sfx(t + 26.0, 'splash', 0.7)
    F(Z, t + 25.0, 'wow', 'wide', 'up')
    R(s, t + 24.2, -5.0, 5.0, 10.8, -0.4, 3.6)
    # net them out of the water (from the shore!)
    T.walk(t + 26.6, t + 27.6, (0.8, 9.9))
    T.gesture(t + 27.8, t + 29.6, 'reach', at=(1.0, 11.4, 0.1))
    s.sfx(t + 28.6, 'netswish', 0.8)
    s.sfx(t + 29.0, 'splash', 0.5)
    S(s, t + 27.6, ['tiger'], 'medium')
    catch(s, T, t + 30.0, 'zigzag', None, None)
    S(s, t + 30.6, ['tiger'], 'close')
    Z.walk(t + 30.0, t + 31.6, (-1.4, 9.6))
    Z.laugh(t + 32.0, t + 34.0)
    s.sfx(t + 32.2, 'laugh', 0.6)
    S(s, t + 32.0, ['zebra', 'tiger'], 'medium')
    F(T, t + 34.2, 'frown', 'wide', 'angry', 'anger', 1.0)
    T.look_at(t + 34.2, t + 35.6, (0.8, 9.9, 0.6))
    # Zebra hands him a mirror: zig-zags?! Both laugh
    Z.hold(t + 35.0, t + 36.6, 'mirror_hand', 'R')
    Z.gesture(t + 35.0, t + 36.6, 'offer')
    T.hold(t + 36.6, t + 39.0, 'mirror_hand', 'L')
    F(T, t + 37.0, 'wow', 'wide', 'up', '!', 1.0)
    T.laugh(t + 38.6, t + 40.4)
    s.sfx(t + 38.8, 'giggle', 0.6)
    S(s, t + 35.0, ['tiger'], 'close')
    # more stripes zip off towards the cliff
    s.sfx(t + 41.0, 'stripezip', 0.6)
    stripes_fly(s, t + 41.0, t + 45.0, (-12.0, 12.0, 3.0), (18.0, 14.0, 6.0), n=4, spread=1.0, seed=9)
    T.gesture(t + 41.8, t + 43.4, 'point', at=(14.0, 14.0, 5.0))
    F(T, t + 41.8, 'grin', 'wide', 'angry', '!', 1.0)
    R(s, t + 41.0, -14.0, 14.0, 12.0, -0.4, 8.0)
    S(s, t + 44.0, ['tiger'], 'medium')
    # (hint) a green chameleon on the bush blinks
    place(CH, t + 46.0, 8.0, 10.2, 0.6)
    CH.sp['tints'].append((t + 46.0, t + 52.0, (96, 150, 70)))
    CH.no_shadow(t + 46.0, t + 52.0)
    CH.hide(t + 52.0, TE + 20.0) if False else None
    R(s, t + 46.6, 6.6, 9.6, 10.0, 0.0, 2.4)
    s.sfx(t + 47.0, 'bloop', 0.4)
    T.sprint(t + 49.0, t + 53.0, (16.0, 9.4))
    Z.gesture(t + 49.0, t + 52.0, 'wave')
    s.sfx(t + 49.2, 'whoosh', 0.6)
    R(s, t + 49.0, -2.0, 18.0, 10.0, -0.4, 6.4)
    S(s, t + 53.0, ['zebra'], 'medium')
    Z.dance(t + 54.0, t + 60.0, 'twist')
    F(Z, t + 54.0, 'grin', 'wide', 'up', 'notes', 1.4)
    S(s, t + 58.0, ['zebra'], 'close')
    s.sfx(t + 58.2, 'giggle', 0.5)


# ============================================================================= C: bee cliff
def part_c(s, C):
    t = TC
    T, CH = C['tiger'], C['chameleon']
    dip(s, t)
    loc = s.location(t, name='bee cliff with wild flowers', sky='day', ground='grass', seed=2704, fireflies=False)
    loc.add('hive_cliff', x=6.0, D=12.6, hh=3.6)
    loc.add('flowers', x=-4.0, D=9.6, n=14, w=6.0)
    loc.add('flowers', x=2.0, D=11.0, n=10, w=5.0)
    loc.add('bush', x=-9.0, D=10.6, scale=1.4)
    loc.add('tree', x=-14.0, D=13.0)
    place(T, t, -14.0, 9.2)
    T.hold(t, TD, 'stripe_net', 'R')
    # the bees wear the stripes: super-bees!
    bees_path = lambda tt: (5.2 + math.sin(tt * 1.3) * 1.4, 12.2, 3.0 + math.sin(tt * 2.1) * 0.6)
    for k in range(int((24.0) / 0.12)):
        a0 = t + k * 0.12
        s.props.append((a0, a0 + 0.12, 'bees', bees_path, 3.2, k % 20))
    stripes_wiggle(s, t, t + 24.0, 5.2, 12.0, 3.0, n=3, scale=1.0, seed=4) if False else None
    for k in range(int(24.0 / 0.15)):
        a0 = t + k * 0.15
        s.props.append((a0, a0 + 0.15, 'stripe_patch', (lambda tt: (bees_path(tt)[0] + 0.1, 12.15, bees_path(tt)[2] - 0.15)), 1.2, 0))
    s.sfx(t + 0.3, 'buzz', 0.6)
    s.sfx(t + 3.0, 'buzz', 0.6)
    R(s, t, -4.0, 10.0, 12.0, -0.4, 6.0)
    T.walk(t + 2.0, t + 6.0, (-2.0, 9.6))
    F(T, t + 6.2, 'wow', 'wide', 'up', '!', 1.0)
    T.look_at(t + 6.2, t + 8.0, (5.2, 12.2, 3.0))
    S(s, t + 5.8, ['tiger'], 'medium')
    R(s, t + 8.0, 2.0, 9.0, 12.0, 1.6, 5.0)
    s.sfx(t + 8.2, 'buzz', 0.8)
    # (hint) a sandy chameleon on the cliff
    place(CH, t + 9.0, 8.2, 12.1, 1.6)
    CH.sp['tints'].append((t + 9.0, t + 16.0, (200, 160, 110)))
    CH.no_shadow(t + 9.0, t + 16.0)
    # Tiger sneaks up with the net...
    T.tiptoe(t + 11.0, t + 14.6, (3.6, 11.0))
    F(T, t + 11.0, 'smirk', 'wide', 'sly')
    S(s, t + 11.0, ['tiger'], 'medium')
    T.gesture(t + 15.0, t + 16.4, 'hold_up', hand='R')
    s.sfx(t + 15.6, 'netswish', 0.8)
    # ...and nets the HIVE by mistake
    s.sfx(t + 16.4, 'bonk', 0.6)
    F(T, t + 16.6, 'wow', 'wide', 'up', 'sweat', 1.2)
    s.sfx(t + 17.0, 'buzz_big', 0.9)
    R(s, t + 15.0, 1.0, 9.0, 11.8, -0.4, 5.6)
    S(s, t + 17.4, ['tiger'], 'close')
    # SWARM CHASE - zig-zag panic
    tc = t + 19.0
    T.run(tc, tc + 6.0, (-1.0, 9.6), (-4.0, 11.2), (-7.0, 9.4))
    F(T, tc, 'wow', 'wide', 'up', 'sweat', 2.0)
    T.gesture(tc, tc + 6.0, 'arms_up')

    def swarm(tt, tc=tc):
        x, D, h = T.world_pos(tt - 0.5)
        return (x + 1.2, D - 0.1, 1.6 + math.sin(tt * 6) * 0.2)
    for k in range(int(12.0 / 0.1)):
        a0 = tc + k * 0.1
        s.props.append((a0, a0 + 0.1, 'bees', swarm, 3.4, k % 20))
    for k in range(4):
        s.sfx(tc + 1.4 * k, 'buzz_big', 0.7)
    S(s, tc, ['tiger'], 'medium', move=0.5)
    S(s, tc + 2.6, ['tiger'], 'full')
    # dive into the bush - the swarm flies past... the stripes drop off the bees
    T.leap(tc + 6.0, tc + 6.8, (-9.0, 10.8), 1.0)
    T.hide(tc + 6.8, tc + 12.0)
    s.sfx(tc + 6.8, 'rustle', 0.9)
    R(s, tc + 6.0, -14.0, -2.0, 10.6, -0.4, 4.6)
    s.sfx(tc + 9.0, 'stripezip', 0.6)
    stripes_fly(s, tc + 9.0, tc + 10.6, (-7.0, 10.0, 2.0), (-8.4, 10.2, 0.05), n=3, spread=0.5, seed=11, wob=0.2)
    stripes_wiggle(s, tc + 10.6, tc + 13.6, -8.0, 10.2, 0.05, n=3, scale=1.3, seed=6)
    # Tiger peeks out, collects them - polka dots!
    place(T, tc + 12.0, -9.0, 10.0)
    T.rise(tc + 12.0, tc + 12.5, 0.5, 0.0)
    T.hold(tc + 12.0, TD, 'stripe_net', 'R')
    F(T, tc + 12.0, 'o', 'wide', 'up')
    s.sfx(tc + 12.0, 'rustle', 0.6)
    S(s, tc + 12.0, ['tiger'], 'medium')
    catch(s, T, tc + 13.6, 'polka', None, None)
    S(s, tc + 14.4, ['tiger'], 'close')
    T.gesture(tc + 16.4, tc + 17.6, 'shrug')
    F(T, tc + 16.6, 'smile', 'wide', 'up')
    s.sfx(tc + 17.0, 'giggle', 0.5)
    S(s, tc + 16.2, ['tiger'], 'medium')
    # off to the river - more stripes floating ahead
    stripes_fly(s, tc + 19.0, tc + 23.0, (-6.0, 11.0, 3.0), (14.0, 12.0, 2.0), n=2, spread=0.8, seed=13)
    T.skip(tc + 20.0, tc + 25.0, (10.0, 9.4))
    S(s, tc + 19.6, ['tiger'], 'medium', move=0.6)
    R(s, tc + 25.0, -4.0, 14.0, 11.4, -0.4, 6.0)
    s.sfx(tc + 25.4, 'buzz', 0.4)
    s.props.append((tc + 25.0, tc + 44.0, 'bees', (lambda tt: (5.2 + math.sin(tt * 1.3) * 1.4, 12.2, 3.0)), 3.2, 3))
    T.hide(tc + 30.0, TD) if False else None


# ============================================================================= D: the crocodile's mud bank
def part_d(s, C):
    t = TD
    T, CR = C['tiger'], C['crocodile']
    dip(s, t)
    loc = s.location(t, name='muddy river bank with reeds', sky='day', ground='jungle', seed=2705, fireflies=False)
    loc.add('river', D0=12.6, D1=15.4, flow=0.9)
    loc.add('mud', x=0.6, D=10.4, r=3.6, rd=1.3)
    loc.add('reeds', x=-8.0, D=11.6) if False else None
    loc.add('fern', x=-9.0, D=10.6)
    loc.add('fern', x=8.6, D=10.4)
    loc.add('palm', x=-12.0, D=12.0)
    place(T, t, -14.0, 9.2)
    T.hold(t, TE, 'stripe_net', 'R')
    place(CR, t, 1.2, 10.6)
    CR.sit(t, tc0 := t + 28.6)
    CR.sleep(t, t + 28.6)
    s.on_actor('stripe_patch', t, t + 23.0, CR, dh=0.35, scale=0.8, var=0, dD=-0.14)
    for k in range(6):
        s.sfx(t + 1.0 + 4.0 * k, 'snore', 0.6)
    s.sfx(t + 0.4, 'surf', 0.3)
    R(s, t, -6.0, 8.0, 11.0, -0.4, 4.6)
    S(s, t + 3.0, ['crocodile'], 'medium')
    T.walk(t + 2.0, t + 6.0, (-4.0, 9.4))
    F(T, t + 6.2, 'wow', 'wide', 'up', 'sweat', 1.2)
    T.gesture(t + 6.4, t + 7.6, 'cover_mouth', hand='L')
    s.sfx(t + 6.4, 'gulp', 0.7)
    S(s, t + 6.0, ['tiger'], 'close')
    # tiptoe through the mud... peel one stripe at a time
    T.tiptoe(t + 8.0, t + 12.0, (0.0, 9.8))
    s.sfx(t + 8.6, 'squelch', 0.6)
    s.sfx(t + 10.2, 'squelch', 0.6)
    s.sfx(t + 11.6, 'squelch', 0.6)
    S(s, t + 8.0, ['tiger'], 'medium')
    T.gesture(t + 12.4, t + 14.0, 'reach', at=(1.2, 10.5, 0.9), hand='L')
    s.sfx(t + 13.6, 'stripezip', 0.4)
    F(T, t + 14.0, 'grin', 'wide', 'up')
    S(s, t + 12.2, ['tiger', 'crocodile'], 'close')
    # the croc's tail twitches... he rolls over!
    CR.squash(t + 16.0, 0.9, 0.3)
    s.sfx(t + 16.0, 'creak', 0.5)
    F(T, t + 16.2, 'wow', 'wide', 'up', '!', 0.8)
    T.mode(t + 16.4, t + 19.0, 'tremble')
    S(s, t + 15.8, ['tiger'], 'close')
    CR.face(t + 19.6, 0.8)
    s.sfx(t + 19.6, 'thump', 0.6)
    R(s, t + 19.2, -2.0, 4.4, 10.6, -0.3, 2.6)
    T.gesture(t + 21.0, t + 23.0, 'reach', at=(1.6, 10.5, 0.9), hand='L')
    s.sfx(t + 22.6, 'stripezip', 0.4)
    S(s, t + 21.0, ['tiger', 'crocodile'], 'medium')
    # the last stripe is right under his nose... one eye opens
    F(CR, t + 25.0, 'smirk', 'open', 'sly')
    s.sfx(t + 25.2, 'dundun', 0.6)
    S(s, t + 25.0, ['crocodile'], 'close')
    F(T, t + 26.6, 'wow', 'wide', 'up', 'sweat', 1.0)
    T.gesture(t + 26.8, t + 28.0, 'reach', at=(2.0, 10.4, 0.7), hand='L')
    # CHOMP! - Tiger leaps into the mud
    tc = t + 28.6
    F(CR, tc, 'wow', 'wide', 'angry')
    CR.jump(tc, 0.5, 0.4)
    s.sfx(tc, 'chomp', 1.0)
    s.shake(tc, 6.0, 0.4)
    T.leap(tc + 0.1, tc + 1.0, (-2.6, 10.2), 1.6)
    s.sfx(tc + 1.0, 'splat', 0.9)
    s.prop('splash', tc + 1.0, tc + 1.6, -2.6, 10.1, 0.3, scale=2.2)
    T.fall(tc + 1.0, 1.6)
    s.on_actor('paint_splat', tc + 1.0, tc + 9.0, T, dh=0.9, scale=2.0, dD=-0.12, var=4)
    S(s, tc - 0.4, ['tiger', 'crocodile'], 'medium')
    R(s, tc + 1.0, -6.0, 2.0, 10.2, -0.3, 3.6)
    CR.laugh(tc + 2.0, tc + 4.0)
    s.sfx(tc + 2.2, 'laugh', 0.6)
    CR.sit(tc + 6.0, TE)
    CR.sleep(tc + 6.0, TE)
    # muddy tiger... crooked stripes now
    T.shake_head(tc + 3.6, tc + 4.8)
    s.sfx(tc + 3.8, 'squelch', 0.7)
    S(s, tc + 3.4, ['tiger'], 'medium')
    catch(s, T, tc + 6.0, 'crooked', None, None)
    S(s, tc + 6.6, ['tiger'], 'close')
    # (mid SUBSCRIBE) a calm moment: Tiger washes at the river edge, counts his stripes
    T.walk(tc + 9.6, tc + 12.0, (-5.0, 12.0))
    s.subscribe(t + 50.0, 'tiger')
    T.gesture(tc + 12.4, tc + 15.0, 'scratch')
    s.sfx(tc + 12.6, 'splash', 0.4)
    S(s, tc + 9.6, ['tiger'], 'medium')
    T.gesture(tc + 16.0, tc + 18.4, 'think')
    F(T, tc + 16.0, 'o', 'wide', 'up', '?', 1.4)
    S(s, tc + 16.0, ['tiger'], 'close')
    # the last runaway stripes hop into the sugarcane
    s.sfx(tc + 20.0, 'stripezip', 0.6)
    stripes_fly(s, tc + 20.0, tc + 24.0, (-14.0, 11.0, 2.0), (16.0, 12.0, 1.6), n=4, spread=1.0, seed=15)
    T.gesture(tc + 20.6, tc + 22.0, 'point', at=(14.0, 12.0, 1.6))
    F(T, tc + 20.6, 'grin', 'wide', 'angry', '!', 1.0)
    R(s, tc + 20.0, -14.0, 14.0, 11.4, -0.4, 6.4)
    S(s, tc + 22.4, ['tiger'], 'medium')
    T.sprint(tc + 24.0, tc + 29.0, (16.0, 9.6))
    S(s, tc + 24.0, ['tiger'], 'medium', move=0.6)
    S(s, tc + 27.6, ['crocodile'], 'medium')
    s.sfx(tc + 28.0, 'snore', 0.6)
    S(s, tc + 33.0, ['crocodile'], 'close')
    F(CR, tc + 33.0, 'smile', 'closed', 'flat', 'zzz', 3.0)


# ============================================================================= E: sugarcane field
def part_e(s, C):
    t = TE
    T, CH = C['tiger'], C['chameleon']
    dip(s, t)
    loc = s.location(t, name='tall sugarcane field', sky='day', ground='grass', seed=2706, fireflies=False)
    loc.add('sugarcane', x=0.0, D=11.0, w=26.0, depth=3.0, n=14, shake=[(t + 10.0, t + 13.0, -4.0, -1.0), (t + 26.0, t + 29.0, 3.0, 6.0),
                                                                    (t + 38.0, t + 40.0, -1.0, 2.0)])
    place(T, t, -15.0, 9.2)
    T.hold(t, TF, 'stripe_net', 'R')
    T.walk(t + 0.4, t + 4.6, (-6.0, 9.4))
    s.sfx(t + 0.4, 'rustle', 0.5)
    R(s, t, -14.0, 8.0, 10.8, -0.4, 5.0)
    S(s, t + 3.6, ['tiger'], 'medium')
    # the stripes look exactly like the cane shadows...
    F(T, t + 5.0, 'frown', 'wide', 'up', '?', 1.4)
    T.look_at(t + 5.0, t + 8.0, (-2.0, 11.0, 1.4))
    T.gesture(t + 5.6, t + 7.4, 'scratch')
    R(s, t + 6.0, -6.0, 2.0, 11.0, 0.0, 3.8)
    # ...but their little eyes blink!
    stripes_wiggle(s, t + 8.0, t + 13.0, -2.6, 10.9, 1.4, n=2, scale=1.3, seed=8)
    s.sfx(t + 8.6, 'bloop', 0.5)
    s.sfx(t + 9.6, 'bloop', 0.5)
    R(s, t + 8.0, -5.0, 0.0, 10.8, 0.4, 2.8)
    F(T, t + 10.0, 'grin', 'wide', 'sly', 'idea', 1.0)
    s.sfx(t + 10.0, 'ding', 0.6)
    S(s, t + 9.8, ['tiger'], 'close')
    T.tiptoe(t + 11.0, t + 12.6, (-3.2, 10.0))
    s.sfx(t + 12.8, 'netswish', 0.8)
    catch(s, T, t + 13.0, 'wavy', None, None)
    S(s, t + 11.0, ['tiger'], 'medium')
    S(s, t + 14.2, ['tiger'], 'close')
    # another pair of eyes in the canes... Tiger grabs the 'stripe' - it's the CHAMELEON's tail!
    place(CH, t + 17.0, 1.4, 11.2, 0.0)
    CH.sp['tints'].append((t + 17.0, t + 30.0, (70, 120, 50)))
    stripes_wiggle(s, t + 17.0, t + 20.0, 4.6, 11.0, 1.2, n=1, scale=1.3, seed=9)
    T.walk(t + 17.0, t + 19.4, (0.4, 10.2))
    T.gesture(t + 19.6, t + 21.0, 'reach', at=(1.9, 11.2, 0.3), hand='L')
    s.sfx(t + 20.8, 'eek', 0.9)
    CH.jump(t + 20.8, 0.6, 0.4)
    F(CH, t + 20.8, 'wow', 'wide', 'up', '!', 0.8)
    F(T, t + 21.0, 'wow', 'wide', 'up', '!', 1.0)
    T.jump(t + 21.0, 0.6, 0.45)
    S(s, t + 19.4, ['tiger', 'chameleon'], 'medium')
    S(s, t + 21.0, ['chameleon'], 'close')
    CH.walk(t + 22.0, t + 24.0, (4.0, 12.6))
    CH.hide(t + 24.0, TG)
    s.sfx(t + 22.2, 'rustle', 0.8)
    T.gesture(t + 23.0, t + 24.6, 'scratch')
    F(T, t + 23.0, 'o', 'dizzy', 'up', '?', 1.4)
    S(s, t + 23.0, ['tiger'], 'close')
    # the last two stripes: rustle-rustle... pounce!
    T.walk(t + 25.0, t + 26.6, (3.0, 10.0))
    T.gesture(t + 26.8, t + 28.6, 'hold_up', hand='R')
    stripes_wiggle(s, t + 26.0, t + 29.0, 4.6, 11.0, 1.2, n=2, scale=1.3, seed=10)
    T.leap(t + 28.6, t + 29.4, (4.4, 10.8), 1.0)
    s.sfx(t + 28.8, 'netswish', 0.8)
    s.sfx(t + 29.4, 'rustle', 0.9)
    T.hide(t + 29.4, t + 32.0)
    R(s, t + 26.0, -1.0, 8.0, 11.0, -0.4, 4.0)
    place(T, t + 32.0, 4.4, 10.4)
    T.rise(t + 32.0, t + 32.5, 0.6, 0.0)
    T.hold(t + 32.0, t + 36.0, 'stripe_net#1', 'R')
    T.gesture(t + 32.4, t + 34.0, 'hold_up', hand='R')
    F(T, t + 32.4, 'grin', 'wide', 'up', 'sparkle', 1.0)
    s.sfx(t + 32.6, 'tada', 0.7)
    S(s, t + 32.0, ['tiger'], 'medium')
    # stick them on... where's my mirror? (counting) - still some missing
    s.sfx(t + 35.4, 'gluesplat', 0.5)
    T.gesture(t + 36.0, t + 38.4, 'think')
    F(T, t + 36.0, 'frown', 'wide', 'up', '?', 1.2)
    S(s, t + 36.0, ['tiger'], 'close')
    # the sun is getting low - run to the village
    R(s, t + 39.6, -14.0, 14.0, 12.0, -0.4, 8.0)
    s.sfx(t + 40.0, 'bird', 0.4)
    T.sprint(t + 42.0, t + 47.0, (16.0, 9.4))
    s.sfx(t + 42.2, 'whoosh', 0.6)
    S(s, t + 42.0, ['tiger'], 'medium', move=0.6)
    stripes_fly(s, t + 44.0, t + 50.0, (-8.0, 12.0, 2.4), (18.0, 13.0, 3.0), n=2, spread=0.6, seed=17)
    R(s, t + 47.0, -10.0, 14.0, 12.0, -0.4, 6.0)
    S(s, t + 52.0, ['tiger'], 'medium') if False else None
    R(s, t + 52.0, -6.0, 10.0, 11.4, -0.4, 5.0)
    s.sfx(t + 52.4, 'rustle', 0.5)
    s.sfx(t + 58.0, 'bird', 0.4)


# ============================================================================= F: village barber at sunset
def part_f(s, C):
    t = TF
    T, PA, HG = C['tiger'], C['panda'], C['hedgehog']
    dip(s, t)
    loc = s.location(t, name='jungle village barber at sunset', sky='sunset', ground='jungle', seed=2707, fireflies=False)
    loc.add('hut', x=-6.0, D=13.0, sign='BARBER')
    loc.add('hut', x=9.0, D=14.0)
    loc.add('barber_pole', x=-3.2, D=12.2)
    loc.add('barber_chair', x=0.4, D=10.8)
    loc.add('palm', x=13.0, D=12.4)
    loc.add('lights', points=[(-12.0, 12.6), (-4.0, 12.8), (4.0, 12.8), (12.0, 12.6)])
    place(PA, t, 0.4, 10.75, 0.5)
    PA.sit(t, t + 30.0)
    PA.no_shadow(t, t + 30.0)
    s.on_actor('stripe_patch', t, t + 24.4, PA, dh=0.0, scale=0.55, var=0, dD=-0.15)
    place(HG, t, 1.8, 10.4)
    HG.gesture(t, t + 5.0, 'brush_shoulders')
    s.sfx(t + 0.6, 'snip', 0.7)
    s.sfx(t + 1.6, 'snip', 0.7)
    s.sfx(t + 3.0, 'snip', 0.7)
    R(s, t, -8.0, 6.0, 11.4, -0.4, 5.0)
    # Panda looks in the mirror... and LOVES her new stripes
    PA.hold(t + 3.0, t + 9.0, 'mirror_hand', 'L')
    PA.gesture(t + 3.0, t + 9.0, 'hold_up', hand='L')
    F(PA, t + 3.4, 'grin', 'heart', 'up', 'heart', 1.4)
    s.sfx(t + 3.6, 'aww', 0.6)
    S(s, t + 3.0, ['panda'], 'close')
    place(T, t, -15.0, 9.2)
    T.hold(t, TG, 'stripe_net', 'R')
    T.sprint(t + 4.0, t + 8.0, (-1.6, 9.6))
    s.sfx(t + 4.2, 'whoosh', 0.5)
    F(T, t + 8.2, 'wow', 'wide', 'up', '!', 1.0)
    S(s, t + 7.6, ['tiger', 'panda'], 'medium')
    # Tiger asks for them... Panda shakes her head (hugs herself)
    T.gesture(t + 9.6, t + 11.0, 'come_here')
    PA.shake_head(t + 11.0, t + 12.4)
    PA.gesture(t + 12.4, t + 14.4, 'hug')
    F(PA, t + 11.0, 'frown', 'wide', 'angry')
    S(s, t + 9.6, ['tiger', 'panda'], 'medium')
    F(T, t + 14.6, 'frown', 'open', 'sad')
    S(s, t + 14.6, ['tiger'], 'close')
    # the trade: a fresh bamboo stick for the stripes
    F(T, t + 16.4, 'grin', 'wide', 'up', 'idea', 1.0)
    s.sfx(t + 16.4, 'ding', 0.7)
    T.hold(t + 17.0, t + 20.0, 'stick', 'L')
    T.gesture(t + 17.0, t + 20.0, 'offer', hand='L')
    F(PA, t + 17.4, 'wow', 'heart', 'up', 'heart', 1.0)
    S(s, t + 16.4, ['tiger', 'panda'], 'medium')
    PA.hold(t + 20.0, t + 30.0, 'stick', 'R')
    PA.gesture(t + 20.4, t + 22.0, 'eat', hand='R')
    s.sfx(t + 20.6, 'chomp', 0.7)
    s.sfx(t + 21.6, 'crunch', 0.6)
    S(s, t + 20.0, ['panda'], 'close')
    s.sfx(t + 24.0, 'stripezip', 0.7)
    stripes_fly(s, t + 24.4, t + 26.0, (0.4, 10.7, 1.6), (-1.4, 9.6, 1.4), n=3, spread=0.4, seed=19, wob=0.2)
    # the barber GLUES every stripe on properly
    HG.walk(t + 25.0, t + 26.4, (-0.4, 9.4))
    HG.hold(t + 26.4, t + 34.0, 'glue_pot', 'L')
    HG.gesture(t + 26.6, t + 33.0, 'brush_shoulders')
    for k in range(4):
        s.sfx(t + 27.0 + 1.4 * k, 'gluesplat', 0.6)
    set_stripes(T, t + 31.0, 'half')
    F(T, t + 27.0, 'grin', 'wide', 'up')
    S(s, t + 26.4, ['hedgehog', 'tiger'], 'medium')
    S(s, t + 30.4, ['tiger'], 'close')
    s.sfx(t + 31.2, 'sparkle', 0.8)
    # ...but half are still missing! Tiger counts on his fingers
    T.gesture(t + 33.4, t + 36.0, 'think')
    F(T, t + 33.4, 'frown', 'open', 'sad', '?', 1.4)
    S(s, t + 33.2, ['tiger'], 'medium')
    HG.gesture(t + 36.0, t + 37.6, 'shrug')
    S(s, t + 36.0, ['hedgehog'], 'medium')
    # the sun is setting - hurry!
    R(s, t + 38.0, -12.0, 12.0, 12.0, 2.0, 10.0)
    s.sfx(t + 38.4, 'tick', 0.6)
    s.sfx(t + 39.4, 'tick', 0.6)
    F(T, t + 40.4, 'wow', 'wide', 'up', 'sweat', 1.2)
    S(s, t + 40.0, ['tiger'], 'close')
    PA.sit(t + 30.0, t + 30.01) if False else None
    PA.rise(t + 40.6, t + 41.0, 0.5, 0.0)
    PA.walk(t + 41.0, t + 43.0, (2.6, 10.0))
    PA.gesture(t + 43.4, t + 45.4, 'point', at='right')
    F(PA, t + 43.4, 'grin', 'wide', 'up')
    S(s, t + 41.0, ['panda'], 'medium')
    T.gesture(t + 45.6, t + 46.6, 'thumbs_up')
    S(s, t + 45.4, ['tiger', 'panda'], 'medium')
    T.sprint(t + 47.0, t + 52.0, (16.0, 9.6))
    s.sfx(t + 47.2, 'whoosh', 0.6)
    S(s, t + 47.0, ['tiger'], 'medium', move=0.6)
    for a in (PA, HG):
        a.gesture(t + 50.0, t + 55.0, 'wave')
    S(s, t + 51.6, ['panda', 'hedgehog'], 'medium')
    PA.dance(t + 56.0, TG, 'bounce')
    HG.dance(t + 56.0, TG, 'hop')
    S(s, t + 56.0, ['panda', 'hedgehog'], 'full')
    s.sfx(t + 56.4, 'giggle', 0.5)
    S(s, t + 61.0, ['panda'], 'close')


# ============================================================================= G: the chameleon at the bamboo puddle
def part_g(s, C):
    t = TG
    T, CH = C['tiger'], C['chameleon']
    dip(s, t)
    loc = s.location(t, name='bamboo grove with a puddle at dusk', sky='sunset', ground='jungle', seed=2708, fireflies=False)
    loc.add('bamboo', x=-8.0, D=12.0, n=9, points=[(-10.0, 12.0), (-6.0, 12.6)]) if False else None
    for x in (-10.0, -6.0, 7.0, 11.0):
        loc.add('snow_bamboo', x=x, D=12.0 + abs(x) * 0.05, n=6) if False else loc.add('palm', x=x, D=12.6)
    loc.add('puddle', x=0.6, D=10.4, r=1.2)
    loc.add('fern', x=-3.4, D=11.0)
    place(CH, t, 1.2, 9.6)
    CH.face(t, 0.0)
    CH.sp['tints'].append((t, t + 6.0, (110, 200, 80)))
    s.on_actor('stripe_patch', t, t + 19.6, CH, dh=0.3, scale=0.6, var=0, dD=-0.12)
    s.on_actor('stripe_patch', t + 21.0, END, CH, dh=0.35, scale=0.42, var=0, dD=-0.12)
    # a little sob... the chameleon wearing the last stripes, admiring itself in the puddle
    s.sfx(t + 0.6, 'crickets', 0.4)
    CH.look_at(t, t + 6.0, (0.6, 10.4, 0.0))
    F(CH, t, 'smile', 'heart', 'up', 'heart', 1.6)
    CH.gesture(t + 1.0, t + 3.6, 'hips')
    R(s, t, -2.0, 4.0, 9.8, -0.3, 2.6)
    S(s, t + 3.0, ['chameleon'], 'close')
    place(T, t, -14.0, 9.4)
    T.hold(t, TH, 'stripe_net', 'R')
    T.walk(t + 2.0, t + 6.4, (-2.6, 9.6))
    F(T, t + 6.6, 'wow', 'wide', 'up', '!', 1.0)
    S(s, t + 6.2, ['tiger', 'chameleon'], 'medium')
    # caught! The chameleon tries to vanish... but the stripes float in the air
    F(CH, t + 7.6, 'wow', 'wide', 'up', 'sweat', 1.0)
    CH.sp['tints'].append((t + 8.4, t + 16.0, (96, 120, 70)))
    s.sfx(t + 8.6, 'bloop', 0.6)
    S(s, t + 8.4, ['chameleon'], 'close')
    F(T, t + 10.4, 'grin', 'wide', 'up')
    T.laugh(t + 10.6, t + 12.0)
    s.sfx(t + 10.8, 'giggle', 0.6)
    S(s, t + 10.4, ['tiger'], 'medium')
    # it gives them back, sad
    CH.cry(t + 12.0, t + 15.0)
    s.sfx(t + 12.4, 'aww', 0.6)
    S(s, t + 12.0, ['chameleon'], 'close')
    T.walk(t + 15.0, t + 16.0, (-0.6, 9.6))
    T.gesture(t + 16.2, t + 17.8, 'pat')
    F(T, t + 16.2, 'smile', 'heart', 'up')
    S(s, t + 15.4, ['tiger', 'chameleon'], 'medium')
    # SHARING: half for Tiger, half for the Chameleon
    F(T, t + 18.4, 'grin', 'wide', 'up', 'idea', 1.0)
    s.sfx(t + 18.4, 'ding', 0.7)
    s.sfx(t + 19.6, 'stripezip', 0.6)
    stripes_fly(s, t + 19.6, t + 21.0, (1.2, 9.5, 1.0), (-0.6, 9.5, 1.2), n=2, spread=0.3, seed=21, wob=0.2)
    set_stripes(T, t + 21.0, 'normal')
    s.sfx(t + 21.0, 'gluesplat', 0.5)
    T.gesture(t + 21.2, t + 22.4, 'thumbs_up')
    S(s, t + 19.4, ['tiger', 'chameleon'], 'medium')
    F(CH, t + 22.6, 'grin', 'heart', 'up', 'heart', 1.4)
    CH.jump(t + 22.8, 0.6, 0.5)
    s.sfx(t + 23.0, 'tiny_cheer', 0.7)
    S(s, t + 22.4, ['chameleon'], 'close')
    CH.gesture(t + 25.0, t + 27.0, 'hug')
    T.gesture(t + 25.0, t + 27.0, 'hug')
    S(s, t + 25.0, ['tiger', 'chameleon'], 'medium')
    # together: to the contest! (Chameleon rides on Tiger's shoulders)
    CH.attach.append((t + 28.0, TH, T, 0.0, -0.08, 1.5, True))
    CH.sit(t + 28.0, TH)
    CH.no_shadow(t + 28.0, TH)
    T.sprint(t + 29.0, t + 34.0, (16.0, 9.6))
    s.sfx(t + 29.2, 'whoosh', 0.6)
    S(s, t + 29.0, ['tiger', 'chameleon'], 'medium', move=0.6)
    R(s, t + 34.0, -8.0, 14.0, 12.0, 1.0, 9.0)


# ============================================================================= H: night contest
def part_h(s, C, crowd):
    t = TH
    T, CH, GT, WL = C['tiger'], C['chameleon'], C['goat'], C['walrus']
    dip(s, t)
    contest_place(s, t, night=True, seed=2709, lit=t + 2.0)
    for a in crowd:
        a.hide(TA + 35.0, t)
    place(GT, t, -4.4, 9.4)
    GT.face(t, 0.6)
    place(WL, t, 6.0, 10.4)
    C['zebra'].hide(TB + 61.0, t)
    for n, (x, D) in (('zebra', (-8.6, 9.8)), ('panda', (-10.4, 10.4)), ('crocodile', (9.4, 9.0)), ('hedgehog', (8.0, 8.6))):
        place(C[n], t, x, D)
        C[n].face(t, 0.4 if x < 0 else -0.4)
    for n in ('panda', 'hedgehog'):
        C[n].hide(TG, t)
    C['crocodile'].hide(TE, t)
    s.sfx(t + 0.3, 'wind', 0.4)
    s.sfx(t + 2.0, 'sparkle', 0.6)
    R(s, t, -12.0, 12.0, 12.0, -0.4, 8.0)
    # the two half-striped friends walk on stage
    place(T, t + 3.0, -2.0, 11.85, 0.8)
    T.no_shadow(t + 3.0, END)
    place(CH, t + 3.0, -1.0, 11.85, 0.8)
    CH.no_shadow(t + 3.0, END)
    CH.attach[:] = [a for a in CH.attach if a[0] < t]
    T.walk(t + 3.4, t + 5.0, (-0.6, 11.85))
    CH.walk(t + 3.4, t + 5.0, (0.8, 11.85))
    S(s, t + 3.4, ['tiger', 'chameleon'], 'medium')
    # silence... then they POSE together - flash!
    s.sfx(t + 6.0, 'crickets', 0.6)
    s.crowd_react(t + 6.0, t + 8.0, 'gasp')
    S(s, t + 6.0, ['walrus'], 'medium')
    T.gesture(t + 8.0, t + 10.0, 'arms_up')
    CH.gesture(t + 8.0, t + 10.0, 'hips')
    F(T, t + 8.0, 'grin', 'wide', 'up', 'sparkle', 1.0)
    F(CH, t + 8.0, 'grin', 'wide', 'up', 'sparkle', 1.0)
    S(s, t + 8.0, ['tiger', 'chameleon'], 'close')
    # the chameleon shows off: rainbow colours!
    cols = [(240, 90, 90), (250, 190, 60), (110, 200, 90), (90, 160, 240), (200, 110, 220)]
    for k, c in enumerate(cols):
        CH.sp['tints'].append((t + 10.6 + 0.7 * k, t + 11.3 + 0.7 * k, c))
    s.sfx(t + 10.6, 'magic', 0.8)
    S(s, t + 10.4, ['chameleon'], 'close')
    s.sfx(t + 30.0, 'camflash', 0.9) if False else None
    # 10 - 10 - 10!
    tj = t + 15.0
    WL.hold(tj, tj + 6.0, 'score_card#10', 'R')
    WL.gesture(tj, tj + 3.0, 'hold_up', hand='R')
    GT.hold(tj + 0.6, tj + 6.0, 'score_card#10', 'R')
    GT.gesture(tj + 0.6, tj + 3.0, 'hold_up', hand='R')
    for k in range(2):
        s.sfx(tj + 0.6 * k, 'ding', 0.8)
    S(s, tj, ['walrus', 'goat'], 'medium')
    s.crowd_react(tj + 2.0, tj + 6.0, 'cheer')
    s.sfx(tj + 2.2, 'cheer', 1.0)
    for n in ('zebra', 'panda', 'crocodile', 'hedgehog'):
        C[n].gesture(tj + 2.0, tj + 5.0, 'cheer')
        F(C[n], tj + 2.0, 'grin', 'wide', 'up')
    R(s, tj + 2.6, -12.0, 12.0, 11.0, -0.4, 6.0)
    # both win the trophy
    WL.walk(tj + 6.0, tj + 8.0, (3.4, 11.3))
    WL.walk(tj + 10.0, tj + 12.0, (6.0, 10.4))
    WL.hold(tj + 8.0, tj + 9.4, 'trophy', 'R')
    WL.gesture(tj + 8.0, tj + 9.4, 'offer')
    T.hold(tj + 9.4, TEND, 'trophy', 'R')
    CH.gesture(tj + 9.4, tj + 11.4, 'hold_up', hand='L')
    T.gesture(tj + 9.4, tj + 11.4, 'hold_up', hand='R')
    F(T, tj + 9.4, 'laugh', 'wide', 'up', 'heart', 1.2)
    F(CH, tj + 9.4, 'laugh', 'wide', 'up', 'heart', 1.2)
    s.sfx(tj + 9.6, 'tada', 1.0)
    s.sfx(tj + 10.0, 'win', 0.7)
    S(s, tj + 8.0, ['walrus', 'tiger', 'chameleon'], 'medium')
    S(s, tj + 10.6, ['tiger', 'chameleon'], 'close')
    # last laugh: it's cold... ACHOO! the stripes wobble... and STAY (glued)
    ts = tj + 13.6
    T.shiver(ts, ts + 1.2)
    s.sfx(ts + 1.2, 'inhale', 0.7)
    F(T, ts + 1.2, 'o', 'closed', 'up')
    s.sfx(ts + 2.2, 'achoo', 1.0)
    T.squash(ts + 2.2, 0.8, 0.3)
    s.shake(ts + 2.2, 4.0, 0.3)
    for k in range(3):
        set_stripes(T, ts + 2.4 + 0.3 * k, 'crooked' if k % 2 == 0 else 'normal')
    for a in (CH, WL, GT, C['zebra'], C['panda']):
        F(a, ts + 2.3, 'wow', 'wide', 'up')
    S(s, ts, ['tiger'], 'close')
    F(T, ts + 3.8, 'grin', 'wide', 'up', 'sparkle', 1.0)
    CH.hold(ts + 4.0, ts + 6.0, 'glue_pot', 'L')
    CH.gesture(ts + 4.0, ts + 6.0, 'hold_up', hand='L')
    F(CH, ts + 4.0, 'smirk', 'wide', 'sly')
    s.sfx(ts + 4.2, 'gluesplat', 0.6)
    S(s, ts + 3.8, ['tiger', 'chameleon'], 'medium')
    for a in (T, CH, WL, GT, C['zebra'], C['panda'], C['crocodile'], C['hedgehog']):
        a.laugh(ts + 6.0, ts + 8.0)
    s.sfx(ts + 6.2, 'laugh', 0.8)
    R(s, ts + 6.0, -12.0, 12.0, 11.0, -0.4, 6.0)
    # DANCE (<= 28 s) + SUBSCRIBE
    td = ts + 8.4
    dl = TEND - td - 1.0
    styles = {'tiger': 'bounce', 'chameleon': 'hop', 'walrus': 'arms', 'goat': 'twist', 'zebra': 'robot', 'panda': 'spin',
              'crocodile': 'twist', 'hedgehog': 'hop'}
    for n, st in styles.items():
        C[n].dance(td, td + dl, st)
        F(C[n], td, 'grin', 'wide', 'up')
    s.subscribe(td + 5.0, 'tiger')
    shots = [['tiger', 'chameleon'], ['zebra', 'panda'], ['walrus', 'goat'], ['crocodile', 'hedgehog'], ['chameleon'], ['tiger'],
             ['tiger', 'chameleon']]
    for k, grp in enumerate(shots):
        S(s, td + k * (dl / len(shots)), grp, 'medium')
    # The End
    for n in styles:
        C[n].gesture(TEND + 0.4, END, 'wave')
    s.end_card(TEND + 0.3, TEND + 6.0, 'The End', "You're special just as you are!")
    R(s, TEND, -8.0, 8.0, 11.4, -0.4, 5.6)
    s.subscribe_full(TEND + 6.0, 'tiger')


# ============================================================================= build
def build():
    s = Story('The Tiger Whose Stripes Ran Away', duration=END, seed=2727)
    s.lighting = True
    s.music_fx = True
    s.music_lib = 0.35
    s.music_flow = True
    s.FLOW_MIN = 6.0
    s.soft_bass = True
    s.eyes_open = True
    s.sub_button_only = True
    C = {}
    for n in ('tiger', 'chameleon', 'goat', 'walrus', 'zebra', 'crocodile', 'panda', 'hedgehog'):
        C[n] = s.add(n, x=0.0, D=8.6)
    crowd = []
    for (kind, x, D, kw) in (('arcticfox', -8.0, 10.6, {}), ('deer', -6.6, 11.2, {}), ('meerkat', 8.4, 10.6, {}),
                             ('ostrich', 10.0, 11.4, {})):
        try:
            crowd.append(s.extra(kind, x, D, style='watch', react=True, **kw))
        except Exception:
            crowd.append(s.extra('fox', x, D, style='watch', react=True, fur=(244, 246, 252)))
    for n in ('zebra', 'crocodile', 'panda', 'hedgehog'):
        C[n].hide(0.0, {'zebra': TB, 'crocodile': TD, 'panda': TF, 'hedgehog': TF}[n])
    C['zebra'].hide(TC, TH)
    C['crocodile'].hide(TE, TH)
    C['panda'].hide(TG, TH)
    C['hedgehog'].hide(TG, TH)
    C['goat'].hide(TA2, TH)
    C['walrus'].hide(TA2, TH)
    part_a(s, C)
    part_a2(s, C)
    part_b(s, C)
    part_c(s, C)
    part_d(s, C)
    part_e(s, C)
    part_f(s, C)
    part_g(s, C)
    part_h(s, C, crowd)
    for (tm, mood, kw) in PHASES:
        s.music(tm, mood, **kw)
    s.thumbnail(T_SNEEZE + 1.0, "WHERE'D THEY GO?!", 'WATCH TILL THE END!', rect=(-3.4, 5.0, 11.9, 0.4, 4.4),
                faces={'tiger': dict(mouth='wow', eyes='wide', brows='up')})
    return s
