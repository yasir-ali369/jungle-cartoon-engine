"""PRE-FLIGHT CHECK - runs automatically before every `--render` (owner's wish, EP023+: "check before making the video
that space / memory won't be a problem"). A failed check stops the render BEFORE any time is spent.

  python -m engine.preflight stories/epNNN_x.py          # run it by hand

Checks:
  1. free disk space in out/ (a render needs ~1 GB: audio 90 MB + master ~300 MB + delivery + temp)
  2. free memory (each render worker needs ~0.5 GB, the audio build ~2.5 GB in its own process)
  3. MEMORY-LEAK TEST: renders 3 x 20 consecutive full-quality frames at the start / middle / end of the story and
     measures how much memory grows. A leak (like the EP022 coral bug, ~20 MB per frame) is caught here in ~20 s.
  4. GitHub `videos` branch storage (publish deletes the oldest videos by itself above ~950 MB - this just reports).
"""
import os, shutil, sys, time

NEED_DISK_GB = 2.0
NEED_RAM_GB = 2.5
LEAK_MB_PER_FRAME = 4.0


def _rss_mb():
    return int(open('/proc/self/statm').read().split()[1]) * 4096 / 1e6


def _mem_available_gb():
    for line in open('/proc/meminfo'):
        if line.startswith('MemAvailable:'):
            return int(line.split()[1]) / 1e6
    return 99.0


def run(path, outdir='out', quick=False):
    """returns (ok, report_lines)"""
    rep, ok = [], True
    os.makedirs(outdir, exist_ok=True)
    free = shutil.disk_usage(outdir).free / 1e9
    if free < NEED_DISK_GB:
        ok = False
        rep.append('FAIL disk: only %.1f GB free (need %.1f GB) - delete old out/*_master.mp4 / audio.wav files' % (free, NEED_DISK_GB))
    else:
        rep.append('ok   disk: %.1f GB free' % free)
    mem = _mem_available_gb()
    if mem < NEED_RAM_GB:
        ok = False
        rep.append('FAIL memory: only %.1f GB available (need %.1f GB) - stop other renders/processes first' % (mem, NEED_RAM_GB))
    else:
        rep.append('ok   memory: %.1f GB available' % mem)
    if not quick:
        from .run import _init, _work
        import gc
        _init(path, 1080, 1.5)
        from . import run as R
        dur = R._STORY.duration
        worst = 0.0
        for frac in (0.03, 0.5, 0.93):
            k0 = int(dur * frac * 30)
            for k in range(k0, k0 + 4):
                _work(k)
            gc.collect()
            m0 = _rss_mb()
            for k in range(k0 + 4, k0 + 24):
                _work(k)
            gc.collect()
            worst = max(worst, (_rss_mb() - m0) / 20.0)
        if worst > LEAK_MB_PER_FRAME:
            ok = False
            rep.append('FAIL memory leak: memory grows %.1f MB per frame - the render would run out of memory. '
                       'Find the element that keeps frames alive (recursive closures, unbounded caches) before rendering.' % worst)
        else:
            rep.append('ok   leak test: %.1f MB per frame' % worst)
    try:
        from .publish import storage_report
        _, tot = storage_report()
        rep.append('ok   GitHub videos branch: %.0f MB used (old videos are deleted automatically above ~950 MB)' % tot)
    except Exception as e:
        rep.append('info GitHub storage not checked (%s)' % str(e)[:80])
    return ok, rep


if __name__ == '__main__':
    t0 = time.time()
    ok, rep = run(sys.argv[1])
    for r in rep:
        print(r)
    print('PREFLIGHT %s (%.0f s)' % ('OK' if ok else 'FAILED', time.time() - t0))
    sys.exit(0 if ok else 1)
