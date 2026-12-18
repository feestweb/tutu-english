from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 820, 360
ORANGE = (246, 146, 52, 255)
ORANGE_D = (222, 112, 30, 255)
GREEN = (104, 178, 96, 255)
GREEN_D = (78, 146, 74, 255)
WHITE = (255, 253, 246, 255)

# ---------- color layer ----------
col = Image.new("RGBA", (W, H), (0, 0, 0, 0))
cd = ImageDraw.Draw(col)

# leaves (separate from body, sitting above the left part)
cd.polygon([(186, 118), (150, 40), (236, 104)], fill=GREEN)
cd.polygon([(240, 106), (250, 26), (286, 104)], fill=GREEN_D)
cd.polygon([(292, 110), (352, 52), (336, 124)], fill=GREEN)

# carrot body
bx0, by0, bx1, by1 = 92, 116, 600, 286
cd.rounded_rectangle([bx0, by0, bx1, by1], radius=85, fill=ORANGE)
cd.polygon([(bx1 - 46, by0 + 8), (752, (by0 + by1) / 2), (bx1 - 46, by1 - 8)], fill=ORANGE_D)

# text
font = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 88)
txt = "动物英语"
bbox = cd.textbbox((0, 0), txt, font=font)
tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
cd.text((bx0 + 48 - bbox[0], (by0 + by1) / 2 - th / 2 - bbox[1]), txt, font=font, fill=WHITE)

alpha = col.split()[3]
keyline = Image.new("RGBA", (W, H), (0, 0, 0, 0))
kd = ImageDraw.Draw(keyline)
kd.bitmap((0, 0), alpha.filter(ImageFilter.MaxFilter(11)), fill=(255, 255, 255, 240))

shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(shadow)
sd.bitmap((0, 0), alpha.filter(ImageFilter.MaxFilter(13)), fill=(110, 60, 15, 75))
shadow = shadow.filter(ImageFilter.GaussianBlur(11))

out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
out = Image.alpha_composite(out, shadow)
out = Image.alpha_composite(out, keyline)
out = Image.alpha_composite(out, col)
out = out.rotate(-6, resample=Image.BICUBIC, expand=True)
out.save(r"C:\Users\Administrator\AppData\Local\Doubao\User Data\Profile 3\.doubao\agent_mode\workspace\.sessions\38460853545454850\agents\m_0cwrklzs5JK\build\logo.png")
print(out.size, tw)
