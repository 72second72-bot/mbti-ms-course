# -*- coding: utf-8 -*-
"""MBTI 연구생 낙서 캐릭터 16종 (2026-11-13 운영자 '낙서 캐릭터 좋다, 몸 모양도 조금씩 다르게').
같은 종족(학사모 쓴 말랑한 연구생)이지만 키·폭·기울기·머리 모양이 유형마다 다름 + 표정·포즈·소품.
검은 잉크 낙서 선(SVG 흔들림 필터) + 형광펜으로 슥 칠한 기질 색(선 밖으로 살짝 삐져나감).
글자는 넣지 않음(<img>로 불러도 글꼴 없이 똑같이 보이게).
  python tools/doodle.py          → img/char/{TYPE}.svg 16개 + img/char/face/{TYPE}.svg(얼굴만) + 같은 이름 .webp(사이트는 webp를 씀: 사파리 화질)
쓰는 곳: 유형 페이지 학생증 사진(type_viz.student_card) · 유형 미리보기 카드(og_cards.c_type) · 첫 화면 주기율표(index.html)
        · 결과 공유 이미지(card.js drawCard d.char) · 학위증(diploma.js). 그림을 고치면 다시 실행 + og_cards.py + build_pages.py
  python tools/doodle.py sheet D  → D/sheet.png 견본(16종 한 장)
"""
import os, sys, math, random

INK = "#191917"
GC = {"NT": "#D3C2FF", "NF": "#A6E8CC", "SJ": "#AFD6FF", "SP": "#FFCB94"}
PINK = "#FF96A0"; YEL = "#FFE45A"; WH = "#fff"
CX, BASE = 150, 300

def S(d, w=5, fill="none", sc=INK, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{sc}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{extra}/>'
def C(x, y, r, fill=INK, w=0):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"' + (f' stroke="{INK}" stroke-width="{w}"' if w else "") + "/>"
def E(x, y, rx, ry, fill, op=1):
    return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx}" ry="{ry}" fill="{fill}" opacity="{op}"/>'
def P(x, y): return f"{x:.1f},{y:.1f}"

# ---------- 몸 ----------
def body_pts(b, seed):
    H, wt, wb = b["H"], b["wt"], b["wb"]; lean = b.get("lean", 0); bx = b.get("box", 0.0); bul = b.get("bulge", 1.0)
    yt = BASE - H; wm = (wt + wb) / 2 * bul
    sh = 0.80 + 0.17 * bx          # 어깨가 얼마나 각졌나
    pts = [
        (CX + lean, yt),
        (CX + lean * .85 + wt / 2 * sh, yt + H * (.09 - .04 * bx)),
        (CX + lean * .6 + wt / 2, yt + H * .33),
        (CX + lean * .3 + wm / 2, yt + H * .62),
        (CX + wb / 2 * (.97 + .03 * bx), yt + H * .87),
        (CX + wb * (.30 + .12 * bx), BASE),
        (CX - wb * (.30 + .12 * bx), BASE),
        (CX - wb / 2 * (.97 + .03 * bx), yt + H * .87),
        (CX + lean * .3 - wm / 2, yt + H * .62),
        (CX + lean * .6 - wt / 2, yt + H * .33),
        (CX + lean * .85 - wt / 2 * sh, yt + H * (.09 - .04 * bx)),
    ]
    rnd = random.Random(seed)
    return [(x + rnd.uniform(-2, 2), y + rnd.uniform(-2, 2)) for x, y in pts]

def spline(pts):
    n = len(pts); d = f"M{P(*pts[0])}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{P(*c1)} {P(*c2)} {P(*p2)}"
    return d + " Z"

def edge_x(pts, y, side):
    """몸 가장자리 x (side=+1 오른쪽, -1 왼쪽) — 꺾은선 근사"""
    seq = pts[1:6] if side > 0 else [pts[0]] + pts[6:][::-1]
    if side < 0: seq = [pts[10], pts[9], pts[8], pts[7], pts[6]]
    for a, b in zip(seq, seq[1:]):
        if a[1] <= y <= b[1] or b[1] <= y <= a[1]:
            t = 0 if b[1] == a[1] else (y - a[1]) / (b[1] - a[1]); return a[0] + (b[0] - a[0]) * t
    return seq[-1][0]

# ---------- 학사모 ----------
def cap(x, y, s=1.0, tilt=0, tassel=YEL):
    g = (S("M0,-24 L76,0 L0,24 L-76,0 Z", 4, INK) + S("M-38,8 L-38,32 Q0,46 38,32 L38,8", 4, INK)
         + S("M0,0 Q40,4 66,8 L68,44", 3.5) + S("M68,44 L60,60 M68,44 L68,62 M68,44 L76,60", 3.5, sc=INK)
         + C(68, 44, 4.5, tassel, 2.5))
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({tilt}) scale({s})">{g}</g>'

