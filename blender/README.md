# Blender pipeline (high-quality 3D) - started 2026-11-24

**Goal (owner):** Jungle-Beat-level 3D quality, but with OUR OWN unique characters. Claude is the artist: characters, faces,
expressions, movement, story, camera, sound are all built by CODE (Blender Python), nothing downloaded. Funny, rapid actions,
always logical (see the main CLAUDE.md rules: 4:00-6:00 length, hook, collisions, sound for every expression/fall, etc.).

## How it runs (owner's PC renders, Claude never needs passwords)
- Owner PC (2026-11): Windows, Intel i-series, 32 GB RAM, **no graphics card** (Intel UHD 630), C: almost full ->
  everything lives on **D:\JungleZone3D** (portable Blender 5.3 extracted there: `D:\JungleZone3D\blender-5.3.0-windows-x64`).
- Claude works through the Claude desktop app link (remote-devices tools): `device_request_folder_access` for
  `D:\JungleZone3D`, `device_commit_files` to put scripts there, `device_stage_files` to read logs/frames back.
  There is no shell on the PC: the owner double-clicks a .bat (one click). If the PC changes: ask for a folder on a drive with
  >= 20 GB free, have the owner extract the Blender **portable .zip** from blender.org into it, copy this folder there.
- `1_TEST.bat`  = renders only the frames in JZ_FRAMES (3 stills, ~1 min) -> check them (stage + look) before a full render.
- `2_FULL_VIDEO.bat` = renders every frame (resumable, existing frames are skipped) and joins frames + `soundtrack.wav` into
  `JungleZone_Blender_Test.mp4` with Blender's own video editor.
- Logs: `blender_log.txt` (script) + `render_log.txt` (Blender console). NEVER let the script write render_log.txt (the .bat
  holds it open -> PermissionError).
- **Gotcha:** `device_commit_files` sends the file as it was when it was FIRST written to the outputs path; editing it in place
  afterwards may send the OLD version. Always write each new version to a NEW outputs folder (jz3d_v2, v3 ...) and verify by
  staging the file back.
- **Gotcha:** use a new frames folder (frames_v2, v3 ...) whenever the look changes - old frames would be reused (resume).

## Speed (Eevee on Intel UHD 630, 1280x720, 16-24 samples)
~13-17 s per frame (first frame ~50 s: shader compile). 30 s test = 900 frames ~3-4 h. A 4-min episode = 7200 frames
~1 day -> render overnight / in parts; consider 24 fps and 1280x720 upscaled, or a graphics card later.

## Script structure (dune_test.py)
materials (`mat()`: Principled BSDF, sheen tinted with the base colour, tiny noise bump = fur/snow grain, sss for skin),
shapes (`ball`, `tube` (tapered limb + round caps), `ring` (torus for rims/scarves), `cone`), FK rigs made of empties
(root -> body -> neck -> head -> jaw/eyes/brows/ears, hips -> knees, shoulders -> elbows -> 3-finger hands),
eyes = white + iris + pupil (on its own pivot - scale THE PIVOT, never the mesh) + emissive highlight + upper lid shell,
expressions (`EXPR` table: lid, pupil, brow, tilt, mouth) + `blink`, walk cycle, story keys, cameras that aim at the real
head position read back from the animation (`aim()`), Eevee settings, resumable frame loop, VSE join.
Blender 5.3 notes: engine 'BLENDER_EEVEE' (try 'BLENDER_EEVEE_NEXT' too), sky type 'MULTIPLE_SCATTERING'/'SINGLE_SCATTERING'
(NISHITA in old versions), `use_nodes` deprecated but works, VSE collection = `ed.strips` (old: `ed.sequences`).

## Next steps
1. finish the 30 s test (Dune the camel + Pebble the penguin in the snow), owner reviews.
2. turn the script into an engine: `blender/jz/` (cast, sets, actions, expressions, camera, story DSL) so every episode
   is one story file, like engine3d. Keep the 4-6 min rule, all CLAUDE.md rules, unique characters per episode.
