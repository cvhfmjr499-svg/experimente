# Hochrechnen mit 4xNomosWebPhoto_RealPLKSR (Philip Hofmann, CC BY 4.0). Das Bild zuerst halbieren: Die Quelle ist weicher als ihre Aufloesung, so erkennt das Modell Kanten
import sys,types
from unittest.mock import MagicMock
for m in('torchvision','torchvision.transforms','torchvision.transforms.functional','torchvision.ops','torchvision.models'): sys.modules.setdefault(m,MagicMock())
import torch,numpy as np,cv2,spandrel
def lade(f): m=spandrel.ModelLoader().load_from_file(f); return m.eval().model.to(memory_format=torch.channels_last)
def lauf(n,i):      # i: BGR uint8 -> BGR float 0..1
    with torch.inference_mode(),torch.autocast('cpu',torch.bfloat16): r=n(torch.from_numpy(i[...,::-1].copy()).permute(2,0,1)[None].float().div(255).contiguous(memory_format=torch.channels_last))
    return np.clip(r[0].float().permute(1,2,0).numpy()[...,::-1],0,1)
import sys,os,time; torch.set_num_threads(1); cv2.setNumThreads(1)
from plan import *
O='q2/roh'; os.makedirs(O,exist_ok=True); L=[]
for k in range(K_):
    E=EIN[str(k)]; n=CUT[k+1]-CUT[k]; L+=E['L'][:int(n*E['v'])+7]
L=sorted(set(L)); n=lade('4xNomosWebPhoto_RealPLKSR.safetensors'); v=cv2.VideoCapture('../src/clip.mp4'); i=-1
for z,x in enumerate(L):
    while i<x: o,I=v.read(); i+=1
    p=f'{O}/{x:04d}.png'
    if z%4!=int(sys.argv[1]) or os.path.exists(p): continue
    c=cv2.resize(I,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); r=cv2.resize(lauf(n,c),(2208,1242),interpolation=4); l=cv2.resize(I,(2208,1242),interpolation=4).astype(np.float32)/255
    r=r+cv2.GaussianBlur(l,(0,0),12)-cv2.GaussianBlur(r,(0,0),12)      # Farbe und Helligkeit genau wie im Original
    cv2.imwrite(p,(np.clip(r*.88+l*.12,0,1)*255+.5).astype(np.uint8),[16,1])
print('fertig',len(L))
