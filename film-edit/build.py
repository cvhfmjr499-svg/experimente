import json,cv2,numpy as np,sys,os,glob,subprocess
from fx import *
from foto import fahrt
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); J=json.load(open(f'{HERE}/szenen.json')); BILD=('.jpg','.jpeg','.png','.webp')
S={}
for k,v in J.items():   # eigener Clip oder eigenes Foto in meine_clips/<Szene>.* schlaegt den Standard
    e=[x for x in sorted(glob.glob(f'{HERE}/meine_clips/{k}.*')) if not x.endswith('.npy')]; o=v.get('eigener',{}) if e else {}; std=f'{HERE}/standard/{k}'+('.jpg' if 'parallaxe' in v else '.mp4'); d=e[0] if e else std
    t=((tuple(v.get('parallaxe',(14,0))),'' if e else v.get('art','')) if d.lower().endswith(BILD) else o.get('start',0))
    S[k]=(d, t, v['ab_frame'], v['frames'], o.get('tempo',1) if e else v['tempo'], o.get('zoom',1.05) if e else v['zoom'], o.get('x',.5) if e else v['x'], o.get('y',.5) if e else v['y'], v['look'], v['push'], 0 if e else v['spiegeln'])
KLC=dict(G=(.45,.62),J=(.6,.8),BB=(.42,.8))   # Staerke der Farbangleichung je Szene
TI={}   # Tiefenkarten je Szene und Bild (nah=1, fern=0)
def tk(k,f):
    s(k,f); d=TI.get((k,f))
    if d is not None: a,b=np.percentile(d,[.5,99.5]); return np.clip((cv2.resize(d.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)-a)/(b-a+1e-3),0,1)
    return sm(1-lum(blur(s(k,f),12)),.2,.9)
