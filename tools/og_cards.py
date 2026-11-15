# -*- coding: utf-8 -*-
"""링크 미리보기(카톡·문자·티스토리) 카드 통일 (2026-11-13 운영자 '예쁜 걸로 만들어서 통일').
1200×630 한 가지 틀: 논문 표지 테두리 · 위 로고줄 · 왼쪽 큰 제목(형광펜) · 오른쪽 그림(페이지 종류마다 다름) · 아래 주소줄.
HTML로 그려 크롬(Playwright)으로 찍음 → og/*.png. 사이트 페이지 og:image와 티스토리 글 첫 그림(대표 이미지)에 같은 카드를 씀.
  python tools/og_cards.py            → 전부
  python tools/og_cards.py sample DIR → 견본 몇 장만 DIR에
"""
import os, sys, json, html, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load, TYPES, GROUPS, group, ROOT, SITE
import viz

T = load("types"); MP = load("match_plus"); R = load("rank_topics"); W = load("why_topics"); L = load("life_topics"); PR = load("pair_topics")
esc = html.escape
HL = {"y": "#FFE45A", "p": "#FFB8CC", "m": "#A6E8CC", "b": "#AFD6FF", "v": "#D3C2FF", "o": "#FFCB94"}
GHL = {"NT": "#D3C2FF", "NF": "#A6E8CC", "SJ": "#AFD6FF", "SP": "#FFCB94"}
FONT = "file://" + os.path.join(ROOT, "tools", "fonts")
CAP = open(os.path.join(ROOT, "img", "i", "cap.svg"), encoding="utf-8").read()
plain = lambda s: s.replace("**", "").replace("__", "")
ORDER = {"NT": ["INTJ", "INTP", "ENTJ", "ENTP"], "NF": ["INFJ", "INFP", "ENFJ", "ENFP"], "SJ": ["ISTJ", "ISFJ", "ESTJ", "ESFJ"], "SP": ["ISTP", "ISFP", "ESTP", "ESFP"]}

