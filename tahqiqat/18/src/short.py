import sys,build,gfx,json,cine
from build import *
from PIL import Image,ImageDraw,ImageFont
B0,B1=1080,1920
def strip(txt,size,bg,fg,ang=0,pad=(34,14)):
    f=ImageFont.truetype('T-ExtraBold.ttf',size);b=f.getbbox(txt,direction='rtl',language='ar');w,h=b[2]-b[0]+2*pad[0],b[3]-b[1]+2*pad[1]
    im=Image.new('RGBA',(w+40,h+40),(0,0,0,0));d=ImageDraw.Draw(im);d.rectangle([28,30,w+28,h+30],fill=(0,0,0,110));d.rectangle([20,20,w+20,h+20],fill=bg);d.text((20+pad[0]-b[0],20+pad[1]-b[1]),txt,font=f,fill=fg,direction='rtl',language='ar')
    return im.rotate(ang,expand=True,resample=Image.BICUBIC)
def stack(img,items,right,top,gap=-24):
    p=Image.fromarray(img[...,::-1]).convert('RGBA');y=top
    for it in items:
        s=strip(*it);p.alpha_composite(s,(right-s.width,y));y+=s.height+gap
    return np.array(p.convert('RGB'))[...,::-1]
WT,YL,RD,BK=(250,250,250,255),(255,204,0,255),(200,16,30,255),(12,12,12,255)
def frame(src,t,x,y,w,oW,oH,sat=1.25,a=1.12,b=-10):
    k=2/3 if src in('AB','A2','WC') else 1;h=w*oH/oW
    v=cv2.VideoCapture() ;import subprocess as sp
    r=sp.run(['ffmpeg','-v','error','-ss',str(t),'-i',VD+SRC[src]+'.mp4','-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout;f=cv2.imdecode(np.frombuffer(r,np.uint8),1)
    z=oW/(w*k);g=cv2.warpAffine(f,np.float32([[z,0,-x*k*z],[0,z,-y*k*z]]),(oW,oH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);bl=cv2.GaussianBlur(g,(0,0),3);g=cv2.addWeighted(g,1.5,bl,-.5,0)
    q=cv2.cvtColor(g,40);q[...,1]=cv2.convertScaleAbs(q[...,1],alpha=sat);return cv2.convertScaleAbs(cv2.cvtColor(q,54),alpha=a,beta=b)
def thumbs():
    g=frame('AI',100.3,790,115,1120,1280,720,1.15,1.2,2);a=stack(g,[('تحقيقات',44,RD,WT),('تذكرةٌ',130,WT,BK,1.5),('بلا',130,YL,BK),('عودة',150,WT,BK,-1.5)],1262,14);cv2.imwrite('out/thumbA.jpg',a,[1,93])
    im=cine.base('tv');g=cv2.warpAffine(im,np.float32([[.74,0,-370*.74],[0,.74,-90*.74]]),(1280,720),flags=cv2.INTER_AREA);g=cv2.convertScaleAbs(g,alpha=1.6,beta=8)
    a=stack(g,[('تحقيقات',44,RD,WT),('نكتةٌ',140,YL,BK,1.5),('أم',110,WT,BK),('اعتراف؟',140,WT,BK,-1.5)],1262,14);cv2.imwrite('out/thumbB.jpg',a,[1,93])
    g=frame('BU',154.5,840,212,1078,1280,720,1.2,1.2,0)
    a=stack(g,[('تحقيقات',44,RD,WT),('ماذا',140,WT,BK,1.5),('في',110,YL,BK),('الورقة؟',140,WT,BK,-1.5)],520,14);cv2.imwrite('out/thumbC.jpg',a,[1,93])
    g=frame('B2',303.5,640,0,607,1080,1920,1.15,1.15,0);c=stack(g,[('تحقيقات',58,RD,WT),('كلمةٌ واحدة',130,WT,BK,1.5),('«تلفزيون»',150,YL,BK,-1.5)],1000,1290);cv2.imwrite('out/cover.jpg',c,[1,93])
_v={(v[0],v[1]):v for v in V}
XT={x[0]:x[1] for x in X};T0=XT['E3'];T1=_v[5,6][4]+(59.1-_v[5,6][2]+.06);END=2.0
P6=[v for v in V if v[0]==5 and 2<=v[1]<=6]
P6=P6[:-1]+[P6[-1][:3]+(58.87,)+P6[-1][4:6]+('لم تكن تتكلّمُ عن تلفزيون. كانت تقصدُ المبلغَ المكتوبَ في الورقة: 5 آلاف دولار.',)]

def words():
    seg=[(a,b) for a,b,_ in json.load(open('vo.json'))['5']];out=[]
    for (_,j,s,en,pos,dur,txt) in P6:
        ws=txt.split();L=[5 if w[0]=='5' else max(2,len([c for c in w if not 0x64b<=ord(c)<=0x652])) for w in ws];sg=[(max(a,s),min(b+.25,en)) for a,b in seg if b>s and a<en];tot=sum(b-a for a,b in sg);acc=0;S_=sum(L)
        def at(u):
            r=u*tot
            for a,b in sg:
                if r<=b-a:return a+r
                r-=b-a
            return sg[-1][1]
        base=max(0,s-.06)
        for w,l in zip(ws,L):
            t=at(acc/S_+1e-6);acc+=l;out.append([w,pos+t-base-T0,pos+at(min(1,acc/S_))-base-T0])
    ch=[];cur=[]
    for w in out:
        cur.append(w)
        if (w[0][-1] in '.…؟:!' ) or (w[0][-1]=='،' and len(cur)>=3) or len(cur)>=7:ch.append(cur);cur=[]
    if cur:ch.append(cur)
    return ch
F80=ImageFont.truetype('T-ExtraBold.ttf',80);_cc={}
def cap(ch,k):
    key=(id(ch),k)
    if key not in _cc:
        ws=[w[0] for w in ch];sp=F80.getlength(' ')+6;wd=[F80.getlength(w,direction='rtl',language='ar') for w in ws];rows=[[]];cw=0
        for i,x in enumerate(wd):
            if cw+x>940 and rows[-1]:rows.append([]);cw=0
            rows[-1].append(i);cw+=x+sp
        im=Image.new('RGBA',(1080,130*len(rows)+40),(0,0,0,0));d=ImageDraw.Draw(im)
        for r,ix in enumerate(rows):
            tw=sum(wd[i] for i in ix)+sp*(len(ix)-1);x=540+tw/2
            for i in ix:
                x-=wd[i];d.text((x,20+130*r),ws[i],font=F80,fill=(255,210,0) if i==k else (255,255,255),stroke_width=8,stroke_fill=(0,0,0),direction='rtl',language='ar');x-=sp
        _cc[key]=np.array(im)[...,[2,1,0,3]]
    return _cc[key]
def over(f,im,y,a=1):
    h,w=im.shape[:2];x=(B0-w)//2;r=f[y:y+h,x:x+w];m=im[...,3:].astype(np.float32)/255*a;r[:]=(r*(1-m)+im[...,:3]*m).astype(np.uint8)
def lab(t,s,c):
    f=ImageFont.truetype('T-ExtraBold.ttf',s);w=int(f.getlength(t,direction='rtl'))+30;im=Image.new('RGBA',(w,s*2),(0,0,0,0));ImageDraw.Draw(im).text((15,s*.3),t,font=f,fill=c,stroke_width=6,stroke_fill=(0,0,0),direction='rtl',language='ar');return np.array(im)[...,[2,1,0,3]]
FX={'BUR':.70,'FBI':.42,'CHA':.55,'TR':.24,'HDP':.5,'p5':.55,'tvoff':.42,'tv':.5}
def srcf(sh,n,ss0):
    kind,a=sh[2],sh[3]
    if kind=='X':a=EXR[a[0]];kind='r'
    if kind=='v':a=a[0];kind=a[0];a=a[1:] if kind=='r' else a[1:]
    if kind=='qt':a=(a[0],'in',a[1],a[2],{'z0':1.2,'z1':1.35});kind='a'
    if kind=='a':
        im=cine.base(a[0]);kw=a[4]
        for i in range(n):yield cine.cam(im,(i+ss0)/(n+ss0),a[1],a[2],a[3],kw.get('z0'),kw.get('z1')),FX[a[0]]
    elif kind=='r':
        fx=FX[a[2]]
        for f in real(a[0],a[1]+ss0/FPS,a[2],n):yield f,fx
    else:
        for f in vsrc(('clip',a[0],a[1]+ss0/FPS),n):yield f,FX[a[0]]
def run(prev=None):
    ch=words();N=round((T1-T0)*FPS);E=round(END*FPS);out=[]
    p=None if prev else subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-ss',str(T0),'-t',str((N+E)/30),'-i','mix.wav','-filter_complex',f'[1:a]afade=t=out:st={T1-T0-.05}:d=0.1,apad=whole_dur={(N+E)/30}[a]','-map','0:v','-map','[a]','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','out/short.mp4'],stdin=subprocess.PIPE)
    lg=cv2.imread('/home/claude/rawi-assets/brand/intro/src/logo2x.png');H0=1290
    HK=lab('المكالمةُ الحقيقيّة',64,(255,255,255));OG=lab('تسجيلٌ أصلي',52,(255,210,0));RE=lab('إعادة تمثيل',34,(225,225,230));CK=lab('19 أبريل 2016',110,(255,255,255))
    for sh in SH:
        a=max(0,round((sh[0]-T0)*FPS));b=min(N,round((sh[1]-T0)*FPS));n=b-a
        if n<=0:continue
        ss0=max(0,round((T0-sh[0])*FPS));ex=sh[2]=='X'
        if prev and not any(a<=k<b for k in prev):continue
        for i,(f,fx) in enumerate(srcf(sh,n,ss0)):
            k=a+i
            if prev and k not in prev:continue
            t=k/FPS;w=904;x=int(min(max(fx*W-w/2,0),W-w));v=cv2.resize(f[:,x:x+w],(B0,H0),interpolation=cv2.INTER_CUBIC)
            g=cv2.resize(cv2.GaussianBlur(cv2.resize(v,(108,192)),(0,0),7),(B0,B1));g=cv2.convertScaleAbs(g,alpha=.42);g[250:250+H0]=v
            if sh[2] in('a','qt'):over(g,RE,265)
            if t<4:over(g,CK,345,e(t,.3)*(1-io(t,3.4,.4)))
            if ex:
                o=t+T0-XT[sh[3][0]];over(g,OG,275)
                for p0,p1,s in SUB[sh[3][0]]:
                    if p0<=o<p1:
                        c_=_cc.setdefault(('x',s),[[w_,0,0] for w_ in s.split()]);over(g,cap(c_,-1),1300)
            else:
                for c_ in ch:
                    if c_[0][1]-.05<=t<c_[-1][2]+.25:
                        kk=max([i_ for i_,w_ in enumerate(c_) if w_[1]-.05<=t] or [0]);nx=[d for d in ch if d[0][1]>c_[0][1]]
                        if nx and t>=nx[0][0][1]-.05:continue
                        over(g,cap(c_,kk),1300)
            pw=int(B0*k/(N+E));g[0:10,B0-pw:]=(30,20,225)
            if prev:out.append(cv2.resize(g,(324,576)))
            else:p.stdin.write(g.tobytes())
    for i in range(E):
        if prev and N+i not in prev:continue
        a=e(i/FPS,0,.35);g=np.full((B1,B0,3),(24,16,14),np.uint8);l=cv2.resize(lg,(560,int(560*lg.shape[0]/lg.shape[1])),interpolation=cv2.INTER_AREA);h=l.shape[0];g[560:560+h,260:820]=np.maximum(g[560:560+h,260:820],(l*a).astype(np.uint8))
        over(g,lab('التحقيقُ كاملًا على القناة',74,(255,210,0)),1380,a);g[0:10,int(B0*(1-(N+i)/(N+E))):]=(30,20,225)
        if prev:out.append(cv2.resize(g,(324,576)))
        else:p.stdin.write(g.tobytes())
    if prev:
        while len(out)%8:out.append(out[0]*0)
        cv2.imwrite('sp.jpg',np.vstack([np.hstack(out[i:i+8]) for i in range(0,len(out),8)]))
    else:p.stdin.close();p.wait()
if __name__=='__main__':
    print(T0,T1,T1-T0+END);[print(round(c[0][1],2),' '.join(w[0] for w in c)) for c in words()]
    if sys.argv[1]=='p':
        thumbs();N=round((T1-T0)*FPS);run(set([20]+list(range(60,N,95))+[N+45]));t=[cv2.resize(cv2.imread(f'out/{x}.jpg'),(800,450)) for x in('thumbA','thumbB','thumbC')];c=cv2.resize(cv2.imread('out/cover.jpg'),(253,450));cv2.imwrite('th.jpg',np.hstack(t+[c]))
    else:run()
