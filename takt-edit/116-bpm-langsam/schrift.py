"""Handschrift, die sich selbst schreibt (Trim Paths, Roughen Edges, Posterize Time aus After Effects nachgebaut).
Schrift: Nothing You Could Do. Jeder Buchstabe wird auf seine Mittellinie gebracht, der Reihe nach abgefahren und im Takt der gesungenen Woerter gezeichnet."""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt, label
FONT = '/mnt/skills/examples/canvas-design/canvas-fonts/NothingYouCouldDo-Regular.ttf'
N8 = [(-1, 0), (0, 1), (1, 0), (0, -1), (-1, 1), (1, 1), (1, -1), (-1, -1)]

def duenn(m):                        # Mittellinie (Zhang-Suen)
    b = np.pad(m.astype(np.uint8), 1)
    while True:
        weg = 0
        for s in (0, 1):
            P = [np.roll(b, (-dy, -dx), (0, 1)) for dy, dx in ((-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1))]
            n = sum(p.astype(int) for p in P); a = sum(((P[i] == 0) & (P[(i + 1) % 8] == 1)).astype(int) for i in range(8))
            c = (P[0] * P[2] * P[4] == 0) & (P[2] * P[4] * P[6] == 0) if s == 0 else (P[0] * P[2] * P[6] == 0) & (P[0] * P[4] * P[6] == 0)
            k = (b == 1) & (n >= 2) & (n <= 6) & (a == 1) & c; b[k] = 0; weg += k.sum()
        if not weg: return b[1:-1, 1:-1].astype(bool)

def weg(sk):                         # die Mittellinie wie mit einem Stift abfahren: geradeaus an Kreuzungen, dann der naechste offene Strich
    p = {tuple(q) for q in np.argwhere(sk)}; R = {}; t = 0.; nb = lambda q: [(q[0] + a, q[1] + b) for a, b in N8 if (q[0] + a, q[1] + b) in p and (q[0] + a, q[1] + b) not in R]
    ort = None
    while len(R) < len(p):
        offen = [q for q in p if q not in R]
        if ort is None: enden = [q for q in offen if len(nb(q)) == 1] or offen; q = min(enden, key=lambda q: q[1] + .35 * q[0])
        else:
            enden = [q for q in offen if len(nb(q)) <= 1] or offen; q = min(enden, key=lambda q: np.hypot(q[0] - ort[0], q[1] - ort[1])); t += 3
        spur = [q]; R[q] = t
        while True:
            k = nb(q)
            if not k: break
            if len(spur) > 3: a = spur[-min(8, len(spur))]; v = np.array([q[0] - a[0], q[1] - a[1]], float); v /= np.linalg.norm(v) + 1e-6; k.sort(key=lambda z: -((z[0] - q[0]) * v[0] + (z[1] - q[1]) * v[1]) / np.hypot(z[0] - q[0], z[1] - q[1]))
            z = k[0]; t += np.hypot(z[0] - q[0], z[1] - q[1]); q = z; R[q] = t; spur.append(q)
        ort = q
    return R, max(t, 1.)

_c = {}
def buchstabe(c, g, dick):           # Maske und Zeitkarte (0..1, wann der Stift dort ist) eines Buchstabens
    if (c, g, dick) in _c: return _c[c, g, dick]
    f = ImageFont.truetype(FONT, g); m = Image.new('L', (g * 2, g * 2)); ImageDraw.Draw(m).text((g // 2, int(g * 1.3)), c, font=f, fill=255, anchor='ls'); m = np.asarray(m) > 110
    l, n = label(m, np.ones((3, 3))); T = np.zeros(m.shape, np.float32); D = np.full(m.shape, 1e9); ges = 0; teile = []
    for i in sorted(range(1, n + 1), key=lambda i: -(l == i).sum()):
        if (l == i).sum() < g * .06: continue
        R, t = weg(duenn(l == i)); teile.append((R, ges, t)); ges += t + 4
    sk = np.zeros(m.shape, bool); tk = np.zeros(m.shape, np.float32)
    for R, a, t in teile:
        for q, z in R.items(): sk[q] = 1; tk[q] = (a + z) / ges
    d, ix = distance_transform_edt(~sk, return_indices=True); _c[c, g, dick] = (d.astype(np.float32), tk[ix[0], ix[1]], f.getlength(c) * (.84 if c == 'k' else 1)); return _c[c, g, dick]

_r = {}
def rauschen(n, H, W):               # weiches Rauschen fuer die rauen Kanten, wechselt alle paar Bilder
    if n not in _r:
        if len(_r) > 4: _r.pop(next(iter(_r)))
        r = np.random.default_rng(40 + n); z = cv2.resize(r.normal(0, 1, (H // 9, W // 9)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * .75 + cv2.resize(r.normal(0, 1, (H // 4, W // 4)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * .5; _r[n] = z
    return _r[n]

def breite(txt, g, sp): return sum(buchstabe(c, g, 0)[2] * sp if c != ' ' else g * .38 for c in txt)

def maske(H, W, worte, t, g, cx, cy, dick, ende, sp=1.06):
    """worte = [(Wort, Beginn s, Schreibdauer s)], t = Zeit, ende = ab hier wischt sich die Schrift vom Anfang her weg (0,17 s)"""
    txt = ' '.join(w[0] for w in worte); D = np.full((H, W), 99., np.float32); x = cx - breite(txt, g, sp) / 2; y0 = int(cy - g * 1.3 + g * .28)
    ALLE = sum(len(w[0]) for w in worte); nr = 0; stufe = int(t * 12)          # Kanten springen 12-mal in der Sekunde (Posterize Time)
    for w, a, dau in worte:
        n = len(w)
        for i, c in enumerate(w):
            d, tk, adv = buchstabe(c, g, 0)
            if t >= a - 1e-6:       # mehrere Buchstaben entstehen gleichzeitig, schneller Anfang, weiches Ende
                l = dau / (1 + .45 * (n - 1)); u = np.clip((t - a + 1 / 30 - i * .45 * l) / l, 0, 1); u = 1 - (1 - u) ** 2.2
                v = np.clip((t - ende) / .17 * 1.6 - nr / max(ALLE - 1, 1) * .6, 0, 1)
                if u > 0 and v < 1:
                    s = np.where((tk <= u) & (tk >= v), d, 99.).astype(np.float32); X = int(round(x - g // 2)); h, b = s.shape
                    ya, yb, xa, xb = max(0, y0), min(H, y0 + h), max(0, X), min(W, X + b); D[ya:yb, xa:xb] = np.minimum(D[ya:yb, xa:xb], s[ya - y0:yb - y0, xa - X:xb - X])
            x += adv * sp; nr += 1
        x += g * .38
    if D.min() > 50: return None
    r = dick + rauschen(stufe, H, W) * dick * .24; return np.clip(r - cv2.GaussianBlur(D, (0, 0), .8) + .5, 0, 1)

def zeichne(i, m, farbe=(.09, .045, .86)):      # deckendes Rot, dahinter ein weicher dunkler Schatten, damit es ueberall lesbar ist
    if m is None: return i
    s = cv2.GaussianBlur(m, (0, 0), 14); s = np.clip(s * 1.9 + .8 * cv2.GaussianBlur(cv2.resize(m, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), 9).repeat(4, 0).repeat(4, 1)[:m.shape[0], :m.shape[1]], 0, .68)[..., None]; k = m[..., None]; hell = 1 + .10 * np.clip(cv2.GaussianBlur(m, (0, 0), 3) - .6, 0, 1)[..., None]
    return i * (1 - s) * (1 - k) + k * np.float32(farbe) * hell
