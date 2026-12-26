"""Uebergaenge nach drei Lernvideos, Bild fuer Bild gemessen. Eigenstaendig, braucht nur numpy und OpenCV.

Bilder sind float32 0..1, Hoehe x Breite x 3. t = Sekunden seit dem Schnitt, c = Bilder bis zum Schnitt (1 = letztes Bild).
Winkel: 0 = Bild laeuft nach rechts, 90 = nach oben, 180 = nach links, 270 = nach unten.

    gleiten      altes Bild ruckt nur im letzten Bild an (ruck), das neue ist fast sofort scharf und rollt weich aus (versatz)
    licht_ab     neue Szene kommt ueberbelichtet, das Licht klingt ab
    schatten     neue Szene kommt aus dem Dunkel, zuerst die Lichter
    abblenden    altes Bild wird in fuenf Bildern schwarz, danach licht_ab
    vorblitz     naechste Szene blitzt kurz auf, dann nochmal die alte, dann der Schnitt

Regeln: im Uebergang nie Bilder aus anderen Szenen, nur die alte und die neue.
Nie zweimal hintereinander dieselbe Art, Richtung wechseln, hoechstens drei Blitze je Sekunde.
Beim Gleiten den echten Rand des Clips nutzen (rund 12 % enger schneiden, von der Seite mit Platz kommen), sonst sieht man Spiegelungen.
"""
import cv2, numpy as np

def rest(t):
    """Anteil des Gleitwegs, der t Sekunden nach dem Schnitt noch fehlt."""
    return .78 * np.exp(-t / .062) + .22 * np.exp(-t / .28)

def versatz(t, winkel, weg=.32):
    """Verschiebung (x, y) der neuen Szene in Anteilen der Bildbreite und Bildhoehe, y nach unten."""
    w = np.radians(winkel); o = -weg * rest(t); return o * np.cos(w), -o * np.sin(w)

def wischen(i, winkel, laenge):
    """Weiche Bewegungsunschaerfe in Laufrichtung, laenge in Pixeln."""
    if laenge < 3: return i
    h, b = i.shape[:2]; w = np.radians(winkel); n = int(np.clip(laenge / 2.2, 7, 130)) | 1; o = np.zeros_like(i); g = 0.
    x, y = np.meshgrid(np.arange(b, dtype=np.float32), np.arange(h, dtype=np.float32)); q = np.clip(i, 0, 1).astype(np.float32) ** 2.2
    for s in np.linspace(-1, 1, n):
        a = float(np.cos(s * np.pi / 2) ** 1.5 + .02); g += a
        o += a * cv2.remap(q, x + np.float32(s * laenge / 2 * np.cos(w)), y - np.float32(s * laenge / 2 * np.sin(w)), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    return np.clip(o / g, 0, 1) ** (1 / 2.2)

def ruck(i, winkel, c):
    """Altes Bild: nur das letzte vor dem Schnitt verwischt."""
    return wischen(i, winkel, i.shape[1] * .13) if c == 1 else i

def gleitschaerfe(i, winkel, t, weg=.32, fps=30):
    """Neues Bild: Unschaerfe passend zur Geschwindigkeit, nach wenigen Bildern scharf."""
    w = np.radians(winkel); mass = abs(np.cos(w)) * i.shape[1] + abs(np.sin(w)) * i.shape[0]
    return wischen(i, winkel, .5 * weg * (rest(max(0, t - .5 / fps)) - rest(t + .5 / fps)) * mass * (2.2 if t < .5 / fps else 1))

def belichtung(t):
    return 1 + 4.4 * np.exp(-t / .10) + 1.1 * np.exp(-t / .32)

def licht_ab(i, t):
    x = np.clip(i, 0, 1) ** 2.2 * belichtung(t); return (x / (1 + x ** 5) ** .2) ** (1 / 2.2)

def schatten(i, t):
    b = .62 * max(0, 1 - t / .42) ** 1.6
    if b < .002: return i
    l = cv2.GaussianBlur(i @ np.float32([.114, .587, .299]), (0, 0), 1.2)[..., None]      # Farbfolge BGR
    return i * np.clip((l - b) / (1 - b), 0, 1) / np.maximum(l, .02) * (1 if t > .05 else .8)

def abblenden(i, c):
    return i * {5: .72, 4: .46, 3: .24, 2: .08, 1: 0.}.get(c, 1.)

def vorblitz(alt, neu, c):
    return neu if c in (4, 3) else alt

if __name__ == '__main__':      # Selbsttest
    r = np.random.default_rng(1); i = cv2.GaussianBlur(r.random((270, 405, 3)).astype(np.float32), (0, 0), 2); i = (i - i.min()) / (i.max() - i.min())
    assert rest(0) == 1 and rest(.5) < .05 and all(rest(a) > rest(a + .03) for a in np.arange(0, 1, .03))
    assert np.allclose(versatz(0, 0, .3), (-.3, 0)) and np.allclose(versatz(0, 90, .3), (0, .3))
    h = [licht_ab(i, t).mean() for t in (0, .1, .3, .6, 1.5)]; assert h == sorted(h, reverse=True) and abs(h[-1] - i.mean()) < .03
    d = [schatten(i, t).mean() for t in (0, .1, .2, .3, .5)]; assert d == sorted(d) and np.allclose(schatten(i, .5), i)
    k = lambda x: cv2.Laplacian(x.mean(2), cv2.CV_32F).var(); assert k(ruck(i, 0, 1)) < .5 * k(i) and ruck(i, 0, 2) is i and k(gleitschaerfe(i, 0, .3)) > .9 * k(i)
    assert abblenden(i, 1).max() == 0 and vorblitz(i, i * 0, 3).max() == 0 and vorblitz(i, i * 0, 2) is i
    for x in (licht_ab(i, 0), schatten(i, 0), ruck(i, 45, 1)): assert x.shape == i.shape and 0 <= x.min() and x.max() <= 1.001
    print('alles in Ordnung')
