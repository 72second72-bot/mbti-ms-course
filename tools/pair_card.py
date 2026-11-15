"""궁합 관찰 기록: 'A와 B가 서로 최애인 이유' 16장면 넘겨 보기 5장 (1080×1350)
장면마다 3줄: 상황 → 구체적인 말·행동 → 작은 결과. 따옴표 속 말은 굵게+형광펜
문장 data/pair_topics.json → share/pair/{id}/1~5.jpg  (python tools/pair_card.py [id])
게시 tools/post_pair.py 수·일 21:00 (2026-11-11 운영자 승인)"""
import os, sys, json, re
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from build_daily import *

def words_of(text):
    """띄어쓰기로 나눈 단어마다, 따옴표 안쪽 글자는 굵게 → [[(조각, 굵게?), ...], ...]"""
    out, inside = [], False
    for w in text.split(" "):
        if not w: continue
        segs, cur = [], ""
        for ch in w:
            if ch == '"':
                if not inside and cur: segs.append((cur, False)); cur = ""
                cur += ch; inside = not inside
                if not inside: segs.append((cur, True)); cur = ""
            else: cur += ch
        if cur: segs.append((cur, inside))
        out.append(segs)
    return out

def wlen(dr, segs, size):
    return sum(dr.textlength(t, font=font("ExtraBold" if b else "Regular", size)) for t, b in segs)

def wrap_rich(dr, text, size, maxw):
    sp = dr.textlength(" ", font=font("Regular", size)); lines, cur, cw = [], [], 0
    for segs in words_of(text):
        tw = wlen(dr, segs, size)
        if cur and cw + sp + tw > maxw: lines.append(cur); cur, cw = [], 0
        cw += (sp if cur else 0) + tw; cur.append(segs)
    if cur: lines.append(cur)
    return lines

def draw_lines(dr, x, y, lines, size, col, gap=1.42, hl=None):
    sp = dr.textlength(" ", font=font("Regular", size))
    for ln in lines:
        cx = x; prev = False
        for i, segs in enumerate(ln):
            if i:
                if hl and prev and segs[0][1]: dr.rectangle((cx - 2, y + int(size * .58), cx + sp + 2, y + int(size * 1.06)), fill=hl)
                cx += sp
            for t, b in segs:
                f = font("ExtraBold" if b else "Regular", size); tw = dr.textlength(t, font=f)
                if b and hl: dr.rectangle((cx - 2, y + int(size * .58), cx + tw + 2, y + int(size * 1.06)), fill=hl)
                dr.text((cx, y), t, font=f, fill=INK if b else col); cx += tw; prev = b
        y += int(size * gap)
    return y

# ---- 공책 디자인 (2026-11-11 운영자 요청: 콘텐츠마다 조금씩 다르게) ----
# 줄 공책 + 왼쪽 빨간 여백선 + 마스킹테이프 머리말 + 이름표 두 장. 따옴표 형광펜은 두 유형 색을 번갈아
RULE = (196, 214, 232); MARGIN = (226, 120, 120); PEN = (200, 56, 43); PITCH = 48; TOP0 = 168

def notebook():
    im = Image.new("RGB", (W, H), (251, 249, 242)); dr = ImageDraw.Draw(im)
    for y in range(TOP0 + PITCH - 6, H - 40, PITCH): dr.line((0, y, W, y), fill=RULE, width=2)
    dr.line((124, 0, 124, H), fill=MARGIN, width=3); dr.line((130, 0, 130, H), fill=MARGIN, width=1)
    for y in (H * 0.22, H * 0.5, H * 0.78): dr.ellipse((38, y - 13, 64, y + 13), fill=(232, 226, 210), outline=(205, 198, 180), width=2)   # 펀치 구멍
    return im

def tape(im, text, x, y, color, angle=-3):
    f = font("ExtraBold", 28); tw = int(ImageDraw.Draw(im).textlength(text, font=f))
    t = Image.new("RGBA", (tw + 56, 56), (0, 0, 0, 0)); td = ImageDraw.Draw(t)
    td.rectangle((0, 4, tw + 56, 52), fill=color + (190,)); td.text((28, 10), text, font=f, fill=INK)
    t = t.rotate(angle, expand=True, resample=Image.BICUBIC); im.paste(t, (int(x), int(y)), t)

