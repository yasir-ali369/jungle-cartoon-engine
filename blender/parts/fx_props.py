

# ============================================================== EFFECTS + PROPS (episode "Pebble's melting surprise")
def gz(x, y):
    return ground_h(x, y)


def key_vis(o, fr, visible):
    """show/hide an object (and its children) from frame fr on (constant step)"""
    for ob in [o] + list(o.children_recursive):
        ob.hide_render = not visible
        ob.keyframe_insert('hide_render', frame=fr)
        try:
            ob.hide_viewport = not visible
            ob.keyframe_insert('hide_viewport', frame=fr)
        except Exception:
            pass


def text_obj(name, body, size, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, extrude=0.004, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    try:
        cu.align_x = align
        cu.align_y = 'CENTER'
    except Exception:
        pass
    o = link(bpy.data.objects.new(name, cu))
    o.data.materials.append(m)
    o.location = loc
    o.rotation_euler = rot
    if parent is not None:
        o.parent = parent
    return o


FXM = {}


def alpha_mat(name, col, alpha):
    m = mat(name, col, 1.0)
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    setin(b, ['Specular IOR Level', 'Specular'], 0.0)      # no glassy highlight: puffs must never look like soap bubbles
    setin(b, ['Coat Weight'], 0.0)
    lw = nt.nodes.new('ShaderNodeLayerWeight')             # soft edges: dense in the middle, fading to nothing at the rim
    lw.inputs['Blend'].default_value = 0.5
    inv = nt.nodes.new('ShaderNodeMath')
    inv.operation = 'SUBTRACT'
    inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs['Facing'], inv.inputs[1])
    mul = nt.nodes.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    mul.use_clamp = True
    mul.inputs[1].default_value = alpha * 1.6
    nt.links.new(inv.outputs[0], mul.inputs[0])
    nt.links.new(mul.outputs[0], b.inputs['Alpha'])
    for k, v in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND')):
        try:
            setattr(m, k, v)
        except Exception:
            pass
    return m


def pv_ball(name, loc, scale, m, parent=None, seg=12, sub=0):
    """a ball inside an empty pivot: key the PIVOT's scale (keying the ball's own scale would replace its shape size)"""
    pv = empty(name + '_pv', loc, parent)
    ball(name, (0, 0, 0), scale, m, pv, seg=seg, sub=sub)
    return pv


def fx_mats():
    FXM.update(
        drop=mat('drop', (200, 235, 255), 0.05, emit=0.35, coat=1.0),
        sandp=alpha_mat('sand_puff', (226, 190, 132), 0.38),         # soft dust, never solid balls
        mist=alpha_mat('mist', (240, 248, 255), 0.16),
        creamfx=alpha_mat('cream_fx', (255, 250, 240), 0.6),
        sweat=mat('sweat', (150, 210, 255), 0.05, emit=0.3, coat=1.0),
        ink=mat('ink', (60, 36, 24), 0.7),
        paper=mat('paper', (236, 216, 170), 0.85, bump=0.2),
        cooler=mat('cooler_blue', (40, 120, 210), 0.35, coat=0.6),
        cooler_w=mat('cooler_white', (240, 244, 248), 0.4, coat=0.3),
        glass=mat('thermo_glass', (230, 240, 250), 0.1, coat=1.0),
        red=mat('thermo_red', (230, 30, 30), 0.3, emit=0.4),
        cake=mat('cake_icing', (236, 246, 255), 0.35, sss=0.3, sheen=0.4),
        cake_b=mat('cake_blue', (140, 200, 250), 0.4, sss=0.25),
        cream=mat('cream', (255, 250, 240), 0.4, sss=0.4),
        candle=mat('candle', (250, 120, 160), 0.4),
        flame=mat('flame', (255, 190, 60), 0.3, emit=6.0),
        balloon_r=stripe_mat('balloon', [(230, 60, 60), (250, 210, 80), (60, 140, 220), (250, 250, 250)], 1.3, 'ANG', 0.5, 0.2),
        wicker=mat('wicker', (176, 120, 60), 0.8, bump=0.9, bump_scale=60),
        rope=mat('rope', (200, 170, 120), 0.8),
        burner=mat('burner', (90, 90, 96), 0.3, coat=0.5),
        fire=mat('burner_fire', (255, 140, 40), 0.3, emit=8.0),
        flagm=mat('flag', (30, 30, 40), 0.7),
        iceberg=mat('mirage_ice', (200, 235, 255), 0.1, emit=0.8, coat=1.0),
        storm=None,
    )


