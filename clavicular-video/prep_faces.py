"""Person plates in the look of the reference videos (studied frame by frame):
serious face, hard key light from one side (the far half of the face falls to near black), natural skin
tones under red light (white shirt turns pink), soft cut-out edge; a silhouette version of the same plate;
a tight close-up (eyes ~40 % down, half the face in shadow) for the headline cards.
Sources: see CREDITS.txt."""
import cv2, numpy as np
from PIL import Image
from rembg import remove, new_session

W, H = 1920, 1080
import os
sess = new_session(os.environ.get("CUT_MODEL", "u2net_human_seg"))   # finer hair edges than u2net_human_seg
FACE = {"c25": (742, 130, 238, 260), "c26": (755, 235, 310, 370), "c27": (280, 480, 490, 560),
        "c30": (400, 330, 480, 600), "c31": (290, 270, 540, 620), "c32": (440, 80, 170, 210),
        "c28p": (638, 440, 254, 300), "c29l": (300, 440, 480, 560)}   # x, y, w, h by hand
TINT = np.array([1.0, 0.40, 0.56])
# name: source, head width on screen (px), head centre x, head top y, key light from the left (+1) / right (-1)
PEOPLE = {n: (n + ".jpg", 400, 450, 140, 1) for n in FACE}
GAIN = {"c25": 1.35, "c26": 1.15, "c27": 1.4, "c30": 1.2, "c31": 1.3, "c32": 1.5}   # dark photos: lift before lighting
PEOPLE["c27"] = ("c27.jpg", 380, 450, 230, 1); PEOPLE["c30"] = ("c30.jpg", 380, 450, 230, 1); PEOPLE["c31"] = ("c31.jpg", 390, 450, 200, 1)
PEOPLE["c28p"] = ("c28p.jpg", 280, 460, 170, 1); PEOPLE["c29l"] = ("c29l.jpg", 380, 450, 220, 1)
PEOPLE["c26"] = ("c26.jpg", 300, 470, 130, 1); PEOPLE["c25"] = ("c25.jpg", 300, 460, 130, 1); PEOPLE["c32"] = ("c32.jpg", 260, 460, 130, 1)


def relight(rgb, a, fx0, fx1, fy0, fh, side):
    """Grade measured on the reference frames (refs r01/r04, frames.py pick + per-bin medians):
    red channel = photo luminance ** 1.8 (median person pixel R 25-50, p90 ~110, white shirt ~240);
    green = 0.52 R, blue = 0.78 R in the highlights, both crushed towards 0 in the shadows
    (R 37 -> G 9 / B 15, R 112 -> G 51 / B 76, R 212 -> G 110 / B 166)."""
    rgb = cv2.bilateralFilter(np.clip(rgb, 0, 255).astype(np.float32), 9, 28, 7) / 255.0   # smooth portrait skin, edges stay sharp
    # colour is kept (refs: warm red skin, lavender-pink white shirt, bluish suits): every channel of the photo is lit
    # by the same red light; gains from the measured white shirt (R 240 / G 118 / B 175 -> 1 : 0.49 : 0.73)
    y = (np.arange(H)[:, None] - fy0) / fh
    body = np.clip(1.0 - 0.9 * np.clip(y - 1.1, 0, 3), 0.22, 1.0)[..., None]
    lin = np.clip(0.74 * rgb * body, 0, 1) ** 1.8
    R = 255 * lin[..., 0]
    G = 255 * lin[..., 1] * 0.49
    B = 255 * lin[..., 2] * 0.73
    return np.dstack([R, G, B])


def darken(img):
    """Dark state measured on the same person lit vs dark (r01 F426/F444, F336/F324): p90 R 100-125 -> ~20,
    p99 151 -> 58: the face keeps a faint readable rim, it is never a flat black cut-out."""
    R = np.maximum(img[..., 0], 1)
    k = 0.34 * (R / 255.0) ** 0.75
    return img * k[..., None]


