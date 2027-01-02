# Setzt schnelle und volle Bilder zusammen, fuellt fehlende Zwischenbilder per Bewegungsschaetzung, dann Filmlook
import sys,os,glob,subprocess,cv2,OpenEXR,numpy as np
from multiprocessing import Pool
cv2.setNumThreads(1)
def rd(p): c=OpenEXR.File(p).channels(); return np.nan_to_num((c['RGBA'] if 'RGBA' in c else c['RGB']).pixels[...,:3].astype(np.float32))
def pf(i):
    a,b=f'vid/final/{i:04d}.exr',f'vid/schnell/{i:04d}.exr'; return a if os.path.exists(a) else b if os.path.exists(b) else None
W,H=720,1280
def get(i):
    p=pf(i); a=rd(p)
    if 'final' in p and a.shape[1]>500:    # Schaerfe weich angleichen
        k=np.clip((i-6)/12,0,1); s=cv2.resize(cv2.resize(a,(486,864),interpolation=cv2.INTER_AREA),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC); a=a*(1-k)+s*k
    return cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC).clip(0)
g8=lambda a:(np.clip(a/(a+.35),0,1).mean(2)*255*1.2).clip(0,255).astype(np.uint8)
def warp(a,f): y,x=np.mgrid[0:H,0:W].astype(np.float32); return cv2.remap(a,x+f[...,0],y+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def bl(a,sg):   # grosse Unschaerfen verkleinert rechnen, gleiches Ergebnis
    k=max(1,int(sg/5)); 
    if k==1: return cv2.GaussianBlur(a,(0,0),sg)
    h,w=a.shape[:2]; q=cv2.resize(a,(w//k,h//k),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q,(0,0),sg/k),(w,h),interpolation=cv2.INTER_LINEAR).reshape(a.shape)
GR=None
def korn(i):
    global GR
    if GR is None: GR=[]; 
    if not GR:
        g=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,(1920,1080,3)).astype(np.float32),(0,0),.75); g/=g.std(); GR.append(.65*g.mean(2,keepdims=True)*1.6+.35*g)
    r=np.random.RandomState(i); g=np.roll(GR[0],(r.randint(1920),r.randint(1080)),(0,1)); return g[::-1] if i%2 else g
f_=lambda x:((x*(.15*x+.05)+.004)/(x*(.15*x+.5)+.06))-.0667
LX=np.linspace(0,1,8193,dtype=np.float32); LS=np.where(LX<=.0031308,LX*12.92,1.055*np.maximum(LX,1e-6)**(1/2.4)-.055).astype(np.float32)
def look(a,i):
    a=cv2.resize(a,(1080,1920),interpolation=cv2.INTER_CUBIC).clip(0); H,W=a.shape[:2]
    hi=np.minimum(np.maximum(a-3.,0),40.); so=np.minimum(np.maximum(a-.9,0),2.1); so=.6*so.mean(2,keepdims=True)+.4*so; g=.10*bl(so,.012*W)+.05*bl(so,.07*W)
    for s,w in ((.003,.20),(.014,.30),(.045,.42),(.12,.30)): g+=w*bl(hi,s*W)
    hal=bl(np.minimum(np.maximum(a-1.6,0),12.),.006*W)*np.array([.10,.03,.01],np.float32); a=a+g+np.minimum(hal,.3)
    yy,xx=np.ogrid[0:H,0:W]; r2=((xx-W/2)**2+(yy-H/2)**2)/((W/2)**2+(H/2)**2); a*=(1-.20*r2).astype(np.float32)[...,None]
    a=(f_(a*2.5)/f_(9.)).astype(np.float32); s=LS[(np.clip(a,0,1)*8192+.5).astype(np.int32)]; L=s@np.array([.2126,.7152,.0722],np.float32)
    s=s+(cv2.GaussianBlur(s,(0,0),1.2)-s)*-.35; s=s+korn(i)*(.0085*(1-np.abs(2*np.clip(L,0,1)-.8))[...,None].clip(.35,1))
    return (np.clip(s[...,::-1],0,1)*255+.5).astype(np.uint8)
import json,math
PV=json.load(open('work/pose_v.json'))['cam']
def sm(i,seed,fr):
    r_=np.random.RandomState(seed); t=i/30.; return sum(math.sin(6.2832*f*(.8+.4*r_.rand())*t+6.28*r_.rand())/f**.5 for f in fr)/len(fr)
def kam(i):
    cx,cy,cz,yw,pt,ro=PV[i+3]; yw+=.0011*sm(i,11,(.6,1.7,3.1)); pt+=.0012*sm(i,12,(.7,1.9,3.7)); ro+=.0016*sm(i,13,(.5,1.3)); cz+=.008*sm(i,14,(.8,2.1))
    Rz=lambda a:np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); a=math.pi/2+pt; Rx=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]); return np.array([cx,cy,cz]),Rz(yw)@Rx@Rz(ro)
