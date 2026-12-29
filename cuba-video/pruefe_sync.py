"""Measures the finished video: python3 pruefe_sync.py cuba_v1_music.mp4 [audio shift in s, for the counter test]
1. offset of the voice in the final mix against hf/voice_lola.mp3; 2. title words against their beats; 3. picture jumps against the beats, before and after the drop."""
import importlib.util as u, subprocess as sp, sys, numpy as np
s = u.spec_from_file_location("b", "build.py"); b = u.module_from_spec(s); s.loader.exec_module(b)
v, shift = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0
snd = lambda f: np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", f, "-af", "aresample=async=1:first_pts=0,highpass=f=300,lowpass=f=3500", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, "<f4")
m, r = snd(v), snd("hf/voice_lola.mp3"); m = np.r_[np.zeros(int(shift * 16000)), m]; n = 2 ** 20
c = np.fft.irfft(np.fft.rfft(m, n) * np.conj(np.fft.rfft(r, n)), n); k = int(np.argmax(np.r_[c[-8000:], c[:8000]])) - 8000; off = k / 16000
f = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", v, "-vf", "scale=360:270,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, 270, 360).astype(np.float32)
bad = 0
cut = lambda t: [np.abs(f[k] - f[k - 1]).mean() for k in range(round(t * 24) - 3, round(t * 24) + 4)]
K = [w for w in __import__("json").load(open("zeiten.json"))["worte"] if "beat" in w]
for w in K:   # stressed words, as heard in the finished mix, against their beat
    d = (w["start"] + off - w["beat"] * b.BEAT_P) * 1000; ok = abs(d) <= 42; bad += not ok
    print(f"{w['wort']:12s} beat {w['beat']:2d}  voice {d:+4.0f} ms  {'ok' if ok else 'BAD'}")
Z = __import__("json").load(open("zeiten.json"))
for w in Z["worte"]:   # white word: comes on the frame in which the word is heard, one frame early at most
    i = int(w["start"] * 24 + 1e-6); q = lambda k: (f[k][190:212, 60:300] > 215); c = [float((q(k) & ~q(k - 1) & q(i + 1)).mean()) for k in (i - 1, i, i + 1)] if i > 1 else [0, 1, 0]
    d = i / 24 - w["start"] - off; ok = c[1] > .004 and c[1] >= max(c) and -.06 <= d <= .02; bad += not ok
    if not ok: print(w["wort"], "BAD", round(d * 1000), [round(x, 3) for x in c])
KIND = {v[0]: v[-1] for v in __import__("intro_plan").V}
J = [(round(float(np.abs(f[k][:185] - f[k - 1][:185]).mean()), 1), k) for k in range(1, round(b.DROP * 24) - 2)]; dark = min(float(q.mean()) for q in f[1:round(b.DROP * 24)])   # opening without a cut and without black up to the drop; rows above the caption only (his own movement gives up to 7, the cuts of version 11 up to 97)
print("opening: biggest jump", max(J), "darkest picture", round(dark))
if not Z["schnitte"] and (max(J)[0] > 12 or dark < 15): bad += 1; print("opening does not run through")
for n in Z["schnitte"]:   # picture changes of the calm part, exactly on the frame of their beat; a whip peaks there or one frame beside it
    d = cut(n * b.BEAT_P); k = KIND[n]
    ok = d[3] > 3 and (d[3] == max(d) or (k[:5] in ("wisch", "flick") and max(d) == max(d[2:5]) and d[3] > .7 * max(d)))
    if not ok: bad += 1; print("calm beat", n, k, "wrong:", [round(float(x), 1) for x in d])
# after the drop: the finished video shows exactly the frames of edit.py (no shift), and there every cut starts on the frame of its beat
g = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", "clips/outro.mp4", "-vf", "scale=360:270,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, 270, 360).astype(np.float32)
E = __import__("json").load(open("edit.json")); F = E["frame0"]; m = {s: float(np.mean([np.abs(f[F + k] - g[k + s]).mean() for k in range(5, len(g) - 8, 3)])) for s in (-2, -1, 0, 1, 2)}
if F != round(b.DROP * 24) or min(m, key=m.get) != 0: bad += 1; print("edit shifted:", m)
for n in E["schnitte"]:
    i = round((b.DROP + n * b.BEAT_P) * 24); c = [float(np.abs(f[k] - f[k - 1]).mean()) for k in range(i - 1, i + 2)]; r = [np.corrcoef(f[i + 8].ravel(), f[k].ravel())[0, 1] for k in (i - 5, i + 5)]
    if c[1] < 5 or (c[1] < 25 and r[1] < r[0] + .2): bad += 1; print("cut beat", n, "wrong:", [round(x, 1) for x in c], [round(float(x), 2) for x in r])   # a big jump on this frame, or another scene after it
print("frame difference by shift:", {k: round(x, 1) for k, x in m.items()})
print(f"voice offset {off * 1000:+.1f} ms, frames {len(f)},", "PASSED" if not bad else f"NOT passed ({bad})")
