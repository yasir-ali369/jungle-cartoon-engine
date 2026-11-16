"""LOCKED 3D cast (owner's rule: characters never change once made). Round clay-toy style, our own designs.

  pudding - Pudding the hippo (lavender, big belly, eyes on top of the head)
  hopper  - Hopper the frog (bright green, big eye bumps, wide mouth)
  zuzu    - Zuzu the bird (round sky-blue bird, orange beak, yellow belly)

Every builder takes a pose dict (see DEFAULTS) and returns a list of primitives (render.Ell / render.Cap).
Pose channels shared by everybody: x y z yaw lean roll squash | look blink squint brow brow_h eyes_big pupil | mouth mouth_w smile puff
| armL armR (raise, forward) angles | head_turn head_nod head_roll | walk walk_amp | sit | acc (accessories on the head).
"""
import math
import numpy as np
from .render import Ell, Cap, rot_x, rot_y, rot_z

DARK = (34, 26, 30)
WHITE = (252, 252, 250)


class Rig:
    """world = T + A @ (pivot + H @ local) ; A = yaw * roll * lean * squash (squash keeps the volume)"""

    def __init__(self, pos, yaw=0.0, lean=0.0, squash=1.0, roll=0.0, pivot_y=0.0):
        self.T = np.asarray(pos, float)
        sx = 1.0 / math.sqrt(max(0.2, squash))
        self.A = rot_y(yaw) @ rot_z(roll) @ rot_x(lean) @ np.diag([sx, squash, sx])
        self.py = pivot_y
        self.out = []

    def pt(self, p, H=None, pivot=(0, 0, 0)):
        p = np.asarray(p, float)
        if H is not None:
            p = np.asarray(pivot, float) + H @ p
        p = p - np.array([0, self.py, 0])
        return self.T + np.array([0, self.py, 0]) + self.A @ p

    def ell(self, c, r, col, spec=0.25, R=None, H=None, pivot=(0, 0, 0), clip=None, emit=False):
        Mloc = (R if R is not None else np.eye(3)) @ np.diag(r)
        Hm = H if H is not None else np.eye(3)
        self.out.append(Ell(self.pt(c, H, pivot), self.A @ Hm @ Mloc, col, spec, clip, emit))

    def cap(self, a, b, r, col, spec=0.2, H=None, pivot=(0, 0, 0)):
        sc = float(np.cbrt(abs(np.linalg.det(self.A))))
        self.out.append(Cap(self.pt(a, H, pivot), self.pt(b, H, pivot), r * sc, col, spec))


def face_parts(rg, H, pv, skin, eyes, re, q, brow_col=DARK, lid=None):
    lid = lid or skin
    look, blink, squint, brow, brow_h = q['look'], q['blink'], q['squint'], q['brow'], q['brow_h']
    big = q.get('eyes_big', 1.0)
    pup = q.get('pupil', 1.0)
    re = re * big
    for i, e in enumerate(eyes):
        side = -1 if e[0] < 0 else 1
        e = np.asarray(e, float) + np.array([0, (big - 1) * re * 0.5, 0])
        rg.ell(e, (re, re * 1.05, re), WHITE, 0.6, H=H, pivot=pv)
        lk = look[i] if isinstance(look[0], (tuple, list)) else look
        dvec = np.array([lk[0] * 0.55, lk[1] * 0.45 + 0.05, 1.0])
        dvec = dvec / np.linalg.norm(dvec)
        pc = e + dvec * re * 0.62
        pr = re * 0.5 * pup
        if blink < 0.6:            # closed eyes: no pupil poking through the lid (fix: 'asleep' looked awake)
            pc = e + dvec * re * 0.55
            rg.ell(pc, (pr, pr * 1.1, pr * 0.8), DARK, 0.9, H=H, pivot=pv)
            rg.ell(pc + np.array([-0.22, 0.25, 0.38]) * re, (re * 0.14 * min(1.2, pup + 0.2),) * 3, WHITE, 0, H=H, pivot=pv, emit=True)
        a = brow * 0.45 * side
        n = (math.sin(a), math.cos(a), 0.0)
        k = 0.92 - 1.05 * blink - 0.15 * max(0, brow) - 0.12 * max(0, -brow)
        if blink > 0.85:
            k = -1.1               # fully closed lid
        rg.ell(e, (re * 1.07,) * 3, lid, 0.2, H=H, pivot=pv, clip=(n, k))
        if blink > 0.85:           # sleepy lash line
            rg.cap(e + np.array([-re * 0.6, -re * 0.05, re * 0.95]), e + np.array([re * 0.6, -re * 0.05, re * 0.95]), re * 0.07, DARK, 0.1, H=H, pivot=pv)
        if squint > 0.02:
            rg.ell(e, (re * 1.06,) * 3, lid, 0.2, H=H, pivot=pv, clip=((0, -1, 0), 0.95 - 0.75 * squint))
        bc = e + np.array([0, re * 1.0 + brow_h, re * 0.55])
        ang = brow * 0.42 * side
        dx = np.array([math.cos(ang), math.sin(ang), 0]) * re * 0.62
        rg.cap(bc - dx, bc + dx, re * 0.16, brow_col, 0.1, H=H, pivot=pv)


