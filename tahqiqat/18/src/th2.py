import cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from rembg import new_session,remove
D='/mnt/user-data/uploads/Downloads/';SE=new_session('isnet-general-use')
def fr(f,t):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',D+f,'-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout;return cv2.imdecode(np.frombuffer(r,np.uint8),1)
def pop(f,sat=1.25,a=1.2,b=0,sh=.7):
    c=cv2.createCLAHE(2.0,(8,8));l=cv2.cvtColor(f,cv2.COLOR_BGR2LAB);l[...,0]=cv2.addWeighted(l[...,0],.45,c.apply(l[...,0]),.55,0);f=cv2.cvtColor(l,cv2.COLOR_LAB2BGR)
    bl=cv2.GaussianBlur(f,(0,0),2.5);f=cv2.addWeighted(f,1+sh,bl,-sh,0);q=cv2.cvtColor(f,40);q[...,1]=cv2.convertScaleAbs(q[...,1],alpha=sat);return cv2.convertScaleAbs(cv2.cvtColor(q,54),alpha=a,beta=b)
def cut(f):
    im=Image.fromarray(f[...,::-1]);return remove(im,session=SE,alpha_matting=False)
def keep(im,x0,x1):
    a=np.array(im);a[:,:x0,3]=0;a[:,x1:,3]=0;return Image.fromarray(a)
def CC(m):
    b=cv2.morphologyEx((m>150).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)));n,l,st,_=cv2.connectedComponentsWithStats(b);k=1+np.argmax(st[1:,4]);b=(l==k).astype(np.uint8);b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61)))
    return (cv2.GaussianBlur(b*255,(0,0),6)>120).astype(np.uint8)
def stroke(im,w,col):
    m=np.array(im)[...,3];p=w+4;m=cv2.copyMakeBorder(m,p,p,p,p,cv2.BORDER_CONSTANT);k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*w+1,2*w+1));B=CC(m);d=cv2.GaussianBlur(cv2.dilate(B*255,k),(0,0),1.2)
    o=Image.new('RGBA',(m.shape[1],m.shape[0]),col+(0,));o.putalpha(Image.fromarray(d));q=Image.new('RGBA',o.size,(0,0,0,0));A_=np.array(im);big=cv2.dilate(B,k)[p:-p,p:-p];A_[...,3]=np.where(big>0,A_[...,3],0);q.paste(Image.fromarray(A_),(p,p));return Image.alpha_composite(o,q),p
def T(cv,s,size,cx,cy,col=(255,255,255),st=16,ang=0,stc=(0,0,0)):
    f=ImageFont.truetype('T-ExtraBold.ttf',size);W=int(f.getlength(s,direction='rtl',language='ar'))+4*st+60;H=int(size*2)
    l=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(l);d.text((W/2,H/2),s,font=f,fill=(0,0,0,170),anchor='mm',direction='rtl',language='ar',stroke_width=st+4,stroke_fill=(0,0,0,170));l=l.filter(ImageFilter.GaussianBlur(9))
    ImageDraw.Draw(l).text((W/2,H/2),s,font=f,fill=col,anchor='mm',direction='rtl',language='ar',stroke_width=st,stroke_fill=stc);l=l.rotate(ang,expand=True,resample=Image.BICUBIC);cv.alpha_composite(l,(max(0,int(cx-l.width/2)),max(0,int(cy-l.height/2)))) if cx-l.width/2>=0 and cy-l.height/2>=0 else cv.paste(l,(int(cx-l.width/2),int(cy-l.height/2)),l)
def tag(cv,x,y,s='تحقيقات',size=44,bg=(200,16,30)):
    f=ImageFont.truetype('T-ExtraBold.ttf',size);w=int(f.getlength(s,direction='rtl'))+48;d=ImageDraw.Draw(cv);d.rounded_rectangle([x-w,y,x,y+int(size*1.6)],8,fill=bg);d.text((x-w/2,y+size*.8),s,font=f,fill=(255,255,255),anchor='mm',direction='rtl',language='ar')
