import sys;sys.path[:0]=['/home/claude/ep/core']
from thumb import *
import math
Y=(255,212,0);P='/home/claude/ep/30/';S=P+'s/v_'
def pair(n,B,C,a,b,sz,cx,ys,cy,mw=850):
    cv=pil(B);tag(cv,1252,24);T(cv,a,sz[0],cx,ys[0],mw=mw);T(cv,b,sz[1],cx,ys[1],Y,18,-2,mw=mw);save(cv,P+f'out/mini{n}.jpg')
    cv=pil(C);tag(cv,650,110,size=60);T(cv,a,220,540,cy[0],mw=980);T(cv,b,250,540,cy[1],Y,20,-2,mw=980);save(cv,P+f'out/cover{n}.jpg')
note=pop(fr('rawi_x2pnqW52OxQ.mp4',83,(0,0,.8,.9)),1.2,.95,0,.4)
def on(bg,pic,w,x,y,st=8):
    cv=pil(bg);p=stroke(pic,st);put(cv,p,x,y,w);return cv2.cvtColor(np.array(cv.convert('RGB')),4)
f=fr(S+'e_door.mp4',6.5);f=cv2.resize(f,None,fx=4,fy=4,interpolation=cv2.INTER_LANCZOS4);f=pop(f,1.2,1.0,0,.5);h,w=f.shape[:2];print(w,h);cv2.imwrite('/tmp/f.jpg',f)
fl=f[:,::-1]
dk=vig(tint(fill(note,1280,720,1.0),(12,12,30),.45),.5);rp=fill(f[:int(h*.62),int(w*.42):int(w*.80)],640,720,1.0,.3,0)
a1=dk.copy();a1[:,640:]=rp
for y in range(720):
    e_=int(6*math.sin(y/37.)+4*math.sin(y/11.));a1[y,632+e_:644+e_]=(235,240,245)
a1=vig(a1,.25)
a2=vig(fill(f[:int(h*.9),int(w*.36):int(w*.86)],1080,1920,1.0,.45,0),.35)
pair('A',a1,a2,'9 صفحات','من كتبها؟',(165,185),318,(250,490),(1330,1610),600)
d=pop(fr('rawi_YM-beG-jgW4.mp4',163,(.13,.05,.73,.73)),1.1,1.0,0,.6)
pair('B',dk,vig(tint(fill(note,1080,1920,1.0),(12,12,30),.45),.5),'اتبع الأوامر','وإلّا…',(190,230),640,(230,500),(700,1040),1050)
c=pop(fr('rawi_eUPIzH9yRhU.mp4',64,(.06,0,.76,.76)),1.3,1.0,0)
pair('C',vig(fill(c,1280,720,1.0),.5),vig(fill(c,1080,1920,1,.45),.4),'الطلبية','الأخيرة',(190,210),400,(150,360),(420,1500),700)
g=np.vstack([np.hstack([cv2.resize(cv2.imread(P+f'out/mini{n}.jpg'),(640,360)) for n in 'ABC']),np.hstack([cv2.copyMakeBorder(cv2.resize(cv2.imread(P+f'out/cover{n}.jpg'),(360,640)),0,0,140,140,cv2.BORDER_CONSTANT) for n in 'ABC'])]);cv2.imwrite('/tmp/th.jpg',g)
