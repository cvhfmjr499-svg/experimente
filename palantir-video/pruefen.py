"""Checks on the finished picture.   python3 pruefen.py VIDEO SOUND.wav CACHE_DIR SOURCE_DIR
1 cuts after the drop on the beat (song is louder there than just beside it), 2 every cut on its frame, 3 zoom inside a shot under 10 %, 4 camera moves in every grunge shot"""
import sys, subprocess as sp, hashlib, cv2, numpy as np
vid, snd, ZW, src = sys.argv[1:5]; sys_shift = sys.argv[5] if len(sys.argv) > 5 else 0;   # fifth value: counter test, picture shifted by so many frames
sys.argv = ["edit.py", src, snd, "x", ZW]; import edit as e; from plan import *
bad = 0; SR, h, n = 22050, 110, 1024
x = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", snd, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, "<f4"); S = np.log1p(300 * np.array([np.abs(np.fft.rfft(x[i:i + n] * np.hanning(n))) for i in range(0, len(x) - n, h)])); d = np.maximum(S[3:] - S[:-3], 0); fq = np.fft.rfftfreq(n, 1 / SR)
d = sum(d[:, (fq > a) & (fq < b)].mean(1) / d[int(9 * SR / h):int(22 * SR / h), (fq > a) & (fq < b)].mean() for a, b in ((30, 160), (160, 1500), (1500, 9000))) / 3; t = (np.arange(len(d)) + 1.5) * h / SR + n / 2 / SR; hit = lambda q: float(d[abs(t - q) < .035].max())
C = [q[0] for q in E if q[0] >= DROP]; m = lambda o: float(np.mean([hit(c + o) for c in C])); a, v, n2 = m(0), m(-.1), m(.1); krumm = [c for c in C if abs((c - DROP) / (P / 2) - round((c - DROP) / (P / 2))) > .01]
print("1 strength of the song on the cuts", round(a, 2), "0.1 s earlier", round(v, 2), "0.1 s later", round(n2, 2), "; cuts beside the beat or half beat:", krumm); bad += bool(krumm) or a < 1.15 * max(v, n2)
f = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", vid, "-vf", "scale=240:180,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, 180, 240).astype(np.float32)
f = np.roll(f, int(sys_shift), 0); W2 = []; K2 = []; weich = lambda y: cv2.GaussianBlur(y, (0, 0), 2)   # 2 px softer, so that fine dots do not count as an error
for q, k in zip(E[1:], e.BEG[1:]):   # the new shot is there on its frame, the old one before it
    i = e.BEG.index(k); A = np.load(e.lade(i), mmap_mode="r"); B = np.load(e.lade(i - 1), mmap_mode="r"); g = lambda M, j: cv2.resize(cv2.cvtColor(np.asarray(M[int(np.clip(j, 0, len(M) - 1))])[e.RY:-e.RY, e.RX:-e.RX], cv2.COLOR_BGR2GRAY), (240, 180), interpolation=cv2.INTER_AREA).astype(np.float32)
    nah = lambda j: np.corrcoef(f[j].ravel(), g(A, j - k + 6).ravel())[0, 1] - np.corrcoef(f[j].ravel(), g(B, j - e.BEG[i - 1] + 6).ravel())[0, 1]
    c = np.corrcoef(weich(f[e.fr(q[0]) + 1]).ravel(), weich(g(A, e.fr(q[0]) + 1 - k + 6)).ravel())[0, 1]
    if q[0] >= DROP and q[6] != "invert" and c < .85: K2.append((q[0], q[6], round(float(c), 2)))
    if not (nah(k + 4) > 0 and nah(k - 3) < 0): W2.append((q[0], round(nah(k + 4), 2), round(nah(k - 3), 2)))
print("2 new picture not yet clear on the beat:", K2); bad += len(K2) > 0
print("2 cut frames wrong:", W2, " end black from frame", e.F1, round(float(f[e.F1 - 1].mean())), round(float(f[e.F1].mean()))); bad += len(W2) > 0
# the satellite is left out of the zoom rule: the earth drifts by, the camera is fixed (its arm keeps its size, scale 0.999, measured with SIFT)
for i, q in enumerate(E):
    A = np.load(e.lade(i), mmap_mode="r")[6:6 + e.BEG[i + 1] - e.BEG[i]]; g = [cv2.cvtColor(cv2.resize(np.asarray(y), (480, 360), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for y in A]; s, mv = 1., []
    for u, v in zip(g, g[1:]):
        P = cv2.goodFeaturesToTrack(u, 300, .005, 6); r, st, _ = cv2.calcOpticalFlowPyrLK(u, v, P, None, winSize=(21, 21), maxLevel=3); o = st.ravel() == 1
        if o.sum() < 20: continue
        M, _ = cv2.estimateAffinePartial2D(P[o], r[o], ransacReprojThreshold=1.)
        if M is not None: s *= float(np.hypot(M[0, 0], M[1, 0])); w = np.array([[0, 0, 1], [480, 0, 1], [0, 360, 1], [480, 360, 1], [240, 180, 1]]) @ M.T - np.array([[0, 0], [480, 0], [0, 360], [480, 360], [240, 180]]); mv.append(np.hypot(*w.T).mean() / 480 * 2400)
    m = float(np.median(mv)) if mv else 0; bew = float(np.mean([cv2.absdiff(u, v).mean() for u, v in zip(g, g[1:])])); z = (s - 1) * 100; no = ("ZOOMS " if abs(z) > 10 and q[1:3] != ("def", 18.3) else "") + ("TOO STILL" if q[6] == "grunge" and m < 10 else ""); bad += bool(no); print(f"3/4 {q[0]:7} {q[1]:5s} {q[6]:9s} zoom {z:+6.1f} %  camera {m:5.1f} %/s  movement {bew:.1f} {no}")
print("PASSED" if not bad else "NOT passed")
