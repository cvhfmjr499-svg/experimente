"""Red-grade the Library of Congress photos (Carol M. Highsmith Archive, public domain) for the video.

full: 1920x1080 cover crop (b-roll with source card); half: 960x1080 cover crop (photo left, text right).
Same tone curve as the lit person plates so everything sits on one red stage.
"""
import os
import numpy as np
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "assets", "loc")
OUT = os.path.join(HERE, "hf", "assets", "broll")

# name: (file, focus x, focus y)  focus = where to keep the crop centred (0..1)
PHOTOS = {
    "capitol": ("10107v.jpg", 0.62, 0.30),
    "capitol_aerial": ("01907v.jpg", 0.35, 0.50),
    "wallst": ("12451v.jpg", 0.45, 0.45),
    "nyse_floor": ("16025v.jpg", 0.55, 0.45),
    "nyse_floor2": ("14165v.jpg", 0.40, 0.55),
    "pentagon": ("14415v.jpg", 0.45, 0.70),
    "treasury": ("12807v.jpg", 0.50, 0.50),
    "treasury2": ("16870v.jpg", 0.50, 0.55),
    "mall_dusk": ("12944v.jpg", 0.55, 0.55),
    "whitehouse_aerial": ("17228v.jpg", 0.40, 0.60),
}


def grade(im):
    lum = np.asarray(ImageOps.grayscale(im)).astype(np.float32) / 255.0
    lum = np.clip((lum - 0.04) / 0.92, 0, 1)  # small levels stretch
    sh = 0.04 + 0.72 * lum ** 1.35
    rgb = np.stack([250 * sh ** 0.9, 45 * sh ** 2.2, 55 * sh ** 2.2], -1)
    h, w = lum.shape
    yy, xx = np.mgrid[0:h, 0:w]
    vig = 1 - 0.35 * (((xx / w - 0.5) ** 2 + (yy / h - 0.5) ** 2) / 0.5)
    return Image.fromarray(np.clip(rgb * vig[..., None], 0, 255).astype(np.uint8))


os.makedirs(OUT, exist_ok=True)
for name, (f, fx, fy) in PHOTOS.items():
    im = Image.open(os.path.join(SRC, f)).convert("RGB")
    for tag, size in (("full", (1920, 1080)), ("half", (960, 1080))):
        c = ImageOps.fit(im, size, Image.LANCZOS, centering=(fx, fy))
        grade(c).save(os.path.join(OUT, f"{name}_{tag}.jpg"), quality=90)
    print(name)
