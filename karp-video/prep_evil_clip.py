"""Villain look on the talking clip: per frame the person is cut out (rembg), turned nearly black but readable,
the eyes (tracked, smoothed) glow red; the background stays the red duotone. In: clips/src2.mov  Out: clips/karpquote.mp4"""
import subprocess
import cv2, numpy as np
from PIL import Image
from rembg import remove, new_session
from prep_evil import glow_layer

T, W, H, FPS = 4.60, 1920, 1080, 24
sess = new_session("u2net_human_seg")
fc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
ec = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_eye_tree_eyeglasses.xml")

raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", "clips/src2.mov", "-t", str(T), "-vf",
                               f"fps={FPS},scale=2208:-2:flags=lanczos,crop={W}:{H}:288:(ih-{H})/2,unsharp=5:5:0.6",
                               "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
frames = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)

# eyes per frame: face box -> eye cascade, fallback to typical positions; then smooth over time
track = []
for f in frames:
    g = cv2.equalizeHist(cv2.cvtColor(f, cv2.COLOR_RGB2GRAY))
    fs = fc.detectMultiScale(g, 1.1, 5, minSize=(200, 200))
    if len(fs) == 0:
        track.append(None); continue
    x, y, w, h = max(fs, key=lambda b: b[2] * b[3])
    es = [e for e in ec.detectMultiScale(g[y:y + int(h * 0.55), x:x + w], 1.05, 4, minSize=(w // 10, w // 10)) if e[2] < w * 0.4]
    es = sorted(es, key=lambda e: e[2] * e[3], reverse=True)[:2]
    if len(es) == 2 and abs(es[0][0] - es[1][0]) > w * 0.3 and abs(es[0][1] - es[1][1]) < w * 0.1:
        pts = sorted([(x + ex + ew / 2, y + ey + eh / 2) for ex, ey, ew, eh in es])
    else:
        pts = [(x + 0.31 * w, y + 0.40 * h), (x + 0.69 * w, y + 0.40 * h)]
    track.append((pts[0][0], pts[0][1], pts[1][0], pts[1][1], w))
known = [i for i, t in enumerate(track) if t is not None]
arr = np.array([track[min(known, key=lambda k: abs(k - i))] for i in range(len(track))], np.float32)
k = np.ones(7) / 7
sm = np.stack([np.convolve(np.pad(arr[:, j], 3, mode="edge"), k, mode="valid") for j in range(5)], 1)

out = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "clips/karpquote.mp4"], stdin=subprocess.PIPE)
for f, (lx, ly, rx, ry, fw) in zip(frames, sm):
    a = np.asarray(remove(Image.fromarray(f), session=sess, only_mask=True)).astype(np.float32) / 255
    a = cv2.GaussianBlur(a, (0, 0), 1.5)[..., None]
    lum = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    # background: the usual red duotone (contrast lifted like the stills)
    b = np.clip((lum - 0.25) * 1.7 + 0.35, 0, 1)
    r = 90 + 165 * b
    bg = np.dstack([r, r * 0.02, r * 0.14])
    # person: stretched, then nearly black with the features still visible
    m = a[..., 0] > 0.5
    lo, hi = (np.percentile(lum[m], 2), np.percentile(lum[m], 99)) if m.any() else (0, 1)
    p = np.clip((lum - lo) / (hi - lo + 1e-6), 0, 1)
    v = 14 + 120 * p ** 1.1
    person = np.dstack([v * 0.62, v * 0.10, v * 0.12])
    core, halo = glow_layer((W, H), [(lx, ly), (rx, ry)], fw)
    person[..., 0] += 255 * halo * 0.85
    person[..., 1] += 30 * halo * 0.4
    person = person * (1 - core[..., None]) + np.array([255, 70, 60]) * core[..., None]
    img = bg * (1 - a) + person * a
    out.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())
out.stdin.close(); out.wait()
print(len(frames), "frames")
