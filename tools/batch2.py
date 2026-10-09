# -*- coding: utf-8 -*-
"""
두 번째 묶음 게시 준비 (새 디자인):  python tools/batch2.py → share/batch2/ + tools/data/insta_batch.json
  - 특강 No.7~10: 주제 56~59번 (매일 게시는 6번부터 차례로 가므로 겹치지 않게 맨 뒤 주제 사용)
  - 새 고정용 3장(세 장이 이어지는 그림) → 오른쪽 조각부터 올림
  - 스토리 1장: 새 학기 공지
게시는 Actions → '인스타 여러 개 올리기'
"""
import os, sys, json, io
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from build_daily import (font, center, para, stamp, wrap, cover, group_page, cta, caption_topic, tags, icon, art, HL,
    PAPER, CARD, INK, SUB, LINE, W, H, SH, TOP)
from PIL import Image, ImageDraw, ImageFilter
OUT=os.path.join(ROOT,"share","batch2"); os.makedirs(OUT,exist_ok=True)
save=lambda im,n: im.convert("RGB").save(os.path.join(OUT,n),quality=90) or f"share/batch2/{n}"
HEAD="MBTI 석사과정 특강"
def hl(dr,x,y,text,f,c):
    w=dr.textlength(text,font=f); dr.rectangle((x-8,y+f.size*0.6,x+w+8,y+f.size*1.16),fill=c); dr.text((x,y),text,font=f,fill=INK); return w

