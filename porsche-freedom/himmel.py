import cv2,numpy as np,json
pv=json.load(open('work/pose_v.json'))['cam']
f=lambda x:((x*(.15*x+.05)+.004)/(x*(.15*x+.5)+.06))-.0667
xs=np.linspace(0,8,40001); ys=f(xs*2.5)/f(np.float32(9.))
bins=np.radians([.3,1,1.8,3,4.5,6.5,9,12,16,20,24,28]); acc=[[] for _ in bins]
for t in (5.0,5.5,5.8,7.0,7.5,8.0,8.5):
    o=cv2.GaussianBlur(cv2.imread(f'ref/v/{t}.png'),(0,0),6)[...,::-1]/255.; pit=pv[int(round((t-5)*30))+3][4]
    for k,e in enumerate(bins):
        y=int(960-2000*np.tan(e-pit)); 
        if 8<y<1912: acc[k].append(np.median(o[y-4:y+5,930:1075].reshape(-1,3),0))
out=[]
for e,a in zip(bins,acc):
    s=np.median(a,0); l=np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4); v=np.interp(l,ys,xs); out.append([float(np.sin(e)),*map(float,v)]); print(round(np.degrees(e),1),'#%02x%02x%02x'%tuple((s*255).astype(int)),np.round(v,3))
json.dump(out,open('work/himmel.json','w'))
