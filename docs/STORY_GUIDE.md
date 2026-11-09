# Story Guide — how to write an episode

An episode is a Python file in `stories/` with a `build()` that returns a `Story`.
Everything is on ONE absolute clock in seconds. Use `stories/ep001_mango_tree.py` as the structural example.

## 1. Storytelling rules (kids 4–8, no dialogue)
- **Hook in the first 3 s**: open on funny/surprising action already happening, title card on top of it.
  Tease the payoff early; mini-surprise every 8–10 s; biggest laugh in the last third.
- Classic shape: *want → try → fail (funny) → problem gets worse → turning point → teamwork/kindness → happy payoff → dance/celebration → The End + short moral*.
- A funny beat every ~8–10 s (slip, bonk, tongue-out, surprise, chase, over-eating, wrong-way, sneeze...).
- Every emotion must be **visible**: expression + gesture + emote icon + sound effect together.
  Example "idea": `expr(mouth='grin', eyes='wide', brows='up')` + `emote('idea')` + `sfx('ding')`.
- Cause → effect must be on screen (show the mango falling, THEN the bonk, THEN the stars).
- Hold reactions ~1 s so kids can read them. Keep actions short and big.
- Kind, safe themes: friendship, sharing, honesty, helping, trying again. No scary/violent/distress-bait
  scenes (YouTube demonetises "animal in distress" content).
- 60–120 s. ~90 s is the sweet spot: 10–14 beats.
- New location each episode (or two locations with a time-skip caption). Vary sky: day / sunset / night.

## 2. Camera rules
- Camera is always on the front side (no flips). Left stays left.
- Characters must be BIG and clear: default to `full`/`medium`, `close` for reactions; wide/`shot_rect` only
  briefly (≤ 3 s) for establishing or when the action needs the space.
- Cut (move=0) on reactions; smooth moves (move=0.5–1.2) when following travel.
- Change shot every 2–5 s. Frame the character who is acting AND the one reacting when the joke needs both.
- When a character is high up (tree) or something falls, use `shot_rect` that includes ground (h0=-1.0) and the top.
- Run `--check` — it lists moments when a character named in the current shot is outside the frame.

## 3. API
```python
from engine import *
s = Story('Title', duration=90.0, seed=12)          # seed changes the music melodies
loc = mango_grove(s, t0=0.0, sky='day')              # or build: loc = s.location(t0, name=, sky=, ground=, seed=)
loc.add('palm', x=-5, D=10)                          # elements: see list below
M = s.add('monkey', x=-6, D=7, turn=1)               # LOCKED cast names: see engine/cast.py
E = s.extra('elephant', 3, 12, style='dance')        # background crowd (any species), style dance|clap|sway|sit|watch
```
World units are metres. `x` left/right, `D` depth (bigger = further, keep >= 2.5 for characters, ~5–10 is typical),
`h` height. Characters face camera by default; `turn` -1 left … +1 right.

### Movement
`walk(t0,t1,*pts)`, `run`, `tiptoe`, `slide` (no steps), `hop(t0,t1,*pts,height=)`, `jump(t,height,dur)`,
`leap(t0,t1,to,height)` (arc), `rise(t0,t1,h0,h1)` (absolute height), `climb(t0,t1,h0,h1)` (back view),
`teleport(t,x,D)` (only across a cut/dip), `carried_by(t0,t1,carrier)` + carrier `gesture(...,'carry')`, `hide(t0,t1)`.

### Face / attention
`expr(t, mouth=, brows=, eyes=, look=(dx,dy))` — step keys (stay until the next expr).
- mouth: smile grin laugh smirk frown flat o wow talk cry tongue innocent chew wavy
- brows: neutral up angry sad flat sly
- eyes: open happy wide closed angry sleepy cry dizzy heart
`look_at(t0,t1,target)` (actor name or (x,D[,h])), `face(t, turn, back=False, lock=False)`.

### Actions (modes)
`dance(t0,t1,style)` style: bounce twist arms hop robot spin · `talk` (silent talking) · `laugh` · `cry` ·
`shiver` · `sit` · `sleep` (+zzz) · `spin(t0,t1,turns)` · `shake_head` · `nod` · `fall(t,dur)` (slip + dizzy) ·
`mode(t0,t1,'tremble'|'float'|'carried')`.

### Gestures (arms) — `gesture(t0, t1, name, **kw)`
wave wave_both point(at=name|(x,D,h)|'left'|'right'|'up'|'down'|'back') clap cheer arms_up shrug hips think
scratch facepalm cover_eyes cover_mouth offer reach(at=...) pocket carry hug stop tummy eat drum flap
brush_shoulders push hold_up lift pat come_here thumbs_up. Option `hand='L'|'R'` (screen side).

### Items, emotes, props
`hold(t0,t1,item,hand)` items: apple mango coconut ball balloon gift cake flower stick basket basket_fruit book map
umbrella honey fish bucket drum ice_cream lollipop wand crown letter juice watermelon leaf magnifier trumpet kite
shell egg banana card clipboard stamp.
`emote(t0,t1,kind)`: ! ? heart idea zzz sweat anger notes stars sparkle.
`squash(t,amount,dur)`. World items: `s.prop(kind,t0,t1,x,D,h)`, `s.drop(kind,t0,t1,frm,to,arc=0,stay=)`,
`s.spin_drop(...,turns=,rot0=)` (drop that spins), `s.roll(kind,t0,t1,[(x,D),...],scale=,radius=,tumble=(half_len,half_thick),bounce=,stay=)`
(rolls/tumbles along the ground; rotation continues from the last roll/spin_drop of that kind and snaps to lying flat),
`s.float_item(kind,t0,t1,frm,to,h=,bob=,rock=)` (drifts on water). Mode `mode(t0,t1,'pull',side=±1)` = tug something.
Items added: dust (puff behind fast runners), carrot, big_carrot, carrot_half, carrot_top (giant carrot still in the ground), splash (water drops),
big_magnifier, banana_basket, banana_bunch, peel, corn, banana_cake (var 0 candle lit / 1 blown out / 2 dented), cream.
`s.on_actor(kind,t0,t1,actor,dh=,dx=,scale=)` sticks an item to a character (cream on the face, swim splashes).
Thumbnail: `s.thumbnail(t,'TITLE','sub',rect=(x0,x1,D,h0,h1),faces={'monkey':dict(mouth='wow',eyes='wide')})` gives the
thumbnail its own tight camera and thumbnail-only expressions (big shocked faces sell clicks).

### Camera
`s.shot(t, on=[names], size='close|medium|full|wide|xwide', move=secs, dx=, dy=, zoom=)` — tracks the actors.
`s.shot_rect(t, x0, x1, D, h0, h1, move=)` — frame a world box. `s.shot_fixed(t, camx, cy, Z)`. `s.shake(t, amount, dur)`.

### Sound
`s.music(t, mood, gain)` moods: happy dance sneaky adventure sleepy sad silly tension victory none.
`s.sfx(t, name, gain, pan)` names: boing whoosh whoosh_up whoosh_down pop splash crunch thump bonk stamp rustle
creak scratch slide_up slide_down fail win tada ding sparkle gulp snore buzz drumroll cymbal zip magic splat tick
knock rumble bird ooh laugh cheer aww giggle step step_heavy. Footsteps are added automatically.

### Titles & finish
`s.title_card(t0,t1,'Jungle Tales','Episode name')`, `s.caption(t0,t1,'Next morning...')`,
`s.end_card(t0,t1,'The End','Moral line')`, `s.fade(t,dur,'in'|'out'|'dip')`, `s.thumbnail(t,'BIG TITLE','Jungle Tales')`.
`s.crowd_react(t0,t1,'surprise|clap|laugh|cheer|look|gasp', target)` for extras.

