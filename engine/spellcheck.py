"""Spell-check a YouTube package (out/<episode>/youtube.md) BEFORE giving it to the owner (owner's wish).

  python -m engine.spellcheck out/ep012_pando_kite/youtube.md

Uses the English word list in engine/data/words_alpha.txt.gz (370k words, dwyl/english-words). Prints every word that
is not in the list with close suggestions. #hashtags are skipped; character names / channel words are in OK_WORDS
(add new names there). Fix every real typo before pasting the package."""
import difflib, gzip, os, re, sys

OK_WORDS = {'junglezone', 'rocco', 'kami', 'woolly', 'tiko', 'momo', 'tukki', 'slo', 'waterhole', 'ribbit', 'hopz', 'sheldon', 'tiki', 'halfbeard', 'ollie', 'gigi', 'postie', 'bruno', 'pando', 'kiki', 'kaalu', 'gappu', 'sheru', 'golu', 'chhupa', 'chhupi', 'tolu', 'meeko', 'silku', 'chamko',
            'pingo', 'bobo', 'wally', 'frosty', 'chooza', 'phuppu', 'chamgu', 'baku', 'udaan', 'badal', 'wala', 'bandar', 'youtube', 'redpanda', 'emoji', 'hashtags', 'hashtag', 'jpg', 'shhh', 'shh', 'tito', 'momo', 'dun', 'clownfish', 'seagrass', 'stingrays', 'stingray', 'choo', 'milo', 'rusty', 'rosa'}
_WORDS = None


def words():
    global _WORDS
    if _WORDS is None:
        p = os.path.join(os.path.dirname(__file__), 'data', 'words_alpha.txt.gz')
        with gzip.open(p, 'rt') as f:
            _WORDS = set(w.strip() for w in f)
    return _WORDS


def known(w):
    W = words()
    for suf in ("'s", "'ve", "'re", "'ll", "'d"):
        if w.endswith(suf):
            w = w[:-len(suf)]
    if w in W or w in OK_WORDS:
        return True
    for suf in ("'s", 's', 'es', 'ed', 'ing', "n't"):
        if w.endswith(suf) and w[:-len(suf)] in W:
            return True
    return False


def check(path):
    text = open(path, encoding='utf-8').read()
    text = re.sub(r'#\w+', ' ', text)
    bad = {}
    for w in re.findall(r"[A-Za-z][A-Za-z']*", text):
        lw = w.lower().strip("'")
        if len(lw) < 3 or known(lw):
            continue
        bad[w] = difflib.get_close_matches(lw, [x for x in words() if abs(len(x) - len(lw)) <= 2 and x[:1] == lw[:1]], 3, 0.75)
    return bad


if __name__ == '__main__':
    bad = check(sys.argv[1])
    if not bad:
        print('spelling ok')
    for w, c in sorted(bad.items()):
        print('CHECK: %-18s -> %s' % (w, ', '.join(c) or '?'))
