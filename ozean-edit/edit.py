"""Cool like the ocean: Mode-/Natur-Edit im Hochformat auf dem 146-BPM-Beat.  python3 edit.py a b  -> Bilder a..b-1 in fr/"""
import sys,cv2,numpy as np,os
from fx import *
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); FPS=30; N=576; T0,DT=.12,.2048
fr=lambda k:int((T0+DT*k)*FPS+.1)       # Rasterpunkt -> Bild
BASS={3:1.3,5:.8,6:.8,10:.75,14:1.15,16:.9,19:1.,21:.6,22:.7,26:.8,30:.8,32:.8,35:.7,38:.8,42:1.1,44:1.1,46:.7,48:1.15,51:.9,53:.7,56:1.,58:.7,62:.7,64:1.,67:.8,70:.7,74:.6,78:.7,80:.7,83:.5}
HITS={fr(k):v for k,v in BASS.items()}
# Szene: (von,bis, Clip, Quellbild von, bis, Zoom von, bis, Mitte x (oder von,bis), y, Farbe, Tempo-Kurve)
S=[(-1,3,'FM',312,316,1.2,1.2,.45,.4,'sw',1),
(3,5,'FM',312,328,1.42,1.26,.45,.30,'sw',1.3),(5,6,'ROC',60,110,1.10,1.22,.50,.45,'meer',1),
(6,10,'FM',44,104,1.42,1.16,(.395,.585),.52,'sw',1.5),(10,14,'FM',765,811,1.06,1.20,(.805,.80),.42,'doppelmeer',1.5),
(14,16,'DRO',60,230,1.55,1.22,(.50,.47),.60,'meer',1.8),(16,19,'UWS',10,170,1.05,1.22,.60,.50,'meer',1.5),(19,22,'SEG',20,140,1.65,1.25,.265,.40,'meer',1.8),
(22,26,'TIE',62,118,1.04,1.16,(.50,.62),.5,'sw',1.6),(26,30,'FM',1172,1206,1.30,1.12,.555,.36,'doppelsee',1.5),
(30,32,'STA',30,110,1.35,1.12,.50,.55,'sw',1.6),(32,35,'CAR',34,110,1.0,1.12,.86,.5,'sw',1.6),(35,38,'WME',48,96,1.14,1.02,(.60,.56),.45,'sw',1.5),
(38,42,'MAT',62,133,1.34,1.06,(.36,.40),.62,'glut',1),(42,44,'MAT',138,176,1.12,1.22,(.36,.48),.42,'glut',.9),
(44,48,'FM',996,1013,1.06,1.20,.62,.40,'doppelfeuer',1.5),(48,51,'WOO',20,190,1.25,1.05,.56,.45,'glut',1.4),
(51,53,'RIN',6,60,1.30,1.12,.44,.40,'sw',1.6),(53,56,'KAM',30,170,1.05,1.75,.545,.55,'glut',1),
(56,60,'PAA',20,175,1.12,1.45,(.485,.475),.52,'abend',1.8),(60,64,'GOL',60,260,1.22,1.05,.50,.45,'abend',1.6),
(64,67,'CAR',250,340,1.02,1.16,.42,.5,'sw',1.6),(67,70,'FM',1219,1237,1.26,1.10,.525,.36,'doppelgold',1.5),
(70,74,'MON',40,220,1.05,1.30,.71,.55,'nacht',1.6),(74,80,'FM',638,664,1.30,1.02,.545,.42,'spiegel',1.2),
(80,83,'FLU',40,170,1.30,1.05,.50,.5,'nacht',1.5),(83,86,'BRU',4,46,1.02,1.15,.50,.5,'tinte',1.),(86,99,'RAU',165,280,1.05,1.2,.55,.5,'rauch',1.)]
S=[(max(0,fr(a)) if a>=0 else 0,min(N,fr(b)),*r) for a,b,*r in S]
_v={}
def roh(n,q):          # Quellbild q (Kommazahl) als uint8, Zwischenspeicher je Clip
    if n not in _v: _v[n]=[cv2.VideoCapture(f'{HERE}/cl_/{n}.mp4'),-1,{}]
    c,p,D=_v[n]; q=int(max(0,min(q,c.get(7)-2)))
    if q in D: return D[q]
    if q<p or q>p+60 or p<0: c.set(1,q); p=q-1
    while p<q: ok,i=c.read(); p+=1
    if not ok: i=D[max(D)] if D else np.zeros((1080,1920,3),np.uint8)
    if len(D)>8: D.pop(next(iter(D)))
    D[q]=i; _v[n][1]=p; return i
