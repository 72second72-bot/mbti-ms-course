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
import viz, type_viz
T=load("types"); P=load("types_plus"); MP=load("match_plus")
lis=lambda a:"".join(f"<li>{esc(x)}</li>" for x in a)


HLS=["y","p","m","b","v","o"]
GHL={"NT":"v","NF":"m","SJ":"b","SP":"o"}
FNAME={"N":"직관","S":"감각","T":"사고","F":"감정"}
SECS=[("개요","summary"),("강점과 한계","sw"),("공감 포인트","facts"),("자주 하는 말","says"),("연애할 때","love"),("일·학교에서","work"),
      ("친구 사이에서","friend"),("일상 스타일","life"),("이렇게 말해 주세요","say"),("반전 매력","hidden"),("하루 시간표","day"),
      ("스트레스 반응","stress"),("제언","tips"),("어울리는 직업","jobs"),("궁합","match")]
# 30초 요약 + 상황별 바로가기 (2026-10-20: 목차 15개가 첫 방문에 부담이라는 의견 → 요약 먼저, 전체 목차는 접기)
QUICK=[("연애할 때","love","heart","p"),("친구 사이에서","friend","quote","m"),("일·학교에서","work","pencil","b"),("스트레스 받을 때","stress","bell","o"),("궁합","match","balance","v")]
def quick30(t):
    """30초 요약 (2026-11-13 운영자 '위쪽이 너무 길다' → 압축): 표지의 한 줄과 겹치는 문장은 빼고, 강점·조심·한마디를 이름표 + 한 줄씩, 바로 가기는 한 줄(휴대폰은 옆으로 밀기)"""
    d=T[t]; tip=plain(d["tips"]).split(". ")[0].rstrip(".")+"."
    row=lambda c,lab,txt: f'<div><span class="lab hl-{c}">{lab}</span><span>{txt}</span></div>'
    return f'''<section class="q30 no-print"><p class="caption" style="margin:0 0 8px">30초 요약</p>
    <div class="q30-rows">{row("m","강점"," · ".join(esc(plain(x)) for x in d["strengths"][:2]))}{row("p","조심",esc(plain(d["weaknesses"][0])))}{row("y","한마디",esc(tip))}</div>
    <div class="q30-go">{"".join(f'<a href="#s-{k}" class="hl-{c}"><i class="ic" style="--i:url(/img/i/{i}.svg)"></i>{n}</a>' for n,k,i,c in QUICK)}</div></section>'''
