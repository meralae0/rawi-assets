import sys,os,random
sys.path.insert(0,'/home/claude/t24')
import gfx as G
from PIL import Image,ImageDraw,ImageFilter,ImageOps
W,H=1920,1080
INK=(35,28,22);RED=(178,24,24);PAPER=(226,212,184);GOLD=(160,110,20)
random.seed(4)
def paper():
    im=Image.new('RGB',(W,H),PAPER)
    n=Image.effect_noise((W,H),28).convert('L');im=Image.blend(im,Image.merge('RGB',(n,n,n)),0.10)
    v=Image.new('L',(W,H),0);d=ImageDraw.Draw(v);d.ellipse([-300,-250,W+300,H+250],fill=255);v=v.filter(ImageFilter.GaussianBlur(220))
    im=Image.composite(im,Image.new('RGB',(W,H),(120,100,72)),v)
    d=ImageDraw.Draw(im)
    for y in range(140,H,64): d.line([(120,y),(W-120,y)],fill=(205,190,160),width=1)
    return im
G.bg=paper
def L(): return G.layer()
def t(Ly,xy,s,size,fill=INK,anchor='mm',b=True,ar=None):
    if ar is None: ar=any('؀'<=c<='ۿ' for c in s)
    G.txt(Ly,xy,s,size,fill,anchor=anchor,b=b,ar=ar,shadow=False)
def stamp(s,size=130,rot=-12,color=RED):
    f=G.font(size);tmp=Image.new('RGBA',(W,H));d=ImageDraw.Draw(tmp)
    ar=any('؀'<=c<='ۿ' for c in s);kw=dict(direction='rtl',language='ar') if ar else {}
    bb=d.textbbox((0,0),s,font=f,**kw);w,h=bb[2]-bb[0],bb[3]-bb[1]
    box=Image.new('RGBA',(w+80,h+80));db=ImageDraw.Draw(box)
    db.rectangle([6,6,w+74,h+74],outline=color+(230,),width=10);db.text((40-bb[0],40-bb[1]),s,font=f,fill=color+(230,),**kw)
    box=box.rotate(rot,expand=True,resample=Image.BICUBIC);return box
def save(gid,base,layers):
    o=f'/home/claude/t25/gfx/{gid}';os.makedirs(o,exist_ok=True);base.save(f'{o}/bg.png')
    for i,l in enumerate(layers): l.save(f'{o}/l{i}.png')
def card(Ly,rect,title,body=None,fill=(240,230,205,255)):
    d=ImageDraw.Draw(Ly);x0,y0,x1,y1=rect
    d.rectangle([x0+8,y0+10,x1+8,y1+10],fill=(0,0,0,60));d.rectangle(rect,fill=fill,outline=INK+(255,),width=3)
    t(Ly,((x0+x1)/2,y0+(y1-y0)*(0.38 if body else 0.5)),title,64)
    if body: t(Ly,((x0+x1)/2,y0+(y1-y0)*0.72),body,40,(90,70,50),b=False)
def bigdate(gid,top,big,sub=None,stampword=None):
    b=paper();l0=L();t(l0,(W/2,250),top,56,(90,70,50),b=False);l1=L();t(l1,(W/2,500),big,180,INK)
    ls=[l0,l1]
    if sub: l2=L();t(l2,(W/2,700),sub,56,INK,b=False);ls.append(l2)
    if stampword: l3=L();s=stamp(stampword);l3.alpha_composite(s,(W-560,H-430));ls.append(l3)
    save(gid,b,ls)
def photo(Ly,path,cx,cy,maxw,maxh,rot=0):
    im=Image.open(path).convert('RGB');im.thumbnail((maxw,maxh));im=ImageOps.expand(im,18,fill=(245,240,228))
    sh=Image.new('RGBA',(im.width+20,im.height+20),(0,0,0,0));ImageDraw.Draw(sh).rectangle([12,14,im.width+12,im.height+14],fill=(0,0,0,90))
    c=Image.new('RGBA',sh.size);c.alpha_composite(sh);c.alpha_composite(im.convert('RGBA'),(0,0));c=c.rotate(rot,expand=True,resample=Image.BICUBIC)
    Ly.alpha_composite(c,(int(cx-c.width/2),int(cy-c.height/2)))
