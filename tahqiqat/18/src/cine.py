import glob,random
from kit import *
import kit
def rdimg(f):
    im=cv2.imread(f);return im
_c={}
def base(name):
    """image IA -> 2112x1188 nette + carte de profondeur approx (bas = proche)"""
    if name not in _c:
        im=rdimg(f'ai/{name}.jpg');im=im[10:-10,16:-16];im=cv2.resize(im,(2112,1188),interpolation=cv2.INTER_LANCZOS4);bl=cv2.GaussianBlur(im,(0,0),2.2);im=cv2.addWeighted(im,1.55,bl,-.55,0);_c[name]=im
    return _c[name]
def flyer(im):
    o=np.full_like(im,255);blit(o,spr('مفقودة',118,(.72,.04,.08)),1368,330);blit(o,spr('شيري بابيني',70,(.08,.08,.1)),1368,500);blit(o,spr('ريدينغ، كاليفورنيا',40,(.15,.15,.17)),1368,610);cv2.rectangle(o,(1210,420),(1526,426),(20,10,170),-1)
    return cv2.multiply(im,cv2.GaussianBlur(o,(0,0),.8),scale=1/255)
_dust=None
def dust(f,t,a=.5):
    global _dust
    if _dust is None:
        r=random.Random(5);_dust=[(r.random()*2100,r.random()*1200,r.random()*2+1.2,r.random()*18-9,-(r.random()*14+4),r.random()*6) for _ in range(46)]
    lay=np.zeros((270,480),np.uint8)
    for x,y,s,vx,vy,p in _dust:
        X=(x+vx*t)%2100-90;Y=(y+vy*t)%1200-60;v=int(255*a*(.5+.5*math.sin(t*1.3+p)));cv2.circle(lay,(int(X/4),int(Y/4)),1,v,-1)
    lay=cv2.resize(cv2.GaussianBlur(lay,(0,0),1.5),(W,H),interpolation=cv2.INTER_CUBIC);return cv2.add(f,cv2.merge([cv2.convertScaleAbs(lay,alpha=.75),cv2.convertScaleAbs(lay,alpha=.9),lay]))
_gr=None
def grain(f,i):
    global _gr
    if _gr is None:
        r=np.random.default_rng(2);_gr=[cv2.GaussianBlur(r.normal(0,1,(H+64,W+64)).astype(np.float32),(0,0),.8) for _ in range(1)]
        g=_gr[0]*9;_gr=[np.clip(g,0,40).astype(np.uint8),np.clip(-g,0,40).astype(np.uint8)]
    x,y=(i*37)%60,(i*53)%60;p=_gr[0][y:y+H,x:x+W];m=_gr[1][y:y+H,x:x+W];return cv2.subtract(cv2.add(f,cv2.merge([p]*3)),cv2.merge([m]*3))
def bloom(f,k=.28):
    s=cv2.resize(f,(480,270),interpolation=cv2.INTER_AREA);s=cv2.subtract(s,(105,105,105,0));s=cv2.GaussianBlur(s,(0,0),9);return cv2.addWeighted(f,1,cv2.resize(s,(W,H)),k*2,0)
