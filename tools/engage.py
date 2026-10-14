# -*- coding: utf-8 -*-
"""오늘 들러 볼 게시물 목록 (2026-10-14): 해시태그 인기·최신 게시물을 읽기만 함(공식 API). 댓글·팔로우는 운영자가 직접
  python tools/engage.py test   읽기 권한 시험 (해시태그 검색 / 다른 계정 둘러보기)"""
import os, sys, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ig
def test():
    try:
        h=ig._get("ig_hashtag_search",{"user_id":ig.UID,"q":"mbti"}); print("해시태그 검색:",h)
        hid=h["data"][0]["id"]
        top=ig._get(f"{hid}/top_media",{"user_id":ig.UID,"fields":"id,caption,permalink,like_count,comments_count,timestamp","limit":5})
        for m in top.get("data",[]): print(" -",m.get("permalink"),m.get("like_count"),(m.get("caption") or "")[:40].replace("\n"," "))
    except Exception as e: print("해시태그 검색 실패:",e)
    try:
        r=ig._get(ig.UID,{"fields":"business_discovery.username(bamtipentp_toon){followers_count,media.limit(3){permalink,like_count,comments_count}}"})
        print("다른 계정 둘러보기:",json.dumps(r,ensure_ascii=False)[:500])
    except Exception as e: print("다른 계정 둘러보기 실패:",e)
if __name__=="__main__":
    if not ig.ready(): print("IG 키 없음"); sys.exit(0)
    {"test":test}[sys.argv[1] if len(sys.argv)>1 else "test"]()