CSS = f"""
@font-face{{font-family:P;font-weight:400;src:url({FONT}/Pretendard-Regular.ttf)}}
@font-face{{font-family:P;font-weight:700;src:url({FONT}/Pretendard-Bold.ttf)}}
@font-face{{font-family:P;font-weight:800 900;src:url({FONT}/Pretendard-ExtraBold.ttf)}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1200px;height:630px;background:#F6F3EA;font-family:P,sans-serif;color:#191917;overflow:hidden}}
.f{{position:absolute;inset:22px;border:2.5px solid #191917;outline:1.5px solid #191917;outline-offset:-10px;background:#FFFEF9}}
.top{{position:absolute;left:52px;right:52px;top:44px;display:flex;justify-content:space-between;align-items:center;border-bottom:3px solid #191917;padding-bottom:14px}}
.logo{{display:flex;align-items:center;gap:10px;font-weight:900;font-size:27px;letter-spacing:-.02em}}
.logo svg{{width:36px;height:36px}}
.tag{{font-size:19px;font-weight:800;color:#625D51;display:flex;align-items:center;gap:10px}}
.tag i{{font-style:normal;background:#191917;color:#fff;padding:5px 11px;border-radius:3px;font-size:16px;letter-spacing:.06em;box-shadow:3px 3px 0 var(--acc)}}
.left{{position:absolute;left:56px;top:136px;width:var(--lw,560px)}}
.ey{{font-size:24px;font-weight:800;color:#625D51;margin-bottom:12px}}
h1{{font-size:var(--h1,62px);line-height:1.18;font-weight:900;letter-spacing:-.035em}}
h1 mark{{background:linear-gradient(transparent 56%,var(--acc) 56%);color:inherit;padding:0 4px}}
.sub{{margin-top:18px;font-size:27px;color:#4a463d;font-weight:700;line-height:1.45}}
.chips{{margin-top:20px;display:flex;gap:9px;flex-wrap:wrap}}
.chips span{{font-size:21px;font-weight:800;padding:6px 12px;border:2px solid #191917;border-radius:3px;background:#fff}}
.right{{position:absolute;right:56px;top:128px;bottom:92px;width:var(--rw,470px);display:flex;align-items:center;justify-content:center}}
.foot{{position:absolute;left:52px;right:52px;bottom:40px;display:flex;justify-content:space-between;align-items:center;font-size:20px;font-weight:800;color:#625D51}}
.foot b{{color:#191917}}
.stamp{{position:absolute;width:104px;height:104px;border:5px solid #C8382B;border-radius:50%;color:#C8382B;font-weight:900;font-size:22px;line-height:1.1;display:grid;place-items:center;text-align:center;transform:rotate(-12deg);opacity:.9;background:rgba(255,254,249,.85)}}
.stamp::after{{content:"";position:absolute;inset:5px;border:2px solid #C8382B;border-radius:50%}}
.stkw{{position:absolute}}.tk,.rk{{position:relative}}.tkst{{position:absolute;right:-26px;top:-46px;z-index:3}}.stk{{display:inline-flex;align-items:center;gap:10px;padding:8px 18px 8px 10px;background:#FFE45A;color:#191917;border:3px solid #191917;border-radius:8px;box-shadow:5px 5px 0 #191917;transform:rotate(-4deg);font-weight:900;font-size:26px;white-space:nowrap}}.stk svg{{width:32px;height:32px}}
/* 홈: 큰 제목 + 네 글자 카드 (2026-11-13 운영자 A안). 왼쪽 글자와 오른쪽 카드(그림자 포함)의 바깥 여백을 같게, 위아래 가운데 */
.home .left{{top:166px}}.home .right{{right:63px}}
.home .left .ey{{font-size:27px;margin-bottom:14px}}
.home .left h1{{font-size:94px;line-height:1.12;letter-spacing:-.045em}}
.home .left .chips{{margin-top:28px}}
.home .left .chips span{{font-size:23px;padding:7px 14px}}
.home .left .chips span.y{{background:#FFE45A}}
.ax{{display:grid;grid-template-columns:repeat(2,190px);gap:18px}}
.ax div{{height:178px;border:3px solid #191917;border-radius:8px;box-shadow:6px 6px 0 #191917;display:flex;flex-direction:column;align-items:center;justify-content:center}}
.ax div:nth-child(1){{transform:rotate(-2deg)}}.ax div:nth-child(2){{transform:rotate(1.5deg)}}.ax div:nth-child(3){{transform:rotate(1.2deg)}}.ax div:nth-child(4){{transform:rotate(-1.6deg)}}
.ax b{{font-size:100px;font-weight:900;line-height:1;letter-spacing:-.02em}}
.ax b s{{text-decoration:none;font-weight:400;opacity:.35;margin:0 4px}}
.ax small{{font-size:22px;font-weight:800;margin-top:6px}}
/* 주기율표 */
.pt{{display:grid;grid-template-columns:repeat(4,96px);gap:9px;padding:16px;background:#fff;border:2.5px solid #191917;box-shadow:7px 7px 0 #191917}}
.pt div{{height:80px;border:2px solid #191917;border-radius:4px;padding:6px 8px;display:flex;flex-direction:column;justify-content:flex-end;position:relative}}
.pt div i{{position:absolute;left:8px;top:5px;font-style:normal;font-size:12px;font-weight:800;opacity:.6}}
.pt div b{{font-size:24px;font-weight:900;letter-spacing:.01em}}
.pt div img{{position:absolute;right:3px;top:2px;width:44px;height:44px}}
/* 유형 타일 */
.tile{{width:330px;height:330px;border:3px solid #191917;border-radius:6px;box-shadow:9px 9px 0 #191917;padding:22px 26px;display:flex;flex-direction:column;justify-content:flex-end;position:relative}}
.tile i{{position:absolute;left:26px;top:18px;font-style:normal;font-size:24px;font-weight:900;opacity:.55}}
.tile b{{font-size:96px;font-weight:900;line-height:1;letter-spacing:.01em}}
.tile small{{font-size:24px;font-weight:800;margin-top:8px}}
.tile em{{position:absolute;right:20px;top:18px;font-style:normal;font-size:17px;font-weight:800;background:#191917;color:#fff;padding:4px 9px;border-radius:3px}}
/* 낙서 캐릭터 액자 (유형 카드) */
.chf{{width:350px;height:392px;background:#fff;border:3px solid #191917;border-radius:6px;box-shadow:9px 9px 0 #191917;position:relative;overflow:hidden}}
.chf img{{position:absolute;left:10px;top:12px;width:330px;height:374px}}
.chf em{{position:absolute;right:14px;top:14px;font-style:normal;font-size:17px;font-weight:800;background:#191917;color:#fff;padding:4px 9px;border-radius:3px}}
.chf i{{position:absolute;left:16px;top:14px;font-style:normal;font-size:20px;font-weight:900;opacity:.5}}
.chf2{{width:470px;height:380px;background:#fff;border:3px solid #191917;border-radius:6px;box-shadow:9px 9px 0 #191917;position:relative;display:flex;align-items:flex-end;justify-content:center;padding-bottom:34px}}
.chf2 img{{width:210px;height:238px}}.chf2 img.flip{{transform:scaleX(-1)}}
.chf2 span{{font-size:54px;font-weight:900;color:#C8382B;align-self:center;margin:0 -10px}}
.chf2 em{{position:absolute;left:22px;bottom:14px;font-style:normal;font-size:26px;font-weight:900;background:linear-gradient(transparent 55%,#D3C2FF 55%);padding:0 4px}}
.chf2 em.r{{left:auto;right:22px;background:linear-gradient(transparent 55%,#A6E8CC 55%)}}
/* 순위 */
.rk{{width:470px;background:#fff;border:2.5px solid #191917;box-shadow:7px 7px 0 #191917;padding:8px 20px}}
.rk div{{display:flex;align-items:center;gap:16px;padding:13px 4px;border-bottom:1.5px solid #DCD6C6}}
.rk div:last-child{{border-bottom:0}}
.rk .n{{width:52px;font-size:24px;font-weight:900;color:#C8382B}}
.rk .t{{font-size:34px;font-weight:900;padding:0 6px;background:linear-gradient(transparent 55%,var(--c) 55%)}}
.rk .k{{font-size:19px;color:#625D51;font-weight:700;flex:1;text-align:right}}
/* 이유 표 */
.wy{{width:470px;background:#fff;border:2.5px solid #191917;box-shadow:7px 7px 0 #191917;padding:6px 18px}}
.wy div{{display:flex;gap:14px;align-items:baseline;padding:10px 2px;border-bottom:1.5px solid #DCD6C6;font-size:20px;font-weight:700}}
.wy div:last-child{{border-bottom:0}}
.wy b{{flex:none;width:76px;font-size:22px;font-weight:900;text-align:center;padding:2px 0;border:2px solid #191917;border-radius:3px}}
.wy div.pk{{background:#FFF1B8}}
/* 사진 */
.ph{{width:440px;height:360px;background:#fff;padding:14px 14px 50px;border:2px solid #191917;box-shadow:7px 7px 0 #191917;transform:rotate(2.5deg);position:relative}}
.ph img{{width:100%;height:100%;object-fit:cover;display:block;border:1px solid #191917}}
.ph::before{{content:"";position:absolute;left:50%;top:-16px;width:130px;height:34px;margin-left:-65px;background:rgba(255,228,90,.85);transform:rotate(-4deg)}}
.ph span{{position:absolute;left:18px;bottom:12px;font-size:19px;font-weight:800}}
/* 이름표 */
.tags{{display:flex;align-items:center;gap:16px}}
.nt{{width:190px;border:3px solid #191917;border-radius:10px;box-shadow:6px 6px 0 #191917;overflow:hidden;background:#fff}}
.nt p{{background:var(--c);border-bottom:3px solid #191917;font-size:14px;font-weight:900;letter-spacing:.1em;padding:7px 12px}}
.nt b{{display:block;font-size:52px;font-weight:900;padding:14px 12px 2px}}
.nt small{{display:block;font-size:16px;font-weight:800;padding:0 12px 14px;color:#4a463d}}
.ar{{font-size:54px;font-weight:900;color:#C8382B}}
.n1{{transform:rotate(-4deg)}}.n2{{transform:rotate(3deg)}}
.meter{{margin-top:22px;display:flex;gap:7px;align-items:center;font-size:18px;font-weight:900}}
.meter i{{width:34px;height:22px;border:2px solid #191917;display:inline-block}}
/* 수험표 */
.tk{{width:440px;background:#fff;border:2.5px solid #191917;box-shadow:7px 7px 0 #191917;position:relative}}
.tk .h{{display:flex;gap:12px;align-items:center;padding:16px 20px;border-bottom:2px dashed #191917;font-size:20px;font-weight:800}}
.tk .h span{{background:#191917;color:#fff;padding:4px 10px;font-size:15px;letter-spacing:.12em;border-radius:2px}}
.tk .b{{display:grid;grid-template-columns:1fr 1fr;gap:14px;padding:20px}}
.tk .b div{{border:2px solid #191917;border-radius:6px;box-shadow:4px 4px 0 #191917;padding:14px 16px}}
.tk .b em{{font-style:normal;font-size:14px;font-weight:900;padding:2px 7px;border-radius:2px}}
.tk .b b{{display:block;font-size:26px;font-weight:900;margin-top:8px}}
.tk .b small{{font-size:16px;color:#625D51;font-weight:700}}
/* 궁합 두 타일 */
.duo{{display:flex;align-items:center;gap:14px}}
.duo .tile{{width:190px;height:220px;padding:16px 18px}}.duo .tile i{{display:none}}.duo .tile em{{left:16px;right:auto}}.duo .tile b{{font-size:54px}}.duo .tile small{{font-size:17px}}
.heart{{font-size:50px;color:#C8382B;font-weight:900}}
/* 학술지 */
.jr{{width:330px;height:390px;background:#fff;border:2.5px solid #191917;box-shadow:9px 9px 0 #191917;padding:22px;transform:rotate(-2deg);display:flex;flex-direction:column}}
.jr .m{{border-top:6px solid #191917;border-bottom:2px solid #191917;padding:8px 0;font-size:30px;font-weight:900}}
.jr .v{{font-size:13px;letter-spacing:.16em;color:#625D51;font-weight:800;margin:8px 0 14px}}
.jr p{{font-size:18px;font-weight:800;padding:8px 0;border-bottom:1.5px solid #DCD6C6}}
.jr p span{{background:linear-gradient(transparent 55%,var(--c) 55%)}}
"""

