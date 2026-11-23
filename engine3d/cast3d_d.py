"""3D cast, 3D-005 "Half a Mane" (2nd-generation style: hands with fingers, irises, lips, round-cone shapes).

  rocco  - Rocco the lion (golden body, HUGE red-brown mane, cream muzzle, amber eyes, tail with a dark tuft).
           Pose channel 'mane' 1..0 = how much of the RIGHT half of the mane is left (the clipper sweeps top -> bottom).
           acc: 'cape' (barber cape), 'sunmane' (sunflower petals on the bald half), 'woolmane' (white wool on the bald half),
           'hay' (straw everywhere), 'nest' (bird nest on the bald half), 'wet' (dark wet mane + drips), 'crown' (small gold
           crown), 'clipperR' (holds the clipper), 'stubble' (tiny regrowth dots), 'sweat'
  billy  - Billy the goat barber (cream white, curled tan horns, floppy ears, white chin beard, blue vest + red bow tie).
           acc: 'clipperR', 'scissorsR', 'combL', 'grassmane' (green grass tufts on the right side of his head = half a mane),
           'halfbeard' (the right half of the beard is gone), 'sweat'
  kami   - Kami the chameleon photographer (green, curly tail, helmet-shaped head, turret eyes, wide mouth, camera).
           Pose channel 'hue' = colour index (0 green, 1 pink laugh, 2 orange, 3 blue scared, 4 yellow, 5 poster tan
           (camouflage on the poster wall), 6 rock grey (camouflage on rocks)); fractions blend. acc: 'camera' (camera held
           in both hands in front of the chest), 'halfhue' (left half green, right half lion-orange), 'cam_strap'
  woolly - Woolly the sheep (giant white wool cloud, black face + legs, droopy ears). acc: 'halfshorn' (right side shorn
           pink), 'woolball' (a ball of wool in her hands)
  tiko   - Tiko the chick (tiny yellow ball, orange beak + feet, little wings, head tuft). acc: 'shell' (sits in the
           bottom half of its eggshell)
"""
import math
import numpy as np
from .render import Ell, Cap, rot_x, rot_y, rot_z
from .cast3d import Rig, BASE, DARK, WHITE, face_parts, _arm_dir, _face_to
from .cast3d_b import hand, hand_mode, taper, mouth2, _swing_arms, _leg, _frame

GOLD = (250, 200, 50)


def _tool_items(rg, palm, acc, side, R):
    """hand-held barber tools + small things (world coordinates)"""
    if ('clipper' + side) in acc:
        up = R @ np.array([0, 1.0, 0])
        c = palm + up * 0.06
        rg.out.append(Ell(c, R @ np.diag([0.045, 0.1, 0.035]), (90, 140, 210), 0.6))
        rg.out.append(Ell(c + up * 0.1, R @ np.diag([0.05, 0.02, 0.03]), (210, 214, 222), 0.9))
        for k in range(4):
            o = R @ np.array([-0.036 + 0.024 * k, 0, 0])
            rg.out.append(Cap(c + up * 0.11 + o, c + up * 0.14 + o, 0.006, (190, 194, 204), 0.9))
        rg.out.append(Ell(c - up * 0.02 + R @ np.array([0, 0, 0.035]), R @ np.diag([0.012, 0.012, 0.006]), (250, 70, 60), 0.2, None, True))
    if ('scissors' + side) in acc:
        up = R @ np.array([0, 1.0, 0])
        sd = R @ np.array([1.0, 0, 0])
        for s_ in (-1, 1):
            rg.out.append(Cap(palm + sd * s_ * 0.02, palm + up * 0.16 - sd * s_ * 0.012, 0.009, (200, 204, 214), 0.9, r2=0.003))
            rg.out.append(Ell(palm - up * 0.02 + sd * s_ * 0.03, np.diag([0.025, 0.025, 0.012]), (230, 60, 70), 0.3))
    if ('comb' + side) in acc:
        up = R @ np.array([0, 1.0, 0])
        rg.out.append(Ell(palm + up * 0.07, R @ np.diag([0.018, 0.09, 0.008]), (40, 40, 50), 0.5))
    if ('woolball' + side) in acc:
        rg.out.append(Ell(palm + np.array([0, 0.06, 0.02]), np.eye(3) * 0.09, (252, 252, 248), 0.1))


# ============================================================================ Rocco the lion
# Owner's reference sheet (2026-11-23): chubby golden lion, big cream belly, short legs + big round feet, round head with a cream
# muzzle and a big brown nose, small round ears poking out on top, a SHAGGY MANE that is a RING AROUND THE FACE AND NECK (a ruff
# under the chin onto the chest) - not piled on the head (only a small forelock), brown belt with a buckle + pouch, tail tuft.
LION = (232, 176, 96)
LION_L = (248, 224, 172)
LION_D = (200, 142, 70)
MANE = (184, 104, 46)
MANE2 = (164, 88, 36)
MANE_W = (120, 66, 36)        # wet mane
SKIN = (244, 176, 156)        # shaved skin (pink, easy to see)
NOSE = (112, 56, 46)
BELT = (112, 70, 40)


