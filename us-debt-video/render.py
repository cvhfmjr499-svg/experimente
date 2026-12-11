"""Render the "$38 Trillion" explainer video in the red-silhouette news style.

Usage: python3 render.py <voice.mp3> <out.mp4> [--preview]
Scene cuts are timed to the word timestamps of the ElevenLabs voiceover.
"""
import math, subprocess, sys, os
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_BIG = os.path.join(HERE, "fonts", "Anton.ttf")
FONT_SMALL = os.path.join(HERE, "fonts", "Inter.ttf")
W, H, FPS = 1920, 1080, 30
INK = (16, 0, 4)
END = 80.6  # voice ends at 78.76

# (start, big text, small caption, silhouette variant or None)
SCENES = [
    (0.00, "$38 TRILLION", "U.S. national debt", None),
    (2.18, "NATIONAL DEBT", "Total public debt outstanding, U.S. Treasury", None),
    (4.58, "> 100% OF GDP", "more than everything the country produces in a year", None),
    (7.58, "$112,000", "per American, roughly", None),
    (11.64, "2001", "the last federal budget surplus", None),
    (15.26, "1981", "", None),
    (16.50, "$1 TRILLION", "crossed for the first time, October 1981", None),
    (19.52, "JANUARY 1989", "", None),
    (21.38, "RONALD\nREAGAN", "40th president, 1981-1989", 0),
    (22.18, "$2.7T", "January 1989", 0),
    (24.42, "JANUARY 2001", "", None),
    (26.06, "BILL\nCLINTON", "42nd president, 1993-2001", 1),
    (26.82, "$5.7T", "January 2001", 1),
    (28.20, "JANUARY 2009", "", None),
    (29.98, "GEORGE W.\nBUSH", "43rd president, 2001-2009", 2),
    (30.50, "$10.6T", "January 2009", 2),
    (31.86, "2008", "", None),
    (33.64, "BARACK\nOBAMA", "U.S. senator, July 2008", 3),
    (34.92, "“UNPATRIOTIC”", "on the debt added under George W. Bush", 3),
    (37.68, "JANUARY 2017", "", None),
    (39.44, "BARACK\nOBAMA", "44th president, 2009-2017", 4),
    (40.82, "$19.9T", "January 2017", 4),
    (42.42, "2010", "", None),
    (45.48, "MIKE\nMULLEN", "Chairman of the Joint Chiefs of Staff", 5),
    (47.28, "“THE MOST\nSIGNIFICANT THREAT”", "to our national security", 5),
    (49.72, "OUR DEBT", "Adm. Mike Mullen, 2010", None),
    (51.10, "COVID", "2020", None),
    (52.58, "JANUARY 2021", "", None),
    (54.10, "DONALD\nTRUMP", "45th president, 2017-2021", 6),
    (54.76, "$27.8T", "January 2021", 6),
    (56.34, "JANUARY 2025", "", None),
    (58.20, "JOE\nBIDEN", "46th president, 2021-2025", 7),
    (58.76, "$36.2T", "January 2025", 7),
    (60.56, "2024", "", None),
    (61.70, "INTEREST\n> DEFENSE", "net interest on the debt exceeds the defense budget", None),
    (65.32, "MAY 2025", "", None),
    (67.00, "MOODY'S", "downgrades the U.S. from Aaa to Aa1", None),
    (70.90, "OCTOBER 2025", "", None),
    (72.78, "$38 TRILLION", "", None),
    (74.38, "EVERY\n100 DAYS", "roughly one trillion more", None),
    (77.10, "COUNTER", "the clock is still running", None),
]

# silhouette variants: (head x offset, head scale, shoulder width, profile, hair)
SIL = [
    (0.00, 1.00, 1.00, False, 0.10),
    (0.02, 1.04, 1.05, True, 0.08),
    (0.00, 0.98, 0.95, False, 0.06),
    (-0.02, 0.96, 0.92, True, 0.04),
    (0.00, 0.96, 0.92, False, 0.05),
    (0.01, 1.02, 1.08, False, 0.03),
    (0.00, 1.06, 1.10, True, 0.14),
    (0.00, 1.00, 0.98, False, 0.12),
]


def font(path, size):
    f = ImageFont.truetype(path, size)
    return f


def background():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W * 0.55) / W) ** 2 + ((y - H * 0.45) / H) ** 2)
    v = np.clip(1.0 - d * 0.9, 0, 1)[..., None]
    lo = np.array([120, 0, 14], np.float32)
    hi = np.array([232, 6, 34], np.float32)
    return lo + (hi - lo) * v


