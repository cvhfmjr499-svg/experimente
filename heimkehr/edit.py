"""Heimkehr: Edit auf 146-BPM-Beat aus gemeinfreien NASA-Aufnahmen.  python3 edit.py a b  -> Bilder a..b-1 in fr/"""
import sys,cv2,numpy as np,os
from fx import *
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); FPS=30; N=430; T0,DT=.12,.2048
fr=lambda k:int((T0+DT*k)*FPS+.1)       # Rasterpunkt -> Bild
BASS={3:1.35,5:.9,6:.8,10:.75,14:1.2,16:.9,19:1.1,21:.6,22:.7,26:.8,30:.9,32:.8,35:.7,38:.8,42:.7,44:1.2,46:.7,48:1.15,51:1.,52:.8,53:.9,56:1.1,58:.8,62:1.,64:.7,67:1.,69:.8}
HITS={fr(k):v for k,v in BASS.items()}
# Szene: (von,bis, Clip, Quellbild von, bis, Zoom von, bis, Mitte x, y, Farbe, Tempo-Kurve)
S=[(-1,3,'PAD',0,24,1.62,1.50,.47,.46,'sw',1),(3,5,'IGN',146,239,1.32,1.18,.43,.60,'feuer',1.3),(5,6,'BOO',62,104,1.36,1.24,.42,.60,'feuer',1),
(6,10,'PLU',116,268,1.32,1.06,.45,.5,'feuer',2.2),(10,11,'TOW',122,164,1.24,1.16,.42,.5,'feuer',1.5),(11,14,'CRO',228,300,1.10,1.24,.52,.5,'sw',1),
(14,16,'ROC',168,329,1.55,1.30,.47,.42,'feuer',1.8),(16,17,'HOR',190,270,1.42,1.18,.36,.5,'feuer',1.6),(17,19,'SEP',150,280,3.0,2.5,.49,.5,'glut',1),
(19,22,'OZ',4,100,1.62,1.36,.30,.42,'blau',2.),(22,26,'SUN',60,400,1.10,1.28,.55,.55,'blau',1.6),(26,30,'AST',108,228,1.55,1.18,.47,.45,'blau',2.2),
(30,32,'CUP',0,330,1.05,1.32,.50,.49,'blau',1.4),(32,35,'AU2',250,418,1.22,1.05,.52,.55,'aurora',1.6),(35,38,'MOO',250,659,1.22,1.05,.60,.5,'sw',1.6),
(38,42,'SOL',60,410,1.05,1.30,.58,.5,'glut',1.8),(42,44,'HEL',44,72,1.50,1.18,.42,.5,'blau',2.),(44,46,'MOD',74,158,1.18,1.42,.60,.5,'sw',1.3),
(46,48,'HZ',150,215,1.25,1.12,.52,.55,'blau',1.4),(48,51,'PL1',210,475,1.12,1.40,.50,.42,'glut',1.),(51,52,'PL2',60,230,1.15,1.3,.45,.45,'glut',1),(52,53,'PL2',230,330,1.5,1.35,.45,.3,'glut',1),
(53,56,'PL2',330,655,1.12,1.75,.42,.36,'glut',.8),(56,58,'CH1',300,419,1.60,1.22,.45,.42,'beide',1.8),(58,62,'CH2',0,230,1.45,1.16,.44,.42,'beide',1.8),
(62,64,'SPL',88,150,1.10,1.25,.50,.5,'meer',1.),(64,67,'W236',20,149,1.05,1.02,.5,.474,'beide',1.8),(67,71,'W243',0,60,1.10,1.06,.50,.46,'beide',1.6)]
S=[(max(0,fr(a)) if a>=0 else 0,min(N,fr(b)),*r) for a,b,*r in S]
_v={}
def roh(n,q):          # Quellbild q (Kommazahl) als uint8, Zwischenspeicher je Clip
    if n not in _v: _v[n]=[cv2.VideoCapture(f'{HERE}/cl/{n}.mp4'),-1,{}]
    c,p,D=_v[n]; q=int(max(0,min(q,c.get(7)-2)))
    if q in D: return D[q]
    if q<p or q>p+60 or p<0: c.set(1,q); p=q-1
    while p<q: ok,i=c.read(); p+=1
    if not ok: i=D[max(D)] if D else np.zeros((1080,1920,3),np.uint8)
    if len(D)>8: D.pop(next(iter(D)))
    D[q]=i; _v[n][1]=p; return i
