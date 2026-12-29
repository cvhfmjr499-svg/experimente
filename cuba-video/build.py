"""Cuba video (~33 s): same grammar and look as clavicular-aura/build.py, only the timeline differs.
Music: DARK ENLIGHTENMENT (slowed), 140 BPM, see stimme.py; drop = \"F-35s\" at 18.000 s. Calm part: picture changes every second beat, after the drop every beat."""
import html, json, math, os, re, subprocess

FPS = 24
BEAT_P, BEAT_0 = 60 / 140.0, 0.0
VOICE = 17.9
END = 33.75
INK = "#14000a"
PUNCH = 1.5
TPUNCH = 1.15
FLASH = []

W = [w["start"] for w in json.load(open("zeiten.json"))["worte"]]   # measured word starts, the only source for title times
DROP = 18.0                                                          # beat 42 of the sound
HUSH = 41 * 60 / 140                                                 # the silent beat before the drop: black
B = lambda n: DROP + n * BEAT_P
MEDIA = [   # (word index, kind, source)
    (0, "img", "night_hi.jpg"), (1, "img", "port_hi.jpg"), (3, "img", "trump_hi.jpg"), (8, "person", "maduro"),
    (12, "img", "nasa_hi.jpg"), (15, "img", "refinery_hi.jpg"), (17, "img", "tanks_hi.jpg"), (22, "img", "refinery_hi.jpg"), (24, "img", "dark0_hi.jpg"), (25, "img", "capitol_hi.jpg"),
    (26, "img", "hospital_hi.jpg"), (29, "img", "yard1_hi.jpg"), (32, "img", "night_hi.jpg"), (None, "none", "hush"),
    # after the drop: B(n) = n-th beat after it, no voice. Beats 3, 4 and 15 of every 16 are the quiet ones: the picture holds
    (B(0), "img", "f35cut_hi.jpg"), (B(1), "img", "f35_hi.jpg"), (B(2), "img", "yard2_hi.jpg"), (B(3), "img", "nasa_hi.jpg"),
    (B(5), "person", "trumpoff"), (B(7), "img", "drone2_hi.jpg"), (B(8), "img", "drone4_hi.jpg"), (B(9), "img", "drone1_hi.jpg"),
    (B(10), "person", "canel22"), (B(13), "img", "embassy_hi.jpg"),
    (B(16), "img", "drone1_hi.jpg"), (B(17), "img", "drone3_hi.jpg"), (B(18), "img", "drone2_hi.jpg"), (B(19), "img", "drone4_hi.jpg"),
    (B(21), "img", "f35cut_hi.jpg"), (B(22), "person", "maduro+"), (B(23), "img", "tanks_hi.jpg"), (B(24), "img", "capitol_hi.jpg"), (B(25), "person", "canel22+"),
    (B(26), "person", "trumpoff"), (B(32), "none", "")]
TITLES = [
    (0, "CUBA", ""), (1, "2026", ""), (3, "JANUARY", ""), (6, "CAPTURED", ""), (8, "MADURO", ""), (10, "CLOSEST ALLY", ""),
    (12, "@NONE", ""), (15, "FUEL BLOCKADE", ""), (17, "75%", "of Cuba's crude oil"), (23, "GONE", ""),
    (24, "NATIONWIDE", ""), (25, "BLACKOUTS", ""), (26, "HOSPITALS", ""), (27, "RATIONING CARE", ""), (29, "@NONE", ""), (30, "DECEMBER 28", ""), (32, "2 A.M.", ""),
    (None, "@BLACK", ""), (B(0), "F-35", ""), (B(2), "SHIPYARD", ""), (B(3), "HAVANA", ""), (B(5), "TRUMP SAYS", ""),
    (B(7), "ATTACK DRONES", "according to Trump"), (B(10), "CUBA", ""), (B(11), "DENIES IT", ""), (B(13), "CUTS ALL TIES", ""),
    (B(16), "PHOTOS", "released by the U.S."), (B(18), "NO PROOF", "of an imminent attack"), (B(21), "@NONE", ""),
    (B(26), "TRUMP SAYS", ""), (B(29), "NOT THE END", ""), (B(32), "@TYPE", ""), (B(34), "@END", "")]


