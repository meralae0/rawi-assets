import sys;sys.path[:0]=['/home/claude/ep','/home/claude/ep/core']
import styles_demo as D, style as S, cv2, numpy as np, math, subprocess
W,H=1920,1080;E1=D.E1;INK=(105,46,20);RED=(36,28,180)
ph=lambda n:cv2.imread(f'/home/claude/ep/30/ph/t{n}.png')[2:252]
def soft(u):return u*u*(3-2*u)
def page(seed):
    p=np.full((H,W,3),(214,231,238),np.float32);p+=(D.noise(1,2.6)+D.noise(3,2.4)+D.noise(300,2.2))[...,None];fb=np.random.default_rng(5)
    for _ in range(420):
        x,y,a,l=fb.integers(0,W),fb.integers(0,H),fb.uniform(0,6.3),fb.uniform(8,26);cv2.line(p,(int(x),int(y)),(int(x+l*math.cos(a)),int(y+l*math.sin(a))),[float(v) for v in np.array((214,231,238))-fb.uniform(5,13)],1,cv2.LINE_AA)
    X,Y=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H));p*=(1-.24*np.clip(((X-.15)**2+Y**2-.25),0,1.4))[...,None];p=np.clip(p,0,255).astype(np.uint8)
    for y in range(140,1060,76):cv2.line(p,(0,y),(W,y),(220,198,176),2,cv2.LINE_AA)
    cv2.line(p,(1800,0),(1800,H),(150,150,222),3,cv2.LINE_AA)
    g=np.clip((np.arange(W)-1870)/50.,0,1)[None,:,None]*.35;return (p*(1-g)).astype(np.uint8)
PG=page(1)
def pic(n,w,vig=True):
    f=ph(n);h=int(w*f.shape[0]/f.shape[1]);q=cv2.resize(cv2.bilateralFilter(f,5,28,4),(w,h),interpolation=cv2.INTER_CUBIC).astype(np.float32)
    g=q.mean(2,keepdims=True);q=(q*.55+g*.45)*np.array([.93,.99,1.05]);q+=np.random.default_rng(n).normal(0,5,(h,w,1));q=np.clip(q,0,255).astype(np.uint8)
    q[::3]=(q[::3]*.93).astype(np.uint8);return cv2.copyMakeBorder(q,20,64,20,20,cv2.BORDER_CONSTANT,value=(226,236,240))
def tape(f,cx,cy,a):
    M=cv2.getRotationMatrix2D((cx,cy),a,1);b=np.int32(cv2.transform(np.float32([[[cx-85,cy-24],[cx+85,cy-24],[cx+85,cy+24],[cx-85,cy+24]]]),M)[0]);o=f.copy();cv2.fillPoly(o,[b],(178,214,226),cv2.LINE_AA);cv2.addWeighted(o,.62,f,.38,0,f)
def scr(f,pts,u,c,w):
    P=np.array(pts,np.float32);n=int(len(P)*u)
    if n<2:return
    m=np.zeros((H,W),np.uint8);r=np.random.default_rng(int(P[0,0]+P[0,1]));k=np.convolve(r.normal(0,1,len(P)+16),np.ones(17)/17,'valid')*4
    for i in range(n-1):cv2.line(m,tuple(int(v) for v in P[i]*8),tuple(int(v) for v in P[i+1]*8),255,int(max(2,round(w*(.85+.22*k[i])))),cv2.LINE_AA,3)
    a=cv2.GaussianBlur(m,(0,0),.7).astype(np.float32)[...,None]/255*.9;C=np.array(c,np.float32);f[:]=(f*(1-a)+(f*(C/255+.05)+C*.12)*a).clip(0,255).astype(np.uint8)
def jl(a,b,n=60,j=2.2,s=0):
    r=np.random.default_rng(s);t=np.linspace(0,1,n);w=cv2.GaussianBlur(r.normal(0,1,(n,2)).astype(np.float32),(1,0),0,sigmaY=5) if 0 else np.stack([np.convolve(r.normal(0,1,n+12),np.ones(13)/13,'valid') for _ in (0,1)],1)*j*3
    return [(a[0]+(b[0]-a[0])*q+w[i,0],a[1]+(b[1]-a[1])*q+w[i,1]) for i,q in enumerate(t)]
def L(f,a,b,u,c=INK,w=5,s=0):scr(f,jl(a,b,s=s),u,c,w)
def box(f,x,y,w,h,u,c=INK,s=0):
    p=jl((x,y),(x+w,y+4),40,s=s)+jl((x+w,y+4),(x+w-3,y+h),40,s=s+1)+jl((x+w-3,y+h),(x+3,y+h-3),40,s=s+2)+jl((x+3,y+h-3),(x,y-6),40,s=s+3);scr(f,p,u,c,5)
def arrow(f,a,b,u,c=RED,s=0):
    L(f,a,b,min(1,u*1.3),c,6,s)
    if u>.77:
        t=math.atan2(b[1]-a[1],b[0]-a[0])
        for d in (2.6,-2.6):L(f,b,(b[0]+30*math.cos(t+d),b[1]+30*math.sin(t+d)),1,c,6,s+9)
def T(f,s,z,xr,y,t,at,d=.9,c=INK):
    u=soft(E1(t,at,d))
    if u>0:
        for _ in (0,1):D.mul(f,s,'RQ',z,xr,y,c,u,.06,int(at*10))
def ph_in(f,q,cx,cy,a,t,at):
    k=soft(E1(t,at,.35))
    if k<=0:return f
    g=D.lay(f.copy(),q,cx,cy-30*(1-k),a+4*(1-k),.5);return cv2.addWeighted(g,k,f,1-k,0) if k<1 else g
