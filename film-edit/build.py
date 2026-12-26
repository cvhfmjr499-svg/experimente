import json,cv2,numpy as np,sys,os,glob,subprocess
from fx import *
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); J=json.load(open(f'{HERE}/szenen.json')); NT,FB='NT','FB'
S={}
for k,v in J.items():   # eigener Clip in meine_clips/<Szene>.mp4 (oder .mov/.jpg ...) schlaegt den Standard-Clip
    e=sorted(glob.glob(f'{HERE}/meine_clips/{k}.*')); o=v.get('eigener',{}) if e else {}
    S[k]=(e[0] if e else f'{HERE}/standard/{k}.mp4', o.get('start',0), v['ab_frame'], v['frames'], o.get('tempo',1) if e else v['tempo'], o.get('zoom',1.05) if e else v['zoom'], o.get('x',.5) if e else v['x'], o.get('y',.5) if e else v['y'], v['look'], v['push'], 0 if e else v['spiegeln'])
def load(k):
    pic=S[k][0].lower().endswith(('.jpg','.jpeg','.png','.webp')); f,t,f0,n,sp,z,cx,cy,rf,push,fl=S[k]; dur=n/20*sp+.2; fps=20/sp
    p=subprocess.run(['ffmpeg','-v','error']+(['-loop','1'] if pic else ['-ss',str(t)])+['-i',f,'-t',str(dur),'-vf',f'setpts=PTS/{sp},fps=20,scale=1920:1080:flags=lanczos:force_original_aspect_ratio=increase,crop=1920:1080','-frames:v',str(n),'-pix_fmt','bgr24','-f','rawvideo','-'],capture_output=True).stdout
    a=np.frombuffer(p,np.uint8).reshape(-1,1080,1920,3); assert len(a),k
    r=np.random.default_rng(f0); ph=r.random(4)*6
    out=[]
    for i in range(n):
        x=a[min(i,len(a)-1)].astype(np.float32)/255
        zz=z*(1+push*i)*1.02; w=1920/zz; h=w*H/W; q=(f0+i)/20
        sx=(np.sin(q*2.1+ph[0])+.5*np.sin(q*5.3+ph[1]))*2.4; sy=(np.sin(q*2.7+ph[2])+.5*np.sin(q*6.1+ph[3]))*2.0
        X=np.clip(cx*1920-w/2+sx,0,1920-w); Y=np.clip(cy*1080-h/2+sy,0,1080-h)
        x=cv2.warpAffine(x,np.float32([[w/W,0,X],[0,h/H,Y]]),(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP); out.append(np.clip(x[:,::-1] if fl else x,0,1).astype(np.float16))
    if rf is not None:
        s_=stats(out[len(out)//2].astype(np.float32)); out=[(clean(grade(x.astype(np.float32),s_,REF[rf],kl=.42 if k=='BB' else .7),k)*255+.5).astype(np.uint8) for x in out]
    else: out=[(x*255).astype(np.uint8) for x in out]
    return {f0+i:x for i,x in enumerate(out)}
def clean(i,k):   # kein Violettstich: Magenta/Lila wird zu warmem Herbstton (Nachtszene ausgenommen)
    if k in('R','BB'): return np.clip(i,0,1)
    L=cv2.cvtColor(np.clip(i,0,1).astype(np.float32),cv2.COLOR_BGR2LAB); a,b=L[...,1].copy(),L[...,2].copy()
    b2=b+np.clip(np.maximum(a,0)*.95-b,0,60)*sm(a,1,7); L[...,2]=b2
    if k=='DD': L[...,1]=np.maximum(L[...,1],-4)
    if k in('L','L2','AA','A','A2','IN'): w=sm(b2,4,24)*(1-sm(L[...,0],60,80)); hi=sm(L[...,0],44,60)*sm(YY,H*.56,H*.36); L[...,1]=(a+w*9)*(1-hi)-2.5*hi; L[...,2]=(b2+w*9)*(1-hi)+13*hi
    return np.clip(cv2.cvtColor(L,cv2.COLOR_LAB2BGR),0,1)
REF={int(k):tuple(np.array(x,np.float32) if isinstance(x,list) else x for x in v) for k,v in json.load(open(f'{HERE}/look.json')).items()}
_c={}
def s(k,f):
    if k not in _c: _c[k]=load(k)
    d=_c[k]; return d[min(max(f,min(d)),max(d))].astype(np.float32)/255
def free(f):
    for k in list(_c):
        if f>S[k][2]+S[k][3]+3: del _c[k]
def ov(file,t,z=1):
    return cv2.imread(f'{HERE}/standard/{file}_{t}.jpg').astype(np.float32)/255
# ---------- Text (Positionen aus dem Original gemessen, 1366er Raster) ----------
K_=1920/1366
def word(tx,bb):
    F=ImageFont.truetype(f'{HERE}/Cabin.ttf',300)
    try:F.set_variation_by_axes([100,700])
    except Exception:pass
    if tx not in _w:
        im=Image.new('L',(2600,500),0); ImageDraw.Draw(im).text((60,60),tx,font=F,fill=255,stroke_width=15,stroke_fill=255); _w[tx]=np.array(im.crop(im.getbbox()))
    a=_w[tx]; x0,y0,x1,y1=[v*K_ for v in bb]; o=np.zeros((H,W),np.float32); m=np.float32([[ (x1-x0)/a.shape[1],0,x0],[0,(y1-y0)/a.shape[0],y0]]); ss=3
    m2=m*ss; big=cv2.warpAffine(cv2.GaussianBlur(a,(0,0),6),np.float32([[m[0,0]*ss,0,(x0-int(x0))*ss+30],[0,m[1,1]*ss,(y0-int(y0))*ss+30]]),(int((x1-x0)*ss)+60,int((y1-y0)*ss)+60),flags=cv2.INTER_AREA)
    big=np.clip((big.astype(np.float32)/255-.5)*2.2+.5,0,1); sm_=cv2.resize(big,(big.shape[1]//ss,big.shape[0]//ss),interpolation=cv2.INTER_AREA); X,Y=int(x0)-10,int(y0)-10; o[Y:Y+sm_.shape[0],X:X+sm_.shape[1]]=sm_; return o
_w={}
T1=dict(ITS=("IT’S",(607.3,272.5,640,288.5)),ALL=("ALL",(644,264,695.5,288.5)),IN=("IN",(700,272.5,716.3,288.5)),HIS=("HIS",(623,290.5,650,305.3)),HEAD=("HEAD",(653.3,289.5,717.3,311)))
T1B=dict(T1,HIS=('HIS',(657.4,293,685.9,309)))
T2=dict(HIS=("HIS",(626.7,262.5,651,276)),OWN=("OWN",(656,268.7,710,288)),MAKING=("MAKING",(692,292,754,305.7)))
T3=dict(HIS=("HIS",(499.6,275,524,288.5)),OWN=("OWN",(656,268.2,710,288.5)),MAKING=("MAKING",(826.7,275,889,288.5)))
_m={}
def mask(T,ws,key):
    k=(key,tuple(ws)); 
    if k not in _m: _m[k]=np.clip(sum(word(*T[w]) for w in ws),0,1)
    return _m[k]
W1={}
for a,b,t in[(1,5,'ITS'),(6,6,'ITS ALL'),(7,7,'ITS'),(8,14,'ITS ALL'),(15,16,'ITS ALL IN'),(17,19,'ITS ALL'),(20,22,'ITS ALL IN'),(23,23,'ITS ALL IN HIS'),(24,24,'ITS IN HIS'),(25,25,'ITS ALL IN HIS'),(26,26,'ITS IN HIS'),(27,27,'ITS ALL IN'),(28,28,'ITS ALL IN HIS'),(29,29,'ITS ALL IN'),(30,30,'ITS ALL HIS'),(31,31,'ALL IN HIS'),(32,32,'ITS ALL HIS'),(33,33,'ALL IN HIS'),(34,34,'ITS ALL IN HIS'),(35,39,'ITS ALL IN HIS HEAD')]:
    for f in range(a,b+1): W1[f]=t.split()
def text(i,f):
    if f in W1:
        m=mask(T1,W1[f],1) if f>=34 else mask(T1B,W1[f],5)
        if f==34:
            h=mask(T1,['HEAD'],1); h=tf(h,1.05,6,14*K_/W,18*K_/H,c=(685/1366,300/576)); m=np.clip(m+h,0,1)
        if f in(30,32,39): return i*(1-m[...,None])+m[...,None]*np.array([.03,.0,.86],np.float32)
        if f in(35,36): m=m*(.55+.45*(np.sin(YY*1.7+f)>-.3)); return i*(1-.85*m[...,None])+.85*m[...,None]*np.array([.03,.02,.78],np.float32)
        return i*(1-m[...,None])+m[...,None]*.985
    if f==40:
        m=mask(T1,'ITS ALL IN HIS HEAD'.split(),1); dx,dy=XX/K_-765,YY/K_-400   # Text zu einem Bogen verschmiert
        rr=np.hypot(dx,dy); th=np.degrees(np.arctan2(dy,dx))%360; u=604+(232-rr)/62*116; v=313-(th-172)/72*52; m=cv2.remap(m,(u*K_).astype(np.float32),(v*K_).astype(np.float32),cv2.INTER_LINEAR,borderValue=0); return i*(1-m[...,None])+m[...,None]*.97
    d=None
    if 174<=f<=177: d=mask(T3,['HIS','OWN','MAKING'] if f!=174 else ['OWN','MAKING'],3)
    elif f==178:
        t=.62; TT={k:(T3[k][0],tuple(a*(1-t)+b*t for a,b in zip(T3[k][1],T2[k][1]))) for k in T3}; TT['MAKING']=(TT['MAKING'][0],tuple(np.array(TT['MAKING'][1])-np.array([0,9,0,9]))); d=mask(TT,['HIS','OWN','MAKING'],4)
    elif f in(179,182): d=mask(T2,['HIS','OWN','MAKING'],2)
    elif f==180: d=mask(T2,['OWN','MAKING'],2)
    elif f==181: d=mask(T2,['HIS'],2)
    return i if d is None else i*(1-d[...,None])+d[...,None]*.985
# ---------- Kopfmaske fuer das Bild-im-Kopf (Frames 238-244) ----------
HP={238:[(.215,.945),(.262,.66),(.255,.45),(.262,.30),(.30,.18),(.37,.07),(.45,.01),(.52,.015),(.585,.11),(.612,.22),(.607,.36),(.60,.50),(.575,.66),(.55,.78),(.62,.87),(.62,1.01),(.35,1.01),(.345,.968),(.28,.965)],
 241:[(.247,.94),(.302,.64),(.287,.45),(.290,.32),(.32,.17),(.38,.045),(.43,-.01),(.55,-.01),(.61,.06),(.663,.19),(.677,.33),(.667,.45),(.635,.60),(.60,.74),(.68,.87),(.70,1.01),(.40,1.01),(.39,.965),(.31,.96)],
 244:[(.32,.915),(.382,.60),(.367,.42),(.372,.27),(.41,.11),(.46,.015),(.50,-.01),(.67,-.01),(.73,.06),(.768,.15),(.802,.31),(.79,.45),(.755,.58),(.72,.74),(.79,.87),(.84,1.01),(.48,1.01),(.47,.96),(.385,.95)]}
def head(f):
    if 'meine_clips' not in S['O'][0]:
        a,b=(238,241) if f<=241 else (241,244); t=(f-a)/3; P=np.array(HP[a])*(1-t)+np.array(HP[b])*t; m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[np.int32(P*[W,H]*16)],1.0,cv2.LINE_8,4); m=cv2.GaussianBlur(m,(0,0),9); return cv2.GaussianBlur(sm(m,.35,.65).astype(np.float32),(0,0),1.6)
    i=s('O',f); g=np.full((H//3,W//3),cv2.GC_PR_BGD,np.uint8); j=(cv2.resize(RAWO(f),(W//3,H//3),interpolation=cv2.INTER_AREA)*255).astype(np.uint8)
    h,w=g.shape; g[:int(h*.10),:]=0; g[:,:int(w*.2)]=0; g[int(h*.25):int(h*.7),int(w*.42):int(w*.58)]=cv2.GC_PR_FGD; g[int(h*.35):int(h*.6),int(w*.46):int(w*.55)]=1; cv2.ellipse(g,(int(w*.62),int(h*.30)),(int(w*.13),int(h*.13)),-8,0,360,1,-1); g[int(h*.86):,int(w*.70):]=0
    cv2.grabCut(j,g,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK); m=((g==1)|(g==3)).astype(np.float32); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5))); return cv2.GaussianBlur(cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),2.5)
def RAWO(f): return s('O',f)
def grain_bw(i): return np.repeat(lum(i)[...,None],3,2)
def bulbs(rows,ang,x0,y0,bend,sp,r,seed=0):
    m=np.zeros((H,W),np.float32); a=np.radians(ang); rg=np.random.default_rng(seed)
    for j in range(rows):
        for k in range(60):
            q=k*sp*(1+.006*k); p=j*sp*2.0*(1-.004*k); x=x0+q*np.cos(a)-p*np.sin(a)+bend*(k/30)**2*60; y=y0+q*np.sin(a)+p*np.cos(a)-bend*(k/30)**2*140
            if -20<x<W+20 and -20<y<H+20: cv2.ellipse(m,(int(x),int(y)),(int(r*1.9),int(r)),ang+20,0,360,float(.6+.4*rg.random()),-1,cv2.LINE_AA)
    m=cv2.GaussianBlur(m,(0,0),1.6); return np.clip(m+cv2.GaussianBlur(m,(0,0),16)*.9,0,1)[...,None]*np.array([.42,.86,1.0],np.float32)
def dec(f,a,n,ev,p=1.6): return ev*max(0,1-(f-a)/n)**p
_ms=json.load(open(f'{HERE}/mess.json')); ME={k:{int(f):v for f,v in d.items()} for k,d in _ms.items()}; T={k:v**.8 for k,v in ME['T'].items()}   # im Original gemessene Kurven
def _sm(i): return cv2.resize(np.clip(i,0,1),(240,102),interpolation=cv2.INTER_AREA)
def _ml(i): return float(lum(i).mean())
def lf(i,f,ref,key='M'):      # Aufblende: exakt so hell wie im Original (helle Stellen zuerst)
    z=(ME[key][f]/ME[key][ref])**(1.5 if key=='ML' else 1)
    if z>=.985: return i
    j=_sm(i)[:,:108] if key=='ML' else _sm(i); base=_ml(j); a,b=0.,1.; 
    for _ in range(14):
        p=(a+b)/2
        if _ml(lumafade_s(j,p))/base<z: a=p
        else: b=p
    return lumafade(i,(a+b)/2)
def lumafade_s(j,p): l=lum(j); t=1.12-p*1.42; return j*sm(l,t-.20,t+.30)[...,None]*(.55+.45*p)
def lumafade(i,p): 
    if p>=1: return i
    l=cv2.resize(cv2.GaussianBlur(cv2.resize(lum(i),(480,202),interpolation=cv2.INTER_AREA),(0,0),1.6),(W,H),interpolation=cv2.INTER_LINEAR); t=1.12-p*1.42; return i*sm(l,t-.20,t+.30)[...,None]*(.55+.45*p)
def blitz(i,f,ref,smax=3.4,g=1):    # Belichtungsblitz: Helligkeit und Lichterfarbe wie im Original
    j=_sm(i); z=min(ME['M'][f]/ME['M'][ref]*_ml(j)*g,.955); a,b=-3.,smax
    for _ in range(14):
        e=(a+b)/2
        if _ml(expo(j,e))<z: a=e
        else: b=e
    i=expo(i,(a+b)/2); c=np.array(ME['C'][f],np.float32); c=np.clip(c/c.max(),.88,1)
    return i*(1+(c-1)*sm(lum(i),.45,.95)[...,None]) if ME['M'][f]>ME['M'][ref]*1.04 else i
# ================== DIE TIMELINE ==================
def fog(i,f):
    n=cv2.resize(cv2.GaussianBlur(np.random.default_rng(3).random((9,40)).astype(np.float32),(0,0),1.2),(W+200,H),interpolation=cv2.INTER_CUBIC)[:,f%551//4:][:,:W]
    a=1-sm(YY+(n-.5)*150+(XX-W*.4)*-.05,H*.28,H*.50); i=con(i,1.2,.45)*(.62+.16*sm(YY,H*.4,H))[...,None]*np.array([.85,.95,1.08],np.float32); return mix(i,np.broadcast_to(np.array([.60,.745,.765],np.float32),i.shape),(a*.96)[...,None])
def VS(f):    # Tal: Himmel brennt aus, Berge fast Silhouette; schneller Zoom-Out der weich ausrollt
    b=s('V',f); l=cv2.GaussianBlur(lum(b),(0,0),3); m=(sm(l,.50,.66)*(1-sm(YY,H*.27,H*.40))*(1-sm(XX,W*.70,W*.80))*sm(XX,W*.23,W*.31))[...,None]; g=lambda cx,cy,rx,ry:np.exp(-(((XX-W*cx)/(W*rx))**2+((YY-H*cy)/(H*ry))**2))
    i=con(b,1.35,.70)*np.array([.30,.37,.48],np.float32); sky=np.stack([.70+.3*g(.55,.2,.22,.4),.86+.14*g(.55,.2,.26,.45),np.ones_like(XX)],-1); i=i*(1-m)+sky*m
    q=np.clip(1.0*g(.55,.22,.15,.26)+.50*g(.55,.28,.30,.50),0,1); i=screen(i,np.stack([q**2.1,q**1.35,q**.85],-1).astype(np.float32)*.92)
    k=1+.62*np.exp(-max(0,f-351)/2.4); return np.clip(tf(i.astype(np.float32),k,0,0,.02*(k-1),c=(.52,.22)),0,1)
def streak(i,ang,wr,c,seed,cx,cy):   # Pixel-Stretch: Bildstreifen werden ab einer Kante lang gezogen, die Mitte bleibt lesbar
    g=np.random.default_rng(seed); a=np.radians(ang); ux,uy=np.cos(a),-np.sin(a); Q=(XX-cx)*ux+(YY-cy)*uy; P=-(XX-cx)*uy+(YY-cy)*ux; n=int(P.max()-P.min())+3; e=np.zeros((2,n),np.float32)
    for q in(0,1):
        k=0; big=np.interp(np.arange(n),np.linspace(0,n,14),g.uniform(wr[0],wr[1],14))
        while k<n: w=int(g.choice([2,3,5,8,14,22])); e[q,k:k+w]=big[min(k,n-1)]*g.uniform(.72,1.25); k+=w
    ix=(P-P.min()).astype(int); w=np.where(Q>=0,e[0][ix],e[1][ix]); A=np.abs(Q); N=np.sign(Q)*np.where(A>w,w+(A-w)*c,A); d=N-Q; return cv2.remap(i,(XX+d*ux).astype(np.float32),(YY+d*uy).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
def push(a,b,p,ang=0):    # altes Bild wird vom neuen nach oben weggeschoben (p=Anteil), Kante schraeg und verwischt
    sl=np.tan(np.radians(ang)); A=tf(a,1,0,0,-p*.75); B=tf(b,1,0,0,(1-p)*.62); m=sm(YY+(XX-W*.5)*-sl*-1,H*(1-p)-26,H*(1-p)+26)[...,None]; return A*(1-m)+B*m
def frame(f):
    if f==0: return WHITE
    if f<=14: return fog(s('A',f),f)
    if f==15: return dirblur(tf(fog(s('A',f),f),1.04,-1.5,0,-.09),-35,38)
    if f==16: return push(dirblur(tf(fog(s('A',f),f),1.12,-4,0,0),-38,78),dirblur(tf(s('B',18),1.2,-8),-20,60),.30,-13)*.86
    if f==17: 
        n=dirblur(tf(s('B',18),1.10,-4,.01,.05),16,46); o=dirblur(tf(fog(s('A',14),14),1.3,-9,0,-.42),24,96)*.80; g=(.78*(1-sm(YY+(XX-W*.5)*.16,H*.12,H*.74)))[...,None]; return n*(1-g)+o*g
    if f==18: return mix(dirblur(tf(s('B',f),1.035,-1.2,0,.015),24,16),dirblur(tf(fog(s('A',14),14),1.35,-10,0,-.35),24,150)*.8,.24)
    if f in(30,32,39,40,41): return BLACK
    if f<=31: return s('B',f)
    if f in(33,34,37): return tf(s('B',f),1.42,0,.02,0,c=(.52,.45))
    if f in(35,36): return s('C',f)
    if f==38: return dirblur(zoomblur(tf(s('D',f),1.30,4),.10,(.5,.7)),52,46)
    if f<=61:
        d=s('D',f); d=lf(d,min(f,56),56,'ML'); d=dirblur(d,-38,44) if f==42 else dirblur(d,-38,12) if f==43 else d
        t=np.clip((f-44.4)/9.5,0,1)*.92
        if t>0:
            b=tf(s('B',28),1.65,0,-.02,-.10,c=(.52,.42)); g=sm(XX,W*.50,W*.60)*(1-sm(XX,W*.90,W*1.02)); g=g*t; d=d*(1-g[...,None])+(b*.86+d*.20)*g[...,None]
        if f<=56: return d
        if f==57: return dirblur(tf(d,1.02,0,0,.01),90,44)
        if f==58: return dirblur(tf(d,1.06,0,0,.035),90,104)
        e=s('E',f)
        if f==59: return mix(dirblur(tf(e,1.10,0,0,-.05),90,84),dirblur(tf(d,1.10,0,0,.07),90,120),.34)
        if f==60: return dirblur(tf(e,1.05,0,0,-.022),90,40)
        return dirblur(tf(e,1.02,0,0,-.008),90,12)
    if f<=74: return s('E',f)
    if f<=80: return mix(s('E',f),s('F',f),T[f])
    if f<=89: return s('F',f)
    if f in(90,92,93): return BLACK
    if f==91: return streak(tf(s('F',f),1.45,-14,-.02,.02),-58,(120,520),.10,5,W*.50,H*.42)
    if f<=101: return s('G',f)
    if f<=103: return blitz(s('G',f),f,101)
    if f==104: return blitz(sat(s('G',f),1.2),f,105)
    if f==105: return s('G',f)
    if f==106: return blitz(sat(s('G',f),1.35),f,105)
    if f<=121:
        i=s('H',f); 
        if f==107: i=tf(i,1.12,0,-.03,0)
        i=blitz(sat(i,1+.35*max(0,1-(f-107)/6)),f,116) if f<116 else i; return i*(ME['M'][f]/ME['M'][116]) if f>116 else i
    if f==122: return BLACK
    if f<=134: return lf(s('I',f),f,133)
    if f<=167:
        j=s('J',f)
        if f<=138: base=mix(s('I',f),j,T[f])
        else: base=j
        def over(b,k,t): 
            if t<=0: return b
            o=s(k,f); o=con(o,1.25,.5); w=screen(mul(b,o),b*o*.35); w=sat(w,1.1); g=lum(o)[...,None]; w=b*(.38+.62*sm(g,.25,.85))+o*.30*(1-sm(g,.5,.95)); w=mix(w,screen(w,b*.25),.6); return mix(b,np.clip(w*1.06,0,1),t)
        t1=.70*np.clip((f-135)/10,0,1)*(1-sm(f,147,154)); t2=.70*np.clip((f-146)/6,0,1)*(1-sm(f,154,157.5)); t3=.78*sm(f,155,158.5)*(1-np.clip((f-159)/7.5,0,1)**.8)
        b=over(over(over(base,'K1',t1),'K2',t2),'K3',t3)
        if f>=139: b=blitz(b,f,165)
        return b
    if f==168: return blitz(sat(s('J',f),1.15),f,165)
    if f==169: i=grain_bw(s('L',f)); return con(i,1.1,.4)*min(1,ME['M'][169]/_ml(_sm(i)))
    if f==170: return blitz(sat(s('J',f),1.4),f,165)
    if f==171: return np.where((YY<H*.33)[...,None],np.float32(1),expo(tf(np.clip(sat(s('J',f),1.8),0,1),.95,0,0,.32),2.9))
    if f<=186:
        i=s('L',f); c=[0,.0,.22,.40,.52,.62,.72,.80,.88,.95,1][min(10,max(0,f-172))]; i=mix(grain_bw(i),i,c)
        if f==172: i=con(blitz(i,f,184),1.6,.66)
        elif f<182: i=con(blitz(i,f,184),1.08)
        if f==178: i=dirblur(zoomblur(i,.05,(.55,.45)),35,26)
        if f==185: i=dirblur(tf(i,1.02,0,-.03,0),-4,44)
        if f==186: i=dirblur(tf(i,1.04,0,-.13,0),-4,92)
        return i
    if f<=194:
        L={187:24,188:26,189:34,190:40,191:62,192:70,193:62,194:34}[f]; i=dirblur(s(f'm{f}',f),2,L); return grain_bw(i)*.95 if f==191 else i
    if f<=210 and f!=208:
        i=s('M',f)
        if f==195: i=blur(dirblur(tf(i,1.05,0,.06,0),0,100),5)
        if f==196: i=dirblur(tf(i,1.01,0,.015,0),0,40)
        c={195:0,196:.25,197:.4,198:.7}.get(f,1); i=mix(grain_bw(i),i,c)
        return dirblur(tf(i,1.02,0,-.02,0),0,48) if f==210 else i
    if f==208: return s('N',f)
    if f==211: return dirblur(tf(s('N',f),1.05,0,-.07,0),0,78)
    if f==212: return BLACK
    if f<=218: return s('N',f)
    if f==219: return WHITE
    if f==220: return zoomblur(tf(s('N',f),1.02),.15,(.38,.5))
    if f==221: i=grain_bw(zoomblur(tf(s('O',f),1.25),.16,(.5,.4))); i=1-.80*i; return i**(np.log(.70)/np.log(max(.05,_ml(_sm(i)))))
    if f<=236: return s('O',f)
    if f in(237,245): return blitz(zoomblur(sat(s('O',f),1.25),.36,(.45,.5)),f,236)
    if f<=244:
        o=s('O',f); m=HM[f][...,None]; q=tf(s('D',50),.92+.012*(244-f),0,.215+.02*(f-238),.02)
        i=o*(1-m)+q*m
        if f==238: i=blitz(o,f,236)*(1-m)+expo(q,.55)*m; i=screen(i,(sm(XX,W*.50,W*.68)*.80)[...,None]*np.ones(3,np.float32))
        else: i=blitz(o,f,236)*(1-m)+expo(q,.35*max(0,(243-f)/4))*m
        return i
    if f<=258: return blitz(s('O',f),f,256)
    if f==259: return lf(s('O',f),259,258)
    if f==260: return dirblur(tf(s('O',f),1.06,0,-.20,0)*.72,0,62)
    if f<=275: return lf(tf(s('P',f),1+.05*np.exp(-(f-261)/1.2),0,0,.05*np.exp(-(f-261)/.8)),f,275)
    if f==276: return dirblur(tf(s('P',f),1.10,0,-.03,-.01),0,9)
    if f==277: return dirblur(tf(s('P',f),1.22,0,-.16,-.02),0,48)
    if f==278: return dirblur(tf(s('AA',420),1.25,0,.1,-.1),4,170)*np.array([.42,.50,.55],np.float32)
    if f==279: 
        q=tf(s('Q',f),1.10,0,.075,.03); return dirblur((q+tf(q,1,0,.035,0)+tf(q,1,0,-.05,0))/3,0,56)
    if f==280: return dirblur(tf(s('Q',f),1.03,0,.022,.01),0,24)
    if f<=294 or 297<=f<=301: return s('Q',f)
    if f==295: return blitz(dirblur(tf(s('Q',f),1.05,0,.03,0),0,58),f,294)
    if f in(296,303): return WHITE
    if f==302: return blur(dirblur(tf(s('R',305),1.10),0,22),2.5)
    if f==304: return np.clip(wave(np.clip(sat(expo(s('R',306),1.5),1.5),0,1),48,210,.93,.58),0,1)
    if f<=316: 
        i=s('R',f); return blur(tf(i,1+.03*max(0,(308-f)/3)),{305:3.2,306:1.2,307:.5}[f]) if f<308 else i
    if f<=319: k=f-317; return dirblur(tf(s('R',f),[1.03,1.15,1.3][k],[1,4,6][k],[.0,-.05,-.10][k],[-.03,-.20,-.36][k]),-36,[30,84,96][k])*[1,1.05,.85][k]
    if f<=334: SG=lambda f:np.clip(screen(s('S',f)*np.array([.6,.7,.8],np.float32),np.exp(-(((XX-W*.60)/(W*.17))**2+((YY-H*.18)/(H*.36))**2))[...,None]*np.array([.55,.85,1.0],np.float32)*1.0+np.exp(-(((XX-W*.60)/(W*.36))**2+((YY-H*.2)/(H*.7))**2))[...,None]*np.array([.08,.20,.42],np.float32)),0,1)
    if f<=331: e=np.exp(-(f-320)/.75); return lf(tf(SG(f),1+.04*e,0,.03*e,.17*e),min(f,325),325)
    if f<=334: return mix(SG(f),s('T',f),[.36,.62,.86][f-332])
    if f<=340: return s('T',f)
    if f<=342: return mix(s('T',f),s('U',f),[.40,.74][f-341])
    if f<=348: return s('U',f)
    if f==349: return screen(s('U',f)*.70,VS(351)*.05)
    if f==350: return screen(s('U',f)*.42,VS(351)*.15)
    if f==365: return s('W',f)
    if f<=367:
        i=VS(f)
        if f==367: i=dirblur(tf(i,1.08,0,0,.06),74,104)
        return i
    if f<=378: i=s('W',f)*(.70+.30*sm(f,366,371)); return dirblur(tf(i,1.03,0,0,.02),90,16) if f==368 else i
    if f in(379,382): return BLACK
    if f==380: return s('W',f)*.72
    if f==381: return s('W',f)*.2
    if f==383: return blitz(sat(s('W',f),1.35),f,378)
    if f<=397: return lf(tf(s('X',f),1+.03*np.exp(-(f-384)/.8),0,0,-.05*np.exp(-(f-384)/.6)),f,396)
    if f==398:
        a=ov(NT,3.1); g=np.clip(lum(dirblur(tf(a,1.5,80),88,190))*4.2,0,1)[...,None]; b=dirblur(ov(FB,2),90,140)
        i=expo(sat(s('X',f),1.5),.7); return np.clip(screen(i,screen(g*np.array([.25,.95,.85],np.float32),lum(b)[...,None]*np.array([.5,.9,.7],np.float32)*.7)),0,1)
    if f==399:
        y=grain_bw(s('Y',f)); a=dirblur(ov(NT,5),4,330); a=con(np.clip(lum(a)*3,0,1),1.3)[...,None]; m=lum(s('Y',f)); sky=sm(blur(m,4),.42,.62)[...,None]
        return np.clip(sky*(np.array([.02,.55,.95],np.float32)*(.45+.6*a)+a*.18)+(1-sky)*con(y,1.7,.33)*np.array([.05,.05,1.15],np.float32),0,1)
    if f==400: return dirblur(tf(s('Y',f),1.06,-3),-12,75)
    if f<=404: return s('Y',f)
    if f==405:
        i=s('Y',f); r=np.zeros_like(i)
        for c,(dx,b) in enumerate(((-70,42),(-20,34),(46,40))):
            e=(((XX-W*.33-dx)/(W*.43))**2+((YY-H*.16-dx*.3)/(H*.95))**2<1).astype(np.float32); e=cv2.resize(cv2.GaussianBlur(cv2.resize(e,(W//4,H//4)),(0,0),b/4),(W,H)); r[...,c]=i[...,c]*(1-e*.93)+e*.05
        l=np.exp(-((XX/(W*.16))**2+((YY-H*.05)/(H*.3))**2)); r+=l[...,None]*np.array([.85,.85,.1],np.float32); return np.clip(r,0,1)
    if f==406:
        g=sm(XX+YY*.3,W*.12,W*.75)[...,None]; i=s('Z',f); return np.clip(i*(g*np.array([1.05,1.15,1],np.float32)+(1-g)*np.array([.10,.13,.62],np.float32))+ (1-g)*np.array([.02,.0,.07],np.float32)+g*np.array([.02,.10,.10],np.float32),0,1)
    if f<=414: return s('Z',f)
    if f==415:
        a=tf(ov(FB,.6),1.5,24); b=tf(ov(FB,3),2.2,-38); i=expo(s('Z',f),1.7)*np.array([.75,.95,1.05],np.float32); i=screen(i,np.exp(-((XX-W*.38)/(W*.28))**2-((YY-H*.75)/(H*.45))**2)[...,None]*np.array([.35,.6,.8],np.float32)); i=screen(i,a*np.array([.55,.85,1],np.float32)); i=screen(i,b*np.array([.45,.8,.95],np.float32)*.8)
        l=np.exp(-((XX*.93+(YY-H*.5)*.37-W*.66)/7)**2)+.35*np.exp(-((XX*.93+(YY-H*.5)*.37-W*.70)/60)**2); i=screen(i,bulbs(16,-38,-250,250,.0,30,6.5,1)); i=screen(i,bulbs(18,-55,W*.42,H*1.05,.3,24,5.2,2)); return np.clip(screen(i,np.clip(l,0,1)[...,None]*np.array([.9,.97,1],np.float32)),0,1)
    if f==416:
        a=ov(NT,8.3); u=XX+np.sin(YY/H*2.6)*260; v=YY+((XX-W*.4)/W)**2*620-150; a=cv2.remap(dirblur(a,18,150),u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101); b=tf(ov(FB,1.2),1.7,-50)*(1-sm(XX,W*.1,W*.42))[...,None]
        a=np.clip(a*2.3,0,1); a=screen(a,bulbs(12,-32,-420,150,.9,28,6,3)*(1-sm(XX,W*.28,W*.40))[...,None]); return np.clip(screen(screen(a,dirblur(s('Z',414),25,300)*np.array([.4,.55,.9],np.float32)*.9),b*np.array([.4,.8,.9],np.float32)),0,1)
    if f<=429: return dirblur(s('AA',f),90,14 if f<420 else 0)
    if f==430: return mix(s('AA',f),np.full_like(BLACK,.70),.45)
    if f in(431,432):
        j=s('BB',f); l=sm(lum(expo(j,1.6 if f==431 else 1.0)),.02,.86)[...,None]; p=np.array([.95,.78,.95],np.float32) if f==431 else np.array([.90,.84,.93],np.float32)
        return np.clip(p*(1-l)+np.array([1.0,1.0,1.0],np.float32)*l+(sat(j,2)-.5)*(.05 if f==431 else .13),0,1)
    if f<=446: return blitz(sat(s('BB',f),1+.5*max(0,1-(f-433)/6)),f,445,2.4,1+.32*max(0,1-(f-433)/8))
    if f==447: return streak(tf(s('BB',f),1.12,10,-.08,.05),21,(90,430),.07,3,W*.60,H*.42)
    if f==448: return blur(dirblur(s('BZ',f),4,48),3.5)
    if f==449: return dirblur(tf(s('BZ',f),1.6,10,.28,-.05),15,190)
    if f in(450,451):
        i=s('CC',f); g=(1-sm(XX+YY*.2,W*.25,W*(1.25 if f==450 else 1.0)))[...,None]; k=(.62+.38*g) if f==450 else (.12+.16*g)
        c=np.array([.80,.80,1.0],np.float32)*(1-g)+np.array([.96,.86,1.0],np.float32)*g; return np.clip(mix(dirblur(i,0,60) if f==450 else i,c,k),0,1)
    if f<=460: return s('CC',f)
    if f<=463: k=f-461; return dirblur(tf(s('CC',f),[1.02,1.12,1.3][k],[0,3,5][k],0,[-.01,-.14,-.34][k]),[0,46,40][k],[14,92,130][k])*[1,.85,.55][k]
    if f<=481: return lf(tf(s('DD',f),1+.04*np.exp(-(f-464)/.8),0,.04*np.exp(-(f-464)/.6),.03*np.exp(-(f-464)/.6)),f,475)
    if f<=489: return s('EE',f)
    if f<=495 or f==497: return s('P1',f)
    if f<=504 or f==506: return s('P2',f)
    if f<=513: return s('P3',f)*(1-.03*(f-505))
    if f<=515: return mix(s('P3',f)*.75,s('L2',f)*.4,[T[514],T[515]][f-514])
    if f<=539: i=s('L2',f); z=min(1,ME['M'][max(f,517)]/ME['M'][539]); return .5*lf(i,max(f,517),539)+.5*i*z
    if f==540: return dirblur(zoomblur(s('L2',f),.13,(.3,.65),spin=-3),32,64)
    return fog(s('A2',f),f-530)
HM={}
def render(f):
    if 238<=f<=244 and f not in HM: HM[f]=head(f)
    i=frame(f); flat=f in(0,219,296,303)
    i=film(i,f,grain=.02 if flat else .034 if i.mean()>.02 else .012,hal=0 if flat else .28,vig=0 if flat or i.mean()>.74 else .14); i=text(i,f); free(f); return (np.clip(i,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); step=int(sys.argv[3]) if len(sys.argv)>3 else 1; os.makedirs(f'{HERE}/bilder',exist_ok=True)
    for f in range(a,b,step):
        try: cv2.imwrite(f'{HERE}/bilder/{f:04d}.png',render(f),[cv2.IMWRITE_PNG_COMPRESSION,1])
        except Exception as e: import traceback; print('FEHLER',f); traceback.print_exc()
