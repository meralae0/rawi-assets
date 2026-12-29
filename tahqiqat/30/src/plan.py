import os as _o,glob as _g
STYLE='style_carnet';NOFADE=1;MTR='page'
ONLY=tuple(int(x) for x in _o.environ['PARTS'].split(',')) if _o.environ.get('PARTS') else None
_h=_o.path.dirname(_o.path.abspath(__file__));FU=(0,0,1)
SRC={'Y':('rawi_YM-beG-jgW4.mp4',(.13,.05,.73),{'dn':1}),'J':('rawi_JsxPHWWBGbc.mp4',(.05,0,.77),{}),'E':('rawi_eUPIzH9yRhU.mp4',(.08,0,.74),{}),
'K':('rawi_kj3kvMcCttg.mp4',(0,.12,.755),{}),'X':('rawi_x2pnqW52OxQ.mp4',(0,.1,.79),{}),'N':('rawi_NUCVHdtzsqQ.mp4',(0.02,.02,.8),{}),'Q':('rawi_KTQX2TELAJQ.mp4',(.03,0,.78),{}),
'D':('rawi_nRiZWQ9BuCY.mp4',FU,{}),'P':('rawi_0nl0F-3ev44.mp4',FU,{'c':1.35})}
for f in _g.glob(_h+'/s/*.mp4'):
    i=_o.path.basename(f)[:-4];SRC[i[2] if i[:2]=='v_' else i]=(f,(0,.03,1) if i[:2]=='v_' else FU,{'dn':1,'c':1.0,'s':.8} if i[:2]=='v_' else {})
P=[]
def r(p,j,*L):
    for q in L:P.append((p,j,q[0],'r',q[1],q[2])+((q[3],) if len(q)>3 else ()))
def t(p,j,c,src,ss,*T):P.append((p,j,c,'t',('r',src,ss),T))
def m(p,j,c,*a):P.append((p,j,c,'m',a))
# --- مقدمة
r(0,0,('','e',7),('يفتح','e',26),('خلفه','a',10),('وهو','f',11),('غرفه','g',11),('كانه','k',4))
r(0,1,('','h',12),('انه','i',21),('جثه','g',19))
r(0,2,('','d',22),('ويسجلون','a',.3),('ولا','i',11),('السوال','h',20))
r(0,3,('','P',8),('وصل','4_3',0),('يحمل','4_1',0),('وبعد','23_0',3),('دخل','Y',142),('وفي','K',10))
r(0,4,('','Y',182));t(0,4,'9','Q',113,'num','9','صفحات','مكتوبة بخطّ اليد');r(0,4,('خراىط','Y',162),('فمن','X',82))
r(0,5,('','b',8),('لمحقق','N',50));m(0,5,'جمله','smart')
r(0,6,('','h',25),('ام','c',9));m(0,7,'','file')
# --- 1
t(1,0,'','D',216,'stamp','28 أغسطس 2003','إيري، بنسلفانيا');r(1,0,('مدينه','D',26),('يوم','D',245),('وفي','Y',98),('يرن','2_0',1))
t(1,1,'','Y',106,'stamp','1:30 بعد الظهر');r(1,1,('زبون','2_4',6),('لكن','6_2',2),('فتحول','3_1',1))
t(1,2,'','Y',131,'name','برايان ويلز','46 عامًا');r(1,2,('يعيش','22_2',2),('ويعمل','5_0',.5),('منذ','Y',100))
r(1,3,('','22_0',4),('ولم','18_0',5),('تذكروا','J',38),('بعد','Y',174))
r(1,4,('','4_1',.3),('ويركب','0_0',2));m(1,4,'العنوان','addr')
r(1,5,('','0_1',3),('ويبدا','1_1',2),('بيت','1_1',20),('وفي','Y',122),('يوجد','Y',118),('للتلفزيون','E',30.3),('واقف','Y',126))
m(1,6,'','three')
r(1,7,('','8_0',3),('وجدوا','1_1',34));m(1,7,'اثار','trace');r(1,7,('والموكد','27_3',1),('كما','1_1',46))
CHAP={(1,0):(1,'الطلبيّةُ الأخيرة',('r','D',220))}
AFTER={(0,7):'IN'};EX={}
import cv2,numpy as np,math
def _S():
    import style_carnet as S;return S
