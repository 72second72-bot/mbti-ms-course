"""연구 노트 (블로그): 인스타에 올린 콘텐츠를 사이트 글로 모아 보기 (2026-11-11 운영자 요청)
- 오늘의 세미나: today/날짜.html (이미 있는 페이지로 연결)
- 순위·이유 발표: rank/r01~w15.html (이미 있는 페이지, 처음 올라간 날 기준)
- 생활 연구: notes/life-{id}.html 새로 만듦 (그림 8장 + 글)
- 궁합 관찰 기록: notes/pair-{id}.html 새로 만듦 (그림 5장 + 16장면 글)
올라간 날(게시 일정 계산)이 오늘 이전인 것만 목록에 넣음. 목록 notes/index.html(?s=종류 로 거르기)
python tools/build_notes.py  (daily.yml이 매일 00시에 실행)"""
import os, sys, re, json, glob
from datetime import date, datetime, timedelta, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

TODAY = (datetime.now(timezone.utc) + timedelta(hours=9)).date()
WEEK = "월화수목금토일"
SER = {"seminar": ("오늘의 세미나", "y"), "rank": ("순위·이유 발표", "p"), "life": ("생활 연구", "m"), "pair": ("궁합 관찰 기록", "b")}
GN = {"NT": "분석가형", "NF": "외교관형", "SJ": "관리자형", "SP": "탐험가형"}
def bq(s): return re.sub(r'"([^"]+)"', r'<b>"\1"</b>', esc(s))
def bb(s): return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(s))

def slots(start, days, until):
    d = start
    while d <= until:
        if d.weekday() in days: yield d
        d += timedelta(days=1)

def posts():
    out = []
    # 오늘의 세미나
    for f in sorted(glob.glob(os.path.join(ROOT, "today", "20??-??-??.html"))):
        d = date.fromisoformat(os.path.basename(f)[:10])
        if d > TODAY: continue
        h = open(f, encoding="utf-8").read(); t = re.search(r"<title>(.*?) - 오늘의 MBTI", h); t = t.group(1) if t else "오늘의 세미나"
        m = re.search(r'<p class="muted">(.*?)</p>', h)
        out.append(dict(s="seminar", d=d, t=t, u=f"/today/{d.isoformat()}.html", img=None, desc=re.sub("<.*?>", "", m.group(1)) if m else ""))
    # 순위·이유 (저녁 카드가 처음 올라간 날)
    import rank_card
    seen = {}; start = date.fromisoformat(SITE.get("rank_start", "2026-10-12"))
    for n in range((TODAY - start).days + 1):
        k, i, tp = rank_card.pick(n); key = f"{k}{i + 1:02d}"
        if key not in seen: seen[key] = (start + timedelta(days=n), k, tp)
    for key, (d, k, tp) in seen.items():
        t = f"{tp['title']} MBTI 순위 TOP5" if k == "r" else f"MBTI별 {tp['title']}"
        out.append(dict(s="rank", d=d, t=t, u=f"/rank/{key}.html", img=f"/share/rank/{key}.jpg", desc="16유형 연구진 발표" if k == "w" else "학회 발표 · 표본 16유형"))
    # 생활 연구 (화·금, 2026-10-20부터)
    L = load("life_topics")
    for n, d in enumerate(slots(date(2026, 10, 20), (1, 4), TODAY)):
        tp = L[n % len(L)]
        if any(p["u"] == f"/notes/life-{tp['id']}.html" for p in out): continue
        out.append(dict(s="life", d=d, t=f"{tp['title']} {tp['title2']}", u=f"/notes/life-{tp['id']}.html", img=f"/share/life/{tp['id']}/1.jpg", desc=tp["sub"], tp=tp))
    # 궁합 관찰 기록 (수·일, 2026-11-15부터)
    P = load("pair_topics")
    for n, d in enumerate(slots(date(2026, 11, 15), (2, 6), TODAY)):
        tp = P[n % len(P)]
        if any(p["u"] == f"/notes/pair-{tp['id']}.html" for p in out): continue
        out.append(dict(s="pair", d=d, t=tp["title"], u=f"/notes/pair-{tp['id']}.html", img=f"/share/pair/{tp['id']}/1.jpg", desc=tp["caption_head"], tp=tp))
    return sorted(out, key=lambda p: (p["d"], p["s"]), reverse=True)