# ---------------------------------------------------------------- one-shot effects
def splash(t, x, y, z=0.0, size=1.0, n=18, seed=1):
    rnd = random.Random(seed)
    f0 = F(t)
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.2, 0.2)
        sp = rnd.uniform(0.7, 1.4) * size
        o = ball('splash%d_%d' % (seed, i), (x, y, z - 2), (0.035 * size, 0.035 * size, 0.05 * size), FXM['drop'], seg=8, sub=0)
        key_vis(o, 1, False)
        key_vis(o, f0, True)
        for k in range(0, 21, 3):
            q = k / 20
            obj_key(o, f0 + k, loc=(x + math.cos(a) * 0.7 * sp * q, y + math.sin(a) * 0.7 * sp * q, z + 1.6 * sp * q - 2.4 * sp * q * q),
                    scale=(0.035 * size * (1 - 0.6 * q),) * 3)
        key_vis(o, f0 + 21, False)
    for r_i in range(3):
        o = ring('ripple%d_%d' % (seed, r_i), (x, y, z + 0.005), 1.0, 0.012, FXM['drop'], None, 1.0)
        key_vis(o, 1, False)
        key_vis(o, f0 + 2 + 6 * r_i, True)
        obj_key(o, f0 + 2 + 6 * r_i, scale=(0.1, 0.1, 1))
        obj_key(o, f0 + 40 + 6 * r_i, scale=(1.6 * size, 1.6 * size, 0.3))
        key_vis(o, f0 + 41 + 6 * r_i, False)


