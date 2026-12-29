"""outils miniatures (1280x720) et couvertures (1080x1920)"""
import sys,cv2,numpy as np,subprocess
sys.path[:0]=['/home/claude/ep/core']
from kit import font
from PIL import Image,ImageDraw,ImageFilter
VD='/mnt/user-data/uploads/Downloads/';_S=None
def fr(v,t,crop=None):
    f=v if '/' in v else VD+v;b=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',f,'-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout;im=cv2.imdecode(np.frombuffer(b,np.uint8),1)
    if crop:h,w=im.shape[:2];x,y,a,c=crop;im=im[int(y*h):int((y+c)*h),int(x*w):int((x+a)*w)]
    return im
def pop(f,sat=1.25,a=1.12,b=0,sh=.6,up=None):
    if up:f=cv2.resize(f,None,fx=up,fy=up,interpolation=cv2.INTER_LANCZOS4)
    f=cv2.bilateralFilter(f,5,18,5);l=cv2.cvtColor(f,cv2.COLOR_BGR2LAB);l[...,0]=cv2.addWeighted(l[...,0],.55,cv2.createCLAHE(2.2,(6,6)).apply(l[...,0]),.45,0);f=cv2.cvtColor(l,cv2.COLOR_LAB2BGR)
    bl=cv2.GaussianBlur(f,(0,0),2.2);f=cv2.addWeighted(f,1+sh,bl,-sh,0);q=cv2.cvtColor(f,cv2.COLOR_BGR2HSV);q[...,1]=cv2.convertScaleAbs(q[...,1],alpha=sat);return cv2.convertScaleAbs(cv2.cvtColor(q,cv2.COLOR_HSV2BGR),alpha=a,beta=b)
def cut(f,name='isnet-general-use'):
    global _S
    from rembg import remove,new_session
    if _S is None:_S=new_session(name)
    im=remove(Image.fromarray(f[...,::-1]),session=_S);a=np.array(im);m=(a[...,3]>120).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(m)
    if n>1:k=1+np.argmax(st[1:,4]);a[...,3]=np.where(cv2.dilate((l==k).astype(np.uint8),np.ones((9,9)))>0,a[...,3],0)
    return Image.fromarray(a)
def stroke(im,w=9,col=(255,255,255)):
    p=w+4;q=Image.new('RGBA',(im.width+2*p,im.height+2*p),(0,0,0,0));q.paste(im,(p,p));m=np.array(q)[...,3];m=(m>110).astype(np.uint8)*255;m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15)));d=cv2.GaussianBlur(cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*w+1,2*w+1))),(0,0),1.4);d[-p-2:]=0
    o=Image.new('RGBA',q.size,col+(0,));o.putalpha(Image.fromarray(d));return Image.alpha_composite(o,q)
def T(cv,s,size,cx,cy,col=(255,255,255),st=16,ang=0,mw=None):
    f=font(size)
    if mw:
        while f.getlength(s,direction='rtl',language='ar')>mw:size-=4;f=font(size)
    W=int(f.getlength(s,direction='rtl',language='ar'))+4*st+60;H=int(size*2.1);l=Image.new('RGBA',(W,H),(0,0,0,0));k=dict(font=f,anchor='mm',direction='rtl',language='ar')
    ImageDraw.Draw(l).text((W/2,H/2+6),s,fill=(0,0,0,190),stroke_width=st+5,stroke_fill=(0,0,0,190),**k);l=l.filter(ImageFilter.GaussianBlur(9));ImageDraw.Draw(l).text((W/2,H/2),s,fill=col,stroke_width=st,stroke_fill=(0,0,0),**k)
    l=l.rotate(ang,expand=True,resample=Image.BICUBIC);t=Image.new('RGBA',cv.size,(0,0,0,0));t.paste(l,(int(cx-l.width/2),int(cy-l.height/2)));cv.alpha_composite(t)
def tag(cv,x,y,s='تحقيقات',size=44):
    f=font(size);w=int(f.getlength(s,direction='rtl'))+48;d=ImageDraw.Draw(cv);d.rounded_rectangle([x-w,y,x,y+int(size*1.6)],10,fill=(200,15,46));d.text((x-w/2,y+size*.8),s,font=f,fill=(255,255,255),anchor='mm',direction='rtl',language='ar')
def fill(f,W,H,z=1,fx=.5,fy=.5):
    h,w=f.shape[:2];s=max(W/w,H/h)*z;g=cv2.resize(f,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA);x=int((g.shape[1]-W)*fx);y=int((g.shape[0]-H)*fy);return g[y:y+H,x:x+W]
def vig(f,k=.7):
    h,w=f.shape[:2];x,y=np.meshgrid(np.linspace(-1,1,w),np.linspace(-1,1,h));return (f*(1-k*np.clip((x**2+y**2)/2,0,1))[...,None]).astype(np.uint8)
def tint(f,c,k=.45):return cv2.addWeighted(f,1-k,np.full_like(f,c),k,0)
def pil(f):return Image.fromarray(f[...,::-1]).convert('RGBA')
def put(cv,im,x,y,w):im=im.resize((w,int(im.height*w/im.width)),Image.LANCZOS);t=Image.new('RGBA',cv.size,(0,0,0,0));t.paste(im,(x,y));cv.alpha_composite(t)
def save(cv,o,q=92):cv.convert('RGB').save(o,quality=q)
def card(f,w,ang=0,b=14):
    """photo encadrée de blanc, inclinée, avec ombre"""
    h=int(f.shape[0]*w/f.shape[1]);g=cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA if f.shape[1]>w else cv2.INTER_CUBIC);g=cv2.copyMakeBorder(g,b,b,b,b,cv2.BORDER_CONSTANT,value=(255,255,255));p=40
    o=Image.new('RGBA',(g.shape[1]+2*p,g.shape[0]+2*p),(0,0,0,0));s=Image.new('RGBA',o.size,(0,0,0,0));ImageDraw.Draw(s).rectangle([p+8,p+12,o.width-p+8,o.height-p+12],fill=(0,0,0,200));o.alpha_composite(s.filter(ImageFilter.GaussianBlur(12)));o.paste(pil(g),(p,p));return o.rotate(ang,expand=True,resample=Image.BICUBIC)
