"""Habillage documentaire : textes discrets en bas à droite, filet rouge, IBM Plex Sans Arabic / Noto Naskh."""
import cv2,numpy as np,re
from PIL import Image,ImageDraw,ImageFont
F='/home/claude/ep/fonts/';IV=(.955,.94,.905);GY=(.74,.735,.72);RED=(200,16,46)
W,H=1920,1080;RX=1776;BY=930
_f={};_s={}
cl=lambda x:max(0.,min(1.,x))
eo=lambda x:1-(1-cl(x))**4
def font(n,z):
    if (n,z) not in _f:_f[n,z]=ImageFont.truetype(f'{F}{n}.ttf',z)
    return _f[n,z]
def ink(s,n,z,c=IV,trk=0):
    """(couleur prémultipliée BGR, alpha, largeur d'avance, ligne de base)"""
    k=(s,n,z,c,trk)
    if k not in _s:
        f=font(n,z);p=int(z*.5);rtl=bool(re.search('[\u0600-\u06ff]',s));kw=dict(direction='rtl',language='ar') if rtl else {}
        if trk and not rtl:adv=sum(f.getlength(ch)+trk for ch in s)-trk
        else:adv=f.getlength(s,**kw)
        im=Image.new('L',(int(adv)+2*p,int(z*2.2)),0);d=ImageDraw.Draw(im);b=int(z*1.45)
        if trk and not rtl:
            x=p
            for ch in s:d.text((x,b),ch,font=f,fill=255,anchor='ls');x+=f.getlength(ch)+trk
        else:d.text((p,b),s,font=f,fill=255,anchor='ls',**kw)
        a=np.array(im).astype(np.float32)[...,None]/255;_s[k]=(a*np.array([c[2],c[1],c[0]],np.float32)*255,a,adv,b,p)
    return _s[k]
def put(f,I,x,y,k=1.,clip=None,blur=0):
    """x = bord gauche de l'encre, y = ligne de base"""
    co,al,adv,b,p=I
    if blur>.4:co=cv2.GaussianBlur(co,(0,0),blur);al=cv2.GaussianBlur(al,(0,0),blur)[...,None]
    h,w=co.shape[:2];x0=int(round(x))-p;y0=int(round(y))-b;a=max(0,-x0);t=max(0,-y0);x1=min(w,W-x0);y1=min(h,H-y0)
    if clip:t=max(t,clip[0]-y0);y1=min(y1,clip[1]-y0)
    if x1<=a or y1<=t:return
    r=f[y0+t:y0+y1,x0+a:x0+x1];r[:]=np.clip(r*(1-al[t:y1,a:x1]*k)+co[t:y1,a:x1]*k,0,255).astype(np.uint8)
def soft(f,I,x,y,k):
    """ombre portée diffuse"""
    s=(np.zeros_like(I[0]),I[1]*.8,*I[2:]);put(f,s,x,y+3,k*.75,blur=9)
def right(f,s,n,z,x,y,t,at,c=IV,trk=0,rise=.7):
    k=eo((t-at)/.8)
    if k<=0:return 0
    I=ink(s,n,z,c,trk);X=x-I[2];soft(f,I,X,y,k);put(f,I,X,y+z*rise*(1-k),min(1,k*1.4),clip=(int(y-z*1.35),int(y+z*.62)));return I[2]
_g=None
def grad(f,k=1.):
    """dégradé uniquement dans le coin du texte : l'image reste lumineuse"""
    global _g
    if _g is None:
        x=np.linspace(0,1,240)[None];y=np.linspace(0,1,135)[:,None];m=np.clip((y-.45)/.55,0,1)**1.3*np.clip(.35+x*.9,0,1);_g=cv2.resize(m.astype(np.float32),(W,H))[...,None]
    return np.clip(f*(1-.78*k*_g),0,255).astype(np.uint8)
def bar(f,x,y0,y1,t,at=0):
    k=eo((t-at)/.7);h=(y1-y0)*k
    if h>1:cv2.rectangle(f,(x,int(y1-h)),(x+4,int(y1)),(46,16,200),-1)
def out(t,d):return cl((d-t)/.25) if d>1.6 else 1.
def stamp(f,t,d,main,sub):
    num=bool(re.fullmatch(r'[\d:]+',main));z=124 if num else 84
    bar(f,RX+22,BY-(118 if num else 92),BY+62,t)
    right(f,main,'P300' if num else 'P400',z,RX,BY-8,t,.12,trk=2 if num else 0);right(f,sub,'P400',36,RX,BY+54,t,.32,GY)
def num(f,t,d,val,unit,lab):
    m=re.match(r'(\d+)(.*)',val);v=int(m[1]);k=eo((t-.1)/1.1);s=(str(int(round(v*k))) if v>=20 and k<1 else str(v))+m[2]
    bar(f,RX+22,BY-138,BY+62,t);k2=eo((t-.12)/.6);I=ink(s,'P300',150,IV,-2);full=ink(val,'P300',150,IV,-2)[2];X=RX-full;soft(f,I,X+full-I[2],BY-14,k2);put(f,I,X+full-I[2],BY-14,k2)
    if unit:right(f,unit,'P400',52,X-24,BY-14,t,.35,IV)
    right(f,lab,'P400',36,RX,BY+54,t,.45,GY)
def name(f,t,d,a,b):
    bar(f,RX+22,BY-88,BY+62,t);right(f,a,'P600',80,RX,BY-8,t,.12);right(f,b,'P400',36,RX,BY+54,t,.32,GY)
def quote(f,t,d,who,*L):
    """citation tirée de la transcription : Naskh, mot à mot"""
    z=78;lh=122;y=BY+30-(len(L)-1)*lh;bar(f,RX+22,y-150,BY+58,t);right(f,who,'P500',34,RX,y-104,t,.1,GY)
    n=sum(len(l.split()) for l in L);st=min(.3,max(.1,(d-1.1)/max(1,n)*.75));i=0
    for l in L:
        x=RX
        for w in l.split():
            k=eo((t-.25-i*st)/.55);I=ink(w,'N400',z)
            if k>0:soft(f,I,x-I[2],y,k);put(f,I,x-I[2],y,k,blur=5*(1-k))
            x-=I[2]+z*.27;i+=1
        y+=lh
def chapter(f,t,d,n,s):
    """ouverture de chapitre : numéro fin, filet, titre"""
    f=np.clip(f.astype(np.float32)*.5,0,255).astype(np.uint8);k=eo(t/.7);I=ink(str(n),'P300',300,(.78,.06,.18),0);put(f,I,RX-I[2],620,k);right(f,s,'P500',104,RX-I[2]-70,560,t,.15);w=int(560*eo((t-.2)/.9));x=int(RX-I[2]-70);cv2.line(f,(x-w,610),(x,610),(150,150,150),2,cv2.LINE_AA);return f
def label(f,s,size,x,y,t,at=0,c=IV,*_):
    """étiquette de carte, centrée sur x"""
    z=int(size*.8);k=eo((t-at)/.7)
    if k<=0:return
    n='P300' if re.fullmatch(r'[\d°:.+]+',s) else 'P500';I=ink(s,n,z,c);X=x-I[2]/2;soft(f,I,X,y+z*.35,k);put(f,I,X,y+z*.35+10*(1-k),k,blur=3*(1-k))
KIND=dict(stamp=stamp,num=num,name=name,quote=quote)
