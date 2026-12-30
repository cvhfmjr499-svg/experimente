# nur echte Bilder je Szene: doppelte aus der Quelle werden ausgelassen, damit nichts ruckelt
import cv2,numpy as np,json
from plan import *
R={}
for k,(t,c,a,b) in enumerate(Q):
    v=cv2.VideoCapture(f'../../m/samm/clips/{c}.mp4'); fps=v.get(5); v.set(1,a); L=[]; g=None; D=[]
    for i in range(a,b+1):
        o,x=v.read(); x=cv2.resize(cv2.cvtColor(x,6),(240,136),interpolation=3).astype(float); D.append(9 if g is None else np.abs(x-g).mean()); g=x
    m=np.median(D[1:]); L=[a+i for i,d in enumerate(D) if i==0 or d>.22*m]; n=CUT[k+1]-CUT[k]; echt=(b-a+1)/fps; rate=len(L)/echt/30; rate=1 if rate>.97 else rate
    v_=min(rate,(len(L)-1.05)/n); R[k]=dict(L=L[:int(n*v_)+4],v=v_,tempo=v_/rate); print(k,c,'Bilder',n,'echt',len(L),'von',b-a+1,'Rate %.2f Tempo %.2f Bewegung %.1f'%(rate,v_/rate,m),'groesster Sprung %.1f bei %d'%(max(D[1:]),a+1+int(np.argmax(D[1:]))))
json.dump(R,open('einzig.json','w')); print(sum(len(r['L']) for r in R.values()))
