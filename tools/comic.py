"""Building blocks for the "comic impact" Shorts (STYLE.md). A Short's make_scene.py composes these into scenes/s01.html;
tools/build.py then adds the header, captions and narration.

Rules: every motion follows the narration (cues are spoken words); nothing loops forever; anything that appears later
starts invisible, so seeking backwards never leaves stray marks.

Pieces: Cue (spoken-word times in Python, for clip data-start), glow(), hook(), counter(), burst(), slam(), panel(),
lane() (a request timeline with a freeze band), clip() (a real vhs recording in a comic frame), cta(), hide(), write().
"""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import script  # noqa: E402

W = 1080
PRELUDE = """
const setTxt = (id, v, dec, sep) => { const n = Number(v); document.getElementById(id).textContent =
  sep ? Math.round(n).toLocaleString("en-US") : n.toFixed(dec || 0); };
"""

BASE_CSS = """
.cx-glow{position:absolute;left:40px;top:200px;width:1000px;height:1000px;border-radius:50%;
 background:radial-gradient(circle,rgba(255,28,247,.24),rgba(178,73,248,0) 62%);opacity:0;pointer-events:none}
.cx-hook{position:absolute;left:70px;width:940px;text-align:center;font:800 124px/1.0 var(--sans);letter-spacing:-.035em}
.cx-hook .ac{display:inline-block;font:400 168px/0.95 var(--display);letter-spacing:.01em;background:var(--grad);
 -webkit-background-clip:text;background-clip:text;color:transparent;transform:rotate(-3deg)}
.cx-hook .kick{display:inline-block;margin-bottom:26px;padding:10px 22px;border:4px solid var(--ink);border-radius:10px;background:var(--sun);
 color:var(--ink);font:400 44px/1 var(--display);letter-spacing:.06em;transform:rotate(-2deg);box-shadow:6px 6px 0 var(--pop)}
.cx-num{position:absolute;left:70px;width:940px;text-align:center;opacity:0}
.cx-num .v{display:inline-block;font:800 200px/1 var(--mono);letter-spacing:-.06em;font-variant-numeric:tabular-nums;transform-origin:center}
.cx-num .u{font-size:.42em;letter-spacing:-.02em;margin-left:.12em}
.cx-num .l{margin-top:14px;font:600 34px/1.2 var(--mono);color:var(--muted);letter-spacing:.08em;text-transform:uppercase}
.cx-burst{position:absolute;opacity:0;pointer-events:none}
.cx-burst .speed{inset:-60%}
.cx-slam{position:absolute;left:70px;width:940px;text-align:center;font:800 92px/1.04 var(--sans);letter-spacing:-.03em;opacity:0}
.cx-slam.disp{font:400 118px/0.95 var(--display);letter-spacing:.02em}
.cx-panel{position:absolute;opacity:0}
.cx-lane{position:absolute;left:70px;width:940px;height:290px;opacity:0}
.cx-lane .t{font:700 30px/1 var(--mono);letter-spacing:.1em;text-transform:uppercase}
.cx-lane .trk{position:absolute;left:0;top:60px;width:940px;height:150px;border:3px solid var(--outline);border-radius:12px;
 background:var(--panel);box-shadow:7px 7px 0 var(--violet);overflow:hidden}
.cx-lane .frz{position:absolute;top:0;bottom:0;background:repeating-linear-gradient(135deg,rgba(255,90,54,.30) 0 14px,rgba(255,90,54,.12) 14px 28px);
 border-left:3px solid var(--bad);border-right:3px solid var(--bad)}
.cx-lane .frzl{position:absolute;top:10px;font:400 34px/1 var(--display);color:var(--bad);letter-spacing:.05em}
.cx-lane .dot{position:absolute;top:58px;width:34px;height:34px;border-radius:50%;opacity:0}
.cx-lane .dot.ok{background:var(--good)}
.cx-lane .dot.bad{background:var(--bad)}
.cx-lane .dot.ghost{top:52px;width:46px;height:46px;border:5px dashed var(--text);background:rgba(251,247,255,.08)}
.cx-lane .bar{position:absolute;top:66px;height:18px;border-radius:9px;background:var(--bad);transform-origin:left center;opacity:0}
.cx-lane .cap{position:absolute;left:0;top:232px;width:940px;font:600 30px/1.2 var(--sans);color:var(--muted)}
.cx-clip{position:absolute;opacity:0}
.cx-cta{position:absolute;left:150px;width:780px;height:230px;opacity:0;text-align:center;border:4px solid var(--outline);border-radius:18px;
 background:var(--panel);box-shadow:12px 12px 0 var(--pop)}
.cx-cta .a{margin-top:44px;font:400 96px/1 var(--display);letter-spacing:.03em;background:var(--grad);-webkit-background-clip:text;
 background-clip:text;color:transparent}
.cx-cta .b{margin-top:14px;font:600 30px/1 var(--mono);letter-spacing:.12em;color:var(--muted);text-transform:uppercase}
.cx-stamps{position:absolute;left:70px;width:940px;display:flex;justify-content:center;gap:34px;opacity:0}
.cx-stamps .st{display:inline-block;padding:14px 30px;border:5px solid var(--ink);border-radius:12px;font:400 76px/1 var(--display);
 letter-spacing:.04em;color:var(--ink);opacity:0}
.cx-stamps .st1{background:var(--good);box-shadow:8px 8px 0 var(--pop)} .cx-stamps .st2{background:var(--sun);box-shadow:8px 8px 0 var(--violet)}
.cx-plats{position:absolute;left:70px;width:940px;display:flex;justify-content:center;align-items:center;gap:20px;opacity:0}
.cx-plats i{font-style:normal;padding:12px 26px;border:3px solid var(--outline);border-radius:10px;background:var(--panel);
 font:700 38px/1 var(--mono);color:var(--info);box-shadow:5px 5px 0 var(--violet);opacity:0}
.cx-plats span{font:600 28px/1 var(--mono);color:var(--muted);letter-spacing:.06em;opacity:0}
"""


