"""Building blocks for the "lively" Shorts style (piloted on 07-short-last-18-squares, approved 2026-11-13).

A Short's make_scene.py composes these into scenes/s01.html (tools/build.py then adds header, captions and narration).
Rules of the style: every motion follows the narration (cues are spoken words, via at()); nothing loops forever;
from-states of anything that appears later are invisible, so seeking backwards never leaves stray marks.

Pieces: PRELUDE (helpers), BASE_CSS, glow(), hook(), board() (3D board, real Othello moves with 3D flips, ripples,
optional live score, flip-count badges, square-weight heatmap), counter(), slam() (kinetic text), cards() (split-tilt),
waffle() (100-square stat grid), cta(), write().
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dsl import Othello, sq_rc  # noqa: E402

PRELUDE = """
const setTxt = (id, v, dec, sep) => { const n = Number(v); document.getElementById(id).textContent =
  sep ? Math.round(n).toLocaleString("en-US") : n.toFixed(dec || 0); };
"""

BASE_CSS = """
.lv-glow{position:absolute;left:40px;top:180px;width:1000px;height:1000px;border-radius:50%;
 background:radial-gradient(circle,rgba(244,183,64,.30),rgba(244,183,64,0) 62%);opacity:0;pointer-events:none}
.lv-hook{position:absolute;left:70px;top:560px;width:940px;text-align:center;font:700 128px/1.04 var(--sans);letter-spacing:-.035em}
.lv-hook .pm{color:var(--gold);display:inline-block}
.lv-hook .mk{position:absolute;left:180px;height:18px;border-radius:9px;background:var(--gold);transform-origin:left center;opacity:.9}
.lv-stage{position:absolute;perspective:1600px;opacity:0}
.lv-board{position:absolute;inset:0;border-radius:16px;background:var(--felt);transform-style:preserve-3d;box-shadow:0 0 0 12px #071a12,0 50px 110px rgba(0,0,0,.65)}
.lv-cell{position:absolute;border:1px solid rgba(0,0,0,.42)}
.lv-heat{position:absolute;opacity:0}
.lv-dw{position:absolute;perspective:600px}
.lv-d3{position:absolute;inset:0;transform-style:preserve-3d}
.lv-face{position:absolute;inset:0;border-radius:50%;backface-visibility:hidden;-webkit-backface-visibility:hidden}
.lv-fb{background:radial-gradient(circle at 35% 30%,#3a3d3b 0%,#0a0c0b 62%);box-shadow:0 5px 10px rgba(0,0,0,.55)}
.lv-fw{background:radial-gradient(circle at 35% 30%,#fff 0%,#f3efe4 55%,#cfc8b6 100%);transform:rotateY(180deg);box-shadow:0 5px 10px rgba(0,0,0,.45)}
.lv-ripple{position:absolute;width:120px;height:120px;border-radius:50%;border:5px solid var(--gold);opacity:0}
.lv-badge{position:absolute;display:flex;align-items:center;justify-content:center;border-radius:50%;font:700 34px/1 var(--mono);opacity:0}
.lv-hint{position:absolute;border-radius:50%;border:5px solid var(--gold);background:rgba(244,183,64,.18);opacity:0}
.lv-score{position:absolute;opacity:0}
.lv-score .lbl{position:absolute;top:0;font:700 46px/1 var(--mono);font-variant-numeric:tabular-nums}
.lv-score .lb{left:0;color:#d9dfdb} .lv-score .lw{right:0;color:#fbf8ef}
.lv-score .track{position:absolute;left:0;top:70px;height:34px;border-radius:17px;background:#f3efe4;overflow:hidden}
.lv-score .barB{position:absolute;left:0;top:0;height:34px;background:#1d2220;transform-origin:left center}
.lv-slam{position:absolute;left:70px;width:940px;text-align:center;font:700 96px/1.05 var(--sans);letter-spacing:-.03em;opacity:0}
.lv-slam .mk{position:absolute;height:16px;border-radius:8px;transform-origin:left center}
.lv-card{position:absolute;border-radius:24px;border:3px solid var(--line);background:var(--panel);text-align:center;opacity:0;transform-style:preserve-3d}
.lv-card .t{margin-top:38px;font:700 32px/1 var(--mono);letter-spacing:.1em}
.lv-card .n{margin-top:30px;font:700 110px/1 var(--sans);letter-spacing:-.04em;font-variant-numeric:tabular-nums}
.lv-num{position:absolute;left:70px;width:940px;text-align:center;opacity:0}
.lv-num .v{display:inline-block;font:700 190px/1 var(--sans);letter-spacing:-.04em;font-variant-numeric:tabular-nums;transform-origin:center}
.lv-num .l{margin-top:16px;font:500 32px/1.2 var(--mono);color:var(--muted);letter-spacing:.06em}
.lv-waffle{position:absolute;opacity:0}
.lv-waffle i{position:absolute;border-radius:6px;background:rgba(142,168,155,.18)}
.lv-cta{position:absolute;left:190px;top:820px;width:700px;height:200px;border-radius:28px;background:var(--gold);color:#1a1204;text-align:center;opacity:0}
.lv-cta .a{margin-top:42px;font:700 54px/1.1 var(--sans)}
.lv-cta .b{margin-top:10px;font:600 28px/1 var(--mono);letter-spacing:.1em}
.lv-arrow{position:absolute;left:510px;top:1050px;font:700 80px/1 var(--sans);color:var(--gold);opacity:0}
"""


def glow():
    return ('<div class="lv-glow" id="glow"></div>',
            'tl.fromTo("#glow", { opacity: 0, scale: 0.8 }, { opacity: 0.8, scale: 1, duration: 1.6, ease: "sine.out" }, 0);\n'
            'tl.to("#glow", { scale: 1.08, duration: 2.4, ease: "sine.inOut", yoyo: true, repeat: 7 }, 1.6);\n')


def hook(line1, accent, exit_cue, mark_top=268, mark_w=580, top=560):
    """Opening question, visible on frame 0, with a marker sweep under the accent; flies up at exit_cue."""
    m = (f'<div class="lv-hook" id="hook" style="top:{top}px">{line1}<br><span class="pm">{accent}</span>'
         f'<div class="mk" style="top:{mark_top}px;width:{mark_w}px;left:{(940 - mark_w) // 2}px"></div></div>')
    j = (f'tl.set("#hook", {{ opacity: 1 }}, 0);\n'
         f'tl.fromTo("#hook .mk", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.5, ease: "power3.out" }}, 0.35);\n'
         f'tl.fromTo("#hook .pm", {{ scale: 1 }}, {{ scale: 1.08, duration: 0.18, ease: "power2.out", yoyo: true, repeat: 1 }}, 0.35);\n'
         f'tl.to("#hook", {{ y: -360, scale: 0.55, opacity: 0, duration: 0.6, ease: "power3.in" }}, at({json.dumps(exit_cue)}) - 0.1);\n')
    return m, j


def board(pid, pos, x, y, size, enter_at, moves=(), moves_from=None, every=0.42, to_move="B", score=None,
          badges=None, heat=None, hints=None, tilt=10):
    """3D board. enter_at: JS time expression. moves: squares played with real rules from moves_from (JS expr).
    score: {"y": px} adds a live disc count + bar under the board. badges: {"at": expr, "items": {sq: text}} number chips on
    squares. heat: {"at": expr, "weights": 64 ints a1..h8} square-value heatmap. hints: {"at": expr, "squares": [...]}.
    Returns (markup, js, info) where info has per-move data."""
    C = size / 8
    D = C * 0.82
    g = Othello(pos, to_move)
    init = {rc: (0 if col == "B" else 180) for rc, col in g.g.items()}
    data = []
    for sq in moves:
        rc = sq_rc(sq)
        who, flips = g.play(sq)
        data.append({"sq": sq, "rc": list(rc), "who": who, "flips": [list(f) for f in flips],
                     "b": sum(v == "B" for v in g.g.values()), "w": sum(v == "W" for v in g.g.values())})
    placed = {tuple(m["rc"]): m for m in data}
    cells = "".join(f'<div class="lv-cell" style="left:{k * C:.1f}px;top:{r * C:.1f}px;width:{C:.1f}px;height:{C:.1f}px"></div>'
                    for r in range(8) for k in range(8))
    heat_html = ""
    if heat:
        w = heat["weights"]
        for i, v in enumerate(w):  # index 0 = a1
            r, k = 7 - i // 8, i % 8
            col = f"rgba(244,183,64,{min(1, v / 100):.2f})" if v > 0 else f"rgba(255,122,102,{min(1, -v / 50):.2f})"
            heat_html += (f'<div class="lv-heat {pid}-heat" style="left:{k * C + 3:.1f}px;top:{r * C + 3:.1f}px;width:{C - 6:.1f}px;'
                          f'height:{C - 6:.1f}px;border-radius:10px;background:{col}"></div>')
            if abs(v) >= 20:
                heat_html += (f'<div class="lv-heat {pid}-heat" style="left:{k * C:.1f}px;top:{r * C + C / 2 - 16:.1f}px;width:{C:.1f}px;'
                              f'text-align:center;font:700 28px/32px var(--mono);color:{"#1a1204" if v > 0 else "#fff"}">{v:+d}</div>')
    discs = []
    for (r, k) in sorted(set(init) | set(placed)):
        rot = init[(r, k)] if (r, k) in init else (0 if placed[(r, k)]["who"] == "B" else 180)
        discs.append(f'<div class="lv-dw" id="{pid}d{r}{k}" style="left:{k * C + (C - D) / 2:.1f}px;top:{r * C + (C - D) / 2:.1f}px;'
                     f'width:{D:.1f}px;height:{D:.1f}px;opacity:{1 if (r, k) in init else 0}">'
                     f'<div class="lv-d3" id="{pid}d{r}{k}r" style="transform:rotateY({rot}deg)"><div class="lv-face lv-fb"></div>'
                     f'<div class="lv-face lv-fw"></div></div></div>')
    ripples = "".join(f'<div class="lv-ripple" id="{pid}rp{i}" style="left:{m["rc"][1] * C + C / 2 - 60:.1f}px;'
                      f'top:{m["rc"][0] * C + C / 2 - 60:.1f}px"></div>' for i, m in enumerate(data))
    badge_html = ""
    for sq, txt in (badges or {}).get("items", {}).items():
        r, k = sq_rc(sq)
        badge_html += (f'<div class="lv-badge {pid}-badge" style="left:{k * C + C * 0.14:.1f}px;top:{r * C + C * 0.14:.1f}px;'
                       f'width:{C * 0.72:.1f}px;height:{C * 0.72:.1f}px;background:{"var(--gold)" if txt.endswith("!") else "rgba(244,183,64,.25)"};'
                       f'color:{"#1a1204" if txt.endswith("!") else "#f4e2b8"}">{txt.rstrip("!")}</div>')
    hint_html = ""
    for sq in (hints or {}).get("squares", []):
        r, k = sq_rc(sq)
        hint_html += (f'<div class="lv-hint {pid}-hint" style="left:{k * C + C * 0.25:.1f}px;top:{r * C + C * 0.25:.1f}px;'
                      f'width:{C * 0.5:.1f}px;height:{C * 0.5:.1f}px"></div>')
    b0, w0 = sum(v == 0 for v in init.values()), sum(v == 180 for v in init.values())
    score_html = ""
    if score:
        score_html = (f'<div class="lv-score" id="{pid}score" style="left:70px;top:{score["y"]}px;width:940px;height:120px">'
                      f'<div class="lbl lb">● BLACK <span id="{pid}nb">{b0}</span></div><div class="lbl lw"><span id="{pid}nw">{w0}</span> WHITE ○</div>'
                      f'<div class="track" style="width:940px"><div class="barB" id="{pid}barB" style="width:940px"></div></div></div>')
    markup = (f'<div class="lv-stage" id="{pid}stage" style="left:{x}px;top:{y}px;width:{size}px;height:{size}px">'
              f'<div class="lv-board" id="{pid}board">{cells}{heat_html}{"".join(discs)}{ripples}{badge_html}{hint_html}</div></div>{score_html}')
    js = [f'tl.fromTo("#{pid}stage", {{ opacity: 0, y: 140, rotationX: 55, scale: 0.75, transformPerspective: 1400 }}, '
          f'{{ opacity: 1, y: 0, rotationX: {tilt}, scale: 1, duration: 0.9, ease: "back.out(1.4)" }}, {enter_at});']
    if score:
        js.append(f'tl.set("#{pid}barB", {{ scaleX: {b0 / (b0 + w0):.4f} }}, 0);')
        js.append(f'tl.fromTo("#{pid}score", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }}, ({enter_at}) + 0.4);')
    if heat:
        js.append(f'tl.fromTo(".{pid}-heat", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)", '
                  f'stagger: {{ each: 0.012, from: "edges" }} }}, {heat["at"]});')
        if heat.get("out"):
            js.append(f'tl.to(".{pid}-heat", {{ opacity: 0, duration: 0.4 }}, {heat["out"]});')
    if badges:
        js.append(f'tl.fromTo(".{pid}-badge", {{ opacity: 0, scale: 0 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(3)", stagger: 0.07 }}, {badges["at"]});')
        if badges.get("out"):
            js.append(f'tl.to(".{pid}-badge", {{ opacity: 0, scale: 0.5, duration: 0.25 }}, {badges["out"]});')
    if hints:
        js.append(f'tl.fromTo(".{pid}-hint", {{ opacity: 0, scale: 0.3 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.5)", stagger: 0.1 }}, {hints["at"]});')
        if hints.get("out"):
            js.append(f'tl.to(".{pid}-hint", {{ opacity: 0, duration: 0.3 }}, {hints["out"]});')
    if data:
        ang = {f"{r},{k}": v for (r, k), v in init.items()}
        js.append(f'(() => {{ const MV = {json.dumps(data)}; const ang = {json.dumps(ang)}; let b = {b0}, w = {w0}; const T0 = {moves_from};')
        js.append(f'''MV.forEach((m, i) => {{
  const t = T0 + i * {every}; const id = "#{pid}d" + m.rc[0] + m.rc[1];
  ang[m.rc[0] + "," + m.rc[1]] = m.who === "B" ? 0 : 180;
  tl.set(id + "r", {{ rotationY: m.who === "B" ? 0 : 180 }}, t - 0.01);
  tl.fromTo(id, {{ opacity: 0, scale: 1.9, y: -30 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.34, ease: "back.out(2.6)" }}, t);
  tl.fromTo("#{pid}rp" + i, {{ opacity: 0, scale: 0.3 }}, {{ opacity: 0.9, scale: 0.55, duration: 0.06, ease: "none" }}, t + 0.05);
  tl.to("#{pid}rp" + i, {{ opacity: 0, scale: 1.9, duration: 0.45, ease: "power2.out" }}, t + 0.11);
  m.flips.forEach((f, j) => {{ const key = f[0] + "," + f[1]; ang[key] = (ang[key] || 0) + 180; const tf = t + 0.16 + 0.05 * j;
    tl.to("#{pid}d" + f[0] + f[1] + "r", {{ rotationY: ang[key], duration: 0.32, ease: "power2.inOut" }}, tf);
    tl.fromTo("#{pid}d" + f[0] + f[1], {{ y: 0 }}, {{ y: -10, duration: 0.16, ease: "power1.out", yoyo: true, repeat: 1 }}, tf); }});''')
        if score:
            js.append(f'''  const pb = {{ v: b }}, pw = {{ v: w }};
  tl.fromTo(pb, {{ v: b }}, {{ v: m.b, duration: 0.3, ease: "power2.out", onUpdate: () => setTxt("{pid}nb", pb.v) }}, t + 0.2);
  tl.fromTo(pw, {{ v: w }}, {{ v: m.w, duration: 0.3, ease: "power2.out", onUpdate: () => setTxt("{pid}nw", pw.v) }}, t + 0.2);
  tl.to("#{pid}barB", {{ scaleX: m.b / (m.b + m.w), duration: 0.35, ease: "power2.out" }}, t + 0.2);''')
        js.append("  b = m.b; w = m.w; });\n})();")
    return markup, "\n".join(js) + "\n", {"moves": data, "C": C}


def counter(cid, value, at, top, color="var(--mint)", prefix="", suffix="", label="", dec=0, sep=False, size=190):
    """counting-dynamic-scale: the number counts up while it grows into place."""
    m = (f'<div class="lv-num" id="{cid}" style="top:{top}px"><div class="v" style="color:{color};font-size:{size}px">{prefix}'
         f'<span id="{cid}n">0</span>{suffix}</div><div class="l">{label}</div></div>')
    j = (f'tl.set("#{cid}", {{ opacity: 1 }}, {at});\n'
         f'tl.fromTo("#{cid} .v", {{ scale: 0.45 }}, {{ scale: 1, duration: 1.2, ease: "power3.out" }}, {at});\n'
         f'(() => {{ const p = {{ v: 0 }}; tl.to(p, {{ v: {value}, duration: 1.2, ease: "power3.out", '
         f'onUpdate: () => setTxt("{cid}n", p.v, {dec}, {str(sep).lower()}) }}, {at}); }})();\n'
         f'tl.fromTo("#{cid} .l", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, ({at}) + 0.8);\n')
    return m, j


def slam(sid, html_text, at, top, color="var(--text)", size=96, mark=None, mark_at=None, mode="slam"):
    """Kinetic line: 'slam' (scale-in with a tilt) or 'snap' (slides in from the right). mark = colour of a marker sweep."""
    mk = (f'<div class="mk" style="top:{int(size * 1.12)}px;left:150px;width:640px;background:{mark}"></div>' if mark else "")
    m = f'<div class="lv-slam" id="{sid}" style="top:{top}px;color:{color};font-size:{size}px">{html_text}{mk}</div>'
    if mode == "slam":
        j = f'tl.fromTo("#{sid}", {{ opacity: 0, scale: 1.5, rotation: -3 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.45, ease: "back.out(2.2)" }}, {at});\n'
    else:
        j = f'tl.fromTo("#{sid}", {{ opacity: 0, x: 220 }}, {{ opacity: 1, x: 0, duration: 0.45, ease: "power4.out" }}, {at});\n'
    if mark:
        j += f'tl.fromTo("#{sid} .mk", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.5, ease: "power3.out" }}, {mark_at or f"({at}) + 0.4"});\n'
    return m, j


def cards(left, right, at, top=300, h=330):
    """split-tilt cards: left = (id, title, body_html, color), same for right; they swing in from the sides."""
    out_m, out_j = [], []
    for side, (cid, title, body, color) in (("L", left), ("R", right)):
        x = 70 if side == "L" else 580
        out_m.append(f'<div class="lv-card" id="{cid}" style="left:{x}px;top:{top}px;width:430px;height:{h}px;border-color:{color}">'
                     f'<div class="t" style="color:{color}">{title}</div>{body}</div>')
        dx, ry = (-260, 35) if side == "L" else (260, -35)
        out_j.append(f'tl.fromTo("#{cid}", {{ opacity: 0, x: {dx}, rotationY: {ry}, transformPerspective: 1200 }}, '
                     f'{{ opacity: 1, x: 0, rotationY: {10 if side == "L" else -10}, duration: 0.6, ease: "power3.out" }}, ({at}) + {0 if side == "L" else 0.15});')
    return "".join(out_m), "\n".join(out_j) + "\n"


def waffle(wid, pct, at, top, color="var(--gold)", label=""):
    """100-square stat grid: pct squares fill in, staggered from the top-left."""
    cell, gap = 72, 10
    x0 = (1080 - (10 * cell + 9 * gap)) // 2
    sq = "".join(f'<i style="left:{(i % 10) * (cell + gap)}px;top:{(i // 10) * (cell + gap)}px;width:{cell}px;height:{cell}px"></i>' for i in range(100))
    fill = "".join(f'<i class="{wid}-f" style="left:{(i % 10) * (cell + gap)}px;top:{(i // 10) * (cell + gap)}px;width:{cell}px;height:{cell}px;'
                   f'background:{color};opacity:0"></i>' for i in range(pct))
    m = (f'<div class="lv-waffle" id="{wid}" style="left:{x0}px;top:{top}px;width:{10 * cell + 9 * gap}px;height:{10 * cell + 9 * gap}px">{sq}{fill}</div>'
         f'<div class="lv-num" id="{wid}lab" style="top:{top + 10 * (cell + gap) + 20}px"><div class="l" style="font-size:34px;color:var(--text)">{label}</div></div>')
    j = (f'tl.fromTo("#{wid}", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }}, {at});\n'
         f'tl.fromTo(".{wid}-f", {{ opacity: 0, scale: 0.3 }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)", stagger: 0.012 }}, ({at}) + 0.2);\n'
         f'tl.fromTo("#{wid}lab", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, ({at}) + 0.5);\n')
    return m, j


def cta(cue):
    m = '<div class="lv-cta" id="cta"><div class="a">Full explainer</div><div class="b">LINKED BELOW</div></div><div class="lv-arrow" id="arrow">↓</div>'
    j = (f'tl.fromTo("#cta", {{ opacity: 0, scale: 0 }}, {{ opacity: 1, scale: 1, duration: 0.55, ease: "back.out(2.2)" }}, at({json.dumps(cue)}) + 0.2);\n'
         f'tl.fromTo("#arrow", {{ opacity: 0, y: -20 }}, {{ opacity: 1, y: 0, duration: 0.3 }}, at({json.dumps(cue)}) + 0.6);\n'
         f'tl.to("#arrow", {{ y: 26, duration: 0.4, ease: "sine.inOut", yoyo: true, repeat: 3 }}, at({json.dumps(cue)}) + 0.9);\n')
    return m, j


def hide(sels, at, y=-50):
    return f'tl.to({json.dumps(sels)}, {{ opacity: 0, y: {y}, duration: 0.4, ease: "power2.in" }}, {at});\n'


def write(ep_dir, css, parts):
    """parts: list of (markup, js). Writes scenes/s01.html and parks a plain scenes/s01.json as s01.plain.json."""
    ep = Path(ep_dir)
    markup = "\n".join(p[0] for p in parts)
    js = PRELUDE + "\n".join(p[1] for p in parts)
    (ep / "scenes" / "s01.html").write_text(f"<style>{BASE_CSS}\n{css}</style>\n{markup}\n<script>\n{js}\n</script>\n")
    spec = ep / "scenes" / "s01.json"
    if spec.exists():
        spec.rename(ep / "scenes" / "s01.plain.json")
    print("wrote", ep / "scenes" / "s01.html")


def cue(s):
    return f"at({json.dumps(s)})"
