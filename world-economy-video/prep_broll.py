"""Red duotone for the topical photos (measured from the reference b-roll: black -> pure red,
red channel up to ~240, green ~0, blue ~0.18 of red). Writes hf/assets/broll/<name>.jpg at 1920x1080."""
import os
import numpy as np
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "assets", "broll_src")
OUT = os.path.join(HERE, "hf", "assets", "broll")
# name: (file, focus x, focus y, mode)   mode "fit" = cover crop, "contain" = whole picture on black
PHOTOS = {
    "globe": ("globe.jpg", 0.5, 0.5, "contain"),
    "port": ("port.jpg", 0.55, 0.45, "fit"),
    "nyse": ("nyse.jpg", 0.5, 0.42, "fit"),
    "ship": ("ship.jpg", 0.45, 0.5, "fit"),
    "wallst": ("wallst.jpg", 0.5, 0.55, "fit"),
    "shanghai": ("shanghai.jpg", 0.4, 0.55, "fit"),
    "greatwall": ("greatwall.jpg", 0.6, 0.5, "fit"),
    "tariffboard": ("tariffboard.png", 0.5, 0.08, "fit"),
    "smoot": ("smoot.jpg", 0.5, 0.25, "fit"),
    "checkout": ("checkout.jpg", 0.4, 0.5, "fit"),
    "money": ("money.png", 0.5, 0.3, "fit"),
    "shreds": ("shreds.jpg", 0.5, 0.5, "fit"),
    "usflag": ("usflag.jpg", 0.62, 0.35, "fit"),
    "cnflag": ("cnflag.jpg", 0.35, 0.45, "fit"),
    "earthnight": ("earthnight.jpg", 0.5, 0.5, "contain", 0.45),
    "containers": ("containers.jpg", 0.35, 0.55, "zoom"),
    "busan": ("busan.jpg", 0.5, 0.6, "fit", 0.6),
    "trumpxi": ("trumpxi.jpg", 0.5, 0.45, "fit"),
    "debtclock2": ("debtclock2.jpg", 0.5, 0.4, "fit"),
    "debtzoom": ("debtclock2.jpg", 0.62, 0.42, "zoom"),
}


def grade(im, gamma=1.0):
    lum = (np.asarray(ImageOps.grayscale(im)).astype(np.float32) / 255.0) ** gamma  # gamma < 1 lifts night shots
    lum = np.clip((lum - 0.04) / 0.78, 0, 1) ** 1.15
    r = 6 + 236 * lum
    return Image.fromarray(np.clip(np.stack([r, 4 * lum ** 3, r * 0.18], -1), 0, 255).astype(np.uint8))


def grade_hi(im, gamma=1.0):
    """Bright red version for photos with black type on top (the stage red stays the darkest tone)."""
    lum = (np.asarray(ImageOps.grayscale(im)).astype(np.float32) / 255.0) ** gamma
    lo, hi = np.percentile(lum, 1), np.percentile(lum, 99.5)
    lum = np.clip((lum - lo) / (hi - lo + 1e-6), 0, 1)
    r = 118 + 132 * lum
    return Image.fromarray(np.clip(np.stack([r, 2 + 20 * lum ** 4, r * 0.15], -1), 0, 255).astype(np.uint8))


os.makedirs(OUT, exist_ok=True)
for name, (f, fx, fy, mode, *gm) in PHOTOS.items():
    im = Image.open(os.path.join(SRC, f)).convert("RGB")
    if mode == "contain":
        c = Image.new("RGB", (1920, 1080))
        t = ImageOps.contain(im, (1920, 1000), Image.LANCZOS)
        c.paste(t, ((1920 - t.width) // 2, (1080 - t.height) // 2))
    elif mode == "zoom":  # tight crop: the stacked rows read as a wall
        W, H = im.size
        w, h = int(W * 0.55), int(W * 0.55 * 9 / 16)
        x0, y0 = int(fx * W - w / 2), int(fy * H - h / 2)
        c = im.crop((x0, y0, x0 + w, y0 + h)).resize((1920, 1080), Image.LANCZOS)
    else:
        c = ImageOps.fit(im, (1920, 1080), Image.LANCZOS, centering=(fx, fy))
    grade(c, gm[0] if gm else 1.0).save(os.path.join(OUT, f"{name}.jpg"), quality=90)
    grade_hi(c, gm[0] if gm else 1.0).save(os.path.join(OUT, f"{name}_hi.jpg"), quality=90)
    print(name)
