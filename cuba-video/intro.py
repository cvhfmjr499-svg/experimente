"""Calm part: Trump's own words (press conference, Mar-a-Lago, 28 Dec 2026) up to the drop, one white word at a time, like the user's reference.
python3 intro.py CLIP.mp4 FRAMES_DIR -> clips/intro.mp4, voice.wav, hf/voice_lola.mp3, zeiten.json
Text checked against the published transcript. First sentence complete, only pauses shortened; then the sentence "It was a flawless performance."
Every piece is placed so that its stressed word falls on a beat. Speed and pitch of the voice are untouched."""
import json, subprocess as sp, sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
CLIP, DIR = sys.argv[1:3]; SR, P, FPS, SF, N = 44100, 60 / 140, 24, 24000 / 1001, 422
# source start, source end, stressed word at (source), its beat, words with source starts
S = [(0.0, 3.20, .80, 2, "AT .05 MY .16 DIRECTION .29 LAST .80 NIGHT 1.13 THE 1.38 UNITED 1.47 STATES 1.85 MILITARY 2.28"),
     (3.29, 4.68, 3.42, 8, "AND 3.31 SOUTHERN 3.42 COMMAND 3.72 CARRIED 4.08 OUT 4.43"),
     (5.33, 8.62, 5.36, 12, "PRECISION 5.36 STRIKES 5.94 AGAINST 6.42 THE 6.88 COMMUNIST 7.01 REGIME 7.56 IN 8.05 CUBA 8.16"),
     (9.13, 9.82, 9.23, 21, "TO 9.15 ELIMINATE 9.23"),
     (10.14, 11.62, 10.18, 23, "ATTACK 10.18 DRONES 10.60 OF 11.06 WHICH 11.24"),
     (11.81, 12.46, 12.08, 28, "THERE 11.83 WERE 11.97 MANY 12.08"),
     (12.55, 13.32, 12.73, 30, "AND 12.58 POWERFUL 12.73"),
     (14.05, 15.14, 14.25, 33, "AND 14.08 MISSILE 14.25 PROGRAM 14.56"),
     (30.06, 32.09, 30.68, 37, "IT 30.10 WAS 30.20 A 30.54 FLAWLESS 30.68 PERFORMANCE 31.36")]
# pictures: beat, what ("T" = Trump, number of the voice piece whose video runs, zoom; else photo, zoom, centre x, y)
V = [(0, "T", 0, 1.0), (4, "T", 0, 1.2), (8, "T", 1, 1.0), (10, "T", 1, 1.2), (12, "f35", 1.0, .4, .5), (14, "yard1", 1.35, .5, .48), (16, "capitol", 1.12, .5, .4), (18, "night", 1.0, .5, .5),
     (21, "T", 3, 1.2), (23, "drone2", 1.0, .5, .55), (24, "drone4", 1.0, .5, .6), (26, "drone1", 1.0, .5, .5), (28, "drone3", 1.0, .5, .6),
     (30, "T", 6, 1.0), (33, "T", 7, 1.2), (35, "T", 8, 1.0), (37, "T", 8, 1.2), (39, "T", 8, 1.4)]
CX = ([0, 3, 4.5, 9.2, 12.8, 14.6, 29.8, 31, 32.5], [624, 612, 610, 594, 600, 610, 776, 806, 820])   # Trump's face, read off the frames
fr = lambda b: int(b * P * FPS + .5)
off = [b * P - (a - s) for s, e, a, b, _ in S]
x = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", CLIP, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, "<f4")
out = np.zeros(int(33.75 * SR), "<f4"); W = []; f = int(.012 * SR); last = 0
for (s, e, a, b, t), o in zip(S, off):
    assert o >= last, (t, o, last)
    last = o + e - s; c = x[int(s * SR):int(e * SR)].copy() * 10 ** (10 / 20); c[:f] *= np.linspace(0, 1, f); c[-f:] *= np.linspace(1, 0, f); q = int(o * SR); out[q:q + len(c)] += c
    t = t.split()
    for w, z in zip(t[::2], map(float, t[1::2])): W.append({"wort": w, "start": round(o + z - s, 3), **({"beat": b} if abs(z - a) < .001 or (w == "PRECISION") else {})})
json.dump({"worte": W, "schnitte": [v[0] for v in V[1:]]}, open("zeiten.json", "w"), indent=1)
for p, a in (("voice.wav", ["-c:a", "pcm_f32le"]), ("hf/voice_lola.mp3", ["-b:a", "192k"])):
    sp.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", *a, p], input=out.tobytes(), check=True)
