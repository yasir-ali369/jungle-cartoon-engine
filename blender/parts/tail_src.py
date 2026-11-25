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
