"""Ready-made location builders. Each returns the Location so you can add more elements.
Mix and vary them (seed, sky, extra props) so every episode looks different."""
import math


def party_gate(story, t0=0.0, sky='day', text='JUNGLE CELEBRATION', seed=1, centre=(0.0, 11.0)):
    """the original party: gate at D 6.1, round dance floor behind it, tables, string lights"""
    loc = story.location(t0, name='party', sky=sky, seed=seed)
    cx, cD = centre
    loc.add('path', points=[(0, 0.6), (0, 3.5), (0, 6.3)], width=2.9)
    loc.add('path', points=[(0, 6.2), (0, 7.6)], width=2.2)
    loc.add('floor', x=cx, D=cD, r=4.7)
    loc.add('hedge_ring', x=cx, D=cD, r=5.0, gap=2.0)
    pts = [(cx + 4.8 * math.cos(math.radians(a)), cD + 4.8 * math.sin(math.radians(a))) for a in (-38, 0, 35, 70, 110, 145, 180, 218)]
    loc.add('lights', points=pts)
    for (x, D, st) in [(-3.1, 14.6, 'fruit'), (0.0, 15.7, 'juice'), (3.1, 14.7, 'fruit'), (-4.6, 10.6, 'juice'), (4.5, 10.4, 'fruit')]:
        loc.add('table', x=cx + x, D=D, style=st)
    loc.add('gate', x=0.0, D=6.1, text=text)
    for (x, D) in [(2.9, 5.9), (3.8, 6.2), (4.8, 5.7), (5.8, 6.3), (3.2, 4.4), (6.8, 5.2)]:
        loc.add('bush', x=x, D=D, h=0.9, wide=1.1)
    for (x, D) in [(-5.6, 2.6), (-4.4, 2.2), (5.0, 2.4), (6.4, 2.9)]:
        loc.add('fern', x=x, D=D)
    loc.scatter_grass(110, avoid=[(0, 3.5, 1.8), (cx, cD, 5.3), (-4, 6.0, 2.2)])
    return loc


def big_tree_glade(story, t0=0.0, sky='day', seed=2, tree_x=-6.0, rope=True):
    loc = story.location(t0, name='glade', sky=sky, seed=seed)
    loc.add('big_tree', x=tree_x, D=6.6, rope=rope)
    loc.add('path', points=[(3, 1.0), (1.5, 4.0), (0, 6.5), (-2, 9)], width=1.8)
    loc.add('bush', x=4.5, D=5.5)
    loc.add('rock', x=3.0, D=7.5)
    loc.add('mushroom', x=-2.8, D=5.0)
    loc.add('fern', x=-4.6, D=2.4)
    loc.add('fern', x=5.4, D=2.6)
    loc.scatter_grass(100, avoid=[(1.5, 4, 1.4)])
    return loc


def riverside(story, t0=0.0, sky='day', seed=3, bridge_x=1.5):
    """river crossing the scene at D 8-11 with a wooden bridge"""
    loc = story.location(t0, name='river', sky=sky, seed=seed)
    loc.add('river', D0=8.0, D1=11.0)
    loc.add('bridge', x=bridge_x, D0=8.0, D1=11.0)
    loc.add('path', points=[(bridge_x + 1.5, 1.0), (bridge_x, 5.0), (bridge_x, 7.8)], width=1.6)
    loc.add('path', points=[(bridge_x, 11.2), (bridge_x - 1, 14), (bridge_x - 3, 18)], width=1.4)
    loc.add('rock', x=-3.5, D=7.4)
    loc.add('rock', x=4.5, D=7.2, scale=0.7)
    loc.add('palm', x=-6.0, D=13.0)
    loc.add('palm', x=6.5, D=14.0, bend=-0.8)
    loc.add('banana_tree', x=-4.5, D=5.2)
    loc.add('flowers', x=4.0, D=5.0)
    loc.add('fern', x=-5.5, D=2.5)
    loc.scatter_grass(90, avoid=[(bridge_x, 4, 1.4), (0, 9.5, 99)])
    loc.grass = [g for g in loc.grass if not (7.6 < g[1] < 11.4)]
    return loc


