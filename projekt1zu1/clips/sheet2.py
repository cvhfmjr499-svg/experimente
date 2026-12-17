import cv2,numpy as np,glob
fs=sorted(glob.glob('clips/frames2/*.png')); ims=[]
for f in fs:
    i=cv2.resize(cv2.imread(f),(384,216)); cv2.putText(i,f.split('/')[-1][:-4],(6,20),0,0.6,(0,255,255),2); ims.append(i)
while len(ims)%3: ims.append(np.zeros_like(ims[0]))
cv2.imwrite('sheets/prep2.jpg',np.vstack([np.hstack(ims[i:i+3]) for i in range(0,len(ims),3)]))