def silhouette(variant, side="left"):
    hx, hs, sw, turned, hair = SIL[variant]
    S = 2  # supersample
    img = Image.new("L", (W * S, H * S), 0)
    d = ImageDraw.Draw(img)
    cx = (0.22 + hx) * W * S
    head_w, head_h = 0.118 * W * S * hs, 0.17 * W * S * hs
    top = 0.13 * H * S
    hcx = cx + (head_w * 0.06 if turned else 0)
    # skull + jaw (egg shape: wide top ellipse, narrower lower ellipse)
    d.ellipse([hcx - head_w / 2, top, hcx + head_w / 2, top + head_h * 0.82], fill=255)
    d.ellipse([hcx - head_w * 0.40, top + head_h * 0.30, hcx + head_w * 0.40, top + head_h * 1.0], fill=255)
    if hair:
        d.ellipse([hcx - head_w * 0.53, top - head_h * hair, hcx + head_w * 0.53, top + head_h * 0.45], fill=255)
    # small ears
    for sgn in (-1, 1):
        ex = hcx + sgn * head_w * 0.47
        d.ellipse([ex - head_w * 0.07, top + head_h * 0.42, ex + head_w * 0.07, top + head_h * 0.62], fill=255)
    # neck
    neck_w = head_w * 0.52
    ny0, ny1 = top + head_h * 0.8, top + head_h * 1.25
    d.polygon([(cx - neck_w / 2, ny0), (cx + neck_w / 2, ny0), (cx + neck_w * 0.62, ny1), (cx - neck_w * 0.62, ny1)], fill=255)
    # shoulders: trapezius slope into one wide rounded mass
    sw_px = 0.46 * W * S * sw
    sh_top = top + head_h * 1.12
    d.ellipse([cx - sw_px * 0.30, sh_top - head_h * 0.06, cx + sw_px * 0.30, sh_top + head_h * 0.7], fill=255)
    d.ellipse([cx - sw_px / 2, sh_top + head_h * 0.12, cx + sw_px / 2, sh_top + head_h * 1.6], fill=255)
    d.rectangle([cx - sw_px / 2, sh_top + head_h * 0.85, cx + sw_px / 2, H * S], fill=255)
    img = img.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.2))
    m = np.asarray(img, np.float32) / 255.0
    rim = np.clip(m - np.roll(m, 5, axis=1), 0, 1) * 0.6
    # darker core, slightly lighter body so it reads like a backlit photo
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    shade = 0.9 + 0.08 * (1 - y)
    return m * shade, rim


def text_layer(big, small, has_sil):
    """Return float alpha mask (H, W) for the text block."""
    img = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    lines = big.split("\n")
    area_w = W * (0.48 if has_sil else 0.82)
    size = 420 if len(lines) == 1 else 250
    while True:
        f = font(FONT_BIG, size)
        widths = [d.textbbox((0, 0), l, font=f)[2] for l in lines]
        if max(widths) <= area_w or size < 60:
            break
        size -= 8
    lh = int(size * 1.02)
    block_h = lh * len(lines)
    cx = W * (0.70 if has_sil else 0.5)
    y0 = H * 0.47 - block_h / 2
    for i, l in enumerate(lines):
        bb = d.textbbox((0, 0), l, font=f)
        x = cx - (bb[2] - bb[0]) / 2 - bb[0] if not has_sil else W * 0.47 - bb[0]
        d.text((x, y0 + i * lh - bb[1] * 0.85), l, font=f, fill=255)
    if small:
        fs = font(FONT_SMALL, 30)
        fs.set_variation_by_name("SemiBold") if hasattr(fs, "set_variation_by_name") else None
        bb = d.textbbox((0, 0), small, font=fs)
        sx = cx - (bb[2] - bb[0]) / 2 if not has_sil else W * 0.47
        d.text((sx, y0 + block_h + 34), small, font=fs, fill=235)
    return np.asarray(img, np.float32) / 255.0


def counter_text(t):
    base = 38_400_000_000_000
    v = base + int((t - 77.10) * 115_740_740)  # ~1T per 100 days, sped up for drama
    return f"${v:,}"


BG = None
GRAIN = None
CACHE = {}


