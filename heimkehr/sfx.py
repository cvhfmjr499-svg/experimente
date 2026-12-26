"""Mischt Soundeffekte (sfx/), echtes NASA-Grollen (son/) und den Song a.wav zu mix.wav. Zeiten = Bildnummern (30/s)."""
import numpy as np,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly
SR=48000; N=int(430/30*SR); F=lambda f:int(round(f/30*SR)); db=lambda x:10**(x/20)
def lade(p):
    sr,y=wavfile.read(p); y=y.astype(np.float64)/(np.iinfo(y.dtype).max if y.dtype.kind=='i' else 1)
    if y.ndim==1: y=np.stack([y,y],1)
    return resample_poly(y,SR//np.gcd(SR,sr),sr//np.gcd(SR,sr),axis=0) if sr!=SR else y
def filt(y,typ,f,o=4): return sosfilt(butter(o,f,typ,fs=SR,output='sos'),y,axis=0)
# (Bild, Klang, Pegel dB, links/rechts -1..1, Ducken dB)  -- der lauteste Moment des Klangs liegt auf dem Bild
E=[(2,'s_mirr',-7,-.5,0),(3,'w_fast',-5,.5,0),(5,'s_mirr',-7,.5,0),(6,'w_blade',-6,-.4,0),(8,'x_big',-9,0,0),(9,'s_mirr',-6,-.5,0),(11,'w_fast',-5,.5,0),(12,'s_mirr',-6,-.5,0),(13,'w_blade',-5,.4,0),
(20,'r_rush',0,0,2),(22,'x_huge',0,0,7),(22,'i_deep',0,0,0),(34,'w_fast',-1,-.5,2),(34,'i_short',-4,0,3),(38,'s_cam',-3,.3,1),(40,'x_big',0,0,5),(46,'g_short',-6,.4,0),(58,'s_mirr',-3,-.4,1),
(64,'w_cape',0,.3,3),(65,'i_slam',-3,0,2),(69,'s_cam',-3,-.3,1),(71,'b_deep',0,0,4),(88,'w_gust',0,-.4,3),(89,'i_short',-3,0,3),(95,'g_short',-5,.5,0),(102,'w_blade',0,.6,2),(102,'g_burst',-7,-.4,0),(107,'r_rev',-1,0,3),(108,'b_wide',0,0,5),(114,'g_short',-6,-.4,0),(120,'i_deep',-2,0,4),
(138,'w_lang',-2,.3,2),(157,'g_short',-6,.5,0),(162,'w_pass',0,.2,3),(163,'i_short',-4,0,3),(169,'g_short',-5,-.5,1),(181,'w_blade',-4,.4,1),
(187,'w_fast',0,-.3,2),(188,'i_deep',-3,0,4),(198,'s_cam',-2,.3,1),(200,'i_short',0,0,5),(214,'s_mirr',-3,-.6,1),(215,'s_mirr',-3,.6,1),(216,'s_mirr',-3,-.6,1),(217,'s_mirr',-3,.6,1),(216,'w_deep',-1,0,3),(218,'b_deep',0,0,4),
(231,'g_short',-5,.5,1),(237,'w_lang',-2,-.3,2),(237,'i_short',-4,0,3),(255,'s_mirr',-4,.4,1),(260,'g_roll',-2,.2,2),(261,'x_big',-1,0,4),(267,'g_short',-6,.4,1),(274,'i_sub',-1,0,3),(285,'w_cape',0,.4,3),(286,'i_short',-4,0,2),
(296,'r_snatch',-1,0,2),(298,'x_huge',1,0,7),(310,'g_short',-5,-.4,1),(317,'g_burst',-4,.4,2),(323,'w_fast',0,-.6,2),(329,'w_blade',0,.6,2),(329,'i_sub',-1,0,3),(341,'s_mirr',-3,0,1),(345,'r_dark',0,0,3),
(347,'b_wide',1,0,6),(349,'w_cloth',0,-.4,2),(353,'w_cloth',-1,.5,2),(359,'w_gust',0,.4,3),(360,'b_deep',-3,0,3),(366,'g_short',-5,.4,1),(378,'g_short',-5,-.4,1),
(384,'p_big',3,0,4),(384,'i_deep',1,0,6),(396,'p_plu',0,.3,2),(409,'s_cam',-4,.3,1),(414,'w_cape',-1,0,3),(415,'i_deep',-1,0,5)]
HK=lambda pts:np.interp(np.arange(N)/SR*30,[p[0] for p in pts],[db(p[1]) for p in pts])[:,None]      # Pegelkurve ueber Bildnummern
def mischen(E=E):
    song=lade('a.wav')[:N]; song=np.pad(song,((0,max(0,N-len(song))),(0,0)))
    fx=np.zeros((N,2)); sp=[]; duck=np.zeros(N)
    for f,n,g,p,d in E:
        y=lade(f'sfx/{n}.wav'); y=y/np.abs(y).max(); k=int(np.argmax(np.abs(y).max(1))); y=y*db(g)*np.array([np.cos((p*.6+1)*np.pi/4),np.sin((p*.6+1)*np.pi/4)])*1.3
        a=F(f)-k; q0=max(0,-a); a0=max(0,a); L=min(len(y)-q0,N-a0); s=np.zeros((N,2)); s[a0:a0+L]=y[q0:q0+L]
        if n in('r_rush','r_snatch','r_dark','r_rev'): s[F(f+1.6):]=0       # Anlauf bricht vor dem Einschlag ab
        fx+=s; sp.append(s)
        if d: t=np.arange(N)-F(f)+int(.012*SR); e=np.where(t<0,0,np.minimum(t/(.012*SR),1)*np.exp(-np.maximum(t-.09*SR,0)/(.13*SR))); duck=np.maximum(duck,d*e)
    # echtes Raketengrollen (KSC, ohne Sprecher), Wiedereintritt und Fallschirme aus der Kapsel, unter Wasser
    c=lade('son/CAM.wav')[int(1.2*SR):int(7.0*SR)]; c=c/np.abs(c).max(); nah=np.zeros((N,2)); a=F(22); L=min(len(c),F(118)-a); nah[a:a+L]=c[:L]; dumpf=filt(nah,'low',420); w=HK([(0,-90),(70,-90),(71,0),(88,0),(89,-90),(430,-90)]); bett=nah*(1-w)*HK([(22,0),(30,-2),(40,1),(65,1),(71,-2),(89,-4),(104,-6),(107,-16),(108,-60),(430,-60)])+dumpf*w*1.6
    p=lade('son/PL2.wav'); p=p/np.abs(p).max(); h=np.zeros((N,2)); a=F(297); h[a:F(347)]=p[SR*2:SR*2+F(347)-a]; bett+=h*HK([(296,-40),(298,-7),(320,-5),(340,-1),(346,0),(347,-60),(430,-60)])
    p=lade('son/CH2.wav'); p=p/np.abs(p).max(); h=np.zeros((N,2)); a=F(347); h[a:F(384)]=p[SR*3:SR*3+F(384)-a]; bett+=h*HK([(346,-40),(350,-13),(383,-12),(384,-60),(430,-60)])
    u=lade('sfx/u_deep.wav')[SR*12:]; u=u/np.abs(u).max(); h=np.zeros((N,2)); a=F(384); h[a:F(400)]=u[:F(400)-a]; bett+=h*HK([(383,-60),(385,0),(394,-1),(399,-40),(430,-60)])
    q=lade('sfx/q_quake.wav'); q=np.tile(q/np.abs(q).max(),(2,1)); h=np.zeros((N,2)); a=F(261); h[a:F(286)]=q[:F(286)-a]; bett+=h*HK([(260,-30),(266,-5),(284,-3),(286,-60)])
    d=np.interp(np.arange(N)/SR*30,[0,19.4,19.9,21.6,22,430],[0,0,7,7,0,0])            # Loch direkt vor dem Einschlag
    s=song*db(-1.2)*db(-(np.minimum(duck*.25,1.5)+d))[:,None]
    w=np.interp(np.arange(N)/SR*30,[383.5,384.5,391,397,430],[0,.75,.6,0,0])[:,None]; s=s*(1-w)+filt(s,'low',380,2)*w*1.5   # unter Wasser klingt der Song dumpf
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
if __name__=='__main__':
    s,fx,b,sp=mischen(); plus=[]
    for (f,n,g,p,d),r in zip(E,verhaeltnis(s,sp)):      # zu leise Effekte bis zu 9 dB anheben
        ziel=-6 if g<=-9 else 0; plus.append(float(np.clip(ziel-max(r),0,5)))
    E=[(f,n,g+q,p,d) for (f,n,g,p,d),q in zip(E,plus)]; s,fx,b,sp=mischen(E); alle=grenze(s,fx+b); wavfile.write('_s.wav',SR,s.astype(np.float32)); wavfile.write('_f.wav',SR,alle.astype(np.float32))
    y,g=limiter((s+alle)*db(1.0)); y[F(428.2):]*=np.linspace(1,0,N-F(428.2))[:,None]; wavfile.write('mix.wav',SR,(y*32767).astype(np.int16))
    print('Limiter: Mittel %.1f dB, max %.1f dB, Anteil >3 dB: %.0f%%'%(20*np.log10(g).mean(),-20*np.log10(g.min()),100*(g<db(-3)).mean()))
    R=verhaeltnis(s,sp); print('zu leise:',[(e[0],e[1],round(max(r))) for e,r in zip(E,R) if max(r)<-3],'von',len(E)); print('angehoben:',[(e[0],e[1],round(q)) for e,q in zip(E,plus) if q>.5])
    for a,e,n in((22,60,'Start'),(72,87,'dumpf'),(300,345,'Plasma'),(350,383,'Wind'),(385,395,'Wasser')): print(n,[round(10*np.log10((filt(b[F(a):F(e)].mean(1),'band',[l,h])**2).mean()/(filt(s[F(a):F(e)].mean(1),'band',[l,h])**2).mean())) for _,l,h in BA])
