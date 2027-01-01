"""한 번에 유튜브, 인스타그램, 페이스북에 올린다.

python3 publish/publish.py pack    2027-01-01   완성 파일을 publish/media/ 로 모은다
python3 publish/publish.py preview 2027-01-01   올릴 내용을 한글로 보여 주고 확인 번호를 만든다
python3 publish/publish.py go                   publish/go.json 에 적힌 대로 실행한다 (깃허브 서버에서 실행)

토큰은 환경 변수로만 받고 화면과 파일에는 남기지 않는다.
"""
import hashlib, json, mimetypes, os, pathlib, re, shutil, sys, time, uuid
import urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = pathlib.Path(os.environ.get("OUTSHOT_DIR", HERE))  # 시험할 때만 바꾼다
KST = timezone(timedelta(hours=9))
SECRETS = ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN", "META_PAGE_TOKEN")
CHANNEL = "Outshot FC"  # 다른 채널이나 페이지에 연결되면 올리지 않는다
V = "v27.0"
GRAPH = os.environ.get("GRAPH_URL", "https://graph.facebook.com")
GRAPH_VIDEO = os.environ.get("GRAPH_VIDEO_URL", "https://graph-video.facebook.com")
RUPLOAD = os.environ.get("RUPLOAD_URL", "https://rupload.facebook.com")
YT = os.environ.get("YT_URL", "https://www.googleapis.com")
OAUTH = os.environ.get("OAUTH_URL", "https://oauth2.googleapis.com/token")
WAIT = float(os.environ.get("POLL_SECONDS", "10"))
NAMES = {"youtube": "유튜브", "instagram": "인스타그램", "facebook": "페이스북"}


class Fail(Exception):
    """확실히 올라가지 않은 실패. 다시 실행해도 된다."""


class Unsure(Exception):
    """올라갔는지 알 수 없는 실패. 사람이 채널을 확인해야 한다."""


def clean(text):
    for k in SECRETS:
        if os.environ.get(k): text = text.replace(os.environ[k], "***")
    return re.sub(r"(ya29\.|EAA|1//)[\w\-.]+", "***", text)


def call(url, data=None, headers=None, method=None, timeout=300):
    """(본문 JSON, 응답 헤더). 4xx는 Fail, 그 밖의 실패는 Unsure."""
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(); return (json.loads(body) if body.strip().startswith(b"{") else {}), r.headers
    except urllib.error.HTTPError as e:
        raw = e.read().decode(errors="replace")
        try:
            err = json.loads(raw).get("error"); msg = err.get("error_user_msg") or err.get("message") if isinstance(err, dict) else raw
        except (ValueError, AttributeError): msg = raw
        raise (Fail if 400 <= e.code < 500 else Unsure)(clean(f"{e.code} {str(msg)[:300]}")) from None
    except (OSError, ValueError) as e:
        raise Unsure(clean(f"연결 문제: {e}")) from None


def tries(f, n=3):
    """여러 번 해도 게시물이 생기지 않는 준비 단계만 이걸로 다시 시도한다."""
    for k in range(n):
        try: return f()
        except Unsure as e:
            if k == n - 1: raise Fail(str(e)) from None
            time.sleep(WAIT * (k + 1))


# ---------- 작업 파일 ----------
def load(job_id):
    if not re.fullmatch(r"[\w-]+", job_id): sys.exit("작업 이름이 잘못됐습니다")
    return json.loads((WORK / "jobs" / f"{job_id}.json").read_text())


def media(job): return WORK / "media" / job["id"]


def files(post):
    out = []
    for ch in NAMES:
        p = post.get(ch) or {}
        out += [p[k] for k in ("video", "thumb", "srt") if p.get(k)] + p.get("images", [])
    return list(dict.fromkeys(out))


def strings(x):
    if isinstance(x, str): yield x
    elif isinstance(x, dict):
        for v in x.values(): yield from strings(v)
    elif isinstance(x, list):
        for v in x: yield from strings(v)


