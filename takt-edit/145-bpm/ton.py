"""Ton: Sound mit Ausklang, leise Effekte auf den Schnitten -> mix.wav"""
import sys,os; Z=os.environ.get('ARBEIT','.')+'/'; sys.path.append(Z+'m/v9')
import numpy as np, sfx as q
from scipy.io import wavfile
from scipy.signal import fftconvolve
from plan import *
import edit as E
SR=48000; NB=N; n_=int(NB/30*SR); q.NB,q.N=NB,n_; db=q.db; t=np.arange(n_)/SR*30; r=np.random.default_rng(5)
a=q.lade('../a.wav'); s=np.zeros((n_,2)); x=a[int(T0*SR):int(T0*SR)+n_]; s[:len(x)]=x; s[:96]*=np.linspace(0,1,96)[:,None]      # der Sound klingt am Ende von selbst aus
def klang(f,vor):
    y=q.lade(f if '/' in f else Z+f'm/v9/sfx/{f}.wav'); y=y/np.abs(y).max(); e=np.convolve(np.abs(y).max(1),np.ones(480)/480,'same'); k=int(np.argmax(e)); v=int(vor/1000*SR); y=y[max(0,k-v):].copy(); w=min(v,k); y[:w]*=np.linspace(0,1,w)[:,None]**1.5 if w else 1; return y,w
def bumm(ton=55.,l=.26):
    u=np.arange(int(.8*SR))/SR; f=ton*(1+1.6*np.exp(-u/.018)); y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-u/l)*np.minimum(1,u/.002); return y[:,None]*np.ones(2)
X=Z+'mad/v19/neu/'; W=[]; pan={0:.35,180:-.35,90:0,270:0}
for k in range(1,K_):
    a_,w=E.UE[k]; f=CUT[k]; p=pan[w]
    W+={'wisch':[(f,'w_pass',0,p,140),(f,'i_deep',-4,0,15)],'flick':[(f,'w_cape',2,p,90),(f,'i_short',-4,0,15)],'schlag':[(f,'i_deep',-1,0,15),(f,'i_short',-3,0,15)],'grunge':[(f,X+'korn.wav',1,0,100),(f,'i_deep',-3,0,15),(f,'i_short',-4,0,15)],
        'dunkel':[(f,'i_deep',-1,0,15),(f,'w_cape',-3,0,90)],'ruck':[(f,'w_lang',2,0,210),(f,'i_deep',-2,0,15),(f-2,'i_short',-9,.3,10),(f-4,'i_short',-12,-.3,10)],'kamera':[(f,'i_deep',-4,0,15),(f-3.8,'s_cam',2-(6 if k==4 else 0),0,120)]}[a_]
W+=[(ENDE,'i_deep',-5,0,15)]
fx=np.zeros((n_,2))
def lege(y,z,g,p):
    y=y*db(g)*np.array([np.cos((p*.6+1)*np.pi/4),np.sin((p*.6+1)*np.pi/4)])*1.3; i=int(round(z*SR)); o=max(0,-i); i=max(0,i); l=min(len(y)-o,n_-i)
    if l>0: fx[i:i+l]+=y[o:o+l]
for k in (5,7,9,12,14,16,18,21): lege(bumm(),(Q[k][0]-T0)-.008,-4,0)
for f,n,g,p,v in W:
    y,w=klang(n,v); y=y[:w+int(.02*SR)] if n=='r_dark' else y; lege(y,f/30-w/SR,g,p)
stift=np.zeros((n_,2))
# Platz fuer die Effekte: der Song geht kurz vor und nach jedem Schnitt etwas zurueck, auf dem Schlag ist er voll da
P=np.zeros(n_)
for f in CUT[1:K_]: P=np.minimum(P,np.interp(t,[f-6,f-4,f-.9,f-.4,f+2.2,f+3.5,f+7,f+11],[0,-2,-2,0,0,-1.5,-1.5,0]))
s=s*db(P)[:,None]*db(-2.2); G=float(os.environ.get('G','-12')); alle=q.grenze(s,fx*db(G)+stift*db(float(os.environ.get('ST','-13'))),4.); m=(s+alle)*db(float(os.environ.get('LAUT','2.2')))
m,g=q.limiter(m,.80); m*=np.interp(t,[0,NB-18,NB-2],[1,1,0])[:,None]; wavfile.write('mix.wav',SR,(m*32767).astype(np.int16)); print('Limiter max %.1f dB'%(-20*np.log10(g.min())))
e=lambda x,a,b:10*np.log10((q.K(x[int(max(0,a)*SR/30):int(b*SR/30)])**2).mean()+1e-12)
print('Effekte %.1f dB unter dem Song'%(e(s,0,ENDE)-e(alle,0,ENDE)))
for k in range(1,K_): f=CUT[k]; print('%5.2f %-7s'%(f/30,E.UE[k][0]),*['%+5.1f'%(e(alle,f+a,f+b)-e(s,f+a,f+b)) for a,b in((-5,-.5),(-.3,2),(3,8))],end=' | ' if k%3 else '\n')
