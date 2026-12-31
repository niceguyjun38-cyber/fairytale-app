"""업로드 설명에 붙일 챕터를 out/<id>.srt 에서 뽑는다. python3 chapters.py episodes/x.json"""
import json, sys, re, pathlib
ep = json.load(open(sys.argv[1])); srt = (pathlib.Path(__file__).parent / "out" / f"{ep['id']}.srt").read_text().split("\n\n"); cue = {}
for c in srt:
    r = c.strip().split("\n")
    if len(r) > 2: cue.setdefault(r[2], r[1][:8])
last = -99
for s in ep["scenes"]:
    f = re.match(r"[^.?!]+[.?!]+", s["lines"][0]["say"])[0].strip(); h, m, x = map(int, cue[f].split(":")); t = m * 60 + x
    if s["type"] != "quote" and (not ep.get("matches") or s["type"] in ("fixtures", "match", "calls")) and t - last >= 10: print(f"{m}:{x:02d} {'Intro' if s['type'] in ('cover', 'fixtures') else s['title'] if s['type'] != 'match' else ' v '.join(ep['matches'][s['m']][k]['short'] for k in ('home', 'away'))}"); last = t
