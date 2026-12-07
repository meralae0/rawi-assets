import json,subprocess,re
B=json.load(open('blocks.json',encoding='utf8'))
out=[];off=0.0
for i,b in enumerate(B,1):
    f=f'voice/v{i}.wav'
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
    e=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','silencedetect=noise=-35dB:d=0.22','-f','null','-'],capture_output=True,text=True).stderr
    ss=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',e)]; se=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',e)]
    sil=list(zip(ss,se))
    lead=sil[0][1] if sil and sil[0][0]<0.05 else 0
    tail=[s for s,_ in sil if _>=dur-0.05]; end=tail[0] if tail else dur
    lines=[l for l in b.split('\n') if l.strip()]
    w=[len(l) for l in lines]; tot=sum(w); acc=0; cuts=[]
    mids=[(s+e2)/2 for s,e2 in sil if s>lead+0.2 and e2<end-0.1]
    used=set()
    for k in range(len(lines)-1):
        acc+=w[k]; t=lead+(end-lead)*acc/tot
        cand=[m for m in mids if m not in used]
        best=min(cand,key=lambda m:abs(m-t)) if cand else t
        if abs(best-t)>2.5: best=t
        used.add(best); cuts.append(best)
    cuts=sorted(cuts)
    bounds=[lead]+cuts+[end]
    for k,l in enumerate(lines):
        out.append([round(off+bounds[k],2),round(off+bounds[k+1],2),l])
    off+=dur+0.4
json.dump(out,open('clauses.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
for a,b2,t in out: print(f'{a:7.2f} {b2:7.2f} {b2-a:5.2f} {len(t):4d}')
