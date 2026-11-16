# -*- coding: utf-8 -*-
"""
릴스 v2 (2026-10-12 운영자 의견 '조금 올드함' → 숏폼 스타일):
  빠른 컷(유형 1개 = 1초) · 화면 가득 형광펜 색 · 큰 글자 · 스티커처럼 톡 튀어나오는 글자 · 위쪽 진행 막대 · 박자에 맞춘 효과음
  월~토: 후킹(1.6초) → 16유형 컷(각 1.05초) → 마무리(2.6초)   /  일요일: 후킹 → 공감 포인트 6컷(각 1.5초) → 마무리
  python tools/reel_v2.py [YYYY-MM-DD] [출력경로]
"""
import os, sys, subprocess, tempfile, shutil, math, struct, wave, random
from datetime import datetime, timedelta, date, timezone
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build_daily as B
from build_daily import font, wrap, HL, INK, PAPER, W, SH, T, TOP
from common import SITE, ROOT, TYPES, GROUPS, group
from PIL import Image, ImageDraw, ImageFilter
FPS=30
BG={"NT":(211,194,255),"NF":(166,232,204),"SJ":(175,214,255),"SP":(255,203,148)}   # 그룹 형광펜 색 (화면 가득)
DEEP={"NT":(90,73,194),"NF":(29,130,87),"SJ":(38,89,194),"SP":(184,111,6)}
WHITE=(255,254,249)

def ease_back(t):   # 0→1, 살짝 넘쳤다 돌아오는 '톡' 느낌
    c=1.9; t-=1; return 1+(c+1)*t**3+c*t**2
def sticker(lines,sub,w=940,rot=-3,fill=WHITE):
    """흰 스티커 카드(검은 테두리 + 검은 그림자) RGBA"""
    tmp=Image.new("RGB",(10,10)); d=ImageDraw.Draw(tmp)
    f1=font("ExtraBold",84); f2=font("Bold",42)
    L=[]; 
    for ln in lines: L+=wrap(d,ln,f1,w-120)
    S=wrap(d,sub,f2,w-120) if sub else []
    h=70+len(L)*104+(20+len(S)*58 if S else 0)+60
    im=Image.new("RGBA",(w+40,h+40),(0,0,0,0)); dr=ImageDraw.Draw(im)
    dr.rounded_rectangle((18,18,w+18,h+18),34,fill=INK)                      # 그림자
    dr.rounded_rectangle((0,0,w,h),34,fill=fill,outline=INK,width=7)
    y=62
    for ln in L: dr.text((w/2,y+44),ln,font=f1,fill=INK,anchor="mm"); y+=104
    if S:
        y+=14
        for ln in S: dr.text((w/2,y+26),ln,font=f2,fill=(80,76,66),anchor="mm"); y+=58
    return im.rotate(rot,resample=Image.BICUBIC,expand=True)
