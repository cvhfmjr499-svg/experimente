"""Leuchtende Pfingstrosen: python3 leuchten.py standbild 3 9  |  python3 leuchten.py film aus.mp4"""
import math, os, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
import numba as nb
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, zoom as resize
from film import glyphs, W, H, FPS, FRAMES, CW, CH, SUB, GW, GH, HERE
from modell import GOLDEN, TAU, mix, normalize, rgb, smoothstep

LETTER = ""        # z. B. "F" fuer einen Buchstaben unter der Pflanze
DOWN = 0 if LETTER else 135
WORDS = ["peony{}petal[]", "leaf()stem{}", "smoke~~"]
LOOP = 11.0
BASE = np.array([560.0, 1420.0])
S = 1.0 / SUB


def ease(a, b, t):
    return float(smoothstep(a, b, t))


# ---------- Ebenen: jede Form wird durchsichtig ueber die vorigen gelegt ----------
@nb.njit(cache=True, fastmath=True)
def lay(px, py, col, alpha, img, kind, which, tmp, cnt):
    """Punkte (px,py) mitteln und als durchsichtige Schicht auf img legen."""
    h, w = cnt.shape
    x0, x1, y0, y1 = w, 0, h, 0
    for i in range(px.size):
        x, y = int(px[i]), int(py[i])
        if x < 0 or y < 0 or x >= w - 1 or y >= h - 1:
            continue
        for yy in (y, y + 1):
            for xx in (x, x + 1):
                if cnt[yy, xx] == 0:
                    tmp[yy, xx, 0] = tmp[yy, xx, 1] = tmp[yy, xx, 2] = tmp[yy, xx, 3] = 0
                cnt[yy, xx] += 1
                tmp[yy, xx, 0] += col[i, 0]; tmp[yy, xx, 1] += col[i, 1]
                tmp[yy, xx, 2] += col[i, 2]; tmp[yy, xx, 3] += alpha[i]
        x0 = min(x0, x); x1 = max(x1, x + 2); y0 = min(y0, y); y1 = max(y1, y + 2)
    for y in range(y0, y1):
        for x in range(x0, x1):
            n = cnt[y, x]
            if n > 0:
                a = tmp[y, x, 3] / n
                for c in range(3):
                    img[y, x, c] = img[y, x, c] * (1 - a) + tmp[y, x, c] / n
                if a > .2:
                    kind[y, x] = which
                cnt[y, x] = 0


class Canvas:
    def __init__(self):
        self.img = np.zeros((GH, GW, 3), np.float32)
        self.kind = np.full((GH, GW), 2, np.int32)
        self.tmp = np.zeros((GH, GW, 4), np.float32)
        self.cnt = np.zeros((GH, GW), np.int32)

    def add(self, x, y, col, alpha, which):
        x, y, alpha = np.broadcast_arrays(x, y, alpha)
        lay((x * S).ravel().astype(np.float32), ((y + DOWN) * S).ravel().astype(np.float32),
            col.reshape(-1, 3).astype(np.float32), alpha.ravel().astype(np.float32),
            self.img, self.kind, which, self.tmp, self.cnt)


# ---------- Pfingstrose ----------
# Kranz: Anzahl, Laenge, Breite, Winkel zu (unten, oben), Winkel offen (unten, oben)
RINGS = [
    (8, 1.02, 0.56, (34, -38), (86, 58)),
    (8, 0.90, 0.50, (30, -44), (74, 26)),
    (8, 0.72, 0.42, (26, -50), (60, 0)),
    (7, 0.55, 0.34, (22, -56), (46, -20)),
]


