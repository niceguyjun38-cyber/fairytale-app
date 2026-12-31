"""Shot Table: 리그 순위와 '자기 경기 슈팅 점유율' 순위를 나란히 계산해 data/shot-table/<날짜>.json 에 쌓는다.
python3 table.py 2026-12-31 [시즌 첫날]   매주 한 번 돌려 두면 나중에 추이를 보여 줄 자료가 된다."""
import json, sys, pathlib, subprocess, datetime as d, collections as C
from concurrent.futures import ThreadPoolExecutor
end = d.date.fromisoformat(sys.argv[1]); day = d.date.fromisoformat(sys.argv[2] if len(sys.argv) > 2 else "2026-08-20"); days = []
while day <= end: days.append(day.strftime("%Y%m%d")); day += d.timedelta(1)
U = "https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/scoreboard?dates="
get = lambda x: json.loads(subprocess.run(["curl", "-sSf", "--compressed", "-m", "25", "--retry", "3", U + x], capture_output=True, check=True).stdout)
with ThreadPoolExecutor(8) as ex: E = {e["id"]: e for r in ex.map(get, days) for e in r.get("events", []) if e["status"]["type"]["completed"]}
T = C.defaultdict(C.Counter)
for e in E.values():
    a, b = e["competitions"][0]["competitors"]
    for me, op in ((a, b), (b, a)):
        s = lambda x, n: int(float(next(v["displayValue"] for v in x["statistics"] if v["name"] == n))); g, h = int(me["score"]), int(op["score"])
        T[me["team"]["displayName"]].update(played=1, points=3 * (g > h) + (g == h), gf=g, ga=h, shots=s(me, "totalShots"), faced=s(op, "totalShots"), sot=s(me, "shotsOnTarget"), sotFaced=s(op, "shotsOnTarget"))
share = lambda v: v["shots"] / (v["shots"] + v["faced"])
league = sorted(T, key=lambda t: (-T[t]["points"], T[t]["ga"] - T[t]["gf"], -T[t]["gf"])); shot = sorted(T, key=lambda t: -share(T[t]))
rows = [{"team": t, "league": i, "shot": shot.index(t) + 1, "gap": i - shot.index(t) - 1, "share": round(100 * share(T[t]), 1), **T[t]} for i, t in enumerate(league, 1)]
out = pathlib.Path(__file__).parent / "data/shot-table"; out.mkdir(parents=True, exist_ok=True)
(out / f"{end}.json").write_text(json.dumps({"date": str(end), "matches": len(E), "source": "ESPN", "rows": rows}, ensure_ascii=False, indent=1))
for r in rows: print(f"{r['league']:>2} → {r['shot']:>2}  {r['gap']:+d}  {r['share']}%  {r['team']}")
