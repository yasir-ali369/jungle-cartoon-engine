"""EP023 - The Cheese Train  (~8:28)   ANT CITY KIT (the world at ant size)

Cast (all NEW): Rusty (smallest red ant, blue backpack - main), Captain Ruby (leader, striped conductor cap, toots a
CHOO-CHOO whistle), Queen Rosa (crown, wings, cape), Milo Mouse (grey, huge pink ears, always hungry), three red worker ants.

Running gag / signature sound: Rusty secretly NIBBLES the cheese (new 'nibble') - the wedge gets a new bite every time.
Ruby's toy train whistle 'choochoo' (new). Payoff: at the city gate the cheese is stuck - Rusty nibbles the last corner -
POP, it shoots inside.

OPENING (never used before): the TOP of a PICNIC TABLE in the park - red/white checkered cloth, giant sandwich, cup, apple.
0:00 a line of red ants passes cheese cubes - pass, pass, pass - Rusty (last) catches them. Ruby toots: choo-choo!
     The GIANT cheese wedge comes down the line... and squashes Rusty. He lifts it, wobbles, takes a secret nibble.
     Ruby shows the poster: QUEEN'S CHEESE FESTIVAL TONIGHT (goal picture) and points at the sun.
     Flash (3 s): the city gate at night, the cheese stuck in the door.
TABLE TOP again: Rusty slips on a crumb, the cheese rolls away, bonks the apple, rolls off ->
TABLE EDGE (side view): it stops at the edge, tips over, Rusty dives and hangs from the edge holding it - ant chain pulls -
     POP - all in a pile. So high! Rusty sees the bendy straw -> they SLED down the straw on the cheese. A worker is left
     on top, belly-slides down alone and lands on Ruby.
CLOVER MEADOW: the 'furry hill' breathes - a GIANT SLEEPING DOG. Tiptoe past the nose... SNIFF - the cheese floats to the
     nose with Rusty hanging on. One eye opens - statues! The dog sighs them back into the clover. The tail thumps the
     ground - the ants bounce along to the beat. Milo the mouse peeks from behind a clover, licking his lips.
STREAM: no bridge - a red bottle cap = boat (leaf sail, matchstick paddle). Rusty splashes Ruby, Ruby spins the boat,
     a gust fills the sail - zoom to the other bank, everyone tumbles out.
GARDEN PATH: tired, rest on the cheese (mid SUBSCRIBE). A skateboard! Wild ride over the paving - a pebble stops it, the
     cheese flies... onto MILO's head (face through the big hole). Milo runs blind, bonks a flower pot, runs in circles.
GARDEN CORNER: Milo sits and cries, stuck. The ants help: climb on him, ant chain pull - POP. Milo hugs Rusty. Tummy
     rumble - Rusty shares a piece. Ruby: the sun is going down! Milo offers his back: the CHEESE TRAIN = Milo.
SUNSET ALLEY: Milo gallops with the ants on his shoulders and the cheese on his head, jumps the hose. Choo-choo!
RED ANT CITY GATE: the cheese is TOO BIG for the round door - push, Milo pushes, turn it... stuck. Rusty nibbles the
     corner - POP - it shoots in, the ants tumble after it.
INSIDE THE CITY: the cheese rolls through the hall and bonks the throne - Queen Rosa's crown flips onto the cheese.
     She laughs; Rusty's bites; Milo can't fit -> the Queen takes the festival OUTSIDE.
NIGHT FESTIVAL at the gate: firefly lamps, matchbox stage; Milo gets the first slice; choo-choo conga line (<= 30 s,
     SUBSCRIBE). Last laugh: Rusty and Milo nibble the cheese from both sides and meet nose to nose. The End.
Moral: Together every load is light - and share with everyone!
"""
import math
from engine import *
from engine.canvas import lerp, clamp

TA = 0.0            # table top (hook)
TFL = 18.6          # flash: the city gate at night
TA2 = 22.0          # table top - the runaway cheese
TB = 36.0           # the table edge (side view) + the straw slide
TC = 90.0           # clover meadow with the giant sleeping dog
TD = 170.0          # the stream - bottle cap boat
TE = 236.0          # garden path - rest, skateboard, Milo gets stuck
TF = 300.0          # garden corner - rescue + friends
TG = 358.0          # sunset alley - Milo gallops
TH = 384.0          # Red Ant City gate - stuck!
TI = 426.0          # inside the city - the Queen's hall
TJ = 462.0          # night festival outside the gate
TEND = 500.0
END = TEND + 5.5 + 3.0

TOP = 6.0           # table top height in the side view
EDGE = 2.0          # x of the table edge in the side view
RED = [(226, 60, 50), (210, 46, 40), (236, 74, 58)]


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


def attach(a, t0, t1, carrier, dx=0.0, dD=-0.08, h=1.0, sit=True):
    a.attach.append((t0, t1, carrier, dx, dD, h, True))
    if sit:
        a.sit(t0, t1)
    a.no_shadow(t0, t1)


def move(s, kind, t0, t1, pts, scale=1.0, var=0, stay=0.0):
    """item moves along 3D points [(x, D, h), ...] at constant speed (t0 -> t1)"""
    P = [tuple(q) for q in pts]
    L = [0.0]
    for i in range(len(P) - 1):
        L.append(L[-1] + max(1e-6, math.dist(P[i], P[i + 1])))

    def f(t):
        u = clamp((t - t0) / max(1e-6, t1 - t0)) * L[-1]
        for i in range(len(P) - 1):
            if u <= L[i + 1] or i == len(P) - 2:
                k = clamp((u - L[i]) / (L[i + 1] - L[i]))
                return tuple(lerp(P[i][j], P[i + 1][j], k) for j in range(3))
    s.props.append((t0, t1 + stay, kind, f, scale, var))


def music(s, t, mood, **kw):
    """scene-level music calls are ignored: EP023 v2 uses the smooth PHASES list below (owner: one flow, no mood jumps)"""
    return


# one smooth music phase per story phase (crossfaded, s.music_flow) - fewer changes, each fits the action
PHASES = [
    (0.0, 'cheesetrain', {}),                                                  # the cheese line + goal + flash
    (22.0, 'chase', dict(lead='clarinet', drums='chuff', key=2)),              # runaway cheese, hanging off the edge
    (46.6, 'carnival', dict(lead='toypiano', drums='chuff')),                  # pile laugh, peek, straw sled
    (70.6, 'cheesetrain', dict(lead='clarinet', key=-2)),                      # count, belly slide, march to the meadow
    (102.4, 'sneaky', dict(lead='clarinet', drums='chuff')),                   # the giant dog, tiptoe, sniff
    (122.0, 'none', {}),                                                       # one eye opens - statues
    (127.0, 'funky', dict(lead='toypiano', drums='chuff')),                    # the sigh, tail-thump hopping
    (146.0, 'sneaky', dict(lead='toypiano', key=3)),                           # Milo peeks, hurry on
    (170.0, 'calypso', dict(lead='clarinet', drums='chuff')),                  # the stream, bottle cap boat
    (205.0, 'heroic', dict(lead='clarinet', drums='chuff')),                   # the gust, landing
    (236.0, 'sleepy', dict(lead='toypiano')),                                  # tired, rest
    (256.0, 'chase', dict(lead='toypiano', drums='chuff', key=-1)),            # skateboard ride
    (282.0, 'silly', dict(lead='bassoon', drums='chuff', key=1)),              # cheese on Milo's head
    (300.0, 'tension', dict(lead='clarinet')),                                 # Milo cries, the ants pull
    (324.6, 'bossa', dict(lead='toypiano')),                                   # friends, sharing, hop on
    (358.0, 'cheesetrain', dict(lead='clarinet', bpm=14)),                     # Milo gallops at sunset
    (384.0, 'adventure', dict(lead='toypiano', drums='chuff', key=2)),         # the gate
    (394.8, 'tension', dict(lead='bassoon')),                                  # stuck!
    (412.4, 'victory', dict(lead='toypiano', drums='chuff')),                  # POP - inside
    (426.0, 'happy', dict(lead='clarinet', drums='chuff', key=2)),             # the Queen's hall
    (462.0, 'dreamy', dict(lead='toypiano', key=-3)),                          # night festival
    (470.0, 'party', dict(lead='toypiano', drums='chuff')),                    # conga line
    (496.0, 'cheesetrain', dict(key=5)),                                       # last laugh + The End
]


def choo(s, Rb, t):
    """Captain Ruby toots her toy train whistle"""
    Rb.gesture(t, t + 1.2, 'point', at='up', hand='R')
    s.sfx(t + 0.1, 'choochoo', 0.9)
    F(Rb, t, 'o', 'open', 'up', 'notes', 1.0)


def nibble(s, Ru, t):
    """Rusty's secret nibble (running gag)"""
    s.sfx(t, 'nibble', 0.9)
    F(Ru, t, 'chew', 'open', 'sly')
    F(Ru, t + 1.0, 'innocent', 'open', 'up')


def carry(s, t0, t1, Ru, var, dh=0.88, scale=1.5):
    s.on_actor('cheese', t0, t1, Ru, dh=dh, scale=scale, var=var, dD=-0.05)


class Team:
    """Rusty carries the cheese in the middle, workers W2/W3 hold its ends, Ruby leads in front, W1 at the back"""
    def __init__(self, s, Ru, Rb, W):
        self.s, self.Ru, self.Rb, self.W = s, Ru, Rb, W

    def place(self, t, x, D, d=1):
        Ru, Rb, (W1, W2, W3) = self.Ru, self.Rb, self.W
        place(Ru, t, x, D)
        place(W2, t, x - 0.8, D + 0.14)
        place(W3, t, x + 0.8, D + 0.14)
        place(Rb, t, x + d * 2.3, D - 0.1)
        place(W1, t, x - d * 2.2, D - 0.05)
        for a in (Ru, Rb, W1, W2, W3):
            a.face(t, d * 0.8)

    def form(self, t0, t1, x, D, d=1):
        """walk into the carrying formation (no teleport)"""
        Ru, Rb, (W1, W2, W3) = self.Ru, self.Rb, self.W
        Ru.walk(t0, t1, (x, D))
        W2.walk(t0, t1, (x - 0.8, D - 0.12))
        W3.walk(t0, t1, (x + 0.8, D - 0.12))
        Rb.walk(t0, t1, (x + d * 2.3, D - 0.1))
        W1.walk(t0, t1, (x - d * 2.2, D - 0.05))
        for a in (Ru, Rb, W1, W2, W3):
            a.face(t1, d * 0.8)

    def go(self, t0, t1, x, D, var, how='walk', d=1, lead=True, cheese=True):
        Ru, Rb, (W1, W2, W3) = self.Ru, self.Rb, self.W
        getattr(Ru, how)(t0, t1, (x, D))
        getattr(W2, how)(t0, t1, (x - 0.8, D - 0.12))
        getattr(W3, how)(t0, t1, (x + 0.8, D - 0.12))
        if cheese:
            for a in (Ru, W2, W3):
                a.gesture(t0, t1, 'hold_up')
            carry(self.s, t0, t1, Ru, var)
        if lead:
            getattr(Rb, how)(t0, t1, (x + d * 2.3, D - 0.1))
            getattr(W1, how)(t0, t1, (x - d * 2.2, D - 0.05))


# ============================================================================= locations
def table_top(s, t0, seed=2301):
    loc = s.location(t0, name='picnic table top in the park', sky='day', ground='grass', seed=seed, fireflies=False)
    loc.add('tablecloth', x0=-40.0, x1=40.0, D0=1.0, D1=26.0)
    loc.add('picnic_food', x=-13.0, D=17.0, food='sandwich')
    loc.add('picnic_food', x=11.5, D=19.0, food='cup', col=(250, 150, 60))
    loc.add('picnic_food', x=17.0, D=12.0, food='apple', scale=0.8)
    loc.add('picnic_food', x=-18.0, D=11.0, food='salt', scale=0.9)
    loc.add('picnic_food', x=3.0, D=22.0, food='napkin', scale=1.2)
    loc.add('fest_board', x=8.2, D=9.4)
    return loc


def flash_gate(s, t0, seed=2302):
    loc = s.location(t0, name='flash red ant city at night', sky='night', ground='grass', seed=seed, fireflies=False)
    loc.add('ant_gate', x=0.0, D=11.0, door_r=0.8, night=True)
    loc.add('firefly_lamps', x0=-8.0, x1=8.0, D=10.2, h=4.6)
    return loc


def table_edge(s, t0, seed=2303):
    loc = s.location(t0, name='the picnic table edge seen from the lawn', sky='day', ground='grass', seed=seed, fireflies=False)
    loc.add('table_side', x0=-60.0, x1=EDGE, D=7.6, top=TOP, leg_x=EDGE - 2.2)
    loc.add('straw', x0=EDGE - 0.6, h0=TOP + 0.1, x1=EDGE + 9.0, D=8.6)
    loc.add('clover', x=12.0, D=11.0, h=4.6, n=3)
    loc.add('clover', x=-8.0, D=12.0, h=4.0, n=4)
    loc.add('dandelion', x=17.0, D=14.0, h=7.0)
    loc.add('flowers', x=8.0, D=12.6, n=6, w=4.0)
    return loc


def meadow(s, t0, seed=2304, dog=None):
    loc = s.location(t0, name='clover meadow with a giant sleeping dog', sky='day', ground='grass', seed=seed, fireflies=False)
    dog = dog or {}
    loc.add('giant_dog', x=13.0, D=12.4, **dog)
    loc.add('clover', x=-14.0, D=10.4, h=4.2, n=4)
    loc.add('clover', x=-6.0, D=13.6, h=5.0, n=3)
    loc.add('clover', x=3.0, D=12.6, h=3.6, n=3)
    loc.add('clover', x=24.0, D=10.6, h=4.4, n=4, shake=[(TC + 56.0, TC + 66.0)])
    loc.add('dandelion', x=-2.0, D=16.0, h=7.6)
    loc.add('dandelion', x=30.0, D=13.0, h=6.4)
    loc.add('flowers', x=-10.0, D=9.2, n=5, w=3.0)
    return loc


def stream(s, t0, seed=2305):
    loc = s.location(t0, name='the garden stream', sky='day', ground='grass', seed=seed, fireflies=False)
    loc.add('river', D0=10.6, D1=17.0, flow=0.8)
    loc.add('rock', x=-11.0, D=9.4, scale=0.9, moss=True)
    loc.add('rock', x=9.0, D=18.6, scale=1.1)
    loc.add('clover', x=-16.0, D=9.0, h=4.0, n=3)
    loc.add('clover', x=4.0, D=19.6, h=4.4, n=4)
    loc.add('dandelion', x=-6.0, D=20.0, h=6.4)
    loc.add('flowers', x=12.0, D=9.0, n=5, w=3.0)
    return loc


