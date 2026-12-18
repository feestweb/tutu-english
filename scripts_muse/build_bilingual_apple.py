#!/usr/bin/env python3
import pathlib, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path.home() / "workspace" / "tutu-english"
WORK = ROOT / "work_red_apple"
GEN = pathlib.Path.home() / "workspace/video-projects/e2e37f59-d266-5622-a78a-865d9130816b/apple-bilingual-10s.mp4"
OUT = ROOT / "成片" / "兔兔_指认物品_苹果_What's this Apple_中英字幕_10秒双语版.mp4"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
BROWN=(74,46,18,255); ORANGE=(226,118,34,255); ZH=(110,78,44,255); WHITE=(255,252,245,255)
f_en=ImageFont.truetype(FONT,56); f_zh=ImageFont.truetype(FONT,40)
subs=[
 ("b1",[("What's ",BROWN),("this",ORANGE),("?",BROWN)],"这是什么？"),
 ("b2",[("Apple",ORANGE),("!",BROWN)],"苹果！"),
 ("b3",[("An ",BROWN),("apple",ORANGE),("!",BROWN)],"一个苹果！"),
 ("b4",[("Your turn",ORANGE),("!",ORANGE)],"该你啦！"),
]
m=ImageDraw.Draw(Image.new("RGBA",(10,10)))
en_h=f_en.getbbox("Ag")[3]-f_en.getbbox("Ag")[1]; zh_h=f_zh.getbbox("国")[3]-f_zh.getbbox("国")[1]
content_h=max(en_h,zh_h); PAD_X,PAD_Y,INK=150,58,26
sub_dir=WORK/"subs_bilingual"; sub_dir.mkdir(parents=True,exist_ok=True)
for name,parts,zh in subs:
    en_w=sum(m.textlength(t,font=f_en) for t,_ in parts); zh_w=m.textlength(zh,font=f_zh)
    W=int(en_w+INK+zh_w)+PAD_X*2; H=int(content_h+PAD_Y*2)
    card=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(card)
    x=PAD_X; y=PAD_Y+(content_h-en_h)/2-f_en.getbbox("Ag")[1]
    for t,c in parts:
        d.text((x,y),t,font=f_en,fill=c,stroke_width=6,stroke_fill=WHITE); x+=d.textlength(t,font=f_en)
    d.text((x+INK,PAD_Y+(content_h-zh_h)/2-f_zh.getbbox("国")[1]),zh,font=f_zh,fill=ZH,stroke_width=5,stroke_fill=WHITE)
    card.save(sub_dir/f"{name}.png"); print(name,card.size)
# speech ran late, ending pause only ~0.5s: clone-freeze final frame +1s -> 11s total, ~1.5s follow-along pause
filters=[
 "[0:v]scale=1920:1080:flags=lanczos,fps=30,tpad=stop_mode=clone:stop_duration=1,setsar=1,format=yuv420p[base]",
 "[5:v]scale=232:121:flags=lanczos,format=rgba,fade=t=in:st=0.40:d=0.40:alpha=1[lg]",
 "[base][1:v]overlay=x=(W-w)/2:y=1052-h+58:enable='between(t,0.45,2.55)'[o1]",
 "[o1][2:v]overlay=x=(W-w)/2:y=1052-h+58:enable='between(t,2.55,4.70)'[o2]",
 "[o2][3:v]overlay=x=(W-w)/2:y=1052-h+58:enable='between(t,4.70,7.60)'[o3]",
 "[o3][4:v]overlay=x=(W-w)/2:y=1052-h+58:enable='between(t,7.60,10.98)'[o4]",
 "[o4][lg]overlay=x=67:y=49:enable='gte(t,0.40)'[vout]",
 "[0:a]volume=3dB,apad[aout]",
]
args=["ffmpeg","-y","-v","error","-i",str(GEN),
 "-loop","1","-framerate","30","-t","11","-i",str(sub_dir/"b1.png"),
 "-loop","1","-framerate","30","-t","11","-i",str(sub_dir/"b2.png"),
 "-loop","1","-framerate","30","-t","11","-i",str(sub_dir/"b3.png"),
 "-loop","1","-framerate","30","-t","11","-i",str(sub_dir/"b4.png"),
 "-loop","1","-framerate","30","-t","11","-i",str(ROOT/"scripts"/"logo.png"),
 "-filter_complex",";".join(filters),"-map","[vout]","-map","[aout]","-t","11.00",
 "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-r","30",
 "-c:a","aac","-b:a","192k","-ar","44100","-ac","2","-movflags","+faststart",str(OUT)]
p=subprocess.run(args); print("rc",p.returncode)
if OUT.exists(): print(OUT,OUT.stat().st_size,round(OUT.stat().st_size/1048576,2),"MiB")
sys.exit(p.returncode)
