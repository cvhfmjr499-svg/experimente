"""Profile pictures for the ck channel: Bebas CK on a plain, non-red background."""
from PIL import Image, ImageDraw, ImageFont

S = 1080
FONT = "hf/assets/fonts/BebasNeue.ttf"
VARIANTS = {
    "ck_profile_black": ((12, 12, 14), (255, 255, 255)),
    "ck_profile_white": ((255, 255, 255), (12, 12, 14)),
    "ck_profile_blue": ((14, 22, 48), (255, 255, 255)),
}

def make(bg, fg):
    im = Image.new("RGB", (S, S), bg)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 760)
    l, t, r, b = d.textbbox((0, 0), "CK", font=f)
    d.text(((S - (r - l)) / 2 - l, (S - (b - t)) / 2 - t), "CK", font=f, fill=fg)
    return im

ims = []
for name, (bg, fg) in VARIANTS.items():
    im = make(bg, fg); im.save(f"profile/{name}.png"); ims.append(im)

# preview with TikTok's round crop
prev = Image.new("RGB", (3 * S + 120, S), (128, 128, 128))
m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).ellipse((0, 0, S, S), fill=255)
for i, im in enumerate(ims):
    prev.paste(im, (i * (S + 60), 0), m)
prev.resize((prev.width // 3, S // 3)).save("/tmp/claude-0/s/062210089051/scratchpad/profile_preview.png")
