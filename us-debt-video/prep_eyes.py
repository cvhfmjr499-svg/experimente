"""Eye close-up strips (as in the newer t4ctix videos): horizontal bands 1920x270 and vertical columns 480x1080.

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
    bands = [  # (centre x, centre y, crop width)
        (x + 0.50 * w, ey + 0.02 * h, 1.10 * w),   # both eyes
        (x + 0.33 * w, ey + 0.025 * h, 0.75 * w),  # one eye, close
        (x + 0.67 * w, ey + 0.025 * h, 0.75 * w),  # the other eye
        (x + 0.50 * w, ey + 0.30 * h, 1.10 * w),  # nose / mouth
    ]
    for k, (cx, cy, cw) in enumerate(bands):
        crop(im, cx, cy, cw, cw * 270 / 1920, (1920, 270)).save(os.path.join(OUT, f"{n}_h{k}.jpg"), quality=90)
    for k, fx in enumerate((0.22, 0.42, 0.62, 0.82)):
        cw = 0.36 * w
        crop(im, x + fx * w, ey + 0.08 * w, cw, cw * 2.25, (480, 1080)).save(os.path.join(OUT, f"{n}_v{k}.jpg"), quality=90)
    print(n, im.size, "face", x, y, w, h)
