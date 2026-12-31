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

## 영어 가로 영상
`"wide": true, "lang": "en"` 이고 `cards` 대신 `scenes` 를 쓰면 `wide.mjs` 틀(1920x1080)로 만든다. 명령은 같다.
- `build.py` 가 자막 `out/<id>.srt` 도 만든다. `chapters.py` 는 설명란에 붙일 챕터를 뽑는다.
- `table.py 날짜` 는 The Shot Table 자료를 `data/shot-table/` 에 쌓는다. 매주 한 번 돌린다.
- `channel.mjs` 는 채널 이미지를, `channel/SETUP.md` 는 채널에 붙여 넣을 글과 무료·유료 구성을 담는다.
- 여러 경기를 한 편에 묶을 때는 `matches` 에 경기를 넣고 장마다 `m`(경기 순서)을 적는다. 첫 장은 `fixtures`, 경기 시작은 `match`, 예상은 `call`.
- 대본 줄마다 `ko`(한글 번역)를 함께 적는다. `node script.mjs $E` 가 화면 그림과 번호가 붙은 대본집 PDF를 만든다.

## 인스타그램·페이스북
`episodes/social-*.json` 하나로 캐러셀(1080x1350, `out/<id>-carousel/`)과 짧은 세로 영상(1080x1920)을 함께 만든다.
`node social.mjs $E` → `python3 voice.py $E` → `python3 build.py $E`. 번역집은 `node script-social.mjs 결과.pdf episodes/social-*.json`.

## 올리기
유튜브, 인스타그램, 페이스북에 한 번에 올리는 프로그램은 `publish/README.md`에 있다.

## 승·무·패 확률
득점과 유효슈팅으로 각각 포아송 확률을 내어 평균한다(홈·원정 구분). 한쪽으로 쏠린 확률이 실제보다 과하게 나와서, 2027-01-02 회차부터 팀별 수치에 리그 평균 8경기를 섞어 보정한다.
