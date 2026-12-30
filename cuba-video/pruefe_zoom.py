"""Does a shot zoom in or out by itself (the user does not want that)?   python3 pruefe_zoom.py CACHE_DIR
Measured on the finished shots before the transitions, as change of the picture scale over the whole shot in %; more than 10 % = NOT passed."""
import cv2, hashlib, os, re, sys, numpy as np
Z = sys.argv[1]; src = open("edit.py").read(); G = {}
i0 = src.index("E = ["); exec(src[i0:src.index("SHAKE")], G); G["LIFT"] = eval(re.search(r"^LIFT = (\{[^}]*\})", src, re.M).group(1)); E = G["E"]; fr = lambda b: int((9 + b * 60 / 140) * 24 + .5); bad = []
for e, q in zip(E, E[1:]):
    n = fr(q[0]) - fr(e[0]); p = f"{Z}/" + hashlib.md5(repr((e[:6], e[7], n, G["LIFT"].get(e[0], 0))).encode()).hexdigest() + ".npy"; A = np.load(p, mmap_mode="r")[6:6 + n]
    g = [cv2.cvtColor(cv2.resize(np.asarray(f), (480, 360), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for f in A]; s = 1.
    for x, y in zip(g, g[1:]):
        P = cv2.goodFeaturesToTrack(x, 400, .005, 6); q2, st, _ = cv2.calcOpticalFlowPyrLK(x, y, P, None, winSize=(21, 21), maxLevel=3); o = st.ravel() == 1
        if o.sum() < 20: continue
        M, _ = cv2.estimateAffinePartial2D(P[o], q2[o], ransacReprojThreshold=1.)
        if M is not None: s *= float(np.hypot(M[0, 0], M[1, 0]))
    z = (s - 1) * 100; bad += [e[0]] if abs(z) > 10 else []; print(f"beat {e[0]:4} {e[1]:8s}{e[2]:7.1f} zoom {z:+6.1f} % {'ZOOMS' if abs(z) > 10 else ''}")
print("PASSED" if not bad else f"NOT passed: {bad}")
