"""3D cast, 3D-004 (built the 2nd-generation way: hands with fingers, irises, lips, round-cone shapes).

  dune   - Dune the camel (sandy tan, ONE big wobbly hump, long curved neck, sleepy heavy-lidded eyes with lashes, big droopy
           LIPS with a split upper lip, hair tuft, knobby knees, wide two-toe feet, 3-finger hands)
  pebble - Pebble the penguin (small, navy-black back, white belly + face mask, orange beak that opens (tongue inside), orange
           feet, flippers, a blue knitted bobble hat)
  bruno  - Bruno the polar bear (big, cream fur, black nose, round ears, red-white striped ice-cream-man cap + apron)

Accessories (acc): dune: 'scarf' (Pebble's red scarf), 'pebhat' (Pebble's tiny bobble hat on his head), 'icicle' (under the
nose), 'snowcov' (snow on head + hump), 'shades' (sunglasses on the forehead), 'postcardR'/'postcardL', 'coneR'/'coneL',
'frosty' (blue-white frost on the fur), 'sweat'.  pebble: 'nohat', 'scarf', 'rodR' (fishing rod), 'fishR', 'sweat',
'coneR'.  bruno: 'mugR' (cocoa), 'box' (ice-cream box held in front with both hands).
Hand modes: 'pointR', 'thumbR', 'fistR', 'openR' (+L) like the other 2nd-gen characters.
"""
import math
import numpy as np
from .render import Ell, Cap, rot_x, rot_y, rot_z
from .cast3d import Rig, BASE, DARK, WHITE, face_parts, _arm_dir
from .cast3d_b import hand, hand_mode, taper, mouth2, _swing_arms, _leg, _frame

SNOW = (246, 250, 255)
SCARF = (220, 46, 52)
SCARF_S = (250, 236, 220)
HAT = (60, 120, 220)


def _postcard(rg, palm, R):
    """a little postcard: desert picture (sand, sun, palm) on the front"""
    c = palm + np.array([0, 0.07, 0])
    M = R @ np.diag([0.11, 0.075, 0.006])
    rg.out.append(Ell(c, M, (250, 244, 228), 0.2))
    n = R @ np.array([0, 0, 1.0])
    rg.out.append(Ell(c + n * 0.004 + R @ np.array([0, -0.025, 0]), R @ np.diag([0.1, 0.03, 0.004]), (240, 196, 110), 0.1))
    rg.out.append(Ell(c + n * 0.006 + R @ np.array([0.045, 0.035, 0]), R @ np.diag([0.022, 0.022, 0.003]), (255, 200, 40), 0.1, None, True))
    rg.out.append(Ell(c + n * 0.006 + R @ np.array([-0.04, 0.01, 0]), R @ np.diag([0.008, 0.035, 0.003]), (130, 90, 50), 0.1))
    rg.out.append(Ell(c + n * 0.007 + R @ np.array([-0.04, 0.045, 0]), R @ np.diag([0.035, 0.012, 0.003]), (60, 160, 70), 0.1))


def _cone(rg, palm, R, flavour=(250, 190, 210)):
    c = palm + np.array([0, 0.02, 0])
    up = np.array([0, 1.0, 0])
    rg.out.append(Cap(c - up * 0.05, c + up * 0.08, 0.008, (210, 150, 80), 0.2, r2=0.045))
    rg.out.append(Ell(c + up * 0.11, np.diag([0.05, 0.045, 0.05]), flavour, 0.4))


