# -*- coding: utf-8 -*-
"""유형 페이지 시각 요소 3가지 (2026-11-12 운영자 '조금 더 시각적으로 흥미로운 것'):
 student_card(t)  연구생 학생증 (학번·전공·주기능·바코드, 사진 자리 실루엣)
 day_chart(t,day) 하루 에너지 그래프 (하루 시간표 6칸을 시간 축 꺾은선으로, 에너지 높낮이는 J/P·E/I 규칙)
 constellation(t) 궁합 별자리 지도 (내 유형 가운데, 16유형을 둘레에, 찰떡=굵은 선·삐걱=점선)
"""
import math, hashlib
from common import esc, TYPES, GROUPS, group
GC={"NT":"var(--hl-v)","NF":"var(--hl-m)","SJ":"var(--hl-b)","SP":"var(--hl-o)"}

def _h(s): return int(hashlib.md5(s.encode()).hexdigest(),16)

def student_card(t, nick, func, no):
    g=group(t); h=_h("id"+t)
    bars="".join(f'<rect x="{x}" y="0" width="{w}" height="34"/>' for x,w in _barcode(h))
    return f'''<div class="idcard g-{g}" aria-label="{t} 연구생 학생증">
  <div class="id-top"><b>MBTI 석사과정 대학원</b><span>STUDENT ID</span></div>
  <div class="id-body">
    <div class="id-photo"><svg viewBox="0 0 80 96" aria-hidden="true"><rect width="80" height="96" fill="{GC[g]}"/><circle cx="40" cy="36" r="17" fill="#191917" opacity=".85"/><path d="M8 96c2-22 15-33 32-33s30 11 32 33z" fill="#191917" opacity=".85"/></svg><em>{t}</em></div>
    <dl>
      <div><dt>성명</dt><dd><b>{t}</b> 연구생</dd></div>
      <div><dt>학번</dt><dd>2026-{g}-{no:02d}</dd></div>
      <div><dt>전공</dt><dd>{GROUPS[g]} 성격학과</dd></div>
      <div><dt>별명</dt><dd>{esc(nick)}</dd></div>
      <div><dt>주무기</dt><dd>{func}</dd></div>
    </dl>
  </div>
  <div class="id-foot"><svg viewBox="0 0 220 34" class="id-bar" aria-hidden="true">{bars}</svg><div class="id-sign"><i>MBTI 석사과정 대학원장</i><svg viewBox="0 0 90 26" aria-hidden="true"><path d="M3 18c8-14 12 4 18-6s6 10 14 0 8-10 12 2 10-6 16-4 8 6 20-2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg></div></div>
  <span class="id-holo" aria-hidden="true"></span><span class="id-hole" aria-hidden="true"></span>
  <div class="stamp id-st">재학<br>인증</div>
</div>'''

def _barcode(h):
    out=[]; x=0
    while x<214:
        w=1+(h%3); h//=3; out.append((x,w)); x+=w+1+(h%3); h//=3
        if h<9: h=_h(str(h)+str(x))
    return out

def energy(t,hour):
    e=80-2.6*(hour-8) if t[3]=="J" else 38+2.9*(hour-8)
    if 12<=hour<=21: e+=10 if t[0]=="E" else -8
    if hour>=22 and t[0]=="I": e+=12
    if hour>=22 and t[3]=="P": e+=6
    return max(14,min(94,e))

