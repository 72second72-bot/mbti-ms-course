# -*- coding: utf-8 -*-
"""링크 미리보기 이미지(1200×630): og.png(사이트) + og/XXXX.png(16유형).  python tools/og_make.py"""
import os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from build_daily import font, center, para, stamp, icon, art, HL, GHL, PAPER, CARD, INK, SUB, MARK, GC, LINE
from PIL import Image, ImageDraw
T=load("types")
def base():
    im=Image.new("RGB",(1200,630),PAPER); dr=ImageDraw.Draw(im)
    icon(im,"cap",80,64,36); dr.text((112,44),SITE["name"],font=font("ExtraBold",34),fill=INK)
    dr.rectangle((60,100,1140,104),fill=INK)
    return im,dr
def og_site():
    """사이트 대표 미리보기 (2026-10-10 A안: 검사보다 게임·궁합을 앞세움) — 왼쪽 질문 문구, 오른쪽 상황 퀴즈 화면 느낌 카드"""
    im,dr=base()
    f=font("ExtraBold",84)
    dr.text((60,150),"이 반응,",font=f,fill=INK)
    w=dr.textlength("무슨 유형",font=f)
    dr.rectangle((54,250+50,66+w,250+96),fill=HL["y"])
    dr.text((60,250),"무슨 유형",font=f,fill=INK); dr.text((76+w,250),"일까?",font=f,fill=INK)
    dr.text((60,400),"상황 퀴즈 · 밸런스 게임 · 궁합",font=font("Bold",36),fill=SUB)
    x=60
    for t,c in (("16유형 연구 자료","v"),("케미 그래프","m"),("싸움 TOP3","p")):
        tw=dr.textlength(t,font=font("Bold",26)); dr.rectangle((x,470,x+tw+28,516),fill=HL[c]); dr.text((x+14,477),t,font=font("Bold",26),fill=INK); x+=tw+40
    # 오른쪽: 상황 퀴즈 카드 (사이트 문제 카드처럼 노란 그림자)
    X0,Y0,X1,Y1=700,140,1140,560
    dr.rectangle((X0+12,Y0+12,X1+12,Y1+12),fill=HL["y"]); dr.rectangle((X0,Y0,X1,Y1),fill=CARD,outline=INK,width=3)
    dr.text((X0+30,Y0+28),"실습 01 · 상황 퀴즈  Q.3",font=font("Bold",22),fill=SUB)
    for i,l in enumerate(("친구가 '나 오늘 좀 우울해'","보내자마자 전화부터 건다")):
        dr.text((X0+30,Y0+70+i*44),l,font=font("ExtraBold",30),fill=INK)
    opts=(("ENFP","m",True),("ISTJ",None,False),("INTP",None,False),("ESFJ",None,False))
    for k,(t,c,on) in enumerate(opts):
        bx=X0+30+(k%2)*196; by=Y0+186+(k//2)*84
        dr.rectangle((bx,by,bx+182,by+68),fill=HL[c] if on else CARD,outline=INK if on else LINE,width=3 if on else 2)
        center(dr,t,(bx+91,by+34),font("ExtraBold",34),INK) if False else dr.text((bx+91,by+34),t,font=font("ExtraBold",34),fill=INK,anchor="mm")
    dr.text((X0+30,Y1-52),"정답률 63% · 10문제",font=font("Bold",22),fill=SUB)
    stamp(im,1078,528,56,["정답!"],28)
    im.save(os.path.join(ROOT,"og.png"))
def og_type(t):
    d=T[t]; im,dr=base()
    dr.text((60,140),f"유형 연구 No.{TYPES.index(t)+1:02d}",font=font("Bold",30),fill=SUB)
    dr.rectangle((60,196,140,204),fill=GC[group(t)]); art(im,820,200,320)
    dr.text((52,210),t,font=font("ExtraBold",180),fill=INK)
    f=font("ExtraBold",56); w=dr.textlength(d["nick"],font=f)
    dr.rectangle((56,430+34,64+w,430+64),fill=GHL[group(t)]); dr.text((60,430),d["nick"],font=f,fill=INK)
    para(dr,(60,520),d["one"],font("Regular",32),1080,SUB)
    os.makedirs(os.path.join(ROOT,"og"),exist_ok=True); im.save(os.path.join(ROOT,"og",f"{t}.png"))
if __name__=="__main__":
    og_site(); [og_type(t) for t in TYPES]; print("미리보기 이미지 17장 완료")
