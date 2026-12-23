"""Stürmisches Meer, Pinselstrich für Pinselstrich gemalt (Post-Impressionismus).
Aufruf: python3 malen.py [skala] [ausgabe.png]     Skala 1 = 1400x1050"""
import sys
import numpy as np
from numba import njit
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.interpolate import splprep, splev
from scipy.spatial import cKDTree
import cv2

S = float(sys.argv[1]) if len(sys.argv) > 1 else 3
OUT = sys.argv[2] if len(sys.argv) > 2 else "sturm-meer.png"
W, H = 1400, 1050
PW, PH = int(W*S), int(H*S)
rng = np.random.default_rng(1889)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
HOR = 432

def hexc(*c): return np.array([[int(h[i:i+2], 16) for i in (1, 3, 5)] for h in c], np.float32)/255
def noise(sx, sy=None, seed=0):
    q = max(1, min(8, int(min(sx, sy or sx)/3)))            # grob rechnen, weich hochskalieren
    n = gaussian_filter(np.random.default_rng(seed).standard_normal((H//q+2, W//q+2)), ((sy or sx)/q, sx/q), mode="reflect")
    n = cv2.resize(n.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    return (n/n.std()).astype(np.float32)
def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def ramp(v, cols):
    v = np.clip(v, 0, 1)*(len(cols)-1); i = np.minimum(v.astype(int), len(cols)-2); f = (v-i)[..., None]
    return cols[i]*(1-f)+cols[i+1]*f
def mix(a, b, t): return a*(1-t[..., None])+b*t[..., None]
def poly(pts):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(np.array(pts)*16).astype(np.int32)], 1, shift=4); return m > 0
def spline(pts, n=400):
    p = np.array(pts, float); tck, _ = splprep(p.T, s=0, k=3); return np.stack(splev(np.linspace(0, 1, n), tck), 1)

# ------------------------------------------------------------ Pinsel
canvas = np.empty((PH, PW, 3), np.float32); canvas[:] = hexc("#2b3a55")[0]
height = np.zeros((PH, PW), np.float32)

@njit(cache=True)
def trace(x, y, th, mask, L, step, both):
    n = int(L/step)+1; pts = np.empty((n, 2), np.float32)
    h, w = th.shape
    def_dir = 1.0
    # vom Startpunkt zurücklaufen, damit der Strich mittig sitzt
    cx, cy = x, y
    if both:
        pa = th[int(cy), int(cx)]
        for _ in range(n//2):
            a = th[int(cy), int(cx)]
            if np.cos(a-pa) < 0: a += np.pi
            nx, ny = cx-np.cos(a)*step, cy-np.sin(a)*step
            if nx < 0 or ny < 0 or nx >= w or ny >= h or not mask[int(ny), int(nx)]: break
            cx, cy, pa = nx, ny, a
        startA = pa
    else: startA = th[int(cy), int(cx)]
    k = 0; pa = startA
    for _ in range(n):
        pts[k, 0] = cx; pts[k, 1] = cy; k += 1
        a = th[int(cy), int(cx)]
        if np.cos(a-pa) < 0: a += np.pi
        cx += np.cos(a)*step; cy += np.sin(a)*step; pa = a
        if cx < 0 or cy < 0 or cx >= w or cy >= h or not mask[int(cy), int(cx)]: break
    return pts[:k]

@njit(cache=True)
def stroke(cv, hg, pts, wid, c1, c2, S, seed, load):
    np.random.seed(seed)
    PH, PW = hg.shape; n = len(pts)
    if n < 3: return
    nb = max(5, int(wid*1.6)); br = np.empty(nb+1); mixb = np.empty(nb+1); st = np.empty(nb+1); en = np.empty(nb+1)
    for i in range(nb+1):
        br[i] = np.random.random(); mixb[i] = np.random.random()**1.6
        st[i] = np.random.random()*.07; en[i] = 1-np.random.random()**2*.22
    seg = 0.0
    for i in range(1, n): seg += np.hypot(pts[i, 0]-pts[i-1, 0], pts[i, 1]-pts[i-1, 1])
    m = int(seg*S/.6)+2; q = int(wid*S/.6)+2
    for a in range(m):
        u = a/(m-1); f = u*(n-1); i = min(int(f), n-2); f -= i
        px = pts[i, 0]*(1-f)+pts[i+1, 0]*f; py = pts[i, 1]*(1-f)+pts[i+1, 1]*f
        i0 = max(i-1, 0); i1 = min(i+2, n-1)
        tx = pts[i1, 0]-pts[i0, 0]; ty = pts[i1, 1]-pts[i0, 1]; l = np.hypot(tx, ty)+1e-6; tx /= l; ty /= l
        w = wid*min(1.0, .55+u*6)*(1-.35*max(0.0, (u-.7)/.3)**2)
        for b in range(q):
            v = b/(q-1); g = v*nb; j = min(int(g), nb-1); g -= j
            r = br[j]*(1-g)+br[j+1]*g
            # runde Strichenden, ausgefranste Borsten
            e = 1-(2*v-1)**2
            if u < st[j]+.05*(1-e) or u > en[j]-.05*(1-e): continue
            x = int((px-ty*(v-.5)*w)*S); y = int((py+tx*(v-.5)*w)*S)
            if x < 0 or y < 0 or x >= PW or y >= PH: continue
            dry = 1.0 if r > .18 or u < .5 else .45
            mm = mixb[j]*(1-g)+mixb[j+1]*g
            al = .93*dry
            for k in range(3):
                cv[y, x, k] = cv[y, x, k]*(1-al)+al*(c1[k]*(1-mm)+c2[k]*mm)
            edge = max(0.0, abs(2*v-1)-.62)/.38
            hh = load*(.35+.5*r+.45*edge*(1-edge)*2.2)*(1+.5*max(0.0, 1-abs(u-.94)/.06))
            hg[y, x] = hg[y, x]*.35+hh

@njit(cache=True)
def many(cv, hg, px, py, th, mk, l, w, c1, c2, S, seeds, load, both):
    for i in range(len(px)):
        p = trace(px[i]+.5, py[i]+.5, th, mk, l[i], 2., both)
        if len(p) >= 3: stroke(cv, hg, p, w[i], c1[i], c2[i], S, seeds[i], load)

def paint(mask, th, rgb, n_cover, L, wid, jit=.05, load=1., alt=None, both=True, prob=None):
    """n_cover = wie oft die Fläche im Schnitt übermalt wird"""
    m = mask if prob is None else mask & (rng.random((H, W)) < prob)
    ys, xs = np.nonzero(m)
    if not len(ys): return
    n = max(1, int(len(ys)*n_cover/(L*wid)))
    idx = rng.integers(0, len(ys), n); mk = mask.astype(np.uint8); th = th.astype(np.float32)
    l = L*rng.uniform(.6, 1.35, n); w = wid*rng.uniform(.7, 1.3, n)
    px, py = xs[idx], ys[idx]
    c1 = np.clip(rgb[py, px]+rng.normal(0, jit, (n, 3))*np.array([.8, .8, .9])+rng.normal(0, jit, (n, 1)), 0, 1)
    a = alt[rng.integers(0, len(alt), n)] if alt is not None else c1
    k = rng.uniform(.1, .5, (n, 1)); c2 = np.clip(c1*(1-k)+a*k+rng.normal(0, .05, (n, 1)), 0, 1)
    many(canvas, height, px, py, th, mk, l, w, c1.astype(np.float32), c2.astype(np.float32), S, rng.integers(0, 1 << 30, n), load, both)

def line(pts, col, wid, load=.9, wob=.6, dash=None):
    """Kontur / einzelner bewusster Strich"""
    p = np.array(pts, np.float32); L = np.hypot(*np.diff(p, axis=0).T).sum()
    dash = dash or max(L, 1); parts = max(1, int(round(L/dash)))
    for a in np.array_split(np.arange(len(p)), parts):
        if len(a) < 3: continue
        q = p[a[0]:min(a[-1]+3, len(p))]+rng.normal(0, wob, 2)
        c = np.clip(np.array(col)+rng.normal(0, .035, 3), 0, 1).astype(np.float32)
        stroke(canvas, height, q.astype(np.float32), wid*rng.uniform(.8, 1.2), c, np.clip(c*1.35+.03, 0, 1).astype(np.float32), S, int(rng.integers(1 << 30)), load)

FOAM = hexc("#f4f1dc", "#dfeee6", "#bfe0de", "#fbf6e2", "#e9e3b8")
NAVY = hexc("#10204a")[0]

# ------------------------------------------------------------ Himmel
MX, MY = 1045, 158                                     # Lichtloch im Sturm
vort = [(730, 165, 165, 1.0), (560, 45, 80, -.9), (1330, 300, 100, -1.), (880, 318, 62, -.8), (MX, MY, 118, 1.1)]
bx = 1+0*X; by = .32*np.sin(X/165+Y/120)+.12*noise(60, 40, 3)
psi = Y+26*np.sin(X/165+Y/140)+7*noise(60, 34, 4)
vx, vy = bx.copy(), by.copy()
band = psi/27.
for cx, cy, r, s in vort:
    dx, dy = X-cx+.35*(Y-cy)+6*noise(40, 40, int(cx)), (Y-cy)*1.32; d = np.hypot(dx, dy)+1e-3; w = np.exp(-(d/r)**4*.7)
    sw = np.sign(s); ux, uy = (-dy*sw-.22*dx)/d, (dx*sw-.22*dy)/d
    w = np.minimum(w, .97); vx = vx*(1-w)+ux*w*1.6; vy = vy*(1-w)+uy*w*1.6
    band = band*(1-w)+(d/15.+sw*np.arctan2(dy, dx)/(2*np.pi)*2)*w
thS = np.arctan2(vy, vx)
SKY = hexc("#141f4c", "#1f3676", "#2c55a0", "#3f78b8", "#6fa6c6", "#a9cdca", "#dfe6c4")
b = .5+.5*np.sin(band*2.1)
dM = np.hypot(X-MX, (Y-MY)*1.05)+5*noise(26, 14, 12)
lum = .03+.62*b+.10*noise(70, 40, 7)+.12*smooth(250, 430, Y)-.16*smooth(500, 0, X)
sky = ramp(lum, SKY)
g = noise(45, 22, 9); sky = mix(sky, hexc("#4f7f86")[0], .55*smooth(.6, 1.5, g)); sky = mix(sky, hexc("#5a5a9a")[0], .5*smooth(.7, 1.6, -g))
GL = hexc("#fff6c0", "#fbdc55", "#f2b62f", "#e8c65a", "#b9cf9a", "#7fb2b4", "#4b83b4")
gl = ramp(dM/128+.07*np.sin(dM/4.2), GL)
sky = mix(sky, gl, 1-smooth(70, 150, dM+16*noise(40, 18, 11)))
low = np.exp(-((Y-405)/22)**2)*np.exp(-((X-1010)/260)**2); sky = mix(sky, hexc("#ecd98a")[0], .8*low)
cl = smooth(.35, 1.0, np.sin((Y-.10*X+16*np.sin(X/70))/19.)+.35*noise(60, 14, 13))*smooth(12, 60, Y-MY)*np.exp(-((X-MX)/230)**2)*smooth(330, 250, Y)
sky = mix(sky, hexc("#2a4a86")[0], .85*cl)                # Wolkenfetzen vor dem Licht
sky = sky*(1-.42*smooth(150, 0, Y)*smooth(110, 300, dM))[..., None]   # schwere Decke
lin = np.arctan2(.10*70-16*np.cos(X/70), 70); thS = np.where(cl > .3, lin, thS)
mS = Y < HOR+8
altS = hexc("#0f1a44", "#8fc1cf", "#3b6fb4", "#e8dfa4", "#486f9a")
paint(mS, thS, sky, 2.2, 60, 13, .03, .8, altS)
paint(mS, thS, sky, 2.0, 46, 7.5, .05, 1.0, altS)
paint(mS, thS, sky, .5, 34, 5, .07, 1.15, altS)
glow = (dM < 96) & (cl < .3)
paint(glow, thS, gl, 1.3, 30, 7, .035, 1.4, hexc("#fff3a8", "#f0a92c"))
paint((dM < 32) & (cl < .3), np.arctan2(Y-MY, X-MX)+np.pi/2, np.broadcast_to(hexc("#fff4b4")[0], (H, W, 3)), 5, 16, 7, .02, 1.5, hexc("#ffe05a", "#fffbe0"))

# ------------------------------------------------------------ Wellenschichten
SEA = hexc("#0d1c46", "#14306a", "#1b4c8c", "#23729c", "#3a9aa4", "#7cc4b4", "#c9e6cf")
altW = hexc("#0c1a40", "#2f8f9a", "#1d4f96", "#8fd0bf", "#3c5fa8", "#5f8f58")
def wave(y0, A, L, ph, sz, seed, light=.6, tilt=0., foam=1.):
    x = np.arange(W); r = np.random.default_rng(seed)
    q = x/L+ph+.18*np.sin(x/L*1.7+seed); f = q-np.floor(q)
    pk = np.where(f < .70, (f/.70)**2.1, (1-(f-.70)/.30)**1.5)      # steile Seite rechts
    am = .72+.28*np.sin(np.floor(q)*2.4+seed); pk = gaussian_filter(pk, 2.5)*am; face = gaussian_filter((f > .70).astype(float), 5)
    cr = y0-A*pk+tilt*(x-W/2)+gaussian_filter(r.standard_normal(W), 9)*A*.12
    d = Y-cr[None]; m = d > 0
    sl = np.gradient(gaussian_filter(cr, 4)); fall = np.exp(-np.maximum(d, 0)/(A*1.7+20))
    n1 = noise(38*sz, 16*sz, seed)
    th = np.arctan(sl[None]*fall*1.05+(1-fall)*(.22*np.sin(X/(60*sz)+seed)+.1*n1))
    bd = .5+.5*np.sin(d/(5.2*sz)+n1*1.1)
    top = np.exp(-np.maximum(d, 0)/(A*.42+6))
    ff = face[None]*np.exp(-np.maximum(d, 0)/(A*1.1))
    v = .07+.36*bd+.50*top*pk[None]*(1-.5*ff)-.10*ff+.05*n1-.10*smooth(A*.8, A*2.4, d)
    c = ramp(v, SEA)
    # Widerschein des Lichts
    refl = np.exp(-((X-MX+15)/(58+(Y-HOR)*.22))**2)*light*smooth(-.35, .8, np.sin(d/(3.4*sz)+n1*2))
    c = mix(c, hexc("#efcf63")[0], np.clip(refl, 0, .9))
    paint(m, th, c, 2.0, 46*sz, 9.5*sz, .03, .9, altW)
    paint(m, th, c, 1.7, 36*sz, 5.6*sz, .05, 1.05, altW)
    # Schaum: Kamm und herablaufende Adern
    fm = np.broadcast_to(FOAM[0], (H, W, 3)).copy(); fm = mix(fm, hexc("#9fd2d2")[0], np.clip(.35+.35*noise(14, 8, seed+5), 0, 1))
    crest = m & (d < (2+(15+22*face[None])*sz*pk[None]**1.5*(1+.4*n1)))
    paint(crest & (pk[None] > .22), th, fm, 1.5*foam, 22*sz, 5*sz, .04, 1.5, FOAM)
    veins = smooth(.55, .98, np.sin(d/(7*sz)+n1*2.6+X/(140*sz)))*np.exp(-np.maximum(d, 0)/(A*1.1))*(.1+pk[None]+.7*ff)*smooth(-.4, .9, noise(34*sz, 20*sz, seed+9))
    paint(m, th, fm, 1.5*foam, 24*sz, 2.6*sz, .05, 1.3, FOAM, prob=veins)
    # Gischt, die der Sturm vom Kamm reißt
    for i in np.nonzero((pk > .6) & (r.random(W) < .34*foam))[0]:
        k = r.uniform(4, 20)*sz; a = -r.uniform(.1, .8); p0 = np.array([i+r.uniform(-4, 8), cr[i]-r.exponential(8)*sz])
        t = np.linspace(0, 1, 6)[:, None]; p = p0+t*np.array([np.cos(a), np.sin(a)])*k+np.array([0, .35*k])*t**2
        line(p, FOAM[r.integers(4)], 2.4*sz*r.uniform(.6, 1.3), 1.3)
    line(np.stack([x, cr+1.5], 1)[::2], NAVY, 1.5*sz, .6, dash=60*sz)
    return cr

wave(HOR+3, 5, 90, .1, .42, 21, .8, foam=.5)
wave(HOR+24, 24, 150, .35, .5, 22, .85, foam=.7)
wave(HOR+62, 46, 235, .75, .62, 23, .8, foam=.85)
wave(HOR+118, 74, 330, .15, .78, 24, .75)

# ------------------------------------------------------------ Boot
def boat(cx, cy, k, rot):
    R = np.array([[np.cos(rot), -np.sin(rot)], [np.sin(rot), np.cos(rot)]])
    T = lambda p: (np.array(p, float)@R.T)*k+[cx, cy]
    def fill(pts, cols, ang, wid, L, cov=7):
        m = poly(T(pts)); th = np.full((H, W), ang+rot)
        t = np.clip((X-T(pts)[:, 0].min())/np.ptp(T(pts)[:, 0]), 0, 1)
        paint(m, th, ramp(np.clip(t+.12*noise(5, 5, 77), 0, 1), hexc(*cols)), cov, L, wid, .035, 1.25, hexc(*cols))
    mast = [[-4, 0], [-2, -118]]
    line(np.linspace(*T(mast), 30), hexc("#3a2018")[0], 4*k)
    # Großsegel, gebläht
    sail = spline([[2, -112], [30, -80], [56, -46], [64, -18]], 30).tolist()+spline([[64, -18], [40, -12], [18, -12], [2, -14]], 20).tolist()
    fill(sail, ["#a8391f", "#d9622a", "#ee9a3a", "#f6c65a"], 1.15, 4.2*k, 26*k)
    line(T(sail), NAVY, 2.0*k, .7); 
    for s in (.35, .68): line(np.linspace(T([[2, -112+98*s]])[0], T([[6+56*s**.8, -112+96*s**1.05]])[0], 20), hexc("#7a2a1c")[0], 1.6*k)
    jib = [[-6, -100], [-22, -62], [-50, -18], [-26, -14], [-8, -16]]
    fill(jib, ["#e9d9a0", "#f7edc4", "#d9b768"], 2.05, 3.6*k, 20*k)
    line(T(jib+[jib[0]])[np.repeat(np.arange(6), 1)], NAVY, 1.7*k, .7)
    hull = spline([[-66, -14], [-30, -3], [20, -2], [74, -16]], 30).tolist()+spline([[74, -16], [62, 14], [20, 25], [-30, 22], [-56, 8], [-66, -14]], 40).tolist()
    fill(hull, ["#3b2130", "#6e2f2a", "#2c4a63", "#1c2a50"], .05, 4*k, 30*k)
    line(T(spline([[-64, -11], [-30, 1], [20, 2], [72, -13]], 40)), hexc("#f0c04a")[0], 3.4*k, 1.3)
    line(T(spline([[-60, 0], [-28, 9], [20, 10], [68, -4]], 40)), hexc("#4f9a8c")[0], 2.6*k, 1.2)
    line(T(hull), NAVY, 2.4*k, .8)
    for hx in (-24, 26):                               # zwei geduckte Gestalten
        line(T([[hx, -2], [hx+1, -8], [hx+2, -14]]), NAVY, 9*k); line(T([[hx+1, -15], [hx+3, -17], [hx+4, -19]]), hexc("#d99a5a")[0], 5.5*k)
    line(T(spline([[-2, -118], [8, -123], [18, -119], [30, -124]], 20)), hexc("#d8432c")[0], 4*k, 1.3)
boat(930, 578, 1.2, -.27)

for _ in range(120):
    a = rng.uniform(-2.7, -.5); k = rng.exponential(17); p0 = np.array([868, 585])+k*np.array([np.cos(a), np.sin(a)])
    line(p0+np.linspace(0, 1, 5)[:, None]*rng.uniform(4, 11)*np.array([np.cos(a), np.sin(a)+.3]), FOAM[rng.integers(4)], rng.uniform(2, 4.5), 1.5)
wave(HOR+205, 104, 470, .86, 1.0, 25, .6)
wave(HOR+325, 118, 600, .38, 1.2, 28, .45)

# ------------------------------------------------------------ Große brechende Welle
inner = spline([(566, 392), (520, 338), (445, 318), (372, 352), (326, 440), (334, 560), (420, 690), (610, 800), (900, 872), (1500, 905)])
outer = spline([(566, 392), (548, 285), (450, 192), (300, 160), (160, 235), (70, 420), (70, 690), (240, 930), (640, 1110), (1500, 1200)])
ts = np.linspace(0, 1, 260); sheet = inner[None]*(1-ts[:, None, None])+outer[None]*ts[:, None, None]
sheet = sheet.astype(np.float32)
tan = np.gradient(sheet, axis=1); ang = np.arctan2(tan[..., 1], tan[..., 0])
back = poly(outer[:260].tolist()+[(240, 1100), (-60, 1100), (-60, 262), (30, 252), (120, 214), (215, 176), (300, 160)])
body = poly(inner.tolist()+outer[::-1].tolist())
mB = body | (back & (X < 420) & (Y > 150)); mB[1000:, :] |= X[1000:, :] < 1400
tree = cKDTree(sheet.reshape(-1, 2)); _, ii = tree.query(np.stack([X.ravel(), Y.ravel()], 1), workers=-1)
T_ = ts[ii//400].reshape(H, W); U = (ii % 400/399.).reshape(H, W); thB = ang.reshape(-1)[ii].reshape(H, W)
T_ = gaussian_filter(T_, 1.2).astype(np.float32)
out_ = back & ~body; dO = np.where(out_, np.hypot(X-sheet.reshape(-1, 2)[ii, 0].reshape(H, W), Y-sheet.reshape(-1, 2)[ii, 1].reshape(H, W)), 0)
nB = noise(26, 26, 40)
tt = T_+dO/230
bd = .5+.5*np.sin(tt*46+nB*.8)
v = .05+.38*bd+.50*np.exp(-T_/.24)*smooth(.75, .25, U)+.12*np.exp(-((T_-.55)/.2)**2)-.12*smooth(.8, 1.3, tt)+.04*nB
cB = ramp(v, SEA)
grn = np.exp(-((T_-.20)/.13)**2)*smooth(.62, .3, U)*smooth(.02, .14, U); cB = mix(cB, hexc("#7fc79a")[0], .55*grn*bd)
shade = np.exp(-T_/.07)*smooth(.10, .2, U)*smooth(.5, .36, U); cB = mix(cB, hexc("#0e2a55")[0], .55*shade)   # Schatten in der Höhlung
cB = mix(cB, hexc("#e9cc66")[0], .55*np.exp(-((X-1030)/150)**2)*smooth(.3, .9, np.sin(tt*60+nB))*smooth(.62, .7, U))
paint(mB, thB, cB, 2.4, 95, 14, .03, 1.0, altW)
paint(mB, thB, cB, 2.0, 70, 8, .05, 1.15, altW)
fm = mix(np.broadcast_to(FOAM[0], (H, W, 3)), hexc("#93cdd0")[0], np.clip(.3+.35*noise(12, 12, 41), 0, 1))
veins = smooth(.35, .98, np.sin(tt*50+noise(20, 20, 43)*1.5+U*7))*(.3+.7*smooth(.7, .1, U))*(1-.5*smooth(.75, 1.2, tt))*smooth(-.3, 1.0, noise(46, 46, 44))
paint(mB, thB, fm, 1.5, 62, 3.4, .04, 1.4, FOAM, prob=veins)
line(inner[25:330:2], NAVY, 3.2, .7, dash=70)

# Schaumkrone: folgt der Außenkante und stürzt über die Lippe
lipD = np.where(T_ > .5, 1-T_, 9)*0+np.hypot(0, 0)
kd = cKDTree(outer[:175]); dc, ic = kd.query(np.stack([X.ravel(), Y.ravel()], 1), workers=-1); dc = dc.reshape(H, W); ic = ic.reshape(H, W)/175
wv = 46*np.clip(1-ic/.62, 0, 1)**.7*(1+.45*np.sin(ic*40+nB)+.25*noise(9, 9, 46))+1
crown = (dc < wv) & (mB | (dc < 9))
curl = thB+.75*np.sin(X/13+nB)*np.cos(Y/15)
paint(crown, curl, fm, 2.2, 24, 7.5, .04, 1.6, FOAM)
paint(crown & (dc > wv*.55), curl, np.broadcast_to(hexc("#7fb9cc")[0], (H, W, 3)), .5, 20, 5, .06, 1.3, FOAM)
# Schaumfinger an der Lippe
for u in np.linspace(0, 1, 34):
    i = int(u*112); p0 = outer[i] if u < .75 else outer[i]; r_ = rng
    k = r_.uniform(18, 46)*(1.15-u*.7); a = .95-1.35*u+r_.normal(0, .2)
    t = np.linspace(0, 1, 14)[:, None]; hook = np.concatenate([np.cos(a+t*1.9), np.sin(a+t*1.9)], 1)
    p = p0+np.cumsum(hook, 0)*k/14
    line(p, FOAM[r_.integers(4)], r_.uniform(4, 7.5), 1.7)
    line(p+[2, 4], hexc("#5fa9bd")[0], 2, 1)
# herabstürzendes Wasser und Gischt
for _ in range(420):
    i = int(100*rng.random()**1.4); n_ = np.array([.9, -.55]) if i > 40 else np.array([1., .25])
    p0 = outer[i]+n_*rng.exponential(24)+rng.normal(0, 7, 2); a = rng.uniform(-.7, .9); k = rng.uniform(3, 12)
    t = np.linspace(0, 1, 5)[:, None]; line(p0+t*k*np.array([np.cos(a), np.sin(a)]), FOAM[rng.integers(5)], rng.uniform(2, 5), 1.6)

# Schaumfuß und vorderste See
base = (np.abs(T_-.03) < .06+.03*nB) & (U > .45)
paint(base & mB, thB+.6*np.sin(X/17+nB), fm, 1.3, 28, 6, .04, 1.5, FOAM)
wave(1010, 150, 760, -.12, 1.45, 31, .5, foam=1.1)

t = np.linspace(0, 1, 40); a = t*13; line(np.stack([MX+11*t*np.cos(a), MY+11*t*np.sin(a)], 1), hexc("#fffbe2")[0], 7, 1.5, .2)
# ------------------------------------------------------------ Impasto-Licht, Leinwand
hS = gaussian_filter(height, .35*S/2+.25); gy, gx = np.gradient(hS)
rel = np.clip(-(gx*.62+gy*.78)*1.15*(S/2)**.5, -.30, .36)
rel *= .7
img = np.where(rel[..., None] > 0, canvas+(1-canvas)*rel[..., None]*.75, canvas*(1+rel[..., None]*1.25))
yy, xx = np.mgrid[0:PH, 0:PW]; p = 3.2*S/2
weave = (np.sin(2*np.pi*xx/p)*np.sin(2*np.pi*yy/p)).astype(np.float32)*np.clip(1-height, 0, 1)
img = img*(1+.03*weave[..., None])
l = img.mean(2, keepdims=True); img = l+(img-l)*1.10
img = np.clip(img, 0, 1); img = img*.8+.2*(img*img*(3-2*img))
Image.fromarray((np.clip(img, 0, 1)*255+.5).astype(np.uint8)).save(OUT)
