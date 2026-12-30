"""short vertical : dans le dossier d'épisode, python3 ../core/short.py [p] ; plan.py: SH=dict(a=(p,j),b=(p,j),hook=[lignes],end=[lignes],fx={index plan:x})"""
import sys,os,subprocess
A=sys.argv[1:];sys.argv=['x'];sys.path[:0]=['.','/home/claude/ep/core']
import engine as g,numpy as np,cv2,cine
from engine import *
from multiprocessing import Pool
SX=int(os.environ.get('SN','0'))+1;S=PL.SH;VW,VH=1080,1920;T0=VI[S['a']]['pos']-.02;vb=VI[S['b']];T1=vb['ws'][-1][2]+S.get('tail',.45);END=2.6
SHT=[(k,max(s[0],T0),min(s[1],T1),s) for k,s in enumerate(SH) if s[1]>T0+.05 and s[0]<T1-.05]
HC=cv2.CascadeClassifier('/home/claude/ep/models/h.xml')
def focus(f,ss,rc):
    """centre horizontal (fraction du cadre source) : visage médian sinon milieu"""
    X_=[];Z=[]
    for t in (ss+.2,ss+.8,ss+1.4):
        b=subprocess.run(['ffmpeg','-v','quiet','-ss',f'{t:.2f}','-i',f,'-frames:v','1','-vf',f'crop={rc[0]}:{rc[1]}:{rc[2]}:{rc[3]},scale=640:360','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout
        if len(b)==230400:
            m=np.frombuffer(b,np.uint8).reshape(360,640)[:300].astype(np.float32);m=np.abs(m-np.median(m));m[m<28]=0;m=m.sum(0);Z.append(float((m*np.arange(640)).sum()/m.sum()/640) if m.sum()>0 else .5)
            q=HC.detectMultiScale(np.frombuffer(b,np.uint8).reshape(360,640),1.1,6,minSize=(55,55))
            if len(q):x,y,w,h=max(q,key=lambda r:r[2]*r[3]);X_.append((x+w/2)/640)
    return float(np.median(X_)) if X_ else (.5+.85*(float(np.median(Z))-.5) if Z else .5)
def vreal(src,ss,cr,n,fx=None,z=.05,snap=True):
    fn,dc,*o=SRC[src];f=VD+fn if '/' not in fn else fn;w0,h0,D=probe(f);x,y,w=cr or dc;cw=int(w0*w)//2*2;ch=min(h0//2*2,cw*9//16//2*2);cx=max(0,min(int(w0*x)//2*2,w0-cw));cy=max(0,min(int(h0*y)//2*2,h0-ch));q=1
    if snap:ss,q=fit(f,ss,n/FPS)
    nw=int(ch*9/16)//2*2
    if fx is None:fx=focus(f,ss,(cw,ch,cx,cy))
    vx=int(cx+max(0,min(cw-nw,fx*cw-nw/2)))//2*2;vf=f'crop={nw}:{ch}:{vx}:{cy},hqdn3d=1.5:1:2:2,scale={VW}:{VH}:flags=lanczos,unsharp=5:5:0.7'
    if q<.995:vf+=f',setpts=(PTS-STARTPTS)/{q:.4f}'
    for i,h in enumerate(rd(f,ss,n,vf,VW,VH)):
        yield zoom(cv2.convertScaleAbs(h,alpha=1.06,beta=-4),1+z*i/max(1,n))
ST=g.ST_
import style_carnet as MC
def vimg(p,n,fx=None):
    """image IA (kind 'a') en vertical : recadrage + travelling lent"""
    im=cv2.imread(p if '/' in p else f'ai/{p}.jpg');h,w=im.shape[:2];fx=.5 if fx is None else fx;im=cv2.resize(im,(int(w*2050/h),2050),interpolation=cv2.INTER_LANCZOS4);W2=im.shape[1]
    for i in range(n):
        u=i/max(1,n);k=1-.05*u;ch=2050*k;cw=ch*9/16;x=max(0,min(W2-cw,fx*W2-cw/2+(u-.5)*70));y=(2050-ch)/2
        M=np.float32([[VW/cw,0,-x*VW/cw],[0,VH/ch,-y*VH/ch]]);f=cv2.warpAffine(im,M,(VW,VH),flags=cv2.INTER_LINEAR);blit(f,spr('إعادة تمثيل',34,(.86,.87,.9),'Bold',3),130,80,.85);yield f
def vsrc(p,N,fx):
    if p[0]=='a':return vimg(p[1],N,fx)
    return vreal(p[1],p[2],p[3] if len(p)>3 else None,N,fx)
import style as B0
class vert:   # les fonctions de style travaillent sur un cadre 1080x1920
    def __enter__(q):
        q.o=[(m,m.W,m.H,m.RX,m.BY) for m in {id(ST):ST,id(B0):B0}.values()]
        for m,*_ in q.o:m.W,m.H,m.RX,m.BY=VW,VH,960,560
    def __exit__(q,*a):
        for m,w,h,r,b in q.o:m.W,m.H,m.RX,m.BY=w,h,r,b
_sh=None
def veil(f,k=1.):
    global _sh
    if _sh is None:
        y=np.linspace(0,1,VH);m=.62*np.exp(-((y-.675)/.13)**2)+.28*np.exp(-((y-.24)/.14)**2);_sh=np.repeat((255*(1-np.clip(m,0,.8))).astype(np.uint8)[:,None,None],VW,1).repeat(3,2)
    return cv2.multiply(f,_sh,scale=1/255)
_rw={}
def capt(f,ws,k,t0s,t):
    """légende : Plex, mot dit en blanc, reste en gris, sans contour"""
    z=72;key=tuple(ws)
    if key not in _rw:
        I=[ST.ink(w,'P600',z) for w in ws];sp=z*.3;rows=[[]];c=0
        for i,q in enumerate(I):
            if c+q[2]>900 and rows[-1]:rows.append([]);c=0
            rows[-1].append(i);c+=q[2]+sp
        pos={}
        for r,ix in enumerate(rows):
            x=540+(sum(I[i][2] for i in ix)+sp*(len(ix)-1))/2
            for i in ix:x-=I[i][2];pos[i]=(x,1290+112*r-(len(rows)-1)*20);x-=sp
        _rw[key]=(I,pos)
    I,pos=_rw[key]
    for i,q in enumerate(I):
        u=ST.eo((t-t0s[i]+.06)/.3) if k>=0 else 1;x,y=pos[i];ST.soft(f,q,x,y,1);ST.put(f,q,x,y,.42+.58*u)
CH=[]
for v in V:
    if v['pos']<T0-.1 or v['pos']>T1:continue
    cur=[]
    for w in v['ws']:
        cur.append(w)
        if w[0][-1] in '.…؟:!' or (w[0][-1]=='،' and len(cur)>=3) or (len(cur)>=6 and not w[0][-1].isdigit()):CH.append(cur);cur=[]
    if cur:CH.append(cur)
XS=[(k,t,d) for k,t,d,_ in X if k in EX and T0<=t<T1]
def dress(f,t):
    f=veil(f);r=int(1080*min(1,(t-T0)/(T1-T0)));f[0:6]=cv2.convertScaleAbs(f[0:6],alpha=.45);f[0:6,1080-r:]=(46,16,200)
    with vert():
        for c in CH:
            if c[0][1]-.04<=t<c[-1][2]+.18:capt(f,[w[0] for w in c],0,[w[1] for w in c],t);break
        u=t-T0
        if u<2.9:
            k=1-io(u,2.5,.35);b=f.copy() if k<1 else f;ST.bar(b,982,330,330+150*len(S['hook'])+10,u+.35)
            for i,x in enumerate(S['hook']):
                z=112 if i==0 else 92;I=ST.ink(x,'P600' if i==0 else 'P400',z);z=int(z*min(1,850/I[2]));ST.right(b,x,'P600' if i==0 else 'P400',z,960,440+150*i,u+.35,.1*i)
            if k<1:f=cv2.addWeighted(b,k,f,1-k,0)
    return f
def vs(q):
    idx,a,b,s=q;n=round(b*FPS)-round(a*FPS);off=round(a*FPS)-round(s[0]*FPS);N=round(s[1]*FPS)-round(s[0]*FPS);kind,p=s[2],s[3];fx=S.get('fx',{}).get(idx)
    def out(gen):
        for i,f in enumerate(gen):
            if i<off:continue
            if i-off>=n:break
            yield f,(round(a*FPS)+i-off)/FPS
    if kind=='r':gen=vreal(p[0],p[1],p[2] if len(p)>2 else None,N,fx)
    elif kind=='a':gen=vimg(p[0],N,fx)
    elif kind=='t' and p[0][0] in 'ra':
        def gt():
            for i,f in enumerate(vsrc(p[0],N,fx)):
                t=i/FPS;ty=p[1][0]
                if a+(i-off)/FPS-T0>2.85 and ty!='quote':
                    f=f.copy() if not f.flags.writeable else f
                    with vert():ST.KIND[ty](f,t,s[1]-s[0],*p[1][1:])
                yield f
        gen=gt()
    elif kind=='X' and p[0] in EX:
        E=EX[p[0]];v=E['v'];gen=vreal(v[1],v[2],v[3] if len(v)>3 else None,N,fx,snap=False)
    elif kind=='X':   # chapitre : fond du chapitre, titre
        num,ti,bg=p[1]
        def gc():
            for i,f in enumerate(vreal(bg[1],bg[2],None,N)):
                f=cv2.convertScaleAbs(cv2.GaussianBlur(f,(0,0),6),alpha=.45);im=spr(ti,130,WH,'ExtraBold',8);blit(f,im,540,760,e(i/FPS,.05,.4));yield f
        gen=gc()
    elif kind=='ph':
        def gp():
            for f in range(N):yield cv2.resize(photo(p[0],f,N,*p[1:])[:,656:1264],(VW,VH))
        gen=gp()
    else:             # carte : cadre 16:9 recadré
        def gm():
            for h in frames_raw(s):
                if 1:
                    if 'pv' not in _rw:_rw['pv']=cv2.convertScaleAbs(cv2.resize(MC.page()[:,300:907],(VW,VH),interpolation=cv2.INTER_CUBIC),alpha=.96)
                    b=_rw['pv'].copy();c=cv2.resize(h[:,300:1780],(1080,788),interpolation=cv2.INTER_AREA).astype(np.float32);m=np.clip(np.minimum(np.arange(788),787-np.arange(788))/60.,0,1)[:,None,None];b[390:1178]=(b[390:1178]*(1-m)+c*m).astype(np.uint8);yield b;continue
                b=cv2.resize(h[:,656:1264],(VW,VH));b=cv2.convertScaleAbs(cv2.GaussianBlur(cv2.resize(b,(270,480)),(0,0),9),alpha=.5);b=cv2.resize(b,(VW,VH));c=cv2.resize(h[:,96:1824],(1080,675),interpolation=cv2.INTER_AREA);b[430:1105]=c;yield b
        gen=gm()
    for f,t in out(gen):yield dress(f,t)
def frames_raw(s):
    t0,t1,kind,a=s;n=round(t1*FPS)-round(t0*FPS)
    for i in range(n):yield cine.grain(PL.maps(a[0],i/FPS,n/FPS,cine),i)
def enc(o):return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{VW}x{VH}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-g','60','-threads','1',o],stdin=subprocess.PIPE)
def job(j):
    cv2.setNumThreads(1);o=f'seg/v{SX}_{j}.mp4';p=enc(o)
    for f in vs(SHT[j]):p.stdin.write(np.ascontiguousarray(f).tobytes())
    p.stdin.close();p.wait();return o
def endcard():
    o='seg/vend.mp4';p=enc(o);l=cv2.imread(RA+'brand/intro/src/logo2x.png');l=cv2.resize(l,(430,int(430*l.shape[0]/l.shape[1])),interpolation=cv2.INTER_AREA);n=int(END*FPS);k,a,b,s=SHT[-1];last=None
    for f in vs(SHT[-1]):last=f
    bg=cv2.convertScaleAbs(cv2.GaussianBlur(last,(0,0),22),alpha=.32)
    for i in range(n):
        t=i/FPS;f=bg.copy();h=l.shape[0];q=cv2.convertScaleAbs(l,alpha=e(t,0,.3));r=f[430:430+h,325:755];m=q.max(2)>16;r[m]=q[m];y=430+h+210
        with vert():
            for j,z in enumerate(S['end']+['الحقيقةُ كاملةً على القناة']):
                n0='P600' if j<len(S['end']) else 'P400';w=ST.ink(z,n0,80)[2];zz=int((80 if j<len(S['end']) else 56)*min(1,900/w));w=ST.ink(z,n0,zz)[2];ST.right(f,z,n0,zz,540+w/2,y,t,.12+.18*j,ST.IV if j<len(S['end']) else ST.GY);y+=130
        p.stdin.write(f.tobytes())
    p.stdin.close();p.wait();return o
if __name__=='__main__':
    print('short %.1f s + %.1f'%(T1-T0,END),len(SHT),'plans',[(q[0],q[3][2]) for q in SHT if q[3][2]!='r'])
    if 'p' in A:
        R=[]
        for q in SHT:
            n=round(q[2]*FPS)-round(q[1]*FPS);g.PREV=set(range(0,2000)) if 0 else None
            for i,f in enumerate(vs(q)):
                if i==min(n-1,max(1,n//2)):R.append(cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA));cv2.putText(R[-1],str(q[0]),(5,40),0,1,(0,255,255),2);break
        while len(R)%9:R.append(R[0]*0)
        cv2.imwrite('q/sv.jpg',np.vstack([np.hstack(R[i:i+9]) for i in range(0,len(R),9)]));sys.exit()
    if 'm' not in A:
        with Pool(2) as p:F=p.map(job,range(len(SHT)),chunksize=1)
        F.append(endcard())
        open('slist.txt','w').write(''.join(f"file '{f}'\n" for f in F))
    d=T1-T0
    subprocess.run(f"ffmpeg -v error -y -f concat -safe 0 -i slist.txt -ss {T0:.3f} -t {d:.3f} -i mix.wav -i {RA}sfx/page_turn_ms.wav -filter_complex \"[1:a]afade=t=in:d=0.05,afade=t=out:st={d-.15:.2f}:d=0.15,apad=pad_dur={END}[a];[2:a]aresample=48000,volume=0.5,adelay={int(d*1000)}|{int(d*1000)}[b];[a][b]amix=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=8,aresample=48000[o]\" -map 0:v -map [o] -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart out/short{SX}.mp4",shell=True);print('ok',probe(f'out/short{SX}.mp4'),os.path.getsize(f'out/short{SX}.mp4')>>20,'Mo')
