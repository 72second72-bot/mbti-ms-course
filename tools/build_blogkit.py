# -*- coding: utf-8 -*-
"""티스토리 홍보 글 준비 (2026-11-12 운영자 요청 '티스토리 블로그 만들어서 지속적으로 홍보'). 블로그: https://mbti-ms.tistory.com
티스토리는 글 올리기 API가 없어서(2024 종료) 이 스크립트가 '붙여넣기만 하면 되는 글'을 만들고,
운영자 PC 크롬에 연결된 Claude 세션이 /blogkit/ 페이지를 열어 글을 티스토리에 '예약 발행'으로 걸어 둔다(12편씩 묶음).

  python tools/build_blogkit.py   → blogkit/index.html(올릴 순서·날짜) + blogkit/{id}.html(제목·태그·HTML 본문 복사 버튼)
글 종류 5가지(순서대로 섞어 월·수·금 1편씩): 순위(rank 15) · 16유형(16) · 이유(why 15) · 궁합 단계(pair 11) · 생활 연구(life 9)
같은 주제(theme)가 6칸 안에 겹치지 않게 종류 안에서 순서를 당겨 씀.
사이트 글을 그대로 옮기지 않고(중복 문서 피하기) 요약 + 블로그용 해석·FAQ를 붙이고 전체는 사이트로. noindex·robots 제외.
2026-11-13 1차분 12편 다중 점검(77건) 반영: 순위 '왜' 상자를 데이터로 계산, style 따옴표, 을/를, 지어낸 반응 문구 삭제, 태그 명사화, 16유형·궁합 글 새 내용, 어두운 스킨 대비 글자색.
"""
import os, sys, re, json
from datetime import date, timedelta
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import viz

START = date(2026, 11, 16)          # 첫 글: 월요일
DAYS = (0, 2, 4)                    # 월·수·금
URL = SITE["url"]
T = load("types"); TP = load("types_plus"); R = load("rank_topics"); W = load("why_topics"); L = load("life_topics"); PR = load("pair_topics")
MP = load("match_plus")["groups"]; MG = load("match")["grade"]
GN = {"NT": "분석가형", "NF": "외교관형", "SJ": "관리자형", "SP": "탐험가형"}
GC = {"NT": "#D3C2FF", "NF": "#A6E8CC", "SJ": "#AFD6FF", "SP": "#FFCB94"}
LN = {"E": "외향형", "I": "내향형", "S": "감각형", "N": "직관형", "T": "사고형", "F": "감정형", "J": "판단형", "P": "인식형"}
LTRAIT = {"E": "사람들 속에서 에너지를 얻는", "I": "혼자 있는 시간에 에너지를 채우는", "S": "눈앞의 사실부터 챙기는", "N": "의미와 가능성을 먼저 보는",
          "T": "논리로 판단하는", "F": "사람의 마음을 먼저 살피는", "J": "정해 둔 계획대로 움직이는", "P": "그때그때 흐름에 맞춰 움직이는"}
REL = {"lover": "연인", "friend": "친구", "coworker": "직장 동료"}
BASE_TAGS = ["MBTI", "MBTI검사", "MBTI석사과정"]
QUICK = f'<a href="{URL}/test.html?quick=1">빠른 검사(20문항, 약 3분)</a>'

plainb = lambda s: re.sub(r"\*\*|__", "", s)
bold = lambda s: re.sub(r"__(.+?)__", r"<u>\1</u>", re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(s)))
dot = lambda s: s if s.rstrip()[-1:] in ".!?~" else s + "."
def has_jong(w):
    w = re.sub(r"<[^>]+>", "", w); w = re.sub(r"[\s)\]”’\"'.]+$", "", w); c = w[-1:]
    if not c: return False
    if "가" <= c <= "힣": return (ord(c) - 0xAC00) % 28 != 0
    return c.upper() in "LMNR136780"            # 영문·숫자 끝: 엘·엠·엔·알, 일·삼·육·칠·팔·영
