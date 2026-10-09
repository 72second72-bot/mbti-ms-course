# MBTI 석사과정 (MBTI 놀이터) — 운영 안내

내팔내본과 같은 방식으로 만든 **MBTI 검사 사이트 + 인스타그램 자동 게시** 묶음입니다.
저장소: https://github.com/72second72-bot/mbti-ms-course (main에 push하면 Vercel 자동 배포)

> 이름 'MBTI 석사과정'와 주소 `mbti-ms-course.vercel.app`, 인스타 아이디 `mbti_ms.course`은 **임시 이름**입니다.
> 바꾸려면 `js/common.js`의 `SITE`, `tools/site.json`, `tools/head.html`, 각 html의 주소를 한꺼번에 바꾸면 됩니다 (Claude에게 "이름을 ○○로 바꿔 줘"라고 하면 됨).

## 들어 있는 것
| 주소 | 내용 |
|---|---|
| `/` | 첫 화면: 검사 시작, 놀거리, 16유형 |
| `/test.html` | 검사 60문항(약 7분), `?quick=1`이면 빠른 검사 20문항. 한 문항씩 7단계로 답함 |
| `/types/ENFP.html` 등 | 16유형 풀이 (검사 결과 페이지 겸용, `#p=62-40-71-55`가 붙으면 내 성향 비율 막대 표시) |
| `/match.html` | 두 유형 궁합 점수(52~98점) + 축별 비교 + 잘 맞는 유형 순위 |
| `/guess.html` | '이 말 한 사람 MBTI는?' 10문제 맞히기 → 감별사 등급 |
| `/balance.html` | 밸런스 게임 16문제 → 고른 쪽으로 유형 추정 |
| `/today/` | 오늘의 MBTI (매일 자동 생성, 날짜별 보관 페이지도 남음) |

- 입력값은 서버에 저장하지 않음 (내팔내본과 같은 원칙). 마지막 결과 유형만 브라우저에 기억.
- 사이트 아래쪽에 **"공식 MBTI® 검사가 아님, MBTI는 The Myers-Briggs Company의 등록상표"** 문구가 있습니다. 상표 문제를 피하려면 지우지 마세요. 사이트 이름에 'MBTI'를 그대로 넣는 것도 피하는 게 안전합니다.

## 문장 데이터 (`data/`)
| 파일 | 내용 |
|---|---|
| `types.json` | 16유형 별명·소개·강점·약점·연애·일·친구·스트레스·조언·직업·궁합·자주 하는 말·공감 포인트 |
| `questions.json` | 검사 60문항 (축마다 15개, `pole` = '그렇다'면 기우는 글자) |
| `balance.json` | 밸런스 게임 40개 |
| `quiz.json` | 맞히기 게임 대사 64개 (유형당 4개) |
| `match.json` | 궁합 문장 (축별 같음/다름, 점수 등급, 팁) |
| `insta_topics.json` | 인스타 주제 60개 × 16유형 한 줄 |

문장을 고친 뒤에는 `python tools/build_pages.py` (유형 페이지) / `python tools/og_make.py` (미리보기 이미지)를 다시 실행하고 커밋하세요.

## 인스타그램 자동 게시
- **매일 00:05** `daily.yml` → `tools/build_daily.py`가 오늘 이미지·페이지를 만들고 커밋 → Vercel 배포
- **매일 08:00** `instagram.yml` → `tools/post_daily.py`가 게시물 6장(넘겨 보기) + 스토리 2장 게시
  - 월~토: 주제 60개를 차례로 (표지 → 분석가·외교관·관리자·탐험가 4장 → 마무리)
  - 일요일: '이번 주 유형 탐구' 16유형 차례로 (표지 → 공감 포인트 → 자주 하는 말 → 연애 → 마무리)
  - 스토리 1: 오늘 주제 16유형 요약 / 스토리 2: 오늘의 밸런스 게임 (A vs B, 답장 유도)
- 예약 실행은 몇 번 겹쳐 걸어 두었고, 이미 올렸으면 건너뜁니다.
- 첫 게시일 기준은 `tools/site.json`의 `start` (지금 2026-10-12).

## 처음 한 번 사람이 해야 하는 일 (클릭 순서)
1. **GitHub 새 저장소** 만들기 (`mbti-ms-course`) → 이 폴더 안의 내용을 저장소 맨 위에 올림 (Claude에게 맡기면 됨)
2. **Vercel** → Add New → Project → 새 저장소 Import → Framework는 Other, 빌드 명령 비움 → Deploy
   → Settings → Domains에서 `mbti-ms-course.vercel.app`처럼 원하는 주소 지정
3. **인스타그램 새 계정** 만들기 → 설정에서 **프로페셔널(크리에이터) 계정**으로 전환 → **새 페이스북 페이지** 만들어 연결
4. **Meta 개발자 앱**: 내팔내본 앱을 같이 써도 되고 새로 만들어도 됨. 그래프 API 탐색기에서 새 페이지의 **페이지 액세스 토큰**(instagram_basic, instagram_content_publish, pages_read_engagement 권한) 발급 → 만료 없는 토큰으로 교환
5. 새 저장소 Settings → Secrets and variables → Actions에 `IG_USER_ID`, `IG_ACCESS_TOKEN` 등록
6. Actions 탭 → '오늘의 MBTI 만들기' → Run workflow 로 한 번 시험

## 로컬에서 보기
이 폴더에서 `python -m http.server 5173` → http://localhost:5173
(주소가 `/css/...`처럼 맨 위 기준이라 반드시 이 폴더에서 서버를 켜야 함)
