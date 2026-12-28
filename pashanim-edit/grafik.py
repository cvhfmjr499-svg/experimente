"""Eigene Grafik-Szenen und Text im Takt. Woerter stehen mit Zeiten im Plan, u = Sekunden im Edit"""
import cv2,numpy as np,glob,os
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,features
from looks import W,H,lege,farbe,auf,F
F.update(u6=(171,109,140),u7=(186,141,82),bvg=(0,215,250),blase=(255,122,10),grau=(150,150,150),orange=(10,159,255))
ORT=os.environ.get('SCHRIFTEN','schriften')
@lru_cache(99)
def fnt(f,g): return ImageFont.truetype(glob.glob(f'{ORT}/{f}.*')[0],g)
@lru_cache(99)
def glyph(text,f,gr=400,rand=0):
    q=fnt(f,gr); z=dict(features=['-liga','-dlig','-calt','-clig']) if f=='S' and features.check('raqm') else {}; b=q.getbbox(text,**z); i=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8)); ImageDraw.Draw(i).text((4-b[0],4-b[1]),text,255,font=q,**z); return np.asarray(i,np.float32)/255
def text(i,m,u,e):
    """e: t, text, f=Schrift, b=Breite (Anteil), h=Hoehe (Anteil, sonst natuerlich), x,y=Mitte, c=Farbe, hinter, art"""
    f=e.get('f','V'); a=glyph(e['text'],f); d=u-e['t']
    if 'wann' in e:      # Zeile baut sich Wort fuer Wort auf, jedes Wort hat seine gemessene Zeit
        k=sum(u>=t-.02 for t in e['wann']); q=fnt(f,400); ww=e['text'].split(' ')
        if k<len(ww): a=a.copy(); a[:,int(4-q.getbbox(e['text'])[0]+q.getlength(' '.join(ww[:k]))+q.getlength(' ')*.55):]=0
    b=e['b']*W; h=e['h']*H if 'h' in e else b*a.shape[0]/a.shape[1]; x,y=e.get('x',.5)*W,e.get('y',.5)*H; art=e.get('art','zieh')
    if art=='zieh': h*=.42+.58*auf(d)
    if art=='breit': b*=.72+.28*auf(d)
    if art=='umfallen':      # Buchstaben stehen, kippen dann flach auf den Boden
        k=np.clip((d-e['nach'])/.22,0,1)**2; h0=h; h=h*(.42+.58*auf(d))*(1-k)+.17*H*k; y=(y+h0/2)*(1-k)+.95*H*k-h/2
    if e.get('schatten'):
        s=lege(np.zeros((H,W,3),np.float32),a,x-b/2,y-h/2,b,h,'weiss')[...,0]; s=cv2.resize(cv2.GaussianBlur(cv2.resize(s,(W//4,H//4)),(0,0),7),(W,H)); i=i*(1-.6*np.clip(s*1.4,0,1))[...,None]
    return lege(i,a,x-b/2,y-h/2,b,h,e.get('c','weiss'),m if e.get('hinter') else None)
# ---- Flaechen in 3D
def platte(w,h,r,col):
    k=np.ones((h,w,3),np.float32)*np.float32(col); a=np.zeros((h*2,w*2),np.uint8); r*=2; ImageA=Image.fromarray(a); ImageDraw.Draw(ImageA).rounded_rectangle((0,0,w*2-1,h*2-1),r,fill=255); return k,cv2.resize(np.asarray(ImageA),(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def t2(k,s,f,gr,x,y,col,mitte=False):
    """Text natuerlich gesetzt, y = Grundlinie"""
    q=fnt(f,gr); i=Image.new('L',(k.shape[1],k.shape[0])); ImageDraw.Draw(i).text((x,y),s,255,font=q,anchor='ms' if mitte else 'ls'); a=(np.asarray(i,np.float32)/255)[...,None]; k[:]=k*(1-a)+np.float32(col)*a
def stell(o,k,a,cx,cy,gr=1.,ry=0,rx=0,rz=0,schatten=.25):
    h,w=k.shape[:2]; ry,rx,rz=np.radians([ry,rx,rz]); f=2300.; P=[]
    for X,Y in((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)):
        X,Y=X*np.cos(rz)-Y*np.sin(rz),X*np.sin(rz)+Y*np.cos(rz); z=X*np.sin(ry)+Y*np.sin(rx); s=f/(f+z)*gr; P.append([cx+X*np.cos(ry)*s,cy+Y*np.cos(rx)*s])
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(P)); K=cv2.warpPerspective(k,M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE); A=cv2.warpPerspective(a,M,(W,H),flags=cv2.INTER_LINEAR)
    if schatten: q=cv2.resize(cv2.GaussianBlur(cv2.resize(A,(W//4,H//4)),(0,0),13),(W,H)); o=o*(1-schatten*np.roll(q,30,0))[...,None]
    A=A[...,None]; return o*(1-A)+K*A
bisher=lambda wo,u:' '.join(w for t,w in wo if u>=t-.02)
def chat(i,u,v,wo,wer=''):
    """Karte mit laufendem Bild, darunter die Nachricht, Wort fuer Wort. v = Sekunden seit Szenenbeginn"""
    o=np.full((H,W,3),.965,np.float32); e=auf(v*.6); ry,rx=-16+9*e+3*v,9-5*e
    k,a=platte(1240,790,60,(.075,.075,.08)); k[94:]=cv2.resize(i[10:1070],(1240,696),interpolation=cv2.INTER_AREA); t2(k,wer,'N',52,64,66,(1,1,1)); o=stell(o,k,a,W*.47,H*.425+(1-e)*240-v*26,1.,ry,rx)
    zz=[[x for x in z if x[1]] for z in wo]; w=1180; k,a=platte(w,250,84,np.float32(F['blase'])/255)
    for n,z in enumerate(zz): t2(k,bisher(z,u),'N',74,70,104+n*88,(1,1,1))
    return stell(o,k,a,W*.60,H*.87+(1-e)*60-v*26,1.,ry,rx)
def wecker(i,u,v,wo):
    o=np.zeros((H,W,3),np.float32); k,a=platte(1500,900,90,(.035,.035,.04)); t2(k,'07:00','D',330,750,390,(1,1,1),True); t2(k,bisher(wo,u),'N',72,750,520,(.75,.75,.75),True)
    for s,x,c,tc in(('Schlummern',395,np.float32(F['orange'])/255,(1,1,1)),('Stopp',1105,(.2,.2,.21),(1,1,1))):
        q,qa=platte(620,170,85,c); t2(q,s,'N',68,310,108,tc,True); y,xx=650,x-310; k[y:y+170,xx:xx+620]=k[y:y+170,xx:xx+620]*(1-qa[...,None])+q*qa[...,None]
    return stell(o,k,a,W/2,H/2,1.06,-11+6*auf(v)+5*v,5,0,0)
def linie(name,ziel,col,v):
    o=np.ones((H,W,3),np.float32)*farbe(col); a=glyph(name,'N',500); h=H*.60*(.42+.58*auf(v)); o=lege(o,a,W*.07,H*.42-h/2,W*.86,h,'weiss'); cv2.line(o,(int(W*.07),int(H*.83)),(int(W*.93),int(H*.83)),(1,1,1),10,cv2.LINE_AA)
    for x in np.linspace(.07,.93,9): cv2.circle(o,(int(W*x),int(H*.83)),17,(1,1,1),-1,cv2.LINE_AA); cv2.circle(o,(int(W*x),int(H*.83)),8,tuple(map(float,farbe(col))),-1,cv2.LINE_AA)
    b=fnt('N',54).getlength(ziel[1]); t2(o,ziel[0],'N',54,int(W*.065),int(H*.93),(1,1,1)); t2(o,ziel[1],'N',54,int(W*.935-b),int(H*.93),(1,1,1)); return o
def beleg(u,v,wer=''):
    """Gelber Fahrschein-Zettel vom Kontrolleur"""
    o=np.ones((H,W,3),np.float32)*farbe('bvg'); k,a=platte(760,980,14,(.93,.965,.975)); D=(.10,.10,.12)
    t2(k,'FAHRAUSWEISKONTROLLE','N',50,60,110,D); cv2.line(k,(60,150),(700,150),D,4)
    for n,(l,r) in enumerate((('Name',wer),('Linie','U7'),('Ticket','keins'),('Alter','13'))):
        y=250+n*105; t2(k,l,'N',52,60,y,(.45,.45,.45)); t2(k,r,'N',52,int(700-fnt('N',52).getlength(r)),y,D)
    r=np.random.default_rng(4); x=60
    while x<690: b=int(r.integers(3,13)); cv2.rectangle(k,(x,680),(min(x+b,700),890),D,-1); x+=b+int(r.integers(4,12))
    e=auf(v*.8); return stell(o,k,a,W*.66,H*.88+(1-e)*500-v*40,1.,-10+5*v,6,-7+3*e,.3)
@lru_cache(2)
def bild(p): return cv2.imread(p).astype(np.float32)/255
def player(u,v,wo,cover,titel,name,p):
    o=np.full((H,W,3),.965,np.float32); k,a=platte(1400,660,66,(.075,.085,.10)); k[80:500,80:500]=bild(cover); t2(k,bisher(wo[0],u),'N',74,560,160,(1,1,1)); t2(k,bisher(wo[1],u),'N',74,560,250,(1,1,1)); t2(k,titel,'N',44,560,322,(.66,.66,.66))
    x0,x1=560,1320; q=int(x0+(x1-x0)*(p+v/122)); cv2.line(k,(x0,392),(x1,392),(.3,.3,.3),10,cv2.LINE_AA); cv2.line(k,(x0,392),(q,392),(1,1,1),10,cv2.LINE_AA); cv2.circle(k,(q,392),13,(1,1,1),-1,cv2.LINE_AA)
    for s in(-1,1):
        X=940+s*200
        for d in(0,40): cv2.fillConvexPoly(k,np.int32([[X+s*(d-40),458],[X+s*(d-40),522],[X+s*d,490]]),(1,1,1),cv2.LINE_AA)
    cv2.rectangle(k,(915,452),(932,528),(1,1,1),-1); cv2.rectangle(k,(948,452),(965,528),(1,1,1),-1); t2(k,name,'N',40,80,570,(.66,.66,.66)); e=auf(v*.6)
    return stell(o,k,a,W/2,H/2+(1-e)*260,1.14,-22+13*e+4*v,13-7*e)
