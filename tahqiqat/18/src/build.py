import sys,os,json,subprocess,glob,hashlib,numpy as np,cv2
from multiprocessing import Pool
from kit import *
import gfx,cine
from plan import P,CHAP
VD='/mnt/user-data/uploads/Downloads/';INTRO='/home/claude/rawi-assets/brand/intro/Rawi_Zone_Intro_v2_complete.mp4'
SR=48000;R_=json.load(open('al.json'))
EXD={'E1':6.4,'IN':8.3,'E2':8.2,'E3':8.2,'E4':8.0,'E5':6.4,'E6':6.0,'E7':9.7}
AFTER={(1,1):'E1',(1,3):'IN',(2,3):'E2',(5,1):'E3',(5,4):'E4',(6,2):'E5',(6,5):'E6',(7,0):'E7'}
def timeline():
    pos=0;V=[];X=[]
    for L in R_:
        i=L[0][0]
        for j,(_,s,en,t) in enumerate(L):
            if (i,j) in CHAP:X.append(('chap',pos,1.6,CHAP[i,j]));pos+=1.6
            gap=min(.75,L[j+1][1]-en-.2) if j+1<len(L) else .7
            if (i,j) in AFTER:gap=.8 if (i,j)==(7,0) else .3
            if (i,j)==(5,4):gap=.45
            if (i,j)==(7,4):gap=.95
            if (i,j)==(7,len(L)-1):gap=2.2
            dur=en+.15-max(0,s-.06)+max(.1,gap);V.append((i,j,s,en,pos,dur,t));pos+=dur
            if (i,j) in AFTER:k=AFTER[i,j];X.append((k,pos,EXD[k],None));pos+=EXD[k]
    return V,X,pos
V,X,TOT=timeline()
def v2t(p,vt):
    c=[v for v in V if v[0]==p];b=c[0]
    for v in c:
        if v[2]-.45<=vt:b=v
    return b[4]+max(0,vt-max(0,b[2]-.06))
def shots():
    ev=[(v2t(p[0],p[1]),p[2],p[3:]) for p in P]+[(x[1],'X',(x[0],x[3])) for x in X]
    ev.sort(key=lambda q:q[0]);o=[]
    xs=[(x[1],x[1]+x[2]) for x in X]
    for k,(t,kind,a) in enumerate(ev):
        end=ev[k+1][0] if k+1<len(ev) else TOT
        if kind=='X':end=t+[x[2] for x in X if x[1]==t][0]
        o.append([t,end,kind,a])
    # comble: un plan voix juste apres un X commence a la fin du X
    for k in range(1,len(o)):
        if o[k-1][2]=='X':o[k][0]=o[k-1][1]
    for k in range(len(o)-1):
        if o[k][2]!='X':o[k][1]=o[k+1][0]
    return [x for x in o if x[1]-x[0]>.05]
