import json,math,os,subprocess,sys
sys.path.insert(0,'/home/claude/t26')
from g import font,isar,RED,INK,SEP
from PIL import Image,ImageDraw,ImageFilter
W,H,FPS=1920,1080,25
G='/home/claude/t26/geo/'
WATER=(150,170,180);LAND=(226,212,184);BORDER=(150,130,100);ROAD=(170,120,80);IST=(190,90,50);URB=(210,192,160)
class Base:
    def __init__(s,bbox,px,usa=False):
        s.lon0,s.lat0,s.lon1,s.lat1=bbox;s.c=math.cos(math.radians((s.lat0+s.lat1)/2))
        s.k=px/((s.lon1-s.lon0)*s.c);s.w=px;s.h=int((s.lat1-s.lat0)*s.k)
        s.im=Image.new('RGB',(s.w,s.h),WATER);d=ImageDraw.Draw(s.im)
        st=json.load(open(G+('ne_50m_admin_1_states_provinces_lakes.json' if usa else 'r_ne_10m_admin_1_states_provinces_lakes.json')))['features']
        if usa: st=[f for f in st if f['properties'].get('admin')=='United States of America']
        def polys(geom):
            if geom['type']=='Polygon': yield geom['coordinates']
            elif geom['type']=='MultiPolygon':
                for p in geom['coordinates']: yield p
        for f in st:
            for p in polys(f['geometry']):
                d.polygon([s.xy(*c) for c in p[0]],fill=LAND)
        if not usa:
            for f in json.load(open(G+'r_ne_10m_urban_areas.json'))['features']:
                for p in polys(f['geometry']): d.polygon([s.xy(*c) for c in p[0]],fill=URB)
            for f in json.load(open(G+'r_ne_10m_lakes.json'))['features']:
                for p in polys(f['geometry']): d.polygon([s.xy(*c) for c in p[0]],fill=WATER)
            for f in json.load(open(G+'r_ne_10m_rivers_lake_centerlines.json'))['features']:
                gm=f['geometry'];ls=gm['coordinates'] if gm['type']=='MultiLineString' else [gm['coordinates']]
                for l in ls: d.line([s.xy(*c) for c in l],fill=WATER,width=max(3,int(s.k*0.006)))
            for f in json.load(open(G+'r_ne_10m_roads.json'))['features']:
                gm=f['geometry'];ls=gm['coordinates'] if gm['type']=='MultiLineString' else [gm['coordinates']]
                ist='Interstate' in (f['properties'].get('type') or '') or f['properties'].get('expressway')==1
                for l in ls: d.line([s.xy(*c) for c in l],fill=IST if ist else ROAD,width=6 if ist else 3)
        for f in st:
            for p in polys(f['geometry']): d.line([s.xy(*c) for c in p[0]]+[s.xy(*p[0][0])],fill=BORDER,width=4 if not usa else 3)
        # paper grain
        n=Image.effect_noise((s.w,s.h),24).convert('L');s.im=Image.blend(s.im,Image.merge('RGB',(n,n,n)),0.07)
    def xy(s,lon,lat): return ((lon-s.lon0)*s.c*s.k,(s.lat1-lat)*s.k)
def ease(x): x=max(0,min(1,x));return x*x*(3-2*x)
def lerp(a,b,t): return a+(b-a)*t
def label(d,x,y,txt,size=40,fg=(255,255,255),bg=(30,24,20,230),anchor='above'):
    f=font(size);kw=dict(direction='rtl',language='ar') if isar(txt) else {}
    bb=d.textbbox((0,0),txt,font=f,**kw);w,h=bb[2]-bb[0],bb[3]-bb[1]
    x0=x-w/2-16;y0=(y-h-52) if anchor=='above' else y+22
    d.rectangle([x0,y0,x0+w+32,y0+h+22],fill=bg);d.text((x0+16-bb[0],y0+10-bb[1]),txt,font=f,fill=fg,**kw)
def pin(d,x,y,sc,col=RED):
    if sc<=0: return
    r=18*sc;d.ellipse([x-r,y-r-2*r,x+r,y+r-2*r],fill=col+(255,),outline=(60,0,0,255),width=3);d.polygon([(x-r*0.7,y-2*r+r*0.5),(x+r*0.7,y-2*r+r*0.5),(x,y)],fill=col+(255,));d.ellipse([x-r*0.35,y-2*r-r*0.35,x+r*0.35,y-2*r+r*0.35],fill=(255,255,255,255))
def pulse(d,x,y,p):
    if 0<p<1: r=20+70*p;d.ellipse([x-r,y-r,x+r,y+r],outline=RED+(int(255*(1-p)),),width=5)
