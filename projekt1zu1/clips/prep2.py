import cv2, numpy as np, glob, os
W,H=1024,576; BG=13.2
FACE={'1_musk_1':(501,132,296,296),'1_musk_2':(580,97,130,130),'2_huang_1':(360,70,130,130),'2_huang_2':(695,120,70,70),
'3_altman_1':(839,330,567,567),'3_altman_2':(690,186,486,486),'4_karp_1':(149,140,122,122),'4_karp_2':(222,52,145,145),
'5_thiel_1':(134,47,142,142),'5_thiel_2':(529,148,297,297),'6_luckey_1':(209,137,145,145),'7_hassabis_1':(666,181,458,458),
'7_hassabis_2':(380,200,430,430),'8_zuckerberg_1':(291,117,138,138),'8_zuckerberg_2':(589,44,191,191)}
T_FACE,T_CX,T_CY=0.55,0.50,0.40
CUT={'4_karp_1','4_karp_2','5_thiel_2','6_luckey_1','7_hassabis_1','7_hassabis_2','8_zuckerberg_1'}
os.makedirs('clips/frames2',exist_ok=True)
for n,(fx,fy,fw,fh) in FACE.items():
    f=glob.glob(f'clips/src/{n}.*')[0]
    g=cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2GRAY).astype(np.float32)
    cut=n in CUT
    m=cv2.imread(f'clips/mask/{n}.png',0).astype(np.float32)/255
    b=(m>0.5).astype(np.uint8); k,lab,st,_=cv2.connectedComponentsWithStats(b)
    if k>1:
        big=1+int(np.argmax(st[1:,cv2.CC_STAT_AREA])); m=m*cv2.dilate((lab==big).astype(np.uint8),np.ones((15,15),np.uint8))
    m=np.clip((m-0.35)/0.3,0,1) if cut else np.ones_like(g)
    # Licht wie Original: Gesicht hell (Median ~200), Schatten/Hintergrund tief schwarz
    face=g[fy+fh//5:fy+fh*4//5, fx+fw//5:fx+fw*4//5]
    fm=max(20.0,float(np.percentile(face,60)))
    gam=float(np.clip(np.log(218/255)/np.log(fm/255),0.45,1.0))
    t=255*(g/255)**gam
    t=np.interp(t,[0,22,60,255],[BG,BG,52,255])   # Schwarz zudruecken
    edge=np.concatenate([g[:6].ravel(),g[:,:6].ravel(),g[:,-6:].ravel()]); lo=float(np.percentile(edge,75))+4
    k=np.clip((g-lo)/25,0,1); k=k*k*(3-2*k)                 # was im Quellbild schon dunkel war, bleibt schwarz
    t=t if cut else BG+(t-BG)*k
    t=t+0.35*(t-cv2.GaussianBlur(t,(0,0),3))       # Klarheit
    # Rahmen: Gesicht gross und mittig wie im Original
    s=min(T_FACE*H/fh, 2.2)
    M=np.float32([[s,0,T_CX*W-s*(fx+fw/2)],[0,s,T_CY*H-s*(fy+fh/2)]])
    interp=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC
    tw=cv2.warpAffine(t,M,(W,H),flags=interp,borderMode=cv2.BORDER_CONSTANT,borderValue=BG)
    mw=cv2.warpAffine(cv2.GaussianBlur(m,(0,0),max(1,g.shape[1]/700)),M,(W,H),flags=cv2.INTER_LINEAR,borderValue=0)
    tw=cv2.GaussianBlur(tw,(0,0),0.6) if s>2 else tw
    tw=tw+0.3*(tw-cv2.GaussianBlur(tw,(0,0),1.2))
    out=tw*mw+BG*(1-mw)
    cv2.imwrite(f'clips/frames2/{n}.png',np.clip(out,0,255).astype(np.uint8))