eul = lambda w: "을" if has_jong(w) else "를"
wa = lambda w: "과" if has_jong(w) else "와"
ye = lambda w: "이에요" if has_jong(w) else "예요"
KNUM = {4: "넷", 5: "다섯"}
def sents(s, n): return " ".join(re.split(r"(?<=[.!?])\s+", s.strip())[:n])
def uniq(xs): return list(dict.fromkeys(xs))

# ---- 티스토리 본문 공통 조각: 인라인 스타일(스킨이 달라도 모양 유지), 밝은 배경엔 글자색도 고정(어두운 스킨 대비) ----
INK = "#191917"
def box(html, bg="#FFF8D6"): return f'<div style="background:{bg};color:{INK};border:1.5px solid {INK};border-radius:6px;padding:16px 18px;margin:18px 0">{html}</div>'
def img(src, alt): return f'<p style="text-align:center"><img src="{URL}{src}" alt="{esc(alt)}" style="max-width:100%;border:1px solid #ddd"></p>'
def cta(path, text, sub=""):
    subp = f'<p style="margin:0 0 12px;color:#625D51">{esc(sub)}</p>' if sub else ""
    return (f'<div style="border:2px solid {INK};border-radius:6px;padding:18px;margin:26px 0;text-align:center;background:#FFFEF9;color:{INK}">'
            f'<p style="margin:0 0 6px;font-weight:700">{esc(text)}</p>{subp}'
            f'<p style="margin:0"><a href="{URL}{path}" style="display:inline-block;background:{INK};color:#fff;padding:10px 20px;border-radius:6px;text-decoration:none;font-weight:700">MBTI 석사과정에서 보기 →</a></p></div>')
def faq(qs):
    """qs: [(질문 글자, 답 HTML)] — 답은 부르는 쪽에서 esc/링크 처리"""
    return "<h2>자주 묻는 질문</h2>" + "".join(f"<p><b>Q. {esc(q)}</b><br>A. {a}</p>" for q, a in qs)
def tail(): return (f'<p style="opacity:.75;font-size:14px">※ MBTI는 성격을 이해하는 재미있는 틀일 뿐, 사람마다 달라요. 무료 MBTI 검사는 '
                    f'<a href="{URL}/test.html">MBTI 석사과정</a>에서 할 수 있어요(정규 60문항 · {QUICK}). 인스타그램 @{SITE["insta"]}</p>')
def table(rows, head=("유형", "내용")):
    tr = "".join(f'<tr><td style="padding:8px 10px;border-bottom:1px solid #DCD6C6;font-weight:800;white-space:nowrap;background:{GC[group(t)]}">{t}</td><td style="padding:8px 10px;border-bottom:1px solid #DCD6C6">{bold(x)}</td></tr>' for t, x in rows)
    return (f'<table style="width:100%;border-collapse:collapse;background:#fff;color:{INK};border-top:2px solid {INK};border-bottom:2px solid {INK}">'
            f'<tr><th style="text-align:left;padding:8px 10px;border-bottom:1.5px solid {INK}">{head[0]}</th><th style="text-align:left;padding:8px 10px;border-bottom:1.5px solid {INK}">{head[1]}</th></tr>{tr}</table>')
def nick(t): return f"{t}({esc(T[t]['nick'])})"
def tlink(t): return f'<a href="{URL}/types/{t}.html">{t}</a>'
QFAQ = ("내 유형을 모르면 어떻게 하나요?", f"MBTI 석사과정의 {QUICK}으로 바로 확인할 수 있어요. 더 정확하게 보고 싶다면 60문항 정규 시험도 있어요.")

