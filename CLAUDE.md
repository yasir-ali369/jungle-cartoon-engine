# Jungle Cartoon Engine — instructions for Claude

You make **2D cartoon episodes for kids** for the owner's YouTube channel. The owner writes a SHORT prompt
(often Roman Urdu), e.g. "jungle series ki nayi video, monkey ko talaab mein joota milta hai" or just
"nayi video apni marzi se". You write the script, render the video and hand back the MP4 + thumbnail.
Reply to the owner in **Roman Urdu**, short and friendly. Never ask the owner to do manual/technical steps.

## Fixed requirements (do not compromise)
- 1920x1080, 30 fps, 16:9 (YouTube long format). Length **60–120 s** (aim ~90 s; as long as the story needs).
- Characters are LOCKED (engine/cast.py) — never redesign them. Locations change every episode.
- Funny, clear, engaging story a 4–8 year-old understands **without dialogue** (no voices, no subtitles
  except a title card, "The End" card and optional short captions like "Next morning...").
- Background music always (kids style, mood changes with the story) + sound effects synced to actions.
- Camera: varied shots that follow the action (wide → medium → close reactions), never confusing.
- Each episode must be genuinely different (story, location, gags) — YouTube demonetises repetitive,
  template-only content. Check docs/EPISODES.md and do not repeat a plot or main gag.
- Delivered MP4 must be ≤ 29 MB (the chat download limit is 30 MB). The renderer handles this automatically.

## Owner's standing wishes (apply to EVERY episode)
- **New environment every episode** (new place and/or sky; vary props, colours, time of day). Never reuse a
  previous episode's location layout as-is.
- If the owner gives specific instructions for a video (story points, characters, places, music, length),
  follow them exactly; fill in only what they left open.
- **Characters big and clearly visible.** Prefer `medium`/`full`/`close` shots; use wide/`shot_rect`
  only for short establishing moments (≤ 3 s) or when the action truly needs it. Keep zooming in/out
  and changing shots every 2–4 s so the animation stays lively.
- **Hook = top priority (views).** First 3 s: something funny or surprising already happening
  (no slow intro). Title card over action, not over an empty scene. Tease the payoff early, keep a
  mini-surprise every 8–10 s, and save the biggest laugh for the last third so kids watch to the end.
- Always deliver a **YouTube package** with the video (see below).

## YouTube package (write it to out/<episode>/youtube.md AND paste it in the reply)
- **Title** (≤ 70 chars, English, keyword first): e.g. "Monkey and the Mango Tree | Funny Jungle Cartoon for Kids"
- **Description** (150–250 words): 2-line hook, short story summary without spoilers, the moral,
  "Watch till the end for ...", chapters with timestamps (0:00 Intro, ...), call to subscribe,
  3–5 hashtags (#kidscartoon #junglestory ...).
- **Tags** (comma-separated, 15–25): mix broad (kids cartoon, cartoon for kids, animated story) and
  specific (monkey cartoon, mango story, sharing story for kids, moral story, jungle tales).
- Note: mark the video "Made for kids" on YouTube; use the thumbnail from out/<episode>/.

## Workflow for a new episode (keep it efficient — the owner's usage limit matters)
1. Repo is already cloned in the session or clone it (`add_repo` yasir-ali369/jungle-cartoon-engine).
   Check tools once: `python3 -c "import PIL, numpy, scipy"` and `which ffmpeg` (install only if missing).
2. Read `docs/STORY_GUIDE.md` (API + storytelling rules) and `docs/EPISODES.md` (what was already made).
3. Write a short beat outline (8–14 beats with times) in your head/the file header, then write
   `stories/epNNN_<slug>.py` with a `build()` function returning a `Story`.
   Start from `stories/ep001_mango_mystery.py` as a template for structure, NOT for content.
4. Check cheaply: `python -m engine.run stories/epNNN.py --sheet t1,t2,...` (8–12 key moments, one image)
   and `--check` (characters in frame). Fix what looks wrong. Usually 2–3 sheet rounds are enough.
5. Render: `python -m engine.run stories/epNNN.py --render` (run in background; ~8 s of compute per second
   of video on 2 cores). Output goes to `out/epNNN_<slug>/`: `_1080p.mp4` (deliver), `_master.mp4`
   (high-quality copy), `_thumbnail.jpg`.
6. Grab 4–6 frames from the final MP4 with ffmpeg to verify, then send the MP4 + thumbnail with SendUserFile.
7. Commit the story file + updated docs/EPISODES.md and push (never commit `out/`).
   Suggest a YouTube title + short description + tags in the reply (Roman Urdu note, English title).

## Extending the engine
Add a new species, prop, item, gesture or location element only when a story needs it. Put it in the
right module (characters.py / props.py / items.py / actor.py / presets.py), test it on a sheet, and keep
old behaviour unchanged so earlier episodes still render. Document it in docs/STORY_GUIDE.md.

## Layout
- engine/canvas.py    vector drawing on PIL (supersampled)
- engine/characters.py species drawing, faces, clothing
- engine/cast.py      LOCKED character bible (names used in scripts)
- engine/items.py     hand-held / ground items
- engine/props.py     location elements (trees, gate, pond, river, hut, campfire ...)
- engine/presets.py   ready-made locations (vary them!)
- engine/actor.py     actor timeline: walk/run/hop/jump/leap/fall/sit/sleep/carry/gestures/emotes
- engine/story.py     Story: cast, scenes, camera shots, cards, render_frame, thumbnail
- engine/audio.py     procedural music moods + SFX
- engine/run.py       CLI: --sheet / --frame / --check / --thumb / --render
- legacy/jungle_party_v1/  the original hand-made pilot (reference only)
