# Jungle Zone music library

Free tracks from the **YouTube Audio Library** (filter: *Attribution not required*), INSTRUMENTAL only (vocal_ratio < 0.1, kid-friendly genres: Children's, Classical, Cinematic), downloaded from the Jungle Zone
channel's YouTube Studio. They may be used in monetised videos without credit.

`library/library.json` = title, artist, category (happy, silly, funky, party, adventure, heroic, chase, sneaky, calm),
BPM, loudness and a 2-second energy curve. The engine (`engine/musiclib.py` on `main`) fetches this branch by itself,
picks tracks per scene and mixes them with the procedural music. Add new tracks here (+ a row in library.json).
