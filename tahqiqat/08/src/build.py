import json,subprocess,os,glob,sys
sys.path.insert(0,'/home/claude/t25');sys.path.insert(1,'/home/claude/t24')
from plan import PLAN,NUMGFX,CHAPTERS,STAMPS
from PIL import Image,ImageDraw
import gfx
os.chdir('/home/claude/t25'); os.makedirs('clips',exist_ok=True); os.makedirs('lt',exist_ok=True)
W,H,FPS=1920,1080,25; LEAD=0.5; TAIL=0.6; END=3.5
cl=json.load(open('clauses.json',encoding='utf8'))
vd=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','voice.wav']))
def run(c): subprocess.run(c,check=True)
def lowerthird(key,name,title):
    L=gfx.layer();d=ImageDraw.Draw(L)
    x1=W-80;w=max(len(name)*34,len(title)*22)+120;x0=x1-w
    d.rectangle([x0,H-250,x1,H-90],fill=(10,16,30,225));d.rectangle([x1-12,H-250,x1,H-90],fill=gfx.GOLD+(255,))
    gfx.txt(L,(x1-40,H-205),name,54,gfx.WHITE,anchor='rm');gfx.txt(L,(x1-40,H-130),title,34,gfx.GOLD,anchor='rm',b=False)
    p=f'lt/{key}.png';L.save(p);return p
SCALE=f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
def vclip(src,st,d,out,extra=None):
    if extra is None and d>3.4:
        k=int(-(-d//2.5));seg=d/k;parts=[]
        for q in range(k):
            o=out.replace('.mp4',f'_s{q}.mp4');_vclip(src,st+q*3.2,seg,o);parts.append(o)
        open(out+'.txt','w').write(''.join(f"file '{os.path.basename(p)}'\n" for p in parts))
        run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',out+'.txt','-c','copy',out]);return
    _vclip(src,st,d,out,extra)
def _vclip(src,st,d,out,extra=None):
    vf=SCALE+f",fps={FPS},format=yuv420p"
    inp=['-ss',str(st),'-t',f'{d:.3f}','-i',f'media/{src}.mpg']
    if extra: 
        run(['ffmpeg','-y','-loglevel','error',*inp,'-loop','1','-i',extra,'-filter_complex',f'[0:v]{SCALE},fps={FPS}[v];[1:v]format=rgba,fade=in:st=0.3:d=0.4:alpha=1[o];[v][o]overlay=0:0,format=yuv420p','-t',f'{d:.3f}','-an','-c:v','libx264','-preset','veryfast','-crf','19',out])
    else: run(['ffmpeg','-y','-loglevel','error',*inp,'-vf',vf,'-an','-c:v','libx264','-preset','veryfast','-crf','19',out])
def iclip(img,d,out,n,extra=None):
    f=int(round(d*FPS)); z=f"1+0.08*on/{f}" if n%2==0 else f"1.08-0.08*on/{f}"
    src=glob.glob(f'img/{img}.*')[0]
    im=Image.open(src)
    portrait=im.height>im.width*0.8
    if portrait:
        fc=(f"[0:v]scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,gblur=sigma=40,eq=brightness=-0.18[bg];"
            f"[0:v]scale=-2:1900[fg];[bg][fg]overlay=(W-w)*0.62:(H-h)/2,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={f}:s={W}x{H}:fps={FPS}")
    else:
        fc=f"[0:v]scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={f}:s={W}x{H}:fps={FPS}"
    if extra: fc+=f"[v];[1:v]format=rgba,fade=in:st=0.3:d=0.4:alpha=1[o];[v][o]overlay=0:0,format=yuv420p"
    else: fc+=",format=yuv420p"
    ins=['-loop','1','-i',src]+(['-loop','1','-i',extra] if extra else [])
    run(['ffmpeg','-y','-loglevel','error',*ins,'-filter_complex',fc,'-t',f'{d:.3f}','-r',str(FPS),'-c:v','libx264','-preset','veryfast','-crf','19',out])
def gclip(gid,d,out):
    ls=sorted(glob.glob(f'gfx/{gid}/l*.png'));n=len(ls);f=int(round(d*FPS))
    ins=['-loop','1','-i',f'gfx/{gid}/bg.png'];fc=f"[0:v]scale=2112:1188,zoompan=z='1+0.05*on/{f}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={f}:s={W}x{H}:fps={FPS}[b0]"
    span=min(d*0.6,n*1.4)
    for k,l in enumerate(ls):
        ins+=['-loop','1','-i',l]; t=0.15+span*k/max(1,n)
        fc+=f";[{k+1}:v]format=rgba,fade=in:st={t:.2f}:d=0.45:alpha=1[o{k}];[b{k}][o{k}]overlay=x='if(lt(t,{t+0.45:.2f}),(1-(t-{t:.2f})/0.45)*40,0)':y=0[b{k+1}]"
    fc+=f";[b{n}]format=yuv420p"
    run(['ffmpeg','-y','-loglevel','error',*ins,'-filter_complex',fc,'-t',f'{d:.3f}','-r',str(FPS),'-c:v','libx264','-preset','veryfast','-crf','19',out])
    return [0.15+span*k/max(1,n) for k in range(n)]
starts=[c[0]+LEAD for c in cl]; starts[0]=0
ends=starts[1:]+[vd+LEAD+TAIL]
shots=[];events=[]  # sfx events
only=set(int(x) for x in sys.argv[1:]) if len(sys.argv)>1 else None
for i,(t0,t1) in enumerate(zip(starts,ends)):
    specs=PLAN[i];n=len(specs);D=t1-t0
    # weight: graphics get more time
    wts=[1.4 if s[0]=='g' else 1.0 for s in specs];tw=sum(wts)
    t=t0
    for j,s in enumerate(specs):
        d=D*wts[j]/tw; out=f'clips/c{i:02d}_{j}.mp4'; shots.append((out,d,t))
        if s[0]=='g':
            if only is None or i in only: tl=gclip(s[1],d,out)
            if s[1] in NUMGFX: events.append((t+0.2,'envelope_slide'))
            if s[1] in STAMPS: events.append((t+0.25,'stamp'))
        elif only is None or i in only:
            if s[0]=='v': vclip(s[1],s[2],d,out)
            elif s[0]=='i': iclip(s[1],d,out,j)
            elif s[0]=='n':
                lt=lowerthird(f'{i}_{j}',s[2],s[3]); kind,*rest=s[1].split(':')
                if kind=='i': iclip(rest[0],d,out,j,lt)
                else: vclip(rest[0],float(rest[1]),d,out,lt)
        t+=d
    if i in CHAPTERS and i>0: events.append((t0-0.15,'page_turn_ms'))
# endcard
import gfx25
E2=gfx25.paper();L=gfx.layer();gfx.txt(L,(W/2,H/2-40),'Rawi Zone',150,(178,24,24),ar=False,shadow=False);gfx.txt(L,(W/2,H/2+110),'@rawizonetv',60,(35,28,22),ar=False,shadow=False)
E2=E2.convert('RGBA');E2.alpha_composite(L);E2.convert('RGB').save('gfx/endcard.png')
os.makedirs('gfx/endc',exist_ok=True);gfx25.paper().save('gfx/endc/bg.png');L.save('gfx/endc/l0.png')
gclip('endc',END,'clips/zz_end.mp4');shots.append(('clips/zz_end.mp4',END,ends[-1]))
json.dump({'shots':shots,'events':events},open('timeline.json','w'))
open('clips/list.txt','w').write(''.join(f"file '{os.path.basename(o)}'\n" for o,_,_ in shots))
print(len(shots),'shots',sum(d for _,d,_ in shots))
