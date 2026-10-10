# -*- coding: utf-8 -*-
"""
우리 인스타 게시물 댓글에 자동 답글 (최근 게시물 12개, 3일 이내, 아직 답하지 않은 댓글만, 한 번에 최대 20개)
- 유형(예: ENFP)을 적으면 → 그 유형 연구 자료 링크 / 두 유형이면 → 궁합 링크
- 질문 → 사이트 안내 / 그 밖 → 감사 인사
- (2026-10-10) 답글과 함께 DM(비공개 답장)으로 사이트 링크 보내기: 페이스북 페이지 /messages + recipient.comment_id
  권한 instagram_manage_messages·pages_messaging 필요, 인스타 앱 '메시지 액세스 허용' 켜기, 댓글 7일 이내·댓글당 1번.
  DM이 실패하면(권한 없음 등) 지금처럼 답글에 링크를 넣고 넘어감
.github/workflows/reply.yml이 1시간마다 실행. 토큰에 instagram_manage_comments 권한 필요
"""
import os, sys, re, time, hashlib
from datetime import datetime, timedelta, timezone
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ig
import json
from common import SITE, load
if not ig.ready(): print("IG 키 없음"); sys.exit(0)
T=load("types"); URL=SITE["url"].replace("https://","")
THANKS=["댓글 고마워요! 매일 아침 8시에 새 세미나가 열려요. 팔로우하고 수강하세요 🎓",
        "출석 확인했습니다 ✅ 내 유형이 궁금하면 프로필 링크에서 무료로 심사받아 보세요",
        "소중한 의견 감사합니다 📚 친구 유형도 댓글로 알려 주세요!",
        "반가워요 😊 댓글에 내 MBTI를 남기면 연구 자료를 보내 드려요"]
pick=lambda lst,k: lst[int(hashlib.md5(k.encode()).hexdigest(),16)%len(lst)]
KO={"엔프피": "ENFP", "인프피": "INFP", "엔프제": "ENFJ", "인프제": "INFJ", "엔팁": "ENTP", "인팁": "INTP", "엔티제": "ENTJ", "인티제": "INTJ", "엣프피": "ESFP", "잇프피": "ISFP", "엣팁": "ESTP", "잇팁": "ISTP", "엣프제": "ESFJ", "잇프제": "ISFJ", "엣티제": "ESTJ", "잇티제": "ISTJ"}   # 한글로 쓴 유형 별명
def ko(text):
    for k,v in KO.items(): text=text.replace(k," "+v+" ")
    return text
KEY=re.compile(r"mbti|엠비티아이|링크|검사|테스트|궁합|결과|사이트|주소|어디|알려|궁금|디엠|dm|보내|📩",re.I)
def wants(text):
    """유형이나 키워드가 있는 댓글에만 반응 (2026-10-10 운영자 결정: 그 밖 댓글은 아무것도 안 함)"""
    return bool(re.search(r"[EI][SN][TF][JP]",ko(text).upper()) or KEY.search(text))
def reply_for(text,cid):
    found=list(dict.fromkeys(re.findall(r"[EI][SN][TF][JP]",ko(text).upper())))
    if len(found)>=2:
        a,b=found[:2]
        return f"{a} × {b} 조합이네요! 공동 연구 적합도(궁합)는 여기서 → {URL}/match.html#{a}-{b}"
    if found:
        t=found[0]
        return f"{t} {T[t]['nick']} 연구생이시군요! {t} 연구 자료(성격·연애·궁합) → {URL}/types/{t}.html"
    return f"무료 검사·퀴즈·궁합은 프로필 링크 {URL} 에서 바로 볼 수 있어요 🙌"
PAGE=SITE.get("fb_page_id","")
def dm_for(text):
    found=list(dict.fromkeys(re.findall(r"[EI][SN][TF][JP]",ko(text).upper())))
    head="안녕하세요! MBTI 석사과정 🎓 댓글 고마워요.\n"
    if len(found)>=2: body=f"{found[0]} × {found[1]} 궁합(케미 그래프·싸움 TOP3) → {SITE['url']}/match.html#{found[0]}-{found[1]}\n"
    elif found: body=f"{found[0]} {T[found[0]]['nick']} 연구 자료(성격·연애·궁합) → {SITE['url']}/types/{found[0]}.html\n"
    else: body=""
    return head+body+f"무료 검사·상황 퀴즈·밸런스 게임 → {SITE['url']}/\n매일 아침 8시 세미나도 놓치지 마세요 📅"
def send_dm(cid,text):
    """비공개 답장(DM). 성공하면 True"""
    if not PAGE: return False
    try: ig._call(f"{PAGE}/messages",{"recipient":json.dumps({"comment_id":cid}),"message":json.dumps({"text":dm_for(text)},ensure_ascii=False)},tries=1); return True
    except Exception as e: print("DM 실패(권한·설정 확인):",str(e)[:120]); return False
me=ig._get(ig.UID,{"fields":"username"}).get("username","")
since=datetime.now(timezone.utc)-timedelta(days=3); done=0
try: media=ig._get(f"{ig.UID}/media",{"fields":"id","limit":12}).get("data",[])
except Exception as e: print("게시물 목록 실패",e); sys.exit(0)
for m in media:
    try: cs=ig._get(f"{m['id']}/comments",{"fields":"id,text,username,timestamp,replies{username}","limit":50}).get("data",[])
    except Exception as e: print("댓글 읽기 실패(권한 확인 필요):",e); sys.exit(0)
    for c in cs:
        if c.get("username")==me or not wants(c.get("text","")): continue
        if datetime.fromisoformat(c["timestamp"].replace("+0000","+00:00"))<since: continue
        if any(r.get("username")==me for r in c.get("replies",{}).get("data",[])): continue
        dm=send_dm(c["id"],c.get("text",""))
        msg=f"@{c.get('username','')} "+reply_for(c.get("text",""),c["id"])+(" 📩 DM으로도 링크 보내 드렸어요!" if dm else "")
        if dm: ig.report("dm","ok",c.get("text","")[:30])
        try: ig._call(f"{c['id']}/replies",{"message":msg}); done+=1; print("답글:",c.get("text","")[:30],"→",msg[:50]); time.sleep(5)
        except Exception as e: print("답글 실패:",e)
        if done>=20: break
    if done>=20: break
print("답글",done,"개")
