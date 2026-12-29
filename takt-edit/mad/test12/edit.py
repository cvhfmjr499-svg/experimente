"""Nacht-Edit auf den Takt, 3:2 (1620x1080, 30 Bilder/s). Schnitte liegen auf dem Taktraster aus plan.py.
python3 edit.py a b  oder  python3 edit.py -l 1 2 3   -> fr/%04d.png"""
import cv2 as _c; _c.setNumThreads(1)
import sys,os,cv2,numpy as np
from fx import *
import uebergaenge as U, sauber as R
from plan import P,fr,MAD,M1,M2,EIN,takt,dauer
HERE=os.path.dirname(os.path.abspath(__file__)); N=448; ENDE=fr(29)
# je Szene (Startschlag): Ausschnitt Mitte x, y, Zoom, Helligkeit (Gamma), Saettigung
A={-1:(.5,.5,1.,.95,.8),0:(.5,.42,1.,1.0,.75),1.5:(.5,.5,1.,.95,.72),2:(.5,.5,1.,1.0,.75),3:(.45,.5,1.,1.0,.75),4:(.5,.55,1.,1.05,.75),5:(.5,.45,1.,.95,.8),M1:(.5,.5,1.,1.0,.8),11:(.5,.5,1.,.95,.65),13:(.47,.5,1.,.95,.65),14:(.45,.5,1.,1.1,.7),
15:(.45,.5,1.,1.0,.7),16:(.45,.5,1.,.95,.7),17.5:(.5,.45,1.,.9,.72),18:(.5,.5,1.,.85,.75),20:(.5,.5,1.,1.0,.75),20.5:(.55,.45,1.,.9,.72),21:(.45,.4,1.,.9,.72),22:(.5,.42,1.,.88,.8),M2:(.5,.45,1.,.92,.8),27:(.49,.42,1.28,.82,.8)}
# Uebergang an jedem Schnitt: Art, Laufrichtung (0 rechts, 90 hoch, 180 links, 270 runter). schlag = harter Schnitt mit hellem Moment, stange = die Stange im Bild schiebt die neue Szene herein
UE={-1:('n',0),0:('kamera',0),1.5:('wisch',180),2:('schlag',0),3:('flick',0),4:('kamera',0),5:('wisch',270),M1:('mad',0),11:('kamera',0),13:('wisch',270),14:('kamera',0),15:('flick',180),16:('dunkel',0),17.5:('flick',0),18:('schlag',0),20:('kamera',0),20.5:('schlag',0),21:('wisch',180),22:('stange',0),M2:('mad',0),27:('dunkel',0)}
ONE={0:.45,1.5:.12,2:.34,3:.12,4:.25,11:.3,14:.15,15:.25,18:.3,20:.25,20.5:.22}      # heller Moment auf dem Beat, der weich abklingt
SERIE=(-4,-3)      # Kamera: das neue Bild blitzt 2 Bilder lang auf, 2 Bilder altes Bild, dann der Schnitt auf dem Schlag
FOTO=[6]        # einzelnes Foto der naechsten Szene mitten in der Einstellung, 2 Bilder lang
PULS={12:.25,26:.22}      # harte Schlaege ohne Schnitt bekommen einen hellen Moment
SHAKE={4:.006,10:.006,12:.005,14:.004,16:.006,18:.006,20:.005,22:.004,26:.006,27:.004}      # kleine Shakes
START={0:.007,2:.007}
FLARE={-1:.4,0:.4,1.5:.4,2:.4,3:.4,4:.4,5:.4,M1:.4,15:.6,16:.5,17.5:.5,18:.6,20:.5,20.5:.5,21:.5,22:.5,M2:.6,27:.5}
TEMPO={fr(p[0]):takt(p)*p[4] for p in P}
S=[(fr(p[0]),fr(p[1]),(p[2],p[3]),0,min(dauer(p)*TEMPO[fr(p[0])],len(EIN[p[2]][str(p[3])])-1.01),p[0]) for p in P]      # Bildnummern zaehlen hier nur die echten Bilder der Szene
def welche(f): return next((k for k,s in enumerate(S) if s[0]<=f<s[1]),len(S)-1)
_j={}
def roh(n,q):
    L=EIN[n[0]][str(n[1])]; x=L[int(min(max(0,q),len(L)-1))]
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
KANTE=np.float32([[34,-20,-20],[35,8,10],[36,69,74],[37,108,112],[38,148,150],[39,182,187],[40,207,222],[41,238,255],[42,258,275],[43,283,300],[44,307,330],[45,325,352]])      # linke Kante der Stange (oben, unten) im 400 Punkte breiten Bild
def stange(neu,k,f):    # links von der Stange ist schon die neue Szene zu sehen
    d=f-S[k][0]; alt=szene(k-1,f); q=EIN['feuerwehr']['26'][0]+(f-S[k-1][0]); o,u=[float(np.interp(q,KANTE[:,0],KANTE[:,i])) for i in(1,2)]
    if q<34: return alt
    M=lambda I,_: cv2.cvtColor((np.clip(((np.mgrid[0:I.shape[0],0:I.shape[1]][1]/I.shape[1]*400)-(o+(u-o)*np.mgrid[0:I.shape[0],0:I.shape[1]][0]/I.shape[0])-2)/10,0,1)*255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
    m=bild(k-1,f,maske=M); s=int(max(0,d-2)**2*26)      # am Ende faehrt die Stange mit Schwung aus dem Bild
    if s: T=np.float32([[1,0,s],[0,1,0]]); alt=cv2.warpAffine(alt.astype(np.float32),T,(W,H),borderMode=cv2.BORDER_REPLICATE); m=cv2.warpAffine(m.astype(np.float32),T,(W,H)); n=int(2*max(0,d-2)*26*.5)|1; alt,m=cv2.blur(alt,(n,1)),cv2.blur(m,(n,1))
    return neu*(1-m)+alt*m
def bild(k,f,ext=(0,0,0,0),maske=None):
    a,b,c,q0,q1,j=S[k]; n=b-a; t=(f-a)/n; fest=j in(21,27); q=q0+(q1-q0)*(t if fest else remap(t,n)); v=(q1-q0)*(remap(t+1/n,n)-remap(t,n)) if f<b-1 and not fest else (q1-q0)/n
    
    m=[x for g in MAD if g[0]==a for x in g if x<=f]
    if m: v=TEMPO[a]; q=q0+(f-m[-1])*v      # bei jedem mad zurueck auf Anfang
    I=slow_shutter(c,q,.9*v) if maske is None else maske(zwischen(c,q),q); I=tuer(I,q,f-a) if j==27 else I; h,w=I.shape[:2]; cx,cy,z=A[j][:3]; l,r,o,u=raender(k); ch=min(h/z,w*H/W/z,h/(1+o+u),w*H/W/(1+l+r)); cw=ch*W/H
    x0=np.clip(w*cx-cw/2,l*cw,max(l*cw,w-cw-r*cw)); y0=np.clip(h*cy-ch/2,o*ch,max(o*ch,h-ch-u*ch)); l,r,o,u=ext; g=W/cw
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
def szene(k,f,ext=(0,0,0,0)): i=farbe(bild(k,f,ext),k); st=FLARE.get(S[k][5]); return leuchten(i,st) if st else i
def schwenk(k,f):       # k ist die neue Szene
    art,w=UE[S[k][5]]; m=R.RAND; e={0:((m,0,0,0),(0,m,0,0)),180:((0,m,0,0),(m,0,0,0)),90:((0,0,0,m),(0,0,m,0)),270:((0,0,m,0),(0,0,0,m))}[w]; return R.streifen(szene(k-1,f,e[0]),szene(k,f,e[1]),w,art,f-S[k][0])
_a={}
def zeichen(b):
    if b not in _a: a=cv2.imread(HERE+'/A2.png',0).astype(np.float32)/255; _a[b]=cv2.resize(a,(b,int(b*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA)
    return _a[b]
# gesungenes Wort: bei jedem "mad" kommt genau dann eins dazu (Hoehe in Pixeln, je Reihe), das neue ist kurz rot
from PIL import Image,ImageDraw,ImageFont
FO=ImageFont.truetype(HERE+'/Cabin.ttf',300)
try: FO.set_variation_by_axes([100,700])
except Exception: pass
GR=[[46,32],[32,40,60]]
def rohwort(h):
    im=Image.new('L',(1900,500),0); ImageDraw.Draw(im).text((60,60),'MAD',font=FO,fill=255,stroke_width=10,stroke_fill=255); a=np.array(im.crop(im.getbbox())); s=h/a.shape[0]; return cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA).astype(np.float32)/255
_t=[]
def worte():
    if not _t:
        y=H*.5-6
        for r_,G in enumerate(GR):
            B=[rohwort(h) for h in G]; x=W/2-(sum(b.shape[1] for b in B)+20*(len(B)-1))/2; y+=0 if r_==0 else max(G)+16
            for b in B: m=np.zeros((H,W),np.float32); X,Y=int(x),int(y-b.shape[0]); m[Y:Y+b.shape[0],X:X+b.shape[1]]=b; _t.append(m); x+=b.shape[1]+20
    return _t
def text(i,f,ende):
    g=next((g for g in MAD[::-1] if g[0]<=f<ende),None)
    if g is None: return i
    A_=[x for x in g if x<=f]; T=worte(); m=np.clip(sum(T[:len(A_)]),0,1); i=i*(1-np.clip(cv2.GaussianBlur(m,(0,0),16)*2.2,0,.6)[...,None])
    for n,x in enumerate(A_): c=np.float32([.10,.06,.90] if f-x<3 else [.86,.945,.975]); m=T[n][...,None]; i=i*(1-m)+m*c
    return i
NAME=[(11,13,.5,.5),(18,20,.5,.5)]    # rotes Zeichen auf der ersten und dritten grossen Snare, dazu am Ende auf Schwarz
def name(i,f):
    ende=f>=ENDE+3
    if ende: b,a,hell=200,f-ENDE-3,(0,1,5,14)
    else:
        n=next((n for n in NAME if fr(n[0])<=f<fr(n[1])),None)
        if n is None: return i
        a=f-fr(n[0]); b,hell=165,range(12)
    m=np.zeros((H,W),np.float32); z=zeichen(b); y,x=int(H*(.5 if ende else n[2]))-z.shape[0]//2,int(W*(.5 if ende else n[3]))-b//2; m[y:y+z.shape[0],x:x+b]=z
    if ende and a<9: Y,X=np.mgrid[0:H,0:W].astype(np.float32); m=m*sm((a+1)/9*1.25-((Y-y)/z.shape[0]*.72+(X-x)/b*.28),0,.16)
    s=np.clip(cv2.GaussianBlur(m,(0,0),22)*1.2,0,.45)[...,None]; g_=float(np.exp(-a/4)); c=np.float32([.06,.05,1.] if a in hell else [.15,.015,.80]) if ende else np.float32([.06,.05,1.])*g_+np.float32([.15,.015,.80])*(1-g_); o=i*(1-s)*(1-m[...,None])+m[...,None]*c
    return screen(o,cv2.GaussianBlur(m,(0,0),26)[...,None]*c*.45*(1 if ende else np.exp(-a/4))) if a in hell else o
def foto(f):            # welche Szene als Foto aufblitzt und welches Bild davon
    for k,s in enumerate(S):
        if UE[s[5]][0]=='kamera' and f-s[0] in SERIE: return k,s[0]+f-s[0]-SERIE[0]
    for x in FOTO:
        if 0<=f-fr(x)<2: return welche(f)+1,S[welche(f)+1][0]+4+f-fr(x)
def frame(f):
    x=foto(f)
    if x: return np.clip(szene(*x),0,1)
    if f>=ENDE: i=np.zeros((H,W,3),np.float32)
    else:
        k=welche(f); a,b,_,_,_,j=S[k]; d=f-a; c=f-b; e=UE[j]; n=UE[S[k+1][5]] if k+1<len(S) else ('n',0)
        i=schwenk(k,f) if e[0] in R.K and d<=R.BIS else schwenk(k+1,f) if n[0] in R.K and c>=R.VON else szene(k,f)
        if n[0]=='stange' and c>=-6: i=stange(szene(k+1,f),k+1,f)
        if e[0]=='stange' and d<=9: i=stange(i,k,f)
        if e[0]=='dunkel': i=R.dunkel(i,d)
        if j==27 and 0<=d-ZU[1]<6: z_=d-ZU[1]; Q=.007*np.exp(-z_/1.8); i=tf(i,1+Q,Q*26*np.sin(z_*2.3+1),Q*np.cos(z_*2.6),Q*1.3*np.sin(z_*2.9))
        for x in PULS:
            if 0<=f-fr(x)<8: i=R.licht(i,f-fr(x),PULS[x])
        if j==-1: i=R.dunkel(i,2*f+3)
        if j in ONE and d<8: i=R.licht(i,d,ONE[j])
        z=max((x for x in START if x<=f),default=None) if f<fr(3.5) else None
        if z is not None and f-z<7: d=f-z; w=z*1.3; Q=START[z]*np.exp(-d/2.3); i=tf(i,1+2.2*Q,Q*28*np.sin(d*2.3+w),Q*np.cos(d*2.6+w),Q*1.3*np.sin(d*2.9+w))
        m=next((x for g in MAD for x in g if 0<=f-x<6),None)
        if m is not None: d=f-m; Q=.006*np.exp(-d/1.8); i=tf(i,1+.012*np.exp(-d/2.2),Q*30*np.sin(d*2.3+m),Q*np.cos(d*2.6+m),Q*1.3*np.sin(d*2.9+m))      # jeder Neustart bekommt einen kleinen Ruck
        q=next((q for q in SHAKE if 0<=f-fr(q)<7),None)
        if q is not None: d=f-fr(q); w=q*1.7; Q=SHAKE[q]*np.exp(-d/2.1); i=tf(i,1+2.2*SHAKE[q]*np.exp(-d/3.),Q*28*np.sin(d*2.3+w),Q*np.cos(d*2.6+w),Q*1.3*np.sin(d*2.9+w))
        i=text(i,f,S[k][1] if e[0]=='mad' else 0)
    return np.clip(name(i,f),0,1)
def render(f): return (np.clip(film(frame(f).astype(np.float32),f,grain=.026 if f<ENDE else .012,hal=.20,vig=.24),0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    os.makedirs(HERE+'/fr',exist_ok=True)
    for f in(range(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)==3 and sys.argv[1]!='-l' else map(int,sys.argv[2:])): cv2.imwrite(f'{HERE}/fr/{f:04d}.png',render(f))
