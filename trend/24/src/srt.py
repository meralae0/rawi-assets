import json,math
cl=json.load(open('clauses.json',encoding='utf8'));LEAD=0.5
def ts(x):
    h=int(x//3600);m=int(x%3600//60);s=x%60;return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s-int(s))*1000)):03d}".replace(',1000',',999')
out=[];n=1
for a,b,t in cl:
    w=t.split();k=max(1,math.ceil(len(w)/9));per=math.ceil(len(w)/k)
    chunks=[w[i:i+per] for i in range(0,len(w),per)];tot=sum(len(' '.join(c)) for c in chunks);s=a
    for c in chunks:
        e=s+(b-a)*len(' '.join(c))/tot
        out.append(f"{n}\n{ts(s+LEAD)} --> {ts(e+LEAD-0.02)}\n{' '.join(c)}\n");n+=1;s=e
open('t24_ar.srt','w',encoding='utf8').write('\n'.join(out));print(n-1)