class Peony:
    def __init__(self, seed, axis, size, light, deep):
        rng = np.random.default_rng(seed)
        axis = normalize(np.array(axis, float))
        a = normalize(np.cross([0.0, 1.0, 0.05], axis))
        self.R = np.stack([a, axis, np.cross(a, axis)], 1)
        self.size, self.light, self.deep = size, light, deep
        self.petals = []
        for ring, (n, reach, width, shut, wide) in enumerate(RINGS):
            for k in range(n):
                phi = TAU * (k + 0.5 * (ring % 2)) / n + rng.normal(0, 0.09) + ring * 0.2
                p = dict(ring=ring, phi=phi, reach=reach * rng.uniform(0.93, 1.06), width=width * rng.uniform(0.93, 1.08),
                         shut=np.radians(shut), wide=np.radians(wide) + math.radians(rng.normal(0, 5)),
                         wave=rng.uniform(0, TAU, 5), delay=0.05 * ring + rng.uniform(0, 0.05))
                p["paint"] = self.paint(p)
                p["z"] = self.shape(p, 1.0)[2][60:].mean()
                self.petals.append(p)
        self.petals.sort(key=lambda p: p["z"])

    def grid(self, p):
        n = int(150 * p["reach"] * max(0.6, self.size / 330))
        m = int(230 * p["width"] * max(0.6, self.size / 330))
        return np.linspace(0.02, 1, max(n, 70))[:, None], np.linspace(-1, 1, max(m, 60))[None]

    def outline(self, p, s, u):
        w = p["width"] * np.sin(np.pi * (0.05 + 0.84 * s ** 0.9)) ** 0.62          # breit und rund
        length = p["reach"] * (1 - 0.10 * u ** 2 - 0.17 * u ** 6 + 0.028 * np.sin(4 * u + p["wave"][0])
                               + 0.014 * np.sin(9 * u + p["wave"][1]) - 0.05 * np.exp(-((u - 0.1) / 0.16) ** 2))
        return w, length

    def shape(self, p, bloom):
        s, u = self.grid(p)
        b = np.clip((bloom - p["delay"]) / (1 - p["delay"]), 0, 1)
        lo, hi = mix(p["shut"], p["wide"], b)
        w, length = self.outline(p, s, u)
        ang = mix(lo, hi, s ** 0.9)
        run = np.cumsum(np.sin(ang), 0) / len(s)
        rise = np.cumsum(np.cos(ang), 0) / len(s)
        cup = 0.34 * p["width"] * u ** 2 * np.sin(np.pi * s * 0.8)
        ruf = (np.sin(5 * u + p["wave"][2]) + 0.5 * np.sin(11 * u + p["wave"][3])) * 0.026 * s ** 3
        out = 0.04 + run * length - cup * np.cos(ang) + ruf
        up = rise * length + cup * np.sin(ang)
        side = u * w * mix(0.72, 1.0, b)
        c, d = math.cos(p["phi"]), math.sin(p["phi"])
        pos = np.stack(np.broadcast_arrays(out * c - side * d, up, out * d + side * c), 0)
        return np.tensordot(self.R, pos, 1)

    def paint(self, p):
        s, u = self.grid(p)
        w, length = self.outline(p, s, u)
        edge = np.minimum((1 - np.abs(u)) * w, (1 - s) * length)
        edge = np.where(s < 0.25, np.maximum(edge, 0.10 * (1 - s * 4)), edge)
        rim = np.exp(-(edge / 0.020) ** 2)
        soft = np.exp(-(edge / 0.085) ** 1.3)
        veins = np.clip(np.sin(u * 17 + 0.7 * np.sin(5 * s + p["wave"][4])), 0, 1) ** 7 * smoothstep(0.1, 0.4, s) * (1 - 0.55 * s)
        throat = 1 - smoothstep(0.05, 0.45, s)
        lilac = 0.5 + 0.5 * np.sin(4 * s + 3 * u + p["wave"][2])
        body = mix(self.deep, self.light, np.clip(0.18 + 0.38 * s + 0.40 * soft, 0, 1)[..., None])
        body = mix(body, rgb((176, 120, 232)), (0.26 * lilac * s)[..., None])
        col = body * (0.26 + 0.24 * s)[..., None]
        col = col + (veins * 0.20)[..., None] * rgb((255, 178, 214)) + (throat * 0.30)[..., None] * rgb((255, 214, 206))
        col = col + (soft * 0.13)[..., None] * rgb((236, 130, 200))
        return col, rim, s, u

    def draw(self, cv, xy, scale, bloom, glow, phase, roll=0.0):
        cr, sr = math.cos(roll), math.sin(roll)
        r = self.size * scale
        gold_done = False
        for i, p in enumerate(self.petals):
            if not gold_done and i >= len(self.petals) * 0.60:                    # Mitte liegt vor den hinteren Blaettern
                self.stamens(cv, xy, r, bloom, glow, cr, sr); gold_done = True
            X, Y, Z = self.shape(p, bloom)
            x, y = X * cr - Y * sr, X * sr + Y * cr
            col, rim, s, u = p["paint"]
            sheen = np.clip(np.sin(3.2 * s + 1.4 * u + p["phi"] * 2 - phase * 2), 0, 1) ** 5
            c = col * (0.92 + 0.55 * sheen)[..., None] + rim[..., None] * rgb((255, 226, 240)) * 0.98
            a = np.clip(0.66 + 0.32 * rim, 0, 0.98)
            shade = 0.72 + 0.28 * np.clip(0.5 + Z * 1.1, 0, 1)
            cv.add(xy[0] + r * x, xy[1] - r * y, c * (glow * shade)[..., None], a, 0)

    def stamens(self, cv, xy, r, bloom, glow, cr, sr):
        k = ease(0.45, 0.95, bloom)
        if k <= 0:
            return
        n = 70
        q = np.sqrt((np.arange(n) + 0.5) / n)[:, None]
        phi, tilt = GOLDEN * np.arange(n)[:, None], 0.10 + 0.80 * q * k
        t = np.linspace(0.05, 1, 60)[None]
        l = 0.40 * k * (0.9 + 0.1 * np.sin(np.arange(n) * 7.3))[:, None] * t
        pos = np.stack([np.sin(tilt) * np.cos(phi) * l, np.cos(tilt) * l + 0.02, np.sin(tilt) * np.sin(phi) * l])
        X, Y, _ = np.tensordot(self.R, pos, 1)
        x, y = X * cr - Y * sr, X * sr + Y * cr
        tip = smoothstep(0.80, 0.90, t) * np.ones_like(x)
        c = mix(rgb((196, 150, 110)) * 0.6, rgb((255, 208, 112)) * 1.15, tip[..., None]) * glow
        for dx in (-1.6, 1.6):
            for dy in (-1.6, 1.6):
                cv.add(xy[0] + r * x + dx * tip * 1.6, xy[1] - r * y + dy * tip * 1.6, c, 0.45 + 0.45 * tip, 0)


