import subprocess,numpy as np
from scipy.signal import butter,sosfilt
import sys; sys.path.insert(0,'.'); from plan import P,fr
v=np.frombuffer(subprocess.run('ffmpeg -v error -i ../fertig.mp4 -vf scale=96:64 -pix_fmt gray -f rawvideo -'.split(),capture_output=True).stdout,np.uint8).reshape(-1,64,96).astype(float); d=np.abs(np.diff(v,axis=0)).mean((1,2)); print(len(v),'Bildwechsel an den Schnitten:',[round(d[fr(p[0])-1]) for p in P[1:]],'sonst Median %.1f'%np.median(d))
a=np.frombuffer(subprocess.run('ffmpeg -v error -i ../fertig.mp4 -ac 1 -ar 48000 -f f32le -'.split(),capture_output=True).stdout,np.float32); h=sosfilt(butter(4,7000,'high',fs=48000,output='sos'),a); e=np.sqrt(np.convolve(h**2,np.ones(240)/240,'same'))[::48]; o=np.maximum(0,np.diff(e,prepend=e[0])); o=np.convolve(o,np.ones(8),'same')
r=[]
for p in P[1:]:
    t=int(fr(p[0])/30*1000); w=o[t-90:t+90]; r.append(int(np.argmax(w))-90)
print('Schlag minus Schnitt in ms:',r,'Median',np.median(r))