# ---- 순위 ----
def rank_pattern(rows):
    """TOP5에 실제로 많이 겹치는 글자·기질로 '왜 이런 순위?' 문장을 만듦(지어내지 않음)"""
    ts = [t for t, _ in rows]; n = len(ts); out = []
    for pos in range(4):
        c = Counter(t[pos] for t in ts); l, k = c.most_common(1)[0]
        if k >= n - 1: out.append((k, l))
    out.sort(key=lambda x: -x[0])
    if out:
        (k1, l1), rest = out[0], out[1:2]
        head = (f"TOP5가 모두 {LN[l1]}({l1})" if k1 == n else f"TOP5 다섯 중 {KNUM[k1]}이 {LN[l1]}({l1})")
        if rest:
            k2, l2 = rest[0]; head += "이고, " + ("모두 " if k2 == n else (f"{KNUM[k2]}이 " if k1 != n else f"다섯 중 {KNUM[k2]}이 ")) + f"{LN[l2]}({l2})"
        why = "과 ".join(f"{LTRAIT[l]} 성향" for _, l in out[:2])
        return f"{head}이에요. {why}이 이 주제에서 드러나는 셈이에요."
    g, k = Counter(group(t) for t in ts).most_common(1)[0]
    if k >= 3: return f"TOP5 중 {k}자리를 {GN[g]}({g})이 차지했어요. 같은 기질끼리는 비슷한 상황에서 비슷하게 반응하는 경향이 있거든요."
    return "TOP5에 여러 기질이 고루 섞여 있어요. 이 주제는 기질보다 각자의 생활 습관 차이가 더 크게 작용하는 편이에요."

RANK_INTRO = ["{tt} 사람 하면 떠오르는 얼굴, 한 명쯤 있죠? MBTI 석사과정 연구진이 16유형의 성향을 바탕으로 순위를 매겨 봤어요. 내 유형과 친구 유형이 몇 위인지 확인해 보세요.",
              "‘{tt}’ 유형은 누굴까요? 16유형의 성향을 하나씩 비교해 TOP5를 골라 봤어요. 순위마다 이유도 같이 적었어요.",
              "오늘의 연구 주제는 ‘{tt}’ MBTI예요. 1위부터 5위까지, 왜 그런지 이유와 함께 정리했어요."]
def p_rank(i):
    tp = R[i]; key = f"r{i+1:02d}"; rows = tp["rows"]
    title = f"{tp['title']} MBTI 순위 TOP5 (1위는 {rows[0][0]})"
    body = (f"<p>{esc(RANK_INTRO[i % 3].format(tt=tp['title']))}</p>"
            + img(f"/og/rank/{key}.png?v=3", title)
            + "<h2>1위부터 5위까지</h2>"
            + "".join(f'<h3>{k+1}위. {nick(t)}</h3><p>{bold(x)}</p>' for k, (t, x) in enumerate(rows))
            + box(f"<b>왜 이런 순위가 나올까?</b><br>{esc(rank_pattern(rows))}")
            + f"<h2>순위에 없는 유형은?</h2><p>순위 밖 11유형은 이 주제에서 상대적으로 덜 두드러질 뿐, 정도의 차이예요. 내 유형의 다른 모습은 <a href=\"{URL}/types/\">16유형 학위논문</a>에서 볼 수 있어요.</p>"
            + cta(f"/rank/{key}.html", f"‘{tp['title']}’ 순위 원본과 다른 발표 보기", "순위·이유 발표 30편이 모여 있어요")
            + faq([("이 순위는 공식 통계인가요?", "아니요. 유형별 대표적인 성향을 바탕으로 재미있게 정리한 순위예요."),
                   (f"{rows[0][0]}인데 저는 안 그래요.", "MBTI는 경향일 뿐이에요. 같은 유형이라도 환경과 경험에 따라 충분히 다를 수 있어요."), QFAQ]) + tail())
    return dict(kind="순위", title=title, theme=tp.get("theme", ""), tags=uniq(BASE_TAGS + ["MBTI순위"] + tp.get("tags", []) + [rows[0][0], "MBTI유형"]), body=body, src=f"/rank/{key}.html")

# ---- 이유 ----
WHY_INTRO = ["같은 상황에서도 16유형의 반응은 제각각이에요. 오늘은 <b>MBTI별 {tt}</b>{j} 16유형 모두 모아 봤어요.",
             "<b>MBTI별 {tt}</b>, 내 유형은 어떤 답일까요? 16유형의 답을 한 표에 정리했어요.",
             "오늘의 연구 주제는 <b>MBTI별 {tt}</b>{y}. 16유형의 답을 비교하면 내 친구가 왜 그랬는지 조금 보여요."]
