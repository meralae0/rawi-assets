import json,subprocess
M='/home/claude/rawi-assets/music/';S='/home/claude/rawi-assets/sfx/'
tl=json.load(open('timeline.json'));total=sum(d for _,d,_ in tl['shots'])
LEAD=0.5
# music bed
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',M+'enquete_mystery-detective-investigation-music.mp3','-i',M+'mystere_darkness-mystery.mp3','-i',M+'enquete_documentary-suspense.mp3','-i',M+'mystere_dark-mystery-piano.mp3','-i',M+'enquete_documentary.mp3',
 '-filter_complex','[0][1]acrossfade=d=4[a];[a][2]acrossfade=d=4[b];[b][3]acrossfade=d=4[c];[c][4]acrossfade=d=4,aresample=48000,aformat=channel_layouts=stereo[m]','-map','[m]','-t',str(total),'music.wav'],check=True)
ins=['-i','voice.wav','-i','music.wav'];fc=f"[0:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(LEAD*1000)}|{int(LEAD*1000)},apad=whole_dur={total},asplit=2[v][vs];[1:a]volume=0.20,afade=t=out:st={total-3}:d=3[mu];[mu][vs]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md]"
mixl=['[v]','[md]']
for k,(t,name) in enumerate(tl['events']):
    ins+=['-i',S+name+'.wav'];ms=int(max(0,t)*1000)
    fc+=f";[{k+2}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.35,adelay={ms}|{ms}[s{k}]";mixl.append(f'[s{k}]')
fc+=f";{''.join(mixl)}amix=inputs={len(mixl)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]"
subprocess.run(['ffmpeg','-y','-loglevel','error',*ins,'-filter_complex',fc,'-map','[out]','-c:a','pcm_s16le','-t',str(total),'mix.wav'],check=True)
print('mix ok',total)
