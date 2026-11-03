"""REAL MUSIC LIBRARY (owner's wish, EP023+): free YouTube Audio Library tracks ("attribution not required") mixed with the
engine's procedural music, so every video sounds richer and never the same.

The mp3s live on the repo's `music` branch (NOT main - keeps clones small). They are fetched automatically into
music_cache/ (git-ignored) the first time a story needs them.

In a story:
    s.music_lib = 0.5                     # ~50 % of the music sections become real tracks (the rest stays procedural)
    s.music(t, 'chase', lib=True)         # force a library track for this section (category picked from the mood)
    s.music(t, 'party', lib='Fun Vibe')   # force one exact track (title or file name)
    s.music(t, 'sneaky', lib=False)       # force procedural music for this section

How it plays (engine/audio.build_audio):
  * mood -> category (happy, silly, funky, party, adventure, heroic, chase, sneaky, calm), see CAT_OF_MOOD
  * max 8 different tracks per episode, each plays at most twice (another part of the song, never in neighbouring
    sections) and never if it was used in the last 3 episodes (docs/MUSIC_LOG.md)
  * it starts on a strong beat in a loud part of the song (no quiet intros), fades in 0.35 s / out 0.6 s, and long
    sections jump to another loud part on a beat (crossfade) so it never feels like one song running on
  * loudness matched to the procedural music, ducked under sound effects so the gags stay clear
  * cartoon-friendly sound (owner's wish): club / heavy-bass tracks are marked skip in library.json and never used, and
    every track (and the procedural music, s.soft_bass) gets its deep bass softened (soft_bass)
  * the procedural transition fills (tom fill, harp, pizzicato...) still play at every change

CLI:
    python -m engine.musiclib                       # list the library
    python -m engine.musiclib stories/epNNN_x.py    # show which track plays where (the render logs it in MUSIC_LOG.md)
"""
import json, os, random, re, subprocess, sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'music_cache')
LOG = os.path.join(ROOT, 'docs', 'MUSIC_LOG.md')
SR = 44100
LOOKBACK = 3          # a track used in one of the last 3 episodes is not used again
MAX_VOCAL = 0.1      # max share of 'voice' energy (measured with a vocal-separation model, see tools/vocal_check.py)
MAX_TRACKS = 8        # different tracks per episode; each may come back ONCE more (other part of the song, never back-to-back)

CAT_OF_MOOD = {
    'chase': 'chase', 'snowfight': 'chase',
    'heroic': 'heroic', 'victory': 'heroic',
    'party': 'party', 'dance': 'party', 'carnival': 'party',
    'funky': 'funky', 'city': 'funky', 'reefjazz': 'funky',
    'happy': 'happy', 'calypso': 'happy', 'winter': 'happy',
    'adventure': 'adventure',
    'silly': 'silly', 'peekaboo': 'silly', 'tiny': 'silly', 'shanty': 'silly',
    'sleepy': 'calm', 'sad': 'calm', 'dreamy': 'calm', 'deepsea': 'calm', 'bossa': 'calm',
    'sneaky': 'sneaky', 'tension': 'sneaky', 'cave': 'sneaky',
}
# if a category is used up, borrow from a neighbour with a similar energy
NEAR = {'chase': ['heroic', 'adventure'], 'heroic': ['adventure', 'chase'], 'party': ['silly', 'happy', 'funky'],
        'funky': ['party', 'silly'], 'happy': ['silly', 'adventure'], 'adventure': ['happy', 'heroic'],
        'silly': ['happy', 'funky'], 'calm': ['happy'], 'sneaky': ['calm', 'funky']}
# loudness of the procedural music per energy (measured) - library tracks are matched to it (mastered songs sound
# denser - ducking under sfx takes some level away, hence the 1.15 factor)
TARGET_RMS = {'chase': 0.17, 'heroic': 0.17, 'party': 0.17, 'funky': 0.16, 'happy': 0.15, 'adventure': 0.16,
              'silly': 0.15, 'calm': 0.085, 'sneaky': 0.12}


def ensure():
    """make sure music_cache/ holds the library; returns the list of tracks ([] if not available)"""
    js = os.path.join(CACHE, 'library.json')
    if not os.path.exists(js):
        try:
            os.makedirs(CACHE, exist_ok=True)
            subprocess.run(['git', '-C', ROOT, 'fetch', '-q', 'origin', 'music'], check=True, timeout=600)
            arc = subprocess.run(['git', '-C', ROOT, 'archive', 'FETCH_HEAD', 'library'], capture_output=True, check=True).stdout
            subprocess.run(['tar', '-x', '--strip-components=1', '-C', CACHE], input=arc, check=True)
        except Exception as e:
            print('MUSIC LIBRARY not available (%s) - procedural music only' % e)
            return []
    try:
        return json.load(open(js))
    except Exception:
        return []


