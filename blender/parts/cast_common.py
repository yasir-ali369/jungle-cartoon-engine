"""Jungle Zone Blender - COMMON CAST part (owner 2026-12-04): Momo the monkey, Benny the rabbit, Gappu the elephant,
Tiko the turtle, Rusty the fox (+ Leo the lion / Pip the mouse from cast_fables).
Owner's brief: FUNNY style, every animal clearly itself, standing on 2 legs, 2 arms used as hands (fingers where the
animal allows), relevant details only. Built by the PLAYBOOK (ARTIST_HANDBOOK 6.2): toon biped body (jz_shapes.toon),
big readable head, eyes that leave room for a FACE, mouth = jaw pivot + separate teeth + tongue + dark inside
(moderate opening), fur only where the animal has fur."""

M.update(
    monkey=mat('monkey', (122, 76, 42), 0.62, sss=0.05, sheen=0.6, bump=0.08),
    monkey_skin=mat('monkey_skin', (236, 194, 150), 0.55, sss=0.18, bump=0.05),
    monkey_d=mat('monkey_dark', (70, 42, 24), 0.55),
    rabbit=mat('rabbit', (242, 236, 224), 0.6, sss=0.08, sheen=0.6, bump=0.05),
    rabbit_pink=mat('rabbit_pink', (246, 170, 182), 0.45, sss=0.3),
    rabbit_d=mat('rabbit_dark', (150, 136, 126), 0.55),
    eleph=mat('elephant', (150, 160, 176), 0.6, sss=0.06, bump=0.35, bump_scale=70),
    eleph_l=mat('elephant_light', (196, 202, 214), 0.6, sss=0.05, bump=0.2),
    eleph_pink=mat('elephant_pink', (232, 168, 176), 0.5, sss=0.2),
    tusk=mat('tusk', (250, 244, 226), 0.3, coat=0.4),
    turtle=mat('turtle', (118, 184, 88), 0.5, sss=0.12, bump=0.12, bump_scale=120),
    turtle_belly=mat('turtle_belly', (244, 222, 140), 0.55, sss=0.06, bump=0.1),
    fox=mat('fox', (230, 112, 40), 0.6, sss=0.05, sheen=0.6, bump=0.06),
    fox_w=mat('fox_white', (250, 244, 234), 0.6, sheen=0.5, bump=0.05),
    fox_d=mat('fox_dark', (64, 40, 30), 0.55, sheen=0.4),
    iris_br=mat('iris_brown', (110, 66, 30), 0.25, coat=1.0),
    iris_bl=mat('iris_blue', (60, 120, 190), 0.25, coat=1.0),
    iris_am=mat('iris_amber', (210, 140, 30), 0.25, coat=1.0),
    iris_gr=mat('iris_green', (70, 140, 60), 0.25, coat=1.0),
)
HM.update(monkey=hair_mat('fur_monkey', (84, 50, 26), (150, 96, 56)),
          rabbit=hair_mat('fur_rabbit', (214, 206, 194), (252, 250, 244)),
          fox=hair_mat('fur_fox', (176, 74, 22), (246, 140, 60)),
          fox_w=hair_mat('fur_fox_w', (222, 214, 204), (255, 252, 246)))


