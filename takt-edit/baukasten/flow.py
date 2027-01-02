"""Bausteine aus den Tutorials vom 30.12.: person (nur die Person behaelt Farbe), ruck (Wackeln, dann Einrasten), invert (Negativ).
Alle nehmen d = Bildnummer minus Bildnummer des Schnitts (0 = erstes Bild der neuen Szene, auf dem Schlag). Bilder: BGR float32 0..1.
Vor dem Schnitt die alte Szene hineingeben, ab 0 die neue. Kein Zoom, nichts durchsichtig, kein Ausbrennen ins Weisse.
ruck und invert nach cuba-video/uebergaenge.py (Branch claude/nifty-bohr-j3jx9t), Werte auf 30 Bilder/s."""
import cv2, numpy as np
grau = lambda b: b @ np.float32([.114, .587, .299])
def rand(b, dx, m=130):      # seitlich verschieben, der schmale fehlende Rand wird gespiegelt
    q = cv2.copyMakeBorder(b, 0, 0, m, m, cv2.BORDER_REFLECT_101); return q[:, m - int(dx):m - int(dx) + b.shape[1]]
def zug(b, n):               # seitliche Unschaerfe, n = Laenge als Teil der Breite
    k = int(n * b.shape[1] / 2) | 1
    if k > 2:
        for _ in (0, 1): b = cv2.blur(b, (k, 1), borderType=cv2.BORDER_REFLECT_101)
    return b
def person(b, maske, s, hell=.62):     # maske 0..1, s = Staerke: Hintergrund wird grau und dunkler, die Person bleibt farbig. Je Bild etwa 1, 1, 1, .75, .5, .25
    if not s: return b
    m = cv2.GaussianBlur(maske.astype(np.float32), (0, 0), 1.5)[..., None]; h = np.repeat(grau(b)[..., None], 3, 2) * hell
    return b * (1 - s * (1 - m)) + h * s * (1 - m)
VOR = {-6: (8, .003), -5: (-13, .006), -4: (20, .010), -3: (-34, .022), -2: (58, .09), -1: (88, .18)}
NACH = {0: (-88, .17), 1: (-46, .08), 2: (-21, .030), 3: (-9, .010), 4: (-3, .003)}
def ruck(b, d):              # Wackeln wird staerker, ein dunkleres Bild, dann rastet die neue Szene ein
    if d not in VOR and d not in NACH: return b
    dx, n = (VOR if d < 0 else NACH)[d]; k = b.shape[1] / 1620; x = zug(rand(b, dx * k), n); return x * .8 if d == -1 else x
def invert(b, d):            # Negativ als ein Block (-2..1), zaehlt nur als ein Blitz
    if d not in (-2, -1, 0, 1): return b
    H, W = b.shape[:2]; l = 1 - grau(b); lo, hi = np.percentile(l[::8, ::8], (4, 96)); l = np.clip((l - lo) / max(hi - lo, .2), 0, 1); l = np.clip(l + 1.2 * l * (1 - l) * (2 * l - 1), 0, 1) * .6
    n = cv2.resize(np.random.default_rng(70 + d).normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H)); x = np.repeat(np.clip(l + n * .14 * (.35 + .65 * l), 0, 1)[..., None], 3, 2)
    return zug(np.roll(x, int((.30 if d else -.22) * W), 1), .2) if d in (-1, 0) else x
def stottern(d, hier, vor, tempo):      # Haenger: d = Bilder seit der Silbe. Der laufende Clip springt zurueck (hier), vor, wieder zurueck (je 2 Bilder) und laeuft weiter. Liefert die Stelle im Clip
    return (hier, hier, vor, vor, hier, hier)[d] if d < 6 else hier + (d - 5) * tempo