def _mane_spots():
    """shaggy cone tufts in a ring around the face + neck: (angle from the top, base point, direction, length, radius, layer).
    angle 0 = top of the head, pi = under the chin. +x side = the right half (the shaved side)."""
    out = []
    for layer, (R0, z0, L, r, n) in enumerate(((0.25, -0.02, 0.13, 0.1, 22), (0.3, -0.12, 0.16, 0.12, 18))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * layer) / n
            if abs(a - 0.0) < 0.55 or abs(a - 2 * math.pi) < 0.55:       # the top of the head stays free (only a forelock)
                continue
            sx, cy = math.sin(a), math.cos(a)
            y = 0.1 + cy * R0 * (1.0 if cy > 0 else 1.25)                    # longer ruff under the chin / on the neck
            base = np.array([sx * R0, y, z0])
            d = np.array([sx, cy * (1.0 if cy > 0 else 1.15), -0.15 - 0.25 * layer])
            d = d / np.linalg.norm(d)
            ln = L * (1.25 if cy < -0.3 else 1.0) * (1.0 + 0.12 * math.sin(i * 2.7))
            out.append((a, base, d, ln, r, layer))
    return out


MANE_SPOTS = _mane_spots()


def rocco(P):
    q = dict(BASE)
    q.update(P)
    rg = Rig((q['x'], q['y'], q['z']), q['yaw'], q['lean'], q['squash'], q['roll'], pivot_y=0.7)
    ph, wa, sit = q['walk'], q['walk_amp'], q['sit']
    acc = q['acc']
    mane = q.get('mane', 1.0)
    wet = 'wet' in acc
    hay = 'hay' in acc
    bob = 0.02 * math.sin(2 * ph) * wa
    for s_ in (-1, 1):                                  # short stubby legs + big round feet with toes
        foot = _leg(rg, s_, ph, wa, sit, (s_ * 0.15, 0.4 - 0.15 * sit, 0.0), (s_ * 0.17, 0.08, 0.05), LION, r=0.1,
                    knee_fwd=0.04, lift_h=0.1, stride=0.17)
        rg.ell((foot[0], foot[1] - 0.01, foot[2] + 0.06), (0.12, 0.075, 0.15), LION, 0.25)
        for k in (-1, 0, 1):
            rg.ell((foot[0] + k * 0.05, foot[1] - 0.01, foot[2] + 0.19), (0.032, 0.035, 0.028), LION_L, 0.2)
    by = 0.72 + bob - 0.17 * sit
    rg.ell((0, by, 0), (0.33, 0.36, 0.3), LION, 0.25)                  # chubby pear body
    rg.ell((0, by - 0.06, 0.14), (0.25, 0.27, 0.18), LION_L, 0.25)     # big cream belly
    if 'cape' not in acc:                                                # brown belt with a gold buckle
        rg.ell((0, by - 0.17, 0.02), (0.325, 0.05, 0.33), BELT, 0.3)
        rg.ell((0, by - 0.17, 0.34), (0.065, 0.05, 0.025), (214, 176, 80), 0.7)
    tl = q['tail']                                       # thin tail with a dark tuft
    t0 = np.array([0, by - 0.2, -0.27])
    t1 = np.array([0.1 * math.sin(tl), by - 0.38, -0.5])
    t2 = np.array([0.2 * math.sin(tl), by - 0.28 + 0.05 * math.cos(tl * 2), -0.68])
    rg.cap(t0, t1, 0.03, LION, 0.2, r2=0.026)
    rg.cap(t1, t2, 0.026, LION, 0.2, r2=0.022)
    rg.ell(t2 + np.array([0, 0.03, -0.02]), (0.06, 0.08, 0.06), MANE_W if wet else MANE2, 0.2)
    if 'cape' in acc:                                    # barber cape: white with blue stripes + neck band
        rg.ell((0, by + 0.0, 0.03), (0.38, 0.38, 0.33), (250, 250, 252), 0.3)
        for k in (-1, 0, 1):
            rg.cap((k * 0.16, by + 0.3, 0.3 - 0.08 * abs(k)), (k * 0.2, by - 0.32, 0.33 - 0.12 * abs(k)), 0.025, (90, 150, 230), 0.3)
    gr = q.get('grip', 0.35)
    for s_, ra, fw in _swing_arms(q, 0.3):
        sh = np.array([s_ * 0.29, by + 0.16, 0.03])
        dv = _arm_dir(ra, fw, s_)
        el = sh + dv * 0.19
        wr = sh + dv * 0.37
        rg.cap(sh, el, 0.085, LION)
        rg.cap(el, wr, 0.078, LION)
        side = 'L' if s_ < 0 else 'R'
        holding = ('clipper' + side) in acc
        palm = hand(rg, wr, dv, s_, LION, 1.15, 0.85 if holding else gr, hand_mode(acc, side))
        fr = _frame(dv)
        _tool_items(rg, rg.pt(palm), acc, side, rg.A @ np.column_stack([fr[1], fr[0], fr[2]]))
    # ---- head (big + round)
    Hh = rot_y(q['head_turn']) @ rot_z(q['head_roll']) @ rot_x(q['head_nod'])
    pv = (0, by + 0.46, 0.05)
    # the mane ring: the right half (+x) disappears top -> bottom as 'mane' goes 1 -> 0
    for (a, base, d, ln, r, layer) in MANE_SPOTS:
        right = base[0] > 0.03
        frac = (a if a <= math.pi else 2 * math.pi - a) / math.pi        # 0 top .. 1 chin
        gone = right and frac < (1.0 - mane) * 1.02 + 0.0
        if right and mane < 0.02:
            gone = True
        col = MANE_W if wet else (MANE if (layer + int(a * 4)) % 2 == 0 else MANE2)
        if hay:
            col = tuple(int(c * 0.7 + h * 0.3) for c, h in zip(col, (230, 200, 110)))
        if not gone:
            dd = d if not wet else (d + np.array([0, -0.6, 0])) / np.linalg.norm(d + np.array([0, -0.6, 0]))
            taper(rg, base, base + dd * ln * (0.85 if wet else 1.0), r, r * 0.42, col, H=Hh, pivot=pv)
            continue
        if layer == 0 and 'sunmane' in acc:            # yellow sunflower petals stick out of the bald half
            taper(rg, base + np.array([0, 0, 0.05]), base + np.array([0, 0, 0.05]) + d * 0.2, 0.05, 0.015, (255, 206, 40), H=Hh, pivot=pv)
        elif 'woolmane' in acc:                          # a white wool cloud
            rg.ell(base + d * 0.08, (0.1, 0.095, 0.09), (252, 252, 248), 0.1, H=Hh, pivot=pv)
        elif layer == 0 and 'stubble' in acc:
            rg.ell(base * 0.95 + np.array([0, 0, 0.06]), (0.025, 0.025, 0.015), MANE2, 0.1, H=Hh, pivot=pv)
    mc = MANE_W if wet else MANE2                         # full fluffy mane mass behind the head + ruff on the neck (2 halves)
    for sd, keep in ((-1, True), (1, mane > 0.5)):
        if not keep:
            continue
        cl = ((float(sd), 0.0, 0.0), 0.0)
        rg.ell((0, 0.08, -0.13), (0.37, 0.37, 0.13), mc, 0.15, H=Hh, pivot=pv, clip=cl)
        rg.ell((0, -0.16, -0.02), (0.27, 0.15, 0.19), mc, 0.15, H=Hh, pivot=pv, clip=cl)
    for k in (-1, 0, 1):                                  # a small forelock between the ears (stays - the clipper missed it)
        taper(rg, (k * 0.05 - 0.02, 0.3, 0.08), (k * 0.08 - 0.03, 0.42, 0.12 + 0.02 * abs(k)), 0.05, 0.01, MANE, H=Hh, pivot=pv)
    rg.ell((0, 0.12, 0), (0.24, 0.23, 0.225), LION, 0.25, H=Hh, pivot=pv)
    if mane < 0.98:                                       # shaved skin on the right side of the head + neck
        k = min(1.0, (1.0 - mane) * 1.6)
        rg.ell((0.14, 0.08, -0.05), (0.13 * k + 0.01, 0.22 * k + 0.01, 0.17), SKIN, 0.4, H=Hh, pivot=pv)
    pf = q['puff']
    for s_ in (-1, 1):                                    # round cheeks
        rg.ell((s_ * 0.1, 0.03, 0.15), (0.1 + 0.02 * pf, 0.085 + 0.01 * pf, 0.09), LION_L, 0.25, H=Hh, pivot=pv)
    MZ = ((0, 0.03, 0.17), (0.14, 0.1, 0.11))
    rg.ell(MZ[0], MZ[1], LION_L, 0.25, H=Hh, pivot=pv)
    rg.ell((0, 0.11, 0.275), (0.075, 0.05, 0.045), NOSE, 0.6, H=Hh, pivot=pv)                 # big round nose
    rg.cap((0, 0.07, 0.29), (0, 0.04, 0.285), 0.008, NOSE, 0.1, H=Hh, pivot=pv)
    for s_ in (-1, 1):
        for k in (-1, 1):                                  # whisker dots
            rg.ell((s_ * (0.07 + 0.03 * k), 0.05 + 0.012 * k, 0.272), (0.008,) * 3, LION_D, 0.1, H=Hh, pivot=pv)
        rg.ell((s_ * 0.16, 0.3, -0.03), (0.065, 0.065, 0.035), LION, 0.25, H=Hh, pivot=pv)          # small round ears on top
        rg.ell((s_ * 0.16, 0.3, -0.005), (0.038, 0.038, 0.018), LION_D, 0.2, H=Hh, pivot=pv)
    eyes = [(-0.09, 0.19, 0.18), (0.09, 0.19, 0.18)]
    qe = dict(q)
    qe['brow_h'] = min(q['brow_h'], 0.03)
    qe['eyes_big'] = min(q['eyes_big'], 1.3)
    face_parts(rg, Hh, pv, LION, eyes, 0.064, qe, brow_col=MANE2, iris=(150, 90, 40), brow_w=1.3)
    mouth2(rg, Hh, pv, (0, -0.01, 0.25), q['mouth_w'] * 0.75, q['mouth'], q['smile'], depth=0.05, surf=MZ, teeth=True,
           lip=(170, 104, 80), skin=LION_L, hmax=0.11)
    if q['mouth'] <= 0.12:                                # the little fang of the reference smile
        taper(rg, (0.045, 0.0, 0.265), (0.047, -0.035, 0.262), 0.012, 0.004, WHITE, H=Hh, pivot=pv)
    if 'nest' in acc:                                     # a round twig nest sitting on the bald side
        c = np.array([0.12, 0.34, -0.04])
        for i in range(14):
            a = 2 * math.pi * i / 14
            p = c + np.array([math.cos(a) * 0.2, 0.03 * math.sin(a * 3), math.sin(a) * 0.2])
            rg.cap(p, c + np.array([math.cos(a + 0.8) * 0.2, 0.05, math.sin(a + 0.8) * 0.2]), 0.042, (150, 104, 60), 0.15, H=Hh, pivot=pv)
        rg.ell(c + np.array([0, -0.01, 0]), (0.17, 0.055, 0.17), (120, 84, 50), 0.15, H=Hh, pivot=pv)
    if hay:                                               # straw sticking out everywhere
        for i in range(9):
            a = i * 2.1
            p = np.array([math.sin(a) * 0.22, 0.25 + 0.12 * math.cos(a * 1.7), 0.05 + 0.08 * math.sin(a * 0.7)])
            rg.cap(p, p + np.array([math.sin(a) * 0.16, 0.08, 0.04]), 0.012, (236, 206, 110), 0.2, H=Hh, pivot=pv)
    if wet:
        for s_ in (-1, 1):
            rg.ell((s_ * 0.3, -0.12, 0.05), (0.02, 0.035, 0.02), (170, 220, 255), 0.9, H=Hh, pivot=pv)
    if 'crown' in acc:
        c = np.array([-0.05, 0.36, -0.02])
        rg.ell(c, (0.13, 0.04, 0.12), GOLD, 0.8, H=Hh, pivot=pv)
        for k in range(5):
            a = -1.2 + 0.6 * k
            p = c + np.array([math.sin(a) * 0.12, 0.02, math.cos(a) * 0.11])
            rg.cap(p, p + np.array([0, 0.09, 0]), 0.025, GOLD, 0.8, H=Hh, pivot=pv, r2=0.008)
    if 'sweat' in acc:
        rg.ell((-0.22, 0.25, 0.1), (0.022, 0.035, 0.02), (170, 220, 255), 0.9, H=Hh, pivot=pv)
    return rg.out