font = ImageFont.truetype("hf/assets/fonts/ArchivoBlack-400.woff", 88); hand = ImageFont.truetype("hf/assets/fonts/ArchivoBlack-400.woff", 34)
def label(t, fo, wide=1.18):
    l, u, r, d = fo.getbbox(t); im = Image.new("L", (r - l + 60, 150)); ImageDraw.Draw(im).text((30 - l, 20), t, 255, font=fo)
    im = im.resize((int(im.width * wide), im.height), Image.LANCZOS); sh = im.filter(ImageFilter.GaussianBlur(9)); return np.asarray(im, np.float32)[..., None] / 255, np.asarray(sh, np.float32)[..., None] / 255
def stamp(g, t, fo, y):
    m, sh = label(t, fo); h, w = m.shape[:2]; X = (1920 - w) // 2; R = g[y:y + h, X:X + w]; R[:] = R * (1 - .75 * np.roll(sh, 5, 0)) * (1 - m) + 255 * m
def crop(im, cx, cy, w):   # 16:9 window around a point
    h = w * 9 / 16; M = np.float32([[1920 / w, 0, -(cx - w / 2) * 1920 / w], [0, 1080 / h, -(cy - h / 2) * 1080 / h]]); return cv2.warpAffine(im, M, (1920, 1080), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
vg = 1 - .38 * np.clip((np.hypot(*np.meshgrid(np.linspace(-1, 1, 1920), np.linspace(-1, 1, 1080))) - .55) / .85, 0, 1)[..., None]
ph = {}; enc = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", "24", "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", "clips/intro.mp4"], stdin=sp.PIPE)
for n in range(N):
    k = max(i for i, v in enumerate(V) if fr(v[0]) <= n); v = V[k]; j = n - fr(v[0]); L = (fr(V[k + 1][0]) if k + 1 < len(V) else N) - fr(v[0])
    if v[1] == "T":
        s, _, _, _, _ = S[v[2]]; ts = max(0, s + n / FPS - off[v[2]]); im = cv2.imread(f"{DIR}/f{int(ts * SF + .5) + 1:04d}.jpg"); cx = np.interp(ts, *CX)
        late = ts > 20; w0 = 690 if late else 740; w = w0 / v[3]; top = 124 if late else 20
        g = crop(im, cx, top + w0 * 9 / 32 - (w0 - w) * (.17 if late else .10), w); g = cv2.addWeighted(g, 1.5, cv2.GaussianBlur(g, (0, 0), 3), -.5, 0)
    else:
        if v[1] not in ph: im = cv2.imread(f"assets/src/{v[1]}.jpg"); q = min(1, 2300 / im.shape[1]); ph[v[1]] = cv2.resize(im, None, fx=q, fy=q, interpolation=cv2.INTER_AREA)
        im = ph[v[1]]; H, B = im.shape[:2]; w = min(B, H * 16 / 9) / v[2] / (1.02 + .06 * j / L); h = w * 9 / 16
        g = crop(im, np.clip(v[3] * B, w / 2, B - w / 2), np.clip(v[4] * H, h / 2, H - h / 2), w)
    if v[0] in (12, 23) and j < 4:   # rushes in: short zoom blur, as in the reference
        g = np.mean([crop(g, 960, 540, 1920 / (1 + q * (4 - j) * .018)).astype(np.float32) for q in range(9)], 0)
    g = g.astype(np.float32); g = np.clip((g / 255) ** 1.08 * 1.04, 0, 1) * 255 * vg
    t = [w for w in W if int(w["start"] * FPS + 1e-6) <= n]
    if t:
        i = W.index(t[-1]); nx = [z for z in off if z > W[i]["start"]]; endp = next(o + e - s for (s, e, *_), o in zip(S, off) if o <= W[i]["start"] + .001 < o + e - s)
        if n / FPS < endp + .15: stamp(g, W[i]["wort"], font, 760)
    if n < fr(8): stamp(g, "ck", hand, 880)
    enc.stdin.write(g.clip(0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); assert enc.wait() == 0
for w in W: print(w["wort"], w["start"], f'beat {w["beat"]} {1000 * (w["start"] - w["beat"] * P):+.0f} ms' if "beat" in w else "", end=" | ")
print("\nends", round(last, 2))
