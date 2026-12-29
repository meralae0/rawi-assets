"""aligne la voix du 30 : parties d'origine + 4 phrases ajoutées"""
import sys,json;sys.path[:0]=['.','/home/claude/ep/core']
from script import S,GROUPS,INS,EXTRA
from align import align
al={}
for f,[p] in GROUPS.items():
    L=[l for l in S[p] if l not in EXTRA];o,_,_=align(f'src/{f}.wav',L);al[p]=[[f,x] for x in o]
for p,i,f,k in INS:o,_,_=align(f'src/{f}.wav',[EXTRA[k]]);al[p].insert(i,[f,o[0]])
for p in al:assert len(al[p])==len(S[p]) and all(' '.join(w[0] for w in a[1])==' '.join(l.split()) for a,l in zip(al[p],S[p])),p
json.dump(al,open('al.json','w'),ensure_ascii=False);print({p:len(v) for p,v in al.items()})
