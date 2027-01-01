"""TikTok covers 1080x1920 from the source films.   python3 cover.py SOURCE_DIR -> cover_1.png (Alex Karp in front of the sign), cover_2.png (eye). The profile grid shows only the middle (y 240-1680): title, sign and face stay inside it."""
import glob, subprocess as sp, sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from rembg import remove, new_session
from plan import Q
W, H = 1080, 1920; CREME = (245, 240, 225)
def bild(c, t): return Image.fromarray(cv2.cvtColor(cv2.imdecode(np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", glob.glob(f"{sys.argv[1]}/{Q[c]}*")[0], "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True).stdout, np.uint8), 1), cv2.COLOR_BGR2RGB))
def zeichen(h):
    s = 4 * h / 494; m = Image.new("L", (round(401 * s), round(494 * s))); d = ImageDraw.Draw(m); p = lambda *q: [v * s for v in q]
    d.ellipse(p(8.5, .7, 392.3, 373.7), fill=255); d.ellipse(p(67.8, 58.4, 333.1, 316.3), fill=0); d.polygon([tuple(p(*q)) for q in ((371.9, 357.3), (400.4, 410.4), (200.4, 493.2), (.4, 410.4), (28.9, 357.3), (200.4, 429.3))], fill=255); return m.resize((round(401 * h / 494), h), Image.LANCZOS)
def titel(c, t, w, y):
    f = lambda z: ImageFont.truetype("schrift/ChakraPetch-Bold.ttf", z); ab = .09; br = lambda g: sum(g.getlength(x) for x in t) + ab * g.size * (len(t) - 1); g = f(int(100 * w / br(f(100)))); m = Image.new("L", (W, H)); d = ImageDraw.Draw(m); x = (W - br(g)) / 2
    for q in t: d.text((x, y), q, font=g, fill=255, anchor="lm"); x += g.getlength(q) + ab * g.size
    s = m.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(9)); c.paste((0, 0, 0), mask=s.point(lambda v: int(v * .85))); c.paste(CREME, mask=m)
def dunkel(c, a, b, st=1.): y = np.clip((np.arange(H) - a) / (b - a), 0, 1); return Image.fromarray((np.asarray(c, np.float32) * (1 - st * (y * y * (3 - 2 * y)))[:, None, None]).astype(np.uint8))
# 1: Alex Karp cut out, black and white on black, the sign above him
im = bild("con", 32.9).crop((480, 0, 1235, 604)); a = np.asarray(remove(im, session=new_session("u2net_human_seg"), only_mask=True), np.float32) / 255; v = np.asarray(im, np.float32) / 255
orange = np.clip((v[..., 0] - v[..., 2] - .30) / .15, 0, 1) * np.clip((v[..., 0] - .55) / .1, 0, 1); rand = 1 - cv2.erode((a > .5).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=16); orange[:, :] *= rand   # orange stage wall left at the edge of the cut-out
a = a * (1 - cv2.dilate(orange, np.ones((5, 5)))); a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3))), (0, 0), 1.2); g = v @ np.float32([.25, .55, .20]); lo, hi = np.percentile(g[a > .9], (3, 99.3)); g = np.clip((g - lo) / (hi - lo), 0, 1); g = g + .35 * g * (1 - g) * (2 * g - 1)
k = 1.75; n = (round(im.width * k), round(im.height * k)); p = Image.fromarray((g[..., None] * np.float32([250, 246, 236])).astype(np.uint8)).resize(n, Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.5, 60, 2)); m = Image.fromarray((a * 255).astype(np.uint8)).resize(n, Image.LANCZOS)
c = Image.new("RGB", (W, H)); c.paste(p, (W // 2 - round(330 * k), 560), m); c = dunkel(c, 1230, 1535); z = zeichen(250); c.paste((255, 255, 255), ((W - z.width) // 2, 290), z); titel(c, "PALANTIR", 860, 1480); c.save("cover_1.png")
# 2: the eye of the opening with the sign and the title
im = bild("home", 2.5); k = H / im.height; im = im.resize((round(im.width * k), H), Image.LANCZOS); x = int(.335 * im.width - W / 2); c = im.crop((x, 0, x + W, H)); c = Image.fromarray((np.asarray(c, np.float32) * .8).astype(np.uint8)); c = dunkel(c, 900, 1750, .75); z = zeichen(260); c.paste((255, 255, 255), ((W - z.width) // 2, 1080), z); titel(c, "PALANTIR", 860, 1480); c.save("cover_2.png")
