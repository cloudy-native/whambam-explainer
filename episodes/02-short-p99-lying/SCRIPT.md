# Short: your p99 is lying

YouTube Short, 1080x1920, about 40 s, teaser for 01-whambam-explainer (cut from s01 and s06). Draft 1, 2026-11-17, for review.
Audience and wording rules as episode 01. Silent draft with subtitles; no voice yet.

## s01 · SHORT · Your p99 is lying
> Hook visible from frame 0: "Your p99 is lying" (doubles as the cover). Big "14 ms" counts up; server timeline with a freeze every 5 s, burst "STALL!".
> A worker lane: send, wait, send; ghost dots for the requests never sent ("2,000 never sent"). Then the timetable: dots keep their beat, stack up in the freeze.
> "14 ms" cracks into "966 ms" (hot orange). Clip v-stall (real recording) under the last lines. End card: FREE · OPEN SOURCE stamps, platform chips macOS · Linux · Windows, then whambam.dev.
> Source: research/co-hey.txt (hey -q 50 -c 10, p99 14 ms, ~402 req/s × 20 s); research/co-wb-qps.json (--qps 500 -c 10: 10,000 requests, p99 966.1 ms).
My load test said p ninety-nine was fourteen milliseconds. But this server freezes for a full second, every five seconds. How? Most load testers send a request, wait for the answer, then send the next. When the server freezes, so does the tester, so the requests that would have hit the freeze are never sent. Here, two thousand of them. It's called coordinated omission. whambam's --qps mode keeps a timetable instead, and times every request from when it was due. Same server: nine hundred and sixty-six milliseconds. That's what your users feel. Free and open source, for macOS, Linux and Windows. whambam dot dev.
