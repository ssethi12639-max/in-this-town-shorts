# In This Town — animated Shorts

Original animated YouTube Shorts in the "In this town…" storytelling format.
Each video is drawn in code (`engine/engine.py`), narrated with Kokoro text-to-speech,
and has word-by-word captions and generated background music.

- `stories/` — one Python file per Short (script + scenes)
- `videos/` — rendered 1080×1920 MP4s
- `uploads.json` — what has been posted to YouTube
- `AUTOMATION.md` — the steps a scheduled run follows to make and post a new Short

Render a story: `./setup.sh && python3 stories/s01_seven_words.py`