# ---------- 얼굴 ----------
def star(cx, cy, r, fill=YEL):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * .45
        pts.append(P(cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'

def eyes(st, x, y, sp):
    L, R = x - sp, x + sp
    if st == "dot": return C(L, y, 5.5) + C(R, y, 5.5)
    if st == "half": return S(f"M{L-12},{y-4} L{L+12},{y-5}", 4.5) + C(L, y + 2, 4.5) + S(f"M{R-12},{y-5} L{R+12},{y-4}", 4.5) + C(R, y + 2, 4.5)
    if st == "happy": return S(f"M{L-11},{y+4} Q{L},{y-10} {L+11},{y+4}", 4.5) + S(f"M{R-11},{y+4} Q{R},{y-10} {R+11},{y+4}", 4.5)
    if st == "closed": return S(f"M{L-11},{y-2} Q{L},{y+8} {L+11},{y-2}", 4.5) + S(f"M{R-11},{y-2} Q{R},{y+8} {R+11},{y-2}", 4.5)
    if st == "star": return star(L, y, 14) + star(R, y, 14)
    if st == "sparkle": return (C(L, y, 10) + C(R, y, 10) + C(L + 3, y - 4, 3.5, WH) + C(R + 3, y - 4, 3.5, WH) + C(L - 3, y + 4, 1.8, WH) + C(R - 3, y + 4, 1.8, WH))
    if st == "sleepy": return S(f"M{L-12},{y} Q{L},{y+5} {L+12},{y}", 4.5) + S(f"M{R-12},{y} Q{R},{y+5} {R+12},{y}", 4.5) + S(f"M{L-12},{y-3} L{L+12},{y-3} M{R-12},{y-3} L{R+12},{y-3}", 3)
    if st == "wink": return C(L, y, 5.5) + S(f"M{R-11},{y+3} Q{R},{y-9} {R+11},{y+3}", 4.5)
    if st == "glasses": return (f'<circle cx="{L}" cy="{y}" r="15" fill="{WH}" stroke="{INK}" stroke-width="4"/><circle cx="{R}" cy="{y}" r="15" fill="{WH}" stroke="{INK}" stroke-width="4"/>'
                                + S(f"M{L+15},{y} Q{x},{y-6} {R-15},{y}", 3.5) + C(L, y + 1, 4.5) + C(R, y + 1, 4.5))
    if st == "sun": return (f'<rect x="{L-19}" y="{y-12}" width="38" height="25" rx="9" fill="{INK}"/><rect x="{R-19}" y="{y-12}" width="38" height="25" rx="9" fill="{INK}"/>'
                            + S(f"M{L+19},{y-6} L{R-19},{y-6}", 4) + S(f"M{L-11},{y-4} L{L-4},{y-8} M{R-11},{y-4} L{R-4},{y-8}", 3, sc=WH))
    if st == "look": return C(L + 2, y - 3, 5.5) + C(R + 2, y - 3, 5.5)
    return ""

def brows(st, x, y, sp):
    L, R = x - sp, x + sp; y -= 15
    if st == "raise": return S(f"M{L-13},{y+1} L{L+11},{y+3}", 4) + S(f"M{R-11},{y-1} Q{R},{y-11} {R+13},{y-5}", 4)
    if st == "angry": return S(f"M{L-12},{y-4} L{L+11},{y+3}", 4.5) + S(f"M{R-11},{y+3} L{R+12},{y-4}", 4.5)
    if st == "up": return S(f"M{L-10},{y-2} Q{L},{y-9} {L+10},{y-3}", 3.5) + S(f"M{R-10},{y-3} Q{R},{y-9} {R+10},{y-2}", 3.5)
    if st == "worry": return S(f"M{L-11},{y+1} L{L+10},{y-4}", 3.5) + S(f"M{R-10},{y-4} L{R+11},{y+1}", 3.5)
    return ""

def mouth(st, x, y):
    if st == "smirk": return S(f"M{x-14},{y+2} Q{x+4},{y+9} {x+16},{y-6}", 4.5)
    if st == "smile": return S(f"M{x-12},{y} Q{x},{y+11} {x+12},{y}", 4.5)
    if st == "open": return S(f"M{x-22},{y-4} Q{x},{y+32} {x+22},{y-4} Z", 4.5, INK) + f'<path d="M{x-11},{y+14} Q{x},{y+7} {x+11},{y+14} Q{x+6},{y+22} {x},{y+22} Q{x-6},{y+22} {x-11},{y+14} Z" fill="{PINK}"/>'
    if st == "grin": return S(f"M{x-24},{y-4} Q{x},{y+22} {x+24},{y-4} Z", 4.5, WH) + S(f"M{x-19},{y+3} L{x+19},{y+3}", 2.5)
    if st == "flat": return S(f"M{x-10},{y+2} L{x+10},{y+2}", 4.5)
    if st == "o": return f'<ellipse cx="{x}" cy="{y+4}" rx="6" ry="8" fill="{INK}"/>'
    if st == "w": return S(f"M{x-13},{y} Q{x-6},{y+9} {x},{y+1} Q{x+6},{y+9} {x+13},{y}", 4)
    if st == "tongue": return S(f"M{x-20},{y-3} Q{x},{y+20} {x+20},{y-3} Z", 4.5, INK) + S(f"M{x+2},{y+8} Q{x+14},{y+8} {x+12},{y+20} Q{x+4},{y+26} {x+2},{y+14} Z", 3, PINK)
    if st == "whistle": return (S(f"M{x-6},{y+2} L{x+10},{y+2}", 4.5) + f'<rect x="{x+6}" y="{y-6}" width="26" height="16" rx="6" fill="#C9CCD3" stroke="{INK}" stroke-width="3.5"/>' + C(x + 28, y + 10, 7, "#C9CCD3", 3.5)
                               + S(f"M{x+42},{y-12} L{x+52},{y-20} M{x+46},{y+2} L{x+58},{y+2} M{x+42},{y+16} L{x+52},{y+24}", 3.5))
    if st == "shout": return S(f"M{x-11},{y-3} Q{x},{y-8} {x+11},{y-3} Q{x+10},{y+16} {x},{y+16} Q{x-10},{y+16} {x-11},{y-3} Z", 4.5, INK)
    return ""

def blush(x, y, sp): return E(x - sp - 14, y, 11, 6.5, PINK, .7) + E(x + sp + 14, y, 11, 6.5, PINK, .7)

# ---------- 작은 그림 ----------
def spark(cx, cy, r, c=INK): return S(f"M{cx},{cy-r} Q{cx},{cy} {cx+r},{cy} Q{cx},{cy} {cx},{cy+r} Q{cx},{cy} {cx-r},{cy} Q{cx},{cy} {cx},{cy-r} Z", 2.5, c)
def qmark(x, y, s=1.0, c=INK):
    return f'<g transform="translate({x} {y}) scale({s})">' + S("M-9,-10 Q-9,-22 1,-22 Q11,-22 11,-12 Q11,-5 1,-1 L1,6", 4.5) + C(1, 15, 3.2, c) + "</g>"
def note(x, y, s=1.0):
    return f'<g transform="translate({x} {y}) scale({s}) rotate(-10)">' + E(0, 0, 8, 6, INK) + S("M7,-2 L7,-30 Q16,-26 20,-18", 4) + "</g>"
def heart(x, y, s=1.0, fill="#FFB8CC"):
    return f'<g transform="translate({x} {y}) scale({s})"><path d="M0,-6 C-8,-18 -26,-12 -18,4 L0,18 L18,4 C26,-12 8,-18 0,-6 Z" fill="{fill}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/></g>'
def hand(x, y, r=9): return C(x, y, r, WH, 4.5)

def arm(sx, sy, hx, hy, bend=0, side=1):
    mx, my = (sx + hx) / 2 + bend * side, (sy + hy) / 2 + abs(bend) * .4
    return S(f"M{sx:.1f},{sy:.1f} Q{mx:.1f},{my:.1f} {hx:.1f},{hy:.1f}", 5)

# ---------- 머리 모양(같은 종족의 개성) ----------
def hair(st, x, yt, w):
    if st == "part": return S(f"M{x-30},{yt+36} Q{x-14},{yt+28} {x-4},{yt+38}", 3.5)
    if st == "messy": return S(f"M{x+w*.36},{yt+26} L{x+w*.5},{yt+18} L{x+w*.44},{yt+32} L{x+w*.58},{yt+30}", 3.5) + S(f"M{x-w*.38},{yt+28} L{x-w*.52},{yt+22} L{x-w*.44},{yt+36}", 3.5)
    if st == "slick": return S(f"M{x-34},{yt+36} Q{x-6},{yt+22} {x+30},{yt+34}", 4) + S(f"M{x-26},{yt+42} Q{x-2},{yt+32} {x+22},{yt+40}", 3)
    if st == "spikes": return S(f"M{x-34},{yt+34} L{x-26},{yt+44} L{x-16},{yt+34} L{x-6},{yt+46} L{x+4},{yt+34} L{x+14},{yt+44} L{x+24},{yt+34}", 3.5)
    if st == "bangs": return S(f"M{x-34},{yt+32} Q{x-30},{yt+46} {x-22},{yt+46} M{x-14},{yt+34} Q{x-10},{yt+48} {x-2},{yt+48} M{x+6},{yt+34} Q{x+10},{yt+48} {x+18},{yt+46}", 3.5)
    if st == "curl": return S(f"M{x-40},{yt+30} Q{x-62},{yt+10} {x-50},{yt-4} Q{x-38},{yt-10} {x-44},{yt+4}", 3.5)
    if st == "sprout": return (S(f"M{x-34},{yt+16} Q{x-40},{yt-6} {x-44},{yt-20}", 3.5)
                               + f'<path d="M{x-44},{yt-20} Q{x-66},{yt-30} {x-70},{yt-14} Q{x-56},{yt-6} {x-44},{yt-20} Z" fill="#7CCB8F" stroke="{INK}" stroke-width="3"/>'
                               + f'<path d="M{x-44},{yt-20} Q{x-30},{yt-38} {x-18},{yt-30} Q{x-26},{yt-16} {x-44},{yt-20} Z" fill="#7CCB8F" stroke="{INK}" stroke-width="3"/>')
    if st == "ahoge": return S(f"M{x+20},{yt-26} Q{x+44},{yt-62} {x+30},{yt-74} Q{x+18},{yt-80} {x+22},{yt-64}", 4)
    if st == "cowlick": return S(f"M{x+38},{yt+24} Q{x+58},{yt+8} {x+54},{yt-6} Q{x+48},{yt+8} {x+44},{yt+14}", 3.5)
    if st == "bow": return (f'<g transform="translate({x-46} {yt+26}) rotate(-14)"><path d="M0,0 L-20,-12 L-20,12 Z M0,0 L20,-12 L20,12 Z" fill="#FFB8CC" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>' + C(0, 0, 5, "#FFB8CC", 3) + "</g>")
    return ""

# ---------- 16유형 설정 ----------
# H 키 · wt 위쪽 폭 · wb 아래쪽 폭 · lean 위쪽 기울기 · box 각진 정도 · bulge 허리 볼록함
D = {
 "INTJ": dict(g="NT", b=dict(H=238, wt=118, wb=130, box=.35), eye="half", brow="raise", mouth="smirk", hair="", tilt=0),
 "INTP": dict(g="NT", b=dict(H=214, wt=124, wb=160, lean=-16, bulge=1.04), eye="look", brow="up", mouth="flat", hair="messy", tilt=-12),
 "ENTJ": dict(g="NT", b=dict(H=232, wt=170, wb=146, box=.55), eye="dot", brow="angry", mouth="smirk", hair="", tilt=5),
 "ENTP": dict(g="NT", b=dict(H=206, wt=146, wb=150, lean=12), eye="wink", brow="raise", mouth="tongue", hair="", tilt=12),
 "INFJ": dict(g="NF", b=dict(H=228, wt=128, wb=148), eye="closed", brow="", mouth="smile", hair="", tilt=0),
 "INFP": dict(g="NF", b=dict(H=212, wt=112, wb=172, lean=-4, bulge=1.06), eye="sparkle", brow="worry", mouth="w", hair="sprout", tilt=-6, blush=True),
 "ENFJ": dict(g="NF", b=dict(H=234, wt=150, wb=158, bulge=1.05), eye="happy", brow="", mouth="open", hair="", tilt=3, blush=True),
 "ENFP": dict(g="NF", b=dict(H=192, wt=152, wb=156, bulge=1.08), eye="star", brow="", mouth="open", hair="ahoge", tilt=-10, blush=True, jump=16),
 "ISTJ": dict(g="SJ", b=dict(H=236, wt=138, wb=142, box=.85), eye="glasses", brow="", mouth="flat", hair="", tilt=0),
 "ISFJ": dict(g="SJ", b=dict(H=208, wt=158, wb=178, bulge=1.06), eye="happy", brow="", mouth="smile", hair="", tilt=0, blush=True),
 "ESTJ": dict(g="SJ", b=dict(H=224, wt=164, wb=162, box=.9), eye="dot", brow="angry", mouth="whistle", hair="", tilt=0),
 "ESFJ": dict(g="SJ", b=dict(H=200, wt=156, wb=170, bulge=1.08), eye="sparkle", brow="", mouth="open", hair="bow", tilt=4, blush=True),
 "ISTP": dict(g="SP", b=dict(H=194, wt=164, wb=172, box=.3), eye="sleepy", brow="", mouth="flat", hair="cowlick", tilt=-5),
 "ISFP": dict(g="SP", b=dict(H=210, wt=120, wb=164, lean=-8, bulge=1.05), eye="closed", brow="", mouth="smile", hair="", tilt=-8, blush=True),
 "ESTP": dict(g="SP", b=dict(H=226, wt=170, wb=134, lean=6, box=.4), eye="sun", brow="", mouth="grin", hair="", tilt=8),
 "ESFP": dict(g="SP", b=dict(H=210, wt=152, wb=162, lean=12, bulge=1.06), eye="wink", brow="", mouth="open", hair="", tilt=12, blush=True),
}

def pose(t, pts, b, fx, ey, my):
    """팔·손·소품 (앞 그림, 뒤 그림)"""
    H = b["H"]; yt = BASE - H; ys = yt + H * .56
    lx, rx = edge_x(pts, ys, -1) + 3, edge_x(pts, ys, 1) - 3
    f, back = "", ""
    down = lambda: arm(lx, ys, lx - 18, ys + 44, 8, -1) + arm(rx, ys, rx + 18, ys + 44, 8, 1)
    if t == "INTJ":
        f += arm(lx, ys, lx - 18, ys + 46, 8, -1)
        px, py = rx + 20, ys - 4
        f += (f'<g transform="translate({px:.0f} {py:.0f}) rotate(8)"><rect x="-6" y="-34" width="70" height="88" rx="4" fill="{WH}" stroke="{INK}" stroke-width="4"/>'
              + S("M6,-20 L22,-20 M30,-20 L52,-20", 3) + S("M6,-4 L16,-4 M24,-4 L52,-4", 3) + S("M6,12 L44,12", 3)
              + S("M8,32 L16,40 L30,24", 4, sc="#C8382B") + S("M38,34 L52,34", 3) + "</g>")
        f += arm(rx, ys, rx + 16, ys + 4, 6, 1) + hand(rx + 16, ys + 4, 8)
        f += spark(52, 96, 10)
    elif t == "INTP":
        f += arm(rx, ys, fx + 22, my + 26, -14, 1) + hand(fx + 22, my + 24, 9)          # 턱 괴기
        f += arm(lx, ys, lx - 14, ys + 42, 8, -1)
        mx, my2 = lx - 20, ys + 46                                                       # 돋보기
        f += f'<circle cx="{mx-14:.0f}" cy="{my2-10:.0f}" r="15" fill="{WH}" stroke="{INK}" stroke-width="4.5"/>' + S(f"M{mx-3:.0f},{my2+1:.0f} L{mx+8:.0f},{my2+14:.0f}", 6) + hand(mx, my2, 8)
        f += qmark(232, 92, 1.2) + qmark(262, 130, .8) + spark(44, 92, 9)
    elif t == "ENTJ":
        f += arm(lx, ys, lx - 30, ys + 20, -4, -1) + arm(lx - 30, ys + 20, lx + 2, ys + 40, 0, -1) + hand(lx + 2, ys + 40, 7)   # 허리에 손
        hx, hy = rx + 34, ys - 62
        f += arm(rx, ys, hx, hy, 10, 1)
        f += (f'<g transform="translate({hx:.0f} {hy-8:.0f})"><path d="M-20,-34 L20,-34 L16,-6 Q0,6 -16,-6 Z" fill="{YEL}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
              + S("M-20,-28 Q-34,-26 -30,-14 Q-26,-8 -16,-10 M20,-28 Q34,-26 30,-14 Q26,-8 16,-10", 3.5) + S("M0,2 L0,10 M-10,12 L10,12", 4) + star(0, -20, 7, WH) + "</g>")
        f += hand(hx, hy, 9) + spark(hx + 30, hy - 40, 9) + spark(hx - 34, hy - 30, 7)
    elif t == "ENTP":
        f += arm(lx, ys, lx - 40, ys - 8, 10, -1) + hand(lx - 40, ys - 10, 9) + arm(rx, ys, rx + 40, ys - 8, 10, 1) + hand(rx + 40, ys - 10, 9)
        bx, by = 62, 86                                                                    # 전구
        f += (f'<g transform="translate({bx} {by}) rotate(12)"><path d="M0,-26 C18,-26 26,-12 22,0 C19,9 12,12 11,20 L-11,20 C-12,12 -19,9 -22,0 C-26,-12 -18,-26 0,-26 Z" fill="{YEL}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
              + S("M-9,26 L9,26 M-7,32 L7,32", 4) + S("M-7,4 L-2,12 L4,2 L8,10", 3) + "</g>")
        f += S(f"M{bx-30},{by-30} L{bx-40},{by-40} M{bx},{by-36} L{bx},{by-50} M{bx+30},{by-30} L{bx+40},{by-40}", 3.5)
        f += qmark(262, 118, 1.0)
    elif t == "INFJ":
        hx, hy = fx, ys + 34
        f += arm(lx, ys, hx - 16, hy, 10, -1) + arm(rx, ys, hx + 16, hy, 10, 1)
        f += f'<circle cx="{hx}" cy="{hy-18}" r="20" fill="#FFF6C2" stroke="{INK}" stroke-width="4"/>' + star(hx, hy - 18, 9, YEL) + hand(hx - 16, hy, 8) + hand(hx + 16, hy, 8)
        f += f'<path d="M244,74 A26,26 0 1 0 262,116 A20,20 0 1 1 244,74 Z" fill="{YEL}" stroke="{INK}" stroke-width="3.5"/>' + spark(48, 100, 8) + spark(270, 150, 7)
    elif t == "INFP":
        f += arm(lx, ys, lx - 16, ys + 42, 8, -1)
        hx, hy = rx + 6, ys - 30
        f += arm(rx, ys, hx, hy, -12, 1)
        f += S(f"M{hx},{hy} Q{hx+6},{hy-30} {hx+2},{hy-52}", 4, sc="#2E8B57")
        f += "".join(f'<ellipse cx="{hx+2+10*math.cos(a):.1f}" cy="{hy-60+10*math.sin(a):.1f}" rx="8" ry="8" fill="#FFB8CC" stroke="{INK}" stroke-width="3"/>' for a in [i * math.pi * 2 / 5 for i in range(5)])
        f += C(hx + 2, hy - 60, 6, YEL, 3) + hand(hx, hy, 8)
        f += (S("M40,150 Q30,150 30,140 Q30,128 44,128 Q48,116 62,120 Q74,114 80,128 Q92,128 90,140 Q90,150 80,150 Z", 3.5, WH)) + heart(258, 210, .55)
    elif t == "ENFJ":
        hx, hy = rx + 24, ys - 70
        f += arm(rx, ys, hx, hy, 10, 1)
        f += "".join(S(f"M{hx},{hy} L{hx+18*math.cos(a):.1f},{hy+18*math.sin(a):.1f}", 4, sc=c) for a, c in zip([i * math.pi / 5 for i in range(10)], ["#FF96A0", YEL] * 5))
        f += C(hx, hy, 9, "#FF96A0", 3)
        f += arm(lx, ys, lx - 22, ys + 22, 4, -1)
        fx2, fy2 = lx - 26, ys + 24                                                        # 응원 깃발
        f += S(f"M{fx2},{fy2+18} L{fx2},{fy2-60}", 4) + f'<path d="M{fx2},{fy2-60} L{fx2-46},{fy2-46} L{fx2},{fy2-30} Z" fill="#FFB8CC" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>' + heart(fx2 - 16, fy2 - 46, .32, WH) + hand(fx2, fy2, 9)
    elif t == "ENFP":
        f += arm(lx, ys, lx - 34, ys - 76, 12, -1) + hand(lx - 34, ys - 80, 9) + arm(rx, ys, rx + 34, ys - 76, 12, 1) + hand(rx + 34, ys - 80, 9)
        f += "".join(f'<rect x="{x}" y="{y}" width="13" height="7" rx="1" fill="{c}" stroke="{INK}" stroke-width="2" transform="rotate({r} {x} {y})"/>'
                     for x, y, c, r in [(28, 56, "#FFB8CC", 20), (262, 46, YEL, -25), (30, 196, "#AFD6FF", 40), (270, 186, "#FFCB94", -15), (258, 244, "#D3C2FF", 30), (22, 136, YEL, -30)])
        f += spark(272, 118, 11) + spark(30, 96, 9)
    elif t == "ISTJ":
        hx, hy = fx, ys + 30
        f += arm(lx, ys, hx - 24, hy + 8, 10, -1) + arm(rx, ys, hx + 24, hy + 8, 10, 1)
        f += (f'<g transform="translate({hx:.0f} {hy:.0f}) rotate(-3)"><rect x="-34" y="-22" width="68" height="74" rx="5" fill="#D9B98A" stroke="{INK}" stroke-width="4"/>'
              f'<rect x="-27" y="-12" width="54" height="58" fill="{WH}" stroke="{INK}" stroke-width="3"/><rect x="-12" y="-28" width="24" height="12" rx="3" fill="#888" stroke="{INK}" stroke-width="3"/>'
              + "".join(S(f"M-20,{y} L-15,{y+5} L-7,{y-4}", 3, sc="#C8382B") + S(f"M0,{y} L20,{y}", 3) for y in (0, 16, 32)) + "</g>")
        f += hand(hx - 24, hy + 8, 8) + hand(hx + 24, hy + 8, 8)
    elif t == "ISFJ":
        f += arm(lx, ys, fx - 26, ys + 44, 10, -1) + arm(rx, ys, fx + 26, ys + 44, 10, 1)
        mx, myy = fx - 26, ys + 26
        f += (f'<rect x="{mx}" y="{myy}" width="52" height="46" rx="8" fill="{WH}" stroke="{INK}" stroke-width="4.5"/>' + S(f"M{mx+52},{myy+12} Q{mx+70},{myy+14} {mx+68},{myy+26} Q{mx+66},{myy+38} {mx+52},{myy+36}", 4.5)
              + f'<path d="M{mx+8},{myy+10} L{mx+44},{myy+10}" stroke="#FFCB94" stroke-width="7" stroke-linecap="round"/>' + S(f"M{mx+16},{myy-8} Q{mx+10},{myy-15} {mx+17},{myy-21} M{mx+36},{myy-8} Q{mx+30},{myy-15} {mx+37},{myy-21}", 3.5))
        f += heart(252, 120, .7)
        back += f'<ellipse cx="{CX + b.get("lean",0)}" cy="{yt-50}" rx="46" ry="11" fill="none" stroke="{YEL}" stroke-width="9"/><ellipse cx="{CX + b.get("lean",0)}" cy="{yt-50}" rx="46" ry="11" fill="none" stroke="{INK}" stroke-width="2.5"/>'
    elif t == "ESTJ":
        f += arm(lx, ys, lx - 32, ys + 18, -4, -1) + arm(lx - 32, ys + 18, lx + 2, ys + 40, 0, -1) + hand(lx + 2, ys + 40, 7)
        hx, hy = rx + 34, ys - 16
        f += arm(rx, ys, hx, hy, -4, 1) + hand(hx, hy, 9) + S(f"M{hx+8},{hy-4} L{hx+24},{hy-8}", 5)
        f += S(f"M{hx+22},{hy-24} L{hx+30},{hy-32} M{hx+28},{hy-10} L{hx+38},{hy-11} M{hx+24},{hy+6} L{hx+32},{hy+12}", 3.5)
    elif t == "ESFJ":
        hx, hy = rx + 26, ys - 56
        f += arm(rx, ys, hx, hy, 10, 1) + hand(hx, hy, 9) + S(f"M{hx+16},{hy-18} Q{hx+24},{hy-8} {hx+18},{hy+4} M{hx+26},{hy-26} Q{hx+36},{hy-10} {hx+28},{hy+8}", 3)
        gx, gy = lx - 30, ys + 22
        f += arm(lx, ys, gx + 14, gy + 14, 6, -1)
        f += (f'<rect x="{gx-22}" y="{gy-10}" width="48" height="40" rx="3" fill="#FFB8CC" stroke="{INK}" stroke-width="4"/>' + S(f"M{gx+2},{gy-10} L{gx+2},{gy+30}", 5, sc=YEL)
              + S(f"M{gx+2},{gy-10} Q{gx-14},{gy-28} {gx-4},{gy-12} M{gx+2},{gy-10} Q{gx+18},{gy-28} {gx+8},{gy-12}", 3.5) + hand(gx + 14, gy + 14, 8))
        f += heart(56, 96, .55) + heart(250, 210, .45)
    elif t == "ISTP":
        hx, hy = rx + 4, ys - 44
        f += arm(rx, ys, hx, hy, 14, 1) + S(f"M{hx-8},{hy+6} L{hx+40},{hy-46}", 8) + f'<path d="M{hx+34},{hy-58} Q{hx+48},{hy-70} {hx+58},{hy-58} L{hx+50},{hy-54} L{hx+52},{hy-46} L{hx+44},{hy-44} Q{hx+30},{hy-44} {hx+34},{hy-58} Z" fill="#C9CCD3" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>' + hand(hx, hy, 9)
        f += arm(lx, ys, lx - 12, ys + 40, 6, -1) + hand(lx - 12, ys + 42, 8)
        ex = CX + b.get("lean", 0)
        el = edge_x(pts, ey + 10, -1)
        f += S(f"M{el-2},{ey+16} Q{el-20},{ey+40} {el-14},{ey+76}", 2.5) + C(el - 2, ey + 10, 7, WH, 3)
    elif t == "ISFP":
        hx, hy = rx + 22, ys - 40
        f += arm(rx, ys, hx, hy, 10, 1) + S(f"M{hx},{hy} L{hx+26},{hy-40}", 5, sc="#B08050") + f'<path d="M{hx+22},{hy-36} Q{hx+40},{hy-58} {hx+34},{hy-62} Q{hx+20},{hy-52} {hx+22},{hy-36} Z" fill="#FF96A0" stroke="{INK}" stroke-width="3"/>' + hand(hx, hy, 8)
        px, py = lx - 22, ys + 28
        f += arm(lx, ys, px + 10, py, 6, -1)
        f += (f'<path d="M{px-40},{py} C{px-40},{py-26} {px+10},{py-30} {px+20},{py-10} C{px+26},{py+4} {px+10},{py+6} {px+6},{py+14} C{px+2},{py+26} {px-40},{py+24} {px-40},{py} Z" fill="#F3DDB8" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
              + C(px - 26, py - 6, 5, "#FF96A0") + C(px - 12, py - 14, 5, YEL) + C(px + 2, py - 12, 5, "#7FB5F0") + C(px - 26, py + 10, 5, "#7CCB8F") + hand(px + 10, py, 8))
        f += f'<path d="M{fx+30},{my-6} q8,-4 14,2 q-4,8 -14,6 z" fill="#7FB5F0" opacity=".85"/>'
    elif t == "ESTP":
        f += arm(lx, ys, lx - 18, ys + 40, 6, -1)
        hx, hy = rx + 26, ys - 28
        f += arm(rx, ys, hx, hy, -8, 1) + f'<rect x="{hx-10}" y="{hy-10}" width="22" height="24" rx="7" fill="{WH}" stroke="{INK}" stroke-width="4"/>' + S(f"M{hx-4},{hy-10} Q{hx-4},{hy-30} {hx+4},{hy-32} Q{hx+9},{hy-28} {hx+7},{hy-10}", 4, WH)
        back += (f'<rect x="{CX-80}" y="{BASE+12}" width="160" height="12" rx="6" fill="{YEL}" stroke="{INK}" stroke-width="4"/>' + C(CX - 52, BASE + 30, 7, WH, 4) + C(CX + 52, BASE + 30, 7, WH, 4))
        f += S("M10,236 L44,236 M4,258 L48,258 M16,280 L46,280", 4)
    elif t == "ESFP":
        f += arm(lx, ys, lx - 30, ys - 70, 12, -1) + hand(lx - 30, ys - 74, 9)
        hx, hy = fx + 34, my + 26
        f += arm(rx, ys, hx + 6, hy + 4, 6, 1)
        f += S(f"M{hx+6},{hy+4} L{hx-8},{hy-14}", 7) + C(hx - 14, hy - 22, 11, "#C9CCD3", 4) + S(f"M{hx-22},{hy-24} L{hx-6},{hy-20} M{hx-18},{hy-30} L{hx-10},{hy-14}", 2) + hand(hx + 6, hy + 4, 8)
        f += note(250, 96, 1.1) + note(36, 196, .9) + spark(266, 166, 9) + spark(60, 64, 8)
    else:
        f += down()
    return f, back

def svg(t, uid=None, crop=False):
    d = D[t]; b = d["b"]; col = GC[d["g"]]; uid = uid or t
    pts = body_pts(b, sum(map(ord, t)))
    jump = d.get("jump", 0)
    H = b["H"]; yt = BASE - H; lean = b.get("lean", 0)
    fx = CX + lean * .55; ey = yt + H * .30 + 8; my = ey + 28; sp = max(18, min(26, b["wt"] * .17))
    body = spline(pts)
    face = eyes(d["eye"], fx, ey, sp) + brows(d["brow"], fx, ey, sp) + mouth(d["mouth"], fx, my) + (blush(fx, my - 6, sp) if d.get("blush") else "")
    ft = ""
    if not jump:
        fl, fr = CX - b["wb"] * .2, CX + b["wb"] * .2
        ft = S(f"M{fl-16},{BASE-4} Q{fl-4},{BASE+16} {fl+12},{BASE-2}", 5, WH) + S(f"M{fr-12},{BASE-2} Q{fr+4},{BASE+16} {fr+16},{BASE-4}", 5, WH)
    else:
        ft = S(f"M{CX-40},{BASE+22} Q{CX-28},{BASE+30} {CX-16},{BASE+22} M{CX+16},{BASE+22} Q{CX+28},{BASE+30} {CX+40},{BASE+22}", 3.5)
    capg = cap(CX + lean, yt - 14, max(.86, min(1.08, b["wt"] / 150)), d["tilt"])
    front, back = pose(t, pts, b, fx, ey, my)
    defs = (f'<defs><filter id="w1{uid}" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="2" seed="{len(t)+ord(t[1])}"/><feDisplacementMap in="SourceGraphic" scale="4.5"/></filter>'
            f'<filter id="w2{uid}" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves="2" seed="9"/><feDisplacementMap in="SourceGraphic" scale="6"/></filter></defs>')
    fill = f'<path d="{body}" fill="{col}" transform="translate(9 7) rotate(1.5 150 200)" filter="url(#w2{uid})"/>'
    ghost = f'<g filter="url(#w2{uid})" opacity=".35">{S(body, 2.2)}</g>'
    hairg = hair(d["hair"], CX + lean, yt, b["wt"])
    main = f'<g filter="url(#w1{uid})">{back}{S(body, 5.5)}{ft}{hairg}{capg}{face}{front}</g>'
    tr = f' transform="translate(0 {-jump})"' if jump else ""
    if crop:   # 학사모~얼굴만 정사각형으로 (첫 화면 주기율표 칸)
        x0, y0 = CX + lean * .7 - 92, yt - 52 - jump
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.0f} {y0:.0f} 184 184" width="184" height="184">{defs}<g{tr}>{fill}{ghost}{main}</g></svg>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 340" width="300" height="340">{defs}<g{tr}>{fill}{ghost}{main}</g></svg>'

ORDER = ["INTJ", "INTP", "ENTJ", "ENTP", "INFJ", "INFP", "ENFJ", "ENFP", "ISTJ", "ISFJ", "ESTJ", "ESFJ", "ISTP", "ISFP", "ESTP", "ESFP"]

def sheet(outdir):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from common import load, ROOT
    T = load("types"); FONT = "file://" + os.path.join(ROOT, "tools", "fonts")
    cells = "".join(f'<div class="c" style="--c:{GC[D[t]["g"]]}">{svg(t)}<b>{t}</b><small>{T[t]["nick"]}</small></div>' for t in ORDER)
    html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:P;font-weight:800 900;src:url({FONT}/Pretendard-ExtraBold.ttf)}}@font-face{{font-family:P;font-weight:700;src:url({FONT}/Pretendard-Bold.ttf)}}
