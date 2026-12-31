# holt die Quellbilder aus den 4K-Originalen und laesst doppelte aus, damit nichts ruckelt
import cv2,numpy as np,json,os,sys
from concurrent.futures import ThreadPoolExecutor as T
from plan import *
NR=json.load(open('../nummern.json')); cv2.setNumThreads(1)
def f(k):
    t,c,a,b=Q[k]; v=cv2.VideoCapture(f'../clips/{NR[str(c)]}.mov'); fps=v.get(5); os.makedirs(f'q/{k}',exist_ok=True); D=[];g=None; Hq=0
    for _ in range(a): v.grab()
    for i in range(a,b+1):
        o,x=v.read(); assert o,(k,i); h,w=x.shape[:2]; Hq=h
        if h>2000: x=cv2.resize(x,(round(w*1880/h),1880),interpolation=cv2.INTER_AREA)
        cv2.imwrite(f'q/{k}/{i:04d}.jpg',x,[1,96]); y=cv2.resize(cv2.cvtColor(x,6),(240,136),interpolation=3).astype(float); D.append(9 if g is None else np.abs(y-g).mean()); g=y
    m=np.median(D[1:]); L=[a+i for i,d in enumerate(D) if i==0 or d>.22*m]; n=CUT[k+1]-CUT[k]; echt=(b-a+1)/fps; rate=len(L)/echt/30; v_=min(rate*TEMPO,(len(L)-1.05)/n)
    return k,dict(L=L[:int(n*v_)+10],v=v_,tempo=v_/rate),f'{k} Clip {c} {w}x{h} {fps:.1f}fps Bilder {n} echt {len(L)}/{b-a+1} Tempo {v_/rate:.2f} Bewegung {m:.1f}'
with T(4) as e: R=list(e.map(f,range(K_)))
for r in R: print(r[2])
json.dump({r[0]:r[1] for r in R},open('einzig.json','w'))
