import numpy as np, subprocess, json
sr=48000; N=4*sr; t=np.arange(N)/sr; rs=np.random.RandomState(4)
def lade(a0): 
    b=subprocess.run(['ffmpeg','-v','error','-ss',str(a0),'-t','4','-i','ref/ref.mp4','-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout; return np.frombuffer(b,np.float32).reshape(-1,2)[:N].copy()
START=8.08; m=lade(START); m=np.pad(m,((0,N-len(m)),(0,0)))
def band(x,lo,hi,fl=.35):
    F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/sr)+1e-9; F*=1/(1+(lo/f)**4)/(1+(f/hi)**4); y=np.fft.irfft(F,len(x)); return y/y.std()
n=lambda:rs.normal(0,1,N)
pj=json.load(open('work/pose_v.json')); fr=np.arange(-3,124)/30; J=np.array(pj['jet'])[:,:3]; C=np.array(pj['cam'])
d=np.linalg.norm(J-C[:,:3],axis=1); az=np.arctan2(J[:,0]-C[:,0],J[:,1]-C[:,1])+C[:,3]; pan=np.interp(t,fr,np.clip(az*3,-1,1)*.7)
# Jet: kommt schnell, Spitze beim Vorbeiflug (0.95 s), danach tiefes Grollen nach hinten
env=np.where(t<.95,np.exp(-((t-.95)/.34)**2),.30+.70*np.exp(-(t-.95)/.55)); env*=np.where(t>3.2,1-.35*(t-3.2)/.8,1)
mixf=np.clip((t-.6)/.7,0,1); jet=(1-mixf)*band(n(),500,3800)+mixf*(.85*band(n(),45,420)+.45*band(n(),300,1900)); jet*=env*(1+.12*band(n(),1,9))
# Auto: Motor (Sechszylinder) plus Reifen auf hartem Lehm
rpm=7300+260*np.sin(2*np.pi*.35*t)+35*band(n(),.5,5); ph=2*np.pi*np.cumsum(rpm/60*3)/sr; mot=sum(a*np.sin(k*ph+p) for k,a,p in ((.5,.55,.3),(1,1,0),(1.5,.5,1.1),(2,.55,.6),(3,.32,2),(4,.16,.9))); mot=np.tanh(mot*.9)*(1+.10*band(n(),20,160)); mot=band(mot,110,1800)
reif=band(n(),90,900)*(1+.25*band(n(),3,25))+.35*band(n(),1800,6000)*np.abs(band(n(),4,40))
fx=np.stack([jet*np.sqrt(.5-.5*pan),jet*np.sqrt(.5+.5*pan)],1)*1.5+(.42*mot+.50*reif)[:,None]*.75
rms=lambda x:np.sqrt((x**2).mean()); m*=10**(-15/20)/rms(m); fx*=rms(m)*10**(-17.5/20)/rms(fx)
# im lauten Moment nicht ueber die Musik
h=sr//20; 
for k in range(0,N-h+1,h):
    a,b=rms(m[k:k+h]),rms(fx[k:k+h])
o=m+fx; f=np.ones(N); q=int(.02*sr); f[:q]=np.linspace(0,1,q); q=int(.06*sr); f[-q:]=np.linspace(1,0,q); o*=f[:,None]; pk=np.abs(o).max(); g=min(1,.89/pk); o=np.tanh(o*1.0) if 0 else o*g
print('Spitze dB',round(20*np.log10(np.abs(o).max()),1),'Musik zu Effekten dB',round(20*np.log10(rms(m)/rms(fx)),1),'pro 0.5 s',[round(20*np.log10(rms(m[i:i+sr//2])/rms(fx[i:i+sr//2])),1) for i in range(0,N,sr//2)])
import wave; w=wave.open('vid/ton.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((o*32767).astype(np.int16).tobytes()); w.close()