def puff(t, x, y, z, m, size=1.0, n=10, seed=2, up=0.6, spread=0.7, dur=0.9):
    """sand / mist / steam puff: soft balls that grow, drift and vanish"""
    rnd = random.Random(seed)
    f0, f1 = F(t), F(t + dur)
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        o = ball('puff%d_%d' % (seed, i), (x, y, z), (0.1 * size,) * 3, m, seg=12)
        key_vis(o, 1, False)
        key_vis(o, f0, True)
        dx, dy = math.cos(a) * spread * size, math.sin(a) * spread * size
        obj_key(o, f0, loc=(x, y, z), scale=(0.05 * size,) * 3)
        obj_key(o, (f0 + f1) // 2, loc=(x + dx * 0.7, y + dy * 0.7, z + up * size * 0.6), scale=(0.22 * size * rnd.uniform(0.8, 1.3),) * 3)
        obj_key(o, f1, loc=(x + dx, y + dy, z + up * size), scale=(0.02,) * 3)
        key_vis(o, f1 + 1, False)


def sweat(rig, t, n=3, seed=5, side=0.12, head_z=0.06):
    """sweat drops jumping off the head (hot!)"""
    for i in range(n):
        o = ball('sweat%d_%d' % (seed, i), (0, 0, -50), (0.018, 0.014, 0.026), FXM['sweat'], seg=10, sub=0)
        rig.attach(o, 'head')
        key_vis(o, 1, False)
        f0 = F(t + 0.25 * i)
        s = 1 if i % 2 else -1
        key_vis(o, f0, True)
        hp = Vector(rig.arm.data.bones['head'].tail_local)          # rest-space head point (rigs are built at the origin)
        loc0 = hp + Vector((s * side, 0.0, head_z + 0.08))
        for k in range(0, 13, 3):
            q = k / 12
            obj_key(o, f0 + k, loc=(loc0.x + s * 0.12 * q, loc0.y - 0.02, loc0.z + 0.1 * q - 0.25 * q * q))
        key_vis(o, f0 + 13, False)


# ---------------------------------------------------------------- props
def make_cooler(name, parent=None, loc=(0, 0, 0)):
    """blue/white cooler box with a handle, a thermometer on the lid (red bar = 'heat', keyed via cooler['heat'])"""
    root = empty(name, loc, parent)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    bx = bpy.context.active_object
    bx.name = name + '_boxc'
    bx.scale = (0.36, 0.25, 0.22)
    bx.location = (0, 0, 0.13)
    bv = bx.modifiers.new('bevel', 'BEVEL')
    bv.width = 0.03
    bv.segments = 4
    bx.data.materials.append(FXM['cooler'])
    bx.parent = root
    lid = empty(name + '_lidpv', (0, 0.125, 0.24), root)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    ld = bpy.context.active_object
    ld.name = name + '_lid'
    ld.scale = (0.38, 0.27, 0.05)
    ld.location = (0, -0.125, 0.025)
    bv = ld.modifiers.new('bevel', 'BEVEL')
    bv.width = 0.02
    bv.segments = 4
    ld.data.materials.append(FXM['cooler_w'])
    ld.parent = lid
    tube(name + '_handle', (-0.12, -0.125, 0.06), (0.12, -0.125, 0.06), 0.012, 0.012, FXM['cooler_w'], lid, sub=0, verts=8)
    # thermometer on the front of the box (always visible to the camera)
    th = empty(name + '_thermo', (0.1, -0.128, 0.13), root)
    tube(name + '_tglass', (0, 0, -0.07), (0, 0, 0.07), 0.016, 0.016, FXM['glass'], th, sub=0, verts=10)
    ball(name + '_tbulb', (0, -0.003, -0.075), (0.024, 0.024, 0.024), FXM['red'], th, seg=12, sub=0)
    bar = empty(name + '_tbarpv', (0, -0.012, -0.07), th)
    tube(name + '_tbar', (0, 0, 0), (0, 0, 0.14), 0.009, 0.009, FXM['red'], bar, sub=0, verts=8)
    bar.scale = (1, 1, 0.2)
    for k in range(5):
        tube(name + '_tick%d' % k, (0.018, -0.008, -0.05 + 0.028 * k), (0.03, -0.008, -0.05 + 0.028 * k), 0.003, 0.003, FXM['ink'], th, sub=0, verts=4)
    return dict(root=root, lid=lid, bar=bar)


def heat(cool, t, level):
    """thermometer level 0..1 (keyed)"""
    obj_key(cool['bar'], F(t), scale=(1, 1, max(0.05, level)))


def make_cake(name, parent=None, loc=(0, 0, 0)):
    root = empty(name, loc, parent)
    cyl(name + '_t1', (0, 0, 0.05), 0.13, 0.1, FXM['cake_b'], root)
    cyl(name + '_ic1', (0, 0, 0.1), 0.135, 0.02, FXM['cake'], root)
    cyl(name + '_t2', (0, 0, 0.15), 0.09, 0.08, FXM['cake'], root)
    for k in range(12):
        a = 2 * math.pi * k / 12
        ball(name + '_drip%d' % k, (0.133 * math.cos(a), 0.133 * math.sin(a), 0.085), (0.018, 0.018, 0.03 + 0.012 * (k % 3)), FXM['cake'], root, seg=8)
        ball(name + '_dot%d' % k, (0.092 * math.cos(a), 0.092 * math.sin(a), 0.19), (0.012,) * 3, FXM['cake_b'] if k % 2 else FXM['candle'], root, seg=8, sub=0)
    msg = text_obj(name + '_msg', 'HAPPY\nBIRTHDAY\nDUNE', 0.032, FXM['candle'], (0, 0, 0.192), (0, 0, 0), root)
    cand = []
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        c = empty(name + '_cand%d' % k, (0.055 * math.cos(a), 0.055 * math.sin(a), 0.19), root)
        tube(name + '_cs%d' % k, (0, 0, 0), (0, 0, 0.07), 0.007, 0.007, FXM['candle'], c, sub=0, verts=8)
        fl = pv_ball(name + '_fl%d' % k, (0, 0, 0.085), (0.008, 0.008, 0.016), FXM['flame'], c, seg=8)
        cand.append(fl)
    return dict(root=root, flames=cand)


def cyl(name, loc, r, h, m, parent=None, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(m)
    bv = o.modifiers.new('bevel', 'BEVEL')
    bv.width = min(r, h) * 0.2
    bv.segments = 3
    for p in o.data.polygons:
        p.use_smooth = True
    if parent is not None:
        o.parent = parent
        o.location = loc
    return o


def make_card(name, body, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), w=0.34, h=0.24, sun=False):
    root = empty(name, loc, parent)
    root.rotation_euler = rot
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    pl = bpy.context.active_object
    pl.name = name + '_paper'
    pl.scale = (w, h, 1)
    pl.rotation_euler = (math.radians(90), 0, 0)
    pl.data.materials.append(FXM['paper'])
    pl.parent = root
    text_obj(name + '_txt', body, 0.045, FXM['ink'], (0, -0.003, h * 0.22 if sun else 0), (math.radians(90), 0, 0), root)
    if sun:
        ball(name + '_sun', (0, -0.004, -h * 0.18), (0.04, 0.005, 0.04), FXM['flame'], root, seg=12, sub=0)
        for k in range(8):
            a = 2 * math.pi * k / 8
            tube(name + '_ray%d' % k, (0.05 * math.cos(a), -0.004, -h * 0.18 + 0.05 * math.sin(a)),
                 (0.075 * math.cos(a), -0.004, -h * 0.18 + 0.075 * math.sin(a)), 0.005, 0.005, FXM['flame'], root, sub=0, verts=4)
    return root


def make_map(name, parent=None, loc=(0, 0, 0)):
    root = make_card(name, 'COOL CAVE', parent, loc, w=0.5, h=0.36)
    for k in range(9):                                  # dashed path over the dunes
        x = -0.2 + 0.045 * k
        tube(name + '_dash%d' % k, (x, -0.004, -0.1 + 0.02 * math.sin(k)), (x + 0.025, -0.004, -0.1 + 0.02 * math.sin(k + 0.6)), 0.005, 0.005, FXM['red'], root, sub=0, verts=4)
    for k in range(3):                                  # dunes drawing
        tube(name + '_dune%d' % k, (-0.22 + 0.13 * k, -0.004, -0.15), (-0.16 + 0.13 * k, -0.004, -0.11), 0.006, 0.006, FXM['ink'], root, sub=0, verts=4)
        tube(name + '_duneb%d' % k, (-0.16 + 0.13 * k, -0.004, -0.11), (-0.1 + 0.13 * k, -0.004, -0.15), 0.006, 0.006, FXM['ink'], root, sub=0, verts=4)
    for k in range(5):                                  # cave arch + icicles
        a = math.pi * k / 4
        tube(name + '_cave%d' % k, (0.18 + 0.05 * math.cos(a), -0.004, -0.13 + 0.05 * math.sin(a)),
             (0.18 + 0.05 * math.cos(a + math.pi / 4), -0.004, -0.13 + 0.05 * math.sin(a + math.pi / 4)), 0.006, 0.006, FXM['ink'], root, sub=0, verts=4)
    return root


def make_balloon(name):
    root = empty(name, (0, 0, 0))
    env = empty(name + '_envpv', (0, 0, 2.3), root)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1.0, location=(0, 0, 0))
    e = bpy.context.active_object
    e.name = name + '_env'
    bm = bmesh.new()
    bm.from_mesh(e.data)
    for v in bm.verts:                                  # teardrop: narrow at the bottom
        if v.co.z < 0:
            k = 1.0 + v.co.z * 0.55
            v.co.x *= k
            v.co.y *= k
            v.co.z *= 1.25
    bm.to_mesh(e.data)
    bm.free()
    e.scale = (1.4, 1.4, 1.55)
    e.data.materials.append(FXM['balloon_r'])
    e.parent = env
    smooth(e, 1)
    bk = empty(name + '_basket', (0, 0, 0), root)
    cyl(name + '_bk', (0, 0, 0.22), 0.42, 0.44, FXM['wicker'], bk, verts=24)
    tube(name + '_rim', (0, 0, 0.45), (0, 0, 0.47), 0.44, 0.44, FXM['wicker'], bk, sub=0, verts=24)
    for k in range(4):
        a = 2 * math.pi * k / 4 + 0.78
        tube(name + '_rope%d' % k, (0.38 * math.cos(a), 0.38 * math.sin(a), 0.45), (0.5 * math.cos(a), 0.5 * math.sin(a), 1.25), 0.01, 0.01, FXM['rope'], root, sub=0, verts=4)
    cyl(name + '_burner', (0, 0, 1.2), 0.1, 0.14, FXM['burner'], root, verts=16)
    fire = pv_ball(name + '_fire', (0, 0, 1.4), (0.08, 0.08, 0.2), FXM['fire'], root, seg=12)
    pole = tube(name + '_pole', (0.35, 0.0, 0.45), (0.35, 0.0, 1.05), 0.008, 0.008, FXM['rope'], bk, sub=0, verts=6)
    flag = ball(name + '_flag', (0.45, 0.0, 0.98), (0.1, 0.006, 0.06), FXM['flagm'], bk, seg=10, sub=0)
    ball(name + '_flagdot', (0.47, -0.008, 0.98), (0.03, 0.003, 0.03), FXM['cooler_w'], bk, seg=10, sub=0)
    return dict(root=root, env=env, envm=e, fire=fire, basket=bk)


