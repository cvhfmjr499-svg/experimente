import json,csv,subprocess,sys
import numpy as np
from PIL import Image, ImageFilter
P='/home/user/experimente/projekt_ref2/'
W,H,FPS=1440,1080,30   # hohe Qualität (4:3), Messwerte stammen aus 768x576
K=W/768.0             # Umrechnung Original-Pixel -> Ausgabe-Pixel
CW,CH=2160,1620       # Arbeitsleinwand (1.5x Ausgabe, Zoom-Reserve)
CK_=CW/1536.0
fr=list(csv.DictReader(open(P+'analysis/frames.csv')))
lv=json.load(open(P+'analysis/levels.json'))
order=json.load(open(P+'order.json'))  # list of 5 prep images in sequence
segs=[(0,71),(74,138),(140,202),(204,270),(272,335),(338,460)]
flashes=[(72,73),(139,139),(203,203),(271,271),(336,337)]
END=510
# @ck: Schreibmaschinen-Einblendung im Schwarz (gemessen an Bildschirmaufnahme: +83/+200/+333 ms nach Schwarz)
from PIL import ImageFont, ImageDraw
CK_FONT='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'   # Original-Schrift unbekannt, Inter SemiBold am ähnlichsten
CK_STEPS=[(467,'c'),(471,'ck')]   # ohne @ (Wunsch Nutzer), c/k auf den gemessenen Zeiten
CK_COLOR=(0xC0,0x0D,0x22); CK_INK_H=round(22*K)
def _ckfont():
    for sz in range(10,60):
        f=ImageFont.truetype(CK_FONT,sz); b=f.getbbox('@ck')   # Größe wie gemessenes @ck
        if b[3]-b[1]>=CK_INK_H: return f
CKF=_ckfont(); _fb=CKF.getbbox('ck')
def draw_ck(frame,f):
    txt=None
    for fr0,t in CK_STEPS:
        if f>=fr0: txt=t
    if txt is None: return frame
    im=Image.fromarray((np.clip(frame,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im)
    x=W/2-(_fb[2]-_fb[0])/2-_fb[0]; y=H/2-(_fb[3]-_fb[1])/2-_fb[1]   # Position fest wie fertiges @ck (linksbündig wächst nach rechts)
    d.text((x,y),txt,font=CKF,fill=CK_COLOR)
    return np.asarray(im).astype(float)/255   # edit ends at 17.0 s (TikTok outro not rebuilt)
ZK=0.5   # Zoom-Stärke: 1.0 = wie Original, 0.5 = halb so viel (Wunsch Nutzer)

# --- group collage (2x canvas) ---
def cutout_gray(n):
    from prep_grade import grade
    im=Image.open(P+f'clips/cut/{n}.png').convert('RGBA'); a=np.asarray(im).astype(float)/255
    g=(0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]); al=a[...,3].copy(); h,w=al.shape
    yy=np.arange(h)[:,None]/h; xx=np.arange(w)[None,:]/w
    al*=np.clip((1-yy)/0.22,0,1)**1.5; al*=np.clip(xx/0.06,0,1)*np.clip((1-xx)/0.06,0,1)
    return grade(g),al
face={'bild1':(185,307,158),'bild2':(265,387,190),'bild3':(240,270,300),'bild4':(326,524,369),'bild5':(313,532,356),'bild2b':(308,484,258)}
def collage(seq):
    C=np.zeros((CH,CW)); 
    slots=[(250,768-600,430),(250,768+600,430),(285,768-330,450),(285,768+330,450),(330,768,480)]
    who=["bild1","bild5","bild2b","bild3","bild4"]   # Slots aussenL,aussenR,innenL,innenR,Mitte = Altman, Luckey, Huang, Karp, Musk
    slots=[(a*CK_,b*CK_,c*CK_) for a,b,c in slots]
    for (fw,cx,ey),n in zip(slots,who):
        g,al=cutout_gray(n); w0,x0,y0=face[n]; s=fw/w0
        gi=Image.fromarray((g*255).astype(np.uint8)).resize((int(g.shape[1]*s),int(g.shape[0]*s)),Image.LANCZOS)
        ai=Image.fromarray((al*255).astype(np.uint8)).resize(gi.size,Image.LANCZOS)
        gx=int(cx-x0*s); gy=int(ey-y0*s)
        gg=np.asarray(gi).astype(float)/255; aa=np.asarray(ai).astype(float)/255
        # paste with clipping
        X0,Y0=max(gx,0),max(gy,0); X1,Y1=min(gx+gg.shape[1],CW),min(gy+gg.shape[0],CH)
        if X1<=X0 or Y1<=Y0: continue
        sub=(slice(Y0-gy,Y1-gy),slice(X0-gx,X1-gx))
        C[Y0:Y1,X0:X1]=C[Y0:Y1,X0:X1]*(1-aa[sub])+gg[sub]*aa[sub]
    return C
# --- images ---
def portrait(n,fwr=0.42,eyr=0.42):
    g,al=cutout_gray(n); w0,x0,y0=face[n]; cw=w0/fwr; ch=cw*3/4
    s=CW/cw; gi=Image.fromarray((g*al*255).astype(np.uint8)).resize((int(g.shape[1]*s),int(g.shape[0]*s)),Image.LANCZOS)
    C=Image.new('L',(CW,CH)); C.paste(gi,(int(CW/2-x0*s),int(eyr*CH-y0*s)))
    return np.asarray(C).astype(float)/255
imgs=[portrait(n) for n in order]
for n,im in zip(order,imgs): Image.fromarray((im*255).astype(np.uint8)).save(P+f'clips/prep/{n}_frame.png')
imgs.append(collage(order)); Image.fromarray((imgs[-1]*255).astype(np.uint8)).save(P+'clips/prep/gruppe.png')
# vignette (bottom + edges)
yy,xx=np.mgrid[0:H,0:W]; r=np.sqrt(((xx-W/2)/(W/2))**2+((yy-H*0.45)/(H/2))**2)
vig=np.clip(1-0.35*np.clip(r-0.6,0,None)/0.8,0.6,1)*np.clip(1-0.45*np.clip((yy/H-0.75)/0.25,0,1),0,1)
# flash frame
fl=np.zeros((H,W,3)); edge=np.array([0xF8,0xED,0xF4])/255; cen=np.array([0xE6,0xD9,0xE3])/255
m=np.zeros((H,W)); m[int(110*K):int(466*K),int(120*K):int(648*K)]=1
m=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(45*K))).astype(float)/255
flash=edge*(1-m[...,None])+cen*m[...,None]
tint=np.array([1.012,0.985,1.03])   # measured: B>R>G slightly
def curve(a,b,last):
    z=1.0;out={a:1.0}
    for f in range(a+1,last+1): z*=float(fr[f]['scale']); out[f]=z
    tot=out[last]; return {f:(v/tot)**ZK for f,v in out.items()}  # size relative to end
