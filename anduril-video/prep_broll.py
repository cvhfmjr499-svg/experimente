"""Photos behind key words: red duotone like the other videos. Sources in CREDITS.txt."""
import numpy as np
from PIL import Image, ImageOps
for n in ["elf", "forge", "army", "uk", "apps"]:
    im = ImageOps.fit(Image.open(f"assets/src/{n}.jpg").convert("RGB"), (1920, 1080), Image.LANCZOS, centering=(0.5, 0.35))
    lum = np.asarray(im.convert("L")).astype(np.float32) / 255
    lo, hi = np.percentile(lum, [2, 98])   # stretch dark photos (forge, phone) to full range
    lum = np.clip((lum - lo) / (hi - lo), 0, 1) ** 0.8
    r = 90 + 165 * lum   # bright like the footage grade, so the black word stays readable
    Image.fromarray(np.clip(np.dstack([r, r * 0.02, r * 0.14]), 0, 255).astype(np.uint8)).save(f"hf/assets/broll/{n}_hi.jpg", quality=90)
print("ok")
