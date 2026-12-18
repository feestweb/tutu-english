#!/usr/bin/env python3
"""参考对标账号封面字：卡通圆体逐字微旋转、黄橙渐变、深棕粗描边+白内描边、两侧装饰短线。"""
from PIL import Image,ImageDraw,ImageFont
import math,pathlib
FONT=str(pathlib.Path(__file__).parent.parent/"fonts"/"AlimamaFangYuanTiVF.ttf")
def _font(size):
    f=ImageFont.truetype(FONT,size)
    try: f.set_variation_by_name("Bold-Round")
    except Exception:
        try: f.set_variation_by_axes([700,100])
        except Exception: pass
    return f
def char_layer(ch,size):
    f=_font(size); pad=size//3
    lay=Image.new("RGBA",(size+pad*2,size+pad*2),(0,0,0,0)); d=ImageDraw.Draw(lay)
    xy=(pad,pad//2)
    # 立体投影层（右下偏移深棕）
    sh=(xy[0]+size//22,xy[1]+size//16)
    d.text(sh,ch,font=f,fill=(60,28,2,255),stroke_width=max(8,size//9),stroke_fill=(60,28,2,255))
    d.text(xy,ch,font=f,fill=(74,36,4,255),stroke_width=max(8,size//9),stroke_fill=(74,36,4,255))
    d.text(xy,ch,font=f,fill=(255,255,255,255),stroke_width=max(4,size//18),stroke_fill=(255,255,255,255))
    mask=Image.new("L",lay.size,0); ImageDraw.Draw(mask).text(xy,ch,font=f,fill=255)
    grad=Image.new("RGBA",lay.size)
    for yy in range(lay.height):
        t=yy/lay.height
        # 上亮黄 -> 中橙 -> 下深橙红
        if t<0.45: c=(255,int(246-60*t/0.45),int(170-130*t/0.45),255)
        else: c=(255,int(186-70*(t-0.45)/0.55),int(40-25*(t-0.45)/0.55),255)
        ImageDraw.Draw(grad).line([(0,yy),(lay.width,yy)],fill=c)
    lay.paste(grad,(0,0),mask)
    # 顶部高光
    gloss=Image.new("RGBA",lay.size,(0,0,0,0))
    for yy in range(int(lay.height*0.42)):
        a=int(110*(1-yy/(lay.height*0.42)))
        ImageDraw.Draw(gloss).line([(0,yy),(lay.width,yy)],fill=(255,255,255,a))
    lay.paste(Image.alpha_composite(lay,Image.composite(gloss,Image.new("RGBA",lay.size,(0,0,0,0)),mask)),(0,0))
    return lay.crop(lay.getbbox())
def draw_title(bg,txt,size=168,y=30):
    W=bg.width; layers=[char_layer(c,size) for c in txt]
    overlap=int(size*0.08); total=sum(l.width for l in layers)-overlap*(len(layers)-1)
    if total>W-70:
        return draw_title(bg,txt,int(size*(W-70)/total),y)
    x=(W-total)//2
    for i,l in enumerate(layers):
        ang=[-4,3,-2,4,-3,2,-4,3][i%8]; dy=[0,10,2,12,4,10,0,8][i%8]
        r=l.rotate(ang,expand=True,resample=Image.BICUBIC)
        bg.paste(r,(x,y+dy),r); x+=l.width-overlap
    d=ImageDraw.Draw(bg)
    for sx,flip in [(max(18,(W-total)//2-58),1),(min(W-18,(W+total)//2+58),-1)]:
        for k,dy in enumerate([-26,0,26]):
            d.line([(sx,y+size//2+dy),(sx+34*flip,y+size//2+dy-14)],fill=(255,190,40),width=11)
    return y+size+34
def draw_sub(bg,txt,y,size=54):
    W=bg.width; f=_font(size); d=ImageDraw.Draw(bg)
    b=d.textbbox((0,0),txt,font=f,stroke_width=6)
    d.text(((W-(b[2]-b[0]))//2-b[0],y),txt,font=f,fill=(255,255,255),stroke_width=6,stroke_fill=(74,36,4))
def badge(bg,txt="剑桥 Super Safari 同步 · Level 1"):
    W,H=bg.size; f=_font(42); d=ImageDraw.Draw(bg)
    b=d.textbbox((0,0),txt,font=f); w,h=b[2]-b[0],b[3]-b[1]; x,y=(W-w)//2,H-h-48
    d.rounded_rectangle([x-30,y-16,x+w+30,y+h+22],radius=36,fill=(92,52,20))
    d.text((x-b[0],y-b[1]),txt,font=f,fill=(255,231,160))
