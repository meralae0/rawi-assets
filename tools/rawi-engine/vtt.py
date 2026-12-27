import re,sys
def load(f):
    o=[];last=''
    for b in re.split(r'\n\n',open(f,encoding='utf8').read()):
        m=re.search(r'(\d+):(\d+):([\d.]+) --> ',b)
        if not m:continue
        t=int(m[1])*3600+int(m[2])*60+float(m[3])
        for l in b[m.end():].split('\n')[1:]:
            l=re.sub(r'<[^>]+>','',l).strip()
            if l and l!=last:o.append((t,l));last=l
    return o
if __name__=='__main__':
    o=load(sys.argv[1]);buf='';t0=None
    for t,l in o:
        if t0 is None:t0=t
        buf+=' '+l
        if len(buf)>150:print(f'{t0:.0f}:{buf}');buf='';t0=None
    print(f'{t0}:{buf}')
