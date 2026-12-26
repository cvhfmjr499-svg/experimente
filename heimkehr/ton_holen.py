import json,subprocess,concurrent.futures as C
import os; os.makedirs('son',exist_ok=True); A=json.load(open('assets.json')); u=lambda s:[x[2] for x in A[[k for k in A if k.startswith(s)][0]] if x[1] in('large.mp4','orig.mp4','orig.MP4')][0]
b,a='KSC-20260401','KSC-20221116-MH-AJN'
J=dict(IGN=(b,112,16),PLU=(b,925,30),TOW=(b,314,14),HOR=(b,2250,30),PAD=(b,375,60),CRO=(b,1890,25),BOO=(a,868,12),NIT=(a,1088,24),CAM=(a,1186,24),SPL=('A2 chutes',0,26),PL2=('GOPR',672,30),CH2=('GP011',555,40),W=('KSC-20221211-MH-JBP',225,30))
def g(n):
    s,t,d=J[n]; r=subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',u(s),'-t',str(d),'-vn','-ar','48000','-ac','2',f'son/{n}.wav'],capture_output=True,text=True,timeout=100); v=subprocess.run(f'ffmpeg -hide_banner -i son/{n}.wav -af volumedetect -f null - 2>&1 | grep -E "mean_v|max_v" | sed "s/.*_volume//" | tr "\\n" " "',shell=True,capture_output=True,text=True).stdout; return n,v,r.stderr[-90:]
with C.ThreadPoolExecutor(6) as p:
    for r in p.map(g,J): print(*r)
