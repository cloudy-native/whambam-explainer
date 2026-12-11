#!/usr/bin/env python3
"""Comic-impact Short "Find the knee, live" (tools/comic.py). Writes scenes/s01.html; then run tools/build.py.

Clip: assets/media/v-steer.mp4 (captures/v-steer.tape: --qps 1000 -c 20, fourteen presses of ] about 2.2 s apart), shown at 1.6x
with a label saying so. Press times and rates come from the run's own "Load changes" report: the first change lands 4.6 s
after Enter (8.3 s into the recording), then every 2.2 s; rates 1,000 x 1.1^k up to 3,797.5 req/s.
"""
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
sys.path.insert(0, str(EP.parent.parent / "tools"))
import comic as C  # noqa: E402

cue = C.Cue(EP)
J = C.js
SPEED = 1.6
# Two real segments of one recording: A (start to the first bend), then B (the final climb to 3,797 req/s). The cut skips the
# server's slow-wave recovery in between, so the words "by nearly thirty-eight hundred" play over the matching part of the run.
SEG_A = (1.5, 25.0)
SEG_B = (34.0, 41.0)
t_a = cue("Start a load test")
t_b = cue("Then it bends") - 0.25
clip_a = C.clip("vk", EP, "assets/media/v-steer.mp4", t_a, 160, 330, 760, trim=SEG_A, speed=SPEED)
clip_b = C.clip("vk2", EP, "assets/media/v-steer.mp4", t_b, 160, 330, 760, trim=SEG_B, speed=SPEED)
t_clip = t_a


def on_screen(rec_t):
    """Recording time -> scene time, or None when that moment was cut."""
    for (a, b), t0 in ((SEG_A, t_a), (SEG_B, t_b)):
        if a <= rec_t <= b:
            return t0 + (rec_t - a) / SPEED
    return None


PRESS_ALL = [8.3 + 2.2 * k for k in range(14)]
RATES = [1000 * 1.1 ** k for k in range(15)]
PRESS = [(k, p) for k, p in enumerate(PRESS_ALL) if on_screen(p) is not None]
SKIPPED_TO = max(k for k, p in enumerate(PRESS_ALL) if p < SEG_B[0]) + 1   # rate already reached when part B starts

css = """
.kk-rate{position:absolute;left:70px;top:226px;width:940px;text-align:center;opacity:0;font:700 30px/1 var(--mono);color:var(--muted);letter-spacing:.08em}
.kk-rate b{font:800 64px/1 var(--mono);color:var(--info);letter-spacing:-.03em;margin:0 10px;font-variant-numeric:tabular-nums}
.kk-key{position:absolute;left:800px;top:1040px;width:120px;height:120px;border:4px solid var(--ink);border-radius:18px;background:var(--sun);
 box-shadow:0 10px 0 #b38f1c, 8px 18px 0 var(--pop);text-align:center;font:800 70px/112px var(--mono);color:var(--ink);opacity:0}
.kk-plus{position:absolute;left:785px;top:968px;width:150px;padding:6px 0;border-radius:10px;background:var(--ink);text-align:center;font:400 50px/1 var(--display);color:var(--good);opacity:0}
.kk-speed{position:absolute;left:180px;top:1218px;font:600 24px/1 var(--mono);color:var(--muted);letter-spacing:.08em;opacity:0}
.kk-chip{position:absolute;padding:10px 22px;border:3px solid var(--ink);border-radius:10px;font:400 50px/1 var(--display);letter-spacing:.04em;
 color:var(--ink);opacity:0}
"""
rate = ('<div class="kk-rate" id="rate">RATE<b id="raten">1,000</b>REQ/S</div>'
        '<div class="kk-key" id="key">]</div><div class="kk-plus" id="plus">+10%</div>'
        '<div class="kk-speed" id="spd">REAL RECORDING · 1.6× SPEED · TRIMMED</div>',
        f'tl.fromTo("#rate", {{ opacity: 0, y: -20 }}, {{ opacity: 1, y: 0, duration: 0.35 }}, {t_clip + 0.3:.2f});\n'
        f'tl.fromTo("#spd", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, {t_clip + 0.6:.2f});\n'
        + "".join(
            f'tl.fromTo("#key", {{ opacity: 1, y: 0, scale: 1 }}, {{ y: 10, scale: 0.94, duration: 0.08, ease: "power2.out", yoyo: true, repeat: 1, immediateRender: false }}, {on_screen(p):.2f});\n'
            f'tl.fromTo("#plus", {{ opacity: 1, y: 0 }}, {{ opacity: 0, y: -50, duration: 0.6, ease: "power2.out", immediateRender: false }}, {on_screen(p):.2f});\n'
            f'tl.set("#raten", {{ textContent: "{round(RATES[k + 1]):,}" }}, {on_screen(p):.2f});\n'
            f'tl.fromTo("#raten", {{ scale: 1.25 }}, {{ scale: 1, duration: 0.25, ease: "back.out(2)", immediateRender: false }}, {on_screen(p):.2f});\n'
            for k, p in PRESS)
        + f'tl.set("#raten", {{ textContent: "{round(RATES[SKIPPED_TO]):,}" }}, {t_b:.2f});\n'
        + f'tl.set("#raten", {{ textContent: "1,000" }}, 0);\n'
          f'tl.set("#key", {{ opacity: 0 }}, 0);\n'
          f'tl.fromTo("#key", {{ opacity: 0, scale: 0.3 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.6)" }}, {J("Now press")});\n')

flat = ('<div class="kk-chip" id="flat" style="left:190px;top:1000px;background:var(--good)">FLAT ✓</div>',
        f'tl.fromTo("#flat", {{ opacity: 0, scale: 0.4, rotation: -10 }}, {{ opacity: 1, scale: 1, rotation: -4, duration: 0.3, ease: "back.out(2.6)" }}, {J("latency stays flat")});\n'
        f'tl.to("#flat", {{ opacity: 0, duration: 0.25 }}, {J("Then it bends")});\n')

end = cue("That bend is the knee") - 0.2
parts = [
    C.glow(),
    C.hook("PERFORMANCE TESTING", "Where does your server", "FALL OVER?", J("Start a load test") + " - 0.35", top=470),
    (clip_a[0], clip_a[1]),
    (clip_b[0], clip_b[1]),
    C.hide(["#vk"], f"{t_b + 0.3:.2f}"),
    (rate[0], rate[1]),
    flat,
    C.burst("bk", "BAM!", J("Then it bends"), 620, 760, size=320, tone="bad", shake="#vk2"),
    C.hide(["#vk2", "#rate", "#key", "#plus", "#spd"], f"{end:.2f}"),
    C.slam("knee", "THE KNEE", J("That bend is the knee") + " + 0.1", 520, color="var(--sun)", display=True, size=190),
    C.slam("kneesub", "the most load before<br><em>users start waiting</em>", J("the most this server"), 760, size=70, mode="snap"),
    C.hide(["#knee", "#kneesub"], J("One run") + " - 0.35"),
    C.slam("one", "One run.<br>A few key presses.<br><em>No restarts.</em>", J("One run"), 470, size=88, mode="snap"),
    C.hide(["#one"], J("Free and open") + " - 0.35"),
    C.cta(J("whambam dot dev"), top=1010, free_at=J("Free and open"), plat_at=J("for macOS")),
]
C.write(EP, css, parts)
