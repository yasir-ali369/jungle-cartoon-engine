# Jungle Cartoon Engine

Script-driven 2D cartoon engine for funny family-friendly YouTube episodes (channel: Jungle Zone, not "made for kids") (1080p, 16:9, 1–2 min, music + sound effects).
Characters stay locked (Monkey, Rabbit, Rhino guards and friends); every episode gets a new story and place.

**Owner workflow:** open a new Claude chat, enable this repo, write a short prompt such as
"Jungle series ki nayi video: monkey ko talaab mein joota milta hai" — Claude writes the script,
renders it and sends back the MP4 and thumbnail. See `CLAUDE.md` for Claude's instructions.

Manual use:
```
pip install pillow numpy scipy      # plus ffmpeg
python -m engine.run stories/ep001_mango_tree.py --render
```
