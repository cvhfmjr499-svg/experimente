"""Looks aus den Referenzen. Bilder float32 BGR 0..1, m = Maske der Person 0..1, u = Sekunden seit Szenenbeginn"""
import cv2,numpy as np,os
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
W,H=1920,1080; HIER=os.path.dirname(os.path.abspath(__file__))
F=dict(rot=(24,16,214),gelb=(0,236,255),blau=(255,60,40),weiss=(255,255,255),schwarz=(0,0,0),gruen=(40,235,40),lila=(190,20,130),weinrot=(8,4,78))
farbe=lambda n:np.float32(F[n])/255
@lru_cache(64)
def schrift(text,gew=800,breit=62,gr=420):
    """Text als Alphamaske, eng beschnitten"""
    f=ImageFont.truetype(HIER+'/archivo.ttf',gr); f.set_variation_by_axes([gew,breit])
    b=f.getbbox(text); i=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8)); ImageDraw.Draw(i).text((4-b[0],4-b[1]),text,255,font=f); return np.asarray(i,np.float32)/255
def lege(i,a,x,y,w,h,col,m=None):
    """Maske a auf Kasten (x,y,w,h) strecken und faerben; m = Person bleibt davor"""
    w,h=int(w),int(h); x,y=int(x),int(y)
    if w<2 or h<2: return i
    a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA); x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return i
    a=a[y0-y:y1-y,x0-x:x1-x,None]
    if m is not None: a=a*(1-m[y0:y1,x0:x1,None])
    i=i.copy(); i[y0:y1,x0:x1]=i[y0:y1,x0:x1]*(1-a)+farbe(col)*a; return i
auf=lambda t:1-np.exp(-max(t,0)/.055)            # schnell da, weich aus
def riese(i,m,u,text,col='weiss'):
    """Buchstaben so hoch wie das Bild, hinter der Person, wachsen aus der Mitte"""
    h=H*1.02*(.35+.65*auf(u)); return lege(i,schrift(text),-W*.01,(H-h)/2,W*1.02,h,col,m)
def teppich(i,m,u,text='PASHANIM',col='weiss'):
    """Name in Reihen hinter der Person, Reihen kommen nacheinander"""
    a=schrift((text+' ')*5,600,100,120)
    for k in range(13):
        if u>k*.018: i=lege(i,a,-W*.35+(k%3)*90-u*60*(1 if k%2 else -1),k*84-4,W*1.8,62,col,m)
    return i