OR='تسجيلٌ أصلي'
SRC={'WI':'rawi_e4p7nYKLyLc','QM':'rawi_QMKgQxrI1Ro.f399','QL':'rawi_QLI12hEd9rE.f399','AB':'rawi_D472K97VvZc.f136','A2':'rawi_QKceekhHjgs.f398','WC':'rawi_PDojvqht1bk.f136','BU':'rawi_f_BEVxIOQf8','B2':'rawi_961U8zqD13s.f399-sr','AI':'rawi_quE4jUiei_k','VE':'rawi_7N2QJqgaFaI','CH':'rawi_m9t9jv0cwGA','RE':'rawi_PaAuYaNf3q0','GK':'rawi__GKnZmAc4-I'}
# recadrage x,y,largeur en 1920x1080
CROP={'WI':(534,375,864),'ABC':(0,0,1560),'ABD':(0,0,1640),'DAN':(200,60,1300),'A2':(0,0,1700),'QLP':(400,130,1180),'QLB':(420,70,1200),'QMB':(560,170,1100),'QMW':(800,250,560),'PRI':(200,0,1360),'WC1':(150,0,1500),'WEN':(200,0,1300),'RIV':(250,0,1360),'GAR':(380,30,1080),'GA2':(300,0,1400),'MUG':(840,280,860),'KAM':(300,280,560),'KA1':(0,0,1400),'QLC':(300,0,1620),'KA2':(400,0,1200),'GKZ':(640,20,900),'GKW':(300,20,1300),'CHA':(0,0,1700),'CHZ':(300,0,1250),'CHF':(0,0,1920),'CHW':(0,0,1700),'CGA':(0,0,1650),'VE':(0,0,1920),'FBI':(420,0,1450),'HDP':(60,20,1700),'BUR':(824,208,1092),'TR':(645,20,690),'RE':(60,300,1120),'RI2':(250,0,1200),'CMU':(300,0,1200),'CST':(150,0,1400),'AIR':(420,60,1480)}
EXR={'E1':('WI',218,'WI'),'E2':('AB',60.7,'ABC'),'E3':('BU',128.6,'BUR'),'E4':('B2',262,'HDP'),'E5':('RE',118,'RE'),'E6':('AI',94.6,'AIR'),'E7':('VE',46.1,'VE')}
SUB={'E1':[(0,3.0,'قال: فكّرتُ في استئجارِ قاتلٍ مأجور…'),(3.0,6.4,'فكان شراءُ هذا التلفزيون لكِ أرخص')],'E2':[(0,3.4,'عدتُ إليه… زجاجُ نافذةِ السائقِ محطّم'),(3.4,6.6,'إنّه مصاب، ولا يستطيعُ أن يجيب'),(6.8,8.2,'إنّه في الداخل')],'E3':[(0.5,3.8,'معذرةً، سيّدة أدلسون؟'),(4.6,8.2,'أردتُ فقط أن أعطيَكِ هذا')],'E4':[(0,2.4,'لا أعرف… هذا التلفزيون…'),(2.9,5.6,'هذا التلفزيون… بنحوِ 5'),(6.3,8,'طلبوا منكِ 5 آلافِ دولار؟')],'E5':[(0,4.0,'لو كان لديهم أيُّ دليل…'),(4.0,6.4,'لكنّا ذهبنا إلى المطار')],'E6':[(3.2,6.0,'هل يمكنني الاتصالُ بمحاميَّ؟')],'E7':[(0,5.6,'في التهمةِ الأولى: القتلُ العمد…'),(6.6,9.7,'المتّهمةُ مذنبة')]}
LAB={'E1':'غرفةُ التحقيق، 18 يوليو 2014','E2':'مكالمةُ الطوارئ، 18 يوليو 2014','E3':'كاميرا مكتبِ التحقيقات، 19 أبريل 2016','E4':'مكالمةٌ مسجّلة، 19 أبريل 2016','E5':'كاميرا مخفيّة، 20 أبريل 2016','E6':'مطارُ ميامي، 13 نوفمبر 2023','E7':'4 سبتمبر 2025'}
def rd(f,ss,n,vf,w,h,fps=FPS):
    c=['ffmpeg','-v','quiet','-ss',f'{max(0,ss-3):.3f}','-i',f,'-ss',f'{min(ss,3):.3f}','-vf',vf+f',fps={fps}','-frames:v',str(n),'-pix_fmt','bgr24','-f','rawvideo','-']
    p=subprocess.Popen(c,stdout=subprocess.PIPE);last=None
    for i in range(n):
        b=p.stdout.read(w*h*3)
        if len(b)==w*h*3:last=np.frombuffer(b,np.uint8).reshape(h,w,3)
        if last is None:last=np.zeros((h,w,3),np.uint8)
        yield last
    p.stdout.close();p.kill();p.wait()
