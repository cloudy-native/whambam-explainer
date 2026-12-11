"""Extra comic pieces for the "situations" Shorts (parts 3-6). Same contract as tools/comic.py: each returns (markup, js).

keypress()  a 3D key (brand .keycap) that dips at given scene times, with "+10%" floating up
ticker()    a readout stepping through values at given times
duo()       two stats side by side (before / after), each landing on its own cue
pipeline()  a CI pipeline strip whose stages light up one by one; the failing stage turns hot orange
trickle()   one request on a timeline: headers arrive, then the body trickles in chunk by chunk to the last byte
"""
import json

CSS = """
.sx-key{position:absolute;opacity:0}
.sx-tick{position:absolute;left:70px;width:940px;text-align:center;opacity:0;font:700 30px/1 var(--mono);color:var(--muted);letter-spacing:.08em}
.sx-tick b{font:800 64px/1 var(--mono);color:var(--info);letter-spacing:-.03em;margin:0 10px;font-variant-numeric:tabular-nums}
.sx-duo{position:absolute;left:70px;width:940px;display:flex;justify-content:center;gap:40px}
.sx-duo .d{width:440px;padding:18px 0 22px;text-align:center;border:3px solid var(--outline);border-radius:14px;background:var(--panel);opacity:0}
.sx-duo .v{font:800 92px/1 var(--mono);letter-spacing:-.05em}
.sx-duo .l{margin-top:10px;font:600 26px/1.2 var(--mono);color:var(--muted);letter-spacing:.06em;text-transform:uppercase}
.sx-pipe{position:absolute;left:70px;width:940px;display:flex;flex-wrap:wrap;justify-content:center;gap:16px}
.sx-pipe i{font-style:normal;padding:14px 22px;border:3px solid var(--outline);border-radius:10px;background:var(--panel);
 font:700 34px/1 var(--mono);color:var(--muted);opacity:0}
.sx-pipe i.ok{color:var(--good);box-shadow:5px 5px 0 var(--violet)} .sx-pipe i.bad{color:var(--bad);border-color:var(--bad);box-shadow:5px 5px 0 var(--pop)}
.sx-pipe i.stop{color:var(--muted);border-style:dashed}
.sx-trk{position:absolute;left:70px;width:940px;height:300px;opacity:0}
.sx-trk .bar{position:absolute;left:0;top:90px;width:940px;height:90px;border:3px solid var(--outline);border-radius:12px;background:var(--panel);
 box-shadow:7px 7px 0 var(--violet)}
.sx-trk .hd{position:absolute;top:84px;width:10px;height:102px;border-radius:5px;background:var(--good);opacity:0}
.sx-trk .ch{position:absolute;top:110px;height:50px;border-radius:6px;background:var(--info);opacity:0}
.sx-trk .lb{position:absolute;font:700 30px/1.1 var(--mono);white-space:nowrap;opacity:0}
"""


def _t(x):
    """A time: seconds (number) or a JS expression (string, e.g. at("...") + 0.2)."""
    return f"{x:.2f}" if isinstance(x, (int, float)) else x


def keypress(kid, label, x, y, presses, appear, size=120, plus="+10%"):
    m = (f'<div class="sx-key keywrap" id="{kid}" style="left:{x}px;top:{y}px;width:{size}px;height:{size}px">'
         f'<div class="keycap" style="width:{size}px;height:{size}px;font-size:{round(size * 0.55)}px;line-height:{size - 8}px">{label}</div>'
         f'<div class="keyplus" id="{kid}p" style="left:-30px;width:{size + 60}px;top:{-round(size * 0.62)}px">{plus}</div></div>')
    j = [f'tl.fromTo("#{kid}", {{ opacity: 0, scale: 0.3 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.6)" }}, {_t(appear)});']
    for p in presses:
        j.append(f'tl.fromTo("#{kid} .keycap", {{ y: 0, boxShadow: "0 12px 0 #b38f1c, 10px 22px 0 #ff1cf7" }}, {{ y: 10, boxShadow: "0 2px 0 #b38f1c, 10px 12px 0 #ff1cf7", '
                 f'duration: 0.07, ease: "power2.out", yoyo: true, repeat: 1, immediateRender: false }}, {_t(p)});')
        if plus:
            j.append(f'tl.fromTo("#{kid}p", {{ opacity: 1, y: 0 }}, {{ opacity: 0, y: -46, duration: 0.6, ease: "power2.out", immediateRender: false }}, {_t(p)});')
    return m, "\n".join(j) + "\n"


