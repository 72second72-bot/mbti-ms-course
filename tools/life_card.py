"""생활 연구 넘겨 보기 8장 (1080×1350): 실생활 주제 + 배경 사진 + 큰 강조 + 충분한 정보 (2026-10-16 운영자 요청)
문장 data/life_topics.json, 사진은 Pixabay(또는 Pexels) 무료 사진(상업적 사용 가능, 출처 표기 의무 없음)
python tools/life_card.py [주제id] → share/life/{id}/1.jpg ~ 8.jpg
사진: share/life/photos/{id}_{자리}.jpg 가 있으면 그대로 쓰고, 없으면 환경 변수 PIXABAY_API_KEY(또는 PEXELS_API_KEY)로 검색해 받아 둠.
키도 없으면 '사진 자리' 회색 배경으로 (모양 확인용)"""
import os, sys, json, io, urllib.request, urllib.parse
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from build_daily import *

OUT = os.path.join(ROOT, "share", "life"); PH = os.path.join(OUT, "photos")
GNAME = {"NT": "분석가형", "NF": "외교관형", "SJ": "관리자형", "SP": "탐험가형"}
WHITE = (255, 255, 255)
LAB = lambda tp: tp.get("labels", ["새는 곳", "막는 법"])   # 주제마다 왼쪽·오른쪽 꼬리표

