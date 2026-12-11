"""Voicebox (local TTS app) client. REST API, no key. Default http://127.0.0.1:17493; episode.json voice.voicebox.url overrides."""
import json
import os
import time
import urllib.error
import urllib.request

BASE = os.environ.get("VOICEBOX_URL", "http://127.0.0.1:17493")


def _req(method, path, body=None, raw=False, timeout=600):
    data = json.dumps(body).encode() if body is not None else None
    h = {"Content-Type": "application/json"} if body is not None else {}
    r = urllib.request.Request(BASE + path, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            b = resp.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Voicebox {method} {path}: {e.code} {e.read()[:300]!r}")
    return b if raw else json.loads(b)


def health():
    return _req("GET", "/health", timeout=10)


def profile_id(name):
    for p in _req("GET", "/profiles", timeout=10):
        if p["name"].lower() == name.lower() or p["id"] == name:
            return p["id"]
    raise RuntimeError(f"no Voicebox profile named {name!r}")


def generate(text, profile, engine="qwen", seed=None, language="en", **extra):
    """Returns (wav_bytes, duration_seconds, generation_id). Blocks until done."""
    body = {"profile_id": profile_id(profile), "text": text, "language": language, "engine": engine, **extra}
    if seed is not None:
        body["seed"] = seed
    gid = _req("POST", "/generate", body)["id"]
    for _ in range(3600):
        h = _req("GET", f"/history/{gid}", timeout=30)
        if h.get("status") == "completed":
            return _req("GET", f"/audio/{gid}", raw=True), h.get("duration"), gid
        if h.get("status") in ("failed", "error", "cancelled"):
            raise RuntimeError(f"Voicebox generation {gid} {h.get('status')}: {h.get('error')}")
        time.sleep(1)
    raise RuntimeError(f"Voicebox generation {gid} timed out")


def unload():
    """Free the TTS model's memory before a render."""
    return _req("POST", "/models/unload", {})
