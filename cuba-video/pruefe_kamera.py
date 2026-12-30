"""Does the camera (or what it follows) move in every shot that comes in with the grunge transition?   python3 pruefe_kamera.py [clips/outro.mp4]
Measured on the finished part after the drop, in % of the picture width per second; first shot (the one the user liked) = reference."""
import cv2, re, subprocess as sp, sys, numpy as np
f = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", sys.argv[1] if len(sys.argv) > 1 else "clips/outro.mp4", "-vf", "scale=480:360,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, 360, 480)
E = [(float(a), c, t, k) for a, c, t, k in re.findall(r'\(([\d.]+), "(\w+)", ([\d.]+), [^"()]*"(\w+)"', open("edit.py").read())]; fr = lambda b: int((9 + b * 60 / 140) * 24 + .5) - 216; bad = []
for (b, c, t, k), e in zip(E, [q[0] for q in E[1:]] + [21]):
    G = f[fr(b) + 2:max(fr(e) - 4, fr(b) + 5)]; v = []
    for x, y in zip(G, G[1:]):
        p = cv2.goodFeaturesToTrack(x, 300, .01, 5); q, s, _ = cv2.calcOpticalFlowPyrLK(x, y, p, None, winSize=(21, 21), maxLevel=3); o = s.ravel() == 1
        if o.sum() < 8: continue   # frame inside a transition
        M, _ = cv2.estimateAffinePartial2D(p[o], q[o], ransacReprojThreshold=1.5)
        w = np.array([[0, 0, 1], [480, 0, 1], [0, 360, 1], [480, 360, 1], [240, 180, 1]]) @ M.T - np.array([[0, 0], [480, 0], [0, 360], [480, 360], [240, 180]]); v.append(np.hypot(*w.T).mean() / 480 * 2400)   # mean of corners and centre: pan, zoom and roll together
    m = float(np.median(v)) if v else 0; ok = k != "grunge" or m >= 10; bad += [] if ok else [b]; print(f"beat {b:4} {c:8s}{t:>6s} {k:9s} camera {m:6.1f} {'' if ok else 'TOO STILL'}")
print("PASSED" if not bad else f"NOT passed: {bad}")
