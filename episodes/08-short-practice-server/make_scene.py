#!/usr/bin/env python3
"""Situations series: the demo server, and how to run it. Writes scenes/s01.html; then run tools/build.py.

The commands and modes are the real ones (demo-server --help), tested on a fresh clone. Clip: assets/media/v-demo.mp4 (captures/v-demo.tape):
whambam --qps 500 against demo-server --stall; the charts tab opens at ~20 s of the recording.
"""
import html
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
sys.path.insert(0, str(EP.parent.parent / "tools"))
import comic as C  # noqa: E402
import situations as X  # noqa: E402

cue, J = C.Cue(EP), C.js
CMDS = ["git clone https://github.com/cloudy-native/whambam.dev", "cd whambam.dev", "cargo run --release -p test-utils \\", "  --bin demo-server -- 8095 --stall"]
MODES = [("--stall", "freezes 1 s every 5 s", "Stall freezes"), ("--ratelimit", "429 above 1,500 req/s", "Rate limit refuses"),
         ("--coldstart", "starts slow, warms up", "Cold start begins"), ("--slowbody", "fast headers, slow body", "Slow body sends"),
         ("--steady", "the current code", "Steady and slower"), ("--slower", "the new code: +12 ms", "Steady and slower")]

css = X.CSS + """
.ds-card{position:absolute;left:70px;width:940px;padding:28px 30px;border:3px solid var(--outline);border-radius:14px;background:#0b0712;box-shadow:10px 10px 0 var(--violet);opacity:0}
.ds-card .ln{font:600 25px/1.8 var(--mono);color:var(--text);white-space:pre;opacity:0}
.ds-card .ln b{font-weight:600;color:var(--pop)}
.ds-modes{position:absolute;left:70px;top:330px;width:940px;padding:24px 28px;border:3px solid var(--outline);border-radius:14px;background:var(--panel);box-shadow:10px 10px 0 var(--pop);opacity:0}
.ds-modes .t{margin-bottom:14px;font:600 28px/1 var(--mono);color:var(--muted)}
.ds-modes .r{display:flex;align-items:center;height:128px;padding:0 18px;border-radius:10px;opacity:.28}
.ds-modes .f{width:330px;font:800 38px/1 var(--mono);color:var(--info)}
.ds-modes .d{font:600 31px/1.15 var(--sans);color:var(--text)}
.ds-run{position:absolute;left:70px;top:280px;width:940px;text-align:center;font:600 28px/1 var(--mono);color:var(--good);opacity:0}
.ds-spd{position:absolute;left:170px;top:1252px;font:600 24px/1 var(--mono);color:var(--muted);letter-spacing:.08em;opacity:0}
"""
lines = "".join(f'<div class="ln"><b>$ </b>{html.escape(t)}</div>' if not t.startswith(" ") else f'<div class="ln">{html.escape(t)}</div>' for t in CMDS)
card = (f'<div class="ds-card" id="cmds" style="top:560px">{lines}</div>',
        f'tl.fromTo("#cmds", {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "back.out(1.8)" }}, {J("Clone the repo")});\n'
        f'tl.fromTo("#cmds .ln", {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: 0.25, stagger: 0.9 }}, {J("Clone the repo")} + 0.2);\n')
rows = "".join(f'<div class="r" id="m{k}"><div class="f">{f}</div><div class="d">{html.escape(d)}</div></div>' for k, (f, d, _) in enumerate(MODES))
modes = (f'<div class="ds-modes" id="modes"><div class="t">demo-server --help</div>{rows}</div>',
         f'tl.fromTo("#modes", {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "back.out(1.8)" }}, {J("Then pick a problem")});\n'
         + "".join(f'tl.to("#m{k}", {{ opacity: 1, backgroundColor: "rgba(255,28,247,.16)", duration: 0.25 }}, {J(c)});\n' for k, (_, _, c) in enumerate(MODES)))

t0 = cue("Now point whambam") - 0.2
end = cue("Free and open") - 0.35
A, B = 25.0, 32.0
speed = max(1.0, round((B - A) / (end - t0), 2))
clip = C.clip("vd", EP, "assets/media/v-demo.mp4", t0, 160, 340, 760, trim=(A, B), speed=speed, hold=1.5)
run = ('<div class="ds-run" id="run">$ whambam http://localhost:8095 -z 14s --qps 500</div>'
       f'<div class="ds-spd" id="spd">REAL RECORDING · {speed:g}× SPEED</div>',
       f'tl.fromTo("#run, #spd", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {t0:.2f});\n')
parts = [
    C.glow(),
    C.hook("TRY IT YOURSELF", "Practise on a server", "BUILT TO BREAK", J("Clone the repo") + " - 0.4"),
    card,
    C.hide(["#cmds"], J("Then pick a problem") + " - 0.3"),
    modes,
    C.hide(["#modes"], f"{t0 - 0.3:.2f}"),
    clip[:2], run,
    C.burst("bs", "STALL!", J("every freeze shows"), 640, 720, size=320, tone="bad", shake="#vd"),
    C.hide(["#vd", "#run", "#spd"], f"{end:.2f}"),
    C.cta(J("whambam dot dev"), top=1010, free_at=J("Free and open"), plat_at=J("for macOS")),
]
C.write(EP, css, parts)
print(f"clip speed {speed}x")
