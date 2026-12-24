"""TikTok covers 1080x1920: red, two Bebas lines on top, person below (layout of the JP Morgan cover)."""
from PIL import Image, ImageDraw, ImageFont
RED, INK, W, H = (233, 0, 28), (16, 0, 7), 1080, 1920
F = "hf/assets/fonts/BebasNeue.ttf"
def font(t, width): return ImageFont.truetype(F, int(200 * width / ImageFont.truetype(F, 200).getlength(t)))
for n, src, sub, sw in (("1", "c27_evil", "AT ANY COST", 560), ("2", "c25_evil", "AT ANY COST", 560), ("3", "c30", "AT ANY COST", 560)):
    im = Image.new("RGB", (W, H), RED); d = ImageDraw.Draw(im)
    p = Image.open(f"hf/assets/people/{src}_cut.jpg").convert("RGB").crop((0, 0, 900, 1080)).resize((1080, 1296), Image.LANCZOS)
    if src == "c30":   # photo ends right of the shoulder: closer crop so it fills the width
        p = Image.open("hf/assets/people/c30_cut.jpg").convert("RGB").crop((20, 0, 765, 916)).resize((1080, 1328), Image.LANCZOS)
    im.paste(p, (0, H - p.height))
    d.text((W / 2, 290), "CLAVICULAR", font=font("CLAVICULAR", 850), fill=INK, anchor="mm")
    d.text((W / 2, 495), sub, font=font(sub, sw), fill=INK, anchor="mm")
    im.save(f"cover_{n}.png")