def campfire_night(story, t0=0.0, seed=4):
    loc = story.location(t0, name='camp', sky='night', seed=seed)
    loc.add('floor', x=0, D=9.0, r=3.4, color=(96, 120, 70), petals=False)
    loc.add('campfire', x=0, D=9.0)
    loc.add('log', x=-2.0, D=8.4, length=1.6)
    loc.add('log', x=2.0, D=8.4, length=1.6)
    loc.add('hut', x=-5.0, D=13.0, lit=True)
    loc.add('tree', x=5.5, D=12.0)
    loc.add('fern', x=-5.0, D=3.0)
    loc.add('bush', x=4.2, D=5.5)
    loc.scatter_grass(80, avoid=[(0, 9, 3.6)])
    return loc


def mango_grove(story, t0=0.0, sky='day', seed=5):
    loc = story.location(t0, name='grove', sky=sky, seed=seed)
    loc.add('tree', x=-3.5, D=9.5, fruit='mango', scale=1.15)
    loc.add('tree', x=3.8, D=11.0, fruit='mango')
    loc.add('tree', x=0.5, D=15.0, fruit='apple', scale=0.9)
    loc.add('path', points=[(0, 1.0), (0, 6), (0.5, 12)], width=1.7)
    loc.add('stump', x=2.2, D=6.0)
    loc.add('flowers', x=-2.0, D=5.0)
    loc.add('mushroom', x=-4.6, D=6.0)
    loc.add('fern', x=5.2, D=2.6)
    loc.scatter_grass(110, avoid=[(0, 5, 1.3)])
    return loc


def waterfall_pond(story, t0=0.0, sky='day', seed=6):
    loc = story.location(t0, name='waterfall', sky=sky, seed=seed)
    loc.add('waterfall', x=0.0, D=22.0)
    loc.add('pond', x=0.0, D=11.0, r=3.6, rd=2.6)
    loc.add('rock', x=-3.8, D=9.0)
    loc.add('rock', x=3.9, D=8.6, scale=0.8)
    loc.add('palm', x=-6.5, D=12)
    loc.add('banana_tree', x=6.0, D=9.0)
    loc.add('flowers', x=-2.5, D=6.0)
    loc.add('fern', x=-5.0, D=2.6)
    loc.add('fern', x=5.6, D=2.8)
    loc.scatter_grass(90, avoid=[(0, 11, 4.2)])
    return loc


def beach(story, t0=0.0, sky='day', seed=7):
    loc = story.location(t0, name='beach', sky=sky, ground='sand', seed=seed, far_trees=False)
    loc.add('river', D0=16.0, D1=60.0, flow=0.3)        # the sea
    loc.add('palm', x=-5.5, D=9.0)
    loc.add('palm', x=5.0, D=12.0, bend=-1.0)
    loc.add('rock', x=3.0, D=8.0, moss=False)
    return loc


def village(story, t0=0.0, sky='day', seed=8):
    loc = story.location(t0, name='village', sky=sky, seed=seed)
    loc.add('floor', x=0, D=10.0, r=4.2, color=(150, 170, 90), petals=False)
    loc.add('hut', x=-4.5, D=12.5, sign='BAKERY')
    loc.add('hut', x=4.0, D=14.0, wall=(176, 140, 100))
    loc.add('fence', x0=-6, x1=-2.2, D=6.5)
    loc.add('sign', x=2.6, D=6.4, text='WELCOME')
    loc.add('tree', x=6.5, D=9.0)
    loc.add('flowers', x=-1.0, D=5.6)
    loc.add('fern', x=-5.2, D=2.6)
    loc.scatter_grass(80, avoid=[(0, 10, 4.5)])
    return loc


PRESETS = dict(party_gate=party_gate, big_tree_glade=big_tree_glade, riverside=riverside, campfire_night=campfire_night,
               mango_grove=mango_grove, waterfall_pond=waterfall_pond, beach=beach, village=village)
