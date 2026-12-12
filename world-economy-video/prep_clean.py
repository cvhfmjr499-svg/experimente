"""Clean person plates: the body is only ever cut by the bottom of the frame, never by a side.
The cutout is cut off just above the first row where the body touches the photo's left/right
border, then scaled so that this row sits below the frame bottom.
usage: python3 prep_clean.py name src.jpg [x0,y0,x1,y1] [CX] [TOP]"""
import sys, numpy as np, cv2
from PIL import Image
from rembg import remove, new_session

name, src = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
if len(sys.argv) > 3 and sys.argv[3] != "-":
    x0, y0, x1, y1 = map(float, sys.argv[3].split(","))
    W, H = im.size
    im = im.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))
CX = int(sys.argv[4]) if len(sys.argv) > 4 else 470
TOP = int(sys.argv[5]) if len(sys.argv) > 5 else 65
a = np.array(remove(im, session=new_session("u2net_human_seg"))).astype(np.float32)
n, lab, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 40).astype(np.uint8))
big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
a[..., 3] *= cv2.dilate((lab == big).astype(np.uint8), np.ones((9, 9), np.uint8))
import os
if os.environ.get("HEADBOX"):        # drop flags/props around the head: above the shoulders keep only the head column
    cx_, cy_, rx_, ry_, hy = map(float, os.environ["HEADBOX"].split(","))   # head ellipse + shoulder line, fractions of the (cropped) photo
    yy, xx2 = np.mgrid[:a.shape[0], :a.shape[1]]
    Hh, Ww = a.shape[:2]
    ell = ((xx2 - cx_ * Ww) / (rx_ * Ww)) ** 2 + ((yy - cy_ * Hh) / (ry_ * Hh)) ** 2 < 1
    keep = (yy > hy * Hh) | ell
    a[..., 3] *= keep
    n, lab, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 40).astype(np.uint8))
    big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); a[..., 3] *= (lab == big)
if "--extend" in sys.argv:   # continue shoulders that run into the photo's side borders (dark suit, replicated outward)
    H0, W0 = a.shape[:2]; P = W0 // 2
    if "--anchorleft" in sys.argv:   # the left side runs off the frame anyway: grow to the right only
        b = np.zeros((H0, W0 + 2 * P, 4), np.float32); b[:, P:P + W0] = a
    else:
        b = np.zeros((H0, W0 + 2 * P, 4), np.float32); b[:, P:P + W0] = a
    for sgn in ((1,) if "--anchorleft" in sys.argv else (-1, 1)):
        col = a[:, 2, 3] if sgn < 0 else a[:, -3, 3]
        t_ = np.where(col > 128)[0]
        if not len(t_): continue
        yt = t_[0]
        # outline above the touch row: outermost opaque x per row
        rows = np.arange(max(0, yt - 120), yt)
        xs_ = []
        for y in rows:
            o = np.where(a[y, :, 3] > 128)[0]
            xs_.append((o[0] if sgn < 0 else o[-1]) if len(o) else np.nan)
        xs_ = np.array(xs_, float); ok = ~np.isnan(xs_)
        k, c = np.polyfit(rows[ok], xs_[ok], 1)
        for y in range(yt, H0):
            xe = k * y + c
            src = a[y, 2] if sgn < 0 else a[y, -3]
            if sgn < 0:
                x0e = int(max(0, xe + P)); b[y, x0e:P + 2] = src; b[y, x0e:P + 2, 3] = 255
            else:
                x1e = int(min(W0 + 2 * P, xe + P)); b[y, P + W0 - 3:x1e] = src; b[y, P + W0 - 3:x1e, 3] = 255
    a = b[:, P:] if "--anchorleft" in sys.argv else b
al = a[..., 3]
ANCHOR = "--anchorleft" in sys.argv   # body runs off the frame's left edge like a camera crop
side = al[:, -4:].max(1) if ANCHOR else np.maximum(al[:, :4].max(1), al[:, -4:].max(1))
touch = np.where(side > 40)[0]
ys = np.where(al.max(1) > 40)[0]
top = ys.min()
bot = (touch.min() - 2) if len(touch) else ys.max()
FADE = int(sys.argv[7]) if len(sys.argv) > 7 else 0   # >0: person ends in a soft fade this tall (px out of 1080), floating
a = a[top:bot]
if FADE:
    hh = a.shape[0]; fr = FADE / 1080 * hh * 1.0
    ramp = np.clip((hh - 1 - np.arange(hh)) / fr, 0, 1) ** 1.6
    a[..., 3] *= ramp[:, None]
xs = np.where(a[..., 3].max(0) > 40)[0]
a = a[:, (0 if ANCHOR else max(0, xs.min() - 4)): xs.max() + 5]
h, w = a.shape[:2]
MAXW = int(sys.argv[6]) if len(sys.argv) > 6 else 880
s = min((1080 + 30 - TOP) / h, MAXW / w)
if FADE:
    s = (1080 - TOP) / h          # fade ends exactly at the frame bottom
else:
    TOP = 1110 - round(h * s)
img = Image.fromarray(a.astype(np.uint8), "RGBA").resize((max(1, round(w * s)), round(h * s)), Image.LANCZOS)
plate = Image.new("RGBA", (1920, 1110), (0, 0, 0, 0))
plate.paste(img, ((-30 if ANCHOR else CX - img.width // 2), TOP), img)
plate = plate.crop((0, 0, 1920, 1080))
q = np.array(plate).astype(np.float32)          # nothing may reach the plate's left/right edge
xx = np.arange(1920)[None, :]
q[..., 3] *= np.clip(((1910 - xx) if ANCHOR else np.minimum(xx - 10, 1910 - xx)) / 120.0, 0, 1)
plate = Image.fromarray(q.astype(np.uint8), "RGBA")
p = np.array(plate).astype(np.float32)
lum = (0.299 * p[..., 0] + 0.587 * p[..., 1] + 0.114 * p[..., 2]) / 255
r = 3 + 92 * lum ** 1.55
lit = np.dstack([r, r * 0.19, r * 0.26, p[..., 3]])
dark = np.dstack([r * 0.158, r * 0.158 * 0.19, r * 0.158 * 0.26, p[..., 3]])
Image.fromarray(np.clip(lit + 0.5, 0, 255).astype(np.uint8), "RGBA").save(f"hf/assets/people/{name}_lit.png", optimize=True)
Image.fromarray(np.clip(dark + 0.5, 0, 255).astype(np.uint8), "RGBA").save(f"hf/assets/people/{name}_dark.png", optimize=True)
pa = p[..., 3]
print(name, "ok", img.size, "TOP", TOP, "touch-cut" if len(touch) else "full", "x-range", np.where(pa.max(0) > 40)[0][[0, -1]])
