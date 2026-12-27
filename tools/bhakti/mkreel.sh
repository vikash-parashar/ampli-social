#!/bin/bash
# usage: mkreel.sh <id> ; needs <id>.json and <id>art/s0-7.jpg
set -e; id=$1; cd /home/user/bk; A=${id}art; mkdir -p $id/audio
(cd /home/user/depth && sed "s#/home/user/bk/art/#/home/user/bk/$A/#g" depth.py > depth_x.py && python3 depth_x.py >/dev/null)
python3 tts2.py $id.json $id >/dev/null
python3 -c "import json;S=json.load(open('$id.json'));P=json.load(open('$id/plan2.json'));P['brand']=S.get('brand','भक्ति कथा');json.dump(P,open('$id/plan2.json','w'),ensure_ascii=False)"
read DUR CUTS < <(python3 -c "import json;P=json.load(open('$id/plan2.json'));S=json.load(open('$id.json'));print(P['dur'],','.join(str(round(s['t0'],2)) for s in P['scenes']))")
python3 -c "import json;S=json.load(open('$id.json'));print(S['music'],S['key'],S['bpm'])" > $id/m.txt; read FL KEY BPM < $id/m.txt
python3 /home/user/ampli-social/tools/score.py $id --cuts $CUTS --dur $DUR --flavor $FL --key $KEY --bpm $BPM --seed 11 >/dev/null
python3 motion.py $id $A & node render3.js $id $A 8 >/dev/null; wait
ffmpeg -y -loglevel error -i $id/bg.mp4 -i $id/ov.mov -filter_complex "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]" -map "[v]" -c:v libx264 -preset veryfast -crf 18 $id/video.mp4; rm $id/ov.mov
FO=$(python3 -c "print($DUR-2)")
ffmpeg -y -loglevel error -i $id/video.mp4 -i $id/vo.wav -i $id/audio/music.wav -filter_complex "[2:a]volume=0.22,afade=t=out:st=$FO:d=2[m];[1:a]aresample=48000,aformat=channel_layouts=stereo,asplit[v][vs];[m][vs]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=400[md];[md][v]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]" -map 0:v -map "[a]" -c:v libx264 -preset slow -crf 25 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart -shortest $id/final.mp4
python3 - <<P
import subprocess
from PIL import Image
D=$DUR;ts=[1.5+i*(D-4)/7 for i in range(8)]
c=Image.new('RGB',(1080,960))
for i,t in enumerate(ts):
  subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',str(t),'-i','$id/final.mp4','-frames:v','1','-vf','scale=270:480','/tmp/st.jpg'],check=True)
  c.paste(Image.open('/tmp/st.jpg'),((i%4)*270,(i//4)*480))
c.save('$id/sheet.jpg')
P
echo done $DUR
