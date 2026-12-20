"""Logo slides (black ink on the red stage) and red-duotone photos, 1920x1080. Sources in CREDITS.txt."""
import numpy as np
from PIL import Image, ImageOps
RED, INK = (233, 0, 28), (20, 0, 10)
def slide(src, out):
    im = Image.open(f"assets/src/{src}").convert("RGBA")
    a = np.asarray(im).astype(np.float32) / 255
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    alpha = a[..., 3] * np.clip((0.97 - lum) * 4, 0, 1)
    logo = Image.fromarray((np.dstack([np.full_like(lum, c) for c in INK] + [alpha]) * np.array([1, 1, 1, 255])).astype(np.uint8), "RGBA")
    logo = logo.crop(logo.getchannel("A").getbbox())
    s = min(1100 / logo.width, 520 / logo.height); logo = logo.resize((int(logo.width * s), int(logo.height * s)), Image.LANCZOS)
    bg = Image.new("RGBA", (1920, 1080), RED + (255,)); bg.alpha_composite(logo, ((1920 - logo.width) // 2, 400 - logo.height // 2))
    bg.convert("RGB").save(f"hf/assets/broll/{out}_hi.jpg", quality=92)
def duo(src, out, c=(0.5, 0.5)):
    im = ImageOps.fit(Image.open(f"assets/src/{src}").convert("RGB"), (1920, 1080), Image.LANCZOS, centering=c)
    lum = np.asarray(im.convert("L")).astype(np.float32) / 255
    r = 90 + 165 * lum
    Image.fromarray(np.clip(np.dstack([r, r * 0.02, r * 0.14]), 0, 255).astype(np.uint8)).save(f"hf/assets/broll/{out}_hi.jpg", quality=90)
slide("nasdaq_logo.png", "nasdaq")
for src, out, c in [("nyse.jpg", "nyse", (0.5, 0.35)), ("lehman.jpg", "lehman", (0.5, 0.6)), ("prison.jpg", "prison", (0.5, 0.5)),
                    ("ponzi.jpg", "ponzi", (0.5, 0.2)), ("madoff.jpg", "madoff_duo", (0.5, 0.3)), ("sec_seal.png", "sec", (0.5, 0.5)), ("madoff_arrest.jpg", "arrest", (0.5, 0.5)), ("courthouse.jpg", "court", (0.5, 0.4)), ("wallst.jpg", "wallst", (0.5, 0.5)), ("fbi_seal.png", "fbi", (0.5, 0.45)), ("dollar.jpg", "dollar", (0.5, 0.5))]:
    duo(src, out, c)
print("ok")
# dollar: zoomed on the right half so Washington's portrait sits at the left edge, not behind the titles
im = Image.open("assets/src/dollar.jpg").convert("RGB"); h = 1500; w = int(im.width * h / im.height)
im = im.resize((w, h), Image.LANCZOS).crop((w - 1920, (h - 1080) // 2, w, (h - 1080) // 2 + 1080))
lum = np.asarray(im.convert("L")).astype(np.float32) / 255; r = 90 + 165 * lum
Image.fromarray(np.clip(np.dstack([r, r * 0.02, r * 0.14]), 0, 255).astype(np.uint8)).save("hf/assets/broll/dollar_hi.jpg", quality=90)
