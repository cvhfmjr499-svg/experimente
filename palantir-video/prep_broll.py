"""Photos behind key words: bright red duotone like the reference (black to pure red).
Sources: The Pentagon, January 2008 (U.S. DoD, public domain); Wikimedia Foundation servers (Victor Grigas, CC BY-SA 3.0)."""
import numpy as np
from PIL import Image, ImageOps
for n in ["pentagon", "servers", "army_soldiers", "nsa", "police"]:
    im = ImageOps.fit(Image.open(f"assets/src/{n}.jpg").convert("RGB"), (1920, 1080), Image.LANCZOS)
    lum = np.asarray(im.convert("L")).astype(np.float32) / 255
    lum = np.clip((lum - 0.05) / 0.85, 0, 1) ** 0.9
    r = (95 if n == "servers" else 30) + (160 if n == "servers" else 215) * lum
    Image.fromarray(np.clip(np.dstack([r, r * 0.02, r * 0.14]), 0, 255).astype(np.uint8)).save(f"hf/assets/broll/{n}_hi.jpg", quality=90)
print("ok")
