"""LOCKED 3D cast (owner's rule: characters never change once made). Round clay-toy style, our own designs.

  pudding - Pudding the hippo (lavender, big belly, eyes on top of the head)
  hopper  - Hopper the frog (bright green, big eye bumps, wide mouth)
  zuzu    - Zuzu the bird (round sky-blue bird, orange beak, yellow belly)
  momo    - Momo the monkey (brown, heart-shaped peach face, big round ears, long curly tail)   [3D-002]
  tukki   - Tukki the toucan (black, white chest, HUGE orange beak with a red tip, blue eye patches)
  bubbles - Bubbles the elephant (blue-grey, giant pink-lined ears, long trunk: pose 'trunk' 0 hang .. 1 curled up)
  slo     - Slo the sloth (shaggy tan fur, dark eye stripes, long claws; pose 'hang' 1 = upside down by the feet)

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

    def cap(self, a, b, r, col, spec=0.2, H=None, pivot=(0, 0, 0), r2=None):
        sc = float(np.cbrt(abs(np.linalg.det(self.A))))
        self.out.append(Cap(self.pt(a, H, pivot), self.pt(b, H, pivot), r * sc, col, spec, r2=None if r2 is None else r2 * sc))


def face_parts(rg, H, pv, skin, eyes, re, q, brow_col=DARK, lid=None, iris=None, brow_w=1.0):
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
        pr = re * 0.5 * pup
        pc = e + dvec * re * (0.98 - 0.42 * pup)      # the pupil always pokes out of the white (small pupils too)
        if blink < 0.6 and iris is not None:       # coloured iris ring (3D-003+ characters)
            ri = re * 0.56 * min(1.15, 0.75 + 0.3 * pup)
            ic = e + dvec * re * (1.0 - 0.5 * ri / re)
            rg.ell(ic, (ri, ri * 1.08, ri * 0.55), iris, 0.6, R=_face_to(dvec), H=H, pivot=pv)
            pc = e + dvec * re * (1.0 - 0.3 * pr / re) + dvec * 0.004
        if blink < 0.6:            # closed eyes: no pupil poking through the lid (fix: 'asleep' looked awake)
            rg.ell(pc, (pr, pr * 1.1, pr), DARK, 0.9, H=H, pivot=pv)
            rg.ell(pc + np.array([-0.22, 0.25, 0.42]) * re, (re * 0.14 * min(1.2, pup + 0.2),) * 3, WHITE, 0, H=H, pivot=pv, emit=True)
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
        dx = np.array([math.cos(ang), math.sin(ang), 0]) * re * 0.62 * brow_w
        rg.cap(bc - dx, bc + dx, re * 0.16, brow_col, 0.1, H=H, pivot=pv)


def _face_to(d):
    """rotation whose local z axis points along d"""
    d = np.asarray(d, float) / np.linalg.norm(d)
    up = np.array([0, 1.0, 0]) if abs(d[1]) < 0.95 else np.array([1.0, 0, 0])
    x = np.cross(up, d)
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    return np.column_stack([x, y, d])


def _surf(x, y, surf):
    (sc, sr) = surf
    u = 1 - ((x - sc[0]) / sr[0]) ** 2 - ((y - sc[1]) / sr[1]) ** 2
    return sc[2] + sr[2] * math.sqrt(max(0.0, u))


LIPS = False      # set True in a story file (cast3d.LIPS = True) -> the 1st-generation cast gets lips around an open mouth too


def mouth_parts(rg, H, pv, c, w, open_, smile, inner=(120, 30, 46), line=DARK, depth=0.05, surf=None, teeth=True, lw=0.016,
                lip=None):
    """lip = lip colour (a darker shade of the muzzle) - only drawn when LIPS is on (old episodes stay unchanged)"""
    c = np.asarray(c, float)
    if surf is not None:
        c = np.array([c[0], c[1], _surf(c[0], c[1], surf) - depth * 0.35])
    if open_ > 0.12:
        h = 0.02 + 0.13 * open_ * w
        if LIPS:
            from .cast3d_b import lips
            lips(rg, H, pv, c, w * 0.2, h, depth, surf, lip or (170, 96, 96), None, r=0.018 + 0.012 * w)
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
            rg.cap(a, b, lw, line, 0.1, H=H, pivot=pv)


def _arm_dir(ra, fw, s_):
    return np.array([s_ * math.sin(ra) * math.cos(fw), -math.cos(ra) * math.cos(fw), math.sin(fw)])


BASE = dict(x=0.0, y=0.0, z=0.0, yaw=0.0, lean=0.0, roll=0.0, squash=1.0, walk=0.0, walk_amp=0.0, sit=0.0,
            armL=(0.35, 0.0), armR=(0.35, 0.0), head_turn=0.0, head_roll=0.0, head_nod=0.0, look=(0.0, 0.0),
            blink=0.0, squint=0.0, brow=0.0, brow_h=0.0, eyes_big=1.0, pupil=1.0, mouth=0.0, mouth_w=1.0, smile=0.6, puff=0.0,
            belly=1.0, stretch=0.0, flap=0.0, tail=0.0, trunk=0.0, hang=0.0, grip=0.35, mane=1.0, hue=0.0, acc=())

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


# ============================================================================ 3D-002: Momo the monkey
MON = (150, 96, 58)
MON_D = (120, 74, 44)
MON_F = (244, 204, 168)


def _hand_item(rg, hand, acc, side):
    from . import world3d as W3
    if ('banana' + side) in acc:
        for pr in W3.banana(rg.pt(hand + np.array([0, 0.13, 0.04])), rg.A @ rot_z(1.35 if side == 'R' else -1.35), 1.2):
            rg.out.append(pr)
    if ('peel' + side) in acc:
        for pr in W3.peel(rg.pt(hand + np.array([0, -0.02, 0.05])), rg.A, 1.0):
            rg.out.append(pr)


def momo(P):
    q = dict(BASE)
    q.update(P)
    rg = Rig((q['x'], q['y'], q['z']), q['yaw'], q['lean'], q['squash'], q['roll'], pivot_y=0.55)
    ph = q['walk']
    sit = q['sit']
    acc = q['acc']
    for s_ in (-1, 1):
        sw = math.sin(ph + (0 if s_ < 0 else math.pi)) * 0.16 * q['walk_amp']
        lift = max(0, math.sin(ph + (0 if s_ < 0 else math.pi))) * 0.1 * q['walk_amp']
        hip = (s_ * 0.13, 0.34, 0.0)
        foot = (s_ * 0.18, 0.07 + lift + 0.24 * sit, sw + 0.06 + 0.34 * sit)
        knee = ((hip[0] + foot[0]) / 2 + s_ * 0.05, (hip[1] + foot[1]) / 2 + 0.02, (hip[2] + foot[2]) / 2 + 0.06)
        rg.cap(hip, knee, 0.075, MON)
        rg.cap(knee, foot, 0.07, MON)
        rg.ell((foot[0], foot[1] - 0.025, foot[2] + 0.06), (0.09, 0.05, 0.14), MON_F, 0.25)
    # long curly tail (the monkey's signature)
    tw = q['tail']
    tp = [(0, 0.36, -0.2), (0, 0.3, -0.42), (0.02, 0.36, -0.62), (0.05, 0.56, -0.72), (0.08, 0.78, -0.68), (0.1, 0.9, -0.55),
          (0.09, 0.92, -0.44), (0.07, 0.84, -0.4), (0.05, 0.78, -0.46)]
    pts = []
    for i, p_ in enumerate(tp):
        u = i / (len(tp) - 1)
        pts.append(np.array(p_) + np.array([math.sin(tw) * 0.35 * u, 0, 0]))
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        rg.cap(a, b, 0.05 - 0.003 * i, MON, 0.2)
    rg.ell((0, 0.56, 0), (0.29, 0.3, 0.25), MON, 0.3)
    rg.ell((0, 0.52, 0.11), (0.21, 0.22, 0.17), MON_F, 0.3)
    for s_, (ra, fw) in ((-1, q['armL']), (1, q['armR'])):
        sh = np.array([s_ * 0.25, 0.76, 0.02])
        hand = sh + _arm_dir(ra, fw, s_) * 0.5
        el = sh + _arm_dir(ra, fw, s_) * 0.25 + np.array([0, 0, -0.02])
        rg.cap(sh, el, 0.065, MON)
        rg.cap(el, hand, 0.06, MON)
        rg.ell(hand, (0.085, 0.08, 0.085), MON_F, 0.3)
        _hand_item(rg, hand, acc, 'L' if s_ < 0 else 'R')
    Hh = rot_y(q['head_turn']) @ rot_z(q['head_roll']) @ rot_x(q['head_nod'])
    pv = (0, 0.84, 0.02)
    if q.get('hang', 0) > 0.01:          # hanging upside down: the head turns about its centre so the face stays upright
        Rh = rot_z(math.pi * q['hang'])
        hc = np.array([0, 1.16, 0.02])
        pv = tuple(hc + Rh @ (np.array(pv) - hc))
        Hh = Rh @ Hh
    rg.ell((0, 0.32, 0), (0.36, 0.33, 0.32), MON, 0.3, H=Hh, pivot=pv)
    for k, (dx, dz, a) in enumerate(((-0.06, 0.05, 0.3), (0.04, 0.0, -0.2), (0.0, -0.08, 0.1))):
        rg.ell((dx, 0.66, dz), (0.05, 0.11, 0.05), MON_D, 0.2, R=rot_z(a), H=Hh, pivot=pv)
    for s_ in (-1, 1):                    # big round ears
        rg.ell((s_ * 0.39, 0.33, -0.01), (0.07, 0.16, 0.15), MON, 0.25, H=Hh, pivot=pv)
        rg.ell((s_ * 0.425, 0.33, 0.02), (0.035, 0.11, 0.1), MON_F, 0.2, H=Hh, pivot=pv)
    # heart-shaped peach face: two eye discs + a muzzle
    for s_ in (-1, 1):
        rg.ell((s_ * 0.12, 0.39, 0.17), (0.15, 0.16, 0.15), MON_F, 0.25, H=Hh, pivot=pv)
    pf = q['puff']
    rg.ell((0, 0.18, 0.22), (0.22 + 0.05 * pf, 0.14 + 0.02 * pf, 0.15), MON_F, 0.3, H=Hh, pivot=pv)
    for s_ in (-1, 1):
        rg.ell((s_ * 0.04, 0.25, 0.355), (0.022, 0.016, 0.012), (110, 70, 50), 0.1, H=Hh, pivot=pv)
        rg.ell((s_ * 0.2, 0.22, 0.29), (0.05 + 0.03 * pf, 0.035 + 0.02 * pf, 0.03), (250, 160, 160), 0.1, H=Hh, pivot=pv)
    qq = dict(q)
    qq['brow_h'] = q['brow_h'] - 0.01
    face_parts(rg, Hh, pv, MON_F, [(-0.11, 0.43, 0.27), (0.11, 0.43, 0.27)], 0.085, qq, brow_col=MON_D, lid=MON_F)
    mouth_parts(rg, Hh, pv, (0, 0.15, 0.37), q['mouth_w'] * 0.85, q['mouth'] * 0.8, q['smile'], depth=0.06,
                surf=((0, 0.18, 0.22), (0.22 + 0.05 * pf, 0.14 + 0.02 * pf, 0.15)), teeth=False, lip=(214, 162, 128))
    if 'leaves' in acc:          # leaves stuck in the fur after the leaf pile
        for (dx, dy, dz, a, c) in ((-0.1, 0.66, 0.12, 0.4, (220, 150, 50)), (0.2, 0.55, 0.15, -0.6, (200, 100, 40)),
                                   (-0.28, 0.42, 0.1, 1.0, (232, 190, 70))):
            rg.ell((dx, dy, dz), (0.12, 0.02, 0.07), c, 0.2, R=rot_y(a) @ rot_x(-0.5), H=Hh, pivot=pv)
    if 'muddy' in acc:           # mud splats from Bubbles' spray
        for (dx, dy, r) in ((-0.22, 0.52, 0.06), (0.25, 0.3, 0.06), (0.2, 0.58, 0.05), (-0.27, 0.22, 0.05), (0.05, 0.63, 0.07)):
            u = 1 - (dx / 0.36) ** 2 - ((dy - 0.32) / 0.33) ** 2
            zz = 0.32 * math.sqrt(max(0.0, u))
            n_ = np.array([dx / 0.36 ** 2, (dy - 0.32) / 0.33 ** 2, zz / 0.32 ** 2])
            n_ /= np.linalg.norm(n_)
            ang_y = math.atan2(n_[0], n_[2])
            ang_x = -math.asin(max(-1, min(1, n_[1])))
            rg.ell((dx, dy, zz - 0.005), (r, r * 0.8, 0.02), (112, 78, 52), 0.5, R=rot_y(ang_y) @ rot_x(ang_x), H=Hh, pivot=pv)
        for (dx, dy) in ((-0.12, 0.6), (0.14, 0.45), (0.0, 0.3)):
            rg.ell((dx, dy, 0.24), (0.07, 0.06, 0.04), (120, 84, 56), 0.4)
    if 'peelhead' in acc:        # a banana peel on the head
        from . import world3d as W3
        for pr in W3.peel(rg.pt((0, 0.74, 0.02), Hh, pv), None, 1.5):
            rg.out.append(pr)
    return rg.out


# ============================================================================ 3D-002: Tukki the toucan
TUC = (40, 40, 52)
TUC_W = (250, 246, 230)
BEAK = (255, 160, 40)


def tukki(P):
    q = dict(BASE)
    q.update(P)
    rg = Rig((q['x'], q['y'], q['z']), q['yaw'], q['lean'], q['squash'], q['roll'], pivot_y=0.4)
    fl = q['flap']
    ph = q['walk']
    for s_ in (-1, 1):
        lift = max(0, math.sin(ph + (0 if s_ < 0 else math.pi))) * 0.06 * q['walk_amp']
        rg.cap((s_ * 0.09, 0.2, 0.0), (s_ * 0.1, 0.05 + lift, 0.03), 0.025, (90, 110, 200))
        rg.ell((s_ * 0.1, 0.03 + lift, 0.08), (0.06, 0.02, 0.08), (90, 110, 200), 0.2)
    rg.ell((0, 0.42, -0.04), (0.24, 0.27, 0.22), TUC, 0.45)
    rg.ell((0, 0.5, 0.1), (0.17, 0.17, 0.12), TUC_W, 0.35)
    rg.ell((0, 0.3, -0.36), (0.09, 0.03, 0.22), TUC, 0.4, R=rot_x(0.6))         # tail
    rg.ell((0, 0.2, -0.12), (0.1, 0.05, 0.08), (230, 60, 50), 0.3)               # red under-tail
    for s_ in (-1, 1):
        a = 0.25 + fl * 1.1
        rg.ell((s_ * 0.24, 0.46 + 0.06 * fl, -0.06), (0.24, 0.06, 0.15), TUC, 0.4, R=rot_z(s_ * a))
    Hh = rot_y(q['head_turn']) @ rot_z(q['head_roll']) @ rot_x(q['head_nod'])
    pv = (0, 0.72, 0.02)
    rg.ell((0, 0.06, 0), (0.2, 0.2, 0.19), TUC, 0.45, H=Hh, pivot=pv)
    rg.ell((0, -0.02, 0.1), (0.15, 0.12, 0.1), TUC_W, 0.35, H=Hh, pivot=pv)
    for s_ in (-1, 1):
        rg.ell((s_ * 0.1, 0.1, 0.12), (0.075, 0.08, 0.06), (90, 200, 240), 0.3, H=Hh, pivot=pv)
    face_parts(rg, Hh, pv, (90, 200, 240), [(-0.1, 0.11, 0.15), (0.1, 0.11, 0.15)], 0.06, q, brow_col=TUC_W)
    o = q['mouth']
    rg.ell((0, 0.04, 0.38), (0.085, 0.085, 0.27), BEAK, 0.55, R=rot_x(0.12), H=Hh, pivot=pv)
    rg.ell((0, 0.0, 0.61), (0.055, 0.06, 0.07), (240, 70, 50), 0.5, H=Hh, pivot=pv)
    rg.ell((0, 0.1, 0.24), (0.07, 0.035, 0.12), (255, 220, 70), 0.4, H=Hh, pivot=pv)
    rg.ell((0, -0.06 - 0.08 * o, 0.33), (0.07, 0.035, 0.22), (250, 140, 30), 0.5, R=rot_x(-0.5 * o), H=Hh, pivot=pv)
    if o > 0.2:
        rg.ell((0, -0.03 - 0.03 * o, 0.25), (0.05, 0.03 * o, 0.12), (150, 40, 50), 0.3, H=Hh, pivot=pv)
    if 'berry' in q['acc']:
        rg.ell((0, -0.02, 0.62), (0.05, 0.05, 0.05), (160, 40, 160), 0.6, H=Hh, pivot=pv)
    return rg.out


# ============================================================================ 3D-002: Bubbles the elephant
ELE = (150, 164, 196)
ELE_B = (184, 196, 222)
ELE_P = (240, 176, 196)


def bubbles(P):
    q = dict(BASE)
    q.update(P)
    rg = Rig((q['x'], q['y'], q['z']), q['yaw'], q['lean'], q['squash'], q['roll'], pivot_y=0.9)
    ph = q['walk']
    sit = q['sit']
    for s_ in (-1, 1):
        sw = math.sin(ph + (0 if s_ < 0 else math.pi)) * 0.16 * q['walk_amp']
        lift = max(0, math.sin(ph + (0 if s_ < 0 else math.pi))) * 0.1 * q['walk_amp']
        hip = (s_ * 0.3, 0.5, 0.0)
        foot = (s_ * 0.32, 0.16 + lift + 0.3 * sit, sw + 0.04 + 0.45 * sit)
        rg.cap(hip, foot, 0.19, ELE)
        rg.ell((foot[0], foot[1] - 0.06, foot[2] + 0.03), (0.21, 0.11, 0.22), ELE, 0.2)
        for k in (-1, 0, 1):
            rg.ell((foot[0] + k * 0.08, foot[1] - 0.06, foot[2] + 0.22), (0.04, 0.035, 0.025), (236, 230, 220), 0.3)
    rg.ell((0, 0.92, 0), (0.62, 0.62, 0.56), ELE, 0.3)
    rg.ell((0, 0.84, 0.18), (0.45, 0.45, 0.4), ELE_B, 0.3)
    rg.cap((0, 0.85, -0.52), (0, 0.55, -0.68), 0.035, ELE)
    rg.ell((0, 0.52, -0.69), (0.05, 0.08, 0.05), (90, 90, 110), 0.1)
    for s_, (ra, fw) in ((-1, q['armL']), (1, q['armR'])):
        sh = np.array([s_ * 0.55, 1.15, 0.05])
        hand = sh + _arm_dir(ra, fw, s_) * 0.42
        rg.cap(sh, hand, 0.13, ELE)
        rg.ell(hand, (0.14, 0.13, 0.14), ELE, 0.3)
    Hh = rot_y(q['head_turn']) @ rot_z(q['head_roll']) @ rot_x(q['head_nod'])
    pv = (0, 1.45, 0.08)
    rg.ell((0, 0.25, 0), (0.48, 0.45, 0.45), ELE, 0.3, H=Hh, pivot=pv)
    fl = q['flap']
    for s_ in (-1, 1):                         # giant floppy ears
        R = rot_y(s_ * (0.5 + 0.35 * fl)) @ rot_z(-s_ * 0.12)
        rg.ell((s_ * 0.55, 0.22, -0.08), (0.42, 0.46, 0.06), ELE, 0.2, R=R, H=Hh, pivot=pv)
        rg.ell((s_ * 0.56, 0.22, -0.04), (0.32, 0.36, 0.05), ELE_P, 0.2, R=R, H=Hh, pivot=pv)
    face_parts(rg, Hh, pv, ELE, [(-0.2, 0.36, 0.33), (0.2, 0.36, 0.33)], 0.12, q)
    for s_ in (-1, 1):
        rg.ell((s_ * 0.3, 0.12, 0.34), (0.08, 0.05, 0.04), ELE_P, 0.1, H=Hh, pivot=pv)
    # trunk: 9 segments, trunk 0 = hanging, 1 = curled up high, -0.5 = straight forward-down
    tr = q['trunk']
    p_ = np.array([0, 0.16, 0.4])
    d = np.array([0, -0.55, 0.85])
    d /= np.linalg.norm(d)
    pts = [p_]
    for k in range(10):
        ang = (-0.16 + 0.42 * tr) * (1 + 0.1 * k * max(0, tr))
        d = rot_x(-ang) @ d
        p_ = p_ + d * 0.1
        pts.append(p_)
    for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        rg.cap(a, b, 0.12 - 0.007 * k, ELE, 0.25, H=Hh, pivot=pv)
    rg.ell(pts[-1] + d * 0.02, (0.065, 0.065, 0.05), ELE_B, 0.2, R=np.eye(3), H=Hh, pivot=pv)
    mouth_parts(rg, Hh, pv, (0, 0.0, 0.36), q['mouth_w'] * 0.9, q['mouth'], q['smile'], depth=0.07,
                surf=((0, 0.25, 0), (0.48, 0.45, 0.45)), teeth=False)
    if 'bananaT' in q['acc']:
        from . import world3d as W3
        for pr in W3.banana(rg.pt(pts[-1] + np.array([0, -0.05, 0.05]), Hh, pv), rot_z(0.3), 1.0):
            rg.out.append(pr)
    if 'squash' in q['acc']:     # a yellow squash (looks like a banana from far away!)
        from . import world3d as W3
        for pr in W3.banana(rg.pt(pts[-1] + np.array([0, -0.06, 0.05]), Hh, pv), rot_z(0.3), 1.0, ripe=(240, 190, 50)):
            rg.out.append(pr)
    return rg.out


# ============================================================================ 3D-002: Slo the sloth
SLO = (176, 146, 108)
SLO_D = (120, 92, 66)
SLO_F = (238, 222, 190)


def slo(P):
    """hang = 1 -> hangs upside down by the feet (feet at the origin, head down); otherwise feet on the ground"""
    q = dict(BASE)
    q.update(P)
    rg = Rig((q['x'], q['y'], q['z']), q['yaw'], q['lean'], q['squash'], q['roll'] + math.pi * q['hang'], pivot_y=0.0)
    for s_ in (-1, 1):
        hip = (s_ * 0.13, 0.28, 0.0)
        foot = (s_ * 0.17, 0.04, 0.04)
        rg.cap(hip, foot, 0.075, SLO)
        for k in (-1, 0, 1):
            rg.cap(foot, (foot[0] + k * 0.035, foot[1] - 0.07, foot[2] + 0.05), 0.016, SLO_F, 0.2)
    rg.ell((0, 0.5, 0), (0.27, 0.36, 0.24), SLO, 0.15)
    for k in range(7):                        # shaggy fur tufts
        a = k * 0.9
        rg.ell((math.cos(a) * 0.22, 0.42 + 0.05 * (k % 3), math.sin(a) * 0.18), (0.08, 0.12, 0.06), SLO_D if k % 2 else SLO, 0.1)
    rg.ell((0, 0.5, 0.12), (0.18, 0.24, 0.13), (200, 176, 140), 0.15)
    for s_, (ra, fw) in ((-1, q['armL']), (1, q['armR'])):
        sh = np.array([s_ * 0.23, 0.74, 0.0])
        dv = _arm_dir(ra, fw, s_)
        hand = sh + dv * 0.62
        rg.cap(sh, hand, 0.06, SLO)
        for k in (-1, 0, 1):
            tip = hand + dv * 0.1 + np.array([k * 0.03, 0, 0.03])
            rg.cap(hand, tip, 0.016, SLO_F, 0.2)
        _hand_item(rg, hand, q['acc'], 'L' if s_ < 0 else 'R')
    Hh = rot_y(q['head_turn']) @ rot_z(q['head_roll'] + math.pi * q['hang']) @ rot_x(q['head_nod'])
    pv = (0, 1.03, 0.02)
    rg.ell((0, 0.0, 0), (0.27, 0.25, 0.25), SLO, 0.2, H=Hh, pivot=pv)
    pf = q['puff']
    rg.ell((0, -0.03, 0.13), (0.23 + 0.06 * pf, 0.18, 0.16 + 0.02 * pf), SLO_F, 0.25, H=Hh, pivot=pv)
    for s_ in (-1, 1):                        # the dark eye stripes
        rg.ell((s_ * 0.11, 0.0, 0.235), (0.1, 0.055, 0.04), (110, 80, 58), 0.15, R=rot_z(s_ * 0.35), H=Hh, pivot=pv)
        if pf > 0.05:
            rg.ell((s_ * 0.16, -0.12, 0.22), (0.07 * pf, 0.06 * pf, 0.05 * pf), SLO_F, 0.3, H=Hh, pivot=pv)
    face_parts(rg, Hh, pv, (110, 80, 58), [(-0.105, 0.01, 0.25), (0.105, 0.01, 0.25)], 0.06, q, brow_col=SLO_D)
    rg.ell((0, -0.08, 0.31), (0.05, 0.035, 0.03), (60, 44, 36), 0.4, H=Hh, pivot=pv)
    mouth_parts(rg, Hh, pv, (0, -0.14, 0.28), q['mouth_w'] * 0.75, q['mouth'], q['smile'], depth=0.05,
                surf=((0, -0.03, 0.13), (0.23 + 0.06 * pf, 0.18, 0.16 + 0.02 * pf)), teeth=False)
    if 'leaves' in q['acc']:     # camouflage on the head too: only the eyes peek out between the leaves
        for (dx, dy, dz, a) in ((-0.17, 0.2, 0.2, 0.5), (0.17, 0.21, 0.2, -0.5), (0.0, 0.27, 0.12, 0.0), (0.0, -0.17, 0.3, 0.1),
                                (-0.2, -0.12, 0.26, -0.6), (0.2, -0.12, 0.26, 0.6)):
            rg.ell((dx, dy, dz), (0.2, 0.1, 0.03), (86, 172, 70) if dx <= 0 else (74, 156, 64), 0.2, R=rot_z(a), H=Hh, pivot=pv)
    if 'leaves' in q['acc']:     # camouflage: big leaves in front of the body, the face just peeking out
        for (dx, dy, dz, a) in ((-0.15, 0.55, 0.3, 0.6), (0.15, 0.5, 0.3, -0.5), (0.0, 0.32, 0.3, 0.1), (-0.25, 0.75, 0.22, 1.1),
                                (0.26, 0.78, 0.22, -1.0), (0.0, 0.7, 0.32, 0.0)):
            rg.ell((dx, dy, dz), (0.22, 0.13, 0.03), (80, 164, 66) if a > 0 else (96, 182, 78), 0.2, R=rot_z(a))
    return rg.out


BUILDERS = dict(pudding=pudding, hopper=hopper, zuzu=zuzu, momo=momo, tukki=tukki, bubbles=bubbles, slo=slo)
# head height (m, above y) used by the camera and QA for framing
HEAD = dict(benny=1.2, ember=1.25, digby=1.0, pudding=1.62, hopper=0.5, zuzu=0.25, momo=1.2, tukki=0.82, bubbles=1.75, slo=1.15)
HANG_HEAD = dict(slo=-1.03, momo=-0.06, benny=-0.06)      # head centre relative to y when hanging upside down
SIZE = dict(benny=0.5, ember=0.5, digby=0.55, pudding=1.0, hopper=0.35, zuzu=0.25, momo=0.5, tukki=0.4, bubbles=1.0, slo=0.42)       # body radius for shadows / framing


from .cast3d_b import benny, ember, digby   # noqa: E402  (3D-003 generation: hands, teeth, irises, sharp shapes)
BUILDERS.update(benny=benny, ember=ember, digby=digby)

from .cast3d_c import dune, pebble, bruno   # noqa: E402  (3D-004: camel, penguin, polar bear)
BUILDERS.update(dune=dune, pebble=pebble, bruno=bruno)
HEAD.update(dune=1.6, pebble=0.63, bruno=1.43)
SIZE.update(dune=0.5, pebble=0.3, bruno=0.68)
SIT_DROP = dict(dune=0.2, pebble=0.06, bruno=0.2)      # how far the head drops when sitting (3D-004+ cast)

from .cast3d_d import rocco, billy, kami, woolly, tiko   # noqa: E402  (3D-005: lion, goat, chameleon, sheep, chick)
BUILDERS.update(rocco=rocco, billy=billy, kami=kami, woolly=woolly, tiko=tiko)
HEAD.update(rocco=1.45, billy=1.27, kami=0.72, woolly=1.15, tiko=0.3)
SIZE.update(rocco=0.6, billy=0.42, kami=0.3, woolly=0.5, tiko=0.16)
SIT_DROP.update(rocco=0.2, billy=0.18, kami=0.1, woolly=0.15)
