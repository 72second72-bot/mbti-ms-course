# -*- coding: utf-8 -*-
"""프로필 사진 시안 3종 → brand/profile_A~C.png (1080×1080, 동그랗게 잘려도 안전하게 가운데 배치)
A 교표(대학 엠블럼) / B 일러스트+글자 / C 색 형광펜 글자"""
import os, sys, math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from build_daily import font, center, icon, art, HL, PAPER, CARD, INK, SUB, STAMP
from PIL import Image, ImageDraw
S=1080; C=S//2
def ring_text(im,text,r,size,start=-90,track=0.12,fill=INK,bottom=False):
    """원 둘레에 글자를 한 자씩 돌려 붙임. 글자 폭만큼 각도를 나눠 자연스럽게 (bottom=True면 아래쪽에서 바로 읽히게)"""
    f=font("ExtraBold",size); d0=ImageDraw.Draw(im)
    ws=[d0.textlength(ch,font=f)+size*track for ch in text]; total=sum(ws)
    spread=total/r*180/math.pi; acc=0
    for ch,w in zip(text,ws):
        frac=(acc+w/2)/total; acc+=w
        a=start-spread/2+spread*frac if not bottom else start+spread/2-spread*frac
        t=Image.new("RGBA",(size*2,size*2),(0,0,0,0)); d=ImageDraw.Draw(t)
        d.text((size-d.textlength(ch,font=f)/2,size*0.45),ch,font=f,fill=fill)
        t=t.rotate(-(a+90) if not bottom else -(a-90),resample=Image.BICUBIC)
        x=C+r*math.cos(math.radians(a)); y=C+r*math.sin(math.radians(a))
        im.paste(t,(int(x-size),int(y-size)),t)
def A():
    im=Image.new("RGB",(S,S),PAPER); d=ImageDraw.Draw(im)
    d.ellipse((60,60,S-60,S-60),fill=HL["y"],outline=INK,width=10)
    d.ellipse((215,215,S-215,S-215),fill=CARD,outline=INK,width=6)
    ring_text(im,"MBTI 석사과정",383,80,start=-90,track=0.18)
    ring_text(im,"M.S. IN PERSONALITY",390,46,start=90,track=0.35,bottom=True)
    for a in (180,0):   # 양옆 별
        x=C+385*math.cos(math.radians(a)); d.text((x-18,C-30),"★",font=font("ExtraBold",44),fill=INK)
    d.ellipse((C-130,C-200,C+130,C+60),fill=HL["p"]); icon(im,"cap",C,C-70,190)
    center(d,C+40,"MBTI",font("ExtraBold",120),INK,S)
    center(d,C+178,"EST. 2026",font("Bold",34),SUB,S)
    im.save(os.path.join(ROOT,"brand","profile_A.png"))
def B():
    im=Image.new("RGB",(S,S),PAPER); d=ImageDraw.Draw(im)
    art(im,(S-560)//2,150,560)
    center(d,600,"MBTI",font("ExtraBold",170),INK,S)
    f2=font("ExtraBold",104); w=d.textlength("석사과정",font=f2)
    d.rectangle(((S-w)/2-10,800+58,(S+w)/2+10,800+112),fill=HL["p"]); center(d,800,"석사과정",f2,INK,S)
    im.save(os.path.join(ROOT,"brand","profile_B.png"))
def Cc():
    im=Image.new("RGB",(S,S),PAPER); d=ImageDraw.Draw(im)
    f=font("ExtraBold",230); cols=[HL["y"],HL["p"],HL["m"],HL["b"]]
    x=(S-d.textlength("MBTI",font=f))/2; y=330
    for ch,c in zip("MBTI",cols):
        w=d.textlength(ch,font=f); d.rectangle((x-4,y+140,x+w+4,y+250),fill=c); d.text((x,y),ch,font=f,fill=INK); x+=w
    icon(im,"cap",C,250,150)
    center(d,640,"석사과정",font("ExtraBold",110),INK,S)
    center(d,790,"M.S. in Personality",font("Bold",40),SUB,S)
    im.save(os.path.join(ROOT,"brand","profile_C.png"))
if __name__=="__main__":
    A();B();Cc(); print("brand/profile_A~C.png")
