#!/usr/bin/env python3
"""Upload a finished episode to YouTube. Standard library only.

  python3 -I tools/publish.py episodes/NAME            check everything, upload nothing
  python3 -I tools/publish.py --auth                   sign in to YouTube once
  python3 -I tools/publish.py episodes/NAME --upload               upload and schedule in the next free daily slot
  python3 -I tools/publish.py episodes/NAME --upload --immediate   upload and go live now
  python3 -I tools/publish.py episodes/NAME --upload --private     upload privately, with no go-live date
  python3 -I tools/publish.py episodes/NAME --upload --at TIME     upload and schedule at an exact time
  python3 -I tools/publish.py episodes/NAME --schedule [--at TIME] schedule the latest private upload
  python3 -I tools/publish.py --queue                              show what is live and scheduled
  python3 -I tools/publish.py episodes/NAME --thumbnail            set the thumbnail on the latest upload

The slot time and timezone are in brand/publishing.json. At most one video goes live per day unless --immediate is used.

Reads episodes/NAME/publish.json. Secrets live in .youtube/, which git ignores.
"""
import base64
import datetime as dt
import hashlib
import http.server
import json
import os
import secrets
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import webbrowser
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
SECRET_DIR = Path(os.environ.get("YT_SECRET_DIR", ROOT / ".youtube"))
CLIENT = SECRET_DIR / "client_secret.json"
TOKEN = SECRET_DIR / "token.json"
API = os.environ.get("YT_API", "https://www.googleapis.com")
SCOPES = "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.force-ssl"
CHUNK = int(os.environ.get("YT_CHUNK", 8 * 1024 * 1024))


SCHEDULE = json.loads((ROOT / "brand/publishing.json").read_text())
ZONE = ZoneInfo(SCHEDULE["timezone"])


def fail(msg):
    raise SystemExit(f"STOPPED: {msg}")