import sys
CLIP_R = {}   # cut everything this many face-widths right of the face's left edge
ONLY = sys.argv[1:]
for name, (src, headw, hcx, htop, side) in PEOPLE.items():
    if ONLY and name not in ONLY:
        continue
    im = Image.open(f"assets/src/{src}").convert("RGB")
    g = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2GRAY)
    x, y, fw, fh = FACE[name]
    cut = np.array(remove(im, session=sess)).astype(np.float32)
    al = cut[..., 3] / 255
    solid = (al > 0.45).astype(np.uint8); solid[-1] = 1   # fill holes inside the person (white phone, black shirt)
    inv = np.pad(1 - solid, 1, constant_values=1); inv[-1] = 0; ff = inv.copy(); cv2.floodFill(ff, None, (0, 0), 0)
    al = np.maximum(al, cv2.dilate(ff[1:-1, 1:-1], np.ones((13, 13), np.uint8)).astype(np.float32) * (al > 0.1))
    al = np.maximum(al, ff[1:-1, 1:-1].astype(np.float32))
    n, lab, st, _ = cv2.connectedComponentsWithStats((al > 0.2).astype(np.uint8))
    keep = lab[y + fh // 2, x + fw // 2] or 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])   # the face's blob, not other people
    al *= cv2.dilate((lab == keep).astype(np.uint8), np.ones((9, 9), np.uint8))
    if name in CLIP_R: al[:, int(x + fw * CLIP_R[name]):] = 0   # someone else stands to the right
    al = np.clip((al - 0.45) / 0.35, 0, 1)                                          # drop half-transparent background
    ih0, iw0 = al.shape
    ramp = np.ones(iw0, np.float32); m = max(8, int(iw0 * 0.08))
    ramp[:m] = np.linspace(0, 1, m); ramp[-m:] = np.linspace(1, 0, m)
    touch = (al[:, :3].mean() > 0.05, al[:, -3:].mean() > 0.05)   # fade only where the person runs into the photo's own edge
    if touch[0]: al[:, :m] *= ramp[:m]
    if touch[1]: al[:, -m:] *= ramp[-m:]
    al = cv2.GaussianBlur(cv2.erode(al, np.ones((5, 5), np.uint8)), (0, 0), 1.6)   # soft edge, no halo
    rgb = np.clip(cut[..., :3] * GAIN.get(name, 1), 0, 255)

    def place(scale, cx, cy):   # face centre -> (cx, cy) at this scale
        M = np.float32([[scale, 0, cx - (x + fw / 2) * scale], [0, scale, cy - (y + fh / 2) * scale]])
        warp = lambda arr: cv2.warpAffine(arr, M, (W, H), flags=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC, borderValue=0)
        return warp(rgb), warp(al), M

    s = headw / fw
    ih = al.shape[0]
    while (htop + fh * s * 0.62) + (ih - (y + fh / 2)) * s < H + 4:   # the photo must reach the frame bottom
        s *= 1.03
    P, A, M = place(s, hcx, htop + fh * s * 0.62)
    np.save(f"hf/assets/people/{name}_M.npy", M)   # photo -> plate, used by prep_evil.py
    fx0, fy0 = M[0, 2] + x * s, M[1, 2] + y * s
    if False:  # palantir-only fix (karp stray strand)   # a stray strand of the photo's background beside the ear (left of the face, ear to chin)
        A = A.copy(); A[int(fy0 + 0.55 * fh * s):int(fy0 + 1.1 * fh * s), :int(fx0 + 0.04 * fw * s)] = 0
    lit = relight(P, A, fx0, fx0 + fw * s, fy0, fh * s, side)
    dark = darken(lit)
    for tag, img in (("lit", lit), ("dark", dark)):
        Image.fromarray(np.dstack([np.clip(img, 0, 255), 255 * A]).astype(np.uint8), "RGBA").save(f"hf/assets/people/{name}_{tag}.png", optimize=True)
    # close-up: face ~900 px wide, centred at x 520, eyes ~40 % down
    s2 = 900 / fw
    P2, A2, M2 = place(s2, 520, 0.40 * H + fh * s2 * 0.12)
    gx0, gy0 = M2[0, 2] + x * s2, M2[1, 2] + y * s2
    cu = relight(P2, A2, gx0 - 0.1 * fw * s2, gx0 + 0.95 * fw * s2, gy0, fh * s2, side)
    Image.fromarray(np.dstack([np.clip(cu, 0, 255), 255 * A2]).astype(np.uint8), "RGBA").save(f"hf/assets/people/{name}_cu.png", optimize=True)
    print(name, "face", x, y, fw, fh)