def kurve(t,p): return 1-(1-min(max(t,0),1))**p      # Tempo: schnell rein, weich ausrollen
def bild(k,f,n=None):
    a,b,clip,q0,q1,z0,z1,cx,cy,art,p=S[k]; t=(f-a)/max(1,b-a); u=kurve(t,p); u2=kurve(t+.5/(b-a),p); m=[q0+(q1-q0)*(u+(u2-u)*x) for x in(0,.33,.66)]
    ms=sorted({int(x) for x in m}) ; h,w=roh(clip,ms[0]).shape[:2]; z=z0+(z1-z0)*kurve(t,max(p,1.4)); ch=min(h,w*H/W)/z; cw=ch*W/H; x0=np.clip(w*cx-cw/2,0,w-cw); y0=np.clip(h*cy-ch/2,0,h-ch); M=np.float32([[W/cw,0,-x0*W/cw],[0,H/ch,-y0*H/ch]]); o=0
    for q in ms: o=o+cv2.warpAffine(roh(clip,q),M,(W,H),flags=cv2.INTER_CUBIC if W/cw>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)/255
    return np.clip(o/len(ms),0,1)
# Tonwerte je Szene: Schwarz- und Weisspunkt aus mehreren Bildern der Szene, damit nichts pumpt
_p={}
def punkte(k):
    if k not in _p:
        a,b=S[k][:2]; L=np.concatenate([lum(cv2.resize(bild(k,f),(180,135),interpolation=cv2.INTER_AREA)).ravel() for f in np.linspace(a,b-1,4)]); lo,hi=np.percentile(L,[1.5,99.6]); _p[k]=(min(lo,.42)*(.45 if S[k][9] in('beide','meer') else 1),max(hi,lo+.35))
    return _p[k]
PF=np.float32([[0,0,0],[.015,.03,.20],[.02,.16,.78],[.08,.50,1.],[.62,.90,1.],[1,1,1]]); PB=np.float32([[.012,.006,.002],[.20,.085,.015],[.55,.27,.05],[.90,.55,.16],[1.,.88,.62],[1,1,1]]); PX=[0,.18,.42,.66,.88,1.]
def pal(l,P): return np.dstack([np.interp(l,PX,P[:,c]) for c in range(3)]).astype(np.float32)
KONTR=dict(PAD=1.25,CRO=1.35,OZ=1.15,MOO=1.2,CH1=1.15,CH2=1.12,SPL=1.2,W236=1.05,W243=1.05,HZ=1.2)
def farbe(i,k):        # Farbregel: alles schwarz-weiss, nur Feuer bleibt orange, nur Ozean bleibt blau
    art=S[k][9]; lo,hi=punkte(k); j=np.clip((i-lo)/(hi-lo),0,1.15); l=np.clip(lum(j),0,1); l=np.clip((l-.5)*KONTR.get(S[k][2],1.18)+.46,0,1); g=l**1.12; bw=np.repeat(g[...,None],3,2)*np.float32([1.02,1.,.985])
    B,R=i[...,0],i[...,2]; w=cv2.GaussianBlur(R-B,(0,0),2.5)
    if art=='sw': return bw
    if art=='glut': return pal(g**1.05,PF)
    if art=='aurora': return pal(np.clip(g*1.1,0,1),PB)
    if art=='meer': return pal(g**.9,PB)
    o=pal(np.clip(g**.80,0,1),PB) if art=='beide' else bw
    if S[k][2]=='AST': w=w+.10
    if art=='blau': m=sm(-w,.02,.10)[...,None]; o=mix(o,pal(g**.95,PB),m)
    if art in('feuer','beide'): m=sm(w,.045,.17)[...,None]*(1 if art=='feuer' else .95); o=mix(o,pal(np.clip(g**.85*1.05,0,1),PF),m)
    return o
