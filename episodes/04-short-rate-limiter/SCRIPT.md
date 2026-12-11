# Short: the hidden rate limiter

YouTube Short, 1080x1920, about 40 s. Situations series (open-ended). Draft 1, 2026-11-18, for review. Wording rules as episode 01.

## s01 · SITUATION · The hidden rate limiter
> Hook from frame 0: "Is there a limit NOBODY TOLD YOU ABOUT?". Clip v-ratelimit (real: --qps 1000, eight presses of ], then tab 3).
> 3D "]" key dips on each real press with "+10%"; rate ticker 1,000 → 2,144. "p99 7.9 ms · FLAT" chip (lime). Burst "429!" when the Failed
> counter turns red. Tab 3 shows 429 × 10,056 (18% of the run). End card as the series.
> Source: recording report (presses at 3.0 s, then every 2.5 s, to 2,143.6 req/s; 429 × 10,120 of 56,059 at the end; p99 7.9 ms);
> research/situations/rl-*.json (steady runs: 1,400/s all 200; 1,700/s 11.6% 429; 2,000/s 24.8% 429). demo-server --ratelimit (1,500/s).
Is there a rate limit nobody told you about? This server answers in a few milliseconds. I start whambam at a thousand requests a second, then press the right bracket key, raising the rate ten percent at a time. Latency stays flat the whole way, so a latency check would say all is well. But watch the failures. Past fifteen hundred a second, requests start coming back four twenty-nine: too many requests. In a steady test at two thousand a second, one in four is refused. Tab three counts them. Now you know the limit before your users find it. Free and open source, for macOS, Linux and Windows. whambam dot dev.
