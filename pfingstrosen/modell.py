"""Pfingstrosen-Strauss: alle Formen als Punktwolken aus reiner Mathematik."""
import math
import numpy as np

TAU = math.tau
GOLDEN = math.pi * (3 - math.sqrt(5))
PEONY, HEART, GOLD, LEAF, PAPER, RIBBON, WING, BODY = range(8)
DOME_Y, DOME_R = 1.66, 0.92


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t


def rgb(c):
    return np.array(c, np.float32) / 255


def normalize(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)


def sheet_normals(grid):
    du, dv = np.gradient(grid, axis=0), np.gradient(grid, axis=1)
    return normalize(np.cross(du, dv))


class Points:
    """Sammelt pos, normal, farbe, material und reihenfolge (0..1)."""

    def __init__(self):
        self.parts = []

    def add(self, pos, nrm, color, material, order):
        n = pos.reshape(-1, 3).shape[0]
        self.parts.append(np.concatenate([
            pos.reshape(n, 3), nrm.reshape(n, 3),
            np.broadcast_to(color, pos.shape).reshape(n, 3),
            np.full((n, 1), material),
            np.broadcast_to(order, pos.shape[:-1]).reshape(n, 1),
        ], 1).astype(np.float32))

    def done(self):
        return np.concatenate(self.parts)


def build_paper(points, light, dark, spacing=0.011):
    stops = [0.0, 0.17, 0.27, 0.36, 0.70, 1.0]
    radii = [0.36, 0.44, 0.17, 0.27, 1.14, 1.60]
    heights = [-0.80, -0.45, 0.0, 0.18, 1.12, 1.84]
    for layer, (corners, turn, gap) in enumerate(((5, 0.15, 0.0), (6, 0.62, 0.07))):
        a = np.linspace(0, TAU, int(TAU * 1.5 / spacing), endpoint=False)[None]
        s = np.linspace(0, 1, int(3.4 / spacing))[:, None]
        wedge = np.abs(((a / TAU * corners + turn) % 1.0) * 2 - 1)
        q = s * (0.86 + 0.20 * wedge ** 1.3)
        fold = np.sin(a * corners * 3 + 1.7 * layer) + 0.5 * np.sin(a * 23 + 2.0)
        r = np.interp(q, stops, radii) + gap * smoothstep(0.35, 0.9, q)
        r = r * (1 + 0.035 * fold * (1 - 0.5 * q)) + 0.10 * smoothstep(0.92, 1.06, q)
        y = np.interp(q, stops, heights) + 0.6 * np.clip(q - 1, 0, 1)
        grid = np.stack(np.broadcast_arrays(r * np.sin(a), y, r * np.cos(a)), -1)
        tone = 0.55 + 0.13 * fold + 0.25 * smoothstep(0.3, 1.0, q)
        tone = tone - 0.4 * np.exp(-((q - 0.27) / 0.05) ** 2)
        color = mix(dark, light, np.clip(tone, 0, 1)[..., None])
        color = mix(color, rgb((255, 232, 236)), 0.8 * smoothstep(0.985, 1.0, s)[..., None])
        points.add(grid, sheet_normals(grid), color, PAPER, (y + 0.8) / 2.9)


