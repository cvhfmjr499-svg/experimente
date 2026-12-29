"""Saubere Uebergaenge: jeder ist eine einzige durchgehende Kurve, Hoehepunkt genau auf dem Schlag. Kein Vorblitzen, kein Flackern, keine Spiegelkanten.
wisch   alte und neue Szene haengen wie ein Filmstreifen aneinander, die Kamera schwenkt einmal durch
flick   dasselbe, kuerzer und schneller
licht   warmes Licht schwillt einmal an und wieder ab
dunkel  harter Schnitt ins Schwarze, die neue Szene taucht mit den Lichtern zuerst auf"""
import numpy as np,cv2
from scipy.interpolate import PchipInterpolator as PI
RAND=.06                                 # so viel echtes Bild gibt es neben dem Ausschnitt
LG=1+2*RAND
K={'wisch':PI([-6,-5,-4,-3,-2,-1,0,1,2,3,4,5,6,7,9],[0,0,.004,.022,.085,.27,.64,.86,.945,.976,.99,.996,.999,1,1]),
   'flick':PI([-6,-3,-2,-1,0,1,2,3,4,5,9],[0,0,.03,.19,.74,.945,.984,.995,.999,1,1])}
VON,BIS=-4,6
def streifen(alt,neu,w,art,d):           # alt und neu sind auf der Seite, an der sie sich beruehren, um RAND breiter
    q=w in(0,180); vorn=w in(0,270); a,b=(neu,alt) if vorn else (alt,neu); pano=np.concatenate([a,b],1 if q else 0); pano=np.clip(pano,0,1).astype(np.float32)**2.2
    H,W=(alt.shape[0],round(alt.shape[1]/(1+RAND))) if q else (round(alt.shape[0]/(1+RAND)),alt.shape[1]); n=W if q else H; L=pano.shape[1 if q else 0]-n
    p=float(K[art](d)); v=float(K[art](d+.5)-K[art](max(-6,d-.5)))*L; s=(1-p)*L if vorn else p*L
    k_=int(.10*n)|1; e_=a.shape[1 if q else 0]; u=np.exp(-((np.arange(pano.shape[1 if q else 0],dtype=np.float32)-e_)/(.055*n))**2); u=u[None,:,None] if q else u[:,None,None]; w_=pano      # Naht weich verlaufen lassen
    for _ in (0,1): w_=cv2.blur(w_,(k_,1) if q else (1,k_),borderType=cv2.BORDER_REPLICATE)
    pano=pano*(1-u)+w_*u
    b_=int(v*.55)|1
    if b_>=3:
        for _ in (0,1): pano=cv2.blur(pano,(b_,1) if q else (1,b_),borderType=cv2.BORDER_REPLICATE)
    M=np.float32([[1,0,-s],[0,1,0]] if q else [[1,0,0],[0,1,-s]]); return np.clip(cv2.warpAffine(pano,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),0,1)**(1/2.2)
LICHT={-6:.02,-5:.07,-4:.16,-3:.32,-2:.56,-1:.83,0:1.,1:.80,2:.60,3:.43,4:.30,5:.20,6:.13,7:.08,8:.04,9:.02}
def belichten(i,x): y=np.clip(i,0,1)**2.2*x; return (y/(1+y**4)**.25)**(1/2.2)
def licht(i,d,st=1.):                    # dunkle Bilder bekommen mehr, helle weniger, damit nichts ausbrennt
    s=LICHT.get(d,0)*st
    if s<=0: return i
    m=float((np.clip(i,0,1)**2.2).mean()); x=1+s*np.clip(1.15/max(m,.05)-1,1.9,7.5); o=belichten(i,x); H,W=i.shape[:2]
    y,xx=np.mgrid[0:H,0:W].astype(np.float32); g=np.exp(-(((xx/W-.86)/.62)**2+((y/H-.10)/.75)**2))[...,None]*np.float32([.30,.62,.95])*1.0*s
    return 1-(1-np.clip(o,0,1))*(1-g)
SCHWARZ=[.975,.96,.94,.91,.85,.74,.58,.40,.24,.12,.05,.02]      # Anteil des Bildes, der noch schwarz ist (nach dem Beispielvideo gemessen)
def dunkel(i,d):                         # harter Schnitt ins Schwarze, dann tauchen zuerst die Lichter auf und zuletzt die Schatten
    if d<0 or d>=len(SCHWARZ): return i
    l=cv2.GaussianBlur(cv2.cvtColor(np.clip(i,0,1).astype(np.float32),cv2.COLOR_BGR2GRAY),(0,0),1.5); s=float(np.quantile(l[::4,::4],SCHWARZ[int(d)])); m=np.clip((l-s*.93)/(.05+.35*s),0,1); return i*(m*m*(3-2*m))[...,None]
