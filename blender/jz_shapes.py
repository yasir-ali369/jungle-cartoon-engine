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
