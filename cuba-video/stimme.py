"""Voice take 2 and the sound -> hf/voice_lola.mp3 and hf/assets/music/dark.wav, both aligned to video time.
Voice: 1.1x like the older videos, pauses in the calm part shortened, split at the silent spot before "F-thirty-fives"; that word starts exactly on the drop.
Sound (wav given as argument): 140 BPM, drop at 14.607 s -> 18.000 s of the video = beat 42. The calm part repeats after 16 beats, so 12 beats are played twice."""
import json, subprocess as sp, sys, numpy as np
SR, P, DROP, AT, SPLIT, FON = 44100, 60 / 140, 14.607, 18.0, 18.43, 18.445   # SPLIT/FON: read off the 10 ms level table
END, LONG = 33.75, 0.265
dec = lambda f, ch, *a: np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", f, *a, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, "<f4").reshape(-1, ch).copy()
n = lambda t: int(round(t * SR))
v = dec("take2_raw.mp3", 1, "-af", "rubberband=tempo=1.1")[:, 0]
h = SR // 200; lv = 20 * np.log10(np.sqrt((v[:len(v) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-6)
runs, i = [], 0
while i < len(lv):
    j = i
    while j < len(lv) and lv[j] < -40: j += 1
    if j > i and (j - i) / 200 > LONG and j / 200 < SPLIT: runs.append((i / 200, j / 200))
    i = max(j, i + 1)
keep, a = [], 0.0          # kept pieces of the calm part (source start, source end)
for s, e in runs:
    cut = (e - s) - LONG; m = s + LONG * 0.6; keep.append((a, m)); a = m + cut
keep.append((a, SPLIT))
out, pos, mp, f = np.zeros(n(END), "<f4"), 0.0, [], n(0.004)
for s, e in keep:
    c = v[n(s):n(e)].copy(); c[:f] *= np.linspace(0, 1, f); c[-f:] *= np.linspace(1, 0, f)
    out[n(pos):n(pos) + len(c)] += c; mp.append((s, e, pos)); pos += e - s
b0 = AT - (FON - SPLIT); c = v[n(SPLIT):]; out[n(b0):n(b0) + len(c)] += c[:len(out) - n(b0)]; mp.append((SPLIT, len(v) / SR, b0))
print(f"calm part ends {pos:.3f}, silence until {b0:.3f}, voice ends {b0 + len(v) / SR - SPLIT:.3f}; {len(runs)} pauses shortened")
json.dump(mp, open("schnitt.json", "w"))
def enc(y, ch, path, *a): sp.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", str(ch), "-i", "-", *a, path], input=y.astype("<f4").tobytes(), check=True)
enc(out, 1, "voice.wav", "-c:a", "pcm_f32le"); enc(out, 1, "hf/voice_lola.mp3", "-b:a", "192k")
x = dec(sys.argv[1], 2); g = n(0.02); k = np.linspace(0, 1, g)[:, None]
A = x[n(DROP - 26 * P):n(DROP - 14 * P) + g]; B = x[n(DROP - 30 * P):]
y = np.concatenate([A[:-g], A[-g:] * (1 - k) + B[:g] * k, B[g:]])[:n(END)]; y = np.pad(y, ((0, max(0, n(END) - len(y))), (0, 0)))
y[:n(AT - 0.03)] *= 10 ** (4 / 20)     # calm part is about 10 dB quieter than the drop: lifted a little, the drop still jumps
enc(y, 2, "hf/assets/music/dark.wav", "-c:a", "pcm_f32le")
r = lambda s, e: 20 * np.log10(np.sqrt((y[n(s):n(e)] ** 2).mean()) + 1e-6)
print("music level before/silence/after drop:", *(round(float(r(*q)), 1) for q in ((16, 17.5), (17.65, 17.95), (18.01, 18.4))), "| last 0.5 s with sound at", round(float(np.max(np.nonzero(np.abs(y).max(1) > .01)) / SR), 2))
