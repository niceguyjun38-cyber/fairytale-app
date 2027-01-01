"""실제 계정 없이 업로더를 시험한다. 공식 문서의 응답 형식을 흉내 낸 가짜 서버를 쓴다. python3 publish/test.py"""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile, threading, unittest, urllib.parse
from collections import Counter
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = pathlib.Path(__file__).resolve().parent
TOK = {"YT_CLIENT_ID": "cid", "YT_CLIENT_SECRET": "very-secret", "YT_REFRESH_TOKEN": "refresh-abc", "META_PAGE_TOKEN": "page-token-xyz"}


class Fake(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def reply(self, code=200, body=None, **h):
        b = json.dumps(body if body is not None else {}).encode(); self.send_response(code)
        for k, v in h.items(): self.send_header(k.replace("_", "-"), v)
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do(self):
        s = self.server.s; body = self.rfile.read(int(self.headers.get("Content-Length") or 0)); u = urllib.parse.urlparse(self.path); m = self.command; p = u.path
        q = {k: v[0] for k, v in urllib.parse.parse_qsl(u.query) and urllib.parse.parse_qs(u.query).items()}
        if "urlencoded" in (self.headers.get("Content-Type") or ""): q |= {k: v[0] for k, v in urllib.parse.parse_qs(body.decode()).items()}
        name = f"{m} {re.sub(r'/v27.0|/[0-9]{3,}', '', p)}"; s["calls"].append((name, q, body, dict(self.headers)))
        for pat, (n, code, msg) in list(s["fail"].items()):
            if pat in f"{m} {p}?{u.query}" and n:
                s["fail"][pat] = (n - 1, code, msg)
                if code == "drop": self.connection.close(); return
                return self.reply(code, {"error": {"message": msg}})
        auth = self.headers.get("Authorization", "")
        if p == "/token": return self.reply(200, {"access_token": "ya29.fake", "expires_in": 3599}) if q.get("refresh_token") == TOK["YT_REFRESH_TOKEN"] else self.reply(400, {"error": "invalid_grant"})
        if "youtube" in p:
            if auth != "Bearer ya29.fake": return self.reply(401, {"error": {"message": "bad auth"}})
            if p.endswith("/channels"): return self.reply(200, {"items": [{"snippet": {"title": s["title"]}}]})
            if p.endswith("/videos") and m == "POST": return self.reply(200, {}, Location=f"http://127.0.0.1:{self.server.server_port}/youtube-session?total={self.headers['X-Upload-Content-Length']}")
            if p == "/youtube-session":
                total, r = int(q["total"]), self.headers["Content-Range"]
                if r.startswith("bytes */"):
                    if s["got"] >= total: return self.reply(200, {"id": "vid"})
                    return self.reply(308, {}, **({"Range": f"bytes=0-{s['got'] - 1}"} if s["got"] else {}))
                a = int(re.match(r"bytes (\d+)-", r)[1]); assert a == s["got"], (a, s["got"])
                if s["cut"]: s["got"], s["cut"] = s["cut"], 0; return self.reply(503, {})
                s["got"] = 0; assert a + len(body) == total; s["n"] += 1; return self.reply(200, {"id": f"vid{s['n']}"})
            if p.endswith("/playlists") and m == "GET": return self.reply(200, {"items": []})
            return self.reply(200, {"id": "x"})
        want = "OAuth " if "rupload" in p or "video-upload" in p or "ig-api-upload" in p else "Bearer "
        if auth != want + TOK["META_PAGE_TOKEN"]: return self.reply(400, {"error": {"message": "Invalid OAuth access token"}})
        if want == "OAuth ": assert int(self.headers["file_size"]) == len(body); return self.reply(200, {"success": True})
        if p.endswith("/me"): return self.reply(200, {"id": "111", "name": "Outshot FC", **({"instagram_business_account": {"id": "222", "username": s["user"]}} if s["ig"] else {})})
        if m == "GET":
            if q.get("fields") == "status": return self.reply(200, {"status": {"video_status": "ready", "publishing_phase": {"status": "complete"}}})
            if q.get("fields") == "permalink": return self.reply(200, {"permalink": "https://www.instagram.com/p/abc/"})
            s["poll"] += 1; return self.reply(200, {"status_code": "FINISHED" if s["poll"] % 2 == 0 else "IN_PROGRESS"})
        s["n"] += 1
        if p.endswith("/video_reels"): return self.reply(200, {"video_id": str(s["n"] + 9000)} if q["upload_phase"] == "start" else {"success": True})
        return self.reply(200, {"id": str(s["n"] + 5000)})
    do_GET = do_POST = do_PUT = do


class Test(unittest.TestCase):
    def setUp(self):
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), Fake); self.srv.handle_error = lambda *a: None
        self.s = self.srv.s = {"calls": [], "fail": {}, "got": 0, "cut": 0, "n": 0, "poll": 0, "ig": True, "title": "Outshot FC", "user": "outshotfc"}
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.d = pathlib.Path(tempfile.mkdtemp()); (self.d / "jobs").mkdir(); md = self.d / "media/t"; md.mkdir(parents=True)
        (md / "a.mp4").write_bytes(os.urandom(5000)); (md / "a.png").write_bytes(b"png"); (md / "a.srt").write_text("1\n00:00:00,000 --> 00:00:01,000\nHello\n")
        for k in "12": (md / f"{k}.jpg").write_bytes(b"\xff\xd8\xff" + k.encode())
        t = (datetime.now(timezone.utc) + timedelta(hours=5)).isoformat()
        self.job = {"id": "t", "sources": {}, "posts": [
            {"key": "full", "name": "전체", "before": t, "ko": "뜻", "youtube": {"title": "T", "description": "D", "video": "a.mp4", "thumb": "a.png", "srt": "a.srt", "playlist": "Match Previews"}, "facebook": {"kind": "video", "title": "T", "text": "F", "video": "a.mp4"}},
            {"key": "short", "name": "짧은", "before": t, "ko": "뜻", "youtube": {"short": True, "title": "S", "description": "D", "video": "a.mp4"}, "instagram": {"kind": "reel", "text": "I", "video": "a.mp4"}, "facebook": {"kind": "reel", "text": "see {youtube}", "video": "a.mp4"}},
            {"key": "cards", "name": "사진", "before": t, "ko": "뜻", "instagram": {"kind": "carousel", "text": "I", "images": ["1.jpg", "2.jpg"]}, "facebook": {"kind": "photos", "text": "see {youtube}", "images": ["1.jpg", "2.jpg"]}}]}

    def tearDown(self): self.srv.shutdown(); self.srv.server_close(); shutil.rmtree(self.d)

    def cli(self, *a, env=None):
        b = f"http://127.0.0.1:{self.srv.server_port}"
        e = {"PATH": os.environ["PATH"], "PYTHONDONTWRITEBYTECODE": "1", "OUTSHOT_DIR": str(self.d), "POLL_SECONDS": "0", "GRAPH_URL": b, "GRAPH_VIDEO_URL": b, "RUPLOAD_URL": b, "YT_URL": b, "OAUTH_URL": b + "/token", "MEDIA_BASE": "https://example.test/m", **(TOK if env is None else env)}
        return subprocess.run([sys.executable, HERE / "publish.py", *a], env=e, capture_output=True, text=True)

    def go(self, approve=None, env=None, **kw):
        (self.d / "jobs/t.json").write_text(json.dumps(self.job))
        if approve is None: approve = re.search(r"확인 번호: (\w+)", self.cli("preview", "t").stdout + "확인 번호: none")[1]
        (self.d / "go.json").write_text(json.dumps({"mode": "post", "job": "t", "approve": approve, **kw})); r = self.cli("go", env=env)
        self.assertNotIn("Traceback", r.stderr); seen = r.stdout + r.stderr + "".join(f.read_text() for f in [self.d / "report.txt", *self.d.glob("done/*")])
        for v in ("very-secret", "refresh-abc", "page-token-xyz", "ya29"): self.assertNotIn(v, seen)
        return r

    def count(self): return Counter(n for n, *_ in self.s["calls"])
    def state(self): return {k: v["state"] for k, v in json.loads((self.d / "done/t.json").read_text()).items()}

    def test_all_posted_once(self):
        r = self.go(); self.assertEqual(r.returncode, 0, r.stdout); self.assertEqual(r.stdout.count("✅"), 7, r.stdout)
        c = self.count(); self.assertEqual((c["PUT /youtube-session"], c["POST /media_publish"], c["POST /feed"], c["POST /videos"]), (2, 2, 1, 1))
        feed = next(q for n, q, *_ in self.s["calls"] if n == "POST /feed"); self.assertEqual(feed["message"], "see https://youtu.be/vid1"); self.assertIn("attached_media[1]", feed)
        car = next(q for n, q, *_ in self.s["calls"] if q.get("media_type") == "CAROUSEL"); self.assertEqual(len(car["children"].split(",")), 2)
        self.assertIn("https://example.test/m/t/1.jpg", [q.get("image_url") for _, q, *_ in self.s["calls"]])
        self.assertEqual(c["POST /upload/youtube/v3/captions"], 1); self.assertEqual(c["POST /upload/youtube/v3/thumbnails/set"], 1)
        self.s["calls"].clear(); r = self.go(); self.assertEqual(r.returncode, 0); self.assertEqual(r.stdout.count("이미 올렸습니다"), 7)
        self.assertFalse([n for n in self.count() if n.startswith(("PUT", "POST")) and n != "POST /token"])

    def test_upload_resumes(self):
        self.s["cut"] = 2000; r = self.go(only=["full"], channels=["youtube"]); self.assertEqual(r.returncode, 0, r.stdout)
        puts = [len(b) for n, _, b, h in self.s["calls"] if n.startswith("PUT") and b]; self.assertEqual(puts, [5000, 3000])

    def test_changed_after_approval(self):
        r = self.go(approve="deadbeef"); self.assertEqual(r.returncode, 1); self.assertIn("다릅니다", r.stdout); self.assertEqual(self.s["calls"], [])

    def test_banned_word(self):
        self.job["posts"][0]["youtube"]["title"] = "Best odds"; r = self.go(); self.assertEqual(r.returncode, 1); self.assertIn("금지어", r.stdout); self.assertEqual(self.s["calls"], [])

    def test_after_kickoff(self):
        for p in self.job["posts"]: p["before"] = "2020-01-01T00:00:00+09:00"
        r = self.go(); self.assertEqual(r.returncode, 1); self.assertIn("이미 시작돼", r.stdout); self.assertFalse(any("media" in n or "PUT" in n for n in self.count()))

    def test_one_channel_down_then_retry(self):
        self.s["fail"]["media_publish"] = (9, 400, "limit page-token-xyz"); r = self.go(); self.assertEqual(r.returncode, 1); self.assertEqual(r.stdout.count("✅"), 5, r.stdout)
        self.s["fail"].clear(); self.s["calls"].clear(); r = self.go(); self.assertEqual(r.returncode, 0, r.stdout); self.assertEqual(self.count()["POST /media_publish"], 2); self.assertEqual(self.count()["POST /feed"], 0)

    def test_dropped_final_call_is_not_repeated(self):
        self.s["fail"]["/feed"] = (1, "drop", ""); r = self.go(); self.assertEqual(self.state()["cards.facebook"], "unsure")
        self.s["calls"].clear(); r = self.go(); self.assertEqual(self.count()["POST /feed"], 0); self.assertIn("채널을 확인하세요", r.stdout)

    def test_youtube_down_blocks_link_only(self):
        self.s["fail"]["/upload/youtube/v3/videos"] = (9, 403, "quota"); r = self.go()
        self.assertEqual({k for k, v in self.state().items() if v == "done"}, {"full.facebook", "short.instagram", "cards.instagram"}); self.assertNotIn("{youtube}", str([q for _, q, *_ in self.s["calls"]]))

    def test_thumbnail_failure_is_a_warning(self):
        self.s["fail"]["thumbnails"] = (9, 403, "verify phone"); r = self.go(only=["full"]); self.assertEqual(r.returncode, 0); self.assertIn("섬네일 실패", r.stdout)

    def test_thumbnail_again(self):
        r = self.go(mode="thumb"); self.assertEqual(r.returncode, 1); self.assertIn("아직 유튜브에", r.stdout)
        self.s["fail"]["thumbnails"] = (9, 403, "verify phone"); self.go(only=["full"]); self.s["fail"].clear(); self.s["calls"].clear()
        r = self.go(mode="thumb"); self.assertEqual(r.returncode, 0, r.stdout); c = self.count(); self.assertEqual(c["POST /upload/youtube/v3/thumbnails/set"], 1)
        self.assertFalse([n for n in c if "videos" in n or "PUT" in n or "media_publish" in n]); self.assertNotIn("warn", json.loads((self.d / "done/t.json").read_text())["full.youtube"])
        self.s["calls"].clear(); r = self.go(mode="thumb", approve="deadbeef"); self.assertEqual(r.returncode, 1); self.assertEqual(self.s["calls"], [])

    def test_reel_refused_while_uploading(self):
        self.s["fail"]["ig-api-upload"] = (1, 400, "ProcessingFailedError"); r = self.go(only=["short"], channels=["instagram"]); self.assertEqual(r.returncode, 0, r.stdout)
        q = [q for _, q, *_ in self.s["calls"] if q.get("media_type") == "REELS"]; self.assertEqual([x.get("video_url") for x in q], [None, "https://example.test/m/t/a.mp4"]); self.assertEqual({(x["caption"], x["is_ai_generated"]) for x in q}, {("I", "true")})
        self.assertEqual(self.count()["POST /media_publish"], 1)
        self.setUp(); self.s["fail"]["ig-api-upload"] = (1, 400, "other"); r = self.go(only=["short"], channels=["instagram"]); self.assertEqual(r.returncode, 1); self.assertEqual(self.count()["POST /media_publish"], 0)

    def test_wrong_channel(self):
        self.s["title"] = "Other"; r = self.go(only=["short"]); self.assertIn("'Other' 에 연결돼", r.stdout); self.assertEqual(self.count()["PUT /youtube-session"], 0)
        self.s["calls"].clear(); self.s["user"] = "other.studio"; r = self.go(only=["cards"], channels=["instagram"]); self.assertIn("'@other.studio' 에 연결돼", r.stdout); self.assertEqual(self.count()["POST /media_publish"], 0)

    def test_check(self):
        r = self.go(mode="check"); self.assertEqual(r.returncode, 0); self.assertIn("@outshotfc", r.stdout); self.assertEqual({n.split()[0] for n in self.count()} - {"GET"}, {"POST"}); self.assertEqual(self.count()["POST /token"], 1)
        r = self.go(mode="check", env={}); self.assertEqual(r.returncode, 1); self.assertEqual(r.stdout.count("❌"), 3)
        self.s["ig"] = False; r = self.go(mode="check"); self.assertIn("연결돼 있지 않습니다", r.stdout)
        r = self.go(mode="check", env={**TOK, "YT_REFRESH_TOKEN": "old", "META_PAGE_TOKEN": "bad"}); self.assertEqual(r.stdout.count("❌"), 3)


if __name__ == "__main__": unittest.main()
