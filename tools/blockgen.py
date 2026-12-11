"""Per-mount copies of HyperFrames catalogue blocks with our content, timing and colours.

A block in episode.json may carry "gen": {"kind": ..., ...}. build.py calls make() with the mount's duration
and a cue resolver (spoken cue -> seconds from the block's start). make() writes
compositions/gen/<sid>-<k>-<kind>.html from the installed block in compositions/ and returns (src, id).
Each copy gets its own composition id so two mounts never share a timeline.
"""
import json
import re
from pathlib import Path

DARK = {
    '--mk-font: "Inter", -apple-system, sans-serif;': '--mk-font: "Space Grotesk", sans-serif;',
    "--mk-ink-dark: #f5f5f7;": "--mk-ink-dark: #eef3ee;",
    "--mk-ink-dim-dark: #a1a1a6;": "--mk-ink-dim-dark: #8ea89b;",
    "--mk-accent-dark: #7d5cff;": "--mk-accent-dark: #f4b740;",
}


def _base(EP, name):
    return (EP / "compositions" / f"{name}.html").read_text()


def _retime(s, dur):
    s = re.sub(r"var DUR = [0-9.]+;", f"var DUR = {dur};", s)
    return re.sub(r'data-duration="[0-9.]+"', f'data-duration="{dur}"', s)


def _rename(s, old, new):
    return re.sub(r'(["\'])' + re.escape(old) + r"\1", lambda m: m.group(1) + new + m.group(1), s)


def _config(s, cfg):
    new = "var CONFIG = " + json.dumps(cfg, ensure_ascii=False, indent=2) + ";"
    out, n = re.subn(r"var CONFIG = \{.*?\n\s*\};", lambda m: new, s, count=1, flags=re.S)
    assert n == 1, "CONFIG not found"
    return out


def _mk(s):
    for a, b in DARK.items():
        s = s.replace(a, b)
    return s


# ---- code: a small tokenizer that colours Swift and Rust in the github-dark palette the blocks use ----
KW = set("""let var func final class struct enum case static return if else guard for in while defer do try catch throw throws
import pub fn impl trait use mod self Self mut where match as true false nil some any async await private public init
extension protocol switch default break continue repeat lazy inout override""".split())
TOK = re.compile(r'(//[^\n]*)|("(?:[^"\\\n]|\\.)*")|(\b\d[\d_.]*\b)|([A-Za-z_][A-Za-z0-9_]*)|(\n)|(\s+)|(.)')


def tokens(code, tag):
    out, toks = [], list(TOK.finditer(code))
    for i, m in enumerate(toks):
        c, color = m.group(0), "#E1E4E8"
        if m.group(1):
            color = "#6A737D"
        elif m.group(2):
            color = "#9ECBFF"
        elif m.group(3):
            color = "#79B8FF"
        elif m.group(4):
            nxt = code[m.end():m.end() + 1]
            if c in KW:
                color = "#F97583"
            elif nxt == "(":
                color = "#B392F0"
            elif c[0].isupper():
                color = "#79B8FF"
        out.append({"key": f"{tag}-{i}", "content": c, "color": color, "fontStyle": 0})
    return out


def _tokens_js(seq, states, lang):
    T = {seq: {"lang": lang, "theme": "github-dark", "bg": "#24292e", "fg": "#e1e4e8",
               "states": [{"code": c, "tokens": tokens(c, f"s{j}")} for j, c in enumerate(states)]}}
    return "window.__TOKENS = " + json.dumps(T, ensure_ascii=False) + ";"


def _code(EP, name, g, seq, states, extra):
    s = _base(EP, name)
    s = re.sub(r"window\.__TOKENS = \{.*?\n      \};", lambda m: _tokens_js(seq, states, g.get("lang", "swift")), s, count=1, flags=re.S)
    s = re.sub(r'<span class="filename"\s*>\s*<span class="accent">.*?</span\s*>.*?</span\s*>',
               f'<span class="filename"><span class="accent">{g["file"]}</span> — {g.get("note", "")}</span>', s, count=1, flags=re.S)
    s = re.sub(r"window\.__BLOCK = \{.*?\};", lambda m: "window.__BLOCK = " + json.dumps(extra) + ";", s, count=1, flags=re.S)
    # our ground and accent instead of the blue/green editor backdrop
    s = s.replace("#1f6feb55", "#f4b74033").replace("#2ea04355", "#5fe3ae22")
    s = s.replace("radial-gradient(1200px 700px at 50% 18%, #0e1726 0%, #070b12 55%, #05070b 100%)",
                  "radial-gradient(1200px 700px at 50% 18%, #0d2219 0%, #07100c 55%, #050807 100%)")
    return s


