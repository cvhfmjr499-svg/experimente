"""Cover zum Edit: python3 cover.py plan.py ausgabe.png [hoch]   (Name aus NAME_IM_VIDEO)
hoch = 1080x1920 fuer TikTok: Strassenbild um 90 Grad gedreht, der Mann liegt. Alles Wichtige steht im 3:4-Ausschnitt des Profils.
Die Person steht vor LIEGEN und hinter BLEIBEN. Der Umriss ist fuer dieses eine Standbild grob von Hand vorgegeben und wird mit GrabCut nachgezogen."""
import cv2,numpy as np,os,sys
import schnitt as R,grafik as G
W,H=G.W,G.H; ICH=os.environ.get('NAME_IM_VIDEO','name').upper(); BILD=513
UMRISS=[(15,360),(45,328),(100,285),(166,250),(147,235),(142,180),(152,125),(170,82),(190,63),(205,50),(235,42),(265,45),(287,62),(296,95),(316,108),(326,150),(332,190),(333,245),(372,266),(412,302),(442,360)]      # bei 640x360
def person(b):
    k=1280/640; h=cv2.resize(b,(1280,720),interpolation=cv2.INTER_AREA); h=(np.power(h/255.,.5)*255).astype(np.uint8); p=np.zeros((720,1280),np.uint8); cv2.fillPoly(p,[np.int32(np.float32(UMRISS)*k)],1)
    e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(23,23)); g=np.where(cv2.erode(p,e,borderValue=1)>0,1,np.where(cv2.dilate(p,e)>0,np.where(p>0,3,2),0)).astype(np.uint8)
    cv2.setRNGSeed(1); cv2.grabCut(h,g,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); m=((g==1)|(g==3)).astype(np.uint8); e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)); m=cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_CLOSE,e),cv2.MORPH_OPEN,e)
    n,l,s,_=cv2.connectedComponentsWithStats(m); m=(l==1+np.argmax(s[1:,4])).astype(np.uint8)&cv2.dilate(p,np.ones((7,7),np.uint8)); c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); m=cv2.fillPoly(m*0,c,1).astype(np.float32); return np.clip((cv2.GaussianBlur(cv2.resize(m,(b.shape[1],b.shape[0]),interpolation=cv2.INTER_CUBIC),(0,0),2.4)-.35)/.45,0,1)
def wort(i,m,t,b,h,x,y,c):
    H,W=i.shape[:2]; a=G.glyph(t,'V',700); a=cv2.resize(a,(int(b*W),int(h*H) if h else int(b*W*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA); M=np.zeros((H,W),np.float32); X,Y=int(x*W-a.shape[1]/2),int(y*H-a.shape[0]/2); M[Y:Y+a.shape[0],X:X+a.shape[1]]=a
    if m is not None: M=M*(1-m)
    M=M[...,None]; return i*(1-M)+np.float32(G.farbe(c))*M
def hoch():
    V=cv2.VideoCapture(R.P['MV']); V.set(1,166); b=cv2.resize(V.read()[1],(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
    m=R.maske(R.ton(R.heb([b],dict(ziel=.34))[0])); i=R.heb([b],dict(ziel=.40))[0]; i=np.clip(i+.4*(i-cv2.GaussianBlur(i,(0,0),1.6)),0,1); i=R.ton(i)
    i,m=[np.rot90(q).copy() for q in(i,m)]      # Kopf zeigt nach links
    d=i*.72; d=d/(1+(np.maximum(d.max(2,keepdims=True)-.30,0)*1.1)); i=i*m[...,None]+d*(1-m[...,None])      # Lichter hinter der Schrift gedaempft
    i=wort(i,m,'LIEGEN',.92,.30,.5,.305,'weiss'); i=wort(i,m,'BLEIBEN',.92,.30,.5,.683,'rot'); y=np.arange(i.shape[0])/i.shape[0]; i=i*(1-.55*np.exp(-((y-.86)/.018)**2))[:,None,None]; return wort(i,None,'MADE BY '+ICH,.54,None,.5,.859,'weiss')
if __name__=='__main__' and 'hoch' in sys.argv: cv2.imwrite(sys.argv[2],(np.clip(hoch(),0,1)*255+.5).astype(np.uint8))
elif __name__=='__main__':
    V=cv2.VideoCapture(R.P['MV']); V.set(1,BILD); b=V.read()[1]; m=person(b); g=1.12; A=np.float32([[g,0,.02*W],[0,g,-.015*H]]); k=W/b.shape[1]
    legen=lambda q:cv2.warpAffine(cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC),A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    i=legen(b.astype(np.float32)/255); m=np.clip(legen(m),0,1); i=np.clip(i+.4*(i-cv2.GaussianBlur(i,(0,0),1.6)),0,1); hell=R.heb([i],dict(ziel=.40))[0]; i=R.ton(hell)*m[...,None]+R.ton(i)*.8*(1-m[...,None])
    i=wort(i,m,'LIEGEN',.96,.50,.5,.285,'weiss'); i=i*(1-.45*np.clip((np.arange(H)/H-.5)/.3,0,1))[:,None,None]
    i=wort(i,None,'BLEIBEN',.96,.32,.5,.735,'rot'); i=wort(i,None,'MADE BY '+ICH,.30,None,.5,.948,'weiss')
    cv2.imwrite(sys.argv[2],(np.clip(i,0,1)*255+.5).astype(np.uint8))
