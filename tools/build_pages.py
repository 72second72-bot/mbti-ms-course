# -*- coding: utf-8 -*-
"""
검색용 정적 페이지 생성기:  python tools/build_pages.py
  types/XXXX.html (16유형 풀이, 검사 결과 페이지로도 씀), types/index.html, sitemap.xml
문장 원본: data/types.json  → 문장을 고치면 다시 실행 후 커밋
"""
import os, sys, glob
from datetime import date
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
T=load("types")
lis=lambda a:"".join(f"<li>{esc(x)}</li>" for x in a)

def type_page(t):
    d=T[t]; g=group(t); no=TYPES.index(t)+1
    pair=lambda arr:"".join(f'<a href="/match.html#{t}-{x}">{x} <span class="muted small">{esc(T[x]["nick"])}</span></a>' for x in arr)
    others="".join(f'<a class="tile g-{group(x)}" href="/types/{x}.html"><div class="ty">{x}</div><div class="nk">{esc(T[x]["nick"])}</div></a>' for x in TYPES if x!=t)
    body=f'''<body data-type="{t}" data-nick="{esc(d["nick"])}">
<main class="wrap g-{g}">
  <section class="cover">
    <div class="stamp" hidden>심사<br>통과</div>
    <div class="eyebrow">{SITE["name"]} 유형 연구 No.{no:02d}</div>
    <div class="gbar"></div>
    <div class="ty">{t}</div>
    <div class="nk"><mark class="c">{esc(d["nick"])}</mark></div>
    <div class="one">{esc(d["one"])}</div>
    <div class="chips" style="justify-content:center;margin-top:16px">{"".join(f'<span class="chip">{esc(k)}</span>' for k in d["keywords"])}</div>
    <div class="meta">분류: {GROUPS[g]} ({g}) · 키워드 {len(d["keywords"])}개 · 관찰 기록 {len(d["facts"])}건</div>
  </section>
  <div id="mine"></div>
  <div class="no-print" id="share"></div>
  <h2><span class="n hl-y">1</span>개요</h2>
  <p>{md(d["summary"])}</p>
  <h2><span class="n hl-p">2</span>강점과 한계</h2>
  <div class="grid2">
    <div class="card"><p class="caption">강점</p><ul class="dots">{lis(d["strengths"])}</ul></div>
    <div class="card"><p class="caption">한계 (귀엽게 봐 주세요)</p><ul class="dots">{lis(d["weaknesses"])}</ul></div>
  </div>
  <h2><span class="n hl-m">3</span>관찰 기록: {t} 공감 포인트</h2>
  <ol class="refs">{lis(d["facts"])}</ol>
  <h2><span class="n hl-b">4</span>발화 기록: {t}가 자주 하는 말</h2>
  <ol class="refs">{lis("“"+x+"”" for x in d["says"])}</ol>
  <h2><span class="n hl-v">5</span>연애할 때</h2><p>{md(d["love"])}</p>
  <h2><span class="n hl-o">6</span>일·학교에서</h2><p>{md(d["work"])}</p>
  <h2><span class="n hl-y">7</span>친구 사이에서</h2><p>{md(d["friend"])}</p>
  <h2><span class="n hl-p">8</span>스트레스 반응</h2><p>{md(d["stress"])}</p>
  <h2><span class="n hl-m">9</span>제언</h2><p>{md(d["tips"])}</p>
  <h2><span class="n hl-b">10</span>어울리는 직업</h2>
  <div class="chips">{"".join(f'<span class="chip">{esc(j)}</span>' for j in d["jobs"])}</div>
  <h2><span class="n hl-v">11</span>궁합</h2>
  <p class="caption">잘 맞는 유형</p><div class="pairs" style="margin-bottom:16px">{pair(d["best"])}</div>
  <p class="caption">삐걱대기 쉬운 유형</p><div class="pairs">{pair(d["worst"])}</div>
  <h2><span class="n hl-o">부록</span>다른 유형 연구 자료</h2>
  <div class="grid4">{others}</div>
</main>'''
    return page(f'{t} {d["nick"]} - 성격·연애·궁합·직업 | {SITE["name"]}',
        f'{t} {d["nick"]}: {d["one"]} {t}의 강점과 약점, 연애 스타일, 잘 맞는 궁합, 어울리는 직업까지.',
        f"types/{t}.html",body,'\n<script type="module" src="/js/typepage.js"></script>',og_image=f"og/{t}.png")

def index_page():
    blocks="".join(f'<div class="grouphead g-{g}"><b>{n}</b><span class="muted small">{g}</span></div><div class="grid4">'+
        "".join(f'<a class="tile g-{g}" href="/types/{x}.html"><div class="ty">{x}</div><div class="nk">{esc(T[x]["nick"])}</div></a>' for x in TYPES if group(x)==g)+"</div>"
        for g,n in GROUPS.items())
    body=f'''<body>
<main class="wrap">
  <h1>16가지 MBTI 유형 <mark class="c hl-m">연구 자료</mark></h1>
  <p class="muted">유형을 누르면 성격·연애·일·궁합 풀이를 볼 수 있어요. 내 유형을 모른다면 <a href="/test.html">무료 검사</a>부터!</p>
  {blocks}
  <h2><span class="n hl-p">기초</span>네 글자의 뜻</h2>
  <div class="card"><b>E 외향 / I 내향</b> — 에너지를 사람에게서 얻나, 혼자 있을 때 얻나<br>
  <b>S 감각 / N 직관</b> — 지금 눈앞의 사실을 보나, 숨은 의미와 가능성을 보나<br>
  <b>T 사고 / F 감정</b> — 결정할 때 논리가 먼저인가, 사람 마음이 먼저인가<br>
  <b>J 판단 / P 인식</b> — 계획대로 정리된 게 편한가, 열어 두고 맞춰 가는 게 편한가</div>
</main>'''
    return page(f'16가지 MBTI 유형 총정리 | {SITE["name"]}','ISTJ부터 ENTJ까지 16가지 MBTI 유형의 별명과 성격, 연애, 궁합을 한눈에.',"types/index.html",body)

def sitemap():
    today=date.today().isoformat()
    urls=["","test.html","types/","games.html","match.html","guess.html","dayquest.html","speed.html","balance.html","today/","privacy.html"]+[f"types/{t}.html" for t in TYPES]
    urls+=sorted(os.path.relpath(p,ROOT).replace(os.sep,"/") for p in glob.glob(os.path.join(ROOT,"today","20*.html")))
    write("sitemap.xml",'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
        "".join(f'  <url><loc>{SITE["url"]}/{u}</loc><lastmod>{today}</lastmod></url>\n' for u in urls)+"</urlset>\n")

if __name__=="__main__":
    for t in TYPES: write(f"types/{t}.html",type_page(t))
    write("types/index.html",index_page())
    sitemap()
    print("유형 페이지 17쪽 + sitemap.xml 완료")
