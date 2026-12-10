#!/usr/bin/env python3
"""githome の紹介動画（3.2秒・縦 1080x1920）を items.json から作る。

使い方:  python3 tools/make_videos.py [id ...]
  何も指定しなければ 9 本すべて。--stills を付けると静止画だけ作る（確認用）。
出力:    videos/1080/NN-id.mp4（投稿用）、videos/NN-id.mp4（ページ用 540x960）、
         videos/NN-id.jpg（ポスター画像）

構成は添付の TL 動画と同じ 3 カット:
  0.00-0.80 秒  カット1  ことば一つだけを大きく
  0.80-0.97 秒  フェード
  0.97-1.90 秒  カット2  初めの 2 行（全文と同じ位置）＋ 上の見出し・下の URL
  1.90-2.07 秒  フェード
  2.07-3.20 秒  カット3  全文（3 行）
背景は外部の画像やサービスを使わず、この中で描く。
必要なもの: Python 3, Pillow, numpy, scipy, ffmpeg, Noto Sans/Serif CJK
"""
import json, math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1920
FONT_DIR = "/usr/share/fonts/opentype/noto/"
F_BLACK = FONT_DIR + "NotoSansCJK-Black.ttc"
F_BOLD = FONT_DIR + "NotoSansCJK-Bold.ttc"
F_SERIF = FONT_DIR + "NotoSerifCJK-Medium.ttc"
TEXT_W = 888          # 文字の行を合わせる横幅（添付動画と同じ）
TEXT_CY = 982         # 文字のかたまりの中心の高さ
LINE_GAP = 58
STROKE = 14           # 縁取りの太さ
VSTRETCH = 1.12       # 縦に少し伸ばす（縦長に詰める）


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


# ---------------------------------------------------------------- 背景
def vgrad(stops):
    """縦のグラデーション。stops = [(位置0-1, '#rrggbb'), ...]"""
    ys = np.linspace(0, 1, H)
    img = np.zeros((H, W, 3))
    pos = [p for p, _ in stops]
    cols = [hexrgb(c) for _, c in stops]
    for ch in range(3):
        img[:, :, ch] = np.interp(ys, pos, [c[ch] for c in cols])[:, None]
    return img


def to_img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")


def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def paste(base, lay, blur=0):
    if blur:
        lay = lay.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(lay)
    return base


def rgba(h, a):
    r, g, b = hexrgb(h).astype(int)
    return (int(r), int(g), int(b), int(a))


def bokeh(base, rnd, n, colors, rmin, rmax, amin, amax, blur, area=(0, 0, W, H)):
    lay = layer()
    d = ImageDraw.Draw(lay)
    for _ in range(n):
        r = rnd.uniform(rmin, rmax)
        x = rnd.uniform(area[0], area[2])
        y = rnd.uniform(area[1], area[3])
        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(rnd.choice(colors), rnd.uniform(amin, amax)))
    return paste(base, lay, blur)