def vig(f,k=.75):
    h,w=f.shape[:2];x,y=np.meshgrid(np.linspace(-1,1,w),np.linspace(-1,1,h));return (f*(1-k*np.clip((x**2+y**2)/2,0,1))[...,None]).astype(np.uint8)
def pil(f):return Image.fromarray(f[...,::-1]).convert('RGBA')
def place(cv,im,x,y,w):
    im=im.resize((w,int(im.height*w/im.width)),Image.LANCZOS);cv.paste(im,(x,y),im)
def bgtv(W,H,z,x,y,red=(0.25,.25,1.35)):
    im=cv2.imread('ai/tv.jpg');g=cv2.warpAffine(im,np.float32([[z,0,x],[0,z,y]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);g=pop(g,1,1.5,10);gr=cv2.cvtColor(g,6).astype(np.float32);return vig(np.clip(np.stack([gr*r for r in red],2),0,255).astype(np.uint8),.6)
if __name__=='__main__':
    v='rawi_7N2QJqgaFaI.mp4'
    f=fr(v,84.2);c=cut(pop(f,1.15,1.15,4));c=keep(c,180,1330).crop((180,40,1330,900))
    # D1 visage + tele
    cv=pil(bgtv(1280,720,1.2,150,-70,(.22,.18,1.75)));st_,_=stroke(c,9,(255,255,255));place(cv,st_,-165,-16,1010);tag(cv,1250,24);T(cv,'ماذا',180,1020,235);T(cv,'قالت؟',205,975,440,(255,212,0),18,-2);cv.convert('RGB').save('out/m1.jpg',quality=93)
    # D2 avant / apres
    b=fr('rawi_f_BEVxIOQf8.mp4',154.5)[212:820,824:1916];L=pop(b,1.3,1.15,0);L=L[60:560,330:830];L=cv2.resize(L,(720,720),interpolation=cv2.INTER_CUBIC)
    R=pop(f[60:900,385:1225],1.2,1.2,2);R=cv2.resize(R,(720,720),interpolation=cv2.INTER_CUBIC);R=cv2.addWeighted(R,.86,np.full_like(R,(20,10,90)),.14,0)
    m=np.zeros((720,1280),np.uint8);cv2.fillPoly(m,[np.int32([[690,0],[1280,0],[1280,720],[590,720]])],255);A=np.zeros((720,1280,3),np.uint8);A[:,:720]=L;B=np.zeros_like(A);B[:,560:]=R;A[m>0]=B[m>0];cv2.line(A,(690,-5),(590,725),(255,255,255),10,cv2.LINE_AA)
    cv=pil(A);tag(cv,1250,22);tag(cv,190,24,'2016',62,(20,20,20));ImageDraw.Draw(cv).ellipse([345,330,500,455],outline=(235,20,30),width=11);T(cv,'ورقةٌ',150,300,612,(255,212,0),16);T(cv,'فضحَتها',135,965,628,(255,255,255),16);cv.convert('RGB').save('out/m2.jpg',quality=93)
    # couverture verticale
    f2=fr('rawi_961U8zqD13s.f399-sr.mp4',303.5);c2=cut(pop(f2,1.15,1.15,2)).crop((420,0,1500,960));cv=pil(bgtv(1080,1920,2.5,-1200,-120,(.2,.16,1.6)));s,_=stroke(c2,12,(255,255,255));place(cv,s,-190,790,1480);tag(cv,660,120,size=60);T(cv,'ماذا',230,540,370);T(cv,'قالت؟',290,540,600,(255,212,0),20,-2);cv.convert('RGB').save('out/cov2.jpg',quality=93)
    W=[cv2.resize(cv2.imread(f'out/{n}.jpg'),(960,540)) for n in('m1','m2')]+[cv2.copyMakeBorder(cv2.resize(cv2.imread('out/cov2.jpg'),(304,540)),0,0,328,328,cv2.BORDER_CONSTANT)]
    cv2.imwrite('q/m.jpg',np.hstack(W))
