# -*- coding: utf-8 -*-
"""tools/data/insta_batch.json의 게시물을 위에서부터 차례로 올리고, 이어서 스토리를 올림 (tools/batch.py가 만든 목록)
이미 올린 게시물(캡션 첫 줄이 같은 것)은 건너뛰므로 중간에 실패해도 다시 실행하면 이어서 올라감"""
import os, sys, json, io, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ig
from common import SITE, TOOLS
if not ig.ready(): print("IG_USER_ID / IG_ACCESS_TOKEN 없음"); sys.exit(1)
B=json.load(io.open(os.path.join(TOOLS,"data","insta_batch.json"),encoding="utf-8"))
v=str(int(time.time()))
url=lambda p:f"{SITE['url']}/{p}?v={v}"
allu=[url(p) for x in B["posts"] for p in x["images"]]+[url(p) for p in B["stories"]]
allu=allu or ["x"]
if not ig.wait_online(allu[:3]+allu[-3:],timeout=900): print("이미지가 아직 배포 전"); sys.exit(1)
done=[c.split("\n")[0] for c in ig.recent_captions(40)]
new=0
for i,p in enumerate(B["posts"],1):
    if p["caption"].split("\n")[0] in done: print(i,"이미 올림, 건너뜀"); continue
    head=p["caption"].split("\n")[0]
    try: mid=ig.publish([url(u) for u in p["images"]],p["caption"]); print(i,"게시",mid); ig.report("batch","ok",head,mid); new+=1
    except Exception as e: ig.report("batch","fail",head,error=e); raise
    time.sleep(10)   # 순서가 뒤섞이지 않게 잠깐 쉼
if new==0 and "--story" not in sys.argv: print("새로 올린 게시물이 없어 스토리도 건너뜀"); sys.exit(0)
for s in B.get("stories",[]):
    try: mid=ig.publish([url(s)],story=True); print("스토리",mid); ig.report("story","ok",s,mid); time.sleep(5)
    except Exception as e: print("스토리 실패:",e); ig.report("story","fail",s,error=e)
