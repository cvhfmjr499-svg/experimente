"""Measures the finished video: python3 pruefe_sync.py cuba_v1_music.mp4 [audio shift in s, for the counter test]
1. offset of the voice in the final mix against hf/voice_lola.mp3; 2. first frame with new letters against the word start."""
import importlib.util as u, subprocess as sp, sys, numpy as np
s = u.spec_from_file_location("b", "build.py"); b = u.module_from_spec(s); s.loader.exec_module(b)
v, shift = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0
snd = lambda f: np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", f, "-af", "aresample=async=1:first_pts=0,highpass=f=300,lowpass=f=3500", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, "<f4")
m, r = snd(v), snd("hf/voice_lola.mp3"); m = np.r_[np.zeros(int(shift * 16000)), m]; n = 2 ** 20
c = np.fft.irfft(np.fft.rfft(m, n) * np.conj(np.fft.rfft(r, n)), n); k = int(np.argmax(np.r_[c[-8000:], c[:8000]])) - 8000; off = k / 16000
f = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", v, "-vf", "scale=480:270,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, 270, 480).astype(np.float32)
bad = 0
for (w, t, _), (a, e) in zip(b.TITLES, b.spans(b.TITLES)):
    if not isinstance(w, int) or t == "@NONE" or a == 0: continue   # titles before the drop: against the voice
    i = round(a * 24); word = b.W[w] + off
    box = (slice(118, 152), slice(255, 465)) if any(m[1] == "person" and x <= a < y for m, (x, y) in zip(b.MEDIA, b.spans(b.MEDIA))) else (slice(203, 237) if t in ("JANUARY", "CAPTURED") else slice(30, 85) if t == "F-35" else slice(118, 152), slice(120, 360))
    d = [np.sort(np.abs(np.diff(f[j][box], axis=1)).ravel())[-400:].mean() for j in (i, i + 1, i + 2)]   # letter edges in the title area: soft, less soft, sharp
    if a == b.DROP:   # sharp at once
        d = [0, 0, d[0]]; i -= 2
    ch = np.abs(f[round(a * 24)][box] - f[round(a * 24) - 1][box]).mean(); diff = (i + 2) / 24 - word; ok = ch > 0.5 and d[2] > 1.2 * d[0] and -0.05 <= diff <= 0.02; bad += not ok
    print(f"{t:16s} sharp {(i + 2) / 24:.3f}  word {word:.3f}  {diff * 1000:+4.0f} ms  edges {d[0]:.0f} {d[1]:.0f} {d[2]:.0f}  change {ch:.1f}  {'ok' if ok else 'BAD'}")
J = []
for n in range(32):   # after the drop: the picture must jump on every beat (first frame at most half a frame off), except on the quiet beats 5 and 16 of every 16
    t = b.DROP + n * b.BEAT_P; i = round(t * 24); d = [np.abs(f[k] - f[k - 1]).mean() for k in range(i - 3, i + 4)]
    J.append(d[3]); jump = d[3] > 3 and d[3] == max(d)
    if jump != (n % 16 not in (4, 15)): bad += 1; print("beat", n + 1, "wrong:", [round(float(x), 1) for x in d])
print("jumps after the drop:", " ".join(f"{x:.0f}" for x in J))
print(f"voice offset {off * 1000:+.1f} ms, frames {len(f)},", "PASSED" if not bad else f"NOT passed ({bad})")
