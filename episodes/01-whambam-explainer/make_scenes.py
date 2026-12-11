#!/usr/bin/env python3
"""Writes scenes/*.json (tools/dsl.py specs) for the explainer, plus scenes/s06.html (tools/comic.py lanes).
Run, then tools/build.py. Every "at" cue is a phrase from SCRIPT.md; the build stops if one is missing.
Numbers: research/README.md and the clips' own output. Landscape content area: x 160-1760, y 140-850.
"""
import json
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
sys.path.insert(0, str(EP.parent.parent / "tools"))
import comic as C  # noqa: E402

S = {}

S["s01"] = [
    {"type": "bgword", "text": "p99", "y": 230, "size": 420},
    {"type": "stat", "x": 460, "y": 170, "w": 1000, "value": 14, "suffix": " ms", "label": "p99, as reported", "tone": "mint", "size": 200,
     "at": "fourteen milliseconds", "out": "Measured properly"},
    {"type": "strip", "x": 310, "y": 560, "w": 230, "h": 70, "gap": 20, "tokens": ["FREEZE 1 s", "every 5 s", "FREEZE 1 s", "every 5 s"],
     "tones": ["coral", "muted", "coral", "muted"], "label": "THE SERVER", "at": "But this server freezes", "out": "Measured properly"},
    {"type": "burst", "x": 1360, "y": 380, "size": 330, "word": "STALL!", "tone": "bad", "at": "full second"},
    {"type": "text", "x": 160, "y": 700, "w": 1600, "align": "center", "size": 34, "color": "muted",
     "text": "the requests that would have hit the freeze were *never sent*", "at": "never sent", "out": "Measured properly"},
    {"type": "stat", "x": 460, "y": 230, "w": 1000, "value": 966, "suffix": " ms", "label": "p99, measured properly", "tone": "coral", "size": 220,
     "at": "nine hundred and sixty-six", "out": "This video is about"},
    {"type": "camera", "at": "nine hundred and sixty-six", "zoom": 0.12, "reset": "This video is about"},
    {"type": "statement", "y": 300, "size": 190, "text": "*whambam*", "at": "This video is about whambam"},
    {"type": "chip", "x": 410, "y": 560, "w": 500, "h": 74, "text": "numbers you can trust", "tone": "mint", "at": "get the second number"},
    {"type": "chip", "x": 1010, "y": 560, "w": 500, "h": 74, "text": "load you can steer", "tone": "gold", "at": "steer the load"},
]

S["s02"] = [
    {"type": "bgword", "text": "LATENCY", "y": 520, "size": 300},
    {"type": "cards", "y": 160, "h": 180, "cols": 2, "title_size": 36, "sub_size": 27, "items": [
        {"title": "load test", "sub": "lots of requests at once, to see how a service behaves under pressure", "tone": "gold", "at": "A load test sends"},
        {"title": "throughput", "sub": "requests handled per second", "tone": "sky", "at": "Throughput is how many"},
        {"title": "concurrency", "sub": "requests in flight at the same time; whambam calls each one a *worker*", "tone": "violet", "at": "Concurrency is how many"},
        {"title": "latency", "sub": "how long one request takes", "tone": "mint", "at": "And latency is how long"}],
     "out": "Latency is never one number"},
    {"type": "statement", "y": 170, "size": 64, "text": "Latency is never *one number*", "at": "Latency is never one number"},
    {"type": "box", "x": 160, "y": 350, "w": 760, "h": 230, "title": "p50 · the median", "sub": "half of the requests are faster than this", "tone": "mint",
     "at": "The p fifty"},
    {"type": "box", "x": 1000, "y": 350, "w": 760, "h": 230, "title": "p99", "sub": "99 in 100 are faster · *1 in 100 is slower*", "tone": "coral",
     "at": "The p ninety-nine is the time"},
    {"type": "statement", "y": 660, "size": 56, "text": "that slow 1% is what your *busiest users* feel", "at": "That slow one percent"},
]

