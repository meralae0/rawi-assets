import cv2,numpy as np,math,os
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1920,1080,30
WH=(1.,1.,1.);Y=(1.,.83,0.)
HERE=os.path.dirname(os.path.abspath(__file__))
cl=lambda x:max(0.,min(1.,x))
def e(t,a=0,d=.5):
    k=cl((t-a)/d);return 1-(1-k)**3
def io(t,a=0,d=.5):
    k=cl((t-a)/d);return k*k*(3-2*k)
_f={};_s={}
def font(size,b='ExtraBold'):
    k=(size,b)
    if k not in _f:_f[k]=ImageFont.truetype(f'{HERE}/T-{b}.ttf',size)
    return _f[k]
def spr(s,size,c=WH,b='ExtraBold',st=0):
    """texte arabe -> (couleur premultipliee BGR float, alpha float hxwx1)"""
    k=(s,size,c,b,st)
    if k not in _s:
        f=font(size,b);bb=f.getbbox(s,direction='rtl',language='ar',stroke_width=st);p=8;w,h=bb[2]-bb[0]+2*p,bb[3]-bb[1]+2*p
        im=Image.new('RGBA',(w,h),tuple(int(v*255) for v in c)+(0,) if not st else (0,0,0,0));ImageDraw.Draw(im).text((p-bb[0],p-bb[1]),s,font=f,fill=tuple(int(v*255) for v in c)+(255,),stroke_width=st,stroke_fill=(0,0,0,255),direction='rtl',language='ar')
        a=np.array(im).astype(np.float32);al=a[...,3:]/255;_s[k]=(a[...,2::-1]*al,al)
    return _s[k]
def blit(f,im,x,y,k=1.):
    co,al=im;h,w=co.shape[:2];x0=int(x-w/2);y0=int(y-h/2);a=max(0,-x0);b=max(0,-y0);x1=min(w,f.shape[1]-x0);y1=min(h,f.shape[0]-y0)
    if x1<=a or y1<=b:return
    r=f[y0+b:y0+y1,x0+a:x0+x1];r[:]=np.clip(r*(1-al[b:y1,a:x1]*k)+co[b:y1,a:x1]*k,0,255).astype(np.uint8)
def zoom(f,z,cx=.5,cy=.5):
    h,w=f.shape[:2];return cv2.warpAffine(f,np.float32([[z,0,w*cx*(1-z)],[0,z,h*cy*(1-z)]]),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