def stempel(i,m=None):
    """Reines Schwarz-Weiss wie ein Stempel"""
    g=cv2.GaussianBlur(i@np.float32([.114,.587,.299]),(0,0),2.2); l=cv2.GaussianBlur(cv2.resize(g,(W//8,H//8)),(0,0),16); l=cv2.resize(l,(W,H)); t=.55*l+.45*np.median(g)
    if m is not None: w=g[m>.6]; t=.3*l+.7*np.percentile(w,58) if len(w)>999 else t
    return np.repeat(np.clip((g-t)*26+.5,0,1)[...,None],3,2)
def plakat(i,m,u,text,grund='gelb',col='blau'):
    """Person als Stempel auf Farbflaeche, Riesenschrift dahinter"""
    o=np.ones_like(i)*farbe(grund); o=riese(o,None,u,text,col); m=np.clip((m-.35)*3,0,1)[...,None]; return o*(1-m)+stempel(i,m[...,0])*m
_y,_x=np.mgrid[0:H,0:W].astype(np.float32)
def fischauge(i,u=0,r=.56):
    dx,dy=(_x-W/2)/(H*r),(_y-H/2)/(H*r); d=np.sqrt(dx*dx+dy*dy); k=np.tan(np.clip(d,0,1)*1.12)/np.tan(1.12)/np.maximum(d,1e-4)
    o=cv2.remap(i,(W/2+dx*k*W*.50).astype(np.float32),(H/2+dy*k*H*.56).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    v=np.clip((1-d)*26,0,1)*(1-.55*np.clip((d-.72)/.28,0,1)**2); ring=np.exp(-((d-1.012)/.012)**2)*.16
    return o*v[...,None]+ring[...,None]*np.float32([1,.55,.45])
def band(i,j,n,x,y,b=.09,dreh=-20,ab=0,zu=None,hub=.045,welle=.36,ph=0.):
    """Pashas Trick: ein Streifen des Bildes wird an (x,y) angefasst und wellig aus dem Bild gezogen, am Ende schnappt er zurueck. ab, zu = Bilder"""
    zu=n if zu is None else zu; k=[.45,1][min(j-ab,1)] if j>=ab else 0; r=zu-j; k*={3:.62,2:.30,1:.10}.get(r,1 if r>3 else 0)
    if k<=0: return i
    t=np.radians(dreh); c,s=np.cos(t),np.sin(t); dx,dy=_x-x*W,_y-y*H; l=dx*c+dy*s; q=-dx*s+dy*c; a=2*np.pi*l/(welle*W)+ph+j*.05
    o=hub*W*(1-np.exp(-np.maximum(l,0)/150))*(np.sin(a)); v=q-o; bb=b*H; m=np.clip(bb/2-np.abs(v)+.5,0,1)*np.clip(l+1,0,1)*np.clip((k*1.25*W-l)/60,0,1)
    z=cv2.remap(cv2.GaussianBlur(i,(0,0),1.2),(x*W-v*s).astype(np.float32),(y*H+v*c).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101); z=np.clip(z*(1.10+.22*np.cos(a))[...,None],0,1); m=m[...,None]; return i*(1-m)+z*m
def super8(i,u=0):
    """Filmstreifen: Perforation links, runde Ecken, lila Schwarz"""
    o=np.ones_like(i)*np.float32([.10,.012,.045]); def_=lambda x0,y0,x1,y1,r:np.clip(.5-(np.hypot(np.maximum(np.abs(_x-(x0+x1)/2)-(x1-x0)/2+r,0),np.maximum(np.abs(_y-(y0+y1)/2)-(y1-y0)/2+r,0))-r)/3,0,1)[...,None]
    a=def_(330,-60,W-120,H+60,90); b=np.clip(np.clip(i,0,1)**.72*np.float32([1.12,.92,1.06])+np.float32([.05,0,.02]),0,1); b=b+cv2.GaussianBlur(np.clip(b-.6,0,1),(0,0),18)*.7
    o=o*(1-a)+b*a; p0,p1=def_(120,400,270,680,34),def_(114,394,276,686,38); o=o*(1-p1)+np.float32([.02,.30,.75])*p1; o=o*(1-p0)+.004*p0
    o[:,1868:1874]=np.float32([.45,.75,.45])*.8; return np.clip(o,0,1)
def wort(text,u,grund='weiss',col='schwarz',b=.5):
    """Ein Wort, flach und breit gezogen, allein auf der Flaeche"""
    w=W*b*(.94+.06*auf(u)); return lege(np.ones((H,W,3),np.float32)*farbe(grund),schrift(text,500,125),(W-w)/2,H/2-32,w,64,col)
def kachel(i,u,zeile,titel,dauer):
    """Player-Kachel, raeumlich gekippt, Zeile wird mitgetippt; i laeuft als Cover"""
    w,h=1300,640; k=np.ones((h,w,3),np.float32)*np.float32([.075,.085,.10]); c=cv2.resize(i[:,420:1500],(420,420),interpolation=cv2.INTER_AREA); k[70:490,70:490]=c
    def t(s,x,y,hh,gew,col,al=1.):
        nonlocal k
        if not s.strip(): return
        a=schrift(s,gew,100); r=schrift('Hg',gew,100); f=hh/r.shape[0]; ww=int(a.shape[1]*f); hh2=int(a.shape[0]*f)
        a=cv2.resize(a,(ww,hh2),interpolation=cv2.INTER_AREA)[:, :w-x-20]*al; oben=y+(0 if any(z in s for z in 'HbdfhkltABCDEFGIJKLMNOPQRSTUVWXYZÄÖÜ0123456789') else int(hh*.2)); k[oben:oben+hh2,x:x+a.shape[1]]=k[oben:oben+hh2,x:x+a.shape[1]]*(1-a[...,None])+np.float32(col)*a[...,None]
    n=zeile.split(' '); zeig=' '.join(n[:int(np.ceil(np.clip(u/(dauer*.62),0,1)*len(n)))]); t(zeig,545,120,78,700,(1,1,1)); t(titel,545,235,44,500,(.62,.62,.62))
    x0,x1=545,1220; p=.42+.06*u; cv2.line(k,(x0,360),(x1,360),(.3,.3,.3),10,cv2.LINE_AA); cv2.line(k,(x0,360),(int(x0+(x1-x0)*p),360),(1,1,1),10,cv2.LINE_AA)
    for s in(-1,1):
        X=882+s*190
        for d in(0,38): cv2.fillConvexPoly(k,np.int32([[X+s*(d-38),430],[X+s*(d-38),490],[X+s*d,460]]),(1,1,1),cv2.LINE_AA)
    cv2.rectangle(k,(858,424),(874,496),(1,1,1),-1); cv2.rectangle(k,(890,424),(906,496),(1,1,1),-1)
    a=np.zeros((h,w),np.uint8); r=64; cv2.rectangle(a,(r,0),(w-r,h),255,-1); cv2.rectangle(a,(0,r),(w,h-r),255,-1); [cv2.circle(a,q,r,255,-1,cv2.LINE_AA) for q in((r,r),(w-r,r),(r,h-r),(w-r,h-r))]
    e=auf(u*.6); ry,rx=np.radians(-26+15*e+3*u),np.radians(16-9*e); f=2100.; P=[]
    for X,Y in((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)):
        z=X*np.sin(ry)+Y*np.sin(rx); s=f/(f+z)*1.16; P.append([W/2+X*np.cos(ry)*s,H/2+Y*np.cos(rx)*s+(1-e)*160])
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(P)); K=cv2.warpPerspective(k,M,(W,H),flags=cv2.INTER_LINEAR); A=cv2.warpPerspective(a.astype(np.float32)/255,M,(W,H))
    sch=cv2.resize(cv2.GaussianBlur(cv2.resize(A,(W//4,H//4)),(0,0),14),(W,H)); g=np.float32(.965)*(1-.22*np.roll(sch,34,0)[...,None])*np.ones(3,np.float32); A=A[...,None]; return g*(1-A)+K*A
def zeichen(u,b=230):
    """Schluss: rotes Zeichen auf reinem Schwarz"""
    a=cv2.imread(HIER+'/a.png',0).astype(np.float32)/255; h=b*a.shape[0]/a.shape[1]; o=np.zeros((H,W,3),np.float32); return lege(o,a,(W-b)/2,(H-h)/2,b,h,'rot')*float(auf(u))
