"""Pure shape data of the Blender cast (no bpy here, so the proportions can be previewed without Blender:
python blender/preview_shapes.py).  Characters face -y, x = their left/right, z = up, metres.

joints: {name: ((x, y, z), (radius_x, radius_y))}
bones:  (bone, parent, head_joint, tail_joint[, skin(True/False)[, 'noweight']])
"""


def dune():
    """Dune the Bactrian camel - a 4-legged camel like the owner's reference: barrel body, TWO clear humps, thick S-neck
    going forward + up, long legs with knobbly knees and big soft feet, thin tail with a tuft. Fluffy fur everywhere."""
    J = {
        'pelvis': ((0, 0.20, 1.02), (0.34, 0.34)),
        'belly': ((0, -0.04, 0.98), (0.38, 0.38)),
        'chest': ((0, -0.30, 1.03), (0.33, 0.33)),
        'rump': ((0, 0.42, 1.02), (0.26, 0.26)),
        'h1': ((0, -0.15, 1.30), (0.19, 0.19)), 'h1t': ((0, -0.15, 1.47), (0.10, 0.10)),
        'h2': ((0, 0.22, 1.28), (0.19, 0.19)), 'h2t': ((0, 0.23, 1.44), (0.10, 0.10)),
        'neck0': ((0, -0.52, 1.12), (0.21, 0.21)), 'neck1': ((0, -0.67, 1.31), (0.165, 0.165)),
        'neck2': ((0, -0.72, 1.55), (0.135, 0.135)), 'headb': ((0, -0.73, 1.72), (0.11, 0.11)),
        't1': ((0, 0.62, 1.08), (0.035, 0.035)), 't2': ((0, 0.70, 0.82), (0.025, 0.025)),
    }
    for s, x in (('L', 1), ('R', -1)):
        J.update({
            'fsh' + s: ((x * 0.17, -0.30, 0.86), (0.15, 0.15)), 'fkn' + s: ((x * 0.18, -0.32, 0.46), (0.078, 0.078)),
            'fan' + s: ((x * 0.18, -0.30, 0.11), (0.055, 0.055)), 'fto' + s: ((x * 0.18, -0.38, 0.045), (0.075, 0.045)),
            'hsh' + s: ((x * 0.18, 0.36, 0.86), (0.17, 0.17)), 'hkn' + s: ((x * 0.18, 0.42, 0.47), (0.08, 0.08)),
            'han' + s: ((x * 0.18, 0.37, 0.11), (0.055, 0.055)), 'hto' + s: ((x * 0.18, 0.29, 0.045), (0.075, 0.045)),
        })
    B = [('root', None, 'pelvis', 'belly'), ('chest', 'root', 'belly', 'chest'), ('rump', 'root', 'pelvis', 'rump'),
         ('hump', 'chest', 'belly', 'h1', False, 'noweight'), ('humptop', 'hump', 'h1', 'h1t', False, 'noweight'),
         ('hump2', 'root', 'pelvis', 'h2', False, 'noweight'), ('hump2top', 'hump2', 'h2', 'h2t', False, 'noweight'),   # humps = fluffy balls on these bones
         ('neck0', 'chest', 'chest', 'neck0'), ('neck1', 'neck0', 'neck0', 'neck1'), ('neck2', 'neck1', 'neck1', 'neck2'),
         ('head', 'neck2', 'neck2', 'headb'), ('tail1', 'rump', 'rump', 't1'), ('tail2', 'tail1', 't1', 't2')]
    for s in 'LR':
        B += [('fsh' + s, 'chest', 'chest', 'fsh' + s, True, 'noweight'), ('fleg' + s, 'fsh' + s, 'fsh' + s, 'fkn' + s),
              ('fshin' + s, 'fleg' + s, 'fkn' + s, 'fan' + s), ('ffoot' + s, 'fshin' + s, 'fan' + s, 'fto' + s),
              ('hsh' + s, 'root', 'pelvis', 'hsh' + s, True, 'noweight'), ('hleg' + s, 'hsh' + s, 'hsh' + s, 'hkn' + s),
              ('hshin' + s, 'hleg' + s, 'hkn' + s, 'han' + s), ('hfoot' + s, 'hshin' + s, 'han' + s, 'hto' + s)]
    # fur length per bone (x the max length): long fluffy humps / neck / thighs, short on shins + head, none on feet
    FUR = dict(hump=1.0, humptop=1.0, hump2=1.0, hump2top=1.0, neck0=0.95, neck1=0.85, neck2=0.6, chest=0.8, root=0.75,
               rump=0.75, head=0.25, tail1=0.3, tail2=0.5)
    for s in 'LR':
        FUR.update({'fleg' + s: 0.7, 'hleg' + s: 0.7, 'fshin' + s: 0.22, 'hshin' + s: 0.22, 'ffoot' + s: 0.0, 'hfoot' + s: 0.0})
    return J, B, FUR


