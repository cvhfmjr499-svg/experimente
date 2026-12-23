"""Rendert den Film: python3 film.py standbild 3.5 9  |  python3 film.py film aus.mp4 [halb]"""
import math, os, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
import numba as nb
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.ndimage import gaussian_filter, uniform_filter
import modell as M

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, FRAMES = 1080, 1920, 30, 451
CW, CH, SUB = 6, 9, 3                        # Zeichenzelle und Abtastung in Pixeln
GW, GH = W // SUB, 642                       # 642 * 3 = 1926, wird auf 1920 beschnitten
NAME, NAME_Y, DOWN = "Farzana", 1475, 122    # DOWN: Strauss sitzt tiefer als im Original
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-%s.ttf"
WORDS = ["peony{}petal[]", "peony()bloom{}", "pollen", "leaf()", "paper", "ribbon", "morpho&fly", "body"]
D = 9.0

yaw = PchipInterpolator([0, 3.3, 5, 7, 8.5, 10.5, 13, 14, 15.1], [-95, 0, 50, 110, 137, 168, 310, 354, 390])
zoom = PchipInterpolator([0, 5.0, 6.13, 7.13, 8.13, 10.85, 11.9, 13.1, 13.8, 15.1], [292, 292, 345, 480, 680, 720, 590, 315, 292, 292])
tilt = PchipInterpolator([0, 5, 8.1, 10.9, 13.3, 15.1], [17, 17, 29, 29, 17, 17])
midy = PchipInterpolator([0, 5, 8.1, 10.9, 13.3, 15.1], [600, 600, 890, 890, 600, 600])
FLY = np.array([  # Zeit, x, y (gemessen im Original, 720er Breite)
    [-.2, 90, 520], [0, 100, 497], [.2, 86, 449], [.4, 24, 439], [.6, 24, 492], [.8, 48, 559], [1, 209, 595],
    [1.2, 400, 564], [1.4, 552, 468], [1.6, 588, 379], [1.8, 564, 283], [2, 461, 221], [2.2, 348, 168], [2.4, 233, 168],
    [2.6, 156, 137], [2.8, 108, 163], [3, 96, 156], [3.2, 149, 156], [3.4, 204, 149], [3.6, 257, 125], [3.8, 329, 113],
    [4, 444, 60], [5, 590, 66], [6, 660, 75], [6.6, 800, 20], [7.5, 1000, -200], [11.2, -300, -60], [12.2, -60, 100], [13, 150, 120],
    [14, 270, 125], [15.1, 380, 90]])
fly = CubicSpline(FLY[:, 0], FLY[:, 1:] * 1.5 + [0, DOWN])
LIGHT = M.normalize(np.array([-0.50, 0.72, 0.62]))


@nb.njit(fastmath=True, cache=True)
def splat(P, R, T, S, cx, cy, depth, buf, foot, limit, pale, stride):
    h, w = depth.shape
    for i in range(0, P.shape[0], stride):
        if P[i, 10] > limit:
            continue
        a, b, c = P[i, 0], P[i, 1], P[i, 2]
        z = R[2, 0] * a + R[2, 1] * b + R[2, 2] * c + T[2]
        f = S * D / (D - z)
        x = cx + f * (R[0, 0] * a + R[0, 1] * b + R[0, 2] * c + T[0])
        y = cy - f * (R[1, 0] * a + R[1, 1] * b + R[1, 2] * c + T[1])
        x0, y0 = int(math.floor(x - foot / 2 + .5)), int(math.floor(y - foot / 2 + .5))
        if x0 < -foot or y0 < -foot or x0 >= w or y0 >= h:
            continue
        a, b, c = P[i, 3], P[i, 4], P[i, 5]
        nx = R[0, 0] * a + R[0, 1] * b + R[0, 2] * c
        ny = R[1, 0] * a + R[1, 1] * b + R[1, 2] * c
        nz = R[2, 0] * a + R[2, 1] * b + R[2, 2] * c
        q = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
        if nz < 0:
            q = -q
        for yy in range(max(0, y0), min(h, y0 + foot)):
            for xx in range(max(0, x0), min(w, x0 + foot)):
                if z > depth[yy, xx]:
                    depth[yy, xx] = z
                    o = buf[yy, xx]
                    o[0] = nx / q; o[1] = ny / q; o[2] = nz / q
                    o[3] = P[i, 6] + (1.0 - P[i, 6]) * pale
                    o[4] = P[i, 7] + (.80 - P[i, 7]) * pale
                    o[5] = P[i, 8] + (.83 - P[i, 8]) * pale
                    o[6] = P[i, 9]


