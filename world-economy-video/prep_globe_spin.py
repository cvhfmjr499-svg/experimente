"""Spinning Earth for the CK intro: re-projects the NASA Blue Marble hemisphere (public domain,
assets/broll_src/globe.jpg) onto an orthographic sphere turned about its axis, one PNG per video
frame, in the same dim-red tone as globe_card.png. The spin stays within about +-20 degrees, so the
edge that turns into view comes from the source's own limb and stays dark."""
import os
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

N = 30            # frames (24 fps, a bit longer than the intro)
DEG = 1.4         # degrees turned per frame
SIZE = 900
OUT = "hf/assets/people/globe_spin"
os.makedirs(OUT, exist_ok=True)

im = Image.open("assets/broll_src/globe.jpg").convert("RGB")
a = np.asarray(im).astype(np.float32)
lum = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]) / 255
ys, xs = np.where(lum > 0.06)
cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
R = (xs.max() - xs.min()) / 2 - 2

v, u = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
u = (u + 0.5) / SIZE * 2 - 1
v = (v + 0.5) / SIZE * 2 - 1
rr = u * u + v * v
inside = rr <= 1
z = np.sqrt(np.clip(1 - rr, 0, 1))
# soft alpha at the rim (about 1.5 px)
alpha = np.clip((1 - np.sqrt(rr)) * SIZE / 3, 0, 1) * 255

for i in range(N):
    th = -np.radians((i - N / 2) * DEG)   # eastward: the surface moves left to right
    xs_ = u * np.cos(th) + z * np.sin(th)      # point on the source hemisphere
    zs_ = -u * np.sin(th) + z * np.cos(th)
    sx = cx + xs_ * R
    sy = cy + v * R
    L = map_coordinates(lum, [sy, sx], order=1, mode="nearest")
    L = L * np.clip(0.55 + zs_ * 8, 0.55, 1)   # what turns in from behind stays a little darker
    r = 3 + 140 * np.clip(L, 0, 1) ** 1.3
    rgba = np.dstack([r, r * 0.19, r * 0.26, np.where(inside, alpha, 0)])
    Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), "RGBA").save(f"{OUT}/g{i:02d}.png", optimize=True)
print("ok", N, "frames")
