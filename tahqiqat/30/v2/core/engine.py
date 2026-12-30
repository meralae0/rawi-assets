"""Moteur Rawi (تحقيقات). Dossier d'épisode : script.py, al.json, plan.py (P, CHAP, AFTER, EX, SRC, MAPS), ai/*.jpg, sat/*.jpg
python3 engine.py p  -> planches pv*.jpg ; r -> rendu ; a -> audio ; m -> assemblage ; s -> srt"""
import sys,os,json,subprocess,hashlib,re
sys.path[:0]=['.','/home/claude/ep/core']
import numpy as np,cv2
from multiprocessing import Pool
from kit import *
import cine,style as ST_
cine.S=ST_;cine.txt=ST_.label
from align import DIA
import plan as PL
if getattr(PL,'STYLE',None):
    import importlib;ST_=importlib.import_module(PL.STYLE);cine.S=ST_;cine.txt=ST_.label
MC=__import__('style_carnet') if getattr(PL,'CARNET',0) or getattr(PL,'STYLE',None) else None
from plan import P,CHAP,AFTER,EX,SRC
cine.MB.update(getattr(PL,'MB',{}))
RA='/home/claude/rawi-assets/';VD='/mnt/user-data/uploads/Downloads/';INTRO=RA+'brand/intro/Rawi_Zone_Intro_v2_complete.mp4'
SR=48000;AL={int(k):v for k,v in json.load(open('al.json')).items()};INL=8.3
nd=lambda s:DIA.sub('',s)
GAPX=getattr(PL,'GAP',{})
def timeline():
    pos=0;V=[];X=[]
    for p in sorted(AL):
        if getattr(PL,'ONLY',None) and p not in PL.ONLY:continue
        L=AL[p]
        for j,(f,ws) in enumerate(L):
            if (p,j) in CHAP:X.append(('chap',pos,1.6,CHAP[p,j]));pos+=1.6
            s,en=ws[0][1],ws[-1][2];nx=L[j+1][1][0][1] if j+1<len(L) else None
            gap=min(.7,nx-en-.1) if nx else .65
            if (p,j) in AFTER:gap=.3
            gap=GAPX.get((p,j),gap);a=max(0,s-.07);dur=en+.12-a+max(.08,gap)
            V.append(dict(p=p,j=j,f=f,a=a,b=en+.12,pos=pos,dur=dur,ws=[(w,x-a+pos,y-a+pos) for w,x,y in ws]));pos+=dur
            for k in AFTER.get((p,j),'').split():
                d=INL if k=='IN' else EX[k]['d'];X.append((k,pos,d,None));pos+=d
    return V,X,pos
V,X,TOT=timeline();VI={(v['p'],v['j']):v for v in V}
def cue(p,j,c):
    v=VI[p,j]
    if c in('',0,None):return v['pos']
    if isinstance(c,(int,float)):return v['pos']+c
    N=lambda x:re.sub('[أإآ]','ا',nd(x)).replace('ة','ه').replace('ى','ي').replace('ؤ','و').replace('ئ','ي');n=N(c)
    for w,a,b in v['ws']:
        if n in N(w):return a-.06
    raise Exception(f'mot introuvable {p},{j}: {c} / {[nd(w[0]) for w in v["ws"]]}')
def shots():
    ev=[(cue(*q[:3]),q[3],q[4:]) for q in P]+[(x[1],'X',(x[0],x[3])) for x in X];ev.sort(key=lambda q:q[0]);o=[]
    xe={x[1]:x[2] for x in X}
    for k,(t,kind,a) in enumerate(ev):
        end=ev[k+1][0] if k+1<len(ev) else TOT
        if kind=='X':end=t+xe[t]
        o.append([t,end,kind,a])
    for k in range(1,len(o)):
        if o[k-1][2]=='X':o[k][0]=o[k-1][1]
    for k in range(len(o)-1):
        if o[k][2]!='X':o[k][1]=o[k+1][0]
    return [x for x in o if x[1]-x[0]>.05]
_pr={}
def probe(f):
    if f not in _pr:
        r=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height:format=duration','-of','json',f],capture_output=True,text=True).stdout;j=json.loads(r);_pr[f]=(j['streams'][0]['width'],j['streams'][0]['height'],float(j['format']['duration']))
    return _pr[f]