def _surf(x, y, surf):
    (sc, sr) = surf
    u = 1 - ((x - sc[0]) / sr[0]) ** 2 - ((y - sc[1]) / sr[1]) ** 2
    return sc[2] + sr[2] * math.sqrt(max(0.0, u))


def mouth_parts(rg, H, pv, c, w, open_, smile, inner=(120, 30, 46), line=DARK, depth=0.05, surf=None, teeth=True):
    c = np.asarray(c, float)
    if surf is not None:
        c = np.array([c[0], c[1], _surf(c[0], c[1], surf) - depth * 0.35])
    if open_ > 0.12:
        h = 0.02 + 0.13 * open_ * w
        rg.ell(c + np.array([0, -h * 0.4, 0]), (w * 0.2, h, depth), inner, 0.3, H=H, pivot=pv)
        rg.ell(c + np.array([0, -h * 1.05, depth * 0.35]), (w * 0.12, h * 0.42, depth * 0.7), (236, 120, 140), 0.3, H=H, pivot=pv)
        for s_ in ((-1, 1) if teeth else ()):
            rg.ell(c + np.array([s_ * w * 0.07, h * 0.45, depth * 0.55]), (w * 0.045, 0.035, 0.02), WHITE, 0.5, H=H, pivot=pv)
    else:
        pts = []
        for i in range(7):
            u = i / 6 * 2 - 1
            px, py = c[0] + u * w * 0.2, c[1] - smile * 0.06 * (1 - u * u) + smile * 0.03
            pz = (_surf(px, py, surf) + 0.004) if surf is not None else c[2] + depth * 0.6
            pts.append(np.array([px, py, pz]))
        for a, b in zip(pts[:-1], pts[1:]):
            rg.cap(a, b, 0.016, line, 0.1, H=H, pivot=pv)


def _arm_dir(ra, fw, s_):
    return np.array([s_ * math.sin(ra) * math.cos(fw), -math.cos(ra) * math.cos(fw), math.sin(fw)])


BASE = dict(x=0.0, y=0.0, z=0.0, yaw=0.0, lean=0.0, roll=0.0, squash=1.0, walk=0.0, walk_amp=0.0, sit=0.0,
            armL=(0.35, 0.0), armR=(0.35, 0.0), head_turn=0.0, head_roll=0.0, head_nod=0.0, look=(0.0, 0.0),
            blink=0.0, squint=0.0, brow=0.0, brow_h=0.0, eyes_big=1.0, pupil=1.0, mouth=0.0, mouth_w=1.0, smile=0.6, puff=0.0,
            belly=1.0, stretch=0.0, flap=0.0, acc=())

# ============================================================================ Pudding the hippo
HIP = (148, 140, 206)
HIP_B = (196, 186, 236)
HIP_P = (246, 170, 190)


