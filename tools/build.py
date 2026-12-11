#!/usr/bin/env python3
"""Compile an episode into HyperFrames files.

  python3 -I tools/build.py episodes/01-whambam-explainer

Reads  episode.json      {title, format: landscape|vertical, wps, lead, tail, mark, scenes: [{id, yt_chapter?}], voice}
       SCRIPT.md         scene titles, milestone tags and narration (see tools/script.py)
       scenes/<id>.json  visual spec (tools/dsl.py), or scenes/<id>.html for a hand-built scene
                         (optional <style>, markup, optional <script> using tl, at("spoken words"), show(), hide())
       assets/narration/<id>.wav + .json  real narration and word times (tools/narrate.py), when present
Writes compositions/<id>.html, index.html, and youtube-chapters.txt when scenes carry yt_chapter.

Without narration, timing is estimated from the word count (wps = words per second). at("words") returns the time those words
are spoken (real once narrated), so visual cues stay locked to the script.
"""
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dsl
import blockgen  # noqa: E402
import script  # noqa: E402
from script import chunks  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
EP = Path(sys.argv[1]).resolve()
E = json.loads((EP / "episode.json").read_text())
FMT = E.get("format", "landscape")
W, H = (1920, 1080) if FMT == "landscape" else (1080, 1920)
CLS = "L" if FMT == "landscape" else "V"
WPS = float(E.get("wps", 2.5))
LEAD = float(E.get("lead", 0.4))
TAIL = float(E.get("tail", 2.0))
MAXW = int(E.get("caption_words", 10 if FMT == "landscape" else 6))
MARK = E.get("mark", "whambam · explainer")
CSS = (ROOT / "brand" / "style.css").read_text()
# style.css keys format-specific rules off #root.L / #root.V. Keep this format's rules as plain #root rules, drop the other's
# (HyperFrames scopes sub-compositions itself, so the root must not be styled through a class).
OTHER = "V" if CLS == "L" else "L"
CSS = re.sub(r"#root\." + OTHER + r"\b[^{]*\{[^}]*\}\s*", "", CSS).replace(f"#root.{CLS} ", "#root ")
SCRIPT = script.load(EP)
DRAFT = bool(E.get("draft"))

(EP / "compositions").mkdir(exist_ok=True)


def split_scene(src):
    style = "\n".join(re.findall(r"<style>(.*?)</style>", src, flags=re.S))
    js = "\n".join(re.findall(r"<script>(.*?)</script>", src, flags=re.S))
    markup = re.sub(r"<style>.*?</style>|<script>.*?</script>", "", src, flags=re.S).strip()
    return style, markup, js


HELPERS = """
const WORDS = %(words)s;
const WPS = %(wps)s;
const WT = %(wt)s; // real word start times from the narration, or null (then estimated from WPS)
const LEAD = %(lead)s;
const NORM = WORDS.map((w) => w.toLowerCase().replace(/[^a-z0-9']+/g, ""));
function at(phrase, nth) {
  const q = phrase.toLowerCase().split(/\\s+/).map((w) => w.replace(/[^a-z0-9']+/g, "")).filter(Boolean);
  let hit = 0;
  for (let i = 0; i + q.length <= NORM.length; i++) {
    let ok = true;
    for (let j = 0; j < q.length; j++) if (NORM[i + j] !== q[j]) { ok = false; break; }
    if (ok) { if (hit === (nth || 0)) return WT ? WT[i] : LEAD + i / WPS; hit++; }
  }
  throw new Error("cue not found in narration: " + phrase);
}
const tl = gsap.timeline({ paused: true });
function show(sel, t, o) {
  o = o || {};
  return tl.fromTo(sel, { opacity: 0, y: o.y === undefined ? 18 : o.y, x: o.x || 0 },
    { opacity: 1, y: 0, x: 0, duration: o.d || 0.5, ease: "power3.out" }, t);
}
function hide(sel, t, d) {
  return tl.to(sel, { opacity: 0, duration: d || 0.4, ease: "power2.in" }, t);
}
// yt-camera-move (HyperFrames registry): punch-in / camera move on a wrapper, reset, and an edge-defocus pulse
function ytCameraMove(tl, target, at, opts) {
  opts = opts || {};
  var dur = opts.dur === undefined ? 1.2 : opts.dur;
  gsap.set(target, { transformPerspective: 1200, transformOrigin: opts.origin || "50%% 50%%" });
  tl.to(target, { scale: 1 + (opts.zoom === undefined ? 0.11 : opts.zoom), x: opts.slideX || 0, y: opts.slideY || 0,
    rotationX: opts.tilt || 0, rotationY: opts.pan || 0, rotation: opts.roll || 0, duration: dur, ease: opts.ease || "power2.inOut" }, at);
}
function ytCameraReset(tl, target, at, opts) {
  opts = opts || {};
  tl.to(target, { scale: 1, x: 0, y: 0, rotationX: 0, rotationY: 0, rotation: 0, duration: opts.dur === undefined ? 1.2 : opts.dur,
    ease: opts.ease || "power2.inOut" }, at);
}
function ytDefocusPulse(tl, target, at, dur) {
  dur = dur === undefined ? 1.2 : dur;
  tl.to(target, { opacity: 1, duration: dur * 0.45, ease: "power2.out" }, at);
  tl.to(target, { opacity: 0, duration: dur * 0.55, ease: "power2.in" }, at + dur * 0.45);
}
"""