@nb.njit(fastmath=True, cache=True)
def shadow_splat(P, R, T, B, sm, limit, stride):
    n = sm.shape[0]
    Q = B @ R
    t = B @ T
    for i in range(0, P.shape[0], stride):
        if P[i, 10] > limit:
            continue
        a, b, c = P[i, 0], P[i, 1], P[i, 2]
        x = int((Q[0, 0] * a + Q[0, 1] * b + Q[0, 2] * c + t[0]) * n / 6 + n / 2)
        y = int((Q[1, 0] * a + Q[1, 1] * b + Q[1, 2] * c + t[1]) * n / 6 + n / 2)
        z = Q[2, 0] * a + Q[2, 1] * b + Q[2, 2] * c + t[2]
        for yy in range(max(0, y), min(n, y + 2)):
            for xx in range(max(0, x), min(n, x + 2)):
                if z > sm[yy, xx]:
                    sm[yy, xx] = z


@nb.njit(fastmath=True, cache=True)
def shadow_look(px, py, pz, mask, B, sm):
    n = sm.shape[0]
    out = np.ones(px.shape)
    for j in range(px.shape[0]):
        for i in range(px.shape[1]):
            if not mask[j, i]:
                continue
            a, b, c = px[j, i], py[j, i], pz[j, i]
            x = (B[0, 0] * a + B[0, 1] * b + B[0, 2] * c) * n / 6 + n / 2
            y = (B[1, 0] * a + B[1, 1] * b + B[1, 2] * c) * n / 6 + n / 2
            z = B[2, 0] * a + B[2, 1] * b + B[2, 2] * c
            s = 0.
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    u, v = int(x + dx * 1.5), int(y + dy * 1.5)
                    if 0 <= u < n and 0 <= v < n and sm[v, u] > z + .05:
                        s += 1
            out[j, i] = 1 - s / 25
    return out


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


@lru_cache(1)
def scene():
    protos, items = M.build_scene()
    rng = np.random.default_rng(3)
    p0 = protos[0]
    p0[:, 10] += rng.normal(0, .022, len(p0))       # ausgefranste Baukante
    return [np.ascontiguousarray(p, dtype=np.float32) for p in protos], items, M.build_wing(), M.build_body()


@lru_cache(1)
def glyphs():
    font = ImageFont.truetype(MONO % "Bold", 9)
    out = np.zeros((128, CH, CW), np.float32)
    for c in range(33, 127):
        big = Image.new("L", (CW * 4, CH * 4))
        ImageDraw.Draw(big).text((CW * 2, CH * 2 + 1), chr(c), font=ImageFont.truetype(MONO % "Bold", 38), fill=255, anchor="mm")
        out[c] = np.asarray(big.resize((CW, CH), Image.BOX), np.float32) / 255
    return out


def view(t):
    V = rot_x(math.radians(float(tilt(t)))) @ rot_y(math.radians(float(yaw(t))))
    return V, float(zoom(t)), W / 2, float(midy(t))


def grow(t, born):
    x = np.clip((t - born) / .75, 0, 1)
    return 1 - (1 - x) ** 3 * (1 + .0 * x)


