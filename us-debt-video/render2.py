"""Render "$38 Trillion" in the red-photo news style (v2).

Usage: python3 render2.py <voice.mp3> <out.mp4> [--preview t1,t2,...]
Real public-domain portraits (assets/*.png) are tinted red and flicker between
silhouette and lit face; text builds letter by letter with a white flash.
"""
import math, os, subprocess, sys, wave
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
BEBAS = os.path.join(HERE, "fonts", "BebasNeue.ttf")
INTER = os.path.join(HERE, "fonts", "Inter.ttf")
W, H, FPS = 1920, 1080, 30
END = 80.4
RED = np.array([226, 0, 36], np.float32)
INK = np.array([22, 0, 6], np.float32)

# kind: "num" big word/number, "name" two-line name, "broll" photo with card, "counter"
# (start, kind, text, caption, person)
SCENES = [
    (0.00, "num", "$38 TRILLION", "U.S. national debt", "trump"),
    (2.18, "num", "NATIONAL DEBT", "total public debt outstanding", None),
    (4.58, "broll", "U.S. TREASURY  ·  FISCAL DATA|Total public debt outstanding passes $38 trillion, October 2025", "", None),
    (7.58, "num", "$112,000", "per American, roughly", None),
    (9.42, "num", "PER AMERICAN", "about 340 million people", "trump"),
    (11.64, "num", "SURPLUS", "the last federal budget surplus", None),
    (13.70, "num", "2001", "fiscal year 2001", None),
    (15.26, "num", "1981", "", None),
    (16.50, "num", "$1 TRILLION", "crossed for the first time, October 1981", "reagan"),
    (19.52, "num", "JANUARY 1989", "", None),
    (21.38, "name", "RONALD\nREAGAN", "president, 1981-1989", "reagan"),
    (22.18, "num", "$2.7T", "January 1989", "reagan"),
    (24.42, "num", "JANUARY 2001", "", None),
    (26.06, "name", "BILL\nCLINTON", "president, 1993-2001", "clinton"),
    (26.82, "num", "$5.7T", "January 2001", "clinton"),
    (28.20, "num", "JANUARY 2009", "", None),
    (29.98, "name", "GEORGE W.\nBUSH", "president, 2001-2009", "bush"),
    (30.50, "num", "$10.6T", "January 2009", "bush"),
    (31.86, "num", "2008", "", None),
    (33.64, "name", "BARACK\nOBAMA", "U.S. senator, July 2008", "obama"),
    (34.92, "num", "UNPATRIOTIC", "on the debt added under George W. Bush", "obama"),
    (37.68, "num", "JANUARY 2017", "", None),
    (39.44, "name", "BARACK\nOBAMA", "president, 2009-2017", "obama"),
    (40.82, "num", "$19.9T", "January 2017", "obama"),
    (42.42, "num", "2010", "", None),
    (43.70, "name", "MIKE\nMULLEN", "Chairman of the Joint Chiefs of Staff", "mullen"),
    (47.28, "num", "THREAT", "“the most significant threat to our national security”", "mullen"),
    (49.72, "num", "OUR DEBT", "Adm. Mike Mullen, 2010", "mullen"),
    (51.10, "num", "COVID", "2020", None),
    (52.58, "num", "JANUARY 2021", "", None),
    (54.10, "name", "DONALD\nTRUMP", "president, 2017-2021", "trump"),
    (54.76, "num", "$27.8T", "January 2021", "trump"),
    (56.34, "num", "JANUARY 2025", "", None),
    (58.20, "name", "JOE\nBIDEN", "president, 2021-2025", "biden"),
    (58.76, "num", "$36.2T", "January 2025", "biden"),
    (60.56, "num", "2024", "", None),
    (61.70, "num", "INTEREST", "net interest on the debt", None),
    (63.94, "num", "> DEFENSE", "more than the entire defense budget, fiscal year 2024", None),
    (65.32, "num", "MAY 2025", "", None),
    (67.00, "broll", "MOODY'S RATINGS  ·  MAY 16, 2025|Moody's downgrades the United States' long-term issuer rating to Aa1 from Aaa", "", None),
    (70.90, "num", "OCTOBER 2025", "", None),
    (72.78, "num", "$38 TRILLION", "", "trump"),
    (74.38, "num", "100 DAYS", "roughly one trillion more", None),
    (77.10, "counter", "", "the clock is still running", None),
]

