import re,subprocess,json
O=['0','1','2a','2b','3','4','5a','5b','5c','6','7','8a','8b','9'];G={'2a':1.6,'5a':.8,'5b':1.2,'8a':.8,'9':0}
t=0;P=[]
for k in O:
    r=subprocess.run(['ffmpeg','-hide_banner','-i',k+'.wav','-af','silencedetect=n=-38dB:d=0.3,ebur128','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r'silence_start: (-?[\d.]+)',r)];en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',r)]
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',k+'.wav']));I=float(re.findall(r'I:\s+(-[\d.]+) LUFS',r)[-1])
    a=max(0,en[0]-.1) if st and st[0]<.05 else 0;b=min(d,st[-1]+.15) if st and (len(en)<len(st) or en[-1]>d-.05) else d;g=G.get(k,1.5)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-to',str(b),'-i',k+'.wav','-af',f'volume={-17-I}dB,afade=t=in:d=0.02,afade=t=out:st={b-a-.05}:d=0.05,apad=pad_dur={g}','-ar','48000','-ac','1','n_'+k+'.wav'],check=True);P.append((k,t));t+=b-a+g;print(k,f'{int(P[-1][1]//60)}:{int(P[-1][1]%60):02d}',round(I,1))
open('list.txt','w').write('\n'.join(f"file 'n_{k}.wav'" for k in O))
subprocess.run('ffmpeg -v error -y -f concat -safe 0 -i list.txt -c copy voice.wav && ffmpeg -v error -y -i voice.wav -af alimiter=limit=0.84,volume=1dB -ac 2 -b:a 128k /mnt/user-data/outputs/Episode-30-voix-complete.mp3',shell=True,check=True);print('total',int(t//60),int(t%60))
