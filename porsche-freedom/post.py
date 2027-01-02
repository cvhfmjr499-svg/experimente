import sys,os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,numpy as np
import OpenEXR
i,o=sys.argv[1:3]; _c=OpenEXR.File(i).channels(); a=(_c['RGBA'] if 'RGBA' in _c else _c['RGB']).pixels[...,:3][...,::-1].astype(np.float32); H,W=a.shape[:2]; a=np.nan_to_num(a)
hi=np.minimum(np.maximum(a-1.,0),60.); g=np.zeros_like(a)
for s,w in ((.004,.28),(.02,.22),(.055,.30),(.13,.16)): g+=w*cv2.GaussianBlur(hi,(0,0),s*W)
a=a+g*1.0; k=.8; a=np.where(a>k,k+(1-k)*np.tanh((a-k)/(1-k)),a)
s=np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-6)**(1/2.4)-.055)
r=np.random.RandomState(3).normal(0,1,(H,W,1)).astype(np.float32); r=cv2.GaussianBlur(r,(0,0),.6)[...,None]; s=s+r*.005
cv2.imwrite(o,np.clip(s*255+.5,0,255).astype(np.uint8))
