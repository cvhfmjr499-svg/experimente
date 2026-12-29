"""Red-duotone photos 1920x1080, same grade as epstein-video/prep.py. Crop: (centre x, centre y); for the two shipyard photos the labels stay below the title."""
import os, sys, numpy as np
from PIL import Image, ImageOps
os.makedirs("hf/assets/broll", exist_ok=True)
def grade(im, floor):
    l = np.asarray(im.convert("L")).astype(np.float32) / 255
    l = np.clip(l / max(np.percentile(l, 98), 0.2), 0, 1); m = np.median(l); l = l ** np.clip(np.log(0.42) / np.log(np.clip(m, 0.05, 0.95)), 0.5, 1.3)
    r = floor + (255 - floor) * l
    return Image.fromarray(np.clip(np.dstack([r, r * 0.02, r * 0.14]), 0, 255).astype(np.uint8))
P = dict(night=(.5, .5, 135), capitol=(.5, .5, 125), trump=(.5, .4, 120), trump2=(.5, .4, 120), nasa=(.6, .35, 125), port=(.5, .35, 110), refinery=(.5, .5, 115), tanks=(.5, .5, 115),
         trumppodium=(.45, .4, 120),
         dark0=(.5, .5, 120), dark1=(.5, .5, 120), hospital=(.5, .5, 120), yard1=(.5, 0, 120), yard2=(.5, 0, 120), f35=(.5, .8, 120),
         drone1=(.4, .5, 120), drone2=(.6, .6, 120), drone3=(.5, .5, 120), drone4=(.5, .5, 120), embassy=(.5, .5, 120))
for n, (cx, cy, fl) in P.items():
    f = next((f"assets/src/{n}.{e}" for e in ("jpg", "png", "gif") if os.path.exists(f"assets/src/{n}.{e}")), None)
    if not f: print("missing", n); continue
    grade(ImageOps.fit(Image.open(f).convert("RGB"), (1920, 1080), Image.LANCZOS, centering=(cx, cy)), fl).save(f"hf/assets/broll/{n}_hi.jpg", quality=90)
