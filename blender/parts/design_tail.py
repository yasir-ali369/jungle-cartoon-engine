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
