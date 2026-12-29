"""Cover zum Nacht-Edit, Reihe mit den beiden aelteren: schwarz-weiss mit warmem Creme, rotes Zeichen, Songtitel. python3 cover.py"""
import cv2,numpy as np,os
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__)); Q=cv2.imread(D+'/g602.png').astype(np.float32)/255
F=ImageFont.truetype(D+'/Cabin.ttf',400)
try: F.set_variation_by_axes([100,700])
except Exception: pass
A=cv2.imread(D+'/A2.png',0).astype(np.float32)/255
def wort(w,b,sperr=26):
    im=Image.new('L',(4600,700),0); d=ImageDraw.Draw(im); x=60
    for z in w: d.text((x,100),z,font=F,fill=255,stroke_width=7,stroke_fill=255); x+=d.textlength(z,font=F)+sperr
    a=np.array(im.crop(im.getbbox())).astype(np.float32)/255; s=b/a.shape[1]; return cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
def auf(i,m,x,y,c):
    h,w=m.shape; x,y=int(x-w/2),int(y); s=np.zeros(i.shape[:2],np.float32); s[y:y+h,x:x+w]=m; s=(cv2.GaussianBlur(s,(0,0),26)*.55).clip(0,.45)[...,None]; i*=1-s      # weicher dunkler Grund hinter der Schrift
    m=m[...,None]; i[y:y+h,x:x+w]=i[y:y+h,x:x+w]*(1-m)+m*np.float32(c)
def farbe(i):
    l=i@np.float32([.12,.55,.33]); H,W=l.shape; b=cv2.GaussianBlur(l,(0,0),W/30); l=l*np.interp(b,[0,.05,.15,.4,1],[1.45,1.4,1.25,1.,.85]).astype(np.float32)      # Mantel und Gesicht etwas aus dem Dunkel holen
    l=np.interp(l,[0,.03,.10,.25,.5,.8,1],[0,.035,.15,.36,.62,.88,.97]); P=np.float32([[.020,.020,.026],[.19,.215,.23],[.47,.54,.57],[.74,.84,.875],[.86,.945,.975]]); o=np.dstack([np.interp(l,[0,.25,.55,.85,1],P[:,c]) for c in range(3)]).astype(np.float32)
    y,x=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot((x/W-.5)*1.1,y/H-.45); o=o*(1-.30*np.clip((r-.28)/.45,0,1)**1.4)[...,None]
    j=cv2.GaussianBlur(i,(0,0),2); m=np.clip((j[...,2]-1.9*np.maximum(j[...,1],j[...,0])-.03)/.08,0,1)*np.exp(-(((x/W-.5)*W/H/.05)**4+((y/H-.44)/.075)**4)); m=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.5)[...,None]      # die Krawatte bleibt rot wie im Clip
    return o*(1-m)+m*np.clip(l*1.0+.10,0,1)[...,None].astype(np.float32)*np.float32([.24,.10,1.55])
def korn(i,s): g=np.random.default_rng(7).normal(0,1,(i.shape[0]//2+1,i.shape[1]//2+1)).astype(np.float32); return i+cv2.resize(g,i.shape[1::-1],interpolation=cv2.INTER_CUBIC)[...,None]*s
def bau(name,W,H,mx,y0,h,ay,ab,ty,tb):       # mx: Mitte des Ausschnitts, y0 und h: oben und Hoehe, im Mass des Clips (864x576)
    b=h*W/H; k=Q.shape[0]/576; x0=mx-b/2; assert x0>=0 and x0+b<=864 and y0+h<=576; i=farbe(cv2.resize(Q[round(y0*k):round((y0+h)*k),round(x0*k):round((x0+b)*k)],(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1))
    auf(i,cv2.resize(A,(ab,int(ab*A.shape[0]/A.shape[1])),interpolation=cv2.INTER_AREA if ab<A.shape[1] else cv2.INTER_CUBIC).clip(0,1),W/2,H*ay,(.13,.02,.80)); auf(i,wort('MAD',tb),W/2,H*ty,(.80,.89,.92))
    cv2.imwrite(f'{D}/{name}.png',(korn(i,.022).clip(0,1)*255+.5).astype(np.uint8))
if __name__=='__main__':
    bau('Mad_Cover_9zu16',1080,1920,428,0,576,.575,215,.712,215)
    bau('Mad_Cover_3zu2',1920,1280,428,12,560,.58,150,.722,150)
