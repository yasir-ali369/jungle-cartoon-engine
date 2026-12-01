

# ============================================================== OASIS WORLD KIT (episode "Pebble's melting surprise")
# Zones along +x:  OASIS (0,0) -> DUNES with the big sled dune (x 36-75) -> CANYON (x 140-185, cave door at x 182)
#                  -> CAVE interior (separate set at x 400, reached by a cut).  Characters face -y = towards the camera side.
import random
import bmesh

W = {}                      # world handles used by the episode (palms, pond, sun, sky, ...)


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def mk(name, verts, faces, m=None, parent=None, smooth_shade=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = link(bpy.data.objects.new(name, me))
    if m is not None:
        o.data.materials.append(m)
    if smooth_shade:
        for p in me.polygons:
            p.use_smooth = True
    if parent is not None:
        o.parent = parent
    return o


def drive(idb, path, index, expr):
    """ambient motion that costs no keyframes: a simple-expression driver (sin/cos/frame run without Python)"""
    try:
        fc = idb.driver_add(path, index) if index is not None else idb.driver_add(path)
        fc.driver.type = 'SCRIPTED'
        fc.driver.expression = expr
        return fc
    except Exception as e:
        log('driver failed', path, e)


def nodes_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes.get('Principled BSDF')


def setin(b, names, v):
    for n in names if isinstance(names, (list, tuple)) else (names,):
        if n in b.inputs:
            try:
                b.inputs[n].default_value = v
                return True
            except Exception:
                pass
    return False


# ---------------------------------------------------------------- materials of the desert
def sand_mat():
    m, nt, b = nodes_mat('sand')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    # colour variation (warm sand with lighter crests and darker hollows)
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 0.08
    nz.inputs['Detail'].default_value = 6
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = lin((206, 160, 102))
    cr.color_ramp.elements[1].color = lin((240, 204, 146))
    nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    setin(b, 'Roughness', 0.86)
    setin(b, ['Specular IOR Level', 'Specular'], 0.35)
    # wind ripples (wave bands distorted by noise) + fine grain
    wv = nt.nodes.new('ShaderNodeTexWave')
    wv.inputs['Scale'].default_value = 1.6
    wv.inputs['Distortion'].default_value = 7.0
    wv.inputs['Detail'].default_value = 3.0
    nt.links.new(mp.outputs['Vector'], wv.inputs['Vector'])
    gr = nt.nodes.new('ShaderNodeTexNoise')
    gr.inputs['Scale'].default_value = 900.0
    nt.links.new(mp.outputs['Vector'], gr.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMath')
    mx.operation = 'MULTIPLY_ADD'
    nt.links.new(gr.outputs['Fac'], mx.inputs[0])
    mx.inputs[1].default_value = 0.25
    nt.links.new(wv.outputs['Fac'], mx.inputs[2])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.28
    bp.inputs['Distance'].default_value = 0.02
    nt.links.new(mx.outputs['Value'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def water_mat():
    m, nt, b = nodes_mat('pond_water')
    setin(b, 'Base Color', lin((70, 150, 150)) )
    setin(b, 'Roughness', 0.02)
    setin(b, 'IOR', 1.33)
    setin(b, ['Transmission Weight', 'Transmission'], 1.0)
    setin(b, ['Coat Weight'], 0.0)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    drive(mp.inputs['Location'], 'default_value', 0, 'frame*0.004')        # ripples drift = the water visibly moves
    drive(mp.inputs['Location'], 'default_value', 1, 'frame*0.0025')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3.5
    nz.inputs['Detail'].default_value = 4
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.12
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    for k, v in (('use_raytrace_refraction', True), ('surface_render_method', 'BLENDED'), ('use_screen_refraction', True),
                 ('blend_method', 'BLEND')):
        try:
            setattr(m, k, v)
        except Exception:
            pass
    return m


def leaf_mat(name, c1, c2, sss=0.12):
    m, nt, b = nodes_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3.0
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = lin(c1)
    cr.color_ramp.elements[1].color = lin(c2)
    nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    setin(b, 'Roughness', 0.5)
    setin(b, ['Subsurface Weight', 'Subsurface'], sss)
    setin(b, ['Sheen Weight', 'Sheen'], 0.3)
    try:
        m.use_backface_culling = False
    except Exception:
        pass
    return m


def banded_rock_mat(name, c1, c2):
    """sandstone with horizontal layers (canyon walls, mesas, arch)"""
    m, nt, b = nodes_mat(name)
    geo = nt.nodes.new('ShaderNodeNewGeometry')            # WORLD position: layers stay 2-3 m apart on any (scaled) object
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sep.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 0.08
    nt.links.new(geo.outputs['Position'], nz.inputs['Vector'])
    ad = nt.nodes.new('ShaderNodeMath')
    ad.operation = 'MULTIPLY_ADD'
    nt.links.new(nz.outputs['Fac'], ad.inputs[0])
    ad.inputs[1].default_value = 1.6
    nt.links.new(sep.outputs['Z'], ad.inputs[2])
    sn = nt.nodes.new('ShaderNodeMath')
    sn.operation = 'SINE'
    mu = nt.nodes.new('ShaderNodeMath')
    mu.operation = 'MULTIPLY'
    mu.inputs[1].default_value = 2.3
    nt.links.new(ad.outputs['Value'], mu.inputs[0])
    nt.links.new(mu.outputs['Value'], sn.inputs[0])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = lin(c1)
    cr.color_ramp.elements[1].color = lin(c2)
    nt.links.new(sn.outputs['Value'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    setin(b, 'Roughness', 0.9)
    gr = nt.nodes.new('ShaderNodeTexNoise')
    gr.inputs['Scale'].default_value = 8.0
    gr.inputs['Detail'].default_value = 8.0
    gr.inputs['Scale'].default_value = 1.6
    nt.links.new(geo.outputs['Position'], gr.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.5
    nt.links.new(gr.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def stripe_mat(name, cols, scale=6.0, axis='X', rough=0.8, sheen=0.4):
    """woven rug / balloon stripes: hard colour bands from object coordinates"""
    m, nt, b = nodes_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])
    mu = nt.nodes.new('ShaderNodeMath')
    mu.operation = 'MULTIPLY'
    mu.inputs[1].default_value = scale
    nt.links.new(sep.outputs[axis if axis != 'ANG' else 'X'], mu.inputs[0])
    if axis == 'ANG':                               # stripes around a vertical axis (balloon gores)
        at = nt.nodes.new('ShaderNodeMath')
        at.operation = 'ARCTAN2'
        nt.links.new(sep.outputs['Y'], at.inputs[0])
        nt.links.new(sep.outputs['X'], at.inputs[1])
        nt.links.new(at.outputs['Value'], mu.inputs[0])
    fr = nt.nodes.new('ShaderNodeMath')
    fr.operation = 'FRACT'
    nt.links.new(mu.outputs['Value'], fr.inputs[0])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.interpolation = 'CONSTANT'
    n = len(cols)
    els = cr.color_ramp.elements
    els[0].color = lin(cols[0])
    els[0].position = 0.0
    els[1].position = 1.0 / n
    els[1].color = lin(cols[1 % n])
    for i in range(2, n):
        e = els.new(i / n)
        e.color = lin(cols[i])
    nt.links.new(fr.outputs['Value'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    setin(b, 'Roughness', rough)
    setin(b, ['Sheen Weight', 'Sheen'], sheen)
    return m


def build_desert_mats():
    M.update(
        sand=sand_mat(),
        sand_far=mat('sand_far', (214, 170, 112), 0.95),
        wetsand=mat('wet_sand', (150, 112, 74), 0.45, bump=0.15),
        pondbed=mat('pond_bed', (92, 128, 104), 0.7, bump=0.2),
        water=water_mat(),
        bark=mat('palm_bark', (128, 96, 64), 0.85, bump=0.6, bump_scale=40),
        bark_d=mat('palm_bark_d', (92, 66, 44), 0.9, bump=0.6, bump_scale=40),
        frond=leaf_mat('palm_frond', (52, 112, 46), (104, 150, 62)),
        frond_dry=leaf_mat('palm_frond_dry', (150, 128, 70), (186, 160, 96), 0.05),
        reed=leaf_mat('reed', (96, 132, 56), (160, 168, 92), 0.08),
        cattail=mat('cattail', (110, 70, 40), 0.8, bump=0.3),
        lily=leaf_mat('lily_pad', (48, 110, 52), (86, 140, 66), 0.05),
        lotus=mat('lotus', (246, 160, 196), 0.4, sss=0.35),
        lotus_c=mat('lotus_c', (250, 210, 60), 0.5, emit=0.05),
        bush=leaf_mat('oleander', (40, 96, 50), (70, 130, 64), 0.06),
        flower=mat('oleander_fl', (238, 80, 150), 0.45, sss=0.2),
        date=mat('dates', (176, 86, 30), 0.35, coat=0.4),
        date_d=mat('dates_d', (120, 56, 24), 0.35, coat=0.4),
        sandstone=banded_rock_mat('sandstone', (150, 86, 52), (222, 162, 108)),
        redrock=banded_rock_mat('redrock', (124, 54, 36), (210, 122, 76)),
        rock_g=mat('desert_rock', (150, 120, 96), 0.9, bump=0.8, bump_scale=10),
        cactus=mat('cactus', (70, 120, 70), 0.55, sss=0.05, bump=0.2),
        spine=mat('cactus_spine', (236, 226, 196), 0.5),
        tumble=mat('tumbleweed', (170, 132, 84), 0.9),
        rug=stripe_mat('rug', [(170, 40, 44), (236, 180, 70), (30, 70, 120), (236, 180, 70)], 5.0, 'X'),
        pillow=mat('pillow', (60, 110, 160), 0.8, sheen=0.8, bump=0.2),
        crystal=mat('crystal', (120, 230, 255), 0.05, emit=2.2, coat=1.0),
        crystal2=mat('crystal2', (200, 140, 255), 0.05, emit=1.8, coat=1.0),
        cave=banded_rock_mat('cave_rock', (44, 36, 56), (98, 80, 104)),
        cavefloor=mat('cave_floor', (84, 74, 80), 0.75, bump=1.0, bump_scale=14),
        dark=mat('cave_dark', (10, 8, 10), 1.0),
        falls=mat('waterfall', (220, 245, 255), 0.1, emit=0.6),
    )


# ---------------------------------------------------------------- ground heightfield (oasis flat, dunes, sled dune, corridor)
def ground_h(x, y):
    if x > 300.0:                       # the cave set has its own flat floor
        return 0.0
    d = math.hypot(x - 1.0, y - 4.0)
    far = 2.4 * (math.sin(x * 0.055 + 1.6 * math.sin(y * 0.045)) + 1) * 0.5 + 1.6 * (math.sin(y * 0.085 + x * 0.025) + 1) * 0.5
    corridor = smoothstep(7.0, 20.0, abs(y - 0.5))
    oasis = smoothstep(11.0, 24.0, d)
    canyon = 1.0 - smoothstep(130.0, 142.0, x)
    h = far * max(corridor, 0.0) * oasis * canyon
    h += 0.25 * math.sin(x * 0.21) * math.sin(y * 0.17) * oasis        # soft swells everywhere outside the oasis
    # the big sled dune across the path: gentle windward side 36->52, long smooth lee slope 52->74
    if 30 < x < 80:
        if x <= 52:
            s = smoothstep(34.0, 52.0, x)
        else:
            s = 1.0 - smoothstep(52.0, 75.0, x) ** 0.9
        h += 9.0 * s * (1.0 - smoothstep(14.0, 34.0, abs(y)))
    # the pond bowl
    pr = math.hypot((x - 1.5) / 3.9, (y - 5.6) / 2.8)
    if pr < 1.25:
        h -= 0.45 * (1.0 - smoothstep(0.55, 1.2, pr))
    return h


def build_ground():
    xs = [-70 + 0.6 * i for i in range(int(265 / 0.6))]
    ys = [-55 + 0.6 * j for j in range(int(125 / 0.6))]
    verts, faces = [], []
    nx, ny = len(xs), len(ys)
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            verts.append((x, y, ground_h(x, y)))
    for i in range(nx - 1):
        for j in range(ny - 1):
            a = i * ny + j
            faces.append((a, a + ny, a + ny + 1, a + 1))
    g = mk('ground', verts, faces, M['sand'])
    W['ground'] = g
    # far horizon ring of dunes so no edge is ever seen
    for k in range(18):
        a = k / 18 * 2 * math.pi
        cx, cy = 60 + 230 * math.cos(a), 5 + 170 * math.sin(a)
        ball('horizon_dune%d' % k, (cx, cy, -9), (60, 45, 13 + 4 * math.sin(k * 1.7)), M['sand_far'], seg=16)   # low, no sparkle


# ---------------------------------------------------------------- date palm (real fronds with leaflets, dates, bark rings)
def palm(name, x, y, h, lean=(0.15, 0.05), seed=0, nfr=15, dry=2):
    rnd = random.Random(seed)
    root = empty(name, (x, y, ground_h(x, y) - 0.05))
    # trunk: curved, ring-scaled segments (diamond 'pineapple' bark look comes from the bumpy rings)
    N, R = 26, 10
    verts, faces = [], []
    pts = []
    for i in range(N + 1):
        u = i / N
        px = lean[0] * h * u * u
        py = lean[1] * h * u * u
        pz = h * u
        pts.append(Vector((px, py, pz)))
        base_r = 0.26 * (1.0 - 0.35 * u) + 0.06 * (1 - u) ** 6
        ring_r = base_r * (1.0 + 0.09 * ((i % 2) * 2 - 1))
        for k in range(R):
            a = 2 * math.pi * k / R + (0.3 if i % 2 else 0.0)
            verts.append((px + ring_r * math.cos(a), py + ring_r * math.sin(a), pz))
    for i in range(N):
        for k in range(R):
            a, b2 = i * R + k, i * R + (k + 1) % R
            faces.append((a, b2, b2 + R, a + R))
    tr = mk(name + '_trunk', verts, faces, M['bark'], root)
    smooth(tr, 1)
    top = pts[-1]
    crown = empty(name + '_crown', tuple(top), root)
    W.setdefault('palm_crowns', []).append((crown, root))
    drive(crown, 'rotation_euler', 0, '0.025*sin(frame*0.045+%.2f)' % (seed * 1.3))
    drive(crown, 'rotation_euler', 1, '0.02*sin(frame*0.037+%.2f)' % (seed * 2.1))
    ball(name + '_boot', (0, 0, -0.05), (0.32, 0.32, 0.3), M['bark_d'], crown, seg=16)
    fronds = []
    for f in range(nfr):
        az = 2 * math.pi * f / nfr + rnd.uniform(-0.15, 0.15)
        tier = f % 3
        elev = (0.75, 0.25, -0.25)[tier] + rnd.uniform(-0.12, 0.12)
        L = h * 0.5 + rnd.uniform(-0.25, 0.3)
        is_dry = f >= nfr - dry
        fr_o = frond(name + '_frond%d' % f, L, elev, M['frond_dry'] if is_dry else M['frond'], rnd, droop=1.4 if is_dry else 0.55)
        fr_o.parent = crown
        fr_o.rotation_euler = (0, 0, az)
        if is_dry:
            fr_o.rotation_euler = (0, 0.9, az)
        drive(fr_o, 'rotation_euler', 1, '%.3f+0.05*sin(frame*0.11+%.2f)' % (0.9 if is_dry else 0.0, f * 1.7 + seed))
        fronds.append(fr_o)
    # dates hanging under the crown
    for c in range(3):
        a = 2 * math.pi * c / 3 + rnd.uniform(0, 1)
        cl = empty(name + '_dates%d' % c, (0.28 * math.cos(a), 0.28 * math.sin(a), -0.25), crown)
        for d in range(26):
            u = rnd.uniform(0, 1)
            ball(name + '_date%d_%d' % (c, d), (0.12 * math.cos(a) * u + rnd.uniform(-0.07, 0.07),
                                               0.12 * math.sin(a) * u + rnd.uniform(-0.07, 0.07), -0.05 - 0.45 * u),
                 (0.032, 0.032, 0.045), M['date'] if d % 3 else M['date_d'], cl, seg=10, sub=0)
        tube(name + '_stalk%d' % c, (0, 0, 0.1), (0.12 * math.cos(a), 0.12 * math.sin(a), -0.5), 0.015, 0.008, M['bark_d'], cl, sub=0, verts=6)
    W.setdefault('palms', []).append(dict(root=root, crown=crown, fronds=fronds, top=Vector((x, y, 0)) + top, h=h))
    return root


def frond(name, L, elev, m, rnd, droop=0.55):
    """one palm frond: arched spine + two rows of drooping leaflets (V-shape), origin at the crown"""
    verts, faces = [], []
    NS = 34
    spine = []
    for i in range(NS + 1):
        u = i / NS
        xx = L * u * math.cos(elev * (1 - u))
        zz = L * u * math.sin(elev) * (1 - u * 0.4) - droop * L * 0.35 * u * u
        spine.append(Vector((xx, 0, zz)))
    # spine (thin flat strip)
    for i in range(NS + 1):
        w = 0.025 * (1 - i / NS) + 0.006
        p = spine[i]
        verts += [(p.x, -w, p.z + 0.01), (p.x, w, p.z + 0.01)]
    for i in range(NS):
        a = 2 * i
        faces.append((a, a + 2, a + 3, a + 1))
    # leaflets
    for i in range(3, NS):
        u = i / NS
        p = spine[i]
        t = (spine[min(NS, i + 1)] - spine[i - 1]).normalized()
        ln = (0.15 + 0.62 * math.sin(math.pi * min(1.0, u * 1.05)) ** 0.7) * (L / 3.0) * rnd.uniform(0.85, 1.1)
        for side in (-1, 1):
            out = Vector((0, side, 0))
            dirv = (out * 0.82 + t * 0.45 + Vector((0, 0, -0.35))).normalized()
            wv = t * 0.035
            base = len(verts)
            segs = 3
            for s in range(segs + 1):
                q = s / segs
                c = p + dirv * ln * q + Vector((0, 0, -0.12 * ln * q * q))
                ww = 0.6 * (1 - q) + 0.15
                verts += [tuple(c - wv * ww), tuple(c + wv * ww)]
            for s in range(segs):
                a = base + 2 * s
                faces.append((a, a + 2, a + 3, a + 1))
    o = mk(name, verts, faces, m)
    return o


# ---------------------------------------------------------------- pond, reeds, lilies, lotus
def build_pond():
    cx, cy, rx, ry = 1.5, 5.6, 3.9, 2.8
    rnd = random.Random(7)
    n = 72
    rad = [1.0 + 0.07 * math.sin(k * 0.6) + 0.05 * math.sin(k * 1.9 + 1) for k in range(n)]
    verts = [(cx, cy, -0.06)] + [(cx + rx * rad[k] * math.cos(2 * math.pi * k / n), cy + ry * rad[k] * math.sin(2 * math.pi * k / n), -0.06)
                                 for k in range(n)]
    faces = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    wtr = mk('pond_water', verts, faces, M['water'])
    smooth(wtr, 2)
    W['pond'] = dict(c=Vector((cx, cy, -0.06)), rx=rx, ry=ry, obj=wtr)
    # wet sand ring + bed
    rv, rf = [], []
    for k in range(n):
        a = 2 * math.pi * k / n
        for s in (1.0, 1.22):
            rv.append((cx + rx * rad[k] * s * math.cos(a), cy + ry * rad[k] * s * math.sin(a), 0.0))
    for k in range(n):
        a, b2 = 2 * k, 2 * ((k + 1) % n)
        rf.append((a, b2, b2 + 1, a + 1))
    ring_o = mk('wet_ring', rv, rf, M['wetsand'])
    for v in ring_o.data.vertices:
        v.co.z = ground_h(v.co.x, v.co.y) + 0.012
    bed = mk('pond_bed', [(x, y, -0.42) for (x, y, z) in verts], faces, M['pondbed'])
    # reed clumps along the far shore
    for i, a in enumerate((1.9, 2.3, 2.8, 3.3, 0.7, 0.3, 5.9)):
        px, py = cx + rx * 1.05 * math.cos(a), cy + ry * 1.05 * math.sin(a)
        reeds('reeds%d' % i, px, py, rnd, cattails=(i % 2 == 0))
    # lily pads + lotus flowers floating
    for i in range(11):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(0.25, 0.85)
        px, py = cx + rx * rr * math.cos(a), cy + ry * rr * math.sin(a)
        lily_pad('lily%d' % i, px, py, rnd.uniform(0.18, 0.32), rnd.uniform(0, 6.28))
        if i % 4 == 0:
            lotus('lotus%d' % i, px + 0.05, py + 0.02, 0.13)


def reeds(name, x, y, rnd, n=28, cattails=True):
    root = empty(name, (x, y, ground_h(x, y)))
    verts, faces = [], []
    for b in range(n):
        ox, oy = rnd.uniform(-0.35, 0.35), rnd.uniform(-0.3, 0.3)
        hgt = rnd.uniform(0.7, 1.5)
        lean = Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), 0))
        base = len(verts)
        for s in range(6):
            q = s / 5
            c = Vector((ox, oy, 0)) + lean * q * q + Vector((0, 0, hgt * q))
            w = 0.018 * (1 - q) + 0.002
            verts += [(c.x - w, c.y, c.z), (c.x + w, c.y, c.z)]
        for s in range(5):
            a = base + 2 * s
            faces.append((a, a + 2, a + 3, a + 1))
        if cattails and b % 5 == 0:
            top = Vector((ox, oy, 0)) + lean + Vector((0, 0, hgt))
            ball(name + '_cat%d' % b, tuple(top + Vector((0, 0, 0.08))), (0.03, 0.03, 0.11), M['cattail'], root, seg=10, sub=0)
    o = mk(name + '_blades', verts, faces, M['reed'], root)
    drive(root, 'rotation_euler', 0, '0.04*sin(frame*0.09+%.2f)' % rnd.uniform(0, 6))
    drive(root, 'rotation_euler', 1, '0.03*sin(frame*0.07+%.2f)' % rnd.uniform(0, 6))
    return root


def lily_pad(name, x, y, r, rot):
    n = 24
    verts = [(0, 0, 0)] + [(r * math.cos(a), r * math.sin(a), 0.004 * math.sin(3 * a)) for a in
                           [0.25 + (2 * math.pi - 0.5) * k / (n - 1) for k in range(n)]]
    faces = [(0, k, k + 1) for k in range(1, n)]
    o = mk(name, verts, faces, M['lily'])
    o.location = (x, y, -0.05)
    o.rotation_euler = (0, 0, rot)
    drive(o, 'location', 2, '-0.05+0.006*sin(frame*0.06+%.2f)' % rot)       # bobbing on the moving water
    drive(o, 'rotation_euler', 2, '%.3f+0.06*sin(frame*0.03+%.2f)' % (rot, rot))
    return o


def lotus(name, x, y, s):
    root = empty(name, (x, y, -0.04))
    for ring_i, (cnt, tilt, sz) in enumerate(((8, 0.9, 1.0), (6, 0.45, 0.8))):
        for k in range(cnt):
            a = 2 * math.pi * k / cnt + ring_i * 0.4
            pv = empty(name + '_pv%d_%d' % (ring_i, k), (0, 0, 0.02), root)
            pv.rotation_euler = (0, tilt, a)
            ball(name + '_p%d_%d' % (ring_i, k), (s * 0.55 * sz, 0, s * 0.1), (s * 0.55 * sz, s * 0.22 * sz, s * 0.08), M['lotus'], pv, seg=12)
    ball(name + '_c', (0, 0, s * 0.18), (s * 0.22, s * 0.22, s * 0.12), M['lotus_c'], root, seg=12)
    drive(root, 'location', 2, '-0.04+0.006*sin(frame*0.06+%.2f)' % x)
    return root


# ---------------------------------------------------------------- rocks, bushes, rug, cacti, arch, mesas, canyon, cave
def rock(name, x, y, s, m=None, seed=0, z=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(x, y, (ground_h(x, y) if z is None else z) + s * 0.25))
    o = bpy.context.active_object
    o.name = name
    rnd = random.Random(seed)
    o.scale = (s * rnd.uniform(0.9, 1.4), s * rnd.uniform(0.8, 1.2), s * rnd.uniform(0.55, 0.8))
    o.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
    tx = bpy.data.textures.new(name + '_tx', 'VORONOI')
    tx.noise_scale = 0.6
    dp = o.modifiers.new('d', 'DISPLACE')
    dp.texture = tx
    dp.strength = 0.25
    smooth(o, 1)
    o.data.materials.append(m or M['sandstone'])
    return o


def bush(name, x, y, s, seed=0, flowers=True):
    rnd = random.Random(seed)
    root = empty(name, (x, y, ground_h(x, y)))
    for k in range(9):
        ball(name + '_b%d' % k, (rnd.uniform(-0.5, 0.5) * s, rnd.uniform(-0.4, 0.4) * s, (0.35 + rnd.uniform(0, 0.4)) * s),
             (0.45 * s, 0.42 * s, 0.38 * s), M['bush'], root, seg=14)
    if flowers:
        for k in range(36):
            a, b2 = rnd.uniform(0, 6.28), rnd.uniform(0.2, 1.3)
            ball(name + '_f%d' % k, (0.7 * s * math.cos(a) * math.sin(b2), 0.6 * s * math.sin(a) * math.sin(b2), (0.45 + 0.5 * math.cos(b2)) * s),
                 (0.045 * s, 0.045 * s, 0.03 * s), M['flower'], root, seg=8, sub=0)
    drive(root, 'rotation_euler', 1, '0.015*sin(frame*0.08+%.2f)' % seed)
    return root


def cactus(name, x, y, h, seed=0):
    rnd = random.Random(seed)
    root = empty(name, (x, y, ground_h(x, y) - 0.1))

    def ribbed(nm, p0, p1, r):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=r, depth=1.0)
        o = bpy.context.active_object
        o.name = nm
        bm = bmesh.new()
        bm.from_mesh(o.data)
        for v in bm.verts:
            a = math.atan2(v.co.y, v.co.x)
            k = 1.0 + 0.09 * math.cos(8 * a)                       # 8 ribs
            v.co.x *= k
            v.co.y *= k
        bm.to_mesh(o.data)
        bm.free()
        d = Vector(p1) - Vector(p0)
        o.scale = (1, 1, d.length)
        o.location = (Vector(p0) + Vector(p1)) / 2
        o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        o.data.materials.append(M['cactus'])
        smooth(o, 1)
        o.parent = root
        ball(nm + '_cap', tuple(Vector(p1)), (r, r, r * 0.9), M['cactus'], root, seg=16)
        return o
    ribbed(name + '_main', (0, 0, 0), (0, 0, h), 0.22)
    for side, hz in ((-1, 0.45), (1, 0.6)):
        a0 = (0, 0, h * hz)
        a1 = (side * 0.55, 0, h * hz + 0.05)
        ribbed(name + '_armb%d' % side, a0, a1, 0.13)
        ribbed(name + '_arm%d' % side, a1, (side * 0.6, 0, h * hz + h * 0.32), 0.13)
    return root


def rock_arch(name, x, y, R=6.0):
    pts = []
    for k in range(13):
        a = math.pi * k / 12
        pts.append(Vector((x + R * math.cos(a), y, R * 0.9 * math.sin(a))))
    for k in range(12):
        tube(name + '_s%d' % k, tuple(pts[k] + Vector((0, 0, -0.5 if k in (0,) else 0))), tuple(pts[k + 1]),
             1.6 - 0.5 * math.sin(math.pi * k / 12), 1.6 - 0.5 * math.sin(math.pi * (k + 1) / 12), M['sandstone'], sub=1, verts=12)


def mesa(name, x, y, w, d, h, m=None):
    """a desert butte: a TAPERED, irregular rock column (never a box) - wider foot, narrower ragged top"""
    rnd = random.Random(sum(ord(ch) * (i + 1) for i, ch in enumerate(name)))   # deterministic (hash() changes per run)
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.5, depth=1.0, location=(x, y, h / 2 - 1))
    o = bpy.context.active_object
    o.name = name
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.5], cuts=6)
    jit = {}
    for v in bm.verts:
        key = round(math.atan2(v.co.y, v.co.x), 3)
        jit.setdefault(key, rnd.uniform(0.86, 1.12))
        u = v.co.z + 0.5                                      # 0 at the foot, 1 at the top
        taper = 1.08 - 0.28 * u + 0.05 * math.sin(u * 9 + key * 3)
        if abs(v.co.x) + abs(v.co.y) > 1e-6:
            v.co.x *= taper * jit[key]
            v.co.y *= taper * jit[key]
        if u > 0.99:
            v.co.z += rnd.uniform(-0.04, 0.03)               # ragged top
    bm.to_mesh(o.data)
    bm.free()
    o.scale = (w, d, h)
    tx = bpy.data.textures.new(name + '_tx', 'CLOUDS')
    tx.noise_scale = 0.25
    dp = o.modifiers.new('d', 'DISPLACE')
    dp.texture = tx
    dp.strength = 0.06
    smooth(o, 1)
    o.data.materials.append(m or M['redrock'])
    return o



def tumbleweed(name, r=0.35, seed=0):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(0, 0, -50))
    o = bpy.context.active_object
    o.name = name
    rnd = random.Random(seed)
    for v in o.data.vertices:
        v.co *= rnd.uniform(0.75, 1.15)
    wf = o.modifiers.new('wire', 'WIREFRAME')
    wf.thickness = 0.018
    wf.use_replace = True
    o.data.materials.append(M['tumble'])
    o2 = o.copy()
    o2.data = o.data.copy()
    link(o2)
    o2.parent = o
    o2.scale = (0.7, 0.7, 0.7)
    o2.rotation_euler = (0.6, 0.4, 0.2)
    return o


