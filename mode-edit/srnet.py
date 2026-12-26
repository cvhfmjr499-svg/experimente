import torch,torch.nn as nn,numpy as np,cv2
torch.set_num_threads(4)
class Net(nn.Module):      # Aufbau von realesr-general-x4v3 (SRVGGNetCompact, 32 Lagen)
    def __init__(s,nf=64,nc=32,up=4):
        super().__init__(); b=[nn.Conv2d(3,nf,3,1,1),nn.PReLU(nf)]
        for _ in range(nc): b+=[nn.Conv2d(nf,nf,3,1,1),nn.PReLU(nf)]
        b.append(nn.Conv2d(nf,3*up*up,3,1,1)); s.body=nn.ModuleList(b); s.up=up; s.ps=nn.PixelShuffle(up)
    def forward(s,x):
        o=x
        for l in s.body: o=l(o)
        return s.ps(o)+nn.functional.interpolate(x,scale_factor=s.up,mode='nearest')
def lade():
    n=Net(); d=torch.load('sr/realesr-general-x4v3.pth',map_location='cpu',weights_only=True); n.load_state_dict(d.get('params',d.get('params_ema'))); return n.eval().to(memory_format=torch.channels_last)
