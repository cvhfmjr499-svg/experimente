"""Part after the drop: fast edit from real Trump and military footage, no text, no cars.   python3 edit.py CLIP_DIR -> clips/outro.mp4, sfx.wav, duck.wav, edit.json
Every cut on an audible hit of the song. Transitions: Grunge (grunge.py), camera flash with click, flick (sauber.py), jolt and negative (uebergaenge.py). Nothing that burns out to white: flacker and snap are out for good (wish of the user), all peaking on the beat. Sounds from klang/.
Every shot: slow shutter (blur along measured motion), time remap (real speed overall). No zoom, no tilt, no glitch, no see-through layers, all transitions in balance (wish of the user), never the same twice in a row."""
import hashlib, json, os, subprocess as sp, sys, cv2, numpy as np
from multiprocessing import Pool
from sauber import streifen, belichten
from grunge import grunge
import uebergaenge as ue
D = sys.argv[1]; P, DROP, FPS, SR = 60 / 140, 9.0, 24, 44100; W, H = 1440, 1080; BASS = 55.8; RX, RY = 86, 65; CW, CH = W + 2 * RX, H + 2 * RY; PRE, POST = 6, 9
# beat after the drop, clip, first second, size of the cut-out (1 = full height), centre x, y, transition into the shot, glow
# The cuts follow the hits that can be heard in the song (measured on every half beat), not the counted beats: 0 1.5 2 3 4.5 5 6 6.5 8 9.5 11 12 13 14.5 15, then again from 16.
# Grunge only on shots in which the camera itself moves (wish of the user, checked by pruefe_kamera.py); shots with a still camera get a whip or a flash.
E = [(0, "984844", 70.9, .66, .42, .35, "grunge", 0), (1.5, "984844", 551.8, 1., .60, .5, "flick0", 0), (2, "984844", 131.45, .68, .56, .42, "ruck", 0), (3, "988279", 33.6, .70, .42, .34, "flick90", 0),
     (4.5, "1008295", .6, 1., .5, .5, "ruck", 0), (5, "984844", 592.3, .60, .44, .52, "grunge", 0), (6, "991789", 219.1, .54, .575, .37, "blitz", 0), (6.5, "984844", 238.9, .54, .645, .58, "ruck", 0),
     (8, "984844", 10.6, 1., .56, .5, "flick0", 0), (9.5, "1006234", 5.35, .50, .37, .50, "invert", 0), (11, "984844", 363.0, .85, .40, .5, "flick180", 0), (12, "984844", 72.78, .64, .36, .33, "grunge", 0),
     (13, "988279", 107.7, 1., .5, .5, "ruck", .6), (14.5, "995585", 73.0, .50, .55, .45, "flick0", 0), (15, "984844", 132.2, .68, .56, .42, "invert", 0), (16, "984844", 317.3, .86, .66, .52, "ruck", 0),
     (17.5, "988279", 98.0, 1., .42, .5, "blitz", 1.), (18, "988279", 55.9, 1., .40, .5, "flick180", .5), (19, "995585", 41.8, 1., .50, .5, "ruck", 0), (20.5, "984844", 600.4, .60, .40, .42, "grunge", 0), (21, None, 0, 0, 0, 0, "", 0)]
SHAKE = {0: .014, 5: .012, 9.5: .012, 12: .012, 15: .012, 20.5: .012}   # every grunge cut and negative kicks, gone after 0.2 s
BOOM = {0: 0, 1.5: -3, 5: 0, 6.5: -2, 8: 0, 11: -3, 13: -2, 14.5: -2, 16: 0, 18: -3, 20.5: -3}
ONE = {3.5: 0, 10.5: 0, 20: 0}   # one framers: two frames in two tones on a hit inside a longer shot, as bright as the picture itself (no flash)
TON = (np.float32([[.30, .13, .04], [.80, .93, 1.]]), np.float32([[.07, .09, .16], [.62, .86, 1.]]))   # cold and warm: dark and light tone, BGR
def zweiton(x, t):
    l = np.clip(x, 0, 1) @ np.float32([.114, .587, .299]); a, b = np.percentile(l[::8, ::8], (5, 95)); v = np.clip((l - a) / max(b - a, .15), 0, 1); v = (v * v * (3 - 2 * v))[..., None]; y = TON[t][0] * (1 - v) + TON[t][1] * v
    for _ in range(3): y = np.clip(y * (l.mean() / max(float((y @ np.float32([.114, .587, .299])).mean()), .02)), 0, 1)
    return y
