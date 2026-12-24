"""Villain look for the person plates (user): the person nearly black but still readable, the eyes glowing red.
Reads hf/assets/people/{who}_lit.png (placed plate from prep_faces.py), writes {who}_evil_bg.jpg / {who}_evil_cut.jpg."""
import sys
import cv2, numpy as np
from PIL import Image, ImageOps, ImageFilter

RED = (233, 0, 28)
# eye centres in the source photo, by hand
EYES = {"c25": ((806, 240), (902, 232)), "c26": ((840, 381), (966, 381)), "c27": ((429, 687), (640, 687)), "c28p": ((720, 614), (810, 618)),
        "c29l": ((448, 633), (653, 643)), "c30": ((487, 539), (701, 542)), "c31": ((434, 510), (670, 522)), "c32": ((470, 181), (540, 180))}


def eyes_of(who):
    M = np.load(f"hf/assets/people/{who}_M.npy")
    pts = [tuple(M @ np.array([x, y, 1.0])) for x, y in EYES[who]]
    return pts, abs(pts[1][0] - pts[0][0]) / 0.42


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
    pts, fw = eyes_of(who)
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
