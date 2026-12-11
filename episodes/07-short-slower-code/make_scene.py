#!/usr/bin/env python3
"""Situations series: whambam is also a GitHub Action. Writes scenes/s01.html; then run tools/build.py.

Every GitHub image is a real capture of github.com/cloudy-native/whambam-action-demo (assets/media/gh/): the pull request list, the job summary
of run 44224919769 on PR #2, and the signed-in merge box. The workflow lines are copied from .github/workflows/load-test.yml in that repo.
"""
import html
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
sys.path.insert(0, str(EP.parent.parent / "tools"))
import comic as C  # noqa: E402
import situations as X  # noqa: E402

J = C.js
GH = "assets/media/gh"
YAML = ["- uses: cloudy-native/whambam.dev@v1", "  with:", "    url: http://127.0.0.1:8002/", "    args: -z 20s -c 10 --qps 200",
        "    baseline: baseline.json", "    assert: p99<+25%,errors<1%"]

css = X.CSS + """
.gh-shot{position:absolute;left:70px;width:940px;overflow:hidden;border:3px solid var(--outline);border-radius:14px;background:#0d1117;
 box-shadow:10px 10px 0 var(--pop);opacity:0}
.gh-shot img{display:block;width:100%;height:auto}
.gh-hl{position:absolute;left:18px;top:463px;width:826px;height:70px;border:5px solid var(--bad);border-radius:10px;box-shadow:0 0 26px rgba(255,90,54,.7);opacity:0}
.gh-cap{position:absolute;left:74px;font:600 26px/1 var(--mono);color:var(--muted);letter-spacing:.08em;text-transform:uppercase;opacity:0}
.gh-yaml{position:absolute;left:70px;top:430px;width:940px;padding:30px 34px;border:3px solid var(--outline);border-radius:14px;background:#0d1117;
 box-shadow:10px 10px 0 var(--violet);opacity:0}
.gh-yaml .fn{margin-bottom:22px;font:600 26px/1 var(--mono);color:var(--muted)}
.gh-yaml .ln{font:600 35px/1.62 var(--mono);color:var(--text);white-space:pre;opacity:0}
.gh-yaml .ln.hl{margin:0 -14px;padding:0 14px;border-radius:8px;background:rgba(255,28,247,.2);color:var(--sun)}
"""


def shot(sid, src, top, at, caption):
    """A real GitHub capture in a comic frame, with a small caption above it."""
    m = (f'<div class="gh-cap" id="{sid}c" style="top:{top - 42}px">{html.escape(caption)}</div>'
         f'<div class="gh-shot" id="{sid}" style="top:{top}px"><img src="{GH}/{src}" alt=""></div>')
    j = (f'tl.fromTo("#{sid}", {{ opacity: 0, y: 70, rotation: -2, scale: 0.92 }}, {{ opacity: 1, y: 0, rotation: 0, scale: 1, duration: 0.45, ease: "back.out(1.8)" }}, {at});\n'
         f'tl.fromTo("#{sid}c", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, ({at}) + 0.2);\n')
    return m, j


lines = "".join(f'<div class="ln{" hl" if k == 0 else ""}">{html.escape(t)}</div>' for k, t in enumerate(YAML))
yaml = (f'<div class="gh-yaml" id="yaml"><div class="fn">.github/workflows/load-test.yml</div>{lines}</div>',
        f'tl.fromTo("#yaml", {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "back.out(1.8)" }}, {J("Add one step")});\n'
        f'tl.fromTo("#yaml .ln", {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: 0.22, ease: "power3.out", stagger: 0.28 }}, {J("Add one step")} + 0.3);\n')

summary = shot("sum", "crop-summary.png", 290, J("The job summary"), "github.com · job summary")
parts = [
    C.glow(),
    C.hook("IT'S NOT JUST A CLI", "whambam is also a", "GITHUB ACTION", J("Add one step") + " - 0.4"),
    yaml,
    C.hide(["#yaml"], J("This pull request") + " - 0.3"),
    shot("prs", "crop-pulls.png", 450, J("This pull request"), "github.com · pull requests"),
    C.slam("harm", "“It looks <em>harmless.</em>”", J("It looks harmless"), 850, size=76, mode="snap"),
    C.hide(["#prs", "#prsc", "#harm"], J("The job summary") + " - 0.3"),
    summary,
    ('', f'tl.fromTo("#p99hl", {{ opacity: 0, scale: 1.08 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.4)" }}, {J("p ninety-nine went")});\n'),
    X.duo("duo", ("5<small style='font-size:.45em'> ms</small>", "p99 · main", "var(--good)", J("from five")),
          ("17<small style='font-size:.45em'> ms</small>", "p99 · this PR", "var(--bad)", J("to seventeen")), 1010),
    C.burst("bf", "FAIL!", J("the check fails"), 680, 720, size=310, tone="bad", shake="#sum"),
    C.hide(["#sum", "#sumc", "#duo"], J("Make that check required") + " - 0.3"),
    shot("mrg", "merge-box.png", 400, J("Make that check required"), "github.com · pull request #2"),
    C.hide(["#mrg", "#mrgc"], J("Catch slower code") + " - 0.3"),
    C.slam("ship", "Catch slower code<br><em>before it ships.</em>", J("Catch slower code"), 560, size=84),
    C.hide(["#ship"], J("Free and open") + " - 0.35"),
    C.cta(J("whambam dot dev"), top=1010, free_at=J("Free and open"), plat_at=J("for macOS")),
]
parts[parts.index(summary)] = (summary[0].replace('alt=""></div>', 'alt=""><div class="gh-hl" id="p99hl"></div></div>'), summary[1])
C.write(EP, css, parts)
