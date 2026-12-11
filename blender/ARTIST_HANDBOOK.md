# Jungle Zone Blender ARTIST HANDBOOK  (read this BEFORE touching any Blender script)

The owner (2026-11-27): "Stop guessing. Learn Blender properly, save every lesson in one place so we never repeat a mistake,
work like an artist." This file is that place. **Every new lesson goes in here the same day** (section 4), not only in a chat.

---------------------------------------------------------------------------------------------------------------------------
## 1. Working method: measure first, never guess

The owner's PC is slow (no GPU, ~40 s per full-quality frame) and every test round costs him a double-click and ~30 min.
So a mistake must be caught by NUMBERS or by the cheap preview, never by "I think it is fixed".

**The 3 bats, in this order, for every episode and after every bigger change:**

| Step | Bat | What it gives Claude | Time on the PC |
|---|---|---|---|
| 1 | `1_PREVIEW.bat` (JZ_MODE=PREVIEW) | `qa_<version>.txt`: a list of every time range with a measured problem (camera under the sand / outside the world, a character lost or under the sand, the shot's target head out of frame or hidden behind a prop). Also `preview_<version>.mp4`: the WHOLE film, low-res, no fur, every 6th frame | scene build ~8 min + ~20-40 min |
| 2 | `1_TEST.bat` (JZ_FRAMES=...) | 10-14 full-quality stills of the risky moments | ~30-40 s per frame |
| 3 | `2_FULL_VIDEO.bat` | every frame (resumable) + join with the soundtrack | ~80-100 h for 5 min |

How to read the preview: stage `qa_*.txt` and `preview_*.mp4`, then
`ffmpeg -i preview.mp4 -vf "fps=1,scale=480:-1,drawtext=..." ` -> contact sheets with the time printed on every tile.
That shows the whole story in a few images. Fix EVERY qa line and every bad tile, then run step 1 again until the QA is
empty. Only then use step 2 for lighting, fur, expressions and details. Only then step 3.

**Rules for Claude**
- Never tell the owner "it is fixed" from reading code. It is fixed only when the QA or a still shows it.
- Before an edit, find the real cause (trace the numbers: which object, which frame, which key). If the cause is not
  clear, add a check to `qa_report()` that measures it, then fix it. Never move numbers around hoping it works.
- One version = one new frames folder (`EP_FRAMES` in `build.py`, e.g. `frames_oasis_v6`). The QA and preview files use the
  same name.
- Deploy = a NEW outputs folder + `device_commit_files` (force) + stage it back + diff. If the diff is not clean, wait a few
  seconds, copy to another new folder and commit again. A stale copy was sent twice already.
- After every fix: commit + push `blender/` and update this handbook.

---------------------------------------------------------------------------------------------------------------------------
## 2. Blender basics: what each tool does (and how we use it)

- **Object vs data.** An object has a transform (location, rotation, scale) and points to data (mesh, light, camera,
  armature). `matrix_world` = the final transform after parents and constraints. It is only valid after `SC.frame_set(fr)`
  or `view_layer.update()`.
- **Parenting.** The child follows the parent. `parent_type='BONE'` = it follows a bone (our body parts, eyes, props in
  hands). To check if a hit object belongs to a character, walk `.parent` up to the armature (`_owner()` in tail.py).
- **Armature / pose bones.** A character = armature object + bones. Animation = keyframes on `pose.bones[x].rotation_euler`
  / `scale` / `location` (bone space). The armature object itself = where the whole character stands (`place()`).
- **Keyframes / F-curves.** `keyframe_insert(prop, frame=)`. The value between keys is interpolated (BEZIER default; we use
  LINEAR for the camera and CONSTANT for switches). **A key keeps working until the next key.** If you switch a meaning
  (world -> local space, visible -> hidden), put a HOLD key on the frame before the switch, or the value slides across.
- **Constraints.** They run AFTER the keyed transform. Child Of: world = target_matrix @ inverse_matrix @ own_matrix.
  **`inverse_matrix` is ONE static value, it cannot be animated.** Setting it again later overwrites it for all frames.
  We use it with identity and key the rider in the target's LOCAL space (`SEAT`, `ride_on` / `ride_off` in ep_oasis.py).
- **Modifiers** (top to bottom): Skin (bodies from a joint graph), Subdivision (smooth), Displace (texture bumps, e.g. the
  cave dome), Particle System (fur, render only: `show_viewport=False` keeps `frame_set` fast; preview mode turns
  `show_render` off too).
- **Materials (node tree).** Principled BSDF: Base Color, Roughness, Coat, Subsurface, Emission, Alpha.
  - Texture Coordinate **Object** = the object's own space, -1..1 on a scaled cube. On a 40 m scaled wall a "2 m stripe" is
    stretched to 40 m and becomes invisible. For world-sized patterns (rock layers, sand ripples) use Geometry **Position**.
  - Bump node for fine detail without geometry. Emission for crystals and lamps. Alpha (blend) for mist and puffs.
- **World.** Sky Texture + star mix. **No volume in the world** (EEVEE blocks sun + sky = black frames). Haze = fog cards
  or a volume CUBE around only the area that needs it, with visibility keyed.
- **Lights.** Sun (direction = time of day; `daylight()` keys elevation, colour, strength), Area (soft fill in the cave),
  point lamps (lantern). Indoor/cave sets need a fill light or faces go black.
- **EEVEE (Blender 5.3).** Engine 'BLENDER_EEVEE'; samples, raytracing, GTAO. Exposure + AgX look in `view_settings`.
- **Camera.** Lens (mm) = zoom; DOF focus object = the target's head; keyed every 15 frames inside a shot, CONSTANT at cuts.
  `world_to_camera_view(scene, cam, point)` gives screen x, y (0..1) and depth z (must be > 0) = the frame check.
  `scene.ray_cast(depsgraph, origin, dir, distance)` = is something between the camera and the face?
- **Depsgraph.** `bpy.context.evaluated_depsgraph_get()` after `frame_set` = the evaluated scene, for ray casts.
- **VSE** (video sequence editor) = the join scene: image strip of the frames + sound strip + TEXT strips (title, subscribe,
  The End). Blender 5.3: `ed.strips`, video output needs `image_settings.media_type='VIDEO'` before 'FFMPEG'.
- **Background run:** `blender -b -P script.py -- <out folder>`; `bpy.ops.wm.read_factory_settings(use_empty=True)` first.
  Our own log = `blender_log.txt`; the .bat holds `render_log.txt` open, so the script must never write to it.

---------------------------------------------------------------------------------------------------------------------------
## 3. The artist's quality bar (check every still against it)

**Characters and acting**
- Big and clear on screen. A face shot = head between 20 % and 80 % of the frame height. Two-shot = both full bodies,
  nobody cut at the knees.
- Expressions: big readable eyes, the brows do the acting, mouths open only moderately with separate teeth, a separate
  tongue and a visible inside. Every expression change has its own sound.
- Movement: anticipation -> action -> overshoot -> settle, overlap (ears, tail, flippers, fur lag), squash and stretch on
  hops and landings, quick pose-to-pose for comedy, ~1 s hold on every reaction.
- Contact: feet on the ground (ground-following `place()`), hands and flippers really touch props, riders sit ON the back.
  Never float, never sink, never pass through anything.

**World**
- Every surface has detail at three scales: shape (dunes, rock layers), mid detail (stones, plants, ripples), fine (bump,
  colour noise). No plain single-colour walls or floors.
- Light tells the time and the mood: warm low sun, hot white noon, golden evening, blue night with a lamp. Faces must
  always be lit (fill light).

**Camera**
- It follows the character who acts. The target head must be inside the frame and not hidden (the QA checks this).
- A target buried or out of reach (a head in the sand, a character teleporting) needs a 'pt' or 'obj' shot, not 'peb' or
  'dune'.
- Cuts every 2-4 s, mix close / medium / full, wide only short. Never underground, never through a wall.

---------------------------------------------------------------------------------------------------------------------------
## 4. Lessons learned (date - mistake - fix). ADD EVERY NEW ONE HERE.

- 11-24  Fur 2-3 m long ("potla") - hair length = 4 x |normal_factor * n + object_align|; `fur_ball` with applied scale.
- 11-24  Skin bodies: loose joints = blobs; the end of a skin chain shrinks (penguin head) - real head ball.
- 11-24  Eyes/balls: key the PIVOT scale, never the mesh scale (`pv_ball`).
- 11-25  Video join failed - Blender 5.3 needs `media_type='VIDEO'`. The owner closed the window during the join, so the mp4
         was broken - tell him to wait for "Video mukammal".
- 11-25  I said "render is running" without checking - always read `blender_log.txt` before reporting.
- 11-26  `'dict' object has no attribute children_recursive` - make_cake/make_cooler return dicts, use `['root']`.
- 11-26  Black day frames - a world volume haze blocked sky + sun. Never use a world volume.
- 11-26  Flames, fire and cream became huge - the mesh scale was keyed. Use `pv_ball()` + key the pivot.
- 11-26  The camera was behind the character (mirrored card) - removed the "front side" clamp; the camera angle is relative
         to the character's facing.
- 11-26  Blue screen = camera under the ground. The ground clamp `z >= ground_h + 0.35` on every camera key.
- 11-26  The storm box was opaque - transparent surface + Principled Volume, visibility keyed only for the storm.
- 11-27  A camera "jump limiter" pushed the camera underground - removed. Do not add smoothing that ignores the ground.
- 11-27  **Riding broke 4 of 14 test frames (Pebble + camera lost under the world).** Cause: the Child Of
         `inverse_matrix` was set again at every `ride_on`, the last one won for the whole film. Fix: identity inverse +
         Dune-local keys + hold keys before every space switch. Lesson: a static property can't be animated - check every
         property you "change over time".
- 11-27  The dive shot targeted Pebble's head while it was buried in the sand, so the camera looked at the ground. Use a 'pt'
         shot for buried or hidden targets.
- 11-27  Canyon walls looked like plain pink boxes - the banded rock used Object coordinates on scaled objects. Use world
         Position.
- 11-27  `device_commit_files` sent an old copy of `dune_test.py` again (size check!) - always stage back + diff, and re-commit
         from a fresh folder if needed.
- 11-27  Process lesson: I guessed fixes from code and the owner had to test again and again. Added `1_PREVIEW.bat` (QA numbers
         + a whole-film animatic) - use it before every still test.

- 11-27  First QA run (v6) found 86 problem ranges in one go - the measuring works. Main finds: Pebble lost at the night
         end (riding: world and local keys mixed on ONE location F-curve, interpolation between them drifted him 89 m), faces
         hidden behind Dune's body / bushes / cliffs / the cave dome in 'both' shots, heads out of frame in fast moves.
         Fixes: riding = SEAT empty parented to Dune + Copy Transforms (influence 0/1), Pebble's own keys always world;
         camera solver ray-casts to every target head + checks the frame, tries angles / distance / height, samples
         every 5 frames; QA_ALLOW list in the episode for intended moments (balloon in the sky, head in the sand gag).
- 11-27  `RenderSettings.frame_step` does not exist - it is `scene.frame_step`.

- 11-30  v7 QA: 86 -> 21 ranges. Watching the whole preview (contact sheets, 1 tile / 2 s) showed what numbers missed:
         riding shots only from BEHIND ('both' angles were relative to the world, not to Dune), a camera inside Dune's
         body (own parts were ignored by the ray test), a map card seen from the back (mirrored text), blurry
         extreme close-ups, a sandstorm so thick nothing was visible, long tiny wide shots at the end.
         Fixes: 'both' and 'obj' angles relative to the target's facing (-Y), own body counts as a blocker except right
         at the face, min distance 1.6 m + no camera within ~1 m of a body, face-side rule (camera on the face side, QA
         reports 'face turned AWAY'), keep the last good solver choice (no popping), f/5.6, storm density 0.12.
         Lesson: always watch the whole preview, not only the QA list.

- 11-30  Full-quality stills v9: fur + light look good. Found: dust puffs rendered as SOLID sand balls (puff material was
         opaque - all FX puffs must use alpha_mat), the cave waterfall was a flat glowing white rectangle (now a
         subdivided bulging plane with scrolling wave-streak alpha), a 'both' shot during the head-in-sand gag looked at
         empty sand (the solver cannot satisfy a buried head - use a 'pt' shot that frames the kicking feet and Dune).

- 11-30  v10 stills: the 'head in the sand' Pebble was completely invisible - z=-0.35 with the origin at the FEET and
         pitch 175 put the whole body underground. Think from the origin: upside-down at z=+0.24 leaves feet + belly
         out. The striped waterfall read as a zebra card: water = long thin vertical noise streaks, scrolling down,
         soft alpha sides.

- 11-30  WRONG RENDER ESTIMATE: I promised 80-100 h from the test stills (~40 s each), but the test stills were mostly
         close shots. The full render's opening (balloon in the sky, whole world in view) took ~400 s per frame, the
         storm ~240 s, the cave ~100-180 s -> the real total is ~200 h. Lesson: estimate from a SPREAD of frames (every
         set + the widest shots + volumes), never from close-ups only, and run `1_SPEEDTEST.bat` (JZ_MODE=BENCH: fur /
         samples / ray tracing / shadows / volume variants on the heaviest frames) BEFORE the full render.

- 11-30  Speed test (bench) results: in a close Dune shot fur cost ~130 of ~180 s (no fur 47 s); 16 samples saved ~15-20 %
         with no visible noise; the storm volume ~200-240 s; the wide sky hook ~330-400 s whatever the setting. Times
         also grew run after run inside one Blender session, so compare variants only against a fresh baseline.
         The bench frames also showed what the low-res preview hid: from the balloon height the far horizon dunes (with
         sparkle sand) looked like giant grainy clouds and the canyon mesas like floating striped boxes. Fixes: 24 fps
         (cartoon standard, -20 % frames), 20 samples, fur render_step 3 + hair_subdiv 0, far dunes low + plain sand,
         the hook shot looks UP at the balloon (sky + palm tops, no horizon). Lesson: check the HOOK frames at full
         quality before anything else - the first seconds decide the views.

- 12-01  BIG MISTAKE (my own edit): the v10 waterfall change used `s.index(first match)` and replaced the code of the FIRST
         material that matched - the SAND material, not the waterfall. The whole ground became a see-through streak
         shader (characters stood on the blue world colour, no shadows) and the waterfall stayed a zebra. The test stills
         after v10 only looked at the cave, so nobody saw it until v12. Rules now: (1) edit a function only inside its own
         boundaries (find 'def name(' .. next 'def'), (2) `git diff` after every scripted edit and read every changed
         function, (3) every test round includes at least one plain daylight frame of the main set.
- 12-01  Mist / dust balls looked like soap bubbles (specular highlights on alpha balls) - alpha_mat has no specular,
         no coat and soft edges (Layer Weight facing). Mesas were boxes - now tapered irregular rock columns (seeded by
         name, never hash() - it changes every run).
- 12-01  Rendering on GitHub Actions is NOT allowed (Actions may only be used to develop/test software - video rendering
         risks the account). Free fast option = SheepIt render farm (free, community, supports Blender 5.3 + EEVEE,
         no scripts on the farm): `3_FARM_FILE.bat` saves ONE packed .blend of the whole film; the frames come back as a
         zip -> into the frames folder -> `4_JOIN_VIDEO.bat` (JZ_MODE=JOIN) renames them and joins video + music + texts.

- 12-01  After the sand fix the check frames took 24-87 s (v12 with the broken see-through ground: 93-152 s) - a
         transparent full-screen ground layer is very expensive in EEVEE. Real PC estimate now ~60-80 h for 7104 frames.
         SheepIt: a project whose owner's points go too far negative is soft-paused until the owner shares his computer
         (runs the SheepIt client) - tell the owner this before relying on the farm.

- 12-11  EP1 FINISHED (4:56, 7104 frames, ~9 days on the owner's PC incl. the storm ~70-95 s/frame and cave ~40-55 s).
         The video join crashed at the end of the long render (Blender memory full after days: the repeated
         'Could not allocate velocity geometry buffer' messages were the warning) - a fresh run that skips the existing
         frames joined fine. Rule: join in a FRESH Blender process (4_JOIN_VIDEO.bat / JZ_MODE=JOIN). Look of the final
         video: day scenes are too pale / low-contrast (washed-out sand + sky, storm very milky) -> next episode: AgX
         'Medium High Contrast' look (or a Filmic contrast curve), exposure about -0.6 for bright desert/snow sets, more
         saturated ground colour, check one daylight still against a reference for contrast.

- 12-11  OWNER VERDICT on EP1 Oasis: "very bad video - no head or tail (story makes no sense), no fun". Weeks of work went
         into the technique (camera solver, QA, fur, speed) and NOT enough into the story and the comedy. Before the next
         episode: (1) the story must be checked on its own first - a 1-line premise, a clear goal, every scene a clear
         cause -> effect a viewer understands without words; (2) real gags with set-up -> pay-off, timed and acted, not
         just moving characters; (3) watch the preview as a VIEWER (is it fun? is it clear?), not only as a technician;
         (4) a bright, contrasty look. The owner plans an alternative / niche direction (Monday 2026-12-14).

---------------------------------------------------------------------------------------------------------------------------
## 5. Checklist before telling the owner to click
- [ ] build.py rebuilt, `ast.parse` OK, `EP_FRAMES` bumped.
- [ ] Deployed to `D:\JungleZone3D` and verified (stage back + diff = SAME).
- [ ] The bat to click is named (1_PREVIEW / 1_TEST / 2_FULL_VIDEO) with the expected time.
- [ ] Before 2_FULL_VIDEO: QA file empty, preview watched end to end, the last stills all good, soundtrack on the PC.
- [ ] Handbook + README updated, pushed.

---------------------------------------------------------------------------------------------------------------------------
## 6. PLAYBOOK: a new episode with NEW characters, without days of testing

The owner (2026-11-30): "every mistake and every training round must teach you. With new characters and new requirements
you must already know how to design, animate and give expressions - we can't spend days testing. When I ask for a story
idea in a new chat you must know everything." **Length: 4:00 min - 5:00 max (owner 2026-11-30, until renders get a
graphics card). SUBSCRIBE pop-up in the middle + full SUBSCRIBE end screen in EVERY video.**

**Target: 2 test rounds max** (1 x 1_PREVIEW, 1 x 1_TEST) before 2_FULL_VIDEO. That works only if every step below is done
BEFORE the owner clicks anything.

### 6.1 Story idea (in the chat)
- 4:00-5:00 = ~120-160 shots, 3-4 sets, ONE clear goal shown as a picture by 0:20, hook = an action that raises a question.
- Plan the sets so each one reuses the world kit: heightfield `ground_h()` (every set's ground must be inside the ground
  grid OR a separate set far away like the cave at x=400 with its own floor + lights + `inside` bounds in `qa_report`).
- Write down which props each gag needs (they will be held, thrown, worn) -> two copies (free + held) with `key_vis` swaps.

### 6.2 A NEW character (recipe that works)
1. **Shape = joints + bones** in `jz_shapes.py` (copy `pebble()` for a 2-leg biped, `dune()` for a quadruped). The body is a
   Skin-modifier mesh from the joint graph; every chain ends in a REAL ball (a head ball, a foot ball) - chain ends shrink.
2. **Face parts are separate balls parented to the `head` bone** (`r.attach`): head ball, muzzle/beak, chin, cheeks/blush.
   Eyes = `make_eye()` (white + big iris + pupil + highlight + lid shells), max ~1/3 of the face width each, set apart, so
   the face still reads as a FACE. Brows = `make_brow()` - they do most of the acting.
3. **Mouth (owner rule):** a jaw pivot (`r.pivot`) with the lower lip/beak, a dark mouth-inside ball, a separate tongue on the
   jaw, separate upper + lower teeth with gaps; `jaw_max` so the mouth opens only MODERATELY (0.35-0.5).
4. **Fur only where it makes sense** (`fur_ball` / `add_fur` with weight paint per bone via `r.paint`): soft, short, lying
   down (`lie`), clumped; viewport off. Smooth parts (beak, flippers, hooves) get no fur. Hair length formula: see lessons.
5. **Materials:** `mat()` with subsurface for skin, coat for shiny eyes/beaks, sheen for fur bases. Never plain plastic.
6. **Check it with `0_DESIGN.bat`** (turnaround + all EXPR expressions) - this is the ONE design round. Look for: face reads at
   every angle, mouth open shows teeth + tongue, eyes not covering the face, colours match the owner's reference.
7. **Owner's character brief (2026-12-04): funny style, the animal must be obvious at a glance, standing on 2 legs, 2 arms
   used as hands (fingers depending on the animal), only relevant details.** Use `jz_shapes.toon()` (short legs, round
   belly, big head) + the face kit in `parts/cast_common.py`: `toon_eyes`, `toon_mouth` (put the mouth on the LOWER-FRONT
   curve of the muzzle so the upper teeth hang just below the lip), `toon_limbs`. Place eyes so they stick out of the head
   surface by ~0.015-0.03 m (compute the ellipsoid surface, don't guess).
8. `r.calibrate()` after building; record the character's facing (-Y), height, head bone, seat/hold points in the build fn.

### 6.3 Expressions
- Use `EXPR` (core.py) through `face.set(fr, name, look=..., mouth=...)` and the `X(face, t, expr)` helper, which ALSO adds the
  expression's sound in the soundtrack (parsed automatically). New expression = one line in EXPR (lid, pupil, brow, tilt,
  mouth, eye scale) + a VOICE sound in `sound_*.py`.
- Every reaction: anticipation (0.1-0.2 s small opposite move) -> the expression + a head/body pose (`dune_head`, flips) ->
  hold ~1 s -> settle. Eyes open most of the time; closed only for blink/laugh/sleep. Look at what they react to (`look=`).

### 6.4 Animation
- Positions with `place()` (ground-following + slope pitch). Walk cycles `dune_walk` / `peb_waddle`; ambient life on the whole
  episode: `breathe`, `overlap` (ears, tail, flippers), `auto_blinks`.
- Every move has a contact: feet on the ground, holding = the held copy parented to the hand bone, riding = the SEAT empty +
  Copy Transforms (never constraint inverse tricks, never world+local keys mixed on one F-curve).
- Fast comedy = pose-to-pose with 2-4 frame snaps, squash on landing (`sc=` on place/peb_at), dust puff + bump sound.
- Upside-down / buried poses: compute where the BODY ends (origin is at the feet) so the visible part is really visible.

### 6.5 Camera (automatic - just write SHOTS)
- `SHOTS = [(t, target, dist, angle, height, lens), ...]`; targets 'dune' / 'peb' / 'both' / ('obj', name) / ('pt', x, y, z).
  Angles are RELATIVE to the target's facing (0 = in front). The solver keeps the camera above the sand, outside bodies, on
  the face side, with the faces in frame and unblocked. Use 'pt' for hidden or buried targets. Cuts every 2-4 s; mix
  close (1.6-2.4 m, 45-55 mm), medium (3-4 m, 35-40 mm), wide (5-7 m, 28-32 mm, short).

### 6.6 World
- Every set: ground with three detail levels, props from the kit (palms with leaflets, rocks, bushes, cacti, banded rock),
  a light plan (sun + fill; caves/night = fill + practical lights). Water = animated (wave/noise scroll drivers).
- All FX puffs / mist / dust use `alpha_mat` (never solid balls). Volumes only as keyed boxes, never in the world.

### 6.7 Sound + music
- `sound_<ep>.py`: PHASES (one music phase per set, ~50 % real library tracks from `D:\JungleZone3D\music_library` / the
  `music` branch), SFX list for every visible action, expressions + steps parsed automatically.

### 6.8 Order of work (one new episode)
story idea -> owner OK -> characters (if new): build + `0_DESIGN.bat` (1 round) -> episode parts + SHOTS -> build ->
`1_PREVIEW.bat` (QA + whole-film preview, fix everything) -> `1_TEST.bat` (~10 stills of risky moments) -> `2_FULL_VIDEO.bat`
-> verify mp4 -> YouTube package -> docs (EPISODES / OPENINGS / VARIETY_LOG [3D Blender]) -> handbook lessons -> push.
