"""Sturm-Meer als Film: jeder Pinselstrich lebt weiter und fließt mit Wasser und Wind.
python3 film.py bild <sekunde> <ausgabe.png>      einzelnes Bild
python3 film.py film <ordner> [von bis]           Einzelbilder (4 Prozesse)"""
import sys, os
import numpy as np, cv2
from numba import njit
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from scipy.interpolate import splprep, splev, PchipInterpolator
cv2.setNumThreads(1)

W, H, HOR = 1867, 1050, 432
OW, OH, SS = 1920, 1080, 1.5
PW, PH = int(OW*SS), int(OH*SS)
FPS, DUR = 30, 10.0
MX, MY = 1330, 160
BX = 1165

def hexc(*c): return np.array([[int(h[i:i+2], 16) for i in (1, 3, 5)] for h in c], np.float32)/255
def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def ramp(v, cols):
    v = np.clip(v, 0, 1)*(len(cols)-1); i = np.minimum(v.astype(int), len(cols)-2); f = (v-i)[..., None]
    return cols[i]*(1-f)+cols[i+1]*f
def mix(a, b, t): return a*(1-np.asarray(t)[..., None])+b*np.asarray(t)[..., None]
_n = gaussian_filter(np.random.default_rng(5).standard_normal((512, 512)), 6, mode="wrap"); _n /= _n.std()
def noi(x, y, sx, sy, seed=0):
    """periodisches weiches Rauschen an beliebigen Punkten"""
    u = np.asarray(x)*6/sx+seed*97.3; v = np.asarray(y)*6/sy+seed*41.7
    i = np.floor(u).astype(int); j = np.floor(v).astype(int); f = u-i; g = v-j
    a = lambda p, q: _n[(j+q) % 512, (i+p) % 512]
    return (a(0, 0)*(1-f)+a(1, 0)*f)*(1-g)+(a(0, 1)*(1-f)+a(1, 1)*f)*g

FOAM = hexc("#f4f1dc", "#dfeee6", "#bfe0de", "#fbf6e2", "#e9e3b8"); NAVY = hexc("#10204a")[0]
SEA = hexc("#0d1c46", "#14306a", "#1b4c8c", "#23729c", "#3a9aa4", "#7cc4b4", "#c9e6cf")
ALTW = hexc("#0c1a40", "#2f8f9a", "#1d4f96", "#8fd0bf", "#3c5fa8", "#5f8f58")

# ---------------------------------------------------------------- Pinsel
@njit(cache=True, fastmath=True)
def many(cv, hg, P, wids, C1, C2, seeds, load, S, ox, oy):
    PH, PW = hg.shape; n = P.shape[1]
    T = np.empty((n, 2)); br = np.empty(80); mb = np.empty(80); st = np.empty(80); en = np.empty(80)
    for s in range(P.shape[0]):
        wid = wids[s]
        if wid < .5: continue
        x0 = P[s, :, 0].min()-wid; x1 = P[s, :, 0].max()+wid; y0 = P[s, :, 1].min()-wid; y1 = P[s, :, 1].max()+wid
        if (x1+ox)*S < 0 or (y1+oy)*S < 0 or (x0+ox)*S >= PW or (y0+oy)*S >= PH: continue
        z = np.uint32(seeds[s]) | np.uint32(1)
        nb = min(max(5, int(wid*1.6)), 78)
        for i in range(nb+1):
            r = np.empty(4)
            for k in range(4):
                z ^= np.uint32(z << np.uint32(13)); z ^= z >> np.uint32(17); z ^= np.uint32(z << np.uint32(5))
                r[k] = z/4294967296.0
            br[i] = r[0]; mb[i] = r[1]**1.6; st[i] = r[2]*.07; en[i] = 1-r[3]**2*.22
        seg = 0.
        for i in range(n):
            a = max(i-1, 0); b = min(i+1, n-1); tx = P[s, b, 0]-P[s, a, 0]; ty = P[s, b, 1]-P[s, a, 1]
            l = np.hypot(tx, ty)+1e-6; T[i, 0] = tx/l; T[i, 1] = ty/l
            if i: seg += np.hypot(P[s, i, 0]-P[s, i-1, 0], P[s, i, 1]-P[s, i-1, 1])
        m = int(seg*S/.62)+2; q = int(wid*S/.62)+2
        for a in range(m):
            u = a/(m-1); f = u*(n-1); i = min(int(f), n-2); f -= i
            px = P[s, i, 0]*(1-f)+P[s, i+1, 0]*f+ox; py = P[s, i, 1]*(1-f)+P[s, i+1, 1]*f+oy
            tx = T[i, 0]*(1-f)+T[i+1, 0]*f; ty = T[i, 1]*(1-f)+T[i+1, 1]*f
            w = wid*min(1., .55+u*6)*(1-.35*max(0., (u-.7)/.3)**2)
            for b in range(q):
                v = b/(q-1); x = int((px-ty*(v-.5)*w)*S); y = int((py+tx*(v-.5)*w)*S)
                if x < 0 or y < 0 or x >= PW or y >= PH: continue
                g = v*nb; j = min(int(g), nb-1); g -= j; e = 1-(2*v-1)**2
                if u < st[j]+.05*(1-e) or u > en[j]-.05*(1-e): continue
                r = br[j]*(1-g)+br[j+1]*g; mm = mb[j]*(1-g)+mb[j+1]*g
                al = .93 if (r > .18 or u < .5) else .42
                for k in range(3): cv[y, x, k] = cv[y, x, k]*(1-al)+al*(C1[s, k]*(1-mm)+C2[s, k]*mm)
                ed = max(0., abs(2*v-1)-.62)/.38
                hg[y, x] = hg[y, x]*.35+load*(.35+.5*r+.99*ed*(1-ed))*(1+.5*max(0., 1-abs(u-.94)/.06))

