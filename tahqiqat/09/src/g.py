import os,random
from PIL import Image,ImageDraw,ImageFilter,ImageOps,ImageFont
W,H=1920,1080
INK=(35,28,22);RED=(178,24,24);PAPER=(226,212,184);SEP=(90,70,50);BLUE=(30,60,140)
F='/home/claude/t26/fonts/'
def font(s,b=True,ty=False): return ImageFont.truetype(F+('SpecialElite.ttf' if ty else ('Tajawal-ExtraBold.ttf' if b else 'Tajawal-Medium.ttf')),s)
random.seed(7)
_P=None
def paper():
    global _P
    if _P is None:
        im=Image.new('RGB',(W,H),PAPER)
        n=Image.effect_noise((W,H),28).convert('L');im=Image.blend(im,Image.merge('RGB',(n,n,n)),0.10)
        v=Image.new('L',(W,H),0);d=ImageDraw.Draw(v);d.ellipse([-300,-250,W+300,H+250],fill=255);v=v.filter(ImageFilter.GaussianBlur(220))
        im=Image.composite(im,Image.new('RGB',(W,H),(120,100,72)),v)
        d=ImageDraw.Draw(im)
        for y in range(140,H,64): d.line([(120,y),(W-120,y)],fill=(205,190,160),width=1)
        _P=im
    return _P.copy()
def L(): return Image.new('RGBA',(W,H),(0,0,0,0))
def isar(s): return any('؀'<=c<='ۿ' for c in s)
def t(Ly,xy,s,size,fill=INK,anchor='mm',b=True,ty=False):
    d=ImageDraw.Draw(Ly);kw=dict(direction='rtl',language='ar') if isar(s) else {}
    d.text(xy,s,font=font(size,b,ty),fill=fill+(255,) if len(fill)==3 else fill,anchor=anchor,**kw)
def stamp(s,size=130,rot=-12,color=RED):
    f=font(size);tmp=Image.new('RGBA',(10,10));d=ImageDraw.Draw(tmp)
    kw=dict(direction='rtl',language='ar') if isar(s) else {}
    bb=d.textbbox((0,0),s,font=f,**kw);w,h=bb[2]-bb[0],bb[3]-bb[1]
    box=Image.new('RGBA',(w+80,h+80));db=ImageDraw.Draw(box)
    db.rectangle([6,6,w+74,h+74],outline=color+(230,),width=10);db.text((40-bb[0],40-bb[1]),s,font=f,fill=color+(230,),**kw)
    return box.rotate(rot,expand=True,resample=Image.BICUBIC)
def put(Ly,im,cx,cy): Ly.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
def photo(Ly,path,cx,cy,maxw,maxh,rot=0,pin=True):
    im=Image.open(path).convert('RGB')
    r=min(maxw/im.width,maxh/im.height);im=im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
    im=ImageOps.expand(im,18,fill=(245,240,228))
    c=Image.new('RGBA',(im.width+24,im.height+24));ImageDraw.Draw(c).rectangle([14,16,im.width+14,im.height+16],fill=(0,0,0,90))
    c.alpha_composite(im.convert('RGBA'),(0,0))
    if pin: d=ImageDraw.Draw(c);x=im.width//2;d.ellipse([x-16,4,x+16,36],fill=RED+(255,),outline=(70,0,0,255),width=3)
    c=c.rotate(rot,expand=True,resample=Image.BICUBIC);put(Ly,c,cx,cy);return c.size
def card(Ly,rect,title,body=None,fill=(240,230,205,255),tc=INK):
    d=ImageDraw.Draw(Ly);x0,y0,x1,y1=rect
    d.rectangle([x0+8,y0+10,x1+8,y1+10],fill=(0,0,0,60));d.rectangle(rect,fill=fill,outline=INK+(255,),width=3)
    t(Ly,((x0+x1)/2,y0+(y1-y0)*(0.36 if body else 0.5)),title,60,tc)
    if body: t(Ly,((x0+x1)/2,y0+(y1-y0)*0.72),body,38,SEP,b=False)
def circle(Ly,box,w=9):
    d=ImageDraw.Draw(Ly);x0,y0,x1,y1=box
    pts=[];import math
    for k in range(0,380,6):
        a=math.radians(k);jit=random.uniform(-4,4)
        pts.append(((x0+x1)/2+((x1-x0)/2+jit)*math.cos(a),(y0+y1)/2+((y1-y0)/2+jit)*math.sin(a)))
    d.line(pts,fill=RED+(255,),width=w,joint='curve')
def string(Ly,a,b,w=5): ImageDraw.Draw(Ly).line([a,b],fill=RED+(230,),width=w)
def save(gid,base,layers):
    o=f'/home/claude/t26/gfx/{gid}';os.makedirs(o,exist_ok=True)
    for x in os.listdir(o): os.remove(f'{o}/{x}')
    base.save(f'{o}/bg.png')
    for i,l in enumerate(layers): l.save(f'{o}/l{i}.png')
def preview(gid):
    o=f'/home/claude/t26/gfx/{gid}';im=Image.open(f'{o}/bg.png').convert('RGBA')
    for f in sorted(x for x in os.listdir(o) if x.startswith('l')): im.alpha_composite(Image.open(f'{o}/{f}'))
    return im.convert('RGB')
