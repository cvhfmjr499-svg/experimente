import sys,OpenEXR,cv2,numpy as np
i,o=sys.argv[1:3]; c=OpenEXR.File(i).channels(); a=np.nan_to_num((c['RGBA'] if 'RGBA' in c else c['RGB']).pixels[...,:3].astype(np.float32)); H,W=a.shape[:2]
hi=np.minimum(np.maximum(a-.9,0),40.); g=np.zeros_like(a)
for s,w in ((.003,.20),(.014,.30),(.045,.42),(.12,.30)): g+=w*cv2.GaussianBlur(hi,(0,0),s*W)
hal=cv2.GaussianBlur(np.maximum(a-.6,0),(0,0),.006*W)*np.array([.10,.03,.01],np.float32); a=a+g+np.minimum(hal,.3)
yy,xx=np.mgrid[0:H,0:W]; r2=((xx-W/2)**2+(yy-H/2)**2)/((W/2)**2+(H/2)**2); a*=(1-.30*r2)[...,None]
# Filmkurve (Hable), weisspunkt 5
f=lambda x:((x*(.15*x+.05)+.004)/(x*(.15*x+.5)+.06))-.0667; a=f(np.maximum(a,0)*2.5)/f(np.float32(9.))
s=np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-6)**(1/2.4)-.055); L=s@np.array([.2126,.7152,.0722],np.float32)
s=s*1.0+(cv2.GaussianBlur(s,(0,0),1.2*W/1080)-s)*-.35
rn=np.random.RandomState(3); gr=cv2.GaussianBlur(rn.normal(0,1,(H,W,3)).astype(np.float32),(0,0),.75*max(W/1080,.5)); gr=gr/gr.std(); gr=.65*gr.mean(2,keepdims=True)*1.6+.35*gr
s=s+gr*(.0085*(1-np.abs(2*np.clip(L,0,1)-.8))[...,None].clip(.35,1))
cv2.imwrite(o,(np.clip(s[...,::-1],0,1)*255+.5).astype(np.uint8))