def nametag(im, text, nick, x, y, color, angle):
    f, fs = font("ExtraBold", 84), font("Bold", 26); d0 = ImageDraw.Draw(im)
    w = int(max(d0.textlength(text, font=f), d0.textlength(nick, font=fs))) + 56 + 92   # 오른쪽에 낙서 캐릭터 얼굴 자리 (2026-11-14)
    t = Image.new("RGBA", (w + 12, 172), (0, 0, 0, 0)); td = ImageDraw.Draw(t)
    td.rounded_rectangle((8, 8, w + 8, 168), radius=14, fill=INK)                    # 그림자
    td.rounded_rectangle((0, 0, w, 160), radius=14, fill=(255, 254, 249), outline=INK, width=4)
    td.rounded_rectangle((0, 0, w, 40), radius=14, fill=color, outline=INK, width=4); td.rectangle((4, 26, w - 4, 40), fill=color)
    td.line((0, 40, w, 40), fill=INK, width=3)
    td.text((26, 7), "HELLO, MY TYPE IS", font=font("ExtraBold", 18), fill=INK)
    td.text((26, 44), text, font=f, fill=INK); td.text((28, 128), nick, font=fs, fill=SUB)
    if text in TYPES:
        fc = Image.open(os.path.join(ROOT, "img", "char", "face", f"{text}.webp")).convert("RGBA").resize((96, 96), Image.LANCZOS); t.paste(fc, (w - 104, 52), fc)
    t = t.rotate(angle, expand=True, resample=Image.BICUBIC); im.paste(t, (int(x), int(y)), t)
    return t.width

HEAT = [(255, 236, 140), (255, 210, 140), (255, 184, 196), (255, 150, 160), (240, 110, 110)]   # 단계 칸 색 (오를수록 진해짐)
HEAT_HL = [(255, 238, 150), (255, 220, 170), (255, 206, 214), (255, 192, 204), (255, 178, 188)]   # 대사 형광펜: 글자가 잘 보이게 연하게 (2026-11-11 운영자)

def meter(dr, x, y, lv, label):
    dr.text((x, y), f"{lv}단계", font=font("ExtraBold", 30), fill=PEN)
    bx = x + dr.textlength(f"{lv}단계", font=font("ExtraBold", 30)) + 14
    for i in range(5):
        dr.rectangle((bx + i * 34, y + 6, bx + i * 34 + 26, y + 32), fill=HEAT[i] if i < lv else (251, 249, 242), outline=INK, width=2)
    dr.text((bx + 5 * 34 + 10, y), label, font=font("ExtraBold", 30), fill=INK)

def build(d, out):
    os.makedirs(out, exist_ok=True)
    stages = d.get("stages")
    TY = json.load(open(os.path.join(ROOT, "data", "types.json"), encoding="utf-8"))
    items = d["items"]; groups = [items[0:3], items[3:7], items[7:10], items[10:13], items[13:16]]
    ga, gb = GHL[group(d["a"])], GHL[group(d["b"])]
    n0 = 0
    for pi, grp in enumerate(groups, 1):
        im = notebook(); dr = ImageDraw.Draw(im)
        tape(im, "궁합 관찰 기록", 150, 40, MARK, -2)
        t = SITE["name"]; dr.text((W - 60 - dr.textlength(t, font=font("Bold", 24)), 58), t, font=font("Bold", 24), fill=SUB)
        pg = f"p.{pi} / 5"; dr.text((W - 60 - dr.textlength(pg, font=font("ExtraBold", 26)), H - 84), pg, font=font("ExtraBold", 26), fill=PEN)
        y = TOP0
        if pi == 1:   # 이름표 두 장 + 제목
            w1 = nametag(im, d["a"], TY[d["a"]]["nick"], 150, 150, ga, 4)
            dr.text((150 + w1 + 6, 222), "→" if stages else "×", font=font("ExtraBold", 70), fill=PEN)
            nametag(im, d["b"], TY[d["b"]]["nick"], 150 + w1 + 70, 160, gb, -3)
            dr.text((150, 372), d.get("head", "서로 최애인 이유"), font=font("ExtraBold", 66 if stages else 72), fill=INK)
            dr.text((150, 462), "현장 관찰 16건 · 갈수록 진해짐" if stages else "현장 관찰 16건", font=font("Bold", 28), fill=PEN)
            y = TOP0 + PITCH * 8
        else: y = TOP0 + PITCH
        if stages:   # 장마다 단계 = 페이지 번호, 형광펜도 그 단계 색
            meter(dr, 160, y - (PITCH if pi > 1 else 0) - 4 if pi > 1 else 510 - 0, pi, stages[pi - 1]) if pi > 1 else meter(dr, 560, 470, 1, stages[0])
            if pi > 1: y += PITCH
        slots = (H - 110 - y) // PITCH
        need = [sum(len(wrap_rich(dr, ln, 34, W - 60 - 160)) for ln in it) for it in grp]
        spare = max(0, slots - sum(need)) // max(1, len(grp))   # 장면 사이 빈 줄
        for j, it in enumerate(grp):
            n0 += 1; top = y; hl = HEAT_HL[pi - 1] if stages else (ga if n0 % 2 else gb)
            num = str(n0); fn = font("ExtraBold", 30); nw = dr.textlength(num, font=fn)
            dr.ellipse((70, top + 2, 112, top + 44), outline=PEN, width=3); dr.text((91 - nw / 2, top + 5), num, font=fn, fill=PEN)
            yy = top
            for k, line in enumerate(it):
                ls = wrap_rich(dr, line, 34, W - 60 - 160)
                yy = draw_lines(dr, 160, yy, ls, 34, INK if k < 2 else SUB, gap=PITCH / 34, hl=hl if k == 1 else None)
            y = yy + PITCH * max(1, spare)
        im.save(os.path.join(out, f"{pi}.jpg"), quality=90)