# ---------- Stiele, Laub, feine Halme ----------
def bend(x, y, phase):
    """Leichtes Wiegen, oben staerker als unten."""
    h = np.clip((BASE[1] - y) / 1100, 0, 1.2)
    return x + 26 * h ** 1.5 * math.sin(phase) + 7 * h * np.sin(2 * phase + y / 260), y + 5 * h * math.sin(phase + 0.9)


def curve(a, b, c, t):
    a, b, c = (np.array(v, float) for v in (a, b, c))
    p = (1 - t)[:, None] ** 2 * a + 2 * ((1 - t) * t)[:, None] * b + t[:, None] ** 2 * c
    return p, normalize(2 * (1 - t)[:, None] * (b - a) + 2 * t[:, None] * (c - b))


FADE = lambda y: 1 - smoothstep(1270, 1420, y)


def stem(cv, a, b, c, wide, grown, phase, light=1.0):
    if grown <= 0:
        return
    t = np.linspace(0, grown, 520)
    p, d = curve(a, b, c, t)
    v = np.linspace(-1, 1, 14)[None]
    taper = (wide * (1 - 0.35 * t) * np.minimum(1, (grown - t) * 14 + 0.15))[:, None]
    x, y = p[:, :1] - d[:, 1:] * v * taper, p[:, 1:] + d[:, :1] * v * taper
    f = FADE(y)
    x, y = bend(x, y, phase)
    rim = np.abs(v) ** 4
    col = mix(rgb((70, 104, 62)), rgb((206, 236, 178)), (0.15 + 0.75 * rim + 0.2 * np.sin(p[:, 1:] / 9) ** 8)[..., None]) * light
    cv.add(x, y, col * f[..., None], 0.80 * f, 1)