MV={'in':(1.02,1.13,0,0,0,0),'out':(1.14,1.03,0,0,0,0),'l':(1.09,1.09,60,-60,0,0),'r':(1.09,1.09,-60,60,0,0),'up':(1.09,1.12,0,0,34,-34)}
def cam(im,u,mv='in',fx=.5,fy=.5,z0=None,z1=None):
    a=MV[mv];h,w=im.shape[:2];s=max(W/w,H/h);z=s*((z0 or a[0])+((z1 or a[1])-(z0 or a[0]))*u);dx=a[2]+(a[3]-a[2])*u;dy=a[4]+(a[5]-a[4])*u
    cx=w*fx-dx/z;cy=h*fy-dy/z;cx=min(max(cx,W/2/z),w-W/2/z);cy=min(max(cy,H/2/z),h-H/2/z)
    return cv2.warpAffine(im,np.float32([[z,0,W/2-cx*z],[0,z,H/2-cy*z]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def shade(f,side):
    """degrade sombre pour lisibilite du texte"""
    k='sh'+side
    if k not in _c:
        x=np.linspace(0,1,W//8)[None];y=np.linspace(0,1,H//8)[:,None]
        m={'l':np.clip((.62-x)/.62,0,1)*np.ones_like(y),'r':np.clip((x-.38)/.62,0,1)*np.ones_like(y),'b':np.clip((y-.5)/.5,0,1)*np.ones_like(x),'c':np.ones((H//8,W//8))*.47}[side]
        _c[k]=cv2.merge([cv2.resize((255*(1-.82*np.clip(m*1.3,0,1)**1.2)).astype(np.uint8),(W,H))]*3)
    return cv2.multiply(f,_c[k],scale=1/255)
_tc={}
def txt(f,s,size,x,y,t,at=0,c=WH,hold=None,trk=0,b='ExtraBold'):
    """texte net avec flou d'entree, ombre douce et derive lente"""
    k=cl((t-at)/.55)
    if k<=0:return
    k=1-(1-k)**3;key=(s,size,c,b)
    if key not in _tc:
        co,al=spr(s,size,c,b);p=40;co=cv2.copyMakeBorder(co,p,p,p,p,cv2.BORDER_CONSTANT);al=cv2.copyMakeBorder(al[...,0],p,p,p,p,cv2.BORDER_CONSTANT)
        sh=cv2.GaussianBlur(cv2.resize(al,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),4);sh=np.clip(cv2.resize(sh,(al.shape[1],al.shape[0]))*1.25,0,.85)[...,None];_tc[key]=((np.zeros_like(co),sh),(co,al[...,None]))
    sm,im=_tc[key];yy=y+22*(1-k)
    if k<.97:
        q=max(.6,9*(1-k));im=(cv2.GaussianBlur(im[0],(0,0),q),cv2.GaussianBlur(im[1],(0,0),q)[...,None])
    blit(f,sm,x,yy+5,k);blit(f,im,x,yy,k)
def rule(f,x,y,w,t,at=0,c=(46,26,220)):
    p=1-(1-cl((t-at)/.7))**3
    if p>0:cv2.rectangle(f,(int(x+w/2-w*p),int(y)),(int(x+w/2),int(y+5)),c,-1)
def fin(f,i,t,d=.5):return grain(dust(f,t,d),i)
def ai(i,n,name,mv='in',fx=.5,fy=.5,z0=None,z1=None,tx=(),sh=None,tag=True,fl=0,bg=None):
    """plan image : tx=[(texte,taille,x,y,quand,couleur)]"""
    t=i/FPS;u=i/max(1,n-1);u=u*u*(3-2*u)*.35+u*.65
    im=base(name) if bg is None else bg;f=cam(im,u,mv,fx,fy,z0,z1)
    if fl:f=cv2.convertScaleAbs(f,alpha=1+fl*(.5*math.sin(t*9)+.5*math.sin(t*23+1)))
    if sh:f=shade(f,sh)
    f=dust(f,t,.35)
    for q in tx:txt(f,q[0],q[1],q[2],q[3],t,q[4],q[5] if len(q)>5 else WH)
    f=grain(f,i)
    if tag:blit(f,spr('إعادة تمثيل',30,(.86,.87,.9),'Bold',3),140,62,.85)
    return f
# ---- cartes satellite
MB={'florida':(-82.6,28.2,421875)}
def merc(lo,la):return lo*20037508.34/180,math.log(math.tan((90+la)*math.pi/360))/math.pi*20037508.34
def px(m,lo,la):
    a,b,h=MB[m];x0,y0=merc(a,b);x,y=merc(lo,la);return 1920+(x-x0)/h*1080,1080-(y-y0)/h*1080
def sat(m):
    k='sat'+m
    if k not in _c:
        im=cv2.imread(f'sat/sat_{m}.jpg');w=(im.min(2)>236).astype(np.uint8);w|=((im.max(2)<9)).astype(np.uint8);w[:,3000:]=1
        if 1:
            w=cv2.morphologyEx(w,cv2.MORPH_OPEN,np.ones((9,9)));w=cv2.GaussianBlur(cv2.dilate(w,np.ones((13,13)))*255,(0,0),7);w=(w.astype(np.float32)/255)[...,None];im=(im*(1-w)+np.array([92,56,22])*w).astype(np.uint8)
        g=cv2.cvtColor(im,6);im=cv2.GaussianBlur(im,(0,0),1.3);g=cv2.cvtColor(im,6);c=im.astype(np.float32)*.62+g[...,None]*np.array([.55,.36,.22])*.55
        c=np.clip((c-26)*1.05,0,255)
        _c[k]=c.astype(np.uint8)
    return _c[k]
def persp(m,cx,cy,z,tilt,rot=0):
    """camera au-dessus du plan : homographie image satellite -> ecran"""
    f=1500.;d=1500/z;ct,st=math.cos(tilt),math.sin(tilt);cr,sr=math.cos(rot),math.sin(rot)
    M=np.array([[cr,-sr,-cr*cx+sr*cy],[sr,cr,-sr*cx-cr*cy],[0,0,1]],float)
    P=np.array([[f,0,W/2],[0,f,H*.54],[0,0,1]])@np.array([[1,0,0],[0,ct,0],[0,-st,d]])
    return P@M
def prj(Hm,p):
    v=Hm@np.array([p[0],p[1],1.]);return v[0]/v[2],v[1]/v[2]
def mapf(m,cx,cy,z,tilt,rot=0,route=None,p=0,rc=(60,215,255)):
    Hm=persp(m,cx,cy,z,tilt,rot);im=sat(m);f=cv2.warpPerspective(im,Hm,(W,H),flags=cv2.INTER_LINEAR if z>.6 else cv2.INTER_AREA,borderValue=(48,19,0))
    y=np.linspace(0,1,H)
    if 'hz' not in _c:_c['hz']=cv2.merge([np.repeat((255*np.clip(.25+y*2.6,0,1)).astype(np.uint8)[:,None],W,1)]*3)
    f=cv2.multiply(f,_c['hz'],scale=1/255);head=None
    if route is not None and p>0:
        Q=[prj(Hm,q) for q in route];L=[math.dist(a,b) for a,b in zip(route,route[1:])];T=sum(L)*p;out=[Q[0]];acc=0
        for (a,b),l,(ra,rb) in zip(zip(Q,Q[1:]),L,zip(route,route[1:])):
            if acc+l<=T:out.append(b);acc+=l
            else:
                k=(T-acc)/l;out.append(prj(Hm,(ra[0]+(rb[0]-ra[0])*k,ra[1]+(rb[1]-ra[1])*k)));break
        A=np.int32(np.array(out)*8);g=np.zeros((H//2,W//2,3),np.uint8);cv2.polylines(g,[A//2],False,rc,9,cv2.LINE_AA,3);g=cv2.GaussianBlur(cv2.resize(g,(W//4,H//4)),(0,0),7);f=cv2.add(f,cv2.convertScaleAbs(cv2.resize(g,(W,H)),alpha=1.5));cv2.polylines(f,[A],False,rc,7,cv2.LINE_AA,3);cv2.polylines(f,[A],False,(235,250,255),2,cv2.LINE_AA,3);head=out[-1]
    return f,Hm,head
def smooth(P,n=16):
    P=[P[0]]+list(P)+[P[-1]];o=[]
    for a,b,c,d in zip(P,P[1:],P[2:],P[3:]):
        for i in range(n):
            t=i/n;o.append(tuple(.5*((2*b[k])+(-a[k]+c[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(-a[k]+3*b[k]-3*c[k]+d[k])*t**3) for k in(0,1)))
    return o+[P[-1]]
def pin(f,xy,t,at,s,c=(46,26,220),dx=0,dy=-120,size=58):
    k=e(t,at,.5)
    if k<=0:return
    x,y=map(int,xy)
    for j in range(2):
        q=((t-at)*.55+j*.5)%1;ov=f.copy();cv2.ellipse(ov,(x,y),(int(14+80*q),int((14+80*q)*.55)),0,0,360,c,4,cv2.LINE_AA);cv2.addWeighted(ov,(1-q)*k,f,1-(1-q)*k,0,f)
    cv2.line(f,(x,y),(x+int(dx*k),y+int((dy+34)*k)),(255,255,255),3,cv2.LINE_AA);cv2.circle(f,(x,y),13,(255,255,255),-1,cv2.LINE_AA);cv2.circle(f,(x,y),9,c,-1,cv2.LINE_AA)
    if s:txt(f,s,size,x+dx,y+dy,t,at+.1)
# ---- fonds reels : video assombrie et floutee
def vbg(f,dark=.42,bl=6):
    s=cv2.GaussianBlur(cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),bl);s=cv2.resize(s,(W,H));s=cv2.convertScaleAbs(s,alpha=dark*1.35,beta=0);return cv2.add(s,(10,4,0,0))
