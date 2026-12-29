"""alignement texte<->voix : segments voisés + DP ; donne temps de chaque phrase et de chaque mot"""
import re,numpy as np,subprocess,json,sys
SR=16000
DIA=re.compile('[\u064b-\u0652\u0670\u0640]')
def wlen(w):
    d=re.sub(r'\d+',lambda m:{1:'xxxxx',2:'xxxxxxxxx',3:'x'*13,4:'x'*18}.get(len(m[0]),'x'*18),w);n=len(re.sub(r'[^\w]','',DIA.sub('',d)))+.35*len(re.findall('[\u064b-\u0650\u0652]',d))+1.0*d.count('\u0651')
    return max(1.5,n)
def pcm(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
def voiced(x,mn=.13):
    n=int(.01*SR);r=np.sqrt(np.convolve(x**2,np.ones(n*2)/(n*2),'same')[::n]+1e-12);db=20*np.log10(r);th=np.percentile(db,95)-33;v=db>th
    seg=[];i=0
    while i<len(v):
        if v[i]:
            j=i
            while j<len(v) and v[j]:j+=1
            seg.append([i*.01,j*.01]);i=j
        else:i+=1
    o=[]
    for s in seg:
        if o and s[0]-o[-1][1]<mn:o[-1][1]=s[1]
        else:o.append(s)
    return [s for s in o if s[1]-s[0]>.06]
def phrases(t):return [p for p in re.split(r'(?<=[.؟!…:،])\s+',t.strip()) if p]
def align(f,lines):
    x=pcm(f);sg=voiced(x);ph=[(i,p) for i,l in enumerate(lines) for p in phrases(l)]
    L=[sum(wlen(w) for w in p.split()) for _,p in ph];tot=sum(b-a for a,b in sg);k=tot/sum(L);n,m=len(ph),len(sg)
    last=[j+1==n or ph[j+1][0]!=ph[j][0] for j in range(n)]
    # chaque phrase = suite de segments voisés ; une frontière de virgule peut tomber à l'intérieur d'un segment (fusion)
    INF=1e9;D=np.full((n+1,m+1),INF);B={};D[0,0]=0
    dur=np.cumsum([0]+[b-a for a,b in sg]);gap=[sg[i+1][0]-sg[i][1] for i in range(m-1)]+[1.]
    for i in range(n):
        for j in range(m):
            if D[i,j]>=INF:continue
            for g in range(1,4):
                if i+g>n:break
                
                ex=k*sum(L[i:i+g])
                for q in range(j+1,min(m,j+14)+1):
                    d=dur[q]-dur[j]
                    if d>ex*2.6+1.5:break
                    c=(np.log((d+.15)/(ex+.15)))**2*ex*3+(g-1)*.35+sum((3 if last[z] else 1.5 if ph[z][1][-1] in '.؟!…' else 0) for z in range(i,i+g-1))
                    G=gap[q-1];p=ph[i+g-1][1][-1];c+=max(0,(.45 if p in '.؟!…' else .2)-G)*(4 if last[i+g-1] else 2)
                    c+=sum(max(0,gap[z]-.42) for z in range(j,q-1))*1.5
                    if D[i,j]+c<D[i+g,q]:D[i+g,q]=D[i,j]+c;B[i+g,q]=(i,j)
    q=(n,m);cut=[]
    while q!=(0,0):p=B[q];cut.append((p,q));q=p
    cut.reverse();out=[[] for _ in lines];rep=[]
    for (i,j),(i2,j2) in cut:
        ws=[(a,w) for a in range(i,i2) for w in ph[a][1].split()];ln=[wlen(w) for _,w in ws];S=sum(ln);T=dur[j2]-dur[j];seg=sg[j:j2]
        def at(u,end=False):
            r=u*T
            for a,b in seg:
                if r<b-a or (end and r<=b-a+1e-6):return a+r
                r-=b-a
            return seg[-1][1]
        acc=0
        for (a,w),l in zip(ws,ln):out[ph[a][0]].append([w,round(at(acc/S),3),round(at((acc+l)/S,True),3)]);acc+=l
        rep.append((T/(k*S),ph[i][1][:30],seg[0][0]))
    return out,rep,D[n,m]
