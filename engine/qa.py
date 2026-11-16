"""ONE command quality check before rendering / delivering (owner's wishes collected in CLAUDE.md):

  python -m engine.qa stories/epNNN_x.py                 # story checks (+ the YouTube package if out/<name>/youtube.md exists)

Prints PROBLEMS (fix them) and WARNINGS (look at them). Checks:
  story   : length 4:00-6:00 (owner's rule since 2026-11-16), lighting + music_fx on, 3 subscribe moments, opening location not used before (docs/OPENINGS.md),
            library music planned (s.music_lib), framing (characters in shot) + logic (water / solid objects), music changes at least every 40 s, no track more than
            2x, plain 'happy'/'adventure' only with a variation, end dance <= 30 s, main characters' eyes mostly OPEN
            (closed/sleepy/squint eyes max ~20 % of their screen time), plain `run` max 8x per character.
  youtube : title <= 70 chars, no 'kids' words, first hashtags = #animation #cartoonstory (+ 3 relevant), 20-30 tags <= 500
            chars, description 180-300 words, spelling.
"""
import os, re, sys
from collections import Counter

BANNED = ('kid', 'kids', "kid's", 'children', 'child', 'toddler', 'baby', 'preschool', 'nursery')
MAIN_HINT = 2          # the first N cast members added in build() are the main characters


def _load(path):
    from .run import load
    return load(path)


def story_checks(s, path):
    P, W = [], []
    if s.duration < 240 or s.duration > 375:
        P.append('video is %.0f s - must be 4:00-6:00 (owner rule since 2026-11-16)' % s.duration)
    if not getattr(s, 'lighting', False):
        P.append('s.lighting = True is missing')
    if not getattr(s, 'eyes_open', False):
        W.append('s.eyes_open = True is missing (big open eyes)')
    if not getattr(s, 'music_fx', False):
        W.append('s.music_fx = True is missing (music transitions + evolving long sections)')
    if len(getattr(s, 'subs', [])) < 2 or not getattr(s, 'subs_full', []):
        P.append('SUBSCRIBE: needs 2 pop-ups (middle + final dance) and 1 full-screen at the very end')
    # opening location
    first = s.scenes[0][1].name if s.scenes else ''
    op = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(path))), 'docs', 'OPENINGS.md')
    if os.path.exists(op):
        used = open(op).read().lower()
        ep = os.path.basename(path)[:5]
        rows = [l for l in used.splitlines() if l.startswith('|') and not l.startswith('| ' + ep) and not l.startswith('|---')]
        words = set(re.findall(r'[a-z]{4,}', first.lower())) - {'night', 'sunset', 'morning', 'with', 'scene'}
        for r in rows:
            cells = [c.strip() for c in r.split('|')]
            if len(cells) > 2 and words and words <= set(re.findall(r'[a-z]{4,}', cells[2])):
                W.append('opening location "%s" looks like an earlier opening: %s' % (first, cells[2][:80]))
    # framing + logic
    from .run import check
    res = check(s)
    bad = [r for r in res if isinstance(r, tuple)]
    issues = [r for r in res if isinstance(r, str)]
    if bad:
        P.append('characters out of frame: %s' % bad[:6])
    for i in issues:
        P.append('LOGIC: ' + i)
    # EP023+: title banner must never cover a character's head
    from .story import BANNER_BOTTOM
    from .world import proj, CAM
    for c in s.cards:
        if c[4] != 'banner':
            continue
        t = c[0] + 0.3
        while t < c[1]:
            cam = s.camera(t)
            CAM.x, CAM.cy, CAM.Z = cam[0], cam[1], cam[2]
            for nm, a in s.cast.items():
                if a.is_hidden(t):
                    continue
                x, D, h = a.world_pos(t)
                bx, by, sc = proj(x, D, h)
                top = by - a.sp['H'] * sc * a.size_at(t)
                X = 640 + (bx - 640) * CAM.Z
                Y = 360 + (top - CAM.cy) * CAM.Z
                if 300 < X < 980 and -40 < Y < 720 * BANNER_BOTTOM:
                    P.append('title banner covers %s at %.1f s - frame the opening shot lower (head must be below the top %d %%)'
                             % (nm, t, int(BANNER_BOTTOM * 100)))
                    break
            t += 0.5
    elif_old = [c for c in s.cards if c[4] == 'title' and c[0] >= 0 and 'Jungle Tales' in str(c[2])]
    if elif_old and getattr(s, 'sub_button_only', False):
        W.append('use s.title_banner(...) instead of the old "Jungle Tales" title card (EP023+)')
    if getattr(s, 'subs', None) is not None and not getattr(s, 'sub_button_only', False):
        W.append('s.sub_button_only = True is missing (EP023+: small subscribe pop-ups without the character)')
    # music
    if not getattr(s, 'music_flow', False):
        W.append('s.music_flow = True is missing (EP023+: smooth crossfaded music, one phase per location)')
    if not getattr(s, 'soft_bass', False):
        W.append('s.soft_bass = True is missing (EP023+: soft cartoon sound, no heavy bass)')
    if not getattr(s, 'music_lib', 0):
        W.append('s.music_lib = 0.5 is missing (EP023+: real YouTube Audio Library tracks mixed with the procedural music)')
    else:
        from . import musiclib
        pl = musiclib.plan(s)
        if not pl:
            W.append('music library not available - only procedural music will play')
        for (a0, a1, tr, cat) in pl:
            print('  library music %5.1f-%5.1f s  %-9s %s' % (a0, a1, cat, tr['title']))
    cues = s.effective_cues() if hasattr(s, 'effective_cues') else sorted(s.music_cues, key=lambda c: c[0])
    for a, b in zip(cues, cues[1:] + [(s.duration,)]):
        lim = 95.0 if getattr(s, 'music_flow', False) else 40.5
        if b[0] - a[0] > lim and a[1] != 'none':
            W.append('music %s runs %.0f s from %.0f s - change it with the next location (max ~%d s)' % (a[1], b[0] - a[0], a[0], lim))
        if getattr(s, 'music_flow', False) and b[0] - a[0] < 8.0 and a[1] != 'none' and len(b) > 1:
            W.append('music section %s at %.0f s is only %.0f s long - keep one smooth flow' % (a[1], a[0], b[0] - a[0]))
    tracks = Counter()
    for c in cues:
        var = c[3] if len(c) > 3 else {}
        tracks[(c[1], var.get('lead'), var.get('drums'), var.get('key', 0))] += 1
        if c[1] in ('happy', 'adventure') and not var:
            P.append('plain "%s" music at %.0f s - only with a variation (lead/drums/key)' % (c[1], c[0]))
    for k, n in tracks.items():
        if n > 2 and k[0] != 'none':
            P.append('music track %s used %d times (max 2)' % (k, n))
    # cast checks
    names = list(s.cast.keys())
    mains = names[:MAIN_HINT]
    end = s.duration
    for nm in names:
        a = s.cast[nm]
        runs = sum(1 for m in a.track.mv if m[3] == 'run')
        if runs > 8:
            W.append('%s uses plain run %d times (max ~8)' % (nm, runs))
    # end dance: longest dance window in the last 90 s
    for nm in names:
        a = s.cast[nm]
        ds = [(m[0], m[1]) for m in a.modes if m[2] == 'dance' and m[1] > end - 120]
        if ds:
            ds.sort()
            span0, span1, best = ds[0][0], ds[0][1], 0.0
            for (d0, d1) in ds[1:]:
                if d0 - span1 < 2.0:
                    span1 = max(span1, d1)
                else:
                    best = max(best, span1 - span0)
                    span0, span1 = d0, d1
            best = max(best, span1 - span0)
            if best > 30.5:
                P.append('%s dances %.0f s at the end - keep the final dance <= 30 s' % (nm, best))
    # eyes open
    for nm in mains:
        a = s.cast[nm]
        vis = shut = 0
        t = 0.0
        while t < s.duration:
            if not a.is_hidden(t):
                vis += 1
                if a.pose(t)[0].get('eyes') in ('closed', 'sleepy', 'happy', 'dizzy', 'cry'):
                    shut += 1
            t += 0.5
        if vis and shut / vis > 0.2:
            W.append('%s has closed/squint eyes %.0f %% of the time - keep eyes big and OPEN (open/wide/heart) most of the time'
                     % (nm, 100.0 * shut / vis))
    return P, W


