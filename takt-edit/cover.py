"""Cover aus der Lederjacken-Szene, Gegenstueck zum Cover von mode-edit: python3 cover.py"""
import cv2,numpy as np,os
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__)); BILD=52; Q=cv2.imread(f'{D}/q/9/{BILD:04d}.jpg').astype(np.float32)[8:]/255
F=ImageFont.truetype(os.environ.get('SCHRIFT',D+'/Cabin.ttf'),400)
try: F.set_variation_by_axes([100,700])
except Exception: pass
A=cv2.imread(D+'/A2.png',0).astype(np.float32)/255
def wort(w,b,sperr=26):      # b = Breite in Pixeln, sperr = Abstand der Buchstaben
    im=Image.new('L',(4600,700),0); d=ImageDraw.Draw(im); x=60
    for z in w: d.text((x,100),z,font=F,fill=255,stroke_width=7,stroke_fill=255); x+=d.textlength(z,font=F)+sperr
    a=np.array(im.crop(im.getbbox())).astype(np.float32)/255; s=b/a.shape[1]; return cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
def auf(i,m,x,y,c): h,w=m.shape; x,y=int(x-w/2),int(y); m=m[...,None]; i[y:y+h,x:x+w]=i[y:y+h,x:x+w]*(1-m)+m*np.float32(c)
def wand(oben,rechts):       # die leere Wand nach oben und rechts verlaengern, die Person bleibt wie sie ist
    q=cv2.medianBlur((Q*255).astype(np.uint8),3).astype(np.float32)/255; q=Q*.6+q*.4; h,w=q.shape[:2]; a,b=1500,1800
    x=np.arange(a+(b-a)+rechts,dtype=np.float32); x=np.where(x<a,x,a+(x-a)*(b-a)/(b-a+rechts)); q=cv2.remap(q,np.tile(x[None],(h,1)).astype(np.float32),np.tile(np.arange(h,dtype=np.float32)[:,None],(1,len(x))),cv2.INTER_CUBIC)
    if oben: z=cv2.GaussianBlur(q[2:16].mean(0,keepdims=True),(0,0),sigmaX=25,sigmaY=.1); z=np.repeat(z,oben,0)*np.linspace(.94,1,oben,dtype=np.float32)[:,None,None]; q=np.vstack([z,q]); k=cv2.GaussianBlur(q,(0,0),6); m=np.exp(-((np.arange(len(q))-oben)/9.)**2)[:,None,None].astype(np.float32); q=q*(1-m)+k*m
    return q
def farbe(i,art):
    l=i@np.float32([.16,.76,.08]); H,W=l.shape
    if art=='hell':
        x=[0,.05,.13,.20,.29,.34,.60,1]; y=[.02,.05,.22,.40,.74,.80,.95,1.]; l=np.interp(l,x,y); P=np.float32([[.030,.030,.036],[.22,.25,.27],[.50,.56,.585],[.76,.845,.875],[.86,.945,.975]])
    else:
        x=[0,.05,.13,.29,.60,1]; y=[.01,.05,.13,.36,.77,.95]; l=np.interp(l,x,y); P=np.float32([[.030,.030,.036],[.19,.215,.23],[.47,.54,.57],[.74,.84,.875],[.86,.945,.975]])
    o=np.dstack([np.interp(l,[0,.25,.55,.85,1],P[:,c]) for c in range(3)]).astype(np.float32); y,x=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot((x/W-.5)*1.1,y/H-.5); return o*(1-.30*np.clip((r-.32)/.45,0,1)**1.5)[...,None]
def korn(i,s): g=np.random.default_rng(7).normal(0,1,(i.shape[0]//2+1,i.shape[1]//2+1)).astype(np.float32); return i+cv2.resize(g,i.shape[1::-1],interpolation=cv2.INTER_CUBIC)[...,None]*s
def bau(name,W,H,oben,rechts,x0,b,ax,ay,ab,ty,tb,art):
    q=wand(oben,rechts); h=round(b*H/W); y0=q.shape[0]-h; assert y0>=0 and x0+b<=q.shape[1],(q.shape,h,x0+b); i=farbe(cv2.resize(q[y0:,x0:x0+b],(W,H),interpolation=cv2.INTER_LANCZOS4).clip(0,1),art)
    a=cv2.resize(A,(ab,int(ab*A.shape[0]/A.shape[1])),interpolation=cv2.INTER_AREA if ab<A.shape[1] else cv2.INTER_CUBIC); auf(i,a.clip(0,1),W*ax,H*ay,(.13,.02,.80)); auf(i,wort('SPEECHLESS',tb),W*ax,H*ty,(.035,.035,.045) if art=='hell' else (.80,.89,.92))
    cv2.imwrite(f'{D}/{name}.png',(korn(i,.022).clip(0,1)*255+.5).astype(np.uint8))
if __name__=='__main__':
    for art in('dunkel',):
        bau(f'cover_3zu2_{art}',1920,1280,0,330,340,1712,.745,.30,250,.545,440,art)
        bau(f'cover_9zu16_{art}',1080,1920,768,330,342,1020,.50,.165,230,.305,470,art)