def make_frond_sled(name):
    rnd = random.Random(77)
    o = frond(name, 2.2, 0.05, M['frond_dry'], rnd, droop=0.0)
    return o


def make_iceberg(name, x, y):
    root = empty(name, (x, y, gz(x, y)))
    for k, (dx, h, r) in enumerate(((0, 3.4, 1.6), (1.6, 2.2, 1.2), (-1.4, 1.8, 1.1))):
        cone(name + '_%d' % k, (dx, 0, h / 2), r, h, FXM['iceberg'], root, verts=7)
    return root


def make_storm(cx, cy):
    """a big sand-storm volume (density keyed) around the dunes path"""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, 6))
    o = bpy.context.active_object
    o.name = 'sandstorm'
    o.scale = (70, 50, 14)
    m = bpy.data.materials.new('storm')
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == 'BSDF_PRINCIPLED':
            nt.nodes.remove(n)
    out = nt.nodes.get('Material Output')
    vs = nt.nodes.new('ShaderNodeVolumePrincipled')
    vs.inputs['Color'].default_value = (0.75, 0.52, 0.28, 1)
    vs.inputs['Density'].default_value = 0.0
    nt.links.new(vs.outputs[0], out.inputs['Volume'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')          # the box itself is invisible - only the dust shows
    nt.links.new(tr.outputs[0], out.inputs['Surface'])
    o.data.materials.append(m)
    return o, vs
