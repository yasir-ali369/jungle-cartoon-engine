"""EP016 - The Mystery Letter (Rabbit the Jungle Mailman)  (~8:35)   MYSTERY LETTER KIT

Cast: Rabbit (main, the jungle mailman), Pip the Hedgehog (NEW - very shy, curls into a spiky BALL and rolls away when
nervous: running gag, payoff = the last laugh), Bucky the Beaver (NEW - yellow hard hat, chews everything, builds everything),
Nutty the Squirrel (NEW - hides everything and forgets where), Owl (cameo in a tree hole).

HOOK (0:00-0:38): Rabbit sorts the mail on the flat roof of the POST OFFICE - a gust blows every letter away; he spins, runs,
slides down the lean-to roof and drops into the mail cart, which rolls downhill while he catches letters (one on his nose, one
in his ear) - crash into a bush. FLASH: a spiky ball covered in berries rolls past with Rabbit chasing it. All letters are back
but one: no name, just a red heart. Whose is it? Something in the bushes is watching...
BEAVER POND: Bucky on his dam thinks the letter is wood and chews it; tug of war - a log pops out of the dam and a jet of
water soaks Rabbit; Bucky plugs the leak with his tail. Not his - he joins.
HOLLOW-TREE VILLAGE: Nutty drops acorns on their heads, grabs the letter, hides it in a hole... and forgets which one. Hole 1:
angry Owl. Hole 2: an acorn shower on Bucky's hat. Hole 3: bees - chase around the trees. Hole 4: the letter! Not hers either.
GIANT MUSHROOM FOREST: Rabbit bounces up a toadstool and spots two little eyes in a berry bush - they sneak up... Pip! He curls
into a ball and rolls between their legs - triple bonk - chase.
BERRY VALLEY: the ball rolls through the berry bushes and comes out covered in berries (Nutty eats one off him); Rabbit trips,
the letter flies and sticks on Pip's spikes; the friends drop down panting (mid-video subscribe).
STREAM GLEN: Pip uncurls on the bank, steps back, slips into the stream and drifts away; Bucky chews down a tree - TIMBER - a log
bridge; Rabbit lies on it, Nutty holds his feet, and he grabs Pip. Pip shakes off and shyly waves: come with me.
PIP'S BURROW AT SUNSET: a board full of drawings of Rabbit delivering the mail... Pip blushes and hides his face.
FIREFLY MEADOW AT NIGHT: Pip pulls the letter off his spikes and gives it to Rabbit: it's for HIM - a drawing of the two of them
with a heart. Rabbit hugs him - OUCH, spikes! - then a careful hug; Rabbit gives Pip a letter back; Pip dances for the first time.
ROOF PARTY: lights on the post office, everybody dances; Pip spins so fast he curls into a ball, rolls down the lean-to roof
into the mail cart and rolls away downhill - Rabbit jumps in after him - both ride off laughing.
Moral: One small step of friendship can change someone's whole day!
"""
import math
import random
from engine import *

TA = 0.0            # post office roof (hook)
TFL = 14.0          # flash: the berry ball chase
TA2 = 16.4          # the bush at the bottom of the hill - the mystery letter
TB = 48.8           # beaver pond
TC = 108.8          # hollow-tree village
TD = 180.8          # giant mushroom forest
TE = 236.8          # berry valley
TF = 290.8          # stream glen (rescue)
TG = 360.8          # Pip's burrow at sunset
TH = 402.8          # firefly meadow at night
TI = 460.8          # roof party at night
TEND = 515.8
END = TEND + 6.5 + 3.0

ROOF = 2.6          # post office roof deck height
PO_D = 9.0          # post office depth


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


def ball(a, t0, t1):
    a.sp['ball'] = a.sp.get('ball', []) + [(t0, t1)]


def curl(s, H, t, dur):
    """Pip gets scared: curls into a ball (with a little pop sound) for dur seconds"""
    F(H, t - 0.3, 'wow', 'wide', 'up', '!', 0.5)
    ball(H, t, t + dur)
    s.sfx(t, 'pop', 0.8)
    s.sfx(t + 0.05, 'squeak', 0.6)
    H.squash(t, 0.8, 0.2)


def dogshake(s, a, t):
    a.mode(t, t + 0.9, 'shake')
    x, D, h = a.world_pos(t)
    for k in range(3):
        s.prop('water_jet', t + k * 0.25, t + k * 0.25 + 0.35, x + (k - 1) * 0.45, D - 0.1, a.sp['H'] * 0.6, scale=1.5, var=k)
    s.sfx(t, 'squelch', 0.6)


class Cart:
    """the red mail cart = an invisible carrier the cart drawing follows; a rider sits inside it"""
    def __init__(self, s):
        self.s = s
        self.c = s.extra('human', -40.0, 8.6, react=False)
        self.c.hide(0.0, 1e9)

    def show(self, t0, t1, var=0):
        self.s.on_actor('mail_cart', t0, t1, self.c, dh=0.0, dD=-0.06, scale=1.0, var=var)

    def at(self, t, x, D):
        self.c.teleport(t, x, D)

    def roll(self, t0, t1, *pts):
        self.c.slide(t0, t1, *pts)

    def ride(self, a, t0, t1, dx=0.0):
        a.carried_by(t0, t1, self.c, dx=dx, dD=0.04, h=0.35)
        a.sit(t0, t1)
        a.no_shadow(t0, t1)


# ============================================================================= locations
def post_office_hill(s, t0, sky='day', seed=1601, lit=False, party=False):
    loc = s.location(t0, name='post office ' + sky, sky=sky, ground='grass', seed=seed, mountains='green', fireflies=False)
    loc.add('post_office', x=0.0, D=PO_D, lit=lit)
    loc.add('path', points=[(-3.0, 7.8), (4.6, 8.4), (10.0, 7.6), (18.0, 6.8)], width=1.7)
    loc.add('tree', x=-5.6, D=11.0)
    loc.add('cabin', x=-11.0, D=16.0, scale=0.8, lit=lit)
    loc.add('cabin', x=9.0, D=17.0, scale=0.7, roof=(60, 110, 170), lit=lit)
    loc.add('flowers', x=-3.0, D=6.6, n=8, w=2.0)
    loc.add('bush', x=17.4, D=7.4, h=1.1, wide=1.6)
    loc.add('bush', x=19.6, D=8.2, h=0.9)
    loc.add('fence', x0=-9.0, x1=-3.4, D=10.4)
    loc.scatter_grass(70, avoid=[(0.0, PO_D, 2.6), (5.0, 8.3, 1.4)])
    return loc


def beaver_pond(s, t0, seed=1602):
    loc = s.location(t0, name='beaver pond', sky='day', ground='grass', seed=seed, mountains='green', far_style='pine')
    loc.add('pond', x=0.5, D=10.2, r=4.2, rd=1.4, lilies=6)
    loc.add('dam', x=0.5, D=12.0, w=4.4, h=1.6, leak=[(TB + 21.6, TB + 26.6)], hole=-3.6)
    loc.add('lodge', x=6.8, D=11.6)
    loc.add('reeds', x=-5.2, D=8.6)
    loc.add('reeds', x=5.2, D=8.4)
    loc.add('log', x=-3.2, D=7.4, length=1.6)
    loc.add('tree', x=-8.0, D=13.0, scale=1.1)
    loc.add('bush', x=-6.8, D=9.4, h=0.9)
    loc.scatter_grass(70, avoid=[(0.5, 10.2, 4.8)])
    return loc


def tree_village(s, t0, seed=1603):
    loc = s.location(t0, name='hollow-tree village', sky='day', ground='jungle', seed=seed)
    loc.add('hollow_tree', x=-5.6, D=10.4, door=True, shake=[(TC + 26.0, TC + 27.0)])
    loc.add('hollow_tree', x=-1.2, D=11.8, shake=[(TC + 33.0, TC + 34.0)])
    loc.add('hollow_tree', x=3.4, D=10.6, door=True, shake=[(TC + 40.0, TC + 41.0)])
    loc.add('hollow_tree', x=7.8, D=12.2, shake=[(TC + 52.0, TC + 53.0)])
    loc.add('mushroom', x=-3.2, D=8.0)
    loc.add('mushroom', x=1.2, D=7.6)
    loc.add('fern', x=6.0, D=8.2)
    loc.add('bush', x=-9.6, D=9.4, h=0.9)
    loc.scatter_grass(70, avoid=[(-5.6, 10.4, 1.4), (3.4, 10.6, 1.4)])
    return loc


def mushroom_forest(s, t0, seed=1604):
    loc = s.location(t0, name='giant mushroom forest', sky='day', ground='jungle', seed=seed)
    loc.add('big_mushroom', x=-2.8, D=8.6, bounce=[(TD + 6.4, TD + 6.9), (TD + 7.6, TD + 8.1), (TD + 8.8, TD + 9.3)])
    loc.add('big_mushroom', x=4.2, D=11.6, scale=1.5, color=(240, 140, 40))
    loc.add('big_mushroom', x=-8.0, D=12.6, scale=1.8, color=(170, 80, 200))
    loc.add('big_mushroom', x=9.6, D=10.6, scale=1.1)
    loc.add('berry_bush', x=2.0, D=7.4, shake=[(TD + 14.0, TD + 15.0), (TD + 26.0, TD + 27.0)])
    loc.add('fern', x=-5.4, D=7.6)
    loc.scatter_grass(50, avoid=[(2.0, 7.4, 1.0)])
    return loc


def berry_valley(s, t0, seed=1605):
    loc = s.location(t0, name='berry valley', sky='day', ground='grass', seed=seed, mountains='green')
    for k, (x, D) in enumerate(((-7.0, 9.0), (-3.2, 10.2), (0.6, 8.8), (3.8, 10.4), (7.4, 9.0), (10.6, 10.2))):
        loc.add('berry_bush', x=x, D=D, scale=1.0 + 0.15 * (k % 2))
    loc.add('stump', x=12.6, D=8.2)
    loc.add('rock', x=-10.0, D=11.0)
    loc.add('flowers', x=4.0, D=6.6, n=8, w=2.4)
    loc.scatter_grass(70)
    return loc


def stream_glen(s, t0, seed=1606):
    loc = s.location(t0, name='stream glen', sky='day', ground='grass', seed=seed, mountains='green', far_style='pine')
    loc.add('waterfall', x=0.6, D=24.0)
    loc.add('stream', x0=-0.5, x1=1.7, D0=2.0, D1=22.0, flow=1.0)
    loc.add('log_bridge', x0=-2.4, x1=2.6, D=6.4, chew=[(TF + 24.0, TF + 28.4)], fall=(TF + 28.6, TF + 30.0))
    loc.add('tree', x=-6.0, D=11.0)
    loc.add('rock', x=4.6, D=8.6)
    loc.add('reeds', x=-2.6, D=10.0)
    loc.add('bush', x=6.8, D=11.0, h=0.9)
    loc.scatter_grass(60, avoid=[(0.6, 10.0, 1.6)])
    return loc


def burrow_sunset(s, t0, seed=1607):
    loc = s.location(t0, name='pip burrow', sky='sunset', ground='grass', seed=seed, mountains='green')
    loc.add('burrow', x=0.0, D=10.0)
    loc.add('tree', x=-6.0, D=12.0)
    loc.add('flowers', x=-3.0, D=7.6, n=8, w=2.0)
    loc.add('fence', x0=4.8, x1=9.6, D=11.0)
    loc.scatter_grass(60, avoid=[(0.0, 10.0, 2.0)])
    return loc


def firefly_meadow(s, t0, seed=1608):
    loc = s.location(t0, name='firefly meadow', sky='night', ground='grass', seed=seed, fireflies=True, mountains='green')
    loc.add('flowers', x=-2.0, D=7.0, n=10, w=3.0)
    loc.add('flowers', x=3.4, D=8.0, n=10, w=3.0)
    loc.add('bush', x=-5.6, D=9.0, h=1.0, wide=1.4)
    loc.add('tree', x=6.4, D=12.0)
    loc.fly_glow = 0.3
    loc.flies = [(x, D + 4.0, h, ph) for (x, D, h, ph) in loc.flies]
    loc.scatter_grass(70)
    return loc


