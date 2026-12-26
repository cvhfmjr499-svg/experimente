"""Mischt Soundeffekte (sfx/) und den Song song.wav zu mix.wav. Zeiten = Bildnummern (30/s). Am Ende werden Song und Effekte gemeinsam leiser."""
import numpy as np,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly
SR=48000; NB=576; N=int(NB/30*SR); F=lambda f:int(round(f/30*SR)); db=lambda x:10**(x/20)
def lade(p):
    sr,y=wavfile.read(p); y=y.astype(np.float64)/(np.iinfo(y.dtype).max if y.dtype.kind=='i' else 1)
    if y.ndim==1: y=np.stack([y,y],1)
    return resample_poly(y,SR//np.gcd(SR,sr),sr//np.gcd(SR,sr),axis=0) if sr!=SR else y
def filt(y,typ,f,o=4): return sosfilt(butter(o,f,typ,fs=SR,output='sos'),y,axis=0)
# (Bild, Klang, Pegel dB, links/rechts -1..1, Ducken dB)  -- der lauteste Moment des Klangs liegt auf dem Bild
E=[(2,'s_mirr',-7,-.5,0),(3,'w_fast',-5,.5,0),(5,'s_mirr',-7,.5,0),(6,'w_blade',-6,-.4,0),(8,'s_mirr',-6,0,0),(9,'w_fast',-6,-.5,0),(11,'w_fast',-5,.5,0),(12,'s_mirr',-6,-.5,0),(13,'w_blade',-5,.4,0),
(20,'r_rush',0,0,2),(22,'x_huge',0,0,6),(22,'i_deep',0,0,0),(28,'g_short',-6,.4,0),(34,'w_fast',-1,-.5,2),(34,'i_short',-4,0,3),(39,'s_cam',-3,.3,1),(40,'p_big',-1,0,4),(46,'s_mirr',-5,.4,1),(52,'g_short',-6,-.4,0),(62,'w_gust',-1,-.3,2),(65,'i_deep',-3,0,3),(77,'g_short',-6,.4,0),
(88,'w_cape',0,.3,3),(89,'i_slam',-3,0,2),(95,'g_short',-6,-.5,0),(101,'w_blade',-1,.5,2),(102,'p_plu',-1,0,3),(114,'g_short',-6,.4,0),(119,'w_lang',-1,-.4,2),(120,'i_short',-4,0,3),(132,'g_short',-6,.4,0),
(137,'s_cam',-3,.3,1),(138,'x_big',-1,0,4),(145,'s_mirr',-5,-.4,1),(151,'g_short',-6,.5,0),(157,'s_mirr',-4,.3,1),(163,'w_blade',-2,.4,2),(164,'i_short',-4,0,3),(169,'g_short',-6,-.5,0),(181,'s_mirr',-5,.4,1),
(187,'w_fast',0,.5,2),(188,'i_deep',-3,0,4),(200,'s_cam',-2,-.3,2),(200,'i_short',-3,0,3),(212,'g_short',-6,.5,0),(214,'s_mirr',-3,-.6,1),(215,'s_mirr',-3,.6,1),(216,'s_mirr',-3,-.6,1),(217,'s_mirr',-3,.6,1),(218,'b_deep',-1,0,4),(224,'s_mirr',-5,.4,1),
(237,'w_lang',-3,-.3,2),(256,'r_snatch',-1,0,2),(261,'g_burst',-1,-.2,3),(261,'x_big',-1,0,5),(274,'w_deep',-1,.3,2),(274,'i_sub',-1,0,3),(280,'s_mirr',-5,-.4,1),(292,'g_short',-5,.5,1),(297,'s_cam',-2,.3,1),(298,'x_big',0,0,5),(310,'g_burst',-6,.4,1),
(316,'w_fast',0,-.6,2),(317,'i_short',-3,0,3),(323,'g_short',-6,.4,0),(329,'g_roll',-3,.3,2),(329,'i_sub',-1,0,3),(345,'r_rev',-1,0,3),(347,'b_wide',1,0,5),(354,'g_short',-6,-.4,1),(372,'w_gust',-1,.4,2),(373,'i_short',-6,0,2),(378,'s_mirr',-5,.4,1),
(396,'w_pass',-1,-.4,3),(397,'i_deep',-3,0,3),(403,'s_mirr',-5,.4,1),(415,'s_cam',-3,.3,1),(415,'b_deep',-3,0,3),(427,'s_mirr',-5,-.4,1),(433,'w_cape',-2,.3,2),(434,'i_deep',-3,0,3),(446,'g_short',-7,.4,0),(457,'w_deep',-2,-.3,2),(458,'i_sub',-3,0,2),(470,'g_short',-7,-.4,0),
(494,'w_lang',-3,.4,2),(495,'i_deep',-5,0,2),(513,'w_cloth',-3,-.4,1),(516,'w_cloth',-4,.4,1),(530,'g_short',-6,.3,1),(535,'w_cape',-4,-.3,1),(538,'b_wide',-2,0,2)]
HK=lambda pts:np.interp(np.arange(N)/SR*30,[p[0] for p in pts],[db(p[1]) for p in pts])[:,None]      # Pegelkurve ueber Bildnummern
def mischen(E=E):
    song=lade('song.wav')[:N]; song=np.pad(song,((0,max(0,N-len(song))),(0,0)))
    fx=np.zeros((N,2)); sp=[]; duck=np.zeros(N)
    for f,n,g,p,d in E:
        y=lade(f'sfx/{n}.wav'); y=y/np.abs(y).max(); k=int(np.argmax(np.abs(y).max(1))); y=y*db(g)*np.array([np.cos((p*.6+1)*np.pi/4),np.sin((p*.6+1)*np.pi/4)])*1.3
        a=F(f)-k; q0=max(0,-a); a0=max(0,a); L=min(len(y)-q0,N-a0); s=np.zeros((N,2)); s[a0:a0+L]=y[q0:q0+L]
        if n in('r_rush','r_snatch','r_dark','r_rev'): s[F(f+1.6):]=0       # Anlauf bricht vor dem Einschlag ab
        fx+=s; sp.append(s)
        if d: t=np.arange(N)-F(f)+int(.012*SR); e=np.where(t<0,0,np.minimum(t/(.012*SR),1)*np.exp(-np.maximum(t-.09*SR,0)/(.13*SR))); duck=np.maximum(duck,d*e)
    # unter Wasser (Bild 102-120) und im Feuer (261-347) liegt eine leise Atmosphaere unter dem Song
    bett=np.zeros((N,2)); u=lade('sfx/u_deep.wav')[SR*12:]; u=u/np.abs(u).max(); h=np.zeros((N,2)); a=F(100); h[a:F(121)]=u[:F(121)-a]; bett+=h*HK([(100,-40),(103,0),(116,-1),(120,-40),(NB,-60)])
    b=lade('feuer.wav'); b=b/np.abs(b).max(); h=np.zeros((N,2)); a=F(260); L=min(len(b),F(350)-a); h[a:a+L]=b[:L]; bett+=h*HK([(259,-40),(262,-1),(300,-1),(340,-2),(350,-50),(NB,-60)])
    d=np.interp(np.arange(N)/SR*30,[0,19.4,19.9,21.6,22,NB],[0,0,7,7,0,0])            # Loch direkt vor dem Einschlag
    s=song*db(-1.2)*db(-(np.minimum(duck*.25,1.5)+d))[:,None]
    w=np.interp(np.arange(N)/SR*30,[100.5,102,112,119.5,NB],[0,.55,.45,0,0])[:,None]; s=s*(1-w)+filt(s,'low',420,2)*w*1.4   # unter Wasser klingt der Song dumpfer
    return s,fx*db(-7),bett*db(-13),sp
K=lambda x:filt(filt(x,'high',90,2).mean(1),'high',60,1)          # grob wie das Ohr: tiefe Baesse zaehlen weniger
def grenze(s,x,abstand=5.):      # Effekte und Grollen bleiben ueberall mindestens 'abstand' dB unter dem Song
    from scipy.ndimage import uniform_filter1d,minimum_filter1d
    n=int(.10*SR); e=lambda y:uniform_filter1d(K(y)**2,n)+1e-10; sl=uniform_filter1d(K(s)**2,int(.4*SR))+1e-10; g=np.minimum(1,np.sqrt(sl/e(x))*db(-abstand)); g=uniform_filter1d(minimum_filter1d(g,int(.05*SR)),int(.05*SR)); return x*g[:,None]
def limiter(y,c=.83):
    from scipy.ndimage import minimum_filter1d,uniform_filter1d
    g=np.minimum(1,c/np.maximum(np.abs(y).max(1),1e-9)); g=uniform_filter1d(minimum_filter1d(g,int(.006*SR)),int(.004*SR)); return np.clip(y*g[:,None],-c,c),g
BA=[('Tief',30,150),('Mitte',150,1000),('Praes',1000,5000),('Hoch',5000,14000)]
def fenster(x,f):      # Energie je Frequenzbereich rund um Bild f, nur ein kurzes Stueck filtern
    a=max(0,F(f)-int(.35*SR)); e=min(N,F(f)+int(.35*SR)); m=x[a:e].mean(1); i0=max(0,F(f)-int(.07*SR))-a; i1=min(N,F(f)+int(.10*SR))-a
    return [10*np.log10((filt(m,'band',[l,h])[i0:i1]**2).mean()+1e-12) for _,l,h in BA]
def verhaeltnis(s,sp): return [[u-v for u,v in zip(fenster(x*db(-7),f),fenster(s,f))] for (f,*_),x in zip(E,sp)]
def ausklang():     # Outro: ab Bild 462 (15,4 s) wird alles gleichmaessig leiser, am letzten Bild ist es still
    t=np.arange(N)/SR*30; return db(np.interp(t,[0,462,500,530,555,NB-3],[0,0,-4,-10,-19,-38]))*np.interp(t,[0,NB-12,NB-1],[1,1,0])
if __name__=='__main__':
    s,fx,b,sp=mischen(); plus=[]
    for (f,n,g,p,d),r in zip(E,verhaeltnis(s,sp)):      # zu leise Effekte bis zu 9 dB anheben
        ziel=-6 if g<=-9 else 0; plus.append(float(np.clip(ziel-max(r),0,5)))
    E=[(f,n,g+q,p,d) for (f,n,g,p,d),q in zip(E,plus)]; s,fx,b,sp=mischen(E); alle=grenze(s,fx+b); wavfile.write('_s.wav',SR,s.astype(np.float32)); wavfile.write('_f.wav',SR,alle.astype(np.float32))
    y,g=limiter((s+alle)*db(1.0)); y*=ausklang()[:,None]; wavfile.write('mix.wav',SR,(y*32767).astype(np.int16))
    print('Limiter: Mittel %.1f dB, max %.1f dB, Anteil >3 dB: %.0f%%'%(20*np.log10(g).mean(),-20*np.log10(g.min()),100*(g<db(-3)).mean()))
    R=verhaeltnis(s,sp); print('zu leise:',[(e[0],e[1],round(max(r))) for e,r in zip(E,R) if max(r)<-3],'von',len(E)); print('angehoben:',[(e[0],e[1],round(q)) for e,q in zip(E,plus) if q>.5])
    e=lambda x,a,b:10*np.log10((K(x[F(a):F(b)])**2).mean()+1e-12)
    for a,e_ in((22,140),(140,260),(260,350),(350,460),(460,520),(520,576)): print(a,e_,'Song minus Effekte: %.1f dB, Endpegel %.1f'%(e(s,a,e_)-e(alle,a,e_),e(y,a,e_)))