def p_why(i):
    tp = W[i]; key = f"w{i+1:02d}"; rows = tp["rows"]; pk = tp.get("pick", "")
    title = f"MBTI별 {tp['title']} 16유형 총정리"
    intro = WHY_INTRO[i % 3].format(tt=esc(tp["title"]), j=eul(tp["title"]), y=ye(tp["title"]))
    body = (f"<p>{intro} 공감 가는 답이 있으면 댓글로 내 유형을 남겨 주세요.</p>"
            + img(f"/og/rank/{key}.png?v=3", title)
            + "<h2>16유형 한눈에 보기</h2>" + table([(t, rows[t]) for t in TYPES], ("유형", "답"))
            + (box(f"<b>연구진 픽: {pk}</b><br>‘{esc(rows[pk])}’ — 원본 카드에서 빨간 칸으로 표시한, 연구진 최다 득표 답이에요. 여러분 유형의 답은 어땠나요?") if pk else "")
            + "<h2>내 유형 답이 안 맞는다면?</h2><p>MBTI는 경향이라 같은 유형도 상황마다 다르게 반응해요. 네 글자 중 한두 글자가 애매하다면 옆 유형의 답이 더 맞을 수도 있어요.</p>"
            + cta(f"/rank/{key}.html", f"‘{tp['title']}’ 발표 원본 보기", "순위·이유 발표 30편이 모여 있어요") + faq([QFAQ]) + tail())
    return dict(kind="이유", title=title, theme=tp.get("theme", ""), tags=uniq(BASE_TAGS + ["MBTI별"] + tp.get("tags", []) + ["MBTI공감", "16유형"]), body=body, src=f"/rank/{key}.html")

# ---- 생활 연구 ----
LIFE_SEP = {"persuade": ": ", "office": ": ", "study": ": ", "recharge": ": "}
def p_life(i):
    tp = L[i]; base = f"/share/life/{tp['id']}"; lab = tp.get("labels", ["새는 곳", "막는 법"])
    full = f"{tp['title']}{LIFE_SEP.get(tp['id'], ' ')}{tp['title2']}"
    title = f"{full} | 기질별 정리"
    why = "".join(f"<li>{bold(a)} — {esc(b)}</li>" for a, b in tp["why"]["points"])
    grp = "".join(f'<h3>{GN[g]} ({g}): {bold(tp["groups"][g]["head"])}</h3>'
                  + table([(t, f"**{a}** · {plainb(b)}") for t, a, b in tp["groups"][g]["rows"]], ("유형", f"{lab[0]} · {lab[1]}"))
                  + (f'<p>💡 {bold(tp["groups"][g]["tip"])}</p>' if tp["groups"][g].get("tip") else "") for g in ("NT", "NF", "SJ", "SP"))
    checks = "".join(f"<li>{bold(x.replace('오늘 화면', '이 글'))}</li>" for x in tp["check"]["items"])
    body = (f"<p>{esc(dot(tp['sub']))} 이번 글에서는 <b>{esc(full)}</b>{eul(full)} 네 기질로 나눠, 바로 써먹을 수 있게 정리했어요.</p>"
            + img(f"/og/life/{tp['id']}.png?v=3", title)
            + f"<h2>왜 그럴까? {bold(tp['why']['head'])}</h2><ul>{why}</ul>" + "<h2>기질별 정리</h2>" + grp
            + box(f"<p style=\"margin:0 0 6px\">{bold(tp['check']['head'])}</p><ul>{checks}</ul>", "#E9FBF2")
            + (f"<p>{bold(tp['end']['head'])}</p>" if tp.get("end", {}).get("head") else "")
            + cta(f"/notes/life-{tp['id']}.html", "카드뉴스 8장 전체 보기", "MBTI 학술지 '생활 연구'")
            + faq([("기질은 어떻게 나뉘나요?", "N·T는 분석가형, N·F는 외교관형, S·J는 관리자형, S·P는 탐험가형으로 묶어요. 내 유형의 가운데 두 글자를 보면 돼요."), QFAQ]) + tail())
    return dict(kind="생활 연구", title=title, theme=tp.get("theme", ""), tags=uniq(BASE_TAGS + tp.get("tags", []) + ["MBTI유형", "성격유형"]), body=body, src=f"/notes/life-{tp['id']}.html")