def shell_mat():
    """turtle shell: plates from a Voronoi pattern, darker grooves between the plates, light rim on each plate"""
    m = bpy.data.materials.get('turtle_shell')
    if m:
        return m
    m = mat('turtle_shell', (96, 138, 62), 0.45, coat=0.35)
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    vo = nt.nodes.new('ShaderNodeTexVoronoi')
    if hasattr(vo, 'feature'):
        vo.feature = 'DISTANCE_TO_EDGE'
    vo.inputs['Scale'].default_value = 3.2
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    e0, e1 = ramp.color_ramp.elements
    e0.position, e0.color = 0.0, (0.05, 0.09, 0.03, 1)
    e1.position, e1.color = 0.09, (0.22, 0.36, 0.12, 1)
    el = ramp.color_ramp.elements.new(0.3)
    el.color = (0.34, 0.5, 0.18, 1)
    nt.links.new(vo.outputs['Distance'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.6
    nt.links.new(vo.outputs['Distance'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


# ---------------------------------------------------------------- shared face kit
def toon_mouth(r, pre, H, c, w, lip_m, jaw_max=0.4, n_up=4, n_low=4, buck=False, fangs=False):
    """mouth at H(c): a dark inside, separate upper teeth with gaps (or 2 big buck teeth), a jaw pivot carrying the
    lower lip/chin, a separate tongue and separate lower teeth. w = mouth half-width."""
    cx, cy, cz = c
    parts = [ball(pre + '_mouth_in', H(cx, cy + w * 0.35, cz - w * 0.15), (w * 0.95, w * 0.7, w * 0.5), M['mouth'], seg=16)]
    if buck:
        for s in (-1, 1):
            parts.append(ball(pre + '_buck%d' % s, H(s * w * 0.13, cy - w * 0.06, cz - w * 0.12),
                              (w * 0.2, w * 0.1, w * 0.36), M['teeth'], seg=10))
    else:
        for k in range(n_up):
            u = (k - (n_up - 1) / 2.0) / max(1, n_up - 1)
            parts.append(ball('%s_tu%d' % (pre, k), H(u * w * 1.15, cy - w * 0.02 + abs(u) * w * 0.25, cz - w * 0.1),
                              (w * 0.13, w * 0.09, w * 0.17), M['teeth'], seg=10))
    if fangs:
        for s in (-1, 1):
            parts.append(cone(pre + '_fang%d' % s, H(s * w * 0.78, cy + w * 0.1, cz - w * 0.14), w * 0.09, w * 0.32,
                              M['teeth'], rot=(math.pi, 0, 0)))
    for o in parts:
        r.attach(o, 'head')
    jaw = r.pivot(pre + '_jaw', H(cx, cy + w * 0.9, cz - w * 0.08), 'head')
    ball(pre + '_jaw_m', (0, -w * 0.85, -w * 0.32), (w * 0.95, w * 0.9, w * 0.38), lip_m, jaw, seg=18)
    ball(pre + '_tongue', (0, -w * 0.82, -w * 0.06), (w * 0.62, w * 0.7, w * 0.2), M['tongue'], jaw, seg=16)
    for k in range(n_low):
        u = (k - (n_low - 1) / 2.0) / max(1, n_low - 1)
        ball('%s_tl%d' % (pre, k), (u * w * 0.95, -w * 0.95 + abs(u) * w * 0.25, -w * 0.02), (w * 0.11, w * 0.08, w * 0.14),
             M['teeth'], jaw, seg=10)
    return jaw


def toon_eyes(r, pre, H, x, y, z, rad, iris, lid_m, brow_m, brow_len, brow_r, brow_dz):
    eyes = [make_eye(r, '%s_eye%d' % (pre, i), H(s * x, y, z), rad, iris, lid_m) for i, s in enumerate((-1, 1))]
    brows = [make_brow(r, '%s_brow%d' % (pre, i), H(s * x * 1.02, y - rad * 0.55, z + brow_dz), brow_len, brow_r, brow_m, s)
             for i, s in enumerate((-1, 1))]
    return eyes, brows


def toon_limbs(r, pre, J, palm_m, fing_m, foot_m, toe_m, hand_size, foot_size, n_fing=4, n_toe=3):
    for s, x in (('L', 1), ('R', -1)):
        _paw(r, pre + '_hand' + s, J['hd' + s][0], x, 'hand' + s, palm_m, fing_m, hand_size, n=n_fing)
        f = J['ft' + s][0]
        _foot(r, pre + '_foot' + s, (f[0], f[1] - foot_size * 0.3, foot_size * 0.5), 'foot' + s, foot_m, foot_size,
              toe_m, n=n_toe)


def _head_frame(J, lift):
    hc = Vector(J['headc'][0])
    return (lambda dx, dy, dz: (hc.x + dx, hc.y + dy, hc.z + lift + dz)), hc


# ============================================================== MOMO the monkey
def build_momo():
    h = 0.9
    J, B, _ = jz_shapes.toon(h, belly=1.0, chest=0.95, limb=0.95, leg=0.9, arm=1.35,
                             tail=[(0.13, 0.3, 0.028), (0.27, 0.22, 0.024), (0.41, 0.3, 0.02), (0.46, 0.47, 0.017),
                                   (0.38, 0.58, 0.014), (0.3, 0.55, 0.012)])
    r = Rig('momo', J, B, M['monkey'], 'pelvis')
    add_fur(r.body, HM['monkey'], 0.012, 16000, 10, clump=0.35, rough=0.004, seed=101, lie=0.75, radius=0.0016)
    H, hc = _head_frame(J, 0.1)
    head = []
    skull = fur_ball('momo_skull', H(0, 0.0, 0.0), (0.19, 0.17, 0.18), M['monkey'], seg=36)
    head.append(skull)
    for s in (-1, 1):                                        # heart-shaped face mask: two eye pads ...
        head.append(ball('momo_mask%d' % s, H(s * 0.055, -0.115, 0.04), (0.08, 0.06, 0.085), M['monkey_skin'], seg=24))
    head.append(ball('momo_muzzle', H(0, -0.135, -0.065), (0.125, 0.09, 0.08), M['monkey_skin'], seg=28))   # ... + big muzzle
    for s in (-1, 1):
        head.append(ball('momo_nostril%d' % s, H(s * 0.02, -0.218, -0.03), (0.009, 0.006, 0.006), M['monkey_d'], seg=8, sub=0))
        ep = r.pivot('momo_ear%d' % s, H(s * 0.182, 0.0, 0.015), 'head')
        ball('momo_ear_m%d' % s, (0, 0, 0), (0.035, 0.06, 0.065), M['monkey'], ep, seg=18)
        ball('momo_ear_in%d' % s, (s * 0.014, -0.005, 0), (0.02, 0.042, 0.047), M['monkey_skin'], ep, seg=14)
    head.append(fur_ball('momo_tuft', H(0, 0.0, 0.17), (0.05, 0.04, 0.05), M['monkey'], seg=14))       # silly hair tuft
    for o in head:
        r.attach(o, 'head')
    add_fur(skull, HM['monkey'], 0.012, 2200, 8, clump=0.3, rough=0.003, seed=102, lie=0.75, radius=0.0015)
    add_fur(bpy.data.objects['momo_tuft'], HM['monkey'], 0.05, 260, 12, clump=0.6, rough=0.01, seed=103, lie=0.1, radius=0.002)
    eyes, brows = toon_eyes(r, 'momo', H, 0.055, -0.15, 0.045, 0.043, M['iris_br'], M['monkey_skin'], M['monkey_d'],
                            0.07, 0.012, 0.06)
    jaw = toon_mouth(r, 'momo', H, (0, -0.2, -0.112), 0.05, M['monkey_skin'], n_up=5, n_low=4)
    toon_limbs(r, 'momo', J, M['monkey_skin'], M['monkey_skin'], M['monkey_skin'], M['monkey_skin'], 0.04, 0.055, 4, 4)
    r.attach(ball('momo_belly', (0, -0.2 * h, J['belly'][0][2]), (0.15 * h, 0.08 * h, 0.17 * h), M['monkey_skin'], seg=24), 'root')
    bpy.context.view_layer.update()
    r.calibrate()
    return dict(rig=r, face=Face(r, eyes, brows, jaw, 0.42, brow_amp=0.03))


# ============================================================== BENNY the rabbit (off-white, owner's wish)
def build_benny():
    h = 0.85
    J, B, _ = jz_shapes.toon(h, belly=0.95, chest=0.9, limb=0.9, leg=0.95, arm=1.0, tail=[(0.13, 0.22, 0.03)])
    r = Rig('benny', J, B, M['rabbit'], 'pelvis')
    add_fur(r.body, HM['rabbit'], 0.013, 16000, 10, clump=0.25, rough=0.004, seed=111, lie=0.7, radius=0.0016)
    H, hc = _head_frame(J, 0.11)
    head = []
    skull = fur_ball('benny_skull', H(0, 0.0, 0.0), (0.17, 0.155, 0.16), M['rabbit'], seg=36)
    head.append(skull)
    cheeks = []
    for s in (-1, 1):
        ck = fur_ball('benny_cheek%d' % s, H(s * 0.05, -0.12, -0.05), (0.06, 0.05, 0.045), M['rabbit'], seg=20)
        cheeks.append(ck)
        head.append(ck)
        head.append(ball('benny_blush%d' % s, H(s * 0.09, -0.125, -0.02), (0.022, 0.006, 0.014), M['cheek'], seg=10))
        for k in range(3):
            tube('benny_wh%d%d' % (s, k), H(s * 0.07, -0.16, -0.04), H(s * 0.2, -0.17 + 0.01 * k, -0.025 + (k - 1) * 0.025),
                 0.0018, 0.0006, M['rabbit_d'], sub=0, verts=5)
            head += [bpy.data.objects['benny_wh%d%d' % (s, k)], bpy.data.objects['benny_wh%d%d_c1' % (s, k)]]
    head.append(ball('benny_nose', H(0, -0.168, -0.012), (0.022, 0.014, 0.016), M['rabbit_pink'], seg=14))
    head.append(ball('benny_nose_sh', H(0.006, -0.182, -0.005), (0.006, 0.003, 0.004), M['shine'], seg=6, sub=0))
    for o in head:
        r.attach(o, 'head')
    add_fur(skull, HM['rabbit'], 0.011, 2400, 8, clump=0.2, rough=0.003, seed=112, lie=0.75, radius=0.0014)
    for ck in cheeks:
        add_fur(ck, HM['rabbit'], 0.01, 500, 8, clump=0.2, rough=0.002, seed=113, lie=0.6, radius=0.0013)
    ears = []
    for s in (-1, 1):                                        # long ears: two pivots each so they can flop and bend
        e1 = r.pivot('benny_ear%d' % s, H(s * 0.06, 0.02, 0.13), 'head')
        e1.rotation_euler = (0.08, s * 0.22, 0)
        ball('benny_ear_m%d' % s, (0, 0, 0.13), (0.048, 0.022, 0.15), M['rabbit'], e1, seg=22)
        ball('benny_ear_in%d' % s, (0, -0.012, 0.13), (0.03, 0.01, 0.12), M['rabbit_pink'], e1, seg=18)
        ears.append(e1)
    eyes, brows = toon_eyes(r, 'benny', H, 0.058, -0.125, 0.035, 0.042, M['iris_bl'], M['rabbit'], M['rabbit_d'],
                            0.06, 0.01, 0.055)
    jaw = toon_mouth(r, 'benny', H, (0, -0.15, -0.09), 0.035, M['rabbit'], buck=True, n_low=2)
    toon_limbs(r, 'benny', J, M['rabbit'], M['rabbit'], M['rabbit'], M['rabbit'], 0.034, 0.075, 3, 3)
    tail = fur_ball('benny_tail', (0, J['t1'][0][1] + 0.02, J['t1'][0][2]), (0.05, 0.05, 0.05), M['rabbit'])
    r.attach(tail, 'tail1')
    add_fur(tail, HM['rabbit'], 0.035, 300, 12, clump=0.3, rough=0.01, seed=114, lie=0.2, radius=0.0018)
    r.attach(ball('benny_belly', (0, -0.19 * h, J['belly'][0][2]), (0.14 * h, 0.07 * h, 0.16 * h), M['rabbit'], seg=24), 'root')
    bpy.context.view_layer.update()
    r.calibrate()
    return dict(rig=r, face=Face(r, eyes, brows, jaw, 0.38, brow_amp=0.026), ears=ears)


# ============================================================== GAPPU the elephant
def build_gappu():
    h = 1.15
    J, B, _ = jz_shapes.toon(h, belly=1.4, chest=1.25, limb=1.6, leg=0.85, arm=0.95,
                             tail=[(0.2, 0.32, 0.02), (0.27, 0.22, 0.014)])
    r = Rig('gappu', J, B, M['eleph'], 'pelvis')
    H, hc = _head_frame(J, 0.12)
    head = []
    head.append(ball('gappu_skull', H(0, 0.0, 0.0), (0.245, 0.22, 0.225), M['eleph'], seg=40))
    head.append(ball('gappu_forehead', H(0, -0.06, 0.08), (0.17, 0.14, 0.12), M['eleph'], seg=28))
    trunk = r.pivot('gappu_trunk', H(0, -0.2, -0.02), 'head')        # trunk: one pivot (sways), curls up at the tip
    pts = [(0, 0, 0, 0.075), (0, -0.05, -0.08, 0.066), (0, -0.08, -0.17, 0.058), (0, -0.1, -0.26, 0.05),
           (0, -0.13, -0.33, 0.044), (0, -0.18, -0.37, 0.04), (0, -0.23, -0.35, 0.037), (0, -0.25, -0.3, 0.035)]
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        tube('gappu_tr%d' % i, a[:3], b[:3], a[3], b[3], M['eleph'], parent=trunk, sub=1, verts=18)
    ball('gappu_trunk_tip', pts[-1][:3], (0.04, 0.03, 0.04), M['eleph'], trunk, seg=16)
    for s in (-1, 1):
        ball('gappu_nostril%d' % s, (s * 0.012, -0.252, -0.27), (0.008, 0.006, 0.008), M['dark'], trunk, seg=8, sub=0)
        for k in range(4):                                   # trunk wrinkles
            ring('gappu_wr%d%d' % (s, k), (0, -0.05 - 0.02 * k, -0.08 - 0.06 * k), 0.062 - 0.004 * k, 0.004,
                 M['eleph_l'], trunk, rot=(0.4, 0, 0)) if s < 0 else None
        head.append(cone('gappu_tusk%d' % s, H(s * 0.085, -0.18, -0.1), 0.018, 0.08, M['tusk'], rot=(1.9, 0, s * 0.2)))
        ep = r.pivot('gappu_ear%d' % s, H(s * 0.2, 0.05, 0.02), 'head')   # BIG ear flaps (flap on the pivot)
        ball('gappu_ear_m%d' % s, (s * 0.1, 0, -0.02), (0.15, 0.025, 0.19), M['eleph'], ep, rot=(0, 0, s * 0.35), seg=28)
        ball('gappu_ear_in%d' % s, (s * 0.1, -0.012, -0.02), (0.115, 0.012, 0.15), M['eleph_pink'], ep, rot=(0, 0, s * 0.35), seg=24)
    for o in head:
        r.attach(o, 'head')
    eyes, brows = toon_eyes(r, 'gappu', H, 0.095, -0.17, 0.06, 0.045, M['iris_br'], M['eleph'], M['eleph'],
                            0.08, 0.014, 0.065)
    jaw = toon_mouth(r, 'gappu', H, (0, -0.175, -0.14), 0.045, M['eleph_l'], n_up=4, n_low=4)
    toon_limbs(r, 'gappu', J, M['eleph'], M['eleph'], M['eleph'], M['tusk'], 0.07, 0.1, 3, 3)   # chunky hands, toenails
    tuft = ball('gappu_tailtuft', (0, J['t2'][0][1] + 0.02, J['t2'][0][2] - 0.04), (0.02, 0.02, 0.04), M['dark'], seg=10)
    r.attach(tuft, 'tail2')
    r.attach(ball('gappu_belly', (0, -0.33 * h, J['belly'][0][2]), (0.24 * h, 0.08 * h, 0.22 * h), M['eleph_l'], seg=28), 'root')
    bpy.context.view_layer.update()
    r.calibrate()
    return dict(rig=r, face=Face(r, eyes, brows, jaw, 0.4, brow_amp=0.036), trunk=trunk)


# ============================================================== TIKO the turtle
def build_tiko():
    h = 0.75
    J, B, _ = jz_shapes.toon(h, belly=1.35, chest=1.2, limb=1.15, leg=0.75, arm=0.95, tail=[(0.24, 0.22, 0.03)])
    r = Rig('tiko', J, B, M['turtle'], 'pelvis')
    H, hc = _head_frame(J, 0.11)
    head = [ball('tiko_skull', H(0, 0.0, 0.0), (0.16, 0.15, 0.15), M['turtle'], seg=36),
            ball('tiko_snout', H(0, -0.1, -0.035), (0.115, 0.085, 0.075), M['turtle'], seg=28)]
    for s in (-1, 1):
        head.append(ball('tiko_nostril%d' % s, H(s * 0.022, -0.182, -0.01), (0.007, 0.005, 0.005), M['dark'], seg=8, sub=0))
        head.append(ball('tiko_blush%d' % s, H(s * 0.085, -0.13, -0.035), (0.02, 0.006, 0.013), M['cheek'], seg=10))
        for k in range(3):                                    # little skin spots on the head
            head.append(ball('tiko_spot%d%d' % (s, k), H(s * (0.05 + 0.03 * k), -0.03 + 0.04 * k, 0.12 - 0.02 * k),
                             (0.018, 0.012, 0.014), M['turtle_belly'], seg=10, sub=0))
    for o in head:
        r.attach(o, 'head')
    eyes, brows = toon_eyes(r, 'tiko', H, 0.06, -0.12, 0.055, 0.044, M['iris_gr'], M['turtle'], M['turtle'],
                            0.065, 0.011, 0.06)
    jaw = toon_mouth(r, 'tiko', H, (0, -0.165, -0.08), 0.045, M['turtle'], n_up=4, n_low=4)
    toon_limbs(r, 'tiko', J, M['turtle'], M['turtle'], M['turtle'], M['turtle_belly'], 0.045, 0.07, 3, 3)
    bz = J['belly'][0][2]
    shell = ball('tiko_shell', (0, 0.1 * h, bz + 0.03 * h), (0.27 * h, 0.2 * h, 0.3 * h), shell_mat(), seg=40)
    r.attach(shell, 'chest')
    r.attach(ring('tiko_rim', (0, 0.0, bz + 0.03 * h), 0.25 * h, 0.022 * h, M['turtle_belly'], sz=1.25, rot=(math.pi / 2, 0, 0)), 'chest')
    r.attach(ball('tiko_plastron', (0, -0.2 * h, bz), (0.19 * h, 0.07 * h, 0.24 * h), M['turtle_belly'], seg=28), 'root')
    bpy.context.view_layer.update()
    r.calibrate()
    return dict(rig=r, face=Face(r, eyes, brows, jaw, 0.4, brow_amp=0.028))


# ============================================================== RUSTY the fox
def build_rusty():
    h = 0.95
    tailp = [(0.12, 0.3, 0.035), (0.25, 0.32, 0.03), (0.38, 0.4, 0.026), (0.48, 0.52, 0.02)]
    J, B, _ = jz_shapes.toon(h, belly=0.85, chest=0.9, limb=0.85, leg=1.1, arm=1.0, tail=tailp)
    r = Rig('rusty', J, B, M['fox'], 'pelvis')
    add_fur(r.body, HM['fox'], 0.013, 16000, 10, clump=0.35, rough=0.004, seed=121, lie=0.75, radius=0.0015)
    H, hc = _head_frame(J, 0.1)
    head = []
    skull = fur_ball('rusty_skull', H(0, 0.0, 0.0), (0.16, 0.15, 0.15), M['fox'], seg=36)
    head.append(skull)
    snout = fur_ball('rusty_snout', H(0, -0.13, -0.04), (0.07, 0.13, 0.06), M['fox_w'], seg=28)
    head.append(snout)
    head.append(ball('rusty_snout_top', H(0, -0.12, -0.01), (0.06, 0.11, 0.045), M['fox'], seg=24))
    head.append(ball('rusty_nose', H(0, -0.252, -0.022), (0.024, 0.018, 0.018), M['nose'], seg=14))
    head.append(ball('rusty_nose_sh', H(0.007, -0.268, -0.013), (0.006, 0.003, 0.004), M['shine'], seg=6, sub=0))
    fluffs = []
    for s in (-1, 1):
        fl = fur_ball('rusty_cheek%d' % s, H(s * 0.12, -0.05, -0.06), (0.07, 0.05, 0.05), M['fox_w'], rot=(0, s * 0.5, 0), seg=20)
        fluffs.append(fl)
        head.append(fl)
    for o in head:
        r.attach(o, 'head')
    add_fur(skull, HM['fox'], 0.011, 2200, 8, clump=0.3, rough=0.003, seed=122, lie=0.75, radius=0.0014)
    for fl in fluffs:
        add_fur(fl, HM['fox_w'], 0.03, 360, 10, clump=0.5, rough=0.008, seed=123, lie=0.3, radius=0.0016)
    ears = []
    for s in (-1, 1):                                        # big pointed ears with dark tips + white inside
        ep = r.pivot('rusty_ear%d' % s, H(s * 0.085, 0.0, 0.12), 'head')
        ep.rotation_euler = (0, s * 0.32, 0)
        cone('rusty_ear_m%d' % s, (0, 0, 0.06), 0.058, 0.15, M['fox'], ep, verts=20)
        cone('rusty_ear_in%d' % s, (0, -0.016, 0.05), 0.04, 0.11, M['fox_w'], ep, verts=18)
        cone('rusty_ear_tip%d' % s, (0, 0.0, 0.115), 0.023, 0.05, M['fox_d'], ep, verts=14)
        ears.append(ep)
    eyes, brows = toon_eyes(r, 'rusty', H, 0.058, -0.12, 0.04, 0.04, M['iris_am'], M['fox'], M['fox_d'],
                            0.06, 0.01, 0.055)
    jaw = toon_mouth(r, 'rusty', H, (0, -0.2, -0.075), 0.035, M['fox_w'], n_up=4, n_low=4, fangs=True)
    toon_limbs(r, 'rusty', J, M['fox_d'], M['fox_d'], M['fox_d'], M['fox_d'], 0.036, 0.06, 4, 3)
    r.attach(ball('rusty_chest', (0, -0.15 * h, J['chest'][0][2] - 0.02), (0.11 * h, 0.07 * h, 0.15 * h), M['fox_w'], seg=22), 'chest')
    tails = []                                               # BIG bushy tail with a white tip
    for i, (ty, tz, _tr) in enumerate(tailp):
        rr = (0.075, 0.095, 0.1, 0.085)[i]
        tb = fur_ball('rusty_tail%d' % i, (0, ty * h, tz * h), (rr * h, rr * h, rr * 1.15 * h), M['fox_w'] if i == 3 else M['fox'])
        r.attach(tb, 'tail%d' % (i + 1))
        tails.append(tb)
    for i, tb in enumerate(tails):
        add_fur(tb, HM['fox_w'] if i == 3 else HM['fox'], 0.04, 600, 12, clump=0.45, rough=0.01, seed=130 + i, lie=0.5,
                radius=0.0018)
    bpy.context.view_layer.update()
    r.calibrate()
    return dict(rig=r, face=Face(r, eyes, brows, jaw, 0.38, brow_amp=0.026), ears=ears)


# design sheet line-up: key, build fn, body centre z, turnaround dist, close-up dist, head offset
DESIGN_CAST = [('momo', build_momo, 0.55, 3.0, 1.35, (0, -0.06, 0.1)),
               ('benny', build_benny, 0.55, 3.0, 1.35, (0, -0.06, 0.11)),
               ('gappu', build_gappu, 0.75, 3.8, 1.7, (0, -0.08, 0.1)),
               ('tiko', build_tiko, 0.45, 2.6, 1.3, (0, -0.06, 0.1)),
               ('rusty', build_rusty, 0.55, 3.0, 1.35, (0, -0.06, 0.1)),
               ('leo', build_leo, 0.75, 4.2, 1.8, (0, -0.06, 0.08)),
               ('pip', build_pip, 0.2, 1.35, 0.65, (0, -0.03, 0.05))]
