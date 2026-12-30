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
F1=font(84);_cp={}
def capt(ws,k):
    key=(tuple(ws),k)
    if key not in _cp:
        sp=F1.getlength(' ')+8;wd=[F1.getlength(w,direction='rtl',language='ar') for w in ws];rows=[[]];c=0
        for i,x in enumerate(wd):
            if c+x>930 and rows[-1]:rows.append([]);c=0
            rows[-1].append(i);c+=x+sp
        im=Image.new('RGBA',(1080,136*len(rows)+50),(0,0,0,0));d=ImageDraw.Draw(im)
        for r,ix in enumerate(rows):
            x=540+(sum(wd[i] for i in ix)+sp*(len(ix)-1))/2
            for i in ix:x-=wd[i];d.text((x,22+136*r),ws[i],font=F1,fill=(255,210,0,255) if i==k else (255,255,255,255),stroke_width=9,stroke_fill=(0,0,0,255),direction='rtl',language='ar');x-=sp
        a=np.array(im).astype(np.float32);al=a[...,3:]/255;_cp[key]=(a[...,2::-1]*al,al)
    return _cp[key]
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
    f=f if f.flags.writeable else f.copy()
    blit(f,spr('تحقيقات',46,WH),930,150) if 0 else None
    r=int(1080*min(1,(t-T0)/(T1-T0)));f[0:12]=cv2.convertScaleAbs(f[0:12],alpha=.4);f[0:12,1080-r:]=(0,212,255)
    for c in CH:
        if c[0][1]-.04<=t<c[-1][2]+.18:
            k=max([i for i,w in enumerate(c) if w[1]-.04<=t] or [0]);blit(f,capt([w[0] for w in c],k),540,1290)
            break
    for k,x,d in XS:
        if x<=t<x+d:
            blit(f,spr('تسجيلٌ أصلي',46,Y,'ExtraBold',6),540,240)
            for p,q,s in EX[k]['sub']:
                if p<=t-x<q:
                    ws=s.split();blit(f,capt(ws,-1),540,1290)
    u=t-T0
    if u<2.9:
        a=io(u,-.2,.25)*(1-io(u,2.55,.3));y=430
        for i,s in enumerate(S['hook']):
            im=spr(s,150 if i==0 else 128,WH if i==0 else Y,'ExtraBold',14);k=min(1,990/im[0].shape[1])
            if k<1:im=(cv2.resize(im[0],None,fx=k,fy=k),cv2.resize(im[1],None,fx=k,fy=k)[...,None])
            blit(f,im,540,y,a);y+=190
    return f
def vs(q):
    idx,a,b,s=q;n=round(b*FPS)-round(a*FPS);off=round(a*FPS)-round(s[0]*FPS);N=round(s[1]*FPS)-round(s[0]*FPS);kind,p=s[2],s[3];fx=S.get('fx',{}).get(idx)
    def out(gen):
        for i,f in enumerate(gen):
            if i<off:continue
            if i-off>=n:break
            yield f,(round(a*FPS)+i-off)/FPS
    if kind=='r':gen=vreal(p[0],p[1],p[2] if len(p)>2 else None,N,fx)
    elif kind=='t' and p[0][0]=='r':
        def gt():
            for i,f in enumerate(vreal(p[0][1],p[0][2],p[0][3] if len(p[0])>3 else None,N,fx)):
                f=cv2.convertScaleAbs(cv2.GaussianBlur(f,(0,0),3),alpha=.55);y=640
                for t in (p[2] if a+(i-off)/FPS-T0>2.85 else []):
                    im=spr(t[0],int(min(230,t[1]*1.05)),Y if len(t)>5 else WH,'ExtraBold',10);k=min(1,960/im[0].shape[1])
                    if k<1:im=(cv2.resize(im[0],None,fx=k,fy=k),cv2.resize(im[1],None,fx=k,fy=k)[...,None])
                    blit(f,im,540,y,e(i/FPS,t[4],.35));y+=200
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
        t=i/FPS;f=bg.copy();h=l.shape[0];q=cv2.convertScaleAbs(l,alpha=e(t,0,.3));r=f[430:430+h,325:755];m=q.max(2)>16;r[m]=q[m];y=430+h+190
        for j,z in enumerate(S['end']+['الحقيقةُ كاملةً على القناة']):
            im=spr(z,104 if j<len(S['end']) else 84,WH if j<len(S['end']) else Y,'ExtraBold',10);c=min(1,980/im[0].shape[1])
            if c<1:im=(cv2.resize(im[0],None,fx=c,fy=c),cv2.resize(im[1],None,fx=c,fy=c)[...,None])
            blit(f,im,540,y,e(t,.12+.18*j,.35));y+=170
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
