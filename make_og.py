#!/usr/bin/env python3
# 「내 소비 영수증 MBTI」 대표 이미지 — Toss product UI 스타일 (1200×900 / 1440×1080)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, random

HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda w: os.path.join(HERE, ".fonts", f"Pretendard-{w}.ttf")

BG      = (242, 244, 246)
WHITE   = (255, 255, 255)
INK     = (25, 31, 40)
GRAY1   = (78, 89, 104)
GRAY2   = (139, 149, 161)
GRAY3   = (176, 184, 193)
LINE    = (229, 232, 235)
BLUE    = (49, 130, 246)
BLUE_L  = (232, 243, 255)
RED     = (240, 68, 82)
RED_L   = (255, 240, 241)

SS = 3


def font(w, size):
    return ImageFont.truetype(F(w), size)


def tw(d, text, f, tracking=0.0):
    if not text:
        return 0
    w = sum(d.textlength(ch, font=f) for ch in text)
    return w + tracking * (len(text) - 1)


def text_tracked(d, xy, text, f, fill, tracking=0.0):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + tracking
    return x


def dashed_h(d, x0, x1, y, color, width=2, dash=10, gap=8):
    x = x0
    while x < x1:
        d.line([x, y, min(x + dash, x1), y], fill=color, width=width)
        x += dash + gap


def soft_shadow(img, box, radius, blur, offset, alpha=48, color=(23, 31, 40)):
    sh = Image.new("L", img.size, 0)
    sd = ImageDraw.Draw(sh)
    x0, y0, x1, y1 = box
    sd.rounded_rectangle([x0, y0 + offset, x1, y1 + offset], radius=radius, fill=alpha)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    layer = Image.new("RGB", img.size, color)
    img.paste(layer, (0, 0), sh)


def barcode(d, x0, y, w, h, seed=7):
    rnd = random.Random(seed)
    x = x0 + rnd.choice([0, 2, 4])
    while x < x0 + w - 4:
        bw = rnd.choice([2, 2, 3, 4, 6])
        gap = rnd.choice([4, 5, 6, 9, 11])
        if x + bw > x0 + w:
            break
        d.rectangle([x, y, x + bw, y + h], fill=INK)
        x += bw + gap


