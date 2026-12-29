"""Nacht-Edit auf den Takt, 3:2 (1620x1080, 30 Bilder/s). Schnitte liegen auf dem Taktraster aus plan.py.
python3 edit.py a b  oder  python3 edit.py -l 1 2 3   -> fr/%04d.png"""
import cv2 as _c; _c.setNumThreads(1)
import sys,os,cv2,numpy as np
from fx import *
import uebergaenge as U, ref as R
from plan import P,fr
HERE=os.path.dirname(os.path.abspath(__file__)); N=448; ENDE=fr(29)
# je Szene (Startschlag): Ausschnitt Mitte x, y, Zoom, Helligkeit (Gamma), Saettigung
A={-1:(.5,.5,1.,1.15,.8),0:(.45,.5,1.,.78,.85),2:(.5,.45,1.,.95,.78),4:(.45,.5,1.,.60,.85),5:(.5,.5,1.,.92,.8),6.93:(.40,.5,1.,1.05,.6),7.76:(.55,.5,1.,1.0,.62),8.47:(.55,.5,1.,.90,.8),9.26:(.5,.3,1.,.85,.75),10:(.45,.5,1.,.82,.8),
12:(.5,.5,1.,.78,.8),13:(.6,.75,1.05,1.5,.65),14:(.5,.8,1.,1.35,.7),15:(.5,.85,1.15,1.1,.7),16:(.5,.5,1.,.95,.7),18:(.4,.75,1.,.95,.75),19:(.4,.7,1.05,.95,.8),20:(.55,.5,1.05,1.1,.6),21:(.5,.6,1.,.82,.75),
22.92:(.5,.5,1.,.90,.75),24:(.32,.45,1.42,.80,.8),25:(.5,.5,1.,.92,.8),26:(.5,.5,1.05,1.0,.6),26.53:(.40,.60,1.4,.98,.8)}
# Uebergang an jedem Schnitt (ref.py): Art, Laufrichtung (0 rechts, 90 hoch, 180 links, 270 runter), immer gerade, nie schraeg
UE={-1:('n',0),0:('flacker',0),2:('reissen',90),4:('stotter',0),5:('flick',180),6.93:('reissen',0),7.76:('flick',0),8.47:('reissen',270),9.26:('flick',180),10:('reissen',90),12:('leck',0),13:('flacker',0),14:('reissen',90),15:('stotter',0),
16:('leck',0),18:('reissen',270),19:('flick',180),20:('leck',0),21:('dunkel',270),22.92:('reissen',90),24:('flick',0),25:('reissen',180),26:('flick',0),26.53:('leck',0)}
ONE={1.5:'hell',3:'dunkel',6:'hell',11:'dunkel',17:'hell',22:'dunkel'}      # One Framers: nur Bilder der eigenen Szene
SHAKE={6.93:.005,8:.005,8.47:.005,9.26:.005,10:.007,16:.005,22.92:.005,24:.006,25:.005,26:.006,26.53:.006}      # jedes mad bekommt einen kleinen Ruck
START={0:.006,13:.012,32:.005,39:.008}     # Bild: Staerke, die gemessenen Schlaege am Anfang
FLARE={0:.5,2:.5,5:.6,10:.5,12:.6,26.53:.5}      # Lampen, Kronleuchter, Abendsonne
S=[(fr(a),fr(b),c,q,q+(fr(b)-fr(a))*s/30*.98,a) for a,b,c,q,s in P]
def welche(f): return next((k for k,s in enumerate(S) if s[0]<=f<s[1]),len(S)-1)
_j={}
def roh(n,q):
    q=int(max(0,q))
    if (n,q) not in _j:
        i=None
        for e in(q,q-1,q-2,q-3,q+1,q+2):
            i=cv2.imread(f'{HERE}/q/{n}/{e:04d}.jpg')
            if i is not None: break
        if len(_j)>10: _j.pop(next(iter(_j)))
        _j[n,q]=i
    return _j[n,q]