def lablink(page,name,desc): return f'<a class="lablink no-print" href="/{page}.html"><span>연구실 연결</span><b>{name}</b><small>{desc} →</small></a>'
def toc(t): return "".join(f'<a class="chip" href="#s-{k}">{i+1}. {n}</a>' for i,(n,k) in enumerate(SECS))
def icard(icon,c,title,text): return f'<div class="icard hl-{c}"><div class="h"><span class="bub hl-{c}"><i class="ic" style="--i:url(/img/i/{icon}.svg)"></i></span>{title}</div><p>{md(text)}</p></div>'
def sections(t):
    d=T[t]; x=P[t]; g=group(t); hc=GHL[g]; out=[]
    def h2(k,extra=""):
        i=[s[1] for s in SECS].index(k); return f'<h2 id="s-{k}"><span class="n hl-{HLS[i%6]}">{i+1}</span>{SECS[i][0]}{extra}</h2>'
    fs=viz.functions(t); LV=[100,72,45,22]; RANK=["주기능","부기능","3차 기능","열등 기능"]
    fstack="".join(f'<div class="f hl-{HLS[k]}"><div class="code">{f}<small>{RANK[k]}</small></div><div><b>{esc(MP["functions"][f]["nick"])}</b> <span>{FNAME[f[0]]}({"외향" if f[1]=="e" else "내향"})</span><div class="lvl"><i style="width:{LV[k]}%"></i></div><span>{esc(MP["functions"][f]["desc"])}</span></div></div>' for k,f in enumerate(fs))
    out.append(h2("summary")+f'<p>{md(d["summary"])}</p><div class="vizrow" style="margin-top:14px"><div class="card"><p class="caption" style="margin:0">그림 1. {t} 능력치</p>{viz.radar(x["stats"],f"var(--hl-{hc})")}</div>'
               f'<div class="card"><p class="caption">그림 2. 인지 기능 순서 <span class="muted">({" → ".join(fs)})</span></p><div class="fstack">{fstack}</div></div></div>')
    out.append(h2("sw")+f'<div class="grid2 swbox"><div class="card sw-plus"><p class="caption">강점</p><ul class="pm">{lis(d["strengths"])}</ul></div><div class="card sw-minus"><p class="caption">한계 (귀엽게 봐 주세요)</p><ul class="pm">{lis(d["weaknesses"])}</ul></div></div>'+gear(g,top=True))   # 필수 장비: 위쪽이 길어 여기로 (2026-11-13)
    out.append(h2("facts")+f'<p class="muted small no-print">나도 그렇다 싶은 걸 눌러 보세요.</p><ul class="checks" data-n="{len(d["facts"])}">{"".join(f"<li><button type=button><i></i>{esc(f)}</button></li>" for f in d["facts"])}</ul><p class="chk-res no-print" aria-live="polite"></p>')
    out.append(h2("says")+f'<div class="bubbles">{"".join(f"<p class=b{k%2}><span>{t}</span>{esc(y)}</p>" for k,y in enumerate(d["says"]))}</div>')
    L=x["love_detail"]
    out.append(h2("love")+f'<p>{md(d["love"])}</p><div class="cards4">{icard("heart","p","좋아할 때 신호",L["signal"])}{icard("calendar","y","이상적인 데이트",L["date"])}{icard("spark","o","싸울 때",L["fight"])}{icard("book","m",f"{t}와 연애하는 법",L["how_to"])}</div>')
    out[-1]+=lablink("love","연애 연구실","12문제로 알아보는 나의 연애 스타일 8가지")
    W=x["work_detail"]
    out.append(h2("work")+f'<p>{md(d["work"])}</p><div class="cards4">{icard("pencil","b","일하는 스타일",W["style"])}{icard("cap","v","상사일 때",W["boss"])}{icard("clipboard","y","후배·신입일 때",W["junior"])}{icard("chat","m","팀에서 맡는 역할",W["role"])}</div>')
    out[-1]+=lablink("career",f"진로 연구실","{t}에게 맞는 일·환경·동료 처방전".format(t=t))
    out.append(h2("friend")+f'<p>{md(d["friend"])}</p>'+lablink("group","우리 모임 연구","친구들 유형을 넣으면 팀 이름·역할·제일 잘 맞는 짝이 나와요")+lablink("saju","MBTI × 사주",f"생년월일만 넣으면 {t}와 내 사주의 운명 싱크로율이 나와요"))
    F=x["life"]
    out.append(h2("life")+f'<div class="cards4">{icard("diploma","y","돈 쓰는 스타일",F["money"])}{icard("book","b","공부 스타일",F["study"])}{icard("phone","p","SNS·카톡 스타일",F["sns"])}{icard("calendar","m","여행 스타일",F["travel"])}</div>')
    bubi=lambda ic,c:f'<span class="bub hl-{c}"><i class="ic" style="--i:url(/img/i/{ic}.svg)"></i></span>'
    out.append(h2("say")+f'<div class="cards4"><div class="icard hl-m"><div class="h">{bubi("quote","m")}{t}에게 하면 좋은 말</div><ul class="says ilist">{lis("“"+y+"”" for y in x["dos"])}</ul></div><div class="icard hl-p"><div class="h">{bubi("chat","p")}피하면 좋은 말</div><ul class="nots ilist">{lis("“"+y+"”" for y in x["donts"])}</ul></div></div>')   # 위 카드들과 같은 아이콘 카드 (2026-11-15)
    out.append(h2("hidden")+f'<div class="icard hl-{hc}"><div class="h"><span class="bub hl-{hc}"><i class="ic" style="--i:url(/img/i/spark.svg)"></i></span>알고 보면 반전</div><p>{md(x["hidden"])}</p></div>')
    out.append(h2("day")+type_viz.day_chart(t,x["day"]))
    out.append(h2("stress")+f'<p>{md(d["stress"])}</p>')
    out.append(h2("tips")+f'<p>{md(d["tips"])}</p>')
    out.append(h2("jobs")+f'<div class="jobcards">{"".join(f"<div class=jobc><small>{t} 연구생 추천 진로 No.{k+1}</small><b>{esc(j)}</b></div>" for k,j in enumerate(d["jobs"]))}</div>')
    row=sorted(((u,viz.score(T,t,u)) for u in TYPES),key=lambda z:TYPES.index(z[0]))
    # 궁합 지도 칸 (파이썬 3.11은 f-string 안 역슬래시를 못 써서 따로 만듦)
    heat="".join('<a class="%s %s" href="/match.html#%s-%s" title="%s × %s: %s점">%s<b>%s</b></a>'%(viz.heat_class(v),"me" if u==t else "",t,u,t,u,v,u,v) for u,v in row)
    pair=lambda arr:"".join(f'<a href="/match.html#{t}-{u}">{u} <span class="muted small">{esc(T[u]["nick"])}</span></a>' for u in arr)
    out.append(h2("match")+f'<p class="caption">잘 맞는 유형</p><div class="pairs" style="margin-bottom:16px">{pair(d["best"])}</div><p class="caption">삐걱대기 쉬운 유형</p><div class="pairs">{pair(d["worst"])}</div>'
               +type_viz.constellation(t,viz.score,d["best"],d["worst"],T)+f'<p class="caption" style="margin-top:18px">그림 5. {t}의 16유형 궁합 지도 <span class="muted">(누르면 자세한 궁합)</span></p><div class="heat">{heat}</div>'
               f'<div class="heatlegend">낮음 <i class="h1"></i><i class="h2"></i><i class="h3"></i><i class="h4"></i><i class="h5"></i> 높음</div>')
    return "\n".join("  "+o for o in out)

