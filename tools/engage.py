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
PROMO=re.compile(r"타로|상담|예약|문의|카톡|오픈채팅|원데이|클래스|할인|이벤트|공구|협찬|광고|DM주세요|디엠주세요|DM으로|디엠으로|프로필 링크|링크 클릭|사이트|사주풀이 신청|전화|기도|부적|굿|정성")
KST=timezone(timedelta(hours=9))
def pick(lst,key): return lst[int(hashlib.md5(key.encode()).hexdigest(),16)%len(lst)]

TY=json.load(open(os.path.join(ROOT,"data","types.json"),encoding="utf-8"))
KO={"ISTJ":"잇티제","ISFJ":"잇프제","INFJ":"인프제","INTJ":"인티제","ISTP":"잇팁","ISFP":"잇프피","INFP":"인프피","INTP":"인팁",
    "ESTP":"엣팁","ESFP":"엣프피","ENFP":"엔프피","ENTP":"엔팁","ESTJ":"엣티제","ESFJ":"엣프제","ENFJ":"엔프제","ENTJ":"엔티제"}
JP=re.compile(r"[぀-ヿ]|月|日（|曜")
def find_type(cap):
    up=cap.upper()
    for t in TYPES:
        if t in up or KO[t] in cap: return t
    return None
def title_of(cap):
    """게시물 제목처럼 쓸 짧은 말: <…>, […], 첫 문장(해시태그 앞)"""
    m=re.search(r"[<\[「『]([^>\]」』]{2,24})[>\]」』]",cap)
    if m: return m.group(1).strip()
    head=re.split(r"[#\n]|[.!?。]|  ",cap)[0].strip()
    head=re.sub(r"[^\w가-힣 ?!,~'·]","",head).strip()
    return head if 4<=len(head)<=26 else ""
# 주제별 반응 (공감형 / 질문형). {t}=유형, {n}=유형 별명, {k}=유형 키워드, {ti}=게시물 제목
# 주제별 (공감형, 질문형). {t}=유형, {k}=유형 키워드, {ti}=게시물 제목. 유형·제목이 없으면 그 말이 없는 문장만 씀
MBTI_TOPIC=[
 (r"의사|직업|직장|회사|출근|퇴근|상사|팀장|알바",["{t}가 이 일을 하면 진짜 이럴 것 같아요 ㅋㅋ 장면이 너무 생생해요","직업 시리즈 너무 재밌어요 보다가 저도 모르게 고개 끄덕였어요 ㅋㅋ"],["{t}한테 진짜 잘 맞는 직업은 뭘까요? 다음 편도 궁금해요","반대로 찰떡인 직업 편도 보고 싶어요 👀"]),
 (r"연애|썸|꼬시|고백|애인|남친|여친|이상형|애교",["이거 보고 친구한테 바로 보냈어요 ㅋㅋ 너무 정확해서 웃겼어요","{t} 연애할 때 딱 이 느낌이에요 ㅋㅋ 은근 설레는 포인트까지 정확해요"],["{t}는 좋아하면 티가 나는 편일까요 안 나는 편일까요? 궁금해졌어요 👀","다들 연애할 때 이거 공감되나요? 댓글 반응 너무 궁금해요 ㅋㅋ"]),
 (r"공부|시험|과제|학교|계획|뮤덕|뮤지컬",["계획 세우는 이유가 이렇게 설명되니까 납득 완료예요 ㅋㅋ","'{ti}' 너무 공감돼서 저장했어요 📌"],["계획형이랑 즉흥형이 같이 하면 어떻게 될지도 보고 싶어요 ㅋㅋ"]),
 (r"찜질방|여행|놀러|캠핑|맛집|메뉴|음식|먹",["찜질방에서 끝까지 버티는 친구 저희 무리에도 꼭 있어요 ㅋㅋㅋ","장면마다 친구들 얼굴이 하나씩 떠올라요 ㅋㅋ 이런 비교 너무 좋아요"],["다들 어느 쪽이었는지 댓글 보는 재미가 쏠쏠하네요 ㅋㅋ 저는 끝까지 버티는 쪽!"]),
 (r"툰|만화|그림|캐릭터|먼작귀|쿼카|heaven",["그림체가 너무 귀여워서 몇 번을 봤어요 ㅠㅠ {t} 특징을 이렇게 귀엽게 그리시다니","'{ti}' 제목부터 너무 찰떡이에요 ㅋㅋ 다음 화도 기다릴게요","그림체가 너무 귀여워서 몇 번을 봤어요 ㅠㅠ 다음 화도 기다릴게요"],["다른 유형 편도 그려 주실 예정인가요? 너무 보고 싶어요 👀"]),
 (r"힘들|고민|위로|티를 안|돌봐",["밝아 보여도 속으로 삭이는 거 너무 공감돼요… 이런 얘기 해 주셔서 고마워요","이런 글 보면 주변 {t} 친구한테 연락 한 번 해 보고 싶어져요"],["이럴 때 옆에서 뭐라고 해 주면 제일 힘이 될까요?"]),
 (r"순위|TOP|티어|랭킹",["순위 보고 단톡방이 난리 났어요 ㅋㅋ 1위 너무 인정이에요","저희 무리 순위랑 거의 똑같아서 놀랐어요 ㅋㅋ"],["몇 위가 제일 의외였나요? 저는 2위가 의외였어요 ㅋㅋ"]),
]
MBTI_ANY=(["{t} 특징을 이렇게 딱 짚으시다니 ㅋㅋ 공감 버튼 백 번 누르고 싶어요","'{ti}' 이 말 너무 와닿아서 몇 번을 읽었어요","보다가 '{k}' 부분에서 빵 터졌어요 ㅋㅋ {t} 그 자체예요","이거 보자마자 특정 친구 떠올라서 바로 공유했어요 ㅋㅋ","짧은데 너무 공감돼서 저장했어요 📌"],
          ["다른 유형 반응도 너무 궁금해요! 다음 편도 기대할게요 👀","여기 댓글에 다들 자기 유형 남기는 거 너무 재밌네요 ㅋㅋ"])
