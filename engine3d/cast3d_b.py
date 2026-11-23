"""3D cast, second generation (3D-003+): real hands with fingers, teeth + tongue inside the mouth, coloured irises,
sharp (non-round) shapes via tapers, smoother walk (arm swing, knee bend, body bob).

  benny  - Benny the rabbit (white, long ears that bend FORWARD, two big front teeth always visible, blue eyes)
  ember  - Ember the fox (orange, white chest + cheek fluff, dark legs + paws, tall black-tipped ears, long pointed snout,
           amber sly eyes, big bushy tail with a white tip)          [owner's reference image 2026-11-17]
  digby  - Digby the mole (brown fur, long pink snout, huge pale claws, leather helmet with brass GOGGLES, tool belt,
           shell backpack with a rope)                                [owner's reference image 2026-11-17]

Extra pose channels used here: grip (0 relaxed hand .. 1 fist), flap (rabbit ears: +1 perky, -1 droopy), tail (sway).
Hand modes via acc: 'pointR', 'thumbR', 'fistR', 'openR' (and ...L). Items via acc: 'cupR', 'panR', 'cakeL'.
"""
import math
import numpy as np
from .render import Ell, Cap, rot_x, rot_y, rot_z
from .cast3d import Rig, BASE, DARK, WHITE, face_parts, mouth_parts, _arm_dir, _face_to


def _frame(d):
    d = np.asarray(d, float)
    d = d / np.linalg.norm(d)
    f = np.array([0.0, 0.0, 1.0])
    a = np.cross(d, f)
    if np.linalg.norm(a) < 0.2:
        a = np.cross(d, np.array([0.0, 1.0, 0.0]))
    a /= np.linalg.norm(a)
    n = np.cross(a, d)
    return d, a, n


def hand(rg, wrist, d, s_, col, size=1.0, curl=0.35, mode='', claw=None, nf=4, claw_len=0.03):
    """a cartoon hand: palm + nf fingers (2 segments each) + thumb. mode: '' | 'point' | 'fist' | 'thumb' | 'open'"""
    d, a, n = _frame(d)
    sz = size
    wrist = np.asarray(wrist, float)
    palm = wrist + d * 0.05 * sz
    R = np.column_stack([a, d, n])
    rg.ell(palm, (0.06 * sz, 0.055 * sz, 0.032 * sz), col, 0.3, R=R)
    if mode == 'open':
        curl = 0.05
    if mode in ('fist', 'thumb'):
        curl = 1.35
    th_side = a * s_
    for k in range(nf):
        o = (k - (nf - 1) / 2) * 0.034 * sz * (4.0 / max(nf, 3)) * 0.9
        c = curl
        idx_k = (nf - 1) if s_ > 0 else 0
        if a @ th_side < 0:
            idx_k = (nf - 1) - idx_k
        if mode == 'point':
            c = 0.0 if k == idx_k else 1.4
        base = palm + d * 0.045 * sz + a * o
        f1 = d * math.cos(c) + n * math.sin(c)
        f2 = d * math.cos(c * 2.0) + n * math.sin(c * 2.0)
        L1, L2 = (0.04 * sz, 0.035 * sz) if mode != 'point' or k != idx_k else (0.05 * sz, 0.045 * sz)
        p1 = base + f1 * L1
        p2 = p1 + f2 * L2
        rg.cap(base, p1, 0.016 * sz, col, 0.2)
        rg.cap(p1, p2, 0.015 * sz, col, 0.2)
        if claw is not None:
            rg.cap(p2, p2 + f2 * claw_len * sz, 0.009 * sz, claw, 0.4)
    # thumb
    tb = palm + th_side * 0.05 * sz - d * 0.005 * sz
    if mode == 'thumb':
        td = np.array([0.0, 1.0, 0.0]) * 0.8 - d * 0.2
    else:
        td = th_side * 0.55 + d * 0.6 + n * (0.35 + 0.5 * min(1.0, curl))
    td = td / np.linalg.norm(td)
    rg.cap(tb, tb + td * 0.045 * sz, 0.016 * sz, col, 0.2)
    if claw is not None:
        rg.cap(tb + td * 0.045 * sz, tb + td * (0.045 + claw_len) * sz, 0.009 * sz, claw, 0.4)
    return palm + n * 0.04 * sz


def hand_mode(acc, side):
    for m in ('point', 'fist', 'thumb', 'open'):
        if (m + side) in acc:
            return m
    return ''


def taper(rg, a, b, r0, r1, col, n=1, spec=0.2, H=None, pivot=(0, 0, 0)):
    """a smooth cone-ish shape (round cone primitive) - snouts, claws, pointy fur"""
    rg.cap(a, b, r0, col, spec, H=H, pivot=pivot, r2=r1)


