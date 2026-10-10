# -*- coding: utf-8 -*-
"""
쓰레드 자동 게시 + 자동 답글 (2026-10-10). Secrets THREADS_ACCESS_TOKEN (60일마다 다시 발급)
  python tools/threads.py morning   오전: 밸런스 토론 글 (댓글 유도)
  python tools/threads.py evening   저녁: 오늘의 세미나 (이미지 넘겨 보기 + 유형 6개 + 링크)
  python tools/threads.py reply     우리 글 댓글에 유형이 있으면 링크로 답글
  --dry  올리지 않고 글만 출력
"""
import os, sys, json, io, re, time, urllib.request, urllib.parse, urllib.error, hashlib
from datetime import datetime, timedelta, timezone
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import SITE, ROOT, TYPES, load
API="https://graph.threads.net/v1.0"; TOK=os.environ.get("THREADS_ACCESS_TOKEN",""); DRY="--dry" in sys.argv
KST=datetime.now(timezone.utc)+timedelta(hours=9); TODAY=KST.date()
T=load("types"); B=load("balance")
POLE={"E":"외향 E","I":"내향 I","S":"감각 S","N":"직관 N","T":"사고 T","F":"감정 F","J":"판단 J","P":"인식 P"}

def call(path,params,method="POST"):
    q=urllib.parse.urlencode({**params,"access_token":TOK})
    for k in range(3):
        try:
            req=urllib.request.Request(f"{API}/{path}"+("" if method=="POST" else "?"+q),data=q.encode() if method=="POST" else None,method=method)
            with urllib.request.urlopen(req,timeout=60) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            b=e.read().decode()[:400]; print("오류:",b)
            if k<2 and ('"is_transient":true' in b or '"code":2' in b): time.sleep(15); continue
            raise
def get(path,**q): return call(path,q,"GET")
def publish(text,images=()):
    """글(이미지 없으면 텍스트, 여러 장이면 넘겨 보기) 올리고 글 id 돌려줌"""
    me=get("me",fields="id")["id"]
    if not images: c=call(f"{me}/threads",{"media_type":"TEXT","text":text})["id"]
    elif len(images)==1: c=call(f"{me}/threads",{"media_type":"IMAGE","image_url":images[0],"text":text})["id"]
    else:
        kids=[call(f"{me}/threads",{"media_type":"IMAGE","image_url":u,"is_carousel_item":"true"})["id"] for u in images]
        time.sleep(10); c=call(f"{me}/threads",{"media_type":"CAROUSEL","children":",".join(kids),"text":text})["id"]
    time.sleep(20)   # 쓰레드 권장: 만들고 30초쯤 뒤 게시
    for k in range(5):
        try: return call(f"{me}/threads_publish",{"creation_id":c})["id"]
        except urllib.error.HTTPError: time.sleep(15)
    raise RuntimeError("게시 실패")
def recent_heads(n=15):
    me=get("me",fields="id")["id"]
    return [(x.get("text") or "").split("\n")[0] for x in get(f"{me}/threads",fields="text",limit=n).get("data",[])]

def morning():
    k=(TODAY.toordinal()*7+3)%len(B); b=B[k]          # 인스타 스토리 토론과 다른 문제가 나오게 섞음
    ax=b["axis"]; pa=b["a_pole"]; pb=ax.replace(pa,"")
    return f"""⚖️ 오늘의 토론 | {b['a']} vs {b['b']}

A. {b['a']}
B. {b['b']}

너는 어느 쪽? 댓글에 A/B랑 유형 같이 남겨 줘 👇
({POLE[pa]}라면 A, {POLE[pb]}라면 B일 확률 높음 🤭)

밸런스 게임 16문제 → {SITE['url']}/balance.html""", []
def evening():
    P=json.load(io.open(os.path.join(ROOT,"today","post.json"),encoding="utf-8"))
    if P["date"]!=TODAY.isoformat(): print("오늘 세미나가 아직 안 만들어짐"); sys.exit(0)
    cap=P["caption"].split("\n"); title=cap[0].split("|",1)[-1].strip(); sub=cap[1] if len(cap)>1 else ""
    lines=[l for l in cap if re.match(r"^[EI][SN][TF][JP] ",l)]
    seed=int(hashlib.md5(P["date"].encode()).hexdigest(),16); pick=[lines[(seed+i*5)%len(lines)] for i in range(6)] if lines else []
    pick=list(dict.fromkeys(pick))
    v=P["date"].replace("-","")
    imgs=[f"{SITE['url']}/today/{n}?d={v}" for n in P["images"]]
    text=f"""📅 오늘의 세미나 | {title}
{sub}

"""+"\n".join(pick)+f"""

나머지 유형 반응은 → {SITE['url']}/today/
너는 어떤 유형이야? 댓글로 알려 줘, 연구 자료 링크로 답장해 줄게 🎓"""
    return text[:490], imgs

def reply():
    me=get("me",fields="id,username"); since=datetime.now(timezone.utc)-timedelta(days=3); done=0
    for t in get(f"{me['id']}/threads",fields="id,timestamp",limit=10).get("data",[]):
        if datetime.fromisoformat(t["timestamp"].replace("+0000","+00:00"))<since: continue
        for c in get(f"{t['id']}/replies",fields="id,text,username,timestamp",limit=50).get("data",[]):
            if c.get("username")==me["username"]: continue
            mine=get(f"{c['id']}/replies",fields="username").get("data",[])
            if any(r.get("username")==me["username"] for r in mine): continue
            f=list(dict.fromkeys(re.findall(r"[EI][SN][TF][JP]",(c.get("text") or "").upper())))
            if len(f)>=2: msg=f"{f[0]} × {f[1]} 궁합(케미 그래프·싸움 TOP3) → {SITE['url']}/match.html#{f[0]}-{f[1]}"
            elif f: msg=f"{f[0]} {T[f[0]]['nick']} 연구생이시군요! 연구 자료(성격·연애·궁합) → {SITE['url']}/types/{f[0]}.html"
            else: continue                                     # 유형이 없는 댓글은 사람이 직접 (스팸처럼 보이지 않게)
            if DRY: print("답글(시험):",c.get("text"),"→",msg); continue
            cid=call(f"{me['id']}/threads",{"media_type":"TEXT","text":msg,"reply_to_id":c["id"]})["id"]; time.sleep(10)
            call(f"{me['id']}/threads_publish",{"creation_id":cid}); done+=1; print("답글:",c.get("text","")[:30])
            if done>=15: return
    print("답글",done,"개")

if __name__=="__main__":
    mode=sys.argv[1] if len(sys.argv)>1 else ""
    if mode=="reply":
        if not TOK: print("THREADS_ACCESS_TOKEN 없음"); sys.exit(0)
        reply(); sys.exit(0)
    text,imgs={"morning":morning,"evening":evening}[mode]()
    if DRY: print(text); print("이미지:",imgs); sys.exit(0)
    if not TOK: print("THREADS_ACCESS_TOKEN 없음, 건너뜀"); sys.exit(0)
    if text.split("\n")[0] in recent_heads(): print("이미 올림, 건너뜀"); sys.exit(0)
    print("쓰레드 게시", publish(text,imgs))
