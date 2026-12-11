"""Dark close-up for the cold open (reference: first second, big dim face on the right on deep crimson,
the person's name small in red on the left). Writes hf/assets/closeup/<name>.png (1920x1080)."""
import sys, numpy as np, cv2
from PIL import Image
from rembg import remove, new_session

name, src = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
g = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2GRAY)
fc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
x, y, w, h = max(fc.detectMultiScale(g, 1.1, 6, minSize=(g.shape[1] // 6,) * 2), key=lambda f: f[2] * f[3])
cut = np.asarray(remove(im, session=new_session("u2net_human_seg"))).astype(np.float32)
# frame: face ~62 % of frame height, centred at x = 0.66 W, eyes a bit above the middle
s = 1080 * 0.62 / h
cx, cy = x + w / 2, y + h * 0.55
big = Image.fromarray(cut.astype(np.uint8), "RGBA").resize((round(cut.shape[1] * s), round(cut.shape[0] * s)), Image.LANCZOS)
canvas = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
x0 = round(1920 * 0.66 - cx * s)
canvas.paste(big, (x0, round(1080 * 0.52 - cy * s)), big)
p = np.asarray(canvas).astype(np.float32)
lum = (0.299 * p[..., 0] + 0.587 * p[..., 1] + 0.114 * p[..., 2]) / 255
# light from the upper left, falling off to the right/bottom (dim, like the reference)
xx = np.linspace(0, 1, 1920)[None, :]
yy = np.linspace(0, 1, 1080)[:, None]
fall = np.clip(1.2 - 0.45 * xx - 0.5 * yy, 0.4, 1)
r = (6 + 200 * lum ** 1.4) * fall
a = p[..., 3:] / 255 * np.clip((np.arange(1920)[None, :, None] - max(x0, 0)) / 260, 0, 1)  # soften the photo edge
bg = np.array([52, 3, 12], np.float32)
face = np.dstack([r, r * 0.16, r * 0.27])
out = face * a + bg * (1 - a)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(f"hf/assets/closeup/{name}.jpg", quality=92)
print(name, "face", x, y, w, h)