def youtube_checks(md):
    P, W = [], []
    t = open(md).read()
    sec = {}
    cur = None
    for line in t.splitlines():
        if line.startswith('## '):
            cur = line[3:].strip().lower()
            sec[cur] = []
        elif cur:
            sec[cur].append(line)
    titles = [re.sub(r'^\d+\.\s*', '', l).strip() for l in sec.get('title options (best first)', []) if l.strip()]
    for ti in titles:
        if len(ti) > 70:
            P.append('title longer than 70 chars: %s' % ti)
    if len(titles) < 3:
        P.append('give 3 title options')
    desc = '\n'.join(sec.get('description', []))
    tags = ' '.join(sec.get('tags', [])).strip()
    hashtags = ' '.join(sec.get('hashtags', [])).split()
    words = len(desc.split())
    if not 180 <= words <= 300:
        W.append('description has %d words (180-300)' % words)
    low = (' '.join(titles) + ' ' + desc + ' ' + tags + ' ' + ' '.join(hashtags)).lower()
    for b in BANNED:
        if re.search(r'(?<![a-z])' + re.escape(b) + r'(?![a-z])', low):
            P.append('banned word "%s" in the YouTube package' % b)
    tl = [x.strip() for x in tags.split(',') if x.strip()]
    if not 20 <= len(tl) <= 30 or len(tags) > 500:
        P.append('tags: %d tags, %d chars (20-30 tags, <= 500 chars)' % (len(tl), len(tags)))
    for where, hs in (('hashtags', hashtags), ('description', re.findall(r'#\w+', desc))):
        if hs[:2] != ['#animation', '#cartoonstory'] or len(hs) != 5:
            P.append('%s must be exactly 5: #animation #cartoonstory + 3 relevant (found %s)' % (where, ' '.join(hs)))
    from . import spellcheck
    bad = spellcheck.check(md)
    if bad:
        P.append('spelling: %s' % ', '.join(sorted(bad)))
    return P, W


def main(path):
    s = _load(path)
    P, W = story_checks(s, path)
    name = os.path.splitext(os.path.basename(path))[0]
    md = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(path))), 'out', name, 'youtube.md')
    if os.path.exists(md):
        p2, w2 = youtube_checks(md)
        P += p2
        W += w2
    else:
        W.append('no %s yet (YouTube package not checked)' % md)
    for w in W:
        print('WARNING:', w)
    for p in P:
        print('PROBLEM:', p)
    print('QA %s: %d problems, %d warnings' % ('OK' if not P else 'FAILED', len(P), len(W)))
    return not P


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1]) else 1)
