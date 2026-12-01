# AUTO-BUILT by blender/build.py from blender/parts/* - edit the parts, not this file
EP_FRAMES = 'frames_oasis_v13'
EP_FPS = 24
EP_SAMPLES = 20
EP_DUR = 296.0
EP_NAME = 'JZ_Ep1_Oasis'
EP_EXPOSURE = -0.3
EP_SOUND = 'soundtrack_oasis.mp3'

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




# ============================== part: life.py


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


# ============================== part: oasis_world.py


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

# ============================== part: fx_props.py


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

# ============================== part: ep_oasis.py


# ============================================================== EPISODE: "Pebble's melting surprise"  (~4:56)
# Beats (s): 0 balloon crash -> 4.2 BOING on Dune's hump -> 5 SPLASH -> 13 cake + thermometer -> 17 PARTY AT SUNSET card
# 20-40 Dune's shade / date distraction | 40-58 palm shade slides away (time lapse) | 58-75 hot pond toe | 75-95 fanning sand
# 95-112 mirage iceberg dive | 112-125 map on Dune's face -> COOL CAVE | 125-152 mount + leave (subscribe ~146)
# 152-176 dunes + slog up the big dune | 176-190 palm-frond sled + cooler catch | 190-214 sandstorm hug | 214-230 canyon
# 230-258 crystal cave, cooler cools, HAPPY BIRTHDAY DUNE | 258-268 candle blow -> cream splat (biggest laugh)
# 268-288 starry night, Pebble sleeps on Dune's hump | 288-296 The End + subscribe
D = None
P = None
C = {}          # props


def ease_keys(o):
    """snappy cartoon timing: Bezier with auto-clamped handles on everything keyed so far (cameras stay linear)"""
    for fc in _fcurves(o):
        for kp in fc.keyframe_points:
            if kp.interpolation not in ('CONSTANT',):
                kp.interpolation = 'BEZIER'
                kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'


def X(face, t, expr, look=None):
    face.set(F(t), expr, look=look)


# ---------------------------------------------------------------- Dune poses
def dune_stand(fr):
    dune_legs(fr)
    for b in ('root', 'chest', 'neck0', 'neck1', 'neck2', 'head', 'hump', 'hump2', 'tail1'):
        D['rig'].rot(b, fr)


def dune_kush(fr, head_down=0.0):
    """lying down camel style: legs folded under, belly on the ground"""
    dune_legs(fr, fl=1.25, fs=-2.55, ff=0.5, hl=1.4, hs=-2.45, hf=0.6)
    r = D['rig']
    r.rot('neck0', fr, fwd=-0.15 + 0.5 * head_down)
    r.rot('neck1', fr, fwd=0.25 * head_down)
    r.rot('head', fr, fwd=0.35 * head_down)


def dune_haunch(fr):
    dune_legs(fr, fl=-0.1, fs=-0.9, ff=0.4, hl=1.35, hs=-2.1, hf=0.6)


def dune_at(fr, x, y, yaw, pose='stand', z=None, pitch=None, sc=None):
    zz = {'stand': 0.0, 'kush': -0.6, 'haunch': -0.36}[pose] if z is None else z
    pt = {'stand': None, 'kush': 0.0, 'haunch': -0.45}[pose] if pitch is None else pitch
    place(D, fr, x, y, yaw, zz, pitch=pt, sc=sc)
    {'stand': dune_stand, 'kush': dune_kush, 'haunch': dune_haunch}[pose](fr)


def dune_trot(t0, t1, p0, p1, yaw, speed=2.2):
    dune_walk(F(t0), F(t1), p0, p1, yaw, speed=speed, stride=1.35, bob=2.0)


def dune_slog(t0, t1, p0, p1, yaw):
    dune_walk(F(t0), F(t1), p0, p1, yaw, speed=0.9, stride=0.8, bob=0.6)
    for fr in range(F(t0), F(t1), 6):
        D['rig'].rot('neck0', fr, fwd=0.25)


def dune_head(fr, neck0=0.0, neck1=0.0, neck2=0.0, head=0.0, side=0.0):
    r = D['rig']
    r.rot('neck0', fr, fwd=neck0, side=side * 0.4)
    r.rot('neck1', fr, fwd=neck1, side=side * 0.3)
    r.rot('neck2', fr, fwd=neck2, side=side * 0.3)
    r.rot('head', fr, fwd=head, side=side * 0.3)


# ---------------------------------------------------------------- Pebble poses
def peb_at(fr, x, y, yaw, z=0.0, pitch=None, roll=0.0, sc=None):
    place(P, fr, x, y, yaw, z, pitch=pitch, roll=roll, sc=sc)


def peb_hold(fr):
    peb_flips(fr, -0.28, 0.85, 0.25)


def peb_idle(fr):
    peb_flips(fr, 0.18, 0.0, 0.0)
    for b in ('root', 'chest', 'head'):
        P['rig'].rot(b, fr)


def peb_waddle_t(t0, t1, p0, p1, yaw, hold=False):
    peb_waddle(F(t0), F(t1), p0, p1, yaw)
    if hold:
        for fr in range(F(t0), F(t1) + 1, 2):
            peb_hold(fr)


def peb_hopz(t0, t1, p0, p1, yaw, h=0.6, z0=0.0, z1=0.0, spin=0.0):
    """ballistic hop/fly from p0 to p1 (with squash on take-off and landing)"""
    f0, f1 = F(t0), F(t1)
    for fr in range(f0, f1 + 1, 2):
        u = (fr - f0) / max(1, f1 - f0)
        x = p0[0] + (p1[0] - p0[0]) * u
        y = p0[1] + (p1[1] - p0[1]) * u
        z = z0 + (z1 - z0) * u + 4 * h * u * (1 - u)
        peb_at(fr, x, y, yaw, z, pitch=spin * u, sc=(1, 1, 1))
    peb_at(f0 - 2, p0[0], p0[1], yaw, z0, pitch=0.0, sc=(1.12, 1.12, 0.84))
    peb_at(f1 + 3, p1[0], p1[1], yaw, z1, pitch=0.0, sc=(1.14, 1.14, 0.82))
    peb_at(f1 + 7, p1[0], p1[1], yaw, z1, pitch=0.0, sc=(1, 1, 1))


# ---------------------------------------------------------------- riding (Pebble on Dune's back) via a keyed Child Of
RIDE = {}


def ride_setup():
    """riding = a SEAT empty parented to Dune + a Copy Transforms constraint on Pebble (influence 0/1, constant).
    Pebble's own keys always stay in WORLD space (no space switching on one F-curve - see ARTIST_HANDBOOK lessons)."""
    seat = empty('peb_seat', tuple(SEAT), parent=D['rig'].arm)
    con = P['rig'].arm.constraints.new('COPY_TRANSFORMS')
    con.target = seat
    con.influence = 0.0
    con.keyframe_insert('influence', frame=1)
    RIDE['con'], RIDE['seat_obj'] = con, seat
    RIDE['seat'] = (SEAT.copy(), 0.0)


SEAT = Vector((0, 0.04, 1.42))                   # between the humps, in Dune's object space


def dune_world(fr):
    SC.frame_set(fr)
    return D['rig'].arm.matrix_world.copy()


def _const_influence(con):
    for fc in _fcurves(con.id_data):
        if 'influence' in fc.data_path:
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'


def _seat_key(fr, loc=None, rot=None):
    e = RIDE['seat_obj']
    if loc is not None:
        e.location = loc
        e.keyframe_insert('location', frame=fr)
    if rot is not None:
        e.rotation_euler = rot
        e.keyframe_insert('rotation_euler', frame=fr)


def ride_on(fr):
    """from frame fr Pebble sits between the humps and moves with Dune"""
    con = RIDE['con']
    con.influence = 0.0
    con.keyframe_insert('influence', frame=fr - 1)
    con.influence = 1.0
    con.keyframe_insert('influence', frame=fr)
    _seat_key(fr, loc=SEAT, rot=(0, 0, 0))
    _const_influence(con)


def ride_bounce(t0, t1, amp=0.03, freq=2.4):
    for fr in range(F(t0), F(t1), 3):
        _seat_key(fr, loc=SEAT + Vector((0, 0, amp * abs(math.sin((fr / FPS) * freq * math.pi)))))
    _seat_key(F(t1), loc=SEAT)


def ride_off(fr):
    """Pebble leaves the back at frame fr: returns his world position there (his own world keys continue from it)"""
    Mw = dune_world(fr)
    _seat_key(fr - 1, loc=SEAT, rot=(0, 0, 0))
    con = RIDE['con']
    con.influence = 1.0
    con.keyframe_insert('influence', frame=fr - 1)
    con.influence = 0.0
    con.keyframe_insert('influence', frame=fr)
    wpos = Mw @ SEAT
    a = P['rig'].arm
    a.location = wpos
    a.rotation_euler = (0, 0, Mw.to_euler().z)
    a.scale = (1, 1, 1)
    a.keyframe_insert('location', frame=fr)
    a.keyframe_insert('rotation_euler', frame=fr)
    a.keyframe_insert('scale', frame=fr)
    _const_influence(con)
    return wpos


# ---------------------------------------------------------------- props on characters (two copies: free in the world / held)
def build_props():
    fx_mats()
    C['cool'] = make_cooler('cooler')                                      # free copy (world)
    C['cake_in'] = make_cake('cake_in', C['cool']['root'], (0, 0, 0.03))  # inside the free cooler
    C['cool_h'] = make_cooler('cooler_held', None, (0, -0.25, 0.3))       # held by Pebble (built at his rest pose)
    for o in [C['cool_h']['root']]:
        P['rig'].attach(o, 'chest')
    C['cards'] = [make_card('party_card', 'PARTY AT\nSUNSET', None, (0.16, -0.24, 0.42), sun=True)]
    P['rig'].attach(C['cards'][0], 'chest')
    C['map'] = make_map('map_free', None, (0, 0, -60))
    C['map_face'] = make_map('map_face', None, (0, -1.02, 1.78))           # stuck on Dune's face
    D['rig'].attach(C['map_face'], 'head')
    C['frond'] = make_frond_sled('frond_free')
    C['frond_mouth'] = make_frond_sled('frond_mouth')
    C['frond_mouth'].location = (0.02, -1.08, 1.6)
    C['frond_mouth'].rotation_euler = (0, 0, 0)
    D['rig'].attach(C['frond_mouth'], 'head')
    C['balloon'] = make_balloon('balloon')
    C['iceberg'] = make_iceberg('mirage', 31.0, -3.5)
    C['storm'], C['storm_v'] = make_storm(86.0, 0.0)
    C['cake'] = make_cake('cake_cave', None, (401.2, 3.0, 0.42))
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.25, depth=0.4, location=(401.2, 3.0, 0.2))
    st = bpy.context.active_object
    st.name = 'cave_stone_table'
    st.data.materials.append(M['cave'])
    # cream splat mask on Pebble's face + tears for Dune
    hp = Vector(P['rig'].arm.data.bones['head'].tail_local)
    C['cream'] = pv_ball('cream_mask', tuple(hp + Vector((0, -0.12, 0.0))), (0.12, 0.05, 0.11), FXM['cream'], seg=20, sub=1)
    P['rig'].attach(C['cream'], 'head')
    C['sand_mounds'] = [ball('sandmound%d' % i, (0, 0, -40), (1.0, 0.9, 0.6), M['sand'], seg=24) for i in range(2)]
    # start states
    for k in ('map_face', 'frond_mouth'):
        key_vis(C[k], 1, False)
    key_vis(C['cool_h']['root'], 1, False)
    key_vis(C['cards'][0], 1, False)
    key_vis(C['iceberg'], 1, False)
    key_vis(C['cream'], 1, False)
    key_vis(C['map'], 1, False)
    for m in C['sand_mounds']:
        key_vis(m, 1, False)


def heat_all(t, level):
    heat(C['cool'], t, level)
    heat(C['cool_h'], t, level)


def hold_cooler(t, x=None, y=None, z=None):
    """Pebble picks the cooler up (free copy hidden) at t"""
    key_vis(C['cool']['root'], F(t), False)
    key_vis(C['cool_h']['root'], F(t), True)


def drop_cooler(t, x, y, yaw=0.0, z=None):
    key_vis(C['cool_h']['root'], F(t), False)
    key_vis(C['cool']['root'], F(t), True)
    obj_key(C['cool']['root'], F(t), loc=(x, y, ground_h(x, y) if z is None else z), rot=(0, 0, math.radians(yaw)))


def cooler_fly(t0, t1, p0, p1, h=1.0, spin=6.0):
    f0, f1 = F(t0), F(t1)
    o = C['cool']['root']
    for fr in range(f0, f1 + 1, 2):
        u = (fr - f0) / max(1, f1 - f0)
        obj_key(o, fr, loc=(p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, p0[2] + (p1[2] - p0[2]) * u + 4 * h * u * (1 - u)),
                rot=(spin * u, 0.5 * spin * u, 0))


