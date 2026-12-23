"""Sturm-Meer als Film: jeder Pinselstrich lebt weiter und fließt mit Wasser und Wind.
python3 film.py bild <sekunde> <ausgabe.png>      einzelnes Bild
python3 film.py film <ordner> [von bis]           Einzelbilder (4 Prozesse)"""
import sys, os
import numpy as np, cv2
from numba import njit
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from scipy.interpolate import splprep, splev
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

FOAM = hexc("#f1e7c8", "#dedac2", "#bcc6b8", "#f8edcb", "#e8d5a2"); NAVY = hexc("#0d2429")[0]
SEA = hexc("#0b2126", "#103a42", "#175660", "#25736f", "#4a9482", "#8db998", "#d2dcb4")
ALTW = hexc("#091a20", "#37806f", "#1a4f60", "#a3b98c", "#4d6d72", "#285a46")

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
        s.cv = np.empty((PH, PW, 3), np.float32); s.cv[:] = hexc("#103a42")[0]; s.h = np.full((PH, PW), .3, np.float32)
        z = 1.035+.075*smooth(0, DUR*1.05, t); cx, cy = 1040, 520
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
            j=r.normal(0, jit, (n, 3))*[.8, .8, .9]*(.32 if key in ("s0", "s1", "s2", "s3", "cl") else .8)+r.normal(0, jit, (n, 1)), j2=r.normal(0, .05, (n, 1)), k=r.uniform(.1, .5, (n, 1)),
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
SKY = hexc("#2b2e34", "#42474d", "#5f6569", "#838583", "#aaa593", "#cbbf9b", "#e8d8a6")
GL = hexc("#fff3cf", "#f9dd8e", "#eec569", "#dcb873", "#c2ae84", "#a39d8a", "#858784")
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
    c = mix(c, hexc("#8d8a78")[0], .5*smooth(.6, 1.5, g)); c = mix(c, hexc("#4b4a57")[0], .45*smooth(.7, 1.6, -g))
    c = c*(1-.50*smooth(170, 0, Y)*smooth(110, 300, dM))[..., None]
    c = mix(c, ramp(dM/128+.07*np.sin(dM/4.2), GL), 1-smooth(70, 150, dM+16*noi(X, Y, 40, 18, 11)))
    c = mix(c, hexc("#ecd394")[0], .85*np.exp(-((Y-405)/22)**2)*np.exp(-((X-MX+40)/330)**2))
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
ALTS = hexc("#24282e", "#bdb397", "#686d70", "#dfca8f", "#56545f")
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
    for key, n, R, wid, L, w0 in (("g1", 330, 84, 8, 34, .55), ("g2", 90, 33, 7.5, 18, .9)):
        D = dice(key, n, .03, hexc("#fff3a8", "#f0a92c") if n > 200 else hexc("#ffe05a", "#fffbe0")); r = D["r"]
        rad = R*np.sqrt(r[0]); a = 2*np.pi*r[1]+t*w0*(1.2-rad/140); aa = a[:, None]+LIN*np.minimum(L*D["l"]/(rad+4), 3)[:, None]
        P = path(MX+rad[:, None]*np.cos(aa), MY+rad[:, None]*np.sin(aa)*.95)
        B.put(P, wid*D["w"]*(r[2] < smooth(90, 48, rad)+.12), D, ramp(rad/128+.07*np.sin(rad/4.2), GL) if n > 200 else np.broadcast_to(hexc("#fff4b4")[0], (n, 3)), 1.4)
    # Wolkenbänke davor
    D = dice("cl", 1500, .035, ALTS); r = D["r"]
    x = (r[0]*700+26*t) % 700+MX-350; y = MY+12+r[1]*165
    xs = x[:, None]+LIN*(52*D["l"])[:, None]; xm = xs-26*t
    base = y[:, None]+.10*(xs-x[:, None])-16*(np.sin(xm/70)-np.sin((x-26*t)/70)[:, None])
    k = wolke(x, y, t)*smooth(14, 36, y-MY)*smooth(172, 130, y-MY)*smooth(350, 230, np.abs(x-MX))
    B.put(path(xs, base), 9*D["w"]*smooth(.25, .6, k), D, ramp(.12+.5*r[2], hexc("#2c2f35", "#43474d", "#62666a", "#918b7b")), 1., 3.5)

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
        return mix(mix(ramp(v, SEA), hexc("#8f9384")[0], np.full(len(v), (.42, .30, .19, .09, 0, 0, 0)[i])), hexc("#ecc36c")[0], np.clip(re, 0, .9)), n1, p, ff
    for key, cov, LL, wid, jit, load in (("a", 2., 46*sz, 9.5*sz, .03, .9), ("b", 2.2, 36*sz, 5.6*sz, .05, 1.05)):
        D = dice(n_+key, cov*fl/(LL*wid), jit, ALTW); x = seeds(D, .7); d = D["r"][1]*tief
        xs = x[:, None]+LIN*(LL*D["l"])[:, None]; col, *_ = ton(D, x, d, D["r"][0]*WW)
        B.put(path(xs, lin(xs, d[:, None]+wid*.35)), wid*D["w"], D, col, load)
    weiss = lambda D: mix(np.broadcast_to(FOAM[0], (D["n"], 3)), hexc("#8ea8a2")[0], np.clip(D["r"][5]*1.1-.2, 0, 1))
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

yy, xx = np.mgrid[0:PH, 0:PW]; WEAVE = (np.sin(2*np.pi*xx/4.8)*np.sin(2*np.pi*yy/4.8)).astype(np.float32); del yy, xx
def dunst(B, t):
    y0, y1 = (int((v+B.oy)*B.S) for v in (HOR-52, HOR+62)); y = np.arange(y0, y1)/B.S-B.oy; x = np.arange(0, PW, 8)/B.S-B.ox
    X, Y = np.meshgrid(x, y); n = noi(X-22*t, Y, 120, 26, 60)+.5*noi(X-34*t, Y, 45, 14, 61)
    a = np.exp(-((Y-HOR-3-5*n)/19)**2)*np.clip(.46+.30*n, 0, .85); a = cv2.resize(a.astype(np.float32), (PW, y1-y0))[..., None]
    f = hexc("#b3ab91")[0]*(1-(g := np.exp(-((np.arange(PW)/B.S-B.ox-MX+40)/330)**2))[:, None])+hexc("#e6cf95")[0]*g[:, None]
    B.cv[y0:y1] = B.cv[y0:y1]*(1-a)+f[None].astype(np.float32)*a

def male(t):
    B = Bild(t); himmel(B, t)
    for i in range(4):
        welle(B, i, t)
        if i == 1: dunst(B, t)
    boot(B, t); welle(B, 4, t); welle(B, 5, t); welle(B, 6, t)
    return cv2.resize(finish(B.cv, cv2.GaussianBlur(B.h, (0, 0), .55), WEAVE), (OW, OH), interpolation=cv2.INTER_AREA)
def job(a): cv2.imwrite(f"{a[1]}/{a[0]:04d}.jpg", male(a[0]/FPS), [cv2.IMWRITE_JPEG_QUALITY, 97])

if __name__ == "__main__":
    if sys.argv[1] == "bild": cv2.imwrite(sys.argv[3], male(float(sys.argv[2])))
    else:
        from multiprocessing import Pool
        o = sys.argv[2]; os.makedirs(o, exist_ok=True); a, b = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, int(FPS*DUR))
        with Pool(4) as p: p.map(job, [(f, o) for f in range(a, b) if not os.path.exists(f"{o}/{f:04d}.jpg")], chunksize=2)
