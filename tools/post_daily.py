# -*- coding: utf-8 -*-
"""
오늘의 MBTI를 인스타그램에 게시 (게시물 넘겨 보기 + 스토리 2장)
필요한 값(GitHub Secrets): IG_USER_ID, IG_ACCESS_TOKEN → 없으면 아무것도 하지 않고 끝냄
이미지는 이미 배포된 https://…/today/p1.jpg 등을 인스타 서버가 직접 가져감
"""
import os, sys, json, io, urllib.request
from datetime import datetime, timedelta
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ig
from common import SITE, ROOT
if not ig.ready(): print("IG_USER_ID / IG_ACCESS_TOKEN 이 없어 건너뜀"); sys.exit(0)
P=json.load(io.open(os.path.join(ROOT,"today","post.json"),encoding="utf-8"))
today=(datetime.utcnow()+timedelta(hours=9)).date().isoformat()
if P["date"]!=today: print("오늘 이미지가 아직 안 만들어짐, 다음 실행 때 올림"); sys.exit(0)
head=P["caption"].split("\n")[0]
# 예약 실행이 늦거나 빠질 수 있어 여러 번 돌림 → 이미 올렸으면 건너뜀
if any(c.startswith(head) for c in ig.recent_captions()): print("이미 올렸어요, 건너뜀"); sys.exit(0)
site=SITE["url"]+"/today/"; v=today.replace("-","")
page=urllib.request.urlopen(site,timeout=30).read().decode("utf-8")
if P["title"] not in page: print("오늘 페이지가 아직 배포 전이라 다음 실행 때 올림"); sys.exit(0)
urls=[f"{site}{n}?d={v}" for n in P["images"]]
if not ig.wait_online(urls): print("이미지 배포 대기 시간 초과"); ig.report("post","fail",P["title"],error="이미지 배포 대기 시간 초과"); sys.exit(1)
try:
    mid=ig.publish(urls,P["caption"]); print("게시물",mid); ig.report("post","ok",P["title"],mid)
except Exception as e:
    ig.report("post","fail",P["title"],error=e); raise
for s in P["stories"]:
    try: mid=ig.publish([f"{site}{s}?d={v}"],story=True); print("스토리",mid); ig.report("story","ok",P["title"]+" · "+s,mid)
    except Exception as e: print("스토리 실패(게시물은 올라감):",e); ig.report("story","fail",P["title"]+" · "+s,error=e)