def build_canyon():
    """two layered red cliffs make a corridor (x 140-182), the end wall has the dark cave door; mesas far away"""
    for side in (-1, 1):
        for k in range(6):
            x = 142 + 8 * k
            mesa('cliff%d_%d' % (side, k), x, side * (11 + 1.5 * math.sin(k * 1.3)), 9, 6, 14 + 3 * math.sin(k * 2.1))
    end = mesa('cliff_end', 188, 0, 6, 34, 18)
    # cave door: an arch of rock + a deep dark opening (the interior is its own set, reached by a cut)
    for k in range(9):
        a = math.pi * k / 8
        tube('cavearch%d' % k, (184.6, 2.4 * math.cos(a), 2.9 * math.sin(a) + 0.1),
             (184.6, 2.4 * math.cos(math.pi * (k + 1) / 8), 2.9 * math.sin(math.pi * (k + 1) / 8) + 0.1), 0.55, 0.55, M['redrock'], sub=1, verts=10)
    n = 20
    v = [(184.8, 0, 0)] + [(184.8, 2.2 * math.cos(math.pi * k / n), 2.7 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    mk('cave_door', v, [(0, k, k + 1) for k in range(1, n + 1)], M['dark'], smooth_shade=False)
    for i, (x, y, w, d, h) in enumerate(((120, 70, 30, 18, 26), (175, 62, 24, 20, 32), (215, 30, 20, 26, 22), (95, -70, 26, 18, 20),
                                         (200, -60, 30, 24, 28))):
        mesa('mesa%d' % i, x, y, w, d, h)


def build_cave():
    """crystal cave interior (separate set at x 400): dome of dark rock, glowing crystal clusters, tiny waterfall + pool"""
    cx, cy = 400.0, 0.0
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=7.0, location=(cx, cy, -0.5))
    dome = bpy.context.active_object
    dome.name = 'cave_dome'
    dome.scale = (1.3, 1.0, 0.8)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.flip_normals()
    bpy.ops.object.mode_set(mode='OBJECT')
    tx = bpy.data.textures.new('cave_tx', 'VORONOI')
    tx.noise_scale = 1.2
    dp = dome.modifiers.new('d', 'DISPLACE')
    dp.texture = tx
    dp.strength = 0.6
    smooth(dome, 1)
    dome.data.materials.append(M['cave'])
    bpy.ops.mesh.primitive_plane_add(size=24, location=(cx, cy, 0.0))
    fl = bpy.context.active_object
    fl.name = 'cave_floor'
    fl.data.materials.append(M['cavefloor'])
    rk = random.Random(23)
    for i in range(26):                                     # loose stones on the cave floor, away from the acting area
        a = rk.uniform(0, 2 * math.pi)
        rr = rk.uniform(4.8, 7.4)
        if (math.cos(a) < 0.2 and math.sin(a) < 0.1) or (abs(math.cos(a)) < 0.45 and math.sin(a) > 0):
            continue                                        # keep the entrance path and the pool clear
        rock('cstone%d' % i, cx + rr * math.cos(a), cy + rr * 0.8 * math.sin(a), rk.uniform(0.12, 0.45), M['cave'], seed=300 + i)
    rnd = random.Random(11)
    for i in range(16):
        a = rnd.uniform(0.3, 2.85) if i % 2 else rnd.uniform(3.4, 6.0)
        rr = rnd.uniform(4.0, 6.5)
        crystal_cluster('crys%d' % i, cx + rr * math.cos(a), cy + rr * 0.75 * math.sin(a) + 1.5, rnd, M['crystal'] if i % 3 else M['crystal2'])
    # waterfall from a crack in the back wall into a small pool
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(cx + 0.5, cy + 5.2, 2.4))
    wf = bpy.context.active_object
    wf.name = 'cave_falls'
    wf.scale = (0.5, 1, 2.4)
    wf.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.subdivide(number_cuts=12)
    bpy.ops.object.mode_set(mode='OBJECT')
    for v in wf.data.vertices:                              # bulge out of the wall and spread at the bottom
        v.co.z += 0.12 * math.sin((v.co.y + 0.5) * math.pi)
        v.co.x *= 1.0 + 0.5 * (0.5 - v.co.y)
    wf.data.materials.append(falls_mat())
    W['cave'] = dict(c=Vector((cx, cy, 0)))
    bpy.ops.mesh.primitive_circle_add(vertices=40, radius=1.4, fill_type='NGON', location=(cx + 0.5, cy + 4.3, 0.03))
    pool = bpy.context.active_object
    pool.name = 'cave_pool'
    pool.data.materials.append(M['water'])
    fl = bpy.data.lights.new('cave_fill', 'AREA')          # soft cool fill so faces read in the cave
    fl.energy = 900
    fl.size = 6
    fl.color = (0.75, 0.85, 1.0)
    flo = link(bpy.data.objects.new('cave_fill', fl))
    flo.location = (cx, cy - 1.0, 4.6)
    for i, (x, y, z, col, en) in enumerate(((cx - 3, cy + 2, 2.5, (0.5, 0.9, 1.0), 600), (cx + 3.5, cy + 1, 2.0, (0.8, 0.6, 1.0), 500),
                                            (cx, cy - 2, 4.0, (0.7, 0.85, 1.0), 450), (cx + 1.0, cy + 3.0, 1.2, (0.6, 0.9, 1.0), 220))):
        L = bpy.data.lights.new('cave_light%d' % i, 'POINT')
        L.energy = en
        L.color = col
        L.shadow_soft_size = 1.0
        lo = link(bpy.data.objects.new('cave_light%d' % i, L))
        lo.location = (x, y, z)


