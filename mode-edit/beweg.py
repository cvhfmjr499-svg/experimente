import edit as e,cv2,numpy as np
g=lambda i:cv2.GaussianBlur(cv2.cvtColor(cv2.resize((i*255).astype(np.uint8),(405,270)),cv2.COLOR_BGR2GRAY),(0,0),1)
for k in range(e.NS):
    s0,s1=e.S[k][:2]; m=(s0+s1)//2; a,b=min(s0+1,s1-7),0; b=a+6; A,B=g(e.bild(k,a)),g(e.bild(k,b))
    v=cv2.DISOpticalFlow_create(2).calc(A,B,None); n=np.hypot(v[...,0],v[...,1])
    print(s0,s1,e.S[k][2],'Bewegung in 0,2 s: Mittel %.1f  Spitze %.1f px'%(n.mean()*4,np.percentile(n,95)*4))