## 4. Location elements (`loc.add(kind, x=, D=, ...)`)
decals: `path(points,width)`, `floor(r,color,petals)`, `sand(r)`, `pond(r,rd,lilies)`, `river(D0,D1,flow)`, `bridge(x,D0,D1)`
standing: `tree(scale,fruit='mango|apple|orange',gone={j:t},shake=[(t0,t1)])`, `palm(bend,coconuts)`, `banana_tree`,
`big_tree(rope=True)`, `bush(h,wide,flowers)`, `hedge_ring(r,gap)`, `rock(scale,moss)`, `log(length)`, `mushroom`,
`stump`, `flowers(n,w)`, `fern`, `bigleaf`, `table(style=fruit|juice|cake)`, `lights(points)`, `gate(text)`,
`hut(sign,lit,wall)`, `cabin(scale,lit,roof,wall,sign,smoke)` (log cabin), `sugarcane(w,depth,h,shake=[(t0,t1,x0,x1)])` (gannah field; shake = something hiding inside),
`bamboo(n)` (bamboo clump), `footprints(points,appear=)` (trail to follow), `mud(r,rd)`, `carrot_patch(rows,n,sp)`, `sign(text)`, `fence(x0,x1,D)`, `campfire`, `stage`, `balloons(n)`, `waterfall` (D 18–30).
Helpers: `tree_fruit(e,j)` world point of fruit j, `tree_branch(e,u)` standing point on a tree branch
(stand at D-0.15), `big_tree_geom(e)`. `loc.scatter_grass(n, avoid=[(x,D,r)])`.
Location options: `s.location(t0, name=, sky=day|sunset|night, ground=grass|sand|jungle, seed=, mountains=None|'snow'|'green'|'rocky',
far_style='jungle'|'pine', rain=, fireflies=)` — mountains + pine = mountain valley look.
Presets: party_gate, big_tree_glade, riverside, campfire_night, mango_grove, waterfall_pond, beach, village.

