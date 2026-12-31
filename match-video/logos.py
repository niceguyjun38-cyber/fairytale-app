"""ESPN 팀 번호로 엠블럼을 받아 logos/ 에 둔다. python3 logos.py episodes/x.json"""
import json, sys, pathlib, subprocess
ep = json.load(open(sys.argv[1])); d = pathlib.Path(__file__).parent / "logos"; d.mkdir(exist_ok=True)
for t in [m[k] for m in ep.get("matches", [ep]) for k in ("home", "away")]:
    f = d / f"{t['espn']}.png"
    if not f.exists(): subprocess.run(["curl", "-sSf", "-m", "30", "-o", str(f), f"https://a.espncdn.com/i/teamlogos/soccer/500/{t['espn']}.png"], check=True)
    print(t["name"], f.stat().st_size)