def lage(i,j,ebene):   # wo liegt Bildpunkt von Bild i in Bild j (Autoebene oder Ferne)
    F=2000.*W/1080; y,x=np.mgrid[0:H,0:W].astype(np.float64); (c,R),(c2,R2)=kam(i),kam(j); d=np.stack([(x-W/2+.5)/F,(H/2-.5-y)/F,-np.ones_like(x)],-1)@R.T
    P=c+d*((ebene-c[1])/d[...,1])[...,None]-c2 if ebene is not None else d; q=P@R2; return np.float32(W/2-.5+F*q[...,0]/-q[...,2]),np.float32(H/2-.5-F*q[...,1]/-q[...,2])
def unten(A,B,i,u,v,t):
    wa=cv2.remap(A,*lage(i,u,-.6),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); wb=cv2.remap(B,*lage(i,v,-.6),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); return (wa*(1-t)+wb*t).clip(0)
def hor(i): c,R=kam(i); d=np.array([-R[0,2],-R[1,2],0]); q=d@R; return int(H/2-2000.*W/1080*q[1]/-q[2])
def mach(i):
    if pf(i): a=get(i); art=0
    else:
        u=next(j for j in range(i-1,-1,-1) if pf(j)); v=next((j for j in range(i+1,120) if pf(j)),u); A,B=get(u),get(v); t=(i-u)/max(v-u,1); d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        f=d.calc(g8(A),g8(B),None); b=d.calc(g8(B),g8(A),None); f=cv2.GaussianBlur(f,(0,0),2); b=cv2.GaussianBlur(b,(0,0),2); wa=warp(A,-f*t); wb=warp(B,-b*(1-t))
        ea=np.linalg.norm(f+warp(b,f),axis=2); eb=np.linalg.norm(b+warp(f,b),axis=2); ca=warp(np.exp(-(ea/2.5)**2)+1e-3,-f*t); cb=warp(np.exp(-(eb/2.5)**2)+1e-3,-b*(1-t))   # unsichere Stellen weniger gewichten
        q=((1-t)*ca+t*cb)[...,None]; a=(wa*((1-t)*ca)[...,None]+wb*(t*cb)[...,None])/q; K=np.ones((41,41),np.uint8)
        a=np.clip(a,np.minimum(cv2.erode(A,K),cv2.erode(B,K)),np.maximum(cv2.dilate(A,K),cv2.dilate(B,K))); h=hor(i)+2; m=np.clip((np.arange(H)-h+4)/8,0,1)[:,None,None]; a=(a*(1-m)+unten(A,B,i,u,v,t)*m).astype(np.float32); art=1
    cv2.imwrite(f'vid/png/{i:04d}.png',look(a,i),[cv2.IMWRITE_PNG_COMPRESSION,1]); return art
if __name__=='__main__':
    os.makedirs('vid/png',exist_ok=True); L=[int(x) for x in sys.argv[1:]] or range(120)
    with Pool(4) as p: r=p.map(mach,L,chunksize=1)
    print('Bilder',len(r),'davon berechnete Zwischenbilder',sum(r))
