import json,subprocess,os,glob,sys
sys.path.insert(0,'/home/claude/t26')
from plan26 import PLAN,S,NUMGFX,STAMPS,CHAPTERS
os.chdir('/home/claude/t26');os.makedirs('clips',exist_ok=True)
W,H,FPS=1920,1080,25;LEAD=0.5;TAIL=0.6;END=3.0
cl=json.load(open('clauses.json',encoding='utf8'))
vd=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','voice.wav']))
def run(c): subprocess.run(c,check=True)
PRE={'AP':'crop=480:360:80:0,','EV':'crop=480:360:80:0,','CNN':'crop=600:400:20:28,','F24':'crop=600:440:16:8,','FM':'crop=600:440:16:8,','F3':'crop=600:440:16:8,','F9':'crop=600:440:16:8,','FW':'crop=600:440:16:8,','FA':'crop=600:440:16:8,','A10':'crop=600:440:20:8,','A24':'crop=600:440:20:8,','CAP':'crop=1700:1100:110:60,'}
GRADE="eq=saturation=0.85:contrast=1.05,vignette=PI/5"
def src(k): return glob.glob(f'src/{S[k]}.*')[0]
def _vclip(k,st,d,out,n,nf=None):
    f=nf or int(round(d*FPS));z=f"1.0+0.06*on/{f}" if n%2==0 else f"1.06-0.06*on/{f}"
    vf=(PRE.get(k,'')+f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS},"
        f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},{GRADE},format=yuv420p")
    run(['ffmpeg','-y','-loglevel','error','-ss',str(st),'-t',f'{d+1:.3f}','-i',src(k),'-vf',vf,'-an','-frames:v',str(f),'-c:v','libx264','-preset','veryfast','-crf','19',out])
def vclip(k,st,d,out,n,nf,hold=False):
    if nf>3.0*FPS and not hold:
        m=int(-(-nf//int(2.6*FPS)));parts=[];base_=nf//m
        for q in range(m):
            fq=base_+(1 if q<nf-base_*m else 0)
            o=out.replace('.mp4',f'_s{q}.mp4');_vclip(k,st+q*3.0,fq/FPS,o,n+q,fq);parts.append(o)
        open(out+'.txt','w').write(''.join(f"file '{os.path.basename(p)}'\n" for p in parts))
        run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',out+'.txt','-c','copy',out]);return
    _vclip(k,st,d,out,n,nf)
def gclip(gid,d,out,nf=None):
    ls=sorted(glob.glob(f'gfx/{gid}/l*.png'));n=len(ls);f=nf or int(round(d*FPS))
    ins=['-loop','1','-i',f'gfx/{gid}/bg.png'];fc=f"[0:v]scale=2112:1188,zoompan=z='1+0.10*on/{f}':x='iw/2-(iw/zoom/2)+40*on/{f}':y='ih/2-(ih/zoom/2)':d={f}:s={W}x{H}:fps={FPS}[b0]"
    span=min(d*0.6,n*1.2)
    for k,l in enumerate(ls):
        ins+=['-loop','1','-i',l];t=0.02+span*k/max(1,n)
        fc+=f";[{k+1}:v]format=rgba,fade=in:st={t:.2f}:d=0.3:alpha=1[o{k}];[b{k}][o{k}]overlay=x='if(lt(t,{t+0.3:.2f}),(1-(t-{t:.2f})/0.3)*-160,0)':y=0[b{k+1}]"
    fc+=f";[b{n}]vignette=PI/5,format=yuv420p"
    run(['ffmpeg','-y','-loglevel','error',*ins,'-filter_complex',fc,'-frames:v',str(f),'-r',str(FPS),'-c:v','libx264','-preset','veryfast','-crf','19',out])
starts=[c[0]+LEAD for c in cl];starts[0]=0;ends=starts[1:]+[vd+LEAD+TAIL]
import scenes26
only=set(int(x) for x in sys.argv[1:]) if len(sys.argv)>1 else None
shots=[];events=[];kinds=[]
for i,(t0,t1) in enumerate(zip(starts,ends)):
    specs=PLAN[i];F0=round(t0*FPS);F1=round(t1*FPS);nsp=len(specs)
    for j,s in enumerate(specs):
        fa=F0+(F1-F0)*j//nsp;fb=F0+(F1-F0)*(j+1)//nsp;nf=fb-fa;d=nf/FPS;t=fa/FPS
        out=f'clips/c{i:02d}_{j}.mp4';shots.append((out,d,t));kinds.append(s[0])
        if s[0]=='g':
            if only is None or i in only: gclip(s[1],d,out,nf)
            if s[1] in NUMGFX: events.append((t+0.2,'envelope_slide'))
            if s[1] in STAMPS: events.append((t+0.4,'stamp'))
        elif s[0]=='m':
            if only is None or i in only: getattr(scenes26,s[1])(d,out)
            events.append((t+0.2,'envelope_slide'))
        elif only is None or i in only: vclip(s[1],s[2],d,out,j,nf,len(s)>3)
    if i in CHAPTERS and i>0: events.append((t0-0.15,'page_turn_ms'))
gclip('endc',END,'clips/zz_end.mp4',int(END*FPS));shots.append(('clips/zz_end.mp4',END,ends[-1]));kinds.append('g')
json.dump({'shots':shots,'events':events,'kinds':kinds},open('timeline.json','w'))
open('clips/list.txt','w').write(''.join(f"file '{os.path.basename(o)}'\n" for o,_,_ in shots))
print(len(shots),'shots',sum(d for _,d,_ in shots))
