import json,os,sys,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('/home/user/tts/kokoro-v1.0.onnx','/home/user/tts/voices-v1.0.bin')
S=json.load(open('stories.json'));sid=sys.argv[1];voice=sys.argv[2] if len(sys.argv)>2 else 'hf_alpha'
os.makedirs(sid,exist_ok=True);d=[]
for i,t in enumerate(S[sid]['lines']):
    a,sr=k.create(t,voice=voice,speed=0.92,lang='hi');sf.write(f'{sid}/l{i}.wav',a,sr);d.append(round(len(a)/sr,2))
json.dump(d,open(f'{sid}/durs.json','w'));print(d)
