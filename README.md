# whambam-explainer

Videos about whambam (~/source/whambam.dev), the HTTP load tester with a live, steerable terminal UI.
Same pipeline shape as AlphaReversi-Explainer (script -> scene specs -> HyperFrames -> render, local or Fish voice with
whisper-aligned captions), with its own "comic impact" look (STYLE.md) and real terminal recordings instead of a board.

```
brand/style.css         the look: ink-purple ground, whambam magenta->violet, comic panels, starburst impacts
brand/voice.json        voice provider (voicebox | fish), voice settings, pronunciations
captures/               vhs tapes for the real clips, theme.json, record.sh (writes captures/out and copies into episodes)
research/               measured results behind every number (README.md lists the commands)
tools/build.py          episode -> compositions/*.html + index.html (+ youtube-chapters.txt)
tools/dsl.py            scene spec elements (statement, text, chip, strip, box, arrow, flow, cards, list, table, bars, stat, code, media, burst, camera, bgword, clear)
tools/comic.py          comic-impact building blocks for Shorts and hand-built scenes
tools/script.py         reads SCRIPT.md
tools/narrate.py        TTS per scene + whisper word timing (refuses on drafts)
tools/voicebox.py       local Voicebox client;  tools/fish.py  Fish Audio client (key in .env, never printed)
tools/new-episode.sh    scaffold:  tools/new-episode.sh 04-name [vertical]
render-drafts.sh        render every episode to episodes/<name>/out/<name>-DRAFT.mp4
episodes/<name>/
  SCRIPT.md             THE source of truth for words: "## s01 · TAG · Title", "> visual notes", narration
  episode.json          format (landscape | vertical), draft, timing, scene order, yt_chapter
  scenes/<id>.json      visuals; "at" cues are words from the narration
  assets/media/         real clips from captures/
  compositions/ index.html youtube-chapters.txt    generated, do not edit
  out/                  renders
```

## Episodes

| | format | length (est.) | status |
| --- | --- | --- | --- |
| 01-whambam-explainer | landscape | 9:28 | draft 1, silent with subtitles; all 11 scenes built (make_scenes.py); thumbnails a/b |
| 02-short-p99-lying | vertical | 0:45 | draft 1, silent with subtitles; built (make_scene.py); cover.png |
| 03-short-find-the-knee | vertical | 0:42 | draft 1, silent with subtitles; built (make_scene.py); cover.png |

Renders and covers are in each episode's `out/`. Every video ends on FREE · OPEN SOURCE · macOS, Linux, Windows · whambam.dev.

## Building visuals

- Explainer: `episodes/01-whambam-explainer/make_scenes.py` writes `scenes/*.json` (tools/dsl.py specs, remapped to the
  comic palette, plus a `burst` element) and `scenes/s06.html` (tools/comic.py lanes). Run it, then tools/build.py.
- Shorts: each `make_scene.py` composes tools/comic.py pieces (hook, counter, burst, lane, clip, cta) into `scenes/s01.html`.
  Clips take fixed start times, computed from the same spoken-word cues (real word times once narrated, so re-run after narrating).
- Thumbnails: `python3 -I tools/thumbnail.py episodes/01-whambam-explainer` (variants in thumbnail.json). Short covers are frame 0.3 s.

## Real clips

`captures/record.sh` builds nothing itself: build the whambam repo first (`cargo build --release -p whambam -p test-utils`),
then run it. It starts the repo's demo servers (wave on 8080, stall on 8090), records each tape with vhs, and copies the
clips into the episodes:

| clip | used in | what |
| --- | --- | --- |
| c1-dashboard.mp4 | 01 s04 | dashboard, charts and status tabs, then the report |
| c2-steer.mp4 | 01 s05 | `--qps 1000`, fourteen presses of `]`, the knee |
| c3-stall.mp4 | 01 s06 | `--qps 500` against the stalling server |
| c4-ci.mp4 | 01 s09 | baseline, then a failing `--assert`, `exit=1` |
| v-stall.mp4 | 02 | vertical version of c3 |
| v-steer.mp4 | 03 | vertical version of c2 |

## Work loop (after the scripts are approved)

```bash
python3 -I tools/build.py episodes/01-whambam-explainer      # after any SCRIPT.md / scenes change
cd episodes/01-whambam-explainer && npx --yes hyperframes@0.8.185 check
npx --yes hyperframes@0.8.185 snapshot --at 20,95,240 --no-end    # look at frames
npx --yes hyperframes@0.8.185 render --output out/01-whambam-explainer-DRAFT.mp4
```

## Narration (only after the user asks)

Same as AlphaReversi-Explainer: remove `"draft": true`, then `python3 -I tools/narrate.py episodes/<name>` with Voicebox
on the Mac mini, or Fish (`"provider": "fish"` in brand/voice.json and `FISH_API_KEY=...` in a `.env` you create here).

## Publishing to YouTube

`tools/publish.py` (copied from repo-is-the-video) uploads a finished episode and schedules it. At most one video goes live per day, at the time in
`brand/publishing.json` (09:00 America/New_York). OAuth files live in `.youtube/`, which git ignores; never open or print them.

```bash
python3 -I tools/publish.py --queue                          # what is live and scheduled
python3 -I tools/publish.py episodes/NAME                    # check publish.json, upload nothing
python3 -I tools/publish.py episodes/NAME --upload           # upload and take the next free day
```

Each episode's `publish.json` holds its title, description, tags, video, captions and cover, and `ledger/uploads.json` records every upload.
