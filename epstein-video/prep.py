"""Images for the Epstein video. Photos stay whole and unmirrored; redactions stay black (black maps to black).
photo: red duotone, whole. full: red duotone, 16:9 crop. cut: person cut out, for titles behind the head."""
import os, sys
import numpy as np
from PIL import Image, ImageOps, ImageFilter
SRC = "assets/src/bilder/%s.jpg"
PHOTOS = "02 08 12 14 15 16 18 21 22 23 26 27 40 41 47 50 51 52 53 54 59 60 63 70 74 76 84 86 87 88 91 93 10".split()
CUTS = ["63", "03", "07"]

def duo(im, floor=12):   # floor: brighter shadows where a black title lies on the photo
    l = np.asarray(im.convert("L")).astype(np.float32) / 255
    if (l > 0.03).any():                       # dark flash photos: lift, but 0 stays 0
        hi = max(np.percentile(l[l > 0.03], 98), 0.25)   # redacted black areas do not count
        l = np.clip(l / hi, 0, 1)
        m = np.median(l[l > 0.03]) if (l > 0.03).any() else 0.5
        l = l ** np.clip(np.log(0.42) / np.log(np.clip(m, 0.05, 0.95)), 0.55, 1.5)
    h = np.clip((l - 0.72) / 0.28, 0, 1) ** 1.3   # highlights go pink, like the lit objects in the references
    r = floor + (255 - floor) * l ** 0.9
    return Image.fromarray(np.clip(np.dstack([r, r * 0.03 + 165 * h, r * 0.11 + 150 * h]), 0, 255).astype(np.uint8))

def photo(n):
    im = Image.open(SRC % n).convert("RGB"); im.thumbnail((1240, 1080), Image.LANCZOS) if im.width > im.height else im.thumbnail((820, 1080), Image.LANCZOS)
    duo(im).save(f"hf/assets/photos/{n}.jpg", quality=91)

def cut(n, sess):
    from rembg import remove
    im = Image.open(SRC % n).convert("RGB"); im.thumbnail((1500, 1500))
    a = remove(im, session=sess).getchannel("A").filter(ImageFilter.GaussianBlur(0.8))
    import cv2
    n_, lab, st, _ = cv2.connectedComponentsWithStats((np.asarray(a) > 90).astype(np.uint8))   # only the person, no stray blobs
    keep = cv2.dilate((lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8), np.ones((5, 5), np.uint8))
    a = Image.fromarray((np.asarray(a) * keep).astype(np.uint8))
    l = np.asarray(im.convert("L")).astype(np.float32) / 255; l = np.clip(l / np.percentile(l[np.asarray(a) > 128], 97), 0, 1) ** 1.15
    c = np.asarray(im).astype(np.float32) / 255
    r = 8 + 215 * l; out = np.dstack([r, r * 0.12 + 60 * l ** 3, r * 0.16 + 60 * l ** 3])
    p = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA"); p.putalpha(a); p = p.crop(a.point(lambda v: 255 * (v > 30)).getbbox())
    big = Image.new("RGBA", (p.width + 16, p.height + 16)); big.paste(p, (8, 8))
    ring = big.getchannel("A").filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1))
    base = Image.new("RGBA", big.size, (10, 0, 4, 0)); base.putalpha(ring); base.alpha_composite(big)
    base.save(f"hf/assets/cut/{n}.png"); print(n, base.size)

if __name__ == "__main__":
    for n in PHOTOS: photo(n)
    for f, c in (("wallst", (0.5, 0.5)), ("courthouse", (0.5, 0.4))):
        duo(ImageOps.fit(Image.open(f"assets/src/{f}.jpg").convert("RGB"), (1920, 1080), Image.LANCZOS, centering=c), 125).save(f"hf/assets/broll/{f}.jpg", quality=90)
    from rembg import new_session
    s = new_session(os.environ.get("CUT_MODEL", "u2net_human_seg"))
    for n in CUTS: cut(n, s)