# ============================================================================ Billy the goat
GOAT = (240, 234, 222)
GOAT_S = (220, 212, 198)
HORN = (204, 176, 128)
HOOF = (90, 80, 76)
VEST = (60, 110, 200)
BOW = (226, 50, 60)


def billy(P):
    q = dict(BASE)
    q.update(P)
    rg = Rig((q['x'], q['y'], q['z']), q['yaw'], q['lean'], q['squash'], q['roll'], pivot_y=0.65)
    ph, wa, sit = q['walk'], q['walk_amp'], q['sit']
    acc = q['acc']
    for s_ in (-1, 1):                                    # thin legs with dark hooves
        foot = _leg(rg, s_, ph, wa, sit, (s_ * 0.1, 0.46 - 0.16 * sit, 0.0), (s_ * 0.12, 0.08, 0.03), GOAT, r=0.055,
                    knee_fwd=0.05, lift_h=0.12, stride=0.18)
        rg.ell((foot[0], foot[1] - 0.03, foot[2] + 0.03), (0.06, 0.05, 0.07), HOOF, 0.4)
    by = 0.74 - 0.18 * sit
    rg.ell((0, by, 0), (0.22, 0.27, 0.2), GOAT, 0.25)
    rg.ell((0, by + 0.02, 0.02), (0.235, 0.24, 0.205), VEST, 0.3, clip=((0, -1, 0), -0.62))              # blue vest
    rg.ell((0, by + 0.04, 0.1), (0.08, 0.19, 0.14), GOAT, 0.25)                                           # open front
    rg.cap((0, by - 0.27, -0.14), (0, by - 0.18, -0.24), 0.04, GOAT, 0.2, r2=0.015)                      # short tail
    gr = q.get('grip', 0.35)
    for s_, ra, fw in _swing_arms(q, 0.3):
        sh = np.array([s_ * 0.2, by + 0.14, 0.02])
        dv = _arm_dir(ra, fw, s_)
        el = sh + dv * 0.18
        wr = sh + dv * 0.35
        rg.cap(sh, el, 0.05, GOAT)
        rg.cap(el, wr, 0.045, GOAT)
        side = 'L' if s_ < 0 else 'R'
        holding = any((it + side) in acc for it in ('clipper', 'scissors', 'comb'))
        palm = hand(rg, wr, dv, s_, GOAT, 0.85, 0.85 if holding else gr, hand_mode(acc, side), nf=3)
        fr = _frame(dv)
        _tool_items(rg, rg.pt(palm), acc, side, rg.A @ np.column_stack([fr[1], fr[0], fr[2]]))
    # bow tie
    for s_ in (-1, 1):
        rg.ell((s_ * 0.05, by + 0.27, 0.15), (0.05, 0.035, 0.025), BOW, 0.3, R=rot_z(s_ * 0.3))
    rg.ell((0, by + 0.27, 0.165), (0.022, 0.022, 0.02), BOW, 0.3)
    # head: long face, muzzle, beard, horns, floppy ears
    Hh = rot_y(q['head_turn']) @ rot_z(q['head_roll']) @ rot_x(q['head_nod'])
    pv = (0, by + 0.4, 0.05)
    rg.ell((0, 0.12, 0), (0.18, 0.19, 0.18), GOAT, 0.25, H=Hh, pivot=pv)
    MZ = ((0, 0.0, 0.16), (0.12, 0.12, 0.13))
    rg.ell(MZ[0], MZ[1], GOAT_S, 0.25, H=Hh, pivot=pv)
    for s_ in (-1, 1):
        rg.ell((s_ * 0.035, 0.05, 0.285), (0.016, 0.01, 0.01), (110, 90, 90), 0.1, H=Hh, pivot=pv)      # nostrils
    hb = 'halfbeard' in acc
    for k, (x, y, z, r) in enumerate(((0, -0.12, 0.17, 0.05), (-0.02, -0.2, 0.16, 0.045), (0.02, -0.27, 0.15, 0.035),
                                      (0.0, -0.33, 0.13, 0.025))):
        if hb:
            rg.ell((x - 0.02, y, z), (r * 0.6, r * 1.3, r * 0.8), WHITE, 0.15, H=Hh, pivot=pv)
            continue
        rg.ell((x, y, z), (r * 1.2, r * 1.4, r), WHITE, 0.15, H=Hh, pivot=pv)
    for s_ in (-1, 1):                                    # curled horns
        pts = [np.array([s_ * 0.08, 0.27, -0.02]), np.array([s_ * 0.12, 0.38, -0.1]), np.array([s_ * 0.17, 0.4, -0.22]),
               np.array([s_ * 0.21, 0.32, -0.28]), np.array([s_ * 0.22, 0.22, -0.24])]
        rr = [0.045, 0.04, 0.032, 0.024, 0.012]
        for i in range(4):
            rg.cap(pts[i], pts[i + 1], rr[i], HORN, 0.4, H=Hh, pivot=pv, r2=rr[i + 1])
        e = np.array([s_ * 0.2, 0.17, -0.02])                 # floppy sideways ears
        rg.ell(e, (0.11, 0.035, 0.05), GOAT, 0.25, R=rot_z(s_ * (0.35 - 0.3 * q['flap'])), H=Hh, pivot=pv)
        rg.ell(e + np.array([0, 0, 0.02]), (0.08, 0.02, 0.03), (246, 196, 190), 0.2, R=rot_z(s_ * (0.35 - 0.3 * q['flap'])), H=Hh, pivot=pv)
    if 'grassmane' in acc:                                 # green grass tufts = Billy's "half a mane"
        for i in range(9):
            a = 0.2 + 2.6 * i / 8
            c = np.array([math.sin(a) * 0.24, 0.12 + math.cos(a) * 0.24, -0.04])
            d = np.array([math.sin(a), math.cos(a), 0.2])
            rg.cap(c, c + d * 0.17, 0.04, (90, 180, 60) if i % 2 else (70, 160, 50), 0.2, H=Hh, pivot=pv, r2=0.01)
    eyes = [(-0.075, 0.18, 0.15), (0.075, 0.18, 0.15)]
    face_parts(rg, Hh, pv, GOAT, eyes, 0.058, q, brow_col=(170, 150, 130), iris=(196, 168, 50))
    mouth2(rg, Hh, pv, (0, -0.06, 0.25), q['mouth_w'] * 0.6, q['mouth'], q['smile'], depth=0.045, surf=MZ, teeth=True,
           lip=(200, 160, 150), skin=GOAT_S, hmax=0.09)
    if 'sweat' in acc:
        rg.ell((0.17, 0.25, 0.08), (0.02, 0.032, 0.02), (170, 220, 255), 0.9, H=Hh, pivot=pv)
        rg.ell((-0.15, 0.3, 0.06), (0.016, 0.026, 0.016), (170, 220, 255), 0.9, H=Hh, pivot=pv)
    return rg.out


