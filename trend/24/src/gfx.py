import os,sys,math,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,'/home/claude/t24/geo')
import topo
W,H=1920,1080
F8='/home/claude/t24/fonts/TJ800.ttf';F7='/home/claude/t24/fonts/TJ700.ttf'
GOLD=(242,183,5);RED=(214,40,40);WHITE=(245,245,245);GREY=(150,160,175);NAVY=(10,16,30)
def font(s,b=True): return ImageFont.truetype(F8 if b else F7,s)
def bg():
    im=Image.new('RGB',(W,H),NAVY);d=ImageDraw.Draw(im)
    for x in range(0,W,80): d.line([(x,0),(x,H)],fill=(18,28,48),width=1)
    for y in range(0,H,80): d.line([(0,y),(W,y)],fill=(18,28,48),width=1)
    v=Image.new('L',(W,H),0);dv=ImageDraw.Draw(v);dv.ellipse([-400,-300,W+400,H+300],fill=255)
    v=v.filter(ImageFilter.GaussianBlur(200))
    dark=Image.new('RGB',(W,H),(3,6,12))
    return Image.composite(im,dark,v)
def layer(): return Image.new('RGBA',(W,H),(0,0,0,0))
def txt(L,xy,s,size,fill=WHITE,anchor='mm',b=True,ar=True,shadow=True):
    d=ImageDraw.Draw(L);f=font(size,b)
    kw=dict(direction='rtl',language='ar') if ar else {}
    if shadow: d.text((xy[0]+3,xy[1]+4),s,font=f,fill=(0,0,0,170),anchor=anchor,**kw)
    d.text(xy,s,font=f,fill=fill,anchor=anchor,**kw)
def box(L,rect,fill,r=18,outline=None,w=0):
    ImageDraw.Draw(L).rounded_rectangle(rect,r,fill=fill,outline=outline,width=w)
def pill(L,cx,cy,s,size,fg,bgc,pad=28):
    f=font(size);d=ImageDraw.Draw(L)
    bb=d.textbbox((0,0),s,font=f,direction='rtl',language='ar') if any('؀'<=c<='ۿ' for c in s) else d.textbbox((0,0),s,font=f)
    w=bb[2]-bb[0];h=size*1.25
    box(L,[cx-w/2-pad,cy-h/2-6,cx+w/2+pad,cy+h/2+6],bgc,r=12)
    txt(L,(cx,cy),s,size,fg,ar=any('؀'<=c<='ۿ' for c in s),shadow=False)
# ---------- maps
ARCS,GEO=topo.load('/home/claude/t24/geo/package/countries-50m.json')
MA={'504','732'}
def proj(ext):
    lo0,lo1,la0,la1=ext;k=min(W*0.9/(lo1-lo0),H*0.9/(la1-la0))
    ox=W/2-(lo0+lo1)/2*k;oy=H/2+(la0+la1)/2*k
    return lambda lo,la:(ox+lo*k,oy-la*k)
def draw_map(ext,hl={},markers=[],labels=True):
    p=proj(ext);base=bg();L=layer();d=ImageDraw.Draw(L)
    shared=set()
    a1=set(i for rings in GEO['504'][1] for r in rings for i in r[1]);a2=set(i for rings in GEO['732'][1] for r in rings for i in r[1])
    shared=a1&a2
    for cid,(nm,polys) in GEO.items():
        col=hl.get(cid,(30,44,70,255))
        if cid in MA and 'MA' in hl: col=hl['MA']
        for rings in polys:
            for k,(pts,ids) in enumerate(rings):
                xy=[p(*q) for q in pts]
                if len(xy)>2: d.polygon(xy,fill=col if k==0 else (10,16,30,255))
    # strokes, skipping MA/WS shared arcs
    for cid,(nm,polys) in GEO.items():
        for rings in polys:
            for pts,ids in rings:
                for i in ids:
                    if cid in MA and i in shared: continue
                    xy=[p(*q) for q in ARCS[i]]
                    if len(xy)>1: d.line(xy,fill=(90,110,140,255),width=1)
    base=base.convert('RGBA');base.alpha_composite(L)
    M=[]
    for (lo,la,name,col) in markers:
        m=layer();x,y=p(lo,la);dm=ImageDraw.Draw(m)
        dm.ellipse([x-22,y-22,x+22,y+22],outline=col+(255,),width=5);dm.ellipse([x-9,y-9,x+9,y+9],fill=col+(255,))
        if labels and name: pill(m,x,y-58,name,40,NAVY,col)
        M.append(m)
    return base.convert('RGB'),M
def save(gid,base,layers):
    o=f'/home/claude/t24/gfx/{gid}';os.makedirs(o,exist_ok=True)
    base.save(f'{o}/bg.png')
    for i,l in enumerate(layers): l.save(f'{o}/l{i}.png')
