"""Holt alle Clips von images.nasa.gov nach cl/:  python3 clips_holen.py"""
import json,subprocess,sys,os,concurrent.futures as C
A=json.load(open('assets.json')); os.makedirs('cl',exist_ok=True); os.makedirs('fr',exist_ok=True); k=lambda s:[x for x in A if x.startswith(s)][0]
b2,a1,wo,go,gp='KSC-20260401','KSC-20221116-MH-AJN','art001m12034','GOPR','GP011'
S=dict(PAD=(b2,386,3),IGN=(b2,117,8),BOO=(a1,873.5,4),PLU=(b2,931,9),CAM=(a1,1186,14),CRO=(b2,1896,13),ROC=(b2,488,11),HOR=(b2,2256,12),SEP=(a1,444,12),TOW=(b2,317,8),NIT=(a1,1090,10),
 OZ=('jsc2022m000172',2270,14),SUN=('jsc2023m000111',2985,14),AST=('jsc2026m000932',189,8),HEL=('jsc2026m000932',7,8),AUR=('jsc2023m000111',505,14),CIT=('jsc2023m000111',2520,12),CUP=('jsc2023m000111',1850,12),MOO=('ART-SAW1',118,22),SOL=('GSFC_2016',23,14),MOD=('_art002m1201',0,5.3),
 HZ=(wo,236,16),PL1=(wo,276,16),PL2=(go,672,22),CH1=(wo,1268,14),CH2=(gp,636,14),SPL=('A2 chutes',5.5,9),BUB=(wo,1462,8),AU1=('jsc2023m000111',0,12),AU2=('jsc2023m000111',514,14),AU3=('jsc2022m000172',2922,10),EYE=('jsc2024m000081',145.5,6))
def g(n):
    i,t,d=S[n]; o=A[k(i)]; u=[x[2] for x in o if x[1]=='large.mp4'] or [x[2] for x in o if x[1].startswith('orig')]; p=f'cl/{n}.mp4'
    r=subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',u[0],'-t',str(d),'-an','-vf','scale=1920:-2','-c:v','libx264','-preset','veryfast','-crf','13','-g','15','-pix_fmt','yuv420p',p],capture_output=True,text=True,timeout=110)
    q=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height,avg_frame_rate,nb_frames','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip(); return n,q,r.stderr[-200:]
with C.ThreadPoolExecutor(5) as p:
    for r in p.map(g,sys.argv[1:] or [n for n in S if not os.path.exists(f'cl/{n}.mp4')]): print(*r,flush=True)
    u=[x[2] for x in A[k('KSC-20221211-MH-JBP')] if x[1]=='orig.mp4'][0]      # Landung aus der 6K-Aufnahme
    for t in(236,243):
        if not os.path.exists(f'cl/W{t}.mp4'): subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',u,'-t','2.5','-an','-vf','crop=iw*0.28:ih,scale=1440:-2','-c:v','libx264','-preset','ultrafast','-crf','13','-pix_fmt','yuv420p',f'cl/W{t}.mp4'])
