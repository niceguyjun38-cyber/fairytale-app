"""대본을 문장마다 읽어 out/<id>/NN-S.wav 로 저장한다. python3 voice.py episodes/x.json [목소리]"""
import json, sys, pathlib
from supertonic import TTS
ep = json.load(open(sys.argv[1])); voice = sys.argv[2] if len(sys.argv) > 2 else "M1"
out = pathlib.Path(__file__).parent / "out" / ep["id"]; out.mkdir(parents=True, exist_ok=True)
tts = TTS(model_dir=pathlib.Path(__file__).parent / "models/supertonic-3", auto_download=False); style = tts.get_voice_style(voice_name=voice)
for i, c in enumerate(ep["cards"], 1):
    for s, l in enumerate(c["lines"]):
        wav, sec = tts.synthesize(l["say"], voice_style=style, lang="ko", speed=1.08, total_steps=12)
        tts.save_audio(wav, str(out / f"{i:02d}-{s}.wav")); print(f"{i:02d}-{s}", round(float(sec[0]), 1), l["say"])
