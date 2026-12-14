#!/usr/bin/env python3
"""Erzeugt alle Bildtafeln (plates), Freisteller und Kasten-Overlays fuer den Nachbau.
Rot-Look und Layout sind am Referenzvideo gemessen (siehe analysis/breakdown.json)."""
import json, os, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1024, 576
R = 'assets/raw/'
M = 'assets/mask/'
OUT = 'plates/'
os.makedirs(OUT, exist_ok=True)

# ---------- Rot-Look (gemessen: Hintergrund #E8000F..#E91232, dunkle Nahaufnahmen #420006)
STOPS = [(0.0, (0, 0, 0)), (0.42, (88, 0, 8)), (0.80, (226, 0, 26)), (1.0, (242, 26, 56))]
LUT = np.zeros((256, 3), np.float32)
for i in range(256):
    t = i / 255
    for (a, ca), (b, cb) in zip(STOPS[:-1], STOPS[1:]):
        if a <= t <= b:
            u = (t - a) / (b - a); LUT[i] = [ca[k] + (cb[k] - ca[k]) * u for k in range(3)]
LUT_BGR = LUT[:, ::-1].astype(np.uint8)


def lum(img):
    L = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    lo, hi = np.percentile(L, 1), np.percentile(L, 99)
    return np.clip((L - lo) / max(hi - lo, 1e-3), 0, 1)


def grade(L):
    return LUT_BGR[np.clip(L * 255, 0, 255).astype(np.uint8)]


def red_bg():
    # gemessen: oben links #E91232, unten rechts #E8000F
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = np.clip((xx / W + yy / H) / 2, 0, 1)[..., None]
    a = np.array([50, 18, 233], np.float32); b = np.array([15, 0, 232], np.float32)
    return (a * (1 - t) + b * t).astype(np.uint8)


def dark_bg():
    return np.full((H, W, 3), (6, 0, 66), np.uint8)  # #420006


def load(name):
    img = cv2.imread(R + name + '.jpg')
    m = cv2.imread(M + name + '.png', 0)
    return img, (m.astype(np.float32) / 255 if m is not None else None)


