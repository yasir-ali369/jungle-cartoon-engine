"""LOCKED CHARACTER BIBLE.
These designs must never change between episodes. Use Story.add('<name>') to put them in a scene.
Extras for the background crowd can be any species via Story.extra(...)."""
from .characters import spec

CAST = {
    # ---- main cast -------------------------------------------------------
    # Monkey: 1.3 m (v2 Oct 2026: bigger head, bigger eyes, blush, 3-spike hair tuft), chestnut fur, tan face/belly, faded GREEN vest, dark-brown shorts, no shoes. Cheeky, confident.
    'monkey': dict(kind='monkey'),
    # Rabbit (v2, Oct 2026 — owner asked for a more recognisable, funnier bunny): ~1.0 m + long ears,
    # OFF-WHITE fur, pure-white muzzle/tummy/paws/big feet, pink nose + inner ears, BIG buck teeth, freckles,
    # hair tuft, left ear up / right ear flopped, puffy white tail, BLUE overalls with a carrot in the pocket.
    # Clever, observant, a bit goofy.
    'rabbit': dict(kind='rabbit'),
    # Rhino Guard 1: 2.3 m, gray, dark-BLUE vest, RED armband, clipboard (stands LEFT at gates). Serious.
    'guard1': dict(kind='rhino', vest=(30, 52, 112), band=(206, 40, 40)),
    # Rhino Guard 2: same build, dark-GREEN vest, YELLOW armband, wooden stamp (stands RIGHT at gates).
    'guard2': dict(kind='rhino', vest=(34, 92, 52), band=(244, 204, 40)),
    # ---- supporting cast (also locked) ----------------------------------
    'giraffe': dict(kind='giraffe', acc='bow'),
    'giraffe_f': dict(kind='giraffe', female=True, acc='flower'),
    'panda': dict(kind='panda'),
    'panda_f': dict(kind='panda', female=True),
    'elephant': dict(kind='elephant', acc=(200, 60, 60)),
    'elephant_f': dict(kind='elephant', female=True, acc=(250, 170, 210)),
    'zebra': dict(kind='zebra', acc=(220, 60, 60)),
    'fox': dict(kind='fox', acc=(60, 120, 220)),
    'fox_f': dict(kind='fox', female=True, acc=(250, 120, 180)),
    'deer': dict(kind='deer'),
    'hippo': dict(kind='hippo', acc=(60, 120, 220)),
    'hippo_f': dict(kind='hippo', female=True, acc=(250, 200, 70)),
    'parrot': dict(kind='parrot'),
    'owl': dict(kind='owl', acc='glasses'),           # wise teacher
    'lion': dict(kind='lion', acc='crown'),           # the kind jungle king
    'turtle': dict(kind='turtle'),                     # slow but smart
    'crocodile': dict(kind='crocodile'),               # grumpy but harmless
    'bear': dict(kind='bear'),                         # big friendly baker
    'babymonkey': dict(kind='smallmonkey'),
    # Baby Elephant (EP003): 1.15 m, soft grey-blue, big eyes, pink cheeks, hair tuft, big PINK bow. Sweet, sneaky.
    'babyelephant': dict(kind='elephant', baby=True, H=1.1, leg=0.24, bodyH=0.42, bw=0.52, headR=0.22, arm=0.32,
                         limb=0.11, fur=(166, 176, 200), belly=(186, 194, 214), foot=(146, 154, 178), acc=None),
    # ---- ice jungle cast (EP005) -------------------------------------------
    # Pingo Penguin: 1.15 m, black + big white tummy, orange beak/feet, RED striped scarf. Tiny, excited, creative.
    'penguin': dict(kind='penguin', acc='scarf'),
    # Bobo Polar Bear: 2.05 m, white-cream, black nose, BLUE earmuffs. Big prankster with a soft heart.
    'polarbear': dict(kind='polarbear', acc='earmuffs'),
    # Frosty Arctic Fox: white fox, light-grey paws, BLUE bow. Quick and clever.
    'arcticfox': dict(kind='fox', fur=(244, 246, 252), belly=(255, 255, 255), foot=(176, 186, 206),
                      legcol=(214, 220, 234), acc=(70, 150, 230)),
    # Wally Walrus: 1.75 m, brown, long white tusks, whiskers, BLUE+yellow knit cap. Grumpy fisherman.
    'walrus': dict(kind='walrus', acc='cap'),
    # ---- treetop jungle (EP006) -----------------------------------------
    # Mama Ostrich: 2.6 m, fluffy dark-brown feathers, white wing tips + tail plume, long pink neck/legs,
    # big lashes, PINK flower hat. Warm, worried mum.
    'ostrich': dict(kind='ostrich', female=True, acc='flowerhat'),
    # Chick (Chooza): 0.72 m yellow fluff ball, orange beak/feet, hair curl, rosy cheeks. Copies everything.
    'chick': dict(kind='chick'),
    # ---- rainbow trail (EP007) -------------------------------------------
    # Chamko Magpie: 1.3 m, glossy BLACK head/back/wings with a blue sheen, WHITE tummy + white wing tips,
    # long black tail, grey beak, golden BOTTLE-CAP crown. Greedy for shiny things, sneaky, learns to be kind.
    # ---- football jungle (EP009) -------------------------------------------
    # Silku Snake: 1.35 m standing upright on a 3-ring coil, bright GREEN with dark-green diamond spots, YELLOW belly,
    # big round head with huge eyes, flicking forked red tongue, RED bow tie. The tail tip is his hand.
    # Kind, shy, lonely - everybody is scared of him at first.
    'snake': dict(kind='snake', acc='bowtie'),
    # ---- savanna (EP008) --------------------------------------------------
    # Meeko Meerkat: 1.0 m, slim sandy fur, cream tummy, big dark eye patches, tiny round ears, thin tail with
    # a dark tip, little GREEN scout cap. Lion's biggest fan, laughs a lot, always stands guard on tiptoes.
    'meerkat': dict(kind='meerkat', acc='cap'),
    # ---- bell hill (EP010) ---------------------------------------------------
    # Gappu Elephant: 2.4 m, soft blue-grey, BIG eyes + pink cheeks, RED cap with a yellow button, YELLOW neck
    # bandana. Big, kind, a little forgetful; his trunk is his trumpet and his water hose.
    'gappu': dict(kind='elephant', bigeyes=True, cap=(214, 44, 44), acc=(250, 196, 40),
                  fur=(138, 158, 196), belly=(162, 178, 210), foot=(118, 136, 172)),
    # Chhupa Monkey: PURPLE monkey (lavender face/tummy), ORANGE vest, dark shorts. Sneaky but a caring big brother.
    'chhupa': dict(kind='monkey', fur=(124, 74, 168), belly=(214, 186, 236), legcol=(76, 44, 108), foot=(124, 74, 168),
                   vestc=(246, 150, 40), shortc=(60, 40, 80)),
    # Chhupi: Chhupa's tiny baby sister - small purple monkey with a big YELLOW bow. Sleeps a lot.
    'chhupi': dict(kind='smallmonkey', H=0.8, fur=(150, 104, 190), belly=(226, 204, 244), foot=(150, 104, 190), bow=(250, 210, 50)),
    # ---- city kit (EP011) ----------------------------------------------------
    # Golu Puppy: 0.95 m, light-brown fur, cream muzzle/tummy, dark floppy ears, dark patch over his left eye,
    # BLUE collar with a round gold tag, tongue out when happy, tail always wagging. Chases EVERYTHING.
    'puppy': dict(kind='dog', H=0.95, headR=0.24, collar=(50, 110, 220), patch=(120, 78, 44)),
    # Mama Dog: 1.45 m, same light-brown family colours, RED scarf + pink flower. Warm, worried mum.
    'mamadog': dict(kind='dog', female=True, H=1.45, leg=0.4, bodyH=0.52, bw=0.56, headR=0.27, arm=0.42, limb=0.12,
                    scarf=(214, 50, 60), tongue=False),
    # ---- kite festival (EP012) ---------------------------------------------
    # Kiki Red Panda: 1.0 m, rust-red fur, white face mask + ear rims, dark legs, big ringed tail, YELLOW bow.
    # Tiny, quick, the best kite flier on Windy Hill.
    'redpanda': dict(kind='redpanda', bow=(250, 210, 50)),
    'magpie': dict(kind='parrot', magpie=True, H=1.3, leg=0.3, bodyH=0.48, bw=0.46, headR=0.21, arm=0.4, limb=0.11,
                   fur=(40, 44, 58), belly=(250, 250, 252), foot=(80, 80, 92)),
    # ---- cloud kingdom (EP015) -----------------------------------------------
    # Phuppu: baby cloud, 1.25 m puffy white cloud with big eyes, pink cheeks, tiny puff arms, no legs (floats).
    # Sneezes when scared or tickled -> a little rain shower pours out of him (sp['rain'] windows). Sweet and shy.
    'phuppu': dict(kind='cloud'),
    # Mama Badal: big soft cloud mum (2.0 m), slightly lavender-white, long lashes look via 'female'.
    'mamacloud': dict(kind='cloud', H=2.0, fur=(244, 242, 255), female=True),
    # Chamgu Bat: 1.0 m, purple-grey fur, HUGE pointy ears with pink insides, pig nose, two tiny fangs when he smiles,
    # dark-purple wing membranes from his arms to his hips. Lives in the crystal cave, sees the world upside down.
    'bat': dict(kind='bat'),
    # Baku Goat: 1.6 m mountain goat, cream fur with a brown patch over the right eye, big curled horns, white beard,
    # dark hooves, RED neck scarf with a brass bell. Stubborn: headbutts every problem.
    'goat': dict(kind='goat', acc=(214, 44, 44)),
    # Captain Udaan Eagle: 1.65 m, brown feathers, WHITE head, big yellow hooked beak, yellow feet, white fan tail,
    # navy traffic-police cap with a gold badge, whistle. Strict sky-traffic cop with a kind heart.
    'eagle': dict(kind='eagle', acc='cap'),
    # ---- mystery letter (EP016) --------------------------------------------
    # Pip Hedgehog: 0.95 m, brown spiky back + spike halo around the head, cream face/tummy, pointy snout, pink cheeks.
    # Very shy; curls into a spiky BALL when nervous (sp['ball'] windows) and rolls away. sp['berries'] / sp['letter_stuck'].
    'hedgehog': dict(kind='hedgehog'),
    # Bucky Beaver: 1.25 m, chunky brown, BIG orange front teeth, flat paddle tail, YELLOW hard hat, tool belt. Builds everything.
    'beaver': dict(kind='beaver'),
    # Nutty Squirrel: 0.98 m, rust-orange, giant bushy tail, ear tufts, GREEN neck scarf; hides everything and forgets where
    # (cheeks puff up when full: sp['cheeks'] windows).
    'squirrel': dict(kind='squirrel', acc=(70, 170, 90)),
    # ---- California kit (EP017)
    # Snappy Crocodile: lime-green surfer, orange flower board shorts, seashell necklace, sunglasses on the head,
    # one LOOSE front tooth (sp['wobble'] windows) that comes out at sp['tooth_out'] -> gap tooth.
    'snappy': dict(kind='crocodile', fur=(118, 196, 72), belly=(236, 236, 160), foot=(100, 172, 60), shorts=(250, 128, 40),
                   shades_up=True, snout=True, H=1.85, headR=0.27, bw=0.56),
    # Coco Pigeon: grey city pigeon, purple-green shiny neck, orange eye rings, pink feet, collects shiny things.
    'coco': dict(kind='eagle', bird='pigeon', H=1.15, leg=0.24, bodyH=0.5, bw=0.56, headR=0.24, arm=0.42, limb=0.1,
                 fur=(150, 158, 178), belly=(176, 184, 202), legcol=(150, 158, 178), foot=(240, 130, 130)),
    # Ranger Rex Hawk: red-tailed hawk, brown + cream streaked tummy, park ranger hat, dive-bomber.
    'rex': dict(kind='eagle', bird='hawk', H=1.6, leg=0.34, bodyH=0.6, bw=0.58, headR=0.25, arm=0.55, limb=0.12,
                fur=(136, 88, 52), belly=(236, 214, 178), legcol=(136, 88, 52), foot=(250, 200, 60)),
    # Kiri the Kite (black kite): dark brown, pale streaky head, yellow beak, long FORKED tail, glides in circles.
    'kiri': dict(kind='eagle', bird='kite', H=1.45, leg=0.32, bodyH=0.56, bw=0.52, headR=0.23, arm=0.6, limb=0.11,
                 fur=(96, 68, 52), belly=(120, 88, 66), legcol=(96, 68, 52), foot=(250, 200, 60)),
    # Coco's two chicks: grey fluff balls
    'pchick': dict(kind='chick', H=0.62, fur=(196, 200, 214), belly=(220, 224, 234), legcol=(240, 130, 130), foot=(240, 130, 130)),

    # ---- ship kit (EP018)
    'ollie': dict(kind='otter', stripes=(50, 90, 200), sailor_cap=True),                 # Ollie Otter, deck helper (main)
    'halfbeard': dict(kind='raccoon', pirate=True, boot=-1, patch=1),                    # Captain Halfbeard, the HALF pirate
    'postie': dict(kind='eagle', bird='pigeon', H=1.1, leg=0.24, bodyH=0.48, bw=0.54, headR=0.24, arm=0.42, limb=0.1,
                   fur=(244, 244, 246), belly=(255, 255, 255), legcol=(244, 244, 246), foot=(240, 120, 120), white=True),
    'captainbear': dict(kind='bear', captain=True),                                     # Captain Bruno Bear (captain + baker)
    'granny': dict(kind='turtle', granny=True),                                          # Grandma Turtle (100 years)

    # ---- tiny garden (EP019)
    # Tiki the Ant: red-brown ant, YELLOW hard hat, big striped abdomen. Lifts things 50x his size ("Easy!").
    'tiki': dict(kind='ant', hardhat=True),
    # ---- ant city (EP023 'The Cheese Train') - bright RED ants (not Tiki's red-brown)
    # Rusty: the smallest red ant, BLUE backpack, huge eyes; last in the cheese line; can't stop nibbling the cheese.
    'rusty': dict(kind='ant', H=1.12, headR=0.27, fur=(226, 50, 42), belly=(255, 170, 140), legcol=(176, 36, 30),
                  foot=(140, 30, 26), backpack=(60, 130, 230)),
    # Captain Ruby: leader of the cheese line, red-and-white striped train-conductor cap, toots a CHOO-CHOO whistle.
    'ruby': dict(kind='ant', H=1.38, fur=(214, 40, 48), belly=(255, 160, 150), legcol=(170, 30, 36), foot=(130, 24, 30),
                 conductor=True, female=True),
    # Queen Rosa: queen of Red Ant City - golden crown, little shiny wings, purple cape, gold necklace.
    'rosa': dict(kind='ant', H=1.6, fur=(232, 66, 70), belly=(255, 190, 180), legcol=(186, 46, 52), foot=(150, 36, 40),
                 queen=True, female=True),
    # Milo Mouse: grey mouse with huge pink ears, whiskers and buck teeth; drawn ~3x an ant (actor.grow); always hungry.
    'milo': dict(kind='mouse'),
    # ---- clock tower (EP024 "Don't Look Down!")
    # Bongo Gorilla: big gentle window cleaner, BLUE overalls + YELLOW cap; SCARED OF HEIGHTS (fear puff: sp['puff']).
    'bongo': dict(kind='gorilla', overall=(52, 110, 210), cap=(250, 200, 40)),
    # Kip Koala: tiny brave koala, loves heights, RED scarf, hugs everything.
    'kip': dict(kind='koala', scarf=(226, 50, 50)),
    # Mayor Moose: tall brown moose, black top hat with a red band, red sash with a gold medal.
    'mayor': dict(kind='moose', tophat=True, sash=True),
    # Sheldon the Snail: the garden TAXI - BLUE shell with a checker band + TAXI roof sign. Slow... then TURBO.
    'sheldon': dict(kind='snail', taxi=True, shell=(70, 140, 220)),
    # Grandpa Snail: old snail, brown shell, white brows + moustache, round glasses, red scarf. Knows the garden.
    'grandpa': dict(kind='snail', grandpa=True, H=1.55, shell=(170, 110, 60), shell_r=0.9, fur=(196, 206, 150),
                    belly=(226, 232, 186), legcol=(176, 186, 130), foot=(166, 176, 120), scarf=(210, 50, 50)),
    # Hopz the Grasshopper: bright green, RED headphones. Can't stop hopping when he hears a beat.
    'hopz': dict(kind='hopper', headphones=True),
    # Big Bully Toad: huge olive toad with warts, bulging eyes, sticky tongue. Grumpy - guards the berry bush (his home).
    'toad': dict(kind='toad'),

    # ---- sea kit (EP021)
    # Inky the Octopus: purple, big friendly eyes, 8 curly tentacles - points 8 different ways when asked for directions.
    'inky': dict(kind='octopus'),
    # Pinchy the Crab: red-orange beach crab, eyes on stalks, big claws - pinches everything (pop!).
    'pinchy': dict(kind='crab'),
    # ---- reef kit (EP022)
    # Finn the Clownfish: orange with two white bands (black edges), choreographer of the Shoal Show. Small, bossy, big-hearted.
    'finn': dict(kind='fish', stripes=True, fur=(250, 128, 40), belly=None, legcol=(236, 110, 30), foot=(40, 30, 30)),
    # Bruno the Shark: big blue-grey shark, white belly, huge friendly toothy grin. Hums 'dun-dun' when he is happy.
    'bruno': dict(kind='shark'),
    # Sally the Seahorse: pink seahorse with round glasses, floats, the show announcer.
    'sally': dict(kind='seahorse', glasses=True),
    # Stella the Starfish: coral-orange starfish with a yellow bow, sticks to everything.
    'stella': dict(kind='starfish', bow=(250, 210, 50)),
}


