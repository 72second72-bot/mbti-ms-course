# -*- coding: utf-8 -*-
"""링크 미리보기 이미지(1200×630): og.png(사이트) + og/XXXX.png(16유형).  python tools/og_make.py"""
import os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from build_daily import font, center, para, stamp, icon, art, HL, GHL, PAPER, CARD, INK, SUB, MARK, GC
from PIL import Image, ImageDraw
T=load("types")
def base():
    im=Image.new("RGB",(1200,630),PAPER); dr=ImageDraw.Draw(im)
    icon(im,"cap",80,64,36); dr.text((112,44),SITE["name"],font=font("ExtraBold",34),fill=INK)
    dr.rectangle((60,100,1140,104),fill=INK)
    return im,dr
def og_site():
    im,dr=base()
    dr.text((60,150),"당신의 유형을",font=font("ExtraBold",92),fill=INK)
    f=font("ExtraBold",92); w=dr.textlength("심사",font=f)
    dr.rectangle((54,262+56,66+w,262+104),fill=HL["p"])
    dr.text((60,262),"심사",font=f,fill=INK); dr.text((70+w,262),"해 드립니다",font=f,fill=INK)
    dr.text((60,420),"무료 MBTI 검사 60문항 · 16유형 풀이 · 궁합 · 게임",font=font("Bold",36),fill=SUB)
    art(im,790,150,360); stamp(im,1060,470,80,["무료","검사"],32)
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
