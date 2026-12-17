"""Villain look for the person plates (user): the person nearly black but still readable, the eyes glowing red.
Reads hf/assets/people/{who}_lit.png (placed plate from prep_faces.py), writes {who}_evil_bg.jpg / {who}_evil_cut.jpg."""
import sys
import cv2, numpy as np
from PIL import Image, ImageOps, ImageFilter

RED = (233, 0, 28)
fc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
ec = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_eye_tree_eyeglasses.xml")


def eyes_of(rgb):
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    g = cv2.equalizeHist(g)
    x, y, w, h = max(fc.detectMultiScale(g, 1.1, 5, minSize=(120, 120)), key=lambda f: f[2] * f[3])
    roi = g[y:y + int(h * 0.55), x:x + w]
    es = [e for e in ec.detectMultiScale(roi, 1.05, 4, minSize=(w // 10, w // 10)) if e[2] < w * 0.4]
    es = sorted(es, key=lambda e: e[2] * e[3], reverse=True)[:2]
    if len(es) == 2 and abs(es[0][0] - es[1][0]) > w * 0.2:
        pts = [(x + ex + ew / 2, y + ey + eh / 2) for ex, ey, ew, eh in es]
    else:   # fallback: typical eye positions in the face box
        pts = [(x + 0.31 * w, y + 0.40 * h), (x + 0.69 * w, y + 0.40 * h)]
    return pts, w


def glow_layer(size, pts, fw):
    W, H = size
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    core = np.zeros((H, W), np.float32)
    halo = np.zeros((H, W), np.float32)
    for cx, cy in pts:
        d2 = (xx - cx) ** 2 + ((yy - cy) * 1.6) ** 2
        core = np.maximum(core, np.exp(-d2 / (2 * (fw * 0.035) ** 2)))
        halo = np.maximum(halo, np.exp(-d2 / (2 * (fw * 0.11) ** 2)))
    return core, halo


def evil(who, darkness=0.26):
    lit = Image.open(f"hf/assets/people/{who}_lit.png").convert("RGBA")
    rgb = np.asarray(lit.convert("RGB")).astype(np.float32)
    a = np.asarray(lit.getchannel("A")).astype(np.float32) / 255
    pts, fw = eyes_of(np.asarray(lit.convert("RGB")))
    lum = rgb.mean(axis=2) / 255
    m = a > 0.5
    lo, hi = np.percentile(lum[m], 2), np.percentile(lum[m], 99)
    lum = np.clip((lum - lo) / (hi - lo), 0, 1)   # the relit plate is very dark: stretch it first
    v = 14 + 120 * lum ** 1.1          # dark, but the face still reads
    dark = np.dstack([v * 0.62, v * 0.10, v * 0.12])
    core, halo = glow_layer(lit.size, pts, fw)
    out = dark.copy()
    out[..., 0] = out[..., 0] + 255 * halo * 0.85
    out[..., 1] = out[..., 1] + 30 * halo * 0.4
    out = out * (1 - core[..., None]) + np.array([255, 70, 60]) * core[..., None]
    out = np.clip(out, 0, 255)
    plate = Image.fromarray(np.dstack([out, 255 * a]).astype(np.uint8), "RGBA")
    # outer glow outside the head too (light bleeds past the edge of the face)
    bleed = Image.fromarray((np.clip(halo * 0.5, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))
    for tag, base in (("cut", Image.new("RGB", lit.size, RED)), ("bg", None)):
        if base is None:
            ph = ImageOps.fit(Image.open("assets/src/stage.jpg").convert("RGB"), lit.size, Image.LANCZOS, centering=(0.5, 0.3)).filter(ImageFilter.GaussianBlur(28))
            l2 = np.asarray(ph.convert("L")).astype(np.float32) / 255
            r = 60 + 120 * l2
            base = Image.fromarray(np.clip(np.dstack([r, r * 0.02, r * 0.12]), 0, 255).astype(np.uint8))
        img = base.convert("RGBA")
        img.alpha_composite(plate)
        img = Image.composite(Image.new("RGBA", lit.size, (255, 40, 40, 255)), img, bleed.point(lambda p: p // 3))
        img.convert("RGB").save(f"hf/assets/people/{who}_evil_{tag}.jpg", quality=92)
    print(who, "eyes", [(round(px), round(py)) for px, py in pts], "face w", fw)


for who in sys.argv[1:]:
    evil(who)