# ---- EP025 Santa's flying ship: jolly round Santa (red suit, long white beard, floppy hat) - things get lost in his beard
CAST['santa'] = dict(kind='santa')


# ---- EP027 runaway stripes: Tiger (his stripes run away) + a shy Chameleon who blends into everything
CAST['tiger'] = dict(kind='tiger')
CAST['chameleon'] = dict(kind='chameleon')


def make_spec(name, **overrides):
    if name not in CAST:
        raise KeyError('unknown cast member %r. Locked cast: %s' % (name, ', '.join(sorted(CAST))))
    d = dict(CAST[name])
    kind = d.pop('kind')
    d.update(overrides)
    return spec(kind, **d)

# EP028 flock (kind 'eagle' + bird=goose|stork|swallow, engine/birdchars.py); Pip = gosling chick with an eggshell cap
CAST['honk'] = dict(kind='eagle', bird='goose', aviator=True, H=1.75, leg=0.36, bodyH=0.6, bw=0.66, headR=0.23, neck=0.26, arm=0.6, limb=0.11,
                    fur=(142, 120, 96), belly=(236, 226, 206), legcol=(60, 56, 54), foot=(60, 56, 54), wingtip=(96, 80, 64))
CAST['gus'] = dict(kind='eagle', bird='goose', H=1.6, leg=0.34, bodyH=0.56, bw=0.62, headR=0.22, neck=0.22, arm=0.55, limb=0.1,
                   fur=(150, 128, 104), belly=(240, 232, 214), legcol=(60, 56, 54), foot=(60, 56, 54), wingtip=(100, 84, 68))