G = {}


def init():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W * 0.5) / W) ** 2 + ((y - H * 0.42) / H) ** 2)
    G["bg"] = RED[None, None] * (1.0 - 0.28 * np.clip(d, 0, 1) ** 1.6)[..., None]
    rng = np.random.default_rng(3)
    G["grain"] = [rng.normal(0, 3.2, (H // 2, W // 2)).astype(np.float32) for _ in range(4)]
    G["people"] = {}
    G["text"] = {}


def person(name):
    if name in G["people"]:
        return G["people"][name]
    im = Image.open(os.path.join(A, name + ".png")).convert("RGBA")
    target_h = int(H * 1.0)
    s = target_h / im.height
    im = im.resize((int(im.width * s), target_h), Image.LANCZOS)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cx = int(W * 0.20)
    canvas.paste(im, (cx - im.width // 2, H - im.height + int(H * 0.04)), im)
    G["people"][name] = canvas
    return canvas


def flicker(t, seed):
    """Lit amount 0..1: mostly dark silhouette, the face flashes in and out."""
    rng = np.random.default_rng(seed)
    segs, tt = [], -1.0
    while tt < 90:
        d = rng.uniform(0.2, 0.75)
        segs.append((tt, rng.random() < 0.45))
        tt += d
    lit = 0.0
    for i, (s, on) in enumerate(segs):
        if s > t:
            prev_on = segs[i - 2][1] if i >= 2 else False
            cur_s, cur_on = segs[i - 1]
            k = min(1.0, (t - cur_s) / 0.07)
            lit = (cur_on * k + prev_on * (1 - k))
            break
    return float(lit)


def draw_person(frame, name, st, seed):
    im = person(name)
    sc = 1.0 + 0.018 * st
    a = 1 / sc
    cx, cy = W * 0.20, H
    im = im.transform((W, H), Image.AFFINE, (a, 0, cx - a * cx, 0, a, cy - a * cy), Image.BILINEAR)
    arr = np.asarray(im, np.float32) / 255.0
    lum = (0.3 * arr[..., 0] + 0.59 * arr[..., 1] + 0.11 * arr[..., 2])
    lum = np.clip((lum - 0.08) * 1.25, 0, 1)
    alpha = arr[..., 3:4]
    k = flicker(st, seed)
    shade = 0.04 + k * 0.72 * lum ** 1.35
    col = np.stack([250 * shade ** 0.9, 45 * shade ** 2.2, 55 * shade ** 2.2], -1)
    return frame * (1 - alpha) + col * alpha


def text_mask(text, size, font_path=BEBAS):
    f = ImageFont.truetype(font_path, size)
    return f


def build_text(kind, text, caption, has_person):
    """Precompute glyph placements: list of (char_mask_full_frame) and caption mask."""
    key = (kind, text, caption, has_person)
    if key in G["text"]:
        return G["text"][key]
    lines = text.split("\n")
    if kind == "name":
        size = 150
        area_x, area_w = W * 0.50, W * 0.45
    elif has_person:
        size = 300
        area_x, area_w = W * 0.40, W * 0.56
    else:
        size = 330
        area_x, area_w = W * 0.08, W * 0.84
    probe = ImageDraw.Draw(Image.new("L", (10, 10)))
    while True:
        f = ImageFont.truetype(BEBAS, size)
        widest = max(probe.textlength(l, font=f) for l in lines)
        if widest <= area_w or size < 60:
            break
        size -= 6
    asc, desc = f.getmetrics()
    lh = int(size * 0.92)
    block_h = lh * (len(lines) - 1) + asc
    y0 = H * 0.46 - block_h / 2
    glyphs = []
    for li, line in enumerate(lines):
        lw = probe.textlength(line, font=f)
        if kind == "name":
            x = area_x
        else:
            x = area_x + (area_w - lw) / 2
        y = y0 + li * lh
        for ci, ch in enumerate(line):
            if ch != " ":
                m = Image.new("L", (W, H), 0)
                ImageDraw.Draw(m).text((x, y), ch, font=f, fill=255)
                bb = m.getbbox()
                if bb:
                    glyphs.append((bb, np.asarray(m.crop(bb), np.float32) / 255.0))
            x += probe.textlength(ch, font=f) + size * 0.012
    cap = None
    if caption:
        fs = ImageFont.truetype(INTER, 24)
        try:
            fs.set_variation_by_name("Medium")
        except Exception:
            pass
        cw = probe.textlength(caption, font=fs)
        if kind == "name":
            cx = area_x
        else:
            cx = area_x + (area_w - cw) / 2
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).text((cx, y0 + block_h + 30), caption, font=fs, fill=255)
        cap = np.asarray(m, np.float32) / 255.0
    G["text"][key] = (glyphs, cap)
    return glyphs, cap


def draw_text(frame, kind, text, caption, has_person, lt, out):
    glyphs, cap = build_text(kind, text, caption, has_person)
    n = max(1, len(glyphs))
    step = min(0.045, 0.32 / n)
    ink = np.zeros((H, W), np.float32)
    white = np.zeros((H, W), np.float32)
    for i, (bb, m) in enumerate(glyphs):
        ct = lt - i * step
        if ct <= 0:
            continue
        a = min(1.0, ct / 0.06)
        flash = max(0.0, 1.0 - ct / 0.14)
        x0, y0, x1, y1 = bb
        ink[y0:y1, x0:x1] = np.maximum(ink[y0:y1, x0:x1], m * a * (1 - flash))
        white[y0:y1, x0:x1] = np.maximum(white[y0:y1, x0:x1], m * a * flash)
    blur = max(0.0, 1.0 - lt / 0.25) * 9
    if blur > 0.4:
        ink = np.asarray(Image.fromarray((ink * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur)), np.float32) / 255
    if cap is not None:
        ink = np.maximum(ink, cap * min(1.0, max(0.0, (lt - 0.15) / 0.2)) * 0.9)
    ink *= out
    white *= out
    frame = frame * (1 - ink[..., None]) + INK * ink[..., None]
    frame = frame * (1 - white[..., None]) + np.array([255, 235, 238], np.float32) * white[..., None]
    return frame


def draw_broll(frame, text, lt, nxt_in):
    if "broll" not in G:
        im = Image.open(os.path.join(A, "treasury.jpg")).convert("L")
        s = (W * 1.15) / im.width
        G["broll"] = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    im = G["broll"]
    sc = 1.0 + 0.02 * lt
    ox = (im.width - W / sc) / 2 + 30 * lt
    oy = (im.height - H / sc) / 2
    crop = im.transform((W, H), Image.AFFINE, (1 / sc, 0, ox, 0, 1 / sc, oy), Image.BILINEAR)
    lum = np.asarray(crop, np.float32) / 255.0
    lum = np.clip((lum - 0.1) * 1.1, 0, 1)
    col = np.stack([40 + 215 * lum ** 0.9, 10 + 40 * lum ** 2, 14 + 50 * lum ** 2], -1)
    frame = col
    # news card
    src, head = text.split("|")
    a = min(1.0, max(0.0, (lt - 0.35) / 0.25))
    if a > 0:
        rise = (1 - a) * 18
        bw, bh = 640, 190
        x0, y0 = int(W / 2 - bw / 2), int(H * 0.43 - bh / 2 + rise)
        box = np.zeros((H, W), np.float32)
        box[y0:y0 + bh, x0:x0 + bw] = 1
        frame = frame * (1 - 0.82 * a * box[..., None]) + np.array([236, 70, 92], np.float32) * (0.82 * a * box[..., None])
        m = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(m)
        f1 = ImageFont.truetype(INTER, 17)
        f2 = ImageFont.truetype(INTER, 27)
        try:
            f2.set_variation_by_name("Bold")
        except Exception:
            pass
        d.text((x0 + 26, y0 + 22), src, font=f1, fill=170)
        words, line, ly = head.split(), "", y0 + 56
        for w_ in words:
            trial = (line + " " + w_).strip()
            if d.textlength(trial, font=f2) > bw - 52:
                d.text((x0 + 26, ly), line, font=f2, fill=255); ly += 36; line = w_
            else:
                line = trial
        d.text((x0 + 26, ly), line, font=f2, fill=255)
        tm = np.asarray(m, np.float32)[..., None] / 255.0 * a
        frame = frame * (1 - tm) + INK * tm
    return frame


def counter(frame, lt, caption):
    v = 38_400_000_000_000 + int(lt * 116_000_000)
    s = f"${v:,}"
    f = ImageFont.truetype(BEBAS, 200)
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    tw = d.textlength(s, font=f)
    d.text(((W - tw) / 2, H * 0.34), s, font=f, fill=255)
    fs = ImageFont.truetype(INTER, 24)
    cw = d.textlength(caption, font=fs)
    d.text(((W - cw) / 2, H * 0.34 + 230), caption, font=fs, fill=230)
    ink = np.asarray(m, np.float32)[..., None] / 255.0 * min(1.0, lt / 0.2)
    return frame * (1 - ink) + INK * ink


def first_of_run(idx):
    p = SCENES[idx][4]
    i = idx
    while i > 0 and SCENES[i - 1][4] == p:
        i -= 1
    return i


def render(fi):
    t = fi / FPS
    idx = max(i for i, s in enumerate(SCENES) if t >= s[0])
    start, kind, text, caption, who = SCENES[idx]
    nxt = SCENES[idx + 1][0] if idx + 1 < len(SCENES) else END
    lt = t - start
    out = min(1.0, max(0.0, (nxt - t) / 0.06))
    frame = G["bg"].copy()
    if kind == "broll":
        frame = draw_broll(frame, text, lt, nxt)
    else:
        if who:
            f0 = first_of_run(idx)
            frame = draw_person(frame, who, t - SCENES[f0][0], seed=f0 * 7 + 1)
        if kind == "counter":
            frame = counter(frame, lt, caption)
        else:
            frame = draw_text(frame, kind, text, caption, who is not None, lt, out)
    g = min(1.0, t / 0.15) * min(1.0, max(0.0, (END - t) / 1.0))
    frame = frame * g
    gr = np.asarray(Image.fromarray(G["grain"][fi % 4]).resize((W, H), Image.BILINEAR))
    frame = frame + gr[..., None]
    return np.clip(frame, 0, 255).astype(np.uint8).tobytes()


def soundtrack(path, dur):
    sr = 44100
    n = int(dur * sr)
    t = np.arange(n) / sr
    drone = (0.5 * np.sin(2 * np.pi * 55 * t) + 0.25 * np.sin(2 * np.pi * 82.4 * t)
             + 0.1 * np.sin(2 * np.pi * 110.3 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t)) * 0.05
    hits = np.zeros(n)
    for s in SCENES:
        if s[2].startswith("$") or s[1] in ("counter", "broll") or s[2] in ("OUR DEBT", "COVID", "> DEFENSE"):
            i = int(s[0] * sr)
            k = np.arange(int(1.2 * sr)) / sr
            boom = np.sin(2 * np.pi * (48 + 30 * np.exp(-k * 18)) * k) * np.exp(-k * 3.2) * 0.33
            hits[i:i + len(k)] += boom[: max(0, n - i)]
    tick = np.zeros(n)
    for j in range(int(77.1 * sr), n, int(0.5 * sr)):
        m = min(n, j + 600)
        tick[j:m] += np.random.default_rng(j).normal(0, 0.15, m - j) * np.exp(-np.arange(m - j) / 90)
    mix = (drone + hits + tick) * np.clip((dur - t) / 1.0, 0, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())


def main():
    voice, out = sys.argv[1], sys.argv[2]
    if "--preview" in sys.argv:
        init()
        ts = [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")]
        for x in ts:
            Image.frombytes("RGB", (W, H), render(int(x * FPS))).save(f"{out}_{x:05.2f}.jpg", quality=88)
        return
    music = out + ".music.wav"
    soundtrack(music, END)
    ff = subprocess.Popen([
        "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-", "-i", voice, "-i", music,
        "-filter_complex", "[1:a]apad[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-t", str(END), "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with Pool(4, initializer=init) as p:
        for i, buf in enumerate(p.imap(render, range(int(END * FPS)), chunksize=10)):
            ff.stdin.write(buf)
            if i % 300 == 0:
                print(f"{i / FPS:.0f}s", flush=True)
    ff.stdin.close()
    ff.wait()
    os.remove(music)


if __name__ == "__main__":
    main()
