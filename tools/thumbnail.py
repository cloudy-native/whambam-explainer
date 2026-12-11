#!/usr/bin/env python3
"""YouTube thumbnails in the comic-impact look: 1280x720 for the explainer, 1080x1920 covers for Shorts ("format": "vertical").

  python3 -I tools/thumbnail.py episodes/01-whambam-explainer

Reads   <episode>/thumbnail.json  {"variants": [{"id", "kicker", "headline", "accent", "sub", "image", "burst", "burst_label"}],
                                   "chosen": "<id>"}
        headline = plain words; accent = the punchline in Bangers with the whambam gradient; image = a real frame from a
        recording (path relative to the episode), shown tilted in a terminal frame; burst = a short stat in a starburst.
Writes  <episode>/thumbnail/<id>/index.html and <episode>/out/thumbnail-<id>.png (via hyperframes snapshot).
"""
import html
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EP = Path(sys.argv[1]).resolve()
T = json.loads((EP / "thumbnail.json").read_text())
FMT = json.loads((EP / "episode.json").read_text()).get("format", "landscape")
W, H = (1280, 720) if FMT == "landscape" else (1080, 1920)
BRAND = (ROOT / "brand" / "style.css").read_text()

LAYOUT = {
    "landscape": """
.kick{left:56px;top:52px} .head{left:56px;top:122px;width:640px;font-size:76px} .acc{font-size:128px}
.tsub{left:58px;top:560px;width:600px} .shot{left:700px;top:110px;width:540px;height:400px;transform:rotate(3deg)}
.bst{left:880px;top:360px;width:290px;height:290px} .free{left:58px;top:640px}""",
    "vertical": """
.kick{left:70px;top:150px} .head{left:70px;top:240px;width:940px;font-size:110px} .acc{font-size:170px}
.tsub{left:72px;top:760px;width:940px} .shot{left:110px;top:900px;width:860px;height:640px;transform:rotate(-2deg)}
.bst{left:640px;top:1430px;width:360px;height:360px} .free{left:72px;top:1700px}""",
}


def page(v):
    img = ""
    if v.get("image"):
        name = Path(v["image"]).name
        shutil.copy(EP / v["image"], EP / "thumbnail" / v["id"] / name)
        img = f'<div class="term shot"><img src="{name}" alt=""></div>'
    burst = (f'<div class="bst"><div class="speed" style="inset:-55%"></div><div class="burst bad" style="inset:0;font-size:{(76 if FMT == "landscape" else 92)}px">'
             f'<span>{html.escape(v["burst"])}</span></div><div class="bl">{html.escape(v.get("burst_label", ""))}</div></div>') if v.get("burst") else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{BRAND}
html,body{{margin:0;background:#0c0814}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden}}
.glow{{position:absolute;left:-10%;top:-20%;width:80%;height:110%;border-radius:50%;background:radial-gradient(circle,rgba(255,28,247,.28),rgba(178,73,248,0) 62%)}}
.kick,.head,.tsub,.shot,.bst,.free{{position:absolute}}
.kick b{{display:inline-block;padding:8px 18px;border:4px solid var(--ink);border-radius:10px;background:var(--sun);color:var(--ink);
 font:400 34px/1 var(--display);letter-spacing:.06em;transform:rotate(-2deg);box-shadow:5px 5px 0 var(--pop)}}
.head{{font-weight:800;line-height:1.0;letter-spacing:-.035em;color:var(--text)}}
.acc{{display:block;margin-top:10px;font-family:var(--display);font-weight:400;letter-spacing:.01em;line-height:.95;background:var(--grad);
 -webkit-background-clip:text;background-clip:text;color:transparent;transform:rotate(-3deg);transform-origin:left center}}
.tsub{{font:600 26px/1.3 var(--mono);color:var(--muted);letter-spacing:.04em}}
.bst .bl{{position:absolute;left:0;right:0;bottom:-30px;text-align:center;font:700 22px/1 var(--mono);color:var(--text);letter-spacing:.08em}}
.free{{display:flex;gap:14px}} .free i{{font-style:normal;padding:8px 16px;border:3px solid var(--ink);border-radius:8px;font:400 30px/1 var(--display);
 letter-spacing:.05em;color:var(--ink)}}
{LAYOUT[FMT]}
</style></head><body>
<div id="root" data-composition-id="thumb" data-start="0" data-duration="1" data-width="{W}" data-height="{H}">
<div class="halftone"></div><div class="glow"></div>
<div class="kick"><b>{html.escape(v.get("kicker", "EXPLAINER"))}</b></div>
<div class="head">{html.escape(v["headline"])}<span class="acc">{html.escape(v.get("accent", ""))}</span></div>
<div class="tsub">{html.escape(v.get("sub", ""))}</div>
{img}{burst}
<div class="free"><i style="background:var(--good)">FREE</i><i style="background:var(--sun)">OPEN SOURCE</i><i style="background:var(--info)">macOS · LINUX · WINDOWS</i></div>
</div>
<script>window.__timelines = window.__timelines || {{}};</script>
</body></html>
"""


(EP / "out").mkdir(exist_ok=True)
for v in T["variants"]:
    d = EP / "thumbnail" / v["id"]
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page(v))
    for f in ("hyperframes.json", "package.json", "meta.json"):
        (d / f).write_text((ROOT / "template" / f).read_text().replace("EPISODE", f"thumb-{v['id']}"))
    snap = d / "snap"
    subprocess.run(["npx", "--yes", "hyperframes@0.8.185", "snapshot", str(d), "--at", "0", "--no-end", "--describe", "false", "-o", str(snap)],
                   check=True, capture_output=True, timeout=300)
    png = sorted(snap.glob("frame-*.png"))[0]
    out = EP / "out" / f"thumbnail-{v['id']}.png"
    shutil.copy(png, out)
    shutil.rmtree(snap, ignore_errors=True)
    print("wrote", out)
