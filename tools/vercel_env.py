# -*- coding: utf-8 -*-
"""실시간 댓글 웹훅용 Vercel 환경 변수 넣기 (Actions 'Vercel 설정 넣기', 1회)
GitHub Secrets → Vercel 프로젝트 mbti-ms-course 환경 변수: IG_ACCESS_TOKEN, IG_USER_ID, FB_PAGE_ID, META_APP_SECRET, IG_VERIFY_TOKEN
값은 화면에 찍지 않음. 넣은 뒤 최신 배포를 다시 만들어 바로 적용"""
import os, sys, json, urllib.request, urllib.error
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import SITE
VT=os.environ.get("VERCEL_TOKEN",""); NAME="mbti-ms-course"
if not VT: sys.exit("Secrets에 VERCEL_TOKEN이 없어요")
def v(method,path,body=None):
    req=urllib.request.Request("https://api.vercel.com"+path,method=method,data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization":"Bearer "+VT,"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req,timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e: return {"error":e.code,"msg":e.read().decode()[:300]}
team=""
p=v("GET",f"/v9/projects/{NAME}")
if "error" in p:
    for t in v("GET","/v2/teams").get("teams",[]):
        p=v("GET",f"/v9/projects/{NAME}?teamId={t['id']}")
        if "error" not in p: team=f"&teamId={t['id']}"; break
if "error" in p: sys.exit("Vercel 프로젝트를 못 찾았어요: "+str(p))
print("프로젝트:",p.get("name"),"| 팀" if team else "| 개인 계정")
vals={"IG_ACCESS_TOKEN":os.environ.get("IG_ACCESS_TOKEN",""),"IG_USER_ID":os.environ.get("IG_USER_ID",""),"FB_PAGE_ID":SITE["fb_page_id"],
      "META_APP_SECRET":os.environ.get("META_APP_SECRET",""),"IG_VERIFY_TOKEN":os.environ.get("IG_VERIFY_TOKEN",""),
      "GH_DISPATCH_TOKEN":os.environ.get("GH_DISPATCH_TOKEN",""),"CRON_SECRET":__import__("secrets").token_hex(24)}   # 정시 알람용(2026-10-12), CRON_SECRET은 실행마다 새로
for k,val in vals.items():
    if not val: print(k,"값이 비어 있어 건너뜀"); continue
    r=v("POST",f"/v10/projects/{p['id']}/env?upsert=true{team}",{"key":k,"value":val,"type":"encrypted","target":["production","preview"]})
    print(k,"✅" if "error" not in r else "❌ "+str(r))
# 최신 운영 배포를 다시 만들어 새 값 적용
d=v("GET",f"/v6/deployments?projectId={p['id']}&target=production&limit=1{team}").get("deployments",[])
if d:
    r=v("POST",f"/v13/deployments?forceNew=1{team}",{"name":NAME,"deploymentId":d[0]["uid"],"target":"production"})
    print("다시 배포:", "✅ "+r.get("url","") if "error" not in r else "❌ "+str(r))
