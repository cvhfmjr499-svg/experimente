"""Bilder hart auf Worte schneiden. Aufruf: MATERIAL=ordner python3 bilder_schnitt.py plan.py ziel.mp4 [--blatt blatt.jpg]
Im Ordner: bilder/ (Fotos), eig/ (Grafiken aus grafik_chanel.js), song.m4a, beat.wav (Song ohne Stimme)."""
import sys,os,glob,runpy,subprocess,numpy as np,cv2,wave
D=os.environ['MATERIAL']+'/'; p=runpy.run_path(sys.argv[1]); ZIEL=sys.argv[2]; F=30; W,H=1620,1080; SR=48000
T0,TE,SB=p['START'],p['ENDE'],p['STIMME_BIS']; L=p['P']; N=round((TE-T0)*F)
A=[max(0,int(np.floor((t-T0)*F+1e-6))) for t,*_ in L]+[N]      # Bild beginnt nie nach dem Wort, hoechstens ein Bild davor
def datei(n):
    for o in('eig/%s.png','bilder/%s.png','bilder/%s.jpg','bilder/%s.img'):
        if os.path.exists(D+o%n): return D+o%n
    raise SystemExit('fehlt: '+n)
def lies(n):
    a=cv2.imread(datei(n),cv2.IMREAD_UNCHANGED)
    if a.ndim==2: a=cv2.cvtColor(a,cv2.COLOR_GRAY2BGR)
    if a.shape[2]==4: x=a[...,3:]/255.; a=(a[...,:3]*x+255*(1-x)).astype(np.uint8)
    return a
def grund(n,v,fx,fy):
    a=lies(n); h,w=a.shape[:2]
    if v==0:      # Gegenstand: ganz zeigen, Rand in der Farbe der Ecke
        s=min(W/w,H/h); b=cv2.resize(a,(round(w*s),round(h*s)),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC); r=np.full((H,W,3),a[4,4],np.uint8); y,x=(H-b.shape[0])//2,(W-b.shape[1])//2; r[y:y+b.shape[0],x:x+b.shape[1]]=b; return r,W
    bw=W if v is None else round(H*v); s=max(bw/w,H/h); b=cv2.resize(a,(max(bw,round(w*s)),max(H,round(h*s))),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LANCZOS4)
    if s>1.2: b=cv2.addWeighted(b,1.35,cv2.GaussianBlur(b,(0,0),2.2),-.35,0)
    x=int(np.clip(b.shape[1]*fx-bw/2,0,b.shape[1]-bw)); y=int(np.clip(b.shape[0]*fy-H/2,0,b.shape[0]-H)); return b[y:y+H,x:x+bw],bw
def zoom(a,z):
    h,w=a.shape[:2]; return cv2.warpAffine(a,np.float32([[z,0,(1-z)*w/2],[0,z,(1-z)*h/2]]),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
aus=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(F),'-i','-','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',ZIEL+'.v.mp4'],stdin=subprocess.PIPE)
B=[]
for i,(t,n,v,fx,fy) in enumerate(L):
    a,b=A[i],A[i+1]; reihe=None
    if n.endswith('*'): reihe=[grund(q[:-1]+str(k),v,fx,fy)[0] for q in[n] for k in range(len(glob.glob(D+'eig/'+q[:-1]+'[0-9].png')))]; g,bw=reihe[0],W
    else: g,bw=grund(n,v,fx,fy)
    for k in range(b-a):
        if reihe: g=reihe[min(k+1,len(reihe)-1)]
        z=1.0 if v==0 and (reihe or n[0] in'tv' or n.startswith('notiz')) else 1+.022*(k/F)/.4 if b-a<40 else 1+.05*(1-(1-k/(b-a))**2)
        f=np.zeros((H,W,3),np.uint8); x=(W-bw)//2; f[:,x:x+bw]=zoom(g,z); aus.stdin.write(f.tobytes())
        if k==(b-a)//2: B.append(cv2.resize(f,(270,180),interpolation=cv2.INTER_AREA))
        if k==b-a-1 and reihe: B[-1]=cv2.resize(f,(270,180))
    cv2.putText(B[-1],f'{t:.2f} {n}',(4,14),0,.42,(0,0,0),3); cv2.putText(B[-1],f'{t:.2f} {n}',(4,14),0,.42,(0,255,255),1)
aus.stdin.close(); aus.wait()
if '--blatt' in sys.argv: B+=[B[0]*0]*(-len(B)%7); cv2.imwrite(sys.argv[sys.argv.index('--blatt')+1],np.vstack([np.hstack(B[i:i+7]) for i in range(0,len(B),7)]))
def lade(q,ss,t): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-i',D+q,'-t',str(t),'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
n=int(N/F*SR); s=np.zeros((n,2)); y=lade('song.m4a',T0,N/F); s[:len(y)]=y[:n]; b=np.zeros((n,2)); y=lade('beat.wav',T0,N/F); b[:len(y)]=y[:n]
m=np.clip((np.arange(n)/SR+T0-SB)/.06+.5,0,1)[:,None]; s=s*(1-m)+b*m; q=int(.01*SR); s[:q]*=np.linspace(0,1,q)[:,None]; q=int(.7*SR); s[-q:]*=(np.cos(np.linspace(0,np.pi,q))*.5+.5)[:,None]
s*=.6/np.abs(s).max(); w=wave.open(ZIEL+'.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s*32767).astype('<i2').tobytes()); w.close()
subprocess.run(['ffmpeg','-v','error','-y','-i',ZIEL+'.v.mp4','-i',ZIEL+'.wav','-af',f"aresample={4*SR},volume={p.get('LAUTER',6.5)}dB,alimiter=limit={p.get('GRENZE',.74)}:attack=3:release=80:level=false:latency=true,aresample={SR}",'-c:v','copy','-c:a','aac','-b:a','320k','-movflags','+faststart',ZIEL],check=True); os.remove(ZIEL+'.v.mp4'); os.remove(ZIEL+'.wav'); print(N,'Bilder',round(N/F,2),'s; kuerzestes Bild',min(np.diff(A)),'Frames')
