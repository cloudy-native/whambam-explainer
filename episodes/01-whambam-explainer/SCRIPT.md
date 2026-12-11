# whambam: a load tester you can steer, and numbers you can trust

Long-form YouTube explainer, 1920x1080, about 8½ minutes. Draft 1, 2026-11-17, for review. Silent draft with subtitles; no voice yet.
Audience: developers who may never have load-tested. Every term is explained the first time it is used. First person: the maker.
Source of truth for every spoken word. tools/build.py reads the scene sections below; edit here, then rebuild.
Facts come from ~/source/whambam.dev at v1.1.0 (README, src/, website/src/content/technology.md) and from research/ (measured
2026-11-17 on a Mac with an Apple M3). Each scene lists its sources under ">". Clips are real vhs recordings (captures/).
The ending points to whambam.dev only. No mention of how it was built.

## s01 · Cold open
> Big number slams in: "p99 = 14 ms". A server timeline with a 1-second freeze every 5 s draws under it. Burst "STALL!" on the freeze.
> The number cracks and flips to "966 ms". Title card: whambam, with the magenta gradient.
> Source: research/co-hey.txt (hey p99 14 ms), research/co-wb-qps.json (p99 966.1 ms). Server: demo-server --stall.
My load test said this server answers ninety-nine percent of requests in fourteen milliseconds. But this server freezes for a full second every five seconds. Both are true, and that's the problem: the tool didn't lie about what it measured, it just never sent the requests that would have hit the freeze. Measured properly, the answer is nine hundred and sixty-six milliseconds. This video is about whambam, the load tester I built to get the second number, and to let you steer the load while the test is running.

## s02 · BASICS · Four words you need
> Definition cards flip in one at a time: load test, throughput, concurrency, latency. Then a latency histogram with p50 and p99 markers.
> Source: definitions; whambam defaults from README (-n 200, -c 50).
First, four words. A load test sends a web service lots of requests at once, to see how it behaves under pressure. Throughput is how many requests it handles per second. Concurrency is how many requests are in flight at the same time; whambam calls each one a worker. And latency is how long one request takes. Latency is never one number, so we use percentiles. The p fifty, or median, is the time half of the requests beat. The p ninety-nine is the time ninety-nine percent beat, so one request in a hundred is slower. That slow one percent is what your busiest users feel, which is why p ninety-nine is the number to watch.

## s03 · WHY · hey is retired
> Terminal card: brew info hey, "Deprecated because it is not maintained upstream". Then the flags line from the README, chip by chip.
> Source: website/src/content/docs.md (brew info hey output); README "Why whambam?".
For years my go-to tool was hey, a tiny load tester written in Go. It's no longer maintained, and Homebrew has deprecated it. There are plenty of alternatives, but I wanted something that kept hey's simplicity, and its flags, so my old scripts still work: dash n for the number of requests, dash c for concurrency, dash z for a duration. And I wanted three things hey never had: a live view of what's happening, a way to change the load without starting over, and latency numbers I could trust.

## s04 · TOUR · The dashboard
> Clip c1-dashboard (real recording). Callouts point at the three panels as they are named, then the combined chart, then tabs 2 and 3.
> Source: captures/c1-dashboard.tape (demo-server, -z 30s -c 50); src/ui/dashboard.rs (panels), README (tabs, keys).
Here it is running. One command: the address, thirty seconds, fifty workers. The target is a demo server from the repo that answers in a few milliseconds, with a slow wave and a few errors so there's something to see. The dashboard updates ten times a second. On the left, throughput: requests so far, the success rate, and requests per second right now and overall. In the middle, latency: fastest, p fifty, p ninety, p ninety-nine, slowest. On the right, data sent and received, and transport errors. Underneath, one chart puts throughput and latency on the same timeline, so you can see one move when the other does. Tab two has larger charts, and tab three breaks down status codes and errors. Press q, and you get a report in the terminal, in the same style as hey.

## s05 · TOUR · Steer the load live
> Clip c2-steer. Each ] press shows a key cap "]" popping with "+10%". Adjustment markers appear on the chart; at the bend, a hot-orange ring and burst "BAM!".
> Source: captures/c2-steer.tape (-c 20 --qps 1000, fourteen ] presses); src/engine/control.rs (10% steps). Recording: flat to ~1,950 req/s, bends from ~2,140 (t≈20 s), last step 3,797.5 req/s with latency ~2.5 s (c2-steer report "Load changes").
Now the part I wanted most. This test starts at a thousand requests per second. While it runs, I press the right bracket key. Each press raises the rate by ten percent, straight away, and the left bracket lowers it. The plus and minus keys do the same for the number of workers. Every change is marked on the chart and listed in the report. Watch the latency line. Up to about two thousand requests a second it stays flat, because the server keeps up. Past that it bends, and by the last step, nearly thirty-eight hundred a second, requests wait more than two seconds. That bend is called the knee: the most load this service can take before requests start to queue and users start to wait. Finding it used to mean a script and a dozen separate runs. Here it's one run and a few key presses.