# ---- 궁합 단계 ----
def p_pair(i):
    tp = PR[i]; a, b = tp["a"], tp["b"]; st = tp.get("stages", []); cut = [0, 3, 7, 10, 13, 16]; rel = tp.get("rel", "lover")
    gk = "-".join(sorted([group(a), group(b)])); G = MP[gk]; s = viz.score(T, a, b)
    bucket = "95" if s >= 90 else "85" if s >= 80 else "75" if s >= 70 else "65" if s >= 60 else "55"
    gr = MG[bucket][viz._hash(a + b) % len(MG[bucket])]
    hashp = f"/match.html#{a}-{b}" + ("" if rel == "lover" else f"-{rel}")
    title = f"{tp['title']} ({a}·{b} 궁합 관찰 기록)"
    secs = "".join(f"<h3>{k+1}단계 · {esc(n)}</h3><ul>" + "".join(f"<li>{esc(x)} <b>{esc(y)}</b> <span style=\"opacity:.7\">{esc(z)}</span></li>" for x, y, z in tp["items"][cut[k]:cut[k+1]]) + "</ul>" for k, n in enumerate(st))
    body = (f"<p><b>{a}</b>({esc(T[a]['nick'])}){wa(T[a]['nick'])} <b>{b}</b>({esc(T[b]['nick'])}). 처음엔 안 맞아 보이던 두 유형이 {REL[rel]} 사이에서 어떻게 가까워지는지, 있을 법한 장면 16개로 따라가 봤어요. {esc(dot(tp['caption_head']))}</p>"
            + img(f"/og/pair/{tp['id']}.png?v=3", title)
            + box("단계: " + " → ".join(esc(x) for x in st), "#FFE1EA")
            + f"<h2>{esc(tp['title'])}</h2>" + secs
            + f"<h2>{a} × {b} 궁합 점수는 {s}점</h2>"
            + box(f"<b>{esc(gr['title'])}</b><br>{esc(gr['text'])}", "#FFFEF9")
            + f"<h3>첫인상</h3><p>{bold(G['first'])}</p><h3>잘 맞는 점</h3><p>{bold(G['good'])}</p><h3>부딪히는 점</h3><p>{bold(G['clash'])}</p>"
            + (f"<h3>{REL[rel]} 사이라면</h3><p>{bold(G['rel'][rel])}</p>" if G.get("rel", {}).get(rel) else "")
            + "<h3>자주 다투는 지점</h3><ol>" + "".join(f"<li>{esc(x)}</li>" for x in G["fights"]) + "</ol>"
            + "<h3>이럴 때 이런 말</h3><ul>" + "".join(f"<li>“{esc(x)}”</li>" for x in G["words"]) + "</ul>"
            + cta(hashp, f"{a} × {b} 궁합 연구 전체 보기", "케미 그래프·싸움 TOP3·같이 하면 좋은 활동까지") + tail())
    reltag = {"lover": "MBTI연애", "friend": "MBTI친구", "coworker": "MBTI직장"}[rel]
    return dict(kind="궁합", title=title, theme="궁합", tags=uniq(BASE_TAGS + ["MBTI궁합", f"{a}궁합", f"{b}궁합", f"{a}{b}", reltag]), body=body, src=hashp)