# ---------------------------------------------------------------- the story
def animate():
    global D, P
    D = build_dune()
    P = build_pebble()
    df, pf = D['face'], P['face']
    dr, pr = D['rig'], P['rig']
    build_props()
    ride_setup()
    cool, bal = C['cool'], C['balloon']
    hp0 = W['hook_palm']
    crown = hp0['top']
    DX, DY = -2.4, 0.6                       # Dune's rug spot
    # ---- light cycle
    for (t, e, az, se, sc, sky, n, mo) in ((0, 12, 100, 3.2, (1.0, 0.8, 0.6), 0.4, 0, 0), (40, 34, 105, 4.5, (1.0, 0.92, 0.8), 0.45, 0, 0),
                                           (42, 55, 110, 5.2, (1.0, 0.95, 0.88), 0.5, 0, 0), (48, 62, 165, 5.4, (1.0, 0.96, 0.9), 0.5, 0, 0),
                                           (55, 58, 225, 5.4, (1.0, 0.96, 0.9), 0.5, 0, 0), (150, 46, 235, 5.0, (1.0, 0.93, 0.84), 0.47, 0, 0),
                                           (176, 32, 240, 4.6, (1.0, 0.88, 0.74), 0.45, 0, 0), (214, 14, 245, 3.6, (1.0, 0.68, 0.42), 0.35, 0, 0),
                                           (228, 4, 248, 2.6, (1.0, 0.5, 0.28), 0.25, 0.1, 0), (262, 0, 250, 0.6, (1.0, 0.4, 0.25), 0.08, 0.6, 0.2),
                                           (268, -2, 250, 0.0, (1.0, 0.4, 0.25), 0.07, 1.0, 1.0), (296, -2, 250, 0.0, (1.0, 0.4, 0.25), 0.07, 1.0, 1.0)):
        daylight(F(t), e, az, se, sc, sky, n, mo)
    # ================= A) HOOK: balloon crash, tumble, BOING, SPLASH (0-13)
    dune_at(1, DX, DY, 20, 'kush')
    dune_kush(1, head_down=1.0)
    X(df, 0, 'sleep')
    bal_r = bal['root']
    for t, (x, y, z) in ((0.0, (-14.0, 1.4, 9.5)), (1.0, (-7.5, 1.8, 7.6)), (1.8, (crown.x - 0.9, crown.y + 0.2, crown.z + 0.2))):
        obj_key(bal_r, F(t), loc=(x, y, z + 0.0), rot=(0, 0.05 * math.sin(t * 3), 0))
    for t, s in ((0.0, 1.0), (0.6, 0.94), (1.2, 1.02), (1.8, 1.0), (2.0, 1.1), (2.25, 0.45), (2.6, 0.12)):
        obj_key(bal['env'], F(t), scale=(s * (1.2 if t == 2.0 else 1.0), s, s * (0.6 if t >= 2.25 else 1.0)))
    for t, s in ((0.0, 1.0), (0.3, 0.4), (0.5, 1.2), (0.9, 0.3), (1.3, 1.1), (1.8, 0.0)):         # sputtering burner
        obj_key(bal['fire'], F(t), scale=(s, s, s))
    obj_key(bal_r, F(2.2), loc=(crown.x - 0.6, crown.y + 0.1, crown.z - 0.1), rot=(0.2, 0.5, 0))           # basket snags in the crown
    obj_key(bal_r, F(3.0), loc=(crown.x - 0.45, crown.y + 0.05, crown.z - 0.9), rot=(0.4, 0.9, 0.2))
    # Pebble in the basket, holding the cooler
    pr.arm.parent = None
    hold_cooler(0.0)
    key_vis(cool['root'], 1, False)
    for t, (x, y, z) in ((0.0, (-14.0, 1.4, 9.5 + 0.35)), (1.0, (-7.5, 1.8, 7.6 + 0.35)), (1.8, (crown.x - 0.9, crown.y + 0.2, crown.z + 0.55))):
        obj_key(pr.arm, F(t), loc=(x, y, z), rot=(0, 0, math.radians(-30)))
        peb_hold(F(t))
    X(pf, 0, 'excited', look=(0.3, -0.1))
    X(pf, 1.4, 'shock')
    # 2.2: catapulted out -> frond 1 -> frond 2 -> Dune's hump -> pond
    path = [(2.2, (crown.x - 0.7, crown.y + 0.1, crown.z + 0.4)), (2.75, (crown.x + 0.9, crown.y - 0.7, crown.z - 0.9)),
            (3.3, (crown.x + 0.2, crown.y - 1.0, crown.z - 2.4)), (4.2, (DX + 0.05, DY - 0.05, 1.12))]
    spin = 0.0
    for i in range(len(path) - 1):
        (ta, pa), (tb, pb) = path[i], path[i + 1]
        f0, f1 = F(ta), F(tb)
        for fr in range(f0, f1 + 1, 2):
            u = (fr - f0) / max(1, f1 - f0)
            spin += 0.35
            obj_key(pr.arm, fr, loc=(pa[0] + (pb[0] - pa[0]) * u, pa[1] + (pb[1] - pa[1]) * u, pa[2] + (pb[2] - pa[2]) * u + 0.5 * 4 * u * (1 - u)),
                    rot=(spin, 0.3 * math.sin(spin), math.radians(-30)))
            peb_flips(fr, 1.3 * math.sin(fr * 0.9), 0.3, 0.5)
    # the fronds he hits bend down and spring back
    fr1 = hp0['fronds'][1]
    for t, a in ((2.7, 0.0), (2.8, 0.5), (3.0, -0.2), (3.3, 0.1), (3.6, 0.0)):
        obj_key(fr1, F(t), scale=(1, 1, 1))
        fr1.rotation_euler.x = a
        fr1.keyframe_insert('rotation_euler', index=0, frame=F(t))
    X(pf, 2.3, 'ouch')
    # BOING on the hump: hump squash, Dune's eyes snap open
    dr.scale('hump', F(4.1), 1.0)
    dr.scale('hump', F(4.25), (1.15, 1.15, 0.6))
    dr.scale('hump', F(4.45), (0.9, 0.9, 1.15))
    dr.scale('hump', F(4.7), 1.0)
    obj_key(pr.arm, F(4.25), loc=(DX + 0.05, DY - 0.05, 0.98), rot=(0, 0, math.radians(-30)), scale=(1.2, 1.2, 0.7))
    # cooler separates: flies onto the rug in front of Dune
    hold_cooler(0.0)
    key_vis(C['cool_h']['root'], F(4.3), False)
    key_vis(cool['root'], F(4.3), True)
    cooler_fly(4.3, 5.3, (DX + 0.05, DY - 0.2, 1.1), (DX + 1.0, DY - 0.85, ground_h(DX + 1.0, DY - 0.85)), h=0.9, spin=6.28)
    obj_key(cool['root'], F(5.45), rot=(6.28, 3.14, 0))
    # Pebble bounces into the pond -> SPLASH
    f0, f1 = F(4.3), F(5.1)
    pa, pb = (DX + 0.05, DY - 0.05, 1.0), (0.1, 4.3, -0.1)
    for fr in range(f0, f1 + 1, 2):
        u = (fr - f0) / max(1, f1 - f0)
        obj_key(pr.arm, fr, loc=(pa[0] + (pb[0] - pa[0]) * u, pa[1] + (pb[1] - pa[1]) * u, pa[2] + (pb[2] - pa[2]) * u + 1.6 * 4 * u * (1 - u)),
                rot=(math.radians(-40 * u), 0, math.radians(-30)), scale=(1, 1, 1))
    obj_key(pr.arm, F(5.2), loc=(0.1, 4.3, -0.9), rot=(0, 0, math.radians(160)))
    splash(5.1, 0.1, 4.3, -0.06, 1.3, seed=1)
    X(df, 4.25, 'shock')
    dune_kush(F(4.25), head_down=0.0)
    dr.rot('head', F(4.4), fwd=-0.25)
    # 5.6 Dune springs up (anticipation: dips, then pushes up), looks around
    dune_at(F(5.6), DX, DY, 20, 'kush')
    dune_at(F(5.8), DX, DY, 20, 'kush', z=-0.66)
    dune_at(F(6.3), DX, DY, 20, 'stand', sc=(0.96, 0.96, 1.06))
    dune_at(F(6.5), DX, DY, 20, 'stand', sc=(1, 1, 1))
    overlap(D, F(6.2), F(7.6), ['hump', 'hump2', 'tail1', 'tail2'], amp=0.15, freq=2.4)
    dune_head(F(6.8), side=0.4)
    df.look(F(6.8), 0.6, 0.0)
    dune_head(F(7.4), side=-0.3)
    df.look(F(7.4), -0.5, -0.2)
    # 6.0 Pebble pops up in the pond, spits a water fountain, swims to the shore
    peb_at(F(6.0), 0.1, 4.3, 160, -0.55, pitch=0)
    peb_at(F(6.3), 0.1, 4.3, 160, -0.32, pitch=0)
    X(pf, 6.3, 'dizzy')
    puff(6.5, 0.1, 4.15, 0.45, FXM['drop'], 0.6, n=8, seed=3, up=1.0, spread=0.3, dur=0.6)
    peb_at(F(7.3), 0.05, 3.2, 200, -0.3, pitch=0)
    peb_flips(F(6.6), 1.2, -0.4, 0.4)
    peb_flips(F(7.0), 0.4, 0.6, 0.0)
    peb_flips(F(7.3), 1.2, -0.4, 0.4)
    # 7.4 out of the water, sees the cooler next to Dune -> panic belly slide to save it
    peb_at(F(7.7), 0.0, 2.7, 200, 0.0, pitch=0)
    X(pf, 7.8, 'shock', look=(-0.6, 0.1))
    puff(7.7, 0.0, 2.6, 0.2, FXM['drop'], 0.5, n=8, seed=4, up=0.2, spread=0.5, dur=0.7)
    peb_at(F(8.2), -0.15, 2.3, 210, 0.15, pitch=math.radians(78))
    peb_flips(F(8.2), 0.2, -1.4, 0.0)
    peb_at(F(9.3), -1.05, 0.05, 210, 0.15, pitch=math.radians(78))
    puff(8.4, -0.4, 1.8, 0.05, FXM['sandp'], 0.6, n=8, seed=5, up=0.3, spread=0.4, dur=0.8)
    # Dune bends down to sniff the cooler (curious)
    X(df, 8.0, 'neutral', look=(0.3, -0.5))
    dune_head(F(8.0), neck0=0.0)
    dune_head(F(9.0), neck0=0.55, neck1=0.25, neck2=0.15, head=0.25)
    # Pebble grabs it first and hugs it: contact!
    peb_at(F(9.5), -1.3, -0.15, 240, 0.0, pitch=0.0, sc=(1.1, 1.1, 0.9))
    peb_at(F(9.7), -1.3, -0.15, 240, 0.0, pitch=0.0, sc=(1, 1, 1))
    hold_cooler(9.5)
    peb_hold(F(9.5))
    X(pf, 9.6, 'angry')
    pr.rot('root', F(9.8), side=0.15)
    X(df, 9.8, 'shock')
    dune_head(F(10.1), neck0=0.2, neck1=0.0, head=-0.2)
    # 10.5-13 Dune leans closer, Pebble backs away
    dune_head(F(11.2), neck0=0.45, neck1=0.2, head=0.1)
    X(df, 11.0, 'happy')
    peb_waddle_t(10.6, 11.8, (-1.3, -0.15), (-0.6, -0.9), 240, hold=True)
    X(pf, 10.8, 'worried')
    # 12-17 thermometer check -> open the lid a crack -> cold mist + the cake -> SLAM on Dune's nose
    heat_all(0, 0.22)
    heat_all(12.0, 0.25)
    heat_all(13.5, 0.4)
    drop_cooler(12.0, -0.45, -1.1, 30)
    peb_at(F(12.0), -0.6, -0.75, 200, 0.0, pitch=0)
    peb_idle(F(12.0))
    pr.rot('chest', F(12.3), fwd=0.35)
    pr.rot('head', F(12.3), fwd=0.3)
    X(pf, 12.4, 'neutral', look=(0.0, -0.6))
    X(pf, 13.6, 'shock')
    for t, a in ((14.2, 0.0), (14.5, -0.7), (16.2, -0.7), (16.35, 0.0)):
        obj_key(cool['lid'], F(t), rot=(a, 0, 0))
    puff(14.45, -0.45, -1.1, 0.35, FXM['mist'], 0.4, n=9, seed=6, up=0.8, spread=0.3, dur=1.4)
    X(pf, 14.6, 'love')
    dune_head(F(14.4), neck0=0.55, neck1=0.35, neck2=0.2, head=0.3)
    X(df, 14.7, 'excited')
    dr.rot('head', F(16.3), fwd=0.32)
    X(df, 16.4, 'ouch')
    dune_head(F(16.6), neck0=0.1, neck1=0.0, head=-0.35)
    X(pf, 16.3, 'angry')
    # 17-20 PARTY AT SUNSET card -> points at the sun -> worried at the thermometer
    pr.rot('chest', F(16.8))
    pr.rot('head', F(16.8))
    key_vis(C['cards'][0], F(17.0), True)
    peb_flips(F(17.0), -0.2, 1.0, 0.2)
    X(pf, 17.1, 'proud')
    peb_flips(F(18.6), 1.3, -0.6, 0.0)
    pr.rot('head', F(18.6), fwd=-0.5)
    pf.look(F(18.6), 0.3, 0.8)
    key_vis(C['cards'][0], F(19.2), False)
    X(pf, 19.4, 'worried', look=(0.0, -0.5))
    X(df, 18.0, 'neutral', look=(0.3, 0.6))
    X(df, 19.8, 'determined')
    dune_head(F(19.8), neck0=-0.1, head=0.15)
    dune_head(F(20.1), neck0=-0.1, head=-0.15)
    # ================= 20-40: heat + Dune's shade + a falling date distracts him
    heat_all(20.0, 0.42)
    X(pf, 21.0, 'hot')
    sweat(pr, 21.2, seed=7)
    dune_walk(F(21.0), F(23.0), (DX, DY), (-1.3, -0.3), 60, speed=1.1)
    dune_stand(F(23.2))
    peb_at(F(23.0), -0.6, -0.75, 200, 0.0, pitch=0)
    peb_waddle_t(23.4, 24.4, (-0.6, -0.75), (-0.95, -0.1), 330)
    drop_cooler(24.6, -0.75, -0.05, 0)
    peb_at(F(24.8), -0.95, -0.1, 0, -0.15, pitch=0, sc=(1.05, 1.05, 0.85))
    peb_idle(F(24.8))
    X(pf, 25.0, 'happy')
    # PLOP: a date falls from the palm onto the sand in front of Dune -> he follows it -> shade gone -> sizzle
    dt = ball('falling_date', (crown.x + 0.3, crown.y - 0.4, crown.z - 0.4), (0.035, 0.035, 0.05), M['date'], seg=10)
    obj_key(dt, F(26.0), loc=(crown.x + 0.3, crown.y - 0.4, crown.z - 0.4))
    obj_key(dt, F(26.9), loc=(0.4, -1.6, ground_h(0.4, -1.6) + 0.04))
    X(df, 27.0, 'excited', look=(0.5, -0.4))
    dune_walk(F(27.3), F(29.3), (-1.3, -0.3), (0.2, -1.3), 120, speed=1.3)
    dune_head(F(29.5), neck0=0.6, neck1=0.3, neck2=0.2, head=0.3)
    df.mouth(F(29.7), 0.35)
    df.mouth(F(30.0), 0.0)
    key_vis(dt, F(30.0), False)
    X(df, 30.2, 'happy')
    for t in (30.4, 30.8, 31.2):
        df.mouth(F(t), 0.25)
        df.mouth(F(t + 0.2), 0.05)
    X(pf, 28.6, 'ouch')
    sweat(pr, 28.6, n=4, seed=8)
    puff(28.7, -0.95, -0.1, 0.9, FXM['mist'], 0.4, n=6, seed=9, up=0.6, spread=0.15, dur=0.9)
    pr.scale('root', F(28.6), 1.0)
    pr.scale('root', F(28.8), (1.1, 1.1, 0.88))
    pr.scale('root', F(29.1), 1.0)
    # Pebble pushes the cooler into Dune's new shadow, then pushes Dune's leg to keep him still
    hold_cooler(29.6)
    peb_hold(F(29.6))
    peb_waddle_t(29.8, 31.6, (-0.95, -0.1), (0.05, -0.75), 120, hold=True)
    drop_cooler(31.8, 0.15, -0.55, 0)
    X(pf, 32.0, 'determined')
    peb_at(F(32.2), 0.25, -0.65, 140, 0.0, pitch=0)
    peb_flips(F(32.2), -0.1, 1.3, 0.0)
    pr.rot('chest', F(32.4), fwd=0.4)
    peb_flips(F(32.6), -0.1, 1.5, 0.0)
    X(df, 32.6, 'shock')
    dr.rot('chest', F(32.6), side=0.0)
    dr.rot('chest', F(32.8), side=-0.08)
    dr.rot('chest', F(33.1), side=0.0)
    X(df, 33.6, 'happy')
    dune_head(F(34.0), neck0=0.0, side=-0.5)
    X(pf, 34.4, 'proud')
    pr.rot('chest', F(34.4))
    peb_idle(F(34.6))
    heat_all(36.0, 0.45)
    peb_at(F(35.0), 0.25, -0.65, 140, 0.0, pitch=0)
    peb_waddle_t(36.0, 38.0, (0.25, -0.65), (3.0, 0.9), 70)
    X(pf, 36.0, 'determined')
    hold_cooler(35.8)
    for fr in range(F(36.0), F(38.0), 2):
        peb_hold(fr)
    dune_walk(F(36.5), F(39.0), (0.2, -1.3), (3.2, -0.3), 75, speed=1.1)
    dune_stand(F(39.2))
    X(df, 38.0, 'neutral')
    # ================= 40-58: palm shade gag (time lapse: the shadow keeps sliding away)
    P_SH = (5.6, 1.3)
    peb_waddle_t(38.2, 40.0, (3.0, 0.9), P_SH, 90, hold=True)
    drop_cooler(40.2, P_SH[0] + 0.3, P_SH[1] - 0.2, 0)
    peb_at(F(40.4), P_SH[0], P_SH[1], 20, -0.12, pitch=0, sc=(1.05, 1.05, 0.88))
    peb_idle(F(40.4))
    X(pf, 40.6, 'happy')
    for i, (t, dx, dy) in enumerate(((44.5, 0.9, -0.9), (49.0, 1.7, 0.2), (53.0, 0.8, 1.6))):
        X(pf, t - 0.4, 'shock')
        puff(t - 0.4, P_SH[0], P_SH[1], 0.85, FXM['mist'], 0.3, n=5, seed=20 + i, up=0.5, spread=0.1, dur=0.6)
        hold_cooler(t)
        peb_waddle_t(t, t + 0.9 - 0.15 * i, P_SH, (P_SH[0] + dx, P_SH[1] + dy), 90 + 60 * i, hold=True)
        P_SH = (P_SH[0] + dx, P_SH[1] + dy)
        drop_cooler(t + 1.0, P_SH[0] + 0.3, P_SH[1] - 0.2, 0)
        peb_at(F(t + 1.1), P_SH[0], P_SH[1], 20, -0.12, pitch=0, sc=(1.05, 1.05, 0.88))
        X(pf, t + 1.2, 'hot' if i < 2 else 'dizzy')
    dune_at(F(41.0), 3.2, -0.3, 75)
    X(df, 45.5, 'happy')
    dune_head(F(46.0), neck0=-0.1, side=0.5)
    df.look(F(46.0), 0.5, 0.0)
    X(df, 54.0, 'laugh')
    for fr in range(F(54.0), F(56.0), 3):
        df.mouth(fr, 0.5 + 0.3 * ((fr // 3) % 2))
    X(df, 56.2, 'happy')
    heat_all(57.0, 0.5)
    # ================= 58-75: the pond is HOT (toe test)
    PX, PY = 3.5, 2.75
    hold_cooler(57.0)
    peb_waddle_t(57.0, 59.5, P_SH, (PX, PY), 200, hold=True)
    drop_cooler(59.8, PX - 0.45, PY - 0.15, 0)
    peb_at(F(60.0), PX, PY, 180, 0.0, pitch=0)
    peb_idle(F(60.0))
    X(pf, 60.2, 'excited', look=(0.0, 0.3))
    pr.rot('legR', F(61.0), fwd=0.0)
    pr.rot('legR', F(61.6), fwd=0.9)
    peb_at(F(61.6), PX, PY + 0.05, 180, 0.0, pitch=0, roll=0.15)
    puff(62.0, PX, PY + 0.35, 0.0, FXM['mist'], 0.6, n=10, seed=30, up=0.9, spread=0.3, dur=1.2)
    X(pf, 62.0, 'ouch')
    for k, t in enumerate((62.2, 62.5, 62.8, 63.1, 63.4, 63.7)):             # hop on one foot
        peb_at(F(t), PX - 0.15 * k, PY - 0.2 - 0.1 * k, 180 + 30 * k, 0.22 if k % 2 == 0 else 0.0, pitch=0)
        pr.rot('legR', F(t), fwd=1.1)
    pr.rot('legR', F(64.2), fwd=0.0)
    peb_flips(F(62.2), 1.5, 0.0, 0.6)
    peb_flips(F(63.7), 0.3, 0.0, 0.0)
    dune_walk(F(58.0), F(60.5), (3.2, -0.3), (1.9, 0.6), 30, speed=1.1)
    dune_stand(F(60.7))
    X(df, 62.4, 'laugh')
    for fr in range(F(62.4), F(65.0), 3):
        df.mouth(fr, 0.45 + 0.35 * ((fr // 3) % 2))
        dr.rot('neck0', fr, fwd=-0.1 * ((fr // 3) % 2))
    X(df, 65.2, 'happy')
    X(pf, 64.6, 'angry')
    pr.rot('head', F(65.0), side=-0.4)
    heat_all(66.0, 0.55)
    X(pf, 67.0, 'sad')
    peb_at(F(67.0), PX - 0.8, PY - 0.8, 300, 0.0, pitch=0)
    pr.rot('head', F(67.0), fwd=0.3)
    sweat(pr, 68.0, seed=31)
    X(df, 69.0, 'worried')
    dune_walk(F(69.5), F(72.5), (1.9, 0.6), (4.2, 0.0), 100, speed=1.0)
    dune_stand(F(72.7))
    X(df, 73.0, 'determined')
    df.look(F(73.0), 0.5, 0.2)
    # ================= 75-95: fanning with a dry frond -> sand blasts Pebble
    FR_X, FR_Y = 5.0, 0.2
    obj_key(C['frond'], 1, loc=(FR_X, FR_Y, ground_h(FR_X, FR_Y) + 0.04), rot=(0, 0, 0.4))
    dune_head(F(74.5), neck0=0.0)
    dune_head(F(75.5), neck0=0.7, neck1=0.35, neck2=0.2, head=0.3)
    df.mouth(F(75.4), 0.4)
    df.mouth(F(75.8), 0.05)
    key_vis(C['frond'], F(75.8), False)
    key_vis(C['frond_mouth'], F(75.8), True)
    dune_head(F(76.6), neck0=-0.1, neck1=0.0, head=0.0)
    X(df, 76.8, 'proud')
    peb_at(F(76.0), 5.4, -1.3, 340, 0.0, pitch=0)
    hold_cooler(76.0)
    peb_hold(F(76.0))
    X(pf, 76.4, 'hot')
    drop_cooler(77.0, 5.2, -1.6, 0)
    peb_idle(F(77.0))
    X(pf, 78.0, 'happy')
    for k in range(6):                       # FWOOSH x6: head swings with the frond, overlapping neck
        t = 78.5 + 0.55 * k
        dune_head(F(t), neck0=0.05, neck1=0.0, side=0.9)
        dune_head(F(t + 0.27), neck0=0.05, neck1=0.0, side=-0.9)
        if k >= 2:
            puff(t + 0.2, 5.0, -0.8, 0.1, FXM['sandp'], 0.9 + 0.15 * k, n=10, seed=40 + k, up=0.7, spread=0.9, dur=0.8)
    X(pf, 79.6, 'shock')
    X(pf, 80.8, 'ouch')
    # sand-covered Pebble: a sand mound grows over him, he shakes it off
    m0 = C['sand_mounds'][0]
    key_vis(m0, F(81.0), True)
    obj_key(m0, F(81.0), loc=(5.4, -1.3, ground_h(5.4, -1.3)), scale=(0.05, 0.05, 0.05))
    obj_key(m0, F(82.0), scale=(0.3, 0.28, 0.5))
    obj_key(m0, F(85.5), scale=(0.3, 0.28, 0.5))
    obj_key(m0, F(85.8), scale=(0.42, 0.4, 0.2))
    key_vis(m0, F(86.0), False)
    puff(85.7, 5.4, -1.3, 0.4, FXM['sandp'], 1.0, n=14, seed=50, up=0.6, spread=0.9, dur=0.9)
    X(df, 82.0, 'shock')
    dune_head(F(82.0), neck0=0.0, side=0.0)
    X(df, 84.0, 'worried')
    for k in range(6):
        pr.rot('root', F(85.8 + 0.1 * k), side=0.35 * (1 if k % 2 else -1))
    pr.rot('root', F(86.5))
    X(pf, 86.6, 'angry')
    pr.rot('head', F(87.0), side=0.3)
    X(df, 87.5, 'sad')
    df.look(F(87.5), 0.0, -0.4)
    X(pf, 89.5, 'neutral')
    heat_all(90.0, 0.6)
    X(pf, 91.0, 'hot')
    sweat(pr, 91.5, seed=51)
    X(df, 92.0, 'worried')
    # ================= 95-112: mirage iceberg -> sprint -> DIVE into hot sand -> Dune pulls him out
    key_vis(C['iceberg'], F(95.0), True)
    for fr in range(F(95.0), F(104.0), 4):
        obj_key(C['iceberg'], fr, scale=(1.0 + 0.04 * math.sin(fr * 0.5), 1.0, 1.0 + 0.06 * math.sin(fr * 0.7)))
    X(pf, 95.5, 'excited', look=(0.6, 0.1))
    pf.look(F(96.0), 0.6, 0.2)
    hold_cooler(96.8)
    peb_hold(F(96.8))
    peb_at(F(96.8), 5.4, -1.3, 70, 0.0, pitch=0)
    # fast waddle-sprint with hot-feet hops
    peb_waddle(F(97.0), F(101.5), (5.4, -1.3), (16.5, -1.6), 92)
    for fr in range(F(97.0), F(101.5), 2):
        peb_hold(fr)
    X(df, 97.5, 'shock')
    dune_trot(98.0, 102.5, (4.2, 0.0), (14.0, 0.8), 95, speed=2.0)
    # DIVE
    drop_cooler(101.6, 16.2, -1.9, 0)
    peb_at(F(101.6), 16.5, -1.6, 92, 0.15, pitch=0)
    peb_at(F(102.0), 17.3, -1.65, 92, 0.6, pitch=math.radians(70))
    peb_at(F(102.4), 17.9, -1.65, 92, 0.24, pitch=math.radians(175))   # upside down: head in the sand, feet + belly OUT
    peb_flips(F(101.8), 0.2, -1.5, 0.0)
    puff(102.4, 17.9, -1.65, 0.05, FXM['sandp'], 1.1, n=14, seed=60, up=0.6, spread=0.8, dur=0.9)
    key_vis(C['iceberg'], F(102.3), False)
    X(pf, 102.4, 'dizzy')
    for fr in range(F(102.6), F(106.5), 3):                                  # little feet kick in the air
        pr.rot('legL', fr, fwd=0.6 * math.sin(fr * 1.2))
        pr.rot('legR', fr, fwd=-0.6 * math.sin(fr * 1.2))
    dune_stand(F(102.7))
    dune_walk(F(102.8), F(104.5), (14.0, 0.8), (17.6, -0.5), 110, speed=1.4)
    X(df, 103.0, 'worried')
    dune_head(F(105.0), neck0=0.75, neck1=0.4, neck2=0.25, head=0.35)
    df.mouth(F(105.2), 0.3)
    df.mouth(F(105.5), 0.05)
    dune_head(F(106.4), neck0=0.0, neck1=0.0, neck2=0.0, head=0.0)
    peb_at(F(105.5), 17.9, -1.65, 92, 0.24, pitch=math.radians(175))
    peb_at(F(106.4), 17.8, -1.6, 92, 1.0, pitch=math.radians(170))           # dangling from Dune's lips
    peb_at(F(107.2), 17.5, -1.8, 250, 0.0, pitch=0, sc=(1.1, 1.1, 0.88))
    peb_at(F(107.4), 17.5, -1.8, 250, 0.0, pitch=0, sc=(1, 1, 1))
    X(pf, 107.4, 'sad')
    puff(107.5, 17.5, -1.8, 0.5, FXM['sandp'], 0.5, n=8, seed=61, up=0.4, spread=0.4, dur=0.6)
    X(df, 108.0, 'sad')
    heat_all(110.0, 0.7)
    peb_waddle_t(109.0, 110.2, (17.5, -1.8), (16.6, -2.1), 250)
    hold_cooler(110.4)
    peb_hold(F(110.4))
    X(pf, 110.8, 'sad', look=(0.0, -0.6))
    # ================= 112-125: a paper map flies on the wind - right onto Dune's face -> COOL CAVE
    mp = C['map']
    key_vis(mp, F(112.0), True)
    for k, t in enumerate((112.0, 112.8, 113.6, 114.2)):
        obj_key(mp, F(t), loc=(9.0 + 2.4 * k, 1.5 - 0.5 * k, 3.5 - 0.5 * k + 0.4 * math.sin(k * 2)), rot=(0.6 * k, 0.4 * k, 1.2 * k))
    key_vis(mp, F(114.5), False)
    key_vis(C['map_face'], F(114.5), True)
    X(df, 114.5, 'shock')
    dune_head(F(114.6), neck0=-0.3, head=-0.3)
    for k in range(5):
        dune_head(F(114.9 + 0.3 * k), neck0=-0.2, head=-0.2, side=0.6 * (1 if k % 2 else -1))
    X(pf, 115.0, 'laugh')
    for fr in range(F(115.0), F(116.5), 3):
        pf.mouth(fr, 0.4 + 0.4 * ((fr // 3) % 2))
    dune_head(F(116.6), neck0=0.65, neck1=0.3, neck2=0.2, head=0.3)
    key_vis(C['map_face'], F(117.0), False)
    key_vis(C['cool_h']['root'], F(117.0), False)
    obj_key(C['cool']['root'], F(117.0), loc=(16.9, -2.3, ground_h(16.9, -2.3)))
    key_vis(C['cool']['root'], F(117.0), True)
    C['map_h'] = make_map('map_held', None, (0, -0.3, 0.45))
    P['rig'].attach(C['map_h'], 'chest')
    key_vis(C['map_h'], 1, False)
    key_vis(C['map_h'], F(117.0), True)
    peb_flips(F(117.0), -0.2, 1.1, 0.2)
    X(pf, 117.2, 'neutral', look=(0.0, -0.5))
    X(pf, 119.0, 'excited')
    X(df, 118.0, 'neutral', look=(0.0, -0.5))
    X(df, 119.4, 'excited')
    dune_head(F(119.4), neck0=-0.1, head=-0.1)
    pr.scale('root', F(119.6), 1.0)
    pr.scale('root', F(119.8), (1.1, 1.1, 0.85))
    pr.scale('root', F(120.1), (0.9, 0.9, 1.15))
    pr.scale('root', F(120.4), 1.0)
    key_vis(C['map_h'], F(121.0), False)
    hold_cooler(121.2)
    peb_hold(F(121.2))
    heat_all(122.0, 0.75)
    X(df, 122.0, 'determined')
    X(pf, 122.5, 'determined')
    # ================= 125-152: Dune kneels, Pebble climbs on between the humps, off they go (subscribe ~146)
    KX, KY = 17.2, -0.4
    dune_walk(F(123.0), F(124.6), (17.6, -0.5), (KX, KY), 90, speed=1.2)
    dune_at(F(124.8), KX, KY, 90, 'stand')
    dune_at(F(125.6), KX, KY, 90, 'haunch')
    dune_at(F(126.4), KX, KY, 90, 'kush')
    peb_waddle_t(124.0, 126.0, (16.6, -2.1), (KX - 0.1, KY - 0.75), 0, hold=True)
    X(pf, 126.6, 'determined')
    # hop up onto the back (two hops: knee -> between the humps)
    seat = dune_world(F(127.6)) @ Vector((0, 0.04, 1.42))
    peb_hopz(126.6, 127.0, (KX - 0.1, KY - 0.75), (KX - 0.05, KY - 0.55), 0, h=0.25, z0=0.0, z1=0.35)
    peb_hopz(127.1, 127.55, (KX - 0.05, KY - 0.55), (seat.x, seat.y), 90, h=0.4, z0=0.35, z1=seat.z - ground_h(seat.x, seat.y))
    ride_on(F(127.6))
    X(pf, 127.8, 'happy')
    dune_at(F(128.4), KX, KY, 90, 'kush')
    dune_at(F(129.2), KX, KY, 90, 'haunch')
    dune_at(F(130.0), KX, KY, 90, 'stand', sc=(1.03, 1.03, 0.97))
    dune_at(F(130.3), KX, KY, 90, 'stand', sc=(1, 1, 1))
    X(df, 130.0, 'proud')
    dune_walk(F(130.5), F(151.5), (KX, KY), (31.0, 0.3), 90, speed=1.1)
    ride_bounce(130.5, 151.5)
    for fr in range(F(130.5), F(151.5), 2):
        peb_hold(fr)
    X(df, 133.0, 'happy')
    X(pf, 134.0, 'happy')
    X(pf, 140.0, 'hot')
    sweat(pr, 140.5, seed=70)
    X(df, 142.0, 'hot')
    heat_all(150.0, 0.8)
    # tumbleweed rolls across their path
    tw = W['tumbleweeds'][0]
    obj_key(tw, F(143.0), loc=(27.0, 9.0, ground_h(27, 9) + 0.3), rot=(0, 0, 0))
    obj_key(tw, F(148.0), loc=(28.0, -9.0, ground_h(28, -9) + 0.3), rot=(9.0, 0, 0))
    X(pf, 144.5, 'shock', look=(0.6, 0.0))
    X(pf, 146.0, 'happy')
    # ================= 152-176: up the big dune (slog), crest
    dune_slog(151.5, 166.0, (31.0, 0.3), (51.5, 0.5), 90)
    ride_bounce(151.5, 166.0, amp=0.02, freq=1.5)
    for fr in range(F(151.5), F(166.0), 2):
        peb_hold(fr)
    X(df, 154.0, 'hot')
    for fr in range(F(154.0), F(165.0), 12):
        df.mouth(fr, 0.45)
        df.mouth(fr + 6, 0.15)
    sweat(dr, 156.0, n=4, seed=71, side=0.16, head_z=0.15)
    X(pf, 158.0, 'worried')
    heat_all(160.0, 0.84)
    tw2 = W['tumbleweeds'][1]
    obj_key(tw2, F(159.0), loc=(45.0, -12.0, ground_h(45, -12) + 0.35))
    obj_key(tw2, F(165.0), loc=(44.0, 12.0, ground_h(44, 12) + 0.35), rot=(-11.0, 0, 0))
    dune_stand(F(166.3))
    place(D, F(166.3), 51.5, 0.5, 90, 0.0)
    X(df, 166.5, 'excited')
    X(pf, 167.0, 'excited')
    dune_head(F(167.0), neck0=0.2, head=0.2)
    dune_head(F(168.5), neck0=-0.05, head=0.0)
    # ================= 168-190: the frond sled (Dune drops the frond, sits on it, WHEEE), cooler flies, catch!
    key_vis(C['frond_mouth'], F(169.5), False)
    key_vis(C['frond'], F(169.5), True)
    obj_key(C['frond'], F(169.5), loc=(52.4, 0.5, ground_h(52.4, 0.5) + 0.05), rot=(0, 0.0, 0))
    X(df, 170.0, 'proud')
    dune_at(F(171.0), 52.4, 0.5, 90, 'haunch')
    obj_key(C['frond'], F(171.0), loc=(52.4, 0.5, ground_h(52.4, 0.5) + 0.05), rot=(0, 0, 0))
    X(df, 171.5, 'excited')
    X(pf, 171.5, 'shock')
    xs = [52.4 + (74.0 - 52.4) * (u ** 1.6) for u in [k / 40 for k in range(41)]]
    t0s, t1s = 172.0, 178.5
    for k, x in enumerate(xs):
        t = t0s + (t1s - t0s) * k / 40
        g = ground_h(x, 0.5)
        dh = ground_h(x + 0.6, 0.5) - ground_h(x - 0.6, 0.5)
        pit = -math.atan2(dh, 1.2)
        obj_key(D['rig'].arm, F(t), loc=(x, 0.5, g - 0.3), rot=(pit - 0.45, 0, math.radians(90)))
        obj_key(C['frond'], F(t), loc=(x - 0.9, 0.5, g + 0.05), rot=(0, -pit, math.radians(0)))
        if k % 6 == 3:
            puff(t, x - 0.6, 0.5, g + 0.1, FXM['sandp'], 0.9, n=8, seed=80 + k, up=0.6, spread=0.8, dur=0.7)
    dune_haunch(F(172.0))
    dune_head(F(173.0), neck0=-0.35, head=-0.3)
    X(df, 172.4, 'laugh')
    X(pf, 173.0, 'excited')
    for fr in range(F(173.0), F(178.0), 2):
        peb_flips(fr, 1.4, -0.3, 0.6)
    # bump at the bottom: airborne
    obj_key(D['rig'].arm, F(179.2), loc=(77.0, 0.5, ground_h(77, 0.5) + 0.6), rot=(-0.2, 0, math.radians(90)))
    obj_key(C['frond'], F(179.2), loc=(77.6, 0.5, ground_h(77.6, 0.5) + 0.3), rot=(0.4, 0.3, 0.5))
    obj_key(D['rig'].arm, F(179.8), loc=(79.5, 0.5, ground_h(79.5, 0.5) - 0.36), rot=(-0.45, 0, math.radians(90)), scale=(1.06, 1.06, 0.92))
    obj_key(D['rig'].arm, F(180.1), scale=(1, 1, 1))
    obj_key(C['frond'], F(180.0), loc=(81.0, 1.2, ground_h(81, 1.2) + 0.04), rot=(0, 0, 0.8))
    puff(179.8, 79.5, 0.5, 0.1, FXM['sandp'], 1.3, n=14, seed=95, up=0.8, spread=1.0, dur=1.0)
    # the cooler flies out of Pebble's flippers... and he catches it with a stretch
    key_vis(C['cool_h']['root'], F(178.6), False)
    key_vis(C['cool']['root'], F(178.6), True)
    cooler_fly(178.6, 180.6, (75.2, 0.5, ground_h(75.2, 0.5) + 1.6), (79.3, 0.5, ground_h(79.3, 0.5) + 1.25), h=1.4, spin=9.0)
    X(pf, 178.7, 'shock')
    peb_flips(F(179.0), 1.6, -1.2, 0.5)
    peb_flips(F(180.4), -0.3, 1.6, 0.2)
    hold_cooler(180.6)
    X(pf, 180.8, 'proud')
    X(df, 181.0, 'excited')
    dune_at(F(182.0), 79.5, 0.5, 90, 'haunch')
    dune_at(F(183.0), 79.5, 0.5, 90, 'stand')
    heat_all(184.0, 0.88)
    dune_walk(F(183.3), F(190.0), (79.5, 0.5), (85.0, 0.5), 90, speed=1.1)
    ride_bounce(178.5, 190.0, amp=0.03)
    for fr in range(F(181.0), F(190.0), 2):
        peb_hold(fr)
    # ================= 190-214: SANDSTORM: Dune kneels and wraps his neck around Pebble (hug/shield)
    sv = C['storm_v']
    key_vis(C['storm'], 1, False)
    key_vis(C['storm'], F(185.5), True)
    key_vis(C['storm'], F(212.5), False)
    for t, d in ((186.0, 0.0), (190.0, 0.03), (195.0, 0.12), (204.0, 0.12), (210.0, 0.02), (212.0, 0.0)):
        sv.inputs['Density'].default_value = d
        sv.inputs['Density'].keyframe_insert('default_value', frame=F(t))
    X(pf, 188.0, 'shock', look=(0.6, 0.1))
    X(df, 188.5, 'shock')
    dune_head(F(188.5), neck0=-0.2, side=0.6)
    dune_at(F(190.5), 85.0, 0.5, 90, 'haunch')
    dune_at(F(191.3), 85.0, 0.5, 90, 'kush')
    dune_head(F(192.0), neck0=-0.6, neck1=-0.4, neck2=-0.2, head=0.2, side=1.6)       # curls back over Pebble
    X(df, 192.2, 'determined')
    X(pf, 192.6, 'love')
    for k in range(10):
        t = 193.0 + 1.1 * k
        puff(t, 82.0 + 1.5 * k % 5, -2.0 + 0.5 * k, 0.6, FXM['sandp'], 1.4, n=6, seed=100 + k, up=0.4, spread=1.6, dur=1.0)
    for i, tw in enumerate(W['tumbleweeds']):
        obj_key(tw, F(194.0 + 2.5 * i), loc=(75.0, -6.0 + 6 * i, ground_h(75, -6 + 6 * i) + 0.4), rot=(0, 0, 0))
        obj_key(tw, F(197.0 + 2.5 * i), loc=(98.0, -4.0 + 6 * i, ground_h(98, -4 + 6 * i) + 0.6), rot=(0, 14.0, 0))
    X(df, 196.0, 'sleep')
    X(pf, 196.5, 'sleep')
    # covered in sand -> pop out and SHAKE
    m1 = C['sand_mounds'][1]
    key_vis(m1, F(203.0), True)
    obj_key(m1, F(203.0), loc=(85.0, 0.5, ground_h(85, 0.5)), scale=(0.1, 0.1, 0.1))
    obj_key(m1, F(205.0), scale=(1.5, 1.0, 1.25))
    obj_key(m1, F(208.0), scale=(1.5, 1.0, 1.25))
    obj_key(m1, F(208.3), scale=(1.9, 1.4, 0.3))
    key_vis(m1, F(208.4), False)
    puff(208.2, 85.0, 0.5, 0.8, FXM['sandp'], 1.8, n=18, seed=120, up=1.0, spread=1.4, dur=1.1)
    X(df, 208.3, 'dizzy')
    X(pf, 208.4, 'dizzy')
    dune_head(F(208.3), neck0=0.0, neck1=0.0, neck2=0.0, head=0.0, side=0.0)
    for k in range(8):                                 # full-body shake: fur flies
        dr.rot('chest', F(208.6 + 0.12 * k), side=0.12 * (1 if k % 2 else -1))
        dr.rot('neck0', F(208.6 + 0.12 * k), side=0.3 * (1 if k % 2 else -1))
    dr.rot('chest', F(209.7))
    X(df, 210.0, 'laugh')
    X(pf, 210.2, 'laugh')
    heat_all(211.0, 0.93)
    X(pf, 212.0, 'shock', look=(0.0, -0.6))
    dune_at(F(212.5), 85.0, 0.5, 90, 'kush')
    dune_at(F(213.2), 85.0, 0.5, 90, 'haunch')
    dune_at(F(214.0), 85.0, 0.5, 90, 'stand')
    X(df, 214.0, 'determined')
    # ================= 214-230: sunset canyon run (cut): trot to the cave door
    dune_at(F(214.5) - 1, 85.0, 0.5, 90, 'stand')
    ride_off(F(214.5) - 1)
    # teleport for the cut: both re-appear at the canyon entrance (Pebble rides again)
    dune_at(F(214.5), 160.0, 0.3, 90, 'stand')
    peb_at(F(214.5), 160.0, -1.2, 90, 0.0, pitch=0)
    ride_on(F(215.0))
    dune_trot(215.0, 226.0, (160.0, 0.3), (182.6, 0.2), 90, speed=2.0)
    ride_bounce(215.0, 226.0, amp=0.05, freq=4.0)
    for fr in range(F(215.0), F(226.0), 2):
        peb_hold(fr)
    X(df, 216.0, 'determined')
    X(pf, 217.0, 'worried')
    heat_all(222.0, 0.97)
    X(pf, 223.0, 'shock', look=(0.0, -0.6))
    dune_stand(F(226.3))
    X(df, 226.5, 'excited')
    X(pf, 227.0, 'excited')
    # ================= 230-258: CRYSTAL CAVE: cooler cools down, the cake reveal
    CX, CY = 400.0, 0.0
    dune_at(F(230.0) - 1, 182.6, 0.2, 90, 'stand')
    ride_off(F(230.0) - 1)
    dune_at(F(230.0), CX - 4.0, CY - 1.5, 60, 'stand')
    peb_at(F(230.0), CX - 3.6, CY - 2.6, 60, 0.0, pitch=0)
    ride_on(F(230.2))
    dune_walk(F(230.3), F(235.0), (CX - 4.0, CY - 1.5), (CX - 0.4, CY + 1.6), 45, speed=1.0)
    ride_bounce(230.3, 235.0)
    for fr in range(F(230.3), F(235.0), 2):
        peb_hold(fr)
    X(df, 231.0, 'love', look=(0.4, 0.4))
    X(pf, 231.5, 'excited', look=(0.4, 0.5))
    dune_stand(F(235.3))
    dune_at(F(235.6), CX - 0.4, CY + 1.6, 45, 'haunch')
    dune_at(F(236.4), CX - 0.4, CY + 1.6, 45, 'kush')
    w = ride_off(F(237.0))
    peb_hopz(237.0, 237.6, (w.x, w.y), (CX + 0.6, CY + 2.6), 60, h=0.5, z0=w.z, z1=0.0)
    drop_cooler(238.0, CX + 0.8, CY + 3.3, 20)
    X(pf, 238.2, 'happy')
    puff(238.3, CX + 0.8, CY + 3.3, 0.3, FXM['mist'], 0.45, n=9, seed=140, up=0.9, spread=0.4, dur=1.4)
    heat_all(238.0, 0.97)
    heat_all(241.0, 0.15)
    X(pf, 241.2, 'excited')
    X(df, 241.4, 'laugh')
    for fr in range(F(241.4), F(243.0), 3):
        df.mouth(fr, 0.45 + 0.3 * ((fr // 3) % 2))
    # hug: Pebble runs to Dune's neck, Dune lowers his head onto him
    peb_waddle_t(243.0, 244.2, (CX + 0.6, CY + 2.6), (CX - 0.05, CY + 1.0), 230)
    peb_flips(F(244.4), -0.5, 1.2, 0.3)
    dune_kush(F(244.4), head_down=0.8)
    X(df, 244.6, 'love')
    X(pf, 244.6, 'love')
    dune_kush(F(247.0), head_down=0.0)
    # the reveal: lid open, cake out on the stone table, HAPPY BIRTHDAY DUNE
    peb_waddle_t(247.2, 248.4, (CX - 0.05, CY + 1.0), (CX + 1.0, CY + 2.5), 20)
    obj_key(C['cool']['lid'], F(248.6), rot=(0, 0, 0))
    obj_key(C['cool']['lid'], F(249.0), rot=(-1.8, 0, 0))
    key_vis(C['cake']['root'], 1, False)
    key_vis(C['cake']['root'], F(249.6), True)
    key_vis(C['cake_in']['root'], F(249.6), False)
    obj_key(C['cake']['root'], F(249.6), loc=(401.2, 3.0, 0.42), scale=(0.9, 0.9, 0.9))
    obj_key(C['cake']['root'], F(249.9), scale=(1.05, 1.05, 1.05))
    obj_key(C['cake']['root'], F(250.1), scale=(1.0, 1.0, 1.0))
    peb_flips(F(249.7), 1.3, 0.3, 0.4)
    X(pf, 250.0, 'proud')
    dune_kush(F(250.5), head_down=0.0)
    dune_head(F(251.0), neck0=0.35, neck1=0.25, neck2=0.15, head=0.25, side=0.3)
    X(df, 251.0, 'shock')
    df.look(F(251.0), 0.3, -0.5)
    X(df, 253.0, 'sad')
    tears = []
    for i, ey in enumerate(D['face'].eyes):
        tr = ball('tear%d' % i, (0, 0, -50), (0.018, 0.016, 0.028), FXM['sweat'], seg=10, sub=0)
        tears.append(tr)
    for i, tr in enumerate(tears):
        D['rig'].attach(tr, 'head')
        hp = Vector(D['rig'].arm.data.bones['head'].tail_local)
        key_vis(tr, 1, False)
        key_vis(tr, F(253.4), True)
        s = -1 if i == 0 else 1
        for k in range(0, 31, 6):
            q = k / 30
            obj_key(tr, F(253.4) + k, loc=tuple(hp + Vector((s * 0.12, -0.16, 0.06 - 0.22 * q))))
        key_vis(tr, F(254.5), False)
    X(df, 254.8, 'love')
    dune_head(F(255.5), neck0=0.55, neck1=0.3, neck2=0.2, head=0.2, side=0.5)
    peb_flips(F(255.5), -0.4, 1.2, 0.3)
    X(pf, 255.6, 'love')
    # ================= 258-268: candles -> big breath -> BLOW -> cream splat on Pebble (biggest laugh)
    for k, fl in enumerate(C['cake']['flames']):
        obj_key(fl, 1, scale=(0.001, 0.001, 0.001))
        obj_key(fl, F(258.0 + 0.3 * k), scale=(0.001, 0.001, 0.001))
        obj_key(fl, F(258.2 + 0.3 * k), scale=(1.2, 1.2, 1.2))
        obj_key(fl, F(258.5 + 0.3 * k), scale=(1.0, 1.0, 1.0))
        for fr in range(F(258.6), F(261.6), 4):
            obj_key(fl, fr, scale=(1.0, 1.0, 0.85 + 0.25 * math.sin(fr * 1.7 + k)))
    peb_at(F(258.0), CX + 1.0, CY + 2.5, 20, 0.0, pitch=0)
    peb_flips(F(258.0), 0.4, 0.8, 0.2)
    X(pf, 259.0, 'excited')
    X(df, 259.5, 'happy')
    # anticipation: big inhale (chest swells, head back) ...
    dr.scale('chest', F(260.0), 1.0)
    dr.scale('chest', F(261.2), (1.18, 1.18, 1.12))
    dune_head(F(261.2), neck0=0.2, neck1=0.1, neck2=0.0, head=-0.35, side=0.3)
    X(df, 261.0, 'determined')
    df.mouth(F(261.2), 0.1)
    # ... BLOW!
    dr.scale('chest', F(261.6), (0.92, 0.92, 0.95))
    dune_head(F(261.6), neck0=0.45, neck1=0.25, neck2=0.15, head=0.35, side=0.3)
    df.mouth(F(261.6), 0.55)
    dr.scale('chest', F(262.4), 1.0)
    for fl in C['cake']['flames']:
        obj_key(fl, F(261.6), scale=(1.0, 1.0, 1.0))
        obj_key(fl, F(261.7), scale=(0.001, 0.001, 0.001))
    puff(261.65, CX + 1.15, CY + 2.9, 0.65, FXM['creamfx'], 0.25, n=10, seed=150, up=0.3, spread=0.6, dur=0.5)
    key_vis(C['cream'], F(261.75), True)
    obj_key(C['cream'], F(261.75), scale=(0.3, 0.3, 0.3))
    obj_key(C['cream'], F(261.85), scale=(1.15, 1.0, 1.1))
    obj_key(C['cream'], F(262.0), scale=(1.0, 1.0, 1.0))
    peb_at(F(261.7), CX + 1.0, CY + 2.5, 20, 0.0, pitch=0)
    peb_at(F(261.85), CX + 1.05, CY + 2.6, 20, 0.0, pitch=math.radians(-12), sc=(1.05, 1.05, 0.92))
    peb_at(F(262.2), CX + 1.05, CY + 2.6, 20, 0.0, pitch=0, sc=(1, 1, 1))
    peb_flips(F(261.8), 1.5, -0.3, 0.6)
    X(pf, 261.8, 'shock')
    X(df, 262.4, 'worried')
    # ... frozen ... one lick ... both laugh
    peb_flips(F(263.6), 1.5, -0.3, 0.6)
    pf.mouth(F(264.0), 0.0)
    pf.mouth(F(264.4), 0.35)
    pf.mouth(F(264.8), 0.0)
    X(pf, 265.0, 'happy')
    obj_key(C['cream'], F(265.0), scale=(1.0, 1.0, 1.0))
    obj_key(C['cream'], F(266.2), scale=(0.75, 0.9, 0.7))
    X(df, 265.2, 'laugh')
    X(pf, 265.4, 'laugh')
    for fr in range(F(265.2), F(268.0), 3):
        k = (fr // 3) % 2
        df.mouth(fr, 0.45 + 0.3 * k)
        pf.mouth(fr, 0.45 + 0.3 * k)
        pr.rot('root', fr, fwd=0.1 if k else -0.04)
        dr.rot('neck0', fr, fwd=-0.08 * k)
    # ================= 268-288: starry night outside the cave: Pebble falls asleep on Dune's hump (callback)
    key_vis(C['cream'], F(268.0), False)
    dune_at(F(268.0) - 1, CX - 0.4, CY + 1.6, 45, 'kush')
    peb_at(F(268.0) - 1, CX + 1.05, CY + 2.6, 20, 0.0, pitch=0)
    NX, NY = 178.0, -1.0
    nl = bpy.data.lights.new('night_lantern', 'POINT')
    nl.color = (1.0, 0.72, 0.42)
    nl.shadow_soft_size = 0.6
    nlo = link(bpy.data.objects.new('night_lantern', nl))
    nlo.location = (NX + 1.6, NY - 1.8, 1.3)
    for t, e in ((0, 0.0), (267.9, 0.0), (268.0, 380.0), (296.0, 380.0)):
        nl.energy = e
        nl.keyframe_insert('energy', frame=F(t))
    dune_at(F(268.0), NX, NY, 15, 'kush')
    dune_kush(F(268.0), head_down=0.0)
    peb_at(F(268.0), NX + 0.9, NY - 0.9, 330, 0.0, pitch=0)
    key_vis(C['cool']['root'], F(268.0), False)
    X(df, 268.2, 'happy')
    X(pf, 268.2, 'happy')
    X(pf, 271.0, 'sleep')
    pf.mouth(F(271.4), 0.4)
    pf.mouth(F(272.2), 0.0)
    X(pf, 272.4, 'happy')
    seat = dune_world(F(274.6)) @ Vector((0, 0.04, 1.42))
    peb_hopz(273.0, 273.6, (NX + 0.9, NY - 0.9), (NX + 0.5, NY - 0.4), 330, h=0.3, z0=0.0, z1=0.3)
    peb_hopz(273.9, 274.5, (NX + 0.5, NY - 0.4), (seat.x, seat.y), 15, h=0.35, z0=0.3, z1=seat.z - ground_h(seat.x, seat.y))
    ride_on(F(274.6))
    Mn = dune_world(F(275.6))                    # lie down on the hump: wanted WORLD tilt -> seat (Dune-local) rotation
    _seat_key(F(275.6), loc=SEAT + Vector((0, 0.1, -0.12)),
              rot=(Mn.to_3x3().normalized().inverted() @ Euler((math.radians(-70), 0, math.radians(15))).to_matrix()).to_euler())
    X(pf, 275.0, 'sleep')
    X(df, 276.0, 'love')
    dune_head(F(277.0), neck0=-0.2, neck1=-0.1, head=0.0, side=0.9)
    df.look(F(277.0), 0.5, 0.3)
    X(df, 280.0, 'sleep')
    dune_kush(F(281.0), head_down=0.7)
    breathe(D, F(268.0), F(296.0), amp=0.03, per=3.4)
    # ---- life: breathing, blinks, ears, overlap on every big move
    breathe(D, 1, F(268.0))
    breathe(P, 1, NF, 0.03, 2.0)
    auto_blinks(df, 7.5, 270, 3.4, skip=((0, 7), (95, 112), (190, 210), (230, 268)))
    auto_blinks(pf, 6.5, 270, 2.9, skip=((0, 7), (95, 108), (190, 210), (258, 268)))
    for i, ep in enumerate(D['ears']):
        for t in (6.6, 27.0, 62.5, 82.0, 114.6, 166.5, 188.5, 208.3, 226.5, 251.0, 261.8):
            obj_key(ep, F(t), rot=(0, 0, 0))
            obj_key(ep, F(t + 0.12), rot=(0.45, (-1 if i == 0 else 1) * 0.35, 0))
            obj_key(ep, F(t + 0.4), rot=(0, 0, 0))
    for (a0, a1) in ((21, 23.5), (27.3, 29.5), (36.5, 39.3), (58, 60.8), (69.5, 72.8), (98, 104.6), (130.5, 151.5), (151.5, 166),
                     (172, 181), (183.3, 190), (215, 226.3), (230.3, 235.3)):
        overlap(D, F(a0), F(a1), ['tail1', 'tail2'], amp=0.18, freq=1.6)


# ---------------------------------------------------------------- camera script
# (t, target, distance, angle from the face direction (deg), height above the head, lens)
# targets: 'dune' | 'peb' | 'both' | ('pt', x, y, z) | ('obj', name)
# intended moments the QA must not report (t0, t1, text in the QA message)
QA_ALLOW = [(0.0, 2.3, 'peb floating'),                       # the balloon hook: Pebble is up in the sky on purpose
            (102.1, 107.6, 'peb head under the sand'),        # mirage dive: head in the sand, feet kicking (the gag)
            (102.1, 107.6, 'peb head OUT OF FRAME')]

SHOTS = [
    (0.0, ('obj', 'balloon'), 7.0, -40, -2.6, 35), (1.6, ('obj', 'balloon'), 5.0, -30, -0.6, 35),
    (2.3, 'peb', 5.2, -35, -0.2, 32), (3.6, 'both', 5.0, -25, 0.2, 32), (5.0, ('pt', 0.1, 4.3, 0.2), 4.5, -20, 0.6, 35),
    (5.6, 'dune', 3.4, 10, 0.0, 40), (7.0, 'peb', 2.6, -20, 0.2, 45), (8.4, 'both', 4.6, -20, 0.3, 35),
    (10.4, 'both', 3.6, 15, 0.1, 40), (12.2, ('obj', 'cooler'), 1.3, -10, 0.45, 50), (14.3, ('obj', 'cooler'), 1.6, 15, 0.6, 45),
    (15.8, 'both', 3.2, 0, 0.1, 40), (17.0, 'peb', 1.6, -5, 0.05, 50), (18.6, 'peb', 2.4, -25, -0.2, 40),
    (19.6, 'dune', 2.6, 10, 0.0, 45), (20.8, 'peb', 1.7, 10, 0.1, 50), (22.0, 'both', 4.8, -30, 0.3, 32),
    (25.6, 'both', 4.2, 20, 0.2, 35), (26.2, ('obj', 'falling_date'), 3.0, -20, 0.2, 40), (27.4, 'dune', 3.2, -30, 0.1, 40),
    (28.5, 'peb', 1.8, 0, 0.1, 50), (29.8, 'both', 4.4, -10, 0.2, 35), (32.4, 'both', 3.0, 30, 0.0, 40),
    (34.5, 'peb', 1.9, -10, 0.05, 50), (36.0, 'both', 6.0, -40, 0.5, 30), (40.4, 'peb', 3.2, -10, 0.4, 35),
    (43.0, ('obj', 'palm3_crown'), 9.0, -30, -2.0, 28), (44.0, 'peb', 2.4, 15, 0.2, 40), (46.0, 'dune', 3.0, -15, 0.0, 40),
    (47.5, 'peb', 2.8, -30, 0.4, 40), (51.0, 'peb', 2.2, 20, 0.1, 45), (53.8, 'dune', 2.6, 0, 0.0, 45),
    (55.5, 'peb', 1.7, 0, 0.05, 50), (57.0, 'both', 6.0, -20, 0.4, 30), (60.0, 'peb', 2.4, -40, 0.3, 40),
    (61.4, 'peb', 2.4, -30, 0.2, 45), (62.1, 'peb', 3.0, -10, 0.2, 35), (63.6, 'dune', 3.0, 20, 0.0, 40),
    (65.4, 'peb', 1.8, 10, 0.05, 50), (67.0, 'both', 4.4, -20, 0.3, 35), (70.0, 'dune', 3.4, -30, 0.0, 40),
    (73.0, 'dune', 2.4, 0, 0.0, 50), (75.0, 'both', 4.6, -20, 0.2, 35), (77.0, 'peb', 1.8, 10, 0.05, 50),
    (78.4, 'both', 5.2, -10, 0.3, 32), (80.6, 'peb', 2.4, 0, 0.1, 45), (82.0, 'dune', 2.6, 15, 0.0, 45),
    (83.5, 'peb', 2.0, -15, 0.1, 50), (85.6, 'peb', 2.8, 0, 0.2, 40), (87.4, 'dune', 2.4, 0, 0.0, 50),
    (89.0, 'peb', 1.8, 10, 0.05, 50), (91.5, 'both', 4.6, -30, 0.3, 32), (95.0, ('obj', 'mirage'), 9.0, -10, -1.5, 30),
    (96.0, 'peb', 1.6, 0, 0.0, 55), (97.2, 'peb', 3.6, -60, 0.2, 32), (99.5, 'peb', 3.0, 60, 0.1, 35),
    (101.4, 'peb', 3.2, -80, 0.2, 35), (102.2, ('pt', 17.6, -1.65, 0.4), 3.6, -20, 0.6, 38), (104.0, ('pt', 17.3, -1.0, 0.6), 4.6, -25, 0.6, 35),
    (106.0, 'both', 3.4, -10, 0.1, 40), (107.6, 'peb', 1.8, 0, 0.05, 50), (109.0, 'both', 4.0, 20, 0.2, 35),
    (110.6, ('obj', 'cooler_held'), 1.2, -10, 0.25, 55), (112.0, ('obj', 'map_free'), 4.0, -20, 0.2, 35),
    (114.4, 'dune', 2.4, 0, 0.0, 45), (115.2, 'peb', 1.9, 10, 0.05, 50), (116.4, 'both', 3.6, -15, 0.2, 38),
    (117.6, ('obj', 'map_held'), 1.1, 0, 0.15, 50), (119.2, 'both', 3.4, 10, 0.1, 40), (121.2, 'dune', 2.4, -10, 0.0, 48),
    (122.4, 'peb', 1.8, 0, 0.05, 50), (123.6, 'both', 5.0, -40, 0.3, 32), (126.4, 'both', 3.6, -20, 0.2, 38),
    (128.4, 'both', 4.6, 20, 0.2, 35), (131.0, 'both', 6.5, -40, 0.4, 30), (135.0, 'both', 4.2, -70, 0.2, 35),
    (139.5, 'peb', 2.0, -30, 0.2, 45), (142.0, 'dune', 3.0, -20, 0.0, 40), (143.5, ('obj', 'tumbleweed0'), 3.5, -10, 0.4, 35),
    (146.0, 'both', 5.5, -50, 0.4, 32), (151.5, 'both', 9.0, -60, 0.5, 28), (155.0, 'dune', 3.2, -40, 0.0, 40),
    (158.0, 'peb', 2.2, -20, 0.1, 45), (160.0, 'both', 7.0, -80, -0.5, 28), (163.0, 'dune', 2.6, -10, 0.0, 45),
    (166.4, 'both', 4.0, 0, 0.2, 35), (167.5, 'both', 7.0, -60, 1.5, 30), (169.4, 'both', 3.8, -20, 0.3, 35),
    (171.4, 'dune', 2.6, 0, 0.1, 45), (172.2, 'both', 6.0, -70, 0.3, 30), (174.5, 'both', 3.6, -15, 0.2, 35),
    (176.5, 'both', 7.0, -85, 0.5, 28), (178.6, ('obj', 'cooler'), 3.4, -60, 0.3, 32), (180.4, 'peb', 2.0, -20, 0.1, 45),
    (181.6, 'both', 4.4, -30, 0.2, 35), (184.0, 'both', 6.0, -60, 0.3, 30), (188.0, 'peb', 2.0, -10, 0.1, 45),
    (189.0, 'dune', 2.6, 20, 0.0, 45), (190.6, 'both', 5.0, -30, 0.3, 32), (193.0, 'both', 3.2, -10, 0.2, 40),
    (196.0, 'both', 7.0, -60, 0.6, 28), (199.0, 'peb', 1.8, 10, 0.05, 50), (202.0, 'both', 4.6, -20, 0.3, 35),
    (206.0, ('pt', 85.0, 0.5, 1.0), 5.0, -20, 0.5, 35), (208.6, 'both', 4.6, -15, 0.3, 35), (210.2, 'peb', 2.0, 0, 0.05, 50),
    (212.0, ('obj', 'cooler_held'), 1.1, -10, 0.25, 55), (213.0, 'both', 4.4, -30, 0.2, 35), (214.5, 'both', 8.0, -60, 0.4, 28),
    (218.0, 'both', 4.0, -70, 0.2, 35), (221.5, 'peb', 2.0, -20, 0.1, 45), (223.5, 'both', 5.0, -30, 0.5, 32),
    (226.2, ('pt', 184.0, 0.0, 1.6), 7.5, -10, 0.6, 28), (229.0, 'both', 4.0, -20, 0.2, 35), (230.0, 'both', 5.6, -40, 0.5, 30),
    (233.0, 'dune', 2.6, -20, 0.0, 45), (235.4, 'both', 4.0, -10, 0.2, 35), (237.4, 'peb', 2.0, -20, 0.1, 45),
    (238.2, ('pt', 400.8, 3.2, 0.35), 2.2, -20, 0.5, 45), (240.6, 'both', 3.4, 30, 0.4, 38), (241.4, 'both', 3.6, -20, 0.2, 38),
    (243.0, 'both', 3.0, 20, 0.1, 40), (246.0, 'both', 2.4, -10, 0.1, 45), (247.4, 'peb', 2.2, -30, 0.1, 45),
    (249.4, ('obj', 'cake_cave'), 0.9, -10, 0.35, 55), (251.0, 'dune', 2.0, 0, 0.0, 50), (253.0, 'dune', 1.6, 10, 0.0, 55),
    (255.0, 'both', 3.0, -15, 0.2, 40), (257.6, ('obj', 'cake_cave'), 1.1, -20, 0.3, 50), (259.2, 'both', 3.0, 10, 0.2, 40),
    (260.6, 'dune', 2.0, -10, 0.0, 50), (261.55, 'peb', 2.6, 40, 0.25, 40), (262.3, 'peb', 1.4, 0, 0.0, 55),
    (264.0, 'peb', 1.3, 15, 0.0, 55), (265.3, 'both', 3.4, -10, 0.2, 38), (268.0, 'both', 6.0, -30, 1.2, 30),
    (271.0, 'peb', 2.0, -10, 0.1, 45), (273.0, 'both', 4.2, -20, 0.3, 35), (276.0, 'both', 2.8, 10, 0.1, 42),
    (279.0, 'both', 3.6, 55, 0.6, 40), (282.0, 'both', 4.0, -25, 0.7, 36), (285.0, 'both', 4.8, 20, 0.9, 34)]

TEXTS = [
    (0.4, 4.2, 'Why Is a Penguin Falling From the Sky?', 58, (0.5, 0.93), (1, 1, 1, 1), (0.05, 0.35, 0.6, 0.85)),
    (146.0, 152.0, 'SUBSCRIBE  +  LIKE', 46, (0.84, 0.1), (1, 1, 1, 1), (0.85, 0.08, 0.08, 0.95)),
    (277.0, 283.0, 'SUBSCRIBE for more Dune & Pebble!', 42, (0.76, 0.1), (1, 1, 1, 1), (0.85, 0.08, 0.08, 0.95)),
    (288.0, 292.2, 'The End', 120, (0.5, 0.55), (1, 0.92, 0.7, 1), None),
    (292.2, 296.0, 'SUBSCRIBE to JUNGLE ZONE', 92, (0.5, 0.56), (1, 1, 1, 1), (0.85, 0.08, 0.08, 0.95)),
    (292.6, 296.0, 'new episodes every week', 48, (0.5, 0.4), (1, 1, 1, 1), None),
]

# ============================== part: tail.py


# ============================================================== cameras (tracking), titles, join, main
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


FX_NAMES = ('storm', 'mist', 'fx', 'puff', 'splash', 'sweat', 'heat', 'spark')


def _owner(o):
    while o is not None:
        for who, rig in (('dune', D['rig']), ('peb', P['rig'])):
            if o == rig.arm:
                return who
        o = o.parent
    return None


def cameras():
    cd = bpy.data.cameras.new('cam')
    cam = link(bpy.data.objects.new('cam', cd))
    SC.camera = cam
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 5.6
    cd.clip_start = 0.05
    cd.clip_end = 900.0
    focus = empty('focus', (0, 0, 1.0))
    cd.dof.focus_object = focus

    def target(fr, tgt):
        SC.frame_set(fr)
        hd = D['rig'].head_world((0, -0.08, 0.06))
        hp = P['rig'].head_world((0, -0.04, 0.0))
        fw = Vector((0, -1, 0))
        if tgt == 'dune':
            c, base = hd, D['rig'].arm
        elif tgt == 'peb':
            c, base = hp, P['rig'].arm
        elif tgt == 'both':
            c, base = (hd * 0.45 + hp * 0.55), D['rig'].arm     # angles of 'both' shots are relative to Dune's facing
            c.z = (hd.z + hp.z) / 2
        elif tgt[0] == 'pt':
            c, base = Vector(tgt[1:4]), None
        else:
            o = bpy.data.objects[tgt[1]]
            c, base = o.matrix_world.translation.copy() + Vector((0, 0, 0.15)), o   # props face their local -Y (cards: the drawn side)
        if base is not None:
            fw = base.matrix_world.to_3x3() @ Vector((0, -1, 0))
            fw.z = 0
            fw = fw.normalized() if fw.length > 1e-4 else Vector((0, -1, 0))
        return c, fw

    from bpy_extras.object_utils import world_to_camera_view

    def heads_for(tgt):
        hs = {'dune': D['rig'].head_world(), 'peb': P['rig'].head_world()}
        if tgt == 'both':
            return hs
        if tgt in hs:
            return {tgt: hs[tgt]}
        return {}

    def blocked(dg, pos, who, h):
        d = h - pos
        if d.length < 0.4:
            return False
        hit, loc, nrm, idx, ob, mx = SC.ray_cast(dg, pos, d.normalized(), distance=d.length - 0.3)
        if not hit or ob is None or ob.hide_render or ob.name.startswith(FX_NAMES):
            return False
        # the character's own parts only count as 'free' right at the face (beak, muzzle) - its own leg, body or hump in
        # front of its face blocks the view, and a camera INSIDE its body hits the body from inside
        return not (_owner(ob) == who and (loc - h).length < 0.55)

    def in_frame(pos, c, lens, pts):
        cam.location = pos
        cam.rotation_euler = (c - pos).to_track_quat('-Z', 'Y').to_euler()
        cd.lens = lens
        bpy.context.view_layer.update()
        for h in pts:
            v = world_to_camera_view(SC, cam, h)
            if v.z <= 0 or not (0.06 < v.x < 0.94 and 0.08 < v.y < 0.9):
                return False
        return True

    def aim(fr, tgt, dist, ang, hgt, lens, prefer=None):
        """camera solver: the wanted angle first, then other angles / a bit farther / higher, until the camera is above the
        sand, inside the set, every target head is INSIDE the frame and NOT hidden behind anything (ray cast)."""
        c, fw = target(fr, tgt)
        dg = bpy.context.evaluated_depsgraph_get()
        hs = heads_for(tgt)
        cave = c.x > 300
        if tgt in ('dune', 'peb', 'both'):
            dist = max(dist, 1.6)                                # closer than this = a blurry wall of fur
        if cave:
            dist = min(dist, 5.0)

        bodies = [(D['rig'].arm.matrix_world @ Vector((0, 0, 1.1)), 1.25), (D['rig'].head_world(), 0.8),
                  (P['rig'].arm.matrix_world @ Vector((0, 0, 0.35)), 0.6), (P['rig'].head_world(), 0.6)]

        def ok_place(pos):
            if pos.x < 300 and pos.z < ground_h(pos.x, pos.y) + 0.3:
                return False
            if any((pos - b).length < r for b, r in bodies):      # never inside / glued to a character
                return False
            if pos.x < 300 and not (-68 < pos.x < 193 and -53 < pos.y < 68):
                return False
            if 140 < pos.x < 186 and abs(pos.y) > 7.5:
                return False
            if cave and ((pos.x - 400) / 8.0) ** 2 + (pos.y / 6.2) ** 2 + (pos.z / 5.0) ** 2 > 0.8:
                return False
            return True
        first = None
        facing = {}
        for w in hs:
            arm = D['rig'].arm if w == 'dune' else P['rig'].arm
            fv = arm.matrix_world.to_3x3() @ Vector((0, -1, 0))
            fv.z = 0
            facing[w] = fv.normalized() if fv.length > 1e-4 else Vector((0, -1, 0))

        def sees_faces(pos):                                     # the camera is on the FACE side of every target
            for w, h in hs.items():
                v = pos - h
                v.z = 0
                if v.length > 1e-3 and v.normalized().dot(facing[w]) < -0.15:
                    return False
            return True
        combos = [(nf, dm, hm, ex) for nf in (True, False)
                  for dm, hm in ((1.0, 0.0), (1.3, 0.0), (1.0, 0.6), (1.6, 0.4))
                  for ex in (0, 25, -25, 50, -50, 80, -80, 115, -115, 180)]
        if prefer in combos:                                     # keep the last good choice: no camera popping in a shot
            combos.remove(prefer)
            combos.insert(0, prefer)
        for need_face, dm, hm, extra in combos:
            if True:
                a = math.radians(ang + extra)
                d = Vector((fw.x * math.cos(a) - fw.y * math.sin(a), fw.x * math.sin(a) + fw.y * math.cos(a), 0))
                pos = c + d * (dist * dm) + Vector((0, 0, hgt + hm))
                if pos.x < 300:
                    pos.z = max(pos.z, ground_h(pos.x, pos.y) + 0.35)
                if not ok_place(pos):
                    continue
                first = first or pos
                if need_face and not sees_faces(pos):
                    continue
                if any(blocked(dg, pos, w, h) for w, h in hs.items()):
                    continue
                if hs and not in_frame(pos, c, lens, list(hs.values())):
                    continue
                return pos, c, (need_face, dm, hm, extra)
        return (first if first is not None else c + Vector((0, -dist, hgt + 0.5))), c, None

    bad = []
    for i, (t, tgt, dist, ang, hgt, lens) in enumerate(SHOTS):
        t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else DUR
        f0, f1 = F(t), F(t1) - 1
        frs = list(range(f0, f1, 5)) + [f1]
        good = None
        for fr in frs:
            SC.frame_set(fr)
            pos, c, good = aim(fr, tgt, dist, ang, hgt, lens, prefer=good)
            if not good:
                bad.append(fr)
            if pos.x < 300:
                pos.z = max(pos.z, ground_h(pos.x, pos.y) + 0.35)     # never under the sand
            cam.location = pos
            cam.rotation_euler = (c - pos).to_track_quat('-Z', 'Y').to_euler()
            cd.lens = lens
            cam.keyframe_insert('location', frame=fr)
            cam.keyframe_insert('rotation_euler', frame=fr)
            cd.keyframe_insert('lens', frame=fr)
            focus.location = c
            focus.keyframe_insert('location', frame=fr)
    log('camera solver: %d of the samples found no fully clear view' % len(bad))
    for fc in _fcurves(cam) + _fcurves(cd) + _fcurves(focus):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    # make every cut a hard cut (no camera slide between two shots)
    starts = set(F(t) for (t, *_r) in SHOTS)
    for fc in _fcurves(cam) + _fcurves(cd) + _fcurves(focus):
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) + 1 in starts:
                kp.interpolation = 'CONSTANT'
    SC.frame_set(1)


# ---------------------------------------------------------------- on-screen text (VSE): title, subscribe, The End
# TEXTS = [(t0, t1, text, size, (x, y), colour, box colour or None)] comes from the episode part


def vse_text(coll, name, t0, t1, text, size, xy, col, box=None, ch=3):
    f0, f1 = F(t0), F(t1)
    st = None
    for kw in (dict(length=f1 - f0), dict(frame_end=f1)):
        try:
            st = coll.new_effect(name=name, type='TEXT', channel=ch, frame_start=f0, **kw)
            break
        except Exception:
            continue
    if st is None:
        log('text strip failed', name)
        return
    for k, v in (('text', text), ('font_size', size), ('location', xy), ('color', col), ('use_bold', True),
                 ('anchor_x', 'CENTER'), ('anchor_y', 'CENTER'), ('use_shadow', True), ('shadow_color', (0, 0, 0, 0.6))):
        try:
            setattr(st, k, v)
        except Exception:
            pass
    if box is not None:
        for k, v in (('use_box', True), ('box_color', box), ('box_margin', 0.025)):
            try:
                setattr(st, k, v)
            except Exception:
                pass
    try:
        st.blend_type = 'ALPHA_OVER'
    except Exception:
        pass


def join():
    wav = os.path.join(OUT, EP_SOUND)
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
    for i, (t0, t1, text, size, xy, col, box) in enumerate(TEXTS):
        vse_text(coll, 'txt%d' % i, t0, t1, text, size, xy, col, box, ch=3 + i % 5)
    r = s2.render
    if hasattr(r.image_settings, 'media_type'):
        r.image_settings.media_type = 'VIDEO'
    r.image_settings.file_format = 'FFMPEG'
    r.ffmpeg.format = 'MPEG4'
    r.ffmpeg.codec = 'H264'
    kbps = int(min(14000, 88 * 8 * 1024 / max(1.0, NF / FPS) - 192))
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


# ---------------------------------------------------------------- QA: numbers instead of guessing (JZ_MODE=PREVIEW)
def qa_report(step=5):
    """checks EVERY 5th frame: camera above the sand + inside the world, both characters on solid ground (not lost),
    the shot's target head inside the frame and not hidden behind a prop. Writes qa_<version>.txt next to the frames."""
    from bpy_extras.object_utils import world_to_camera_view
    cam = SC.camera
    dg = bpy.context.evaluated_depsgraph_get()
    rows, si = [], 0
    for fr in range(1, NF + 1, step):
        while si + 1 < len(SHOTS) and F(SHOTS[si + 1][0]) <= fr:
            si += 1
        tgt = SHOTS[si][1]
        SC.frame_set(fr)
        dg = bpy.context.evaluated_depsgraph_get()
        cp = cam.matrix_world.translation.copy()
        pr = []
        inside = lambda v: v.x > 300 or (-70 < v.x < 195 and -55 < v.y < 70)
        if cp.x < 300 and cp.z < ground_h(cp.x, cp.y) + 0.25:
            pr.append('CAMERA UNDER SAND')
        if not inside(cp):
            pr.append('camera outside the world')
        heads = {}
        for who, rig in (('dune', D['rig']), ('peb', P['rig'])):
            hw = rig.head_world()
            heads[who] = hw
            if not inside(hw):
                pr.append(who + ' LOST outside the world (%.0f,%.0f,%.0f)' % tuple(hw))
            elif hw.x < 300 and hw.z < ground_h(hw.x, hw.y) - 0.05:
                pr.append(who + ' head under the sand')
            elif hw.z > ground_h(hw.x, hw.y) + 6.0 and who == 'peb':
                pr.append('peb floating %.1f m high' % (hw.z - ground_h(hw.x, hw.y)))
        want = ['dune', 'peb'] if tgt == 'both' else ([tgt] if tgt in ('dune', 'peb') else [])
        for who in want:
            v = world_to_camera_view(SC, cam, heads[who])
            if v.z <= 0 or not (0.02 < v.x < 0.98 and 0.04 < v.y < 0.98):
                pr.append(who + ' head OUT OF FRAME')
                continue
            arm = D['rig'].arm if who == 'dune' else P['rig'].arm
            fv = arm.matrix_world.to_3x3() @ Vector((0, -1, 0))
            vv = cp - heads[who]
            fv.z = vv.z = 0
            if fv.length > 1e-3 and vv.length > 1e-3 and vv.normalized().dot(fv.normalized()) < -0.15:
                pr.append(who + ' face turned AWAY from the camera')
            d = heads[who] - cp
            hit, loc, nrm, idx, ob, mx = SC.ray_cast(dg, cp, d.normalized(), distance=d.length - 0.35)
            if hit and ob is not None and _owner(ob) != who and not ob.hide_render and not ob.name.startswith(FX_NAMES):
                pr.append(who + ' face hidden behind ' + ob.name)
        tt = (fr - 1) / FPS
        pr = [m for m in pr if not any(a0 <= tt <= a1 and key in m for (a0, a1, key) in QA_ALLOW)]
        if pr:
            rows.append((fr, si, tgt, '; '.join(pr)))
    out, cur = [], None                      # merge equal consecutive problems into time ranges
    for fr, si, tgt, msg in rows:
        if cur and cur[3] == msg and cur[4] == si and fr - cur[1] <= step:
            cur[1] = fr
        else:
            if cur:
                out.append(cur)
            cur = [fr, fr, tgt, msg, si]
    if cur:
        out.append(cur)
    fn = os.path.join(OUT, 'qa_%s.txt' % EP_FRAMES)
    with open(fn, 'w') as f:
        f.write('QA %s: %d problem ranges (frames checked every %d)\n' % (EP_NAME, len(out), step))
        for a, b, tgt, msg, si in out:
            f.write('t %6.2f-%6.2f  f%d-%d  shot@%.2f %s : %s\n' % ((a - 1) / FPS, (b - 1) / FPS, a, b, SHOTS[si][0], tgt, msg))
    log('QA written:', fn, len(out), 'problem ranges')
    SC.frame_set(1)


def preview_animatic(step=6):
    """fast low-res EEVEE run of the WHOLE film (every 6th frame, no fur) -> preview_<version>.mp4 for Claude to check"""
    for o in bpy.data.objects:
        for md in o.modifiers:
            if md.type == 'PARTICLE_SYSTEM':
                md.show_render = False
    ee = SC.eevee
    for k, v in (('taa_render_samples', 4), ('use_raytracing', False), ('use_gtao', False), ('use_bloom', False)):
        if hasattr(ee, k):
            try:
                setattr(ee, k, v)
            except Exception:
                pass
    r = SC.render
    r.resolution_percentage = 40
    SC.frame_step = step
    SC.frame_start, SC.frame_end = 1, NF
    if hasattr(r.image_settings, 'media_type'):
        r.image_settings.media_type = 'VIDEO'
    r.image_settings.file_format = 'FFMPEG'
    r.ffmpeg.format = 'MPEG4'
    r.ffmpeg.codec = 'H264'
    r.ffmpeg.constant_rate_factor = 'MEDIUM'
    r.filepath = os.path.join(OUT, 'preview_%s.mp4' % EP_FRAMES)
    t1 = time.time()
    bpy.ops.render.render(animation=True)
    log('PREVIEW READY:', r.filepath, '%.0f s' % (time.time() - t1))



def bench():
    """JZ_MODE=BENCH: measure what makes frames slow (fur / samples / ray tracing / volumes) on the heavy frames.
    Writes bench_<version>/<frame>_<variant>.png + times in blender_log.txt -> Claude picks the fastest setting that
    still looks the same."""
    out = os.path.join(OUT, 'bench_' + EP_FRAMES)
    os.makedirs(out, exist_ok=True)
    ee = SC.eevee
    furs = [md for o in bpy.data.objects for md in o.modifiers if md.type == 'PARTICLE_SYSTEM']

    def get(k):
        return getattr(ee, k) if hasattr(ee, k) else None

    def setv(k, v):
        if hasattr(ee, k):
            try:
                setattr(ee, k, v)
            except Exception as e:
                log('bench set', k, e)
    base = {k: get(k) for k in ('taa_render_samples', 'use_raytracing', 'use_gtao', 'volumetric_samples', 'volumetric_tile_size',
                                 'shadow_ray_count', 'shadow_step_count')}
    log('bench base settings', base)
    variants = [('nofur', lambda: [setattr(m, 'show_render', False) for m in furs]),
                ('s16', lambda: setv('taa_render_samples', 16)),
                ('nort', lambda: (setv('use_raytracing', False), setv('use_gtao', False))),
                ('shadow1', lambda: (setv('shadow_ray_count', 1), setv('shadow_step_count', 3))),
                ('vol', lambda: (setv('volumetric_samples', 24), setv('volumetric_tile_size', '16')))]
    for fr in (5, 5940, 7050):
        SC.frame_set(fr)
        for name, fn in variants:
            if name == 'vol' and fr != 5940:
                continue
            fn()
            SC.render.filepath = os.path.join(out, 'f%04d_%s.png' % (fr, name))
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            log('BENCH frame %d %-8s %.1f s' % (fr, name, time.time() - t1))
            for m in furs:
                m.show_render = True
            for k, v in base.items():
                if v is not None:
                    setv(k, v)
    log('BENCH DONE')



def collect_frames():
    """frames that came back from a render farm (any names, sub-folders) -> FR/f0001.png ... so join() can use them"""
    import re
    import shutil
    os.makedirs(FR, exist_ok=True)
    got = 0
    for root, _d, files in os.walk(FR):
        for f in files:
            if not f.lower().endswith('.png'):
                continue
            m = re.search(r'(\d+)\.png$', f, re.I)
            if not m:
                continue
            dst = os.path.join(FR, 'f%04d.png' % int(m.group(1)))
            src = os.path.join(root, f)
            if os.path.abspath(src) != os.path.abspath(dst) and not os.path.exists(dst):
                shutil.move(src, dst)
            got += 1
    have = [n for n in range(1, NF + 1) if os.path.exists(os.path.join(FR, 'f%04d.png' % n))]
    missing = NF - len(have)
    log('frames collected: %d of %d, missing %d' % (len(have), NF, missing))
    if missing:
        miss = [n for n in range(1, NF + 1) if n not in set(have)]
        log('MISSING FRAMES (first 40):', miss[:40])
    return missing


def save_farm_blend():
    """JZ_MODE=FARM: render 3 check frames, then save ONE self-contained .blend for a render farm (SheepIt):
    whole film, PNG output, everything packed. Nothing on the farm needs our scripts."""
    for fr in (2, 1501, 3001):
        fn = os.path.join(FR, 'check_f%04d.png' % fr)
        if not os.path.exists(fn):
            SC.frame_set(fr)
            SC.render.filepath = fn
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            log('check frame %d  %.1f s' % (fr, time.time() - t1))
    SC.frame_start, SC.frame_end = 1, NF
    ims = SC.render.image_settings
    ims.file_format = 'PNG'
    ims.color_mode = 'RGB'
    SC.render.filepath = '//f'
    for sc in list(bpy.data.scenes):
        if sc != SC:
            bpy.data.scenes.remove(sc)
    try:
        bpy.ops.file.pack_all()
    except Exception as e:
        log('pack_all', e)
    out = os.path.join(OUT, NAME + '_farm.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy=True)
    log('FARM FILE READY:', out, '%.0f MB' % (os.path.getsize(out) / 1e6), 'frames 1-%d at %d fps' % (NF, FPS))


def main():
    t0 = time.time()
    if os.environ.get('JZ_MODE', '').upper() == 'JOIN':        # frames came back from the farm: just make the video
        if collect_frames() == 0:
            join()
        else:
            log('JOIN STOPPED: frames are missing (see the list above)')
        return
    build_world()
    animate()
    cameras()
    animate_wind(1, NF)
    setup_render()
    SC.view_settings.exposure = EP_EXPOSURE
    try:
        import gpu
        log('GPU:', gpu.platform.renderer_get(), '| HQ' if HQ else '', RES)
    except Exception as e:
        log('GPU: ?', e)
    log('scene built in %.1f s' % (time.time() - t0))
    if os.environ.get('JZ_MODE', '').upper() == 'FARM':
        save_farm_blend()
        return
    if os.environ.get('JZ_MODE', '').upper() == 'BENCH':
        bench()
        return
    if os.environ.get('JZ_MODE', '').upper() == 'PREVIEW':
        qa_report()
        preview_animatic()
        return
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
        if only or fr % 150 == 1:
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
    log('=== %s start' % EP_NAME, time.ctime())
    main()
    log('DONE')
except Exception:
    log('ERROR:\n' + traceback.format_exc())
finally:
    LOG.close()
