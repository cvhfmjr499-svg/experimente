import json,cv2,numpy as np,onnxruntime as o      # Mann im Flur sauber freigestellt, damit er im Licht bleibt
E=json.load(open('einzig.json'))['morgenroutine']['515'][:18]; s=o.InferenceSession('../matte/modnet.onnx',providers=['CPUExecutionProvider']); n=s.get_inputs()[0].name; T=[]
for k in E:
    i=cv2.imread(f'q/morgenroutine/{k:04d}.jpg'); h,w=i.shape[:2]; i=np.clip((i/255.)**.6,0,1); j=cv2.resize(i,(768,512))[...,::-1].astype(np.float32)*2-1
    T.append(cv2.resize(s.run(None,{n:j.transpose(2,0,1)[None]})[0][0,0],(w//2,h//2)))
T=np.array(T); np.savez('mann.npz',m=(T*255).astype(np.uint8)); print(T.shape,i.shape)
cv2.imwrite('m1.jpg',np.hstack([np.vstack([cv2.resize((i*255).astype(np.uint8),(640,427)) if q<0 else cv2.cvtColor((cv2.resize(T[q],(640,427))*255).astype(np.uint8),8) for q in p]) for p in((0,8),(4,17))]))
