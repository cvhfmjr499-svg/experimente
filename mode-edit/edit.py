"""Cool like the ocean: Mode-Edit im Format 3:2 auf dem 146-BPM-Beat.  python3 edit.py a b  -> Bilder a..b-1 in fr/"""
import cv2 as _c; _c.setNumThreads(2)
import sys,cv2,numpy as np,os
from fx import *
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); FPS=30; N=576; T0,DT=.12,.2048
fr=lambda k:int((T0+DT*k)*FPS+.1)       # Rasterpunkt -> Bild
BASS={3:1.3,5:.8,6:.8,10:.75,14:1.15,16:.9,19:1.,21:.6,22:.7,26:.8,30:.8,32:.8,35:.7,38:.8,42:1.1,44:1.1,46:.7,48:1.15,51:.9,53:.7,56:1.,58:.7,62:.7,64:1.,67:.8,70:.7,74:.6,78:.7,80:.7,83:.5}
HITS={fr(k):v for k,v in BASS.items()}
# Szene: (von,bis, Clip, Quellbild von, bis, Zoom von, bis, Mitte x (oder von,bis), y, Farbe, Tempo-Kurve)
S=[(-1,3,'NOIR',14,18,1.1,1.1,.5,.5,'sw',1),
(3,5,'NOIR',27,44,1.34,1.12,.50,.62,'sw',1.5),(5,6,'ZEBRA',100,114,1.10,1.18,.52,.5,'kalt',1),
(6,10,'NOIR',74,146,1.02,1.16,(.44,.40),.42,'sw',1.3),(10,14,'FENSTER',102,158,1.52,1.72,(.292,.327),.47,'kalt',1.4),
(14,16,'ANZUG',62,99,1.02,1.14,(.56,.43),.45,'kalt',1.2),(16,19,'ROC',70,150,1.05,1.20,.50,.45,'meer',1.5),(19,22,'VILLA',28,57,1.30,1.08,.62,.62,'kalt',1),
(22,26,'CABRIO',272,320,1.0,1.10,.56,.45,'film',1.3),(26,30,'MANTEL',10,92,1.05,1.42,.50,(.52,.58),'kalt',1.3),
(30,32,'PRAG',196,238,1.12,1.0,(.60,.52),.5,'film',1.3),(32,35,'HAND',130,178,1.04,1.16,.42,.52,'film',1.2),(35,38,'ANZUG',293,326,1.22,1.05,.45,.45,'swrot',1.3),
(38,42,'MAT',62,133,1.34,1.06,(.36,.40),.62,'glut',1),(42,44,'MAT',138,176,1.12,1.22,(.36,.48),.42,'glut',.9),
(44,48,'PAAR',84,135,1.12,1.0,.56,.42,'gold',1.4),(48,51,'WEIN',18,62,1.30,1.08,.52,.55,'gold',1.4),
(51,53,'GARTEN',222,243,1.0,1.10,.56,.5,'gold',1.3),(53,56,'VILLA',122,172,1.0,1.30,.50,.62,'gold',1.2),
(56,60,'GARTEN',110,172,1.0,1.16,(.42,.38),.55,'gold',1.4),(60,64,'GASSE',18,92,1.28,1.06,.44,.62,'gold',1.4),
(64,67,'SCHUHE',60,102,1.08,1.26,.48,.55,'film',1.5),(67,70,'NOIR',410,474,1.18,1.0,(.50,.55),.45,'sw',1.3),
(70,74,'PRAG',76,152,1.0,1.28,(.58,.70),(.5,.6),'gold',1.5),(74,80,'GARTEN',279,348,1.0,1.18,(.46,.40),.5,'sw',1.2),
(80,83,'NOIR',504,552,1.30,1.08,.40,.62,'sw',1.3),(83,86,'ANZUG',366,411,1.0,1.22,.49,.5,'swrot',1.),(86,99,'RAU',165,280,1.05,1.2,.55,.5,'rauch',1.)]
S=[(max(0,fr(a)) if a>=0 else 0,min(N,fr(b)),*r) for a,b,*r in S]; NS=len(S)
# Extrabilder: blitzen nur kurz auf (Anfang, Wischer, Filmrolle)
E=[('ROSEN',200,.5,'swrot'),('BUCH',60,.5,'film'),('PLATTEN',100,.42,'film'),('RAD',100,.55,'film'),('TIRAMISU',90,.5,'gold'),('TASCHE',206,.55,'kalt'),('KOPF',60,.5,'film'),('VALENCIA',540,.5,'gold'),('GASSE_',400,.5,'kalt'),('BERG',60,.55,'kalt'),('SONNE',12,.4,'gold')]
X={e[0]:NS+k for k,e in enumerate(E)}
S+=[(0,10,dict(GASSE_='VALENCIA',SONNE='VILLA').get(n,n),q-2,q+2,1.05,1.12,x,.5,a,1) for n,q,x,a in E]
_v={}; _j={}; _f0={}
ECHT={'ROC','MAT','RAU'}   # eigene freie Clips in voller Groesse; alle anderen sind vorab geschaerfte Einzelbilder in kr/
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
def bild(k,f):
    a,b,clip,q0,q1,z0,z1,cx,cy,art,p=S[k]; t=(f-a)/max(1,b-a); lauf=lambda c:c if np.isscalar(c) else c[0]+(c[1]-c[0])*kurve(t,p); cx,cy=lauf(cx),lauf(cy); u=kurve(t,p); u2=kurve(t+.5/(b-a),p); v=(q1-q0)*(u2-u)
    if v<.8: ms=[q0+(q1-q0)*u]
    else: ms=sorted({int(q0+(q1-q0)*u+v*x+.5) for x in(0,.2,.4,.6,.8)})
    h,w=roh(clip,ms[0]).shape[:2]; z=z0+(z1-z0)*kurve(t,max(p,1.4)); ch=min(h,w*H/W)/z; cw=ch*W/H; x0=np.clip(w*cx-cw/2,0,w-cw); y0=np.clip(h*cy-ch/2,0,h-ch); M=np.float32([[W/cw,0,-x0*W/cw],[0,H/ch,-y0*H/ch]]); o=0
    for q in ms: o=o+cv2.warpAffine(zwischen(clip,q),M,(W,H),flags=cv2.INTER_CUBIC if W/cw>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)/255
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
GAMMA=dict(WEIN=.72,GASSE=.70,PRAG=.80,HAND=.88,FENSTER=1.45,CABRIO=1.40,ZEBRA=1.15,TASCHE=1.35,SCHUHE=.95,ANZUG=.92,MANTEL=1.12,VILLA=1.05)
def ton(i,k,g=1.12):
    lo,hi=punkte(k); l=np.clip(lum(np.clip((i-lo)/(hi-lo),0,1.15)),0,1); return np.clip((l-.5)*KONTR.get(S[k][2],1.12)+.47,0,1)**g
