import cv2,numpy as np,sys
o,c=sys.argv[1],int(sys.argv[2]); R=[]
for f in map(int,sys.argv[3:]):
    i=cv2.resize(cv2.imread(f'fr/{f:04d}.png'),(1920//c,1280//c),interpolation=cv2.INTER_AREA); cv2.putText(i,str(f),(4,16),0,.5,(0,255,0),1); R.append(i)
R+=[np.zeros_like(R[0])]*(-len(R)%c); cv2.imwrite(o,np.vstack([np.hstack(R[k:k+c]) for k in range(0,len(R),c)]))