class Cue:
    """Spoken-word times in Python, identical to the page's at(): real word times once narrated, else estimated."""

    def __init__(self, ep, sid="s01"):
        ep = Path(ep)
        e = json.loads((ep / "episode.json").read_text())
        self.lead, self.wps = float(e.get("lead", 0.4)), float(e.get("wps", 2.5))
        words = script.load(ep)[sid]["vo"].split(" ")
        self.norm = [re.sub(r"[^a-z0-9']+", "", w.lower()) for w in words]
        nar = ep / "assets" / "narration" / f"{sid}.json"
        self.wt = None
        if nar.exists() and nar.with_suffix(".wav").exists():
            self.wt = [w["start"] for w in json.loads(nar.read_text())["words"]]

    def __call__(self, phrase, nth=0):
        q = [x for x in (re.sub(r"[^a-z0-9']+", "", w.lower()) for w in phrase.split()) if x]
        hits = [i for i in range(len(self.norm) - len(q) + 1) if self.norm[i:i + len(q)] == q]
        if len(hits) <= nth:
            raise SystemExit(f"cue not found in narration: {phrase!r}")
        i = hits[nth]
        return self.lead + (self.wt[i] if self.wt else i / self.wps)


def js(phrase):
    """A JS time expression for a spoken cue."""
    return f"at({json.dumps(phrase)})"


def glow():
    return ('<div class="cx-glow" id="glow"></div>',
            'tl.fromTo("#glow", { opacity: 0, scale: 0.8 }, { opacity: 0.9, scale: 1, duration: 1.4, ease: "sine.out" }, 0);\n'
            'tl.to("#glow", { scale: 1.08, duration: 2.4, ease: "sine.inOut", yoyo: true, repeat: 7 }, 1.4);\n')


