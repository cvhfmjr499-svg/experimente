"""Ton: Song (../ton/roh.wav), leise echte Atmosphaere der Orte, leise Effekte auf den Schnitten -> mix.wav"""
import sys; H='/tmp/claude-0/s/668671026897/scratchpad/'; sys.path.append(H+'m/v9')
import numpy as np, sfx as q
from scipy.io import wavfile
from scipy.signal import fftconvolve
from plan import fr
SR=48000; NB=444; N=int(NB/30*SR); q.NB,q.N=NB,N; F=q.F; db=q.db
song=q.lade('../ton/roh.wav')[int(1.2470*SR):int(15.855*SR)]; L=min(len(song),N); s=np.zeros((N,2)); s[:L]=song[:L]; t=np.arange(N)/SR*30
E0=fr(24)
s[:200]*=np.linspace(0,1,200)[:,None]; x=s*np.interp(t,[0,E0-6,E0+26],[1,1,0])[:,None]
r=np.random.default_rng(5); n=int(2*SR); h=r.normal(0,1,(n,2))*np.exp(-np.arange(n)/SR/.45)[:,None]; h=q.filt(h,'low',3800,2); h=q.filt(h,'high',160,2); h/=np.sqrt((h**2).sum(0)); z=s*np.interp(t,[0,E0-24,E0-4,E0+14,E0+18],[0,0,1,1,0])[:,None]; s=x+.5*np.stack([fftconvolve(z[:,c],h[:,c])[:N] for c in(0,1)],1)
K=lambda k,d=0:fr(k)+d
E=[(5,'i_deep',-6,0),(5,'w_gust',-11,0),(K(1),'w_fast',-4,-.3),(28,'s_cam',-9,.2),(K(2),'w_gust',-6,.2),(K(2),'i_deep',-9,0),(45,'i_deep',-8,0),(K(3),'w_cape',-3,.3),(K(3),'i_deep',-2,0),(K(4),'s_cam',-11,0),(K(5),'i_deep',-8,0),(K(6),'w_fast',-5,-.4),(K(8),'w_gust',-6,0),(K(9),'r_dark',-4,0),(K(9),'i_deep',-2,0),(K(10),'s_cam',-11,0),(K(11),'w_cape',-6,.2),(K(12,-4),'s_cam',-9,-.2),(K(13),'w_gust',-6,.2),(K(14),'w_cape',-6,-.3),(K(15),'i_deep',-2,0),(K(17),'w_fast',-6,0),(K(18),'i_deep',-8,0),(K(19),'w_gust',-6,0),(K(16),'s_cam',-11,0),(K(20,-4),'s_cam',-9,-.2),(K(20),'w_gust',-9,0),(K(21),'w_cape',-3,-.3),(K(21),'i_deep',-3,0),(K(23),'i_deep',-8,0),(K(24),'r_dark',-4,0)]
fx=np.zeros((N,2))
for f,n_,g,p in E:
    y=q.lade(H+f'm/v9/sfx/{n_}.wav'); y=y/np.abs(y).max(); k=int(np.argmax(np.abs(y).max(1))); y=y*db(g)*np.array([np.cos((p*.6+1)*np.pi/4),np.sin((p*.6+1)*np.pi/4)])*1.3; a=F(f)-k; o=max(0,-a); a0=max(0,a); l=min(len(y)-o,N-a0); v=np.zeros((N,2)); v[a0:a0+l]=y[o:o+l]
    if n_=='r_dark': v[F(f+.6):]=0
    fx+=v
s=s*db(-1.4); G=float(sys.argv[1]) if len(sys.argv)>1 else -10.; alle=q.grenze(s,fx*db(G),9.); y,g=q.limiter(s+alle,.86); y*=np.interp(t,[0,NB-20,NB-2],[1,1,0])[:,None]; wavfile.write('mix.wav',SR,(y*32767).astype(np.int16)); print('Limiter max %.1f dB'%(-20*np.log10(g.min())))
ee=lambda x,a,b:10*np.log10((q.K(x[F(a):F(b)])**2).mean()+1e-12); D=[]
for a in range(0,E0,48): b=min(a+48,E0); D.append(ee(s,a,b)-ee(alle,a,b)); print(a,b,'Song %.1f dB, Effekte %.1f dB darunter'%(ee(s,a,b),D[-1]))
print('Mittel %.1f'%np.mean(D))