def bg_stage(rnd):
    b = to_img(vgrad([(0, "#12041F"), (0.45, "#4A0C5E"), (0.75, "#2E0840"), (1, "#0C0212")])).convert("RGBA")
    lay = layer(); d = ImageDraw.Draw(lay)
    for x0, col in [(160, "#FF9AE6"), (420, "#FFFFFF"), (700, "#9AE8FF"), (930, "#FFD6F4")]:
        d.polygon([(x0 - 18, 0), (x0 + 18, 0), (x0 + 260, 1500), (x0 - 260, 1500)], fill=rgba(col, 46))
    paste(b, lay, 26)
    bokeh(b, rnd, 46, ["#FF5FC8", "#7FE4FF", "#FFE45F", "#FFFFFF"], 8, 46, 60, 150, 7, (0, 250, W, 1350))
    # 客席の頭と手（シルエット）
    lay = layer(); d = ImageDraw.Draw(lay)
    for i in range(16):
        x = i * 72 + rnd.uniform(-20, 20); y = 1560 + rnd.uniform(-30, 40); r = rnd.uniform(44, 58)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(6, 1, 10, 255))
        if rnd.random() < 0.45:
            d.line([(x + 20, y), (x + rnd.uniform(-30, 60), y - rnd.uniform(160, 260))], fill=(6, 1, 10, 255), width=26)
            # ペンライト
            px, py = x + rnd.uniform(-20, 50), y - rnd.uniform(250, 330)
            d.line([(px, py), (px + 8, py + 90)], fill=rgba(rnd.choice(["#FF6FC8", "#7FE4FF", "#FFE45F"]), 230), width=16)
    d.rectangle([0, 1600, W, H], fill=(6, 1, 10, 255))
    paste(b, lay, 1.5)
    # 小さなカレンダーのます（予定帳）
    lay = layer(); d = ImageDraw.Draw(lay)
    for r_ in range(5):
        for c in range(7):
            x = 610 + c * 58; y = 300 + r_ * 58
            d.rounded_rectangle([x, y, x + 48, y + 48], 8, outline=rgba("#FFC4EE", 70), width=3)
            if rnd.random() < 0.22:
                d.ellipse([x + 16, y + 16, x + 32, y + 32], fill=rgba("#FF6FC8", 170))
    paste(b, lay, 1.2)
    return b


def bg_station(rnd):
    b = to_img(vgrad([(0, "#040B14"), (0.5, "#0B2238"), (0.72, "#0A1B2C"), (1, "#03070C")])).convert("RGBA")
    vx, vy = 540, 1060
    bokeh(b, rnd, 60, ["#FFD28A", "#9ED8FF", "#FFFFFF"], 3, 16, 70, 170, 3, (0, 820, W, 1080))
    lay = layer(); d = ImageDraw.Draw(lay)
    # ホームの床と黄色い線
    d.polygon([(0, H), (0, 1260), (vx - 40, vy), (vx - 20, vy), (300, H)], fill=(20, 30, 42, 255))
    d.polygon([(W, H), (W, 1260), (vx + 40, vy), (vx + 20, vy), (780, H)], fill=(20, 30, 42, 255))
    d.line([(300, H), (vx - 20, vy)], fill=rgba("#FFC400", 220), width=10)
    d.line([(780, H), (vx + 20, vy)], fill=rgba("#FFC400", 220), width=10)
    # レールとまくらぎ
    for t in np.linspace(0, 1, 26) ** 2.2:
        y = vy + (H - vy) * t; half = 30 + 210 * t
        d.line([(vx - half, y), (vx + half, y)], fill=(60, 70, 80, 200), width=max(2, int(14 * t)))
    for off in (-150, 150):
        d.line([(vx + off, H), (vx + off * 0.08, vy)], fill=(170, 190, 205, 230), width=8)
    # 天井の照明
    for t in np.linspace(0.05, 1, 9) ** 1.8:
        y = vy - (vy - 120) * t; half = 30 + 470 * t
        for s in (-1, 1):
            x = vx + s * half
            r = 4 + 18 * t
            d.ellipse([x - r * 2.2, y - r, x + r * 2.2, y + r], fill=(255, 236, 190, 235))
    paste(b, lay, 1)
    glow = layer(); d = ImageDraw.Draw(glow)
    for t in np.linspace(0.05, 1, 9) ** 1.8:
        y = vy - (vy - 120) * t; half = 30 + 470 * t
        for s in (-1, 1):
            x = vx + s * half; r = 30 + 60 * t
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 210, 140, 60))
    paste(b, glow, 30)
    # 発車標（LED の点）
    lay = layer(); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([150, 380, 930, 560], 14, fill=(8, 8, 10, 235), outline=(90, 100, 110, 255), width=6)
    for row in range(3):
        for col in range(52):
            if rnd.random() < 0.55:
                x = 180 + col * 14; y = 410 + row * 46
                d.rectangle([x, y, x + 9, y + 26], fill=rgba(rnd.choice(["#FFB000", "#FFB000", "#5CFF7A"]), 210))
    paste(b, lay, 0.8)
    return b


