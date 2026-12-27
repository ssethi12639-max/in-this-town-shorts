"""Documentary #1 (Apollo 13), short cut (under 14:30). YouTube rejects uploads over 15 minutes from channels that aren't
phone-verified, and the full 16-minute cut (script.py) came out "Video unavailable". Same beats, facts and media,
minus 9 side-detail beats.
Render:  python3 docs/01_apollo13/script_short.py [--meta]
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import script as full                     # noqa: E402  (builds the full beat list; renders nothing on import)
from docu import Film                     # noqa: E402

DROP = {14, 17, 26, 37, 47, 54, 57, 76, 78}
REWORD = {}
beats = []
for i, b in enumerate(full.beats):
    if i in DROP: continue
    for a, c in REWORD.items():
        if a in b.text: b.text = b.text.replace(a, c)
    beats.append(b)
for a in REWORD: assert not any(a in b.text for b in beats), a

if __name__ == "__main__":
    work = "/tmp/claude-0/s/751400955196/scratchpad/doc01/build_short"
    film = Film(beats, full.A, os.path.join(full.REPO, "videos", "doc01_apollo13_short.mp4"))
    print(f"duration {film.total/60:.2f} min, {sum(len(b.text.split()) for b in beats)} words")
    assert film.total <= 870, film.total
    if "--meta" in sys.argv:
        m = full.meta(film)
        m["title"] = full.TITLE
        json.dump(m, open(os.path.join(HERE, "meta_short.json"), "w"), indent=1, ensure_ascii=False)
        print(m["description"][:900]); print(m["duration_s"])
    else:
        print(film.render(work, target_mb=80))
