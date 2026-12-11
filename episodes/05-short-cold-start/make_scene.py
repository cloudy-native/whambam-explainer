#!/usr/bin/env python3
"""Situations series: cold start. Writes scenes/s01.html; then run tools/build.py.

Clip: assets/media/v-coldstart.mp4 (captures/v-coldstart.tape): the server starts 0.3 s before whambam, charts tab from ~9 s.
Numbers (separate 5 s tests): research/situations/cold-first5s.json (p99 158.1 ms) and cold-warm5s.json (p99 9.3 ms).
"""
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
sys.path.insert(0, str(EP.parent.parent / "tools"))
import comic as C  # noqa: E402
import situations as X  # noqa: E402

cue, J = C.Cue(EP), C.js
t0 = cue("I started this test") - 0.3
end_t = cue("So run long enough") - 0.3
SPEED = round((30.0 - 2.5) / (end_t - t0), 2)   # the recording plays until the outro
clip = C.clip("vc", EP, "assets/media/v-coldstart.mp4", t0, 220, 330, 640, trim=(2.5, 30.0), speed=SPEED, hold=1.0)
spd = (f'<div style="position:absolute;left:230px;top:1080px;font:600 22px/1 var(--mono);color:var(--muted);letter-spacing:.08em;opacity:0" id="spd">'
       f'REAL RECORDING · {SPEED:g}× SPEED</div>', f'tl.fromTo("#spd", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, {t0 + 0.5:.2f});\n')
end = J("So run long enough") + " - 0.3"
parts = [
    C.glow(),
    C.hook("REAL-WORLD SITUATION", "Why did your first test", "LOOK SO BAD?", J("Many servers start cold") + " - 0.35"),
    C.slam("cold", "empty caches · filling pools<br><em>code not optimized yet</em>", J("Many servers start cold"), 620, size=58, mode="snap"),
    C.hide(["#cold"], f"{t0 - 0.3:.2f}"),
    clip[:2], spd,
    X.duo("duo", ("158<small style='font-size:.45em'> ms</small>", "p99 · first 5 s", "var(--bad)", J("a hundred and fifty-eight")),
          ("9<small style='font-size:.45em'> ms</small>", "p99 · warm 5 s", "var(--good)", J("nine milliseconds")), 1110),
    C.burst("b17", "17×", J("Seventeen times"), 650, 760, size=320, tone="pop"),
    C.hide(["#vc", "#duo", "#spd"], end),
    C.slam("warm", "Run long enough to<br><em>see the warm-up.</em>", end + " + 0.3", 520, size=84),
    C.hide(["#warm"], J("Free and open") + " - 0.35"),
    C.cta(J("whambam dot dev"), top=1010, free_at=J("Free and open"), plat_at=J("for macOS")),
]
C.write(EP, X.CSS, parts)