def falls_mat():
    """moving water streaks: wave bands scrolled by a frame driver, see-through between the streaks"""
    m = bpy.data.materials.new('waterfall_flow')
    m.use_nodes = True
    if hasattr(m, 'blend_method'):
        m.blend_method = 'BLEND'
    if hasattr(m, 'surface_render_method'):
        m.surface_render_method = 'BLENDED'
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (0.75, 0.9, 1.0, 1)
    b.inputs['Roughness'].default_value = 0.05
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (14.0, 1.2, 1.0)        # long thin vertical streaks
    nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
    fc = mp.inputs['Location'].driver_add('default_value', 1)
    fc.driver.expression = 'frame * 0.06'                       # streaks fall down
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3.0
    nz.inputs['Detail'].default_value = 6.0
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.38
    ramp.color_ramp.elements[0].color = (0.45, 0.45, 0.45, 1)
    ramp.color_ramp.elements[1].position = 0.68
    ramp.color_ramp.elements[1].color = (0.95, 0.95, 0.95, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')                 # soft sides: no hard rectangle edge
    nt.links.new(tc.outputs['UV'], sep.inputs['Vector'])
    m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'SUBTRACT'; m1.inputs[1].default_value = 0.5
    nt.links.new(sep.outputs['X'], m1.inputs[0])
    m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'ABSOLUTE'
    nt.links.new(m1.outputs[0], m2.inputs[0])
    m3 = nt.nodes.new('ShaderNodeMath'); m3.operation = 'MULTIPLY_ADD'; m3.inputs[1].default_value = -2.0; m3.inputs[2].default_value = 1.0
    nt.links.new(m2.outputs[0], m3.inputs[0])
    m4 = nt.nodes.new('ShaderNodeMath'); m4.operation = 'POWER'; m4.inputs[1].default_value = 0.6; m4.use_clamp = True
    nt.links.new(m3.outputs[0], m4.inputs[0])
    m5 = nt.nodes.new('ShaderNodeMath'); m5.operation = 'MULTIPLY'
    nt.links.new(ramp.outputs['Color'], m5.inputs[0])
    nt.links.new(m4.outputs[0], m5.inputs[1])
    nt.links.new(m5.outputs[0], b.inputs['Alpha'])
    em = 'Emission Color' if 'Emission Color' in b.inputs else 'Emission'
    b.inputs[em].default_value = (0.6, 0.85, 1.0, 1)
    if 'Emission Strength' in b.inputs:
        b.inputs['Emission Strength'].default_value = 0.35
    return m


def crystal_cluster(name, x, y, rnd, m):
    root = empty(name, (x, y, 0))
    for k in range(rnd.randint(4, 7)):
        h = rnd.uniform(0.4, 1.4)
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.12 * h + 0.05, radius2=0.0, depth=h)
        o = bpy.context.active_object
        o.name = name + '_%d' % k
        o.location = (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), h / 2)
        o.rotation_euler = (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), rnd.uniform(0, 6))
        o.data.materials.append(m)
        o.parent = root


