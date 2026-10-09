# -*- coding: utf-8 -*-
"""
첫 학기 개강 안내 게시물·스토리:  python tools/update_post.py → share/update1/ + tools/data/insta_batch.json
  게시물 6장(넘겨 보기): 표지 → 상황 퀴즈 → 하루 생존기 → 스피드 감별 → 입학 자격시험 → 마무리
  스토리 5장: 요약 + 기능별 4장
화면 사진: tools/data/up_*.png (사이트를 Pretendard로 띄워 390×780, 2배로 캡처)
게시는 Actions → '인스타 여러 개 올리기'
"""
import os, sys, json, io
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from build_daily import font, center, para, stamp, wrap, frame, icon, art, tags, HL, PAPER, CARD, INK, SUB, LINE, W, H, SH
from PIL import Image, ImageDraw, ImageFilter
OUT=os.path.join(ROOT,"share","kickoff"); os.makedirs(OUT,exist_ok=True)   # 폴더 이름이 바뀌어야 배포 전 옛 그림을 잘못 올리지 않음
save=lambda im,n: im.convert("RGB").save(os.path.join(OUT,n),quality=90) or f"share/kickoff/{n}"
HEAD="첫 학기 개강"
def hl(dr,x,y,text,f,c):
    w=dr.textlength(text,font=f); dr.rectangle((x-8,y+f.size*0.6,x+w+8,y+f.size*1.16),fill=c); dr.text((x,y),text,font=f,fill=INK); return w
