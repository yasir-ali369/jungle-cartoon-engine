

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


def cameras():
    cd = bpy.data.cameras.new('cam')
    cam = link(bpy.data.objects.new('cam', cd))
    SC.camera = cam
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 3.5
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
            c, base = (hd * 0.45 + hp * 0.55), None
            c.z = (hd.z + hp.z) / 2
        elif tgt[0] == 'pt':
            c, base = Vector(tgt[1:4]), None
        else:
            o = bpy.data.objects[tgt[1]]
            c, base = o.matrix_world.translation.copy() + Vector((0, 0, 0.15)), None
        if base is not None:
            fw = base.matrix_world.to_3x3() @ Vector((0, -1, 0))
            fw.z = 0
            fw = fw.normalized() if fw.length > 1e-4 else Vector((0, -1, 0))
        return c, fw

    def aim(fr, tgt, dist, ang, hgt):
        c, fw = target(fr, tgt)
        obst = []
        for who, rig, rad in (('dune', D['rig'], 0.45), ('peb', P['rig'], 0.24)):
            if who != tgt and tgt != 'both':
                for pb in rig.arm.pose.bones:
                    obst.append((rig.arm.matrix_world @ pb.head, rad))
                    obst.append((rig.arm.matrix_world @ pb.tail, rad))
        cave = c.x > 300
        if cave:
            dist = min(dist, 5.0)

        def clear(pos):
            if pos.z < ground_h(pos.x, pos.y) + 0.3:
                return False
            if 140 < pos.x < 186 and abs(pos.y) > 7.5:
                return False
            if cave and ((pos.x - 400) / 8.0) ** 2 + (pos.y / 6.2) ** 2 + (pos.z / 5.0) ** 2 > 1.0:
                return False
            for (o, rad) in obst:
                seg = c - pos
                u = max(0.0, min(1.0, (o - pos).dot(seg) / max(1e-6, seg.length_squared)))
                if (pos + seg * u - o).length < rad + 0.12:
                    return False
            return True
        best = None
        for extra in (0, 25, -25, 50, -50, 80, -80):
            a = math.radians(ang + extra)
            d = Vector((fw.x * math.cos(a) - fw.y * math.sin(a), fw.x * math.sin(a) + fw.y * math.cos(a), 0))
            pos = c + d * dist + Vector((0, 0, hgt))
            pos.z = max(pos.z, ground_h(pos.x, pos.y) + 0.35)
            if clear(pos):
                return pos, c
            best = best or pos
        return (best if best is not None else c + Vector((0, -dist, hgt))), c

    for i, (t, tgt, dist, ang, hgt, lens) in enumerate(SHOTS):
        t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else DUR
        f0, f1 = F(t), F(t1) - 1
        frs = list(range(f0, f1, 15)) + [f1]
        prev = None
        for fr in frs:
            pos, c = aim(fr, tgt, dist, ang, hgt)
            pos.z = max(pos.z, ground_h(pos.x, pos.y) + 0.35)     # never under the sand
            prev = pos.copy()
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
def _owner(o):
    while o is not None:
        for who, rig in (('dune', D['rig']), ('peb', P['rig'])):
            if o == rig.arm:
                return who
        o = o.parent
    return None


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
            d = heads[who] - cp
            hit, loc, nrm, idx, ob, mx = SC.ray_cast(dg, cp, d.normalized(), distance=d.length - 0.35)
            if hit and ob is not None and _owner(ob) != who and not ob.hide_render and not ob.name.startswith(('storm', 'mist', 'fx')):
                pr.append(who + ' face hidden behind ' + ob.name)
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
    r.frame_step = step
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


def main():
    t0 = time.time()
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
