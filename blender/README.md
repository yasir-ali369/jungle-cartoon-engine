# Blender pipeline (high-quality 3D) - started 2026-11-24

## >>> NEW CHAT: START HERE <<<
The owner (Roman Urdu, non-technical) opens a new chat (any Claude account), gives this repo link and asks for a story idea
or a new Blender video. You must already know everything - do this:
1. Read the root `CLAUDE.md`, this file and **`ARTIST_HANDBOOK.md` completely** (Blender knowledge, quality bar, every
   lesson learned, the PLAYBOOK in section 6, the measure-first workflow). Never repeat a listed mistake.
2. **Standing rules for every Blender video (owner 2026-11-30):**
   - **Length 4:00 min - 5:00 max** while renders run on the owner's PC without a graphics card (until the GPU issue is
     solved). Never longer.
   - **SUBSCRIBE in every video:** a small SUBSCRIBE + LIKE pop-up in the MIDDLE and the full SUBSCRIBE end screen after
     "The End" (see TEXTS in `parts/ep_oasis.py`).
   - Max 2 test rounds before the full render: `1_PREVIEW.bat` (QA + whole-film preview) -> `1_TEST.bat` (stills).
3. Story idea first (Roman Urdu, 3 English title options) -> wait for approval -> build.
4. **Cast** (approved / designed characters - reuse them, or design new ones FIRST with `0_DESIGN.bat`):
   | Character | Builder | Status |
   |---|---|---|
   | Dune the Bactrian camel (4 legs, fluffy, 2 humps) | `parts/core.py` build_dune | approved, used in EP1 Oasis |
   | Pebble the penguin (sleek, big eyes) | `parts/core.py` build_pebble | approved, used in EP1 Oasis |
   | Leo the lion (owner's lion reference: chubby, big belly, mane ring, belt, tail tuft) | `parts/cast_fables.py` build_leo | design sheet v1 (fables) - check / owner OK |
   | Pip the mouse (tiny, big ears, buck teeth, whiskers) | `parts/cast_fables.py` build_pip | design sheet v1 (fables) - check / owner OK |
   | Momo the monkey (long arms, heart face mask, curly tail) | `parts/cast_common.py` build_momo | design sheet v1 (cast) - check |
   | Benny the rabbit (off-white, long ears, buck teeth) | `parts/cast_common.py` build_benny | design sheet v1 (cast) - check |
   | Gappu the elephant (big ear flaps, curling trunk, small tusks) | `parts/cast_common.py` build_gappu | design sheet v1 (cast) - check |
   | Tiko the turtle (plated shell, plastron, bulgy eyes) | `parts/cast_common.py` build_tiko | design sheet v1 (cast) - check |
   | Rusty the fox (pointed ears, bushy white-tip tail, dark socks) | `parts/cast_common.py` build_rusty | design sheet v1 (cast) - check |
   All new characters (owner 2026-12-04): FUNNY style, stand on 2 legs, 2 arms used as hands with fingers. Shapes
   (joints/bones): `jz_shapes.py` (`toon()` = the generic funny biped). Shared face kit in cast_common: `toon_eyes`,
   `toon_mouth` (separate teeth / buck teeth / fangs + tongue + jaw), `toon_limbs` (fingers + toes).
   Design sheets: `python3 blender/build.py cast` -> `design_cast_render.py` -> PC `design_test.py` -> `0_DESIGN.bat`.
   Plan: famous fables (The Lion and the Mouse first).
5. Code = parts, assembled by `python3 blender/build.py <key>` (see build.py): an episode = `core.py` + `life.py` + world kit
   + `fx_props.py` + `ep_<name>.py` + `tail.py` -> deploy as `D:\JungleZone3D\dune_test.py`; a design sheet =
   `core.py` + cast part + `design_tail.py` -> deploy as `D:\JungleZone3D\design_test.py` (+ `jz_shapes.py`).
   Soundtrack: `sound_<ep>.py` in the container (engine/audio.py + musiclib, ~50 % library tracks) -> mp3 on the PC.
6. Put files on the owner's PC: write each file to a NEW outputs folder, `device_commit_files` (force) to
   `D:\JungleZone3D\...`, then stage it back and `cmp` it (verify!).
7. Owner clicks the bats himself (tell him which one): `0_DESIGN.bat` (design sheets), `1_PREVIEW.bat`, `1_TEST.bat`,
   `2_FULL_VIDEO.bat` (resumable over days), `9_CLEANUP.bat` (deletes old test folders after asking),
   `1_SPEEDTEST.bat` (JZ_MODE=BENCH), `3_FARM_FILE.bat` (one packed .blend for the SheepIt render farm - the owner's PC stays free),
   `4_JOIN_VIDEO.bat` (farm frames + soundtrack + texts -> mp4). GitHub Actions must NOT be used for rendering (ToS).
   **Videos stay on the owner's PC** in `D:\JungleZone3D`. Check the finished mp4 (ffprobe, frames, audio), then report +
   YouTube package.
8. Keep README + handbook + scripts updated on GitHub after every step (commit + push `blender/`), never commit renders.

## Owner's feedback on the first test (2026-11-25) = TODO for the next video
- Background/environment needs much more detail (trees were identical toy cones; ground, light, sky need real richness:
  varied trees with needles/branches, snow sparkle, depth/haze, props, nicer lighting).
- Characters: **sharper, clearer expressions**, **rapid, detailed movement** (anticipation, overlap, squash/stretch, quick
  poses), **touch/contact** (characters really touch things/each other - hands/flippers/feet make contact, no floating),
  **sound for everything** (every touch, step, expression, fall).
- My own notes from the render: penguin belly-slide shot camera angle was bad (penguin read as a black ball); the snow clump
  on the humps was not visible; wide two-shots too far (characters small) and some shots cut the camel's legs; the scarf
  still looked like a thick pink tube (make a real knitted scarf: flat band + fringe + knit normal map).
- Mouths (owner rule): open only moderately; separate teeth with gaps + a separate tongue, interior clearly visible.
- Faces must read as a face (penguin: real round head, eyes not covering the whole face).

## Music library on the PC (owner 2026-11-25)
All 33 YouTube-Audio-Library tracks (no vocals) + library.json are also in `D:\JungleZone3D\music_library` (master copy = the
repo's `music` branch). Soundtracks are built in the container (`blender/sound_<ep>.py`, engine/audio.py + engine/musiclib.py)
and copied to the PC as an mp3 (EP_SOUND). Owner felt the procedural music sounds alike between videos -> give library tracks
a bigger share (about half of the phases) and pick tracks that fit each scene; add new library tracks when possible.

## PC + speed
- Owner PC: Windows, 32 GB RAM, **no graphics card** (Intel UHD 630), C: nearly full -> everything in **D:\JungleZone3D**
  (portable Blender 5.3: `D:\JungleZone3D\blender-5.3.0-windows-x64`). The PC runs ~9 h/day; renders resume next day.
- EP1 oasis (full desert world + fur): ~30-40 s/frame, scene build ~8 min. Eevee 1280x720, 32 samples, full fur: ~28-38 s/frame (first frame ~50 s). 30 s test = 900 frames = ~8 h.
  A 5-min episode = 9000 frames = ~3.5 days on this PC. Time is OK for the owner ("quality first"), but plan for it:
  render in parts, check stills first.
- Faster options prepared (not active yet):
  - `remote/` = friend's PC (RTX 3060 12 GB): R1_SETUP.bat once, then R3_AUTO.bat polls `remote/job.txt` (bump JOBID) and
    uploads results to branch `renders`. Owner said 2026-11-25: not now (friend's work), maybe later.
  - `kaggle/jz_render.ipynb` = free Kaggle GPU (T4, ~30 GPU-h/week): owner's Kaggle account exists, secret GITHUB_TOKEN is set,
    but phone verification/GPU queue (position ~269) blocked the first try. Untested.

## Bats (on the PC, copies in this folder)
- `0_DESIGN.bat` -> `design_test.py` = character turnaround + expression sheet (folder design_vNN).
- `1_PREVIEW.bat` -> JZ_MODE=PREVIEW: `qa_<ver>.txt` (measured problems) + `preview_<ver>.mp4` (whole film, low-res). Always first.
- `1_TEST.bat`  -> `dune_test.py` with JZ_FRAMES = only a few test frames.
- `2_FULL_VIDEO.bat` -> `dune_test.py` = all frames (resumable) + join -> `JungleZone_Blender_Test.mp4` (JZ_NAME env renames).
- Logs: `blender_log.txt` (script) + `render_log.txt` (console, held open by the .bat - the script must never write it).
- Never tell the owner to open the mp4 before the window shows DONE (the join takes ~2 min; closing it = broken mp4).

## Gotchas (learned the hard way)
- `device_commit_files` may send an OLD copy if a file was edited in place in the outputs folder -> new outputs folder per
  version + stage back + diff.
- New frames folder (`FR = .../frames_vNN`) whenever the look changes - otherwise old frames are reused by the resume.
- **Fur length:** Blender hair length = 4 x |normal_factor * n + object_align_factor| (hair_length is just 4 x normal_factor).
  `add_fur()` keeps the comb inside the same length budget. Fur only on objects with scale 1 (`fur_ball()` applies scale);
  per-area length/density via vertex groups (`Rig.paint`). v7/v8 got 2-3 m hair ("potla") from a big comb factor.
- Parts attached to bones: call `view_layer.update()` before reading a new object's matrix_world (stale matrices).
- Skin-modifier bodies: loose joints make blobs -> only joints with skin edges are used; the end of a skin chain shrinks a lot
  (penguin head) -> add a real head ball.
- Eyes: scale the PIVOT, never the mesh. Expressions = `EXPR` table (lid, pupil, brow, tilt, mouth) + blink/look.
- NO world volume (EEVEE 4.2+ world volumes block the whole sky + sun -> black frames). Never key the scale of a
  ball mesh directly (it replaces its shape size) - use pv_ball() and key the pivot.
- Blender 5.3: engine 'BLENDER_EEVEE'; video output needs `image_settings.media_type = 'VIDEO'` before 'FFMPEG';
  VSE strips = `ed.strips`; Vulkan is the default GPU backend; `use_nodes` deprecated but works.
- Optional env: JZ_HQ=1 (1920x1080, 64 samples), JZ_ENGINE=CYCLES (GPU path tracing), JZ_NAME (mp4 name). JPG previews of
  test frames go to `<out>/preview/`.

## Files
- `jz_shapes.py` = pure shape data (joints/bones/fur maps) of the cast; `preview_shapes.py` checks proportions without Blender.
- `design_test.py` = shared builders (materials, Rig, Face, fur) + turnaround/expression sheet.
- `dune_test.py` = the 30 s test video (world, cast, story animation, cameras, render loop, join) - template for episodes.
- `dune_test_soundtrack.wav` = its soundtrack (beats: walk in 0-3.4, icicle 4.3-7.4, slide 7-9.9, BONK 9.9, laugh 11.4,
  scarf 15-16.8, cheer 18, laugh 20.4, sneeze 22.8-23.65, snow 24.3-25.2, laugh 26-30).

## Story idea proposed to the owner (2026-11-25, waiting for approval)
"Pebble's melting surprise" (~5:00, Dune + Pebble): NEW opening = date-palm desert OASIS. Hook: a small penguin hot-air balloon
crashes into a date palm, Pebble tumbles frond to frond with a blue cooler, BOINGs off sleeping Dune's hump, SPLASH into the pond.
Goal picture: ice CAKE "For my best friend" + a thermometer on the lid that keeps reddening (ticking clock) + "sunset party" card.
Cooling attempts (running gag: the palm shade keeps sliding away), hot pond toe-test, fanning sand into faces, mirage iceberg
dive into hot sand. Journey: map "COOL CAVE", palm-leaf sled down a giant dune, sandstorm (Dune shields Pebble = touch),
tumbleweed chase. Canyon cave (glowing crystals, tiny waterfall), sunset reveal "Happy Birthday Dune", biggest laugh: Dune blows
the candles so hard the frosting splats onto Pebble; starry night end. Titles: "Why Is a Penguin Falling From the Sky Over the
Desert?" / "He Flew Across the Desert to Save ONE Cake... | Funny Camel Cartoon" / "Can a Penguin Keep Ice Cold in the Desert?".
Thumbnail: WILL IT MELT?! Detail plan: real palm fronds with leaflets + date clusters, moving pond water, sand ripples, heat haze,
crystal cave, light cycle sunrise -> noon -> golden -> night. Render estimate told: 9000 frames x 40-60 s = 100-150 h on the owner's PC.

## Next steps
1. Story for the first real episode (4-6 min) -> owner approval.
2. Upgrade the world kit (rich trees/ground/sky/props) and the acting toolkit (fast pose-to-pose actions, contact/touch,
   sharper expressions, sound per touch) - test with stills.
3. Turn the scripts into a small engine `blender/jz/` (cast, sets, actions, camera, story) so every episode is one story file.
