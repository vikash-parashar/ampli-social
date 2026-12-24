# python tools/mix.py work/<id> -> work/<id>/final.mp4
import json,subprocess,sys
w=sys.argv[1];v=json.load(open(w+'/plan.json'));ins=['-i',w+'/video.mp4','-i',w+'/audio/music.wav'];f=[];n=len(v['vo']);D=v['dur']
for i,t in enumerate(v['vo']):
    ins+=['-i',f'{w}/l{i}.wav'];ms=int(t*1000);f.append(f'[{i+2}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{i}]')
f.append(''.join(f'[v{i}]' for i in range(n))+f'amix=inputs={n}:normalize=0,volume=1.6,apad=whole_dur={D},asplit=2[vo][sc]')
f.append(f'[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.45,afade=t=out:st={D-2}:d=2[mu]')
f.append('[mu][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350[duck]')
f.append(f'[duck][vo]amix=inputs=2:normalize=0,atrim=0:{D},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]')
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(f),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',w+'/final.mp4'],check=True);print('mixed',w)
