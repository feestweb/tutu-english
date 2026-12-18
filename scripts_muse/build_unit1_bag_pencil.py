#!/usr/bin/env python3
import pathlib, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path.home() / "workspace" / "tutu-english"
WORK = ROOT / "work_red_apple"
GEN = pathlib.Path.home() / "workspace/video-projects/7cbe50c5-5aad-5b88-9efd-e9d7179994f7/unit1-bag-pencil-15s.mp4"
OUT = ROOT / "成片" / "兔兔_Level1单元1_书包铅笔_Bag Pencil_中英字幕_15秒双语版.mp4"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
BROWN=(74,46,18,255); ORANGE=(226,118,34,255); ZH=(110,78,44,255); WHITE=(255,252,245,255)
f_en=ImageFont.truetype(FONT,56); f_zh=ImageFont.truetype(FONT,40)
subs=[
 ("u1",[("What's ",BROWN),("this",ORANGE),("?",BROWN)],"这是什么？"),
 ("u2",[("Bag",ORANGE),("!",BROWN)],"书包！"),
 ("u3",[("Look! It's my ",BROWN),("bag",ORANGE),(".",BROWN)],"看！我的书包。"),
 ("u4",[("Pencil",ORANGE),("!",BROWN)],"铅笔！"),
 ("u5",[("It's my ",BROWN),("pencil",ORANGE),(".",BROWN)],"我的铅笔。"),
 ("u6",[("Your turn",ORANGE),("!",ORANGE)],"该你啦！"),
]
m=ImageDraw.Draw(Image.new("RGBA",(10,10)))
en_h=f_en.getbbox("Ag")[3]-f_en.getbbox("Ag")[1]; zh_h=f_zh.getbbox("国")[3]-f_zh.getbbox("国")[1]
content_h=max(en_h,zh_h); PAD_X,PAD_Y,INK=150,58,26
sub_dir=WORK/"subs_unit1"; sub_dir.mkdir(parents=True,exist_ok=True)
for name,parts,zh in subs:
    en_w=sum(m.textlength(t,font=f_en) for t,_ in parts); zh_w=m.textlength(zh,font=f_zh)
    W=int(en_w+INK+zh_w)+PAD_X*2; H=int(content_h+PAD_Y*2)
    card=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(card)
    x=PAD_X; y=PAD_Y+(content_h-en_h)/2-f_en.getbbox("Ag")[1]
    for t,c in parts:
        d.text((x,y),t,font=f_en,fill=c,stroke_width=6,stroke_fill=WHITE); x+=d.textlength(t,font=f_en)
    d.text((x+INK,PAD_Y+(content_h-zh_h)/2-f_zh.getbbox("国")[1]),zh,font=f_zh,fill=ZH,stroke_width=5,stroke_fill=WHITE)
    card.save(sub_dir/f"{name}.png"); print(name,card.size)
# speech ends 14.74s; freeze final frame +1.5s -> 16.5s total, ~1.76s follow-along pause
times=[(0.45,2.15),(2.15,4.45),(4.45,8.00),(8.00,9.90),(9.90,11.60),(11.60,14.00),(14.00,16.48)]
# u1 reused for second question
order=[1,2,3,1,4,5,6]
filters=["[0:v]scale=1920:1080:flags=lanczos,fps=30,tpad=stop_mode=clone:stop_duration=1.5,setsar=1,format=yuv420p[base]",
 "[7:v]scale=232:121:flags=lanczos,format=rgba,fade=t=in:st=0.40:d=0.40:alpha=1[lg]"]
prev="base"
for i,(idx,(a,b)) in enumerate(zip(order,times)):
    filters.append(f"[{prev}][{idx}:v]overlay=x=(W-w)/2:y=1052-h+58:enable='between(t,{a},{b})'[o{i}]")
    prev=f"o{i}"
filters.append(f"[{prev}][lg]overlay=x=67:y=49:enable='gte(t,0.40)'[vout]")
filters.append("[0:a]volume=3dB,apad[aout]")
args=["ffmpeg","-y","-v","error","-i",str(GEN)]
for name,_,_ in subs:
    args+=["-loop","1","-framerate","30","-t","16.5","-i",str(sub_dir/f"{name}.png")]
args+=["-loop","1","-framerate","30","-t","16.5","-i",str(ROOT/"scripts"/"logo.png"),
 "-filter_complex",";".join(filters),"-map","[vout]","-map","[aout]","-t","16.50",
 "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-r","30",
 "-c:a","aac","-b:a","192k","-ar","44100","-ac","2","-movflags","+faststart",str(OUT)]
p=subprocess.run(args); print("rc",p.returncode)
if OUT.exists(): print(OUT,OUT.stat().st_size,round(OUT.stat().st_size/1048576,2),"MiB")
sys.exit(p.returncode)