def flowers_layer(t):
    protos, items, wing, body = scene()
    V, S, cx, cy = view(t)
    pivot = np.array([0, M.DOME_Y, 0])
    depth = np.full((GH, GW), -99., np.float32)
    buf = np.zeros((GH, GW, 7), np.float32)
    B = np.stack([M.normalize(np.cross([0, 1, 0], LIGHT)), np.zeros(3), LIGHT])
    B[1] = np.cross(B[2], B[0])
    sm = np.full((420, 420), -99., np.float32)
    s3 = S / SUB
    paper_limit = (t - .80) / 1.72
    for proto, R, pos, size, born in items:
        if born is None:
            if paper_limit < -.1:
                continue
            g, limit, pale = 1., paper_limit, 0.45 * (1 - M.smoothstep(2.2, 3.0, t))
        else:
            g, limit = float(grow(t, born)), 2.
            pale = .8 * (1 - float(M.smoothstep(born + .3, born + .95, t)))
            if proto == 11: pale = 0.
            if g <= .02:
                continue
            g *= 1 + .006 * math.sin(t * 1.7 + pos[0] * 5)
        T = V @ (pos - pivot)
        A = V @ R * (size * g)
        axis = V @ R[:, 1]
        P = protos[proto]
        shadow_splat(P, A, T, B, sm, limit, 4)
        if born is not None and proto != 11 and axis[2] < -.55:
            continue
        foot = 1 if s3 * size * .011 < .55 else 2
        if born is None and s3 > 150: foot = 3
        splat(P, A, T, s3, cx / SUB, cy / SUB, depth, buf, foot, limit, pale, 1)
    # Schmetterling
    fx, fy = fly(t)
    if -200 < fx < W + 200 and -200 < fy < H + 200:
        z = 1.9
        f = S * D / (D - z)
        T = np.array([(fx - cx) / f, (cy - fy) / f, z])
        vx, vy = fly(t, 1)
        flap = .25 + .95 * (.5 + .5 * math.sin(t * TAU_F))
        base = rot_z(-.5 * math.tanh(vx / 500)) @ rot_x(math.radians(58)) @ rot_y(math.pi)   # Kopf oben, Oberseite zur Kamera
        k = .27 * 292 / S * (1 + .25 * (S / 292 - 1))
        for side in (1, -1):
            A = base @ rot_z(side * flap * .95) @ np.diag([side, 1, 1]) * k
            splat(wing, A, T, s3, cx / SUB, cy / SUB, depth, buf, 2, 2., 0., 1)
        splat(body, base * k, T, s3, cx / SUB, cy / SUB, depth, buf, 1, 2., 0., 1)
    return shade(depth, buf, sm, B, S, cx, cy)


TAU_F = math.tau * 3.1


def shade(depth, buf, sm, B, S, cx, cy):
    hit = depth > -50
    z = np.where(hit, depth, -3.)
    f = S / SUB * D / (D - z)
    jj, ii = np.mgrid[0:GH, 0:GW]
    px, py = (ii - cx / SUB) / f, (cy / SUB - jj) / f
    sh = shadow_look(px, py, z, hit, B, sm)
    n, col, mat = buf[..., :3], buf[..., 3:6], buf[..., 6]
    nl = n @ LIGHT.astype(np.float32)
    wing = hit & (mat >= M.WING)
    sh = np.where(wing, 1, sh)
    diff = np.clip((nl + .30) / 1.30, 0, 1)
    k = S / 292
    ao = np.ones_like(z)
    for sig, gain in ((2.2 * k, 3.2), (6 * k, 1.5)):       # Falten und Luecken abdunkeln
        ao -= np.clip(gaussian_filter(z, sig) - z - .012, 0, .28) * gain
    ao = np.where(wing, 1, np.clip(ao, .22, 1))
    lum = (.44 + .16 * n[..., 1]) * ao + 1.06 * diff * (.25 + .75 * sh) * (.45 + .55 * ao)
    lum = np.where(wing, .75 + .45 * np.clip(nl, 0, 1), lum)
    warm = np.stack([1.02 + 0 * lum, .985 + .02 * sh, .97 + .02 * sh], -1)
    base = np.clip(col, 0, 1) ** 2.0
    bounce = np.where(wing[..., None], 1, M.mix(base ** .55, 1., np.clip(lum, 0, 1)[..., None]))   # warme, satte Schatten
    lin = base * lum[..., None] * bounce * warm * 1.12
    half = M.normalize(LIGHT + np.array([0, 0, 1.]))
    spec = np.clip(n @ half, 0, 1) ** 38 * sh * np.where(mat == M.GOLD, .35, .10)
    lin = lin + spec[..., None]
    return hit, lin, mat, z