def _hand_items(rg, palm, acc, side, R):
    if ('postcard' + side) in acc:
        _postcard(rg, palm, R)
    if ('cone' + side) in acc:
        _cone(rg, palm, R)
    if ('rod' + side) in acc:
        d = R @ np.array([0, 1.0, 0.6])
        d /= np.linalg.norm(d)
        rg.out.append(Cap(palm, palm + d * 0.7, 0.012, (140, 100, 60), 0.3))
        tip = palm + d * 0.7
        rg.out.append(Cap(tip, tip + np.array([0, -0.55, 0.05]), 0.003, (230, 230, 230), 0.1))
    if ('fish' + side) in acc:
        c = palm + np.array([0, -0.05, 0.03])
        rg.out.append(Ell(c, np.diag([0.035, 0.09, 0.025]), (150, 190, 220), 0.7))
        rg.out.append(Cap(c - np.array([0, 0.08, 0]), c - np.array([0, 0.13, 0]), 0.01, (150, 190, 220), 0.5, r2=0.03))
    if ('mug' + side) in acc:
        c = palm + np.array([0, 0.06, 0])
        rg.out.append(Ell(c, np.diag([0.075, 0.08, 0.075]), (240, 90, 70), 0.5, ((0, 1, 0), -0.9)))
        rg.out.append(Ell(c + np.array([0, 0.07, 0]), np.diag([0.065, 0.008, 0.065]), (110, 60, 40), 0.5))
        rg.out.append(Ell(c + np.array([0, 0.075, 0]), np.diag([0.035, 0.012, 0.035]), (255, 250, 245), 0.3))


# ============================================================================ Dune the camel
CAM = (214, 168, 108)
CAM_L = (238, 210, 164)
CAM_D = (170, 124, 74)
CAM_H = (120, 82, 50)


