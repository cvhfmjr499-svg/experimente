#!/usr/bin/env python3
"""Baut das fertige Video:  python3 machen.py [lied.mp3]
Eigene Clips einfach als meine_clips/<Szene>.mp4 ablegen, z. B. meine_clips/D.mp4"""
import subprocess, sys, os, glob
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
lied = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else next(iter(sorted(glob.glob('lied.*'))), None)
bloecke = [(0,62),(62,95),(95,140),(140,187),(187,232),(232,277),(277,320),(320,368),(368,411),(411,464),(464,513),(513,551)]
def bau(b):
    r = subprocess.run([sys.executable, 'build.py', str(b[0]), str(b[1])], capture_output=True, text=True)
    print(f'Bilder {b[0]}-{b[1]-1} fertig', (r.stdout + r.stderr)[-1500:], flush=True); return r.returncode or 'FEHLER' in r.stdout
with ThreadPoolExecutor(max(1, min(3, (os.cpu_count() or 2) - 1))) as p:
    if any(p.map(bau, bloecke)): sys.exit('Abbruch: siehe Fehler oben')
ton = ['-i', lied, '-map', '0:v', '-map', '1:a', '-af', 'afade=t=out:st=27.35:d=0.15', '-c:a', 'aac', '-b:a', '256k'] if lied else []   # weich ausblenden, am Ende haengt sonst oft ein Knacks
subprocess.run(['ffmpeg','-v','error','-y','-framerate','20','-i','bilder/%04d.png',*ton,'-t','27.55','-c:v','libx264','-preset','medium','-tune','grain',
  '-b:v','13M','-maxrate','20M','-bufsize','30M','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','fertig.mp4'], check=True)
print('Fertig: fertig.mp4', '(mit Ton)' if lied else '(stumm - lied.mp3 in den Ordner legen fuer Ton)')