def bg_breaking(rnd):
    b = to_img(vgrad([(0, "#0B0B0D"), (0.5, "#1C1A1E"), (1, "#070708")])).convert("RGBA")
    lay = layer(); d = ImageDraw.Draw(lay)
    # 新聞の段（字の並びを線で）
    for col in range(4):
        x0 = 70 + col * 245
        for i in range(70):
            y = 160 + i * 24
            ln = rnd.uniform(0.55, 1.0) * 205
            d.rectangle([x0, y, x0 + ln, y + 9], fill=(200, 200, 205, 34))
    paste(b, lay, 1.2)
    glow = layer(); d = ImageDraw.Draw(glow)
    d.ellipse([140, 650, 940, 1350], fill=rgba("#C4001A", 120))
    paste(b, glow, 120)
    lay = layer(); d = ImageDraw.Draw(lay)
    for k, (y, h_, a) in enumerate([(-200, 70, 170), (-60, 26, 150), (1620, 80, 200), (1730, 24, 160)]):
        d.polygon([(0, y + 400), (W, y), (W, y + h_), (0, y + 400 + h_)], fill=rgba("#D0001E", a))
    paste(b, lay, 0.8)
    # 速報のテロップ帯
    lay = layer(); d = ImageDraw.Draw(lay)
    d.rectangle([0, 1520, W, 1590], fill=rgba("#C4001A", 220))
    d.rectangle([0, 1520, 190, 1590], fill=rgba("#FFFFFF", 235))
    x = 220
    while x < W:
        ln = rnd.uniform(40, 130)
        d.rectangle([x, 1545, x + ln, 1565], fill=(255, 255, 255, 200)); x += ln + 26
    paste(b, lay, 0.6)
    return b


def bg_frames(rnd):
    b = to_img(vgrad([(0, "#020A18"), (0.5, "#08264E"), (1, "#020812")])).convert("RGBA")
    glow = layer(); d = ImageDraw.Draw(glow)
    d.ellipse([-200, 500, 1280, 1500], fill=rgba("#1E78FF", 90))
    paste(b, glow, 140)
    lay = layer(); d = ImageDraw.Draw(lay)
    fw, fh = 190, 338
    for row in range(-1, 6):
        shift = (row % 2) * 105
        for col in range(-1, 6):
            x = col * 220 + shift - 60; y = row * 380 + 60
            a = rnd.uniform(40, 120)
            d.rounded_rectangle([x, y, x + fw, y + fh], 18, outline=rgba("#7FD0FF", a), width=5,
                                fill=rgba("#0A3A78", a * 0.5))
            if rnd.random() < 0.5:
                cx, cy = x + fw / 2, y + fh / 2
                d.polygon([(cx - 22, cy - 30), (cx - 22, cy + 30), (cx + 32, cy)], fill=rgba("#BFE9FF", a + 40))
            # 動画の下に焼き込んだ URL の線
            d.rectangle([x + 22, y + fh - 40, x + fw - 22, y + fh - 30], fill=rgba("#BFE9FF", a))
    lay = lay.rotate(-8, resample=Image.BICUBIC, center=(W / 2, H / 2))
    paste(b, lay, 2)
    return b