def hook(kick, line, accent, exit_at, top=470):
    """Opening question, readable on frame 0 (it is the cover). The accent wobbles once, then the hook flies away."""
    m = (f'<div class="cx-hook" id="hook" style="top:{top}px"><div class="kick">{kick}</div><br>{line}<br>'
         f'<span class="ac">{accent}</span></div>')
    j = (f'tl.set("#hook", {{ opacity: 1 }}, 0);\n'
         f'tl.fromTo("#hook .ac", {{ rotation: -3, scale: 1 }}, {{ rotation: 2, scale: 1.08, duration: 0.16, ease: "power2.out", yoyo: true, repeat: 1 }}, 0.5);\n'
         f'tl.to("#hook", {{ y: -300, scale: 0.6, opacity: 0, duration: 0.5, ease: "power3.in" }}, {exit_at});\n')
    return m, j


def counter(cid, value, at, top, color="var(--good)", unit="", label="", dec=0, sep=False, size=200):
    """The number counts up while it grows into place, then pops."""
    m = (f'<div class="cx-num" id="{cid}" style="top:{top}px"><div class="v" style="color:{color};font-size:{size}px">'
         f'<span id="{cid}n">0</span><span class="u">{unit}</span></div><div class="l">{label}</div></div>')
    j = (f'tl.set("#{cid}", {{ opacity: 1 }}, {at});\n'
         f'tl.fromTo("#{cid} .v", {{ scale: 0.4 }}, {{ scale: 1, duration: 1.0, ease: "power3.out" }}, {at});\n'
         f'(() => {{ const p = {{ v: 0 }}; tl.to(p, {{ v: {value}, duration: 1.0, ease: "power3.out", '
         f'onUpdate: () => setTxt("{cid}n", p.v, {dec}, {str(sep).lower()}) }}, {at}); }})();\n'
         f'tl.to("#{cid} .v", {{ scale: 1.1, duration: 0.12, ease: "power2.out", yoyo: true, repeat: 1 }}, ({at}) + 1.0);\n'
         f'tl.fromTo("#{cid} .l", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.35 }}, ({at}) + 0.6);\n')
    return m, j


def burst(bid, word, at, x, y, size=360, tone="", hold=0.9, shake=None):
    """Comic starburst with a Bangers word and speed lines; slams in, holds, clears. shake = selector to jolt."""
    cls = f"burst {tone}".strip()
    m = (f'<div class="cx-burst" id="{bid}" style="left:{x}px;top:{y}px;width:{size}px;height:{size}px">'
         f'<div class="speed"></div><div class="{cls}" style="inset:0;font-size:{size * 0.27:.0f}px"><span>{word}</span></div></div>')
    j = (f'tl.fromTo("#{bid}", {{ opacity: 0, scale: 0.2, rotation: -25 }}, {{ opacity: 1, scale: 1, rotation: -6, duration: 0.28, ease: "back.out(3)" }}, {at});\n'
         f'tl.to("#{bid}", {{ opacity: 0, scale: 1.25, duration: 0.25, ease: "power2.in" }}, ({at}) + {hold});\n')
    if shake:
        j += (f'tl.fromTo({json.dumps(shake)}, {{ x: 0 }}, {{ x: 14, duration: 0.05, ease: "none", yoyo: true, repeat: 5 }}, {at});\n'
              f'tl.set({json.dumps(shake)}, {{ x: 0 }}, ({at}) + 0.31);\n')
    return m, j


def slam(sid, html_text, at, top, color="var(--text)", size=None, display=False, mode="slam"):
    """Kinetic line: 'slam' (scale-in with a tilt) or 'snap' (slides in from the right)."""
    st = f"top:{top}px;color:{color}" + (f";font-size:{size}px" if size else "")
    m = f'<div class="cx-slam{" disp" if display else ""}" id="{sid}" style="{st}">{html_text}</div>'
    if mode == "slam":
        j = f'tl.fromTo("#{sid}", {{ opacity: 0, scale: 1.6, rotation: -4 }}, {{ opacity: 1, scale: 1, rotation: -1, duration: 0.4, ease: "back.out(2.4)" }}, {at});\n'
    else:
        j = f'tl.fromTo("#{sid}", {{ opacity: 0, x: 240, rotation: 3 }}, {{ opacity: 1, x: 0, rotation: 0, duration: 0.42, ease: "power4.out" }}, {at});\n'
    return m, j


