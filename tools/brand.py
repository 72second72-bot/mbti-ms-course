# -*- coding: utf-8 -*-
"""
계정 꾸미기 이미지:  python tools/brand.py
  brand/profile.png            프로필 사진 1080×1080 (동그랗게 잘려도 글자가 안 잘리게 가운데 배치)
  brand/highlight_*.png        하이라이트 표지 1080×1920 5종
  share/intro/1~3.jpg          고정 게시물 '개강 안내' 3장 (tools/post_intro.py가 게시)
API로는 프로필 사진·소개·하이라이트를 바꿀 수 없어서 brand/ 이미지는 운영자가 앱에서 직접 올림 (배포 제외)
"""
import os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from build_daily import font, center, para, stamp, frame, wrap, icon, art, HL, PAPER, CARD, INK, SUB, MARK, LINE, GC, W, H
from PIL import Image, ImageDraw
os.makedirs(os.path.join(ROOT,"brand"),exist_ok=True); os.makedirs(os.path.join(ROOT,"share","intro"),exist_ok=True)
def hl(dr,x,y,text,f):
    w=dr.textlength(text,font=f); dr.rectangle((x-8,y+f.size*0.6,x+w+8,y+f.size*1.16),fill=MARK); dr.text((x,y),text,font=f,fill=INK)

def profile():
    S=1080; im=Image.new("RGB",(S,S),PAPER); dr=ImageDraw.Draw(im)
    art(im,(S-560)//2,150,560)                       # 학사모·학위증·책 일러스트 (사이트 첫 화면과 같은 그림)
    center(dr,600,"MBTI",font("ExtraBold",170),INK,S)
    f2=font("ExtraBold",104); w=dr.textlength("석사과정",font=f2)
    dr.rectangle(((S-w)/2-10,800+58,(S+w)/2+10,800+112),fill=HL["p"]); center(dr,800,"석사과정",f2,INK,S)
    im.save(os.path.join(ROOT,"brand","profile.png"))

def highlight(name,word,sub,ic,c):
    im=Image.new("RGB",(1080,1920),PAPER); dr=ImageDraw.Draw(im)
    dr.ellipse((190,610,890,1310),fill=HL[c],outline=INK,width=8)
    icon(im,ic,540,860,180)
    f=font("ExtraBold",110 if len(word)<=3 else 92); center(dr,1020,word,f,INK,1080)
    center(dr,1160,sub,font("Bold",44),INK,1080)
    im.save(os.path.join(ROOT,"brand",f"highlight_{name}.png"))

def intro():
    head="개강 안내"
    # 1장: 표지
    im,dr=frame(W,H,SITE["name"],head)
    dr.text((60,190),"NOTICE No.0",font=font("Bold",30),fill=SUB)
    y=para(dr,(60,250),"MBTI 석사과정",font("ExtraBold",104),W-120,INK,gap=1.22)
    y=para(dr,(60,y),"개강 안내",font("ExtraBold",104),W-120,INK,gap=1.22,mark=True)
    para(dr,(60,y+30),"MBTI만 연구하는 가상의 대학원이 문을 열었습니다. 등록금 없음, 졸업 시험 없음.",font("Regular",40),W-120,SUB,gap=1.55)
    stamp(im,W-220,H-320,115,["신입생","모집중"],40)
    dr.text((60,H-200),"넘겨서 커리큘럼 보기  →",font=font("ExtraBold",40),fill=INK)
    im.save(os.path.join(ROOT,"share","intro","1.jpg"),quality=90)
    # 2장: 커리큘럼 (표)
    im,dr=frame(W,H,SITE["name"],head,"— 2 —")
    dr.text((60,160),"표 1. 커리큘럼",font=font("ExtraBold",56),fill=INK)
    rows=[("매일 08:00","오늘의 세미나","상황별 16유형 반응을 표로 정리"),("일요일","유형 연구","한 주에 한 유형씩 깊이 파기"),
          ("매일 스토리","토론 주제","A vs B 밸런스 게임, 답장으로 제출"),("댓글","개별 지도","내 유형을 남기면 연구 자료 링크로 답장")]
    y=270; dr.rectangle((60,y,W-60,y+4),fill=INK); y+=4
    for k,(a,b,c) in enumerate(rows):
        dr.text((60,y+34),a,font=font("Bold",32),fill=SUB)
        dr.text((330,y+28),b,font=font("ExtraBold",46),fill=INK)
        para(dr,(330,y+96),c,font("Regular",32),W-390,SUB)
        y+=190; dr.rectangle((60,y,W-60,y+(4 if k==3 else 1)),fill=INK if k==3 else LINE)
    dr.text((60,y+20),"* 모든 과목 무료, 출석 체크 없음",font=font("Regular",28),fill=SUB)
    im.save(os.path.join(ROOT,"share","intro","2.jpg"),quality=90)
    # 3장: 입학시험
    im,dr=frame(W,H,SITE["name"],head,"— 3 —")
    dr.text((60,190),"입학 절차",font=font("Bold",30),fill=SUB)
    y=para(dr,(60,250),"먼저 내 유형부터",font("ExtraBold",92),W-120,INK,gap=1.25)
    y=para(dr,(60,y),"심사받으세요",font("ExtraBold",92),W-120,INK,gap=1.25,mark=True)
    steps=["프로필 링크에서 자격시험(60문항, 7분) 응시","결과 페이지에서 성향 비율과 연구 자료 확인","궁합·맞히기·밸런스 게임으로 실습"]
    y+=60
    for k,s in enumerate(steps):
        dr.rectangle((60,y,W-60,y+130),fill=CARD,outline=INK,width=3)
        dr.text((95,y+38),f"0{k+1}",font=font("ExtraBold",44),fill=INK)
        dr.text((200,y+42),s,font=font("Bold",38),fill=INK); y+=150
    dr.text((60,H-260),"팔로우하면 매일 아침 세미나 자동 수강",font=font("ExtraBold",40),fill=INK)
    dr.text((60,H-200),"무료 · 가입 없음 · 공식 MBTI 검사 아님(재미용)",font=font("Regular",32),fill=SUB)
    im.save(os.path.join(ROOT,"share","intro","3.jpg"),quality=90)

if __name__=="__main__":
    profile()
    for n,w,s,i,c in [("notice","공지","개강 안내","cap","y"),("test","검사","무료 MBTI","clipboard","p"),("seminar","세미나","오늘의 MBTI","calendar","m"),
                      ("types","유형연구","16유형","book","b"),("debate","토론","밸런스 게임","balance","v")]: highlight(n,w,s,i,c)
    intro(); print("brand/ 6장 + share/intro/ 3장 완료")
