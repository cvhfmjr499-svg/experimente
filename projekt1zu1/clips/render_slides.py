import cv2, numpy as np, json, glob, subprocess, sys
W,H,N=1024,576,844; BG=13.2; XF=6
sl=json.load(open('analysis/slides.json'))
names=['1_musk','2_huang','3_altman','4_karp','5_thiel','6_luckey','7_hassabis','8_zuckerberg']
imgs=[[cv2.imread(f,0).astype(np.float32) for f in sorted(glob.glob(f'clips/frames2/{n}_*.png'))] for n in names]
def alpha(s,f):
    a,b,ie,os_=s['first_visible'],s['last_visible'],s['fade_in_end'],s['fade_out_start']
    if f<a: return 0
    if f<=ie: return s['alpha_in'][f-a]
    if f<os_: return 1
    if f<=b: return s['alpha_out'][f-os_]
    return 0
def content(i,s,f):
    L=imgs[i]; a,b=s['first_visible'],s['last_visible']
    if len(L)==1: return L[0]
    bounds=[a+round((b-a+1)*k/len(L)) for k in range(1,len(L))]
    k=sum(f>=x for x in bounds); img=L[k]
    if k>0 and f<bounds[k-1]+XF:
        p=(f-bounds[k-1]+1)/(XF+1); p=p*p*(3-2*p); img=L[k-1]*(1-p)+img*p
    return img
out=sys.argv[1]
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','gray','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-r','30',out],stdin=subprocess.PIPE)
for f in range(N):
    fr=np.full((H,W),BG,np.float32)
    for i,s in enumerate(sl):
        if s['first_visible']<=f<=s['last_visible']:
            a=alpha(s,f); fr=content(i,s,f)*a+BG*(1-a)
    if f>=838:  # Original: letzte Ausblendung geht bis F843 auf reines Schwarz
        fr=fr*max(0,(843-f)/6)
    p.stdin.write(np.clip(fr+0.5,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