def pudding(P):
    q = dict(BASE)
    q.update(P)
    sit = q['sit']
    rg = Rig((q['x'], q['y'], q['z']), q['yaw'], q['lean'], q['squash'], q['roll'], pivot_y=0.8)
    bel = q['belly']
    ph = q['walk']
    for s_ in (-1, 1):
        sw = math.sin(ph + (0 if s_ < 0 else math.pi)) * 0.18 * q['walk_amp']
        lift = max(0, math.sin(ph + (0 if s_ < 0 else math.pi))) * 0.12 * q['walk_amp']
        hip = (s_ * 0.27, 0.42, 0.0)
        foot = (s_ * 0.3, 0.11 + lift + 0.3 * sit, sw + 0.05 + 0.45 * sit)
        rg.cap(hip, foot, 0.15, HIP)
        rg.ell((foot[0], foot[1] - 0.03, foot[2] + 0.06), (0.17, 0.1 + 0.03 * sit, 0.21), HIP)
    rg.ell((0, 0.82, 0), (0.62 * bel, 0.6, 0.55 * bel), HIP, 0.3)
    rg.ell((0, 0.74, 0.16 * bel), (0.46 * bel, 0.44, 0.42 * bel), HIP_B, 0.3)
    rg.cap((0, 0.6, -0.5), (0, 0.5, -0.66), 0.05, HIP)
    for s_, (ra, fw) in ((-1, q['armL']), (1, q['armR'])):
        sh = np.array([s_ * 0.55 * bel, 1.06, 0.05])
        hand = sh + _arm_dir(ra, fw, s_) * 0.42
        rg.cap(sh, hand, 0.11, HIP)
        rg.ell(hand, (0.12, 0.12, 0.12), HIP, 0.3)
    Hh = rot_y(q['head_turn']) @ rot_z(q['head_roll']) @ rot_x(q['head_nod'])
    pv = (0, 1.32, 0.04)
    rg.ell((0, 0.2, 0), (0.5, 0.42, 0.46), HIP, 0.3, H=Hh, pivot=pv)
    pf = q['puff']
    rg.ell((0, 0.06, 0.36), (0.44 + 0.06 * pf, 0.3 + 0.03 * pf, 0.29), HIP_B, 0.35, H=Hh, pivot=pv)
    for s_ in (-1, 1):
        rg.ell((s_ * 0.13, 0.2, 0.62), (0.045, 0.035, 0.03), (90, 70, 110), 0.2, H=Hh, pivot=pv)
        rg.ell((s_ * 0.33, 0.0, 0.43), (0.09 + 0.05 * pf, 0.07 + 0.03 * pf, 0.06), HIP_P, 0.2, H=Hh, pivot=pv)
        rg.ell((s_ * 0.31, 0.56, -0.02), (0.085, 0.11, 0.06), HIP, 0.2, R=rot_z(-s_ * 0.3), H=Hh, pivot=pv)
        rg.ell((s_ * 0.31, 0.56, 0.02), (0.05, 0.07, 0.04), HIP_P, 0.2, R=rot_z(-s_ * 0.3), H=Hh, pivot=pv)
    face_parts(rg, Hh, pv, HIP, [(-0.19, 0.48, 0.27), (0.19, 0.48, 0.27)], 0.135, q)
    mouth_parts(rg, Hh, pv, (0, -0.09, 0.62), q['mouth_w'], q['mouth'], q['smile'], depth=0.07,
                surf=((0, 0.06, 0.36), (0.44 + 0.06 * pf, 0.3 + 0.03 * pf, 0.29)))
    acc = q['acc']
    if 'leaves' in acc:          # two big leaves stuck on the ears (ear plugs)
        for s_ in (-1, 1):
            rg.ell((s_ * 0.36, 0.56, 0.02), (0.05, 0.2, 0.15), (80, 170, 66), 0.3, R=rot_z(-s_ * 0.25), H=Hh, pivot=pv)
    if 'lily' in acc:            # a lily pad on the head
        rg.ell((0.05, 0.66, -0.05), (0.32, 0.03, 0.3), (70, 160, 70), 0.3, R=rot_z(0.15), H=Hh, pivot=pv)
        rg.ell((0.12, 0.7, 0.0), (0.06, 0.05, 0.06), (250, 170, 200), 0.3, H=Hh, pivot=pv)
    if 'dirt' in acc:            # mud on the nose
        for (dx, dy, r) in ((-0.12, 0.12, 0.08), (0.08, 0.05, 0.1), (0.18, 0.15, 0.06)):
            rg.ell((dx, dy, 0.6), (r, r * 0.8, 0.04), (120, 84, 56), 0.1, H=Hh, pivot=pv)
    if 'leaf' in acc:            # one leaf stuck on top of the head
        rg.ell((-0.05, 0.64, 0.0), (0.18, 0.03, 0.09), (90, 176, 70), 0.2, R=rot_y(0.5), H=Hh, pivot=pv)
    return rg.out


# ============================================================================ Hopper the frog
FRG = (108, 200, 70)
FRG_B = (214, 238, 150)


