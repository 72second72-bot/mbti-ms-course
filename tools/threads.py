# -*- coding: utf-8 -*-
"""
쓰레드 자동 게시 + 자동 답글 (2026-10-10). Secrets THREADS_ACCESS_TOKEN (60일마다 다시 발급)
  python tools/threads.py morning   오전: 밸런스 토론 카드(today/th_debate.jpg) + 말머리 5종 번갈아, 링크는 첫 답글로
  python tools/threads.py evening   저녁: 오늘의 세미나 (이미지 넘겨 보기 + 유형 6개 + 링크)
  python tools/threads.py card      밤: 저녁 한 장 카드(순위 TOP5 ↔ 유형별 이유, 인스타 20:30과 같은 그림)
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
def recent_texts(n=15):
    me=get("me",fields="id")["id"]
    return [x.get("text") or "" for x in get(f"{me}/threads",fields="text",limit=n).get("data",[])]

HOOK=["⚖️ 오늘의 토론 | {a} vs {b}","🤔 평생 하나만 고른다면? {a} vs {b}","🔥 의견 갈리는 질문 | {a} vs {b}","🗳️ 한 표만 던져 줘 | {a} vs {b}","🧪 오늘의 실험 | {a} vs {b}"]
ASK=["답글에 A/B + 내 유형 남겨 줘. 유형별로 모아 볼게 📊","고른 이유까지 쓰면 연구진이 성향을 맞혀 볼게 🔎","친구 소환해서 같이 골라 봐. 갈리면 더 재밌음 👯","정답은 없어. 근데 고른 쪽에 성향이 보임 👀","1초 만에 고르는 사람 vs 10분 고민하는 사람, 너는? ⏱️"]
def morning():
    from rank_card import debate_index
    k=debate_index(TODAY,len(B)); b=B[k]; n=TODAY.toordinal()
    text=HOOK[n%len(HOOK)].format(**b)+f"""

A. {b['a']}
B. {b['b']}

"""+ASK[(n//2)%len(ASK)]
    P=json.load(io.open(os.path.join(ROOT,"today","post.json"),encoding="utf-8"))
    imgs=[f"{SITE['url']}/today/th_debate.jpg?d={TODAY:%Y%m%d}"] if P["date"]==TODAY.isoformat() else []   # 00시 카드가 아직이면 글만
    return text, imgs, f"🎓 밸런스 게임 16문제로 내 유형 맞혀 보기 → {SITE['url']}/balance.html"
def card():
    """저녁 한 장 카드(인스타 20:30과 같은 그림)를 쓰레드에도. 순위 TOP5 ↔ 16유형별 이유"""
    from rank_card import pick
    from datetime import date
    n=(TODAY-date.fromisoformat(SITE.get("rank_start","2026-10-12"))).days; kind,i,tp=pick(n)
    if kind=="r":
        text=f"🏆 {tp['title']} MBTI 순위 TOP5\n\n"+"\n".join(f"{k+1}위 {t}" for k,(t,_) in enumerate(tp["rows"]))+"\n\n내 유형은 몇 위야? 순위 밖이면 몇 위일지 답글로 👇"
    else:
        text=f"🔎 MBTI별 {tp['title']}\n\n{tp['pick']}: {tp['rows'][tp['pick']]} ← 연구진 최다 득표\n나머지 15유형은 이미지에 👀\n\n내 유형 거 맞아? 답글로 제출해 줘 👇"
    return text, [f"{SITE['url']}/share/rank/{kind}{i+1:02d}.jpg"], f"🎓 무료 MBTI 검사 → {SITE['url']}/test.html"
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
    return text[:490], imgs, None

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
    text,imgs,link={"morning":morning,"evening":evening,"card":card}[mode]()
    if DRY: print(text); print("이미지:",imgs); print("링크 답글:",link); sys.exit(0)
    if not TOK: print("THREADS_ACCESS_TOKEN 없음, 건너뜀"); sys.exit(0)
    key=next((l for l in text.split("\n") if l.startswith("A. ")),text.split("\n")[0])   # 토론은 말머리가 날마다 달라서 'A. …' 줄로 비교
    if any(key in t for t in recent_texts()): print("이미 올림, 건너뜀"); sys.exit(0)
    pid=publish(text,imgs); print("쓰레드 게시",pid)
    if link:   # 링크는 본문 대신 내 첫 답글로 (매번 같은 링크 미리보기가 붙지 않게)
        me=get("me",fields="id")["id"]; time.sleep(5)
        c=call(f"{me}/threads",{"media_type":"TEXT","text":link,"reply_to_id":pid})["id"]; time.sleep(10)
        call(f"{me}/threads_publish",{"creation_id":c}); print("링크 답글 완료")
