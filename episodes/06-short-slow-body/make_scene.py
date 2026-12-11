#!/usr/bin/env python3
"""Situations series: slow body, fast headers. Writes scenes/s01.html; then run tools/build.py.

Clip: assets/media/v-slowbody.mp4 (captures/v-slowbody.tape): curl's line prints at ~6.5 s (first byte 0.004431 s, total 0.368795 s),
then whambam's dashboard (p50 363.3 ms). Both parts are cropped to their text so it reads at Short size. The timeline graphic is illustrative: 16 chunks, 20 ms apart, as demo-server --slowbody sends.
"""
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
sys.path.insert(0, str(EP.parent.parent / "tools"))
import comic as C  # noqa: E402
import situations as X  # noqa: E402

cue, J = C.Cue(EP), C.js
t0 = cue("Here, curl sees") - 0.4
t1 = cue("whambam times every") - 0.3
curl = C.clip("vs", EP, "assets/media/v-slowbody.mp4", t0, 70, 360, 940, trim=(5.8, 8.8), crop=(0, 0, 1080, 200), hold=t1 - t0)
dash = C.clip("vd", EP, "assets/media/v-slowbody.mp4", t1, 70, 360, 940, trim=(12.5, 25.8), crop=(0, 0, 1080, 430), hold=4)
spd = ('<div style="position:absolute;left:80px;top:300px;font:600 22px/1 var(--mono);color:var(--muted);letter-spacing:.08em;opacity:0" id="spd">'
       'REAL RECORDING</div>', f'tl.fromTo("#spd", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, {t0 + 0.4:.2f});\n')
end = J("That's what your users") + " - 0.3"
parts = [
    C.glow(),
    C.hook("REAL-WORLD SITUATION", "Is it 4 ms", "OR 369 MS?", J("Your users wait") + " - 0.35"),
    X.trickle("trk", 520, J("Many tools stop the clock"), every=0.14),
    C.hide(["#trk"], f"{t0 - 0.3:.2f}"),
    curl[:2], spd,
    X.duo("duo", ("4<small style='font-size:.45em'> ms</small>", "curl · first byte", "var(--good)", J("first byte after four")),
          ("369<small style='font-size:.45em'> ms</small>", "curl · total", "var(--bad)", J("three hundred and sixty-nine")), 700),
    C.burst("bslow", "SLOW!", J("The body trickles in"), 650, 880, size=300, tone="bad"),
    C.hide(["#duo", "#vs"], J("whambam times every") + " - 0.2"),
    dash[:2],
    C.counter("p50", 363, J("median is"), 820, color="var(--pop)", unit=" ms", label="whambam p50 · to the last byte", size=130),
    C.hide(["#vd", "#p50", "#spd"], end),
    C.slam("wait", "That's what your<br><em>users wait for.</em>", end + " + 0.3", 520, size=84),
    C.hide(["#wait"], J("Free and open") + " - 0.35"),
    C.cta(J("whambam dot dev"), top=1010, free_at=J("Free and open"), plat_at=J("for macOS")),
]
C.write(EP, X.CSS, parts)
