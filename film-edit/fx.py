"""Effekt-Baukasten fuer Cinematic-Edits. Alle Bilder: float32 BGR 0..1"""
import cv2, numpy as np, os
W,H=1920,810
cv2.setNumThreads(2)
def lum(i): return i[...,0]*.114+i[...,1]*.587+i[...,2]*.299
def sm(x,a,b): t=np.clip((x-a)/(b-a+1e-9),0,1); return t*t*(3-2*t)
def tf(i,scale=1,rot=0,dx=0,dy=0,c=(.5,.5)):
    h,w=i.shape[:2]; M=cv2.getRotationMatrix2D((w*c[0],h*c[1]),rot,scale); M[0,2]+=dx*w; M[1,2]+=dy*h
    return cv2.warpAffine(i,M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
def dirblur(i,ang,L):
    """Whip-Blur: Winkel in Grad, Laenge in Pixel"""
    L=int(L)
    if L<3: return i
    i=np.clip(i,0,1)**2.2; i=(i+1.6*np.clip(i-.62,0,1)).astype(np.float32)   # im Licht-Raum: helle Stellen ziehen echte Streifen
    s=2 if L>50 else 1; j=cv2.resize(i,None,fx=1/s,fy=1/s,interpolation=cv2.INTER_AREA) if s>1 else i; n=max(3,L//s)|1
    k=np.zeros((n,n),np.float32); c=n//2; a=np.deg2rad(ang); d=(np.cos(a)*c,-np.sin(a)*c)
    cv2.line(k,(int(round(c-d[0])),int(round(c-d[1]))),(int(round(c+d[0])),int(round(c+d[1]))),1,1); k/=k.sum()
    r=cv2.filter2D(j,-1,k,borderType=cv2.BORDER_REFLECT_101)
    r=cv2.resize(r,(i.shape[1],i.shape[0])) if s>1 else r
    return np.clip(r,0,1)**(1/2.2)
def zoomblur(i,amt,c=(.5,.5),n=16,spin=0):
    i=np.clip(i,0,1)**2.2; i=(i+1.6*np.clip(i-.62,0,1)).astype(np.float32); r=np.zeros_like(i)
    for k in range(n): r+=tf(i,1+amt*k/(n-1),spin*k/(n-1),c=c)
    return np.clip(r/n,0,1)**(1/2.2)
def blur(i,s): return cv2.GaussianBlur(i,(0,0),s) if s>.3 else i
def expo(i,ev): 
    """Belichtung wie Kamera, mit weichem Ausbrennen"""
    x=np.clip(i,0,None)**2.2*2**ev; return np.clip(x,0,1.0)**(1/2.2)
def con(i,c,p=.45): return np.clip((i-p)*c+p,0,1)
def sat(i,s): l=lum(i)[...,None]; return np.clip(l+(i-l)*s,0,1)
def lumafade(i,p,soft=.22):
    """Aufblende nach Helligkeit: helle Stellen zuerst. p 0..1"""
    if p>=1: return i
    l=blur(lum(i),3); t=1-p*1.25; return i*sm(l,t-soft,t+soft)[...,None]*(.35+.65*p)
def mix(a,b,t): return a*(1-t)+b*t
def screen(a,b): return 1-(1-np.clip(a,0,1))*(1-np.clip(b,0,1))
def mul(a,b,t=1): return a*(1-t)+a*b*t
BLACK=np.zeros((H,W,3),np.float32); WHITE=np.full((H,W,3),.985,np.float32)
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
def stretch(i,ang,amp,seed=0,thr=None):
    """Pixel-Stretch-Glitch: Streifen werden entlang einer Richtung verschmiert"""
    r=np.random.default_rng(seed); a=np.deg2rad(ang); u=np.array([np.cos(a),-np.sin(a)]); v=np.array([-u[1],u[0]])
    P=XX*v[0]+YY*v[1]; Q=XX*u[0]+YY*u[1]; n=int(P.max()-P.min())+3
    j=np.zeros(n,np.float32)
    k=0
    while k<n: w=int(r.choice([2,3,4,6,9,16])); j[k:k+w]=r.random()**1.5; k+=w
    env=np.interp(np.arange(n),np.linspace(0,n,9),r.random(9)); J=(j*(.35+.65*env)*amp)[(P-P.min()).astype(int)]
    cell=np.maximum(J,1); q=np.floor(Q/cell)*cell; d=np.where(J>12,q-Q,0).astype(np.float32)
    return cv2.remap(i,XX+d*u[0].astype(np.float32),YY+d*u[1].astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
def wave(i,amp,wl,smear=.9,off=.5):
    """Fluessig-Glitch: Bild wird zu Wellenlinien verzogen, Rest schwarz"""
    s=np.sin(YY/wl*6.283+np.sin(YY/wl*2.1)*1.4)*amp+(YY-H)*1.9
    x=XX+s; y=H*off+(YY-H*off)*(1-smear)+np.sin(XX/600)*20
    o=cv2.remap(i,x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    e=((XX*.42+YY)>(H*1.02+np.sin(YY/55)*28+np.sin(YY/23)*9)).astype(np.float32); return o*cv2.GaussianBlur(e,(0,0),1.2)[...,None]
_g=None
def film(i,f,grain=.055,vig=.12,hal=.28):
    """Filmlook: weiche Schaerfe, roter Schein um Lichter, Korn, Vignette, Bildstandschwankung"""
    global _g
    if _g is None:
        r=np.random.default_rng(7); _g=[]
        for k in range(12):
            n=r.normal(0,1,(int(H/1.7),int(W/1.7),3)).astype(np.float32); m=n.mean(2,keepdims=True)*1.5; n=m*.8+n*.32
            _g.append(cv2.resize(cv2.GaussianBlur(n,(0,0),.65),(W,H),interpolation=cv2.INTER_CUBIC)*1.7)
    r=np.random.default_rng(f*13+5); i=np.clip(i,0,1)
    if hal: 
        h=np.clip(lum(i)-.68,0,1); h=cv2.resize(cv2.GaussianBlur(cv2.resize(h,(W//4,H//4)),(0,0),7),(W,H)); i=screen(i,h[...,None]*np.array([.10,.28,.95],np.float32)*hal*1.5)
    i=cv2.GaussianBlur(i,(0,0),.75)
    l=lum(i); n=np.roll(_g[f%12],(int(r.integers(0,H)),int(r.integers(0,W))),(0,1)); i=i+n*(grain*(.30+1.15*np.sqrt(np.clip(l*(1.12-l)*3.2,0,1))))[...,None]
    d=((XX/W-.5)**2+(YY/H-.5)**2)*2; i=i*(1-vig*d)[...,None]
    return np.clip(i,0,1)
# ---------- Farbangleichung an gemessene Zielwerte ----------
def stats(img):
    s=cv2.cvtColor(cv2.resize(img,(480,202),interpolation=cv2.INTER_AREA).astype(np.float32),cv2.COLOR_BGR2LAB).reshape(-1,3)
    L=s[:,0]; q=np.percentile(L,np.linspace(0,100,33)); b=[]
    for a0,b0 in((0,33),(33,66),(66,100)):   # Farbton getrennt fuer Schatten/Mitten/Lichter
        m=(L>=np.percentile(L,a0))&(L<=np.percentile(L,b0)); b.append([s[m,1].mean(),s[m,2].mean(),s[m,1].std(),s[m,2].std()])
    return q,np.array(b)
def grade(img,src,ref,kl=.7,kc=.85):
    qs,bs=src; qr,br=ref; lab=cv2.cvtColor(img.astype(np.float32),cv2.COLOR_BGR2LAB); L=lab[...,0]
    qs=np.maximum.accumulate(qs+np.arange(33)*1e-3); L2=np.interp(L.ravel(),qs,qr).reshape(L.shape).astype(np.float32)
    gmin=.45; L2=L*(1-kl)+L2*kl
    z=np.interp(L.ravel(),[qs[5],qs[16],qs[27]],[0,1,2]).reshape(L.shape); w=[np.clip(1-abs(z-k),0,1) for k in range(3)]
    A=np.zeros_like(L);B=np.zeros_like(L)
    for k in range(3):
        for ch,o in((0,A),(1,B)):
            g=np.clip(br[k,2+ch]/(bs[k,2+ch]+1e-3),gmin,1.8); o+=w[k]*((lab[...,1+ch]-bs[k,ch])*g+br[k,ch])
    out=np.dstack([L2,lab[...,1]*(1-kc)+A*kc,lab[...,2]*(1-kc)+B*kc]).astype(np.float32)
    return np.clip(cv2.cvtColor(out,cv2.COLOR_LAB2BGR),0,1)
