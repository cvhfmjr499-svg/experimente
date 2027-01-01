# Zeitlich beruhigen: Nachbarbilder entlang der Bewegung einrechnen, nur wo sie wirklich passen. Nimmt Flimmern, nicht Schaerfe
import sys,os,cv2,numpy as np; cv2.setNumThreads(1); from plan import *
os.makedirs('q2/clip',exist_ok=True); v=cv2.VideoCapture('../src/clip.mp4'); S=[]
while 1:
    o,x=v.read()
    if not o: break
    S.append(x)
FL=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g=lambda i:cv2.cvtColor(S[i],6); R=lambda i:cv2.imread(f'q2/roh/{i:04d}.png').astype(np.float32)
y,x=np.mgrid[0:1242,0:2208].astype(np.float32); D0=D1=0;n=0
for k in range(K_):
    if k%4!=int(sys.argv[1]): continue
    L=[i for i in EIN[str(k)]['L'] if os.path.exists(f'q2/roh/{i:04d}.png')]
    for j,i in enumerate(L):
        A=R(i); z=A.copy(); w=np.ones(A.shape[:2],np.float32)
        for m in (j-1,j+1):
            if not 0<=m<len(L): continue
            u=cv2.resize(FL.calc(g(i),g(L[m]),None),(2208,1242))*3; B=cv2.remap(R(L[m]),x+u[...,0],y+u[...,1],1,borderMode=cv2.BORDER_REPLICATE)
            d=cv2.GaussianBlur(np.abs(cv2.GaussianBlur(A,(0,0),2)-cv2.GaussianBlur(B,(0,0),2)).max(2),(0,0),3); q=.55*np.exp(-(d/5)**2); q*=np.exp(-np.hypot(u[...,0],u[...,1])/40); z+=B*q[...,None]; w+=q
            if m>j: D0+=np.median(np.abs(A-B)); n+=1
        cv2.imwrite(f'q2/clip/{i:04d}.jpg',np.clip(z/w[...,None]+.5,0,255).astype(np.uint8),[1,97])
print('ok',sys.argv[1],'Flimmern vorher %.2f'%(D0/max(1,n)))
