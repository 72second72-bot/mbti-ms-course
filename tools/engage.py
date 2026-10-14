# -*- coding: utf-8 -*-
"""오늘 들러 볼 게시물 목록 (2026-10-14). 공식 API로 해시태그 게시물을 '읽기만' 하고, 댓글·팔로우는 운영자가 직접
인스타 규칙: 해시태그 검색은 7일에 서로 다른 해시태그 30개까지 → 아래 고정 목록(14개)만 씀
  python tools/engage.py test   읽기 권한 시험
  python tools/engage.py build  → engage/today.json (관리자 페이지 '오늘 들러 볼 게시물'이 읽음)"""
import os, sys, json, re, hashlib
from datetime import datetime, timedelta, timezone
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ig
from common import ROOT, write
TAGS={"mbti":["엠비티아이","mbti공감","mbti밈","인프피","엔프피","인프제","인티제","잇팁"],
      "saju":["사주","궁합","오늘의운세","운세","띠별운세","사주팔자"]}
TYPES=["ISTJ","ISFJ","INFJ","INTJ","ISTP","ISFP","INFP","INTP","ESTP","ESFP","ENFP","ENTP","ESTJ","ESFJ","ENFJ","ENTJ"]
HANGUL=re.compile(r"[가-힣]")
# 홍보·상담 게시물은 뺌 (점집·타로 가게, 이벤트 미끼 등)
PROMO=re.compile(r"타로|상담|예약|문의|카톡|오픈채팅|원데이|클래스|할인|이벤트|공구|협찬|광고|DM주세요|디엠주세요|프로필 링크|링크 클릭|사주풀이 신청|전화")
KST=timezone(timedelta(hours=9))
def pick(lst,key): return lst[int(hashlib.md5(key.encode()).hexdigest(),16)%len(lst)]

def ideas(kind,cap,key):
    """댓글 예시 2개 (그대로 쓰지 말고 게시물 보고 살짝 바꿔 쓰기). 우리 링크는 넣지 않음(스팸처럼 보임)"""
    up=cap.upper(); ty=next((t for t in TYPES if t in up),None)
    if kind=="mbti":
        if ty: pool=[f"{ty} 여기 있어요 🙋 이거 완전 제 얘기네요 ㅋㅋㅋ",f"{ty} 친구한테 바로 보내 줬어요 ㅋㅋ 너무 정확해요",f"와 {ty} 특징 이렇게 정리해 주시니까 신기하네요 👀",f"{ty}인데 마지막 거 진짜 찔렸어요 ㅋㅋ"]
        else: pool=["저는 엔프제인데 이거 완전 공감이에요 ㅋㅋ","유형별로 이렇게 갈리는 거 볼 때마다 신기해요 👀","친구들이랑 단톡방에 공유했어요 ㅋㅋㅋ 다들 자기 거 맞대요","이런 정리 너무 좋아요 다음 편도 기대할게요!"]
    else:
        if "궁합" in cap: pool=["궁합 보는 거 너무 재밌어요 ㅋㅋ 저희도 해 봐야겠어요","이거 보고 남자친구랑 바로 띠 맞춰 봤어요 ㅋㅋ","궁합 설명 쉽게 해 주셔서 좋아요 👍"]
        elif "운세" in cap: pool=["오늘 운세 딱 맞네요 ㅋㅋ 조심해야겠어요","매일 챙겨 보는 운세예요 ☀️ 오늘도 감사해요","제 띠 좋다니까 기분 좋네요 ㅋㅋ"]
        else: pool=["사주 이렇게 쉽게 풀어 주시니까 이해가 잘 돼요!","제 일주도 궁금해지네요 👀 다음 편 기대할게요","저장해 두고 천천히 읽어 볼게요 📌"]
    a=pick(pool,key); b=pick([x for x in pool if x!=a] or pool,key+"b")
    return [a,b]

def build():
    today=datetime.now(KST).date().isoformat(); out={"date":today,"lists":{}}
    for kind,tags in TAGS.items():
        seen=set(); rows=[]
        for t in tags:
            print("해시태그",t,flush=True)
            try:
                hid=ig._get("ig_hashtag_search",{"user_id":ig.UID,"q":t})["data"][0]["id"]
                for edge in ("recent_media","top_media"):
                    r=ig._get(f"{hid}/{edge}",{"user_id":ig.UID,"fields":"id,caption,permalink,like_count,comments_count,timestamp,media_type","limit":25})
                    print(" ",edge,len(r.get("data",[])),flush=True)
                    for m in r.get("data",[]):
                        cap=m.get("caption") or ""
                        if m["id"] in seen or not HANGUL.search(cap) or PROMO.search(cap): continue
                        seen.add(m["id"])
                        lk,cm=m.get("like_count") or 0,m.get("comments_count") or 0
                        age=(datetime.now(timezone.utc)-datetime.fromisoformat(m["timestamp"].replace("+0000","+00:00"))).total_seconds()/3600
                        if age>72: continue
                        # 점수: 반응이 있으면서 댓글이 너무 많지 않은(우리 댓글이 묻히지 않는) 최근 게시물
                        score=min(lk,3000)/(1+cm/30)/(1+age/24)
                        rows.append({"tag":t,"url":m["permalink"],"likes":lk,"comments":cm,"hours":round(age),"type":m.get("media_type"),
                                     "cap":re.sub(r"\s+"," ",cap)[:90],"ideas":ideas(kind,cap,m["id"]),"score":round(score,1)})
            except Exception as e: print("건너뜀",t,e)
        rows.sort(key=lambda x:-x["score"]); out["lists"][kind]=rows[:12]
        print(kind,len(rows),"개 중",len(out["lists"][kind]),"개")
    write("engage/today.json",json.dumps(out,ensure_ascii=False,indent=1))
    for kind,rows in out["lists"].items():
        print("==",kind)
        for x in rows[:5]: print(" ",x["url"],x["likes"],x["comments"],f'{x["hours"]}시간',"|",x["cap"][:40],"|",x["ideas"][0])

def test():
    h=ig._get("ig_hashtag_search",{"user_id":ig.UID,"q":"mbti"}); print("해시태그 검색:",h)
if __name__=="__main__":
    if not ig.ready(): print("IG 키 없음"); sys.exit(0)
    {"test":test,"build":build}[sys.argv[1] if len(sys.argv)>1 else "build"]()