def panorama():
    PW=W*3; im=Image.new("RGB",(PW,H),PAPER); dr=ImageDraw.Draw(im)
    dr.rectangle((90,128,PW-90,133),fill=INK); dr.rectangle((90,H-128,PW-90,H-125),fill=INK)
    for k,(ic,t,c) in enumerate([("cap","MBTI 석사과정","y"),("phone","실제 화면","b"),("clipboard","커리큘럼","m")]):
        icon(im,ic,k*W+122,82,30,HL[c]); dr.text((k*W+160,62),t,font=font("ExtraBold",34),fill=INK)
        t2=f"— {k+1} —"; dr.text((k*W+W-100-dr.textlength(t2,font=font("Bold",28)),H-102),t2,font=font("Bold",28),fill=SUB)
    # 1장: 일러스트 + 이름
    art(im,120,170,560)
    dr.text((100,640),"MBTI 과몰입러를 위한 가상의 대학원",font=font("Bold",36),fill=SUB)
    dr.text((94,690),"MBTI",font=font("ExtraBold",200),fill=INK)
    hl(dr,100,920,"석사과정",font("ExtraBold",130),HL["p"])
    stamp(im,W-230,1060,112,["신입생","모집중"],40)
    dr.text((100,1130),"@"+SITE["insta"],font=font("ExtraBold",36),fill=INK)
    # 2장: 휴대폰 화면 두 개
    def phone(path,cx,cy,ang,scale):
        s=Image.open(os.path.join(TOOLS,"data",path)).convert("RGB"); s=s.resize((int(s.width*scale),int(s.height*scale)))
        fr=Image.new("RGBA",(s.width+40,s.height+40),(0,0,0,0)); d=ImageDraw.Draw(fr)
        d.rounded_rectangle((0,0,fr.width-1,fr.height-1),36,fill=INK+(255,)); fr.paste(s,(20,20))
        m=Image.new("L",fr.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,fr.width-1,fr.height-1),36,fill=255); fr.putalpha(m)
        sh=Image.new("RGBA",(fr.width+80,fr.height+80),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((40,56,40+fr.width,56+fr.height),36,fill=(60,50,30,90))
        sh=sh.filter(ImageFilter.GaussianBlur(18)); sh.paste(fr,(40,40),fr); r=sh.rotate(ang,resample=Image.BICUBIC,expand=True)
        im.paste(r,(int(cx-r.width/2),int(cy-r.height/2)),r)
    ImageDraw.Draw(im).ellipse((W+170,330,W+910,1070),fill=HL["b"])
    phone("shot_home.png",W+380,600,5,0.47)
    phone("shot_result.png",W+700,660,-4,0.47)
    dr=ImageDraw.Draw(im)
    t="검사 결과가 논문 표지로 나와요"; f=font("Bold",36); w=dr.textlength(t,font=f); hl(dr,W+540-w/2,1140,t,f,HL["y"])
    # 3장: 커리큘럼 표 (아이콘 + 형광펜)
    x=2*W+100; y=180
    rows=[("clipboard","p","자격시험","무료 MBTI 검사 60문항"),("balance","m","토론","밸런스 게임 A vs B"),("quote","b","퀴즈","대사 보고 MBTI 맞히기"),
          ("heart","v","궁합","우리 둘 공동 연구 적합도"),("calendar","o","세미나","매일 08:00 유형별 반응")]
    for k,(ic,c,a,b) in enumerate(rows):
        icon(im,ic,x+42,y+62,36,HL[c])
        dr.text((x+110,y+24),a,font=font("ExtraBold",46),fill=INK)
        dr.text((x+110,y+86),b,font=font("Regular",32),fill=SUB)
        y+=140; dr.rectangle((x,y,x+880,y+1),fill=LINE)
    dr.rectangle((x,y+40,x+880,y+250),fill=CARD,outline=INK,width=4)
    dr.text((x+40,y+70),"전부 무료 · 가입 없음",font=font("Bold",34),fill=SUB)
    hl(dr,x+40,y+125,"프로필 링크에서 입학 →",font("ExtraBold",58),HL["y"])
    pre="pin3_" if "--pins" in sys.argv else "pin_"
    paths=[save(im.crop((k*W,0,(k+1)*W,H)),f"{pre}{k+1}.jpg") for k in range(3)]
    im.resize((PW//3,H//3)).save(os.path.join(ROOT,"brand","_pin2_preview.png"))
    return paths,im

def topic_post(i,no):
    tp=TOP[i]; label=f"SPECIAL No.{no}"
    imgs=[cover(tp["title"],tp["sub"],HEAD,no,label)]+[group_page(tp["title"],g,tp["lines"],k+2,HEAD) for k,g in enumerate(GROUPS)]+[cta(head=HEAD)]
    return [save(im,f"t{no}_{k+1}.jpg") for k,im in enumerate(imgs)]

if __name__=="__main__" and "--pins" in sys.argv:
    # 고정 3장만 새 학사모 그림으로 다시 (2026-10-10). 캡션 첫 줄이 이전과 달라야 '이미 올림'으로 건너뛰지 않음
    pins,_=panorama()
    caps=[("📌 커리큘럼 안내 | MBTI 석사과정 📚","커리큘럼"),("📌 실제 화면 미리보기 | 검사·궁합·게임 📱","실제화면"),("📌 MBTI 석사과정 🎓 MBTI 과몰입러를 위한 가상의 대학원","MBTI석사과정")]
    body=["""⚖️ 토론: 밸런스 게임 A vs B
🕵️ 퀴즈: 대사 보고 MBTI 맞히기
💞 궁합: 우리 둘 공동 연구 적합도
📝 자격시험: 무료 MBTI 검사 60문항
📅 세미나: 매일 아침 8시 유형별 반응
👇 전부 무료! 프로필 링크에서 입학하세요""","""검사를 마치면 내 유형이 논문 표지처럼 나오고, 성향 비율·궁합·게임까지 바로 즐길 수 있어요.
👇 프로필 링크에서 무료로""","""등록금 0원 · 가입 없음 · 졸업 시험 없음
💬 댓글에 내 유형을 남기면 연구 자료 링크로 답장해 드려요
팔로우하면 매일 아침 세미나 자동 수강 📅"""]
    posts=[{"images":[pins[n-1]],"caption":f"{caps[k][0]}\n{body[k]}\n\n{tags(caps[k][1],'pin3_'+str(n))}"} for k,n in enumerate([3,2,1])]
    json.dump({"_설명":"고정 3장 다시 올리기 (새 학사모 그림)","posts":posts,"stories":[]},
        io.open(os.path.join(TOOLS,"data","insta_batch.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    print("고정 3장 준비"); sys.exit(0)
if __name__=="__main__":
    posts=[]
    for no,i in zip(range(7,11),range(56,60)):
        posts.append({"images":topic_post(i,no),"caption":caption_topic(TOP[i],f"📚 MBTI 석사과정 특강 No.{no}",f"batch2_{i}")})
    pins,pano=panorama()
    caps=[f"""📌 MBTI 석사과정 커리큘럼 📚
⚖️ 토론: 밸런스 게임 A vs B
🕵️ 퀴즈: 대사 보고 MBTI 맞히기
💞 궁합: 우리 둘 공동 연구 적합도
📝 자격시험: 무료 MBTI 검사 60문항
📅 세미나: 매일 아침 8시 유형별 반응
👇 전부 무료! 프로필 링크에서 입학하세요

{tags("커리큘럼","pin2_3")}""",
f"""📌 실제 화면 미리보기 📱
검사를 마치면 내 유형이 논문 표지처럼 나오고, 성향 비율·궁합·게임까지 바로 즐길 수 있어요.
👇 프로필 링크에서 무료로

{tags("실제화면","pin2_2")}""",
f"""📌 MBTI 과몰입러를 위한 가상의 대학원, MBTI 석사과정 🎓
등록금 0원 · 가입 없음 · 졸업 시험 없음
💬 댓글에 내 유형을 남기면 연구 자료 링크로 답장해 드려요
팔로우하면 매일 아침 세미나 자동 수강 📅

{tags("MBTI석사과정","pin2_1")}"""]
    for k,n in enumerate([3,2,1]): posts.append({"images":[pins[n-1]],"caption":caps[k]})
    st=Image.new("RGB",(W,SH),PAPER); st.paste(Image.open(os.path.join(OUT,"pin_1.jpg")),(0,(SH-H)//2))
    d=ImageDraw.Draw(st); center(d,200,"새 학기 개강!",font("ExtraBold",80),INK); center(d,SH-250,"프로필 들러서 고정 게시물 확인하기",font("Bold",40),SUB)
    stories=[save(st,"story_1.jpg")]
    json.dump({"_설명":"두 번째 묶음(새 디자인). 위에서부터 차례로 게시","posts":posts,"stories":stories},
        io.open(os.path.join(TOOLS,"data","insta_batch.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    print("게시물",len(posts),"개 / 스토리",len(stories),"장")
