"""Cover aus einem Bild des Edits (Mantel-Szene): python3 cover.py"""
import cv2,numpy as np,os
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__)); Q=cv2.imread(D+'/kr/NOIR/0528.jpg')
F=ImageFont.truetype(D+'/Cabin.ttf',400)
try: F.set_variation_by_axes([100,700])
except Exception: pass
A=cv2.imread(D+'/A2.png',0).astype(np.float32)/255
def wort(w,h): # gleiche Schrift wie im Video, h = Hoehe der Grossbuchstaben
    im=Image.new('L',(2600,700),0); ImageDraw.Draw(im).text((60,100),w,font=F,fill=255,stroke_width=9,stroke_fill=255); a=np.array(im.crop(im.getbbox())).astype(np.float32)/255; s=h/a.shape[0]; return cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
def auf(i,m,x,y,c): h,w=m.shape; x,y=int(x),int(y); m=m[...,None]; i[y:y+h,x:x+w]=i[y:y+h,x:x+w]*(1-m)+m*np.float32(c)
def zeile(i,W_,mitte,y,c):
    T=[wort(w,h) for w,h in W_]; H=max(t.shape[0] for t in T); g=.30*H; x=mitte-(sum(t.shape[1] for t in T)+g*(len(T)-1))/2
    for t in T: auf(i,t,x,y+H-t.shape[0],c); x+=t.shape[1]+g
    return y+H
def grund(x0,b,W,H,weg):
    q=Q.copy(); m=np.zeros(q.shape[:2],np.uint8)
    for x,y in weg: cv2.ellipse(m,(x,y),(30,20),0,0,360,255,-1)         # Schraubenloecher dort weg, wo Schrift steht
    q=cv2.inpaint(q,m,5,cv2.INPAINT_TELEA); r=np.random.default_rng(3).normal(0,1,m.shape).astype(np.float32); r=(cv2.GaussianBlur(r,(0,0),sigmaX=9,sigmaY=1.2)*16+cv2.GaussianBlur(r,(0,0),1)*5)*cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),4); q=np.clip(q+r[...,None],0,255).astype(np.uint8); h=q.shape[0]; hh=min(h,round(b*H/W)); i=cv2.resize(q[h-hh:,x0:x0+b],(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255
    l=np.clip((i.mean(2)-.045)/.70,0,1); l=l+.10*(l*l*(3-2*l)-l)*2
    P=np.float32([[.030,.030,.036],[.22,.25,.27],[.50,.56,.585],[.76,.845,.875],[.86,.945,.975]]); o=np.dstack([np.interp(l,[0,.25,.55,.85,1],P[:,c]) for c in range(3)]).astype(np.float32)
    y,x=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot((x/W-.5)*1.1,y/H-.5); return o*(1-.30*np.clip((r-.32)/.45,0,1)**1.5)[...,None]
def korn(i,s):
    g=np.random.default_rng(7).normal(0,1,(i.shape[0]//2*2//2+1,i.shape[1]//2+1)).astype(np.float32); g=cv2.resize(g,i.shape[1::-1],interpolation=cv2.INTER_CUBIC); return i+g[...,None]*s
ROT=(.13,.02,.80); TINTE=(.035,.035,.045)
def bau(name,W,H,x0,b,weg,ax,ay,ab,tx,ty,th):
    i=grund(x0,b,W,H,weg); a=cv2.resize(A,(ab,int(ab*A.shape[0]/A.shape[1])),interpolation=cv2.INTER_AREA if ab<A.shape[1] else cv2.INTER_CUBIC); auf(i,a.clip(0,1),W*ax-ab/2,H*ay,ROT)
    y=zeile(i,[('COOL',th),('LIKE',th*.70)],W*tx,H*ty,TINTE); zeile(i,[('THE',th*.70),('OCEAN',th*1.22)],W*tx,y+th*.34,TINTE)
    cv2.imwrite(D+f'/{name}.png',(korn(i,.022).clip(0,1)*255+.5).astype(np.uint8))
L=[(735,413),(966,412),(748,141),(1232,138),(1230,412),(957,585),(1115,611),(228,138),(226,402),(1228,816),(734,793)]
bau('cover_3zu2',1920,1280,225,1242,L,.70,.30,225,.70,.525,60)
bau('cover_9zu16',1080,1920,462,466,L,.765,.245,215,.765,.395,52)