# ---- 16유형 ----
def p_type(i):
    t = TYPES[i]; d = T[t]; x = TP[t]; g = group(t)
    title = f"{t} 특징과 연애 스타일, 잘 맞는 MBTI는? ({d['nick']})"
    best = ", ".join(f'<a href="{URL}/match.html#{t}-{u}">{nick(u)}</a>' for u in d["best"])
    worst = "·".join(d["worst"])
    body = (f"<p><b>{t} {esc(d['nick'])}</b>. {esc(dot(d['one']))} {t}를 한마디로 하면 <b>{' · '.join(esc(k) for k in d['keywords'][:4])}</b>{ye(d['keywords'][:4][-1])}. {GN[g]}({g}) 안에서도 어떤 점이 다른지, 성격·연애·궁합·직업을 짧게 정리했어요.</p>"
            + img(f"/og/{t}.png?v=3", title)
            + f"<h2>{t}는 어떤 사람?</h2><p>{bold(sents(d['summary'], 2))}</p>"
            + box("<b>강점</b><ul>" + "".join(f"<li>{esc(v)}</li>" for v in d["strengths"][:3]) + "</ul><b>한계</b><ul>" + "".join(f"<li>{esc(v)}</li>" for v in d["weaknesses"][:3]) + "</ul>", "#FFFEF9")
            + f"<h2>{t}의 연애</h2><p>{bold(sents(d['love'], 2))}</p>"
            + f"<h2>{t}와 잘 맞는 유형</h2><p>{best}{wa(T[d['best'][-1]]['nick'])} 특히 잘 맞아요. 삐걱대기 쉬운 유형은 {worst}예요(노력하면 오히려 서로 배울 점이 많아요). 이름을 누르면 궁합 점수와 싸움 TOP3를 볼 수 있어요.</p>"
            + f"<h2>{t}에게 어울리는 직업</h2><p>{' · '.join(esc(j) for j in d['jobs'])} 같은 일에서 강점이 잘 드러나요.</p>"
            + cta(f"/types/{t}.html", f"{t} 학위논문 전체 보기", "능력치 그래프·하루 에너지 그래프·궁합 별자리까지")
            + faq([(f"{t}에게 해 주면 좋은 말은?", " / ".join(f"“{esc(v)}”" for v in x["dos"][:2])),
                   (f"{t}가 스트레스 받으면 어떻게 되나요?", esc(plainb(sents(d['stress'], 1)))), QFAQ]) + tail())
    return dict(kind="16유형", title=title, theme="유형", tags=uniq(BASE_TAGS + [t, f"{t}특징", f"{t}성격", f"{t}연애", f"{t}궁합", f"{t}직업", GN[g]]), body=body, src=f"/types/{t}.html")

KINDS = [(p_rank, len(R)), (p_type, len(TYPES)), (p_why, len(W)), (p_pair, len(PR)), (p_life, len(L))]
THEME = {p_rank: lambda j: R[j].get("theme"), p_why: lambda j: W[j].get("theme"), p_life: lambda j: L[j].get("theme"), p_type: lambda j: "유형", p_pair: lambda j: "궁합"}

def schedule(n=66):
    """월·수·금 차례대로 종류를 돌아가며. 종류 안에서는 앞 6편과 주제(theme)가 겹치지 않는 가장 앞 글부터"""
    left = [list(range(c)) for _, c in KINDS]; out = []; d = START; k = 0
    while len(out) < n and any(left):
        if d.weekday() in DAYS:
            while not left[k % len(KINDS)]: k += 1
            ki = k % len(KINDS); f = KINDS[ki][0]; recent = {p["theme"] for p in out[-6:]}
            j = next((j for j in left[ki] if THEME[f](j) not in recent or THEME[f](j) in ("유형", "궁합")), left[ki][0])
            left[ki].remove(j); p = f(j); p["date"] = d; p["id"] = d.isoformat(); out.append(p); k += 1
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
  <ol class="small muted"><li>티스토리 글쓰기 → 오른쪽 위 '기본모드'를 <b>HTML</b>로 바꾸기</li><li>제목 복사·붙여넣기 → 본문 HTML 복사·붙여넣기</li><li>카테고리 '{p["kind"]}' · 태그 붙여넣기 → 발행 설정에서 <b>예약</b> {p["date"].isoformat()} 08:00 · 공개</li><li>예약한 뒤 아래 '올림 표시'에 글 주소(또는 '예약')를 적어 두기</li></ol>
  <div class="row"><b style="width:56px">제목</b><input id="kt" value="{esc(p["title"])}" readonly><button class="btn sm" data-c="kt">복사</button></div>
  <div class="row"><b style="width:56px">태그</b><input id="kg" value="{esc(tags)}" readonly><button class="btn sm" data-c="kg">복사</button></div>
  <div class="row"><b style="width:56px">본문</b><span class="muted small">HTML 모드에 붙여넣기</span><button class="btn sm" data-c="kb">본문 HTML 복사</button></div>
  <textarea id="kb" readonly>{esc(p["body"])}</textarea>
  <div class="row"><b style="width:56px">올림</b><input id="ku" placeholder="예약한 티스토리 글 주소"><button class="btn sm ghost" id="kdone">올림 표시</button></div>
  <p class="caption" style="margin-top:20px">미리 보기</p><div class="prev">{p["body"]}</div>