def sz(k,f): return farbe(bild(k,f),k)
def welche(f): return next(k for k,s in enumerate(S) if s[0]<=f<s[1])
K={S[i][0]:i for i in range(len(S))}
I=lambda st:K[max(0,fr(st)) if st>=0 else 0]
# ---- Uebergaenge: an Schnitt st: (Art, Bilder davor, Bilder danach, Winkel) ----
U={5:('radial',1,2,0),6:('blitz',0,3,0),10:('whip',2,3,90),11:('luma',2,0,0),14:('whip',2,3,78),16:('whip',3,3,0),17:('radial',1,2,0),19:('schwarz',2,0,0),22:('luma',4,0,0),26:('whip',3,3,12),30:('radial',2,3,0),32:('luma',4,0,0),
35:('whip',3,3,0),38:('luma',4,0,0),42:('sort',2,1,25),44:('blitz',1,3,0),46:('whip',2,3,8),48:('blitz',1,3,0),51:('sort',1,1,90),52:('radial',1,2,0),53:('whip',1,2,60),56:('weiss',5,5,0),58:('whip',3,3,150),62:('schlag',2,4,90),64:('luma',3,0,0),67:('radial',2,3,0)}
# ---- Ein-Bild-Effekte auf den hellen Schlaegen ----
OF={7:'sort90',9:'mini',15:'sort90',23:'mini',25:'sort0',27:'neg',29:'radial',31:'radial',33:'sort90',37:'neg',39:'mini',41:'sort25',43:'radial',45:'neg',47:'sort0',49:'mini',50:'neg',57:'radial',59:'sort90',61:'neg',65:'mini'}
OF={fr(k):v for k,v in OF.items()}
FO=ImageFont.truetype(HERE+'/Cabin.ttf',620)
try: FO.set_variation_by_axes([700,85])
except Exception: pass
_z={}
def zahl(i,f):
    k=max([q for q in(0,1,2) if fr(q)<=f],default=-1)
    if k<0 or f>=fr(3): return i
    if k not in _z: im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); d.text((W/2,H*.47),str(3-k),font=FO,fill=255,anchor='mm'); _z[k]=np.asarray(im,np.float32)[...,None]/255
    a=f-fr(k); m=tf(_z[k][...,0],1.16-.10*raus(a,1.6)-.0)[...,None]; m=dirblur(np.repeat(m,3,2),90,60*np.exp(-a/1.)) if a<2 else m; h=(1. if a>0 else .6)*(1-.25*sm(a,2,6)); return i*(1-m*h)+(1-i)*m*h
def lumarein(a,b,p):   # helle Stellen von b kommen zuerst durch (a = altes Bild)
    l=blur(lum(b),6); t=1.05-p*1.35; m=sm(l,t-.18,t+.22)[...,None]; return a*(1-m)+screen(a*(1-p),b)*m
def eineinzig(i,art,f):
    if art=='neg': return np.repeat((1-lum(i))[...,None],3,2)*.94
    if art=='mini': return minimax(i,19)
    if art=='radial': return radial(i,.42,scharf=.10)
    w=int(art[4:]); return sortieren(i,w,.10,.62,seed=f,lang=520,zahn=160,zf=1.6)
