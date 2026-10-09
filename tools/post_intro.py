# -*- coding: utf-8 -*-
"""고정 게시물 '개강 안내' 3장을 한 번 게시 (Actions → 인스타 개강 안내 올리기 → Run workflow). 이미 올렸으면 건너뜀"""
import os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ig
from common import SITE
if not ig.ready(): print("IG 키 없음, 건너뜀"); sys.exit(0)
caption=f"""📌 MBTI 석사과정 개강 안내
MBTI만 연구하는 가상의 대학원이 문을 열었습니다. 등록금 없음, 졸업 시험 없음.

📅 매일 아침 8시 | 오늘의 세미나 (상황별 16유형 반응)
🔍 일요일 | 이번 주 유형 연구
⚖️ 매일 스토리 | 오늘의 토론 주제 (A vs B)
💬 댓글에 내 유형을 남기면 연구 자료 링크로 답장해 드려요

🎓 입학시험(무료 MBTI 검사 60문항)은 프로필 링크에서
※ 공식 MBTI 검사가 아닌 재미용 성격유형 검사예요

#MBTI #MBTI석사과정 #성격유형 #MBTI검사 #무료MBTI검사 #MBTI궁합 #MBTI공감"""
if any(c.startswith("📌 MBTI 석사과정 개강 안내") for c in ig.recent_captions(30)): print("이미 올렸어요"); sys.exit(0)
urls=[f"{SITE['url']}/share/intro/{k}.jpg" for k in (1,2,3)]
if not ig.wait_online(urls): print("이미지가 아직 배포 전"); sys.exit(1)
print("게시물", ig.publish(urls,caption))
