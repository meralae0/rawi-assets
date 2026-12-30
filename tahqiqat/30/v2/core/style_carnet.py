"""Habillage « carnet » : papier ligné, stylo bleu/rouge (خط الرقعة), notes collées. Même interface que style.py"""
import cv2,numpy as np,math,re,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import style as B
from style import ink as _ink,put,soft,eo,cl,W,H,IV,GY
SIM=None  # liste : ne dessine pas, mesure l'encre posée (son du stylo synchronisé)
RX,BY=1776,930;INK=(105,46,20);RED=(36,28,180);_c={}
sm=lambda u:cl(u)*cl(u)*(3-2*cl(u));E1=lambda t,a,d:cl((t-a)/d)
R0=np.random.default_rng(2)
def _n(s,a,w=W,h=H):return cv2.resize(R0.normal(0,1,(h//s+2,w//s+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)*a
def page():
    W,H=1920,1080
    if 'pg' not in _c:
        p=np.full((H,W,3),(214,231,238),np.float32);p+=(_n(1,2.6,W,H)+_n(3,2.4,W,H)+_n(300,2.2,W,H))[...,None];r=np.random.default_rng(5)
        for _ in range(420):
            x,y,a,l=r.integers(0,W),r.integers(0,H),r.uniform(0,6.3),r.uniform(8,26);cv2.line(p,(int(x),int(y)),(int(x+l*math.cos(a)),int(y+l*math.sin(a))),[float(v) for v in np.array((214,231,238))-r.uniform(5,13)],1,cv2.LINE_AA)
        X,Y=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H));p*=(1-.24*np.clip(((X-.15)**2+Y**2-.25),0,1.4))[...,None];p=np.clip(p,0,255).astype(np.uint8)
        for y in range(140,1060,76):cv2.line(p,(0,y),(W,y),(220,198,176),2,cv2.LINE_AA)
        cv2.line(p,(1800,0),(1800,H),(150,150,222),3,cv2.LINE_AA);g=np.clip((np.arange(W)-1870)/50.,0,1)[None,:,None]*.35;_c['pg']=(p*(1-g)).astype(np.uint8)
    return _c['pg'].copy()
def pen(f,s,z,xr,y,t,at=0,d=.9,c=INK,font='RQ'):
    """écrit de droite à gauche, encre qui multiplie le papier ; renvoie la largeur"""
    I=_ink(s,font,z,(0,0,0));u=sm(E1(t,at,d))
    if SIM is not None:
        a=I[1][...,0].sum(0);a=np.cumsum(a[::-1]);p=I[4];w=len(a);SIM.append(float(a[int(np.clip(p+(w-2*p)*u,0,w-1))])/max(1,z)/2.2 if u>0 else 0.);return I[2]
    if u<=0:return I[2]
    k=('pen',s,z,font)
    if k not in _c:
        a=I[1][...,0];h,w=a.shape;a=a*np.clip(.9+cv2.resize(np.random.default_rng(len(s)).normal(0,1,(h//5+2,w//5+2)).astype(np.float32),(w,h))*.07,.4,1);_c[k]=1-(1-np.clip(a,0,1))**1.6
    a=_c[k];h,w=a.shape;b,p=I[3],I[4]
    if u<1:x=np.arange(w)[None];e=w-p-(w-2*p)*u;a=a*np.clip((x-e)/14,0,1)
    x0=int(xr-I[2]-p);y0=int(y-b);x1,y1=max(0,x0),max(0,y0);r=f[y1:y0+h,x1:x0+w]
    if r.size:a=a[y1-y0:,x1-x0:][:r.shape[0],:r.shape[1],None];r[:]=(r*(1-a)+(np.array(c)*.93+r*.07)*a).astype(np.uint8)
    return I[2]
def stroke(f,pts,u,c=INK,w=5):
    P=np.array(pts,np.float32);n=int(len(P)*cl(u))
    if SIM is not None:SIM.append(float(np.hypot(*np.diff(P,axis=0).T).sum()*cl(u))/14);return
    if n<2:return
    m=np.zeros(f.shape[:2],np.uint8);r=np.random.default_rng(int(abs(P[0,0]+P[0,1])));k=np.convolve(r.normal(0,1,len(P)+16),np.ones(17)/17,'valid')*4
    for i in range(n-1):cv2.line(m,tuple(int(v) for v in P[i]*8),tuple(int(v) for v in P[i+1]*8),255,int(max(2,round(w*(.85+.22*k[i])))),cv2.LINE_AA,3)
    a=cv2.GaussianBlur(m,(0,0),.7).astype(np.float32)[...,None]/255*.9;C=np.array(c,np.float32);f[:]=(f*(1-a)+(f*(C/255+.05)*.6+C*.45)*a).clip(0,255).astype(np.uint8)
def jl(a,b,n=60,j=2.2,s=0):
    r=np.random.default_rng(s);t=np.linspace(0,1,n);w=np.stack([np.convolve(r.normal(0,1,n+12),np.ones(13)/13,'valid') for _ in (0,1)],1)*j*3
    return [(a[0]+(b[0]-a[0])*q+w[i,0],a[1]+(b[1]-a[1])*q+w[i,1]) for i,q in enumerate(t)]
def line(f,a,b,u,c=INK,w=5,s=0):stroke(f,jl(a,b,s=s),u,c,w)
def ell(cx,cy,a,b):return [(cx+(a+6*math.sin(3*q))*math.cos(q-1.2)*(1+.012*q),cy+(b+4*math.cos(2*q))*math.sin(q-1.2)*(1+.015*q)) for q in np.linspace(0,7.1,120)]
def circle(f,cx,cy,a,b,u,c=RED,w=7):stroke(f,ell(cx,cy,a,b),u,c,w)
def box(f,x,y,w,h,u,c=INK,s=0):stroke(f,jl((x,y),(x+w,y+4),40,s=s)+jl((x+w,y+4),(x+w-3,y+h),40,s=s+1)+jl((x+w-3,y+h),(x+3,y+h-3),40,s=s+2)+jl((x+3,y+h-3),(x,y-6),40,s=s+3),u,c,5)
def arrow(f,a,b,u,c=RED,s=0,w=6):
    line(f,a,b,min(1,u*1.3),c,w,s)
    if u>.77:
        t=math.atan2(b[1]-a[1],b[0]-a[0])
        for d in (2.6,-2.6):line(f,b,(b[0]+30*math.cos(t+d),b[1]+30*math.sin(t+d)),1,c,w,s+9)
def lay(f,p,cx,cy,ang,sh=.5,k=1.):
    if SIM is not None:return f
    h,w=p.shape[:2];M=cv2.getRotationMatrix2D((w/2,h/2),ang,1);M[:,2]+=(cx-w/2,cy-h/2);m=cv2.warpAffine(np.full((h,w),255,np.uint8),M,(W,H),flags=cv2.INTER_AREA);M2=M.copy();M2[:,2]+=(10,18);s=cv2.resize(cv2.GaussianBlur(cv2.resize(cv2.warpAffine(np.full((h,w),255,np.uint8),M2,(W,H)),(480,270)),(0,0),4.5),(W,H))
    x0,x1=np.nonzero(s.any(0))[0][[0,-1]];y0,y1=np.nonzero(s.any(1))[0][[0,-1]];sl=(slice(y0,y1+1),slice(x0,x1+1));g=f[sl].astype(np.float32)*(1-sh*k*s[sl][...,None]/255.);q=cv2.warpAffine(p,M,(W,H),flags=cv2.INTER_LINEAR)[sl];a=m[sl][...,None]/255.*k;f[sl]=(g*(1-a)+q*a).astype(np.uint8);return f
def tape(f,cx,cy,a,k=1):
    if SIM is not None:return
    M=cv2.getRotationMatrix2D((cx,cy),a,1);b=np.int32(cv2.transform(np.float32([[[cx-85,cy-24],[cx+85,cy-24],[cx+85,cy+24],[cx-85,cy+24]]]),M)[0]);o=f.copy();cv2.fillPoly(o,[b],(178,214,226),cv2.LINE_AA);cv2.addWeighted(o,.62*k,f,1-.62*k,0,f)
def frame(q,bot=64):return cv2.copyMakeBorder(q,20,bot,20,20,cv2.BORDER_CONSTANT,value=(226,236,240))
# ---- note collée en bas à droite d'une vraie image
def slip(f,t,d,rows,w=None,at=.1):
    """rows=[(texte,taille,couleur)] sur un bout de page arraché, écrit à la main"""
    W_=max(int(_ink(s,'RQ',z,(0,0,0))[2]) for s,z,_ in rows)+130;hh=[int(z*1.3) for _,z,_ in rows];H_=sum(hh)+66;k=('slip',W_,H_)
    if k not in _c:
        p=page()[200:200+H_+40,300:300+W_].copy() if W_<1400 else cv2.resize(page()[200:600,200:1700],(W_,H_+40));r=np.random.default_rng(W_);e=np.cumsum(r.normal(0,1.6,W_));e=(e-e.min());e=np.clip(e/max(1,e.max())*16,0,16).astype(int);m=np.full(p.shape[:2],255,np.uint8)
        for x in range(W_):m[:e[x],x]=0
        _c[k]=(p[:H_],m[:H_])
    p,m=_c[k];p=p.copy();y=30
    for i,((s,z,c),h) in enumerate(zip(rows,hh)):y+=h;pen(p,s,z,W_-62,y-int(z*.28),t,at+.25+i*.55,.65,c)
    u=eo((t-at+.05)/.45)*(1 if t<d-.25 or d<1.8 else cl((d-t)/.25))
    if u<=0:return
    cx=(1800 if W>H else 1010)-W_/2;cy=1000-H_/2+(1-u)*60;A=cv2.getRotationMatrix2D((W_/2,H_/2),-1.6+2*(1-u),1);A[:,2]+=(cx-W_/2,cy-H_/2)
    x0,y0,x1,y1=[int(v) for v in (max(0,cx-W_/2-60),max(0,cy-H_/2-60),min(W,cx+W_/2+60),min(H,cy+H_/2+60))];A[:,2]-=(x0,y0);S=(x1-x0,y1-y0);mm=cv2.warpAffine(m,A,S);sh=cv2.GaussianBlur(np.roll(mm,(14,8),(0,1)),(0,0),14)[...,None]/255.*.6*u;q=cv2.warpAffine(p,A,S);a=mm[...,None]/255.*u;r=f[y0:y1,x0:x1];r[:]=(r*(1-sh)*(1-a)+q*a).astype(np.uint8)
def stamp(f,t,d,main,sub=''):slip(f,t,d,[(main,104,RED)]+([(sub,66,INK)] if sub else []))
def num(f,t,d,val,unit,lab):slip(f,t,d,[((unit and f'{val} {unit}') or val,110,RED)]+([(lab,66,INK)] if lab else []))
def name(f,t,d,a,b):slip(f,t,d,[(a,86,INK)]+([(b,66,RED)] if b else []))
def quote(f,t,d,who,*L):slip(f,t,d,([(who,42,RED)] if who else [])+[(l,72,INK) for l in L])
KIND=dict(stamp=stamp,num=num,name=name,quote=quote)
def grad(f,k=1.):return f
def bar(*a,**k):pass
right=B.right;label=B.label;font=B.font;ink=B.ink
def chapter(g,t,d,n,s):
    f=page();circle(f,1610,470,150,140,E1(t,.05,.5),RED,8);I=_ink(str(n),'RQ',230,(0,0,0));pen(f,str(n),230,1610+I[2]/2,545,t,.15,.35,RED);w=pen(f,s,150,1400,520,t,.35,.8);line(f,(1400,590),(1400-w,596),E1(t,.95,.35),RED,6,4);return f

def turn(a,b,k):
    x=int(W*k);f=b.astype(np.float32)
    if x<W-8:
        n=W-x;q=cv2.resize(a,(n,H),interpolation=cv2.INTER_AREA).astype(np.float32);q*=(1-.38*math.sin(math.pi*k)*np.exp(-np.arange(n)/(.22*W)))[None,:,None]
        if x:f[:,:x]*=(1-np.exp(-(x-np.arange(x))/90.)*.45*math.sin(math.pi*min(1,k+.1)))[None,:,None]
        f[:,x:]=q
    return f.astype(np.uint8)

def subt(f,t,E):
    """extrait sonore original : étiquette + traduction manuscrite sur une bande de papier"""
    def band(s,z,c,y,k):
        w=int(_ink(s,'RQ',z,(0,0,0))[2])+110;h=int(z*2.15);p=page()[230:230+h,200:200+w].copy() if w<1650 else cv2.resize(page()[230:230+h,150:1780],(w,h));pen(p,s,z,w-52,int(h*.64),9,0,.5,c)
        lay(f,p,W/2 if k else 1800-w/2,y,-.5 if k else .8,.55)
    band(E.get('lab',''),46,INK,190,0)
    for a,b,s in E['sub']:
        if a<=t<b:band(s,84,RED if s.startswith('—') else INK,935,1)
