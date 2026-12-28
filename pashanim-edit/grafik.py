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
BILD=1001/24000; OFFEN=.5*BILD      # Verschluss: so lange "belichtet" ein Bild. Groesser = mehr Bewegungsunschaerfe
def teile(e):
    """Buchstaben (an Luecken getrennt) mit Startzeit; in Zeilen hat jedes Wort seine gemessene Zeit"""
    f=e.get('f','V'); a=glyph(e['text'],f); q=fnt(f,400); ww=e['text'].split(' '); zz=e.get('wann',[e['t']]*len(ww)); x0=4-q.getbbox(e['text'])[0]; o=[]
    for n,(w,z) in enumerate(zip(ww,zz)):
        l=int(x0+q.getlength(' '.join(ww[:n]))+(q.getlength(' ')*.55 if n else 0)) if n else 0; r=int(x0+q.getlength(' '.join(ww[:n+1]))+q.getlength(' ')*.55) if n<len(ww)-1 else a.shape[1]
        voll=(a[:,l:r].max(0)>.1).astype(int); k=[l]+[l+int(c) for c in np.where(np.diff(voll)==1)[0][1:]+1]+[r] if voll[0]==0 else [l]+[l+int(c) for c in np.where(np.diff(voll)==1)[0]+1]+[r]
        s=min(.33*BILD,min(.10,.22*(e['bis']-z))/max(1,len(k)-1)); o+=[(k[j],k[j+1],z+j*s) for j in range(len(k)-1)]
    return a,o
def lage(e,a,ts,tau,bis):
    """Maske des Textes zu einem Zeitpunkt. Neuer Text kommt mit Schwung herein, alter geht in den letzten zwei Bildern hinaus"""
    M=np.zeros((H,W),np.float32); art=e.get('art','zieh'); b=e['b']*W; h=e['h']*H if 'h' in e else b*a.shape[0]/a.shape[1]; x,y=e.get('x',.5)*W,e.get('y',.5)*H; d=tau-e['t']; ri=e.get('ri',1)
    if art=='zieh': h*=.50+.50*auf(d)
    if art=='breit': b*=.72+.28*auf(d)
    if art=='umfallen':
        k=np.clip((d-e['nach'])/.22,0,1)**2; h0=h; h=h*(.50+.50*auf(d))*(1-k)+.17*H*k; y=(y+h0/2)*(1-k)+.95*H*k-h/2
    weg=np.clip((tau-(bis-2*BILD))/(2*BILD),0,1)**2 if e.get('weg',art!='umfallen') and bis-e['t']>10*BILD else 0; iw,ih=max(2,int(b)),max(2,int(h)); R=cv2.resize(a,(iw,ih),interpolation=cv2.INTER_AREA); f=iw/a.shape[1]
    D={'zieh':.22*H,'umfallen':.22*H,'fest':.085*H,'breit':0}[art]; dauer=min(.21,.6*(bis-e['t']))
    for l,r,t0 in ts:
        if tau<t0-1e-4: continue
        p=(1-min((tau-t0)/dauer,1))**2.4; dx,dy=(ri*p*.13*W-ri*weg*.10*W,0) if art=='breit' else (0,p*D-weg*D*.7); l,r=int(l*f),min(iw,int(r*f)+1); X,Y=int(round(x-b/2+dx))+l,int(round(y-h/2+dy)); x0,y0,x1,y1=max(X,0),max(Y,0),min(X+r-l,W),min(Y+ih,H)
        if x1>x0 and y1>y0: M[y0:y1,x0:x1]=np.maximum(M[y0:y1,x0:x1],R[y0-Y:y1-Y,l+x0-X:l+x1-X])
    return M