if __name__=='__main__':
    I='/home/claude/t25/img/'
    # hook bill with plate
    b=paper();l0=L();photo(l0,I+'c24.jpg',W/2,H/2-20,1500,700,rot=-3)
    l1=L();d=ImageDraw.Draw(l1);f=G.font(110,False);d.text((W/2+120,H/2+150),'4U-13-41',font=f,fill=(70,70,80,235),anchor='mm')
    l2=L();d=ImageDraw.Draw(l2);d.ellipse([W/2-170,H/2+70,W/2+420,H/2+235],outline=RED+(255,),width=9)
    save('bill',b,[l0,l1,l2])
    b=paper();l0=L();s=stamp('«جريمةُ القرن»',150,-8);l0.alpha_composite(s,(int(W/2-s.width/2),int(H/2-s.height/2)));save('crime',b,[l0])
    b=paper();l0=L();t(l0,(W/2,330),'سؤالان',60,(90,70,50),b=False);l1=L();t(l1,(W/2,520),'كيف قادت ورقةٌ نقديّة إلى المتّهم؟',78);l2=L();t(l2,(W/2,700),'هل كانَ وحدَه؟',110,RED);save('q2',b,[l0,l1,l2])
    bigdate('d1927','1927','نيويورك - باريس','بلا توقّف · وحدَه')
    bigdate('d1932','الأوّل من مارس 1932','22:00','هُوبْوِيل · نيوجيرسي')
    b=paper();l0=L();photo(l0,I+'c5.jpg',W/2-380,H/2,700,820,rot=2);l1=L();t(l1,(W/2+420,H/2-60),'50.000 $',150,RED,ar=False);l2=L();t(l2,(W/2+420,H/2+120),'فدية',70);save('ransom',b,[l0,l1,l2])
    b=paper();l0=L();t(l0,(W/2,380),'50.000 $',150,INK,ar=False);l1=L();d=ImageDraw.Draw(l1);d.line([(W/2-330,380),(W/2+330,380)],fill=RED+(255,),width=14);l2=L();t(l2,(W/2,640),'70.000 $',190,RED,ar=False);save('ransom70',b,[l0,l1,l2])
    b=paper();l0=L();photo(l0,I+'c25.jpg',W/2,420,1300,520,rot=-2);l1=L();t(l1,(W/2,830),'40.000 $ من الفدية… شهاداتُ ذهب',72);l2=L();s=stamp('أرقامٌ مسجّلة',80,-10);l2.alpha_composite(s,(W-620,60));save('gold40',b,[l0,l1,l2])
    b=paper();ls=[]
    for k,(x,y,lab) in enumerate([(560,560,'آل كابوني'),(1360,560,'غاستون مينز')]):
        l=L();card(l,[x-330,y-170,x+330,y+170],lab,'خيطٌ كاذب');ls.append(l)
    l=L();s=stamp('بلا نتيجة',110,-10);l.alpha_composite(s,(int(W/2-s.width/2),760));ls.append(l);save('false',b,ls)
    b=paper();l0=L();t(l0,(W/2,200),'منذ ليلة الاختطاف',56,(90,70,50),b=False);l1=L();t(l1,(W/2,470),'30',300,RED,ar=False);l2=L();t(l2,(W/2,700),'شهرًا بلا متّهم',90);save('months',b,[l0,l1,l2])
    bigdate('d1933','قرار حكومي','1933','إعادةُ الذّهب وشهاداتِ الذّهب إلى البنوك')
    # pins board
    b=paper();base=L();d=ImageDraw.Draw(base)
    for (x0,y0,x1,y1,lab) in [(300,180,900,560,'هارلم'),(1000,180,1620,560,'يوركفيل'),(650,620,1270,960,'برونكس')]:
        d.rectangle([x0,y0,x1,y1],outline=INK+(255,),width=4);t(base,((x0+x1)/2,y0+50),lab,58)
    ls=[base];random.seed(2)
    pts=[(random.randint(340,860),random.randint(260,530)) for _ in range(5)]+[(random.randint(1040,1580),random.randint(260,530)) for _ in range(6)]+[(random.randint(700,1220),random.randint(700,930)) for _ in range(2)]
    for g in range(4):
        l=L();d=ImageDraw.Draw(l)
        for (x,y) in pts[g*4:g*4+4]: d.ellipse([x-16,y-16,x+16,y+16],fill=RED+(255,),outline=(60,0,0,255),width=3);d.line([(x,y+16),(x,y+40)],fill=(60,60,60,255),width=5)
        ls.append(l)
    save('pins',b,ls)
    bigdate('d1934','15 شتنبر 1934','5 غالونات','شهادةُ ذهبٍ من فئةِ 10 دولارات')
    b=paper();l0=L();photo(l0,I+'c20.png',560,H/2,700,860,rot=-2);l1=L();card(l1,[1050,300,1720,520],'برونو ريتشارد هاوبتمان','نجّار · برونكس');l2=L();s=stamp('مشتبه به',100,-8);l2.alpha_composite(s,(1150,620));save('suspect',b,[l0,l1,l2])
    b=paper();l0=L();photo(l0,I+'c10.jpg',600,H/2,800,820,rot=2);l1=L();t(l1,(1380,430),'+13.000 $',150,RED,ar=False);l2=L();t(l2,(1380,620),'في المرآب',80);save('garage',b,[l0,l1,l2])
    b=paper();ls=[]
    for k,(x,lab) in enumerate([(1500,'المال'),(960,'الخطّ'),(420,'الخشب')]):
        l=L();card(l,[x-240,330,x+240,750],lab);ls.append(l)
    l=L();t(l,(W/2,180),'أدلّةٌ غيرُ مباشرة',70,RED);ls.insert(0,l);save('evidence',b,ls)
    bigdate('d1935','الثّالث من يناير 1935','فليمنغتون','محاكمةٌ تستمرُّ 5 أسابيع')
    b=paper();l0=L();t(l0,(W/2,300),'13 فبراير 1935',70,(90,70,50),b=False);l1=L();s=stamp('مذنب',260,-10);l1.alpha_composite(s,(int(W/2-s.width/2),400));save('guilty',b,[l0,l1])
    b=paper();l0=L();t(l0,(W/2,330),'قانون',70,(90,70,50),b=False);l1=L();t(l1,(W/2,520),'«لِينْدْبِرْغ»',170,INK);l2=L();t(l2,(W/2,740),'الاختطافُ عبرَ الولايات… جريمةٌ فدراليّة',62,RED);save('law',b,[l0,l1,l2])
    b=paper();l0=L();t(l0,(W/2,420),'30.000 $',220,RED,ar=False);l1=L();t(l1,(W/2,660),'قرابةُ هذا المبلغ… لم يُعثَر عليه أبدًا',70);save('missing',b,[l0,l1])
    b=paper();l0=L();t(l0,(W/2,H/2-40),'هل كانَ وحدَه؟',170,RED);save('endq',b,[l0])
    print('ok')
