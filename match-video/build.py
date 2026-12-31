"""카드 그림과 목소리를 묶어 MP4로 만든다. python3 build.py episodes/x.json"""
import json, sys, pathlib, subprocess, wave
from concurrent.futures import ThreadPoolExecutor
ep = json.load(open(sys.argv[1])); root = pathlib.Path(__file__).parent / "out"; d = root / ep["id"]
run = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
pngs = sorted(d.glob("*.png")); parts = []; total = 0
jobs = []; srt = []; lines = [l["say"] for c in (ep.get("scenes") or ep["cards"]) for l in c["lines"]]
stamp = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(t % 1 * 1000):03d}"
def cues(text, sec, start):  # 긴 말은 문장 단위로 나눠 자막을 단다
    import re; bits = re.findall(r"[^.?!]+[.?!]+(?:\s|$)|[^.?!]+$", text); n = sum(map(len, bits)); t = start
    for b in bits: e = t + sec * len(b) / n; srt.append(f"{len(srt) + 1}\n{stamp(t)} --> {stamp(e)}\n{b.strip()}\n"); t = e
for k, p in enumerate(pngs):
    w = p.with_suffix(".wav"); sec = (lambda f: f.getnframes() / f.getframerate())(wave.open(str(w)))
    last = k == len(pngs) - 1; turn = not last and pngs[k + 1].name[:2] != p.name[:2]
    dur = round((sec + (1.4 if last else .55 if turn else .3)) * 30) / 30  # 장이 넘어갈 때 한 박자 더 쉰다
    cues(lines[k], sec, total); m = d / (p.stem + ".mkv"); total += dur; parts.append(m)
    jobs.append(("-loop", 1, "-framerate", 30, "-t", dur, "-i", p, "-i", w, "-af", f"aresample=48000,apad,atrim=0:{dur}", "-c:v", "libx264", "-preset", "fast", "-crf", 16, "-tune", "stillimage", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ac", 2, "-t", dur, m))
with ThreadPoolExecutor(3) as ex: list(ex.map(lambda j: run(*j), jobs))
(root / f"{ep['id']}.srt").write_text("\n".join(srt))
(d / "list.txt").write_text("".join(f"file '{m.name}'\n" for m in parts))
run("-f", "concat", "-safe", 0, "-i", d / "list.txt", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", 48000, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", root / f"{ep['id']}.mp4")
[m.unlink() for m in parts]; print(root / f"{ep['id']}.mp4", round(total, 1), "초")