def card(acc, tag, left, right, lw=560, rw=470, h1=62, stamp=None, foot_left=None, cls=""):
    st = f'<div class="stkw" style="{stamp[1]}"><span class="stk"><svg viewBox="0 0 20 20"><circle cx="10" cy="10" r="10" fill="#C8382B"/><path d="M5.6 10.2l3 3 5.8-6.3" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg><b>{stamp[0].replace("<br>", " ")}</b></span></div>' if stamp else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>
<body class="{cls}" style="--acc:{acc};--lw:{lw}px;--rw:{rw}px;--h1:{h1}px"><div class="f"></div>
<div class="top"><div class="logo">{CAP}MBTI 석사과정</div><div class="tag">{tag}</div></div>
<div class="left">{left}</div><div class="right">{right}</div>{st}
<div class="foot"><span>{foot_left or '무료 MBTI 검사 · 16유형 학위논문 · 궁합 연구'}</span><b>mbti-ms-course.vercel.app</b></div>
</body></html>"""

def ptable(me=None):
    n = 0; cells = ""
    for g, ts in ORDER.items():
        for t in ts:
            n += 1; on = ' style="background:%s;box-shadow:4px 4px 0 #191917;border-width:3px"' % GHL[g] if t == me else f' style="background:{GHL[g]}"'
            cells += f'<div{on}><i>{n:02d}</i><img src="file://{os.path.join(ROOT, "img", "char", "face", t + ".svg")}"><b>{t}</b></div>'
    return f'<div class="pt">{cells}</div>'

def tile(t, big=True):
    g = group(t)
    return f'<div class="tile" style="background:{GHL[g]}"><i>No.{TYPES.index(t)+1:02d}</i><em>{GROUPS[g]}</em><b>{t}</b><small>{esc(T[t]["nick"])}</small></div>'

# ---- 카드 종류 ----
def c_home():
    ax = "".join(f'<div style="background:{c}"><b>{a}<s>/</s>{b}</b><small>{k}</small></div>' for a, b, k, c in
                 [("E", "I", "외향 · 내향", "#FFE45A"), ("S", "N", "감각 · 직관", "#AFD6FF"), ("T", "F", "사고 · 감정", "#FFB8CC"), ("J", "P", "판단 · 인식", "#A6E8CC")])
    return card(HL["y"], '<i>입학처</i>2026학년도 신입 연구생 모집',
        '<div class="ey">MBTI를 연구하는 가상의 대학원</div><h1>당신의 유형을<br><mark>연구</mark>해 드립니다</h1>'
        '<div class="chips"><span class="y">무료 응시</span><span>60문항 정규</span><span>20문항 수시</span></div>',
        f'<div class="ax">{ax}</div>', lw=640, rw=400, cls="home")

def c_test():
    return card(HL["y"], '<i>입학처</i>입학 자격시험',
        '<div class="ey">무료 MBTI 검사</div><h1>정답 없는<br><mark>자격시험</mark></h1><div class="sub">평소의 나대로 고르면<br>네 가지 성향 비율과 학위논문이 나와요</div>',
        '<div class="tk"><span class="stk tkst"><svg viewBox="0 0 20 20"><circle cx="10" cy="10" r="10" fill="#C8382B"/><path d="M5.6 10.2l3 3 5.8-6.3" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg><b>응시 가능</b></span><div class="h"><span>수험표</span>MBTI 석사과정 입학 자격시험</div><div class="b"><div><em style="background:#FFE45A">정확하게</em><b>정규 시험</b><small>60문항 · 약 7분</small></div><div><em style="background:#A6E8CC">빠르게</em><b>수시 시험</b><small>20문항 · 약 3분</small></div></div></div>',
        )

def c_match():
    return card(HL["p"], '<i>공동연구소</i>1:1 궁합 연구',
        '<div class="ey">MBTI 궁합</div><h1>우리 둘,<br><mark>궁합 점수</mark>는?</h1><div class="sub">케미 그래프 · 싸움 TOP3 · 하면 좋은 말<br>연인 · 친구 · 직장 동료별로</div>',
        '<div class="chf2">' + f'<img src="file://{os.path.join(ROOT, "img", "char", "INTJ.svg")}"><span>♥</span><img class="flip" src="file://{os.path.join(ROOT, "img", "char", "ENFP.svg")}">'
        + '<em>INTJ</em><em class="r">ENFP</em></div>', rw=480)

def c_lab():
    return card(HL["m"], '<i>대학원 연구동</i>실습실 · 전공 연구실',
        '<div class="ey">MBTI 게임 · 테스트 모음</div><h1>놀면서 하는<br><mark>유형 연구</mark></h1><div class="sub">상황 퀴즈 · 하루 생존기 · 스피드 감별<br>연애 · 진로 · 모임 · 사주 연구실</div>',
        '<div class="wy" style="width:440px">' + "".join(f'<div><b style="background:{c}">{f}</b>{t}</div>' for f, c, t in [("1F", "#A6E8CC", "상황 퀴즈: 이 반응, 누구일까?"), ("1F", "#A6E8CC", "석사과정 하루 생존기"), ("2F", "#FFB8CC", "연애 연구실 · 8가지 스타일"), ("2F", "#AFD6FF", "진로 상담실 · 학위 수여식"), ("2F", "#FFCB94", "사주학과 공동 연구")]) + '</div>')

def c_lib():
    return card(HL["b"], '<i>중앙도서관</i>16유형 학위논문',
        '<div class="ey">16가지 MBTI 유형 총정리</div><h1>16유형<br><mark>학위논문</mark></h1><div class="sub">성격 · 연애 · 궁합 · 직업<br>능력치 그래프와 궁합 별자리까지</div>', ptable())

def c_notes():
    return card(HL["v"], '<i>학술지 편집실</i>MBTI 학술지',
        '<div class="ey">세미나 · 순위 발표 · 생활 연구</div><h1>MBTI<br><mark>학술지</mark></h1><div class="sub">인스타그램에 올린 연구를<br>글로 모아 읽어요</div>',
        '<div class="jr" style="--c:#D3C2FF"><div class="m">MBTI 학술지</div><div class="v">VOL. 1 · ISSN MBTI-2026</div><p><span>오늘의 세미나</span></p><p><span>학회 발표: 순위·이유</span></p><p><span>생활 연구</span></p><p><span>궁합 관찰 기록</span></p></div>', rw=420)

def c_today():
    return card(HL["b"], '<i>중앙도서관</i>매일 업데이트',
        '<div class="ey">오늘의 MBTI</div><h1>오늘의 <mark>세미나</mark><br>& 토론</h1><div class="sub">매일 바뀌는 상황별 16유형 반응<br>너라면 A? B? 오늘의 토론 주제</div>',
        '<div class="wy" style="width:440px"><div class="pk"><b style="background:#FFE45A">A</b>늘 다니던 길로 편하게</div><div><b style="background:#FFB8CC">B</b>매일 새로운 길로 돌아서</div><div><b style="background:#AFD6FF">ISTJ</b>필요한 거 물어봄</div><div><b style="background:#A6E8CC">ENFP</b>일단 신나서 다 삼</div></div>')

def c_saju():
    return card(HL["o"], '<i>공동연구소</i>사주학과 공동 연구',
        '<div class="ey">MBTI × 사주</div><h1>타고난 나 ×<br><mark>지금의 나</mark></h1><div class="sub">생년월일과 유형으로 보는<br>운명 싱크로율 · 160가지 조합</div>',
        '<div class="duo"><div class="tile" style="background:#FFCB94"><i>日干</i><b style="font-size:80px">甲</b><small>갑목 · 큰 나무</small></div><span class="heart" style="color:#191917">×</span>' + tile("ENFP") + '</div>', rw=480)

def c_type(t):
    d = T[t]; g = group(t); fs = viz.functions(t)
    return card(GHL[g], f'<i>중앙도서관</i>유형 연구 No.{TYPES.index(t)+1:02d}',
        f'<div class="ey">{GROUPS[g]} ({g}) · 학위논문</div><h1 style="font-size:96px;letter-spacing:.01em">{t}</h1><h1 style="font-size:46px;margin-top:6px"><mark>{esc(d["nick"])}</mark></h1><div class="sub">{esc(d["one"])}</div>'
        + '<div class="chips">' + "".join(f"<span>{esc(k)}</span>" for k in d["keywords"][:4]) + "</div>",
        f'<div class="chf"><i>No.{TYPES.index(t)+1:02d}</i><em>{GROUPS[g]}</em><img src="file://{os.path.join(ROOT, "img", "char", t + ".svg")}"></div>',
        lw=620, rw=380, foot_left=f'성격 · 연애 · 궁합 · 직업 · 주기능 {fs[0]}')

def c_rank(i):
    tp = R[i]; rows = tp["rows"][:3]
    return card(HL["p"], f'<i>학회 발표</i>순위 발표 No.{i+1:02d}',
        f'<div class="ey">MBTI 순위 TOP5</div><h1><mark>{esc(tp["title"])}</mark><br>MBTI는?</h1><div class="sub">1위부터 5위까지, 이유와 함께</div>',
        '<div class="rk">' + '<span class="stk tkst"><svg viewBox="0 0 20 20"><circle cx="10" cy="10" r="10" fill="#C8382B"/><path d="M5.6 10.2l3 3 5.8-6.3" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg><b>연구진 공인</b></span>' + "".join(f'<div style="--c:{GHL[group(t)]}"><span class="n">{k+1}위</span><span class="t">{t}</span><span class="k">{esc(T[t]["nick"])}</span></div>' for k, (t, _) in enumerate(rows)) + '<div style="justify-content:center;color:#625D51;font-size:18px;font-weight:800">4위·5위는 발표에서 공개</div></div>',
        h1=58)

def c_why(i):
    tp = W[i]; pk = tp.get("pick"); rows = tp["rows"]
    show = [pk] + [t for t in ("ENFP", "ISTJ", "INTP", "ESFJ", "INFJ") if t != pk][:3] if pk else ["ENFP", "ISTJ", "INTP", "ESFJ"]
    return card(HL["v"], f'<i>학회 발표</i>이유 발표 No.{i+1:02d}',
        f'<div class="ey">16유형 총정리</div><h1>MBTI별<br><mark>{esc(tp["title"])}</mark></h1><div class="sub">16유형의 답을 한 표에</div>',
        '<div class="wy">' + "".join(f'<div class="{"pk" if t == pk else ""}"><b style="background:{GHL[group(t)]}">{t}</b>{esc(rows[t])}</div>' for t in show) + "</div>", h1=56)

def c_life(i):
    tp = L[i]; ph = os.path.join(ROOT, "share", "life", "photos", f"{tp['id']}_cover.jpg")
    img = f'<img src="file://{ph}">' if os.path.exists(ph) else ""
    return card(HL["m"], f'<i>학술지</i>생활 연구 No.{i+1}',
        f'<div class="ey">MBTI 생활 연구 · 기질별 정리</div><h1>{esc(tp["title"])}<br><mark>{esc(tp["title2"].lstrip("& "))}</mark></h1>'
        + '<div class="chips">' + "".join(f'<span style="background:{GHL[g]}">{GROUPS[g]}</span>' for g in ("NT", "NF", "SJ", "SP")) + "</div>",
        f'<div class="ph">{img}<span>생활 연구 No.{i+1}</span></div>', h1=54, lw=600, rw=440)

def c_pair(i):
    tp = PR[i]; a, b = tp["a"], tp["b"]; st = tp.get("stages", [])
    heat = ["#FFEC8C", "#FFD28C", "#FFB8C4", "#FF96A0", "#F06E6E"]
    meter = '<div class="meter">' + "".join(f'<i style="background:{c}"></i>' for c in heat) + f'<span style="margin-left:6px">{" → ".join(st[:1] + st[-1:])}</span></div>' if st else ""
    nt = lambda t, cls: f'<div class="nt {cls}" style="--c:{GHL[group(t)]}"><p>HELLO, MY TYPE IS</p><b>{t}</b><small>{esc(T[t]["nick"])}</small></div>'
    return card(HL["p"], f'<i>학술지</i>궁합 관찰 기록',
        f'<div class="ey">{a} × {b} 궁합</div><h1>{a}가 {b}에게<br><mark>{esc(tp.get("head", "서로 최애인 이유"))}</mark></h1>{meter}',
        f'<div class="tags">{nt(a, "n1")}<span class="ar">→</span>{nt(b, "n2")}</div>', h1=54, lw=590, rw=460)

PAGES = {"og.png": c_home, "og/test.png": c_test, "og/match.png": c_match, "og/lab.png": c_lab, "og/lib.png": c_lib,
         "og/notes.png": c_notes, "og/today.png": c_today, "og/saju.png": c_saju}

def jobs():
    out = dict(PAGES)
    for t in TYPES: out[f"og/{t}.png"] = (lambda t=t: c_type(t))
    for i in range(len(R)): out[f"og/rank/r{i+1:02d}.png"] = (lambda i=i: c_rank(i))
    for i in range(len(W)): out[f"og/rank/w{i+1:02d}.png"] = (lambda i=i: c_why(i))
    for i, l in enumerate(L): out[f"og/life/{l['id']}.png"] = (lambda i=i: c_life(i))
    for i, p in enumerate(PR): out[f"og/pair/{p['id']}.png"] = (lambda i=i: c_pair(i))
    return out

def shoot(items, outdir):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium") if os.path.exists("/opt/pw-browsers/chromium") else p.chromium.launch()
        pg = b.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        tmp = os.path.join(outdir, "_og.html")
        for rel, fn in items:
            path = os.path.join(outdir, rel); os.makedirs(os.path.dirname(path) or outdir, exist_ok=True)
            open(tmp, "w", encoding="utf-8").write(fn())
            pg.goto("file://" + tmp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(150)
            pg.screenshot(path=path, type="png")
        os.remove(tmp); b.close()

if __name__ == "__main__":
    J = jobs()
    if len(sys.argv) > 2 and sys.argv[1] == "sample":
        keys = ["og.png", "og/ENFJ.png", "og/rank/r01.png", "og/rank/w02.png", "og/life/money.png", "og/pair/INTJ-ENFP.png", "og/test.png", "og/match.png"]
        shoot([(k.replace("/", "_"), J[k]) for k in keys], sys.argv[2])
    else:
        shoot(list(J.items()), ROOT); print(len(J), "장")
