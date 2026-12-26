"""New sound: DARK ENLIGHTENMENT (slowed), KASHMYR, from the user's screen recording (wav given as argument) -> hf/assets/music/dark.wav, aligned to video time.
Measured: 140 BPM, drop at 14.607 s after a short silence, the beat repeats after 16 beats (6.857 s). Drop lies on 13.75 s of the video (Kick logo)."""
import subprocess as sp, sys, numpy as np
SR, DROP, AT, LOOP, END = 44100, 14.607, 13.75, 16 * 60 / 140, 32.4
x = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, "<f4").reshape(-1, 2).copy()
n = lambda t: int(round(t * SR))
cut, f = DROP + 2 * LOOP, n(0.012)                      # 32 beats after the drop: jump back 16 beats, 12 ms crossfade
a, b = x[n(DROP - AT):n(cut) + f], x[n(cut - LOOP):]
k = np.linspace(0, 1, f)[:, None]
y = np.concatenate([a[:-f], a[-f:] * (1 - k) + b[:f] * k, b[f:]])[:n(END)]
assert len(y) == n(END), len(y) / SR
y[:n(AT - 0.02)] *= 10 ** (7 / 20)                      # the intro is about 10 dB quieter than the drop: lift it, or it vanishes under the voice
sp.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", "hf/assets/music/dark.wav"], input=y.astype("<f4").tobytes(), check=True)
