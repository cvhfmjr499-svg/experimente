"""Grunge-Uebergang: 6 bis 7 Bilder um den Schnitt, Schwarz-Weiss, steile Kurve, Korn 30 Prozent ohne Farbe, Deckkraft 0 - 100 - 0.
bild = grunge(bild, d)   bild: BGR float32 0..1, d = Bildnummer minus Bildnummer des Schnitts (0 = erstes Bild der neuen Szene, liegt auf dem Schlag)
Vor dem Schnitt (d < 0) die alte Szene hineingeben, ab 0 die neue. Es wird nichts ineinander geblendet, der Schnitt bleibt hart.
Test: python3 grunge.py alt.jpg neu.jpg bogen.jpg"""
import sys, cv2, numpy as np
from scipy.interpolate import PchipInterpolator
X = [0, .15, .251, .368, .40, .469, .52, .626, .69, 1.]; Y = [0, .056, .16, .506, .673, .857, .876, .837, .825, 1.]
KURVE = PchipInterpolator(X, Y)(np.linspace(0, 1, 1025)).astype(np.float32)
STAERKE = {30: {-3: .2, -2: .5, -1: .88, 0: 1., 1: .72, 2: .42, 3: .16}, 24: {-2: .35, -1: .85, 0: 1., 1: .65, 2: .25}}      # je Bildrate
grau = lambda b: b @ np.float32([.114, .587, .299])
def grunge(bild, d, fps=30, korn=1.):
    s = STAERKE[fps].get(d, 0)
    if not s: return bild
    H, W = bild.shape[:2]; n = np.random.default_rng(900 + d).uniform(-.30, .30, (H * 2 // 3, W * 2 // 3)).astype(np.float32); n = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    k = np.clip(bild + n * korn * (.25 + .75 * np.clip(grau(bild)[..., None] * 3, 0, 1)), 0, 1); g = KURVE[(k * 1024).astype(int)]
    return bild * (1 - s) + grau(g)[..., None] * s
if __name__ == "__main__":
    a, b = (cv2.resize(cv2.imread(p), (1620, 1080)).astype(np.float32) / 255 for p in sys.argv[1:3])
    cv2.imwrite(sys.argv[3], np.hstack([cv2.resize(grunge(a if d < 0 else b, d), (324, 216)) for d in range(-4, 5)]) * 255)
