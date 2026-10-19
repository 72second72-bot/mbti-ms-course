# -*- coding: utf-8 -*-
"""생활 연구 넘겨 보기 8장 게시 (화·금 한국 21:00, .github/workflows/life_post.yml / Vercel Cron job=life)
주제는 data/life_topics.json 순서대로, 2026-10-20(화)부터 화·금마다 한 편씩. 다 쓰면 처음부터 다시
그림은 tools/life_card.py가 미리 그려 share/life/{id}/1~8.jpg로 커밋해 둠 (life.yml)
이미 올렸으면 건너뜀. 늦게 돌아도 다음 날 새벽 6시 전이면 올림. --now면 요일·시간과 상관없이, --dry면 캡션만 출력"""
import os, sys, json
from datetime import datetime, timedelta, timezone, date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ig
from common import SITE, ROOT
from build_daily import tags
START = date(2026, 10, 20); DAYS = (1, 4)   # 화·금
now = datetime.now(timezone.utc) + timedelta(hours=9); d = (now - timedelta(hours=6)).date()
force = "--now" in sys.argv or "--dry" in sys.argv
if not force and (d.weekday() not in DAYS or not (now.hour >= 21 or now.hour < 6)): print("생활 연구는 화·금 21시 이후에 올려요"); sys.exit(0)
topics = json.load(open(os.path.join(ROOT, "data", "life_topics.json"), encoding="utf-8"))
n = sum(1 for k in range((d - START).days) if (START + timedelta(days=k)).weekday() in DAYS)   # 오늘 전까지 지난 게시 날 수
tp = topics[max(n, 0) % len(topics)]; no = topics.index(tp) + 1
plain = lambda t: t.replace("**", "")
head = f"📒 {tp['title']} {tp['title2']}"
if not force and any(c.startswith(head) for c in ig.recent_captions(15)): print("이미 올렸어요"); sys.exit(0)
G = {"NT": "분석가형", "NF": "외교관형", "SJ": "관리자형", "SP": "탐험가형"}
lines = "\n".join(f"· {g} {G[g]}: {plain(tp['groups'][g]['head'])}" for g in G)
todo = "\n".join(f"✔ {plain(x)}" for x in tp["check"]["items"])
cap = f"""{head}
{tp['sub']}
넘겨서 내 유형 찾기 👉

{lines}

[유형 상관없이 이번 주에 할 일]
{todo}

📌 {tp['save']}
👯 같은 고민 하는 친구에게 보내기
💬 내 유형은 맞았는지 댓글로
🎓 무료 MBTI 검사는 프로필 링크에서
* 경향일 뿐, 개인차가 커요

{tags(tp['title'], 'life' + tp['id'])} #생활연구 #MBTI꿀팁"""
urls = [f"{SITE['url']}/share/life/{tp['id']}/{i}.jpg" for i in range(1, 9)]
if "--dry" in sys.argv: print("\n".join(urls)); print(cap); sys.exit(0)
if not ig.ready(): print("IG 키 없음, 건너뜀"); sys.exit(0)
if not ig.wait_online(urls): print("이미지 배포 전"); sys.exit(1)
try: mid = ig.publish(urls, cap); print("게시", mid); ig.report("life", "ok", head, mid)
except Exception as e: ig.report("life", "fail", head, error=e); raise
