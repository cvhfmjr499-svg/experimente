"""Aura video plates 1920x1080: he stands centred, the title goes over his chest, the face stays free (like the opener of clavicular-video).
Each photo gives {n}_bg.jpg (dark vignette) and {n}_cut.jpg (plain red, brighter). Photos 1, 3 and 4 (c25, c27, c28) have glowing red eyes."""
import cv2, numpy as np
from PIL import Image
from rembg import remove, new_session
RED = np.array([233, 0, 28], np.float32); W, H = 1920, 1080
sess = new_session("u2net_human_seg")
# photo: hair top y, chin y, head centre x, head height on screen
P = {"c25": (20, 410, 854, 520), "c26": (115, 605, 905, 520), "c27": (257, 1054, 535, 670), "c29l": (257, 997, 545, 670),
     "c30": (42, 928, 646, 670), "c31": (42, 928, 552, 682), "c32": (35, 301, 522, 430)}
EYES = {"c25": ((806, 240), (902, 232)), "c27": ((429, 687), (640, 687))}
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1.05 - 0.45 * np.hypot((xx - W / 2) / W * 1.4, (yy - H / 2) / H), 0, 1)[..., None]

def glow(img, pts):
    d = abs(pts[1][0] - pts[0][0]) / 0.42
    core = halo = 0
    for x, y in pts:
        r = (xx - x) ** 2 + ((yy - y) * 1.6) ** 2
        core = np.maximum(core, np.exp(-r / (2 * (d * 0.035) ** 2))); halo = np.maximum(halo, np.exp(-r / (2 * (d * 0.11) ** 2)))
    img = img + halo[..., None] * np.array([215, 12, 0]); c = core[..., None]
    return img * (1 - c) + np.array([255, 70, 60]) * c

def save(n, tag, a): Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f"hf/assets/people/{n}_{tag}.jpg", quality=92)

for n, (top, chin, cx, hh) in P.items():
    im = Image.open(f"assets/src/{n}.jpg").convert("RGB"); al = np.asarray(remove(im, session=sess))[..., 3].astype(np.float32) / 255
    solid = (al > 0.45).astype(np.uint8); solid[-1] = 1
    inv = np.pad(1 - solid, 1, constant_values=1); inv[-1] = 0; cv2.floodFill(inv, None, (0, 0), 0)
    al = np.maximum(al, cv2.dilate(inv[1:-1, 1:-1], np.ones((13, 13), np.uint8)) * (al > 0.1))
    _, lab = cv2.connectedComponents((al > 0.2).astype(np.uint8)); al *= lab == lab[(top + chin) // 2, cx]   # only him
    al = np.clip((al - 0.45) / 0.35, 0, 1); m = int(al.shape[1] * 0.08); r = np.linspace(0, 1, m)
    if al[:, :3].mean() > 0.05: al[:, :m] *= r
    if al[:, -3:].mean() > 0.05: al[:, -m:] *= r[::-1]
    al = cv2.GaussianBlur(cv2.erode(al.astype(np.float32), np.ones((5, 5), np.uint8)), (0, 0), 1.6)
    s = hh / (chin - top); T = np.float32([[s, 0, W / 2 - cx * s], [0, s, 30 - top * s]])
    fl = cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC
    ph = np.asarray(im).astype(np.float32) / 255
    # sides stay empty, the bottom edge runs on
    pad = ((0, 400), (0, 0)); al2 = np.pad(al, pad, mode="edge"); ph2 = np.pad(ph, pad + ((0, 0),), mode="edge")
    l = np.clip(cv2.warpAffine(ph2.mean(axis=2), T, (W, H), flags=fl), 0, 1); a = np.clip(cv2.warpAffine(al2, T, (W, H), flags=fl), 0, 1)[..., None]
    face = l[60:30 + hh, 700:1220][a[60:30 + hh, 700:1220, 0] > 0.8]; lo, hi = np.percentile(face, (3, 97)); l = np.clip((l - lo) / (hi - lo), 0, 1)
    low = np.clip((yy - 690) / 60, 0, 1)
    evil = n in EYES
    def person(g):
        f = (18 + 95 * l ** 1.2) if evil else 235 * (0.04 + 0.96 * l) ** 1.35
        f = f * g * (1 - low) + (178 + 50 * l) * g ** 0.2 * low
        k = (0.16 if evil else 0.42) * (1 - low) + 0.03 * low
        return np.dstack([f, f * k, f * (k + 0.1)])
    edge = cv2.GaussianBlur(cv2.dilate(a[..., 0], np.ones((9, 9))), (0, 0), 1.2)[..., None] * (1 - low[..., None] * 0.75)
    pts = [tuple(T @ np.array([x, y, 1.0])) for x, y in EYES[n]] if evil else None
    for tag, base, g in (("cut", RED * np.ones((H, W, 1), np.float32), 1.0), ("bg", RED * VIG, 0.72)):
        o = base * (1 - edge) + np.array([10, 0, 4]) * edge; o = o * (1 - a) + person(g) * a
        save(n, tag, glow(o, pts) if evil else o)
# photo 4: whole jet cabin (crop above the scribble), eyes glowing
im = Image.open("assets/src/c28.jpg").convert("RGB").crop((0, 192, 1070, 794)).resize((W, H), Image.LANCZOS)
l = np.asarray(im.convert("L")).astype(np.float32) / 255; l = np.clip(l / np.percentile(l, 97), 0, 1)
k = W / 1070; pts = [(510 * k, (457 - 192) * k), (555 * k, (459 - 192) * k)]
low = np.clip((yy - 690) / 60, 0, 1)
for tag, fl, g in (("cut", 35, 1.0), ("bg", 20, 0.75)):
    f = (fl + (240 - fl) * l ** 1.1) * g; f = f * (1 - low) + (172 + 58 * l) * g ** 0.2 * low
    save("c28", tag, glow(np.dstack([f, f * 0.03, f * 0.14]), pts))
print("ok")
