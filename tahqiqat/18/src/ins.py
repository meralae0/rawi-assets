import json,numpy as np,wave
def rd(f):
    w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)
def wr(f,x):
    w=wave.open(f,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(np.clip(x,-32768,32767).astype(np.int16).tobytes());w.close()
S=24000;n=rd('src/n8.wav')
A=[(6.48,7.72,.32),(8.2,9.45,.5),(10.27,14.25,.5),(15.17,16.5,.45),(17.48,19.45,0)]
B=[(25.02,27.4,.45),(27.64,30.45,.28),(30.96,32.75,.65),(34.12,37.3,.4),(38.03,38.98,.45),(39.58,40.77,0)]
TA='التلفزيون نفسُه، هديّةُ أخيها. وفي ذلك الصباح، حكت النكتةَ لعاملِ التصليح. صدفةٌ غريبة… لكنّها ليست دليلًا.'
TB='لم تكن تتكلّمُ عن تلفزيون. كانت تقصدُ المبلغَ المكتوبَ في الورقة: 5 آلاف دولار. وهنا تذكّرَ المحقّقون النكتةَ القديمة: التلفزيون… والقاتلُ المأجور.'
al=json.load(open('al_v1.json'));vo=json.load(open('vo_v1.json'))
def go(p,cut,P,g,T,idx):
    v=rd(f'src/v{p}_v1.wav');out=[np.zeros(int(.35*S),np.float32)];t=cut+.35;segs=[]
    for a,b,gap in P:
        x=n[int(a*S):int(b*S)].copy()*g;k=int(.02*S);x[:k]*=np.linspace(0,1,k);x[-k:]*=np.linspace(1,0,k)
        segs.append([round(t+.06,3),round(t+len(x)/S-.06,3),'x']);out+=[x,np.zeros(int(gap*S),np.float32)];t+=len(x)/S+int(gap*S)/S
    out.append(np.zeros(int(.35*S),np.float32));I=np.concatenate(out);D=len(I)/S;c=int(cut*S);wr(f'src/v{p}.wav',np.concatenate([v[:c],I,v[c:]]))
    L=al[p-1];new=[]
    for l in L:
        if l[1]>=cut:l[1]+=D;l[2]+=D
    L.insert(idx,[p,segs[0][0],segs[-1][1],T])
    W=vo[str(p)]
    for w in W:
        if w[0]>=cut:w[0]+=D;w[1]+=D
    vo[str(p)]=sorted(W+segs);print(p,'D',D,segs);return D
go(3,46.3,A,1.1,TA,5);go(5,50.87,B,1.24,TB,6)
json.dump(al,open('al.json','w'),ensure_ascii=False);json.dump(vo,open('vo.json','w'),ensure_ascii=False)