@njit(cache=True, fastmath=True)
def finish(cv, h, weave):
    PH, PW = h.shape; out = np.empty((PH, PW, 3), np.uint8)
    for y in range(PH):
        ya = max(y-1, 0); yb = min(y+1, PH-1)
        for x in range(PW):
            gx = (h[y, min(x+1, PW-1)]-h[y, max(x-1, 0)])*.5; gy = (h[yb, x]-h[ya, x])*.5
            r = min(max(-(gx*.62+gy*.78)*1.0, -.30), .36)*.72
            t = 1+.03*weave[y, x]*min(max(1-h[y, x], 0.), 1.); l = 0.; c = np.empty(3)
            for k in range(3):
                a = cv[y, x, k]; a = a+(1-a)*r*.75 if r > 0 else a*(1+r*1.25); c[k] = a*t; l += c[k]/3
            for k in range(3):
                a = min(max(l+(c[k]-l)*1.10, 0.), 1.); a = a*.8+.2*a*a*(3-2*a); out[y, x, 2-k] = int(a*255+.5)
    return out

class Bild:
    def __init__(s, t):
        s.cv = np.empty((PH, PW, 3), np.float32); s.cv[:] = hexc("#24407a")[0]; s.h = np.full((PH, PW), .3, np.float32)
        z = 1.035+.075*smooth(0, DUR*1.05, t); cx, cy = 860-25*t/DUR, 520
        s.S = PW/W*z; s.ox = W/2/z-cx-(W/2-cx)*(1/z-0)*0; s.oy = PH/s.S/2-cy
        s.ox = -cx+cx/z*1.0; s.oy = -cy+cy/z                       # Fixpunkt (cx,cy)
    def fill(s, pts, col):
        p = ((np.asarray(pts)+[s.ox, s.oy])*s.S*16).round().astype(np.int32)
        cv2.fillPoly(s.cv, [p], [float(c) for c in col], shift=4)
        cv2.fillPoly(s.h, [p], .3, shift=4)
    def put(s, P, w, D, c, load=1., mind=.7):
        """D: feste Zufallswerte der Striche, c: Grundfarbe"""
        w = np.where(np.asarray(w) < mind, 0, w); n = len(P); c1 = np.clip(c+D["j"][:n], 0, 1); a = D["alt"][:n] if D["alt"] is not None else c1
        c2 = np.clip(c1*(1-D["k"][:n])+a*D["k"][:n]+D["j2"][:n], 0, 1)
        many(s.cv, s.h, P.astype(np.float32), np.broadcast_to(w, n).astype(np.float32), c1.astype(np.float32), c2.astype(np.float32), D["seed"][:n], load, s.S, s.ox, s.oy)

_c = {}
def dice(key, n, jit=.05, alt=None, m=8):
    """einmal würfeln, dann bleibt jeder Strich über den ganzen Film derselbe"""
    if key not in _c:
        import zlib
        r = np.random.default_rng(zlib.crc32(key.encode())); n = int(n)
        _c[key] = dict(n=n, r=r.random((m, n)), l=r.uniform(.6, 1.35, n), w=r.uniform(.7, 1.3, n),
            j=r.normal(0, jit, (n, 3))*[.8, .8, .9]+r.normal(0, jit, (n, 1)), j2=r.normal(0, .05, (n, 1)), k=r.uniform(.1, .5, (n, 1)),
            alt=None if alt is None else alt[r.integers(0, len(alt), n)], seed=r.integers(1, 1 << 31, n).astype(np.int64))
    return _c[key]
def path(x, y): return np.stack([x, y], -1)
K = 11; LIN = np.linspace(-.5, .5, K)[None]

def parts(key, n, life, t, jit=.04, m=8):
    """Gischt: Teilchen mit Geburt, Alter und Neugeburt"""
    D = dice(key, n, jit, m=m); big = _c.setdefault(key+"#", np.random.default_rng(len(key)+int(n)).random((13, m, D["n"])))
    q = t/life+D["r"][0]; cy = np.floor(q).astype(int); age = (q-cy)*life
    return D, big[cy % 13, :, np.arange(D["n"])].T, age, t-age

