# -*- coding: utf-8 -*-
"""고정 게시물 3장 v4 (2026-10-10): 일반 피드(종이색)와 확 구분되게 배경색을 바꾼 버전.
  python tools/pins_v4.py [dark|yellow]  → share/pin4/{테마}_1~3.jpg + 프로필 그리드 미리보기
"""
import os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from build_daily import font, stamp, icon, art, HL, PAPER, CARD, INK, SUB, LINE, W, H
from PIL import Image, ImageDraw, ImageFilter
THEME=sys.argv[1] if len(sys.argv)>1 else "dark"
C={"dark":dict(bg=INK,fg=(246,243,234),sub=(186,180,166),line=(80,78,70),card=(40,39,35),frame=(246,243,234)),
   "yellow":dict(bg=HL["y"],fg=INK,sub=(92,80,30),line=(214,190,70),card=CARD,frame=INK)}[THEME]
OUT=os.path.join(ROOT,"share","pin4"); os.makedirs(OUT,exist_ok=True)
def hl(dr,x,y,text,f,c):
    w=dr.textlength(text,font=f); top=0.18 if THEME=="dark" else 0.6   # 검정 배경에선 글자 전체를 형광펜으로 감쌈
    dr.rectangle((x-12,y+f.size*top,x+w+12,y+f.size*1.2),fill=c); dr.text((x,y),text,font=f,fill=INK); return w
