# 3D STORY GUIDE (engine3d) - the round clay-toy 3D format (owner's main format since 2026-11-16)

Pure numpy renderer (no Blender in the sessions): smooth ellipsoids + capsules, warm sun, soft analytic shadows, sphere AO,
blinn spec, rim light, sky gradient + distance fog. ~1.3 s per 1440x810 frame (upscaled to 1080p) -> a 4 min video renders in
~80 min with 2 workers. Render runs resumable (existing frames are skipped), so a stopped render just continues.

## Files
- engine3d/render.py   renderer (Ell(c, M, col, spec, clip, emit), Cap(a, b, r, col), Camera(pos, look, fov=HORIZONTAL fov))
- engine3d/cast3d.py   LOCKED 3D cast: pudding (hippo), hopper (frog), zuzu (bird), momo (monkey), tukki (toucan), bubbles (elephant),
                       slo (sloth). New characters = new builder + BUILDERS/HEAD/SIZE (+ HANG_HEAD if it can hang upside down).
                       Extra pose channels: tail (monkey tail sway), trunk (elephant: 0 hang .. 1 curled up), hang (1 = upside down
                       by the feet; slo + momo turn the head so the face stays upright), flap (wings / elephant ears).
                       Hand items via acc: 'bananaR'/'bananaL', 'peelR'/'peelL'; momo: 'leaves', 'muddy', 'peelhead';
                       slo: 'leaves' (leaf camouflage, only the eyes peek out); tukki: 'berry'; bubbles: 'bananaT', 'squash'.
- engine3d/actor3d.py  Actor3D timeline (see docstring): place/walk(style walk|waddle|tiptoe|run|stomp)/jump/rise/face/drive,
                       expr presets (neutral happy grin shock scared angry grumpy sad sleepy asleep yawn sneaky determined laugh
                       relieved strain love proud worried), arms presets (down up out wave shh point_up point push hips hold_front
                       stretch cheer cover_eyes facepalm thumbs offer), squash/shake/laugh/talk/osc_add, set(**channels), hide.
                       Blinks are automatic (no endless closed eyes). Accessories: set(t, acc=('leaves'|'lily'|'dirt'|'leaf',)).
- engine3d/world3d.py  tree, bush, rock, flowers, hills, far_trees, pond(+pads), ripples, splash, droplets, leaf, mango, Hammock,
                       banana, peel, bunch, banana_tree, vine, leaf_pile(burst), stump, crate (box trap), mud_pool (3D-002).
- engine3d/story3d.py  Story3D: scene(t, sky, sun, static, casters, ground), dyn(fn(t)->(prims, casters)),
                       shot(t, 'close'|'medium'|'full'|'wide'|'fixed', on=[...], ang, elev, zoom, move, dx, dy) - AUTO FRAMING keeps
                       the 'on' characters in frame; overlays title / bubble (picture thought bubble, icon = small 3D render made by
                       s.icon(key, fn)) / zzz / stars / caption / subscribe / end_card / subscribe_full / fade; sfx + music (2D audio).
- engine3d/run3d.py    python -m engine3d.run3d stories3d/X.py --sheet 1,5,9 --out f.png | --qa | --render [--workers 2] | --thumb
                       Output: out/<name>/<name>_master.mp4 + _thumbnail.jpg + audio.wav -> python -m engine.publish out/<name>
- stories3d/           3D episodes: ep3d001_just_one_nap.py is the template (structure, not content).

## Rules that matter in 3D
- Every story: NEW set (place, sky, props, colours) - build it from world3d pieces or add new pieces there.
- Story clarity: goal as a picture bubble in the first seconds, 2-3 characters, cause -> action -> result -> reaction hold.
- Faces: 'close' shot for every big reaction; keep eyes open (blinks are automatic), shock = expr 'shock' + squash + sound.
- Camera: run --qa (faces in frame, not under the title). 'fixed' shots are not auto-framed - check them on a sheet.
- Things flying across the set must not pass through tree canopies (bend the path in z, see fling()/to_pond()).
- Sound + music library + subscribe x3 + YouTube package + publish: same rules as 2D (CLAUDE.md).