# ---------------------------------------------------------------- Himmel (Feld einmal berechnen)
SKY = hexc("#141f4c", "#1f3676", "#2c55a0", "#3f78b8", "#6fa6c6", "#a9cdca", "#dfe6c4")
GL = hexc("#fff6c0", "#fbdc55", "#f2b62f", "#e8c65a", "#b9cf9a", "#7fb2b4", "#4b83b4")
VORT = [(960, 175, 175, 1.), (745, 45, 85, -.9), (1660, 300, 112, -1.), (1130, 322, 64, -.8), (235, 95, 95, .9), (MX, MY, 122, 1.1)]
def himmel_feld():
    Y, X = np.mgrid[-40:HOR+40:2, -60:W+60:2].astype(np.float32)
    psi = Y+26*np.sin(X/165+Y/140)+7*noi(X, Y, 60, 34, 4); band = psi/27.
    vx = np.ones_like(X); vy = .32*np.sin(X/165+Y/120)+.12*noi(X, Y, 60, 40, 3)
    for i, (cx, cy, r, s) in enumerate(VORT):
        dx = X-cx+.35*(Y-cy)*(i < 5)+6*noi(X, Y, 40, 40, i+9); dy = (Y-cy)*(1.32 if i < 5 else 1.05); d = np.hypot(dx, dy)+1e-3
        w = np.minimum(np.exp(-(d/r)**4*.7), .97); sw = np.sign(s)
        vx = vx*(1-w)+(-dy*sw-.22*dx)/d*w*1.6; vy = vy*(1-w)+(dx*sw-.22*dy)/d*w*1.6
        band = band*(1-w)+(d/15.+sw*np.arctan2(dy, dx)/np.pi)*w
    dM = np.hypot(X-MX, (Y-MY)*1.05)+5*noi(X, Y, 26, 14, 12)
    lum = .0+.70*(.5+.5*np.sin(band*2.1))+.10*noi(X, Y, 70, 40, 7)+.12*smooth(250, 430, Y)-.12*smooth(500, 0, X)
    c = ramp(lum, SKY); g = noi(X, Y, 45, 22, 9)
    c = mix(c, hexc("#4f7f86")[0], .55*smooth(.6, 1.5, g)); c = mix(c, hexc("#5a5a9a")[0], .5*smooth(.7, 1.6, -g))
    c = c*(1-.50*smooth(170, 0, Y)*smooth(110, 300, dM))[..., None]
    c = mix(c, ramp(dM/128+.07*np.sin(dM/4.2), GL), 1-smooth(70, 150, dM+16*noi(X, Y, 40, 18, 11)))
    c = mix(c, hexc("#ecd98a")[0], .8*np.exp(-((Y-405)/22)**2)*np.exp(-((X-MX+40)/330)**2))
    n = np.hypot(vx, vy)+1e-6
    return (vx/n).astype(np.float32), (vy/n).astype(np.float32), c.astype(np.float32)
@njit(cache=True)
def strom(px, py, adv, l, vx, vy, K):
    out = np.empty((len(px), K, 2), np.float32); h, w = vx.shape
    for i in range(len(px)):
        x = px[i]; y = py[i]; na = int(adv[i]/3)+1; ds = l[i]/(K-1)
        for q in range(na):
            a = min(max(int((x+60)/2), 0), w-1); b = min(max(int((y+40)/2), 0), h-1); x += vx[b, a]*adv[i]/na; y += vy[b, a]*adv[i]/na
        for k in range(K):
            out[i, k, 0] = x; out[i, k, 1] = y
            for q in range(2):
                a = min(max(int((x+60)/2), 0), w-1); b = min(max(int((y+40)/2), 0), h-1); x += vx[b, a]*ds/2; y += vy[b, a]*ds/2
    return out
ALTS = hexc("#0f1a44", "#8fc1cf", "#3b6fb4", "#e8dfa4", "#486f9a")
def wolke(x, y, t):
    """Wolkenfetzen, die am Licht vorbeiziehen"""
    x = x-26*t
    return smooth(.35, 1., np.sin((y-.10*x+16*np.sin(x/70))/19.)+.35*noi(x, y, 60, 14, 13))
