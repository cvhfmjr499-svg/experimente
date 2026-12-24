"""Opener: he stands big in the middle, the title lies in front of his chest (face stays free).
Two states like the other persons: opener_bg (own background, darker) and opener_cut (plain red, brighter)."""
import cv2, numpy as np
from PIL import Image
RED = np.array([233, 0, 28], np.float32); W, H = 1920, 1080
ph = np.asarray(Image.open("assets/src/c31.jpg").convert("RGB")).astype(np.float32) / 255
M = np.load("hf/assets/people/c31_M.npy")
al = np.asarray(Image.open("hf/assets/people/c31_lit.png").getchannel("A")).astype(np.float32) / 255
al = cv2.warpAffine(al, M, (ph.shape[1], ph.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
s = 0.77; T = np.float32([[s, 0, W / 2 - 552 * s], [0, s, 30 - 42 * s]])   # head centre x 552, hair top y 42 in the photo
warp = lambda a, b=cv2.BORDER_REPLICATE: cv2.warpAffine(a, T, (W, H), flags=cv2.INTER_AREA, borderMode=b)
l = warp(ph).mean(axis=2); a = warp(al)[..., None]
y = np.arange(H, dtype=np.float32)[:, None]
low = np.clip((y - 700) / 130, 0, 1)                       # chest lighter: black letters stay readable
def person(gain):
    f = np.clip(l * 1.05, 0, 1) ** 1.5 * 235 * gain
    f = f * (1 - low) + (125 + 90 * np.clip(l, 0, 1)) * gain ** 0.3 * low
    g = 0.42 * (1 - low) + 0.03 * low
    return np.dstack([f, f * g, f * (g + 0.12)])
edge = cv2.GaussianBlur(cv2.dilate(a[..., 0], np.ones((9, 9))), (0, 0), 1.2)[..., None] * (1 - low[..., None] * 0.75)
yy, xx = np.mgrid[0:H, 0:W]; v = np.clip(1.05 - 0.45 * np.hypot((xx - W / 2) / W * 1.4, (yy - H / 2) / H), 0, 1)[..., None]
for tag, base, gain in (("cut", np.zeros((H, W, 3), np.float32) + RED, 1.0), ("bg", RED * v, 0.72)):
    o = base * (1 - edge) + np.array([10, 0, 4]) * edge
    o = o * (1 - a) + person(gain) * a
    Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(f"hf/assets/people/opener_{tag}.jpg", quality=92)
