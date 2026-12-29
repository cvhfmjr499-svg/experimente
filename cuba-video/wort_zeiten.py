"""Word starts of voice.wav -> zeiten.json: ElevenLabs word times moved through schnitt.json, PocketSphinx forced alignment, snapped to the audible start after a pause.
Args: 16 kHz s16le raw"""
import json, re, sys, numpy as np
from pocketsphinx import Decoder
W = open("script.txt").read().split()
EL = [float(t) for t in "0 .8 2.48 2.72 3.6 3.76 4.08 4.56 5.2 6.04 6.76 7.28 8 8.48 8.72 8.92 9.12 10.16 10.96 11.44 11.56 12 12.32 13.08 13.76 14.48 15.44 16.08 16.56 17.6 18.36 18.64 19.76 19.92 20.32 21.24 21.36 21.56 22 22.12 23.12 23.36 23.68 23.84 24.16 24.52 24.8 25.64 26.08 26.56 26.88 27.04 27.44 27.68 28.72 28.96 29.48 30.08 30.28 30.48 30.84 30.96 31.08 31.6 32.32 32.52 32.8 33.2 33.6 33.96 34.16 34.44".split()]
assert len(W) == len(EL), (len(W), len(EL))
SAY = {"2026.": "twenty twenty six", "U.S.": "u s", "Seventy-five": "seventy five", "28th.": "twenty eighth", "a.m.": "a m", "F-35s": "f thirty fives"}
mp = json.load(open("schnitt.json"))
def move(t):
    for s, e, p in mp:
        if t < e: return p + max(0, t - s)
    return p + t - s
say = [SAY.get(w, re.sub(r"[^a-z']", "", w.lower())).split() for w in W]
raw = open(sys.argv[1], "rb").read(); d = Decoder(lm=None, beam=1e-80, wbeam=1e-60, pbeam=1e-80, loglevel="FATAL")
for a, p in {"maduro": "M AH D UH R OW", "venezuela's": "V EH N AH Z W EY L AH Z", "fives": "F AY V Z"}.items():
    if d.lookup_word(a) is None: d.add_word(a, p, True)
miss = {x for s in say for x in s if d.lookup_word(x) is None}; assert not miss, miss
d.set_align_text(" ".join(sum(say, []))); d.start_utt(); d.process_raw(raw, full_utt=True); d.end_utt()
ps = [s.start_frame / 100 for s in d.seg() if s.word[0] not in "<["]; assert len(ps) == sum(map(len, say)), len(ps)
x = np.frombuffer(raw, "<i2").astype(np.float32) / 32768; lv = 20 * np.log10(np.sqrt((x[:len(x) // 80 * 80].reshape(-1, 80) ** 2).mean(1)) + 1e-6)
def onset(t):
    m = int(t / .005); c = [i for i in range(max(1, m - 24), min(len(lv), m + 24)) if lv[i] > -42 and (lv[max(0, i - 8):i] <= -42).all()]
    return min(c, key=lambda i: abs(i - m)) * .005 if c else None
READ = {0: 0.02, 3: 2.21, 5: 3.09, 34: 18.0, 57: 26.84, 58: 26.93, 64: 28.92, 65: 29.02, 71: 30.64}   # read off the spectrogram
out, k = [], 0
for i, (w, s, e) in enumerate(zip(W, say, EL)):
    o = onset(ps[k]); out.append(dict(wort=w, start=round(READ.get(i, o if o is not None else ps[k]), 3), elevenlabs=round(move(e / 1.1), 3), sphinx=ps[k], einsatz=o is not None)); k += len(s)
json.dump(dict(worte=out), open("zeiten.json", "w"), indent=1)
q = np.array([o["start"] - o["elevenlabs"] for o in out]); print("n", len(q), "median ms", round(np.median(q) * 1000), "max", round(abs(q).max() * 1000))
print("  ".join(f"{i}:{o['wort']} {o['start']:.3f}({1000 * (o['start'] - o['elevenlabs']):+.0f}){'*' if o['einsatz'] else ''}" for i, o in enumerate(out)))
