"""Jungle Zone Blender - FABLE CAST part: Leo the lion + Pip the mouse (for famous-fable episodes, e.g. The Lion and the Mouse).
Built by the PLAYBOOK recipe (ARTIST_HANDBOOK 6.2): skin body from jz_shapes joints, face parts on the head bone, eyes that
leave room for a FACE, a jaw with separate teeth + tongue + mouth inside (moderate opening), fur only where it belongs,
real fingers and toes. Leo follows the owner's lion reference: chubby, big belly, mane = shaggy ring around face + neck,
small round ears on top, brown belt, tail tuft."""

M.update(
    lion=mat('lion', (222, 158, 66), 0.62, sss=0.06, sheen=0.6, bump=0.1),
    lion_l=mat('lion_light', (246, 220, 164), 0.6, sss=0.08, sheen=0.5, bump=0.06),
    lion_d=mat('lion_dark', (150, 90, 40), 0.6, sheen=0.4, bump=0.08),
    mane=mat('mane', (176, 86, 34), 0.7, sheen=0.7, bump=0.2),
    belt=mat('belt_leather', (98, 58, 32), 0.55, coat=0.2, bump=0.25, bump_scale=120),
    gold=mat('buckle_gold', (238, 192, 72), 0.25, coat=0.8, spec=0.8),
    pad=mat('paw_pad', (176, 104, 96), 0.5, sss=0.2),
    iris_l=mat('iris_lion', (150, 96, 30), 0.25, coat=1.0),
    mouse=mat('mouse', (152, 142, 138), 0.6, sss=0.05, sheen=0.6, bump=0.06),
    mouse_l=mat('mouse_light', (238, 228, 216), 0.6, sss=0.08, sheen=0.4, bump=0.04),
    mouse_d=mat('mouse_dark', (92, 82, 80), 0.55, sheen=0.4),
    pink=mat('mouse_pink', (244, 160, 172), 0.45, sss=0.3),
    iris_m=mat('iris_mouse', (84, 52, 30), 0.25, coat=1.0),
)
HM.update(lion=hair_mat('fur_lion', (196, 134, 56), (236, 186, 108)),
          lion_l=hair_mat('fur_lion_l', (230, 200, 150), (250, 232, 196)),
          mane=hair_mat('fur_mane', (128, 56, 22), (214, 120, 52)),
          mouse=hair_mat('fur_mouse', (128, 120, 118), (184, 176, 172)))


def _paw(r, name, c, x, bone, m_palm, m_fing, size, n=4):
    """a hand with real separate fingers + a thumb (arms hang down: fingers point down/forward)"""
    c = Vector(c)
    r.attach(ball(name + '_palm', tuple(c), (size, size * 0.9, size * 1.05), m_palm, seg=20), bone)
    for k in range(n):
        u = k - (n - 1) / 2.0
        p = c + Vector((u * size * 0.46, -size * 0.45, -size * 0.85))
        r.attach(ball('%s_f%d' % (name, k), tuple(p), (size * 0.27, size * 0.3, size * 0.42), m_fing, seg=14), bone)
    p = c + Vector((-x * size * 0.85, -size * 0.55, -size * 0.2))
    r.attach(ball(name + '_thumb', tuple(p), (size * 0.28, size * 0.3, size * 0.4), m_fing, rot=(0, x * 0.5, 0), seg=14), bone)


def _foot(r, name, c, bone, m, size, toe_m=None, n=3):
    c = Vector(c)
    r.attach(ball(name, tuple(c), (size, size * 1.35, size * 0.55), m, seg=20), bone)
    for k in range(n):
        u = k - (n - 1) / 2.0
        p = c + Vector((u * size * 0.6, -size * 1.25, -size * 0.05))
        r.attach(ball('%s_t%d' % (name, k), tuple(p), (size * 0.34, size * 0.36, size * 0.34), toe_m or m, seg=12), bone)