# ============================================================================ Kami the chameleon
HUES = [(104, 196, 84), (250, 140, 180), (250, 150, 60), (90, 150, 240), (250, 220, 70), (204, 154, 104), (150, 146, 150)]


def _hue(h):
    h = max(0.0, min(len(HUES) - 1.0, h))
    i = int(h)
    j = min(len(HUES) - 1, i + 1)
    u = h - i
    return tuple(int(a + (b - a) * u) for a, b in zip(HUES[i], HUES[j]))


def _shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def kami(P):
    q = dict(BASE)
    q.update(P)
    rg = Rig((q['x'], q['y'], q['z']), q['yaw'], q['lean'], q['squash'], q['roll'], pivot_y=0.35)
    ph, wa, sit = q['walk'], q['walk_amp'], q['sit']
    acc = q['acc']
    col = _hue(q.get('hue', 0.0))
    half = 'halfhue' in acc
    colR = (250, 170, 70) if half else col                 # right side colour (the "lion half")

    def C(x, base=None):
        c = base or col
        return colR if (half and x > 0.0) else c
    dk = _shade(col, 0.8)
    for s_ in (-1, 1):
        foot = _leg(rg, s_, ph, wa, sit, (s_ * 0.08, 0.26 - 0.1 * sit, 0.0), (s_ * 0.1, 0.05, 0.03), C(s_), r=0.035,
                    knee_fwd=0.04, lift_h=0.08, stride=0.12)
        for k in (-1, 1):                                  # two-toe grip feet
            rg.ell((foot[0] + k * 0.03, foot[1] - 0.015, foot[2] + 0.04), (0.025, 0.02, 0.045), _shade(C(s_), 0.85), 0.3)
    by = 0.42 - 0.1 * sit
    rg.ell((0, by, 0), (0.15, 0.2, 0.15), col, 0.45)
    if half:
        rg.ell((0, by, 0), (0.152, 0.202, 0.152), colR, 0.45, clip=((-1, 0, 0), 0.0))
    rg.ell((0, by - 0.03, 0.08), (0.1, 0.14, 0.09), _shade(col, 1.12), 0.4)
    for k in range(4):                                     # crest bumps along the back
        rg.ell((0, by + 0.17 - 0.09 * k, -0.11 + 0.01 * k), (0.025, 0.035, 0.025), dk, 0.3)
    # curly tail (spiral)
    pts = []
    for i in range(14):
        u = i / 13
        a = u * 2.6 * math.pi
        rr = 0.13 * (1 - 0.75 * u)
        pts.append(np.array([0, by - 0.12 + (0.0 if i < 4 else -0.0) - rr * math.cos(a) + 0.05 * u, -0.16 - 0.1 * u - rr * math.sin(a)]))
    for i in range(13):
        rg.cap(pts[i], pts[i + 1], 0.04 * (1 - 0.7 * i / 13), C(0.0, col), 0.3, r2=0.04 * (1 - 0.7 * (i + 1) / 13))
    cam = 'camera' in acc
    gr = q.get('grip', 0.35)
    arms = _swing_arms(q, 0.25)
    if cam:
        arms = [(-1, 1.0, 1.15), (1, 1.0, 1.15)]
    for s_, ra, fw in arms:
        sh = np.array([s_ * 0.13, by + 0.08, 0.03])
        dv = _arm_dir(ra, fw, s_)
        el = sh + dv * 0.12
        wr = sh + dv * 0.23
        rg.cap(sh, el, 0.03, C(s_))
        rg.cap(el, wr, 0.028, C(s_))
        side = 'L' if s_ < 0 else 'R'
        hand(rg, wr, dv, s_, C(s_), 0.6, 0.8 if cam else gr, hand_mode(acc, side), nf=3)
    if cam or 'cam_strap' in acc:                          # the camera
        cc = np.array([0, by + 0.07, 0.3]) if cam else np.array([0, by - 0.02, 0.17])
        rg.ell(cc, (0.12, 0.08, 0.06), (44, 44, 52), 0.6)
        rg.ell(cc + np.array([0, 0.0, 0.07]), (0.045, 0.045, 0.04), (90, 90, 100), 0.9)
        rg.ell(cc + np.array([0, 0.0, 0.1]), (0.032, 0.032, 0.012), (120, 170, 230), 0.95)
        rg.ell(cc + np.array([0.075, 0.07, 0.0]), (0.03, 0.02, 0.025), (220, 220, 230), 0.8)
        rg.ell(cc + np.array([-0.06, 0.06, 0.04]), (0.025, 0.015, 0.01), (250, 250, 250), 0.9, emit=True)
        if not cam:
            rg.cap(np.array([-0.08, by + 0.15, 0.1]), cc + np.array([-0.1, 0.02, 0]), 0.008, (60, 60, 70), 0.2)
            rg.cap(np.array([0.08, by + 0.15, 0.1]), cc + np.array([0.1, 0.02, 0]), 0.008, (60, 60, 70), 0.2)
    # head: helmet casque, wide mouth, turret eyes on the sides
    Hh = rot_y(q['head_turn']) @ rot_z(q['head_roll']) @ rot_x(q['head_nod'])
    pv = (0, by + 0.24, 0.05)
    rg.ell((0, 0.06, 0.03), (0.15, 0.13, 0.17), col, 0.45, H=Hh, pivot=pv)
    if half:
        rg.ell((0, 0.06, 0.03), (0.152, 0.132, 0.172), colR, 0.45, H=Hh, pivot=pv, clip=((-1, 0, 0), 0.0))
    taper(rg, (0, 0.13, 0.0), (0, 0.24, -0.14), 0.12, 0.03, dk, H=Hh, pivot=pv)            # casque
    rg.ell((0, 0.0, 0.12), (0.12, 0.08, 0.1), _shade(col, 1.08), 0.4, H=Hh, pivot=pv)      # snout
    eyes = []
    for s_ in (-1, 1):                                       # turret eye cones
        base = np.array([s_ * 0.1, 0.1, 0.1])
        rg.ell(base, (0.07, 0.07, 0.07), C(s_), 0.45, H=Hh, pivot=pv)
        eyes.append((s_ * 0.105, 0.11, 0.155))
    face_parts(rg, Hh, pv, C(1), eyes, 0.05, q, brow_col=dk, iris=(240, 150, 40))
    mouth2(rg, Hh, pv, (0, -0.03, 0.2), q['mouth_w'] * 0.75, q['mouth'], q['smile'], depth=0.04, surf=((0, 0.0, 0.12), (0.12, 0.08, 0.1)),
           teeth=True, lip=_shade(col, 0.75), skin=_shade(col, 1.08), hmax=0.08)
    if 'sweat' in acc:
        rg.ell((0.14, 0.16, 0.06), (0.018, 0.028, 0.018), (170, 220, 255), 0.9, H=Hh, pivot=pv)
    return rg.out