def look(i,k,schatten,lichter,s):      # natuerliche Farben, aber alle Clips auf denselben dunklen Filmlook gebracht
    n=S[k][2]; lo,hi=punkte(k); j=np.clip((i-lo)/(hi-lo),0,1)**GAMMA.get(n,1.); j=con(j,KONTR.get(n,1.12),.44); l=lum(j)[...,None]; j=np.clip(l+(j-l)*s,0,1); w=sm(l,.12,.75)
    return np.clip(j*(np.float32(schatten)*(1-w)+np.float32(lichter)*w)+np.float32([.012,.008,.007]),0,1)
def farbe(i,k,f=0):    # Kapitel: kuehl beim Meer, golden beim Feuer, am Ende schwarz-weiss. Rot bleibt immer rot
    art=S[k][9]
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
U={5:('radial',1,2,0),6:('ws',2,4,0),10:('form',3,3,0),14:('whip',2,3,90),16:('zieh',1,3,0),19:('wirbel',4,5,.30),22:('ws',2,4,0),26:('wirbel',4,5,.62),30:('hin',4,5,0),32:('radial',1,3,0),35:('rolle',4,3,0),38:('luma',4,0,0),
42:('schlag',2,4,90),44:('hin',4,5,1),48:('ws',2,4,0),51:('fremd',3,3,150),53:('zieh',1,2,0),56:('weiss',5,5,0),60:('form',3,3,0),64:('whip',2,3,0),67:('grau',2,3,0),70:('whip',2,3,90),74:('wirbel',5,6,.42),80:('fremd',3,3,90),83:('luma',4,0,0),86:('schwarz',3,0,0)}
FREMD={51:('ROSEN','TIRAMISU'),80:('ROSEN','BUCH')}                   # welche Szenen im Wischer kurz durchblitzen
VOR={9:'BERG',25:'PLATTEN',41:48,55:'SONNE',63:67,73:'KOPF'}                       # Rasterpunkt: naechste Szene blitzt ein Bild lang vor
VOR={fr(k):v for k,v in VOR.items()}
# ---- Ein-Bild-Effekte auf den hellen Schlaegen ----
OF={4:'neg',7:'neg',8:'radial',12:'radial',15:'neg',18:'radial',21:'sort0',23:'neg',24:'radial',28:'neg',29:'radial',33:'radial',34:'sort90',36:'neg',37:'radial',45:'neg',47:'radial',50:'radial',52:'neg',54:'radial',57:'sort0',59:'radial',61:'neg',65:'neg',66:'sort90',68:'radial',69:'neg',72:'sort90',76:'neg',78:'radial',82:'radial',84:'neg'}
GEIST={14:('k',1.),26:('k',1.),56:('g',.9),67:('k',1.),80:('k',1.)}      # Lichtgeist: Person leuchtet am Szenenanfang kurz weiss und zieht Spuren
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
            return z,[w for w,a,_ in L if f>=a and f!=a+2],('glitch' if f==ende else farbe if f in(s,s+3) and farbe!='nacht' else 'weiss')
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
NAME=[(3,5.4),(22,25),(35,37.6),(64,66.6)]               # Rasterpunkte: Name steht kurz in der Bildmitte
def name(i,f):
    ende=f>=fr(86)+4
    if ende: b,a,hell=300,f-fr(86)-4,(0,1,5,14)
    else:
        n=next((n for n in NAME if fr(n[0])<=f<fr(n[1])),None)
        if n is None: return i
        a=f-fr(n[0]); b,hell=240,(0,3,4,9)
        if a==2: return i
    m=np.zeros((H,W),np.float32); z=zeichen(b); y,x=H//2-z.shape[0]//2,W//2-b//2; m[y:y+z.shape[0],x:x+b]=z
    if ende and a<9:    # wie mit dem Pinsel gezogen: von oben links nach unten rechts
        u=(YY-y)/z.shape[0]*.72+(XX-x)/b*.28; m=m*sm((a+1)/9*1.25-u,0,.16)
    s=np.clip(cv2.GaussianBlur(m,(0,0),22)*1.2,0,.45)[...,None]; i=i*(1-s); c=np.float32([.06,.05,1.] if a in hell else [.17,.015,.70])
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
def wirbel(a,b,p,cx,seed):            # p 0..1: das neue Bild kommt durch die Streifen, beide Bilder drehen sich mit
    n=streifen(cx,seed); g=skurve(p); t=1.06-1.12*float(g); m=sm(n,t-.05,t+.05)[...,None]; A=drall(radial(a,.25*p,c=(cx,.4)),46*p*p,.20*p,(cx,.4)); B=drall(radial(b,.30*(1-p),c=(cx,.4)),-60*(1-p)**1.6,-.25*(1-p),(cx,.4))
    k=np.exp(-((n-t)/.035)**2)[...,None]*np.sin(np.pi*p); return np.clip(screen(A*(1-m)+B*m,k*.55*np.float32([.92,.96,1.])),0,1)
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
def form(ka,fa,kb,fb,p,seed=0):       # Figur a verbiegt sich auf Lage und Groesse von Figur b
    ma,mb=maske(ka,fa),maske(kb,fb); xa,ya,ga=kasten(ma); xb,yb,gb=kasten(mb); u=float(skurve(p)); x,y,g=xa+(xb-xa)*u,ya+(yb-ya)*u,np.exp(np.log(ga)*(1-u)+np.log(gb)*u); a,b=sz(ka,fa),sz(kb,fb)
    def hin(i,x0,y0,g0,w):
        s_=np.clip(g/g0,.45,2.2); M=np.float32([[s_,0,x-x0*s_],[0,s_,y-y0*s_]]); return drall(cv2.warpAffine(i,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101),w,.15*np.sin(np.pi*p),(x/W,y/H),.16)
    A,B=hin(a,xa,ya,ga,130*p*p),hin(b,xb,yb,gb,-150*(1-p)**2); MA,MB=hin(ma,xa,ya,ga,130*p*p),hin(mb,xb,yb,gb,-150*(1-p)**2); q=float(sm(p,.30,.70)); o=A*(1-q)+B*q; fig=np.clip(MA*(1-q)+MB*q,0,1); h=np.sin(np.pi*p)
    faden=dirblur(np.repeat(fig[...,None],3,2),20,260)*np.clip(streifen(round(x/W,1),seed+9)-.55,0,1)[...,None]*2.2
    return np.clip(screen(o*(1-.45*h),(fig[...,None]*.85*h+blur(fig,28)[...,None]*.5*h+faden*h)*np.float32([1.,.97,.93])),0,1)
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
def eineinzig(i,art,f):
    if art=='neg': return np.repeat((1-lum(i))[...,None],3,2)*.94
    if art=='mini': return minimax(i,19)
    if art=='radial': return radial(i,.42,scharf=.10)
    w=int(art[4:]); return sortieren(i,w,.10,.62,seed=f,lang=520,zahn=160,zf=1.6)