def cover(img, cx=0.5, cy=0.5, zoom=1.0, flip=False):
    """Bildfuellender Ausschnitt um (cx,cy) (Anteile), zoom>1 = naeher."""
    if flip: img = img[:, ::-1]
    h, w = img.shape[:2]
    s = max(W / w, H / h) * zoom
    rw, rh = W / s, H / s
    x0 = np.clip(cx * w - rw / 2, 0, w - rw); y0 = np.clip(cy * h - rh / 2, 0, h - rh)
    M_ = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(img, M_, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def place_cut(img, mask, height, cx, bottom, flip=False):
    """Freigestelltes Motiv: Hoehe des Motivs = height px, Mitte x = cx, Unterkante = bottom."""
    if flip: img, mask = img[:, ::-1], mask[:, ::-1]
    ys, xs = np.nonzero(mask > 0.5)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    s = height / (y1 - y0 + 1)
    tx = cx - (x0 + x1) / 2 * s; ty = bottom - y1 * s
    M_ = np.float32([[s, 0, tx], [0, s, ty]])
    im = cv2.warpAffine(img, M_, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    mk = cv2.warpAffine(mask, M_, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    return im, np.clip(mk, 0, 1)


def comp(fg, a, bg):
    a = a[..., None]
    return (fg.astype(np.float32) * a + bg.astype(np.float32) * (1 - a)).astype(np.uint8)


def variant(img, mode):
    L = lum(img)
    if mode == 'lit':   L = L ** 0.9
    if mode == 'dark':  L = 0.72 * L ** 1.5
    if mode == 'sil':   L = 0.10 * L
    if mode == 'close': L = 0.62 * L ** 1.35
    if mode == 'key':   L = 1 / (1 + np.exp(-(L - 0.55) * 18)) * 0.92  # Himmel rot, Gebaeude schwarz
    return grade(L)


def cut_plate(name, mode, height, cx, bottom=H, flip=False, bg='red'):
    img, m = load(name)
    im, mk = place_cut(img, m, height, cx, bottom, flip)
    fg = variant(im, mode)
    if mode == 'sil': fg = np.full_like(fg, (0, 0, 6))
    back = red_bg() if bg == 'red' else dark_bg()
    return comp(fg, mk, back), mk


def full_plate(name, mode, cx=0.5, cy=0.5, zoom=1.0, flip=False):
    img, _ = load(name)
    return variant(cover(img, cx, cy, zoom, flip), mode)


def save(key, img, mask=None):
    cv2.imwrite(OUT + key + '.png', img)
    if mask is not None:  # Freisteller (fuer Text hinter dem Motiv)
        rgba = np.dstack([img, (mask * 255).astype(np.uint8)])
        cv2.imwrite(OUT + key + '_cut.png', rgba)


def strips(name, order_rows, cx=0.5, cy=0.5, zoom=1.0, base=None):
    pass


if __name__ == '__main__':
    P = {}
    # --- Intro
    P['s000'] = full_plate('bull_head', 'close', cx=0.62, cy=0.42, zoom=1.15, flip=True)
    P['s000'] = cv2.convertScaleAbs(P['s000'], alpha=1.25)  # Motiv rechts, dunkel
    P['s020'] = full_plate('nyse_flag', 'lit', cy=0.45)
    P['s030'] = full_plate('nyse_cols', 'lit', cy=0.5, zoom=1.1)
    # --- Hauptblock Wall Street / Bulle
    P['s040'], _ = cut_plate('bull_front', 'lit', 400, 512, 576)
    P['s050'], _ = cut_plate('bull_front', 'lit', 520, 470, 640)
    P['s060'] = P['s050']
    P['s070'], _ = cut_plate('bull_head', 'sil', 640, 560, 700)
    P['s071'] = full_plate('bull_head', 'close', cx=0.40, cy=0.45, zoom=1.3)
    P['s080'] = full_plate('bull_head', 'close', cx=0.42, cy=0.45, zoom=1.36)
    P['s090'], cut090 = cut_plate('bull_front', 'lit', 400, 512, 576)
    P['s120'], _ = cut_plate('bull_head', 'sil', 520, 250, 640)
    P['s130'] = P['s120']
    P['s140'] = full_plate('bull_side', 'close', cx=0.45, cy=0.40, zoom=1.35)
    P['s150'], _ = cut_plate('bull_side', 'sil', 470, 640, 600, flip=True)
    # Augen-Streifen 1: Gesicht in 4 Streifen a 144 px, Reihenfolge 2,3,1,4 (gemessen)
    wash = full_plate('washington', 'close', cx=0.47, cy=0.33, zoom=2.4)
    rows = {1: (0, 144), 2: (144, 288), 3: (288, 432), 4: (432, 576)}
    cur = P['s150'].copy()
    for key, r in [('s155', 2), ('s160', 3), ('s165', 1), ('s170', 4)]:
        a, b = rows[r]; cur = cur.copy(); cur[a:b] = wash[a:b]
        if key == 's165':  # ab hier wird der Hintergrund dunkel (gemessen F165)
            bgmask = (cur[..., 2] > 150) & (cur[..., 1] < 60)
            cur[bgmask] = (6, 0, 40)
        P[key] = cur.copy()
    # --- Lehman Brothers
    P['s189'], _ = cut_plate('lehman_uk', 'lit', 520, 210, 600)
    P['s209'], _ = cut_plate('lehman_uk', 'dark', 560, 250, 620, flip=True)
    P['s229'], _ = cut_plate('lehman_uk', 'lit', 700, 230, 700)
    P['s239'], _ = cut_plate('lehman_uk', 'sil', 560, 250, 620, flip=True)
    P['s259'], _ = cut_plate('lehman_uk', 'sil', 900, 230, 780)
    P['s279'], _ = cut_plate('lehman_uk', 'sil', 1150, 170, 900)
    # --- Wirecard
    P['s289'] = full_plate('wire_hq2', 'key', cx=0.55, cy=0.55)
    P['s318'] = full_plate('wire_hq1', 'lit', cx=0.62, cy=0.5)
    P['s338'] = full_plate('wire_hq1', 'dark', cx=0.70, cy=0.5, zoom=1.15)
    P['s358'] = full_plate('wire_hq1', 'key', cx=0.62, cy=0.5)
    P['s378'] = full_plate('wire_hq1', 'key', cx=0.5, cy=0.45, zoom=1.5)
    # --- FTX
    P['s393'] = full_plate('ftx_a2', 'key', cx=0.5, cy=0.5)
    P['s418'] = full_plate('ftx_a1', 'lit', cx=0.30, cy=0.45, zoom=1.2)
    P['s438'] = full_plate('ftx_a1', 'dark', cx=0.33, cy=0.45, zoom=1.25)
    P['s458'] = full_plate('ftx_a1', 'key', cx=0.30, cy=0.45, zoom=1.2)
    P['s468'], cut468 = cut_plate('ftx_a3', 'lit', 420, 330, 540)
    P['s477'] = P['s468']
    P['s497'] = full_plate('ftx_a1', 'lit', cx=0.45, cy=0.45)
    P['s517'] = full_plate('ftx_a1', 'close', cx=0.40, cy=0.42, zoom=1.6)
    # --- SVB (Fallback, falls keine SVB-Fotos geladen werden konnten)
    svb = 'svb_pa1' if os.path.exists(R + 'svb_pa1.jpg') else None
    if svb:
        P['s537'] = full_plate(svb, 'lit', cx=0.6); P['s557'] = full_plate(svb, 'dark', cx=0.68, zoom=1.15)
        P['s577'] = full_plate(svb, 'key', cx=0.6); P['s596'] = full_plate(svb, 'key', cx=0.5, zoom=1.6)
        P['s616'] = full_plate(svb, 'key', cx=0.45, zoom=1.9)
    # --- Credit Suisse
    P['s636'], _ = cut_plate('cs_sign', 'lit', 270, 290, 430)
    P['s656'], _ = cut_plate('cs_sign', 'dark', 270, 290, 430)
    P['s676'], _ = cut_plate('cs_sign', 'sil', 270, 290, 430)
    P['s696'] = full_plate('cs_zh', 'close', cx=0.55, cy=0.45, zoom=2.2)
    P['s716'] = full_plate('cs_zh', 'close', cx=0.53, cy=0.45, zoom=2.1)
    # --- Siegel-Plates entstehen als Overlay; Augen-Streifen 2 (Haelften, gemessen 0-287 / 288-575)
    top = full_plate('washington', 'close', cx=0.47, cy=0.30, zoom=2.6)
    bot = full_plate('bull_head', 'close', cx=0.62, cy=0.40, zoom=2.2)
    p736 = red_bg(); p736[:288] = top[:288]; P['s736'] = p736
    p741 = p736.copy(); p741[288:] = bot[288:]; P['s741'] = p741
    # --- Evergrande
    P['s756'], _ = cut_plate('eg_center', 'lit', 560, 230, 600)
    P['s775'], _ = cut_plate('eg_center', 'dark', 560, 230, 600)
    P['s785'], _ = cut_plate('eg_center', 'sil', 600, 250, 620)
    P['s805'], _ = cut_plate('eg_center', 'lit', 560, 230, 600)
    P['s825'], _ = cut_plate('eg_center', 'sil', 560, 230, 600)
    P['s845'] = full_plate('eg_ghost', 'lit', cx=0.5, cy=0.5)
    P['s855'] = full_plate('eg_ghost', 'close', cx=0.45, cy=0.5, zoom=1.8)
    # --- Signa / Elbtower
    P['s875'] = full_plate('elb_cranes', 'lit', cx=0.4, cy=0.5)
    P['s894'] = full_plate('elb_cranes', 'dark', cx=0.4, cy=0.5)
    P['s904'] = full_plate('elb_river', 'key', cx=0.6, cy=0.55)
    P['s924'] = full_plate('elb_site2', 'close', cx=0.35, cy=0.45, zoom=1.4)
    # --- Firmenchefs als Freisteller links neben dem Namen (wie die Personen im Original), nur wenn Foto+Maske da
    CEO = {'ceo_fuld': ['s189', 's209', 's229'], 'ceo_braun': ['s318', 's338', 's393'], 'ceo_sbf': ['s418', 's438', 's458'],
           'ceo_hui': ['s756', 's775', 's785'], 'ceo_benko': ['s875', 's894']}
    LOOK = [('lit', 520, 250, 600), ('dark', 640, 210, 700), ('lit', 560, 240, 620)]
    ceo_used = set()
    for name, keys in CEO.items():
        if not (os.path.exists(R + name + '.jpg') and os.path.exists(M + name + '.png')): continue
        for k, (mode, h_, cx_, bot) in zip(keys, LOOK):
            if k == 's393': cx_ = 120  # Platz fuer die durchgestrichene Zahl
            P[k], _ = cut_plate(name, mode, h_, cx_, bot); ceo_used.add(k)
    if 's393' not in ceo_used:  # Wirecard-Gebaeude dunkel, rechts Rot fuer die durchgestrichene Zahl
        P['s393'] = full_plate('wire_hq2', 'dark', cx=0.3, cy=0.5)
        r2 = np.clip((np.arange(W) - 110) / 170, 0, 1).astype(np.float32)[None, :, None]
        P['s393'] = (P['s393'].astype(np.float32) * (1 - r2) + red_bg().astype(np.float32) * r2).astype(np.uint8)
        ceo_used.add('s393')  # kein zweites Ausblenden
    # --- Namens-Einstellungen mit Vollbild-Foto: rechte Seite laeuft in Rot aus (Text muss lesbar sein wie im Original)
    ramp = np.clip((np.arange(W) - 430) / 220, 0, 1).astype(np.float32)[None, :, None]
    for k in ['s318', 's338', 's393', 's418', 's438', 's458', 's537', 's557', 's875', 's894']:
        if k in ceo_used: continue
        P[k] = (P[k].astype(np.float32) * (1 - ramp) + red_bg().astype(np.float32) * ramp).astype(np.uint8)
    # --- Flaechen
    P['red'] = red_bg()
    P['black'] = np.zeros((H, W, 3), np.uint8)
    for k, v in P.items():
        save(k, v)
    save('s090', P['s090'], cut090)
    save('s468', P['s468'], cut468)
    # --- Siegel als Overlay (dunkle Tinte auf Rot)
    img, m = load('fed_seal')
    ys, xs = np.nonzero(m > 0.5); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    c = img[y0:y1, x0:x1]; mk = m[y0:y1, x0:x1]
    L = lum(c)
    ink = np.clip((0.75 - L) / 0.55, 0, 1) * mk
    ring = mk  # Scheibe leicht abdunkeln wie im Original
    alpha = np.clip(ink * 0.95 + ring * 0.25, 0, 1)
    rgba = np.zeros(c.shape[:2] + (4,), np.uint8); rgba[..., :3] = (0, 0, 20); rgba[..., 3] = (alpha * 255).astype(np.uint8)
    cv2.imwrite(OUT + 'seal.png', rgba)
    print('ok', len(P), 'plates')
