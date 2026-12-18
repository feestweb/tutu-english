from PIL import Image, ImageDraw, ImageFont

BASE = r"C:\Users\Administrator\AppData\Local\Doubao\User Data\Profile 3\.doubao\agent_mode\workspace\.sessions\38460853545454850\agents\m_0cwrklzs5JK\ep1"
FONT = r"C:\Windows\Fonts\msyhbd.ttc"
BROWN = (74, 46, 18, 255)
ORANGE = (226, 118, 34, 255)
ZH = (110, 78, 44, 255)
WHITE_S = (255, 252, 245, 255)

EN_SIZE, ZH_SIZE, INK = 56, 40, 26
PAD_X, PAD_Y = 150, 58

f_en = ImageFont.truetype(FONT, EN_SIZE)
f_zh = ImageFont.truetype(FONT, ZH_SIZE)

subs = [
    ("s1", [("What ", BROWN), ("color", ORANGE), ("?", BROWN)], "什么颜色？"),
    ("s2", [("Red", ORANGE), ("!", BROWN)], "红色！"),
    ("s3", [("Red apple", ORANGE), ("!", BROWN)], "红苹果！"),
    ("s4", [("Your turn", ORANGE), ("!", ORANGE)], "该你啦，说说看！"),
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

lg = Image.open(f"{BASE}\\logo.png")
print("logo", lg.size)