def phone(im,path,cx,cy,ang,scale):
    s=Image.open(os.path.join(TOOLS,"data",path)).convert("RGB"); s=s.resize((int(s.width*scale),int(s.height*scale)),Image.LANCZOS)
    fr=Image.new("RGBA",(s.width+36,s.height+36),(0,0,0,0)); d=ImageDraw.Draw(fr)
    d.rounded_rectangle((0,0,fr.width-1,fr.height-1),34,fill=INK+(255,)); fr.paste(s,(18,18))
    m=Image.new("L",fr.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,fr.width-1,fr.height-1),34,fill=255); fr.putalpha(m)
    sh=Image.new("RGBA",(fr.width+80,fr.height+80),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((40,56,40+fr.width,56+fr.height),34,fill=(60,50,30,90))
    sh=sh.filter(ImageFilter.GaussianBlur(16)); sh.paste(fr,(40,40),fr); r=sh.rotate(ang,resample=Image.BICUBIC,expand=True)
    im.paste(r,(int(cx-r.width/2),int(cy-r.height/2)),r)

F=[  # (아이콘, 색, 딱지, 제목, 설명, 화면 2장, 특징 3개, 주소)
 ("quote","b","실습 과목 1","상황 퀴즈","구체적인 상황 속 반응을 보고 MBTI 맞히기",("up_guess1.png","up_guess2.png"),
  ["상황 64개, 매번 10문제","틀려도 납득! 글자별 해설","한 글자 차이면 '아깝다' 판정"],"게임 › 상황 퀴즈"),
 ("book","v","실습 과목 2","석사과정 하루 생존기","12번의 선택으로 사는 대학원생의 하루",("up_day1.png","up_day2.png"),
  ["알람부터 자정 단톡방까지","생존 칭호 + 가짜 논문 제목","선택으로 보는 내 유형"],"게임 › 하루 생존기"),
 ("spark","o","실습 과목 3","스피드 감별","문장 보고 5초 안에 어느 성향인지 고르기",("up_speed.png","up_games.png"),
  ["15문제, 빨리 맞힐수록 고득점","감별 교수님까지 5단계 등급","친구랑 점수 대결"],"게임 › 스피드 감별"),
 ("clipboard","p","필수 과목","입학 자격시험","시험지처럼 풀고, 결과는 논문 표지로",("up_exam2.png","up_bold.png"),
  ["4교시 구성 + 쉬는 시간","결과 핵심은 굵게·밑줄","편하게 답하는 60문항"],"검사 메뉴"),
]

def cover_post():
    im,dr=frame(W,H,SITE["name"],HEAD)
    dr.text((60,180),"NOTICE No.1",font=font("Bold",30),fill=SUB)
    y=para(dr,(60,230),"첫 학기 개강!",font("ExtraBold",104),W-120,INK,gap=1.2)
    y=para(dr,(60,y),"수강 과목 안내",font("ExtraBold",104),W-120,INK,gap=1.2,mark=HL["y"])
    dr.text((60,y+16),"필수 과목 1 + 실습 과목 3 · 전부 무료",font=font("Bold",40),fill=SUB)
    y+=110; dr.rectangle((60,y,W-60,y+4),fill=INK); y+=4
    for k,(ic,c,lab,t,d,*_) in enumerate(F):
        icon(im,ic,104,y+66,32,HL[c])
        dr.text((160,y+28),t,font=font("ExtraBold",42),fill=INK)
        tag="실습" if k<3 else "필수"; f=font("ExtraBold",26); tw=dr.textlength(tag,font=f)
        dr.rectangle((W-60-tw-28,y+40,W-60,y+86),fill=HL["p"] if k<3 else HL["m"],outline=INK,width=2); dr.text((W-60-tw-14,y+46),tag,font=f,fill=INK)
        dr.text((160,y+84),d,font=font("Regular",28),fill=SUB)
        y+=132; dr.rectangle((60,y,W-60,y+(4 if k==3 else 1)),fill=INK if k==3 else LINE)
    stamp(im,W-200,300,95,["첫 학기","개강"],32)
    dr.text((60,H-190),"넘겨서 자세히 보기  →",font=font("ExtraBold",40),fill=INK)
    return im

def feature_post(k):
    ic,c,lab,t,d,shots,pts,where=F[k]
    im,dr=frame(W,H,SITE["name"],HEAD,f"— {k+2} —")
    f=font("ExtraBold",28); tw=dr.textlength(lab,font=f)
    dr.rectangle((60,160,60+tw+28,206),fill=HL[c],outline=INK,width=2); dr.text((74,166),lab,font=f,fill=INK)
    dr.text((60,224),t,font=font("ExtraBold",64),fill=INK)
    dr.text((60,312),d,font=font("Bold",34),fill=SUB)
    ImageDraw.Draw(im).ellipse((W//2-330,400,W//2+330,1060),fill=HL[c])
    phone(im,shots[0],W//2-170,720,4,0.37)
    phone(im,shots[1],W//2+175,750,-4,0.37)
    dr=ImageDraw.Draw(im); y=1080
    for j,p in enumerate(pts):
        x=60+j*330; dr.rounded_rectangle((x,y,x+310,y+90),10,fill=CARD,outline=INK,width=2)
        lines=wrap(dr,p,font("Bold",26),280)
        for li,ln in enumerate(lines[:2]): dr.text((x+155,y+45+(li-(len(lines[:2])-1)/2)*34),ln,font=font("Bold",26),fill=INK,anchor="mm")
    dr.text((60,1196),"프로필 링크 → "+where,font=font("Bold",28),fill=SUB)
    return im

def cta_post():
    im,dr=frame(W,H,SITE["name"],HEAD,"— 6 —")
    dr.text((60,190),"수강 신청",font=font("Bold",30),fill=SUB)
    y=para(dr,(60,250),"지금 바로",font("ExtraBold",96),W-120,INK,gap=1.22)
    y=para(dr,(60,y),"놀러 오세요",font("ExtraBold",96),W-120,INK,gap=1.22,mark=HL["p"])
    art(im,W-430,170,380)
    y+=50
    for k,(ic,c,lab,t,*_) in enumerate(F):
        icon(im,ic,100,y+40,28,HL[c]); dr.text((150,y+16),t,font=font("ExtraBold",40),fill=INK); y+=96
    dr.rectangle((60,y+30,W-60,y+220),fill=CARD,outline=INK,width=4)
    dr.text((100,y+60),"전부 무료 · 가입 없음",font=font("Bold",34),fill=SUB)
    hl(dr,100,y+115,"프로필 링크 → 게임 메뉴",font("ExtraBold",56),HL["y"])
    dr.text((60,H-200),"친구 태그하고 같이 해 보기",font=font("ExtraBold",38),fill=INK)
    return im

def story_cover():
    im,dr=frame(W,SH,SITE["name"],HEAD)
    art(im,(W-560)//2,200,560)
    center(dr,700,"첫 학기 개강!",font("ExtraBold",96),INK)
    f=font("ExtraBold",56); t="수강 과목 안내"; w=dr.textlength(t,font=f)
    dr.rectangle(((W-w)/2-10,840+34,(W+w)/2+10,840+66),fill=HL["p"]); center(dr,840,t,f,INK)
    y=1000
    for k,(ic,c,lab,t,d,*_) in enumerate(F):
        dr.rounded_rectangle((90,y,W-90,y+130),14,fill=CARD,outline=INK,width=3)
        icon(im,ic,170,y+65,34,HL[c]); dr.text((240,y+22),t,font=font("ExtraBold",44),fill=INK); dr.text((240,y+78),d,font=font("Regular",28),fill=SUB)
        y+=150
    center(dr,SH-250,"프로필 링크에서 바로 해 보기 ↗",font("ExtraBold",44),INK)
    return im

def story_feature(k):
    ic,c,lab,t,d,shots,pts,where=F[k]
    im,dr=frame(W,SH,SITE["name"],HEAD)
    f=font("ExtraBold",32); tw=dr.textlength(lab,font=f)
    dr.rectangle((60,170,60+tw+32,222),fill=HL[c],outline=INK,width=2); dr.text((76,176),lab,font=f,fill=INK)
    dr.text((60,248),t,font=font("ExtraBold",76),fill=INK)
    dr.text((60,350),d,font=font("Bold",38),fill=SUB)
    ImageDraw.Draw(im).ellipse((W//2-420,520,W//2+420,1360),fill=HL[c])
    phone(im,shots[0],W//2,960,0,0.55)
    dr=ImageDraw.Draw(im)
    for j,p in enumerate(pts):
        y=1420+j*86; icon(im,"spark" if j==0 else "heart" if j==1 else "cap",96,y+28,22,HL[["y","p","m"][j]])
        dr.text((140,y+6),p,font=font("Bold",40),fill=INK)
    center(dr,SH-190,"프로필 링크 → "+where,font("ExtraBold",42),INK)
    return im

if __name__=="__main__":
    imgs=[cover_post()]+[feature_post(k) for k in range(4)]+[cta_post()]
    paths=[save(im,f"p{k+1}.jpg") for k,im in enumerate(imgs)]
    stories=[save(story_cover(),"s1.jpg")]+[save(story_feature(k),f"s{k+2}.jpg") for k in range(4)]
    cap=f"""📢 MBTI 석사과정 첫 학기 수강 과목 안내
MBTI 석사과정이 첫 학기를 시작합니다! 어떤 과목이 있는지 넘겨서 확인해 보세요 👉

🕵️ 상황 퀴즈: 구체적인 상황 속 반응을 보고 MBTI 맞히기 (글자별 해설까지)
📖 석사과정 하루 생존기: 12번의 선택으로 사는 대학원생의 하루, 생존 칭호와 가짜 논문 제목 발급
⚡ 스피드 감별: 5초 안에 어느 성향인지 고르기, 감별 등급 판정
📝 입학 자격시험: 60문항 4교시 시험지, 결과는 논문 표지로

💬 해 보고 결과를 댓글로 자랑해 주세요
👯 같이 할 친구 태그하기
🎓 전부 무료! 프로필 링크 → 게임 메뉴

{tags("첫학기개강","update1",["ENFP","INTJ","ISFJ"])} #MBTI퀴즈 #MBTI게임"""
    json.dump({"_설명":"첫 학기 개강 안내 (게시물 1개 + 스토리 5장)","posts":[{"images":paths,"caption":cap}],"stories":stories},
        io.open(os.path.join(TOOLS,"data","insta_batch.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    print("게시물 6장 + 스토리 5장 준비")
