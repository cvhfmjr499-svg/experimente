"""TikTok covers 1080x1920: red, two Bebas lines, person below. The profile grid shows only the middle 3:4 part
(y 240-1680), so title and face stay inside it with some margin."""
from PIL import Image, ImageDraw, ImageFont
RED, INK, W, H = (233, 0, 28), (16, 0, 7), 1080, 1920
F = "hf/assets/fonts/BebasNeue.ttf"
def font(t, width): return ImageFont.truetype(F, int(200 * width / ImageFont.truetype(F, 200).getlength(t)))
# file, plate, crop box in the 1920x1080 plate, x offset
for n, src, box, x in (("1", "c27_evil", (0, 0, 982, 1080), 45), ("2", "c25_evil", (0, 0, 982, 1080), 0), ("3", "c30", (20, 0, 835, 990), 0)):
    im = Image.new("RGB", (W, H), RED); d = ImageDraw.Draw(im)
    p = Image.open(f"hf/assets/people/{src}_cut.jpg").convert("RGB").crop(box)
    im.paste(p.resize((1080, round(p.height * 1080 / p.width)), Image.LANCZOS), (x, H - round(p.height * 1080 / p.width)))
    d.text((W / 2, 400), "CLAVICULAR", font=font("CLAVICULAR", 700), fill=INK, anchor="mm")
    d.text((W / 2, 565), "AT ANY COST", font=font("AT ANY COST", 460), fill=INK, anchor="mm")
    im.save(f"cover_{n}.png")