def day_chart(t,day):
    W,H,L,R,TOP,BOT=640,250,44,20,34,46
    hrs=[int(a.split(":")[0])+int(a.split(":")[1])/60 for a,_ in day]
    X=lambda hr:L+(hr-6)/18*(W-L-R); Y=lambda e:TOP+(100-e)/100*(H-TOP-BOT)
    pts=[(X(hr),Y(energy(t,hr))) for hr in hrs]
    # 부드러운 선 (곡선 제어점)
    d=f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        cx=(x0+x1)/2; d+=f" C{cx:.1f},{y0:.1f} {cx:.1f},{y1:.1f} {x1:.1f},{y1:.1f}"
    area=d+f" L{pts[-1][0]:.1f},{H-BOT} L{pts[0][0]:.1f},{H-BOT} Z"
    grid="".join(f'<line x1="{X(h)}" y1="{TOP}" x2="{X(h)}" y2="{H-BOT}" class="dc-g"/><text x="{X(h)}" y="{H-BOT+18}" class="dc-t">{h}시</text>' for h in (6,9,12,15,18,21,24))
    dots="".join(f'<g class="dc-p"><circle cx="{x:.1f}" cy="{y:.1f}" r="13"/><text x="{x:.1f}" y="{y+4.5:.1f}">{i+1}</text></g>' for i,(x,y) in enumerate(pts))
    bands="".join(f'<rect x="{X(a)}" y="{TOP}" width="{X(b)-X(a)}" height="{H-TOP-BOT}" class="dc-b {c}"/><text x="{(X(a)+X(b))/2}" y="{TOP+14}" class="dc-bt">{n}</text>' for a,b,c,n in ((6,12,"m","아침"),(12,18,"d","낮"),(18,21,"e","저녁"),(21,24,"n","밤")))
    sun=f'<g class="dc-sun" transform="translate({X(12)},{TOP-2})"><circle r="9"/>{"".join(f'<line x1="0" y1="-13" x2="0" y2="-17" transform="rotate({a})"/>' for a in range(0,360,45))}</g>'
    moon=f'<path class="dc-moon" d="M{X(23)} {TOP-12}a10 10 0 1 0 9 14a8 8 0 1 1 -9 -14z"/>'
    pk=max(range(len(pts)),key=lambda i:-pts[i][1]); px,py=pts[pk]; px=min(max(px,L+40),W-R-40)
    peak=f'<g class="dc-pk"><rect x="{px-38}" y="{py+18}" width="76" height="20" rx="3"/><text x="{px}" y="{py+32}">에너지 최고</text></g>'
    svg=f'''<svg class="daychart" viewBox="0 0 {W} {H}" role="img" aria-label="{t} 하루 에너지 그래프">
  <text x="6" y="{TOP+8}" class="dc-y">높음</text><text x="6" y="{H-BOT}" class="dc-y">낮음</text>
  {bands}{grid}{sun}{moon}<path d="{area}" class="dc-a"/><path d="{d}" class="dc-l"/>{dots}{peak}</svg>'''
    lst="".join(f'<li><span class="dc-n">{i+1}</span><time>{esc(a)}</time>{esc(b)}</li>' for i,(a,b) in enumerate(day))
    return f'<div class="card dc-card g-{group(t)}"><p class="caption" style="margin:0 0 8px">그림 3. {t}의 하루 에너지 그래프 <span class="muted">(시간표의 번호와 같아요)</span></p>{svg}<ol class="dc-list">{lst}</ol></div>'

def constellation(t,score,best,worst,T):
    S=360; c=S/2; R=140
    order=sorted([x for x in TYPES if x!=t],key=lambda x:(["NT","NF","SJ","SP"].index(group(x)),TYPES.index(x)))
    pos={u:(c+R*math.cos(-math.pi/2+2*math.pi*i/len(order)),c+R*math.sin(-math.pi/2+2*math.pi*i/len(order))) for i,u in enumerate(order)}
    lines=""
    for u in order:
        x,y=pos[u]; cls="cs-best" if u in best else "cs-worst" if u in worst else "cs-mid"
        lines+=f'<line x1="{c}" y1="{c}" x2="{x:.1f}" y2="{y:.1f}" class="{cls}"/>'
    stars=""
    for u in order:
        x,y=pos[u]; s=score(T,t,u); r=6+(s-50)/50*9; cls="b" if u in best else "w" if u in worst else ""
        stars+=f'<a href="/match.html#{t}-{u}" class="cs-s {cls}"><title>{t} × {u}: {s}점</title><circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" style="fill:{GC[group(u)]}"/><text x="{x:.1f}" y="{y+(r+13 if y>c else -r-6):.1f}">{u}</text></a>'
    import random; rnd=random.Random(t)
    tw="".join(f'<circle cx="{rnd.uniform(4,S-4):.0f}" cy="{rnd.uniform(4,S-4):.0f}" r="{rnd.choice([.6,.8,1,1.4])}" class="cs-tw" style="animation-delay:{rnd.uniform(0,4):.1f}s"/>' for _ in range(70))
    return f'''<div class="card cs-card"><p class="caption" style="margin:0 0 6px">그림 4. {t}의 궁합 별자리 <span class="muted">(별이 클수록 잘 맞아요 · 누르면 자세한 궁합)</span></p>
<svg class="constel" viewBox="0 0 {S} {S}" role="img" aria-label="{t} 궁합 별자리"><rect width="{S}" height="{S}" rx="10" class="cs-sky"/>{tw}<circle cx="{c}" cy="{c}" r="{R}" class="cs-orbit"/>{lines}{stars}<circle cx="{c}" cy="{c}" r="30" class="cs-me" style="fill:{GC[group(t)]}"/><text x="{c}" y="{c+6}" class="cs-mt">{t}</text></svg>
<div class="cs-leg"><span><i class="lb"></i>찰떡</span><span><i class="lw"></i>삐걱</span><span><i class="lm"></i>보통</span></div></div>'''
