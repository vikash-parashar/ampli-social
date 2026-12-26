import json,sys,numpy as np,soundfile as sf,subprocess
sid=sys.argv[1];P=json.load(open(f'{sid}/plan.json'));S=json.load(open('stories.json'))[sid]
sr=24000;vo=np.zeros(int((P['dur']+1)*sr),dtype=np.float32)
for i,t in enumerate(P['starts']):
  a,r=sf.read(f'{sid}/l{i}.wav',dtype='float32');s=int((t+.25)*sr);vo[s:s+len(a)]+=a[:len(vo)-s]
vo/=max(1e-6,np.abs(vo).max())/0.9;sf.write(f'{sid}/vo.wav',vo,sr)
cuts=','.join(str(round(x,2)) for x in [0]+P['starts'])
import os;os.makedirs(f'{sid}/audio',exist_ok=True)
subprocess.run(['python3','/home/user/ampli-social/tools/score.py',sid,'--cuts',cuts,'--dur',str(P['dur']),'--flavor',S['music'],'--key',S['key'],'--bpm',str(S['bpm']),'--seed','7'],check=True)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{sid}/video.mp4','-i',f'{sid}/vo.wav','-i',f'{sid}/audio/music.wav','-filter_complex',
 f"[2:a]volume=0.22,afade=t=out:st={P['dur']-2}:d=2[m];[1:a]aresample=48000,aformat=channel_layouts=stereo,asplit[v][vs];[m][vs]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=400[md];[md][v]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
 '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-shortest',f'{sid}/final.mp4'],check=True)
print('ok')