def build(w_out, h_out, path):
    k = (w_out / 1200.0) * SS
    def s(v):
        return int(round(v * k))

    W, H = int(1200 * k), int(900 * k)
    img = Image.new("RGB", (W, H), BG)

    # ── 배경: 옅은 블루 앰비언트 + 화이트 글로우 ──
    amb = Image.new("L", (W, H), 0)
    ad = ImageDraw.Draw(amb)
    ad.ellipse([s(560), s(120), s(1260), s(880)], fill=52)
    ad.ellipse([s(-260), s(-360), s(520), s(420)], fill=70)
    amb = amb.filter(ImageFilter.GaussianBlur(s(150)))
    blue_layer = Image.new("RGB", (W, H), (222, 236, 254))
    img = Image.composite(blue_layer, img, amb.point(lambda v: int(v * 0.75)))
    white_layer = Image.new("RGB", (W, H), (255, 255, 255))
    glow = amb.point(lambda v: int(v * 0.9))
    img = Image.composite(white_layer, img, glow.point(lambda v: int(v * 0.55)))

    # ══════════════ 오른쪽: 영수증 카드 ══════════════
    cx0, cy0, cx1, cy1 = s(636), s(80), s(1128), s(792)
    soft_shadow(img, (cx0, cy0, cx1, cy1), s(28), s(22), s(14), alpha=40)

    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=s(28), fill=WHITE)

    px0 = cx0 + s(36)
    px1 = cx1 - s(36)

    # 헤더
    hy = cy0 + s(32)
    f_small = font("Medium", s(18))
    text_tracked(d, (px0, hy), "2026 소비본캐 판독소", f_small, GRAY2, tracking=s(-0.2))
    f_no = font("SemiBold", s(16))
    no = "NO. 0042"
    d.text((px1 - tw(d, no, f_no, s(0.6)), hy + s(1)), no, font=f_no, fill=GRAY3)
    dashed_h(d, px0, px1, hy + s(38), LINE, width=max(2, s(1.4)), dash=s(9), gap=s(8))

    # 유형 배지
    y = hy + s(54)
    pill_txt = "TYPE 05  ·  충동 × 로망"
    f_pill = font("SemiBold", s(17))
    pw = tw(d, pill_txt, f_pill, s(0.2)) + s(34)
    d.rounded_rectangle([px0, y, px0 + pw, y + s(34)], radius=s(17), fill=BLUE_L)
    d.text((px0 + s(17), y + s(6)), pill_txt, font=f_pill, fill=BLUE)

    # 유형명
    y += s(48)
    f_name = font("ExtraBold", s(40))
    text_tracked(d, (px0, y), "새벽 장바구니 유령", f_name, INK, tracking=s(-1.3))
    y += s(50)
    f_fact = font("Medium", s(18))
    d.text((px0, y), "결제 버튼은 새벽 1시에 가장 가벼워진다", font=f_fact, fill=GRAY1)
    y += s(38)
    dashed_h(d, px0, px1, y, LINE, width=max(2, s(1.4)), dash=s(9), gap=s(8))

    # 품목
    y += s(24)
    items = [("새벽 장바구니", "54,000"), ("배달앱 야식", "38,400"), ("무료배송 채우기", "21,900")]
    f_item = font("Medium", s(18))
    f_amt = font("SemiBold", s(18))
    for name, amt in items:
        d.text((px0, y), name, font=f_item, fill=GRAY1)
        aw = tw(d, amt, f_amt)
        d.text((px1 - aw, y), amt, font=f_amt, fill=INK)
        lx = px0 + tw(d, name, f_item) + s(12)
        lx1 = px1 - aw - s(12)
        while lx < lx1:
            d.ellipse([lx, y + s(12), lx + s(2.6), y + s(14.6)], fill=GRAY3)
            lx += s(9)
        y += s(32)

    y += s(8)
    dashed_h(d, px0, px1, y, LINE, width=max(2, s(1.4)), dash=s(9), gap=s(8))

    # 연간 누수
    y += s(22)
    f_lbl = font("Medium", s(18))
    d.text((px0, y), "이 습관 그대로 1년이면", font=f_lbl, fill=GRAY1)
    f_save = font("SemiBold", s(15))
    save = "지키는 돈 42만원"
    sw = tw(d, save, f_save) + s(24)
    d.rounded_rectangle([px1 - sw, y - s(5), px1, y + s(27)], radius=s(16), fill=RED_L)
    d.text((px1 - sw + s(12), y + s(1)), save, font=f_save, fill=RED)

    y += s(28)
    f_big = font("ExtraBold", s(48))
    mono = "1,284,000"
    d.text((px0 - s(2), y - s(4)), mono, font=f_big, fill=RED)
    d.text((px0 + tw(d, mono, f_big) + s(6), y + s(14)), "원", font=font("Bold", s(24)), fill=RED)
    y += s(52)

    # 4축 바
    f_ax = font("Medium", s(15))
    f_axb = font("SemiBold", s(15))
    axes = [("계획", 32, "충동", 68), ("가성비", 44, "로망", 56),
            ("방어", 38, "플렉스", 62), ("혼자", 61, "관계", 39)]
    for l, lv, r, rv in axes:
        d.text((px0, y), l, font=f_ax, fill=GRAY2)
        lx = px0 + tw(d, l, f_ax) + s(7)
        d.text((lx, y - s(1)), str(lv), font=f_axb, fill=INK)
        rt = str(rv)
        rw = tw(d, r, f_ax) + s(7) + tw(d, rt, f_axb)
        d.text((px1 - rw, y), r, font=f_ax, fill=GRAY2)
        d.text((px1 - tw(d, rt, f_axb), y - s(1)), rt, font=f_axb, fill=INK)
        by = y + s(23)
        bw = px1 - px0
        d.rounded_rectangle([px0, by, px0 + bw, by + s(7)], radius=s(4), fill=(239, 241, 243))
        fill_w = int(bw * lv / 100)
        d.rounded_rectangle([px0, by, px0 + max(fill_w, s(7)), by + s(7)], radius=s(4), fill=BLUE)
        d.ellipse([px0 + fill_w - s(6), by - s(2), px0 + fill_w + s(6), by + s(9)],
                  fill=WHITE, outline=BLUE, width=max(2, s(2.4)))
        y += s(36)

    # 바코드
    y += s(6)
    barcode(d, px0, y, px1 - px0, s(42), seed=11)
    y += s(50)
    f_code = font("Medium", s(14))
    d.text((px0, y), "8801 2345 6789   ·   receipt-mbti", font=f_code, fill=GRAY3)

    # ══════════════ 왼쪽: 텍스트 ══════════════
    lx = s(80)
    ky = s(126)
    chip = "3분이면 끝나는 소비 진단"
    f_chip = font("SemiBold", s(19))
    cw = tw(d, chip, f_chip, s(-0.2)) + s(62)
    d.rounded_rectangle([lx, ky, lx + cw, ky + s(44)], radius=s(22), fill=WHITE)
    d.ellipse([lx + s(20), ky + s(18), lx + s(28), ky + s(26)], fill=BLUE)
    d.text((lx + s(38), ky + s(10)), chip, font=f_chip, fill=BLUE)

    f_title = font("ExtraBold", s(76))
    ty = s(196)
    text_tracked(d, (lx - s(4), ty), "내 소비 영수증", f_title, INK, tracking=s(-2.6))
    ty2 = ty + s(92)
    text_tracked(d, (lx - s(4), ty2), "MBTI", f_title, BLUE, tracking=s(-2.6))

    f_sub = font("Medium", s(29))
    sy = ty2 + s(112)
    d.text((lx, sy), "영수증으로 보는 내 소비 본캐", font=f_sub, fill=GRAY1)

    f_feat = font("Medium", s(21))
    fy = sy + s(66)
    for t in ["12가지 소비 본캐 유형 판독", "연간 새는 돈 vs 지키는 돈 계산", "내 영수증 이미지로 저장"]:
        r = s(11)
        cyc = fy + s(15)
        d.ellipse([lx + s(1), cyc - r, lx + s(1) + 2 * r, cyc + r], fill=BLUE_L)
        d.line([lx + s(8), cyc + s(1), lx + s(12), cyc + s(5)], fill=BLUE, width=max(2, s(2.2)))
        d.line([lx + s(12), cyc + s(5), lx + s(18), cyc - s(4)], fill=BLUE, width=max(2, s(2.2)))
        d.text((lx + s(36), fy), t, font=f_feat, fill=GRAY1)
        fy += s(44)

    # ── 미니 안내 카드 ──
    c_x0, c_y0, c_x1 = lx, s(628), s(560)
    soft_shadow(img, (c_x0, c_y0, c_x1, c_y0 + s(94)), s(20), s(14), s(6), alpha=26)
    d.rounded_rectangle([c_x0, c_y0, c_x1, c_y0 + s(94)], radius=s(20), fill=WHITE)
    ic = s(54)
    d.rounded_rectangle([c_x0 + s(20), c_y0 + s(20), c_x0 + s(20) + ic, c_y0 + s(20) + ic],
                        radius=s(16), fill=BLUE_L)
    # 영수증 아이콘
    ix, iy = c_x0 + s(34), c_y0 + s(33)
    d.rounded_rectangle([ix, iy, ix + s(26), iy + s(28)], radius=s(4), outline=BLUE, width=max(2, s(2)))
    for i in range(3):
        d.line([ix + s(5), iy + s(8) + i * s(6), ix + s(21), iy + s(8) + i * s(6)],
               fill=BLUE, width=max(1, s(1.6)))
    f_t = font("SemiBold", s(19))
    f_st = font("Medium", s(16))
    d.text((c_x0 + s(90), c_y0 + s(24)), "영수증 PNG로 저장 · 공유", font=f_t, fill=INK)
    d.text((c_x0 + s(90), c_y0 + s(52)), "카톡·인스타에 바로 붙여넣기", font=f_st, fill=GRAY2)

    # 하단 브랜드
    by = s(776)
    d.rounded_rectangle([lx, by + s(2), lx + s(4), by + s(30)], radius=s(2), fill=BLUE)
    f_brand = font("SemiBold", s(19))
    d.text((lx + s(16), by), "2026 소비본캐 판독소", font=f_brand, fill=GRAY2)

    out = img.resize((w_out, h_out), Image.LANCZOS)
    out.save(path, quality=93, optimize=True, progressive=True)
    print("saved", path, out.size)


if __name__ == "__main__":
    build(1200, 900, os.path.join(HERE, "og.jpg"))
    build(1440, 1080, os.path.join(HERE, "representative.jpg"))
