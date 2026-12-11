#!/usr/bin/env python3
"""List every visual cue in an episode's scene specs that is not in its narration.  python3 -I tools/cues.py episodes/NAME"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dsl, script  # noqa: E402

EP = Path(sys.argv[1]).resolve()
SC = script.load(EP)
bad = 0


def walk(x, sid, words):
    global bad
    if isinstance(x, dict):
        for k, v in x.items():
            if k in ("at", "out", "dim", "from") and v is not None and not isinstance(v, (int, float)):
                phrase, nth = (v, 0) if isinstance(v, str) else (v[0], v[1])
                q = [dsl.norm(w) for w in phrase.split() if dsl.norm(w)]
                hits = [i for i in range(len(words) - len(q) + 1) if words[i:i + len(q)] == q]
                if len(hits) <= nth:
                    bad += 1
                    print(f"{sid}: {k}: {phrase!r}")
            else:
                walk(v, sid, words)
    elif isinstance(x, list):
        for v in x:
            walk(v, sid, words)


for f in sorted((EP / "scenes").glob("*.json")):
    sid = f.stem
    if sid in SC:
        walk(json.loads(f.read_text()), sid, [dsl.norm(w) for w in SC[sid]["vo"].split()])
print(f"{bad} missing cue(s)")