def garden_path(s, t0, seed=2306, sky='day'):
    loc = s.location(t0, name='garden path with flower pots', sky=sky, ground='grass', seed=seed, fireflies=False)
    loc.add('paving', x0=-60.0, x1=60.0, D0=1.0, D1=9.6, sunset=sky == 'sunset')
    loc.add('flower_pot', x=-12.0, D=13.0, plant='flower', sunset=sky == 'sunset')
    loc.add('flower_pot', x=6.0, D=14.6, col=(90, 150, 220), plant='cactus', scale=0.9, sunset=sky == 'sunset')
    loc.add('flower_pot', x=22.0, D=13.4, col=(240, 200, 80), plant='flower', scale=1.1, sunset=sky == 'sunset')
    loc.add('flower_pot', x=40.0, D=14.0, plant='flower', sunset=sky == 'sunset')
    loc.add('clover', x=-26.0, D=11.0, h=4.0, n=3)
    loc.add('rock', x=31.0, D=8.2, scale=0.32, moss=False)
    return loc


def garden_corner(s, t0, seed=2307):
    loc = s.location(t0, name='garden corner by the flower pots', sky='day', ground='grass', seed=seed, fireflies=False)
    loc.add('paving', x0=-60.0, x1=60.0, D0=1.0, D1=7.0)
    loc.add('flower_pot', x=-9.0, D=12.4, col=(210, 110, 70), plant='flower', scale=1.2)
    loc.add('flower_pot', x=11.0, D=13.0, col=(160, 120, 220), plant='flower', scale=1.0)
    loc.add('clover', x=0.0, D=14.6, h=4.6, n=4)
    loc.add('dandelion', x=18.0, D=15.0, h=7.0)
    return loc


def sunset_alley(s, t0, seed=2308):
    loc = s.location(t0, name='flower pot alley at sunset', sky='sunset', ground='grass', seed=seed, fireflies=False)
    loc.add('paving', x0=-60.0, x1=80.0, D0=1.0, D1=9.0, sunset=True)
    for i, (x, c, pl) in enumerate(((-20.0, (210, 110, 70), 'flower'), (-4.0, (90, 150, 220), 'cactus'), (12.0, (240, 200, 80), 'flower'),
                                    (28.0, (160, 120, 220), 'flower'), (44.0, (210, 110, 70), 'cactus'), (60.0, (90, 150, 220), 'flower'))):
        loc.add('flower_pot', x=x, D=12.6 + (i % 2) * 1.6, col=c, plant=pl, scale=0.9 + 0.1 * (i % 3), sunset=True)
    loc.add('dandelion', x=20.0, D=16.0, h=7.0)
    return loc


def city_gate(s, t0, seed=2309, night=False):
    loc = s.location(t0, name='red ant city gate', sky='night' if night else 'sunset', ground='grass', seed=seed, fireflies=False)
    loc.add('paving', x0=-40.0, x1=40.0, D0=1.0, D1=6.6, sunset=not night)
    loc.add('ant_gate', x=0.0, D=11.0, door_r=0.8, night=night, sunset=not night)
    loc.add('flower_pot', x=-15.0, D=13.6, plant='flower', sunset=not night)
    loc.add('flower_pot', x=15.0, D=13.6, col=(90, 150, 220), plant='flower', sunset=not night)
    if night:
        loc.add('firefly_lamps', x0=-9.0, x1=9.0, D=9.6, h=4.8, n=11)
        loc.add('matchbox_stage', x=4.6, D=9.0)
    return loc


def inside_city(s, t0, seed=2310):
    loc = s.location(t0, name='inside red ant city', sky='day', ground='jungle', seed=seed, fireflies=False, far_trees=False)
    loc.add('ant_tunnels', D=13.0)
    loc.add('soil_floor', x0=-60.0, x1=60.0, D0=1.0, D1=13.0)
    loc.add('queen_hall', x=4.0, D=11.0)
    loc.add('firefly_lamps', x0=-10.0, x1=14.0, D=9.4, h=5.2, n=10)
    return loc


# ============================================================================= A: the table top (hook)
LINE_D = 7.6


def part_a(s, Ru, Rb, W, T):
    W1, W2, W3 = W
    t = TA
    table_top(s, t)
    music(s, t, 'cheesetrain')
    s.title_banner(t + 0.4, t + 4.0, 'The Cheese Train', icon='cheese')
    # the line: W1 W2 W3 Ruby Rusty (left -> right), all facing the camera a little to the right
    xs = [-5.6, -4.0, -2.4, -0.8, 0.8]
    line = [W1, W2, W3, Rb, Ru]
    for a, x in zip(line, xs):
        place(a, t, x, LINE_D)
        a.face(t, 0.35)
    F(Ru, t, 'grin', 'wide', 'up')
    F(Rb, t, 'smile', 'open', 'up')
    # pass, pass, pass: 3 cheese cubes travel down the line, Rusty stacks them
    for j in range(3):
        s0 = t + 0.2 + 1.15 * j
        for i in range(4):
            a0 = s0 + 0.32 * i
            s.drop('cheese_cube', a0, a0 + 0.3, (xs[i] + 0.2, LINE_D - 0.05, 1.25), (xs[i + 1] - 0.2, LINE_D - 0.05, 1.25),
                   arc=0.35, scale=1.4)
            line[i].gesture(a0 - 0.05, a0 + 0.35, 'offer', hand='R')
            s.sfx(a0 + 0.3, 'pop', 0.45, -0.4 + 0.2 * i)
        tc = s0 + 1.28
        Ru.gesture(tc - 0.3, tc + 0.4, 'offer', hand='L')
        s.drop('cheese_cube', tc, tc + 0.3, (xs[4] - 0.2, LINE_D - 0.05, 1.25), (1.9 + 0.1 * j, LINE_D - 0.1, 0.36 * j), scale=1.4,
               stay=TFL - tc - 0.3)
        s.sfx(tc + 0.3, 'pop', 0.7, 0.3)
    R(s, t, -6.0, 1.8, 8.0, -0.2, 2.9)
    S(s, t + 2.4, ['rusty'], 'medium', dx=0.4)
    F(Ru, t + 2.6, 'grin', 'open', 'up', 'sparkle', 1.0)
    # Ruby toots her whistle - CHOO-CHOO - everybody hops: the cheese train is running!
    Rb.hold(t + 4.0, t + 6.2, 'toy_whistle', 'R')
    choo(s, Rb, t + 4.2)
    S(s, t + 4.2, ['ruby'], 'close')
    for i, a in enumerate(line):
        a.jump(t + 5.0 + 0.08 * i, 0.4, 0.4)
    s.sfx(t + 5.1, 'tiny_cheer', 0.7)
    # the GIANT cheese comes down the line: W1 lifts it, throws to W3, W3 -> Ruby, Ruby -> Rusty
    music(s, t + 5.9, 'silly', lead='clarinet', drums='chuff')
    carry(s, t + 5.6, t + 6.6, W1, 0, dh=1.15)
    W1.gesture(t + 5.6, t + 6.7, 'hold_up')
    W1.mode(t + 5.6, t + 6.6, 'tremble')
    F(W1, t + 5.6, 'wavy', 'wide', 'up', 'sweat', 1.0)
    R(s, t + 6.0, -6.6, 2.4, 8.0, -0.2, 3.2)
    s.drop('cheese', t + 6.6, t + 7.2, (xs[0], LINE_D - 0.05, 1.3), (xs[2], LINE_D - 0.05, 1.3), arc=0.9, scale=1.5)
    s.sfx(t + 6.6, 'whoosh', 0.6)
    W3.squash(t + 7.2, 0.6, 0.35)
    carry(s, t + 7.2, t + 7.7, W3, 0, dh=1.05)
    W3.gesture(t + 7.2, t + 7.8, 'hold_up')
    s.sfx(t + 7.2, 'thump', 0.6)
    s.drop('cheese', t + 7.7, t + 8.3, (xs[2], LINE_D - 0.05, 1.15), (xs[3], LINE_D - 0.05, 1.4), arc=0.9, scale=1.5)
    Rb.squash(t + 8.3, 0.7, 0.3)
    carry(s, t + 8.3, t + 8.8, Rb, 0, dh=1.3)
    Rb.gesture(t + 8.3, t + 8.9, 'hold_up')
    F(Rb, t + 8.3, 'wavy', 'wide', 'up')
    s.sfx(t + 8.3, 'thump', 0.6)
    S(s, t + 8.0, ['ruby', 'rusty'], 'full')
    s.drop('cheese', t + 8.8, t + 9.4, (xs[3], LINE_D - 0.05, 1.4), (xs[4], LINE_D - 0.08, 0.5), arc=0.9, scale=1.5)
    s.sfx(t + 8.8, 'whoosh', 0.6)
    # ...it lands ON Rusty - squashed flat
    s.prop('cheese', t + 9.4, t + 10.8, xs[4], LINE_D - 0.08, 0.5, scale=1.5)
    Ru.squash(t + 9.4, 0.42, 1.4)
    s.sfx(t + 9.4, 'splat', 0.8)
    s.shake(t + 9.4, 0.4, 0.2)
    F(Ru, t + 9.4, 'wavy', 'dizzy', 'up')
    S(s, t + 9.6, ['rusty'], 'close', dy=-0.15)
    s.crowd_react(t + 9.6, t + 10.8, 'gasp', 'rusty')
    for a in (Rb, W1, W2, W3):
        a.look_at(t + 9.5, t + 12.0, 'rusty')
        F(a, t + 9.6, 'wow', 'wide', 'up')
    # he pops up holding it high - wobble wobble - everybody cheers
    carry(s, t + 10.8, t + 13.0, Ru, 0)
    Ru.gesture(t + 10.8, t + 13.0, 'hold_up')
    Ru.mode(t + 10.8, t + 12.4, 'tremble')
    Ru.jump(t + 10.8, 0.3, 0.35)
    F(Ru, t + 10.9, 'grin', 'wide', 'up', 'sweat', 1.2)
    s.sfx(t + 10.9, 'boing', 0.7)
    s.crowd_react(t + 11.2, t + 12.6, 'cheer', 'rusty')
    s.sfx(t + 11.3, 'tiny_cheer', 0.8)
    S(s, t + 11.0, ['rusty'], 'full')
    # ...and takes a secret NIBBLE (bite 1)
    Ru.face(t + 12.6, -0.6)
    nibble(s, Ru, t + 12.9)
    carry(s, t + 13.0, TFL, Ru, 1)
    Ru.gesture(t + 13.0, TFL, 'hold_up')
    S(s, t + 12.8, ['rusty'], 'close', dy=-0.25)
    Rb.face(t + 13.6, 0.7)
    Rb.gesture(t + 13.8, t + 15.0, 'hips')
    F(Rb, t + 13.8, 'frown', 'open', 'angry', '?', 1.0)
    Ru.face(t + 14.0, -0.4)
    F(Ru, t + 14.0, 'innocent', 'open', 'up', 'sweat', 1.0)
    S(s, t + 13.8, ['ruby', 'rusty'], 'medium')
    # the GOAL: QUEEN'S CHEESE FESTIVAL - TONIGHT!  + the sun is already moving
    Rb.gesture(t + 15.2, t + 16.6, 'point', at=(8.2, 9.4, 2.0))
    F(Rb, t + 15.2, 'grin', 'open', 'up')
    s.sfx(t + 15.6, 'ding', 0.8)
    R(s, t + 15.5, 5.9, 10.5, 9.4, -0.1, 3.6)
    Rb.gesture(t + 17.0, TFL, 'point', at='up')
    F(Ru, t + 17.0, 'grin', 'heart', 'up', 'heart', 1.4)
    S(s, t + 17.0, ['ruby', 'rusty'], 'medium')
    dip(s, TFL)


def part_flash(s, Ru, Rb):
    t = TFL
    flash_gate(s, t)
    music(s, t, 'dreamy', lead='toypiano')
    s.prop('cheese', t, TA2, 0.0, 11.05, 0.0, scale=1.5, var=4)
    place(Ru, t, -0.6, 10.3)
    place(Rb, t, 0.7, 10.35)
    for a in (Ru, Rb):
        a.face(t, 0.0, back=True)
        a.gesture(t, TA2, 'push')
        a.mode(t, TA2, 'tremble')
    s.sfx(t + 0.5, 'creak', 0.7)
    R(s, t, -4.4, 4.4, 10.6, -0.3, 4.2)
    dip(s, TA2)


def part_a2(s, Ru, Rb, W, T):
    W1, W2, W3 = W
    t = TA2
    table_top(s, t, seed=2311)
    music(s, t, 'chase', lead='clarinet', key=2)
    T.place(t, -5.0, 7.8)
    T.go(t, t + 3.2, 1.4, 7.8, 1)
    s.prop('cheese_crumb', t, t + 14.0, 1.9, 7.75, 0.0, scale=2.5)
    S(s, t, ['rusty', 'ruby'], 'full')
    S(s, t + 0.8, ['rusty', 'ruby'], 'full', move=2.4)
    # Rusty steps on a crumb - slip! - the cheese flies and ROLLS away
    Ru.fall(t + 3.3, 1.4)
    s.sfx(t + 3.3, 'slide_up', 0.6)
    F(Ru, t + 3.3, 'wow', 'wide', 'up', '!', 0.8)
    s.drop('cheese', t + 3.3, t + 4.0, (1.4, 7.75, 1.3), (3.6, 7.9, 0.0), arc=0.8, scale=1.5, var=1)
    s.roll('cheese', t + 4.0, t + 8.0, [(3.6, 7.9), (8.6, 8.6), (13.4, 10.4)], scale=1.5, radius=0.5, tumble=(0.9, 0.5), var=1)
    s.sfx(t + 4.0, 'thump', 0.6)
    S(s, t + 3.3, ['rusty'], 'close')
    R(s, t + 4.6, 1.0, 12.0, 9.0, -0.3, 4.4, move=2.0)
    for a in (Rb, W1, W2, W3):
        F(a, t + 4.4, 'wow', 'wide', 'up', '!', 0.8)
    # everybody chases it (zig-zag panic)
    Ru.sprint(t + 5.0, t + 8.4, (4.6, 8.4), (7.6, 7.9), (10.6, 8.8))
    Rb.sprint(t + 5.2, t + 8.6, (5.4, 8.0), (8.4, 8.8), (11.4, 9.2))
    W1.run(t + 5.4, t + 8.8, (3.0, 7.6), (6.0, 8.2), (8.8, 8.0))
    W2.waddle(t + 5.4, t + 8.8, (2.4, 8.3), (6.8, 8.6))
    W3.skip(t + 5.4, t + 8.8, (4.2, 8.0), (7.4, 8.4))
    S(s, t + 6.6, ['rusty', 'ruby'], 'full', move=1.6)
    # BONK - it hits the apple and rolls off to the right, out of sight
    s.roll('cheese', t + 8.0, t + 9.6, [(13.4, 10.4), (16.0, 9.2), (24.0, 8.4)], scale=1.5, radius=0.5, tumble=(0.9, 0.5), var=1)
    s.sfx(t + 8.0, 'bonk', 0.8)
    R(s, t + 8.0, 9.0, 20.0, 11.0, -0.3, 5.6)
    Ru.skip(t + 8.6, t + 9.4, (11.6, 9.0))
    F(Ru, t + 9.4, 'wow', 'wide', 'up', '!', 1.0)
    S(s, t + 9.6, ['rusty'], 'close')
    Rb.hold(t + 10.6, t + 12.2, 'toy_whistle', 'R')
    choo(s, Rb, t + 10.8)
    S(s, t + 10.8, ['ruby'], 'medium')
    for i, a in enumerate((Ru, Rb, W1, W2, W3)):
        x, D, _ = a.world_pos(t + 12.0)
        a.sprint(t + 12.0 + 0.1 * i, TB - 0.1, (x + 9.0, D))
    S(s, t + 12.2, ['rusty', 'ruby'], 'full', move=1.4)


