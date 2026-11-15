# -*- coding: utf-8 -*-
"""
오늘의 MBTI 생성기 (매일 GitHub Actions가 한국 시간 00시 직후 실행 → 커밋 → Vercel 자동 배포)
  python tools/build_daily.py             # 오늘(한국 시간)
  python tools/build_daily.py 2026-10-12  # 특정 날짜
만드는 것
  today/index.html, today/YYYY-MM-DD.html   오늘의 MBTI 웹 페이지 (검색용 + 보관)
  today/p1.jpg ~ p6.jpg                     인스타 게시물(넘겨 보기) 1080×1350
  today/story1.jpg, story2.jpg              인스타 스토리 1080×1920 (오늘 주제 요약 / 오늘의 밸런스 게임)
  today/post.json                           인스타 게시용 캡션·이미지 목록 (tools/post_daily.py가 읽음)
순서: 월~토 = data/insta_topics.json 주제 60개를 차례로, 일요일 = 유형 탐구(16유형 차례로)
"""
import os, sys, json, io, hashlib
from datetime import datetime, timedelta, date, timezone
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
T=load("types"); TOP=load("insta_topics"); BAL=load("balance")
F={w:os.path.join(FONTS,f"Pretendard-{w}.ttf") for w in ("Regular","Bold","ExtraBold")}
font=lambda w,s:ImageFont.truetype(F[w],s)
W,H,SH=1080,1350,1920
WEEK="월화수목금토일"
START=date.fromisoformat(SITE["start"])