def load(k):
    f,t,f0,n,sp,z,cx,cy,rf,push,fl=S[k]; dur=n/20*sp+.2; fps=20/sp
    if f.lower().endswith(('.jpg','.jpeg','.png','.webp')): out,dd=fahrt(f,n,z,cx,cy,push,fl,t[0],t[1],f0); TI.update({(k,f0+i):x for i,x in enumerate(dd)})
    else: out=clip(f,t,f0,n,sp,z,cx,cy,push,fl)
    if rf is not None:
        s_=stats(out[len(out)//2].astype(np.float32)); out=[(clean(grade(x.astype(np.float32),s_,REF[rf],*KLC.get(k,(.7,.85))),k)*255+.5).astype(np.uint8) for x in out]
    else: out=[(x*255).astype(np.uint8) for x in out]
    return {f0+i:x for i,x in enumerate(out)}
def clip(f,t,f0,n,sp,z,cx,cy,push,fl):   # Tempo-Kurve: startet schnell und rollt weich aus
    dur=(n+3)/20*sp+.2; ramp=n>4; n2=2*(n+3)
    p=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',f,'-t',str(dur),'-vf',f'setpts=PTS/{sp},fps=40,scale=1920:1080:flags=lanczos:force_original_aspect_ratio=increase,crop=1920:1080','-frames:v',str(n2),'-pix_fmt','bgr24','-f','rawvideo','-'],capture_output=True).stdout
    a=np.frombuffer(p,np.uint8).reshape(-1,1080,1920,3); assert len(a),f
    r=np.random.default_rng(f0); ph=r.random(4)*6
    out=[]
    for i in range(n):
        x=a[min(int(round(2*(i if not ramp else (i+2.4*(1-np.exp(-i/2.4)))*(n-1)/(n+1.4)))),len(a)-1)].astype(np.float32)/255
        zz=z*(1+push*i)*1.02; w=1920/zz; h=w*H/W; q=(f0+i)/20
        sx=(np.sin(q*2.1+ph[0])+.5*np.sin(q*5.3+ph[1]))*2.4; sy=(np.sin(q*2.7+ph[2])+.5*np.sin(q*6.1+ph[3]))*2.0
        X=np.clip(cx*1920-w/2+sx,0,1920-w); Y=np.clip(cy*1080-h/2+sy,0,1080-h)
        x=cv2.warpAffine(x,np.float32([[w/W,0,X],[0,h/H,Y]]),(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP); out.append(np.clip(x[:,::-1] if fl else x,0,1).astype(np.float16))
    return out
def clean(i,k):
    if k=='F' and 'meine_clips' not in S['F'][0]:   # Schwarzweiss-Fassade bekommt Farbe: Tuerkis in Himmel und Schatten, Rot-Creme im Stein
        l=lum(i); y=np.linspace(0,1,i.shape[0])[:,None]; h=sm(l,.42,.66)*(1-sm(y,.35,.6)); n=cv2.resize(np.random.default_rng(2).random((9,20)).astype(np.float32),(i.shape[1],i.shape[0]),interpolation=cv2.INTER_CUBIC); t=np.stack([1.10-.26*sm(l,.15,.6),1.02-.02*l,.88+.22*sm(l,.15,.55)*(.5+n)],-1); t=t*(1-h[...,None])+h[...,None]*np.array([.98,1.03,.80],np.float32); return np.clip(np.clip(i*.80+.01,0,1)*t,0,1).astype(np.float32)   # kein Violettstich: Magenta/Lila wird zu warmem Herbstton (Nachtszene ausgenommen)
    if k in('R','BB'): return np.clip(i,0,1)
    L=cv2.cvtColor(np.clip(i,0,1).astype(np.float32),cv2.COLOR_BGR2LAB); a,b=L[...,1].copy(),L[...,2].copy()
    b2=b+np.clip(np.maximum(a,0)*.95-b,0,60)*sm(a,1,7); L[...,2]=b2
    if k=='DD': w=sm(-b2,-3,6); L[...,1]=np.maximum(a,-4)*(1-w)-(14+.10*L[...,0])*w; L[...,2]=np.where(w>0,b2*(1-w)-5*w,b2)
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
def head(f):
    i=s('O',f)
    if 'meine_clips' not in S['O'][0]:   # Kopf ueber die Tiefenkarte freistellen
        d=sm(tk('O',f),.50,.60); p=np.array([(.29,0),(.68,0),(.66,.5),(.61,.80),(.585,.855),(.49,.97),(.40,.80),(.355,.775),(.29,.5)]); m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[np.int32(p*[W,H])],1.); return cv2.GaussianBlur((d*cv2.GaussianBlur(m,(0,0),3)).astype(np.float32),(0,0),1.8)
    g=np.full((H//3,W//3),cv2.GC_PR_BGD,np.uint8); j=(cv2.resize(RAWO(f),(W//3,H//3),interpolation=cv2.INTER_AREA)*255).astype(np.uint8)
    h,w=g.shape; g[:int(h*.10),:]=0; g[:,:int(w*.2)]=0; g[int(h*.25):int(h*.7),int(w*.42):int(w*.58)]=cv2.GC_PR_FGD; g[int(h*.35):int(h*.6),int(w*.46):int(w*.55)]=1; cv2.ellipse(g,(int(w*.62),int(h*.30)),(int(w*.13),int(h*.13)),-8,0,360,1,-1); g[int(h*.86):,int(w*.70):]=0
    cv2.grabCut(j,g,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK); m=((g==1)|(g==3)).astype(np.float32); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5))); return cv2.GaussianBlur(cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),2.5)
def RAWO(f): return s('O',f)
def grain_bw(i): return np.repeat(lum(i)[...,None],3,2)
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
def auf(i,f,lo=-1.6,hi=1.6,w=1.,dunst=None):   # gemessene Helligkeit des Originals treffen; dunst = Schleierfarbe, wenn Belichten nicht reicht
    j=_sm(i); z=ME['M'][f]*w+_ml(j)*(1-w); a,b=lo,hi
    for _ in range(12):
        e=(a+b)/2
        if _ml(expo(j,e))<z: a=e
        else: b=e
    i=expo(i,(a+b)/2); m=_ml(_sm(i))
    if dunst is not None and m<z: i=i+(np.array(dunst,np.float32)-i)*min(.30,(z-m)/max(.05,_ml(np.array(dunst,np.float32)[None,None])-m))
    return i
