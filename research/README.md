# Measured results behind the scripts

Every number in the videos comes from these files or from the whambam repo (~/source/whambam.dev, v1.1.0).
Machine: Mac with Apple M3, 8 cores, 8 GB; load generator and server on the same machine. hey from Homebrew,
bombardier from `go install`, whambam 1.1.0 built from the repo. Servers are the repo's demo server
(`cargo run --release -p test-utils --bin demo-server -- PORT [--fast | --stall]`).

## Coordinated omission (2026-11-17): `co-*`

Server: `demo-server 8090 --stall` (about 2 ms per request, but frozen for 1 s at the start of every 5 s).
Same target total rate of about 500 requests/s, 20 s each, 10 connections:

| run | command | requests | rps | p50 | p90 | p99 | p99.9 |
|---|---|---|---|---|---|---|---|
| co-hey.txt | `hey -z 20s -c 10 -q 50` | (402/s × 20 s) | 401.7 | 4 ms | 4.7 ms | 14 ms | (n/a) |
| co-wb-q.json | `whambam -z 20s -c 10 -q 50 --no-ui -o json` | 8,050 | 402 | 3.9 ms | 4.7 ms | 12.5 ms | 1,004.5 ms |
| co-wb-qps.json | `whambam -z 20s -c 10 --qps 500 --no-ui -o json` | 10,000 | 499 | 5.2 ms | 604.7 ms | 966.1 ms | 1,002.0 ms |

The per-worker runs (`-q`) are closed loop: each worker waits for its answer, so during each stall it sends nothing,
and 20% of the intended requests are never sent. `--qps` keeps the timetable and times each request from when it was due.

## Generator comparison (2026-11-17): `*-demo-*`, `*-fast-*`

50 connections, two runs each. Same numbers as the "Does it work?" section of whambam.dev/technology.

- Demo server (wave latency 3-20 ms, 1% tail ~40 ms, 0.4% 503s), 21 s runs:
  hey 6,180 / 6,042 req/s; bombardier 6,279 / 6,185; whambam 6,061 / 6,111. p50 5.9-6.2 ms, p90 14.6-14.8 ms for all.
- Fast server (`--fast`), 10 s runs: hey 139,992 / 173,054 req/s (1,495 errors in run 1: "can't assign requested
  address", out of local ports); bombardier 220,794 / 217,595; whambam 151,362 / 151,706. p50: hey 0.20, bombardier 0.20,
  whambam 0.32 ms.

## Situations series (2026-11-18): `situations/`

Servers are the demo server's new modes (whambam repo, test-utils/src/bin/demo-server). Same Mac.

| file | command | result |
|---|---|---|
| rl-1000/1400/1700/2000.json | `demo-server --ratelimit` (429 above 1,500/s); `whambam -z 8s -c 20 --qps N --no-ui -o json` | success 100% / 100% / 88.3% (1,580 × 429) / 75.1% (3,969 × 429); p99 7.9 / 8.3 / 8.6 / 8.5 ms |
| cold-first5s.json, cold-warm5s.json | `demo-server --coldstart`, whambam started 0.3 s after the server, then again 17 s later; `-z 5s -c 20 --qps 300` | first 5 s: p50 47.0 ms, p90 131.2, p99 158.1; warm: p50 7.1, p90 8.4, p99 9.3 |
| curl-slowbody.txt, slowbody.json | `demo-server --slowbody` (64 KiB in 16 chunks, 20 ms apart); `curl -w %{time_starttransfer} %{time_total}`; `whambam -z 8s -c 20` | curl first byte 0.4-0.8 ms, total 349-351 ms; whambam p50 351.5 ms, p99 354.6 ms |
| reg-baseline.json, reg-after.json | wave server, then `--slower` (wave + 12 ms); `-z 10s -c 20 --qps 300`, second run `--baseline reg-baseline.json --assert 'p99<+10%,errors<1%'` | p50 8.0 → 19.9 ms, p90 19.3 → 31.4, p99 28.5 → 57.9 (limit 31.3): check failed, exit 1 |
