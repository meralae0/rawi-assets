import json,subprocess,re
B=json.load(open('chunks.json',encoding='utf8'))
res=[];off=0.0;parts=[]
for i,b in enumerate(B,1):
    f=f'voice/c{i}.wav'
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
    e=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','silencedetect=noise=-38dB:d=0.2','-f','null','-'],capture_output=True,text=True).stderr
    sil=list(zip([float(x) for x in re.findall(r'silence_start: ([\d.]+)',e)],[float(x) for x in re.findall(r'silence_end: ([\d.]+)',e)]))
    lead=sil[0][1] if sil and sil[0][0]<0.05 else 0
    tail=[s for s,_ in sil if _>=dur-0.05]; end=tail[0] if tail else dur
    lines=[l for l in b.split('\n') if l.strip()]
    w=[len(l) for l in lines]; tot=sum(w)
    exp=[];acc=0
    for k in range(len(lines)-1): acc+=w[k]; exp.append(lead+(end-lead)*acc/tot)
    G=[(s,e2) for s,e2 in sil if s>lead+0.2 and e2<end-0.1]
    n=len(exp);m=len(G);INF=1e9
    mids=[(g[0]+g[1])/2 for g in G]
    R=(end-lead)/tot
    def seg(a,b,k): # cost of line k spanning a..b
        d=b-a; e=w[k]*R; return abs(d-e)/max(1.0,e**0.5)*3
    # D[k][j]: line k ends at gap j
    D=[[INF]*m for _ in range(n)];P=[[-1]*m for _ in range(n)]
    for j in range(m): D[0][j]=seg(lead,mids[j],0)-4*(G[j][1]-G[j][0])
    for k in range(1,n):
        for j in range(m):
            best=INF;bj=-1
            for q in range(j):
                v=D[k-1][q]+seg(mids[q],mids[j],k)
                if v<best: best=v;bj=q
            if bj>=0: D[k][j]=best-4*(G[j][1]-G[j][0]);P[k][j]=bj
    j=min(range(m),key=lambda j:D[n-1][j]+seg(mids[j],end,n));sel=[]
    for k in range(n-1,-1,-1): sel.append(j);j=P[k][j]
    sel=sel[::-1];cuts=[(G[j][0]+G[j][1])/2 for j in sel]
    bounds=[lead]+cuts+[end]
    for k,l in enumerate(lines): res.append([round(off+bounds[k]-lead,2),round(off+bounds[k+1]-lead,2),l])
    parts.append((f,lead,end)); off+=(end-lead)+0.55
json.dump(res,open('clauses.json','w'),ensure_ascii=False,indent=0);json.dump(parts,open('parts.json','w'))
for i,(a,b,t) in enumerate(res): print(i,f'{a:7.2f} {b-a:5.2f} {len(t):4d} {len(t)/(b-a):5.1f}')
