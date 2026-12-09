import sys;sys.path.insert(0,'/home/claude/t26')
from mapanim import *
import pickle,os
def base(name):
    p=f'/home/claude/t26/geo/base_{name}.pkl'
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    b=Base((-78.3,37.4,-76.2,39.85),9000) if name=='reg' else Base((-126,23,-65,50),6000,usa=True)
    pickle.dump(b,open(p,'wb'));return b
BLUE=(30,70,170)
def m_region(d,out):
    b=base('reg');render(b,[(0,-77.3,38.85,2.2),(d,-77.05,38.92,0.75)],[
      {'t':0.3,'type':'pin','lon':-77.036,'lat':38.895,'txt':'واشنطن'},
      {'t':0.6,'type':'text','txt':'أكتوبر 2002','x':W/2,'y':120,'size':64}],d,out)
def m_oct3(d,out):
    b=base('reg');pts=[(-77.077,39.083,'2 أكتوبر · 17:20',(90,90,90)),(-77.05,39.04,'18:04',None),(-77.11,39.05,'3 أكتوبر · 7:41',None),(-77.065,39.08,'8:12',None),(-77.07,39.105,'8:37',None),(-77.075,39.025,'9:58',None),(-77.03,38.975,'21:20',None)]
    ev=[];step=(d-1.2)/len(pts)
    for i,(lo,la,tx,c) in enumerate(pts):
        e={'t':0.3+i*step,'type':'pin','lon':lo,'lat':la,'txt':tx,'size':30}
        if c: e['col']=c
        if i in (3,5): e['below']=True
        ev.append(e)
    ev.append({'t':d-1.0,'type':'text','txt':'6 قتلى في أقلَّ من 30 ساعة','x':W/2,'y':980,'size':60,'col':(255,210,0)})
    ev=[{'t':0,'type':'place','lon':lo,'lat':la,'txt':n} for lo,la,n in [(-77.15,39.085,'روكفيل'),(-77.0,39.0,'سيلفر سبرينغ'),(-77.0,39.06,'ويتون'),(-77.02,38.90,'واشنطن')]]+ev
    render(b,[(0,-77.05,39.02,0.55),(d,-77.06,39.03,0.45)],ev,d,out)
def m_spread(d,out):
    b=base('reg');pts=[(-77.52,38.29,'4 أكتوبر'),(-76.74,38.96,'7 أكتوبر'),(-77.47,38.75,'9 أكتوبر'),(-77.50,38.24,'11 أكتوبر'),(-77.17,38.86,'14 أكتوبر'),(-77.48,37.76,'19 أكتوبر'),(-77.07,39.08,'22 أكتوبر')]
    ev=[{'t':0.3,'type':'text','txt':'أين سيضرب غدًا؟','x':W/2,'y':990,'size':64,'col':(255,210,0)}];step=(d-1)/len(pts)
    for i,(lo,la,tx) in enumerate(pts): ev.append({'t':0.6+i*step,'type':'pin','lon':lo,'lat':la,'txt':tx,'size':32})
    render(b,[(0,-77.1,38.85,1.0),(d,-77.15,38.5,2.7)],ev,d,out)
def m_stops(d,out):
    b=base('reg');render(b,[(0,-77.0,39.05,0.7),(d,-76.85,39.17,0.85)],[
      {'t':0.3,'type':'pin','lon':-77.03,'lat':38.98,'txt':'3 أكتوبر · توقيف','col':BLUE,'size':36},
      {'t':1.2,'type':'route','pts':[(-77.03,38.98),(-76.85,39.12),(-76.61,39.29)],'d':1.8,'icon':1},
      {'t':3.0,'type':'pin','lon':-76.61,'lat':39.29,'txt':'8 أكتوبر · بالتيمور','col':BLUE,'size':36},
      {'t':min(d-1.2,4.2),'type':'text','txt':'«لا شيءَ مطلوب»','x':W/2,'y':980,'size':60,'col':(255,210,0)}],d,out)
def m_alabama(d,out):
    b=base('usa');render(b,[(0,-77.5,38.5,14),(d*0.6,-81.5,35.6,17),(d,-81.5,35.6,17.5)],[
      {'t':0.2,'type':'pin','lon':-77.04,'lat':38.9,'txt':'واشنطن','size':36},
      {'t':0.4,'type':'text','txt':'مكالمة · 17 أكتوبر','x':W/2,'y':110,'size':58},
      {'t':1.0,'type':'route','pts':[(-77.04,38.9),(-81,36.5),(-86.3,32.37)],'d':2.2,'icon':1},
      {'t':3.1,'type':'pin','lon':-86.3,'lat':32.37,'txt':'مونتغمري · ألاباما','size':40}],d,out)
def m_mobile(d,out):
    b=base('usa');render(b,[(0,-87,31.5,12),(d,-82,35,18)],[
      {'t':0.2,'type':'pin','lon':-88.04,'lat':30.69,'txt':'مكتب موبايل','size':36},
      {'t':0.4,'type':'text','txt':'21 أكتوبر · الأدلّة تطير إلى واشنطن','x':W/2,'y':110,'size':54},
      {'t':1.0,'type':'route','pts':[(-88.04,30.69),(-83,35.5),(-77.04,38.9)],'d':2.6,'icon':1},
      {'t':3.6,'type':'pin','lon':-77.04,'lat':38.9,'txt':'واشنطن','size':36},
      {'t':min(d-1.6,5.5),'type':'text','txt':'22 أكتوبر · البصمة تتطابق','x':W/2,'y':980,'size':58,'col':(255,210,0)}],d,out)
def m_tacoma(d,out):
    b=base('usa');render(b,[(0,-86,33,16),(d,-97,39,62)],[
      {'t':0.2,'type':'pin','lon':-86.3,'lat':32.37,'txt':'بصمة · ألاباما','size':34},
      {'t':0.8,'type':'route','pts':[(-86.3,32.37),(-104,42),(-122.44,47.25)],'d':2.4,'icon':1},
      {'t':3.1,'type':'pin','lon':-122.44,'lat':47.25,'txt':'توقيف سابق · ولاية واشنطن','size':36}],d,out)
def m_rest(d,out):
    b=base('reg');render(b,[(0,-77.3,39.35,0.9),(d,-77.56,39.49,0.32)],[
      {'t':0.4,'type':'text','txt':'24 أكتوبر · بعد منتصف الليل','x':W/2,'y':110,'size':56},
      {'t':1.6,'type':'pin','lon':-77.57,'lat':39.495,'txt':'موقف استراحة · قرب مايرزفيل','size':38}],d,out)