S["s03"] = [
    {"type": "bgword", "text": "hey", "y": 300, "size": 420},
    {"type": "code", "x": 160, "y": 150, "w": 1100, "size": 26, "lang": "python", "source": "terminal", "code":
        "$ brew info hey\n==> hey: stable 0.1.4 (bottled)\nHTTP load generator, ApacheBench (ab) replacement\n"
        "Deprecated because it is not maintained upstream!", "at": "For years my go-to tool",
     "hl": [{"lines": [4, 4], "at": "no longer maintained", "tone": "coral"}], "out": "There are plenty"},
    {"type": "chip", "x": 1330, "y": 230, "w": 430, "h": 80, "text": "written in Go", "tone": "sky", "at": "written in Go", "out": "There are plenty"},
    {"type": "strip", "x": 300, "y": 300, "w": 150, "h": 84, "gap": 24, "size": 38, "tokens": ["-n", "-c", "-z", "-q", "-m", "-H", "-d"],
     "tone": "gold", "label": "SAME FLAGS AS HEY", "at": "and its flags", "out": "three things hey never had"},
    {"type": "list", "x": 160, "y": 470, "w": 1600, "size": 40, "gap": 84, "items": [
        {"text": "a live view of what's happening", "tone": "sky", "mark": "1", "at": "a live view"},
        {"text": "change the load *without starting over*", "tone": "gold", "mark": "2", "at": "a way to change"},
        {"text": "latency numbers I could *trust*", "tone": "mint", "mark": "3", "at": "latency numbers I could trust"}]},
]

DASH = "assets/media/c1-dashboard.mp4"
S["s04"] = [
    {"type": "media", "x": 160, "y": 140, "w": 1180, "h": 664, "src": DASH, "trim": [0, 12.0], "hold": 33, "at": "Here it is running"},
    {"type": "chip", "x": 1390, "y": 160, "w": 370, "h": 64, "text": "-z 30s · -c 50", "tone": "white", "at": "thirty seconds"},
    {"type": "chip", "x": 1390, "y": 250, "w": 370, "h": 64, "text": "10 frames / second", "tone": "muted", "at": "The dashboard updates"},
    {"type": "camera", "at": "On the left", "zoom": 0.15, "origin": "25% 35%", "reset": "Underneath"},
    {"type": "chip", "x": 1390, "y": 340, "w": 370, "h": 64, "text": "THROUGHPUT", "tone": "sky", "at": "On the left"},
    {"type": "chip", "x": 1390, "y": 430, "w": 370, "h": 64, "text": "LATENCY", "tone": "gold", "at": "In the middle"},
    {"type": "chip", "x": 1390, "y": 520, "w": 370, "h": 64, "text": "DATA · ERRORS", "tone": "violet", "at": "On the right"},
    {"type": "chip", "x": 1390, "y": 610, "w": 370, "h": 64, "text": "ONE TIMELINE", "tone": "mint", "at": "Underneath"},
    {"type": "media", "x": 160, "y": 140, "w": 1180, "h": 664, "src": DASH, "trim": [13.2, 15.6], "at": "Tab two"},
    {"type": "media", "x": 160, "y": 140, "w": 1180, "h": 664, "src": DASH, "trim": [20.4, 23.4], "at": "tab three"},
    {"type": "media", "x": 160, "y": 140, "w": 1180, "h": 664, "src": DASH, "trim": [27.2, 29.8], "hold": 8, "at": "Press q"},
    {"type": "chip", "x": 1390, "y": 700, "w": 370, "h": 64, "text": "hey-style report", "tone": "white", "at": "Press q"},
    {"type": "key", "x": 1180, "y": 620, "label": "2", "caption": "charts", "at": "Tab two", "presses": ["Tab two"], "out": "tab three"},
    {"type": "key", "x": 1180, "y": 620, "label": "3", "caption": "status", "at": "tab three", "presses": ["tab three"], "out": "Press q"},
    {"type": "key", "x": 1180, "y": 620, "label": "q", "caption": "quit", "at": "Press q", "presses": ["Press q"], "out": "same style as hey"},
]

# s05 shows the knee recording in two real parts: A from the start to the first bend, then B (the final climb to 3,797 req/s)
# from "by the last step", so the words match the run. Presses (2.2 s apart from 8.3 s) and rates come from the run's report.
SEG_A, SEG_B, A_AT = (0.0, 27.5), (34.0, 50.1), 0.4
B_AT = C.Cue(EP, "s05")("by the last step") - 0.3


def rec_to_scene(r):
    for (a, b), t0 in ((SEG_A, A_AT), (SEG_B, B_AT)):
        if a <= r <= b:
            return round(t0 + r - a, 2)
    return None


