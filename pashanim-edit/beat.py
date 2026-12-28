"""Beat-Erkennung ohne librosa: python3 beat.py datei -> bpm, erster Schlag, Einsaetze"""
import numpy as np,subprocess,sys
SR=22050;H=220
def laden(p,ss=0,t=None):
    a=['ffmpeg','-nostdin','-v','error','-ss',str(ss),'-i',p]+(['-t',str(t)] if t else [])+['-vn','-ac','1','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(a,capture_output=True,check=True).stdout,np.float32)
def fluss(y,lo=0,hi=11000):
    n=1024;w=np.hanning(n);k=(len(y)-n)//H;S=np.stack([np.abs(np.fft.rfft(w*y[i*H:i*H+n])) for i in range(k)])
    f=np.fft.rfftfreq(n,1/SR);S=np.log1p(20*S[:,(f>=lo)&(f<=hi)]);o=np.r_[0,np.maximum(np.diff(S,axis=0),0).sum(1)]
    return np.maximum(o-np.convolve(o,np.ones(41)/41,'same'),0)
def zeit(i): return (np.asarray(i)*H+512)/SR
def einsaetze(o):
    s=o.std();return zeit([i for i in range(3,len(o)-3) if o[i]>1.0*s and o[i]==o[i-3:i+4].max()])
def raster(o,lo=75,hi=170):
    best=(-1,0,0);t=zeit(np.arange(len(o)))
    for bpm in np.arange(lo,hi,.1):
        z=(o*np.exp(-2j*np.pi*t*bpm/60)).sum();z2=(o*np.exp(-2j*np.pi*t*bpm/30)).sum()
        v=abs(z)+.5*abs(z2)
        if v>best[0]: best=(v,bpm,(np.angle(z)*-1/(2*np.pi))%1*60/bpm)
    return best[1],best[2]
if __name__=='__main__':
    o=fluss(laden(sys.argv[1]));b,p=raster(o);print(f'bpm {b:.1f} erster Schlag {p:.3f}s einsaetze {len(einsaetze(o))}')