def bg_confetti(rnd):
    b = to_img(vgrad([(0, "#03211F"), (0.5, "#0A4A44"), (1, "#021613")])).convert("RGBA")
    glow = layer(); d = ImageDraw.Draw(glow)
    d.ellipse([100, 600, 980, 1400], fill=rgba("#FF8A3D", 80))
    paste(b, glow, 130)
    for blur, n, size in [(5, 40, (26, 60)), (1.2, 70, (14, 34))]:
        lay = layer()
        for _ in range(n):
            w_, h_ = rnd.uniform(*size), rnd.uniform(*size) * 0.45
            piece = Image.new("RGBA", (int(w_) + 4, int(h_) + 4), (0, 0, 0, 0))
            ImageDraw.Draw(piece).rectangle([2, 2, w_, h_], fill=rgba(rnd.choice(
                ["#C6FF3A", "#FF8A3D", "#FF5FA2", "#FFE45F", "#6FE7FF"]), rnd.uniform(140, 230)))
            piece = piece.rotate(rnd.uniform(0, 180), expand=True, resample=Image.BICUBIC)
            lay.alpha_composite(piece, (int(rnd.uniform(0, W - 60)), int(rnd.uniform(0, H - 60))))
        paste(b, lay, blur)
    # 3.2 秒のタイマーの輪
    lay = layer(); d = ImageDraw.Draw(lay)
    d.ellipse([700, 260, 960, 520], outline=rgba("#FFFFFF", 70), width=14)
    d.arc([700, 260, 960, 520], -90, 200, fill=rgba("#C6FF3A", 210), width=14)
    paste(b, lay, 1)
    return b


def bubble(d, box, tail_left, outline, fill):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, 46, outline=outline, fill=fill, width=6)
    if tail_left:
        d.polygon([(x0 + 60, y1 - 4), (x0 + 20, y1 + 60), (x0 + 130, y1 - 4)], fill=fill, outline=outline)
    else:
        d.polygon([(x1 - 60, y1 - 4), (x1 - 20, y1 + 60), (x1 - 130, y1 - 4)], fill=fill, outline=outline)