def items(gid,title,rows,accent=GOLD,sub=None):
    """rows: list of (big,small) shown sequentially"""
    base=bg();L0=layer();txt(L0,(W/2,150),title,64,accent)
    if sub: txt(L0,(W/2,225),sub,38,GREY,b=False)
    ls=[L0];n=len(rows);top=330 if sub else 300;h=(H-top-90)/n
    for k,(big,small) in enumerate(rows):
        L=layer();y=top+h*k+h/2
        box(L,[260,y-h/2+14,W-260,y+h/2-14],(20,32,56,235),outline=accent+(255,),w=3)
        ar=any('؀'<=c<='ۿ' for c in big)
        if small:
            txt(L,(W-330,y),big,min(62,int(h*0.42)),accent,anchor='rm',ar=ar)
            txt(L,(330,y),small,min(46,int(h*0.32)),WHITE,anchor='lm',b=False)
        else:
            txt(L,(W/2,y),big,min(60,int(h*0.42)),WHITE,ar=ar)
        ls.append(L)
    save(gid,base,ls)
def big(gid,num,line1,line2=None,accent=GOLD):
    base=bg();L0=layer();txt(L0,(W/2,H/2-90),num,230,accent,ar=any('؀'<=c<='ۿ' for c in num))
    L1=layer();txt(L1,(W/2,H/2+110),line1,64,WHITE)
    ls=[L0,L1]
    if line2:
        L2=layer();txt(L2,(W/2,H/2+200),line2,46,GREY,b=False);ls.append(L2)
    save(gid,base,ls)
