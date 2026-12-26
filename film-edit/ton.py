#!/usr/bin/env python3
"""Misst ein Lied und schlaegt Schnitte vor:  python3 ton.py lied.mp3 [sekunden] [bilder pro sekunde]
Braucht ffmpeg und numpy. Regeln und Messwerte dahinter: TON.md"""
import subprocess, sys
import numpy as np
SR = 44100; HOP = 441

def laden(pfad, dauer=None):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', pfad, *(['-t', str(dauer)] if dauer else []), '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32)

def spektrum(y):
    y = np.pad(y, 1024); n = (len(y) - 2048) // HOP + 1; w = np.hanning(2048)
    return np.concatenate([np.abs(np.fft.rfft(np.stack([y[i*HOP:i*HOP+2048] for i in range(a, min(n, a+2000))]) * w, axis=1))**2 for a in range(0, n, 2000)]).T

def schlaege(S, lo, hi, grenze, abstand):
    """Zeiten, an denen im Bereich lo-hi Hz ploetzlich Energie dazukommt, mit Staerke (+.02 = Messfenster ausgeglichen)"""
    f = np.arange(len(S)) * SR / 2048; ed = np.geomspace(lo, hi, 13)
    G = np.log1p(1e2 * np.array([S[(f >= a) & (f < max(b, a + 22))].sum(0) for a, b in zip(ed[:-1], ed[1:])]))
    x = np.zeros(S.shape[1]); x[1:-1] = np.maximum(0, G[:, 2:] - G[:, :-2]).sum(0); x -= np.convolve(x, np.ones(80) / 80, 'same'); x /= x.std() + 1e-9
    return [(i / 100 + .02, float(x[i])) for i in range(3, len(x) - 3) if x[i] > grenze and x[i] == x[max(0, i - abstand):i + abstand + 1].max()]

if __name__ == '__main__':
    y = laden(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None); fps = float(sys.argv[3]) if len(sys.argv) > 3 else 20
    S = spektrum(y); bass = schlaege(S, 30, 150, 2.2, 12); hell = schlaege(S, 2000, 14000, 2.2, 12)
    print(f'Laenge {len(y)/SR:.2f} s, Mittel {10*np.log10((y**2).mean()+1e-12):.1f} dB, Spitze {20*np.log10(abs(y).max()+1e-9):.1f} dB')
    print('\nSCHNITT-VORSCHLAEGE   (Bild = Frame, auf dem die neue Szene beginnt)')
    alle = sorted([(t, s, 'Bass') for t, s in bass] + [(t, s, 'hell') for t, s in hell]); g = []
    for t, s, a in alle:
        if g and t - g[-1][0] < .08: g[-1][1] = max(g[-1][1], s); g[-1][2] |= {a}
        else: g.append([t, s, {a}])
    for t, s, a in g:
        art = 'HARTER SCHLAG: Blitz + starkes Wackeln' if s > 5 and 'Bass' in a else 'Schlag: Schnitt + leichtes Wackeln' if 'Bass' in a else 'heller Schlag: One-Framer oder Wischer'
        print(f'{t:6.2f} s  Bild {int(t*fps + 1e-6):4d}  Staerke {s:4.1f}  {"+".join(sorted(a)):9s} {art}')