def bg_bubbles(rnd):
    b = to_img(vgrad([(0, "#0E0F12"), (0.5, "#2A1A10"), (1, "#0B0A0B")])).convert("RGBA")
    glow = layer(); d = ImageDraw.Draw(glow)
    d.ellipse([60, 520, 1020, 1480], fill=rgba("#FF7A1A", 70))
    paste(b, glow, 140)
    bokeh(b, rnd, 30, ["#FFB066", "#FFE2B8"], 10, 40, 40, 110, 9)
    lay = layer(); d = ImageDraw.Draw(lay)
    y = 170
    for i in range(7):
        left = (i % 2 == 0)
        w_ = rnd.uniform(470, 700); h_ = rnd.uniform(150, 230)
        x0 = 60 if left else W - 60 - w_
        bubble(d, (x0, y, x0 + w_, y + h_), left, rgba("#F4E3C8", 120), rgba("#F4E3C8", 26))
        for k in range(int(h_ // 60)):
            d.rectangle([x0 + 50, y + 45 + k * 52, x0 + 50 + rnd.uniform(0.4, 0.85) * (w_ - 100), y + 65 + k * 52],
                        fill=rgba("#F4E3C8", 70))
        y += h_ + 100
    paste(b, lay, 2)
    return b


def bg_chart(rnd):
    b = to_img(vgrad([(0, "#030504"), (0.55, "#0A1E15"), (1, "#020403")])).convert("RGBA")
    lay = layer(); d = ImageDraw.Draw(lay)
    for x in range(0, W, 90):
        d.line([(x, 0), (x, H)], fill=(60, 255, 150, 22), width=2)
    for y in range(0, H, 90):
        d.line([(0, y), (W, y)], fill=(60, 255, 150, 22), width=2)
    paste(b, lay)
    lay = layer(); d = ImageDraw.Draw(lay)
    price = 1250.0; pts = []
    for i in range(30):
        x = 30 + i * 35
        o = price; c = o + rnd.gauss(-9, 42)
        hi = max(o, c) + abs(rnd.gauss(0, 22)); lo = min(o, c) - abs(rnd.gauss(0, 22))
        col = "#2BE38A" if c < o else "#FF4D5E"   # 画面では上が値上がり（y が小さい）
        d.line([(x, hi), (x, lo)], fill=rgba(col, 200), width=4)
        d.rectangle([x - 11, min(o, c), x + 11, max(o, c) + 3], fill=rgba(col, 210))
        pts.append((x, (o + c) / 2)); price = c
    d.line(pts, fill=rgba("#FFD23F", 200), width=6, joint="curve")
    paste(b, lay, 1)
    glow = layer(); ImageDraw.Draw(glow).line(pts, fill=rgba("#FFD23F", 160), width=40)
    paste(b, glow, 26)
    # 金色の硬貨
    lay = layer(); d = ImageDraw.Draw(lay)
    for (cx, cy, r) in [(860, 330, 120), (200, 300, 70), (930, 1580, 90)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba("#B8860B", 150), outline=rgba("#FFD23F", 210), width=10)
        d.ellipse([cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7], outline=rgba("#FFE38A", 140), width=6)
    paste(b, lay, 3)
    return b


def bg_cards(rnd):
    b = to_img(vgrad([(0, "#08041A"), (0.5, "#25124F"), (1, "#060313")])).convert("RGBA")
    glow = layer(); d = ImageDraw.Draw(glow)
    d.ellipse([80, 560, 1000, 1440], fill=rgba("#8A4DFF", 90))
    paste(b, glow, 140)
    for i in range(8):
        cw, ch = 520, 300
        card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
        a = rnd.uniform(70, 140)
        d.rounded_rectangle([0, 0, cw - 1, ch - 1], 28, fill=rgba("#2E1A66", a), outline=rgba("#D6B4FF", a + 40), width=5)
        d.rounded_rectangle([28, 28, 168, 272], 16, fill=rgba("#D6B4FF", a * 0.6))     # 縦動画のサムネイル
        d.polygon([(80, 130), (80, 170), (116, 150)], fill=rgba("#FFFFFF", a + 60))
        for k in range(4):
            d.rectangle([196, 50 + k * 52, 196 + rnd.uniform(0.5, 1) * 290, 70 + k * 52], fill=rgba("#E9DCFF", a))
        card = card.rotate(rnd.uniform(-16, 16), expand=True, resample=Image.BICUBIC)
        x = int(rnd.uniform(-120, W - 380)); y = int(i * 230 + rnd.uniform(-40, 40) - 60)
        lay = layer(); lay.alpha_composite(card, (max(-card.width + 10, x), y))
        paste(b, lay, 1.5)
    # 紙飛行機
    lay = layer(); d = ImageDraw.Draw(lay)
    d.polygon([(760, 300), (1010, 200), (880, 420)], fill=rgba("#F2E8FF", 200))
    d.polygon([(760, 300), (1010, 200), (840, 330)], fill=rgba("#C9A8FF", 220))
    paste(b, lay, 1)
    return b


def bg_phone(rnd):
    b = to_img(vgrad([(0, "#02110D"), (0.5, "#0A3529"), (1, "#020C09")])).convert("RGBA")
    glow = layer(); d = ImageDraw.Draw(glow)
    d.ellipse([140, 520, 940, 1500], fill=rgba("#18E0A0", 70))
    paste(b, glow, 150)
    lay = layer(); d = ImageDraw.Draw(lay)
    px0, py0, px1, py1 = 250, 330, 830, 1560
    d.rounded_rectangle([px0, py0, px1, py1], 80, fill=rgba("#06231B", 230), outline=rgba("#9BFFDA", 150), width=12)
    d.rounded_rectangle([px0 + 200, py0 + 26, px1 - 200, py0 + 54], 14, fill=rgba("#9BFFDA", 90))
    for r_ in range(6):
        for c in range(7):
            x = px0 + 50 + c * 70; y = py0 + 300 + r_ * 92
            d.rounded_rectangle([x, y, x + 58, y + 78], 10, outline=rgba("#9BFFDA", 80), width=3)
            if rnd.random() < 0.2:
                d.rectangle([x + 8, y + 46, x + 50, y + 62], fill=rgba("#6CFFC4", 190))
    # 機内モードの飛行機
    cx, cy = px0 + 110, py0 + 160
    d.polygon([(cx, cy - 60), (cx + 12, cy - 10), (cx + 70, cy + 18), (cx + 70, cy + 32), (cx + 12, cy + 18),
               (cx + 8, cy + 52), (cx + 26, cy + 66), (cx + 26, cy + 76), (cx, cy + 68), (cx - 26, cy + 76),
               (cx - 26, cy + 66), (cx - 8, cy + 52), (cx - 12, cy + 18), (cx - 70, cy + 32), (cx - 70, cy + 18),
               (cx - 12, cy - 10)], fill=rgba("#6CFFC4", 210))
    paste(b, lay, 1.5)
    bokeh(b, rnd, 26, ["#6CFFC4", "#FFFFFF"], 6, 26, 40, 110, 6)
    return b


THEMES = {"stage": bg_stage, "station": bg_station, "breaking": bg_breaking, "frames": bg_frames,
          "confetti": bg_confetti, "bubbles": bg_bubbles, "chart": bg_chart, "cards": bg_cards,
          "phone": bg_phone}


def finish_bg(img):
    """文字が読めるように全体を落ち着かせ、上下を暗くする（添付動画と同じ明るさの配分）。"""
    a = np.asarray(img.convert("RGB")).astype(float) * 0.82
    ys = np.linspace(0, 1, H)[:, None, None]
    top = np.clip(1 - ys / 0.16, 0, 1) * 0.55
    bot = np.clip((ys - 0.82) / 0.18, 0, 1) * 0.45
    a *= (1 - top - bot)
    xs = np.linspace(-1, 1, W)[None, :, None]
    a *= 1 - 0.22 * xs ** 2
    return a


# ---------------------------------------------------------------- 文字
_font_cache = {}


def font(path, size):
    k = (path, size)
    if k not in _font_cache:
        _font_cache[k] = ImageFont.truetype(path, size, index=0)
    return _font_cache[k]


def line_mask(text):
    f = font(F_BLACK, 300)
    l, t, r, b = f.getbbox(text)
    im = Image.new("L", (r - l + 20, b - t + 20), 0)
    ImageDraw.Draw(im).text((10 - l, 10 - t), text, font=f, fill=255)
    bb = im.getbbox()
    return im.crop(bb)


def text_block(lines, max_h=430, show=None):
    """lines 全体で位置を決め、初めの show 行だけを描く（カット2は全文と同じ位置に2行）。"""
    show = len(lines) if show is None else show
    masks = []
    for s in lines:
        m = line_mask(s)
        sx = TEXT_W / m.width
        sy = sx * VSTRETCH
        if m.height * sy > max_h:
            k = max_h / (m.height * sy); sx *= k; sy *= k
        masks.append(m.resize((max(1, round(m.width * sx)), max(1, round(m.height * sy))), Image.LANCZOS))
    total = sum(m.height for m in masks) + LINE_GAP * (len(masks) - 1)
    canvas = np.zeros((H, W))
    y = TEXT_CY - total // 2
    for m in masks[:show]:
        x = (W - m.width) // 2
        canvas[y:y + m.height, x:x + m.width] = np.maximum(canvas[y:y + m.height, x:x + m.width],
                                                           np.asarray(m, float) / 255)
        y += m.height + LINE_GAP
    return canvas


def draw_text(bg, mask, fill, edge):
    dist = ndimage.distance_transform_edt(mask < 0.5)
    stroke = np.maximum(np.clip(STROKE + 1 - dist, 0, 1), mask)
    shadow = ndimage.shift(stroke, (24, 22), order=1)
    shadow = ndimage.gaussian_filter(shadow, 5) * 0.78
    out = bg * (1 - shadow[..., None]) + np.array([4, 4, 8]) * shadow[..., None]
    e = hexrgb(edge)
    out = out * (1 - stroke[..., None]) + e * stroke[..., None]
    f = hexrgb(fill)
    out = out * (1 - mask[..., None]) + f * mask[..., None]
    return out


def draw_frame_text(img, item):
    """上の見出しと罫線、下のアカウントと URL（カット2・3）。"""
    d = ImageDraw.Draw(img)
    d.text((110, 196), f"{item['name']} / githito", font=font(F_SERIF, 30), fill=(240, 240, 240), anchor="ls")
    d.line([(110, 236), (970, 236)], fill=(235, 235, 235), width=2)
    d.text((110, 1704), "GitHub @Githitosh", font=font(F_SERIF, 30), fill=(235, 235, 235), anchor="ls")
    url = item["url"]
    size = 46
    while font(F_BOLD, size).getlength(url) > 860 and size > 26:
        size -= 1
    d.text((110, 1780), url, font=font(F_BOLD, size), fill=(255, 255, 255), anchor="ls")
    return img


def stills(item):
    rnd = random.Random(item["id"])
    bg = finish_bg(THEMES[item["theme"]](rnd))
    fill, edge = item["fill"], item["edge"]
    cut1 = to_img(draw_text(bg, text_block([item["word"]], max_h=380), fill, edge))
    cut2 = draw_frame_text(to_img(draw_text(bg, text_block(item["lines"], show=2), fill, edge)), item)
    cut3 = draw_frame_text(to_img(draw_text(bg, text_block(item["lines"]), fill, edge)), item)
    return cut1, cut2, cut3


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-2000:])
        raise SystemExit(f"ffmpeg failed: {' '.join(cmd[:6])} ...")


