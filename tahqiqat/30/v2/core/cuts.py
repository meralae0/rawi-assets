"""détection de coupes sensible aux scènes sombres -> cuts2/*.json"""
import subprocess,json,sys,re,numpy as np,os
def cuts(f):
    c='/home/claude/ep/cuts2/'+re.sub(r'\W','_',f)+'.json'
    if os.path.exists(c):return json.load(open(c))
    p=subprocess.Popen(['ffmpeg','-v','quiet','-threads','2','-i',f,'-an','-vf','fps=30,scale=64:36:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE);D=[];pr=None;B=64*36*3*3000
    while True:
        b=p.stdout.read(B)
        if not b:break
        a=np.frombuffer(b,np.uint8);a=a[:len(a)//6912*6912].reshape(-1,6912).astype(np.float32)
        q=np.vstack([pr if pr is not None else a[:1],a]);m=q.mean(1);D.append(np.abs(np.diff(q,axis=0)).mean(1)/(np.minimum(m[1:],m[:-1])*.5+np.maximum(m[1:],m[:-1])*.5+5));pr=a[-1:]
    d=np.concatenate(D);o=[]
    for i in range(1,len(d)):
        if d[i]>.22:
            w=np.r_[d[max(0,i-7):i],d[i+1:i+8]]
            if d[i]>=w.max() and d[i]>3.0*np.median(w)+.05:o.append(round(i/30,3))
    json.dump(o,open(c,'w'));return o
if __name__=='__main__':
    for f in sys.argv[1:]:print(os.path.basename(f),len(cuts(f)),flush=True)