def pan(a,last):
    x=y=0.0;out={a:(0,0)}
    for f in range(a+1,last+1): x+=float(fr[f]['dx']); y+=float(fr[f]['dy']); out[f]=(x,y)
    ex,ey=out[last]; return {f:(v[0]-ex,v[1]-ey) for f,v in out.items()}
seginfo=[]
for i,(a,b) in enumerate(segs):
    last=b if i<5 else 451
    seginfo.append((a,b,curve(a,b,last),pan(a,last),last))
L=np.array([float(r['luma']) for r in fr])
trend={}
for (a,b) in segs:
    for f in range(a,b+1):
        w=L[max(a,f-7):min(b,f+7)+1]; trend[f]=float(np.median(w))
ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-',
    *sum([['-i',x] for x in sys.argv[2:3]],[]),'-c:v','libx264','-crf','10','-preset','slow','-profile:v','high','-pix_fmt','yuv420p',
    *(['-c:a','aac','-b:a','192k','-shortest'] if len(sys.argv)>2 else []),sys.argv[1]],stdin=subprocess.PIPE)
for f in range(END):
    frame=None
    for (a,b),fb in zip(flashes,[0]*5):
        if a<=f<=b: frame=flash
    if frame is None:
        k=next((i for i,(a,b,_,_,_) in enumerate(seginfo) if a<=f<=b),None)
        if k is None: frame=np.zeros((H,W,3))
        else:
            a,b,cv,pn,last=seginfo[k]; s=cv.get(min(f,last),1.0); dx,dy=pn.get(min(f,last),(0,0))
            src=imgs[k]; sh,sw=src.shape; cw,ch=sw/s,sh/s
            cx=sw/2-dx*(sw/768)/s; cy=sh/2-dy*(sw/768)/s
            box=(cx-cw/2,cy-ch/2,cx+cw/2,cy+ch/2)
            g=np.asarray(Image.fromarray((src*255).astype(np.uint8)).transform((W,H),Image.EXTENT,box,Image.BICUBIC)).astype(float)
            g=g*vig
            m=g.mean(); tgt=L[f] if f<421 else m          # match original brightness per frame (incl. flicker)
            for _ in range(3):
                m=g.mean()
                if tgt>=m: g=np.clip(g+(tgt-m)/(1-m/255)*(1-g/255),0,255)
                else:
                    lo,hi=1.0,4.0
                    for _ in range(14):
                        gm=(lo+hi)/2
                        if (255*(g/255)**gm).mean()>tgt: lo=gm
                        else: hi=gm
                    g=255*(g/255)**((lo+hi)/2)
            if f>=421: g=g*(lv[f][2]/241.0)          # fade to black, measured
            frame=np.clip(g[...,None]*tint,0,255)/255
    frame=draw_ck(frame,f)
    ff.stdin.write((np.clip(frame,0,1)*255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait(); print('ok',sys.argv[1])
