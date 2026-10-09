# -*- coding: utf-8 -*-
"""
16유형·궁합 보강 소개 카드뉴스 10장:  python tools/upgrade_post.py → share/upgrade1/ + tools/data/insta_batch.json
화면 조각: tools/data/shots/*.png (사이트를 2.5배로 띄워 요소만 캡처, ENFJ / ENFJ×INTP 예시)
게시는 Actions → '인스타 여러 개 올리기'
"""
import os, sys, json, io
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from build_daily import font, center, para, stamp, wrap, frame, icon, art, tags, HL, PAPER, CARD, INK, SUB, LINE, W, H
from PIL import Image, ImageDraw, ImageFilter
OUT=os.path.join(ROOT,"share","upgrade1"); os.makedirs(OUT,exist_ok=True)
save=lambda im,n: im.convert("RGB").save(os.path.join(OUT,n),quality=90) or f"share/upgrade1/{n}"
SH=os.path.join(TOOLS,"data","shots")
HEAD="16유형·궁합 대개편"

def shot(im,name,box,hlc,crop=None):
    """화면 조각을 box(x0,y0,x1,y1) 안에 비율 유지해 넣고, 잉크 테두리 + 형광펜 그림자"""
    s=Image.open(os.path.join(SH,name)).convert("RGB")
    if crop: s=s.crop(crop)
    x0,y0,x1,y1=box; sc=min((x1-x0)/s.width,(y1-y0)/s.height); s=s.resize((int(s.width*sc),int(s.height*sc)),Image.LANCZOS)
    x=x0+((x1-x0)-s.width)//2; y=y0
    d=ImageDraw.Draw(im); d.rounded_rectangle((x+10,y+10,x+s.width+10,y+s.height+10),12,fill=hlc)
    im.paste(s,(x,y)); d.rounded_rectangle((x,y,x+s.width,y+s.height),12,outline=INK,width=3)
    return y+s.height

def head(im,dr,label,c,title,sub,no):
    f=font("ExtraBold",28); tw=dr.textlength(label,font=f)
    dr.rectangle((60,160,60+tw+28,206),fill=c,outline=INK,width=2); dr.text((74,166),label,font=f,fill=INK)
    dr.text((60,224),title,font=font("ExtraBold",58),fill=INK)
    para(dr,(60,306),sub,font("Bold",32),W-120,SUB,gap=1.4)

def slide(no,label,c,title,sub,img,crop=None,bullets=None):
    im,dr=frame(W,H,SITE["name"],HEAD,f"— {no} —")
    head(im,dr,label,c,title,sub,no)
    if bullets:
        shot(im,img,(60,400,560,1210),c,crop)
        y=430
        for k,(ic,t,d) in enumerate(bullets):
            icon(im,ic,620,y+26,26,[HL["y"],HL["p"],HL["m"],HL["b"]][k%4])
            dr.text((660,y+4),t,font=font("ExtraBold",34),fill=INK)
            y=para(dr,(660,y+54),d,font("Regular",28),360,SUB,gap=1.45)+34
    else:
        shot(im,img,(60,400,W-60,1215),c,crop)
    return im

def cover():
    im,dr=frame(W,H,SITE["name"],HEAD)
    dr.text((60,180),"NOTICE No.2",font=font("Bold",30),fill=SUB)
    y=para(dr,(60,230),"연구 자료가",font("ExtraBold",100),W-120,INK,gap=1.2)
    y=para(dr,(60,y),"2.5배 두꺼워졌어요",font("ExtraBold",100),W-120,INK,gap=1.2,mark=HL["p"])
    dr.text((60,y+16),"16유형 연구 자료 · 궁합 심사 대개편",font=font("Bold",40),fill=SUB)
    y+=100
    rows=[("search","y","능력치 레이더 · 인지 기능 순서"),("heart","p","연애·일·일상 상세 카드"),("chat","m","하면 좋은 말 · 하루 시간표"),("balance","b","궁합: 관계 선택 · 케미 그래프"),("clipboard","v","싸움 TOP3 · 16×16 궁합표")]
    for ic,c,t in rows:
        icon(im,ic,100,y+34,26,HL[c]); dr.text((146,y+12),t,font=font("ExtraBold",40),fill=INK); y+=86
    art(im,W-400,H-560,340)
    stamp(im,W-180,250,90,["대개편"],34)
    dr.text((60,H-190),"넘겨서 실제 화면 보기  →",font=font("ExtraBold",40),fill=INK)
    return im