def kurve(t,p): return 1-(1-min(max(t,0),1))**p      # Tempo: schnell rein, weich ausrollen
def bild(k,f,n=None):
    a,b,clip,q0,q1,z0,z1,cx,cy,art,p=S[k]; t=(f-a)/max(1,b-a); cx=cx if np.isscalar(cx) else cx[0]+(cx[1]-cx[0])*kurve(t,p); u=kurve(t,p); u2=kurve(t+.5/(b-a),p); m=[q0+(q1-q0)*(u+(u2-u)*x) for x in(0,.15,.3,.45,.6,.75)]
    ms=sorted({int(x) for x in m}) ; h,w=roh(clip,ms[0]).shape[:2]; z=z0+(z1-z0)*kurve(t,max(p,1.4)); ch=min(h,w*H/W)/z; cw=ch*W/H; x0=np.clip(w*cx-cw/2,0,w-cw); y0=np.clip(h*cy-ch/2,0,h-ch); M=np.float32([[W/cw,0,-x0*W/cw],[0,H/ch,-y0*H/ch]]); o=0
    for q in ms: o=o+cv2.warpAffine(roh(clip,q),M,(W,H),flags=cv2.INTER_CUBIC if W/cw>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)/255
    return np.clip(o/len(ms),0,1)
# Tonwerte je Szene: Schwarz- und Weisspunkt aus mehreren Bildern der Szene, damit nichts pumpt
_p={}
def punkte(k):
    if k not in _p:
        a,b=S[k][:2]; L=np.concatenate([lum(cv2.resize(bild(k,f),(108,192),interpolation=cv2.INTER_AREA)).ravel() for f in np.linspace(a,b-1,4)]); lo,hi=np.percentile(L,[1.,99.6]); _p[k]=(min(lo,.35)*.8,max(hi,lo+.35))
    return _p[k]
PX=[0,.18,.42,.66,.88,1.]
PM=np.float32([[.018,.010,.004],[.20,.085,.018],[.56,.30,.085],[.86,.60,.28],[.97,.89,.76],[1,.985,.965]])      # Meer: tiefes Blau
PF=np.float32([[.006,.004,.012],[.012,.03,.20],[.02,.15,.74],[.07,.46,.98],[.55,.86,1.],[.94,.99,1.]])          # Feuer
PA=np.float32([[.012,.010,.020],[.035,.06,.19],[.09,.25,.66],[.26,.56,.95],[.68,.87,1.],[.95,.985,1.]])         # Abendsonne, weicher
PN=np.float32([[.020,.010,.006],[.15,.065,.022],[.40,.205,.085],[.68,.46,.27],[.90,.79,.66],[1,.975,.945]])     # Nacht: gedaempftes Blau
def pal(l,P): return np.dstack([np.interp(l,PX,P[:,c]) for c in range(3)]).astype(np.float32)
KONTR=dict(ROC=1.15,DRO=1.35,UWS=1.25,SEG=1.2,TIE=1.15,STA=1.2,CAR=1.1,FOR=1.15,GOL=1.2,MON=1.2,FLU=1.3,FM=1.06)
GAMMA=dict(DRO=1.6,UWS=.62,SEG=.78)
NEBEN=dict(doppelmeer=('LAV',20,1.35,PM,1.1),doppelsee=('UWS',300,1.2,PM,1.0),doppelfeuer=('WOO',150,1.7,PF,.72),doppelgold=('GOL',20,1.6,PA,1.0))
def ton(i,k,g=1.12):
    lo,hi=punkte(k); l=np.clip(lum(np.clip((i-lo)/(hi-lo),0,1.15)),0,1); return np.clip((l-.5)*KONTR.get(S[k][2],1.18)+.47,0,1)**g
