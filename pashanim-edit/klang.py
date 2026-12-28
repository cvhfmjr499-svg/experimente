"""Ton: Song (oder Testtakt, solange kein Song da ist) + leise Effekte, Abstand 18 dB"""
import numpy as np,subprocess,wave
SR=48000
def band(x,a,b):
    f=np.fft.rfft(x,axis=0); q=np.fft.rfftfreq(len(x),1/SR); f*=(1/(1+(a/np.maximum(q,1))**4)/(1+(q/b)**4))[:,None]; return np.fft.irfft(f,len(x),axis=0)
def lade(p,ss,t): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-i',p,'-t',str(t),'-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
def mische(P,A,ENDE,ziel,ab=18.):
    F=P['FPS']; N=int(ENDE/F*SR); r=np.random.default_rng(3); B=60/P['BPM']; s=np.zeros((N,2)); fx=np.zeros((N,2)); L=P['LAENGE']
    def lege(z,y,t,g=1.):
        a=int(t*SR); o=max(0,-a); a=max(a,0); n=min(len(y)-o,N-a)
        if n>0: z[a:a+n]+=y[o:o+n]*g
    if P.get('SONG'): y=lade(P['SONG'],P['START'],N/SR); s[:len(y)]=y
    else:
        t=np.arange(int(.35*SR))/SR; kick=np.repeat((np.sin(2*np.pi*(48*t+9*(1-np.exp(-t/.03))))*np.exp(-t/.11))[:,None],2,1); hat=band(r.normal(0,1,(int(.06*SR),2)),6000,16000)*np.exp(-np.arange(int(.06*SR))/SR/.012)[:,None]
        for k in range(int(P['TESTTAKT_BIS']*2)): lege(s,hat,k*B/2,.25); (k%2==0) and lege(s,kick,k*B/2,.8)
    for a,z in zip(A,P['SZENEN']):
        t=a/F; e=z.get('rein')
        if e in('l','r','h','u'): n=int(.26*SR); q=np.arange(n)/n; y=band(r.normal(0,1,(n,2)),500,5200)*(np.where(q<.45,(q/.45)**2,((1-q)/.55)**1.6))[:,None]; p=.3 if e=='r' else -.3 if e=='l' else 0; lege(fx,y*[1-p,1+p],t-.11)
        elif e in('hell','schlag'): n=int(.3*SR); q=np.arange(n)/SR; lege(fx,(np.sin(2*np.pi*62*q)*np.exp(-q/.07))[:,None]*np.ones(2)*1.1,t); lege(fx,band(r.normal(0,1,(n,2)),1500,9000)*np.exp(-q/.02)[:,None],t,.6)
        for b in z.get('blitz',[]): n=int(.03*SR); lege(fx,band(r.normal(0,1,(n,2)),2500,9000)*np.exp(-np.arange(n)/SR/.005)[:,None],t+b/F,.6)
    w=lambda x:np.sqrt((x**2).mean()+1e-12); fx*=w(s)/w(fx)*10**(-ab/20); m=s+fx; m*=.80/max(np.abs(m).max(),1e-9); f=int(.4*SR); m[-f:]*=np.linspace(1,0,f)[:,None]
    print('Effekte %.1f dB unter Song'%(20*np.log10(w(s)/w(fx)))); h=wave.open(ziel,'wb'); h.setnchannels(2); h.setsampwidth(2); h.setframerate(SR); h.writeframes((m*32767).astype('<i2').tobytes()); h.close()
