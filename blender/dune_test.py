"""Jungle Zone - Blender test (30 s): Dune the camel + Pebble the penguin in a snowy pine forest.

Everything is built by code (no downloaded models): smooth subdivided shapes, fur-like sheen material with a tiny noise bump,
glossy eyes with iris + pupil + highlight, eyelids, brows, LIPS + jaw, teeth, tongue, fingers; snow with subsurface sparkle,
falling snow particles, soft sun + sky light, depth of field.

Run (the .bat does this):  blender -b -P dune_test.py -- <output folder>
Frames are rendered one by one (resumable: existing frames are skipped), then joined with the soundtrack into an MP4.
"""
import bpy
import math
import os
import sys
import time
import traceback
from mathutils import Vector, Euler

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(OUT, 'frames_v4')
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
    """seconds -> frame"""
    return int(round(t * FPS)) + 1


# ============================================================== scene reset
bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
SC.render.fps = FPS
SC.frame_start = 1
SC.frame_end = NF
SC.render.resolution_x, SC.render.resolution_y = RES
SC.render.resolution_percentage = 100

# ============================================================== materials


def mat(name, col, rough=0.5, sss=0.0, sheen=0.0, coat=0.0, emit=0.0, bump=0.0, spec=0.5, metal=0.0, alpha=1.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    c = (col[0] / 255.0, col[1] / 255.0, col[2] / 255.0, 1.0)
    c = tuple((x if x < 0.04045 else ((x + 0.055) / 1.055) ** 2.4) if i < 3 else x for i, x in enumerate(c))   # sRGB -> linear

    def put(key, val):
        if key in b.inputs:
            try:
                b.inputs[key].default_value = val
            except Exception:
                pass
    put('Base Color', c)
    put('Roughness', rough)
    put('Metallic', metal)
    put('Specular IOR Level', spec)
    put('Specular', spec)
    if sss:
        put('Subsurface Weight', sss)
        put('Subsurface', sss)
        put('Subsurface Radius', (0.6, 0.35, 0.25))
        put('Subsurface Scale', 0.05)
    if sheen:
        put('Sheen Weight', sheen * 0.3)
        put('Sheen', sheen * 0.3)
        put('Sheen Roughness', 0.5)
        put('Sheen Tint', c)
    if coat:
        put('Coat Weight', coat)
        put('Clearcoat', coat)
    if emit:
        put('Emission Color', c)
        put('Emission', c)
        put('Emission Strength', emit)
    if bump:                       # tiny noise bump = soft fur / snow grain
        tex = nt.nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = 180.0
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        nt.links.new(tex.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


M = dict(
    camel=mat('camel', (192, 132, 70), 0.62, sss=0.05, sheen=0.6, bump=0.12),
    camel_l=mat('camel_light', (232, 196, 146), 0.6, sss=0.06, sheen=0.5, bump=0.1),
    camel_d=mat('camel_dark', (140, 92, 50), 0.65, sheen=0.4, bump=0.12),
    hair=mat('camel_hair', (110, 72, 42), 0.7, sheen=0.7, bump=0.25),
    lip=mat('lip', (196, 132, 104), 0.45, sss=0.2),
    mouth=mat('mouth_in', (90, 22, 34), 0.6),
    tongue=mat('tongue', (236, 108, 128), 0.35, sss=0.3),
    teeth=mat('teeth', (252, 250, 240), 0.25, coat=0.4),
    eye=mat('eye_white', (252, 252, 250), 0.15, coat=1.0, sss=0.05),
    iris_c=mat('iris_camel', (120, 74, 36), 0.3, coat=1.0),
    iris_p=mat('iris_peng', (60, 110, 210), 0.3, coat=1.0),
    pupil=mat('pupil', (10, 8, 8), 0.1, coat=1.0),
    shine=mat('shine', (255, 255, 255), 0.1, emit=4.0),
    dark=mat('dark', (40, 30, 26), 0.5),
    peng=mat('peng_black', (34, 40, 62), 0.45, sheen=0.5, bump=0.08),
    peng_w=mat('peng_white', (248, 248, 250), 0.5, sss=0.08, sheen=0.4, bump=0.06),
    beak=mat('beak', (250, 146, 36), 0.35, coat=0.5, sss=0.1),
    cheek=mat('cheek', (250, 170, 186), 0.6),
    hat=mat('hat_blue', (54, 112, 214), 0.85, sheen=0.8, bump=0.35),
    scarf=mat('scarf_red', (214, 40, 48), 0.85, sheen=0.8, bump=0.35),
    snow=mat('snow', (246, 250, 255), 0.55, sss=0.25, bump=0.25, spec=0.6),
    ice=mat('ice', (190, 228, 250), 0.05, coat=1.0, spec=0.8),
    bark=mat('bark', (100, 70, 48), 0.85, bump=0.5),
    pine1=mat('pine1', (34, 96, 70), 0.7, sheen=0.3, bump=0.3),
    pine2=mat('pine2', (44, 112, 80), 0.7, sheen=0.3, bump=0.3),
    rock=mat('rock', (120, 124, 136), 0.8, bump=0.6),
    mount=mat('mount', (150, 168, 200), 0.9),
)

# ============================================================== building helpers


def smooth(o, sub=2):
    for p in o.data.polygons:
        p.use_smooth = True
    if sub:
        md = o.modifiers.new('sub', 'SUBSURF')
        md.levels = 1
        md.render_levels = sub


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.empty_display_size = 0.1
    o.location = loc
    o.rotation_euler = rot
    if parent:
        o.parent = parent
    return o


def ball(name, loc, scale, m, parent=None, rot=(0, 0, 0), seg=24, sub=1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1.0, location=(0, 0, 0))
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


def tube(name, p0, p1, r0, r1, m, parent=None, sub=1, verts=20):
    """tapered round limb from p0 to p1 (in the parent's space), with round caps"""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r0, radius2=r1, depth=L, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(m)
    o.location = (p0 + p1) / 2
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    smooth(o, sub)
    if parent:
        o.parent = parent
    c0 = ball(name + '_c0', p0, (r0, r0, r0), m, parent, seg=16, sub=1)
    c1 = ball(name + '_c1', p1, (r1, r1, r1), m, parent, seg=16, sub=1)
    return o


def ring(name, loc, R, r, m, parent=None, sz=1.0):
    """soft torus (hat rim, scarf wrap)"""
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=40, minor_segments=14, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = name
    o.location = loc
    o.scale = (1, 1, sz)
    o.data.materials.append(m)
    smooth(o, 1)
    if parent:
        o.parent = parent
    return o


def cone(name, loc, r, h, m, parent=None, verts=28):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=0.0, depth=h, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(m)
    smooth(o, 0)
    if parent:
        o.parent = parent
    return o


def key(o, fr, loc=None, rot=None, scale=None):
    if loc is not None:
        o.location = loc
        o.keyframe_insert('location', frame=fr)
    if rot is not None:
        if o.rotation_mode != 'XYZ':
            o.rotation_mode = 'XYZ'
        o.rotation_euler = rot
        o.keyframe_insert('rotation_euler', frame=fr)
    if scale is not None:
        o.scale = scale if hasattr(scale, '__len__') else (scale, scale, scale)
        o.keyframe_insert('scale', frame=fr)


def hide_key(o, fr, hidden):
    for ob in [o] + list(o.children_recursive):
        ob.hide_render = hidden
        ob.keyframe_insert('hide_render', frame=fr)
        ob.hide_viewport = hidden


# ============================================================== EYES / FACE (shared)


def eye(name, loc, r, parent, iris_m, look=(0, 0)):
    """eye pivot: white ball + iris + pupil + highlight + upper/lower lids; returns dict of parts"""
    pv = empty(name, loc, parent)
    ball(name + '_white', (0, 0, 0), (r, r * 0.92, r), M['eye'], pv, seg=28)
    look_e = empty(name + '_look', (0, 0, 0), pv)
    ir = ball(name + '_iris', (0, -r * 0.86, 0), (r * 0.58, r * 0.16, r * 0.58), iris_m, look_e, seg=24)
    pu = empty(name + '_pupil_pv', (0, -r * 0.97, 0), look_e)          # the pupil size is animated on this pivot
    ball(name + '_pupil', (0, 0, 0), (r * 0.3, r * 0.08, r * 0.3), M['pupil'], pu, seg=20)
    sh = ball(name + '_shine', (r * 0.22, -r * 1.02, r * 0.25), (r * 0.11, r * 0.04, r * 0.11), M['shine'], look_e, seg=12, sub=0)
    up = empty(name + '_lidU', (0, 0, 0), pv)
    lidU = ball(name + '_lidU_m', (0, 0, 0), (r * 1.08, r * 1.0, r * 1.08), M['_lid'], up, seg=28)
    lidU.data = lidU.data.copy()
    _half(lidU, keep_top=True)
    return dict(pv=pv, look=look_e, pupil=pu, lidU=up)


def _half(o, keep_top=True):
    """delete the lower (or upper) half of a sphere -> a lid shell"""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    kill = [v for v in bm.verts if (v.co.z < -0.02 if keep_top else v.co.z > 0.02)]
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
    md = o.modifiers.new('solid', 'SOLIDIFY')
    md.thickness = 0.04


def brow(name, loc, length, r, m, parent, tilt=0.0):
    pv = empty(name, loc, parent, rot=(0, tilt, 0))
    tube(name + '_m', (-length / 2, 0, 0), (length / 2, 0, 0.0), r, r * 0.8, m, pv, sub=1, verts=12)
    return pv


# ============================================================== DUNE the camel
def build_dune():
    M['_lid'] = M['camel']
    root = empty('dune', (0, 0, 0))
    body = empty('dune_body', (0, 0, 0.78), root)
    ball('dune_torso', (0, 0, 0), (0.27, 0.25, 0.31), M['camel'], body)
    ball('dune_belly', (0, -0.11, -0.05), (0.19, 0.15, 0.22), M['camel_l'], body)
    hump = empty('dune_hump', (0, 0.12, 0.3), body)
    ball('dune_hump_m', (0, 0, 0), (0.23, 0.21, 0.26), M['camel'], hump)
    ball('dune_hump_top', (0, 0.0, 0.14), (0.13, 0.12, 0.11), M['hair'], hump)
    tail = empty('dune_tail', (0, 0.25, -0.05), body)
    tube('dune_tail_m', (0, 0, 0), (0, 0.08, -0.24), 0.025, 0.018, M['camel'], tail)
    ball('dune_tail_tuft', (0, 0.09, -0.3), (0.04, 0.04, 0.07), M['hair'], tail)
    # neck + head
    neck = empty('dune_neck', (0, -0.15, 0.15), body, rot=(0.25, 0, 0))
    tube('dune_neck_m', (0, 0, 0), (0, -0.06, 0.5), 0.12, 0.09, M['camel'], neck)
    ball('dune_neck_front', (0, -0.07, 0.22), (0.06, 0.05, 0.18), M['camel_l'], neck)
    head = empty('dune_head', (0, -0.06, 0.55), neck, rot=(-0.25, 0, 0))
    ball('dune_skull', (0, 0, 0.08), (0.17, 0.18, 0.16), M['camel'], head)
    ball('dune_muzzle', (0, -0.17, 0.0), (0.13, 0.17, 0.115), M['camel_l'], head)
    for s in (-1, 1):
        ball('dune_nostril%d' % s, (s * 0.045, -0.335, 0.045), (0.02, 0.012, 0.012), M['dark'], head, seg=12, sub=0)
        ear = empty('dune_ear%d' % s, (s * 0.15, 0.03, 0.2), head, rot=(0, s * 0.6, 0))
        ball('dune_ear_m%d' % s, (0, 0, 0.05), (0.035, 0.025, 0.07), M['camel'], ear)
    for k in range(5):
        ball('dune_tuft%d' % k, (-0.07 + 0.035 * k, 0.02 - 0.015 * k, 0.24 + 0.02 * (k % 2)), (0.04, 0.04, 0.055), M['hair'], head, seg=12)
    # upper lip (split) + jaw with lower lip, teeth, tongue, dark mouth inside
    for s in (-1, 1):
        ball('dune_ulip%d' % s, (s * 0.04, -0.3, -0.045), (0.06, 0.05, 0.035), M['lip'], head, seg=16)
    ball('dune_mouth_in', (0, -0.26, -0.08), (0.085, 0.07, 0.05), M['mouth'], head, seg=16)
    ball('dune_teeth', (0, -0.31, -0.065), (0.06, 0.02, 0.016), M['teeth'], head, seg=12)
    jaw = empty('dune_jaw', (0, -0.05, -0.06), head)
    ball('dune_jaw_m', (0, -0.18, -0.03), (0.105, 0.14, 0.05), M['camel_l'], jaw)
    ball('dune_llip', (0, -0.3, -0.035), (0.075, 0.04, 0.033), M['lip'], jaw, seg=16)
    ball('dune_tongue', (0, -0.22, 0.0), (0.06, 0.08, 0.02), M['tongue'], jaw, seg=16)
    eyes = [eye('dune_eye%d' % s, (s * 0.085, -0.1, 0.14), 0.06, head, M['iris_c']) for s in (-1, 1)]
    brows = [brow('dune_brow%d' % s, (s * 0.085, -0.13, 0.215), 0.09, 0.013, M['hair'], head, tilt=-s * 0.1) for s in (-1, 1)]
    for e, s in zip(eyes, (-1, 1)):                          # lashes on the lid
        for k in (-1, 0, 1):
            tube('dune_lash%d%d' % (s, k), (k * 0.025, -0.05, 0.045), (k * 0.035 + s * 0.01, -0.07, 0.085), 0.004, 0.002, M['dark'], e['lidU'], sub=0, verts=6)
    icicle = empty('dune_icicle', (0.03, -0.33, -0.02), head)
    cone('dune_icicle_m', (0, 0, -0.06), 0.022, 0.13, M['ice'], icicle).rotation_euler = (math.pi, 0, 0)
    icicle.scale = (0.001, 0.001, 0.001)
    # legs (hip -> knee -> foot), arms (shoulder -> elbow -> 3-finger hand)
    legs, arms = [], []
    for s in (-1, 1):
        hip = empty('dune_hip%d' % s, (s * 0.13, 0, -0.12), body)
        tube('dune_thigh%d' % s, (0, 0, 0), (0, 0, -0.34), 0.085, 0.06, M['camel'], hip)
        knee = empty('dune_knee%d' % s, (0, 0, -0.34), hip)
        ball('dune_kneecap%d' % s, (0, -0.02, 0), (0.075, 0.07, 0.07), M['camel'], knee)
        tube('dune_shin%d' % s, (0, 0, 0), (0, 0, -0.3), 0.055, 0.05, M['camel'], knee)
        for k in (-1, 1):
            ball('dune_toe%d%d' % (s, k), (k * 0.042, -0.06, -0.33), (0.05, 0.085, 0.035), M['camel_d'], knee, seg=16)
        legs.append((hip, knee))
        sh = empty('dune_shoulder%d' % s, (s * 0.23, -0.04, 0.2), body, rot=(0, -s * 0.15, 0))
        tube('dune_uarm%d' % s, (0, 0, 0), (0, 0, -0.22), 0.06, 0.05, M['camel'], sh)
        el = empty('dune_elbow%d' % s, (0, 0, -0.22), sh)
        tube('dune_farm%d' % s, (0, 0, 0), (0, 0, -0.2), 0.05, 0.045, M['camel'], el)
        hand = empty('dune_hand%d' % s, (0, 0, -0.22), el)
        ball('dune_palm%d' % s, (0, 0, -0.02), (0.05, 0.035, 0.05), M['camel_d'], hand)
        for k in (-1, 0, 1):
            tube('dune_finger%d%d' % (s, k), (k * 0.025, -0.01, -0.05), (k * 0.03, -0.02, -0.1), 0.016, 0.013, M['camel_d'], hand, sub=0, verts=10)
        tube('dune_thumb%d' % s, (-s * 0.04, -0.02, -0.02), (-s * 0.06, -0.05, -0.06), 0.016, 0.013, M['camel_d'], hand, sub=0, verts=10)
        arms.append((sh, el))
    scarf = empty('dune_scarf', (0, 0, 0), neck)
    ring('dune_scarf_ring', (0, -0.02, 0.08), 0.11, 0.045, M['scarf'], scarf, 1.3)
    ring('dune_scarf_ring2', (0, -0.025, 0.15), 0.1, 0.04, M['scarf'], scarf, 1.2)
    tube('dune_scarf_end', (0.06, -0.12, 0.08), (0.1, -0.16, -0.12), 0.04, 0.035, M['scarf'], scarf)
    scarf.scale = (0.001, 0.001, 0.001)
    return dict(root=root, body=body, hump=hump, tail=tail, neck=neck, head=head, jaw=jaw, eyes=eyes, brows=brows, legs=legs,
                arms=arms, icicle=icicle, scarf=scarf, ears=[o for o in head.children if o.name.startswith('dune_ear')])


# ============================================================== PEBBLE the penguin
def build_pebble():
    M['_lid'] = M['peng']
    root = empty('peb', (0, 0, 0))
    body = empty('peb_body', (0, 0, 0.32), root)
    ball('peb_torso', (0, 0, 0), (0.2, 0.19, 0.27), M['peng'], body)
    ball('peb_belly', (0, -0.075, -0.03), (0.16, 0.14, 0.22), M['peng_w'], body)
    cone('peb_tail', (0, 0.2, -0.22), 0.06, 0.12, M['peng'], body).rotation_euler = (-1.9, 0, 0)
    flips = []
    for s in (-1, 1):
        f = empty('peb_flip%d' % s, (s * 0.18, 0, 0.1), body, rot=(0, -s * 0.15, 0))
        ball('peb_flip_m%d' % s, (s * 0.02, 0, -0.13), (0.03, 0.07, 0.15), M['peng'], f)
        flips.append(f)
    feet = []
    for s in (-1, 1):
        ft = empty('peb_foot%d' % s, (s * 0.08, -0.05, -0.3), body)
        ball('peb_foot_m%d' % s, (0, -0.04, 0), (0.06, 0.09, 0.025), M['beak'], ft, seg=16)
        feet.append(ft)
    head = empty('peb_head', (0, 0, 0.2), body)
    ball('peb_skull', (0, 0, 0.12), (0.17, 0.165, 0.16), M['peng'], head)
    for s in (-1, 1):
        ball('peb_mask%d' % s, (s * 0.06, -0.1, 0.14), (0.075, 0.07, 0.085), M['peng_w'], head)
        ball('peb_cheek%d' % s, (s * 0.1, -0.11, 0.06), (0.04, 0.02, 0.025), M['cheek'], head, seg=12)
    ball('peb_chin', (0, -0.1, 0.06), (0.09, 0.07, 0.06), M['peng_w'], head)
    cone('peb_beakU', (0, -0.2, 0.08), 0.04, 0.16, M['beak'], head).rotation_euler = (math.pi / 2 + 0.15, 0, 0)
    jaw = empty('peb_jaw', (0, -0.13, 0.055), head)
    cone('peb_beakL', (0, -0.06, -0.008), 0.03, 0.12, M['beak'], jaw).rotation_euler = (math.pi / 2 - 0.1, 0, 0)
    ball('peb_tongue', (0, -0.04, 0.008), (0.018, 0.03, 0.008), M['tongue'], jaw, seg=12)
    eyes = [eye('peb_eye%d' % s, (s * 0.06, -0.125, 0.16), 0.05, head, M['iris_p']) for s in (-1, 1)]
    brows = [brow('peb_brow%d' % s, (s * 0.06, -0.15, 0.23), 0.07, 0.011, M['peng'], head, tilt=-s * 0.1) for s in (-1, 1)]
    hat = empty('peb_hat', (0, 0, 0.22), head)
    ball('peb_hat_m', (0, 0, 0.02), (0.158, 0.158, 0.11), M['hat'], hat)
    ring('peb_hat_rim', (0, 0, -0.03), 0.15, 0.035, M['peng_w'], hat, 1.0)
    ball('peb_pom', (0, 0.0, 0.15), (0.05, 0.05, 0.05), M['peng_w'], hat)
    scarf = empty('peb_scarf', (0, 0, 0.17), body)
    ring('peb_scarf_ring', (0, 0, 0.02), 0.155, 0.045, M['scarf'], scarf, 1.2)
    tube('peb_scarf_end', (0.08, -0.13, 0.02), (0.11, -0.17, -0.16), 0.035, 0.03, M['scarf'], scarf)
    return dict(root=root, body=body, head=head, jaw=jaw, eyes=eyes, brows=brows, flips=flips, feet=feet, scarf=scarf)


# ============================================================== world: snowy pine forest


def pine(x, y, h, seed=0):
    root = empty('pine_%d' % seed, (x, y, 0))
    tube('pine_trunk_%d' % seed, (0, 0, -0.1), (0, 0, h * 0.3), 0.11 * h / 3, 0.08 * h / 3, M['bark'], root, sub=0)
    for k in range(4):
        z0 = h * (0.16 + 0.2 * k)
        r = h * (0.34 - 0.07 * k)
        m = M['pine1'] if (k + seed) % 2 else M['pine2']
        cone('pine_t%d_%d' % (k, seed), (0, 0, z0 + h * 0.13), r, h * 0.32, m, root, verts=12).rotation_euler = (0, 0, seed + k)
        c = cone('pine_s%d_%d' % (k, seed), (0, 0, z0 + h * 0.165), r * 0.82, h * 0.22, M['snow'], root, verts=12)
        c.rotation_euler = (0, 0, seed + k + 0.3)
    ball('pine_top_%d' % seed, (0, 0, h * 0.98), (h * 0.04, h * 0.04, h * 0.05), M['snow'], root, seg=12)
    return root


def build_world():
    # ground: subdivided plane with gentle bumps (snow drifts)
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
        dp.strength = 0.12
        dp.mid_level = 0.5
    except Exception as e:
        log('no snow drifts:', e)
    for p in g.data.polygons:
        p.use_smooth = True
    # icy patch where Pebble slides
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=1.0, fill_type='NGON', location=(1.6, -0.3, 0.075))
    ice = bpy.context.active_object
    ice.name = 'ice_patch'
    ice.scale = (2.6, 1.2, 1)
    ice.data.materials.append(M['ice'])
    # pines (none between the camera side (-y) and the action)
    for i, (x, y, h) in enumerate(((-4.5, 3.0, 4.2), (-2.0, 5.5, 5.0), (1.5, 4.2, 4.6), (4.5, 3.4, 4.0), (7.0, 6.0, 5.2), (-7.0, 6.5, 5.0),
                                    (-6.0, 1.0, 3.6), (8.0, 1.6, 3.8), (-1.4, 1.6, 3.2), (3.4, 9.0, 5.5), (-4.0, 10.0, 6.0))):
        pine(x, y, h, i)
    # snow mounds + rocks
    for i, (x, y, sx, sz) in enumerate(((-3.0, 1.2, 1.2, 0.35), (3.6, 1.3, 1.0, 0.3), (-5.5, -1.0, 0.9, 0.25))):
        ball('mound%d' % i, (x, y, 0.0), (sx, sx * 0.7, sz), M['snow'])
    ball('rock0', (2.8, 2.2, 0.1), (0.35, 0.3, 0.25), M['rock'])
    # mountains far away
    for i, (x, y, r, h) in enumerate(((-30, 45, 16, 18), (0, 55, 22, 24), (28, 48, 18, 20), (55, 60, 22, 22))):
        cone('mount%d' % i, (x, y, h / 2 - 1), r, h, M['mount'], verts=10)
        cone('mountcap%d' % i, (x, y, h * 0.78), r * 0.42, h * 0.45, M['snow'], verts=10)
    # sky + sun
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
        log('sky texture fallback:', e)
        bg.inputs['Color'].default_value = (0.55, 0.72, 0.95, 1)
        bg.inputs['Strength'].default_value = 0.8
    sun = bpy.data.lights.new('sun', 'SUN')
    sun.energy = 3.2
    sun.color = (1.0, 0.95, 0.86)
    sun.angle = math.radians(6)
    so = bpy.data.objects.new('sun', sun)
    bpy.context.collection.objects.link(so)
    so.rotation_euler = (math.radians(58), 0, math.radians(200))
    fill = bpy.data.lights.new('fill', 'AREA')
    fill.energy = 220
    fill.size = 6
    fill.color = (0.75, 0.85, 1.0)
    fo = bpy.data.objects.new('fill', fill)
    bpy.context.collection.objects.link(fo)
    fo.location = (0, -7, 5)
    fo.rotation_euler = (math.radians(55), 0, 0)
    # falling snow: particles (small soft spheres) from a plane above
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
    ps.particle_size = 1.0
    ps.size_random = 0.6
    try:
        ps.brownian_factor = 0.12
    except Exception:
        pass
    em.show_instancer_for_render = False
    return g


# ============================================================== animation helpers
D = None
P = None


def pose_eyes(c, fr, lid=0.0, look=(0.0, 0.0), pupil=1.0, brow=0.0, brow_tilt=0.0):
    """lid 0 open .. 1 closed; look (left/right, up/down); brow up(+)/down(-); brow_tilt + = angry"""
    for i, e in enumerate(c['eyes']):
        key(e['lidU'], fr, rot=(-1.25 + 2.65 * lid, 0, 0))
        key(e['look'], fr, rot=(look[1] * 0.45, 0, -look[0] * 0.5))
        key(e['pupil'], fr, scale=(pupil, 1.0, pupil))
    for i, b in enumerate(c['brows']):
        s = -1 if i == 0 else 1
        base = b.get('base')
        if base is None:
            b['base'] = tuple(b.location)
            base = b['base']
        key(b, fr, loc=(base[0], base[1], base[2] + 0.03 * brow), rot=(0, s * brow_tilt * 0.45 - s * 0.1, 0))


def mouth(c, fr, open_=0.0):
    key(c['jaw'], fr, rot=(0.55 * open_, 0, 0))


EXPR = dict(neutral=dict(lid=0.1, pupil=1.0, brow=0.0, tilt=0.0, mouth=0.0),
            happy=dict(lid=0.25, pupil=1.1, brow=0.5, tilt=-0.4, mouth=0.35),
            laugh=dict(lid=0.55, pupil=1.0, brow=0.6, tilt=-0.5, mouth=0.9),
            shock=dict(lid=-0.15, pupil=0.55, brow=1.4, tilt=-0.6, mouth=0.85),
            worried=dict(lid=0.05, pupil=1.0, brow=0.8, tilt=-0.9, mouth=0.25),
            angry=dict(lid=0.3, pupil=0.9, brow=-0.6, tilt=1.0, mouth=0.2),
            cold=dict(lid=0.2, pupil=0.9, brow=0.6, tilt=-0.8, mouth=0.15),
            love=dict(lid=0.35, pupil=1.25, brow=0.6, tilt=-0.4, mouth=0.3))


def expr(c, fr, name, look=(0, 0)):
    e = EXPR[name]
    pose_eyes(c, fr, e['lid'], look, e['pupil'], e['brow'], e['tilt'])
    mouth(c, fr, e['mouth'])


def blink(c, fr, name='neutral'):
    e = EXPR[name]
    pose_eyes(c, fr - 2, e['lid'], (0, 0), e['pupil'], e['brow'], e['tilt'])
    pose_eyes(c, fr, 1.0, (0, 0), e['pupil'], e['brow'], e['tilt'])
    pose_eyes(c, fr + 3, e['lid'], (0, 0), e['pupil'], e['brow'], e['tilt'])


def dune_walk(t0, t1, p0, p1, style='shiver'):
    """walk cycle every 2 frames: legs swing, knees bend, body bobs, hump wobbles, arms swing, root moves"""
    f0, f1 = F(t0), F(t1)
    for fr in range(f0, f1 + 1, 2):
        u = (fr - f0) / max(1, f1 - f0)
        ph = (fr - f0) / FPS * 2 * math.pi * 1.6
        x = p0[0] + (p1[0] - p0[0]) * u
        y = p0[1] + (p1[1] - p0[1]) * u
        key(D['root'], fr, loc=(x, y, 0.0))
        for i, (hip, knee) in enumerate(D['legs']):
            a = math.sin(ph + i * math.pi)
            key(hip, fr, rot=(0.42 * a, 0, 0))
            key(knee, fr, rot=(0.6 * max(0.0, -math.cos(ph + i * math.pi)), 0, 0))
        for i, (sh, el) in enumerate(D['arms']):
            a = math.sin(ph + i * math.pi + math.pi)
            key(sh, fr, rot=(0.35 * a, -(-1 if i == 0 else 1) * 0.15, 0))
            key(el, fr, rot=(-0.35, 0, 0))
        shiv = 0.03 * math.sin(fr * 2.7) if style == 'shiver' else 0.0
        key(D['body'], fr, loc=(shiv, 0, 0.78 + 0.03 * abs(math.sin(ph))), rot=(0.05, 0.04 * math.sin(ph), 0))
        key(D['hump'], fr, scale=(1.0, 1.0, 1.0 + 0.06 * math.sin(2 * ph + 0.7)))
        key(D['head'], fr, rot=(-0.25 + 0.06 * math.sin(2 * ph), 0, 0.06 * math.sin(ph)))


def stand(c, fr, legs=True):
    if 'legs' in c:
        for hip, knee in c['legs']:
            key(hip, fr, rot=(0, 0, 0))
            key(knee, fr, rot=(0, 0, 0))


def arms_pose(fr, sh_rot, el_rot):
    for i, (sh, el) in enumerate(D['arms']):
        s = -1 if i == 0 else 1
        key(sh, fr, rot=(sh_rot[0], s * sh_rot[1], s * sh_rot[2]))
        key(el, fr, rot=el_rot)


SFX = []          # (time, name, gain) - written to sfx.txt for the record (the soundtrack is pre-built)


# ============================================================== the 30 s test story
def animate():
    global D, P
    D = build_dune()
    P = build_pebble()
    # ---------------- 0-3: Dune walks in, shivering, snow falling
    key(D['root'], 1, rot=(0, 0, math.radians(90)))       # faces +x (walking right)
    expr(D, 1, 'cold')
    dune_walk(0.0, 3.4, (-3.2, -0.2), (-0.6, -0.2))
    stand(D, F(3.6))
    key(D['body'], F(3.6), loc=(0, 0, 0.78), rot=(0, 0, 0))
    key(D['root'], F(3.6), rot=(0, 0, math.radians(90)))
    key(D['root'], F(4.2), rot=(0, 0, math.radians(-15)))        # turns to the camera
    # ---------------- 4-8: teeth chatter, icicle grows, cross-eyed look at it
    for fr in range(F(4.2), F(7.6), 2):
        mouth(D, fr, 0.12 + 0.1 * (fr % 4 == 0))
        key(D['body'], fr, loc=(0.012 * math.sin(fr * 3.1), 0, 0.78))
    arms_pose(F(4.4), (-1.1, -0.5, 0.6), (-1.3, 0, 0))           # hugs himself
    key(D['icicle'], F(5.0), scale=(0.001, 0.001, 0.001))
    key(D['icicle'], F(6.2), scale=(1.0, 1.0, 1.0))
    expr(D, F(6.4), 'shock', look=(0.0, -0.5))
    for e in D['eyes']:
        s = 1 if e is D['eyes'][0] else -1
        key(e['look'], F(6.6), rot=(-0.3, 0, s * 0.35))           # cross-eyed
        key(e['look'], F(7.8), rot=(-0.3, 0, s * 0.35))
        key(e['look'], F(8.2), rot=(0, 0, 0))
    expr(D, F(8.2), 'worried')
    blink(D, F(9.0), 'worried')
    # ---------------- 7-10: Pebble belly-slides in over the ice
    key(P['root'], 1, loc=(6.5, -0.3, 0.0), rot=(0, 0, math.radians(-90)))
    key(P['body'], 1, loc=(0, 0, 0.32), rot=(0, 0, 0))
    expr(P, 1, 'happy')
    key(P['root'], F(7.0), loc=(6.5, -0.3, 0.0))
    key(P['body'], F(7.0), loc=(0, 0, 0.32), rot=(0, 0, 0))
    key(P['body'], F(7.3), loc=(0, 0, 0.18), rot=(math.radians(80), 0, 0))      # lies on the belly
    for f in P['flips']:
        key(f, F(7.3), rot=(math.radians(60), 0, 0))
    key(P['root'], F(10.0), loc=(0.15, -0.3, 0.0))
    expr(P, F(7.4), 'laugh')
    # ---------------- 10: BONK into Dune's legs -> Dune slips and sits down in the snow
    expr(D, F(9.8), 'shock')
    key(D['root'], F(10.0), loc=(-0.6, -0.2, 0.0), rot=(0, 0, math.radians(-15)))
    key(D['body'], F(10.0), loc=(0, 0, 0.78), rot=(0, 0, 0))
    key(D['body'], F(10.25), loc=(0, 0.1, 0.95), rot=(math.radians(-25), 0, 0))
    key(D['body'], F(10.6), loc=(0, 0.1, 0.42), rot=(math.radians(10), 0, 0))
    for hip, knee in D['legs']:
        key(hip, F(10.0), rot=(0, 0, 0))
        key(hip, F(10.6), rot=(math.radians(-80), 0, 0))
        key(knee, F(10.6), rot=(math.radians(20), 0, 0))
    arms_pose(F(10.2), (-2.6, -0.4, 0.4), (-0.3, 0, 0))
    arms_pose(F(10.7), (-0.4, -0.3, 0.5), (-0.4, 0, 0))
    key(P['body'], F(10.0), loc=(0, 0, 0.18), rot=(math.radians(80), 0, 0))
    key(P['root'], F(10.0), loc=(0.15, -0.3, 0.0))
    key(P['root'], F(10.5), loc=(0.6, -0.5, 0.0))                 # bounces back
    key(P['body'], F(10.5), loc=(0, 0, 0.32), rot=(math.radians(-10), 0, math.radians(30)))
    key(P['body'], F(11.0), loc=(0, 0, 0.32), rot=(0, 0, 0))
    for f in P['flips']:
        key(f, F(10.5), rot=(0, 0, 0))
    key(P['root'], F(10.5), rot=(0, 0, math.radians(-90)))
    key(P['root'], F(11.2), rot=(0, 0, math.radians(-55)))
    # ---------------- 11-15: Dune shocked in the snow, Pebble laughs
    expr(D, F(10.7), 'shock')
    expr(P, F(10.6), 'shock')
    expr(D, F(12.0), 'angry')
    expr(P, F(11.6), 'laugh')
    for fr in range(F(11.6), F(14.6), 3):
        key(P['body'], fr, rot=(math.radians(8) * (1 if (fr // 3) % 2 else -1), 0, 0))
        mouth(P, fr, 0.6 + 0.3 * ((fr // 3) % 2))
    for i, f in enumerate(P['flips']):
        s = -1 if i == 0 else 1
        key(f, F(11.8), rot=(0, -s * 0.9, 0))
        key(f, F(14.4), rot=(0, -s * 0.9, 0))
        key(f, F(14.8), rot=(0, 0, 0))
    expr(D, F(13.4), 'worried')
    blink(D, F(14.0), 'worried')
    # ---------------- 15-20: Pebble gives his red scarf -> Dune warm and happy
    expr(P, F(15.0), 'love')
    for i, f in enumerate(P['flips']):
        key(f, F(15.2), rot=(math.radians(-80), 0, 0))       # holds the scarf out
    key(P['scarf'], F(15.6), scale=(1, 1, 1))
    key(P['scarf'], F(16.2), scale=(0.001, 0.001, 0.001))
    key(D['scarf'], F(16.2), scale=(0.001, 0.001, 0.001))
    key(D['scarf'], F(16.8), scale=(1, 1, 1))
    key(D['icicle'], F(17.2), scale=(1, 1, 1))
    key(D['icicle'], F(18.0), scale=(0.001, 0.001, 0.001))        # the warmth melts the icicle
    expr(D, F(17.0), 'love')
    expr(D, F(18.2), 'happy')
    arms_pose(F(17.0), (-0.4, -0.3, 0.5), (-0.4, 0, 0))
    arms_pose(F(18.2), (-2.4, -0.5, 0.2), (-0.4, 0, 0))          # cheer
    for i, f in enumerate(P['flips']):
        s = -1 if i == 0 else 1
        key(f, F(17.0), rot=(0, 0, 0))
        key(f, F(18.4), rot=(0, -s * 1.6, 0))
        key(f, F(19.2), rot=(0, -s * 0.3, 0))
        key(f, F(20.0), rot=(0, -s * 1.6, 0))
    expr(P, F(18.4), 'happy')
    blink(P, F(19.6), 'happy')
    # ---------------- 20-25: both laugh, Dune sneezes ... snow falls from the pine (drawn as a falling clump)
    expr(D, F(20.4), 'laugh')
    expr(P, F(20.4), 'laugh')
    for fr in range(F(20.4), F(22.6), 3):
        mouth(D, fr, 0.6 + 0.3 * ((fr // 3) % 2))
        mouth(P, fr, 0.6 + 0.3 * ((fr // 3) % 2))
    expr(D, F(22.8), 'worried')
    key(D['head'], F(22.8), rot=(-0.25, 0, 0))
    key(D['head'], F(23.4), rot=(-0.65, 0, 0))                    # aaah ...
    expr(D, F(23.4), 'shock')
    key(D['head'], F(23.7), rot=(0.25, 0, 0))                     # ... CHOO!
    mouth(D, F(23.7), 1.0)
    key(D['head'], F(24.2), rot=(-0.25, 0, 0))
    expr(D, F(24.3), 'happy')
    # snow clump from the pine above (Pine at (-1.4, 1.6))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(-0.4, 0.6, 4.0))
    clump = bpy.context.active_object
    clump.name = 'clump'
    clump.data.materials.append(M['snow'])
    smooth(clump, 1)
    clump.scale = (0.7, 0.6, 0.35)
    key(clump, F(24.3), loc=(-0.4, 0.6, 4.0))
    key(clump, F(25.0), loc=(-0.25, 0.1, 1.25))
    key(clump, F(25.3), loc=(-0.25, 0.1, 1.05), scale=(0.75, 0.65, 0.3))
    expr(D, F(25.1), 'shock')
    expr(P, F(25.2), 'shock')
    # ---------------- 26-30: both laugh, camera pulls back
    expr(D, F(26.2), 'laugh')
    expr(P, F(26.4), 'laugh')
    for fr in range(F(26.2), F(29.6), 3):
        mouth(D, fr, 0.6 + 0.3 * ((fr // 3) % 2))
        mouth(P, fr, 0.6 + 0.3 * ((fr // 3) % 2))
    blink(D, F(28.6), 'laugh')
    # idle breathing for both whenever nothing else is keyed is handled by the interpolation; small head looks:
    key(P['head'], F(12.0), rot=(0, 0, 0.3))
    key(P['head'], F(16.0), rot=(0.15, 0, 0.0))
    key(P['head'], F(21.0), rot=(0, 0, -0.2))


# ============================================================== camera (cuts every 2-4 s, DOF on the speaker)
def cameras():
    """every shot aims at the REAL head position of its character (read back from the animation), camera angle is
    relative to the way the character faces, the camera follows the character during the shot, focus = that head"""
    cd = bpy.data.cameras.new('cam')
    cam = bpy.data.objects.new('cam', cd)
    bpy.context.collection.objects.link(cam)
    SC.camera = cam
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 4.0
    focus = empty('focus', (0, 0, 1.0))
    cd.dof.focus_object = focus
    shots = [  # (t, target, distance, angle from the face direction (deg), camera height above the head, lens)
        (0.0, 'dune', 5.2, -40, 0.3, 35), (2.4, 'dune', 3.4, -15, 0.1, 40), (4.2, 'dune', 2.1, 0, 0.0, 50),
        (6.2, 'dune', 1.7, 12, -0.05, 55), (7.0, 'peb', 2.8, -30, 0.25, 40), (8.6, 'peb', 3.2, -10, 0.35, 35),
        (10.1, 'both', 4.4, 0, 0.3, 35), (11.6, 'peb', 1.9, -15, 0.1, 45), (13.0, 'dune', 2.2, 10, 0.0, 45),
        (15.0, 'both', 3.6, -10, 0.25, 38), (17.0, 'dune', 2.0, -10, 0.0, 48), (19.0, 'both', 3.8, 5, 0.25, 36),
        (22.6, 'dune', 2.1, 0, 0.0, 46), (24.4, 'both', 5.2, 0, 0.6, 32), (26.0, 'both', 3.8, -5, 0.25, 36),
        (28.0, 'both', 6.2, 0, 0.8, 30)]

    def head(c, ex):
        return c['head'].matrix_world @ Vector(ex)

    def aim(fr, tgt, dist, ang, hgt):
        SC.frame_set(fr)
        hd = head(D, (0, -0.05, 0.08))
        hp = head(P, (0, -0.02, 0.12))
        if tgt == 'dune':
            c, base = hd, D['root']
        elif tgt == 'peb':
            c, base = hp, P['root']
        else:
            c, base = (hd + hp) / 2, None
        if base is not None:
            fw = base.matrix_world.to_3x3() @ Vector((0, -1, 0))      # the way the character faces
            fw.z = 0
            fw = fw.normalized() if fw.length > 1e-4 else Vector((0, -1, 0))
            if fw.y > 0.3:                                             # never put the camera behind the scene (+y side)
                fw = Vector((fw.x, -0.3, 0)).normalized()
        else:
            fw = Vector((0, -1, 0))
        a = math.radians(ang)
        d = Vector((fw.x * math.cos(a) - fw.y * math.sin(a), fw.x * math.sin(a) + fw.y * math.cos(a), 0))
        pos = c + d * dist + Vector((0, 0, hgt))
        return pos, c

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


# ============================================================== render settings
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
    for k, v in (('taa_render_samples', 16), ('use_gtao', True), ('gtao_distance', 0.6), ('use_soft_shadows', True),
                 ('use_shadows', True), ('shadow_ray_count', 2), ('shadow_step_count', 4), ('use_raytracing', False),
                 ('use_bloom', True), ('bloom_intensity', 0.03), ('use_ssr', False)):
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
        try:
            SC.view_settings.view_transform = 'Filmic'
            SC.view_settings.look = 'Medium High Contrast'
        except Exception:
            pass
    SC.view_settings.exposure = -0.45
    SC.render.image_settings.file_format = 'PNG'
    SC.render.film_transparent = False
    log('engine:', eng, '| blender', bpy.app.version_string)


# ============================================================== build + render (resumable) + join to MP4
def main():
    t0 = time.time()
    build_world()
    animate()
    cameras()
    setup_render()
    log('scene built in %.1f s' % (time.time() - t0))
    only = os.environ.get('JZ_FRAMES')
    frames = range(1, NF + 1)
    if only:                       # quick test: JZ_FRAMES=1,150,300
        frames = [int(x) for x in only.split(',')]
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
    if only:
        return
    join()


def join():
    """image sequence + soundtrack -> MP4 with Blender's own video editor (no extra software needed)"""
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


try:
    main()
    log('DONE')
except Exception:
    log('ERROR:\n' + traceback.format_exc())
finally:
    LOG.close()
