# Short: a server that misbehaves on purpose

YouTube Short, 1080x1920, about 38 s. Situations series (open-ended). Draft 1, 2026-11-18, for review. Wording rules as episode 01.

## s01 · TRY IT · A server that misbehaves on purpose
> Hook from frame 0: "Practise load testing ON A SERVER BUILT TO BREAK". Command card (git clone, cd, cargo run). Mode panel: each mode lights up as it is named.
> Clip v-demo (real: whambam --qps 500 against demo-server --stall, charts tab). Burst "STALL!" on the spike. End card as the series.
> Source: demo-server --help at c7edcb1; commands run on a fresh clone of github.com/cloudy-native/whambam.dev on 2026-11-18 (--stall, --qps 500: p99 952 ms).
Want to practise load testing without hammering someone else's website? whambam's repo includes a demo server that misbehaves on purpose. Clone the repo, change into its folder, and start the server with cargo run, adding the mode you want. Then pick a problem. Stall freezes for a second, every five seconds. Rate limit refuses requests above fifteen hundred a second. Cold start begins slow and warms up. Slow body sends fast headers, then trickles the rest. Steady and slower let you practise catching a regression. Now point whambam at localhost. Here, every freeze shows up as a spike in latency. Free and open source, for macOS, Linux and Windows. whambam dot dev.