def dstr(d): return f"{d.year}.{d.month}.{d.day} ({WEEK[d.weekday()]})"

def cta():
    return '''<div class="share" style="margin-top:22px"><a class="btn sm" href="/test.html">내 유형 검사하기</a><a class="btn sm ghost" href="/match.html">궁합 보기</a><a class="btn sm ghost" href="/notes/">학술지 목록</a></div>'''

def gallery(base, n, alt):
    return '<div class="ngal">' + "".join(f'<img src="{base}/{i}.jpg" alt="{esc(alt)} {i}/{n}" loading="{"eager" if i == 1 else "lazy"}">' for i in range(1, n + 1)) + "</div>"

def life_page(p):
    tp = p["tp"]; base = f"/share/life/{tp['id']}"; lab = tp.get("labels", ["새는 곳", "막는 법"])
    why = "".join(f"<li><b>{bb(a)}</b><br>{esc(b)}</li>" for a, b in tp["why"]["points"])
    grp = "".join(f'''<h2><span class="n hl-{ {"NT":"v","NF":"m","SJ":"b","SP":"o"}[g] }">{g}</span>{GN[g]}: {bb(tp["groups"][g]["head"])}</h2>
      <table class="tbl"><tr><th>유형</th><th>{lab[0]} · {lab[1]}</th></tr>{"".join(f'<tr class="g-{g}"><td class="ty">{t}</td><td><b>{esc(a)}</b><span>{bb(b)}</span></td></tr>' for t, a, b in tp["groups"][g]["rows"])}</table>
      <p class="small">{bb(tp["groups"][g].get("tip", ""))}</p>''' for g in ("NT", "NF", "SJ", "SP"))
    chk = "".join(f"<li>{bb(x)}</li>" for x in tp["check"]["items"])
    body = f'''<body><main class="wrap note" style="max-width:720px">
  <div class="eyebrow" style="margin-top:30px"><a href="/notes/?s=life">생활 연구</a> · {dstr(p["d"])}</div>
  <h1 style="margin:6px 0 8px">{esc(p["t"])}</h1><p class="muted">{esc(tp["sub"])}</p>
  {gallery(base, 8, p["t"])}
  <h2><span class="n hl-y">왜</span>{bb(tp["why"]["head"])}</h2><ol class="refs">{why}</ol>
  {grp}
  <h2><span class="n hl-p">할 일</span>{bb(tp["check"]["head"])}</h2><ul class="dots">{chk}</ul>
  <p class="muted small">* 경향일 뿐, 개인차가 커요. 인스타그램 @{SITE["insta"]}에 먼저 올라간 글이에요.</p>{cta()}
</main>'''
    return page(f'{p["t"]} | {SITE["name"]} 학술지', f'{p["t"]}: {tp["sub"]}', f'notes/life-{tp["id"]}.html', body, og_image=f'og/life/{tp["id"]}.png')

def pair_page(p):
    tp = p["tp"]; base = f"/share/pair/{tp['id']}"
    li = lambda it, st: f'<ol class="refs pairlist" start="{st}">' + "".join(f'<li><b>{esc(a)}</b><br>{bq(b)}<br><span class="muted">{esc(c)}</span></li>' for a, b, c in it) + "</ol>"
    if tp.get("stages"):   # 단계형 (2026-11-11): 3·4·3·3·3장면씩
        cut = [0, 3, 7, 10, 13, 16]
        items = "".join(f'<h3>{k + 1}단계 · {esc(sn)}</h3>' + li(tp["items"][cut[k]:cut[k + 1]], cut[k] + 1) for k, sn in enumerate(tp["stages"]))
    else: items = li(tp["items"], 1)
    body = f'''<body><main class="wrap note" style="max-width:720px">
  <div class="eyebrow" style="margin-top:30px"><a href="/notes/?s=pair">궁합 관찰 기록</a> · {dstr(p["d"])}</div>
  <h1 style="margin:6px 0 8px">{esc(p["t"])}</h1><p class="muted">{esc(tp["caption_head"])}</p>
  {gallery(base, 5, p["t"])}
  <h2><span class="n hl-b">16</span>현장 관찰 16건{" · " + " → ".join(tp["stages"]) if tp.get("stages") else ""}</h2>{items}
  <p class="small">두 유형 궁합 점수와 싸움 TOP3는 <a href="/match.html#{tp["a"]}-{tp["b"]}">{tp["a"]} × {tp["b"]} 궁합</a>에서 볼 수 있어요.</p>
  <p class="muted small">* 경향일 뿐, 사람마다 달라요. 인스타그램 @{SITE["insta"]}에 먼저 올라간 글이에요.</p>{cta()}
</main>'''
    return page(f'{p["t"]} | {SITE["name"]} 학술지', f'{p["t"]}: {tp["caption_head"]}', f'notes/pair-{tp["id"]}.html', body, og_image=f'og/pair/{tp["id"]}.png')