def render(base,cam,events,dur,out,title=None):
    """cam: list of (t,lon,lat,width_deg). events: dicts {t,type,...}"""
    n=int(round(dur*FPS));tmp=out+'_f';os.makedirs(tmp,exist_ok=True)
    for i in range(n):
        tt=i/FPS
        # camera interpolate
        k=0
        while k<len(cam)-2 and tt>cam[k+1][0]: k+=1
        a,b=cam[k],cam[min(k+1,len(cam)-1)]
        u=ease((tt-a[0])/max(0.001,b[0]-a[0])) if b is not a else 1
        lon=lerp(a[1],b[1],u);lat=lerp(a[2],b[2],u);wd=lerp(a[3],b[3],u)
        cx,cy=base.xy(lon,lat);pw=wd*base.c*base.k;ph=pw*H/W
        box=(cx-pw/2,cy-ph/2,cx+pw/2,cy+ph/2)
        fr=base.im.crop(tuple(int(v) for v in box)).resize((W,H),Image.BILINEAR).convert('RGBA')
        S=lambda lo,la:((base.xy(lo,la)[0]-box[0])*W/pw,(base.xy(lo,la)[1]-box[1])*H/ph)
        ov=Image.new('RGBA',(W,H));d=ImageDraw.Draw(ov)
        for e in events:
            if tt<e['t']: continue
            p=(tt-e['t'])
            if e['type']=='route':
                pts=[S(*c) for c in e['pts']];frac=ease(p/e.get('d',1.5))
                tot=sum(math.dist(pts[j],pts[j+1]) for j in range(len(pts)-1));L=tot*frac;acc=0;head=pts[0]
                for j in range(len(pts)-1):
                    seg=math.dist(pts[j],pts[j+1])
                    if acc+seg<=L: q=1
                    else: q=max(0,(L-acc)/seg)
                    a2=pts[j];b2=(lerp(pts[j][0],pts[j+1][0],q),lerp(pts[j][1],pts[j+1][1],q))
                    segl=math.dist(a2,b2);m=int(segl//26)+1
                    for z in range(m):
                        if z%2==0:
                            s0=z/m;s1=min(1,(z+1)/m);d.line([(lerp(a2[0],b2[0],s0),lerp(a2[1],b2[1],s0)),(lerp(a2[0],b2[0],s1),lerp(a2[1],b2[1],s1))],fill=RED+(255,),width=7)
                    head=b2;acc+=seg
                    if q<1: break
                if e.get('icon') and frac<1: d.ellipse([head[0]-14,head[1]-14,head[0]+14,head[1]+14],fill=(255,255,255,255),outline=RED+(255,),width=5)
        for e in events:
            if tt<e['t'] or e['type']!='place': continue
            x,y=S(e['lon'],e['lat']);f=font(e.get('size',34),False);kw=dict(direction='rtl',language='ar') if isar(e['txt']) else {}
            d.text((x,y),e['txt'],font=f,fill=(70,55,40,int(255*min(1,(tt-e['t'])/0.4))),anchor='mm',**kw)
        for e in events:
            if tt<e['t'] or e['type']!='pin': continue
            p=tt-e['t'];x,y=S(e['lon'],e['lat']);sc=min(1,p/0.25)*(1+0.25*math.sin(min(1,p/0.4)*math.pi))
            pulse(d,x,y,p/0.9);pin(d,x,y,sc,tuple(e.get('col',RED)))
            if e.get('txt') and p>0.2: label(d,x,y-36,e['txt'],e.get('size',40),anchor='above' if not e.get('below') else 'below')
        for e in events:
            if tt<e['t'] or e['type']!='text': continue
            al=int(255*min(1,(tt-e['t'])/0.35));f=font(e.get('size',70));kw=dict(direction='rtl',language='ar') if isar(e['txt']) else {}
            bb=d.textbbox((0,0),e['txt'],font=f,**kw);w_=bb[2]-bb[0];h_=bb[3]-bb[1];x,y=e['x'],e['y']
            d.rectangle([x-w_/2-30,y-h_/2-18,x+w_/2+30,y+h_/2+22],fill=(25,20,18,int(al*0.88)));d.text((x-w_/2-bb[0],y-h_/2-bb[1]),e['txt'],font=f,fill=tuple(e.get('col',(255,255,255)))+(al,),**kw)
        fr.alpha_composite(ov)
        # vignette
        fr.convert('RGB').save(f'{tmp}/{i:05d}.jpg',quality=90)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i',f'{tmp}/%05d.jpg','-vf','vignette=PI/5,format=yuv420p','-frames:v',str(n),'-c:v','libx264','-preset','veryfast','-crf','19',out],check=True)
    subprocess.run(['rm','-rf',tmp])
