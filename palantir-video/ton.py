"""Sound: song with a louder opening (the voice), quiet effects of ../cuba-video/klang on the few transitions, none on plain cuts and none on the words, each one levelled against the song in its own moment.   python3 ton.py SOUND.wav VIDEO.mp4 OUT.mp4"""
import json, os, re, subprocess as sp, sys, numpy as np
from scipy.signal import butter, sosfiltfilt
from plan import *
SND, VID, OUT = sys.argv[1:4]; KL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../cuba-video/klang"); SR, FPS = 44100, 24; L = int(LAENGE * SR); fr = lambda t: int(t * FPS + .5) / FPS; db = lambda g: 10 ** (g / 20)
lies = lambda f: np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", f, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout, "<f4").reshape(-1, 2).astype(float)
song = np.zeros((L, 2)); s = lies(SND)[:L]; song[:len(s)] = s; t = np.arange(L) / SR
song *= (db(6.5) * (t < 8.9) + (t >= 8.9) * np.interp(t, [8.9, 9.03], [db(6.5), 1]))[:, None] * np.interp(t, [0, .03, 24.1, LAENGE - .05], [0, 1, 1, 0])[:, None]
JINGLE = 23.55   # from about 23.62 s the upload holds the TikTok end jingle, not the song: cut before it, the last bass note rings out instead (its own partials, fitted to the last 0.16 s)
k = int(JINGLE * SR); m = int(.16 * SR); u = np.arange(-m, L - k) / SR
def klang(y):
    F = np.abs(np.fft.rfft(y[:, 0] * np.hanning(m), SR * 2)); f = np.arange(len(F)) / 2; F[(f < 25) | (f > 220)] = 0; fs = []
    for _ in range(4): q = f[int(F.argmax())]; fs.append(q); F[abs(f - q) < 18] = 0
    A = np.concatenate([g(2 * np.pi * q * u)[:, None] for q in fs for g in (np.sin, np.cos)], 1); c = np.linalg.lstsq(A[:m], y, rcond=None)[0]; return A @ c * np.exp(-np.maximum(u, 0) / .16)[:, None]
n = klang(song[k - m:k]); w = np.clip((u + .05) / .05, 0, 1)[:, None]; song[k - m:] = song[k - m:] * (1 - w) + n * w
def put(z, b, name, g, pan=0., pre=.015):   # loudest point of the effect exactly on the cut
    y = lies(f"{KL}/{name}.flac"); y = y / np.abs(y).max(); k = int(np.argmax(np.convolve(np.abs(y).max(1), np.ones(441) / 441, "same"))); v = min(int(pre * SR), k); y = y[k - v:].copy(); y[:v] *= np.linspace(0, 1, v)[:, None] ** 1.5
    a = max(0, int(b * SR) - v); n = min(len(y), L - a); z[a:a + n] += y[:n] * db(g) * [np.cos((pan * .6 + 1) * np.pi / 4) * 1.41, np.sin((pan * .6 + 1) * np.pi / 4) * 1.41]
def boom(z, b, g): n = int(.7 * SR); u = np.arange(n) / SR; a = int(b * SR); q = np.sin(2 * np.pi * np.cumsum(62 * (1 + 1.6 * np.exp(-u / .018))) / SR) * np.exp(-u / .2) * np.minimum(1, u / .002) * db(g); z[a:a + n] += q[:L - a, None]
KIT = {"ende": [("i_deep", 0, 0, .015), ("i_short", -1, 0, .015)], "grunge": [("i_deep", 0, 0, .015), ("i_short", -1, 0, .015), ("korn", 1, 0, .10)], "ruck": [("w_pass", 3, -.25, .15), ("i_deep", 0, 0, .015), ("i_short", -1, 0, .015)], "invert": [("w_cape", 6, .25, .12), ("korn", 0, -.2, .12), ("i_deep", 0, 0, .015), ("i_short", -2, 0, .015)],
       "flick": [("w_cape", 7, .4, .10), ("i_short", -2, 0, .015)], "blitz": [("s_cam", 8, .25, .17), ("i_deep", -1, 0, .015)]}
ho = butter(2, 150, "hp", fs=SR, output="sos"); hoer = lambda y, a, b: float(np.sqrt((sosfiltfilt(ho, y[max(0, int(a * SR)):int(b * SR)].mean(1)) ** 2).mean()) + 1e-9); fx = np.zeros((L, 2)); R = []
for q in [q for q in E if q[6]] + [(ENDE, "", 0, 0, 0, 0, "ende")]:
    b = fr(q[0]); k = "flick" if q[6][:5] == "flick" else q[6]; z = np.zeros((L, 2))
    for n, g, p, pre in KIT[k]: put(z, b, n, g, -p if q[6] == "flick180" else p, pre)
    if q[0] >= DROP and k != "flick": boom(z, b, -3)
    ziel = -12; g = ziel - 20 * np.log10(hoer(z, b - .1, b + .2) / hoer(song, b - .1, b + .2)); fx += z * db(g)
    R.append((q[0], k, round(20 * np.log10(hoer(z * db(g), b - .16, b - .02) / hoer(song, b - .16, b - .02)), 1)))
du = np.zeros(L)   # the song steps back a little around each cut, never on the hit itself
for q in E: 
    if q[6]: f = t * FPS; c = fr(q[0]) * FPS; du = np.minimum(du, np.interp(f, [c - 4, c - 3, c - .8, c - .3, c + 2, c + 3, c + 4, c + 5], [0, -2.5, -2.5, 0, 0, -1.5, -1.5, 0]))
mix = song * db(du)[:, None] + fx
def raus(y, name): sp.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", name], input=y.astype("<f4").tobytes(), check=True)
raus(mix * .5, OUT + ".mix.wav"); raus(fx * .5, OUT + ".fx.wav"); raus(song * .5, OUT + ".song.wav")
def laut(f): r = sp.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr; return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])
g = -11.5 - laut(OUT + ".mix.wav")[0]
sp.run(["ffmpeg", "-v", "error", "-y", "-i", VID, "-i", OUT + ".mix.wav", "-filter_complex", f"[1:a]volume={g}dB,aresample=176400,alimiter=limit=0.75:attack=2:release=40:level=disabled,aresample=44100[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", OUT], check=True)
print("finished: LUFS, peak", laut(OUT)); rms = lambda y, a, b: 20 * np.log10(hoer(y, a, b))
print("effects against song: opening", round(rms(fx, 0, 9) - rms(song, 0, 9), 1), "dB, after the drop", round(rms(fx, 9.1, 23) - rms(song, 9.1, 23), 1), "dB"); print("just before each cut:", R)