## Lessons from 3D-002 (keep)
- Eyes: the pupil is pushed forward by its size, so small 'shock' pupils stay visible; closed eyes hide the pupil + draw a lash line.
- Hand items must be built through the rig (rg.pt / rg.A) - never in local coordinates.
- Renderer: primitives behind / beside the camera are culled (they used to be drawn full-screen = 3x slower renders).
- Hanging characters: use 'fixed' shots for the faces or the 'hang' channel (camera frames the head correctly).
- Look at a 9-frame sheet of EVERY minute before rendering: blocked views (a big elephant between camera and hero), faces turned
  away and props in front of the camera are the most common mistakes.

## 3D-003 generation (keep for every new character)
- engine3d/cast3d_b.py: benny (rabbit), ember (fox), digby (mole) = the new standard: `hand()` with real fingers (modes via acc
  'pointR', 'fistR', 'thumbR', 'openR'), `mouth2()` (teeth row + tongue inside), coloured irises (`face_parts(..., iris=)`),
  `taper()` = ROUND CONE primitive (Cap(..., r2=...)) for snouts, ears, claws, tails - smooth, no rings.
- Owner reference images: build the character from the image (colours, proportions, signature items) in our round-cone style.
- Walk styles (actor3d): 'hop' (bunny), 'sneak', 'dash', 'scurry', 'stroll' + natural arm swing in the new builders.
- engine3d/burrow3d.py: underground kit (dirt_wall ring, roots, lanterns, armchair, table, teapot, carrot_cake, bed, bathtub,
  stove, cupboard, round_door, frame_pic, hole, dirt_spray, mound, worm_glow, tunnel, stones, fireplace, slide).
- Underground rooms: build the dirt wall as a FULL ring (0..350 deg) and set `s.cam_bounds` so the auto camera stays inside.
- `s.cam_face = True`: shot 'ang' is relative to the facing of the first actor (ang=0 = we see the face). `s.cam_face_off`
  windows for side-view sets (tunnels), with ~38 deg 3/4 views.
- Lying poses look bad (spider legs): falls end SITTING (sit=1) + dizzy; use 'fixed' cameras for jumps, slides and pile-ups.
- Helpers in ep3d003: X() expression+sound, ffall() fast fall with landing sound, dizzy() spinning head + crossed eyes + birds,
  pop_up()/sink() for a digging character.

## Collisions + lips (owner 2026-11-17, every new 3D episode)
Owner: "rabbit har chez k beech me sy gzr rha, har charactar ik dosry k beech me sy gzr rha ... takratny ki awaaz ho".
- `s.collide = True` right after `Story3D(...)`. Then **nobody passes through anybody**: `Actor3D.pose()` = `pose_raw()` +
  `Story3D.push_apart()`. Two bodies (radius = SIZE*0.8) that meet are pushed apart half each; a body that heads straight into
  another one or into a prop SIDE-STEPS around it smoothly (never pops through). Bodies more than 0.6 m apart in height
  (climbing, jumping over, hanging) are ignored.
- Register EVERY prop a character could walk into: `s.solid(x, z, r, t0=0, t1=1e9, name='table')` (round footprint). Walls of
  round rooms are handled by `cam_bounds`/paths - keep paths inside.
- Wanted contact (hug, carry, high five, a push in the story): `s.touch(t0, t1, 'benny', 'digby')` (no names = everybody).
- **Bump sound automatically:** at every collision start the audio gets `s.bump_sfx` ('bonk') unless a bonk/thump/boing is
  already within 0.25 s (`s.auto_bumps()`, called by `--render`). Add your own bigger sound for story bumps.
- `--qa` prints `BUMP t a <-> b` for every body-to-body contact (fine, but check it looks intended) and a **PROBLEM** for every
  walk INTO a solid prop - bend that path (the push-apart is a safety net, not the plan). QA also fails if `s.collide` is off.
- **Lips:** an open mouth now has an upper + lower lip (and a chin that drops with the jaw), so it reads as part of the face,
  not a red patch. 2nd-gen cast: `mouth2(..., lip=<lip colour>, skin=<muzzle colour>, hmax=...)` (Benny pale pink, Digby
  dusty brown-pink; Ember has a real jaw). 1st-gen cast (Momo, Pudding ...): put `from engine3d import cast3d; cast3d.LIPS = True`
  at the top of the story file. Every NEW character gets lips in its mouth code.

