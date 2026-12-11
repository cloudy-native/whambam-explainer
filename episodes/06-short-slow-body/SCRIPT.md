# Short: slow body, fast headers

YouTube Short, 1080x1920, about 38 s. Situations series (open-ended). Draft 1, 2026-11-18, for review. Wording rules as episode 01.

## s01 · SITUATION · Slow body, fast headers
> Hook from frame 0: "4 ms or 369 ms?". Clip v-slowbody (real: curl first byte vs total, then whambam's dashboard).
> A request timeline: headers arrive (lime tick), then 16 body chunks trickle in (cyan), "last byte" marker. End card as the series.
> Source: the recording v-slowbody (curl: first byte 0.004431 s, total 0.368795 s; whambam p50 363.3 ms, p99 373.2 ms);
> headless check in research/situations (first byte 0.4-0.8 ms, total ~350 ms, p50 351.5 ms). demo-server --slowbody.
A time-to-first-byte check says this endpoint answers in four milliseconds. Your users wait a third of a second. Who's right? Many tools stop the clock at the first byte, when the headers arrive. Here, curl sees the first byte after four milliseconds, but the whole response takes three hundred and sixty-nine. The body trickles in, sixty-four kilobytes in sixteen pieces. whambam times every request to the last byte, so its median is three hundred and sixty-three milliseconds. That's what your users actually wait for. Free and open source, for macOS, Linux and Windows. whambam dot dev.
