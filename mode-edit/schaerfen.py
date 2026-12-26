"""Schaerft die benutzten Bildbereiche der Clips (2x) nach kr/NAME/%04d.jpg, schwarze Balken werden vorher abgeschnitten"""
import torch,cv2,numpy as np,os,sys
from srnet import lade
R=[('NOIR',14,48),('ZEBRA',98,120),('NOIR',72,154),('FENSTER',100,165),('ANZUG',58,104),('VILLA',28,60),('CABRIO',268,326),('MANTEL',6,96),('PRAG',194,242),('HAND',126,182),('ANZUG',292,330),('PAAR',80,140),('WEIN',15,66),('GARTEN',218,248),('VILLA',120,176),('GARTEN',106,176),('GASSE',15,96),('SCHUHE',56,106),('NOIR',408,478),('PRAG',72,156),('GARTEN',276,351),('NOIR',502,556),('ANZUG',362,414)]
R+=[(n,k-3,k+4) for n,k in(('ROSEN',200),('BUCH',60),('PLATTEN',100),('RAD',100),('TIRAMISU',90),('TASCHE',206),('KOPF',60),('VALENCIA',540),('VALENCIA',400),('BERG',60),('VILLA',12),('UHREN',150))]
def balken(p):
    v=cv2.VideoCapture(p); n=int(v.get(7)); M=0
    for k in np.linspace(5,n-5,24).astype(int): v.set(1,int(k)); ok,i=v.read(); M=np.maximum(M,i.max(2)) if ok else M
    r=np.where(np.percentile(M,60,axis=1)>28)[0]; c=np.where(np.percentile(M,60,axis=0)>28)[0]; h,w=M.shape
    y0,y1,x0,x1=r[0],r[-1]+1,c[0],c[-1]+1
    if y0<6 and h-y1<6: y0,y1=0,h
    else: y0+=2; y1-=2
    if x0<30 and w-x1<30: x0,x1=0,w
    return y0,y1,x0,x1
R+=[('ZEBRA',120,146),('ANZUG',129,159),('ANZUG',215,243),('ANZUG',257,285),('TASCHE',148,184),('RAD',62,97),('VILLA',1,25),('PAAR',226,233),('VALENCIA',189,196),('SPIEGEL',247,253),('ANZUG',171,197),('PAAR',281,306)]
if __name__=='__main__':
    L=[(n,k) for n,a,b in R for k in range(a,b)]; L=sorted(set(L)); print(len(L),flush=True); n=lade(); B={}; akt=None
    for z,(c,k) in enumerate(L):
        o=f'kr/{c}/{k:04d}.jpg'
        if os.path.exists(o): continue
        if c not in B: B[c]=balken(f'k/{c}.mp4'); os.makedirs(f'kr/{c}',exist_ok=True); print(c,B[c],flush=True)
        if akt!=c: v=cv2.VideoCapture(f'k/{c}.mp4'); akt=c; p=-9
        if k!=p+1: v.set(1,k)
        ok,i=v.read(); p=k
        if not ok: print('fehlt',c,k); continue
        y0,y1,x0,x1=B[c]; i=i[y0:y1,x0:x1]; h,w=i.shape[:2]
        with torch.inference_mode(),torch.autocast('cpu',torch.bfloat16): r=n(torch.from_numpy(i[...,::-1].copy()).permute(2,0,1)[None].float().div(255).contiguous(memory_format=torch.channels_last)).float()[0].permute(1,2,0).numpy()[...,::-1]
        r=cv2.resize(r,(w*2,h*2),interpolation=cv2.INTER_AREA); l=cv2.resize(i,(w*2,h*2),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255
        cv2.imwrite(o,(np.clip(r*.68+l*.32,0,1)*255+.5).astype(np.uint8),[1,97])
    print('fertig')
