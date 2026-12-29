# Umriss des Laeufers bei Nacht, damit das rote Zeichen hinter ihm steht (Tiefe)
import sys; import os,cv2,numpy as np,onnxruntime as o; import edit as E
s=o.InferenceSession('../../depth/model.onnx',providers=['CPUExecutionProvider']); k=E.KT+1; R=[]; os.makedirs('lauf',exist_ok=True)
for f in map(int,sys.argv[1:]):
    I=E.farbe(E.bild(k,f),k); j=cv2.resize(np.clip(I*1.8,0,1),(756,504))[...,::-1]; j=(j-[.485,.456,.406])/[.229,.224,.225]; d=s.run(None,{'pixel_values':j.transpose(2,0,1)[None].astype(np.float32)})[0][0]; d=(d-d.min())/(d.max()-d.min()); np.save(f'lauf/{f}.npy',d.astype(np.float16)); R.append(np.hstack([cv2.resize((I*255).astype(np.uint8),(450,300)),cv2.resize(cv2.cvtColor((d*255).astype(np.uint8),8),(450,300))]))
cv2.imwrite('t5.jpg',np.vstack([np.hstack(R[a:a+2]) for a in range(0,len(R)//2*2,2)]))
