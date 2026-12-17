import cv2, numpy as np, glob, os, json
W,H=1024,576; BG=10.0
CUT={'3_altman_3','4_karp_2','4_karp_3','5_thiel_2','5_thiel_3','6_luckey_1','7_hassabis_1','7_hassabis_2','7_hassabis_3','8_zuckerberg_1'}
ZOOM=json.load(open('clips/zoom.json')) if os.path.exists('clips/zoom.json') else {}
os.makedirs('clips/frames',exist_ok=True)
for f in sorted(glob.glob('clips/src/*')):
    n=os.path.basename(f).split('.')[0]
    img=cv2.imread(f,cv2.IMREAD_COLOR); g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY).astype(np.float32)
    h,w=g.shape
    if n in CUT:
        m=cv2.imread('clips/mask/'+n+'.png',0).astype(np.float32)/255
        b=(m>0.5).astype(np.uint8); k,lab,st,_=cv2.connectedComponentsWithStats(b)
        if k>1:
            big=1+int(np.argmax(st[1:,cv2.CC_STAT_AREA])); keep=cv2.dilate((lab==big).astype(np.uint8),np.ones((15,15),np.uint8)); m=m*keep
        m=np.clip((m-0.35)/0.3,0,1); m=cv2.GaussianBlur(m,(0,0),max(1,w/600))
        g=g*m+BG*(1-m)
    # Bildausschnitt: zoom z (1=Hoehe fuellt Bild), Mittelpunkt cx,cy relativ zum Quellbild
    z,cx,cy=ZOOM.get(n,[1.0,0.5,0.5])
    s=max(H/h, (W/w if w/h>=16/9*0.92 else 0))*z
    sw,sh=int(round(w*s)),int(round(h*s))
    r=cv2.resize(g,(sw,sh),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LANCZOS4)
    c=np.full((H,W),BG,np.float32)
    x0=int(round(W/2-cx*sw)); y0=int(round(H/2-cy*sh))
    x0=min(0,max(W-sw,x0)) if sw>=W else x0; y0=min(0,max(H-sh,y0)) if sh>=H else y0
    xs,ys=max(0,x0),max(0,y0); xe,ye=min(W,x0+sw),min(H,y0+sh)
    c[ys:ye,xs:xe]=r[ys-y0:ye-y0,xs-x0:xe-x0]
    if sw<W:  # weiche Seitenraender
        m=np.zeros((H,W),np.float32); m[:,xs+12:xe-12]=1; m=cv2.GaussianBlur(m,(0,0),10); c=c*m+BG*(1-m)
    cv2.imwrite('clips/frames/'+n+'.png',np.clip(c,0,255).astype(np.uint8))
