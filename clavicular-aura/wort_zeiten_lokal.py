"""Word start times for hf/voice_lola.mp3 -> zeiten.json (the only source for title times in build.py).
Two independent measurements (ElevenLabs word times / 1.1, PocketSphinx forced alignment), then snapped to the audible word start where a pause lies before it.
Args: raw 16 kHz float32 voice, PocketSphinx output"""
import json, re, sys, numpy as np
x = np.fromfile(sys.argv[1], "<f4"); ps = [(float(a), b) for a, b in re.findall(r"(\d+\.\d+):(\S+)", open(sys.argv[2]).read())]
el = "0 .56 .76 1.92 2.16 2.48 2.76 2.88 3.76 3.96 4.08 5.12 5.36 5.84 7.2 7.36 8 8.36 8.56 8.72 9.04 9.28 9.6 10.08 10.56 10.8 11.6 11.84 12.16 13.04 13.28 13.68 14.08 15.2 15.44 15.68 16 16.32 16.88 17.2 17.68 18.16 18.56 18.64 18.88 19.36 19.76 20.2 20.96 21.44 21.68 21.92 22.16 22.56 23.2 23.36 23.44 23.96 24.04 24.16 24.32 24.56 25.68 26 26.48 26.8 27.84 28.64 29.12 30.08 30.4 31.28 31.6 32.56 33.2".split()
words = open("script.txt").read().split(); assert len(words) == len(el)
lv = 20 * np.log10(np.sqrt((x[:len(x) // 80 * 80].reshape(-1, 80) ** 2).mean(1)) + 1e-6); lo, hi = np.percentile(lv, [5, 95]); gr = max(lo + .25 * (hi - lo), hi - 40)
def onset(t):
    m = int(t / .005); a = max(1, m - 24); b = min(len(lv), m + 24)
    c = [i for i in range(a, b) if lv[i] > gr and (lv[max(0, i - 8):i] <= gr).all()]   # at least 40 ms of silence before
    return min(c, key=lambda i: abs(i - m)) * .005 if c else None
READ = {35: 14.275, 50: 19.64, 52: 20.10, 64: 23.985}   # read off the spectrogram (stop bursts, nasal and fricative starts)
out, k = [], 0
for w, e in zip(words, el):
    e = float(e) / 1.1; p = ps[k][0]; k += 3 if w.startswith("2026") else 1; o = onset(p)
    out.append(dict(wort=w, start=round(READ.get(len(out), o if o is not None else p), 3), elevenlabs=round(e, 3), sphinx=p, einsatz=o is not None))
assert k == len(ps)
json.dump(dict(worte=out), open("zeiten.json", "w"), indent=1)
d = np.array([o["start"] - o["elevenlabs"] for o in out]); print("n", len(d), "median", round(np.median(d) * 1000), "ms, max", round(abs(d).max() * 1000), "ms; snapped", sum(o["einsatz"] for o in out))
for i, o in enumerate(out): print(f"{i}:{o['wort']} {o['start']:.3f} ({1000 * (o['start'] - o['elevenlabs']):+.0f}){'*' if o['einsatz'] else ''}", end="  ")
