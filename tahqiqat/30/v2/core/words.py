"""python3 words.py fichier.vtt a-b a-b ... : mots horodatés"""
import re,sys
t=open(sys.argv[1]).read();s=lambda x:sum(float(a)*b for a,b in zip(x.split(':'),(3600,60,1)));W=[]
for m in re.finditer(r'(\d\d:\d\d:\d\d\.\d+)(?: --> \S+.*\n)([^\n]*\n[^\n]*<c>[^\n]*)',t):
    l=m[2].split('\n')[-1];W.append((s(m[1]),re.match(r'[^<]*',l)[0]));W+=[(s(a),b.strip()) for a,b in re.findall(r'<(\d\d:\d\d:\d\d\.\d+)><c>([^<]*)</c>',l)]
for r in sys.argv[2:]:
    a,b=map(float,r.split('-'));print(r,' '.join(f'{w}@{q:.1f}' if i%3==0 else w for i,(q,w) in enumerate([x for x in W if a<=x[0]<=b])))
