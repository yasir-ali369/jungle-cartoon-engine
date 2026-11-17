# Demos (not episodes)
- `fight2d.py` + `fight_audio.py` - 2D demo "Cheetah vs Lion" (1 min, 2026-11-17): semi-realistic side-view big cats, turn-taking
  attacks, bodies never pass through each other (`both()` keeps them at body distance, `extent()` = chest/hip reach), the
  blitz = leaps OVER the lion; all sounds synthesized (roar/growl = jittered glottal pulses through formant filters, hiss,
  cheetah chirp, paw swipes, body thuds, steps from the gait, savanna wind + insects, taiko drums).
  `python demos/fight2d.py frames 0 1830 /tmp/f` (two halves in parallel) ; `python demos/fight_audio.py /tmp/a.wav` ; ffmpeg mux.