def recent_tracks(ep=None):
    """files used in the last LOOKBACK episodes (excluding `ep` itself)"""
    if not os.path.exists(LOG):
        return set()
    rows = []
    for l in open(LOG):
        m = re.match(r'\|\s*(ep\d+)\s*\|\s*([^|]*)\|', l)
        if m and m.group(1) != ep:
            rows.append((m.group(1), [x.strip() for x in m.group(2).split(',') if x.strip()]))
    rows.sort()
    out = set()
    for _, fs in rows[-LOOKBACK:]:
        out.update(fs)
    return out


def _find(lib, name):
    n = str(name).lower().replace('.mp3', '')
    for tr in lib:
        if tr['title'].lower() == n or tr['file'][:-4] == n:
            return tr
    return None


def plan(story):
    """[(t0, t1, track, cat)] - which library track plays in which music section (deterministic per story)"""
    frac = float(getattr(story, 'music_lib', 0) or 0)
    cues = sorted(story.effective_cues() if hasattr(story, 'effective_cues') else (story.music_cues or []), key=lambda c: c[0])
    forced = any(len(c) > 3 and c[3].get('lib') not in (None, False) for c in cues)
    if frac <= 0 and not forced:
        return []
    # skip = club / heavy-bass tracks; vocal_ratio >= MAX_VOCAL = singing / voice in the track (owner: music only, no songs)
    lib = [x for x in ensure() if not x.get('skip') and (x.get('vocal_ratio') is not None and x['vocal_ratio'] < MAX_VOCAL)]
    if not lib:
        return []
    ep = getattr(story, 'ep_name', None)
    avoid = recent_tracks(ep)
    rng = random.Random(story.seed * 7919 + 17)
    used = {}
    out = []
    want = 0.0
    for i, c in enumerate(cues):
        t0, mood = c[0], c[1]
        t1 = cues[i + 1][0] if i + 1 < len(cues) else story.duration
        var = c[3] if len(c) > 3 else {}
        flag = var.get('lib')
        if mood == 'none' or flag is False or t1 - t0 < (18.0 if getattr(story, 'music_flow', False) else 6.0):
            continue
        cat = CAT_OF_MOOD.get(mood, 'happy')
        if flag is None:
            want += frac
            if want < 0.999:
                continue
            want -= 1.0
        tr = _find(lib, flag) if isinstance(flag, str) else None
        prev = out[-1][2]['file'] if out else None
        if tr is None:
            for cc in [cat] + NEAR.get(cat, []):
                again = [x for x in lib if x['cat'] == cc and used.get(x['file']) == 1 and x['file'] != prev]
                fresh = [x for x in lib if x['cat'] == cc and x['file'] not in used and x['file'] not in avoid]
                if not fresh:
                    fresh = [x for x in lib if x['cat'] == cc and x['file'] not in used]
                if len(used) >= MAX_TRACKS:
                    pool = again
                else:
                    pool = fresh + (again if rng.random() < 0.35 else [])
                if pool:
                    tr = rng.choice(pool)
                    break
        if tr is None:
            continue
        used[tr['file']] = used.get(tr['file'], 0) + 1
        out.append((t0, t1, tr, cat))
    return out


def _decode(path, ss, dur):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '%.3f' % max(0.0, ss), '-t', '%.3f' % dur, '-i', path,
                          '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def _beat_start(x):
    """index of the strongest onset in the first 0.6 s of x (so the cut lands on a beat)"""
    m = np.abs(x[:int(0.7 * SR)]).mean(1)
    hop = 256
    n = len(m) // hop
    if n < 4:
        return 0
    e = np.add.reduceat(m[:n * hop], np.arange(0, n * hop, hop))
    on = np.diff(e)
    k = int(np.argmax(on[:int(0.6 * SR / hop)]))
    return (k + 1) * hop


def _loud_offsets(tr, need, rng):
    """start offsets (s) inside loud parts of the song"""
    cur = tr.get('energy2s') or [1.0]
    good = [i * 2.0 for i, v in enumerate(cur) if v >= 0.85 and i * 2.0 + min(need, 12) < tr['dur'] - 2]
    if not good:
        good = [min(8.0, max(0.0, tr['dur'] * 0.2))]
    return good


