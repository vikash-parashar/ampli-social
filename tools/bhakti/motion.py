import json,sys,numpy as np,cv2,subprocess
d=sys.argv[1];art=sys.argv[2];P=json.load(open(f'{d}/plan2.json'));W,H=1080,1920;fps=30;N=int(np.ceil(P['dur']*fps))
IM={};DP={}
def load(i):
  if i not in IM:
    IM[i]=cv2.imread(f'{art}/s{i}.jpg');dp=cv2.imread(f'{art}/d{i}.png',0).astype(np.float32)/255;DP[i]=dp
  return IM[i],DP[i]
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
def ease(u):return u*u*(3-2*u)
def frame(sc,t,k):
  im,dp=load(sc['img']);dur=sc['t1']-sc['t0']+1.4;u=min(1,max(0,(t-sc['t0']+0.7)/dur));e=ease(u)
  mv=sc['move'];z=1.10;dx=dy=0
  if mv=='in':z=1.06+.10*e
  elif mv=='left':dx=30-60*e
  elif mv=='right':dx=-30+60*e
  elif mv=='up':dy=40-80*e
  elif mv=='down':dy=-40+80*e
  # parallax camera drift
  px=18*np.sin(2*np.pi*t/9+k);py=10*np.sin(2*np.pi*t/11+k*1.7)
  m=np.clip((dp-0.42)/0.25,0,1)  # near (characters)
  far=np.clip((0.35-dp)/0.25,0,1)
  # breathing: vertical scale around a low anchor, only on near region
  br=0.010*np.sin(2*np.pi*t/3.6+k)
  sway=5.0*np.sin(2*np.pi*t/4.8+k*0.7)
  ddx=px*(dp-0.5)*2 + sway*m*(1-Y/H)*1.0
  ddy=py*(dp-0.5)*2 + br*(Y-H*0.85)*m
  # leaves / background shimmer
  ddx+=far*2.2*np.sin(Y/37+t*1.8)*np.sin(X/53+t*1.1)
  ddy+=far*1.6*np.sin(X/41+t*1.5)
  sx=(X-W/2)/z+W/2-dx-ddx; sy=(Y-H/2)/z+H/2-dy-ddy
  return cv2.remap(im,sx.astype(np.float32),sy.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
S=P['scenes']
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',f'{d}/bg.mp4'],stdin=subprocess.PIPE)
for n in range(N):
  t=n/fps;i=next((j for j,s in enumerate(S) if t<s['t1']),len(S)-1);sc=S[i]
  f=frame(sc,t,i)
  if i>0 and t-sc['t0']<0.7:
    a=(t-sc['t0'])/0.7;f=cv2.addWeighted(f,a,frame(S[i-1],t,i-1),1-a,0)
  ff.stdin.write(f.tobytes())
ff.stdin.close();ff.wait();print('bg done')
