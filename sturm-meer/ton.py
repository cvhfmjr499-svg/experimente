"""Sturmgeräusch aus Rauschen: Wind, Grollen, Brandung. python3 ton.py aus.wav"""
import sys, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
R = 48000; N = R*10; t = np.arange(N)/R; g = np.random.default_rng(3)
def bp(x, a, b): return sosfilt(butter(2, [a, b], "band", fs=R, output="sos"), x)
def ch(k):
    n = lambda: g.standard_normal(N+R)
    cut = lambda x: x[R:]
    grollen = cut(bp(n(), 28, 130))*(.8+.2*np.sin(t*1.1))*2.2
    wind = sum(cut(bp(n(), f, f*1.22))*np.clip(.45+.55*np.sin(t*w+p+k*.5), 0, 1)**1.6*v for f, w, p, v in ((320, 1.05, 0, 1.3), (520, .83, 2, 1.), (810, 1.37, 4, .55)))
    wasser = cut(bp(n(), 300, 3200))*(.12+.10*np.sin(t*1.7+k)**2+.16*np.sin(t*.95+1)**4)
    bruch = cut(bp(n(), 180, 6000))*np.clip((t-3)/6, 0, 1)**1.8*.55
    return grollen+wind+wasser+bruch
L, Q = ch(0), ch(1); x = np.stack([.8*L+.2*Q, .8*Q+.2*L], 1)
x *= (np.clip(t/.25, 0, 1)*np.clip((10-t)/.5, 0, 1))[:, None]
x = np.tanh(x/np.sqrt((x**2).mean())*.17)*.9
print("Spitze", abs(x).max()); wavfile.write(sys.argv[1], R, (x*32767).astype(np.int16))
