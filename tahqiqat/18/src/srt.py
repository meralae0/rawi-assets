import re,json
from build import V,X,SUB,FPS
o=[]
seg={int(k):v for k,v in json.load(open('vo.json')).items()}
VV=[]
for v in V:
    p,j,s_,en_,pos_,d_,t_=v
    C={(3,5):[(46.71,49.4),(50.02,53.88),(54.5,55.71),(56.28,58.13)],(5,6):[(51.28,53.54),(54.11,58.87),(59.64,62.7),(63.22,64.05),(64.62,65.69)]}.get((p,j))
    if C:
        T_=re.split(r'(?<=[.…])\s+|(?<=القديمة:)\s+',t_);assert len(T_)==len(C),T_
        VV+=[(p,j,a,b,pos_+a-s_,0,x) for (a,b),x in zip(C,T_)]
    else:VV.append(v)
for (p,j,s,en,pos,dur,txt) in VV:
    ws=re.split(r'(?<=[.؟:!…،])\s+',txt);L=[max(3,len(re.sub('[\u064b-\u0652]','',re.sub(r'\d+','xxxxxx',w)))) for w in ws];sg=[(max(a,s),min(b,en)) for a,b,_ in seg[p] if b>s and a<en];tot=sum(b-a for a,b in sg)
    def at(u):
        r=u*tot
        for a,b in sg:
            if r<=b-a+1e-6:return a+r
            r-=b-a
        return sg[-1][1]
    acc=0;S=sum(L);cur=[];t0=None;base=max(0,s-.06)
    for i,(w,l) in enumerate(zip(ws,L)):
        if t0 is None:t0=pos+at(acc/S+1e-6)-base
        acc+=l;cur.append(w)
        if len(' '.join(cur))>45 or i==len(ws)-1 or w[-1] in '.؟!…':o.append((t0,pos+at(min(1,acc/S))-base+.15,' '.join(cur)));cur=[];t0=None
for k,t,d,_ in X:
    for a,b,s in SUB.get(k,[]):o.append((t+a,t+b,s))
o.sort();f=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t%3600//60,t%60,round(t%1*1000)%1000)
o=[(a,min(b,o[i+1][0]-.02) if i+1<len(o) else b,s) for i,(a,b,s) in enumerate(o)]
open('out/markel_ar.srt','w').write('\n'.join(f'{i+1}\n{f(a)} --> {f(b)}\n{s}\n' for i,(a,b,s) in enumerate(o)))
print(len(o),min(b-a for a,b,_ in o));assert not re.search('[٠-٩]',open('out/markel_ar.srt').read())
for k,t,d,a in X:
    if k=='chap':print(int(t//60),'%02d'%int(t%60),a)
print([ (v[0],v[1],round(v[4])) for v in V if v[0]==7][:4])
from build import SH
T={}
for a,b,k,q in SH:T[k if k!='X' else q[0]]=T.get(k if k!='X' else q[0],0)+b-a
print({k:round(v,1) for k,v in T.items()})
