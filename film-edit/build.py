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
        s_=stats(out[len(out)//2].astype(np.float32)); out=[(clean(grade(x.astype(np.float32),s_,REF[rf]),k)*255+.5).astype(np.uint8) for x in out]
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
def head(f):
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
# ================== DIE TIMELINE ==================
def fog(i,f):
    n=cv2.resize(cv2.GaussianBlur(np.random.default_rng(3).random((9,40)).astype(np.float32),(0,0),1.2),(W+200,H),interpolation=cv2.INTER_CUBIC)[:,f%551//4:][:,:W]
    a=1-sm(YY+(n-.5)*150+(XX-W*.4)*-.05,H*.28,H*.50); i=con(i,1.2,.45)*(.62+.16*sm(YY,H*.4,H))[...,None]*np.array([.85,.95,1.08],np.float32); return mix(i,np.broadcast_to(np.array([.60,.745,.765],np.float32),i.shape),(a*.96)[...,None])
def frame(f):
    if f==0: return WHITE
    if f<=14: return fog(s('A',f),f)
    if f==15: return dirblur(tf(fog(s('A',f),f),1.03,-3),-32,55)
    if f==16: return dirblur(tf(fog(s('A',f),f),1.2,-14,0,-.04),-30,210)*.92
    if f==17: return mix(dirblur(tf(s('A',f),1.4,-24,.05,-.15),20,190)*.6,dirblur(tf(s('B',f),1.25,-14,.02,.33),12,240),.45)
    if f==18: return mix(dirblur(s('A',f)*.6,20,240),blur(tf(s('B',f),1.04,-1.5,0,.03),3),.8)
    if f in(30,32,39,40,41): return BLACK
    if f<=31: return s('B',f)
    if f in(33,34,37): return tf(s('B',f),1.42,0,.02,0,c=(.52,.45))
    if f in(35,36): return s('C',f)
    if f==38: return zoomblur(dirblur(tf(s('D',f),1.35,3),8,70),.10)
    if f<=61:
        d=s('D',f); d=dirblur(lumafade(d,.42),-10,60) if f==42 else lumafade(d,sm(f,41,52)*.55+.5)
        t=sm(f,45,51)*.82
        if t>0:
            b=tf(s('B',28),1.65,0,-.02,.10,c=(.52,.42)); g=sm(XX,W*.50,W*.60)*(1-sm(XX,W*.90,W*1.02)); g=g*t; d=d*(1-g[...,None])+(b*.86+d*.20)*g[...,None]
        if f<=56: return d
        if f==57: return dirblur(d,90,95)
        if f==58: return dirblur(tf(d,1.05,0,0,-.03),90,230)
        e=s('E',f)
        if f==59: return mix(dirblur(tf(d,1.1,0,0,-.1),90,300),dirblur(tf(e,1.25,0,0,.12),90,300),.78)
        if f==60: return dirblur(tf(e,1.14,0,0,.06),90,150)
        return dirblur(tf(e,1.05,0,0,.02),90,30)
    if f<=74: return s('E',f)
    if f<=81: return mix(s('E',f),s('F',f),sm(f,74,82))
    if f<=89: return s('F',f)
    if f in(90,92,93): return BLACK
    if f==91: return stretch(tf(s('F',f),1.7,-24,-.03,0),52,230,5)
    if f<=101: return s('G',f)
    if f<=103: return s('G',f)*(.72 if f==102 else .4)
    if f==104: return expo(s('G',f),1.5)
    if f==105: return s('G',f)
    if f==106: return expo(s('G',f),2.6)
    if f<=121:
        i=s('H',f); 
        if f==107: i=tf(i,1.12,0,-.03,0)
        i=expo(sat(i,1+.35*max(0,1-(f-107)/6)),dec(f,107,9,2.3)); return i*(1-sm(f,117.5,121.2))
    if f==122: return BLACK
    if f<=134: return lumafade(s('I',f),.40 if f==123 else 1)*( .8 if f==123 else 1)
    if f<=167:
        j=s('J',f)
        if f<=138: base=mix(s('I',f),j,sm(f,134,139))
        else: base=j
        def over(b,k,t): 
            if t<=0: return b
            o=s(k,f); o=con(o,1.25,.5); w=screen(mul(b,o),b*o*.35); w=sat(w,1.1); g=lum(o)[...,None]; w=b*(.38+.62*sm(g,.25,.85))+o*.30*(1-sm(g,.5,.95)); w=mix(w,screen(w,b*.25),.6); return mix(b,np.clip(w*1.06,0,1),t)
        t1=sm(f,136,140)*(1-sm(f,146,151)); t2=sm(f,147,150)*(1-sm(f,154,158)); t3=sm(f,155,159)*(1-sm(f,161,168)*.75)
        b=over(over(over(base,'K1',t1),'K2',t2),'K3',t3)
        if 139<=f<146: b=b*(1-.045*(f-139))
        if 146<=f<154: b=expo(b,dec(f,146,8,1.35))
        if 154<=f: b=expo(b,dec(f,154,13,2.1,1.3))
        if f==167: b=b*.55
        return b
    if f==168: return expo(s('J',f),1.8)
    if f==169: return grain_bw(s('L',f))*.5
    if f==170: return expo(sat(s('J',f),1.4),2.0)
    if f==171: return np.where((YY<H*.33)[...,None],np.float32(1),expo(tf(np.clip(sat(s('J',f),1.8),0,1),.95,0,0,.32),2.9))
    if f<=186:
        i=s('L',f); c=[0,.0,.22,.40,.52,.62,.72,.80,.88,.95,1][min(10,max(0,f-172))]; i=mix(grain_bw(i),i,c)
        if f==172: i=con(expo(i,2.4),1.7,.62)
        elif f<182: i=con(expo(i,dec(f,172,9,1.5)),1.12)
        if f==178: i=zoomblur(i,.09,(.55,.45))
        if f==185: i=dirblur(i,-4,85)
        if f==186: i=dirblur(tf(i,1.05,0,-.04,0),-4,170)
        return i
    if f<=194:
        L={187:42,188:30,189:36,190:36,191:75,192:120,193:85,194:26}[f]; i=dirblur(s(f'm{f}',f),2,L); return grain_bw(i)*.95 if f==191 else i
    if f<=210 and f!=208:
        i=s('M',f)
        if f==195: i=dirblur(i,0,110)
        if f==196: i=dirblur(i,0,38)
        c={195:0,196:.25,197:.4,198:.7}.get(f,1); i=mix(grain_bw(i),i,c)
        return dirblur(blur(i,3),0,55) if f==210 else i
    if f==208: return s('N',f)
    if f==211: return dirblur(tf(s('N',f),1.08,0,.04,0),0,140)
    if f==212: return BLACK
    if f<=218: return s('N',f)
    if f==219: return WHITE
    if f==220: return zoomblur(s('N',f),.24,(.42,.45))
    if f==221: i=grain_bw(zoomblur(tf(s('O',f),1.25),.16,(.5,.4))); return np.clip(1.02-con(i,.95),0,1)
    if f<=236: return s('O',f)
    if f in(237,245): return expo(zoomblur(sat(s('O',f),1.25),.42,(.5,.42)),1.35)
    if f<=244:
        o=s('O',f); m=HM[f][...,None]; p=tf(s('IN',f),1.0+.01*(244-f)); q=p
        i=o*(1-m)+q*m
        if f==238: i=expo(i,1.9); i=screen(i,(sm(XX,W*.45,W*.62)*.75)[...,None]*np.ones(3,np.float32))
        else: i=expo(i,dec(f,239,5,1.0))
        return i
    if f<=258: return expo(s('O',f),dec(f,246,8,1.45))
    if f==259: return lumafade(s('O',f),.75)*.9
    if f==260: return dirblur(tf(s('O',f),1.1,0,-.1,0)*.7,0,130)
    if f<=275: return lumafade(s('P',f),[.33,.55,.63,.70,.77,.83,.88,.93,1][min(8,f-261)])
    if f==276: return dirblur(tf(s('P',f),1.06,0,-.02,0),0,18)
    if f==277: return dirblur(tf(s('P',f),1.10,0,-.10,0),0,75)
    if f==278: return dirblur(tf(s('P',f),1.5,-8,-.3,-.1),-8,260)*.8
    if f==279: return dirblur(tf(s('Q',f),1.15,0,.12,0),0,260)
    if f==280: return dirblur(tf(s('Q',f),1.04,0,.03,0),0,60)
    if f<=294 or 297<=f<=301: return s('Q',f)
    if f==295: return expo(dirblur(tf(s('Q',f),1.03,0,.02,0),0,80),1.5)
    if f in(296,303): return WHITE
    if f==302: return blur(dirblur(tf(s('R',f),1.12),0,30),7)
    if f==304: return wave(s('R',f),70,300,.93,.58)
    if f<=316: 
        i=s('R',f); return blur(tf(i,1+.05*max(0,(308-f)/3)),max(0,(308-f)*2.2)) if f<308 else i
    if f<=319: k=f-317; return dirblur(tf(s('R',f),[1.03,1.15,1.3][k],[1,4,6][k],[.0,-.06,-.12][k],[-.02,-.22,-.42][k]),-32,[45,130,190][k])
    if f<=334: SG=lambda f:np.clip(screen(s('S',f)*np.array([.6,.7,.8],np.float32),np.exp(-(((XX-W*.60)/(W*.17))**2+((YY-H*.18)/(H*.36))**2))[...,None]*np.array([.55,.85,1.0],np.float32)*1.0+np.exp(-(((XX-W*.60)/(W*.36))**2+((YY-H*.2)/(H*.7))**2))[...,None]*np.array([.08,.20,.42],np.float32)),0,1)
    if f<=331: return lumafade(SG(f),[.30,.5,.62,.72,.8,.88,.94,1][min(7,f-320)])
    if f<=334: return mix(SG(f),s('T',f),[.42,.68,.88][f-332])
    if f<=340: return s('T',f)
    if f<=342: return mix(s('T',f),s('U',f),[.48,.76][f-341])
    if f<=348: return s('U',f)
    if f==349: return mix(s('U',f)*.72,s('V',f)*.5,.18)
    if f==350: return mix(s('U',f)*.35,s('V',f)*.5,.4)
    if f==365: return s('W',f)
    if f<=367:
        k=1+.42*(1-sm(f,349,359)); i=tf(s('V',f),k,0,0,.10*(k-1),c=(.42,.4)); i=con(i,1.35,.66)*np.array([.42,.52,.62],np.float32)
        g=lambda cx,cy,rx,ry:np.exp(-(((XX-W*cx)/(W*rx))**2+((YY-H*cy)/(H*ry))**2)); q=np.clip(.72*g(.56,.16,.085,.17)+.34*g(.56,.24,.22,.40)+.12*g(.56,.3,.5,.9),0,1)
        i=screen(i,np.stack([q**1.55,q**1.05,q**.72],-1).astype(np.float32)); i=screen(i,(g(.56,.16,.06,.12)[...,None]*.8).astype(np.float32))   # Sonnenschein
        if f==367: i=dirblur(i,78,120)
        return i
    if f<=378: return s('W',f)*(.55+.45*sm(f,366,371))
    if f in(379,382): return BLACK
    if f==380: return s('W',f)*.72
    if f==381: return s('W',f)*.2
    if f==383: return expo(sat(s('W',f),1.35),2.2)
    if f<=397: return lumafade(s('X',f),[.20,.50,.62,.69,.75,.8,.85,.9,.94,.97,1][min(10,f-384)])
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
    if f==430: return mix(s('AA',f),np.full_like(BLACK,.62),.42)
    if f in(431,432):
        i=expo(s('BB',f),2.2 if f==431 else 1.4); return np.clip(mix(i,np.ones(3,np.float32)*np.array([1,.97,1.0],np.float32),.88 if f==431 else .74)+((1-sm(YY,0,H))*0+sm(YY,H*.45,H)*.0)[...,None]-(sm(YY,H*.3,H)*(1-sm(XX,W*.1,W*.75)))[...,None]*np.array([0,.14 if f==431 else .07,0],np.float32),0,1)
    if f<=446: return expo(sat(s('BB',f),1+.5*max(0,1-(f-433)/6)),dec(f,433,10,1.5))
    if f==447: return stretch(tf(s('BB',f),1.25,14,.02,.05),20,620,3)
    if f==448: return dirblur(blur(s('BZ',f),3),4,45)
    if f==449: return dirblur(tf(s('BZ',f),1.8,12,.3,0),14,260)
    if f in(450,451):
        i=s('CC',f); g=(1-sm(XX+YY*.2,W*.25,W*(1.25 if f==450 else 1.0)))[...,None]; k=(.62+.38*g) if f==450 else (.12+.16*g)
        c=np.array([.80,.80,1.0],np.float32)*(1-g)+np.array([.96,.86,1.0],np.float32)*g; return np.clip(mix(dirblur(i,0,60) if f==450 else i,c,k),0,1)
    if f<=460: return s('CC',f)
    if f<=463: k=f-461; return dirblur(tf(s('CC',f),[1.02,1.12,1.3][k],[0,3,5][k],0,[-.01,-.14,-.34][k]),[0,42,30][k],[14,140,220][k])*[1,.72,.4][k]
    if f<=481: return lumafade(s('DD',f),[.12,.42,.62,.75,.82,.88,.92,.96,1][min(8,f-464)])
    if f<=489: return s('EE',f)
    if f<=495 or f==497: return s('P1',f)
    if f<=504 or f==506: return s('P2',f)
    if f<=513: return s('P3',f)*(1-.03*(f-505))
    if f<=515: return mix(s('P3',f)*.75,s('L2',f)*.4,[.35,.7][f-514])
    if f<=539: return s('L2',f)*min(1,.16+(f-516)*.04)*(.45+.55*sm(lum(s('L2',f)),.0,max(.02,.75-(f-516)*.035)))[...,None]
    if f==540: return zoomblur(dirblur(s('L2',f),-28,130),.2,(.35,.55),spin=-5)
    return fog(s('A2',f),f-530)
HM={}
def render(f):
    if 238<=f<=244 and f not in HM: HM[f]=head(f)
    i=frame(f); flat=f in(0,219,296,303)
    i=film(i,f,grain=.02 if flat else .034 if i.mean()>.02 else .012,hal=0 if flat else .28,vig=0 if flat else .14); i=text(i,f); free(f); return (np.clip(i,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); step=int(sys.argv[3]) if len(sys.argv)>3 else 1; os.makedirs(f'{HERE}/bilder',exist_ok=True)
    for f in range(a,b,step):
        try: cv2.imwrite(f'{HERE}/bilder/{f:04d}.png',render(f),[cv2.IMWRITE_PNG_COMPRESSION,1])
        except Exception as e: import traceback; print('FEHLER',f); traceback.print_exc()
