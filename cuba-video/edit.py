"""Part after the drop: a hard-cut edit of real Trump / Cuba footage, no text, natural speed.   python3 edit.py CLIP_DIR -> clips/outro.mp4, sfx.wav, edit.json
Cuts lie on the kicks of the sound; beats 4, 5 and 16 of every 16 (bass gone) hold the picture. Opaque transitions only, never the same twice in a row."""
import json, subprocess as sp, sys, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
D = sys.argv[1]; P, DROP, FPS, SR = 60 / 140, 18.0, 24, 44100; W, H = 1920, 1080
# beat after the drop, clip, start in s, crop width (share of the frame), centre x, centre y, how the shot comes in
E = [(0, "968110", 76.5, .46, .55, .50, "hit"), (2, "mx18031", 2.0, .96, .5, .5, "flash"), (5, "995585", 11.0, .86, .5, .55, "left"), (6, "995585", 1.0, .9, .5, .5, "hit"),
     (7, "1006234", 6.0, .44, .47, .50, "up"), (9, "mx4190", 1.0, .9, .52, .52, "flicker"), (10, "mx4189", 5.0, .94, .5, .5, "hit"), (12, "968110", 49.0, .8, .5, .52, "right"),
     (13, "968110", 84.0, .62, .56, .40, "flash"), (16, "988279", 107.0, .92, .5, .5, "flicker"), (18, "969811", 62.0, .9, .5, .5, "left"), (21, "988279", 56.0, .62, .36, .5, "hit"),
     (22, "988279", 83.0, .6, .34, .42, "up"), (23, "988279", 96.0, .8, .45, .55, "flash"), (24, "988279", 52.0, .85, .55, .5, "right"), (26, "cnn", 14.9, .50, .478, .29, "hit"),
     (28, "mx4191", 1.0, .92, .52, .52, "left"), (29, "988279", 113.0, .8, .5, .5, "flicker"), (30, "photo:night", 0, .74, .3, .5, "flash"), (32, None, 0, 0, 0, 0, "")]
fr = lambda b: int((DROP + b * P) * FPS + .5); F0, F1 = fr(0), fr(32)
def load(i):
    b, c, t, w, cx, cy, k = E[i]; n = fr(E[i + 1][0]) - fr(b) + 6; out = []
    if c.startswith("photo:"):   # the only still: a clear pan along the skyline
        im = cv2.imread(f"assets/src/{c[6:]}.jpg"); h, B = im.shape[:2]; ch = h * .92; cw = ch * 16 / 9
        for j in range(n):
            x = (B - cw) * (.10 + .72 * j / n); M = np.float32([[W / cw, 0, -x * W / cw], [0, W / cw, -h * .04 * W / cw]]); out.append(cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA))
        return out
    pr = sp.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f"{D}/{c}.mp4"], capture_output=True, text=True).stdout.strip().split(",")
    sw, sh = int(pr[0]), int(pr[1]); cw = int(sw * w) // 2 * 2; ch = int(cw * 9 / 16) // 2 * 2; x = int(np.clip(cx * sw - cw / 2, 0, sw - cw)); y = int(np.clip(cy * sh - ch / 2, 0, sh - ch))
    raw = sp.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", f"{D}/{c}.mp4", "-vf", f"fps=24,crop={cw}:{ch}:{x}:{y},scale={W}:{H}:flags=lanczos", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); assert len(a) >= n, (c, len(a), n); return [q for q in a]