def build_peony(points, petals, openness, light, dark, seed, spacing=0.011):
    rng = np.random.default_rng(seed)
    guard = 13
    for k in range(petals):
        q = mix(0.52 * openness ** 3, 1, k / (petals - 1))
        outer = k >= petals - guard
        reach = 1.10 if outer else 0.50 + 0.42 * q ** 0.8
        width = 0.60 if outer else 0.24 + 0.24 * q
        lean = math.radians(mix(28, 88, q) + rng.normal(0, 4))
        close = math.radians(mix(-62, 2, q) + openness * 30 * q + rng.normal(0, 5))
        s = np.linspace(0.04, 1, int(reach * 1.25 / spacing))[:, None]
        u = np.linspace(-1, 1, int(width * 2.7 / spacing))[None]
        wave = rng.uniform(0, TAU, 4)
        lobes = 0.040 * np.sin(5 * u + wave[0]) + 0.025 * np.sin(11 * u + wave[1])
        notch = 0.09 * np.exp(-((u - rng.uniform(-0.3, 0.3)) / 0.13) ** 2)
        length = reach * (1 - 0.16 * u ** 2 + lobes - notch)
        angle = mix(lean, close, s ** 0.85)
        rise = np.cumsum(np.cos(angle), 0) / len(s)
        run = np.cumsum(np.sin(angle), 0) / len(s)
        w = width * np.sin(np.pi * np.clip(0.10 + 0.76 * s ** 1.1, 0, 1))
        ruffle = np.sin(7 * u + wave[2] + 3 * s) + 0.6 * np.sin(15 * u + wave[3])
        ruffle = ruffle * (0.030 if outer else 0.036) * s ** 3
        cup = (0.42 if outer else 0.30) * width * u ** 2 * np.sin(np.pi * s * 0.8)
        out = 0.05 + run * length - cup + ruffle * np.cos(angle)
        height = rise * length + cup * 0.35 - ruffle * np.sin(angle) - 0.10 * q
        phi = GOLDEN * k + rng.normal(0, 0.12)
        side = u * w
        x = out * math.cos(phi) - side * math.sin(phi)
        z = out * math.sin(phi) + side * math.cos(phi)
        pos = np.stack(np.broadcast_arrays(x, height, z), -1)
        veins = 0.05 * np.sin(u * 34 + wave[0]) * s
        tone = 0.95 * smoothstep(0.12, 1.0, s) + veins - 0.10 * (1 - q)
        color = mix(dark, light, np.clip(tone, 0, 1)[..., None])
        rim = smoothstep(0.90, 1.0, s) * 0.55
        color = mix(color, 0.45 * light + 0.55, rim[..., None])
        points.add(pos, sheet_normals(pos), color, PEONY if outer else HEART, q)


def tube(points, path, radius, color, material, order=1.0, ring=10):
    t = normalize(np.gradient(path, axis=0))
    a = normalize(np.cross(t, np.array([0.31, 0.2, 0.93])))
    b = np.cross(t, a)
    ang = np.linspace(0, TAU, ring, endpoint=False)[None, :, None]
    n = a[:, None] * np.cos(ang) + b[:, None] * np.sin(ang)
    r = np.broadcast_to(np.asarray(radius, float), (len(path),))[:, None, None]
    points.add(path[:, None] + n * r, n, color, material, order)


def build_stamens(points, seed, count=95):
    rng = np.random.default_rng(seed)
    for k in range(count):
        q = math.sqrt((k + 0.5) / count)
        phi, tilt = GOLDEN * k, 0.12 + 0.75 * q
        d = np.array([math.sin(tilt) * math.cos(phi), math.cos(tilt), math.sin(tilt) * math.sin(phi)])
        l = 0.44 + 0.05 * rng.normal()
        path = d * np.linspace(0.05, l, 26)[:, None] + np.array([0, 0.03, 0])
        tube(points, path, 0.011, rgb((255, 206, 110)), GOLD)
        tip = path[-1] + d * np.linspace(-0.03, 0.045, 12)[:, None]
        tube(points, tip, 0.026 * np.sin(np.linspace(0.35, 2.9, 12)), rgb((255, 172, 36)), GOLD, ring=14)


def build_leaf(points, seed, spacing=0.012):
    rng = np.random.default_rng(seed)
    s = np.linspace(0, 1, int(1.2 / spacing))[:, None]
    u = np.linspace(-1, 1, int(0.5 / spacing))[None]
    w = 0.21 * np.sin(np.pi * s ** 0.75) ** 0.9
    x = u * w
    y = 0.95 * s - 0.25 * s ** 2
    z = -0.30 * s ** 2 + 0.35 * np.abs(x) + 0.02 * np.sin(9 * s + rng.uniform(0, 6))
    pos = np.stack(np.broadcast_arrays(x, y, z), -1)
    rib = np.exp(-(u / 0.09) ** 2) + 0.35 * np.clip(np.sin(26 * (s - 0.35 * np.abs(u))), 0, 1) ** 4
    color = mix(rgb((26, 66, 34)), rgb((104, 150, 74)), np.clip(0.15 + 0.35 * s + 0.5 * rib, 0, 1)[..., None])
    points.add(pos, sheet_normals(pos), color, LEAF, s)