def ticker(tid, label, unit, values, times, appear, top=226):
    m = f'<div class="sx-tick" id="{tid}" style="top:{top}px">{label}<b id="{tid}n">{values[0]}</b>{unit}</div>'
    j = [f'tl.fromTo("#{tid}", {{ opacity: 0, y: -20 }}, {{ opacity: 1, y: 0, duration: 0.35 }}, {_t(appear)});',
         f'tl.set("#{tid}n", {{ textContent: {json.dumps(values[0])} }}, 0);']
    for v, t in zip(values[1:], times):
        j.append(f'tl.set("#{tid}n", {{ textContent: {json.dumps(v)} }}, {_t(t)});')
        j.append(f'tl.fromTo("#{tid}n", {{ scale: 1.3 }}, {{ scale: 1, duration: 0.25, ease: "back.out(2)", immediateRender: false }}, {_t(t)});')
    return m, "\n".join(j) + "\n"


def duo(did, left, right, top):
    """left/right = (value_html, label, colour, at)."""
    cells = "".join(f'<div class="d" id="{did}{k}"><div class="v" style="color:{c}">{v}</div><div class="l">{lab}</div></div>'
                    for k, (v, lab, c, _) in enumerate((left, right)))
    m = f'<div class="sx-duo" id="{did}" style="top:{top}px">{cells}</div>'
    j = "".join(f'tl.fromTo("#{did}{k}", {{ opacity: 0, y: 50, scale: 0.8 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(2)" }}, {_t(at)});\n'
                for k, (_, _, _, at) in enumerate((left, right)))
    return m, j


def pipeline(pid, stages, top, at, step=0.35):
    """stages = [(label, "ok" | "bad" | "stop")]; they light up left to right from `at`."""
    m = f'<div class="sx-pipe" id="{pid}" style="top:{top}px">' + "".join(f'<i class="{c}">{lab}</i>' for lab, c in stages) + "</div>"
    j = f'tl.fromTo("#{pid} i", {{ opacity: 0, x: -40 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "power3.out", stagger: {step} }}, {_t(at)});\n'
    return m, j


def trickle(tid, top, at, chunks=16, every=0.12, head_label="first byte · 4 ms", end_label="last byte · 369 ms"):
    """Headers land at once (lime), then the body arrives chunk by chunk (cyan) to the last byte."""
    w = 900 / chunks
    parts = [f'<div class="sx-trk" id="{tid}" style="top:{top}px"><div class="bar"></div><i class="hd" style="left:16px"></i>',
             f'<div class="lb" id="{tid}h" style="left:0;top:20px;color:var(--good)">▼ {head_label}</div>',
             f'<div class="lb" id="{tid}e" style="right:0;top:210px;color:var(--info)">{end_label} ▲</div>']
    parts += [f'<i class="ch" style="left:{30 + k * w:.0f}px;width:{w - 8:.0f}px"></i>' for k in range(chunks)]
    m = "".join(parts) + "</div>"
    j = (f'tl.fromTo("#{tid}", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "back.out(1.8)" }}, {_t(at)});\n'
         f'tl.fromTo("#{tid} .hd", {{ opacity: 0, scaleY: 0 }}, {{ opacity: 1, scaleY: 1, duration: 0.2, ease: "back.out(3)" }}, ({_t(at)}) + 0.4);\n'
         f'tl.fromTo("#{tid}h", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, ({_t(at)}) + 0.5);\n'
         f'tl.fromTo("#{tid} .ch", {{ opacity: 0, scaleX: 0 }}, {{ opacity: 1, scaleX: 1, duration: 0.1, stagger: {every} }}, ({_t(at)}) + 0.9);\n'
         f'tl.fromTo("#{tid}e", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, ({_t(at)}) + 0.9 + {every * chunks:.2f});\n')
    return m, j
