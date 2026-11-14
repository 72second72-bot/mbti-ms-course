# MBTI 석사과정 프로젝트

## 개요
무료 MBTI 성격유형 검사 사이트 + 인스타그램 자동 게시. 'MBTI를 연구하는 가상의 대학원'이라는 콘셉트(논문·세미나·학위·도장).
내팔내본(72second72-bot/HMS-saju)과 같은 구조로 2026-10-09에 만들어 이 저장소로 옮김.

- 운영자: 황민수 (개발 비전공. 설명은 쉬운 한국어로, 사람이 할 일은 클릭 단위로 안내)
- 이름: **MBTI 석사과정** (띄어쓰기 있음, 해시태그는 #MBTI석사과정)
- 인스타: @mbti_ms.course (크리에이터 계정, 페이스북 페이지 'MBTI 석사과정' ID 1324058114131437, Meta 앱은 내팔내본 앱 공유). Secrets IG_USER_ID·IG_ACCESS_TOKEN 등록 2026-10-09
- 사이트: https://mbti-ms-course.vercel.app (main에 push하면 Vercel 자동 배포)
- 글꼴: Pretendard 하나만 (사이트·이미지 모두)

## 확정된 결정
- 빌드 도구 없는 정적 사이트 (ES 모듈). 개인정보(이름·생년월일·IP)와 문항별 답은 저장하지 않음, 마지막 결과 유형·테마만 localStorage
- 통계 (2026-10-10 운영자 결정): 내팔내본과 같은 HMS Supabase 프로젝트에 별도 스키마 `mbti` (supabase/mbti_setup.sql). 익명 이용 기록만: 방문(페이지·유입·기기·브라우저·재방문), 검사 결과(유형·비율·빠른 여부), 게임 결과, 공유 버튼, 인스타 게시 결과(kind=insta, tools/ig.py report). js/stats.js log() — common.js가 방문·공유, 각 게임 end()에서 game, test.js에서 test 기록. 2026-10-09 설정 완료(Actions 'Supabase 1회 설정' supabase.yml + tools/supabase_setup.py, Secrets SUPABASE_ACCESS_TOKEN·MBTI_ADMIN_PW, 노출 스키마 public, graphql_public, saju, mbti, 공개 키 기록 시험 204). HMS 원칙: 기존 public·saju 스키마는 건드리지 않음, RLS 켜고 정책 없음(함수로만 접근), anon key만
- 관리자 페이지 manage.html + js/admin.js (noindex, 메뉴·sitemap에 없음): 비밀번호(mbti.admin bcrypt) → 오늘/7일/한 달/1년/전체(한국 00시 기준, 오늘은 시간별·3개월 초과는 월별), 방문·검사·게임·공유 수, 유형 분포, 평균 성향, 게임별, 유입·기기·페이지, 인스타 오늘 게시물·스토리 미리보기·앞으로 7일 주제(today/post.json schedule)·게시 기록, 최근 기록, CSV 내려받기(get_records), 이 날짜 이전 정리(purge_before)
- 디자인: 논문 종이(#F6F3EA) + 검은 잉크(#191917) + 형광펜 + 빨간 도장. 그라데이션·이모지·둥근 카드는 쓰지 않음 (AI 티 난다는 운영자 의견, 2026-10-09)
- 2026-10-10 보강 (원톤이라 밋밋, 이모지 과함 → 운영자 의견): 형광펜 6색(노랑 FFE45A·분홍 FFB8CC·민트 A6E8CC·하늘 AFD6FF·보라 D3C2FF·살구 FFCB94), 그룹색 NT 보라·NF 민트·SJ 하늘·SP 살구. 화면 이모지 대신 선 아이콘(img/i/*.svg 19개, CSS mask라 다크모드 자동, common.js ic()/bub()), 학사모·학위증·책 일러스트(index.html 인라인 SVG). 이미지 생성기는 tools/data/icons/*.png·art.png(사이트 SVG를 크롬으로 그림으로 바꾼 것)를 build_daily.icon()/art()로 붙임
- 말투: 검사=자격시험, 결과=유형 연구 No.xx 논문 표지(번호 매긴 목차·표 1), 게임=실습, 오늘의 MBTI=오늘의 세미나, 맞히기 결과=학위 판정, 밸런스=토론 주제
- 공식 MBTI 아님 + 상표 고지 문구는 사이트 아래에 유지
- 이름·주소를 바꿀 때: js/common.js SITE, tools/site.json, tools/head.html, 각 html의 주소

## 파일 구조
```
index.html test.html match.html guess.html balance.html privacy.html
types/XXXX.html   16유형 풀이 = 검사 결과 페이지(#p=E%-S%-T%-J%면 성향 막대 + 심사 통과 도장)  ← tools/build_pages.py가 생성
today/            오늘의 MBTI 페이지·인스타 이미지(p1~p6.jpg, story1~2.jpg)·post.json ← tools/build_daily.py가 매일 생성
og.png, og/XXXX.png  링크 미리보기 ← tools/og_make.py
css/style.css     스타일 (라이트/다크)
js/common.js      공통(사이트 설정, 메뉴, 바닥글·테마, 데이터 읽기, 공유)
js/test.js        검사 (60문항 / ?quick=1이면 축마다 앞 5문항). 채점 = 축마다 앞 글자 문항 평균 동의 − 뒤 글자 문항 평균 동의 (2026-10-10 변경: 문항 수 차이·'다 그렇다' 습관 상쇄)
js/typepage.js    결과 막대·공유, 45~55%인 축은 '경계형 판정' + 글자 바꾼 유형 링크
- 2026-10-10 J/P 문항 6개 교체: 누구나 동의할 P 문항(마감 직전 집중 등)과 정리 습관 위주 J 문항 → 약속·결정 방식 위주 (ENFJ가 ENFP로 나온 운영자 피드백)
- 2026-10-10 60문항 전면 개정: 꼭·반드시·~해야 같은 강조/의무 표현 제거, 축이 섞이는 문항 정리(S/N=정보를 받아들이는 방식(구체·사실 vs 의미·가능성)만, 레시피·설명서·단골집처럼 성실성·익숙함 선호를 묻던 S 문항과 새 골목·생각 튐 같은 새로움 추구 N 문항 교체 / J/P=정리 습관이 아니라 결정·계획 방식 / T/F=누구나 동의할 공감 문항 제외). 축마다 15문항, 앞뒤 글자 7~8개씩, 빠른 검사용 앞 5문항은 양쪽 번갈아
- 2026-10-13 T 문항 7개 교체: INFJ가 INTJ로 나온 운영자 피드백 → F도 동의할 만한 T 문항(구체적 칭찬·일 잘하는 사람·솔직한 피드백·형평성 등)을 '감정을 희생하더라도 논리를 택하는' 문장으로
- 개선 후보: OEJTS처럼 양 끝에 두 문장을 놓는 양극 문항(A ←→ B) 형식이 '그렇다' 쏠림에 더 강함
js/match.js       궁합 점수(52~98), 케미 6축은 chemFit()으로 평균을 점수-6에 맞춤(2026-10-10): S/N 같음 +9, 다름 -4 등 + best/worst ±12~13 + 해시 흔들기 (tools/viz.py score()와 똑같이 유지)
                  2026-10-10 보강: 관계 선택(연인/친구/동료, #A-B-friend), 커플 이름·첫인상·잘 맞는 점·부딪히는 점·활동·싸움 TOP3·하면 좋은 말(data/match_plus.json groups 10조합=기질 NT/NF/SJ/SP 쌍), 케미 6축 레이더(chem(): 글자 규칙 계산, 설명 match_plus radar), 16유형 궁합 지도·16×16 궁합표
16유형 페이지      2026-10-10 보강(tools/build_pages.py sections()): 목차 칩, 능력치 레이더(types_plus stats 6축), 인지 기능 순서(viz.functions + match_plus functions), 연애 상세 4·일 상세 4·일상 스타일 4(돈·공부·SNS·여행) 카드, 하면 좋은/피할 말, 반전 매력, 하루 시간표, 궁합 지도. 문장 data/types_plus.json
js/charts.js, tools/viz.py  레이더 SVG(사이트 JS·정적 생성 Python 같은 모양), 궁합 히트맵 색 h1~h5
js/guess.js       상황 퀴즈 10문제 (data/situations.json 64개: 상황+반응+글자별 해설 letters+헷갈리는 오답 decoys), 2026-10-10 대사 맞히기에서 교체
js/dayquest.js    석사과정 하루 생존기: 12장면 선택 → 유형+생존 칭호+가짜 논문 제목 (data/dayquest.json)
js/speed.js       스피드 감별: 검사 문항을 보고 5초 안에 글자 고르기 15문제 (questions.json 재사용)
games.html        게임 모음 (메뉴 '게임'), js/balance.js 밸런스 16문제
js/test.js 화면   시험지 콘셉트: 응시 안내 표지 → 4교시(15문항씩, 교시별 형광펜 색) → 교시마다 쉬는 시간 화면
data/types.json   긴 문단(summary·love·work·friend·stress·tips)에 **굵게**·__밑줄__ 표시 → common.js md() / tools/common.py md()로 그림, 이미지·캡션엔 plain()으로 제거
data/             문장 원본 JSON (types, questions, balance, quiz, match, insta_topics 60개)
tools/            생성기 (common.py, build_pages.py, build_daily.py, og_make.py, post_daily.py, ig.py, fonts/)
.github/workflows/daily.yml      매일 한국 00:05 build_daily → 커밋(작성자 황민수) → 배포
.github/workflows/instagram.yml  매일 한국 08:00 post_daily (Secrets IG_USER_ID·IG_ACCESS_TOKEN 없으면 건너뜀)
tools/reel_v2.py  매일 릴스(2026-10-12부터, 숏폼 스타일): 후킹 1.7초(검정+형광펜 쓱) → 16유형 1초 컷(그룹 형광펜 색 화면, 큰 유형 글자, 스티커 문장 톡, 진행 막대) → 노란 마무리, 일요일은 공감 포인트 6컷+체크. 120bpm 비트+컷마다 팝(music2). 약 21초
tools/build_reel.py  (예전) 매일 릴스(1080×1920, 약 25초, 직접 합성한 경쾌한 배경음 music() + 장면 전환 톡 소리, 2026-10-10 추가): 주제 표지 → 4그룹 화면에서 유형이 한 줄씩 등장 → 마무리 (일요일은 유형 공감 포인트 6개). 일요일 스토리1은 story_type() 전용 디자인(공감 체크리스트+찰떡 궁합, 2026-10-11). build_daily.py가 00시에 today/reel.mp4·reel_cover.jpg로 같이 만듦 (ffmpeg)
.github/workflows/reel.yml       매일 한국 19:00 tools/post_reel.py → ig.publish_reel (media_type=REELS, share_to_feed=false: 릴스 탭에만 보이고 게시물 그리드에서는 뺌, 2026-10-10 운영자 요청). 인스타 음원은 API로 못 붙임
.github/workflows/reply.yml      1시간마다 댓글 자동 답글 (tools/reply_comments.py: 유형 적으면 연구 자료 링크, 두 유형이면 궁합 링크) + DM(비공개 답장, 페이지 fb_page_id/messages, recipient.comment_id). DM은 instagram_manage_messages·pages_messaging 권한 + 인스타 '메시지 액세스 허용' + 앱 검수(일반 사용자) 필요, 실패하면 답글만 (2026-10-10). 반응은 유형(영문·한글 별명 엔프피 등)·키워드(mbti·엠비티아이·링크·검사·테스트·궁합·결과·사이트·주소·어디·알려·궁금·디엠/dm·보내·📩)가 있는 댓글만, 그 밖은 아무것도 안 함(운영자 결정)
api/ig-webhook.js  실시간 댓글(2026-10-10): Meta 웹훅(Instagram comments) → 서명 확인 → DM + 대댓글. Vercel 환경 변수 IG_ACCESS_TOKEN·IG_USER_ID·FB_PAGE_ID·META_APP_SECRET·IG_VERIFY_TOKEN. 페이지 구독은 Actions '인스타 실시간 연결'(tools/ig_subscribe.py)
tools/threads.py + .github/workflows/threads.yml  쓰레드 @mbti_ms.course 자동 게시(2026-10-10): 09:00 밸런스 토론(2026-10-13부터 토론 카드 today/th_debate.jpg = rank_card.debate_card, build_daily가 00시에 그림 + 말머리 HOOK·유도문 ASK 5종 번갈아, 링크는 본문 대신 첫 답글), 19:00 오늘의 세미나(이미지 6장+유형 6줄+링크), 20:35 저녁 카드(card 모드, 인스타 20:30과 같은 그림). reply.yml에서 1시간마다 쓰레드 답글(유형 있는 댓글만). Secrets THREADS_ACCESS_TOKEN(60일, 2026-12-09쯤 만료 → 11월 말 재발급, 앱 'MBTI 석사과정 쓰레드' 사용자 토큰 생성기)
.github/workflows/check.yml      수동 '인스타 게시물 점검'(읽기 전용, tools/ig_check.py): 최근 20개 게시물 목록 + 첫 학기 게시물 이미지가 새 그림인지 비교 (2026-10-09 확인: 6장 모두 새 그림, 2학기 게시물은 없음)
.github/workflows/intro.yml      고정 게시물 '개강 안내' 3장 1회 게시 (수동, share/intro/ ← tools/brand.py)
brand/            프로필 사진·하이라이트 표지·소개글.txt (API로 못 바꿔서 운영자가 앱에서 직접, 배포 제외)
```
- 인스타 순서: 월~토 주제 60개 차례(tools/site.json start=2026-10-10, topic_offset=6 → 주제 0~5는 첫날 묶음 '특강 No.1~6'으로 이미 게시), 일요일 유형 탐구 16유형 차례
- 해시태그: build_daily.tags() 기본 7개(#MBTI #MBTI공감 #MBTI유형 #MBTI밈 #성격유형 #MBTI검사 #MBTI석사과정) + 주제 태그 + 날마다 바뀌는 4개 + 유형 3개
- 첫날 묶음(2026-10-09): tools/batch.py → share/batch/ + tools/data/insta_batch.json, Actions '인스타 여러 개 올리기'(batch.yml, post_batch.py). 콘텐츠 6개 → 고정용 3장(오른쪽 조각부터) → 스토리 3장. 고정은 운영자가 앱에서 pin_3, pin_2, pin_1 순서로 고정해야 프로필에서 1·2·3 순서가 됨
- 2026-10-09 '개강 안내' 3장(intro.yml) 게시 완료
- 2026-10-10 고정 3장 v4: 일반 피드와 구분되게 검정 배경 + '고정 1/3' 꼬리표 (tools/pins_v4.py dark --post → share/pin4/ + insta_batch.json, 휴대폰 화면 캡처 tools/data/shot_home·shot_result 새로 찍음). 고정은 운영자가 앱에서 3→2→1 순서로
- 문장을 고치면 build_pages.py / og_make.py 다시 실행 후 커밋

## 로컬에서 보기
`python -m http.server 5173` → http://localhost:5173 (주소가 / 기준이라 저장소 맨 위에서 실행)

## 작업 원칙
- (2026-10-10 운영자 요청) 바꾼 결과는 먼저 캡처·샘플로 보여 주고, '올려도 된다'는 승인을 받은 뒤에 커밋·푸시(배포)한다
- 비밀키는 코드에 넣지 않음 (GitHub Secrets)
- 데이터·이미지 생성기를 고친 뒤에는 실제로 실행해 이미지를 눈으로 확인
- 저녁 한 장 카드 (2026-10-12 운영자 승인): 매일 한국 20:30 tools/post_rank.py, 짝수 날 'OO 제일 ~한 MBTI 순위 TOP5'(data/rank_topics.json 15개 → share/rank/r01~15.jpg), 홀수 날 'MBTI별 ~하는 이유'(16유형 한 줄씩, data/why_topics.json 15개, pick=빨간 칸 → w01~15.jpg). 2026-10-12=r01부터. 그림은 tools/rank_card.py(문장 고치면 다시 실행 후 커밋). rank.yml + Vercel Cron job=rank. 주제 30개를 다 쓰면 처음부터 다시 돌므로 새 주제를 JSON에 추가
- 검색 등록 (2026-10-12): 네이버 서치어드바이저·구글 서치 콘솔 소유 확인 태그(index.html), 사이트맵 제출은 운영자. index.html에 WebSite JSON-LD(이름·별칭·인스타/쓰레드 sameAs)
- Vercel Cron(Hobby)은 지정한 '시' 안 아무 때나 실행됨 (2026-10-12 첫 실행: 19:41 릴스, 19:42 쓰레드, 20:45 저녁 카드)
- RSS (2026-10-13 운영자 승인): feed.xml = 최근 30일 오늘의 세미나 페이지, build_pages.feed()가 sitemap()과 함께 매일 갱신(daily.yml git add). index.html에 alternate 링크. 네이버 서치어드바이저 'RSS 제출'은 운영자
- 검색용 순위·이유 페이지 (2026-10-13 운영자 승인): rank/r01~15·w01~15.html + rank/index.html ← tools/build_rank_pages.py (카드 이미지 + 글자 표 + 다른 발표 6개 링크, og 이미지=카드). tools/rank_card.py를 실행하면 이미지·페이지·sitemap이 함께 갱신
- 쿠팡 파트너스 (2026-10-13 운영자 승인, ID AF1322845): 유형 페이지 '부록. ○○형 연구생의 필수 장비'(tools/build_pages.py GEAR, 기질 그룹별 검색 결과 링크 4개, rel=sponsored, 수수료 고지 문구) + privacy.html 안내
- 쿠팡 확장 (2026-10-13): 필수 장비 버튼을 메인(js/gear.js, 내 유형 그룹 또는 날마다)·유형 페이지 위쪽(공유 아래)·오늘의 세미나(gear_day)·순위/이유 페이지(1위·pick 그룹)에 한 번씩. GEAR·gear()는 tools/common.py로 옮김. js/outlink.js(common.js가 불러옴): 인앱 브라우저에서 바깥 브라우저·쿠팡 앱으로 넘김
- 스토리 공유 (2026-10-14 운영자 승인): js/card.js 스토리 카드(1080×1920) 아래 '@mbti_ms.course' 노란 태그 스티커 + '태그하고 올리면 연구진이 스토리에서 소개' 문구, 버튼 이름 '인스타 스토리', 저장 뒤 storyGuide() 안내창(올리는 법 3단계 + 계정·링크 복사). 태그된 스토리는 운영자가 앱에서 '스토리에 추가'로 소개
- 오늘 들러 볼 게시물 (2026-10-14 운영자 승인): tools/engage.py build → engage/today.json, 관리자 페이지 '오늘 들러 볼 게시물'(계정별 접기, 댓글 예시 2개 복사, 게시물 열기). 공식 API 해시태그 읽기만(7일 30개 제한 → 고정 14개: MBTI 8·사주 6), 한국어·72시간 안·홍보 단어 제외, 반응 많고 댓글 적은 순 12개씩. 댓글·팔로우는 운영자가 직접(자동 팔로우·댓글은 API 미지원+규정 위반이라 하지 않음). 매일 07:10 Vercel Cron job=engage + engage.yml 예비 08:40
- 관리자 탭 (2026-10-14 운영자 승인): admin.js sectionTabs()가 h2마다 묶어 탭(.stabs, 휴대폰은 옆으로 밀기·위에 붙음, PC는 줄바꿈)으로 하나씩 보여 줌. 마지막 탭은 localStorage mbti_admin_tab
- 연구실 메뉴 (2026-10-15 운영자 승인): 메뉴 '연구실'(lab.html, common.js LABS로 하위 페이지도 강조). 01 우리 모임 연구(group.html + js/group.js: 3~10명 이름·유형 → 팀 이름·평균 궁합(match.js score 복사)·성향 분포·역할 12개·최고/최저 짝·여행 상황, #g=이름.유형~…) / 02 연애 연구실(love.html + js/love.js + data/love.json: 12문항 3축 → 연애 유형 8종, #코드) / 03 진로 연구실(career.html + js/career.js + data/career.json: 유형 고르면 처방·일 방식·직업·환경·동료) / 04 학위 수여식(diploma.html + js/diploma.js: 이름·유형 → 1080×1350 학위증 캔버스, 능력치 레이더(types_plus stats)·성향 네 글자 칸·학위 논문 제목·빨간 도장). 검사 결과 페이지 공유에 '학위증 받기'(typepage.js). sitemap에 5쪽 추가
- 다음에 알려 드릴 것: MBTI × 사주(내팔내본) 연결 기능 (운영자 '나중에 다시 알려줘')
- 오늘의 MBTI 탭 (2026-10-16 운영자 승인): today 페이지를 [오늘의 세미나]/[토론] 탭으로 나눔(build_daily.web(), .ttabs/.tpane). 토론 탭 = 오늘의 토론 주제(매일) + 이번 주 토론 주제(week_debate(): 월요일마다 바뀜, 오늘 문제와 겹치면 다음 문제). 주소 today/#debate면 토론 탭으로 열림
- 관리자 숨은 입구 (2026-10-16 운영자 승인, 내팔내본과 같은 방식): 바닥글 테마 선택 앞 '화면' 글자를 3초 안에 5번 누르면 /manage.html (common.js adminDoor). 관리자 로그인한 기기는 localStorage mbti_admin_dev=1 → 바닥글 오른쪽 아래 작은 '관리' 링크. 관리자 페이지 맨 아래 '이 기기 등록 해제'
- 광고 클릭 통계 (2026-10-16 운영자 승인): js/outlink.js가 쿠팡 링크 클릭 때 log("ad",{target:자리, result:물건}) (관리자 등록 기기 제외). supabase/mbti_update_1.sql = kind 'ad' 허용 + 연구실 게임 이름(group·love·career·diploma) 허용 + mbti.get_ads(관리자 '광고' 탭, admin.js adSection). SQL은 운영자가 Supabase SQL Editor에서 실행, 2026-10-16 실행 완료(실행 전엔 서버가 조용히 버리고 탭에 안내만). 방문 수에는 영향 없음. 내팔내본은 DB 변경 없이 visit page='ad·자리·물건'으로 이미 구현
- 방문 세 가지 (2026-10-16 운영자 승인): ① 페이지 본 횟수(모든 열람) ② 방문자 하루 1번(common.js가 localStorage mbti_lastVisit 한국 날짜로 new_today 전송) ③ 처음 온 기기(revisit=false). supabase/mbti_update_2.sql = new_today 칸 + log_event 저장 + mbti.get_visits → 관리자 '방문 추이' visitCards + 하루 1번 막대. ②는 SQL 실행 시각부터 (2026-10-16 실행 완료)
- 생활 연구 (2026-10-19 운영자 승인): 실생활 주제 넘겨 보기 8장(표지·왜·기질 4장·이번 주 할 일·마무리), 사진 배경 + 형광펜 강조 + 정보 많이. 문장 data/life_topics.json(9편, 주제마다 labels 꼬리표), 그림 tools/life_card.py → share/life/{id}/1~8.jpg. 사진은 Pixabay(Secrets PIXABAY_API_KEY, 상업 이용 가능·출처 표기 의무 없음, share/life/photos/credits.txt). 문장·코드를 올리면 life.yml이 저절로 그림을 다시 그려 커밋. 게시 tools/post_life.py 화·금 21:00(Vercel Cron job=life + life_post.yml 예비 23:00), 2026-10-20(화)=No.1부터 차례대로, 다 쓰면 처음부터 → 새 주제를 JSON 끝에 추가
- 코덱스 평가 반영 MBTI 1·2차 (2026-10-20 운영자 승인): ① 경계 축 2개 이상이면 유형 표지 위 '고르게 나타났어요' 노란 상자 + 도장 '혼합 판정'(typepage.js mixed) ② 빠른 검사 탭 제목 20문항 ③ 응답 양끝 '전혀 아니다/매우 그렇다' + 고른 강도 글자(#pick), 넘김 0.38초 ④ 검사 열람 대비 완료율(common.js가 빠른 검사 열람을 page '/test.html?quick'로 기록, admin testRate) ⑤ 홈 세 갈래 카드(.paths: 내 유형 알아보기/놀기/친구와 함께) — 히어로의 버튼 줄·knowme 링크 제거 ⑥ 유형 페이지 30초 요약(build_pages quick30: 한 줄·강점2·조심1·기억할 한마디 + 상황별 바로가기) 결과 막대 바로 아래, 전체 목차는 details로 접음, 연애·일·친구 끝에 연구실 연결(lablink) ⑦ .stamp[hidden] 버그 수정
- 메뉴 이름 (2026-10-21 운영자 승인): 로비·시험 응시·연구 자료·연구실·과방·궁합·오늘의 MBTI (common.js MENU). 상황 퀴즈(guess.js): 답을 고르면 문제 박스 오른쪽 위 '다음 문제 →'(7초 자동 넘김, '멈춤'), 왼쪽 위 '← 이전 문제'로 고른 답·해설 다시 보기
- 내 연구 기록 (2026-11-04 운영자 승인): 검사 시작 화면에 응시자 이름(닉네임) 칸(localStorage mbti_nick), 검사 끝나면 기록 저장(common.js addHistory, localStorage mbti_history 최근 30개: id·날짜·이름·유형·pct·quick) → 결과 주소 #p=..&r=기록id(typepage가 이름·날짜 표시, 공유 링크엔 r 빼고 비율만). records.html + js/records.js(noindex): 기록별 4축 % 막대·결과 다시 보기·지우기, 위에 '다시 검사해 보기'·빠른 검사 버튼. 홈 내 유형 옆 '내 기록 n개'. 서버에는 이름 안 보냄(통계는 유형·비율만), privacy.html 안내
- 시각 연출 (2026-11-08 운영자 승인, js/viz2.js): ① reveal: 검사 직후에만(test.js가 sessionStorage mbti_reveal=기록id) 결과 발표 오버레이 약 4초(글자별 형광펜·막대 차오름·도장·종이 조각, prefers-reduced-motion이면 생략) ② maps: 결과 막대 아래 성향 지도 2장(E/I×S/N, T/F×J/P, 내 칸 형광펜 + 빨간 점) ③ trend: records.html 위 회차별 4축 꺾은선(2회 이상, 최근 10회). CSS에 없던 var(--card)를 var(--paper)로 바꿈(홈 카드·30초 요약·기록 카드 배경이 투명했던 것)
- 궁합 관찰 기록 (2026-11-11 운영자 승인): 'A와 B가 서로 최애인 이유' 16장면(상황 → 따옴표 대사 → 작은 결과) 넘겨 보기 5장, 공책 디자인(줄 공책·빨간 여백선·마스킹테이프·HELLO 이름표, 대사 형광펜은 두 유형 기질색 번갈아). 문장 data/pair_topics.json 11쌍, 그림 tools/pair_card.py → share/pair/{id}/1~5.jpg(문장 고치면 다시 실행 후 커밋). 게시 tools/post_pair.py 수·일 21:00(Vercel Cron job=pair + pair_post.yml 예비 23:00), 2026-11-15(일)=INTJ-ENFP부터 차례대로. 대화가 이어지는 이야기형(build_story)은 운영자가 '오글거림'으로 보류 — 코드만 남김
  - 단계형으로 바꿈 (2026-11-11 운영자 승인 '다 올려'): 11쌍 모두 'A가 B에게 ○○ 5단계'(stages 5개·head, 장마다 한 단계 3·4·3·3·3장면, 위에 단계 칸 HEAT·대사 형광펜은 연한 HEAT_HL). 캡션에 단계 흐름 한 줄, 연구 노트 글은 단계별 소제목
- 메뉴 정리 B안 (2026-11-11 운영자 승인, 내팔내본과 같은 방식): 큰 메뉴 5개(시험 응시·연구 자료·궁합·과방·연구 노트) + 아래 작은 탭 줄(.subnav, 지금 탭은 노란 밑줄). common.js NAV 한 곳([이름, 주소, 아이콘, 작은 탭 목록, 강조할 주소 앞부분]), 로고=로비. 휴대폰은 큰 메뉴 5칸 한 줄(아이콘 위·글자 아래)
- 연구 노트 (2026-11-11 운영자 요청 '인스타 콘텐츠를 블로그처럼'): tools/build_notes.py → notes/index.html(종류 칩 ?s=seminar|rank|life|pair) + notes/life-{id}.html(그림 8장 넘겨 보기 + 글 전체)·notes/pair-{id}.html. 오늘의 세미나·순위는 이미 있는 today/·rank/ 페이지로 연결. 게시 일정 계산으로 오늘까지 올라간 것만. daily.yml이 매일 00시 실행, sitemap에 포함, 바닥글 링크
- MBTI × 사주 연구실 (2026-11-11 운영자 승인, 내팔내본과 연결): saju.html + js/saju.js (연구실 05, 과방 작은 탭 'MBTI × 사주'). 생년월일(양력·음력, 시간 없음) + 유형(글자 고르기) → 일간과 겹쳐 논문 표지(.sj-cover: 한자 타일 × 유형 타일·조합 이름·운명 싱크로율·판정 도장) → 네 글자 대조표 → 같은 말 하는 곳 → 숨은 모습 → 한마디 → 내팔내본 mbti.html#m=코드 링크. 계산·문장 js/mbti_saju.js는 내팔내본과 똑같은 파일(고치면 양쪽 복사). 생년월일은 서버로 보내지 않음. 유형 페이지 '연구실 연결'·결과 공유 상자 '사주와 비교'(/saju.html?t=유형)
- 메뉴 이름 대학원식 (2026-11-11 운영자 요청, 2026-11-12 순서: 입학시험·공동 연구·연구실·도서관·학술지): 입학시험(정규 시험 60·수시 시험 20·내 성적 기록부) / 도서관(16유형 학위논문·오늘의 세미나·학회 발표) / 공동 연구(1:1 궁합 연구·우리 모임 연구·연애 연구실·사주학과 공동 연구) / 과방(실습·퀴즈·생존기·스피드·밸런스 토론·진로 상담실·학위 수여식·연구실 전체) / 학술지(=연구 노트 /notes/, 페이지 제목 'MBTI 학술지'). 작은 탭 줄 맨 앞에 검은 건물 이름표(common.js DEPT: 입학처·중앙도서관·공동연구소·학생회관·학술지 편집실). MBTI × 사주 싱크로율 최저 50%(50~96)
- 메뉴·디자인 2차 (2026-11-12 운영자 요청): 도서관 작은 탭에 '오늘의 토론'(/today/#debate) 따로 — today 페이지 안 탭 버튼(.ttabs)은 숨기고 common.js가 #debate/작은 탭 클릭으로 토론·세미나 전환. '과방'→'연구실'(건물 이름 '대학원 연구동'), '실습 모음'과 '연구실 전체'를 games.html 한 쪽(대학원 연구동 안내도: 1F 실습실 4개 · 2F 전공 연구실 5개, #labs)으로 합치고 lab.html은 games.html#labs로 넘김(noindex, sitemap 제외). 건물마다 다른 분위기: common.js가 body[data-sec](exam·lib·co·lab·jnl)를 붙이고 css 맨 끝에서 색(--sec 노랑·하늘·분홍·민트·보라)·작은 탭 줄 배경·배경 무늬(입학처 빨간 답안지 여백선·도서관 줄 노트·공동연구소 점 모눈·연구동 모눈종이)·장식(입학처 카드 위 띠, 도서관 청구기호 라벨·파란 표 머리, 공동연구소 분홍 두 겹 그림자, 연구동 층 표시 h2.floor, 학술지 잡지 머리줄+VOL 표기)
- 첫 화면 개편 (2026-11-12 운영자 '정돈되고 한눈에, 시각적으로 흥미롭게'): index.html .home — ① 왼쪽 입학 안내 + 수험표 카드(.ticket: 정규 시험/수시 시험, '무료 응시' 도장) + 내 유형, 오른쪽 16유형 주기율표(.ptable: 기질별 한 줄·번호 01~16·별명, 내 유형은 '나' 도장) ② 오늘의 캠퍼스 게시판(.board: 코르크 판 메모 3장 = today/post.json의 오늘의 세미나 제목·한 줄, 오늘의 토론 A vs B, 학술지) ③ 캠퍼스 안내도(.bldgs: 공동연구소·대학원 연구동·중앙도서관, 메뉴 건물 색·무늬 그대로) ④ 필수 장비(쿠팡). 예전 세 갈래 카드(.paths)·실습 과목·16유형 타일 목록은 뺌. 오늘의 세미나/토론 페이지 첫 라벨 위 여백(.tpane>.eyebrow), '오늘의 토론 참여하기' 버튼도 작은 탭 강조 따라감
- 유형 페이지 그림 추가 (2026-11-12 운영자 '시각적으로 흥미로운 것', tools/type_viz.py): ① 연구생 학생증(.idcard, 30초 요약 아래: 사진 자리 실루엣·성명·학번 2026-기질-번호·전공·별명·주무기=주기능 별명·바코드·'재학 인증' 도장) ② 하루 시간표를 '그림 3. 하루 에너지 그래프'로(.dc-card: 6~24시 꺾은선, 에너지=J는 아침 높고 P는 저녁 높음·E는 낮~저녁 +·I는 밤 혼자 충전 +, 번호 동그라미와 아래 목록 번호 같음) ③ 궁합 '그림 4. 궁합 별자리'(.cs-card: 가운데 내 유형, 둘레 15유형 기질 순서, 별 크기=viz.score, 찰떡=빨간 굵은 선·삐걱=점선), 예전 궁합 지도는 그림 5. 그림 1·2 상자는 높이·위쪽 맞춤(.vizrow stretch)
- 오늘의 토론 공유 (2026-11-12 운영자 '토론은 공유가 있어야 재밌지'): js/debate.js(common.js가 .debate 있을 때만 불러옴 → 옛 날짜 페이지도 적용): A/B 고르면 아래에 결과 제출함(card.js shareBox: 공유하기 문구 '[No.n 오늘의 토론 주제] 나는 A! "…" 골랐어 너는 A? B?' + /today/#debate 링크·링크 복사·이미지(큰 A/B·'감각 S 쪽 연구생'·고른 문장·'토론 참여' 도장)·인스타 스토리·밸런스 게임)
- 단조로움 개선 (2026-11-12 운영자 '토론 공유 이미지·학생증·그래프·별자리·유형 페이지·사이트 전반 모두'): ① 토론 공유 이미지는 debate.js drawDebate(줄 노트 바탕·'너라면 어느 쪽?'·A/B 두 상자(고른 쪽 색·굵은 테두리·'내 선택' 도장, 안 고른 쪽 흐리게)·VS·고른 쪽으로 기운 저울·'감각 S 쪽 연구생' 형광펜), card.js shareBox가 o.draw가 있으면 그걸로 그림 ② 학생증 살짝 기울임·사선 줄무늬 머리·홀로그램 스티커·목걸이 구멍·대학원장 서명 / 하루 그래프 아침·낮·저녁·밤 배경 띠+해·달+'에너지 최고' 표시 / 궁합 별자리 밤하늘(어두운 카드·반짝이는 작은 별·궤도 점선·빛나는 찰떡 선) ③ 유형 페이지 섹션 모양: 강점과 한계 +/− 카드(✓·!), 공감 포인트는 눌러서 체크하는 목록 + 'n/6 해당 · 빼박 ENFJ 판정'(typepage.js), 자주 하는 말은 말풍선(좌우 번갈아), 어울리는 직업은 명함 카드 ④ 사이트 전반: common.js가 스크롤하면 카드·제목이 살짝 떠오르며 나타남(.rv/.in, 움직임 줄이기면 안 함, 인쇄는 그대로), 카드에 마우스 올리면 살짝 들림
  - 휴대폰에서 스크롤할 때 아이콘이 깜빡여(운영자 제보) 나타남은 투명도만 바뀌게(위로 뜨는 움직임 없앰) + 아이콘(.ic·.bub)을 별도 레이어로. 운영자가 효과는 좋다고 해서 휴대폰에서도 유지
- 티스토리 홍보 (2026-11-12 운영자 요청, MBTI 석사과정 전용 블로그 — 내팔내본은 따로): 티스토리는 글쓰기 API가 없어(2024 종료) tools/build_blogkit.py가 '붙여넣기용 글'을 만들고, 운영자가 로그인해 둔 크롬에서 Claude 브라우저 세션이 올림. blogkit/index.html(월·수·금 일정, 2026-11-16 시작, 66편 ~2027-04-16, 오늘 줄 노랑) + blogkit/{날짜}.html(제목·태그·본문 HTML 복사 버튼, 미리 보기, '올림 표시'는 그 기기 localStorage blogkit_done). 글 종류 차례: 순위 15 → 16유형 16 → 이유 15 → 궁합 단계 11 → 생활 연구 9 (사이트 글 그대로가 아니라 도입·기질별 정리·FAQ를 붙이고 원문은 사이트 링크, 이미지는 사이트 주소). noindex + robots.txt Disallow /blogkit/. daily.yml이 매일 다시 만듦
  - 2026-11-13 블로그 생성 완료 https://mbti-ms.tistory.com (카테고리 순위·16유형·이유·궁합·생활 연구, 첫 글 /1 소개글). 운영 방식 변경(운영자): 12편씩 묶어 티스토리 '예약 발행'(월·수·금 08:00), 운영자 PC 브리지 환경 'D:\★ Claude 작업장'(env_015kN18UsxMMbbfQHSXj3Go7)의 Claude in Chrome 세션이 예약을 걸고, 묶음이 끝나기 4일 전 이 클라우드 세션이 다음 묶음을 할지 운영자에게 물음(send_later). 1차분 12편 다중 점검(77건 확인) 반영: 순위 '왜' 상자를 TOP5 글자 겹침으로 계산(지어낸 '같은 기질' 문장 삭제), cta 부제 style 따옴표, 을/를·이에요/예요·와/과 받침 처리, 이유 '반응이 많았어요'·'친구 태그' 삭제, 태그는 데이터 tags 칸(rank·why·life에 theme·tags 추가), 16유형 글은 요약+FAQ+궁합 링크(사이트 글 통째 복사 줄임), 궁합 글은 match_plus 기질 조합(첫인상·잘 맞는 점·부딪히는 점·관계·다툼·말)과 점수·등급 추가 + pair_topics rel(lover/friend/coworker)로 궁합 링크, 밝은 배경엔 글자색 고정(어두운 스킨), schedule은 같은 theme이 6칸 안에 겹치지 않게. 데이터 수정: INFJ '밤을 새워요'·연애 문장, burnout '몸 쓰는 일', ISTJ-ESFP 마지막 장면(다이어리 반복 일정)
  - 1차분 예약 완료(2026-11-13, PC 세션): mbti-ms.tistory.com/2~/13 = 11/16~12/11 월·수·금 08:00 공개 예약. 스킨 Odyssey HTML </head> 앞 <style id="ms-skin">로 사이트 디자인(크림 배경·검은 테두리 카드·노랑 형광펜·Pretendard·학사모 로고) 적용 — 고칠 땐 이 블록만. 티스토리 자동화 팁: 스킨 편집·HTML 모드 전환은 네이티브 confirm → 먼저 window.confirm=()=>true. 2차분 알림 send_later 2026-12-07 10:00(KST)
  - 검색 등록(2026-11-13): 구글 서치 콘솔(URL 접두어, HTML 태그) 소유 확인·sitemap.xml 제출·/1 색인 요청은 PC 세션이 함. 네이버 서치어드바이저는 Claude in Chrome 안전 제한으로 열리지 않아 운영자가 직접 등록·사이트맵·RSS·/1 수집 요청(확인 태그는 PC 세션이 스킨 head의 구글 태그 아래에 넣음). 다음 웹마스터도구는 robots.txt 방식이라 티스토리에서 불가 → 생략. 이 클라우드 세션의 send_later 알림이 ACCESS_DENIED로 실패한 적 있음(2026-11-13) → 12/7 2차분 알림이 안 올 수 있어 운영자에게 캘린더 백업 안내함
- 링크 미리보기 통일 (2026-11-13 운영자 '예쁜 걸로 통일'): tools/og_cards.py가 1200×630 카드 74장을 HTML→크롬 캡처로 만듦(논문 표지 틀·학사모 로고·건물 이름표·큰 제목 형광펜·오른쪽 그림·주소줄). og.png(홈: 16유형 주기율표) · og/test(수험표) · og/match · og/lab · og/lib · og/notes · og/today · og/saju · og/{TYPE} 16 · og/rank/r01~15·w01~15 · og/life/{id} 9 · og/pair/{id} 11. common.page()가 경로별 기본 카드(OG_BY_PATH)와 ?v=3을 붙임(카톡 캐시 갱신용, 카드 바꾸면 v 올리기), 손으로 쓴 html은 og:image 직접 지정, 지난 today/*.html은 og/today.png로 일괄 교체. 순위·학술지 페이지는 세로 인스타 그림 대신 카드. 티스토리 글 첫 그림(대표 이미지)도 같은 카드(build_blogkit img). 예전 tools/og_make.py는 더 안 씀. 문장 바꾸면 python tools/og_cards.py 다시 실행
- 낙서 캐릭터 16종 (2026-11-13 운영자 승인 '캐릭터 좋아, 1~4번 다 넣어'): tools/doodle.py → img/char/{TYPE}.svg(전신 300×340) + img/char/face/{TYPE}.svg(학사모~얼굴 정사각형). 같은 종족(학사모 쓴 말랑한 연구생)이지만 체형이 유형마다 다름(D 표: H 키·wt 위 폭·wb 아래 폭·lean 기울기·box 각짐·bulge) + 표정·포즈·소품·머리 장식, 검은 낙서 선(feTurbulence 흔들림) + 기질색 형광펜 칠(선 밖으로 살짝). 글자는 SVG에 넣지 않음. 별명은 우리 사이트 별명(16Personalities 별명 금지). 쓰는 곳: ① 유형 페이지 학생증 사진(type_viz.student_card) ② 유형 미리보기 카드 og/{TYPE}.png(og_cards.c_type, ?v=4) ③ 첫 화면 주기율표 칸 오른쪽 위 얼굴(index.html .pt-face, 홈 칸의 별명 small은 숨기고 title로) ④ 결과 공유 이미지·스토리(card.js drawCard d.char, 표지 왼쪽 위)·학위증(diploma.js 왼쪽 아래, 도장과 짝). 그림을 고치면 python tools/doodle.py → og_cards.py → build_pages.py
  - 2차 자리 (2026-11-13 운영자 '올려, 이어서 해'): ⑤ 1:1 궁합 결과 위 두 캐릭터가 마주 봄(match.js .vs-ch, 오른쪽은 좌우 뒤집기, 가운데 85점↑ 꽉 찬 하트·70점↑ 빈 하트·그 아래 '?', SVG) ⑥ 검사 직후 결과 발표 연출에 캐릭터가 뿅(viz2.js .rv-ch) ⑦ 16유형 목록 칸의 작은 레이더 자리에 얼굴(build_pages index_page) + 유형 페이지 아래 '다른 유형' 칸 얼굴 ⑧ 우리 모임 연구 역할 카드 얼굴(group.js .gface) ⑨ 미리보기 카드 og/match(INTJ♥ENFP 캐릭터)·og/lib(주기율표 칸 얼굴) ?v=4. 어두운 화면: 전신 캐릭터는 모양 따라 흰 테두리(스티커, --sticker), 얼굴 그림은 기질색 동그라미(.tile img.face·.tf·.gface), 첫 화면 주기율표는 배경 없이
- 도장 B·C (2026-11-13 운영자 '동그라미 도장이 도장 같지 않다' → 'B·C 섞는 안'): 화면 속 도장은 B 사각 직인(양각: 붉은 테두리 + 붉은 글자 2줄, 인주 질감 = feTurbulence 구멍·번짐·살짝 기울임). js/stamp.js sealSVG + common.js watchStamps()가 모든 페이지의 .stamp(예전 동그라미)를 바꾸고 나중에 그려지는 결과도 지켜봄(.stamp:not(.sv)는 숨겨 깜빡임 방지). 결과 발표 연출(viz2.js rv-stamp)도 같은 직인. 저장 이미지(card.js drawCard 공유 카드·토론 '내 선택')는 C 고무 도장(drawRubber: 두 줄 테두리·위 'MBTI 석사과정'·가운데 글자·아래 오늘 날짜, 캔버스에 점 지우기로 인주 질감). 학위증은 원장 이름 끝에 큰 사각 직인(drawSeal). og 카드는 tools/stamp.py seal2(JS와 같은 배치). 인스타 이미지(파이썬 PIL)는 build_daily.stamp()를 같은 사각 직인으로(2026-11-14, 예전 동그라미 자리 그대로·한 변 r*1.9, 숫자는 한 칸, 인주 점은 글자로 씨앗) — rank_card·life_card·pair_card·오늘의 세미나·쓰레드 토론 카드 모두
- 학생증 무지개 홀로그램 스티커(.id-holo)는 뺌(2026-11-13 운영자 '무지개빛 동그라미 뭐야', 이름 글자와 겹침). 주기율표 어두운 화면은 칸을 형광펜 색 그대로(var(--hl)), 얼굴 그림 가장자리 흐림은 운영자 '어색' → 딱 잘린 정사각형으로 되돌림
- 블로그 버튼 (2026-11-13 운영자 '홈페이지에서 블로그로 바로, 인스타 버튼 옆에'): common.js SITE.blog=https://mbti-ms.tistory.com, 머리말 .sns 안 노란 .blogbtn이 안쪽·인스타가 바깥쪽(2026-11-13 운영자)(img/i/blog.svg 공책+연필 선 아이콘, 새 창), 바닥글 인스타 카드 옆 '연구 노트 블로그' 카드(.snscards 2열, 휴대폰 1열) + 바닥글 글 링크 '블로그'. 휴대폰 380px 이하는 로고 작은 영문 숨김. PC(601px~)는 로고 영문을 아래 줄로(.logo grid) + .sns 왼쪽 여백 12px (운영자 '학술지 버튼과 겹치나?')
- 블로그 글 사진 (2026-11-13): img/blog/home·type·match·test·lab·library.jpg = 새 디자인(캐릭터·사각 직인) 휴대폰 화면 캡처(780px 폭). 2026-11-13 PC 세션이 티스토리 /1 소개글 사진 6장([##_Image|kage@…_##])을 이 주소(img/blog/*.jpg?v=1, figure+figcaption)로 바꿈 — 사이트 화면이 바뀌면 같은 파일 이름으로 다시 찍으면 블로그 사진도 따라 바뀜. 티스토리 '꾸미기 → 모바일 → 티스토리 모바일웹 자동 연결: 사용하지 않습니다'로 바꿈(휴대폰에서도 Odyssey+ms-skin). 2026-11-14 PC 세션: ms-skin 블록 끝에 '/* mobile title fix 261114 */' 규칙 추가(휴대폰 폭 제목 칸 .box-meta left20/right40·title 줄바꿈, 백업 PC 'mbti-ms_백업/ms-skin_백업_261114.css.txt'), /1 대표이미지 = og.png 올림. 티스토리 로그인은 카카오 간편로그인(저장된 계정 선택만)
- 캐릭터 그림은 WebP (2026-11-13 운영자 '캐릭터 화질이 깨져 보여', 아이폰 사파리가 흔들림 필터 SVG를 1배로 그려 뭉개짐): tools/doodle.py raster()가 크롬으로 img/char/{TYPE}.webp(600×680)·face/{TYPE}.webp(192×192) 투명 배경을 만들고, 사이트(학생증·주기율표·목록·궁합·모임·결과 발표·공유 캔버스 charImg)는 모두 .webp를 씀. og 카드(크롬 캡처)는 그대로 svg
- 주기율표 기질 이름표(.pt-g)는 겉 상자 가로쓰기 + 안쪽 span만 세로쓰기(사파리에서 세로쓰기 칸이 행 높이만큼 안 늘어나 짧아 보이던 것, 2026-11-14)
- 유형 페이지 위쪽 압축 (2026-11-13 운영자 '윗부분이 길어 아래 재밌는 것까지 멀다'): 30초 요약에서 표지와 겹치는 한 줄 빼고 강점·조심·한마디를 이름표+한 줄(.q30-rows), 바로 가기는 한 줄(휴대폰 옆으로 밀기), 공유 상자 버튼 작게(.sbtn 34px 아이콘, 휴대폰 4~5칸, 모든 공유 상자 공통), 필수 장비(gtop)는 '강점과 한계' 뒤로. 휴대폰에서 첫 본문까지 2,173px → 1,430px
- 인스타 게시 이미지에 낙서 캐릭터 (2026-11-14 운영자 '게시 이미지 새 디자인으로 맞춰'): build_daily.char(im,t,x,y,w,face) = img/char WebP 붙이기. 오늘의 세미나 기질 표(유형 이름 앞 얼굴), 일요일 유형 탐구 표지(왼쪽 위 전신·오른쪽 위 직인)·스토리(직인 아래 전신, 소개 글 폭 줄임), 순위 카드(순위 옆 얼굴), 이유 카드(칸 앞 얼굴), 생활 연구 기질 장(유형 칸 아래 얼굴), 궁합 관찰 이름표(오른쪽 얼굴). share/rank·share/pair·share/life 다시 그림(블로그 글 안 그림도 같은 파일이라 따라 바뀜). 오늘의 세미나·쓰레드 카드는 매일 00:05 build_daily가 새로 그림. 릴스(영상)는 아직 그대로
- 메인 미리보기 카드 A안 (2026-11-13): 도장 없애고 제목 94px, 오른쪽 E/I·S/N·T/F·J/P 네 글자 카드, 왼쪽 글자와 카드(그림자 포함)의 바깥 여백 같게. og.png?v=4, 홈 og:title 'MBTI 석사과정 - 무료 MBTI 검사·16유형 학위논문'