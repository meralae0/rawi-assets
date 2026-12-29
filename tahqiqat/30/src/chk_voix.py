import struct,json,subprocess,numpy as np,sherpa_onnx,sys,re,difflib
sys.path.insert(0,'/home/claude/ep/30');from script import S
b=open(sys.argv[1],'rb').read();n=struct.unpack('<I',b[:4])[0];o=4+n;ks=[]
for k,s in json.loads(b[4:4+n]):
    if s>60000: open(k,'wb').write(b[o:o+s]);ks.append(k[:-4])
    o+=s
D='/home/claude/asr/sherpa-onnx-whisper-small/small-'
R=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=D+'encoder.int8.onnx',decoder=D+'decoder.int8.onnx',tokens=D+'tokens.txt',language='ar',task='transcribe',num_threads=2)
nm=lambda s:re.sub('[إأآ]','ا',re.sub('[ً-ْـ]','',s)).replace('ة','ه').replace('ى','ي');tok=lambda s:re.findall(r'[ء-ي]+|\d+',nm(s))
for k in ks:
    a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',k+'.wav','-f','f32le','-ar','16000','-ac','1','-']),np.float32)
    r=subprocess.run(['ffmpeg','-hide_banner','-i',k+'.wav','-af','silencedetect=n=-38dB:d=0.3','-f','null','-'],capture_output=True,text=True).stderr
    m=[float(e)-float(d)/2 for e,d in re.findall(r'silence_end: ([\d.]+) \| silence_duration: ([\d.]+)',r)];c=[0];T=len(a)/16000
    while T-c[-1]>25:
        q=[x for x in m if c[-1]+8<x<c[-1]+25];c.append(q[-1] if q else c[-1]+25)
    c.append(T);h=''
    for x,y in zip(c,c[1:]):
        st=R.create_stream();st.accept_waveform(16000,a[int(x*16000):int(y*16000)]);R.decode_stream(st);h+=' '+st.result.text
    A,B=tok(' '.join(S[k])),tok(h);q=difflib.SequenceMatcher(None,A,B,False);print('##',k,round(T,1),'s ratio',round(q.ratio(),2),len(A),len(B),'| fin:',' '.join(B[-7:]),flush=True)
    for op,i,j,p,z in q.get_opcodes():
        if op!='equal' and (j-i>=4 or z-p>=5):print('  ',op,'| texte:',' '.join(A[i:j]),'| entendu:',' '.join(B[p:z]))
