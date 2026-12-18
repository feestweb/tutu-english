#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
兔兔英语 · 封面生成器（3:4，1080x1440）

用法：
    python cover_gen.py --bg <底图本地路径或URL> --cn "我是兔兔" --en "My name is Tutu" --out 封面.png

规则（按对标账号拆解，见 README 第九节）：
  1. 底图必须是不带任何文字的 3:4 场景图；
  2. 中文标题超粗圆体，明黄填充 + 白粗描边 + 深棕外框，旋转 5 度，两侧星形；
  3. 英文白色细体，字号约为中文 1/3，紧随中文下方；
  4. 标题块整体压在画面上方 py = 3% H 处，底边不得压到角色头顶。

依赖：Pillow
"""
import argparse
import io
import math
import os
import sys
import urllib.request

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1440

YELLOW = (255, 211, 59)
WHITE = (255, 255, 255)
BROWN = (92, 52, 20)

# 中文字体候选：Linux(Noto) → Windows(微软雅黑 Bold) → macOS
CN_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\msyh.ttc",
    "/System/Library/Fonts/PingFang.ttc",
]
EN_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\msyh.ttc",
    "/System/Library/Fonts/PingFang.ttc",
]


def pick(paths):
    for p in paths:
        if os.path.exists(p):
            return p
    sys.exit("找不到可用字体，请手动修改 CN_CANDIDATES / EN_CANDIDATES")


def load_bg(src):
    if src.startswith("http"):
        req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=60).read()
        im = Image.open(io.BytesIO(data))
    else:
        im = Image.open(src)
    return im.convert("RGB").resize((W, H), Image.LANCZOS)


PROBE = ImageDraw.Draw(Image.new("RGB", (10, 10)))


def measure(txt, font):
    b = PROBE.textbbox((0, 0), txt, font=font)
    return b[2] - b[0], b[3] - b[1]


def render_block(txt, font, fill, mid, outer, ow, mw, pad):
    """把一行字渲染成紧贴字形的透明图层（含多层描边）。

    关键点：先按 textbbox 量出真实字形范围，再 crop(getbbox())，
    这样中英两行拼接时用的是字形边界而不是行高，底边才不会粘在一起。
    """
    tw, th = measure(txt, font)
    lay = Image.new("RGBA", (tw + pad * 2 + 10, th + pad * 2 + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    xy = (pad, pad)
    d.text(xy, txt, font=font, fill=outer, stroke_width=ow, stroke_fill=outer)
    if mw:
        d.text(xy, txt, font=font, fill=mid, stroke_width=mw, stroke_fill=mid)
    d.text(xy, txt, font=font, fill=fill)
    return lay.crop(lay.getbbox())


def star(draw, cx, cy, r):
    pts = []
    for i in range(8):
        ang = -math.pi / 2 + i * math.pi / 4
        rad = r if i % 2 == 0 else r * 0.36
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts, fill=WHITE, outline=BROWN, width=max(3, r // 5))


def build(bg, cn_text, en_text, out):
    cn_font_path, en_font_path = pick(CN_CANDIDATES), pick(EN_CANDIDATES)

    # 中文：宽度自适应到画面 70%（超过就会压到角色）
    target = int(W * 0.70)
    cn_font, cn_size = None, 0
    for s in range(420, 60, -2):
        f = ImageFont.truetype(cn_font_path, s)
        if measure(cn_text, f)[0] <= target:
            cn_font, cn_size = f, s
            break

    # 英文：约中文 1/3，且不超过画面 84%
    en_size = max(38, int(cn_size * 0.33))
    en_font = ImageFont.truetype(en_font_path, en_size)
    while measure(en_text, en_font)[0] > W * 0.84 and en_size > 30:
        en_size -= 2
        en_font = ImageFont.truetype(en_font_path, en_size)

    cn_lay = render_block(cn_text, cn_font, YELLOW, WHITE, BROWN,
                          max(6, cn_size // 13), max(4, cn_size // 26), 40)
    en_lay = render_block(en_text, en_font, WHITE, WHITE, BROWN,
                          max(3, en_size // 10), 0, 20)

    gap = int(cn_size * 0.22)
    can_w = max(cn_lay.width, en_lay.width) + int(cn_size * 1.6)
    can_h = cn_lay.height + gap + en_lay.height
    block = Image.new("RGBA", (can_w, can_h), (0, 0, 0, 0))
    block.alpha_composite(cn_lay, ((can_w - cn_lay.width) // 2, 0))
    block.alpha_composite(en_lay, ((can_w - en_lay.width) // 2, cn_lay.height + gap))

    d = ImageDraw.Draw(block)
    sr = int(cn_size * 0.17)
    cn_left = (can_w - cn_lay.width) // 2
    cy = cn_lay.height // 2
    star(d, max(sr + 6, cn_left - int(cn_size * 0.40)), cy, sr)
    star(d, min(can_w - sr - 6, cn_left + cn_lay.width + int(cn_size * 0.40)), cy, sr)

    block = block.rotate(5, expand=True, resample=Image.BICUBIC)

    bg_rgba = bg.convert("RGBA")
    px = (W - block.width) // 2
    py = int(H * 0.030)
    bg_rgba.alpha_composite(block, (px, py))

    out_im = bg_rgba.convert("RGB")
    out_im.save(out, quality=95)
    print("saved", out, out_im.size, "cn", cn_size, "en", en_size,
          "block_h", block.height, "bottom_y", py + block.height)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--bg", required=True, help="底图路径或 URL（必须不带文字）")
    ap.add_argument("--cn", default="我是兔兔")
    ap.add_argument("--en", default="My name is Tutu")
    ap.add_argument("--out", default="封面.png")
    a = ap.parse_args()
    build(load_bg(a.bg), a.cn, a.en, a.out)
