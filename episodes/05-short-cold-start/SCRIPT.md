# Short: cold start

YouTube Short, 1080x1920, about 38 s. Situations series (open-ended). Draft 1, 2026-11-18, for review. Wording rules as episode 01.

## s01 · SITUATION · Cold start
> Hook from frame 0: "Why did your first test look SO BAD?". Clip v-coldstart (real: server started 0.3 s before the test, charts tab).
> Counters: 158 ms (first 5 s, hot orange) vs 9 ms (warm, lime), burst "17×". End card: free / open source / platforms / whambam.dev.
> Source: research/situations/cold-first5s.json (p99 158.1 ms) and cold-warm5s.json (p99 9.3 ms), demo-server --coldstart.
Why did your first load test look so bad? Many servers start cold: empty caches, connection pools still filling, code that hasn't been optimized yet. I started this test the moment the server came up. For the first five seconds, p ninety-nine was a hundred and fifty-eight milliseconds. A few seconds later, the same test on the same server: nine milliseconds. Seventeen times faster, and nothing changed. The chart shows it settling. So run long enough to see the warm-up, and don't judge a server by its first five seconds. Free and open source, for macOS, Linux and Windows. whambam dot dev.
