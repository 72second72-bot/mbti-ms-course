# -*- coding: utf-8 -*-
"""실시간 댓글 점검(읽기 전용): 앱 웹훅 구독 상태 · 최근 댓글과 답글 여부 · Vercel 웹훅 함수 기록"""
import os, sys, json, urllib.request, urllib.parse, urllib.error, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ig
APP="1112217208024197"; SEC=os.environ.get("META_APP_SECRET",""); VT=os.environ.get("VERCEL_TOKEN","")
def get(url):
    try:
        with urllib.request.urlopen(url,timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e: return {"error":e.code,"msg":e.read().decode()[:300]}
print("== 1. 앱 웹훅 구독 ==")
s=get(f"https://graph.facebook.com/v26.0/{APP}/subscriptions?access_token={APP}|{SEC}")
for x in s.get("data",[]): print(x.get("object"),x.get("callback_url"),"활성" if x.get("active") else "비활성",[f.get("name") for f in x.get("fields",[])])
if "error" in s: print(s)
a=get(f"https://graph.facebook.com/v26.0/{APP}?fields=name&access_token={APP}|{SEC}"); print("앱:",a)
print("== 2. 최근 댓글 ==")
me=ig._get(ig.UID,{"fields":"username"}).get("username")
for m in ig._get(f"{ig.UID}/media",{"fields":"id,caption","limit":40})["data"]:
    for c in ig._get(f"{m['id']}/comments",{"fields":"id,text,username,timestamp,replies{username,text}","limit":10}).get("data",[]):
        rep=[r for r in c.get("replies",{}).get("data",[]) if r.get("username")==me]
        print(c["timestamp"][:16],c.get("username"),repr(c.get("text"))[:30],"→ 답글 있음" if rep else "→ 답글 없음","|",(m.get("caption") or "")[:20].replace("\n"," "))
print("== 3. Vercel 웹훅 함수 기록 ==")
if VT:
    def v(path):
        req=urllib.request.Request("https://api.vercel.com"+path,headers={"Authorization":"Bearer "+VT})
        try:
            with urllib.request.urlopen(req,timeout=60) as r: return r.read().decode()
        except urllib.error.HTTPError as e: return "ERR %s %s"%(e.code,e.read().decode()[:200])
    teams=json.loads(v("/v2/teams")).get("teams",[]); team=""
    for t in teams:
        if "ERR" not in v(f"/v9/projects/mbti-ms-course?teamId={t['id']}"): team=f"&teamId={t['id']}"; break
    p=json.loads(v(f"/v9/projects/mbti-ms-course?{team.lstrip('&')}"))
    d=json.loads(v(f"/v6/deployments?projectId={p['id']}&target=production&limit=1{team}"))["deployments"][0]
    print("배포:",d["url"],d.get("state") or d.get("readyState"))
    # 실행 기록(런타임 로그): 몇 초 동안만 받아 봄
    import socket
    req=urllib.request.Request(f"https://api.vercel.com/v1/projects/{p['id']}/deployments/{d['uid']}/runtime-logs?{team.lstrip('&')}",headers={"Authorization":"Bearer "+VT})
    got=[]
    try:
        with urllib.request.urlopen(req,timeout=15) as r:
            t0=time.time()
            while time.time()-t0<12:
                line=r.readline()
                if not line: break
                got.append(line.decode(errors="ignore")[:300])
    except (socket.timeout,TimeoutError): pass
    except urllib.error.HTTPError as e: got.append("ERR %s %s"%(e.code,e.read().decode()[:200]))
    except Exception as e: got.append("ERR "+str(e)[:200])
    print("\n".join(got[-30:]) if got else "실행 기록 없음 (웹훅 호출이 아직 없음)")