# ============================================================================ Woolly the sheep
WOOL = (250, 250, 246)
WOOL_S = (232, 232, 226)
SHEEP_F = (54, 48, 52)


def woolly(P):
    q = dict(BASE)
    q.update(P)
    rg = Rig((q['x'], q['y'], q['z']), q['yaw'], q['lean'], q['squash'], q['roll'], pivot_y=0.55)
    ph, wa, sit = q['walk'], q['walk_amp'], q['sit']
    acc = q['acc']
    shorn = 'halfshorn' in acc
    for s_ in (-1, 1):
        foot = _leg(rg, s_, ph, wa, sit, (s_ * 0.12, 0.4 - 0.15 * sit, 0.0), (s_ * 0.13, 0.07, 0.03), SHEEP_F, r=0.05,
                    knee_fwd=0.04, lift_h=0.1, stride=0.16)
        rg.ell((foot[0], foot[1] - 0.025, foot[2] + 0.03), (0.055, 0.045, 0.065), (34, 30, 34), 0.4)
    by = 0.68 - 0.15 * sit
    # the wool cloud: many puffs; with 'halfshorn' the right side is bare pink
    rg.ell((0, by, 0), (0.27, 0.27, 0.25), (246, 206, 200) if shorn else WOOL, 0.15)
    for i in range(22):
        a = i * 2.399
        yy = 1 - 2 * (i + 0.5) / 22
        rr = math.sqrt(max(0.0, 1 - yy * yy))
        p = np.array([math.cos(a) * rr * 0.3, by + yy * 0.3, math.sin(a) * rr * 0.27])
        if shorn and p[0] > 0.02:
            continue
        rg.ell(p, (0.12, 0.11, 0.12), WOOL if i % 3 else WOOL_S, 0.1)
    gr = q.get('grip', 0.35)
    for s_, ra, fw in _swing_arms(q, 0.25):
        sh = np.array([s_ * 0.24, by + 0.08, 0.05])
        dv = _arm_dir(ra, fw, s_)
        el = sh + dv * 0.16
        wr = sh + dv * 0.31
        rg.cap(sh, el, 0.045, SHEEP_F)
        rg.cap(el, wr, 0.042, SHEEP_F)
        side = 'L' if s_ < 0 else 'R'
        palm = hand(rg, wr, dv, s_, SHEEP_F, 0.75, gr, hand_mode(acc, side), nf=3)
        fr = _frame(dv)
        _tool_items(rg, rg.pt(palm), acc, side, rg.A @ np.column_stack([fr[1], fr[0], fr[2]]))
    Hh = rot_y(q['head_turn']) @ rot_z(q['head_roll']) @ rot_x(q['head_nod'])
    pv = (0, by + 0.34, 0.14)
    rg.ell((0, 0.06, 0.04), (0.15, 0.17, 0.15), SHEEP_F, 0.3, H=Hh, pivot=pv)
    MZ = ((0, -0.02, 0.14), (0.1, 0.09, 0.1))
    rg.ell(MZ[0], MZ[1], (74, 66, 70), 0.3, H=Hh, pivot=pv)
    for i in range(6):                                       # wool fringe on top of the head
        a = -1.2 + 0.48 * i
        rg.ell((math.sin(a) * 0.12, 0.22 + 0.03 * math.cos(a), -0.0 + 0.02 * math.cos(a)), (0.075, 0.065, 0.07), WOOL, 0.1, H=Hh, pivot=pv)
    for s_ in (-1, 1):                                       # droopy ears
        rg.ell((s_ * 0.18, 0.08, 0.0), (0.1, 0.035, 0.05), SHEEP_F, 0.3, R=rot_z(s_ * (-0.5 + 0.3 * q['flap'])), H=Hh, pivot=pv)
        rg.ell((s_ * 0.19, 0.08, 0.02), (0.07, 0.02, 0.03), (226, 160, 170), 0.2, R=rot_z(s_ * (-0.5 + 0.3 * q['flap'])), H=Hh, pivot=pv)
    eyes = [(-0.07, 0.11, 0.135), (0.07, 0.11, 0.135)]
    face_parts(rg, Hh, pv, SHEEP_F, eyes, 0.055, q, brow_col=(30, 26, 30), iris=(150, 110, 60))
    mouth2(rg, Hh, pv, (0, -0.07, 0.22), q['mouth_w'] * 0.55, q['mouth'], q['smile'], depth=0.04, surf=MZ, teeth=True,
           line=(20, 16, 18), lip=(110, 90, 96), skin=(74, 66, 70), hmax=0.08)
    return rg.out