def last():
    im,dr=frame(W,H,SITE["name"],HEAD,"— 10 —")
    head(im,dr,"궁합 심사",HL["m"],"16 × 16 전체 궁합표","256가지 조합을 한눈에. 칸을 누르면 그 궁합으로 바로 가요",10)
    yb=shot(im,"m_matrix.png",(60,400,W-60,1000),HL["m"])
    dr.rectangle((60,yb+50,W-60,yb+190),fill=CARD,outline=INK,width=4)
    dr.text((100,yb+70),"내 유형 연구 자료와 궁합 보기",font=font("Bold",32),fill=SUB)
    f=font("ExtraBold",52); t="프로필 링크 → 16유형 · 궁합"; w=dr.textlength(t,font=f)
    dr.rectangle((92,yb+118+28,108+w,yb+118+60),fill=HL["y"]); dr.text((100,yb+118),t,font=f,fill=INK)
    return im

if __name__=="__main__":
    S=[cover(),
     slide(2,"16유형 연구 자료",HL["p"],"그림 1. 능력치 레이더","사교력·계획력·공감력·논리력·창의력·실행력 6가지로 한눈에","radar.png"),
     slide(3,"16유형 연구 자료",HL["p"],"그림 2. 인지 기능 순서","주기능부터 열등 기능까지, 내 마음이 일하는 순서","fstack.png",bullets=[
        ("spark","주기능","가장 자연스럽게 쓰는 힘. ENFJ는 '분위기 조율사' Fe"),("book","부기능","주기능을 돕는 오른팔"),("search","열등 기능","제일 서툴러서 스트레스 받을 때 튀어나오는 면")]),
     slide(4,"16유형 연구 자료",HL["p"],"연애 상세 카드","좋아할 때 신호부터 연애하는 법까지","love.png",bullets=[
        ("heart","좋아할 때 신호","썸 탈 때 티 나는 행동"),("calendar","이상적인 데이트","이 유형이 설레는 하루"),("spark","싸울 때","화났을 때 모습과 푸는 법")]),
     slide(5,"16유형 연구 자료",HL["p"],"일상 스타일","돈·공부·SNS·여행까지 생활 밀착 풀이","life.png",bullets=[
        ("diploma","돈 쓰는 스타일","월급날 이 유형은?"),("phone","SNS·카톡","답장 속도와 이모티콘 성향"),("calendar","하루 시간표","아침 7시부터 밤까지 하루 장면")]),
     slide(6,"16유형 연구 자료",HL["p"],"이렇게 말해 주세요","하면 좋은 말 O, 피하면 좋은 말 X","say.png"),
     slide(7,"궁합 심사",HL["m"],"연인·친구·동료 궁합","관계를 고르면 풀이가 바뀌고, 조합마다 커플 이름이 생겨요","m_top.png"),
     slide(8,"궁합 심사",HL["m"],"케미 그래프 6축","대화·감정 교류·생활 리듬·갈등 해결·함께 성장·재미","m_radar.png",crop=(0,0,985,850)),
     slide(9,"궁합 심사",HL["m"],"싸움 TOP3 · 하면 좋은 말","우리가 자주 다투는 주제와 화해에 쓰는 한마디","m_say.png"),
     last()]
    paths=[save(im,f"u{k+1}.jpg") for k,im in enumerate(S)]
    cap=f"""📚 MBTI 석사과정 연구 자료 대개편!
16유형 풀이와 궁합 심사가 2.5배 두꺼워졌어요. 넘겨서 실제 화면을 확인해 보세요 👉

📊 그림 1. 능력치 레이더 (사교력·계획력·공감력·논리력·창의력·실행력)
🧠 그림 2. 인지 기능 순서 (주기능 → 열등 기능)
💘 연애 상세: 좋아할 때 신호 · 이상적인 데이트 · 싸울 때 · 연애하는 법
💼 일 상세 · 🏠 일상 스타일(돈·공부·SNS·여행) · ⏰ 하루 시간표
💬 이렇게 말해 주세요 (하면 좋은 말 / 피하면 좋은 말)
💞 궁합: 연인·친구·동료 선택 · 케미 그래프 6축 · 커플 이름 · 싸움 TOP3 · 16×16 궁합표

👇 내 유형 연구 자료는 프로필 링크에서 (무료)
💬 댓글에 내 유형을 남기면 연구 자료 링크로 답장해 드려요

{tags("MBTI궁합","upgrade1",["ENFJ","INTP","INFP"])} #MBTI유형별특징 #MBTI연애"""
    json.dump({"_설명":"16유형·궁합 대개편 소개 카드뉴스 10장 (게시물만)","posts":[{"images":paths,"caption":cap}],"stories":[]},
        io.open(os.path.join(TOOLS,"data","insta_batch.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    print("카드뉴스",len(paths),"장 준비")
