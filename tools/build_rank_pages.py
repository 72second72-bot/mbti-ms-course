"""검색용 순위·이유 페이지 (2026-10-13): rank/r01~15.html(순위 TOP5), rank/w01~15.html(16유형별 이유), rank/index.html 목록
문장은 data/rank_topics.json·why_topics.json (인스타 저녁 카드와 같은 원본). python tools/build_rank_pages.py"""
import os, sys, re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
T=load("types"); R=load("rank_topics"); Wt=load("why_topics")
def b(s): return re.sub(r"\*\*(.+?)\*\*",r"<b>\1</b>",esc(s))
def plain(s): return s.replace("**","")
def title_of(k,tp): return f"{tp['title']} MBTI 순위 TOP5" if k=="r" else f"MBTI별 {tp['title']}"
ALL=[("r",i,tp) for i,tp in enumerate(R)]+[("w",i,tp) for i,tp in enumerate(Wt)]

def more(k0,i0):
    """같은 종류 다른 주제 6개 링크"""
    lst=[(k,i,tp) for k,i,tp in ALL if not (k==k0 and i==i0)]
    idx=list(dict.fromkeys((i0*7+j*5+(k0=="w")*3)%len(lst) for j in range(6)))
    return "".join(f'<li><a href="/rank/{k}{i+1:02d}.html">{esc(title_of(k,tp))}</a></li>' for k,i,tp in (lst[x] for x in idx))

def one(k,i,tp):
    name=f"{k}{i+1:02d}"; t=title_of(k,tp)
    if k=="r":
        rows="".join(f'<tr class="g-{group(ty)}"><td class="ty">{n+1}위</td><td><b style="color:var(--g)">{ty}</b> <a class="small" href="/types/{ty}.html">{esc(T[ty]["nick"])}</a><span>{b(x)}</span></td></tr>' for n,(ty,x) in enumerate(tp["rows"]))
        top=" ".join(f"{n+1}위 {ty}" for n,(ty,_) in enumerate(tp["rows"]))
        desc=f"{t} {top}. 내 유형은 몇 위?"
        lead=f"16유형 중 '{tp['title']}' 유형은 누구일까? MBTI 석사과정 연구진이 꼽은 TOP5예요."
        cap=f"표 1. {esc(t)}"
        tbl=f'<table class="tbl"><tr><th>순위</th><th>유형과 관찰 기록</th></tr>{rows}</table>'
    else:
        cell=lambda ty:'<mark class="c hl-p"><b>'+esc(tp["rows"][ty])+'</b></mark>' if ty==tp["pick"] else esc(tp["rows"][ty])   # 파이썬 3.11 호환 (2026-11-21)
        rows="".join(f'<tr class="g-{group(ty)}"><td class="ty">{ty}</td><td>{cell(ty)}<span><a href="/types/{ty}.html">{esc(T[ty]["nick"])}</a></span></td></tr>' for ty in TYPES)
        desc=f"{t}: {tp['pick']}는 '{tp['rows'][tp['pick']]}'. 16유형 전부의 {tp['title']}를 한눈에."
        lead=f"같은 상황, 16가지 다른 이유. MBTI 석사과정 연구진의 현장 관찰 기록이에요."
        cap=f"표 1. 16유형의 {esc(tp['title'])} (분홍 칸: 연구진 최다 득표)"
        tbl=f'<table class="tbl"><tr><th>유형</th><th>관찰된 이유</th></tr>{rows}</table>'
    body=f'''<body>
<main class="wrap" style="max-width:680px">
  <div class="eyebrow" style="margin-top:34px">{"순위 발표" if k=="r" else "유형별 관찰"} No.{i+1} · <a href="/rank/">연구 발표 모음</a></div>
  <h1 style="margin:6px 0 10px">{esc(t)}</h1>
  <p class="muted">{esc(lead)}</p>
  <img src="/share/rank/{name}.jpg" alt="{esc(t)} 카드" width="1080" height="1350" loading="lazy" style="width:100%;height:auto;border:1.5px solid var(--ink);border-radius:6px;margin:8px 0 18px">
  <p class="caption">{cap}</p>
  {tbl}
  {gear(group(tp["rows"][0][0] if k=="r" else tp["pick"]),cap=(f"1위 {tp['rows'][0][0]} 같은 {GROUPS[group(tp['rows'][0][0])]} 연구생의 필수 장비" if k=="r" else f"{tp['pick']} 같은 {GROUPS[group(tp['pick'])]} 연구생의 필수 장비"))}
  <p class="muted small">* 경향일 뿐, 개인차가 커요. 재미로 봐 주세요.</p>
  <div class="share"><a class="btn sm" href="/test.html">내 유형 무료 검사</a><a class="btn sm ghost" href="/match.html">궁합 보기</a></div>
  <h2><span class="n hl-y">더 보기</span>다른 연구 발표</h2>
  <ul class="refs">{more(k,i)}</ul>
  <p class="muted small">매일 저녁 새 순위가 올라와요. 인스타그램 <a href="https://www.instagram.com/{SITE["insta"]}/">@{SITE["insta"]}</a></p>
</main>'''
    write(f"rank/{name}.html",page(f'{t} | {SITE["name"]}',desc,f"rank/{name}.html",body,og_image=f"og/rank/{name}.png"))

def index():
    sec=lambda k,lab:f'<h2><span class="n hl-{"y" if k=="r" else "m"}">{lab}</span></h2><ul class="refs">'+"".join(f'<li><a href="/rank/{kk}{i+1:02d}.html">{esc(title_of(kk,tp))}</a></li>' for kk,i,tp in ALL if kk==k)+"</ul>"
    body=f'''<body>
<main class="wrap" style="max-width:680px">
  <div class="eyebrow" style="margin-top:34px">연구 발표 모음</div>
  <h1 style="margin:6px 0 10px">MBTI 순위 · 유형별 이유 모음</h1>
  <p class="muted">카톡 답장 느린 MBTI, 돈 관리 잘하는 MBTI, MBTI별 잠수 타는 이유까지. 16유형을 비교한 연구 발표를 모았어요.</p>
  {sec("r","MBTI 순위 TOP5")}{sec("w","MBTI별 이유")}
  <div class="share"><a class="btn sm" href="/test.html">내 유형 무료 검사</a></div>
</main>'''
    write("rank/index.html",page(f'MBTI 순위 · 유형별 이유 모음 | {SITE["name"]}',"카톡 답장 느린 MBTI, 돈 관리 잘하는 MBTI, MBTI별 잠수 타는 이유 등 16유형 비교 순위와 이유 모음","rank/index.html",body))

if __name__=="__main__":
    for k,i,tp in ALL: one(k,i,tp)
    index(); print("순위·이유 페이지",len(ALL)+1,"쪽")
