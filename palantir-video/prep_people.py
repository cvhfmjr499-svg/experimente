"""Person plates (lit/dark, red) and eye strips for the Palantir video.
Plates: rembg cut-out, head top at TOP, body centred at CX in a 1920x1080 plate (same tone curve as the earlier videos).
Eyes: three horizontal bands (1952x360) and one face cut into three columns (672x1080), red graded.
Sources: assets/src/thiel.jpg (Gage Skidmore, CC BY-SA 2.0), assets/src/karp.jpg (UK Government, OGL / CC BY 2.0)."""
import os, cv2, numpy as np
from PIL import Image
from rembg import remove, new_session

PEOPLE = {"thiel": (0.0, 0.0, 1.0, 0.62), "karp": (0.0, 0.0, 1.0, 0.75)}   # crop to head and shoulders
# more camera angles of the same people (plates only): crop, key light from the left (+1) or right (-1)
ANGLES = {"thiel_34": ((0.22, 0.0, 0.78, 0.80), -1), "karp_34": ((0.08, 0.0, 0.66, 1.0), -1),
          "karp_side": ((0.30, 0.05, 0.50, 0.40), -1)}
if os.environ.get("ONLY"):
    PEOPLE = {}
TOP, CX = 150, 700
sess = new_session("u2net_human_seg")
fc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
os.makedirs("hf/assets/people", exist_ok=True); os.makedirs("hf/assets/eyes", exist_ok=True)

def grade(im):
    lum = np.asarray(im.convert("L")).astype(np.float32) / 255
    lum = np.clip((lum - 0.03) / 0.9, 0, 1)
    r = 6 + 165 * lum ** 1.25
    rgb = np.stack([r, r * 0.26, r * 0.34], -1)
    h, w = lum.shape
    xx = np.linspace(-1, 1, w)[None, :]; yy = np.linspace(-1, 1, h)[:, None]
    vig = 1 - 0.45 * np.clip(np.abs(xx) ** 2.2, 0, 1) - 0.15 * yy ** 2
    return Image.fromarray(np.clip(rgb * vig[..., None], 0, 255).astype(np.uint8))

def crop(im, cx, cy, w, h, size):
    return grade(im.crop((int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))).resize(size, Image.LANCZOS))

