"""Rendert einen Plan: python3 schnitt.py plan.py ausgabe.mp4   (Plan: BPM, FPS, START, SZENEN, optional SONG)"""
import cv2,numpy as np,sys,os,hashlib,subprocess,runpy,tempfile
from multiprocessing import Pool
import looks as L,uebergaenge as U,grafik as G
W,H=L.W,L.H; P=runpy.run_path(sys.argv[1]); FPS=P['FPS']; B=60/P['BPM']; S=P['SZENEN']; HIER=os.path.dirname(os.path.abspath(__file__))
bild=lambda b:int(round(b*B*FPS)); A=[bild(s['ab']) for s in S]; ENDE=bild(P['LAENGE']); E=A[1:]+[ENDE]
RI=dict(l=(-1,0),r=(1,0),h=(0,-1),u=(0,1))
weg=lambda t:.90*np.exp(-t/.068)+.10*np.exp(-t/.28)
_s=None
def maske(i):
    global _s
    if _s is None:
        import onnxruntime as o; k=o.SessionOptions(); k.intra_op_num_threads=1; _s=o.InferenceSession(P['MODELL'],k)
    x=cv2.cvtColor(cv2.resize(i,(320,320),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB); x=(x/max(x.max(),1e-6)-np.float32([.485,.456,.406]))/np.float32([.229,.224,.225])
    y=_s.run(None,{_s.get_inputs()[0].name:x.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]; y=(y-y.min())/(y.max()-y.min()+1e-6); y=cv2.resize(y,(W,H),interpolation=cv2.INTER_CUBIC); return np.clip((cv2.GaussianBlur(y,(0,0),2)-.3)/.4,0,1)
def quelle(s,n):
    """n Bilder in Echtzeit, auf 16:9 gefuellt, 8 % enger als Rand fuer Bewegung"""
    if 'teile' in s:      # mehrere Clips nebeneinander, dazwischen schmaler schwarzer Strich
        k=len(s['teile']); g=[quelle(dict(clip=x[0],von=x[1],x=(x+(.5,))[2],breit=W//k,**{a:b for a,b in s.items() if a in('eng','tempo')}),n) for x in s['teile']]
        for q in g[1:]: 
            for x in q: x[:,:6]=0
        return [np.hstack(z) for z in zip(*g)]
    c=cv2.VideoCapture(P['CLIPS']+s['clip']+'.mp4' if s['clip']!='MV' else P['MV']); f=c.get(5); a=s.get('von',0); o=[]; c.set(1,a); j=a-1; b=None; B=s.get('breit',W); rand=None
    if s['clip']!='MV': f=FPS      # fremde Bildraten: Bild fuer Bild uebernehmen, sonst ruckelt es
    for k in range(n):
        z=a+int(k*f/FPS*s.get('tempo',1)+1e-6)
        while j<z:
            ok,q=c.read()
            if not ok: break
            b=q; j+=1
        if j<z: raise SystemExit(f"{s['clip']}: Clip zu kurz bei Bild {z}")
        if s['clip']!='MV':      # schwarze Kinobalken weg
            if rand is None: l=np.where(b.max((1,2))>26)[0]; rand=(int(l[0])+2,int(l[-1])-2) if len(l)>b.shape[0]*.5 and (l[0]>8 or l[-1]<b.shape[0]-9) else (0,b.shape[0])
            q0=b[rand[0]:rand[1]]
        else: q0=b
        if s.get('spiegel')=='x': q0=np.hstack([q0[:,:q0.shape[1]//2],q0[:,:q0.shape[1]//2][:,::-1]])
        if s.get('spiegel')=='r': q0=q0[:,::-1]
        h,w=q0.shape[:2]; g=max(B/w,H/h)*s.get('eng',1.08); q=cv2.resize(q0,None,fx=g,fy=g,interpolation=cv2.INTER_CUBIC); x=int((q.shape[1]-B)*s.get('x',.5)); y=int((q.shape[0]-H)*s.get('y',.5)); q=q[y:y+H,x:x+B].astype(np.float32)/255
        o.append(np.clip(q+.45*(q-cv2.GaussianBlur(q,(0,0),1.6)),0,1))
    return o
def standbild(s,n):
    """Foto auf 16:9 mit Tiefe: Hintergrund rueckt langsam naeher, die Person etwas schneller. Gibt Bilder und Masken zurueck"""
    p=[P['BILDER']+s['clip'][2:]+e for e in('.png','.jpg','.img') if os.path.exists(P['BILDER']+s['clip'][2:]+e)][0]; b=cv2.imread(p); h,w=b.shape[:2]; g=max(W/w,H/h)*s.get('eng',1.0); q=cv2.resize(b,None,fx=g,fy=g,interpolation=cv2.INTER_LANCZOS4 if g>1 else cv2.INTER_AREA); x=int((q.shape[1]-W)*s.get('x',.5)); y=int((q.shape[0]-H)*s.get('y',.5)); q=q[y:y+H,x:x+W].astype(np.float32)/255; q=np.clip(q+.55*(q-cv2.GaussianBlur(q,(0,0),2.)),0,1)
    if s.get('maske')=='himmel': z=cv2.cvtColor(q,cv2.COLOR_BGR2HSV); m=((z[...,0]>185)&(z[...,0]<250)&(z[...,1]>.16)&(z[...,2]>.45)|(z[...,1]<.16)&(z[...,2]>.86)).astype(np.uint8); m[int(H*.62):]=0; m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9))); _,l=cv2.connectedComponents(m); ok=np.unique(l[0]); m=1-cv2.GaussianBlur((np.isin(l,ok[ok>0])*1).astype(np.float32),(0,0),1.2)
    else: m=maske(ton(q)) if s.get('person',True) else np.zeros((H,W),np.float32)
    voll=s.get('maske')=='himmel'; ys,xs=np.where(m>.5); cx,cy=(xs.mean(),min(H,ys.mean()+H*.2)) if len(xs)>999 and not voll else (W/2,H/2); o=[];M=[]
    for j in range(n):
        t=j/FPS; f=lambda z,b:cv2.warpAffine(b,np.float32([[z,0,(1-z)*cx],[0,z,(1-z)*cy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101); zh=1+.030*t; zv=zh if voll else 1+.085*t; a=f(zv,m); k=a[...,None]; o.append(f(zh,q)*(1-k)+f(zv,q)*k if zv!=zh else f(zh,q)); M.append(a)
    return o,M
def schieb(i,x,y): return i if abs(x)+abs(y)<1e-4 else cv2.warpAffine(i,np.float32([[1,0,x*W],[0,1,y*H]]),(W,H),borderMode=cv2.BORDER_REFLECT_101)
def hell(i,x): x=np.clip(i,0,1)**2.2*x; return (x/(1+x**5)**.2)**(1/2.2)
def hinein(i,s,t):
    a=s.get('rein')
    if a in RI:      # Schwung: kommt gerade herein und rastet ein
        x,y=RI[a]; g=.40 if x else .20; v=g*(weg(max(0,t-.5/FPS))-weg(t+.5/FPS))*(W if x else H); i=U.wischen(schieb(i,-x*g*weg(t),-y*g*weg(t)),0 if x else 90,min(v*1.2,520)); return i*(1-.25*np.exp(-t/.035))
    if a=='hell': return U.licht_ab(i,t) if t<1 else i
    if a=='schatten': return U.schatten(i,t+.03)
    if a=='schlag' and t<.2: r=np.random.default_rng(int(t*FPS)); d=.022*np.exp(-t/.05); return schieb(i,*(r.choice([-1,1],2)*d))
    return i
def heraus(i,s,c):   # c = Bilder bis zum Schnitt
    a=s.get('raus')
    if a in RI and c<=4: x,y=RI[a]; d,b=[0,(.34,430),(.14,230),(.045,90),(.012,26)][c]; k=1 if x else .55; return U.wischen(schieb(i,x*d*k,y*d*k),0 if x else 90,b*k)*{2:.92,1:.74}.get(c,1)
    if a=='stotter': return {6:i*0,5:hell(i,1.5),3:i*.22,2:i*0,1:i*0}.get(c,i)
    if a=='brennt': return hell(i,{3:2.4,2:6,1:14}[c]) if c<=3 else i
    if a=='dunkel': return i*{4:.8,3:.5,2:.22,1:.05}.get(c,1)
    return i
def heb(q,s):
    z=np.mean([np.percentile(x@np.float32([.114,.587,.299]),62) for x in q[::5]]); g=float(np.clip(np.log(s.get('ziel',.30))/np.log(max(z,.02)),.56,1.05)); return [np.clip(x,0,1)**g for x in q]
def ton(i):      # ein Filmlook fuer alles Gefilmte
    l=(i@np.float32([.114,.587,.299]))[...,None]; i=l+(i-l)*.92; i=np.clip((i-.45)*1.12+.44,0,1); return i*(1-(1-l)*np.float32([.02,.03,.0]))*np.float32([.955,.995,1.02])
def korn(i,f): r=np.random.default_rng(f); n=cv2.resize(r.normal(0,1,(H//2,W//2)).astype(np.float32),(W,H)); return i+(n*.022)[...,None]
TX=P.get('TEXTE',[])
def texte(k): return [e for e in TX if e['t']<(E[k]-.5)/FPS and e['bis']>(A[k]+.5)/FPS]
CODE=''.join(open(HIER+'/'+f).read() for f in('grafik.py','looks.py','schnitt.py','uebergaenge.py'))
def datei(k):      # fertige Szenen bleiben liegen, nur Geaendertes wird neu gerechnet
    s={a:b for a,b in S[k].items() if a!='ab'}; return P['CACHE']+'/'+hashlib.md5(repr((sorted(s.items()),E[k]-A[k],A[k],FPS,B,P['CLIPS'],texte(k),CODE)).encode()).hexdigest()+'.mkv'
def szene(k,nur=None):      # nur = Liste von Bildern: Vorschau statt Video
    cv2.setNumThreads(1); s=S[k]; n=E[k]-A[k]; art=s.get('look'); foto=s.get('clip','').startswith('B:'); q,MK=standbild(s,n) if foto else (quelle(s,n) if 'clip' in s else [None]*n,None)
    if 'clip' in s: q=heb(q,s) if P.get('HEBEN') else q
    aus=[]; C={}
    def ruhig(j):      # Maske ueber 5 Bilder beruhigt (Median), sonst flackert die Person
        if foto: return MK[j]
        if s.get('maske')=='hell': return cv2.GaussianBlur(np.clip(q[j].max(2)*6-1.2,0,1),(0,0),3)      # leuchtendes Ding vor Schwarz
        z=[min(max(x,0),n-1) for x in range(j-2,j+3)]
        for x in z:
            if x not in C: C[x]=maske(ton(q[x]))
        [C.pop(x) for x in list(C) if x<j-2]; return np.median([C[x] for x in z],0).astype(np.float32)
    if nur is None: d=datei(k)
    if nur is None and os.path.exists(d): return k
    if nur is None: ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',P.get('RATE',str(FPS)),'-i','-','-threads','1','-c:v','libx264','-preset','ultrafast','-qp','6','-pix_fmt','yuv420p',d+'.teil.mkv'],stdin=subprocess.PIPE)
    for j,i in enumerate(q):
        if nur is not None and j not in nur(n): continue
        u=j/FPS; film=i is not None and art not in('plakat','kachel','poster','chat')
        if i is not None: i=ton(i)
        TT=[e for e in texte(k) if e['t']-.5/FPS<=(A[k]+j)/FPS<e['bis']-.5/FPS]; hinten=[e for e in TT if e.get('hinter')]; T=(A[k]+j)/FPS
        if art in('riese','teppich','plakat'):
            m=ruhig(j); beat=int(u/(B/2)+1e-6); v=s['text'][beat%len(s['text'])] if isinstance(s['text'],list) else s['text']; ul=u-beat*B/2 if isinstance(s['text'],list) else u
            if art=='plakat': g=s['farben'][beat%len(s['farben'])]; i=L.plakat(i,m,ul,v,*g)
            else:
                if j in s.get('blitz',[]): i=L.stempel(i)
                i=getattr(L,art)(i,m,ul,v,s.get('farbe','weiss'))
        elif art=='poster':      # Stempel-Person auf Farbflaeche, Woerter nach Gesang
            m=ruhig(j); v=int(s.get('versatz',0)*W)      # Person zur Seite, damit das Wort lesbar bleibt
            if v: M=np.float32([[1,0,v],[0,1,0]]); m=cv2.warpAffine(m,M,(W,H)); i=cv2.warpAffine(i,M,(W,H))
            g=[g for t0,g in s['farben'] if T>=t0-.5/FPS][-1]; o=np.ones_like(i)*L.farbe(g)
            for e in hinten: o=G.text(o,None,T,e)
            mm=np.clip((m-.35)*3,0,1)[...,None]; i=o*(1-mm)+L.stempel(i,m)*mm; hinten=[]
        elif art=='chat': bi=i; i=G.weich(lambda v:G.chat(bi,T,v,s['woerter'],s.get('wer','')),u)
        elif art=='objekt':
            o=np.ones((H,W,3),np.float32)*L.farbe(s['grund'])
            for e in hinten: o=G.text(o,None,T,e)
            i=G.weich(lambda v:G.objekt(o,P['OBJEKTE']+s['ding']+'.png',v,**s.get('wie',{})),u); hinten=[]
        elif art=='schalter': i=G.weich(lambda v:G.schalter(T+v-u,v,s['an']),u) if u<.3 else sum(G.schalter(T+G.OFFEN*x/6,u,s['an']) for x in range(6))/6
        elif art=='notiz': i=G.weich(lambda v:G.notiz(T,v,s['titel'],s['woerter']),u)
        elif art=='regler': i=sum(G.regler(T+G.OFFEN*x/8,u+G.OFFEN*x/8,s['an']) for x in range(8))/8
        elif art=='nummer': i=G.nummer(u)
        elif art=='wecker': i=G.weich(lambda v:G.wecker(None,T,v,s['woerter']),u)
        elif art=='linie': i=G.linie(*s['linie'],u)
        elif art=='beleg': i=G.weich(lambda v:G.beleg(T,v,s.get('wer','')),u)
        elif art=='player': i=G.weich(lambda v:G.player(T,v,s['woerter'],s['cover'],s['titel'],s['name'],s['p']),u)
        elif art=='blau': l=(i@np.float32([.114,.587,.299]))[...,None]; i=np.clip(l*np.float32([1.75,.62,.12])+np.clip(l-.55,0,1)*np.float32([.2,1.3,1.6]),0,1)
        elif art=='kachel': i=L.kachel(i,u,s['text'],s['titel'],n/FPS)
        elif art=='wort': i=L.wort(s['text'],u,*s.get('farben',('weiss','schwarz')),b=s.get('breit',.5))
        elif art=='zeichen': i=L.zeichen(u)
        if j in s.get('blitz',[]) and art not in('riese','teppich','plakat'): i=L.stempel(i)        # One Framer: dieselbe Szene als Stempel
        dim=s.get('dunkler') and (hinten or foto)      # bei Fotos die ganze Szene lang, sonst springt die Helligkeit
        mt=ruhig(j) if hinten or dim else None
        if dim: i=i*(1-(1-s['dunkler'])*(1-mt[...,None]))      # Hintergrund ruhiger, damit das Wort lesbar bleibt
        for e in hinten: i=G.text(i,mt,T,e)
        vorn=[e for e in TT if not e.get('hinter')]
        if 'band' in s: i=L.band(i,j,n,**s['band'])
        if art in('fischauge','super8'): i=getattr(L,art)(hinein(heraus(i,s,n-j),s,u),u)
        for e in vorn: i=G.text(i,None,T,e)
        if art not in('fischauge','super8'): i=hinein(heraus(i,s,n-j),s,u)
        if film: i=korn(i,A[k]+j)
        b=(np.clip(i,0,1)*255+.5).astype(np.uint8)
        if nur is None: ff.stdin.write(b.tobytes())
        else: aus.append(cv2.resize(b,(480,270),interpolation=cv2.INTER_AREA))
    if nur is not None: return aus
    ff.stdin.close(); assert ff.wait()==0; os.rename(d+'.teil.mkv',d); return k
def probe(k): return szene(k,lambda n:(1,n//2,n-3))
if __name__=='__main__':
    if sys.argv[2].endswith('.jpg'):      # Vorschau: je Szene Anfang, Mitte, Ende
        with Pool(4) as p: z=[x for r in p.map(probe,range(len(S)),1) for x in r]
        z+=[z[0]*0]*(-len(z)%6); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(z[a:a+6]) for a in range(0,len(z),6)])); sys.exit()
    assert A==sorted(A) and A[0]==0; os.makedirs(P['CACHE'],exist_ok=True); P['TMP']=tempfile.mkdtemp(dir=os.environ.get('TMPDIR'))
    with Pool(4) as p:
        for k in p.imap_unordered(szene,sorted(range(len(S)),key=lambda k:-(E[k]-A[k])*(3 if S[k].get('look') in('riese','teppich','plakat') else 1)),1): print('Szene',k,flush=True)
    open(P['TMP']+'/l.txt','w').write(''.join(f"file '{datei(k)}'\n" for k in range(len(S)))); import klang; w=P['TMP']+'/mix.wav'; klang.mische(P,A,ENDE,w)
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',P['TMP']+'/l.txt','-i',w,'-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',sys.argv[2]],check=True); print(sys.argv[2],ENDE,'Bilder')
