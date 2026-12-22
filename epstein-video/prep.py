"""Red-duotone photos for the Epstein video, 1920x1080 (same grade as madoff-video/prep_slides.py).
11 of the 57 supplied photos here, plus 2 as cut-out persons (prep_faces.py, prep_persons.py)."""
import numpy as np
from PIL import Image, ImageOps, ImageFilter

def grade(im, floor=90):
    l = np.asarray(im.convert("L")).astype(np.float32) / 255
    l = np.clip(l / max(np.percentile(l, 98), 0.2), 0, 1)      # dark flash photos: lift
    m = np.median(l); l = l ** np.clip(np.log(0.42) / np.log(np.clip(m, 0.05, 0.95)), 0.5, 1.3)
    r = floor + (255 - floor) * l
    return Image.fromarray(np.clip(np.dstack([r, r * 0.02, r * 0.14]), 0, 255).astype(np.uint8))

for n, out, c in [("26", "board", (0.5, 0.5)), ("41", "mansion", (0.5, 0.5)), ("15", "jet", (0.5, 0.6)), ("16", "island", (0.5, 0.4)),
                  ("18", "corridor", (0.5, 0.45)), ("51", "door", (0.5, 0.62)), ("27", "safe", (0.5, 0.5)), ("50", "safeopen", (0.5, 0.5)),
                  ("52", "drives", (0.5, 0.5)), ("47", "plan", (0.5, 0.5))]:
    im = ImageOps.fit(Image.open(f"assets/src/bilder/{n}.jpg").convert("RGB"), (1920, 1080), Image.LANCZOS, centering=c)
    grade(im, 135 if out in ("drives", "corridor", "mansion", "board") else 100).save(f"hf/assets/broll/{out}_hi.jpg", quality=90)
# two faces: whole photo on the left, its dark edge runs on to the right
im = Image.open("assets/src/bilder/84.jpg").convert("RGB"); im = im.resize((round(im.width * 1080 / im.height), 1080), Image.LANCZOS)
g = grade(im); base = np.zeros((1080, 1920, 3), np.uint8) + np.array([228, 0, 28], np.uint8)
mask = np.zeros((1080, 1920), np.float32); w = g.width
mask[:, :w] = 1; mask[:, w - 260:w] = np.linspace(1, 0, 260)
full = base.copy(); full[:, :w] = np.asarray(g)
Image.fromarray((full * mask[..., None] + base * (1 - mask[..., None])).astype(np.uint8)).save("hf/assets/broll/trump_hi.jpg", quality=90)
