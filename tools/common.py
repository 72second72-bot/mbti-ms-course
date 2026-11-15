# -*- coding: utf-8 -*-
"""생성기 공통: 경로, 사이트 설정, 데이터 읽기, 페이지 머리말"""
import io, os, re, json, html
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS=os.path.join(ROOT,"tools"); DATA=os.path.join(ROOT,"data"); FONTS=os.path.join(TOOLS,"fonts")
SITE=json.load(io.open(os.path.join(TOOLS,"site.json"),encoding="utf-8"))
TYPES=["ISTJ","ISFJ","INFJ","INTJ","ISTP","ISFP","INFP","INTP","ESTP","ESFP","ENFP","ENTP","ESTJ","ESFJ","ENFJ","ENTJ"]
GROUPS={"NT":"분석가형","NF":"외교관형","SJ":"관리자형","SP":"탐험가형"}
GCOLOR={"NT":"#7C5CFF","NF":"#16A974","SJ":"#2F7BEA","SP":"#E8930C"}
def group(t): return ("NT" if t[2]=="T" else "NF") if t[1]=="N" else ("SJ" if t[3]=="J" else "SP")
def load(name): return json.load(io.open(os.path.join(DATA,name+".json"),encoding="utf-8"))
esc=lambda s:html.escape(str(s))
def write(path,text):
    p=os.path.join(ROOT,path); os.makedirs(os.path.dirname(p),exist_ok=True)
    io.open(p,"w",encoding="utf-8",newline="\n").write(text)
HEAD=io.open(os.path.join(TOOLS,"head.html"),encoding="utf-8").read().strip()
def short(desc,n=80):
    """검색 설명은 80자 이내 (네이버 서치어드바이저 권장, 2026-10-13)"""
    if len(desc)<=n: return desc
    cut=desc[:n-1]; sp=cut.rfind(" ")
    return (cut[:sp] if sp>n*0.6 else cut).rstrip(" ,.·:")+"…"
OG_BY_PATH=[("types/index","og/lib.png"),("rank/index","og/lib.png"),("today/","og/today.png"),("notes/index","og/notes.png")]   # 링크 미리보기 카드(tools/og_cards.py, 2026-11-13 통일)
def page(title,desc,path,body,script="",og_image="og.png"):
    if og_image=="og.png": og_image=next((o for k,o in OG_BY_PATH if path.startswith(k)),"og.png")
    og_image+=("&" if "?" in og_image else "?")+("v=4" if og_image in ("og.png","og/lib.png","og/match.png") or re.fullmatch(r"og/([EI][SN][TF][JP]|rank/[rw]\d\d)\.png",og_image) else "v=3")  # 카톡 캐시 갱신용, 카드 바꾸면 올리기(og.png는 2026-11-13 A안, 유형·도서관·궁합 카드는 낙서 캐릭터로 v=4)
    desc=short(desc)
    url=f'{SITE["url"]}/{path}'.replace("/index.html","/")
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
{HEAD.replace("og.png",og_image)}
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<link rel="canonical" href="{url}">
</head>
{body}
<script type="module">import "/js/common.js";</script>{script}
</body>
</html>
'''
import re as _re
def md(t):
    """**굵게** → <b class="kb">, __밑줄__ → <u class="ul"> (data/types.json의 강조 표시)"""
    return _re.sub(r"__(.+?)__",r'<u class="ul">\1</u>',_re.sub(r"\*\*(.+?)\*\*",r'<b class="kb">\1</b>',esc(t)))
def plain(t): return str(t).replace("**","").replace("__","")

# 쿠팡 파트너스 추천템 (2026-10-13, 기질 그룹별 검색 결과 링크, 파트너스 ID AF1322845)
GEAR={"NT":("전략 보드게임","머리 쓰는 주말을 위한 연구 장비","https://link.coupang.com/a/hOo5FJB7Aq"),
      "NF":("감성 다이어리","생각과 마음을 적어 두는 연구 노트","https://link.coupang.com/a/hOo6D2tYoS"),
      "SJ":("데일리 플래너","계획을 지키는 연구 일정표","https://link.coupang.com/a/hOo7eoyCjc"),
      "SP":("여행 필수템","바로 떠나는 현장 조사 장비","https://link.coupang.com/a/hOo7LYCloq")}
def gear(g,top=False,cap=None):
    name,why,url=GEAR[g]
    return (f'<div class="gear no-print{" gtop" if top else ""}"><p class="caption">{esc(cap or (GROUPS[g]+" 연구생의 필수 장비"))}</p>'
            f'<a class="gearbtn hl-{ {"NT":"v","NF":"m","SJ":"b","SP":"o"}[g] }" href="{url}" target="_blank" rel="sponsored noopener"><span class="gl hl-{ {"NT":"v","NF":"m","SJ":"b","SP":"o"}[g] }">{g}</span>'
            f'<span><b>{name}</b><small>{why} · 쿠팡에서 보기 →</small></span></a>'
            f'<p class="gearnote">이 링크로 구매하시면 쿠팡 파트너스 활동에 따라 일정액의 수수료를 받을 수 있어요.</p></div>')
def gear_day(d,cap=None):
    """날짜마다 그룹을 돌려 가며 (오늘의 세미나 등)"""
    return gear(["NT","NF","SJ","SP"][d.toordinal()%4],cap=cap)