# ============================================================================= B: the table edge + the straw sled
ED = 8.0            # depth of the ants on the table top
SD = 8.6            # depth of the straw


def straw_h(x):
    """height of the straw top surface at x"""
    u = clamp((x - (EDGE - 0.6)) / 9.6)
    return lerp(TOP + 0.1, 0.15, u) + 0.32


def part_b(s, Ru, Rb, W, T):
    W1, W2, W3 = W
    t = TB
    table_edge(s, t)
    music(s, t, 'tension', lead='clarinet')
    # the cheese slides in along the table top and stops right at the edge - teetering
    move(s, 'cheese', t, t + 2.0, [(-9.0, ED, TOP), (EDGE - 0.55, ED, TOP)], scale=1.5, var=1)
    move(s, 'cheese', t + 2.0, t + 4.6, [(EDGE - 0.55, ED, TOP), (EDGE - 0.35, ED, TOP), (EDGE - 0.6, ED, TOP), (EDGE - 0.3, ED, TOP),
                                          (EDGE - 0.5, ED, TOP)], scale=1.5, var=1)
    s.sfx(t + 2.0, 'creak', 0.6)
    R(s, t, -6.0, 6.0, 9.0, TOP - 1.8, TOP + 2.6, move=1.6)
    for i, a in enumerate((Ru, Rb, W1, W2, W3)):
        place(a, t, -12.0 - i * 1.4, ED + 0.05 * i, TOP)
        a.face(t, 0.8)
    Ru.sprint(t + 0.6, t + 3.0, (EDGE - 2.2, ED))
    Rb.run(t + 0.8, t + 3.6, (EDGE - 3.4, ED + 0.1))
    W1.run(t + 1.0, t + 3.8, (EDGE - 4.4, ED - 0.1))
    W2.run(t + 1.1, t + 4.0, (EDGE - 5.2, ED + 0.15))
    W3.run(t + 1.2, t + 4.2, (EDGE - 6.0, ED))
    R(s, t + 2.6, EDGE - 4.6, EDGE + 1.2, 8.6, TOP - 0.6, TOP + 2.2)
    Ru.tiptoe(t + 3.2, t + 4.4, (EDGE - 1.3, ED))
    F(Ru, t + 3.2, 'flat', 'wide', 'up', 'sweat', 1.2)
    Ru.gesture(t + 4.4, t + 4.9, 'reach', at=(EDGE - 0.5, ED, TOP + 0.5))
    # he touches it... it tips over - he grabs it and goes over the edge with it!
    move(s, 'cheese', t + 4.6, t + 4.9, [(EDGE - 0.5, ED, TOP), (EDGE + 0.2, ED - 0.05, TOP - 0.8)], scale=1.5, var=1)
    Ru.slide(t + 4.8, t + 5.2, (EDGE + 0.3, ED - 0.05))
    Ru.rise(t + 4.8, t + 5.2, TOP, TOP - 1.55)
    Ru.no_shadow(t + 4.8, t + 10.7)
    Ru.hold(t + 4.9, t + 10.6, 'cheese', 'L')
    Ru.gesture(t + 5.2, t + 10.6, 'reach', at=(EDGE - 0.1, ED, TOP + 0.2), hand='R')
    F(Ru, t + 5.0, 'wow', 'wide', 'up', '!', 1.0)
    s.sfx(t + 4.9, 'whoosh_down', 0.8)
    R(s, t + 5.0, EDGE - 1.6, EDGE + 2.0, 8.4, TOP - 2.6, TOP + 0.6)
    # Ruby grabs his hand, the workers grab Ruby: ANT CHAIN - pull!
    Rb.sprint(t + 5.0, t + 5.8, (EDGE - 0.75, ED))
    Rb.gesture(t + 5.9, t + 10.6, 'reach', at='rusty')
    Rb.mode(t + 6.0, t + 10.6, 'pull', side=-1)
    F(Rb, t + 6.0, 'wavy', 'wide', 'angry', 'sweat', 1.6)
    for i, a in enumerate((W1, W2, W3)):
        a.sprint(t + 5.2 + 0.2 * i, t + 6.2 + 0.2 * i, (EDGE - 1.6 - 0.85 * i, ED + 0.04 * i))
        a.mode(t + 6.4 + 0.2 * i, t + 10.6, 'pull', side=-1)
        a.gesture(t + 6.4 + 0.2 * i, t + 10.6, 'reach', at=(EDGE, ED, TOP + 0.6))
        F(a, t + 6.4, 'wavy', 'open', 'angry')
    R(s, t + 6.0, EDGE - 5.0, EDGE + 2.0, 9.0, TOP - 2.6, TOP + 1.8)
    s.sfx(t + 6.6, 'stretch', 0.7)
    Ru.rise(t + 7.4, t + 7.7, TOP - 1.55, TOP - 1.85)
    F(Ru, t + 7.5, 'cry', 'wide', 'sad', 'sweat', 1.2)
    s.sfx(t + 7.5, 'slide_down', 0.6)
    R(s, t + 7.6, EDGE - 3.0, EDGE + 1.8, 8.6, TOP - 2.6, TOP + 1.4)
    s.sfx(t + 8.8, 'stretch', 0.8)
    F(Rb, t + 9.0, 'grin', 'wide', 'angry')
    R(s, t + 9.0, EDGE - 2.4, EDGE + 0.4, 8.4, TOP - 0.2, TOP + 1.6)
    # POP! everyone flies back into a pile - the cheese lands on top
    tp = t + 10.6
    s.sfx(tp, 'pop', 1.0)
    s.sfx(tp + 0.1, 'whoosh_up', 0.7)
    Ru.slide(tp, tp + 0.9, (EDGE - 4.2, ED))
    Ru.rise(tp, tp + 0.45, TOP - 1.85, TOP + 1.2)
    Ru.rise(tp + 0.45, tp + 0.9, TOP + 1.2, TOP)
    move(s, 'cheese', tp, tp + 1.2, [(EDGE + 0.2, ED - 0.05, TOP - 1.3), (EDGE - 2.0, ED - 0.05, TOP + 2.2), (EDGE - 4.2, ED - 0.06, TOP + 1.0)],
         scale=1.5, var=1)
    carry(s, tp + 1.2, tp + 4.0, Ru, 1, dh=0.95)
    Ru.squash(tp + 1.2, 0.55, 0.5)
    s.sfx(tp + 1.2, 'boing', 0.7)
    for i, a in enumerate((Rb, W1, W2, W3)):
        x, D, _ = a.world_pos(tp)
        a.slide(tp, tp + 0.5, (x - 1.4, D))
        a.fall(tp + 0.1, 1.6)
    R(s, tp, EDGE - 8.0, EDGE + 1.0, 9.4, TOP - 1.6, TOP + 3.2)
    F(Ru, tp + 1.3, 'wavy', 'dizzy', 'up', 'stars', 1.6)
    for a in (Ru, Rb, W1, W2, W3):
        a.laugh(tp + 2.4, tp + 4.0)
    s.sfx(tp + 2.5, 'giggle', 0.7)
    R(s, tp + 2.4, EDGE - 7.0, EDGE - 1.4, 8.6, TOP - 0.3, TOP + 2.4)
    music(s, tp + 1.0, 'silly', lead='toypiano', drums='chuff', key=3)
    # they peek over the edge... sooo high!
    t2 = tp + 4.4
    Ru.walk(t2, t2 + 1.4, (EDGE - 0.9, ED))
    Rb.walk(t2, t2 + 1.6, (EDGE - 1.8, ED + 0.1))
    W1.walk(t2, t2 + 1.6, (EDGE - 2.7, ED - 0.05))
    W2.walk(t2, t2 + 1.6, (EDGE - 3.5, ED + 0.1))
    W3.walk(t2, t2 + 1.6, (EDGE - 4.3, ED))
    s.prop('cheese', t2, t2 + 7.4, EDGE - 5.6, ED + 0.3, TOP, scale=1.5, var=1)
    for a in (Ru, Rb, W1, W2, W3):
        a.look_at(t2 + 1.8, t2 + 4.4, (EDGE + 3.0, ED, 0.0))
        a.mode(t2 + 2.2, t2 + 4.2, 'tremble')
        F(a, t2 + 2.2, 'wow', 'wide', 'up')
    s.sfx(t2 + 2.2, 'whoosh_down', 0.7)
    R(s, t2 + 1.8, EDGE - 5.0, EDGE + 6.0, 9.6, -0.6, TOP + 2.0)
    # Rusty spots the bendy straw - idea!
    Ru.gesture(t2 + 4.6, t2 + 6.0, 'point', at=(EDGE + 2.0, SD, TOP - 1.4))
    F(Ru, t2 + 4.6, 'grin', 'wide', 'up', 'idea', 1.4)
    s.sfx(t2 + 4.7, 'ding', 0.8)
    R(s, t2 + 4.6, EDGE - 2.4, EDGE + 0.4, 8.4, TOP - 0.2, TOP + 1.6)
    R(s, t2 + 5.8, EDGE - 1.0, EDGE + 10.0, 9.6, -0.4, TOP + 1.4)
    # the cheese goes onto the top of the straw, four ants jump on it - W3 is busy and gets left behind
    t3 = t2 + 7.4
    move(s, 'cheese', t3, t3 + 0.8, [(EDGE - 5.6, ED + 0.3, TOP), (EDGE - 0.5, SD, straw_h(EDGE - 0.5))], scale=1.5, var=1, stay=1.8)
    for a in (Ru, Rb, W1, W2):
        a.gesture(t3, t3 + 0.8, 'push')
    riders = [(Rb, 0.45), (Ru, 0.1), (W1, -0.25), (W2, -0.6)]
    for i, (a, dx) in enumerate(riders):
        x0 = EDGE - 0.5 + dx
        a.leap(t3 + 1.0 + 0.2 * i, t3 + 1.5 + 0.2 * i, (x0, SD - 0.02), 0.6)
        a.rise(t3 + 1.0 + 0.2 * i, t3 + 1.5 + 0.2 * i, TOP, straw_h(x0) + 0.62)
        a.sit(t3 + 1.6 + 0.2 * i, t3 + 12.0)
        a.face(t3 + 1.6, 0.8)
        a.no_shadow(t3 + 1.0, t3 + 12.0)
    W3.walk(t3, t3 + 1.0, (EDGE - 4.4, ED))
    W3.face(t3 + 1.0, -0.4)
    W3.gesture(t3 + 1.0, t3 + 6.0, 'scratch')
    F(W3, t3 + 1.0, 'flat', 'open', 'flat')
    R(s, t3 + 1.0, EDGE - 4.0, EDGE + 2.0, 8.8, TOP - 0.6, TOP + 2.6)
    music(s, t3 + 2.4, 'carnival', lead='toypiano', drums='chuff')
    # WHEEE - the straw sled!
    ts = t3 + 2.6
    te = ts + 5.6
    pts = [(EDGE - 0.5, SD, straw_h(EDGE - 0.5)), (EDGE + 3.0, SD, straw_h(EDGE + 3.0)), (EDGE + 8.8, SD, straw_h(EDGE + 8.8))]
    move(s, 'cheese', ts, ts + 2.2, pts[:2], scale=1.5, var=1)
    move(s, 'cheese', ts + 2.2, te, pts[1:], scale=1.5, var=1)
    move(s, 'cheese', te, te + 0.7, [pts[2], (EDGE + 11.2, SD, 0.0)], scale=1.5, var=1, stay=1.0)
    for a, dx in riders:
        x0 = EDGE - 0.5 + dx
        a.slide(ts, ts + 2.2, (EDGE + 3.0 + dx, SD - 0.02))
        a.rise(ts, ts + 2.2, straw_h(x0) + 0.62, straw_h(EDGE + 3.0 + dx) + 0.62)
        a.slide(ts + 2.2, te, (EDGE + 8.8 + dx, SD - 0.02))
        a.rise(ts + 2.2, te, straw_h(EDGE + 3.0 + dx) + 0.62, straw_h(EDGE + 8.8 + dx) + 0.62)
        F(a, ts + 0.4, 'grin', 'wide', 'up')
        a.gesture(ts + 2.2, te, 'arms_up')
    s.sfx(ts, 'slide_down', 0.9)
    s.sfx(ts + 2.2, 'whoosh', 0.8)
    s.sfx(ts + 2.6, 'tiny_cheer', 0.9)
    S(s, ts, ['rusty', 'ruby'], 'full', move=2.0)
    S(s, ts + 2.4, ['rusty', 'ruby'], 'medium', move=1.2)
    R(s, ts + 4.2, EDGE + 2.0, EDGE + 14.0, 10.0, -0.4, 4.6, move=1.2)
    # crash landing in the grass - everybody tumbles into a pile
    tl = te
    for i, (a, dx) in enumerate(riders):
        a.slide(tl, tl + 0.7, (EDGE + 12.0 + 0.9 * i, SD - 0.3))
        a.rise(tl, tl + 0.35, straw_h(EDGE + 8.8 + dx) + 0.62, 1.4)
        a.rise(tl + 0.35, tl + 0.7, 1.4, 0.0)
        a.fall(tl + 0.7, 1.6)
    s.sfx(tl + 0.7, 'thump', 0.9)
    s.sfx(tl + 0.8, 'boing', 0.6)
    s.shake(tl + 0.7, 0.5, 0.25)
    F(Ru, tl + 0.9, 'wavy', 'dizzy', 'up', 'stars', 1.6)
    F(Rb, tl + 0.9, 'wavy', 'dizzy', 'up', 'stars', 1.6)
    S(s, tl + 0.8, ['rusty', 'ruby'], 'full')
    for a, _ in riders:
        a.laugh(tl + 2.6, tl + 3.8)
    s.sfx(tl + 2.7, 'laugh', 0.6)
    S(s, tl + 2.6, ['rusty'], 'close')
    # Ruby counts: 1, 2, 3... one is missing! W3 is still up there
    music(s, tl + 4.0, 'peekaboo', lead='clarinet')
    tc = tl + 4.2
    Rb.face(tc, -0.5)
    for i, a in enumerate((Ru, W1, W2)):
        Rb.gesture(tc + 0.7 * i, tc + 0.7 * i + 0.6, 'point', at=a)
        s.sfx(tc + 0.7 * i, 'count', 0.7)
    F(Rb, tc + 2.2, 'o', 'wide', 'up', '?', 1.2)
    S(s, tc, ['ruby', 'rusty'], 'medium')
    Rb.look_at(tc + 2.6, tc + 5.0, (EDGE - 1.0, ED, TOP + 1.0))
    Ru.look_at(tc + 2.6, tc + 5.0, (EDGE - 1.0, ED, TOP + 1.0))
    W3.walk(tc, tc + 1.6, (EDGE - 0.9, ED))
    W3.face(tc + 1.6, 0.3)
    W3.gesture(tc + 2.6, tc + 4.6, 'wave_both')
    F(W3, tc + 2.6, 'grin', 'wide', 'up')
    R(s, tc + 2.6, EDGE - 3.0, EDGE + 3.0, 9.0, TOP - 0.6, TOP + 2.4)
    # ...and he belly-slides down the straw all alone - and lands right on Ruby
    tw = tc + 5.0
    xr, Dr, _ = Rb.world_pos(tw)
    W3.leap(tw, tw + 0.5, (EDGE - 0.4, SD - 0.02), 0.5)
    W3.rise(tw, tw + 0.5, TOP, straw_h(EDGE - 0.4) + 0.2)
    W3.slide(tw + 0.5, tw + 3.3, (EDGE + 8.8, SD - 0.02))
    W3.rise(tw + 0.5, tw + 3.3, straw_h(EDGE - 0.4) + 0.2, straw_h(EDGE + 8.8) + 0.2)
    W3.gesture(tw + 0.5, tw + 3.3, 'arms_up')
    W3.no_shadow(tw, tw + 4.2)
    W3.slide(tw + 3.3, tw + 4.0, (xr, Dr - 0.05))
    W3.rise(tw + 3.3, tw + 3.65, straw_h(EDGE + 8.8) + 0.2, 2.2)
    W3.rise(tw + 3.65, tw + 4.0, 2.2, 1.3)
    W3.rise(tw + 4.2, tw + 4.4, 1.3, 0.0)
    W3.slide(tw + 4.2, tw + 4.4, (xr + 0.9, Dr))
    F(W3, tw + 0.6, 'grin', 'wide', 'up')
    s.sfx(tw + 0.5, 'slide_down', 0.8)
    R(s, tw + 0.4, EDGE - 1.0, EDGE + 13.0, 10.0, -0.4, TOP + 1.6, move=2.0)
    Rb.squash(tw + 4.0, 0.55, 0.5)
    s.sfx(tw + 4.0, 'bonk', 0.9)
    F(Rb, tw + 4.1, 'wavy', 'dizzy', 'up', 'stars', 1.4)
    S(s, tw + 4.0, ['ruby'], 'medium')
    for a in (Ru, W1, W2, W3):
        a.laugh(tw + 4.8, tw + 6.0)
    F(Rb, tw + 5.6, 'smirk', 'open', 'flat')
    # off they go - choo-choo!
    tg = tw + 6.4
    s.prop('cheese', te + 1.7, tg + 2.2, EDGE + 11.2, SD, 0.0, scale=1.5, var=1)
    T.form(tg, tg + 1.0, EDGE + 11.2, SD - 0.2)
    Rb.hold(tg, tg + 2.0, 'toy_whistle', 'R')
    choo(s, Rb, tg + 0.2)
    T.go(tg + 2.2, TC - 0.2, EDGE + 22.0, SD - 0.2, 1, how='skip')
    S(s, tg + 0.2, ['ruby', 'rusty'], 'full', move=1.4)
    dip(s, TC)