def leaflet(cv, base, ang, length, width, grown, phase, light=1.0):
    if grown <= 0:
        return
    length, width = length * grown, width * (0.35 + 0.65 * grown)
    s, v = np.linspace(0, 1, 170)[:, None], np.linspace(-1, 1, 50)[None]
    w = width * np.sin(np.pi * s ** 0.80) ** 0.9
    k = ang + 0.40 * s * (1 if math.cos(ang) < 0 else -1) * -0.6
    cx, cy = np.cumsum(np.cos(k), 0) / 170 * length, np.cumsum(np.sin(k), 0) / 170 * length
    x, y = base[0] + cx - np.sin(k) * v * w, base[1] - cy - np.cos(k) * v * w
    f = FADE(y)
    x, y = bend(x, y, phase)
    edge = (1 - np.abs(v)) * w
    rim = np.exp(-(edge / 4.2) ** 2)
    rib = np.exp(-(v * w / 3.0) ** 2)
    side = np.clip(np.sin(24 * (s - 0.45 * np.abs(v))), 0, 1) ** 14 * 0.5
    col = mix(rgb((26, 62, 36)), rgb((96, 150, 80)), np.clip(0.2 + 0.4 * s + 0.4 * side, 0, 1)[..., None])
    col = col * 0.52 + (rim * 0.60 + rib * 0.45)[..., None] * rgb((190, 236, 170))
    cv.add(x, y, col * (f * light)[..., None], (0.72 + 0.2 * rim) * f, 1)


def leaf(cv, base, ang, size, grown, phase, light=1.0):
    """Pfingstrosenblatt: drei lange Fiedern an einem Punkt."""
    for off, k in ((0.62, 0.62), (-0.62, 0.62), (0.0, 1.0)):
        leaflet(cv, base, ang + off, size * k, size * 0.17 * k, grown, phase, light)


# ---------- Rauch ----------
@lru_cache(1)
def fields():
    rng = np.random.default_rng(21)
    h, w = GH // 3, GW // 2

    def noise(sy, sx):
        f = gaussian_filter(rng.normal(size=(h, w)), (sy, sx), mode="reflect")
        return (f - f.mean()) / f.std()
    yy, xx = np.mgrid[0:h, 0:w]
    return [noise(13, 10), noise(24, 11), noise(17, 12), noise(9, 7), noise(17, 17), noise(34, 30)], yy * CH - DOWN, xx * CW


def smoke(t, phase):
    (n0, n1, q1, q2, g1, g2), y, x = fields()
    c, s = math.cos(phase), math.sin(phase)
    a = 2.7 * n0 + 0.95 * (q1 * c + q2 * s) - phase + y / 170
    b = 3.0 * n1 + 0.8 * (q2 * c - q1 * s) - 2 * phase + y / 120
    wave = 0.5 + 0.5 * np.cos(a)
    gate = smoothstep(-0.5, 0.9, g1 + 0.6 * np.cos(phase + 2 * g2))
    veil = gate * smoothstep(0.45, 0.95, wave)
    line = (0.25 + 0.75 * gate) * np.exp(-((wave - 0.50) / 0.075) ** 2)
    wisp = (0.2 + 0.8 * veil) * (0.5 + 0.5 * np.cos(b)) ** 9
    far = np.hypot((x - 540) / 520, (y - 780) / 800)
    rise = np.hypot((x - 540) / 640, (y - 1330) / 1250)
    mask = smoothstep(0.0, 0.25, 1.35 * ease(0.7, 3.8, t) - rise) * (1 - smoothstep(0.86, 1.22, far)) * (0.55 + 0.45 * smoothstep(0.1, 0.6, far))
    v = (0.46 * veil + 0.42 * line + 0.55 * wisp + 0.04) * mask
    return v[..., None] * mix(rgb((156, 72, 96)), rgb((236, 168, 176)), np.clip(line * 0.7 + wisp * 0.4, 0, 1)[..., None])


# ---------- Aufbau der Pflanze ----------
@lru_cache(1)
def plant():
    pink = (rgb((240, 92, 150)), rgb((140, 26, 80)))
    return [Peony(3, (0.10, 0.50, 0.86), 335, *pink), Peony(8, (-0.42, 0.42, 0.80), 268, *pink),
            Peony(5, (0.34, 0.93, 0.16), 200, *pink)]


TOP_STEM = (BASE, (600, 960), (572, 560))
LEFT_STEM = ((556, 1330), (500, 1130), (322, 985))
BUD_STEM = ((566, 1330), (640, 1120), (842, 905))