def type_page(t):
    d=T[t]; g=group(t); no=TYPES.index(t)+1
    pair=lambda arr:"".join(f'<a href="/match.html#{t}-{x}">{x} <span class="muted small">{esc(T[x]["nick"])}</span></a>' for x in arr)
    others="".join(f'<a class="tile g-{group(x)}" href="/types/{x}.html"><img class="tf" src="/img/char/face/{x}.webp" alt="" width="44" height="44" loading="lazy"><div class="ty">{x}</div><div class="nk">{esc(T[x]["nick"])}</div></a>' for x in TYPES if x!=t)
    body=f'''<body data-type="{t}" data-nick="{esc(d["nick"])}">
<main class="wrap g-{g}">
  <section class="cover">
    <span class="stamp" data-c="{ {"NT":"v","NF":"m","SJ":"b","SP":"o"}[g] }" hidden>심사 통과</span>
    <div class="eyebrow">{SITE["name"]} 유형 연구 No.{no:02d}</div>
    <div class="gbar"></div>
    <div class="ty"><span class="tyw">{t}</span></div>
    <div class="nk"><mark class="c">{esc(d["nick"])}</mark></div>
    <div class="one">{esc(d["one"])}</div>
    <div class="chips" style="justify-content:center;margin-top:16px">{"".join(f'<span class="chip">{esc(k)}</span>' for k in d["keywords"])}</div>
    <div class="meta">분류: {GROUPS[g]} ({g}) · 키워드 {len(d["keywords"])}개 · 관찰 기록 {len(d["facts"])}건</div>
  </section>
  <div id="mine"></div>
  {quick30(t)}
  {type_viz.student_card(t,d["nick"],MP["functions"][viz.functions(t)[0]]["nick"],no)}
  <div class="no-print" id="share"></div>
  <details class="tocbox no-print"><summary>전체 목차 {len(SECS)}개 보기</summary><nav class="chips toc" aria-label="목차">{toc(t)}</nav></details>
{sections(t)}
  <h2><span class="n hl-o">부록</span>다른 유형 연구 자료</h2>
  <div class="grid4">{others}</div>
</main>'''
    return page(f'{t} {d["nick"]} - 성격·연애·궁합·직업 | {SITE["name"]}',
        f'{t} {d["nick"]}: {d["one"]} {t}의 강점과 약점, 연애 스타일, 잘 맞는 궁합, 어울리는 직업까지.',
        f"types/{t}.html",body,'\n<script type="module" src="/js/typepage.js"></script>',og_image=f"og/{t}.png")

