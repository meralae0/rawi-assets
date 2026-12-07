import json,subprocess,sys,os,math
sys.path.insert(0,'/home/claude/t25');sys.path.insert(1,'/home/claude/t24');from plan import PLAN
import gfx
from PIL import Image
os.chdir('/home/claude/t25')
W,H,FPS=1080,1920,25;LEAD=0.5
tl=json.load(open('timeline.json'));cl=json.load(open('clauses.json',encoding='utf8'))
# map shot -> spec type
kinds=[]
for i in sorted(PLAN):
    for s in PLAN[i]: kinds.append(s[0])
kinds.append('g')
def build(name,c0,c1):
    t0=cl[c0][0]+LEAD-0.15; t1=cl[c1][1]+LEAD+0.08
    os.makedirs(f'v_{name}',exist_ok=True);parts=[]
    for k,(out,d,st) in enumerate(tl['shots']):
        a=max(t0,st);b=min(t1,st+d)
        if b-a<0.05: continue
        ss=a-st;o=f'v_{name}/p{k:03d}.mp4'
        if kinds[k]=='g':
            vf=(f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=30,eq=brightness=-0.25[bg];"
                f"[b]scale=1600:-2,crop=1080:900:(iw-1080)/2:0[fg];[bg][fg]overlay=0:330,format=yuv420p")
            # graphics: keep center 1080 of 1600-wide -> text may be cut; use full fit instead
            vf=(f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=30,eq=brightness=-0.25[bg];"
                f"[b]scale=1300:-2,crop=1080:ih:110:0[fg];[bg][fg]overlay=0:380,format=yuv420p")
        else:
            vf=f"scale=-2:{H},crop={W}:{H},format=yuv420p"
        subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',f'{ss:.3f}','-t',f'{b-a:.3f}','-i',out,'-filter_complex',vf,'-r',str(FPS),'-an','-c:v','libx264','-preset','veryfast','-crf','20',o],check=True)
        parts.append(o)
    # endcard 1.5s
    E=Image.new('RGB',(W,H),gfx.NAVY);L=Image.new('RGBA',(W,H));gfx.txt(L,(W/2,H/2-60),'Rawi Zone',130,gfx.GOLD,ar=False);gfx.txt(L,(W/2,H/2+70),'الحلقة كاملة على يوتيوب',58,gfx.WHITE);gfx.txt(L,(W/2,H/2+160),'@rawizonetv',44,gfx.GREY,ar=False)
    E=E.convert('RGBA');E.alpha_composite(L);E.convert('RGB').save(f'v_{name}/end.png')
    subprocess.run(['ffmpeg','-y','-loglevel','error','-loop','1','-i',f'v_{name}/end.png','-t','1.6','-r',str(FPS),'-vf','format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','20',f'v_{name}/zend.mp4'],check=True)
    parts.append(f'v_{name}/zend.mp4')
    open(f'v_{name}/list.txt','w').write(''.join(f"file '{os.path.basename(p)}'\n" for p in parts))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'v_{name}/list.txt','-c','copy',f'v_{name}/v.mp4'],check=True)
    # captions ASS karaoke (word highlight), chunks <=4 words
    def ts(x): return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
    ev=[]
    for a,b,txt in cl[c0:c1+1]:
        w=txt.split();lens=[len(x)+1 for x in w];tot=sum(lens);cur=a;times=[]
        for L_ in lens: times.append((cur,cur+(b-a)*L_/tot));cur+=(b-a)*L_/tot
        for i in range(0,len(w),4):
            ch=w[i:i+4];tt=times[i:i+4]
            for j in range(len(ch)):
                s=tt[j][0]-t0+LEAD;e=(tt[j][1] if j<len(ch)-1 else tt[-1][1])-t0+LEAD
                line=' '.join(('{\\c&H05B7F2&}'+x+'{\\c&HFFFFFF&}') if q==j else x for q,x in enumerate(ch))
                ev.append(f"Dialogue: 0,{ts(max(0,s))},{ts(max(0,e))},Cap,,0,0,0,,{line}")
    hdr=f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Tajawal ExtraBold,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,8,3,2,60,60,560,-1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    open(f'v_{name}/cap.ass','w',encoding='utf8').write(hdr+'\n'.join(ev)+'\n')
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'v_{name}/v.mp4']))
    # progress bar right-to-left at top + audio from mix
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'v_{name}/v.mp4','-ss',f'{t0:.3f}','-t',f'{dur:.3f}','-i','mix.wav',
      '-filter_complex',f"[0:v]ass=v_{name}/cap.ass:fontsdir=/home/claude/t24/fonts,drawbox=x='{W}-{W}*t/{dur:.3f}':y=0:w='{W}*t/{dur:.3f}':h=10:color=0xF2B705:t=fill[v];[1:a]afade=t=out:st={dur-1.8:.2f}:d=1.6[a]",
      '-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','20','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-movflags','+faststart',f't25_{name}.mp4'],check=True)
    print(name,dur)
build(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
