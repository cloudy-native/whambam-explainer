# YouTube upload sheet

Three uploads. Do them in this order, because the Shorts point at the explainer:

1. **Explainer** first (public, or scheduled).
2. Both **Shorts**, with *Related video* set to the explainer.
3. Send me the three links, and I'll embed them on whambam.dev.

Files are in each episode's `out/` folder.

| | Video | Thumbnail / cover | Captions |
|---|---|---|---|
| Explainer | `01-whambam-explainer-VOICE.mp4` (1080p, 8:12) | `thumbnail-a.png` (or `thumbnail-b.png`) | `01-whambam-explainer.en.srt` |
| p99 Short | `02-short-p99-lying-VOICE.mp4` (1080x1920, 0:43) | `cover.png` (frame 0.3 s) | `02-short-p99-lying.en.srt` |
| Knee Short | `03-short-find-the-knee-VOICE.mp4` (1080x1920, 0:39) | `cover.png` (frame 0.3 s) | `03-short-find-the-knee.en.srt` |

## Settings for all three

- **Audience:** No, it's not made for kids.
- **Category:** Science & Technology. **Language:** English. **Caption language:** English.
- **Subtitles:** upload the `.srt` under *Subtitles → Upload file → With timing*. The videos already have subtitles burned in. The `.srt` adds closed captions, so viewers can toggle them, and YouTube can index the words for search.
- **Altered or synthetic content:** **Yes.** The narration is an AI clone of your voice (Fish Audio). YouTube asks you to disclose realistic synthetic voices of real people. The label is small, and it's your voice, saying your words.
- **Paid promotion:** No. **License:** Standard YouTube.
- **Comments:** On. Pin the comment given for each video.
- **Playlist:** create **"whambam"** and add all three.

---

## 1. Explainer

**Title**
```
Your Load Test Is Lying: whambam, an HTTP Load Tester You Can Steer Live
```
Alternative: `whambam: Load Testing You Can Steer (and p99s You Can Trust)`

**Description**
```
My load test said p99 was 14 ms. The server froze for a full second every five seconds. Measured properly: 966 ms.

whambam is a free, open-source HTTP load tester for macOS, Linux and Windows. It has a live terminal dashboard. You can change the load from the keyboard while the test runs, and its latency numbers are corrected for coordinated omission. It takes the same flags as hey, so your old scripts keep working.

In this video:
• Load testing basics: throughput, concurrency, latency, p50 and p99
• The live dashboard, and steering the load to find the knee
• Coordinated omission, and why most load testers under-report p99 (measured for real)
• How the schedule re-times requests when you change the rate mid-test
• Baselines, --assert checks and a GitHub Action for CI
• Honest benchmarks against hey and bombardier

Every number comes from a real run: Apple M3, server and load generator on the same machine. The terminal clips are real recordings.

Chapters
0:00 Intro
0:31 Four words you need
1:13 hey is retired
1:48 The dashboard
2:41 Steer the load live
3:32 Why the p99 lied: coordinated omission
4:36 A timetable you can change
5:22 Measuring one request
6:14 Baselines, asserts and CI
7:02 Benchmarks
7:53 Try it

Install
macOS / Linux:  brew install cloudy-native/whambam/whambam
Windows:        scoop install https://github.com/cloudy-native/whambam.dev/releases/latest/download/whambam.json
Rust:           cargo binstall whambam

Docs and downloads: https://whambam.dev
Source (MIT): https://github.com/cloudy-native/whambam.dev
How it works: https://whambam.dev/technology

Only load-test servers you own or have permission to test.

#loadtesting #performance #rust
```

**Tags** (412 characters, under YouTube's 500 limit)
```
whambam, load testing, http load testing, load tester, performance testing, p99 latency, latency percentiles, coordinated omission, hey alternative, hey load test, wrk, bombardier, benchmark, stress testing, throughput, rust, rust cli, terminal ui, tui, ratatui, open source, devops, sre, web performance, api performance, github actions, ci performance testing, hdr histogram, load generator, command line tools
```

**Thumbnail:** `out/thumbnail-a.png` ("Your load test is LYING TO YOU"). Keep `thumbnail-b.png` ("Steer your load test LIVE!") for a Test & Compare A/B test, if your channel has it.

**End screen** (last 20 s, over the whambam.dev outro): one *Subscribe* element, plus one *Video* element linking to the p99 Short, or "Best for viewer".

**Cards:** at 3:32 (coordinated omission), a card to the p99 Short. At 2:41 (steering), a card to the knee Short.

**Pinned comment**
```
Try it in one line: brew install cloudy-native/whambam/whambam (Windows and Linux options at https://whambam.dev). What would you point it at first?
```

---

## 2. Short: Your p99 is lying

**Title**
```
Your p99 Is Lying (Coordinated Omission in 40 Seconds) #shorts
```

**Description**
```
My load test said p99 was 14 ms. The server freezes for a full second every five seconds. Most load testers wait for each answer, so the requests that would have hit the freeze are never sent. That's coordinated omission. whambam's --qps mode keeps a timetable and times every request from when it was due: 966 ms.

Free and open source, for macOS, Linux and Windows: https://whambam.dev
Full explainer: [explainer link]

#shorts #loadtesting #performance
```

**Tags**
```
whambam, p99, p99 latency, coordinated omission, load testing, performance testing, latency, hey, open source, rust, devops, sre, shorts
```

**Related video:** the explainer. **Cover:** frame 0.3 s, which is the hook "Your p99 IS LYING" (`out/cover.png`). In the YouTube app, choose the first frame as the Shorts cover.

**Pinned comment**
```
Same server, same rate: hey said p99 14 ms, whambam --qps said 966 ms, because it timed every request from when it was due. Full breakdown in the explainer (Related video).
```

---

## 3. Short: Find the knee, live

**Title**
```
Find Where Your Server Falls Over in One Run #shorts
```

**Description**
```
Start a load test at 1,000 requests a second, then press ] while it runs. Every press adds 10%. Latency stays flat to about 2,000 a second, then it bends. By nearly 3,800, requests wait more than two seconds. That bend is the knee. One run, a few key presses, no restarts.

Real recording (1.6× speed, trimmed) of whambam against the demo server in its repo.

Free and open source, for macOS, Linux and Windows: https://whambam.dev
Full explainer: [explainer link]

#shorts #loadtesting #performance
```

**Tags**
```
whambam, load testing, find the knee, capacity testing, performance testing, latency, throughput, terminal ui, tui, open source, rust, devops, sre, shorts
```

**Related video:** the explainer. **Cover:** frame 0.3 s, "Where does your server FALL OVER?" (`out/cover.png`).

**Pinned comment**
```
Keys while a test runs: ] and [ change the rate by 10%, + and - change the workers. Every change is marked on the chart and listed in the report. Install: https://whambam.dev
```

---

## After uploading

- Replace `[explainer link]` in both Shorts' descriptions with the explainer's URL.
- Send me the three URLs. I'll embed the explainer on the whambam.dev home page and the technology page, and link the Shorts from the docs.
