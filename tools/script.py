"""Read an episode's SCRIPT.md, the single source of truth for words.

    ## s01 · M1 · Sixty-four bits        (scene id · milestone tag · on-screen title; the tag is optional)
    > a visual note for the editor (not spoken, not shown)
    The narration for the scene, one or more paragraphs.

Everything before the first ## heading is a preface (not spoken). Lines starting with > or <!-- are skipped.
"""
import re
from pathlib import Path


def load(ep: Path):
    scenes, cur = {}, None
    for line in (ep / "SCRIPT.md").read_text().splitlines():
        m = re.match(r"^##\s+(\S+)\s+·\s+(.+)$", line)
        if m:
            parts = [p.strip() for p in m.group(2).split("·")]
            tag, title = (parts[0], " · ".join(parts[1:])) if len(parts) > 1 else ("", parts[0])
            cur = scenes[m.group(1)] = {"id": m.group(1), "tag": tag, "title": title, "lines": []}
            continue
        if cur is None or line.lstrip().startswith((">", "<!--")) or line.startswith("#"):
            continue
        cur["lines"].append(line)
    for s in scenes.values():
        s["vo"] = re.sub(r"\s+", " ", " ".join(s.pop("lines"))).strip()
    return scenes


def chunks(words, maxw):
    """Caption chunks (start, end): break at sentence ends, then commas, then by length; merge tiny tails."""
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        if w.endswith((".", "?", "!", ":", ";")) or (w.endswith(",") and len(cur) >= maxw // 2) or len(cur) >= maxw + 2:
            out.append((cur[0], cur[-1] + 1))
            cur = []
    if cur:
        out.append((cur[0], cur[-1] + 1))
    merged = []
    for a, b in out:
        if merged and b - a < 3 and (b - merged[-1][0]) <= maxw + 3:
            merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))
    return merged
