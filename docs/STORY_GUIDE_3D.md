# 3D STORY GUIDE (engine3d) - the round clay-toy 3D format (owner's main format since 2026-11-16)

Pure numpy renderer (no Blender in the sessions): smooth ellipsoids + capsules, warm sun, soft analytic shadows, sphere AO,
blinn spec, rim light, sky gradient + distance fog. ~1.3 s per 1440x810 frame (upscaled to 1080p) -> a 4 min video renders in
~80 min with 2 workers. Render runs resumable (existing frames are skipped), so a stopped render just continues.

## Files
- engine3d/render.py   renderer (Ell(c, M, col, spec, clip, emit), Cap(a, b, r, col), Camera(pos, look, fov=HORIZONTAL fov))
- engine3d/cast3d.py   LOCKED 3D cast: pudding (hippo), hopper (frog), zuzu (bird). New characters = new builder + BUILDERS/HEAD/SIZE.
- engine3d/actor3d.py  Actor3D timeline (see docstring): place/walk(style walk|waddle|tiptoe|run|stomp)/jump/rise/face/drive,
                       expr presets (neutral happy grin shock scared angry grumpy sad sleepy asleep yawn sneaky determined laugh
                       relieved strain love proud worried), arms presets (down up out wave shh point_up point push hips hold_front
                       stretch cheer cover_eyes facepalm thumbs offer), squash/shake/laugh/talk/osc_add, set(**channels), hide.
                       Blinks are automatic (no endless closed eyes). Accessories: set(t, acc=('leaves'|'lily'|'dirt'|'leaf',)).
- engine3d/world3d.py  tree, bush, rock, flowers, hills, far_trees, pond(+pads), ripples, splash, droplets, leaf, mango, Hammock.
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
