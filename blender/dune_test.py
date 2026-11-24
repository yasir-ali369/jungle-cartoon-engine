"""Jungle Zone - Blender test v5 (30 s): Dune the camel + Pebble the penguin in a snowy pine forest.

v5 = characters with a ONE-PIECE body: a joint skeleton is turned into a smooth sculpt-like mesh (Skin + Subdivision
modifiers, applied), driven by a real armature (bones) with smooth distance-based skin weights. Face parts (eyes with iris,
pupil, highlight, eyelids, brows, muzzle, lips, jaw, teeth, tongue, beak, hat, scarf, fingers) ride on the bones.
Animation principles for "life": breathing, automatic blinks, eye darts, overlap (hump, tail, ears keep swinging),
anticipation before actions, squash & stretch on impacts, arcs.

Run: blender -b -P dune_test.py -- <output folder>      (JZ_FRAMES=1,200,560 -> only these frames, for a quick test)
"""
import bpy
import math
import os
import sys
import time
import traceback
from mathutils import Vector, Matrix

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(OUT)
FR = os.path.join(OUT, 'frames_v8')
os.makedirs(FR, exist_ok=True)
FPS = 30
DUR = 30.0
NF = int(DUR * FPS)
RES = (1280, 720)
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
    mouth=mat('mouth_in', (84, 20, 32), 0.6),
    tongue=mat('tongue', (236, 104, 124), 0.32, sss=0.3),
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


def add_fur(obj, m, length=0.02, count=4000, child=10, clump=0.15, rough=0.01, seed=1, lie=0.6):
    """real strand fur (particle hair, follows the rig) - the thing that takes the 'clay' look away"""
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
        st.hair_length = length
        st.emit_from = 'FACE'
        st.use_advanced_hair = True
        st.child_type = 'INTERPOLATED'
        # soft fur that LIES on the body (not spiky): less normal, a downward comb, bendy strands, clumped tufts
        for k, v in (('child_nbr', 3), ('child_percent', 3), ('rendered_child_count', child), ('clump_factor', clump),
                     ('clump_shape', -0.3), ('roughness_1', rough), ('roughness_1_size', 0.5), ('roughness_endpoint', rough * 0.4),
                     ('root_radius', 0.5), ('tip_radius', 0.0), ('radius_scale', 0.0025), ('child_length', 1.0),
                     ('normal_factor', 1.0), ('object_align_factor', (0.0, lie * 0.3, -lie * 1.1)),
                     ('kink', 'WAVE'), ('kink_amplitude', 0.002), ('kink_frequency', 2.0), ('kink_shape', 0.3),
                     ('use_hair_bspline', True), ('material', mi), ('display_step', 3), ('render_step', 4)):
            if hasattr(st, k):
                try:
                    setattr(st, k, v)
                except Exception:
                    pass
        st.hair_length = length              # LAST: rescales the strand (normal + comb direction) to the real length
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
        names = list(joints.keys())
        idx = {k: i for i, k in enumerate(names)}
        edges = [(idx[h], idx[t]) for (b, p, h, t, *opt) in bones if not (opt and opt[0] is False)]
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
    tube(name + '_m', (-length / 2, 0, -0.004 * side), (length / 2, 0, 0.004 * side), r * 0.8, r, m, pv, sub=1, verts=10)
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


