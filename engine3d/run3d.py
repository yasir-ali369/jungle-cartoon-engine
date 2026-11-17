"""3D CLI.
  python -m engine3d.run3d stories3d/X.py --sheet 1,5,9 [--out f.png]   key moments (640x360 each)
  python -m engine3d.run3d stories3d/X.py --qa                          length + framing check (faces in frame, not under the title)
  python -m engine3d.run3d stories3d/X.py --render [--workers 2]        frames (resumable) -> audio -> out/<name>/<name>_1080p.mp4 + thumbnail
"""
import importlib.util
import math
import multiprocessing as mp
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw

RW, RH = 1440, 810          # render size (upscaled to 1920x1080 by ffmpeg)
FPS = 30


def load(path):
    spec = importlib.util.spec_from_file_location('story3d_mod', path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.build()


def sheet(path, ts, out):
    from .render import Renderer
    s = load(path)
    R = Renderer(640, 360)
    ims = []
    for t in ts:
        im = s.render_frame(t, R)
        ImageDraw.Draw(im).text((6, 6), 't=%.1f' % t, fill=(0, 0, 0))
        ims.append(im)
    cols = 3
    sh = Image.new('RGB', (640 * cols, 360 * ((len(ims) + cols - 1) // cols)))
    for k, im in enumerate(ims):
        sh.paste(im, ((k % cols) * 640, (k // cols) * 360))
    sh.save(out)
    print('sheet ->', out)


def qa(path):
    from .cast3d import HEAD, SIZE
    s = load(path)
    P = []
    if not (240 <= s.duration <= 375):
        P.append('length %.0f s - must be 4:00-6:00' % s.duration)
    titles = [(a, b) for (k, a, b, kw) in s.overlays if k == 'title']
    t = 0.0
    while t < s.duration:
        (ts, kind, on, kw), t0, t1 = s.shot_at(t)
        if kind != 'fixed':
            cam = s.camera(t)
            for n in on:
                a = s.actors[n]
                if a.hidden(t):
                    continue
                hp = a.head_pos(t)
                p = s.project(cam, hp, 1920, 1080)
                if p is None or not (40 < p[0] < 1880 and 30 < p[1] < 1050):
                    P.append('%.1fs %s: face out of frame (shot %s at %.1f)' % (t, n, kind, ts))
                elif any(a0 <= t < b0 for (a0, b0) in titles) and p[1] < 150:
                    P.append('%.1fs %s: face under the title banner' % (t, n))
        t += 0.5
    if getattr(s, 'collide', False):
        # characters walking through PROPS = a story mistake -> bend the path; body-to-body bumps get a sound automatically
        for (tc, a, b) in s.contacts():
            if a in s.actors and b in s.actors:
                print('BUMP %.1fs %s <-> %s (pushed apart + bump sound; use s.touch() if the contact is wanted)' % (tc, a, b))
            else:
                P.append('%.1fs %s walks into the solid prop %s - bend the path around it' % (tc, a if a in s.actors else b,
                                                                                            b if a in s.actors else a))
    else:
        P.append('s.collide is off - set s.collide = True (+ s.solid(...) for every prop) in new episodes')
    subs = [k for (k, a, b, kw) in s.overlays if k in ('sub', 'subfull')]
    if subs.count('sub') < 2 or 'subfull' not in subs:
        P.append('subscribe: need 2 pop-ups + 1 full-screen')
    for p in P[:60]:
        print('PROBLEM:', p)
    print('QA %s: %d problems' % ('OK' if not P else 'FAILED', len(P)))
    return P


def _worker(args):
    path, idx, outdir = args
    from .render import Renderer
    s = load(path)
    R = Renderer(RW, RH)
    for i in idx:
        fn = os.path.join(outdir, 'f%05d.png' % i)
        if os.path.exists(fn):
            continue
        s.render_frame(i / FPS, R).save(fn + '.tmp.png', compress_level=1)
        os.replace(fn + '.tmp.png', fn)
    return len(idx)


def build_audio3d(path, wav, ep_name=None):
    s = load(path)
    s.ep_name = ep_name
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from engine import Story
    from engine.audio import build_audio
    a = Story(s.title_text, duration=s.duration, seed=s.seed)
    a.location(0.0, name='3d', sky='day', ground='grass', seed=1)
    a.music_fx = True
    a.music_flow = True
    a.FLOW_MIN = 6.0
    a.soft_bass = True
    a.music_lib = s.music_lib
    a.ep_name = getattr(s, 'ep_name', None)
    if getattr(s, 'collide', False):
        s.auto_bumps()
    for (t, n, g) in s.sfx_list:
        a.sfx(t, n, g)
    for (t, mood, kw) in s.music_list:
        a.music(t, mood, **kw)
    build_audio(a, wav)
    if a.ep_name and getattr(a, 'lib_used', None):
        from engine.musiclib import log_episode
        log_episode(a.ep_name, a.lib_used)
        print('MUSIC LIBRARY tracks:', ', '.join(a.lib_used))


def render(path, workers=2):
    name = os.path.splitext(os.path.basename(path))[0]
    outdir = os.path.join('out', name)
    fdir = os.path.join(outdir, 'frames')
    os.makedirs(fdir, exist_ok=True)
    s = load(path)
    s.ep_name = name
    n = int(round(s.duration * FPS))
    wav = os.path.join(outdir, 'audio.wav')
    if not os.path.exists(wav):
        ctx = mp.get_context('spawn')
        pa = ctx.Process(target=build_audio3d, args=(path, wav, name))
        pa.start()
        pa.join()
    jobs = [(path, list(range(k, n, workers)), fdir) for k in range(workers)]
    ctx = mp.get_context('spawn')
    with ctx.Pool(workers) as pool:
        pool.map(_worker, jobs)
    mp4 = os.path.join(outdir, name + '_master.mp4')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(fdir, 'f%05d.png'), '-i', wav,
                    '-vf', 'scale=1920:1080:flags=lanczos', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '160k', '-shortest', mp4], check=True)
    thumb(path, s, outdir, name)
    print('done ->', mp4)


def thumb(path, s, outdir, name):
    from .render import Renderer
    from PIL import ImageFont
    if not s.thumb:
        return
    t, text, sub = s.thumb
    ov = list(s.overlays)
    s.overlays = [o for o in ov if o[0] in ('stars', 'zzz')]
    im = s.render_frame(t, Renderer(1280, 720))
    s.overlays = ov
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 96)
    tw = d.textlength(text, font=f)
    d.text(((1280 - tw) / 2, 34), text, font=f, fill=(255, 220, 50), stroke_width=9, stroke_fill=(40, 20, 20))
    f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 48)
    tw = d.textlength(sub, font=f2)
    d.text(((1280 - tw) / 2, 630), sub, font=f2, fill=(255, 255, 255), stroke_width=6, stroke_fill=(30, 60, 30))
    d.rectangle((0, 0, 1279, 719), outline=(255, 215, 40), width=10)
    im.save(os.path.join(outdir, name + '_thumbnail.jpg'), quality=92)


if __name__ == '__main__':
    path = sys.argv[1]
    args = sys.argv[2:]
    if '--sheet' in args:
        ts = [float(v) for v in args[args.index('--sheet') + 1].split(',')]
        out = args[args.index('--out') + 1] if '--out' in args else 'sheet3d.png'
        sheet(path, ts, out)
    elif '--qa' in args:
        sys.exit(1 if qa(path) else 0)
    elif '--render' in args:
        w = int(args[args.index('--workers') + 1]) if '--workers' in args else 2
        render(path, w)
    elif '--thumb' in args:
        s = load(path)
        name = os.path.splitext(os.path.basename(path))[0]
        os.makedirs(os.path.join('out', name), exist_ok=True)
        thumb(path, s, os.path.join('out', name), name)
