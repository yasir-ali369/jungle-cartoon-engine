import math
from .canvas import *
from . import items as IT

# ---------------------------------------------------------------- specs
def spec(kind, **kw):
    base = dict(kind=kind, H=1.0, leg=0.3, bodyH=0.35, bw=0.34, headR=0.17, neck=0.02,
                arm=0.36, limb=0.08, fur=(150, 150, 150), belly=None, legcol=None,
                shoe=None, foot=None, sleeve=None, female=False, acc=None)
    S = {
        # v2 rabbit (owner asked for an instantly-recognisable, funnier bunny): big round head, very long
        # ears (right one flops), white muzzle + big buck teeth, pink nose, puffy white tail, huge feet,
        # blue overalls with a carrot in the pocket.
        'rabbit': dict(H=1.08, leg=0.2, bodyH=0.31, bw=0.42, headR=0.235, neck=0.0, arm=0.29, limb=0.08,
                       fur=(242, 236, 224), belly=(255, 255, 255), legcol=(242, 236, 224),
                       foot=(255, 255, 255), sleeve=None, overall=(52, 120, 214)),
        'monkey': dict(H=1.3, leg=0.34, bodyH=0.36, bw=0.38, headR=0.245, arm=0.52, limb=0.08,
                       fur=(132, 76, 38), belly=(222, 176, 126), legcol=(80, 52, 32),
                       foot=(132, 76, 38)),
        'rhino': dict(H=2.3, leg=0.62, bodyH=0.88, bw=0.86, headR=0.31, arm=0.72, limb=0.19,
                      fur=(138, 144, 152), belly=(160, 166, 172), foot=(118, 122, 130)),
        'giraffe': dict(H=3.5, leg=1.25, bodyH=0.8, bw=0.6, headR=0.2, neck=1.0, arm=0.85,
                        limb=0.12, fur=(236, 188, 88), belly=(246, 214, 150), foot=(90, 64, 40)),
        'panda': dict(H=1.55, leg=0.38, bodyH=0.55, bw=0.66, headR=0.25, arm=0.45, limb=0.15,
                      fur=(245, 245, 240), belly=(250, 250, 248), legcol=(35, 35, 40),
                      foot=(35, 35, 40), sleeve=(35, 35, 40)),
        'elephant': dict(H=2.4, leg=0.7, bodyH=0.85, bw=0.95, headR=0.34, arm=0.7, limb=0.2,
                         fur=(150, 160, 182), belly=(170, 178, 198), foot=(130, 138, 160)),
        'zebra': dict(H=1.9, leg=0.62, bodyH=0.6, bw=0.5, headR=0.2, neck=0.12, arm=0.55, limb=0.1,
                      fur=(246, 246, 246), belly=(250, 250, 250), foot=(40, 40, 40)),
        'fox': dict(H=1.2, leg=0.36, bodyH=0.36, bw=0.34, headR=0.17, arm=0.36, limb=0.075,
                    fur=(226, 116, 44), belly=(250, 236, 220), foot=(60, 40, 30), legcol=(60, 40, 30)),
        'deer': dict(H=1.6, leg=0.55, bodyH=0.45, bw=0.4, headR=0.17, neck=0.08, arm=0.45, limb=0.085,
                     fur=(186, 126, 72), belly=(240, 214, 176), foot=(70, 50, 36)),
        'hippo': dict(H=1.8, leg=0.45, bodyH=0.75, bw=0.9, headR=0.3, arm=0.55, limb=0.17,
                      fur=(164, 132, 170), belly=(206, 168, 190), foot=(140, 110, 150)),
        'parrot': dict(H=0.95, leg=0.22, bodyH=0.38, bw=0.36, headR=0.15, arm=0.3, limb=0.09,
                       fur=(56, 176, 84), belly=(250, 210, 60), foot=(230, 160, 60)),
        'lion': dict(H=1.9, leg=0.5, bodyH=0.62, bw=0.62, headR=0.27, arm=0.55, limb=0.13,
                     fur=(226, 170, 80), belly=(246, 214, 156), foot=(200, 146, 64)),
        'owl': dict(H=0.9, leg=0.16, bodyH=0.42, bw=0.46, headR=0.2, arm=0.3, limb=0.1,
                    fur=(150, 110, 76), belly=(232, 210, 170), foot=(230, 170, 60)),
        # v2 turtle (Oct 2026): bigger head + body, BIG brown shell visible from every side, segmented
        # yellow belly plate -> reads as a turtle instantly.
        'turtle': dict(H=1.22, leg=0.28, bodyH=0.46, bw=0.6, headR=0.21, neck=0.06, arm=0.34, limb=0.1,
                       fur=(124, 192, 88), belly=(240, 216, 132), foot=(112, 176, 80)),
        'crocodile': dict(H=1.8, leg=0.5, bodyH=0.6, bw=0.52, headR=0.2, neck=0.04, arm=0.5, limb=0.11,
                          fur=(96, 150, 70), belly=(214, 220, 150), foot=(86, 136, 64)),
        'bear': dict(H=1.9, leg=0.5, bodyH=0.7, bw=0.78, headR=0.27, arm=0.6, limb=0.17,
                     fur=(140, 92, 56), belly=(214, 170, 120), foot=(120, 78, 48)),
        # ---- ice jungle cast (EP005, Oct 2026)
        # Penguin: black back/head, BIG white tummy + white face mask, orange beak & feet, flipper arms.
        'penguin': dict(H=1.15, leg=0.16, bodyH=0.5, bw=0.6, headR=0.25, neck=0.0, arm=0.36, limb=0.11,
                        fur=(40, 44, 58), belly=(252, 252, 255), legcol=(244, 150, 40), foot=(250, 156, 40)),
        # Polar bear: big, white-cream fur, black nose, small round ears.
        'polarbear': dict(H=2.05, leg=0.52, bodyH=0.76, bw=0.84, headR=0.29, arm=0.62, limb=0.18,
                          fur=(246, 246, 238), belly=(255, 255, 250), foot=(232, 232, 222)),
        # Walrus: chunky brown body, whisker muzzle with two long white tusks.
        'walrus': dict(H=1.75, leg=0.32, bodyH=0.82, bw=0.98, headR=0.3, neck=0.0, arm=0.5, limb=0.17,
                       fur=(168, 116, 84), belly=(196, 148, 112), foot=(140, 94, 66)),
        # ---- treetop jungle cast (EP006)
        # Ostrich: tall, fluffy dark-brown feather body, long pink neck + legs, tiny head with huge lashes.
        'ostrich': dict(H=2.6, leg=1.05, bodyH=0.72, bw=0.92, headR=0.19, neck=0.62, arm=0.5, limb=0.1,
                        fur=(96, 70, 56), belly=(120, 92, 74), legcol=(236, 180, 170), foot=(226, 164, 156)),
        # Chick: tiny round yellow fluff ball with a hair curl.
        'chick': dict(H=0.72, leg=0.12, bodyH=0.3, bw=0.46, headR=0.2, neck=0.0, arm=0.2, limb=0.07,
                      fur=(255, 222, 70), belly=(255, 238, 140), legcol=(250, 150, 40), foot=(250, 150, 40)),
        # Snake (EP009): stands on its coil, H = top of head
        'snake': dict(H=1.7, leg=0.4, bodyH=0.4, bw=0.5, headR=0.3, neck=0.0, arm=0.8, limb=0.1,
                      fur=(96, 190, 80), belly=(250, 226, 110), foot=(96, 190, 80)),
        # Meerkat (EP008): slim sandy body, pale belly, dark eye patches, tiny round ears, thin dark-tipped tail.
        'meerkat': dict(H=1.0, leg=0.26, bodyH=0.4, bw=0.32, headR=0.17, neck=0.04, arm=0.32, limb=0.075,
                        fur=(206, 170, 118), belly=(242, 226, 190), foot=(150, 116, 80), legcol=(196, 160, 110)),
        # ---- city kit (EP011)
        # Dog: round head, long floppy ears, light muzzle, big black nose, wagging curly tail.
        'dog': dict(H=1.0, leg=0.26, bodyH=0.36, bw=0.42, headR=0.22, neck=0.0, arm=0.3, limb=0.09,
                    fur=(176, 120, 72), belly=(240, 216, 176), foot=(240, 216, 176), legcol=(176, 120, 72)),
        # Red panda (EP012 Kiki): rust-red fur, dark legs/belly, white face markings, big ringed bushy tail.
        'redpanda': dict(H=1.0, leg=0.24, bodyH=0.36, bw=0.4, headR=0.23, neck=0.0, arm=0.3, limb=0.085,
                         fur=(206, 92, 42), belly=(80, 44, 32), legcol=(70, 40, 30), foot=(60, 36, 28)),
        # Human (background walkers only): skin = fur, shirt, trousers (legcol), shoes (foot), hair.
        'human': dict(H=1.75, leg=0.8, bodyH=0.55, bw=0.4, headR=0.14, neck=0.05, arm=0.62, limb=0.075,
                      fur=(232, 190, 150), belly=None, legcol=(60, 70, 110), foot=(50, 40, 36), sleeve=(220, 80, 70),
                      shirt=(220, 80, 70), hair=(50, 34, 24)),
        'smallmonkey': dict(H=0.95, leg=0.27, bodyH=0.28, bw=0.28, headR=0.15, arm=0.4, limb=0.065,
                            fur=(190, 150, 96), belly=(240, 216, 176), foot=(190, 150, 96)),
        # ---- cloud kingdom (EP015)
        # Baby cloud (Phuppu): a floating puffy cloud with a face and tiny puff arms, no legs. H = top of the puffs.
        'cloud': dict(H=1.25, leg=0.36, bodyH=0.62, bw=1.05, headR=0.3, neck=0.0, arm=0.3, limb=0.13,
                      fur=(252, 253, 255), belly=(236, 242, 252), foot=(252, 253, 255)),
        # Mountain goat (Baku): cream fur, brown patches, curled horns, little beard, dark hooves.
        'goat': dict(H=1.6, leg=0.46, bodyH=0.5, bw=0.5, headR=0.23, neck=0.06, arm=0.44, limb=0.1,
                     fur=(240, 232, 212), belly=(252, 250, 244), legcol=(226, 214, 190), foot=(70, 56, 48)),
        # Bat (Chamgu): purple-grey fur, huge pointy ears, wing membranes from the arms to the hips.
        'bat': dict(H=1.0, leg=0.2, bodyH=0.36, bw=0.42, headR=0.25, neck=0.0, arm=0.44, limb=0.065,
                    fur=(116, 96, 146), belly=(186, 170, 210), legcol=(90, 74, 116), foot=(70, 56, 92)),
        # ---- mystery letter (EP016)
        # Hedgehog (Pip): small, brown spiky back + spike halo, cream face/tummy, pointy nose.
        'hedgehog': dict(H=0.95, leg=0.16, bodyH=0.36, bw=0.48, headR=0.22, neck=0.0, arm=0.26, limb=0.075,
                         fur=(150, 108, 72), belly=(244, 222, 186), legcol=(120, 84, 58), foot=(110, 76, 52)),
        # Beaver (Bucky): chunky brown, big orange teeth, flat paddle tail, yellow hard hat.
        'beaver': dict(H=1.25, leg=0.22, bodyH=0.5, bw=0.6, headR=0.25, neck=0.0, arm=0.34, limb=0.1,
                       fur=(146, 94, 56), belly=(214, 170, 120), legcol=(120, 78, 46), foot=(70, 52, 44)),
        # Squirrel (Nutty): rust-orange, giant bushy tail, ear tufts, cream tummy.
        'squirrel': dict(H=0.98, leg=0.2, bodyH=0.32, bw=0.36, headR=0.22, neck=0.0, arm=0.28, limb=0.07,
                         fur=(214, 116, 48), belly=(250, 230, 196), legcol=(196, 104, 44), foot=(170, 88, 40)),
        # Eagle (Captain Udaan): brown feathers, WHITE head, big yellow hooked beak, yellow feet, feather wing-hands.
        # ---- ship kit (EP018)
        # Otter (Ollie): brown, cream face + tummy, tiny round ears, whiskers, long thick tapering tail, webbed feet.
        'otter': dict(H=1.15, leg=0.24, bodyH=0.42, bw=0.44, headR=0.23, neck=0.02, arm=0.32, limb=0.09,
                      fur=(140, 92, 60), belly=(240, 220, 186), legcol=(120, 78, 50), foot=(96, 62, 42)),
        # Raccoon (Halfbeard): grey, black bandit mask, white muzzle, pointy ears, big ringed tail.
        'raccoon': dict(H=1.2, leg=0.26, bodyH=0.42, bw=0.44, headR=0.24, neck=0.02, arm=0.34, limb=0.09,
                        fur=(150, 150, 160), belly=(214, 214, 220), legcol=(96, 96, 106), foot=(60, 60, 68)),
        # ---- tiny garden (EP019)
        # Ant (Tiki): red-brown, round head, antennae, big striped abdomen behind, yellow hard hat. Super strong.
        'ant': dict(H=1.3, leg=0.3, bodyH=0.36, bw=0.36, headR=0.25, neck=0.0, arm=0.36, limb=0.075,
                    fur=(200, 72, 44), belly=(240, 150, 110), legcol=(150, 50, 32), foot=(116, 40, 28)),
        # Snail (Sheldon taxi / Grandpa): soft yellow-green body, eye stalks, BIG spiral shell on the back.
        'snail': dict(H=1.75, leg=0.24, bodyH=0.52, bw=0.52, headR=0.27, neck=0.04, arm=0.36, limb=0.1,
                      fur=(178, 208, 104), belly=(218, 236, 156), legcol=(158, 190, 88), foot=(150, 182, 80)),
        # Grasshopper (Hopz): bright green, long thin legs, long antennae, folded wings, red headphones.
        'hopper': dict(H=1.95, leg=0.66, bodyH=0.46, bw=0.38, headR=0.24, neck=0.04, arm=0.44, limb=0.07,
                       fur=(112, 198, 72), belly=(200, 236, 124), legcol=(92, 172, 58), foot=(70, 140, 44)),
        # Toad (Big Bully Toad): huge, wide, olive with warts, bulging eyes on top, giant mouth + sticky tongue.
        'toad': dict(H=2.7, leg=0.42, bodyH=0.98, bw=1.2, headR=0.46, neck=0.0, arm=0.6, limb=0.17,
                     fur=(132, 142, 72), belly=(234, 220, 164), legcol=(120, 130, 64), foot=(110, 120, 58)),
        # ---- sea kit (EP021)
        # Octopus (Inky): purple round head-mantle with the face, 8 curly tentacles (2 front ones are the arms).
        'octopus': dict(H=1.3, leg=0.3, bodyH=0.4, bw=0.6, headR=0.3, neck=0.0, arm=0.62, limb=0.1,
                        fur=(168, 104, 206), belly=(214, 170, 236), legcol=(168, 104, 206), foot=(168, 104, 206)),
        # Crab (Pinchy): wide red-orange shell, eyes on stalks, BIG claws, walks sideways on 6 little legs.
        'crab': dict(H=0.85, leg=0.25, bodyH=0.3, bw=0.5, headR=0.2, neck=0.0, arm=0.5, limb=0.07,
                     fur=(232, 86, 52), belly=(250, 170, 130), legcol=(210, 76, 46), foot=(210, 76, 46)),
        # ---- reef kit (EP022): upright sea animals with two little legs (drawn in reefchars.py)
        'fish': dict(H=1.05, leg=0.22, bodyH=0.4, bw=0.62, headR=0.3, neck=0.0, arm=0.38, limb=0.09,
                     fur=(250, 200, 60), belly=(255, 236, 170), legcol=(240, 170, 50), foot=(220, 150, 40)),
        'shark': dict(H=2.3, leg=0.4, bodyH=0.9, bw=1.05, headR=0.4, neck=0.0, arm=0.62, limb=0.15,
                      fur=(112, 146, 186), belly=(240, 244, 250), legcol=(100, 132, 172), foot=(90, 118, 156)),
        'seahorse': dict(H=1.35, leg=0.3, bodyH=0.4, bw=0.5, headR=0.24, neck=0.0, arm=0.3, limb=0.07,
                         fur=(244, 150, 196), belly=(252, 214, 230), legcol=(244, 150, 196), foot=(244, 150, 196)),
        'starfish': dict(H=0.95, leg=0.3, bodyH=0.3, bw=0.6, headR=0.25, neck=0.0, arm=0.35, limb=0.08,
                         fur=(250, 130, 96), belly=(255, 180, 150), legcol=(250, 130, 96), foot=(250, 130, 96)),
        # ---- ant city (EP023): Milo the mouse (drawn with HEADS['mouse'] + a pink tail, antchars.py)
        'mouse': dict(H=1.3, leg=0.3, bodyH=0.46, bw=0.5, headR=0.27, neck=0.0, arm=0.36, limb=0.09,
                      fur=(168, 166, 178), belly=(244, 240, 236), legcol=(150, 148, 160), foot=(246, 170, 182)),
        # ---- clock tower (EP024): towerchars.py
        'gorilla': dict(H=2.15, leg=0.42, bodyH=0.82, bw=0.95, headR=0.33, neck=0.0, arm=0.95, limb=0.2,
                        fur=(78, 76, 84), belly=(150, 140, 140), legcol=(70, 68, 76), foot=(56, 54, 60), face=(160, 148, 146)),
        'koala': dict(H=1.0, leg=0.2, bodyH=0.36, bw=0.48, headR=0.27, neck=0.0, arm=0.3, limb=0.1,
                      fur=(170, 172, 184), belly=(246, 244, 246), legcol=(156, 158, 170), foot=(140, 142, 154)),
        'moose': dict(H=2.4, leg=0.75, bodyH=0.75, bw=0.72, headR=0.27, neck=0.1, arm=0.62, limb=0.14,
                      fur=(140, 92, 60), belly=(176, 132, 96), legcol=(110, 72, 48), foot=(60, 44, 34)),
        # ---- runaway stripes (EP027): tigerchars.py
        'tiger': dict(H=1.85, leg=0.5, bodyH=0.62, bw=0.6, headR=0.28, arm=0.55, limb=0.13,
                      fur=(242, 142, 46), belly=(252, 242, 224), foot=(242, 150, 60)),
        'chameleon': dict(H=1.2, leg=0.3, bodyH=0.46, bw=0.46, headR=0.21, arm=0.38, limb=0.09,
                          fur=(110, 200, 80), fur0=(110, 200, 80), belly=(196, 238, 150), foot=(90, 170, 60), stripe0='none'),
        # ---- Santa's flying ship (EP025): santachars.py - big round jolly Santa
        'santa': dict(H=2.25, leg=0.44, bodyH=1.04, bw=1.42, headR=0.31, neck=0.0, arm=0.68, limb=0.17,
                      fur=(210, 34, 44), belly=(252, 252, 254), legcol=(190, 30, 40), foot=(34, 30, 34), shoe=(34, 30, 34),
                      sleeve=(210, 34, 44), glove=(250, 250, 252), cuff=(252, 252, 254)),
        'eagle': dict(H=1.65, leg=0.36, bodyH=0.62, bw=0.6, headR=0.25, neck=0.0, arm=0.56, limb=0.12,
                      fur=(112, 74, 44), belly=(146, 102, 64), legcol=(132, 90, 54), foot=(250, 196, 50)),
    }
    base.update(S[kind])
    base.update(kw)
    return base


def default_pose(**kw):
    p = dict(walk=0.0, wamt=0.0, bob=0.0, turn=0.0, back=0.0, armL=(0.18, 0.1), armR=(0.18, 0.1),
             mouth='smile', brows='neutral', look=(0.0, 0.0), blink=0.0, eyes='open', hold={},
             sit=0.0, squash=1.0, tail=0.0, lean=0.0, t=0.0, tilt=0.0, liftfeet=0.0)
    p.update(kw)
    return p


def aim(side, dx, dy):
    """arm angle pointing at screen direction (dx right, dy down) for arm on screen side (-1/+1)"""
    return math.atan2(side * dx, dy)

# ---------------------------------------------------------------- face parts
def eyes(cv, sp, p, cx, cy, sep, r, ry=None):
    ry = ry or r * 1.15
    t = p['turn']
    bl = clamp(p['blink'])
    lx, ly = p['look']
    for s in (-1, 1):
        ex = cx + s * sep * (1 - 0.35 * abs(t)) + t * sep * 0.6
        # far eye smaller when turned
        k = 1 - 0.3 * max(0, -s * t)
        if p['eyes'] == 'dizzy':
            pts = [(ex + math.cos(a) * r * k * (0.15 + a / 14), cy + math.sin(a) * ry * (0.15 + a / 14)) for a in [i * 0.5 for i in range(12)]]
            cv.ell(ex, cy, r * k, ry, (255, 255, 255), OL, r * 0.18)
            cv.line(pts, OL, r * 0.16)
            continue
        if p['eyes'] == 'closed':
            cv.line(ell_pts(ex, cy, r * k, ry * 0.3, 0, 10, 0.15, math.pi - 0.15), OL, r * 0.3)
            continue
        if p['eyes'] == 'heart':
            hx_, hy_ = ex, cy
            pts = qbez((hx_, hy_ + ry * 0.9), (hx_ - r * 1.6, hy_ - ry * 0.2), (hx_ - r * 0.5, hy_ - ry * 0.9), 8) + \
                qbez((hx_ - r * 0.5, hy_ - ry * 0.9), (hx_, hy_ - ry * 0.9), (hx_, hy_ - ry * 0.3), 4) + \
                qbez((hx_, hy_ - ry * 0.3), (hx_, hy_ - ry * 0.9), (hx_ + r * 0.5, hy_ - ry * 0.9), 4) + \
                qbez((hx_ + r * 0.5, hy_ - ry * 0.9), (hx_ + r * 1.6, hy_ - ry * 0.2), (hx_, hy_ + ry * 0.9), 8)
            cv.poly(pts, (235, 60, 90), OL, r * 0.12)
            continue
        if p['eyes'] == 'happy' or bl > 0.85:
            pts = ell_pts(ex, cy + ry * 0.1, r * k, ry * 0.55, 0, 12, math.pi * 1.05, math.pi * 1.95)
            if p['eyes'] == 'happy':
                cv.line(pts, OL, r * 0.35)
            else:
                cv.line(ell_pts(ex, cy, r * k, ry * 0.2, 0, 10, 0.1, math.pi - 0.1), OL, r * 0.3)
            continue
        ryy = ry * (1 - bl) * (1.18 if p['eyes'] == 'wide' else 1)
        cv.ell(ex, cy, r * k, max(ryy, 0.004), (255, 255, 255), OL, r * 0.18)
        pr = r * (0.55 if p['eyes'] != 'wide' else 0.45) * k
        px = ex + (lx + t * 0.5) * r * 0.45
        py = cy + ly * r * 0.4
        cv.ell(px, py, pr, min(pr * 1.1, ryy * 0.9 + 0.001), (28, 20, 18), None, 0)
        cv.circ(px - pr * 0.35, py - pr * 0.4, pr * 0.32, (255, 255, 255), None, 0, 10)
        if p['eyes'] == 'angry':
            cv.poly([(ex - r * k * 1.1, cy - ry * 1.15), (ex + r * k * 1.1, cy - ry * 1.15), (ex + s * r * k * 1.1, cy - ry * 0.15)], OL, None, 0)
        if p['eyes'] == 'sleepy':
            cv.poly(ell_pts(ex, cy, r * k * 1.05, ry * 1.05, 0, 14, math.pi, 2 * math.pi) , shade(sp['fur'], 0.92), OL, r * 0.12)
        if p['eyes'] == 'cry':
            tt_ = (p['t'] * 1.6 + (0.5 if s > 0 else 0)) % 1.0
            cv.ell(ex + s * r * 0.6, cy + ry * (0.9 + tt_ * 2.2), r * 0.28, r * 0.42, (120, 190, 250), (60, 120, 200), r * 0.08)
        if sp.get('female'):
            for j in range(3):
                a = -0.6 - j * 0.45 * s
                bx = ex + s * r * 0.7
                cv.line([(bx, cy - ry * 0.6), (bx + s * r * 0.45 * math.cos(0.4 + j * 0.3), cy - ry * 0.6 - r * 0.45 * math.sin(0.4 + j * 0.3))], OL, r * 0.12)


def brows(cv, sp, p, cx, cy, sep, r, col=OL):
    b = p['brows']
    t = p['turn']
    for s in (-1, 1):
        ex = cx + s * sep * (1 - 0.35 * abs(t)) + t * sep * 0.6
        if b == 'angry':
            pts = [(ex - s * r * 0.9, cy - r * 0.15), (ex + s * r * 0.6, cy + r * 0.25)]
        elif b == 'up':
            pts = [(ex - r * 0.8, cy - r * 0.35), (ex, cy - r * 0.65), (ex + r * 0.8, cy - r * 0.35)]
        elif b == 'sad':
            pts = [(ex - s * r * 0.8, cy + r * 0.2), (ex + s * r * 0.7, cy - r * 0.25)]
        elif b == 'flat':
            pts = [(ex - r * 0.8, cy + r * 0.12), (ex + r * 0.8, cy + r * 0.12)]
        elif b == 'sly':
            pts = [(ex - r * 0.8, cy - r * 0.1 * s), (ex + r * 0.8, cy + r * 0.12 * s)]
        else:
            pts = [(ex - r * 0.8, cy), (ex, cy - r * 0.22), (ex + r * 0.8, cy)]
        cv.line(pts, col, r * 0.32)


