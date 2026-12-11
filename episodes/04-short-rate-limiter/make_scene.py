#!/usr/bin/env python3
"""Situations series: the hidden rate limiter. Writes scenes/s01.html; then run tools/build.py.

Clip: assets/media/v-ratelimit.mp4 (captures/v-ratelimit.tape). In the recording, Enter lands at ~3.7 s; the run's report puts the
] presses at 3.0 s and then every 2.5 s of run time (so 6.7 s + 2.5 s x k of recording), and tab 3 opens at ~31.7 s.
The clip speed is set so tab 3 opens on "Tab three counts them"; the label says the speed.
"""
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
sys.path.insert(0, str(EP.parent.parent / "tools"))
import comic as C  # noqa: E402
import situations as X  # noqa: E402

cue, J = C.Cue(EP), C.js
A, B, TAB3 = 2.5, 37.5, 31.7
t0 = cue("I start whambam") - 0.3
speed = round((TAB3 - A) / (cue("Tab three counts them") + 0.2 - t0), 2)
clip = C.clip("vr", EP, "assets/media/v-ratelimit.mp4", t0, 160, 330, 760, trim=(A, B), speed=speed)
scene = lambda r: t0 + (r - A) / speed  # noqa: E731
PRESS = [scene(6.7 + 2.5 * k) for k in range(8)]
RATES = [f"{1000 * 1.1 ** k:,.0f}" for k in range(9)]

css = X.CSS + """
.rl-spd{position:absolute;left:180px;top:1218px;font:600 24px/1 var(--mono);color:var(--muted);letter-spacing:.08em;opacity:0}
.rl-chip{position:absolute;padding:10px 22px;border:3px solid var(--ink);border-radius:10px;font:400 46px/1 var(--display);letter-spacing:.04em;color:var(--ink);opacity:0}
"""
spd = (f'<div class="rl-spd" id="spd">REAL RECORDING · {speed:g}× SPEED</div>',
       f'tl.fromTo("#spd", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, {t0 + 0.5:.2f});\n')
flat = ('<div class="rl-chip" id="flat" style="left:190px;top:1010px;background:var(--good)">p99 7.9 ms · FLAT</div>',
        f'tl.fromTo("#flat", {{ opacity: 0, scale: 0.4, rotation: -10 }}, {{ opacity: 1, scale: 1, rotation: -4, duration: 0.3, ease: "back.out(2.6)" }}, {J("Latency stays flat")});\n'
        f'tl.to("#flat", {{ opacity: 0, duration: 0.25 }}, {J("watch the failures")});\n')
end = J("Now you know the limit") + " - 0.3"
parts = [
    C.glow(),
    C.hook("REAL-WORLD SITUATION", "Is there a limit", "NOBODY TOLD YOU?", J("This server answers") + " - 0.35"),
    clip[:2],
    X.ticker("rate", "RATE", "REQ/S", RATES, PRESS, t0 + 0.3),
    X.keypress("key", "]", 820, 1040, PRESS, J("press the right bracket")),
    spd, flat,
    C.burst("b429", "429!", J("four twenty-nine"), 600, 700, size=330, tone="bad", shake="#vr"),
    C.hide(["#vr", "#rate", "#key", "#spd"], end),
    C.slam("lim", "Find the limit<br><em>before your users do.</em>", end + " + 0.3", 520, size=84),
    C.hide(["#lim"], J("Free and open") + " - 0.35"),
    C.cta(J("whambam dot dev"), top=1010, free_at=J("Free and open"), plat_at=J("for macOS")),
]
C.write(EP, css, parts)
print(f"clip speed {speed}x")
