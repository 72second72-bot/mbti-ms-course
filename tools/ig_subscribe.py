# -*- coding: utf-8 -*-
"""실시간 댓글(웹훅) 1회 설정: 'MBTI 석사과정' 페이지를 앱에 구독시킴 (Actions '인스타 실시간 연결'에서 실행)"""
import os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ig
from common import SITE
P=SITE["fb_page_id"]
print("지금 구독:",ig._get(f"{P}/subscribed_apps",{}).get("data"))
print("구독 설정:",ig._call(f"{P}/subscribed_apps",{"subscribed_fields":"feed"},tries=1))
print("바뀐 구독:",ig._get(f"{P}/subscribed_apps",{}).get("data"))