PRESS_REC = [8.3 + 2.2 * k for k in range(14)]
PRESS = [rec_to_scene(r) for r in PRESS_REC if rec_to_scene(r) is not None]
RATE_AT = [(f"{1000 * 1.1 ** (k + 1):,.0f}", rec_to_scene(r)) for k, r in enumerate(PRESS_REC) if rec_to_scene(r) is not None]
SKIP = max(k for k, r in enumerate(PRESS_REC) if r < SEG_B[0]) + 1
RATE_AT.append((f"{1000 * 1.1 ** SKIP:,.0f}", round(B_AT, 2)))
RATE_AT.sort(key=lambda x: x[1])
RATES = ["1,000"] + [v for v, _ in RATE_AT]
RATE_T = [t for _, t in RATE_AT]
S["s05"] = [
    {"type": "media", "x": 160, "y": 140, "w": 1180, "h": 664, "src": "assets/media/c2-steer.mp4", "trim": list(SEG_A), "hold": 2, "at": A_AT},
    {"type": "media", "x": 160, "y": 140, "w": 1180, "h": 664, "src": "assets/media/c2-steer.mp4", "trim": list(SEG_B), "at": round(B_AT, 2)},
    {"type": "text", "x": 160, "y": 820, "w": 1180, "font": "mono", "size": 20, "color": "muted", "text": "REAL RECORDING · TRIMMED", "at": 0.6},
    {"type": "chip", "x": 1390, "y": 160, "w": 370, "h": 64, "text": "--qps 1000 · -c 20", "tone": "white", "at": "This test starts"},
    {"type": "text", "x": 1390, "y": 250, "w": 370, "font": "mono", "size": 24, "color": "muted", "text": "RATE", "at": "I press the right bracket"},
    {"type": "key", "x": 1430, "y": 290, "label": "[", "caption": "−10%", "at": "the left bracket", "presses": ["the left bracket"]},
    {"type": "key", "x": 1600, "y": 290, "label": "]", "caption": "+10%", "plus": "+10%", "at": "I press the right bracket", "presses": PRESS},
    {"type": "text", "x": 1390, "y": 460, "w": 370, "font": "mono", "size": 24, "color": "muted", "text": "WORKERS", "at": "The plus and minus"},
    {"type": "key", "x": 1430, "y": 500, "label": "−", "caption": "−10%", "at": "The plus and minus", "presses": ["the same for the number"]},
    {"type": "key", "x": 1600, "y": 500, "label": "+", "caption": "+10%", "at": "The plus and minus", "presses": ["the number of workers"]},
    {"type": "ticker", "x": 1390, "y": 690, "w": 370, "h": 70, "label": "RATE", "unit": "/s", "values": RATES, "times": RATE_T, "at": "Every change is marked"},
    {"type": "chip", "x": 1390, "y": 780, "w": 370, "h": 64, "text": "FLAT to ~2,000/s", "tone": "mint", "at": "Up to about two thousand",
     "out": "Past that it bends"},
    {"type": "burst", "x": 900, "y": 470, "size": 300, "word": "BAM!", "tone": "bad", "at": "Past that it bends"},
    {"type": "camera", "at": "That bend is called", "zoom": 0.12, "origin": "40% 60%", "reset": "Finding it used"},
    {"type": "chip", "x": 1390, "y": 780, "w": 370, "h": 64, "size": 34, "text": "THE KNEE", "tone": "sun", "at": "That bend is called"},
]

