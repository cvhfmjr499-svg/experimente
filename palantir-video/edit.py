"""Palantir edit, 4:3, 24 fps, no zoom, no see-through layers, no burning out to white.   python3 edit.py SOURCE_DIR SOUND.wav OUT.mp4 CACHE_DIR [ton]
Opening: one shot per spoken phrase, the Palantir sign and in front of it the spoken words as robot writing in the middle. After the drop: every cut on a hit measured in the sound. Transitions and sounds are the ones of ../cuba-video."""
import glob, hashlib, os, subprocess as sp, sys, cv2, numpy as np
from multiprocessing import Pool
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../cuba-video"); sys.path.insert(1, K)
from PIL import Image, ImageDraw, ImageFont
from sauber import streifen, belichten
from grunge import grunge
import uebergaenge as ue
from plan import *
SRC, SND, OUT, ZW = sys.argv[1:5]; FPS, SR, W, H = 24, 44100, 1440, 1080; RX, RY = 86, 65; CW, CH = W + 2 * RX, H + 2 * RY; PRE, POST = 6, 9
fr = lambda t: int(t * FPS + .5); N = len(E); BEG = [fr(e[0]) - VOR.get(e[6].rstrip('0189'), 0) for e in E] + [fr(ENDE)]; F1, FE = fr(ENDE), fr(LAENGE); GR = [fr(e[0]) for e in E if e[6] == "grunge"] + [F1]
pfad = lambda c: glob.glob(f"{SRC}/{Q[c]}*")[0]
def probe(c): a = sp.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", pfad(c)], capture_output=True, text=True).stdout.strip().strip(",").split(","); u, v = a[2].split("/"); return int(a[0]), int(a[1]), int(u) / int(v)
def remap(n, sp_):   # time remap: a little faster at both cuts, calm in between
    x = np.arange(n + 1); v = .8 + .7 * np.exp(-x[:-1] / 2.2) + .7 * np.exp(-(n - 1 - x[:-1]) / 2.2); v *= min(1, n / v.sum()); s = np.r_[0, np.cumsum(v)]; return np.r_[np.arange(-PRE, 0), s[:-1], s[-1] + np.arange(POST)] / FPS * sp_
