# -*- coding: utf-8 -*-
"""인스타그램 게시 공통 함수 (Graph API, 페이지 액세스 토큰). 환경변수 IG_USER_ID, IG_ACCESS_TOKEN 필요"""
import os, json, time, urllib.request, urllib.parse, urllib.error
API="https://graph.facebook.com/v26.0"
UID=os.environ.get("IG_USER_ID",""); TOK=os.environ.get("IG_ACCESS_TOKEN","")
def ready(): return bool(UID and TOK)
def _call(path,params,tries=4):
    """인스타 쪽 일시적 오류(is_transient, code 1·2)는 잠깐 쉬었다가 다시 시도"""
    data=urllib.parse.urlencode({**params,"access_token":TOK}).encode()
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(f"{API}/{path}",data=data),timeout=90) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            body=e.read().decode()[:500]; print("오류:",body)
            try: err=json.loads(body).get("error",{})
            except Exception: err={}
            if k<tries-1 and (err.get("is_transient") or err.get("code") in (1,2,4,-1,9007)):   # 9007 = 아직 이미지 처리 중
                time.sleep(20*(k+1)); print("다시 시도",k+2); continue
            raise
def _get(path,params):
    with urllib.request.urlopen(f"{API}/{path}?{urllib.parse.urlencode({**params,'access_token':TOK})}",timeout=60) as r: return json.load(r)
def _wait(cid,tries=40):
    for _ in range(tries):
        s=_get(cid,{"fields":"status_code"}).get("status_code")
        if s=="FINISHED": return
        if s=="ERROR": raise RuntimeError("이미지 처리 실패 "+cid)
        time.sleep(4)
def publish(urls,caption="",story=False):
    """urls 1개=사진, 여러 개=캐러셀(최대 10장), story=True면 스토리"""
    if story: c=_call(f"{UID}/media",{"image_url":urls[0],"media_type":"STORIES"})["id"]
    elif len(urls)==1: c=_call(f"{UID}/media",{"image_url":urls[0],"caption":caption})["id"]
    else:
        kids=[]
        for u in urls[:10]:
            k=_call(f"{UID}/media",{"image_url":u,"is_carousel_item":"true"})["id"]; _wait(k); kids.append(k)
        c=_call(f"{UID}/media",{"media_type":"CAROUSEL","children":",".join(kids),"caption":caption})["id"]
    _wait(c)
    return _call(f"{UID}/media_publish",{"creation_id":c})["id"]
def wait_online(urls,timeout=600):
    """방금 푸시한 이미지가 Vercel에 배포될 때까지 기다림"""
    t0=time.time()
    while time.time()-t0<timeout:
        try:
            if all(urllib.request.urlopen(urllib.request.Request(u,method="HEAD"),timeout=20).status==200 for u in urls): return True
        except Exception: pass
        time.sleep(15)
    return False

def recent_captions(limit=12):
    """최근 게시물 캡션 (이미 올린 건 다시 안 올리려고 확인용)"""
    try: return [m.get("caption","") for m in _get(f"{UID}/media",{"fields":"caption,timestamp","limit":limit}).get("data",[])]
    except Exception as e: print("최근 게시물 확인 실패:",e); return []

def report(what,status,title="",media_id="",error=""):
    """게시 결과를 관리자 페이지(Supabase mbti.events, kind=insta)에 남김. 실패해도 게시에는 영향 없음
    what: post / story / batch / intro,  status: ok / fail / skip"""
    try:
        site=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"site.json"),encoding="utf-8"))
        url,key=site.get("supabase_url"),site.get("supabase_key")
        if not url or not key: return
        body=json.dumps({"p":{"kind":"insta","detail":{"what":what,"status":status,"title":str(title)[:80],"id":str(media_id)[:40],"error":str(error)[:200]}}}).encode()
        req=urllib.request.Request(f"{url}/rest/v1/rpc/log_event",data=body,headers={"Content-Type":"application/json","apikey":key,"Content-Profile":"mbti"})
        urllib.request.urlopen(req,timeout=15).read()
    except Exception as e: print("관리자 기록 실패(게시와 무관):",e)

def publish_reel(video_url,caption,cover_url=None,share_to_feed=False):   # False = 릴스 탭에만, 프로필 게시물 그리드에는 안 보임 (2026-10-10 운영자 요청)
    """릴스 게시 (세로 mp4). 영상 처리에 몇 분 걸릴 수 있어 넉넉히 기다림"""
    p={"media_type":"REELS","video_url":video_url,"caption":caption,"share_to_feed":"true" if share_to_feed else "false"}
    if cover_url: p["cover_url"]=cover_url
    c=_call(f"{UID}/media",p)["id"]; _wait(c,tries=90)
    return _call(f"{UID}/media_publish",{"creation_id":c})["id"]
