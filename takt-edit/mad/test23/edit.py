"""Nacht-Edit auf den Takt, 3:2 (1620x1080, 30 Bilder/s). Schnitte liegen auf dem Taktraster aus plan.py.
python3 edit.py a b  oder  python3 edit.py -l 1 2 3   -> fr/%04d.png"""
import cv2 as _c; _c.setNumThreads(1)
import sys,os,cv2,numpy as np
from fx import *
import uebergaenge as U, sauber as R, flow as FLOW
from plan import P,fr,MAD,M1,M2,EIN,takt,dauer
HERE=os.path.dirname(os.path.abspath(__file__)); N=448; ENDE=fr(29)
# je Szene (Startschlag): Ausschnitt Mitte x, y, Zoom, Helligkeit (Gamma), Saettigung
A={-1:(.48,.49,1.025,.98,.62),0:(.48,.49,1.025,.98,.62),2:(.5,.42,1.,1.0,.75),3:(.46,.45,1.,.95,.85),4:(.5,.5,1.,1.0,.75),5:(.42,.45,1.,.88,.70),M1:(.5,.5,1.,1.0,.8),11:(.5,.5,1.,.95,.65),13:(.47,.5,1.,.95,.65),14:(.45,.5,1.,1.1,.7),14.5:(.5,.5,1.,.95,.72),
15:(.5,.5,1.,1.1,.7),15.5:(.5,.5,1.,1.0,.75),16:(.5,.45,1.,1.0,.72),18:(.5,.5,1.,.85,.75),20:(.55,.45,1.,.9,.72),21:(.45,.4,1.,.9,.72),22:(.5,.42,1.,.88,.8),M2:(.5,.45,1.,.92,.8),27:(.49,.42,1.28,.82,.8)}
# Uebergang an jedem Schnitt: Art, Laufrichtung (0 rechts, 90 hoch, 180 links, 270 runter). schlag = harter Schnitt mit hellem Moment, kopf = der Kopf bleibt stehen und der Ort wechselt, taxi / stange = ein Ding im Bild schiebt die neue Szene herein, licht = im Flur geht bei jedem mad ein Stueck Licht aus
UE={-1:('n',0),0:('grunge',0),2:('wisch',180),3:('grunge',0),4:('schlag',0),5:('auto',0),M1:('schlag',0),11:('kamera',0),13:('wisch',270),14:('grunge',0),14.5:('kopf',0),15:('kopf',0),15.5:('kopf',0),16:('flick',180),18:('taxi',180),20:('kamera',0),21:('invert',0),22:('stange',0),27:('dunkel',0)}
# Auge im Quellbild (Anteil von Breite, Hoehe), Wanderung je Bild, Vergroesserung: so sitzt der Kopf an allen vier Orten gleich gross an derselben Stelle
KOPF={14:(.371,.204,0,0,1.08),14.5:(.465,.212,-.0107,.0045,1.02),15:(.507,.404,.0008,.003,1.2),15.5:(.642,.393,.0024,.0028,1.85)}; AUGE=(.42,.204)
ONE={-1:.3,11:.3,14.5:.14,15:.14,20:.12}      # heller Moment auf dem Beat, der weich abklingt
SERIE=(-4,-3)      # Kamera: das neue Bild blitzt 2 Bilder lang auf, 2 Bilder altes Bild, dann der Schnitt auf dem Schlag
FOTO=[]        # einzelnes Foto der naechsten Szene mitten in der Einstellung, 2 Bilder lang
PULS={12:.25}      # harte Schlaege ohne Schnitt bekommen einen hellen Moment
SHAKE={2:.004,4:.003,6:.006,10:.006,12:.005,14:.004,16:.005,18:.006,20:.005,22:.004,26:.006,27:.004}      # kleine Shakes
START={-1:.006,0:.007,3:.007}
GRUNGE=[0,3,14]      # Schnitte mit Grunge-Uebergang
RUCK=[]      # das Bild wackelt immer staerker, dann rastet die neue Szene auf dem Schlag ein
PERSON={2:(1,1,1,1,1,.7,.45,.2),16:(1,1,1,1,.8,.55,.3),20:(1,1,1,.75,.5,.25)}      # am Anfang der Szene behaelt nur die Person Farbe: Staerke je Bild ab dem Schnitt
FLARE={-1:.4,0:.4,2:.3,3:.4,4:.4,5:.4,M1:.4,14.5:.4,15:.6,15.5:.4,16:.4,18:.6,20:.5,21:.5,22:.5,M2:.6,27:.5}
TEMPO={fr(p[0]):takt(p)*p[4] for p in P}
S=[(fr(p[0]),fr(p[1]),(p[2],p[3]),0,min(dauer(p)*TEMPO[fr(p[0])],len(EIN[p[2]][str(p[3])])-1.01),p[0]) for p in P]      # Bildnummern zaehlen hier nur die echten Bilder der Szene
def welche(f): return next((k for k,s in enumerate(S) if s[0]<=f<s[1]),len(S)-1)
_j={}
def roh(n,q,direkt=None):
    L=EIN[n[0]][str(n[1])]; x=L[int(min(max(0,q),len(L)-1))] if direkt is None else direkt
    if (n,x) not in _j:
        i=next((i for i in(cv2.imread(f'{HERE}/q/{n[0]}/{x+e:04d}.jpg') for e in(0,-1,-2,-3,1,2)) if i is not None),None)
        if len(_j)>10: _j.pop(next(iter(_j)))
        _j[n,x]=i
    return _j[n,x]
