# -*- coding: utf-8 -*-
"""
매일 릴스(세로 영상 1080×1920, 약 25초, 직접 만든 배경음) 만들기:  python tools/build_reel.py [YYYY-MM-DD]
  월~토: 오늘 주제 → 4그룹 화면에서 유형이 한 줄씩 나타남(16번) → 마무리
  일요일: 이번 주 유형 탐구 → 공감 포인트가 하나씩 나타남 → 마무리
  결과: today/reel.mp4 (+ today/reel_cover.jpg 표지)
build_daily.py가 오늘 이미지를 만들 때 함께 실행됨. ffmpeg 필요 (GitHub Actions ubuntu에는 기본 설치)
※ 인스타 음원은 API로 붙일 수 없어서, 파이썬으로 직접 만든 배경음(저작권 걱정 없음)을 넣음: music()
  경쾌한 마림바 느낌 F-C-Dm-B♭ 진행 + 낮은 베이스 + 살짝 찰랑이는 소리, 장면이 바뀔 때마다 작은 '톡' 소리
"""
import os, sys, subprocess, tempfile, shutil, math, struct, wave, random
from datetime import datetime, timedelta, date, timezone
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build_daily as B
from build_daily import font, center, para, wrap, frame, icon, art, stamp, HL, GHL, GC, INK, SUB, CARD, LINE, PAPER, W, SH, T, TOP
from common import SITE, ROOT, TYPES, GROUPS, group
from PIL import Image, ImageDraw
WEEK="월화수목금토일"