def dune(P):
    q = dict(BASE)
    q.update(P)
    rg = Rig((q['x'], q['y'], q['z']), q['yaw'], q['lean'], q['squash'], q['roll'], pivot_y=0.75)
    ph, wa, sit = q['walk'], q['walk_amp'], q['sit']
    acc = q['acc']
    frost = 'frosty' in acc
    col = (196, 214, 232) if 'icecrust' in acc else (206, 186, 160) if frost else CAM
    bob = 0.015 * math.sin(2 * ph) * wa
    # long legs with knobby knees + wide two-toe feet
    for s_ in (-1, 1):
        hip = (s_ * 0.13, 0.58 - 0.2 * sit, 0.0)
        foot = _leg(rg, s_, ph, wa, sit, hip, (s_ * 0.15, 0.06, 0.04), col, r=0.07, knee_fwd=0.08, lift_h=0.13, stride=0.22)
        kx = (hip[0] + foot[0]) / 2
        ky = (hip[1] + foot[1]) / 2 + 0.02
        kz = (hip[2] + foot[2]) / 2 + 0.08 * (0.6 + 0.5)
        rg.ell((kx, ky, kz), (0.085, 0.08, 0.085), col, 0.25)
        for k in (-1, 1):
            rg.ell((foot[0] + k * 0.045, foot[1] - 0.025, foot[2] + 0.07), (0.055, 0.04, 0.09), CAM_D, 0.25)
    # body + hump (the hump wobbles on every step)
    by = 0.82 + bob - 0.2 * sit
    rg.ell((0, by, 0), (0.27, 0.3, 0.25), col, 0.25)
    rg.ell((0, by - 0.05, 0.11), (0.19, 0.22, 0.16), CAM_L, 0.25)
    hj = 0.025 * math.sin(2 * ph + 0.8) * wa + 0.02 * q['belly'] - 0.02
    rg.ell((0, by + 0.33 + hj, -0.13), (0.23, 0.26 + hj, 0.21), col, 0.3)
    rg.ell((0, by + 0.45 + hj, -0.12), (0.13, 0.12, 0.12), (226, 184, 126), 0.25)
    tl = q['tail']
    rg.cap((0, by - 0.05, -0.24), (0.04 * math.sin(tl), by - 0.28, -0.32), 0.022, col, 0.2)
    rg.ell((0.05 * math.sin(tl), by - 0.33, -0.33), (0.035, 0.06, 0.035), CAM_H, 0.2)
    if 'snowcov' in acc:
        rg.ell((0, by + 0.55 + hj, -0.13), (0.18, 0.08, 0.16), SNOW, 0.4)
    if 'icecrust' in acc:
        for (dx, dy, dz, r) in ((0, by + 0.5, -0.12, 0.17), (0.2, by + 0.15, 0.05, 0.1), (-0.2, by + 0.15, 0.05, 0.1), (0, by - 0.1, 0.2, 0.14)):
            rg.ell((dx, dy, dz), (r, r * 0.8, r), (206, 236, 255), 0.95)
    # arms + 3-finger hands
    gr = q.get('grip', 0.35)
    for s_, ra, fw in _swing_arms(q, 0.3):
        sh = np.array([s_ * 0.22, by + 0.13, 0.05])
        dv = _arm_dir(ra, fw, s_)
        el = sh + dv * 0.2
        wr = sh + dv * 0.39
        rg.cap(sh, el, 0.06, col)
        rg.cap(el, wr, 0.055, col)
        side = 'L' if s_ < 0 else 'R'
        holding = any((it + side) in acc for it in ('postcard', 'cone'))
        palm = hand(rg, wr, dv, s_, CAM_D, 0.9, 0.85 if holding else gr, hand_mode(acc, side), nf=3)
        fr = _frame(dv)
        _hand_items(rg, rg.pt(palm), acc, side, rg.A @ np.column_stack([fr[1], fr[0], fr[2]]))
    # long curved neck
    n0 = np.array([0, by + 0.12, 0.15])
    n1 = np.array([0, by + 0.42, 0.24])
    n2 = np.array([0, by + 0.62, 0.2])
    rg.cap(n0, n1, 0.12, col, 0.25, r2=0.1)
    rg.cap(n1, n2, 0.1, col, 0.25, r2=0.09)
    rg.ell((0, by + 0.3, 0.27), (0.07, 0.17, 0.05), CAM_L, 0.2)
    if 'scarf' in acc:
        for k, yy in enumerate((by + 0.2, by + 0.27)):
            rg.ell((0, yy, 0.19 + 0.02 * k), (0.135, 0.045, 0.125), SCARF if k == 0 else SCARF_S, 0.3)
        rg.cap((0.06, by + 0.2, 0.3), (0.1, by + 0.02, 0.33), 0.035, SCARF, 0.3)
    # head
    Hh = rot_y(q['head_turn']) @ rot_z(q['head_roll']) @ rot_x(q['head_nod'])
    pv = (0, by + 0.68, 0.2)
    rg.ell((0, 0.1, 0), (0.17, 0.16, 0.18), col, 0.25, H=Hh, pivot=pv)
    MZ = ((0, -0.0, 0.17), (0.13, 0.11, 0.17))
    rg.ell(MZ[0], MZ[1], CAM_L, 0.25, H=Hh, pivot=pv)
    for s_ in (-1, 1):                                         # small ears + nostrils
        rg.ell((s_ * 0.155, 0.22, -0.04), (0.035, 0.065, 0.028), col, 0.25, R=rot_z(-s_ * (0.7 - 0.3 * q['flap'])), H=Hh, pivot=pv)
        rg.ell((s_ * 0.045, 0.06, 0.325), (0.02, 0.012, 0.012), (90, 60, 44), 0.1, H=Hh, pivot=pv)
    for k in range(4):                                         # hair tuft
        rg.ell((-0.05 + 0.035 * k, 0.26 + 0.015 * (k % 2), 0.02 - 0.02 * k), (0.035, 0.05, 0.035), CAM_H, 0.2, H=Hh, pivot=pv)
    eyes = [(-0.085, 0.15, 0.13), (0.085, 0.15, 0.13)]
    qe = dict(q)
    qe['squint'] = max(q['squint'], 0.25 if q['eyes_big'] < 1.1 else 0.0)        # sleepy heavy lids
    qe['brow_h'] = min(q['brow_h'], 0.15)                                           # brows stay on the head
    qe['eyes_big'] = min(q['eyes_big'], 1.18)
    face_parts(rg, Hh, pv, col, eyes, 0.062, qe, brow_col=CAM_H, iris=(120, 76, 40))
    for s_ in (-1, 1):                                         # eyelashes
        for k in (-1, 0, 1):
            a = np.array([s_ * (0.085 + 0.03 * k), 0.21 + 0.004 * (q['eyes_big'] - 1), 0.17])
            rg.cap(a, a + np.array([s_ * 0.015 + 0.01 * k, 0.03, 0.01]), 0.004, DARK, 0.1, H=Hh, pivot=pv)
    rg.cap((0, 0.05, 0.335), (0, 0.0, 0.33), 0.006, (150, 104, 70), 0.1, H=Hh, pivot=pv)          # split upper lip
    mouth2(rg, Hh, pv, (0, -0.035, 0.3), q['mouth_w'] * 0.55, q['mouth'], q['smile'], depth=0.05, surf=MZ, teeth=True,
           lip=(196, 140, 96), skin=CAM_L, hmax=0.1, lw=0.012)
    if 'icicle' in acc:
        taper(rg, (0.02, 0.03, 0.34), (0.025, -0.13, 0.35), 0.022, 0.003, (200, 236, 255), H=Hh, pivot=pv)
    if 'shades' in acc:
        for s_ in (-1, 1):
            rg.ell((s_ * 0.075, 0.27, 0.11), (0.055, 0.04, 0.015), (30, 30, 40), 0.9, H=Hh, pivot=pv)
        rg.cap((-0.03, 0.27, 0.12), (0.03, 0.27, 0.12), 0.008, (30, 30, 40), 0.5, H=Hh, pivot=pv)
    if 'pebhat' in acc:
        rg.ell((0.03, 0.28, 0.0), (0.09, 0.06, 0.09), HAT, 0.2, H=Hh, pivot=pv)
        rg.ell((0.03, 0.36, 0.0), (0.04, 0.04, 0.04), WHITE, 0.2, H=Hh, pivot=pv)
    if 'snowcov' in acc:
        rg.ell((0, 0.27, 0.0), (0.15, 0.07, 0.15), SNOW, 0.4, H=Hh, pivot=pv)
        rg.ell((0.06, 0.32, 0.04), (0.07, 0.05, 0.07), SNOW, 0.4, H=Hh, pivot=pv)
    if 'icecrust' in acc:
        for (dx, dy, dz, r) in ((0.0, 0.29, -0.02, 0.15),):
            rg.ell((dx, dy, dz), (r, r * 0.8, r), (206, 236, 255), 0.95, H=Hh, pivot=pv)
    if 'sweat' in acc:
        rg.ell((0.16, 0.2, 0.08), (0.02, 0.03, 0.02), (170, 220, 255), 0.9, H=Hh, pivot=pv)
    return rg.out


