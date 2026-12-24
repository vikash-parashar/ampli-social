# python tools/tts.py content/videos/<id>.json work/<id> ; needs models/kokoro-v1.0.onnx + voices-v1.0.bin
import json,os,sys,soundfile as sf
from kokoro_onnx import Kokoro
spec=json.load(open(sys.argv[1]));work=sys.argv[2];os.makedirs(work+'/audio',exist_ok=True)
m=os.environ.get('KOKORO_DIR','models');k=Kokoro(m+'/kokoro-v1.0.onnx',m+'/voices-v1.0.bin')
lines=[s['vo'] for s in spec['shots']]+[spec['end_vo']];d=[]
for i,t in enumerate(lines):
    a,sr=k.create(t,voice=spec.get('voice','af_heart'),speed=spec.get('speed',1.0),lang='en-us');sf.write(f'{work}/l{i}.wav',a,sr);d.append(round(len(a)/sr,2))
json.dump(d,open(work+'/durs.json','w'));print(d)
