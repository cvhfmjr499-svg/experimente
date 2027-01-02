"""Langsamer Edit, 3:2 (1620x1080, 30 Bilder/s). Zu jeder gesungenen Zeile der passende Clip (plan.py), der Text schreibt sich selbst mit.
python3 edit.py -l 1 2 3   -> fr/%04d.png"""
import cv2 as _c; _c.setNumThreads(1)
import sys,os,cv2,numpy as np
from fx import *
import sauber as R, flow as FLOW, schrift as SCH
from plan import *
# je Szene: Ausschnitt Mitte x, y, Zoom, Helligkeit (Gamma), Saettigung
A={k:(.5,.3,1,.92,.96) for k in range(10)}; A.update({1:(.5,.3,1,.70,.95),3:(.5,0,1,.72,.92),6:(.5,.3,1,.85,.95),4:(.5,.5,1,.92,.96),5:(.57,.5,1,.9,.96),7:(.3,0,1,1.,.96),9:(.3,.3,1,.76,.95)})
# Uebergang in die Szene hinein, Laufrichtung (0 rechts, 90 hoch, 180 links, 270 runter)
UE={0:('n',0),1:('schlag',0),2:('wisch',0),3:('schlag',0),4:('flick',180),5:('schlag',0),6:('drop',0),7:('wisch',90),8:('kamera',0),9:('wisch',0)}
ONE={0:.2,6:.14}
PULS=[]
SHAKE={3:.004,5:.004,6:.005}
START={0:.005}
PERSON={}
FLARE={k:.22 for k in range(K_)}
S=[(CUT[k],CUT[k+1],k) for k in range(K_)]
welche=lambda f:next((k for k,s in enumerate(S) if s[0]<=f<s[1]),K_-1)
_j={}
def roh(k,q):
    L=EIN[str(k)]['L']; x=L[int(min(max(0,q),len(L)-1))]; c=k
    if (c,x) not in _j:
        if len(_j)>10: _j.pop(next(iter(_j)))
        _j[c,x]=cv2.imread(f'{HERE}/q2/{Q[c][1]}/{x:04d}.jpg')
    return _j[c,x]
