# -*- coding: utf-8 -*-
"""티스토리 홍보 글 준비 (2026-11-12 운영자 요청 '티스토리 블로그 만들어서 지속적으로 홍보').
티스토리는 글 올리기 API가 없어서(2024 종료) 이 스크립트가 '붙여넣기만 하면 되는 글'을 만들고,
운영자가 로그인해 둔 크롬에서 Claude(브라우저 세션)가 /blogkit/ 페이지를 열어 오늘 글을 복사해 올린다.

  python tools/build_blogkit.py   → blogkit/index.html(올릴 순서·날짜) + blogkit/{id}.html(제목·태그·HTML 본문 복사 버튼)
글 종류 5가지(순서대로 섞어 월·수·금 1편씩): 순위(rank 15) · 이유(why 15) · 생활 연구(life 9) · 궁합 단계(pair 11) · 16유형 소개(16)
사이트 글을 그대로 옮기지 않고 도입·정리·FAQ를 새로 붙이고, 전체 내용은 사이트로 이어지게(중복 문서 피하기). noindex·robots 제외.
"""
import os, sys, re, json
from datetime import date, timedelta
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

START = date(2026, 11, 16)          # 첫 글: 월요일
DAYS = (0, 2, 4)                    # 월·수·금
URL = SITE["url"]
T = load("types"); R = load("rank_topics"); W = load("why_topics"); L = load("life_topics"); PR = load("pair_topics")
GN = {"NT": "분석가형", "NF": "외교관형", "SJ": "관리자형", "SP": "탐험가형"}
GC = {"NT": "#D3C2FF", "NF": "#A6E8CC", "SJ": "#AFD6FF", "SP": "#FFCB94"}
plainb = lambda s: re.sub(r"\*\*|__", "", s)
dot = lambda s: s if s.rstrip()[-1:] in ".!?~" else s+"."
bold = lambda s: re.sub(r"__(.+?)__", r"<u>\1</u>", re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(s)))

# ---- 티스토리 본문 공통 조각 (인라인 스타일: 블로그 스킨이 달라도 모양 유지) ----
def box(html, bg="#FFF8D6"): return f'<div style="background:{bg};border:1.5px solid #191917;border-radius:6px;padding:16px 18px;margin:18px 0">{html}</div>'
def img(src, alt): return f'<p style="text-align:center"><img src="{URL}{src}" alt="{esc(alt)}" style="max-width:100%;border:1px solid #ddd"></p>'
def cta(path, text, sub=""):
    return (f'<div style="border:2px solid #191917;border-radius:6px;padding:18px;margin:26px 0;text-align:center;background:#FFFEF9">'
            f'<p style="margin:0 0 6px;font-weight:700">{esc(text)}</p>{f"<p style=margin:0 0 12px;color:#625D51>{esc(sub)}</p>" if sub else ""}'
            f'<p style="margin:0"><a href="{URL}{path}" style="display:inline-block;background:#191917;color:#fff;padding:10px 20px;border-radius:6px;text-decoration:none;font-weight:700">MBTI 석사과정에서 보기 →</a></p></div>')
def faq(qs): return "<h2>자주 묻는 질문</h2>" + "".join(f"<p><b>Q. {esc(q)}</b><br>A. {esc(a)}</p>" for q, a in qs)
def tail(): return (f'<p style="color:#625D51;font-size:14px">※ MBTI는 성격을 이해하는 재미있는 틀일 뿐, 사람마다 달라요. 무료 MBTI 검사(60문항·20문항)는 '
                    f'<a href="{URL}/test.html">MBTI 석사과정</a>에서 할 수 있어요. 인스타그램 @{SITE["insta"]}</p>')
def table(rows, head=("유형", "내용")):
    tr = "".join(f'<tr><td style="padding:8px 10px;border-bottom:1px solid #DCD6C6;font-weight:800;white-space:nowrap;background:{GC[group(t)]}">{t}</td><td style="padding:8px 10px;border-bottom:1px solid #DCD6C6">{bold(x)}</td></tr>' for t, x in rows)
    return f'<table style="width:100%;border-collapse:collapse;border-top:2px solid #191917;border-bottom:2px solid #191917"><tr><th style="text-align:left;padding:8px 10px;border-bottom:1.5px solid #191917">{head[0]}</th><th style="text-align:left;padding:8px 10px;border-bottom:1.5px solid #191917">{head[1]}</th></tr>{tr}</table>'