def stems_leaves(cv, t, phase, front):
    g = ease(0.1, 1.8, t)
    if not front:
        rng = np.random.default_rng(4)
        for k in range(44):                                                      # feine leuchtende Halme
            a = rng.uniform(-1, 1)
            tip = (560 + a * 430 + rng.normal(0, 25), 1330 - (1 - 0.55 * abs(a)) * rng.uniform(260, 620))
            stem(cv, (558 + a * 24, 1400), (560 + a * 130, 1180), tip, 1.8, ease(0.3 + 0.012 * k, 2.0 + 0.015 * k, t), phase, 0.62)
        leaf(cv, (588, 800), 0.62, 270, ease(1.5, 2.8, t), phase, 0.85)
        stem(cv, *BUD_STEM, 11, ease(0.3, 1.65, t), phase)
        stem(cv, *TOP_STEM, 17, g, phase)
        stem(cv, *LEFT_STEM, 13, ease(0.2, 1.25, t), phase)
        return
    leaf(cv, (590, 1210), 0.62, 300, ease(0.8, 2.3, t), phase, 0.95)
    leaf(cv, (536, 1230), 2.62, 290, ease(0.9, 2.4, t), phase, 0.95)
    leaflet(cv, (575, 1290), 0.22, 270, 34, ease(1.0, 2.5, t), phase, 0.8)
    leaflet(cv, (548, 1300), 2.95, 230, 30, ease(1.1, 2.6, t), phase, 0.7)


# Bluete: (Stiel, Knospe erscheint ab, Aufbluehen von bis, Endoeffnung)
SHOW = [(TOP_STEM, 1.75, 2.35, 4.3, 1.0), (LEFT_STEM, 1.15, 1.65, 3.5, 1.0), (BUD_STEM, 1.6, 2.0, 3.8, 0.10)]


def draw(t):
    phase = TAU * t / LOOP
    cv = Canvas()
    fog = smoke(t, phase)
    cv.img[:] = fog.repeat(3, 0).repeat(2, 1)
    stems_leaves(cv, t, phase, False)
    flower(cv, 2, t, phase)
    stems_leaves(cv, t, phase, True)
    for i in (0, 1):
        flower(cv, i, t, phase)
    return cv


def flower(cv, i, t, phase):
    line, born, a, b, most = SHOW[i]
    if t <= born:
        return
    x, y = bend(np.array(float(line[2][0])), np.array(float(line[2][1])), phase)
    bloom = most * ease(a, b, t)
    bloom = bloom * (1 + 0.025 * math.sin(phase + i)) if most == 1 else bloom
    size = 0.22 * ease(born, born + 0.35, t) + 0.78 * ease(born + 0.3, b, t)
    glow = 1 + 0.9 * math.exp(-((t - a - 0.1) / 0.45) ** 2)
    if i > 1:                                                                    # gruene Kelchblaetter der Knospe
        up = math.atan2(-(line[2][1] - line[1][1]), line[2][0] - line[1][0])
    plant()[i].draw(cv, (x, y), size, min(bloom, 1.0), glow, phase, 0.035 * math.sin(phase + 0.9))
    if i > 1:
        r = plant()[i].size * size
        for off in (0.75, -0.75, 0.0):
            leaflet(cv, (float(line[2][0]) - 6 * math.cos(up), float(line[2][1]) + 6 * math.sin(up)), up + off, r * 0.62, r * 0.13, 1.0, phase, 1.0)


@lru_cache(1)
def stars():
    rng = np.random.default_rng(12)
    n = 70
    return np.stack([rng.uniform(40, 1040, n), rng.uniform(90, 1330, n), rng.uniform(0, TAU, n), rng.uniform(15, 34, n), rng.integers(2, 5, n)], 1)


def add_stars(out, t, phase):
    for x, y, p, r, k in stars():
        b = max(0.0, math.sin(phase * k + p)) ** 6 * ease(1.8, 3.6, t)
        if b < 0.03:
            continue
        x, y, n = int(x), int(y) + DOWN, int(r * 1.5)
        d = np.abs(np.arange(-n, n + 1))
        X, Y = np.meshgrid(d, d)
        star = np.exp(-X / (r * 0.30) - Y / 0.9) + np.exp(-Y / (r * 0.30) - X / 0.9) + 0.5 * np.exp(-(X ** 2 + Y ** 2) / 5)
        ya, xa = max(0, y - n), max(0, x - n)
        part = out[ya:y + n + 1, xa:x + n + 1]
        part += (np.clip(star, 0, 1.2) * b)[ya - y + n:, xa - x + n:][:part.shape[0], :part.shape[1], None] * rgb((255, 232, 240))


