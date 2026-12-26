"""Cool like the ocean: Mode-Edit im Format 3:2 auf dem 146-BPM-Beat.  python3 edit.py a b  -> Bilder a..b-1 in fr/"""
import cv2 as _c; _c.setNumThreads(2)
import sys,cv2,numpy as np,os
from fx import *
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); FPS=30; N=576; T0,DT=.12,.2048
fr=lambda k:int((T0+DT*k)*FPS+.1)       # Rasterpunkt -> Bild
BASS={3:.5}
HITS={fr(k):v for k,v in BASS.items()}
# Szene: (von,bis, Clip, Quellbild von, bis, Zoom von, bis, Mitte x (oder von,bis), y, Farbe, Tempo-Kurve)
S=[(-1, 3, 'HAND', 134, 156.0, 1.06, 1.06, 0.42, 0.52, 'film', 1),
(3, 6, 'NOIR', 27, 45.0, 1.17, 1.17, 0.5, 0.62, 'sw', 1),
(6, 10, 'NOIR', 99, 124.0, 1.07, 1.07, 0.43, 0.42, 'sw', 1),
(10, 14, 'FAEHRE', 44, 64.0, 1.2, 1.2, 0.46, 0.45, 'natur', 1),
(14, 16, 'HEMD', 8, 19.0, 1.08, 1.08, 0.5, 0.45, 'natur', 1),
(16, 19, 'WEL', 300, 336.0, 1.35, 1.35, 0.5, 0.8, 'meer', 1),
(19, 22, 'DECK', 108, 123.0, 1.4, 1.4, 0.5, 0.66, 'natur', 1),
(22, 26, 'CABRIO', 285, 310.0, 1.0, 1.0, 0.56, 0.45, 'film', 1),
(26, 29, 'MANTEL', 12, 30.0, 1.08, 1.08, 0.5, 0.52, 'kalt', 1),
(29, 32, 'ZEBRA', 108, 127.0, 1.08, 1.08, 0.52, 0.5, 'film', 1),
(32, 34, 'ANZUG', 298, 310.0, 1.12, 1.12, 0.6, 0.45, 'natur', 1),
(34, 36, 'ANZUG', 222, 234.0, 1.0, 1.0, 0.5, 0.5, 'natur', 1),
(36, 38, 'ANZUG', 136, 149.0, 1.0, 1.0, 0.5, 0.5, 'natur', 1),
(38, 42, 'MAT', 110, 129.2, 1.15, 1.15, 0.37, 0.62, 'glut', 1),
(42, 44, 'MAT', 138, 151.0, 1.14, 1.14, 0.39, 0.42, 'glut', 1),
(44, 48, 'LIEGE', 88, 108.0, 1.1, 1.1, 0.52, 0.5, 'natur', 1),
(48, 50, 'WEIN', 24, 36.0, 1.13, 1.13, 0.52, 0.55, 'gold', 1),
(50, 53, 'ABEND', 26, 42.0, 1.12, 1.12, 0.46, 0.45, 'natur', 1),
(53, 56, 'VILLA', 159, 173.4, 1.09, 1.09, 0.5, 0.62, 'gold', 1),
(56, 60, 'GARTEN', 222, 247.0, 1.0, 1.0, 0.56, 0.5, 'gold', 1),
(60, 65, 'GASSE', 40, 71.0, 1.1, 1.1, 0.44, 0.62, 'gold', 1),
(65, 67, 'ANZUG', 76, 88.0, 1.06, 1.06, 0.5, 0.45, 'natur', 1),
(67, 70, 'ANZUG', 175, 193.0, 1.0, 1.0, 0.5, 0.5, 'natur', 1),
(70, 72, 'PAAR', 286, 299.0, 1.03, 1.03, 0.5, 0.42, 'gold', 1),
(72, 74, 'PRAG', 200, 212.0, 1.22, 1.22, 0.6, 0.62, 'film', 1),
(74, 77, 'GARTEN', 290, 308.0, 1.06, 1.06, 0.43, 0.5, 'sw', 1),
(77, 80, 'ANZUG', 260, 279.0, 1.0, 1.0, 0.0, 0.5, 'natur', 1),
(80, 83, 'NOIR', 520, 538.0, 1.12, 1.12, 0.4, 0.62, 'sw', 1),
(83, 86, 'ANZUG', 388, 410.04, 1.05, 1.05, 0.49, 0.5, 'swrot', 1),
(86, 99, 'RAU', 165, 280, 1.05, 1.12, 0.55, 0.5, 'rauch', 1.0)]
_1=lambda v:v if np.isscalar(v) else sum(v)/len(v)
S=[(*r[:5],_1(r[5:7]),_1(r[5:7]),_1(r[7]),_1(r[8]),'natur',r[10]) for r in S]      # kein Zoom: das Bild steht fest, nur der Clip selbst bewegt sich
S=[(max(0,fr(a)) if a>=0 else 0,min(N,fr(b)),*r) for a,b,*r in S]; NS=len(S)
# Extrabilder: blitzen nur kurz auf (Anfang, Wischer, Filmrolle)
E=[('ROSEN',200,.5,'swrot'),('BUCH',60,.5,'film'),('PLATTEN',100,.42,'film'),('RAD',100,.55,'film'),('TIRAMISU',90,.5,'gold'),('TASCHE',206,.55,'kalt'),('KOPF',60,.5,'film'),('VALENCIA',540,.5,'gold'),('GASSE_',400,.5,'kalt'),('BERG',60,.55,'kalt'),('SONNE',12,.4,'gold'),('PALME',192,.5,'film'),('PAAR2',229,.5,'film'),('BLICK',250,.4,'film'),('UHREN',150,.5,'film'),('GLITZER',22,.5,'natur'),('KAFFEE',50,.5,'natur'),('TELEFON',40,.45,'natur'),('SEGEL',40,.5,'natur'),('NOTIZ',60,.5,'natur')]
X={e[0]:NS+k for k,e in enumerate(E)}
S+=[(0,10,dict(GASSE_='VALENCIA',SONNE='VILLA',PALME='VALENCIA',PAAR2='PAAR',BLICK='SPIEGEL').get(n,n),q-2,q+2,1.05,1.05,x,.5,'natur',1) for n,q,x,a in E]
_v={}; _j={}; _f0={}
ECHT={'ROC','MAT','RAU','WEL'}   # eigene freie Clips in voller Groesse; alle anderen sind vorab geschaerfte Einzelbilder in kr/
def roh(n,q):          # Quellbild q als uint8, Zwischenspeicher je Clip
    q=int(max(0,q))
    if n not in ECHT:
        if (n,q) in _j: return _j[n,q]
        i=None; e=q
        for e in(q,q-1,q+1,q-2,q+2,q-3,q+3):
            i=cv2.imread(f'{HERE}/kr/{n}/{e:04d}.jpg')
            if i is not None: break
        if i is None:        # noch nicht geschaerft: nur fuer die Vorschau
            print('UNSCHARF',n,q,file=sys.stderr)
            from schaerfen import balken; y0,y1,x0,x1=balken(f'{HERE}/k/{n}.mp4') if ('b',n) not in _f0 else _f0['b',n]; _f0['b',n]=(y0,y1,x0,x1); c=cv2.VideoCapture(f'{HERE}/k/{n}.mp4'); c.set(1,q); i=cv2.resize(c.read()[1][y0:y1,x0:x1],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
        if len(_j)>14: _j.pop(next(iter(_j)))
        _j[n,q]=i; return i
    if n not in _v: _v[n]=[cv2.VideoCapture(f'{HERE}/cl_/{n}.mp4'),-1,{}]
    c,p,D=_v[n]; q=int(min(q,c.get(7)-2))
    if q in D: return D[q]
    if q<p or q>p+60 or p<0: c.set(1,q); p=q-1
    while p<q: ok,i=c.read(); p+=1
    if len(D)>8: D.pop(next(iter(D)))
    D[q]=i; _v[n][1]=p; return i
_f={}
def zwischen(n,q):     # Bild an einer Kommastelle: Bewegung zwischen zwei Bildern gemessen und dazwischen gerechnet (weiche Zeitlupe)
    a=int(q); t=float(q-a)
    if n in ECHT or t<.12: return roh(n,a)
    if t>.88: return roh(n,a+1)
    A,B=roh(n,a),roh(n,a+1); h,w=A.shape[:2]
    if (n,a) not in _f:
        g=[cv2.cvtColor(cv2.resize(x,(w//4,h//4),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for x in(A,B)]; D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); v=D.calc(g[0],g[1],None); r=D.calc(g[1],g[0],None)
        if len(_f)>4: _f.pop(next(iter(_f)))
        _f[n,a]=[cv2.resize(cv2.GaussianBlur(u,(0,0),1.2),(w,h))*4 for u in(v,r)]
    v,r=_f[n,a]; y,x=np.mgrid[0:h,0:w].astype(np.float32); P=cv2.remap(A,x-v[...,0]*t,y-v[...,1]*t,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); Q=cv2.remap(B,x-r[...,0]*(1-t),y-r[...,1]*(1-t),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return cv2.addWeighted(P,1-t,Q,t,0)
def kurve(t,p): return 1-(1-min(max(t,0),1))**p      # Tempo: schnell rein, weich ausrollen
def remap(t,n):        # Anteil des Clips, der nach t (0..1) gelaufen ist; n = Bilder der Szene
    x=np.linspace(0,1,201); v=.62+1.15*np.exp(-x*n/2.2)+1.0*np.exp(-(1-x)*n/2.2); c=np.cumsum(v); c=(c-c[0])/(c[-1]-c[0]); return float(np.interp(np.clip(t,0,1),x,c))
def schweif(n,q,L):    # Slow Shutter: Bewegungsunschaerfe entlang der gemessenen Bewegung, ohne Geisterbilder
    a=int(q); A=zwischen(n,q); B=roh(n,a+1); h,w=A.shape[:2]; g=[cv2.cvtColor(cv2.resize(x,(w//4,h//4),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for x in(roh(n,a),B)]
    v=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(g[0],g[1],None); v=cv2.resize(cv2.GaussianBlur(v,(0,0),3),(w,h))*4*L; m=np.percentile(np.hypot(v[...,0],v[...,1]),97)
    if m<3: return A
    v=v*min(1,w*.06/m); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); T=11; o=0
    for t in np.linspace(-.5,.5,T): o=o+cv2.remap(A,(xx+v[...,0]*t).astype(np.float32),(yy+v[...,1]*t).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
    return np.clip(o/T,0,255).astype(np.uint8)
def gleit(k,f):       # Versatz in Anteilen der Breite; am Szenenende +3 %, davor kommt das Bild aus der Laufrichtung
    a,b=S[k][:2]
    if k>=NS or a not in GLEIT: return None
    w,st=GLEIT[a]; t=(f-a)/30; T=(b-1-a)/30; rest=.045*(T-t)+st*(.054*np.exp(-t/.09)+.062*np.exp(-t/.25)); o=(.030-rest); c,s_=np.cos(np.radians(w)),np.sin(np.radians(w)); o*=abs(c)+.66*abs(s_); return o*c,-o*s_
def bild(k,f):
    a,b,clip,q0,q1,z0,z1,cx,cy,art,p=S[k]; t=(f-a)/max(1,b-a); lauf=lambda c:c if np.isscalar(c) else c[0]+(c[1]-c[0])*kurve(t,p); cx,cy=lauf(cx),lauf(cy); n_=max(1,b-a); u=remap(t,n_); v=(q1-q0)*(remap(t+1/n_,n_)-u if t+1/n_<=1 else u-remap(t-1/n_,n_))
    ms=[q0+(q1-q0)*u]
    h,w=roh(clip,ms[0]).shape[:2]; G=gleit(k,f); z=(z0+(z1-z0)*kurve(t,max(p,1.4)))*(1 if G is None else 1.07); ch=min(h,w*H/W)/z; cw=ch*W/H; x0=np.clip(w*cx-cw/2,0,w-cw); y0=np.clip(h*cy-ch/2,0,h-ch); M=np.float32([[W/cw,0,-x0*W/cw],[0,H/ch,-y0*H/ch]]); o=0
    if G is not None: M[0,2]+=G[0]*W; M[1,2]+=G[1]*W
    for q in ms: o=o+cv2.warpAffine(zwischen(clip,q) if clip in ECHT else schweif(clip,q,1.5*v),M,(W,H),flags=cv2.INTER_CUBIC if W/cw>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)/255
    return np.clip(o/len(ms),0,1)
_p={}
def punkte(k):         # Schwarz- und Weisspunkt aus mehreren Bildern der Szene, damit nichts pumpt
    if k not in _p:
        a,b=S[k][:2]; L=np.concatenate([lum(cv2.resize(bild(k,f),(162,108),interpolation=cv2.INTER_AREA)).ravel() for f in np.linspace(a,b-1,4)]); lo,hi=np.percentile(L,[1.,99.6]); _p[k]=(min(lo,.35)*.8,max(hi,lo+.35))
    return _p[k]
PX=[0,.18,.42,.66,.88,1.]
PM=np.float32([[.018,.010,.004],[.20,.085,.018],[.56,.30,.085],[.86,.60,.28],[.97,.89,.76],[1,.985,.965]])      # Meer: tiefes Blau
PF=np.float32([[.006,.004,.012],[.012,.03,.20],[.02,.15,.74],[.07,.46,.98],[.55,.86,1.],[.94,.99,1.]])          # Feuer
PG=np.float32([[.016,.012,.020],[.05,.075,.15],[.12,.26,.52],[.30,.56,.88],[.66,.86,1.],[.94,.985,1.]])         # Laternenlicht
PN=np.float32([[.014,.010,.009],[.11,.075,.065],[.30,.235,.21],[.58,.50,.47],[.86,.81,.79],[1,.975,.96]])       # Rauch: fast grau, leicht kuehl
def pal(l,P): return np.dstack([np.interp(l,PX,P[:,c]) for c in range(3)]).astype(np.float32)
KONTR=dict(ROC=1.15,NOIR=1.10,GARTEN=1.12,WEIN=1.05,GASSE=1.05,PRAG=1.05,FENSTER=1.12,CABRIO=1.10)
GAMMA=dict(HEMD=.85,FAEHRE=.80,ABEND=.90,DECK=.92,WEIN=.72,GASSE=.70,PRAG=.80,HAND=.88,FENSTER=1.45,CABRIO=1.40,ZEBRA=1.15,TASCHE=1.35,SCHUHE=.95,ANZUG=.92,MANTEL=1.12,VILLA=1.05)
def ton(i,k,g=1.12):
    lo,hi=punkte(k); l=np.clip(lum(np.clip((i-lo)/(hi-lo),0,1.15)),0,1); return np.clip((l-.5)*KONTR.get(S[k][2],1.12)+.47,0,1)**g
def look(i,k,schatten,lichter,s):      # natuerliche Farben, aber alle Clips auf denselben dunklen Filmlook gebracht
    n=S[k][2]; lo,hi=punkte(k); j=np.clip((i-lo)/(hi-lo),0,1)**GAMMA.get(n,1.); j=con(j,KONTR.get(n,1.12),.44); l=lum(j)[...,None]; j=np.clip(l+(j-l)*s,0,1); w=sm(l,.12,.75)
    return np.clip(j*(np.float32(schatten)*(1-w)+np.float32(lichter)*w)+np.float32([.012,.008,.007]),0,1)
TX=[0,.12,.35,.62,.86,1.]
TB,TG,TR=[.95,.86,.74,.74,.82,.95],[1.,1.,1.,1.,1.,1.],[1.02,1.06,1.10,1.05,1.01,1.]      # gemessen am Vorbild: warmes Dunkel, Lichter cremig gelb
SATT=dict(TELEFON=.5,ABEND=.72,LIEGE=.85,FAEHRE=.80,GLITZER=.7,HEMD=.55,CABRIO=.66,PAAR=.80,GASSE=.80,PRAG=.78,WEL=.75,MAT=.95)
def natur(i,k):        # ein einziger warmer Filmlook fuer alle Clips
    n=S[k][2]; lo,hi=punkte(k); j=np.clip((i-lo)/(hi-lo),0,1.05)**(GAMMA.get(n,1.)*1.04); l=lum(j)[...,None]; j=np.clip(l+(j-l)*SATT.get(n,.86),0,1); j=mix(j,skurve(j).astype(np.float32),.30); l=lum(j)
    t=np.dstack([np.interp(l,TX,q) for q in(TB,TG,TR)]).astype(np.float32); return np.clip(j*t*.985+np.float32([.014,.016,.017]),0,1)
def einheit(i):      # alle Clips in dieselbe Farbwelt: cremige Lichter, weicherer Kontrast, kein knalliges Blau oder Tuerkis
    l=cv2.cvtColor(np.clip(i,0,1).astype(np.float32),cv2.COLOR_BGR2LAB); L,a,b=l[...,0],l[...,1],l[...,2]
    b=np.where(b<0,b*.45,b); a=np.where(a<-5,-5+(a+5)*.55,a); b=b+7.5*sm(L,15,85)*np.clip(1-b/30,0,1); L=L*.91+3.2; a=a-3.2*sm(L,10,45); a=a*1.08; b=b*1.10; L=L+5.5*sm(L,8,34)*(1-sm(L,52,88))
    return np.clip(cv2.cvtColor(np.dstack([L,a,b]).astype(np.float32),cv2.COLOR_LAB2BGR),0,1)
def farbe(i,k,f=0): return einheit(farbe0(i,k,f))
def farbe0(i,k,f=0):    # Kapitel: kuehl beim Meer, golden beim Feuer, am Ende schwarz-weiss. Rot bleibt immer rot
    art=S[k][9]
    if art=='natur': return mix(natur(i,k),pal(ton(i,k),PF),.5) if S[k][2]=='MAT' else natur(i,k)
    if art=='sw': g=ton(i,k,1.05); g=mix(g,skurve(g).astype(np.float32),.45); return np.repeat(g[...,None],3,2)*np.float32([1.02,1.,.985])
    if art=='swrot':
        g=np.repeat(ton(i,k,1.02)[...,None],3,2); r=i[...,2]; o=np.maximum(i[...,0],i[...,1]); m=blur(sm(r/(o+.03),1.55,2.15)*sm(r,.10,.22),1.5)[...,None]; return g*(1-m)+np.clip(r[...,None]*np.float32([.16,.05,1.])*1.55,0,1)*m
    if art=='kalt': return look(i,k,[1.16,1.0,.80],[1.05,1.0,.95],.80)
    if art=='gold': return mix(look(i,k,[.80,.92,1.10],[.80,.97,1.08],1.05),pal(ton(i,k,GAMMA.get(S[k][2],1.)),PG),.35)
    if art=='film': return look(i,k,[1.02,.97,.96],[.90,.98,1.05],.92)
    if art=='meer': return pal(ton(i,k,.95),PM)
    if art=='rauch': return pal(ton(i,k,1.3)*.62,PN)
    if art=='glut': return pal(ton(i,k)**1.05,PF)
def sz(k,f): return farbe(bild(k,f),k,f)
def welche(f): return next(k for k,s in enumerate(S[:NS]) if s[0]<=f<s[1])
K={S[i][0]:i for i in range(NS)}
I=lambda st:K[max(0,fr(st)) if st>=0 else 0]
# ---- Uebergaenge: an Schnitt st: (Art, Bilder davor, Bilder danach, Winkel) ----
U={6:('voraus',6,1,0),10:('licht',3,6,0),14:('flick',4,5,180),16:('hell',2,4,0),19:('schwarz2',6,4,0),22:('fremd',6,6,180),26:('flick',4,5,262),29:('flick',4,5,262),32:('scharf',3,5,0),34:('wechsel',4,1,0),36:('flick',4,5,262),38:('licht',3,6,0),
44:('farbein',2,10,0),48:('flick',4,5,166),50:('leck',2,6,0),53:('flick',4,5,166),56:('saum',2,3,0),60:('schwarz2',6,4,0),65:('fremd',6,6,12),67:('wechsel',4,1,0),70:('flick',4,5,12),72:('flick',4,5,12),
74:('licht',3,6,0),77:('flick',4,5,270),80:('farbein',2,9,0),83:('licht',3,6,0)}     # jeder Schnitt 0,1 bis 0,3 s Effekt, nie zwei Szenen durchsichtig uebereinander
GLEIT={6:(180,.3),10:(180,.4),14:(180,1.),16:(180,.6),19:(180,.4),22:(180,1.),26:(262,1.),29:(262,1.),32:(262,.5),34:(262,.3),36:(262,1.),
44:(166,.5),48:(166,1.),50:(166,.6),53:(166,1.),56:(166,.5),60:(12,.4),65:(12,1.),67:(12,.3),70:(12,1.),72:(12,1.),74:(270,.4),77:(270,1.),80:(180,.5)}
GLEIT={fr(k):v for k,v in GLEIT.items()}
AK={24:('welle',3),40:('schwarz',4)}     # kleine Akzente auf dem Beat mitten in laengeren Szenen
# One Framers: 1 bis 2 Bilder mitten in der Szene, auf halbe Schritte gelegt (Schritt: Art, Bilder)
OFR={8.5:('weiss',1),12.5:('grau',2),28:('grau',1),46.5:('grau',2),63:('grau',2),78.5:('grau',2)}
SHAKE={3:.011,16:.004,22:.007,32:.006,44:.009,60:.006,80:.006}      # Staerke je nach Haerte des Schlags, klingt in 0,2 s ab
FLARE={44:.45,50:.85,56:1.,60:.8,67:.9,74:.7}; FLARE={next(i for i,x in enumerate(S) if x[0]==fr(q)):v for q,v in FLARE.items()}      # Linsenlicht auf Sonne, Laternen und Lampe (Szenennummer: Staerke)
FREMD={22:('GLITZER','KAFFEE','SEGEL','NOTIZ'),65:('RAD','TELEFON','BUCH','TASCHE')}      # welche Clips im Wischer durchblitzen
VOR={}
VOR={fr(k):v for k,v in VOR.items()}
# ---- Ein-Bild-Effekte auf den hellen Schlaegen ----
OF={}
GEIST={}
OF={fr(k):v for k,v in OF.items()}
# ---- Text: winzig, weiss, Bildmitte, Wort fuer Wort (Stil wie im ersten Video) ----
FO=ImageFont.truetype(HERE+'/Cabin.ttf',300)
try: FO.set_variation_by_axes([100,700])
except Exception: pass
# Gesang gemessen an der getrennten Stimme: (Wort, erstes Bild, Hoehe in Pixeln), je Zeile; letztes Bild der Zeile
ZEILEN=[([[('COOL',63,48),('LIKE',82,34)],[('THE',102,34),('OCEAN',107,61)]],131,'blau'),([[('BURNED',260,55),('LIKE',279,34)],[('A',303,34),('SUMMER',309,42),('HOME',333,61)]],347,'rot'),([[('FOOLED',454,53),('BY',481,34)],[('THE',496,34),('NOTION',500,58)]],526,'nacht')]
_w={}
def rohwort(w,h):
    im=Image.new('L',(2300,500),0); ImageDraw.Draw(im).text((60,60),w,font=FO,fill=255,stroke_width=12,stroke_fill=255); a=np.array(im.crop(im.getbbox())); a=cv2.GaussianBlur(a,(0,0),5); s=h/a.shape[0]; return np.clip((cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA).astype(np.float32)/255-.5)*1.9+.5,0,1)
def setzen(z):         # jede Zeile mittig, Woerter stehen von Anfang an auf ihrem endgueltigen Platz
    if z not in _w:
        D={}; y=H*.478
        for r,reihe in enumerate(ZEILEN[z][0]):
            A=[rohwort(w,h) for w,_,h in reihe]; x=W/2-(sum(a.shape[1] for a in A)+20*(len(A)-1))/2+(-14 if r==0 else 10)
            for (w,_,h),a in zip(reihe,A): m=np.zeros((H,W),np.float32); X,Y=int(x),int(y-a.shape[0]); m[Y:Y+a.shape[0],X:X+a.shape[1]]=a; D[w]=m; x+=a.shape[1]+20
            y+=max(h for _,_,h in ZEILEN[z][0][min(r+1,1)])+14
        _w[z]=D
    return _w[z]
def plan(f):           # welche Woerter in Bild f stehen, dazu die Art
    for z,(R,ende,farbe) in enumerate(ZEILEN):
        L=[q for r in R for q in r]
        if L[0][1]<=f<=ende:
            stark=dict(blau='OCEAN',rot='BURNED',nacht='FOOLED')[farbe]; s=next(q[1] for q in L if q[0]==stark)
            return z,[w for w,a,_ in L if f>=a],'weiss'
    return 0,[],''
def text(i,f):
    z,ws,art=plan(f)
    if not ws: return i
    m=np.clip(sum(setzen(z)[w] for w in ws),0,1)
    if art=='glitch': m=np.clip(dirblur(np.repeat(m[...,None],3,2),0,150)[...,0]*2.2,0,1)
    schatten=np.clip(cv2.GaussianBlur(m,(0,0),16)*2.6,0,.72)[...,None]; i=i*(1-schatten); far=dict(rot=[.05,.03,.88],blau=[.95,.35,.05]).get(art,[.985]*3); m=m[...,None]; return i*(1-m)+m*np.float32(far)
# ---- Der Name: genau die Form aus dem eigenen Video des Kontos, karminrot, blitzt hellrot ----
_a={}
def zeichen(b):        # b = Breite in Pixeln
    if b not in _a: a=cv2.imread(HERE+'/A2.png',0).astype(np.float32)/255; _a[b]=cv2.resize(a,(b,int(b*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA)
    return _a[b]
NAME=[(3,4.9),(32,33.4)]
def name(i,f):
    ende=f>=fr(86)+4
    if ende: b,a,hell=200,f-fr(86)-4,(0,1,5,14)
    else:
        n=next((n for n in NAME if fr(n[0])<=f<fr(n[1])),None)
        if n is None: return i
        a=f-fr(n[0]); b,hell=165,(0,3,4,9)
    m=np.zeros((H,W),np.float32); z=zeichen(b); y,x=H//2-z.shape[0]//2,W//2-b//2; m[y:y+z.shape[0],x:x+b]=z
    if ende and a<9:    # wie mit dem Pinsel gezogen: von oben links nach unten rechts
        u=(YY-y)/z.shape[0]*.72+(XX-x)/b*.28; m=m*sm((a+1)/9*1.25-u,0,.16)
    s=np.clip(cv2.GaussianBlur(m,(0,0),22)*1.2,0,.45)[...,None]; i=i*(1-s); c=np.float32([.06,.05,1.] if a in hell else [.15,.015,.80])
    o=i*(1-m[...,None])+m[...,None]*c
    if a in hell: o=screen(o,cv2.GaussianBlur(m,(0,0),26)[...,None]*c*.45)
    return o
# ---- Uebergangs-Bausteine aus den Referenzen ----
def lichtrein(i,p):    # neues Bild kommt aus Schwarz, zuerst nur die hellen Stellen (p 0..1)
    l=blur(lum(i),3)[...,None]; return i*sm(l,.92-1.05*p,1.12-.95*p)
def gr(i): return np.repeat(lum(i)[...,None],3,2)
def zieh(i,p,seed,ang=0):   # ueberbelichtete Pixelstreifen in Bloecken
    j=expo(i,1.5*p); g=np.random.default_rng(seed); o=j.copy(); y=0
    while y<H:
        h=int(g.integers(14,90)); 
        if g.random()<.35+.6*p:
            x=int(g.integers(int(W*.15),int(W*.85))); l=int(g.integers(120,900)*p)+20; r=g.random()<.5; a,b=(x,min(W,x+l)) if r else(max(0,x-l),x); o[y:y+h,a:b]=j[y:y+h,min(x,W-1)][:,None]
        y+=h
    return o
def rolle(bilder,pos,v):  # Filmrolle: mehrere Bilder laufen senkrecht durch, dazwischen schwarz
    g=int(H*.10); P=H+g; o=np.zeros((H,W,3),np.float32)
    for n,b in enumerate(bilder):
        y=int(n*P-pos*P)
        if -H<y<H: a,e=max(0,y),min(H,y+H); o[a:e]=b[a-y:e-y]
    return dirblur(o,90,v)
def schnipsel(st,q=.5): k=X[st] if isinstance(st,str) else I(st); s=S[k]; return sz(k,int(s[0]+q*(s[1]-s[0])))
def lumarein(a,b,p):   # helle Stellen von b kommen zuerst durch (a = altes Bild)
    l=blur(lum(b),6); t=1.05-p*1.35; m=sm(l,t-.18,t+.22)[...,None]; return a*(1-m)+screen(a*(1-p),b)*m
# ---- Neu, nach den Tutorials: Wirbel (kreisende Streifen als Maske), Form (Figur verbiegt sich in die naechste), Lichtgeist ----
def drall(i,w,b=0,c=(.5,.5),R=.55):   # Drehung, die nach aussen nachlaesst, dazu eine Woelbung wie durch eine Glaskugel
    x,y=XX-W*c[0],YY-H*c[1]; d=np.hypot(x,y)/(W*R); e=np.exp(-d*d); a=np.radians(w)*e; s_=1-b*e; cs,sn=np.cos(a)*s_,np.sin(a)*s_
    return cv2.remap(i,(W*c[0]+x*cs-y*sn).astype(np.float32),(H*c[1]+x*sn+y*cs).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
_n={}
def streifen(cx,seed): # kreisende Streifen 0..1: fein im Radius, lang in Laufrichtung
    if (cx,seed) not in _n:
        g=np.random.default_rng(seed); x,y=XX-W*cx,YY-H*.40; r=np.hypot(x,y)*(1+.10*np.sin(np.arctan2(y,x)*2+seed)); a=(np.arctan2(y,x)/(2*np.pi)+.5+r/2600)%1; T=np.zeros((900,256),np.float32)
        for hoch,breit,st in((70,3,.42),(260,5,.36),(900,7,.24)): t=g.random((hoch,breit)).astype(np.float32); t=np.concatenate([t,t[:,:1]],1); T+=st*cv2.resize(t,(256,900),interpolation=cv2.INTER_CUBIC)
        n=cv2.remap(T,(a*255).astype(np.float32),np.clip(r/W*760,0,899).astype(np.float32),cv2.INTER_LINEAR); n=cv2.GaussianBlur(n,(0,0),1.6); o=np.sort(n[::7,::7].ravel()); _n[cx,seed]=np.interp(n,o,np.linspace(0,1,len(o))).astype(np.float32)
    return _n[cx,seed]
_m={}
def maske(k,f):        # Person in Szene k (Bild f) freigestellt, 0..1
    z=f'{HERE}/ma/{k}_{f}.png'
    if not os.path.exists(z):
        if 's' not in _m:
            import onnxruntime as o; so=o.SessionOptions(); so.intra_op_num_threads=2; _m['s']=o.InferenceSession(HERE+'/mod/isnet.onnx',so)
        i=cv2.resize(bild(k,f)[...,::-1],(1024,1024),interpolation=cv2.INTER_AREA); y=_m['s'].run(None,{_m['s'].get_inputs()[0].name:(i/max(i.max(),1e-6)-.5).transpose(2,0,1)[None].astype(np.float32)})[0][0,0]; y=(y-y.min())/(y.max()-y.min()+1e-6); cv2.imwrite(z,(cv2.resize(y,(W,H))*255).astype(np.uint8))
    return np.clip(cv2.GaussianBlur(cv2.imread(z,0).astype(np.float32)/255,(0,0),2)*1.2-.1,0,1)
def kasten(m):         # Lage und Groesse der Figur
    y,x=np.where(m>.5)
    if len(x)<W*H*.004: return W/2,H/2,H*.5
    return float(x.mean()),float(y.mean()),float(max(np.percentile(y,97)-np.percentile(y,3),H*.2))
def geist(i,k,f,art,st):              # d = Bilder seit Szenenanfang
    d=f-S[k][0]; v=(0,1.,.16,.80,.30,.10)[d] if d<6 else 0
    if not v: return i
    m=maske(k,f); c=np.float32([1.,.97,.93] if art=='k' else [.70,.89,1.]); g=np.random.default_rng(k*7+d//2); n=np.clip(cv2.resize(g.random((H//5,1)).astype(np.float32),(1,H),interpolation=cv2.INTER_CUBIC)*1.9-.75,0,1)
    n=cv2.remap(np.repeat(n,8,1),np.full_like(YY,4),np.clip(YY+(XX-W/2)*.14,0,H-1).astype(np.float32),cv2.INTER_LINEAR)          # ausgefranste Straehnen statt glatter Kante
    spur=np.clip(dirblur(np.repeat((np.roll(m,-90,1)*n)[...,None],3,2),8,420)*1.9,0,1); l=lum(i); struktur=np.clip(.70+(l-blur(l,12))*2.6,.35,1); kern=m*struktur; rand=np.clip(blur(m,20)-m*.55,0,1); s_=v*st
    return np.clip(screen(i*(1-m[...,None]*s_*.75),(kern*.92+rand*.55)[...,None]*s_*c+spur*s_*.8*c),0,1)
# ---- Lichtuebergang: in den hellsten Punkt hinein, bis alles weiss ist, das naechste Bild kommt aus einem Licht heraus ----
def lichtpunkt(i):
    l=cv2.GaussianBlur(cv2.resize(lum(i),(W//10,H//10),interpolation=cv2.INTER_AREA),(0,0),3)*np.exp(-(((XX[::10,::10]/W-.5)/.55)**4+((YY[::10,::10]/H-.5)/.55)**4)); y,x=np.unravel_index(int(l.argmax()),l.shape); return float(np.clip((x+.5)*10/W,.12,.88)),float(np.clip((y+.5)*10/H,.12,.88))
def hinein(i,c,p,farbe):              # p 0..1: Zoom auf c, Lichtstrahlen, Weiss
    z=1+5.*p**2.2; o=tf(i,z,c=c); o=radial(expo(o,1.6*p),.55*p,c=c,scharf=.05); d=np.hypot((XX-W*c[0])/W,(YY-H*c[1])/W); m=sm(p*1.35-d,-.12,.55)[...,None]*p; return np.clip(screen(o,m*np.float32(farbe)*1.15),0,1)
def wisch(i,w,l,v=0): # Schwenk ohne Zoom: verschieben und in Laufrichtung weich verwischen
    c,s_=np.cos(np.radians(w)),np.sin(np.radians(w)); j=tf(i,1,0,v*c,-v*s_); l=int(l)
    if l<3: return j
    q=2 if l>40 else 1; h=cv2.resize(j,(W//q,H//q),interpolation=cv2.INTER_AREA) if q>1 else j; h=np.clip(h,0,1)**2.2; h=h+2.2*np.clip(h-.55,0,1); L=l/q*1.35
    n=int(np.clip(L/2.2,7,130))|1; o=0; g=0; X,Y=np.meshgrid(np.arange(h.shape[1],dtype=np.float32),np.arange(h.shape[0],dtype=np.float32))
    for t in np.linspace(-1,1,n):
        a=np.cos(t*np.pi/2)**1.5+.02; b=.022*L*(t*t-.3); o=o+a*cv2.remap(h.astype(np.float32),X+np.float32(t*L/2*c+b*s_),Y+np.float32(-t*L/2*s_+b*c),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101); g+=a
    o=np.clip(o/g,0,1)**(1/2.2); return np.clip(cv2.resize(o,(W,H),interpolation=cv2.INTER_CUBIC) if q>1 else o,0,1).astype(np.float32)
def leck(i,p,seed=0): # Lichtleck: Film kurz ueberbelichtet, rosa-orange Schein von der Seite
    x=XX/W if seed%2 else 1-XX/W; g=np.exp(-((x-.12)/.55)**2)*(.75+.25*np.sin(YY/H*4+seed)); return np.clip(screen(expo(i,2.3*p),np.clip(g[...,None]*np.float32([.62,.66,1.])*1.25*p**.8,0,1)),0,1)
def spuren(i,p,seed): # Lichtspuren: nur kleine helle Lichter ziehen feine Boegen, wie bei bewegter Kamera nachts
    h=cv2.resize(i,(W//2,H//2),interpolation=cv2.INTER_AREA); g=lum(h).astype(np.float32); klein=np.clip(g-cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((19,19),np.uint8)),0,1); l=(h*sm(klein,.22,.50)[...,None]).astype(np.float32); o=np.zeros_like(l); n=int(40+150*p)
    for t in np.linspace(0,1,n):
        M=np.float32([[1,0,W*.5*.22*p*t],[0,1,-H*.5*.13*p*np.sin(t*2.4+seed%2*.5)]]); o=np.maximum(o,cv2.warpAffine(l,M,(W//2,H//2),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)*(1-.6*t))
    o=cv2.resize(cv2.GaussianBlur(o,(0,0),1.1),(W,H),interpolation=cv2.INTER_CUBIC); return np.clip(screen(wisch(i,18,30+150*p)*(1-.30*p),o*1.1),0,1)
def schmier(i,p):     # die Randpixel der Mitte werden schraeg nach aussen gezogen
    x0=(W*(.52+.10*np.sin(YY/H*5))).astype(np.float32); mx=np.where(XX<x0,x0-(x0-XX)*(1-p)**2,XX).astype(np.float32); my=np.clip(YY+np.maximum(0,x0-XX)*.30*p,0,H-1).astype(np.float32); return cv2.remap(i,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
def grell(i,p):       # Farben knallen, Geisterbilder versetzt
    j=sum(tf(i,1,0,d,d*.3) for d in(-.03,-.012,.012,.03))/4; l=lum(j)[...,None]; return np.clip(expo(l+(j-l)*2.6,1.1*p)*np.float32([.55,.95,1.12]),0,1)
def doppel(a,b,u,w):   # b erscheint in den dunklen Flaechen von a (Kopf, Mantel); u = Staerke, w = wie weit a schon weg ist
    m=(1-sm(blur(lum(a),2.5),.16,.62))[...,None]; o=np.clip(a*(1-m*u*.80)+b*m*u*1.02,0,1); return mix(o,b,w)
def eineinzig(i,art,f):
    if art=='neg': return np.repeat((1-lum(i))[...,None],3,2)*.94
    if art=='mini': return minimax(i,19)
    if art=='radial': return radial(i,.42,scharf=.10)
    w=int(art[4:]); return sortieren(i,w,.10,.62,seed=f,lang=520,zahn=160,zf=1.6)
# ---- Anfang: Bilder aus dem ganzen Video blitzen durch, dann kurz dunkel, dann zuendet es ----
def anfang(i,f): return i*0 if f>=fr(3)-4 else i
def seide(i,w,ph,u=0): # Slow Shutter: eine Bildspalte wird als lange, geschwungene Streifen durchs Bild gezogen, wie bei bewegter Kamera mit langer Belichtung
    t=np.tan(np.radians(w)); x=XX/W; y=YY+t*(XX-W/2)+H*(.10*np.sin(x*2.6+ph)+.035*np.sin(x*6.1+ph*2.3)); mx=(W*(.30+.4*((ph*.37)%1))+(XX-W/2)*.05+W*.03*u).astype(np.float32); y=H/2+(y-H/2)*.92
    o=cv2.remap(i,mx,y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101); o=dirblur(o,w,160); return np.clip(o+(o-blur(o,6))*1.1,0,1)
def riss(i,p,seed):   # Bild in waagerechte Streifen zerrissen und kurz ueberbelichtet
    g=np.random.default_rng(seed); o=dirblur(i,0,int(10+60*p)); y=0
    while y<H:
        h=int(g.integers(18,130)); d=int(g.normal(0,.11)*W*p)
        if g.random()<.5:
            o[y:y+h]=np.roll(o[y:y+h],d,1)
            if g.random()<.45: x=int(g.integers(W//4,3*W//4)); o[y:y+h,x:]=o[y:y+h,x:x+1]*.9+o[y:y+h,x:]*.1      # Pixel nach rechts gezogen
        y+=h
    return expo(o,.75*p)
def farbein(i,p):    # Szene beginnt ueberbelichtet und schwarz-weiss, die Farbe kommt nach
    return expo(mix(i,con(graubild(i),1.12),float(np.clip(p*1.25,0,1))),2.3*p**2.2)
def saum(i,x,s=1):   # dunkler Lichtsaum schiebt sich von der Seite herein, Rand glueht orange
    e=W*x+.22*(YY-H/2)+W*.05*np.sin(YY/H*3+1); m=[sm((e+d-XX)/(W*.16),0,1) for d in(70,10,-75)]; m=np.dstack(m); gl=np.exp(-((XX-e+W*.05)/(W*.09))**2)[...,None]*np.float32([.05,.26,.72])*.75
    return np.clip(i*(1-m)+m*np.float32([.05,.028,.03])+gl,0,1)
def heiss(i,p,art=0): # heisser gelb-orangener Belichtungsstoss
    l=lum(i)[...,None]; j=mix(i,l*np.float32([.30,.72,1.]) if art else l*np.float32([.50,.90,1.]),.7*p); return np.clip(expo(j,2.2*p)+np.float32([.0,.05,.10])*p,0,1)
def graubild(i): g=np.clip((lum(i)-.03)*1.16,0,1)[...,None]; return g*np.float32([.93,.92,.965])+np.float32([.018,.012,.018])
def duo(i): l=blur(lum(i),2.2); m=sm(l,float(np.median(l))-.02,float(np.median(l))+.02)[...,None]; return m*np.float32([.62,.86,.98])+(1-m)*np.float32([.02,.025,.035])
_fl={}
def flare(i,k,f,st):  # Linsenlicht: Stern und langer Lichtstreif auf der hellsten Stelle, schwillt mit dem Beat an
    s0,s1=S[k][:2]
    if k not in _fl:
        P=[]
        for q in(s0,(s0+s1)//2,s1-1):
            l=blur(cv2.resize(lum(sz(k,q)),(W//6,H//6),interpolation=cv2.INTER_AREA),4); l[int(l.shape[0]*.72):]=0; _,m,_,xy=cv2.minMaxLoc(l); P.append((xy[0]*6,xy[1]*6,m))
        _fl[k]=P
    P=_fl[k]; t=2*(f-s0)/max(1,s1-1-s0); a,b=(P[0],P[1]) if t<1 else (P[1],P[2]); u=t%1 if t<2 else 1.
    if abs(P[0][0]-P[2][0])>W*.3 or abs(P[0][1]-P[2][1])>H*.3: a=b=P[1]
    x,y,m=[a[c]+(b[c]-a[c])*u for c in range(3)]
    if m<.45: return i
    beat=((f/30-.12)/.2048)%2; g=st*(1.05+.95*np.exp(-beat*2.2)); X,Y=(XX-x)/H,(YY-y)/H; d=np.hypot(X,Y)+1e-4; an=np.arctan2(Y,X)
    o=.55*np.exp(-(d/.055)**1.2)+.20*np.exp(-d/.22)+(np.abs(np.cos(an*3+.5))**60*.55+np.abs(np.cos(an*4+1.1))**90*.35)*np.exp(-d/.27)+.55*np.exp(-np.abs(Y)/.0045)*np.exp(-np.abs(X)/.55)
    return np.clip(screen(i,np.clip(o[...,None]*g*np.float32([.62,.86,1.]),0,1)),0,1)
def einzel(i,k,f,art,d,n):
    if art=='weiss': return np.full_like(i,.97)*np.float32([.97,.99,1.])
    if art=='grau': return graubild(i)
    if art=='riss': return riss(i,1. if d==0 else .55,f)
    if art=='duo': return duo(i)
    if art=='heiss': return heiss(i,1. if d==0 else .55,k%2)
    if art=='neg': return (1-gr(i))*.94
    if art=='umriss': m=np.clip(sm(maske(k,f),.45,.55),0,1)[...,None]; return i*(1-m)*.82+m*np.float32([.90,.96,.98])
    return i
def natur_(k,f): return sz(k,f)
def frame(f):
    k=welche(f); s0,s1=S[k][:2]; i=sz(k,f) if s0<fr(86) else sz(k-1,s0-1)
    q=(f-s0)/max(1,s1-s0)
    if s0==fr(86): i=i*0        # Ende: ganz schwarzer Hintergrund, nur das Zeichen
    g=next((v for q,v in GEIST.items() if fr(q)==s0),None)
    if g: i=geist(i,k,f,*g)
    if f in OF and f not in(s0,s1-1): i=eineinzig(i,OF[f],f)
    if f in VOR: i=expo(radial(schnipsel(VOR[f],.4),.12),.5)
    if f<fr(3): i=anfang(i,f)
    if k in FLARE and f<fr(86): i=flare(i,k,f,FLARE[k])
    for q_,(art,n) in OFR.items():
        if fr(q_)<=f<fr(q_)+n and s0<=f<s1: i=einzel(i,k,f,art,f-fr(q_),n)
    for q_,(art,n) in AK.items():
        d=f-fr(q_)
        if 0<=d<n:
            p=1-d/n
            if art=='leck': i=leck(i,.75*p,q_)
            elif art=='welle': i=wisch(natur_(5,S[5][0]+6+d),0,[190,110][d],0) if d<2 else wisch(i,0,90)
            elif art=='schwarz': i=i*0 if d==0 else lichtrein(i,[0,.4,.7,.9][d])
            elif art=='spur': i=spuren(i,.9*p,q_)
            elif art=='neg': i=(1-gr(i))*.94 if d==0 else expo(i,.7*p)
    # Uebergang am Szenenende / Szenenanfang
    st=next((q for q in U if fr(q)==s1),None)
    if st is not None and s1-f<=U[st][1]:
        art,v,n,w=U[st]; p=1-(s1-f-1)/v if v>1 else 1.   # 0..1 zum Schnitt hin
        if art=='whip': i=wisch(i,w,40+260*p*p,.16*p*p)
        elif art=='radial': i=radial(drall(tf(i,1+.22*p*p),0,.55*p*p,R=.45),.25+.5*p,scharf=.12)
        elif art=='ws': i=mix(expo(i,3.2),WHITE,.55) if s1-f==2 else i*0
        elif art=='grau': i=con(gr(radial(i,.10+.45*p,scharf=.10)),1.25) if p<1 else 1-gr(radial(i,.8,scharf=.10))*.92
        elif art=='zieh': i=expo(i,1.)
        elif art=='hin': i=hinein(i,lichtpunkt(sz(k,s1-1)),1-(s1-f-1)/v*.92-.08*(s1-f>1),[[.98,.98,.96],[.55,.86,1.]][w])
        elif art=='doppel': i=doppel(i,sz(k+1,s1),float(sm(p,0,.55)),0)
        elif art=='licht2': i=mix(i,screen(i,sz(k+1,s1)),.8*p)
        elif art=='blende': i=mix(i,sz(k+1,s1),.5*p*p*(3-2*p)*(1-.5/v))
        elif art=='licht': i=lichtrein(i,1-.7*p)*(1-.75*p)
        elif art=='fremd':
            c_=s1-f; i=wisch(i,w,60+110*(7-c_),.05*(7-c_)) if c_>4 else wisch(schnipsel(FREMD[st][4-c_],.45),w,130); i=mix(i,gr(i)*np.float32([.93,1.,1.02]),.85) if c_<=2 else i
        elif art=='voraus':
            c_=s1-f; b_=sz(k+1,s1); i=b_ if c_==6 else i if c_==5 else wisch(i,8,110) if c_==4 else wisch(b_,8,170) if c_==3 else i*0 if c_==2 else lichtrein(b_,.45)
        elif art=='neg': i=np.full_like(i,.95)*np.float32([.97,.99,1.]) if s1-f==2 else dirblur(i,0,150)
        elif art=='leck': i=leck(i,.35 if s1-f==2 else .8,st)
        elif art=='flick': c_=s1-f; i=wisch(i,w,{4:26,3:90,2:230,1:430}[c_],{4:.010,3:.045,2:.13,1:.29}[c_])
        elif art=='slow': c_=s1-f; i=wisch(i,w,150,.03) if c_==3 else seide(i if c_==2 else sz(k+1,s1),w,st*.7+(.12 if c_==1 else 0),2-c_)
        elif art=='riss': c_=s1-f; i=riss(i,{3:.35,2:1.}[c_],f) if c_>1 else expo(gr(riss(sz(k+1,s1),1.,f)),.5)
        elif art=='heiss': i=heiss(i,.5 if s1-f==2 else 1.,w)
        elif art=='farbein': i=expo(i,.9) if s1-f==2 else expo(blur(i,3),2.6)
        elif art=='saum': i=saum(i,.30 if s1-f==2 else .72)
        elif art=='hell': i=expo(wisch(i,8,70),1.0) if s1-f==2 else mix(expo(wisch(i,8,150),2.6),WHITE,.8)
        elif art=='scharf': i=blur(i,[14,7,3][s1-f-1])
        elif art=='wechsel': i=sz(k+1,s1) if s1-f in(4,2) else i
        elif art=='schwarz2': c_=s1-f; i=i*({6:.8,5:.62,4:.3} if st==60 else {6:0,5:1,4:.3}).get(c_,0) if c_!=1 else expo(i,1.6)
        elif art=='spur': i=spuren(i,p,st)
        elif art=='schmier': c_=s1-f; i=schmier(i,.55 if c_==5 else 1.) if c_>=4 else wisch(schnipsel(FREMD[st][0],.45),w,90) if c_==3 else wisch(schnipsel(FREMD[st][1 if c_==1 else 0],.45),w,230)
        elif art=='grell': i=grell(i,.8) if s1-f==2 else np.clip(pal(ton(sz(k+1,s1),k+1),PF)*1.05,0,1)
        elif art=='rolle': i=rolle([i,schnipsel('RAD'),schnipsel('KOPF'),schnipsel('GASSE_'),schnipsel('TASCHE')],[.35,1.25,2.3,3.4][v-(s1-f)],[70,150,190,170][v-(s1-f)])
        elif art=='luma': i=lumarein(i,sz(k+1,s1),p*.72)
        elif art=='sort': i=sortieren(i,w,.06,.75,seed=f,lang=int(300+700*p),zahn=220,zf=1.6)
        elif art=='schwarz': i=i*(1-p)**1.2
        elif art=='weiss': i=radial(expo(i,3.4*p*p),.3*p); i=mix(i,WHITE,p**2.5*.9)
        elif art=='blitz': i=expo(i,1.2)
        elif art=='schlag': i=expo(zug(i,270,W*.5,H*(.75-.3*p),f=.35,zahn=(0,260),seed=st),.8*p)
        elif art=='zug': i=zug(i,270,W*.5,H*(.75-.3*p),f=.35,zahn=(0,260),seed=st)
    st=next((q for q in U if fr(q)==s0),None)
    if st is not None and f-s0<U[st][2]:
        art,v,n,w=U[st]; p=1-(f-s0)/n
        if art=='whip': i=wisch(i,w,30+230*p*p,-.13*p*p)
        elif art=='radial': i=radial(drall(tf(i,1+.16*p*p),0,-.5*p*p,R=.45),.55*p,scharf=.12)
        elif art=='ws': i=lichtrein(expo(i,.9*p),[.30,.62,.85,.95,1.][min(4,f-s0)])
        elif art=='doppel': i=doppel(sz(k-1,s0-1),i,1.,float(sm(1-p,.15,1.)))
        elif art=='licht2': i=mix(i,screen(i,sz(k-1,s0-1)),.8*p)
        elif art=='blende': i=mix(i,sz(k-1,s0-1),.5*p*p*(3-2*p)*(1-.5/n))
        elif art=='licht': i=lichtrein(blur(i,[16,9,4.5,2,0,0][f-s0]),[.18,.38,.58,.76,.90,.97][f-s0])
        elif art=='grau': i=radial(mix(expo(i,1.5*p),con(gr(i),1.3),p>.99),.5*p*p,scharf=.12)
        elif art=='zieh': i=zieh(i,p,st)
        elif art=='hin': i=hinein(i,lichtpunkt(sz(k,s0)),p**1.7*.92,[[.98,.98,.96],[.55,.86,1.]][w])
        elif art=='fremd': i=wisch(mix(i,graubild(i),[1.,1.,.75,.5,.28,.1][f-s0]),w,[260,130,60,28,12,0][f-s0],[-.06,-.02,0,0,0,0][f-s0])
        elif art=='voraus': i=expo(i,.5)
        elif art=='neg': i=(1-gr(dirblur(i,0,60)))*.94 if f==s0 else expo(wisch(i,0,60*p),.6*p)
        elif art=='leck': i=leck(i,.95*p,st)
        elif art=='flick': c_=f-s0; i=wisch(i,w,[380,190,85,38,14][c_],[-.10,-.03,0,0,0][c_])
        elif art=='slow': i=wisch(i,w,150*p*p+20,-.04*p)
        elif art=='riss': i=riss(i,.6*p,f)
        elif art=='heiss': i=heiss(i,p,w)
        elif art=='farbein': i=farbein(i,p)
        elif art=='saum': i=saum(i,[.55,.22,-.02][f-s0])
        elif art=='hell': i=expo(blur(i,7*p*p),2.0*p*p)
        elif art=='scharf': i=expo(blur(i,[18,11,6,2.5,1][f-s0]),.7*p)
        elif art=='schwarz2': i=lichtrein(blur(i,[10,4,1,0][f-s0]),[.30,.62,.85,.96][f-s0])
        elif art=='spur': i=spuren(i,p*.8,st+2)
        elif art=='schmier': i=leck(wisch(i,w,140*p*p),.9*p,st)
        elif art=='grell': i=wisch(i,0,90*p*p,-.04*p)
        elif art=='rolle': i=rolle([schnipsel('TASCHE'),i],1-.30*p*p*p,150*p*p)
        elif art=='blitz': j=expo(i,2.6*p*p); i=radial(mix(j,np.repeat(lum(j)[...,None],3,2),.35*p),.35*p)
        elif art=='schlag': i=radial(expo(i,3.2*p*p),.5*p)
        elif art=='weiss': i=mix(expo(i,2.2*p),WHITE,.85*p**2)
        elif art=='sort': i=sortieren(i,w,.06,.7,seed=f,lang=700,zahn=220,zf=1.6)
        elif art=='zug': i=zug(i,90,W*.5,H*.45,f=.4,zahn=(0,220),seed=st)
    if s0==fr(3): a=f-s0; i=expo(i,2.0*np.exp(-a/1.6)) if a<8 else i
    x=y=r=z=0
    leise=1-sm(f,fr(74),fr(86)); x,y,r,z=x*leise,y*leise,r*leise,z*leise
    if abs(x)+abs(y)+abs(r)+z>2e-4: i=tf(i,1+z*1.6,r,x,y)
    h=max([v*np.exp(-(f-a)/1.7) for a,v in HITS.items() if 0<=f-a<6],default=0); i=expo(i,.55*h)
    if False: d=int(round(h*5)); i=np.pad(i,((0,0),(d,d),(0,0)),'edge'); i=np.dstack([i[:,:-2*d,0],i[:,d:-d,1],i[:,2*d:,2]])
    q_=next((q for q in SHAKE if 0<=f-fr(q)<7),None)
    if q_ is not None:
        d=f-fr(q_); g=np.random.default_rng(int(q_*10)); w_=g.uniform(0,6.28); A=SHAKE[q_]*np.exp(-d/2.1); i=tf(i,1,A*28*np.sin(d*2.3+w_),A*np.cos(d*2.6+w_),A*1.3*np.sin(d*2.9+w_*1.7))
    i=name(text(i,f),f)
    if f>=N-9: i=i*max(0,(N-1-f)/9)**1.1
    return np.clip(i,0,1)
def render(f): i=frame(f); return (np.clip(film(i.astype(np.float32),f,grain=.058 if S[welche(f)][9][:2]=='sw' else .036,hal=.22,vig=.26),0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    L=range(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)==3 else [int(x) for x in sys.argv[2:]]
    for f in L: cv2.imwrite(f'{HERE}/fr/{f:04d}.png',render(f))
