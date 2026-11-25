

# ============================================================== shared acting helpers
def place(c, fr, x, y, yaw_deg, z=0.0, pitch=None, roll=0.0, sc=None):
    """key a character's root: stands ON the ground (ground_h) and tilts with the slope along its facing"""
    g = ground_h(x, y) if 'ground_h' in globals() else 0.0
    if pitch is None:
        fx, fy = math.sin(math.radians(yaw_deg)), -math.cos(math.radians(yaw_deg))
        if 'ground_h' in globals():
            dh = ground_h(x + fx * 0.6, y + fy * 0.6) - ground_h(x - fx * 0.6, y - fy * 0.6)
            pitch = -math.atan2(dh, 1.2)
        else:
            pitch = 0.0
    obj_key(c['rig'].arm, fr, loc=(x, y, g + z), rot=(pitch, roll, math.radians(yaw_deg)), scale=sc)


def breathe(c, f0, f1, amp=0.025, per=2.6):
    r = c['rig']
    for fr in range(f0, f1, 8):
        u = math.sin((fr / FPS) * 2 * math.pi / per)
        r.scale('chest', fr, (1 + amp * u, 1 + amp * u, 1 + amp * 0.5 * u))


def overlap(c, f0, f1, bones, amp=0.12, freq=1.3, lag=0.25):
    """secondary motion: parts keep swinging after the body moves (hump, tail, ears)"""
    r = c['rig']
    for fr in range(f0, f1, 3):
        t = fr / FPS
        for i, b in enumerate(bones):
            r.rot(b, fr, fwd=amp * math.sin(2 * math.pi * freq * (t - lag * i)), side=amp * 0.6 * math.sin(2 * math.pi * freq * 0.7 * (t - lag * i)))


def auto_blinks(face, t0, t1, every=3.3, skip=()):
    t = t0 + 0.7
    while t < t1:
        if not any(a <= t <= b for a, b in skip):
            face.blink(F(t))
        t += every + 0.6 * math.sin(t * 3.1)



def peb_flips(fr, out, fwd=0.0, tip=0.0):
    r = P['rig']
    for s in 'LR':
        sg = 1 if s == 'L' else -1
        r.rot('flip' + s, fr, fwd=fwd, side=sg * out)
        r.rot('flip2' + s, fr, side=sg * tip)


def peb_waddle(f0, f1, p0, p1, yaw):
    r = P['rig']
    for fr in range(f0, f1 + 1, 2):
        u = (fr - f0) / max(1, f1 - f0)
        ph = (fr - f0) / FPS * 2 * math.pi * 2.2
        place(P, fr, p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, yaw, 0.03 * abs(math.sin(ph)))
        r.rot('root', fr, side=0.14 * math.sin(ph))
        r.rot('head', fr, side=-0.1 * math.sin(ph))
        for s, off in (('L', 0.0), ('R', math.pi)):
            r.rot('leg' + s, fr, fwd=0.35 * math.sin(ph + off))
        peb_flips(fr, 0.3 + 0.15 * math.sin(ph), 0.0, 0.2)



# ============================================================== DUNE on four legs
def dune_walk(f0, f1, p0, p1, yaw, shiver=False, speed=1.25, stride=1.0, bob=1.0):
    r = D['rig']
    for fr in range(f0, f1 + 1, 2):
        u = (fr - f0) / max(1, f1 - f0)
        ph = (fr - f0) / FPS * 2 * math.pi * speed
        place(D, fr, p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, yaw, 0.018 * bob * abs(math.sin(2 * ph)))
        for leg, s, off in (('f', 'L', 0.0), ('h', 'R', 0.0), ('f', 'R', math.pi), ('h', 'L', math.pi)):   # diagonal gait
            a = math.sin(ph + off)
            lift = max(0.0, -math.cos(ph + off))
            if leg == 'f':
                r.rot('fleg' + s, fr, fwd=(0.3 * a + 0.12 * lift) * stride)
                r.rot('fshin' + s, fr, fwd=-0.95 * lift)
                r.rot('ffoot' + s, fr, fwd=0.45 * lift)
            else:
                r.rot('hleg' + s, fr, fwd=(0.28 * a + 0.15 * lift) * stride)
                r.rot('hshin' + s, fr, fwd=-0.8 * lift)
                r.rot('hfoot' + s, fr, fwd=0.35 * lift)
        r.rot('root', fr, twist=0.04 * math.sin(ph))
        r.rot('neck0', fr, fwd=0.06 * math.sin(2 * ph))
        r.rot('neck2', fr, fwd=-0.05 * math.sin(2 * ph - 0.5))
        r.rot('head', fr, fwd=-0.05 * math.sin(2 * ph - 1.0), side=0.05 * math.sin(ph))
        r.rot('hump', fr, fwd=0.09 * math.sin(2 * ph - 0.8), side=0.07 * math.sin(ph - 0.8))       # humps wobble behind
        r.rot('hump2', fr, fwd=0.09 * math.sin(2 * ph - 1.3), side=0.07 * math.sin(ph - 1.3))
        r.rot('tail1', fr, fwd=0.2 * math.sin(2 * ph - 1.2), side=0.3 * math.sin(ph - 1.2))
        if shiver:
            r.rot('chest', fr, side=0.02 * math.sin(fr * 2.9))


def dune_legs(fr, fl=0.0, fs=0.0, ff=0.0, hl=0.0, hs=0.0, hf=0.0):
    r = D['rig']
    for s in 'LR':
        r.rot('fleg' + s, fr, fwd=fl)
        r.rot('fshin' + s, fr, fwd=fs)
        r.rot('ffoot' + s, fr, fwd=ff)
        r.rot('hleg' + s, fr, fwd=hl)
        r.rot('hshin' + s, fr, fwd=hs)
        r.rot('hfoot' + s, fr, fwd=hf)


def dune_body(fr, x, y, yaw, z=0.0, pitch=0.0, sc=None):
    g = ground_h(x, y) if 'ground_h' in globals() else 0.0
    obj_key(D['rig'].arm, fr, loc=(x, y, g + z), rot=(pitch, 0, math.radians(yaw)), scale=sc)