# ============================================================== LEO the lion
def build_leo():
    J, B, FUR = jz_shapes.leo()
    r = Rig('leo', J, B, M['lion'], 'pelvis')
    r.paint('furlen', FUR, 0.5)
    add_fur(r.body, HM['lion'], 0.014, 26000, 10, clump=0.35, rough=0.004, seed=21, lie=0.7, vg_len='furlen', radius=0.0018)
    hc = Vector(J['headc'][0])
    H = lambda dx, dy, dz: (hc.x + dx, hc.y + dy, hc.z + dz)
    head = []
    skull = fur_ball('leo_skull', H(0, 0.0, 0.08), (0.2, 0.18, 0.19), M['lion'], seg=36)
    head.append(skull)
    puffs = []
    for s in (-1, 1):
        pf = fur_ball('leo_puff%d' % s, H(s * 0.062, -0.165, 0.005), (0.075, 0.065, 0.06), M['lion_l'], seg=24)
        puffs.append(pf)
        head.append(pf)
        for k in range(3):                                   # whisker dots
            head.append(ball('leo_wd%d%d' % (s, k), H(s * (0.045 + 0.022 * k), -0.226 + 0.008 * k, 0.02 - 0.012 * (k % 2)),
                             (0.0055, 0.004, 0.0055), M['dark'], seg=8, sub=0))
    head.append(ball('leo_chin', H(0, -0.12, -0.085), (0.07, 0.06, 0.045), M['lion_l'], seg=20))
    head.append(ball('leo_nose', H(0, -0.215, 0.045), (0.047, 0.03, 0.03), M['nose'], rot=(0.25, 0, 0), seg=20))
    head.append(ball('leo_nose_sh', H(0.014, -0.238, 0.056), (0.012, 0.005, 0.007), M['shine'], seg=8, sub=0))
    head.append(ball('leo_mouth_in', H(0, -0.16, -0.055), (0.06, 0.045, 0.03), M['mouth'], seg=16))
    for k in range(4):                                       # separate upper teeth with gaps + two small fangs
        head.append(ball('leo_tooth_u%d' % k, H(-0.027 + 0.018 * k, -0.196, -0.048), (0.0075, 0.0055, 0.012), M['teeth'], seg=10))
    for s in (-1, 1):
        head.append(cone('leo_fang_u%d' % s, H(s * 0.045, -0.19, -0.05), 0.008, 0.026, M['teeth'], rot=(math.pi, 0, 0)))
    # the MANE: a shaggy ring around the face (two layers) - never piled on top of the head
    mane = []
    for layer, (n, R, Rz, y, sz) in enumerate(((14, 0.205, 0.215, 0.035, 0.095), (18, 0.27, 0.27, 0.075, 0.085))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * layer) / n
            if layer == 0 and math.sin(a) > 0.86:              # leave the top of the head free for the little ears
                continue
            p = H(R * math.cos(a), y, 0.06 + Rz * math.sin(a))
            mb = fur_ball('leo_mane%d_%d' % (layer, i), p, (sz, sz * 0.8, sz * 1.1), M['mane'], rot=(0, -a, 0), seg=20)
            mane.append(mb)
            head.append(mb)
    for o in head:
        r.attach(o, 'head')
    neck_mane = []
    for i in range(12):                                      # the mane goes on round the neck
        a = 2 * math.pi * i / 12
        p = (0.16 * math.cos(a), 0.15 * math.sin(a) + 0.02, 1.0 + 0.02 * math.sin(3 * a))
        nb = fur_ball('leo_nmane%d' % i, p, (0.085, 0.085, 0.09), M['mane'], seg=18)
        neck_mane.append(nb)
        r.attach(nb, 'neck')
    add_fur(skull, HM['lion'], 0.012, 2500, 8, clump=0.3, rough=0.003, seed=22, lie=0.75, radius=0.0016)
    for pf in puffs:
        add_fur(pf, HM['lion_l'], 0.01, 900, 8, clump=0.2, rough=0.002, seed=23, lie=0.6, radius=0.0014)
    for i, mb in enumerate(mane + neck_mane):
        add_fur(mb, HM['mane'], 0.075, 420, 14, clump=0.6, rough=0.02, seed=30 + i, lie=0.4, radius=0.0024, kink=0.006)
    jaw = r.pivot('leo_jaw', H(0, -0.1, -0.035), 'head')
    ball('leo_jaw_m', (0, -0.055, -0.03), (0.07, 0.07, 0.032), M['lion_l'], jaw, seg=18)
    ball('leo_tongue', (0, -0.06, 0.0), (0.042, 0.05, 0.016), M['tongue'], jaw, seg=18)
    for k in range(4):
        ball('leo_tooth_l%d' % k, (-0.025 + 0.0165 * k, -0.098, -0.008), (0.0068, 0.005, 0.01), M['teeth'], jaw, seg=10)
    ears = []
    for s in (-1, 1):
        ep = r.pivot('leo_ear%d' % s, H(s * 0.11, -0.01, 0.245), 'head')
        ball('leo_ear_m%d' % s, (0, 0, 0), (0.052, 0.028, 0.05), M['lion'], ep, seg=18)
        ball('leo_ear_in%d' % s, (0, -0.016, -0.004), (0.033, 0.012, 0.032), M['pad'], ep, seg=14)
        ears.append(ep)
    eyes = [make_eye(r, 'leo_eye%d' % i, H(s * 0.075, -0.14, 0.1), 0.058, M['iris_l'], M['lion']) for i, s in enumerate((-1, 1))]
    brows = [make_brow(r, 'leo_brow%d' % i, H(s * 0.077, -0.172, 0.178), 0.085, 0.015, M['lion_d'], s) for i, s in enumerate((-1, 1))]
    # belly patch + belt with a gold buckle
    r.attach(ball('leo_bellyp', (0, -0.27, 0.68), (0.24, 0.12, 0.25), M['lion_l'], seg=28), 'root')
    r.attach(ring('leo_belt', (0, -0.025, 0.555), 0.292, 0.026, M['belt'], sz=1.3), 'root')
    r.attach(ball('leo_buckle', (0, -0.322, 0.555), (0.062, 0.02, 0.046), M['gold'], seg=16), 'root')
    for s, x in (('L', 1), ('R', -1)):
        _paw(r, 'leo_hand' + s, (x * 0.42, -0.095, 0.5), x, 'hand' + s, M['lion'], M['lion_l'], 0.066)
        _foot(r, 'leo_foot' + s, (x * 0.16, -0.11, 0.045), 'foot' + s, M['lion'], 0.085, M['lion_l'])
    tt = fur_ball('leo_tailtuft', (0, 0.665, 0.73), (0.05, 0.05, 0.075), M['mane'])
    r.attach(tt, 'tail4')
    add_fur(tt, HM['mane'], 0.07, 500, 14, clump=0.6, rough=0.015, seed=60, lie=0.3, radius=0.0024)
    bpy.context.view_layer.update()
    r.calibrate()
    face = Face(r, eyes, brows, jaw, 0.4, brow_amp=0.032)
    return dict(rig=r, face=face, ears=ears)