def panorama():
    PW=W*3; im=Image.new("RGB",(PW,H),C["bg"]); dr=ImageDraw.Draw(im)
    dr.rectangle((90,128,PW-90,133),fill=C["fg"]); dr.rectangle((90,H-128,PW-90,H-125),fill=C["fg"])
    for k,(ic,t,c) in enumerate([("cap","MBTI 석사과정","y"),("phone","실제 화면","b"),("clipboard","커리큘럼","m")]):
        icon(im,ic,k*W+122,82,30,HL[c]); dr.text((k*W+160,62),t,font=font("ExtraBold",34),fill=C["fg"])
        # 고정 표시: 오른쪽 위 'PINNED' 꼬리표
        tag=f"고정 {k+1}/3"; f=font("ExtraBold",28); tw=dr.textlength(tag,font=f)
        dr.rectangle((k*W+W-110-tw,58,k*W+W-90,104),fill=HL["p"]); dr.text((k*W+W-100-tw,64),tag,font=f,fill=INK)
    art(im,120,170,560)
    dr.text((100,640),"MBTI 과몰입러를 위한 가상의 대학원",font=font("Bold",36),fill=C["sub"])
    dr.text((94,690),"MBTI",font=font("ExtraBold",200),fill=C["fg"])
    hl(dr,100,920,"석사과정",font("ExtraBold",130),HL["p"])
    stamp(im,W-230,1060,112,["신입생","모집중"],40)
    dr.text((100,1130),"@"+SITE["insta"],font=font("ExtraBold",36),fill=C["fg"])
    def phone(path,cx,cy,ang,scale):
        s=Image.open(os.path.join(TOOLS,"data",path)).convert("RGB"); s=s.resize((int(s.width*scale),int(s.height*scale)))
        fr=Image.new("RGBA",(s.width+40,s.height+40),(0,0,0,0)); d=ImageDraw.Draw(fr)
        d.rounded_rectangle((0,0,fr.width-1,fr.height-1),36,fill=(25,25,23,255),outline=C["frame"]+(255,),width=5); fr.paste(s,(20,20))
        m=Image.new("L",fr.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,fr.width-1,fr.height-1),36,fill=255); fr.putalpha(m)
        sh=Image.new("RGBA",(fr.width+80,fr.height+80),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((40,56,40+fr.width,56+fr.height),36,fill=(0,0,0,110))
        sh=sh.filter(ImageFilter.GaussianBlur(18)); sh.paste(fr,(40,40),fr); r=sh.rotate(ang,resample=Image.BICUBIC,expand=True)
        im.paste(r,(int(cx-r.width/2),int(cy-r.height/2)),r)
    ImageDraw.Draw(im).ellipse((W+170,330,W+910,1070),fill=HL["b"])
    phone("shot_home.png",W+380,600,5,0.47); phone("shot_result.png",W+700,660,-4,0.47)
    dr=ImageDraw.Draw(im)
    t="검사 결과가 논문 표지로 나와요"; f=font("Bold",36); w=dr.textlength(t,font=f); hl(dr,W+540-w/2,1140,t,f,HL["y"] if THEME=="dark" else HL["p"])
    x=2*W+100; y=180
    rows=[("clipboard","p","자격시험","무료 MBTI 검사 60문항"),("balance","m","토론","밸런스 게임 A vs B"),("quote","b","퀴즈","상황 보고 MBTI 맞히기"),
          ("heart","v","궁합","케미 그래프 · 싸움 TOP3"),("calendar","o","세미나","매일 08:00 유형별 반응")]
    for k,(ic,c,a,b) in enumerate(rows):
        icon(im,ic,x+42,y+62,36,HL[c])
        dr.text((x+110,y+24),a,font=font("ExtraBold",46),fill=C["fg"]); dr.text((x+110,y+86),b,font=font("Regular",32),fill=C["sub"])
        y+=140; dr.rectangle((x,y,x+880,y+1),fill=C["line"])
    dr.rectangle((x,y+40,x+880,y+250),fill=C["card"],outline=C["fg"],width=4)
    dr.text((x+40,y+70),"전부 무료 · 가입 없음",font=font("Bold",34),fill=C["sub"])
    hl(dr,x+40,y+125,"프로필 링크에서 입학 →",font("ExtraBold",58),HL["y"] if THEME=="dark" else HL["p"])
    return [im.crop((k*W,0,(k+1)*W,H)) for k in range(3)]
def grid(pins,path):
    """프로필 화면처럼: 고정 3장 + 일반 피드 6장 (3:4로 가운데 자름)"""
    feed=[os.path.join(ROOT,p) for p in ("today/p1.jpg","share/batch2/t10_1.jpg","share/batch2/t9_1.jpg","share/batch2/t8_1.jpg","share/batch2/t7_1.jpg","share/kickoff/p1.jpg")]
    tiles=[p for p in pins]+[Image.open(f).convert("RGB") for f in feed]
    tw,th=300,400; g=Image.new("RGB",(tw*3+4,th*3+4),(255,255,255))
    for i,t in enumerate(tiles):
        cw=int(t.height*3/4); t=t.crop(((t.width-cw)//2,0,(t.width-cw)//2+cw,t.height)).resize((tw,th))
        g.paste(t,((i%3)*(tw+2),(i//3)*(th+2)))
    g.save(path)
if __name__=="__main__":
    pins=panorama()
    for k,p in enumerate(pins): p.save(os.path.join(OUT,f"{THEME}_{k+1}.jpg"),quality=90)
    grid(pins,os.path.join(ROOT,"brand",f"_grid_{THEME}.png"))   # 프로필 미리보기는 배포 제외 폴더에
    if "--post" in sys.argv:   # tools/data/insta_batch.json 준비 → Actions '인스타 여러 개 올리기'. 오른쪽 장(3)부터 올림
        import io, json
        from build_daily import tags
        caps=[("📌 커리큘럼 | MBTI 석사과정 수강 과목 📚","커리큘럼"),("📌 실제 화면 | 퀴즈·궁합·검사 미리보기 📱","실제화면"),("📌 MBTI 석사과정 🎓 과몰입러를 위한 가상의 대학원","MBTI석사과정")]
        body=["""⚖️ 토론: 밸런스 게임 A vs B
🕵️ 퀴즈: 상황 보고 MBTI 맞히기
💞 궁합: 케미 그래프 · 싸움 TOP3
📝 자격시험: 무료 MBTI 검사 60문항
📅 세미나: 매일 아침 8시 유형별 반응
👇 전부 무료! 프로필 링크에서 입학하세요""","""검사를 마치면 내 유형이 논문 표지처럼 나오고, 능력치 그래프·궁합·게임까지 바로 즐길 수 있어요.
👇 프로필 링크에서 무료로""","""등록금 0원 · 가입 없음 · 졸업 시험 없음
💬 댓글에 내 유형을 남기면 연구 자료 링크로 답장해 드려요
팔로우하면 매일 아침 세미나 자동 수강 📅"""]
        posts=[{"images":[f"share/pin4/{THEME}_{n}.jpg"],"caption":f"{caps[k][0]}\n{body[k]}\n\n{tags(caps[k][1],'pin4_'+str(n))}"} for k,n in enumerate([3,2,1])]
        json.dump({"_설명":"고정 3장 v4 (검정 배경, 2026-10-10)","posts":posts,"stories":[]},
            io.open(os.path.join(TOOLS,"data","insta_batch.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
        print("insta_batch.json 준비")
    print("완료",THEME)