NOSNAP = set()   # the talking clip sits exactly on its own audio (lip sync), not on the beat


def snap(t):
    """Nearest beat; the opener stays at 0."""
    if t == 0:
        return 0.0
    if t in NOSNAP:
        return round(math.ceil(t * FPS) / FPS, 4)
    k = round((t - BEAT_0) / BEAT_P)
    return round(math.floor((BEAT_0 + k * BEAT_P) * FPS + 0.5) / FPS, 4)


def beats_in(s, e):
    """Beats inside a slot; one that falls right after the start is skipped, or picture and title would twitch."""
    out, k = [], math.ceil((s - BEAT_0) / BEAT_P - 1e-6)
    while BEAT_0 + k * BEAT_P < e - 0.05:
        t = round(math.floor((BEAT_0 + k * BEAT_P) * FPS + 0.5) / FPS, 4)
        if t > s + 4.5 / FPS and (k % 2 == 0 if t < DROP - 0.01 else (k - 42) % 16 not in (3, 4, 15)):
            out.append(t)
        k += 1
    return out


def word(i):
    """Frame on which the word starts, minus the 2 blurred frames of the title entrance: it is sharp exactly on the word."""
    if i is None:
        return snap(HUSH)
    if isinstance(i, float):
        return snap(i)
    return round(max(0, math.floor(W[i] * FPS + 1e-6) - 2) / FPS, 4)


def ends(st):
    return [(st[i], (st[i + 1] if i + 1 < len(st) else END)) for i in range(len(st))]


def spans(items):
    if items is TITLES:
        return ends([word(x[0]) for x in items])
    st = []   # every picture change lies on a beat; when the title has to move to another place, on the beat before the word
    for i, (w, kind, src) in enumerate(items):
        same = (i and items[i - 1][1] == kind or w == 12) and w not in (32, 54)   # these two: beat before the word, or the title starts on the old picture
        t = word(w)
        st.append(0.0 if i == 0 else t if w is None or isinstance(w, float) else snap(W[w]) if same else snap(math.floor(t / BEAT_P + 1e-6) * BEAT_P))
    return ends(st)


def fit_clip(name, dur):
    """Footage exactly as long as its slot; short shots are slowed with interpolated frames (no freezing)."""
    src, out = f"clips/{name}.mp4", f"{name}_{int(round(dur * 1000))}.mp4"
    path = f"hf/assets/clips/{out}"
    if not os.path.exists(path):
        n = int(subprocess.check_output(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                                         "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", src]).strip())
        k = 1.0 if name == "karpquote" else max(1.0, dur / (n / FPS))   # lip sync: never stretch the talking clip
        vf = f"setpts={k:.4f}*PTS" + (",minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1" if k > 1 else ",tpad=stop_mode=clone:stop_duration=2")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-vf", vf, "-t", f"{dur + 0.1:.3f}",
                        "-r", "24", "-an", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", path], check=True)
    return out


def esc(s):
    return html.escape(s)