def plates(name, x0, y0, x1, y1, light=1):
    src = Image.open(f"assets/src/{name}.jpg").convert("RGB")
    W, H = src.size
    im = src.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))
    a = np.array(remove(im, session=sess)).astype(np.float32)
    n, lab, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 40).astype(np.uint8))
    big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    a[..., 3] *= cv2.dilate((lab == big).astype(np.uint8), np.ones((9, 9), np.uint8))
    ys, xs = np.where(a[..., 3] > 40)
    a = a[ys.min():, xs.min():xs.max() + 1]
    h, w = a.shape[:2]
    s = (1080 - TOP) / h
    img = Image.fromarray(a.astype(np.uint8), "RGBA").resize((max(1, round(w * s)), 1080 - TOP), Image.LANCZOS)
    plate = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    plate.paste(img, (CX - img.width // 2, TOP), img)
    p = np.array(plate).astype(np.float32)
    lum = (0.299 * p[..., 0] + 0.587 * p[..., 1] + 0.114 * p[..., 2]) / 255
    r = 3 + 92 * lum ** 1.55
    # key light from the left: full on the near cheek, ~25 % on the far side, so the face reads in 3D
    bx0, bx1 = CX - img.width // 2, CX + img.width // 2
    xx = (np.arange(1920)[None, :] - bx0) / max(1, bx1 - bx0)
    side = np.clip(1.8 - 2.3 * (xx if light > 0 else 1 - xx), 0.08, 1.8)
    # red-lit studio look (references): shadows near black, skin deep magenta, whites pink-lavender
    v = np.clip(lum ** 1.45 * side * 0.55, 0, 1)
    lit = np.dstack([245 * np.clip(1.4 * v, 0, 1), 150 * v ** 2.2, 200 * v ** 1.5, p[..., 3]])
    dark = np.dstack([r * 0.158, r * 0.158 * 0.19, r * 0.158 * 0.26, p[..., 3]])
    Image.fromarray(np.clip(lit + 0.5, 0, 255).astype(np.uint8), "RGBA").save(f"hf/assets/people/{name}_lit.png", optimize=True)
    Image.fromarray(np.clip(dark + 0.5, 0, 255).astype(np.uint8), "RGBA").save(f"hf/assets/people/{name}_dark.png", optimize=True)
    return src, W, H


for name, (x0, y0, x1, y1) in list(PEOPLE.items()) + [(k, v[0]) for k, v in ANGLES.items()]:
    light = ANGLES[name][1] if name in ANGLES else 1
    src, W, H = plates(name, x0, y0, x1, y1, light)
    if name in ANGLES:
        print(name, "plate"); continue
    # extreme close-up (reference: a face fills the right side, cut by the frame edge, lit from one side)
    cutfull = Image.fromarray(np.array(remove(src, session=sess)), "RGBA")
    g0 = cv2.cvtColor(np.asarray(src), cv2.COLOR_RGB2GRAY)
    f0 = fc.detectMultiScale(g0, 1.1, 6, minSize=(g0.shape[1] // 6, g0.shape[1] // 6))
    fx, fy, fw0, fh0 = max(f0, key=lambda f: f[2] * f[3])
    k = 820 / fw0                          # face ~820 px wide (reference: head fills the left half)
    big = cutfull.resize((round(W * k), round(H * k)), Image.LANCZOS)
    cu = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    cx_, cy_ = (fx + fw0 * 0.5) * k, (fy + fh0 * 0.45) * k
    cu.paste(big, (int(470 - cx_), int(600 - cy_)), big)
    q = np.array(cu).astype(np.float32)
    lq = (0.299 * q[..., 0] + 0.587 * q[..., 1] + 0.114 * q[..., 2]) / 255
    xx = np.arange(1920)[None, :] / 1920
    fl = (470 - 410) / 1920                                     # left edge of the face
    sideq = np.clip(1.8 - 4.0 * (xx - fl), 0.06, 1.8)          # light from the left, deep shadow on the right
    vq = np.clip(lq ** 1.4 * sideq * 0.6, 0, 1)
    Image.fromarray(np.clip(np.dstack([245 * np.clip(1.4 * vq, 0, 1), 150 * vq ** 2.2, 200 * vq ** 1.5, q[..., 3]]), 0, 255).astype(np.uint8), "RGBA").save(f"hf/assets/people/{name}_cu.png", optimize=True)
    # eyes from the full photo
    g = cv2.cvtColor(np.asarray(src), cv2.COLOR_RGB2GRAY)
    faces = fc.detectMultiScale(g, 1.1, 6, minSize=(g.shape[1] // 6, g.shape[1] // 6))
    x, y, fw, fh = max(faces, key=lambda f: f[2] * f[3])
    ey = y + 0.37 * fh
    for k, (cx, cy, bw) in enumerate([(x + 0.36 * fw, ey + 0.03 * fh, 1.15 * fw), (x + 0.5 * fw, ey + 0.02 * fh, 1.55 * fw), (x + 0.64 * fw, ey + 0.03 * fh, 1.15 * fw)]):
        crop(src, cx, cy, bw * 1952 / 1920, bw * 360 / 1920, (1952, 360)).save(f"hf/assets/eyes/{name}_h{k}.jpg", quality=90)
    cw = 0.56 * fw
    full = crop(src, x + 0.5 * fw, ey + 0.30 * fw, 3 * cw * 1952 / 1920, cw * 1080 / 640, (1952, 1080))
    for k in range(3):
        full.crop((k * 640, 0, k * 640 + 672, 1080)).save(f"hf/assets/eyes/{name}_v{k}.jpg", quality=90)
    print(name, "face", x, y, fw, fh)
