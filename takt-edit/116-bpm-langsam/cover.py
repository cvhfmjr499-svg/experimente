"""Cover zum langsamen Edit, Reihe mit den anderen: schwarz-weiss mit warmem Creme, rotes Zeichen, Titel in der Handschrift aus dem Edit. python3 cover.py"""
import cv2,numpy as np,os,re
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__)); import json,sys; N=json.load(open(f'{D}/../nummern.json'))
def holen(n):
    c=cv2.VideoCapture(f"{D}/../clips/{N['4']}.mov"); [c.grab() for _ in range(n)]; return ohne_schild(c.read()[1].astype(np.float32)/255)
def ohne_schild(q):     # Strassenschild mit Hausnummer: nur die leere Wand dahinter wird aufgefuellt, die Person bleibt unberuehrt
    H,W=q.shape[:2]; b,g,r=[cv2.GaussianBlur(q[...,k],(0,0),3) for k in(0,1,2)]; m=((b>r*1.35)&(b>.12)&(b<.75)).astype(np.uint8); m[:, :int(W*.30)]=0; m[:,int(W*.50):]=0; m[int(H*.40):]=0
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((41,41),np.uint8)); n,l,t,_=cv2.connectedComponentsWithStats(m); gross=[k for k in range(1,n) if t[k,4]>.04*t[1:,4].max()]; h=cv2.convexHull(np.argwhere(np.isin(l,gross))[:,::-1].astype(np.int32)); f=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(f,h,1); f=cv2.dilate(f,np.ones((33,33),np.uint8))
    import onnxruntime as o; S_=o.InferenceSession(os.environ['MODNET'],providers=['CPUExecutionProvider']); w=int(round(512*W/H/32))*32; a=S_.run(None,{S_.get_inputs()[0].name:(cv2.resize(q,(w,512))[...,::-1].astype(np.float32)*2-1).transpose(2,0,1)[None]})[0][0,0]; a=cv2.resize(a,(W,H)); haar=(cv2.dilate((a>.05).astype(np.uint8),np.ones((9,9),np.uint8))>0)&(q.mean(2)<.34)
    x,y,bw,bh=cv2.boundingRect(h); rand=np.zeros((H,W),np.uint8); rand[max(0,y-70):y+bh+110,x-10:x+bw+130]=1; wand=(rand>0)&(f==0)&(a<.02)&(q.mean(2)>.38); Y,X=np.nonzero(wand); nx,ny=lambda v:(v-x)/bw,lambda v:(v-y)/bh
    B=lambda X,Y:np.stack([np.ones_like(X,float),nx(X),ny(Y),nx(X)*ny(Y)],-1); K=np.linalg.lstsq(B(X[::7],Y[::7]),q[Y[::7],X[::7]],rcond=None)[0]; YY,XX=np.mgrid[0:H,0:W]; F_=(B(XX,YY)@K).astype(np.float32)
    rest=q[Y,X]-(B(X,Y)@K); g_=np.random.default_rng(2); no=cv2.GaussianBlur(g_.normal(0,1,(H,W)).astype(np.float32),(0,0),2.2)+3*cv2.GaussianBlur(g_.normal(0,1,(H,W)).astype(np.float32),(0,0),14); F_+= (no/no.std()*float(np.clip(rest.std(),0,.022)))[...,None]
    f=cv2.GaussianBlur((f*(~haar)).astype(np.float32),(0,0),2.5)*(~haar); return q*(1-f[...,None])+F_*f[...,None]
S=re.search(r"['\"]([^'\"]+\.ttf)['\"]",open(D+'/schrift.py').read())[1]; S=S if os.path.exists(S) else os.path.join(D,'.',S.lstrip('/')); F=ImageFont.truetype(S,400)
A=cv2.imread(D+'/A2.png',0).astype(np.float32)/255
def wort(w,b):
    im=Image.new('L',(6000,900),0); ImageDraw.Draw(im).text((150,150),w,font=F,fill=255,stroke_width=9,stroke_fill=255); a=np.array(im.crop(im.getbbox())).astype(np.float32)/255; s=b/a.shape[1]; return cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
def auf(i,m,x,y,c):
    h,w=m.shape; x,y=int(x-w/2),int(y); s=np.zeros(i.shape[:2],np.float32); s[y:y+h,x:x+w]=m; s=(cv2.GaussianBlur(s,(0,0),22)*.55).clip(0,.40)[...,None]; i*=1-s; m=m[...,None]; i[y:y+h,x:x+w]=i[y:y+h,x:x+w]*(1-m)+m*np.float32(c)
def wand(q,oben):       # nur die leere Wand ueber den Statuen wird nach oben verlaengert, die Person bleibt wie sie ist
    if not oben: return q
    w=q.shape[1]; z=cv2.GaussianBlur(q[2:14].mean(0,keepdims=True),(0,0),sigmaX=60,sigmaY=.1); f=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,(oben,w)).astype(np.float32),(0,0),34); f=1+f/f.std()*.018
    o=np.repeat(z,oben,0)*f[...,None]; q=np.vstack([o,q]); k=cv2.GaussianBlur(q,(0,0),14); m=np.exp(-((np.arange(len(q))-oben)/16.)**2)[:,None,None].astype(np.float32); return q*(1-m)+k*m
def farbe(i,dunkel):
    l=i@np.float32([.14,.52,.34]); H,W=l.shape; l=np.interp(l,[0,.03,.08,.16,.26,.38,.55,.8],[0,.03,.12,.30,.47,.64,.84,.97]); P=np.float32([[.020,.020,.026],[.19,.215,.23],[.47,.54,.57],[.74,.84,.875],[.86,.945,.975]]); o=np.dstack([np.interp(l,[0,.25,.55,.85,1],P[:,c]) for c in range(3)]).astype(np.float32)
    y,x=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot((x/W-.5)*1.1,(y/H-.62)*(H/W)*.62); o=o*(1-.50*np.clip((r-.20)/.50,0,1)**1.2)[...,None]; return o*(np.interp(y/H,[0,dunkel,1],[.62,1,1])[...,None].astype(np.float32) if dunkel else 1)
def korn(i,s): g=np.random.default_rng(7).normal(0,1,(i.shape[0]//2+1,i.shape[1]//2+1)).astype(np.float32); return i+cv2.resize(g,i.shape[1::-1],interpolation=cv2.INTER_CUBIC)[...,None]*s
TITEL=os.environ.get('TITEL','titel')
C=(.80,.89,.92); R=(.13,.02,.80); zeichen=lambda b:cv2.resize(A,(b,int(b*A.shape[0]/A.shape[1])),interpolation=cv2.INTER_AREA if b<A.shape[1] else cv2.INTER_CUBIC).clip(0,1)
def bau(name,n,W,H,mx,b,teile,oben=0):
    Q=holen(n); h=round(b*H/W); q=Q[oben:oben+h,round(mx-b/2):round(mx+b/2)].astype(np.float32); assert q.shape[:2]==(h,b),q.shape; i=farbe(cv2.resize(q,(W,H),interpolation=cv2.INTER_AREA if b>W else cv2.INTER_CUBIC).clip(0,1),0)
    for m,y,c in teile: auf(i,m,W/2,H*y,c)
    cv2.imwrite(f'{D}/{name}.png',(korn(i,.022).clip(0,1)*255+.5).astype(np.uint8))
bau('Cover_9zu16',184,1080,1920,1640,1210,[(zeichen(150),.735,R),(wort(TITEL,620),.835,C)])
bau('Cover_3zu2',178,1920,1280,1640,2400,[(zeichen(105),.765,R),(wort(TITEL,420),.872,C)],20)