def ascii_layer(hit, lin, mat):
    rows, cols, r, c = GH // 3, GW // 2, 3, 2
    cut = lambda a: a[:rows * r, :cols * c].reshape(rows, r, cols, c, *a.shape[2:])
    cov = cut(hit).mean((1, 3))
    c3 = (cut(lin * hit[..., None]).sum((1, 3))) / np.maximum(cut(hit).sum((1, 3)), 1)[..., None]
    m = cut(mat)[:, 1, :, 0].astype(int)
    m = np.where(cut(hit)[:, 1, :, 0], m, cut(mat).max((1, 3)).astype(int))
    c3 = np.clip(c3, 0, 1.2) ** (1 / 2.0)
    on = cov >= .34
    text = np.zeros((rows, cols), int)
    cc = np.arange(cols)
    for i, w in enumerate(WORDS):
        codes = np.array([ord(x) for x in w])
        for row in range(rows):
            text[row] = np.where(m[row] == i, codes[(cc + row * 5) % len(w)], text[row])
    g = glyphs()[text].transpose(0, 2, 1, 3).reshape(rows * CH, cols * CW)[..., None]
    big = lambda a: a.repeat(CH, 0).repeat(CW, 1)
    c3 = big(c3 * on[..., None])
    return np.clip(c3 * .70 + g * (c3 * .66 + .05 * (c3 > 0)), 0, 1)


@lru_cache(1)
def dust():
    protos, items, _, _ = scene()
    rng = np.random.default_rng(9)
    P = protos[0]
    a = P[rng.integers(0, len(P), 26000)]
    pos, born = a[:, :3], .80 + a[:, 10] * 1.72
    more = [(p, b) for _, _, p, _, b in items if b]
    pick = rng.integers(0, len(more), 13000)
    p2 = np.array([more[i][0] for i in pick]) + rng.normal(0, .25, (13000, 3))
    b2 = np.array([more[i][1] for i in pick]) + .35
    pos, born = np.concatenate([pos, p2]), np.concatenate([born, b2])
    n = len(pos)
    return pos, born, rng.uniform(.35, 1.0, n), rng.normal(0, 1, (n, 2)), rng.random((n, 3))


def add_dust(img, t):
    pos, born, life, jit, r = dust()
    u = (t - (born - life)) / life
    ok = (u > 0) & (u < 1.0)
    if ok.any():
        V, S, cx, cy = view(t)
        q = (pos[ok] - [0, M.DOME_Y, 0]) @ V.T
        f = S * D / (D - q[:, 2])
        goal = np.stack([cx + f * q[:, 0], cy - f * q[:, 1]], 1)
        start = fly(np.clip(born[ok] - life[ok], -.1, 4)) + jit[ok] * 9
        e = u[ok][:, None]
        ease = e * e * (3 - 2 * e)
        swirl = np.sin(e * np.pi) * jit[ok] * 62 + np.sin(e * np.pi) * [0, 45]
        p = start + (goal - start) * ease + swirl
        c = M.mix(np.array([.62, .84, 1.]), np.array([1., .78, .86]), np.clip(e * 1.3 + r[ok][:, :1] * .4 - .2, 0, 1))
        c = c * (.35 + .65 * r[ok][:, 1:2]) * np.minimum(1, (1 - e) * 5 + .25)
        x, y = p[:, 0].astype(int), p[:, 1].astype(int)
        g = (x > 0) & (y > 0) & (x < W - 3) & (y < H - 3)
        lay = np.zeros((H, W, 3), np.float32)
        for dx in (0, 1):
            for dy in (0, 1):
                np.add.at(lay, (y[g] + dy, x[g] + dx), c[g])
        small = lay.reshape(480, 4, 270, 4, 3).mean((1, 3))
        glow = np.stack([gaussian_filter(small[..., i], 5) for i in range(3)], -1).repeat(4, 0).repeat(4, 1)
        img += glow * .6 * (1 - .8 * img)
        img += np.minimum(lay, 1) * (1 - .75 * img)
    return img