def unscharf(e,a,ts,tau):
    """Buchstaben kommen einzeln und durcheinander aus der Unschaerfe (Wort-Stapel wie in seinem Video)"""
    M=np.zeros((H,W),np.float32); iw,ih=int(e['b']*W),int(e['h']*H); R=cv2.resize(a,(iw,ih),interpolation=cv2.INTER_AREA); f=iw/a.shape[1]; X0,Y0=int(e['x']*W-iw/2),int(e['y']*H-ih/2); r=np.random.default_rng(len(e['text'])*7+int(e['t']*100)); zz=[t for _,_,t in ts]; o=r.permutation(len(ts))
    for (l,q,_),k in zip(ts,o):
        t0=zz[k]; p=np.clip((tau-t0+.5*BILD)/(4*BILD),0,1)
        if p<=0: continue
        l,q=int(l*f),min(iw,int(q*f)+1); g=70; k=cv2.copyMakeBorder(R[:,l:q],g,g,g,g,cv2.BORDER_CONSTANT); sg=34*(1-p)**2
        if sg>.6: k=cv2.GaussianBlur(k,(0,0),sg)
        X,Y=X0+l-g,Y0-g; x0,y0,x1,y1=max(X,0),max(Y,0),min(X+k.shape[1],W),min(Y+k.shape[0],H)
        if x1>x0 and y1>y0: M[y0:y1,x0:x1]=np.maximum(M[y0:y1,x0:x1],k[y0-Y:y1-Y,x0-X:x1-X]*min(1,.35+p))
    return M