S["s07"] = [
    {"type": "code", "x": 160, "y": 140, "w": 1180, "size": 24, "source": "src/engine/schedule.rs", "code":
        "/// Claim the next request slot, or None when the budget is spent.\n"
        "pub fn claim(&self) -> Option<usize> {\n"
        "    let k = self.next.fetch_add(1, Ordering::Relaxed);\n"
        "    // ...budget check\n"
        "}\n"
        "/// Slot k is due at base_t + (k - base_k) / qps\n"
        "fn due(&self, k: usize) -> Instant { ... }\n"
        "/// Change the rate from now: re-time every slot not yet due.\n"
        "pub fn set_global_rate(&self, qps: f64, now: Instant) {\n"
        "    // new segment from the first slot not yet due, at `now`\n"
        "    *guard = Some(Segment { base_k, base_t: now, qps });\n"
        "    self.retimed.send_replace(()); // wake sleeping workers\n"
        "}",
     "at": "Here's how that works", "hl": [
        {"lines": [2, 3], "at": "each one claims the next", "out": "With a target rate"},
        {"lines": [6, 7], "at": "With a target rate", "out": "The live controls"},
        {"lines": [9, 11], "at": "So the schedule starts", "out": "and wakes every"},
        {"lines": [12, 12], "at": "and wakes every", "tone": "mint"}]},
    {"type": "chip", "x": 1390, "y": 180, "w": 370, "h": 80, "size": 30, "text": "one atomic add", "tone": "gold", "at": "a single atomic add"},
    {"type": "chip", "x": 1390, "y": 300, "w": 370, "h": 80, "size": 30, "text": "due = k / rate", "tone": "sky", "at": "slot k is due"},
    {"type": "chip", "x": 1390, "y": 420, "w": 370, "h": 100, "size": 28, "text": "late? the wait\ncounts as latency", "tone": "coral", "at": "goes out late"},
    {"type": "chip", "x": 1390, "y": 560, "w": 370, "h": 80, "size": 30, "text": "new segment", "tone": "violet", "at": "starts a new segment"},
    {"type": "chip", "x": 1390, "y": 680, "w": 370, "h": 80, "size": 30, "text": "tested ✓", "tone": "mint", "at": "a test that proves it"},
]

S["s08"] = [
    {"type": "bgword", "text": "HONEST", "y": 560, "size": 300},
    {"type": "flow", "y": 160, "h": 150, "gap": 60, "title_size": 30, "sub_size": 24, "items": [
        {"title": "send", "sub": "request out", "tone": "white", "at": "Latency runs from sending"},
        {"title": "headers", "sub": "not the end", "tone": "muted", "at": "not just the headers"},
        {"title": "body", "sub": "counted as it streams", "tone": "sky", "at": "The body is counted"},
        {"title": "last byte", "sub": "latency stops here", "tone": "gold", "at": "reading the last byte"}], "out": "Failures are sorted"},
    {"type": "strip", "x": 160, "y": 390, "w": 300, "h": 60, "gap": 25, "size": 24,
     "tokens": ["timeout", "dns", "connection_refused", "connection_closed", "tls"], "tone": "coral", "label": "10 ERROR KINDS",
     "at": "Failures are sorted", "out": "Every latency goes"},
    {"type": "strip", "x": 160, "y": 470, "w": 300, "h": 60, "gap": 25, "size": 24,
     "tokens": ["connect", "redirect", "body", "request", "other"], "tone": "coral", "at": "like timeout", "out": "Every latency goes"},
    {"type": "box", "x": 160, "y": 380, "w": 760, "h": 200, "title": "HDR histogram", "sub": "1 µs to 1 hour · 3 significant digits · *every* request, not a sample",
     "tone": "mint", "at": "Every latency goes"},
    {"type": "box", "x": 1000, "y": 380, "w": 760, "h": 200, "title": "batches of ≤ 512", "sub": "workers send results down a channel; one collector records them",
     "tone": "violet", "at": "workers never touch"},
]

S["s09"] = [
    {"type": "chip", "x": 1390, "y": 160, "w": 370, "h": 64, "text": "baseline.json", "tone": "sky", "at": "it becomes a baseline"},
    {"type": "chip", "x": 1390, "y": 250, "w": 370, "h": 64, "text": "--baseline", "tone": "violet", "at": "The next run can show"},
    {"type": "chip", "x": 1390, "y": 340, "w": 370, "h": 64, "text": "p99<+10%", "tone": "gold", "at": "Add an assert"},
    {"type": "chip", "x": 1390, "y": 430, "w": 370, "h": 64, "text": "errors<1%", "tone": "gold", "at": "errors must stay"},
    {"type": "chip", "x": 1390, "y": 520, "w": 370, "h": 64, "text": "fail → exit 1", "tone": "coral", "at": "If a check fails"},
    {"type": "media", "x": 160, "y": 140, "w": 1180, "h": 664, "src": "assets/media/c4-ci.mp4", "trim": [2.0, 35.6], "hold": 4, "at": 0.5,
     "out": "For GitHub"},
    {"type": "chip", "x": 1390, "y": 610, "w": 370, "h": 64, "text": "p99 9 ms → 944 ms", "tone": "coral", "at": "The comparison shows"},
    {"type": "burst", "x": 1000, "y": 520, "size": 280, "word": "FAIL!", "tone": "bad", "at": "the check fails"},
    {"type": "clear", "at": "For GitHub"},
    {"type": "code", "x": 360, "y": 170, "w": 1200, "size": 30, "lang": "python", "source": ".github/workflows/load.yml", "code":
        "- uses: cloudy-native/whambam.dev@v1\n  with:\n    url: https://staging.example.com/health\n    args: -z 30s -c 20 --qps 200\n"
        "    assert: p99<250ms,errors<1%\n    baseline: baseline.json   # optional", "at": "For GitHub",
     "hl": [{"lines": [5, 5], "at": "and the checks", "tone": "gold"}]},
]

