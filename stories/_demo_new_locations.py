from engine import *
def build():
    s = Story('demo', duration=12, seed=3)
    a = s.location(0, name='cabins', sky='day', seed=31, mountains='snow', far_style='pine')
    a.add('cabin', x=-4.5, D=14, scale=0.9, sign='INN'); a.add('cabin', x=4.0, D=17, scale=0.8, roof=(60, 90, 160))
    a.add('river', D0=9.0, D1=11.0, flow=1.2); a.add('bridge', x=0.5, D0=9, D1=11)
    a.add('tree', x=6.5, D=8.0); a.add('fern', x=-5, D=2.6); a.scatter_grass(60, avoid=[(0, 10, 99)])
    a.grass=[g for g in a.grass if not 8.6<g[1]<11.4]
    b = s.location(4, name='cane', sky='sunset', seed=32, mountains='rocky')
    b.add('sugarcane', x=0, D=10.0, w=14, depth=2.2); b.add('path', points=[(0,1),(0,9.5)], width=1.6)
    b.add('cabin', x=5, D=8.5, scale=0.8, lit=True); b.scatter_grass(50, avoid=[(0,5,1.2)])
    c = s.location(8, name='bamboo', sky='night', seed=33, mountains='green')
    c.add('bamboo', x=-4, D=8); c.add('bamboo', x=4.5, D=9.5, n=9); c.add('campfire', x=0, D=8.5); c.add('cabin', x=0, D=15, lit=True)
    c.scatter_grass(50)
    R = s.add('rabbit', x=-1, D=6.5); M = s.add('monkey', x=1, D=6.5)
    s.shot_rect(0, -8, 8, 9, -0.5, 6)
    return s