# ============================================================================= A: hook on the post office roof
def part_a(s, R, H, CT):
    t = TA
    s.music(t, 'funky')
    s.title_card(t + 0.3, t + 4.0, 'Jungle Tales', 'The Mystery Letter')
    R.teleport(t, -1.0, PO_D - 0.15)
    R.rise(t, t + 0.01, ROOF, ROOF)
    R.ok_water = [(t, t + 14.0)]
    R.hold(t, t + 1.5, 'letter', 'R')
    R.gesture(t, t + 1.4, 'hold_up', hand='R')
    F(R, t, 'grin', 'happy', 'up', 'notes', 1.4)
    for k in range(5):
        s.prop('letter', t, t + 1.5, -1.9 + k * 0.35, PO_D - 0.2, ROOF + 0.02, scale=1.4, var=2 + k)
    s.shot_rect(t, -3.4, 2.6, PO_D, ROOF - 0.6, ROOF + 1.7)
    # WHOOSH - a gust blows every letter off the roof
    s.sfx(t + 1.4, 'whoosh', 1.2)
    s.sfx(t + 1.6, 'fan', 0.6)
    targets = [(6.0, 8.2, 1.6), (8.6, 7.8, 1.3), (10.4, 7.7, 1.7), (12.4, 7.6, 1.6), (-4.0, 8.0, 0.0), (14.4, 7.4, 1.5)]
    for k, to in enumerate(targets):
        s.drop('letter', t + 1.5 + k * 0.08, t + 3.6 + k * 0.3, (-1.9 + k * 0.35, PO_D - 0.2, ROOF + 0.1), to, arc=1.6, scale=1.4, var=2 + k,
               stay=0.0)
    R.spin(t + 1.6, t + 2.6, 2)
    F(R, t + 1.6, 'wow', 'wide', 'up', '!', 1.0)
    S(s, t + 1.6, ['rabbit'], 'close')
    # run along the roof - slide down the lean-to roof on his tummy - drop into the mail cart
    R.face(t + 2.8, 1.0)
    R.run(t + 2.8, t + 3.6, (2.0, PO_D - 0.15))
    s.shot_rect(t + 2.8, -1.0, 6.4, PO_D, -0.2, ROOF + 1.6)
    R.mode(t + 3.6, t + 4.6, 'bellyslide', dir=1)
    R.slide(t + 3.6, t + 4.6, (3.7, PO_D - 0.35))
    R.rise(t + 3.6, t + 4.6, ROOF, 1.25)
    s.sfx(t + 3.6, 'slide_down', 0.9)
    F(R, t + 3.7, 'wow', 'wide', 'up')
    R.leap(t + 4.6, t + 5.2, (4.8, 8.5), height=0.6)
    R.rise(t + 4.6, t + 5.2, 1.25, 0.0)
    CT.at(t, 4.8, 8.5)
    CT.show(t, TA2)
    CT.ride(R, t + 5.2, t + 12.0)
    s.sfx(t + 5.2, 'thump', 0.8)
    s.sfx(t + 5.3, 'creak', 0.6)
    S(s, t + 5.0, ['rabbit'], 'full')
    # the cart rolls downhill while he catches the letters
    s.music(t + 5.4, 'chase')
    CT.roll(t + 5.4, t + 12.0, (9.0, 7.9), (16.0, 7.2))
    for k in range(6):
        s.sfx(t + 5.6 + k * 1.1, 'creak', 0.45)
    S(s, t + 5.6, ['rabbit'], 'medium', move=0.6)
    F(R, t + 5.8, 'wavy', 'wide', 'up', 'sweat', 1.2)
    # letter 1 -> right on his nose
    s.on_actor('letter', t + 6.4, t + 8.2, R, dh=0.95, dx=0.02, dD=-0.08, scale=1.4, var=2)
    s.sfx(t + 6.4, 'splat', 0.5)
    F(R, t + 6.4, 'o', 'closed', 'up')
    S(s, t + 6.4, ['rabbit'], 'close')
    R.gesture(t + 7.6, t + 8.2, 'reach', at=(0.0, 0.0, 1.0))
    R.hold(t + 8.2, t + 12.0, 'letter', 'L')
    F(R, t + 8.2, 'grin', 'open', 'up')
    # letter 2 -> catches it with the other hand
    R.gesture(t + 8.6, t + 9.4, 'reach', at=(10.4, 7.7, 1.7))
    R.hold(t + 9.2, t + 12.0, 'letter', 'R')
    s.sfx(t + 9.2, 'pop', 0.5)
    S(s, t + 8.6, ['rabbit'], 'medium')
    # letter 3 -> gets stuck in his ear
    s.on_actor('letter', t + 10.0, TA2 + 3.0, R, dh=1.62, dx=0.16, scale=1.3, var=4)
    s.sfx(t + 10.0, 'splat', 0.5)
    F(R, t + 10.0, 'flat', 'wide', 'sad', '?', 1.0)
    S(s, t + 10.0, ['rabbit'], 'close')
    # CRASH: the cart stops at the bush - Rabbit flies into it
    s.sfx(t + 12.0, 'brake', 0.8)
    s.sfx(t + 12.1, 'bonk', 0.9)
    s.shake(t + 12.0, 8, 0.4)
    R.leap(t + 12.0, t + 12.8, (17.4, 7.7), height=1.2)
    R.rise(t + 12.0, t + 12.01, 0.35, 0.35)
    R.rise(t + 12.8, t + 12.81, 0.35, 0.0)
    s.sfx(t + 12.8, 'rustle', 1.0)
    F(R, t + 12.0, 'wow', 'wide', 'up')
    s.shot_rect(t + 12.0, 12.6, 19.4, 7.6, -0.2, 2.6)


def part_flash(s, R, H):
    t = TFL
    dip(s, t)
    H.teleport(t, -7.0, 7.6)
    H.sp['berries'] = [(t, t + 2.4)]
    ball(H, t, t + 2.4)
    H.slide(t, t + 2.4, (7.0, 7.6))
    R.teleport(t, -9.4, 7.4)
    R.run(t, t + 2.4, (3.4, 7.4))
    F(R, t, 'grin', 'open', 'angry')
    R.face(t, 1.0)
    s.shot_rect(t, -6.4, 2.0, 7.6, -0.1, 2.2)
    s.shot_rect(t + 1.2, -2.6, 6.0, 7.6, -0.1, 2.2, move=1.0)
    s.sfx(t + 0.2, 'whoosh', 0.8)
    s.sfx(t + 0.6, 'boing', 0.6)
    s.sfx(t + 1.4, 'rustle', 0.8)


# ============================================================================= A2: the letter with no name
def part_a2(s, R, H):
    t = TA2
    dip(s, t)
    s.music(t, 'silly')
    # he pops out of the bush with leaves on his head
    R.teleport(t, 17.4, 7.7)
    R.hide(t, t + 0.8)
    R.hop(t + 0.8, t + 1.6, (16.2, 6.9), height=0.6)
    s.sfx(t + 0.8, 'rustle', 0.9)
    s.sfx(t + 1.6, 'boing', 0.5)
    s.on_actor('leaf', t + 0.8, t + 5.0, R, dh=1.72, dx=-0.1, scale=1.6)
    F(R, t + 1.6, 'wavy', 'dizzy', 'up', 'stars', 1.4)
    s.shot_rect(t, 13.0, 19.6, 7.4, -0.2, 2.6)
    S(s, t + 1.8, ['rabbit'], 'medium')
    R.mode(t + 3.2, t + 4.0, 'shake')
    s.sfx(t + 3.2, 'rustle', 0.6)
    F(R, t + 4.2, 'grin', 'happy', 'up')
    # count the letters on the grass: all here... and they go in the bag
    for k in range(6):
        s.prop('letter', t, t + 6.0 + k * 0.7, 14.8 + k * 0.4, 6.6 + (k % 2) * 0.3, 0.0, scale=1.4, var=2 + k)
    s.prop('letter', t, t + 11.0, 17.0, 6.6, 0.0, scale=1.4, var=1)
    R.walk(t + 4.6, t + 5.6, (15.6, 6.95))
    R.sit(t + 5.6, t + 16.0)
    for k in range(6):
        R.gesture(t + 6.0 + k * 0.7, t + 6.5 + k * 0.7, 'pocket', hand='R' if k % 2 else 'L')
        s.sfx(t + 6.2 + k * 0.7, 'ding', 0.35 + 0.05 * k)
    F(R, t + 6.0, 'grin', 'happy', 'up')
    s.shot_rect(t + 5.8, 13.6, 18.0, 6.8, -0.1, 1.8)
    # the last one: no name - only a red heart
    R.walk(t + 10.4, t + 11.0, (16.6, 6.8))
    R.hold(t + 11.0, TB, 'heart_letter', 'R')
    R.gesture(t + 11.2, t + 13.6, 'hold_up', hand='R')
    s.sfx(t + 11.2, 'sparkle', 0.7)
    F(R, t + 11.4, 'wow', 'wide', 'up', '?', 1.4)
    S(s, t + 11.2, ['rabbit'], 'close')
    R.face(t + 12.6, -0.6)
    R.face(t + 13.4, 0.6)
    F(R, t + 13.8, 'flat', 'open', 'sad')
    R.gesture(t + 13.8, t + 15.0, 'scratch', hand='L')
    s.sfx(t + 14.0, 'scratch', 0.5)
    R.gesture(t + 15.2, t + 16.2, 'shrug')
    S(s, t + 13.8, ['rabbit'], 'medium')
    # whose is it? Rabbit the mailman will find out!
    s.music(t + 16.4, 'heroic')
    F(R, t + 16.4, 'grin', 'wide', 'up', 'idea', 1.2)
    s.sfx(t + 16.4, 'ding', 0.9)
    R.jump(t + 16.8, 0.5, 0.5)
    R.gesture(t + 17.4, t + 18.6, 'thumbs_up', hand='L')
    S(s, t + 16.4, ['rabbit'], 'close')
    # ...something in the bushes is watching him
    H.teleport(t, 19.6, 8.6)
    H.rise(t, t + 0.01, -0.6, -0.6)
    H.face(t, -0.6)
    H.rise(t + 19.0, t + 19.6, -0.6, 0.42)
    s.sfx(t + 19.2, 'rustle', 0.5)
    F(H, t + 19.6, 'smile', 'wide', 'up', 'heart', 1.4)
    s.music(t + 19.0, 'sneaky')
    s.shot_rect(t + 19.2, 17.2, 21.6, 8.4, 0.0, 1.8)
    F(R, t + 21.4, 'o', 'wide', 'up')
    R.face(t + 21.4, 1.0)
    S(s, t + 21.2, ['rabbit'], 'close')
    H.rise(t + 21.4, t + 21.7, 0.42, -0.6)
    s.sfx(t + 21.6, 'rustle', 0.5)
    s.shot_rect(t + 22.4, 13.6, 21.0, 7.6, -0.2, 2.4)
    R.gesture(t + 23.2, t + 24.4, 'shrug')
    F(R, t + 23.2, 'flat', 'open', 'neutral')
    s.music(t + 24.6, 'happy')
    R.walk(t + 25.0, TB - 0.4, (8.0, 7.4))
    S(s, t + 25.0, ['rabbit'], 'full', move=1.0)
    H.rise(t + 28.0, t + 28.6, -0.6, 0.42)
    F(H, t + 28.4, 'smile', 'happy', 'up', 'heart', 1.6)
    s.shot_rect(t + 28.4, 15.6, 21.6, 8.4, 0.0, 2.0)
    s.sfx(t + 28.6, 'aww', 0.4)
    S(s, t + 31.0, ['rabbit'], 'full')


