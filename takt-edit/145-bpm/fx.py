"""Effekt-Baukasten fuer Cinematic-Edits. Alle Bilder: float32 BGR 0..1"""
import cv2, numpy as np, os
W,H=2160,1440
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
            n=r.normal(0,1,(int(1080/1.4),int(1620/1.4),3)).astype(np.float32); m=n.mean(2,keepdims=True)*1.5; n=m*.8+n*.32
            _g.append(cv2.resize(cv2.GaussianBlur(n,(0,0),.65),(W,H),interpolation=cv2.INTER_CUBIC)*1.7)
    r=np.random.default_rng(f*13+5); i=np.clip(i,0,1)
    if hal: 
        h=np.clip(lum(i)-.68,0,1); h=cv2.resize(cv2.GaussianBlur(cv2.resize(h,(W//4,H//4)),(0,0),9.3),(W,H)); i=screen(i,h[...,None]*np.array([.10,.28,.95],np.float32)*hal*1.5)
    i=cv2.GaussianBlur(i,(0,0),.35)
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
# ================== Bausteine aus den Tutorials (After-Effects-Gegenstuecke) ==================
def raus(t,n=3.): return 1-np.exp(-np.maximum(t,0)/n)          # Tempo-Kurve: schnell rein, weich ausrollen
def skurve(t): t=np.clip(t,0,1); return np.where(t<.5,.5*(2*t)**3,1-.5*(2-2*t)**3)   # langsam-schnell-langsam
def radial(i,amt,c=(.5,.5),scharf=.16,n=6):
    """Radial Blur (Zoom): Mitte bleibt scharf, Raender werden lang gezogen"""
    x=np.clip(i,0,1)**2.2; x=(x+1.8*np.clip(x-.55,0,1)).astype(np.float32); y=x
    for k in range(n): y=(y+tf(y,1+amt/2**(k+1),c=c))*.5
    y=np.clip(y,0,1)**(1/2.2); r=np.hypot((XX-W*c[0])/W,(YY-H*c[1])/W); m=sm(r,scharf*.35,scharf*1.6)[...,None]; return i*(1-m)+y*m
def minimax(i,r=9,dunkel=False):
    """Minimax: helle (oder dunkle) Stellen wachsen zu eckigen Flecken"""
    k=np.ones((r,r),np.uint8); j=cv2.erode(i,k) if dunkel else cv2.dilate(i,k); return i*.25+j*.75
def sortieren(i,ang=0,lo=.0,hi=.42,um=False,lang=900,zf=1.5,seed=1,zahn=60,weich=2.2):
    """Pixel Sorter: zusammenhaengende Stuecke im Helligkeitsbereich lo..hi werden entlang der Richtung sortiert"""
    h,w=int(H/zf),int(W/zf); j=cv2.resize(np.clip(i,0,1),(w,h),interpolation=cv2.INTER_AREA); D=int(np.hypot(w,h))+4; M=cv2.getRotationMatrix2D((w/2,h/2),-ang,1); M[0,2]+=D/2-w/2; M[1,2]+=D/2-h/2
    a=cv2.warpAffine(j,M,(D,D),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101); l=lum(a); g=np.random.default_rng(seed)
    ls=cv2.GaussianBlur(l,(0,0),weich); m=(ls>=lo)&(ls<=hi)
    x=np.arange(D)[None]; off=np.zeros(D); k=0
    while k<D: q=int(g.choice([1,1,2,3,5,9])); off[k:k+q]=g.uniform(-zahn,zahn); k+=q
    cell=np.floor((x+off[:,None]+4*lang)/lang).astype(int); br=np.ones((D,D),bool); br[:,1:]=~(m[:,1:]&m[:,:-1])|(cell[:,1:]!=cell[:,:-1])
    seg=np.cumsum(br,1); key=seg+(1-l if um else l)*.98; o=np.argsort(key,1,kind='stable'); s=np.take_along_axis(a,o[...,None],1)
    r=cv2.warpAffine(s,M,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP); mm=cv2.warpAffine(m.astype(np.float32),M,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    r=cv2.resize(r,(W,H),interpolation=cv2.INTER_LINEAR); mm=cv2.resize(mm,(W,H))[...,None]; return i*(1-mm)+r*mm
def flare(i,x,y,st=1.,farbe=(.62,.86,1.),geist=.5,r=1.):
    """Optical Flare: heller Kern, Strahlen, waagerechter Streifen, Linsenflecken durch die Bildmitte"""
    dx,dy=(XX-W*x),(YY-H*y); d=np.hypot(dx,dy)/(H*r); a=np.arctan2(dy,dx); c=np.array(farbe,np.float32)
    ray=(np.abs(np.cos(a*3+.4))**46+.6*np.abs(np.cos(a*4+1.1))**70+.35*np.abs(np.cos(a*11+.3))**20)*np.exp(-d*3.6)
    g=np.exp(-(d/.10)**2)*1.1+.42*np.exp(-d*4.2)+.62*ray+.34*np.exp(-np.abs(dy)/(H*.006))*np.exp(-np.abs(dx)/(W*.17)); o=g[...,None]*c**(1+np.clip(d,0,1))[...,None]
    for k,(q,rr,f) in enumerate(((.55,.05,(.35,.75,1)),(1.25,.085,(.4,.9,.55)),(1.55,.03,(1,.8,.4)),(1.9,.14,(.45,.55,1)))):
        gx,gy=W*(x+(.5-x)*q),H*(y+(.5-y)*q); e=np.hypot(XX-gx,YY-gy)/(H*rr); o=o+(geist*.17*(1-sm(e,.86,1.0))*(.45+.55*np.clip(e,0,1)**3))[...,None]*np.array(f,np.float32)
    return screen(i,np.clip(o*st,0,1).astype(np.float32))
def lichtmalen(kurven,breite=1.,schein=10):
    """Slow Shutter: helle Punkte ziehen beim Schwenk geschwungene Spuren. kurven=[(Punkte Nx2 0..1, Farbe BGR, Dicke, Staerke)]"""
    o=np.zeros((H,W,3),np.float32)
    for K in kurven:
        P,c,d,s_=K[:4]; dash=K[4] if len(K)>4 else None
        t=np.linspace(0,len(P)-1,90); q=np.stack([np.interp(t,range(len(P)),np.array(P)[:,k]) for k in(0,1)],1)
        for _ in range(3): q[1:-1]=cv2.blur(q.astype(np.float32),(1,15))[1:-1]
        L=np.zeros((H,W),np.float32)
        if dash:
            Z=q*[W,H]; S_=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(Z,axis=0).T))]); z0=dash[2] if len(dash)>2 else 0
            for a0 in np.arange(z0,S_[-1],dash[0]+dash[1]):
                p=[(np.interp(b,S_,Z[:,0]),np.interp(b,S_,Z[:,1])) for b in(a0,a0+dash[0])]; cv2.line(L,*[tuple(int(v*16) for v in e) for e in p],1.,max(1,int(d*breite)),cv2.LINE_AA,4)
        else: cv2.polylines(L,[np.int32(q*[W,H]*16)],False,1.,max(1,int(d*breite)),cv2.LINE_AA,4)
        o+=L[...,None]*np.array(c,np.float32)*s_
    o=np.clip(o,0,2); return np.clip(cv2.GaussianBlur(o,(0,0),1.3)+cv2.GaussianBlur(o,(0,0),schein)*.9,0,1)
def buendel(P,n,ab,farben,dicke,st,seed=0,dash=None,wirr=0):
    g=np.random.default_rng(seed); P=np.array(P,float); T=np.gradient(P,axis=0); N=np.stack([-T[:,1],T[:,0]],1); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-6; R=[]
    for k in range(n): f=(k-(n-1)/2)*ab*(1+g.uniform(-.25,.25)); R.append((P+N*f*np.linspace(.75,1.3,len(P))[:,None]+g.normal(0,.002,P.shape)+np.cumsum(g.normal(0,wirr,P.shape),0)*[0,1],farben[int(g.integers(len(farben)))],g.uniform(*dicke),g.uniform(*st))+((dash+(g.uniform(0,dash[0]+dash[1])*.35,),) if dash else ()))
    return R
def schwenk(i,flow,n=24):
    """Verwischen entlang eines frei geformten Wegs (flow: Funktion t->(dx,dy) in Pixeln)"""
    x=(np.clip(i,0,1)**2.2).astype(np.float32); r=np.zeros_like(x)
    for t in np.linspace(-.5,.5,n): dx,dy=flow(t); r+=cv2.remap(x,(XX+dx).astype(np.float32),(YY+dy).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    return np.clip(r/n,0,1)**(1/2.2)
def wellenlinien(i,f=0,seed=4):
    """Bild wird zu fliessenden farbigen Wellenlinien, dazwischen dunkel"""
    j=np.clip(sat(cv2.resize(i,(480,202),interpolation=cv2.INTER_AREA),1.6),0,1).reshape(-1,3); o=np.argsort(-(j.max(1)*(.35+j.max(1)-j.min(1)))); g=np.random.default_rng(seed); pal=j[o[:1500]]; pal=pal/np.maximum(pal.max(1,keepdims=True),.2)
    n=1600; q=np.zeros((n,3),np.float32); k=0; t=np.arange(n)
    q+=np.array([.035,.045,.075],np.float32)
    for c in np.sort(g.uniform(300,1560,30)): q+=(np.exp(-((t-c)/g.choice([3,5,8,14]))**2)*g.choice([.25,.5,1.]))[:,None]*pal[g.integers(len(pal))]
    q[:330]=np.array([.05,.17,.19])*(.9+.1*np.sin(t[:330]/9))[:,None]
    u=(YY-H*.02)*1.05+(XX-W)*.36; w=np.sin(YY/42+XX/260)*(24+30*sm(XX,W*.5,W)*sm(YY,H*.4,H*.6))+np.sin(YY/19+1)*8; p=u*1.02+w+330
    o=cv2.remap(np.clip(q,0,1)[:,None].repeat(8,1),np.full_like(p,4),p.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    e=sm(XX+(YY-H)*1.55*(.6+.4*YY/H)+np.sin(YY/33)*46+np.sin(YY/14)*12,W*.30,W*.303); return o*e[...,None]
def zug(i,ang,cx,cy,f=.3,zahn=(0,120),seed=1,gegen=None):
    """Scale Wipe / Pixel-Stretch: ab einer Ankerlinie wird das Bild in eine Richtung lang gezogen, die Kante franst in Linien aus"""
    g=np.random.default_rng(seed); a=np.radians(ang); ux,uy=np.cos(a),-np.sin(a); Q=(XX-cx)*ux+(YY-cy)*uy; P=-(XX-cx)*uy+(YY-cy)*ux; n=int(P.max()-P.min())+4; e=np.zeros(n); r=np.zeros(n); k=0
    while k<n: b=int(g.choice([1,2,2,3,4,7])); e[k:k+b]=g.uniform(*zahn); r[k:k+b]=g.random()**3*(gegen or 0); k+=b
    ix=(P-P.min()).astype(int); w=e[ix]; A=-Q; N=np.where(A>w,-(w+(A-w)*f),Q); R=r[ix]; N=np.where(Q>0,np.maximum(Q-R*(1-np.exp(-Q/90)),0),N); d=N-Q
    return cv2.remap(i,(XX+d*ux).astype(np.float32),(YY+d*uy).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
def beben(f,treffer,st=1.):
    """Shake auf den Schlag: harter Beat = grosser Ausschlag, klingt schnell ab. Liefert dx,dy,Drehung,Zoom"""
    x=y=r=z=0.
    for h,a in treffer.items():
        if 0<=f-h<9: e=a*st*np.exp(-(f-h)/1.9); p=(f-h)*2.4+h; x+=e*np.sin(p*1.9)*.010; y+=e*np.cos(p*2.3)*.013; r+=e*np.sin(p*1.3)*.55; z+=e*.022
    return x,y,r,z
