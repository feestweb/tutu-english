#!/usr/bin/env python3
import pathlib, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path.home() / "workspace" / "tutu-english"
WORK = ROOT / "work_red_apple"
SRC = ROOT / "成片" / "兔兔_认识颜色_红苹果_What color Red_中英字幕.mp4"
OUT = ROOT / "成片" / "兔兔_认识颜色_红苹果_What color Red_中英字幕_剪辑返工版.mp4"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

# --- subtitle cards, same spec as scripts/sub_gen_ep1.py ---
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
en_ink = f_en.getbbox("Ag"); zh_ink = f_zh.getbbox("国")
en_h = en_ink[3] - en_ink[1]; zh_h = zh_ink[3] - zh_ink[1]
content_h = max(en_h, zh_h)
sub_dir = WORK / "subs"; sub_dir.mkdir(parents=True, exist_ok=True)
for name, parts, zh in subs:
    en_w = sum(m.textlength(t, font=f_en) for t, _ in parts)
    zh_w = m.textlength(zh, font=f_zh)
    cw = int(en_w + INK + zh_w)
    W = cw + PAD_X * 2; H = int(content_h + PAD_Y * 2)
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    x = PAD_X; y = PAD_Y + (content_h - en_h) / 2 - en_ink[1]
    for t, c in parts:
        d.text((x, y), t, font=f_en, fill=c, stroke_width=6, stroke_fill=WHITE_S)
        x += d.textlength(t, font=f_en)
    d.text((x + INK, PAD_Y + (content_h - zh_h) / 2 - zh_ink[1]), zh,
           font=f_zh, fill=ZH, stroke_width=5, stroke_fill=WHITE_S)
    card.save(sub_dir / f"{name}.png")
    print(name, card.size)

# --- segments: (src_start, src_end, crop_w, crop_h, crop_x, crop_y, sharpen) ---
# Wide crop 1653x930 from x=0 removes burned subtitles, keeps characters.
# Close crop 1653x930 from x=267 removes burned subtitles+logo in close-up part.
# Apple crops come from the 8.2-10.3s close-up footage, below both mouths.
segments = [
    (0.00, 0.80, 1653, 930, 0,   0,   False),  # establishing wide
    (8.35, 9.85, 640, 360, 480, 570, True),   # What color? apple+hands, no mouths
    (2.30, 4.20, 1653, 930, 0,   0,   False),  # pause, medium wide reaction
    (9.35, 10.00, 560, 315, 540, 600, True),   # Red! tighter apple, no mouths
    (4.85, 6.00, 1653, 930, 0,   0,   False),  # pause reaction
    (8.20, 9.90, 680, 383, 430, 565, True),   # Red apple! apple+hands, no mouths
    (7.70, 10.00, 1653, 930, 267, 0,  False),  # dog sniffing close-up, no speech
    (8.80, 9.90, 640, 360, 480, 570, True),   # Your turn! apple cover, no mouths
]
# final freeze handled separately: frame at 11.60s, slow zoom, 3.00s

n = len(segments) + 1
filters = [f"[0:v]split={n}" + "".join(f"[v{i}]" for i in range(n))]
labels = []
for i, (ss, se, cw, ch, cx, cy, sharp) in enumerate(segments):
    f = (f"[v{i}]trim=start={ss}:end={se},setpts=PTS-STARTPTS,"
         f"crop={cw}:{ch}:{cx}:{cy},scale=1920:1080:flags=lanczos")
    if sharp:
        f += ",unsharp=5:5:0.55:5:5:0.0"
    f += f",fps=30,setsar=1,format=yuv420p[seg{i}]"
    filters.append(f); labels.append(f"[seg{i}]")
# freeze segment
filters.append(
    f"[v{n-1}]trim=start=12.60:end=12.633,setpts=PTS-STARTPTS,"
    f"crop=1653:930:267:0,scale=1920:1080:flags=lanczos,"
    f"zoompan=z='1+0.055*on/89':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=90:s=1920x1080:fps=30,"
    f"setsar=1,format=yuv420p[seg{n-1}]")
labels.append(f"[seg{n-1}]")
filters.append("".join(labels) + f"concat=n={n}:v=1:a=0[base]")
# logo: match scaled burned-in logo position/size in wide crop
filters.append("[5:v]scale=232:121:flags=lanczos,format=rgba,"
               "fade=t=in:st=0.40:d=0.40:alpha=1[lg]")
filters.append("[base][1:v]overlay=x=(W-w)/2:y=1052-h+58:enable='between(t,0.60,4.00)'[o1]")
filters.append("[o1][2:v]overlay=x=(W-w)/2:y=1052-h+58:enable='between(t,4.05,5.85)'[o2]")
filters.append("[o2][3:v]overlay=x=(W-w)/2:y=1052-h+58:enable='between(t,5.90,8.90)'[o3]")
filters.append("[o3][4:v]overlay=x=(W-w)/2:y=1052-h+58:enable='between(t,9.60,14.08)'[o4]")
filters.append("[o4][lg]overlay=x=67:y=49:enable='gte(t,0.40)'[vout]")
filters.append("[0:a]atrim=start=0:end=14.10,asetpts=PTS-STARTPTS[aout]")

args = ["ffmpeg", "-y", "-v", "error", "-stats",
        "-i", str(SRC),
        "-loop", "1", "-framerate", "30", "-t", "14.1", "-i", str(sub_dir / "s1.png"),
        "-loop", "1", "-framerate", "30", "-t", "14.1", "-i", str(sub_dir / "s2.png"),
        "-loop", "1", "-framerate", "30", "-t", "14.1", "-i", str(sub_dir / "s3.png"),
        "-loop", "1", "-framerate", "30", "-t", "14.1", "-i", str(sub_dir / "s4.png"),
        "-loop", "1", "-framerate", "30", "-t", "14.1", "-i", str(ROOT / "scripts" / "logo.png"),
        "-filter_complex", ";".join(filters),
        "-map", "[vout]", "-map", "[aout]",
        "-t", "14.10",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "-movflags", "+faststart", str(OUT)]
print(" ".join(args[:6]), "... ->", OUT)
p = subprocess.run(args)
print("rc", p.returncode)
if OUT.exists():
    print("size_bytes", OUT.stat().st_size, "MiB", round(OUT.stat().st_size / 1048576, 2))
sys.exit(p.returncode)
