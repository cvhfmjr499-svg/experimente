"""Cover zum ruhigen Edit, Reihe mit den anderen: schwarz-weiss mit warmem Creme, rotes Zeichen, Titel in der Handschrift. Das Bild laeuft oben in den Nachthimmel und unten ins Schwarz aus. python3 cover.py"""
import cv2,numpy as np,os,re
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__)); Q=cv2.imread(D+'/gross.png',-1).astype(np.float32)/65535; f4=4
S=re.search(r"['\"]([^'\"]+\.ttf)['\"]",open(D+'/../e/schrift.py').read())[1]; S=S if os.path.exists(S) else os.path.join(D,'../e',S.lstrip('/')); F=ImageFont.truetype(S,400)
A=cv2.imread(D+'/../e/A2.png',0).astype(np.float32)/255
def wort(w,b):
    im=Image.new('L',(6000,900),0); ImageDraw.Draw(im).text((150,150),w,font=F,fill=255,stroke_width=9,stroke_fill=255); a=np.array(im.crop(im.getbbox())).astype(np.float32)/255; s=b/a.shape[1]; return cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
def auf(i,m,x,y,c):
    h,w=m.shape; x,y=int(x-w/2),int(y); s=np.zeros(i.shape[:2],np.float32); s[y:y+h,x:x+w]=m; s=(cv2.GaussianBlur(s,(0,0),22)*.55).clip(0,.40)[...,None]; i*=1-s; m=m[...,None]; i[y:y+h,x:x+w]=i[y:y+h,x:x+w]*(1-m)+m*np.float32(c)
def farbe(i):
    l=i@np.float32([.10,.50,.40]); l=np.interp(l,[0,.045,.09,.15,.22,.31,.42,.60,.9],[0,.0,.12,.30,.50,.70,.86,.95,1]); P=np.float32([[.020,.020,.026],[.19,.215,.23],[.47,.54,.57],[.74,.84,.875],[.86,.945,.975]]); return np.dstack([np.interp(l,[0,.25,.55,.85,1],P[:,c]) for c in range(3)]).astype(np.float32)
def korn(i,s): g=np.random.default_rng(7).normal(0,1,(i.shape[0]//2+1,i.shape[1]//2+1)).astype(np.float32); return i+cv2.resize(g,i.shape[1::-1],interpolation=cv2.INTER_CUBIC)[...,None]*s
C=(.80,.89,.92); R=(.13,.02,.80); zeichen=lambda b:cv2.resize(A,(b,int(b*A.shape[0]/A.shape[1])),interpolation=cv2.INTER_AREA if b<A.shape[1] else cv2.INTER_CUBIC).clip(0,1)
def bau(name,W,H,x0,b,oben,y0,dunkel,teile,rand=.45):      # x0,b: linker Rand und Breite im Clip, y0: erste Zeile im Clip, oben: freier Nachthimmel im Cover
    s=W/b; q=cv2.warpAffine(Q,np.float32([[s/f4,0,-x0*s],[0,s/f4,oben-y0*s]]),(W,H),flags=cv2.INTER_AREA if s<f4 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); q=np.clip(q+.5*(q-cv2.GaussianBlur(q,(0,0),2.2)),0,1).astype(np.float32); i=farbe(q); y,x=np.mgrid[0:H,0:W].astype(np.float32); g=np.float32([.020,.020,.026])
    ss=lambda v,a,c:(lambda u:u*u*(3-2*u))(np.clip((v-a)/(c-a),0,1)); m=(1-ss(y,*dunkel))*(ss(y,oben,oben+90) if oben else 1)*(1-rand*ss(np.abs(x/W-.5),.30,.5)); m=m*(ss(x,-x0*s+6,-x0*s+420) if x0<0 else 1); i=g+(i-g)*m[...,None]
    for w,yy,c in teile: auf(i,w,W/2,H*yy,c)
    cv2.imwrite(f'{D}/{name}.png',(korn(i,.020).clip(0,1)*255+.5).astype(np.uint8))
T=os.environ.get('TITEL','titel')
bau('Cover_9zu16',1080,1920,129,440,150,0,(1180,1530),[(zeichen(140),.703,R),(wort(T,760),.790,C)])
bau('Cover_3zu2',1920,1280,-82,862,0,0,(860,1230),[(zeichen(100),.775,R),(wort(T,560),.872,C)],.9)
