"""대본을 문장마다 읽어 out/<id>/NN-S.wav 로 저장한다. python3 voice.py episodes/x.json [목소리]"""
import json, sys, pathlib, re
from supertonic import TTS
ep = json.load(open(sys.argv[1])); voice = sys.argv[2] if len(sys.argv) > 2 else ep.get("voice", "M1")
def texts(v):
    if isinstance(v, str): yield v
    elif isinstance(v, (dict, list)):
        for x in (v.values() if isinstance(v, dict) else v): yield from texts(x)
bad = [t for t in texts(ep) for w in json.load(open(pathlib.Path(__file__).parent / "banned.json")) if re.search(w, t, re.I)]
if bad: sys.exit("금지어가 있어 만들지 않습니다\n" + "\n".join(bad))
out = pathlib.Path(__file__).parent / "out" / ep["id"]; out.mkdir(parents=True, exist_ok=True)
tts = TTS(model_dir=pathlib.Path(__file__).parent / "models/supertonic-3", auto_download=False); style = tts.get_voice_style(voice_name=voice)
lang, speed = ep.get("lang", "ko"), ep.get("speed", 1.08)
for i, c in enumerate(ep.get("scenes") or ep["cards"], 1):
    for s, l in enumerate(c["lines"]):
        f = out / f"{i:02d}-{s}.wav"; key = json.dumps([l["say"], voice, lang, speed]); tag = f.with_suffix(".txt")
        if f.exists() and tag.exists() and tag.read_text() == key: continue  # 바뀌지 않은 말은 다시 읽지 않는다
        wav, sec = tts.synthesize(l["say"], voice_style=style, lang=lang, speed=speed, total_steps=12)
        tts.save_audio(wav, str(f)); tag.write_text(key); print(f"{i:02d}-{s}", round(float(sec[0]), 1), l["say"])