def mouth(cv, p, x, y, w):
    m = p['mouth']
    x = x + p['turn'] * w * 0.5
    if m == 'smile':
        cv.line(qbez((x - w, y - w * 0.1), (x, y + w * 0.7), (x + w, y - w * 0.1), 10), OL, w * 0.22)
    elif m == 'grin' or m == 'laugh':
        h = w * (0.9 if m == 'laugh' else 0.7)
        pts = qbez((x - w, y - w * 0.15), (x, y + h * 1.4), (x + w, y - w * 0.15), 12)
        cv.poly(pts, (120, 40, 40), OL, w * 0.16)
        cv.poly([(x - w * 0.75, y - w * 0.05), (x + w * 0.75, y - w * 0.05), (x + w * 0.6, y + w * 0.18), (x - w * 0.6, y + w * 0.18)], (255, 255, 255), None, 0)
        cv.ell(x, y + h * 0.5, w * 0.4, h * 0.2, (230, 110, 110), None, 0)
    elif m == 'smirk':
        cv.line(qbez((x - w * 0.8, y + w * 0.1), (x + w * 0.2, y + w * 0.45), (x + w, y - w * 0.3), 10), OL, w * 0.22)
    elif m == 'frown':
        cv.line(qbez((x - w * 0.8, y + w * 0.35), (x, y - w * 0.3), (x + w * 0.8, y + w * 0.35), 10), OL, w * 0.22)
    elif m == 'flat':
        cv.line([(x - w * 0.7, y + w * 0.12), (x + w * 0.7, y + w * 0.12)], OL, w * 0.22)
    elif m == 'o':
        cv.ell(x, y + w * 0.2, w * 0.35, w * 0.45, (110, 36, 36), OL, w * 0.14)
    elif m == 'chew':
        k = 0.5 + 0.5 * math.sin(p['t'] * 22)
        cv.ell(x, y + w * 0.15, w * 0.55, w * (0.12 + 0.25 * k), (110, 36, 36), OL, w * 0.14)
    elif m == 'innocent':
        cv.line(qbez((x - w * 0.55, y), (x, y + w * 0.4), (x + w * 0.55, y), 8), OL, w * 0.2)
    elif m == 'talk':
        k = 0.5 + 0.5 * math.sin(p['t'] * 17 + math.sin(p['t'] * 5) * 2)
        if k > 0.45:
            cv.ell(x, y + w * 0.15, w * 0.5, w * (0.12 + 0.35 * k), (110, 36, 36), OL, w * 0.14)
            cv.ell(x, y + w * (0.25 + 0.15 * k), w * 0.25, w * 0.1 * k, (230, 110, 110), None, 0)
        else:
            cv.line(qbez((x - w * 0.6, y), (x, y + w * 0.4), (x + w * 0.6, y), 8), OL, w * 0.2)
    elif m == 'cry' or m == 'wavy':
        pts = [(x - w * 0.7 + i * w * 0.2, y + w * 0.25 + (0.12 if i % 2 else -0.05) * w) for i in range(8)]
        cv.line(pts, OL, w * 0.18)
    elif m == 'tongue':
        cv.line(qbez((x - w, y - w * 0.1), (x, y + w * 0.7), (x + w, y - w * 0.1), 10), OL, w * 0.22)
        cv.ell(x + w * 0.2, y + w * 0.45, w * 0.28, w * 0.3, (235, 100, 120), OL, w * 0.12)
    elif m == 'wow':
        cv.ell(x, y + w * 0.3, w * 0.55, w * 0.7, (110, 36, 36), OL, w * 0.14)
        cv.ell(x, y + w * 0.6, w * 0.3, w * 0.18, (230, 110, 110), None, 0)


# ---------------------------------------------------------------- heads
def head_rabbit(cv, sp, p, hx, hy, R):
    t = p['turn']
    fur, white, inner, pink = sp['fur'], sp['belly'], (246, 168, 186), (240, 110, 150)
    back = p['back'] > 0.5
    tt = p['t']
    # ---- ears: long, tapered; left stands up, right flops over halfway (signature look)
    for s in (-1, 1):
        bx = hx + s * R * 0.4 + t * R * 0.25
        by = hy - R * 0.72
        wig = math.sin(tt * 2.3 + s) * 0.05 + p['tilt'] * 0.5
        L = R * 1.75
        if s < 0:
            ang = -0.16 + wig
            tip = (bx + math.sin(ang) * L, by - math.cos(ang) * L)
            mid = (bx + math.sin(ang) * L * 0.5, by - math.cos(ang) * L * 0.5)
            pts_c = [(bx, by), mid, tip]
        else:
            ang = 0.14 + wig * 0.5
            mid = (bx + math.sin(ang) * L * 0.55, by - math.cos(ang) * L * 0.55)
            flop = 1.9 + math.sin(tt * 3.1) * 0.12
            tip = (mid[0] + math.sin(flop) * L * 0.5, mid[1] - math.cos(flop) * L * 0.5)
            pts_c = [(bx, by), mid, tip]
        # build outline along polyline with width profile
        path = qbez(pts_c[0], pts_c[1], pts_c[2], 16) if s < 0 else (
            qbez(pts_c[0], (lerp(pts_c[0][0], pts_c[1][0], 0.6), lerp(pts_c[0][1], pts_c[1][1], 0.6)), pts_c[1], 8)
            + qbez(pts_c[1], (pts_c[1][0] + (pts_c[2][0] - pts_c[1][0]) * 0.1, pts_c[1][1] - R * 0.25), pts_c[2], 8)[1:])
        def band(wk, pth):
            Lp, Rp = [], []
            n = len(pth)
            for i, q in enumerate(pth):
                q2 = pth[min(i + 1, n - 1)]
                q1 = pth[max(i - 1, 0)]
                dx, dy = q2[0] - q1[0], q2[1] - q1[1]
                dl = math.hypot(dx, dy) or 1
                nx, ny = -dy / dl, dx / dl
                u = i / (n - 1)
                w = R * wk * (0.8 + 0.45 * math.sin(math.pi * u)) * (1 - 0.45 * u ** 2)
                Lp.append((q[0] + nx * w, q[1] + ny * w))
                Rp.append((q[0] - nx * w, q[1] - ny * w))
            # rounded tip
            q, q1 = pth[-1], pth[-2]
            dx, dy = q[0] - q1[0], q[1] - q1[1]
            dl = math.hypot(dx, dy) or 1
            dx, dy = dx / dl, dy / dl
            nx, ny = -dy, dx
            w = R * wk * 0.8 * 0.55
            cap = [(q[0] + nx * w * math.cos(a) + dx * w * math.sin(a), q[1] + ny * w * math.cos(a) + dy * w * math.sin(a))
                   for a in [j * math.pi / 8 for j in range(1, 8)]]
            return Lp + cap + Rp[::-1]
        cv.poly(band(0.25, path), fur, OL, 0.022)
        if not back:
            cv.poly(band(0.12, path[2:-1]), inner, None, 0)
    # ---- head: round, chubby cheeks
    cv.ell(hx, hy, R * 1.04, R * 0.94, fur, OL, 0.024)
    if not back:
        for s in (-1, 1):
            cv.ell(hx + s * R * 0.72 + t * R * 0.2, hy + R * 0.32, R * 0.42, R * 0.38, fur, None, 0)
        cv.line(ell_pts(hx, hy + R * 0.05, R * 1.04, R * 0.89, 0, 30, 0.25, math.pi - 0.25), OL, 0.024)
    # hair tuft on top (funny)
    for j, (ox, a) in enumerate([(-0.18, -0.5), (0.0, 0.0), (0.18, 0.5)]):
        x0 = hx + ox * R + t * R * 0.3
        cv.poly(qbez((x0 - R * 0.09, hy - R * 0.86), (x0 + math.sin(a) * R * 0.25, hy - R * 1.35), (x0 + R * 0.09, hy - R * 0.86), 8),
                fur, OL, 0.014)
    if back:
        return
    fx = hx + t * R * 0.45
    # white muzzle (two puffs) + forehead patch
    cv.ell(fx, hy - R * 0.08, R * 0.28, R * 0.42, shade(white, 0.99), None, 0)
    for s in (-1, 1):
        cv.ell(fx + s * R * 0.27, hy + R * 0.42, R * 0.36, R * 0.3, white, OL, 0.012)
    # blush
    for s in (-1, 1):
        cv.ell(fx + s * R * 0.7, hy + R * 0.3, R * 0.16, R * 0.1, (250, 160, 170), None, 0)
    # big eyes
    eyes(cv, sp, p, hx, hy - R * 0.12, R * 0.4, R * 0.27)
    brows(cv, sp, p, hx, hy - R * 0.58, R * 0.4, R * 0.24, (110, 66, 34))
    # mouth then buck teeth
    m = p['mouth']
    mouth(cv, p, hx, hy + R * 0.5, R * 0.26)
    if m not in ('o', 'wow', 'chew', 'cry', 'wavy'):
        ty = hy + R * (0.6 if m in ('grin', 'laugh') else 0.55)
        for s in (-1, 1):
            x0 = fx + s * R * 0.085
            cv.poly([(x0 - R * 0.08, ty), (x0 + R * 0.08, ty), (x0 + R * 0.075, ty + R * 0.24), (x0 - R * 0.075, ty + R * 0.24)],
                    (255, 255, 252), OL, 0.012)
    # pink heart nose
    cv.poly([(fx - R * 0.14, hy + R * 0.22), (fx + R * 0.14, hy + R * 0.22), (fx, hy + R * 0.38)], pink, OL, 0.012)
    cv.circ(fx - R * 0.05, hy + R * 0.25, R * 0.035, (255, 200, 220), None, 0, 8)
    # whiskers (twitch)
    tw = math.sin(tt * 7) * R * 0.03
    for s in (-1, 1):
        for j in (-1, 0, 1):
            cv.line([(fx + s * R * 0.45, hy + R * (0.4 + j * 0.07)),
                     (fx + s * R * 1.05, hy + R * (0.32 + j * 0.16) + tw)], OL, 0.008)
    # freckles
    for s in (-1, 1):
        for (ox, oy) in ((0.38, 0.38), (0.48, 0.48), (0.32, 0.5)):
            cv.circ(fx + s * R * ox, hy + R * oy, R * 0.025, (170, 110, 60), None, 0, 6)