def chip(text,fill,fg=INK,size=40,pad=26):
    f=font("ExtraBold",size); d=ImageDraw.Draw(Image.new("RGB",(10,10))); tw=d.textlength(text,font=f)
    im=Image.new("RGBA",(int(tw+pad*2),size+34),(0,0,0,0)); dr=ImageDraw.Draw(im)
    dr.rounded_rectangle((0,0,im.width-1,im.height-1),im.height//2,fill=fill,outline=INK,width=4)
    dr.text((im.width/2,im.height/2),text,font=f,fill=fg,anchor="mm"); return im
def paste_pop(base,layer,cx,cy,p):
    """p=0~1 등장 진행도 → 크기 커지며 톡"""
    s=max(0.01,ease_back(min(1,p))) if p<1 else 1
    if s!=1: layer=layer.resize((max(1,int(layer.width*s)),max(1,int(layer.height*s))),Image.BILINEAR)
    base.alpha_composite(layer,(int(cx-layer.width/2),int(cy-layer.height/2)))
def progress(dr,k,n,dark=False):
    x0,x1,y=60,W-60,70; seg=(x1-x0-(n-1)*8)/n
    for i in range(n):
        a=x0+i*(seg+8); dr.rounded_rectangle((a,y,a+seg,y+12),6,fill=INK if i<=k else ((255,255,255) if dark else (255,255,255)))
_CH={}
def char_sticker(t,w=300):
    """낙서 캐릭터 + 흰 스티커 테두리 + 검은 그림자 (2026-11-16 운영자 작업판 답 '릴스에도 16유형 컷마다 캐릭터'). 바탕이 그룹 색이라 몸 색과 겹치지 않게 흰 테두리"""
    if (t,w) in _CH: return _CH[(t,w)]
    c=Image.open(os.path.join(B.CHARDIR,f"{t}.webp")).convert("RGBA"); c=c.resize((w,int(c.height*w/c.width)),Image.LANCZOS)
    pad=22; base=Image.new("RGBA",(c.width+pad*2,c.height+pad*2),(0,0,0,0)); base.alpha_composite(c,(pad,pad))
    a=base.getchannel("A").point(lambda v:255 if v>24 else 0).filter(ImageFilter.MaxFilter(19)).filter(ImageFilter.GaussianBlur(1.4))
    wh=Image.new("RGBA",base.size,WHITE+(255,)); wh.putalpha(a)
    sh=Image.new("RGBA",base.size,INK+(255,)); sh.putalpha(a)
    out=Image.new("RGBA",(base.width+12,base.height+12),(0,0,0,0)); out.alpha_composite(sh,(12,12)); out.alpha_composite(wh,(0,0)); out.alpha_composite(base,(0,0))
    _CH[(t,w)]=out; return out
def big_word(dr,text,cx,cy,size,fill,stroke=0,sc=INK):
    dr.text((cx,cy),text,font=font("ExtraBold",size),fill=fill,anchor="mm",stroke_width=stroke,stroke_fill=sc)

def scenes_for(d):
    kind,val=B.plan(d); no=max(1,(d-B.START).days+1)
    S=[]   # (길이초, 그리기함수(t초)→RGBA)
    if kind=="topic":
        tp=TOP[val]; title=tp["title"]
        S.append((1.7,hook_scene(title,tp["sub"],f"오늘의 세미나 No.{no}")))
        order=[t for g in GROUPS for t in TYPES if group(t)==g]
        for k,t in enumerate(order): S.append((1.05,type_scene(t,tp["lines"][t],k,16)))
        S.append((2.8,end_scene("너는 몇 번 반응이야?")))
        return S,title
    x=T[val]; g=group(val); title=f"이번 주 유형 탐구: {val} {x['nick']}"
    S.append((1.8,hook_scene(f"{val} 특징",x["nick"],"이번 주 유형 탐구",g=g,cta="몇 개 공감하는지 세어 봐 ↓")))
    for k,f in enumerate(x["facts"][:6]): S.append((1.5,fact_scene(val,f,k,6)))
    S.append((2.8,end_scene(f"{val} 맞으면 몇 개 공감?")))
    return S,title

def hook_scene(title,sub,tag,g=None,cta="16유형 반응 끝까지 ↓"):
    def draw(t):
        im=Image.new("RGBA",(W,SH),INK+(255,)); dr=ImageDraw.Draw(im)
        f=font("ExtraBold",120); lines=wrap(dr,title,f,W-140)
        y0=SH/2-len(lines)*80-40
        c=chip(tag,HL["y"],size=40); im.alpha_composite(c,(int(W/2-c.width/2),int(y0-150)))
        y=y0
        for i,ln in enumerate(lines):
            tw=dr.textlength(ln,font=f); p=min(1,max(0,(t-0.1-0.15*i)/0.3))     # 형광펜 상자가 왼쪽부터 쓱 → 그 부분 글자는 검게
            x0=W/2-tw/2-20; box=(x0,y-10,x0+(tw+40)*p,y+150)
            dr.text((W/2,y+70),ln,font=f,fill=WHITE,anchor="mm")
            if p>0:
                dr.rectangle(box,fill=HL["p"] if i%2 else HL["y"])
                lay=Image.new("RGBA",(W,SH),(0,0,0,0)); ImageDraw.Draw(lay).text((W/2,y+70),ln,font=f,fill=INK,anchor="mm")
                m=Image.new("L",(W,SH),0); ImageDraw.Draw(m).rectangle(box,fill=255); im.paste(lay,(0,0),Image.composite(lay,Image.new("RGBA",(W,SH),(0,0,0,0)),m))
            y+=170
        if sub: dr.text((W/2,y+50),sub,font=font("Bold",50),fill=(210,206,194),anchor="mm")
        a=int(170+85*math.sin(t*9))
        dr.text((W/2,SH-420),cta,font=font("ExtraBold",56),fill=(255,228,90,a),anchor="mm")
        return im
    return draw
def type_scene(t,line,k,n):
    g=group(t); st=sticker([line[0]],line[1] if len(line)>1 else "",rot=[-3,2.5,-2,3][k%4])
    def draw(s):
        im=Image.new("RGBA",(W,SH),BG[g]+(255,)); dr=ImageDraw.Draw(im)
        progress(dr,k,n)
        c=chip(f"{k+1:02d}/16  {GROUPS[g]}",WHITE,size=36); im.alpha_composite(c,(60,120))
        paste_pop(im,char_sticker(t,340),W/2+[-30,30][k%2],418,(s-0.02)/0.24)            # 캐릭터가 톡 (컷마다 좌우 살짝 번갈아)
        y=760-int(60*max(0,1-s/0.18))                                         # 유형 글자는 위에서 툭
        big_word(dr,t,W/2+12,y+12,280,INK)                                     # 그림자
        big_word(dr,t,W/2,y,280,WHITE,stroke=10)
        dr.text((W/2,y+195),T[t]["nick"],font=font("ExtraBold",46),fill=DEEP[g],anchor="mm")
        paste_pop(im,st,W/2,1310,(s-0.08)/0.28)
        return im
    return draw
def fact_scene(t,f,k,n):
    g=group(t); st=sticker([f],"",rot=[-2.5,2,-2,2.5,-3,2][k%6])
    def draw(s):
        im=Image.new("RGBA",(W,SH),BG[g]+(255,)); dr=ImageDraw.Draw(im)
        progress(dr,k,n)
        c=chip(f"공감 포인트 {k+1}/{n}",WHITE,size=38); im.alpha_composite(c,(60,120))
        paste_pop(im,char_sticker(t,340),W/2+[-30,30][k%2],418,1 if k else (s-0.02)/0.24)   # 같은 유형이라 첫 컷만 톡
        big_word(dr,t,W/2+12,742,260,INK); big_word(dr,t,W/2,730,260,WHITE,stroke=10)
        paste_pop(im,st,W/2,1215,(s-0.05)/0.3)
        if s>0.55:                                                             # 체크 표시가 '톡'
            p=min(1,(s-0.55)/0.2); r=int(70*ease_back(p)) if p<1 else 70
            cx,cy=W/2,1530; dr.ellipse((cx-r,cy-r,cx+r,cy+r),fill=HL["y"],outline=INK,width=6)
            if p>0.5: dr.line([(cx-32,cy+2),(cx-8,cy+28),(cx+36,cy-26)],fill=INK,width=14,joint="curve")
        return im
    return draw
def end_scene(q):
    def draw(s):
        im=Image.new("RGBA",(W,SH),HL["y"]+(255,)); dr=ImageDraw.Draw(im)
        f=font("ExtraBold",108); y=640
        for ln in wrap(dr,q,f,W-140): dr.text((W/2,y),ln,font=f,fill=INK,anchor="mm"); y+=140
        st=sticker(["댓글에 내 유형 남기면"],"DM으로 연구 자료 보내 드려요",rot=-2,fill=WHITE)
        paste_pop(im,st,W/2,y+230,(s-0.15)/0.3)
        c=chip("@"+SITE["insta"],INK,fg=WHITE,size=48); im.alpha_composite(c,(int(W/2-c.width/2),y+470))
        dr.text((W/2,y+600),"팔로우하면 매일 세미나 자동 수강",font=font("Bold",42),fill=INK,anchor="mm")
        return im
    return draw

def music2(path,sec,cuts,sr=22050):
    """트렌디한 짧은 비트(약 120bpm): 킥·클랩·하이햇 + 짧은 신스, 장면 바뀔 때 '팝'"""
    n=int(sec*sr); buf=[0.0]*n; rnd=random.Random(3); noise=[rnd.uniform(-1,1) for _ in range(6000)]
    def tone(t0,f,dur,amp,decay,sweep=0):
        i0=int(t0*sr)
        for k in range(min(n-i0,int(dur*sr))):
            tt=k/sr; ff=f*(1+sweep*math.exp(-tt*30)); buf[i0+k]+=amp*math.exp(-tt*decay)*math.sin(2*math.pi*ff*tt)
    def nz(t0,dur,amp,decay):
        i0=int(t0*sr)
        for k in range(min(n-i0,int(dur*sr))): buf[i0+k]+=amp*noise[k%6000]*math.exp(-k/sr*decay)
    beat=0.5; chords=[[523.25,659.25,783.99],[440.0,523.25,659.25],[349.23,440.0,523.25],[392.0,493.88,587.33]]
    b=0; t=0.0
    while t<sec:
        tone(t,55,0.35,0.55,9,sweep=1.6)                                       # 킥
        if b%2==1: nz(t,0.18,0.22,22)                                          # 클랩
        nz(t+beat/2,0.05,0.08,90)                                              # 하이햇
        ch=chords[(b//4)%4]
        for j,f in enumerate(ch): tone(t+beat/2*(j%2),f,0.25,0.06,12)          # 통통 신스
        t+=beat; b+=1
    for c in cuts: tone(c,1318.5,0.08,0.10,40); tone(c,659.25,0.1,0.08,30)     # 컷마다 '팝'
    out=bytearray()
    for i,v in enumerate(buf):
        tt=i/sr; env=min(1,tt/0.15)*min(1,(sec-tt)/1.2)
        out+=struct.pack("<h",int(max(-1,min(1,math.tanh(v*1.6)*0.9*env))*30000))
    with wave.open(path,"wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(bytes(out))

def build(d,out=None,cover=None):
    S,title=scenes_for(d)
    out=out or os.path.join(ROOT,"today","reel.mp4"); cover=cover or os.path.join(ROOT,"today","reel_cover.jpg")
    tmp=tempfile.mkdtemp(); total=sum(x[0] for x in S); cuts=[]; acc=0
    for dur,_ in S[:-1]: acc+=dur; cuts.append(acc)
    wav=os.path.join(tmp,"m.wav"); music2(wav,total+0.3,cuts)
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{SH}","-r",str(FPS),"-i","-","-i",wav,
        "-c:v","libx264","-preset","veryfast","-crf","26","-pix_fmt","yuv420p","-profile:v","high","-level","4.1",
        "-c:a","aac","-b:a","128k","-ar","44100","-ac","2","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
    for dur,draw in S:
        for i in range(int(round(dur*FPS))):
            p.stdin.write(draw(i/FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    S[0][1](S[0][0]-0.05).convert("RGB").resize((720,1280)).save(cover,quality=90)   # 표지 = 주제 제목 장면(다 나타난 순간). 2026-10-14 전에는 첫 유형 컷이라 늘 INTJ가 표지였음
    shutil.rmtree(tmp,ignore_errors=True)
    print("릴스v2",out,round(os.path.getsize(out)/1e6,2),"MB",round(total,1),"초 ·",title)
    return title

if __name__=="__main__":
    d=date.fromisoformat(sys.argv[1]) if len(sys.argv)>1 else (datetime.now(timezone.utc)+timedelta(hours=9)).date()
    build(d,*(sys.argv[2:4]))
