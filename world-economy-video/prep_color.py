"""Colour versions of the two president photos (the rest of the film stays red):
real colours, slightly punchier, shadows pulled towards the stage red so they sit in the film."""
import numpy as np
from PIL import Image, ImageOps, ImageEnhance

def color_grade(im):
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Color(im).enhance(1.08)
    a = np.asarray(im).astype(np.float32) / 255.0
    lum = a.mean(-1, keepdims=True)
    tint = np.array([0.55, 0.02, 0.08])             # stage red, mixed into the shadows only
    w = 0.30 * (1 - lum) ** 2
    a = a * (1 - w) + tint * w
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    v = 1 - 0.28 * (((xx / a.shape[1]) - 0.5) ** 2 + ((yy / a.shape[0]) - 0.45) ** 2) * 2.2
    return Image.fromarray(np.clip(a * v[..., None] * 255, 0, 255).astype(np.uint8))

im = Image.open("../us-debt-video/assets/hires/trump.jpg").convert("RGB")
W, H = im.size
im = im.crop((0, 0, W, int(H * 0.82)))
color_grade(ImageOps.fit(im, (960, 1120), Image.LANCZOS, centering=(0.45, 0.0))).save("hf/assets/broll/trump_half.jpg", quality=92)
im = Image.open("assets/broll_src/xi_flag.jpg").convert("RGB")
color_grade(ImageOps.fit(im, (960, 1120), Image.LANCZOS, centering=(0.5, 0.0))).save("hf/assets/broll/xi_half.jpg", quality=92)
print("ok")
im = Image.open("assets/broll_src/trumpxi.jpg").convert("RGB")      # both presidents at one table
color_grade(ImageOps.fit(im, (1920, 1080), Image.LANCZOS, centering=(0.5, 0.45))).save("hf/assets/broll/trumpxi.jpg", quality=92)
print("trumpxi ok")
