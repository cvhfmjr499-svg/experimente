"""Do the cuts after the drop sit on hits that can really be heard?   python3 pruefe_schlaege.py [shift in beats, for the counter test]
Strength of the song (stem_music.wav would contain the dips, so the song itself is used; it starts 9 s in) at every cut, against all half beats."""
import json, subprocess as sp, sys, numpy as np
SR, h, n, P = 22050, 110, 1024, 60 / 140; sh = float(sys.argv[1]) if len(sys.argv) > 1 else 0
x = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", "hf/assets/music/dark.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, "<f4")
S = np.log1p(20 * np.array([np.abs(np.fft.rfft(x[i:i + n] * np.hanning(n))) for i in range(0, len(x) - n, h)])); d = np.maximum(S[4:] - S[:-4], 0).sum(1); d = d / np.convolve(d, np.ones(201) / 201, "same") - 1; t = (np.arange(len(d)) + 2) * h / SR + n / 2 / SR
hit = lambda b: float(np.mean([d[abs(t - 18 - (b % 16 + 16 * r) * P) < .04].max(initial=0) for r in (0, 1)]))
C = json.load(open("edit.json"))["schnitte"] + [21]; a = [hit(b + sh) for b in C]; o = [hit(k / 2) for k in range(32) if k / 2 not in [c % 16 for c in C]]
print("cuts", [(b, round(q, 1)) for b, q in zip(C, a)]); print("other half beats", round(float(np.mean(o)), 2), "cuts", round(float(np.mean(a)), 2)); weak = [b for b, q in zip(C, a) if q < .7]
print("PASSED" if not weak else f"NOT passed, weak: {weak}")
