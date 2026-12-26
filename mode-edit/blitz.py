import cv2,numpy as np
L=[cv2.resize(cv2.imread(f'fr/{f:04d}.png',0),(48,32)).mean() for f in range(576)]; b=[]
for f in range(30,577):
    t=0; last=0
    for x in np.diff(L[f-30:f]):
        if abs(x)>25 and np.sign(x)!=last: t+=1; last=np.sign(x)
    b.append(t//2)
print('max',max(b),'Fenster ueber 3:',[(f,f+30) for f,x in enumerate(b) if x>3])