# ============================================================================= B: the beaver pond
def part_b(s, R, H, B):
    t = TB
    dip(s, t)
    s.music(t, 'funky')
    # Bucky is chewing a log at top speed
    B.teleport(t, -4.8, 11.5)
    B.face(t, 0.7)
    B.hold(t, t + 6.0, 'stick', 'R')
    B.gesture(t, t + 6.0, 'eat')
    F(B, t, 'chew', 'happy', 'up')
    for k in range(8):
        s.sfx(t + k * 0.5, 'crunch', 0.6)
        s.prop('wood_chips', t + k * 0.7, t + k * 0.7 + 0.6, -4.4, 11.3, 1.0 + 0.2 * (k % 2), scale=1.4, var=k)
    S(s, t, ['beaver'], 'medium')
    R.teleport(t, -9.6, 10.6)
    R.walk(t + 1.4, t + 4.6, (-2.6, 11.3))
    S(s, t + 2.6, ['rabbit', 'beaver'], 'full', move=0.8)
    R.gesture(t + 4.6, t + 5.8, 'wave', hand='L')
    F(R, t + 4.6, 'grin', 'happy', 'up')
    R.face(t + 4.6, -0.6)
    B.gesture(t + 6.0, t + 7.2, 'wave', hand='L')
    F(B, t + 6.0, 'grin', 'open', 'up')
    s.sfx(t + 6.2, 'squeak', 0.4)
    S(s, t + 6.0, ['beaver'], 'close')
    # Rabbit shows the letter... Bucky sniffs it: WOOD! (paper is made of wood) - CHOMP
    R.hold(t, t + 11.4, 'heart_letter', 'R')
    R.gesture(t + 7.6, t + 9.4, 'offer', hand='R')
    S(s, t + 7.6, ['rabbit', 'beaver'], 'medium')
    B.walk(t + 7.8, t + 8.8, (-3.5, 11.45))
    B.look_at(t + 8.8, t + 10.6, 'rabbit')
    F(B, t + 9.2, 'grin', 'heart', 'up', 'heart', 1.2)
    s.sfx(t + 9.4, 'slurp', 0.5)
    S(s, t + 9.2, ['beaver'], 'close')
    B.hold(t + 11.4, t + 13.2, 'heart_letter', 'R')
    B.gesture(t + 11.4, t + 13.0, 'eat')
    s.sfx(t + 11.6, 'crunch', 0.9)
    s.sfx(t + 12.2, 'crunch', 0.9)
    F(R, t + 11.6, 'wow', 'wide', 'up', '!', 1.0)
    S(s, t + 11.4, ['rabbit', 'beaver'], 'medium')
    # tug of war!
    s.music(t + 13.2, 'chase')
    R.hold(t + 13.2, t + 17.8, 'heart_letter', 'L')
    R.mode(t + 13.2, t + 17.8, 'pull', side=1)
    B.mode(t + 13.2, t + 17.8, 'pull', side=-1)
    F(R, t + 13.2, 'flat', 'closed', 'angry', 'sweat', 3.0)
    F(B, t + 13.2, 'flat', 'closed', 'angry')
    for k in range(4):
        s.sfx(t + 13.4 + k * 1.0, 'creak', 0.6)
    s.shot_rect(t + 13.2, -6.0, -1.0, 11.4, -0.1, 2.2)
    S(s, t + 15.0, ['rabbit'], 'close')
    S(s, t + 16.2, ['beaver'], 'close')
    # Rabbit wins - flies back on his bottom; Bucky's foot kicked a stick out of the dam...
    R.slide(t + 17.8, t + 18.4, (-2.0, 11.6))
    R.fall(t + 18.4, 1.6)
    R.hold(t + 17.8, TC, 'heart_letter', 'R')
    s.sfx(t + 17.8, 'pop', 0.8)
    s.sfx(t + 18.4, 'thump', 0.7)
    B.fall(t + 17.9, 1.6)
    s.shot_rect(t + 17.8, -6.0, 0.0, 11.4, -0.1, 2.4)
    s.drop('stick', t + 19.2, t + 20.0, (-3.1, 11.9, 0.9), (-3.4, 11.4, 0.0), arc=0.3, scale=1.4, stay=8.0)
    s.sfx(t + 19.6, 'creak', 0.8)
    s.sfx(t + 20.6, 'rumble', 0.4)
    F(R, t + 20.4, 'o', 'wide', 'up', '?', 1.0)
    R.walk(t + 20.0, t + 21.2, (-2.5, 11.4))
    R.look_at(t + 20.4, t + 21.6, (-3.1, 12.0, 0.9))
    # ...SPLOOSH: a jet of water right in his tummy and face
    s.sfx(t + 21.6, 'squirt', 1.0)
    s.sfx(t + 21.7, 'splash', 0.8)
    s.on_actor('splash', t + 21.8, t + 26.4, R, dh=0.6, dD=-0.08, scale=1.3)
    F(R, t + 21.8, 'wow', 'closed', 'up')
    R.mode(t + 21.8, t + 26.4, 'tremble')
    s.shot_rect(t + 21.6, -5.0, -0.8, 11.6, -0.1, 2.0)
    S(s, t + 23.0, ['rabbit'], 'close')
    # Bucky panics and plugs the hole with his tail
    F(B, t + 22.8, 'wow', 'wide', 'up', 'sweat', 1.6)
    B.walk(t + 23.6, t + 24.6, (-3.15, 11.75))
    B.face(t + 24.6, 0.0)
    B.squash(t + 26.4, 0.9, 0.2)
    s.sfx(t + 26.4, 'pop', 0.9)
    s.shot_rect(t + 24.4, -5.0, -0.8, 11.6, -0.1, 2.0)
    B.gesture(t + 26.8, t + 28.2, 'thumbs_up')
    F(B, t + 26.8, 'grin', 'happy', 'up')
    s.music(t + 27.0, 'silly')
    # Rabbit shakes off like a dog - and laughs
    dogshake(s, R, t + 28.4)
    F(R, t + 28.4, 'grin', 'closed', 'up')
    S(s, t + 28.4, ['rabbit'], 'medium')
    R.laugh(t + 29.6, t + 31.0)
    B.laugh(t + 29.6, t + 31.0)
    s.sfx(t + 29.8, 'laugh', 0.7)
    S(s, t + 29.6, ['rabbit', 'beaver'], 'full')
    # not Bucky's letter (the chewed corner!) - he points to the tree village and joins
    R.gesture(t + 31.6, t + 33.0, 'hold_up', hand='R')
    F(R, t + 31.6, 'smile', 'open', 'up', '?', 1.2)
    B.shake_head(t + 33.0, t + 34.2)
    F(B, t + 33.0, 'flat', 'open', 'neutral')
    S(s, t + 31.6, ['rabbit', 'beaver'], 'medium')
    B.gesture(t + 34.4, t + 36.4, 'point', at='right')
    F(B, t + 34.4, 'grin', 'open', 'up', 'idea', 1.2)
    s.sfx(t + 34.4, 'ding', 0.7)
    S(s, t + 34.4, ['beaver'], 'close')
    B.gesture(t + 36.8, t + 38.0, 'thumbs_up')
    R.gesture(t + 36.8, t + 38.0, 'thumbs_up', hand='L')
    s.sfx(t + 37.0, 'tada', 0.6)
    # along the front bank of the pond
    s.music(t + 38.4, 'happy')
    R.walk(t + 38.4, t + 41.6, (-5.2, 8.6), (-2.0, 7.6))
    B.walk(t + 38.6, t + 42.2, (-5.8, 9.0), (-3.4, 7.8))
    S(s, t + 38.4, ['rabbit', 'beaver'], 'full', move=1.0)
    # a fish jumps out of the pond - SPLASH - Rabbit is wet AGAIN
    s.drop('fish', t + 42.4, t + 43.4, (0.6, 9.6, 0.0), (-1.6, 8.6, 0.0), arc=1.8, scale=1.6)
    s.prop('splash', t + 42.4, t + 43.0, 0.6, 9.6, 0.1, scale=2.0)
    s.prop('splash', t + 43.4, t + 44.0, -1.6, 8.6, 0.1, scale=2.0)
    s.sfx(t + 42.4, 'splash', 0.9)
    s.sfx(t + 43.4, 'splash', 0.8)
    s.on_actor('splash', t + 43.0, t + 43.8, R, dh=1.0, scale=1.4)
    F(R, t + 43.0, 'wow', 'closed', 'up')
    s.shot_rect(t + 42.2, -4.4, 2.2, 8.4, -0.1, 2.6)
    F(R, t + 44.4, 'flat', 'open', 'angry', 'anger', 1.0)
    S(s, t + 44.4, ['rabbit'], 'close')
    B.laugh(t + 45.0, t + 46.6)
    s.sfx(t + 45.2, 'laugh', 0.6)
    S(s, t + 45.4, ['beaver'], 'medium')
    # Pip peeks out of the reeds behind them
    H.teleport(t, 8.6, 8.75)
    H.hide(t, t + 47.0)
    H.face(t, -0.6)
    H.tiptoe(t + 47.0, t + 47.8, (5.4, 8.75))
    F(H, t + 47.8, 'smile', 'open', 'up', 'heart', 1.0)
    s.shot_rect(t + 47.4, 2.8, 7.6, 8.6, -0.1, 1.8)
    s.sfx(t + 47.6, 'rustle', 0.5)
    F(B, t + 49.4, 'o', 'wide', 'up', '?', 1.0)
    B.face(t + 49.4, 1.0)
    S(s, t + 49.4, ['beaver'], 'close')
    curl(s, H, t + 49.8, 2.0)
    H.slide(t + 50.0, t + 51.6, (12.0, 9.4))
    H.hide(t + 51.6, TC)
    s.shot_rect(t + 50.8, -4.4, 7.6, 8.6, -0.1, 2.6)
    B.gesture(t + 51.0, t + 52.2, 'shrug')
    R.walk(t + 52.4, TC - 0.4, (9.0, 7.2))
    B.walk(t + 52.8, TC - 0.4, (7.6, 7.5))
    S(s, t + 52.4, ['rabbit', 'beaver'], 'full', move=1.2)


