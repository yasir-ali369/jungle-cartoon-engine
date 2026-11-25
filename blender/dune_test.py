"""Jungle Zone - Blender 30 s TEST VIDEO (v13) with the approved v12 designs. (Design history below.)
Run: blender -b -P dune_test.py -- <out>  (JZ_FRAMES=90,330,560,760 -> only these frames)

CHARACTER DESIGN test (v9): Dune the camel + Pebble the penguin as a turnaround sheet
(front / 3-4 / side / back) in a grey studio + expression close-ups - exactly like the owner's reference sheets.
The design is checked here first; the story animation comes after the design is approved.

v9 fixes:
 * fur length: Blender grows hair = 4 x (normal speed + comb speed). v7/v8 combed with a big extra speed -> 2-3 m hair
   hanging to the ground ("potla"). Now the comb is part of the SAME length budget and fur sits on objects with scale 1.
 * Dune is a real 4-legged Bactrian camel (barrel body, two humps, S-neck, long legs) - shapes in jz_shapes.py.
 * Pebble is sleek like the reference: tall egg body, thin long flippers, white front, big eyes with light rings.

Run: blender -b -P design_test.py -- <output folder>
"""
import bpy
import math
import os
import sys
import time
import traceback
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jz_shapes  # noqa: E402

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(OUT)
FR = os.path.join(OUT, 'frames_v14')
os.makedirs(FR, exist_ok=True)
FPS = 30
DUR = 30.0
NF = int(DUR * FPS)
HQ = bool(os.environ.get('JZ_HQ'))          # render PC with a graphics card: full 1080p + more samples
RES = (1920, 1080) if HQ else (1280, 720)
NAME = os.environ.get('JZ_NAME') or 'JungleZone_Blender_Test'
PREV = os.path.join(OUT, 'preview')
LOG = open(os.path.join(OUT, 'blender_log.txt'), 'a', encoding='utf-8')


def log(*a):
    msg = ' '.join(str(x) for x in a)
    print(msg)
    LOG.write(msg + '\n')
    LOG.flush()


def F(t):
    return int(round(t * FPS)) + 1


bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
SC.render.fps = FPS
SC.frame_start, SC.frame_end = 1, NF
SC.render.resolution_x, SC.render.resolution_y = RES
SC.render.resolution_percentage = 100
COLL = SC.collection


def link(o):
    COLL.objects.link(o)
    return o


