"""Logos as dark ink on the red stage (as in the reference): dark where the logo is dark, transparent where it is light.
Sources (Wikimedia Commons): Palantir wordmark; seals of the CIA, U.S. Army, ICE and Department of Defense (U.S. government works)."""
import numpy as np
from PIL import Image
INK = (20, 0, 10)
for n in ["palantir_logo", "cia", "army", "ice", "dod"]:
    im = Image.open(f"assets/src/{n}.png").convert("RGBA")
    a = np.asarray(im).astype(np.float32) / 255
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    alpha = a[..., 3] * np.clip((1 - lum) * 1.35, 0, 1) ** 0.8
    out = np.dstack([np.full_like(lum, c) for c in INK] + [alpha * 255])
    Image.fromarray(out.astype(np.uint8), "RGBA").save(f"hf/assets/logos/{n}.png", optimize=True)
print("ok")