def word_times(words, nar):
    if [w["text"] for w in nar["words"]] != words:
        raise ValueError("narration no longer matches the script (re-run tools/narrate.py)")
    return [LEAD + w["start"] for w in nar["words"]], [LEAD + w["end"] for w in nar["words"]]


total, scenes_out, audio_tags, total_chars = 0.0, [], [], 0
block_hosts = []
for s in E["scenes"]:
    sid = s["id"]
    if sid not in SCRIPT:
        raise SystemExit(f"{sid} is in episode.json but has no '## {sid} · ...' section in SCRIPT.md")
    sc = SCRIPT[sid]
    vo = sc["vo"]
    words = vo.split(" ")
    total_chars += len(vo)
    npath = EP / "assets" / "narration" / f"{sid}.json"
    nar = None
    if npath.exists() and npath.with_suffix(".wav").exists():  # drafts too: only approved samples are ever narrated
        nar = json.loads(npath.read_text())
        try:
            wt, wend = word_times(words, nar)
        except ValueError as e:
            print(f"  WARNING {sid}: {e}; using estimated timing and no audio")
            nar = None
    if nar:
        dur = round(LEAD + nar["duration"] + TAIL, 2)
    else:
        wt = wend = None
        dur = round(LEAD + len(words) / WPS + TAIL, 2)
    dur = max(dur, float(s.get("min_dur", 0)))
    jspec = EP / "scenes" / f"{sid}.json"
    if jspec.exists():
        def tfun(phrase, nth=0, _w=words, _wt=wt):
            q = [dsl.norm(x) for x in phrase.split() if dsl.norm(x)]
            nw = [dsl.norm(x) for x in _w]
            hits = [k for k in range(len(nw) - len(q) + 1) if nw[k:k + len(q)] == q]
            k = hits[nth]
            return _wt[k] if _wt else LEAD + k / WPS
        src = dsl.render(sid, vo, json.loads(jspec.read_text()), W, H, tfun, str(EP))
    elif (EP / "scenes" / f"{sid}.html").exists():
        src = (EP / "scenes" / f"{sid}.html").read_text()
    else:
        src = ""
        print(f"  NOTE {sid}: no scenes/{sid}.json yet (captions only)")
    style, markup, js = split_scene(src)
    if jspec.exists():  # camera rig: entry whip-in, slow drift, punch-ins (camera elements), zoom-through exit
        markup = (f'<div class="cam" id="{sid}-cam"><div class="cam" id="{sid}-drift"><div class="cam" id="{sid}-punch">\n{markup}\n</div></div></div>'
                  f'<div class="yt-cm-defocus" id="{sid}-defocus"></div>')
        js = (f'tl.fromTo("#{sid}-cam", {{ opacity: 0, scale: 1.12, filter: "blur(14px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.55, ease: "power3.out" }}, 0);\n'
              f'tl.fromTo("#{sid}-drift", {{ scale: 1, x: 0 }}, {{ scale: 1.035, x: -18, duration: DUR, ease: "sine.inOut" }}, 0);\n'
              f'tl.to("#{sid}-cam", {{ opacity: 0, scale: 1.2, filter: "blur(12px)", duration: 0.45, ease: "power2.in" }}, DUR - 0.45);\n') + js
    if jspec.exists():  # lively house style: an ambient glow blooms behind every spec-built scene, then breathes a little
        gx, gy, gs = ((W - 1400) // 2, -160, 1400) if FMT == "landscape" else (40, 180, 1000)
        markup = f'<div class="lvglow" id="{sid}-glow" style="left:{gx}px;top:{gy}px;width:{gs}px;height:{gs}px"></div>\n' + markup
        js = (f'tl.fromTo("#{sid}-glow", {{ opacity: 0, scale: 0.85 }}, {{ opacity: 0.8, scale: 1, duration: 1.6, ease: "sine.out" }}, 0);\n'
              f'tl.to("#{sid}-glow", {{ scale: 1.06, duration: 2.4, ease: "sine.inOut", yoyo: true, repeat: {max(0, int((dur - 2) // 2.4) - 1)} }}, 1.6);\n') + js

    subs, sub_tw = [], []
    if s.get("captions", True):
        for k, (a, b) in enumerate(chunks(words, MAXW)):
            t0 = wt[a] if nar else LEAD + a / WPS
            t1 = wend[b - 1] if nar else LEAD + b / WPS
            subs.append(f'<div class="sub" id="{sid}-sub{k}"><span>{html.escape(" ".join(words[a:b]))}</span></div>')
            sub_tw.append(
                f'tl.fromTo("#{sid}-sub{k}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.12, ease: "none" }}, {t0:.3f});'
                f'tl.to("#{sid}-sub{k}", {{ opacity: 0, duration: 0.12, ease: "none" }}, {max(t0 + 0.2, t1 - 0.17):.3f});')

    tag = f"<b>{html.escape(sc['tag'])}</b>" if sc["tag"] else ""
    header = "" if s.get("bare") else (f'<div class="mark" data-layout-ignore><i></i>{html.escape(MARK)}</div>\n'
                                       f'<div class="tag">{tag}{html.escape(sc["title"])}</div>')
    body = f"""<template>
<style>
{CSS}
{style}
</style>
<div id="root" data-composition-id="{sid}" data-start="0" data-duration="{dur}" data-width="{W}" data-height="{H}">
{header}
{markup}
{chr(10).join(subs)}
</div>
<script>
{HELPERS % {'words': json.dumps(words), 'wps': WPS, 'lead': LEAD, 'wt': json.dumps([round(x, 3) for x in wt]) if nar else 'null'}}
const DUR = {dur};
{js}
{chr(10).join(sub_tw)}
tl.set({{}}, {{}}, DUR);
window.__timelines["{sid}"] = tl;
</script>
</template>
"""
    (EP / "compositions" / f"{sid}.html").write_text(body)
    if nar:
        audio_tags.append(f'      <audio id="vo-{sid}" class="clip" data-start="{round(total + LEAD, 2)}" data-duration="{nar["duration"]}" '
                          f'data-track-index="3" src="assets/narration/{sid}.wav"></audio>')
    # registry blocks (full-scene HyperFrames catalogue items) mounted under this scene at spoken cues
    def cue_t(c, sid=sid, words=words, wt=wt, nar=nar):
        q = [dsl.norm(x) for x in c.split() if dsl.norm(x)]
        nw = [dsl.norm(x) for x in words]
        hits = [j for j in range(len(nw) - len(q) + 1) if nw[j:j + len(q)] == q]
        if not hits:
            raise SystemExit(f"{sid}: block cue not found in narration: {c!r}")
        return wt[hits[0]] if nar else LEAD + hits[0] / WPS
    for k, b in enumerate(s.get("blocks", [])):
        at = b.get("at", 0)
        t = float(at) if isinstance(at, (int, float)) else cue_t(at)
        t += float(b.get("delay", 0))
        bdur = float(b.get("dur", 5))
        if b.get("until"):
            bdur = cue_t(b["until"]) - t + float(b.get("hold", 0))
        if b.get("gen"):
            b = dict(b)
            b["src"], b["id"] = blockgen.make(EP, sid, k, b, bdur, lambda c, t=t: cue_t(c) - t)
        vv = json.dumps(b.get("vars", {})).replace("'", "&#39;")
        block_hosts.append(f'      <div id="{sid}-blk{k}" data-composition-id="{b["id"]}" data-composition-src="{b["src"]}" data-start="{round(total + t, 2)}" '
                           f'data-duration="{round(bdur, 2)}" data-track-index="0" data-width="{W}" data-height="{H}" data-variable-values=\'{vv}\'></div>')
    scenes_out.append((sid, s, sc, round(total, 2), dur, len(words), len(vo), bool(nar)))
    total += dur

hosts = "\n".join(
    f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{start}" data-duration="{dur}" '
    f'data-track-index="1" data-width="{W}" data-height="{H}" data-track-kind="graphics"></div>'
    for sid, s, sc, start, dur, *_ in scenes_out)
total = round(total, 2)
grid = 135 if FMT == "landscape" else 135
index = f"""<!doctype html>
<!-- GENERATED by tools/build.py from episode.json, SCRIPT.md and scenes/. Edit those, not this file. -->
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #050807; }}
      #root {{
        position: relative;
        width: {W}px;
        height: {H}px;
        overflow: hidden;
        background:
          linear-gradient(rgba(95, 227, 174, 0.035) 1px, transparent 1px) 0 0 / {grid}px {grid}px,
          linear-gradient(90deg, rgba(95, 227, 174, 0.035) 1px, transparent 1px) 0 0 / {grid}px {grid}px,
          radial-gradient({int(W * 0.7)}px {int(H * 0.7)}px at 30% 35%, #0d2219 0%, rgba(5, 8, 7, 0) 70%),
          radial-gradient({int(W * 0.5)}px {int(H * 0.5)}px at 85% 90%, rgba(244, 183, 64, 0.06) 0%, rgba(5, 8, 7, 0) 70%),
          #050807;
      }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{W}" data-height="{H}">
{chr(10).join(block_hosts)}
{hosts}
{chr(10).join(audio_tags)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
(EP / "index.html").write_text(index)

chap = [(start, s["yt_chapter"]) for sid, s, sc, start, *_ in scenes_out if s.get("yt_chapter")]
if chap:
    lines = [f"{int(t // 60)}:{int(t % 60):02d} {name}" for t, name in chap]
    (EP / "youtube-chapters.txt").write_text("\n".join(lines) + "\n")
    if chap[0][0] != 0:
        print("  WARNING youtube chapters: the first chapter must start at 0:00")
    if len(chap) < 3:
        print("  WARNING youtube chapters: YouTube needs at least 3")
    for (a, n), (b, _) in zip(chap, chap[1:] + [(total, None)]):
        if b - a < 10:
            print(f"  WARNING youtube chapter '{n}' is shorter than 10 s")

m, sec = divmod(total, 60)
print(f"built {EP.name} ({FMT} {W}x{H}{', DRAFT' if DRAFT else ''}): {len(scenes_out)} scenes, {int(m)}:{sec:05.2f} total")
for sid, s, sc, start, dur, nw, nc, narrated in scenes_out:
    print(f"  {sid:<4} start {start:7.2f}s  dur {dur:6.2f}s  {nw:>4} words  {nc:>5} chars  {'NARRATED' if narrated else 'estimated'}  {sc['tag']:<3} {sc['title']}")
print(f"narration text: {total_chars} characters (unnarrated scenes estimated at {WPS * 60:.0f} wpm)")