GR = [e[0] for e in E if e[6] == "grunge"] + [21]   # the last shot goes out with it too
fr = lambda b: int((DROP + b * P) * FPS + .5); F0, F1 = fr(0), fr(E[-1][0]); N = len(E) - 1; BEG = [fr(e[0]) for e in E]
def probe(c): a = sp.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", f"{D}/{c}.mp4"], capture_output=True, text=True).stdout.strip().split(","); u, v = a[2].split("/"); return int(a[0]), int(a[1]), int(u) / int(v)
def remap(n):   # seconds of source shown at each output frame, before and after the shot it runs on at real speed
    x = np.arange(n + 1); v = .72 + .75 * np.exp(-x[:-1] / 2.2) + .75 * np.exp(-(n - 1 - x[:-1]) / 2.2); v *= min(1, n / v.sum()) if v.sum() > n else 1; s = np.r_[0, np.cumsum(v)]
    return np.r_[np.arange(-PRE, 0), s[:-1], s[-1] + np.arange(POST)] / FPS
LIFT = {0: .55, 12: .55, 2: .2, 3: .3, 5: .45, 15: .2, 16: .15, 20.5: .45}   # opens the shadows where the face is backlit
def grade(fs, lift=0.):   # one film look: deep but open shadows, creamy lights, less blue and turquoise, fine grain
    g = cv2.cvtColor(fs[len(fs) // 2], cv2.COLOR_BGR2GRAY); lo, hi = np.percentile(g, (2, 99)); lo = min(lo, 90); gain = min(2.6, 236 / max(hi - lo, 1)); x = np.arange(256, dtype=np.float32); v = np.clip((x - lo) * gain / 255, 0, 1)
    m = float(np.median(np.clip((g - lo) * gain / 255, 0, 1))); v = v ** np.clip(np.interp(m, (.08, .35, .75), (.82, .98, 1.3)), .8, 1.3); v = v + .5 * v * (1 - v) * (2 * v - 1); v = v + lift * v * (1 - v) ** 3 * 2.2 + lift * .10 * np.clip(x / 40, 0, 1) * (1 - v) ** 4; lut = np.clip(v * 255, 0, 255).astype(np.uint8); out = []; sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    for k, f in enumerate(fs):
        l = cv2.cvtColor(cv2.LUT(f, lut).astype(np.float32) / 255, cv2.COLOR_BGR2LAB); L, a, b = l[..., 0], l[..., 1], l[..., 2]
        b = np.where(b < 0, b * .78, b * 1.12) + 6.0 * sm(L, 20, 88) * np.clip(1 - b / 35, 0, 1); a = np.where(a < -5, -5 + (a + 5) * .7, a * 1.10)
        a = np.where((b < 6) & (a > 0), a * (.45 + .55 * sm(b, -14, 6)), a)   # blue stays blue, not purple
        n = cv2.GaussianBlur(np.random.default_rng(k).standard_normal((CH // 2, CW // 2)).astype(np.float32), (0, 0), .7); L = L + cv2.resize(n, (CW, CH)) * 1.5 * (1 - L / 130)
        out.append((np.clip(cv2.cvtColor(np.dstack([L, a, b]).astype(np.float32), cv2.COLOR_LAB2BGR), 0, 1) * 255).astype(np.uint8))
    return out
def glow(f, st):   # optical flare: soft light and a streak around lamps, taken from the picture itself
    h = cv2.resize(f, (CW // 6, CH // 6), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; l = h.max(2); h = h * np.clip((l - .68) / .27, 0, 1)[..., None]
    k = h * np.clip((l - .90) / .10, 0, 1)[..., None]; k = cv2.GaussianBlur(cv2.blur(cv2.blur(k, (111, 1)), (61, 1)), (0, 0), sigmaX=1, sigmaY=1.1)   # flare: long level streak through the lamps
    g = cv2.resize(.5 * cv2.GaussianBlur(h, (0, 0), 5) + .7 * cv2.GaussianBlur(h, (0, 0), 16) + 3.2 * k, (CW, CH)) * np.float32([.55, .82, 1.]) * .55 * st; x = f.astype(np.float32) / 255; return ((1 - (1 - x) * (1 - np.clip(g, 0, 1))) * 255).astype(np.uint8)
def shot(i):   # all frames of a shot, with real picture around the frame (for the whips) and extra frames before and after
    b, c, t, w, cx, cy, _, gl = E[i]; T = remap(BEG[i + 1] - BEG[i]); out = []
    sw, sh, sf = probe(c); cw = int(min(sw * w * .75, sh * CW / CH)) // 2 * 2; ch = int(cw * CH / CW) // 2 * 2; x = int(np.clip(cx * sw - cw / 2, 0, sw - cw)); y = int(np.clip(cy * sh - ch / 2, 0, sh - ch)); n = int((T[-1] - T[0]) * sf) + 4
    raw = sp.run(["ffmpeg", "-v", "error", "-ss", str(t + T[0]), "-i", f"{D}/{c}.mp4", "-vf", f"crop={cw}:{ch}:{x}:{y},scale={CW}:{CH}:flags=lanczos", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    A = np.frombuffer(raw, np.uint8).reshape(-1, CH, CW, 3); assert len(A) == n, (c, len(A), n); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32); sg = [cv2.cvtColor(cv2.resize(q, (CW // 4, CH // 4), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for q in A]
    jump = max(float(cv2.absdiff(sg[k], sg[k + 1]).mean()) for k in range(n - 1)); print(f"beat {b:4} {c:8s} largest step {jump:.1f}")
    for k, s in enumerate(T):
        q = (s - T[0]) * sf; a = min(int(q), n - 2); u = q - a; v = cv2.resize(cv2.GaussianBlur(dis.calc(sg[a], sg[a + 1], None), (0, 0), 3), (CW, CH)) * 4; m = float(np.percentile(np.hypot(v[..., 0], v[..., 1])[::8, ::8], 97))
        if m < .4 or c == "1006234": out.append(A[int(q + .5)]); continue   # the flying jet keeps its own blur, else its tail doubles
        L = min(1.4 * sf / FPS, CW * (.008 if b in (0, 2, 5, 12, 15, 20.5) else .035) / m); o = 0; K = 1 if m * L < 2 else 9   # slow shutter: open for longer than one frame
        for z in (np.linspace(-.5, .5, K) if K > 1 else [0.]): z = np.float32(z * L - u); o = o + cv2.remap(A[a], xx + v[..., 0] * z, yy + v[..., 1] * z, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        out.append(np.clip(o / K, 0, 255).astype(np.uint8))
    out = grade(out, LIFT.get(b, 0)); return [glow(f, gl) for f in out] if gl else out
def lade(i):
    if not ZW: return shot(i)
    e, n = E[i], BEG[i + 1] - BEG[i]; p = f"{ZW}/" + hashlib.md5(repr((e[:6], e[7], n, LIFT.get(e[0], 0))).encode()).hexdigest() + ".npy"
    if not os.path.exists(p): np.save(p, np.stack(shot(i)))
    return p
def cut(f, l=0, r=0, o=0, u=0, dx=0, dy=0): x, y = RX + int(dx), RY + int(dy); return f[y - o:y + H + u, x - l:x + W + r].astype(np.float32) / 255
def frame(f):
    i = max(k for k in range(N) if BEG[k] <= f); d = f - BEG[i]; get = lambda k, g: SH[k][int(np.clip(g - BEG[k] + PRE, 0, len(SH[k]) - 1))]; dx = dy = 0
    for b, s in SHAKE.items():
        j = f - fr(b)
        if 0 <= j < 5: q = (1, -.5, .28, -.12, .05)[j] * s; dx, dy = (q * W, -q * .5 * W) if b % 4 else (-q * .4 * W, q * W * .55)
    for k in (i, i + 1):   # whips: old and new shot hang together like a film strip
        if k < N and k > 0 and E[k][6][:5] in ("wisch", "flick"):
            j = (f - BEG[k]) * 1.25; w = int(E[k][6][5:])
            if -4.9 <= j <= 6.2 and min(abs(f - fr(b)) for b in GR) > 2: a, n = get(k - 1, f), get(k, f); mx, my = RX, RY; side = {0: ("l", "r"), 180: ("r", "l"), 90: ("u", "o"), 270: ("o", "u")}[w]; m = mx if w in (0, 180) else my; return streifen(cut(a, **{side[0]: m}), cut(n, **{side[1]: m}), w, E[k][6][:5], j)
    x = None
    for k in (i, i + 1):   # the four transitions from the tutorials
        if 0 < k < N and E[k][6] in ue.VON and ue.VON[E[k][6]] <= f - BEG[k] <= ue.BIS[E[k][6]]: x = ue.bild(E[k][6], f - BEG[k], lambda q: cut(get(i, f), l=max(0, RX - abs(int(q)) - 24), r=max(0, RX - abs(int(q)) - 24), dx=q + (dx if abs(q) < 20 else 0), dy=dy)).astype(np.float32)
    k = i + 1
    if x is None: x = cut(get(i, f), dx=dx, dy=dy)   # camera: the shutter closes on the frame before the beat, the new shot flashes on the beat itself
    if k < N and E[k][6] == "blitz" and BEG[k] - f in (1, 2): x = x * (.35, .7)[BEG[k] - f - 1]
    if E[i][6] == "blitz" and d < 5: x = belichten(x, (3.0, 2.2, 1.6, 1.3, 1.1)[d])
    for b, t in ONE.items():
        if 0 <= f - fr(b) < 2: x = zweiton(x, t)
    j = min((f - fr(b) for b in GR), key=abs); return grunge(x, j, FPS)
def done(f): return (np.clip(frame(f), 0, 1) * 255 + .5).astype(np.uint8).tobytes()
def pictures():
    global SH
    global ZW; ZW = os.environ.get("ZWISCHEN")   # folder for finished shots, so that only changed ones are computed again
    with Pool(4) as p: SH = p.map(lade, range(N), chunksize=1)
    if ZW: SH = [np.load(q, mmap_mode="r") for q in SH]
    e = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", "clips/outro.mp4"], stdin=sp.PIPE)
    with Pool(4) as p:
        for q in p.imap(done, range(F0, F1), chunksize=4): assert len(q) == W * H * 3; e.stdin.write(q)
    e.stdin.write(bytes(W * H * 3) * 4); e.stdin.close(); assert e.wait() == 0
if __name__ == "__main__":
    kinds = [e[6] for e in E[:-1]]; assert all(a[:5] != b[:5] for a, b in zip(kinds, kinds[1:])); cv2.setNumThreads(1)
    if sys.argv[2:] != ["ton"]: pictures()   # "ton": only the sound
    # effects: the loudest point of each file sits on the frame of the cut; on hard hits a boom in the bass note of the song
    sys.path.insert(0, "."); rng = np.random.default_rng(5); L = int(19.75 * SR); fx = np.zeros((L, 2)); db = lambda g: 10 ** (g / 20)
    def put(b, name, g, pan=0., pre=.015, df=0):
        y = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", f"klang/{name}.flac", "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout, "<f4").reshape(-1, 2).astype(float); y = y / np.abs(y).max()
        k = int(np.argmax(np.convolve(np.abs(y).max(1), np.ones(441) / 441, "same"))); v = min(int(pre * SR), k); y = y[k - v:].copy(); y[:v] *= np.linspace(0, 1, v)[:, None] ** 1.5
        a = max(0, int((fr(b) + df) / FPS * SR) - v); n = min(len(y), L - a); fx[a:a + n] += y[:n] * db(g) * [np.cos((pan * .6 + 1) * np.pi / 4) * 1.41, np.sin((pan * .6 + 1) * np.pi / 4) * 1.41]
    def boom(b, g): n = int(.8 * SR); u = np.arange(n) / SR; a = int(fr(b) / FPS * SR); fx[a:a + n] += (np.sin(2 * np.pi * np.cumsum(BASS * (1 + 1.6 * np.exp(-u / .018))) / SR) * np.exp(-u / .26) * np.minimum(1, u / .002) * db(g))[:len(fx[a:a + n]), None]
    PAN = {"0": .4, "180": -.4, "90": 0, "270": 0}
    CLICK = {6: 5, 17.5: 6}   # equally loud against the song at each place
    PANC = (.25, -.25)   # camera sound of the year review: one click, on the beat
    def sound(b, k, g):
        if k == "grunge": put(b, "i_deep", g); put(b, "i_short", g - 1); put(b, "korn", g + 1, pre=.10)
        elif k[:5] == "wisch": put(b, "w_pass", g + 3, PAN[k[5:]], .15); put(b, "i_short", g - 2)
        elif k[:5] == "flick": put(b, "w_cape", g + 7, PAN[k[5:]], .10); put(b, "i_short", g - 2)
        elif k == "blitz": put(b, "s_cam", g + 6 + CLICK.get(b, 0), PANC[int(b * 2) % 2], .17); put(b, "i_deep", g - 1)
        elif k == "flacker": put(b, "korn", g + 3, .2, pre=.10); put(b, "w_cape", g + 4, -.2, .10); put(b, "i_deep", g); put(b, "i_short", g - 1)
        elif k == "invert": put(b, "w_cape", g + 6, .25, .12); put(b, "korn", g, -.2, pre=.12); put(b, "i_deep", g); put(b, "i_short", g - 2)
        elif k == "snap": put(b, "w_pass", g + 3, .25, .15); put(b, "i_deep", g - 1); put(b, "i_short", g - 1)
        elif k == "ruck": put(b, "w_pass", g + 3, -.25, .15); put(b, "i_deep", g); put(b, "i_short", g - 1)
        elif k == "kopf": put(b, "i_short", g - 1); put(b, "w_cape", g - 3, 0, .05)
    for e in E[:-1]: sound(e[0], e[6], 0)
    for b, g in BOOM.items(): boom(b, g)
    for b in ONE: put(b, "i_short", -5)
    from intro_plan import V as VI
    for b, k in [(v[0] - 21, v[-1]) for v in VI[1:]]: sound(b, k, -5)
    put(21, "i_deep", 0); put(21, "korn", 0, pre=.10)
    put(0, "r_dark", -4, 0, .5, -10.5); q0, q1 = int(8.56 * SR), int(8.86 * SR); fx[q0 - 441:q0] *= np.linspace(1, 0, 441)[:, None]; fx[q0:q1] = 0   # rises and breaks off before the silent beat
    t = np.arange(L) / SR * FPS; du = np.zeros(L)   # the song steps back a little just before and after each cut, never on the beat itself
    for b in [e[0] for e in E[:-1]]: q = fr(b); du = np.minimum(du, np.interp(t, [q - 4, q - 3, q - .8, q - .3, q + 2, q + 3, q + 5, q + 6], [0, -3.5, -3.5, 0, 0, -2, -2, 0]))
    for name, y in (("sfx.wav", fx * .5), ("duck.wav", np.repeat(db(du)[:, None], 2, 1))): sp.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", name], input=y.astype("<f4").tobytes(), check=True)
    json.dump({"schnitte": [q[0] for q in E[:-1]], "frame0": F0}, open("edit.json", "w")); print(F1 - F0, "frames", N, "shots")
