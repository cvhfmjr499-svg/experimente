import cv2,numpy as np,json
from plan import P,dauer
R={}
for c in sorted({p[2] for p in P}):
    v=cv2.VideoCapture(f'../../m/samm/clips/{c}.mp4'); D=[99.]; g=None
    while 1:
        o,i=v.read()
        if not o: break
        i=cv2.resize(cv2.cvtColor(i,6),(192,120),interpolation=3).astype(float)
        if g is not None: D.append(np.abs(i-g).mean())
        g=i
    R[c]={}
    for p in P:
        if p[2]!=c: continue
        q=p[3]; n=dauer(p); w=D[q:q+n+12]; med=np.median(w[1:]); L=[q]; 
        for k in range(q+1,min(len(D),q+n+14)):
            if D[k]>max(12,6*med) and D[k]>3*D[k-1]: break          # naechster Schnitt im Clip
            if D[k]>.22*med: L.append(k)
        L=L if c!='feuerwehr' and len(L)<(L[-1]-L[0]+1)*.9 else list(range(q,L[-1]+1))
        R[c][q]=L; j=[k for k in range(q+1,L[-1]) if k not in L]; print(c,q,'braucht',n,'hat',len(L),'bis',L[-1],'doppelt',j,'Bewegung %.1f'%med)
json.dump(R,open('einzig.json','w'))