def pebble():
    """Pebble the penguin - sleek like the owner's reference: a tall egg body (widest low), the head flows into the body
    (no neck dip), long thin flippers hanging along the sides, short legs, pointed tail."""
    J = {'pelvis': ((0, 0, 0.17), (0.17, 0.165)), 'belly': ((0, 0, 0.31), (0.195, 0.19)), 'chest': ((0, 0, 0.47), (0.165, 0.16)),
         'neck': ((0, 0, 0.59), (0.14, 0.14)), 'headc': ((0, -0.01, 0.71), (0.135, 0.135)),
         'tail': ((0, 0.17, 0.08), (0.05, 0.02)), 'tailt': ((0, 0.27, 0.02), (0.012, 0.006))}
    for s, x in (('L', 1), ('R', -1)):
        J.update({'sh' + s: ((x * 0.15, 0.0, 0.5), (0.03, 0.03)), 'fl' + s: ((x * 0.2, 0.01, 0.33), (0.03, 0.03)),
                  'fl2' + s: ((x * 0.215, 0.02, 0.17), (0.02, 0.02)), 'leg' + s: ((x * 0.08, -0.02, 0.05), (0.04, 0.04))})
    B = [('root', None, 'pelvis', 'belly'), ('chest', 'root', 'belly', 'chest'), ('neck', 'chest', 'chest', 'neck'),
         ('head', 'neck', 'neck', 'headc'), ('tail', 'root', 'pelvis', 'tail'), ('tailt', 'tail', 'tail', 'tailt')]
    for s in 'LR':
        B += [('sh_c' + s, 'chest', 'chest', 'sh' + s, False, 'noweight'), ('flip' + s, 'sh_c' + s, 'sh' + s, 'fl' + s, False, 'noweight'),
              ('flip2' + s, 'flip' + s, 'fl' + s, 'fl2' + s, False, 'noweight'), ('leg' + s, 'root', 'pelvis', 'leg' + s)]
    return J, B, {}


def _biped(J, pel, arms, legs, tail):
    """shared biped bone list: spine root->chest->neck->head, arms (shoulder pad, upper, fore, hand), legs, a tail chain"""
    B = [('root', None, 'pelvis', 'belly'), ('chest', 'root', 'belly', 'chest'), ('neck', 'chest', 'chest', 'neck'),
         ('head', 'neck', 'neck', 'headc')]
    for s in 'LR':
        B += [('sh_c' + s, 'chest', 'chest', 'sh' + s, True, 'noweight'), ('arm' + s, 'sh_c' + s, 'sh' + s, 'el' + s),
              ('farm' + s, 'arm' + s, 'el' + s, 'wr' + s), ('hand' + s, 'farm' + s, 'wr' + s, 'hd' + s),
              ('hip_c' + s, 'root', 'pelvis', 'hip' + s, True, 'noweight'), ('thigh' + s, 'hip_c' + s, 'hip' + s, 'kn' + s),
              ('shin' + s, 'thigh' + s, 'kn' + s, 'an' + s), ('foot' + s, 'shin' + s, 'an' + s, 'ft' + s)]
    prev, pj = 'root', 'pelvis'
    for i, tj in enumerate(tail):
        B.append(('tail%d' % (i + 1), prev, pj, tj))
        prev, pj = 'tail%d' % (i + 1), tj
    return B


def leo():
    """Leo the lion (fable cast, owner's lion reference): chubby golden lion standing on 2 legs, BIG round belly, the
    mane is a shaggy RING around the face + neck (not piled on the head), small round ears on top, brown belt, tail tuft.
    ~1.35 m tall."""
    J = {'pelvis': ((0, 0.0, 0.52), (0.25, 0.23)), 'belly': ((0, -0.04, 0.70), (0.34, 0.32)),
         'chest': ((0, 0.0, 0.92), (0.27, 0.24)), 'neck': ((0, 0.0, 1.04), (0.17, 0.16)),
         'headc': ((0, -0.02, 1.16), (0.12, 0.12)),
         't1': ((0, 0.24, 0.48), (0.045, 0.045)), 't2': ((0, 0.46, 0.40), (0.035, 0.035)),
         't3': ((0, 0.62, 0.52), (0.028, 0.028)), 't4': ((0, 0.66, 0.68), (0.024, 0.024))}
    for s, x in (('L', 1), ('R', -1)):
        J.update({'sh' + s: ((x * 0.25, 0.0, 0.97), (0.1, 0.1)), 'el' + s: ((x * 0.37, -0.03, 0.77), (0.085, 0.085)),
                  'wr' + s: ((x * 0.41, -0.07, 0.60), (0.072, 0.072)), 'hd' + s: ((x * 0.42, -0.09, 0.53), (0.06, 0.06)),
                  'hip' + s: ((x * 0.14, 0.0, 0.48), (0.13, 0.13)), 'kn' + s: ((x * 0.16, -0.03, 0.27), (0.105, 0.105)),
                  'an' + s: ((x * 0.16, 0.0, 0.09), (0.085, 0.085)), 'ft' + s: ((x * 0.16, -0.1, 0.05), (0.08, 0.05))})
    B = _biped(J, 'pelvis', 1, 1, ['t1', 't2', 't3', 't4'])
    FUR = dict(root=0.6, chest=0.6, neck=0.8, head=0.5)
    return J, B, FUR


