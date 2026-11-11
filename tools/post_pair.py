# -*- coding: utf-8 -*-
"""궁합 관찰 기록 넘겨 보기 5장 게시 (수·일 한국 21:00, .github/workflows/pair_post.yml / Vercel Cron job=pair)
짝은 data/pair_topics.json 순서대로, 2026-11-15(일)부터 수·일마다 한 쌍. 다 쓰면 처음부터 다시 → 새 짝을 JSON 끝에 추가
그림은 tools/pair_card.py로 미리 그려 share/pair/{id}/1~5.jpg로 커밋해 둠
이미 올렸으면 건너뜀. 늦게 돌아도 다음 날 새벽 6시 전이면 올림. --now면 요일·시간과 상관없이, --dry면 캡션만 출력"""
import os, sys, json
from datetime import datetime, timedelta, timezone, date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ig
from common import SITE, ROOT
from build_daily import tags
START = date(2026, 11, 15); DAYS = (2, 6)   # 수·일
now = datetime.now(timezone.utc) + timedelta(hours=9); d = (now - timedelta(hours=6)).date()
force = "--now" in sys.argv or "--dry" in sys.argv
if not force and (d.weekday() not in DAYS or not (now.hour >= 21 or now.hour < 6)): print("궁합 관찰 기록은 수·일 21시 이후에 올려요"); sys.exit(0)
P = json.load(open(os.path.join(ROOT, "data", "pair_topics.json"), encoding="utf-8"))
n = sum(1 for k in range((d - START).days) if (START + timedelta(days=k)).weekday() in DAYS)
tp = P[max(n, 0) % len(P)]
head = f"💞 {tp['title']}"
if not force and any(c.startswith(head) for c in ig.recent_captions(15)): print("이미 올렸어요"); sys.exit(0)
pick = [tp["items"][i] for i in (0, 6, 15)]
lines = "\n\n".join(f"{i}. {x[0]}\n{x[1]}" for i, x in zip((1, 7, 16), pick))
cap = f"""{head}
{tp['caption_head']}
{' → '.join(tp['stages']) if tp.get('stages') else ''}

{lines}

… 16가지 전부는 넘겨서 👉

👯 이거 우리 얘기다 싶으면 그 사람 태그하기
💬 공감 가는 번호 댓글로
🎓 내 유형 궁합은 프로필 링크에서
* 경향일 뿐, 사람마다 달라요

{tags(tp['title'], 'pair' + tp['id'], [tp['a'], tp['b']])} #MBTI궁합 #궁합관찰기록"""
urls = [f"{SITE['url']}/share/pair/{tp['id']}/{i}.jpg" for i in range(1, 6)]
if "--dry" in sys.argv: print("\n".join(urls)); print(cap); sys.exit(0)
if not ig.ready(): print("IG 키 없음, 건너뜀"); sys.exit(0)
if not ig.wait_online(urls): print("이미지 배포 전"); sys.exit(1)
try: mid = ig.publish(urls, cap); print("게시", mid); ig.report("pair", "ok", head, mid)
except Exception as e: ig.report("pair", "fail", head, error=e); raise
