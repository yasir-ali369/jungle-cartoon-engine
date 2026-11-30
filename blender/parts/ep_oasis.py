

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