## 3D-004 additions (camel in the snow) - new template for winter / multi-location 3D episodes
- NEW cast `engine3d/cast3d_c.py`: **dune** (camel: one wobbly hump, long neck, droopy lips, lashes, knobby knees; acc 'scarf',
  'pebhat', 'icicle', 'snowcov', 'shades', 'postcardR', 'coneR', 'mugR', 'frosty' (pale cold fur), 'icecrust' (blue, frozen),
  'sweat'), **pebble** (penguin: flippers, opening beak + tongue, blue bobble hat; acc 'nohat', 'scarf', 'rodR', 'fishR', 'coneR',
  'sweat'), **bruno** (polar bear: striped ice-cream cap + apron; acc 'mugR', 'box'). `cast3d.SIT_DROP` = how far the head drops
  when sitting (camera framing + head_pos use it for these characters).
- NEW kit `engine3d/winter3d.py`: pine (pointy tiers with snow), snowbank, mountains, road, snowman (head can come off),
  igloo (glowing door), fishing_hut, ice_hole, lake (frozen), sled, lamp, string_lights (blinking), truck (ice-cream truck: door
  0..1, bump, wheels, lights, desert sign), crate_box, ice_block, dunes, palm, cactus, cart (ice-cream cart + umbrella),
  snow_puff, snowflakes, steam, footprints; skies SKY_MORNING / SKY_LAKE / SKY_AFTERNOON / SKY_DUSK / SKY_DESERT / SKY_SUNSET.
- The renderer is opaque: a character "inside" ice = back half-shell (Ell clip ((0,0,-1), 0.05)) + 'icecrust' + blue fur.
- Lessons: put most cameras as `fixed` shots in busy sets (auto close/medium shots end up behind trees, lamps, trucks);
  keep trees OUT of the strip between the camera side (+z) and the action; library sections must be >= 18 s with music_flow;
  mood names must exist in engine/audio MOODS ('calm' does not - use 'dreamy').
- Touch windows: `s.touch(t0, t1, 'dune')` with ONE name = that actor may touch anything (props included) - used for scripted
  crashes into snowbanks / pines / lamps.

## 3D-005 additions (half a mane)
- NEW cast `engine3d/cast3d_d.py`: **rocco** (lion; pose channel `mane` 1..0 = how much of the RIGHT half of the mane is left, the
  clipper sweeps top -> bottom and leaves a pink bald patch; acc 'cape', 'sunmane', 'woolmane', 'hay', 'nest', 'wet', 'crown',
  'clipperR', 'stubble', 'sweat'), **billy** (goat barber: vest + bow tie; acc 'clipperR', 'scissorsR', 'combL', 'grassmane',
  'halfbeard', 'sweat'), **kami** (chameleon; pose channel `hue` = colour index 0 green, 1 pink, 2 orange, 3 blue, 4 yellow,
  5 hut-wall tan, 6 rock grey - fractions blend through the palette = a fun colour shimmer; acc 'camera', 'halfhue', 'cam_strap'),
  **woolly** (sheep; acc 'halfshorn', 'woolballL'), **tiko** (chick; acc 'shell'). `BASE` now has `mane=1.0, hue=0.0`.
  `cast3d_d.CAM_MIN` = camera minimum distances (story3d reads it).
- NEW kit `engine3d/barber3d.py`: rock_ledge, cliff_rim, barber_hut, barber_pole (spins with t), barber_chair, mirror, poster (the
  goal picture: lion in a gold frame + sunset + crown), cape_fly, hair_tuft, sunflower (`gone=` petal indices), beehive, bee,
  fence, haystack, straw_burst, wool_puff, nest, egg (wobble + cracks), nest_tree (low branch), throne, gold_frame, tripod_cam,
  lantern, petal, flash, grass_tufts; skies SKY_CLIFF / SKY_VALLEY / SKY_MEADOW / SKY_LATE / SKY_GOLDEN.
- `s.white_flash(t, dur)` = a photo-camera flash of the whole frame.
- LESSONS: `a.place(t)` followed by `a.walk(t)` / `a.jump(t)` at the SAME time drops the place (the walk key replaces it) - start
  the walk 0.05 s later. Drive functions that follow another actor must use `pose_raw` / a raw head position (`hraw()` in
  ep3d005), never `pose()` / `head_pos()` (infinite recursion through the collision push). Auto 'close'/'medium' shots end up
  inside props in busy sets (mirror, throne, frame, tripod): use `fixed` cameras there and check a sheet of every minute.
  Watch for dead time at the end of a scene (characters walked out of a fixed shot) - cut it or fill it with story.
