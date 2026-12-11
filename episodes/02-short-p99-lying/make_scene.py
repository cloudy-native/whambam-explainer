#!/usr/bin/env python3
"""Comic-impact Short "Your p99 is lying" (tools/comic.py). Writes scenes/s01.html; then run tools/build.py.

Numbers: research/co-hey.txt (hey -q 50 -c 10: p99 14 ms, ~402 req/s × 20 s) and research/co-wb-qps.json
(--qps 500 -c 10: 10,000 requests, p99 966.1 ms). Clip: assets/media/v-stall.mp4 (captures/v-stall.tape).
The lanes are illustrative (labelled as such by their captions); the clip is the real run.
"""
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
sys.path.insert(0, str(EP.parent.parent / "tools"))
import comic as C  # noqa: E402

cue = C.Cue(EP)
J = C.js

# The server: 20 s of time, frozen for 1 s every 5 s (demo-server --stall).
FRZ = [(i * 235, i * 235 + 47) for i in range(4)]
server = (
    '<div class="cx-lane" id="srv" style="top:820px"><div class="t" style="color:var(--info)">THE SERVER · 20 SECONDS</div>'
    '<div class="trk" style="height:110px">'
    '<div style="position:absolute;left:0;top:44px;width:940px;height:22px;border-radius:11px;background:var(--good);opacity:.85"></div>'
    + "".join(f'<div class="frz srv-f" style="left:{a}px;width:{b - a}px"></div>' for a, b in FRZ)
    + '</div><div class="cap" style="top:190px">answers in ~2 ms · frozen 1 s every 5 s</div></div>',
    f'tl.fromTo("#srv", {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "back.out(1.8)" }}, {J("But this server")});\n'
    f'tl.fromTo(".srv-f", {{ opacity: 0, scaleY: 0 }}, {{ opacity: 1, scaleY: 1, duration: 0.3, ease: "back.out(2.5)", stagger: 0.18 }}, {J("full second")} - 0.2);\n',
)

closed = C.lane("l1", "Most load testers: send · wait · send", "var(--muted)", 480, 0.32, (400, 640), J("Most load testers"),
                sends=[60, 135, 210, 285, 360, 690, 765, 840, 915], stuck=[(400, 640)], ghosts=[460, 530, 600],
                ghost_at=J("never sent"), caption="one slow request recorded · the rest never sent")
timetable = C.lane("l2", "whambam --qps: a timetable", "var(--pop)", 560, 0.12, (400, 640), J("keeps a timetable"),
                   sends=[60, 135, 210, 285, 360, 690, 765, 840, 915], stuck=[(430, 640), (490, 640), (550, 640), (610, 640)],
                   caption="every request timed from when it was due")

t_clip = cue("Same server") - 0.1
clip_m, clip_j, clip_h, _ = C.clip("vs", EP, "assets/media/v-stall.mp4", t_clip, 190, 250, 700, trim=(16, 24.4))

parts = [
    C.glow(),
    C.hook("PSST, LOAD TESTERS", "Your p99", "IS LYING", J("fourteen milliseconds") + " - 0.5"),
    C.counter("n14", 14, J("fourteen milliseconds"), 470, color="var(--good)", unit=" ms", label="the reported p99"),
    server,
    C.burst("b1", "STALL!", J("full second"), 600, 660, size=340, tone="bad", shake="#srv"),
    C.hide(["#n14", "#srv"], J("How")),
    closed,
    C.counter("n2k", 2000, J("two thousand"), 880, color="var(--bad)", label="requests never sent", sep=True, size=170),
    C.hide(["#n2k"], J("called coordinated") + " - 0.3"),
    C.slam("co", "COORDINATED<br>OMISSION", J("called coordinated"), 880, color="var(--sun)", display=True),
    C.hide(["#l1", "#co"], J("keeps a timetable") + " - 0.35"),
    timetable,
    C.hide(["#l2"], f"{t_clip - 0.3:.2f}"),
    (clip_m, clip_j),
    C.counter("n966", 966, J("nine hundred"), 1060, color="var(--bad)", unit=" ms", label="", size=170),
    C.burst("b2", "WHAM!", J("nine hundred") + " + 0.9", 700, 200, size=300, shake="#n966"),
    C.hide(["#vs", "#n966"], J("users feel") + " - 0.5"),
    C.slam("feel", "That's what your<br><em>users feel.</em>", J("users feel") + " - 0.3", 330),
    C.cta(J("whambam dot dev"), top=1010, free_at=J("Free and open"), plat_at=J("for macOS")),
]
C.write(EP, "", parts)
