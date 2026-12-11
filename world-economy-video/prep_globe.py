"""The Earth in place of a person at the start: a lit cut-out plate (same tone curve as the person
plates, for the name card) and a dark close-up (cold open). Source: NASA Blue Marble (public domain)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

im = Image.open("assets/broll_src/globe.jpg").convert("RGB")
a = np.asarray(im).astype(np.float32)
lum = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]) / 255
ys, xs = np.where(lum > 0.06)
cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
R = (xs.max() - xs.min()) / 2
disc = Image.new("L", im.size, 0)
ImageDraw.Draw(disc).ellipse((cx - R + 2, cy - R + 2, cx + R - 2, cy + R - 2), fill=255)
disc = disc.filter(ImageFilter.GaussianBlur(2))
box = (int(cx - R), int(cy - R), int(cx + R), int(cy + R))
L = lum[box[1]:box[3], box[0]:box[2]]
m = np.asarray(disc.crop(box)).astype(np.float32)

# name-card plate: the globe like a lit person plate (dim red), 700 px wide, centred low between the words
r = 3 + 140 * L ** 1.3
rgba = np.dstack([r, r * 0.19, r * 0.26, m])
g = Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), "RGBA").resize((700, 700), Image.LANCZOS)
g.save("hf/assets/people/globe_card.png")

# dark close-up: big globe on the right on deep crimson, lit from the upper left
cu = Image.new("RGB", (1920, 1080), (52, 3, 12))
S = 1500
r2 = 6 + 210 * L ** 1.35
yy, xx = np.mgrid[0:L.shape[0], 0:L.shape[1]] / L.shape[0]
r2 *= np.clip(1.25 - 0.6 * xx - 0.5 * yy, 0.35, 1)
face = Image.fromarray(np.clip(np.dstack([r2, r2 * 0.16, r2 * 0.27]), 0, 255).astype(np.uint8)).resize((S, S), Image.LANCZOS)
mask = Image.fromarray(m.astype(np.uint8)).resize((S, S), Image.LANCZOS)
cu.paste(face, (1920 - int(S * 0.78), 1080 // 2 - S // 2 + 120), mask)
cu.save("hf/assets/closeup/globe.jpg", quality=92)
print("ok", R)