FL=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def fluss(A_,B_):
    h,w=A_.shape[:2]; g=[cv2.cvtColor(cv2.resize(x,(w//4,h//4),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for x in(A_,B_)]; return cv2.resize(cv2.GaussianBlur(FL.calc(g[0],g[1],None),(0,0),1.5),(w,h))*4
_r=[]; _z={}
def zwischen(k,q):      # Bild an einer Kommastelle, mit RIFE berechnet: Person und schneller Hintergrund bleiben getrennt
    a=int(q); t=q-a; X=roh(k,a)
    if t<.06: return X
    Y=roh(k,a+1)
    if t>.94: return Y
    if (k,q) in _z: return _z[k,q]
    if not _r: import onnxruntime as o; p=o.SessionOptions(); p.intra_op_num_threads=1; _r.append(o.InferenceSession(HERE+'/rife49.onnx',p,providers=['CPUExecutionProvider']))
    h,w=X.shape[:2]; h_,w_=-(-h//64)*64,-(-w//64)*64; f=lambda x:np.pad(x[...,::-1].astype(np.float32)/255,((0,h_-h),(0,w_-w),(0,0)),mode='edge').transpose(2,0,1)[None]
    r=_r[0].run(None,{'img0':f(X),'img1':f(Y),'timestep':np.array([t],np.float32)})[0][0].transpose(1,2,0)[:h,:w,::-1]; _z.clear(); _z[k,q]=(r.clip(0,1)*255+.5).astype(np.uint8); return _z[k,q]
OHNE=set()      # hier faehrt der Hintergrund schnell und ist schon von selbst verwischt
def slow_shutter(k,q,L,gr=.026):
    X=zwischen(k,q); a=int(q)
    if k in OHNE: return X
    v=fluss(roh(k,a),roh(k,a+1))*np.float32(L); h,w=X.shape[:2]; m=np.percentile(np.hypot(v[...,0],v[...,1]),97)
    if m<3: return X
    v=cv2.GaussianBlur(v,(0,0),4)*np.float32(min(1,w*gr/m)); y,x=np.mgrid[0:h,0:w].astype(np.float32); o=0; T=9
    for t in np.linspace(-.5,.5,T,dtype=np.float32): o=o+cv2.remap(X,x+v[...,0]*t,y+v[...,1]*t,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
    return np.clip(o/T,0,255).astype(np.uint8)
def remap(t,n):         # Time Remap: am Schnitt etwas schneller, in der Mitte ruhiger, insgesamt gleich lang
    x=np.linspace(0,1,201); v=.94+.40*np.exp(-x*n/4.5)+.34*np.exp(-(1-x)*n/4.5); c=np.cumsum(v); return float(np.interp(np.clip(t,0,1),x,(c-c[0])/(c[-1]-c[0])))
HALT={}
def raender(k):
    r=[0,0,0,0]; e=UE[k]; n_=UE.get(k+1,('n',0))
    if e[0] in R.K: r[{0:1,180:0,90:2,270:3}[e[1]]]=R.RAND
    if n_[0] in R.K: r[{0:0,180:1,90:3,270:2}[n_[1]]]=R.RAND
    return r
def bild(k,f,ext=(0,0,0,0),maske=None):
    a,b,_=S[k]; n=b-a; v=EIN[str(k)]['v']; f_=min(max(f,a),b+6); q=n*v*remap((f_-a)/n,n) if f_<=b else n*v+(f_-b)*v; q=min(q,len(EIN[str(k)]['L'])-1.01); g=n*v*(remap((f_-a+1)/n,n)-remap((f_-a)/n,n)) if f_<b else v
    rand=max(np.exp(-max(0,f_-a)/2.5),np.exp(-max(0,b-1-f_)/2.5)); I=slow_shutter(k,q,.45*g*rand) if maske is None else maske(zwischen(k,q),q); h,w=I.shape[:2]; cx,cy,z=A[k][:3]; l,r,o,u=raender(k); ch=min(h/z,w*H/W/z,h/(1+o+u),w*H/W/(1+l+r)); ch/=1+(1/HALT.get(k,1)-1)*min(1,q/max(1,len(EIN[str(k)]['L'])-1)); cw=ch*W/H      # HALT: faehrt die Kamera im Clip zurueck, bleibt die Person trotzdem gleich gross
    x0=np.clip(w*cx-cw/2,l*cw,max(l*cw,w-cw-r*cw)); y0=np.clip(h*cy-ch/2,o*ch,max(o*ch,h-ch-u*ch)); l,r,o,u=ext; g=W/cw
    M=np.float32([[g,0,-x0*g+l*W],[0,g,-y0*g+o*H]]); return np.clip(cv2.warpAffine(I,M,(W+round((l+r)*W),H+round((o+u)*H)),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)/255,0,1)
_p={}
def punkte(k):          # Schwarz- und Weisspunkt je Szene fest, damit nichts pumpt
    if k not in _p: L=np.concatenate([lum(cv2.resize(roh(k,q),(160,90),interpolation=cv2.INTER_AREA).astype(np.float32)/255).ravel() for q in np.linspace(0,len(EIN[str(k)]['L'])-1,4)]); lo,hi=np.percentile(L,[1.,99.6]); _p[k]=(min(lo,.12)*.8,max(hi,lo+.45))
    return _p[k]
TX=[0,.12,.35,.62,.86,1.]; TB,TR=[1.,.98,.95,.95,.96,.99],[1.,1.01,1.02,1.01,1.,1.]
def farbe(i,k):         # klarer, warmer Look: Haut bleibt natuerlich, Lichter behalten Zeichnung, dunkle Gesichter werden sanft aufgehellt
    lo,hi=punkte(k); g,s=A[k][3:]; j=np.clip((i-lo*.7)/(max(hi,.86)-lo*.7),0,None); l=lum(j); h_,w_=l.shape; b=cv2.resize(cv2.GaussianBlur(cv2.resize(l,(w_//8,h_//8),interpolation=cv2.INTER_AREA),(0,0),9),(w_,h_))
    j=j*np.clip((.34/(b+.06))**.34,.92,1.4)[...,None]; j=np.where(j>.72,.72+.28*(1-np.exp(-(j-.72)/.28)),j)**g; l=lum(j)[...,None]; j=np.clip(l+(j-l)*s*(.35+.65*sm(l,.02,.14)),0,1); j=mix(j,skurve(j).astype(np.float32),.20); l=lum(j)
    return np.clip(j*np.dstack([np.interp(l,TX,q) for q in(TB,[1]*6,TR)]).astype(np.float32),0,1)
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
    d=min((f-S[k][0] for k in GRUNGE),key=abs,default=-99); s=GD.get(d,0)
    if not s: return i
    n=cv2.resize(np.random.default_rng(900+f).uniform(-.30,.30,(540,810)).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
    g=GK[(np.clip(i+n*(.25+.75*np.clip(lum(i)[...,None]*3,0,1)),0,1)*1024).astype(int)]; return i*(1-s)+lum(g.astype(np.float32))[...,None]*s
_a={}
def zeichen(b):
    if b not in _a: a=cv2.imread(HERE+'/A2.png',0).astype(np.float32)/255; _a[b]=cv2.resize(a,(b,int(b*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA)
    return _a[b]
NAME=(fr(8.97),fr(9.93))      # rotes Zeichen nur in der Gesangspause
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
UNTEN=(1-.42*sm(np.arange(H,dtype=np.float32)/H,.74,.94))[:,None,None].astype(np.float32)      # unten etwas dunkler, damit der Text ueberall lesbar ist
KLICK={8:13.38}      # Kamera: das neue Bild blitzt 2 Bilder lang auf, eine Achtel vor dem Schlag, dann der Schnitt auf dem Schlag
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
    i=roh_frame(f)*UNTEN*float(np.interp(f,[fr(16.0),ENDE-1],[1,.0]))**1.0
    for k in RUCK: i=FLOW.ruck(i,f-S[k][0])
    return np.clip(name(text(grunge(np.clip(i,0,1),f),f),f),0,1)
WEICH={}      # je Szene weniger Schaerfe, z. B. {9:.25} bei Wellen oder Gittern, sonst flimmert es
def scharf(i,k): w=WEICH.get(k,1); u=i-cv2.GaussianBlur(i,(0,0),1.4); return np.clip(i+np.clip(.55*w*u,-.05,.05)+.10*w*(i-cv2.GaussianBlur(i,(0,0),14)),0,1)
def render(f): return (np.clip(film(frame(f).astype(np.float32),f,grain=.006,hal=.05,vig=.20),0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    os.makedirs(HERE+'/fr',exist_ok=True)
    for f in map(int,sys.argv[2:]): cv2.imwrite(f'{HERE}/fr/{f:04d}.png',render(f))
