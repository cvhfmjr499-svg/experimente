"""Person plates in the look of the reference videos (studied frame by frame):
serious face, hard key light from one side (the far half of the face falls to near black), natural skin
tones under red light (white shirt turns pink), soft cut-out edge; a silhouette version of the same plate;
a tight close-up (eyes ~40 % down, half the face in shadow) for the headline cards.
Sources: assets/src/thiel_serious.jpg (Gage Skidmore, CC BY-SA 2.0), assets/src/karp.jpg (UK Government, OGL)."""
import cv2, numpy as np
from PIL import Image
from rembg import remove, new_session

W, H = 1920, 1080
sess = new_session("u2net_human_seg")
fc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
TINT = np.array([1.0, 0.40, 0.56])
# name: source, head width on screen (px), head centre x, head top y, key light from the left (+1) / right (-1)
PEOPLE = {"thiel": ("thiel_serious.jpg", 430, 560, 150, 1), "karp": ("karp.jpg", 400, 560, 150, 1)}


def relight(rgb, a, fx0, fx1, fy0, fh, side):
    x = (np.arange(W)[None, :] - fx0) / max(1, fx1 - fx0)
    t = np.clip(x if side > 0 else 1 - x, -0.3, 1.3)
    u = np.clip((t + 0.05) / 0.9, 0, 1)
    key = 1.12 - 1.08 * u * u * (3 - 2 * u)                              # smooth fall-off across the face          # lit cheek -> near black on the far side
    y = (np.arange(H)[:, None] - fy0) / fh
    key = key * np.clip(1.15 - 0.30 * np.clip(y - 1.0, 0, 3), 0.35, 1.15)   # body falls off below the face
    rgb = np.clip(rgb, 0, 255)
    grey = rgb.mean(axis=2, keepdims=True)
    rgb = grey + 0.55 * (rgb - grey)                                 # half the colour: lanyards, ties stay quiet
    lin = (rgb / 255.0) ** 1.15
    out = 255 * np.clip(lin * TINT * key[..., None] * 1.25, 0, 1) ** 0.95
    return out


for name, (src, headw, hcx, htop, side) in PEOPLE.items():
    im = Image.open(f"assets/src/{src}").convert("RGB")
    g = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2GRAY)
    x, y, fw, fh = max(fc.detectMultiScale(g, 1.1, 6, minSize=(g.shape[1] // 10,) * 2), key=lambda f: f[2] * f[3])
    cut = np.array(remove(im, session=sess)).astype(np.float32)
    al = cut[..., 3] / 255
    n, lab, st, _ = cv2.connectedComponentsWithStats((al > 0.2).astype(np.uint8))
    al *= cv2.dilate((lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8), np.ones((9, 9), np.uint8))
    al = np.clip((al - 0.45) / 0.35, 0, 1)                                          # drop half-transparent background
    al = cv2.GaussianBlur(cv2.erode(al, np.ones((3, 3), np.uint8)), (0, 0), 1.6)   # soft edge, no halo
    rgb = cut[..., :3]

    def place(scale, cx, cy):   # face centre -> (cx, cy) at this scale
        M = np.float32([[scale, 0, cx - (x + fw / 2) * scale], [0, scale, cy - (y + fh / 2) * scale]])
        warp = lambda arr: cv2.warpAffine(arr, M, (W, H), flags=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC, borderValue=0)
        return warp(rgb), warp(al), M

    s = headw / fw
    ih = al.shape[0]
    while (htop + fh * s * 0.62) + (ih - (y + fh / 2)) * s < H + 4:   # the photo must reach the frame bottom
        s *= 1.03
    P, A, M = place(s, hcx, htop + fh * s * 0.62)
    fx0, fy0 = M[0, 2] + x * s, M[1, 2] + y * s
    lit = relight(P, A, fx0, fx0 + fw * s, fy0, fh * s, side)
    dark = lit * 0.32                    # dimmed, the face stays readable (references), never a black cut-out
    for tag, img in (("lit", lit), ("dark", dark)):
        Image.fromarray(np.dstack([np.clip(img, 0, 255), 255 * A]).astype(np.uint8), "RGBA").save(f"hf/assets/people/{name}_{tag}.png", optimize=True)
    # close-up: face ~900 px wide, centred at x 520, eyes ~40 % down
    s2 = 900 / fw
    P2, A2, M2 = place(s2, 520, 0.40 * H + fh * s2 * 0.12)
    gx0, gy0 = M2[0, 2] + x * s2, M2[1, 2] + y * s2
    cu = relight(P2, A2, gx0 - 0.1 * fw * s2, gx0 + 0.95 * fw * s2, gy0, fh * s2, side)
    Image.fromarray(np.dstack([np.clip(cu, 0, 255), 255 * A2]).astype(np.uint8), "RGBA").save(f"hf/assets/people/{name}_cu.png", optimize=True)
    print(name, "face", x, y, fw, fh)