VIG=None
def grade(f,s=.88,c=1.08):
    global VIG
    if VIG is None:
        xx,yy=np.meshgrid(np.linspace(-1,1,W//8),np.linspace(-1,1,H//8));VIG=cv2.resize((255*(1-.32*np.clip(xx**2*.8+yy**2-.35,0,1))).astype(np.uint8),(W,H));VIG=cv2.merge([VIG]*3)
    g=cv2.merge([cv2.cvtColor(f,6)]*3);f=cv2.addWeighted(f,s,g,1-s,0);f=cv2.convertScaleAbs(f,alpha=c,beta=-8);return cv2.multiply(f,VIG,scale=1/255)
_oc={}
def ov(f,kind):
    if 'p' not in _oc:
        s=S(np.zeros((H,W,4),np.uint8));s.box(1610,34,276,74,(.78,.06,.18),None,0,10);s.sf.flush();a=s.a.copy();b=np.zeros((H,W,3),np.uint8);b[:]=a[...,:3];blit(b,spr('تحقيقات',44,WH),1748,71);m=np.repeat((a[...,3]>127)[...,None],3,2);_oc['p']=(b[30:112,1600:1890],m[30:112,1600:1890])
        l=cv2.imread('/home/claude/rawi-assets/brand/intro/src/logo2x.png');_oc['l']=cv2.resize(l,(104,int(104*l.shape[0]/l.shape[1])),interpolation=cv2.INTER_AREA)
    f=f if f.flags.writeable else f.copy();b,m=_oc['p'];r=f[30:112,1600:1890];r[m]=b[m]
    l=_oc['l'];h,w=l.shape[:2];r=f[H-h-34:H-34,36:36+w];mm=l.max(2)>18;r[mm]=l[mm];return f
def label(f,txt,sub=True,x=960,y=968):
    im=spr(txt,58,WH,'ExtraBold',5);blit(f,im,x,y);return f
_TX=None
def wood():
    global _TX
    if _TX is None:
        n=np.random.default_rng(3).normal(0,1,(H//4,W//4)).astype(np.float32);n=cv2.resize(cv2.GaussianBlur(n,(0,0),2),(W,H))*18+cv2.resize(np.random.default_rng(5).normal(0,4,(H//2,W//2)).astype(np.float32),(W,H));_TX=np.clip(np.array([30,36,42.])+n[...,None],0,255).astype(np.uint8)
    return _TX
def prt(im,t,d,ang=-1.5,z0=.8,z1=.88,cx=0):
    h,w=im.shape[:2];b=int(w*.025);im=cv2.copyMakeBorder(im,b,b,b,b,cv2.BORDER_CONSTANT,value=(228,235,238));h,w=im.shape[:2];s=min(W/w,H/h)*(z0+(z1-z0)*t/d);M=cv2.getRotationMatrix2D((w/2,h/2),ang+.4*t/d,s);M[0,2]+=W/2-w/2+cx;M[1,2]+=H/2-h/2
    m=cv2.warpAffine(np.full((h,w),255,np.uint8),M,(W,H));f=wood().copy();sh=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4)),(0,0),8),(W,H));sh=np.roll(sh,(14,12),(0,1));f=cv2.multiply(f,cv2.merge([255-(sh//4*3)]*3),scale=1/255);p=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_AREA);mm=cv2.merge([m]*3);return cv2.add(cv2.multiply(p,mm,scale=1/255),cv2.multiply(f,255-mm,scale=1/255))
def vsrc(sp,n):
    if sp[0]=='r':yield from real(sp[1],sp[2],sp[3],n);return
    f0=f'px/{sp[1]}.mp4';D=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f0],capture_output=True,text=True).stdout);d=n/FPS;ss=sp[2];q=1
    if ss+d>D-.1:ss=max(0,D-d-.15);q=min(1,(D-ss-.1)/d)
    for i,f in enumerate(rd(f0,ss,n,f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}'+(f',setpts=PTS/{q:.4f}' if q<.99 else ''),W,H)):yield grade(gfx.zoom(f,1.02+.05*i/n))
_mn=np.stack([np.clip(np.arange(256)*g,0,255).astype(np.uint8) for g in(.86,1.08,.98)],1)[:,None].reshape(1,256,3)
def real(src,ss,cr,n):
    x,y,w=CROP[cr];w=w//2*2;h=w*9//16//2*2;k=2/3 if src in('AB','A2','WC') else 1
    if k!=1:x,y,w,h=[int(v*k)//2*2 for v in(x,y,w,h)]
    vf=f'crop={w}:{h}:{x}:{y},'+('hqdn3d=2:1.5:3:3,' if src in('WI','RE','QM') else '')+f'scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6'
    for i,f in enumerate(rd(VD+SRC[src]+'.mp4',ss,n,vf,W,H)):
        f=gfx.zoom(f,1.0+.05*i/n)
        if src=='MAN':f=cv2.LUT(f,_mn)
        yield grade(f,.92 if src in('BU','AI') else .84,1.3 if src=='RE' else 1.08)
def special(kind,a,n,d,RI,col):
    T=cine.txt;c=kind if kind!='X' else 'chap'
    if c=='v':
        sp,sh=a[0],a[1]
        for i,f in enumerate(vsrc(sp,n)):
            if i not in RI:continue
            t=i/FPS;g=cine.shade(cine.vbg(f,.62,3) if sh=='B' else f,'c' if sh=='B' else sh)
            for q in a[2]:q=col(q);T(g,q[0],q[1],q[2],q[3],t,q[4],q[5])
            yield ov(cine.grain(g,i),kind)
        return
    for i in RI:
        t=i/FPS
        if c=='end':
            f=cine.ai(i,n,'gate','in',.5,.5,sh='c',tag=False);l=cv2.imread('/home/claude/rawi-assets/brand/intro/src/logo2x.png');l=cv2.resize(l,(380,int(380*l.shape[0]/l.shape[1])),interpolation=cv2.INTER_AREA);h=l.shape[0];m=cv2.merge([cv2.GaussianBlur((l.max(2)>20).astype(np.uint8)*255,(0,0),1)]*3);k=e(t,.1,.6);r=f[120:120+h,770:1150];m=cv2.convertScaleAbs(m,alpha=k);r[:]=cv2.add(cv2.multiply(l,m,scale=1/255),cv2.multiply(r,255-m,scale=1/255));T(f,'اشتركوا في القناة',120,960,780,t,.5);cine.rule(f,960,870,420,t,.9);T(f,'التحقيقُ القادمُ قريبًا',60,960,940,t,1.2,Y);yield ov(f,kind)
        elif c=='qt':
            f=cine.vbg(cine.cam(cine.base(a[0]),t/d,'in',a[1],a[2],z0=a[4] if len(a)>4 else None,z1=a[4]*1.06 if len(a)>4 else None),.62,4)
            for q in a[3]:q=col(q);T(f,q[0],q[1],q[2],q[3],t,q[4],q[5])
            yield ov(cine.grain(f,i),kind)
        else:
            num,s=a[1];bg={1:'phoneseat',2:'divorce',3:'toll',4:'paper',5:'gate'}[num];f=cine.vbg(cine.cam(cine.base(bg),t/d,'in'),.5,5);k=min(1,(d-t)/.25)
            if num:T(f,f'الفصل {num}',54,960,385,t,.05,Y)
            T(f,s,140,960,520,t,.12);cine.rule(f,960,640,520,t,.2);f=cine.grain(f,i)
            yield cv2.convertScaleAbs(f,alpha=k) if k<1 else f
def maps(m,n,d,RI):
    T=(-84.2807,30.44);M=(-80.13,25.79);lin=lambda a,b,k:a+(b-a)*k;F='florida';qt,qm=cine.px(F,*T),cine.px(F,*M)
    pts=[cine.px(F,*q) for q in[T,(-83.2,30.42),(-82.65,29.7),(-82.1,28.8),(-81.6,28.3),(-80.7,27.4),(-80.25,26.6),M]];R=cine.smooth(pts)
    for i in RI:
        t=i/FPS;u=min(1,t/d);k=u*u*(3-2*u)
        if m=='tal':
            f,Hm,h=cine.mapf(F,lin(1950,qt[0]+60,k),lin(1080,qt[1]+60,k),lin(.52,1.2,k),lin(.2,.5,k),lin(.05,0,u));cine.pin(f,cine.prj(Hm,qt),t,1.0,'تَالَاهَاسِي',size=96,dy=-160)
        else:
            rt=m=='rt';p=cl((t-.5)/(d*.6));p=p*p*(3-2*p);cx=(qt[0]+qm[0])/2;cy=(qt[1]+qm[1])/2
            f,Hm,h=cine.mapf(F,cx+lin(-60,60,k),cy,lin(.50,.56,k) if m!='mv2' else lin(.57,.51,k),lin(.30,.20,k),lin(.08,-.03,u),route=R,p=p)
            cine.pin(f,cine.prj(Hm,qt),t,.1,'تَالَاهَاسِي',size=80,dy=-140);cine.pin(f,cine.prj(Hm,qm),t,.5+d*.5,'ميامي',size=80,dx=-190,dy=30)
            if rt:cine.txt(f,'أكثر من',80,520,470,t,1.1);cine.txt(f,'700 كم',200,520,640,t,1.3,Y)
        yield ov(cine.grain(f,i),'m')
def frames(sh,idx,only=None):
    t0,t1,kind,a=sh;n=round(t1*FPS)-round(t0*FPS);d=n/FPS;I=range(n)
    CY={'Y':Y};col=lambda q:(q[0],q[1],q[2],q[3],q[4],Y if len(q)>5 else WH)
    RI=I if only is None else only
    if kind=='a':
        kw=dict(a[4]);kw['tx']=[col(q) for q in kw.get('tx',[])]
        for i in RI:yield ov(cine.ai(i,n,a[0],a[1],a[2],a[3],**kw),kind)
        return
    if kind in('v','qt','end') or (kind=='X' and a[0]=='chap'):
        yield from special(kind,a,n,d,RI,col);return
    if kind=='m':
        yield from maps(a[0],n,d,RI);return
    if kind=='r' or (kind=='X' and a[0] in EXR):
        src,ss,cr=(a[0],a[1],a[2]) if kind=='r' else EXR[a[0]];sub=SUB[a[0]] if kind=='X' else [];x=None
        for i,g in enumerate(real(src,ss,cr,n)):
            if i not in RI:continue
            if kind=='X':
                t=i/FPS;blit(g,spr(OR,40,Y,'ExtraBold',4),230,70)
                if a[0] in LAB and t<4:blit(g,spr(LAB[a[0]],46,WH,'ExtraBold',4),960,70)
                for p,q,s in sub:
                    if p<=t<q:blit(g,spr(s,66,WH,'ExtraBold',6),960,985)
            yield ov(g,kind)
        return
    if kind=='clip':
        f0=f'px/{a[0]}.mp4';D=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f0],capture_output=True,text=True).stdout);sp=a[2];ss=a[1]
        if ss+d*sp>D:ss=max(0,D-d*sp-.1);sp=min(sp,(D-ss-.08)/d)
        for i,f in enumerate(rd(f0,ss,n,f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setpts=(PTS-STARTPTS)/{sp:.4f}' if ss<3 and False else f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}'+(f',setpts=PTS/{sp:.4f}' if abs(sp-1)>.01 else ''),W,H)):
            if only is not None and i not in only:continue
            z=1.02+.04*i/n;yield ov(grade(gfx.zoom(f,z)),kind)
        return
    if kind=='X' and a[0]=='IN':
        for i,f in enumerate(rd(INTRO,0,n,'null',W,H)):
            if only is None or i in only:yield f
        return
    raise Exception(kind)
