"""Build extra lit/dark person plates (alternate photos) in the same look as hf/assets/people/*.
usage: python3 prep_alt.py name src.jpg [crop x0,y0,x1,y1 as fractions]"""
import sys, numpy as np
from PIL import Image
from rembg import remove, new_session

name, src = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
if len(sys.argv) > 3:
    x0, y0, x1, y1 = map(float, sys.argv[3].split(","))
    W, H = im.size
    im = im.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))
cut = remove(im, session=new_session("u2net_human_seg"))
a = np.array(cut).astype(np.float32)
import cv2
n, lab, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 40).astype(np.uint8))
big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
a[..., 3] *= cv2.dilate((lab == big).astype(np.uint8), np.ones((9, 9), np.uint8))   # drop flags/props
# soften where the source photo cuts the body (left/right border): no hard vertical edges
W_ = a.shape[1]
xx = np.arange(W_)[None, :]
a[..., 3] *= np.clip(np.minimum(xx, W_ - 1 - xx) / 90.0, 0, 1)
alpha = a[..., 3]
ys, xs = np.where(alpha > 40)
a = a[ys.min():, xs.min():xs.max() + 1]           # top of head .. bottom of photo
h, w = a.shape[:2]
TOP, CX = 65, int(sys.argv[4]) if len(sys.argv) > 4 else 470   # head top / body centre in the 1920x1080 plate
s = (1080 - TOP) / h
img = Image.fromarray(a.astype(np.uint8), "RGBA").resize((max(1, round(w * s)), 1080 - TOP), Image.LANCZOS)
plate = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
plate.paste(img, (CX - img.width // 2, TOP), img)
p = np.array(plate).astype(np.float32)
lum = (0.299 * p[..., 0] + 0.587 * p[..., 1] + 0.114 * p[..., 2]) / 255
r = 3 + 92 * lum ** 1.55
lit = np.dstack([r, r * 0.19, r * 0.26, p[..., 3]])
dark = np.dstack([r * 0.158, r * 0.158 * 0.19, r * 0.158 * 0.26, p[..., 3]])
Image.fromarray(np.clip(lit + 0.5, 0, 255).astype(np.uint8), "RGBA").save(f"hf/assets/people/{name}_lit.png", optimize=True)
Image.fromarray(np.clip(dark + 0.5, 0, 255).astype(np.uint8), "RGBA").save(f"hf/assets/people/{name}_dark.png", optimize=True)
print(name, "ok", img.size)