# ============================================================================= C: the hollow-tree village
def part_c(s, R, H, B, Q, O):
    t = TC
    dip(s, t)
    s.music(t, 'silly')
    R.teleport(t, -10.0, 8.6)
    B.teleport(t, -11.4, 8.9)
    R.walk(t + 0.2, t + 3.0, (-4.6, 8.6))
    B.walk(t + 0.3, t + 3.2, (-6.2, 8.9))
    S(s, t, ['rabbit', 'beaver'], 'full', move=1.2)
    # acorns rain down: bonk on Rabbit, ting on Bucky's hard hat
    s.drop('acorn', t + 3.2, t + 3.8, (-4.8, 8.6, 5.0), (-4.6, 8.6, 1.45), scale=2.0)
    s.sfx(t + 3.8, 'bonk', 0.9)
    F(R, t + 3.8, 'wavy', 'dizzy', 'up', 'stars', 1.0)
    s.drop('acorn', t + 4.4, t + 5.0, (-6.2, 8.9, 5.0), (-6.2, 8.9, 1.55), scale=2.0)
    s.sfx(t + 5.0, 'bell_soft', 0.8)
    S(s, t + 3.4, ['rabbit'], 'close')
    S(s, t + 4.6, ['beaver'], 'close')
    F(B, t + 5.0, 'smirk', 'open', 'up')
    B.gesture(t + 5.2, t + 6.2, 'pat')
    # Nutty peeks out of a tree hole, cheeks full of nuts
    Q.teleport(t, -5.25, 10.22)
    Q.rise(t, t + 0.01, 2.06, 2.06)
    Q.hide(0.0, t + 5.6)
    Q.sp['cheeks'] = [(t, t + 12.0)]
    F(Q, t + 5.6, 'smirk', 'happy', 'sly')
    s.sfx(t + 5.8, 'giggle', 0.7)
    s.shot_rect(t + 5.8, -7.8, -2.8, 10.2, 1.0, 3.6)
    R.look_at(t + 6.0, t + 8.0, 'squirrel')
    B.look_at(t + 6.0, t + 8.0, 'squirrel')
    # she leaps down and zips around them
    Q.leap(t + 7.6, t + 8.4, (-3.2, 8.4), height=0.8)
    Q.rise(t + 7.6, t + 8.4, 2.06, 0.0)
    s.sfx(t + 7.6, 'whoosh', 0.6)
    Q.run(t + 8.4, t + 10.0, (-2.4, 7.6), (-5.4, 7.4), (-7.0, 8.2), (-5.6, 9.2), (-3.6, 8.2))
    s.sfx(t + 8.4, 'zip', 0.8)
    s.shot_rect(t + 8.4, -8.8, -1.0, 8.4, -0.1, 2.4)
    R.spin(t + 8.6, t + 9.8, 1)
    F(Q, t + 10.2, 'grin', 'happy', 'up')
    Q.gesture(t + 10.2, t + 11.2, 'offer', hand='L')
    Q.hold(t + 10.2, t + 11.4, 'acorn', 'L')
    S(s, t + 10.2, ['squirrel'], 'close')
    # Rabbit shows the letter - Nutty grabs it, zips up a tree, hides it in a hole... and forgets which one!
    R.gesture(t + 11.8, t + 13.0, 'offer', hand='R')
    F(R, t + 11.8, 'smile', 'open', 'up', '?', 1.0)
    S(s, t + 11.8, ['rabbit', 'squirrel'], 'medium')
    R.hold(t, t + 13.0, 'heart_letter', 'R')
    Q.hold(t + 13.0, t + 17.6, 'heart_letter', 'R')
    F(Q, t + 13.0, 'wow', 'heart', 'up', 'sparkle', 1.0)
    s.sfx(t + 13.0, 'sparkle', 0.6)
    Q.run(t + 13.4, t + 14.6, (-1.2, 11.35))
    s.sfx(t + 13.4, 'zip', 0.8)
    Q.climb(t + 14.6, t + 16.4, 0.0, 2.9)
    s.sfx(t + 14.8, 'scratch', 0.7)
    s.shot_rect(t + 14.0, -4.8, 2.2, 11.6, -0.1, 4.6)
    Q.gesture(t + 16.6, t + 17.6, 'pocket', hand='R')
    s.sfx(t + 17.4, 'pop', 0.6)
    Q.rise(t + 17.8, t + 18.8, 2.9, 0.0)
    Q.mode(t + 17.8, t + 18.8, 'float')
    Q.walk(t + 18.8, t + 19.6, (-2.0, 9.0))
    F(Q, t + 19.8, 'flat', 'open', 'sad', '?', 1.6)
    Q.face(t + 20.0, -0.8)
    Q.face(t + 20.6, 0.8)
    Q.face(t + 21.2, 0.0)
    Q.gesture(t + 21.4, t + 22.6, 'shrug')
    S(s, t + 19.8, ['squirrel'], 'close')
    s.sfx(t + 21.4, 'fail', 0.6)
    R.gesture(t + 22.4, t + 23.6, 'facepalm')
    B.gesture(t + 22.4, t + 23.6, 'facepalm')
    S(s, t + 22.4, ['rabbit', 'beaver'], 'medium')

    # ---- search 1: the big tree, top hole... an ANGRY OWL
    s.music(t + 23.8, 'sneaky')
    R.walk(t + 23.8, t + 24.4, (-5.6, 9.95))
    R.climb(t + 24.4, t + 25.8, 0.0, 2.2)
    s.sfx(t + 24.6, 'scratch', 0.6)
    s.shot_rect(t + 24.0, -8.6, -2.6, 10.4, 0.0, 4.6)
    R.gesture(t + 25.8, t + 26.6, 'reach', at=(-5.9, 10.4, 3.4))
    O.teleport(t, -5.9, 10.25)
    O.rise(t, t + 0.01, 3.1, 3.1)
    O.hide(0.0, t + 26.4)
    O.hide(t + 31.0, 1e9)
    F(O, t + 26.4, 'frown', 'angry', 'angry', 'anger', 1.6)
    O.gesture(t + 26.4, t + 28.4, 'flap')
    s.sfx(t + 26.4, 'squawk', 1.0)
    s.sfx(t + 26.9, 'squawk', 0.8)
    s.shot_rect(t + 26.4, -7.4, -4.2, 10.3, 1.8, 4.3)
    F(R, t + 26.6, 'wow', 'wide', 'up', '!', 0.8)
    R.face(t + 27.2, 0.0)
    R.rise(t + 27.6, t + 28.2, 2.2, 0.0)
    R.fall(t + 28.2, 1.6)
    s.sfx(t + 28.2, 'thump', 0.8)
    S(s, t + 27.6, ['rabbit'], 'full')
    O.mode(t + 29.0, t + 31.0, 'sleep')
    # ---- search 2: Bucky's low hole... an acorn shower on his hard hat
    B.walk(t + 29.6, t + 31.0, (-0.85, 11.15))
    B.face(t + 31.0, 0.0, back=True)
    B.gesture(t + 31.4, t + 33.0, 'reach', at=(-0.85, 11.8, 1.4))
    S(s, t + 30.0, ['beaver'], 'full')
    for k in range(5):
        s.drop('acorn', t + 33.0 + k * 0.25, t + 33.5 + k * 0.25, (-1.2 + k * 0.2, 11.6, 5.0), (-0.9 + k * 0.05, 11.15, 1.6), scale=2.0)
        s.sfx(t + 33.5 + k * 0.25, 'bell_soft', 0.6)
    B.face(t + 33.2, 0.0)
    F(B, t + 33.2, 'flat', 'closed', 'up')
    S(s, t + 33.2, ['beaver'], 'close')
    F(B, t + 35.0, 'grin', 'open', 'sly')
    B.gesture(t + 35.0, t + 36.4, 'thumbs_up')
    B.gesture(t + 36.4, t + 37.2, 'pat')
    s.sfx(t + 36.6, 'bell_soft', 0.7)
    # ---- search 3: BEES! chase around the trees
    Q.gesture(t + 37.4, t + 38.6, 'point', at=(3.4, 10.6, 1.4))
    R.walk(t + 37.6, t + 39.4, (3.1, 10.15))
    R.face(t + 39.4, 0.0, back=True)
    R.gesture(t + 39.6, t + 40.4, 'reach', at=(3.05, 10.6, 1.4))
    s.shot_rect(t + 37.6, 0.6, 6.2, 10.4, -0.1, 3.0)
    s.sfx(t + 40.4, 'buzz', 1.0)
    s.music(t + 40.4, 'chase')
    F(R, t + 40.6, 'wow', 'wide', 'up', '!', 0.8)
    R.face(t + 40.6, 0.0)
    path = [(3.1, 10.15), (5.6, 9.2), (4.4, 7.2), (0.6, 6.9), (-1.6, 8.6), (-3.8, 8.4)]
    R.run(t + 41.0, t + 45.6, *path[1:])
    for k in range(len(path) - 1):
        a, b = path[k], path[k + 1]
        s.drop('bees', t + 41.4 + k * 0.92, t + 42.3 + k * 0.92, (a[0], a[1], 1.2), (b[0], b[1], 1.2), scale=1.6, var=k)
        s.sfx(t + 41.4 + k * 0.92, 'buzz', 0.7)
    S(s, t + 41.0, ['rabbit'], 'full', move=0.6)
    S(s, t + 43.4, ['rabbit'], 'medium', move=0.6)
    # he hides behind Bucky - the bees bonk on the hard hat and fly away
    B.walk(t + 41.0, t + 43.6, (-3.0, 8.0))
    B.face(t + 43.6, 0.6)
    R.face(t + 45.6, 0.6)
    R.mode(t + 45.6, t + 47.6, 'tremble')
    s.drop('bees', t + 45.6, t + 46.2, (-1.6, 8.6, 1.2), (-3.0, 7.9, 1.4), scale=1.6, var=8)
    s.sfx(t + 46.2, 'bell_soft', 0.8)
    B.gesture(t + 46.0, t + 47.0, 'stop')
    s.drop('bees', t + 46.3, t + 47.6, (-3.0, 7.9, 1.4), (4.0, 10.6, 3.0), arc=1.0, scale=1.6, var=9)
    F(B, t + 46.4, 'smirk', 'open', 'sly')
    S(s, t + 45.6, ['beaver', 'rabbit'], 'medium')
    s.music(t + 48.0, 'silly')
    # ---- search 4: Nutty remembers: the far tree! She finds the letter
    F(Q, t + 48.4, 'grin', 'wide', 'up', 'idea', 1.0)
    s.sfx(t + 48.4, 'ding', 0.8)
    S(s, t + 48.4, ['squirrel'], 'close')
    Q.run(t + 49.0, t + 50.6, (8.15, 11.75))
    Q.climb(t + 50.6, t + 52.0, 0.0, 2.1)
    s.sfx(t + 50.8, 'scratch', 0.6)
    s.shot_rect(t + 49.4, 5.2, 11.0, 12.2, -0.1, 4.4)
    Q.gesture(t + 52.0, t + 52.8, 'reach', at=(8.15, 12.2, 2.4))
    Q.hold(t + 53.0, t + 57.0, 'heart_letter', 'R')
    Q.gesture(t + 53.0, t + 54.0, 'hold_up', hand='R')
    F(Q, t + 53.0, 'laugh', 'happy', 'up', 'sparkle', 1.0)
    s.sfx(t + 53.0, 'tada', 0.7)
    Q.rise(t + 54.2, t + 55.0, 2.1, 0.0)
    Q.mode(t + 54.2, t + 55.0, 'float')
    Q.run(t + 55.0, t + 56.4, (5.6, 9.2), (-1.8, 8.4))
    R.walk(t + 54.0, t + 55.6, (-2.8, 8.2))
    R.face(t + 55.6, 0.6)
    Q.gesture(t + 56.4, t + 57.0, 'offer', hand='R')
    R.hold(t + 57.0, TD, 'heart_letter', 'R')
    F(R, t + 57.0, 'grin', 'happy', 'up', 'heart', 1.2)
    S(s, t + 56.0, ['rabbit', 'squirrel'], 'medium')
    # not hers either - but she wants to come along
    R.gesture(t + 57.8, t + 59.0, 'hold_up', hand='R')
    Q.shake_head(t + 59.0, t + 60.2)
    F(Q, t + 59.0, 'flat', 'open', 'neutral')
    S(s, t + 58.4, ['squirrel'], 'close')
    Q.jump(t + 60.6, 0.6, 0.5)
    F(Q, t + 60.6, 'grin', 'happy', 'up')
    s.sfx(t + 60.6, 'boing', 0.6)
    Q.gesture(t + 61.0, t + 62.0, 'cheer')
    # Pip peeks out from behind a tree trunk... Nutty sees him!
    H.teleport(t, 5.4, 11.3)
    H.face(t, -0.7)
    H.hide(t, t + 62.6)
    H.slide(t + 62.6, t + 63.2, (4.7, 11.3))
    F(H, t + 62.8, 'smile', 'open', 'up', 'heart', 1.0)
    s.shot_rect(t + 62.6, 2.2, 6.8, 11.2, -0.1, 2.2)
    F(Q, t + 64.0, 'wow', 'wide', 'up', '!', 1.0)
    Q.gesture(t + 64.2, t + 65.6, 'point', at=(4.7, 11.3, 0.6))
    s.sfx(t + 64.2, 'squeak', 0.7)
    S(s, t + 64.0, ['squirrel'], 'close')
    H.slide(t + 64.4, t + 64.9, (5.4, 11.3))
    H.hide(t + 64.9, TD)
    R.look_at(t + 64.6, t + 66.6, (3.4, 11.0, 0.6))
    B.look_at(t + 64.6, t + 66.6, (3.4, 11.0, 0.6))
    s.shot_rect(t + 65.6, -4.2, 6.0, 9.4, -0.1, 2.6)
    F(R, t + 65.6, 'o', 'wide', 'up', '?', 1.0)
    s.music(t + 66.8, 'sneaky')
    R.tiptoe(t + 67.0, TD - 0.4, (6.0, 9.6))
    B.tiptoe(t + 67.2, TD - 0.4, (4.6, 9.4))
    Q.tiptoe(t + 67.2, TD - 0.4, (5.2, 9.0))
    S(s, t + 67.0, ['rabbit', 'squirrel'], 'medium', move=1.0)