# ============================================================== DUNE the camel (rig + face)
def build_dune():
    J = {
        'pelvis': ((0, 0.06, 0.74), (0.22, 0.24)), 'spine': ((0, -0.01, 0.88), (0.25, 0.25)),
        'chest': ((0, -0.07, 1.0), (0.22, 0.22)), 'hump': ((0, 0.0, 1.21), (0.14, 0.13)),
        'humptop': ((0, 0.01, 1.32), (0.08, 0.075)), 'hump2': ((0, 0.19, 1.13), (0.14, 0.13)),
        'hump2top': ((0, 0.21, 1.25), (0.08, 0.075)),
        'neck1': ((0, -0.15, 1.2), (0.105, 0.1)), 'neck2': ((0, -0.2, 1.38), (0.09, 0.09)), 'headb': ((0, -0.22, 1.5), (0.085, 0.085)),
        'tail1': ((0, 0.27, 0.78), (0.028, 0.028)), 'tail2': ((0, 0.34, 0.56), (0.022, 0.022)),
    }
    for s, x in (('L', 1), ('R', -1)):
        J.update({
            'hip' + s: ((x * 0.13, 0.05, 0.66), (0.1, 0.1)), 'knee' + s: ((x * 0.14, 0.0, 0.36), (0.07, 0.07)),
            'ankle' + s: ((x * 0.14, 0.03, 0.08), (0.055, 0.055)), 'toe' + s: ((x * 0.14, -0.08, 0.05), (0.065, 0.05)),
            'sh' + s: ((x * 0.21, -0.07, 1.02), (0.065, 0.065)), 'el' + s: ((x * 0.3, -0.07, 0.8), (0.055, 0.055)),
            'wr' + s: ((x * 0.33, -0.1, 0.6), (0.048, 0.048)),
        })
    B = [('root', None, 'pelvis', 'spine'), ('chest', 'root', 'spine', 'chest'), ('hump', 'chest', 'chest', 'hump'),
         ('humptop', 'hump', 'hump', 'humptop'), ('hump2', 'root', 'spine', 'hump2'), ('hump2top', 'hump2', 'hump2', 'hump2top'), ('neck1', 'chest', 'chest', 'neck1'), ('neck2', 'neck1', 'neck1', 'neck2'),
         ('head', 'neck2', 'neck2', 'headb'), ('tail1', 'root', 'pelvis', 'tail1'), ('tail2', 'tail1', 'tail1', 'tail2')]
    for s in 'LR':
        B += [('thigh' + s, 'root', 'pelvis', 'hip' + s, True, 'noweight'), ('upleg' + s, 'thigh' + s, 'hip' + s, 'knee' + s),
              ('shin' + s, 'upleg' + s, 'knee' + s, 'ankle' + s), ('foot' + s, 'shin' + s, 'ankle' + s, 'toe' + s),
              ('clav' + s, 'chest', 'chest', 'sh' + s, True, 'noweight'), ('uarm' + s, 'clav' + s, 'sh' + s, 'el' + s),
              ('farm' + s, 'uarm' + s, 'el' + s, 'wr' + s)]
    r = Rig('dune', J, B, M['camel'], 'pelvis')
    a = r.arm
    hb = Vector(J['headb'][0])           # the head is sculpted from parts that ride on the 'head' bone
    H = lambda dx, dy, dz: (hb.x + dx, hb.y + dy, hb.z + dz)
    parts = []
    parts.append(ball('dune_skull', H(0, 0.02, 0.08), (0.17, 0.18, 0.16), M['camel']))
    parts.append(ball('dune_brow_ridge', H(0, -0.09, 0.15), (0.15, 0.08, 0.06), M['camel']))
    parts.append(ball('dune_muzzle', H(0, -0.16, 0.0), (0.13, 0.17, 0.115), M['camel_l']))
    for s in (-1, 1):
        parts.append(ball('dune_nostril%d' % s, H(s * 0.05, -0.322, 0.04), (0.022, 0.012, 0.014), M['nose'], seg=12, sub=0))
        parts.append(ball('dune_ulip%d' % s, H(s * 0.042, -0.29, -0.05), (0.062, 0.052, 0.038), M['lip'], seg=16))
        parts.append(ball('dune_cheek%d' % s, H(s * 0.1, -0.1, 0.02), (0.07, 0.07, 0.06), M['camel_l']))
    parts.append(ball('dune_mouth_in', H(0, -0.25, -0.085), (0.088, 0.075, 0.05), M['mouth'], seg=16))
    for k in range(4):                                   # separate upper teeth
        parts.append(ball('dune_tooth_u%d' % k, H(-0.039 + 0.026 * k, -0.302, -0.072), (0.013, 0.01, 0.019), M['teeth'], seg=12))
    for k in range(6):
        parts.append(ball('dune_tuft%d' % k, H(-0.08 + 0.032 * k, 0.03 - 0.02 * (k % 3), 0.23 + 0.025 * (k % 2)),
                          (0.04, 0.04, 0.06), M['hair'], seg=12))
    for o in parts:
        r.attach(o, 'head')
    jaw = r.pivot('dune_jaw', H(0, -0.05, -0.06), 'head')
    ball('dune_jaw_m', (0, -0.13, -0.035), (0.105, 0.14, 0.05), M['camel_l'], jaw)
    ball('dune_llip', (0, -0.245, -0.03), (0.078, 0.042, 0.035), M['lip'], jaw, seg=16)
    ball('dune_tongue', (0, -0.17, 0.004), (0.06, 0.08, 0.02), M['tongue'], jaw, seg=16)
    for k in range(3):                                   # separate lower teeth on the jaw
        ball('dune_tooth_l%d' % k, (-0.026 + 0.026 * k, -0.222, -0.002), (0.012, 0.009, 0.016), M['teeth'], jaw, seg=12)
    ears = []
    for s in (-1, 1):
        ep = r.pivot('dune_ear%d' % s, H(s * 0.15, 0.04, 0.2), 'head')
        ball('dune_ear_m%d' % s, (s * 0.02, 0, 0.055), (0.04, 0.028, 0.075), M['camel'], ep, rot=(0, s * 0.5, 0))
        ball('dune_ear_in%d' % s, (s * 0.022, -0.012, 0.055), (0.025, 0.012, 0.055), M['camel_l'], ep, rot=(0, s * 0.5, 0))
        ears.append(ep)
    eyes = [make_eye(r, 'dune_eye%d' % i, H(s * 0.088, -0.1, 0.15), 0.078, M['iris_c'], M['camel']) for i, s in enumerate((-1, 1))]
    for i, ey in enumerate(eyes):
        for k in (-1, 0, 1):
            tube('dune_lash%d%d' % (i, k), (k * 0.028, -0.06, 0.05), (k * 0.04 + (-1 if i == 0 else 1) * 0.012, -0.075, 0.095),
                 0.005, 0.0025, M['dark'], ey['lid'], sub=0, verts=6)
    brows = [make_brow(r, 'dune_brow%d' % i, H(s * 0.085, -0.13, 0.225), 0.095, 0.015, M['hair'], s) for i, s in enumerate((-1, 1))]
    icicle = r.pivot('dune_icicle', H(0.035, -0.325, 0.0), 'head')
    cone('dune_icicle_m', (0, 0, -0.07), 0.024, 0.15, M['ice'], icicle, rot=(math.pi, 0, 0))
    icicle.scale = (0.001, 0.001, 0.001)
    # three fingers + thumb on each hand
    for s, side in (('L', 1), ('R', -1)):
        w = Vector(J['wr' + s][0])
        hand = []
        hand.append(ball('dune_palm' + s, tuple(w + Vector((0, -0.01, -0.04))), (0.055, 0.04, 0.055), M['camel_d']))
        for k in (-1, 0, 1):
            p0 = w + Vector((k * 0.026, -0.015, -0.075))
            hand.append(tube('dune_fing%s%d' % (s, k), tuple(p0), tuple(p0 + Vector((k * 0.008, -0.01, -0.06))), 0.018, 0.015,
                             M['camel_d'], sub=0, verts=10))
        p0 = w + Vector((-side * 0.045, -0.03, -0.035))
        hand.append(tube('dune_thumb' + s, tuple(p0), tuple(p0 + Vector((-side * 0.02, -0.03, -0.035))), 0.017, 0.014, M['camel_d'], sub=0, verts=10))
        bpy.context.view_layer.update()
        for o in hand:
            r.attach(o, 'farm' + s)
        for o in list(bpy.data.objects):
            if o.name.startswith('dune_fing' + s) or o.name.startswith('dune_thumb' + s):
                if o.parent is None:
                    r.attach(o, 'farm' + s)
        hoof = []
        a2 = Vector(J['toe' + s][0])
        for k in (-1, 1):
            hoof.append(ball('dune_toe%s%d' % (s, k), tuple(a2 + Vector((k * 0.04, -0.02, -0.015))), (0.05, 0.08, 0.035), M['camel_d'], seg=16))
        for o in hoof:
            r.attach(o, 'foot' + s)
    ball('dune_belly', (0, -0.2, 0.84), (0.17, 0.08, 0.2), M['camel_l'])
    r.attach(bpy.data.objects['dune_belly'], 'chest')
    ball('dune_hump_hair', (0, 0.01, 1.35), (0.09, 0.08, 0.05), M['hair'])
    r.attach(bpy.data.objects['dune_hump_hair'], 'humptop')
    ball('dune_hump2_hair', (0, 0.21, 1.28), (0.09, 0.08, 0.05), M['hair'])
    r.attach(bpy.data.objects['dune_hump2_hair'], 'hump2top')
    ball('dune_tailtuft', (0, 0.36, 0.5), (0.04, 0.04, 0.075), M['hair'])
    r.attach(bpy.data.objects['dune_tailtuft'], 'tail2')
    # Pebble's red scarf (appears later)
    scarf = r.pivot('dune_scarf', (0, -0.17, 1.24), 'neck1')
    ring('dune_scarf_a', (0, 0, 0), 0.1, 0.042, M['scarf'], scarf, 1.3, rot=(0.35, 0, 0))
    ring('dune_scarf_b', (0, -0.02, 0.07), 0.09, 0.038, M['scarf'], scarf, 1.2, rot=(0.35, 0, 0))
    tube('dune_scarf_end', (0.06, -0.1, -0.02), (0.1, -0.15, -0.2), 0.035, 0.03, M['scarf'], scarf)
    scarf.scale = (0.001, 0.001, 0.001)
    fur_c = mat('fur_camel', (204, 146, 84), 0.7, sheen=0.4)
    fur_l = mat('fur_camel_l', (238, 206, 156), 0.7, sheen=0.3)
    add_fur(r.body, fur_c, 0.045, 14000, 14, 0.45, 0.012, 3, lie=0.65)
    add_fur(bpy.data.objects['dune_hump_hair'], mat('fur_hump', (140, 92, 52), 0.75, sheen=0.4), 0.05, 600, 10, 0.5, 0.015, 4, lie=0.3)
    add_fur(bpy.data.objects['dune_hump2_hair'], mat('fur_hump', (140, 92, 52), 0.75, sheen=0.4), 0.05, 600, 10, 0.5, 0.015, 6, lie=0.3)
    for nm, fm, ln, n in (('dune_skull', fur_c, 0.016, 1500), ('dune_brow_ridge', fur_c, 0.014, 500), ('dune_muzzle', fur_l, 0.008, 900),
                          ('dune_cheek-1', fur_l, 0.012, 300), ('dune_cheek1', fur_l, 0.012, 300)):
        if nm in bpy.data.objects:
            add_fur(bpy.data.objects[nm], fm, ln * 1.3, n, 10, 0.3, 0.008, 5, lie=0.75)
    bpy.context.view_layer.update()
    r.calibrate()
    face = Face(r, eyes, brows, jaw, 0.5)
    return dict(rig=r, face=face, ears=ears, icicle=icicle, scarf=scarf)


