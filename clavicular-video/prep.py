"""Extra plates 1920x1080 for the Clavicular video: jet cabin photo (man on the left, fades to red) and the Kick logo."""
import re
import numpy as np
from PIL import Image, ImageDraw
RED = np.array([233, 0, 28], np.float32)
im = Image.open("assets/src/c28.jpg").convert("RGB")          # 1070 x 1346
c = im.crop((230, 150, 890, 690)); c = c.resize((round(c.width * 1080 / c.height), 1080), Image.LANCZOS)
l = np.asarray(c.convert("L")).astype(np.float32) / 255; l = np.clip(l / np.percentile(l, 98), 0, 1) ** 0.8
r = 60 + 195 * l; g = np.dstack([r, r * 0.02, r * 0.14]); w = g.shape[1]
full = np.zeros((1080, 1920, 3), np.float32) + RED; a = np.ones(w, np.float32); a[w - 420:] = np.linspace(1, 0, 420)
full[:, :w] = g * a[None, :, None] + RED * (1 - a[None, :, None])
Image.fromarray(np.clip(full, 0, 255).astype(np.uint8)).save("hf/assets/broll/jet_hi.jpg", quality=90)
# Kick mark (simple-icons, CC0 file; trademark of Kick), drawn from its rectangles: 24-unit grid
S = 20; K = Image.new("RGB", (1920, 1080), (233, 0, 28)); d = ImageDraw.Draw(K); ox, oy = 960 - 12 * S, 540 - 12 * S
pts = [(1.333,0),(9.333,0),(9.333,5.333),(12,5.333),(12,2.667),(14.667,2.667),(14.667,0),(22.667,0),(22.667,8),(20,8),(20,10.667),(17.333,10.667),(17.333,13.333),(20,13.333),(20,16),(22.667,16),(22.667,24),(14.667,24),(14.667,21.333),(12,21.333),(12,18.667),(9.333,18.667),(9.333,24),(1.333,24)]
d.polygon([(ox + x * S, oy + y * S) for x, y in pts], fill=(20, 0, 10)); K.save("hf/assets/broll/kick_hi.jpg", quality=92)
# free photos (Wikimedia Commons, see CREDITS.txt) in the red grade of the earlier videos
from PIL import ImageOps
def grade(im, floor=120):
    l = np.asarray(im.convert("L")).astype(np.float32) / 255
    l = np.clip(l / max(np.percentile(l, 98), 0.2), 0, 1)
    m = np.median(l); l = l ** np.clip(np.log(0.5) / np.log(np.clip(m, 0.05, 0.95)), 0.5, 1.6)
    r = floor + (255 - floor) * l
    return Image.fromarray(np.clip(np.dstack([r, r * 0.02, r * 0.14]), 0, 255).astype(np.uint8))
for n, box in (("court_new", (560, 60, 1920, 825)), ("gator2", (0, 180, 1920, 1260))):
    im = Image.open(f"assets/src/{n}.jpg").convert("RGB")
    grade(ImageOps.fit(im.crop(box), (1920, 1080), Image.LANCZOS), 150).save(f"hf/assets/broll/{n}_hi.jpg", quality=90)
# object on the left, title on the plain right half
g = np.asarray(grade(Image.open("assets/src/testo.jpg").convert("RGB").crop((420, 700, 1920, 1780)), 90)).astype(np.float32)
full = np.zeros((1080, 1920, 3), np.float32) + RED; w = 1500; a = np.ones(w, np.float32); a[880:1080] = np.linspace(1, 0, 200); a[1080:] = 0
full[:, :w] = g * a[None, :, None] + full[:, :w] * (1 - a[None, :, None])
Image.fromarray(full.astype(np.uint8)).save("hf/assets/broll/testo_hi.jpg", quality=90)
h = Image.open("assets/src/hammer.jpg").convert("L").rotate(-62, expand=True, fillcolor=255, resample=Image.BICUBIC)
h = h.crop(h.point(lambda v: 255 * (v < 235)).getbbox()); h.thumbnail((820, 960), Image.LANCZOS)
k = np.ones((1080, 1920), np.float32); x, y = 480 - h.width // 2, (1080 - h.height) // 2
k[y:y + h.height, x:x + h.width] = np.clip(np.asarray(h) / 245, 0, 1)
Image.fromarray((RED * (0.08 + 0.92 * k[..., None])).astype(np.uint8)).save("hf/assets/broll/hammer_hi.jpg", quality=92)
