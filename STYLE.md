# House style: "comic impact"

Proposed 2026-11-17, not yet approved. Applies to the explainer and both Shorts.
The shared motion machinery comes from AlphaReversi-Explainer (tools/), but the look must never resemble its green "night board".

## Look
- **Ground:** ink purple-black (`#0c0814`) with a faint violet halftone in one corner.
- **Colour roles:** magenta to violet gradient (whambam.dev's own) = whambam and emphasis; acid lime = healthy, pass;
  hot orange = stalls, regressions, fail; cyan = data and charts; comic yellow = impact bursts only.
- **Type:** Bricolage Grotesque for words, Bangers for impact words, JetBrains Mono for numbers, flags and code.
- **Panels** are comic panels: light outline, square-ish corners, a hard offset shadow in violet or magenta (no blur).
- **Real footage** sits in a `.term` frame with a magenta offset shadow. Clips are real vhs recordings of whambam.
- Defined in brand/style.css.

## Motion (the rules)
1. **Every motion follows the narration.** Cues are spoken words, so visuals land on the word.
2. **One idea on screen at a time.** Beats change with a quick comic "panel turn" (slide plus slight tilt), not a slow fade.
3. **Impacts are earned.** A starburst with a Bangers word ("WHAM!", "BAM!", "STALL!", "FAIL!") appears only when something
   happens to the load or the numbers: a stall, a rate jump, a failing check. At most one per scene, two or three per video.
   Each impact gets a short camera shake and speed lines, then clears within a second.
4. **Numbers count up** in JetBrains Mono, with a pop at the end. Percentiles are always labelled (p50, p99).
5. **Charts draw on.** Latency and throughput lines draw left to right with the narration; the knee or the stall gets a
   hot-orange marker.
6. **Code is real**, short, typed in line by line, with its file path, highlights sweeping in on the spoken line.
7. **Shorts open on their question**, readable from frame 0 (it doubles as the cover), and fly it away when the answer starts.
8. **Seek-safe.** Anything that appears later starts invisible; no one-shot callbacks.

## Voice and wording
- First person ("I"), the maker talking. Every term is explained the first time it is used.
- Honest comparisons: name other tools and show measured numbers, including where they win.
- The ending points to whambam.dev only.
