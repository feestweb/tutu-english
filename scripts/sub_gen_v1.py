from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = r"C:\Users\Administrator\AppData\Local\Doubao\User Data\Profile 3\.doubao\agent_mode\workspace\.sessions\38460853545454850\agents\m_0cwrklzs5JK\build"
FONT = r"C:\Windows\Fonts\msyhbd.ttc"
BROWN = (74, 46, 18, 255)
ORANGE = (226, 118, 34, 255)
ZH = (110, 78, 44, 255)
WHITE_S = (255, 252, 245, 255)

EN_SIZE, ZH_SIZE, INK = 56, 40, 26
PAD_X, PAD_Y = 150, 58
HALO_ON = False

f_en = ImageFont.truetype(FONT, EN_SIZE)
f_zh = ImageFont.truetype(FONT, ZH_SIZE)

subs = [
    ("ls1", [("Hi! My name is ", BROWN), ("Tutu", ORANGE), (".", BROWN)], "嗨！我的名字叫兔兔。"),
    ("ls2", [("Nice to ", BROWN), ("meet you", ORANGE), ("!", BROWN)], "很高兴认识大家！"),
    ("ls3", [("I like ", BROWN), ("carrots", ORANGE), ("!", BROWN)], "我喜欢胡萝卜。"),
    ("ls4", [("Your turn", ORANGE), ("!", ORANGE)], "该你啦，说说你的名字吧！"),
]

m = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
en_ink = f_en.getbbox("Ag")
zh_ink = f_zh.getbbox("国")
en_h = en_ink[3] - en_ink[1]
zh_h = zh_ink[3] - zh_ink[1]
content_h = max(en_h, zh_h)

for name, parts, zh in subs:
    en_w = sum(m.textlength(t, font=f_en) for t, _ in parts)
    zh_w = m.textlength(zh, font=f_zh)
    cw = int(en_w + INK + zh_w)
    W = cw + PAD_X * 2
    H = int(content_h + PAD_Y * 2)

    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if HALO_ON:
        halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hd = ImageDraw.Draw(halo)
        hd.ellipse([60, PAD_Y - 30, W - 60, H - PAD_Y + 30], fill=(255, 250, 240, 90))
        halo = halo.filter(ImageFilter.GaussianBlur(30))
        card = Image.alpha_composite(card, halo)

    d = ImageDraw.Draw(card)
    x = PAD_X
    y = PAD_Y + (content_h - en_h) / 2 - en_ink[1]
    for t, c in parts:
        d.text((x, y), t, font=f_en, fill=c, stroke_width=6, stroke_fill=WHITE_S)
        x += d.textlength(t, font=f_en)
    d.text((x + INK, PAD_Y + (content_h - zh_h) / 2 - zh_ink[1]), zh,
           font=f_zh, fill=ZH, stroke_width=5, stroke_fill=WHITE_S)
    card.save(f"{BASE}\\{name}.png")
    print(name, card.size)