def s1(t):
    f=PG.copy();f=ph_in(f,P1,560,520,-3,t,-1);tape(f,560,138,-6)
    T(f,'سبتمبر 2003 — الجولة',66,1740,206,t,.3,.9);L(f,(1740,232),(1190,236),E1(t,1.0,.4),RED,5)
    T(f,'يفتحُ بابًا… ويشرح.',84,1740,434,t,1.5);T(f,'بابًا آخر… ويشرح.',84,1740,586,t,2.7)
    T(f,'ماذا لم يقل؟',104,1740,816,t,4.3,.8,RED);scr(f,D.ell(655,640,135,105),E1(t,3.5,.6),RED,7);return f
def s2(t):
    f=PG.copy();T(f,'شارع بيتش',70,1740,206,t,.2,.7)
    L(f,(330,60),(420,1040),E1(t,.5,.6),INK,6,3);L(f,(400,60),(485,1040),E1(t,.6,.6),INK,6,11);T(f,'رسمٌ تقريبيّ',40,760,1010,t,.9,.5)
    L(f,(470,840),(1240,420),E1(t,1.3,.7),INK,5,8);T(f,'طريقٌ ترابيّ',56,1010,770,t,1.6,.6)
    c=(1330,370);scr(f,D.ell(*c,46,46),E1(t,2.1,.4),INK,6);L(f,(1310,350),(1350,392),E1(t,2.3,.15),INK,6);L(f,(1350,350),(1310,392),E1(t,2.4,.15),INK,6)
    T(f,'8631  البرج',74,1740,392,t,2.3,.8);box(f,600,440,215,140,E1(t,3.3,.6),INK,20);T(f,'8645',68,783,532,t,3.7,.5);T(f,'بيتُ المتّصل',62,1000,350,t,4.1,.7,RED)
    scr(f,D.ell(705,510,170,135),E1(t,4.7,.6),RED,8)
    if t>5.3:
        for i in range(int(14*E1(t,5.3,.8))):
            a,b=(890,490),(1270,385);q=i/14;x,y=a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q;cv2.line(f,(int(x),int(y)),(int(x+16),int(y-4)),RED,7,cv2.LINE_AA)
    T(f,'صدفة؟',116,1740,930,t,6.0,.6,RED);return f
def s3(t):
    f=PG.copy();T(f,'9 صفحات',84,1740,216,t,.2,.6);T(f,'إلى: «رهينةِ القنبلة»',60,1290,216,t,.8,.8,RED)
    X=[1500,1080,660,240];N=['البنك','تحتَ الحجر','الشريطُ البرتقاليّ','الوعاء']
    for i,(x,n) in enumerate(zip(X,N)):
        a=1.7+i*.95;box(f,x-155,400,310,190,E1(t,a,.45),INK,30+7*i);w=S.ink(n,'RQ',50,(0,0,0))[2];T(f,n,50,x+w/2,512,t,a+.25,.5)
        if i<3:arrow(f,(x-168,495),(x-252,495),E1(t,a+.6,.35),RED,50+i)
    T(f,'فارغ.',150,400,850,t,5.6,.5,RED);arrow(f,(240,610),(240,730),E1(t,5.3,.3),RED,70);T(f,'أين الصفحةُ الأخيرة؟',78,1740,860,t,6.4,.9);return f
def s4(t):
    f=PG.copy();f=ph_in(f,P4,520,520,2.5,t,-1);tape(f,520,136,5)
    T(f,'سألوه: لماذا ذكرتَ ويلز؟',74,1740,280,t,.3,1.1);L(f,(1740,312),(1130,316),E1(t,1.3,.3),INK,4)
    T(f,'«أردتُ ألّا تُضيّعوا',86,1740,510,t,2.0,.9,RED);T(f,'وقتَكم… سنتين.»',86,1740,650,t,3.0,.8,RED)
    T(f,'— روثستاين',58,1330,790,t,4.0,.5);return f
P1,P4=pic(1300,900),pic(2499,860)
SC=[(s1,6.2),(s2,7.4),(s3,8.2),(s4,6.2)]
def turn(a,b,u):
    """page tournée vers la droite (reliure à droite)"""
    k=soft(u);x=int(W*k);f=b.copy().astype(np.float32);sh=np.clip(1-(np.arange(W)-0)/1.,0,1)
    if x<W-8:
        q=cv2.resize(a,(W-x,H),interpolation=cv2.INTER_AREA).astype(np.float32);n=W-x;g=1-.38*math.sin(math.pi*k)*np.exp(-np.arange(n)/(.22*W));q*=g[None,:,None];d=np.exp(-(x-np.arange(x))/90.)*.45*math.sin(math.pi*min(1,k+.1)) if x else np.zeros(0);f[:,:x]*=(1-d)[None,:,None];f[:,x:]=q
    return f.astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='p':
        cv2.imwrite('/tmp/d30.jpg',np.vstack([cv2.resize(fn(d-.05),(1200,675),interpolation=cv2.INTER_AREA) for fn,d in SC]));sys.exit()
    o='/home/claude/ep/30/out.mp4';p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','25','-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',o],stdin=subprocess.PIPE);prev=None
    for fn,d in SC:
        n=int(d*25)
        if prev is not None:
            b=D.push(fn(0),0,d,.035)
            for i in range(14):p.stdin.write(turn(prev,b,(i+1)/15).tobytes())
        for i in range(n):f=D.push(fn(i/25),i/25,d,.035);p.stdin.write(f.tobytes())
        prev=f
    p.stdin.close();p.wait()