# ============================================================================= D: the giant mushroom forest
def part_d(s, R, H, B, Q):
    t = TD
    dip(s, t)
    s.music(t, 'sneaky')
    R.teleport(t, -7.6, 8.2)
    B.teleport(t, -9.4, 8.6)
    Q.teleport(t, -8.6, 7.6)
    for a in (R, B, Q):
        a.face(t, 1.0)
    R.tiptoe(t + 0.2, t + 3.6, (-1.6, 7.8))
    B.tiptoe(t + 0.3, t + 3.8, (-4.6, 8.8))
    Q.tiptoe(t + 0.3, t + 3.8, (-4.0, 7.6))
    s.shot_rect(t, -9.6, 6.0, 10.0, -0.2, 4.6, move=3.2)
    F(R, t + 1.0, 'flat', 'wide', 'sly')
    # up onto the giant toadstool - boing, boing, BOING
    R.leap(t + 4.2, t + 5.0, (-2.8, 8.42), height=2.6)
    R.rise(t + 4.2, t + 5.0, 0.0, 2.28)
    s.sfx(t + 4.2, 'whoosh_up', 0.7)
    S(s, t + 4.2, ['rabbit'], 'full')
    for k, a in enumerate((6.4, 7.6, 8.8)):
        R.jump(t + a - 0.4, 0.8 + 0.5 * k, 0.6)
        s.sfx(t + a - 0.4, 'boing', 0.8 + 0.1 * k)
    F(R, t + 6.0, 'laugh', 'happy', 'up')
    s.shot_rect(t + 5.6, -6.0, 0.4, 8.6, 0.0, 6.4)
    # from the top he spots two little eyes in the berry bush
    H.teleport(t, 2.0, 7.85)
    H.rise(t, t + 0.01, -0.6, -0.6)
    H.face(t, -0.5)
    H.rise(t + 13.6, t + 14.2, -0.6, -0.15)
    F(H, t + 13.8, 'smile', 'wide', 'up')
    F(R, t + 11.0, 'o', 'open', 'up')
    R.face(t + 11.0, 1.0)
    R.gesture(t + 11.2, t + 13.0, 'point', at=(2.0, 7.4, 0.8))
    S(s, t + 11.0, ['rabbit'], 'close')
    s.shot_rect(t + 13.2, 0.0, 4.0, 7.6, -0.1, 1.8)
    s.sfx(t + 14.0, 'rustle', 0.7)
    F(R, t + 15.2, 'grin', 'wide', 'sly', '!', 1.0)
    S(s, t + 15.2, ['rabbit'], 'close')
    # shhh... they surround the bush
    R.leap(t + 16.4, t + 17.2, (-1.4, 7.9), height=0.6)
    R.rise(t + 16.4, t + 17.2, 2.28, 0.0)
    s.sfx(t + 17.2, 'thump', 0.5)
    R.gesture(t + 17.6, t + 19.0, 'cover_mouth')
    s.sfx(t + 17.8, 'hiss', 0.4)
    S(s, t + 17.6, ['rabbit', 'beaver', 'squirrel'], 'full')
    R.tiptoe(t + 19.4, t + 22.4, (-0.2, 7.6))
    B.tiptoe(t + 19.6, t + 23.0, (-2.8, 9.4), (3.6, 7.7))
    Q.tiptoe(t + 19.4, t + 22.8, (2.0, 6.5))
    s.shot_rect(t + 19.4, -2.0, 6.0, 7.4, -0.1, 2.6)
    for a in (R, B, Q):
        a.nod(t + 23.4, t + 24.8)
    s.sfx(t + 23.4, 'tick', 0.7)
    s.sfx(t + 23.9, 'tick', 0.7)
    s.sfx(t + 24.4, 'tick', 0.9)
    S(s, t + 23.4, ['rabbit'], 'close')
    # JUMP! - Pip pops up, curls into a ball, rolls out between them - triple BONK
    s.music(t + 25.0, 'chase')
    H.rise(t + 25.6, t + 26.2, -0.15, 0.0)
    H.slide(t + 25.6, t + 26.2, (3.1, 7.85), (3.0, 7.0))
    F(H, t + 26.0, 'wow', 'wide', 'up', '!', 0.8)
    s.sfx(t + 26.0, 'squeak', 0.9)
    s.shot_rect(t + 25.4, -1.0, 5.0, 7.2, -0.1, 2.4)
    curl(s, H, t + 26.8, 4.4)
    H.slide(t + 27.0, t + 31.0, (2.0, 6.2), (12.0, 6.6))
    for a, to in ((R, (1.3, 7.1)), (B, (2.7, 7.2)), (Q, (2.0, 6.75))):
        a.leap(t + 26.8, t + 27.6, to, height=0.7)
        a.fall(t + 27.6, 2.0)
        F(a, t + 27.6, 'wavy', 'dizzy', 'up')
    s.sfx(t + 27.6, 'bonk', 1.0)
    s.sfx(t + 27.7, 'bonk', 0.9)
    s.sfx(t + 27.8, 'bell_soft', 0.8)
    s.shake(t + 27.6, 7, 0.3)
    S(s, t + 27.6, ['rabbit', 'beaver', 'squirrel'], 'medium')
    # get up - after him!
    F(R, t + 30.0, 'grin', 'open', 'angry', 'idea', 1.0)
    R.gesture(t + 30.2, t + 31.2, 'point', at='right')
    S(s, t + 30.0, ['rabbit'], 'close')
    R.run(t + 31.4, t + 34.0, (2.0, 6.4), (8.4, 7.0))
    B.run(t + 31.6, t + 34.4, (6.6, 7.4))
    Q.run(t + 31.4, t + 34.0, (7.6, 6.6))
    S(s, t + 31.4, ['rabbit'], 'full', move=0.8)
    # the ball rolls back at them - they jump over it like a skipping rope
    H.slide(t + 33.6, t + 36.0, (2.6, 6.6))
    s.sfx(t + 34.0, 'whoosh', 0.7)
    for a in (R, B, Q):
        a.jump(t + 34.6 if a is R else (t + 35.0 if a is Q else t + 35.4), 0.8, 0.5)
    s.sfx(t + 34.6, 'boing', 0.7)
    s.sfx(t + 35.0, 'boing', 0.7)
    s.sfx(t + 35.4, 'boing', 0.7)
    s.shot_rect(t + 34.2, 0.4, 10.6, 7.2, -0.1, 2.8)
    F(R, t + 36.2, 'wow', 'wide', 'up')
    ball(H, t + 31.2, t + 52.0)
    # it hits the orange toadstool, bounces up over the cap and away
    H.slide(t + 36.0, t + 37.4, (3.6, 11.0))
    H.leap(t + 37.4, t + 38.6, (5.6, 11.0), height=2.6)
    s.sfx(t + 37.4, 'boing', 1.0)
    s.shot_rect(t + 36.6, 0.6, 8.2, 11.4, -0.1, 5.4)
    F(B, t + 38.6, 'wow', 'wide', 'up', '!', 0.8)
    # Bucky tries to catch it in his hard hat... it bounces off his hat - ting! - he spins
    H.slide(t + 38.6, t + 41.0, (6.8, 8.2), (4.2, 7.6))
    B.walk(t + 38.8, t + 40.0, (4.6, 7.5))
    B.face(t + 40.0, 0.6)
    B.gesture(t + 40.0, t + 41.2, 'arms_up')
    H.leap(t + 41.0, t + 42.2, (-2.0, 7.4), height=1.6)
    s.sfx(t + 41.0, 'bell_soft', 1.0)
    B.spin(t + 41.2, t + 42.6, 2)
    B.fall(t + 42.6, 1.6)
    s.sfx(t + 42.6, 'thump', 0.7)
    S(s, t + 40.0, ['beaver'], 'full')
    Q.laugh(t + 42.6, t + 44.2)
    s.sfx(t + 42.8, 'giggle', 0.8)
    S(s, t + 42.8, ['squirrel', 'beaver'], 'medium')
    H.slide(t + 42.2, t + 46.0, (-12.0, 7.6))
    # off they go
    R.run(t + 45.0, TE - 0.4, (2.0, 6.3), (-10.0, 7.8))
    Q.run(t + 45.4, TE - 0.4, (-8.6, 7.2))
    B.run(t + 45.8, TE - 0.4, (2.0, 6.4), (-2.8, 7.6), (-7.6, 8.0))
    F(R, t + 45.0, 'grin', 'open', 'angry')
    S(s, t + 45.0, ['rabbit', 'squirrel'], 'full', move=1.2)


# ============================================================================= E: the berry valley
def part_e(s, R, H, B, Q):
    t = TE
    dip(s, t)
    s.music(t, 'chase')
    H.teleport(t, -12.0, 7.8)
    ball(H, t, t + 11.0)
    H.sp['berries'] = [(t + 3.0, TF + 9.4)]
    wpath = [(-7.0, 7.9), (-5.1, 8.2), (-1.3, 7.9), (2.2, 8.1), (5.6, 8.2), (9.0, 8.0), (12.0, 8.3)]
    H.slide(t + 0.2, t + 10.0, *wpath)
    loc = s.loc_at(t + 1.0)
    bushes = [e for e in loc.elements if e['kind'] == 'berry_bush']
    for k, e in enumerate(bushes[:5]):
        e['shake'] = [(t + 1.2 + k * 1.7, t + 2.4 + k * 1.7)]
        s.sfx(t + 1.4 + k * 1.7, 'rustle', 0.7)
    S(s, t, ['hedgehog'], 'medium', move=0.0)
    S(s, t + 2.4, ['hedgehog'], 'full', move=0.4)
    S(s, t + 5.2, ['hedgehog'], 'medium', move=0.4)
    for a, d in ((R, 0.0), (Q, 0.4), (B, 0.8)):
        a.teleport(t, -13.0 - d * 2, 7.6 + d * 0.3)
        a.run(t + 3.0 + d, t + 11.6 + d, *[(x - 1.0, 7.0 + d * 0.3) for (x, D) in wpath[1:-1]])
    S(s, t + 7.4, ['rabbit', 'squirrel'], 'full')
    # BONK into the stump - he uncurls, covered in berries like a fruit salad
    s.sfx(t + 10.0, 'bonk', 1.0)
    H.squash(t + 10.0, 0.8, 0.25)
    F(H, t + 11.0, 'wavy', 'dizzy', 'up', 'stars', 1.4)
    S(s, t + 10.4, ['hedgehog'], 'close')
    s.sfx(t + 11.2, 'ooh', 0.6)
    F(H, t + 12.8, 'wow', 'wide', 'up', '!', 0.8)
    H.face(t + 12.8, -0.8)
    S(s, t + 12.6, ['hedgehog', 'squirrel'], 'medium')
    # Nutty picks a berry off his back and eats it - yum!
    Q.walk(t + 12.6, t + 13.2, (11.0, 8.6))
    Q.gesture(t + 13.2, t + 14.0, 'reach', at='hedgehog')
    Q.hold(t + 14.0, t + 16.0, 'berry', 'R')
    Q.gesture(t + 14.2, t + 16.0, 'eat')
    s.sfx(t + 14.4, 'crunch', 0.6)
    F(Q, t + 15.0, 'grin', 'happy', 'up', 'heart', 1.0)
    F(H, t + 14.0, 'o', 'wide', 'up')
    S(s, t + 14.0, ['squirrel', 'hedgehog'], 'close')
    curl(s, H, t + 16.4, 18.0)
    H.slide(t + 16.6, t + 19.6, (6.0, 8.0))
    s.sfx(t + 16.8, 'whoosh', 0.7)
    # Rabbit trips - the letter flies - the ball rolls over it: the letter is stuck on Pip's spikes!
    R.walk(t + 12.6, t + 13.6, (8.6, 8.2))
    R.run(t + 17.0, t + 18.2, (7.2, 8.1))
    R.fall(t + 18.2, 1.8)
    s.sfx(t + 18.2, 'thump', 0.8)
    R.hold(t, t + 18.2, 'heart_letter', 'R')
    s.drop('letter', t + 18.2, t + 19.0, (7.4, 8.1, 0.6), (6.2, 8.0, 0.0), arc=0.6, scale=1.4, var=1)
    F(R, t + 18.2, 'wow', 'wide', 'up')
    s.shot_rect(t + 17.0, 3.8, 9.6, 8.2, -0.1, 2.0)
    H.slide(t + 19.6, t + 21.0, (6.2, 8.0), (4.0, 8.2))
    H.sp['letter_stuck'] = [(t + 20.0, TH + 8.0)]
    s.sfx(t + 20.0, 'pop', 0.7)
    F(R, t + 20.4, 'wow', 'wide', 'sad', '!', 1.2)
    S(s, t + 20.4, ['rabbit'], 'close')
    # away he rolls with the letter - over the hill
    H.slide(t + 21.0, t + 26.0, (-2.0, 12.0), (-9.0, 16.0))
    S(s, t + 21.4, ['rabbit'], 'medium', move=0.8)
    R.run(t + 22.0, t + 26.0, (-1.4, 7.4))
    Q.run(t + 22.2, t + 26.2, (0.2, 7.0))
    B.run(t + 22.6, t + 26.6, (1.6, 7.4))
    s.music(t + 27.0, 'sad')
    H.hide(t + 26.0, TF)
    # the friends flop down, panting (calm moment: mid-video subscribe)
    for a in (R, B, Q):
        a.sit(t + 27.2, t + 38.0)
        F(a, t + 27.2, 'tongue', 'closed', 'sad', 'sweat', 3.0)
    s.sfx(t + 27.4, 'aww', 0.5)
    S(s, t + 27.2, ['rabbit', 'beaver', 'squirrel'], 'medium')
    S(s, t + 31.0, ['rabbit'], 'close')
    S(s, t + 34.0, ['beaver', 'squirrel'], 'medium')
    F(R, t + 34.6, 'frown', 'open', 'sad')
    # ...a trail of berries on the ground: he's leaving tracks!
    for k in range(7):
        s.prop('berry', t, TF, -2.4 - k * 1.1, 11.0 + k * 0.6, 0.0, scale=2.4, var=k)
    F(B, t + 38.2, 'o', 'wide', 'up', '!', 1.0)
    B.gesture(t + 38.4, t + 40.0, 'point', at=(-3.0, 11.2, 0.0))
    s.sfx(t + 38.4, 'ding', 0.8)
    S(s, t + 38.2, ['beaver'], 'close')
    s.shot_rect(t + 40.0, -8.0, 0.0, 11.6, -0.2, 2.4)
    s.music(t + 40.0, 'sneaky')
    F(R, t + 41.4, 'grin', 'open', 'up')
    for a in (R, B, Q):
        a.face(t + 41.6, -0.6)
    R.walk(t + 41.8, TF - 0.4, (-8.0, 13.4))
    B.walk(t + 42.2, TF - 0.4, (-0.8, 9.0), (-2.0, 11.6), (-6.6, 13.0))
    Q.walk(t + 42.0, TF - 0.4, (-7.2, 12.4))
    S(s, t + 41.8, ['rabbit', 'beaver'], 'full', move=1.2)
    # Nutty eats the trail as she goes...
    Q.sp['cheeks'] = Q.sp.get('cheeks', []) + [(t + 46.0, TF)]
    Q.gesture(t + 44.0, t + 48.0, 'eat')
    s.sfx(t + 44.4, 'crunch', 0.5)
    s.sfx(t + 45.4, 'crunch', 0.5)
    S(s, t + 45.0, ['squirrel'], 'close')
    R.face(t + 48.0, 0.6)
    F(R, t + 48.0, 'flat', 'open', 'angry')
    S(s, t + 48.0, ['rabbit', 'squirrel'], 'medium')
    Q.gesture(t + 49.0, t + 50.2, 'shrug')
    F(Q, t + 49.0, 'innocent', 'open', 'up')
    s.sfx(t + 49.2, 'giggle', 0.6)