# ============================================================================= C: clover meadow + the giant sleeping dog
MD = 8.4
NOSE = (9.1, 12.4, 2.3)


def part_c(s, Ru, Rb, W, T, Mi):
    W1, W2, W3 = W
    t = TC
    meadow(s, t, dog=dict(sniff=[(t + 11.0, t + 12.0), (t + 24.0, t + 32.0)], eye=[(t + 32.0, t + 37.0)],
                         tail=[(t + 42.0, t + 58.0)]))
    music(s, t, 'cheesetrain', lead='clarinet', key=-2)
    T.place(t, -15.0, MD)
    T.go(t, t + 7.0, -3.0, MD, 1)
    R(s, t, -18.0, -6.0, 10.4, -0.3, 5.0, move=2.4)
    S(s, t + 2.6, ['rusty', 'ruby'], 'full', move=2.0)
    S(s, t + 5.0, ['rusty'], 'medium', move=1.0)
    # a big shiny black ball... Rusty pokes it - it's WET and it twitches!
    T.go(t + 7.0, t + 8.4, -1.6, MD, 1, lead=False)
    Rb.walk(t + 7.0, t + 8.4, (0.6, MD - 0.1))
    s.prop('cheese', t + 8.4, t + 18.0, -1.6, MD + 0.2, 0.0, scale=1.5, var=1)
    Ru.walk(t + 8.6, t + 10.2, (7.2, 10.4))
    F(Ru, t + 8.6, 'smile', 'wide', 'up', '?', 1.2)
    Ru.gesture(t + 10.2, t + 11.2, 'point', at=NOSE)
    s.sfx(t + 10.6, 'squelch', 0.6)
    S(s, t + 8.8, ['rusty'], 'full', move=1.0)
    R(s, t + 10.2, 5.0, 11.0, 11.0, 0.0, 4.0)
    s.sfx(t + 11.0, 'sniff', 0.8)
    F(Ru, t + 11.2, 'wow', 'wide', 'up', '!', 1.0)
    s.sfx(t + 11.3, 'eek', 0.6)
    Ru.jump(t + 11.3, 0.6, 0.5)
    # REVEAL: it's a GIANT SLEEPING DOG!
    music(s, t + 12.4, 'sneaky', lead='clarinet', drums='chuff')
    R(s, t + 12.6, -4.0, 24.0, 15.0, -0.5, 10.0)
    s.sfx(t + 12.8, 'snore', 0.5)
    for a in (Ru, Rb, W1, W2, W3):
        a.mode(t + 13.0, t + 15.0, 'tremble')
        F(a, t + 13.0, 'wow', 'wide', 'up')
    Ru.sprint(t + 13.4, t + 14.6, (0.2, MD))
    S(s, t + 15.0, ['ruby', 'rusty'], 'medium')
    Rb.gesture(t + 15.2, t + 16.6, 'cover_mouth')
    F(Rb, t + 15.2, 'flat', 'open', 'sly')
    Rb.gesture(t + 16.8, t + 17.8, 'point', at='right')
    # tiptoe past the nose...
    T.form(t + 16.0, t + 17.6, -1.6, MD)
    T.go(t + 18.0, t + 24.0, 5.4, MD, 1, how='tiptoe')
    for a in (Ru, Rb, W1, W2, W3):
        F(a, t + 18.0, 'innocent', 'open', 'up', 'sweat', 1.4)
    R(s, t + 18.0, -4.0, 11.0, 11.0, -0.3, 5.2, move=2.0)
    S(s, t + 21.0, ['rusty', 'ruby'], 'full', move=1.4)
    # SNIFF SNIFF - the cheese floats up to the nose... with Rusty hanging on!
    tsn = t + 24.0
    for k in range(4):
        s.sfx(tsn + 1.2 * k, 'sniff', 0.9)
    move(s, 'cheese', tsn, tsn + 4.0, [(5.4, MD - 0.05, 1.0), (6.6, 9.6, 1.8), (7.6, 10.55, 2.1)], scale=1.5, var=1, stay=4.0)
    Ru.gesture(tsn, tsn + 8.0, 'hold_up')
    Ru.slide(tsn + 0.3, tsn + 4.0, (7.6, 10.5))
    Ru.rise(tsn + 0.3, tsn + 4.0, 0.0, 1.2)
    Ru.no_shadow(tsn, tsn + 8.2)
    F(Ru, tsn + 0.4, 'wow', 'wide', 'up', '!', 1.0)
    s.sfx(tsn + 0.5, 'whoosh_up', 0.6)
    for a in (W2, W3):
        a.gesture(tsn, tsn + 1.0, 'reach', at=(6.6, 9.6, 2.4))
        F(a, tsn, 'wow', 'wide', 'up')
    Rb.sprint(tsn + 1.0, tsn + 2.6, (6.6, 10.2))
    Rb.gesture(tsn + 2.6, tsn + 8.0, 'reach', at='rusty')
    Rb.mode(tsn + 2.8, tsn + 8.0, 'pull', side=-1)
    F(Rb, tsn + 2.8, 'wavy', 'wide', 'angry', 'sweat', 1.6)
    R(s, tsn, 2.0, 12.0, 11.0, -0.3, 5.0)
    S(s, tsn + 2.2, ['rusty'], 'close')
    R(s, tsn + 4.4, 4.0, 12.0, 11.6, -0.3, 4.6)
    S(s, tsn + 6.2, ['rusty', 'ruby'], 'medium')
    # the dog OPENS ONE EYE - statues! (music stops)
    te = t + 32.0
    music(s, te, 'none')
    move(s, 'cheese', te, te + 0.3, [(7.6, 10.55, 2.1), (7.4, 10.6, 0.0)], scale=1.5, var=1)
    s.prop('cheese', te + 0.3, te + 5.0, 7.4, 10.6, 0.0, scale=1.5, var=1)
    Ru.rise(te, te + 0.3, 1.2, 0.0)
    Ru.squash(te + 0.3, 0.7, 0.3)
    s.sfx(te + 0.3, 'thump', 0.6)
    R(s, te + 0.4, 10.4, 14.6, 12.4, 1.6, 4.8)
    s.sfx(te + 0.6, 'ooh', 0.5)
    poses = [(Ru, 'arms_up'), (Rb, 'hips'), (W1, 'point'), (W2, 'cover_eyes'), (W3, 'think')]
    for a, gname in poses:
        kw = {'at': 'up'} if gname == 'point' else {}
        a.gesture(te + 1.6, te + 5.0, gname, **kw)
        F(a, te + 1.6, 'flat', 'wide', 'up')
    s.sfx(te + 1.6, 'tick', 0.6)
    s.sfx(te + 2.6, 'tick', 0.6)
    S(s, te + 1.8, ['rusty', 'ruby'], 'medium')
    R(s, te + 3.4, 10.4, 14.6, 12.4, 1.6, 4.8)
    S(s, te + 4.4, ['rusty'], 'close')
    # the eye closes... a huge SIGH blows them back into the clover
    th = t + 37.0
    music(s, th, 'silly', lead='bassoon', drums='chuff', key=-3)
    s.sfx(th, 'wind', 0.8)
    s.sfx(th + 0.1, 'whoosh', 0.7)
    move(s, 'cheese', th, th + 1.0, [(7.4, 10.6, 0.0), (3.0, 9.4, 0.8), (1.2, 9.0, 0.0)], scale=1.5, var=1)
    s.prop('cheese', th + 1.0, th + 7.4, 1.2, 9.0, 0.0, scale=1.5, var=1)
    for i, a in enumerate((Ru, Rb, W1, W2, W3)):
        x, D, _ = a.world_pos(th)
        a.slide(th, th + 1.0, (x - 3.6, D - 0.6))
        a.fall(th + 0.9, 1.4)
        F(a, th + 0.2, 'wow', 'wide', 'up')
    R(s, th, -2.0, 12.0, 11.0, -0.3, 5.0)
    for a in (Ru, Rb, W1, W2, W3):
        a.laugh(th + 3.0, th + 4.4)
    s.sfx(th + 3.1, 'giggle', 0.7)
    S(s, th + 2.8, ['rusty', 'ruby'], 'medium')
    # THUMP THUMP - the dog's tail beats the ground: the ants bounce along to the beat
    tt_ = t + 42.0
    music(s, tt_, 'funky', lead='toypiano', drums='chuff')
    T.form(tt_ + 0.6, tt_ + 2.2, 2.2, MD - 0.4)
    for k in range(5):
        s.sfx(tt_ + 3.0 * k, 'tailthump', 0.9)
        s.shake(tt_ + 3.0 * k, 0.35, 0.8)
    T.go(tt_ + 2.4, tt_ + 8.0, 9.6, MD - 0.4, 1, how='hop')
    nibble(s, Ru, tt_ + 8.1)
    T.go(tt_ + 8.0, tt_ + 14.0, 19.0, MD - 0.4, 2, how='hop')
    R(s, tt_, 0.0, 26.0, 16.0, -0.5, 9.0)
    S(s, tt_ + 2.6, ['rusty', 'ruby'], 'full')
    S(s, tt_ + 6.0, ['rusty'], 'medium', move=0.8)
    S(s, tt_ + 8.2, ['rusty'], 'close', move=1.0)
    S(s, tt_ + 10.6, ['rusty', 'ruby'], 'full', move=1.6)
    # MILO the mouse peeks out from behind a clover - he wants that cheese!
    tm = t + 56.0
    music(s, tm, 'sneaky', lead='toypiano', key=3)
    Mi.grow(0, 0.01, 2.2, 2.2)
    place(Mi, tm, 26.4, 12.4)
    Mi.hide(0, tm + 1.2)
    Mi.walk(tm + 1.2, tm + 2.4, (25.0, 11.8))
    Mi.face(tm + 2.4, -0.6)
    F(Mi, tm + 2.4, 'tongue', 'heart', 'up', 'heart', 1.6)
    s.sfx(tm + 2.6, 'squeak', 0.8)
    Mi.gesture(tm + 4.2, tm + 6.0, 'tummy')
    F(Mi, tm + 4.2, 'grin', 'wide', 'sly')
    s.sfx(tm + 4.4, 'slurp', 0.6)
    T.go(tm, tm + 4.0, 22.0, MD - 0.4, 2, how='skip')
    R(s, tm + 1.2, 14.0, 30.0, 13.0, -0.4, 6.6)
    S(s, tm + 3.4, ['milo'], 'medium')
    Mi.walk(tm + 6.4, tm + 7.6, (26.6, 13.0))
    Mi.hide(tm + 7.6, TE)
    T.go(tm + 4.0, tm + 8.0, 24.0, MD - 0.4, 2, how='walk')
    S(s, tm + 6.6, ['rusty', 'ruby'], 'full')
    # Ruby looks at the sun - hurry! choo-choo
    tsun = t + 66.0
    Rb.look_at(tsun, tsun + 2.0, (30.0, 40.0, 30.0))
    Rb.gesture(tsun + 0.2, tsun + 1.8, 'point', at='up')
    F(Rb, tsun, 'o', 'wide', 'up', '!', 1.2)
    S(s, tsun, ['ruby'], 'medium', dy=0.4)
    Rb.hold(tsun + 2.2, tsun + 4.0, 'toy_whistle', 'R')
    choo(s, Rb, tsun + 2.4)
    s.prop('cheese', tm + 8.0, tsun + 4.0, 24.0, MD - 0.25, 0.0, scale=1.5, var=2)
    T.go(tsun + 4.0, TD - 0.4, 36.0, MD - 0.4, 2, how='skip')
    S(s, tsun + 4.0, ['rusty', 'ruby'], 'full', move=1.6)
    dip(s, TD)