def grade(fs, lift):   # clean look: full contrast, open shadows, natural skin, hardly any grain
    g = cv2.cvtColor(fs[len(fs) // 2], cv2.COLOR_BGR2GRAY); lo, hi = np.percentile(g, (1, 99.5)); lo = min(lo, 60); gain = min(2.0, 242 / max(hi - lo, 1)); x = np.arange(256, dtype=np.float32); v = np.clip((x - lo) * gain / 255, 0, 1)
    m = float(np.median(np.clip((g - lo) * gain / 255, 0, 1))); v = v ** np.clip(np.interp(m, (.08, .35, .75), (.85, 1., 1.25)), .8, 1.3); v = v + .35 * v * (1 - v) * (2 * v - 1); v = v + lift * v * (1 - v) ** 3 * 2.2; lut = np.clip(v * 255, 0, 255).astype(np.uint8); out = []
    for k, f in enumerate(fs):
        y = cv2.LUT(f, lut).astype(np.float32); y = y + .45 * (y - cv2.GaussianBlur(y, (0, 0), 1.6)); l = (y @ np.float32([.114, .587, .299]))[..., None]; y = l + (y - l) * .97
        n = cv2.GaussianBlur(np.random.default_rng(k).standard_normal((CH // 2, CW // 2)).astype(np.float32), (0, 0), .7); out.append(np.clip(y + cv2.resize(n, (CW, CH))[..., None] * 1.6, 0, 255).astype(np.uint8))
    return out
def glow(f, st):
    h = cv2.resize(f, (CW // 6, CH // 6), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; l = h.max(2); h = h * np.clip((l - .72) / .25, 0, 1)[..., None]; k = h * np.clip((l - .90) / .10, 0, 1)[..., None]; k = cv2.GaussianBlur(cv2.blur(cv2.blur(k, (111, 1)), (61, 1)), (0, 0), sigmaX=1, sigmaY=1.1)
    g = cv2.resize(.4 * cv2.GaussianBlur(h, (0, 0), 5) + .4 * cv2.GaussianBlur(h, (0, 0), 16) + 2.6 * k, (CW, CH)) * .5 * st; x = f.astype(np.float32) / 255; return ((1 - (1 - x) * (1 - np.clip(g, 0, 1))) * 255).astype(np.uint8)
def shot(i):
    b, c, t, w, cx, cy, tr, gl, spd = E[i]; T = remap(BEG[i + 1] - BEG[i], spd); out = []; sw, sh, sf = probe(c); cw = int(min(sw * w * .75, sh * CW / CH)) // 2 * 2; ch = int(cw * CH / CW) // 2 * 2; x = int(np.clip(cx * sw - cw / 2, 0, sw - cw)); y = int(np.clip(cy * sh - ch / 2, 0, sh - ch)); n = int((T[-1] - T[0]) * sf) + 4
    raw = sp.run(["ffmpeg", "-v", "error", "-ss", f"{t + T[0]:.3f}", "-i", pfad(c), "-vf", ("delogo=x=1:y=153:w=1917:h=8," if c == "def" else "") + f"crop={cw}:{ch}:{x}:{y},hqdn3d=1.5:1:3:3,scale={CW}:{CH}:flags=lanczos", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    A = np.frombuffer(raw, np.uint8).reshape(-1, CH, CW, 3); assert len(A) == n, (c, len(A), n); sg = [cv2.cvtColor(cv2.resize(q, (CW // 4, CH // 4), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for q in A]; dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    st = [float(cv2.absdiff(sg[k], sg[k + 1]).mean()) for k in range(n - 1)]; print(f"{b:7} {c:5s}{t:7} source {t + T[0]:.2f}-{t + T[-1]:.2f}  largest step {max(st):.1f} (median {np.median(st):.1f})", "FOREIGN SCENE?" if max(st) > 14 and max(st) > 4 * np.median(st) else "", flush=True)
    for s in T:
        q = (s - T[0]) * sf; a = min(int(q), n - 2); u = q - a; v = cv2.resize(cv2.GaussianBlur(dis.calc(sg[a], sg[a + 1], None), (0, 0), 3), (CW, CH)) * 4; m = float(np.percentile(np.hypot(v[..., 0], v[..., 1])[::8, ::8], 97))
        if m < .4 or c == "main": out.append(A[int(q + .5)]); continue
        L = min((1.0 if b >= DROP else .5) * sf / FPS * spd, CW * (.008 if tr == "grunge" else .022) / m); o = 0; kk = 1 if m * L < 2 else 9   # slow shutter
        for z in (np.linspace(-.5, .5, kk) if kk > 1 else [0.]): z = np.float32(z * L - u); o = o + cv2.remap(A[a], xx + v[..., 0] * z, yy + v[..., 1] * z, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        out.append(np.clip(o / kk, 0, 255).astype(np.uint8))
    out = grade(out, LIFT.get(f"{c}{t}", 0)); return [glow(f, gl) for f in out] if gl else out
CODE = open(__file__).read(); CODE = hashlib.md5(CODE[CODE.index("def remap"):CODE.index("CODE = ")].encode()).hexdigest()
def lade(i):
    p = f"{ZW}/" + hashlib.md5(repr((E[i], BEG[i + 1] - BEG[i], LIFT.get(f"{E[i][1]}{E[i][2]}", 0), CODE)).encode()).hexdigest() + ".npy"
    if not os.path.exists(p): np.save(p, np.stack(shot(i)))
    return p
TON = np.float32([[.30, .13, .04], [.80, .93, 1.]])
def zweiton(x):
    l = np.clip(x, 0, 1) @ np.float32([.114, .587, .299]); a, b = np.percentile(l[::8, ::8], (5, 95)); v = np.clip((l - a) / max(b - a, .15), 0, 1); v = (v * v * (3 - 2 * v))[..., None]; y = TON[0] * (1 - v) + TON[1] * v
    for _ in range(3): y = np.clip(y * (l.mean() / max(float((y @ np.float32([.114, .587, .299])).mean()), .02)), 0, 1)
    return y
ft = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "schrift/ChakraPetch-Bold.ttf"), 84); ABST, LEER = 7, 34
def zeile(f):   # robot writing in the middle: each word is deciphered during the 3 frames before it is spoken and is complete on its first sound; a block cursor waits behind it
    for z, e in zip(TEXT, TEXTENDE):
        if int(z[0][1] * FPS) - 3 <= f < int(e * FPS):
            br = lambda w: sum(ft.getlength(c) + ABST for c in w) - ABST; ges = sum(br(w) for w, _ in z) + LEER * (len(z) - 1); im = Image.new("L", (W, H)); d = ImageDraw.Draw(im); x = (W - ges) / 2; ende = None; r = np.random.default_rng(f // 1 + 7)
            for w, t in z:
                j = f - int(t * FPS)
                if j >= -3:
                    y = x; fertig = len(w) if j >= 0 else len(w) * (j + 3) // 3
                    for k, q in enumerate(w):
                        c = ft.getlength(q)
                        if k < fertig: d.text((y, H / 2), q, font=ft, fill=255, anchor="lm")
                        else: n = "01X#/%<>=+"[r.integers(10)]; d.text((y + c / 2, H / 2), n, font=ft, fill=190, anchor="mm")
                        y += c + ABST
                    ende = y
                x += br(w) + LEER
            if f // 5 % 2 == 0 and ende: d.rectangle([ende + 8, H / 2 - 28, ende + 38, H / 2 + 30], fill=255)
            return np.asarray(im, np.float32)[..., None] / 255
def zeichen(f, h=720, g=12):   # the Palantir sign (outline from palantir.com) as a dot matrix in the red of the handle, half a turn on every low hit
    s = 2 * h / 494; m = Image.new("L", (int(401 * s), int(494 * s))); d = ImageDraw.Draw(m); p = lambda *q: [v * s for v in q]
    d.ellipse(p(8.5, .7, 392.3, 373.7), fill=255); d.ellipse(p(67.8, 58.4, 333.1, 316.3), fill=0); d.polygon([tuple(p(*q)) for q in ((371.9, 357.3), (400.4, 410.4), (200.4, 493.2), (.4, 410.4), (28.9, 357.3), (200.4, 429.3))], fill=255)
    u = 0.
    for t in DREHEN: q = np.clip((f - fr(t)) / 11, 0, 1); u += 1 - (1 - q) ** 3
    w = max(4, int(401 * h / 494 * abs(np.cos(np.pi * u)))); m = np.asarray(m.resize((w, h), Image.LANCZOS), np.float32) / 255; L = np.zeros((H, W), np.float32); y = int(H / 2 - h * 187.2 / 494); L[y:y + h, (W - w) // 2:(W - w) // 2 + w] = m
    q = np.kron(cv2.resize(L, (W // g, H // g), interpolation=cv2.INTER_AREA), np.ones((g, g), np.float32)); yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot(yy % g + .5 - g / 2, xx % g + .5 - g / 2); return (np.clip(g * .46 * np.sqrt(q) - r + .5, 0, 1) * (q > .12))[..., None]
def cut(f, l=0, r=0, o=0, u=0, dx=0, dy=0): x, y = RX + int(dx), RY + int(dy); return f[y - o:y + H + u, x - l:x + W + r].astype(np.float32) / 255
def frame(f):
    i = max(k for k in range(N) if BEG[k] <= f); d = f - BEG[i]; get = lambda k, g: SH[k][int(np.clip(g - BEG[k] + PRE, 0, len(SH[k]) - 1))]; dx = dy = 0
    for n, (b, s) in enumerate(SHAKE.items()):
        j = f - fr(b)
        if 0 <= j < 5: q = (1, -.5, .28, -.12, .05)[j] * s; dx, dy = (q * W, -q * .5 * W) if n % 2 else (-q * .4 * W, q * W * .55)
    for k in (i, i + 1):
        if 0 < k < N and E[k][6][:5] == "flick":
            j = (f - BEG[k]) * 1.25; w = int(E[k][6][5:])
            if -4.9 <= j <= 6.2 and min(abs(f - g) for g in GR) > 2: a, n = get(k - 1, f), get(k, f); mx, my = RX, RY; side = {0: ("l", "r"), 180: ("r", "l"), 90: ("u", "o"), 270: ("o", "u")}[w]; m = mx if w in (0, 180) else my; return streifen(cut(a, **{side[0]: m}), cut(n, **{side[1]: m}), w, "flick", j)
    x = None
    for k in (i, i + 1):
        if 0 < k < N and E[k][6] in ue.VON and ue.VON[E[k][6]] <= f - BEG[k] <= ue.BIS[E[k][6]]: x = ue.bild(E[k][6], f - BEG[k], lambda q: cut(get(i, f), l=max(0, RX - abs(int(q)) - 24), r=max(0, RX - abs(int(q)) - 24), dx=q + (dx if abs(q) < 20 else 0), dy=dy)).astype(np.float32)
    if x is None: x = cut(get(i, f), dx=dx, dy=dy)
    k = i + 1
    if k < N and E[k][6] == "blitz" and BEG[k] - f in (1, 2): x = x * (.35, .7)[BEG[k] - f - 1]
    if E[i][6] == "blitz" and d < 5: x = belichten(x, (2.4, 1.9, 1.5, 1.25, 1.1)[d])
    if any(0 <= f - fr(b) < 2 for b in ONE): x = zweiton(x)
    return grunge(x, min((f - g for g in GR), key=abs), FPS)
def done(f):
    if f >= F1: return ENDBILD
    x = frame(f)
    if f < fr(DROP):   # picture darker, sign in front of it, writing in front of the sign
        D = zeichen(f); x = x * .62 * (1 - D) + np.float32([42, 0, 211]) / 255 * D; t = zeile(f)
        if t is not None: s = cv2.GaussianBlur(cv2.dilate(t[..., 0], np.ones((9, 9))), (0, 0), 7)[..., None] * .8; x = x * (1 - s); x = x * (1 - t) + np.float32([225, 240, 245]) / 255 * t
    return (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8).tobytes()
def ende():   # small handle on black, same font, size and place as in ../cuba-video
    im = Image.new("RGB", (W, H)); ImageDraw.Draw(im).text((W / 2, H / 2), "ck", font=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 44), fill="#d3002a", anchor="mm"); return np.asarray(im)[..., ::-1].tobytes()
def pictures():
    global SH, ENDBILD; ENDBILD = ende(); os.makedirs(ZW, exist_ok=True)
    with Pool(4) as p: SH = [np.load(q, mmap_mode="r") for q in p.map(lade, range(N), chunksize=1)]
    e = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", OUT], stdin=sp.PIPE)
    with Pool(4) as p:
        for q in p.imap(done, range(FE), chunksize=4): assert len(q) == W * H * 3; e.stdin.write(q)
    e.stdin.close(); assert e.wait() == 0
if __name__ == "__main__":
    kinds = [e[6][:5] for e in E]; assert all(a != b for a, b in zip(kinds, kinds[1:])); cv2.setNumThreads(1); pictures(); print(FE, "frames", N, "shots", {k: kinds.count(k) for k in set(kinds)})
