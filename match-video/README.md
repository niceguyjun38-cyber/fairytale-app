# 경기 브리핑 영상

경기 하나를 카드 7장과 목소리로 읽어 주는 세로 영상(1080x1920)으로 만든다.

```bash
pip install supertonic==1.3.1 && sh model.sh          # 처음 한 번
E=episodes/경기.json
python3 logos.py $E                                    # 엠블럼
python3 voice.py $E M1                                 # 목소리 (M1~M5, F1~F5)
NODE_PATH=$(npm root -g) node render.mjs $E            # 카드 그림
python3 build.py $E                                    # out/<id>.mp4
```

- 경기마다 바뀌는 것은 `episodes/*.json` 하나다. `cap`은 화면 자막, `say`는 읽는 말(숫자는 한글로).
- 첫 장은 날짜와 대진이 가장 크고, `title`이 작은 부제로 들어간다.
- 카드 꼴: cover, dots, goals, mirror, notes, timeline, verdict.
- 기록은 확인한 것만 넣고 `source`에 출처를 적는다.
- 음성 모델 이용 조건상 올릴 때 "AI 합성 음성"이라고 밝힌다.