@lru_cache(1)
def letter():
    k = 3
    im = Image.new("L", (W * k, 500 * k))
    font = ImageFont.truetype(os.path.join(HERE, "schrift", "CormorantGaramond.ttf"), 250 * k)
    font.set_variation_by_axes([600])
    ImageDraw.Draw(im).text((W * k // 2, 250 * k), LETTER, font=font, fill=255, anchor="mm")
    m = np.asarray(im.resize((W, 500), Image.LANCZOS), np.float32) / 255
    ys = np.nonzero(m.max(1) > .1)[0]
    v = np.clip((np.arange(500) - ys[0]) / (ys[-1] - ys[0]), 0, 1)[:, None] * np.ones((1, W))
    return m, gaussian_filter(m, 7), gaussian_filter(m, 32), v


def add_letter(out, t, y0=1290):
    if t < 3.4 or not LETTER:
        return
    m, near, wide, v = letter()
    seen = np.clip((ease(3.4, 5.2, t) * 1.25 - v) / 0.25, 0, 1)
    pulse = 0.85 + 0.15 * math.sin(TAU * t / LOOP * 3)
    part = out[y0:y0 + 500]
    part *= (1 - 0.75 * np.clip(wide * 2.2, 0, 1) * seen)[..., None]
    part += (seen * pulse * (near * 0.55 + wide * 0.8))[..., None] * rgb((255, 84, 150))
    col = mix(rgb((255, 250, 246)), rgb((255, 178, 208)), (v ** 1.3)[..., None])
    a = (m * seen)[..., None]
    part[:] = part * (1 - a) + col * a


def frame(i):
    t = i / FPS
    phase = TAU * t / LOOP
    cv = draw(t)
    rows, cols = GH // 3, GW // 2
    c = cv.img.reshape(rows, 3, cols, 2, 3).mean((1, 3))
    kind = cv.kind.reshape(rows, 3, cols, 2)[:, 1, :, 0]
    text = np.zeros((rows, cols), int)
    cc = np.arange(cols)
    for k, w in enumerate(WORDS):
        codes = np.array([ord(x) for x in w])
        for r in range(rows):
            text[r] = np.where(kind[r] == k, codes[(cc + r * 5) % len(w)], text[r])
    g = glyphs()[text].transpose(0, 2, 1, 3).reshape(rows * CH, cols * CW)[..., None]
    big = c.repeat(CH, 0).repeat(CW, 1)
    out = big * 0.62 + g * (big * 0.85)
    bright = np.clip(c - 0.30, 0, 1.2)                                           # Leuchten
    halo = sum(np.stack([gaussian_filter(bright[..., k], (s, s * 1.5)) for k in range(3)], -1) * w for s, w in ((1.3, .38), (5, .42), (13, .36)))
    halo = np.stack([resize(halo[..., k], (CH, CW), order=1, grid_mode=True, mode="nearest") for k in range(3)], -1)
    out = (out + halo * rgb((255, 176, 216)))[:H].astype(np.float32)
    add_stars(out, t, phase)
    add_letter(out, t)
    out = np.where(out < .7, out, .7 + .3 * (1 - np.exp(-(out - .7) / .3)))
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


def job(i):
    return frame(i).tobytes()


def main():
    plant(); fields(); glyphs()
    with Pool(4) as p:
        if sys.argv[1] == "standbild":
            for s, b in zip(sys.argv[2:], p.imap(job, [round(float(s) * FPS) for s in sys.argv[2:]])):
                Image.frombytes("RGB", (W, H), b).save(os.path.join(os.environ.get("ZIEL", "."), "l_%s.png" % s))
            return
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", sys.argv[2]], stdin=subprocess.PIPE)
        for b in p.imap(job, range(FRAMES), chunksize=2):
            ff.stdin.write(b)
        ff.stdin.close()
        sys.exit(ff.wait())


if __name__ == "__main__":
    main()
