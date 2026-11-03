"""Command line entry.

  python -m engine.run stories/ep002_x.py --sheet 0,4,8,12      contact sheet of frames (for checking)
  python -m engine.run stories/ep002_x.py --frame 12.5          one full-size frame
  python -m engine.run stories/ep002_x.py --check               visibility check of focused characters
  python -m engine.run stories/ep002_x.py --render              full video + thumbnail into out/<story>/
"""
import argparse, importlib.util, os, subprocess, sys, time, json
from multiprocessing import Pool

_STORY = None
_ARGS = None


def load(path):
    spec = importlib.util.spec_from_file_location('story_mod', path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    st = m.build()
    b = os.path.basename(path)
    if b.startswith('ep') and getattr(st, 'ep_name', None) is None:
        st.ep_name = b[:5]
    return st


def _init(path, res, ss):
    global _STORY, _ARGS
    _STORY = load(path)
    _ARGS = (res, ss)


def _work(i):
    res, ss = _ARGS
    if i % 30 == 0:
        import gc
        gc.collect()          # safety net: any reference cycle holding a frame canvas is freed at least once a second
    t = i / 30.0
    w = 1920 if res == 1080 else (1280 if res == 720 else 3840)
    return _STORY.render_frame(t, out_w=w, ss=ss).tobytes()


def sheet(story, times, out):
    from PIL import Image, ImageDraw
    tiles = []
    for t in times:
        im = story.render_frame(t, out_w=640, ss=1.0)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 78, 20], fill=(0, 0, 0))
        d.text((4, 4), 't=%.2f' % t, fill=(255, 255, 0))
        tiles.append(im)
    cols = 2
    rows = (len(tiles) + 1) // 2
    sh = Image.new('RGB', (640 * cols, 360 * rows))
    for i, im in enumerate(tiles):
        sh.paste(im, ((i % cols) * 640, (i // cols) * 360))
    sh.save(out)
    print('sheet ->', out)


def check(story, step=0.5):
    """warn when a character named in the current shot is out of frame"""
    bad = []
    t = 0.0
    while t < story.duration:
        idx = 0
        for i, sh in enumerate(story.shots):
            if sh.t <= t:
                idx = i
        sh = story.shots[idx] if story.shots else None
        if sh and sh.on:
            for n in sh.on:
                if n in story.cast and not story.visible(t, n):
                    bad.append((round(t, 2), n))
        t += step
    if bad:
        print('OUT OF FRAME:', bad[:60])
    else:
        print('check ok: all focused characters stay in frame')
    issues = story.logic_check()
    if issues:
        print('LOGIC PROBLEMS (fix before rendering):')
        for i in issues[:60]:
            print('  -', i)
    else:
        print('logic ok: nobody walks on water or through solid objects')
    return bad + issues


def encode_delivery(master, out, dur, max_mb):
    size = os.path.getsize(master) / 1e6
    if size <= max_mb:
        subprocess.run(['cp', master, out], check=True)
        return
    total_kbps = (max_mb * 8 * 1000) / dur * 0.96
    vk = int(total_kbps - 160)
    base = ['ffmpeg', '-y', '-loglevel', 'error', '-i', master, '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation',
            '-b:v', '%dk' % vk, '-pix_fmt', 'yuv420p']
    log = out + '.2pass'
    subprocess.run(base + ['-pass', '1', '-passlogfile', log, '-an', '-f', 'mp4', '/dev/null'], check=True)
    subprocess.run(base + ['-pass', '2', '-passlogfile', log, '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', out], check=True)
    for f in os.listdir(os.path.dirname(out) or '.'):
        if f.startswith(os.path.basename(log)):
            os.remove(os.path.join(os.path.dirname(out) or '.', f))


def _build_audio(path, wav):
    from .audio import build_audio
    st = load(path)
    build_audio(st, wav)
    if st.ep_name and (getattr(st, 'music_lib', 0) or st.lib_used):
        from .musiclib import log_episode
        log_episode(st.ep_name, st.lib_used)      # docs/MUSIC_LOG.md - next episodes avoid these tracks
        print('MUSIC LIBRARY tracks:', ', '.join(st.lib_used) or '-')


def render(path, story, res=1080, ss=1.5, workers=None, max_mb=29.0, outdir=None):
    from .audio import build_audio
    name = os.path.splitext(os.path.basename(path))[0]
    outdir = outdir or os.path.join('out', name)
    os.makedirs(outdir, exist_ok=True)
    wav = os.path.join(outdir, 'audio.wav')
    if not os.environ.get('SKIP_PREFLIGHT'):
        # PRE-FLIGHT (owner's wish): check disk, memory and a memory-leak test BEFORE spending time on the render.
        # Runs in its own process so the test frames don't stay in this process' memory.
        r = subprocess.run([sys.executable, '-m', 'engine.preflight', path])
        if r.returncode != 0:
            raise SystemExit('PREFLIGHT FAILED - render not started (see the lines above)')
    # build the audio in its OWN process: the mix uses ~2-3 GB, and render workers forked from a big parent copy that memory
    # (EP022: the render was killed for running out of memory). Workers are started with 'spawn' for the same reason.
    import multiprocessing as mp
    ctx = mp.get_context('spawn')
    pa = ctx.Process(target=_build_audio, args=(path, wav))
    pa.start()
    pa.join()
    if pa.exitcode != 0:
        raise SystemExit('audio build failed')
    n = int(story.duration * 30)
    w = 1920 if res == 1080 else (1280 if res == 720 else 3840)
    h = w * 9 // 16
    master = os.path.join(outdir, name + '_master.mp4')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (w, h),
                           '-r', '30', '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-tune', 'animation',
                           '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
                           master], stdin=subprocess.PIPE)
    t0 = time.time()
    workers = workers or os.cpu_count() or 2
    # frames are rendered in small BATCHES so finished frames never pile up in memory while ffmpeg is busy
    # (an unbounded imap queued ~6 MB per frame and got the render killed for running out of memory - EP022)
    batch = max(8, workers * 6)
    with ctx.Pool(workers, initializer=_init, initargs=(path, res, ss)) as pool:
        k = 0
        for b0 in range(0, n, batch):
            for buf in pool.imap(_work, range(b0, min(n, b0 + batch)), chunksize=2):
                ff.stdin.write(buf)
                if k % 300 == 0:
                    el = time.time() - t0
                    eta = el / max(k, 1) * (n - k)
                    print('frame %d/%d  %.0fs elapsed  ~%.0fs left' % (k, n, el, eta), flush=True)
                k += 1
    ff.stdin.close()
    ff.wait()
    final = os.path.join(outdir, name + '_%dp.mp4' % res)
    encode_delivery(master, final, story.duration, max_mb)
    if story.thumb:
        story.thumbnail_image(1280).save(os.path.join(outdir, name + '_thumbnail.jpg'), quality=92)
    print('done in %.0fs ->' % (time.time() - t0), final, '%.1f MB' % (os.path.getsize(final) / 1e6))
    return final


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('story')
    ap.add_argument('--sheet')
    ap.add_argument('--frame', type=float)
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--render', action='store_true')
    ap.add_argument('--thumb', action='store_true')
    ap.add_argument('--res', type=int, default=1080)
    ap.add_argument('--ss', type=float, default=1.5)
    ap.add_argument('--max-mb', type=float, default=29.0)
    ap.add_argument('--out')
    a = ap.parse_args()
    story = load(a.story)
    name = os.path.splitext(os.path.basename(a.story))[0]
    out = a.out
    if a.sheet:
        times = [float(x) for x in a.sheet.split(',')]
        sheet(story, times, out or 'sheet_%s.png' % name)
    if a.frame is not None:
        im = story.render_frame(a.frame, out_w=1920, ss=a.ss)
        im.save(out or 'frame_%s_%.2f.png' % (name, a.frame))
    if a.check:
        check(story)
    if a.thumb:
        story.thumbnail_image(1280).save(out or 'thumb_%s.jpg' % name, quality=92)
    if a.render:
        render(a.story, story, a.res, a.ss, max_mb=a.max_mb, outdir=out)


if __name__ == '__main__':
    main()
