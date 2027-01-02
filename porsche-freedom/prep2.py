import cv2,numpy as np,json,math
a=cv2.imread('hdri/syferfontein_0d_clear_puresky.hdr',-1)[...,::-1]; H,W=a.shape[:2]; pose=json.load(open('work/pose.json')); SUN=.25
out={}
for k,c in pose['cam'].items():
    th=math.pi/2+c[3]-2.43-(SUN-.25); u=(-th/(2*math.pi)+.5)%1; x=int(u*W); r=int((90-2.5)/180*H); p=a[r-20:r+20,max(0,x-300):x+300].mean((0,1)); out[k]=float(1.05/(p[0]*1.15*.6+p[1]*.4)); print(k,np.round(p,2),round(out[k],3))
json.dump(out,open('work/belichtung.json','w'))
