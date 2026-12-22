import subprocess,cv2,numpy as np,json,glob
from PIL import Image,ImageDraw,ImageFont,ImageFilter
rng=np.random.default_rng(7);S='/home/claude/live/src/'
def fr(f,t):
  r=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',S+f,'-frames:v','1','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
  return np.frombuffer(r,np.uint8).reshape(1080,1920,3)
P=[('amelia','04-amelia.mp4',287.2,(300,120,1500,1080),1),('plane','04-amelia.mp4',51.8,(250,170,1550,1080),1),('prop','04-amelia.mp4',42.4,(0,130,1400,1080),1),
('smoke','12-texascity.mp4',212,(250,120,1750,1080),1),('crowd','12-texascity.mp4',17.5,(300,120,1700,1040),1),('wreck','12-texascity.mp4',338,(200,120,1700,1080),1),
('voyager','02-voyager.mp4',110.6,(400,40,1500,1000),0),('record','02-voyager.mp4',36.9,(330,130,1470,1000),0),('control','09-apollo.mp4',376.7,(150,120,1550,1050),1),
('chute','09-apollo.mp4',257.1,(620,40,1300,1040),0),('moon','09-apollo.mp4',233.2,(330,130,1560,1060),1),('shuttle','01-challenger.mp4',198,(200,130,1400,1000),0)]
meta={}
for n,f,t,(x0,y0,x1,y1),bw in P:
  im=fr(f,t)[y0:y1,x0:x1].copy()
  if bw:
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);g=cv2.createCLAHE(2.0,(4,4)).apply(g)
    im=cv2.merge([cv2.convertScaleAbs(g,alpha=.88),cv2.convertScaleAbs(g,alpha=.97),cv2.convertScaleAbs(g,alpha=1.03)])
  h,w=im.shape[:2];s=640/max(h,w);im=cv2.resize(im,(int(w*s),int(h*s)),interpolation=cv2.INTER_AREA)
  b=26;c=cv2.copyMakeBorder(im,b,b+(44 if not bw else 0),b,b,cv2.BORDER_CONSTANT,value=(214,226,232))
  c=np.clip(c+rng.normal(0,4,c.shape[:2])[...,None],0,255).astype(np.uint8);cv2.imwrite(f'tex/{n}.jpg',c,[1,93]);meta[n]=[c.shape[1]/c.shape[0]]
# cork
N=2048
def noise(sz,k):
  a=rng.random((sz,sz)).astype(np.float32);a=np.pad(a,k*3,mode='wrap');a=cv2.GaussianBlur(a,(0,0),k)[k*3:-k*3,k*3:-k*3];a-=a.mean();return a/a.std()
h=noise(N,2)*.5+noise(N,5)*.7+noise(N,14)*.35;big=cv2.resize(noise(512,40),(N,N))
col=np.zeros((N,N,3),np.float32);base=np.array([40,66,98],np.float32)
v=1+.16*h+.07*big;col=base*v[...,None];dk=(noise(N,4)>1.75).astype(np.float32);dk=cv2.GaussianBlur(dk,(0,0),1.2);col*=1-.55*dk[...,None]
lt=cv2.GaussianBlur((noise(N,3)>1.9).astype(np.float32),(0,0),1);col+=lt[...,None]*np.array([30,45,55])
cv2.imwrite('tex/cork.jpg',np.clip(col,0,255).astype(np.uint8),[1,93]);cv2.imwrite('tex/cork_b.jpg',np.clip(128+30*h-60*dk,0,255).astype(np.uint8),[1,93])
# thread
t=np.zeros((128,64),np.float32);yy,xx=np.mgrid[0:128,0:64];s=.5+.5*np.sin(2*np.pi*(xx/64*2+yy/128*2));t=s**.7
cv2.imwrite('tex/thread.png',np.clip(np.stack([25+20*t,18+22*t,90+150*t],-1)+rng.normal(0,8,(128,64,1)),0,255).astype(np.uint8));cv2.imwrite('tex/thread_b.png',(t*255).astype(np.uint8))
F=lambda z,b=1:ImageFont.truetype('TJ800.ttf' if b else 'TJ700.ttf',z,layout_engine=ImageFont.Layout.RAQM)
import shutil;shutil.copy('trend-24-src-TJ800.ttf','TJ800.ttf');shutil.copy('trend-24-src-TJ700.ttf','TJ700.ttf')
def paper(w,h,c=(222,210,182)):
  a=np.ones((h,w,3),np.float32)*c;n=cv2.resize(noise(256,8),(w,h));a*=(1+.035*n)[...,None];a+=rng.normal(0,4,(h,w,1))
  m=np.ones((h,w),np.float32);m[8:-8,8:-8]=0;m=cv2.GaussianBlur(m,(0,0),30);a*=(1-.5*m)[...,None];return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def T(d,x,y,t,f,c): d.text((x,y),t,font=f,fill=c,direction='rtl',language='ar',anchor='ra')
def doc(n,title,lines,stamp=None):
  im=paper(560,740);d=ImageDraw.Draw(im);T(d,510,50,title,F(46),(28,24,22));d.line((50,125,510,125),fill=(60,50,40),width=3)
  y=155
  for l in lines: T(d,510,y,l,F(27,0),(45,40,36));y+=48
  if stamp:
    s=Image.new('RGBA',(420,150));q=ImageDraw.Draw(s);q.rounded_rectangle((8,8,412,142),12,outline=(176,20,24,235),width=9);q.text((210,72),stamp,font=F(62),fill=(176,20,24,235),direction='rtl',language='ar',anchor='mm')
    s=s.rotate(14,expand=1,resample=Image.BICUBIC);im.paste(s,(60,500),s)
  im.save(f'tex/{n}.jpg',quality=93);meta[n]=[560/740]