# ============================================================================= F: the stream glen (rescue)
def part_f(s, R, H, B, Q):
    t = TF
    dip(s, t)
    s.music(t, 'sneaky')
    # Pip sits on the bank trying to reach the letter on his back
    H.teleport(t, -1.2, 12.4)
    H.face(t, 0.4)
    H.gesture(t, t + 4.0, 'reach', at=(-1.5, 12.6, 0.6))
    H.mode(t + 0.4, t + 4.0, 'tremble')
    F(H, t, 'wavy', 'open', 'sad', 'sweat', 1.6)
    s.on_actor('letter', t, TH + 8.0, H, dh=0.62, dx=-0.2, dD=0.06, scale=1.3, var=1)
    s.shot_rect(t, -3.6, 2.0, 12.4, -0.1, 2.0)
    R.teleport(t, -9.0, 9.8)
    B.teleport(t, -10.4, 11.0)
    Q.teleport(t, -9.8, 9.6)
    R.walk(t + 1.0, t + 4.6, (-4.4, 10.6))
    B.walk(t + 1.2, t + 5.0, (-5.8, 11.6))
    Q.walk(t + 1.2, t + 4.8, (-5.0, 10.4))
    S(s, t + 3.4, ['rabbit'], 'full', move=0.6)
    R.gesture(t + 5.0, t + 6.4, 'wave')
    F(R, t + 5.0, 'smile', 'happy', 'up')
    # Pip steps back... and slips into the stream - SPLASH
    F(H, t + 6.2, 'wow', 'wide', 'up', '!', 0.8)
    H.face(t + 6.2, -0.6)
    S(s, t + 6.2, ['hedgehog'], 'close')
    H.walk(t + 7.0, t + 8.2, (-0.6, 12.5))
    H.slide(t + 8.2, t + 8.8, (0.6, 12.6))
    s.sfx(t + 8.8, 'splash', 1.2)
    s.prop('splash', t + 8.8, t + 9.8, 0.6, 12.5, 0.1, scale=2.4)
    H.mode(t + 8.8, t + 36.2, 'swim')
    H.slide(t + 9.2, t + 33.0, (0.6, 6.7))
    F(H, t + 9.0, 'wow', 'wide', 'sad', 'sweat', 2.0)
    s.shot_rect(t + 8.2, -2.6, 3.8, 12.4, -0.1, 2.2)
    s.music(t + 9.0, 'tension')
    for k in range(6):
        s.sfx(t + 11.0 + k * 3.6, 'bubbles', 0.4)
    # Rabbit runs along the bank - a stick is too short
    F(R, t + 9.6, 'wow', 'wide', 'up', '!', 1.0)
    R.run(t + 10.0, t + 12.4, (-1.8, 10.4))
    S(s, t + 10.0, ['rabbit', 'hedgehog'], 'full', move=0.6)
    R.hold(t + 13.0, t + 18.0, 'stick', 'R')
    R.gesture(t + 13.4, t + 17.0, 'reach', at='hedgehog')
    F(R, t + 13.4, 'flat', 'closed', 'angry', 'sweat', 2.0)
    s.shot_rect(t + 13.4, -3.4, 2.6, 10.4, -0.1, 2.2)
    F(H, t + 15.0, 'cry', 'cry', 'sad')
    S(s, t + 15.0, ['hedgehog'], 'close')
    F(R, t + 16.6, 'frown', 'open', 'sad')
    R.walk(t + 17.6, t + 18.6, (-2.2, 9.4))
    # Bucky has an idea: TIMBER!
    F(B, t + 18.4, 'grin', 'wide', 'up', 'idea', 1.0)
    s.sfx(t + 18.4, 'ding', 0.9)
    S(s, t + 18.4, ['beaver'], 'close')
    s.music(t + 19.0, 'heroic')
    B.run(t + 19.2, t + 22.8, (-3.2, 6.5))
    B.face(t + 22.8, 0.6)
    S(s, t + 21.0, ['beaver'], 'full', move=0.6)
    B.gesture(t + 23.0, t + 23.8, 'clap')
    B.gesture(t + 24.0, t + 28.4, 'eat')
    F(B, t + 24.0, 'chew', 'closed', 'angry')
    for k in range(9):
        s.sfx(t + 24.0 + k * 0.5, 'crunch', 0.8)
        s.prop('wood_chips', t + 24.0 + k * 0.5, t + 24.6 + k * 0.5, -2.6, 6.3, 0.4, scale=1.4, var=k + 20)
    s.shot_rect(t + 24.0, -5.0, -0.4, 6.6, -0.1, 2.6)
    S(s, t + 26.0, ['beaver'], 'close')
    s.sfx(t + 28.6, 'creak', 1.0)
    s.sfx(t + 29.6, 'crash', 1.0)
    s.shake(t + 29.8, 10, 0.5)
    s.prop('splash', t + 29.8, t + 30.6, 1.8, 6.4, 0.2, scale=2.2)
    s.shot_rect(t + 28.4, -4.6, 4.4, 6.6, -0.2, 5.4)
    F(B, t + 30.2, 'laugh', 'happy', 'up')
    # Rabbit runs onto the log - lies on his tummy - Nutty holds his feet - he grabs Pip!
    R.walk(t + 29.0, t + 30.0, (-2.0, 6.0))
    R.walk(t + 30.2, t + 30.8, (-1.0, 6.4))
    R.rise(t + 30.2, t + 30.8, 0.0, 0.32)
    R.face(t + 30.8, 1.0)
    R.walk(t + 30.8, t + 32.0, (0.2, 6.4))
    R.ok_water = [(t + 30.0, t + 40.0)]
    Q.ok_water = [(t + 30.0, t + 40.0)]
    Q.walk(t + 29.0, t + 30.6, (-2.4, 6.2))
    Q.walk(t + 30.6, t + 31.2, (-1.0, 6.4))
    Q.rise(t + 30.6, t + 31.2, 0.0, 0.32)
    Q.walk(t + 31.2, t + 32.4, (-0.6, 6.4))
    S(s, t + 30.4, ['rabbit'], 'full')
    H.squash(t + 33.0, 0.85, 0.3)
    s.sfx(t + 33.0, 'thump', 0.7)
    H.gesture(t + 33.2, t + 36.2, 'arms_up')
    F(H, t + 33.2, 'o', 'wide', 'up')
    R.mode(t + 33.2, t + 36.4, 'bellyslide', dir=1)
    R.gesture(t + 33.4, t + 36.2, 'reach', at='hedgehog')
    Q.mode(t + 33.4, t + 36.4, 'pull', side=-1)
    Q.gesture(t + 33.4, t + 36.4, 'reach', at='rabbit')
    F(R, t + 33.4, 'flat', 'closed', 'angry', 'sweat', 2.6)
    F(Q, t + 33.4, 'flat', 'closed', 'angry')
    s.shot_rect(t + 33.2, -1.8, 2.4, 6.5, -0.2, 1.8)
    for k in range(3):
        s.sfx(t + 33.8 + k * 0.8, 'creak', 0.6)
    # up he comes!
    H.slide(t + 36.2, t + 36.8, (0.6, 6.35))
    H.rise(t + 36.2, t + 36.8, 0.0, 0.32)
    H.ok_water = [(t + 8.0, t + 40.0)]
    s.sfx(t + 36.4, 'pop', 0.9)
    s.sfx(t + 36.6, 'cheer', 0.7)
    s.music(t + 36.6, 'victory')
    F(H, t + 36.8, 'smile', 'wide', 'up')
    F(R, t + 36.8, 'grin', 'happy', 'up')
    S(s, t + 36.8, ['rabbit', 'hedgehog'], 'medium')
    for a, x in ((Q, 2.4), (R, 3.0), (H, 3.6)):
        a.walk(t + 38.0, t + 39.6, (2.0, 6.4))
        a.rise(t + 39.0, t + 39.6, 0.32, 0.0)
        a.walk(t + 39.6, t + 40.4, (x, 6.0))
    B.walk(t + 31.0, t + 32.0, (-2.4, 6.2))
    B.walk(t + 38.4, t + 39.4, (-1.0, 6.4))
    B.rise(t + 38.4, t + 39.4, 0.0, 0.32)
    B.walk(t + 39.4, t + 40.8, (2.0, 6.4))
    B.rise(t + 40.8, t + 41.2, 0.32, 0.0)
    B.walk(t + 41.2, t + 42.0, (2.2, 6.9))
    B.ok_water = [(t + 38.0, t + 42.0)]
    S(s, t + 38.0, ['rabbit', 'hedgehog'], 'full', move=1.0)
    # Pip shakes the water off (onto everybody) and laughs; then hides his face, shy
    dogshake(s, H, t + 41.0)
    F(H, t + 41.0, 'grin', 'closed', 'up')
    s.on_actor('splash', t + 41.4, t + 42.2, R, dh=1.0, scale=1.2)
    S(s, t + 41.0, ['hedgehog', 'rabbit'], 'medium')
    R.laugh(t + 42.4, t + 44.0)
    Q.laugh(t + 42.4, t + 44.0)
    H.laugh(t + 42.4, t + 43.6)
    s.sfx(t + 42.6, 'laugh', 0.8)
    H.gesture(t + 44.4, t + 47.0, 'cover_eyes')
    F(H, t + 44.4, 'innocent', 'closed', 'up', 'heart', 1.4)
    S(s, t + 44.4, ['hedgehog'], 'close')
    R.gesture(t + 46.0, t + 47.4, 'wave', hand='L')
    F(R, t + 46.0, 'smile', 'happy', 'up')
    S(s, t + 46.0, ['rabbit', 'hedgehog'], 'medium')
    # Pip waves them along: come with me!
    H.gesture(t + 47.8, t + 49.4, 'come_here')
    F(H, t + 47.8, 'smile', 'open', 'up')
    s.sfx(t + 48.0, 'squeak', 0.5)
    s.music(t + 49.6, 'happy')
    H.walk(t + 49.6, t + 56.0, (11.0, 7.0))
    R.walk(t + 50.0, t + 56.4, (9.6, 6.8))
    Q.walk(t + 50.2, t + 56.6, (8.6, 6.4))
    B.walk(t + 50.4, t + 57.0, (7.6, 7.2))
    S(s, t + 49.6, ['hedgehog', 'rabbit'], 'full', move=1.4)
    # a butterfly lands on Pip's nose: he curls up for a second... then giggles
    s.drop('butterfly', t + 56.0, t + 57.4, (13.0, 7.0, 2.4), (11.1, 6.9, 0.75), arc=0.4, scale=1.8, var=3)
    s.prop('butterfly', t + 57.4, t + 58.4, 11.1, 6.9, 0.75, scale=1.8, var=5)
    S(s, t + 56.4, ['hedgehog'], 'close')
    curl(s, H, t + 58.4, 1.4)
    s.drop('butterfly', t + 58.4, t + 60.0, (11.1, 6.9, 0.75), (14.0, 7.2, 3.0), arc=0.6, scale=1.8, var=7)
    F(H, t + 60.0, 'laugh', 'happy', 'up')
    H.laugh(t + 60.0, t + 61.6)
    s.sfx(t + 60.2, 'giggle', 0.8)
    S(s, t + 60.0, ['hedgehog', 'rabbit'], 'medium')
    R.laugh(t + 60.4, t + 61.8)
    H.walk(t + 62.4, TG - 0.4, (18.0, 7.4))
    R.walk(t + 62.8, TG - 0.4, (16.4, 7.0))
    Q.walk(t + 63.0, TG - 0.4, (15.6, 6.6))
    B.walk(t + 63.2, TG - 0.4, (14.6, 7.4))
    S(s, t + 62.4, ['hedgehog', 'rabbit'], 'full', move=1.4)


