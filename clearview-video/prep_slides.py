"""Logo slides (black ink on the red stage, max 1100 px wide) and red-duotone b-roll photos, 1920x1080.
Sources in CREDITS.txt."""
import numpy as np
from PIL import Image, ImageOps
RED, INK = (233, 0, 28), (20, 0, 10)
def slide(src, out, knock=False):
    im = Image.open(f"assets/src/{src}").convert("RGBA")
    a = np.asarray(im).astype(np.float32) / 255
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    if knock:   # Gawker: dark serif letters on coloured tiles -> letters solid ink, tiles a faint ink box
        import cv2
        tile = ((a[..., 3] > 0.5) & (lum < 0.95)).astype(np.uint8)
        n, lab = cv2.connectedComponents(tile)
        letter = np.zeros_like(lum)
        for k in range(1, n):
            m = lab == k
            hi = np.percentile(lum[m], 80)            # the tile's own colour
            letter[m] = np.clip((hi - lum[m] - 0.08) * 8, 0, 1)
        alpha = a[..., 3] * np.maximum(letter, 0.22 * (lum < 0.95))
    else:       # anything that is not white becomes ink
        alpha = a[..., 3] * np.clip((0.97 - lum) * 4, 0, 1)
    logo = Image.fromarray(np.dstack([np.full_like(lum, c) for c in INK] + [alpha]) .__mul__(np.array([1, 1, 1, 255])).astype(np.uint8), "RGBA")
    logo = logo.crop(logo.getchannel("A").getbbox())
    s = min(1100 / logo.width, 620 / logo.height); logo = logo.resize((int(logo.width * s), int(logo.height * s)), Image.LANCZOS)
    bg = Image.new("RGBA", (1920, 1080), RED + (255,)); bg.alpha_composite(logo, ((1920 - logo.width) // 2, (1080 - logo.height) // 2))
    bg.convert("RGB").save(f"hf/assets/broll/{out}_hi.jpg", quality=92)
def duo(src, out):
    im = ImageOps.fit(Image.open(f"assets/src/{src}").convert("RGB"), (1920, 1080), Image.LANCZOS)
    lum = np.asarray(im.convert("L")).astype(np.float32) / 255
    r = 90 + 165 * lum
    Image.fromarray(np.clip(np.dstack([r, r * 0.02, r * 0.14]), 0, 255).astype(np.uint8)).save(f"hf/assets/broll/{out}_hi.jpg", quality=90)
for src, out in [("clearview_logo.png", "clearview"), ("nyt_logo.png", "nyt"), ("facebook_logo.png", "facebook"), ("instagram_logo.png", "instagram"), ("youtube_logo.png", "youtube")]:
    slide(src, out)
for src, out in [("facescan.jpg", "facescan"), ("flag_eu.png", "eu"), ("flag_nl.png", "nl"), ("flag_ua.png", "ua")]:
    duo(src, out)
# opener mark: the round lens icon of the Clearview logo, as ink
im = Image.open("assets/src/clearview_logo.png").convert("RGBA").crop((0, 0, 340, 329))
a = np.asarray(im).astype(np.float32) / 255
lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
alpha = a[..., 3] * np.clip((0.97 - lum) * 4, 0, 1)
Image.fromarray(np.dstack([np.full_like(lum, c) for c in INK] + [alpha * 255]).astype(np.uint8), "RGBA").save("hf/assets/logos/clearview_mark.png")
print("ok")