doc('doc1','ملفّ التحقيق',['التاريخ: 16 أبريل 1947','الموقع: تكساس سيتي','الساعة: 9:12 صباحًا','الشاهد الأوّل رأى دخانًا','برتقاليًّا فوق الميناء.','لم يبتعد أحد.'],'سرّي للغاية')
doc('doc2','آخر رسالة',['2 يوليو 1937','الساعة 8:43','المحيط الهادئ','ثمّ صمت.','أين اختفت الطائرة؟'],'غير محلول')
doc('doc3','سجلّ المهمّة',['13 أبريل 1970','330 ألف كيلومتر','من الأرض','«لدينا مشكلة»','3 رجال… ومركبة واحدة'],None)
for n,t in [('l1','ملفات'),('l2','تحقيقات'),('l3','أرشيف'),('l4','ترند')]:
  im=Image.new('RGB',(560,190),(196,18,28));d=ImageDraw.Draw(im);d.rectangle((0,0,560,60),fill=(212,30,38));d.text((280,100),t,font=F(118),fill=(255,255,255),direction='rtl',language='ar',anchor='mm');im.save(f'tex/{n}.png')
# coupure journal pour le mot "الخبر"
im=paper(620,340,(236,229,210));d=ImageDraw.Draw(im);d.text((310,182),'خبر',font=F(250),fill=(16,14,14),direction='rtl',language='ar',anchor='mm');im.save('tex/khabar.jpg',quality=95)
json.dump(meta,open('tex/meta.json','w'))
# ---- logo : tracé
im=cv2.imread('logo2x.png');A=3.74;M=cv2.getRotationMatrix2D((562,315),A,1);R=cv2.warpAffine(im,M,(1160,900),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
cv2.imwrite('logo_rot.png',R);hsv=cv2.cvtColor(R,cv2.COLOR_BGR2HSV)
ye=((hsv[...,0]>18)&(hsv[...,0]<35)&(hsv[...,1]>120)&(hsv[...,2]>150));re=(((hsv[...,0]<6)|(hsv[...,0]>172))&(hsv[...,1]>150)&(hsv[...,2]>120))
bb=lambda m:[int(np.where(m.sum(0)>60)[0].min()),int(np.where(m.sum(1)>200)[0].min()),int(np.where(m.sum(0)>60)[0].max()),int(np.where(m.sum(1)>200)[0].max())]
Y,Rr=bb(ye),bb(re);print('jaune',Y,'rouge',Rr)
g=cv2.cvtColor(R,cv2.COLOR_BGR2GRAY)[Y[1]+30:Rr[1]-2,Y[0]+30:Y[2]-30];g=cv2.resize(g,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC);g=cv2.GaussianBlur(g,(0,0),5)
c,hi=cv2.findContours((g<92).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);out=[]
for i,k in enumerate(c):
  if hi[0][i][3]>=0 or cv2.contourArea(k)<3000: continue
  f=lambda q:[[p[0][0]/4+Y[0]+30,p[0][1]/4+Y[1]+30] for p in cv2.approxPolyDP(q,1.6,True)]
  o={'o':f(k),'h':[]};j=hi[0][i][2]
  while j>=0:
    if cv2.contourArea(c[j])>1500:o['h'].append(f(c[j]))
    j=hi[0][j][0]
  out.append(o);print(len(o['o']),len(o['h']),cv2.boundingRect(k))
# ---- textes vectoriels
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
def glyphs(path,text,rtl):
  tt=TTFont(path);
  if tt.flavor: tt.flavor=None;tt.save('pop.ttf');path='pop.ttf';tt=TTFont(path)
  gs=tt.getGlyphSet();face=hb.Face(hb.Blob.from_file_path(path));fo=hb.Font(face);b=hb.Buffer();b.add_str(text);b.guess_segment_properties();hb.shape(fo,b)
  x=0;R=[]
  for i,p in zip(b.glyph_infos,b.glyph_positions):
    pen=DecomposingRecordingPen(gs);gs[tt.getGlyphOrder()[i.codepoint]].draw(pen)
    V=[]
    for o,a in pen.value:
      if o=='qCurveTo':
        for z in range(len(a)-1):
          e=a[-1] if z==len(a)-2 else ((a[z][0]+a[z+1][0])/2,(a[z][1]+a[z+1][1])/2);V.append((o,(a[z],e)))
      else: V.append((o,a))
    R.append([[o,[[(q[0]+x+p.x_offset)/face.upem,(q[1]+p.y_offset)/face.upem] for q in a]] for o,a in V]);x+=p.x_advance
  return {'cmds':[c for r in R for c in r],'w':x/face.upem}
pp=[f for f in glob.glob('node_modules/@fontsource/poppins/files/poppins-latin-700-normal.woff2')][0]
W={'rawi':glyphs(pp,'RAWI ZONE',0)}
for k,t in {'wara':'وراء','kull':'كل','hikaya':'حكاية'}.items(): W[k]=glyphs('TJ800.ttf',t,1)
json.dump({'Y':Y,'R':Rr,'ar':out,'txt':W},open('tex/logo.json','w'))
i=[cv2.resize(cv2.imread(f),(300,240)) for f in sorted(glob.glob('tex/*.jpg'))]
while len(i)%7:i.append(i[0]*0)
cv2.imwrite('s_tex.jpg',np.vstack([np.hstack(i[j:j+7]) for j in range(0,len(i),7)]))
