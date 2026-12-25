import json,subprocess,numpy as np
from build import V,X,TOT,SH,P,v2t,INTRO
SR=48000
def pcm(f,a=0,d=None,af='anull',ch=1):
    c=['ffmpeg','-v','error','-i',f,'-ss',str(a)]+(['-t',str(d)] if d else [])+['-af',af,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'];x=np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).copy();return x.reshape(-1,ch)
M=np.zeros((int(TOT*SR)+SR,2),np.float32)
def put(x,t,g=1,fi=.02,fo=.05):
    x=x.copy();a,b=int(fi*SR),int(fo*SR)
    if len(x)>a+b:x[:a]*=np.linspace(0,1,a)[:,None];x[-b:]*=np.linspace(1,0,b)[:,None]
    i=int(t*SR);n=min(len(x),len(M)-i);M[i:i+n]+=x[:n]*g
vo={}
for i in range(1,8):vo[i]=pcm(f'src/v{i}.wav',af='loudnorm=I=-16:TP=-1.5:LRA=9')
for k,(p,j,s,en,pos,dur,_) in enumerate(V):
    a=max(0,s-.06);b=en+.15
    if k+1<len(V) and V[k+1][0]==p:b=min(b,V[k+1][2]-.03)
    put(vo[p][int(a*SR):int(b*SR)],pos)
AF='highpass=f=140,lowpass=f=6500,afftdn=nf=-32,dynaudnorm=f=200:g=7:p=0.7:m=12,loudnorm=I=-17:TP=-1.5:LRA=7'
from build import EXR,EXD,SRC,VD
AU={'E1':('aud_e4p7nYKLyLc.webm',218.0),'E2':('aud_uLjSTe3bI1s.webm',16.65),'E3':('rawi_f_BEVxIOQf8.mp4',128.6),'E4':('rawi_f_BEVxIOQf8.mp4',1518.1),'E5':('rawi_PaAuYaNf3q0.mp4',13.0),'E6':('aud_quE4jUiei_k.webm',94.6),'E7':('aud_7N2QJqgaFaI.webm',46.0)}
E={k:(VD+v[0],v[1],EXD[k],[]) for k,v in AU.items()}
AFX={'E2':AF,'E5':AF}
AF2='highpass=f=90,afftdn=nf=-35,loudnorm=I=-16.5:TP=-1.5:LRA=7'
for k,t,d,_ in X:
    if k in E:
        f,a,dd,bl=E[k];x=pcm(f,a,dd,AFX.get(k,AF2))
        for p,q in bl:
            i,j=int(p*SR),int(q*SR);y=np.sin(2*np.pi*620*np.arange(j-i)/SR)*.045;w=int(.02*SR);y[:w]*=np.linspace(0,1,w);y[-w:]*=np.linspace(1,0,w);x[i:j]=y[:,None]
        put(x,t,.95,.05,.12)
    if k=='IN':put(pcm(INTRO,0,8.3,'loudnorm=I=-16:TP=-1.5:LRA=11',2),t,.9,.02,.2)
    if k=='chap':put(pcm('/home/claude/rawi-assets/sfx/page_turn_ms.wav',ch=2),t+.05,.55)
env=pcm('/home/claude/rawi-assets/sfx/envelope_slide.wav',ch=2)
SF=[(2,.3,.2),(2,16.4,.2),(3,26.2,.1),(3,33,1.6),(5,57.2,.05),(4,24.5,1.3),(5,10.3,.2),(5,22,4.0),(6,11.4,.1),(6,26.3,.6),(6,39.6,1.4),(7,0,.3),(7,14,.1)]
for p,v,o in SF:put(env,v2t(p,v)+o,.4)
M=M[:int(TOT*SR)];M.tofile('mix.f32')
subprocess.run(f"ffmpeg -v error -y -f f32le -ar {SR} -ac 2 -i mix.f32 -af 'acompressor=threshold=-20dB:ratio=2.2:attack=8:release=160,loudnorm=I=-14:TP=-1.5:LRA=8,alimiter=limit=0.87:level=false,aresample=48000' -ar 48000 mix.wav",shell=True)
r=subprocess.run('ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true,silencedetect=n=-50dB:d=1.3 -f null -',shell=True,capture_output=True,text=True).stderr;print(r[-600:]);print([l for l in r.split('\n') if 'silence_' in l])