_pc={}
def still(fn,ss,w,vf='null'):
    k=(fn,ss,w)
    if k not in _pc:
        import subprocess;f=fn if '/' in fn else '/mnt/user-data/uploads/Downloads/'+fn;o=f'{_h}/ph/st_{abs(hash(fn))%9999 if 0 else _o.path.basename(fn)[:8]}_{ss}.png'
        if not _o.path.exists(o):subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-i',f,'-frames:v','1','-vf',vf,o])
        q=cv2.imread(o);_pc[k]=_S().frame(cv2.resize(q,(w,int(w*q.shape[0]/q.shape[1])),interpolation=cv2.INTER_CUBIC))
    return _pc[k]
def pic(f,q,cx,cy,a,t,at):
    S=_S();k=S.sm(S.E1(t,at,.35))
    if k>0:S.lay(f,q,cx,cy-26*(1-k),a+4*(1-k),.5,k)
    if k>.9:S.tape(f,cx,cy-q.shape[0]/2+4,a-4)
def push(f,t,d,z=.03):
    k=1+z*min(1,t/max(d,.1));M=np.float32([[k,0,960*(1-k)],[0,k,540*(1-k)]]);return cv2.warpAffine(f,M,(1920,1080),flags=cv2.INTER_LINEAR)
def maps(q,t,d,C):return push(globals()['m_'+q[0]](t,d),t,d)
V_=_h+'/s/v_'
def m_smart(t,d):
    S=_S();f=S.page();pic(f,still(V_+'h_gar.mp4',21,800),500,530,2.5,t,-1)
    S.pen(f,'«أنا أذكى رجلٍ',112,1740,440,t,1.0,.8,S.RED);S.pen(f,'في هذه الغرفة»',112,1740,592,t,1.9,.8,S.RED);S.line(f,(1735,640),(1010,646),S.E1(t,2.8,.35),S.INK,5);return f
def m_file(t,d):
    S=_S();f=S.page();S.pen(f,'الملفّ رقم 30',84,1740,280,t,.05,.45,S.INK);S.pen(f,'عاملُ البيتزا',190,1560,560,t,.4,.7,S.RED);S.pen(f,'والصفحاتُ التسع',150,1500,770,t,1.0,.7,S.INK);return f
def m_addr(t,d):
    S=_S();f=S.page();S.pen(f,'8631',210,1700,360,t,.5,.7,S.RED);S.pen(f,'شارع بيتش',130,1700,560,t,1.8,.7)
    S.pen(f,'المطعم',74,1010,300,t,2.6,.4);S.circle(f,1080,380,16,16,S.E1(t,2.7,.2),S.INK,8);p=[(1080-q*760+0,400+math.sin(q*3.1)*70+q*440) for q in np.linspace(0,1,90)];S.stroke(f,p,S.sm(S.E1(t,3.0,1.0)),S.INK,6)
    u=S.E1(t,3.9,.35)
    if u>0:S.line(f,(292,812),(350,872),min(1,u*2),S.RED,9,2);S.line(f,(350,812),(292,872),max(0,u*2-1),S.RED,9,3)
    S.pen(f,'5 دقائق',78,1010,640,t,3.6,.5,S.RED);return f
def m_three(t,d):
    S=_S();f=S.page();S.pen(f,'ماذا وقعَ هناك؟',120,1740,250,t,.1,.8,S.RED)
    for i,(n,y) in enumerate((('الرواية 1',450),('الرواية 2',620),('الرواية 3',790))):
        S.pen(f,n,92,1660,y,t,1.9+i*.5,.45);S.pen(f,'؟',120,1180,y+6,t,2.2+i*.5,.2,S.RED)
    pic(f,still('rawi_YM-beG-jgW4.mp4',118,720,'crop=iw*.73:ih*.73:iw*.13:ih*.05'),560,590,-2.5,t,.6);return f
def m_trace(t,d):
    S=_S();f=S.page();S.pen(f,'على التراب:',92,1740,280,t,.0,.4);S.pen(f,'آثارُ عجلات',110,1640,500,t,.35,.6,S.INK)
    for k in (0,1):
        for i in range(int(26*S.E1(t,.5,.9))):x=1010-i*34;y=430+k*70;S.line(f,(x,y),(x-14,y+26),1,S.INK,6,i)
    S.pen(f,'آثارُ حذاء',110,1640,780,t,1.3,.6,S.RED)
    for i in range(int(6*S.E1(t,1.5,.9)+.01)):x=960-i*140;y=740+(i%2)*56;S.stroke(f,S.ell(x,y,40,17),1,S.RED,5);S.stroke(f,S.ell(x+62,y,15,13),1,S.RED,5)
    return f
AMB=[((1,5,'ويبدا'),(1,6,0))] if ONLY else []
HIT=[];PEN=1   # coups « impact_thud » retirés : Alae les trouve gênants (29 déc.)
