import numpy as np,re,subprocess
from scipy.signal import butter,sosfilt
s=open('ton.py').read(); from plan import fr
K=lambda k,d=0:fr(k)+d; C=Dis=D=0; B=eval(re.search(r'^B=(.*)$',s,re.M).group(1)); W=eval(re.search(r'^W=(.*)$',s,re.M).group(1))
def onsets(x):
    o=0
    for lo,hi in((35,130),(200,1500),(1500,5000),(7000,16000)):
        h=sosfilt(butter(4,(lo,hi),'band',fs=48000,output='sos'),x); e=np.sqrt(np.convolve(h**2,np.ones(480)/480,'same'))[::48]; l=20*np.log10(e/e.max()+3e-2); u=np.maximum(0,l-np.roll(l,20)); u[:20]=0; o=o+u
    return o
fx=np.load('fx.npy').mean(1); m=np.frombuffer(subprocess.run('ffmpeg -v error -i ../fertig.mp4 -ac 1 -ar 48000 -f f32le -'.split(),capture_output=True).stdout,np.float32).astype(float); om=onsets(m)
e=np.sqrt(np.convolve(fx**2,np.ones(240)/240,'same'))[::48]; r=[]
for f in sorted({round(b[0]) for b in B}|{w[0] for w in W if w[1]!='r_dark'}):
    t=int(f/30*1000); a=max(0,t-250); w=e[a:t+150]; k=int(np.argmax(w)); on=k
    while on>0 and w[on]>.3*w[k]: on-=1
    q=om[max(0,t-60):t+60]; r.append((f,a+on-t,int(np.argmax(q))-min(60,t)))
print('Bild, Effekt beginnt ms, Schlag im fertigen Ton ms'); print(r)