def text(i,m,u,e):
    """e: t, bis, text, f=Schrift, b=Breite (Anteil), h=Hoehe (Anteil, sonst natuerlich), x,y=Mitte, c=Farbe, hinter, art (zieh, breit, fest, umfallen)"""
    if e.get('art')=='unscharf':
        a,ts=teile(e); M=unscharf(e,a,ts,u); s=cv2.resize(cv2.GaussianBlur(cv2.resize(M,(W//4,H//4)),(0,0),7),(W,H)); i=i*(1-.5*np.clip(s*1.3,0,1))[...,None]
        if e.get('hinter') and m is not None: M=M*(1-m)
        M=M[...,None]; return i*(1-M)+np.float32(farbe(e.get('c','weiss')))*M
    a,ts=teile(e); d=u-max([t0 for _,_,t0 in ts if t0<=u+OFFEN] or [u]); los=e.get('nach'); bewegt=d<.24 or u<e['t']+.30 or u>e['bis']-2.5*BILD or(los is not None and u<e['t']+los+.26)
    n=(22 if d<.10 else 9) if bewegt else 1; M=sum(lage(e,a,ts,u+OFFEN*k/n,e['bis']) for k in range(n))/n
    if e.get('schatten'): s=cv2.resize(cv2.GaussianBlur(cv2.resize(M,(W//4,H//4)),(0,0),7),(W,H)); i=i*(1-.6*np.clip(s*1.4,0,1))[...,None]
    if e.get('hinter') and m is not None: M=M*(1-m)
    M=M[...,None]; return i*(1-M)+np.float32(farbe(e.get('c','weiss')))*M
def weich(f,u):
    """Karte faehrt herein: Mittel ueber die Belichtungszeit"""
    if u>.30: return f(u)
    n=20 if u<.09 else 8; return sum(f(u+OFFEN*k/n) for k in range(n))/n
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
    if schatten: q=cv2.resize(cv2.GaussianBlur(cv2.resize(A,(W//4,H//4)),(0,0),13),(W,H)); o=o*(1-schatten*np.vstack([np.zeros((30,W),np.float32),q[:-30]]))[...,None]
    A=A[...,None]; return o*(1-A)+K*A
def satz(k,wo,u,gr,x,y,col,mitte=False):
    q=fnt('N',gr); al=' '.join(w for _,w in wo); x=x-q.getlength(al)/2 if mitte else x; y0=max(0,y-gr); A=np.zeros((min(k.shape[0],y+gr//2)-y0,k.shape[1]),np.float32)
    for n,(t,w) in enumerate(wo):
        if u<t-.02: break
        d=max(u-t,0); X=x+q.getlength(' '.join([v for _,v in wo[:n]]+[''])) if n else x; N=6 if d<.15 else 1
        for j in range(N):
            p=(1-min((d+OFFEN*j/N)/.16,1))**2*gr*1.5 if N>1 else 0; i=Image.new('L',(A.shape[1],A.shape[0])); ImageDraw.Draw(i).text((X+p,y-y0),w,255,font=q,anchor='ls'); A+=np.asarray(i,np.float32)/255/N
    A=np.clip(A,0,1)[...,None]; k[y0:y0+len(A)]=k[y0:y0+len(A)]*(1-A)+np.float32(col)*A
def chat(i,u,v,wo,wer=''):
    """Karte mit laufendem Bild, darunter die Nachricht, Wort fuer Wort. v = Sekunden seit Szenenbeginn"""
    o=np.full((H,W,3),.965,np.float32); e=auf(v*.6); ry,rx=-16+9*e+3*v,9-5*e
    k,a=platte(1240,790,60,(.075,.075,.08)); k[94:]=cv2.resize(i[10:1070],(1240,696),interpolation=cv2.INTER_AREA); t2(k,wer,'N',52,64,66,(1,1,1)); o=stell(o,k,a,W*.47,H*.425+(1-e)*240-v*26,1.,ry,rx)
    zz=[[x for x in z if x[1]] for z in wo]; w=1180; k,a=platte(w,250,84,np.float32(F['blase'])/255)
    for n,z in enumerate(zz): satz(k,z,u,74,70,104+n*88,(1,1,1))
    return stell(o,k,a,W*.60,H*.87+(1-e)*60-v*26,1.,ry,rx)
def wecker(i,u,v,wo):
    o=np.zeros((H,W,3),np.float32); k,a=platte(1500,900,90,(.035,.035,.04)); t2(k,'07:00','D',330,750-fnt('D',330).getlength('07:00')/2,390,(1,1,1)); satz(k,wo,u,72,750,520,(.75,.75,.75),True)
    for s,x,c,tc in(('Schlummern',395,'orange',(1,1,1)),('Stopp',1105,(.2,.2,.21),(1,1,1))):
        q,qa=platte(620,170,85,farbe(c) if isinstance(c,str) else c); t2(q,s,'N',68,310,108,tc,True); y,xx=650,x-310; k[y:y+170,xx:xx+620]=k[y:y+170,xx:xx+620]*(1-qa[...,None])+q*qa[...,None]
    return stell(o,k,a,W/2,H/2+(1-auf(v*.8))*260,1.06,-11+6*auf(v)+5*min(v,1.2)+1.5*v,5,0,0)
def linie(name,ziel,col,v):
    o=np.ones((H,W,3),np.float32)*farbe(col); cv2.line(o,(int(W*.07),int(H*.83)),(int(W*.93),int(H*.83)),(1,1,1),10,cv2.LINE_AA)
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
    o=np.full((H,W,3),.965,np.float32); k,a=platte(1400,660,66,(.075,.085,.10)); k[80:500,80:500]=bild(cover); satz(k,wo[0],u,74,560,160,(1,1,1)); satz(k,wo[1],u,74,560,250,(1,1,1)); t2(k,titel,'N',44,560,322,(.66,.66,.66))
    x0,x1=560,1320; q=int(x0+(x1-x0)*(p+v/122)); cv2.line(k,(x0,392),(x1,392),(.3,.3,.3),10,cv2.LINE_AA); cv2.line(k,(x0,392),(q,392),(1,1,1),10,cv2.LINE_AA); cv2.circle(k,(q,392),13,(1,1,1),-1,cv2.LINE_AA)
    for s in(-1,1):
        X=940+s*200
        for d in(0,40): cv2.fillConvexPoly(k,np.int32([[X+s*(d-40),458],[X+s*(d-40),522],[X+s*d,490]]),(1,1,1),cv2.LINE_AA)
    cv2.rectangle(k,(915,452),(932,528),(1,1,1),-1); cv2.rectangle(k,(948,452),(965,528),(1,1,1),-1); t2(k,name,'N',40,80,570,(.66,.66,.66)); e=auf(v*.6)
    return stell(o,k,a,W/2,H/2+(1-e)*260,1.14,-22+13*e+4*v,13-7*e)
# ---- Karten und Objekte fuer "chanel charmant"
kurve=lambda p:(lambda q:q*q*(3-2*q))(float(np.clip(p,0,1)))
@lru_cache(12)
def obj(p): a=cv2.imread(p,-1).astype(np.float32)/255; return a[...,:3],a[...,3]
def objekt(o,p,v,x=.5,y=.5,h=.9,dreh=0,ry=-9,schatten=.28,von='u'):
    """Freigestelltes Ding vor der Schrift: kommt kurz herein und dreht sich langsam weiter"""
    k,a=obj(p); r=40; k=cv2.copyMakeBorder(k,r,r,r,r,cv2.BORDER_REPLICATE); a=cv2.copyMakeBorder(a,r,r,r,r,cv2.BORDER_CONSTANT); e=auf(v*.8); d=(1-e)*.30; return stell(o,k,a,W*x+(d*W if von=='r' else 0),H*y+(d*H if von=='u' else 0),h*H/(k.shape[0]-2*r),ry+9*v,4-3*e,dreh+2.5*v,schatten)
def schalter(u,v,an):
    """Schalter geht auf dem Wort an (Zeit an)"""
    p=kurve((u-an)/.17); k,a=platte(900,500,250,np.float32([.92,.915,.915])*(1-p)+np.float32([.349,.78,.204])*p); q,b=platte(440,440,220,(1,1,1)); x=int(30+400*p); s=cv2.GaussianBlur(cv2.copyMakeBorder(b,30,30,30,30,cv2.BORDER_CONSTANT),(0,0),13)
    for K,A,X,Y,c in((None,s*.22,x-30,14,0.),(q,b,x,30,1.)):
        y0,x0=max(Y,0),max(X,0); y1,x1=min(Y+A.shape[0],500),min(X+A.shape[1],900); A=A[y0-Y:y1-Y,x0-X:x1-X,None]; k[y0:y1,x0:x1]=k[y0:y1,x0:x1]*(1-A)+c*A
    e=auf(v*.7); return stell(np.full((H,W,3),.965,np.float32),k,a,W/2,H*.43+(1-e)*240,1.,-20+13*e+5*v,10-6*e)
def notiz(u,v,titel,wo):
    """Notizblock am Handy, Woerter kommen auf ihre Zeit"""
    o=np.ones((H,W,3),np.float32)*np.float32([.10,.78,1.]); k,a=platte(1420,880,70,(1,1,1)); c=(.0,.62,.88); cv2.polylines(k,[np.int32([[98,78],[78,100],[98,122]])],False,c,7,cv2.LINE_AA); t2(k,'Notizen','N',46,116,117,c); t2(k,titel,'N',92,76,265,(.07,.07,.07)); n0=sum(1 for z in wo for t,_ in z if u>=t-.02)
    for n,z in enumerate(wo): satz(k,z,u,78,76,410+n*122,(.12,.12,.12))
    da=[(n,z) for n,z in enumerate(wo) if u>=z[0][0]-.02]
    if da: n,z=da[-1]; b=fnt('N',78).getlength(' '.join(w for t,w in z if u>=t-.02)); x=int(76+b+12); cv2.rectangle(k,(x,345+n*122),(x+6,430+n*122),c,-1)
    e=auf(v*.6); return stell(o,k,a,W/2,H/2+(1-e)*260,1.06,-20+12*e+4*v,12-7*e)
def regler(u,v,t0):
    """Lautstaerke geht auf dem Wort auf null"""
    p=.72*(1-kurve((u-t0)/.40)); k,a=platte(320,840,96,(.235,.225,.225)); y=int(840*(1-p)); k[y:]=1; c=(.42,.40,.40) if p>.16 else (1,1,1); cv2.fillPoly(k,[np.int32([[92,712],[124,712],[166,674],[166,790],[124,752],[92,752]])],c,cv2.LINE_AA)
    if p>.01: [cv2.ellipse(k,(166,732),(r,r),0,-48,48,c,9,cv2.LINE_AA) for r in(34,62)]
    else: cv2.line(k,(190,712),(230,752),c,9,cv2.LINE_AA); cv2.line(k,(230,712),(190,752),c,9,cv2.LINE_AA)
    e=auf(v*.7); return stell(np.zeros((H,W,3),np.float32),k,a,W*.76,H/2+(1-e)*240,1.08,-20+10*e+4*v,8-5*e)
def nummer(v):
    """Berliner Hausnummer: blaues Emailschild, bildfuellend"""
    o=np.ones((H,W,3),np.float32)*np.float32([.52,.22,.09]); r=np.sqrt(((np.mgrid[0:H,0:W][1]-W*.35)/W)**2+((np.mgrid[0:H,0:W][0]-H*.2)/H)**2)[...,None]; o=o*(1.18-.42*r); k,a=platte(W-70,H-70,60,(1,1,1)); q,b=platte(W-98,H-98,48,(1,1,1)); R=np.zeros((H,W),np.float32); R[35:H-35,35:W-35]=a; R[49:H-49,49:W-49]-=b; o=o*(1-R[...,None])+.94*R[...,None]
    for x in(120,W-120):
        for y in(120,H-120): cv2.circle(o,(x,y+4),25,(.18,.08,.04),-1,cv2.LINE_AA); cv2.circle(o,(x,y),23,(.72,.72,.70),-1,cv2.LINE_AA); cv2.circle(o,(x-6,y-6),8,(.95,.95,.95),-1,cv2.LINE_AA)
    return o