def frame(f):
    k=welche(f); s0,s1=S[k][:2]; i=sz(k,f)
    if s0==fr(11): # Zuschauer als Silhouetten vor der Rauchwolke
        p=sz(I(6),S[I(6)][1]-10+(f-s0)*.55); p=tf(p,1.25+.012*(f-s0),0,.02,-.02); l=sm(lum(i),.30,.62)[...,None]; i=p*l*(.80+.35*lum(i)[...,None])+np.float32([.012,.012,.014])*(1-l)
    q=(f-s0)/max(1,s1-s0)
    if s0==fr(26): i=tf(i,1.12,7-13*kurve(q,1.7),.02-.05*q,-.02+.03*q)      # schwerelos: dreht sich langsam
    if s0==fr(35): i=tf(i,1.10,-5+9*kurve(q,1.7),.02-.03*q,0)
    if s0==fr(26) and f<s0+9: i=screen(i,sz(I(22),s0-1)*(1-(f-s0)/9)**1.5*.8)
    if s0==fr(22): i=flare(i,.60-.0*(f-s0),.60,.35+.25*np.exp(-(f-s0)/5),farbe=(1.,.86,.66),geist=.55)
    if s0==fr(42): i=mix(i,screen(i,sz(I(38),s0-1)),max(0,1-(f-s0)/7)*.8)
    if s0==fr(64) and f<s0+8: i=screen(i,sz(I(62),s0-1)*(1-(f-s0)/8)*.7)
    if f in OF and f not in(s0,s1-1): i=eineinzig(i,OF[f],f)
    # Uebergang am Szenenende / Szenenanfang
    st=next((q for q in U if fr(q)==s1),None)
    if st is not None and s1-f<=U[st][1]:
        art,v,n,w=U[st]; p=1-(s1-f-1)/v if v>1 else 1.   # 0..1 zum Schnitt hin
        if art=='whip': c,s_=np.cos(np.radians(w)),np.sin(np.radians(w)); i=dirblur(tf(i,1.04+.10*p,0,.16*p*p*c,-.16*p*p*s_),w,40+260*p*p)
        elif art=='radial': i=radial(tf(i,1+.22*p*p),.25+.5*p,scharf=.12)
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
        elif art=='blitz': j=expo(i,2.6*p*p); i=radial(mix(j,np.repeat(lum(j)[...,None],3,2),.35*p),.35*p)
        elif art=='schlag': i=radial(expo(i,3.2*p*p),.5*p)
        elif art=='weiss': i=mix(expo(i,2.2*p),WHITE,.85*p**2)
        elif art=='sort': i=sortieren(i,w,.06,.7,seed=f,lang=700,zahn=220,zf=1.6)
        elif art=='zug': i=zug(i,90,W*.5,H*.45,f=.4,zahn=(0,220),seed=st)
    if s0==fr(3): a=f-s0; i=radial(expo(i,2.9*np.exp(-a/1.5)),.55*np.exp(-a/2.2)) if a<8 else i
    x,y,r,z=beben(f,HITS,1.15)
    if fr(48)<=f<fr(56): g=np.random.default_rng(f); e=.35+.65*(f-fr(48))/(fr(56)-fr(48)); x+=g.normal(0,.0055)*e; y+=g.normal(0,.0065)*e; r+=g.normal(0,.30)*e; z+=.02
    if fr(3)<=f<fr(12): g=np.random.default_rng(f); x+=g.normal(0,.0028); y+=g.normal(0,.0034); z+=.01
    if abs(x)+abs(y)+abs(r)+z>2e-4: i=tf(i,1+z*1.6,r,x,y)
    h=max([v*np.exp(-(f-a)/1.7) for a,v in HITS.items() if 0<=f-a<6],default=0); i=expo(i,.55*h)
    if h>.35: d=int(round(h*5)); i=np.pad(i,((0,0),(d,d),(0,0)),'edge'); i=np.dstack([i[:,:-2*d,0],i[:,d:-d,1],i[:,2*d:,2]])
    if f<fr(0): i=i*sm(f,-3,fr(0)+2)
    i=zahl(i,f)
    if f>=N-3: i=i*[.55,.18,0][f-(N-3)]
    return np.clip(i,0,1)
def render(f): i=frame(f); return (np.clip(film(i.astype(np.float32),f,grain=.036,hal=.22,vig=.20),0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    L=range(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)==3 else [int(x) for x in sys.argv[2:]]
    for f in L: cv2.imwrite(f'{HERE}/fr/{f:04d}.png',render(f))