# ============================================================================= G: Pip's burrow at sunset
def part_g(s, R, H, B, Q):
    t = TG
    dip(s, t)
    s.music(t, 'bossa')
    H.teleport(t, -6.0, 8.6)
    R.teleport(t, -7.6, 8.4)
    Q.teleport(t, -8.6, 8.0)
    B.teleport(t, -9.6, 8.8)
    H.walk(t + 0.2, t + 3.0, (1.4, 8.6))
    R.walk(t + 0.4, t + 3.4, (-0.4, 8.4))
    Q.walk(t + 0.4, t + 3.4, (-1.6, 8.0))
    B.walk(t + 0.6, t + 3.8, (-2.8, 8.8))
    s.shot_rect(t, -8.0, 6.0, 10.0, -0.2, 3.4, move=3.0)
    # Pip shows his board of drawings...
    H.face(t + 3.6, 0.8)
    H.gesture(t + 3.8, t + 5.6, 'point', at=(2.6, 10.0, 1.1))
    F(H, t + 3.8, 'smile', 'open', 'up')
    S(s, t + 3.8, ['hedgehog', 'rabbit'], 'medium')
    R.walk(t + 5.6, t + 7.0, (2.6, 9.3))
    R.face(t + 7.0, 0.0, back=True)
    s.shot_rect(t + 7.0, 1.2, 4.0, 10.0, 0.6, 1.7)                 # the drawings: Rabbit delivering mail
    s.sfx(t + 7.2, 'sparkle', 0.7)
    R.face(t + 10.0, -0.3)
    F(R, t + 10.0, 'wow', 'wide', 'up', '!', 1.0)
    S(s, t + 10.0, ['rabbit'], 'close')
    # ...all of them are drawings of HIM
    R.gesture(t + 12.0, t + 13.6, 'point', at='rabbit')
    F(R, t + 12.0, 'o', 'open', 'up', '?', 1.2)
    S(s, t + 12.0, ['rabbit', 'hedgehog'], 'medium')
    H.nod(t + 13.8, t + 14.8)
    H.gesture(t + 15.0, t + 18.0, 'cover_eyes')
    F(H, t + 15.0, 'innocent', 'closed', 'up', 'heart', 2.0)
    s.sfx(t + 15.2, 'aww', 0.6)
    S(s, t + 15.0, ['hedgehog'], 'close')
    Q.look_at(t + 18.0, t + 20.0, 'beaver')
    B.look_at(t + 18.0, t + 20.0, 'squirrel')
    F(Q, t + 18.4, 'smile', 'heart', 'up', 'heart', 1.4)
    F(B, t + 18.4, 'smile', 'heart', 'up', 'heart', 1.4)
    s.sfx(t + 18.6, 'aww', 0.7)
    S(s, t + 18.4, ['squirrel', 'beaver'], 'medium')
    # Bucky starts chewing Pip's wooden door... STOP!
    B.walk(t + 21.0, t + 22.4, (-0.6, 9.2))
    B.face(t + 22.4, 0.0, back=True)
    B.gesture(t + 22.6, t + 24.6, 'eat')
    s.sfx(t + 22.8, 'crunch', 0.7)
    s.sfx(t + 23.4, 'crunch', 0.7)
    s.shot_rect(t + 22.4, -2.4, 2.0, 9.6, -0.1, 2.2)
    H.walk(t + 23.4, t + 24.2, (0.4, 9.0))
    H.gesture(t + 24.4, t + 25.8, 'stop')
    F(H, t + 24.4, 'flat', 'open', 'angry')
    s.sfx(t + 24.6, 'squeak', 0.7)
    B.face(t + 24.8, 0.0)
    F(B, t + 25.0, 'innocent', 'open', 'up')
    B.gesture(t + 25.2, t + 26.6, 'shrug')
    s.sfx(t + 25.4, 'giggle', 0.6)
    S(s, t + 25.0, ['beaver', 'hedgehog'], 'medium')
    R.laugh(t + 26.6, t + 28.0)
    Q.laugh(t + 26.6, t + 28.0)
    S(s, t + 26.8, ['rabbit', 'squirrel'], 'medium')
    # the sun goes down - Pip tugs Rabbit's paw: there's one more place to go
    H.walk(t + 29.0, t + 30.0, (2.0, 8.8))
    H.gesture(t + 30.0, t + 31.6, 'come_here')
    F(H, t + 30.0, 'smile', 'open', 'up')
    S(s, t + 29.6, ['hedgehog', 'rabbit'], 'medium')
    s.caption(t + 33.0, t + 36.0, 'That night...')
    H.walk(t + 32.0, TH - 0.4, (10.0, 8.2))
    R.walk(t + 32.4, TH - 0.4, (8.6, 8.0))
    Q.walk(t + 32.6, TH - 0.4, (7.6, 7.6))
    B.walk(t + 32.8, TH - 0.4, (6.6, 8.4))
    S(s, t + 32.0, ['hedgehog', 'rabbit'], 'full', move=2.0)


# ============================================================================= H: the firefly meadow - the letter is for Rabbit!
def part_h(s, R, H, B, Q):
    t = TH
    dip(s, t)
    s.music(t, 'sleepy')
    R.teleport(t, -4.0, 7.6)
    H.teleport(t, -2.6, 7.8)
    R.walk(t + 0.2, t + 2.8, (-0.4, 7.6))
    H.walk(t + 0.2, t + 2.8, (1.0, 7.8))
    s.shot_rect(t, -7.0, 7.0, 9.0, -0.2, 3.6)
    F(R, t + 1.0, 'wow', 'happy', 'up', 'sparkle', 1.6)
    s.sfx(t + 1.2, 'ooh', 0.6)
    # Bucky and Nutty hide behind the bush to watch
    Q.teleport(t, -5.6, 9.45)
    B.teleport(t, -6.2, 9.6)
    Q.rise(t, t + 0.01, -0.35, -0.35)
    B.rise(t, t + 0.01, -0.55, -0.55)
    Q.face(t, 0.6)
    B.face(t, 0.6)
    # Pip pulls the letter off his spikes
    H.face(t + 3.2, -0.5)
    H.gesture(t + 3.4, t + 7.6, 'reach', at=(1.3, 8.0, 0.6))
    H.mode(t + 3.6, t + 7.6, 'tremble')
    F(H, t + 3.4, 'flat', 'closed', 'angry', 'sweat', 2.0)
    S(s, t + 3.4, ['hedgehog'], 'close')
    s.sfx(t + 7.8, 'pop', 0.9)
    H.hold(t + 8.0, t + 12.6, 'heart_letter', 'R')
    H.gesture(t + 8.0, t + 9.2, 'hold_up', hand='R')
    F(H, t + 8.0, 'smile', 'open', 'up')
    # he gives it to Rabbit... and points at Rabbit: it's for YOU
    H.gesture(t + 10.0, t + 12.6, 'offer', hand='R')
    S(s, t + 10.0, ['rabbit', 'hedgehog'], 'medium')
    R.hold(t + 12.6, t + 16.6, 'heart_letter', 'L')
    H.gesture(t + 13.0, t + 14.6, 'point', at='rabbit')
    F(R, t + 13.4, 'o', 'wide', 'up', '?', 1.2)
    R.gesture(t + 13.4, t + 14.8, 'point', at='rabbit', hand='R')
    S(s, t + 13.2, ['rabbit'], 'close')
    H.nod(t + 15.0, t + 16.0)
    F(H, t + 15.0, 'innocent', 'happy', 'up', 'heart', 1.4)
    S(s, t + 15.0, ['hedgehog'], 'close')
    # inside: a drawing of the two of them with a big heart
    s.music(t + 16.6, 'bossa')
    R.hold(t + 16.6, t + 25.8, 'drawing', 'R')
    R.gesture(t + 16.8, t + 22.0, 'hold_up', hand='R')
    s.sfx(t + 16.8, 'magic', 0.7)
    s.shot_rect(t + 17.0, -1.4, 0.6, 7.6, 0.7, 2.0)
    F(R, t + 19.0, 'smile', 'heart', 'up', 'heart', 2.4)
    S(s, t + 19.0, ['rabbit'], 'close')
    s.sfx(t + 19.4, 'aww', 0.8)
    F(R, t + 22.0, 'grin', 'cry', 'up')
    # big HUG... OUCH! spikes!
    s.music(t + 24.0, 'silly')
    R.walk(t + 24.0, t + 24.6, (0.45, 7.7))
    R.gesture(t + 24.6, t + 25.6, 'hug')
    H.gesture(t + 24.6, t + 25.6, 'hug')
    S(s, t + 24.4, ['rabbit', 'hedgehog'], 'medium')
    F(R, t + 25.4, 'wow', 'wide', 'up', '!', 1.0)
    R.jump(t + 25.6, 1.4, 0.8)
    s.sfx(t + 25.6, 'boing', 1.0)
    s.sfx(t + 25.7, 'squeak', 1.0)
    R.walk(t + 26.4, t + 27.0, (-0.6, 7.6))
    R.gesture(t + 26.6, t + 28.6, 'tummy')
    R.hop(t + 26.6, t + 28.6, (-1.2, 7.6), (-0.6, 7.6), height=0.4)
    F(R, t + 26.6, 'wavy', 'closed', 'up', 'stars', 1.6)
    S(s, t + 26.4, ['rabbit'], 'full')
    F(H, t + 26.8, 'wow', 'wide', 'sad', 'sweat', 1.2)
    H.gesture(t + 26.8, t + 28.4, 'cover_mouth')
    # Bucky and Nutty burst out laughing behind the bush
    Q.rise(t + 28.4, t + 28.8, -0.35, 0.0)
    B.rise(t + 28.4, t + 28.8, -0.55, 0.0)
    Q.laugh(t + 28.8, t + 30.6)
    B.laugh(t + 28.8, t + 30.6)
    s.sfx(t + 28.8, 'laugh', 0.9)
    s.shot_rect(t + 28.6, -8.0, -3.6, 9.4, -0.1, 2.0)
    R.laugh(t + 30.6, t + 32.0)
    H.laugh(t + 30.6, t + 32.0)
    S(s, t + 30.6, ['rabbit', 'hedgehog'], 'medium')
    # a careful hug this time
    R.walk(t + 32.6, t + 33.4, (0.35, 7.7))
    R.gesture(t + 33.6, t + 37.6, 'hug')
    H.gesture(t + 33.6, t + 37.6, 'hug')
    F(R, t + 33.6, 'smile', 'happy', 'up', 'heart', 2.4)
    F(H, t + 33.6, 'smile', 'happy', 'up', 'heart', 2.4)
    s.sfx(t + 33.8, 'aww', 0.8)
    S(s, t + 33.6, ['rabbit', 'hedgehog'], 'close')
    # Rabbit the mailman has a letter for Pip too!
    R.walk(t + 38.0, t + 38.6, (-0.5, 7.6))
    R.gesture(t + 38.8, t + 39.6, 'pocket', hand='L')
    R.hold(t + 39.6, t + 41.4, 'heart_letter', 'L')
    R.gesture(t + 39.8, t + 41.4, 'offer', hand='L')
    s.sfx(t + 39.8, 'sparkle', 0.6)
    S(s, t + 38.6, ['rabbit', 'hedgehog'], 'medium')
    H.hold(t + 41.4, t + 46.0, 'drawing', 'R')
    H.gesture(t + 41.6, t + 44.0, 'hold_up', hand='R')
    F(H, t + 42.0, 'laugh', 'heart', 'up', 'heart', 1.6)
    s.sfx(t + 42.2, 'tada', 0.8)
    S(s, t + 41.6, ['hedgehog'], 'close')
    # and for the first time Pip doesn't curl up - he DANCES
    s.music(t + 44.4, 'party')
    H.dance(t + 44.4, TI - 0.4, 'spin')
    R.dance(t + 45.0, TI - 0.4, 'hop')
    Q.walk(t + 45.0, t + 47.0, (-2.4, 8.4))
    B.walk(t + 45.2, t + 47.4, (2.8, 8.6))
    Q.dance(t + 47.0, TI - 0.4, 'twist')
    B.dance(t + 47.4, TI - 0.4, 'bounce')
    S(s, t + 44.4, ['hedgehog'], 'full')
    s.shot_rect(t + 48.0, -5.0, 5.0, 8.4, -0.2, 2.8, move=1.4)
    S(s, t + 52.0, ['rabbit', 'hedgehog'], 'medium')
    s.shot_rect(t + 55.0, -6.0, 6.0, 8.6, -0.2, 3.6, move=2.0)