# ---------------------------------------------------------------- sky, sun, stars, haze  (light cycle keyed by the episode)
def build_sky():
    w = bpy.data.worlds.new('desert_sky')
    SC.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get('Background')
    out = nt.nodes.get('World Output')
    sk = nt.nodes.new('ShaderNodeTexSky')
    for st in ('MULTIPLE_SCATTERING', 'SINGLE_SCATTERING', 'NISHITA'):
        try:
            sk.sky_type = st
            break
        except Exception:
            pass
    for k, v in (('sun_elevation', math.radians(20)), ('sun_rotation', math.radians(120)), ('altitude', 200),
                 ('air_density', 1.0), ('dust_density', 2.5), ('aerosol_density', 2.5), ('sun_disc', True)):
        try:
            setattr(sk, k, v)
        except Exception:
            pass
    # night: dark blue + stars (voronoi points) mixed in by a keyed factor
    tc = nt.nodes.new('ShaderNodeTexCoord')
    vo = nt.nodes.new('ShaderNodeTexVoronoi')
    vo.inputs['Scale'].default_value = 260.0
    try:
        vo.feature = 'DISTANCE_TO_EDGE'
    except Exception:
        pass
    nt.links.new(tc.outputs['Generated'], vo.inputs['Vector'])
    sr = nt.nodes.new('ShaderNodeMapRange')
    sr.inputs['From Min'].default_value = 0.0
    sr.inputs['From Max'].default_value = 0.04
    sr.inputs['To Min'].default_value = 1.0
    sr.inputs['To Max'].default_value = 0.0
    nt.links.new(vo.outputs['Distance'], sr.inputs['Value'])
    night = nt.nodes.new('ShaderNodeMix')
    night.data_type = 'RGBA'
    night.inputs[6].default_value = (0.006, 0.01, 0.035, 1)
    night.inputs[7].default_value = (1.0, 0.95, 0.85, 1)
    nt.links.new(sr.outputs['Result'], night.inputs[0])
    mixn = nt.nodes.new('ShaderNodeMix')
    mixn.data_type = 'RGBA'
    nt.links.new(sk.outputs['Color'], mixn.inputs[6])
    nt.links.new(night.outputs[2], mixn.inputs[7])
    mixn.inputs[0].default_value = 0.0
    nt.links.new(mixn.outputs[2], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.45
    # NOTE: no world volume - in EEVEE (4.2+) a world volume absorbs the whole sky + sun (v1 test frames were black)
    sun = bpy.data.lights.new('sun', 'SUN')
    sun.energy = 4.0
    sun.color = (1.0, 0.92, 0.8)
    sun.angle = math.radians(1.5)
    so = link(bpy.data.objects.new('sun', sun))
    fill = bpy.data.lights.new('skyfill', 'SUN')
    fill.energy = 0.6
    fill.color = (0.6, 0.75, 1.0)
    fo = link(bpy.data.objects.new('skyfill', fill))
    fo.rotation_euler = (math.radians(40), 0, math.radians(300))
    fill.use_shadow = False
    moon = bpy.data.lights.new('moon', 'SUN')
    moon.energy = 0.0
    moon.color = (0.6, 0.72, 1.0)
    mo = link(bpy.data.objects.new('moon', moon))
    mo.rotation_euler = (math.radians(50), 0, math.radians(40))
    W.update(sky=sk, sky_bg=bg, sky_night=mixn, sun=so, sun_l=sun, fill=fill, moon=moon)


def daylight(fr, elev, azim=120.0, sun_e=4.0, sun_col=(1.0, 0.92, 0.8), sky=0.45, night=0.0, moon=0.0, fill=0.6):
    """key the whole light cycle: sun elevation/azimuth (deg), sun strength/colour, sky strength, night stars, moonlight"""
    sk = W['sky']
    try:
        sk.sun_elevation = math.radians(max(-2.0, elev))
        sk.keyframe_insert('sun_elevation', frame=fr)
        sk.sun_rotation = math.radians(azim)
        sk.keyframe_insert('sun_rotation', frame=fr)
    except Exception:
        pass
    so = W['sun']
    so.rotation_euler = (math.radians(90 - elev), 0, math.radians(azim + 90))
    so.keyframe_insert('rotation_euler', frame=fr)
    W['sun_l'].energy = sun_e
    W['sun_l'].keyframe_insert('energy', frame=fr)
    W['sun_l'].color = sun_col
    W['sun_l'].keyframe_insert('color', frame=fr)
    W['sky_bg'].inputs['Strength'].default_value = sky
    W['sky_bg'].inputs['Strength'].keyframe_insert('default_value', frame=fr)
    W['sky_night'].inputs[0].default_value = night
    W['sky_night'].inputs[0].keyframe_insert('default_value', frame=fr)
    W['moon'].energy = moon
    W['moon'].keyframe_insert('energy', frame=fr)
    W['fill'].energy = fill
    W['fill'].keyframe_insert('energy', frame=fr)


# ---------------------------------------------------------------- the whole world
def build_world():
    build_desert_mats()
    build_ground()
    build_sky()
    build_pond()
    for i, (x, y, h, lx, ly) in enumerate(((-3.0, 2.4, 5.2, 0.16, -0.06), (-1.2, 9.0, 6.0, -0.05, 0.1), (4.8, 9.2, 5.6, 0.1, 0.08),
                                           (6.6, 3.0, 4.8, 0.18, -0.04), (-5.8, 7.2, 6.4, -0.14, 0.05), (2.6, 11.8, 7.0, 0.04, 0.1),
                                           (9.0, 6.6, 6.1, 0.15, 0.06), (-8.0, 1.4, 5.0, -0.18, -0.05), (11.5, -1.5, 5.4, 0.12, -0.1),
                                           (-11.0, 9.0, 6.6, -0.1, 0.1), (14.0, 9.5, 5.8, 0.1, 0.1), (-14.0, 2.0, 5.2, -0.1, 0.0))):
        palm('palm%d' % i, x, y, h, (lx, ly), seed=i + 3)
    W['hook_palm'] = W['palms'][0]
    # Dune's resting spot: striped rug + pillow under the hook palm, oleander bushes, rocks
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(-2.4, 0.6, ground_h(-2.4, 0.6) + 0.02))
    rg = bpy.context.active_object
    rg.name = 'rug'
    rg.scale = (2.4, 1.5, 1)
    rg.rotation_euler = (0, 0, 0.15)
    rg.data.materials.append(M['rug'])
    ball('pillow', (-3.3, 0.9, ground_h(-3.3, 0.9) + 0.1), (0.35, 0.25, 0.12), M['pillow'], seg=20)
    for i, (x, y, s) in enumerate(((-6.5, 3.8, 1.1), (5.5, 0.6, 0.9), (8.5, 10.5, 1.3), (-4.5, 11.5, 1.2), (12.0, 3.5, 1.0))):
        bush('bush%d' % i, x, y, s, seed=i + 20)
    for i, (x, y, s) in enumerate(((-1.6, 3.4, 0.35), (4.6, 7.8, 0.45), (-4.2, 5.5, 0.3), (3.2, 2.8, 0.25), (7.2, 8.2, 0.6),
                                   (-7.0, 9.0, 0.5), (1.0, 9.6, 0.3), (10.5, 2.0, 0.7))):
        rock('orock%d' % i, x, y, s, seed=i)
    # dunes zone
    rock_arch('arch', 64.0, -16.0, 6.5)
    for i, (x, y, h) in enumerate(((40, -7, 2.6), (44, 8, 3.4), (82, 9, 3.0), (96, -8, 3.8), (118, 7, 2.8), (128, -6, 3.2), (24, -9, 2.4))):
        cactus('cactus%d' % i, x, y, h, seed=i)
    for i in range(26):
        rnd = random.Random(100 + i)
        x, y = rnd.uniform(20, 135), rnd.uniform(-22, 22)
        if abs(y) > 3.0:
            rock('drock%d' % i, x, y, rnd.uniform(0.3, 1.2), M['rock_g'], seed=100 + i)
    build_canyon()
    build_cave()
    W['tumbleweeds'] = [tumbleweed('tumbleweed%d' % i, 0.3 + 0.08 * i, seed=i) for i in range(3)]
    log('world built: %d objects' % len(bpy.data.objects))