def make(EP, sid, k, b, dur, cue):
    g = b["gen"]
    kind = g["kind"]
    dur = round(dur, 2)
    new_id = f"{sid}-{k}-{kind}"

    def rel(x, default):
        if x is None:
            return default
        return round(max(0.0, cue(x)), 2) if isinstance(x, str) else float(x)

    if kind == "specs":
        s = _mk(_base(EP, "mk-specs-list"))
        rows = [{"label": r["label"], "value": r.get("value", ""), "t": rel(r.get("at"), 0.3 + i * 0.18)} for i, r in enumerate(g["rows"])]
        s = _config(s, {"scheme": "dark", "rows": rows, "underline": True, "lineWidth": g.get("lineWidth", 760), "scrim": 0,
                        "x": g.get("x", 160), "rowGap": g.get("rowGap", 40), "stagger": 0.18, "animationIn": True, "animationOut": True})
        s = s.replace("var t0 = (CONFIG.animationIn ? 0.3 : 0) + i * CONFIG.stagger;", "var t0 = r.t;")
        s = s.replace("font-size: 46px;", f"font-size: {g.get('size', 50)}px;").replace("font-size: 40px;", f"font-size: {g.get('vsize', 44)}px;")
        old = "mk-specs-list"
    elif kind == "stat":
        s = _mk(_base(EP, "mk-progress-stat"))
        s = _config(s, {"scheme": "dark", "value": g["value"], "suffix": g.get("suffix", ""), "label": g["label"],
                        "caption": g.get("caption", ""), "max": g.get("max", g["value"]), "trackWidth": g.get("trackWidth", 560),
                        "x": g.get("x"), "y": g.get("y"), "animationIn": True, "animationOut": True})
        old = "mk-progress-stat"
    elif kind == "callout":
        s = _base(EP, "mk-callout-highlight")
        s = _config(s, {"scheme": "dark", "text": g["text"], "fontSize": g.get("size", 64), "lineHeight": 1.3,
                        "maxWidth": g.get("maxWidth", 1300), "x": g.get("x"), "y": g.get("y"), "align": g.get("align", "left"),
                        "sweep": {"start": rel(g.get("from"), 0.8), "end": rel(g.get("to"), dur - 1.0)},
                        "animationIn": True, "animationOut": True})
        s = s.replace('font-family: "Inter"', 'font-family: "Space Grotesk"')
        old = "mk-callout-highlight"
    elif kind == "hw":
        s = _base(EP, "hw-title")
        s = _config(s, {"text": g["text"], "fontSize": g.get("size", 120), "scheme": "chalk",
                        "sweep": {"enabled": True, "start": rel(g.get("from"), 0.6), "end": rel(g.get("to"), min(dur - 0.8, 2.6))},
                        "underline": {"enabled": True, "wobble": 6}, "boil": {"enabled": True, "amp": 1.4, "rot": 0.3, "frameDrop": 3},
                        "seed": g.get("seed", 8), "x": g.get("x"), "y": g.get("y"), "animationIn": True, "animationOut": True})
        old = "hw-title"
    elif kind == "diff":
        s = _code(EP, "code-diff", g, "diff", [g["before"], g["after"]],
                  {"id": new_id, "effect": "diff", "seq": "diff", "duration": dur})
        old = "code-diff"
    elif kind == "scroll":
        s = _code(EP, "code-scroll", g, "scroll", [g["code"]],
                  {"id": new_id, "effect": "scroll", "seq": "scroll", "line": g["line"], "duration": dur})
        old = "code-scroll"
    elif kind == "showcase":
        s = _base(EP, "app-showcase")
        for side, img in zip(("left", "center", "right"), g["images"]):
            tag = f'<div class="s3-screen s3-screen-{side}">'
            s = s.replace(tag, tag + f'<img src="{img}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:10" />', 1)
        s = s.replace("background: linear-gradient(160deg, #f1f2ec 0%, #e8ecda 40%, #f1f2ec 100%);", "background: transparent;")
        s = s.replace("rgba(228, 250, 114, 0.18)", "rgba(244, 183, 64, 0.16)")
        s = s.replace("0 24px 64px rgba(39, 31, 21, 0.35)", "0 30px 90px rgba(0, 0, 0, 0.65)")
        s = s.replace("background: #271f15;", "background: #0a0d0c;")
        old = "app-showcase"
    else:
        raise SystemExit(f"{sid}: unknown gen kind {kind}")

    s = _retime(_rename(s, old, new_id), dur)
    out = EP / "compositions" / "gen" / f"{new_id}.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(s)
    return f"compositions/gen/{new_id}.html", new_id