## s06 · HOW · Why the p99 lied
> Animated timeline: a closed-loop tester (one worker lane) sends, waits, sends; the freeze swallows the gap; omitted requests appear as ghost dots.
> Then the open-loop timetable: dots on a fixed beat; dots during the freeze stack up and are charged the wait. Table of the three measured runs.
> Source: research/co-*.json and co-hey.txt: hey -q 50 -c 10: ~402 req/s, p99 14 ms; whambam -q 50 -c 10: 8,050 requests, p99 12.5 ms;
> whambam --qps 500 -c 10: 10,000 requests, p90 604.7 ms, p99 966.1 ms. All 20 s against demo-server --stall.
Back to that opening number. Most load testers work in a loop: send a request, wait for the answer, send the next one. When the server freezes, the tester waits too, and the requests that should have gone out during the freeze are never sent. Only the one request that hit the freeze is recorded as slow. Real users don't wait for each other. They keep arriving, and every one who arrives during the freeze waits for it. This blind spot has a name: coordinated omission. I ran it for real. Same server, same target of about five hundred requests a second, for twenty seconds. hey, and whambam in hey's mode, both sent about eight thousand requests instead of ten thousand, and both reported a p ninety-nine between twelve and fourteen milliseconds. The two thousand missing requests are exactly the ones that would have hit the freezes. whambam's --qps mode sent all ten thousand on a fixed timetable, and timed each one from when it was due. P ninety: six hundred milliseconds. P ninety-nine: nine hundred and sixty-six.

## s07 · HOW · A timetable you can change
> Code panel: Schedule::claim and the due-time line, then set_global_rate, highlights on the spoken lines. A slot ruler re-spaces when the rate changes.
> Source: src/engine/schedule.rs (claim, due, set_global_rate); src/engine/worker.rs (latency + wait); technology page.
Here's how that works in the code. Every request is a numbered slot. Workers don't wait for jobs from a queue: each one claims the next slot number from a shared counter, a single atomic add. With a target rate, slot k is due at the start time plus k divided by the rate. If every worker is busy and slot k goes out late, the time it waited is added to its latency. The live controls made this harder. When you raise the rate, slots are already scheduled at the old one, and workers are asleep waiting for them. So the schedule starts a new segment from the first slot that isn't due yet, at the new rate, and wakes every sleeping worker to check its time again. The new rate applies straight away, and there's a test that proves it.

## s08 · HOW · Measuring one request
> Request lifecycle bar: send, headers, body chunks streaming, last byte. Then the error-kind chips, then the HDR histogram filling, then the batching funnel.
> Source: src/http/execute.rs (end to end, chunk by chunk); src/http/errors.rs (10 kinds); src/stats/mod.rs (HDR 1 µs to 1 h, 3 digits);
> src/engine/mod.rs (batches of up to 512).
A few more details that keep the numbers honest. Latency runs from sending the request to reading the last byte of the body, not just the headers, because a slow body is part of what users wait for. The body is counted as it streams and thrown away, so large responses don't fill memory. Failures are sorted into ten kinds, like timeout, connection refused or a TLS error, so four thousand failures show up as a short list of counts, not four thousand lines of error text. Every latency goes into an HDR histogram, a structure that keeps three significant digits from a microsecond up to an hour, so every percentile comes from every request, not a sample. And workers never touch the shared statistics: they send results down a channel, and one collector records them in batches of up to five hundred and twelve.

## s09 · CI · Turn it into a test
> Clip c4-ci: baseline saved, the server gets worse, the check run prints the comparison table with ▲ marks and a red ✗; "exit=1". Burst "FAIL!".
> Then the GitHub Action YAML from the README, line by line.
> Source: captures/c4-ci.tape (recording: baseline p99 9.15 ms, current 943.62 ms, exit=1); README "Baselines and CI" and the Action example; src/checks.rs (exit status 1).
Numbers are most useful when you compare them. Save any run as a JSON report, and it becomes a baseline. The next run can show every number against it, both on the dashboard and in the report. Add an assert, like p ninety-nine must not grow by more than ten percent, and errors must stay under one percent. If a check fails, whambam exits with status one, and that fails a CI job. Here, I saved a baseline, then made the server worse. The comparison shows p ninety-nine jumping from nine milliseconds to nearly a second, and the check fails. For GitHub, there's a ready-made action: give it the address, the load and the checks, and it installs whambam, runs the test, and adds a summary to the job page.

## s10 · BENCH · Does it hold up?
> Two bar charts, honest colours: accuracy (three tools agree), then raw speed (bombardier fastest, labelled). Note card: one machine, M3, same box.
> Source: research/*-demo-* and *-fast-* (two runs each, -c 50): demo server: hey 6,180/6,042, bombardier 6,279/6,185, whambam 6,061/6,111 req/s;
> fast server: hey 139,992/173,054 (1,495 port errors in run 1), bombardier 220,794/217,595, whambam 151,362/151,706 req/s.
Is it accurate, and is it fast enough? I tested it against hey and bombardier, another popular tool, all on one laptop. Against a server with realistic latency, all three agree: about six thousand requests a second, with p fifty and p ninety within a third of a millisecond. That's the point: the tool should report the server, not itself. Against a server that answers instantly, the tool becomes the limit. Bombardier is the fastest, at about two hundred and twenty thousand requests a second. whambam does about a hundred and fifty thousand, in the same range as hey, and steadier from run to run. hey also ran out of network ports on one run. For a real service, over a real network, a hundred and fifty thousand a second is rarely the bottleneck.

## s11 · OUTRO · Try it
> whambam.dev card with the install tabs (macOS, Linux, Windows) flipping through. Final frame: whambam.dev.
> Source: website (install tabs); release builds for macOS, Linux, Windows on x86_64 and ARM64.
whambam is free and open source, and runs on macOS, Linux and Windows. It installs with one command. Point it at a test server, not at someone else's website, press the right bracket key a few times, and find your knee. Everything you need is at whambam dot dev.