</main>'''
    script = """<script>document.querySelectorAll('[data-c]').forEach(b=>b.onclick=async()=>{const el=document.getElementById(b.dataset.c);try{await navigator.clipboard.writeText(el.value);b.textContent='복사됨';}catch(e){el.select();document.execCommand('copy');b.textContent='복사됨';}});
const K='blogkit_done',id=location.pathname.split('/').pop().replace('.html','');let D={};try{D=JSON.parse(localStorage.getItem(K)||'{}')}catch(e){}
const u=document.getElementById('ku');if(D[id])u.value=D[id];document.getElementById('kdone').onclick=()=>{D[id]=u.value||'올림';try{localStorage.setItem(K,JSON.stringify(D))}catch(e){};document.getElementById('kdone').textContent='표시됨';};</script>"""
    return page(f'[티스토리 준비] {p["title"]}', p["title"], f'blogkit/{p["id"]}.html', body, script).replace("<head>", '<head>\n<meta name="robots" content="noindex,nofollow">', 1)

def index_page(ps, today):
    rows = "".join(f'<tr class="{"today" if p["date"]==today else "past" if p["date"]<today else ""}" data-id="{p["id"]}"><td>{(k//12)+1}차</td><td>{p["date"].isoformat()} ({"월화수목금토일"[p["date"].weekday()]})</td><td>{p["kind"]}</td><td><a href="/blogkit/{p["id"]}.html">{esc(p["title"])}</a></td><td class="st"></td></tr>' for k, p in enumerate(ps))
    body = f'''<body><main class="wrap kit">{KIT_CSS}
  <div class="eyebrow" style="margin-top:30px">관리용 · 검색 제외</div><h1 style="margin:4px 0 8px">티스토리 올릴 글</h1>
  <p class="muted">블로그 <a href="https://mbti-ms.tistory.com" target="_blank" rel="noopener">mbti-ms.tistory.com</a> · 월·수·금 08:00 예약 발행, 12편씩 묶음(차수). 노란 줄이 오늘 글. 글을 누르면 제목·태그·본문 복사 버튼이 나와요.</p>
  <table class="q">{rows}</table></main>'''
    script = """<script>let D={};try{D=JSON.parse(localStorage.getItem('blogkit_done')||'{}')}catch(e){}document.querySelectorAll('tr[data-id]').forEach(r=>{if(D[r.dataset.id])r.querySelector('.st').innerHTML='<span class=done>올림</span>';});
const t=document.querySelector('tr.today');if(t)t.scrollIntoView({block:'center'});</script>"""
    return page("티스토리 올릴 글", "관리용", "blogkit/index.html", body, script).replace("<head>", '<head>\n<meta name="robots" content="noindex,nofollow">', 1)

def run(today=None):
    from datetime import datetime, timezone
    today = today or (datetime.now(timezone.utc) + timedelta(hours=9)).date()
    ps = schedule()
    import glob
    for f in glob.glob(os.path.join(ROOT, "blogkit", "20??-??-??.html")): os.remove(f)
    for p in ps: write(f'blogkit/{p["id"]}.html', post_page(p))
    write("blogkit/index.html", index_page(ps, today))
    return ps

if __name__ == "__main__":
    ps = run(); print(len(ps), "편", ps[0]["date"], "~", ps[-1]["date"]); print({k: sum(1 for p in ps if p["kind"] == k) for k in {p["kind"] for p in ps}})
    for p in ps[:12]: print(p["id"], p["kind"], p["theme"], p["title"])
