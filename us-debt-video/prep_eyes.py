"""Eye close-up strips (as in the newer t4ctix videos): horizontal bands 1920x360 and vertical columns 640x1080.

Faces are found with OpenCV's Haar cascade; the eye line sits ~0.37 of the face box down.
Sources: official portraits (public domain); hi-res copies in assets/hires where available, else the cutouts.
"""
import os
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "hf", "assets", "eyes")
PEOPLE = ["reagan", "clinton", "bush", "obama", "mullen", "trump", "biden"]
fc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")


def load(name):
    hp = os.path.join(HERE, "assets", "hires", name + ".jpg")
    if os.path.exists(hp):
        return Image.open(hp).convert("RGB")
    im = Image.open(os.path.join(HERE, "assets", name + ".png")).convert("RGBA")
    bg = Image.new("RGBA", im.size, (0, 0, 0, 255))
    return Image.alpha_composite(bg, im).convert("RGB")


def grade(im):
    lum = np.asarray(im.convert("L")).astype(np.float32) / 255
    lum = np.clip((lum - 0.03) / 0.9, 0, 1)
    r = 6 + 165 * lum ** 1.25
    rgb = np.stack([r, r * 0.26, r * 0.34], -1)
    h, w = lum.shape
    xx = np.linspace(-1, 1, w)[None, :]
    yy = np.linspace(-1, 1, h)[:, None]
    vig = 1 - 0.45 * np.clip(np.abs(xx) ** 2.2, 0, 1) - 0.15 * yy ** 2
    return Image.fromarray(np.clip(rgb * vig[..., None], 0, 255).astype(np.uint8))


def crop(im, cx, cy, w, h, size):
    box = (int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))
    return grade(im.crop(box).resize(size, Image.LANCZOS))


os.makedirs(OUT, exist_ok=True)
for n in PEOPLE:
    im = load(n)
    g = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2GRAY)
    faces = fc.detectMultiScale(g, 1.1, 6, minSize=(g.shape[1] // 6, g.shape[1] // 6))
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    ey = y + 0.37 * h
    # horizontal: three eye strips (unchanged look): one eye + temple, both eyes, the other eye
    bands = [  # (centre x, centre y, crop width)
        (x + 0.36 * w, ey + 0.03 * h, 1.15 * w),
        (x + 0.50 * w, ey + 0.02 * h, 1.55 * w),
        (x + 0.64 * w, ey + 0.03 * h, 1.15 * w),
    ]
    for k, (cx, cy, bw) in enumerate(bands):
        crop(im, cx, cy, bw * 1952 / 1920, bw * 360 / 1920, (1952, 360)).save(os.path.join(OUT, f"{n}_h{k}.jpg"), quality=90)
    # vertical: ONE face, graded once, cut into three columns (left side, middle, right side)
    # so the seams match; each column is 32 px wider than its box so it can drift sideways
    cw = 0.56 * w                      # vertical: left side, middle, right side
    full = crop(im, x + 0.5 * w, ey + 0.30 * w, 3 * cw * 1952 / 1920, cw * 1080 / 640, (1952, 1080))
    for k in range(3):
        full.crop((k * 640, 0, k * 640 + 672, 1080)).save(os.path.join(OUT, f"{n}_v{k}.jpg"), quality=90)
    print(n, im.size, "face", x, y, w, h)