# ============================================================== PEBBLE the penguin
def build_pebble():
    J = {'pelvis': ((0, 0, 0.17), (0.17, 0.16)), 'belly': ((0, 0, 0.3), (0.2, 0.19)), 'chest': ((0, 0, 0.44), (0.17, 0.165)),
         'neck': ((0, 0, 0.53), (0.14, 0.14)), 'headc': ((0, 0, 0.66), (0.155, 0.15)), 'tail': ((0, 0.2, 0.08), (0.04, 0.02))}
    for s, x in (('L', 1), ('R', -1)):
        J.update({'sh' + s: ((x * 0.16, 0, 0.44), (0.05, 0.03)), 'fl' + s: ((x * 0.24, 0.0, 0.3), (0.055, 0.022)),
                  'fl2' + s: ((x * 0.27, 0.01, 0.17), (0.03, 0.014)),
                  'leg' + s: ((x * 0.08, -0.02, 0.06), (0.045, 0.045))})
    B = [('root', None, 'pelvis', 'belly'), ('chest', 'root', 'belly', 'chest'), ('neck', 'chest', 'chest', 'neck'),
         ('head', 'neck', 'neck', 'headc'), ('tail', 'root', 'pelvis', 'tail')]
    for s in 'LR':
        B += [('flip' + s, 'chest', 'sh' + s, 'fl' + s), ('flip2' + s, 'flip' + s, 'fl' + s, 'fl2' + s),
              ('sh_c' + s, 'chest', 'chest', 'sh' + s, True, 'noweight'), ('leg' + s, 'root', 'pelvis', 'leg' + s)]
    r = Rig('peb', J, B, M['peng'], 'pelvis')
    hc = Vector(J['headc'][0])
    H = lambda dx, dy, dz: (hc.x + dx, hc.y + dy, hc.z + dz)
    parts = [ball('peb_belly', (0, -0.075, 0.3), (0.16, 0.13, 0.22), M['peng_w'])]
    for o in parts:
        r.attach(o, 'chest')
    hp = []
    for s in (-1, 1):
        hp.append(ball('peb_cheek%d' % s, H(s * 0.1, -0.11, -0.05), (0.04, 0.02, 0.026), M['cheek'], seg=12))
    hp.append(ball('peb_chin', H(0, -0.1, -0.07), (0.09, 0.07, 0.06), M['peng_w']))
    hp.append(cone('peb_beakU', H(0, -0.2, -0.04), 0.042, 0.17, M['beak'], rot=(math.pi / 2 + 0.15, 0, 0)))
    hp.append(ball('peb_mouth_in', H(0, -0.15, -0.075), (0.035, 0.03, 0.02), M['mouth'], seg=12))
    for o in hp:
        r.attach(o, 'head')
    jaw = r.pivot('peb_jaw', H(0, -0.13, -0.065), 'head')
    cone('peb_beakL', (0, -0.06, -0.008), 0.032, 0.13, M['beak'], jaw, rot=(math.pi / 2 - 0.12, 0, 0))
    ball('peb_tongue', (0, -0.04, 0.01), (0.02, 0.032, 0.009), M['tongue'], jaw, seg=12)
    for i, s in enumerate((-1, 1)):                     # light rings around the big eyes (reference look)
        rr = ball('peb_ring%d' % i, H(s * 0.064, -0.105, 0.035), (0.088, 0.06, 0.092), mat('peng_ring', (226, 228, 232), 0.45), seg=24)
        r.attach(rr, 'head')
    eyes = [make_eye(r, 'peb_eye%d' % i, H(s * 0.064, -0.125, 0.035), 0.07, M['iris_p'], M['peng']) for i, s in enumerate((-1, 1))]
    brows = [make_brow(r, 'peb_brow%d' % i, H(s * 0.06, -0.15, 0.11), 0.075, 0.012, M['peng'], s) for i, s in enumerate((-1, 1))]
    hat = None
    scarf = r.pivot('peb_scarf', (0, 0, 0.5), 'chest')
    ring('peb_scarf_r', (0, 0, 0), 0.145, 0.045, M['scarf'], scarf, 1.2)
    tube('peb_scarf_end', (0.08, -0.12, 0.0), (0.11, -0.16, -0.17), 0.035, 0.03, M['scarf'], scarf)
    for s in 'LR':
        x = 1 if s == 'L' else -1
        ft = ball('peb_foot' + s, (x * 0.08, -0.07, 0.02), (0.06, 0.09, 0.025), M['beak'], seg=16)
        r.attach(ft, 'leg' + s)
    bpy.context.view_layer.update()
    r.calibrate()
    face = Face(r, eyes, brows, jaw, 0.45)
    return dict(rig=r, face=face, hat=hat, scarf=scarf)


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
                                    (-6.0, 1.0, 3.6), (8.0, 1.6, 3.8), (-1.4, 1.6, 3.2), (3.4, 9.0, 5.5), (-4.0, 10.0, 6.0))):
        pine(x, y, h, i)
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