def index_page(ps):
    chips = '<a class="nchip on" data-s="">전체 <small>' + str(len(ps)) + '</small></a>' + "".join(f'<a class="nchip" data-s="{k}">{v[0]} <small>{sum(1 for p in ps if p["s"] == k)}</small></a>' for k, v in SER.items())
    cards = "".join(f'''<a class="ncard" data-s="{p["s"]}" href="{p["u"]}">{f'<img src="{p["img"]}" alt="" loading="lazy">' if p["img"] else f'<div class="nph sem hl-{"ypmbvo"[p["d"].toordinal()%6]}"><span class="k">오늘의 세미나</span><span class="bar"></span><span class="tt">{esc(p["t"])}</span><span class="dt">{p["d"].month}.{p["d"].day}</span></div>'}
      <div><span class="nser hl-{SER[p["s"]][1]}">{SER[p["s"]][0]}</span><b>{esc(p["t"])}</b><small>{esc(p["desc"])}</small><time>{dstr(p["d"])}</time></div></a>''' for p in ps)
    body = f'''<body><main class="wrap" style="max-width:820px">
  <div class="eyebrow" style="margin-top:34px">MBTI 석사과정 · 학술지 편집실</div>
  <h1 style="margin:4px 0 6px">MBTI <mark class="c hl-y">학술지</mark></h1>
  <p class="muted">인스타그램 @{SITE["insta"]}에 올린 세미나·발표·생활 연구·관찰 기록을 글로 모았어요.</p>
  <nav class="nchips" id="nchips">{chips}</nav>
  <div class="nlist" id="nlist">{cards}</div>
</main>'''
    script = '''<script>
(()=>{const q=new URLSearchParams(location.search).get("s")||"";const set=s=>{document.querySelectorAll("#nchips .nchip").forEach(c=>c.classList.toggle("on",c.dataset.s===s));document.querySelectorAll("#nlist .ncard").forEach(c=>c.hidden=!!s&&c.dataset.s!==s);document.querySelectorAll(".subnav a").forEach(a=>{const m=(a.getAttribute("href").split("?s=")[1]||"");a.toggleAttribute("aria-current",m===s);if(m===s)a.setAttribute("aria-current","page");});};
document.querySelectorAll("#nchips .nchip").forEach(c=>c.onclick=e=>{e.preventDefault();const s=c.dataset.s;history.replaceState(null,"",s?"?s="+s:location.pathname);document.startViewTransition&&!matchMedia("(prefers-reduced-motion: reduce)").matches?document.startViewTransition(()=>set(s)):set(s);});set(q);document.addEventListener("DOMContentLoaded",()=>set(q));})();
</script>'''
    return page(f'MBTI 학술지 - 세미나·순위 발표·생활 연구·궁합 관찰 기록 | {SITE["name"]}', "MBTI 석사과정 인스타그램에 올린 오늘의 세미나, 순위·이유 발표, 생활 연구, 궁합 관찰 기록을 글로 모아 봤어요.", "notes/index.html", body, script)

def run():
    ps = posts()
    for p in ps:
        if p["s"] == "life": write(p["u"].lstrip("/"), life_page(p))
        if p["s"] == "pair": write(p["u"].lstrip("/"), pair_page(p))
    write("notes/index.html", index_page(ps))
    return ps

if __name__ == "__main__":
    ps = run(); print(len(ps), "편:", {k: sum(1 for p in ps if p["s"] == k) for k in SER})