def build_bud(points, light, dark, seed, spacing=0.011):
    a = np.linspace(0, TAU, int(TAU * 0.4 / spacing), endpoint=False)[None]
    v = np.linspace(0.02, np.pi - 0.02, int(1.3 / spacing))[:, None]
    swirl = np.abs(((a / TAU * 5 + v * 0.55) % 1) - 0.5) * 2
    r = 0.36 * (1 + 0.10 * swirl ** 3)
    pos = np.stack(np.broadcast_arrays(r * np.sin(v) * np.cos(a), 0.42 + r * 1.08 * np.cos(v), r * np.sin(v) * np.sin(a)), -1)
    color = mix(dark, light, np.clip(0.42 + 0.5 * swirl ** 1.5, 0, 1)[..., None])
    points.add(pos, sheet_normals(pos) * -1, color, HEART, 0.5)
    for k in range(5):
        c = TAU * k / 5
        s = np.linspace(0, 1, 60)[:, None]
        u = np.linspace(-1, 1, 34)[None]
        th = np.pi - s * 1.75
        az = c + u * 0.55 * np.sin(np.pi * np.clip(s * 0.85 + 0.12, 0, 1))
        g = np.stack(np.broadcast_arrays(0.40 * np.sin(th) * np.cos(az), 0.42 + 0.42 * np.cos(th), 0.40 * np.sin(th) * np.sin(az)), -1)
        points.add(g, normalize(g - np.array([0, 0.42, 0])), mix(rgb((40, 84, 40)), rgb((120, 156, 84)), s[..., None] * np.ones((1, 34, 1))), LEAF, 0.2)


def build_ribbon(points):
    white, shade = rgb((248, 240, 232)), rgb((176, 160, 152))

    def band(path, wide, half):
        v = np.linspace(-1, 1, int(2 * half / 0.009))[None, :, None]
        pos = path[:, None] + wide[:, None] * v * half
        n = sheet_normals(pos)
        c = mix(shade, white, np.clip(0.75 + 0.25 * np.cos(v * 9), 0, 1))
        points.add(pos, n, np.broadcast_to(c, pos.shape), RIBBON, (path[:, 1:2] + 0.8) / 2.9)

    a = np.linspace(0, TAU, 260)
    ring = np.stack([0.225 * np.sin(a), 0.02 * np.sin(3 * a), 0.225 * np.cos(a)], 1)
    band(ring, np.tile([0.0, 1.0, 0.0], (260, 1)), 0.075)
    for side in (-1, 1):
        t = np.linspace(0, TAU, 260)
        loop = np.stack([side * (0.02 + 0.30 * (1 - np.cos(t)) / 1.1), 0.02 + 0.13 * np.sin(t) + 0.05 * (1 - np.cos(t)), 0.27 + 0.07 * np.sin(t / 2)], 1)
        band(loop, normalize(np.stack([0 * t, 1 + 0 * t, 0.55 + 0 * t], 1)), 0.075)
        t = np.linspace(0, 1, 220)
        tail = np.stack([side * (0.03 + 0.20 * t + 0.03 * np.sin(6 * t)), -0.66 * t, 0.28 + 0.22 * t + 0.03 * np.sin(8 * t)], 1)
        band(tail, normalize(np.stack([1 + 0 * t, side * 0.3 + 0 * t, 0.2 + 0 * t], 1)), 0.055)
    b = np.linspace(-0.07, 0.07, 30)
    tube(points, np.stack([b, 0.02 + 0 * b, 0.29 + 0 * b], 1), 0.065 * np.cos(b * 14), white, RIBBON, 0.28, 40)


