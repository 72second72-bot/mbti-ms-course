# -*- coding: utf-8 -*-
"""읽기 전용 점검: 최근 게시물 20개의 캡션 첫 줄·시간·이미지 주소 출력 (아무것도 바꾸지 않음)"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import ig
if not ig.ready(): sys.exit("IG Secrets 없음")
# 토큰 점검: 종류·권한·만료 (2026-10-10 DM 권한 추가 확인용)
try:
    d=ig._get("debug_token",{"input_token":ig.TOK}).get("data",{})
    print("토큰 종류:",d.get("type"),"| 유효:",d.get("is_valid"),"| 만료:",d.get("expires_at") or "없음")
    sc=d.get("scopes",[]); print("권한:",", ".join(sc))
    for need in ("instagram_manage_messages","pages_messaging","instagram_manage_comments","instagram_content_publish"):
        print(" ",need,"✅" if need in sc else "❌ 없음")
except Exception as e: print("토큰 점검 실패:",e)
print("계정:",ig._get(ig.UID,{"fields":"username"}).get("username"))
for m in ig._get(f"{ig.UID}/media", {"fields": "id,caption,timestamp,media_type,permalink,media_url,children{media_url}", "limit": 5})["data"]:
    print("●", m["timestamp"], m.get("media_type"), m.get("permalink"))
    print("  ", (m.get("caption") or "").split("\n")[0][:80])
    for c in (m.get("children") or {}).get("data", [])[:3]: print("   IMG", c.get("media_url"))
    if m.get("media_url") and not m.get("children"): print("   IMG", m["media_url"])

# '첫 학기' 게시물 이미지가 새 그림(share/kickoff)인지 옛 그림(2학기, share/update1)인지 비교
import io, subprocess, urllib.request
from PIL import Image, ImageChops, ImageStat
def small(im): return im.convert("L").resize((108, 135))
def diff(a, b): return ImageStat.Stat(ImageChops.difference(a, b)).mean[0]
for m in ig._get(f"{ig.UID}/media", {"fields": "caption,children{media_url}", "limit": 20})["data"]:
    if "첫 학기" not in (m.get("caption") or "").split("\n")[0]: continue
    for i, c in enumerate(m["children"]["data"], 1):
        got = small(Image.open(io.BytesIO(urllib.request.urlopen(c["media_url"], timeout=60).read())))
        new = small(Image.open(f"share/kickoff/p{i}.jpg"))
        old = small(Image.open(io.BytesIO(subprocess.run(["git", "show", f"bc5495f:share/update1/p{i}.jpg"], capture_output=True).stdout)))
        a, b = diff(got, new), diff(got, old)
        print(f"첫 학기 {i}장: 새 그림과 차이 {a:.1f} / 옛(2학기) 그림과 차이 {b:.1f} → {'새 그림 OK' if a < b else '옛 그림!'}")
