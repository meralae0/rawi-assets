"""usage: python3 mkal.py  (dans le dossier de l'épisode) ; GROUPS dans script.py : {fichier:[parties]}"""
import sys,json,os;sys.path[:0]=['.','/home/claude/ep/core']
from script import S,GROUPS
from align import align
al={}
for f,ps in GROUPS.items():
    lines=[l for p in ps for l in S[p]];o,rep,c=align(f'src/{f}.wav',lines);k=0;print('==',f,round(float(c),2))
    for p in ps:al[p]=[[f,o[k+j]] for j in range(len(S[p]))];k+=len(S[p])
    for r,t,s in rep:print(f'{r:.2f}{" <<<" if not .72<r<1.38 else ""} {s:.2f} {t}')
json.dump(al,open('al.json','w'),ensure_ascii=False)
