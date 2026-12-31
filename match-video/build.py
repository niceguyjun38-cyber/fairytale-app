"""카드 그림과 목소리를 묶어 MP4로 만든다. python3 build.py episodes/x.json"""
import json, sys, pathlib, subprocess, wave
ep = json.load(open(sys.argv[1])); root = pathlib.Path(__file__).parent / "out"; d = root / ep["id"]
run = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
pngs = sorted(d.glob("*.png")); parts = []; total = 0
for k, p in enumerate(pngs):
    w = p.with_suffix(".wav"); sec = (lambda f: f.getnframes() / f.getframerate())(wave.open(str(w)))
    last = k == len(pngs) - 1; turn = not last and pngs[k + 1].name[:2] != p.name[:2]
    dur = round((sec + (1.4 if last else .55 if turn else .3)) * 30) / 30  # 장이 넘어갈 때 한 박자 더 쉰다
    m = d / (p.stem + ".mkv"); total += dur
    run("-loop", 1, "-framerate", 30, "-t", dur, "-i", p, "-i", w, "-af", f"aresample=48000,apad,atrim=0:{dur}", "-c:v", "libx264", "-preset", "fast", "-crf", 16, "-tune", "stillimage", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ac", 2, "-t", dur, m); parts.append(m)
(d / "list.txt").write_text("".join(f"file '{m.name}'\n" for m in parts))
run("-f", "concat", "-safe", 0, "-i", d / "list.txt", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", 48000, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", root / f"{ep['id']}.mp4")
[m.unlink() for m in parts]; print(root / f"{ep['id']}.mp4", round(total, 1), "초")