def stamp(job):
    """글이나 파일이 한 글자라도 바뀌면 달라지는 확인 번호."""
    h = hashlib.sha256(json.dumps(job, sort_keys=True, ensure_ascii=False).encode())
    for f in sorted({f for p in job["posts"] for f in files(p)}):
        h.update(f.encode()); h.update(hashlib.sha256((media(job) / f).read_bytes()).digest())
    return h.hexdigest()[:8]


def problems(job):
    bad = []; banned = json.loads((ROOT / "banned.json").read_text())
    texts = list(strings(job)) + [f.read_text() for f in media(job).glob("*.srt")]
    bad += [f"금지어: {m.group(0)}" for t in texts for w in banned if (m := re.search(w, t, re.I))]
    for p in job["posts"]:
        for f in files(p):
            if not (media(job) / f).is_file(): bad.append(f"{p['name']}: 파일이 없습니다 ({f})")
        if y := p.get("youtube"):
            if len(y["title"]) > 100: bad.append(f"{p['name']}: 유튜브 제목이 100자를 넘습니다")
            if len(y["description"].encode()) > 5000: bad.append(f"{p['name']}: 유튜브 설명이 너무 깁니다")
            if re.search("[<>]", y["title"] + y["description"]): bad.append(f"{p['name']}: 유튜브에는 < > 를 쓸 수 없습니다")
            if len(",".join(y.get("tags", []))) > 450: bad.append(f"{p['name']}: 유튜브 태그가 너무 깁니다")
        if i := p.get("instagram"):
            if len(i["text"]) > 2200 or i["text"].count("#") > 30: bad.append(f"{p['name']}: 인스타그램 본문이 너무 깁니다")
            if i["kind"] == "carousel" and not 2 <= len(i["images"]) <= 20: bad.append(f"{p['name']}: 캐러셀은 2장에서 20장까지입니다")
            if "{youtube}" in i["text"]: bad.append(f"{p['name']}: 인스타그램 본문 주소는 눌리지 않습니다")
            for f in i.get("images", []):
                if (media(job) / f).is_file() and (media(job) / f).read_bytes()[:3] != b"\xff\xd8\xff": bad.append(f"{f}: 인스타그램 사진은 JPG만 됩니다")
    return list(dict.fromkeys(bad))


# ---------- 기록 ----------
class Log:
    """올린 것을 적어 두어 같은 게시물이 두 번 올라가지 않게 한다."""
    def __init__(self, job_id):
        self.path = WORK / "done" / f"{job_id}.json"
        self.d = json.loads(self.path.read_text()) if self.path.exists() else {}

    def set(self, key, state=None, **kw):
        if state is None: self.d.pop(key, None)
        else: self.d[key] = {"state": state, "at": datetime.now(KST).strftime("%Y-%m-%d %H:%M"), **kw}
        self.path.parent.mkdir(exist_ok=True); self.path.write_text(json.dumps(self.d, ensure_ascii=False, indent=1) + "\n")

    def commit(self, key, f):
        """되돌릴 수 없는 마지막 호출. 실행이 중간에 끊겨도 '모름'으로 남는다."""
        self.set(key, "unsure", note="채널에서 올라갔는지 확인하세요")
        try: return f()
        except Fail: self.set(key); raise


