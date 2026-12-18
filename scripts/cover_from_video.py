#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
兔兔英语 · 从成片抽帧做 3:4 封面（Level 1 现行风格）

用法：
    python3 scripts/cover_from_video.py \
        --video 成片/xxx.mp4 --time 7.0 \
        --cn "大苹果" --en "apple" \
        --badge "兔兔英语 · 番外" \
        --out 封面/Level1/封面_番外_apple_3x4.png

规则（与 2026-12-18 前 5 集封面一致）：
  1. 从成片指定秒抽帧，居中裁 3:4；裁切高度只取画面上方 90%，
     避开底部字幕带，左上角角标也在裁切范围之外；
  2. 中文大标题：明黄填充 + 白描边 + 深棕外框，微旋转 -4°，两侧星形；
  3. 英文小字白色粗体 + 深棕描边，紧随中文下方，同角度旋转；
  4. 底部深棕圆角小条放教材同步字样（正片用「剑桥 Super Safari 同步 · Level 1」，
     番外不在 Level 1 词表内，用「兔兔英语 · 番外」，不要误导）；
  5. 文字全部后期叠加，绝不交给生成模型写字。

依赖：ffmpeg、Pillow
"""
import argparse
import math
import os
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1440
YELLOW = (255, 211, 59)
WHITE = (255, 255, 255)
BROWN = (92, 52, 20)
BADGE_BG = (101, 58, 22)
BADGE_FG = (255, 226, 160)

CN_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\msyh.ttc",
    "/System/Library/Fonts/PingFang.ttc",
]
EN_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    r"C:\Windows\Fonts\arialbd.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
]


def font(candidates, size):
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    raise SystemExit(f"找不到可用字体: {candidates}")


def extract_frame(video, time_s):
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        path = tmp.name
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-ss", str(time_s), "-i", video,
         "-frames:v", "1", path],
        check=True,
    )
    return Image.open(path).convert("RGB")


def crop_3x4(frame, shift_x=0.0):
    """居中裁 3:4，高度取上方 90% 避开底部字幕。shift_x 为画面宽度比例的水平偏移。"""
    fw, fh = frame.size
    ch = int(fh * 0.90)
    cw = int(ch * 3 / 4)
    x = max(0, min(fw - cw, (fw - cw) // 2 + int(fw * shift_x)))
    return frame.crop((x, 0, x + cw, ch)).resize((W, H), Image.LANCZOS)


def draw_star(draw, cx, cy, r, fill=WHITE, outline=BROWN):
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.38
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts, fill=fill, outline=outline, width=4)


def text_layer(text, fnt, fill, stroke_w, stroke_fill=None, pad=None):
    """把带描边的文字画到透明层上。pad 固定画布留白，便于多层描边对齐叠加。"""
    if pad is None:
        pad = stroke_w
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    box = tmp.textbbox((0, 0), text, font=fnt, stroke_width=pad)
    w, h = box[2] - box[0], box[3] - box[1]
    layer = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.text((pad - box[0], pad - box[1]), text, font=fnt,
           fill=fill, stroke_width=stroke_w,
           stroke_fill=stroke_fill if stroke_fill is not None else BROWN)
    return layer


def fit_font(candidates, text, max_w, start_size, stroke_w):
    size = start_size
    while size > 40:
        fnt = font(candidates, size)
        box = ImageDraw.Draw(Image.new("RGBA", (10, 10))).textbbox(
            (0, 0), text, font=fnt, stroke_width=stroke_w)
        if box[2] - box[0] <= max_w:
            return fnt
        size -= 10
    return font(candidates, size)


def make_cover(video, time_s, cn, en, badge, out, shift_x=0.0):
    img = crop_3x4(extract_frame(video, time_s), shift_x).convert("RGBA")

    # 标题块（中文 + 英文 + 星形）画在透明层上整体旋转
    title = Image.new("RGBA", (W, 560), (0, 0, 0, 0))
    cn_font = fit_font(CN_CANDIDATES, cn, W - 220, 300, 34)
    # 三层描边：深棕外框 → 白描边 → 明黄填充
    cn_layer = text_layer(cn, cn_font, BROWN, 34, BROWN, pad=34)
    cx = (W - cn_layer.width) // 2
    title.alpha_composite(cn_layer, (cx, 30))
    title.alpha_composite(text_layer(cn, cn_font, WHITE, 24, WHITE, pad=34), (cx, 30))
    title.alpha_composite(text_layer(cn, cn_font, YELLOW, 12, YELLOW, pad=34), (cx, 30))
    d = ImageDraw.Draw(title)
    draw_star(d, max(46, cx - 30), 110, 34)
    draw_star(d, min(W - 46, cx + cn_layer.width + 30), 110, 34)

    en_font = fit_font(EN_CANDIDATES, en, W - 300, 110, 10)
    en_layer = text_layer(en, en_font, WHITE, 10)
    title.alpha_composite(en_layer, ((W - en_layer.width) // 2,
                                     40 + cn_layer.height + 6))
    title = title.rotate(4, resample=Image.BICUBIC, center=(W // 2, 240))
    img.alpha_composite(title, (0, 10))

    # 底部小条
    badge_font = font(CN_CANDIDATES, 46)
    d = ImageDraw.Draw(img)
    box = d.textbbox((0, 0), badge, font=badge_font)
    bw, bh = box[2] - box[0] + 72, 84
    bx, by = (W - bw) // 2, H - bh - 44
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=bh // 2, fill=BADGE_BG)
    d.text((bx + (bw - (box[2] - box[0])) // 2 - box[0],
            by + (bh - (box[3] - box[1])) // 2 - box[1]),
           badge, font=badge_font, fill=BADGE_FG)

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.convert("RGB").save(out)
    print(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--video", required=True)
    p.add_argument("--time", type=float, default=7.0)
    p.add_argument("--cn", required=True)
    p.add_argument("--en", required=True)
    p.add_argument("--badge", default="剑桥 Super Safari 同步 · Level 1")
    p.add_argument("--shift-x", type=float, default=0.0,
                   help="裁切水平偏移（画面宽度比例，负数向左）")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    make_cover(a.video, a.time, a.cn, a.en, a.badge, a.out, a.shift_x)
