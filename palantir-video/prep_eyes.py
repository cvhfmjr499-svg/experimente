"""Eye bands for the "EITHER WAY" moment, graded to the measured reference eye bands (darker and redder than the person plates).
Source: assets/src/thiel_serious.jpg (Gage Skidmore, CC BY-SA 2.0)."""
import cv2, numpy as np
from PIL import Image

src = Image.open("assets/src/thiel_serious.jpg").convert("RGB")
fc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
g = cv2.cvtColor(np.asarray(src), cv2.COLOR_RGB2GRAY)
x, y, fw, fh = max(fc.detectMultiScale(g, 1.1, 6, minSize=(g.shape[1] // 10,) * 2), key=lambda f: f[2] * f[3])


def grade(im):
    a = cv2.bilateralFilter(np.asarray(im).astype(np.float32), 9, 28, 7) / 255.0
    L = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    # measured on the reference eye bands (r01 F176): R p50 22 / p90 82 / p99 174, G/R ~0.3, B/R ~0.46
    R = 255 * 0.95 * np.clip(1.05 * L, 0, 1) ** 1.9   # user: eyes must be clearly visible (was ^4.1, too dark)
    G = R * 0.30 * np.clip(R / 120, 0, 1) ** 0.6
    B = R * 0.46 * np.clip(R / 120, 0, 1) ** 0.5
    return Image.fromarray(np.clip(np.dstack([R, G, B]), 0, 255).astype(np.uint8))


def crop(cx, cy, w, h, size):
    return grade(src.crop((int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))).resize(size, Image.LANCZOS))


ey = y + 0.37 * fh
for k, (cx, cy, bw) in enumerate([(x + 0.36 * fw, ey + 0.03 * fh, 1.15 * fw), (x + 0.5 * fw, ey + 0.02 * fh, 1.55 * fw), (x + 0.64 * fw, ey + 0.03 * fh, 1.15 * fw)]):
    crop(cx, cy, bw * 1952 / 1920, bw * 360 / 1920, (1952, 360)).save(f"hf/assets/eyes/thiel_h{k}.jpg", quality=90)
print("eyes", x, y, fw, fh)