S["s10"] = [
    {"type": "text", "x": 160, "y": 150, "w": 1600, "font": "mono", "size": 24, "color": "muted",
     "text": "ONE LAPTOP · APPLE M3 · SERVER AND TOOL ON THE SAME MACHINE · 50 CONNECTIONS", "at": "all on one laptop"},
    {"type": "text", "x": 160, "y": 220, "w": 1600, "size": 40, "weight": 700, "text": "Realistic server: requests per second",
     "at": "Against a server with realistic", "out": "Against a server that answers"},
    {"type": "bars", "x": 160, "y": 300, "w": 1600, "max": 7000, "label_w": 380, "at": "all three agree", "out": "Against a server that answers", "rows": [
        {"label": "hey", "value": 6180, "text": "6,180 · 6,042", "tone": "muted"},
        {"label": "bombardier", "value": 6279, "text": "6,279 · 6,185", "tone": "sky"},
        {"label": "whambam", "value": 6111, "text": "6,061 · 6,111", "tone": "gold"}]},
    {"type": "chip", "x": 560, "y": 610, "w": 800, "h": 70, "text": "p50 and p90 within 0.3 ms", "tone": "mint", "at": "within a third",
     "out": "Against a server that answers"},
    {"type": "text", "x": 160, "y": 220, "w": 1600, "size": 40, "weight": 700, "text": "Instant server: requests per second (the tool is the limit)",
     "at": "Against a server that answers"},
    {"type": "bars", "x": 160, "y": 300, "w": 1600, "max": 240000, "label_w": 380, "at": "the tool becomes the limit", "rows": [
        {"label": "bombardier", "value": 220794, "text": "220,794 · 217,595", "tone": "sky", "at": "Bombardier is the fastest"},
        {"label": "whambam", "value": 151706, "text": "151,362 · 151,706", "tone": "gold", "at": "whambam does about"},
        {"label": "hey", "value": 173054, "text": "139,992 · 173,054", "tone": "muted", "at": "in the same range as hey"}]},
    {"type": "chip", "x": 160, "y": 620, "w": 760, "h": 70, "text": "hey run 1: 1,495 port errors", "tone": "coral", "at": "ran out of network ports"},
    {"type": "chip", "x": 1000, "y": 620, "w": 760, "h": 70, "text": "150k/s: rarely the bottleneck", "tone": "mint", "at": "rarely the bottleneck"},
]

S["s11"] = [
    {"type": "bgword", "text": "WHAM!", "y": 300, "size": 420},
    {"type": "chip", "x": 470, "y": 190, "w": 420, "h": 120, "size": 64, "text": "FREE", "tone": "mint", "at": "free"},
    {"type": "chip", "x": 950, "y": 190, "w": 500, "h": 120, "size": 56, "text": "OPEN SOURCE", "tone": "sun", "at": "open source"},
    {"type": "strip", "x": 470, "y": 380, "w": 310, "h": 84, "gap": 20, "size": 36, "tokens": ["macOS", "Linux", "Windows"], "tone": "sky",
     "at": "macOS, Linux and Windows"},
    {"type": "chip", "x": 1460, "y": 390, "w": 300, "h": 64, "size": 24, "text": "x86_64 · ARM64", "tone": "muted", "at": "macOS, Linux and Windows", "delay": 0.8},
    {"type": "chip", "x": 470, "y": 520, "w": 980, "h": 70, "size": 30, "text": "brew install cloudy-native/whambam/whambam", "tone": "white",
     "at": "installs with one command"},
    {"type": "text", "x": 160, "y": 620, "w": 1600, "align": "center", "size": 30, "color": "muted",
     "text": "point it at *your own* test server", "at": "Point it at a test server"},
    {"type": "clear", "at": "Everything you need"},
    {"type": "statement", "y": 330, "size": 170, "text": "*whambam.dev*", "at": "whambam dot dev"},
]