# ============================================================================= D: the stream - bottle cap boat
FB = 17.8           # far bank depth
NB = 9.2            # near bank depth


def part_d(s, Ru, Rb, W, T):
    W1, W2, W3 = W
    t = TD
    stream(s, t)
    music(s, t, 'calypso', lead='clarinet', drums='chuff')
    T.place(t, -12.0, FB)
    T.go(t, t + 5.0, -2.0, FB, 2)
    S(s, t, ['rusty', 'ruby'], 'full', move=2.0)
    s.prop('cheese', t + 5.0, t + 15.0, -2.0, FB + 0.2, 0.0, scale=1.5, var=2)
    # Rusty runs to the water - skid stop! arms windmilling at the edge
    Ru.sprint(t + 5.2, t + 6.4, (0.6, 17.25))
    Ru.gesture(t + 6.4, t + 8.0, 'flap')
    Ru.mode(t + 6.4, t + 8.0, 'tremble')
    F(Ru, t + 6.4, 'wow', 'wide', 'up', 'sweat', 1.2)
    s.sfx(t + 6.4, 'brake', 0.5)
    S(s, t + 6.0, ['rusty'], 'medium')
    R(s, t + 8.0, -6.0, 8.0, 17.0, -0.3, 4.0)
    Rb.gesture(t + 8.4, t + 10.4, 'think')
    F(Rb, t + 8.4, 'flat', 'open', 'sad', '?', 1.2)
    S(s, t + 9.2, ['ruby'], 'close')
    # a red BOTTLE CAP at the bank - idea!
    s.float_item('bottlecap_boat', t, t + 17.0, (3.4, 16.5), (3.45, 16.5), scale=1.3, bob=0.03, rock=0.04)
    s.float_item('bottlecap_boat', t, t + 17.0, (3.4, 16.2), (3.45, 16.2), scale=1.3, bob=0.03, rock=0.04, var=1)
    Ru.gesture(t + 11.0, t + 12.6, 'point', at=(3.4, 16.5, 0.3))
    F(Ru, t + 11.0, 'grin', 'wide', 'up', 'idea', 1.4)
    s.sfx(t + 11.1, 'ding', 0.8)
    S(s, t + 11.0, ['rusty'], 'close')
    R(s, t + 12.4, 0.0, 7.0, 16.6, -0.3, 3.2)
    # load the cheese, jump in one by one
    move(s, 'cheese', t + 15.0, t + 15.8, [(-2.0, FB + 0.2, 0.0), (4.3, 16.65, 0.4)], scale=1.2, var=2, stay=1.2)
    for a in (Rb, W1, W2):
        a.gesture(t + 14.4, t + 15.8, 'push')
    seats = [(Ru, 2.5), (Rb, 3.2), (W1, 1.9), (W2, 3.9), (W3, 2.85)]
    for i, (a, x) in enumerate(seats):
        a.walk(t + 13.0, t + 14.6, (x, 17.4))
        a.leap(t + 15.4 + 0.3 * i, t + 15.9 + 0.3 * i, (x, 16.55 - 0.06 * (i % 2)), 0.6)
        a.rise(t + 15.4 + 0.3 * i, t + 15.9 + 0.3 * i, 0.0, 0.42)
        a.ok_water = getattr(a, 'ok_water', []) + [(t + 15.4, t + 42.6)]
        a.no_shadow(t + 15.4, t + 42.6)
        s.sfx(t + 15.9 + 0.3 * i, 'boing', 0.4)
    S(s, t + 15.4, ['rusty', 'ruby'], 'full')
    # the crossing (slow) - drifting with the current
    t0, t1, t2 = t + 17.0, t + 35.0, t + 41.6
    A, B, C = (3.4, 16.5), (7.2, 13.6), (10.4, 11.0)

    def boat(ta, tb, p, q):
        s.float_item('bottlecap_boat', ta, tb, p, q, scale=1.3, bob=0.03, rock=0.05)
        s.float_item('bottlecap_boat', ta, tb, (p[0], p[1] - 0.3), (q[0], q[1] - 0.3), scale=1.3, bob=0.03, rock=0.05, var=1)
        s.float_item('cheese', ta, tb, (p[0] + 0.9, p[1] + 0.15), (q[0] + 0.9, q[1] + 0.15), scale=1.2, h=0.4, bob=0.03, rock=0.0, var=2 if ta < t + 32.0 else 3)
        for i, (a, x) in enumerate(seats):
            dx, dD = x - 3.4, -0.06 * (i % 2) + 0.05
            a.slide(ta, tb, (q[0] + dx, q[1] + dD))
    boat(t0, t1, A, B)
    boat(t1, t2, B, C)
    for a, _ in seats:
        a.face(t0, 0.5)
    S(s, t0, ['rusty', 'ruby'], 'full', move=2.0)
    # Rusty paddles with a matchstick... SPLASH, right into Ruby's face
    Ru.hold(t0 + 2.0, t0 + 8.0, 'matchstick', 'R')
    Ru.gesture(t0 + 2.4, t0 + 5.0, 'drum')
    for k in range(3):
        s.sfx(t0 + 2.6 + 0.8 * k, 'splash', 0.5)
    s.on_actor('splash', t0 + 4.4, t0 + 5.4, Rb, dh=1.25, scale=1.2)
    F(Rb, t0 + 4.6, 'frown', 'closed', 'angry')
    Rb.shiver(t0 + 5.0, t0 + 6.4)
    F(Rb, t0 + 5.6, 'frown', 'open', 'angry', 'anger', 1.2)
    F(Ru, t0 + 5.0, 'innocent', 'open', 'up', 'sweat', 1.2)
    S(s, t0 + 2.4, ['rusty'], 'medium')
    S(s, t0 + 4.4, ['ruby'], 'close')
    S(s, t0 + 6.0, ['rusty', 'ruby'], 'medium')
    # Ruby takes the paddle and rows SO hard... the boat spins round and round
    music(s, t0 + 8.0, 'shanty', lead='toypiano')
    Rb.hold(t0 + 8.0, t0 + 14.0, 'matchstick', 'R')
    Rb.gesture(t0 + 8.4, t0 + 13.0, 'drum')
    F(Rb, t0 + 8.4, 'grin', 'wide', 'angry')
    for a, _ in seats:
        a.spin(t0 + 9.6, t0 + 12.6, 2)
    s.sfx(t0 + 9.6, 'whoosh', 0.6)
    s.sfx(t0 + 11.0, 'whoosh', 0.6)
    for a, _ in seats:
        F(a, t0 + 12.8, 'wavy', 'dizzy', 'up', 'stars', 1.6)
    S(s, t0 + 9.4, ['rusty', 'ruby'], 'full')
    S(s, t0 + 12.8, ['rusty'], 'close')
    # dizzy Rusty... nibble (bite 3)
    nibble(s, Ru, t0 + 15.0)
    S(s, t0 + 14.8, ['rusty'], 'close', dy=-0.2)
    # a GUST fills the leaf sail - ZOOM to the other bank
    music(s, t1, 'heroic', lead='clarinet', drums='chuff')
    s.sfx(t1, 'wind', 0.9)
    s.sfx(t1 + 0.3, 'whoosh', 0.8)
    for a, _ in seats:
        a.gesture(t1 + 0.2, t2, 'arms_up')
        F(a, t1 + 0.2, 'grin', 'wide', 'up')
    s.sfx(t1 + 1.0, 'tiny_cheer', 0.8)
    R(s, t1, 2.0, 14.0, 13.0, -0.3, 4.4, move=4.0)
    S(s, t1 + 3.6, ['rusty', 'ruby'], 'medium', move=1.0)
    # BUMP - everybody flies out onto the near bank
    s.sfx(t2, 'bonk', 0.9)
    s.float_item('bottlecap_boat', t2, TE, C, (C[0] + 0.3, C[1]), scale=1.3, bob=0.03, rock=0.05)
    s.float_item('bottlecap_boat', t2, TE, (C[0], C[1] - 0.3), (C[0] + 0.3, C[1] - 0.3), scale=1.3, bob=0.03, rock=0.05, var=1)
    move(s, 'cheese', t2, t2 + 0.9, [(C[0] + 0.9, C[1] + 0.15, 0.4), (11.6, 9.6, 2.0), (12.4, NB + 0.3, 0.0)], scale=1.5, var=3)
    for i, (a, x) in enumerate(seats):
        a.leap(t2 + 0.05 * i, t2 + 0.8 + 0.05 * i, (8.2 + 1.1 * i, NB - 0.2 * (i % 2)), 1.6)
        a.rise(t2 + 0.05 * i, t2 + 0.8 + 0.05 * i, 0.42, 0.0)
        a.fall(t2 + 0.85 + 0.05 * i, 1.4)
    s.sfx(t2 + 0.85, 'thump', 0.8)
    R(s, t2, 5.0, 16.0, 10.6, -0.3, 4.6)
    # shake off the water, laugh, count: all five!
    tw = t2 + 3.0
    for a, _ in seats:
        a.shiver(tw, tw + 1.4)
    s.sfx(tw, 'drip', 0.6)
    S(s, tw, ['rusty', 'ruby'], 'medium')
    for a, _ in seats:
        a.laugh(tw + 1.6, tw + 2.8)
    Rb.face(tw + 3.4, -0.4)
    for i, (a, _) in enumerate(seats[:0] + [(W1, 0), (Ru, 0), (W3, 0), (W2, 0)]):
        Rb.gesture(tw + 3.4 + 0.6 * i, tw + 3.9 + 0.6 * i, 'point', at=a)
        s.sfx(tw + 3.4 + 0.6 * i, 'count', 0.7)
    Rb.gesture(tw + 6.0, tw + 7.4, 'thumbs_up')
    F(Rb, tw + 6.0, 'grin', 'open', 'up', 'sparkle', 1.0)
    S(s, tw + 3.4, ['ruby'], 'medium')
    s.prop('cheese', t2 + 0.9, tw + 9.0, 12.4, NB + 0.3, 0.0, scale=1.5, var=3)
    T.form(tw + 7.4, tw + 9.0, 12.4, NB)
    Rb.hold(tw + 9.0, tw + 10.6, 'toy_whistle', 'R')
    choo(s, Rb, tw + 9.1)
    T.go(tw + 10.0, TE - 0.4, 24.0, NB, 3, how='skip')
    S(s, tw + 9.0, ['ruby'], 'medium')
    S(s, tw + 11.0, ['rusty', 'ruby'], 'full', move=1.6)
    R(s, tw + 15.0, 14.0, 30.0, 12.0, -0.4, 5.0, move=2.0)
    S(s, tw + 18.0, ['rusty'], 'medium', move=1.0)
    dip(s, TE)


# ============================================================================= E: garden path - rest, skateboard, Milo gets stuck
PD = 7.0
SK = (6.0, 7.6)