def lage(k,f):          # gleicher Ausschnitt wie in bild(), als Abbildung von 1920x1080 auf das Zielbild
    a,b,clip,q0,q1,z0,z1,cx,cy,art,p=S[k]; t=(f-a)/max(1,b-a); cx=cx if np.isscalar(cx) else cx[0]+(cx[1]-cx[0])*kurve(t,p); z=z0+(z1-z0)*kurve(t,max(p,1.4)); h,w=1080,1920; ch=min(h,w*H/W)/z; cw=ch*W/H; x0=np.clip(w*cx-cw/2,0,w-cw); y0=np.clip(h*cy-ch/2,0,h-ch); return q0+(q1-q0)*kurve(t,p),np.float32([[W/cw,0,-x0*W/cw],[0,H/ch,-y0*H/ch]])
def person(k,f):
    q,M=lage(k,f); e=int(round((q+.3)/2)*2); m=None
    while m is None: m=cv2.imread(f'{HERE}/ma/{e:04d}.png',0); e-=2
    m=cv2.resize(m,(1920,1080),interpolation=cv2.INTER_CUBIC); m=cv2.warpAffine(m,M,(W,H)).astype(np.float32)/255; return np.clip(cv2.GaussianBlur(m,(0,0),2.2)*1.25-.12,0,1)
def neben(k,f):        # zweites Bild fuer die Doppelbelichtung, laeuft in eigener Zeit mit
    n,q,v,P,st=NEBEN[S[k][9]]; j=roh(n,q+(f-S[k][0])*v).astype(np.float32)/255; h,w=j.shape[:2]; cw=h*W/H; x=(w-cw)/2; z=W/cw*1.08; j=cv2.warpAffine(j,np.float32([[z,0,-x*z-W*.04],[0,z,-H*.04]]),(W,H),flags=cv2.INTER_LINEAR); l=lum(j); return pal(np.clip((l-.10)*1.35*st,0,1),P)
def farbe(i,k,f=0):    # Farbregel: Mode ist schwarz-weiss. Farbe haben nur Meer (blau), Feuer und Sonne (orange) und der Name (rot)
    art=S[k][9]; g=ton(i,k); bw=np.repeat(g[...,None],3,2)*np.float32([1.025,1.,.98])
    if art=='meer': return pal(ton(i,k,GAMMA.get(S[k][2],.95)),PM)
    if art=='nacht': return pal(ton(i,k,1.2)*.9,PN)
    if art=='rauch': return pal(ton(i,k,1.3)*.62,PN)
    if art=='glut': return pal(g**1.05,PF)
    if art=='abend': return pal(ton(i,k,1.05),PA)
    if art=='warm': return mix(pal(g,PA),np.clip(sat(i,1.05),0,1),.25)
    if art=='tinte': return pal(np.clip(1.02-ton(i,k,.8)*1.25,0,1),PN)
    if art=='spiegel': return mix(bw,pal(g,PN),.75)
    if art.startswith('doppel'):   # Natur laeuft hinter der Person und nur leicht durch die Kleidung, das Gesicht bleibt klar
        n=neben(k,f); t=float(sm(f-S[k][0],-2,5)); m=person(k,f); m=np.repeat(m[...,None],3,2); dunkel=1-sm(blur(g,10),.10,.42)[...,None]
        hinten=screen(bw*(1-.55*t),n*t); vorn=screen(bw,n*dunkel*.20*t*sm(YY,H*.42,H*.62)[...,None]); return np.clip(hinten*(1-m)+vorn*m,0,1)
    return bw
def sz(k,f):
    i=farbe(bild(k,f),k,f)
    if S[k][9]=='spiegel': m=sm(XX,W*.5-1,W*.5+1)[...,None]; i=i*(1-m)+i[:,::-1]*m       # getaeuscht: links und rechts dieselbe Person
    return i