def photo(tid, slot, query, size=None):
    """배경 사진 (세로 1080×1350으로 잘라 씀). 받아 온 사진과 작가 이름은 photos/에 남김"""
    os.makedirs(PH, exist_ok=True); p = os.path.join(PH, f"{tid}_{slot}.jpg")
    if not os.path.exists(p):
        try:
            if os.environ.get("PIXABAY_API_KEY"):   # Pixabay: 상업적 사용 가능, 출처 표기 의무 없음 (2026-10-19 Pexels 키 발급 중단으로 추가)
                q = urllib.parse.urlencode({"key": os.environ["PIXABAY_API_KEY"], "q": query, "image_type": "photo", "orientation": "vertical", "safesearch": "true", "per_page": 5, "min_width": 1080})
                hit = json.load(urllib.request.urlopen(urllib.request.Request("https://pixabay.com/api/?" + q, headers={"User-Agent": "mbti-ms-course"}), timeout=30))["hits"][0]
                url, who, page = hit["largeImageURL"], hit["user"], hit["pageURL"]
            elif os.environ.get("PEXELS_API_KEY"):
                q = urllib.parse.urlencode({"query": query, "orientation": "portrait", "per_page": 5, "size": "large"})
                ph = json.load(urllib.request.urlopen(urllib.request.Request("https://api.pexels.com/v1/search?" + q, headers={"Authorization": os.environ["PEXELS_API_KEY"], "User-Agent": "mbti-ms-course"}), timeout=30))["photos"][0]
                url, who, page = ph["src"]["large2x"], ph["photographer"], ph["url"]
            else: url = None
            if url:
                open(p, "wb").write(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "mbti-ms-course"}), timeout=60).read())
                with open(os.path.join(PH, "credits.txt"), "a", encoding="utf-8") as f: f.write(f"{tid}_{slot}\t{who}\t{page}\n")
                print("사진", slot, query, "←", who)
        except Exception as e: print("사진 받기 실패", slot, query, e)
    if os.path.exists(p): im = Image.open(p).convert("RGB")
    else:   # 키가 없을 때: 모양 확인용 회색 자리
        im = Image.new("RGB", (W, H), (120, 116, 106)); d = ImageDraw.Draw(im)
        d.text((60, H // 2 - 60), "사진 자리", font=font("ExtraBold", 70), fill=(150, 146, 136))
        d.text((60, H // 2 + 30), query, font=font("Bold", 40), fill=(150, 146, 136))
    w, h = size or (W, H)   # 띠에 넣을 때는 띠 크기에 맞춰 잘라 피사체가 보이게
    s = max(w / im.width, h / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))

def dim(im, box, alpha):
    """사진 위 글씨가 잘 보이게 검정 반투명 덮기"""
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(ov).rectangle(box, fill=(15, 15, 13, alpha))
    return Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")

def words(text):
    """**굵게** 표시를 (단어, 굵게?, 앞에 띄어쓰기?) 목록으로"""
    out = []; endsp = False
    for k, part in enumerate(text.split("**")):
        for j, w in enumerate(part.split(" ")):
            if w: out.append((w, k % 2 == 1, j > 0 or endsp))
        if part: endsp = part.endswith(" ")
    return out

def rich(dr, x, y, text, size, maxw, col=SUB, bcol=INK, gap=1.45, bold_hl=None, base="Regular", full=False):
    """줄바꿈 + 굵게(색 바꿈, 형광펜 밑줄 선택). 마지막 줄 아래 y를 돌려줌"""
    fr, fb = font(base, size), font("ExtraBold", size); sp = dr.textlength(" ", font=fr); cx = x; prev = False
    for w, b, s in words(text):
        f = fb if b else fr; tw = dr.textlength(w, font=f); x0 = cx
        if s and cx > x: cx += sp
        if cx > x and cx + tw > x + maxw: cx = x; y += int(size * gap); x0 = cx
        if b and bold_hl: dr.rectangle(((x0 if prev else cx) - (8 if full else 2), y + int(size * (.12 if full else .62)), cx + tw + (8 if full else 2), y + int(size * (1.22 if full else 1.08))), fill=bold_hl)   # full: 사진 위 제목은 글자 전체를 덮는 상자
        prev = b
        dr.text((cx, y), w, font=f, fill=bcol if b else col); cx += tw
    return y + int(size * gap)

def pnum(dr, page, total, col):
    p = f"{page} / {total}"; dr.text((W - 60 - dr.textlength(p, font=font("Bold", 26)), H - 70), p, font=font("Bold", 26), fill=col)

def chrome(dr, no, page, total, dark=True):
    c = WHITE if dark else INK; c2 = (230, 226, 214) if dark else SUB
    dr.text((60, 52), f"생활 연구 No.{no}", font=font("ExtraBold", 30), fill=c)
    t = SITE["name"]; dr.text((W - 60 - dr.textlength(t, font=font("Bold", 28)), 54), t, font=font("Bold", 28), fill=c2)
    pnum(dr, page, total, c2)

def band(tp, slot, head, no, page, total, bh=440, label=None, lab_col=None):
    """위쪽 사진 띠 + 큰 강조 문장, 아래쪽 종이 영역. (im, dr, 종이 시작 y)"""
    im = Image.new("RGB", (W, H), PAPER); im.paste(photo(tp["id"], slot, tp["photo"][slot], (W, bh)), (0, 0)); im = dim(im, (0, 0, W, bh), 140)
    dr = ImageDraw.Draw(im); dr.rectangle((0, bh, W, bh + 6), fill=INK)
    chrome(dr, no, page, total); pnum(dr, page, total, SUB)
    y = bh - 70 - 2 * 74
    if label:
        f = font("ExtraBold", 34); tw = dr.textlength(label, font=f)
        dr.rectangle((60, y - 70, 60 + tw + 28, y - 18), fill=lab_col, outline=INK, width=3); dr.text((74, y - 66), label, font=f, fill=INK)
    rich(dr, 60, y, head, 58, W - 120, col=WHITE, bcol=INK, gap=1.32, bold_hl=MARK, base="ExtraBold", full=True)
    return im, dr, bh + 6

def cover(tp, no, total):
    im = dim(photo(tp["id"], "cover", tp["photo"]["cover"]), (0, 0, W, H), 110); im = dim(im, (0, 560, W, H), 120); dr = ImageDraw.Draw(im)
    chrome(dr, no, 1, total)
    y = 640
    for line, z in ((tp["title"], 92), (tp["title2"], 92)):
        f = font("ExtraBold", z); tw = dr.textlength(line, font=f)
        dr.rectangle((52, y + 8, 68 + tw + 12, y + z + 30), fill=MARK); dr.text((64, y), line, font=f, fill=INK); y += z + 44
    y = rich(dr, 60, y + 20, tp["sub"], 40, W - 120, col=WHITE, bcol=WHITE, gap=1.4)
    f = font("Bold", 30); t = "→ " + tp["save"]; tw = dr.textlength(t, font=f)
    dr.rounded_rectangle((60, H - 190, 60 + tw + 48, H - 128), radius=31, fill=WHITE); dr.text((84, H - 182), t, font=f, fill=INK)
    return im

def why(tp, no, total):
    w = tp["why"]; im, dr, y = band(tp, "why", w["head"], no, 2, total)
    y += 50
    for i, (b, t) in enumerate(w["points"]):
        dr.ellipse((60, y, 120, y + 60), fill=INK); n = str(i + 1); f = font("ExtraBold", 34)
        dr.text((90 - dr.textlength(n, font=f) / 2, y + 9), n, font=f, fill=MARK)
        yy = rich(dr, 148, y + 4, b, 38, W - 210, col=INK, bcol=INK, gap=1.35, bold_hl=MARK, base="Bold")
        y = rich(dr, 148, yy + 4, t, 30, W - 210, col=SUB, gap=1.5) + 34
    # 이 글 읽는 법
    y = max(y + 10, H - 330); dr.rectangle((60, y, W - 60, y + 200), fill=CARD, outline=INK, width=3)
    dr.text((90, y + 24), "이렇게 읽어 보세요", font=font("ExtraBold", 30), fill=INK)
    for i, (a, b) in enumerate((("3~6장", "기질별 4유형의 {}{} {}".format(LAB(tp)[0], "과" if (ord(LAB(tp)[0][-1]) - 0xAC00) % 28 else "와", LAB(tp)[1])), ("7장", "유형 상관없이 이번 주에 할 일"), ("8장", "내 유형 찾기"))):
        dr.text((90, y + 74 + i * 38), a, font=font("ExtraBold", 27), fill=STAMP); dr.text((210, y + 74 + i * 38), b, font=font("Regular", 27), fill=SUB)
    return im

def group_slide(tp, g, no, page, total):
    d = tp["groups"][g]; im, dr, y = band(tp, g, d["head"], no, page, total, bh=400, label=f"{g} {GNAME[g]}", lab_col=GHL[g])
    tipy = H - 250; y += 18; rowh = (tipy - 20 - y) // 4
    for i, (t, leak, fix) in enumerate(d["rows"]):
        top = y + i * rowh
        if i: dr.line((60, top, W - 60, top), fill=LINE, width=2)
        f = font("ExtraBold", 38); dr.rectangle((60, top + 24, 60 + 150, top + 78), fill=GHL[g], outline=INK, width=3)
        dr.text((135 - dr.textlength(t, font=f) / 2, top + 28), t, font=f, fill=INK)
        char(im, t, 99, top + 84, 72, face=True)
        x = 236; mw = W - x - 60; lw = int(max(dr.textlength(l, font=font("ExtraBold", 25)) for l in LAB(tp))) + 22
        dr.text((x, top + 22), LAB(tp)[0], font=font("ExtraBold", 25), fill=SUB)
        yy = rich(dr, x + lw, top + 16, leak, 32, mw - lw, col=INK, gap=1.34, base="Bold")
        dr.text((x, yy + 8), LAB(tp)[1], font=font("ExtraBold", 25), fill=STAMP)
        rich(dr, x + lw, yy + 2, fix, 32, mw - lw, col=SUB, bcol=INK, gap=1.34, bold_hl=MARK)
    if d.get("tip"):
        dr.rectangle((60, tipy, W - 60, H - 100), fill=CARD, outline=INK, width=3); dr.rectangle((60, tipy, 76, H - 100), fill=GHL[g])
        rich(dr, 100, tipy + 22, d["tip"], 30, W - 200, col=SUB, bcol=INK, gap=1.42)
    return im

def check(tp, no, total):
    c = tp["check"]; im, dr, y = band(tp, "check", c["head"], no, 7, total, bh=400)
    y += 40
    for it in c["items"]:
        dr.rectangle((60, y + 4, 104, y + 48), outline=INK, width=4)
        y = rich(dr, 130, y, it, 34, W - 190, col=SUB, bcol=INK, gap=1.4, bold_hl=MARK) + 22
    dr.text((60, H - 120), "하나씩 체크하고, 몇 개 했는지 댓글로!", font=font("ExtraBold", 32), fill=STAMP)
    return im

def end(tp, no, total):
    e = tp["end"]; im = dim(photo(tp["id"], "end", tp["photo"]["end"]), (0, 0, W, H), 150); dr = ImageDraw.Draw(im)
    chrome(dr, no, total, total)
    y = rich(dr, 60, 420, e["head"], 72, W - 120, col=WHITE, bcol=INK, gap=1.34, bold_hl=MARK, base="ExtraBold", full=True)
    y += 40; dr.rectangle((60, y, W - 60, y + 250), fill=CARD, outline=INK, width=4)
    dr.text((96, y + 34), "저장해 두고 다시 보기", font=font("ExtraBold", 40), fill=INK)
    dr.text((96, y + 96), "친구 유형도 궁금하면 공유하기", font=font("ExtraBold", 40), fill=INK)
    dr.text((96, y + 158), "내 유형은 어디였는지 댓글로", font=font("ExtraBold", 40), fill=INK)
    rich(dr, 60, y + 300, e["cta"], 34, W - 120, col=WHITE, bcol=WHITE, gap=1.4, base="Bold")
    stamp(im, W - 48 - 80, y, 80, ["연구진", "공인"], 32)   # 할 일 상자 오른쪽 위 모서리에 걸쳐
    return im

def build(tp, no):
    total = 8; d = os.path.join(OUT, tp["id"]); os.makedirs(d, exist_ok=True)
    pages = [cover(tp, no, total), why(tp, no, total)] + [group_slide(tp, g, no, i + 3, total) for i, g in enumerate(("NT", "NF", "SJ", "SP"))] + [check(tp, no, total), end(tp, no, total)]
    for i, im in enumerate(pages, 1): im.save(os.path.join(d, f"{i}.jpg"), quality=90)
    print(tp["id"], "→", d)

if __name__ == "__main__":
    topics = json.load(open(os.path.join(ROOT, "data", "life_topics.json"), encoding="utf-8"))
    want = sys.argv[1] if len(sys.argv) > 1 else None
    for i, tp in enumerate(topics, 1):
        if want in (None, tp["id"]): build(tp, i)