def build_wing():
    """Ein Morpho-Fluegelpaar (rechte Seite) in der x-z-Ebene."""
    from scipy.interpolate import splev, splprep
    from scipy.ndimage import distance_transform_edt
    from PIL import Image, ImageDraw
    p = Points()
    n = 340
    g = np.linspace(-1.25, 1.25, n)
    x, z = np.meshgrid(g, g)
    fore = [(0, .10), (.22, .52), (.62, .92), (1.02, 1.08), (1.12, .92), (.98, .55), (.86, .22), (.55, .02), (.2, -.02)]
    hind = [(0, .08), (.45, .10), (.80, .02), (.88, -.28), (.74, -.62), (.46, -.86), (.24, -.78), (.10, -.40)]
    keep, edge = np.zeros((n, n), bool), np.zeros((n, n))
    for outline in (fore, hind):
        pts = np.array(outline + outline[:1], float).T
        ex, ez = splev(np.linspace(0, 1, 260), splprep(pts, s=0, per=True)[0])
        wob = 1 + 0.018 * np.sin(np.linspace(0, 1, 260) * TAU * 17)
        im = Image.new("L", (n, n))
        ImageDraw.Draw(im).polygon([((a * w + 1.25) / 2.5 * n, (b * w + 1.25) / 2.5 * n) for a, b, w in zip(ex, ez, wob)], fill=1)
        m = np.asarray(im) > 0
        keep |= m
        edge = np.where(m, distance_transform_edt(m) / n * 2.5, edge)
    dist = np.hypot(x, z)
    ang = np.arctan2(z, x)
    c = mix(rgb((14, 78, 196)), rgb((70, 190, 255)), np.clip(1.15 - dist + 0.18 * np.sin(ang * 22), 0, 1)[..., None])
    c = np.where((edge < 0.085 * smoothstep(0.25, 0.8, dist) + 0.01)[..., None], rgb((14, 16, 30)), c)
    dots = (edge < 0.065) & (edge > 0.02) & (dist > 0.6) & (np.sin(ang * 26) > 0.45)
    c = np.where(dots[..., None], rgb((235, 244, 255)), c)
    pos = np.stack([x, 0 * x, z], -1)[keep]
    p.add(pos, np.broadcast_to([0.0, 1.0, 0.0], pos.shape), c[keep], WING, 0.0)
    return p.done()


def build_body():
    p = Points()
    t = np.linspace(-0.42, 0.36, 90)
    tube(p, np.stack([0 * t, 0 * t, t], 1), 0.055 * np.sqrt(np.clip(1 - ((t + 0.03) / 0.40) ** 2, 0.02, 1)), rgb((88, 70, 62)), BODY, ring=18)
    for s in (-1, 1):
        t = np.linspace(0, 1, 60)
        tube(p, np.stack([s * 0.20 * t, 0.04 * t, 0.34 + 0.32 * t], 1), 0.013, rgb((70, 58, 54)), BODY)
    return p.done()


def frame_for(axis, spin):
    """Drehmatrix: lokales y zeigt entlang axis (Spalten = lokale Achsen)."""
    axis = normalize(np.asarray(axis, float))
    a = normalize(np.cross(axis, [0.13, 0.05, 0.99]))
    b = np.cross(a, axis)
    c, s = math.cos(spin), math.sin(spin)
    return np.stack([a * c + b * s, axis, -a * s + b * c], 1)


def polar(az, el):
    az, el = math.radians(az), math.radians(el)
    return np.array([math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)])


# Sorten: (hell, dunkel, Blaetter, Offenheit, Staubfaeden)
KINDS = [
    ((255, 178, 204), (214, 44, 108), 50, 0.35, False),   # rosa, dicht gefuellt
    ((255, 242, 224), (246, 158, 160), 54, 0.35, False),   # creme mit rosa Herz
    ((240, 70, 128), (140, 8, 62), 32, 1.00, True),      # magenta, offen mit Gold
    ((255, 150, 128), (214, 52, 62), 34, 0.92, True),    # koralle, offen mit Gold
]
HERO_AZ = -153