if __name__=='__main__':
    # title
    base=bg();L0=layer();txt(L0,(W/2,H/2-60),'SILENT WARRIOR 2026',120,GOLD,ar=False)
    L1=layer();txt(L1,(W/2,H/2+90),'«المحارب الصامت»',90,WHITE)
    L2=layer();pill(L2,W/2,H/2+210,'الرباط · 7 - 11 دجنبر 2026',44,NAVY,GOLD)
    save('title',base,[L0,L1,L2])
    items('questions','3 أسئلة',[('لماذا الرباط؟',None),('كيف تنظر الجزائر إلى ما يجري؟',None),('ماذا يُحضَّر للمغرب حتى 2036؟',None)])
    # editions map
    b,M=draw_map((-20,45,-8,52),{'MA':(120,92,10,255)},[(11.1,47.5,'غارمش 2023',GREY),(10.18,36.8,'تونس 2024',WHITE),(36.82,-1.29,'نيروبي 2025',WHITE),(-6.84,34.02,'الرباط 2026',GOLD)])
    save('editions',b,M)
    big('dates','7 - 11','دجنبر 2026 · فندق «فور سيزنز» بالرباط')
    items('invite','الدعوة',[('+44','دولة إفريقية'),('+21','دولة شريكة من خارج القارة')])
    items('notex','ما هو Silent Warrior؟',[('ليس مناورة عسكرية',None),('ليس معرض أسلحة تقليديًّا',None),('بل منتدى استراتيجي',None)])
    items('program','البرنامج',[('5','جلسات'),('نقاشات','حسب المناطق'),('يوم كامل','لشركات الصناعات الدفاعية')])
    items('threats','على الطاولة',[('الجماعات المتطرفة العنيفة',None),('شبكات الجريمة العابرة للحدود',None),('التهريب',None)],accent=RED)
    items('tech','بحسب تقارير صحفية',[('الذكاء الاصطناعي',None),('المسيّرات · الروبوتات',None),('الهياكل الخارجية · الرؤية الليلية',None)])
    base=bg();L0=layer();txt(L0,(W/2,330),'شعار الدورة',48,GREY,b=False);L1=layer();txt(L1,(W/2,500),'«تشكيلُ مستقبلِ إفريقيا…',80,WHITE);L2=layer();txt(L2,(W/2,640),'شركاءُ من أجلِ غدٍ آمن»',80,GOLD);save('slogan',base,[L0,L1,L2])
    big('y1777','1777','المغرب أول دولة تعترف بالولايات المتحدة')
    big('y1786','1786','معاهدة سلام وصداقة')
    big('y2004','2004','«حليف رئيسي من خارج حلف الناتو»')
    # roadmap bar
    base=bg();L0=layer();txt(L0,(W/2,200),'خارطة طريق للتعاون الدفاعي',70,GOLD);txt(L0,(W/2,290),'15 أبريل 2026 · واشنطن',44,GREY,b=False)
    L1=layer();d=ImageDraw.Draw(L1);d.rounded_rectangle([260,520,W-260,580],20,fill=(30,44,70,255))
    L2=layer();d=ImageDraw.Draw(L2);d.rounded_rectangle([260,520,W-260,580],20,fill=GOLD+(255,))
    for k in range(11):
        x=W-260-(W-520)*k/10;d.line([(x,505),(x,595)],fill=WHITE+(255,),width=3)
    txt(L2,(W-260,660),'2026',60,WHITE,ar=False);txt(L2,(260,660),'2036',60,WHITE,ar=False);txt(L2,(W/2,760),'10 سنوات',64,GOLD)
    save('roadmap',base,[L0,L1,L2])
    base=bg();L0=layer();txt(L0,(W/2,250),'خارطة الطريق السابقة',56,GREY,b=False);txt(L0,(W/2,400),'2030',150,GREY,ar=False)
    L1=layer();d=ImageDraw.Draw(L1);d.line([(620,400),(1300,400)],fill=RED+(255,),width=14)
    L2=layer();txt(L2,(W/2,720),'2036',170,GOLD,ar=False);txt(L2,(W/2,880),'خطة أطول وأعمق',56,WHITE)
    save('old2030',base,[L0,L1,L2])
    items('axes','المحاور',[('الصناعة الدفاعية',None),('الأمن السيبراني',None),('التقنيات المتقدمة',None),('تكامل عملياتي أكبر',None)])
    base=bg();L0=layer();txt(L0,(W/2,200),'LINK 16',150,GOLD,ar=False);txt(L0,(W/2,330),'نظام اتصال تكتيكي',52,GREY,b=False)
    cx=[(W/2-500,'طائرات'),(W/2,'سفن'),(W/2+500,'قوات برية')];ls=[L0]
    for x,nm in cx:
        L=layer();d=ImageDraw.Draw(L);d.ellipse([x-140,530,x+140,810],outline=GOLD+(255,),width=6);txt(L,(x,670),nm,46,WHITE);ls.append(L)
    L=layer();d=ImageDraw.Draw(L)
    for a,b2 in [(0,1),(1,2),(0,2)]:
        x1,x2=cx[a][0],cx[b2][0];d.line([(x1+140 if x1<x2 else x1-140,670-(0 if b2-a==1 else 120)),(x2-140,670-(0 if b2-a==1 else 120))],fill=GOLD+(200,),width=4)
    txt(L,(W/2,900),'تبادل المعلومات في اللحظة نفسها',54,GOLD);ls.append(L);save('link16',base,ls)
    b,M=draw_map((-26,40,-2,44),{'MA':(120,92,10,255),'288':(120,92,10,255),'686':(120,92,10,255),'788':(120,92,10,255)},[(-9.6,30.4,'المغرب',GOLD),(-1.0,7.9,'غانا',WHITE),(-14.5,14.5,'السنغال',WHITE),(9.5,34.0,'تونس',WHITE)])
    save('al26map',b,M)
    items('al26','الأسد الإفريقي 2026',[('+5600','مشارك'),('+40','دولة شريكة'),('+30','شركة أمريكية')],sub='النسخة 22 · 20 أبريل - 8 ماي')
    # compare bars
    base=bg();L0=layer();txt(L0,(W/2,150),'للمقارنة',64,GOLD)
    L1=layer();d=ImageDraw.Draw(L1);txt(L1,(W-300,380),'2025',64,GREY,anchor='rm',ar=False);d.rounded_rectangle([300,340,1460,420],14,fill=GREY+(255,));txt(L1,(330,470),'نحو 10000 جندي · +50 دولة',44,WHITE,anchor='lm')
    L2=layer();d=ImageDraw.Draw(L2);txt(L2,(W-300,650),'2026',64,GOLD,anchor='rm',ar=False);d.rounded_rectangle([300+1160*(1-0.56),610,1460,690],14,fill=GOLD+(255,));txt(L2,(330,740),'+5600 مشارك · +30 شركة',44,WHITE,anchor='lm')
    save('compare',base,[L0,L1,L2])
    b,M=draw_map((-18,-1,20.5,36.5),{'MA':(120,92,10,255)},[(-6.84,34.02,'الرباط',WHITE),(-9.6,30.42,'أكادير',WHITE),(-11.1,28.44,'طانطان',GOLD)])
    save('mamap',b,M)
    items('amtec','«أمتيك»',[('منطقة تدريب',None),('أكاديمية للمسيّرات',None),('مركز للابتكار والتجريب',None)],sub='المركز الإفريقي للتدريب والتجريب متعدد المجالات')
    items('amtec_dates','في طانطان',[('غشت 2026','عرض بالذخيرة الحية'),('أكتوبر 2026','اختبار أنظمة ذاتية التشغيل')])
    items('ndaa','مجلس الشيوخ الأمريكي',[('خطة','المغرب الشريك العسكري الأول في إفريقيا'),('المحاور','التحديث · مكافحة الإرهاب · المسيّرات · السيبراني')],sub='مشروع قانون · لجنة القوات المسلحة')
    b,M=draw_map((-20,15,18,40),{'MA':(120,92,10,255),'012':(60,80,110,255)},[(-6.84,34.02,'الرباط',GOLD),(3.05,36.75,'الجزائر',WHITE)])
    save('magmap',b,M)
    items('mou','الجزائر وواشنطن',[('22 يناير 2025','مذكرة تفاهم للتعاون العسكري'),('2025','دعوة بصفة مراقب إلى «الأسد الإفريقي»')])
    items('pieces','قطع من لوحة واحدة',[('«المحارب الصامت»',None),('«الأسد الإفريقي»',None),('«أمتيك»',None),('خارطة طريق إلى 2036',None)])
    base=bg();L0=layer();txt(L0,(W/2,H/2-40),'هل تصبح الرباط',90,WHITE);L1=layer();txt(L1,(W/2,H/2+90),'محطة ثابتة لهذه اللقاءات؟',90,GOLD);save('endq',base,[L0,L1])
    print('ok')