# ---- 글 종류별 ----
def p_rank(i):
    tp = R[i]; key = f"r{i+1:02d}"; rows = tp["rows"]
    title = f"{tp['title']} MBTI 순위 TOP5 (1위는 {rows[0][0]})"
    body = (f"<p>주변에 유난히 <b>{esc(tp['title'])}</b> 사람, 한 명쯤 있지 않나요? MBTI 석사과정 연구진이 16유형의 평소 반응을 모아 순위를 매겨 봤어요. 내 유형은 몇 위인지, 친구 유형은 어디쯤인지 확인해 보세요.</p>"
            + img(f"/share/rank/{key}.jpg", title)
            + "<h2>1위부터 5위까지</h2>"
            + "".join(f'<h3>{k+1}위. {t} ({esc(T[t]["nick"])})</h3><p>{bold(x)}</p>' for k, (t, x) in enumerate(rows))
            + box(f"<b>왜 이런 순위가 나올까?</b><br>상위권에 {', '.join(GN[group(t)] for t, _ in rows[:3])}이 몰린 건 우연이 아니에요. 같은 기질끼리는 에너지를 쓰는 방식이 비슷해서, 비슷한 상황에서 비슷하게 반응하는 경향이 있거든요.")
            + "<h2>내 유형이 순위에 없다면?</h2><p>나머지 11유형은 이 부분에서는 비교적 무난한 편이에요. 내 유형의 다른 모습은 16유형 연구 자료에서 볼 수 있어요.</p>"
            + cta(f"/rank/{key}.html", f"‘{tp['title']}’ 순위 원본과 다른 발표 보기", "순위·이유 발표 30편이 모여 있어요")
            + faq([("이 순위는 공식 통계인가요?", "아니요. 유형별 대표적인 성향을 바탕으로 재미있게 정리한 순위예요."), (f"{rows[0][0]}인데 저는 안 그래요.", "MBTI는 경향일 뿐이에요. 같은 유형이라도 환경과 경험에 따라 충분히 다를 수 있어요.")]) + tail())
    return dict(kind="순위", title=title, tags=["MBTI", "MBTI순위", tp["title"].replace(" ", ""), rows[0][0], "MBTI유형", "MBTI공감", "MBTI석사과정"], body=body, src=f"/rank/{key}.html")

def p_why(i):
    tp = W[i]; key = f"w{i+1:02d}"; rows = tp["rows"]; pk = tp.get("pick", "")
    title = f"MBTI별 {tp['title']} 16유형 총정리"
    groups = "".join(f"<h3>{GN[g]} ({g})</h3><p>" + " ".join(f"<b>{t}</b>은(는) {esc(rows[t])}." for t in TYPES if group(t) == g) + "</p>" for g in ("NT", "NF", "SJ", "SP"))
    body = (f"<p>같은 상황인데도 사람마다 이유가 제각각이에요. 오늘은 <b>MBTI별 {esc(tp['title'])}</b>를 16유형 모두 정리했어요. 공감 가는 유형에 친구를 태그해 보세요.</p>"
            + img(f"/share/rank/{key}.jpg", title)
            + "<h2>16유형 한눈에 보기</h2>" + table([(t, rows[t]) for t in TYPES], ("유형", "이유"))
            + "<h2>기질별로 묶어 보면</h2>" + groups
            + (box(f"<b>연구진 픽: {pk}</b><br>{esc(rows[pk])} — 이 유형의 이유가 제일 공감된다는 반응이 많았어요.") if pk else "")
            + cta(f"/rank/{key}.html", f"‘{tp['title']}’ 발표 원본 보기") + faq([("내 유형을 모르면요?", "MBTI 석사과정 빠른 검사(20문항, 약 3분)로 바로 확인할 수 있어요.")]) + tail())
    return dict(kind="이유", title=title, tags=["MBTI", "MBTI별", tp["title"].replace(" ", ""), "MBTI유형", "MBTI공감", "16유형", "MBTI석사과정"], body=body, src=f"/rank/{key}.html")