def pip():
    """Pip the mouse (fable cast): tiny, ~0.42 m - big round head, huge round ears, long pointy snout with a pink nose,
    whiskers, buck teeth, slim body, long thin curling tail."""
    J = {'pelvis': ((0, 0.0, 0.115), (0.08, 0.075)), 'belly': ((0, -0.012, 0.17), (0.095, 0.088)),
         'chest': ((0, 0.0, 0.235), (0.075, 0.07)), 'neck': ((0, 0.0, 0.28), (0.05, 0.05)),
         'headc': ((0, -0.01, 0.31), (0.045, 0.045)),
         't1': ((0, 0.085, 0.085), (0.016, 0.016)), 't2': ((0, 0.19, 0.05), (0.012, 0.012)),
         't3': ((0, 0.29, 0.09), (0.009, 0.009)), 't4': ((0, 0.33, 0.17), (0.006, 0.006)), 't5': ((0, 0.3, 0.22), (0.004, 0.004))}
    for s, x in (('L', 1), ('R', -1)):
        J.update({'sh' + s: ((x * 0.068, 0.0, 0.25), (0.026, 0.026)), 'el' + s: ((x * 0.105, -0.02, 0.2), (0.021, 0.021)),
                  'wr' + s: ((x * 0.118, -0.04, 0.155), (0.018, 0.018)), 'hd' + s: ((x * 0.12, -0.05, 0.138), (0.016, 0.016)),
                  'hip' + s: ((x * 0.05, 0.0, 0.1), (0.042, 0.042)), 'kn' + s: ((x * 0.055, -0.022, 0.06), (0.032, 0.032)),
                  'an' + s: ((x * 0.055, 0.0, 0.025), (0.024, 0.024)), 'ft' + s: ((x * 0.055, -0.045, 0.014), (0.026, 0.014))})
    B = _biped(J, 'pelvis', 1, 1, ['t1', 't2', 't3', 't4', 't5'])
    return J, B, {}


def toon(h=1.0, belly=1.0, chest=1.0, limb=1.0, leg=1.0, arm=1.0, tail=None, fur=None):
    """generic FUNNY biped (stands on 2 legs, 2 arms with hands): short legs, round belly, room for a BIG head on 'headc'.
    h = overall scale (1.0 = ~1 m to the neck top), belly/chest = body roundness, limb = limb thickness, leg/arm = length.
    tail = list of (y, z, r) points behind the pelvis (unscaled, multiplied by h). Faces -Y."""
    L = 0.31 * leg                                     # hip -> ankle drop
    pz = 0.07 + L + 0.02                               # pelvis height
    J = {'pelvis': ((0, 0.0, pz), (0.17 * belly, 0.16 * belly)),
         'belly': ((0, -0.03 * belly, pz + 0.13), (0.22 * belly, 0.21 * belly)),
         'chest': ((0, 0.0, pz + 0.29), (0.17 * chest, 0.155 * chest)),
         'neck': ((0, 0.0, pz + 0.39), (0.1 * chest, 0.1 * chest)),
         'headc': ((0, -0.01, pz + 0.46), (0.075, 0.075))}
    sz = pz + 0.33
    for s, x in (('L', 1), ('R', -1)):
        J.update({'sh' + s: ((x * 0.17 * chest, 0.0, sz), (0.06 * limb, 0.06 * limb)),
                  'el' + s: ((x * (0.17 * chest + 0.08 * arm), -0.02, sz - 0.14 * arm), (0.05 * limb, 0.05 * limb)),
                  'wr' + s: ((x * (0.17 * chest + 0.11 * arm), -0.05, sz - 0.27 * arm), (0.042 * limb, 0.042 * limb)),
                  'hd' + s: ((x * (0.17 * chest + 0.115 * arm), -0.06, sz - 0.32 * arm), (0.036 * limb, 0.036 * limb)),
                  'hip' + s: ((x * 0.095 * belly, 0.0, pz - 0.03), (0.085 * limb, 0.085 * limb)),
                  'kn' + s: ((x * 0.105 * belly, -0.02, 0.07 + L * 0.5), (0.068 * limb, 0.068 * limb)),
                  'an' + s: ((x * 0.105 * belly, 0.0, 0.07), (0.056 * limb, 0.056 * limb)),
                  'ft' + s: ((x * 0.105 * belly, -0.07, 0.035), (0.055 * limb, 0.035 * limb))})
    tj = []
    for i, (ty, tz, tr) in enumerate(tail or []):
        J['t%d' % (i + 1)] = ((0, ty, tz), (tr, tr))
        tj.append('t%d' % (i + 1))
    J = {k: (tuple(c * h for c in p), tuple(r * h for r in rr)) for k, (p, rr) in J.items()}
    B = _biped(J, 'pelvis', 1, 1, tj)
    return J, B, (fur or {})