FL=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def fluss(A_,B_):
    h,w=A_.shape[:2]; g=[cv2.cvtColor(cv2.resize(x,(w//4,h//4),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for x in(A_,B_)]; return cv2.resize(cv2.GaussianBlur(FL.calc(g[0],g[1],None),(0,0),1.5),(w,h))*4
def zwischen(n,q):      # Bild an einer Kommastelle, entlang der gemessenen Bewegung gerechnet
    a=int(q); t=q-a; X=roh(n,a)
    if t<.12: return X
    Y=roh(n,a+1)
    if t>.88: return Y
    h,w=X.shape[:2]; v,r=fluss(X,Y),fluss(Y,X); y,x=np.mgrid[0:h,0:w].astype(np.float32); m=lambda I,u,s:cv2.remap(I,x-u[...,0]*np.float32(s),y-u[...,1]*np.float32(s),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if n[0]=='laufen-anzug': return m(X,v,t) if t<.5 else m(Y,r,1-t)      # schnelle Bewegung: nur ein Bild, sonst entstehen Doppelkanten
    return cv2.addWeighted(m(X,v,t),1-t,m(Y,r,1-t),t,0)
def slow_shutter(n,q,L,gr=.03):
    X=zwischen(n,q); a=int(q); v=fluss(roh(n,a),roh(n,a+1))*np.float32(L); h,w=X.shape[:2]; m=np.percentile(np.hypot(v[...,0],v[...,1]),97)
    if m<3: return X
    v=cv2.GaussianBlur(v,(0,0),4)*np.float32(min(1,w*gr/m)); y,x=np.mgrid[0:h,0:w].astype(np.float32); o=0; T=9
    for t in np.linspace(-.5,.5,T,dtype=np.float32): o=o+cv2.remap(X,x+v[...,0]*t,y+v[...,1]*t,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
    return np.clip(o/T,0,255).astype(np.uint8)
def remap(t,n):         # Time Remap: am Schnitt etwas schneller, in der Mitte ruhiger, insgesamt Echtzeit
    x=np.linspace(0,1,201); v=.66+1.05*np.exp(-x*n/3)+.95*np.exp(-(1-x)*n/3); c=np.cumsum(v); return float(np.interp(np.clip(t,0,1),x,(c-c[0])/(c[-1]-c[0])))
def raender(k):         # auf welcher Seite die Szene echtes Bild fuer den Schwenk braucht: links, rechts, oben, unten
    r=[0,0,0,0]; e=UE[S[k][5]]; n_=UE[S[k+1][5]] if k+1<len(S) else ('n',0)
    if e[0] in R.K: r[{0:1,180:0,90:2,270:3}[e[1]]]=R.RAND
    if n_[0] in R.K: r[{0:0,180:1,90:3,270:2}[n_[1]]]=R.RAND
    return r
def tuer(I,q,d):        # die Aufzugtueren schliessen sich ganz: beide Haelften wachsen bis zur Mitte, die Kanten bleiben scharf
    s=float(np.clip((d-ZU[0])/(ZU[1]-ZU[0]),0,1)); s=s*s*(3-2*s)*.35+s**2.2*.65
    if s<=0: return I
    h,w=I.shape[:2]; y,x=np.mgrid[0:h,0:w].astype(np.float32); L=EIN['morgenroutine']['598']; z=min(q,len(L)-1); n=L[int(z)]+(z%1)-608; t=(y-60)/1060; t0=np.sqrt(np.clip(t,0,1))
    a=446-26*t0; g=660+3.38*n-9*t0; G=1021-3.85*n+14*t; b=1221+46*t; c=np.float32(840); K=34
    def halb(X,A,E):    # X: Abstand vom aeusseren Rand der Tuer, A: Breite jetzt, E: Breite danach
        return np.where(X>E-K,X-(E-A),X*(A-K)/np.maximum(E-K,1))
    e=g+(c-g)*s; m=x.copy(); l=(x>=a)&(x<=e); m[l]=(a+halb(x-a,g-a,e-a))[l]; e2=G-(G-c)*s; l=(x<=b)&(x>=e2); m[l]=(b-halb(b-x,b-G,b-e2))[l]
    return cv2.remap(I,m.astype(np.float32),y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
ZU=(13,22)
# Schlag 4 und 5: das Auto rast auf die Kamera zu, fuellt auf dem Schlag das Bild und zieht rechts hinaus, ueber der Dachkante ist schon die neue Szene
AQ=[414,415,416,417,418,421,422,423,424,426,427,428,430,432,434,437,440,442,442,442]; AS={17:120,18:560,19:1150}      # Quellbild je Bild, Schub nach rechts
DACH={430:[(-20,64),(0,62),(220,45),(320,25),(430,17),(560,25),(680,45),(820,97)],432:[(-20,102),(0,98),(258,81),(340,68),(502,54),(687,70),(820,102)],434:[(-20,166),(0,163),(65,172),(440,116),(624,95),(820,106)],
437:[(-20,254),(0,250),(87,235),(467,172),(586,150),(716,140),(820,146)],440:[(-20,310),(0,304),(87,287),(467,204),(608,179),(738,174),(820,186)],442:[(33,320),(92,300),(228,274),(434,224),(542,206),(651,200),(820,212)]}
def auto_roh(q): return roh(('sportwagen-tag',414),0,int(q))
def dachmaske(q):
    m=np.zeros((450,800),np.uint8); p=DACH[int(q)]; cv2.fillPoly(m,[np.int32(p+[(820,470),(10 if q==442 else -20,470)]+([(20,428),(38,385),(28,350)] if q==442 else []))],255); return cv2.blur(m,(9,5))
def auto(f):
    f0=fr(4); d=f-f0; q=AQ[d]; k=next(k for k,s in enumerate(S) if s[5]==4)
    if q<430: return szene(k,f)
    neu=szene(k+1,f); alt=szene(k,f); m=bild(k,f,maske=lambda I,_:cv2.cvtColor(cv2.resize(dachmaske(q),(I.shape[1],I.shape[0]),interpolation=cv2.INTER_CUBIC),cv2.COLOR_GRAY2BGR)); u=AS.get(d,0)
    if u: T=np.float32([[1,0,u],[0,1,0]]); b=int(u-AS.get(d-1,0))//2|1; alt=cv2.warpAffine((alt*m).astype(np.float32),T,(W,H)); m=cv2.warpAffine(m.astype(np.float32),T,(W,H)); alt,m=cv2.blur(alt,(b,1)),cv2.blur(m,(b,1)); return np.clip(neu*(1-m)+alt,0,1)
    return neu*(1-m)+alt*m
# Grunge-Uebergang nach dem Tutorial: 6 Bilder um den Schnitt, Korn 30 Prozent ohne Farbe, steile Kurve, Schwarz-Weiss, Deckkraft 0 - 100 - 0
GX,GY=[0,.15,.251,.368,.40,.469,.52,.626,.69,1.],[0,.056,.16,.506,.673,.857,.876,.837,.825,1.]
from scipy.interpolate import PchipInterpolator as _PI
GK=_PI(GX,GY)(np.linspace(0,1,1025)).astype(np.float32); GD={-3:.2,-2:.5,-1:.88,0:1.,1:.72,2:.42,3:.16}
def grunge(i,f):
    d=min((f-fr(x) for x in GRUNGE),key=abs); s=GD.get(d,0)
    if not s: return i
    n=np.random.default_rng(900+f).uniform(-.30,.30,(H*2//3,W*2//3)).astype(np.float32); n=cv2.resize(n,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
    g=GK[(np.clip(i+n*KORN*(.25+.75*np.clip(lum(i)[...,None]*3,0,1)),0,1)*1024).astype(int)]; return i*(1-s)+lum(g.astype(np.float32))[...,None]*s
KORN=1.
# Taxi: faehrt durchs Bild, davor ist Tag, dahinter ist Nacht. Vorderkante je Quellbild (600 x 450 Punkte), das Heck ist die gespiegelte Front
TF=245-7
def TQ(f):      # Quellbild ab 112: Laeufer in Echtzeit, Taxi Bild fuer Bild, danach das Heck rueckwaerts
    d=f-(TF+1)
    return float(max(0,17+d)) if d<1 else float(17+d) if d<=8 else float(22-(d-9))
TX_={17:[(600,0),(600,450)],18:[(600,172),(540,190),(490,212),(468,260),(455,310),(458,380),(470,450)],19:[(600,86),(540,113),(470,148),(400,180),(355,215),(330,250),(300,300),(305,360),(320,410),(335,450)],20:[(600,65),(500,85),(420,105),(350,130),(290,160),(230,190),(185,235),(150,290),(140,325),(160,350),(165,400),(175,450)],
21:[(600,30),(520,50),(400,80),(280,95),(210,120),(150,160),(100,200),(50,245),(10,290),(-5,320),(5,350),(25,380),(30,450)],22:[(600,-20),(510,-5),(470,33),(380,58),(250,75),(150,95),(80,115),(20,140),(-20,160),(-20,470)],23:[(600,-20),(335,-10),(290,33),(200,62),(80,88),(-20,110),(-20,470)],24:[(600,-20),(200,-10),(130,42),(60,62),(-20,85),(-20,470)],25:[(600,-20),(-20,-20),(-20,470)]}
def taximaske(q,sp):
    n=int(round(q)); m=np.zeros((450,600),np.uint8)
    if n>=18: cv2.fillPoly(m,[np.int32(TX_[n]+[(620,470),(620,TX_[n][0][1])])],255)
    m=cv2.blur(cv2.GaussianBlur(m,(0,0),1.5),(15,3)); return cv2.flip(m,1) if sp else m
KT=0
def taxi(f):
    d=f-S[KT+1][0]; sp=TQ(f)<25 and d>2; q=TQ(f); alt=szene(KT,f,spiegel=sp); M=lambda I,_:cv2.cvtColor(cv2.resize(taximaske(q,sp),(I.shape[1],I.shape[0]),interpolation=cv2.INTER_CUBIC),cv2.COLOR_GRAY2BGR)
    m=bild(KT,f,maske=M); hin=szene(KT,f) if d<0 else name(szene(KT+1,f),f)
    if d>0: alt=alt*(1-.05*min(d,6)); alt,m=cv2.blur(alt.astype(np.float32),(41,1)),cv2.blur(m,(25,1))
    return hin*(1-m)+alt*m
KANTE=np.float32([[34,-20,-20],[35,8,10],[36,69,74],[37,108,112],[38,148,150],[39,182,187],[40,207,222],[41,238,255],[42,258,275],[43,283,300],[44,307,330],[45,325,352]])      # linke Kante der Stange (oben, unten) im 400 Punkte breiten Bild
def stange(neu,k,f):    # links von der Stange ist schon die neue Szene zu sehen
    d=f-S[k][0]; alt=szene(k-1,f); q=EIN['feuerwehr']['26'][0]+(f-S[k-1][0]); o,u=[float(np.interp(q,KANTE[:,0],KANTE[:,i])) for i in(1,2)]
    if q<34: return alt
    M=lambda I,_: cv2.cvtColor((np.clip(((np.mgrid[0:I.shape[0],0:I.shape[1]][1]/I.shape[1]*400)-(o+(u-o)*np.mgrid[0:I.shape[0],0:I.shape[1]][0]/I.shape[0])-2)/10,0,1)*255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
    m=bild(k-1,f,maske=M); s=int(max(0,d-2)**2*26)      # am Ende faehrt die Stange mit Schwung aus dem Bild
    if s: T=np.float32([[1,0,s],[0,1,0]]); alt=cv2.warpAffine(alt.astype(np.float32),T,(W,H),borderMode=cv2.BORDER_REPLICATE); m=cv2.warpAffine(m.astype(np.float32),T,(W,H)); n=int(2*max(0,d-2)*26*.5)|1; alt,m=cv2.blur(alt,(n,1)),cv2.blur(m,(n,1))
    return neu*(1-m)+alt*m
def stottern(k,f):      # wie im Beispiel des Nutzers: auf jedem mad springt der Clip zurueck, kurz vor, wieder zurueck (je 2 Bilder) und laeuft dann weiter
    a=S[k][0]; v=TEMPO[a]; m=[x for x in MAD[S[k][5]==M2] if x<=f]
    if not m: return max(0,(f-a)*v),v
    d=f-m[-1]; B,C=(1,10) if S[k][5]==M2 else (1,5.5); return ((B,B,C,C,B,B)[d],0) if d<6 else (B+(d-5)*v*1.4,v*1.4)      # B = hier haengt der Clip, C = so weit springt er vor
def bild(k,f,ext=(0,0,0,0),maske=None,spiegel=False):
    a,b,c,q0,q1,j=S[k]; n=b-a; t=(f-a)/n; fest=j in(-1,0,3,16,21,27) or j in KOPF; q=q0+(q1-q0)*(t if fest else remap(t,n)); v=(q1-q0)*(remap(t+1/n,n)-remap(t,n)) if f<b-1 and not fest else (q1-q0)/n
    
    if j in(M1,M2): q,v=stottern(k,f)
    if j==4: q=AQ[min(max(f-a,0),len(AQ)-1)]; v=0
    if j==16: q=TQ(f); v=.8 if q<17 else 0
    I=(cv2.flip(roh(c,q),1) if spiegel else roh(c,q)) if j==16 and q>=17 and maske is None else auto_roh(q) if j==4 and maske is None else slow_shutter(c,q,.9*v) if maske is None else maske(zwischen(c,q),q); I=tuer(I,q,f-a) if j==27 else I; h,w=I.shape[:2]; cx,cy,z=A[j][:3]; l,r,o,u=raender(k); ch=min(h/z,w*H/W/z,h/(1+o+u),w*H/W/(1+l+r)) if j not in KOPF else min(h,w*H/W)/KOPF[j][4]; cw=ch*W/H
    x0=np.clip(w*cx-cw/2,l*cw,max(l*cw,w-cw-r*cw)); y0=np.clip(h*cy-ch/2,o*ch,max(o*ch,h-ch-u*ch))
    if j in KOPF: K_=KOPF[j]; x0=np.clip(w*(K_[0]+K_[2]*q)-AUGE[0]*cw,0,w-cw); y0=np.clip(h*(K_[1]+K_[3]*q)-AUGE[1]*ch,0,h-ch)
    l,r,o,u=ext; g=W/cw
    M=np.float32([[g,0,-x0*g+l*W],[0,g,-y0*g+o*H]]); return np.clip(cv2.warpAffine(I,M,(W+round((l+r)*W),H+round((o+u)*H)),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)/255,0,1)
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
    b_,w_=i.shape[:2]; h=cv2.resize(i,(w_//6,b_//6),interpolation=cv2.INTER_AREA).astype(np.float32); h=h*sm(lum(h),.68,.95)[...,None]; g=.55*cv2.GaussianBlur(h,(0,0),5)+.75*cv2.GaussianBlur(h,(0,0),16); return np.clip(screen(i,np.clip(cv2.resize(g,(w_,b_),interpolation=cv2.INTER_CUBIC)*np.float32([.55,.82,1.])*.6*st,0,1)),0,1)
_o=[]
def matte(I,_):         # Person freistellen (MODNet), nur die groesste Flaeche zaehlt
    if not _o: import onnxruntime as o; p=o.SessionOptions(); p.intra_op_num_threads=1; _o.append(o.InferenceSession(HERE+'/../matte/modnet.onnx',p,providers=['CPUExecutionProvider']))
    s=_o[0]; h,w=I.shape[:2]; W_=int(round(512*w/h/32))*32; j=cv2.resize((I/255.)**.6,(W_,512))[...,::-1].astype(np.float32)*2-1; m=s.run(None,{s.get_inputs()[0].name:j.transpose(2,0,1)[None]})[0][0,0]
    n,l,t,_=cv2.connectedComponentsWithStats((m>.3).astype(np.uint8)); b=cv2.dilate((l==1+int(np.argmax(t[1:,4]))).astype(np.uint8),np.ones((9,9),np.uint8)) if n>1 else 1; return cv2.cvtColor((cv2.resize(m*b,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1)*255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
def szene(k,f,ext=(0,0,0,0),**x):
    i=farbe(bild(k,f,ext,**x),k); j=S[k][5]; st=FLARE.get(j); i=leuchten(i,st) if st else i
    if j in PERSON and 'maske' not in x and f-S[k][0]<len(PERSON[j]): i=FLOW.person(i,bild(k,f,ext,maske=matte)[...,0],PERSON[j][max(0,f-S[k][0])],.92 if j==2 else .62)
    return i
def schwenk(k,f):       # k ist die neue Szene
    art,w=UE[S[k][5]]; m=R.RAND; e={0:((m,0,0,0),(0,m,0,0)),180:((0,m,0,0),(m,0,0,0)),90:((0,0,0,m),(0,0,m,0)),270:((0,0,m,0),(0,0,0,m))}[w]; return R.streifen(szene(k-1,f,e[0]),szene(k,f,e[1]),w,art,f-S[k][0])
_a={}
def zeichen(b):
    if b not in _a: a=cv2.imread(HERE+'/A2.png',0).astype(np.float32)/255; _a[b]=cv2.resize(a,(b,int(b*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA)
    return _a[b]
# Im Flur geht bei jedem "mad" ein Stueck Licht aus, von hinten nach vorn (Tiefe aus flur.npz). Der Mann (mann.npz) bleibt im Licht und ist heller als im Original
AUS=[(-1,1.),(.05,.42),(.27,.36),(.40,.31),(.55,.30)]      # ab welcher Tiefe es noch hell ist, Resthelligkeit dahinter
_f=[]
def lichtaus(i,k,f):
    g=[x for x in MAD[1] if x<=f] or [-99]; n=len(g)-1
    if not _f: _f.extend([np.load(HERE+'/flur.npz')['t'],np.load(HERE+'/mann.npz')['m']])
    T_,M_=_f; q=min(stottern(k,f)[0],len(T_)-1.01); a_=int(q); w=q-a_; nach=lambda x:bild(k,f,maske=lambda I,_:cv2.cvtColor((cv2.resize(x,(I.shape[1],I.shape[0]))*255).astype(np.uint8),cv2.COLOR_GRAY2BGR))[...,:1]
    p=(M_[a_]*(1-w)+M_[a_+1]*w).astype(np.float32)/255; t=T_[a_].astype(np.float32)*(1-w)+T_[a_+1].astype(np.float32)*w
    v=1-cv2.dilate(cv2.resize(p,t.shape[::-1]),np.ones((25,25),np.uint8)); t=cv2.GaussianBlur(t*v,(0,0),22)/(cv2.GaussianBlur(v,(0,0),22)+1e-4)*(1-v)+t*v      # hinter dem Mann den Flur weiterrechnen, damit kein dunkler Rand bleibt
    P=nach(cv2.GaussianBlur(cv2.erode(p,cv2.getStructuringElement(2,(9,9))),(0,0),1.6)); t=nach(np.clip(cv2.GaussianBlur(t,(0,0),5),0,1)); s_,r_=AUS[n]; d=f-g[-1]; r_=r_+(1-r_)*(0 if d>0 else .35); m=np.clip((t-s_)/.42,0,1); m=m*m*(3-2*m); h=i*(r_+(1-r_)*m)
    l=lum(i)[...,None]; l=cv2.GaussianBlur(l,(0,0),1.2)[...,None]; e=1+(.68*sm(l,.05,.13)+.55*sm(l,.012,.04))*(1-sm(l,.30,.62)); y=i*e; y=lum(y)[...,None]*.14+y*.86; return np.clip(h*(1-P)+y*P,0,1)
NAME=[(11,13,.5,.5),(18,20,.5,.5)]    # rotes Zeichen auf der ersten und dritten grossen Snare, dazu am Ende auf Schwarz
def name(i,f):
    ende=f>=ENDE+3
    if ende: b,a,hell=200,f-ENDE-3,(0,1,5,14)
    else:
        n=next((n for n in NAME if fr(n[0])<=f<fr(n[1])),None)
        if n is None: return i
        a=f-fr(n[0]); b,hell=165,range(12)
    m=np.zeros((H,W),np.float32); z=zeichen(b)
    y,x=int(H*(.5 if ende else n[2]))-z.shape[0]//2,int(W*(.5 if ende else n[3]))-b//2; m[y:y+z.shape[0],x:x+b]=z
    if ende and a<9: Y,X=np.mgrid[0:H,0:W].astype(np.float32); m=m*sm((a+1)/9*1.25-((Y-y)/z.shape[0]*.72+(X-x)/b*.28),0,.16)
    vor=1.
    if fr(18)<=f<fr(20):      # der Laeufer laeuft vor dem Zeichen
        l=cv2.resize(np.load(f'{HERE}/lauf/{f}.npy').astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); vor=1-cv2.GaussianBlur(np.clip((l-.47)/.08,0,1),(0,0),1.5); m=m*vor
    s=(np.clip(cv2.GaussianBlur(m,(0,0),22)*1.2,0,.45)*vor)[...,None]; g_=float(np.exp(-a/4)); c=np.float32([.06,.05,1.] if a in hell else [.15,.015,.80]) if ende else np.float32([.06,.05,1.])*g_+np.float32([.15,.015,.80])*(1-g_); o=i*(1-s)*(1-m[...,None])+m[...,None]*c
    return screen(o,cv2.GaussianBlur(m,(0,0),26)[...,None]*c*.45*(1 if ende else np.exp(-a/4))) if a in hell else o
KT=next(k for k,s in enumerate(S) if s[5]==16); TAXI_=(fr(18)-8,fr(18)+7)
def foto(f):            # welche Szene als Foto aufblitzt und welches Bild davon
    for k,s in enumerate(S):
        if UE[s[5]][0]=='kamera' and f-s[0] in SERIE: return k,s[0]+f-s[0]-SERIE[0]
    for x in FOTO:
        if 0<=f-fr(x)<2: return welche(f)+1,S[welche(f)+1][0]+4+f-fr(x)
def frame(f):
    x=foto(f)
    if x: return np.clip(szene(*x)*(.72 if S[x[0]][5]==4 else 1),0,1)
    if f>=ENDE: i=np.zeros((H,W,3),np.float32)
    else:
        k=welche(f); a,b,_,_,_,j=S[k]; d=f-a; c=f-b; e=UE[j]; n=UE[S[k+1][5]] if k+1<len(S) else ('n',0)
        i=schwenk(k,f) if e[0] in R.K and d<=R.BIS else schwenk(k+1,f) if n[0] in R.K and c>=R.VON else szene(k,f)
        if j==M2: i=lichtaus(i,k,f)
        if n[0]=='stange' and c>=-6: i=stange(lichtaus(szene(k+1,f),k+1,f),k+1,f)
        if e[0]=='stange' and d<=9: i=stange(i,k,f)
        if n[0]=='taxi' and c>=-8 or e[0]=='taxi' and d<=7: i=taxi(f)
        if fr(4)<=f<fr(4)+len(AQ): i=auto(f)
        if j==3 and f>=fr(3)+6: w=f*1.; Q=.0011+.0022*(f-fr(3))/13; i=tf(i,1+2.2*.0035,Q*14*np.sin(w*2.3),Q*np.cos(w*2.6),Q*1.3*np.sin(w*2.9))      # der Motor laeuft an, das Bild zittert mit
        if e[0]=='dunkel': i=R.dunkel(i,d)
        if j==27 and 0<=d-ZU[1]<6: z_=d-ZU[1]; Q=.007*np.exp(-z_/1.8); i=tf(i,1+Q,Q*26*np.sin(z_*2.3+1),Q*np.cos(z_*2.6),Q*1.3*np.sin(z_*2.9))
        for x in PULS:
            if 0<=f-fr(x)<8: i=R.licht(i,f-fr(x),PULS[x])
        if j in ONE and d<8: i=R.licht(i,d,ONE[j])
        z=max((x for x in START if x<=f),default=None) if f<fr(3.5) else None
        if z is not None and f-z<7: d=f-z; w=z*1.3; Q=START[z]*np.exp(-d/2.3); i=tf(i,1+2.2*Q,Q*28*np.sin(d*2.3+w),Q*np.cos(d*2.6+w),Q*1.3*np.sin(d*2.9+w))
        m=next((x for g in MAD for x in g if 0<=f-x<6 and x not in map(fr,RUCK)),None)
        if m is not None: d=f-m; Q=.006*np.exp(-d/1.8); i=tf(i,1+.012*np.exp(-d/2.2),Q*30*np.sin(d*2.3+m),Q*np.cos(d*2.6+m),Q*1.3*np.sin(d*2.9+m))      # jeder Neustart bekommt einen kleinen Ruck
        q=next((q for q in SHAKE if 0<=f-fr(q)<7),None)
        if q is not None: d=f-fr(q); w=q*1.7; Q=SHAKE[q]*np.exp(-d/2.1); i=tf(i,1+2.2*SHAKE[q]*np.exp(-d/3.),Q*28*np.sin(d*2.3+w),Q*np.cos(d*2.6+w),Q*1.3*np.sin(d*2.9+w))
    if f<ENDE:
        for x in RUCK: i=FLOW.ruck(i,f-fr(x))
        for x in (x for x in UE if UE[x][0]=='invert'): i=FLOW.invert(i,f-fr(x))
    i=grunge(i,f)
    return np.clip(i if TAXI_[0]<=f<=TAXI_[1] else name(i,f),0,1)
def render(f): return (np.clip(film(frame(f).astype(np.float32),f,grain=.026 if f<ENDE else .012,hal=.20,vig=.24),0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    os.makedirs(HERE+'/fr',exist_ok=True)
    for f in(range(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)==3 and sys.argv[1]!='-l' else map(int,sys.argv[2:])): cv2.imwrite(f'{HERE}/fr/{f:04d}.png',render(f))