# ============================================================================ Pebble the penguin
PEN = (38, 44, 66)
PEN_W = (250, 250, 252)
BEAK = (250, 150, 40)


def pebble(P):
    q = dict(BASE)
    q.update(P)
    rg = Rig((q['x'], q['y'], q['z']), q['yaw'], q['lean'], q['squash'], q['roll'], pivot_y=0.3)
    ph, wa, sit = q['walk'], q['walk_amp'], q['sit']
    acc = q['acc']
    sway = 0.12 * math.sin(ph) * wa                      # penguin waddle: the body rocks side to side
    Hb = rot_z(sway)
    pb = (0, 0.05, 0)
    for s_ in (-1, 1):                                  # orange feet
        lift = max(0, math.sin(ph + (0 if s_ < 0 else math.pi))) * 0.06 * wa
        rg.ell((s_ * 0.08, 0.025 + lift + 0.05 * sit, 0.07 + 0.05 * sit), (0.06, 0.025, 0.09), BEAK, 0.3)
    rg.ell((0, 0.3 - 0.06 * sit, 0), (0.2, 0.27, 0.19), PEN, 0.35, H=Hb, pivot=pb)
    rg.ell((0, 0.27 - 0.06 * sit, 0.075), (0.16, 0.22, 0.14), PEN_W, 0.3, H=Hb, pivot=pb)
    rg.cap((0, 0.12, -0.15), (0, 0.06, -0.24), 0.04, PEN, 0.3, H=Hb, pivot=pb, r2=0.012)              # tail
    for s_, ra, fw in _swing_arms(q, 0.25):              # flippers (flap = waving)
        sh = np.array([s_ * 0.18, 0.42, 0.0])
        fl = q['flap']
        ra2 = ra + fl * (0.7 + 0.35 * math.sin(q.get('t', 0) * 0))
        dv = _arm_dir(ra2, fw, s_)
        d, a, n = _frame(dv)
        R = np.column_stack([a, d, n])
        rg.ell(sh + dv * 0.12, (0.025, 0.14, 0.065), PEN, 0.35, R=R, H=Hb, pivot=pb)
        side = 'L' if s_ < 0 else 'R'
        tip = rg.pt(sh + dv * 0.24, Hb, pb)
        _hand_items(rg, tip, acc, side, rg.A @ np.column_stack([a, d, n]))
    if 'scarf' in acc:
        rg.ell((0, 0.5, 0.0), (0.17, 0.045, 0.16), SCARF, 0.3, H=Hb, pivot=pb)
        rg.cap((0.08, 0.48, 0.13), (0.11, 0.33, 0.17), 0.03, SCARF, 0.3, H=Hb, pivot=pb)
    # head
    Hh = Hb @ rot_y(q['head_turn']) @ rot_z(q['head_roll']) @ rot_x(q['head_nod'])
    pv = (0, 0.5 - 0.06 * sit, 0.0)
    rg.ell((0, 0.13, 0), (0.17, 0.16, 0.165), PEN, 0.35, H=Hh, pivot=pv)
    for s_ in (-1, 1):                                 # white face mask around the eyes + cheeks
        rg.ell((s_ * 0.06, 0.14, 0.095), (0.075, 0.085, 0.07), PEN_W, 0.3, H=Hh, pivot=pv)
        rg.ell((s_ * 0.1, 0.06, 0.1), (0.04, 0.025, 0.03), (250, 190, 200), 0.1, H=Hh, pivot=pv)
    rg.ell((0, 0.07, 0.1), (0.09, 0.06, 0.07), PEN_W, 0.3, H=Hh, pivot=pv)
    eyes = [(-0.06, 0.16, 0.135), (0.06, 0.16, 0.135)]
    face_parts(rg, Hh, pv, PEN_W, eyes, 0.05, q, brow_col=PEN, iris=(60, 110, 200))
    # beak: upper half fixed, lower half opens; dark inside + pink tongue
    m = q['mouth']
    rg.cap((0, 0.085, 0.15), (0, 0.065, 0.3), 0.038, BEAK, 0.4, H=Hh, pivot=pv, r2=0.008)
    if m > 0.08:
        rg.ell((0, 0.055 - 0.02 * m, 0.19), (0.03, 0.02 + 0.025 * m, 0.05), (100, 30, 44), 0.2, H=Hh, pivot=pv)
        rg.ell((0, 0.045 - 0.025 * m, 0.2), (0.02, 0.01, 0.035), (240, 110, 130), 0.3, H=Hh, pivot=pv)
    jaw = 0.06 + 0.075 * m
    rg.cap((0, 0.055, 0.15), (0, 0.06 - jaw, 0.27), 0.03, (236, 132, 30), 0.4, H=Hh, pivot=pv, r2=0.007)
    if 'nohat' not in acc:                              # blue knitted bobble hat
        rg.ell((0, 0.25, -0.01), (0.155, 0.1, 0.155), HAT, 0.15, H=Hh, pivot=pv)
        rg.ell((0, 0.205, -0.005), (0.165, 0.035, 0.165), (240, 240, 250), 0.15, H=Hh, pivot=pv)
        rg.ell((0, 0.36, -0.02), (0.045, 0.045, 0.045), (250, 250, 255), 0.15, H=Hh, pivot=pv)
    if 'sweat' in acc:
        for s_ in (-1, 1):
            rg.ell((s_ * 0.15, 0.22, 0.06), (0.02, 0.03, 0.02), (170, 220, 255), 0.9, H=Hh, pivot=pv)
    return rg.out