def part_e(s, Ru, Rb, W, T, Mi):
    W1, W2, W3 = W
    t = TE
    garden_path(s, t)
    music(s, t, 'sleepy', lead='toypiano')
    T.place(t, -18.0, PD)
    T.go(t, t + 9.0, -4.0, PD, 3, how='waddle')
    for a in (Ru, Rb, W1, W2, W3):
        F(a, t + 1.0, 'tongue', 'open', 'sad', 'sweat', 1.6)
    S(s, t, ['rusty', 'ruby'], 'full', move=2.4)
    S(s, t + 3.0, ['rusty'], 'medium', move=1.6)
    R(s, t + 6.0, -14.0, 2.0, 9.6, -0.3, 4.4, move=1.6)
    # put it down and rest (calm moment - mid SUBSCRIBE)
    s.prop('cheese', t + 9.0, t + 24.0, -4.0, PD + 0.3, 0.0, scale=1.5, var=3)
    spots = [(Ru, -4.0, PD - 0.9), (Rb, -2.2, PD - 0.4), (W1, -5.8, PD - 0.4), (W2, -3.0, PD - 1.4), (W3, -5.0, PD - 1.4)]
    for a, x, D in spots:
        a.walk(t + 9.2, t + 10.4, (x, D))
        a.face(t + 10.4, 0.0)
        a.sit(t + 10.6, t + 20.0)
        F(a, t + 10.6, 'smile', 'open', 'sad')
    s.sfx(t + 10.8, 'aww', 0.5)
    S(s, t + 9.4, ['rusty', 'ruby'], 'full')
    R(s, t + 12.0, -8.6, 4.6, 8.6, -0.3, 3.6)
    s.subscribe(t + 13.0, 'rusty')
    F(Ru, t + 15.0, 'smile', 'open', 'up')
    S(s, t + 16.6, ['rusty'], 'medium', dx=-0.6)
    # a SKATEBOARD! idea
    music(s, t + 20.0, 'chase', lead='toypiano', drums='chuff', key=-1)
    s.prop('skateboard', t, t + 28.0, SK[0], SK[1], 0.0, scale=3.0)
    Ru.look_at(t + 19.6, t + 21.0, (SK[0], SK[1], 0.3))
    Ru.gesture(t + 20.0, t + 21.4, 'point', at=(SK[0], SK[1], 0.3))
    F(Ru, t + 20.0, 'grin', 'wide', 'up', 'idea', 1.4)
    s.sfx(t + 20.1, 'ding', 0.8)
    S(s, t + 20.0, ['rusty'], 'close')
    R(s, t + 21.4, -2.0, 10.0, 9.0, -0.3, 3.6)
    for a, x, D in spots:
        a.jump(t + 21.6, 0.4, 0.4)
    # push the cheese onto the board, everybody jumps on - Rusty on TOP of the cheese
    move(s, 'cheese', t + 24.0, t + 27.0, [(-4.0, PD + 0.3, 0.0), (SK[0], SK[1] + 0.05, 0.45)], scale=1.5, var=3)
    for a, x, D in spots[1:4]:
        a.walk(t + 22.4, t + 24.0, (-5.4 + (x + 5.0) * 0.4, PD + 0.1))
        a.walk(t + 24.0, t + 27.0, (SK[0] - 1.4 + (x + 5.0) * 0.3, PD + 0.1))
        a.gesture(t + 24.0, t + 27.0, 'push')
    Ru.walk(t + 22.4, t + 27.0, (SK[0] - 2.0, PD))
    W3.walk(t + 22.4, t + 27.0, (SK[0] - 2.6, PD - 0.3))
    s.sfx(t + 24.2, 'stretch', 0.6)
    S(s, t + 24.0, ['rusty', 'ruby'], 'full')
    riders = [(Rb, 1.05, 0.48), (W1, -1.05, 0.48), (W2, -0.65, 0.48), (W3, 0.7, 0.48), (Ru, -0.1, 1.5)]
    for i, (a, dx, h) in enumerate(riders):
        a.leap(t + 27.2 + 0.15 * i, t + 27.8 + 0.15 * i, (SK[0] + dx, SK[1] - 0.04), 0.5 + h * 0.5)
        a.rise(t + 27.2 + 0.15 * i, t + 27.8 + 0.15 * i, 0.0, h)
        a.no_shadow(t + 27.2, t + 44.2)
    S(s, t + 27.2, ['rusty', 'ruby'], 'full')
    # the ride!
    tr0, tr1 = t + 28.4, t + 44.0
    X1 = 29.4
    move(s, 'skateboard', t + 28.0, tr0, [(SK[0], SK[1], 0.0), (SK[0], SK[1], 0.0)], scale=3.0)
    move(s, 'skateboard', tr0, tr1, [(SK[0], SK[1], 0.0), (X1, SK[1], 0.0)], scale=3.0, stay=TF - tr1)
    move(s, 'cheese', tr0, tr1, [(SK[0], SK[1] + 0.05, 0.45), (X1, SK[1] + 0.05, 0.45)], scale=1.5, var=3)
    for a, dx, h in riders:
        a.ride(tr0, tr1, (X1 + dx, SK[1] - 0.04))
        F(a, tr0 + 0.4, 'grin', 'wide', 'up')
    Ru.sit(tr0, tr1)
    Rb.hold(tr0 + 3.0, tr0 + 5.0, 'toy_whistle', 'R')
    choo(s, Rb, tr0 + 3.2)
    for k in range(5):
        s.sfx(tr0 + 3.0 * k, 'skate', 0.8)
    s.sfx(tr0 + 0.5, 'whoosh', 0.7)
    s.sfx(tr0 + 1.2, 'tiny_cheer', 0.9)
    for tb in (tr0 + 6.0, tr0 + 9.6):
        for a, dx, h in riders:
            a.jump(tb, 0.35, 0.35)
        s.sfx(tb, 'boing', 0.5)
    R(s, tr0, 2.0, 14.0, 9.6, -0.3, 4.0, move=6.0)
    S(s, tr0 + 2.6, ['rusty'], 'close', move=1.0)
    S(s, tr0 + 3.2, ['ruby'], 'medium', move=1.0)
    S(s, tr0 + 5.6, ['rusty', 'ruby'], 'full', move=2.0)
    S(s, tr0 + 9.0, ['rusty'], 'medium', move=1.0)
    R(s, tr0 + 11.4, 14.0, 34.0, 11.0, -0.3, 5.0, move=3.0)
    # Milo tiptoes onto the path from behind the flower pot - he wants the cheese
    place(Mi, t, 41.0, 12.0)
    Mi.hide(t, t + 38.0)
    Mi.tiptoe(t + 38.0, t + 43.6, (36.2, 8.6))
    Mi.face(t + 43.6, -0.7)
    F(Mi, t + 38.2, 'tongue', 'heart', 'sly')
    Mi.gesture(t + 42.0, t + 45.6, 'reach', at=(31.0, 8.0, 1.0))
    # a pebble! the board stops - BONK - the cheese flies... right onto MILO's head
    s.sfx(tr1, 'bonk', 0.9)
    s.shake(tr1, 0.4, 0.25)
    for i, (a, dx, h) in enumerate(riders):
        a.leap(tr1, tr1 + 0.8 + 0.05 * i, (X1 + 2.2 + 0.7 * i, PD - 0.2 + 0.25 * (i % 2)), 1.2 + h * 0.4)
        a.rise(tr1, tr1 + 0.8 + 0.05 * i, h, 0.0)
        a.fall(tr1 + 0.85 + 0.05 * i, 1.4)
        F(a, tr1, 'wow', 'wide', 'up')
    move(s, 'cheese', tr1, tr1 + 1.6, [(X1, SK[1] + 0.05, 0.45), (33.0, 8.2, 3.8), (36.2, 8.55, 2.3)], scale=1.5, var=3)
    s.sfx(tr1 + 0.2, 'whoosh_up', 0.7)
    R(s, tr1, 26.0, 40.0, 11.0, -0.9, 5.0)
    tc = tr1 + 1.6
    s.on_actor('cheese_ring', tc, TF + 22.0, Mi, dh=2.27, scale=1.35, dD=-0.06)
    s.sfx(tc, 'splat', 0.9)
    s.sfx(tc + 0.2, 'squeak', 0.9)
    Mi.squash(tc, 0.8, 0.3)
    F(Mi, tc + 0.1, 'wow', 'wide', 'up', '!', 1.0)
    S(s, tc + 0.3, ['milo'], 'medium', dy=0.3)
    for a, dx, h in riders:
        a.look_at(tc, tc + 4.0, 'milo')
        F(a, tc + 1.2, 'wow', 'wide', 'up')
    s.sfx(tc + 1.4, 'ooh', 0.5)
    R(s, tc + 2.0, 28.0, 40.0, 10.6, -0.3, 5.4)
    # Milo can't see - he stumbles, BONKS the flower pot, runs around in circles
    music(s, tc + 3.0, 'snowfight', lead='clarinet', drums='chuff')
    Mi.sprint(tc + 3.0, tc + 5.6, (37.6, 9.6), (38.6, 11.2))
    Mi.gesture(tc + 3.0, tc + 9.8, 'flap')
    s.sfx(tc + 5.6, 'bonk', 1.0)
    Mi.squash(tc + 5.6, 0.75, 0.3)
    F(Mi, tc + 5.7, 'wavy', 'dizzy', 'up', 'stars', 1.6)
    S(s, tc + 5.4, ['milo'], 'full')
    Mi.sprint(tc + 7.0, tc + 12.0, (34.0, 9.0), (31.0, 10.6), (28.0, 8.6), (25.0, 10.0))
    for i, a in enumerate((Ru, Rb, W1, W2, W3)):
        x, D, _ = a.world_pos(tc + 6.0)
        a.sprint(tc + 7.8 + 0.15 * i, tc + 12.4, (27.0 + 0.9 * i, D))
        a.gesture(tc + 7.8, tc + 12.4, 'stop')
    S(s, tc + 7.2, ['milo'], 'full', move=1.6)
    R(s, tc + 9.6, 20.0, 40.0, 12.6, -0.3, 6.0, move=2.0)
    S(s, tc + 12.0, ['rusty', 'ruby'], 'full')
    dip(s, TF)


# ============================================================================= F: garden corner - rescue, friends
MX, MD2 = 2.6, 9.6


def part_f(s, Ru, Rb, W, T, Mi):
    W1, W2, W3 = W
    t = TF
    garden_corner(s, t)
    music(s, t, 'sad', lead='clarinet')
    place(Mi, t, MX, MD2)
    Mi.face(t, -0.3)
    Mi.sit(t, t + 24.0)
    Mi.cry(t + 0.4, t + 6.0)
    s.sfx(t + 0.6, 'aww', 0.6)
    S(s, t, ['milo'], 'medium')
    xs = [(Ru, -2.4, 7.8), (Rb, -1.2, 7.6), (W1, -4.6, 7.6), (W2, -3.6, 8.2), (W3, -5.6, 8.1)]
    for i, (a, x, D) in enumerate(xs):
        place(a, t, x - 9.0, D)
        a.sprint(t + 1.0 + 0.15 * i, t + 3.4 + 0.15 * i, (x, D))
        a.face(t + 3.6, 0.6)
    R(s, t + 2.6, -7.0, 6.0, 10.6, -0.3, 5.4)
    # Ruby: hmph, he wanted OUR cheese! Rusty: but he's crying... please?
    Rb.gesture(t + 5.0, t + 7.6, 'hips')
    F(Rb, t + 5.0, 'frown', 'open', 'angry', 'anger', 1.2)
    S(s, t + 5.0, ['ruby'], 'medium')
    F(Ru, t + 6.6, 'frown', 'open', 'sad')
    Ru.look_at(t + 6.6, t + 8.0, 'milo')
    Ru.face(t + 8.0, 0.6)
    Ru.gesture(t + 8.2, t + 9.8, 'point', at='milo')
    F(Ru, t + 8.2, 'innocent', 'wide', 'sad', 'heart', 1.2)
    S(s, t + 7.8, ['rusty'], 'close')
    F(Rb, t + 10.0, 'smile', 'open', 'sad')
    Rb.nod(t + 10.2, t + 11.4)
    S(s, t + 10.0, ['ruby', 'rusty'], 'medium')
    # climb up and PULL - ant chain on Milo's knees
    music(s, t + 12.0, 'tension', lead='clarinet', drums='chuff')
    hx = MX
    for i, (a, dx) in enumerate(((Ru, -0.55), (W1, 0.55))):
        a.leap(t + 12.0 + 0.4 * i, t + 12.7 + 0.4 * i, (hx + dx, MD2 - 0.35), 1.6)
        attach(a, t + 12.7 + 0.4 * i, t + 22.0, Mi, dx=dx, dD=-0.35, h=0.95, sit=False)
        a.gesture(t + 13.0, t + 22.0, 'hold_up')
        F(a, t + 13.4, 'wavy', 'wide', 'angry', 'sweat', 1.6)
    for i, a in enumerate((Rb, W2, W3)):
        a.walk(t + 12.0, t + 13.4, (hx - 1.4 - 0.8 * i, MD2 - 0.7 - 0.1 * i))
        a.mode(t + 13.8, t + 22.0, 'pull', side=-1)
        a.gesture(t + 13.8, t + 22.0, 'reach', at='milo')
    F(Mi, t + 13.0, 'wavy', 'wide', 'up', 'sweat', 1.4)
    s.sfx(t + 14.0, 'stretch', 0.8)
    R(s, t + 12.4, -3.0, 6.0, 10.6, -0.3, 5.2)
    S(s, t + 15.0, ['milo'], 'medium')
    s.sfx(t + 17.0, 'stretch', 0.9)
    S(s, t + 17.4, ['ruby'], 'close')
    S(s, t + 19.0, ['milo', 'rusty'], 'medium')
    # POP!
    tp = t + 22.0
    s.sfx(tp, 'pop', 1.0)
    s.spin_drop('cheese', tp, tp + 1.2, (MX, MD2 - 0.1, 2.0), (-1.6, 8.6, 0.0), arc=2.4, scale=1.5, turns=1.5, var=3, stay=9.2)
    s.sfx(tp + 1.2, 'thump', 0.8)
    for i, (a, dx) in enumerate(((Ru, -0.55), (W1, 0.55))):
        x, D, h = a.world_pos(tp - 0.05)
        a.teleport(tp, x, D)
        a.rise(tp, tp + 0.01, h, h)
        a.slide(tp, tp + 0.8, (x - 2.0 - i, D - 0.6))
        a.rise(tp, tp + 0.8, h, 0.0)
        a.fall(tp + 0.8, 1.4)
    for a in (Rb, W2, W3):
        a.fall(tp + 0.1, 1.4)
    Mi.fall(tp + 0.1, 1.2)
    R(s, tp, -5.0, 6.0, 10.6, -0.3, 5.2)
    # free! Milo hugs Rusty
    music(s, tp + 2.6, 'bossa', lead='toypiano')
    F(Mi, tp + 2.0, 'grin', 'wide', 'up', 'sparkle', 1.4)
    S(s, tp + 2.0, ['milo'], 'medium')
    Ru.walk(tp + 2.6, tp + 3.8, (MX - 0.9, MD2 - 0.5))
    Ru.face(tp + 3.8, 0.4)
    Mi.gesture(tp + 4.0, tp + 6.0, 'hug')
    Ru.squash(tp + 4.2, 0.75, 1.2)
    F(Mi, tp + 4.0, 'grin', 'heart', 'up', 'heart', 1.6)
    F(Ru, tp + 4.2, 'wow', 'wide', 'up', 'sweat', 1.0)
    s.sfx(tp + 4.2, 'aww', 0.7)
    S(s, tp + 4.0, ['milo', 'rusty'], 'medium')
    for a in (Rb, W1, W2, W3):
        a.laugh(tp + 5.0, tp + 6.4)
    # tummy rumble... Rusty shares a piece of the cheese (bite 4)
    tt_ = tp + 7.0
    Mi.gesture(tt_, tt_ + 1.8, 'tummy')
    s.sfx(tt_ + 0.1, 'rumble', 0.7)
    F(Mi, tt_, 'frown', 'wide', 'sad')
    S(s, tt_, ['milo'], 'medium')
    Ru.walk(tt_ + 1.6, tt_ + 3.0, (-1.0, 8.4))
    Ru.gesture(tt_ + 3.0, tt_ + 3.8, 'reach', at=(-1.6, 8.6, 0.6))
    s.sfx(tt_ + 3.4, 'crunch', 0.6)
    s.prop('cheese', tp + 10.4, tp + 21.0, -1.6, 8.6, 0.0, scale=1.5, var=4)
    Ru.hold(tt_ + 3.6, tt_ + 6.6, 'cheese_cube', 'R')
    Ru.walk(tt_ + 3.8, tt_ + 5.0, (MX - 0.9, MD2 - 0.5))
    Ru.gesture(tt_ + 5.0, tt_ + 6.6, 'offer', hand='R')
    S(s, tt_ + 3.0, ['rusty'], 'medium')
    Mi.gesture(tt_ + 6.4, tt_ + 8.4, 'eat')
    s.sfx(tt_ + 6.8, 'chomp', 0.8)
    F(Mi, tt_ + 6.6, 'chew', 'heart', 'up', 'heart', 1.6)
    S(s, tt_ + 6.4, ['milo', 'rusty'], 'medium')
    # Ruby: look, the sun is going down - and the city is still far away!
    tsn = tt_ + 9.0
    Rb.gesture(tsn, tsn + 1.6, 'point', at='up')
    F(Rb, tsn, 'o', 'wide', 'up', '!', 1.2)
    for a in (Ru, W1, W2, W3):
        F(a, tsn + 0.6, 'frown', 'wide', 'sad', 'sweat', 1.2)
    S(s, tsn, ['ruby'], 'medium', dy=0.4)
    # Milo: hop on! - the cheese goes on his head, the ants on his shoulders
    ti = tsn + 3.0
    Mi.sit(ti - 2.0, ti + 7.0)
    F(Mi, ti, 'grin', 'wide', 'up', 'idea', 1.4)
    s.sfx(ti, 'ding', 0.7)
    Mi.gesture(ti + 0.4, ti + 2.0, 'point', at='milo')
    S(s, ti, ['milo'], 'medium')
    move(s, 'cheese', ti + 2.0, ti + 3.0, [(-1.6, 8.6, 0.0), (MX, MD2 - 0.1, 2.65)], scale=1.3, var=4)
    s.on_actor('cheese', ti + 3.0, TH + 6.0, Mi, dh=2.68, scale=1.3, var=4, dD=-0.02)
    seats = [(Ru, -0.62, 2.25), (Rb, 0.62, 2.25), (W1, -0.3, 2.3), (W2, 0.3, 2.3), (W3, 0.0, 2.4)]
    for i, (a, dx, h) in enumerate(seats):
        a.leap(ti + 2.0 + 0.3 * i, ti + 2.6 + 0.3 * i, (MX + dx, MD2 - 0.3), h + 0.8)
        attach(a, ti + 2.6 + 0.3 * i, TH + 6.0, Mi, dx=dx, dD=-0.3 if i < 2 else 0.25, h=h - 0.65)
    R(s, ti + 2.0, -1.0, 6.4, 10.6, -0.3, 5.4)
    Rb.hold(ti + 5.4, ti + 7.4, 'toy_whistle', 'R')
    choo(s, Rb, ti + 5.6)
    S(s, ti + 5.6, ['milo'], 'full')
    Mi.skip(ti + 7.2, TG - 0.4, (MX + 14.0, MD2))
    s.sfx(ti + 7.4, 'squeak', 0.8)
    S(s, ti + 7.4, ['milo'], 'full', move=1.6)
    dip(s, TG)