def request(url, data=None, headers=None, method=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def client():
    if not CLIENT.exists():
        fail(f"missing {CLIENT}. Create a Desktop app OAuth client in Google Cloud Console and save its JSON there")
    c = json.loads(CLIENT.read_text())
    if "installed" not in c:
        fail('This OAuth client is not a "Desktop app" client, so Google rejects the sign-in with redirect_uri_mismatch. '
             'In Google Cloud Console, go to APIs & Services > Credentials, create an OAuth client ID of type "Desktop app", '
             f"download its JSON and save it as {CLIENT}")
    return c["installed"]


def save_token(t):
    SECRET_DIR.mkdir(mode=0o700, exist_ok=True)
    TOKEN.write_text(json.dumps(t))
    TOKEN.chmod(0o600)


def auth():
    c = client()
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    state = secrets.token_urlsafe(24)
    got = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            got.update(urllib.parse.parse_qsl(urllib.parse.urlparse(self.path).query))
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Signed in. You can close this tab.")

        def log_message(self, *args):
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    redirect = f"http://127.0.0.1:{server.server_port}"
    query = urllib.parse.urlencode({"client_id": c["client_id"], "redirect_uri": redirect, "response_type": "code", "scope": SCOPES,
                                    "access_type": "offline", "prompt": "select_account consent", "state": state,
                                    "code_challenge": challenge, "code_challenge_method": "S256"})
    url = f'{c["auth_uri"]}?{query}'
    print("Opening your browser. Choose the Google account that owns your YouTube channel.")
    webbrowser.open(url)
    server.handle_request()
    if got.get("state") != state or "code" not in got:
        fail("sign-in did not complete")
    body = urllib.parse.urlencode({"code": got["code"], "client_id": c["client_id"], "client_secret": c.get("client_secret", ""),
                                   "redirect_uri": redirect, "grant_type": "authorization_code", "code_verifier": verifier}).encode()
    code, _, raw = request(c["token_uri"], body, {"Content-Type": "application/x-www-form-urlencoded"})
    if code != 200:
        fail(f"token request failed with HTTP {code}")
    t = json.loads(raw)
    t["expires_at"] = time.time() + t.get("expires_in", 3600) - 60
    save_token(t)
    print("Signed in.")


def access_token():
    if os.environ.get("YT_TEST_TOKEN"):
        return os.environ["YT_TEST_TOKEN"]
    if not TOKEN.exists():
        fail("not signed in. Run: python3 -I tools/publish.py --auth")
    t = json.loads(TOKEN.read_text())
    if time.time() < t.get("expires_at", 0):
        return t["access_token"]
    c = client()
    body = urllib.parse.urlencode({"client_id": c["client_id"], "client_secret": c.get("client_secret", ""),
                                   "refresh_token": t.get("refresh_token", ""), "grant_type": "refresh_token"}).encode()
    code, _, raw = request(c["token_uri"], body, {"Content-Type": "application/x-www-form-urlencoded"})
    if code != 200:
        fail("sign-in expired. Run: python3 -I tools/publish.py --auth")
    new = json.loads(raw)
    t.update(new)
    t["expires_at"] = time.time() + new.get("expires_in", 3600) - 60
    save_token(t)
    return t["access_token"]


def parse_time(text):
    when = dt.datetime.fromisoformat(text.replace("Z", "+00:00"))
    return when.replace(tzinfo=ZONE) if when.tzinfo is None else when


def rfc3339(when):
    return when.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def show(when):
    return when.astimezone(ZONE).strftime("%a %d %b %Y, %H:%M %Z")


def next_slot(taken, now=None):
    """The first day with no video going live, at the configured time, far enough ahead for YouTube to process the upload."""
    now = now or dt.datetime.now(dt.timezone.utc)
    hour, minute = map(int, SCHEDULE["publish_time"].split(":"))
    earliest = now + dt.timedelta(minutes=int(SCHEDULE["minimum_lead_minutes"]))
    day = now.astimezone(ZONE).date()
    for _ in range(730):
        slot = dt.datetime(day.year, day.month, day.day, hour, minute, tzinfo=ZONE)
        if slot >= earliest and day not in taken:
            return slot
        day += dt.timedelta(days=1)
    fail("no free publishing day in the next two years")


def channel_videos(token):
    """Every recent video on the channel that is live or scheduled, as (when, state, id, title)."""
    mine = api("GET", "channels", token, params={"part": "contentDetails", "mine": "true"}).get("items", [])
    if not mine:
        fail("no YouTube channel found for this account")
    uploads = mine[0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, page = [], None
    for _ in range(4):
        params = {"part": "contentDetails", "playlistId": uploads, "maxResults": 50}
        if page:
            params["pageToken"] = page
        code, _h, raw = request(f"{API}/youtube/v3/playlistItems?" + urllib.parse.urlencode(params), headers={"Authorization": f"Bearer {token}"})
        if code == 404:
            break
        if code >= 300:
            fail(f"could not read the channel's uploads, HTTP {code}")
        data = json.loads(raw)
        ids += [i["contentDetails"]["videoId"] for i in data.get("items", [])]
        page = data.get("nextPageToken")
        if not page:
            break
    rows = []
    for k in range(0, len(ids), 50):
        for v in api("GET", "videos", token, params={"part": "snippet,status", "id": ",".join(ids[k:k + 50])}).get("items", []):
            st = v["status"]
            if st.get("publishAt") and st.get("privacyStatus") == "private":
                rows.append((parse_time(st["publishAt"]), "scheduled", v["id"], v["snippet"]["title"]))
            elif st.get("privacyStatus") == "public":
                rows.append((parse_time(v["snippet"]["publishedAt"]), "live", v["id"], v["snippet"]["title"]))
    return sorted(rows)


def taken_days(rows, ignore=None):
    return {r[0].astimezone(ZONE).date() for r in rows if r[2] != ignore}


def choose_time(args, rows, ignore=None):
    if "--at" in args:
        at = args[args.index("--at") + 1] if args.index("--at") + 1 < len(args) else fail("--at needs a time, such as 2026-12-01T09:00")
        when = parse_time(at)
        if when <= dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=int(SCHEDULE["minimum_lead_minutes"])):
            fail(f'--at must be at least {SCHEDULE["minimum_lead_minutes"]} minutes in the future')
        if when.astimezone(ZONE).date() in taken_days(rows, ignore):
            fail(f"another video already goes live on {when.astimezone(ZONE).date()}. Pick another day, or use --immediate")
        return when
    return next_slot(taken_days(rows, ignore))


def queue():
    rows = channel_videos(access_token())
    now = dt.datetime.now(dt.timezone.utc)
    print("Live (latest 5):")
    for when, _, vid, title in [r for r in rows if r[1] == "live"][-5:]:
        print(f"  {show(when)}  {title}  https://youtu.be/{vid}")
    print("Scheduled:")
    upcoming = [r for r in rows if r[1] == "scheduled" and r[0] > now]
    for when, _, vid, title in upcoming:
        print(f"  {show(when)}  {title}  https://youtu.be/{vid}")
    if not upcoming:
        print("  nothing scheduled")
    print(f"Next free slot: {show(next_slot(taken_days(rows)))}")


def schedule_latest(ep, args):
    log = ROOT / "ledger/uploads.json"
    rows = [r for r in json.loads(log.read_text()) if r["episode"] == ep.name] if log.exists() else []
    if not rows:
        fail("this episode has not been uploaded yet")
    vid, token = rows[-1]["video_id"], access_token()
    items = api("GET", "videos", token, params={"part": "status", "id": vid}).get("items", [])
    if not items:
        fail(f"video {vid} was not found on this channel")
    st = items[0]["status"]
    if st.get("privacyStatus") != "private":
        fail(f"https://youtu.be/{vid} is already {st.get('privacyStatus')}. YouTube can only schedule private videos that have never been public")
    when = choose_time(args, channel_videos(token), ignore=vid)
    P = json.loads((ep / "publish.json").read_text())
    api("PUT", "videos", token, {"id": vid, "status": {"privacyStatus": "private", "publishAt": rfc3339(when), "selfDeclaredMadeForKids": False, "embeddable": True, "publicStatsViewable": True, "license": "youtube",
                                                        "containsSyntheticMedia": bool(P.get("synthetic_voice", True))}}, {"part": "status"})
    back = api("GET", "videos", token, params={"part": "status", "id": vid})["items"][0]["status"]
    if not back.get("publishAt"):
        fail("YouTube did not save the go-live time")
    print(f"Scheduled https://youtu.be/{vid} to go live {show(parse_time(back['publishAt']))}")


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True)
    d = json.loads(out.stdout)
    return d["streams"][0]["width"], d["streams"][0]["height"], float(d["format"]["duration"])