def p_life(i):
    tp = L[i]; base = f"/share/life/{tp['id']}"; lab = tp.get("labels", ["특징", "방법"])
    title = f"{tp['title']} {tp['title2']} | 기질별 정리"
    why = "".join(f"<li><b>{bold(a)}</b> — {esc(b)}</li>" for a, b in tp["why"]["points"])
    grp = "".join(f'<h3>{GN[g]} ({g}): {bold(tp["groups"][g]["head"])}</h3>' + table([(t, f"**{a}** · {plainb(b)}") for t, a, b in tp["groups"][g]["rows"]], ("유형", f"{lab[0]} · {lab[1]}")) for g in ("NT", "NF", "SJ", "SP"))
    body = (f"<p>{esc(tp['sub'])}. 이번 글에서는 <b>{esc(tp['title'])} {esc(tp['title2'])}</b>를 MBTI 네 기질로 나눠 실제로 써먹을 수 있게 정리했어요.</p>"
            + img(f"{base}/1.jpg", title)
            + f"<h2>왜 그럴까? {bold(tp['why']['head'])}</h2><ul>{why}</ul>" + "<h2>기질별 정리</h2>" + grp
            + box(f"<b>{bold(tp['check']['head'])}</b><ul>" + "".join(f"<li>{bold(x)}</li>" for x in tp["check"]["items"]) + "</ul>", "#E9FBF2")
            + cta(f"/notes/life-{tp['id']}.html", "카드뉴스 8장 전체 보기", "MBTI 학술지 '생활 연구'") + tail())
    return dict(kind="생활 연구", title=title, tags=["MBTI", "MBTI생활", tp["title"].replace(" ", ""), "MBTI유형", "성격유형", "MBTI석사과정"], body=body, src=f"/notes/life-{tp['id']}.html")

def p_pair(i):
    tp = PR[i]; a, b = tp["a"], tp["b"]; st = tp.get("stages", []); cut = [0, 3, 7, 10, 13, 16]
    title = f"{tp['title']} ({a}·{b} 궁합 관찰 기록)"
    secs = "".join(f"<h3>{k+1}단계 · {esc(n)}</h3><ul>" + "".join(f"<li>{esc(x)} <b>{esc(y)}</b> <span style='color:#625D51'>{esc(z)}</span></li>" for x, y, z in tp["items"][cut[k]:cut[k+1]]) + "</ul>" for k, n in enumerate(st))
    body = (f"<p><b>{a}</b>({esc(T[a]['nick'])})와 <b>{b}</b>({esc(T[b]['nick'])}). 처음엔 안 맞아 보이던 두 유형이 어떻게 가까워지는지, 실제로 있을 법한 장면 16개로 따라가 봤어요. {esc(tp['caption_head'])}.</p>"
            + img(f"/share/pair/{tp['id']}/1.jpg", title)
            + box("단계: " + " → ".join(esc(x) for x in st), "#FFE1EA") + secs
            + f"<h2>{a} × {b} 궁합 점수는?</h2><p>두 유형의 궁합 점수, 싸움 TOP3, 하면 좋은 말은 사이트에서 무료로 볼 수 있어요.</p>"
            + cta(f"/match.html#{a}-{b}", f"{a} × {b} 궁합 연구 보기") + tail())
    return dict(kind="궁합", title=title, tags=["MBTI", "MBTI궁합", a, b, f"{a}{b}", "MBTI연애", "MBTI석사과정"], body=body, src=f"/match.html#{a}-{b}")

