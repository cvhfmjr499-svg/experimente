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
    if P.get('SONG') and P.get('SONG_BIS'):      # Song endet mit kurzem Hall statt hart
        a=int(P['SONG_BIS']*SR); z=s[max(0,a-int(1.0*SR)):a].copy(); z[:4800]*=np.linspace(0,1,4800)[:,None]; n=int(1.6*SR); h=band(r.normal(0,1,(n,2)),180,4200)*np.exp(-np.arange(n)/SR/.42)[:,None]; h/=np.sqrt((h**2).sum(0)); M=len(z)+n; w=np.fft.irfft(np.fft.rfft(z,M,axis=0)*np.fft.rfft(h,M,axis=0),M,axis=0)[len(z):]; s[a-2400:a]*=np.linspace(1,0,2400)[:,None]; s[a:]=0; x=np.minimum(1,np.arange(n)/480)[:,None]; k=min(n,N-a); s[a:a+k]+=(w[:n]*x)[:k]*.8
    if P.get('SONG_ENDE'):      # Stimme endet hier; mit BEAT laeuft der Song ohne Stimme weiter bis ENDE
        a=int(P['SONG_ENDE']*SR); k=int(.08*SR); s[a-k:a]*=np.linspace(1,0,k)[:,None]; s[a:]=0
        if P.get('BEAT'): b=lade(P['BEAT'],P['START']+(a-k)/SR-P['BEAT_AB'],(N-a+k)/SR); b[:k]*=np.linspace(0,1,k)[:len(b),None]; s[a-k:a-k+len(b)]+=b[:N-a+k]
    if not P.get('SONG'):
        t=np.arange(int(.35*SR))/SR; kick=np.repeat((np.sin(2*np.pi*(48*t+9*(1-np.exp(-t/.03))))*np.exp(-t/.11))[:,None],2,1); hat=band(r.normal(0,1,(int(.06*SR),2)),6000,16000)*np.exp(-np.arange(int(.06*SR))/SR/.012)[:,None]
        for k in range(int(P['TESTTAKT_BIS']*2)): lege(s,hat,k*B/2,.25); (k%2==0) and lege(s,kick,k*B/2,.8)
    for a,z in zip(A,P['SZENEN']):
        t=a/F; e=z.get('rein')
        if e in('l','r','h','u'): n=int(.26*SR); q=np.arange(n)/n; y=band(r.normal(0,1,(n,2)),500,5200)*(np.where(q<.45,(q/.45)**2,((1-q)/.55)**1.6))[:,None]; p=.3 if e=='r' else -.3 if e=='l' else 0; lege(fx,y*[1-p,1+p],t-.11)
        elif e in('hell','schlag'): n=int(.3*SR); q=np.arange(n)/SR; lege(fx,(np.sin(2*np.pi*62*q)*np.exp(-q/.07))[:,None]*np.ones(2)*1.1,t); lege(fx,band(r.normal(0,1,(n,2)),1500,9000)*np.exp(-q/.02)[:,None],t,.6)
        for b in z.get('blitz',[]): n=int(.03*SR); lege(fx,band(r.normal(0,1,(n,2)),2500,9000)*np.exp(-np.arange(n)/SR/.005)[:,None],t+b/F,.6)
    [lege(fx,band(r.normal(0,1,(int(.025*SR),2)),2500,8000)*np.exp(-np.arange(int(.025*SR))/SR/.004)[:,None],t0,.28) for z in P['SZENEN'] if z.get('look') in('chat','player') for zz in z['woerter'] for t0,_ in zz]      # leises Tippen
    if P.get('EFFEKTE') is False: fx[:]=0      # nur der Song
    w=lambda x:np.sqrt((x**2).mean()+1e-12); fx*=w(s)/w(fx)*10**(-ab/20); m=s+fx; m*=P.get('PEGEL',.80)/max(np.abs(m).max(),1e-9); f=int(.4*SR); m[-f:]*=np.linspace(1,0,f)[:,None]
    print('Effekte %.1f dB unter Song'%(20*np.log10(w(s)/w(fx))) if fx.any() else 'nur Song, keine Effekte'); h=wave.open(ziel,'wb'); h.setnchannels(2); h.setsampwidth(2); h.setframerate(SR); h.writeframes((m*32767).astype('<i2').tobytes()); h.close()
    if P.get('LAUTER'):      # dB lauter, ein Begrenzer faengt die Spitzen ab (4-fach abgetastet, damit nichts kratzt)
        subprocess.run(['ffmpeg','-v','error','-y','-i',ziel,'-af',f"aresample={4*SR},volume={P['LAUTER']}dB,alimiter=limit={P.get('GRENZE',.82)}:attack=3:release=80:level=false:latency=true,aresample={SR}",'-c:a','pcm_s16le',ziel+'.l.wav'],check=True); __import__('os').replace(ziel+'.l.wav',ziel)
