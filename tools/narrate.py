#!/usr/bin/env python3
"""Narrate an episode from SCRIPT.md, with the voice in episode.json "voice" (falls back to brand/voice.json).

  python3 -I tools/narrate.py episodes/01-whambam-explainer [--scenes s03,s11] [--force]
  python3 -I tools/narrate.py episodes/01-whambam-explainer --align-only s03     # re-time an existing wav, no TTS
  python3 -I tools/narrate.py episodes/01-whambam-explainer --scenes s01 --sample # voice sample of a draft (only when the user asks)

provider "voicebox": the local Voicebox app (free; tools/voicebox.py). provider "fish": Fish Audio (credits; tools/fish.py, key in .env).
Each scene is cut at sentence ends into requests of up to max_request_chars, so a take holds several sentences (fewer jumps in
diction). Every take is transcribed with HyperFrames' whisper (base.en) and compared with the script; a poor take is retried with
the next seed (Voicebox only). The same transcript gives word-level times in assets/narration/<id>.json for captions and cues.
Refuses to run on a draft episode: no narration until the script is approved.
"""
import difflib
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import wave
from array import array
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import script  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
EP = Path(sys.argv[1]).resolve()
args = sys.argv[2:]
FORCE = "--force" in args
ONLY = set(args[args.index("--scenes") + 1].split(",")) if "--scenes" in args else None
ALIGN_ONLY = args[args.index("--align-only") + 1] if "--align-only" in args else None
E = json.loads((EP / "episode.json").read_text())
SAMPLE = "--sample" in args  # the user approved narrating these scenes of a draft as a voice sample (use with --scenes)
if E.get("draft") and not ALIGN_ONLY and not (SAMPLE and ONLY):
    sys.exit('This episode is a draft. No narration until the script is approved: remove "draft" from episode.json, then run narrate.py '
             '(or narrate a sample the user asked for: --scenes s01 --sample).')
V = {**json.loads((ROOT / "brand" / "voice.json").read_text()), **E.get("voice", {})}
PROVIDER = V.get("provider", "voicebox")
P = V[PROVIDER] if isinstance(V.get(PROVIDER), dict) else {}
SEED = int(P.get("seed", 11))
TEMPO = float(V.get("tempo", 1.0))
GAP = float(V.get("gap", 0.3))
PRON = V.get("pronounce", {})
MAXREQ = int(V.get("max_request_chars", 650))
MINCOV = float(V.get("min_coverage", 0.80))
STYLE = V.get("style_tags", [])       # Fish only, e.g. ["[excited storyteller, animated]", "[emphatic, punchy]"]
TTS_PARAMS = V.get("tts_params", {})  # Fish only, e.g. {"temperature": 0.85, "top_p": 0.8}
OUT = EP / "assets" / "narration"
OUT.mkdir(parents=True, exist_ok=True)
TMP = OUT / ".tmp"
SCRIPT = script.load(EP)

if PROVIDER == "voicebox":
    import voicebox as vb
    if P.get("url"):
        vb.BASE = P["url"]
elif PROVIDER == "fish":
    import fish
else:
    sys.exit(f"unknown voice provider {PROVIDER!r}")


def tts(text, seed):
    if PROVIDER == "voicebox":
        extra = {"model_size": P["model_size"]} if P.get("model_size") else {}
        wav, _, _ = vb.generate(text, P["profile"], engine=P.get("engine", "qwen"), seed=seed, **extra)
        return wav
    if STYLE:  # Fish S2 style tags: one bracketed direction before each sentence, rotating through the list
        text = " ".join(f"{STYLE[k % len(STYLE)]} {x}" for k, x in enumerate(sentences(text)))
    return fish.call("POST", "/v1/tts", body={"text": text, "reference_id": P["voice_id"], "format": "wav",
                                              "prosody": {"speed": P.get("speed", 1.0)}, "latency": "normal", **TTS_PARAMS},
                     headers={"model": P["model"]}, raw=True)


