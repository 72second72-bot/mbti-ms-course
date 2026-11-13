# -*- coding: utf-8 -*-
"""도장 SVG (2026-11-13 운영자 '동그라미 도장이 도장 같지 않다' → B·C 섞기로 결정).
사이트·og 카드는 seal2(B 사각 직인), 저장 이미지(공유 카드)는 js/stamp.js drawRubber(C 고무 도장), 학위증은 drawSeal(B).
진짜 인주처럼: 잉크가 군데군데 빠진 점(feTurbulence 구멍) + 가장자리 번짐(흔들림) + 살짝 기울임.
  seal  : 사각 직인(음각) — 붉은 네모에 글자를 파낸 모양(글자 자리는 종이가 비침), 2×2 네 글자
  seal2 : 사각 직인(양각) — 붉은 테두리 + 붉은 글자 2×2
  rubber: 고무 도장(서류 결재) — 두 줄 테두리 직사각형, 위 작은 줄 · 가운데 큰 글자 · 아래 날짜
"""
import html, re

RED = "#C8382B"

def _ink(uid, seed):
    return (f'<filter id="ink{uid}" x="-8%" y="-8%" width="116%" height="116%">'
            f'<feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves="2" seed="{seed}" result="n"/>'
            f'<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -11 7.6" result="h"/>'
            f'<feComposite in="SourceGraphic" in2="h" operator="in" result="s"/>'
            f'<feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="{seed+5}" result="b"/>'
            f'<feColorMatrix in="b" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .9 .5" result="bl"/>'
            f'<feComposite in="s" in2="bl" operator="in" result="s2"/>'
            f'<feTurbulence type="fractalNoise" baseFrequency="0.06" numOctaves="2" seed="{seed+9}" result="w"/>'
            f'<feDisplacementMap in="s2" in2="w" scale="2.6" xChannelSelector="R" yChannelSelector="G"/></filter>')

def chars4(text):
    t = text.replace(" ", "").replace("<br>", "")
    return (t + "    ")[:4]

def seal(text, size=120, rot=-5, uid="a", seed=3, color=RED):
    c = chars4(text)
    pos = [(36, 54), (84, 54), (36, 100), (84, 100)]   # 가로로 읽기: 위 두 글자 → 아래 두 글자 (옛 직인의 세로 순서는 헷갈려서)
    txt = "".join(f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Pretendard Variable,Pretendard,sans-serif" font-weight="900" font-size="44" fill="#000">{html.escape(ch)}</text>' for ch, (x, y) in zip(c, pos))
    mask = f'<mask id="m{uid}"><rect width="120" height="120" fill="#fff"/><rect x="15" y="15" width="90" height="90" rx="3" fill="none" stroke="#000" stroke-width="2.2"/>{txt}</mask>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="{size}" height="{size}" class="stamp-svg"><defs>{_ink(uid, seed)}{mask}</defs>'
            f'<g transform="rotate({rot} 60 60)" filter="url(#ink{uid})"><rect x="8" y="8" width="104" height="104" rx="7" fill="{color}" mask="url(#m{uid})"/></g></svg>')

def lines(text):
    L = [re.sub(r"<[^>]+>", "", x).strip() for x in re.split(r"<br\s*/?>|\n", text)]
    L = [x for x in L if x]
    if len(L) == 1 and len(L[0].replace(" ", "")) >= 3:
        t = L[0]
        L = [t[:t.index(" ")], t[t.index(" ") + 1:]] if " " in t else [t[:(len(t) + 1) // 2], t[(len(t) + 1) // 2:]]
    return [x.replace(" ", "") for x in L]

def seal2(text, size=120, rot=-6, uid="b", seed=5, color=RED):
    """B 사각 직인(양각) — js/stamp.js sealSVG와 같은 배치"""
    L = lines(text); n = len(L); mx = max(len(x) for x in L); A, S = 16, 88; rh = S / n; fs = min(rh * .9, S / mx * .92)
    txt = "".join(f'<text x="{A + (i + .5) * S / len(w):.1f}" y="{A + (r + .5) * rh + fs * .36:.1f}">{html.escape(ch)}</text>' for r, w in enumerate(L) for i, ch in enumerate(w))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="{size}" height="{size}" class="stamp-svg"><defs>{_ink(uid, seed)}</defs>'
            f'<g transform="rotate({rot} 60 60)" filter="url(#ink{uid})" fill="{color}"><rect x="9" y="9" width="102" height="102" rx="8" fill="none" stroke="{color}" stroke-width="7"/>'
            f'<g font-family="Pretendard Variable,Pretendard,P,sans-serif" font-weight="900" font-size="{fs:.1f}" text-anchor="middle">{txt}</g></g></svg>')

def rubber(text, top="MBTI 석사과정", bottom="2026. 11. 13.", w=190, rot=-7, uid="c", seed=8, color=RED):
    t = html.escape(text.replace("<br>", " "))
    fs = 40 if len(t) <= 5 else 34
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 104" width="{w}" height="{w*104/200:.0f}" class="stamp-svg"><defs>{_ink(uid, seed)}</defs>'
            f'<g transform="rotate({rot} 100 52)" filter="url(#ink{uid})" fill="{color}" font-family="Pretendard Variable,Pretendard,sans-serif" text-anchor="middle">'
            f'<rect x="6" y="6" width="188" height="92" rx="5" fill="none" stroke="{color}" stroke-width="5"/><rect x="13" y="13" width="174" height="78" rx="2" fill="none" stroke="{color}" stroke-width="1.8"/>'
            f'<text x="100" y="33" font-size="14" font-weight="800" letter-spacing="3">{html.escape(top)}</text>'
            f'<line x1="26" y1="40" x2="174" y2="40" stroke="{color}" stroke-width="1.6"/><line x1="26" y1="72" x2="174" y2="72" stroke="{color}" stroke-width="1.6"/>'
            f'<text x="100" y="{56+fs*0.35:.0f}" font-size="{fs}" font-weight="900" letter-spacing="2">{t}</text>'
            f'<text x="100" y="86" font-size="11.5" font-weight="800" letter-spacing="2">{html.escape(bottom)}</text></g></svg>')
