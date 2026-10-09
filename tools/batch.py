# -*- coding: utf-8 -*-
"""
첫날 묶음 게시 준비:  python tools/batch.py  → share/batch/ 이미지 + tools/data/insta_batch.json
  - 콘텐츠 6개: insta_topics 0~5번 주제를 '특강 No.1~6'으로 (매일 게시는 site.json topic_offset=6부터 이어서)
  - 고정용 3장: 세 장이 이어지는 한 장짜리 그림(3240×1350)을 1080×1350 세 조각으로. 오른쪽 조각부터 올려야 프로필에서 왼→오 순서가 맞음
  - 스토리 3장: 개강 안내 / 특강 1 요약 / 토론 주제
게시는 Actions → '인스타 여러 개 올리기'(batch.yml, tools/post_batch.py)
실제 화면 사진 tools/data/shot_result.png·shot_match.png는 사이트를 Pretendard로 띄워 캡처한 것
"""
import os, sys, json, io
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from build_daily import (font, center, para, stamp, frame, wrap, cover, group_page, cta, story_lines, story_balance, caption_topic, tags,
    PAPER, CARD, INK, SUB, MARK, LINE, GC, W, H, SH, TOP, BAL)
from PIL import Image, ImageDraw, ImageFilter
OUT=os.path.join(ROOT,"share","batch"); os.makedirs(OUT,exist_ok=True)
save=lambda im,n: im.convert("RGB").save(os.path.join(OUT,n),quality=90) or f"share/batch/{n}"
HEAD="MBTI 석사과정 특강"

def hl(dr,x,y,text,f,fill=INK):
    w=dr.textlength(text,font=f); dr.rectangle((x-8,y+f.size*0.6,x+w+8,y+f.size*1.16),fill=MARK); dr.text((x,y),text,font=f,fill=fill)

