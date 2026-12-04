# AUTO-BUILT by blender/build.py from blender/parts/* - edit the parts, not this file
EP_FRAMES = 'design_cast_v1'
EP_DUR = 4.0
EP_NAME = 'JZ_design_cast'
EP_EXPOSURE = -0.2
EP_SOUND = ''

# ============================== part: core.py
"""Jungle Zone Blender engine - CORE part (materials, shapes, Rig, Face, fur, render setup, the approved cast).
Assembled into one episode script by blender/build.py (preamble EP_* + core + life + world + episode + tail).
"""
import bpy
import math
import os
import sys
import time
import traceback
from mathutils import Vector, Matrix, Euler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jz_shapes  # noqa: E402

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(OUT)
FR = os.path.join(OUT, EP_FRAMES)
os.makedirs(FR, exist_ok=True)
FPS = globals().get('EP_FPS', 30)        # 24 fps = cartoon standard, 20 % fewer frames to render
DUR = EP_DUR
NF = int(DUR * FPS)
HQ = bool(os.environ.get('JZ_HQ'))          # render PC with a graphics card: full 1080p + more samples
RES = (1920, 1080) if HQ else (1280, 720)
NAME = os.environ.get('JZ_NAME') or EP_NAME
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
        md.show_viewport = False            # fur only for the render: keeps frame_set() fast while animating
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
                      ('material', mi), ('display_step', 3), ('render_step', 3),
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
            sneeze=dict(lid=0.85, pupil=1.0, brow=1.0, tilt=-0.6, mouth=0.5, eye=1.0),
            hot=dict(lid=0.42, pupil=0.95, brow=0.45, tilt=-0.7, mouth=0.4, eye=0.98),
            determined=dict(lid=0.3, pupil=0.85, brow=-0.35, tilt=0.8, mouth=0.04, eye=1.0),
            sad=dict(lid=0.38, pupil=1.25, brow=0.8, tilt=-1.3, mouth=0.08, eye=1.0),
            proud=dict(lid=0.38, pupil=1.05, brow=0.6, tilt=-0.2, mouth=0.28, eye=1.0),
            excited=dict(lid=-0.12, pupil=1.25, brow=1.3, tilt=-0.35, mouth=0.75, eye=1.14),
            ouch=dict(lid=0.78, pupil=0.8, brow=1.1, tilt=-1.0, mouth=0.6, eye=1.0),
            sleep=dict(lid=1.05, pupil=1.0, brow=-0.1, tilt=0.0, mouth=0.06, eye=1.0),
            dizzy=dict(lid=0.2, pupil=0.7, brow=0.9, tilt=-0.5, mouth=0.35, eye=1.06))


