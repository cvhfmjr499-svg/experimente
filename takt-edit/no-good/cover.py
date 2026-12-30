"""Cover "No Good", Reihe mit den anderen: schwarz-weiss mit warmem Creme, rotes Zeichen, Titel in der Handschrift aus dem Edit. python3 cover.py"""
import cv2,numpy as np,os,re
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__)); Q=np.mean([cv2.imread(f'{D}/../e/q/lederjacke-ziegel/{n:04d}.jpg').astype(np.float32) for n in(268,)],0).astype(np.float32)/255
S=re.search(r"['\"]([^'\"]+\.ttf)['\"]",open(D+'/../e/schrift.py').read())[1]; S=S if os.path.exists(S) else os.path.join(D,'../e',S.lstrip('/')); F=ImageFont.truetype(S,400)
A=cv2.imread(D+'/../e/A2.png',0).astype(np.float32)/255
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
C=(.80,.89,.92); R=(.13,.02,.80); zeichen=lambda b:cv2.resize(A,(b,int(b*A.shape[0]/A.shape[1])),interpolation=cv2.INTER_AREA if b<A.shape[1] else cv2.INTER_CUBIC).clip(0,1)
def bau(name,W,H,mx,b,teile,dunkel):
    h=round(b*H/W); oben=max(0,h-Q.shape[0]); q=wand(Q[:,round(mx-b/2):round(mx+b/2)],oben); q=q[:h] if not oben else q; i=farbe(cv2.resize(q,(W,H),interpolation=cv2.INTER_AREA if b>W else cv2.INTER_CUBIC).clip(0,1),dunkel)
    for m,y,c in teile: auf(i,m,W/2,H*y,c)
    cv2.imwrite(f'{D}/{name}.png',(korn(i,.022).clip(0,1)*255+.5).astype(np.uint8))
bau('NoGood_Cover_9zu16',1080,1920,992,1180,[(zeichen(205),.170,R),(wort('you know',285),.312,C),(wort("I'm no good",410),.356,C)],.45)
bau('NoGood_Cover_3zu2',1920,1280,992,1728,[(zeichen(125),.715,R),(wort("you know I'm no good",480),.842,C)],0)