def welche(f): return next(k for k,s in enumerate(S) if s[0]<=f<s[1])
K={S[i][0]:i for i in range(len(S))}
I=lambda st:K[max(0,fr(st)) if st>=0 else 0]
# ---- Uebergaenge: an Schnitt st: (Art, Bilder davor, Bilder danach, Winkel) ----
U={5:('radial',1,2,0),6:('ws',2,4,0),10:('luma',4,0,0),14:('whip',2,3,90),16:('zieh',1,3,0),19:('fremd',3,3,12),22:('ws',2,4,0),26:('grau',2,3,0),30:('whip',2,3,60),32:('radial',1,3,0),35:('rolle',4,3,0),38:('luma',4,0,0),
42:('schlag',2,4,90),44:('luma',4,0,0),48:('ws',2,4,0),51:('fremd',3,3,150),53:('zieh',1,2,0),56:('weiss',5,5,0),60:('luma',5,0,0),64:('whip',2,3,0),67:('grau',2,3,0),70:('whip',2,3,90),74:('luma',5,0,0),80:('fremd',3,3,90),83:('luma',4,0,0),86:('sort',3,0,90)}
FREMD={19:(16,3),51:(32,22),80:(70,3)}                   # welche Szenen im Wischer kurz durchblitzen
VOR={9:14,25:30,41:48,55:60,63:67}                       # Rasterpunkt: naechste Szene blitzt ein Bild lang vor
VOR={fr(k):v for k,v in VOR.items()}
# ---- Ein-Bild-Effekte auf den hellen Schlaegen ----
OF={4:'sort0',7:'neg',8:'sort90',12:'radial',15:'sort90',18:'radial',21:'sort0',23:'neg',24:'sort90',27:'radial',29:'neg',33:'radial',34:'sort90',36:'neg',37:'sort90',45:'neg',47:'radial',50:'radial',52:'sort90',57:'sort0',59:'radial',61:'neg',65:'neg',66:'sort90',69:'neg',72:'sort0',76:'sort90',82:'radial'}
OF={fr(k):v for k,v in OF.items()}
# ---- Text: winzig, weiss, Bildmitte, Wort fuer Wort (Stil wie im ersten Video) ----
FO=ImageFont.truetype(HERE+'/Cabin.ttf',300)
try: FO.set_variation_by_axes([100,700])
except Exception: pass
# Gesang gemessen an der getrennten Stimme: (Wort, erstes Bild, Hoehe in Pixeln), je Zeile; letztes Bild der Zeile
ZEILEN=[([[('COOL',63,36),('LIKE',82,26)],[('THE',102,26),('OCEAN',107,46)]],131,'blau'),([[('BURNED',260,42),('LIKE',279,26)],[('A',303,26),('SUMMER',309,32),('HOME',333,46)]],347,'rot'),([[('FOOLED',454,40),('BY',481,26)],[('THE',496,26),('NOTION',500,44)]],526,'nacht')]
_w={}
def rohwort(w,h):
    im=Image.new('L',(2300,500),0); ImageDraw.Draw(im).text((60,60),w,font=FO,fill=255,stroke_width=12,stroke_fill=255); a=np.array(im.crop(im.getbbox())); a=cv2.GaussianBlur(a,(0,0),5); s=h/a.shape[0]; return np.clip((cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA).astype(np.float32)/255-.5)*1.9+.5,0,1)
def setzen(z):         # jede Zeile mittig, Woerter stehen von Anfang an auf ihrem endgueltigen Platz
    if z not in _w:
        D={}; y=H*.478
        for r,reihe in enumerate(ZEILEN[z][0]):
            A=[rohwort(w,h) for w,_,h in reihe]; x=W/2-(sum(a.shape[1] for a in A)+15*(len(A)-1))/2+(-14 if r==0 else 10)
            for (w,_,h),a in zip(reihe,A): m=np.zeros((H,W),np.float32); X,Y=int(x),int(y-a.shape[0]); m[Y:Y+a.shape[0],X:X+a.shape[1]]=a; D[w]=m; x+=a.shape[1]+15
            y+=max(h for _,_,h in ZEILEN[z][0][min(r+1,1)])+11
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
    if ende: b,a,hell=236,f-fr(86)-4,(0,1,5,14)
    else:
        n=next((n for n in NAME if fr(n[0])<=f<fr(n[1])),None)
        if n is None: return i
        a=f-fr(n[0]); b,hell=190,(0,3,4,9)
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
def schnipsel(st,q=.5): k=I(st); s=S[k]; return sz(k,int(s[0]+q*(s[1]-s[0])))
def lumarein(a,b,p):   # helle Stellen von b kommen zuerst durch (a = altes Bild)
    l=blur(lum(b),6); t=1.05-p*1.35; m=sm(l,t-.18,t+.22)[...,None]; return a*(1-m)+screen(a*(1-p),b)*m
