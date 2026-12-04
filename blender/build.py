"""Assemble one Blender episode script from the parts (run in the repo, NOT in Blender):
    python blender/build.py oasis        -> blender/ep_oasis_render.py  (copy it to D:\\JungleZone3D as dune_test.py)
Parts: parts/core.py (materials, Rig, Face, fur, cast) + parts/life.py (acting helpers) + world kit + props/fx + episode + tail."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EPISODES = {
    'oasis': dict(parts=['core.py', 'life.py', 'oasis_world.py', 'fx_props.py', 'ep_oasis.py', 'tail.py'],
                  pre="EP_FRAMES = 'frames_oasis_v13'\nEP_FPS = 24\nEP_SAMPLES = 20\nEP_DUR = 296.0\nEP_NAME = 'JZ_Ep1_Oasis'\nEP_EXPOSURE = -0.3\nEP_SOUND = 'soundtrack_oasis.mp3'\n"),
    # character design sheets (0_DESIGN.bat): core + cast part + design tail; output -> D:\\JungleZone3D\\design_test.py
    'fables': dict(parts=['core.py', 'cast_fables.py', 'design_tail.py'], out='design_fables_render.py',
                   pre="EP_FRAMES = 'design_fables_v1'\nEP_DUR = 4.0\nEP_NAME = 'JZ_design_fables'\nEP_EXPOSURE = -0.2\nEP_SOUND = ''\n"
                       "DESIGN_CAST = None  # set after the cast part (see the tail)\n"),
    'cast': dict(parts=['core.py', 'cast_fables.py', 'cast_common.py', 'design_tail.py'], out='design_cast_render.py',
                 pre="EP_FRAMES = 'design_cast_v1'\nEP_DUR = 4.0\nEP_NAME = 'JZ_design_cast'\nEP_EXPOSURE = -0.2\nEP_SOUND = ''\n"),
}


def build(key):
    ep = EPISODES[key]
    src = '# AUTO-BUILT by blender/build.py from blender/parts/* - edit the parts, not this file\n' + ep['pre']
    for p in ep['parts']:
        src += '\n# ' + '=' * 30 + ' part: ' + p + '\n' + open(os.path.join(HERE, 'parts', p), encoding='utf-8').read()
    out = os.path.join(HERE, ep.get('out', 'ep_%s_render.py' % key))
    open(out, 'w', encoding='utf-8').write(src)
    compile(src, out, 'exec')
    print('built', out, len(src.splitlines()), 'lines')
    return out


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else 'oasis')