# ============================================================================= G: sunset alley - Milo is the cheese train
AD = 7.6


def part_g(s, Ru, Rb, W, T, Mi):
    t = TG
    loc = sunset_alley(s, t)
    loc.add('log', x=18.0, D=AD, length=3.0)
    music(s, t, 'cheesetrain', lead='clarinet', bpm=14)
    place(Mi, t, -22.0, AD)
    Mi.face(t, 0.9)
    Mi.skip(t, t + 9.0, (13.0, AD))
    R(s, t, -26.0, -6.0, 11.6, -0.4, 7.0, move=3.0)
    S(s, t + 2.6, ['milo'], 'full', move=1.6)
    S(s, t + 5.0, ['rusty', 'ruby'], 'medium', move=1.2)
    for a in (Ru, Rb):
        F(a, t + 5.0, 'grin', 'wide', 'up')
        a.gesture(t + 5.0, t + 8.0, 'arms_up')
    s.sfx(t + 5.2, 'tiny_cheer', 0.8)
    s.sfx(t + 3.0, 'wind', 0.5)
    Rb.hold(t + 8.0, t + 10.0, 'toy_whistle', 'R')
    choo(s, Rb, t + 8.2)
    S(s, t + 8.0, ['ruby'], 'close')
    # jump over the garden hose
    Mi.leap(t + 9.0, t + 10.4, (21.0, AD), 1.8)
    s.sfx(t + 9.0, 'whoosh_up', 0.7)
    s.sfx(t + 10.4, 'thump', 0.7)
    R(s, t + 8.8, 10.0, 26.0, 11.0, -0.4, 7.4)
    Mi.skip(t + 10.6, t + 22.0, (52.0, AD))
    S(s, t + 11.0, ['milo'], 'full', move=1.4)
    S(s, t + 14.0, ['rusty'], 'close', move=1.0)
    Ru.gesture(t + 16.0, t + 18.0, 'point', at='right')
    F(Ru, t + 16.0, 'grin', 'wide', 'up', '!', 1.2)
    s.sfx(t + 16.2, 'ding', 0.7)
    R(s, t + 18.0, 36.0, 60.0, 13.0, -0.4, 7.0, move=2.0)
    S(s, t + 21.0, ['milo'], 'full', move=1.0)
    dip(s, TH)


# ============================================================================= H: Red Ant City gate - STUCK!
GD = 10.3           # ants in front of the door


def part_h(s, Ru, Rb, W, T, Mi):
    W1, W2, W3 = W
    t = TH
    city_gate(s, t)
    music(s, t, 'adventure', lead='toypiano', drums='chuff', key=2)
    place(Mi, t, -14.0, 8.4)
    Mi.face(t, 0.9)
    Mi.skip(t, t + 3.6, (-5.6, 8.4))
    R(s, t, -12.0, 8.0, 12.6, -0.4, 7.4, move=2.0)
    Mi.sit(t + 4.0, t + 7.0)
    s.sfx(t + 4.2, 'squeak', 0.6)
    S(s, t + 3.6, ['milo'], 'full')
    # hop down, the cheese comes down from Milo's head
    tdn = t + 6.0
    seats = [(Ru, -2.6, GD), (Rb, -1.2, GD - 0.1), (W1, -4.0, GD - 0.2), (W2, -3.4, GD + 0.2), (W3, -1.8, GD + 0.3)]
    for i, (a, x, D) in enumerate(seats):
        x0, D0, h0 = a.world_pos(tdn - 0.01 + 0.2 * i)
        a.teleport(tdn + 0.2 * i, x0, D0)
        a.rise(tdn + 0.2 * i, tdn + 0.21 + 0.2 * i, h0, h0)
        a.slide(tdn + 0.2 * i, tdn + 0.8 + 0.2 * i, (x, D))
        a.rise(tdn + 0.2 * i, tdn + 0.8 + 0.2 * i, h0, 0.0)
        s.sfx(tdn + 0.8 + 0.2 * i, 'boing', 0.4)
    mx_, mD_, mh_ = -5.6, 8.4, 0.0
    move(s, 'cheese', tdn, tdn + 0.9, [(mx_, mD_ - 0.02, 2.2), (-2.0, GD + 0.5, 0.0)], scale=1.5, var=4)
    s.prop('cheese', tdn + 0.9, t + 9.4, -2.0, GD + 0.5, 0.0, scale=1.5, var=4)
    S(s, tdn, ['rusty', 'ruby'], 'full')
    # push it into the round door...
    for a, x, D in seats:
        a.face(t + 9.2, 0.0, back=True)
    move(s, 'cheese', t + 9.4, t + 10.6, [(-2.0, GD + 0.5, 0.0), (0.0, 10.95, 0.0)], scale=1.5, var=4)
    s.sfx(t + 10.6, 'thump', 0.7)
    for i, (a, x, D) in enumerate(seats):
        a.walk(t + 9.4, t + 10.6, (-1.6 + 0.8 * i, GD))
    tpush = t + 10.8
    pos = [(-0.4, -0.2), (0.4, 0.0), (-1.2, -0.2), (1.2, -0.25), (0.0, -0.45)]
    wig = []
    for k in range(10):
        wig.append((0.06 * (1 if k % 2 else -1), 10.95, 0.0))
    move(s, 'cheese', tpush, tpush + 8.0, wig, scale=1.5, var=4)
    for (a, x, D), (px, pD) in zip(seats, pos):
        a.walk(tpush, tpush + 0.6, (px, GD + 0.2 + pD))
        a.face(tpush + 0.6, 0.15 * (1 if px < 0 else -1), back=True)
        a.gesture(tpush + 0.6, tpush + 8.0, 'push')
        a.mode(tpush + 0.8, tpush + 8.0, 'tremble')
    s.sfx(tpush + 1.0, 'stretch', 0.8)
    s.sfx(tpush + 3.0, 'creak', 0.7)
    music(s, tpush, 'tension', lead='bassoon')
    R(s, tpush + 0.2, -3.6, 3.6, 11.2, -0.3, 3.8)
    S(s, tpush + 2.4, ['rusty', 'ruby'], 'medium')
    # ...STUCK! Milo helps with one finger - still stuck
    Mi.walk(tpush + 3.6, tpush + 5.0, (-3.4, 9.0))
    Mi.face(tpush + 5.0, 0.4)
    Mi.gesture(tpush + 5.2, tpush + 8.0, 'reach', at=(0.0, 10.95, 0.6))
    F(Mi, tpush + 5.2, 'wavy', 'wide', 'angry', 'sweat', 1.4)
    s.sfx(tpush + 5.6, 'stretch', 0.9)
    R(s, tpush + 5.0, -6.0, 3.6, 11.4, -0.3, 5.4)
    s.prop('cheese', tpush + 8.0, t + 30.0, 0.0, 10.95, 0.0, scale=1.5, var=4)
    # everybody gives up and sits down
    tsit = tpush + 8.4
    music(s, tsit, 'sad', lead='toypiano', key=2)
    for i, ((a, x, D), (px, pD)) in enumerate(zip(seats, pos)):
        a.walk(tsit, tsit + 1.0, (px * 1.8 - 0.4, GD - 1.0 + 0.2 * (i % 2)))
        a.face(tsit + 1.0, 0.0)
        a.sit(tsit + 1.2, tsit + 5.6)
        F(a, tsit + 1.2, 'frown', 'open', 'sad', 'sweat' if i == 1 else None, 1.2)
    Mi.sit(tsit + 1.0, tsit + 20.0)
    F(Mi, tsit + 1.0, 'frown', 'open', 'sad')
    s.sfx(tsit + 1.4, 'aww', 0.6)
    S(s, tsit + 1.2, ['ruby', 'rusty'], 'full')
    # Rusty looks at the corner of the cheese... idea... nom nom nom (bite 5)
    tid = tsit + 4.0
    Ru.look_at(tid, tid + 1.6, (0.6, 10.95, 0.8))
    F(Ru, tid + 0.6, 'smirk', 'wide', 'sly', 'idea', 1.4)
    s.sfx(tid + 0.7, 'ding', 0.7)
    S(s, tid + 0.4, ['rusty'], 'close')
    Ru.walk(tid + 2.0, tid + 3.0, (0.7, GD + 0.15))
    Ru.face(tid + 3.0, 0.3, back=True)
    nibble(s, Ru, tid + 3.2)
    s.sfx(tid + 3.8, 'nibble', 0.9)
    R(s, tid + 3.0, -2.6, 3.0, 11.2, -0.3, 3.4)
    # POP! the cheese shoots inside - and the ants dive in after it
    tp = tid + 5.2
    s.props = [p for p in s.props if not (p[2] == 'cheese' and p[0] == tpush + 8.0)]
    s.prop('cheese', tpush + 8.0, tid + 3.2, 0.0, 10.95, 0.0, scale=1.5, var=4)
    s.prop('cheese', tid + 3.2, tp, 0.0, 10.95, 0.0, scale=1.5, var=5)
    move(s, 'cheese', tp, tp + 0.35, [(0.0, 10.95, 0.0), (0.0, 11.5, 0.1)], scale=1.5, var=5)
    s.sfx(tp, 'pop', 1.0)
    s.sfx(tp + 0.1, 'whoosh', 0.8)
    music(s, tp, 'victory', lead='toypiano', drums='chuff')
    F(Ru, tp, 'wow', 'wide', 'up', '!', 0.8)
    S(s, tp + 0.2, ['rusty'], 'medium')
    order = [Ru, Rb, W1, W2, W3]
    for i, a in enumerate(order):
        ta = tp + 0.8 + 0.5 * i
        a.sprint(ta, ta + 0.7, (0.0, 11.2))
        a.hide(ta + 0.7, TI)
    s.sfx(tp + 1.0, 'whoosh', 0.6)
    s.sfx(tp + 2.6, 'tiny_cheer', 0.8)
    R(s, tp + 1.2, -4.0, 4.0, 11.6, -0.3, 4.4)
    # Milo laughs... tries to follow - BONK - too big
    Mi.laugh(tp + 3.6, tp + 5.0)
    S(s, tp + 3.6, ['milo'], 'medium')
    Mi.walk(tp + 5.4, tp + 6.6, (-0.8, 10.2))
    s.sfx(tp + 6.6, 'bonk', 0.9)
    Mi.squash(tp + 6.6, 0.8, 0.3)
    F(Mi, tp + 6.7, 'wavy', 'dizzy', 'up', 'stars', 1.4)
    R(s, tp + 5.4, -5.0, 4.0, 12.0, -0.3, 6.4)
    Mi.walk(tp + 8.4, tp + 9.6, (-3.4, 9.6))
    Mi.sit(tp + 9.8, TJ)
    F(Mi, tp + 9.8, 'frown', 'open', 'sad')
    S(s, tp + 9.8, ['milo'], 'close')
    dip(s, TI)


# ============================================================================= I: inside the city - the Queen's hall
QX, QD = 4.0, 11.6