# ============================================================================ Tiko the chick
CHICK = (255, 220, 70)
CHICK_D = (240, 190, 40)
BEAKC = (250, 140, 40)


def tiko(P):
    q = dict(BASE)
    q.update(P)
    rg = Rig((q['x'], q['y'], q['z']), q['yaw'], q['lean'], q['squash'], q['roll'], pivot_y=0.12)
    ph, wa, sit = q['walk'], q['walk_amp'], q['sit']
    acc = q['acc']
    for s_ in (-1, 1):
        lift = max(0, math.sin(ph + (0 if s_ < 0 else math.pi))) * 0.04 * wa
        rg.cap((s_ * 0.04, 0.08, 0.0), (s_ * 0.045, 0.02 + lift, 0.02), 0.012, BEAKC, 0.3)
        for k in (-1, 0, 1):
            rg.cap((s_ * 0.045, 0.015 + lift, 0.02), (s_ * 0.045 + k * 0.025, 0.012 + lift, 0.06), 0.01, BEAKC, 0.3)
    rg.ell((0, 0.17, 0), (0.12, 0.12, 0.115), CHICK, 0.3)
    fl = q['flap']
    for s_ in (-1, 1):                                       # little wings (flap = flutter)
        a = s_ * (0.3 + 0.9 * fl)
        rg.ell((s_ * 0.115, 0.17, -0.01), (0.03, 0.065, 0.05), CHICK_D, 0.3, R=rot_z(a))
    if 'shell' in acc:
        rg.ell((0, 0.1, 0), (0.15, 0.13, 0.15), (250, 246, 232), 0.4, clip=((0, 1, 0), -0.0))
        for k in range(6):
            a = k * 1.05
            rg.cap((math.cos(a) * 0.14, 0.11, math.sin(a) * 0.14), (math.cos(a + 0.5) * 0.14, 0.15, math.sin(a + 0.5) * 0.14),
                   0.012, (250, 246, 232), 0.4)
    Hh = rot_y(q['head_turn']) @ rot_z(q['head_roll']) @ rot_x(q['head_nod'])
    pv = (0, 0.28, 0.02)
    rg.ell((0, 0.02, 0), (0.1, 0.095, 0.095), CHICK, 0.3, H=Hh, pivot=pv)
    for k in (-1, 0, 1):                                     # head tuft
        rg.cap((k * 0.015, 0.09, -0.01), (k * 0.04, 0.15, -0.02 + 0.01 * k), 0.012, CHICK_D, 0.2, H=Hh, pivot=pv, r2=0.004)
    eyes = [(-0.04, 0.04, 0.075), (0.04, 0.04, 0.075)]
    face_parts(rg, Hh, pv, CHICK, eyes, 0.03, q, brow_col=(200, 150, 30), iris=(70, 50, 40))
    m = q['mouth']
    rg.cap((0, 0.005, 0.085), (0, -0.005, 0.15), 0.022, BEAKC, 0.4, H=Hh, pivot=pv, r2=0.005)
    rg.cap((0, -0.015, 0.085), (0, -0.02 - 0.05 * m, 0.13), 0.016, (236, 120, 30), 0.4, H=Hh, pivot=pv, r2=0.004)
    return rg.out


# camera framing minimum distances for these characters (story3d.camera reads cast3d.CAM_MIN)
CAM_MIN = dict(rocco=3.0, billy=2.5, kami=1.9, woolly=2.6, tiko=1.4)