def main():
    os.makedirs("hf/assets/clips", exist_ok=True)
    els, tw = [], []
    durs3d = {}
    punch = {}
    for i, ((_, kind, src), (s, e)) in enumerate(zip(MEDIA, spans(MEDIA))):
        d = round(e - s, 4)
        mid = f"m{i:02d}"
        bts = [b for b in beats_in(s + 0.01, e)]
        if kind == "none":
            continue
        if kind in ("3d", "video", "jet"):
            if kind == "3d":
                durs3d[src] = d
                f = f"3d_{src}.mp4"
            else:
                f = fit_clip(src, d)
            els.append(f'      <div class="vwrap" id="{mid}-w" style="z-index:1"><video id="{mid}" class="clip" src="assets/clips/{f}" '
                       f'data-start="{s}" data-duration="{d}" data-track-index="0" muted playsinline></video></div>')
            if kind == "jet":   # flies at the viewer: one step bigger on every beat, the last beat rushes into the lens
                stair = [1.0, 1.12, 1.26, 1.42, 1.62, 1.88, 2.2, 2.6, 3.1, 3.7, 4.4]
                tw.append(f'tl.set("#{mid}",{{scale:1,transformOrigin:"50% 55%"}},{s});')
                for j, b in enumerate(bts[:-1]):
                    tw.append(f'tl.set("#{mid}",{{scale:{stair[min(j + 1, len(stair) - 1)]}}},{b});')
                last = bts[-1] if bts else s
                tw.append(f'tl.fromTo("#{mid}",{{scale:{stair[min(len(bts), len(stair) - 1)]}}},{{scale:9,duration:{e - last - 1 / FPS:.4f},ease:"power2.in"}},{last});')
                els.append(f'      <div id="{mid}-k" class="clip" data-start="{round(e - 1 / FPS, 4)}" data-duration="{round(1 / FPS, 4)}" data-track-index="6" style="z-index:7;background:#000"></div>')
            elif src not in ("intro", "outro") and not src.startswith("sword"):
                # whole and small on the first beat, hard punch-in on the next (reference weapon grammar)
                tw.append(f'tl.set("#{mid}",{{scale:1}},{s});')
                for j, b in enumerate(bts):
                    tw.append(f'tl.set("#{mid}",{{scale:{PUNCH if (j % 2 == 0) else 1}}},{b});')
                    punch[b] = j % 2 == 0
                tw.append(f'tl.fromTo("#{mid}-w",{{scale:1}},{{scale:1.05,duration:{d},ease:"none"}},{s});')
        elif kind in ("img", "left"):   # left: faces sit in the left half, so a small punch and the title on the right
            els.append(f'      <div id="{mid}" class="clip ph" data-start="{s}" data-duration="{d}" data-track-index="0" style="z-index:1">'
                       f'<img id="{mid}-i" src="assets/broll/{src}" alt="" /></div>')
            tw.append(f'tl.set("#{mid}-i",{{scale:1}},{s});')
            for j, b in enumerate(bts):
                tw.append(f'tl.set("#{mid}-i",{{scale:{(1.1 if kind == "left" else PUNCH) if (j % 2 == 0) else 1}{',transformOrigin:"0% 45%"' if kind == "left" else ""}}},{b});')
                punch[b] = j % 2 == 0
        elif kind in ("person", "center"):   # "+": starts cut out; center: opener, title in front of his chest
            # flips every beat: background (darker) <-> cut out on plain red (brighter, a touch closer)
            up, src = src.endswith("+"), src.rstrip("+")
            els.append(f'      <div id="{mid}" class="clip ph" data-start="{s}" data-duration="{d}" data-track-index="0" style="z-index:1">'
                       f'<img src="assets/people/{src}_bg.jpg" alt="" /><img id="{mid}-c" class="cut" src="assets/people/{src}_cut.jpg" alt="" /></div>')
            tw.append(f'tl.set("#{mid}-c",{{opacity:{int(up)}}},{s});')
            for j, b in enumerate(bts):
                tw.append(f'tl.set("#{mid}-c",{{opacity:{1 if j % 2 == 0 else 0}}},{b});')
    for t in FLASH:   # one white frame: the blade snaps / the halves meet
        els.append(f'      <div class="clip" id="fl{int(t * 1000)}" data-start="{t}" data-duration="{round(1 / FPS, 4)}" data-track-index="6" style="z-index:7;background:#fff"></div>')
    json.dump(durs3d, open("hf_3d_durations.json", "w"), indent=1)

    pspans = [sp for m, sp in zip(MEDIA, spans(MEDIA)) if m[1] in ("person", "video", "left")]
    for i, ((_, text, cap), (s, e)) in enumerate(zip(TITLES, spans(TITLES))):
        cut = [a for (a, _), m, p in zip(spans(MEDIA)[1:], MEDIA[1:], MEDIA) if m[1] != p[1]]
        e = min([e] + [a for a in cut if s < a < e])   # a title never stays over the next layout
        d = round(e - s, 4)
        tid = f"t{i:02d}"
        onp = any(a <= s < b for a, b in pspans)
        cy = 230 if text == "F-35" else 880 if text in ("JANUARY", "CAPTURED") else 540   # reference: weapon name above the object   # person on the left: title centred in the free right half
        size = 200 if len(text) <= 12 else int(200 * 12 / len(text) * 1.05)
        if text == "F-35":
            size = 340
        if onp:
            size = min(size, int(860 / (len(text) * 0.42)))
        if text == "@TYPE":   # earlier Anduril video: the handle is typed letter by letter on the red stage
            chars = "".join(f'<span class="tc" id="{tid}-c{j}">{esc(c)}</span>' for j, c in enumerate("@ck"))
            els.append(f'      <div id="{tid}" class="clip" data-start="{s}" data-duration="{d}" data-track-index="3" style="z-index:9;background:#000"><div class="typed" style="color:#d3002a">{chars}</div></div>')
            for j in range(3):
                tw.append(f'tl.set("#{tid}-c{j}",{{opacity:1}},{round(s + 0.12 + j * 0.125, 4)});')
            continue
        if text == "@NONE":
            continue
        if text == "@BLACK":
            els.append(f'      <div id="{tid}" class="clip" data-start="{s}" data-duration="{d}" data-track-index="3" style="z-index:9;background:#000"></div>')
            continue
        if text == "@END":
            els.append(f'      <div id="{tid}" class="clip" data-start="{s}" data-duration="{d}" data-track-index="3" style="z-index:9;background:#000"><div class="typed" style="color:#d3002a">@ck</div></div>')
            continue
        if i == 0:   # opener: the Anduril mark beside the word, both land together
            size = 420
        chars = "".join(f'<span class="ch" data-layout-allow-occlusion>{"&nbsp;" if c == " " else esc(c)}</span>' for c in text)
        shine = d >= 0.8
        sh = f'<span class="shine" aria-hidden="true" data-layout-allow-occlusion>{esc(text)}</span>' if shine else ""
        word = f'<span class="w"><span class="ink">{chars}</span>{sh}</span>'
        capdiv = (f'<div class="cap" style="top:{cy + int(size * 0.45) + 18}px{";left:900px" if onp else ""}">{esc(cap)}</div>' if cap else "")
        if i == 0:
            inner = (f'<div class="t" id="{tid}-t" style="font-size:{size}px;top:{cy}px">{word}</div><div class="hand" id="{tid}-h" style="top:{cy + 170}px"><span class="ch">c</span><span class="ch">k</span></div>')
        else:
            inner = f'<div class="t" id="{tid}-t" style="font-size:{size}px;top:{cy}px{';left:900px' if onp else ''}">{word}</div>{capdiv}'
        els.append(f'      <div id="{tid}" class="clip ttl" data-start="{s}" data-duration="{d}" data-track-index="3" style="z-index:5">{inner}</div>')
        # Palantir word entrance (measured): letters spread 1.20x on frame 1 and track in over 8 frames (power1.out),
        # blur 16 px -> 6 px -> sharp from frame 3; a soft light band crosses the word in frames 7-12
        n = len(text)
        if n > 1:
            gap = 0.0875 * n / (n - 1) * size
            tw.append(f'tl.fromTo("#{tid}-t .ch",{{x:function(i){{return (i-{(n - 1) / 2})*{gap:.2f};}}}},{{x:0,duration:{8 / FPS:.4f},ease:"power1.out"}},{s});')
        if s < DROP:   # from the drop on, picture and title hit at once, sharp from the first frame
            tw.append(f'tl.set("#{tid}-t",{{filter:"blur(16px)"}},{s});')
            tw.append(f'tl.set("#{tid}-t",{{filter:"blur(6px)"}},{round(s + 1 / FPS, 4)});')
        tw.append(f'tl.set("#{tid}-t",{{filter:"blur(0px)"}},{round(s + 2 / FPS, 4)});')
        if i == 0:
            tw.append(f'tl.fromTo("#{tid}-h .ch",{{x:function(i){{return (i-0.5)*{0.175 * 44:.2f};}}}},{{x:0,duration:{8 / FPS:.4f},ease:"power1.out"}},{s});')
            for k, bl in enumerate((8, 3, 0)):
                tw.append(f'tl.set("#{tid}-h",{{filter:"blur({bl}px)"}},{round(s + k / FPS, 4)});')
        org = f"{'1410px' if onp else '50%'} {cy}px"
        tw.append(f'tl.set("#{tid}",{{scale:1,transformOrigin:"{org}"}},{s});')
        for j, b in enumerate(beats_in(s + 0.01, e)):
            tw.append(f'tl.set("#{tid}",{{scale:{TPUNCH if punch.get(b, j % 2 == 0) else 1}}},{b});')
        if shine:
            tw.append(f'tl.set("#{tid}-t .shine",{{opacity:0}},{s});')
            tw.append(f'tl.set("#{tid}-t .shine",{{opacity:1}},{round(s + 6 / FPS, 4)});')
            tw.append(f'tl.fromTo("#{tid}-t .shine",{{backgroundPosition:"81% 0"}},{{backgroundPosition:"16% 0",duration:{6 / FPS:.4f},ease:"none",immediateRender:false}},{round(s + 6 / FPS, 4)});')
            tw.append(f'tl.set("#{tid}-t .shine",{{opacity:0}},{round(s + 12 / FPS, 4)});')   # the band must not stay on the word

    # times rounded up by a hair fired one frame late (title sharp, then blurred, then sharp): shift every tween 2 ms earlier
    tw = [re.sub(r",([0-9.]+)\);$", lambda m: f",{max(0, float(m[1]) - 0.002):.4f});", x) for x in tw]
    page = f'''<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Bebas Neue"; src: url("assets/fonts/BebasNeue.ttf"); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: #e0001b; }}
      .clip {{ position: absolute; inset: 0; }}
      .vwrap {{ position: absolute; inset: 0; overflow: hidden; }}
      .vwrap video {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
      .ph {{ overflow: hidden; }}
      .ph img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
      .ph img.cut {{ transform: scale(1.08); transform-origin: 40% 30%; }}
      .ttl .t {{ position: absolute; left: 0; right: 0; top: 50%; transform: translateY(-50%); text-align: center; font-family: "Bebas Neue", sans-serif;
        color: {INK}; line-height: 0.9; white-space: nowrap; }}
      .ttl .cap {{ position: absolute; left: 0; right: 0; text-align: center; font-family: Inter, sans-serif;
        font-size: 46px; font-weight: 800; color: {INK}; text-shadow: 0 0 14px rgba(255,70,80,0.55); }}
      .ttl .t .w {{ position: relative; display: inline-block; }}
      .ttl .t .ch, .ttl .hand .ch {{ display: inline-block; }}
      .ttl .t .shine {{ position: absolute; left: 0; top: -0.15em; right: 0; padding-top: 0.15em; padding-bottom: 0.1em; color: transparent;
        background-image: linear-gradient(100deg, rgba(235,225,228,0) 45.5%, rgba(235,225,228,0.85) 50%, rgba(235,225,228,0) 54.5%);
        background-size: 260% 100%; background-repeat: no-repeat; background-position: 130% 0;
        -webkit-background-clip: text; background-clip: text; white-space: nowrap; }}
      .ttl .logo {{ position: absolute; left: 545px; top: 125px; height: 830px; opacity: 0.38; }}
      .typed {{ position: absolute; left: 0; right: 0; top: 505px; text-align: center; font-family: Inter, sans-serif; font-weight: 600; font-size: 44px; color: {INK}; }}
      .typed .tc {{ opacity: 0; }}
      .ttl .hand {{ position: absolute; left: 0; right: 0; text-align: center; font-family: Inter, sans-serif;
        font-size: 44px; font-weight: 800; color: {INK}; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1920" data-height="1080" data-fps="24">
{chr(10).join(els)}
      <audio id="voice" src="voice_lola.mp3" data-start="0" data-duration="{VOICE}" data-track-index="5" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {(chr(10) + "      ").join(tw)}
      tl.set({{}}, {{}}, {END});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
    open("hf/index.html", "w").write(page)
    print(len(els), "elements,", len(tw), "tweens, end", END)
    print("3d durations:", durs3d)


if __name__ == "__main__":
    main()
