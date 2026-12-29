"""Calm part: Trump's own words (press conference, Mar-a-Lago, 28 Dec 2026) up to the drop, one white word at a time, like the user's reference.
python3 intro.py CLIP.mp4 FRAMES_DIR CLIP_DIR -> clips/intro.mp4, voice.wav, hf/voice_lola.mp3, zeiten.json
Text checked against the published transcript. The opening sentence up to "... in Cuba", only pauses shortened.
Every piece is placed so that its stressed word falls on a beat. Speed and pitch of the voice are untouched."""
import json, subprocess as sp, sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from grunge import grunge
from sauber import streifen, belichten
from intro_plan import V
CLIP, DIR, DV = sys.argv[1:4]; SR, P, FPS, SF, N = 44100, 60 / 140, 24, 24000 / 1001, 206
# source start, source end, stressed word at (source), its beat, words with source starts
S = [(0.0, 3.20, .80, 2, "AT .05 MY .16 DIRECTION .29 LAST .80 NIGHT 1.13 THE 1.38 UNITED 1.47 STATES 1.85 MILITARY 2.28"),
     (3.29, 4.68, 3.42, 8, "AND 3.31 SOUTHERN 3.42 COMMAND 3.72 CARRIED 4.08 OUT 4.43"),
     (5.33, 8.62, 5.36, 12, "PRECISION 5.36 STRIKES 5.94 AGAINST 6.42 THE 6.88 COMMUNIST 7.01 REGIME 7.56 IN 8.05 CUBA 8.16")]
CX = ([0, 3, 4.5, 9.2, 12.8, 14.6, 29.8, 31, 32.5], [624, 612, 610, 594, 600, 610, 776, 806, 820])   # Trump's face, read off the frames
fr = lambda b: int(b * P * FPS + .5)
off = [b * P - (a - s) for s, e, a, b, _ in S]
x = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", CLIP, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, "<f4")
out = np.zeros(int(19.75 * SR), "<f4"); W = []; f = int(.012 * SR); last = 0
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
    m, sh = label(t, fo); h, w = m.shape[:2]; X = (BW - w) // 2; R = g[y:y + h, X:X + w]; R[:] = R * (1 - .75 * np.roll(sh, 5, 0)) * (1 - m) + 255 * m
BW, RX, RY = 1440, 86, 65   # real picture around the frame, for the whips
def crop(im, cx, cy, w):   # 4:3 window around a point
    h = w * 3 / 4; M = np.float32([[BW / w, 0, -(cx - w / 2) * BW / w + RX], [0, 1080 / h, -(cy - h / 2) * 1080 / h + RY]]); return cv2.warpAffine(im, M, (BW + 2 * RX, 1080 + 2 * RY), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
vg = 1 - .38 * np.clip((np.hypot(*np.meshgrid(np.linspace(-1, 1, BW), np.linspace(-1, 1, 1080))) - .55) / .85, 0, 1)[..., None]
ph = {}; enc = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1440x1080", "-r", "24", "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", "clips/intro.mp4"], stdin=sp.PIPE)
def pic(k, n):   # picture k at frame n, with its edges
    v = V[k]; j = n - fr(v[0])
    if v[1] == "T":
        i = max([q for q in (0, 1) if off[q] <= n / FPS + 1e-6], default=0); ts = max(0, S[i][0] + n / FPS - off[i]); im = cv2.imread(f"{DIR}/f{int(ts * SF + .5) + 1:04d}.jpg")   # the two voice pieces are neighbours in the clip, so the picture runs through
        w = 555 / v[2]; g = crop(im, np.interp(ts, *CX), 20 + w * 3 / 8, w); g = cv2.addWeighted(g, 1.5, cv2.GaussianBlur(g, (0, 0), 3), -.5, 0)
    elif isinstance(v[2], tuple):   # film clip: name, (first second, frames per second, zoom), centre
        t0, sf, z = v[2]
        if k not in ph: ph[k] = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-ss", str(t0 - .25), "-i", f"{DV}/{v[1]}.mp4", "-vf", "scale=1920:1080", "-frames:v", "60", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout, np.uint8).reshape(-1, 1080, 1920, 3)
        w = 1440 / z; g = crop(ph[k][int(np.clip((j / FPS + .25) * sf + .5, 0, len(ph[k]) - 1))], v[3] * 1920, v[4] * 1080, w)
    else:
        if k not in ph: im = cv2.imread(f"assets/src/{v[1]}.jpg"); q = min(1, 2300 / im.shape[1]); ph[k] = cv2.resize(im, None, fx=q, fy=q, interpolation=cv2.INTER_AREA)
        im = ph[k]; H, B = im.shape[:2]; w = min(B, H * 4 / 3) / v[2] / (1.02 + .003 * j); g = crop(im, v[3] * B, v[4] * H, w)
    return np.clip((g.astype(np.float32) / 255) ** 1.08 * 1.04, 0, 1)
def cut(f, l=0, r=0, o=0, u=0): return f[RY - o:RY + 1080 + u, RX - l:RX + BW + r]
for n in range(N):
    k = max(i for i, v in enumerate(V) if fr(v[0]) <= n); g = None
    for q in (k, k + 1):   # whip: both pictures hang together like a film strip
        if 0 < q < len(V) and V[q][-1][:5] in ("wisch", "flick") and -4.9 <= (n - fr(V[q][0])) * 1.25 <= 6.2:
            w = int(V[q][-1][5:]); a, z = {0: ("l", "r"), 180: ("r", "l"), 90: ("u", "o"), 270: ("o", "u")}[w]; m = RX if w in (0, 180) else RY; g = streifen(cut(pic(q - 1, n), **{a: m}), cut(pic(q, n), **{z: m}), w, V[q][-1][:5], (n - fr(V[q][0])) * 1.25)
    if g is None:
        g = belichten(cut(pic(k + 1, n)), 2.2) if k + 1 < len(V) and V[k + 1][-1] == "blitz" and fr(V[k + 1][0]) - n in (3, 4) else cut(pic(k, n)); j = n - fr(V[k][0])
        if V[k][-1] == "blitz" and j < 4: g = belichten(g, (2.4, 1.8, 1.4, 1.15)[j])
    for v in V:
        if v[-1] == "grunge": g = grunge(g, n - fr(v[0]), FPS)
    g = np.ascontiguousarray(g * 255 * vg).astype(np.float32)
    t = [w for w in W if int(w["start"] * FPS + 1e-6) <= n]
    if t:
        i = W.index(t[-1]); nx = [z for z in off if z > W[i]["start"]]; endp = next(o + e - s for (s, e, *_), o in zip(S, off) if o <= W[i]["start"] + .001 < o + e - s)
        if n / FPS < endp + .15: stamp(g, W[i]["wort"], font, 760)
    if n < fr(8): stamp(g, "ck", hand, 880)
    enc.stdin.write(g.clip(0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); assert enc.wait() == 0
for w in W: print(w["wort"], w["start"], f'beat {w["beat"]} {1000 * (w["start"] - w["beat"] * P):+.0f} ms' if "beat" in w else "", end=" | ")
print("\nends", round(last, 2))
