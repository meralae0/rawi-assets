import sys;sys.path.insert(0,'/home/claude/t24');import gfx
from PIL import Image,ImageDraw,ImageEnhance
def make(src,lines,out,size=(1280,720),tag='ترند',side='left',top=60,fs=None):
    W,H=size;im=Image.open(src).convert('RGB')
    r=max(W/im.width,H/im.height);im=im.resize((int(im.width*r)+1,int(im.height*r)+1));x=(im.width-W)//2;y=(im.height-H)//2;im=im.crop((x,y,x+W,y+H))
    im=ImageEnhance.Contrast(im).enhance(1.15);im=ImageEnhance.Color(im).enhance(1.15)
    L=Image.new('RGBA',(W,H));d=ImageDraw.Draw(L)
    for k in range(W//2): d.line([(k if side=='left' else W-k,0),(k if side=='left' else W-k,H)],fill=(0,0,0,int(150*(1-k/(W/2)))))
    im=im.convert('RGBA');im.alpha_composite(L);L=Image.new('RGBA',(W,H));d=ImageDraw.Draw(L)
    fs=fs or int(H*0.15);yy=top+int(H*0.1)
    cols=[((255,255,255),(10,10,10)),((242,183,5),(10,10,10)),((255,255,255),(10,10,10))]
    for i,t in enumerate(lines):
        f=gfx.font(fs);bb=d.textbbox((0,0),t,font=f,direction='rtl',language='ar');w=bb[2]-bb[0];h=bb[3]-bb[1]
        bgc,fg=cols[i%3];x0=40 if side=='left' else W-40-w-50
        d.rectangle([x0,yy,x0+w+50,yy+h+40],fill=bgc+(255,))
        d.text((x0+25-bb[0],yy+20-bb[1]),t,font=f,fill=fg,direction='rtl',language='ar');yy+=h+58
    gfx.pill(L,W-90 if side=='left' else 90,50,tag,int(H*0.05),(255,255,255),gfx.RED)
    im.alpha_composite(L);im.convert('RGB').save(out,quality=92)
make('fr/tA.png',['محاربون','صامتون','في الرباط'],'thumb_A.jpg')
make('fr/tB.png',['ماذا يُحضَّر','للمغرب','حتى 2036؟'],'thumb_B.jpg')
make('fr/tC.png',['من 1777','إلى 2036'],'cover_s1.jpg',size=(1080,1920),top=150,fs=150)
make('fr/tB.png',['أكبر مناورة','في إفريقيا'],'cover_s2.jpg',size=(1080,1920),top=150,fs=150)