PREV=None
def rd(f,ss,n,vf,w=W,h=H):
    if PREV is not None:
        q=re.search(r'/([\d.]+)$',vf) if 'setpts' in vf else None;q=float(q[1]) if q else 1;last=np.zeros((h,w,3),np.uint8)
        for i in range(n):
            if i in PREV:
                b=subprocess.run(['ffmpeg','-v','quiet','-ss',f'{ss+i/FPS*q:.3f}','-i',f,'-an','-vf',vf.split(',setpts')[0],'-frames:v','1','-pix_fmt','bgr24','-f','rawvideo','-'],capture_output=True).stdout
                if len(b)==w*h*3:last=np.frombuffer(b,np.uint8).reshape(h,w,3)
            yield last
        return
    if 'setpts=(PTS' in vf:
        c=['ffmpeg','-v','quiet','-threads','2','-ss',f'{ss:.3f}','-i',f,'-an','-vf',vf+f',fps={FPS}','-frames:v',str(n),'-pix_fmt','bgr24','-f','rawvideo','-']
    else:c=['ffmpeg','-v','quiet','-threads','2','-ss',f'{max(0,ss-1):.3f}','-i',f,'-ss',f'{min(ss,1):.3f}','-an','-vf',vf+f',fps={FPS}','-frames:v',str(n),'-pix_fmt','bgr24','-f','rawvideo','-']
    p=subprocess.Popen(c,stdout=subprocess.PIPE);last=None
    for i in range(n):
        b=p.stdout.read(w*h*3)
        if len(b)==w*h*3:last=np.frombuffer(b,np.uint8).reshape(h,w,3)
        if last is None:last=np.zeros((h,w,3),np.uint8)
        yield last
    p.stdout.close();p.kill();p.wait()