# ---------- 유튜브 ----------
class YouTube:
    def __init__(self):
        q = {"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"], "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}
        r, _ = tries(lambda: call(OAUTH, urllib.parse.urlencode(q).encode()))
        self.h = {"Authorization": "Bearer " + r["access_token"]}

    def who(self):
        r, _ = tries(lambda: call(YT + "/youtube/v3/channels?part=snippet&mine=true", headers=self.h))
        if not r.get("items"): raise Fail("이 구글 계정에 유튜브 채널이 없습니다")
        return r["items"][0]["snippet"]["title"]

    def post(self, p, m, log, key, **_):
        data = (m / p["video"]).read_bytes()
        meta = {"snippet": {"title": p["title"], "description": p["description"], "tags": p.get("tags", []), "categoryId": "17", "defaultLanguage": "en", "defaultAudioLanguage": "en"},
                "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}
        url = YT + "/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status&notifySubscribers=" + ("false" if p.get("short") else "true")
        _, h = tries(lambda: call(url, json.dumps(meta).encode(), {**self.h, "Content-Type": "application/json", "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(data))}))
        vid = log.commit(key, lambda: self.send(h["Location"], data))
        warn = []
        for name, f in (("섬네일", self.thumb), ("자막", self.caption), ("재생목록", self.playlist)):
            try: f(p, m, vid)
            except (Fail, Unsure) as e: warn.append(f"{name} 실패: {e}")
        return {"url": f"https://youtu.be/{vid}", **({"warn": warn} if warn else {})}

    def send(self, url, data):
        """끊기면 받은 데까지 물어보고 이어서 보낸다."""
        start = 0
        for k in range(5):
            try:
                r, _ = call(url, data[start:], {**self.h, "Content-Type": "video/mp4", "Content-Range": f"bytes {start}-{len(data) - 1}/{len(data)}"}, "PUT", 900)
                return r["id"]
            except Unsure as e: err = e
            time.sleep(WAIT * (k + 1))
            req = urllib.request.Request(url, data=b"", headers={**self.h, "Content-Range": f"bytes */{len(data)}"}, method="PUT")
            try:
                with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read())["id"]
            except urllib.error.HTTPError as e:
                if e.code == 308: start = int(e.headers["Range"].split("-")[1]) + 1 if e.headers.get("Range") else 0
                elif e.code < 500: raise Unsure(f"업로드 연결이 끊겼습니다 ({e.code})") from None
            except OSError: pass
        raise err

    def thumb(self, p, m, vid):
        if not p.get("thumb"): return
        f = m / p["thumb"]
        tries(lambda: call(f"{YT}/upload/youtube/v3/thumbnails/set?videoId={vid}&uploadType=media", f.read_bytes(), {**self.h, "Content-Type": mimetypes.guess_type(f.name)[0]}))

    def caption(self, p, m, vid):
        if not p.get("srt"): return
        b = uuid.uuid4().hex; meta = {"snippet": {"videoId": vid, "language": "en", "name": "English"}}
        body = f"--{b}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{json.dumps(meta)}\r\n--{b}\r\nContent-Type: application/octet-stream\r\n\r\n".encode() + (m / p["srt"]).read_bytes() + f"\r\n--{b}--".encode()
        call(YT + "/upload/youtube/v3/captions?uploadType=multipart&part=snippet", body, {**self.h, "Content-Type": f"multipart/related; boundary={b}"})

    def playlist(self, p, m, vid):
        if not (name := p.get("playlist")): return
        r, _ = tries(lambda: call(YT + "/youtube/v3/playlists?part=snippet&mine=true&maxResults=50", headers=self.h))
        pid = next((x["id"] for x in r.get("items", []) if x["snippet"]["title"] == name), None); j = {**self.h, "Content-Type": "application/json"}
        if not pid: pid = call(YT + "/youtube/v3/playlists?part=snippet,status", json.dumps({"snippet": {"title": name}, "status": {"privacyStatus": "public"}}).encode(), j)[0]["id"]
        call(YT + "/youtube/v3/playlistItems?part=snippet", json.dumps({"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": vid}}}).encode(), j)


# ---------- 인스타그램과 페이스북 ----------
class Meta:
    def __init__(self):
        self.t = os.environ["META_PAGE_TOKEN"]; self.h = {"Authorization": "Bearer " + self.t}
        r = self.get("me?fields=id,name,instagram_business_account{id,username}")
        self.page, self.name, self.ig = r["id"], r["name"], r.get("instagram_business_account")

    def get(self, path): return tries(lambda: call(f"{GRAPH}/{V}/{path}", headers=self.h))[0]

    def send(self, path, host=GRAPH, **q): return call(f"{host}/{V}/{path}", urllib.parse.urlencode(q).encode(), self.h)[0]

    def upload(self, url, f):
        data = f.read_bytes(); h = {"Authorization": "OAuth " + self.t, "offset": "0", "file_size": str(len(data)), "Content-Type": "application/octet-stream"}
        if not tries(lambda: call(url, data, h))[0].get("success"): raise Fail("영상 파일을 보내지 못했습니다")

    def link(self, path, field):
        try: return self.get(f"{path}?fields={field}").get(field)
        except Fail: return None


class Instagram:
    def __init__(self, meta):
        self.m = meta
        if not meta.ig: raise Fail("페이스북 페이지에 인스타그램 프로페셔널 계정이 연결돼 있지 않습니다")
        self.id = meta.ig["id"]

    def who(self): return "@" + self.m.ig.get("username", self.id)

    def ready(self, cid):
        for _ in range(60):
            s = self.m.get(f"{cid}?fields=status_code,status")
            if s.get("status_code") == "FINISHED": return
            if s.get("status_code") in ("ERROR", "EXPIRED"): raise Fail(clean(f"인스타그램이 파일을 처리하지 못했습니다: {s.get('status')}"))
            time.sleep(WAIT)
        raise Fail("인스타그램 처리가 너무 오래 걸립니다")

    def post(self, p, m, log, key, url=None, **_):
        make = lambda **q: tries(lambda: self.m.send(f"{self.id}/media", **q))["id"]
        if p["kind"] == "reel":
            reel = dict(media_type="REELS", caption=p["text"], is_ai_generated="true", thumb_offset=p.get("cover_ms", 0))
            cid = make(upload_type="resumable", **reel)
            try: self.m.upload(f"{RUPLOAD}/ig-api-upload/{V}/{cid}", m / p["video"])
            except Fail as e:  # 긴 영상은 보내는 도중 처리 시간이 넘어 거절되기도 한다. 아직 게시 전이라 공개 주소로 새로 만들어도 겹치지 않는다
                if "ProcessingFailedError" not in str(e) or not url: raise
                cid = make(video_url=url(p["video"]), **reel)
        else:
            kids = [make(image_url=url(f), is_carousel_item="true") for f in p["images"]]
            for k in kids: self.ready(k)
            cid = make(media_type="CAROUSEL", children=",".join(kids), caption=p["text"])
        self.ready(cid)
        r = log.commit(key, lambda: self.m.send(f"{self.id}/media_publish", creation_id=cid))
        return {"url": self.m.link(r["id"], "permalink") or "인스타그램 앱에서 확인"}


class Facebook:
    def __init__(self, meta): self.m = meta

    def who(self): return self.m.name

    def post(self, p, m, log, key, url=None, youtube=None, **_):
        text = p["text"]; page = self.m.page
        if "{youtube}" in text:
            if not youtube: raise Fail("본문에 넣을 유튜브 주소가 아직 없습니다. 전체 영상을 먼저 올려야 합니다")
            text = text.replace("{youtube}", youtube)
        if p["kind"] == "photos":
            ids = [tries(lambda f=f: self.m.send(f"{page}/photos", url=url(f), published="false"))["id"] for f in p["images"]]
            q = {f"attached_media[{i}]": json.dumps({"media_fbid": x}) for i, x in enumerate(ids)}
            r = log.commit(key, lambda: self.m.send(f"{page}/feed", message=text, **q)); return {"url": f"https://www.facebook.com/{r['id']}"}
        if p["kind"] == "reel":
            r = tries(lambda: self.m.send(f"{page}/video_reels", upload_phase="start")); vid = r["video_id"]
            self.m.upload(f"{RUPLOAD}/video-upload/{V}/{vid}", m / p["video"])
            log.commit(key, lambda: self.m.send(f"{page}/video_reels", upload_phase="finish", video_id=vid, video_state="PUBLISHED", description=text))
            if w := self.watch(vid): return {"url": f"https://www.facebook.com/{vid}", "warn": [w]}
        else:
            b = uuid.uuid4().hex; f = m / p["video"]
            part = "".join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n' for k, v in (("title", p["title"]), ("description", text)))
            body = (part + f'--{b}\r\nContent-Disposition: form-data; name="source"; filename="{f.name}"\r\nContent-Type: video/mp4\r\n\r\n').encode() + f.read_bytes() + f"\r\n--{b}--\r\n".encode()
            vid = log.commit(key, lambda: call(f"{GRAPH_VIDEO}/{V}/{page}/videos", body, {**self.m.h, "Content-Type": f"multipart/form-data; boundary={b}"}, timeout=900)[0]["id"])
        return {"url": f"https://www.facebook.com/{vid}"}


    def watch(self, vid):
        """릴스는 접수된 뒤 처리하다 실패할 수 있어 끝까지 본다."""
        for _ in range(30):
            try: s = self.m.get(f"{vid}?fields=status").get("status", {})
            except Fail: break
            for k in ("processing_phase", "publishing_phase"):
                if e := s.get(k, {}).get("error"): return f"페이스북이 영상을 처리하지 못했습니다: {e.get('message')}"
            if s.get("publishing_phase", {}).get("status") == "complete" or s.get("video_status") == "ready": return None
            time.sleep(WAIT)
        return "페이스북이 아직 처리하고 있습니다. 잠시 뒤 페이지에서 확인하세요"


# ---------- 실행 ----------
def connect(need):
    """쓸 채널만 연결한다. 연결 안 된 채널은 이유를 남기고 나머지는 계속한다."""
    ok, why = {}, {}
    try: meta = Meta() if {"instagram", "facebook"} & need and os.environ.get("META_PAGE_TOKEN") else None; merr = "META_PAGE_TOKEN 이 등록되지 않았습니다"
    except (Fail, KeyError) as e: meta, merr = None, f"토큰을 확인하세요 ({e})"
    for ch in NAMES:
        if ch not in need: continue
        try:
            if ch == "youtube":
                if miss := [k for k in SECRETS[:3] if not os.environ.get(k)]: raise Fail(", ".join(miss) + " 이 등록되지 않았습니다")
                c = YouTube()
            elif not meta: raise Fail(merr)
            else: c = Instagram(meta) if ch == "instagram" else Facebook(meta)
            c.label = c.who()
            right = "outshot" in c.label.casefold() if ch == "instagram" else c.label.strip().casefold() == CHANNEL.casefold()
            if not right: raise Fail(f"{CHANNEL} 이 아니라 '{c.label}' 에 연결돼 있습니다. 열쇠를 다시 받아야 합니다")
            ok[ch] = c
        except (Fail, KeyError) as e: why[ch] = str(e)
    return ok, why


def link_maker(job):
    """메타가 사진을 가져갈 공개 주소. 이 저장소가 공개일 때만 쓸 수 있다."""
    base = os.environ.get("MEDIA_BASE") or f"https://raw.githubusercontent.com/{os.environ.get('GITHUB_REPOSITORY', '')}/{os.environ.get('GIT_SHA', '')}/match-video/publish/media"
    return lambda f: f"{base}/{job['id']}/{f}"


def say(line): print(line, flush=True)


def go():
    order = json.loads((WORK / "go.json").read_text()); report = []
    def out(line): say(line); report.append(line)
    ok = False
    try: ok = {"check": lambda: check(out), "thumb": lambda: rethumb(order, out), "post": lambda: run(order, out)}[order["mode"]]()
    finally: (WORK / "report.txt").write_text(datetime.now(KST).strftime("%Y-%m-%d %H:%M KST") + "\n" + "\n".join(report) + "\n")
    sys.exit(0 if ok else 1)


def check(out):
    good, why = connect(set(NAMES))
    for ch, n in NAMES.items(): out(f"✅ {n}: {good[ch].label}" if ch in good else f"❌ {n}: {why[ch]}")
    return not why


def rethumb(order, out):
    """이미 올린 유튜브 영상에 승인받은 섬네일만 다시 넣는다. 영상은 올리지 않는다."""
    job = load(order["job"]); log = Log(job["id"]); p = job["posts"][0]; key = f"{p['key']}.youtube"; old = log.d.get(key, {})
    if order.get("approve") != stamp(job): out("❌ 섬네일을 바꾸지 않았습니다. 확인받은 내용과 지금 내용이 다릅니다"); return False
    if old.get("state") != "done": out("❌ 아직 유튜브에 올라가지 않은 영상입니다"); return False
    good, why = connect({"youtube"})
    if why: out(f"❌ 유튜브: {why['youtube']}"); return False
    try: good["youtube"].thumb(p["youtube"], media(job), old["url"].rsplit("/", 1)[1])
    except (Fail, Unsure) as e: out(f"❌ {p['name']} 섬네일 실패: {e}"); return False
    old["warn"] = [w for w in old.get("warn", []) if not w.startswith("섬네일")]
    if not old["warn"]: del old["warn"]
    log.path.write_text(json.dumps(log.d, ensure_ascii=False, indent=1) + "\n"); out(f"✅ {p['name']} 섬네일을 넣었습니다: {old['url']}"); return True


def run(order, out):
    job = load(order["job"]); log = Log(job["id"])
    if bad := problems(job): out("❌ 올리지 않았습니다"); [out(" - " + b) for b in bad]; return False
    if order.get("approve") != stamp(job): out("❌ 올리지 않았습니다. 확인받은 내용과 지금 내용이 다릅니다"); return False
    only, chans = order.get("only"), set(order.get("channels") or NAMES)
    if only and (x := set(only) - {p["key"] for p in job["posts"]}): out(f"❌ 없는 게시물입니다: {', '.join(x)}"); return False
    posts = [p for p in job["posts"] if not only or p["key"] in only]
    good, why = connect({ch for p in posts for ch in NAMES if ch in p} & chans); url = link_maker(job); fine = True
    for p in posts:
        for ch, n in NAMES.items():
            if ch not in p or ch not in chans: continue
            key = f"{p['key']}.{ch}"; head = f"{p['name']} → {n}"; old = log.d.get(key, {})
            if old.get("state") == "done": out(f"⏭ {head}: 이미 올렸습니다 {old['url']}"); continue
            if old.get("state") == "unsure": out(f"⚠️ {head}: 지난번에 올라갔는지 모릅니다. 채널을 확인하세요"); fine = False; continue
            if datetime.now(KST) >= datetime.fromisoformat(p["before"]): out(f"❌ {head}: 경기가 이미 시작돼 올리지 않았습니다"); fine = False; continue
            if ch not in good: out(f"❌ {head}: {why[ch]}"); fine = False; continue
            yt = log.d.get(f"{job['posts'][0]['key']}.youtube", {}).get("url")
            try:
                r = good[ch].post(p[ch], media(job), log, key, url=url, youtube=yt); log.set(key, "done", **r); out(f"✅ {head}: {r['url']}")
                for w in r.get("warn", []): out(f"   ⚠️ {w}")
            except (Fail, Unsure, KeyError, TypeError) as e:
                fine = False; sure = log.d.get(key, {}).get("state") != "unsure"
                out(f"{'❌' if sure else '⚠️'} {head}: {'올리지 못했습니다' if sure else '올라갔는지 모릅니다. 채널을 확인하세요'} ({clean(str(e))})")
    return fine


def pack(job):
    d = media(job); shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    for name, src in job["sources"].items(): shutil.copy(ROOT / src, d / name)
    say(f"{len(job['sources'])}개, {sum(f.stat().st_size for f in d.iterdir()) / 1e6:.1f}MB → {d}")


def preview(job):
    if bad := problems(job): sys.exit("올릴 수 없습니다\n" + "\n".join(bad))
    for i, p in enumerate(job["posts"], 1):
        say(f"\n{i}. {p['name']} [{p['key']}] → {', '.join(n for c, n in NAMES.items() if c in p)}\n   마감: {datetime.fromisoformat(p['before']).strftime('%m월 %d일 %H:%M')} (경기 시작)")
        for c, n in NAMES.items():
            if c in p: say(f"   [{n}] " + (p[c].get("title", "") + "\n" + p[c].get("description", p[c].get("text", ""))).strip().replace("\n", "\n      "))
        say(f"   뜻: {p['ko']}")
    say(f"\n확인 번호: {stamp(job)}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "go": go()
    elif cmd in ("pack", "preview") and len(sys.argv) == 3: {"pack": pack, "preview": preview}[cmd](load(sys.argv[2]))
    else: sys.exit(__doc__)