def build_scene():
    """Liefert Prototypen und Instanzen [(proto, R, pos, scale, geburt, welche_art)]."""
    protos = []
    paper = Points()
    build_paper(paper, rgb((250, 176, 190)), rgb((176, 84, 108)))
    build_ribbon(paper)
    protos.append(paper.done())
    for i, (light, dark, petals, opened, gold) in enumerate(KINDS):
        for v in range(2):
            p = Points()
            build_peony(p, petals, opened, rgb(light), rgb(dark), 10 * i + v)
            if gold:
                build_stamens(p, i + v)
            protos.append(p.done())
    p = Points(); build_leaf(p, 1); protos.append(p.done())
    p = Points(); build_bud(p, rgb((255, 150, 184)), rgb((176, 30, 88)), 1); protos.append(p.done())
    p = Points()
    a = np.linspace(0, TAU, 700)[None]; v = np.linspace(0.01, 2.1, 330)[:, None]
    g = np.stack(np.broadcast_arrays(np.sin(v) * np.cos(a), np.cos(v), np.sin(v) * np.sin(a)), -1)
    vein = 0.5 + 0.5 * np.sin(a * 21 + 5 * np.sin(v * 9))[..., None] * np.ones((330, 700, 1))
    p.add(g, g, mix(rgb((38, 84, 46)), rgb((86, 140, 72)), vein), LEAF, 0.5); protos.append(p.done())

    rng = np.random.default_rng(5)
    hero = polar(HERO_AZ, 30)
    n = 19
    ax = [hero]
    for k in range(1, n):
        y = 1 - (k - 0.5) / (n - 1) * 0.92
        r = math.sqrt(max(0, 1 - y * y))
        ax.append(np.array([r * math.sin(GOLDEN * k), y, r * math.cos(GOLDEN * k)]))
    ax = np.array(ax)
    for _ in range(300):
        d = ax[:, None] - ax[None]
        l = np.linalg.norm(d, axis=-1) + np.eye(n) * 9
        push = (d / l[..., None] * np.clip(0.80 - l, 0, 1)[..., None]).sum(1)
        ax[1:] += 0.15 * push[1:]
        ax[:, 1] = np.maximum(ax[:, 1], 0.10)
        ax = normalize(ax)
    kinds = [2]
    for k in range(1, n):                     # Nachbarn sollen verschiedene Sorten sein
        near = [kinds[j] for j in np.argsort(np.linalg.norm(ax[:k] - ax[k], axis=1))[:3]]
        score = [near.count(c) * 3 + kinds.count(c) * (0.5, 0.7, 0.8, 0.9)[c] + rng.random() * 0.4 for c in range(4)]
        kinds.append(int(np.argmin(score)))
    centre = np.array([0, DOME_Y, 0])
    items = [(0, np.eye(3), np.zeros(3), 1.0, None)]
    items.append((11, np.eye(3), centre, 0.90, 2.85))
    for k in range(n):
        size = 0.56 if k == 0 else 0.50 + 0.05 * rng.random()
        born = 2.25 + 0.55 * (1 - abs(ax[k][1] - 0.2)) * rng.uniform(0.6, 1) * 0.6 + 0.35 * max(ax[k][1], 0)
        items.append((1 + kinds[k] * 2 + k % 2, frame_for(ax[k] + [0, 0.12, 0], rng.uniform(0, TAU)),
                      centre + ax[k] * (DOME_R - (0.0 if kinds[k] < 2 else 0.02)), size, born))
    m = 0
    for k in range(400):                      # Laub und Knospen in die Luecken
        a = normalize(rng.normal(size=3))
        if a[1] < 0.12 or m >= 46:
            continue
        gap = np.sort(np.linalg.norm(ax - a, axis=1))[0]
        if gap < 0.33:
            continue
        born = 2.7 + 0.4 * rng.random()
        if m % 5 == 4:
            items.append((10, frame_for(a, 0), centre + a * 1.04, 0.42, born))
        else:
            t = normalize(a - ax[np.argmin(np.linalg.norm(ax - a, axis=1))])   # weg von der Bluete
            items.append((9, frame_for(a + t * 0.2, rng.uniform(0, TAU)), centre + a * 0.86, 0.40, born))
        m += 1
    return protos, items
