"""Ton: Song (../ton/roh.wav), leise echte Atmosphaere der Orte, leise Effekte auf den Schnitten -> mix.wav"""
import sys; H='/tmp/claude-0/s/668671026897/scratchpad/'; sys.path.append(H+'m/v9')
import numpy as np, sfx as q
from scipy.io import wavfile
from scipy.signal import fftconvolve
from plan import fr
SR=48000; NB=444; N=int(NB/30*SR); q.NB,q.N=NB,N; F=q.F; db=q.db
song=q.lade('../ton/roh.wav')[int(1.2570*SR):int(15.865*SR)]; L=min(len(song),N); s=np.zeros((N,2)); s[:L]=song[:L]; t=np.arange(N)/SR*30
E0=fr(24)
s[:200]*=np.linspace(0,1,200)[:,None]; x=s*np.interp(t,[0,E0-6,E0+26],[1,1,0])[:,None]
r=np.random.default_rng(5); n=int(2*SR); h=r.normal(0,1,(n,2))*np.exp(-np.arange(n)/SR/.45)[:,None]; h=q.filt(h,'low',3800,2); h=q.filt(h,'high',160,2); h/=np.sqrt((h**2).sum(0)); z=s*np.interp(t,[0,E0-24,E0-4,E0+14,E0+18],[0,0,1,1,0])[:,None]; s=x+.5*np.stack([fftconvolve(z[:,c],h[:,c])[:N] for c in(0,1)],1)
K=lambda k,d=0:fr(k)+d
# Bumm: sitzt auf dem gemessenen Schlag im Song (Bild, Kommazahl) und hat dessen Basston. Alles andere sitzt auf dem Bildwechsel.
def bumm(ton,laenge=.30):
    n=int(.9*SR); u=np.arange(n)/SR; f=ton*(1+1.6*np.exp(-u/.018)); y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-u/laenge)*np.minimum(1,u/.002)
    k=q.filt(np.stack([r.normal(0,1,n)*np.exp(-u/.016)]*2,1),'band',(900,4200),2); return y[:,None]*.9+k*.5
def klang(n_,vor):       # vor: so viele ms darf der Klang vor dem Bildwechsel schon laut sein
    y=q.lade(H+f'm/v9/sfx/{n_}.wav'); y=y/np.abs(y).max(); e=np.convolve(np.abs(y).max(1),np.ones(480)/480,'same'); k=int(np.argmax(e)); v=int(vor/1000*SR); y=y[max(0,k-v):].copy(); w=min(v,k); y[:w]*=np.linspace(0,1,w)[:,None]**1.5; return y,w
C,Dis,D=65.4,77.8,73.4
B=[(4.8,Dis,-3),(37.7,C,-9),(53.6,C,0),(85.8,C,-8),(149.5,C,0),(245.2,D,0),(292.6,D,-8),(341.0,D,0),(372.6,D,-8)]
# Klang je Uebergang, passend zu UE in edit.py
W=[(fr(j),'w_cape',g,p) for j,g,p in((1,-5,-.3),(3,-3,.3),(11,-5,.2),(14,-6,-.3),(17,-6,.1),(21,-3,.3))]                                    # reissen
W+=[(fr(j)-5,'s_cam',-13,-p) for j,p in((6,-.4),(12,.3),(20,-.3))]+[(fr(j),'w_fast',-5,p) for j,p in((6,-.4),(12,.3),(20,-.3))]             # flick
W+=[(fr(j)+d,'s_cam',g,.1) for j in(2,13) for d,g in((-6,-13),(-2,-10))]+[(fr(j),'w_fast',-8,.1) for j in(2,13)]                            # flacker
W+=[(fr(j)+d,'s_cam',g,-.1) for j in(5,9,18) for d,g in((-5,-12),(0,-9))]                                                                  # stotter
W+=[(fr(j),'w_fast',-6,0) for j in(8,19)]                                                                                                  # leck
W+=[(K(k),'s_cam',-12,0) for k in(4,7,10,16,22)]+[(K(24),'r_dark',-6,0)]                                                                   # One Framers, Schluss
VOR=dict(w_cape=60,w_fast=20,s_cam=8,r_dark=170); fx=np.zeros((N,2))
def lege(y,t0,g,p):
    y=y*db(g)*np.array([np.cos((p*.6+1)*np.pi/4),np.sin((p*.6+1)*np.pi/4)])*1.3; a=int(round(t0*SR)); o=max(0,-a); a=max(0,a); l=min(len(y)-o,N-a); fx[a:a+l]+=y[o:o+l]
for f,t_,g in B: lege(bumm(t_),f/30-.010,g-1.5,0)
for f,n_,g,p in W:
    y,w=klang(n_,VOR[n_])
    if n_=='r_dark': y=y[:w+int(.02*SR)]; y[-960:]*=np.linspace(1,0,960)[:,None]
    lege(y,f/30-w/SR,g,p)
np.save('fx.npy',fx); s=s*db(-1.4); G=float(sys.argv[1]) if len(sys.argv)>1 else -10.; alle=q.grenze(s,fx*db(G),9.); y,g=q.limiter(s+alle,.86); y*=np.interp(t,[0,NB-20,NB-2],[1,1,0])[:,None]; wavfile.write('mix.wav',SR,(y*32767).astype(np.int16)); print('Limiter max %.1f dB'%(-20*np.log10(g.min())))
ee=lambda x,a,b:10*np.log10((q.K(x[F(a):F(b)])**2).mean()+1e-12); D=[]
for a in range(0,E0,48): b=min(a+48,E0); D.append(ee(s,a,b)-ee(alle,a,b)); print(a,b,'Song %.1f dB, Effekte %.1f dB darunter'%(ee(s,a,b),D[-1]))
print('Mittel %.1f'%np.mean(D))
