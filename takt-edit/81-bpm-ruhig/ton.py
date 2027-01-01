"""Ton: Sound mit Ausklang, leise Effekte auf den Schnitten -> mix.wav"""
import sys,os; Z=os.environ.get('SFX','./'); sys.path.append(Z+'m/v9')
import numpy as np, sfx as q
from scipy.io import wavfile
from scipy.signal import fftconvolve
from plan import *
import edit as E
SR=48000; NB=N; n_=int(NB/30*SR); q.NB,q.N=NB,n_; db=q.db; t=np.arange(n_)/SR*30; r=np.random.default_rng(5)
a=q.lade('../roh.wav'); s=np.zeros((n_,2)); x=a[int((T0-.02)*SR):int(16.60*SR)][int(.02*SR):]; s[:len(x)]=x; s[:200]*=np.linspace(0,1,200)[:,None]
tt=np.arange(n_)/SR+T0
# Ausklang: bei 16,6 endet die Aufnahme. Davor wird der Sound leiser und klingt in einem Nachhall aus
s*=np.interp(tt,[16.15,16.50,16.59],[1,.7,0])[:,None]; h=np.arange(int(2.6*SR))/SR; ir=np.stack([r.normal(0,1,len(h))*np.exp(-h/.55)*np.minimum(1,h/.012) for _ in(0,1)],1); ir=q.filt(ir,'band',(110,5000),2); ir/=np.sqrt((ir**2).sum(0))
send=s*np.interp(tt,[15.9,16.2],[0,1])[:,None]; s=s+np.stack([fftconvolve(send[:,c],ir[:,c])[:n_] for c in(0,1)],1)*.55*np.interp(tt,[16.0,16.45],[0,1])[:,None]
def klang(f,vor):
    y=q.lade(f if '/' in f else Z+f'm/v9/sfx/{f}.wav'); y=y/np.abs(y).max(); e=np.convolve(np.abs(y).max(1),np.ones(480)/480,'same'); k=int(np.argmax(e)); v=int(vor/1000*SR); y=y[max(0,k-v):].copy(); w=min(v,k); y[:w]*=np.linspace(0,1,w)[:,None]**1.5 if w else 1; return y,w
def bumm(ton=55.,l=.26):
    u=np.arange(int(.8*SR))/SR; f=ton*(1+1.6*np.exp(-u/.018)); y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-u/l)*np.minimum(1,u/.002); return y[:,None]*np.ones(2)
X=Z+'mad/v19/neu/'; pan={0:.35,180:-.35,90:0,270:0}
# Zeiten = gemessene Schlaege des Songs, nicht auf Bilder gerundet. Whoosh = Anlauf in den Schlag hinein, Klick auf der Achtel davor.
def spur(liste):
    o=np.zeros((n_,2))
    for z,f,g,p,vor in liste:
        y,w=klang(f,vor); y=y*db(g)*np.array([np.cos((p*.6+1)*np.pi/4),np.sin((p*.6+1)*np.pi/4)])*1.3; i=int(round(z*SR))-w; o_=max(0,-i); i=max(0,i); l=min(len(y)-o_,n_-i); o[i:i+l]+=y[o_:o_+l]
    return o
ACHTEL=E.KLICK      # der Schlag, auf dem der Kamera-Klick sitzt
s=s*db(-2.2); e=lambda x,a,b:10*np.log10((q.K(x[int(max(0,a)*SR):int(b*SR)])**2).mean()+1e-12); fx=np.zeros((n_,2)); T_=[]
KL=float(os.environ.get('KL','-8.5')); AB=float(os.environ.get('AB','-5'))
for k in range(1,K_):
    a_,w=E.UE[k]; z=Q[k][0]-T0; p=pan[w]
    L={'wisch':[(z-.03,'w_pass',0,p,140),(z,'i_deep',-8,0,8)],'flick':[(z-.02,'w_cape',1,p,90),(z,'i_short',-6,0,8)],'schlag':[(z,'i_deep',-3,0,8),(z,'i_short',-6,0,8)],'grunge':[(z,X+'korn.wav',0,0,60),(z,'i_deep',-6,0,8)],
       'drop':[(z,'i_deep',0,0,8),(z,'i_short',-6,0,8)],'dunkel':[(z-.02,'w_cape',0,0,110),(z,'i_deep',-5,0,8)],'ruck':[(z-.02,'w_lang',1,0,170),(z,'i_deep',-6,0,8)],'kamera':[(ACHTEL.get(k,0)-T0,'s_cam',0,0,8),(z,'i_deep',-6,0,8)]}[a_]
    c=[x for x in L if x[1]=='s_cam']; y=spur([x for x in L if x[1]!='s_cam']); F=[(-.20,-.02,-8),(-.01,.07,-13),(.08,.28,-12)]      # hoechstens so laut gegen den Song: Anlauf, Schlag, Ausklang
    g=min(m_+AB+e(s,z+a,z+b)-e(y,z+a,z+b) for a,b,m_ in F); y*=db(g); fx+=y
    if c: z_=c[0][0]; y_=spur(c); fx+=y_*db(KL+e(s,z_-.01,z_+.07)-e(y_,z_-.01,z_+.07))      # Klick einzeln begrenzen, er liegt in einer leisen Luecke
    T_.append((z+T0,a_,*[round(e(y,z+a,z+b)-e(s,z+a,z+b)) for a,b,_ in F]))
m=(s+fx)*db(float(os.environ.get('LAUT','0.2'))); m,g=q.limiter(m,.80); m*=np.interp(t,[0,NB-18,NB-2],[1,1,0])[:,None]; wavfile.write('mix.wav',SR,(m*32767).astype(np.int16)); wavfile.write('fx.wav',SR,(fx*32767).astype(np.int16))
print('LUFS-Mix',round(e(m,0,16)-.7,1)); print('Limiter %.1f dB'%(-20*np.log10(g.min())),'| Effekte %.1f dB unter dem Song'%(e(s,0,ENDE/30)-e(fx,0,ENDE/30)))
for x in T_: print('%6.2f %-7s Anlauf %4d  Schlag %4d  danach %4d'%x)