# ============================================================== PIP the mouse
def build_pip():
    J, B, _ = jz_shapes.pip()
    r = Rig('pip', J, B, M['mouse'], 'pelvis')
    add_fur(r.body, HM['mouse'], 0.006, 9000, 8, clump=0.25, rough=0.002, seed=70, lie=0.75, radius=0.0011)
    hc = Vector(J['headc'][0])
    H = lambda dx, dy, dz: (hc.x + dx, hc.y + dy, hc.z + dz)
    head = []
    skull = fur_ball('pip_skull', H(0, 0.0, 0.05), (0.085, 0.08, 0.08), M['mouse'], seg=32)
    head.append(skull)
    snout = fur_ball('pip_snout', H(0, -0.08, 0.02), (0.048, 0.07, 0.042), M['mouse_l'], seg=24)
    head.append(snout)
    head.append(ball('pip_snout_tip', H(0, -0.14, 0.025), (0.025, 0.025, 0.022), M['mouse_l'], seg=16))
    head.append(ball('pip_nose', H(0, -0.163, 0.032), (0.015, 0.013, 0.013), M['pink'], seg=14))
    head.append(ball('pip_nose_sh', H(0.004, -0.175, 0.038), (0.004, 0.002, 0.003), M['shine'], seg=6, sub=0))
    for s in (-1, 1):
        head.append(ball('pip_cheek%d' % s, H(s * 0.04, -0.09, -0.002), (0.03, 0.03, 0.026), M['mouse_l'], seg=14))
        head.append(ball('pip_blush%d' % s, H(s * 0.05, -0.098, 0.012), (0.012, 0.004, 0.008), M['cheek'], seg=10))
        for k in range(3):                                   # whiskers
            tube('pip_wh%d%d' % (s, k), H(s * 0.03, -0.125, 0.018), H(s * 0.115, -0.13 + 0.01 * k, 0.03 + (k - 1) * 0.018),
                 0.0013, 0.0005, M['dark'], sub=0, verts=5)
            head.append(bpy.data.objects['pip_wh%d%d' % (s, k)])
            head.append(bpy.data.objects['pip_wh%d%d_c1' % (s, k)])
    head.append(ball('pip_mouth_in', H(0, -0.112, -0.012), (0.024, 0.02, 0.013), M['mouth'], seg=12))
    for s in (-1, 1):                                        # two big buck teeth (separate, with a gap)
        head.append(ball('pip_buck%d' % s, H(s * 0.0068, -0.136, -0.003), (0.0062, 0.004, 0.011), M['teeth'], seg=10))
    for o in head:
        r.attach(o, 'head')
    add_fur(skull, HM['mouse'], 0.005, 1500, 6, clump=0.2, rough=0.001, seed=71, lie=0.8, radius=0.001)
    jaw = r.pivot('pip_jaw', H(0, -0.08, -0.014), 'head')
    ball('pip_jaw_m', (0, -0.034, -0.01), (0.03, 0.04, 0.014), M['mouse_l'], jaw, seg=14)
    ball('pip_tongue', (0, -0.036, 0.002), (0.017, 0.024, 0.006), M['tongue'], jaw, seg=12)
    for s in (-1, 1):
        ball('pip_tooth_l%d' % s, (s * 0.0055, -0.06, 0.001), (0.0045, 0.0035, 0.006), M['teeth'], jaw, seg=8)
    ears = []
    for s in (-1, 1):
        ep = r.pivot('pip_ear%d' % s, H(s * 0.075, 0.012, 0.105), 'head')
        ball('pip_ear_m%d' % s, (0, 0, 0), (0.058, 0.012, 0.056), M['mouse'], ep, rot=(0, s * 0.35, 0), seg=24)
        ball('pip_ear_in%d' % s, (0, -0.007, -0.002), (0.043, 0.006, 0.041), M['pink'], ep, rot=(0, s * 0.35, 0), seg=20)
        ears.append(ep)
    eyes = [make_eye(r, 'pip_eye%d' % i, H(s * 0.037, -0.06, 0.068), 0.029, M['iris_m'], M['mouse']) for i, s in enumerate((-1, 1))]
    brows = [make_brow(r, 'pip_brow%d' % i, H(s * 0.036, -0.08, 0.108), 0.034, 0.0065, M['mouse_d'], s) for i, s in enumerate((-1, 1))]
    r.attach(ball('pip_bellyp', (0, -0.075, 0.17), (0.066, 0.04, 0.075), M['mouse_l'], seg=20), 'root')
    for s, x in (('L', 1), ('R', -1)):
        _paw(r, 'pip_hand' + s, (x * 0.121, -0.052, 0.132), x, 'hand' + s, M['pink'], M['pink'], 0.015)
        _foot(r, 'pip_foot' + s, (x * 0.055, -0.05, 0.012), 'foot' + s, M['pink'], 0.022, n=4)
    bpy.context.view_layer.update()
    r.calibrate()
    face = Face(r, eyes, brows, jaw, 0.36, brow_amp=0.014)
    return dict(rig=r, face=face, ears=ears)


# design sheet line-up (used only by design_tail): key, build fn, body centre z, turnaround dist, close-up dist, head offset
DESIGN_CAST = [('leo', build_leo, 0.75, 4.2, 1.8, (0, -0.06, 0.08)),
               ('pip', build_pip, 0.2, 1.35, 0.65, (0, -0.03, 0.05))]