def lane(lid, title, color, top, beat, freeze, at, sends=(), ghosts=(), stuck=(), ghost_at=None, caption="", left=70):
    """A request timeline (track is 940 px wide). freeze = (x0, x1) px band. sends = x positions of answered requests (lime dots),
    appearing one by one from `at` every `beat` s; stuck = (x, x_end) bars for requests that waited out the freeze;
    ghosts = x positions of requests never sent, shown at ghost_at."""
    f0, f1 = freeze
    dots = "".join(f'<i class="dot ok {lid}-s" style="left:{x - 17}px"></i>' for x in sends)
    n = len(stuck)
    bars = "".join(f'<i class="bar {lid}-b" style="left:{x}px;width:{x2 - x}px;top:{(66 if n == 1 else 84) + (i - (n - 1) / 2) * 24:.0f}px"></i>'
                   f'<i class="dot bad {lid}-b" style="left:{x - 12}px;top:{(63 if n == 1 else 81) + (i - (n - 1) / 2) * 24:.0f}px;width:24px;height:24px"></i>'
                   for i, (x, x2) in enumerate(stuck))
    gh = "".join(f'<i class="dot ghost {lid}-g" style="left:{x - 23}px"></i>' for x in ghosts)
    m = (f'<div class="cx-lane" id="{lid}" style="top:{top}px;left:{left}px"><div class="t" style="color:{color}">{title}</div>'
         f'<div class="trk"><div class="frz" style="left:{f0}px;width:{f1 - f0}px"></div>'
         f'<div class="frzl" style="left:{f0 + 14}px">FREEZE</div>{dots}{bars}{gh}</div>'
         f'<div class="cap" id="{lid}cap">{caption}</div></div>')
    j = [f'tl.fromTo("#{lid}", {{ opacity: 0, y: 60, rotation: 2 }}, {{ opacity: 1, y: 0, rotation: 0, duration: 0.45, ease: "back.out(1.8)" }}, {at});',
         f'tl.fromTo("#{lid} .{lid}-s", {{ opacity: 0, scale: 0 }}, {{ opacity: 1, scale: 1, duration: 0.18, ease: "back.out(3)", stagger: {beat} }}, ({at}) + 0.4);']
    if stuck:
        j.append(f'tl.fromTo("#{lid} .{lid}-b", {{ opacity: 0, scaleX: 0 }}, {{ opacity: 1, scaleX: 1, duration: 0.5, ease: "power2.out", stagger: 0.08 }}, '
                 f'({at}) + 0.4 + {beat} * {len(sends) // 2});')
    if ghosts:
        j.append(f'tl.fromTo("#{lid} .{lid}-g", {{ opacity: 0, scale: 1.6 }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)", stagger: 0.07 }}, {ghost_at});')
    j.append(f'tl.fromTo("#{lid}cap", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, ({at}) + 0.6);')
    return m, "\n".join(j) + "\n"