def init():
    global BG, GRAIN
    BG = background()
    rng = np.random.default_rng(7)
    GRAIN = [rng.normal(0, 7, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]


def scene_at(t):
    idx = 0
    for i, s in enumerate(SCENES):
        if t >= s[0]:
            idx = i
    return idx


def get_assets(idx):
    if idx in CACHE:
        return CACHE[idx]
    start, big, small, sv = SCENES[idx]
    sil = silhouette(sv) if sv is not None else None
    txt = None if big == "COUNTER" else text_layer(big, small, sv is not None)
    CACHE.clear() if len(CACHE) > 6 else None
    CACHE[idx] = (sil, txt)
    return CACHE[idx]


def transform(mask, scale, dx=0.0, blur=0.0):
    img = Image.fromarray((mask * 255).astype(np.uint8))
    if abs(scale - 1) > 1e-4 or dx:
        a = 1 / scale
        img = img.transform((W, H), Image.AFFINE,
                            (a, 0, W / 2 - a * W / 2 - dx, 0, a, H / 2 - a * H / 2), Image.BILINEAR)
    if blur > 0.3:
        img = img.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(img, np.float32) / 255.0


def render(fi):
    t = fi / FPS
    idx = scene_at(t)
    start = SCENES[idx][0]
    nxt = SCENES[idx + 1][0] if idx + 1 < len(SCENES) else END
    lt = t - start
    frame = BG.copy()
    # subtle flicker
    frame *= 1.0 + 0.015 * math.sin(t * 13.0) + 0.01 * math.sin(t * 31.0)
    sil, txt = get_assets(idx)
    if sil is not None:
        m, rim = sil
        # keep silhouette motion continuous across consecutive scenes of the same person
        first = idx
        while first > 0 and SCENES[first - 1][3] == SCENES[idx][3]:
            first -= 1
        st = t - SCENES[first][0]
        sc = 1.0 + 0.012 * st
        mm = transform(m, sc, dx=-6 * st)
        rr = transform(rim, sc, dx=-6 * st)
        fade = min(1.0, st / 0.25)
        a = (mm * 0.96 * fade)[..., None]
        frame = frame * (1 - a) + np.array([10, 0, 3], np.float32) * a
        frame += (rr * fade)[..., None] * np.array([90, 20, 30], np.float32)
    if txt is None:  # live counter
        img = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(img)
        f = font(FONT_BIG, 190)
        s = counter_text(t)
        bb = d.textbbox((0, 0), s, font=f)
        d.text(((W - bb[2]) / 2, H * 0.36), s, font=f, fill=255)
        fs = font(FONT_SMALL, 30)
        cap = SCENES[idx][2]
        bb2 = d.textbbox((0, 0), cap, font=fs)
        d.text(((W - bb2[2]) / 2, H * 0.36 + 300), cap, font=fs, fill=235)
        txt_now = np.asarray(img, np.float32) / 255.0
        a_in = min(1.0, lt / 0.3)
    else:
        e = min(1.0, lt / 0.32)
        ease = 1 - (1 - e) ** 3
        sc = 1.07 - 0.07 * ease + 0.010 * lt
        txt_now = transform(txt, sc, blur=(1 - ease) * 14)
        a_in = ease
    # quick fade out before the cut
    out = min(1.0, max(0.0, (nxt - t) / 0.08))
    a = (txt_now * a_in * out)[..., None]
    frame = frame * (1 - a) + np.array(INK, np.float32) * a
    # global fade at start/end
    g = min(1.0, t / 0.2) * min(1.0, max(0.0, (END - t) / 1.2))
    frame *= g
    grain = np.asarray(Image.fromarray(GRAIN[fi % 6]).resize((W, H), Image.BILINEAR))
    frame += grain[..., None]
    return np.clip(frame, 0, 255).astype(np.uint8).tobytes()


def soundtrack(path, dur):
    """Low drone + soft sub hits on big number scenes, mixed quietly under the voice."""
    sr = 44100
    n = int(dur * sr)
    t = np.arange(n) / sr
    drone = (0.5 * np.sin(2 * np.pi * 55 * t) + 0.25 * np.sin(2 * np.pi * 82.4 * t)
             + 0.12 * np.sin(2 * np.pi * 110.3 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t))
    drone *= 0.05
    hits = np.zeros(n)
    for s in SCENES:
        if s[1].startswith("$") or s[1] in ("COUNTER", "OUR DEBT", "COVID", "MOODY'S"):
            i = int(s[0] * sr)
            k = np.arange(int(1.2 * sr)) / sr
            boom = np.sin(2 * np.pi * (48 + 30 * np.exp(-k * 18)) * k) * np.exp(-k * 3.2) * 0.35
            hits[i:i + len(k)] += boom[: max(0, n - i)]
    tick = np.zeros(n)
    i0 = int(77.1 * sr)
    for j in range(i0, n, int(0.5 * sr)):
        m = min(n, j + 600)
        tick[j:m] += np.random.default_rng(j).normal(0, 0.15, m - j) * np.exp(-np.arange(m - j) / 90)
    mix = drone + hits + tick
    fade = np.clip((dur - t) / 1.2, 0, 1)
    mix *= fade
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())


def main():
    voice, out = sys.argv[1], sys.argv[2]
    preview = "--preview" in sys.argv
    frames = range(int(END * FPS))
    if preview:
        for ts in [0.5, 8, 13, 21.6, 23, 35.5, 48, 62.5, 78]:
            init()
            Image.frombytes("RGB", (W, H), render(int(ts * FPS))).save(f"{out}_{ts}.jpg", quality=85)
        return
    music = out + ".music.wav"
    soundtrack(music, END)
    ff = subprocess.Popen([
        "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-", "-i", voice, "-i", music,
        "-filter_complex", "[1:a]apad[v];[v][2:a]amix=inputs=2:duration=longest:weights=1 1:normalize=0[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-t", str(END), "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with Pool(4, initializer=init) as p:
        for i, buf in enumerate(p.imap(render, frames, chunksize=8)):
            ff.stdin.write(buf)
            if i % 300 == 0:
                print(f"{i / FPS:.0f}s", flush=True)
    ff.stdin.close()
    ff.wait()
    os.remove(music)


if __name__ == "__main__":
    main()