SH=shots()
def key(k):
    s=SH[k];return hashlib.md5((repr([round(s[1]*FPS)-round(s[0]*FPS),s[2],s[3]])+open('build.py').read()+open('kit.py').read()+(open('cine.py').read() if s[2] in('a','m','v','qt','end') or s[3][0]=='chap' else '')).encode()).hexdigest()[:12]
def render(k):
    o=f'seg/{key(k)}.mp4'
    if os.path.exists(o):return o
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-g','60','-threads','1',o+'.t.mp4'],stdin=subprocess.PIPE)
    for f in frames(SH[k],k):p.stdin.write(np.ascontiguousarray(f).tobytes())
    p.stdin.close();p.wait();os.rename(o+'.t.mp4',o);return o
def thumb(k):
    s=SH[k];n=round(s[1]*FPS)-round(s[0]*FPS);cv2.setNumThreads(1)
    try:return [cv2.resize(f,(480,270),interpolation=cv2.INTER_AREA) for f in frames(s,k,{int(n*.3),int(n*.88)} if s[2] in('r','clip','v') or s[3][0]!='chap' else [int(n*.3),int(n*.88)])]
    except Exception as x:
        import traceback;traceback.print_exc();return [np.zeros((270,480,3),np.uint8)]*2
if __name__=='__main__':
    os.makedirs('seg',exist_ok=True);print('total',TOT,len(SH))
    if sys.argv[1]=='p':
        IDX=[k for k,s in enumerate(SH) if s[3][:1]!=('IN',)]
        with Pool(2) as p:T=p.map(thumb,IDX,chunksize=2)
        o=[]
        for k,t in zip(IDX,T):
            c=np.hstack((t+t)[:2]);cv2.putText(c,f'{k} {SH[k][0]:.0f}s {SH[k][1]-SH[k][0]:.1f}',(6,16),0,.45,(0,255,255),1);o.append(c)
        while len(o)%3:o.append(o[0]*0)
        R=[np.hstack(o[i:i+3]) for i in range(0,len(o),3)];m=(len(R)+2)//3
        for i in range(3):cv2.imwrite(f'pv{i}.jpg',np.vstack(R[i*m:(i+1)*m]))
    else:
        cv2.setNumThreads(1)
        with Pool(2) as p:F=p.map(render,range(len(SH)),chunksize=1)
        open('list.txt','w').write(''.join(f"file '{f}'\n" for f in F));print('ok')
