"""Transitions rebuilt from four tutorials the user sent (values from the tutorials and measured on their example cuts).
flacker  Dynamic Flicker: light flickers over 6 frames (measured 1.6, 2.3, 4 x, cut, 1, 1.35 x; the last kick is mostly contrast here, so that it is one flash), sideways blur 0-50-0, bright spots break up into blocks
invert   Invert Transition: black-and-white negative with grain; order negative, blurred negative, CUT, blurred negative, negative (one block instead of the stutter of the tutorial, that flashes 5 times a second)
snap     Snap Wipe: old shot tears sideways and burns out in white, the new one is there at once
ruck     Flow edit: shaking builds up, one dark frame, the new shot snaps into place from the side
bild(art, d, holen): d = frame minus frame of the cut (0 = first frame of the new shot, on the hit); holen(dx) = picture with real edges, float 0..1.
No zoom, no tilt, nothing see-through; before the cut only the old shot, from it on only the new one."""
import cv2, numpy as np
W, H, RX = 1440, 1080, 86
VON, BIS = {"flacker": -3, "invert": -2, "snap": -3, "ruck": -5}, {"flacker": 1, "invert": 1, "snap": 2, "ruck": 4}
def zug(x, n):   # sideways blur, n = length in parts of the width; x is wider than the frame, the result is the frame
    k = int(n * W / 2) | 1
    if k > 2:
        for _ in (0, 1): x = cv2.blur(x, (k, 1), borderType=cv2.BORDER_REPLICATE)
    m = (x.shape[1] - W) // 2; return x[:, m:m + W]
def hell(x, g): y = np.clip(x, 0, 1) ** 2.2 * g; return (y / (1 + y ** 4) ** .25) ** (1 / 2.2)
def hart(x, c): v = np.clip(x, 0, 1); return v + c * 2 * v * (1 - v) * (2 * v - 1)
def schein(x, r, st): h = cv2.resize(x, (W // 8, H // 8), interpolation=cv2.INTER_AREA); h = cv2.GaussianBlur(np.clip(h - .55, 0, 1) / .45, (0, 0), r / 8); return x + cv2.resize(h, (W, H)) * st
def bloecke(x, g, d):   # bright spots grow into blocks that jump apart
    y = cv2.dilate(x.astype(np.float32), np.ones((g, g), np.uint8)); r = np.random.default_rng(40 + d); q = 30; a = lambda s: cv2.resize(r.uniform(-s, s, (H // q, x.shape[1] // q)).astype(np.float32), (x.shape[1], H), interpolation=cv2.INTER_NEAREST)
    yy, xx = np.mgrid[0:H, 0:x.shape[1]].astype(np.float32); return cv2.remap(y, xx + a(26), yy + a(16), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def negativ(x, d):
    l = 1 - x @ np.float32([.114, .587, .299]); lo, hi = np.percentile(l[::8, ::8], (4, 96)); l = np.clip((l - lo) / max(hi - lo, .2), 0, 1); l = hart(l, .6) * .90
    n = np.random.default_rng(70 + d).normal(0, 1, (H // 2, x.shape[1] // 2)).astype(np.float32); return np.repeat((l + cv2.resize(n, (x.shape[1], H)) * .16 * (.35 + .65 * l))[..., None], 3, 2)
def bild(art, d, holen):
    if art == "flacker":
        if d == -3: return hart(hell(zug(holen(0), .012), 1.45), .9)
        if d == -2: return hell(zug(holen(0), .06), 2.6)
        if d == -1: return hell(zug(bloecke(holen(0), 27, d), .10), 4.2)
        if d == 0: return hell(zug(holen(0), .05), 1.0)
        if d == 1: return hart(hell(zug(holen(0), .012), 1.0), .5)
    if art == "invert":
        if d in (-2, 1): return zug(negativ(holen(0), d), 0)
        if d in (-1, 0): return zug(np.roll(negativ(holen(0), d), int((.30 if d else -.22) * W), 1), .11)   # shifted first, so the seam is blurred too
    if art == "snap":
        if d == -3: return hell(zug(holen(-60), .22), 1.4)
        if d == -2: return schein(hell(zug(holen(-80), .16), 3.2), 90, .9)
        if d == -1: return schein(hell(zug(holen(-80), .09), 6.0), 160, 1.4)
        if d in (0, 1, 2): return zug(holen((46, 16, 5)[d]), (.05, .018, .004)[d])
    if art == "ruck":
        if d < 0: g = zug(holen((12, -20, 34, -58, 80)[d + 5]), (.004, .010, .022, .11, .20)[d + 5]); return g * (.6 if g.mean() < .45 else .9) if d == -1 else g   # bright shots: hardly darker, or it counts as one more flash
        return zug(holen((-82, -40, -17, -7, -3)[d]), (.17, .07, .025, .008, 0)[d])
    return zug(holen(0), 0)