# ============================================================================ Bruno the polar bear
BEAR = (244, 242, 232)
BEAR_S = (226, 222, 210)
CAPR = (220, 50, 60)


def bruno(P):
    q = dict(BASE)
    q.update(P)
    rg = Rig((q['x'], q['y'], q['z']), q['yaw'], q['lean'], q['squash'], q['roll'], pivot_y=0.7)
    ph, wa, sit = q['walk'], q['walk_amp'], q['sit']
    acc = q['acc']
    for s_ in (-1, 1):
        foot = _leg(rg, s_, ph, wa, sit, (s_ * 0.2, 0.42, 0.0), (s_ * 0.22, 0.07, 0.04), BEAR, r=0.11, knee_fwd=0.05, lift_h=0.08,
                    stride=0.15)
        rg.ell((foot[0], foot[1] - 0.01, foot[2] + 0.06), (0.11, 0.06, 0.15), BEAR, 0.25)
        rg.ell((foot[0], foot[1] - 0.05, foot[2] + 0.07), (0.08, 0.02, 0.1), (60, 56, 60), 0.2)
    by = 0.78 - 0.2 * sit
    rg.ell((0, by, 0), (0.38, 0.42, 0.33), BEAR, 0.25)
    rg.ell((0, by - 0.05, 0.16), (0.27, 0.3, 0.2), (250, 250, 246), 0.2)
    rg.ell((0, by - 0.08, 0.24), (0.22, 0.26, 0.11), (250, 222, 226), 0.2)          # apron
    rg.ell((0, by + 0.1, 0.33), (0.12, 0.025, 0.03), CAPR, 0.2)                        # apron band
    box = 'box' in acc
    gr = q.get('grip', 0.35)
    arms = _swing_arms(q, 0.25)
    if box:
        arms = [(-1, 0.55, 1.1), (1, 0.55, 1.1)]
    for s_, ra, fw in arms:
        sh = np.array([s_ * 0.33, by + 0.22, 0.04])
        dv = _arm_dir(ra, fw, s_)
        el = sh + dv * 0.22
        wr = sh + dv * 0.42
        rg.cap(sh, el, 0.1, BEAR)
        rg.cap(el, wr, 0.09, BEAR)
        side = 'L' if s_ < 0 else 'R'
        palm = hand(rg, wr, dv, s_, BEAR, 1.3, 0.85 if ('mug' + side) in acc else gr, hand_mode(acc, side), claw=(60, 56, 60))
        fr = _frame(dv)
        _hand_items(rg, rg.pt(palm), acc, side, rg.A @ np.column_stack([fr[1], fr[0], fr[2]]))
    if box:
        rg.ell((0, by + 0.0, 0.55), (0.28, 0.2, 0.2), (130, 200, 240), 0.4)
        rg.ell((0, by + 0.05, 0.75), (0.08, 0.08, 0.01), (250, 180, 200), 0.2)
    Hh = rot_y(q['head_turn']) @ rot_z(q['head_roll']) @ rot_x(q['head_nod'])
    pv = (0, by + 0.48, 0.06)
    rg.ell((0, 0.17, 0), (0.27, 0.25, 0.25), BEAR, 0.25, H=Hh, pivot=pv)
    MZ = ((0, 0.08, 0.17), (0.15, 0.12, 0.14))
    rg.ell(MZ[0], MZ[1], (250, 250, 246), 0.25, H=Hh, pivot=pv)
    rg.ell((0, 0.15, 0.3), (0.055, 0.04, 0.035), (34, 32, 36), 0.7, H=Hh, pivot=pv)
    for s_ in (-1, 1):
        rg.ell((s_ * 0.2, 0.36, -0.02), (0.075, 0.075, 0.04), BEAR, 0.25, H=Hh, pivot=pv)
        rg.ell((s_ * 0.2, 0.36, 0.0), (0.045, 0.045, 0.02), BEAR_S, 0.2, H=Hh, pivot=pv)
    eyes = [(-0.1, 0.25, 0.2), (0.1, 0.25, 0.2)]
    face_parts(rg, Hh, pv, BEAR, eyes, 0.065, q, brow_col=(150, 146, 140), iris=(110, 80, 50))
    mouth2(rg, Hh, pv, (0, 0.03, 0.27), q['mouth_w'] * 0.68, q['mouth'], q['smile'], depth=0.05, surf=MZ, teeth=True,
           lip=(110, 96, 100), skin=(250, 250, 246), hmax=0.1)
    # striped ice-cream-man cap with a brim
    rg.ell((0, 0.37, -0.01), (0.225, 0.13, 0.225), CAPR, 0.3, H=Hh, pivot=pv)
    for k in range(2):
        rg.ell((0, 0.395 + 0.05 * k, -0.01), (0.215 - 0.04 * k, 0.018, 0.215 - 0.04 * k), WHITE, 0.3, H=Hh, pivot=pv)
    rg.ell((0, 0.5, -0.01), (0.035, 0.03, 0.035), WHITE, 0.3, H=Hh, pivot=pv)
    rg.ell((0, 0.37, 0.2), (0.14, 0.015, 0.1), CAPR, 0.3, H=Hh, pivot=pv)
    return rg.out
