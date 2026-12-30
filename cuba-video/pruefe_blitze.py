"""Light flashes per second (rule for photosensitive viewers: at most 3 in any second, on more than a quarter of the picture).   python3 pruefe_blitze.py VIDEO [first s]
A flash = a pair of opposite changes of relative brightness by 10 % or more with the darker side below 80 %, counted per field of a 16 x 12 grid."""
import subprocess as sp, sys, numpy as np
f = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vf", "scale=16:12:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, 192) / 255.
L = f ** 2.2; n = len(L); ch = np.zeros((n, 192))
for c in range(192):   # turning points with at least 10 % between them
    lo = hi = L[0, c]; r = 0
    for i in range(1, n):
        v = L[i, c]
        if r >= 0:
            hi = max(hi, v)
            if hi - v >= .10 and v < .8: ch[i, c] = 1; r = -1; lo = v
            elif r == 0 and v - lo >= .10 and lo < .8: ch[i, c] = 1; r = 1; hi = v
            lo = min(lo, v) if r == 0 else lo
        else:
            lo = min(lo, v)
            if v - lo >= .10 and lo < .8: ch[i, c] = 1; r = 1; hi = v
t0 = int(float(sys.argv[2]) * 24) if len(sys.argv) > 2 else 0; z = []
for i in range(t0, n - 23): p = ch[i:i + 24].sum(0) / 2; z.append((float(np.quantile(p, .75)), i))   # value reached on a quarter of the picture
m = max(z); off = "" ; hot = sorted({round(i / 24, 1) for q, i in z if q > 3})
print("flashes per second on a quarter of the picture:", m[0], "at", round(m[1] / 24, 2), "s"); print("too many in the second from:", hot); print("PASSED" if m[0] <= 3 else "NOT passed")