def himmel(B, t):
    if "sky" not in _c: _c["sky"] = himmel_feld()
    vx, vy, c = _c["sky"]
    if "grund" not in _c: _c["grund"] = cv2.GaussianBlur(c, (0, 0), 5)*.92
    k = B.S*2; M = np.float32([[k, 0, (B.ox-60)*B.S], [0, k, (B.oy-40)*B.S]])
    B.cv = cv2.warpAffine(_c["grund"], M, (PW, PH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    A = (W+100)*(HOR+50)
    at = lambda p, q: c[np.clip((q+40)/2, 0, c.shape[0]-1).astype(int), np.clip((p+60)/2, 0, c.shape[1]-1).astype(int)]
    for key, cov, L, wid, jit, load, sp in (("s0", 3.6, 44, 10, .045, .9, 5), ("s1", 2.6, 60, 14, .03, .8, 26), ("s2", 2.8, 46, 7.5, .05, 1., 34), ("s3", .7, 34, 5, .07, 1.15, 44)):
        D = dice(key, cov*A/(L*wid), jit, ALTS); r = D["r"]; life = 3.4
        x = r[0]*(W+100)-50; y = r[1]*(HOR+45)-35; ph = (t/life+r[2]) % 1
        P = strom(x, y, ph*sp*life, L*D["l"], vx, vy, K); m = P[:, K//2]
        B.put(P, wid*D["w"]*smooth(0, .16, ph)*smooth(1, .84, ph), D, at(m[:, 0], m[:, 1])*.6+at(x, y)*.4, load)
    # Licht: Ringe drehen sich
    for key, n, R, wid, L, w0 in (("g1", 420, 100, 8, 34, .55), ("g2", 90, 33, 7.5, 18, .9)):
        D = dice(key, n, .03, hexc("#fff3a8", "#f0a92c") if n > 200 else hexc("#ffe05a", "#fffbe0")); r = D["r"]
        rad = R*np.sqrt(r[0]); a = 2*np.pi*r[1]+t*w0*(1.2-rad/140); aa = a[:, None]+LIN*np.minimum(L*D["l"]/(rad+4), 3)[:, None]
        P = path(MX+rad[:, None]*np.cos(aa), MY+rad[:, None]*np.sin(aa)*.95)
        B.put(P, wid*D["w"]*(r[2] < smooth(104, 62, rad)+.12), D, ramp(rad/128+.07*np.sin(rad/4.2), GL) if n > 200 else np.broadcast_to(hexc("#fff4b4")[0], (n, 3)), 1.4)
    # Wolkenbänke davor
    D = dice("cl", 1500, .035, ALTS); r = D["r"]
    x = (r[0]*700+26*t) % 700+MX-350; y = MY+12+r[1]*165
    xs = x[:, None]+LIN*(52*D["l"])[:, None]; xm = xs-26*t
    base = y[:, None]+.10*(xs-x[:, None])-16*(np.sin(xm/70)-np.sin((x-26*t)/70)[:, None])
    k = wolke(x, y, t)*smooth(14, 36, y-MY)*smooth(172, 130, y-MY)*smooth(350, 230, np.abs(x-MX))
    B.put(path(xs, base), 9*D["w"]*smooth(.25, .6, k), D, ramp(.12+.5*r[2], hexc("#1c3166", "#2a4a86", "#4676ac", "#8fb0b8")), 1., 3.5)

# ---------------------------------------------------------------- Wellen
def roh(q, seed):
    q = q+.18*np.sin(q*1.7+seed); fl = np.floor(q); f = q-fl
    return np.where(f < .70, (f/.70)**2.1, (1-(f-.70)/.30)**1.5)*(.72+.28*np.sin(fl*2.4+seed)), f
XG = np.arange(-220, W+220.)
def kamm(t, y0, A, L, ph, seed, c, weich=2.5):
    q = (XG-c*t)/L+ph; pk, f = roh(q, seed); pk = gaussian_filter1d(pk, weich)
    y = y0-A*pk*(1+.10*np.sin(t*.9+seed+XG/500))+A*.045*noi(XG-c*t, 0*XG, 17, 9, seed)
    return pk, gaussian_filter1d((f > .70).astype(float), 5), y
SEE = [  # y0, A, L, ph, sz, seed, Tempo, Licht, Schaum, Tiefe
    (HOR+3, 6, 90, .1, .42, 21, 14, .8, .5, 40), (HOR+24, 24, 150, .35, .5, 22, 22, .85, .7, 62),
    (HOR+62, 46, 235, .75, .62, 23, 34, .8, .85, 85), (HOR+118, 74, 330, .05, .78, 24, 48, .75, 1., 125),
    (HOR+205, 104, 470, .34, 1., 25, 66, .6, 1., 165), (HOR+325, 118, 600, .38, 1.2, 28, 84, .45, 1., 290),
    (985, 150, 760, .10, 1.45, 31, 112, .5, 1.1, 130)]
def welle(B, i, t):
    y0, A, L, ph, sz, seed, c, light, foam, tief = SEE[i]; n_ = f"w{i}"
    pk, face, cr = kamm(t, y0, A, L, ph, seed, c); I = lambda a, x: np.interp(x, XG, a); fa = A*1.7+20
    lin = lambda xs, d: y0+d+(I(cr, xs)-y0)*np.exp(-d/fa)
    B.fill(np.concatenate([path(XG, cr+1), [[W+220, H+60], [-220, H+60]]]), SEA[1])
    WW = W+300; fl = WW*(tief+A*.4)
    def seeds(D, v): return (D["r"][0]*WW+v*c*t) % WW-150
    def ton(D, x, d, xm):
        n1 = noi(xm, d, 38*sz, 16*sz, seed); p = I(pk, x); ff = I(face, x)*np.exp(-d/(A*1.1))
        v = .07+.36*(.5+.5*np.sin(d/(5.2*sz)+n1*1.1))+.50*np.exp(-d/(A*.42+6))*p*(1-.5*ff)-.10*ff+.05*n1-.10*smooth(A*.8, A*2.4, d)
        re = np.exp(-((x-MX+15)/(58+(y0+d-HOR)*.22))**2)*light*smooth(-.35, .8, np.sin(d/(3.4*sz)+n1*2+t*2.2))
        return mix(ramp(v, SEA), hexc("#efcf63")[0], np.clip(re, 0, .9)), n1, p, ff
    for key, cov, LL, wid, jit, load in (("a", 2., 46*sz, 9.5*sz, .03, .9), ("b", 2.2, 36*sz, 5.6*sz, .05, 1.05)):
        D = dice(n_+key, cov*fl/(LL*wid), jit, ALTW); x = seeds(D, .7); d = D["r"][1]*tief
        xs = x[:, None]+LIN*(LL*D["l"])[:, None]; col, *_ = ton(D, x, d, D["r"][0]*WW)
        B.put(path(xs, lin(xs, d[:, None]+wid*.35)), wid*D["w"], D, col, load)
    weiss = lambda D: mix(np.broadcast_to(FOAM[0], (D["n"], 3)), hexc("#9fd2d2")[0], np.clip(D["r"][5]*1.1-.2, 0, 1))
    # Schaumadern
    LL, wid = 24*sz, 2.6*sz; D = dice(n_+"v", 1.5*foam*WW*min(tief, A*2.6)/(LL*wid), .05, FOAM); x = seeds(D, .7); d = D["r"][1]*min(tief, A*2.6); xm = D["r"][0]*WW
    _, n1, p, ff = ton(D, x, d, xm)
    pr = smooth(.55, .98, np.sin(d/(7*sz)+n1*2.6+xm/(140*sz)))*np.exp(-d/(A*1.1))*(.1+p+.7*ff)*smooth(-.4, .9, noi(xm, d, 34*sz, 20*sz, seed+9))
    xs = x[:, None]+LIN*(LL*D["l"])[:, None]
    B.put(path(xs, lin(xs, d[:, None])), wid*D["w"]*smooth(0, .14, pr-D["r"][2]), D, weiss(D), 1.3)
    # Kamm
    LL, wid = 22*sz, 5*sz; D = dice(n_+"k", 1.9*foam*WW*22*sz/(LL*wid), .04, FOAM); x = seeds(D, 1.); p = I(pk, x)
    d = D["r"][1]*(2+(15+22*I(face, x))*sz*p**1.5*(1+.4*noi(D["r"][0]*WW, 0*x, 38*sz, 9, seed)))
    xs = x[:, None]+LIN*(LL*D["l"])[:, None]
    B.put(path(xs, lin(xs, np.maximum(d, 0)[:, None])), wid*D["w"]*smooth(.16, .34, p), D, weiss(D), 1.5)
    # Kontur
    D = dice(n_+"n", WW/(52*sz), .03); x = (np.arange(D["n"])*WW/D["n"]+c*t) % WW-150; xs = x[:, None]+LIN*58*sz
    B.put(path(xs, I(cr, xs)+1.5), 1.6*sz*D["w"], D, np.broadcast_to(NAVY, (D["n"], 3)), .8)
    # vom Wind abgerissene Gischt
    D, r, age, tb = parts(n_+"g", 1000*foam/(sz+.3), .5+.45*sz, t); x = r[1]*WW-150
    pb, _ = roh((x-c*tb)/L+ph, seed); life = .5+.45*sz; q = age/life
    vx = (c+(50+130*r[2])*sz); vy = -(18+75*r[3]**2)*sz; s = np.linspace(0, .045, 4)[None]+age[:, None]
    B.put(path(x[:, None]+vx[:, None]*s, (y0-A*pb+r[4]*5*sz)[:, None]+vy[:, None]*s+75*sz*s**2), 2.8*sz*D["w"]*smooth(.58, .72, pb)*smooth(1, .5, q)*smooth(0, .08, q), D, FOAM[(r[5]*5).astype(int)], 1.3, .8+.5*sz)

# ---------------------------------------------------------------- Boot
def spl(p, n):
    tck, _ = splprep(np.array(p, float).T, s=0, k=min(3, len(p)-1)); return np.stack(splev(np.linspace(0, 1, n), tck), 1)
def lage(t):
    y0, A, L, ph, sz, seed, c = SEE[4][:7]; _, _, y = kamm(t, y0, A, L, ph, seed, c, 60)
    y = gaussian_filter1d(y, 40); a = np.interp([BX-60, BX, BX+60], XG, y)
    return a[1]-26, float(np.clip(np.arctan2(a[2]-a[0], 120)*.75-.06+.05*np.sin(t*2.3), -.42, .34))
def boot(B, t):
    cy, rot = lage(t); cx = BX+9*np.sin(t*.7); k = 1.25; R = np.array([[np.cos(rot), np.sin(rot)], [-np.sin(rot), np.cos(rot)]])
    T = lambda p: (np.asarray(p, float)@R)*k+[cx, cy]
    bl = 1+.07*np.sin(t*3.1)+.03*np.sin(t*7.3)
    def flaeche(key, pts, cols, ang, wid, L):
        pts = np.asarray(pts); lo, hi = pts.min(0), pts.max(0); B.fill(T(pts), hexc(*cols).mean(0))
        D = dice("b"+key, 5*np.prod(hi-lo)/(wid*L), .035, hexc(*cols)); p = lo+D["r"][:2].T*(hi-lo); poly = pts.astype(np.float32).reshape(-1, 1, 2)
        ok = np.array([cv2.pointPolygonTest(poly, (float(a), float(b)), True) for a, b in p])
        h = np.minimum(L*D["l"]/2, np.maximum(ok, 0)*1.7+2)[:, None]*LIN*2
        B.put(T((p[:, None]+np.stack([h*np.cos(ang), h*np.sin(ang)], -1)).reshape(-1, 2)).reshape(-1, K, 2), wid*k*D["w"]*(ok > wid*.3), D, ramp((p[:, 0]-lo[0])/(hi-lo)[0]+D["j2"][:, 0], hexc(*cols)), 1.25)
    def strich(key, pts, col, wid):
        D = dice("l"+key, 1, .02); B.put(T(pts)[None], wid*k, D, np.array(col)[None], 1.1)
    strich("m", np.linspace([-4, 0], [-2, -118], 12), hexc("#3a2018")[0], 4)
    s = np.concatenate([spl([[2, -112], [30*bl, -80], [56*bl, -46], [64, -18]], 24), spl([[64, -18], [40, -12], [18, -12], [2, -14]], 16)])
    flaeche("s", s, ["#a8391f", "#d9622a", "#ee9a3a", "#f6c65a"], 1.15, 4.4, 26); strich("s", np.concatenate([s, s[:1]]), NAVY, 2)
    for a in (.35, .68): strich(f"r{a}", np.linspace([2, -112+98*a], [6+54*a**.8, -112+96*a**1.05], 12), hexc("#7a2a1c")[0], 1.6)
    j = np.concatenate([spl([[-6, -100], [-22-5*(bl-1)*10, -62], [-50, -18]], 14), [[-26, -14], [-8, -16], [-6, -100]]])
    flaeche("j", j, ["#e9d9a0", "#f7edc4", "#d9b768"], 2.05, 3.8, 20); strich("j", j, NAVY, 1.7)
    for hx in (-24, 26):
        strich(f"h{hx}", np.linspace([hx, 0], [hx+2, -13], 6), hexc("#1c2f66")[0], 9); strich(f"k{hx}", np.linspace([hx+1, -14], [hx+4, -20], 6), hexc("#d99a5a")[0], 5.5)
    hu = np.concatenate([spl([[-66, -14], [-30, -3], [20, -2], [74, -16]], 24), spl([[74, -16], [62, 14], [20, 25], [-30, 22], [-56, 8], [-66, -14]], 30)])
    flaeche("h", hu, ["#3b2130", "#6e2f2a", "#2c4a63", "#1c2a50"], .05, 4, 30)
    strich("g", spl([[-62, -10], [-30, 2], [20, 3], [70, -11]], 24), hexc("#f0c04a")[0], 3.6); strich("t", spl([[-58, 0], [-28, 9], [20, 10], [66, -3]], 24), hexc("#4f9a8c")[0], 2.6)
    strich("u", hu, NAVY, 2.4)
    fx = np.linspace(0, 34, 16); strich("f", path(-2+fx, -119-fx*.1+3.4*np.sin(fx/5.5-t*11)*fx/20), hexc("#d8432c")[0], 4.5)
    # Bugwelle: spritzt, wenn der Bug fällt
    D, r, age, tb = parts("bug", 260, .75, t); st = _c.setdefault("stoss", [np.maximum(0, (lage(q/20.+.05)[0]-lage(q/20.-.05)[0])/.1) for q in range(-20, 211)])
    m = np.interp(tb*20, np.arange(-20, 211), st); kraft = .35+smooth(5, 45, m); q = age/.75; s_ = np.linspace(0, .05, 4)[None]+age[:, None]
    a = -2.9+2.1*r[1]; v = (40+130*r[2])*kraft; bug = T([[-56, 4]])[0]
    P = path(bug[0]+(v*np.cos(a))[:, None]*s_, bug[1]+(v*np.sin(a))[:, None]*s_+150*s_**2)
    B.put(P, 3.6*D["w"]*smooth(1, .55, q), D, FOAM[(r[3]*5).astype(int)], 1.4)

# ---------------------------------------------------------------- Große Welle: richtet sich auf, kippt, bricht
I0 = [(430, 372), (402, 340), (362, 336), (318, 372), (292, 455), (312, 575), (402, 702), (610, 805), (900, 875), (1960, 915)]
O0 = [(430, 372), (415, 312), (352, 268), (250, 262), (135, 322), (62, 460), (62, 700), (240, 930), (640, 1110), (1960, 1230)]
I1 = [(566, 392), (520, 338), (445, 318), (372, 352), (326, 440), (334, 560), (420, 690), (610, 800), (900, 872), (1960, 912)]
O1 = [(566, 392), (548, 285), (450, 192), (300, 160), (160, 235), (70, 420), (70, 690), (240, 930), (640, 1110), (1960, 1230)]
I2 = [(655, 520), (606, 405), (505, 335), (400, 342), (334, 436), (336, 560), (420, 690), (610, 800), (900, 872), (1960, 912)]
O2 = [(655, 520), (650, 362), (540, 212), (355, 142), (178, 208), (72, 410), (70, 690), (240, 930), (640, 1110), (1960, 1230)]
_key = PchipInterpolator([0, 5.2, 10], np.array([[I0, O0], [I1, O1], [I2, O2]], float))
def kante(t):
    k = _key(np.clip(t, 0, 10)); w = np.exp(-np.arange(10)/3.5)[None, :, None]
    k = k+w*np.array([5*np.sin(t*1.3), 6*np.sin(t*1.7+1)]); k[:, :, 1] += 3*np.sin(t*1.1+np.arange(10))[None]
    out = []
    for e in k:
        p = spl(e, 700); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = np.linspace(0, s[-1], 700)
        out.append(np.stack([np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])], 1))
    return out[0], out[1]
def holen(c, u):
    f = np.clip(u, 0, 1)*699; i = np.minimum(f.astype(int), 698); g = (f-i)[..., None]; return c[i]*(1-g)+c[i+1]*g
def brecher(B, t):
    inn, out = kante(t); LG = 2500.
    ap = int(np.argmin(out[:350, 1])); uk = ap/699
    ort = lambda u, T_: holen(inn, u)*(1-np.minimum(T_, 1))[..., None]+holen(out, u)*np.minimum(T_, 1)[..., None]+np.stack([-1+0*T_, .30+0*T_], -1)*(np.maximum(T_-1, 0)*230)[..., None]
    rue = out[ap:330]; B.fill(np.concatenate([[out[ap]], [out[ap]+[-420, 126]], [[-420, 1200], [240, 1200]], rue[::-1]]), SEA[1]); B.fill(np.concatenate([inn, out[::-1]]), SEA[1])
    def ton(u, T_, um, xy):
        nB = noi(um*LG, T_*260, 60, 26, 40); U = u*1.22; bd = .5+.5*np.sin(T_*46+nB*.8)
        v = .05+.38*bd+.50*np.exp(-T_/.24)*smooth(.75, .25, U)+.12*np.exp(-((T_-.55)/.2)**2)-.12*smooth(.8, 1.3, T_)+.04*nB
        c = mix(ramp(v, SEA), hexc("#7fc79a")[0], .55*np.exp(-((T_-.20)/.13)**2)*smooth(.62, .3, U)*smooth(.02, .14, U)*bd)
        c = mix(c, hexc("#0e2a55")[0], .55*np.exp(-T_/.07)*smooth(.10, .2, U)*smooth(.5, .36, U))
        return mix(c, hexc("#e9cc66")[0], .5*np.exp(-((xy[:, 0]-MX)/170)**2)*smooth(.3, .9, np.sin(T_*60+nB+t*2))*smooth(.55, .68, U)), nB, U
    v = 95/LG
    def saat(key, n, jit, alt, Tm, hinten=False):
        D = dice(key, n, jit, alt); um = D["r"][0]; u = (um*1.1-v*t*(1+.25*D["r"][3])) % 1.1-.04
        T_ = D["r"][1]*Tm; return D, um, u, T_
    # Rücken zuerst, dann die Wand
    for hint, key, n, LL, wid, jit, load in ((1, "ra", 1500, 90, 14, .03, 1.), (1, "rb", 2200, 66, 8, .05, 1.1), (0, "ha", 2300, 95, 14, .03, 1.), (0, "hb", 5600, 70, 8, .05, 1.15)):
        D, um, u, T_ = saat(key, n, jit, ALTW, 1.)
        if hint: T_ = 1+T_*1.9; u = uk+(u+.04)/1.1*(.62-uk)
        us = u[:, None]+LIN*(LL*D["l"]/LG)[:, None]; gut = (us[:, 0] > uk-.004) if hint else (us[:, -1] > .012)
        P = ort(np.maximum(us, .0), np.repeat(T_[:, None], K, 1)); c, *_ = ton(u, T_, um, P[:, K//2])
        eng = 1. if hint else smooth(0, .05, u)*.75+.25
        B.put(P, wid*D["w"]*gut*eng, D, c, load)
    weiss = lambda D: mix(np.broadcast_to(FOAM[0], (D["n"], 3)), hexc("#93cdd0")[0], np.clip(D["r"][5]*1.1-.2, 0, 1))
    D, um, u, T_ = saat("hv", 7500, .04, FOAM, 1.); us = u[:, None]+LIN*(62*D["l"]/LG)[:, None]; P = ort(np.maximum(us, 0), np.repeat(T_[:, None], K, 1))
    U = u*1.22; um2 = um*LG
    pr = smooth(.35, .98, np.sin(T_*50+noi(um2, T_*260, 44, 20, 43)*1.5+um*9))*(.3+.7*smooth(.7, .1, U))*(1-.5*smooth(.75, 1.2, T_))*smooth(-.3, 1., noi(um2, T_*260, 90, 40, 44))
    B.put(P, 3.5*D["w"]*smooth(0, .15, pr-D["r"][2])*(us[:, 0] > .004), D, weiss(D), 1.4)
    D = dice("hk", 16, .02); u = .045+np.arange(16)/16*.5; us = u[:, None]+LIN*.034
    B.put(holen(inn, us), 3.2*D["w"], D, np.broadcast_to(NAVY, (16, 3)), .8)
    # Schaumfuß am Übergang zur See
    D, um, u, _ = saat("hf", 1500, .04, FOAM, 1.); T_ = .001+D["r"][1]*(.045+.04*noi(um*LG, 0*um, 60, 9, 47)); us = u[:, None]+LIN*(28*D["l"]/LG)[:, None]
    P = ort(us, np.maximum(np.repeat(T_[:, None], K, 1), 0)); P[..., 1] += 3*np.sin(P[..., 0]/17)
    B.put(P, 6*D["w"]*smooth(.36, .45, u)*smooth(-.9, .1, noi(um*LG, 0*um, 60, 9, 47)), D, weiss(D), 1.5)
    # Schaumkrone: rollt über die Lippe
    reif = .6+.4*smooth(0, 4.5, t); vc = 150/LG; uE = uk+.17
    D = dice("kr", 1500, .04, FOAM); r = D["r"]; um = r[0]*.36; u = (um-vc*t) % .36; ic = u/uE
    br = reif*(50*np.clip(1-ic, 0, 1)**.7*(1+.4*np.sin(um*180)+.3*noi(um*LG, 0*um, 22, 9, 46)))
    p = holen(out, u); q = holen(out, np.minimum(u+.004, 1))-holen(out, np.maximum(u-.004, 0)); ta = np.arctan2(q[:, 1], q[:, 0]); nn = np.stack([-np.sin(ta), np.cos(ta)], 1)
    inw = np.sign(((holen(inn, u)-p)*nn).sum(1)+1e-6)[:, None]*nn
    p = p+inw*(r[1]*br-5)[:, None]; a = ta+.9*np.sin(r[2]*6.28+t*2.6)+np.pi; bog = (r[3]-.5)*2.4
    s = LIN*(24*D["l"])[:, None]; aa = a[:, None]+bog[:, None]*LIN; P = p[:, None]+np.stack([s*np.cos(aa), s*np.sin(aa)], -1)
    B.put(P, 7.5*D["w"]*smooth(1., .8, ic)*smooth(-.0, .012, u)*reif, D, np.where((r[1] > .72)[:, None], hexc("#86bfcf"), weiss(D)), 1.6)
    # Schaumfinger
    D = dice("fi", 46, .03, FOAM); r = D["r"]; u = (np.arange(46)/46*.26-vc*t) % .26; e = smooth(0, .02, u)*smooth(.26, .2, u); p = holen(out, u)
    q = holen(out, np.maximum(u-.004, 0))-holen(out, u+.004); a0 = np.arctan2(q[:, 1], q[:, 0])-.5+.35*np.sin(t*2+r[0]*6.28); L_ = (18+30*r[1])*reif
    th = a0[:, None]+np.linspace(0, 1.9, K)[None]; P = p[:, None]+np.cumsum(np.stack([np.cos(th), np.sin(th)], -1), 1)*(L_/K)[:, None, None]
    B.put(P, (4+3.5*r[2])*e, D, FOAM[(r[3]*4).astype(int)], 1.7); B.put(P+[2, 4], 2.*e, D, np.broadcast_to(hexc("#5fa9bd")[0], (46, 3)), 1.)
    # Gischt vom Kamm: kennt die Form zum Zeitpunkt ihrer Geburt
    if "tab" not in _c: _c["tab"] = np.stack([kante(q/10.-2)[1][:260] for q in range(0, 131)])
    D, r, age, tb = parts("hg", 1500, 1.25, t); i = (r[1]**1.4*140).astype(int); p = _c["tab"][np.clip((tb+2)*10, 0, 130).astype(int), i]
    lippe = smooth(60, 0, i); a = -.75+.9*lippe+(r[2]-.5)*1.3; v_ = (45+165*r[3]**1.4); s = np.linspace(0, .045, 4)[None]+age[:, None]; q = age/1.25
    P = p[:, None]+np.stack([(v_*np.cos(a)+45)[:, None]*s, (v_*np.sin(a))[:, None]*s+(110+80*lippe)[:, None]*s**2], -1)
    st = .5+.5*smooth(.5, 5, tb); B.put(P, 4.4*D["w"]*smooth(1, .5, q)*smooth(0, .05, q)*(r[4] < st), D, FOAM[(r[5]*5).astype(int)], 1.6, 1.7)

yy, xx = np.mgrid[0:PH, 0:PW]; WEAVE = (np.sin(2*np.pi*xx/4.8)*np.sin(2*np.pi*yy/4.8)).astype(np.float32); del yy, xx
def male(t):
    B = Bild(t); himmel(B, t)
    for i in range(4): welle(B, i, t)
    boot(B, t); welle(B, 4, t); welle(B, 5, t); brecher(B, t); welle(B, 6, t)
    return cv2.resize(finish(B.cv, cv2.GaussianBlur(B.h, (0, 0), .55), WEAVE), (OW, OH), interpolation=cv2.INTER_AREA)
def job(a): cv2.imwrite(f"{a[1]}/{a[0]:04d}.jpg", male(a[0]/FPS), [cv2.IMWRITE_JPEG_QUALITY, 97])

if __name__ == "__main__":
    if sys.argv[1] == "bild": cv2.imwrite(sys.argv[3], male(float(sys.argv[2])))
    else:
        from multiprocessing import Pool
        o = sys.argv[2]; os.makedirs(o, exist_ok=True); a, b = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, int(FPS*DUR))
        with Pool(4) as p: p.map(job, [(f, o) for f in range(a, b) if not os.path.exists(f"{o}/{f:04d}.jpg")], chunksize=2)