CAST['gwen'] = dict(kind='eagle', bird='goose', H=1.55, leg=0.33, bodyH=0.55, bw=0.6, headR=0.22, neck=0.22, arm=0.54, limb=0.1,
                    fur=(160, 136, 110), belly=(244, 236, 220), legcol=(60, 56, 54), foot=(60, 56, 54), wingtip=(104, 88, 70))
CAST['stella'] = dict(kind='eagle', bird='stork', H=2.0, leg=0.66, bodyH=0.58, bw=0.58, headR=0.21, neck=0.3, arm=0.6, limb=0.09,
                      fur=(248, 248, 246), belly=(252, 252, 252), legcol=(232, 90, 60), foot=(232, 90, 60), wingtip=(40, 40, 44))
CAST['zip'] = dict(kind='eagle', bird='swallow', H=1.0, leg=0.18, bodyH=0.4, bw=0.42, headR=0.19, arm=0.38, limb=0.08,
                   fur=(46, 70, 150), belly=(248, 246, 240), legcol=(60, 50, 50), foot=(60, 50, 50), wingtip=(30, 44, 100))
CAST['pip'] = dict(kind='chick', H=0.66, fur=(246, 214, 92), belly=(252, 236, 160), legcol=(240, 150, 60), foot=(240, 150, 60))