for sid, els in S.items():
    (EP / "scenes" / f"{sid}.json").write_text(json.dumps({"els": els}, indent=1) + "\n")
    print("wrote", sid)


# ---- s06: coordinated omission, hand-built from tools/comic.py lanes (illustrative) and the measured table (research/co-*)
J = C.js
lanes = [
    C.lane("l1", "Most load testers: send · wait · send", "var(--muted)", 160, 0.3, (400, 640), J("Most load testers work"),
           sends=[60, 135, 210, 285, 360, 690, 765, 840, 915], stuck=[(400, 640)], ghosts=[460, 530, 600], ghost_at=J("never sent"),
           caption="only the one request that hit the freeze is recorded as slow", left=160),
    C.lane("l2", "Real users: they keep arriving", "var(--pop)", 470, 0.12, (400, 640), J("Real users don't wait"),
           sends=[60, 135, 210, 285, 360, 690, 765, 840, 915], stuck=[(430, 640), (490, 640), (550, 640), (610, 640)],
           caption="everyone who arrives during the freeze waits for it", left=160),
    C.slam("co6", "COORDINATED<br>OMISSION", J("coordinated omission"), 330, color="var(--sun)", display=True, size=110),
    C.hide(["#l1", "#l2", "#co6"], J("I ran it for real") + " - 0.3"),
]
ROWS = [("hey -q 50 -c 10", "~8,030", "4.7 ms", "14 ms", "var(--muted)", "hey, and whambam"),
        ("whambam -q 50 -c 10", "8,050", "4.7 ms", "12.5 ms", "var(--muted)", "in hey's mode"),
        ("whambam --qps 500 -c 10", "10,000", "605 ms", "966 ms", "var(--bad)", "whambam's qps mode")]
css6 = """
#s06-grid .lbl{position:static}
.co-row{position:absolute;left:160px;width:1600px;height:86px;display:grid;grid-template-columns:640px 300px 300px 300px;align-items:center;
 padding:0 30px;border:3px solid var(--outline);border-radius:12px;background:var(--panel);box-shadow:7px 7px 0 var(--violet);
 font:600 34px/1 var(--mono);color:var(--text);opacity:0}
.co-row.h{background:transparent;border-color:transparent;box-shadow:none;font:600 26px/1 var(--mono);color:var(--muted);letter-spacing:.1em}
.co-row b{font-weight:800}
#co6{left:1150px;width:620px}
#miss{left:160px;width:1600px;text-align:left}
"""
rows_m = ['<div class="co-row h" id="coh" style="top:200px"><span>SAME SERVER · 20 s · ~500/s</span><span>REQUESTS</span><span>p90</span><span>p99</span></div>']
rows_j = [f'tl.fromTo("#coh", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, {J("I ran it for real")});']
for k, (name, n, p90, p99, col, cue) in enumerate(ROWS):
    rows_m.append(f'<div class="co-row" id="co{k}" style="top:{300 + k * 120}px"><span>{name}</span><span>{n}</span><span>{p90}</span>'
                  f'<span><b style="color:{col}">{p99}</b></span></div>')
    rows_j.append(f'tl.fromTo("#co{k}", {{ opacity: 0, x: -80 }}, {{ opacity: 1, x: 0, duration: 0.45, ease: "power3.out" }}, {J(cue)});')
rows_j.append(f'tl.to("#co2", {{ borderColor: "#ff5a36", boxShadow: "9px 9px 0 #ff1cf7", scale: 1.03, duration: 0.35 }}, {J("nine hundred and sixty-six")});')
missing = C.slam("miss", "2,000 requests <em>never sent</em>", J("two thousand missing"), 680, color="var(--text)", size=54, mode="snap")
parts = [C.glow(), *lanes, ("\n".join(rows_m), "\n".join(rows_j) + "\n"), missing,
         C.burst("b6", "WHAM!", J("nine hundred and sixty-six"), 1450, 520, size=300, tone="bad")]
C.write(EP, css6, parts, sid="s06")
