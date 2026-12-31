"""목소리 열 가지를 한 파일로 들어 본다 → out/voices.mp3"""
import pathlib, subprocess, numpy as np
from supertonic import TTS
r = pathlib.Path(__file__).parent; (r / "out").mkdir(exist_ok=True)
tts = TTS(model_dir=r / "models/supertonic-3", auto_download=False); a = []
for n, v in enumerate(["M1", "M2", "M3", "M4", "M5", "F1", "F2", "F3", "F4", "F5"]):
    num = "일 이 삼 사 오 육 칠 팔 구 십".split()[n]
    w, _ = tts.synthesize(f"{num}번 목소리입니다. 못 만든 게 아니라, 못 넣은 겁니다.", voice_style=tts.get_voice_style(voice_name=v), lang="ko", speed=1.08, total_steps=12)
    w = np.asarray(w).reshape(-1); a += [w / max(abs(w).max(), 1e-6) * .8, np.zeros(int(tts.sample_rate * .6), dtype=w.dtype)]
tts.save_audio(np.concatenate(a)[None], str(r / "out/voices.wav"))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", r / "out/voices.wav", "-b:a", "160k", r / "out/voices.mp3"], check=True)