# ---- Anfang: Bilder aus dem ganzen Video blitzen durch, dann kurz dunkel, dann zuendet es ----
def anfang(i,f):
    A=[(0,26,.35,0),(1,26,.4,0),(2,'ROSEN',.4,25),(3,60,.5,8),(4,60,.55,8),(5,'TASCHE',.3,60),(6,22,.5,90),(7,22,.52,90),(8,48,.6,90),(9,'BERG',.5,0),(10,'BERG',.55,0),(11,'PLATTEN',.3,150),(12,64,.4,150),(13,6,.7,8),(14,6,.75,8)]
    if f<15:
        _,st,q,w=A[f]; j=schnipsel(st,q); neu=f==0 or A[f-1][1]!=st; return expo(dirblur(tf(j,1.08),w,190 if neu and f else 22),.8 if neu and f else .1)
    if f<fr(3)-2: d=f-15; return i*(.55+.12*d)
    return i*0
def frame(f):
    k=welche(f); s0,s1=S[k][:2]; i=sz(k,f)
    q=(f-s0)/max(1,s1-s0)
    if s0 in(fr(14),fr(19)) and f<s0+8: i=screen(i,sz(k-1,s0-1)*(1-(f-s0)/8)**1.4*.6)
    if s0==fr(60) and f<s0+9: i=screen(i,sz(k-1,s0-1)*(1-(f-s0)/9)*.5)
    if s0==fr(80) and f<s0+8: i=screen(i,sz(k-1,s0-1)*(1-(f-s0)/8)*.5)
    if s0==fr(42): i=flare(i,.52,.40,.30*np.exp(-(f-s0)/4.)+.10,farbe=(.40,.72,1.),geist=.3)
    if s0==fr(86): i=i*min(1,(f-s0)/6+.2)
    g=next((v for q,v in GEIST.items() if fr(q)==s0),None)
    if g: i=geist(i,k,f,*g)
    if f in OF and f not in(s0,s1-1): i=eineinzig(i,OF[f],f)
    if f in VOR: i=expo(radial(schnipsel(VOR[f],.4),.12),.5)
    if f<fr(3): i=anfang(i,f)
    # Uebergang am Szenenende / Szenenanfang
    st=next((q for q in U if fr(q)==s1),None)
    if st is not None and s1-f<=U[st][1]:
        art,v,n,w=U[st]; p=1-(s1-f-1)/v if v>1 else 1.   # 0..1 zum Schnitt hin
        if art=='whip': c,s_=np.cos(np.radians(w)),np.sin(np.radians(w)); i=dirblur(tf(i,1.04+.10*p,0,.16*p*p*c,-.16*p*p*s_),w,40+260*p*p)
        elif art=='radial': i=radial(drall(tf(i,1+.22*p*p),0,.55*p*p,R=.45),.25+.5*p,scharf=.12)
        elif art=='ws': i=mix(expo(i,3.2),WHITE,.55) if s1-f==2 else i*0
        elif art=='grau': i=con(gr(radial(i,.10+.45*p,scharf=.10)),1.25) if p<1 else 1-gr(radial(i,.8,scharf=.10))*.92
        elif art=='zieh': i=expo(i,1.)
        elif art=='hin': i=hinein(i,lichtpunkt(sz(k,s1-1)),1-(s1-f-1)/v*.92-.08*(s1-f>1),[[.98,.98,.96],[.55,.86,1.]][w])
        elif art=='wirbel': i=wirbel(i,sz(k+1,s1),(v-(s1-f)+1)/(v+n),w,st)
        elif art=='form': i=form(k,f,k+1,s1,(v-(s1-f)+1)/(v+n),st)
        elif art=='licht': i=lichtrein(i,1-p)*(1-p)
        elif art=='fremd':
            c,s_=np.cos(np.radians(w)),np.sin(np.radians(w)); r=s1-f
            if r<=2: i=schnipsel(FREMD[st][2-r],.45)
            i=dirblur(tf(i,1.06+.10*p,0,.10*p*p*c,-.10*p*p*s_),w,60+330*p*p)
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
        if art=='whip': c,s_=np.cos(np.radians(w)),np.sin(np.radians(w)); i=dirblur(tf(i,1.04+.10*p,0,-.13*p*p*c,.13*p*p*s_),w,30+230*p*p)
        elif art=='radial': i=radial(drall(tf(i,1+.16*p*p),0,-.5*p*p,R=.45),.55*p,scharf=.12)
        elif art=='ws': i=lichtrein(expo(i,.9*p),[.30,.62,.85,.95,1.][min(4,f-s0)])
        elif art=='licht': i=lichtrein(i,[.30,.58,.80,.94][f-s0])
        elif art=='grau': i=radial(mix(expo(i,1.5*p),con(gr(i),1.3),p>.99),.5*p*p,scharf=.12)
        elif art=='zieh': i=zieh(i,p,st)
        elif art=='hin': i=hinein(i,lichtpunkt(sz(k,s0)),p**1.7*.92,[[.98,.98,.96],[.55,.86,1.]][w])
        elif art=='wirbel': i=wirbel(sz(k-1,s0-1),i,(v+f-s0+1)/(v+n),w,st)
        elif art=='form': i=form(k-1,s0-1,k,f,(v+f-s0+1)/(v+n),st)
        elif art=='fremd': c,s_=np.cos(np.radians(w)),np.sin(np.radians(w)); i=dirblur(tf(i,1.04+.12*p,0,-.13*p*p*c,.13*p*p*s_),w,20+230*p*p)
        elif art=='rolle': i=rolle([schnipsel('TASCHE'),i],1-.30*p*p*p,150*p*p)
        elif art=='blitz': j=expo(i,2.6*p*p); i=radial(mix(j,np.repeat(lum(j)[...,None],3,2),.35*p),.35*p)
        elif art=='schlag': i=radial(expo(i,3.2*p*p),.5*p)
        elif art=='weiss': i=mix(expo(i,2.2*p),WHITE,.85*p**2)
        elif art=='sort': i=sortieren(i,w,.06,.7,seed=f,lang=700,zahn=220,zf=1.6)
        elif art=='zug': i=zug(i,90,W*.5,H*.45,f=.4,zahn=(0,220),seed=st)
    if s0==fr(3): a=f-s0; i=radial(expo(i,2.9*np.exp(-a/1.5)),.55*np.exp(-a/2.2)) if a<8 else i
    x,y,r,z=beben(f,HITS,1.15)
    if fr(42)<=f<fr(56): g=np.random.default_rng(f); x+=g.normal(0,.0022); y+=g.normal(0,.0022); z+=.008
    leise=1-sm(f,fr(74),fr(86)); x,y,r,z=x*leise,y*leise,r*leise,z*leise
    if abs(x)+abs(y)+abs(r)+z>2e-4: i=tf(i,1+z*1.6,r,x,y)
    h=max([v*np.exp(-(f-a)/1.7) for a,v in HITS.items() if 0<=f-a<6],default=0); i=expo(i,.55*h)
    if h>.35: d=int(round(h*5)); i=np.pad(i,((0,0),(d,d),(0,0)),'edge'); i=np.dstack([i[:,:-2*d,0],i[:,d:-d,1],i[:,2*d:,2]])
    i=name(text(i,f),f)
    if f>=N-9: i=i*max(0,(N-1-f)/9)**1.1
    return np.clip(i,0,1)
def render(f): i=frame(f); return (np.clip(film(i.astype(np.float32),f,grain=.058 if S[welche(f)][9][:2]=='sw' else .036,hal=.22,vig=.26),0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    L=range(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)==3 else [int(x) for x in sys.argv[2:]]
    for f in L: cv2.imwrite(f'{HERE}/fr/{f:04d}.png',render(f))