def p_type(i):
    t = TYPES[i]; d = T[t]; g = group(t)
    title = f"{t} 특징 총정리: {d['nick']}의 성격·연애·궁합·직업"
    body = (f"<p><b>{t} {esc(d['nick'])}</b>. {esc(dot(d['one']))} 오늘은 {t}의 성격부터 연애, 잘 맞는 궁합, 어울리는 직업까지 한 번에 정리했어요.</p>"
            + img(f"/og/{t}.png", title)
            + f"<h2>{t}는 어떤 사람?</h2><p>{bold(d['summary'])}</p>"
            + "<h2>강점과 한계</h2>" + box("<b>강점</b><ul>" + "".join(f"<li>{esc(x)}</li>" for x in d["strengths"]) + "</ul><b>한계</b><ul>" + "".join(f"<li>{esc(x)}</li>" for x in d["weaknesses"]) + "</ul>", "#FFFEF9")
            + f"<h2>{t}의 연애</h2><p>{bold(d['love'])}</p>"
            + f"<h2>{t}와 잘 맞는 유형</h2><p>" + ", ".join(f"<b>{u}</b>({esc(T[u]['nick'])})" for u in d["best"]) + "</p>"
            + f"<h2>{t}에게 어울리는 직업</h2><p>" + " · ".join(esc(j) for j in d["jobs"]) + "</p>"
            + cta(f"/types/{t}.html", f"{t} 연구 자료 전체 보기", "능력치 그래프·하루 에너지 그래프·궁합 별자리까지") + tail())
    return dict(kind="16유형", title=title, tags=["MBTI", t, f"{t}특징", f"{t}연애", f"{t}궁합", GN[g], "MBTI석사과정"], body=body, src=f"/types/{t}.html")

KINDS = [(p_rank, len(R)), (p_type, len(TYPES)), (p_why, len(W)), (p_pair, len(PR)), (p_life, len(L))]

def schedule(n=66):
    """월·수·금 차례대로 종류를 돌아가며. 각 종류 안에서는 순서대로, 다 쓴 종류는 건너뜀"""
    used = [0] * len(KINDS); out = []; d = START; k = 0
    while len(out) < n and any(u < c for u, (_, c) in zip(used, KINDS)):
        if d.weekday() in DAYS:
            while used[k % len(KINDS)] >= KINDS[k % len(KINDS)][1]: k += 1
            f, _ = KINDS[k % len(KINDS)]; p = f(used[k % len(KINDS)]); used[k % len(KINDS)] += 1; k += 1
            p["date"] = d; p["id"] = f"{d.isoformat()}"; out.append(p)
        d += timedelta(days=1)
    return out

KIT_CSS = """<style>.kit{max-width:820px}.kit .row{display:flex;gap:8px;align-items:center;margin:8px 0}.kit .row input{flex:1;font:inherit;padding:8px 10px;border:1.5px solid var(--ink);border-radius:4px;background:var(--paper);color:var(--ink)}
.kit textarea{width:100%;height:160px;font:12px/1.4 monospace;border:1.5px solid var(--ink);border-radius:4px;padding:8px;background:var(--paper);color:var(--ink)}
.kit .prev{background:#fff;color:#191917;border:1.5px solid var(--ink);border-radius:6px;padding:18px 22px;margin-top:14px}.kit table.q{width:100%;border-collapse:collapse}.kit table.q td{padding:8px 6px;border-bottom:1px solid var(--line);font-size:14px}
.kit tr.past td{opacity:.55}.kit tr.today td{background:var(--hl-y)}.kit .done{color:#1F9D6B;font-weight:800}</style>"""

