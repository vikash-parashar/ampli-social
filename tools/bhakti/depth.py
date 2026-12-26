import onnxruntime as ort,numpy as np,cv2,sys
s=ort.InferenceSession('model.onnx',providers=['CPUExecutionProvider']);inp=s.get_inputs()[0].name
for i in range(8):
  im=cv2.imread(f'/home/user/bk/art/s{i}.jpg')[:,:,::-1].astype(np.float32)/255
  x=cv2.resize(im,(518,924));x=(x-[0.485,0.456,0.406])/[0.229,0.224,0.225];x=x.transpose(2,0,1)[None].astype(np.float32)
  d=s.run(None,{inp:x})[0][0];d=(d-d.min())/(d.max()-d.min());d=cv2.resize(d,(1080,1920));d=cv2.GaussianBlur(d,(0,0),6)
  cv2.imwrite(f'/home/user/bk/art/d{i}.png',(d*255).astype(np.uint8));print(i,flush=True)
