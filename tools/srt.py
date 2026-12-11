#!/usr/bin/env python3
"""Write YouTube captions (SubRip) for a narrated episode, with the same caption chunks and word times as the video.

  python3 -I tools/srt.py episodes/01-whambam-explainer        ->  <episode>/out/<name>.en.srt
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import script  # noqa: E402

EP = Path(sys.argv[1]).resolve()
E = json.loads((EP / "episode.json").read_text())
LEAD, TAIL = float(E.get("lead", 0.4)), float(E.get("tail", 2.0))
MAXW = int(E.get("caption_words", 10 if E.get("format", "landscape") == "landscape" else 6))
SCRIPT = script.load(EP)


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


cues, total = [], 0.0
for s in E["scenes"]:
    sid = s["id"]
    words = SCRIPT[sid]["vo"].split(" ")
    nar_path = EP / "assets" / "narration" / f"{sid}.json"
    if not nar_path.exists():
        raise SystemExit(f"{sid} is not narrated yet (run tools/narrate.py)")
    nar = json.loads(nar_path.read_text())
    ws = [total + LEAD + w["start"] for w in nar["words"]]
    we = [total + LEAD + w["end"] for w in nar["words"]]
    for a, b in script.chunks(words, MAXW):
        cues.append((ws[a], max(we[b - 1], ws[a] + 0.4), " ".join(words[a:b])))
    total += max(round(LEAD + nar["duration"] + TAIL, 2), float(s.get("min_dur", 0)))

out = EP / "out" / f"{EP.name}.en.srt"
out.write_text("\n".join(f"{k}\n{stamp(a)} --> {stamp(b)}\n{t}\n" for k, (a, b, t) in enumerate(cues, 1)))
print(f"wrote {out} ({len(cues)} captions, {total:.1f} s)")