# ============================================================== animation library ("life")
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


def dune_walk(f0, f1, p0, p1, yaw, shiver=True):
    r = D['rig']
    for fr in range(f0, f1 + 1, 2):
        u = (fr - f0) / max(1, f1 - f0)
        ph = (fr - f0) / FPS * 2 * math.pi * 1.5
        place(D, fr, p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, yaw, 0.025 * abs(math.sin(ph)))
        for s, off in (('L', 0.0), ('R', math.pi)):
            a = math.sin(ph + off)
            r.rot('upleg' + s, fr, fwd=0.45 * a)
            r.rot('shin' + s, fr, fwd=-0.7 * max(0.0, -math.cos(ph + off)))
            r.rot('foot' + s, fr, fwd=0.25 * max(0.0, math.sin(ph + off)))
            r.rot('uarm' + s, fr, fwd=-0.4 * a, side=(0.15 if s == 'L' else -0.15))
            r.rot('farm' + s, fr, fwd=0.35)
        r.rot('root', fr, fwd=0.05, twist=0.06 * math.sin(ph))
        r.rot('neck1', fr, fwd=0.1 + 0.05 * math.sin(2 * ph))
        r.rot('head', fr, fwd=-0.1 - 0.05 * math.sin(2 * ph), side=0.05 * math.sin(ph))
        r.rot('hump', fr, fwd=0.08 * math.sin(2 * ph - 0.8), side=0.06 * math.sin(ph - 0.8))
        r.rot('tail1', fr, fwd=0.25 * math.sin(2 * ph - 1.2), side=0.3 * math.sin(ph - 1.2))
        if shiver:
            r.rot('chest', fr, side=0.025 * math.sin(fr * 2.9))