def hopper(P):
    q = dict(BASE)
    q.update(P)
    rg = Rig((q['x'], q['y'], q['z']), q['yaw'], q['lean'], q['squash'], q['roll'], pivot_y=0.28)
    st = q['stretch']
    for s_ in (-1, 1):
        k = (s_ * 0.27, 0.16 + 0.1 * st, 0.02 - 0.05 * st)
        rg.ell(k, (0.13, 0.12 - 0.03 * st, 0.17), FRG, 0.3)
        f = (s_ * (0.3 - 0.08 * st), 0.03 - 0.2 * st, 0.1 - 0.05 * st)
        rg.ell(f, (0.12, 0.04, 0.15), FRG, 0.3)
        ra, fw = q['armL'] if s_ < 0 else q['armR']
        sh = np.array([s_ * 0.2, 0.3, 0.12])
        hand = sh + _arm_dir(ra, fw, s_) * 0.2
        rg.cap(sh, hand, 0.045, FRG)
        rg.ell(hand, (0.06, 0.04, 0.06), FRG, 0.3)
    pf = q['puff']
    rg.ell((0, 0.28, 0), (0.3, 0.24, 0.27), FRG, 0.45)
    rg.ell((0, 0.22, 0.1), (0.22, 0.16, 0.2), FRG_B, 0.4)
    if pf > 0.05:                 # throat sac (ribbit!)
        rg.ell((0, 0.17, 0.22), (0.14 * pf, 0.12 * pf, 0.12 * pf), (236, 240, 170), 0.5)
    Hh = rot_y(q['head_turn']) @ rot_x(q['head_nod'])
    pv = (0, 0.3, 0.0)
    for s_ in (-1, 1):
        rg.ell((s_ * 0.13, 0.2, 0.08), (0.12, 0.12, 0.11), FRG, 0.45, H=Hh, pivot=pv)
    qq = dict(q)
    qq['brow_h'] = q['brow_h'] - 0.06
    face_parts(rg, Hh, pv, FRG, [(-0.13, 0.23, 0.12), (0.13, 0.23, 0.12)], 0.1, qq, brow_col=(50, 110, 40))
    for s_ in (-1, 1):
        rg.ell((s_ * 0.18, 0.02, 0.21), (0.05, 0.03, 0.02), (240, 150, 160), 0.1, H=Hh, pivot=pv)
    mouth_parts(rg, Hh, pv, (0, 0.0, 0.25), q['mouth_w'] * 0.95, q['mouth'] * 0.6, q['smile'], depth=0.07,
                surf=((0, -0.02, 0.0), (0.3, 0.24, 0.27)), teeth=False)
    return rg.out


# ============================================================================ Zuzu the bird
BRD = (90, 170, 236)
BRD_B = (255, 226, 120)


def zuzu(P):
    q = dict(BASE)
    q.update(P)
    rg = Rig((q['x'], q['y'], q['z']), q['yaw'], q['lean'], q['squash'], q['roll'], pivot_y=0.2)
    fl = q['flap']                 # wing angle -1..1
    for s_ in (-1, 1):
        rg.cap((s_ * 0.06, 0.02, 0.02), (s_ * 0.07, -0.08, 0.05), 0.015, (240, 150, 60))
        rg.ell((s_ * 0.07, -0.09, 0.08), (0.04, 0.015, 0.05), (240, 150, 60), 0.2)
        a = 0.3 + fl * 1.1
        rg.ell((s_ * 0.2, 0.22 + 0.06 * fl, -0.02), (0.18, 0.05, 0.11), BRD, 0.4, R=rot_z(s_ * a))
    rg.ell((0, 0.2, 0), (0.17, 0.18, 0.16), BRD, 0.5)
    rg.ell((0, 0.16, 0.06), (0.12, 0.12, 0.11), BRD_B, 0.4)
    rg.ell((0, 0.22, -0.18), (0.06, 0.03, 0.12), BRD, 0.4, R=rot_x(-0.5))
    rg.cap((0, 0.38, -0.02), (0.02, 0.45, -0.06), 0.02, BRD)      # head tuft
    Hh = rot_y(q['head_turn']) @ rot_x(q['head_nod'])
    pv = (0, 0.22, 0.0)
    face_parts(rg, Hh, pv, BRD, [(-0.07, 0.08, 0.12), (0.07, 0.08, 0.12)], 0.055, q)
    o = q['mouth']
    rg.ell((0, 0.0, 0.18), (0.05, 0.025 + 0.02 * o, 0.07), (250, 150, 50), 0.4, H=Hh, pivot=pv)
    if o > 0.2:
        rg.ell((0, -0.035 - 0.02 * o, 0.16), (0.04, 0.015, 0.05), (230, 120, 40), 0.4, H=Hh, pivot=pv)
    return rg.out


BUILDERS = dict(pudding=pudding, hopper=hopper, zuzu=zuzu)
# head height (m, above y) used by the camera and QA for framing
HEAD = dict(pudding=1.62, hopper=0.5, zuzu=0.25)
SIZE = dict(pudding=1.0, hopper=0.35, zuzu=0.25)       # body radius for shadows / framing