FL=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def fluss(A_,B_):
    h,w=A_.shape[:2]; g=[cv2.cvtColor(cv2.resize(x,(w//4,h//4),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for x in(A_,B_)]; return cv2.resize(cv2.GaussianBlur(FL.calc(g[0],g[1],None),(0,0),1.5),(w,h))*4
def zwischen(n,q):      # Bild an einer Kommastelle, entlang der gemessenen Bewegung gerechnet
    a=int(q); t=q-a; X=roh(n,a)
    if t<.12: return X
    Y=roh(n,a+1)
    if t>.88: return Y
    h,w=X.shape[:2]; v,r=fluss(X,Y),fluss(Y,X); y,x=np.mgrid[0:h,0:w].astype(np.float32); m=lambda I,u,s:cv2.remap(I,x-u[...,0]*np.float32(s),y-u[...,1]*np.float32(s),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(m(X,v,t),1-t,m(Y,r,1-t),t,0)
def slow_shutter(n,q,L):
    X=zwischen(n,q); a=int(q); v=fluss(roh(n,a),roh(n,a+1))*L; h,w=X.shape[:2]; m=np.percentile(np.hypot(v[...,0],v[...,1]),97)
    if m<3: return X
    v=cv2.GaussianBlur(v,(0,0),4)*min(1,w*.03/m); y,x=np.mgrid[0:h,0:w].astype(np.float32); o=0; T=9
    for t in np.linspace(-.5,.5,T,dtype=np.float32): o=o+cv2.remap(X,x+v[...,0]*t,y+v[...,1]*t,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
    return np.clip(o/T,0,255).astype(np.uint8)
def remap(t,n):         # Time Remap: am Schnitt etwas schneller, in der Mitte ruhiger, insgesamt Echtzeit
    x=np.linspace(0,1,201); v=.78+.7*np.exp(-x*n/3)+.6*np.exp(-(1-x)*n/3); c=np.cumsum(v); return float(np.interp(np.clip(t,0,1),x,(c-c[0])/(c[-1]-c[0])))
def bild(k,f,tease=False):
    a,b,c,q0,q1,j=S[k]; n=b-a; t=(f-a)/n; q=q0+(q1-q0)*remap(t,n); v=(q1-q0)*(remap(t+1/n,n)-remap(t,n)) if f<b-1 else (q1-q0)/n
    I=slow_shutter(c,q,.9*v); h,w=I.shape[:2]; cx,cy,z=A[j][:3]; e=UE[j]; z*=1.08 if e[0] in('reissen','flick') else 1.03 if e[0]=='dunkel' else 1
    ch=min(h,w*H/W)/z; cw=ch*W/H; x0=np.clip(w*cx-cw/2,0,w-cw); y0=np.clip(h*cy-ch/2,0,h-ch); M=np.float32([[W/cw,0,-x0*W/cw],[0,H/ch,-y0*H/ch]])
    n_=UE[S[k+1][5]] if k+1<len(S) else ('n',0); L=[]; dx=dy=ro=0
    for (g,l,o),w_,sg in(((.13,70,0) if tease else R.hinein(e[0],(f-a)/30),e[1],-1),(R.heraus(n_[0],b-f),n_[1],1)):      # neue Szene kommt an, alte reisst los
        u=np.radians(w_); dx+=sg*g*np.cos(u); dy-=sg*g*np.sin(u)*W/H*.42; ro+=o*(1 if np.cos(u)>=0 else -1)
        if l>=3: L.append((w_,l))
    if ro or dx or dy: D=np.vstack([cv2.getRotationMatrix2D((W/2,H/2),ro,1),[0,0,1]]); D[0,2]+=dx*W; D[1,2]+=dy*H; M=(D@np.vstack([M,[0,0,1]]))[:2].astype(np.float32)
    i=np.clip(cv2.warpAffine(I,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)/255,0,1)
    for w_,l in L: i=U.wischen(i,w_,l)
    return i
_p={}
def punkte(k):          # Schwarz- und Weisspunkt je Szene fest, damit nichts pumpt
    if k not in _p: a,b=S[k][:2]; L=np.concatenate([lum(cv2.resize(roh(S[k][2],q),(160,90),interpolation=cv2.INTER_AREA).astype(np.float32)/255).ravel() for q in np.linspace(S[k][3],S[k][4]-1,4)]); lo,hi=np.percentile(L,[1.,99.6]); _p[k]=(min(lo,.12)*.8,max(hi,lo+.45)*1)     # Gesicht im harten Licht nicht ausbrennen
    return _p[k]
TX=[0,.12,.35,.62,.86,1.]; TB,TR=[.98,.90,.80,.79,.85,.95],[1.01,1.04,1.07,1.04,1.01,1.]
def farbe(i,k):         # ein warmer, dunkler Filmlook fuer alles: cremige Lichter, ruhige Farben
    lo,hi=punkte(k); g,s=A[S[k][5]][3:]; j=np.clip((i-lo)/(hi-lo),0,None); j=np.where(j>.75,.75+.25*(1-np.exp(-(j-.75)/.25)),j)**g; l=lum(j)[...,None]; j=np.clip(l+(j-l)*s,0,1); j=mix(j,skurve(j).astype(np.float32),.24); l=lum(j)
    j=np.clip(j*np.dstack([np.interp(l,TX,q) for q in(TB,[1]*6,TR)]).astype(np.float32)*.985+np.float32([.012,.012,.013]),0,1); L=cv2.cvtColor(j.astype(np.float32),cv2.COLOR_BGR2LAB); b=L[...,2]; a=L[...,1]; L[...,2]=np.where(b<0,b*.62,b)+3.2*sm(L[...,0],15,85); L[...,1]=np.where(a<-6,-6+(a+6)*.6,a)
    return np.clip(cv2.cvtColor(L,cv2.COLOR_LAB2BGR),0,1)
def leuchten(i,st):     # Optical Flare: weiches, stilles Leuchten, keine Strahlen
    h=cv2.resize(i,(W//6,H//6),interpolation=cv2.INTER_AREA).astype(np.float32); h=h*sm(lum(h),.68,.95)[...,None]; g=.55*cv2.GaussianBlur(h,(0,0),5)+.75*cv2.GaussianBlur(h,(0,0),16); return np.clip(screen(i,np.clip(cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC)*np.float32([.55,.82,1.])*.6*st,0,1)),0,1)
def szene(k,f,tease=False): i=farbe(bild(k,f,tease),k); st=FLARE.get(S[k][5]); return leuchten(i,st) if st else i
_a={}
def zeichen(b):
    if b not in _a: a=cv2.imread(HERE+'/A2.png',0).astype(np.float32)/255; _a[b]=cv2.resize(a,(b,int(b*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA)
    return _a[b]
NAME=[(10,12,.40,.80),(20,21,.5,.5)]    # rotes Zeichen auf der ersten und dritten grossen Snare, dazu am Ende auf Schwarz
def name(i,f):
    ende=f>=ENDE+3
    if ende: b,a,hell=200,f-ENDE-3,(0,1,5,14)
    else:
        n=next((n for n in NAME if fr(n[0])<=f<fr(n[1])),None)
        if n is None: return i
        a=f-fr(n[0]); b,hell=165,(0,3,4,9)
    m=np.zeros((H,W),np.float32); z=zeichen(b); y,x=int(H*(.5 if ende else n[2]))-z.shape[0]//2,int(W*(.5 if ende else n[3]))-b//2; m[y:y+z.shape[0],x:x+b]=z
    if ende and a<9: Y,X=np.mgrid[0:H,0:W].astype(np.float32); m=m*sm((a+1)/9*1.25-((Y-y)/z.shape[0]*.72+(X-x)/b*.28),0,.16)
    s=np.clip(cv2.GaussianBlur(m,(0,0),22)*1.2,0,.45)[...,None]; c=np.float32([.06,.05,1.] if a in hell else [.15,.015,.80]); o=i*(1-s)*(1-m[...,None])+m[...,None]*c
    return screen(o,cv2.GaussianBlur(m,(0,0),26)[...,None]*c*.45) if a in hell else o
def frame(f):
    if f>=ENDE: i=np.zeros((H,W,3),np.float32)
    else:
        k=welche(f); a,b,_,_,_,j=S[k]; i=szene(k,f); t=(f-a)/30; c=b-f; nj=S[k+1][5] if k+1<len(S) else 29; n=UE.get(nj,('dunkel',0)); e=UE[j]
        o=next(((v,f-fr(q)) for q,v in ONE.items() if 0<=f-fr(q)<2),None)
        if o: i=U.licht_ab(i,.03+.10*o[1]) if o[0]=='hell' else i*.10
        if n[0]=='flick' and c in(5,4): i=szene(k+1,S[k+1][0]+5-c,True)
        i=R.licht_heraus(n[0],i,c); i=R.licht_hinein(e[0],i,t,e[2] if len(e)>2 else None)
        if j==-1 and f<6: i=U.licht_ab(i,.16+f/30)      # der erste Ton macht das Licht an
        z=max((x for x in START if x<=f),default=None) if f<fr(3.5) else None
        if z is not None and f-z<7: d=f-z; w=z*1.3; Q=START[z]*np.exp(-d/2.3); i=tf(i,1+2.2*Q,Q*28*np.sin(d*2.3+w),Q*np.cos(d*2.6+w),Q*1.3*np.sin(d*2.9+w))
        q=next((q for q in SHAKE if 0<=f-fr(q)<7),None)
        if q is not None: d=f-fr(q); w=q*1.7; Q=SHAKE[q]*np.exp(-d/2.1); i=tf(i,1+2.2*SHAKE[q]*np.exp(-d/3.),Q*28*np.sin(d*2.3+w),Q*np.cos(d*2.6+w),Q*1.3*np.sin(d*2.9+w))
    return np.clip(name(i,f),0,1)
def render(f): return (np.clip(film(frame(f).astype(np.float32),f,grain=.026 if f<ENDE else .012,hal=.20,vig=.24),0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    os.makedirs(HERE+'/fr',exist_ok=True)
    for f in(range(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)==3 and sys.argv[1]!='-l' else map(int,sys.argv[2:])): cv2.imwrite(f'{HERE}/fr/{f:04d}.png',render(f))