# ============================================================== materials
def lin(c):
    out = []
    for x in c[:3]:
        x = x / 255.0
        out.append(x / 12.92 if x < 0.04045 else ((x + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


def mat(name, col, rough=0.5, sss=0.0, sheen=0.0, coat=0.0, emit=0.0, bump=0.0, spec=0.5, bump_scale=180.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    c = lin(col)

    def put(k, v):
        if k in b.inputs:
            try:
                b.inputs[k].default_value = v
            except Exception:
                pass
    put('Base Color', c)
    put('Roughness', rough)
    put('Specular IOR Level', spec)
    if sss:
        put('Subsurface Weight', sss)
        put('Subsurface Radius', (0.6, 0.35, 0.25))
        put('Subsurface Scale', 0.04)
    if sheen:
        put('Sheen Weight', sheen * 0.3)
        put('Sheen Roughness', 0.5)
        put('Sheen Tint', c)
    if coat:
        put('Coat Weight', coat)
    if emit:
        put('Emission Color', c)
        put('Emission Strength', emit)
    if bump:
        tex = nt.nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = bump_scale
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        nt.links.new(tex.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


M = dict(
    camel=mat('camel', (196, 136, 74), 0.62, sss=0.05, sheen=0.7, bump=0.14),
    camel_l=mat('camel_light', (236, 202, 150), 0.6, sss=0.06, sheen=0.5, bump=0.1),
    camel_d=mat('camel_dark', (138, 90, 48), 0.65, sheen=0.4, bump=0.12),
    hair=mat('camel_hair', (104, 64, 36), 0.75, sheen=0.8, bump=0.35, bump_scale=90),
    lip=mat('lip', (186, 118, 96), 0.42, sss=0.2),
    mouth=mat('mouth_in', (120, 34, 44), 0.55),
    tongue=mat('tongue', (226, 84, 104), 0.3, sss=0.3),
    teeth=mat('teeth', (252, 250, 240), 0.22, coat=0.5),
    eye=mat('eye_white', (252, 252, 250), 0.12, coat=1.0, sss=0.05),
    iris_c=mat('iris_camel', (120, 70, 30), 0.3, coat=1.0),
    iris_p=mat('iris_peng', (50, 110, 220), 0.3, coat=1.0),
    pupil=mat('pupil', (8, 6, 6), 0.08, coat=1.0),
    shine=mat('shine', (255, 255, 255), 0.1, emit=5.0),
    dark=mat('dark', (36, 26, 22), 0.5),
    nose=mat('nose_dark', (70, 46, 36), 0.35, coat=0.4),
    peng=mat('peng_black', (30, 36, 58), 0.42, sheen=0.6, bump=0.08),
    peng_w=mat('peng_white', (248, 248, 250), 0.5, sss=0.08, sheen=0.4, bump=0.06),
    beak=mat('beak', (250, 140, 30), 0.32, coat=0.5, sss=0.1),
    cheek=mat('cheek', (250, 160, 180), 0.6),
    hat=mat('hat_blue', (40, 100, 214), 0.9, sheen=1.0, bump=0.4, bump_scale=60),
    scarf=mat('scarf_red', (210, 32, 44), 0.9, sheen=1.0, bump=0.4, bump_scale=60),
    snow=mat('snow', (246, 250, 255), 0.55, sss=0.25, bump=0.25, spec=0.6),
    ice=mat('ice', (180, 224, 250), 0.04, coat=1.0, spec=0.8),
    bark=mat('bark', (96, 66, 46), 0.85, bump=0.5),
    pine1=mat('pine1', (30, 92, 66), 0.7, sheen=0.3, bump=0.3),
    pine2=mat('pine2', (40, 108, 76), 0.7, sheen=0.3, bump=0.3),
    rock=mat('rock', (120, 124, 136), 0.8, bump=0.6),
    mount=mat('mount', (150, 168, 200), 0.9),
)


# ============================================================== simple shapes
def smooth(o, sub=1):
    for p in o.data.polygons:
        p.use_smooth = True
    if sub:
        md = o.modifiers.new('sub', 'SUBSURF')
        md.levels = 1
        md.render_levels = sub


WIND_FUR = []      # particle settings whose wave-kink is animated (wind ripples through the fur)


def add_fur(obj, m, length=0.02, count=4000, child=10, clump=0.3, rough=0.01, seed=1, lie=0.5, vg_len=None, vg_den=None,
            radius=0.0022, kink=0.002):
    """real strand fur (particle hair). LENGTH RULE: Blender grows a hair = 4 x |normal speed + comb speed| (hair_length is
    just 4 x normal_factor), so the comb (object_align) is taken out of the same budget: the strand is exactly `length` long,
    leaning `lie` (0 = straight out, 1 = lying flat downwards/backwards). The object must have scale 1 (fur_ball does that)."""
    try:
        if m.name not in [x.name for x in obj.data.materials if x]:
            obj.data.materials.append(m)
        mi = [x.name for x in obj.data.materials].index(m.name) + 1
        md = obj.modifiers.new('fur', 'PARTICLE_SYSTEM')
        ps = md.particle_system
        ps.seed = seed
        st = ps.settings
        st.type = 'HAIR'
        st.count = count
        st.emit_from = 'FACE'
        st.use_advanced_hair = True
        st.child_type = 'INTERPOLATED'
        k = length / 4.0
        out = 1.0 - 0.75 * lie
        down = Vector((0.0, 0.45 * lie, -1.0 * lie))
        tot = math.sqrt(out * out + down.length_squared)
        for kk, v in (('child_nbr', 3), ('child_percent', 3), ('rendered_child_count', child), ('clump_factor', clump),
                      ('clump_shape', -0.25), ('roughness_1', rough), ('roughness_1_size', 0.6), ('roughness_endpoint', rough * 0.5),
                      ('roughness_2', rough * 0.6), ('roughness_2_size', 1.0),
                      ('root_radius', 1.0), ('tip_radius', 0.15), ('radius_scale', radius), ('child_length', 1.0),
                      ('child_length_threshold', 0.25), ('use_hair_bspline', True),
                      ('kink', 'WAVE'), ('kink_amplitude', kink), ('kink_frequency', 2.0), ('kink_shape', 0.3),
                      ('material', mi), ('display_step', 3), ('render_step', 4),
                      ('normal_factor', k * out / tot), ('object_align_factor', tuple(x * k / tot for x in down)),
                      ('tangent_factor', 0.0), ('factor_random', 0.0)):
            if hasattr(st, kk):
                try:
                    setattr(st, kk, v)
                except Exception:
                    pass
        if vg_len:
            ps.vertex_group_length = vg_len
        if vg_den:
            ps.vertex_group_density = vg_den
        WIND_FUR.append(st)
        return md
    except Exception as e:
        log('fur failed on', obj.name, e)


def animate_wind(f0, f1):
    """wind: the fur wave grows/shrinks and travels (keyframed every 6 frames)"""
    for st in WIND_FUR:
        for fr in range(f0, f1 + 1, 6):
            t = fr / FPS
            st.kink_amplitude = 0.0015 + 0.0025 * (0.5 + 0.5 * math.sin(t * 1.7) * math.sin(t * 0.6 + 1.0))
            st.kink_frequency = 2.0 + 0.6 * math.sin(t * 0.9)
            try:
                st.keyframe_insert('kink_amplitude', frame=fr)
                st.keyframe_insert('kink_frequency', frame=fr)
            except Exception as e:
                log('wind key:', e)
                return


def empty(name, loc=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new(name, None))
    o.empty_display_size = 0.05
    o.location = loc
    if parent:
        o.parent = parent
    return o


def ball(name, loc, scale, m, parent=None, rot=(0, 0, 0), seg=24, sub=1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(8, seg // 2), radius=1.0, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.rotation_euler = rot
    o.location = loc
    o.data.materials.append(m)
    smooth(o, sub)
    if parent:
        o.parent = parent
    return o


def fur_ball(name, loc, scale, m, rot=(0, 0, 0), seg=28):
    """a ball whose scale/rotation are APPLIED (scale 1) - needed so particle fur gets its real length"""
    o = ball(name, loc, scale, m, rot=rot, seg=seg, sub=0)
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    md = o.modifiers.new('sub', 'SUBSURF')
    md.levels = 1
    md.render_levels = 1
    return o


def hair_mat(name, root, tip, rough=0.45):
    """fur strand material: darker at the root, lighter at the tip (Hair Info - Intercept), soft sheen"""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = mat(name, root, rough, sheen=0.6)
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    try:
        hi = nt.nodes.new('ShaderNodeHairInfo')
        cr = nt.nodes.new('ShaderNodeValToRGB')
        cr.color_ramp.elements[0].position = 0.0
        cr.color_ramp.elements[0].color = lin(root)
        cr.color_ramp.elements[1].position = 1.0
        cr.color_ramp.elements[1].color = lin(tip)
        nt.links.new(hi.outputs['Intercept'], cr.inputs['Fac'])
        nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    except Exception as e:
        log('hair_mat:', e)
    return m


def tube(name, p0, p1, r0, r1, m, parent=None, sub=1, verts=16):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r0, radius2=r1, depth=d.length, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(m)
    o.location = (p0 + p1) / 2
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    smooth(o, sub)
    if parent:
        o.parent = parent
    ball(name + '_c1', p1, (r1, r1, r1), m, parent, seg=12, sub=0)
    return o


def ring(name, loc, R, r, m, parent=None, sz=1.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=40, minor_segments=14, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = name
    o.location = loc
    o.rotation_euler = rot
    o.scale = (1, 1, sz)
    o.data.materials.append(m)
    smooth(o, 1)
    if parent:
        o.parent = parent
    return o


def cone(name, loc, r, h, m, parent=None, verts=24, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=0.0, depth=h, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = name
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(m)
    smooth(o, 0)
    if parent:
        o.parent = parent
    return o


# ============================================================== THE CHARACTER RIG (skin body + armature)
class Rig:
    """joints: {name: (pos, (rx, ry))}; bones: [(bone, parent_bone, head_joint, tail_joint)] (bone = edge of the skin graph,
    skin=False on a bone -> it moves things but adds no body volume)"""

    def __init__(self, name, joints, bones, body_mat, root_joint):
        self.name = name
        self.J = {k: Vector(v[0]) for k, v in joints.items()}
        # ---- one-piece body from the joint graph (Skin modifier -> Subdivision -> applied)
        sk_e = [(h, t) for (b, p, h, t, *opt) in bones if not (opt and opt[0] is False)]
        names = [k for k in joints if any(k in e for e in sk_e)]       # loose joints (flipper ends ...) make no blob
        idx = {k: i for i, k in enumerate(names)}
        edges = [(idx[h], idx[t]) for (h, t) in sk_e]
        me = bpy.data.meshes.new(name + '_skel')
        me.from_pydata([tuple(self.J[k]) for k in names], edges, [])
        body = link(bpy.data.objects.new(name + '_body', me))
        sk = body.modifiers.new('skin', 'SKIN')
        sk.use_smooth_shade = True
        try:
            sk.branch_smoothing = 0.6
        except Exception:
            pass
        if len(me.skin_vertices) == 0:
            bpy.context.view_layer.objects.active = body
            try:
                bpy.ops.mesh.customdata_skin_add()
            except Exception as e:
                log('skin layer:', e)
        for i, k in enumerate(names):
            rx, ry = joints[k][1]
            sv = me.skin_vertices[0].data[i]
            sv.radius = (rx, ry)
            sv.use_root = (k == root_joint)
        sub = body.modifiers.new('sub', 'SUBSURF')
        sub.levels = sub.render_levels = 2
        dg = bpy.context.evaluated_depsgraph_get()
        mesh = bpy.data.meshes.new_from_object(body.evaluated_get(dg))
        body.modifiers.clear()
        old = body.data
        body.data = mesh
        bpy.data.meshes.remove(old)
        mesh.materials.append(body_mat)
        for p in mesh.polygons:
            p.use_smooth = True
        self.body = body
        # ---- armature
        ad = bpy.data.armatures.new(name + '_arm')
        arm = link(bpy.data.objects.new(name, ad))
        self.arm = arm
        bpy.context.view_layer.objects.active = arm
        arm.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT')
        for (b, p, h, t, *opt) in bones:
            eb = ad.edit_bones.new(b)
            eb.head = self.J[h]
            eb.tail = self.J[t]
            eb.roll = 0.0
            if p:
                eb.parent = ad.edit_bones[p]
                eb.use_connect = False
        bpy.ops.object.mode_set(mode='OBJECT')
        for pb in arm.pose.bones:
            pb.rotation_mode = 'XYZ'
        # ---- smooth weights: each vertex follows its 2 nearest bones (inverse distance^4 blend)
        segs = [(b, Vector(ad.bones[b].head_local), Vector(ad.bones[b].tail_local)) for (b, p, h, t, *opt) in bones
                if not (len(opt) > 1 and opt[1] == 'noweight')]
        vg = {b: body.vertex_groups.new(name=b) for (b, _, _) in segs}
        for v in mesh.vertices:
            ds = []
            for (b, h, t) in segs:
                ht = t - h
                L2 = ht.length_squared or 1e-9
                u = max(0.0, min(1.0, (v.co - h).dot(ht) / L2))
                d = (v.co - (h + ht * u)).length
                ds.append((d, b))
            ds.sort()
            top = ds[:2]
            w = [1.0 / max(1e-4, d) ** 4 for d, _ in top]
            s = sum(w)
            for (d, b), wi in zip(top, w):
                vg[b].add([v.index], wi / s, 'REPLACE')
        md = body.modifiers.new('arm', 'ARMATURE')
        md.object = arm
        body.parent = arm
        md2 = body.modifiers.new('sub', 'SUBSURF')
        md2.levels = 0
        md2.render_levels = 1
        self.sign = {}

    # ----- a vertex group from per-bone values (blended with the skin weights): fur length / density maps
    def paint(self, name, per_bone, default=0.5, density=False):
        b = self.body
        g = b.vertex_groups.new(name=name)
        names = {vg.index: vg.name for vg in b.vertex_groups}
        for v in b.data.vertices:
            tot, acc = 0.0, 0.0
            for ge in v.groups:
                bn = names.get(ge.group)
                if bn in self.arm.data.bones:
                    tot += ge.weight
                    acc += ge.weight * per_bone.get(bn, default)
            val = acc / tot if tot > 0 else default
            if density:
                val = 1.0 if val > 0.08 else 0.0
            g.add([v.index], max(0.0, min(1.0, val)), 'REPLACE')
        return name

    # ----- attach a part to a bone: the part keeps its world rest position and then follows the bone
    def attach(self, obj, bone):
        bpy.context.view_layer.update()          # a just-created object's matrix_world is stale until an update!
        b = self.arm.data.bones[bone]
        Mb = self.arm.matrix_world @ b.matrix_local @ Matrix.Translation((0, b.length, 0))
        mw = obj.matrix_world.copy()
        obj.parent = self.arm
        obj.parent_type = 'BONE'
        obj.parent_bone = bone
        obj.matrix_parent_inverse = Mb.inverted()
        obj.matrix_world = mw
        return obj

    def pivot(self, name, loc, bone):
        e = empty(name, loc)
        bpy.context.view_layer.update()
        return self.attach(e, bone)

    # ----- calibrate rotation axes once (which way is 'forward' / 'outward' for each bone)
    def calibrate(self):
        vl = bpy.context.view_layer
        for pb in self.arm.pose.bones:
            vl.update()
            t0 = self.arm.matrix_world @ pb.tail
            pb.rotation_euler = (0.3, 0, 0)
            vl.update()
            t1 = self.arm.matrix_world @ pb.tail
            pb.rotation_euler = (0, 0, 0.3)
            vl.update()
            t2 = self.arm.matrix_world @ pb.tail
            pb.rotation_euler = (0, 0, 0)
            dy, dzv = (t1 - t0).y, (t1 - t0).z
            fwd = -1.0 if dy > 0 else 1.0                      # forward = towards -y (the face side)
            if abs(dy) < 1e-4:
                fwd = 1.0 if dzv > 0 else -1.0                 # horizontal bones: + = tip up
            side = 1.0 if (t2 - t0).x > 0 else -1.0            # + = tip towards +x
            self.sign[pb.name] = (fwd, side)
        vl.update()

    def rot(self, bone, fr, fwd=0.0, side=0.0, twist=0.0):
        """fwd: + bends the bone tip forward (towards the face side, -y); side: + moves the tip towards +x"""
        pb = self.arm.pose.bones[bone]
        sf, ss = self.sign.get(bone, (1.0, 1.0))
        pb.rotation_euler = (fwd * sf, twist, side * ss)
        pb.keyframe_insert('rotation_euler', frame=fr)

    def scale(self, bone, fr, s):
        pb = self.arm.pose.bones[bone]
        pb.scale = s if hasattr(s, '__len__') else (s, s, s)
        pb.keyframe_insert('scale', frame=fr)

    def head_world(self, off=(0, 0, 0)):
        pb = self.arm.pose.bones['head']
        return self.arm.matrix_world @ pb.tail + Vector(off)


def obj_key(o, fr, loc=None, rot=None, scale=None):
    if loc is not None:
        o.location = loc
        o.keyframe_insert('location', frame=fr)
    if rot is not None:
        o.rotation_mode = 'XYZ'
        o.rotation_euler = rot
        o.keyframe_insert('rotation_euler', frame=fr)
    if scale is not None:
        o.scale = scale if hasattr(scale, '__len__') else (scale, scale, scale)
        o.keyframe_insert('scale', frame=fr)


# ============================================================== FACE (eyes, brows) - shared
def lid_shell(name, r, m, parent):
    import bmesh
    o = ball(name, (0, 0, 0), (r * 1.1, r * 1.04, r * 1.1), m, parent, seg=28)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.05], context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
    sd = o.modifiers.new('solid', 'SOLIDIFY')
    sd.thickness = 0.06
    o.modifiers.move(len(o.modifiers) - 1, 0) if hasattr(o.modifiers, 'move') else None
    return o


def make_eye(rig, name, loc, r, iris, lidm, bone='head'):
    pv = rig.pivot(name, loc, bone)                 # eye pivot (rest = world axes)
    ball(name + '_w', (0, 0, 0), (r, r * 0.9, r), M['eye'], pv, seg=28)
    look = empty(name + '_look', (0, 0, 0), pv)
    ball(name + '_iris', (0, -r * 0.84, 0), (r * 0.6, r * 0.17, r * 0.6), iris, look, seg=24)
    pp = empty(name + '_pp', (0, -r * 0.95, 0), look)
    ball(name + '_pupil', (0, 0, 0), (r * 0.32, r * 0.08, r * 0.32), M['pupil'], pp, seg=20)
    ball(name + '_shine', (r * 0.24, -r * 1.0, r * 0.28), (r * 0.12, r * 0.04, r * 0.12), M['shine'], look, seg=12, sub=0)
    ball(name + '_shine2', (-r * 0.2, -r * 0.98, -r * 0.18), (r * 0.06, r * 0.03, r * 0.06), M['shine'], look, seg=10, sub=0)
    lid = empty(name + '_lid', (0, 0, 0), pv)
    lid_shell(name + '_lidm', r, lidm, lid)
    return dict(pv=pv, look=look, pp=pp, lid=lid)


def make_brow(rig, name, loc, length, r, m, side):
    pv = rig.pivot(name, loc, 'head')
    ball(name + '_m', (0, 0, 0), (length / 2, r * 0.9, r * 1.15), m, pv, rot=(0, -0.12 * side, 0), seg=20)   # soft brow, no knobs
    return pv


EXPR = dict(neutral=dict(lid=0.12, pupil=1.0, brow=0.0, tilt=0.0, mouth=0.0, eye=1.0),
            happy=dict(lid=0.22, pupil=1.1, brow=0.5, tilt=-0.3, mouth=0.35, eye=1.0),
            laugh=dict(lid=0.6, pupil=1.0, brow=0.7, tilt=-0.4, mouth=0.95, eye=0.9),
            shock=dict(lid=-0.2, pupil=0.5, brow=1.6, tilt=-0.5, mouth=0.9, eye=1.25),
            worried=dict(lid=0.05, pupil=1.0, brow=0.9, tilt=-1.0, mouth=0.2, eye=1.05),
            angry=dict(lid=0.35, pupil=0.85, brow=-0.7, tilt=1.1, mouth=0.25, eye=0.95),
            cold=dict(lid=0.25, pupil=0.9, brow=0.6, tilt=-0.8, mouth=0.12, eye=1.0),
            love=dict(lid=0.3, pupil=1.3, brow=0.6, tilt=-0.4, mouth=0.3, eye=1.08),
            sneeze=dict(lid=0.85, pupil=1.0, brow=1.0, tilt=-0.6, mouth=0.5, eye=1.0))


class Face:
    def __init__(self, rig, eyes, brows, jaw, jaw_max=0.5):
        self.rig, self.eyes, self.brows, self.jaw, self.jaw_max = rig, eyes, brows, jaw, jaw_max
        self.base = [tuple(b.location) for b in brows]
        self.cur = 'neutral'

    def set(self, fr, name, look=None, mouth=None):
        e = EXPR[name]
        self.cur = name
        for i, ey in enumerate(self.eyes):
            obj_key(ey['lid'], fr, rot=(-1.3 + 2.7 * e['lid'], 0, 0))
            obj_key(ey['pp'], fr, scale=(e['pupil'], 1.0, e['pupil']))
            obj_key(ey['pv'], fr, scale=(e['eye'], e['eye'], e['eye']))
            if look is not None:
                obj_key(ey['look'], fr, rot=(look[1] * 0.45, 0, -look[0] * 0.5))
        for i, b in enumerate(self.brows):
            s = -1 if i == 0 else 1
            bx, by, bz = self.base[i]
            obj_key(b, fr, loc=(bx, by, bz + 0.035 * e['brow']), rot=(0, s * e['tilt'] * 0.45, 0))
        self.mouth(fr, e['mouth'] if mouth is None else mouth)

    def mouth(self, fr, o):
        obj_key(self.jaw, fr, rot=(self.jaw_max * o, 0, 0))

    def look(self, fr, lx, ly, cross=False):
        for i, ey in enumerate(self.eyes):
            s = (1 if i == 0 else -1) if cross else 1
            x = lx * s if cross else lx
            obj_key(ey['look'], fr, rot=(ly * 0.45, 0, -x * 0.5))

    def blink(self, fr):
        e = EXPR[self.cur]
        for ey in self.eyes:
            obj_key(ey['lid'], fr - 2, rot=(-1.3 + 2.7 * e['lid'], 0, 0))
            obj_key(ey['lid'], fr, rot=(1.45, 0, 0))
            obj_key(ey['lid'], fr + 3, rot=(-1.3 + 2.7 * e['lid'], 0, 0))



def setup_render():
    eng = None
    for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try:
            SC.render.engine = e
            eng = e
            break
        except Exception:
            pass
    ee = SC.eevee
    for k, v in (('taa_render_samples', 64 if HQ else 32), ('ray_tracing_method', 'SCREEN'), ('fast_gi_method', 'GLOBAL_ILLUMINATION'), ('use_gtao', True), ('gtao_distance', 0.6), ('use_soft_shadows', True),
                 ('use_shadows', True), ('shadow_ray_count', 2), ('shadow_step_count', 6), ('use_raytracing', True),
                 ('use_bloom', True), ('bloom_intensity', 0.03)):
        if hasattr(ee, k):
            try:
                setattr(ee, k, v)
            except Exception:
                pass
    try:
        SC.view_settings.view_transform = 'AgX'
        for lk in ('AgX - Punchy', 'AgX - Medium High Contrast'):
            try:
                SC.view_settings.look = lk
                break
            except Exception:
                pass
    except Exception:
        pass
    SC.view_settings.exposure = -0.45
    for k, v in (('hair_type', 'STRAND'), ('hair_subdiv', 1)):
        try:
            setattr(SC.render, k, v)
        except Exception:
            pass
    SC.render.image_settings.file_format = 'PNG'
    if os.environ.get('JZ_ENGINE', '').upper() == 'CYCLES':     # cloud GPU without a working Eevee context: path tracing
        try:
            SC.render.engine = 'CYCLES'
            eng = 'CYCLES'
            cp = bpy.context.preferences.addons['cycles'].preferences
            for dev in ('OPTIX', 'CUDA'):
                try:
                    cp.compute_device_type = dev
                    cp.get_devices()
                    if any(d.type == dev for d in cp.devices):
                        break
                except Exception:
                    pass
            for d in cp.devices:
                d.use = (d.type != 'CPU')
            SC.cycles.device = 'GPU'
            SC.cycles.samples = 96 if HQ else 48
            SC.cycles.use_adaptive_sampling = True
            SC.cycles.use_denoising = True
            for k, v in (('max_bounces', 6), ('diffuse_bounces', 3), ('glossy_bounces', 3), ('transparent_max_bounces', 16)):
                setattr(SC.cycles, k, v)
            try:
                SC.cycles_curves.shape = 'THICK'
            except Exception:
                pass
            log('cycles devices:', [(d.name, d.type, d.use) for d in cp.devices])
        except Exception as e:
            log('cycles setup failed', e)
    log('engine:', eng, '| blender', bpy.app.version_string)


# ---------------------------------------------------------------- v9 palette (from the reference sheets)
M.update(
    camel=mat('camel9', (186, 128, 74), 0.7, sss=0.05, sheen=0.6, bump=0.12),
    camel_l=mat('camel9_l', (214, 168, 116), 0.6, sss=0.08, sheen=0.5, bump=0.08),
    camel_d=mat('camel9_d', (132, 88, 52), 0.65, sheen=0.4, bump=0.1),
    lip=mat('lip9', (198, 146, 112), 0.55, sss=0.15, sheen=0.4, bump=0.06),
    iris_c=mat('iris_camel9', (110, 66, 30), 0.25, coat=1.0),
    iris_p=mat('iris_peng9', (58, 92, 150), 0.25, coat=1.0),
    peng=mat('peng9', (34, 36, 44), 0.38, sheen=0.4, coat=0.15, bump=0.05),
    peng_w=mat('peng9_w', (238, 236, 230), 0.5, sss=0.1, sheen=0.3, bump=0.04),
    peng_ring=mat('peng9_ring', (214, 216, 220), 0.45),
    pbeak=mat('peng9_beak', (120, 72, 62), 0.35, coat=0.4),
    pfoot=mat('peng9_foot', (236, 150, 118), 0.45, sss=0.15),
    studio=mat('studio', (128, 130, 134), 0.85),
)
HM = dict(body=hair_mat('fur9_body', (150, 98, 54), (212, 164, 112)),
          head=hair_mat('fur9_head', (160, 108, 62), (214, 168, 118)),
          tuft=hair_mat('fur9_tuft', (110, 70, 40), (186, 132, 82)),
          muzzle=hair_mat('fur9_muzzle', (200, 156, 108), (228, 196, 152)))


# ============================================================== DUNE the camel (4 legs)
def build_dune():
    J, B, FUR = jz_shapes.dune()
    r = Rig('dune', J, B, M['camel'], 'pelvis')
    r.paint('furlen', FUR, 0.6)
    r.paint('furden', FUR, 0.6, density=True)
    add_fur(r.body, HM['body'], 0.1, 40000, 20, clump=0.5, rough=0.014, seed=3, lie=0.5,
            vg_len='furlen', vg_den='furden', radius=0.0026)
    for bn, j, sc in (('hump', 'h1', (0.2, 0.21, 0.23)), ('hump2', 'h2', (0.2, 0.21, 0.22))):   # two big fluffy humps
        p = Vector(J[j][0]) + Vector((0, 0, 0.04))
        hm = fur_ball('dune_' + bn, tuple(p), sc, M['camel'], seg=32)
        r.attach(hm, bn)
        add_fur(hm, HM['body'], 0.12, 5000, 20, clump=0.55, rough=0.016, seed=11 if bn == 'hump' else 13, lie=0.45, radius=0.0026)
    hb = Vector(J['headb'][0])
    H = lambda dx, dy, dz: (hb.x + dx, hb.y + dy, hb.z + dz)
    furry = []
    parts = [fur_ball('dune_skull', H(0, 0.03, 0.07), (0.17, 0.17, 0.155), M['camel']),
             fur_ball('dune_browridge', H(0, -0.08, 0.13), (0.14, 0.08, 0.07), M['camel'])]
    furry += [(parts[0], 0.02, 3000), (parts[1], 0.016, 700)]
    for s in (-1, 1):
        ch = fur_ball('dune_cheek%d' % s, H(s * 0.12, -0.07, 0.0), (0.07, 0.085, 0.075), M['camel'])
        parts.append(ch)
        furry.append((ch, 0.025, 600))
    mz = fur_ball('dune_muzzle', H(0, -0.19, -0.01), (0.12, 0.21, 0.115), M['camel_l'], seg=32)
    parts.append(mz)
    furry.append((mz, 0.007, 4000))                  # velvet: very short dense fur, no plastic skin
    for s in (-1, 1):
        parts.append(ball('dune_ulip%d' % s, H(s * 0.036, -0.365, -0.055), (0.05, 0.04, 0.036), M['lip'], seg=18))
        parts.append(ball('dune_nostril%d' % s, H(s * 0.05, -0.375, 0.022), (0.026, 0.012, 0.012), M['nose'], rot=(0, 0, s * 0.5), seg=12, sub=0))
    parts.append(ball('dune_mouth_in', H(0, -0.3, -0.085), (0.085, 0.07, 0.045), M['mouth'], seg=16))
    for k in range(5):                                  # separate upper teeth with small gaps
        parts.append(ball('dune_tooth_u%d' % k, H(-0.044 + 0.022 * k, -0.338, -0.082), (0.0095, 0.008, 0.016), M['teeth'], seg=12))
    tuft = fur_ball('dune_tuft', H(0, 0.0, 0.215), (0.12, 0.11, 0.06), M['camel_d'])
    parts.append(tuft)
    for o in parts:
        r.attach(o, 'head')
    for (o, ln, n) in furry:
        add_fur(o, HM['head'] if ln > 0.01 else HM['muzzle'], ln, n, 10, clump=0.35 if ln > 0.01 else 0.1,
                rough=0.006 if ln > 0.01 else 0.001, seed=5, lie=0.6, radius=0.0022 if ln > 0.01 else 0.0012)
    add_fur(tuft, HM['tuft'], 0.07, 900, 14, clump=0.6, rough=0.02, seed=7, lie=0.25, kink=0.006)
    jaw = r.pivot('dune_jaw', H(0, -0.06, -0.08), 'head')
    ball('dune_jaw_m', (0, -0.15, -0.03), (0.1, 0.17, 0.05), M['camel_l'], jaw)
    ball('dune_llip', (0, -0.29, -0.03), (0.075, 0.045, 0.035), M['lip'], jaw, seg=16)
    ball('dune_tongue', (0, -0.2, 0.014), (0.05, 0.075, 0.026), M['tongue'], jaw, seg=20)
    ball('dune_tongue_tip', (0, -0.255, 0.018), (0.035, 0.03, 0.02), M['tongue'], jaw, seg=16)
    for k in range(4):                                  # separate lower teeth with gaps, in FRONT of the tongue
        ball('dune_tooth_l%d' % k, (-0.036 + 0.024 * k, -0.278, 0.004), (0.0095, 0.008, 0.015), M['teeth'], jaw, seg=12)
    ears = []
    for s in (-1, 1):
        ep = r.pivot('dune_ear%d' % s, H(s * 0.15, 0.07, 0.17), 'head')
        ball('dune_ear_m%d' % s, (s * 0.03, 0, 0.03), (0.045, 0.03, 0.06), M['camel'], ep, rot=(0, s * 0.9, 0))
        ball('dune_ear_in%d' % s, (s * 0.034, -0.014, 0.03), (0.028, 0.012, 0.042), M['camel_l'], ep, rot=(0, s * 0.9, 0))
        ears.append(ep)
    eyes = [make_eye(r, 'dune_eye%d' % i, H(s * 0.1, -0.09, 0.12), 0.088, M['iris_c'], M['camel']) for i, s in enumerate((-1, 1))]
    for i, ey in enumerate(eyes):
        for k in (-1, 0, 1):
            tube('dune_lash%d%d' % (i, k), (k * 0.03, -0.07, 0.06), (k * 0.04 + (-1 if i == 0 else 1) * 0.01, -0.09, 0.085),
                 0.004, 0.0018, M['dark'], ey['lid'], sub=0, verts=6)
    brows = [make_brow(r, 'dune_brow%d' % i, H(s * 0.09, -0.15, 0.225), 0.1, 0.017, M['camel_d'], s) for i, s in enumerate((-1, 1))]
    icicle = r.pivot('dune_icicle', H(0.04, -0.38, 0.0), 'head')
    cone('dune_icicle_m', (0, 0, -0.07), 0.024, 0.15, M['ice'], icicle, rot=(math.pi, 0, 0))
    icicle.scale = (0.001, 0.001, 0.001)
    for s in 'LR':                                     # big soft camel feet (two toes) + knee pads
        for leg, toe in (('ffoot', 'fto'), ('hfoot', 'hto')):
            a2 = Vector(J[toe + s][0])
            for k in (-1, 1):
                o = ball('dune_%s%s%d' % (toe, s, k), tuple(a2 + Vector((k * 0.035, -0.015, -0.005))), (0.048, 0.075, 0.038), M['camel_d'], seg=18)
                r.attach(o, leg + s)
    tt = fur_ball('dune_tailtuft', (0, 0.715, 0.74), (0.035, 0.035, 0.07), M['camel_d'])
    r.attach(tt, 'tail2')
    add_fur(tt, HM['tuft'], 0.06, 400, 12, clump=0.6, rough=0.01, seed=9, lie=0.85)
    scarf = r.pivot('dune_scarf', (0, -0.62, 1.3), 'neck1')
    ring('dune_scarf_a', (0, 0, 0), 0.215, 0.03, M['scarf'], scarf, 1.0, rot=(0.6, 0, 0))
    ring('dune_scarf_b', (0, 0.01, -0.05), 0.225, 0.028, M['scarf'], scarf, 1.0, rot=(0.6, 0, 0))
    tube('dune_scarf_end', (0.13, -0.17, -0.06), (0.17, -0.22, -0.3), 0.034, 0.028, M['scarf'], scarf)
    scarf.scale = (0.001, 0.001, 0.001)
    bpy.context.view_layer.update()
    r.calibrate()
    face = Face(r, eyes, brows, jaw, 0.42)
    return dict(rig=r, face=face, ears=ears, icicle=icicle, scarf=scarf)


# ============================================================== PEBBLE the penguin (sleek)
def build_pebble():
    J, B, _ = jz_shapes.pebble()
    r = Rig('peb', J, B, M['peng'], 'pelvis')
    hc = Vector(J['headc'][0])
    H = lambda dx, dy, dz: (hc.x + dx, hc.y + dy, hc.z + dz)
    r.attach(ball('peb_belly', (0, -0.062, 0.31), (0.168, 0.145, 0.255), M['peng_w'], seg=32), 'chest')
    for s, x in (('L', 1), ('R', -1)):                  # long thin flippers hanging along the sides
        sh, f2 = Vector(J['sh' + s][0]), Vector(J['fl2' + s][0])
        mid = (sh + f2) / 2
        fl = ball('peb_flipper' + s, tuple(mid + Vector((-x * 0.012, 0.0, 0.0))), (0.02, 0.058, 0.185), M['peng'],
                  rot=(0, x * 0.16, 0), seg=28)
        r.attach(fl, 'flip' + s)
        ft = ball('peb_foot' + s, (x * 0.08, -0.07, 0.018), (0.052, 0.085, 0.02), M['pfoot'], seg=20)
        r.attach(ft, 'leg' + s)
        for k in (-1, 0, 1):
            t = ball('peb_toe%s%d' % (s, k), (x * 0.08 + k * 0.03, -0.15, 0.016), (0.016, 0.025, 0.013), M['pfoot'], seg=12)
            r.attach(t, 'leg' + s)
    hp = []
    for i, s in enumerate((-1, 1)):
        hp.append(ball('peb_ring%d' % i, H(s * 0.052, -0.125, 0.045), (0.062, 0.018, 0.066), M['peng_ring'], seg=32))
    hp.append(cone('peb_beakU', H(0, -0.175, -0.035), 0.036, 0.1, M['pbeak'], rot=(math.pi / 2 + 0.12, 0, 0)))
    hp.append(ball('peb_mouth_in', H(0, -0.165, -0.058), (0.03, 0.035, 0.016), M['mouth'], seg=12))
    for o in hp:
        r.attach(o, 'head')
    jaw = r.pivot('peb_jaw', H(0, -0.14, -0.05), 'head')
    cone('peb_beakL', (0, -0.035, -0.006), 0.024, 0.07, M['pbeak'], jaw, rot=(math.pi / 2 - 0.1, 0, 0))
    ball('peb_tongue', (0, -0.015, 0.004), (0.012, 0.017, 0.005), M['tongue'], jaw, seg=12)
    eyes = [make_eye(r, 'peb_eye%d' % i, H(s * 0.052, -0.112, 0.045), 0.048, M['iris_p'], M['peng']) for i, s in enumerate((-1, 1))]
    hp2 = [ball('peb_head', H(0, 0.0, 0.015), (0.152, 0.145, 0.15), M['peng'], seg=40),      # a real round head
           ball('peb_chin', H(0, -0.06, -0.12), (0.09, 0.07, 0.06), M['peng_w'], seg=24)]
    for i, s in enumerate((-1, 1)):
        hp2.append(ball('peb_blush%d' % i, H(s * 0.09, -0.115, -0.02), (0.022, 0.008, 0.014), M['cheek'], seg=12))
    for k in range(4):
        hp2.append(ball('peb_tooth%d' % k, H(-0.015 + 0.01 * k, -0.162, -0.062), (0.0045, 0.004, 0.007), M['teeth'], seg=10))
    for o in hp2:
        r.attach(o, 'head')
    brows = [make_brow(r, 'peb_brow%d' % i, H(s * 0.054, -0.105, 0.112), 0.06, 0.012, M['peng'], s) for i, s in enumerate((-1, 1))]
    scarf = r.pivot('peb_scarf', (0, 0, 0.55), 'chest')
    ring('peb_scarf_r', (0, 0, 0), 0.15, 0.03, M['scarf'], scarf, 1.2)
    scarf.scale = (0.001, 0.001, 0.001)
    bpy.context.view_layer.update()
    r.calibrate()
    face = Face(r, eyes, brows, jaw, 0.38)
    return dict(rig=r, face=face, scarf=scarf)



# ============================================================== world
def pine(x, y, h, seed=0):
    root = empty('pine_%d' % seed, (x, y, 0))
    tube('pine_trunk_%d' % seed, (0, 0, -0.1), (0, 0, h * 0.3), 0.11 * h / 3, 0.08 * h / 3, M['bark'], root, sub=0)
    for k in range(4):
        z0 = h * (0.16 + 0.2 * k)
        rr = h * (0.34 - 0.07 * k)
        m = M['pine1'] if (k + seed) % 2 else M['pine2']
        cone('pine_t%d_%d' % (k, seed), (0, 0, z0 + h * 0.13), rr, h * 0.32, m, root, verts=12, rot=(0, 0, seed + k))
        cone('pine_s%d_%d' % (k, seed), (0, 0, z0 + h * 0.165), rr * 0.82, h * 0.22, M['snow'], root, verts=12, rot=(0, 0, seed + k + 0.3))
    ball('pine_top_%d' % seed, (0, 0, h * 0.98), (h * 0.04, h * 0.04, h * 0.05), M['snow'], root, seg=12)
    return root


def build_world():
    global TREE
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
    g = bpy.context.active_object
    g.name = 'ground'
    g.data.materials.append(M['snow'])
    md = g.modifiers.new('sub', 'SUBSURF')
    md.subdivision_type = 'SIMPLE'
    md.levels = md.render_levels = 6
    try:
        tx = bpy.data.textures.new('drifts', 'CLOUDS')
        tx.noise_scale = 2.2
        dp = g.modifiers.new('drift', 'DISPLACE')
        dp.texture = tx
        dp.strength = 0.1
        dp.mid_level = 0.5
    except Exception as e:
        log('no drifts:', e)
    for p in g.data.polygons:
        p.use_smooth = True
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=1.0, fill_type='NGON', location=(1.6, -0.3, 0.075))
    ice = bpy.context.active_object
    ice.name = 'ice_patch'
    ice.scale = (2.8, 1.2, 1)
    ice.data.materials.append(M['ice'])
    for i, (x, y, h) in enumerate(((-4.5, 3.0, 4.2), (-2.0, 5.5, 5.0), (1.5, 4.2, 4.6), (4.5, 3.4, 4.0), (7.0, 6.0, 5.2), (-7.0, 6.5, 5.0),
                                    (-6.0, 1.0, 3.6), (8.0, 1.6, 3.8), (-1.25, 1.3, 3.4), (3.4, 9.0, 5.5), (-4.0, 10.0, 6.0))):
        t = pine(x, y, h, i)
        if i == 8:
            TREE = t
    for i, (x, y, sx, sz) in enumerate(((-3.0, 1.2, 1.2, 0.35), (3.6, 1.3, 1.0, 0.3), (-5.5, -1.0, 0.9, 0.25))):
        ball('mound%d' % i, (x, y, 0.0), (sx, sx * 0.7, sz), M['snow'])
    ball('rock0', (2.8, 2.2, 0.1), (0.35, 0.3, 0.25), M['rock'])
    for i, (x, y, rr, h) in enumerate(((-30, 45, 16, 18), (0, 55, 22, 24), (28, 48, 18, 20), (55, 60, 22, 22))):
        cone('mount%d' % i, (x, y, h / 2 - 1), rr, h, M['mount'], verts=10)
        cone('mountcap%d' % i, (x, y, h * 0.78), rr * 0.42, h * 0.45, M['snow'], verts=10)
    w = bpy.data.worlds.new('sky')
    SC.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get('Background')
    try:
        sk = nt.nodes.new('ShaderNodeTexSky')
        for st in ('MULTIPLE_SCATTERING', 'SINGLE_SCATTERING', 'NISHITA'):
            try:
                sk.sky_type = st
                break
            except Exception:
                pass
        for k, v in (('sun_elevation', math.radians(28)), ('sun_rotation', math.radians(200)), ('altitude', 300),
                     ('air_density', 1.2), ('dust_density', 1.6), ('aerosol_density', 1.6)):
            try:
                setattr(sk, k, v)
            except Exception:
                pass
        nt.links.new(sk.outputs['Color'], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = 0.35
    except Exception as e:
        log('sky fallback:', e)
        bg.inputs['Color'].default_value = (0.55, 0.72, 0.95, 1)
        bg.inputs['Strength'].default_value = 0.8
    sun = bpy.data.lights.new('sun', 'SUN')
    sun.energy = 3.0
    sun.color = (1.0, 0.94, 0.84)
    sun.angle = math.radians(6)
    so = link(bpy.data.objects.new('sun', sun))
    so.rotation_euler = (math.radians(58), 0, math.radians(200))
    fill = bpy.data.lights.new('fill', 'AREA')
    fill.energy = 200
    fill.size = 6
    fill.color = (0.75, 0.85, 1.0)
    fo = link(bpy.data.objects.new('fill', fill))
    fo.location = (0, -7, 5)
    fo.rotation_euler = (math.radians(55), 0, 0)
    rim = bpy.data.lights.new('rim', 'AREA')          # warm rim light from behind = characters pop out of the white snow
    rim.energy = 160
    rim.size = 3
    rim.color = (1.0, 0.85, 0.7)
    ro = link(bpy.data.objects.new('rim', rim))
    ro.location = (1.5, 4.5, 3.0)
    ro.rotation_euler = (math.radians(-60), 0, math.radians(180))
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.018, location=(0, 0, -20))
    flake = bpy.context.active_object
    flake.name = 'flake'
    flake.data.materials.append(mat('flake', (255, 255, 255), 0.4, emit=0.6))
    bpy.ops.mesh.primitive_plane_add(size=16, location=(0.5, 0, 6.0))
    em = bpy.context.active_object
    em.name = 'snow_emitter'
    ps = em.modifiers.new('snow', 'PARTICLE_SYSTEM').particle_system.settings
    ps.count = 2600
    ps.frame_start = -200
    ps.frame_end = NF
    ps.lifetime = 400
    ps.normal_factor = 0.0
    ps.effector_weights.gravity = 0.03
    ps.factor_random = 0.25
    ps.render_type = 'OBJECT'
    ps.instance_object = flake
    ps.size_random = 0.6
    try:
        ps.brownian_factor = 0.12
    except Exception:
        pass
    em.show_instancer_for_render = False



D = None
P = None


D = None
P = None


def place(c, fr, x, y, yaw_deg, z=0.0):
    obj_key(c['rig'].arm, fr, loc=(x, y, z), rot=(0, 0, math.radians(yaw_deg)))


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
def dune_walk(f0, f1, p0, p1, yaw, shiver=True, speed=1.25):
    r = D['rig']
    for fr in range(f0, f1 + 1, 2):
        u = (fr - f0) / max(1, f1 - f0)
        ph = (fr - f0) / FPS * 2 * math.pi * speed
        place(D, fr, p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, yaw, 0.018 * abs(math.sin(2 * ph)))
        for leg, s, off in (('f', 'L', 0.0), ('h', 'R', 0.0), ('f', 'R', math.pi), ('h', 'L', math.pi)):   # diagonal gait
            a = math.sin(ph + off)
            lift = max(0.0, -math.cos(ph + off))
            if leg == 'f':
                r.rot('fleg' + s, fr, fwd=0.3 * a + 0.12 * lift)
                r.rot('fshin' + s, fr, fwd=-0.95 * lift)
                r.rot('ffoot' + s, fr, fwd=0.45 * lift)
            else:
                r.rot('hleg' + s, fr, fwd=0.28 * a + 0.15 * lift)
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
    obj_key(D['rig'].arm, fr, loc=(x, y, z), rot=(pitch, 0, math.radians(yaw)), scale=sc)


# ============================================================== the 30 s story (same beats as the soundtrack)
TREE = None


def animate():
    global D, P
    D = build_dune()
    P = build_pebble()
    df, pf = D['face'], P['face']
    dr, pr = D['rig'], P['rig']
    PD = (-0.6, -0.35)
    YD = 35.0                                        # Dune ends turned 3/4 towards the camera (and towards Pebble)
    fwx, fwy = math.sin(math.radians(YD)), -math.cos(math.radians(YD))
    obj_key(P['scarf'], 1, scale=(1, 1, 1))
    # 0-3.4 Dune walks in on four legs, shivering
    df.set(1, 'cold', look=(0, 0))
    dune_walk(1, F(3.4), (-3.6, PD[1]), PD, 90)
    dune_legs(F(3.7))
    for b in ('root', 'chest', 'neck0', 'neck2', 'head', 'hump', 'hump2'):
        dr.rot(b, F(3.7))
    dune_body(F(3.7), PD[0], PD[1], 90)
    dune_body(F(4.3), PD[0], PD[1], YD)                # turns towards us
    # 4.3-7.4 chattering teeth, shivers, ears down, the icicle grows on his lip, cross-eyed look at it
    for fr in range(F(4.3), F(7.4), 2):
        df.mouth(fr, 0.08 + 0.1 * ((fr // 2) % 2))
        dr.rot('chest', fr, side=0.03 * math.sin(fr * 2.5))
    dr.rot('neck0', F(4.6), fwd=-0.12)                 # pulls the neck in (cold)
    obj_key(D['icicle'], F(5.0), scale=(0.001, 0.001, 0.001))
    obj_key(D['icicle'], F(5.4), scale=(0.5, 0.5, 0.5))
    obj_key(D['icicle'], F(6.3), scale=(1.0, 1.0, 1.0))
    df.set(F(6.4), 'shock')
    dr.rot('head', F(6.3), fwd=0.0)
    dr.rot('head', F(6.6), fwd=0.3)
    df.look(F(6.6), 0.0, -0.5, cross=True)
    df.look(F(7.9), 0.0, -0.5, cross=True)
    dr.rot('head', F(8.2), fwd=0.0)
    dr.rot('neck0', F(8.2), fwd=0.0)
    df.look(F(8.2), 0.4, 0.0)                         # hears something - looks right
    df.set(F(8.2), 'worried')
    # 7.0-9.9 Pebble belly-slides in over the ice
    PY = -0.8
    place(P, 1, 6.6, PY, -90)
    pf.set(1, 'happy', look=(0, 0))
    place(P, F(7.0), 6.6, PY, -90)
    obj_key(pr.arm, F(7.0), rot=(0, 0, math.radians(-90)))
    obj_key(pr.arm, F(7.35), loc=(6.4, PY, 0.2), rot=(math.radians(80), 0, math.radians(-90)))
    peb_flips(F(7.35), 0.2, 1.3)
    pf.set(F(7.4), 'laugh')
    obj_key(pr.arm, F(9.9), loc=(0.5, PY, 0.2), rot=(math.radians(80), 0, math.radians(-90)))
    # 9.6-10.8 BONK - Dune: stiffens -> knocked back -> sits down hard on his bottom (squash)
    df.set(F(9.6), 'shock')
    dune_body(F(9.9), PD[0], PD[1], YD)
    dune_legs(F(9.9))
    bx, by = PD[0] - fwx * 0.18, PD[1] - fwy * 0.18
    dune_body(F(10.15), bx, by, YD, z=0.12, pitch=-0.15)
    dune_legs(F(10.15), fl=-0.3, fs=-0.4, hl=0.3)
    dune_body(F(10.55), bx, by, YD, z=-0.36, pitch=-0.45, sc=(1.06, 1.06, 0.92))
    dune_body(F(10.8), bx, by, YD, z=-0.36, pitch=-0.45, sc=(1, 1, 1))
    dune_legs(F(10.55), fl=-0.1, fs=-0.9, ff=0.4, hl=1.35, hs=-2.1, hf=0.6)
    overlap(D, F(10.5), F(12.6), ['hump', 'hump2', 'tail1', 'tail2'], amp=0.16, freq=2.2)
    # Pebble bounces back and lands on his feet
    obj_key(pr.arm, F(10.0), loc=(0.45, PY, 0.2), rot=(math.radians(80), 0, math.radians(-90)))
    obj_key(pr.arm, F(10.35), loc=(0.8, PY - 0.2, 0.45), rot=(math.radians(20), 0, math.radians(-60)))
    obj_key(pr.arm, F(10.6), loc=(0.9, PY - 0.25, 0.0), rot=(0, 0, math.radians(-50)), scale=(1.12, 1.12, 0.85))
    obj_key(pr.arm, F(10.8), scale=(1, 1, 1))
    peb_flips(F(10.35), 1.2, 0.0)
    peb_flips(F(10.8), 0.2, 0.0)
    pf.set(F(10.45), 'shock')
    df.set(F(10.6), 'shock')
    # 11.4-14.6 Pebble laughs, Dune grumpy then worried (still sitting)
    pf.set(F(11.4), 'laugh')
    for fr in range(F(11.4), F(14.6), 3):
        k = (fr // 3) % 2
        pr.rot('root', fr, fwd=0.12 if k else -0.05)
        pf.mouth(fr, 0.6 + 0.35 * k)
        peb_flips(fr, 1.0 + 0.4 * k, 0.0, 0.3)
    df.set(F(12.0), 'angry')
    dr.rot('head', F(12.0), side=-0.2)
    df.set(F(13.4), 'worried')
    dr.rot('head', F(13.4), side=0.0)
    # 14.6-16.8 Pebble waddles closer and gives his red scarf -> warmth
    peb_waddle(F(14.6), F(15.2), (0.9, PY - 0.25), (0.35, PY - 0.2), -55)
    pf.set(F(15.0), 'love')
    peb_flips(F(15.3), 0.3, -1.4)
    obj_key(P['scarf'], F(15.6), scale=(1, 1, 1))
    obj_key(P['scarf'], F(16.1), scale=(0.001, 0.001, 0.001))
    obj_key(D['scarf'], F(16.1), scale=(0.001, 0.001, 0.001))
    obj_key(D['scarf'], F(16.5), scale=(1.15, 1.15, 1.15))
    obj_key(D['scarf'], F(16.7), scale=(1, 1, 1))
    df.set(F(16.8), 'love')
    obj_key(D['icicle'], F(17.2), scale=(1, 1, 1))
    obj_key(D['icicle'], F(18.0), scale=(0.001, 0.001, 0.001))
    # 17.2-18.4 Dune gets up (anticipation: leans back, then pushes up) and does a happy hop
    dune_body(F(17.2), bx, by, YD, z=-0.36, pitch=-0.45)
    dune_legs(F(17.2), fl=-0.1, fs=-0.9, ff=0.4, hl=1.35, hs=-2.1, hf=0.6)
    dune_body(F(17.4), bx, by, YD, z=-0.4, pitch=-0.55)
    dune_body(F(17.85), PD[0], PD[1], YD)
    dune_legs(F(17.85))
    dune_body(F(18.05), PD[0], PD[1], YD, z=0.28, pitch=0.08)
    dune_legs(F(18.05), fl=0.4, fs=-0.9, hl=-0.3, hs=-0.6)
    dune_body(F(18.3), PD[0], PD[1], YD, sc=(1.05, 1.05, 0.94))
    dune_legs(F(18.3))
    dune_body(F(18.45), PD[0], PD[1], YD, sc=(1, 1, 1))
    overlap(D, F(18.0), F(20.0), ['hump', 'hump2', 'tail1'], amp=0.14, freq=2.4)
    df.set(F(18.2), 'happy')
    peb_flips(F(17.0), 0.3, 0.0)
    for fr in range(F(18.3), F(20.4), 4):
        peb_flips(fr, 1.5 if (fr // 4) % 2 else 0.6, 0.0, 0.4)
    pf.set(F(18.4), 'happy')
    # 20.4-22.6 both laugh
    df.set(F(20.4), 'laugh')
    pf.set(F(20.5), 'laugh')
    for fr in range(F(20.4), F(22.6), 3):
        k = (fr // 3) % 2
        df.mouth(fr, 0.6 + 0.35 * k)
        pf.mouth(fr, 0.6 + 0.35 * k)
        dr.rot('neck0', fr, fwd=-0.08 * k)
        dr.rot('head', fr, fwd=-0.12 * k)
    dr.rot('neck0', F(22.7), fwd=0.0)
    # 22.8-23.65 the sneeze: anticipation (head back, eyes squeeze) -> CHOO (snap forward) -> recoil step back
    df.set(F(22.8), 'worried')
    dr.rot('head', F(22.8), fwd=0.0)
    dr.rot('neck2', F(22.8), fwd=0.0)
    df.set(F(23.3), 'sneeze')
    dr.rot('head', F(23.4), fwd=-0.45)
    dr.rot('neck2', F(23.4), fwd=-0.3)
    dr.rot('head', F(23.65), fwd=0.45)
    dr.rot('neck2', F(23.65), fwd=0.3)
    df.mouth(F(23.65), 1.0)
    dr.rot('head', F(24.2), fwd=0.0)
    dr.rot('neck2', F(24.2), fwd=0.0)
    df.set(F(24.3), 'happy')
    rx, ry = PD[0] - fwx * 0.22, PD[1] - fwy * 0.22
    dune_body(F(23.65), PD[0], PD[1], YD)
    dune_body(F(23.9), rx, ry, YD, pitch=0.05)        # recoil: his humps bump the pine behind him
    dune_body(F(24.2), rx, ry, YD)
    overlap(D, F(23.65), F(25.0), ['hump', 'hump2', 'tail1'], amp=0.12, freq=2.6)
    for i, (t, a) in enumerate(((23.85, 0.0), (23.95, 0.06), (24.1, -0.045), (24.25, 0.03), (24.45, -0.015), (24.7, 0.0))):
        obj_key(TREE, F(t), rot=(a, -a * 0.5, 0))
    # ... and the pine drops its snow on Dune
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 0))
    clump = bpy.context.active_object
    clump.name = 'clump'
    clump.data.materials.append(M['snow'])
    smooth(clump, 1)
    obj_key(clump, 1, loc=(-1.0, 0.75, 2.3), scale=(0.001, 0.001, 0.001))
    obj_key(clump, F(24.2), loc=(-1.0, 0.75, 2.3), scale=(0.001, 0.001, 0.001))
    obj_key(clump, F(24.3), loc=(-1.0, 0.75, 2.3), scale=(0.45, 0.4, 0.25))
    hx, hy = rx - fwx * 0.03, ry - fwy * 0.03       # lands between the two humps
    obj_key(clump, F(24.95), loc=(hx, hy, 1.5), scale=(0.45, 0.4, 0.25))
    obj_key(clump, F(25.2), loc=(hx, hy, 1.44), scale=(0.55, 0.5, 0.15))
    df.set(F(25.0), 'shock')
    pf.set(F(25.1), 'shock')
    obj_key(dr.arm, F(24.95), scale=(1, 1, 1))
    obj_key(dr.arm, F(25.1), scale=(1.05, 1.05, 0.92))
    obj_key(dr.arm, F(25.4), scale=(1, 1, 1))
    # 26-30 both laugh, camera pulls back
    df.set(F(26.2), 'laugh')
    pf.set(F(26.4), 'laugh')
    for fr in range(F(26.2), F(29.6), 3):
        k = (fr // 3) % 2
        df.mouth(fr, 0.6 + 0.35 * k)
        pf.mouth(fr, 0.6 + 0.35 * k)
        pr.rot('root', fr, fwd=0.1 if k else -0.04)
        peb_flips(fr, 1.0 + 0.4 * k, 0.0, 0.3)
        dr.rot('head', fr, fwd=-0.1 * k)
    # life everywhere: breathing, blinks, ears, eye darts
    breathe(D, 1, NF)
    breathe(P, 1, NF, 0.03, 2.0)
    auto_blinks(df, 0.5, DUR, 3.2, skip=((6.3, 8.3), (10.4, 11.0), (20.3, 22.7), (23.2, 24.3), (26.1, 30)))
    auto_blinks(pf, 1.2, DUR, 2.8, skip=((7.3, 10.6), (11.3, 14.7), (20.4, 22.7), (26.3, 30)))
    for (t, lx, ly) in ((12.6, -0.3, 0.0), (13.8, 0.2, 0.1), (17.4, 0.25, 0.0), (19.2, 0.0, 0.0)):
        pf.look(F(t), lx, ly)
    for i, ep in enumerate(D['ears']):
        for t in (2.0, 9.7, 16.5, 25.2):
            obj_key(ep, F(t), rot=(0, 0, 0))
            obj_key(ep, F(t + 0.12), rot=(0.4, (-1 if i == 0 else 1) * 0.3, 0))
            obj_key(ep, F(t + 0.35), rot=(0, 0, 0))


def _fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    try:
        return list(ad.action.fcurves)
    except Exception:
        out = []
        try:
            for layer in ad.action.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        out += list(cb.fcurves)
        except Exception:
            pass
        return out


def cameras():
    cd = bpy.data.cameras.new('cam')
    cam = link(bpy.data.objects.new('cam', cd))
    SC.camera = cam
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 4.0
    focus = empty('focus', (0, 0, 1.0))
    cd.dof.focus_object = focus
    shots = [  # (t, target, distance, angle from the face direction (deg), height above the head, lens)
        (0.0, 'dune', 7.0, -60, -0.3, 35), (2.4, 'dune', 4.6, -25, -0.2, 40), (4.3, 'dune', 2.9, 0, -0.1, 50),
        (6.2, 'dune', 2.2, 12, -0.05, 55), (7.0, 'peb', 3.0, -30, 0.25, 40), (8.6, 'peb', 3.4, -10, 0.35, 35),
        (10.0, 'both', 5.6, 0, 0.1, 35), (11.4, 'peb', 2.0, -15, 0.1, 45), (13.0, 'dune', 2.8, 10, -0.1, 45),
        (15.0, 'both', 4.8, -10, 0.1, 38), (16.8, 'dune', 2.7, -10, -0.05, 48), (18.8, 'both', 5.2, 5, 0.1, 36),
        (22.6, 'dune', 2.7, 0, -0.05, 46), (24.3, 'both', 6.4, 0, 0.3, 32), (26.0, 'both', 5.0, -5, 0.1, 36),
        (28.0, 'both', 7.6, 0, 0.5, 30)]

    def aim(fr, tgt, dist, ang, hgt):
        SC.frame_set(fr)
        hd = D['rig'].head_world((0, -0.08, 0.06))
        hp = P['rig'].head_world((0, -0.04, 0.0))
        if tgt == 'dune':
            c, base = hd, D['rig'].arm
        elif tgt == 'peb':
            c, base = hp, P['rig'].arm
        else:
            c, base = (hd + hp) / 2, None
        if base is not None:
            fw = base.matrix_world.to_3x3() @ Vector((0, -1, 0))
            fw.z = 0
            fw = fw.normalized() if fw.length > 1e-4 else Vector((0, -1, 0))
            if fw.y > 0.3:
                fw = Vector((fw.x, -0.3, 0)).normalized()
        else:
            fw = Vector((0, -1, 0))
        obst = []
        for who, rig, rad in (('dune', D['rig'], 0.42), ('peb', P['rig'], 0.22)):
            if who != tgt and tgt != 'both':
                for pb in rig.arm.pose.bones:
                    obst.append((rig.arm.matrix_world @ pb.head, rad))
                    obst.append((rig.arm.matrix_world @ pb.tail, rad))

        def clear(pos):
            if pos.z < 0.25:
                return False
            for (o, rad) in obst:
                seg = c - pos
                u = max(0.0, min(1.0, (o - pos).dot(seg) / max(1e-6, seg.length_squared)))
                if (pos + seg * u - o).length < rad + 0.12:
                    return False
            return True
        best = None
        for extra in (0, 30, -30, 55, -55, 80, -80):
            a = math.radians(ang + extra)
            d = Vector((fw.x * math.cos(a) - fw.y * math.sin(a), fw.x * math.sin(a) + fw.y * math.cos(a), 0))
            pos = c + d * dist + Vector((0, 0, hgt))
            if d.y > 0.35:                      # stay on the camera side of the set
                continue
            if clear(pos):
                return pos, c
            best = best or pos
        return (best if best is not None else c + Vector((0, -dist, hgt))), c

    for i, (t, tgt, dist, ang, hgt, lens) in enumerate(shots):
        t1 = shots[i + 1][0] if i + 1 < len(shots) else DUR
        for fr in (F(t), F(t1) - 1):
            pos, c = aim(fr, tgt, dist, ang, hgt)
            cam.location = pos
            cam.rotation_euler = (c - pos).to_track_quat('-Z', 'Y').to_euler()
            cd.lens = lens
            cam.keyframe_insert('location', frame=fr)
            cam.keyframe_insert('rotation_euler', frame=fr)
            cd.keyframe_insert('lens', frame=fr)
            focus.location = c
            focus.keyframe_insert('location', frame=fr)
    for fc in _fcurves(cam) + _fcurves(cd) + _fcurves(focus):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    SC.frame_set(1)



def join():
    wav = os.path.join(OUT, 'soundtrack.wav')
    s2 = bpy.data.scenes.new('join')
    s2.render.fps = FPS
    s2.frame_start, s2.frame_end = 1, NF
    s2.render.resolution_x, s2.render.resolution_y = RES
    s2.render.resolution_percentage = 100
    ed = s2.sequence_editor_create()
    coll = ed.strips if hasattr(ed, 'strips') else ed.sequences
    files = sorted(f for f in os.listdir(FR) if f.endswith('.png'))
    st = coll.new_image('frames', os.path.join(FR, files[0]), 1, 1)
    for f in files[1:]:
        st.elements.append(f)
    if os.path.exists(wav):
        coll.new_sound('audio', wav, 2, 1)
    r = s2.render
    if hasattr(r.image_settings, 'media_type'):      # Blender 5.x: video output is a media type
        r.image_settings.media_type = 'VIDEO'
    r.image_settings.file_format = 'FFMPEG'
    r.ffmpeg.format = 'MPEG4'
    r.ffmpeg.codec = 'H264'
    kbps = int(min(14000, 88 * 8 * 1024 / max(1.0, NF / FPS) - 192))   # stays under GitHub's 100 MB file limit
    try:
        r.ffmpeg.constant_rate_factor = 'NONE'
        r.ffmpeg.video_bitrate = kbps
        r.ffmpeg.maxrate = int(kbps * 1.3)
    except Exception:
        r.ffmpeg.constant_rate_factor = 'HIGH'
    r.ffmpeg.audio_codec = 'AAC'
    r.ffmpeg.audio_bitrate = 192
    r.filepath = os.path.join(OUT, NAME + '.mp4')
    bpy.ops.render.render(animation=True, scene=s2.name)
    log('VIDEO READY:', r.filepath)



def main():
    t0 = time.time()
    build_world()
    animate()
    cameras()
    animate_wind(1, NF)
    setup_render()
    try:
        import gpu
        log('GPU:', gpu.platform.renderer_get(), '| HQ' if HQ else '', RES)
    except Exception as e:
        log('GPU: ?', e)
    log('scene built in %.1f s' % (time.time() - t0))
    only = os.environ.get('JZ_FRAMES')
    frames = [int(x) for x in only.split(',')] if only else range(1, NF + 1)
    for fr in frames:
        fn = os.path.join(FR, 'f%04d.png' % fr)
        if os.path.exists(fn):
            continue
        SC.frame_set(fr)
        SC.render.filepath = fn
        t1 = time.time()
        bpy.ops.render.render(write_still=True)
        if only or fr % 150 == 1:                    # small JPG previews (uploaded to GitHub for checking)
            try:
                os.makedirs(PREV, exist_ok=True)
                ims = SC.render.image_settings
                ims.file_format = 'JPEG'
                ims.quality = 88
                ims.color_mode = 'RGB'
                bpy.data.images['Render Result'].save_render(os.path.join(PREV, 'f%04d.jpg' % fr), scene=SC)
                ims.file_format = 'PNG'
            except Exception as e:
                log('preview failed', e)
        if fr % 10 == 1 or only:
            log('frame %d/%d  %.1f s' % (fr, NF, time.time() - t1))
    if not only:
        join()


try:
    log('=== v14 VIDEO start', time.ctime())
    main()
    log('DONE')
except Exception:
    log('ERROR:\n' + traceback.format_exc())
finally:
    LOG.close()
