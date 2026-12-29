import json,cv2,numpy as np,onnxruntime as o
E=json.load(open('einzig.json'))['morgenroutine']['515'][:18]; s=o.InferenceSession('../../depth/model.onnx',providers=['CPUExecutionProvider']); T=[]
for k in E:
    v=cv2.VideoCapture('../../m/samm/clips/morgenroutine.mp4'); v.set(1,k); i=v.read()[1]; j=cv2.resize(i,(672,378))[...,::-1].astype(np.float32)/255; j=(j-[.485,.456,.406])/[.229,.224,.225]
    T.append(s.run(None,{'pixel_values':j.transpose(2,0,1)[None].astype(np.float32)})[0][0])
T=np.array(T); a,b=np.percentile(T,[1,99]); T=np.clip((T-a)/(b-a),0,1); np.savez('flur.npz',t=T.astype(np.float16)); print(T.shape); v=cv2.resize(i,(672,378)); cv2.imwrite('t4.jpg',np.hstack([v]+[cv2.cvtColor((T[q]*255).astype(np.uint8),8) for q in(0,17)]))