# ---- 이어지는 이야기 버전 (2026-11-11 운영자 요청: 대화·상황이 이어지는 형태) ----
# pages: 장마다 [["n"|"a"|"b", 글]] — n=상황 설명(회색), a·b=두 사람의 말(말풍선, a는 왼쪽·b는 오른쪽)
def bubble(im, dr, text, who, color, y, maxw=640):
    f = font("Bold", 36); lines = []; cur = ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if dr.textlength(t, font=f) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    tw = max(dr.textlength(l, font=f) for l in lines); bw, bh = tw + 52, 24 + 50 * len(lines)
    x = 168 if who == "a" else W - 70 - bw
    dr.rounded_rectangle((x + 5, y + 5, x + bw + 5, y + bh + 5), radius=20, fill=INK)
    dr.rounded_rectangle((x, y, x + bw, y + bh), radius=20, fill=(255, 254, 249) if who == "a" else color, outline=INK, width=3)
    for i, l in enumerate(lines): dr.text((x + 26, y + 11 + 50 * i), l, font=f, fill=INK)
    return y + bh + 18

def build_story(d, out):
    os.makedirs(out, exist_ok=True)
    TY = json.load(open(os.path.join(ROOT, "data", "types.json"), encoding="utf-8"))
    ga, gb = GHL[group(d["a"])], GHL[group(d["b"])]; N = len(d["pages"])
    for pi, page in enumerate(d["pages"], 1):
        im = notebook(); dr = ImageDraw.Draw(im)
        tape(im, "궁합 관찰 기록", 150, 40, MARK, -2)
        t = SITE["name"]; dr.text((W - 60 - dr.textlength(t, font=font("Bold", 24)), 58), t, font=font("Bold", 24), fill=SUB)
        pg = f"p.{pi} / {N}"; dr.text((W - 60 - dr.textlength(pg, font=font("ExtraBold", 26)), H - 84), pg, font=font("ExtraBold", 26), fill=PEN)
        if pi == 1:
            w1 = nametag(im, d["a"], TY[d["a"]]["nick"], 150, 140, ga, 4)
            dr.text((150 + w1 + 6, 212), "×", font=font("ExtraBold", 70), fill=PEN)
            nametag(im, d["b"], TY[d["b"]]["nick"], 150 + w1 + 70, 150, gb, -3)
            dr.text((150, 356), "서로 최애인 이유", font=font("ExtraBold", 64), fill=INK)
            dr.text((150, 438), "관찰 일지: " + d["story"], font=font("Bold", 28), fill=PEN)
            y = 520
        else: y = 160
        top = y
        def flow(dr, y):
            last = None
            for kind, text in page:
                if kind == "n":
                    f = font("Regular", 33); lines = []; cur = ""
                    for w in text.split(" "):
                        tt = (cur + " " + w).strip()
                        if dr.textlength(tt, font=f) > W - 260 and cur: lines.append(cur); cur = w
                        else: cur = tt
                    lines.append(cur)
                    base = TOP0 + PITCH - 6; ly = base + ((y + 34 - base) // PITCH + 1) * PITCH   # 공책 줄 위에 글씨가 앉게
                    for l in lines: dr.text((168, ly - 38), l, font=f, fill=SUB); ly += PITCH
                    y = ly - PITCH + 18; last = None
                else:
                    if kind != last:
                        lab = d[kind]; fl = font("ExtraBold", 22); lw = dr.textlength(lab, font=fl)
                        lx = 168 if kind == "a" else W - 70 - lw - 16
                        dr.rectangle((lx, y, lx + lw + 16, y + 30), fill=ga if kind == "a" else gb, outline=INK, width=2); dr.text((lx + 8, y + 2), lab, font=fl, fill=INK); y += 38
                    y = bubble(im, dr, text, kind, ga if kind == "a" else gb, y); last = kind
            return y
        scratch = notebook(); used = flow(ImageDraw.Draw(scratch), top) - top
        shift = max(0, (H - 120 - top - used) // 2 // PITCH * PITCH)   # 남는 자리는 위아래로 나눠 가운데에
        flow(dr, top + shift)
        im.save(os.path.join(out, f"{pi}.jpg"), quality=90)

if __name__ == "__main__":
    want = sys.argv[1] if len(sys.argv) > 1 else None
    for d in json.load(open(os.path.join(ROOT, "data", "pair_topics.json"), encoding="utf-8")):
        if want in (None, d["id"]): (build_story if "pages" in d else build)(d, os.path.join(ROOT, "share", "pair", d["id"])); print(d["id"])
