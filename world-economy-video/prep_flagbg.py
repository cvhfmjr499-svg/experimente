"""Flag backdrops for the America / China person shots: flag fabric fills the frame, red-graded in a
narrow bright range so the person (dark) and the black type both stay readable on top of it."""
import numpy as np
from PIL import Image, ImageOps, ImageFilter

def grade(im):
    lum = np.asarray(ImageOps.grayscale(im)).astype(np.float32) / 255.0
    lum = np.clip((lum - lum.min()) / (np.percentile(lum, 99.5) - lum.min() + 1e-6), 0, 1)
    r = 135 + 100 * lum
    yy, xx = np.mgrid[:1080, :1920]
    vig = 1 - 0.35 * (((xx - 960) / 960) ** 2 + ((yy - 540) / 540) ** 2) / 2
    r = r * vig
    return Image.fromarray(np.clip(np.stack([r, r * 0.0 + 2, r * 0.14], -1), 0, 255).astype(np.uint8))

us = Image.open("assets/broll_src/usflag2.jpg").convert("RGB").crop((60, 72, 1220, 756))

us = ImageOps.fit(us, (1920, 1080), Image.LANCZOS, centering=(0.5, 0.5)).filter(ImageFilter.GaussianBlur(2.5))
grade(us).save("hf/assets/broll/usflag_bg.jpg", quality=90)

cn = Image.open("assets/broll_src/cnflag.jpg").convert("RGB")
W, H = cn.size
cn = cn.crop((int(0.17 * W), int(0.24 * H), int(0.71 * W), int(0.74 * H)))
cn = ImageOps.fit(cn, (1920, 1080), Image.LANCZOS, centering=(0.3, 0.4)).filter(ImageFilter.GaussianBlur(3))
# keep the yellow stars bright: luminance from R+G (the red field is mid-grey, stars near white)
grade(cn).save("hf/assets/broll/cnflag_bg.jpg", quality=90)
print("ok")
