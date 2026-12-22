import subprocess,numpy as np
from scipy.signal import fftconvolve,butter,sosfilt
SR=48000;D=8.3;N=int(D*SR);dry=np.zeros((N+SR*3,2),np.float32);wet=dry.copy();rng=np.random.default_rng(3)
def ld(n): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'sfx/{n}.wav','-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def lp(x,f): return sosfilt(butter(2,f,'low',fs=SR,output='sos'),x,axis=0)
def add(n,at,pk=0,g=1,pan=0,send=.15,fi=.005,fo=.08,cut=None,low=None,mv=None):
  x=ld(n);s=at-pk
  if cut:x=x[:int(cut*SR)]
  if s<0:x=x[int(-s*SR):];s=0
  if low:x=lp(x,low)
  L=len(x);e=np.ones(L);a=int(fi*SR);b=min(L,int(fo*SR));e[:a]=np.linspace(0,1,a)**(2.2 if fi>1 else 1);e[-b:]*=np.linspace(1,0,b)
  p=np.linspace(mv[0],mv[1],L) if mv else np.full(L,pan);x=x*e[:,None]*g;x[:,0]*=np.cos((p+1)*np.pi/4)*1.414;x[:,1]*=np.sin((p+1)*np.pi/4)*1.414
  i=int(s*SR);L=min(L,len(dry)-i);dry[i:i+L]+=x[:L];wet[i:i+L]+=x[:L]*send
add('drone_low',0,0,.2,fi=.3,fo=1.2,cut=8.3,send=.1);add('clock_tick',.3,0,.35,cut=3.1,fo=.5,send=.4)
for t,g in((.14,.35),(.28,.55)):add('shutter',t,.05,g,pan=.3,send=.3)
for t in(.81,1.69,2.49):add('whoosh_soft',t,1.08,.75,mv=(-.8,.8));add('shutter',t+.3,.05,.4,send=.5);add('heartbeat_kick',t+.3,.05,.3,low=160)
add('riser_long',3.86,7.01,.5,fi=3.9,send=.2,cut=7.1,fo=.06);add('reverse_swell',3.96,2.19,1.6,fi=.4,cut=2.25,fo=.03);add('swoosh_long',3.86,2.84,.5,fi=1.2,fo=.1)
q=np.ones(len(dry));i0,i1=int(3.84*SR),int(3.995*SR);q[i0:i1]=.06;q[i0-960:i0]=np.linspace(1,.06,960);dry*=q[:,None];wet*=q[:,None]
add('boom_cinematic',4.0,.02,1.0,fo=1.5,cut=3.6,send=.25);add('heartbeat_kick',4.0,.03,.8,low=140);add('impact_thud',4.2,.08,.42,low=1800,send=.35);add('swirl',4.25,.5,.35,mv=(.7,-.7),fo=.5)
for t,g,p in((5.03,.5,.5),(5.7,.42,.15)):add('whoosh_light',t,.2,g,pan=p,cut=.8,fo=.4,send=.3)
add('page_flip',6.12,.78,.8,pan=-.1,send=.25);add('whoosh_soft',6.72,1.08,.42,mv=(.2,-.5));add('heartbeat_kick',6.86,.05,.6,low=170,send=.4);add('boom_short',6.86,.02,.3,low=500,send=.5)
add('envelope_slide',7.25,.49,2.0,mv=(.7,-.7));add('typewriter_bell',7.62,.06,.45,send=1.2)
ir=rng.normal(0,1,(int(2.4*SR),2))*np.exp(-np.arange(int(2.4*SR))/SR*2.9)[:,None];ir=lp(ir,5200);ir/=np.sqrt((ir**2).sum(0));ir0=ir*np.exp(-np.arange(len(ir))/SR*3)[:,None]
w=np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(dry)] for c in(0,1)],1)*1.0
m=(dry+w)[:N]
# voix : 3 segments resserrés, x1.15
def seg(a,b): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','vA.wav','-af',f'atrim={a}:{b},asetpts=PTS-STARTPTS,atempo=1.15,highpass=f=65,equalizer=f=130:t=q:w=1:g=2.5,equalizer=f=320:t=q:w=1.2:g=-2,equalizer=f=3400:t=q:w=1:g=3.5,acompressor=threshold=-24dB:ratio=3.5:attack=4:release=90:makeup=3','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
vo=np.zeros(N,np.float32)
for a,b,t in((0,1.05,4.15),(1.74,3.92,5.05),(4.44,5.58,6.82)):
  x=seg(a,b);x[:240]*=np.linspace(0,1,240);x[-2400:]*=np.linspace(1,0,2400);i=int(t*SR);L=min(len(x),N-i);vo[i:i+L]+=x[:L]*(1.22 if a==0 else 1)
vo/=np.sqrt(np.mean(vo[np.abs(vo)>.02]**2))
env=np.sqrt(np.convolve(vo**2,np.ones(4800)/4800,'same'));k=np.convolve(np.clip(env/.5,0,1),np.ones(3600)/3600,'same')
m*=(1-.62*k)[:,None];rv=np.stack([fftconvolve(vo,ir[:N,c])[:N] for c in(0,1)],1)if 0 else 0
V=vo[:,None]*.30
VR=np.stack([fftconvolve(vo,ir0[:,c])[:N] for c in(0,1)],1)*.045;m=(m+V+VR)*.8;m[-int(.35*SR):]*=np.linspace(1,0,int(.35*SR))[:,None]**1.3;m=np.tanh(m*1.1)
m.astype(np.float32).tofile('mix.f32')

(V+VR).astype(np.float32).tofile('vo.f32');(m-0).astype(np.float32)
b=lambda a,c:20*np.log10(np.sqrt(np.mean(a[int(c[0]*SR):int(c[1]*SR)]**2))+1e-9)
bed=np.fromfile('mix.f32',np.float32).reshape(-1,2)-np.tanh((V+VR)*1.1)*0-(V+VR)
for c in((4.2,4.9),(5.1,5.6),(5.75,6.6),(6.9,7.6)):print(c,'voix',round(b(V,c),1),'fond',round(b(bed,c),1))
