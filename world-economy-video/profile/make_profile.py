"""Profile pictures for the @ck channel in the video's look: red stage, black Bebas CK."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

S = 1080
INK = (20, 0, 10)
FONT = "hf/assets/fonts/BebasNeue.ttf"

def stage():
    y, x = np.mgrid[0:S, 0:S] / S
    d = np.sqrt((x - 0.5) ** 2 + (y - 0.45) ** 2)
    k = np.clip(1 - d * 0.55, 0, 1)[..., None]
    c = np.array([226, 0, 31]) * k + np.array([150, 0, 20]) * (1 - k)
    return Image.fromarray(c.astype(np.uint8), "RGB")

def text(im, s, size, cy):
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, size)
    l, t, r, b = d.textbbox((0, 0), s, font=f)
    d.text(((S - (r - l)) / 2 - l, cy - (b - t) / 2 - t), s, font=f, fill=INK)

# 1: CK alone
a = stage(); text(a, "CK", 760, 540); a.save("profile/ck_profile.png")

# 2: CK behind the Earth (globe from the video, rising from the bottom)
b = stage(); text(b, "CK", 640, 430)
g = Image.open("hf/assets/people/globe_card.png").resize((760, 760), Image.LANCZOS)
b.paste(g, ((S - 760) // 2, 620), g); b.save("profile/ck_profile_globe.png")

# preview with TikTok's round crop
prev = Image.new("RGB", (2 * S + 60, S), (30, 30, 30))
m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).ellipse((0, 0, S, S), fill=255)
for i, im in enumerate((a, b)):
    prev.paste(im, (i * (S + 60), 0), m)
prev.resize((prev.width // 2, S // 2)).save("/tmp/claude-0/s/062210089051/scratchpad/profile_preview.png")