# ---------- Schriftzug ----------
@lru_cache(1)
def name_mask():
    """Glatte Schrift, weicher Schein und Schreibfortschritt (0 links .. 1 rechts, leicht schraeg)."""
    k = 3
    im = Image.new("L", (W * k, H * k))
    font = ImageFont.truetype(os.path.join(HERE, "schrift", "Allura-Regular.ttf"), 285 * k)
    ImageDraw.Draw(im).text((W * k // 2, NAME_Y * k), NAME, font=font, fill=255, anchor="mm", stroke_width=k, stroke_fill=255)
    m = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255
    ys, xs = np.nonzero(m > .1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    prog = (xx + .35 * (yy - NAME_Y) - xs.min() + 40) / (xs.max() - xs.min() + 80)
    v = np.clip((yy - ys.min()) / (ys.max() - ys.min()), 0, 1)
    near, wide = gaussian_filter(m, 7), gaussian_filter(m, 38)
    return m, near, wide / wide.max(), prog, v


def add_name(img, t):
    if t < 3.0:
        return
    m, near, wide, prog, v = name_mask()
    x = min(1, (t - 3.0) / 2.0)
    pen = (x * x * (3 - 2 * x)) * 1.15 - .05
    seen = np.clip((pen - prog) / .07, 0, 1)
    img *= (1 - np.clip(.75 * wide + .5 * near, 0, .85) * seen)[..., None]          # weicher Schatten fuer Lesbarkeit
    img += (near * .30 * seen)[..., None] * M.rgb((255, 96, 150))                    # rosa Schein
    col = M.mix(M.rgb((255, 250, 244)), M.rgb((255, 176, 204)), (v ** 1.4)[..., None])
    sweep = np.exp(-((prog - ((t - 5.5) / 4 % 1) * 1.6 + .2) / .05) ** 2) * (t > 5.5)
    col = M.mix(col, np.ones(3, np.float32), (sweep * .8)[..., None])
    a = (m * seen)[..., None]
    img[:] = img * (1 - a) + col * a
    if pen < 1.1:                                                                   # Funken an der Schreibspitze
        rng = np.random.default_rng(int(t * FPS))
        ys, xs = np.nonzero((m > .4) & (np.abs(prog - pen + .03) < .05))
        if len(xs):
            i = rng.integers(0, len(xs), 90)
            px = (xs[i] + rng.normal(0, 16, 90)).astype(int).clip(0, W - 3)
            py = (ys[i] + rng.normal(0, 16, 90)).astype(int).clip(0, H - 3)
            for dx in (0, 1):
                for dy in (0, 1):
                    img[py + dy, px + dx] = M.mix(M.rgb((255, 190, 215)), 1., rng.random((90, 1)))


def frame(i):
    t = i / FPS
    hit, lin, mat, _ = flowers_layer(t)
    out = ascii_layer(hit, lin, mat)[:H].astype(np.float32)
    if t < 4.2:
        add_dust(out, t)
    add_name(out, t)
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


def job(a):
    i, half = a
    im = frame(i)
    return np.asarray(Image.fromarray(im).resize((540, 960), Image.LANCZOS)).tobytes() if half else im.tobytes()


def main():
    if sys.argv[1] == "standbild":
        scene()
        with Pool(4) as p:
            for s, b in zip(sys.argv[2:], p.imap(job, [(round(float(s) * FPS), 0) for s in sys.argv[2:]])):
                Image.frombytes("RGB", (W, H), b).save(os.path.join(os.environ.get("ZIEL", "."), "bild_%s.png" % s))
        return
    half = "halb" in sys.argv
    size = "540x960" if half else "%dx%d" % (W, H)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", size, "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "21" if half else "17", "-pix_fmt", "yuv420p",
                           "-movflags", "+faststart", sys.argv[2]], stdin=subprocess.PIPE)
    scene(); glyphs()
    with Pool(4) as p:
        for b in p.imap(job, [(i, half) for i in range(FRAMES)], chunksize=2):
            ff.stdin.write(b)
    ff.stdin.close()
    sys.exit(ff.wait())


if __name__ == "__main__":
    main()