def grade(fs):   # one look for all: black point down, whites clip, strong colour (reference: crushed and saturated)
    g = cv2.cvtColor(fs[len(fs) // 2], cv2.COLOR_BGR2GRAY); lo, hi = np.percentile(g, (3, 98)); lo = min(lo, 60); gain = min(2.0, 232 / max(hi - lo, 1)); x = np.arange(256, dtype=np.float32)
    v = np.clip((x - lo) * gain / 255, 0, 1.15); m = np.clip(np.interp(np.median(g), (20, 60, 150), (.80, 1.0, 1.22)), .8, 1.22); v = np.clip(v, 0, 1) ** m; v = v + .32 * v * (1 - v) * (2 * v - 1) * 2; lut = np.clip(v * 255, 0, 255).astype(np.uint8)
    out = []
    for f in fs:
        f = cv2.LUT(f, lut); q = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)[..., None].astype(np.float32); f = q + (f.astype(np.float32) - q) * 1.2; f[..., 0] += 6 * (1 - q[..., 0] / 255); f[..., 2] += 7 * q[..., 0] / 255; out.append(np.clip(f, 0, 255).astype(np.uint8))
    return out
with ThreadPoolExecutor(4) as ex: SH = list(ex.map(lambda i: grade(load(i)), range(len(E) - 1)))
def move(f, dx, dy, blur):
    if blur > 1:
        k = np.zeros((blur, blur), np.float32); (k.__setitem__((blur // 2, slice(None)), 1) if abs(dx) >= abs(dy) else k.__setitem__((slice(None), blur // 2), 1)); f = cv2.filter2D(f, -1, k / k.sum())
    z = 1.04; M = np.float32([[z, 0, W * (1 - z) / 2 + dx], [0, z, H * (1 - z) / 2 + dy]]); return cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)
DIRS = {"left": (-1, 0), "right": (1, 0), "up": (0, -1)}; GL = [.30, .15, .08, .04, .02, .01]; SK = [(.045, -.03), (-.03, .022), (.016, -.012), (-.008, .006), (.003, -.002)]
frames = []
for i in range(len(E) - 1):
    b, k = E[i][0], E[i][6]; n = fr(E[i + 1][0]) - fr(b); nk = E[i + 1][6]; s = SH[i]
    for j in range(n):
        f = s[j]; left = n - 1 - j
        q = [B for B in range(b + 1, E[i + 1][0]) if B % 16 not in (3, 4, 15)]; hit = next((j - (fr(B) - fr(b)) for B in q if 0 <= j - (fr(B) - fr(b)) < 5), None)
        if k in DIRS and j < 6: dx, dy = DIRS[k]; f = move(f, -dx * GL[j] * W, -dy * GL[j] * H * .7, (61, 25, 9, 1, 1, 1)[j])
        elif k == "hit" and j < 5: f = move(f, SK[j][0] * W, SK[j][1] * H, (15, 7, 1, 1, 1)[j])
        elif hit is not None: f = move(f, SK[hit][1] * W * .7, SK[hit][0] * H * .5, 1)   # beat inside a shot: small shake, bright first frame
        if k == "flash" and j < 7: f = np.clip(f.astype(np.float32) * (3.0, 2.4, 1.9, 1.55, 1.3, 1.15, 1.06)[j] + (40, 25, 12, 5, 0, 0, 0)[j], 0, 255).astype(np.uint8)
        if k == "hit" and j == 0: f = np.clip(f.astype(np.float32) * 1.7 + 15, 0, 255).astype(np.uint8)
        if hit == 0: f = np.clip(f.astype(np.float32) * 1.45, 0, 255).astype(np.uint8)
        if nk in DIRS and left < 3: dx, dy = DIRS[nk]; a = (.26, .12, .04)[left]; f = move(f, dx * a * W, dy * a * H * .7, (61, 31, 11)[left])
        if nk == "flicker" and left < 4: f = (f * (.0, .9, .12, 1.0)[left]).astype(np.uint8)
        frames.append(f)
frames += [np.zeros((H, W, 3), np.uint8)] * 4; assert len(frames) == F1 - F0 + 4
e = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", "clips/outro.mp4"], stdin=sp.PIPE)
for f in frames: e.stdin.write(f.tobytes())
e.stdin.close(); assert e.wait() == 0
# quiet effects under the transitions: whoosh for whips, low thump plus air for hits, short tick for flicker
rng = np.random.default_rng(5); x = np.zeros(int(33.75 * SR)); env = lambda n, a: np.sin(np.linspace(0, np.pi, n)) ** a
def noise(n, lo, hi): q = np.fft.rfft(rng.standard_normal(n)); fq = np.fft.rfftfreq(n, 1 / SR); q *= np.exp(-((np.log(np.maximum(fq, 1)) - np.log((lo * hi) ** .5)) / np.log((hi / lo) ** .5)) ** 2); y = np.fft.irfft(q, n); return y / np.abs(y).max()
for b, *_, k in E[:-1]:
    t = DROP + b * P
    if k in DIRS: n = int(.34 * SR); y = noise(n, 500, 5000) * env(n, 2) * .8; a = int((t - .2) * SR)
    elif k in ("hit", "flash"): n = int(.5 * SR); tt = np.arange(n) / SR; y = np.sin(2 * np.pi * (46 * tt + 34 * (1 - np.exp(-tt * 22)) / 22)) * np.exp(-tt * 9) + .55 * noise(n, 900, 7000) * np.exp(-tt * 13); a = int(t * SR)
    else: n = int(.12 * SR); y = .6 * noise(n, 1800, 9000) * np.exp(-np.arange(n) / SR * 40); a = int((t - .125) * SR)
    x[a:a + n] += y
sp.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_f32le", "sfx.wav"], input=(x * .5).astype("<f4").tobytes(), check=True)
json.dump({"schnitte": [q[0] for q in E[:-1]], "frame0": F0}, open("edit.json", "w")); print(len(frames), "frames", len(E) - 1, "shots")
