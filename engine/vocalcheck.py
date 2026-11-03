"""VOCAL CHECK (owner's wish, EP023: "hamy sirf music chahiye, song ya voice nahi"). Measures how much singing / voice is in
an audio file with a free vocal-separation model (UVR 'Kim_Vocal_2' MDX-Net ONNX, downloaded once from GitHub into
music_cache/). Result = share of the energy that the model puts into the vocal stem (max over 4 samples of ~6 s):
    ~0.01 = clean instrumental    0.05-0.1 = instrumental with a strong lead    > 0.1 = has singing/voice -> not used

    python -m engine.vocalcheck                 # measure every library track without a 'vocal_ratio' (writes library.json)
    python -m engine.vocalcheck --all           # re-measure every track
    python -m engine.vocalcheck file.mp3 ...    # measure single files

musiclib only uses tracks with vocal_ratio < musiclib.MAX_VOCAL (0.1). Needs `pip install onnxruntime`.
"""
import json, os, subprocess, sys
import numpy as np

from .musiclib import CACHE, ensure

MODEL_URL = 'https://github.com/TRvlvr/model_repo/releases/download/all_public_uvr_models/Kim_Vocal_2.onnx'
NFFT, HOP, DF, DT = 7680, 1024, 3072, 256
CH = HOP * (DT - 1)
_SESS = None


def _session():
    global _SESS
    if _SESS is None:
        import onnxruntime as ort
        path = os.path.join(CACHE, 'Kim_Vocal_2.onnx')
        if not os.path.exists(path):
            os.makedirs(CACHE, exist_ok=True)
            subprocess.run(['curl', '-sSL', '--max-time', '600', '-o', path, MODEL_URL], check=True)
        _SESS = ort.InferenceSession(path)
    return _SESS


def _stft(x):
    win = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(NFFT) / NFFT)
    x = np.pad(x, NFFT // 2, mode='reflect')
    fr = np.stack([x[i * HOP:i * HOP + NFFT] * win for i in range(DT)], 1)
    return np.fft.rfft(fr, axis=0)[:DF]


def _dur(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                         capture_output=True, text=True).stdout
    return float(out.strip() or 0)


def vocal_ratio(path, dur=None, fracs=(0.2, 0.4, 0.6, 0.8)):
    """max vocal-energy share over a few ~6 s samples (None if the file is too short)"""
    sess = _session()
    dur = dur or _dur(path)
    vals = []
    for f in fracs:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(dur * f), '-t', str(CH / 44100 + 0.1), '-i', path, '-ac', '2',
                              '-ar', '44100', '-f', 'f32le', '-'], capture_output=True).stdout
        a = np.frombuffer(raw, np.float32).reshape(-1, 2)[:CH]
        if len(a) < CH:
            continue
        sp = [_stft(a[:, c]) for c in (0, 1)]
        inp = np.stack([sp[0].real, sp[0].imag, sp[1].real, sp[1].imag])[None].astype(np.float32)
        o = sess.run(None, {'input': inp})[0][0]
        vals.append(float(np.sum(o ** 2)) / (float(np.sum(inp ** 2)) + 1e-9))
    return round(max(vals), 4) if vals else None


def main(argv):
    if argv and argv[0] != '--all':
        for p in argv:
            print('%-50s %s' % (os.path.basename(p), vocal_ratio(p)))
        return
    lib = ensure()
    for tr in lib:
        if '--all' in argv or tr.get('vocal_ratio') is None:
            tr['vocal_ratio'] = vocal_ratio(os.path.join(CACHE, tr['file']), tr['dur'])
            print('%-36s %s' % (tr['title'], tr['vocal_ratio']), flush=True)
    json.dump(lib, open(os.path.join(CACHE, 'library.json'), 'w'), indent=1)
    print('written music_cache/library.json - push it to the music branch (library/library.json)')


if __name__ == '__main__':
    main(sys.argv[1:])
