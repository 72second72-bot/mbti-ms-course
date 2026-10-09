# -*- coding: utf-8 -*-
"""
우리 인스타 게시물 댓글에 자동 답글 (최근 게시물 12개, 3일 이내, 아직 답하지 않은 댓글만, 한 번에 최대 20개)
- 유형(예: ENFP)을 적으면 → 그 유형 연구 자료 링크 / 두 유형이면 → 궁합 링크
- 질문 → 사이트 안내 / 그 밖 → 감사 인사
.github/workflows/reply.yml이 2시간마다 실행. 토큰에 instagram_manage_comments 권한 필요
"""
import os, sys, re, time, hashlib
from datetime import datetime, timedelta, timezone
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ig
from common import SITE, load
if not ig.ready(): print("IG 키 없음"); sys.exit(0)
T=load("types"); URL=SITE["url"].replace("https://","")
THANKS=["댓글 고마워요! 매일 아침 8시에 새 세미나가 열려요. 팔로우하고 수강하세요 🎓",
        "출석 확인했습니다 ✅ 내 유형이 궁금하면 프로필 링크에서 무료로 심사받아 보세요",
        "소중한 의견 감사합니다 📚 친구 유형도 댓글로 알려 주세요!",
        "반가워요 😊 댓글에 내 MBTI를 남기면 연구 자료를 보내 드려요"]
pick=lambda lst,k: lst[int(hashlib.md5(k.encode()).hexdigest(),16)%len(lst)]
def reply_for(text,cid):
    found=list(dict.fromkeys(re.findall(r"[EI][SN][TF][JP]",text.upper())))
    if len(found)>=2:
        a,b=found[:2]
        return f"{a} × {b} 조합이네요! 공동 연구 적합도(궁합)는 여기서 → {URL}/match.html#{a}-{b}"
    if found:
        t=found[0]
        return f"{t} {T[t]['nick']} 연구생이시군요! {t} 연구 자료(성격·연애·궁합) → {URL}/types/{t}.html"
    if "?" in text or any(w in text for w in ["어떻게","어디서","뭐예요","궁금","알려","검사"]):
        return f"무료 MBTI 검사(60문항, 7분)는 프로필 링크 {URL} 에서 바로 볼 수 있어요 🙌"
    return pick(THANKS,cid)
me=ig._get(ig.UID,{"fields":"username"}).get("username","")
since=datetime.now(timezone.utc)-timedelta(days=3); done=0
try: media=ig._get(f"{ig.UID}/media",{"fields":"id","limit":12}).get("data",[])
except Exception as e: print("게시물 목록 실패",e); sys.exit(0)
for m in media:
    try: cs=ig._get(f"{m['id']}/comments",{"fields":"id,text,username,timestamp,replies{username}","limit":50}).get("data",[])
    except Exception as e: print("댓글 읽기 실패(권한 확인 필요):",e); sys.exit(0)
    for c in cs:
        if c.get("username")==me: continue
        if datetime.fromisoformat(c["timestamp"].replace("+0000","+00:00"))<since: continue
        if any(r.get("username")==me for r in c.get("replies",{}).get("data",[])): continue
        msg=f"@{c.get('username','')} "+reply_for(c.get("text",""),c["id"])
        try: ig._call(f"{c['id']}/replies",{"message":msg}); done+=1; print("답글:",c.get("text","")[:30],"→",msg[:50]); time.sleep(5)
        except Exception as e: print("답글 실패:",e)
        if done>=20: break
    if done>=20: break
print("답글",done,"개")
