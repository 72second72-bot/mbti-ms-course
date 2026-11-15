"""MBTI 순위 TOP5 한 장 카드 (1080×1350). 문장 data/rank_topics.json, **굵게** 표시 지원
python tools/rank_card.py [번호] → share/rank/rank_번호.jpg"""
import os, sys, json
from build_daily import *

def rich(dr,x,y,text,size,maxw,gap=1.42):
    """**굵게** 부분은 ExtraBold+잉크, 나머지는 Regular+회색. 단어 단위 줄바꿈"""
    words=[]   # (글자, 굵게, 앞에 띄어쓰기)
    for k,part in enumerate(text.split("**")):
        for j,w in enumerate(part.split(" ")):
            if w: words.append((w,k%2==1,j>0 or (k>0 and text.split("**")[k-1].endswith(" ")) or (k>0 and part.startswith(" "))))
    fr,fb=font("Regular",size),font("ExtraBold",size); sp=dr.textlength(" ",font=fr); cx=x
    for w,b,s in words:
        f=fb if b else fr; tw=dr.textlength(w,font=f)
        if s and cx>x: cx+=sp
        if cx>x and cx+tw>x+maxw: cx=x; y+=int(size*gap)
        dr.text((cx,y),w,font=f,fill=INK if b else SUB); cx+=tw
    return y+int(size*gap)

def card(tp,no):
    im,dr=frame(W,H,SITE["name"],f"순위 발표 No.{no}")
    hc=HL[tp.get("hl","y")]
    dr.text((60,160),"학회 발표 · 표본 16유형",font=font("Bold",30),fill=SUB)
    t1=tp["title"]; z=next((z for z in (78,72,66,60) if ImageDraw.Draw(im).textlength(t1,font=font("ExtraBold",z))<=W-260),60)
    f1=font("ExtraBold",z); tw=dr.textlength(t1,font=f1)
    dr.rectangle((54,206+44,66+tw,206+90),fill=hc); dr.text((60,206),t1,font=f1,fill=INK)
    dr.text((60,300),"MBTI 순위 TOP5",font=font("ExtraBold",78),fill=INK)
    icon(im,tp.get("icon","search"),W-120,270,52,hc)
    y=420; dr.rectangle((60,y,W-60,y+4),fill=INK); y+=4
    rowh=124
    for i,(t,desc) in enumerate(tp["rows"]):
        g=group(t)
        if i==0: dr.rectangle((60,y,W-60,y+rowh),fill=CARD)
        rf=font("ExtraBold",44 if i==0 else 38)
        dr.text((76,y+(32 if i==0 else 36)),f"{i+1}위",font=rf,fill=STAMP if i==0 else SUB)
        char(im,t,160,y+20,84,face=True)
        tf=font("ExtraBold",50); dr.rectangle((252,y+64,252+dr.textlength(t,font=tf),y+82),fill=GHL[g])
        dr.text((252,y+26),t,font=tf,fill=INK)
        rich(dr,420,y+26,desc,30,W-480,1.38)
        y+=rowh
        dr.rectangle((60,y,W-60,y+(4 if i==4 else 1)),fill=INK if i==4 else LINE)
    dr.text((60,y+22),"* 경향일 뿐, 개인차가 커요. 재미로 봐 주세요.",font=font("Regular",26),fill=SUB)
    stamp(im,W-48-78,402,78,["연구진","공인"],30)   # 순위 표 오른쪽 위 모서리에 걸쳐
    dr.text((60,H-200),"내 유형은 몇 위? 댓글로 제출!",font=font("ExtraBold",40),fill=INK)
    return im


def why(tp,no):
    """MBTI별 ~하는 이유: 16유형 한 줄씩 (2열 × 8줄)"""
    im,dr=frame(W,H,SITE["name"],f"유형별 관찰 No.{no}")
    hc=HL[tp.get("hl","y")]
    dr.text((60,160),"현장 관찰 기록 · 표본 16유형",font=font("Bold",30),fill=SUB)
    dr.text((60,204),"MBTI별",font=font("ExtraBold",60),fill=INK)
    t1=tp["title"]; f1=font("ExtraBold",next((z for z in (60,54,48) if dr.textlength(t1,font=font("ExtraBold",z))<=W-120),48)); tw=dr.textlength(t1,font=f1)
    dr.rectangle((54,276+34,66+tw,276+70),fill=hc); dr.text((60,276),t1,font=f1,fill=INK)
    y0=372; dr.rectangle((60,y0,W-60,y0+4),fill=INK)
    rowh=86; colw=(W-120-24)//2
    for i,t in enumerate(TYPES):
        c,r=i//8,i%8; x=60+c*(colw+24); y=y0+22+r*rowh
        on=t==tp.get("pick")
        char(im,t,x-2,y+2,62,face=True)
        dr.rounded_rectangle((x+62,y+6,x+186,y+60),radius=8,fill=STAMP if on else GHL[group(t)],outline=INK,width=2)
        f=font("ExtraBold",32); dr.text((x+124-dr.textlength(t,font=f)/2,y+13),t,font=f,fill=(255,255,255) if on else INK)
        lines=wrap(dr,tp["rows"][t],font("Bold",25),colw-200)[:2]
        ty=y+33-len(lines)*17
        for ln in lines: dr.text((x+198,ty),ln,font=font("Bold",25),fill=INK if on else SUB); ty+=34
    y=y0+22+8*rowh+4; dr.rectangle((60,y,W-60,y+4),fill=INK)
    dr.text((60,y+20),"* 재미로 봐 주세요. 빨간 칸은 연구진 최다 득표.",font=font("Regular",26),fill=SUB)
    dr.text((60,H-200),"내 유형, 맞아? 댓글로 제출!",font=font("ExtraBold",40),fill=INK)
    stamp(im,W-48-78,354,78,["관찰","완료"],30)   # 관찰 표 오른쪽 위 모서리에 걸쳐
    return im