def dune_stand(fr):
    r = D['rig']
    for s in 'LR':
        for b in ('upleg', 'shin', 'foot'):
            r.rot(b + s, fr)
    r.rot('root', fr)
    r.rot('chest', fr)


def dune_arms(fr, ufwd, uside, ffwd):
    r = D['rig']
    for s in 'LR':
        sg = 1 if s == 'L' else -1
        r.rot('uarm' + s, fr, fwd=ufwd, side=sg * uside)
        r.rot('farm' + s, fr, fwd=ffwd, side=0.0)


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


# ============================================================== the 30 s story
def animate():
    global D, P
    D = build_dune()
    P = build_pebble()
    df, pf = D['face'], P['face']
    dr, pr = D['rig'], P['rig']
    # Dune walks in shivering (yaw 90 = facing +x)
    df.set(1, 'cold', look=(0, 0))
    dune_walk(1, F(3.4), (-3.4, -0.2), (-0.6, -0.2), 90)
    dune_stand(F(3.7))
    dune_arms(F(3.4), 0.0, 0.15, 0.3)
    place(D, F(3.7), -0.6, -0.2, 90)
    place(D, F(4.3), -0.6, -0.2, 8)                       # turns to us
    # chattering teeth + shiver + hugs himself, the icicle grows, cross-eyed look at it
    dune_arms(F(4.5), 1.25, -0.55, 1.4)
    for fr in range(F(4.3), F(7.4), 2):
        df.mouth(fr, 0.1 + 0.12 * ((fr // 2) % 2))
        dr.rot('chest', fr, side=0.035 * math.sin(fr * 2.5))
    obj_key(D['icicle'], F(5.0), scale=(0.001, 0.001, 0.001))
    obj_key(D['icicle'], F(5.4), scale=(0.5, 0.5, 0.5))
    obj_key(D['icicle'], F(6.3), scale=(1.0, 1.0, 1.0))
    df.set(F(6.4), 'shock')
    df.look(F(6.6), 0.35, -0.4, cross=True)
    df.look(F(7.9), 0.35, -0.4, cross=True)
    dr.rot('head', F(6.3), fwd=0.0)
    dr.rot('head', F(6.6), fwd=0.25)                      # looks down at his nose
    df.look(F(8.2), 0.0, 0.0)
    dr.rot('head', F(8.2), fwd=0.0)
    df.set(F(8.2), 'worried')
    # Pebble belly-slides in over the ice (yaw -90 = facing -x)
    place(P, 1, 6.6, -0.3, -90)
    pf.set(1, 'happy', look=(0, 0))
    place(P, F(7.0), 6.6, -0.3, -90)
    obj_key(pr.arm, F(7.0), rot=(0, 0, math.radians(-90)))
    obj_key(pr.arm, F(7.35), loc=(6.4, -0.3, 0.2), rot=(math.radians(80), 0, math.radians(-90)))   # dives onto the belly
    peb_flips(F(7.35), 0.2, 1.3)
    pf.set(F(7.4), 'laugh')
    obj_key(pr.arm, F(9.9), loc=(0.2, -0.3, 0.2), rot=(math.radians(80), 0, math.radians(-90)))
    # BONK - Dune: anticipation (stiffens) -> knocked back -> sits down hard (squash)
    df.set(F(9.6), 'shock')
    place(D, F(9.9), -0.6, -0.2, 8)
    obj_key(dr.arm, F(10.15), loc=(-0.6, -0.05, 0.25), rot=(math.radians(-18), 0, math.radians(8)))
    obj_key(dr.arm, F(10.55), loc=(-0.6, 0.05, -0.5), rot=(0, 0, math.radians(8)), scale=(1.08, 1.08, 0.9))
    obj_key(dr.arm, F(10.8), scale=(1, 1, 1))
    for s in 'LR':
        dr.rot('upleg' + s, F(9.9))
        dr.rot('upleg' + s, F(10.55), fwd=1.45, side=0.15 if s == 'L' else -0.15)
        dr.rot('shin' + s, F(10.55), fwd=-0.3)
    dune_arms(F(10.2), -2.4, 0.4, 0.3)
    dune_arms(F(10.8), 0.4, 0.45, 0.4)
    overlap(D, F(10.5), F(12.6), ['hump', 'tail1', 'tail2'], amp=0.16, freq=2.2)
    # Pebble bounces back, lands on his feet
    obj_key(pr.arm, F(10.0), loc=(0.15, -0.3, 0.2), rot=(math.radians(80), 0, math.radians(-90)))
    obj_key(pr.arm, F(10.35), loc=(0.6, -0.55, 0.45), rot=(math.radians(20), 0, math.radians(-60)))
    obj_key(pr.arm, F(10.6), loc=(0.75, -0.6, 0.0), rot=(0, 0, math.radians(-50)), scale=(1.12, 1.12, 0.85))
    obj_key(pr.arm, F(10.8), scale=(1, 1, 1))
    peb_flips(F(10.35), 1.2, 0.0)
    peb_flips(F(10.8), 0.2, 0.0)
    pf.set(F(10.45), 'shock')
    df.set(F(10.6), 'shock')
    # Pebble laughs (body bounces, flippers flap), Dune grumpy then worried
    pf.set(F(11.4), 'laugh')
    for fr in range(F(11.4), F(14.6), 3):
        k = (fr // 3) % 2
        pr.rot('root', fr, fwd=0.12 if k else -0.05)
        pf.mouth(fr, 0.6 + 0.35 * k)
        peb_flips(fr, 1.0 + 0.4 * k, 0.0, 0.3)
    df.set(F(12.0), 'angry')
    dr.rot('head', F(12.0), side=-0.15)
    df.set(F(13.4), 'worried')
    dr.rot('head', F(13.4), side=0.0)
    # Pebble gives his red scarf -> warmth: icicle melts, Dune melts too
    pf.set(F(15.0), 'love')
    peb_flips(F(14.8), 0.2, 0.0)
    peb_flips(F(15.3), 0.3, -1.4)
    obj_key(P['scarf'], F(15.6), scale=(1, 1, 1))
    obj_key(P['scarf'], F(16.1), scale=(0.001, 0.001, 0.001))
    obj_key(D['scarf'], F(16.1), scale=(0.001, 0.001, 0.001))
    obj_key(D['scarf'], F(16.5), scale=(1.15, 1.15, 1.15))
    obj_key(D['scarf'], F(16.7), scale=(1, 1, 1))
    df.set(F(16.8), 'love')
    obj_key(D['icicle'], F(17.2), scale=(1, 1, 1))
    obj_key(D['icicle'], F(18.0), scale=(0.001, 0.001, 0.001))
    df.set(F(18.2), 'happy')
    dune_arms(F(17.0), 0.4, 0.45, 0.4)
    dune_arms(F(18.0), -2.7, 0.55, 0.3)                    # cheer!
    peb_flips(F(17.0), 0.3, 0.0)
    for fr in range(F(18.3), F(20.4), 4):                   # Pebble happy-flaps
        peb_flips(fr, 1.5 if (fr // 4) % 2 else 0.6, 0.0, 0.4)
    pf.set(F(18.4), 'happy')
    # both laugh
    df.set(F(20.4), 'laugh')
    pf.set(F(20.5), 'laugh')
    for fr in range(F(20.4), F(22.6), 3):
        k = (fr // 3) % 2
        df.mouth(fr, 0.6 + 0.35 * k)
        pf.mouth(fr, 0.6 + 0.35 * k)
        dr.rot('chest', fr, fwd=0.08 * k)
    dune_arms(F(20.5), 0.3, 0.5, 0.4)
    # the sneeze: anticipation (head back, eyes squeeze) -> CHOO (snap forward)
    df.set(F(22.8), 'worried')
    dr.rot('head', F(22.8), fwd=0.0)
    dr.rot('neck2', F(22.8), fwd=0.0)
    df.set(F(23.3), 'sneeze')
    dr.rot('head', F(23.4), fwd=-0.5)
    dr.rot('neck2', F(23.4), fwd=-0.3)
    dr.rot('head', F(23.65), fwd=0.45)
    dr.rot('neck2', F(23.65), fwd=0.3)
    df.mouth(F(23.65), 1.0)
    dr.rot('head', F(24.2), fwd=0.0)
    dr.rot('neck2', F(24.2), fwd=0.0)
    df.set(F(24.3), 'happy')
    overlap(D, F(23.65), F(25.0), ['hump', 'tail1'], amp=0.12, freq=2.6)
    # ... the pine drops its snow on both
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(-0.3, 0.4, 4.0))
    clump = bpy.context.active_object
    clump.name = 'clump'
    clump.data.materials.append(M['snow'])
    smooth(clump, 1)
    obj_key(clump, 1, loc=(-0.3, 0.4, 5.5), scale=(0.75, 0.6, 0.35))
    obj_key(clump, F(24.3), loc=(-0.3, 0.4, 5.5))
    obj_key(clump, F(24.95), loc=(-0.2, -0.05, 1.3))
    obj_key(clump, F(25.2), loc=(-0.2, -0.05, 1.05), scale=(0.85, 0.7, 0.28))
    df.set(F(25.0), 'shock')
    pf.set(F(25.1), 'shock')
    obj_key(dr.arm, F(24.95), scale=(1, 1, 1))
    obj_key(dr.arm, F(25.1), scale=(1.06, 1.06, 0.9))
    obj_key(dr.arm, F(25.4), scale=(1, 1, 1))
    # both laugh, camera pulls back
    df.set(F(26.2), 'laugh')
    pf.set(F(26.4), 'laugh')
    for fr in range(F(26.2), F(29.6), 3):
        k = (fr // 3) % 2
        df.mouth(fr, 0.6 + 0.35 * k)
        pf.mouth(fr, 0.6 + 0.35 * k)
        pr.rot('root', fr, fwd=0.1 if k else -0.04)
        peb_flips(fr, 1.0 + 0.4 * k, 0.0, 0.3)
    # life everywhere: breathing, blinks, ears/tail idle overlap, little head looks
    breathe(D, 1, NF)
    breathe(P, 1, NF, 0.03, 2.0)
    auto_blinks(df, 0.5, DUR, 3.2, skip=((6.3, 8.3), (10.4, 11.0), (20.3, 22.7), (23.2, 24.3), (26.1, 30)))
    auto_blinks(pf, 1.2, DUR, 2.8, skip=((7.3, 10.6), (11.3, 14.7), (20.4, 22.7), (26.3, 30)))
    for (t, lx, ly) in ((12.6, -0.3, 0.0), (13.8, 0.2, 0.1), (17.4, 0.25, 0.0), (19.2, 0.0, 0.0)):
        pf.look(F(t), lx, ly)
    for i, ep in enumerate(D['ears']):                       # ears flick now and then
        for t in (2.0, 9.7, 16.5, 25.2):
            obj_key(ep, F(t), rot=(0, 0, 0))
            obj_key(ep, F(t + 0.12), rot=(0.4, (-1 if i == 0 else 1) * 0.3, 0))
            obj_key(ep, F(t + 0.35), rot=(0, 0, 0))


# ============================================================== cameras: aim at the real head position, follow during the shot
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
        (0.0, 'dune', 5.4, -40, 0.3, 35), (2.4, 'dune', 3.5, -15, 0.1, 40), (4.3, 'dune', 2.2, 0, 0.0, 50),
        (6.2, 'dune', 1.8, 12, -0.05, 55), (7.0, 'peb', 2.9, -30, 0.25, 40), (8.6, 'peb', 3.3, -10, 0.35, 35),
        (10.0, 'both', 4.6, 0, 0.35, 35), (11.4, 'peb', 2.0, -15, 0.1, 45), (13.0, 'dune', 2.3, 10, 0.0, 45),
        (15.0, 'both', 3.8, -10, 0.25, 38), (16.8, 'dune', 2.1, -10, 0.0, 48), (18.8, 'both', 4.0, 5, 0.25, 36),
        (22.6, 'dune', 2.2, 0, 0.0, 46), (24.3, 'both', 5.4, 0, 0.6, 32), (26.0, 'both', 4.0, -5, 0.25, 36),
        (28.0, 'both', 6.4, 0, 0.8, 30)]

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
        for who, rig, rad in (('dune', D['rig'], 0.3), ('peb', P['rig'], 0.22)):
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


# ============================================================== render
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
    for k, v in (('taa_render_samples', 32), ('ray_tracing_method', 'SCREEN'), ('fast_gi_method', 'GLOBAL_ILLUMINATION'), ('use_gtao', True), ('gtao_distance', 0.6), ('use_soft_shadows', True),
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
    log('engine:', eng, '| blender', bpy.app.version_string)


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
    r.image_settings.file_format = 'FFMPEG'
    r.ffmpeg.format = 'MPEG4'
    r.ffmpeg.codec = 'H264'
    r.ffmpeg.constant_rate_factor = 'HIGH'
    r.ffmpeg.audio_codec = 'AAC'
    r.ffmpeg.audio_bitrate = 192
    r.filepath = os.path.join(OUT, 'JungleZone_Blender_Test.mp4')
    bpy.ops.render.render(animation=True, scene=s2.name)
    log('VIDEO READY:', r.filepath)


def sheet():
    """character sheet: front + side + 3/4 of both characters, standing, plain backdrop light (like a design turnaround)"""
    main_cam = SC.camera
    cd = bpy.data.cameras.new('sheet_cam')
    cam = link(bpy.data.objects.new('sheet_cam', cd))
    SC.camera = cam
    fr = F(3.7)
    SC.frame_set(fr)
    for who, c, dist, lens in (('dune', D, 4.2, 45), ('peb', P, 2.2, 45)):
        arm = c['rig'].arm
        base = arm.matrix_world.translation.copy()
        fw = arm.matrix_world.to_3x3() @ Vector((0, -1, 0))
        fw.z = 0
        fw.normalize()
        h = 0.95 if who == 'dune' else 0.4
        for nm, ang in (('front', 0), ('threeq', 40), ('side', 90)):
            a = math.radians(ang)
            d = Vector((fw.x * math.cos(a) - fw.y * math.sin(a), fw.x * math.sin(a) + fw.y * math.cos(a), 0))
            tgt = base + Vector((0, 0, h))
            cam.location = tgt + d * dist + Vector((0, 0, 0.2))
            cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
            cd.lens = lens
            SC.render.filepath = os.path.join(FR, 'sheet_%s_%s.png' % (who, nm))
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            log('sheet', who, nm, '%.1f s' % (time.time() - t1))
    SC.camera = main_cam


def main():
    t0 = time.time()
    build_world()
    animate()
    cameras()
    animate_wind(1, NF)
    setup_render()
    log('scene built in %.1f s' % (time.time() - t0))
    dg = bpy.context.evaluated_depsgraph_get()
    for o in (D['rig'].body, P['rig'].body):
        ev = o.evaluated_get(dg)
        n = sum(len(ps.particles) for ps in ev.particle_systems) if hasattr(ev, 'particle_systems') else -1
        hl = [round(ps.settings.hair_length, 3) for ps in o.particle_systems] if hasattr(o, 'particle_systems') else []
        log('body', o.name, 'verts', len(o.data.vertices), 'mods', [m.type for m in o.modifiers], 'hair', n, 'len', hl,
            'dims', tuple(round(x, 2) for x in o.dimensions))
    if os.environ.get('JZ_SHEET'):
        sheet()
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
        if fr % 10 == 1 or only:
            log('frame %d/%d  %.1f s' % (fr, NF, time.time() - t1))
    if not only:
        join()


try:
    log('=== v8 start', time.ctime())
    main()
    log('DONE')
except Exception:
    log('ERROR:\n' + traceback.format_exc())
finally:
    LOG.close()