def index_page():
    blocks="".join(f'<div class="grouphead g-{g}"><b>{n}</b><span class="muted small">{g}</span></div><div class="grid4">'+
        "".join(f'<a class="tile g-{g}" href="/types/{x}.html"><span class="no">No.{TYPES.index(x)+1:02d}</span><img class="mini face" src="/img/char/face/{x}.webp" alt="" width="64" height="64" loading="lazy">'
                f'<div class="ty"><span>{x}</span></div><div class="nk">{esc(T[x]["nick"])}</div>'
                f'<div class="kw">{" ".join("#"+esc(k) for k in T[x]["keywords"][:2])}<em>{viz.functions(x)[0]} 주기능</em></div></a>' for x in TYPES if group(x)==g)+"</div>"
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
    urls=["","test.html","types/","games.html","match.html","guess.html","dayquest.html","speed.html","balance.html","today/","group.html","love.html","career.html","diploma.html","saju.html","privacy.html"]+[f"types/{t}.html" for t in TYPES]
    urls+=sorted(os.path.relpath(p,ROOT).replace(os.sep,"/") for p in glob.glob(os.path.join(ROOT,"today","20*.html")))
    urls+=["rank/"]+sorted("rank/"+os.path.basename(p) for p in glob.glob(os.path.join(ROOT,"rank","[rw]*.html")))   # 순위·이유 페이지
    urls+=["notes/"]+sorted("notes/"+os.path.basename(p) for p in glob.glob(os.path.join(ROOT,"notes","*-*.html")))   # 연구 노트 (2026-11-11)
    write("sitemap.xml",'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
        "".join(f'  <url><loc>{SITE["url"]}/{u}</loc><lastmod>{today}</lastmod></url>\n' for u in urls)+"</urlset>\n")
    feed()

def feed(n=30):
    """RSS (feed.xml): 최근 '오늘의 세미나' 페이지. 네이버 서치어드바이저 'RSS 제출'용 (2026-10-13)"""
    import re, html as H
    from email.utils import format_datetime
    from datetime import datetime, timezone, timedelta
    items=[]
    for p in sorted(glob.glob(os.path.join(ROOT,"today","20*.html")),reverse=True)[:n]:
        d=os.path.basename(p)[:10]; src=open(p,encoding="utf-8").read()
        t=re.search(r"<title>(.*?)</title>",src,re.S); ds=re.search(r'name="description" content="([^"]*)"',src)
        when=format_datetime(datetime.fromisoformat(d).replace(hour=0,minute=5,tzinfo=timezone(timedelta(hours=9))))
        url=f'{SITE["url"]}/today/{d}.html'
        items.append(f"  <item><title>{t.group(1).strip() if t else d}</title><link>{url}</link><guid>{url}</guid>"
                     f"<description>{ds.group(1) if ds else ''}</description><pubDate>{when}</pubDate></item>\n")
    write("feed.xml",'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>\n'
        f'  <title>{SITE["name"]} | 오늘의 MBTI 세미나</title><link>{SITE["url"]}/</link>\n'
        '  <description>매일 바뀌는 상황별 16유형 반응 기록. 무료 MBTI 검사·상황 퀴즈·밸런스 게임·궁합</description><language>ko</language>\n'
        +"".join(items)+"</channel></rss>\n")

if __name__=="__main__":
    for t in TYPES: write(f"types/{t}.html",type_page(t))
    write("types/index.html",index_page())
    sitemap()
    print("유형 페이지 17쪽 + sitemap.xml 완료")