def clip(cid, ep, src, at_s, left, top, width, trim=(0, None), speed=1.0, crop=None, hold=0.0):
    """A real vhs recording in a comic terminal frame. at_s: start in seconds (Cue); the clip is trimmed with ffmpeg and
    sped up by `speed` (the narration says so when it matters). crop = (x, y, w, h) in source pixels keeps just that region
    (bigger text); hold = seconds to freeze the last frame. Returns (markup, js, height, on-screen duration)."""
    ep = Path(ep)
    path = ep / src
    full = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]).decode())
    a, b = trim[0], trim[1] or full
    tag = f"-c{"x".join(map(str, crop))}" if crop else ""
    out = ep / "assets" / "media" / "_cut" / f"{path.stem}-{a:g}-{b:g}-x{speed:g}{tag}-h{hold:g}.mp4"
    if not out.exists() or out.stat().st_mtime < path.stat().st_mtime:
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(a), "-to", str(b), "-i", str(path), "-an",
                        "-vf", ",".join(([f"crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]}"] if crop else []) + [f"setpts=PTS/{speed}"]
                                          + ([f"tpad=stop_mode=clone:stop_duration={hold}"] if hold else [])), "-r", "30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", str(out)], check=True)
    vw, vh = (int(x) for x in subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                                         "stream=width,height", "-of", "csv=p=0", str(out)]).decode().split(","))
    h = round(width * vh / vw)
    rel = out.relative_to(ep)
    m = (f'<div class="cx-clip term" id="{cid}" style="left:{left}px;top:{top}px;width:{width}px;height:{h}px">'
         f'<video id="{cid}-v" class="clip" src="{rel}" data-start="{at_s:.2f}" data-duration="{(b - a) / speed + hold:.2f}" data-track-index="2" '
         f'muted playsinline></video></div>')
    j = f'tl.fromTo("#{cid}", {{ opacity: 0, y: 80, rotation: -3, scale: 0.9 }}, {{ opacity: 1, y: 0, rotation: -1, scale: 1, duration: 0.45, ease: "back.out(1.8)" }}, {at_s:.2f});\n'
    return m, j, h, (b - a) / speed + hold


def cta(at, top=980, free_at=None, plat_at=None):
    """End card: FREE and OPEN SOURCE stamps, platform chips, then whambam.dev. free_at / plat_at: when the stamps and chips land."""
    stamps = ('<div class="cx-stamps" id="stamps" style="top:%dpx"><b class="st st1">FREE</b><b class="st st2">OPEN SOURCE</b></div>'
              '<div class="cx-plats" id="plats" style="top:%dpx"><i>macOS</i><i>Linux</i><i>Windows</i><span>x86_64 · ARM64</span></div>') % (top - 330, top - 170)
    m = stamps + ('<div class="cx-cta" id="cta" style="top:%dpx"><div class="a">whambam.dev</div><div class="b">load testing you can steer</div></div>' % top)
    j = ""
    if free_at:
        j += (f'tl.fromTo("#stamps .st", {{ opacity: 0, scale: 2.2, rotation: -14 }}, {{ opacity: 1, scale: 1, rotation: -5, duration: 0.3, ease: "back.out(2.6)", stagger: 0.35 }}, {free_at});\n'
              f'tl.set("#stamps", {{ opacity: 1 }}, {free_at});\n')
    if plat_at:
        j += (f'tl.set("#plats", {{ opacity: 1 }}, {plat_at});\n'
              f'tl.fromTo("#plats i, #plats span", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "back.out(2.2)", stagger: 0.28 }}, {plat_at});\n')
    j += (f'tl.fromTo("#cta", {{ opacity: 0, scale: 0.3, rotation: -8 }}, {{ opacity: 1, scale: 1, rotation: -2, duration: 0.5, ease: "back.out(2.4)" }}, {at});\n'
          f'tl.to("#cta", {{ rotation: 1, duration: 0.6, ease: "sine.inOut", yoyo: true, repeat: 3 }}, ({at}) + 0.5);\n')
    return m, j


def hide(sels, at, y=-60):
    return "", f'tl.to({json.dumps(sels)}, {{ opacity: 0, y: {y}, duration: 0.35, ease: "power2.in" }}, {at});\n'


def write(ep_dir, css, parts, sid="s01"):
    """parts: list of (markup, js). Writes scenes/<sid>.html."""
    ep = Path(ep_dir)
    (ep / "scenes").mkdir(exist_ok=True)
    markup = "\n".join(p[0] for p in parts if p[0])
    code = PRELUDE + "\n".join(p[1] for p in parts)
    (ep / "scenes" / f"{sid}.html").write_text(f'<style>{BASE_CSS}\n{css}</style>\n<div class="halftone"></div>\n{markup}\n<script>\n{code}\n</script>\n')
    print("wrote", ep / "scenes" / f"{sid}.html")