def tag_length(tags):
    return sum(len(t) + (2 if " " in t else 0) for t in tags) + max(0, len(tags) - 1)


def load(ep):
    if not (ep / "publish.json").exists():
        fail(f"{ep.name} has no publish.json yet")
    P = json.loads((ep / "publish.json").read_text())
    E = json.loads((ep / "episode.json").read_text())
    title, tags = P["title"], P.get("tags", [])
    description = P["description"].replace("{repo_url}", E["repo_url"])
    chapters = ep / "youtube-chapters.txt"
    if chapters.exists():
        description += "\n\nChapters\n" + chapters.read_text().strip()
    video = ep / P.get("video", f"out/{ep.name}.mp4")
    privacy = P.get("privacy", "private")
    problems = []
    if len(title) > 100 or "<" in title or ">" in title:
        problems.append("title must be 100 characters or fewer, without < or >")
    if len(description.encode()) > 5000 or "<" in description or ">" in description:
        problems.append("description must be 5000 bytes or fewer, without < or >")
    if E["repo_url"] not in description:
        problems.append("description must contain the full GitHub URL")
    if tag_length(tags) > 500:
        problems.append("tags exceed YouTube's 500 character limit")
    if privacy not in ("private", "unlisted", "public"):
        problems.append("privacy must be private, unlisted or public")
    if video.exists() and E["format"] == "vertical":
        w, h, secs = probe(video)
        if h <= w or secs > 180:
            problems.append("a Short must be vertical and 3 minutes or shorter")
        if "#shorts" not in (title + description).lower():
            problems.append("a Short should include #Shorts in its title or description")
    body = {"snippet": {"title": title, "description": description, "tags": tags, "categoryId": str(P.get("category", 28)), "defaultLanguage": "en", "defaultAudioLanguage": "en"},
            "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False, "containsSyntheticMedia": bool(P.get("synthetic_voice", True)), "embeddable": True}}
    return P, E, body, video, problems


def api(method, path, token, payload=None, params=None):
    url = f"{API}/youtube/v3/{path}" + ("?" + urllib.parse.urlencode(params) if params else "")
    data = json.dumps(payload).encode() if payload is not None else None
    code, _, raw = request(url, data, {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}, method)
    if code >= 300:
        fail(f"{method} {path} failed with HTTP {code}: {raw[:300].decode(errors='replace')}")
    return json.loads(raw) if raw else {}


def upload_file(video, body, token):
    size = video.stat().st_size
    url = f"{API}/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"
    code, headers, raw = request(url, json.dumps(body).encode(), {"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8",
                                                                   "X-Upload-Content-Length": str(size), "X-Upload-Content-Type": "video/mp4"}, "POST")
    location = next((v for k, v in headers.items() if k.lower() == "location"), None)
    if code != 200 or not location:
        fail(f"could not start the upload, HTTP {code}: {raw[:300].decode(errors='replace')}")
    sent, tries = 0, 0
    with video.open("rb") as f:
        while True:
            f.seek(sent)
            part = f.read(CHUNK)
            rng = f"bytes {sent}-{sent + len(part) - 1}/{size}"
            code, headers, raw = request(location, part, {"Authorization": f"Bearer {token}", "Content-Type": "video/mp4", "Content-Range": rng}, "PUT")
            if code in (200, 201):
                return json.loads(raw)
            if code == 308:
                got = next((v for k, v in headers.items() if k.lower() == "range"), None)
                sent = int(got.split("-")[1]) + 1 if got else sent
                tries = 0
                print(f"  uploaded {sent * 100 // size}%", flush=True)
                continue
            if code in (500, 502, 503, 504) and tries < 6:
                tries += 1
                time.sleep(2 ** tries)
                continue
            fail(f"upload failed with HTTP {code}: {raw[:300].decode(errors='replace')}")


def set_thumbnail(video_id, path, token):
    if path.stat().st_size > 2 * 1024 * 1024:
        fail("thumbnails must be 2 MB or smaller")
    url = f"{API}/upload/youtube/v3/thumbnails/set?videoId={video_id}&uploadType=media"
    kind = "image/png" if path.suffix == ".png" else "image/jpeg"
    code, _, raw = request(url, path.read_bytes(), {"Authorization": f"Bearer {token}", "Content-Type": kind}, "POST")
    if code >= 300:
        hint = " Custom thumbnails need a phone-verified channel: https://www.youtube.com/verify" if code == 403 else ""
        print(f"WARNING: thumbnail not set, HTTP {code}: {raw[:200].decode(errors='replace')}{hint}")
        return False
    print("Thumbnail set.")
    return True


def captions(video_id, path, token):
    boundary = uuid.uuid4().hex
    meta = json.dumps({"snippet": {"videoId": video_id, "language": "en", "name": "English"}})
    body = (f"--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{meta}\r\n--{boundary}\r\nContent-Type: application/octet-stream\r\n\r\n").encode() + path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    code, _, raw = request(f"{API}/upload/youtube/v3/captions?uploadType=multipart&part=snippet", body, {"Authorization": f"Bearer {token}", "Content-Type": f"multipart/related; boundary={boundary}"}, "POST")
    if code >= 300:
        print(f"  WARNING: captions not added, HTTP {code}: {raw[:200].decode(errors='replace')}")


def playlist(video_id, title, token):
    found = api("GET", "playlists", token, params={"part": "snippet", "mine": "true", "maxResults": 50}).get("items", [])
    pid = next((p["id"] for p in found if p["snippet"]["title"] == title), None)
    if not pid:
        pid = api("POST", "playlists", token, {"snippet": {"title": title}, "status": {"privacyStatus": "private"}}, {"part": "snippet,status"})["id"]
    api("POST", "playlistItems", token, {"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": video_id}}}, {"part": "snippet"})