def head_monkey(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    fur, tan = sp['fur'], sp['belly']
    for s in (-1, 1):
        ex = hx + s * R * (1.0 - 0.3 * abs(t)) + t * R * 0.2
        cv.circ(ex, hy + R * 0.05, R * 0.32, fur, OL, 0.02)
        cv.circ(ex, hy + R * 0.05, R * 0.18, tan, None, 0)
    cv.ell(hx, hy, R, R * 0.96, fur, OL, 0.022)
    for (ox, a) in ((-0.14, -0.5), (0.0, 0.0), (0.14, 0.5)):
        x0 = hx + ox * R
        cv.poly(qbez((x0 - R * 0.08, hy - R * 0.9), (x0 + math.sin(a) * R * 0.3, hy - R * 1.38), (x0 + R * 0.08, hy - R * 0.9), 8), fur, OL, 0.012)
    if back:
        return
    fx = hx + t * R * 0.3
    q = 1 - 0.3 * abs(t)
    # heart shaped face mask
    cv.ell(fx - R * 0.3 * q, hy - R * 0.08, R * 0.38 * q, R * 0.42, tan, None, 0)
    cv.ell(fx + R * 0.3 * q, hy - R * 0.08, R * 0.38 * q, R * 0.42, tan, None, 0)
    cv.ell(fx, hy + R * 0.38, R * 0.58 * q, R * 0.42, tan, None, 0)
    eyes(cv, sp, p, hx, hy - R * 0.14, R * 0.34, R * 0.27)
    brows(cv, sp, p, hx, hy - R * 0.56, R * 0.34, R * 0.22, (70, 40, 20))
    cv.ell(fx, hy + R * 0.2, R * 0.14, R * 0.08, (70, 44, 34), None, 0)
    for s_ in (-1, 1):
        cv.ell(fx + s_ * R * 0.55 * q, hy + R * 0.28, R * 0.13, R * 0.08, (236, 150, 130), None, 0)
    mouth(cv, p, hx, hy + R * 0.5, R * 0.32)


def head_rhino(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    g = sp['fur']
    for s in (-1, 1):
        ex = hx + s * R * 0.62 + t * R * 0.2
        cv.ell(ex, hy - R * 0.9, R * 0.16, R * 0.28, g, OL, 0.025, s * 0.45)
        cv.ell(ex, hy - R * 0.88, R * 0.07, R * 0.15, (200, 170, 176), None, 0, s * 0.45)
    cv.ell(hx, hy - R * 0.15, R * 0.95, R * 0.85, g, OL, 0.025)
    if back:
        return
    fx = hx + t * R * 0.4
    cv.ell(fx, hy + R * 0.55, R * 0.9, R * 0.6, shade(g, 1.1), OL, 0.025)
    # big central horn rising from the snout
    hb = hy + R * 0.25
    tipx = fx + R * 0.08 + t * R * 0.25
    cv.poly(qbez((fx - R * 0.3, hb), (fx - R * 0.2, hy - R * 0.35), (tipx, hy - R * 0.95), 8) +
            qbez((tipx, hy - R * 0.95), (fx + R * 0.12, hy - R * 0.3), (fx + R * 0.3, hb), 8),
            (240, 230, 208), OL, 0.024)
    cv.line(qbez((fx - R * 0.15, hy), (fx - R * 0.02, hy - R * 0.4), (tipx - R * 0.02, hy - R * 0.8), 6), (255, 250, 236), R * 0.06)
    for s in (-1, 1):
        cv.ell(fx + s * R * 0.36, hy + R * 0.6, R * 0.08, R * 0.055, (70, 70, 76), None, 0)
        # wrinkles
        cv.line(qbez((fx + s * R * 0.55, hy + R * 0.25), (fx + s * R * 0.7, hy + R * 0.35), (fx + s * R * 0.62, hy + R * 0.5), 5), shade(g, 0.75), R * 0.04)
    eyes(cv, sp, p, hx, hy - R * 0.32, R * 0.6, R * 0.13, R * 0.13)
    brows(cv, sp, p, hx, hy - R * 0.55, R * 0.6, R * 0.2, (70, 72, 80))
    mouth(cv, p, hx, hy + R * 0.82, R * 0.32)


def head_giraffe(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    for s in (-1, 1):
        ox = hx + s * R * 0.35 + t * R * 0.2
        cv.line([(ox, hy - R * 0.6), (ox + s * R * 0.1, hy - R * 1.4)], OL, R * 0.22)
        cv.line([(ox, hy - R * 0.6), (ox + s * R * 0.1, hy - R * 1.4)], f, R * 0.14)
        cv.circ(ox + s * R * 0.1, hy - R * 1.45, R * 0.15, (120, 80, 46), OL, 0.012)
        cv.ell(hx + s * R * 1.0 + t * R * 0.2, hy - R * 0.45, R * 0.38, R * 0.15, f, OL, 0.015, s * -0.4)
    if sp.get('female') and sp.get('acc') == 'flower':
        cv.circ(hx + R * 0.6, hy - R * 0.95, R * 0.22, (240, 110, 150), OL, 0.012)
        cv.circ(hx + R * 0.6, hy - R * 0.95, R * 0.08, (255, 220, 80), None, 0)
    cv.ell(hx, hy, R * 0.85, R * 0.9, f, OL, 0.02)
    cv.ell(hx - R * 0.3, hy - R * 0.4, R * 0.18, R * 0.12, (176, 116, 56), None, 0)
    if back:
        return
    fx = hx + t * R * 0.45
    cv.ell(fx, hy + R * 0.8, R * 0.62, R * 0.48, (244, 214, 160), OL, 0.02)
    for s in (-1, 1):
        cv.ell(fx + s * R * 0.2, hy + R * 0.82, R * 0.07, R * 0.05, (90, 60, 40), None, 0)
    eyes(cv, sp, p, hx, hy - R * 0.05, R * 0.42, R * 0.2)
    brows(cv, sp, p, hx, hy - R * 0.38, R * 0.42, R * 0.18)
    mouth(cv, p, hx, hy + R * 1.02, R * 0.25)


def head_panda(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    for s in (-1, 1):
        cv.circ(hx + s * R * 0.72 + t * R * 0.2, hy - R * 0.72, R * 0.3, (35, 35, 40), OL, 0.02)
    if sp.get('female'):
        cv.poly([(hx + R * 0.35, hy - R * 0.9), (hx + R * 0.85, hy - R * 1.2), (hx + R * 0.85, hy - R * 0.65)], (240, 120, 170), OL, 0.012)
        cv.poly([(hx + R * 0.35, hy - R * 0.9), (hx - R * 0.1, hy - R * 1.2), (hx - R * 0.1, hy - R * 0.65)], (240, 120, 170), OL, 0.012)
    cv.ell(hx, hy, R * 1.05, R * 0.95, sp['fur'], OL, 0.022)
    if back:
        return
    fx = hx + t * R * 0.4
    for s in (-1, 1):
        ex = hx + s * R * 0.4 * (1 - 0.35 * abs(t)) + t * R * 0.25
        cv.ell(ex, hy, R * 0.3, R * 0.36, (35, 35, 40), None, 0, s * 0.5)
    eyes(cv, sp, p, hx, hy - R * 0.02, R * 0.4, R * 0.15)
    brows(cv, sp, p, hx, hy - R * 0.42, R * 0.4, R * 0.18, (60, 60, 64))
    cv.ell(fx, hy + R * 0.38, R * 0.14, R * 0.09, (30, 30, 34), None, 0)
    mouth(cv, p, hx, hy + R * 0.55, R * 0.22)


def head_elephant(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    g = sp['fur']
    flap = math.sin(p['t'] * 3) * 0.08
    up = 0.0
    for (a0_, a1_) in sp.get('ears_up', ()):
        if a0_ <= p['t'] < a1_:
            up = min(1.0, (p['t'] - a0_) / 0.3, (a1_ - p['t']) / 0.3)
            flap = math.sin(p['t'] * 14) * 0.12 * up
    for s in (-1, 1):
        ex_, ey_ = hx + s * R * (1.05 + 0.25 * up) + t * R * 0.2, hy - R * 0.85 * up
        k_ = 1.0 + 0.45 * up
        cv.ell(ex_, ey_, R * 0.7 * k_, R * 0.85 * k_, g, OL, 0.025, s * (0.2 + flap + 1.05 * up))
        cv.ell(ex_, ey_, R * 0.48 * k_, R * 0.62 * k_, (214, 170, 186), None, 0, s * (0.2 + flap + 1.05 * up))
    cv.ell(hx, hy, R * 0.85, R * 0.88, g, OL, 0.025)
    baby = sp.get('baby')
    if baby:
        # tuft of hair + big pink bow
        for a in (-0.4, 0.0, 0.4):
            cv.line(qbez((hx, hy - R * 0.82), (hx + math.sin(a) * R * 0.3, hy - R * 1.15), (hx + math.sin(a) * R * 0.45, hy - R * 1.05), 6), OL, R * 0.06)
        bc = (246, 110, 170)
        bx_ = hx + R * 0.5
        cv.poly([(bx_, hy - R * 0.72), (bx_ - R * 0.42, hy - R * 1.0), (bx_ - R * 0.42, hy - R * 0.44)], bc, OL, 0.012)
        cv.poly([(bx_, hy - R * 0.72), (bx_ + R * 0.42, hy - R * 1.0), (bx_ + R * 0.42, hy - R * 0.44)], bc, OL, 0.012)
        cv.circ(bx_, hy - R * 0.72, R * 0.12, shade(bc, 0.85), OL, 0.01)
    elif sp.get('female'):
        cv.circ(hx + R * 0.45, hy - R * 0.75, R * 0.18, (250, 200, 80), OL, 0.012)
    if back:
        return
    fx = hx + t * R * 0.45
    sw = math.sin(p['t'] * 2.2) * 0.15
    cv.limb(qbez((fx, hy + R * 0.25), (fx + R * 0.1, hy + R * 1.0), (fx + R * (0.45 + sw), hy + R * 1.25), 10), g, R * 0.3, OL, 0.022)
    if baby:
        for s_ in (-1, 1):
            cv.ell(fx + s_ * R * 0.55, hy + R * 0.25, R * 0.16, R * 0.1, (250, 160, 190), None, 0)
        eyes(cv, sp, p, hx, hy - R * 0.12, R * 0.36, R * 0.24)
        brows(cv, sp, p, hx, hy - R * 0.52, R * 0.38, R * 0.18)
        mouth(cv, p, hx - R * 0.32, hy + R * 0.5, R * 0.2)
    elif sp.get('bigeyes'):
        # Gappu (EP010): big expressive eyes, pink cheeks, wide mouth beside the trunk
        for s_ in (-1, 1):
            cv.ell(fx + s_ * R * 0.6, hy + R * 0.3, R * 0.14, R * 0.09, (246, 160, 180), None, 0)
        eyes(cv, sp, p, hx, hy - R * 0.14, R * 0.38, R * 0.22)
        brows(cv, sp, p, hx, hy - R * 0.55, R * 0.4, R * 0.2)
        mouth(cv, p, hx - R * 0.34, hy + R * 0.55, R * 0.22)
    else:
        eyes(cv, sp, p, hx, hy - R * 0.1, R * 0.36, R * 0.15)
        brows(cv, sp, p, hx, hy - R * 0.42, R * 0.38, R * 0.16)
        mouth(cv, p, hx - R * 0.3, hy + R * 0.55, R * 0.18)
    if sp.get('cap'):
        # Gappu's red cap with a little yellow button on top and a brim to the front
        cc = sp['cap']
        cv.poly(ell_pts(hx, hy - R * 0.55, R * 0.8, R * 0.62, 0, 24, math.pi, 2 * math.pi), cc, OL, 0.022)
        cv.line([(hx - R * 0.1, hy - R * 1.12), (hx - R * 0.28, hy - R * 0.6)], shade(cc, 1.25), R * 0.08)
        cv.ell(hx + t * R * 0.4, hy - R * 0.55, R * 0.88, R * 0.14, shade(cc, 0.8), OL, 0.018)
        cv.circ(hx, hy - R * 1.17, R * 0.12, (250, 210, 60), OL, 0.012, 10)


def head_zebra(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    for s in (-1, 1):
        cv.ell(hx + s * R * 0.55 + t * R * 0.2, hy - R * 0.9, R * 0.16, R * 0.38, sp['fur'], OL, 0.015, s * 0.3)
    cv.poly([(hx - R * 0.2, hy - R * 1.1), (hx + R * 0.2, hy - R * 1.1), (hx + R * 0.1, hy - R * 0.5), (hx - R * 0.1, hy - R * 0.5)], (40, 40, 40), None, 0)
    cv.ell(hx, hy, R * 0.82, R * 0.9, sp['fur'], OL, 0.02)
    for k in range(3):
        cv.line([(hx - R * 0.7, hy - R * 0.5 + k * R * 0.35), (hx - R * 0.35, hy - R * 0.4 + k * R * 0.35)], (40, 40, 40), R * 0.12)
        cv.line([(hx + R * 0.7, hy - R * 0.5 + k * R * 0.35), (hx + R * 0.35, hy - R * 0.4 + k * R * 0.35)], (40, 40, 40), R * 0.12)
    if back:
        return
    fx = hx + t * R * 0.45
    cv.ell(fx, hy + R * 0.8, R * 0.55, R * 0.42, (60, 60, 64), OL, 0.02)
    eyes(cv, sp, p, hx, hy - R * 0.1, R * 0.4, R * 0.19)
    brows(cv, sp, p, hx, hy - R * 0.42, R * 0.4, R * 0.17)
    mouth(cv, p, hx, hy + R * 0.9, R * 0.22)


def head_fox(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    for s in (-1, 1):
        ex = hx + s * R * 0.6 + t * R * 0.2
        cv.poly([(ex - R * 0.32, hy - R * 0.5), (ex + s * R * 0.15, hy - R * 1.45), (ex + R * 0.32, hy - R * 0.5)], f, OL, 0.018)
        cv.poly([(ex - R * 0.15, hy - R * 0.6), (ex + s * R * 0.1, hy - R * 1.15), (ex + R * 0.15, hy - R * 0.6)], (60, 40, 30), None, 0)
    cv.ell(hx, hy, R, R * 0.9, f, OL, 0.02)
    if back:
        return
    fx = hx + t * R * 0.45
    cv.poly([(fx - R * 0.9, hy + R * 0.1), (fx, hy + R * 0.9), (fx + R * 0.9, hy + R * 0.1), (fx, hy + R * 0.35)], sp['belly'], None, 0)
    cv.ell(fx, hy + R * 0.55, R * 0.12, R * 0.08, (30, 24, 22), None, 0)
    eyes(cv, sp, p, hx, hy - R * 0.1, R * 0.4, R * 0.18)
    brows(cv, sp, p, hx, hy - R * 0.42, R * 0.4, R * 0.17)
    mouth(cv, p, hx, hy + R * 0.7, R * 0.2)


def head_deer(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    if not sp.get('female'):
        for s in (-1, 1):
            bx = hx + s * R * 0.4
            cv.line([(bx, hy - R * 0.7), (bx + s * R * 0.4, hy - R * 1.6), (bx + s * R * 0.8, hy - R * 2.0)], (120, 84, 50), R * 0.13)
            cv.line([(bx + s * R * 0.3, hy - R * 1.35), (bx + s * R * 0.05, hy - R * 1.85)], (120, 84, 50), R * 0.11)
            cv.line([(bx + s * R * 0.55, hy - R * 1.75), (bx + s * R * 0.95, hy - R * 1.6)], (120, 84, 50), R * 0.1)
    for s in (-1, 1):
        cv.ell(hx + s * R * 0.95 + t * R * 0.2, hy - R * 0.45, R * 0.42, R * 0.18, f, OL, 0.015, s * -0.5)
    cv.ell(hx, hy, R * 0.85, R * 0.9, f, OL, 0.02)
    if sp.get('female'):
        cv.circ(hx - R * 0.5, hy - R * 0.75, R * 0.2, (250, 250, 250), OL, 0.012)
        cv.circ(hx - R * 0.5, hy - R * 0.75, R * 0.08, (255, 210, 60), None, 0)
    if back:
        return
    fx = hx + t * R * 0.45
    cv.ell(fx, hy + R * 0.6, R * 0.5, R * 0.36, sp['belly'], None, 0)
    cv.ell(fx, hy + R * 0.42, R * 0.14, R * 0.09, (40, 30, 26), None, 0)
    eyes(cv, sp, p, hx, hy - R * 0.1, R * 0.4, R * 0.2)
    brows(cv, sp, p, hx, hy - R * 0.45, R * 0.4, R * 0.17)
    mouth(cv, p, hx, hy + R * 0.7, R * 0.2)


def head_hippo(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    for s in (-1, 1):
        cv.ell(hx + s * R * 0.6 + t * R * 0.2, hy - R * 0.8, R * 0.15, R * 0.12, f, OL, 0.015)
    cv.ell(hx, hy - R * 0.15, R * 0.85, R * 0.75, f, OL, 0.022)
    if sp.get('female'):
        cv.circ(hx + R * 0.4, hy - R * 0.85, R * 0.16, (255, 120, 150), OL, 0.012)
    if back:
        return
    fx = hx + t * R * 0.4
    cv.ell(fx, hy + R * 0.45, R * 1.05, R * 0.6, shade(f, 1.1), OL, 0.022)
    for s in (-1, 1):
        cv.ell(fx + s * R * 0.4, hy + R * 0.25, R * 0.09, R * 0.06, (90, 60, 90), None, 0)
    eyes(cv, sp, p, hx, hy - R * 0.38, R * 0.38, R * 0.15)
    brows(cv, sp, p, hx, hy - R * 0.62, R * 0.38, R * 0.15)
    mouth(cv, p, hx, hy + R * 0.68, R * 0.38)


def head_magpie(cv, sp, p, hx, hy, R):
    """Chamko Magpie (EP007): glossy black head with a blue sheen, white cheek spot, grey hooked beak,
    golden bottle-cap crown (loves shiny things)"""
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    cv.ell(hx, hy, R * 0.98, R, f, OL, 0.02)
    cv.ell(hx - R * 0.35, hy - R * 0.45, R * 0.35, R * 0.18, (70, 96, 170), None, 0, -0.5)
    # bottle-cap crown
    cx, cy = hx + t * R * 0.1, hy - R * 0.86
    pts = []
    for k in range(13):
        a = math.pi + k * math.pi / 12
        rr = R * (0.62 if k % 2 == 0 else 0.48)
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.75 + R * 0.12))
    cv.poly(pts, (250, 200, 50), OL, 0.012)
    cv.ell(cx - R * 0.12, cy - R * 0.02, R * 0.08, R * 0.04, (255, 244, 180), None, 0)
    if back:
        return
    fx = hx + t * R * 0.5
    for s_ in (-1, 1):
        cv.ell(hx + s_ * R * 0.55 + t * R * 0.3, hy + R * 0.3, R * 0.2, R * 0.16, (250, 250, 252), None, 0)
    eyes(cv, sp, p, hx, hy - R * 0.12, R * 0.42, R * 0.24)
    brows(cv, sp, p, hx, hy - R * 0.5, R * 0.42, R * 0.2, (250, 250, 252))
    cv.poly([(fx - R * 0.24, hy + R * 0.12), (fx + R * 0.24, hy + R * 0.12), (fx + R * 0.12 + t * R * 0.25, hy + R * 0.7),
             (fx + t * R * 0.3, hy + R * 0.82)], (150, 150, 162), OL, 0.012)
    if p['mouth'] in ('o', 'grin', 'laugh', 'wow'):
        cv.poly([(fx - R * 0.17, hy + R * 0.32), (fx + R * 0.17, hy + R * 0.32), (fx, hy + R * 0.5)], (150, 40, 50), None, 0)


def head_parrot(cv, sp, p, hx, hy, R):
    if sp.get('magpie'):
        return head_magpie(cv, sp, p, hx, hy, R)
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    for k in range(3):
        cv.ell(hx - R * 0.2 + k * R * 0.2, hy - R * 1.0, R * 0.1, R * 0.3, (230, 60, 50), OL, 0.01, -0.4 + k * 0.4)
    cv.ell(hx, hy, R * 0.95, R, f, OL, 0.02)
    if back:
        return
    fx = hx + t * R * 0.5
    eyes(cv, sp, p, hx, hy - R * 0.15, R * 0.42, R * 0.22)
    cv.poly([(fx - R * 0.25, hy + R * 0.15), (fx + R * 0.25, hy + R * 0.15), (fx + R * 0.05, hy + R * 0.75)], (250, 190, 50), OL, 0.012)
    if p['mouth'] in ('o', 'grin', 'laugh'):
        cv.poly([(fx - R * 0.18, hy + R * 0.32), (fx + R * 0.18, hy + R * 0.32), (fx, hy + R * 0.48)], (120, 40, 40), None, 0)


def head_smallmonkey(cv, sp, p, hx, hy, R):
    head_monkey(cv, sp, p, hx, hy, R)
    if sp.get('bow') and p['back'] < 0.5:
        # little bow on the head (EP010 baby Chhupi)
        bc = sp['bow']
        bx_, by_ = hx + R * 0.5, hy - R * 0.95
        cv.poly([(bx_, by_), (bx_ - R * 0.7, by_ - R * 0.45), (bx_ - R * 0.7, by_ + R * 0.42)], bc, OL, 0.012)
        cv.poly([(bx_, by_), (bx_ + R * 0.7, by_ - R * 0.45), (bx_ + R * 0.7, by_ + R * 0.42)], bc, OL, 0.012)
        cv.circ(bx_, by_, R * 0.14, shade(bc, 0.85), OL, 0.008, 10)


def head_lion(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    mane = (196, 112, 44)
    puff = 1.0
    for (a0, a1) in sp.get('mane_puff', ()):
        if a0 <= p['t'] < a1:
            puff = 1.0 + 0.45 * min(1.0, (p['t'] - a0) / 0.3, (a1 - p['t']) / 0.6)
    tt_ = p['t']
    dis = any(a0 <= tt_ < a1 for (a0, a1) in sp.get('disguise', ()))
    wet = any(a0 <= tt_ < a1 for (a0, a1) in sp.get('mane_wet', ()))
    cap = any(a0 <= tt_ < a1 for (a0, a1) in sp.get('traffic_cap', ()))
    if dis:
        # squeezed under the hat... until it POPS out
        puff = 0.62
        for (a0, a1) in sp.get('mane_pop', ()):
            if a0 <= tt_ < a1:
                u = min(1.0, (tt_ - a0) / 0.15, (a1 - tt_) / 0.4)
                puff = 0.62 + 0.8 * u
    if wet:
        # soaked mane: hangs down flat and thin, dripping
        wc = shade(mane, 0.7)
        for k in range(9):
            a = math.pi * (0.05 + 0.9 * k / 8)
            x0 = hx + math.cos(math.pi + a) * R * 0.95
            cv.ell(x0 + t * R * 0.1, hy + R * 0.25 - math.sin(a) * R * 0.55, R * 0.16, R * 0.62, wc, OL, 0.014)
    else:
        for k in range(14):
            a = k * 2 * math.pi / 14 + 0.1
            cv.circ(hx + math.cos(a) * R * 1.05 * puff + t * R * 0.1, hy + math.sin(a) * R * 1.0 * puff - R * 0.2 * (puff - 1), R * 0.42 * puff, shade(mane, 0.92 + 0.08 * (k % 2)), OL, 0.018, 14)
    if sp.get('acc') == 'crown' and not dis and not cap and not any(a0 <= p['t'] < a1 for (a0, a1) in sp.get('acc_off', ())):
        cv.push(); cv.tr(hx, hy - R * 1.25); cv.sc(1.4); IT.draw_item(cv, 'crown'); cv.pop()
    cv.ell(hx, hy, R * 0.92, R * 0.9, sp['fur'], OL, 0.022)
    if back:
        return
    for s_ in (-1, 1):
        cv.circ(hx + s_ * R * 0.7 + t * R * 0.2, hy - R * 0.7, R * 0.2, sp['fur'], OL, 0.015)
    fx = hx + t * R * 0.4
    cv.ell(fx, hy + R * 0.42, R * 0.5, R * 0.36, sp['belly'], None, 0)
    cv.poly([(fx - R * 0.17, hy + R * 0.18), (fx + R * 0.17, hy + R * 0.18), (fx, hy + R * 0.34)], (120, 70, 50), OL, 0.01)
    if dis and p['eyes'] not in ('wide', 'dizzy'):
        # big black sunglasses
        for s_ in (-1, 1):
            ex = hx + s_ * R * 0.38 * (1 - 0.35 * abs(t)) + t * R * 0.23
            cv.ell(ex, hy - R * 0.12, R * 0.3, R * 0.22, (24, 24, 30), OL, 0.012)
            cv.ell(ex - R * 0.1, hy - R * 0.2, R * 0.08, R * 0.05, (120, 130, 150), None, 0)
        cv.line([(hx - R * 0.1 + t * R * 0.23, hy - R * 0.14), (hx + R * 0.1 + t * R * 0.23, hy - R * 0.14)], (24, 24, 30), R * 0.06)
    else:
        eyes(cv, sp, p, hx, hy - R * 0.12, R * 0.38, R * 0.17)
    brows(cv, sp, p, hx, hy - R * 0.42, R * 0.4, R * 0.18, (150, 80, 30))
    mouth(cv, p, hx, hy + R * 0.5, R * 0.25)
    if wet:
        for k in range(3):
            ph = (tt_ * 1.7 + k * 0.33) % 1
            cv.circ(hx + (k - 1) * R * 0.7, hy + R * (0.6 + ph * 1.2), R * 0.06, (130, 190, 240), None, 0, 8)
    if dis:
        # brown detective hat (it lifts when the mane pops)
        lift = (puff - 0.62) * R * 1.4
        hc = (110, 80, 54)
        cv.ell(hx, hy - R * 0.68 - lift, R * 1.05, R * 0.17, hc, OL, 0.016)
        cv.poly([(hx - R * 0.6, hy - R * 0.7 - lift), (hx - R * 0.5, hy - R * 1.3 - lift), (hx + R * 0.5, hy - R * 1.3 - lift),
                 (hx + R * 0.6, hy - R * 0.7 - lift)], hc, OL, 0.016)
        cv.line([(hx - R * 0.58, hy - R * 0.82 - lift), (hx + R * 0.58, hy - R * 0.82 - lift)], (40, 30, 24), R * 0.12)
    if cap:
        cc = (40, 70, 160)
        cv.poly(ell_pts(hx, hy - R * 0.72, R * 0.62, R * 0.45, 0, 20, math.pi, 2 * math.pi), cc, OL, 0.016)
        cv.ell(hx + t * R * 0.3, hy - R * 0.72, R * 0.7, R * 0.12, (24, 30, 60), OL, 0.014)
        cv.circ(hx, hy - R * 0.95, R * 0.12, (250, 210, 60), OL, 0.01, 10)


def head_dog(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    ear = sp.get('ear', shade(f, 0.62))
    flop = math.sin(p['t'] * 3.0) * 0.06
    for s_ in (-1, 1):
        ex = hx + s_ * R * 0.82 + t * R * 0.15
        cv.ell(ex, hy + R * 0.18, R * 0.3, R * 0.62, ear, OL, 0.02, s_ * (0.25 + flop))
    cv.ell(hx, hy, R * 0.95, R * 0.9, f, OL, 0.022)
    if sp.get('patch') and not back:
        cv.ell(hx - R * 0.42 + t * R * 0.3, hy - R * 0.2, R * 0.3, R * 0.28, sp['patch'], None, 0)
    if sp.get('female') and not back:
        cv.circ(hx + R * 0.55, hy - R * 0.78, R * 0.2, (240, 80, 120), OL, 0.012, 12)
    if back:
        return
    fx = hx + t * R * 0.45
    cv.ell(fx, hy + R * 0.4, R * 0.55, R * 0.4, sp['belly'], OL, 0.016)
    cv.ell(fx, hy + R * 0.16, R * 0.2, R * 0.14, (40, 30, 30), OL, 0.012)
    cv.circ(fx - R * 0.06, hy + R * 0.12, R * 0.05, (120, 110, 110), None, 0, 8)
    eyes(cv, sp, p, hx, hy - R * 0.2, R * 0.36, R * 0.2)
    brows(cv, sp, p, hx, hy - R * 0.55, R * 0.38, R * 0.18)
    m = p['mouth']
    mouth(cv, p, fx - t * R * 0.25, hy + R * 0.5, R * 0.2)
    if m in ('grin', 'laugh', 'smile', 'tongue') and sp.get('tongue', True):
        cv.ell(fx + R * 0.08, hy + R * 0.66, R * 0.1, R * 0.14, (240, 110, 130), OL, 0.01)


def head_redpanda(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    wh = (252, 248, 240)
    for s_ in (-1, 1):
        ex = hx + s_ * R * 0.72 + t * R * 0.15
        cv.poly([(ex - R * 0.32, hy - R * 0.45), (ex + s_ * R * 0.05, hy - R * 1.12), (ex + R * 0.32, hy - R * 0.45)], wh, OL, 0.016)
        cv.poly([(ex - R * 0.18, hy - R * 0.55), (ex + s_ * R * 0.04, hy - R * 0.95), (ex + R * 0.18, hy - R * 0.55)], (60, 36, 28), None, 0)
    cv.ell(hx, hy, R * 1.0, R * 0.9, f, OL, 0.02)
    if back:
        return
    fx = hx + t * R * 0.4
    for s_ in (-1, 1):
        # white cheeks + eyebrow spots + dark tear stripes
        cv.ell(fx + s_ * R * 0.5, hy + R * 0.35, R * 0.34, R * 0.28, wh, None, 0)
        cv.ell(fx + s_ * R * 0.36, hy - R * 0.5, R * 0.13, R * 0.08, wh, None, 0)
        cv.line([(fx + s_ * R * 0.36, hy + R * 0.05), (fx + s_ * R * 0.3, hy + R * 0.55)], (150, 60, 30), R * 0.12)
    cv.ell(fx, hy + R * 0.42, R * 0.32, R * 0.24, wh, None, 0)
    cv.ell(fx, hy + R * 0.28, R * 0.12, R * 0.08, (30, 24, 22), None, 0)
    eyes(cv, sp, p, hx, hy - R * 0.12, R * 0.38, R * 0.2)
    brows(cv, sp, p, hx, hy - R * 0.5, R * 0.38, R * 0.15, (120, 50, 24))
    mouth(cv, p, fx, hy + R * 0.58, R * 0.18)
    if sp.get('bow'):
        bc = sp['bow']
        bx_, by_ = hx - R * 0.55, hy - R * 0.75
        cv.poly([(bx_, by_), (bx_ - R * 0.4, by_ - R * 0.28), (bx_ - R * 0.4, by_ + R * 0.26)], bc, OL, 0.01)
        cv.poly([(bx_, by_), (bx_ + R * 0.4, by_ - R * 0.28), (bx_ + R * 0.4, by_ + R * 0.26)], bc, OL, 0.01)
        cv.circ(bx_, by_, R * 0.12, shade(bc, 0.85), OL, 0.008, 10)


def head_human(cv, sp, p, hx, hy, R):
    """simple friendly cartoon person (background extras)"""
    t = p['turn']
    back = p['back'] > 0.5
    hair = sp.get('hair', (50, 34, 24))
    hs = sp.get('hairstyle', 0)
    if hs == 2 or sp.get('female'):
        # long hair behind the head / pony tail
        cv.ell(hx - t * R * 0.2, hy + R * 0.25, R * 1.0, R * 1.1, hair, OL, 0.015)
    for s_ in (-1, 1):
        cv.circ(hx + s_ * R * 0.95 + t * R * 0.1, hy + R * 0.05, R * 0.2, sp['fur'], OL, 0.012, 10)
    cv.ell(hx, hy, R * 0.9, R, sp['fur'], OL, 0.018)
    # hair cap on top
    cv.poly(ell_pts(hx, hy - R * 0.1, R * 0.95, R * 0.95, 0, 20, math.pi * 1.0, math.pi * 2.0), hair, OL, 0.015)
    if hs == 1:
        cv.poly([(hx - R * 0.9, hy - R * 0.4), (hx + R * 0.9, hy - R * 0.4), (hx + R * 1.2, hy - R * 0.3), (hx - R * 0.9, hy - R * 0.3)],
                sp.get('capc', (40, 90, 200)), OL, 0.012)
        cv.poly(ell_pts(hx, hy - R * 0.4, R * 0.92, R * 0.75, 0, 18, math.pi, 2 * math.pi), sp.get('capc', (40, 90, 200)), OL, 0.015)
    if back:
        return
    fx = hx + t * R * 0.4
    eyes(cv, sp, p, fx, hy, R * 0.32, R * 0.13)
    cv.line([(fx + R * 0.04, hy + R * 0.12), (fx + R * 0.1, hy + R * 0.32)], shade(sp['fur'], 0.75), R * 0.1)
    mouth(cv, p, fx, hy + R * 0.55, R * 0.25)


def head_owl(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    for s_ in (-1, 1):
        cv.poly([(hx + s_ * R * 0.5, hy - R * 0.7), (hx + s_ * R * 0.95, hy - R * 1.25), (hx + s_ * R * 0.9, hy - R * 0.45)], f, OL, 0.015)
    cv.ell(hx, hy, R * 1.05, R * 0.95, f, OL, 0.022)
    if back:
        return
    fx = hx + t * R * 0.35
    for s_ in (-1, 1):
        cv.circ(fx + s_ * R * 0.42, hy - R * 0.05, R * 0.4, sp['belly'], None, 0)
    eyes(cv, sp, p, hx, hy - R * 0.05, R * 0.42, R * 0.26)
    brows(cv, sp, p, hx, hy - R * 0.45, R * 0.42, R * 0.2)
    cv.poly([(fx - R * 0.12, hy + R * 0.25), (fx + R * 0.12, hy + R * 0.25), (fx, hy + R * 0.55)], (240, 170, 50), OL, 0.012)
    if sp.get('acc') == 'glasses':
        for s_ in (-1, 1):
            cv.line(ell_pts(fx + s_ * R * 0.42, hy - R * 0.05, R * 0.36, R * 0.36, 0, 24), (60, 50, 40), R * 0.06)
        cv.line([(fx - R * 0.08, hy - R * 0.1), (fx + R * 0.08, hy - R * 0.1)], (60, 50, 40), R * 0.06)


SHELL = (138, 96, 52)
SCUTE = (178, 132, 70)


def turtle_shell(cv, sp, x, y, rx, ry, pattern):
    """big brown turtle shell (dome) with a lighter rim and hexagon scutes"""
    cv.ell(x, y, rx * 1.06, ry * 1.04, shade(SHELL, 0.82), OL, 0.024)
    cv.ell(x, y, rx * 0.9, ry * 0.9, SHELL, None, 0)
    if pattern:
        for (ox, oy, r) in ((0, 0, 0.26), (-0.42, -0.3, 0.2), (0.42, -0.3, 0.2), (-0.42, 0.32, 0.2), (0.42, 0.32, 0.2),
                            (0, -0.56, 0.18), (0, 0.58, 0.18)):
            pts = [(x + ox * rx + math.cos(a) * r * rx, y + oy * ry + math.sin(a) * r * ry * 0.95)
                   for a in [j * math.pi / 3 + math.pi / 6 for j in range(6)]]
            cv.poly(pts, SCUTE, shade(SHELL, 0.7), 0.012)
    else:
        # rim notches visible around the body
        for j in range(12):
            a = j * math.pi / 6
            cv.line([(x + math.cos(a) * rx * 0.9, y + math.sin(a) * ry * 0.9),
                     (x + math.cos(a) * rx * 1.04, y + math.sin(a) * ry * 1.02)], shade(SHELL, 0.62), 0.012)


def head_turtle(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    cv.ell(hx, hy, R * 0.98, R * 0.88, sp['fur'], OL, 0.02)
    if sp.get('acc') == 'headband':
        cv.poly(ell_pts(hx, hy - R * 0.5, R * 0.93, R * 0.2, 0, 24), (220, 46, 52), OL, 0.012)
        cv.line([(hx - R * 0.85, hy - R * 0.5), (hx + R * 0.85, hy - R * 0.5)], (250, 250, 250), R * 0.07)
        if not back:
            sx_ = -1 if t >= 0 else 1
            for d_ in (-0.12, 0.12):
                cv.poly([(hx + sx_ * R * 0.85, hy - R * 0.5), (hx + sx_ * R * 1.35, hy - R * (0.45 - d_ * 2)),
                         (hx + sx_ * R * 1.3, hy - R * (0.3 - d_ * 2))], (220, 46, 52), OL, 0.01)
    if back:
        return
    for s_ in (-1, 1):
        cv.circ(hx + t * R * 0.4 + s_ * R * 0.18, hy + R * 0.12, R * 0.04, shade(sp['fur'], 0.6), None, 0, 6)
    fx = hx + t * R * 0.4
    eyes(cv, sp, p, hx, hy - R * 0.12, R * 0.4, R * 0.25)
    brows(cv, sp, p, hx, hy - R * 0.62 + (0.0 if sp.get('acc') != 'headband' else R * 0.02), R * 0.4, R * 0.18)
    mouth(cv, p, hx, hy + R * 0.4, R * 0.3)
    for s_ in (-1, 1):
        cv.circ(fx + s_ * R * 0.55, hy + R * 0.25, R * 0.12, (240, 160, 150), None, 0, 8)


def head_croc2(cv, sp, p, hx, hy, R):
    """Snappy (EP017): unmistakable crocodile - eyes on bumps on top, LONG wide snout with nostrils at the end, zig-zag
    teeth along both jaws (one loose front tooth / gap), scaly ridge bumps."""
    t = p['turn']
    back = p['back'] > 0.5
    g = sp['fur']
    dk = shade(g, 0.8)
    # back ridge bumps behind the head
    for j in range(3):
        cv.circ(hx - t * R * 0.4 + (j - 1) * R * 0.32, hy - R * 0.62, R * 0.16, dk, OL, 0.012, 10)
    cv.ell(hx, hy - R * 0.1, R * 0.95, R * 0.72, g, OL, 0.022)
    for s_ in (-1, 1):
        cv.circ(hx + s_ * R * 0.46 + t * R * 0.3, hy - R * 0.62, R * 0.36, g, OL, 0.018, 18)
    if back:
        return
    fx = hx + t * R * 0.75
    sy0, sy1 = hy + R * 0.05, hy + R * 1.45
    sw = R * (0.72 - 0.1 * abs(t))
    # long snout
    pts = [(hx + t * R * 0.2 - sw * 1.05, sy0), (hx + t * R * 0.2 + sw * 1.05, sy0)]
    pts += [(fx + sw * 0.85 + math.cos(a) * sw * 0.1, sy1 - R * 0.25 + math.sin(a) * R * 0.25) for a in [i * 0.3 for i in range(0, 6)]]
    pts += ell_pts(fx, sy1 - R * 0.2, sw * 0.9, R * 0.3, 0, 12, 0, math.pi)
    pts += [(fx - sw * 0.85, sy1 - R * 0.25)]
    cv.poly(pts, shade(g, 1.06), OL, 0.022)
    # scale dots on the snout
    for (ox, oy) in ((-0.3, 0.35), (0.25, 0.5), (-0.05, 0.75), (0.35, 0.9), (-0.38, 0.95)):
        cv.circ(lerp(hx + t * R * 0.2, fx, oy) + ox * sw, hy + R * oy * 1.1, R * 0.05, dk, None, 0, 8)
    # nostrils at the tip
    for s_ in (-1, 1):
        cv.ell(fx + s_ * sw * 0.32, sy1 - R * 0.32, R * 0.08, R * 0.055, (40, 70, 30), None, 0)
    # jaw line + teeth along both sides
    op = p['mouth'] in ('o', 'wow', 'grin', 'laugh', 'talk', 'chew', 'cry')
    my = sy1 - R * 0.04
    if op:
        oh = R * (0.32 if p['mouth'] in ('o', 'wow', 'laugh') else 0.2)
        cv.poly(ell_pts(fx, my, sw * 0.8, oh, 0, 16, 0, math.pi) + [(fx - sw * 0.8, my)], (150, 50, 60), OL, 0.014)
        cv.ell(fx, my + oh * 0.55, sw * 0.4, oh * 0.35, (240, 110, 120), None, 0)
    else:
        sm = 0.25 if p['mouth'] in ('smile', 'smirk', 'innocent') else (-0.15 if p['mouth'] in ('frown', 'cry') else 0.05)
        cv.line(qbez((fx - sw * 0.95, my - R * sm * 0.6), (fx, my + R * sm), (fx + sw * 0.95, my - R * sm * 0.6), 12), OL, R * 0.07)
    tout = sp.get('tooth_out')
    wob = any(a0 <= p['t'] < a1 for (a0, a1) in sp.get('wobble', ()))
    for j in range(-3, 4):
        if j == 0:
            if tout is not None and p['t'] >= tout:
                continue
            ang = math.sin(p['t'] * 26) * 0.5 if wob else 0.22
            cv.push(); cv.tr(fx, my); cv.rot(ang)
            cv.poly([(-R * 0.1, -R * 0.02), (R * 0.1, -R * 0.02), (R * 0.01, R * 0.24)], (255, 255, 246), OL, 0.009)
            cv.pop()
            continue
        tx = fx + j * sw * 0.27
        cv.poly([(tx - R * 0.06, my - R * 0.01), (tx + R * 0.06, my - R * 0.01), (tx, my + R * 0.12)], (255, 255, 246), OL, 0.006)
        if abs(j) == 3:
            cv.poly([(tx - R * 0.05, my - R * 0.02), (tx + R * 0.05, my - R * 0.02), (tx, my - R * 0.14)], (255, 255, 246), OL, 0.006)
    p2 = dict(p)
    eyes(cv, sp, p2, hx + t * R * 0.05, hy - R * 0.62, R * 0.46, R * 0.25)
    brows(cv, sp, p, hx + t * R * 0.05, hy - R * 0.98, R * 0.46, R * 0.22)
    if sp.get('shades_up'):
        for s_ in (-1, 1):
            cv.ell(hx + s_ * R * 0.4 + t * R * 0.2, hy - R * 1.12, R * 0.27, R * 0.15, (40, 40, 60), OL, 0.012)
            cv.ell(hx + s_ * R * 0.46 + t * R * 0.2, hy - R * 1.16, R * 0.09, R * 0.04, (120, 200, 250), None, 0)
        cv.line([(hx - R * 0.16 + t * R * 0.2, hy - R * 1.14), (hx + R * 0.16 + t * R * 0.2, hy - R * 1.14)], (40, 40, 60), R * 0.06)


def head_crocodile(cv, sp, p, hx, hy, R):
    if sp.get('snout'):
        return head_croc2(cv, sp, p, hx, hy, R)
    t = p['turn']
    back = p['back'] > 0.5
    g = sp['fur']
    for s_ in (-1, 1):
        cv.circ(hx + s_ * R * 0.45 + t * R * 0.2, hy - R * 0.7, R * 0.32, g, OL, 0.018)
    cv.ell(hx, hy, R * 0.9, R * 0.8, g, OL, 0.022)
    if back:
        return
    fx = hx + t * R * 0.5
    cv.ell(fx, hy + R * 0.75, R * 0.75, R * 0.48, shade(g, 1.08), OL, 0.022)
    tout = sp.get('tooth_out')
    for k in range(5):
        if k == 2 and tout is not None:
            if p['t'] >= tout:
                continue            # gap where the tooth was (Snappy, EP017)
            wob = any(a0 <= p['t'] < a1 for (a0, a1) in sp.get('wobble', ()))
            ang = math.sin(p['t'] * 26) * 0.45 if wob else 0.18
            cv.push(); cv.tr(fx - R * 0.5 + k * R * 0.25 + R * 0.1, hy + R * 0.95); cv.rot(ang)
            cv.poly([(-R * 0.13, 0), (R * 0.13, 0), (R * 0.02, R * 0.24)], (255, 255, 246), OL, 0.008)
            cv.pop()
            continue
        cv.poly([(fx - R * 0.5 + k * R * 0.25, hy + R * 0.95), (fx - R * 0.4 + k * R * 0.25, hy + R * 1.08), (fx - R * 0.3 + k * R * 0.25, hy + R * 0.95)], (250, 250, 240), OL, 0.006)
    for s_ in (-1, 1):
        cv.ell(fx + s_ * R * 0.25, hy + R * 0.5, R * 0.07, R * 0.05, (50, 80, 40), None, 0)
    p2 = dict(p); p2['turn'] = t
    eyes(cv, sp, p2, hx, hy - R * 0.7, R * 0.45, R * 0.2)
    brows(cv, sp, p, hx, hy - R * 1.0, R * 0.45, R * 0.18)
    mouth(cv, p, hx, hy + R * 0.92, R * 0.38)
    if sp.get('shades_up'):
        # surfer sunglasses pushed up on the head
        for s_ in (-1, 1):
            cv.ell(hx + s_ * R * 0.4 + t * R * 0.2, hy - R * 1.08, R * 0.24, R * 0.15, (40, 40, 60), OL, 0.012)
            cv.ell(hx + s_ * R * 0.46 + t * R * 0.2, hy - R * 1.12, R * 0.08, R * 0.04, (120, 200, 250), None, 0)
        cv.line([(hx - R * 0.18 + t * R * 0.2, hy - R * 1.1), (hx + R * 0.18 + t * R * 0.2, hy - R * 1.1)], (40, 40, 60), R * 0.06)


def head_bear(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    for s_ in (-1, 1):
        cv.circ(hx + s_ * R * 0.75 + t * R * 0.2, hy - R * 0.72, R * 0.3, f, OL, 0.02)
        cv.circ(hx + s_ * R * 0.75 + t * R * 0.2, hy - R * 0.72, R * 0.15, sp['belly'], None, 0)
    cv.ell(hx, hy, R, R * 0.92, f, OL, 0.022)
    if back:
        return
    fx = hx + t * R * 0.4
    cv.ell(fx, hy + R * 0.42, R * 0.5, R * 0.38, sp['belly'], OL, 0.015)
    cv.ell(fx, hy + R * 0.25, R * 0.16, R * 0.11, (50, 34, 28), None, 0)
    eyes(cv, sp, p, hx, hy - R * 0.15, R * 0.38, R * 0.16)
    brows(cv, sp, p, hx, hy - R * 0.45, R * 0.4, R * 0.17)
    mouth(cv, p, hx, hy + R * 0.52, R * 0.24)


def head_penguin(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    cv.ell(hx, hy, R * 1.02, R * 0.95, sp['fur'], OL, 0.022)
    if back:
        return
    fx = hx + t * R * 0.4
    # white heart-shaped face mask
    for s_ in (-1, 1):
        cv.circ(fx + s_ * R * 0.36, hy - R * 0.02, R * 0.5, (252, 252, 255), None, 0)
    cv.ell(fx, hy + R * 0.32, R * 0.62, R * 0.42, (252, 252, 255), None, 0)
    eyes(cv, sp, p, hx, hy - R * 0.08, R * 0.38, R * 0.24)
    brows(cv, sp, p, hx, hy - R * 0.48, R * 0.4, R * 0.18)
    m = p['mouth']
    op = m in ('o', 'wow', 'grin', 'laugh', 'talk', 'chew')
    beak = (250, 156, 40)
    cv.poly([(fx - R * 0.22, hy + R * 0.26), (fx + R * 0.22, hy + R * 0.26), (fx, hy + R * (0.5 if not op else 0.44))], beak, OL, 0.012)
    if op:
        cv.poly([(fx - R * 0.18, hy + R * 0.5), (fx + R * 0.18, hy + R * 0.5), (fx, hy + R * 0.72)], shade(beak, 0.85), OL, 0.012)
        cv.ell(fx, hy + R * 0.49, R * 0.1, R * 0.05, (150, 50, 50), None, 0)
    elif m in ('tongue',):
        cv.ell(fx + R * 0.05, hy + R * 0.55, R * 0.09, R * 0.1, (235, 100, 120), OL, 0.008)
    for s_ in (-1, 1):
        cv.circ(fx + s_ * R * 0.62, hy + R * 0.22, R * 0.12, (250, 160, 170), None, 0, 8)
    if sp.get('acc') == 'scarf':
        pass


def head_polarbear(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    for s_ in (-1, 1):
        cv.circ(hx + s_ * R * 0.7 + t * R * 0.2, hy - R * 0.68, R * 0.24, f, OL, 0.02)
        cv.circ(hx + s_ * R * 0.7 + t * R * 0.2, hy - R * 0.68, R * 0.12, (226, 214, 214), None, 0)
    cv.ell(hx, hy, R * 1.0, R * 0.9, f, OL, 0.022)
    if sp.get('acc') == 'earmuffs':
        band = (60, 130, 220)
        cv.line(ell_pts(hx, hy - R * 0.1, R * 1.0, R * 0.95, 0, 20, math.pi * 1.1, math.pi * 1.9), band, R * 0.13)
        for s_ in (-1, 1):
            if back or True:
                cv.circ(hx + s_ * R * 0.98 + t * R * 0.15, hy - R * 0.1, R * 0.3, (90, 160, 240), OL, 0.016)
                cv.circ(hx + s_ * R * 0.98 + t * R * 0.15, hy - R * 0.16, R * 0.12, (170, 210, 255), None, 0)
    if back:
        return
    fx = hx + t * R * 0.4
    cv.ell(fx, hy + R * 0.4, R * 0.5, R * 0.38, shade(f, 0.97), OL, 0.014)
    cv.ell(fx, hy + R * 0.22, R * 0.17, R * 0.12, (30, 28, 32), None, 0)
    cv.circ(fx - R * 0.05, hy + R * 0.18, R * 0.04, (120, 120, 130), None, 0, 6)
    eyes(cv, sp, p, hx, hy - R * 0.15, R * 0.38, R * 0.17)
    brows(cv, sp, p, hx, hy - R * 0.46, R * 0.4, R * 0.17)
    mouth(cv, p, hx, hy + R * 0.52, R * 0.24)


def head_walrus(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    cv.ell(hx, hy, R * 1.05, R * 0.92, f, OL, 0.022)
    if sp.get('acc') == 'cap':
        cv.poly(ell_pts(hx, hy - R * 0.55, R * 0.82, R * 0.55, 0, 20, math.pi, 2 * math.pi), (40, 90, 160), OL, 0.016)
        cv.poly([(hx - R * 0.85, hy - R * 0.55), (hx + R * 0.85, hy - R * 0.55), (hx + R * 0.95, hy - R * 0.45),
                 (hx - R * 0.95, hy - R * 0.45)], (240, 200, 60), OL, 0.012)
        cv.circ(hx, hy - R * 1.12, R * 0.12, (250, 250, 250), OL, 0.01)
    if back:
        return
    fx = hx + t * R * 0.45
    eyes(cv, sp, p, hx, hy - R * 0.2, R * 0.36, R * 0.15)
    brows(cv, sp, p, hx, hy - R * 0.44, R * 0.38, R * 0.16)
    # long white tusks
    m = p['mouth']
    for s_ in (-1, 1):
        cv.poly([(fx + s_ * R * 0.3, hy + R * 0.5), (fx + s_ * R * 0.12, hy + R * 0.5),
                 (fx + s_ * R * 0.2, hy + R * 1.35)], (252, 248, 232), OL, 0.012)
    if m in ('o', 'wow', 'laugh', 'grin', 'talk', 'chew'):
        cv.ell(fx, hy + R * 0.62, R * 0.2, R * 0.2, (110, 36, 36), OL, 0.01)
    # whisker muzzle pads
    for s_ in (-1, 1):
        cv.circ(fx + s_ * R * 0.26, hy + R * 0.32, R * 0.32, shade(f, 1.12), OL, 0.014)
        for j in range(3):
            cv.circ(fx + s_ * R * (0.18 + 0.12 * j), hy + R * (0.28 + 0.07 * (j % 2)), R * 0.03, (90, 60, 40), None, 0, 6)
        cv.line([(fx + s_ * R * 0.45, hy + R * 0.3), (fx + s_ * R * 0.85, hy + R * 0.22)], (60, 40, 30), R * 0.03)
        cv.line([(fx + s_ * R * 0.45, hy + R * 0.38), (fx + s_ * R * 0.85, hy + R * 0.42)], (60, 40, 30), R * 0.03)
    cv.ell(fx, hy + R * 0.12, R * 0.13, R * 0.08, (60, 40, 30), None, 0)


def head_ostrich(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    skin = sp['legcol']
    cv.ell(hx, hy, R * 1.05, R * 0.98, skin, OL, 0.018)
    for k in range(4):
        cv.ell(hx - R * 0.3 + k * R * 0.2, hy - R * 0.95, R * 0.12, R * 0.22, (90, 66, 54), None, 0, -0.5 + k * 0.33)
    if sp.get('acc') == 'flowerhat':
        cv.poly(ell_pts(hx, hy - R * 0.62, R * 0.95, R * 0.28, 0, 20), (250, 150, 190), OL, 0.012)
        cv.poly(ell_pts(hx, hy - R * 0.85, R * 0.55, R * 0.42, 0, 20, math.pi, 2 * math.pi), (250, 170, 205), OL, 0.012)
        fx_ = hx + R * 0.45
        for a in range(5):
            cv.circ(fx_ + math.cos(a * 1.256) * R * 0.18, hy - R * 0.85 + math.sin(a * 1.256) * R * 0.18, R * 0.12, (255, 255, 255), None, 0, 8)
        cv.circ(fx_, hy - R * 0.85, R * 0.1, (255, 210, 60), None, 0, 8)
    if back:
        return
    fx = hx + t * R * 0.5
    p2 = dict(p)
    eyes(cv, sp, p2, hx, hy - R * 0.08, R * 0.45, R * 0.3)
    if sp.get('female') and p['eyes'] not in ('closed', 'happy'):
        for s_ in (-1, 1):
            ex = hx + s_ * R * 0.45 * (1 - 0.35 * abs(t)) + t * R * 0.27
            for j in range(3):
                a = -1.1 - j * 0.35
                cv.line([(ex + s_ * R * 0.18, hy - R * 0.32), (ex + s_ * R * (0.18 + 0.2 * math.cos(-a)), hy - R * (0.32 + 0.22 * math.sin(-a)))], OL, R * 0.06)
    brows(cv, sp, p, hx, hy - R * 0.5, R * 0.45, R * 0.16)
    beak = (240, 170, 80)
    op = p['mouth'] in ('o', 'wow', 'grin', 'laugh', 'talk')
    cv.poly([(fx - R * 0.42, hy + R * 0.3), (fx + R * 0.42, hy + R * 0.3), (fx + R * 0.1, hy + R * (0.62 if not op else 0.5))], beak, OL, 0.01)
    if op:
        cv.poly([(fx - R * 0.32, hy + R * 0.58), (fx + R * 0.32, hy + R * 0.58), (fx + R * 0.05, hy + R * 0.85)], shade(beak, 0.85), OL, 0.01)


def head_chick(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    cv.line(qbez((hx + R * 0.05, hy - R * 0.9), (hx + R * 0.5, hy - R * 1.6), (hx + R * 0.05, hy - R * 1.45), 10), shade(f, 0.85), R * 0.12)
    cv.line(qbez((hx - R * 0.1, hy - R * 0.9), (hx - R * 0.3, hy - R * 1.4), (hx - R * 0.45, hy - R * 1.2), 8), shade(f, 0.85), R * 0.1)
    cv.ell(hx, hy, R * 1.05, R * 1.0, f, OL, 0.018)
    if back:
        return
    fx = hx + t * R * 0.4
    eyes(cv, sp, p, hx, hy - R * 0.08, R * 0.42, R * 0.3)
    brows(cv, sp, p, hx, hy - R * 0.55, R * 0.42, R * 0.18)
    op = p['mouth'] in ('o', 'wow', 'grin', 'laugh', 'talk', 'chew')
    beak = (250, 150, 40)
    cv.poly([(fx - R * 0.22, hy + R * 0.3), (fx + R * 0.22, hy + R * 0.3), (fx, hy + R * (0.55 if not op else 0.45))], beak, OL, 0.01)
    if op:
        cv.poly([(fx - R * 0.18, hy + R * 0.5), (fx + R * 0.18, hy + R * 0.5), (fx, hy + R * 0.7)], shade(beak, 0.85), OL, 0.01)
    for s_ in (-1, 1):
        cv.circ(fx + s_ * R * 0.62, hy + R * 0.28, R * 0.13, (255, 160, 150), None, 0, 8)


def draw_snowman_costume(cv, sp, p, cx, hipY):
    """polar bear hiding inside a snowman: three snow balls, stick arms that follow the arm pose, peep eyes"""
    snow, edge = (252, 253, 255), (170, 190, 215)
    b1 = (cx, hipY - 0.28, 0.62)
    b2 = (cx, hipY - 1.05, 0.46)
    b3 = (cx, hipY - 1.62, 0.34)
    for (x, y, r) in (b1, b2, b3):
        cv.circ(x, y, r, snow, OL, 0.022)
        cv.ell(x - r * 0.3, y - r * 0.35, r * 0.35, r * 0.2, (255, 255, 255), None, 0)
        cv.line(ell_pts(x, y, r * 0.96, r * 0.96, 0, 16, 0.2, math.pi - 0.2), edge, 0.02)
    # stick arms follow the actor's arm angles
    for s_, key in ((-1, 'armL'), (1, 'armR')):
        a1, a2 = p[key]
        sx, sy = cx + s_ * 0.4, b2[1] - 0.05
        ex = sx + s_ * math.sin(a1) * 0.5
        ey = sy + math.cos(a1) * 0.5
        cv.line([(sx, sy), (ex, ey)], (110, 74, 42), 0.05)
        cv.line([(ex, ey), (ex + s_ * 0.12, ey - 0.12)], (110, 74, 42), 0.035)
        cv.line([(ex, ey), (ex + s_ * 0.16, ey + 0.04)], (110, 74, 42), 0.035)
    # buttons
    for k in range(3):
        cv.circ(cx, b2[1] - 0.22 + k * 0.2, 0.045, (40, 40, 50), None, 0, 8)
    x, y, r = b3
    t = p['turn'] * r * 0.4
    # eyes: real bear eyes peeking through (they blink & widen)
    eyes(cv, sp, p, x + t * 0.2, y - r * 0.15, r * 0.36, r * 0.17)
    m = p['mouth']
    if m in ('o', 'wow'):
        cv.ell(x + t, y + r * 0.5, r * 0.14, r * 0.17, (40, 40, 50), None, 0)
    else:
        for k in range(5):
            cv.circ(x + t + (k - 2) * r * 0.16, y + r * 0.42 + abs(k - 2) * -r * 0.06, r * 0.04, (40, 40, 50), None, 0, 6)
    cv.poly([(x + t, y + r * 0.08), (x + t, y + r * 0.26), (x + t + r * 0.85, y + r * 0.2)], (250, 130, 30), OL, 0.012)
    # red bucket hat
    cv.poly([(x - r * 0.55, y - r * 0.82), (x + r * 0.55, y - r * 0.82), (x + r * 0.42, y - r * 1.5),
             (x - r * 0.42, y - r * 1.5)], (214, 50, 50), OL, 0.016)
    cv.poly([(x - r * 0.75, y - r * 0.82), (x + r * 0.75, y - r * 0.82), (x + r * 0.75, y - r * 0.7),
             (x - r * 0.75, y - r * 0.7)], (180, 36, 36), OL, 0.012)
    # scarf
    cv.poly([(x - r * 0.75, y + r * 0.85), (x + r * 0.75, y + r * 0.85), (x + r * 0.7, y + r * 1.1),
             (x - r * 0.7, y + r * 1.1)], (60, 150, 90), OL, 0.012)
    cv.poly([(x + r * 0.35, y + r * 1.0), (x + r * 0.6, y + r * 1.0), (x + r * 0.7, y + r * 1.8),
             (x + r * 0.42, y + r * 1.8)], (60, 150, 90), OL, 0.012)


def head_meerkat(cv, sp, p, hx, hy, R):
    """Meeko Meerkat: pointy sandy face, big dark eye patches, tiny ears, dark nose"""
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    for s_ in (-1, 1):
        cv.circ(hx + s_ * R * 0.78 + t * R * 0.15, hy - R * 0.35, R * 0.2, shade(f, 0.8), OL, 0.012)
    cv.ell(hx, hy, R * 0.92, R, f, OL, 0.02)
    cv.ell(hx, hy - R * 0.55, R * 0.4, R * 0.2, shade(f, 0.88), None, 0)
    if sp.get('acc') == 'cap':
        cv.poly(ell_pts(hx, hy - R * 0.62, R * 0.78, R * 0.5, 0, 20, math.pi, 2 * math.pi), (70, 140, 70), OL, 0.014)
        cv.poly([(hx - R * 0.1 + t * R * 0.4, hy - R * 0.66), (hx + R * 0.95 + t * R * 0.4, hy - R * 0.62),
                 (hx + R * 0.95 + t * R * 0.4, hy - R * 0.54), (hx - R * 0.1 + t * R * 0.4, hy - R * 0.56)], (50, 110, 54), OL, 0.012)
        cv.circ(hx, hy - R * 1.12, R * 0.1, (250, 210, 60), OL, 0.01)
    if back:
        return
    fx = hx + t * R * 0.45
    cv.poly([(fx - R * 0.7, hy + R * 0.05), (fx, hy + R * 0.95), (fx + R * 0.7, hy + R * 0.05)], sp['belly'], None, 0)
    for s_ in (-1, 1):
        cv.ell(hx + s_ * R * 0.4 + t * R * 0.3, hy - R * 0.05, R * 0.33, R * 0.3, (90, 64, 44), None, 0, s_ * 0.5)
    eyes(cv, sp, p, hx, hy - R * 0.05, R * 0.4, R * 0.22)
    brows(cv, sp, p, hx, hy - R * 0.45, R * 0.4, R * 0.18)
    cv.ell(fx, hy + R * 0.72, R * 0.13, R * 0.09, (40, 28, 24), None, 0)
    mouth(cv, p, hx, hy + R * 0.86, R * 0.18)


HEADS = dict(ostrich=head_ostrich, chick=head_chick, penguin=head_penguin, polarbear=head_polarbear, walrus=head_walrus, rabbit=head_rabbit, monkey=head_monkey, rhino=head_rhino, giraffe=head_giraffe,
             panda=head_panda, elephant=head_elephant, zebra=head_zebra, fox=head_fox,
             deer=head_deer, hippo=head_hippo, parrot=head_parrot, smallmonkey=head_smallmonkey,
             lion=head_lion, owl=head_owl, dog=head_dog, human=head_human, redpanda=head_redpanda, meerkat=head_meerkat, snake=None, turtle=head_turtle, crocodile=head_crocodile, bear=head_bear)

# ---------------------------------------------------------------- props
def draw_prop(cv, kind, x, y, ang, sz=1.0):
    cv.push()
    cv.tr(x, y)
    cv.rot(ang)
    cv.sc(sz)
    if kind == 'card':
        cv.poly([(-0.09, -0.06), (0.09, -0.06), (0.09, 0.06), (-0.09, 0.06)], (252, 244, 214), OL, 0.012)
        cv.poly([(-0.07, -0.045), (0.07, -0.045), (0.07, 0.045), (-0.07, 0.045)], (252, 244, 214), (214, 160, 40), 0.008)
        cv.circ(0, 0, 0.022, (230, 80, 90), None, 0)
    elif kind == 'card_st':
        cv.poly([(-0.09, -0.06), (0.09, -0.06), (0.09, 0.06), (-0.09, 0.06)], (252, 244, 214), OL, 0.012)
        cv.poly([(-0.07, -0.045), (0.07, -0.045), (0.07, 0.045), (-0.07, 0.045)], (252, 244, 214), (214, 160, 40), 0.008)
        cv.circ(0.02, 0.0, 0.035, (60, 140, 70), (40, 100, 50), 0.008)
    elif kind == 'clipboard':
        cv.poly([(-0.16, -0.22), (0.16, -0.22), (0.16, 0.22), (-0.16, 0.22)], (170, 120, 70), OL, 0.018)
        cv.poly([(-0.12, -0.16), (0.12, -0.16), (0.12, 0.19), (-0.12, 0.19)], (250, 250, 244), None, 0)
        for k in range(4):
            cv.line([(-0.09, -0.1 + k * 0.07), (0.09, -0.1 + k * 0.07)], (150, 150, 170), 0.012)
        cv.poly([(-0.06, -0.25), (0.06, -0.25), (0.06, -0.19), (-0.06, -0.19)], (190, 190, 196), OL, 0.01)
    elif kind == 'clipboard_card':
        draw_prop(cv, 'clipboard', 0, 0, 0)
        draw_prop(cv, 'card', 0, 0.02, 0.05, 1.1)
    elif kind == 'clipboard_card_st':
        draw_prop(cv, 'clipboard', 0, 0, 0)
        draw_prop(cv, 'card_st', 0, 0.02, 0.05, 1.1)
    elif kind == 'stamp':
        cv.poly([(-0.035, -0.2), (0.035, -0.2), (0.03, -0.05), (-0.03, -0.05)], (150, 100, 56), OL, 0.012)
        cv.circ(0, -0.22, 0.05, (150, 100, 56), OL, 0.012)
        cv.poly([(-0.08, -0.05), (0.08, -0.05), (0.08, 0.02), (-0.08, 0.02)], (120, 80, 46), OL, 0.012)
        cv.poly([(-0.08, 0.02), (0.08, 0.02), (0.08, 0.04), (-0.08, 0.04)], (60, 140, 70), None, 0)
    elif kind not in ('banana', 'banana_bit'):
        IT.draw_item(cv, kind)
    elif kind == 'banana' or kind == 'banana_bit':
        pts = qbez((-0.14, -0.04), (0.0, 0.12), (0.14, -0.06), 10)
        pts2 = qbez((0.13, -0.1), (0.0, 0.04), (-0.13, -0.09), 10)
        if kind == 'banana_bit':
            pts = pts[:7]
            pts2 = pts2[4:]
        cv.poly(pts + pts2, (252, 214, 50), OL, 0.012)
        cv.line([(0.13, -0.08), (0.17, -0.12)], (110, 80, 40), 0.025)
    cv.pop()


# ---------------------------------------------------------------- body
def draw_snake(cv, sp, p):
    """Silku Snake (EP009): stands upright on a 3-ring coil; S-curved body, yellow belly strip, dark-green diamond
    spots, big round head with huge eyes, forked tongue flick, red bow tie. The TAIL TIP is his 'hand' and follows
    the right-arm pose (point, hold_up, carry, reach ...) and holds items (hold(..., 'R')).
    sp['flat'] = [(t0, t1, length, dir)] lies stretched flat on the ground (bridge gag), head at the `dir` end.
    sp['tailfx'] = [(t0, t1, mult)] makes the tail-hand longer (lasso gag)."""
    t = p['turn']
    back = p['back'] > 0.5
    T = p['t']
    fur, belly = sp['fur'], sp['belly']
    dark = shade(fur, 0.7)
    R = sp['headR']
    H = sp['H']
    for (a0, a1, L, dr) in sp.get('flat', ()):
        if a0 <= T < a1:
            n = 26
            pts = []
            for i in range(n + 1):
                u = i / n
                pts.append((-dr * L / 2 + dr * L * u, -0.13 + 0.03 * math.sin(u * 9 + T * 3)))
            cv.limb(pts, fur, 0.26, OL, 0.022)
            cv.line([(x, y + 0.05) for x, y in pts], belly, 0.06)
            for i in range(2, n - 1, 3):
                cv.poly([(pts[i][0] - 0.06, pts[i][1] - 0.02), (pts[i][0], pts[i][1] - 0.08), (pts[i][0] + 0.06, pts[i][1] - 0.02),
                         (pts[i][0], pts[i][1] + 0.04)], dark, None, 0)
            hx, hy = pts[-1][0] + dr * 0.15, -0.32
            snake_head(cv, sp, p, hx, hy, R, dr * 0.5, back)
            return
    sw = p['wamt'] * 0.06 * math.sin(p['walk'] * 1.0) + 0.02 * math.sin(T * 1.7)
    # coil rings (bottom first)
    rings = [(0.0, 0.5, 0.15), (-0.23, 0.43, 0.14), (-0.43, 0.34, 0.13)]
    for i, (y, w, h) in enumerate(rings):
        cv.ell(sw * i * 0.5, y - h * 0.6, w, h, fur, OL, 0.02)
        if not back:
            cv.ell(sw * i * 0.5, y - h * 0.35, w * 0.7, h * 0.4, belly, None, 0)
        for j in range(4):
            a = j * 1.4 + i
            cv.poly([(sw * i * 0.5 + math.cos(a) * w * 0.8 - 0.04, y - h * 0.8), (sw * i * 0.5 + math.cos(a) * w * 0.8, y - h * 1.15),
                     (sw * i * 0.5 + math.cos(a) * w * 0.8 + 0.04, y - h * 0.8)], dark, None, 0)
    # tail-hand: comes out of the bottom coil on the right side and follows armR
    a1, a2 = p['armR']
    mult = 1.0
    for (b0, b1, mm) in sp.get('tailfx', ()):
        if b0 <= T < b1:
            mult = 1.0 + (mm - 1.0) * min(1.0, (T - b0) / 0.3, (b1 - T) / 0.3)
    al = sp['arm'] * mult
    base = (0.44, -0.12)
    e = (base[0] + math.sin(a1) * al * 0.5, base[1] - 0.25 + math.cos(a1) * al * 0.5)
    hnd = (e[0] + math.sin(a1 + a2) * al * 0.5, e[1] + math.cos(a1 + a2) * al * 0.5)
    e = (e[0], min(e[1], -0.12))
    hnd = (hnd[0] + max(0.0, hnd[1] + 0.06) * 0.8, min(hnd[1], -0.06))
    tpts = qbez(base, (base[0] + 0.25, base[1] - 0.05), e, 8) + qbez(e, ((e[0] + hnd[0]) / 2 + 0.03, (e[1] + hnd[1]) / 2), hnd, 8)[1:]
    n_ = len(tpts) - 1
    for pas in (0, 1):
        for i in range(n_):
            w = 0.12 * (1 - i / n_) + 0.035
            cv.line([tpts[i], tpts[i + 1]], OL if pas == 0 else fur, w + (0.03 if pas == 0 else 0.0))
    for i in range(2, n_, 3):
        cv.circ(tpts[i][0], tpts[i][1], 0.02, shade(fur, 0.7), None, 0, 8)
    cv.circ(hnd[0], hnd[1], 0.03, fur, None, 0, 10)
    if p['hold'].get('R'):
        draw_prop(cv, p['hold']['R'], hnd[0] + 0.03, hnd[1] - 0.03, -0.3, 1.0)
    # upright S-curved body
    top = -(H - R * 1.6)
    by0 = -0.5
    pts = bez((sw, by0), (sw - 0.22, lerp(by0, top, 0.35)), (sw + 0.22 + t * 0.05, lerp(by0, top, 0.7)), (sw * 1.5 + t * 0.08, top), 18)
    cv.limb(pts, fur, 0.34, OL, 0.022)
    if not back:
        cv.limb([(x + t * 0.03, y) for x, y in pts], belly, 0.16, None, 0)
        for i in range(2, len(pts) - 2, 2):
            cv.line([(pts[i][0] - 0.06 + t * 0.03, pts[i][1]), (pts[i][0] + 0.06 + t * 0.03, pts[i][1])], shade(belly, 0.82), 0.012)
    for i in range(1, len(pts) - 1, 3):
        sx_ = -1 if (i // 3) % 2 else 1
        if back or True:
            cx_, cy_ = pts[i][0] + sx_ * 0.1, pts[i][1]
            cv.poly([(cx_ - 0.045, cy_), (cx_, cy_ - 0.05), (cx_ + 0.045, cy_), (cx_, cy_ + 0.05)], dark, None, 0)
    hx, hy = pts[-1][0], pts[-1][1] - R * 0.55
    if p['tilt']:
        cv.push(); cv.tr(hx, hy); cv.rot(p['tilt']); snake_head(cv, sp, p, 0, 0, R, t, back); cv.pop()
    else:
        snake_head(cv, sp, p, hx, hy, R, t, back)


def snake_head(cv, sp, p, hx, hy, R, t, back):
    fur, belly = sp['fur'], sp['belly']
    if not back and sp.get('acc') == 'bowtie':
        by_ = hy + R * 0.95
        cv.poly([(hx, by_), (hx - R * 0.42, by_ - R * 0.22), (hx - R * 0.42, by_ + R * 0.22)], (220, 50, 60), OL, 0.012)
        cv.poly([(hx, by_), (hx + R * 0.42, by_ - R * 0.22), (hx + R * 0.42, by_ + R * 0.22)], (220, 50, 60), OL, 0.012)
        cv.circ(hx, by_, R * 0.1, (240, 80, 90), OL, 0.01, 10)
    cv.ell(hx, hy, R * 1.15, R * 0.92, fur, OL, 0.02)
    cv.ell(hx - R * 0.35, hy - R * 0.5, R * 0.35, R * 0.16, shade(fur, 1.18), None, 0, -0.2)
    if back:
        return
    fx = hx + t * R * 0.4
    cv.ell(fx, hy + R * 0.45, R * 0.75, R * 0.38, belly, None, 0)
    for s_ in (-1, 1):
        cv.circ(fx + s_ * R * 0.18, hy + R * 0.28, R * 0.05, shade(fur, 0.55), None, 0, 8)
    eyes(cv, sp, p, hx, hy - R * 0.22, R * 0.48, R * 0.3)
    brows(cv, sp, p, hx, hy - R * 0.66, R * 0.48, R * 0.22)
    m = p['mouth']
    flick = (p['t'] * 0.7) % 3.0 < 0.35 or m == 'tongue'
    if flick and m not in ('wow', 'o', 'laugh', 'grin', 'cry', 'wavy'):
        x0, y0 = fx, hy + R * 0.62
        cv.line([(x0, y0), (x0, y0 + R * 0.45)], (220, 50, 70), R * 0.08)
        cv.line([(x0, y0 + R * 0.45), (x0 - R * 0.12, y0 + R * 0.62)], (220, 50, 70), R * 0.07)
        cv.line([(x0, y0 + R * 0.45), (x0 + R * 0.12, y0 + R * 0.62)], (220, 50, 70), R * 0.07)
    q = dict(p)
    if m == 'tongue':
        q['mouth'] = 'smile'
    mouth(cv, q, hx, hy + R * 0.5, R * 0.45)


def draw_char(cv, sp, p):
    k = sp['kind']
    Hh = sp['H']
    leg, bH, bw, R = sp['leg'], sp['bodyH'], sp['bw'], sp['headR']
    t = p['turn']
    back = p['back'] > 0.5
    fur = sp['fur']
    legcol = sp['legcol'] or fur
    cv.push()
    # squash around feet
    if p['squash'] != 1:
        cv.sc(1 / math.sqrt(p['squash']), p['squash'])
    sit = p['sit']
    lift = sit * leg * 0.9
    cv.tr(0, -p['bob'] + lift)
    if p['lean']:
        cv.rot(p['lean'])
    if k == 'snake':
        draw_snake(cv, sp, p)
        cv.pop()
        return
    if k == 'cloud':
        draw_cloud(cv, sp, p)
        cv.pop()
        return
    if k in ('fish', 'shark', 'seahorse', 'starfish'):
        from .reefchars import draw_reef
        draw_reef(cv, sp, p)
        cv.pop()
        return
    if k in ('octopus', 'crab'):
        from .seachars import draw_octopus, draw_crab
        (draw_octopus if k == 'octopus' else draw_crab)(cv, sp, p)
        cv.pop()
        return
    if k == 'hedgehog' and any(a0 <= p['t'] < a1 for (a0, a1) in sp.get('ball', ())):
        draw_hedgeball(cv, sp, p)
        cv.pop()
        return

    hipY = -leg
    topY = -(leg + bH)
    cx = 0.0
    bwx = bw * (1 - 0.25 * abs(t))

    # ---- tail behind (front view)
    def tail():
        wag = math.sin(p['t'] * 3 + p['tail']) * 0.12
        if k == 'monkey' or k == 'smallmonkey':
            sx = -0.6 if t >= 0 else 0.6
            base = (cx + sx * bwx * 0.3, hipY + 0.02)
            pts = bez(base, (base[0] + sx * 0.35, base[1] + 0.25), (base[0] + sx * (0.65 + wag), base[1] - 0.25),
                      (base[0] + sx * 0.4, base[1] - 0.6 - wag), 18)
            cv.limb(pts, fur, sp['limb'] * 0.6)
            cv.circ(pts[-1][0], pts[-1][1], sp['limb'] * 0.33, fur, None, 0)
        elif k == 'rabbit' and (abs(t) > 0.3 or back):
            sx = (-1 if t >= 0 else 1) * (0 if back else 1)
            px_, py_ = cx + sx * bwx * 0.5, hipY - 0.05
            for (ox, oy, r) in ((0, 0, 0.085), (sx * 0.05, -0.045, 0.06), (sx * 0.045, 0.045, 0.06), (sx * 0.085, 0.0, 0.05)):
                cv.circ(px_ + ox, py_ + oy, r, sp['belly'], OL, 0.015, 16)
        elif k == 'fox':
            pts = bez((cx + 0.1, hipY), (cx + 0.4, hipY + 0.1), (cx + 0.5 + wag, hipY - 0.15), (cx + 0.38, hipY - 0.35), 12)
            cv.limb(pts, fur, 0.15)
            cv.circ(pts[-1][0], pts[-1][1], 0.07, (250, 240, 230), None, 0)
        elif k == 'rhino' or k == 'hippo' or k == 'elephant':
            cv.limb([(cx + 0.15, hipY - 0.05), (cx + 0.3 + wag * 0.3, hipY + 0.2)], fur, 0.04)
        elif k == 'giraffe' or k == 'zebra':
            cv.limb([(cx + 0.1, hipY - 0.05), (cx + 0.25 + wag * 0.3, hipY + 0.45)], fur, 0.04)
            cv.ell(cx + 0.25 + wag * 0.3, hipY + 0.5, 0.04, 0.09, (60, 40, 30), None, 0)
        elif k == 'panda':
            cv.circ(cx, hipY - 0.05, 0.07, (240, 240, 236), OL, 0.015)
        elif k == 'meerkat':
            sx = -1 if t > 0.2 else 1
            pts = bez((cx, hipY), (cx + sx * 0.25, hipY + 0.2), (cx + sx * (0.45 + wag), hipY + 0.15), (cx + sx * 0.6, hipY - 0.05), 12)
            cv.limb(pts, fur, 0.06)
            cv.circ(pts[-1][0], pts[-1][1], 0.035, (70, 50, 36), None, 0)
        elif k == 'deer':
            cv.ell(cx, hipY - 0.04, 0.06, 0.08, (250, 250, 250), OL, 0.012)
        elif k == 'parrot' and sp.get('magpie'):
            # long black tail with a teal sheen, sticking out to the side behind the body (wags)
            sx = -1 if t > 0.2 else 1
            cv.poly([(cx, hipY - 0.12), (cx + sx * 0.12, hipY + 0.02), (cx + sx * (0.7 + wag * 0.3), hipY + 0.2),
                     (cx + sx * (0.72 + wag * 0.3), hipY + 0.02)], (40, 44, 58), OL, 0.014)
            cv.line([(cx + sx * 0.15, hipY - 0.03), (cx + sx * (0.66 + wag * 0.3), hipY + 0.1)], (50, 130, 150), 0.05)
        elif k == 'parrot':
            cv.poly([(cx - 0.1, hipY), (cx + 0.1, hipY), (cx + 0.04, hipY + 0.25), (cx - 0.04, hipY + 0.25)], (40, 90, 200), OL, 0.012)
        elif k == 'redpanda':
            # big bushy ringed tail curling up beside the body
            sx = -1 if t > 0.2 else 1
            pts = bez((cx + sx * 0.08, hipY), (cx + sx * 0.45, hipY + 0.05), (cx + sx * (0.62 + wag), hipY - 0.35), (cx + sx * 0.45, hipY - 0.7), 14)
            for j in range(len(pts) - 1):
                c = fur if (j // 2) % 2 == 0 else (240, 200, 150)
                cv.limb([pts[j], pts[j + 1]], c, 0.2 - j * 0.004, OL, 0.012)
            cv.circ(pts[-1][0], pts[-1][1], 0.09, (70, 40, 30), OL, 0.012, 12)
        elif k == 'dog':
            sx = -1 if t > 0.2 else 1
            w2 = math.sin(p['t'] * (14 if sp.get('wag', True) else 3)) * 0.12
            pts = bez((cx + sx * 0.05, hipY - 0.02), (cx + sx * 0.25, hipY - 0.05), (cx + sx * (0.32 + w2), hipY - 0.3), (cx + sx * (0.2 + w2), hipY - 0.42), 10)
            cv.limb(pts, fur, 0.07)
            cv.circ(pts[-1][0], pts[-1][1], 0.04, sp['belly'], None, 0, 8)
        elif k == 'lion':
            pts = bez((cx + 0.15, hipY), (cx + 0.5, hipY + 0.2), (cx + 0.6 + wag, hipY - 0.2), (cx + 0.45, hipY - 0.45), 12)
            cv.limb(pts, fur, 0.05)
            cv.circ(pts[-1][0], pts[-1][1], 0.07, (196, 112, 44), OL, 0.012)
        elif k == 'crocodile' and sp.get('snout'):
            sx = -1 if t > 0.2 else 1
            pts = [(cx - sx * 0.1, hipY - 0.2), (cx + sx * 0.2, hipY - 0.05), (cx + sx * (0.95 + wag), hipY + 0.05), (cx + sx * 0.25, hipY + 0.18)]
            cv.poly(pts, fur, OL, 0.018)
            for j in range(4):
                u = 0.25 + j * 0.18
                bx, byy = lerp(cx + sx * 0.2, cx + sx * (0.95 + wag), u), lerp(hipY - 0.05, hipY + 0.05, u)
                cv.poly([(bx - 0.05, byy), (bx + 0.05, byy), (bx, byy - 0.1 * (1 - u * 0.6))], shade(fur, 0.8), OL, 0.008)
        elif k == 'crocodile':
            cv.poly([(cx - 0.15, hipY - 0.1), (cx + 0.15, hipY - 0.1), (cx + 0.55 + wag, hipY + 0.42), (cx + 0.3, hipY + 0.45)], fur, OL, 0.018)
        elif k == 'turtle' and not back:
            turtle_shell(cv, sp, cx - (1 if t >= 0 else -1) * abs(t) * bw * 0.42, by_shell - bH * 0.04,
                         bw * (0.7 - 0.12 * abs(t)), bH * 0.8, abs(t) > 0.25)
        elif k in ('bear', 'polarbear'):
            cv.circ(cx, hipY - 0.03, 0.07, fur, OL, 0.012)
        elif k == 'penguin':
            cv.poly([(cx - 0.1, hipY - 0.05), (cx + 0.1, hipY - 0.05), (cx + 0.16, hipY + 0.12)], fur, OL, 0.012)
        elif k == 'ostrich':
            for j in range(5):
                a = -math.pi * (0.25 + 0.5 * j / 4)
                cv.ell(cx + math.cos(a) * 0.32, hipY - bH * 0.55 + math.sin(a) * 0.32, 0.09, 0.2, (250, 248, 240), OL, 0.012, a + math.pi / 2)
        elif k == 'chick':
            cv.poly([(cx - 0.08, hipY - 0.05), (cx + 0.08, hipY - 0.05), (cx + 0.14, hipY + 0.06)], fur, OL, 0.01)
        elif k == 'hedgehog':
            # spiky back seen around the body
            spikes_ring(cv, sp, p, cx, (hipY + topY) / 2 - 0.05, bwx * 0.62, bH * 0.75, 18, 0.13)
        elif k == 'beaver':
            sx = -1 if t > 0.2 else 1
            tc = (90, 64, 50)
            cv.push(); cv.tr(cx + sx * 0.2, hipY - 0.02); cv.rot(-sx * (1.25 + wag * 0.3))
            cv.ell(0, 0.28, 0.17, 0.3, tc, OL, 0.016)
            for j in range(3):
                cv.line([(-0.12, 0.12 + j * 0.13), (0.12, 0.18 + j * 0.13)], shade(tc, 0.8), 0.012)
            cv.pop()
        elif k == 'squirrel':
            sx = -1 if t > 0.2 else 1
            pts = bez((cx + sx * 0.06, hipY), (cx + sx * 0.55, hipY + 0.05), (cx + sx * (0.75 + wag), hipY - 0.55), (cx + sx * 0.4, hipY - 0.95), 16)
            for j in range(len(pts) - 1):
                cv.limb([pts[j], pts[j + 1]], OL, 0.33 + 0.07 * math.sin(j / 15 * math.pi), None, 0)
            for j in range(len(pts) - 1):
                cv.limb([pts[j], pts[j + 1]], fur, 0.3 + 0.07 * math.sin(j / 15 * math.pi), None, 0)
            cv.circ(pts[-1][0] - sx * 0.05, pts[-1][1] + 0.02, 0.15, (240, 170, 110), None, 0, 14)
            for j in range(2, len(pts) - 2, 3):
                cv.line([pts[j], (pts[j][0] + sx * 0.06, pts[j][1] - 0.05)], shade(fur, 0.8), 0.014)
        elif k == 'goat':
            cv.poly([(cx - 0.06, hipY - 0.1), (cx + 0.06, hipY - 0.1), (cx + 0.16 + wag * 0.3, hipY - 0.32)], fur, OL, 0.012)
        elif k == 'otter':
            # long thick tail tapering to a point, lying out to the side
            sx = -1 if t > 0.2 else 1
            pts = bez((cx + sx * 0.06, hipY - 0.04), (cx + sx * 0.45, hipY + 0.02), (cx + sx * (0.75 + wag * 0.5), hipY - 0.02),
                      (cx + sx * (0.95 + wag * 0.5), hipY - 0.12), 14)
            for j in range(len(pts) - 1):
                w_ = 0.19 * (1 - j / len(pts)) + 0.03
                cv.limb([pts[j], pts[j + 1]], fur, w_, OL, 0.014)
        elif k == 'raccoon':
            # big fluffy ringed tail curving up behind
            sx = -1 if t > 0.2 else 1
            pts = bez((cx + sx * 0.06, hipY), (cx + sx * 0.5, hipY + 0.06), (cx + sx * (0.7 + wag), hipY - 0.35), (cx + sx * 0.5, hipY - 0.72), 14)
            for j in range(len(pts) - 1):
                cv.limb([pts[j], pts[j + 1]], OL, 0.24, None, 0)
            for j in range(len(pts) - 1):
                c = fur if (j // 2) % 2 == 0 else (54, 54, 62)
                cv.limb([pts[j], pts[j + 1]], c, 0.21, None, 0)
            cv.circ(pts[-1][0], pts[-1][1], 0.1, (54, 54, 62), OL, 0.012, 12)
        elif k == 'eagle' and sp.get('bird') in ('goose', 'stork', 'swallow'):
            from .birdchars import tail_bird2
            tail_bird2(cv, sp, cx, hipY, wag)
        elif k == 'eagle' and sp.get('bird') == 'pigeon':
            for j in range(5):
                a = math.pi * (0.3 + 0.1 * j)
                cv.ell(cx + math.cos(a) * 0.18, hipY - 0.04 + math.sin(a) * 0.12, 0.055, 0.14, sp['fur'], OL, 0.01, a - math.pi / 2)
            cv.line([(cx - 0.14, hipY + 0.17), (cx + 0.14, hipY + 0.17)], (60, 64, 80), 0.05)
        elif k == 'eagle' and sp.get('bird') == 'hawk':
            # rusty RED tail = red-tailed hawk
            for j in range(5):
                a = math.pi * (0.3 + 0.1 * j)
                cv.ell(cx + math.cos(a) * 0.22, hipY - 0.04 + math.sin(a) * 0.16, 0.065, 0.19, (206, 90, 50), OL, 0.012, a - math.pi / 2)
        elif k == 'eagle' and sp.get('bird') == 'kite':
            # long FORKED tail (black kite): two points sticking out below the body, wiggling
            sw = wag * 0.4
            for s_ in (-1, 1):
                cv.poly([(cx - 0.12, hipY - 0.08), (cx + 0.12, hipY - 0.08), (cx + s_ * 0.34 + sw, hipY + 0.52),
                         (cx + s_ * 0.16 + sw, hipY + 0.4)], shade(sp['fur'], 0.85), OL, 0.012)
        elif k == 'eagle':
            # white fan tail
            for j in range(5):
                a = math.pi * (0.3 + 0.1 * j)
                cv.ell(cx + math.cos(a) * 0.22, hipY - 0.06 + math.sin(a) * 0.14, 0.06, 0.16, (250, 248, 242), OL, 0.012, a - math.pi / 2)

    by_shell = (hipY + topY) / 2
    if not back:
        tail()
        if k in ('ant', 'snail', 'hopper', 'toad', 'mouse', 'gorilla', 'koala', 'moose', 'santa', 'tiger', 'chameleon'):
            from .tinychars import tiny_tail
            tiny_tail(cv, sp, p, k, cx, hipY, topY, bwx, bH, back)

    # ---- legs
    ph = p['walk']
    wa = p['wamt']
    lw = sp['limb'] * (1.25 if k in ('rhino', 'elephant', 'hippo', 'panda', 'polarbear', 'walrus') else 1.15)
    for s in (-1, 1):
        hx = cx + s * bwx * 0.26
        if sit > 0.5:
            fx = hx + s * 0.1
            fy = -0.02
            pts = [(hx, hipY), (fx, fy)]
            cv.limb(pts, legcol, lw * 1.1)
            ft = sp['shoe'] or sp['foot'] or legcol
            cv.ell(fx + s * 0.02, fy - 0.04, lw * 0.75, lw * 0.95, ft, OL, 0.015)
            cv.ell(fx + s * 0.02, fy - 0.03, lw * 0.42, lw * 0.5, shade(ft, 1.25), None, 0)
            continue
        else:
            swing = math.sin(ph + (0 if s < 0 else math.pi))
            fx = hx + swing * leg * 0.45 * wa * abs(t) + s * 0.02
            liftf = max(0.0, -math.cos(ph + (0 if s < 0 else math.pi))) * leg * 0.25 * wa
            dang = p['liftfeet'] * (0.06 * math.sin(p['t'] * 9 + s))
            fy = -liftf + dang
            pts = [(hx, hipY), (lerp(hx, fx, 0.5) + swing * 0.03 * wa, hipY * 0.5 - liftf * 0.5), (fx, fy)]
        col = legcol
        cv.limb(pts, col, lw)
        ft = sp['shoe'] or sp['foot'] or legcol
        fdx = fx + (0.035 * (1 if t >= 0 else -1) if abs(t) > 0.3 else 0)
        if k in ('rhino', 'elephant', 'hippo'):
            cv.ell(fdx, fy - 0.03, lw * 0.75, lw * 0.4, ft, OL, 0.02)
        elif k in ('giraffe', 'zebra', 'deer', 'goat'):
            cv.ell(fdx, fy - 0.02, lw * 0.6, lw * 0.4, ft, OL, 0.015)
        elif k == 'eagle':
            for j in (-1, 0, 1):
                cv.ell(fdx + j * lw * 0.45, fy - 0.01, lw * 0.22, lw * 0.4, ft, OL, 0.01, j * 0.4)
        elif k == 'rabbit':
            ox = s * 0.04 + (0.06 * (1 if t >= 0 else -1) * abs(t))
            cv.ell(fdx + ox, fy - 0.03, lw * 1.35, lw * 0.55, ft, OL, 0.016, s * 0.12)
            if not back:
                for j in (-1, 0, 1):
                    cv.line([(fdx + ox + s * lw * 0.75 + j * lw * 0.22, fy - 0.055), (fdx + ox + s * lw * 0.75 + j * lw * 0.22, fy - 0.025)], OL, 0.008)
        elif sp.get('boot') == s:
            # Halfbeard's ONE tall black pirate boot (the other foot is bare)
            cv.poly([(fdx - lw * 0.75, fy - 0.0), (fdx + lw * 1.1 * s if s > 0 else fdx + lw * 0.75, fy),
                     (fdx + lw * 0.65, fy - leg * 0.75), (fdx - lw * 0.65, fy - leg * 0.75)], (40, 34, 36), OL, 0.015)
            cv.poly([(fdx - lw * 0.8, fy - leg * 0.72), (fdx + lw * 0.8, fy - leg * 0.72), (fdx + lw * 0.85, fy - leg * 0.88),
                     (fdx - lw * 0.85, fy - leg * 0.88)], (70, 60, 60), OL, 0.012)
            cv.ell(fdx + s * lw * 0.3, fy - 0.015, lw * 1.0, lw * 0.42, (40, 34, 36), OL, 0.015)
            cv.circ(fdx, fy - leg * 0.4, lw * 0.18, (240, 200, 70), OL, 0.006, 8)
        else:
            cv.ell(fdx, fy - 0.015, lw * 0.85, lw * 0.42, ft, OL, 0.015)
            if k == 'otter' and not back:
                for j in (-1, 0, 1):
                    cv.line([(fdx + j * lw * 0.35, fy - 0.03), (fdx + j * lw * 0.45, fy + 0.005)], shade(ft, 0.7), 0.008)
            if k == 'monkey' and not back:
                for j in (-1, 0, 1):
                    cv.circ(fdx + j * lw * 0.3, fy + 0.0, lw * 0.15, shade(ft, 1.15), None, 0, 8)

    if any(a0 <= p['t'] < a1 for (a0, a1) in sp.get('costume', ())):
        draw_snowman_costume(cv, sp, p, cx, hipY)
        cv.pop()
        return

    # ---- torso
    by = (hipY + topY) / 2
    if k == 'giraffe':
        bpts = ell_pts(cx, by, bwx * 0.55, bH * 0.55)
    elif k in ('panda', 'hippo', 'elephant', 'rhino'):
        bpts = ell_pts(cx, by + bH * 0.04, bwx * 0.55, bH * 0.56)
    else:
        bpts = ell_pts(cx, by, bwx * 0.5, bH * 0.58)
    tcol = fur
    if k == 'panda':
        tcol = (245, 245, 240)
    cv.poly(bpts, tcol, OL, 0.022)
    if p.get('light') and k not in ('snake',):
        _shade_body(cv, p, cx, by, bwx, bH, tcol, k, back)
    if k == 'ostrich':
        for j in range(10):
            a = math.pi * (0.1 + 0.8 * j / 9)
            cv.circ(cx + math.cos(a) * bwx * 0.48, by + bH * 0.1 + math.sin(a) * bH * 0.5, bwx * 0.11, fur, None, 0, 10)
        for s_ in (-1, 1):
            cv.ell(cx + s_ * bwx * 0.42, by - bH * 0.05, bwx * 0.16, bH * 0.3, (250, 248, 240), OL, 0.012, s_ * 0.3)
    if k == 'chick' and not back:
        cv.ell(cx + t * bwx * 0.12, by + bH * 0.05, bwx * 0.3, bH * 0.36, sp['belly'], None, 0)
    if k == 'penguin' and not back:
        cv.ell(cx + t * bwx * 0.12, by + bH * 0.06, bwx * 0.38, bH * 0.5, sp['belly'], None, 0)
        if sp.get('acc') == 'scarf':
            sc = (220, 48, 54)
            cv.poly([(cx - bwx * 0.48, topY + 0.02), (cx + bwx * 0.48, topY + 0.02), (cx + bwx * 0.44, topY + 0.13),
                     (cx - bwx * 0.44, topY + 0.13)], sc, OL, 0.012)
            for j in range(3):
                cv.line([(cx - bwx * 0.3 + j * bwx * 0.3, topY + 0.03), (cx - bwx * 0.3 + j * bwx * 0.3, topY + 0.12)], (250, 240, 240), 0.02)
            sx_ = cx + (1 if t <= 0 else -1) * bwx * 0.25
            cv.poly([(sx_ - 0.05, topY + 0.1), (sx_ + 0.07, topY + 0.1), (sx_ + 0.09, topY + 0.38), (sx_ - 0.03, topY + 0.38)], sc, OL, 0.012)
    elif not back and sp['belly'] and k not in ('rabbit', 'turtle'):
        cv.ell(cx + t * bwx * 0.15, by + bH * 0.08, bwx * 0.32, bH * 0.4, sp['belly'], None, 0)
    if k == 'turtle' and not back:
        bx_ = cx + t * bwx * 0.15
        cv.ell(bx_, by + bH * 0.04, bwx * 0.4, bH * 0.5, sp['belly'], OL, 0.014)
        seg_c = shade(sp['belly'], 0.8)
        cv.line([(bx_, by - bH * 0.42), (bx_, by + bH * 0.5)], seg_c, 0.014)
        for f_ in (-0.18, 0.12, 0.38):
            wdt = bwx * 0.4 * math.sqrt(max(0.0, 1 - ((f_ - 0.04) / 0.5) ** 2))
            cv.line([(bx_ - wdt * 0.92, by + bH * f_), (bx_ + wdt * 0.92, by + bH * f_)], seg_c, 0.014)
    if k == 'panda':
        cv.poly(ell_pts(cx, topY + bH * 0.12, bwx * 0.52, bH * 0.18, 0, 20), (35, 35, 40), None, 0)
    if k == 'giraffe' or k == 'giraffe':
        pass

    # clothing
    cloth(cv, sp, p, cx, by, bwx, bH, hipY, topY, back)
    if k in ('ant', 'snail', 'hopper', 'toad', 'gorilla', 'koala', 'moose', 'santa', 'tiger', 'chameleon'):
        from .tinychars import tiny_front
        tiny_front(cv, sp, p, k, cx, by, bwx, bH, hipY, topY, back)

    # ---- neck & head
    neck = sp['neck']
    hxh = cx + t * 0.04
    for (a0, a1, ext, ndx, sway) in sp.get('neckfx', ()):
        if a0 <= p['t'] < a1:
            u = min(1.0, (p['t'] - a0) / 0.45, (a1 - p['t']) / 0.45)
            u = u * u * (3 - 2 * u)
            neck += ext * u
            hxh += ndx * u + sway * u * math.sin(p['t'] * 7)
    hy = topY - neck - R * 0.85
    if k == 'giraffe':
        nb = (cx, topY + 0.1)
        nt = (hxh, hy + R * 0.4)
        cv.limb([nb, nt], fur, 0.24)
        for j in range(4):
            yy = lerp(nb[1], nt[1], 0.15 + j * 0.22)
            cv.ell(cx + (0.04 if j % 2 else -0.04), yy, 0.06, 0.05, (176, 116, 56), None, 0)
        if not back:
            cv.limb([(cx, topY + 0.05), (hxh, hy + R * 0.6)], (190, 130, 60), 0.035, None)
        for j, (ox, oy) in enumerate([(-0.15, 0.2), (0.12, 0.35), (-0.05, 0.55), (0.18, 0.62), (-0.2, 0.7)]):
            cv.ell(cx + ox * bwx * 2, topY + oy * bH, 0.08, 0.06, (176, 116, 56), None, 0)
        if sp.get('acc') == 'bow' and not back:
            cv.poly([(cx, topY + 0.08), (cx - 0.12, topY + 0.0), (cx - 0.12, topY + 0.16)], (200, 40, 60), OL, 0.012)
            cv.poly([(cx, topY + 0.08), (cx + 0.12, topY + 0.0), (cx + 0.12, topY + 0.16)], (200, 40, 60), OL, 0.012)
    elif k == 'ostrich':
        cv.limb([(cx + bwx * 0.1, topY + 0.12), (hxh, hy + R * 0.6)], sp['legcol'], 0.13)
        cv.limb([(cx + bwx * 0.1, topY + 0.15), (cx + bwx * 0.1, topY - 0.02)], fur, 0.2)
    elif k == 'zebra' or k == 'deer':
        cv.limb([(cx, topY + 0.05), (hxh, hy + R * 0.5)], fur, R * 0.9)
        if k == 'zebra':
            for j in range(3):
                yy = topY - j * 0.06
                cv.line([(cx - R * 0.3, yy), (cx + R * 0.3, yy - 0.02)], (40, 40, 40), 0.035)
    if k == 'zebra':
        for j in range(4):
            yy = topY + bH * (0.2 + j * 0.2)
            cv.line([(cx - bwx * 0.48, yy), (cx - bwx * 0.2, yy + 0.04)], (40, 40, 40), 0.04)
            cv.line([(cx + bwx * 0.48, yy), (cx + bwx * 0.2, yy + 0.04)], (40, 40, 40), 0.04)
    if k == 'deer' and not back:
        for (ox, oy) in [(-0.1, 0.3), (0.12, 0.5), (-0.14, 0.65)]:
            cv.circ(cx + ox, topY + oy * bH, 0.022, (250, 240, 220), None, 0, 8)

    cv.push()
    cv.tr(hxh, hy)
    if p['tilt']:
        cv.rot(p['tilt'])
    HEADS[k](cv, sp, p, 0, 0, R)
    # EP025: items worn on the head that follow it exactly: sp['head_items'] = [(t0, t1, kind, scale, dy_in_R, var)]
    for hi in sp.get('head_items', ()):
        if hi[0] <= p['t'] < hi[1]:
            cv.push(); cv.tr(0, -R * hi[4]); cv.sc(hi[3]); IT.draw_item(cv, hi[2], hi[5] if len(hi) > 5 else 0); cv.pop()
    cv.pop()

    # ---- arms
    shY = topY + bH * (0.18 if k != 'giraffe' else 0.25)
    al = sp['arm']
    aw = sp['limb']
    for s, key in ((-1, 'armL'), (1, 'armR')):
        a1, a2 = p[key]
        sx = cx + s * bwx * 0.46
        e = (sx + s * math.sin(a1) * al * 0.5, shY + math.cos(a1) * al * 0.5)
        h = (e[0] + s * math.sin(a1 + a2) * al * 0.5, e[1] + math.cos(a1 + a2) * al * 0.5)
        sleeve = sp['sleeve'] or fur
        if k == 'monkey' or k == 'smallmonkey':
            sleeve = fur
        lion_dis = k == 'lion' and any(a0 <= p['t'] < a1 for (a0, a1) in sp.get('disguise', ()))
        if lion_dis:
            sleeve = (206, 176, 120)
        if k in ('bat', 'eagle'):
            draw_wing(cv, sp, k, s, cx, shY, e, h, hipY, bwx)
        cv.limb([(sx, shY), e], sleeve, aw)
        fore = sleeve if (k in ('rabbit',) or lion_dis) else (sp['sleeve'] if k == 'panda' else fur)
        cv.limb([e, h], fore, aw * 0.92)
        if sp.get('cuff'):
            cv.circ(lerp(e[0], h[0], 0.82), lerp(e[1], h[1], 0.82), aw * 0.58, sp['cuff'], OL, 0.012, 12)
        # armband
        if sp.get('band'):
            mpt = (lerp(sx, e[0], 0.55), lerp(shY, e[1], 0.55))
            cv.line([(mpt[0] - aw * 0.55, mpt[1]), (mpt[0] + aw * 0.55, mpt[1])], sp['band'], aw * 0.45, cap=False)
        hc = fur if k not in ('panda',) else (35, 35, 40)
        if k == 'rabbit':
            hc = sp['belly']
        if k == 'parrot':
            hc = (40, 120, 200) if not sp.get('magpie') else (250, 250, 252)
        if k == 'ostrich':
            hc = (250, 248, 240)
        if k == 'chick':
            hc = shade(fur, 0.95)
        if k == 'goat':
            hc = sp['foot']
        if k == 'hedgehog':
            hc = sp['belly']
        if k == 'raccoon':
            hc = (60, 60, 68)
        if k == 'ant':
            hc = shade(fur, 0.8)
        if sp.get('glove'):
            hc = sp['glove']
        cv.circ(h[0], h[1], aw * 0.62, hc, OL, 0.016, 14)
        side = 'L' if s < 0 else 'R'
        if side in p['hold'] and p['hold'][side]:
            item = p['hold'][side]
            ang = -s * 0.2 + (a1 + a2) * s * 0.2
            if item.startswith('clipboard'):
                draw_prop(cv, item, h[0] - s * 0.02, h[1] - 0.12, -s * 0.08, 1.0)
            elif item == 'stamp':
                draw_prop(cv, item, h[0], h[1] + 0.08, 0, 1.0)
            elif item.startswith('card'):
                draw_prop(cv, item, h[0] + s * 0.03, h[1] - 0.04, ang, 1.1 if k != 'giraffe' else 1.3)
            else:
                draw_prop(cv, item, h[0] + s * 0.03, h[1] - 0.03, ang - s * 0.4, 1.0)

    if back:
        tail()
        if k in ('ant', 'snail', 'hopper', 'mouse', 'gorilla', 'koala', 'moose', 'santa', 'tiger', 'chameleon'):
            from .tinychars import tiny_tail
            tiny_tail(cv, sp, p, k, cx, hipY, topY, bwx, bH, back)
        if k == 'turtle':
            turtle_shell(cv, sp, cx, by_shell - bH * 0.04, bw * 0.72, bH * 0.82, True)
    cv.pop()


def _shade_body(cv, p, cx, by, bwx, bH, col, k, back):
    """v2 lighting: soft shadow crescent on the side away from the light + a thin highlight on the lit side"""
    ld = p['light']
    if k == 'giraffe':
        rx, ry, cy = bwx * 0.55, bH * 0.55, by
    elif k in ('panda', 'hippo', 'elephant', 'rhino'):
        rx, ry, cy = bwx * 0.55, bH * 0.56, by + bH * 0.04
    else:
        rx, ry, cy = bwx * 0.5, bH * 0.58, by
    sd = -ld
    rx *= 0.97
    ry *= 0.97
    outer = [(cx + sd * rx * math.cos(a), cy + ry * math.sin(a)) for a in [(-0.5 + i / 16.0) * math.pi for i in range(17)]]
    inner = [(cx + sd * (rx * 0.32 + rx * 0.62 * math.cos(a)), cy + ry * 0.9 * math.sin(a)) for a in [(0.5 - i / 16.0) * math.pi for i in range(17)]]
    cv.poly(outer + inner, shade(col, 0.8), None, 0)
    hl = [(cx - sd * (rx * 0.78) * math.cos(a), cy - ry * 0.15 + ry * 0.62 * math.sin(a)) for a in [(-0.42 + i / 12.0 * 0.6) * math.pi for i in range(13)]]
    cv.line(hl, shade(col, 1.16), max(0.014, rx * 0.08))


def cloth(cv, sp, p, cx, by, bw, bH, hipY, topY, back):
    k = sp['kind']
    t = p['turn']
    if k == 'rabbit':
        oc = sp.get('overall', (52, 120, 214))
        if not back:
            # fluffy white tummy
            cv.ell(cx + t * bw * 0.12, by - bH * 0.05, bw * 0.34, bH * 0.42, sp['belly'], None, 0)
        # overall shorts
        cv.poly([(cx - bw * 0.5, hipY - bH * 0.22), (cx + bw * 0.5, hipY - bH * 0.22), (cx + bw * 0.47, hipY + 0.07),
                 (cx + bw * 0.06, hipY + 0.07), (cx, hipY + 0.02), (cx - bw * 0.06, hipY + 0.07), (cx - bw * 0.47, hipY + 0.07)],
                oc, OL, 0.016)
        if not back:
            # bib
            bx0 = cx + t * bw * 0.12
            cv.poly([(bx0 - bw * 0.22, hipY - bH * 0.18), (bx0 + bw * 0.22, hipY - bH * 0.18),
                     (bx0 + bw * 0.2, topY + bH * 0.42), (bx0 - bw * 0.2, topY + bH * 0.42)], oc, OL, 0.016)
            # pocket, then a big carrot poking out of it
            cv.poly([(bx0 - bw * 0.16, topY + bH * 0.6), (bx0 + bw * 0.16, topY + bH * 0.6),
                     (bx0 + bw * 0.15, topY + bH * 0.82), (bx0 - bw * 0.15, topY + bH * 0.82)], shade(oc, 0.85), OL, 0.012)
            for a_ in (-0.55, 0.0, 0.55):
                cv.ell(bx0 + bw * 0.05 + math.sin(a_) * 0.045, topY + bH * 0.22, 0.026, 0.07, (70, 175, 70), OL, 0.009, a_)
            cv.poly([(bx0 - bw * 0.07, topY + bH * 0.32), (bx0 + bw * 0.17, topY + bH * 0.3), (bx0 + bw * 0.06, topY + bH * 0.72)],
                    (252, 140, 36), OL, 0.012)
            cv.line([(bx0 - bw * 0.01, topY + bH * 0.4), (bx0 + bw * 0.07, topY + bH * 0.39)], (200, 96, 20), 0.008)
            cv.poly([(bx0 - bw * 0.16, topY + bH * 0.62), (bx0 + bw * 0.16, topY + bH * 0.62),
                     (bx0 + bw * 0.15, topY + bH * 0.82), (bx0 - bw * 0.15, topY + bH * 0.82)], shade(oc, 0.85), OL, 0.012)
            # buttons
            for s in (-1, 1):
                cv.circ(bx0 + s * bw * 0.16, topY + bH * 0.46, 0.022, (250, 210, 60), OL, 0.008, 10)
        # straps
        for s in (-1, 1):
            cv.line([(cx + s * bw * 0.3 + t * 0.02, topY + 0.02), (cx + s * bw * 0.17 + t * bw * 0.12, topY + bH * 0.46)], shade(oc, 0.8), 0.04)
    elif k == 'monkey':
        vc = sp.get('vestc') or (112, 150, 92)
        cv.poly([(cx - bw * 0.48, hipY - 0.0), (cx + bw * 0.48, hipY - 0.0), (cx + bw * 0.44, hipY + 0.12), (cx - bw * 0.44, hipY + 0.12)], sp.get('shortc') or (78, 50, 30), OL, 0.015)
        if not back:
            for s in (-1, 1):
                pts = [(cx + s * bw * 0.16 + t * 0.04, topY + bH * 0.02), (cx + s * bw * 0.5, topY + bH * 0.2),
                       (cx + s * bw * 0.47, hipY - bH * 0.02), (cx + s * bw * 0.2 + t * 0.04, hipY - bH * 0.05)]
                cv.poly(pts, vc, OL, 0.016)
                cv.line([(cx + s * bw * 0.3 + t * 0.03, hipY - bH * 0.3), (cx + s * bw * 0.42, hipY - bH * 0.3)], shade(vc, 0.7), 0.012)
        else:
            cv.poly(ell_pts(cx, by - 0.02, bw * 0.47, bH * 0.5), vc, OL, 0.016)
    elif k == 'rhino':
        vc = sp['vest']
        if not back:
            for s in (-1, 1):
                pts = [(cx + s * bw * 0.12, topY + bH * 0.04), (cx + s * bw * 0.52, topY + bH * 0.2),
                       (cx + s * bw * 0.5, hipY - bH * 0.02), (cx + s * bw * 0.06, hipY + bH * 0.0)]
                cv.poly(pts, vc, OL, 0.02)
            cv.poly([(cx + bw * 0.16, topY + bH * 0.3), (cx + bw * 0.36, topY + bH * 0.3), (cx + bw * 0.36, topY + bH * 0.42), (cx + bw * 0.16, topY + bH * 0.42)], (230, 200, 70), OL, 0.012)
            cv.line([(cx - bw * 0.42, topY + bH * 0.55), (cx - bw * 0.12, topY + bH * 0.55)], shade(vc, 1.3), 0.025)
        else:
            cv.poly(ell_pts(cx, by + 0.0, bw * 0.52, bH * 0.5), vc, OL, 0.02)
            cv.text(cx, by - 0.05, 'SECURITY', 0.13, (230, 230, 230))
    elif k == 'dog':
        if sp.get('collar') and not back:
            cc = sp['collar']
            cv.poly([(cx - bw * 0.36, topY + 0.0), (cx + bw * 0.36, topY + 0.0), (cx + bw * 0.34, topY + 0.07), (cx - bw * 0.34, topY + 0.07)], cc, OL, 0.01)
            cv.circ(cx + t * 0.05, topY + 0.12, 0.05, (250, 206, 60), OL, 0.01, 12)
        if sp.get('scarf') and not back:
            sc = sp['scarf']
            cv.poly([(cx - bw * 0.42, topY - 0.02), (cx + bw * 0.42, topY - 0.02), (cx + bw * 0.38, topY + 0.1), (cx - bw * 0.38, topY + 0.1)], sc, OL, 0.012)
            cv.poly([(cx + bw * 0.1, topY + 0.06), (cx + bw * 0.3, topY + 0.06), (cx + bw * 0.24, topY + 0.3), (cx + bw * 0.08, topY + 0.28)], sc, OL, 0.012)
    elif k == 'human':
        sh = sp.get('shirt', (220, 80, 70))
        cv.poly(ell_pts(cx, by - bH * 0.02, bw * 0.5, bH * 0.6), sh, OL, 0.018)
        if sp.get('female'):
            cv.poly([(cx - bw * 0.45, hipY - bH * 0.25), (cx + bw * 0.45, hipY - bH * 0.25), (cx + bw * 0.62, hipY + 0.3), (cx - bw * 0.62, hipY + 0.3)],
                    sp.get('skirt', shade(sh, 0.8)), OL, 0.016)
        elif not back:
            cv.line([(cx, topY + bH * 0.1), (cx, hipY - bH * 0.1)], shade(sh, 0.8), 0.02)
    elif k == 'lion' and any(a0 <= p['t'] < a1 for (a0, a1) in sp.get('disguise', ())):
        # long beige trench coat with a belt
        coat = (206, 176, 120)
        cv.poly([(cx - bw * 0.55, topY + 0.02), (cx + bw * 0.55, topY + 0.02), (cx + bw * 0.62, hipY + 0.42), (cx - bw * 0.62, hipY + 0.42)], coat, OL, 0.02)
        if not back:
            cv.poly([(cx - bw * 0.2, topY + 0.02), (cx, topY + bH * 0.45), (cx + bw * 0.2, topY + 0.02)], shade(coat, 0.85), OL, 0.012)
            for j in range(3):
                cv.circ(cx + bw * 0.08, topY + bH * (0.55 + j * 0.2), 0.03, (90, 60, 40), None, 0, 8)
        cv.line([(cx - bw * 0.58, hipY - bH * 0.12), (cx + bw * 0.58, hipY - bH * 0.12)], (110, 80, 54), 0.06)
    elif k == 'otter' and sp.get('stripes'):
        # blue-and-white striped sailor shirt
        sc = sp['stripes']
        sh = ell_pts(cx, (hipY + topY) / 2 - bH * 0.02, bw * 0.51, bH * 0.6)
        cv.poly(sh, (250, 250, 250), OL, 0.018)
        for j in range(5):
            y = topY + bH * (0.18 + j * 0.18)
            ww = bw * 0.5 * math.sqrt(max(0.0, 1 - ((y - (hipY + topY) / 2) / (bH * 0.6)) ** 2))
            cv.line([(cx - ww, y), (cx + ww, y)], sc, 0.045, cap=False)
        if not back:
            cv.poly([(cx - bw * 0.22, topY + 0.01), (cx + bw * 0.22, topY + 0.01), (cx, topY + bH * 0.3)], (40, 60, 120), OL, 0.012)
            cv.poly([(cx - 0.07, topY + bH * 0.26), (cx + 0.07, topY + bH * 0.26), (cx, topY + bH * 0.42)], (220, 50, 50), OL, 0.008)
    elif k == 'raccoon' and sp.get('pirate'):
        # half a pirate: red sash with a toy wooden sword, torn striped shirt on ONE side only
        if not back:
            cv.poly([(cx - bw * 0.5, topY + bH * 0.15), (cx, topY + bH * 0.1), (cx, hipY - bH * 0.1), (cx - bw * 0.5, hipY - bH * 0.15)],
                    (250, 250, 246), OL, 0.014)
            for j in range(3):
                y = topY + bH * (0.3 + j * 0.2)
                cv.line([(cx - bw * 0.48, y), (cx, y)], (200, 50, 50), 0.035, cap=False)
            for j in range(4):
                cv.poly([(cx - bw * 0.5 + j * bw * 0.12, hipY - bH * 0.15), (cx - bw * 0.44 + j * bw * 0.12, hipY - bH * 0.03),
                         (cx - bw * 0.38 + j * bw * 0.12, hipY - bH * 0.15)], (250, 250, 246), OL, 0.008)
        cv.poly([(cx - bw * 0.52, hipY - bH * 0.3), (cx + bw * 0.52, hipY - bH * 0.18), (cx + bw * 0.52, hipY - bH * 0.02),
                 (cx - bw * 0.52, hipY - bH * 0.14)], (200, 40, 50), OL, 0.012)
        if not back:
            cv.line([(cx + bw * 0.3, hipY - bH * 0.12), (cx + bw * 0.62, hipY + 0.12)], (190, 140, 80), 0.04)
            cv.line([(cx + bw * 0.24, hipY - bH * 0.2), (cx + bw * 0.38, hipY - bH * 0.04)], (120, 84, 50), 0.05)
    elif k == 'bear' and sp.get('captain'):
        # navy captain jacket with gold buttons + white collar
        jc = (40, 58, 110)
        for s_ in (-1, 1):
            cv.poly([(cx + s_ * bw * 0.12, topY + bH * 0.02), (cx + s_ * bw * 0.52, topY + bH * 0.2), (cx + s_ * bw * 0.5, hipY + 0.02),
                     (cx + s_ * bw * 0.14, hipY + 0.04)], jc, OL, 0.018)
            if not back:
                for j in range(3):
                    cv.circ(cx + s_ * bw * 0.2, topY + bH * (0.35 + j * 0.2), 0.03, (250, 206, 60), OL, 0.006, 8)
        if back:
            cv.poly(ell_pts(cx, (hipY + topY) / 2, bw * 0.52, bH * 0.56), jc, OL, 0.018)
    elif k == 'turtle' and sp.get('granny') and not back:
        # pink knitted shawl
        sc = (240, 140, 170)
        cv.poly([(cx - bw * 0.5, topY + 0.0), (cx + bw * 0.5, topY + 0.0), (cx + bw * 0.4, topY + bH * 0.3), (cx, topY + bH * 0.55),
                 (cx - bw * 0.4, topY + bH * 0.3)], sc, OL, 0.014)
        for j in range(4):
            cv.circ(cx - bw * 0.3 + j * bw * 0.2, topY + bH * 0.12, 0.022, (255, 210, 226), None, 0, 6)
    elif k == 'crocodile' and sp.get('shorts'):
        # surfer board shorts with white flowers + a shark-tooth... no: a seashell necklace
        sc = sp['shorts']
        cv.poly([(cx - bw * 0.52, hipY - bH * 0.2), (cx + bw * 0.52, hipY - bH * 0.2), (cx + bw * 0.56, hipY + 0.2),
                 (cx + bw * 0.06, hipY + 0.2), (cx, hipY + 0.08), (cx - bw * 0.06, hipY + 0.2), (cx - bw * 0.56, hipY + 0.2)], sc, OL, 0.016)
        for (ox, oy) in ((-0.32, 0.02), (0.28, 0.1), (-0.12, 0.14), (0.4, -0.05)):
            fxx, fyy = cx + ox * bw, hipY + oy
            for j in range(5):
                a = j * 1.2566
                cv.circ(fxx + math.cos(a) * 0.035, fyy + math.sin(a) * 0.035, 0.026, (255, 250, 236), None, 0, 8)
            cv.circ(fxx, fyy, 0.02, (250, 200, 50), None, 0, 8)
        cv.line([(cx - bw * 0.52, hipY - bH * 0.18), (cx + bw * 0.52, hipY - bH * 0.18)], shade(sc, 0.75), 0.03)
        if not back:
            pts = qbez((cx - bw * 0.3, topY + 0.02), (cx, topY + bH * 0.3), (cx + bw * 0.3, topY + 0.02), 10)
            cv.line(pts, (240, 220, 180), 0.014)
            for j in range(2, 9, 2):
                cv.circ(pts[j][0], pts[j][1] + 0.02, 0.03, (250, 170, 150) if j % 4 else (120, 200, 230), OL, 0.006, 8)
    elif k == 'squirrel' and sp.get('acc') and not back:
        sc = sp['acc']
        cv.poly([(cx - bw * 0.4, topY - 0.01), (cx + bw * 0.4, topY - 0.01), (cx + bw * 0.36, topY + 0.07), (cx - bw * 0.36, topY + 0.07)], sc, OL, 0.01)
        cv.poly([(cx + bw * 0.05, topY + 0.04), (cx + bw * 0.25, topY + 0.04), (cx + bw * 0.18, topY + 0.2)], sc, OL, 0.01)
    elif k == 'beaver' and not back:
        # tool belt
        cv.poly([(cx - bw * 0.5, hipY - bH * 0.2), (cx + bw * 0.5, hipY - bH * 0.2), (cx + bw * 0.5, hipY - bH * 0.08), (cx - bw * 0.5, hipY - bH * 0.08)],
                (120, 80, 40), OL, 0.012)
        cv.poly([(cx + bw * 0.2, hipY - bH * 0.08), (cx + bw * 0.36, hipY - bH * 0.08), (cx + bw * 0.34, hipY + 0.04), (cx + bw * 0.22, hipY + 0.04)],
                (150, 100, 54), OL, 0.01)
        cv.line([(cx + bw * 0.26, hipY - bH * 0.08), (cx + bw * 0.24, hipY - bH * 0.3)], (130, 130, 140), 0.025)
    elif k == 'goat' and sp.get('acc') and not back:
        # red neck scarf with a little brass bell
        sc = sp['acc']
        cv.poly([(cx - bw * 0.42, topY - 0.02), (cx + bw * 0.42, topY - 0.02), (cx + bw * 0.38, topY + 0.09), (cx - bw * 0.38, topY + 0.09)], sc, OL, 0.012)
        cv.circ(cx + t * 0.06, topY + 0.15, 0.06, (240, 190, 60), OL, 0.012, 12)
        cv.circ(cx + t * 0.06, topY + 0.19, 0.016, (90, 60, 30), None, 0, 6)
    elif k == 'elephant' and sp.get('acc'):
        cv.poly([(cx - bw * 0.4, topY + 0.05), (cx + bw * 0.4, topY + 0.05), (cx, topY + 0.25)], sp['acc'], OL, 0.015)
    elif k in ('fox', 'hippo', 'zebra', 'deer', 'smallmonkey', 'panda') and sp.get('acc'):
        if not back:
            cv.poly([(cx - 0.1, topY + 0.05), (cx - 0.02, topY + 0.1), (cx - 0.1, topY + 0.15)], sp['acc'], OL, 0.01)
            cv.poly([(cx + 0.1, topY + 0.05), (cx + 0.02, topY + 0.1), (cx + 0.1, topY + 0.15)], sp['acc'], OL, 0.01)
            cv.circ(cx, topY + 0.1, 0.025, sp['acc'], OL, 0.008, 8)


# ================================================================ cloud kingdom cast (EP015)
def draw_cloud(cv, sp, p):
    """baby cloud (and the grey rain clouds): puffy floating cloud body with a face and tiny puff arms, no legs.
    sp['rain'] = [(t0, t1)] -> rain pours out under it down to the ground (p['h'] = height above the ground)."""
    t = p['t']
    tu = p['turn']
    back = p['back'] > 0.5
    k = sp['H'] / 1.25
    hov = sp.get('hover', 0.4) * k
    bob = math.sin(t * 2.4 + sp['H']) * 0.035 * k
    cy = -(hov + 0.42 * k) + bob
    col = sp['fur']
    W = 0.52 * k
    puffs = [(-0.95, 0.14, 0.42), (-0.52, -0.2, 0.5), (0.04, -0.34, 0.58), (0.56, -0.16, 0.5), (0.97, 0.15, 0.4),
             (0.0, 0.14, 0.56), (-0.56, 0.22, 0.42), (0.56, 0.22, 0.42)]
    # rain under the cloud
    for (a0, a1) in sp.get('rain', ()):
        if a0 <= t < a1:
            gy = p.get('h', 0.0)
            top = cy + 0.25 * W
            L = max(0.3, gy - top)
            for i in range(40):
                rx = (((i * 37) % 41) / 40.0 - 0.5) * 1.8 * W
                ph = ((t * 2.2) + (i * 0.618)) % 1.0
                yy = top + ph * L
                cv.line([(rx, yy), (rx - 0.012, yy + 0.13 * k)], (96, 156, 230), 0.036 * k)
            # splash ring on the ground
            if gy > 0.2:
                for i in range(4):
                    u = (t * 1.7 + i * 0.25) % 1.0
                    cv.line(ell_pts(((i * 0.37) % 1 - 0.5) * W * 1.4, gy, 0.05 + 0.14 * u, 0.02 + 0.04 * u, 0, 12),
                            mix((150, 200, 240), (255, 255, 255), u), 0.012)
            break
    for (ox, oy, r) in puffs:
        cv.circ(ox * W, cy + oy * W, r * W + 0.028, OL, None, 0, 24)
    for (ox, oy, r) in puffs:
        cv.circ(ox * W, cy + oy * W, r * W, col, None, 0, 24)
    # soft shading underneath + highlight on top
    cv.ell(0, cy + 0.5 * W, 0.8 * W, 0.08 * W, shade(col, 0.93), None, 0)
    cv.circ(-0.35 * W, cy - 0.45 * W, 0.18 * W, shade(col, 1.06), None, 0, 14)
    fx = tu * 0.2 * W
    fy = cy + 0.02 * W
    # little puff arms
    for s, key in ((-1, 'armL'), (1, 'armR')):
        a1, a2 = p[key]
        a1 = a1 + 0.75 * (1 - clamp(a1 / 2.6))
        sx = s * 0.9 * W
        shY = fy + 0.05 * W
        al = sp['arm'] * k
        e = (sx + s * math.sin(a1) * al * 0.5, shY + math.cos(a1) * al * 0.5)
        h = (e[0] + s * math.sin(a1 + a2) * al * 0.5, e[1] + math.cos(a1 + a2) * al * 0.5)
        cv.limb([(sx, shY), e, h], col, sp['limb'] * k, OL, 0.022)
        cv.circ(h[0], h[1], sp['limb'] * 0.75 * k, col, OL, 0.02, 14)
    if back:
        return
    R = 0.3 * k
    eyes(cv, sp, p, fx, fy - R * 0.12, R * 0.52, R * 0.3)
    brows(cv, sp, p, fx, fy - R * 0.62, R * 0.52, R * 0.22)
    for s_ in (-1, 1):
        cv.ell(fx + s_ * R * 0.95, fy + R * 0.32, R * 0.2, R * 0.12, (250, 170, 190), None, 0)
    mouth(cv, p, fx - tu * R * 0.1, fy + R * 0.4, R * 0.42)


def head_goat(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    horn = (176, 150, 116)
    # curled horns sweeping back
    for s in (-1, 1):
        bx = hx + s * R * 0.38 + t * R * 0.15
        pts = bez((bx, hy - R * 0.7), (bx + s * R * 0.2, hy - R * 1.6), (bx + s * R * 1.3, hy - R * 1.5), (bx + s * R * 1.05, hy - R * 0.7), 14)
        cv.limb(pts, horn, R * 0.22, OL, 0.012)
        for j in range(3, 12, 3):
            a, b = pts[j], pts[j + 1]
            cv.line([(a[0] - R * 0.08, a[1]), (a[0] + R * 0.08, a[1] + R * 0.05)], shade(horn, 0.8), R * 0.04)
    # floppy sideways ears
    for s in (-1, 1):
        cv.ell(hx + s * R * 1.0 + t * R * 0.2, hy - R * 0.25, R * 0.42, R * 0.17, f, OL, 0.015, s * 0.35)
        cv.ell(hx + s * R * 1.02 + t * R * 0.2, hy - R * 0.24, R * 0.26, R * 0.08, (240, 170, 170), None, 0, s * 0.35)
    cv.ell(hx, hy, R * 0.82, R * 0.95, f, OL, 0.02)
    if back:
        return
    fx = hx + t * R * 0.4
    # brown patch over the right eye + tuft
    cv.ell(fx + R * 0.32, hy - R * 0.2, R * 0.34, R * 0.3, (170, 120, 80), None, 0, 0.3)
    for (ox, a) in ((-0.12, -0.4), (0.0, 0.0), (0.12, 0.4)):
        x0 = hx + ox * R
        cv.poly(qbez((x0 - R * 0.07, hy - R * 0.85), (x0 + math.sin(a) * R * 0.25, hy - R * 1.25), (x0 + R * 0.07, hy - R * 0.85), 8), f, OL, 0.01)
    # long muzzle + beard
    cv.ell(fx, hy + R * 0.55, R * 0.5, R * 0.38, sp['belly'], OL, 0.014)
    cv.poly([(fx - R * 0.2, hy + R * 0.85), (fx + R * 0.2, hy + R * 0.85), (fx + R * 0.02, hy + R * 1.45)], (222, 210, 186), OL, 0.012)
    for s in (-1, 1):
        cv.ell(fx + s * R * 0.16, hy + R * 0.42, R * 0.07, R * 0.05, (80, 60, 56), None, 0)
    eyes(cv, sp, p, hx, hy - R * 0.15, R * 0.4, R * 0.24)
    brows(cv, sp, p, hx, hy - R * 0.55, R * 0.4, R * 0.2)
    mouth(cv, p, hx, hy + R * 0.66, R * 0.24)


def head_bat(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    for s in (-1, 1):
        bx = hx + s * R * 0.5 + t * R * 0.2
        cv.poly([(bx - s * R * 0.32, hy - R * 0.55), (bx + s * R * 0.62, hy - R * 1.75), (bx + s * R * 0.62, hy - R * 0.3)], f, OL, 0.016)
        cv.poly([(bx - s * R * 0.12, hy - R * 0.62), (bx + s * R * 0.5, hy - R * 1.45), (bx + s * R * 0.48, hy - R * 0.45)], (236, 160, 186), None, 0)
    cv.ell(hx, hy, R, R * 0.92, f, OL, 0.02)
    for (ox, a) in ((-0.1, -0.4), (0.06, 0.3)):
        x0 = hx + ox * R
        cv.poly(qbez((x0 - R * 0.07, hy - R * 0.86), (x0 + math.sin(a) * R * 0.3, hy - R * 1.22), (x0 + R * 0.07, hy - R * 0.86), 8), f, OL, 0.01)
    if back:
        return
    fx = hx + t * R * 0.35
    cv.ell(fx, hy + R * 0.32, R * 0.6, R * 0.45, sp['belly'], None, 0)
    eyes(cv, sp, p, hx, hy - R * 0.12, R * 0.4, R * 0.3)
    brows(cv, sp, p, hx, hy - R * 0.58, R * 0.4, R * 0.2)
    # little pig nose
    cv.ell(fx, hy + R * 0.18, R * 0.16, R * 0.1, (196, 120, 150), OL, 0.008)
    for s in (-1, 1):
        cv.circ(fx + s * R * 0.06, hy + R * 0.18, R * 0.03, (80, 40, 60), None, 0, 6)
    mouth(cv, p, hx, hy + R * 0.44, R * 0.26)
    if p['mouth'] in ('smile', 'grin', 'laugh', 'smirk', 'tongue', 'innocent'):
        mx = fx + t * R * 0.1
        for s in (-1, 1):
            cv.poly([(mx + s * R * 0.14 - R * 0.04, hy + R * 0.47), (mx + s * R * 0.14 + R * 0.04, hy + R * 0.47),
                     (mx + s * R * 0.14, hy + R * 0.6)], (255, 255, 255), OL, 0.006)
    for s in (-1, 1):
        cv.ell(fx + s * R * 0.62, hy + R * 0.25, R * 0.14, R * 0.09, (236, 140, 170), None, 0)


def head_bird(cv, sp, p, hx, hy, R):
    """EP017 birds on the eagle body: pigeon (grey, shiny purple-green neck, small dark beak with a white bump, pink-orange
    eyes ring), hawk (brown, cream face, hooked dark beak, ranger hat), kite (dark brown, pale grey head, yellow beak, sharp brows)"""
    b = sp['bird']
    if b in ('goose', 'stork', 'swallow'):
        from .birdchars import head_bird2
        return head_bird2(cv, sp, p, hx, hy, R)
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    if b == 'pigeon':
        if sp.get('white'):
            # Postie: white homing pigeon with a blue postman cap
            cv.ell(hx, hy, R * 0.92, R * 0.95, f, OL, 0.02)
            if not any(a0 <= p['t'] < a1 for (a0, a1) in sp.get('acc_off', ())):
                cv.ell(hx, hy - R * 0.72, R * 0.62, R * 0.26, (50, 90, 190), OL, 0.014)
                cv.poly([(hx - R * 0.1 + t * R * 0.3, hy - R * 0.6), (hx + R * 0.7 + t * R * 0.3, hy - R * 0.55), (hx + R * 0.6 + t * R * 0.3, hy - R * 0.45),
                         (hx - R * 0.1 + t * R * 0.3, hy - R * 0.5)], (30, 40, 80), OL, 0.01)
                cv.circ(hx + t * R * 0.2, hy - R * 0.78, R * 0.08, (250, 206, 60), None, 0, 8)
        else:
            cv.ell(hx, hy + R * 0.65, R * 0.92, R * 0.45, (120, 90, 160), OL, 0.016)       # shiny neck (purple)
            cv.ell(hx + R * 0.25, hy + R * 0.72, R * 0.5, R * 0.25, (80, 170, 130), None, 0)  # green sheen
            cv.ell(hx, hy, R * 0.92, R * 0.95, shade(f, 0.95), OL, 0.02)
        if back:
            return
        fx = hx + t * R * 0.5
        for s_ in (-1, 1):
            ex = hx + s_ * R * 0.4 * (1 - 0.35 * abs(t)) + t * R * 0.24
            cv.circ(ex, hy - R * 0.1, R * 0.31, (250, 140, 70) if not sp.get('white') else (250, 200, 200), None, 0, 14)  # eye ring
        eyes(cv, sp, p, hx, hy - R * 0.1, R * 0.4, R * 0.24)
        brows(cv, sp, p, hx, hy - R * 0.48, R * 0.4, R * 0.18)
        cv.poly([(fx - R * 0.16, hy + R * 0.2), (fx + R * 0.16, hy + R * 0.2), (fx + t * R * 0.15, hy + R * 0.58)], (70, 60, 66), OL, 0.012)
        cv.ell(fx, hy + R * 0.22, R * 0.15, R * 0.08, (250, 250, 250), OL, 0.008)
        if p['mouth'] in ('o', 'wow', 'grin', 'laugh', 'talk'):
            cv.poly([(fx - R * 0.1, hy + R * 0.38), (fx + R * 0.1, hy + R * 0.38), (fx, hy + R * 0.5)], (150, 50, 60), None, 0)
        return
    if b == 'hawk':
        cv.ell(hx, hy, R * 0.95, R, f, OL, 0.022)
        if not back:
            cv.ell(hx + t * R * 0.3, hy + R * 0.28, R * 0.7, R * 0.62, (246, 232, 206), None, 0)   # cream face
        if not any(a0 <= p['t'] < a1 for (a0, a1) in sp.get('acc_off', ())):
            # park ranger hat: wide tan brim, pinched crown, green band
            cv.ell(hx, hy - R * 0.78, R * 1.5, R * 0.3, (196, 160, 100), OL, 0.016)
            cv.poly([(hx - R * 0.62, hy - R * 0.82), (hx + R * 0.62, hy - R * 0.82), (hx + R * 0.48, hy - R * 1.5), (hx, hy - R * 1.36),
                     (hx - R * 0.48, hy - R * 1.5)], (206, 172, 112), OL, 0.016)
            cv.poly([(hx - R * 0.62, hy - R * 0.82), (hx + R * 0.62, hy - R * 0.82), (hx + R * 0.6, hy - R * 0.98), (hx - R * 0.6, hy - R * 0.98)],
                    (60, 110, 60), None, 0)
        if back:
            return
        fx = hx + t * R * 0.45
        eyes(cv, sp, p, hx, hy - R * 0.1, R * 0.4, R * 0.24)
        brows(cv, sp, p, hx, hy - R * 0.44, R * 0.42, R * 0.24)
        beak = (70, 66, 76)
        cv.poly([(fx - R * 0.26, hy + R * 0.14), (fx + R * 0.26, hy + R * 0.14), (fx + R * 0.28, hy + R * 0.38),
                 (fx + R * 0.08, hy + R * 0.72), (fx - R * 0.02, hy + R * 0.58), (fx - R * 0.24, hy + R * 0.4)], beak, OL, 0.014)
        cv.ell(fx, hy + R * 0.17, R * 0.26, R * 0.08, (250, 200, 60), OL, 0.008)
        if p['mouth'] in ('o', 'wow', 'grin', 'laugh', 'talk'):
            cv.poly([(fx - R * 0.18, hy + R * 0.42), (fx + R * 0.2, hy + R * 0.42), (fx, hy + R * 0.56)], (150, 50, 50), None, 0)
        return
    # kite
    hc = (196, 186, 176)
    cv.ell(hx, hy, R * 0.92, R, hc, OL, 0.02)
    for j in range(6):
        a = math.pi * (0.15 + 0.14 * j)
        cv.line([(hx + math.cos(a) * R * 0.3, hy - math.sin(a) * R * 0.3), (hx + math.cos(a) * R * 0.8, hy - math.sin(a) * R * 0.8)],
                shade(hc, 0.8), R * 0.06)
    if back:
        return
    fx = hx + t * R * 0.45
    eyes(cv, sp, p, hx, hy - R * 0.12, R * 0.4, R * 0.24)
    brows(cv, sp, p, hx, hy - R * 0.46, R * 0.42, R * 0.22)
    beak = (250, 206, 60)
    cv.poly([(fx - R * 0.24, hy + R * 0.14), (fx + R * 0.24, hy + R * 0.14), (fx + R * 0.24, hy + R * 0.36),
             (fx + R * 0.04, hy + R * 0.66), (fx - R * 0.04, hy + R * 0.52), (fx - R * 0.22, hy + R * 0.38)], beak, OL, 0.014)
    cv.poly([(fx + R * 0.0, hy + R * 0.48), (fx + R * 0.2, hy + R * 0.4), (fx + R * 0.04, hy + R * 0.66)], (60, 56, 60), None, 0)
    if p['mouth'] in ('o', 'wow', 'grin', 'laugh', 'talk'):
        cv.poly([(fx - R * 0.16, hy + R * 0.4), (fx + R * 0.18, hy + R * 0.4), (fx, hy + R * 0.52)], (150, 50, 50), None, 0)


def head_eagle(cv, sp, p, hx, hy, R):
    if sp.get('bird'):
        return head_bird(cv, sp, p, hx, hy, R)
    t = p['turn']
    back = p['back'] > 0.5
    wh = (252, 250, 246)
    # white head with a few feather spikes at the back
    for j in range(4):
        a = math.pi * (0.85 + 0.12 * j)
        cv.poly([(hx + math.cos(a) * R * 0.7, hy + math.sin(a) * R * 0.7 - R * 0.1), (hx + math.cos(a) * R * 1.3 - t * R * 0.3, hy + math.sin(a) * R * 1.15),
                 (hx + math.cos(a + 0.3) * R * 0.8, hy + math.sin(a + 0.3) * R * 0.8)], wh, OL, 0.012)
    cv.ell(hx, hy, R * 0.95, R, wh, OL, 0.022)
    if sp.get('acc') == 'cap' and not any(a0 <= p['t'] < a1 for (a0, a1) in sp.get('acc_off', ())):
        # traffic police cap: navy crown, black visor, gold badge
        cv.poly([(hx - R * 0.95, hy - R * 0.55), (hx + R * 0.95, hy - R * 0.55), (hx + R * 1.15, hy - R * 1.15), (hx - R * 1.15, hy - R * 1.15)],
                (40, 58, 120), OL, 0.016)
        cv.poly([(hx - R * 0.95, hy - R * 0.62), (hx + R * 0.95, hy - R * 0.62), (hx + R * 0.95, hy - R * 0.5), (hx - R * 0.95, hy - R * 0.5)],
                (250, 250, 250), None, 0)
        if not back:
            cv.poly([(hx - R * 0.85 + t * R * 0.3, hy - R * 0.55), (hx + R * 0.85 + t * R * 0.3, hy - R * 0.55), (hx + R * 0.6 + t * R * 0.5, hy - R * 0.32),
                     (hx - R * 0.6 + t * R * 0.5, hy - R * 0.32)], (30, 30, 36), OL, 0.012)
            cv.circ(hx + t * R * 0.3, hy - R * 0.86, R * 0.16, (250, 200, 50), OL, 0.01, 10)
    if back:
        return
    fx = hx + t * R * 0.45
    eyes(cv, sp, p, hx, hy - R * 0.12, R * 0.4, R * 0.24)
    # thick brows give the eagle his serious police look (still follow the expression)
    brows(cv, sp, p, hx, hy - R * 0.44, R * 0.42, R * 0.24)
    # big yellow hooked beak
    beak = (250, 196, 50)
    cv.poly([(fx - R * 0.3, hy + R * 0.12), (fx + R * 0.3, hy + R * 0.12), (fx + R * 0.32, hy + R * 0.4),
             (fx + R * 0.1, hy + R * 0.78), (fx - R * 0.02, hy + R * 0.62), (fx - R * 0.28, hy + R * 0.42)], beak, OL, 0.014)
    cv.line([(fx - R * 0.22, hy + R * 0.44), (fx + R * 0.24, hy + R * 0.44)], shade(beak, 0.7), R * 0.05)
    if p['mouth'] in ('o', 'wow', 'grin', 'laugh', 'talk'):
        cv.poly([(fx - R * 0.2, hy + R * 0.48), (fx + R * 0.22, hy + R * 0.48), (fx, hy + R * 0.62)], (120, 40, 40), None, 0)


def draw_wing(cv, sp, k, s, cx, shY, e, h, hipY, bwx):
    """bat membrane / eagle feather wing from the shoulder along the arm, back to the waist"""
    hip = (cx + s * bwx * 0.45, hipY - sp['bodyH'] * 0.2)
    if k == 'bat':
        mc = (82, 64, 112)
        dx, dy = h[0] - e[0], h[1] - e[1]
        L = math.hypot(dx, dy) + 1e-6
        ux, uy = dx / L, dy / L
        ext = 0.3 + 0.7 * clamp((shY - h[1] + 0.1) / 0.4)
        f1 = (h[0] + ux * 0.3 * ext, h[1] + uy * 0.3 * ext)
        ox, oy = s * 0.75, 0.66 if ext > 0.6 else 0.2
        f2 = (h[0] + ox * 0.36 * ext, h[1] + oy * 0.36 * ext)
        mid = ((h[0] + hip[0]) / 2, (h[1] + hip[1]) / 2)
        f3 = (mid[0] + s * 0.3 * ext, mid[1] + 0.1 * ext)
        def sc(a, b):
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            return (lerp(m[0], h[0], 0.25), lerp(m[1], h[1], 0.25))
        pts = [(cx + s * bwx * 0.4, shY), e, h, f1, sc(f1, f2), f2, sc(f2, f3), f3, sc(f3, hip), hip]
        cv.poly(pts, mc, OL, 0.014)
        for f in (f1, f2, f3):
            cv.line([h, f], shade(mc, 0.7), 0.014)
    else:
        fc = shade(sp['fur'], 0.85)
        pts = [(cx + s * bwx * 0.4, shY), e, h]
        for j in range(1, 5):
            u = j / 4.0
            bx = lerp(h[0], hip[0], u)
            by = lerp(h[1], hip[1], u)
            dx, dy = h[0] - e[0], h[1] - e[1]
            L = math.hypot(dx, dy) + 1e-6
            pts.append((bx + dx / L * 0.12, by + dy / L * 0.12))
            pts.append((lerp(bx, cx, 0.08), lerp(by, (shY + hipY) / 2, 0.08)))
        cv.poly(pts, fc, OL, 0.014)
        # feather fingers at the wing tip
        dx, dy = h[0] - e[0], h[1] - e[1]
        a0 = math.atan2(dy, dx)
        for j in (-1, 0, 1):
            a = a0 + j * 0.35
            cv.ell(h[0] + math.cos(a) * 0.12, h[1] + math.sin(a) * 0.12, 0.13, 0.045, sp.get('wingtip') or shade(sp['fur'], 0.7), OL, 0.01, a)


HEADS.update(goat=head_goat, bat=head_bat, eagle=head_eagle, cloud=None)


# ================================================================ mystery letter cast (EP016)
BERRY = [(220, 40, 60), (80, 60, 170), (230, 60, 90)]


def spikes_ring(cv, sp, p, cx, cy, rx, ry, n, L, a0=-math.pi * 1.05, a1=math.pi * 0.05):
    sc = shade(sp['fur'], 0.72)
    for j in range(n):
        a = lerp(a0, a1, j / (n - 1))
        bx, by = cx + math.cos(a) * rx, cy + math.sin(a) * ry
        tx, ty = cx + math.cos(a) * (rx + L), cy + math.sin(a) * (ry + L)
        nx, ny = -math.sin(a) * 0.06, math.cos(a) * 0.06
        cv.poly([(bx - nx, by - ny), (bx + nx, by + ny), (tx, ty)], sc, OL, 0.01)
    _berries(cv, sp, p, cx, cy, rx + L * 0.5, ry + L * 0.5, a0, a1)


def _berries(cv, sp, p, cx, cy, rx, ry, a0, a1, rot=0.0):
    if not any(w0 <= p['t'] < w1 for (w0, w1) in sp.get('berries', ())):
        return
    for j in range(9):
        a = lerp(a0, a1, (j * 0.37) % 1.0) + rot
        cv.circ(cx + math.cos(a) * rx, cy + math.sin(a) * ry, 0.055, BERRY[j % 3], OL, 0.01, 10)
        cv.circ(cx + math.cos(a) * rx - 0.015, cy + math.sin(a) * ry - 0.018, 0.014, (255, 220, 230), None, 0, 6)


def draw_hedgeball(cv, sp, p):
    """Pip rolled into a spiky ball (rolls with the distance travelled; p['x'] = world x)"""
    r = 0.36
    cy = -r
    rot = p.get('x', 0.0) / (r + 0.1)
    sc = shade(sp['fur'], 0.72)
    cv.circ(0, cy, r, sp['fur'], OL, 0.02, 24)
    n = 22
    for j in range(n):
        a = rot + j * 2 * math.pi / n
        bx, by = math.cos(a) * r * 0.95, cy + math.sin(a) * r * 0.95
        tx, ty = math.cos(a) * (r + 0.16), cy + math.sin(a) * (r + 0.16)
        nx, ny = -math.sin(a) * 0.05, math.cos(a) * 0.05
        cv.poly([(bx - nx, by - ny), (bx + nx, by + ny), (tx, ty)], sc, OL, 0.01)
    # the little nose + a shut eye peeking out, turning with the ball
    fa = rot + math.pi * 0.3
    fx, fy = math.cos(fa) * r * 0.55, cy + math.sin(fa) * r * 0.55
    cv.circ(fx, fy, r * 0.32, sp['belly'], None, 0, 14)
    cv.circ(fx + math.cos(fa) * r * 0.28, fy + math.sin(fa) * r * 0.28, 0.035, (40, 30, 30), None, 0, 8)
    _berries(cv, sp, p, 0, cy, r + 0.08, r + 0.08, 0, 2 * math.pi, rot)
    if any(w0 <= p['t'] < w1 for (w0, w1) in sp.get('letter_stuck', ())):
        cv.push(); cv.tr(math.cos(rot + 2.2) * (r + 0.06), cy + math.sin(rot + 2.2) * (r + 0.06)); cv.rot(rot)
        cv.sc(1.6)
        IT.draw_item(cv, 'letter', 1)
        cv.pop()


def head_hedgehog(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    spikes_ring(cv, sp, p, hx - t * R * 0.2, hy - R * 0.1, R * 0.95, R * 0.95, 13, R * 0.55, -math.pi * 1.1, math.pi * 0.1)
    for s_ in (-1, 1):
        cv.circ(hx + s_ * R * 0.7 + t * R * 0.2, hy - R * 0.6, R * 0.2, f, OL, 0.012, 12)
    cv.ell(hx, hy, R, R * 0.92, f, OL, 0.02)
    if back:
        return
    fx = hx + t * R * 0.45
    cv.ell(fx, hy + R * 0.18, R * 0.78, R * 0.7, sp['belly'], None, 0)
    # pointy snout
    cv.poly([(fx - R * 0.28, hy + R * 0.2), (fx + R * 0.28, hy + R * 0.2), (fx + t * R * 0.3, hy + R * 0.72)], sp['belly'], OL, 0.012)
    cv.circ(fx + t * R * 0.3, hy + R * 0.72, R * 0.12, (40, 30, 30), None, 0, 10)
    eyes(cv, sp, p, hx, hy - R * 0.05, R * 0.36, R * 0.24)
    brows(cv, sp, p, hx, hy - R * 0.45, R * 0.36, R * 0.18)
    for s_ in (-1, 1):
        cv.ell(fx + s_ * R * 0.55, hy + R * 0.3, R * 0.15, R * 0.09, (246, 150, 160), None, 0)
    mouth(cv, p, hx, hy + R * 0.5, R * 0.2)


def head_beaver(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    for s_ in (-1, 1):
        cv.circ(hx + s_ * R * 0.78 + t * R * 0.2, hy - R * 0.62, R * 0.2, f, OL, 0.014, 12)
    cv.ell(hx, hy, R, R * 0.95, f, OL, 0.02)
    # yellow hard hat
    hc = (250, 200, 40)
    cv.poly(ell_pts(hx, hy - R * 0.45, R * 0.95, R * 0.75, 0, 20, math.pi, 2 * math.pi) + [(hx + R * 0.95, hy - R * 0.45)], hc, OL, 0.016)
    cv.poly([(hx - R * 1.15, hy - R * 0.5), (hx + R * 1.15, hy - R * 0.5), (hx + R * 1.1, hy - R * 0.38), (hx - R * 1.1, hy - R * 0.38)], shade(hc, 0.85), OL, 0.012)
    cv.line([(hx, hy - R * 1.18), (hx, hy - R * 0.55)], shade(hc, 0.75), R * 0.1)
    if back:
        return
    fx = hx + t * R * 0.4
    cv.ell(fx, hy + R * 0.42, R * 0.6, R * 0.42, sp['belly'], None, 0)
    cv.ell(fx, hy + R * 0.2, R * 0.16, R * 0.1, (40, 28, 24), None, 0)
    eyes(cv, sp, p, hx, hy - R * 0.12, R * 0.36, R * 0.22)
    brows(cv, sp, p, hx, hy - R * 0.36, R * 0.36, R * 0.16)
    mouth(cv, p, fx, hy + R * 0.45, R * 0.22)
    # BIG orange front teeth
    for s_ in (-1, 1):
        cv.poly([(fx + s_ * R * 0.01, hy + R * 0.5), (fx + s_ * R * 0.2, hy + R * 0.5), (fx + s_ * R * 0.19, hy + R * 0.86), (fx + s_ * R * 0.02, hy + R * 0.86)],
                (250, 170, 60), OL, 0.01)


def head_squirrel(cv, sp, p, hx, hy, R):
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    for s_ in (-1, 1):
        ex = hx + s_ * R * 0.55 + t * R * 0.2
        cv.poly([(ex - R * 0.25, hy - R * 0.6), (ex + s_ * R * 0.1, hy - R * 1.45), (ex + R * 0.25, hy - R * 0.6)], f, OL, 0.014)
        cv.poly([(ex - R * 0.12, hy - R * 0.68), (ex + s_ * R * 0.08, hy - R * 1.2), (ex + R * 0.12, hy - R * 0.68)], (250, 190, 170), None, 0)
        cv.line([(ex + s_ * R * 0.1, hy - R * 1.45), (ex + s_ * R * 0.22, hy - R * 1.7)], shade(f, 0.8), R * 0.08)
    cv.ell(hx, hy, R, R * 0.92, f, OL, 0.02)
    if back:
        return
    fx = hx + t * R * 0.4
    puff = any(w0 <= p['t'] < w1 for (w0, w1) in sp.get('cheeks', ()))
    cr = 0.42 if puff else 0.3
    for s_ in (-1, 1):
        cv.circ(fx + s_ * R * 0.48, hy + R * 0.38, R * cr, sp['belly'], OL if puff else None, 0.012 if puff else 0, 14)
    cv.ell(fx, hy + R * 0.42, R * 0.4, R * 0.3, sp['belly'], None, 0)
    cv.ell(fx, hy + R * 0.24, R * 0.12, R * 0.08, (50, 30, 26), None, 0)
    eyes(cv, sp, p, hx, hy - R * 0.14, R * 0.38, R * 0.27)
    brows(cv, sp, p, hx, hy - R * 0.56, R * 0.38, R * 0.17)
    mouth(cv, p, fx, hy + R * 0.5, R * 0.2)
    for s_ in (-1, 1):
        cv.poly([(fx + s_ * R * 0.01, hy + R * 0.56), (fx + s_ * R * 0.12, hy + R * 0.56), (fx + s_ * R * 0.11, hy + R * 0.74), (fx + s_ * R * 0.02, hy + R * 0.74)],
                (255, 255, 250), OL, 0.006)


HEADS.update(hedgehog=head_hedgehog, beaver=head_beaver, squirrel=head_squirrel)



# ================================================================ ship cast (EP018)
def head_otter(cv, sp, p, hx, hy, R):
    """Ollie Otter: round brown head, small round ears low on the sides, BIG cream face patch, dark round nose,
    long white whiskers; optional sailor cap (sp['sailor_cap'])."""
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    for s_ in (-1, 1):
        cv.circ(hx + s_ * R * 0.85 + t * R * 0.15, hy - R * 0.45, R * 0.2, f, OL, 0.016, 12)
        cv.circ(hx + s_ * R * 0.85 + t * R * 0.15, hy - R * 0.45, R * 0.1, shade(f, 0.7), None, 0, 8)
    cv.ell(hx, hy, R, R * 0.92, f, OL, 0.022)
    if sp.get('sailor_cap'):
        cv.ell(hx, hy - R * 0.7, R * 0.78, R * 0.3, (250, 250, 250), OL, 0.016)
        cv.poly([(hx - R * 0.72, hy - R * 0.62), (hx + R * 0.72, hy - R * 0.62), (hx + R * 0.66, hy - R * 0.48),
                 (hx - R * 0.66, hy - R * 0.48)], (40, 60, 120), OL, 0.012)
    if back:
        return
    fx = hx + t * R * 0.45
    cv.ell(fx, hy + R * 0.25, R * 0.72, R * 0.62, sp['belly'], None, 0)
    eyes(cv, sp, p, hx + t * R * 0.1, hy - R * 0.2, R * 0.36, R * 0.2)
    brows(cv, sp, p, hx + t * R * 0.1, hy - R * 0.5, R * 0.36, R * 0.16)
    cv.ell(fx, hy + R * 0.12, R * 0.2, R * 0.13, (50, 34, 30), OL, 0.008)
    cv.ell(fx - R * 0.06, hy + R * 0.08, R * 0.06, R * 0.03, (130, 110, 110), None, 0)
    for s_ in (-1, 1):
        for j in (-1, 0, 1):
            cv.line([(fx + s_ * R * 0.25, hy + R * (0.28 + j * 0.06)), (fx + s_ * R * 0.85, hy + R * (0.2 + j * 0.14))], (250, 250, 246), R * 0.03)
        cv.circ(fx + s_ * R * 0.18, hy + R * 0.3, R * 0.03, shade(sp['belly'], 0.7), None, 0, 6)
    mouth(cv, p, fx, hy + R * 0.45, R * 0.22)
    if p['mouth'] in ('grin', 'laugh', 'smile', 'o', 'wow'):
        cv.poly([(fx - R * 0.07, hy + R * 0.42), (fx + R * 0.07, hy + R * 0.42), (fx + R * 0.06, hy + R * 0.54), (fx - R * 0.06, hy + R * 0.54)],
                (255, 255, 250), OL, 0.006)


def _patch_side(sp, t):
    side = sp.get('patch', 1)
    for (tk, sd) in sp.get('patch_keys', ()):
        if t >= tk:
            side = sd
    return side


def head_raccoon(cv, sp, p, hx, hy, R):
    """Captain Halfbeard: grey raccoon, black bandit mask, pointy ears, white muzzle; HALF a pirate: half a black
    tricorn hat (left half only), a scruffy beard on one cheek, an eye patch that slips between the eyes
    (sp['patch_keys'] = [(t, -1|1|0), ...]; 0 = patch up on the forehead)."""
    t = p['turn']
    back = p['back'] > 0.5
    f = sp['fur']
    for s_ in (-1, 1):
        ex = hx + s_ * R * 0.62 + t * R * 0.15
        cv.poly([(ex - R * 0.28, hy - R * 0.55), (ex + R * 0.28, hy - R * 0.55), (ex + s_ * R * 0.1, hy - R * 1.15)], f, OL, 0.016)
        cv.poly([(ex - R * 0.14, hy - R * 0.6), (ex + R * 0.14, hy - R * 0.6), (ex + s_ * R * 0.06, hy - R * 0.95)], (60, 60, 68), None, 0)
    cv.ell(hx, hy, R, R * 0.9, f, OL, 0.022)
    if sp.get('pirate') and not any(a0 <= p['t'] < a1 for (a0, a1) in sp.get('hat_off', ())):
        # HALF a tricorn hat: only the left half (screen left)
        hb = (34, 30, 34)
        cv.poly([(hx - R * 1.45, hy - R * 0.55), (hx - R * 0.02, hy - R * 0.68), (hx - R * 0.02, hy - R * 1.75), (hx - R * 0.7, hy - R * 1.45),
                 (hx - R * 1.3, hy - R * 1.2)], hb, OL, 0.018)
        cv.line([(hx - R * 1.4, hy - R * 0.62), (hx - R * 0.04, hy - R * 0.76)], (240, 200, 70), R * 0.08)
        # torn edge
        for j in range(4):
            cv.poly([(hx - R * 0.02, hy - R * (0.75 + j * 0.25)), (hx + R * 0.14, hy - R * (0.87 + j * 0.25)), (hx - R * 0.02, hy - R * (0.99 + j * 0.25))],
                    hb, OL, 0.008)
        cv.circ(hx - R * 0.62, hy - R * 1.12, R * 0.18, (250, 250, 246), OL, 0.008, 10)
        cv.line([(hx - R * 0.78, hy - R * 1.24), (hx - R * 0.46, hy - R * 0.98)], (250, 250, 246), R * 0.05)
    if sp.get('pirate') and p['t'] >= sp.get('knit_t', 1e9) and not any(a0 <= p['t'] < a1 for (a0, a1) in sp.get('hat_off', ())):
        # Grandma's pink knitted RIGHT half -> the hat is complete (half black, half pink)
        kc = (240, 140, 170)
        cv.poly([(hx + R * 0.02, hy - R * 0.68), (hx + R * 1.45, hy - R * 0.55), (hx + R * 1.3, hy - R * 1.2), (hx + R * 0.7, hy - R * 1.45),
                 (hx + R * 0.02, hy - R * 1.75)], kc, OL, 0.018)
        for j in range(4):
            cv.line([(hx + R * 0.1, hy - R * (0.8 + j * 0.22)), (hx + R * 1.25, hy - R * (0.66 + j * 0.15))], (250, 190, 210), R * 0.05)
        cv.circ(hx + R * 0.75, hy - R * 1.55, R * 0.16, (255, 220, 236), OL, 0.01, 10)
    if back:
        return
    fx = hx + t * R * 0.4
    # black bandit mask across the eyes
    cv.poly(ell_pts(hx + t * R * 0.15, hy - R * 0.12, R * 0.9, R * 0.3, 0, 24), (54, 54, 62), None, 0)
    cv.ell(fx, hy + R * 0.38, R * 0.55, R * 0.42, (246, 246, 250), None, 0)
    for s_ in (-1, 1):
        cv.ell(hx + s_ * R * 0.5 + t * R * 0.2, hy - R * 0.5, R * 0.22, R * 0.1, (246, 246, 250), None, 0)
    side = _patch_side(sp, p['t']) if sp.get('pirate') else None
    eyes(cv, sp, p, hx + t * R * 0.1, hy - R * 0.14, R * 0.4, R * 0.22)
    brows(cv, sp, p, hx + t * R * 0.1, hy - R * 0.46, R * 0.4, R * 0.18, (250, 250, 250))
    if side in (-1, 0, 1):
        if side == 0:
            # patch pushed up onto the forehead
            cv.ell(hx + t * R * 0.1, hy - R * 0.62, R * 0.2, R * 0.13, (20, 20, 24), OL, 0.01)
            cv.line([(hx - R * 0.95, hy - R * 0.55), (hx + R * 0.95, hy - R * 0.62)], (20, 20, 24), R * 0.05)
        else:
            ex = hx + t * R * 0.1 + side * R * 0.4 * (1 - 0.35 * abs(t)) + t * R * 0.24
            cv.ell(ex, hy - R * 0.14, R * 0.27, R * 0.25, (20, 20, 24), OL, 0.012)
            cv.line([(hx - R * 0.95, hy - R * (0.42 if side > 0 else 0.0)), (ex, hy - R * 0.2), (hx + R * 0.95, hy - R * (0.0 if side > 0 else 0.42))],
                    (20, 20, 24), R * 0.05)
    cv.ell(fx, hy + R * 0.2, R * 0.15, R * 0.1, (30, 26, 30), None, 0)
    mouth(cv, p, fx, hy + R * 0.45, R * 0.24)
    if sp.get('pirate'):
        # HALF a beard: scruffy black on the right cheek only
        for j in range(6):
            a = 0.2 + j * 0.22
            cv.poly([(fx + R * 0.15, hy + R * 0.5), (fx + R * (0.2 + 0.55 * math.cos(a)), hy + R * (0.5 + 0.45 * math.sin(a))),
                     (fx + R * (0.35 + 0.4 * math.cos(a + 0.15)), hy + R * (0.48 + 0.3 * math.sin(a + 0.15)))], (44, 36, 36), None, 0)


def head_bear_cap(cv, sp, p, hx, hy, R):
    head_bear(cv, sp, p, hx, hy, R)
    if sp.get('captain'):
        cv.poly([(hx - R * 0.85, hy - R * 0.62), (hx + R * 0.85, hy - R * 0.62), (hx + R * 0.95, hy - R * 1.12), (hx - R * 0.95, hy - R * 1.12)],
                (250, 250, 250), OL, 0.018)
        cv.poly([(hx - R * 0.85, hy - R * 0.62), (hx + R * 0.85, hy - R * 0.62), (hx + R * 0.85, hy - R * 0.74), (hx - R * 0.85, hy - R * 0.74)],
                (40, 58, 110), None, 0)
        if p['back'] < 0.5:
            t = p['turn']
            cv.poly([(hx - R * 0.75 + t * R * 0.3, hy - R * 0.6), (hx + R * 0.75 + t * R * 0.3, hy - R * 0.6), (hx + R * 0.55 + t * R * 0.45, hy - R * 0.42),
                     (hx - R * 0.55 + t * R * 0.45, hy - R * 0.42)], (30, 30, 36), OL, 0.012)
            ax, ay = hx + t * R * 0.3, hy - R * 0.9
            cv.line([(ax, ay - R * 0.12), (ax, ay + R * 0.1)], (240, 200, 60), R * 0.05)
            cv.line(qbez((ax - R * 0.1, ay + R * 0.03), (ax, ay + R * 0.14), (ax + R * 0.1, ay + R * 0.03), 6), (240, 200, 60), R * 0.04)
            cv.line([(ax - R * 0.06, ay - R * 0.06), (ax + R * 0.06, ay - R * 0.06)], (240, 200, 60), R * 0.04)


def head_turtle_g(cv, sp, p, hx, hy, R):
    if sp.get('granny'):
        cv.circ(hx + p['turn'] * R * 0.1, hy - R * 0.95, R * 0.32, (246, 246, 250), OL, 0.014, 14)
    head_turtle(cv, sp, p, hx, hy, R)
    if sp.get('granny') and p['back'] < 0.5:
        t = p['turn']
        for s_ in (-1, 1):
            ex = hx + s_ * R * 0.4 * (1 - 0.35 * abs(t)) + t * R * 0.24
            cv.circ(ex, hy - R * 0.12, R * 0.3, None, (150, 110, 60), 0.014, 16)
        cv.line([(hx - R * 0.12 + t * R * 0.24, hy - R * 0.14), (hx + R * 0.12 + t * R * 0.24, hy - R * 0.14)], (150, 110, 60), R * 0.04)


HEADS.update(otter=head_otter, raccoon=head_raccoon, bear=head_bear_cap, turtle=head_turtle_g)

from . import tinychars as _tinychars  # noqa: E402,F401  (EP019 tiny garden cast)
from . import antchars as _antchars  # noqa: E402,F401  (EP023 ant city cast)
from . import towerchars as _towerchars  # noqa: E402,F401  (EP024 clock tower cast)
from . import santachars as _santachars  # noqa: E402,F401  (EP025 Santa's flying ship cast)
from . import tigerchars as _tigerchars  # noqa: E402,F401  (EP027 runaway stripes cast)