def post_page(p):
    tags = ", ".join(p["tags"])
    body = f'''<body><main class="wrap kit">{KIT_CSS}
  <div class="eyebrow" style="margin-top:30px"><a href="/blogkit/">티스토리 올릴 글</a> · {p["date"].isoformat()} · {p["kind"]}</div>
  <h1 style="font-size:24px;margin:6px 0 14px">{esc(p["title"])}</h1>
  <ol class="small muted"><li>티스토리 글쓰기 → 오른쪽 위 '기본모드'를 <b>HTML</b>로 바꾸기</li><li>제목 복사·붙여넣기 → 본문 HTML 복사·붙여넣기</li><li>카테고리 '{p["kind"]}' · 태그 붙여넣기 → 공개 발행</li><li>발행한 글 주소를 아래 '올림 표시'에 붙여 두기</li></ol>
  <div class="row"><b style="width:56px">제목</b><input id="kt" value="{esc(p["title"])}" readonly><button class="btn sm" data-c="kt">복사</button></div>
  <div class="row"><b style="width:56px">태그</b><input id="kg" value="{esc(tags)}" readonly><button class="btn sm" data-c="kg">복사</button></div>
  <div class="row"><b style="width:56px">본문</b><span class="muted small">HTML 모드에 붙여넣기</span><button class="btn sm" data-c="kb">본문 HTML 복사</button></div>
  <textarea id="kb" readonly>{esc(p["body"])}</textarea>
  <div class="row"><b style="width:56px">올림</b><input id="ku" placeholder="발행한 티스토리 글 주소"><button class="btn sm ghost" id="kdone">올림 표시</button></div>
  <p class="caption" style="margin-top:20px">미리 보기</p><div class="prev">{p["body"]}</div>
</main>'''
    script = """<script>document.querySelectorAll('[data-c]').forEach(b=>b.onclick=async()=>{const el=document.getElementById(b.dataset.c);try{await navigator.clipboard.writeText(el.value);b.textContent='복사됨';}catch(e){el.select();document.execCommand('copy');b.textContent='복사됨';}});
const K='blogkit_done',id=location.pathname.split('/').pop().replace('.html','');let D={};try{D=JSON.parse(localStorage.getItem(K)||'{}')}catch(e){}
const u=document.getElementById('ku');if(D[id])u.value=D[id];document.getElementById('kdone').onclick=()=>{D[id]=u.value||'올림';try{localStorage.setItem(K,JSON.stringify(D))}catch(e){};document.getElementById('kdone').textContent='표시됨';};</script>"""
    return page(f'[티스토리 준비] {p["title"]}', p["title"], f'blogkit/{p["id"]}.html', body.replace("<body>", '<body>', 1), script).replace("<head>", '<head>\n<meta name="robots" content="noindex,nofollow">', 1)

def index_page(ps, today):
    rows = "".join(f'<tr class="{"today" if p["date"]==today else "past" if p["date"]<today else ""}" data-id="{p["id"]}"><td>{p["date"].isoformat()} ({"월화수목금토일"[p["date"].weekday()]})</td><td>{p["kind"]}</td><td><a href="/blogkit/{p["id"]}.html">{esc(p["title"])}</a></td><td class="st"></td></tr>' for p in ps)
    body = f'''<body><main class="wrap kit">{KIT_CSS}
  <div class="eyebrow" style="margin-top:30px">관리용 · 검색 제외</div><h1 style="margin:4px 0 8px">티스토리 올릴 글</h1>
  <p class="muted">월·수·금 한 편씩. 노란 줄이 오늘 글, 흐린 줄은 지난 글(못 올렸으면 순서대로 올리면 돼요). 글을 누르면 제목·태그·본문 복사 버튼이 나와요.</p>
  <table class="q">{rows}</table></main>'''
    script = """<script>let D={};try{D=JSON.parse(localStorage.getItem('blogkit_done')||'{}')}catch(e){}document.querySelectorAll('tr[data-id]').forEach(r=>{if(D[r.dataset.id])r.querySelector('.st').innerHTML='<span class=done>올림</span>';});
const t=document.querySelector('tr.today');if(t)t.scrollIntoView({block:'center'});</script>"""
    return page("티스토리 올릴 글", "관리용", "blogkit/index.html", body, script).replace("<head>", '<head>\n<meta name="robots" content="noindex,nofollow">', 1)

def run(today=None):
    from datetime import datetime, timezone
    today = today or (datetime.now(timezone.utc) + timedelta(hours=9)).date()
    ps = schedule()
    for p in ps: write(f'blogkit/{p["id"]}.html', post_page(p))
    write("blogkit/index.html", index_page(ps, today))
    return ps

if __name__ == "__main__":
    ps = run(); print(len(ps), "편", ps[0]["date"], "~", ps[-1]["date"]); print({k: sum(1 for p in ps if p["kind"] == k) for k in {p["kind"] for p in ps}})
