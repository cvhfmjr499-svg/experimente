# Am fertigen Video: ab welchem Bild steht jedes Wort fertig da, verglichen mit dem gemessenen Einsatz im Gesang
# Auf hellem Grund (Schnee) misst es manchmal falsch: solche Woerter am Einzelbild ansehen
import sys,cv2,numpy as np; sys.path.insert(0,'.')
from plan import *; import schrift as SCH
if len(sys.argv)>4: WORTE=WORTE[int(sys.argv[3]):int(sys.argv[4])]      # nur ein Teil der Zeilen, damit es schneller geht
V=cv2.VideoCapture(sys.argv[1]); W,H=2160,1440; F={}; i=0; ziel=set()
for w,e,g,x,y,*_ in WORTE:
    for a,z in w: ziel|=set(range(round((z-T0)*30)-9,round((z-T0)*30)+14))
while True:
    if not V.grab(): break
    if i in ziel: F[i]=V.retrieve()[1]
    i+=1
schl=[]; VERSATZ=float(sys.argv[2]) if len(sys.argv)>2 else 0      # Gegenprobe: Text absichtlich um so viele ms spaeter
# hoechstens drei Bilder zu frueh (so lange schreibt der Stift noch), hoechstens ein Bild zu spaet
for w,e,g,x,y,*_ in WORTE:
    alle=[(a,-9,.01) for a,_ in w]
    for n,(a,z) in enumerate(w):
        m=lambda q:SCH.maske(H,W,[(b,-9 if j in q else 99,.01) for j,(b,_) in enumerate(w)],0,g,x*W,y*H,g*.039,99)
        k=m([n])>.8; r=[]
        for f in range(round((z-T0)*30)-9,min(round((z-T0)*30)+14,int((e-T0)*30))):
            b=F[f].astype(np.float32); r.append((f,float(((b.min(2)>135)&(np.ptp(b,2)<75))[k].mean())))
        voll=max(v for _,v in r[-3:]); da=next((f for f,v in r if v>=.8*voll and f/30+T0>z-.25 and all(u>=.7*voll for g_,u in r if g_>=f)),None)
        if da is None: schl.append(False); print('%-9s gesungen %.2f  nicht messbar'%(a,z)); continue
        d=(da/30+T0-z)*1000; d+=VERSATZ; ok=-100<=d<=40; schl.append(ok); print('%-9s gesungen %.2f  lesbar %+4.0f ms %s'%(a,z,d,'ok' if ok else 'PRUEFEN'))
print('BESTANDEN' if all(schl) else 'NICHT BESTANDEN')