LAB=["저희 연구실 {t} 연구생들도 다 이렇다고 하네요 ㅋㅋ 소중한 자료 감사합니다 📚","{t} 연구하는 입장에서 이건 거의 논문급 관찰이에요 ㅋㅋ","MBTI 연구하는 계정인데 이 관찰력 너무 탐나요 ㅋㅋ 잘 보고 갑니다","저희 연구실에서도 딱 이 얘기 나왔었는데 ㅋㅋ 공감하고 갑니다 📚"]
SAJU_TOPIC=[
 (r"공부|시험",["오늘 공부운 좋다니까 갑자기 책 펴고 싶어졌어요 ㅋㅋ","시험 앞두고 이런 거 보면 괜히 힘이 나요 ✍️"],["다들 오늘 공부 계획 몇 개나 지켰는지 궁금해요 ㅋㅋ"]),
 (r"귀인",["귀인 찾는다는 말에 괜히 오늘 만날 사람들 다시 보게 돼요 ㅋㅋ"],["다들 요즘 고마운 귀인 한 명씩 떠오르나요? 저는 있어요 ㅋㅋ"]),
 (r"인연|다시 만날|재회|그 사람",["인연 얘기는 볼 때마다 마음이 몽글해져요 🍀","끝난 줄 알았던 인연이 다시 이어지는 얘기는 늘 설레요"],["혹시 정말 다시 만난 분 계시면 이야기 듣고 싶어요 👀"]),
 (r"돈|재물|횡재|금전|홈런",["남은 3개월 역전 홈런이라니 제 띠 있어서 일단 저장했어요 ㅋㅋ","돈복 얘기는 일단 믿고 보기로 했어요 ㅋㅋ 좋은 기운 받아 갑니다"],["혹시 여기 해당되는 분들 연말에 후기 꼭 남겨 주세요 ㅋㅋ"]),
 (r"궁합|이상형|아이돌|짝",["이상형 얘기 나오면 댓글 구경하는 게 제일 재밌어요 ㅋㅋ","궁합은 띠보다 일주까지 보면 더 재밌더라고요 👀"],["다들 이상형이랑 실제 연애 상대가 비슷했나요? ㅋㅋ"]),
 (r"웃|행복|글귀|좋은",["저장해 두고 힘들 때 다시 보려고요 🍀 좋은 글 감사해요","오늘 이 글 보고 하루 시작해서 기분 좋아요 ☀️"],["오늘 다들 많이 웃는 하루 되길 바라요 🍀"]),
 (r"주간",["이번 주 제 띠 부분 읽고 마음 단단히 먹었어요 ㅋㅋ","주간 운세는 월요일에 보면 왠지 한 주가 정리되는 느낌이에요 🗓️"],["이번 주 다들 좋은 일만 있기를 🍀 금요일에 후기 남기러 올게요 ㅋㅋ"]),
]
SAJU_ANY=(["매일 챙겨 보는데 오늘 것도 잘 보고 가요 ☀️","제 띠 부분 읽고 괜히 하루 계획 다시 세웠어요 ㅋㅋ","운세 볼 때마다 이렇게 쉽게 풀어 주시니까 좋아요 👍"],
          ["다들 오늘 운세 맞았는지 저녁에 후기 남겨 주세요 ㅋㅋ"])
SAJU_C=["사주 공부하는 사람으로서 이 해석 너무 공감돼요 ✨","저도 사주로 오늘 일진 챙겨 보는데 흐름이 비슷하게 나와서 신기해요 👀","오행 얘기 나오면 눈이 번쩍 떠져요 ㅋㅋ 잘 보고 가요"]
def ideas(kind,cap,key):
    """댓글 예시 3개: 공감(내용 맞춤) · 질문(대화 유도) · 계정 콘셉트. 링크는 넣지 않음(스팸처럼 보임)"""
    t=find_type(cap); ti=title_of(cap); info=TY.get(t,{}) if t else {}
    vals={"t":t,"ti":ti,"k":pick(info.get("keywords") or [""],key)}
    ok=lambda x: all(vals[v] for v in re.findall(r"\{(\w+)\}",x))     # 빈 값이 들어가는 문장은 빼기
    def r(pool,k):
        good=[x for x in pool if ok(x)] or [x for x in pool if not re.search(r"\{",x)] or pool
        return pick(good,key+k).format(**{k:v or "" for k,v in vals.items()})
    if kind=="mbti":
        tp=next((x for x in MBTI_TOPIC if re.search(x[0],cap,re.I)),None)
        out=[r(tp[1] if tp else MBTI_ANY[0],"a"), r(tp[2] if tp else MBTI_ANY[1],"q"), r(LAB,"c")]
    else:
        tp=next((x for x in SAJU_TOPIC if re.search(x[0],cap)),None)
        out=[r(tp[1] if tp else SAJU_ANY[0],"a"), r(tp[2] if tp else SAJU_ANY[1],"q"), r(SAJU_C,"c")]
    return list(dict.fromkeys(out))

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
                        if m["id"] in seen or not HANGUL.search(cap) or PROMO.search(cap) or JP.search(cap): continue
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
