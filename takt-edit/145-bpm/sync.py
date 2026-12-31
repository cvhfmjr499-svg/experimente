# Wann steht das neue Bild klar da? Aehnlichkeit jedes Bildes zur neuen Szene (Bild Schlag+6), verglichen mit dem gemessenen Schlag im fertigen Ton
import subprocess as sp,numpy as np,sys; sys.path.insert(0,'.'); from plan import *; import cv2
V=sys.argv[1]; x=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',V,'-vf','scale=108:72,format=gray','-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,72,108).astype(np.float32)
a=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',V,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32); n=len(a)//96; e=20*np.log10(np.sqrt((a[:n*96].reshape(n,96)**2).mean(1))+1e-4)
cc=lambda p,q:float(np.corrcoef(p.ravel(),q.ravel())[0,1]); B=[fr(q[0]) for q in Q]
for k in range(1,K_):
    b=B[k]; neu=x[b+3]; s=[cc(x[f],neu) for f in range(b-7,b+4)]; klar=next(f for f in range(b-7,b+4) if all(v>.55 for v in s[f-b+7:])); z=Q[k][0]-T0; i=int(z*500); w=e[i-20:i+25]; d=np.array([w[j+4:j+8].mean()-w[j-4:j].mean() for j in range(4,37)]); on=(i-20+4+int(np.argmax(d)))/500
    print('%6.2f Ton-Schlag %+4.0f ms  Bild klar %+4.0f ms'%(Q[k][0],(on-z)*1000,(klar/30-z)*1000))
