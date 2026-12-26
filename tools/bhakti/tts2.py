import json,sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('/home/user/tts/kokoro-v1.0.onnx','/home/user/tts/voices-v1.0.bin')
S=json.load(open(sys.argv[1]));out=sys.argv[2];sr=24000
audio=[];t=0.6;audio.append(np.zeros(int(sr*0.6),np.float32));scenes=[]
for sc in S['scenes']:
  s0=t;phs=[]
  for txt,sp,pause in sc['ph']:
    a,r=k.create(txt,voice=S['voice'],speed=sp,lang='hi')
    # trim silence
    idx=np.where(np.abs(a)>0.01)[0];a=a[max(0,idx[0]-240):idx[-1]+480] if len(idx) else a
    phs.append({'text':txt,'t0':round(t,3),'t1':round(t+len(a)/sr,3)});audio+= [a,np.zeros(int(sr*pause),np.float32)];t+=len(a)/sr+pause
  scenes.append({'img':sc['img'],'move':sc['move'],'t0':round(s0,3),'t1':round(t,3),'ph':phs})
end=3.2;audio.append(np.zeros(int(sr*end),np.float32));
vo=np.concatenate(audio);vo/=np.abs(vo).max()/0.9;sf.write(out+'/vo.wav',vo,sr)
json.dump({'title':S['title'],'scenes':scenes,'dur':round(t+end,2)},open(out+'/plan2.json','w'),ensure_ascii=False);print(round(t+end,2))