def hook(title,sub,head,tag,hc):
    im,dr=frame(W,SH,SITE["name"],head)
    dr.text((60,190),tag,font=font("Bold",38),fill=SUB)
    y=para(dr,(60,260),title,font("ExtraBold",110),W-120,INK,gap=1.2,mark=hc)
    y=para(dr,(60,y+30),sub,font("Bold",48),W-120,SUB,gap=1.4)
    art(im,(W-620)//2,y+120,620)
    center(dr,SH-330,"끝까지 보고 내 유형 찾기",font("ExtraBold",56),INK)
    center(dr,SH-250,"↓",font("ExtraBold",64),INK)
    return im

def group_frame(title,g,lines,k,head):
    """그룹 g의 유형 4개 중 k개까지 보이는 화면"""
    im,dr=frame(W,SH,SITE["name"],head); gc=GC[g]
    t0=f"{GROUPS[g]} {g}"; f0=font("ExtraBold",64)
    dr.rectangle((54,190+40,66+dr.textlength(t0,font=f0),190+76),fill=GHL[g]); dr.text((60,190),t0,font=f0,fill=INK)
    para(dr,(60,290),title,font("Bold",40),W-120,SUB)
    y=420
    for j,t in enumerate([x for x in TYPES if group(x)==g]):
        if j<k:
            short,detail=lines[t]
            dr.rounded_rectangle((60,y,W-60,y+320),18,fill=CARD,outline=INK,width=4)
            dr.rectangle((60+4,y+4,84,y+316),fill=gc)
            dr.text((120,y+34),t,font=font("ExtraBold",72),fill=gc)
            dr.text((130+dr.textlength(t,font=font("ExtraBold",72)),y+58),T[t]["nick"],font=font("Bold",34),fill=SUB)
            yy=para(dr,(120,y+132),short,font("ExtraBold",62),W-240,INK,gap=1.25)
            para(dr,(120,yy+6),detail,font("Regular",36),W-240,SUB,gap=1.4)
        else:
            dr.rounded_rectangle((60,y,W-60,y+320),18,outline=LINE,width=3)
            center(dr,y+120,"?",font("ExtraBold",80),LINE)
        y+=345
    return im

def type_frames(t,head):
    d=T[t]; g=group(t); out=[]
    out.append((hook(f"{t} {d['nick']}",B.plain(d["one"]) if hasattr(B,"plain") else d["one"],head,"이번 주 유형 탐구",GHL[g]),2.8))
    for k in range(1,7):
        im,dr=frame(W,SH,SITE["name"],head)
        f0=font("ExtraBold",72); t0=f"{t} 공감 포인트"
        dr.rectangle((54,190+46,66+dr.textlength(t0,font=f0),190+84),fill=GHL[g]); dr.text((60,190),t0,font=f0,fill=INK)
        y=360
        for j,x in enumerate(d["facts"][:6]):
            if j<k:
                dr.rounded_rectangle((60,y,W-60,y+190),16,fill=CARD,outline=INK,width=4)
                dr.text((96,y+60),f"{j+1}",font=font("ExtraBold",60),fill=GC[g])
                ls=wrap(dr,x,font("Bold",50),W-280)[:2]; yy=y+95-len(ls)*33
                for ln in ls: dr.text((180,yy),ln,font=font("Bold",50),fill=INK); yy+=66
            y+=215
        out.append((im,1.6 if k<6 else 2.4))
    return out

def cta(head):
    im,dr=frame(W,SH,SITE["name"],head)
    y=para(dr,(60,300),"너는 어떤 유형이야?",font("ExtraBold",100),W-120,INK,gap=1.2)
    y=para(dr,(60,y),"댓글로 제출해 줘",font("ExtraBold",100),W-120,INK,gap=1.2,mark=HL["p"])
    dr.rounded_rectangle((60,y+120,W-60,y+520),20,fill=CARD,outline=INK,width=5)
    icon(im,"clipboard",W-170,y+230,60,HL["y"])
    dr.text((110,y+170),"내 유형이 궁금하다면",font=font("Bold",46),fill=SUB)
    dr.text((110,y+250),"무료 MBTI 자격시험",font=font("ExtraBold",72),fill=INK)
    dr.text((110,y+360),"프로필 링크에서 바로 →",font=font("Bold",48),fill=INK)
    stamp(im,W-230,SH-460,140,["팔로우","하면","매일 수강"],38)
    dr.text((60,SH-330),"@"+SITE["insta"],font=font("ExtraBold",56),fill=INK)
    return im

def frames_for(d):
    kind,val=B.plan(d); head=f"오늘의 세미나 · {d.year}.{d.month:02d}.{d.day:02d}"
    if kind=="type": return type_frames(val,head)+[(cta(head),3.0)], f"이번 주 유형 탐구: {val} {T[val]['nick']}"
    tp=TOP[val]; out=[(hook(tp["title"],tp["sub"],head,f"오늘의 세미나 · {d.month}/{d.day}",list(HL.values())[(d-B.START).days%6]),2.8)]
    for g in GROUPS:
        for k in range(1,5): out.append((group_frame(tp["title"],g,tp["lines"],k,head),1.0 if k<4 else 1.8))
    out.append((cta(head),3.0))
    return out, tp["title"]

def music(path,sec,ticks=(),sr=22050):
    """경쾌한 배경음 (내팔내본의 잔잔한 화음과 다르게 통통 튀는 느낌). ticks = 장면이 바뀌는 시각들"""
    F,C,Dm,Bb=[349.23,440.0,523.25],[261.63,329.63,392.0],[293.66,349.23,440.0],[233.08,293.66,349.23]
    prog=[F,C,Dm,Bb]; bass=[87.31,65.41,73.42,58.27]
    bpm=112; e=60/bpm/2                                   # 8분음표 길이
    patt=[0,2,1,2,0,2,1,2]                                # 화음 안에서 오르내리는 아르페지오
    rnd=random.Random(7); hat=[rnd.uniform(-1,1) for _ in range(800)]
    n=int(sec*sr); buf=[0.0]*n
    def add(t0,f,dur,amp,decay):
        i0=int(t0*sr); m=min(n-i0,int(dur*sr))
        w=2*math.pi*f/sr
        for k in range(max(0,m)):
            env=math.exp(-k/sr*decay)*min(1,k/60)
            buf[i0+k]+=amp*env*(math.sin(w*k)+0.35*math.sin(2*w*k)+0.12*math.sin(4*w*k))   # 마림바처럼 배음 조금
    steps=int(sec/e)+1
    for j in range(steps):
        t=j*e; bar=int(j/8)%4; ch=prog[bar]
        if j%8 in (5,7) and rnd.random()<0.5: continue    # 가끔 쉬어서 덜 기계적으로
        add(t,ch[patt[j%8]]*(2 if j%16>=8 and j%2 else 1),0.5,0.16,7)
        if j%4==0: add(t,bass[bar],0.9,0.22,3)            # 베이스 (한 박 걸러)
        if j%2==1:                                        # 찰랑이는 소리
            i0=int(t*sr)
            for k in range(min(len(hat),n-i0)): buf[i0+k]+=hat[k]*0.05*math.exp(-k/sr*60)
    for t in ticks:                                       # 장면 바뀔 때 '톡'
        add(t,1046.5,0.12,0.12,35)
    out=bytearray()
    for i,v in enumerate(buf):
        t=i/sr; env=min(1,t/0.4)*min(1,(sec-t)/1.5)
        out+=struct.pack("<h",int(max(-1,min(1,math.tanh(v*2.6)*0.85*env))*30000))
    with wave.open(path,"wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(bytes(out))

def build(d):
    fr,title=frames_for(d)
    tmp=tempfile.mkdtemp(); lst=os.path.join(tmp,"list.txt")
    with open(lst,"w") as f:
        for i,(im,dur) in enumerate(fr):
            p=os.path.join(tmp,f"f{i:03d}.png"); im.convert("RGB").save(p); f.write(f"file '{p}'\nduration {dur}\n")
        f.write(f"file '{p}'\n")   # 마지막 장면 길이가 먹도록 한 번 더
    out=os.path.join(ROOT,"today","reel.mp4")
    total=sum(x[1] for x in fr); ticks=[]; t=0
    for _,dur in fr[:-1]: t+=dur; ticks.append(t)
    wav=os.path.join(tmp,"m.wav"); music(wav,total+0.5,ticks)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",lst,"-i",wav,
        "-vf","fps=30,format=yuv420p,fade=t=in:st=0:d=0.3","-c:v","libx264","-preset","veryfast","-crf","27","-profile:v","high","-level","4.1",
        "-c:a","aac","-b:a","128k","-ar","44100","-ac","2","-shortest","-movflags","+faststart",out],check=True)
    fr[0][0].convert("RGB").resize((540,960)).save(os.path.join(ROOT,"today","reel_cover.jpg"),quality=88)
    shutil.rmtree(tmp,ignore_errors=True)
    print("릴스",out,round(os.path.getsize(out)/1e6,2),"MB",round(sum(x[1] for x in fr),1),"초 ·",title)
    return title

if __name__=="__main__":
    d=date.fromisoformat(sys.argv[1]) if len(sys.argv)>1 else (datetime.now(timezone.utc)+timedelta(hours=9)).date()
    build(d)
