# whambam-explainer: working rules

Read README.md and STYLE.md first.

- Words live only in each episode's SCRIPT.md. Change wording there, then rebuild. Visual cues ("at") must be words
  that occur in the scene's narration.
- Every number must trace to ~/source/whambam.dev (v1.1.0) or to research/ (measured runs, with commands). Keep the
  source line under each scene heading current. Clips are real vhs recordings from captures/; never mock terminal output.
- Drafts (`"draft": true`) are silent with subtitles, and narrate.py refuses them. No voice until the user asks.
- Voice: Voicebox DrDinsor on mini.local by default; Fish clone is the alternative (credits). Never print or open `.env`.
- The look is "comic impact" (STYLE.md). It must not resemble AlphaReversi's green night board.
- Endings point to whambam.dev only. Don't mention how whambam was built (no AI-tool mention).
- Generated files (compositions/, index.html, youtube-chapters.txt, assets/narration/) are not edited by hand.
- AlphaReversi-Explainer is a reference for the pipeline only; do not copy its content, audio or outputs.
- Run `npx --yes hyperframes@0.8.185 check` after changes; it must show 0 errors. Look at snapshots before rendering.
- Publishing is always started by a person: run `tools/publish.py --upload` only when asked to for those videos. Never read or print anything in `.youtube/`.