def eineinzig(i,art,f):
    if art=='neg': return np.repeat((1-lum(i))[...,None],3,2)*.94
    if art=='mini': return minimax(i,19)
    if art=='radial': return radial(i,.42,scharf=.10)
    w=int(art[4:]); return sortieren(i,w,.10,.62,seed=f,lang=520,zahn=160,zf=1.6)
# ---- Anfang: Bilder aus dem ganzen Video blitzen durch, dann kurz dunkel, dann zuendet es ----
def anfang(i,f):
    A=[(0,16,.5,0),(1,16,.6,0),(2,26,.4,25),(3,26,.5,8),(4,26,.55,8),(5,14,.3,60),(6,22,.5,90),(7,22,.52,90),(8,48,.6,90),(9,44,.5,0),(10,44,.55,0),(11,56,.3,150),(12,32,.4,150),(13,6,.7,8),(14,6,.75,8)]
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
    if f in OF and f not in(s0,s1-1): i=eineinzig(i,OF[f],f)
    if f in VOR: i=expo(radial(schnipsel(VOR[f],.4),.12),.5)
    if f<fr(3): i=anfang(i,f)
    # Uebergang am Szenenende / Szenenanfang
    st=next((q for q in U if fr(q)==s1),None)
    if st is not None and s1-f<=U[st][1]:
        art,v,n,w=U[st]; p=1-(s1-f-1)/v if v>1 else 1.   # 0..1 zum Schnitt hin
        if art=='whip': c,s_=np.cos(np.radians(w)),np.sin(np.radians(w)); i=dirblur(tf(i,1.04+.10*p,0,.16*p*p*c,-.16*p*p*s_),w,40+260*p*p)
        elif art=='radial': i=radial(tf(i,1+.22*p*p),.25+.5*p,scharf=.12)
        elif art=='ws': i=mix(expo(i,3.2),WHITE,.55) if s1-f==2 else i*0
        elif art=='grau': i=con(gr(radial(i,.10+.45*p,scharf=.10)),1.25) if p<1 else 1-gr(radial(i,.8,scharf=.10))*.92
        elif art=='zieh': i=expo(i,1.)
        elif art=='licht': i=lichtrein(i,1-p)*(1-p)
        elif art=='fremd':
            c,s_=np.cos(np.radians(w)),np.sin(np.radians(w)); r=s1-f
            if r<=2: i=schnipsel(FREMD[st][2-r],.45)
            i=dirblur(tf(i,1.06+.10*p,0,.10*p*p*c,-.10*p*p*s_),w,60+330*p*p)
        elif art=='rolle': i=rolle([i,schnipsel(16,.4),schnipsel(22),schnipsel(56),schnipsel(32)],[.35,1.25,2.3,3.4][v-(s1-f)],[70,150,190,170][v-(s1-f)])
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
        elif art=='radial': i=radial(tf(i,1+.16*p*p),.55*p,scharf=.12)
        elif art=='ws': i=lichtrein(expo(i,.9*p),[.30,.62,.85,.95,1.][min(4,f-s0)])
        elif art=='licht': i=lichtrein(i,[.30,.58,.80,.94][f-s0])
        elif art=='grau': i=radial(mix(expo(i,1.5*p),con(gr(i),1.3),p>.99),.5*p*p,scharf=.12)
        elif art=='zieh': i=zieh(i,p,st)
        elif art=='fremd': c,s_=np.cos(np.radians(w)),np.sin(np.radians(w)); i=dirblur(tf(i,1.04+.12*p,0,-.13*p*p*c,.13*p*p*s_),w,20+230*p*p)
        elif art=='rolle': i=rolle([schnipsel(32),i],1-.30*p*p*p,150*p*p)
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
def render(f): i=frame(f); return (np.clip(film(i.astype(np.float32),f,grain=.042,hal=.22,vig=.26),0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    L=range(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)==3 else [int(x) for x in sys.argv[2:]]
    for f in L: cv2.imwrite(f'{HERE}/fr/{f:04d}.png',render(f))
