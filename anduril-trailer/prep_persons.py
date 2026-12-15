"""Person shots for the reference grammar: on every beat the person flips between
'with background' (darker, a blurred conference stage behind them; their own photo would show them twice) and 'cut out on plain red' (brighter)."""
import numpy as np
from PIL import Image, ImageOps, ImageFilter
RED = (233, 0, 28)
for who, src in [("luckey", "luckey"), ("luckey_b", "luckey_b"), ("karp", "karp")]:
    plate = Image.open(f"hf/assets/people/{who}_lit.png").convert("RGBA")
    dark = Image.open(f"hf/assets/people/{who}_dark.png").convert("RGBA")
    ph = ImageOps.fit(Image.open("assets/src/stage.jpg").convert("RGB"), (1920, 1080), Image.LANCZOS, centering=(0.5, 0.3))
    ph = ph.filter(ImageFilter.GaussianBlur(28))
    lum = np.asarray(ph.convert("L")).astype(np.float32) / 255
    r = 60 + 120 * lum   # darker than the plain stage, like the reference's wide shots
    bg = Image.fromarray(np.clip(np.dstack([r, r * 0.02, r * 0.12]), 0, 255).astype(np.uint8)).convert("RGBA")
    dim = plate.copy(); a = dim.getchannel("A")
    dim = Image.eval(dim.convert("RGB"), lambda v: int(v * 0.62)).convert("RGBA"); dim.putalpha(a)
    bg.alpha_composite(dim)   # the lit plate, dimmed: the face stays readable (reference wide shots)
    bg.convert("RGB").save(f"hf/assets/people/{who}_bg.jpg", quality=90)
    cut = Image.new("RGBA", (1920, 1080), RED + (255,)); cut.alpha_composite(plate)
    cut.convert("RGB").save(f"hf/assets/people/{who}_cut.jpg", quality=90)
print("ok")