body{{margin:0;width:1400px;background:#F6F3EA;font-family:P;color:#191917;padding:36px 46px;box-sizing:border-box;background-image:linear-gradient(#e8e2d2 1px,transparent 1px);background-size:100% 34px}}
h1{{font-size:34px;font-weight:900;margin:0 0 6px}}p.s{{font-size:19px;font-weight:700;color:#625D51;margin:0 0 24px}}
.g{{display:grid;grid-template-columns:repeat(4,300px);gap:24px 26px}}.c{{background:#FFFEF9;border:2.5px solid #191917;box-shadow:6px 6px 0 #191917;padding:10px 0 16px;text-align:center}}
.c svg{{width:270px;height:306px;display:block;margin:0 auto}}.c b{{display:inline-block;font-size:32px;font-weight:900;padding:0 6px;background:linear-gradient(transparent 55%,var(--c) 55%)}}.c small{{display:block;font-size:17px;font-weight:800;color:#625D51;margin-top:4px}}
</style></head><body><h1>MBTI 연구생 낙서 캐릭터 16종</h1><p class="s">같은 종족(학사모 쓴 말랑 연구생) · 키·폭·기울기·머리 모양이 유형마다 다름 · 줄마다 NT 보라 · NF 민트 · SJ 하늘 · SP 살구</p>
<div class="g">{cells}</div></body></html>'''
    p = os.path.join(outdir, "sheet.html"); open(p, "w", encoding="utf-8").write(html)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium") if os.path.exists("/opt/pw-browsers/chromium") else pw.chromium.launch()
        pg = br.new_page(viewport={"width": 1400, "height": 900}, device_scale_factor=1)
        pg.goto("file://" + p); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(200)
        pg.screenshot(path=os.path.join(outdir, "sheet.png"), full_page=True); br.close()

def raster(out):
    """사이트용 고해상도 WebP (2026-11-13 운영자 '캐릭터 화질이 깨져 보여'): 아이폰 사파리는 흔들림 필터가 든 SVG를
    1배 해상도로 그려 뭉개짐 → 크롬으로 미리 2~3배 크기 그림을 만들어 씀. 전신 600×680, 얼굴 192×192 (투명 배경)"""
    import io
    from PIL import Image
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium") if os.path.exists("/opt/pw-browsers/chromium") else pw.chromium.launch()
        for sub, w, h, scale in [("", 300, 340, 2), ("face", 184, 184, 192 / 184)]:
            pg = br.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
            for t in ORDER:
                pg.goto("file://" + os.path.join(out, sub, f"{t}.svg")); pg.wait_for_timeout(80)
                png = pg.screenshot(omit_background=True, clip={"x": 0, "y": 0, "width": w, "height": h})
                Image.open(io.BytesIO(png)).save(os.path.join(out, sub, f"{t}.webp"), "WEBP", quality=90, method=6)
            pg.close()
        br.close()

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "sheet":
        sheet(sys.argv[2])
    else:
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        out = os.path.join(root, "img", "char"); os.makedirs(out, exist_ok=True)
        os.makedirs(os.path.join(out, "face"), exist_ok=True)
        for t in ORDER:
            open(os.path.join(out, f"{t}.svg"), "w", encoding="utf-8").write(svg(t))
            open(os.path.join(out, "face", f"{t}.svg"), "w", encoding="utf-8").write(svg(t, crop=True))
        raster(out)
        print(len(ORDER), "개 + 얼굴 (svg + webp) →", out)

