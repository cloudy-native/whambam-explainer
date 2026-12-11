# Short: find the knee, live

YouTube Short, 1080x1920, about 40 s, teaser for 01-whambam-explainer (cut from s05). Draft 1, 2026-11-17, for review.
Audience and wording rules as episode 01. Silent draft with subtitles; no voice yet.

## s01 · SHORT · Find the knee, live
> Hook visible from frame 0: "Where does your server fall over?" (doubles as the cover). Clip v-steer (real recording, charts tab) fills the middle.
> Each ] press: a key cap "]" pops with "+10%", and a rate counter ticks 1,000 → 1,100 → 1,210 … 3,797. Flat stretch tinted lime; at the bend a hot-orange ring and burst "BAM!".
> End card: "one run · a few key presses", then FREE · OPEN SOURCE stamps, platform chips macOS · Linux · Windows, whambam.dev.
> Source: captures/v-steer.tape (-c 20 --qps 1000, 14 presses of ] about 2.2 s apart); its report: flat to ~1,950 req/s, bend from ~2,140, last step 3,797.5 req/s, latency ~2.2 s at 36 s.
Where does your server fall over? Start a load test at a thousand requests a second. Now press the right bracket key. Every press adds ten percent, while the test keeps running, and every step is marked on the chart. Up to about two thousand a second, latency stays flat. Then it bends. By nearly thirty-eight hundred, requests wait more than two seconds. That bend is the knee: the most this server can take before users start waiting. One run, a few key presses, no restarts. Free and open source, for macOS, Linux and Windows. whambam dot dev.
