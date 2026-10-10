# -*- coding: utf-8 -*-
"""오늘의 릴스 게시 (매일 저녁, .github/workflows/reel.yml). today/reel.mp4는 build_daily.py가 00시에 만들어 둠
이미 올렸거나 오늘 영상이 아직이면 건너뜀"""
import os, sys, json, io
from datetime import datetime, timedelta, timezone
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ig
from common import SITE, ROOT
from build_daily import tags
if not ig.ready(): print("IG 키 없음, 건너뜀"); sys.exit(0)
P=json.load(io.open(os.path.join(ROOT,"today","post.json"),encoding="utf-8"))
today=(datetime.now(timezone.utc)+timedelta(hours=9)).date().isoformat()
if P["date"]!=today or not os.path.exists(os.path.join(ROOT,"today","reel.mp4")): print("오늘 릴스가 아직 없어요"); sys.exit(0)
head=f"🎬 {P['title']} | 16유형 반응 모음"
if any(c.startswith(head) for c in ig.recent_captions(15)): print("이미 올렸어요"); sys.exit(0)
cap=f"""{head}
너는 몇 번째 반응이야? 끝까지 보고 댓글로 알려 줘 👇

💬 댓글에 내 유형이나 '링크'를 남기면 DM으로 연구 자료를 보내 드려요 📩
👯 찰떡같은 친구 태그하기
🎓 무료 MBTI 검사는 프로필 링크에서

{tags(P['title'],'reel'+today)} #MBTI릴스 #릴스"""
v=today.replace("-","")
url=f"{SITE['url']}/today/reel.mp4?d={v}"; cover=f"{SITE['url']}/today/reel_cover.jpg?d={v}"
if not ig.wait_online([url,cover]): print("영상 배포 전"); sys.exit(1)
try: mid=ig.publish_reel(url,cap,cover); print("릴스",mid); ig.report("reel","ok",P["title"],mid)
except Exception as e: ig.report("reel","fail",P["title"],error=e); raise
