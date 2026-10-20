"""LOCKED CHARACTER BIBLE.
These designs must never change between episodes. Use Story.add('<name>') to put them in a scene.
Extras for the background crowd can be any species via Story.extra(...)."""
from .characters import spec

CAST = {
    # ---- main cast -------------------------------------------------------
    # Monkey: 1.25 m, chestnut fur, tan face/belly, faded GREEN vest, dark-brown shorts, no shoes. Cheeky, confident.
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
}


def make_spec(name, **overrides):
    if name not in CAST:
        raise KeyError('unknown cast member %r. Locked cast: %s' % (name, ', '.join(sorted(CAST))))
    d = dict(CAST[name])
    kind = d.pop('kind')
    d.update(overrides)
    return spec(kind, **d)
