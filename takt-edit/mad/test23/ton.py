"""Ton: Song (Mad), leise echte Atmosphaere der Orte, leise Effekte auf den Schnitten -> mix.wav"""
import sys; H=__import__('os').environ.get('MATERIAL','.')+'/'; sys.path.append(H+'m/v9')
import numpy as np, sfx as q
from scipy.io import wavfile
from scipy.signal import fftconvolve
from plan import fr,T0,DT
SR=48000; NB=448; N=int(NB/30*SR); q.NB,q.N=NB,N; F=q.F; db=q.db
song=q.lade('../mad.wav'); L=min(len(song),N); s=np.zeros((N,2)); s[:L]=song[:L]; t=np.arange(N)/SR*30
E0=fr(29)
s[:200]*=np.linspace(0,1,200)[:,None]; x=s*np.interp(t,[0,E0-30,E0+58],[1,1,0])[:,None]
r=np.random.default_rng(5); s=x
K=lambda k,d=0:fr(k)+d
# Bumm: sitzt auf dem gemessenen Schlag im Song (Bild, Kommazahl) und hat dessen Basston. Alles andere sitzt auf dem Bildwechsel.
def bumm(ton,laenge=.30):
    n=int(.9*SR); u=np.arange(n)/SR; f=ton*(1+1.6*np.exp(-u/.018)); y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-u/laenge)*np.minimum(1,u/.002)
    k=q.filt(np.stack([r.normal(0,1,n)*np.exp(-u/.016)]*2,1),'band',(900,4200),2); return y[:,None]*.9+k*.5
def klang(n_,vor):       # vor: so viele ms darf der Klang vor dem Bildwechsel schon laut sein
    y=q.lade(n_ if '/' in n_ else H+f'm/v9/sfx/{n_}.wav'); y=y/np.abs(y).max(); e=np.convolve(np.abs(y).max(1),np.ones(480)/480,'same'); k=int(np.argmax(e)); v=int(vor/1000*SR); y=y[max(0,k-v):].copy(); w=min(v,k); y[:w]*=np.linspace(0,1,w)[:,None]**1.5; return y,w
B=[((.437+.85714*k)*30,69.3,g) for k,g in enumerate((-1,-5,-7,-3,-8,-3,-8,-5,-3,-8,-3,-8,-7,-2))]      # auf den 14 harten Schlaegen, Ton Cis wie der Song
import edit as E
X=H+'mad/v19/neu/'
kt=sorted(E.UE)[1:]; W=[]; pan={0:.35,180:-.35,90:0,270:0}
for g in E.MAD:      # jedes Haengenbleiben hoert man leise mit: Schlag, dann zwei ganz kurze leise Ticks
    for m in g: W+=[(m,'i_short',-5,0,12) if g is E.MAD[0] or m==g[0] else (m,X+'licht.wav',1,0,30),(m+2,'i_short',-13,.3,8),(m+4,'i_short',-13,-.3,8)]
for j in kt:      # Klang: Bild, Name, Pegel, Seite, Vorlauf in ms (so lange wie die Bewegung vor dem Schnitt)
    a,w=E.UE[j][:2]; f=fr(j); p=pan[w]
    if a=='wisch': W+=[(f,'w_pass',0,p,140),(f,'i_deep',-3,0,15)]+([(f,'i_short',-2,0,15)] if j==0 else [])
    if a=='flick': W+=[(f,'w_cape',3,p,90),(f,'i_short',-4,0,15)]
    if a=='kamera': W+=[(f,'i_deep',-4,0,15)]
    if a=='schlag': W+=[(f,'i_deep',-3,0,15),(f,'i_short',-3,0,15)]
    if a=='grunge': W+=[(f,'i_deep',-2,0,15),(f,'i_short',-3,0,15)]
    if a=='invert': W+=[(f,'w_pass',1,-.3,110),(f,'i_deep',-3,0,15),(f,'i_short',-3,0,12)]
    if a=='kopf': W+=[(f,'i_short',-3,0,12),(f,'w_cape',-4,0,60)]
    if a=='taxi': W+=[(f+1,X+'taxi_k.wav',-3,.2,230),(f+1,'w_pass',0,-.3,160),(f,'i_deep',-3,0,15)]
    if a=='stange': W+=[(f,'w_pass',2,.3,150),(f,'i_short',-5,0,15)]
    if a=='dunkel': W+=[(f,'w_lang',2,0,220),(f,'i_deep',-7,0,15)]
