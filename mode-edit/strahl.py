"""Nimmt die duennen Linsenstreifen an den beiden Laternen aus dem Clip GASSE (liest kr/GASSE, schreibt kr/GASSE_OS)."""
import cv2,numpy as np,os,glob
from scipy.ndimage import gaussian_filter1d as gf, map_coordinates as mc
H_=os.path.dirname(os.path.abspath(__file__)); K=H_+'/kr/'; os.makedirs(K+'GASSE_OS',exist_ok=True)
F=sorted(glob.glob(K+'GASSE/*.jpg')); U=np.arange(-34,35.)
def lampen(i):
    r=cv2.GaussianBlur(i[150:420,480:760].max(2),(0,0),5); n,_,s,c=cv2.connectedComponentsWithStats((r>205).astype(np.uint8)); o=sorted(range(1,n),key=lambda q:-s[q,4])[:2]; p=sorted((c[q][0]+480,c[q][1]+150) for q in o)
    return p if len(p)==2 and 35<p[1][0]-p[0][0]<75 else None
def streifen(a,x0,y0,m,y): X=x0+m*(y-y0)[:,None]+U; Y=np.repeat(y[:,None],len(U),1); return X,Y
def gipfel(l,x0,y0,y,ms):
    b=(-1,0,0)
    for m in ms:
        X,Y=streifen(l,x0,y0,m,y); s=gf(np.median(mc(l,[Y,X],order=1,mode='nearest')-0,0),1.2)
        for d in range(-10,11): v=s[34+d]-.5*(s[34+d-14]+s[34+d+14]); b=max(b,(v,m,d))
    return b
B=[cv2.imread(f) for f in F]; P=[lampen(i) for i in B]; ok=[k for k,p in enumerate(P) if p]; print('Lampen',len(ok),'/',len(F))
P=np.array([[np.interp(range(len(F)),ok,[P[k][s][q] for k in ok]) for q in(0,1)] for s in(0,1)]) # Lampe, xy, Bild
Q={}
for s in(0,1):
    for t in(0,1):
        if s and t: continue               # rechts unten liegt die helle Hauswand
        r=[]
        for k,i in enumerate(B):
            l=i.max(2).astype(np.float32); y0=P[s,1,k]; y=np.arange(5.,y0-45) if t==0 else np.arange(y0+70,y0+330); r.append(gipfel(l,P[s,0,k],y0,y,np.arange(-.16,.05,.01)))
        r=np.array(r); g=r[:,0]>np.median(r[:,0])*.5; x=np.arange(len(F)); Q[s,t]=[gf(np.interp(x,x[g],r[g,q]),1.0) for q in(1,2)]; print('Lampe',s,'unten' if t else 'oben','Staerke %.1f Neigung %.3f Versatz %.1f'%tuple(np.median(r,0)))
for k,(f,i) in enumerate(zip(F,B)):
    a=i.astype(np.float32); h,w=a.shape[:2]
    for (s,t),(M,D) in Q.items():
        y0=P[s,1,k]; y=np.arange(0.,y0-14) if t==0 else np.arange(y0+16,min(h,y0+430)); x0=P[s,0,k]+D[k]; X,Y=streifen(a,x0,y0,M[k],y)
        S=np.stack([mc(a[...,c],[Y,X],order=1,mode='nearest') for c in range(3)],-1); li,re=S[:,4:15].mean(1),S[:,54:65].mean(1); v=((U+25)/50).clip(0,1)[None,:,None]
        G=li[:,None]*(1-v)+re[:,None]*v; d=1-np.clip((gf(G.max(2),6,axis=0)-55)/45,0,1); E_=(S-G)*d[...,None]; E_=(gf(E_,22,axis=0)/np.maximum(gf(d,22,axis=0),.05)[...,None]).clip(0)*d[...,None]*np.clip((34-abs(U))/12,0,1)[None,:,None]
        n0,n1=int(y[0]),int(y[-1])+1; xx=np.arange(w)[None]-(x0+M[k]*(y-y0))[:,None]+34; yy=np.repeat(np.arange(len(y))[:,None],w,1)
        for c in range(3): a[n0:n1,:,c]-=mc(E_[...,c],[yy,xx],order=1,mode='constant')
    cv2.imwrite(K+'GASSE_OS/'+os.path.basename(f),a.clip(0,255).astype(np.uint8),[1,96])
