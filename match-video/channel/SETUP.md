# Outshot FC 채널 설정

영어 칸은 그대로 복사해 붙여 넣으면 됩니다.

## 1. 기본 정보
**채널명**
```
Outshot FC
```
**핸들** (이미 쓰이면 두 번째, 세 번째 순서로)
```
@OutshotFC
@OutshotFootball
@WatchOutshot
```
**채널 설명**
```
Results tell you who won. They don't always tell you who played well.

Outshot FC looks at English football behind the scorelines, from the Premier League to the Championship. We take one team or one match, go through the numbers, and explain what's really going on in plain English.

What you'll find here:
• Team stories: why a good run might not last, and why a bad one might be about to turn
• The Shot Table: the league as it stands, next to the league ranked by share of shots
• Follow-ups: we go back to what we said and show where we got it wrong

Which team should we look at next? Tell us in the comments.

Match data: ESPN. Narration uses an AI-generated voice. Outshot FC is independent and is not affiliated with any club or league.
```
**이미지**: `profile.png` (프로필), `banner.png` (배너)

## 2. 유튜브 스튜디오 설정
메뉴 이름은 화면 언어나 개편에 따라 조금 다를 수 있습니다.

| 위치 | 항목 | 넣을 값 |
|---|---|---|
| 설정 → 채널 → 기본 정보 | 거주 국가 | 실제 거주 국가. 한국에 사시면 대한민국 |
| 설정 → 채널 → 기본 정보 | 키워드 | 아래 칸 |
| 설정 → 채널 → 고급 설정 | 시청자층 | 아동용 아님 |
| 설정 → 업로드 기본 설정 → 고급 | 동영상 언어, 제목·설명 언어 | English (United Kingdom) |
| 설정 → 업로드 기본 설정 → 고급 | 카테고리 | Sports |
| 설정 → 업로드 기본 설정 | 공개 상태 | 비공개 (확인 후 직접 공개) |
| 맞춤설정 → 홈 탭 | 신규 방문자용 영상 | 첫 영상 |

**채널 키워드**
```
premier league analysis, football analysis, soccer analysis, football stats, premier league stats, football tactics, premier league explained, shot table, EPL analysis
```

## 3. 첫 영상 올리기
**제목**
```
Crystal Palace's Unbeaten Run Was a Lie
```
**설명**
```
Four league games without defeat. In those four games, Crystal Palace had 27 shots and faced 72. Then Bournemouth came to Selhurst Park.

We checked every four-game spell by every Premier League team this season to see whether anyone else has got away with this.

0:00 Intro
0:20 Four games, no defeats
0:51 The whole run, in shots
1:02 Has anyone else got away with this?
1:36 How do you survive that?
1:57 And half of them came from one man
2:15 The case for Palace
2:46 Goals conceded from the 76th minute on
3:01 Nobody defends more than this
3:20 Meanwhile, at Bournemouth
3:50 Crystal Palace 0-2 Bournemouth
4:43 The Shot Table

Data: ESPN, Premier League 2026-27, matches to 30 December 2026.
Injury news: Goal. Manager's comments: Sky Sports.
Narration uses an AI-generated voice.

#PremierLeague #CrystalPalace #CPFC
```
**태그**
```
crystal palace, bournemouth, premier league analysis, crystal palace analysis, thomas frank, mateta, football stats, cpfc, afcb
```
**섬네일**: `thumb-palace.png`
**자막**: `en-palace-run.srt` 를 영어 자막으로 올립니다.
**재생목록**: `Team Stories`

## 4. 무료와 유료
| | 무료 | 유료 회원 |
|---|---|---|
| 경기 분석 | 라운드마다 대표 1경기 | 지정한 경기 전부, 킥오프 전에 |
| The Shot Table | 눈에 띄는 팀 3곳 | 20개 팀 전체, 지난주와 비교 |
| 팀 심층 파일 | 예고 1~2분 | 한 팀을 15분 안팎으로, 매달 1편 |
| 되짚기 | 요약 | 지난 분석마다 맞은 점과 틀린 점 |
| 회원 투표 | 댓글 의견 | 다음에 다룰 팀을 투표로 결정 |

지금부터 쌓을 것
1. 매주 `python3 table.py 날짜` 로 20개 팀 순위를 저장한다. 지난 자료가 있어야 추이를 팔 수 있다.
2. 경기 분석마다 경기 전 판단을 남긴다. 되짚기의 재료가 된다.
3. 매달 한 팀의 심층 파일을 만들어 둔다. 경기가 끝나도 볼 이유가 남는다.
