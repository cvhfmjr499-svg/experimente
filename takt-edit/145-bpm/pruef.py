import subprocess as sp,numpy as np,sys; sys.path.insert(0,'e')
from plan import *
V=sys.argv[1]; p=sp.run(['ffmpeg','-v','error','-i',V,'-vf','scale=216:144','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; x=np.frombuffer(p,np.uint8).reshape(-1,144,216,3).astype(np.float32)/255
print('Bilder',len(x),'soll',N); l=(x**2.2)@np.float32([.2126,.7152,.0722]); d=np.abs(np.diff(x[:ENDE],axis=0)).mean((1,2,3))*255
print('Standbilder',[i+1 for i in np.where(d<.35)[0]]); print('Bewegung je Szene (Mitte)',[(k,round(float(np.median(d[CUT[k]+4:CUT[k+1]-5])),1)) for k in range(K_)])
# Blitze nach WCAG: Hell-Dunkel-Paare >10 %, dunkler <.80, auf >25 % der Flaeche, je 1 Sekunde
B=l.reshape(len(l),16,9,24,9).mean((2,4)); n=np.zeros((len(B),16,24)); ref=B[0].copy(); ri=np.zeros((16,24)); T=[]
hi=B[0].copy(); lo=B[0].copy(); dr=np.zeros((16,24)); C=np.zeros((len(B),16,24))
for f in range(1,len(B)):
    b=B[f]; hi=np.maximum(hi,b); lo=np.minimum(lo,b)
    ab=(hi-b>=.1)&(b<.8)&(dr!=-1); au=(b-lo>=.1)&(lo<.8)&(dr!=1); C[f][ab|au]=1; dr[ab]=-1; dr[au]=1; lo[ab]=b[ab]; hi[ab]=b[ab]; hi[au]=b[au]; lo[au]=b[au]
F=[(np.sort((C[f:f+30].sum(0)/2).ravel())[::-1][int(.25*384)],f) for f in range(len(B)-29)]; m=max(F); print('Blitze/s max',m[0],'ab Bild',m[1],'BESTANDEN' if m[0]<=3 else 'ZU VIEL',[f for v,f in F if v>3][:40])
print('Endkarte Ecke max',x[ENDE+1:,:40].max())
a=lambda f:np.frombuffer(sp.run(['ffmpeg','-v','error',*f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
u=a(['-i',V]); w=a(['-ss',str(T0),'-i','a.wav']); u=u[48000*4:48000*8]; w=w[48000*4-4800:48000*8+4800]; c=np.correlate(w,u,'valid') if 0 else np.fft.irfft(np.fft.rfft(w,2**19)*np.conj(np.fft.rfft(u,2**19)))[:9600]; print('Tonversatz ms',(4800-int(np.argmax(c)))/48)
if len(sys.argv)>2:
    a0,b0=map(int,sys.argv[2:4]); print([(f,round(float(C[f].mean()),2),round(float(l[f].mean()),2)) for f in range(a0,b0) if C[f].mean()>.08])
