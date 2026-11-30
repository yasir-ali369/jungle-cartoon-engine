# Jungle Cartoon Engine — instructions for Claude

You make **family-friendly 2D cartoon episodes** (simple, funny, no dialogue) for the owner's YouTube channel. The owner writes a SHORT prompt
(often Roman Urdu), e.g. "jungle series ki nayi video, monkey ko talaab mein joota milta hai" or just
"nayi video apni marzi se". You write the script, render the video and hand back the MP4 + thumbnail.
Reply to the owner in **Roman Urdu**, short and friendly. Never ask the owner to do manual/technical steps.

## FORMAT: 2D or 3D? (owner's decision 2026-11-16 - read this FIRST)
Both formats live in this repo. The owner's prompt decides:
- "3D" / "3d video" / "3D wali" -> **3D** (`engine3d/`, the round clay-toy look, locked 3D cast in `engine3d/cast3d.py` +
  `engine3d/cast3d_b.py` = the 2nd generation with real fingers, teeth + tongue, irises, sharp round-cone shapes - build every NEW
  character this way; if the owner sends a reference image, model the character on it). Template for new 3D episodes: ep3d003 (multi-set: ep3d004, ep3d005; cast3d_c.py + cast3d_d.py = newest characters).
- "2D" / "2d video" / "2D wali" -> **2D** (`engine/`, everything below).
- **Nothing said -> 3D is the DEFAULT** (the owner's new main format). If the prompt is truly unclear, ask ONE short question.
- **3D workflow:** read `docs/STORY_GUIDE_3D.md`, copy the structure of `stories3d/ep3d001_just_one_nap.py`, then
  `python -m engine3d.run3d stories3d/X.py --sheet ...` / `--qa` / `--render` (resumable) and `python -m engine.publish out/X`.
  3D episodes are named `ep3dNNN_<slug>` (own numbering) and logged in the same docs (EPISODES/OPENINGS/VARIETY_LOG) with [3D].
Rules for BOTH formats: the same hook / retention / story / anti-repetition / music library / subscribe / YouTube package / publish
rules below; 4-6 min; a NEW location (and opening) every story; characters always fully in frame (face close-ups for reactions);
big clear expressions (eyes open, no endless blinking; shock = huge eyes + tiny pupils + jaw drop); a clear story told by
actions + picture thought-bubbles (the goal is always visible); rapid action where the story needs it, ~1 s reaction holds after
every gag. Log every episode in docs/EPISODES.md with its format (2D/3D).

## BLENDER PIPELINE (owner 2026-11-24 - the new high-quality 3D route, read `blender/README.md`)
**New chat for a Blender video: read `blender/ARTIST_HANDBOOK.md` (lessons + measure-first workflow, never guess) and follow `blender/README.md` -> "NEW CHAT: START HERE" (workflow, owner feedback TODO, gotchas).** Finished Blender videos stay on the owner's PC (`D:\JungleZone3D`); the owner's only job is double-clicking the .bat Claude names.
The owner wants Jungle-Beat-level 3D with OUR OWN unique characters; Claude is the artist (everything built by Blender Python
code). Rendering happens on the owner's PC (`D:\JungleZone3D`, portable Blender 5.3, no graphics card) via the desktop-app
link; the owner only double-clicks a .bat. All rules (hook, logic/collisions, sounds, music, YouTube package) apply; **length for Blender 3D videos: 4:00 min - 5:00 max (owner 2026-11-30, until the graphics-card issue is solved); SUBSCRIBE pop-up in the middle + full SUBSCRIBE end screen in every video**. Work by the PLAYBOOK in `blender/ARTIST_HANDBOOK.md` section 6 - max 2 test rounds before the full render.
Everything needed to continue on another PC/account lives in `blender/` in this repo.
**Design first (owner 2026-11-24):** every new Blender character gets a turnaround + expression sheet (`blender/design_test.py`, `0_DESIGN.bat`) checked before any story render; faces must read as a FACE (eyes must not cover the whole face). When a .bat must be run, Claude TELLS the owner which one to double-click (owner 2026-11-24: he wants to click himself) - use computer use only if he asks. 4 or 2 legs are both fine - good animation is what matters.
**QUALITY FIRST, ALWAYS (owner 2026-11-24):** render time is NOT a problem (the PC runs ~9 h a day, renders resume the next
day) - quality is the only concern. Every video must look professional (NOT clay/toy): peak detailing down to the smallest
thing (fur, eyes, mouth, hands, props, lighting, camera), unique characters with distinctive face shapes, lively acting
(expressions, overlap, anticipation), funny story, rapid action + logic. Before every full render: test stills, look at them,
fix everything. The owner can send reference images for a character's look - ask when it helps.

## QUICK START (every new chat)
1. Clone (add_repo yasir-ali369/jungle-cartoon-engine), read this file, `docs/STORY_GUIDE.md` (API + every kit),
   `docs/EPISODES.md` (plots/gags used), `docs/VARIETY_LOG.md` (music/sfx/movement of the last 8) and `docs/OPENINGS.md`.
2. If the owner asks for a story idea first: send it (Roman Urdu) with 3 title options, wait for approval, then build.
3. Write `stories/epNNN_<slug>.py` (new episodes: `s.lighting = True`, `s.music_fx = True`, `s.music_lib = 0.35`, `s.music_flow = True`, `s.soft_bass = True`, `s.eyes_open = True`,
   `s.sub_button_only = True`; opening title = `s.title_banner(t0, t1, 'Episode Title', icon=...)` - never 'Jungle Tales').
4. Sheets + `python -m engine.qa stories/epNNN_<slug>.py` until there are 0 PROBLEMS (it also runs the frame + logic check).
5. `--render` in the background (it runs `engine.preflight` first: disk, memory, a memory-leak test and GitHub storage -
   a failed pre-flight stops the render before time is wasted) -> check 4-6 frames -> `python -m engine.publish out/epNNN_<slug>` (link + storage report;
   it deletes the OLDEST videos by itself when the branch passes ~870 MB (+80 MB music branch)).
6. Write `out/<ep>/youtube.md`, run `python -m engine.qa` again (checks the package too), update EPISODES / VARIETY_LOG /
   OPENINGS, commit + push (never `out/`), reply with the link + package.

## Fixed requirements (do not compromise)
- 1920x1080, 30 fps, 16:9 (YouTube long format). **Length: 4:00 - 6:00 (owner's standing rule since 2026-11-16, replaces the old
  8-min rule):** fewer, stronger minutes - quality over length. Every story idea and every video (2D AND 3D) is between 4:00 and 6:00.
  Only if the owner explicitly asks for another length, follow that.
- Characters are LOCKED (engine/cast.py) — never redesign them unless the owner asks. Locations change every episode.
- Every action must be logical (see "Animation logic" below) — no walking on water, no passing through trees.
- Funny, clear, engaging story a 4–8 year-old understands **without dialogue** (no voices, no subtitles
  except a title card, "The End" card and optional short captions like "Next morning...").
- Background music always (kids style, mood changes with the story) + sound effects synced to actions.
  **Music must be exciting and varied (owner's wish, EP014+)** - BUT it must FLOW (owner's wish after EP023: "mood bar bar
  badal raha hai, ik flow nahi"): one music PHASE per story phase / location (~20-60 s, `s.music_flow = True` crossfades every
  change over 1.2 s, no hard cuts, softer bridges), moods that fit the action, ONE instrument palette for the whole episode.
  Write the phases as one PHASES list in build() (see ep023). Lots of SFX on top.
  **NO SINGING / NO VOICE in the music, ever** (owner: "sirf music chahiye, songs nahi"): musiclib only uses tracks whose
  measured `vocal_ratio` < 0.1 (`python -m engine.vocalcheck`); run it for every new library track.
- Camera: varied shots that follow the action (wide → medium → close reactions), never confusing.
- Each episode must be genuinely different (story, location, gags) — YouTube demonetises repetitive,
  template-only content. Check docs/EPISODES.md and do not repeat a plot or main gag.
- Delivery: the chat only takes files ≤ 30 MB. Short videos: send the ≤ 29 MB `_1080p.mp4` + thumbnail in chat.
  **Long videos (≥ 3 min): do NOT send the video in chat (owner's wish, saves usage) — send only the thumbnail
  and the download link.** Run `python -m engine.publish out/epNNN_<slug>` — it uploads the
  full-quality video to the repo's `videos` branch (≤ 95 MB per file, re-encoded automatically if bigger) and prints
  a **DOWNLOAD LINK**; give that link to the owner (he downloads it himself; he must be logged in to GitHub).
  GitHub Releases can NOT be created from Claude sessions (403) — don't try.
  **Storage check after every publish (owner's wish):** list `origin/videos` sizes (`git ls-tree -r -l origin/videos`) and tell the
  owner how much is used. Keep the videos branch under ~1 GB (GitHub's recommended repo size; hard limit 5 GB). When it gets close,
  the owner allows deleting the OLDEST episode videos (ep001-ep005 first). Deleting a file in a new commit does NOT free space -
  rebuild the branch as a fresh orphan commit with only the videos to keep and force-push `videos` (never touch `main`).
  **`engine.publish` now does this automatically** (oldest episodes first, never the newest) and prints `STORAGE:` and
  `DELETED OLD VIDEOS:` - tell the owner both. `python -m engine.publish --storage` = report only.

## Owner's standing wishes (apply to EVERY episode)
- **New environment every episode** (new place and/or sky; vary props, colours, time of day). Never reuse a
  previous episode's location layout as-is.
- If the owner gives specific instructions for a video (story points, characters, places, music, length),
  follow them exactly; fill in only what they left open.
- **Characters big and clearly visible.** Prefer `medium`/`full`/`close` shots; use wide/`shot_rect`
  only for short establishing moments (≤ 3 s) or when the action truly needs it. Keep zooming in/out
  and changing shots every 2–4 s so the animation stays lively.
- **HOOK CLARITY (owner's wish, EP018+ - "itni movement hai ke samajh nahi aata kya karna chah raha hai"):** fast is good,
  CONFUSING is not. The opening must be easy to follow and logical:
  - Shot 1 (2-3 s): show WHERE we are and WHO the main character is (one clear medium/full shot, title banner on top).
  - ONE story thread only in the first minute: one main character + one problem. Max 2 characters acting at the same time;
    everyone else just reacts. No unrelated side gags in the hook.
  - Show the GOAL as a picture by ~0:20 (poster, letter, map, label on a box) so the viewer always knows what the hero wants.
  - Every gag is a visible chain: cause -> action -> result -> reaction (hold the reaction ~1 s). No unexplained jumps,
    nobody appears out of nowhere, nothing happens off-screen.
  - Cuts every 2-3 s (not faster); the camera follows the main character, it never jumps between unrelated places.
  - A flash-forward tease is allowed only ONCE, max 3 s, clearly separated (dip to black before and after).
- **RETENTION FIRST (owner's wish, EP013+ - viewers were leaving in the first minutes):**
  - **First 30 s = non-stop action:** something big/funny is already happening in frame 1; a new action, gag, chase,
    surprise or reveal every **3–5 s**; cuts every **2–3 s** (mix close / medium / full, quick zooms) - all inside ONE clear story thread (see HOOK CLARITY); fast fun music,
    lots of SFX; ALL main characters on screen and introduced through action (no slow walking in, no empty scenes, no
    long establishing shots, no calm talking/thinking).
  - **First 60 s:** at least 12–15 distinct actions/gags, and the main goal/conflict must be clear by ~0:40.
  - Tease the biggest moment of the video inside the first 20 s (show it starting, or a quick flash of it).
  - After the first minute the story may breathe, but keep a mini-surprise every 8–10 s.
- **UNIQUE OPENING LOCATION (owner's wish, EP022+):** the FIRST scene of every video is a place viewers have never seen as an
  opening - check `docs/OPENINGS.md` (one row per episode, add yours). Later scenes may visit familiar kinds of places.
- **Scene-to-scene change (EP022+):** every new location also changes the music (new mood/lead/drums), the sound ambience and the
  way characters move. Something visibly new every 20-30 s.
- **3D HOOK (owner's wish 2026-11-16):** frame 1 = an ACTION that raises a QUESTION (e.g. the hero falls out of a tree holding
  something - why? what happens next?). The first minute = action after action, never calm. Logic always: no path through
  trees/canopies/rocks (bend the path), sleeping = eyes fully closed.
- **NOTHING PASSES THROUGH ANYTHING + BUMP SOUNDS + LIPS (owner 2026-11-17, every 3D video):** `s.collide = True`, `s.solid(...)`
  for every prop on a walk path, `s.touch(...)` only for wanted contact, `cast3d.LIPS = True`; `--qa` must show 0 PROBLEMS (walks
  into props) - see docs/STORY_GUIDE_3D.md "Collisions + lips". 2D: same rule - characters never overlap/pass through each other.
- **CHARACTER DESIGN RULES (owner 2026-11-23, every video):** (1) if the owner sends a reference image, the character must LOOK
  LIKE it (proportions, colours, signature parts) - e.g. the 3D lion Rocco follows the owner's sheet: chubby, big belly, the mane is a
  shaggy RING AROUND THE FACE + NECK (not piled on the head), small ears on top, belt, tail tuft. (2) No unnecessary extra things on
  characters - only what the design / story needs; design within what the engine renders well. (3) MOUTHS (owner 2026-11-24): open only moderately (never a huge gape); inside clearly visible: separate teeth with gaps, a clearly separate tongue, visible mouth interior. EVERY open mouth shows TEETH
  (upper + lower, separate teeth) and a clear TONGUE - never an empty dark hole (`mouth2()` in cast3d_b.py does this; new
  characters use `mouth2(..., teeth=True)`).
- **A SOUND FOR EVERY EXPRESSION AND EVERY FALL (owner 2026-11-16, every video):** each clear expression change gets its own
  sound (shock = gasp, angry = grumble, happy = the character's call, sad = aww, thinking = hmm ...) and every fall, bump, landing
  or hit gets a sound (whoosh + thump/bonk/splat). In 3D use the `X(actor, t, expr)` helper of ep3d002 (expression + voice sound
  together, per-species VOICE map).
- **End dance only when it fits the story (owner 2026-11-16)** - a relevant ending beats a forced dance.
- **Final dance max ~30 s (EP022+):** the dance party at the end stays (with the subscribe pop-up), but no character dances longer
  than 30 s there - end on the last gag/laugh, The End card, full-screen subscribe.
- **EYES BIG + OPEN, clear expressions (EP022+):** set `s.eyes_open = True` - squint/closed eyes ('happy', 'closed', 'sleepy')
  then last only ~1.4 s and dancing never squints. Use 'open', 'wide', 'heart' for most reactions, closed eyes only for a short
  laugh/blink/sleep moment. Every reaction = clear mouth + brows + emote + sound. Characters BIG and instantly recognisable.
- **TITLE BANNER (owner's wish, EP023+):** no "Jungle Tales" text anywhere (not in the video, not on the thumbnail). Use
  `s.title_banner(0.4, 4.0, 'Episode Title', icon='shark|fish|giraffe|hippo|turtle|bubble|moon|sun|star|leaf')` (slim pill at the
  top: animated icon badge + title + small JUNGLE ZONE tag). The banner covers the top 13.5 % - QA fails if a head is under it.
  Thumbnail subtitle = a short fun teaser that fits the story (e.g. 'WATCH TILL THE END!', 'HE DID WHAT?!'), not 'Jungle Tales'.
- **SUBSCRIBE POP-UP (owner's wish, EP023+):** `s.sub_button_only = True` - the two small pop-ups show only the button animation
  (breathing button, hand click, SUBSCRIBED, confetti, bell) WITHOUT a character. The 3 s full-screen end screen keeps the character.
- **Hook = top priority (views).** First 3 s: something funny or surprising already happening
  (no slow intro). Title card over action, not over an empty scene. The title is a slim banner at the very
  TOP of the frame (engine does this) — frame the opening shot so no face sits in the top ~18% of the screen;
  never let any text (title, captions, SURPRISE cards) cover a character's face. Tease the payoff early, keep a
  mini-surprise every 8–10 s, and save the biggest laugh for the last third so kids watch to the end.
- Always deliver a **YouTube package** with the video (see below).
- **Lighting v2 (owner approved, EP012+):** set `s.lighting = True` right after `Story(...)` in every new episode (body shading,
  long soft shadows away from the sun, warm sun glow / cool moonlight). Do NOT turn on `s.depth_blur` (slow renders).
- **SUBSCRIBE in EVERY video (owner's wish, updated again before EP013) - THREE times:**
  1) **Middle of the video** (around the halfway point, e.g. ~2:30 of 5:00): `s.subscribe(t, '<main character>')` - small funny
     pop-up from the bottom (6.6 s, bottom-right; character waves, hand clicks SUBSCRIBE -> SUBSCRIBED, bell rings). Pick a calm
     moment so it never covers a face or important action.
  2) **During the final dance party / ending:** the same small pop-up again, `s.subscribe(t, ...)`, while everybody dances.
  3) **Very end:** after "The End" (~5.5 s), `s.subscribe_full(t, ...)` = 3 s FULL-SCREEN subscribe animation; the video ends there.
- **Videos (4-6 min) must stay engaging the whole time:** 35–60 beats; 2–5 locations (fewer, clearer); a new mini-goal, twist, gag or
  new place every 20–30 s; a running gag that pays off at the end; rising stakes; biggest laugh
  in the last quarter; never let the same shot/action run longer than ~5 s. Tell the story visually
  (actions, faces, props — no dialogue needed).
- **Characters:** the main cast (Rabbit, Monkey, ...) stays the same design forever. New supporting characters
  ARE welcome (any species — add them in characters.py/cast.py, then they're locked too). Every character must
  be BIG on screen, instantly recognisable as its animal, and very expressive (big eyes, clear mouth shapes,
  gestures + emotes + sound together).
- **Rotate the supporting cast (owner's rule, monetisation):** do NOT put the same sidekicks in every episode. Check the
  "Main plot"/cast of the last 2 episodes in docs/EPISODES.md: if e.g. Rabbit/Monkey supported last time, pick OTHER characters
  (existing cast or new ones) this time; they may come back in a later episode. Every video must feel unique, not template content.
- **Environments must be unique in EVERY video** — never repeat a location layout. Mix and invent:
  jungle with log cabins in the background, mountains (snowy/green/rocky) with pine forests, river valleys with
  bridges, waterfalls, sugarcane (gannah) fields, bamboo groves, lily ponds, mud clearings, beaches, villages,
  carrot/vegetable gardens, campfires at night, sunset/night/day skies… Change sky, ground, props, colours and
  time of day. MIX several kinds of places in one episode and never reuse an earlier episode's mix. If a needed place doesn't exist, add the element to engine/props.py (see STORY_GUIDE §4).

- **REAL MUSIC LIBRARY (owner's wish, EP023+):** set `s.music_lib = 0.35` - about a third of the long (>= 18 s) music phases play real
  free tracks from the YouTube Audio Library ("attribution not required", downloaded from the Jungle Zone Studio, stored on the
  repo's `music` branch, fetched automatically into `music_cache/`), the rest stays procedural. The engine matches the
  category to the mood (happy/silly/funky/party/adventure/heroic/chase/sneaky/calm), starts on a beat in a loud part, jumps to
  other parts in long sections, matches loudness and ducks under SFX. Max 8 tracks per episode, each at most twice, none from
  the last 3 episodes (`docs/MUSIC_LOG.md`, written by `--render`). Force with `s.music(t, mood, lib=True|'Title'|False)`.
  **Soft cartoon sound (owner's wish):** no heavy bass, no extreme club/party music - set `s.soft_bass = True`; club-style
  tracks are marked `skip` in library.json; the music must fit the scene (party scenes = cheerful/silly, not club).
  Only INSTRUMENTAL, kid-friendly tracks (vocal_ratio < 0.1, engine/vocalcheck.py; genres Children's / Classical / Cinematic) -
  33 tracks now (library v2 - every track with singing or club bass was deleted). New tracks: same checks before adding.
  `python -m engine.musiclib` lists the library; new tracks: download (Studio > Audio library, filter "Attribution not
  required"), add to the `music` branch + a row in library.json (see engine/musiclib.py / STORY_GUIDE §27).

## ANTI-REPETITION RULES (owner's wish, EP017+) — music, sound, animation, gags
Nothing should feel the same from video to video. **Look-back window = the last 8 episodes** (see `docs/VARIETY_LOG.md`).
If something was used in one of the last 8 episodes, do NOT use it again now. Only if a story REALLY needs it, use it
rarely (1–2 times, short), in a new variation, and never as a running gag.
- **Music variety (owner's wish, EP022+ - "mazedaar variation"):** set `s.music_fx = True`: every music change gets a short
  musical bridge (tom fill + crash for action, snare roll + bell, harp glissando for calm, pizzicato hits for sneaky) and every
  section longer than 22 s EVOLVES (second half = new melody + brass stabs + a key lift). Give each episode at least one NEW
  lead or drum pattern in engine/audio.py so its palette is new, and mix moods per situation.
- **Music:** a "track" = mood + lead instrument + drums + key. Never reuse a track from the last 8 episodes. Use the
  variation options of `s.music(t, mood, lead=..., drums=..., bass=..., scale=..., key=+N, bpm=+N)` so every section is a
  fresh combination. Give every episode its own **sound palette** that fits the place (e.g. beach = steel + pluck + slap bass,
  desert = flute + toms, city = brass + funk, forest = marimba + bossa) and different from the last 8. A plain mood that
  appears in 5+ of the last 8 episodes (right now `happy`, `adventure`) may only be used WITH a variation. Inside one
  episode the same track may play at most 2 times. Change the music with every new story phase (20–60 s, crossfaded - music_flow).
- **Sound effects = the world you see:** every location gets its own ambience + action sounds — water: waves/splash/bubbles;
  traffic/bridge: car horns, brakes, engine; beach: seagulls, surf; forest: birds, wind rustle; night: crickets; city: bells,
  crowd. Every visible action gets a matching sound. The SIGNATURE gag sound of an episode (e.g. sneeze, snore, whistle) must
  not be the signature sound of any of the last 8 episodes. Add missing sounds to engine/audio.py (keep old ones unchanged).
- **Animation style follows the situation + the animal:** don't let characters move the same way in every video or every
  scene. Mix: sprint with flailing arms, tiptoe/sneak, skid-stop, zig-zag panic run, waddle, skip, crawl, swim, slide, climb,
  swing, ride (board/cart/animal), dive; birds fly, glide, circle, dive-bomb, hop-walk with head bobbing. **Plain `run` max
  ~8 times per episode** (EP009–016 used 8–38!). Never the same movement twice in a row for one character. If a needed
  movement doesn't exist, add it in engine/actor.py (test on a sheet).
- **Gags, actions, shots:** no main gag, running gag or ending type from the last 8 episodes (check EPISODES.md "Main gags").
  Vary the camera too (new angles, tracking shots, whip-pans) — no copy-pasted shot patterns.
- **After every episode** append one row to `docs/VARIETY_LOG.md` (palette, tracks, signature SFX, movement styles, running gag).

## YouTube package (write it to out/<episode>/youtube.md AND paste it in the reply)
**How to paste it in the chat (owner's wish):** every part in its OWN code block so it can be copied with one
click — 1) Title, 2) Description, 3) Tags (comma-separated), 4) Hashtags — each under a short bold label,
plus the download link and the upload notes. Nothing else inside the boxes.
The channel (Jungle Zone) is set to **"Not made for kids"** on YouTube.
- **NEVER use these words anywhere in title, description, tags or hashtags:** kid, kids, kid's, children,
  child, toddler, baby, preschool, nursery, "for kids", "made for kids". Use general/family-neutral words instead
  (cartoon, funny cartoon, animation, animated short, cartoon story, comedy cartoon, family cartoon).
- **ENGLISH ONLY, US AUDIENCE (owner's rule, EP015+):** the viewers are mostly in the USA. Never use Urdu/Hindi words (episode
  names like "Badal Wala Bandar", Roman Urdu names as keywords) in the title, description, tags, hashtags, thumbnail text, title
  card or end card. Episode names, thumbnail subtitles and on-screen titles are English. Pick keywords that rank in US YouTube
  search (US autocomplete phrases, US spelling). Character names may appear in the story, but never as the SEO keywords.
- **Title** (≤ 70 chars, English): **NEVER generic** (owner's wish — "Lion vs Turtle: The Great Jungle Race" style
  titles are too plain). The title must make people curious and NEED to click: a question, a mystery, a surprising
  moment or an unfinished situation from the video — but never a lie (it must really happen in the video).
  Formulas that work: question ("Why Did the Turtle Turn Back When He Was Winning? 🐢"), shock/twist
  ("The Lion Fell Into the River… and Only the Turtle Could Save Him!"), challenge ("Can a Slow Turtle Beat
  the Fastest Lion?"), unexpected ending ("He Was About to Win… Then He Did THIS"). Put the main search keyword
  in too (character + "cartoon") — e.g. "… | Funny Lion Cartoon". **Always give the owner 3 title options**
  (owner's wish, every video AND every story idea) — each in its own code block, best one first. Use 1 emoji max. Do the same for the thumbnail text (short question/teaser, 2–4 words, e.g. "WHO WINS?!").
- **Keywords = what people actually type in YouTube search** (YouTube autocomplete style): main character +
  "cartoon" ("rabbit cartoon", "bunny cartoon", "funny rabbit"), story object ("carrot cartoon"),
  format ("funny cartoon", "cartoon video", "animated short film", "comedy animation", "2d animation",
  "cartoon story", "jungle cartoon", "animal cartoon", "no dialogue cartoon"). Put the 2–3 strongest
  keywords in the title, the first 2 lines of the description, and the first tags.
- **Description** (180–300 words): first 2 lines = hook containing the main keywords (shown in search),
  short story summary without spoilers, the moral/lesson, "Watch till the end for ...",
  chapters with timestamps (0:00 ...) using keyword-rich chapter names, call to subscribe/like/comment
  (ask a question to drive comments, e.g. "Would YOU share your carrot? Comment below!"),
  hashtags at the end.
- **HASHTAGS (owner's rule, EP022+): exactly 5, in this order: `#animation #cartoonstory` + 3 relevant to the video**
  (e.g. `#animation #cartoonstory #hippocartoon #underthesea #funnycartoon`) - the same 5 at the end of the description and in
  the Hashtags box.
- **Tags** (comma-separated, 20–30, ≤ 500 chars total): main keyword first, then variations, story-specific,
  character names, broad (cartoon, animation, funny cartoon, animated story), channel name.
- Upload notes: audience **"No, it's not made for kids"**; use the thumbnail from out/<episode>/.

**Spelling (owner's wish):** before pasting the package ALWAYS run `python -m engine.spellcheck out/<episode>/youtube.md` and fix
every real typo (names go into OK_WORDS in engine/spellcheck.py). Re-read titles/tags yourself too.

## Animation logic (common sense — check EVERY episode)
Viewers notice small mistakes. Before rendering, make sure every action is physically believable:
- **Water:** nobody walks/stands on water. Cross only by a bridge, stepping stones or lily pads
  (`pond(..., pads=[(x, D), ...])` and hop exactly onto them), or show it on purpose: splash + `mode(...,'swim')`
  + wet reaction (shiver). Rivers and ponds must visibly move (`river(flow=...)`, |flow| ≥ 0.6, the engine
  enforces it). Floating things use `s.float_item` and drift WITH the current direction.
- **Solid objects:** characters/items never pass through trees, rocks, stumps, huts, tables — walk around them
  (different D) or climb/jump over them. Nothing appears or disappears without a reason (no popping in/out
  in the middle of a shot — enter from the frame edge or from behind something, leave the same way).
- **Scenery placement:** no trees, poles, lights or huts standing in a river/pond; extras stand on land.
- **Cause → effect:** a fall in mud/water → splash + getting up + shaking off; a bump → sound + reaction;
  things that are carried stay in the hand until they are put down/given; sizes stay consistent
  (a big item stays big, a small one small); characters look at what they react to.
- **Continuity across cuts:** positions, held items, time of day and wet/dry state carry over between shots.
- Run `python -m engine.run stories/epNNN.py --check` — it now also prints **LOGIC PROBLEMS** (standing on water,
  going through solid objects, scenery in water). Fix every one before `--render` (use `ok_water` windows or
  `mode('swim')` only when the water contact is intentional). Also look at the sheet for anything illogical.

## Workflow for a new episode (keep it efficient — the owner's usage limit matters)
1. Repo is already cloned in the session or clone it (`add_repo` yasir-ali369/jungle-cartoon-engine).
   Check tools once: `python3 -c "import PIL, numpy, scipy"` and `which ffmpeg` (install only if missing).
2. Read `docs/STORY_GUIDE.md` (API + storytelling rules) and `docs/EPISODES.md` (what was already made).
3. Write a short beat outline (8–14 beats with times) in your head/the file header, then write
   `stories/epNNN_<slug>.py` with a `build()` function returning a `Story`.
   Start from `stories/ep001_mango_tree.py` as a template for structure, NOT for content.
4. Check cheaply: `python -m engine.run stories/epNNN.py --sheet t1,t2,...` (8–12 key moments, one image)
   and `--check` (characters in frame). Fix what looks wrong. Usually 2–3 sheet rounds are enough.
5. Render: `python -m engine.run stories/epNNN.py --render` (run in background; ~8 s of compute per second
   of video on 2 cores). Output goes to `out/epNNN_<slug>/`: `_1080p.mp4` (deliver), `_master.mp4`
   (high-quality copy), `_thumbnail.jpg`.
6. Grab 4–6 frames from the final MP4 with ffmpeg to verify, then send the MP4 + thumbnail with SendUserFile.
7. Run the spell check on youtube.md. Commit the story file + updated docs/EPISODES.md and push (never commit `out/`).
   Paste the full YouTube package in the reply (Roman Urdu note, English title/description/tags) —
   no "kids" words (see YouTube package rules).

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
- engine/preflight.py disk / memory / leak test / storage check, run automatically before every render
- engine/qa.py        ONE quality check (story rules + logic + framing + YouTube package) - run before render and delivery
- engine/publish.py   upload to the `videos` branch + automatic storage cleanup
- engine/musiclib.py  real music library (YouTube Audio Library tracks on the `music` branch) mixed into the soundtrack
- engine/vocalcheck.py measures singing/voice in audio (vocal-separation model) - no vocals allowed in the music
- kits (each episode kit lives in its own module, imported at the end of props.py / characters.py / items.py):
  tinyworld + tinychars (EP019), hideworld (EP020), seaworld + seachars (EP021), reefworld + reefchars (EP022),
  antworld + antchars (EP023), towerworld + towerchars (EP024), santaworld + santachars (EP025), partyworld (EP026), stripeworld + tigerchars (EP027), birdworld + birdchars (EP028). New kits go in a new module the same way.
- docs/OPENINGS.md    opening location of every episode (must be new each time)
- legacy/jungle_party_v1/  the original hand-made pilot (reference only)
