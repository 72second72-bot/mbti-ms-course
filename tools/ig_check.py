# -*- coding: utf-8 -*-
"""읽기 전용 점검: 최근 게시물 20개의 캡션 첫 줄·시간·이미지 주소 출력 (아무것도 바꾸지 않음)"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import ig
if not ig.ready(): sys.exit("IG Secrets 없음")
for m in ig._get(f"{ig.UID}/media", {"fields": "id,caption,timestamp,media_type,permalink,media_url,children{media_url}", "limit": 20})["data"]:
    print("●", m["timestamp"], m.get("media_type"), m.get("permalink"))
    print("  ", (m.get("caption") or "").split("\n")[0][:80])
    for c in (m.get("children") or {}).get("data", [])[:3]: print("   IMG", c.get("media_url"))
    if m.get("media_url") and not m.get("children"): print("   IMG", m["media_url"])
