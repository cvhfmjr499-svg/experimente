"""Part after the drop in the user's "flow style": real Trump / Cuba footage, no text, no cars.   python3 edit.py CLIP_DIR -> clips/outro.mp4, sfx.wav, edit.json
Six techniques: slow shutter (blur along measured motion), flick (sauber.py), time remap (faster at the cut, slower in the middle, real speed overall),
one framers (1-2 frames of the same shot), small shakes, soft still glow. No zoom, no tilt, no glitch, no see-through layers, never the same transition twice in a row."""
import json, subprocess as sp, sys, cv2, numpy as np
from multiprocessing import Pool
from sauber import streifen, licht, dunkel, belichten
D = sys.argv[1]; P, DROP, FPS, SR = 60 / 140, 18.0, 24, 44100; W, H = 1920, 1080; RX, RY = 115, 65; CW, CH = W + 2 * RX, H + 2 * RY; PRE, POST = 6, 9
# beat after the drop, clip, first second, width of the cut-out, centre x, y, transition into the shot, glow
E = [(0, "968110", 76.6, .50, .55, .50, "licht", 0), (2, "mx18031", 2.0, 1., .5, .5, "wisch180", 0), (5, "995585", 22.0, 1., .5, .5, "flick90", 0), (6, "995585", 56.5, .95, .55, .5, "blitz", 0),
     (8, "1006234", 5.35, .50, .47, .50, "wisch0", 0), (10, "988279", 30.0, 1., .5, .5, "dunkel", 0), (12, "968110", 49.0, .86, .5, .52, "flick270", 0), (13, "991789", 212.0, .80, .60, .46, "licht", 0),
     (16, "988279", 107.0, 1., .5, .5, "dunkel", 1), (18, "969811", 48.7, .82, .40, .62, "wisch180", 0), (21, "988279", 55.9, .68, .38, .5, "licht", 0), (22, "988279", 83.0, .66, .36, .42, "flick0", .6),
     (23, "988279", 96.0, .88, .45, .53, "blitz", 1), (24, "1008295", .6, 1., .5, .5, "wisch90", 0), (26, "cnn", 14.9, .54, .478, .30, "licht", 0), (28, "mx18031", 6.5, .72, .36, .5, "flick180", 0),
     (29, "988279", 113.0, .88, .5, .5, "dunkel", 1), (30, "photo:night", 0, .74, .3, .5, "wisch270", .5), (32, None, 0, 0, 0, 0, "", 0)]
SHAKE = {0: .016, 6: .010, 13: .012, 16: .010, 21: .010, 26: .012}          # hard hits only, gone after 0.2 s
ONE = {1: "warm", 9: "grau", 14: "warm", 17: "warm", 25: "grau", 27: "warm"}   # one framers on beats inside a shot
fr = lambda b: int((DROP + b * P) * FPS + .5); F0, F1 = fr(0), fr(32); N = len(E) - 1; BEG = [fr(e[0]) for e in E]
def probe(c): a = sp.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", f"{D}/{c}.mp4"], capture_output=True, text=True).stdout.strip().split(","); u, v = a[2].split("/"); return int(a[0]), int(a[1]), int(u) / int(v)
def remap(n):   # seconds of source shown at each output frame, before and after the shot it runs on at real speed
    x = np.arange(n + 1); v = .72 + .75 * np.exp(-x[:-1] / 2.2) + .75 * np.exp(-(n - 1 - x[:-1]) / 2.2); v *= min(1, n / v.sum()) if v.sum() > n else 1; s = np.r_[0, np.cumsum(v)]
    return np.r_[np.arange(-PRE, 0), s[:-1], s[-1] + np.arange(POST)] / FPS
