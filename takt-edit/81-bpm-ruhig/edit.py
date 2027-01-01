"""Ruhiger Edit, 3:2 (1620x1080, 30 Bilder/s). Schnitte auf den Schlaegen (plan.py), der gesprochene Satz am Anfang schreibt sich selbst.
python3 edit.py -l 1 2 3   -> fr/%04d.png"""
import cv2 as _c; _c.setNumThreads(1)
import sys,os,cv2,numpy as np
from fx import *
import sauber as R, flow as FLOW, schrift as SCH
from plan import *
# je Szene: Ausschnitt Mitte x, y, Zoom, Helligkeit (Gamma), Saettigung
A={0:(0,.25,1.2,1.0,.85),1:(.5,.5,1,.92,.82),2:(1,.12,1.17,.90,.78),3:(.5,.3,1,.92,.8),4:(.5,.35,1,1.15,.72),5:(.5,.3,1,.66,.85),6:(.6,.5,1,1.2,.5),7:(.5,.3,1,.88,.85),8:(.5,.3,1,.80,.72),9:(.5,.5,1,1.15,.7),10:(.5,.3,1,.68,.82)}
# Uebergang in die Szene hinein, Laufrichtung (0 rechts, 90 hoch, 180 links, 270 runter)
UE={0:('n',0),1:('wisch',0),2:('kamera',0),3:('grunge',0),4:('flick',180),5:('schlag',0),6:('kamera',0),7:('drop',0),8:('wisch',90),9:('grunge',0),10:('kamera',0)}
ONE={0:.30,5:.16,9:.08}
PULS=[]
SHAKE={2:.004,3:.005,5:.004,6:.004,7:.006,9:.004,10:.004}
START={0:.007}
PERSON={7:(1,1,1,1,1,.7,.45,.2)}
FLARE={k:.45 for k in range(K_)}
S=[(CUT[k],CUT[k+1],k) for k in range(K_)]
welche=lambda f:next((k for k,s in enumerate(S) if s[0]<=f<s[1]),K_-1)
_j={}
def roh(k,q):
    L=EIN[str(k)]['L']; x=L[int(min(max(0,q),len(L)-1))]; c=k
    if (c,x) not in _j:
        if len(_j)>10: _j.pop(next(iter(_j)))
        _j[c,x]=cv2.imread(f'{HERE}/q/{Q[c][1]}/{x:04d}.jpg')
    return _j[c,x]