def encode(item, tmpdir, only_stills=False):
    name = f"{item['key']:02d}-{item['id']}"
    c1, c2, c3 = stills(item)
    paths = []
    for i, c in enumerate((c1, c2, c3), 1):
        p = os.path.join(tmpdir, f"{name}-cut{i}.png"); c.save(p); paths.append(p)
    if only_stills:
        return paths
    full_dir = os.path.join(ROOT, "videos", "1080"); os.makedirs(full_dir, exist_ok=True)
    full = os.path.join(full_dir, name + ".mp4"); tmp = full[:-4] + ".part.mp4"
    fc = ("[0:v]format=yuv420p,loop=-1:1,trim=duration=0.967,setpts=PTS-STARTPTS[a];"
          "[1:v]format=yuv420p,loop=-1:1,trim=duration=1.267,setpts=PTS-STARTPTS[b];"
          "[2:v]format=yuv420p,loop=-1:1,trim=duration=1.300,setpts=PTS-STARTPTS[c];"
          "[a][b]xfade=transition=fade:duration=0.167:offset=0.8[ab];"
          "[ab][c]xfade=transition=fade:duration=0.167:offset=1.9,trim=duration=3.2,format=yuv420p[v]")
    run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", paths[0], "-framerate", "30", "-i", paths[1],
         "-framerate", "30", "-i", paths[2], "-filter_complex", fc, "-map", "[v]", "-r", "30",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
         tmp])
    os.replace(tmp, full)
    web = os.path.join(ROOT, "videos", name + ".mp4"); tmp = web[:-4] + ".part.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", full, "-vf", "scale=540:960:flags=lanczos", "-c:v", "libx264",
         "-preset", "veryfast", "-crf", "25", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", tmp])
    os.replace(tmp, web)
    c3.resize((540, 960), Image.LANCZOS).save(os.path.join(ROOT, "videos", name + ".jpg"), quality=86)
    return [full, web]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only_stills = "--stills" in sys.argv
    data = json.load(open(os.path.join(ROOT, "items.json"), encoding="utf-8"))
    tmpdir = os.environ.get("GITHOME_TMP", "/tmp/githome-stills"); os.makedirs(tmpdir, exist_ok=True)
    for item in data["items"]:
        if args and item["id"] not in args:
            continue
        print(item["key"], item["id"], encode(item, tmpdir, only_stills), flush=True)


if __name__ == "__main__":
    main()