def sentences(text):
    return [p for p in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'\[])", text) if p]


def requests(sents):
    groups, cur = [], []
    for s in sents:
        if cur and len(" ".join(cur + [s])) > MAXREQ:
            groups.append(cur)
            cur = []
        cur.append(s)
    if cur:
        groups.append(cur)
    return groups


def speak_text(s):
    for a, b in PRON.items():
        s = re.sub(r"(?<![\w-])" + re.escape(a) + r"(?![\w-])", b, s)
    return s


def pcm(wav_bytes):
    w = wave.open(io.BytesIO(wav_bytes))
    if w.getnchannels() != 1 or w.getsampwidth() != 2:
        raise SystemExit("expected 16-bit mono wav from the TTS provider")
    a = array("h")
    a.frombytes(w.readframes(w.getnframes()))
    return a, w.getframerate()


def trim(a, sr, thresh=350, keep=0.05):
    i, j = 0, len(a)
    while i < j and abs(a[i]) < thresh:
        i += 1
    while j > i and abs(a[j - 1]) < thresh:
        j -= 1
    k = int(keep * sr)
    return a[max(0, i - k): min(len(a), j + k)]


def write_wav(path, a, sr):
    w = wave.open(str(path), "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(a.tobytes())
    w.close()


def wav_duration(path):
    w = wave.open(str(path))
    return w.getnframes() / w.getframerate()


def norm(w):
    return re.sub(r"[^a-z0-9']+", "", w.lower())


def transcribe(wav_path):
    TMP.mkdir(exist_ok=True)
    r = subprocess.run(["npx", "--yes", "hyperframes@0.8.185", "transcribe", str(wav_path), "--dir", str(TMP), "--model", "base.en",
                        "--language", "en", "--json"], capture_output=True, text=True, timeout=900)
    info = next((json.loads(l) for l in r.stdout.splitlines() if l.startswith("{") and "transcriptPath" in l), {})
    if not info.get("transcriptPath"):
        raise RuntimeError(f"transcribe failed: {r.stdout[-300:]} {r.stderr[-300:]}")
    return json.loads(Path(info["transcriptPath"]).read_text())


def align(script_words, asr):
    """Time every script word: matched words take the transcript's times, the rest are interpolated."""
    a = [norm(w) for w in script_words]
    b = [norm(w["text"]) for w in asr]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    start, end, matched, n = [None] * len(a), [None] * len(a), [False] * len(a), 0
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            start[blk.a + k], end[blk.a + k] = asr[blk.b + k]["start"], asr[blk.b + k]["end"]
            matched[blk.a + k] = True
            n += 1
    last_t = asr[-1]["end"] if asr else 0.0
    i = 0
    while i < len(a):
        if start[i] is not None:
            i += 1
            continue
        j = i
        while j < len(a) and start[j] is None:
            j += 1
        t0 = end[i - 1] if i > 0 else 0.0
        t1 = start[j] if j < len(a) else last_t
        L = [len(script_words[k]) + 1 for k in range(i, j)]
        acc = 0
        for k in range(i, j):
            start[k] = t0 + (t1 - t0) * acc / sum(L)
            acc += L[k - i]
            end[k] = t0 + (t1 - t0) * acc / sum(L)
        i = j
    words = [{"i": k, "text": script_words[k], "start": round(start[k], 3), "end": round(end[k], 3), "matched": matched[k]} for k in range(len(a))]
    return words, (n / len(a) if a else 1.0)


def save(sid, text, wav_path, sig, extra):
    words, cov = align(text.split(" "), transcribe(wav_path))
    dur = wav_duration(wav_path)
    data = {"sig": sig, "provider": PROVIDER, "duration": round(dur, 3), "coverage": round(cov, 3), "words": words, **extra}
    (OUT / f"{sid}.json").write_text(json.dumps(data, indent=1))
    print(f"{sid}: {dur:.1f}s, {len(words) / dur * 60:.0f} wpm, transcript coverage {cov:.0%}", flush=True)


if ALIGN_ONLY:
    text = SCRIPT[ALIGN_ONLY]["vo"]
    save(ALIGN_ONLY, text, OUT / f"{ALIGN_ONLY}.wav", hashlib.sha1(text.encode()).hexdigest(), {"aligned_only": True})
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(0)

for s in E["scenes"]:
    sid = s["id"]
    if ONLY and sid not in ONLY:
        continue
    text = SCRIPT[sid]["vo"]
    sig = hashlib.sha1(json.dumps([text, PROVIDER, P, TEMPO, GAP, PRON, MAXREQ, STYLE, TTS_PARAMS], sort_keys=True).encode()).hexdigest()
    jpath = OUT / f"{sid}.json"
    if not FORCE and jpath.exists() and json.loads(jpath.read_text()).get("sig") == sig and (OUT / f"{sid}.wav").exists():
        print(f"{sid}: up to date")
        continue
    groups = requests(sentences(text))
    chunks, sr = [], 24000
    for gi, group in enumerate(groups):
        gtext = " ".join(group)
        best = None
        for attempt in range(4 if PROVIDER == "voicebox" else 1):
            a, sr = pcm(tts(speak_text(gtext), SEED + attempt))
            a = trim(a, sr)
            TMP.mkdir(exist_ok=True)
            tmpwav = TMP / f"{sid}-{gi}.wav"
            write_wav(tmpwav, a, sr)
            _, cov = align(gtext.split(" "), transcribe(tmpwav))
            if best is None or cov > best[0]:
                best = (cov, a)
            print(f"  {sid} take {gi + 1}/{len(groups)}: seed {SEED + attempt}, {len(gtext)} chars, {len(a) / sr:.1f}s, transcript match {cov:.0%}", flush=True)
            if cov >= MINCOV - (0.15 if re.search(r"\d", gtext) else 0):  # figures may be transcribed as words
                break
        if best[0] < MINCOV - 0.15:
            print(f"  {sid} take {gi + 1}: WARNING kept the best take ({best[0]:.0%} match): {gtext[:60]}")
        chunks.append(best[1])
    allp, pad = array("h"), array("h", [0] * int(GAP * sr))
    for k, c in enumerate(chunks):
        allp.extend(c)
        if k < len(chunks) - 1:
            allp.extend(pad)
    wp = OUT / f"{sid}.wav"
    write_wav(wp, allp, sr)
    if abs(TEMPO - 1.0) >= 0.005:
        tmp = wp.with_suffix(".tmp.wav")
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(wp), "-filter:a", f"atempo={TEMPO}", str(tmp)], check=True)
        tmp.replace(wp)
    save(sid, text, wp, sig, {"requests": len(chunks)})
shutil.rmtree(TMP, ignore_errors=True)