def panorama():
    PW=W*3; im=Image.new("RGB",(PW,H),PAPER); dr=ImageDraw.Draw(im)
    dr.rectangle((90,120,PW-90,126),fill=INK); dr.rectangle((90,H-130,PW-90,H-127),fill=INK)   # 세 장을 잇는 굵은 줄
    for k,t in enumerate(["MBTI 석사과정","실제 심사 결과 화면","표 1. 커리큘럼"]):
        dr.text((k*W+100,62),t,font=font("ExtraBold",32),fill=INK)
    for k,t in enumerate(["— 1 —","— 2 —","— 3 —"]):
        dr.text((k*W+W-100-dr.textlength(t,font=font("Bold",28)),H-105),t,font=font("Bold",28),fill=SUB)
    # 1장
    x=100
    dr.text((x,220),"MBTI만 연구하는 가상의 대학원",font=font("Bold",38),fill=SUB)
    dr.text((x-6,280),"MBTI",font=font("ExtraBold",250),fill=INK)
    hl(dr,x,560,"석사과정",font("ExtraBold",150))
    para(dr,(x,800),"등록금 0원 · 가입 없음 · 졸업 시험 없음. 매일 아침 8시 세미나가 열려요.",font("Regular",40),W-200,SUB,gap=1.55)
    stamp(im,W-260,1050,120,["신입생","모집중"],42)
    dr.text((x,1090),"@"+SITE["insta"],font=font("ExtraBold",40),fill=INK)
    # 2장: 휴대폰 화면 두 개
    def phone(path,cx,cy,ang,scale):
        s=Image.open(os.path.join(TOOLS,"data",path)).convert("RGB"); s=s.resize((int(s.width*scale),int(s.height*scale)))
        fr=Image.new("RGBA",(s.width+40,s.height+40),(0,0,0,0)); d=ImageDraw.Draw(fr)
        d.rounded_rectangle((0,0,fr.width-1,fr.height-1),36,fill=INK+(255,)); fr.paste(s,(20,20))
        m=Image.new("L",fr.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,fr.width-1,fr.height-1),36,fill=255); fr.putalpha(m)
        sh=Image.new("RGBA",(fr.width+80,fr.height+80),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((40,56,40+fr.width,56+fr.height),36,fill=(60,50,30,90))
        sh=sh.filter(ImageFilter.GaussianBlur(18)); sh.paste(fr,(40,40),fr); r=sh.rotate(ang,resample=Image.BICUBIC,expand=True)
        im.paste(r,(int(cx-r.width/2),int(cy-r.height/2)),r)
    phone("shot_result.png",W+380,590,4,0.49)
    phone("shot_match.png",W+700,650,-4,0.49)
    dr=ImageDraw.Draw(im)
    center_x=W+540; t="결과 페이지가 논문 표지로 나와요"; dr.text((center_x-dr.textlength(t,font=font("Bold",36))/2,1145),t,font=font("Bold",36),fill=SUB)
    # 3장: 커리큘럼 표 + 입학시험 안내
    x=2*W+100; y=200
    dr.rectangle((x,y,x+880,y+4),fill=INK); y+=4
    for k,(a,b) in enumerate([("자격시험","무료 MBTI 검사 60문항 · 7분"),("세미나","매일 08:00 상황별 16유형 반응"),("유형 연구","일요일마다 한 유형 깊이 파기"),("실습","궁합 · 대사 맞히기 · 밸런스 게임")]):
        dr.text((x,y+30),a,font=font("ExtraBold",44),fill=INK)
        dr.text((x+260,y+38),b,font=font("Regular",34),fill=SUB)
        y+=120; dr.rectangle((x,y,x+880,y+(4 if k==3 else 1)),fill=INK if k==3 else LINE)
    dr.rectangle((x,y+60,x+880,y+330),fill=CARD,outline=INK,width=4)
    dr.text((x+40,y+90),"입학시험은 프로필 링크에서",font=font("Bold",36),fill=SUB)
    hl(dr,x+40,y+150,"무료로 응시하기 →",font("ExtraBold",64))
    dr.text((x+40,y+250),SITE["url"].replace("https://",""),font=font("Bold",32),fill=INK)
    paths=[]
    for k in range(3): paths.append(save(im.crop((k*W,0,(k+1)*W,H)),f"pin_{k+1}.jpg"))
    im.resize((PW//3,H//3)).save(os.path.join(OUT,"_pin_preview.png"))
    return paths

def topic_post(i):
    tp=TOP[i]; label=f"SPECIAL No.{i+1}"
    imgs=[cover(tp["title"],tp["sub"],HEAD,i+1,label)]+[group_page(tp["title"],g,tp["lines"],k+2,HEAD) for k,g in enumerate(GROUPS)]+[cta(head=HEAD)]
    return [save(im,f"t{i+1}_{k+1}.jpg") for k,im in enumerate(imgs)]

if __name__=="__main__":
    posts=[]
    for i in range(6):
        posts.append({"images":topic_post(i),"caption":caption_topic(TOP[i],f"📚 MBTI 석사과정 특강 No.{i+1}",f"batch{i}")})
    pins=panorama()
    caps=[f"""📌 MBTI 석사과정 | 입학 안내
무료 MBTI 검사(60문항, 7분)부터 궁합·맞히기·밸런스 게임까지 전부 무료예요.
🎓 프로필 링크에서 바로 응시하세요
※ 공식 MBTI 검사가 아닌 재미용 성격유형 검사예요

{tags("입학안내","pin3")}""",
f"""📌 실제 심사 결과 화면이에요 📄
검사를 마치면 내 유형이 논문 표지처럼 나오고, 네 가지 성향 비율과 궁합 점수까지 볼 수 있어요.
🎓 프로필 링크에서 무료로 확인

{tags("결과화면","pin2")}""",
f"""📌 MBTI만 연구하는 가상의 대학원, MBTI 석사과정 🎓
등록금 0원 · 가입 없음 · 졸업 시험 없음
📅 매일 아침 8시 오늘의 세미나 / 일요일 유형 연구 / 스토리 토론 주제
💬 댓글에 내 유형을 남기면 연구 자료 링크로 답장해 드려요

{tags("MBTI석사과정","pin1")}"""]
    for k,n in enumerate([3,2,1]): posts.append({"images":[pins[n-1]],"caption":caps[k]})   # 오른쪽 조각부터
    intro=Image.open(os.path.join(ROOT,"share","intro","1.jpg")); s1=Image.new("RGB",(W,SH),PAPER); s1.paste(intro,(0,(SH-H)//2))
    stories=[save(s1,"story_1.jpg"),save(story_lines(TOP[0]["title"],TOP[0]["lines"],HEAD),"story_2.jpg"),save(story_balance(BAL[0],1,HEAD),"story_3.jpg")]
    json.dump({"_설명":"위에서부터 차례로 게시. images 1장=사진, 여러 장=넘겨 보기. stories는 게시물 다음에 스토리로","posts":posts,"stories":stories},
        io.open(os.path.join(TOOLS,"data","insta_batch.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    print("게시물",len(posts),"개 / 스토리",len(stories),"장 준비 완료")