def grade(fs):   # one film look: deep but open shadows, creamy lights, less blue and turquoise, fine grain
    g = cv2.cvtColor(fs[len(fs) // 2], cv2.COLOR_BGR2GRAY); lo, hi = np.percentile(g, (2, 99)); lo = min(lo, 90); gain = min(2.6, 236 / max(hi - lo, 1)); x = np.arange(256, dtype=np.float32); v = np.clip((x - lo) * gain / 255, 0, 1)
    m = float(np.median(np.clip((g - lo) * gain / 255, 0, 1))); v = v ** np.clip(np.interp(m, (.08, .35, .75), (.82, .98, 1.3)), .8, 1.3); v = v + .5 * v * (1 - v) * (2 * v - 1); lut = np.clip(v * 255, 0, 255).astype(np.uint8); out = []; sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    for k, f in enumerate(fs):
        l = cv2.cvtColor(cv2.LUT(f, lut).astype(np.float32) / 255, cv2.COLOR_BGR2LAB); L, a, b = l[..., 0], l[..., 1], l[..., 2]
        b = np.where(b < 0, b * .78, b * 1.12) + 6.0 * sm(L, 20, 88) * np.clip(1 - b / 35, 0, 1); a = np.where(a < -5, -5 + (a + 5) * .7, a * 1.10)
        a = np.where((b < 6) & (a > 0), a * (.45 + .55 * sm(b, -14, 6)), a)   # blue stays blue, not purple
        n = cv2.GaussianBlur(np.random.default_rng(k).standard_normal((CH // 2, CW // 2)).astype(np.float32), (0, 0), .7); L = L + cv2.resize(n, (CW, CH)) * 1.5 * (1 - L / 130)
        out.append((np.clip(cv2.cvtColor(np.dstack([L, a, b]).astype(np.float32), cv2.COLOR_LAB2BGR), 0, 1) * 255).astype(np.uint8))
    return out
def glow(f, st):   # soft still light around lamps, taken from the picture itself
    h = cv2.resize(f, (CW // 6, CH // 6), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; l = h.max(2); h = h * np.clip((l - .68) / .27, 0, 1)[..., None]
    g = cv2.resize(.5 * cv2.GaussianBlur(h, (0, 0), 5) + .7 * cv2.GaussianBlur(h, (0, 0), 16), (CW, CH)) * np.float32([.55, .82, 1.]) * .55 * st; x = f.astype(np.float32) / 255; return ((1 - (1 - x) * (1 - np.clip(g, 0, 1))) * 255).astype(np.uint8)
def shot(i):   # all frames of a shot, with real picture around the frame (for the whips) and extra frames before and after
    b, c, t, w, cx, cy, _, gl = E[i]; T = remap(BEG[i + 1] - BEG[i]); out = []
    if c.startswith("photo:"):   # the only still: a clear pan along the skyline
        im = cv2.imread(f"assets/src/{c[6:]}.jpg"); h, B = im.shape[:2]; ch = h * .94; cw = ch * CW / CH; q = np.linspace(.12, .85, len(T))
        out = [cv2.warpAffine(im, np.float32([[CW / cw, 0, -(B - cw) * x * CW / cw], [0, CW / cw, -h * .03 * CW / cw]]), (CW, CH), flags=cv2.INTER_AREA) for x in q]
    else:
        sw, sh, sf = probe(c); cw = int(min(sw * w, sh * CW / CH)) // 2 * 2; ch = int(cw * CH / CW) // 2 * 2; x = int(np.clip(cx * sw - cw / 2, 0, sw - cw)); y = int(np.clip(cy * sh - ch / 2, 0, sh - ch)); n = int((T[-1] - T[0]) * sf) + 4
        raw = sp.run(["ffmpeg", "-v", "error", "-ss", str(t + T[0]), "-i", f"{D}/{c}.mp4", "-vf", f"crop={cw}:{ch}:{x}:{y},scale={CW}:{CH}:flags=lanczos", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        A = np.frombuffer(raw, np.uint8).reshape(-1, CH, CW, 3); assert len(A) == n, (c, len(A), n); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32); sg = [cv2.cvtColor(cv2.resize(q, (CW // 4, CH // 4), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for q in A]
        jump = max(float(cv2.absdiff(sg[k], sg[k + 1]).mean()) for k in range(n - 1)); print(f"beat {b:2d} {c:8s} largest step {jump:.1f}")
        for k, s in enumerate(T):
            q = (s - T[0]) * sf; a = min(int(q), n - 2); u = q - a; v = cv2.resize(cv2.GaussianBlur(dis.calc(sg[a], sg[a + 1], None), (0, 0), 3), (CW, CH)) * 4; m = float(np.percentile(np.hypot(v[..., 0], v[..., 1])[::8, ::8], 97))
            if m < .4 or c == "1006234": out.append(A[int(q + .5)]); continue   # the flying jet keeps its own blur, else its tail doubles
            L = min(1.4 * sf / FPS, CW * .05 / m); o = 0; K = 1 if m * L < 2 else 9   # slow shutter: open for longer than one frame
            for z in (np.linspace(-.5, .5, K) if K > 1 else [0.]): z = np.float32(z * L - u); o = o + cv2.remap(A[a], xx + v[..., 0] * z, yy + v[..., 1] * z, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
            out.append(np.clip(o / K, 0, 255).astype(np.uint8))
    out = grade(out); return [glow(f, gl) for f in out] if gl else out
def cut(f, l=0, r=0, o=0, u=0, dx=0, dy=0): x, y = RX + int(dx), RY + int(dy); return f[y - o:y + H + u, x - l:x + W + r].astype(np.float32) / 255
def frame(f):
    i = max(k for k in range(N) if BEG[k] <= f); d = f - BEG[i]; get = lambda k, g: SH[k][int(np.clip(g - BEG[k] + PRE, 0, len(SH[k]) - 1))]; dx = dy = 0
    for b, s in SHAKE.items():
        j = f - fr(b)
        if 0 <= j < 5: q = (1, -.5, .28, -.12, .05)[j] * s; dx, dy = (q * W, -q * .5 * W) if b % 4 else (-q * .4 * W, q * W * .55)
    for k in (i, i + 1):   # whips: old and new shot hang together like a film strip
        if k < N and k > 0 and E[k][6][:5] in ("wisch", "flick"):
            j = (f - BEG[k]) * 1.25; w = int(E[k][6][5:])
            if -4.9 <= j <= 6.2: a, n = get(k - 1, f), get(k, f); mx, my = RX, RY; side = {0: ("l", "r"), 180: ("r", "l"), 90: ("u", "o"), 270: ("o", "u")}[w]; m = mx if w in (0, 180) else my; return streifen(cut(a, **{side[0]: m}), cut(n, **{side[1]: m}), w, E[k][6][:5], j)
    k = i + 1
    if k < N and E[k][6] == "blitz" and BEG[k] - f in (3, 4): return belichten(cut(get(k, f)), 2.6)   # the next shot flashes for two frames, then the old one again
    x = cut(get(i, f), dx=dx, dy=dy); a = E[i][6]
    if a == "licht": x = licht(x, int(d * 1.25 + .5), .8)
    elif a == "dunkel": x = dunkel(x, int(d * 1.25 + 2.5))
    elif a == "blitz" and d < 5: x = belichten(x, (2.8, 2.1, 1.6, 1.3, 1.1)[d])
    if k < N and E[k][6] == "licht" and BEG[k] - f < 6: x = licht(x, -int((BEG[k] - f) * 1.25 + .5), .8)
    for b, art in ONE.items():
        if f - fr(b) in (0, 1): x = np.repeat(np.clip((x @ np.float32([.114, .587, .299]) - .45) * 1.25 + .47, 0, 1)[..., None], 3, 2) if art == "grau" else np.clip(belichten(x, (3.2, 1.8)[f - fr(b)]) * np.float32([.86, .96, 1.]), 0, 1)
    return x
def done(f): return (np.clip(frame(f), 0, 1) * 255 + .5).astype(np.uint8).tobytes()
if __name__ == "__main__":
    kinds = [e[6] for e in E[:-1]]; assert all(a[:5] != b[:5] for a, b in zip(kinds, kinds[1:])); cv2.setNumThreads(1)
    with Pool(4) as p: SH = p.map(shot, range(N), chunksize=1)
    e = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", "clips/outro.mp4"], stdin=sp.PIPE)
    with Pool(4) as p:
        for q in p.imap(done, range(F0, F1), chunksize=4): assert len(q) == W * H * 3; e.stdin.write(q)
    e.stdin.write(bytes(W * H * 3) * 4); e.stdin.close(); assert e.wait() == 0
    # effects: whoosh on whips (starts with the movement), impact on hard hits, rumble that swells and stops on the cut, camera click on the flash
    rng = np.random.default_rng(5); x = np.zeros(int(33.75 * SR))
    def noise(n, lo, hi): q = np.fft.rfft(rng.standard_normal(n)); fq = np.fft.rfftfreq(n, 1 / SR); q *= np.exp(-((np.log(np.maximum(fq, 1)) - np.log((lo * hi) ** .5)) / np.log((hi / lo) ** .5)) ** 2); y = np.fft.irfft(q, n); return y / np.abs(y).max()
    def put(t, y): a = int(t * SR); x[a:a + len(y)] += y
    for (b, *_, k, g) in E[:-1]:
        t = fr(b) / FPS
        if k[:5] in ("wisch", "flick"):
            L = .34 if k[0] == "w" else .22; n = int(L * SR); u = np.arange(n) / n; put(t - .09, noise(n, 450, 5200) * np.minimum(u / .3, 1) ** 1.5 * (1 - u) ** 1.6 * .95)
        elif k == "blitz":
            for z, s in ((-4 / 24, .7), (0, .45)): n = int(.05 * SR); u = np.arange(n) / SR; put(t + z, s * noise(n, 1800, 8500) * np.exp(-u * 95)); put(t + z + .045, .6 * s * noise(n, 1200, 6000) * np.exp(-u * 110))
        elif k == "dunkel":
            if b: n = int(.55 * SR); u = np.arange(n) / n; put(t - .55, noise(n, 32, 90) * u ** 2 * .7)
        if b in SHAKE or k == "licht": n = int(.5 * SR); u = np.arange(n) / SR; put(t, .9 * np.sin(2 * np.pi * (46 * u + 34 * (1 - np.exp(-u * 22)) / 22)) * np.exp(-u * 9) + .4 * noise(n, 900, 7000) * np.exp(-u * 14))
    for b in ONE: n = int(.04 * SR); put(fr(b) / FPS, .3 * noise(n, 2000, 9000) * np.exp(-np.arange(n) / SR * 100))
    sp.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_f32le", "sfx.wav"], input=(x * .5).astype("<f4").tobytes(), check=True)
    json.dump({"schnitte": [q[0] for q in E[:-1]], "frame0": F0}, open("edit.json", "w")); print(F1 - F0, "frames", N, "shots")