# ============================================================================= I: the roof party at night
def part_i(s, R, H, B, Q, O, CT, guests):
    t = TI
    dip(s, t)
    s.music(t, 'party')
    for a, x in ((R, -1.4), (H, 0.0), (Q, 1.2), (B, -2.4)):
        a.teleport(t, x, PO_D - 0.15)
        a.rise(t, t + 0.01, ROOF, ROOF)
        a.ok_water = getattr(a, 'ok_water', []) + [(t, END)]
    R.dance(t, t + 20.0, 'hop')
    H.dance(t, t + 17.0, 'twist')
    Q.dance(t, t + 30.0, 'arms')
    B.dance(t, t + 30.0, 'bounce')
    s.crowd_react(t, TEND + 6.5, 'cheer')
    for k in range(3):
        s.prop('party_lantern', t, END, -2.0 + k * 1.6, PO_D - 0.35, ROOF + 1.6, scale=1.6)
    s.shot_rect(t, -6.0, 6.0, PO_D, -0.3, ROOF + 2.4)
    s.subscribe(t + 6.0, 'rabbit')
    S(s, t + 3.6, ['rabbit', 'hedgehog'], 'medium')
    S(s, t + 7.0, ['squirrel', 'beaver'], 'medium')
    s.shot_rect(t + 10.0, -6.0, 6.0, 8.0, -0.3, 2.6)                 # the guests dancing on the grass
    S(s, t + 13.0, ['hedgehog'], 'full')
    # Pip spins faster and faster... curls into a ball... rolls down the sloping roof - into the mail cart!
    H.spin(t + 17.0, t + 19.6, 5)
    F(H, t + 17.0, 'laugh', 'closed', 'up')
    s.sfx(t + 17.2, 'whoosh', 0.7)
    s.sfx(t + 18.4, 'whoosh', 0.8)
    S(s, t + 17.4, ['hedgehog'], 'close')
    curl(s, H, t + 19.6, 16.0)
    H.slide(t + 19.8, t + 20.6, (2.2, PO_D - 0.3))
    H.slide(t + 20.6, t + 21.6, (3.7, PO_D - 0.35))
    H.rise(t + 20.6, t + 21.6, ROOF, 1.25)
    s.sfx(t + 20.6, 'slide_down', 0.9)
    H.leap(t + 21.6, t + 22.2, (4.8, 8.5), height=0.5)
    H.rise(t + 21.6, t + 22.2, 1.25, 0.0)
    s.shot_rect(t + 19.6, -1.0, 6.4, PO_D, -0.2, ROOF + 1.6)
    CT.at(t, 4.8, 8.5)
    CT.show(t, END)
    H.carried_by(t + 22.2, t + 36.0, CT.c, dx=0.15, dD=0.04, h=0.42)
    H.no_shadow(t + 22.2, t + 36.0)
    s.sfx(t + 22.2, 'thump', 0.7)
    s.sfx(t + 22.4, 'creak', 0.7)
    F(R, t + 22.4, 'wow', 'wide', 'up', '!', 0.8)
    S(s, t + 22.4, ['rabbit'], 'close')
    # Rabbit grins - and slides down after him: belly slide, jump into the cart, away they go!
    F(R, t + 23.4, 'grin', 'happy', 'up')
    R.face(t + 23.4, 1.0)
    R.run(t + 23.6, t + 24.4, (2.0, PO_D - 0.15))
    R.mode(t + 24.4, t + 25.4, 'bellyslide', dir=1)
    R.slide(t + 24.4, t + 25.4, (3.7, PO_D - 0.35))
    R.rise(t + 24.4, t + 25.4, ROOF, 1.25)
    s.sfx(t + 24.4, 'slide_down', 0.9)
    R.leap(t + 25.4, t + 26.0, (4.6, 8.5), height=0.6)
    R.rise(t + 25.4, t + 26.0, 1.25, 0.0)
    CT.ride(R, t + 26.0, t + 36.0, dx=-0.3)
    s.sfx(t + 26.0, 'thump', 0.7)
    s.shot_rect(t + 23.4, -1.0, 6.4, PO_D, -0.2, ROOF + 1.6)
    s.music(t + 26.2, 'chase')
    CT.roll(t + 26.4, t + 34.0, (9.0, 7.9), (15.6, 7.3))
    for k in range(7):
        s.sfx(t + 26.6 + k * 1.0, 'creak', 0.45)
    S(s, t + 26.4, ['rabbit'], 'medium', move=0.6)
    H.sp['ball'] = [w for w in H.sp['ball'] if abs(w[0] - (t + 19.6)) > 0.01] + [(t + 19.6, t + 28.0)]
    F(H, t + 28.0, 'laugh', 'happy', 'up')
    F(R, t + 28.0, 'laugh', 'happy', 'up')
    R.gesture(t + 28.4, t + 33.6, 'cheer')
    H.gesture(t + 28.4, t + 33.6, 'cheer')
    s.sfx(t + 28.4, 'laugh', 0.9)
    S(s, t + 28.4, ['rabbit', 'hedgehog'], 'close')
    # friends cheer from the roof
    Q.gesture(t + 30.0, t + 34.0, 'wave_both')
    B.gesture(t + 30.0, t + 34.0, 'wave_both')
    s.shot_rect(t + 30.6, -4.0, 3.4, PO_D, ROOF - 0.4, ROOF + 1.6)
    S(s, t + 32.4, ['rabbit', 'hedgehog'], 'full')
    # the cart rolls to a gentle stop at the bush - they tumble out laughing; the end dance
    s.sfx(t + 34.0, 'brake', 0.6)
    R.hop(t + 36.0, t + 36.6, (15.0, 6.8), height=0.4)
    H.hop(t + 36.0, t + 36.6, (16.4, 6.9), height=0.4)
    R.rise(t + 36.0, t + 36.6, 0.35, 0.0)
    H.rise(t + 36.0, t + 36.6, 0.42, 0.0)
    R.dance(t + 37.0, TEND + 6.5, 'twist')
    H.dance(t + 37.0, TEND + 6.5, 'spin')
    S(s, t + 36.0, ['rabbit', 'hedgehog'], 'full')
    S(s, t + 41.0, ['rabbit', 'hedgehog'], 'medium')
    s.shot_rect(t + 46.0, 11.0, 19.4, 7.2, -0.2, 3.0)
    s.subscribe(t + 45.0, 'hedgehog')
    s.end_card(TEND, TEND + 6.5, 'The End', "One small step of friendship can change someone's whole day!")
    s.subscribe_full(TEND + 6.5, 'rabbit')
    s.music(TEND + 6.4, 'happy')


# ============================================================================= build
def build():
    s = Story('The Mystery Letter', duration=END, seed=1616, bpm=120)
    s.lighting = True
    post_office_hill(s, TA)
    berry_valley(s, TFL, seed=1615)
    post_office_hill(s, TA2)
    beaver_pond(s, TB)
    tree_village(s, TC)
    mushroom_forest(s, TD)
    berry_valley(s, TE)
    stream_glen(s, TF)
    burrow_sunset(s, TG)
    firefly_meadow(s, TH)
    post_office_hill(s, TI, sky='night', seed=1619, lit=True, party=True)

    R = s.add('rabbit', x=-1.0, D=PO_D - 0.15)
    H = s.add('hedgehog', x=19.6, D=8.6)
    B = s.add('beaver', x=-4.8, D=11.5)
    Q = s.add('squirrel', x=-5.25, D=10.22)
    O = s.add('owl', x=-5.9, D=10.25)
    CT = Cart(s)

    # who is in which scene
    H.hide(0.0, TFL)
    H.hide(TFL + 2.4, TA2)
    B.hide(0.0, TB)
    Q.hide(0.0, TC)
    s.on_actor('mail_bag', 0.0, END, R, dh=0.24, dx=-0.3, dD=-0.05, scale=0.65)

    guests = []
    for k, (sp, x, D) in enumerate((('deer', -5.0, 7.0), ('fox', 4.6, 6.8), ('panda', -7.6, 7.6), ('hippo', 7.4, 7.8),
                                    ('elephant', -10.0, 9.0), ('giraffe', 10.6, 9.6))):
        g = s.extra(sp, x, D, style='dance', react=True)
        g.hide(0.0, TI)
        guests.append(g)

    part_a(s, R, H, CT)
    part_flash(s, R, H)
    part_a2(s, R, H)
    part_b(s, R, H, B)
    part_c(s, R, H, B, Q, O)
    part_d(s, R, H, B, Q)
    part_e(s, R, H, B, Q)
    s.subscribe(TE + 28.0, 'rabbit')        # mid-video pop-up (the friends flop down, panting)
    part_f(s, R, H, B, Q)
    part_g(s, R, H, B, Q)
    part_h(s, R, H, B, Q)
    part_i(s, R, H, B, Q, O, CT, guests)

    s.thumbnail(TA2 + 14.4, 'WHO SENT IT?!', 'The Mystery Letter', rect=(15.3, 17.9, 6.8, -0.15, 1.55),
                faces={'rabbit': dict(mouth='wow', eyes='wide', brows='up')})
    return s