VIG=None
def grade(f,s=.86,c=1.08):
    global VIG
    if VIG is None:
        xx,yy=np.meshgrid(np.linspace(-1,1,W//8),np.linspace(-1,1,H//8));VIG=cv2.merge([cv2.resize((255*(1-.32*np.clip(xx**2*.8+yy**2-.35,0,1))).astype(np.uint8),(W,H))]*3)
    g=cv2.merge([cv2.cvtColor(f,6)]*3);f=cv2.addWeighted(f,s,g,1-s,0);f=cv2.convertScaleAbs(f,alpha=c,beta=-8 if c<1.2 else 0);return cv2.multiply(f,VIG,scale=1/255)
_oc={}
def ov(f):
    if 'p' not in _oc:
        im=Image.new('RGBA',(1160,320),(0,0,0,0));ImageDraw.Draw(im).rounded_rectangle([20,16,20+1104,16+296],40,fill=(200,15,46,255));im=im.resize((290,80),Image.LANCZOS);a=np.array(im).astype(np.float32);al=a[...,3:]/255;_oc['p']=(a[...,2::-1]*al,al)
        l=cv2.imread(RA+'brand/intro/src/logo2x.png');_oc['l']=cv2.resize(l,(104,int(104*l.shape[0]/l.shape[1])),interpolation=cv2.INTER_AREA)
    f=f if f.flags.writeable else f.copy();blit(f,_oc['p'],1748,71);blit(f,spr('تحقيقات',44,WH),1748,71)
    l=_oc['l'];h,w=l.shape[:2];r=f[H-h-34:H-34,36:36+w];mm=l.max(2)>18;r[mm]=l[mm];return f
_sc={}
def scenes(f):
    """coupes de plan de la source (cache)"""
    if f not in _sc:
        from cuts import cuts;_sc[f]=cuts(f)
    return _sc[f]
def fit(f,ss,d):
    """cale le plan dans la scène qui contient ss : (début, vitesse)"""
    D_=probe(f)[2];ss=min(ss,max(0,D_-min(d,D_)-.2));C=[0]+scenes(f)+[probe(f)[2]];a=max(c for c in C if c<=ss+.12);b=min(c for c in C if c>ss+.12)
    a+=.05;b-=.07;L=b-a
    if L<=.3:return ss,1
    ss=max(a,ss)
    if ss+d<=b:return ss,1
    if L>=d:return b-d,1
    q=L/d;return a,max(q,.42)
_hc=None
def facex(f,ss,d,w,x0):
    """centre le recadrage (largeur w) sur le visage le plus grand du plan"""
    global _hc
    import pickle
    k=f'/home/claude/ep/cuts2/fx_'+hashlib.md5(f'{f}{ss:.2f}{d:.2f}{w}'.encode()).hexdigest()[:12]
    if os.path.exists(k):r=open(k).read()
    else:
        if _hc is None:_hc=cv2.CascadeClassifier('/home/claude/ep/models/h.xml')
        o=[]
        for u in (.15,.5,.85):
            b=subprocess.run(['ffmpeg','-v','quiet','-ss',f'{ss+d*u:.2f}','-i',f,'-frames:v','1','-vf','scale=640:360','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout
            if len(b)==230400:
                q=_hc.detectMultiScale(np.frombuffer(b,np.uint8).reshape(360,640),1.1,6,minSize=(50,50))
                if len(q):
                    a=[(x+c/2)/640 for x,y,c,h in q if h*h>=.45*max(t[2]*t[3] for t in q)];o.append((min(a)+max(a))/2)
        r=str(float(np.median(o))) if len(o)>=2 else 'n';open(k,'w').write(r)
    return x0 if r=='n' else max(0,min(1-w,float(r)-w/2))
def real(src,ss,cr,n,z=.05,snap=True):
    fn,dc,*o=SRC[src];f=VD+fn if '/' not in fn else fn;w0,h0,D=probe(f);x,y,w=cr or dc
    if o and o[0].get('af') and cr is None:
        s1,q1=fit(f,ss,n/FPS) if snap else (ss,1);x=facex(f,s1,n/FPS*q1,w,x)
    cw=int(w0*w)//2*2;ch=min(h0//2*2,cw*9//16//2*2);cx=int(w0*x)//2*2;cy=int(h0*y)//2*2;cx=max(0,min(cx,w0-cw));cy=max(0,min(cy,h0-ch))
    opt=o[0] if o else {};vf=f'crop={cw}:{ch}:{cx}:{cy},'+('hqdn3d=2:1.5:3:3,' if opt.get('dn') else '')+f'scale={W}:{H}:flags=bicubic,unsharp=5:5:0.6'
    ss=min(ss,max(0,D-n/FPS-.1));q=1
    if snap:ss,q=fit(f,ss,n/FPS)
    if q<.995:vf+=f',setpts=(PTS-STARTPTS)/{q:.4f}'
    for i,g in enumerate(rd(f,ss,n,vf)):
        if PREV is not None and i not in PREV:yield g;continue
        yield grade(zoom(g,1.0+z*i/max(1,n)),opt.get('s',.86),opt.get('c',1.08))
def col(q):return (q[0],q[1],q[2],q[3],q[4],Y if len(q)>5 and q[5]=='Y' else WH)
def photo(name,i,n,mv='in',fx=.5,fy=.5,z0=1.0,z1=1.1):
    """photo réelle plein cadre (fond flou si vertical)"""
    k='ph'+name
    if k not in _oc:
        im=cv2.imread(f'ph/{name}.jpg');h,w=im.shape[:2]
        if w/h<1.5:
            bg=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(480,270)),(0,0),12),(2112,1188));bg=cv2.convertScaleAbs(bg,alpha=.45);s=1188/h;q=cv2.resize(im,(int(w*s),1188),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC);x=(2112-q.shape[1])//2;bg[:,x:x+q.shape[1]]=q;im=bg
        else:
            s=max(2112/w,1188/h);im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
        _oc[k]=im
    u=i/max(1,n-1);return grade(cine.cam(_oc[k],u,mv,fx,fy,z0*1.02,z1*1.02))
def under(sp,n,snap=True):
    k=sp[0]
    if k=='r':yield from real(sp[1],sp[2],sp[3] if len(sp)>3 else None,n,snap=snap)
    elif k=='a':
        a=list(sp[1:])+['in',.5,.5][len(sp)-2:]
        for i in range(n):yield cine.cam(cine.base(a[0]),i/n,a[1],a[2],a[3])
    elif k=='ph':
        for i in range(n):yield photo(sp[1],i,n,*sp[2:])
def frames(sh,only=None):
    t0,t1,kind,a=sh;n=max(1,round(t1*FPS)-round(t0*FPS));d=n/FPS;RI=range(n) if only is None else only;T=cine.txt
    if kind=='a':
        kw=dict(a[4]) if len(a)>4 else {};b=list(a[:4])+['in',.5,.5][len(a[:4])-1:];kw['tx']=[col(q) for q in kw.get('tx',[])]
        for i in RI:yield ov(cine.ai(i,n,b[0],b[1],b[2],b[3],**kw))
    elif kind=='r':
        for i,g in enumerate(real(a[0],a[1],a[2] if len(a)>2 else None,n)):
            if i in RI:
                if len(a)>3:blit(g,spr('إعادة تمثيل',30,(.86,.87,.9),'Bold',3),140,62,.85)
                yield ov(g)
    elif kind=='ph':
        for i in RI:yield ov(photo(a[0],i,n,*a[1:]))
    elif kind=='t':   # (source, (type, textes…)) : habillage documentaire
        for i,g in enumerate(under(a[0],n)):
            if i not in RI:continue
            t=i/FPS;g=ST_.grad(g,cine.kit.e(t,0,.5));ST_.KIND[a[1][0]](g,t,d,*a[1][1:]);yield ov(cine.grain(g,i))
    elif kind=='m':
        for i in RI:yield ov(cine.grain(PL.maps(a[0],i/FPS,d,cine),i))
    elif kind=='end':
        l=cv2.imread(RA+'brand/intro/src/logo2x.png');l=cv2.resize(l,(380,int(380*l.shape[0]/l.shape[1])),interpolation=cv2.INTER_AREA);h=l.shape[0];m0=cv2.merge([cv2.GaussianBlur((l.max(2)>20).astype(np.uint8)*255,(0,0),1)]*3)
        for i,g in enumerate(under(a[0],n)):
            if i not in RI:continue
            t=i/FPS;f=cine.shade(cine.vbg(g,.6,3),'c');m=cv2.convertScaleAbs(m0,alpha=e(t,.1,.6));r=f[120:120+h,770:1150];r[:]=cv2.add(cv2.multiply(l,m,scale=1/255),cv2.multiply(r,255-m,scale=1/255));T(f,'اشتركوا في القناة',120,960,770,t,.5);T(f,'التحقيقُ القادمُ قريبًا',60,960,880,t,1.0,ST_.GY);yield ov(cine.grain(f,i))
    elif kind=='X' and a[0]=='IN':
        for i,f in enumerate(rd(INTRO,0,n,'null')):
            if i in RI:yield f
    elif kind=='X' and a[0]=='chap':
        num,s,bg=a[1]
        for i,g in enumerate(under(bg,n)):
            if i not in RI:continue
            yield cine.grain(ST_.chapter(g,i/FPS,d,num,s),i)
    elif kind=='X':
        E=EX[a[0]];v=E['v']
        for i,g in enumerate(under(v,n,snap=False)):
            if i not in RI:continue
            t=i/FPS;g=g if g.flags.writeable else g.copy()
            if hasattr(ST_,'subt'):ST_.subt(g,t,E);yield ov(g);continue
            g=ST_.grad(g);ST_.bar(g,ST_.RX+22,ST_.BY-60,ST_.BY+62,t);ST_.right(g,'تسجيل أصليّ  ·  '+E.get('lab',''),'P500',34,ST_.RX,ST_.BY-34,t,.1,ST_.GY)
            if E.get('hide'):x,y,w,h=E['hide'];r=g[y:y+h,x:x+w];r[:]=cv2.GaussianBlur(r,(0,0),18)
            for p,q,s in E['sub']:
                if p<=t<q:ST_.right(g,s,'N400',62,ST_.RX,ST_.BY+44,t,p+.05)
            yield ov(g)
    else:raise Exception(kind)
SH=shots()
def trans(k):
    '''fondu enchaîné court avant un repère de temps ; traversée floue vers une carte ; coupe franche sinon'''
    if getattr(PL,'NOFADE',0) and SH[k][2]=='t':return None
    if k<1 or SH[k][1]-SH[k][0]<1.3 or SH[k-1][2]=='X' or SH[k][2]=='X':return None
    if SH[k][2]=='t' and SH[k][3][1][0] in('stamp','quote') and SH[k-1][2]!='m':return 'fondu'
    if SH[k][2]=='m' and SH[k][3][0][0]=='black':return None
    if SH[k][2]=='m' and SH[k-1][2] in('r','t'):return getattr(PL,'MTR','zoom')
def last(k):
    s=SH[k];n=max(1,round(s[1]*FPS)-round(s[0]*FPS));f=None
    for f in frames(s,{n-1}):pass
    return f
def mixed(k):
    m=trans(k)
    if not m:yield from frames(SH[k]);return
    A=last(k-1).copy();N=14 if m=='fondu' else 12
    for i,f in enumerate(frames(SH[k])):
        if i>=N:yield f;continue
        u=(i+1)/(N+1);u=u*u*(3-2*u)
        if m=='fondu':yield cv2.addWeighted(zoom(A,1+.012*u),1-u,f,u,0)
        elif m=='page':yield MC.turn(A,f,u)
        else:
            a=cv2.resize(zoom(A,1+.55*u),(480,270),interpolation=cv2.INTER_AREA);z=np.zeros((270,480,3),np.float32)
            for q in range(7):z+=zoom(a,1+.05*q*u*2)
            a=cv2.resize((z/7).astype(np.uint8),(W,H)) if u>.12 else zoom(A,1+.55*u);yield cv2.addWeighted(a,1-u,zoom(f,1.10-.10*u),u,0)
_src=open(os.path.dirname(os.path.abspath(__file__))+'/engine.py').read().split('#--FIN--')[0]
def key(k):
    return hashlib.md5((key0(k)+(trans(k)+key0(k-1) if trans(k) else '')).encode()).hexdigest()[:12]
def key0(k):
    s=SH[k];q=s[3];ex=repr(EX.get(q[0])) if s[2]=='X' else '';mp=open('plan.py').read().split('def maps')[-1] if s[2]=='m' else ''
    c=[x[0] for x in [s[3][0] if isinstance(s[3][0],tuple) else ('',)]]
    fx=''
    if s[2] in('r','t') and (s[2]=='r' or q[0][0]=='r'):
        z=q if s[2]=='r' else q[0][1:];fn=SRC[z[0]][0];fx=repr(fit(VD+fn if '/' not in fn else fn,z[1],s[1]-s[0]))+repr(SRC[z[0]][1:])
    return hashlib.md5((fx+repr([round(s[1]*FPS)-round(s[0]*FPS),s[2],q])+ex+mp+repr(SRC)[:0]+open(os.path.dirname(os.path.abspath(__file__))+'/cine.py').read()+open(ST_.__file__).read()+_src).encode()).hexdigest()[:12]
def render(k):
    o=f'seg/{key(k)}.mp4'
    if os.path.exists(o):return o
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-g','60','-threads','1',o+f'.{k}.t.mp4'],stdin=subprocess.PIPE)
    for f in mixed(k):p.stdin.write(np.ascontiguousarray(f).tobytes())
    p.stdin.close();p.wait();os.rename(o+f'.{k}.t.mp4',o);return o
def thumb(k):
    global PREV
    s=SH[k];n=max(1,round(s[1]*FPS)-round(s[0]*FPS));cv2.setNumThreads(1)
    PREV={int(n*.25),int(n*.9)}
    try:
        r=[cv2.resize(f,(480,270),interpolation=cv2.INTER_AREA) for f in frames(s,{int(n*.25),int(n*.9)})];return (r+r)[:2]
    except Exception:
        import traceback;traceback.print_exc();return [np.zeros((270,480,3),np.uint8)]*2
#--FIN--
def pcm(f,a=0,d=None,af='anull',ch=1):
    c=['ffmpeg','-v','error']+(['-ss',str(max(0,a-2))] if a>5 else [])+['-i',f,'-ss',str(min(a,2) if a>5 else a)]+(['-t',str(d)] if d else [])+['-vn','-af',af,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'];return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).copy().reshape(-1,ch)
def audio():
    M=np.zeros((int(TOT*SR)+SR,2),np.float32)
    def put(x,t,g=1,fi=.02,fo=.05):
        x=x.copy();a,b=int(fi*SR),int(fo*SR)
        if len(x)>a+b:x[:a]*=np.linspace(0,1,a)[:,None];x[-b:]*=np.linspace(1,0,b)[:,None]
        i=int(t*SR);n=min(len(x),len(M)-i);M[i:i+n]+=x[:n]*g
    vo={}
    for v in V:
        if v['f'] not in vo:vo[v['f']]=pcm(f"src/{v['f']}.wav",af='loudnorm=I=-16:TP=-1.5:LRA=9')
        put(vo[v['f']][int(v['a']*SR):int(v['b']*SR)],v['pos'])
    AF='highpass=f=120,lowpass=f=7000,afftdn=nf=-32,dynaudnorm=f=200:g=7:p=0.7:m=12,loudnorm=I=-17:TP=-1.5:LRA=7';AF2='highpass=f=90,loudnorm=I=-16.5:TP=-1.5:LRA=7'
    for k,t,d,_ in X:
        if k=='IN':put(pcm(INTRO,0,INL,'loudnorm=I=-16:TP=-1.5:LRA=11',2),t,.9,.02,.2)
        elif k=='chap':put(pcm(RA+'sfx/page_turn_ms.wav',ch=2),t+.05,.55)
        else:
            E=EX[k];f,a=E['a'];put(pcm(f if f[0]=='/' else VD+f,a,d-.05,AF if E.get('phone') else AF2),t,.95,.05,.12)
    if getattr(PL,'AMB',0):   # ambiance vent (bruit filtré), coupée net aux silences
        from scipy.signal import butter,sosfilt
        rg=np.random.default_rng(4);N=len(M);w=rg.normal(0,1,N).astype(np.float32);tt=np.arange(N)/SR;lo=sosfilt(butter(2,[70,420],'band',fs=SR,output='sos'),w);hi=sosfilt(butter(2,[500,1500],'band',fs=SR,output='sos'),w)
        g=.6+.4*np.sin(tt*.55)*np.sin(tt*.21+1);w=(lo*1.0*g+hi*.35*g**3);w=w/np.sqrt((w**2).mean())*10**(-37/20)
        for a_,b_ in PL.AMB:
            t0,t1=cue(*a_),cue(*b_);x=w[int(t0*SR):int(t1*SR),None].repeat(2,1).astype(np.float32);put(x,t0,1,min(1.5,(t1-t0)/3),.03)
    for c_,f_,g_ in getattr(PL,'SFX',[]):put(pcm(f_,ch=2),cue(*c_),g_,.005,.3)
    for c_,g_ in getattr(PL,'HIT',[]):put(pcm(RA+'sfx/impact_thud.wav',ch=2),cue(*c_),g_)
    if getattr(PL,'PEN',0):   # stylo feutré : suit image par image l'encre réellement posée
        from scipy.signal import butter,sosfilt
        rg=np.random.default_rng(7);pg=pcm(RA+'sfx/page_turn_ms.wav',ch=2);O=np.zeros((H,W,3),np.uint8);R_=120
        def ink_t(fn,d):
            v=[]
            for i in range(int(d*R_)):MC.SIM=[];fn(i/R_);v.append(list(MC.SIM))
            MC.SIM=None;n=max(map(len,v));v=np.array([x+[0.]*(n-len(x)) for x in v]);return np.clip(np.diff(v,axis=0,prepend=v[:1]),0,None).sum(1)*R_
        for a_,b_,k_,q_ in SH:
            d=b_-a_
            if k_=='m' and q_[0][0]=='black':continue
            if k_=='m':put(pg,a_,.28);g=ink_t(lambda t:PL.maps(q_[0],t,d,cine),d)
            elif ST_ is not MC:continue
            elif k_=='t':g=ink_t(lambda t:ST_.KIND[q_[1][0]](O.copy(),t,d,*q_[1][1:]),d)
            elif k_=='X' and q_[0]=='chap':g=ink_t(lambda t:ST_.chapter(O.copy(),t,d,q_[1][0],q_[1][1]),d)
            else:continue
            if g.max()<=0:continue
            n=int(d*SR);g=np.clip(g/np.percentile(g[g>0],80),0,1.2)**.7;g=np.interp(np.arange(n)/SR,np.arange(len(g))/R_,g);g=sosfilt(butter(1,18,fs=SR,output='sos'),g)
            w=rg.normal(0,1,n);w=sosfilt(butter(2,[350,1900],'band',fs=SR,output='sos'),w);w/=np.sqrt((w**2).mean());x=(w*g*10**(-45/20))[:,None].repeat(2,1).astype(np.float32);put(x,a_,1,.01,.05)
            if __name__=='__main__' and k_=='m':print('stylo',q_[0][0],'%.2f-%.2f'%(np.argmax(g>.1)/SR,(n-np.argmax(g[::-1]>.1))/SR),'/ %.1f'%d)
    M=M[:int(TOT*SR)];M.tofile('mix.f32')
    subprocess.run(f"ffmpeg -v error -y -f f32le -ar {SR} -ac 2 -i mix.f32 -af 'acompressor=threshold=-20dB:ratio=2.2:attack=8:release=160,loudnorm=I=-14:TP=-1.5:LRA=8,alimiter=limit=0.87:level=false,aresample=48000' -ar 48000 mix.wav",shell=True)
    r=subprocess.run('ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true,silencedetect=n=-50dB:d=1.3 -f null -',shell=True,capture_output=True,text=True).stderr;print(re.findall(r'I:\s+(\S+) LUFS',r)[-1],re.findall(r'Peak:\s+(\S+)',r)[-1],[l.split('] ')[-1] for l in r.split('\n') if 'silence_end' in l])
def srt():
    o=[]
    for v in V:
        cur=[]
        for w in v['ws']:
            cur.append(w);s=' '.join(x[0] for x in cur)
            if w[0][-1] in '.؟!…' or len(nd(s))>38 or w is v['ws'][-1] or (w[0][-1] in '،:' and len(nd(s))>22):o.append((cur[0][1],w[2]+.15,s));cur=[]
    for k,t,d,_ in X:
        for a,b,s in EX.get(k,{}).get('sub',[]):o.append((t+a,t+b,s))
    o.sort();f=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t%3600//60,t%60,int(t%1*1000));o=[(a,min(b,o[i+1][0]-.02) if i+1<len(o) else b,s) for i,(a,b,s) in enumerate(o)]
    open('out/ar.srt','w').write('\n'.join(f'{i+1}\n{f(a)} --> {f(b)}\n{s}\n' for i,(a,b,s) in enumerate(o)));print(len(o),'sous-titres, min',min(b-a for a,b,_ in o));assert not re.search('[٠-٩]',open('out/ar.srt').read())
if __name__=='__main__':
    os.makedirs('seg',exist_ok=True);os.makedirs('out',exist_ok=True);c=sys.argv[1];print('total %d:%02d'%(TOT//60,TOT%60),len(SH),'plans')
    if 'i' in c:
        T={}
        for a,b,k,q in SH:
            k=(q[0][0] if k=='t' else k) if k!='X' else q[0];T[k]=T.get(k,0)+b-a
        print({k:f'{v:.0f}s {100*v/TOT:.0f}%' for k,v in T.items()});[print('%d:%02d'%(x[1]//60,x[1]%60),x[3][1]) for x in X if x[0]=='chap'];L=[(round(b-a,1),k,q) for a,b,k,q in SH if b-a>5.2 and k!='X'];print('longs',L)
    if 'p' in c:
        IDX=[k for k,s in enumerate(SH) if s[3][:1]!=('IN',)]
        with Pool(2) as p:T=p.map(thumb,IDX,chunksize=2)
        o=[]
        for k,t in zip(IDX,T):c2=np.hstack(t);cv2.putText(c2,f'{k} {SH[k][0]:.0f}s {SH[k][1]-SH[k][0]:.1f}',(6,16),0,.5,(0,255,255),1);o.append(c2)
        while len(o)%3:o.append(o[0]*0)
        R=[np.hstack(o[i:i+3]) for i in range(0,len(o),3)];m=(len(R)+1)//2
        for i in range(2):cv2.imwrite(f'pv{i}.jpg',np.vstack(R[i*m:(i+1)*m]))
    if 'a' in c:audio()
    if 's' in c:srt()
    if 'r' in c:
        cv2.setNumThreads(1)
        with Pool(2) as p:F=p.map(render,range(len(SH)),chunksize=1)
        open('list.txt','w').write(''.join(f"file '{f}'\n" for f in F))
        subprocess.run("ffmpeg -v error -y -f concat -safe 0 -i list.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart out/video.mp4",shell=True);print('ok',probe('out/video.mp4'),os.path.getsize('out/video.mp4')>>20,'Mo')
