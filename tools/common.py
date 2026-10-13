# -*- coding: utf-8 -*-
"""생성기 공통: 경로, 사이트 설정, 데이터 읽기, 페이지 머리말"""
import io, os, json, html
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
def page(title,desc,path,body,script="",og_image="og.png"):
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