def part_i(s, Ru, Rb, W, T, Ro, Mi):
    W1, W2, W3 = W
    t = TI
    inside_city(s, t)
    music(s, t, 'chase', lead='clarinet', drums='chuff', key=4)
    place(Ro, t, QX, QD, 0.0)
    Ro.sit(t, t + 15.0)
    Ro.face(t, -0.3)
    F(Ro, t, 'smile', 'open', 'up')
    # the cheese tumbles in, the ants chase it
    s.roll('cheese', t, t + 5.6, [(-16.0, 9.8), (-6.0, 10.4), (2.4, 10.6)], scale=1.5, radius=0.5, tumble=(0.9, 0.5), var=5)
    s.prop('cheese', t + 5.6, TJ, 2.4, 10.6, 0.0, scale=1.5, var=5)
    for i, a in enumerate((Ru, Rb, W1, W2, W3)):
        place(a, t, -18.0 - 1.2 * i, 9.6 - 0.2 * (i % 2))
        a.face(t, 0.8)
        a.sprint(t + 0.8 + 0.3 * i, t + 6.4 + 0.3 * i, (-3.6 + 1.0 * i, 9.4 - 0.25 * (i % 2)))
    R(s, t, -16.0, -2.0, 11.6, -0.3, 6.0, move=3.0)
    S(s, t + 2.6, ['rusty', 'ruby'], 'full', move=2.0)
    # BONK into the throne - the Queen's crown flips off... and lands on the cheese
    tb = t + 5.6
    s.sfx(tb, 'bonk', 0.9)
    Ro.jump(tb, 0.5, 0.5)
    Ro.sp['crown_off'] = [(tb + 0.1, t + 22.0)]
    s.spin_drop('crown', tb + 0.1, tb + 1.1, (QX, QD - 0.05, 1.95), (2.6, 10.5, 0.82), arc=1.4, scale=1.15, turns=2.0,
                stay=t + 22.0 - tb - 1.1)
    s.sfx(tb + 1.1, 'ding', 0.8)
    F(Ro, tb + 0.2, 'wow', 'wide', 'up', '!', 1.0)
    R(s, tb, -1.0, 7.0, 12.0, -0.3, 4.4)
    Ro.gesture(tb + 1.4, tb + 3.0, 'cover_mouth')
    S(s, tb + 1.6, ['rosa'], 'medium')
    Ro.laugh(tb + 3.2, tb + 4.6)
    Ro.gesture(tb + 4.8, tb + 6.0, 'clap')
    s.sfx(tb + 3.3, 'giggle', 0.7)
    S(s, tb + 3.2, ['rosa'], 'close')
    # Ruby presents the cheese - choo-choo!
    music(s, t + 12.0, 'happy', lead='clarinet', drums='chuff', key=2)
    Rb.walk(t + 11.0, t + 12.0, (0.6, 9.8))
    Rb.face(t + 12.0, 0.6)
    Rb.gesture(t + 12.2, t + 13.6, 'offer', hand='R')
    F(Rb, t + 12.2, 'grin', 'open', 'up', 'sparkle', 1.2)
    S(s, t + 12.0, ['ruby'], 'medium')
    # the Queen walks over and sees... BITES! she looks at Rusty
    Ro.walk(t + 14.4, t + 16.4, (3.9, 10.2))
    Ro.face(t + 16.4, -0.6)
    R(s, t + 16.2, 0.8, 4.4, 10.6, -0.2, 2.4)
    Ro.look_at(t + 17.6, t + 20.0, 'rusty')
    F(Ro, t + 17.6, 'smirk', 'open', 'sly', '?', 1.2)
    S(s, t + 17.6, ['rosa'], 'close')
    F(Ru, t + 18.6, 'innocent', 'wide', 'up', 'sweat', 1.2)
    Ru.gesture(t + 19.6, t + 20.8, 'shrug')
    F(Ru, t + 19.8, 'grin', 'open', 'up')
    S(s, t + 18.6, ['rusty'], 'close')
    for a in (Ro, Rb, Ru, W1, W2, W3):
        a.laugh(t + 21.0, t + 22.6)
    s.sfx(t + 21.1, 'laugh', 0.7)
    S(s, t + 21.0, ['rosa', 'rusty'], 'medium')
    # crown back on
    Ro.gesture(t + 21.6, t + 22.2, 'reach', at=(2.4, 10.5, 1.3))
    # Rusty: but Milo is outside! (cutaway) - the Queen: then the festival goes OUTSIDE!
    Ru.gesture(t + 23.0, t + 24.4, 'point', at='left')
    F(Ru, t + 23.0, 'frown', 'wide', 'sad')
    S(s, t + 23.0, ['rusty'], 'medium')
    F(Ro, t + 27.8, 'grin', 'wide', 'up', 'idea', 1.4)
    s.sfx(t + 27.9, 'ding', 0.8)
    Ro.gesture(t + 28.2, t + 29.8, 'point', at='up')
    S(s, t + 27.8, ['rosa'], 'medium')
    for a in (Ru, Rb, W1, W2, W3):
        a.jump(t + 30.0, 0.5, 0.5)
    s.crowd_react(t + 30.0, t + 31.4, 'cheer')
    s.sfx(t + 30.1, 'tiny_cheer', 0.9)
    R(s, t + 30.0, -4.0, 7.0, 11.4, -0.3, 4.4)
    for a in (Ru, Rb, W1, W2, W3, Ro):
        a.walk(t + 32.4, TJ - 0.4, (-12.0, 9.6))
    R(s, t + 32.4, -14.0, 5.0, 12.0, -0.3, 5.4)
    dip(s, TJ)


def part_i_cut(s, Mi, others):
    """2.8 s cutaway: Milo sits outside the gate, sad (everybody else is inside)"""
    t = TI + 24.4
    city_gate(s, t, seed=2312)
    music(s, t, 'sad', lead='clarinet', key=-4, lib=False)
    R(s, t, -6.0, 2.0, 10.6, -0.3, 5.2)
    F(Mi, t, 'frown', 'open', 'sad')
    s.sfx(t + 0.4, 'aww', 0.5)
    for a in others:
        a.hide(t, t + 2.8)
    Mi.hide(TI, t)
    Mi.hide(t + 2.8, TJ)
    inside_city(s, t + 2.8, seed=2313)


# ============================================================================= J: night festival outside the gate
CX, CD = -1.2, 9.4


def part_j(s, Ru, Rb, W, T, Ro, Mi):
    W1, W2, W3 = W
    t = TJ
    city_gate(s, t, seed=2314, night=True)
    music(s, t, 'dreamy', lead='toypiano', key=-3)
    place(Mi, t, -8.4, 9.4)
    Mi.face(t, 0.4)
    Mi.sit(t, t + 8.0)
    F(Mi, t, 'frown', 'open', 'sad')
    R(s, t, -9.0, 9.0, 12.0, -0.3, 6.6)
    # the ants come out of the door with the cheese - and the Queen!
    s.prop('cheese', t, END, CX, CD, 0.0, scale=1.9, var=5)
    outs = [(Rb, 1.0, 8.6), (Ru, -2.8, 8.4), (W1, 2.2, 7.8), (W2, -3.8, 7.6), (W3, 0.6, 7.4), (Ro, 4.6, 8.3)]
    for i, (a, x, D) in enumerate(outs):
        place(a, t + 0.6 * i, 0.0, 11.2)
        a.hide(t, t + 0.6 * i)
        a.walk(t + 0.6 * i, t + 1.8 + 0.6 * i, (x, D))
    Ro.leap(t + 5.0, t + 5.6, (4.6, 9.05), 1.2)
    Ro.rise(t + 5.0, t + 5.6, 0.0, 1.7)
    Ro.no_shadow(t + 5.0, END)
    F(Mi, t + 2.4, 'wow', 'wide', 'up', 'heart', 1.4)
    S(s, t + 2.4, ['milo'], 'medium')
    # choo-choo: the festival begins! the first slice is for Milo
    Rb.hold(t + 4.4, t + 6.0, 'toy_whistle', 'R')
    choo(s, Rb, t + 4.6)
    S(s, t + 4.4, ['ruby'], 'medium')
    Ru.walk(t + 4.6, t + 5.8, (-6.6, 8.8))
    Ru.hold(t + 5.0, t + 7.0, 'cheese_cube', 'R')
    Ru.gesture(t + 5.6, t + 7.0, 'offer', hand='L')
    Mi.gesture(t + 6.8, t + 8.0, 'eat')
    s.sfx(t + 7.0, 'chomp', 0.8)
    F(Mi, t + 6.9, 'chew', 'heart', 'up', 'heart', 1.4)
    s.sfx(t + 7.2, 'aww', 0.6)
    S(s, t + 6.2, ['milo', 'rusty'], 'medium')
    # PARTY (<= 26 s): the choo-choo conga line around the cheese, Milo + the Queen dance
    tp = t + 8.0
    tq = t + 34.0
    music(s, tp, 'party', lead='toypiano', drums='chuff')
    loop = [(-4.6, 8.0), (-1.4, 7.4), (1.2, 8.0), (1.2, 10.4), (-1.4, 11.4), (-4.8, 10.4)]
    line = [Rb, Ru, W1, W2, W3]
    for i, a in enumerate(line):
        k0 = i
        pts = [loop[(k0 + j) % len(loop)] for j in range(len(loop) * 3)]
        a.walk(tp, tp + 0.8, pts[0])
        a.skip(tp + 0.8, tq - 1.0, *pts[1:13])
        a.gesture(tp + 1.0, tq - 1.0, 'arms_up' if i % 2 else 'cheer')
        F(a, tp + 1.0, 'grin', 'wide', 'up')
    for k in range(6):
        s.sfx(tp + 1.0 + 4.0 * k, 'choochoo', 0.6)
    Mi.walk(tp, tp + 1.0, (-8.0, 9.8))
    Mi.dance(tp + 1.2, tq - 1.0, 'twist')
    F(Mi, tp + 1.2, 'grin', 'wide', 'up')
    Ro.dance(tp + 1.0, tq - 1.0, 'arms')
    F(Ro, tp + 1.0, 'grin', 'wide', 'up')
    s.subscribe(tp + 6.0, 'rusty')
    R(s, tp, -7.0, 3.0, 10.6, -0.3, 4.4)
    S(s, tp + 3.0, ['ruby', 'rusty'], 'wide')
    S(s, tp + 6.0, ['milo'], 'medium')
    R(s, tp + 9.0, -6.0, 2.6, 10.6, -0.3, 4.0)
    S(s, tp + 12.0, ['rosa'], 'medium')
    S(s, tp + 14.6, ['rusty'], 'medium', move=1.0)
    R(s, tp + 17.4, -9.6, 1.4, 11.0, -0.3, 4.8)
    S(s, tp + 20.4, ['milo', 'rusty'], 'full')
    S(s, tp + 23.0, ['ruby'], 'medium')
    # the last laugh: Rusty and Milo both nibble the cheese - from both sides - nose to nose!
    tl = tq
    music(s, tl, 'silly', lead='clarinet', key=5)
    Ru.walk(tl - 1.0, tl, (CX - 1.2, CD - 0.3))
    Ru.leap(tl + 0.2, tl + 0.8, (CX - 0.7, CD - 0.1), 1.2)
    Ru.rise(tl + 0.2, tl + 0.8, 0.0, 1.32)
    Ru.no_shadow(tl + 0.2, END)
    Ru.face(tl + 0.8, 0.8)
    Mi.walk(tl - 1.0, tl + 0.4, (CX + 2.2, CD + 0.2))
    Mi.face(tl + 0.4, -0.8)
    Mi.sit(tl + 0.6, END)
    s.sfx(tl + 1.0, 'nibble', 0.9)
    s.sfx(tl + 1.1, 'chomp', 0.6)
    F(Ru, tl + 1.0, 'chew', 'open', 'sly')
    F(Mi, tl + 1.0, 'chew', 'open', 'sly')
    S(s, tl + 0.8, ['rusty', 'milo'], 'medium')
    F(Ru, tl + 2.2, 'wow', 'wide', 'up', '!', 1.0)
    F(Mi, tl + 2.2, 'wow', 'wide', 'up', '!', 1.0)
    s.sfx(tl + 2.2, 'boing', 0.6)
    Ru.laugh(tl + 3.2, TEND)
    Mi.laugh(tl + 3.2, TEND)
    for a in (Rb, W1, W2, W3, Ro):
        a.laugh(tl + 3.4, TEND)
    s.sfx(tl + 3.3, 'laugh', 0.8)
    S(s, tl + 3.0, ['rusty', 'milo'], 'close')
    R(s, tl + 4.6, -5.6, 3.6, 10.8, -0.3, 4.4)
    # The End
    music(s, TEND, 'cheesetrain', key=5)
    for a in (Ru, Rb, W1, W2, W3, Ro):
        a.gesture(TEND + 0.4, END, 'wave')
        F(a, TEND + 0.4, 'grin', 'wide', 'up')
    Mi.gesture(TEND + 0.4, END, 'wave_both')
    s.end_card(TEND + 0.3, TEND + 5.5, 'The End', 'Together, every load is light!')
    R(s, TEND, -7.0, 5.0, 11.0, -0.3, 5.0)
    s.subscribe_full(TEND + 5.5, 'rusty')


# ============================================================================= build
def build():
    s = Story('The Cheese Train', duration=END, seed=2323)
    s.lighting = True
    s.music_fx = True
    s.music_lib = 0.35
    s.music_flow = True
    s.FLOW_MIN = 8.0          # the PHASES list is already hand-made per story phase
    s.soft_bass = True
    s.eyes_open = True
    s.sub_button_only = True
    Ru = s.add('rusty', x=0.0, D=7.6)
    Rb = s.add('ruby', x=0.0, D=7.6)
    Mi = s.add('milo', x=0.0, D=10.0)
    Ro = s.add('rosa', x=0.0, D=11.0)
    W = []
    for i in range(3):
        c = RED[i]
        W.append(s.extra('ant', 0.0, 7.6, style='watch', H=1.2 + 0.05 * i, fur=c, belly=(255, 176, 150),
                         legcol=tuple(int(v * 0.75) for v in c), foot=tuple(int(v * 0.6) for v in c)))
    T = Team(s, Ru, Rb, W)
    Mi.hide(0, TC + 57.2)
    Ro.hide(0, TI)
    part_a(s, Ru, Rb, W, T)
    part_flash(s, Ru, Rb)
    part_a2(s, Ru, Rb, W, T)
    part_b(s, Ru, Rb, W, T)
    part_c(s, Ru, Rb, W, T, Mi)
    part_d(s, Ru, Rb, W, T)
    part_e(s, Ru, Rb, W, T, Mi)
    part_f(s, Ru, Rb, W, T, Mi)
    part_g(s, Ru, Rb, W, T, Mi)
    part_h(s, Ru, Rb, W, T, Mi)
    part_i(s, Ru, Rb, W, T, Ro, Mi)
    part_i_cut(s, Mi, [Ru, Rb, Ro] + W)
    part_j(s, Ru, Rb, W, T, Ro, Mi)
    for (tm, mood, kw) in PHASES:
        s.music(tm, mood, **kw)
    s.thumbnail(TH + 22.0, 'CHEESE TOO BIG?!', 'WATCH TILL THE END!', rect=(-4.6, 3.2, 10.9, -0.6, 3.6),
                faces={'rusty': dict(mouth='wow', eyes='wide', brows='up'), 'milo': dict(mouth='wow', eyes='wide', brows='up'),
                       'ruby': dict(mouth='wow', eyes='wide', brows='up')})
    return s