## 4b. Logic helpers
`pond(..., pads=[(x,D),...])` big stepping lily pads exactly where a character hops; `river(D0,D1,flow)` always flows
(|flow| ≥ 0.6, sign = direction); `mode(t0,t1,'swim')` for intentional wading/swimming (pair with `s.prop('splash',...)`; the engine now draws water around the swimmer's legs);
`bridge(..., gap=(Da, Db))` = broken bridge (missing planks count as open water); Lion's crown can be taken off: `L.sp['acc_off'] = [(t0, t1), ...]`
(then show it as a `crown` prop / held item, scale 1.4, head height ≈ 1.71); turtle v2 has a big visible shell, `acc='headband'` = red racing band;
`actor.ok_water = [(t0,t1)]` silences the water check for an intended moment. `--check` lists LOGIC PROBLEMS.

## 5. Checking (cheap) and rendering
```
python -m engine.run stories/epNNN.py --sheet 2,8,15,22,30,41,55,70,85 --out sheet.png   # look at it
python -m engine.run stories/epNNN.py --check
python -m engine.run stories/epNNN.py --render            # -> out/epNNN/epNNN_1080p.mp4 (+ thumbnail)
```
Common fixes: character hidden behind a tree/stump → change x or D; character too small → tighter shot;
feet cut off → `shot_rect` with h0=-1.0 or a wider size.

## 6. Ice jungle kit (EP005)
Cast: `penguin` (Pingo, red scarf), `polarbear` (Bobo, blue earmuffs), `arcticfox` (Frosty), `walrus` (Wally).
Extras: `s.extra('penguin', x, D, fur=(66, 92, 150))` = blue penguins (so they never look like Pingo).
Location: `s.location(..., ground='snow', snow=True, aurora=True)` (snowfall, northern lights in a night sky; snowy far pines,
snow bumps instead of grass). Elements: `icy_tree(shake=)`, `igloo(lit=)`, `ice_lake(r, rd, cracks=)` (walkable ice, slide on it),
`ice_hole` (fishing hole = water), `snowdrift(feet=[(t0,t1)])` (penguin feet kicking out of it), `ice_crystals(color=)` (glow),
`cave_mouth`, `cave_wall` (inside a cave, D 18-20), `snow_sign(text=)`.
Items: `snowman` (var 0 full, 1 smashed heap, 2 bottom ball, 3 bottom+middle, 4 no nose, 5 no hat, 6 no nose+no hat; base at ground,
~1.0 tall -> use scale 2.9 for a 2.5 m snowman), `snowball` (var 0 on the ground, var 1 centred -> `s.roll(..., radius=0.1, var=1)`),
`snow_chunk`, `carrot_nose`, `red_hat`, `sled` (on_actor under a standing carrier, others `carried_by` it).
Costume: `actor.sp['costume'] = [(t0, t1)]` draws a polar bear (or anyone) as a walking snowman (feet peek out, stick arms follow
gestures, eyes still blink). Music moods `winter` (sleigh bells + glockenspiel) and `snowfight` (fast).
Engine rule: world props (prop/drop/roll/spin_drop/float_item) are only drawn in the scene where they started - they never
leak into the next location. `on_actor` props follow the character across scenes.

## 7. Treetop jungle kit (EP006)
Cast: `ostrich` (Mama Ostrich, pink flower hat), `chick` (yellow, hair curl).
`s.location(..., ground='clouds')` = treetop world above the clouds: ONLY `deck(x, D, w, d)` platforms and
`rope_bridge(x0, x1, D, sway=[(t0,t1)])` are floor - stepping anywhere else is reported like water ("sky").
Elements: `giant_trunk` (background), `treehouse(roof_hole=t, roof=, wall=, lit=)`, `cloud_puff`, `glow_mushroom(scale, color,
bounce=[(t0,t1)])`, `geyser(erupt=[(t0,t1)])`, `steam`, `nest`.
Items: `big_egg` (var 0 whole, 1 crack, 2 big cracks, 3 top hatched off; base at ground, use scale 1.1), `eggshell`.
Mode `upside`: hang upside down from where the feet are (e.g. from a bridge) - pair with `ok_water`.
Swimmers now sit in a rounded water patch with a ripple ring.

## 8. Rainbow trail kit (EP007)
Cast: `magpie` (Chamko: black + white, blue sheen, long tail, golden bottle-cap crown; it is kind='parrot' with magpie=True).
Skies/grounds: `sky='rainy'` (grey sky, use with rain=True), `ground='tea'`, `ground='canyon'` (red sand, darker at night).
Elements: `rainbow(x, D=60, r, appear=t, glint=True, moves=[(t,x),...])` (far sky arc; moves = the rainbow slides away),
`tea_rows(x0,x1,D0,D1,rows,lift)`, `paddy(x0,x1,D0,D1,flow)` (shallow WATER - checker treats it as water), `rice(x0,x1,D0,D1,rows)`,
`petals(n)` (falling pink petals over the frame), `blossom_tree(scale)` (solid), `red_mesa(h,w,dark)` (solid), `rock_arch` (background),
`coral(color)` (solid), `starfish`, `rainbow_flowers(x,D,w,n,scale,grow=(t0,t1))` (grows from nothing), `mural` (wall painting of the
rainbow + pot, solid), `mirage(x,D,r,show=(t0,t1))` (fake desert pond, NOT water), `shine(x,D,h,show=)` (treasure glint).
Sign: `sign(..., flips=[(t0,t1)], spin=[(t0,t1)])` = arrow turned the other way / spinning; `left=True` points left.
Items: `gold_pot` (var 0 closed with coins, 1 open full of rainbow seeds, 2 empty, 3 upside-down helmet: on_actor dh≈head top),
`pot_lid`, `seeds`, `boulder` (centred: `s.roll(..., radius=0.5)`), `plank`, `umbrella_flip` (inside-out umbrella), `rope`.
Note: `ok_water` is a per-actor list - add to it (`a.ok_water = getattr(a, 'ok_water', []) + [...]`), don't overwrite it in later scenes.

## 9. Savanna kit (EP008)
Cast: `meerkat` (Meeko: sandy, eye patches, green scout cap, thin tail).
Ground: `ground='savanna'` (golden grass). Sounds: `roar` (big 2.2 s lion roar), `small_roar`, `squeak` (tiny "chee-chee").
Giraffe neck: `actor.sp['neckfx'] = [(t0, t1, extra_len, dx, sway)]` - stretch (+) / lower (-) the neck, move the head sideways (dx m)
and wobble it (sway); eases in/out over 0.45 s. Items stuck to the head (crown, hive) don't follow the sway - avoid sway while one is on.
Lion mane: `actor.sp['mane_puff'] = [(t0, t1)]` = puffed-up afro mane (wind, roar).
Elements: `acacia(scale, night)` (solid trunk), `tall_grass(scale, wind=[(t0,t1)])`, `pride_rock` (solid), `sunflowers(x0,x1,D,scale,
shake=[(t0,t1,x0,x1)])` (hide behind a row with a lower scale so the face shows), `windmill(scale, fast=[(t0,t1)])`, `hive_cliff(h, hh, gone=t)`,
`stone_bridge(x, D0, D1)` (walkable like `bridge`), `poster(text)`, `drums(play=[(t0,t1)])`, `baobab(door=True)` (clinic, solid),
`lights(..., glow=0.3)` (softer glow).
Items: `mirror`, `butterfly` (animate with changing var), `beehive`, `bees` (swarm; var >= 100 = one bee), `lantern_balloon`
(base = rope end; on_actor dh≈0.95 for a character holding it), `trophy`, `party_hat` (var = colour).

## 10. Football jungle kit (EP009)
Cast: `snake` (Silku: stands on a 3-ring coil, red bow tie; the TAIL TIP is his hand - it follows the right-arm gestures and holds
`hold(..., 'R')` items; he has no feet, so walking makes a slither sound instead of steps).
Snake extras: `actor.sp['flat'] = [(t0, t1, length, dir)]` lies stretched flat (bridge), `actor.sp['tailfx'] = [(t0, t1, mult)]`
makes the tail longer (lasso / long reach).
Sounds: `whistle` (referee), `tweet` (short), `kick`, `hiss`, `slither`, `crowd_scream`.
Elements: `pitch(x, D, w, d)`, `goal(x, D, shake=[(t0,t1)])` (front-facing goal + net), `stands(x0, x1, D, night)`, `scoreboard(score=[(t,'a','b')])`,
`autumn_tree`, `leaf_pile(burst=t)`, `falling_leaves`, `hollow_log(length)` (solid), `lotus_pond(x, D, r, rd, stones=[(x,D)])` (water; stones are safe),
`ruin_wall(w, h, hh)` (ledge at height hh on the right, x+w..x+w+0.9), `statue` (stone monkey), `pillar(h)`, `cactus(h)`, `dunes(sunset)`.
Items: `football` (centred: roll radius 0.13), `whistle`, `ycard`, `rcard`, `lotus`, `frog` (var 1 tongue out, 2 holding a lotus), `goal_gloves`,
`autumn_leaf` (var = colour).


## 11. Bell hill kit (EP010)
Cast: `gappu` (Gappu Elephant: blue-grey, big eyes + pink cheeks, RED cap, yellow bandana; elephant spec options `bigeyes=True`, `cap=(r,g,b)`),
`chhupa` (purple monkey, ORANGE vest - monkey spec options `vestc=`, `shortc=` recolour the vest/shorts), `chhupi` (tiny purple baby monkey
with a yellow bow - smallmonkey option `bow=(r,g,b)`). The parrot (`parrot`) is "Tolu" here.
Elements: `bell_tower(x, D, bell=[(t0,t1)], ring=[(t0,t1)], soft=t)` (stone pillars, red roof, bell hanging at h≈2.7-3.3, rope to ≈1.0 m;
bell windows = when it hangs there, ring = swinging, soft = flower pad on the clapper from t; solid r 1.3),
`hammock(x, D, swing=[(t0,t1)])` (leafy hammock between bamboo poles; sleeper at D-0.06 with `rise(...,0.75,0.75)` + `sleep`).
Items: `bell` (base = rim at y 0, ~0.62 m at scale 1, var 1 = flower pad), `bell_soft` (same with the flower pad, for `hold`), `fur_tuft`
(purple fur clue), `cane_stalk` (piece of sugarcane). Sounds: `bell_big` (TANNNG, 3 s), `bell_soft` (gentle ting), `trumpet` (elephant), `squawk` (parrot).
Tip: riding on someone: `carried_by(t0, t1, carrier, dx, dD, h)`; when it ends the rider jumps back to its own track position, so
`teleport` it first (see `hop_off` in ep010) and use `rise` for the jump down.

## 12. City kit (EP011)
Cast: `puppy` (Golu: light-brown dog, dark ear patch, BLUE collar + gold tag, tongue out when happy, wagging tail), `mamadog` (Mama Dog,
red scarf + pink flower). New species `dog` (options collar=, scarf=, patch=, tongue=) and `human` (background people only:
fur = skin, shirt=, sleeve=, legcol = trousers, foot = shoes, hair=, hairstyle 0 short / 1 cap (capc=) / 2 long, female=True -> skirt=).
People: `s.extra('human', x, D, react=False, ...)` + `walk(...)`; see `walkers()` in ep011 (random people crossing along sidewalk lanes,
hidden outside their walk). An invisible extra can be a "vehicle driver": `s.on_actor('truck', ...)` follows it and riders use
`carried_by(...)` (riders sit in the bed behind the truck boards).
Lion extras: `sp['disguise']=[(t0,t1)]` (trench coat, detective hat, sunglasses - the crown hides; eyes 'wide'/'dizzy' show through),
`sp['mane_pop']=[(t0,t1)]` (mane pops out and lifts the hat), `sp['mane_wet']=[(t0,t1)]` (thin dripping mane), `sp['traffic_cap']=[(t0,t1)]`.
Ground `ground='city'` (grey). Elements: `skyline(D=44, night=)`, `road(D0, D1)`, `sidewalk(D0, D1)`, `zebra(x, D0, D1, w)`,
`traffic_light(x, D, states=[(t,'r'|'y'|'g')])`, `lamp_post(lit=)`, `bench`, `building(x, D, w, h, c|col, awning=, sign=, night=)`,
`house(x, D, w, col, roof, door, win, number, gate=True)` (front wall + gate at D-0.9), `fountain(x, D, r, rd)` (WATER inside),
`crane(h)`, `cement(x, D, r, rd, prints=[(x,D)], prints_t=)` (wet cement, not water), `bricks`, `barrier(w)`, `clock_tower(h, hour, night)`,
`rail(D)`, `train(D, passes=[(t0, t1, dir)])`, `fruit_cart(spill=, refill=)`, `pigeons(n, fly=t, dir=)`, `bus_stop`, `clothes_rack(taken=t)`.
Items: `car` (var colour 0-5, +10 = facing left; driver in the window), `truck` (pumpkin truck, var 1 empty, +10 left), `pumpkin`, `orange`, `bone`,
`photo` (collar-tag picture), `hat`, `sunglasses`, `police_cap`, `pigeon` (var 1 flapping), `shopping_bag`, `newspaper`, `cone`.
Sounds: `horn`, `train_horn`, `chug`, `bark` (puppy), `woof` (big dog), `flutter`, `squelch`. Music mood `city`.
Engine change: `carried_by` now starts from the rider's real height (no dip to the ground when a jump ends on a ride).

## 13. Lighting v2 + subscribe pop-up (EP012+)
`s.lighting = True` turns on: torso shading crescent + rim highlight on every character (light from the right in day/sunset,
from the left at night - `s.light_dir(t)`), a long soft cast shadow away from the light + a darker contact shadow, a warm
sun / cool moon light map over the frame (optional `s.depth_blur = True` softens the far background but costs ~0.25 s per frame, so it is off). Default is off so
old episodes render exactly as before.
`s.subscribe(t0, 'lion')` - funny SUBSCRIBE pop-up (6.6 s, bottom-right, sounds included). Use it over the end card.

## 14. Kite festival kit (EP012) + subscribe screens
Cast: `redpanda` (Kiki Red Panda: rust fur, white face mask, ringed bushy tail, yellow bow; species `redpanda`).
Kites: `s.kite(t0, t1, kind, holder, keys=[(t,(x,D,h)),...] | follow=actor, off=(dx,dD,dh), scale, var, hand)` draws a swaying kite
with a white string from the holder's hand (holder None = no string); returns the kite position function.
`s.add_string(t0, t1, holder, pos_fn, hand='R'|'L'|'foot')` adds another string (e.g. tangled on a toe, several flyers on one kite).
Kite items: `mini_kite` (var colour), `big_kite` (Pando's patchwork kite with a panda face; var 1 = joined panda-dragon lantern kite),
`dragon_kite` (var 1 = crumpled). Other items: `peach`, `trophy_big`. Tree fruit `'peach'`.
Elements: `lighthouse(x, D, night=)` (balcony h 7.0, solid), `boat(x, D, cargo='melon'|'mango'|'peach', gap=, col=, w=)` (on water,
hull drawn in front so a character can stand IN it - give ok_water), `bunting(points)`, `board(text, sub)` (contest poster), `gulls(x, D, n)`.
Flying on a kite: `mode('float')` + `rise/slide` + `gesture('hold_up')` + `s.kite(..., follow=actor, off=(0.5, 0.1, 2.9))`.
NOTE: only one mode is active at a time - don't combine `sleep` with `upside` (use expr eyes closed + emote 'zzz').
Subscribe: `s.subscribe(t, name)` small bottom pop-up (mid-video), `s.subscribe_full(t, name)` 3 s full-screen end screen.

## 15. Mango war kit (EP013)
- Props: `stream(x0,x1,D0,D1,flow)` (narrow moving stream, water for the logic check), `xbridge(x0,x1,D,w,built=t)` (bridge that
  appears plank by plank from t), `sandbags`, `palisade`, `team_flag(emblem='lion'|'croc')`, `catapult(dir, fire=[t...])`
  (share one list `s._cat_fire` and append fire times), `water_barrel`, `old_mango_tree(scale, golden=(t0,t1), fall=t)`,
  `tent(col, flag, fdir)`, `reeds`.
- Items: water_gun, water_balloon, water_jet, paint_splat (var = colour, 4 = mud; keep splats on the tummy, never on faces),
  mud_ball, general_cap (0 red / 1 green), bandage, sapling, birdhouse, golden_mango, mango_slice, shovel, sandbag, plank_item.
- SFX: squirt, crack, crash. Small characters (Owl) need a tight `shot_rect` around them, `medium` keeps them tiny.
- War stories: toy weapons only, nobody gets really hurt by them; the tragedy must come from the fighting itself.

## 16. City kit 2 (EP014): harbour, metro, mall, car wash, pier + new music
- Grounds: `ground='metro'` (light station tiles), `'mall'` (cream tiles), `'deck'` (wooden boards); city/mall/deck shadows are grey/brown now.
- Harbour: `dock(D0, D1, bollards=[x..])` (quay, sea behind it = `river(D0=D1_of_dock, ...)`), `ship(x, D, name)` (bobs on the sea),
  `container(x, D, col, stack, fridge=True, open_t, close_t)` (reefer box: doors open + cold mist), `temp_sign(temp='45°')`.
- Street: `hydrant(spray=[(t0, t1)])`, `fans(x, D, n, dir, on=[(t0, t1, power)])` (spinning fans + wind lines), `hill_houses(D, drop, sign=(x, D))`
  (row houses climbing a hill in the background = downhill to the RIGHT).
- Metro: `metro_station(edge, pillars, sign, sign_x)`, `metro(D, runs=[(t_in, t_stop, t_go, t_out, dir)])` (doors at car centres x0 +- 4.2,
  +-12.6 when stopped), `turnstile(x, D, n, opens=[(t0, t1, lane)])` (lane k centre = x + (k - (n-1)/2) * 1.1), `metro_inside(D, speed, poles,
  truck=[(t0, t1, x0, x1)])` (carriage interior, city rushing past the windows, the ice cream truck seen outside).
- Mall: `mall_front(x, D, w, opens=[(t0, t1)])` (automatic sliding doors), `mall_wall(D)`, `escalator(x, D, L, dir, move)`, `ice_rink(x, D, r, rd)`
  (ice, not water), `plant_pot`.
- `carwash(x0, x1, D, foam=[(t0, t1)])` (things at D pass between the back brushes and the front frame), `pier(x0, x1, D0, D1)` (dry deck over a
  `river` sea, railing at the end x1), `ferris_wheel(x, D, r, night)`, `stall(x, D, col, sign)`, `fireworks(D, bursts=[(t, x, h, colour)])`.
- Items: `icecream_truck` (var 0 empty cab, 1 Pando driving, +10 facing left) + `truck_counter` (draw it in front of a character standing in
  the serving window), `ice_block`, `foam` (on_actor), `scooter`, `cone_stack` (var = count), `big_cone` (var 1 = upside down = hat), `melt`.
- Truck recipe (see `Truck` + `in_window()` in ep014): an invisible extra carries the truck (`on_actor(..., dD=0.35)` = drawn behind),
  the rider uses `carried_by(carrier, dx=-1.1, dD=0.12, h=1.0)` + `no_shadow()`, the counter is `on_actor('truck_counter', dD=-0.05)`.
- Engine: `Actor.no_shadow(t0, t1)`, `on_actor(..., dD=)`, new mode `bellyslide` (dir=+1/-1: lying flat on the tummy, use with slide()),
  gesture `reach` without `at` reaches forward.
- Music moods (more exciting, pick per situation): `funky` (slap bass + brass), `chase` (fast drums + brass), `carnival` (organ),
  `heroic` (march + brass), `bossa` (vibes, calm/indoors), `party` (steel drum dance). SFX: `jingle` (ice cream truck), `brake`, `fan`,
  `firework`, `beep`, `bubbles`, `slurp`.

## 17. Cloud kingdom kit (EP015)
- Cast: `phuppu` (baby cloud, kind `cloud`: floats by itself, no legs/footsteps, puff arms follow the arm gestures; `sp['rain'] = [(t0,t1)]`
  pours rain under it down to the ground - see `sneeze()` in ep015), `mamacloud` (big cloud mum), `eagle` (Captain Udaan: wings drawn
  along the arms, `sp['acc_off']` takes the police cap off), `goat` (Baku: curled horns, beard, red scarf + bell), `bat` (Chamgu: wing
  membranes open with raised arms; hang upside down = `rise` to the ceiling height + `mode('upside')` + `ok_water`).
  Cloud extras: `s.extra('cloud', x, D, fur=..., H=...)` (rain clouds / city people). Riding: `carried_by(eagle, dx=-0.38, dD=0.05, h=1.02)` + `sit`.
- Grounds: `ground='dry'` (cracked brown earth, dry far trees), `'cloudland'` (Cloud City: soft walkable cloud floor everywhere except
  `sky_gap` holes not covered by a `cloud_bridge`), `'rocky'` (stony hillside), `'cave'` (inside a mountain: dark violet, use sky='night').
  `rain=[(t0,t1)]` on a location now works as time windows.
- Elements: `cracks(r, wet=t)`, `dry_tree(scale, green=t)` (crown grows back), `wilt(plant=banana|flower|bush, green=t)`, `riverbed(D0, D1,
  fill=(t0,t1), flow)` (empty river that fills), `puddle(r, grow=, ripple=)`, `cloud_castle`, `cloud_house(door, lit)`, `cloud_tramp(bounce=)` (top h 0.45),
  `rain_fountain(dry=, wet=)`, `cloud_arch(text)`, `sky_gap(r, rd, dry)`, `cloud_bridge(x0, x1, D)`, `rock_cave_mouth`, `crystal(color 0-3)`, `stalagmite(h)`,
  `cave_back(D, veins, ceil)` (wall + stalactites + drips), `ceiling_rock(h, w)`, `boulder_wall(scale, wobble=, roll=(t0,t1,dx))`, `hollow(glow)`.
- Items: `matka`, `fly`, `feather`, `ticket`, `drop`, `raincloud_puff`, `banana_lasso`. SFX: `achoo`, `thunder`, `rain` (4 s), `drip`, `baa`, `screech`,
  `echo_ooh`. Music moods: `dreamy` (sky), `cave` (mysterious).
- Shot tip: a hanging bat's position is its FEET at the ceiling, so `shot(on=['bat'])` frames badly - use `shot_rect` there.

## 18. Mystery letter kit (EP016)
- Cast: `hedgehog` (Pip: `sp['ball']=[(t0,t1)]` curls into a rolling spiky ball, `sp['berries']` berries stuck on the spikes,
  `sp['letter_stuck']` the heart letter on his spikes), `beaver` (Bucky: hard hat, paddle tail), `squirrel` (Nutty: `sp['cheeks']` puffed cheeks).
- Elements: `post_office` (flat roof deck at h 2.6*scale, stand at D-0.15), `dam(w, h, leak=)`, `lodge`, `hollow_tree(holes=, door=)`,
  `big_mushroom(bounce=)` (cap top ~2.2*scale), `berry_bush(shake=)`, `log_bridge(x0, x1, D, fall=(t0,t1))` (walkable once fallen), `burrow`.
- Items: `mail_bag`, `mail_cart`, `heart_letter`, `berry`, `acorn`, `drawing`, `party_lantern`, `wood_chips`.

## 19. California kit (EP017)
- Cast: `snappy` (crocodile v2 with option `snout=True`: long snout, nostrils, zig-zag teeth, eye bumps, spiky tail; `shorts=` flower
  board shorts, `shades_up=True`; loose tooth: `sp['wobble']=[(t0,t1)]` wobbles it, `sp['tooth_out']=t` = gap from t), `coco` (pigeon),
  `rex` (red-tailed hawk with a ranger hat, `acc_off` hides the hat), `kiri` (black kite, forked tail), `pchick` (grey chick). The birds
  are kind 'eagle' with `bird='pigeon'|'hawk'|'kite'`.
- New gaits: `sprint` (arms windmill), `waddle`, `skip`, `bobwalk` (pigeon head bob), `ride` (board, no steps), `glide` (wings spread).
- Riding: `actor.attach` entries may have callable dx/h and a 7th field False = no blend-in (see `ride_on` / `hop_off` in ep017).
- Music: `s.music(t, mood, lead=, drums=, bass=, scale=, chords=, key=+N, bpm=+N | bpm_set=)` = per-section variation (anti-repetition).
- Elements: `boardwalk(D0,D1)`, `lifeguard_tower`, `beach_umbrella(blue=)`, `smile_poster`, `skate_ramp(w,r)` + `props.ramp_h(e,x)`,
  `victorian_row(D)`, `cable_rails(D)`, `red_bridge(x,D)` (bay, tower, cables, far railing), `bay_rail(D, cables=[x..])`, `redwood(scale)`,
  `vine_rows(Ds, x0, x1, shake=)`, `joshua_tree(night=)`, `hill_letters(text, sunset=, night=)` + `props.letter_top(e,k)` (top h 3.42),
  `tiki_torch`, `lantern_glow(item, on=t)`. Location extras: `loc.fog=[(t0,t1,amount)]` (white fog overlay), `loc.sunbeams=True`.
- Items: surfboard (var 1 standing), wave_curl (var 0-9 animation), tooth, skateboard, crumb, sandwich, bottle_cap, spoon, button, key,
  grapes, grape_tub, firefly_jar, ranger_lantern, sand_castle, corn_cob (var 1 bitten), nest_shiny, cable_car (+ `cable_front` in front of a
  rider on the step), air_balloon (var +10 burner flame) + `balloon_front` (front basket wall in front of the riders).
- SFX: gapwhistle, tune, coo, kree, kite_call, wave, surf, gulls, foghorn, skate, cablebell, clang, traffic, burner, crickets, wind, peck,
  chomp, ouch, sizzle.

## 20. Ship kit (EP018)
- Cast: `ollie` (otter: `stripes=` sailor shirt, `sailor_cap`), `halfbeard` (raccoon half pirate: `pirate=True`, `boot=-1` one boot,
  eye patch side `patch` + `patch_keys=[(t, -1|1|0|9)]` (0 = pushed up on the forehead, 9 = gone), `knit_t=t` = pink knitted right half of
  the hat from t, `hat_off`), `postie` (white pigeon with a blue postman cap; give him `on_actor('mail_bag')`), `captainbear` (bear with
  captain cap + navy jacket, `captain=True`), `granny` (turtle with glasses, white bun, pink shawl). New species `otter`, `raccoon`.
- `actor.sp['fur_hot']=[(t0,t1)]` tints a character red-hot.
- Ship: `ship_deck(x=mx, mx, wx, gap=(x0,x1), barrels=[(x,D)], night)` = deck + far bulwark at D 11.4 (open gangway gap) + mast with sail,
  crow's nest (floor h 6.6, giraffe stands in it at D 10.05) + wheel at (wx, 7.4); `open_sea(D0, sky, speed, glow, storm)` = moving sea
  (WATER); `loc.open_water=True` hides the hills (open sea), `loc.roll=(deg, period)` or a function t->deg rolls the whole frame,
  `loc.flashes=[t]` lightning flash + `lightning(strikes=[(t,x)])`, `loc.storm_sky=True|[(t0,t1)]` dark sky without moon/stars.
- Ports/backgrounds with `leave=(t0, speed)` / `arrive=(t0, t1, dist)` sliding: `cliff_village`, `volcano(puff=[t])`, `island_turtle(scale)`;
  ashore: `hot_spring(r, rd)` (WATER + steam), `canal(D0, D1)` (WATER), `canal_houses(D)`.
- Items: sail_ship (var 0 sails, 1 storm sails, 2 anchored; +10 facing left; +100 night), cake_box (goal label), big_cake (var 0-5 layers),
  post_letter (var 0 route map, 1 chocolate, 2 strawberries, 3 turtle island), telescope, barrel, barrel_front (hide in a barrel), whale
  (var 1 spout), dolphin, gondola, choco, strawberries, knit_hat, mop, flour, frosting, eye_patch, anchor.
- Music: new leads `accordion`, `banjo`; new drums `shanty`; new mood `shanty`. SFX: shiphorn, arrr, dolphin, spout, shipbell, chain, flap,
  stormwind, knit.

## 21. Tiny garden kit (EP019)
- Cast: `tiki` (ant: `hardhat=True`, striped abdomen), `sheldon` (snail taxi: `taxi=True` checker band + TAXI sign, `shell=` colour,
  `sp['turbo']=[(t0,t1)]` = flame from the shell), `grandpa` (old snail: `grandpa=True` white brows + moustache + glasses, `scarf=`),
  `hopz` (grasshopper: `headphones=True`), `toad` (Big Toad: `sp['tongue']=[(t0,t1,dx,dy)]` sticky tongue to a point relative to the
  mouth, `sp['croak']=[(t0,t1)]` throat pouch). New species `ant`, `snail`, `hopper`, `toad`. Elephant: `sp['ears_up']=[(t0,t1)]` =
  ears raised + flapping (sail / parachute / umbrella).
- **Size ramps:** `actor.grow(t0, t1, s0, s1)` scales the drawn character (1 = normal; it stays at s1 after t1) - shrinking / growing magic.
  The camera framing follows the size. `actor.size_at(t)`. Tight `shot_rect`s (zoom up to 12) need `s.tight_rects = True`.
- Ground `ground='soil'`. Normal garden: `prize_sunflower(bob=, ribbon=t)`, `show_poster(text, sub)` (goal picture: sunflower + ribbon +
  setting sun), `ant_hill(panic=[(t0,t1)])` (tiny scurrying ants), `sprinkler(on=[(t0,t1)])`, `blueberry_bush(glow=, gone=)`.
  Tiny world: `giant_grass(x0,x1,D,h,dark,sunset,night)` rows, `dew_drop(r, burst=t)` (solid), `giant_stem(w, leaf=±1)`, `footprint(r)`
  (decal crater), `ant_city` (solid r 3.6), `ant_line(x0,x1,D,n,speed,size,freeze=)`, `hose_fall` (waterfall from a hose, D 17+),
  `giant_tulip(col, scale, bend=(t0,t1), fling=t, dir)` + `engine.tinyworld.tulip_cup(e, t)` = cup point, `giant_daisy`, `bee_runway(w)`,
  `toolbox` (lid h 4.0, solid r 3.4), `giant_pot`, `cobweb(w, d, bounce=)` (trampoline h 0.55), `shed_wall(D)`, `berry_tree(gone=t)` (red
  grow-berry at x+1.6, h 3.0), `toad_home(flood=(t0,t1), dry=t)`, `runoff(x0,x1,D,w,on=(t0,t1),cut=(t,x))`, `leaf_dam(x0,x1,D,built=)`,
  `giant_sprinkler(on=)`, `string_lights(D,h)`.
- Items: watering_can (var 1 pouring), blue_berry, red_berry (base at the bottom, r 0.5), garden_map, big_crumb, leaf_boat (var 0 boat,
  var 1 front rim - draw in front of the riders), big_drop (var 1 splash crown), dew_ball (centred r 0.7 for `roll`, var 1 base at bottom
  for holding), ribbon, leaf_piece, pebble, big_bee (var 1 wings up), ladybug, magic_swirl (var = phase), nectar, water_wave, stick_oar,
  dandelion_seed.
- Music: leads `kazoo`, `xylo`, `harp`, `bassoon`; drums `clock` (woodblock clockwork), `hiphop` (boom-bap), `taiko`; bass `pizzbass`,
  `bassoon`; mood `tiny`. SFX: zwip, grow_up, sploosh, croak, thwip, march, turbo, eek, honk, hup, beat, buzz_big, stretch, twang, tiny_cheer.
- Boat recipe: a hidden extra = the boat carrier (`on_actor('leaf_boat', ..., var 0 behind / var 1 in front)`), riders `ride_on(..., h=0.55)`
  + `sit` (sitting lowers the legs by ~0.9 * leg, so ride a bit higher than the hull).

## 22. Hide & seek kit (EP020)
- Elements (engine/hideworld.py): `giraffe_house(x, D, lit, party, smoke)` = tall two-storey log cabin, flat ROOF deck at h 3.4 (stand at
  D-0.15), chimney at x-1.6 (hide behind it at D+0.3), flower pot x+1.7, outside staircase on the right down to x+6.65 (walk it with
  `hideworld.stair_points(e)` tread by tread at D-0.32, see `stairs_down/stairs_up` in ep020), flower arch over the stairs (beam h 4.95,
  x+3.7..5.3: giraffes must duck = neckfx -0.9), party=True string lights; `haystack(scale, shake=, burst=t)`, `corn_rows(x0, x1, D, rows,
  h, shake=)`, `stripe_fence(x0, x1, D)` (zebra camouflage), `termite_mound(scale)` (hide BEHIND it), `meerkat_hole` (decal),
  `tall_tree(bh, bl, dir, bend=[(t0,t1)])` + `hideworld.branch_tip(e, t)`, `cup_board(text, sub, names)` (goal picture).
- Items: `flyer` (Cup flyer), `leaf_crown` (var 0 leafy tree, 1 palm fronds, 2 hay hairdo), `lily_hat`, `hippo_peek` (ears + eyes on the
  water, var 1 bubbles), `twig_arms`.
- Giraffes now WADE in water (`mode('swim')`): water only to the knees, small ring instead of a deep patch.
- Story helpers in ep020: `head_pt(giraffe, t)` (head top incl. neck stretch / sit / wade), `perch(a, t0, t1, giraffe)` (stand on a
  giraffe's head), `hat(s, kind, t0, t1, giraffe)` (item on the head that follows the neck), `found()` (point + CUCKOO).
- Music: leads `uke`, `ocarina`; drums `skiffle`, `snaps`; mood `peekaboo`. SFX: cuckoo, bloop, stair, count.

## 23. Sea + mountain kit (EP021)
- Cast: `inky` (octopus: big purple head with the face, 8 curly tentacles; `sp['ink']=[(t0,t1)]` ink puff, `sp['point8']=[(t0,t1)]`
  points 8 ways), `pinchy` (crab: eyes on stalks, big claws, `sp['pinch']=[(t0,t1)]` snapping). New species `octopus`, `crab` (engine/seachars.py).
- UNDER THE SEA: `s.location(..., ground='seabed', far_trees=False)` (blue water, far reef humps, sandy floor, floating specks;
  sky 'sunset' = deeper dusk sea). `loc.current = [(t0, t1, dir)]` = current streaks over the frame.
  Elements (engine/seaworld.py): `reef_coral(form=0 branch | 1 brain | 2 fan, col, scale)` (solid), `kelp(x0, x1, D, n, h, current=,
  tangle=(t0, t1, x, h))`, `fish_school(x, D, h, n, r, col, dir, part=[(t0,t1)])`, `jellyfish(n, glow)`, `bubble_stream`, `sunken_boat`.
  Swimmers under water: `mode('float')` + `rise` (no splash); Momo walks on the floor normally.
- Coast: sea = `river(D0, 60)` with ground 'sand'; `stilt_hut(lit)` (may stand in the water), `jetty(x0, x1, D, w)` (walkable), `rowboat(sink=t)`
  (sinks from t), `coconut_island(x, D, scale, night)` (far island), plus `footprints(points, appear=)` for clues.
- Items: bubbles (var = phase), bottle, party_poster, swim_ring (var 1 = popped pieces), flippers, banana_raft, seaweed_hat, beach_ball, shell_pile.
- Giraffes wade; NOTE: a campfire glow at night with a close camera makes big rings - avoid campfires in close night shots.
- Music: leads `whistle`, `glass`; drums `calypso`, `waves`; moods `calypso`, `deepsea`. SFX: glug, snip, inhale, blub.

## 24. Quality flags + QA (EP022+)
- `s.music_fx = True`: musical bridge before every music change (by mood energy: hot / mid / calm / sneak) and sections longer
  than 22 s evolve (new melody + stabs + key lift in the 2nd half). Off by default so old episodes render unchanged.
- `s.eyes_open = True`: 'happy' / 'closed' / 'sleepy' eyes only hold ~1.4 s (sleep, laugh and cry keep theirs), dancing never
  squints -> big open eyes most of the time.
- `python -m engine.qa stories/epNNN.py` = all checks in one go (length, flags, subscribe x3, opening location vs docs/OPENINGS.md,
  framing, logic, music change interval + track repeats, final dance <= 30 s, open eyes, plain run count, and the YouTube
  package: titles, banned words, hashtags `#animation #cartoonstory` + 3, tags, description length, spelling).
- `stories/TEMPLATE.py` = starting structure with the shared helpers (F, S, R, dip, place, wet, ride).
- `python -m engine.publish out/epNNN` cleans storage by itself (oldest videos first); `--storage` prints the report.

## 25. Reef kit (EP022) - everything under the sea
- Cast (engine/reefchars.py, upright on two little legs): `finn` (clownfish: kind 'fish', stripes=True), `bruno` (kind 'shark':
  dorsal fin on the head, gills, toothy grin for smile/grin/laugh), `sally` (kind 'seahorse', floats, glasses=True), `stella`
  (kind 'starfish', bow=). Extras: `s.extra('fish', x, D, fur=, belly=, legcol=, foot=, spots=True)`, `s.extra('starfish', ...)`.
- World (engine/reefworld.py, use ground='seabed', fireflies=False): `shoal(n, keys=[(t, shape, x, D, h, sx, sy)], size, trans)`
  shapes star heart circle shark line swarm point flee (point = fish vanish e.g. into a mouth; heights clamp >= 0.35);
  `shell_house(col, flip, lit)`, `bubble_lamp`, `shoal_poster(text, sub)`, `seagrass(x0, x1, D, rows, h, shake=)`,
  `wreck_hull(D)` (inside a sunken ship) + `wreck_door(x, D, w, h)`, `stingray(keys=[(t, x, h, flap)])`, `sand_mound`,
  `trench_wall(side, h)`, `lanternfish(keys=[(t, x, D, h)], hide=)`, `whale_stage(lights, wink=)` (back = stage at h 2.2,
  `reefworld.WHALE_TOP`).
- Items: chest (var 1 open with an old boot), old_boot, mic, show_flyer, shark_fin (lonely fin on the water surface).
- Music: lead `mutetpt`, drums `swing`, bass `walking`, mood `reefjazz`. SFX: dundun (scary), dunhum (hummed), bling.
- NOTE `gesture('reach', at=...)` only takes an actor name or a point - use 'hold_up' / 'point' for 'up'.

## 26. Title banner, button-only subscribe, pre-flight (EP023+)
- `s.title_banner(t0, t1, title, icon)` - new opening title (no 'Jungle Tales'); icons: shark fish giraffe hippo turtle bubble moon
  sun star leaf. `story.BANNER_BOTTOM` = 0.135 of the frame; QA fails when a character's head is under the banner.
- `s.sub_button_only = True` - small subscribe pop-ups without the character (breathing button, click, confetti, bell).
- `python -m engine.preflight stories/epNNN.py` - disk, memory, leak test (3 x 20 consecutive full-quality frames), GitHub storage.
  `--render` runs it first and stops if it fails (set SKIP_PREFLIGHT=1 only to debug).
- Render pipeline: audio built in its own process, workers spawned, frames rendered in small batches, gc every 30 frames,
  limited font cache. Never use recursive closures inside element draw functions (EP022 leak).


## 27. Real music library (EP023+)
- `s.music_lib = 0.5` -> ~50 % of the music sections are played by real tracks (YouTube Audio Library, *attribution not
  required*, safe for monetised videos). The others stay procedural, so the soundtrack keeps switching between both.
- Per section: `s.music(t, 'chase', lib=True)` (force a library track), `lib='Fun Vibe'` (exact title), `lib=False`.
- Mood -> category: chase/snowfight=chase, heroic/victory=heroic, party/dance/carnival=party, funky/city/reefjazz=funky,
  happy/calypso/winter=happy, adventure, silly/peekaboo/tiny/shanty=silly, sleepy/sad/dreamy/deepsea/bossa=calm,
  sneaky/tension/cave=sneaky. An empty category borrows from a neighbour (NEAR in musiclib.py).
- Each section starts on a strong beat in a loud part of the song (no quiet intro), long sections jump to another loud part
  every 18-28 s with a crossfade, loudness is matched to the procedural music, the track is ducked under SFX, and the normal
  `music_fx` transition fill still plays at the change.
- Max 8 tracks per episode (each at most twice, never back-to-back); tracks of the last 3 episodes are skipped
  (`docs/MUSIC_LOG.md`, written automatically by `--render`). `python -m engine.musiclib stories/epNNN.py` shows the plan
  (`python -m engine.qa` prints it too).
- Library: `music` branch -> `library/*.mp3` + `library/library.json` (title, artist, cat, dur, bpm, rms, energy2s).
  Adding tracks: Studio > Audio library > filter *Attribution not required* > download, convert to 160k mp3, add a json row
  (energy2s = loudness per 2 s relative to the song average), push the `music` branch, delete `music_cache/` to refetch.
- Soft cartoon sound (owner's wish): `s.soft_bass = True` softens the deep bass of the procedural music; every library track
  is softened too, and club / heavy-bass tracks are `skip: true` in library.json (never picked). 'party' scenes borrow
  cheerful silly/happy tracks instead of club music.
- FLOW (owner, after EP023): `s.music_flow = True` = every music change crossfades (1.2 s), bridges are softer, and
  `Story.effective_cues()` drops cues closer than `s.FLOW_MIN` (26 s; set it lower when you write a hand-made PHASES list).
  Write ONE `PHASES = [(t, mood, {variation}), ...]` list per episode (one phase per story phase/location) instead of
  scattering `s.music` calls. Library tracks only play in phases >= 18 s.
- NO VOCALS: `python -m engine.vocalcheck` writes `vocal_ratio` into library.json (Kim_Vocal_2 ONNX model from GitHub,
  needs onnxruntime); musiclib skips tracks >= 0.1. `python -m engine.vocalcheck file.wav` checks any audio.

## 28. Ant City kit (EP023) - the world at ant size
Cast: `rusty` (smallest red ant, blue backpack), `ruby` (conductor cap - hold `toy_whistle`), `rosa` (queen: crown, wings,
cape; `rosa.sp['crown_off'] = [(t0, t1)]` takes the crown off), `milo` (mouse - use `Mi.grow(0, 0.01, 2.2, 2.2)` so he is
~2x an ant; head centre ~2.27 m, top ~2.7 m at that size). Worker ants: `s.extra('ant', x, D, style='watch', fur=(226, 60, 50), ...)`.
Ant sp flags: `backpack=(r,g,b)`, `conductor=True`, `queen=True`. Species `mouse` = generic body + HEADS['mouse'] + pink tail.
Elements: `tablecloth(x0,x1,D0,D1)` (decal), `picnic_food(food=sandwich|cup|apple|napkin|salt)`, `fest_board`,
`table_side(x0,x1,D,top,leg_x)` + `straw(x0,h0,x1,D)` (stand ON the table at h=top, D just behind the front face),
`clover`, `dandelion`, `giant_dog(sniff=, eye=, tail=)` (nose at x-3.9), `flower_pot(col, plant=flower|cactus)`, `paving`,
`ant_gate(door_r, night)` (round door at x, ground level - items moving to D+0.3 vanish inside), `ant_tunnels` + `soil_floor`
+ `queen_hall` (inside the city, use ground='jungle', far_trees=False), `firefly_lamps(x0,x1,D,h,n)`, `matchbox_stage` (top 1.7 m).
Items: `cheese` (var = bites 0..5, base at the bottom, 1.2 x 0.75 m at scale 1), `cheese_ring` (stuck around a head, hole r 0.45),
`cheese_cube`, `cheese_crumb`, `toy_whistle`, `fest_flyer`, `bottlecap_boat` (var 1 = front rim, draw it 0.3 m nearer so
riders stand IN it at h 0.42), `matchstick`, `berry_lamp`. Banner icon `cheese`.
Audio: mood `cheesetrain`, leads `toypiano`, `clarinet`, drums `chuff`; SFX `choochoo`, `nibble`, `squeak`, `sniff`, `tailthump`.
Story helpers in ep023: `move(s, kind, t0, t1, [(x,D,h),...])` (constant-speed item path), `Team` (carry formation).

## 29. Clock Tower kit (EP024) - the city high above
Cast: `bongo` (gorilla, H 2.15, overalls + cap; `bongo.sp['puff'] = [(t0, t1)]` = FEAR PUFF hair), `kip` (koala, H 1.0, red
scarf; `kip.sp['scarf_off'] = [(t0, t1)]`), `mayor` (moose, H 2.4, top hat + sash). Modules engine/towerworld.py + engine/towerchars.py.
Elements: `city_below` (decal: the whole city far below the horizon), `glass_facade(scroll=)` (skyscraper glass panels, scroll
moves them up for a ride down, windows can be cleaned), `gondola` (window-cleaning cradle, sways; riders at D between the back
and front layer), `bridge_tower` (ladder + sponge window), `bridge_deck`, `clock_face` (giant clock, hands keyed in minutes
after 11, dirt fades) + helper `clock_hand_tip(e, t, frac)` (attach a hanging character to the minute hand), `tower_ledge`,
`gear_room` (turning gears + pendulum), `wood_stairs`, `confetti_rain`. SOLID: bridge_tower, clock_face, gondola = 0.
Items: `squeegee`, `sponge`, `city_bus` (CITY 24), `parade_flyer` (PARADE 12:00), `scarf_red`, `soap_bubble`, `wet_sign`.
Audio: mood `clockwork`, lead `harmonica`, drums `ticktock`; SFX `squeegee`, `fearpuff`, `knees`.

## 30. Santa's flying ship kit (EP025) - the jungle's first snow
Cast: `santa` (engine/santachars.py: big round Santa, H 2.25, red suit + white trim, black belt, white gloves (`glove=`), sleeve
`cuff=`, long white beard + floppy red hat; `sp['beard_puff']=[(t0,t1)]` = beard fluffs up (rummaging), `sp['hat_off']`).
Beard height ~1.5 m above his feet (items fly into / out of it there).
Generic: `actor.sp['head_items'] = [(t0, t1, kind, scale, dy_in_headR, var)]` draws an item ON the head that follows it exactly
(hats, crown on top of a hat) - better than on_actor for hats. `loc.snow_caps = True` puts snow on the far jungle trees.
Held items with a variant: `hold(..., 'gift_box#3')` (santaworld items only).
Elements (engine/santaworld.py): `sky_below(D0, speed, sky, boost=(t0,t1,mult))` (cloud sea under the flying ship deck - use with
`ship_deck(..., sail=(r,g,b), emblem='gift')` + `loc.open_water=True`), `palm_peak(slide=, hit=)`, `snow_palm`, `snow_banana(gift=,
shake=, dump=)`, `snow_bamboo`, `tall_bamboo(bend=(t0,t1,t2), gift=)` + `bamboo_tip(e, t)`, `frozen_falls`, `snow_pile(boots=, burst=)`
(not solid after burst), `ship_crashed`, `xmas_palm(lit=, star=)`, `snow_cap`, `gift_pile`.
Items: sky_ship (var +1 torn, +2 patched, +10*k wing phase, +100 night, +1000 left), gift_box (var 0 Lion / 1 Bobo / 2 Pingo /
3 Turtle with face tags, 4-9 plain), gift_chute, gift_sack, gift_list (var = ticks), wool_hat, captain_hat, xmas_star, snow_lump,
open_gift, snow_burst, neck_scarf, pinecone_gold, specs. Story helpers in ep025: `fly_ship`, `chute`, `sled_ride`, `beard`, `belly`.
Audio: mood `xmas`, lead `celesta`, drums `jingle`; SFX `sleighbells`, `beardpull`, `bellyjiggle`, `snowcrunch`, `snowfall`, `icecreak`.

## 31. New Year party tower kit (EP026)
engine/partyworld.py. Interiors: `s.location(..., sky='day', ground='mall')` + `loc.open_water = True` + `room_wall(D=13, theme=ballroom|lobby|
kitchen|pool|arcade|disco, clock=(t0,t1,m0,m1) (ballroom screen 11:mm), dark=[(t0,t1)] (lights out), roof_x=, roof_open=t (disco door))`.
`lift(x, D, open=[(t0,t1)], label=, arrow=)` - characters standing at D are INSIDE (hidden by the doors when shut). Outside: `party_tower(x, D)` +
`tower_window(e, floor)`. Props: chandelier, ball_hook(until=), dj_booth, photo_booth(flash=), big_cake, pool (decal - use mode 'swim'),
ball_pit, arcade_row, claw_machine(grab=), disco_floor, glitter_prints(pts), revolving_door(spin=) (not solid - walk inside it), reception,
magpie_nest(ball=), roof_floor (deck in front of the rail - use with skyline; city_below's window glows show through it),
roof_rail, drop_pole(ball=(t_on,t0,t1), sign=), count_screen(start=, n=10), party_poster(magpie=). Items: glitter_ball, party_horn (var 1 blown,
+10*k colour), noodle_bowl, detective_hat, shiny_feather, swim_ring, shiny_pile, marker, confetti_popper, cake_face; held variants work
with 'party_horn#11'. Audio: mood `discoparty`, lead `clavi`, drums `disco`; SFX liftding, partyhorn, powerdown, camflash, clawwhirr, confetti.
Music library tip: few tracks per category - force `lib='Title'` / `lib=False` per phase so nothing from the last 3 episodes repeats
(`python -m engine.musiclib stories/epNNN.py` shows the plan).


## 32. Runaway stripes kit (EP027)
engine/tigerchars.py: NEW species `tiger` (orange, belly patch) and `chameleon` (turret eyes, casque, curled tail). Tiger stripes change
over time: `a.sp['stripes'] = [(t0, t1, style)]`, style = normal|none|crooked|upside|polka|zigzag|half|wavy (default `sp['stripe0']`).
Chameleon colour: `a.sp['tints'] = [(t0, t1, (r,g,b))]` (fades in/out over 0.6 s; body only). Stripes are only drawn on the tiger - to put
stripes on anybody else use the item `stripe_patch` with `s.on_actor(..., dh≈body middle, scale 0.4-0.9)` (it grows UPWARD from dh).
engine/stripeworld.py: contest_stage(x, D, night, lit) (BEST STRIPES banner + trophy, platform top ≈0.8 m: stand at D-0.15 with rise 0.8 +
no_shadow), photo_camera(flash=[t..]), barber_pole, barber_chair, judges_table. Items: runaway_stripe (var 0-7 wiggle, +10 flipped, ~0.6 m -
keep scale <= 1.0, many of them form a black blob), stripe_patch, stripe_net (var 1 full), glue_pot, score_card (var = number, 0 -> 10),
mirror_hand. Audio: lead `sitar`, drums `tabla`, mood `stripes` (mixolydian); SFX stripezip (signature), netswish, gluesplat.
Note: `sleep` = sitting with closed eyes for every species; `paint_splat` var 4 = brown mud splat.

## 33. Flock kit (EP028) - birds that really fly
engine/birdchars.py: new birds on the eagle body (kind 'eagle' + `bird=`): `goose` (Canada goose, black neck via `neck=`, white chin
strap; `aviator=True` = leather flying cap + goggles, `acc_off` removes it), `stork` (white, `wingtip=` black, long orange beak, red legs),
`swallow` (glossy blue, rusty face, forked tail). Any bird can set `wingtip=(r,g,b)`. Cast: `honk` (Captain), `gus`, `gwen`, `stella`
(stork), `zip` (swallow), `pip` (gosling chick; extra goslings = `s.add('pip', as_name='bee', fur=...)`).
New gestures: `salute`, `bow`. Hats on the head: `sp['head_items']` dy is in head radii UP (+0.6 = cap on top).
engine/birdworld.py: `nest_tree(x, D, scale, shake)` + `birdworld.nest_spots(e)` (chicks/eggs stand at D-0.25 with rise to the spot h,
`nest_front` item 0.4 m nearer hides their feet), `flock_far(x0, x1, D, h, t0, t1, n)` (far V of silhouettes), `wind_lane(x0, x1, D, h, on,
dir)` (visible tail-wind: streaks + tumbling leaves). Decal keys must be numbers (D). Items: goose_egg (var 0 still / 1 wobble / 2-3 cracked,
+10 speckled), egg_top, shell_cap, flight_cap, leaf_map, nest_front, seed_pile.
Flying (see ep028): `fly(s, a, t0, t1, to, h0, h1)` (glide + rise + flap pulses), `vform(s, C, names, t0, t1, x0, x1, D, h, d)` = V formation
(names[0] leads, others alternate near/far rows, bobbing), `ride(P, t0, t1, carrier)` = sit on a bird's back (dx -0.36, dD +0.12 = behind
the neck so faces stay clear). Sky scenes: `ground='clouds'` + `sky_below` + `far_trees=False`. Landing on water: `mode('swim')` plus an
`a.ok_water = [(t0, t1)]` window for the last part of the descent. Night scenes: `fireflies=False` (the glow blobs get huge at night).
Audio: lead `panpipe`, drums `wingbeat` (frame drum + feathery flutter), mood `skyward` (lydian); SFX goosehonk (signature), peep,
eggcrack, wingwhoosh.
