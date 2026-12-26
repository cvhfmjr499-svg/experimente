"""Holt alle Clips und schneidet sie nach cl_/ (jedes Bild einzeln ansteuerbar). Braucht ffmpeg."""
import subprocess,os,urllib.request
C=[  # Name, Adresse, Start s, Dauer s, Filter
('FM', 'https://isorepublic.com/wp-content/uploads/2019/01/iso-republic-free-video-061.mp4', '0', '56', 'null'),
('ROC', 'https://stream.mux.com/ZRGOCLn2qy00SYVlfXo1ZN1Y3kmcfECd5Nvm5RftFH1E.m3u8', '0', '7', 'null'),
('LAV', 'https://stream.mux.com/tRI9vR00V74B1KHx9LgA4yybz00qNpUMSDdtI1z2yvDzg.m3u8', '6', '8', 'null'),
('DRO', 'https://isorepublic.com/wp-content/uploads/2019/01/iso-republic-free-video-056.mp4', '0', '14', 'crop=2430:2160:1100:0,scale=-2:1920'),
('UWS', 'https://isorepublic.com/wp-content/uploads/2019/11/iso-republic-underwater-rays.mp4', '3', '6', 'null'),
('SEG', 'https://stream.mux.com/2dTXNRH2fxDYJfdvmhabfoUJ2OoEdmPhmpes53Fr3q4.m3u8', '0', '8', 'null'),
('TIE', 'https://archive.org/download/freestockfootage4kwomanandmandrinkdancemariojrmatos/free%20stock%20footage%204k%20woman%20and%20man%20drink%20dance%20mariojrmatos.mp4', '19.0', '6', 'crop=ih:ih,scale=1920:-2'),
('STA', 'https://isorepublic.com/wp-content/uploads/2019/01/iso-republic-free-video-062.mp4', '0', '8', 'null'),
('CAR', 'https://isorepublic.com/wp-content/uploads/2019/01/iso-republic-free-video-046.mp4', '0', '18', 'null'),
('MAT', 'https://archive.org/download/MatchStrikeSlowMotionVertical/Vertical%20Match%20Strike%20H264.mp4', '0', '16', 'null'),
('WOO', 'https://isorepublic.com/wp-content/uploads/2019/02/iso-republic-free-video-125.mp4', '14', '12', 'null'),
('KAM', 'https://stream.mux.com/TO6Ch4hHuWBx0101iXpBa01A003n01PoU8SpJ01Bb2c01KEmBA.m3u8', '0', '8', 'null'),
('PAA', 'https://isorepublic.com/wp-content/uploads/2019/01/iso-republic-free-video-052.mp4', '0', '12', 'null'),
('GOL', 'https://archive.org/download/SunsetWavesClosseUp/SunsetWavesCloseUpH264.mp4', '0', '12', 'null'),
('MON', 'https://stream.mux.com/jReaNmQ0102QPn7xBzYteFsDY00BDee8TlXlU4MdL9P02Do.m3u8', '0', '12', 'null'),
('FLU', 'https://stream.mux.com/01LBsgVnJbXkue02QlkG2Dq917WkLf4ImUEGwd86tUmxI.m3u8', '0', '8', 'scale=-2:1440'),
('BRU', 'https://isorepublic.com/wp-content/uploads/2019/01/iso-republic-free-video-032.mp4', '0', '5', 'null'),
('RAU', 'https://archive.org/download/ThickSmokeinslowmotion/Thick%20Smoke%20H264.mp4', '0', '14', 'null'),
('WME', 'https://isorepublic.com/wp-content/uploads/2019/01/iso-republic-free-video-049.mp4', '6.2', '4', 'null'),
('RIN', 'https://archive.org/download/mariojrmatos4kfreestockfootageringsslowmo/mariojrmatos%204k%20free%20stock%20footage%20rings%20slow%20mo.mp4', '0', '7', 'scale=1920:-2'),
]
def beste(u):          # bei Streams die Fassung mit der hoechsten Aufloesung
    if not u.endswith('.m3u8'): return u
    t=urllib.request.urlopen(u,timeout=30).read().decode().split('\n')
    return max((int(l.split('RESOLUTION=')[1].split('x')[0]),t[k+1]) for k,l in enumerate(t) if 'RESOLUTION=' in l)[1]
os.makedirs('cl_',exist_ok=True)
for n,u,s,t,f in C:
    z=f'cl_/{n}.mp4'
    if not os.path.exists(z): print(n); subprocess.run(['ffmpeg','-v','error','-y','-ss',s,'-t',t,'-i',beste(u),'-an','-vf',f,'-fps_mode','passthrough','-c:v','libx264','-crf','12','-preset','veryfast','-g','1','-pix_fmt','yuv420p',z],check=True)