def render_track(t0, t1, tr, cat, seed, fade_in=0.35, fade_out=0.6, pre=0.0):
    """stereo float array for the section [t0 - pre, t1] (+ tail); music_flow uses long fades for smooth crossfades"""
    rng = random.Random(seed)
    need = t1 - t0 + pre + max(0.6, fade_out / 2)
    path = os.path.join(CACHE, tr['file'])
    # long sections jump to another loud part every 18-28 s (on a beat, 0.5 s crossfade) - fresh, never one long run
    parts = []
    left = need
    offs = _loud_offsets(tr, need, rng)
    last = None
    while left > 0.05:
        seg = min(left, rng.uniform(18, 28)) if left > 30 else left
        cand = [o for o in offs if o + seg < tr['dur'] - 0.5 and o != last] or [o for o in offs if o != last] or offs
        o = rng.choice(cand)
        x = _decode(path, o, min(seg + 1.2, tr['dur'] - o))
        b = _beat_start(x)
        x = x[b:b + int((seg + 0.5) * SR)]
        if len(x) < int(0.5 * SR):
            break
        parts.append(x)
        left -= len(x) / SR - 0.5
        last = o
    if not parts:
        return np.zeros((1, 2))
    out = parts[0]
    xf = int(0.5 * SR)
    for p in parts[1:]:
        f = np.linspace(0, 1, xf)[:, None]
        if len(out) >= xf and len(p) >= xf:
            out = np.concatenate([out[:-xf], out[-xf:] * (1 - f) + p[:xf] * f, p[xf:]])
        else:
            out = np.concatenate([out, p])
    out = out[:int(need * SR)]
    # loudness match
    rms = float(np.sqrt(np.mean(out ** 2))) + 1e-9
    out = soft_bass(out)
    rms = float(np.sqrt(np.mean(out ** 2))) + 1e-9
    out *= min(4.0, TARGET_RMS.get(cat, 0.15) * 1.15 / rms)
    fi, fo = int(fade_in * SR), int(fade_out * SR)
    out[:fi] *= np.linspace(0, 1, min(fi, len(out)))[:, None]
    out[-fo:] *= np.linspace(1, 0, min(fo, len(out)))[:, None]
    return out


def soft_bass(x, amount=0.5, f=140):
    """owner's wish (EP023+): cartoon-friendly sound, no heavy club bass - removes ~50 % of everything below ~140 Hz
    (about -6 dB) and the deep rumble below 45 Hz completely. Works on mono (N,) or stereo (N, 2) arrays."""
    from scipy.signal import butter, sosfiltfilt, sosfilt
    lo = sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x, axis=0)
    y = x - amount * lo
    return sosfilt(butter(2, 45, 'high', fs=SR, output='sos'), y, axis=0)


def duck(lib_l, lib_r, sfx_l, sfx_r, depth=0.35):
    """lower the library music while sound effects play (gags stay clear)"""
    env = np.abs(sfx_l) + np.abs(sfx_r)
    hop = 441
    n = len(env) // hop
    if n < 2:
        return
    e = env[:n * hop].reshape(n, hop).max(1)
    # attack fast, release ~0.25 s
    sm = np.empty_like(e)
    a = 0.0
    for i, v in enumerate(e):
        a = v if v > a else a * 0.96
        sm[i] = a
    ref = np.percentile(sm, 98) + 1e-9
    g = 1.0 - depth * np.clip(sm / ref, 0, 1)
    g = np.repeat(g, hop)
    g = np.concatenate([g, np.full(len(lib_l) - len(g), g[-1] if len(g) else 1.0)])
    lib_l *= g
    lib_r *= g


def log_episode(ep, files):
    """write/replace this episode's row in docs/MUSIC_LOG.md"""
    head = ('# Music library log\n\nWhich YouTube Audio Library tracks each episode used (engine.musiclib avoids the tracks '
            'of the last %d episodes). Written automatically by `--render`.\n\n| Episode | Tracks |\n|---|---|\n' % LOOKBACK)
    rows = []
    if os.path.exists(LOG):
        rows = [l.rstrip('\n') for l in open(LOG) if re.match(r'\|\s*ep\d+', l) and not l.startswith('| %s ' % ep)]
    if files:
        rows.append('| %s | %s |' % (ep, ', '.join(files)))
    rows.sort()
    open(LOG, 'w').write(head + '\n'.join(rows) + '\n')


def main(argv):
    if not argv:
        for tr in ensure():
            print('%-36s %-10s %5.0fs %5.1f bpm  %s' % (tr['title'], tr['cat'], tr['dur'], tr['bpm'], tr['artist']))
        return
    from .run import load
    s = load(argv[0])
    s.ep_name = os.path.basename(argv[0])[:5]
    for (t0, t1, tr, cat) in plan(s):
        print('%6.1f-%6.1f s  %-9s %s (%s)' % (t0, t1, cat, tr['title'], tr['artist']))


if __name__ == '__main__':
    main(sys.argv[1:])