W+=[(E0,'r_dark',-14,0,170),(fr(27)+E.ZU[1],H+'mad/v19/tuer/t2.wav',2,0,12),(fr(27)+E.ZU[1],'i_deep',-3,0,15),(fr(5)+1,X+'taxi_k.wav',0,.3,400),(fr(5)+3,'w_pass',1,.35,160),(fr(5),'i_deep',-3,0,15),(fr(3)+3,X+'knopf.wav',4,0,15),(fr(2),'i_short',-3,0,12),(fr(3)+7,X+'motor_k.wav',-4,0,430),(fr(0),'i_short',0,0,15),(fr(0),'i_deep',0,0,15)]      # der erste Schlag bekommt mehr Wucht
for j in E.RUCK: W+=[(fr(j),'w_lang',2,0,210),(fr(j),'i_deep',-2,0,15),(fr(j)-2,'i_short',-9,.3,10),(fr(j)-4,'i_short',-12,-.3,10)]      # zieht mit dem Wackeln an und schlaegt beim Einrasten ein
W+=[(max(0,fr(j)),X+'korn.wav',2,0,100 if j>=0 else 5) for j in E.GRUNGE]      # Rauschen, so lang wie das Korn im Bild
# Kamera: jeder Klick gehoert zu einem Bild, das hart aufblitzt. Bild, Klang, Seite, Ziel in dB zum Song
KK=[x for f in [fr(j) for j in kt if E.UE[j][0]=='kamera'] for x in((f+E.SERIE[0]+.2,'s_dslr',-.25,5),(f+.4,'s_dslr',.25,3))]+[(fr(x)+.2,'s_film',0,5) for x in E.FOTO]
import json,os; KG=json.load(open('klick.json')) if os.path.exists('klick.json') else [0]*len(KK)
W+=[(f,n,g,p,8) for (f,n,p,z),g in zip(KK,KG)]
# Platz fuer die Effekte: der Song geht kurz vor und kurz nach jedem Schnitt etwas zurueck, auf dem Schlag selbst ist er voll da
P_=np.zeros(N)
for j in [j for j in kt if E.UE[j][0]!='mad']: f=fr(j); P_=np.minimum(P_,np.interp(t,[f-6,f-4,f-.9,f-.4,f+2.2,f+3.5,f+8,f+12],[0,-3.5,-3.5,0,0,-2.5,-2.5,0]))
s=s*(10**(P_/20))[:,None]
fx=np.zeros((N,2))
def lege(y,t0,g,p):
    y=y*db(g)*np.array([np.cos((p*.6+1)*np.pi/4),np.sin((p*.6+1)*np.pi/4)])*1.3; a=int(round(t0*SR)); o=max(0,-a); a=max(0,a); l=min(len(y)-o,N-a); fx[a:a+l]+=y[o:o+l]
for f,t_,g in B: lege(bumm(t_),f/30-.010,g-1.5,0)
for f,n_,g,p,v_ in W:
    y,w=klang(n_,v_)
    if n_=='r_dark': y=y[:w+int(.02*SR)]; y[-960:]*=np.linspace(1,0,960)[:,None]
    lege(y,f/30-w/SR,g,p)
G=float(sys.argv[1]) if len(sys.argv)>1 else -10.; s=s*db(-2.2); alle=q.grenze(s,fx*db(G),3.5); y=s+alle
# lauter: erst weich anheben und Spitzen sanft abfangen, dann der kurze Begrenzer
from scipy.ndimage import maximum_filter1d
from scipy.signal import lfilter
LAUT=float(os.environ.get('LAUT','5.4')); y=y*db(LAUT); e_=maximum_filter1d(np.abs(y).max(1),int(.004*SR)); a_=np.exp(-1/(.060*SR)); z=e_.copy(); d=4; m_=z[::d].copy(); c_=a_**d
for i in range(1,len(m_)): m_[i]=max(m_[i],m_[i-1]*c_)
g_=np.minimum(1,.68/np.maximum(np.repeat(m_,d)[:len(y)],1e-9))**.75; g_=np.convolve(np.pad(g_,(96,96),'edge'),np.ones(193)/193,'valid'); y=y*g_[:,None]; print('Abfangen im Mittel %.1f dB, max %.1f dB'%(-20*np.log10(g_).mean(),-20*np.log10(g_.min())))
y,g=q.limiter(y,.72); y*=np.interp(t,[0,NB-20,NB-2],[1,1,0])[:,None]; wavfile.write('mix.wav',SR,(y*32767).astype(np.int16)); print('Limiter max %.1f dB'%(-20*np.log10(g.min())))
ee=lambda x,a,b:10*np.log10((q.K(x[int(a*SR/30):int(b*SR/30)])**2).mean()+1e-12)
print('gesamt: Effekte %.1f dB unter dem Song'%(ee(s,0,E0)-ee(alle,0,E0)))
for j in kt: f=fr(j); print('%5.2f s %-8s'%(f/30,E.UE[j][0]),*['%s %+5.1f'%(n,ee(alle,f+a,f+b)-ee(s,f+a,f+b)) for n,a,b in(('davor',-5,-.5),('Schlag',-.3,2),('danach',3,8))])

hp=lambda x:q.filt(x,'band',(2000,9000),2)
import numpy as np
sh,ah=hp(s),hp(alle)
NG=[]
for (f,n,p,z),g in zip(KK,KG): d=ee(ah,f-.3,f+2)-ee(sh,f-.3,f+2); NG.append(float(np.clip(g+z-d,-14,20))); print('Klick %5.2f s %-7s %+5.1f dB zum Song (2-9 kHz)'%(f/30,n,d))
if 'mess' in sys.argv: json.dump(NG,open('klick.json','w'))
