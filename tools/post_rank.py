# -*- coding: utf-8 -*-
"""저녁 한 장 카드 게시 (매일 한국 20:30, .github/workflows/rank.yml / Vercel Cron)
짝수 날 순위 TOP5(share/rank/rXX.jpg), 홀수 날 16유형별 이유(wXX.jpg). 이미지는 tools/rank_card.py로 미리 그려 커밋해 둠
이미 올렸으면 건너뜀. 늦게 돌아도 새벽 6시 전이면 전날 카드로 올림. --now면 시간과 상관없이"""
import os, sys
from datetime import datetime, timedelta, timezone, date
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ig
from common import SITE, TYPES
from rank_card import pick
from build_daily import tags
if not ig.ready(): print("IG 키 없음, 건너뜀"); sys.exit(0)
now=datetime.now(timezone.utc)+timedelta(hours=9)
if not (now.hour>=20 or now.hour<6 or "--now" in sys.argv): print("저녁 카드는 20시 이후에 올려요", now.strftime("%H시")); sys.exit(0)
d=(now-timedelta(hours=6)).date()
n=(d-date.fromisoformat(SITE.get("rank_start","2026-10-12"))).days
kind,i,tp=pick(n)
if kind=="r":
    head=f"🏆 {tp['title']} MBTI 순위 TOP5"
    body="\n".join(f"{k+1}위 {t} {x.replace('**','')}" for k,(t,x) in enumerate(tp["rows"]))
    ask="내 유형은 몇 위야? 순위 밖이면 몇 위일지 댓글로 알려 줘 👇"; types=[t for t,_ in tp["rows"]][:3]
else:
    head=f"🔎 MBTI별 {tp['title']}"
    body="\n".join(f"{t} {tp['rows'][t]}" for t in TYPES)
    ask="내 유형 거 맞아? 댓글로 제출해 줘 👇"; types=[tp["pick"]]
if any(c.startswith(head) for c in ig.recent_captions(15)): print("이미 올렸어요"); sys.exit(0)
cap=f"""{head}
{ask}

{body}

💬 댓글에 내 유형이나 '링크'를 남기면 DM으로 연구 자료를 보내 드려요 📩
👯 딱 맞는 친구 태그하기
🎓 무료 MBTI 검사는 프로필 링크에서
* 재미로 봐 주세요

{tags(head.split(' ',1)[1].replace('MBTI 순위 TOP5','순위'),'rank'+d.isoformat(),types)} #MBTI순위"""
url=f"{SITE['url']}/share/rank/{kind}{i+1:02d}.jpg"
if "--dry" in sys.argv: print(url); print(cap); sys.exit(0)
if not ig.wait_online([url]): print("이미지 배포 전"); sys.exit(1)
try: mid=ig.publish([url],cap); print("게시",mid); ig.report("rank","ok",head,mid)
except Exception as e: ig.report("rank","fail",head,error=e); raise