def main():
    args = sys.argv[1:]
    if "--auth" in args:
        return auth()
    if "--queue" in args:
        return queue()
    if not args:
        raise SystemExit(__doc__)
    ep = Path(args[0]).resolve()
    P, E, body, video, problems = load(ep)
    if "--thumbnail" in args:
        log = ROOT / "ledger/uploads.json"
        rows = [r for r in json.loads(log.read_text()) if r["episode"] == ep.name] if log.exists() else []
        if not rows:
            fail("this episode has not been uploaded yet")
        path = ep / P.get("thumbnail", "out/thumbnail.png")
        if not path.exists():
            fail('no thumbnail yet: set "thumbnail" in publish.json')
        print(f'Setting the thumbnail on https://youtu.be/{rows[-1]["video_id"]}')
        sys.exit(0 if set_thumbnail(rows[-1]["video_id"], path, access_token()) else 1)
    if "--schedule" in args:
        return schedule_latest(ep, args)
    modes = [m for m in ("--immediate", "--private", "--at") if m in args]
    if len(modes) > 1:
        fail("use only one of --immediate, --private and --at")
    print(f'Title:    {body["snippet"]["title"]}')
    body["status"].pop("publishAt", None)
    if "--immediate" in args:
        body["status"]["privacyStatus"] = "public"
        print("Go-live:  immediately on upload")
    elif "--private" in args:
        body["status"]["privacyStatus"] = "private"
        print("Go-live:  none, stays private")
    else:
        body["status"]["privacyStatus"] = "private"
        try:
            when = choose_time(args, channel_videos(access_token()))
            body["status"]["publishAt"] = rfc3339(when)
            print(f"Go-live:  {show(when)}")
        except SystemExit as e:
            if "--upload" in args:
                raise
            print(f"Go-live:  next free daily slot ({e})")
    print(f'Synthetic voice disclosed: {"yes" if body["status"]["containsSyntheticMedia"] else "no"}')
    print(f"Video:    {video.relative_to(ROOT)} {'(found)' if video.exists() else '(NOT FOUND)'}")
    for p in problems:
        print("PROBLEM: " + p)
    if "--upload" not in args:
        print("Checked only. Nothing was uploaded.")
        sys.exit(1 if problems else 0)
    if problems:
        fail("fix the problems above first")
    if E.get("draft"):
        fail('this episode is still a draft. Remove "draft" from episode.json after final approval')
    if not video.exists():
        fail("the final video has not been rendered")
    token = access_token()
    made = upload_file(video, body, token)
    vid = made["id"]
    print(f"Uploaded: https://youtu.be/{vid}")
    if "publishAt" in body["status"]:
        print(f'Goes live {show(parse_time(body["status"]["publishAt"]))}')
    wanted, actual = body["status"]["privacyStatus"], made.get("status", {}).get("privacyStatus")
    if actual and actual != wanted:
        print(f"WARNING: YouTube set this video to {actual}, not {wanted}. Change it in YouTube Studio.")
    for key, fn in (("thumbnail", set_thumbnail), ("captions", captions)):
        if P.get(key) and (ep / P[key]).exists():
            fn(vid, ep / P[key], token)
    if P.get("playlist"):
        playlist(vid, P["playlist"], token)
    log = ROOT / "ledger/uploads.json"
    rows = json.loads(log.read_text()) if log.exists() else []
    rows.append({"episode": ep.name, "video_id": vid, "privacy": actual or wanted, "publish_at": body["status"].get("publishAt"), "uploaded": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
    log.write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    main()
