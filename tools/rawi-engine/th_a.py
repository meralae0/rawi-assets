import sys;sys.path[:0]=['/home/claude/ep/core']
from thumb import *
Y=(255,212,0)
def two(n,bg,c,x,y,w,a,b,cx,ag=0,sz=(190,215),mw=720):
    cv=pil(bg);put(cv,stroke(c,9),x,y,w);tag(cv,1252,24);T(cv,a,sz[0],cx,250,ang=0,mw=mw);T(cv,b,sz[1],cx,475,Y,18,-2,mw=mw);save(cv,f'{n}/out/mini.jpg')
def cov(n,bg,c,x,y,w,a,b):
    cv=pil(bg);put(cv,stroke(c,12),x,y,w);tag(cv,650,110,size=60);T(cv,a,230,540,420,mw=980);T(cv,b,260,540,690,Y,20,-2,mw=980);save(cv,f'{n}/out/cover.jpg')
# 19
f=pop(fr('rawi_R0TfH54cq3M.mp4',643),1.25,1.12,2);c=cut(f).crop((860,0,1500,1080));c=c.crop(c.getbbox())
b=fr('rawi_R0TfH54cq3M.mp4',886,(.05,0,.9,.9));B=vig(tint(pop(cv2.GaussianBlur(b,(0,0),3),.7,.9,-10),(40,10,120),.42),.6)
print('19',c.size)
two(19,fill(B,1280,720),c,-10,8,660,'لم يصدّقْها','أحد!',945,mw=600);cov(19,fill(B,1080,1920,1,.4),c,60,830,960,'لم يصدّقْها','أحد!')
# 20
f=pop(fr('rawi_jqeOxhQrh9k.mp4',164,(.05,0,.72,1)),1.2,1.1,0);ca=lambda w,a:card(f[:,int(f.shape[1]*.16):int(f.shape[1]*.84)],w,a)
b=pop(fr('/home/claude/ep/px/p39018603.mp4',2),1.2,1.15,0);b=vig(b,.45)
cv=pil(fill(b,1280,720,1.0,.5,.35));q=ca(460,-5);put(cv,q,690,150,q.width);tag(cv,1252,24);T(cv,'أكلَه',170,330,130,mw=560);T(cv,'تمساح؟',210,340,600,Y,18,-2,mw=640);save(cv,'20/out/mini.jpg')
cv=pil(fill(b,1080,1920,1.0,.18,.5));q=ca(700,-4);put(cv,q,150,1080,q.width);tag(cv,650,110,size=60);T(cv,'أكلَه',230,540,420);T(cv,'تمساح؟',260,540,690,Y,20,-2,mw=980);save(cv,'20/out/cover.jpg')
# 21
f=pop(fr('rawi_O6Gc38ib1qo.mp4',8.6,(.30,0,.42,1)),1.2,1.12,0,up=1.6);c=cut(f);print('21',c.size,c.getbbox())
b=pop(fr('rawi_O6Gc38ib1qo.mp4',92,(.08,0,.7,1)),1.3,1.1,-8);bb=vig(tint(b,(120,50,10),.18),.4)
cv2.imwrite('/tmp/c21.png',np.array(c)[...,[2,1,0,3]])
bal=cut(b);bal=bal.crop(bal.getbbox());sky=vig(fill(pop(cv2.GaussianBlur(fr('rawi_O6Gc38ib1qo.mp4',68,(0,.1,.8,.6)),(0,0),6),1.4,.85,-20),1280,720),.6)
cv=pil(sky);put(cv,bal,640,20,470);c2=c.crop((0,int(c.height*.0),c.width,c.height));put(cv,stroke(c2,9),-30,-8,640);tag(cv,1252,24);T(cv,'أينَ',150,1130,400,mw=500);T(cv,'الطفل؟',210,930,600,Y,18,-2,mw=640);save(cv,'21/out/mini.jpg')
cv=pil(vig(fill(sky,1080,1920),.5));put(cv,bal,190,790,560);q=card(pop(fr('rawi_O6Gc38ib1qo.mp4',8.6,(.24,0,.5,1)),1.2,1.12),700,4);put(cv,q,110,1120,q.width);tag(cv,650,110,size=60);T(cv,'أينَ',230,540,420);T(cv,'الطفل؟',260,540,680,Y,20,-2,mw=980);save(cv,'21/out/cover.jpg')
R=[cv2.resize(cv2.imread(f'{n}/out/mini.jpg'),(960,540)) for n in (19,20,21)]+[cv2.copyMakeBorder(cv2.resize(cv2.imread(f'{n}/out/cover.jpg'),(304,540)),0,0,8,8,cv2.BORDER_CONSTANT) for n in (19,20,21)]
g=np.zeros((1080,1920,3),np.uint8);g[:540,:960]=R[0];g[:540,960:]=R[1];g[540:,:960]=R[2];g[540:,960:]=np.hstack(R[3:]);cv2.imwrite('/tmp/th.jpg',g)
