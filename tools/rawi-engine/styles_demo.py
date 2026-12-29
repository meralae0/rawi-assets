import sys;sys.path[:0]=['/home/claude/ep/core']
import cv2,numpy as np,subprocess,math,style as S
S._f.clear()
W,H=1920,1080;R=np.random.default_rng(2)
def noise(s,a):return cv2.resize(R.normal(0,1,(H//s+2,W//s+2)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*a
def paper(c,v=.35):
    n=noise(1,3.2)+noise(4,3)+noise(60,6)+noise(240,7);x,y=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H));k=1-v*np.clip(x**2+y**2-.3,0,1.5)
    return np.clip((np.array(c,np.float32)+n[...,None])*k[...,None],0,255).astype(np.uint8)
def desk():
    b=subprocess.run(['ffmpeg','-v','quiet','-ss','4','-i','/home/claude/ep/29/s/p5302853.mp4','-frames:v','1','-vf','scale=1920:1080','-pix_fmt','bgr24','-f','rawvideo','-'],capture_output=True).stdout;f=np.frombuffer(b,np.uint8).reshape(H,W,3);return cv2.convertScaleAbs(cv2.GaussianBlur(f,(0,0),14),alpha=.38)
def lay(f,p,cx,cy,ang,sh=.6):
    h,w=p.shape[:2];M=cv2.getRotationMatrix2D((w/2,h/2),ang,1);M[:,2]+=(cx-w/2,cy-h/2);m=cv2.warpAffine(np.full((h,w),255,np.uint8),M,(W,H),flags=cv2.INTER_AREA);M2=M.copy();M2[:,2]+=(10,18);s=cv2.GaussianBlur(cv2.warpAffine(np.full((h,w),255,np.uint8),M2,(W,H)),(0,0),18);f=(f*(1-sh*s[...,None]/255.));q=cv2.warpAffine(p,M,(W,H),flags=cv2.INTER_LINEAR);a=m[...,None]/255.;return (f*(1-a)+q*a).astype(np.uint8)
ship=cv2.imread('/home/claude/ep/29/ph/ship.jpg')
def photo(w,tone):
    h=int(w*ship.shape[0]/ship.shape[1]);p=cv2.resize(ship,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32);g=p.mean(2,keepdims=True);p=p*.25+g*.75;p=np.clip(p*np.array(tone),0,255).astype(np.uint8);return cv2.copyMakeBorder(p,18,18,18,18,cv2.BORDER_CONSTANT,value=(228,236,240))
def mul(f,s,n,z,xr,y,c,u=1.,wob=0,seed=0):
    """encre (multiplie le papier) ; u = part écrite, de droite à gauche"""
    I=S.ink(s,n,z,(0,0,0));a=I[1].copy()[...,0];h,w=a.shape;b,p=I[3],I[4]
    if u<1:
        x=np.arange(w)[None];e=w-p-(w-2*p)*u;a*=np.clip((x-e)/14,0,1)
    if wob:a*=np.clip(.82+cv2.resize(np.random.default_rng(seed).normal(0,1,(h//5+2,w//5+2)).astype(np.float32),(w,h))*wob,.35,1)
    x0=int(xr-I[2]-p);y0=int(y-b);r=f[max(0,y0):y0+h,max(0,x0):x0+w];a=a[max(0,-y0):,max(0,-x0):][:r.shape[0],:r.shape[1],None];r[:]=(r*(1-a)+np.array(c)*a*.9+r*a*.1).astype(np.uint8);return I[2]
E1=lambda t,a,d:max(0,min(1,(t-a)/d))
def scribble(f,pts,u,c,w):
    P=np.array(pts,np.float32);n=max(2,int(len(P)*u));
    if u>0:cv2.polylines(f,[np.int32(P[:n]*8)],False,c,w,cv2.LINE_AA,3)
def ell(cx,cy,a,b):return [(cx+(a+6*math.sin(3*q))*math.cos(q-1.2)*(1+.012*q),cy+(b+4*math.cos(2*q))*math.sin(q-1.2)*(1+.015*q)) for q in np.linspace(0,7.1,120)]
def push(f,t,d,z=.05):
    k=1.02+z*t/d;return cv2.warpAffine(f,np.float32([[k,0,W/2*(1-k)],[0,k,H/2*(1-k)]]),(W,H),flags=cv2.INTER_LINEAR)
dk=desk()
# A : rapport dactylographié
pa=paper((196,216,226),.18)[:1000,:1180].copy();[cv2.circle(pa,(40,y),13,(60,70,80),-1,cv2.LINE_AA) for y in (180,500,820)]
baseA=lay(dk.copy(),pa,1190,560,-1.3);phA=photo(760,(.86,.95,1.0))
def A(t,d):
    p=pa.copy();L=[('ملفّ رقم 29',54,150,.2),('الأوّل من أكتوبر 2015',44,260,.9),('الساعة 6:13 صباحًا',44,335,1.6),('السفينة: إلْ فارو',44,410,2.3),('على متنها: 33 شخصًا',44,485,3.0),('نهاية التسجيل: 7:39',44,560,3.7)];cv2.line(p,(120,185),(1090,185),(60,60,64),3)
    for i,(s,z,y,at) in enumerate(L):
        n=int(len(s)*E1(t,at,.6));
        if n:
            w=mul(p,s[:n],'KM',z,1090,y,(44,38,40),1,.22,i)
            if n<len(s):cv2.rectangle(p,(int(1090-w-26),y-34),(int(1090-w-8),y+6),(44,38,40),-1)
    f=lay(dk.copy(),p,1190,560,-1.3);f=lay(f,phA,470,430,4.5)
    k=E1(t,4.3,.18)
    if k>0:
        st=np.zeros((230,560,3),np.uint8);G=np.full((H,W,3),255,np.uint8);g=G[:230,:560];cv2.rectangle(g,(12,12),(548,218),(40,30,175),9);I=S.ink('تحقيق','AM',130,(.69,.12,.16));S.put(G,I,280-I[2]/2,155);n=cv2.resize(np.random.default_rng(7).random((60,140)).astype(np.float32),(560,230));m=((255-g.min(2))/255.)*np.where(n>.2,.85,.25);z=1+.5*(1-k);M=cv2.getRotationMatrix2D((280,115),9,z);M[:,2]+=(900-280,900-115);mm=cv2.warpAffine(m.astype(np.float32),M,(W,H))[...,None]*k;f=(f*(1-mm)+np.array([40,30,175])*mm).astype(np.uint8)
    return f
# B : carnet manuscrit au stylo
pb=paper((214,232,238),.15)[:1040,:1240].copy()
for y in range(150,1040,74):cv2.line(pb,(0,y),(1240,y),(222,196,170),2)
cv2.line(pb,(1120,0),(1120,1040),(150,150,225),3)
def B(t,d):
    p=pb.copy();ink=(120,52,22)
    for i,(s,z,y,at,c) in enumerate([('ليلةُ الأوّل من أكتوبر 2015',74,214,.2,ink),('ثلاثةُ اتّصالاتٍ بالقبطان…',74,362,1.2,ink),('1:20  –  11:13  –  11:05',70,510,2.2,ink),('والجوابُ واحد: أكملوا!',78,658,3.1,ink),('لماذا؟',130,880,4.2,(38,30,190))]):mul(p,s,'RQ',z,1080,y,c,E1(t,at,.85),.05,i)
    scribble(p,[(560+x,540+5*math.sin(x/40)) for x in range(520,-1,-8)],E1(t,3.0,.35),(38,30,190),5);scribble(p,ell(930,840,200,105),E1(t,4.9,.6),(38,30,190),6)
    f=lay(dk.copy(),p,1160,560,1.2);f=lay(f,photo(700,(.95,.97,1.0)),420,380,-5);scribble(f,ell(620,330,95,70),E1(t,2.4,.5),(38,30,200),6);return f
# C : carnet d'explorateur
sat=cv2.imread('/home/claude/ep/29/sat/bh.png');c0=cv2.resize(sat,(W,H));g=cv2.cvtColor(c0,6);land=((c0[...,1].astype(int)+c0[...,2].astype(int)-c0[...,0].astype(int)*1.0)>28).astype(np.uint8);land=cv2.morphologyEx(land,cv2.MORPH_OPEN,np.ones((5,5)));pc=paper((150,190,212),.42)
edge=cv2.morphologyEx(land,cv2.MORPH_GRADIENT,np.ones((3,3)));f0=pc.astype(np.float32);f0*=(1-.22*cv2.GaussianBlur(land.astype(np.float32),(0,0),2))[...,None]
for r_,a_ in ((14,.16),(28,.10),(44,.07)):
    q=cv2.dilate(land,cv2.getStructuringElement(2,(2*r_+1,2*r_+1)));q=cv2.morphologyEx(q,cv2.MORPH_GRADIENT,np.ones((3,3)));f0*=(1-a_*2*q)[...,None]
f0*=(1-.7*cv2.GaussianBlur(edge.astype(np.float32),(0,0),.8))[...,None];mapC=f0.clip(0,255).astype(np.uint8);BR=(38,58,84)
def rose(f,cx,cy,r):
    for k in range(16):
        a=k*math.pi/8;l=r if k%4==0 else r*.62 if k%2==0 else r*.4;p=(cx+l*math.sin(a),cy-l*math.cos(a));b=a+math.pi/16;q=(cx+r*.16*math.sin(b),cy-r*.16*math.cos(b));cv2.fillPoly(f,[np.int32([(cx,cy),p,q])],BR,cv2.LINE_AA);cv2.line(f,(cx,cy),(int(p[0]),int(p[1])),BR,2,cv2.LINE_AA)
    cv2.circle(f,(cx,cy),int(r*.72),BR,2,cv2.LINE_AA);cv2.circle(f,(cx,cy),int(r*.78),BR,2,cv2.LINE_AA)
def XY(lo,la):
    y=lambda q:math.log(math.tan((90+q)*math.pi/360))*6378137;return ((lo*111319.49+9832990)/3413334*W,(3696378-y(la))/1763556*(H*1984/2160)+H*88/2160)
RT=[XY(*q) for q in [(-81.4,30.35),(-80.6,30.2),(-78.96,28.9),(-76.26,26.2),(-75.05,24.59),(-74.67,23.93),(-73.91,23.38)]]
def C(t,d):
    f=mapC.copy();rose(f,1640,300,150);L=np.array(RT);s=np.r_[0,np.cumsum(np.hypot(*np.diff(L,axis=0).T))];n=int(s[-1]/26);u=E1(t,.8,2.6)
    for i in range(int(n*u)):
        q=i/n*s[-1];x,y=np.interp(q,s,L[:,0]),np.interp(q,s,L[:,1]);x2,y2=np.interp(q+13,s,L[:,0]),np.interp(q+13,s,L[:,1]);cv2.line(f,(int(x),int(y)),(int(x2),int(y2)),(36,28,150),7,cv2.LINE_AA)
    k=E1(t,3.4,.3);x,y=RT[-1]
    if k>0:scribble(f,[(x-26,y-26),(x+26,y+26)],k,(36,28,150),10);scribble(f,[(x+26,y-26),(x-26,y+26)],E1(t,3.6,.2),(36,28,150),10)
    mul(f,'جاكسونفيل','RQ',70,RT[0][0]+300,RT[0][1]+10,BR,E1(t,.3,.6),.1);mul(f,'هنا اختفت «إلْ فارو»','RQ',84,x+640,y-20,(36,28,150),E1(t,3.8,.9),.1);mul(f,'رحلةٌ بلا عودة','AM',104,1290,150,BR,E1(t,.1,.9),.08);f=lay(f,photo(520,(.72,.88,1.0)),1500,850,-3,.45);return f
if __name__=='__main__':
    o='/home/claude/ep/29/out/idees-de-styles.mp4';p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','25','-i','-','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',o],stdin=subprocess.PIPE);D=6.4;prev=None;T=[]
    for fn in (A,B,C):
        for i in range(int(D*25)):
            f=push(fn(i/25,D),i/25,D)
            if prev is not None and i<14:u=(i+1)/15;f=cv2.addWeighted(prev,1-u,f,u,0)
            p.stdin.write(f.tobytes())
        prev=f;T.append(cv2.resize(f,(1100,619),interpolation=cv2.INTER_AREA))
    p.stdin.close();p.wait();cv2.imwrite('/tmp/id.jpg',np.vstack(T))