def pick(n):
    """n번째 날(0부터): 짝수 날 순위 TOP5, 홀수 날 16유형별 이유를 번갈아"""
    kind="r" if n%2==0 else "w"; TP=load("rank_topics" if kind=="r" else "why_topics")
    return kind,(n//2)%len(TP),TP[(n//2)%len(TP)]

if __name__=="__main__":   # 전부 그려서 share/rank/r01.jpg… w01.jpg… (문장 고치면 다시 실행 후 커밋)
    out=os.path.join(ROOT,"share","rank"); os.makedirs(out,exist_ok=True)
    for kind,name,fn in (("r","rank_topics",card),("w","why_topics",why)):
        for i,tp in enumerate(load(name)):
            fn(tp,i+1).save(os.path.join(out,f"{kind}{i+1:02d}.jpg"),quality=90)
    print("완료",out)
    import build_rank_pages, build_pages                  # 검색용 페이지(rank/)와 사이트맵도 같이
    for k,i,tp in build_rank_pages.ALL: build_rank_pages.one(k,i,tp)
    build_rank_pages.index(); build_pages.sitemap()

def debate_index(d,n):
    """쓰레드 아침 토론 문제 번호 (인스타 스토리 토론과 다른 문제가 나오게 섞음). threads.py·build_daily.py 공용"""
    return (d.toordinal()*7+3)%n

POLE={"E":"외향 E","I":"내향 I","S":"감각 S","N":"직관 N","T":"사고 T","F":"감정 F","J":"판단 J","P":"인식 P"}
def debate_card(q,no):
    """쓰레드 아침 토론 카드 (1080×1350): 둘 중 하나 + 성향 힌트"""
    im,dr=frame(W,H,SITE["name"],f"토론 주제 No.{no}")
    dr.text((60,160),"오늘의 토론 · 쓰레드 세미나실",font=font("Bold",30),fill=SUB)
    f1=font("ExtraBold",76); t="둘 중 하나만 고른다면?"; tw=dr.textlength(t,font=f1)
    dr.rectangle((54,206+46,66+tw,206+92),fill=HL["p"]); dr.text((60,206),t,font=f1,fill=INK)
    for k,(txt,lab) in enumerate(((q["a"],"A"),(q["b"],"B"))):
        y0=350+k*370; c=HL["y"] if k==0 else HL["b"]
        dr.rectangle((72,y0+12,W-48,y0+322),fill=c)
        dr.rectangle((60,y0,W-60,y0+310),fill=CARD,outline=INK,width=4)
        dr.rectangle((60,y0,160,y0+96),fill=c); dr.rectangle((60,y0,160,y0+96),outline=INK,width=4)
        dr.text((110,y0+48),lab,font=font("ExtraBold",56),fill=INK,anchor="mm")
        f=font("ExtraBold",56); lines=wrap(dr,txt,f,W-280); lh=74
        for j,ln in enumerate(lines): dr.text((W//2+20,y0+165+(j-(len(lines)-1)/2)*lh),ln,font=f,fill=INK,anchor="mm")
    dr.ellipse((W//2-56,700-56,W//2+56,700+56),fill=HL["m"],outline=INK,width=4)
    dr.text((W//2,700),"VS",font=font("ExtraBold",44),fill=INK,anchor="mm")
    pa=q["a_pole"]; pb=q["axis"].replace(pa,"")
    y=1062; dr.text((60,y),"연구진 메모",font=font("ExtraBold",30),fill=STAMP)
    dr.text((60,y+44),f"A를 고르면 {POLE[pa]}, B를 고르면 {POLE[pb]} 쪽일 확률이 높아요",font=font("Regular",30),fill=SUB)
    dr.text((60,H-200),"답글로 A / B + 내 유형 제출!",font=font("ExtraBold",40),fill=INK)
    stamp(im,W-48-78,350,78,["토론","개시"],30)   # A 상자 오른쪽 위 모서리에 걸쳐
    return im