def gam(i,f,lo=.55,hi=2.6):   # wie auf(), aber Lichter bleiben strahlend weiss
    j=_sm(i); z=ME['M'][f]; a,b=lo,hi
    for _ in range(12):
        g=(a+b)/2
        if _ml(j**g)>z: a=g
        else: b=g
    return np.clip(i,0,1)**((a+b)/2)
# ================== DIE TIMELINE ==================
def fog(i,f):
    n=cv2.resize(cv2.GaussianBlur(np.random.default_rng(3).random((9,40)).astype(np.float32),(0,0),1.2),(W+200,H),interpolation=cv2.INTER_CUBIC)[:,f%551//4:][:,:W]
    a=1-sm(YY+(n-.5)*150+(XX-W*.4)*-.05,H*.28,H*.50); i=con(i,1.2,.45)*(.62+.16*sm(YY,H*.4,H))[...,None]*np.array([.85,.95,1.08],np.float32); return mix(i,np.broadcast_to(np.array([.60,.745,.765],np.float32),i.shape),(a*.96)[...,None])
def VS(f):    # Tal: Himmel brennt aus, Berge fast Silhouette; schneller Zoom-Out der weich ausrollt
    b=s('V',f); l=cv2.GaussianBlur(lum(b),(0,0),3); m=(sm(l,.50,.66)*(1-sm(YY,H*.27,H*.40))*(1-sm(XX,W*.70,W*.80))*sm(XX,W*.23,W*.31))[...,None]; g=lambda cx,cy,rx,ry:np.exp(-(((XX-W*cx)/(W*rx))**2+((YY-H*cy)/(H*ry))**2))
    i=con(sat(b,1.0),1.55,.60)*np.array([.33,.40,.42],np.float32)*(1-.45*sm(YY,H*.30,H))[...,None]*(1-.35*sm(np.abs(XX-W*.52),W*.2,W*.5))[...,None]; sky=np.stack([.70+.3*g(.55,.2,.22,.4),.86+.14*g(.55,.2,.26,.45),np.ones_like(XX)],-1); i=i*(1-m)+sky*m
    q=np.clip(1.0*g(.55,.22,.15,.26)+.17*g(.55,.28,.30,.50),0,1); i=screen(i,np.stack([q**2.6,q**1.7,q**1.05],-1).astype(np.float32)*.86); i=flare(i,.55,.17,.62*(1-.4*sm(f,353,362)),(.50,.80,1.),.55,1.25)
    k=1+.62*np.exp(-max(0,f-351)/2.4); return np.clip(tf(i.astype(np.float32),k,0,0,.02*(k-1),c=(.52,.22)),0,1)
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
        t=np.clip((f-44.4)/9.5,0,1)*.97
        if t>0:
            b=con(sat(expo(s('EY',f),.9),.72),1.35,.40)*np.array([.78,.93,1.04],np.float32); b=np.clip(b,0,1); g=sm(XX,W*.47,W*.62)*(1-sm(XX,W*.90,W*1.02)); g=g*t; d=d*(1-g[...,None])+(b*.86+d*.20)*g[...,None]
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
    if f==91: return GL91(f)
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
        if f>=139: b=auf(b,f,-1,2.6,1.,(.80,.95,.96))
        return b
    if f==168: return JH(f)
    if f==169: i=grain_bw(s('L',f)); return con(i,1.1,.4)*min(1,ME['M'][169]/_ml(_sm(i)))
    if f==170: return JH(f)
    if f==171:
        j=s('J',f); m=sm(lum(blur(j,1)),.24,.46)[...,None]; q=np.clip(con(sat(expo(j,1.6),1.5),1.2,.4)*np.array([.75,1.05,.85],np.float32)+.10,0,1)*(1-m)+m; o=np.ones((H,W,3),np.float32); y=int(H*.34); o[y:]=cv2.resize(q,(int(W*.86),int(H*.86)))[:H-y,:].copy() if 0 else cv2.warpAffine(q,np.float32([[.86,0,W*.03],[0,.86,0]]),(W,H-y),borderValue=(1,1,1)); return o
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
    if f==220: return radial(tf(s('N',f),1.02),.30,(.38,.5),.12)
    if f==221: return TB221(f)
    if f<=236: return s('O',f)
    if f in(237,245): return blitz(radial(sat(tf(s('O',f),1.06),1.25),.62,(.47,.42),.15),f,236)
    if f<=244:
        o=s('O',f); m=HM[f][...,None]; q=tf(s('L',f-62),1.0+.02*(244-f),0,-.17+.02*(f-238),-.05) if 'meine_clips' not in S['D'][0] else tf(s('D',50),.92+.012*(244-f),0,.215+.02*(f-238),.02)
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
    if f==304: return wellenlinien(s('R',306))
    if f<=316: 
        i=s('R',f); return blur(tf(i,1+.03*max(0,(308-f)/3)),{305:3.2,306:1.2,307:.5}[f]) if f<308 else i
    if f<=319: k=f-317; r=s('R',f); r=screen(r,np.clip(r-.5,0,1)*[0,1.2,1.0][k]); return dirblur(tf(r,[1.03,1.15,1.3][k],[1,4,6][k],[.0,-.05,-.10][k],[-.03,-.20,-.36][k]),-36,[30,92,104][k])*[1,1.0,.75][k]
    if f<=334: SG=lambda f:np.clip(screen(s('S',f)*np.array([.6,.7,.8],np.float32),np.exp(-(((XX-W*.60)/(W*.17))**2+((YY-H*.18)/(H*.36))**2))[...,None]*np.array([.55,.85,1.0],np.float32)*1.0+np.exp(-(((XX-W*.60)/(W*.36))**2+((YY-H*.2)/(H*.7))**2))[...,None]*np.array([.08,.20,.42],np.float32)),0,1); SF=lambda f:flare(SG(f),.60,.18,.45,(.45,.78,1.),.45)
    if f<=331: e=np.exp(-(f-320)/.75); return (1-.55*(1-sm(f,325,333))*sm(np.abs(XX-W*.60),W*.16,W*.42))[...,None]*lf(tf(SF(f),1+.04*e,0,.03*e,.17*e),min(f,325),325)
    if f<=334: return mix(SF(f),s('T',f),[.36,.62,.86][f-332])
    if f<=340: return s('T',f)
    if f<=342: return mix(s('T',f),s('U',f),[.40,.74][f-341])
    if f<=348: return s('U',f)
    if f==349: return screen(s('U',f)*.70,VS(351)*.05)
    if f==350: return screen(s('U',f)*.42,VS(351)*.15)
    if f==365: return s('W',f)
    if f<=367:
        i=gam(VS(f),f)
        if f==367: i=dirblur(tf(i,1.08,0,0,.06),74,104)
        return i
    if f<=378: i=s('W',f)*(.70+.30*sm(f,366,371)); return dirblur(tf(i,1.03,0,0,.02),90,16) if f==368 else i
    if f in(379,382): return BLACK
    if f==380: return s('W',f)*.72
    if f==381: return s('W',f)*.2
    if f==383: return blitz(sat(s('W',f),1.35),f,378)
    if f<=397: return lf(tf(s('X',f),1+.03*np.exp(-(f-384)/.8),0,0,-.05*np.exp(-(f-384)/.6)),f,396)
    if f==398: return LM398(f)
    if f==399: return LM399(f)
    if f==400: return dirblur(tf(s('Y',f),1.06,-3),-12,75)
    if f<=404: return s('Y',f)
    if f==405:
        i=s('Y',f); r=np.zeros_like(i)
        for c,(dx,b) in enumerate(((60,60),(0,44),(-90,40))):
            e=(((XX-W*.33-dx)/(W*.43))**2+((YY-H*.16-dx*.3)/(H*.98))**2<1).astype(np.float32); e=cv2.resize(cv2.GaussianBlur(cv2.resize(e,(W//4,H//4)),(0,0),b/4),(W,H)); r[...,c]=i[...,c]*(1-e*.93)+e*.05
        l=np.exp(-((XX/(W*.16))**2+((YY-H*.05)/(H*.3))**2)); r+=l[...,None]*np.array([.85,.95,.1],np.float32); return np.clip(r,0,1)
    if f==406:
        g=sm(XX+YY*.3,W*.12,W*.75)[...,None]; i=con(s('Z',f),1.15,.3); return np.clip(i*(g*np.array([1.15,1.32,.92],np.float32)+(1-g)*np.array([.12,.16,1.0],np.float32))+(1-g)*np.array([.015,.0,.06],np.float32)+g*np.array([.05,.06,.0],np.float32),0,1)
    if f<=414: return s('Z',f)
    if f==415: return LM415(f)
    if f==416: return LM416(f)
    if f<=429: return dirblur(s('AA',f),90,14 if f<420 else 0)
    if f==430: return mix(s('AA',f),np.full_like(BLACK,.70),.45)
    if f in(431,432):
        j=s('BB',f); l=sm(lum(expo(j,1.6 if f==431 else 1.0)),.02,.86)[...,None]; p=np.array([.95,.78,.95],np.float32) if f==431 else np.array([.90,.84,.93],np.float32)
        return np.clip(p*(1-l)+np.array([1.0,1.0,1.0],np.float32)*l+(sat(j,2)-.5)*(.05 if f==431 else .13),0,1)
    if f<=446: return blitz(sat(s('BB',f),1+.5*max(0,1-(f-433)/6)),f,445,2.4,1+.32*max(0,1-(f-433)/8))
    if f==447: return GL447(f)
    if f==448: return blur(dirblur(s('BZ',f),4,48),3.5)
    if f==449: return dirblur(tf(s('BZ',f),1.6,10,.28,-.05),15,190)
    if f in(450,451):
        i=s('CC',f); g=(1-sm(XX+YY*.2,W*.25,W*(1.25 if f==450 else 1.0)))[...,None]; k=(.62+.38*g) if f==450 else (.12+.16*g)
        c=np.array([.80,.80,1.0],np.float32)*(1-g)+np.array([.74,.90,1.0],np.float32)*g; k=k*.88; return np.clip(mix(dirblur(expo(i,.5),0,30) if f==450 else i,c,k),0,1)
    if f<=460: return s('CC',f)
    if f<=463: k=f-461; return dirblur(tf(con(s('CC',f),1+.25*(k>0),.36),[1.02,1.12,1.3][k],[0,3,5][k],0,[-.01,-.14,-.34][k]),[0,46,40][k],[14,92,130][k])*np.array([[1,1,1],[1.0,1.18,1.42],[.62,.72,.90]][k],np.float32)
    if f<=481: return lf(tf(s('DD',f),1+.04*np.exp(-(f-464)/.8),0,.04*np.exp(-(f-464)/.6),.03*np.exp(-(f-464)/.6)),f,475)
    if f<=489: return s('EE',f)
    if f<=495 or f==497: return s('P1',f)
    if f<=504 or f==506: return s('P2',f)
    if f<=513: return s('P3',f)*(1-.03*(f-505))
    if f<=515: return mix(s('P3',f)*.75,s('L2',f)*.4,[T[514],T[515]][f-514])
    if f<=539: i=s('L2',f); z=min(1,ME['M'][max(f,517)]/ME['M'][539]); return .5*lf(i,max(f,517),539)+.5*i*z
    if f==540: return dirblur(zoomblur(s('L2',f),.13,(.3,.65),spin=-3),32,64)
    return fog(s('A2',f),f-530)
def JH(f):    # Palme gegen ausgebrannten Himmel
    j=s('J',f); m=sm(lum(blur(j,1)),.24,.62)[...,None]; q=np.clip(sat(expo(j,.9),1.5)*np.array([.85,1.05,.95],np.float32),0,1); return q*(1-m)+np.array([.90,.985,.985],np.float32)*m
STO=f'{HERE}/standard/R.jpg'
HM={}; HITS={107:1,172:1,197:.6,222:1,246:.8,281:.4,305:1,351:.6,383:.9,401:.6,417:.8,433:1,452:.5}   # Schlaege: 1 = harter Beat
def GL91(f):
    i=con(tf(s('F',f),1.20,-9,.0,.03),1.15,.5); l=cv2.GaussianBlur(lum(i),(0,0),4); q=np.percentile(l,[38,62]); i=sortieren(i,-58,0,q[0]*1.15,lang=560,seed=5,zahn=110,weich=11); return sortieren(i,-90,q[1],.86,lang=120,seed=6,zahn=40)
def GL447(f):
    i=tf(s('BB',f),1.12,0,-.02,.10); return zug(i,20,W*.64,H*.55,.27,(0,70),3,gegen=110)
def TB221(f):
    o=tf(s('O',f),1.22,0,0,-.02,c=(.5,.4)); d=tf(tk('O',f),1.22,0,0,-.02,c=(.5,.4))[...,None]; n=1-grain_bw(o); i=np.clip(.10+.62*d+.42*(n-.35),0,1).repeat(1,2)*np.ones(3,np.float32); i=radial(blur(con(i.astype(np.float32),1.25,.5),1.6),.22,(.55,.40),.24); return i**(np.log(.70)/np.log(max(.05,_ml(_sm(i)))))
def STOFF(f): i=cv2.imread(STO); STH=len(i); return cv2.resize(i[int(.42*STH):int(.80*STH)],(W,H)).astype(np.float32)/255
def LM398(f):
    x=s('X',f); a=con(s('X',392),2.6,.42); fl=lambda t:(70*np.sin(t*5.2)+30*np.sin(YY/90)*t,-150*t+60*np.cos(t*5.2)); v=lum(schwenk(np.clip(a,0,1),fl,34)); v=np.clip((v-cv2.GaussianBlur(v,(0,0),60))*3.0+.34,0,1)[...,None]
    i=blitz(sat(x,1.5),f,396); i=screen(i,v*np.array([.38,.80,.50],np.float32)*(.35+.65*sm(YY,H*.15,H*.45))[...,None]); g=np.exp(-((XX-W*.93)/(W*.22))**2-((YY-H*.62)/(H*.5))**2)[...,None]; i=screen(i,g*np.array([.0,.72,.78],np.float32))
    return screen(i,lichtmalen(buendel([(.36,-.1),(.355,.12),(.35,.3)],4,.028,[(.2,1,1)],(6,12),(.4,.8),3,(34,40)),1,6)*.8)
def LM399(f):
    y=s('Y',f); m=lum(blur(y,3)); sky=sm(m,.42,.60)*(1-sm(YY,H*.55,H*.80)); sky=blur(sky.astype(np.float32),1.5)[...,None]; B=buendel([(-.1,.30),(.2,.16),(.5,.26),(.75,.10),(1.1,.16)],34,.022,[(.0,.72,1),(.05,.9,1),(.02,.42,1)],(3,30),(.08,.55),7,wirr=.05)
    a=blur(lichtmalen(B,1,22),5); a=dirblur(a,6,110); a=mix(a,schwenk(np.clip(STOFF(f)*2.4,0,1),lambda t:(420*t,60*np.sin(t*4))),.25); c=np.array([.0,.42,.92],np.float32)*(.72+.2*np.sin(XX/310))[...,None]+a*np.array([.12,.55,.35],np.float32)
    l=grain_bw(y); land=np.clip(con(l,1.9,.30),0,1)*np.array([.02,.03,.95],np.float32); return np.clip(sky*c+(1-sky)*land,0,1)
def LM415(f):
    z=s('Z',f); i=expo(sat(z,1.4),1.5); i=screen(i,np.exp(-((XX-W*.30)/(W*.24))**2-((YY-H*.85)/(H*.40))**2)[...,None]*np.array([.50,.80,1.0],np.float32)); L=[(.45,.88,1.)]
    a=lichtmalen(buendel([(-.05,.72),(.12,.56),(.30,.55),(.44,.62)],15,.034,L,(6,9),(.55,1),1,(17,19)),1,8); b=lichtmalen(buendel([(.60,-.05),(.52,.22),(.42,.55)],12,.024,L,(5,8),(.55,1),2,(36,24)),1,8); c=lichtmalen(buendel([(.73,.05),(.62,.55),(.53,1.05)],6,.011,L,(4,6),(.5,.95),3,(22,16)),1,8)
    v=blur(lichtmalen(buendel([(.95,-.05),(.86,.35),(.80,.70)],7,.028,[(.35,.85,.95)],(26,60),(.12,.30),4),1,20),9); h=np.zeros_like(YY); cv2.fillConvexPoly(h,np.int32([[W*.41,0],[W*.62,0],[W*.55,H*.42],[W*.43,H*.36]]),1.); i=i*(1-.62*blur(h,14))[...,None]
    d=lichtmalen([([(.785,.0),(.70,.52),(.615,1.02)],(.93,.98,1),11,1.)],1,14); 
    for e in(a,b,c,v,d): i=screen(i,e)
    return i
def LM416(f):
    n=np.random.default_rng(5).random((60,400,1)).astype(np.float32); t=cv2.resize(n,(W,H),interpolation=cv2.INTER_CUBIC); bg=dirblur(np.repeat(t[...,None],3,2) if t.ndim==2 else np.repeat(t,3,2),-78,120); i=bg*.10+np.array([.12,.17,.27],np.float32)*(.72+.5*sm(XX,W*.25,W*.75)*(1-sm(YY,H*.45,H)))[...,None]
    y=lichtmalen(buendel([(.02,-.05),(.05,.25),(.15,.62)],17,.020,[(.42,.80,.93)],(5,9),(.5,1),1,(26,20)),1,7); y2=lichtmalen(buendel([(.14,.42),(.24,.20),(.42,.12),(.62,.10)],13,.030,[(.42,.80,.93)],(5,8),(.4,.9),2,(38,22)),1,7)*(1-sm(XX,W*.34,W*.62))[...,None]
    g=np.exp(-((XX-W*.20)/(W*.15))**2-((YY-H*.12)/(H*.30))**2)[...,None]; i=i+g*np.array([.14,.40,.46],np.float32); w=lichtmalen([([(.215,.60),(.20,.45),(.24,.30),(.36,.20),(.64,.13)],(.86,.96,1),11,1.),([(.15,1.02),(.17,.86),(.25,.70),(.42,.60),(.60,.545)],(.82,.93,1),7,.9),([(.0,.86),(.12,.80),(.28,.785)],(.70,.88,1),4,.6),([(.235,.95),(.225,.62),(.30,.36),(.45,.27),(.67,.21)],(.50,.80,.90),26,.42)],1,9)
    s_=blur(lichtmalen(buendel([(.30,1.05),(.36,.82),(.48,.62),(.64,.52),(.80,.56)],15,.017,[(.62,.52,.20),(.70,.60,.30),(.55,.42,.12)],(10,30),(.10,.32),3),1,22),3); q=np.exp(-((XX-W*1.0)/(W*.30))**2-((YY-H*1.08)/(H*.32))**2)[...,None]*np.array([.40,.60,.78],np.float32)
    for e in(y,y2,s_,w,q): i=screen(i,e)
    return np.clip(i,0,1).astype(np.float32)
def render(f):
    if 238<=f<=244 and f not in HM: HM[f]=head(f)
    i=frame(f); flat=f in(0,219,296,303)
    if not flat and f not in(304,): x,y,r,z=beben(f,HITS,.55); i=tf(i,1+z,r,x,y) if abs(x)+abs(y)+abs(r)+z>2e-4 else i
    i=film(i,f,grain=.02 if flat else .034 if i.mean()>.02 else .012,hal=0 if flat else .28,vig=0 if flat or i.mean()>.74 else .14); i=text(i,f); free(f); return (np.clip(i,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); step=int(sys.argv[3]) if len(sys.argv)>3 else 1; os.makedirs(f'{HERE}/bilder',exist_ok=True)
    for f in range(a,b,step):
        try: cv2.imwrite(f'{HERE}/bilder/{f:04d}.png',render(f),[cv2.IMWRITE_PNG_COMPRESSION,1])
        except Exception as e: import traceback; print('FEHLER',f); traceback.print_exc()
