import torch; torch.set_num_threads(1); import cv2,numpy as np,os,sys,time
from srnet import lade
import sys; sys.path.insert(0,'e')
from plan import P,quell
t=time.time(); n=lade(); B={'garten':(50,346),'valencia':(4,408)}; L=[(p[2],k) for p in P for k in range(*quell(p))][int(sys.argv[1])::1]; m=len(L); L=sum([[(p[2],k) for k in range(*quell(p))] for p in P[int(sys.argv[1])::4]],[]); print(len(L),flush=True); akt=None
for z,(c,k) in enumerate(L):
    o=f'e/q/{c}/{k:04d}.jpg'; os.makedirs(f'e/q/{c}',exist_ok=True)
    if os.path.exists(o): continue
    if akt!=c: v=cv2.VideoCapture(f'../m/samm/clips/{c}.mp4'); akt=c; pp=-9
    if k!=pp+1: v.set(1,k)
    ok,i=v.read(); pp=k
    if not ok: print('fehlt',c,k); continue
    if c in B: i=i[B[c][0]:B[c][1]]
    h,w=i.shape[:2]
    with torch.inference_mode(),torch.autocast('cpu',torch.bfloat16): r=n(torch.from_numpy(i[...,::-1].copy()).permute(2,0,1)[None].float().div(255).contiguous(memory_format=torch.channels_last)).float()[0].permute(1,2,0).numpy()[...,::-1]
    f=3 if c=='garten' else 2
    r=cv2.resize(r,(w*f,h*f),interpolation=cv2.INTER_AREA); l=cv2.resize(i,(w*f,h*f),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255
    cv2.imwrite(o,(np.clip(r*.66+l*.34,0,1)*255+.5).astype(np.uint8),[1,96])
    if z%20==0: print(z,'%.0f s'%(time.time()-t),flush=True)
print('fertig')
