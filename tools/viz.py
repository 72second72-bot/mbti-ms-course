# -*- coding: utf-8 -*-
"""정적 페이지용 그림(SVG) 부품: 육각 레이더, 인지 기능 순서, 궁합 점수 (js/match.js score()와 같은 계산)"""
import math
from common import esc, TYPES, group

def radar(stats, hl="var(--hl-y)", size=300):
    """stats = {"사교력":7,...} (1~10). 축 6개 육각 레이더. 눈금 띠를 번갈아 칠하고 면은 반투명이라 눈금이 비쳐 보임 (js/charts.js와 같은 모양)"""
    keys=list(stats); n=len(keys); c=size/2; R=size*0.34
    pt=lambda i,r:(c+r*math.sin(2*math.pi*i/n), c-r*math.cos(2*math.pi*i/n))
    ring=lambda r:" ".join(f"{x:.1f},{y:.1f}" for x,y in (pt(i,r) for i in range(n)))
    bands="".join(f'<polygon points="{ring(R*k/5)}" fill="{"var(--band)" if k%2 else "var(--paper)"}" stroke="none"/>' for k in (5,4,3,2,1))
    grid="".join(f'<polygon points="{ring(R*k/5)}" fill="none" stroke="var(--grid)" stroke-width="{1.6 if k==5 else 1}"/>' for k in range(1,6))
    spokes="".join(f'<line x1="{c}" y1="{c}" x2="{pt(i,R)[0]:.1f}" y2="{pt(i,R)[1]:.1f}" stroke="var(--grid)"/>' for i in range(n))
    vals=[pt(i,R*stats[k]/10) for i,k in enumerate(keys)]
    poly=" ".join(f"{x:.1f},{y:.1f}" for x,y in vals)
    dots="".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="var(--paper)" stroke="var(--ink)" stroke-width="2"><title>{esc(k)} {stats[k]}</title></circle>' for (x,y),k in zip(vals,keys))
    labels="".join(f'<text x="{pt(i,R+30)[0]:.1f}" y="{pt(i,R+30)[1]+5:.1f}" text-anchor="middle" font-size="13.5" font-weight="800" fill="var(--ink)">{esc(k)} <tspan fill="var(--sub)" font-weight="700">{stats[k]}</tspan></text>' for i,k in enumerate(keys))
    return f'<svg class="radar" viewBox="0 0 {size} {size}" role="img" aria-label="능력치 그래프">{bands}{grid}{spokes}<polygon points="{poly}" fill="{hl}" fill-opacity=".6" stroke="var(--ink)" stroke-width="2.2" stroke-linejoin="round"/>{dots}{labels}</svg>'

def radar_mini(stats, size=60):
    """목록 카드용 작은 레이더 (글자 없음, 유형마다 모양이 달라 한눈에 구분)"""
    keys=list(stats); n=len(keys); c=size/2; R=size*0.44
    pt=lambda i,r:(c+r*math.sin(2*math.pi*i/n), c-r*math.cos(2*math.pi*i/n))
    ring=lambda r:" ".join(f"{x:.1f},{y:.1f}" for x,y in (pt(i,r) for i in range(n)))
    poly=" ".join(f"{x:.1f},{y:.1f}" for x,y in (pt(i,R*stats[k]/10) for i,k in enumerate(keys)))
    spokes="".join(f'<line x1="{c}" y1="{c}" x2="{pt(i,R)[0]:.1f}" y2="{pt(i,R)[1]:.1f}" stroke="var(--grid)" stroke-width=".8"/>' for i in range(n))
    return (f'<svg class="mini" viewBox="0 0 {size} {size}" aria-hidden="true"><polygon points="{ring(R)}" fill="var(--band)" stroke="var(--grid)" stroke-width="1.2"/>'
            f'<polygon points="{ring(R*0.5)}" fill="none" stroke="var(--grid)" stroke-width=".8"/>{spokes}'
            f'<polygon points="{poly}" fill="var(--hl)" fill-opacity=".7" stroke="var(--ink)" stroke-width="1.6" stroke-linejoin="round"/></svg>')

def functions(t):
    """인지 기능 순서 [주, 부, 3차, 열등] 예: ENFP → Ne Fi Te Si"""
    E,J=t[0]=="E",t[3]=="J"; perc,judg=t[1],t[2]
    if E and J: dom,aux=judg+"e",perc+"i"
    elif E: dom,aux=perc+"e",judg+"i"
    elif J: dom,aux=perc+"i",judg+"e"
    else: dom,aux=judg+"i",perc+"e"
    opp={"N":"S","S":"N","T":"F","F":"T"}
    tert=opp[aux[0]]+dom[1]; inf=opp[dom[0]]+aux[1]
    return [x[0]+x[1] for x in (dom,aux,tert,inf)]

def _hash(s):
    x=7
    for ch in s: x=(x*31+ord(ch))%9973
    return x
def score(T,a,b):
    """js/match.js score()와 똑같이 계산 (바꾸면 두 곳 다)"""
    x,y=sorted([a,b]); s=72
    s+=9 if x[1]==y[1] else -4; s+=4 if x[0]!=y[0] else 1; s+=2 if x[2]!=y[2] else 3; s+=3 if x[3]!=y[3] else 1
    if y in T[x]["best"] or x in T[y]["best"]: s+=12
    if y in T[x]["worst"] or x in T[y]["worst"]: s-=13
    if x==y: s-=2
    s+=_hash(x+y)%7-3
    return max(52,min(98,s))
def heat_class(s): return "h5" if s>=90 else "h4" if s>=80 else "h3" if s>=70 else "h2" if s>=60 else "h1"