def plan(d):
    """그날 올릴 내용: ('topic', 번호) 또는 ('type', 유형)"""
    n=(d-START).days
    if d.weekday()==6: return "type",TYPES[(n//7)%16]
    k=n-(n+START.weekday()+1)//7      # 일요일 뺀 날 수 (대략, 순환이라 어긋나도 문제 없음)
    return "topic",(k+SITE.get("topic_offset",0))%len(TOP)   # 앞 주제 몇 개는 첫날 묶음(tools/batch.py)으로 미리 올림

# ---------- 그리기 도구 (논문 종이 + 검은 잉크 + 형광펜) ----------
PAPER=(246,243,234); CARD=(255,254,249); INK=(25,25,23); SUB=(98,93,81); LINE=(214,207,190); MARK=(255,228,90); STAMP=(200,56,43)
HL={"y":(255,228,90),"p":(255,184,204),"m":(166,232,204),"b":(175,214,255),"v":(211,194,255),"o":(255,203,148)}   # 형광펜 6색 (사이트와 같음)
GHL={"NT":HL["v"],"NF":HL["m"],"SJ":HL["b"],"SP":HL["o"]}
_ic={}
def icon(im,name,cx,cy,size,bubble=None):
    """선 아이콘(tools/data/icons, 사이트 img/i를 그림으로 바꾼 것)을 붙임. bubble=형광펜 색이면 동그라미 위에"""
    if bubble:
        ImageDraw.Draw(im).ellipse((cx-size*0.95,cy-size*0.95,cx+size*0.95,cy+size*0.95),fill=bubble)
    k=(name,size)
    if k not in _ic: _ic[k]=Image.open(os.path.join(TOOLS,"data","icons",name+".png")).convert("RGBA").resize((int(size*1.1),int(size*1.1)),Image.LANCZOS)
    ic=_ic[k]; im.paste(ic,(int(cx-ic.width/2),int(cy-ic.height/2)),ic)
def art(im,x,y,w):
    a=Image.open(os.path.join(TOOLS,"data","art.png")).convert("RGBA"); a=a.resize((w,int(a.height*w/a.width)),Image.LANCZOS); im.paste(a,(x,y),a)
GC={"NT":(90,73,194),"NF":(29,130,87),"SJ":(38,89,194),"SP":(184,111,6)}
def wrap(dr,text,f,maxw):
    """띄어쓰기 기준 줄바꿈 (한 단어가 너무 길면 글자 단위)"""
    lines=[]; cur=""
    for word in text.split(" "):
        t=(cur+" "+word).strip()
        if dr.textlength(t,font=f)<=maxw: cur=t; continue
        if cur: lines.append(cur)
        cur=""
        for ch in word:
            if dr.textlength(cur+ch,font=f)>maxw: lines.append(cur); cur=ch
            else: cur+=ch
    if cur: lines.append(cur)
    return lines
def para(dr,xy,text,f,maxw,fill,gap=1.45,align="left",mark=False):
    mc=mark if isinstance(mark,tuple) else MARK
    x,y=xy
    for ln in wrap(dr,text,f,maxw):
        tw=dr.textlength(ln,font=f)
        lx=x+(maxw-tw)/2 if align=="center" else x
        if mark: dr.rectangle((lx-6,y+f.size*0.62,lx+tw+6,y+f.size*1.18),fill=mc)
        dr.text((lx,y),ln,font=f,fill=fill); y+=int(f.size*gap)
    return y
def center(dr,y,text,f,fill,w=W):
    dr.text(((w-dr.textlength(text,font=f))/2,y),text,font=f,fill=fill)
def right(dr,x,y,text,f,fill): dr.text((x-dr.textlength(text,font=f),y),text,font=f,fill=fill)
def stamp(im,cx,cy,r,lines,size=34,angle=-14):
    """도장 = 라벨 스티커 (2026-11-15 운영자 C안, 사이트 js/stamp.js와 같은 모양): 노란 형광펜 + 검은 테두리·그림자 + 빨간 체크(진행 중이면 점 셋),
    폭은 글자에 맞춤. 예전 동그라미 자리(가운데 cx,cy · 반지름 r)에서 오른쪽 끝을 cx+r에 맞추고 세로 가운데는 cy"""
    t=" ".join(x.strip() for x in lines if x.strip()); k=2; fs=int(r*.42)*k
    f=font("ExtraBold",fs); tw=ImageDraw.Draw(im).textlength(t,font=f)
    ic=int(fs*1.25); padL=int(fs*.42); gap=int(fs*.32); padR=int(fs*.6); h=int(fs*1.9); sh=int(fs*.16); rad=int(fs*.24); bw=max(2,int(fs*.09))
    w=int(padL+ic+gap+tw+padR)
    s=Image.new("RGBA",(w+sh+6,h+sh+6),(0,0,0,0)); d=ImageDraw.Draw(s)
    d.rounded_rectangle((sh+2,sh+2,sh+2+w,sh+2+h),radius=rad,fill=INK)
    d.rounded_rectangle((2,2,2+w,2+h),radius=rad,fill=HL["y"],outline=INK,width=bw)
    icx,icy=2+padL+ic/2,2+h/2
    d.ellipse((icx-ic/2,icy-ic/2,icx+ic/2,icy+ic/2),fill=STAMP)
    u=ic/20
    if t.endswith("중"):
        for kk in (-1,0,1): d.ellipse((icx+kk*4.5*u-1.7*u,icy-1.7*u,icx+kk*4.5*u+1.7*u,icy+1.7*u),fill=(255,255,255))
    else: d.line([(icx-4.4*u,icy+.2*u),(icx-1.4*u,icy+3.2*u),(icx+4.4*u,icy-3.1*u)],fill=(255,255,255),width=max(2,int(2.4*u)),joint="curve")
    d.text((2+padL+ic+gap,icy+fs*.04),t,font=f,fill=INK,anchor="lm")
    s=s.resize((s.width//k,s.height//k),Image.LANCZOS).rotate(4,resample=Image.BICUBIC,expand=True)
    x=min(cx+r,im.width-34)-s.width; im.paste(s,(int(x),int(cy-s.height/2)),s)

def tape(im,cx,cy,text,size=30,angle=3,color=(255,228,90,218),end="zig"):
    """마스킹 테이프 꼬리표 (2026-11-15 운영자 '추천 조합', 사이트 js/stamp.js drawTape와 같은 모양): 반투명 노랑 + 양 끝 톱니, 가운데 (cx,cy).
    결과 인증이 아닌 정보 꼬리표에만 씀 (나머지 장식 도장은 없앰)"""
    k=2; fs=size*k; f=font("ExtraBold",fs); tw=ImageDraw.Draw(im).textlength(text,font=f)
    w=int(tw+fs*1.4); h=int(fs*1.75); z=fs*.22; m=int(fs*.4)
    if len(color)==3: color=tuple(color)+(225,)
    if end=="tear":   # 오른쪽만 찢긴 끝, 왼쪽은 비스듬히 자름 (사이트 js/stamp.js와 같은 종류)
        import math
        pts=[(m+z*.4,m),(m+w,m)]+[(m+w-z*(.2+.8*abs(math.sin(i*2.3))),m+h*i/9) for i in range(1,10)]+[(m,m+h)]
    else:
        pts=[(m,m),(m+w,m)]+[(m+w-(z if i%2 else 0),m+h*i/6) for i in range(1,7)]+[(m,m+h)]+[(m+(z if i%2 else 0),m+h*i/6) for i in range(5,-1,-1)]
    s=Image.new("RGBA",(w+2*m,h+2*m),(0,0,0,0))
    ImageDraw.Draw(s).polygon([(a,b+fs*.07) for a,b in pts],fill=(0,0,0,46)); s=s.filter(ImageFilter.GaussianBlur(fs*.07))
    t=Image.new("RGBA",s.size,(0,0,0,0)); d=ImageDraw.Draw(t); d.polygon(pts,fill=color)
    d.text((m+w/2,m+h/2+fs*.04),text,font=f,fill=INK,anchor="mm"); s=Image.alpha_composite(s,t)
    s=s.resize((s.width//k,s.height//k),Image.LANCZOS).rotate(angle,resample=Image.BICUBIC,expand=True)
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)

CHARDIR=os.path.join(ROOT,"img","char")
def char(im,t,x,y,w,face=False,flip=False):
    """낙서 캐릭터 붙이기 (img/char/{TYPE}.webp 전신 · face/{TYPE}.webp 얼굴). 붙인 높이를 돌려줌"""
    c=Image.open(os.path.join(CHARDIR,"face" if face else "",f"{t}.webp")).convert("RGBA")
    c=c.resize((int(w),int(c.height*w/c.width)),Image.LANCZOS)
    if flip: c=c.transpose(Image.FLIP_LEFT_RIGHT)
    im.paste(c,(int(x),int(y)),c); return c.height

def frame(w,h,left,rightt,page=""):
    """머리글(사이트 이름·호수) + 굵은 줄 + 바닥글(계정·쪽수)"""
    im=Image.new("RGB",(w,h),PAPER); dr=ImageDraw.Draw(im)
    icon(im,"cap",80,72,34); dr.text((108,52),SITE["name"],font=font("ExtraBold",32),fill=INK)
    right(dr,w-60,58,rightt,font("Bold",26),SUB)
    dr.rectangle((60,112,w-60,116),fill=INK)
    dr.rectangle((60,h-112,w-60,h-110),fill=INK)
    dr.text((60,h-90),"@"+SITE["insta"],font=font("Bold",28),fill=SUB)
    if page: right(dr,w-60,h-90,page,font("Bold",28),SUB)
    return im,dr

def cover(title,sub,head,no,label=None):
    im,dr=frame(W,H,SITE["name"],head)
    dr.text((60,190),label or f"SEMINAR No.{no}",font=font("Bold",30),fill=SUB)
    # 마지막 줄에 한두 글자만 남지 않도록 글자 크기를 조금씩 줄여 봄
    size=next((z for z in (100,92,84,76) if len(wrap(dr,title,font("ExtraBold",z),W-120)[-1].replace(" ",""))>2),76)
    hc=list(HL.values())[no%6]
    y=para(dr,(60,250),title,font("ExtraBold",size),W-120,INK,gap=1.22,mark=hc)
    y=para(dr,(60,y+24),sub,font("Bold",42),W-120,SUB)
    topic=title.replace("MBTI별 ","").strip()
    box=(60,y+70,W-60,y+290)
    dr.rectangle(box,fill=CARD,outline=INK,width=3)
    icon(im,"book",120,y+118,30,HL["m"]); dr.text((160,y+100),"초록 ABSTRACT",font=font("ExtraBold",28),fill=INK)
    para(dr,(100,y+150),f"본 연구는 16가지 유형이 보이는 '{topic}'을(를) 관찰·기록하였다. 결과는 넘겨서 확인할 수 있다.",font("Regular",34),W-200,INK,gap=1.5)
    art(im,40,H-520,360)
    dr.text((60,H-190),"넘겨서 결과 보기  →",font=font("ExtraBold",40),fill=INK)
    return im

def group_page(title,g,lines,no,head):
    im,dr=frame(W,H,SITE["name"],head,f"— {no} —"); gc=GC[g]
    t0=f"표 {no-1}. {GROUPS[g]}({g})의 반응"; f0=font("ExtraBold",40)
    dr.rectangle((54,156+24,66+dr.textlength(t0,font=f0),156+46),fill=GHL[g])
    dr.text((60,156),t0,font=f0,fill=INK)
    icon(im,{"NT":"search","NF":"heart","SJ":"clipboard","SP":"spark"}[g],W-100,180,34,GHL[g])
    dr.text((60,214),title,font=font("Bold",28),fill=SUB)
    y=280; dr.rectangle((60,y,W-60,y+4),fill=INK); y+=4
    rowh=212
    for k,t in enumerate([x for x in TYPES if group(x)==g]):
        short,detail=lines[t]
        char(im,t,56,y+22,76,face=True)
        dr.text((140,y+34),t,font=font("ExtraBold",44),fill=gc)
        para(dr,(60,y+108),T[t]["nick"],font("Bold",24),210,SUB,gap=1.3)
        yy=para(dr,(290,y+28),short,font("ExtraBold",44),W-350,INK,gap=1.28)
        para(dr,(290,yy+8),detail,font("Regular",30),W-350,SUB,gap=1.42)
        y+=rowh
        dr.rectangle((60,y,W-60,y+(4 if k==3 else 1)),fill=INK if k==3 else LINE)
    dr.text((60,y+18),"* 개인차가 있어요. 재미로 봐 주세요.",font=font("Regular",26),fill=SUB)
    return im

def cta(q1="너는 어떤 유형이야?",q2="댓글로 제출해 줘",head="",page="— 6 —"):
    im,dr=frame(W,H,SITE["name"],head,page)
    dr.text((60,190),"결론 CONCLUSION",font=font("Bold",30),fill=SUB)
    y=para(dr,(60,250),q1,font("ExtraBold",92),W-120,INK,gap=1.25)
    y=para(dr,(60,y),q2,font("ExtraBold",92),W-120,INK,gap=1.25,mark=HL["p"])
    box=(60,y+70,W-60,y+390)
    dr.rectangle(box,fill=CARD,outline=INK,width=3)
    icon(im,"clipboard",W-150,y+150,44,HL["y"])
    dr.text((100,y+105),"내 유형이 궁금하다면",font=font("Bold",36),fill=SUB)
    dr.text((100,y+165),"무료 MBTI 자격시험 60문항",font=font("ExtraBold",56),fill=INK)
    dr.text((100,y+250),"프로필 링크에서 바로 응시 →",font=font("Bold",36),fill=INK)
    icon(im,"bell",86,H-238,26,HL["b"])
    dr.text((130,H-260),"저장해 두고 친구 태그하기",font=font("ExtraBold",40),fill=INK)
    dr.text((130,H-200),"매일 아침 8시, 새 세미나가 열려요",font=font("Regular",32),fill=SUB)
    return im

def story_lines(title,lines,head):
    im,dr=frame(W,SH,SITE["name"],head)
    dr.text((60,170),"오늘의 세미나 요약",font=font("Bold",32),fill=SUB)
    y=para(dr,(60,220),title,font("ExtraBold",72),W-120,INK,gap=1.22,mark=HL["m"])
    y=max(y+20,400); dr.rectangle((60,y,W-60,y+4),fill=INK); y+=4
    rh=(SH-200-y-40)//16
    for k,t in enumerate(TYPES):
        dr.text((70,y+(rh-36)//2-4),t,font=font("ExtraBold",36),fill=GC[group(t)])
        dr.text((240,y+(rh-36)//2-4),lines[t][0],font=font("Bold",36),fill=INK)
        y+=rh; dr.rectangle((60,y,W-60,y+(4 if k==15 else 1)),fill=INK if k==15 else LINE)
    dr.text((60,y+18),"자세한 풀이는 게시물에서",font=font("Bold",28),fill=SUB)
    return im

def story_type(t,head):
    """일요일 유형 탐구 스토리 (2026-10-11: 게시물 표지를 그대로 쓰면 '넘겨서 보기'가 남아 어색) — 공감 체크리스트 + 잘 맞는 유형"""
    x=T[t]; g=group(t); im,dr=frame(W,SH,SITE["name"],head)
    dr.text((60,170),"이번 주 유형 탐구",font=font("Bold",34),fill=SUB)
    dr.text((52,215),t,font=font("ExtraBold",230),fill=INK)
    f=font("ExtraBold",64); w=dr.textlength(x["nick"],font=f)
    dr.rectangle((56,520+40,66+w,520+76),fill=GHL[g]); dr.text((60,520),x["nick"],font=f,fill=INK)
    char(im,t,W-336,362,292)   # 스토리도 크게 (2026-11-15)
    tw=dr.textlength(t,font=font("ExtraBold",230))
    tape(im,min(60+tw+150,W-170),282,f"유형 연구 No.{TYPES.index(t)+1:02d}",30,4,GHL[g],"tear")   # 마스킹 테이프 꼬리표 (2026-11-15, 그룹 색)
    y=para(dr,(60,630),x["one"],font("Regular",38),W-390,SUB,gap=1.5)
    y=max(y+30,760); dr.rectangle((60,y,W-60,y+4),fill=INK); y+=30
    dr.text((60,y),f"{t} 공감 체크리스트",font=font("ExtraBold",44),fill=INK)
    dr.text((W-60,y+8),"몇 개 해당돼?",font=font("Bold",32),fill=SUB,anchor="ra"); y+=90
    for fct in x["facts"][:6]:
        dr.rectangle((62,y+4,104,y+46),outline=INK,width=4)
        lines=wrap(dr,fct,font("Bold",40),W-200)
        for j,ln in enumerate(lines[:2]): dr.text((130,y+j*54),ln,font=font("Bold",40),fill=INK)
        y+=54*min(len(lines),2)+34
    y+=10; dr.rectangle((60,y,W-60,y+2),fill=LINE); y+=30
    dr.text((60,y),"찰떡 궁합",font=font("Bold",34),fill=SUB)
    xx=240
    for b in x["best"][:3]:
        fw=dr.textlength(b,font=font("ExtraBold",44)); dr.rectangle((xx-10,y-8,xx+fw+10,y+52),fill=GHL[group(b)]); dr.text((xx,y-4),b,font=font("ExtraBold",44),fill=INK); xx+=fw+40
    dr.text((60,SH-230),"자세한 연구 자료는 오늘 게시물에서 →",font=font("ExtraBold",42),fill=INK)
    dr.text((60,SH-170),"내 유형 무료 검사는 프로필 링크 →",font=font("Bold",34),fill=SUB)
    return im

def story_balance(q,no,head):
    im,dr=frame(W,SH,SITE["name"],head)
    dr.text((60,190),f"오늘의 토론 주제 No.{no}",font=font("Bold",34),fill=SUB)
    y=para(dr,(60,250),"둘 중 하나만",font("ExtraBold",96),W-120,INK,gap=1.2)
    para(dr,(60,y),"고른다면?",font("ExtraBold",96),W-120,INK,gap=1.2,mark=HL["p"])
    icon(im,"balance",W-170,330,70,HL["m"])
    for k,(txt,lab) in enumerate(((q["a"],"A"),(q["b"],"B"))):
        y0=590+k*500; c=HL["y"] if k==0 else HL["p"]
        dr.rectangle((72,y0+12,W-48,y0+452),fill=c)                       # 형광펜 색 그림자
        dr.rectangle((60,y0,W-60,y0+440),fill=CARD,outline=INK,width=4)
        dr.rectangle((60,y0,170,y0+110),fill=c); dr.rectangle((60,y0,170,y0+110),outline=INK,width=4)
        dr.text((115,y0+55),lab,font=font("ExtraBold",64),fill=INK,anchor="mm")
        f=font("ExtraBold",62); lines=wrap(dr,txt,f,W-260); lh=84
        cy=y0+235                                                           # 상자 가운데 (A/B 딱지 아래 공간 기준)
        for j,ln in enumerate(lines): dr.text((W//2,cy+(j-(len(lines)-1)/2)*lh),ln,font=f,fill=INK,anchor="mm")
    # 가운데 VS 딱지
    dr.ellipse((W//2-62,1060-62,W//2+62,1060+62),fill=HL["m"],outline=INK,width=4)
    dr.text((W//2,1060),"VS",font=font("ExtraBold",48),fill=INK,anchor="mm")
    icon(im,"chat",96,SH-272,32,HL["b"])
    dr.text((150,SH-300),"답장으로 A / B 를 제출해 주세요",font=font("ExtraBold",46),fill=INK)
    dr.text((150,SH-230),"고른 쪽으로 성향이 보여요",font=font("Regular",34),fill=SUB)
    return im

def type_pages(t,head):
    d=T[t]; g=group(t); gc=GC[g]; out=[]; no=TYPES.index(t)+1
    im,dr=frame(W,H,SITE["name"],head)
    dr.rectangle((60,170,W-60,H-170),outline=INK,width=3); dr.rectangle((76,186,W-76,H-186),outline=INK,width=1)
    center(dr,236,f"유형 연구 No.{no:02d}",font("Bold",32),SUB)
    dr.rectangle((W//2-40,298,W//2+40,306),fill=gc)
    center(dr,320,t,font("ExtraBold",220),INK)
    f=font("ExtraBold",68); tw=dr.textlength(d["nick"],font=f)
    dr.rectangle(((W-tw)/2-8,612+42,(W+tw)/2+8,612+80),fill=GHL[g]); center(dr,612,d["nick"],f,INK)
    y=para(dr,(130,722),d["one"],font("Regular",40),W-260,SUB,align="center",gap=1.5)
    right(dr,W-128,H-292,"넘겨서 연구 결과 보기  →",font("ExtraBold",36),INK)
    # 낙서 캐릭터를 크게 (2026-11-15 운영자 '유형 연구 캐릭터는 더 커도 돼'): 왼쪽 아래에 서서 표지 테두리를 살짝 밟고 있음
    foot=H-150; ch=min(430,foot-(y+4)); char(im,t,86,foot-ch,ch*600/680)   # 발끝이 표지 테두리 밖으로 살짝
    tape(im,W/2+[-140,0,150][no%3],172,"이번 주 연구 대상",30,[-3,2,-1.5][no%3],GHL[g])   # 표지 위 테두리 마스킹 테이프 (2026-11-15, 그룹 색·자리는 호수마다)
    out.append(im)
    def listpage(head2,items,no,quote=False):
        im,dr=frame(W,H,SITE["name"],head,f"— {no} —")
        hc=[HL["y"],HL["p"],HL["m"]][no%3]; dr.rectangle((60,160,124,232),fill=hc)
        center(dr,164,str(no-1),font("ExtraBold",52),INK,184)
        dr.text((146,160),f"{t}{head2}",font=font("ExtraBold",56),fill=INK)
        y=270; dr.rectangle((60,y,W-60,y+4),fill=INK); y+=4
        for k,x in enumerate(items):
            dr.text((60,y+40),f"[{k+1}]",font=font("Bold",34),fill=SUB)
            lines=wrap(dr,("“"+x+"”") if quote else x,font("Bold",42),W-260)[:2]
            yy=y+75-len(lines)*29+4
            for ln in lines: dr.text((160,yy),ln,font=font("Bold",42),fill=INK); yy+=58
            y+=150; dr.rectangle((60,y,W-60,y+1),fill=LINE)
        return im
    out.append(listpage(" 관찰 기록",d["facts"][:6],2))
    out.append(listpage("가 자주 하는 말",d["says"][:5],3,True))
    im,dr=frame(W,H,SITE["name"],head,"— 4 —")
    dr.rectangle((60,160,124,232),fill=HL["p"]); center(dr,164,"3",font("ExtraBold",52),INK,184)
    dr.text((146,160),f"{t}가 연애할 때",font=font("ExtraBold",56),fill=INK); icon(im,"heart",W-100,196,34,HL["p"])
    y=para(dr,(60,270),plain(d["love"]),font("Regular",40),W-120,INK,gap=1.65)
    dr.rectangle((60,y+30,W-60,y+34),fill=INK)
    dr.text((60,y+60),"잘 맞는 유형",font=font("Bold",34),fill=SUB)
    for k,x in enumerate(d["best"]):
        bx=60+k*490
        dr.rectangle((bx,y+120,bx+470,y+270),fill=CARD,outline=INK,width=3)
        dr.text((bx+30,y+138),x,font=font("ExtraBold",56),fill=GC[group(x)])
        dr.text((bx+30,y+210),T[x]["nick"],font=font("Bold",30),fill=SUB)
    out.append(im)
    c=cta(f"주변에 {t} 있으면","태그해 줘!",head,"— 5 —"); out.append(c)
    return out

# ---------- 웹 페이지 ----------
def week_debate(d,today_i):
    """이번 주 토론 주제 번호 (월요일마다 바뀜, 오늘의 토론과 겹치면 다음 문제)"""
    mon=d-timedelta(days=d.weekday()); i=(mon.toordinal()//7*11+5)%len(BAL)
    return (i+1)%len(BAL) if i==today_i else i

def web(d,kind,val,bal,balno):
    ds=f"{d.month}월 {d.day}일 {WEEK[d.weekday()]}요일"
    if kind=="topic":
        tp=TOP[val]; title=tp["title"]; desc=tp["sub"]
        rows="".join(f'<tr class="g-{group(t)}"><td class="ty">{t}</td><td><b>{esc(tp["lines"][t][0])}</b><span>{esc(tp["lines"][t][1])}</span></td></tr>' for t in TYPES)
        main=f'<p class="muted">{esc(tp["sub"])}</p><p class="caption">표 1. 16유형의 {esc(tp["title"].replace("MBTI별 ",""))}</p><table class="tbl"><tr><th>유형</th><th>관찰된 반응</th></tr>{rows}</table>'
    else:
        x=T[val]; title=f"이번 주 유형 탐구: {val} {x['nick']}"; desc=x["one"]
        main=f'''<p>{md(x["summary"])}</p><p class="caption">관찰 기록</p><ol class="refs">{"".join(f"<li>{esc(f)}</li>" for f in x["facts"])}</ol>
        <p style="margin-top:18px"><a class="btn sm" href="/types/{val}.html">{val} 연구 자료 전체 보기</a></p>'''
    wk=week_debate(d,balno-1)
    def deb(q,i): return f'''<div class="debate" data-axis="{q["axis"]}" data-a="{q["a_pole"]}">
    <button class="dA" data-k="a"><span class="lt">A</span><span class="tx">{esc(q["a"])}</span><span class="ok">선택</span></button>
    <div class="vsb">VS</div>
    <button class="dB" data-k="b"><span class="lt">B</span><span class="tx">{esc(q["b"])}</span><span class="ok">선택</span></button>
  </div>
  <p class="dres" id="dres{i}">둘 중 하나를 골라 보세요. 고르면 어느 쪽 성향인지 알려 드려요.</p>'''
    mon=d-timedelta(days=d.weekday()); sun=mon+timedelta(days=6)
    body=f'''<body>
<main class="wrap" style="max-width:680px">
  <div class="tabs ttabs no-print" role="tablist"><button class="on" data-t="sem" role="tab">오늘의 세미나</button><button data-t="deb" role="tab">토론</button></div>
  <section class="tpane" data-p="sem">
  <div class="eyebrow">오늘의 세미나 · {ds}</div>
  <h1 style="margin:6px 0 10px">{esc(title)}</h1>
  {main}
  {gear_day(d,"오늘의 연구 장비 추천")}
  <p class="tnext no-print"><button class="btn sm ghost" data-go="deb">오늘의 토론 참여하기 →</button></p>
  </section>
  <section class="tpane" data-p="deb" hidden>
  <div class="eyebrow">토론 · {ds}</div>
  <h2><span class="n hl-p">No.{balno}</span>오늘의 토론 주제</h2>
  {deb(bal,1)}
  <h2><span class="n hl-v">주간</span>이번 주 토론 주제 <small class="muted">{mon.month}.{mon.day}~{sun.month}.{sun.day}</small></h2>
  {deb(BAL[wk],2)}
  <p class="muted small">더 해 보고 싶다면 <a href="/balance.html">밸런스 게임 16문제</a>로!</p>
  </section>
  <div class="share"><a class="btn sm" href="/test.html">내 유형 검사</a><a class="btn sm ghost" href="/match.html">궁합 보기</a></div>
  <p class="muted small">매일 아침 새 이야기가 올라와요. 인스타그램 <a href="https://www.instagram.com/{SITE["insta"]}/">@{SITE["insta"]}</a></p>
</main>'''
    script="""<script>
(()=>{const N={E:"외향 E",I:"내향 I",S:"감각 S",N:"직관 N",T:"사고 T",F:"감정 F",J:"판단 J",P:"인식 P"};
document.querySelectorAll(".debate").forEach(d=>{const ax=d.dataset.axis,a=d.dataset.a,b=ax.replace(a,""),r=d.nextElementSibling;
 d.querySelectorAll("button").forEach(x=>x.onclick=()=>{
  d.querySelectorAll("button").forEach(y=>y.classList.toggle("on",y===x));d.classList.add("picked");
  const p=x.dataset.k==="a"?a:b;
  r.innerHTML=`<b>${x.dataset.k.toUpperCase()}</b>를 골랐다면 <mark class="c hl-y">${N[p]}</mark> 쪽 연구생! 이 토론은 ${ax[0]}/${ax[1]}를 가르는 주제예요.`;});});
// 탭: 오늘의 세미나 / 토론 (#debate로 들어오면 토론 탭)
const tb=document.querySelectorAll(".ttabs button"),ps=document.querySelectorAll(".tpane");
const show=(t,push)=>{tb.forEach(b=>b.classList.toggle("on",b.dataset.t===t));ps.forEach(p=>p.hidden=p.dataset.p!==t);
 if(push)history.replaceState(null,"",t==="deb"?"#debate":location.pathname);window.scrollTo(0,0);};
tb.forEach(b=>b.onclick=()=>show(b.dataset.t,1));document.querySelectorAll("[data-go]").forEach(b=>b.onclick=()=>show(b.dataset.go,1));
if(location.hash==="#debate")show("deb");})();
</script>"""
    return page(f'{title} - 오늘의 MBTI {ds} | {SITE["name"]}',f'{ds} 오늘의 MBTI: {title}. {desc}',"today/index.html",body,script), title

BASE_TAGS=["#MBTI","#MBTI공감","#MBTI유형","#MBTI밈","#성격유형","#MBTI검사","#"+SITE["name"].replace(" ","")]
POOL_TAGS=["#엠비티아이","#MBTI테스트","#MBTI궁합","#MBTI특징","#공감","#공감글","#일상공감","#MBTI짤","#유형별반응","#MBTI과몰입","#성격테스트","#심리테스트"]
def tags(title,key,types=()):
    """기본 7개 + 주제 태그 + 날마다 바뀌는 4개 + 유형 태그 (총 15개 안쪽)"""
    topic="#"+title.replace("MBTI별","").replace(" ","").replace("?","").replace("!","")
    seed=int(hashlib.md5(key.encode()).hexdigest(),16)
    pool=[POOL_TAGS[(seed+i*5)%len(POOL_TAGS)] for i in range(4)]
    ty=[f"#{x}" for x in (types or [TYPES[(seed+i*7)%16] for i in range(3)])]
    return " ".join(dict.fromkeys(BASE_TAGS+[topic]+pool+ty))
def caption_topic(tp,first,key):
    body="\n".join(f"{t} {tp['lines'][t][0]}" for t in TYPES)
    return f"""{first} | {tp['title']}
{tp['sub']}

{body}

💬 너는 어떤 유형이야? 댓글에 유형이나 '링크'를 남기면 DM으로 연구 자료를 보내 드려요 📩
👯 찰떡같이 맞는 친구 태그하기
🎓 무료 MBTI 검사 60문항은 프로필 링크에서

{tags(tp['title'],key)}"""
def caption(d,kind,val):
    if kind=="topic":
        return caption_topic(TOP[val],"📅 오늘의 세미나",d.isoformat())
    x=T[val]
    return f"""🔍 이번 주 유형 탐구 | {val} {x['nick']}
{x['one']}

✅ {val} 공감 포인트
"""+"\n".join("· "+f for f in x["facts"])+f"""

💞 잘 맞는 유형: {' · '.join(x['best'])}
👉 주변 {val}를 태그해 주세요!
💬 댓글에 내 유형이나 '링크'를 남기면 DM으로 연구 자료를 보내 드려요 📩
🎓 무료 MBTI 검사 60문항은 프로필 링크에서

{tags(val+"유형탐구",d.isoformat(),[val]+x['best'])}"""

def build(d):
    kind,val=plan(d)
    balno=(d-START).days%len(BAL); bal=BAL[balno]
    no=max(1,(d-START).days+1)
    head=f"오늘의 세미나 · {d.year}.{d.month:02d}.{d.day:02d}"
    if kind=="topic":
        tp=TOP[val]
        imgs=[cover(tp["title"],tp["sub"],head,no)]
        imgs+=[group_page(tp["title"],g,tp["lines"],k+2,head) for k,g in enumerate(GROUPS)]
        imgs.append(cta(head=head)); story=story_lines(tp["title"],tp["lines"],head)
    else:
        imgs=type_pages(val,head)
        story=story_type(val,head)
    os.makedirs(os.path.join(ROOT,"today"),exist_ok=True)
    for f in os.listdir(os.path.join(ROOT,"today")):
        if f.endswith(".jpg"): os.remove(os.path.join(ROOT,"today",f))
    names=[]
    for k,im in enumerate(imgs,1):
        im.convert("RGB").save(os.path.join(ROOT,"today",f"p{k}.jpg"),quality=90); names.append(f"p{k}.jpg")
    story.save(os.path.join(ROOT,"today","story1.jpg"),quality=90)
    story_balance(bal,balno+1,head).save(os.path.join(ROOT,"today","story2.jpg"),quality=90)
    import rank_card; tk=rank_card.debate_index(d,len(BAL))     # 쓰레드 아침 토론 카드 (스토리와 다른 문제)
    rank_card.debate_card(BAL[tk],tk+1).save(os.path.join(ROOT,"today","th_debate.jpg"),quality=90)
    html,title=web(d,kind,val,bal,balno+1)
    write("today/index.html",html)
    write(f"today/{d.isoformat()}.html",html.replace(f'{SITE["url"]}/today/"',f'{SITE["url"]}/today/{d.isoformat()}.html"'))
    def plan_title(x):
        k,v=plan(x); return TOP[v]["title"] if k=="topic" else f"이번 주 유형 탐구: {v} {T[v]['nick']}"
    sched=[{"date":(d+timedelta(days=i)).isoformat(),"week":WEEK[(d+timedelta(days=i)).weekday()],"title":plan_title(d+timedelta(days=i))} for i in range(1,8)]
    write("today/post.json",json.dumps({"date":d.isoformat(),"title":title,"images":names,"stories":["story1.jpg","story2.jpg"],"caption":caption(d,kind,val),
        "balance":{"no":balno,"a":bal["a"],"b":bal["b"]},"schedule":sched},ensure_ascii=False,indent=1))   # schedule: 관리자 페이지 '앞으로 7일' 표
    print(d,kind,val,title)

if __name__=="__main__":
    d=date.fromisoformat(sys.argv[1]) if len(sys.argv)>1 else (datetime.now(timezone.utc)+timedelta(hours=9)).date()
    build(d)
    try:   # 릴스 영상도 같이 (ffmpeg 없으면 건너뜀)
        import reel_v2; reel_v2.build(d)          # 2026-10-12 숏폼 스타일 릴스 (예전 방식은 build_reel.py)
    except Exception as e: print("릴스 만들기 건너뜀:",e)
    import build_pages; build_pages.sitemap()
