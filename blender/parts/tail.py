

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
