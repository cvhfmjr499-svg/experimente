"""TikTok covers 1080x1920 from frames of the edit.   python3 cover.py FRAME_DIR -> cover_1.png (red), cover_2.png (photo). The profile grid shows only the middle (y 240-1680): title and face stay inside it."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from rembg import remove, new_session
D = sys.argv[1]; W, H = 1080, 1920; RED, INK = (233, 0, 28), (16, 0, 7); F = "hf/assets/fonts/BebasNeue.ttf"
def font(t, w): return ImageFont.truetype(F, int(200 * w / ImageFont.truetype(F, 200).getlength(t)))
def titel(im, zeilen, col):
    d = ImageDraw.Draw(im)
    for t, w, y in zeilen: d.text((W / 2, y), t, font=font(t, w), fill=col, anchor="mm")
# 1: red, Trump cut out in the red duotone of the other covers
im = Image.open(f"{D}/cv_991789-220.3.png").convert("RGB").crop((728, 120, 1560, 1080)); a = remove(im, session=new_session("u2net_human_seg"), only_mask=True); al = np.asarray(a.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
g = np.asarray(im.convert("L"), np.float32); lo, hi = np.percentile(g[al > .9], (2, 98)); v = np.clip((g - lo) / (hi - lo), 0, 1) ** 1.15; v = v[..., None]
p = np.float32(INK) * (1 - v) + np.float32((255, 120, 120)) * v * .92; bg = np.full(p.shape, RED, np.float32); o = Image.fromarray(np.clip(p * al[..., None] + bg * (1 - al[..., None]), 0, 255).astype(np.uint8))
s = 1240 / o.height; o = o.resize((round(o.width * s), 1240), Image.LANCZOS); c = Image.new("RGB", (W, H), RED); c.paste(o, ((W - o.width) // 2, H - 1240)); titel(c, [("USA VS CUBA", 800, 400), ("WHAT NOW?", 400, 565)], INK); c.save("cover_1.png")
# 2: the salute in its own colours, sky continued upwards for the title
im = Image.open(f"{D}/cv_984844-72.85.png").convert("RGB"); k = 1.62; im = im.resize((round(1920 * k), round(1080 * k)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2)); x = int(615 * k - W / 2); y0 = 600; q = im.crop((x, 0, x + W, H - y0)); r = np.asarray(q, np.float32)
top = r[:24].mean((0, 1)); step = (r[:12].mean((0, 1)) - r[90:102].mean((0, 1))) / 90; sky = np.stack([np.clip(top + step * (y0 - i) * .35, 0, 255) for i in range(y0)])[:, None].repeat(W, 1) + np.random.default_rng(1).normal(0, 1.2, (y0, W, 1)); f = np.vstack([sky, r]); w = np.linspace(0, 1, 60)[:, None, None]; f[y0:y0 + 60] = r[:60] * w + top * (1 - w)
c = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)); titel(c, [("USA VS CUBA", 860, 420), ("WHAT NOW?", 430, 595)], (211, 0, 42)); c.save("cover_2.png")