FL=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def fluss(A_,B_):
    h,w=A_.shape[:2]; g=[cv2.cvtColor(cv2.resize(x,(w//4,h//4),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for x in(A_,B_)]; return cv2.resize(cv2.GaussianBlur(FL.calc(g[0],g[1],None),(0,0),1.5),(w,h))*4
def zwischen(k,q):      # Bild an einer Kommastelle, entlang der gemessenen Bewegung. Nur ein Quellbild, damit keine Doppelkanten entstehen
    a=int(q); t=q-a; X=roh(k,a)
    if t<.10: return X
    Y=roh(k,a+1)
    if t>.90: return Y
    h,w=X.shape[:2]; y,x=np.mgrid[0:h,0:w].astype(np.float32); m=lambda I,u,s:cv2.remap(I,x-u[...,0]*np.float32(s),y-u[...,1]*np.float32(s),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return m(X,fluss(X,Y),t) if t<.5 else m(Y,fluss(Y,X),1-t)
def slow_shutter(k,q,L,gr=.026):
    X=zwischen(k,q); a=int(q); v=fluss(roh(k,a),roh(k,a+1))*np.float32(L); h,w=X.shape[:2]; m=np.percentile(np.hypot(v[...,0],v[...,1]),97)
    if m<3: return X
    v=cv2.GaussianBlur(v,(0,0),4)*np.float32(min(1,w*gr/m)); y,x=np.mgrid[0:h,0:w].astype(np.float32); o=0; T=9
    for t in np.linspace(-.5,.5,T,dtype=np.float32): o=o+cv2.remap(X,x+v[...,0]*t,y+v[...,1]*t,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
    return np.clip(o/T,0,255).astype(np.uint8)
def remap(t,n):         # Time Remap: am Schnitt etwas schneller, in der Mitte ruhiger, insgesamt gleich lang
    x=np.linspace(0,1,201); v=.80+1.5*np.exp(-x*n/4.5)+1.3*np.exp(-(1-x)*n/4.5); c=np.cumsum(v); return float(np.interp(np.clip(t,0,1),x,(c-c[0])/(c[-1]-c[0])))
def raender(k):
    r=[0,0,0,0]; e=UE[k]; n_=UE.get(k+1,('n',0))
    if e[0] in R.K: r[{0:1,180:0,90:2,270:3}[e[1]]]=R.RAND
    if n_[0] in R.K: r[{0:0,180:1,90:3,270:2}[n_[1]]]=R.RAND
    return r
def bild(k,f,ext=(0,0,0,0),maske=None):
    a,b,_=S[k]; n=b-a; v=EIN[str(k)]['v']; f_=min(max(f,a),b+6); q=n*v*remap((f_-a)/n,n) if f_<=b else n*v+(f_-b)*v; q=min(q,len(EIN[str(k)]['L'])-1.01); g=n*v*(remap((f_-a+1)/n,n)-remap((f_-a)/n,n)) if f_<b else v
    rand=max(np.exp(-max(0,f_-a)/2.5),np.exp(-max(0,b-1-f_)/2.5)); I=slow_shutter(k,q,.75*g*rand) if maske is None else maske(zwischen(k,q),q); h,w=I.shape[:2]; cx,cy,z=A[k][:3]; l,r,o,u=raender(k); ch=min(h/z,w*H/W/z,h/(1+o+u),w*H/W/(1+l+r)); cw=ch*W/H
    x0=np.clip(w*cx-cw/2,l*cw,max(l*cw,w-cw-r*cw)); y0=np.clip(h*cy-ch/2,o*ch,max(o*ch,h-ch-u*ch)); l,r,o,u=ext; g=W/cw
    M=np.float32([[g,0,-x0*g+l*W],[0,g,-y0*g+o*H]]); return np.clip(cv2.warpAffine(I,M,(W+round((l+r)*W),H+round((o+u)*H)),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)/255,0,1)
_p={}
def punkte(k):          # Schwarz- und Weisspunkt je Szene fest, damit nichts pumpt
    if k not in _p: L=np.concatenate([lum(cv2.resize(roh(k,q),(160,90),interpolation=cv2.INTER_AREA).astype(np.float32)/255).ravel() for q in np.linspace(0,len(EIN[str(k)]['L'])-1,4)]); lo,hi=np.percentile(L,[1.,99.6]); _p[k]=(min(lo,.12)*.8,max(hi,lo+.45))
    return _p[k]
TX=[0,.12,.35,.62,.86,1.]; TB,TR=[.98,.92,.86,.86,.90,.97],[1.01,1.04,1.07,1.04,1.01,1.]
def schild(i):          # gruenes Notausgang-Schild oben links: ohne Farbe und so hell wie die Wand, damit es nicht ablenkt
    h,w=i.shape[:2]; y,x=np.mgrid[0:h,0:w].astype(np.float32); z=(1-sm(y/h,.10,.20))*(1-sm(x/w,.30,.42)); c=i[...,0]*.5+i[...,1]*.5-i[...,2]; c=c-np.median(c[:h//5,:w//3]); m=(c>.035)&(z>0); m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((61,61),np.uint8)); m=cv2.GaussianBlur(cv2.dilate(m,np.ones((25,25),np.uint8)).astype(np.float32),(0,0),6)*z; t=np.median(i[:h//5,:w//3].reshape(-1,3)[::97],0)
    return i*(1-m[...,None])+(t*(.92+.08*lum(i)[...,None])).astype(np.float32)*m[...,None]
def farbe(i,k):         # ein warmer, dunkler Filmlook fuer alles
    if k==2: i=schild(i)*np.float32([1.13,.985,.965])
    lo,hi=punkte(k); g,s=A[k][3:]; j=np.clip((i-lo)/(hi-lo),0,None); j=np.where(j>.75,.75+.25*(1-np.exp(-(j-.75)/.25)),j)**g; l=lum(j)[...,None]; j=np.clip(l+(j-l)*s,0,1); j=mix(j,skurve(j).astype(np.float32),.24); l=lum(j)
    j=np.clip(j*np.dstack([np.interp(l,TX,q) for q in(TB,[1]*6,TR)]).astype(np.float32)*.985+np.float32([.012,.012,.013]),0,1); L=cv2.cvtColor(j.astype(np.float32),cv2.COLOR_BGR2LAB); b=L[...,2]; a=L[...,1]; L[...,2]=np.where(b<0,b*.62,b)+1.0*sm(L[...,0],15,85); L[...,1]=np.where(a<-6,-6+(a+6)*.6,a)
    if k==0: u=sm(-b,1,7); L[...,1]*=1-.8*u; L[...,2]*=1-.7*u          # violetter Lichtstreifen neben dem Fenster
    return np.clip(cv2.cvtColor(L,cv2.COLOR_LAB2BGR),0,1)
def leuchten(i,st):     # Optical Flare: weiches, stilles Leuchten, keine Strahlen
    b_,w_=i.shape[:2]; h=cv2.resize(i,(w_//6,b_//6),interpolation=cv2.INTER_AREA).astype(np.float32); h=h*sm(lum(h),.68,.95)[...,None]; g=.55*cv2.GaussianBlur(h,(0,0),6.7)+.75*cv2.GaussianBlur(h,(0,0),21); return np.clip(screen(i,np.clip(cv2.resize(g,(w_,b_),interpolation=cv2.INTER_CUBIC)*np.float32([.55,.82,1.])*.6*st,0,1)),0,1)
_o=[]
def matte(I,_):         # Person freistellen (MODNet)
    if not _o: import onnxruntime as o; p=o.SessionOptions(); p.intra_op_num_threads=1; _o.append(o.InferenceSession(os.environ['MODNET'],p,providers=['CPUExecutionProvider']))
    s=_o[0]; h,w=I.shape[:2]; W_=int(round(512*w/h/32))*32; j=cv2.resize((I/255.)**.6,(W_,512))[...,::-1].astype(np.float32)*2-1; m=s.run(None,{s.get_inputs()[0].name:j.transpose(2,0,1)[None]})[0][0,0]
    n,l,t,_=cv2.connectedComponentsWithStats((m>.3).astype(np.uint8)); g=[i for i in range(1,n) if t[i,4]>.2*t[1:,4].max()]; b=cv2.dilate(np.isin(l,g).astype(np.uint8),np.ones((9,9),np.uint8)); return cv2.cvtColor((cv2.resize(m*b,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1)*255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
def szene(k,f,ext=(0,0,0,0)):
    i=leuchten(scharf(farbe(bild(k,f,ext),k),k).astype(np.float32),FLARE[k]); d=f-S[k][0]
    if k in PERSON and d<len(PERSON[k]): i=FLOW.person(i,bild(k,f,ext,maske=matte)[...,0],PERSON[k][max(0,d)],.8)
    return i
def schwenk(k,f):       # k ist die neue Szene
    art,w=UE[k]; m=R.RAND; e={0:((m,0,0,0),(0,m,0,0)),180:((0,m,0,0),(m,0,0,0)),90:((0,0,0,m),(0,0,m,0)),270:((0,0,m,0),(0,0,0,m))}[w]; return R.streifen(szene(k-1,f,e[0]),szene(k,f,e[1]),w,art,f-S[k][0])
GX,GY=[0,.15,.251,.368,.40,.469,.52,.626,.69,1.],[0,.056,.16,.506,.673,.857,.876,.837,.825,1.]
from scipy.interpolate import PchipInterpolator as _PI
GK=_PI(GX,GY)(np.linspace(0,1,1025)).astype(np.float32); GD={-3:.2,-2:.5,-1:.88,0:1.,1:.72,2:.42,3:.16}; GRUNGE=[k for k in UE if UE[k][0]=='grunge']; RUCK=[k for k in UE if UE[k][0]=='ruck']
def grunge(i,f):        # 7 Bilder um den Schnitt schwarz-weiss, steile Kurve, Korn
    d=min((f-S[k][0] for k in GRUNGE),key=abs); s=GD.get(d,0)
    if not s: return i
    n=cv2.resize(np.random.default_rng(900+f).uniform(-.30,.30,(540,810)).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
    g=GK[(np.clip(i+n*(.25+.75*np.clip(lum(i)[...,None]*3,0,1)),0,1)*1024).astype(int)]; return i*(1-s)+lum(g.astype(np.float32))[...,None]*s
_a={}
def zeichen(b):
    if b not in _a: a=cv2.imread(HERE+'/A2.png',0).astype(np.float32)/255; _a[b]=cv2.resize(a,(b,int(b*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA)
    return _a[b]
NAME=(BEAT[9]+8,CUT[10]-12)      # rotes Zeichen ueber dem glitzernden Wasser, weg bevor die Kamera blitzt
def name(i,f):
    ende=f>=ENDE+8
    if ende: b,a=200,f-ENDE-8
    elif NAME[0]<=f<NAME[1]: b,a=143,f-NAME[0]
    else: return i
    m=np.zeros((H,W),np.float32); z=zeichen(b); y,x=H//2-z.shape[0]//2,W//2-b//2; m[y:y+z.shape[0],x:x+b]=z
    if a<9: Y,X=np.mgrid[0:H,0:W].astype(np.float32); m=m*sm((a+1)/9*1.25-((Y-y)/z.shape[0]*.72+(X-x)/b*.28),0,.16)      # wird von oben nach unten gezeichnet
    return SCH.zeichne(i,m,(.15,.015,.80)) if ende else SCH.zeichne(i,m)
CREME=(.80,.89,.92)      # Schriftfarbe wie auf dem Cover, das Zeichen bleibt rot
def text(i,f):
    t=T0+f/30
    for w,e,g,x,y in TEXT:
        if w[0][1]-1/60<=t<e+.17: i=SCH.zeichne(i,SCH.maske(H,W,[(a,b-1/60,c) for a,b,c in w],t,g,x*W,y*H,g*.039,e),CREME)
    return i
UNTEN=1                 # kein Text, also kein dunkler Rand
KLICK={2:3.420,6:9.355,10:15.272}      # Kamera: das neue Bild blitzt 2 Bilder lang auf, genau auf dem kleinen Kick vor dem Schlag, dann der Schnitt auf dem Schlag
SERIE={k:(fr(z),fr(z)+1) for k,z in KLICK.items()}
def roh_frame(f):
    for k in range(K_):
        if k in SERIE and f in SERIE[k]: return szene(k,S[k][0]+f-SERIE[k][0])*.92
    k=welche(f); a,b,_=S[k]; d=f-a; c=f-b; e=UE[k]; n=UE.get(k+1,('n',0))
    i=schwenk(k,f) if e[0] in R.K and d<=R.BIS else schwenk(k+1,f) if n[0] in R.K and c>=R.VON else szene(k,f)
    if n[0]=='drop' and c>=-4: i=i*(.22,.05,0,0)[c+4]      # Stille vor dem Drop: Schwarz, dann knallt das Bild auf den Schlag
    if e[0]=='dunkel' and 0<=d<len(R.SCHWARZ): i=R.dunkel(i,d)
    db=f-BEAT[k]
    if k in ONE and 0<=db<8: i=R.licht(i,db,ONE[k])
    z=max(x for x in START if x<=f) if f<20 else None
    if z is not None and f-z<7: d_=f-z; w=z*1.3; q=START[z]*np.exp(-d_/2.3); i=tf(i,1+2.2*q,q*28*np.sin(d_*2.3+w),q*np.cos(d_*2.6+w),q*1.3*np.sin(d_*2.9+w))
    ST=[(db,SHAKE[k],k)] if k in SHAKE and 0<=db<7 else []; ST+=[(f-fr(t),v,t) for t,v in KICK.items() if 0<=f-fr(t)<6]
    for d,v,w in ST: w=w*1.7; q=v*np.exp(-d/2.1); i=tf(i,1+2.2*v*np.exp(-d/3.),q*28*np.sin(d*2.3+w),q*np.cos(d*2.6+w),q*1.3*np.sin(d*2.9+w))
    return i
def frame(f):
    if f>=ENDE: return name(np.zeros((H,W,3),np.float32),f)
    i=roh_frame(f)*UNTEN*float(np.interp(f,[fr(16.45),ENDE-1],[1,.0]))**1.0
    for k in RUCK: i=FLOW.ruck(i,f-S[k][0])
    return np.clip(name(text(grunge(np.clip(i,0,1),f),f),f),0,1)
def scharf(i,k): return np.clip(i+.5*(i-cv2.GaussianBlur(i,(0,0),1.3)),0,1)
def render(f): return (np.clip(film(frame(f).astype(np.float32),f,grain=.020 if f<ENDE else .010,hal=.20,vig=.32),0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    os.makedirs(HERE+'/fr',exist_ok=True)
    for f in map(int,sys.argv[2:]): cv2.imwrite(f'{HERE}/fr/{f:04d}.png',render(f))