class Face:
    def __init__(self, rig, eyes, brows, jaw, jaw_max=0.5, brow_amp=0.045):
        self.rig, self.eyes, self.brows, self.jaw, self.jaw_max = rig, eyes, brows, jaw, jaw_max
        self.brow_amp = brow_amp                     # brow travel in metres: scale it with the head size (mouse ~0.016)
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
            obj_key(b, fr, loc=(bx, by, bz + self.brow_amp * e['brow']), rot=(0, s * e['tilt'] * 0.55, 0))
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
    for k, v in (('taa_render_samples', 64 if HQ else globals().get('EP_SAMPLES', 32)), ('ray_tracing_method', 'SCREEN'), ('fast_gi_method', 'GLOBAL_ILLUMINATION'), ('use_gtao', True), ('gtao_distance', 0.6), ('use_soft_shadows', True),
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
    for k, v in (('hair_type', 'STRAND'), ('hair_subdiv', 0)):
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




# ============================== part: cast_fables.py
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

# ============================== part: cast_common.py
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

# ============================== part: design_tail.py
"""Jungle Zone Blender - DESIGN SHEET tail: turnaround (front / 3-4 / side / back) + expression close-ups + a size line-up for
every character in DESIGN_CAST, in a grey studio. One run of 0_DESIGN.bat = the one design round of the PLAYBOOK.
DESIGN_CAST = [(key, build_fn, body_centre_z, turnaround_dist, closeup_dist, head_offset)] is set by the cast part."""

DESIGN_EXPR = ('neutral', 'happy', 'laugh', 'shock', 'angry', 'worried', 'sad', 'excited')


def studio():
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
    g = bpy.context.active_object
    g.name = 'floor'
    g.data.materials.append(M['studio'])
    w = bpy.data.worlds.new('studio')
    SC.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.2, 0.21, 0.22, 1)
    bg.inputs['Strength'].default_value = 0.9
    for nm, en, sz, loc, col in (('key', 700, 4, (-3.5, -4.5, 5.0), (1.0, 0.95, 0.88)), ('fill', 260, 5, (4.5, -3.5, 2.5), (0.85, 0.9, 1.0)),
                                 ('rim', 500, 3, (1.0, 5.0, 4.0), (1.0, 0.92, 0.82))):
        L = bpy.data.lights.new(nm, 'AREA')
        L.energy = en
        L.size = sz
        L.color = col
        o = link(bpy.data.objects.new(nm, L))
        o.location = loc
        o.rotation_euler = (Vector((0, 0, 0.9)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


def render_to(name, cam, pos, tgt, lens):
    cam.location = pos
    cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    SC.render.filepath = os.path.join(FR, name + '.png')
    if os.path.exists(SC.render.filepath):
        return
    t1 = time.time()
    bpy.ops.render.render(write_still=True)
    log('render', name, '%.1f s' % (time.time() - t1))


def main():
    t0 = time.time()
    studio()
    built = []
    for key, fn, cz, dist, cdist, hoff in DESIGN_CAST:
        c = fn()
        built.append((key, c, cz, dist, cdist, hoff))
        for i, ex in enumerate(DESIGN_EXPR):
            c['face'].set(1 + 10 * i, ex, look=(0, 0))
        r = c['rig']
        for s in 'LR':                                   # relaxed arms, a friendly head tilt
            if 'arm' + s in r.arm.pose.bones:
                r.rot('arm' + s, 1, side=(0.12 if s == 'L' else -0.12))
        r.rot('head', 1, fwd=0.08)
    setup_render()
    SC.view_settings.exposure = -0.2
    log('built in %.1f s' % (time.time() - t0))
    cd = bpy.data.cameras.new('cam')
    cam = link(bpy.data.objects.new('cam', cd))
    SC.camera = cam
    for j, (key, c, cz, dist, cdist, hoff) in enumerate(built):
        for k, (_, o, *_r) in enumerate(built):
            o['rig'].arm.location = (0, 0, 0) if k == j else (40.0 + 10 * k, 40.0, 0.0)
        SC.frame_set(1)
        ctr = Vector((0, 0, cz))
        for nm, ang in (('1front', 0), ('2threeq', 35), ('3side', 90), ('4back', 180)):
            a = math.radians(ang)
            d = Vector((math.sin(a), -math.cos(a), 0.0))
            render_to('%s_%s' % (key, nm), cam, ctr + d * dist + Vector((0, 0, cz * 0.25)), ctr, 50)
        for i, ex in enumerate(DESIGN_EXPR):
            SC.frame_set(1 + 10 * i)
            hw = c['rig'].head_world(hoff)
            a = math.radians(22)
            pos = hw + Vector((math.sin(a), -math.cos(a), 0.0)) * cdist + Vector((0, 0, cdist * 0.04))
            render_to('%s_x%d_%s' % (key, i, ex), cam, pos, hw, 55)
    # size line-up: everybody together, happy
    xs = [(-0.5 + i * 1.0) for i in range(len(built))]
    for (key, c, *_r), x in zip(built, xs):
        c['rig'].arm.location = (x * (len(built) > 1), -0.3 if c['rig'].head_world().z < 0.6 else 0.0, 0)
    SC.frame_set(11)
    top = max(c['rig'].head_world().z for _, c, *_r in built)
    render_to('all_happy', cam, Vector((0.2, -4.2 * max(1.0, top), top * 0.7)), (0.0, 0, top * 0.5), 45)


try:
    log('=== DESIGN %s start' % EP_FRAMES, time.ctime())
    main()
    log('DONE')
except Exception:
    log('ERROR:\n' + traceback.format_exc())
finally:
    LOG.close()
