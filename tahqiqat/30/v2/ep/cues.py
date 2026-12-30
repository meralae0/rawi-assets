import sys;sys.path[:0]=['../core','.']
s=open('../core/engine.py').read().replace("SH=shots()","""
for q in P:
    try:cue(*q[:3])
    except Exception as x:print('!!',str(x)[:230])
""",1).split("def trans(k)")[0].replace("__file__","'/home/claude/ep/core/engine.py'")
exec(s)
import json
cur=None;U={};prev=None
E_=[(cue(*q[:3]),q) for q in P if not isinstance(q[2],str) or 1]
for k,(c,q) in enumerate(E_):
    n=min([x[0] for x in E_ if x[0]>c]+[x[1] for x in X if x[1]>c]+[TOT]);d=n-c
    if k and c<E_[k-1][0]:print('ORDRE',E_[k-1][1][:3],'->',q[:3])
    if d<1.3 or d>8:print('%.1fs'%d,q[:3],q[3:6] if q[3]!='t' else q[4])
    s=q[4] if q[3]=='t' else (q[3:] if q[3]!='m' else None)
    if s and s[0]=='r':
        fn=SRC[s[1]][0];fn=VD+fn if '/' not in fn else fn;a,v=fit(fn,s[2],d);iv=(a,a+d*v)
        if v<.6:print('ralenti %.2f'%v,q[:3],s[:3],'%.1fs'%d)
        for (a2,b2,q2) in U.get(fn,[]):
            if iv[0]<b2-.15 and a2<iv[1]-.15:print('DOUBLON',q[:3],s[:3],'<->',q2[:3])
        U.setdefault(fn,[]).append((*iv,q))
    elif s and s[0]=='a':
        if s[1] in U and U[s[1]]!=k-1:print('DOUBLON IA',s[1],q[:3])
        U[s[1]]=k
print('total %d:%02d'%(TOT//60,TOT%60),len(P))