def cone_ear(rg, pts, radii, col, H=None, pivot=(0, 0, 0)):
    """a smooth tapering tube through points (round cones joined at spheres)"""
    for i in range(len(pts) - 1):
        c = col(i) if callable(col) else col
        rg.cap(pts[i], pts[i + 1], radii[i], c, 0.2, H=H, pivot=pivot, r2=radii[i + 1])


def flat_leaf(rg, pts, widths, thick, col, side_vec, spec=0.2, H=None, pivot=(0, 0, 0), front=None, fcol=None, fscale=0.6):
    """a flat pointed shape (ear) along a polyline: flattened ellipsoids, width per segment"""
    side_vec = np.asarray(side_vec, float)
    P2, W2 = [], []
    for i in range(len(pts) - 1):
        a_, b_ = np.asarray(pts[i], float), np.asarray(pts[i + 1], float)
        w0 = widths[i]
        w1 = widths[i + 1] if i + 1 < len(widths) else widths[i] * 0.4
        for k in range(3):
            P2.append(a_ + (b_ - a_) * k / 3)
            W2.append(w0 + (w1 - w0) * k / 3)
    P2.append(np.asarray(pts[-1], float))
    pts, widths = P2, W2
    for i in range(len(pts) - 1):
        a, b = np.asarray(pts[i], float), np.asarray(pts[i + 1], float)
        dvec = b - a
        L = np.linalg.norm(dvec)
        dvec /= L
        sv = side_vec - dvec * (side_vec @ dvec)
        sv /= np.linalg.norm(sv)
        nv = np.cross(sv, dvec)
        R = np.column_stack([sv, dvec, nv])
        c = (a + b) / 2
        w = widths[i]
        rg.ell(c, (w, L * 1.1, thick), col if not (callable(col)) else col(i // 3), spec, R=R, H=H, pivot=pivot)
        if front is not None and fcol is not None and i < len(pts) - 4 and w > 0.02:
            rg.ell(c + nv * thick * front, (w * fscale, L * 1.05, thick * 0.5), fcol, 0.15, R=R, H=H, pivot=pivot)


def lips(rg, H, pv, c, ww, h, depth, surf, lip, skin=None, r=0.016):
    """upper + lower lip around an open mouth (owner 2026-11-17: an open mouth must be PART of the face, not a red patch):
    two soft lip arcs that meet at the corners, the lower lip + chin drop down with the jaw."""
    from .cast3d import _surf
    cy = c[1] - h * 0.45

    def arc(sign, rr):
        pts = []
        for i in range(9):
            u = i / 8 * 2 - 1
            px = c[0] + u * ww * 1.04
            py = cy + sign * h * 1.0 * math.sqrt(max(0.0, 1 - u * u)) ** 0.8
            pz = (_surf(px, py, surf) + rr * 0.4) if surf is not None else c[2] + depth * 0.75
            pts.append(np.array([px, py, pz]))
        for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
            k = 1 - abs(i - 3.5) / 3.5           # thicker in the middle, thin corners
            rg.cap(a, b, rr * (0.6 + 0.4 * k), lip, 0.35, H=H, pivot=pv)
        return pts
    arc(1, r * 0.85)                              # upper lip
    low = arc(-1, r * 1.15)                       # lower lip (fuller)
    if skin is not None:                          # chin under the lower lip moves down with the jaw
        m = low[4]
        rg.ell(m + np.array([0, -r * 1.8, -r * 0.6]), (ww * 0.75, r * 1.6, r * 1.4), skin, 0.25, H=H, pivot=pv)


def mouth2(rg, H, pv, c, w, open_, smile, depth=0.05, surf=None, teeth=True, tongue=True, line=DARK, inner=(96, 26, 40), lw=0.011,
           wc=0.8, lip=None, skin=None, hmax=0.11):
    """open mouth with a dark inside, a row of upper teeth, a pink tongue and LIPS around it; closed = smile line"""
    if open_ <= 0.12:
        mouth_parts(rg, H, pv, c, w * wc, 0.0, smile, line=line, depth=depth, surf=surf, teeth=False, lw=lw)
        return
    c = np.asarray(c, float)
    if surf is not None:
        from .cast3d import _surf
        c = np.array([c[0], c[1], _surf(c[0], c[1], surf) - depth * 0.35])
    h = min(hmax, 0.025 + 0.12 * open_ * w)
    ww = w * 0.2 * (1 + 0.15 * max(0, smile))
    rg.ell(c + np.array([0, -h * 0.45, -depth * 0.15]), (ww * 0.96, h * 0.96, depth), inner, 0.3, H=H, pivot=pv)
    if tongue:                     # a big pink tongue fills the bottom of the mouth (owner 2026-11-23: no empty dark hole)
        rg.ell(c + np.array([0, -h * 0.72, depth * 0.3]), (ww * 0.7, h * 0.5, depth * 0.62), (240, 112, 132), 0.4, H=H, pivot=pv)
        rg.cap(c + np.array([0, -h * 0.4, depth * 0.85]), c + np.array([0, -h * 0.95, depth * 0.85]), max(0.004, ww * 0.04), (200, 80, 100), 0.2, H=H, pivot=pv)
    if teeth:                      # separate teeth: an upper row and a lower row, each tooth its own shape
        n = 4
        tw = ww * 0.78 / n
        for k in range(n):
            x = (k - (n - 1) / 2) * tw * 1.9 * 0.55
            rg.ell(c + np.array([x, h * 0.32, depth * 0.55]), (tw * 0.5, max(0.008, h * 0.2), depth * 0.35), WHITE, 0.6, H=H, pivot=pv)
            if k in (1, 2):
                rg.ell(c + np.array([x, -h * 1.2, depth * 0.6]), (tw * 0.45, max(0.007, h * 0.16), depth * 0.32), WHITE, 0.6, H=H, pivot=pv)
    if lip is None:
        lip = (150, 70, 80)
    lips(rg, H, pv, c, ww, h, depth, surf, lip, skin, r=0.018 + 0.012 * w)


def _swing_arms(q, amp=0.35):
    """natural arm swing while walking (opposite to the legs), only if the arms hang relaxed"""
    ph, wa = q['walk'], q['walk_amp']
    out = []
    for s_, (ra, fw) in ((-1, q['armL']), (1, q['armR'])):
        if wa > 0 and ra < 0.9:
            fw = fw + math.sin(ph + (math.pi if s_ < 0 else 0)) * amp * wa
        out.append((s_, ra, fw))
    return out


def _leg(rg, s_, ph, wa, sit, hip, foot0, col, r=0.06, knee_fwd=0.06, lift_h=0.1, stride=0.17):
    sw = math.sin(ph + (0 if s_ < 0 else math.pi)) * stride * wa
    lift = max(0, math.sin(ph + (0 if s_ < 0 else math.pi))) * lift_h * wa
    foot = (foot0[0], foot0[1] + lift + 0.22 * sit, foot0[2] + sw + 0.3 * sit)
    bend = 0.5 + 0.5 * lift / max(1e-6, lift_h) if wa > 0 else 0.3
    knee = ((hip[0] + foot[0]) / 2, (hip[1] + foot[1]) / 2 + 0.02, (hip[2] + foot[2]) / 2 + knee_fwd * (0.6 + bend))
    rg.cap(hip, knee, r, col)
    rg.cap(knee, foot, r * 0.92, col)
    return foot


# ============================================================================ Benny the rabbit
BUN = (246, 243, 238)
BUN_S = (226, 220, 214)
BUN_B = (252, 249, 242)
BUN_P = (248, 176, 188)
BUN_N = (238, 118, 140)


def _items(rg, palm_w, acc, side, R):
    from . import world3d as W3
    if ('cup' + side) in acc:
        c = palm_w + np.array([0, 0.05, 0.0])
        rg.out.append(Ell(c + np.array([0, 0.03, 0]), np.diag([0.065, 0.055, 0.065]), (250, 250, 246), 0.6, ((0, 1, 0), -0.9)))
        rg.out.append(Ell(c + np.array([0, 0.07, 0]), np.diag([0.058, 0.008, 0.058]), (150, 90, 50), 0.7))
        rg.out.append(Cap(c + np.array([0.065, 0.045, 0]), c + np.array([0.09, 0.02, 0]), 0.012, (250, 250, 246), 0.5))
        rg.out.append(Ell(c + np.array([0, -0.02, 0]), np.diag([0.09, 0.01, 0.09]), (250, 250, 246), 0.6))
    if ('pan' + side) in acc:
        hd = R @ np.array([0, 1.0, 0])
        rg.out.append(Cap(palm_w, palm_w + hd * 0.25, 0.022, (80, 60, 50), 0.3))
        rg.out.append(Ell(palm_w + hd * 0.42, R @ np.diag([0.17, 0.17, 0.03]), (60, 60, 66), 0.7))
    if ('cake' + side) in acc:
        rg.out.append(Ell(palm_w + np.array([0, 0.05, 0]), np.diag([0.1, 0.06, 0.1]), (250, 170, 70), 0.3))
        rg.out.append(Ell(palm_w + np.array([0, 0.1, 0]), np.diag([0.09, 0.025, 0.09]), (252, 246, 240), 0.4))
    if ('carrot' + side) in acc:
        rg.out.append(Cap(palm_w, palm_w + R @ np.array([0, 0.2, 0]), 0.035, (250, 140, 40), 0.3))


def benny(P):
    q = dict(BASE)
    q.update(P)
    rg = Rig((q['x'], q['y'], q['z']), q['yaw'], q['lean'], q['squash'], q['roll'], pivot_y=0.55)
    ph, wa, sit = q['walk'], q['walk_amp'], q['sit']
    acc = q['acc']
    for s_ in (-1, 1):                 # big hind legs + long rabbit feet
        rg.ell((s_ * 0.16, 0.27 + 0.05 * sit, -0.02 + 0.08 * sit), (0.13, 0.16, 0.18), BUN, 0.25)
        foot = _leg(rg, s_, ph, wa, sit, (s_ * 0.15, 0.24, 0.0), (s_ * 0.17, 0.05, 0.06), BUN, r=0.06)
        rg.ell((foot[0], foot[1] - 0.005, foot[2] + 0.07), (0.085, 0.05, 0.19), BUN, 0.25)
        rg.ell((foot[0], foot[1] - 0.035, foot[2] + 0.1), (0.06, 0.02, 0.13), BUN_P, 0.2)
    rg.ell((0, 0.55, 0), (0.28, 0.32, 0.25), BUN, 0.25)
    rg.ell((0, 0.5, 0.11), (0.2, 0.24, 0.15), BUN_B, 0.25)
    rg.ell((0, 0.4, -0.25), (0.12, 0.12, 0.11), WHITE, 0.15)            # cotton tail
    gr = q.get('grip', 0.35)
    for s_, ra, fw in _swing_arms(q):
        sh = np.array([s_ * 0.22, 0.75, 0.02])
        dv = _arm_dir(ra, fw, s_)
        el = sh + dv * 0.19 + np.array([0, 0, 0.02])
        wr = sh + dv * 0.37
        rg.cap(sh, el, 0.055, BUN)
        rg.cap(el, wr, 0.05, BUN)
        side = 'L' if s_ < 0 else 'R'
        mode = hand_mode(acc, side)
        holding = any((it + side) in acc for it in ('cup', 'pan', 'cake', 'carrot'))
        palm = hand(rg, wr, dv, s_, BUN, 0.85, 0.85 if holding else gr, mode)
        fr = _frame(dv)
        _items(rg, rg.pt(palm), acc, side, rg.A @ np.column_stack([fr[1], fr[0], fr[2]]))
    Hh = rot_y(q['head_turn']) @ rot_z(q['head_roll']) @ rot_x(q['head_nod'])
    pv = (0, 0.86, 0.02)
    if q.get('hang', 0) > 0.01:
        Rh = rot_z(math.pi * q['hang'])
        hc = np.array([0, 1.16, 0.02])
        pv = tuple(hc + Rh @ (np.array(pv) - hc))
        Hh = Rh @ Hh
    rg.ell((0, 0.3, 0), (0.32, 0.3, 0.29), BUN, 0.25, H=Hh, pivot=pv)
    pf = q['puff']
    for s_ in (-1, 1):
        rg.ell((s_ * 0.12, 0.17, 0.16), (0.14 + 0.03 * pf, 0.12 + 0.02 * pf, 0.13), BUN, 0.25, H=Hh, pivot=pv)
        rg.ell((s_ * 0.19, 0.2, 0.22), (0.05, 0.03, 0.02), (252, 196, 204), 0.1, H=Hh, pivot=pv)          # blush
    # long ears that bend FORWARD (owner's wish); flap +1 perky, -1 droopy
    fl = q['flap']
    sway = 0.06 * math.sin(ph * 2) * wa
    for s_ in (-1, 1):
        base = np.array([s_ * 0.11, 0.52, -0.04])
        bend = 0.55 - 0.45 * fl + sway                     # forward bend of the upper half
        splay = s_ * (0.16 - 0.05 * fl)
        d1 = rot_z(-splay) @ rot_x(-0.08) @ np.array([0, 1.0, 0])
        m1 = base + d1 * 0.2
        top1 = base + d1 * 0.36
        d2 = rot_z(-splay) @ rot_x(bend) @ np.array([0, 1.0, 0])
        m2 = top1 + d2 * 0.16
        for (c, dv, L, w) in ((m1, d1, 0.24, 0.085), (m2, d2, 0.21, 0.078)):
            fr = _face_to(np.cross(np.array([1.0, 0, 0]), dv))
            sv = np.array([1.0, 0, 0])
            nv = np.cross(sv, dv)
            nv /= np.linalg.norm(nv)
            Rm = np.column_stack([sv, dv, nv])
            rg.ell(c, (w, L, 0.036), BUN, 0.25, R=Rm, H=Hh, pivot=pv)
            rg.ell(c + nv * 0.022 - dv * 0.01, (w * 0.6, L * 0.85, 0.02), BUN_P, 0.15, R=Rm, H=Hh, pivot=pv)
    eyes = [(-0.12, 0.37, 0.215), (0.12, 0.37, 0.215)]
    qb = dict(q)
    qb['brow_h'] = q['brow_h'] * 0.35 - 0.02 * (q['eyes_big'] - 1)
    face_parts(rg, Hh, pv, BUN, eyes, 0.095, qb, brow_col=(176, 166, 166), iris=(84, 146, 222))
    # nose, split lip, the two big front teeth (always visible), whiskers
    rg.ell((0, 0.255, 0.3), (0.04, 0.028, 0.025), BUN_N, 0.5, H=Hh, pivot=pv)
    for s_ in (-1, 1):
        rg.cap((0, 0.235, 0.295), (s_ * 0.035, 0.2, 0.29), 0.008, (190, 150, 150), 0.1, H=Hh, pivot=pv)
        rg.ell((s_ * 0.022, 0.15 - 0.02 * q['mouth'], 0.288), (0.021, 0.042, 0.012), WHITE, 0.6, H=Hh, pivot=pv)
        for k in (-1, 0, 1):
            a = np.array([s_ * 0.13, 0.205 + 0.01 * k, 0.27])
            rg.cap(a, a + np.array([s_ * 0.18, 0.04 * k + 0.01, -0.03]), 0.005, (120, 110, 110), 0.1, H=Hh, pivot=pv)
    mouth2(rg, Hh, pv, (0, 0.075, 0.25), q['mouth_w'] * 0.85, q['mouth'], q['smile'], depth=0.05,
           surf=((0, 0.15, 0.15), (0.26, 0.14, 0.14)), teeth=False, lip=(240, 206, 210), skin=BUN, hmax=0.085)
    if 'dirt' in acc:                # soil on the fur after the explosion
        for (dx, dy, r) in ((-0.12, 0.62, 0.05), (0.14, 0.5, 0.04), (0.02, 0.4, 0.035)):
            rg.ell((dx, dy, 0.245 if dy < 0.6 else 0.2), (r, r * 0.8, 0.012), (130, 92, 62), 0.2)
    return rg.out


# ============================================================================ Ember the fox
FOX = (232, 112, 40)
FOX_D = (196, 82, 30)
FOX_W = (246, 238, 226)
FOX_K = (62, 42, 38)


def ember(P):
    q = dict(BASE)
    q.update(P)
    rg = Rig((q['x'], q['y'], q['z']), q['yaw'], q['lean'], q['squash'], q['roll'], pivot_y=0.6)
    ph, wa, sit = q['walk'], q['walk_amp'], q['sit']
    acc = q['acc']
    for s_ in (-1, 1):                 # long thin legs: orange thigh, dark shin + paw
        sw = math.sin(ph + (0 if s_ < 0 else math.pi)) * 0.2 * wa
        lift = max(0, math.sin(ph + (0 if s_ < 0 else math.pi))) * 0.12 * wa
        hip = np.array([s_ * 0.11, 0.46, -0.03])
        paw = np.array([s_ * 0.12, 0.04 + lift + 0.2 * sit, 0.05 + sw + 0.3 * sit])
        knee = (hip + paw) / 2 + np.array([0, 0.03, 0.09])
        hock = paw + np.array([0, 0.12, -0.07])
        rg.cap(hip, knee, 0.075, FOX, 0.25)
        rg.cap(knee, hock, 0.045, FOX_K, 0.25)
        rg.cap(hock, paw, 0.04, FOX_K, 0.25)
        rg.ell(paw + np.array([0, -0.005, 0.05]), (0.055, 0.035, 0.09), FOX_K, 0.3)
    # bushy tail with a white tip
    tw = q['tail']
    tp = [(0, 0.48, -0.16), (0.0, 0.42, -0.36), (0.03, 0.42, -0.58), (0.07, 0.5, -0.78), (0.12, 0.62, -0.92), (0.16, 0.76, -1.0), (0.18, 0.84, -1.02)]
    rr = [0.05, 0.1, 0.13, 0.14, 0.12, 0.07, 0.02]
    pts = [np.array(p_) + np.array([math.sin(tw) * 0.3 * i / 6, 0, 0]) for i, p_ in enumerate(tp)]
    cone_ear(rg, pts, rr, lambda i: FOX_W if i >= 4 else FOX)
    rg.ell((0, 0.7, 0), (0.2, 0.3, 0.18), FOX, 0.3)
    rg.ell((0, 0.74, 0.09), (0.13, 0.22, 0.11), FOX_W, 0.25)
    for k in (-1, 1):                  # pointy chest fluff
        taper(rg, (k * 0.04, 0.9, 0.13), (k * 0.03, 0.78, 0.2), 0.045, 0.006, FOX_W, n=3)
    gr = q.get('grip', 0.35)
    for s_, ra, fw in _swing_arms(q, 0.3):
        sh = np.array([s_ * 0.17, 0.88, 0.02])
        dv = _arm_dir(ra, fw, s_)
        el = sh + dv * 0.21
        wr = sh + dv * 0.4
        rg.cap(sh, el, 0.05, FOX)
        rg.cap(el, wr, 0.04, FOX_K)
        side = 'L' if s_ < 0 else 'R'
        hand(rg, wr, dv, s_, FOX_K, 0.8, gr, hand_mode(acc, side), claw=(236, 230, 220), claw_len=0.025)
    Hh = rot_y(q['head_turn']) @ rot_z(q['head_roll']) @ rot_x(q['head_nod'])
    pv = (0, 1.0, 0.02)
    rg.ell((0, 0.2, 0), (0.24, 0.22, 0.22), FOX, 0.3, H=Hh, pivot=pv)
    for s_ in (-1, 1):                 # sharp white cheek fur
        taper(rg, (s_ * 0.12, 0.1, 0.1), (s_ * 0.31, 0.02, 0.02), 0.08, 0.01, FOX_W, n=4, H=Hh, pivot=pv)
        taper(rg, (s_ * 0.14, 0.16, 0.06), (s_ * 0.3, 0.12, -0.02), 0.06, 0.01, FOX_W, n=3, H=Hh, pivot=pv)
    # long pointed snout: orange top, white underside, lower jaw opens
    taper(rg, (0, 0.15, 0.12), (0, 0.095, 0.47), 0.11, 0.035, FOX, spec=0.3, H=Hh, pivot=pv)
    o = q['mouth']
    Jh = Hh @ rot_x(0.0)
    jaw_piv = np.array([0, 0.07, 0.15])
    Rj = rot_x(0.5 * o)
    j0, j1 = jaw_piv, jaw_piv + Rj @ np.array([0, -0.03, 0.28])
    taper(rg, j0, j1, 0.075, 0.03, FOX_W, n=4, H=Hh, pivot=pv)
    if o > 0.12:
        rg.ell((0, 0.05 - 0.04 * o, 0.3), (0.045, 0.03 + 0.04 * o, 0.12), (96, 26, 40), 0.3, H=Hh, pivot=pv)
        rg.ell((0, 0.03 - 0.06 * o, 0.33), (0.035, 0.015, 0.1), (240, 112, 132), 0.4, R=rot_x(0.4 * o), H=Hh, pivot=pv)
        for s_ in (-1, 1):
            taper(rg, (s_ * 0.035, 0.07, 0.36), (s_ * 0.035, 0.03, 0.37), 0.012, 0.003, WHITE, n=2, H=Hh, pivot=pv)
    else:                               # sly smile line along the snout
        sm = q['smile']
        pts = [np.array([s_ * 0.1, 0.07 + 0.035 * sm, 0.2]) for s_ in (-1,)] + [np.array([0, 0.055, 0.38])] + [np.array([0.1, 0.07 + 0.035 * sm, 0.2])]
        pts = [np.array([-0.11, 0.075 + 0.04 * sm, 0.18]), np.array([-0.05, 0.058, 0.32]), np.array([0, 0.052, 0.4]),
               np.array([0.05, 0.058, 0.32]), np.array([0.11, 0.075 + 0.04 * sm, 0.18])]
        for a, b in zip(pts[:-1], pts[1:]):
            rg.cap(a, b, 0.009, DARK, 0.1, H=Hh, pivot=pv)
    rg.ell((0, 0.095, 0.49), (0.035, 0.028, 0.028), (30, 24, 26), 0.8, H=Hh, pivot=pv)
    # tall pointed ears, dark inside, black tips
    for s_ in (-1, 1):
        base = np.array([s_ * 0.12, 0.33, -0.03])
        d = np.array([s_ * 0.25, 1.0, -0.08])
        d /= np.linalg.norm(d)
        sv = np.array([1.0, 0, 0]) - d * d[0]
        sv /= np.linalg.norm(sv)
        nv = np.cross(sv, d)
        Rm = np.column_stack([sv, d, nv])
        rg.ell(base + d * 0.12, (0.1, 0.15, 0.03), FOX, 0.25, R=Rm, H=Hh, pivot=pv)
        rg.ell(base + d * 0.12 + nv * 0.018, (0.06, 0.11, 0.018), FOX_K, 0.15, R=Rm, H=Hh, pivot=pv)
        rg.cap(base + d * 0.16, base + d * 0.27, 0.06, FOX, 0.2, H=Hh, pivot=pv, r2=0.035)
        rg.cap(base + d * 0.27, base + d * 0.38, 0.035, FOX_K, 0.2, H=Hh, pivot=pv, r2=0.006)
    eyes = [(-0.095, 0.26, 0.17), (0.095, 0.26, 0.17)]
    qq = dict(q)
    qq['squint'] = min(0.9, q['squint'] + 0.18)
    face_parts(rg, Hh, pv, FOX, eyes, 0.075, qq, brow_col=FOX_K, iris=(240, 180, 40), brow_w=1.25)
    return rg.out


# ============================================================================ Digby the mole
MOL = (124, 100, 96)
MOL_D = (100, 80, 76)
MOL_B = (150, 128, 122)
MOL_P = (236, 150, 146)
MOL_C = (246, 222, 210)
LEATH = (126, 86, 52)
BRASS = (210, 164, 72)
LENS = (150, 200, 186)


def digby(P):
    q = dict(BASE)
    q.update(P)
    rg = Rig((q['x'], q['y'], q['z']), q['yaw'], q['lean'], q['squash'], q['roll'], pivot_y=0.45)
    ph, wa, sit = q['walk'], q['walk_amp'], q['sit']
    acc = q['acc']
    for s_ in (-1, 1):
        sw = math.sin(ph + (0 if s_ < 0 else math.pi)) * 0.1 * wa
        lift = max(0, math.sin(ph + (0 if s_ < 0 else math.pi))) * 0.07 * wa
        foot = (s_ * 0.19, 0.04 + lift + 0.15 * sit, 0.08 + sw + 0.2 * sit)
        rg.cap((s_ * 0.17, 0.2, 0.0), foot, 0.075, MOL)
        rg.ell((foot[0], foot[1] - 0.005, foot[2] + 0.05), (0.08, 0.04, 0.1), MOL_P, 0.25)
        for k in (-1, 0, 1):
            taper(rg, (foot[0] + k * 0.035, foot[1], foot[2] + 0.13), (foot[0] + k * 0.045, foot[1] - 0.02, foot[2] + 0.19), 0.013, 0.004, MOL_C, n=2)
    rg.cap((0, 0.25, -0.3), (0, 0.18, -0.46), 0.04, MOL_P)                       # little tail
    rg.ell((0, 0.5, 0), (0.38, 0.42, 0.34), MOL, 0.2)
    rg.ell((0, 0.45, 0.15), (0.26, 0.3, 0.2), MOL_B, 0.2)
    # tool belt with pouches + brass buckle
    rg.ell((0, 0.36, 0.0), (0.37, 0.05, 0.33), LEATH, 0.35)
    rg.ell((0, 0.36, 0.33), (0.055, 0.045, 0.02), BRASS, 0.8)
    for s_ in (-1, 1):
        rg.ell((s_ * 0.25, 0.34, 0.26), (0.075, 0.07, 0.045), LEATH, 0.35, R=rot_y(s_ * 0.6))
    # shell backpack + rope coil
    if 'nopack' not in acc:
        rg.ell((0, 0.55, -0.33), (0.29, 0.31, 0.11), (126, 100, 62), 0.45)
        rg.ell((0, 0.55, -0.4), (0.2, 0.22, 0.06), (150, 122, 78), 0.45)
        for k in range(8):
            a0, a1 = k * math.pi / 4, (k + 1) * math.pi / 4
            rg.cap((0.16 + 0.08 * math.cos(a0), 0.62 + 0.08 * math.sin(a0), -0.46), (0.16 + 0.08 * math.cos(a1), 0.62 + 0.08 * math.sin(a1), -0.46),
                   0.018, (214, 186, 130), 0.2)
    gr = q.get('grip', 0.3)
    for s_, ra, fw in _swing_arms(q, 0.4):
        sh = np.array([s_ * 0.34, 0.6, 0.05])
        dv = _arm_dir(ra, fw, s_)
        wr = sh + dv * 0.26
        rg.cap(sh, wr, 0.085, MOL)
        side = 'L' if s_ < 0 else 'R'
        hand(rg, wr, dv, s_, MOL_P, 1.45, gr, hand_mode(acc, side), claw=MOL_C, claw_len=0.06)
    Hh = rot_y(q['head_turn']) @ rot_z(q['head_roll']) @ rot_x(q['head_nod'])
    pv = (0, 0.84, 0.04)
    rg.ell((0, 0.14, 0), (0.29, 0.25, 0.27), MOL, 0.2, H=Hh, pivot=pv)
    for s_ in (-1, 1):
        rg.ell((s_ * 0.27, 0.16, -0.02), (0.035, 0.05, 0.045), MOL_P, 0.2, H=Hh, pivot=pv)
    # long pink snout
    taper(rg, (0, 0.08, 0.18), (0, 0.05, 0.5), 0.1, 0.055, MOL_P, spec=0.35, H=Hh, pivot=pv)
    rg.ell((0, 0.055, 0.53), (0.062, 0.05, 0.035), (222, 120, 124), 0.5, H=Hh, pivot=pv)
    for s_ in (-1, 1):
        rg.ell((s_ * 0.022, 0.055, 0.56), (0.012, 0.016, 0.008), (120, 50, 60), 0.2, H=Hh, pivot=pv)
    goggles_on = 'goggles_on' in acc
    qq = dict(q)
    if goggles_on:          # magnified eyes, centred in the lenses
        qq['eyes_big'] = 1.0
        qq['brow_h'] = q['brow_h'] + 0.035
        face_parts(rg, Hh, pv, MOL, [(-0.105, 0.205, 0.235), (0.105, 0.205, 0.235)], 0.058 * min(1.15, q['eyes_big']), qq,
                   brow_col=MOL_D, iris=(70, 50, 44), brow_w=1.4)
    else:
        face_parts(rg, Hh, pv, MOL, [(-0.105, 0.2, 0.2), (0.105, 0.2, 0.2)], 0.05, qq, brow_col=MOL_D, iris=(70, 50, 44), brow_w=1.4)
    mouth2(rg, Hh, pv, (0, -0.02, 0.27), q['mouth_w'] * 0.8, q['mouth'], q['smile'], depth=0.05,
           surf=((0, 0.08, 0.05), (0.24, 0.16, 0.24)), lip=(176, 120, 118), skin=MOL_B)
    # helmet with brim
    rg.ell((0, 0.3, -0.01), (0.31, 0.21, 0.3), LEATH, 0.45, H=Hh, pivot=pv, clip=((0, 1, 0), -0.15))
    rg.ell((0, 0.28, 0.0), (0.36, 0.025, 0.35), (110, 74, 44), 0.4, H=Hh, pivot=pv)
    rg.cap((0, 0.5, -0.12), (0, 0.5, 0.12), 0.02, (104, 70, 42), 0.3, H=Hh, pivot=pv)
    # brass goggles: on the helmet (he forgot!) or over the eyes
    if goggles_on:
        gy, gz = 0.205, 0.27
        rg.ell((0, 0.2, 0.0), (0.3, 0.03, 0.285), LEATH, 0.3, H=Hh, pivot=pv)
    else:
        gy, gz = 0.39, 0.235
        rg.ell((0, 0.39, -0.01), (0.315, 0.03, 0.305), LEATH, 0.3, H=Hh, pivot=pv)
    for s_ in (-1, 1):
        if goggles_on:      # brass ring only (open glass)
            for k in range(10):
                a0, a1 = k * math.pi / 5, (k + 1) * math.pi / 5
                rg.cap((s_ * 0.105 + 0.068 * math.cos(a0), gy + 0.068 * math.sin(a0), gz + 0.03), (s_ * 0.105 + 0.068 * math.cos(a1), gy + 0.068 * math.sin(a1), gz + 0.03),
                       0.014, BRASS, 0.9, H=Hh, pivot=pv)
        else:
            rg.ell((s_ * 0.105, gy, gz), (0.075, 0.075, 0.04), BRASS, 0.9, H=Hh, pivot=pv)
        if goggles_on:
            pass
        else:
            rg.ell((s_ * 0.105, gy, gz + 0.012), (0.06, 0.06, 0.035), LENS, 0.95, H=Hh, pivot=pv)
    rg.cap((-0.04, gy, gz + 0.02), (0.04, gy, gz + 0.02), 0.012, BRASS, 0.8, H=Hh, pivot=pv)
    if 'dirt' in acc:
        for (dx, dy) in ((-0.15, 0.4), (0.12, 0.55), (0.0, 0.3)):
            rg.ell((dx, dy, 0.3), (0.05, 0.04, 0.03), (96, 66, 44), 0.2)
    return rg.out
