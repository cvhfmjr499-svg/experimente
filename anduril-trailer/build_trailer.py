"""Anduril trailer (~61 s): the motion grammar measured in the t4ctix 'Top 5 militaries' reference.

Measured in the reference (24 fps): one cut or jump per beat (417 ms at 143.5 BPM; our music is 145 BPM = 414 ms).
- weapons: first beat whole and small, next beat a hard punch-in (~1.5-2x), title stays put; small grey line under it
- people: every beat flips between 'with background' (darker) and 'cut out on plain red' (brighter, slightly larger)
- titles: top centre, first frame blurred, sharp after 1-2 frames, then dead still; no slides
- opener and ending: jets fly around the big title

Run: python3 build_trailer.py   then   cd hf && npx hyperframes render --fps 24
"""
import html, json, math, os, subprocess

FPS = 24
BEAT_P, BEAT_0 = 60 / 145.0, 0.3388      # Matryoshka II, measured earlier with librosa
VOICE = 59.40
END = math.floor(61.0 * FPS) / FPS
INK = "#14000a"
PUNCH = 1.5
TPUNCH = 1.15
FLASH = [6.5417, 8.2083]

# media: (word time, kind, source). kinds: 3d (pre-rendered clip), jet, video, img, person
MEDIA = [
    (0.00, "none", ""),        # opener: logo beside the word on the red stage (as in the Palantir / OpenAI videos)
    (1.10, "video", "fury"),
    (2.36, "video", "jet"),
    (3.60, "video", "vtol"),
    # the sword, one new shot per beat (reference grammar): whole, hilt close-up, along the blade,
    # it breaks (white flash), the halves fly back together glowing like hot metal and it rises upright
    (5.2917, "3d", "sword_wide"),
    (5.7083, "3d", "sword_hilt"),
    (6.125, "3d", "sword_track"),
    (6.5417, "3d", "sword_break"),
    (7.375, "3d", "sword_forge"),
    (9.24, "person", "luckey"),
    (17.00, "person", "luckey_b"),
    (18.98, "video", "launch"),
    (20.62, "video", "fury"),
    (24.76, "video", "vtol"),
    (25.76, "video", "rocket"),
    (26.76, "video", "missile"),
    (27.74, "video", "vtol"),
    (29.16, "3d", "dive"),
    (32.10, "img", "army_hi.jpg"),
    (35.08, "video", "tower"),
    (38.26, "video", "globe"),
    (40.72, "video", "map"),
    (41.74, "person", "luckey"),
    (44.22, "person", "luckey_b"),
    (46.56, "video", "launch"),
    (49.80, "img", "uk_hi.jpg"),
    (50.70, "video", "apache"),
    (53.26, "person", "karp"),
    (54.80, "video", "blast"),
    (55.72, "video", "jet"),
    (58.12, "video", "blast"),
    (59.60, "none", ""),       # ending as in the earlier Anduril video: @ck typed on red, then black
]
# titles: (word time, text, small grey line)
TITLES = [
    (0.00, "ANDURIL", ""),   # spoken word; on screen the 3D logo (mark + wordmark) is the title
    (1.10, "NO PILOTS", ""),
    (2.36, "NO MERCY", ""),
    (3.60, "JUST MACHINES", ""),
    (5.18, "THE SWORD", ""),
    (6.58, "BROKEN", ""),
    (7.58, "FORGED AGAIN", ""),
    (9.88, "SILICON VALLEY", ""),
    (10.78, "THREW AWAY", ""),
    (12.06, "PALMER LUCKEY", "founder of Anduril"),
    (13.42, "OCULUS", ""),
    (14.68, "FACEBOOK", ""),
    (15.24, "$2 BILLION", ""),
    (17.00, "PUSHED OUT", ""),
    (18.98, "SOMETHING ELSE", ""),
    (20.62, "FURY", "AI fighter jet"),
    (23.50, "NO PILOT", "AI fighter jet"),
    (24.76, "ROADRUNNER", "reusable interceptor"),
    (25.76, "LAUNCHES", ""),
    (26.76, "HUNTS", ""),
    (27.74, "COMES BACK", ""),
    (29.16, "GHOST SHARK", "shown: Anduril Dive-LD"),
    (30.30, "ROBOT SUBMARINE", "shown: Anduril Dive-LD"),
    (32.10, "BOLT", "backpack drone"),
    (35.08, "SENTRY", "autonomous tower"),
    (36.16, "NEVER SLEEPS", ""),
    (38.26, "ONE BRAIN", ""),
    (40.72, "LATTICE", "AI software"),
    (41.74, "$60 BILLION", "valuation"),
    (44.22, "$90 BILLION", "reportedly"),
    (46.56, "U.S. ARMY", ""),
    (47.80, "$1.8 BILLION", "up to"),
    (49.80, "BRITAIN", ""),
    (50.70, "APACHE", "drones fly alongside"),
    (53.26, "PALANTIR SEES", ""),
    (54.80, "ANDURIL STRIKES", ""),
    (55.72, "THE FUTURE OF WAR", ""),
    (58.12, "IS ALREADY FLYING", ""),
    (59.60, "@TYPE", ""),
    (60.50, "@END", ""),
]


def snap(t):
    """Nearest beat; the opener stays at 0."""
    if t == 0:
        return 0.0
    k = round((t - BEAT_0) / BEAT_P)
    return round(math.floor((BEAT_0 + k * BEAT_P) * FPS + 0.5) / FPS, 4)


def beats_in(s, e):
    k = math.ceil((s - BEAT_0) / BEAT_P - 1e-6)
    out = []
    while BEAT_0 + k * BEAT_P < e - 0.05:
        out.append(round(math.floor((BEAT_0 + k * BEAT_P) * FPS + 0.5) / FPS, 4))
        k += 1
    return out


def spans(items):
    st = [snap(x[0]) for x in items]
    return [(st[i], (st[i + 1] if i + 1 < len(st) else END)) for i in range(len(items))]


def fit_clip(name, dur):
    """Footage exactly as long as its slot; short shots are slowed with interpolated frames (no freezing)."""
    src, out = f"clips/{name}.mp4", f"{name}_{int(round(dur * 1000))}.mp4"
    path = f"hf/assets/clips/{out}"
    if not os.path.exists(path):
        n = int(subprocess.check_output(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                                         "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", src]).strip())
        k = max(1.0, dur / (n / FPS))
        vf = f"setpts={k:.4f}*PTS" + (",minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1" if k > 1 else "")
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
        elif kind == "img":
            els.append(f'      <div id="{mid}" class="clip ph" data-start="{s}" data-duration="{d}" data-track-index="0" style="z-index:1">'
                       f'<img id="{mid}-i" src="assets/broll/{src}" alt="" /></div>')
            tw.append(f'tl.set("#{mid}-i",{{scale:1}},{s});')
            for j, b in enumerate(bts):
                tw.append(f'tl.set("#{mid}-i",{{scale:{PUNCH if (j % 2 == 0) else 1}}},{b});')
                punch[b] = j % 2 == 0
        elif kind == "person":
            # flips every beat: background (darker) <-> cut out on plain red (brighter, a touch closer)
            els.append(f'      <div id="{mid}" class="clip ph" data-start="{s}" data-duration="{d}" data-track-index="0" style="z-index:1">'
                       f'<img src="assets/people/{src}_bg.jpg" alt="" /><img id="{mid}-c" class="cut" src="assets/people/{src}_cut.jpg" alt="" /></div>')
            tw.append(f'tl.set("#{mid}-c",{{opacity:0}},{s});')
            for j, b in enumerate(bts):
                tw.append(f'tl.set("#{mid}-c",{{opacity:{1 if j % 2 == 0 else 0}}},{b});')
    for t in FLASH:   # one white frame: the blade snaps / the halves meet
        els.append(f'      <div class="clip" id="fl{int(t * 1000)}" data-start="{t}" data-duration="{round(1 / FPS, 4)}" data-track-index="6" style="z-index:7;background:#fff"></div>')
    json.dump(durs3d, open("hf_3d_durations.json", "w"), indent=1)

    pspans = [sp for m, sp in zip(MEDIA, spans(MEDIA)) if m[1] == "person"]
    for i, ((_, text, cap), (s, e)) in enumerate(zip(TITLES, spans(TITLES))):
        e = min([e] + [a for a, b in pspans if s < a < e])
        d = round(e - s, 4)
        tid = f"t{i:02d}"
        onp = any(a <= s < b for a, b in pspans)
        cy = 270 if text in ("GHOST SHARK", "ROBOT SUBMARINE") else 540   # reference: weapon name above the object   # person on the left: title centred in the free right half
        size = 200 if len(text) <= 12 else int(200 * 12 / len(text) * 1.05)
        if onp:
            size = min(size, int(1000 / (len(text) * 0.42)))
        if text == "@TYPE":   # earlier Anduril video: the handle is typed letter by letter on the red stage
            chars = "".join(f'<span class="tc" id="{tid}-c{j}">{esc(c)}</span>' for j, c in enumerate("@ck"))
            els.append(f'      <div id="{tid}" class="clip" data-start="{s}" data-duration="{d}" data-track-index="3" style="z-index:9;background:#000"><div class="typed" style="color:#d3002a">{chars}</div></div>')
            for j in range(3):
                tw.append(f'tl.set("#{tid}-c{j}",{{opacity:1}},{round(s + 0.12 + j * 0.125, 4)});')
            continue
        if text == "@END":
            els.append(f'      <div id="{tid}" class="clip" data-start="{s}" data-duration="{d}" data-track-index="3" style="z-index:9;background:#000"><div class="typed" style="color:#d3002a">@ck</div></div>')
            continue
        if i == 0:   # opener: the Anduril mark beside the word, both land together
            size = 330
        chars = "".join(f'<span class="ch" data-layout-allow-occlusion>{"&nbsp;" if c == " " else esc(c)}</span>' for c in text)
        shine = d >= 0.8
        sh = f'<span class="shine" aria-hidden="true" data-layout-allow-occlusion>{esc(text)}</span>' if shine else ""
        word = f'<span class="w"><span class="ink">{chars}</span>{sh}</span>'
        capdiv = (f'<div class="cap" style="top:{cy + int(size * 0.45) + 18}px{";left:900px" if onp else ""}">{esc(cap)}</div>' if cap else "")
        if i == 0:
            inner = (f'<img id="{tid}-logo" class="logo" src="assets/logos/anduril_mark.png" alt="" />'
                     f'<div class="t" id="{tid}-t" style="font-size:{size}px">{word}</div><div class="hand" id="{tid}-h" style="top:{540 + int(size * 0.45) + 18}px"><span class="ch">c</span><span class="ch">k</span></div>')
        else:
            inner = f'<div class="t" id="{tid}-t" style="font-size:{size}px;top:{cy}px{';left:900px' if onp else ''}">{word}</div>{capdiv}'
        els.append(f'      <div id="{tid}" class="clip ttl" data-start="{s}" data-duration="{d}" data-track-index="3" style="z-index:5">{inner}</div>')
        # Palantir word entrance (measured): letters spread 1.20x on frame 1 and track in over 8 frames (power1.out),
        # blur 16 px -> 6 px -> sharp from frame 3; a soft light band crosses the word in frames 7-12
        n = len(text)
        if n > 1:
            gap = 0.0875 * n / (n - 1) * size
            tw.append(f'tl.fromTo("#{tid}-t .ch",{{x:function(i){{return (i-{(n - 1) / 2})*{gap:.2f};}}}},{{x:0,duration:{8 / FPS:.4f},ease:"power1.out"}},{s});')
        tw.append(f'tl.set("#{tid}-t",{{filter:"blur(16px)"}},{s});')
        tw.append(f'tl.set("#{tid}-t",{{filter:"blur(6px)"}},{round(s + 1 / FPS, 4)});')
        tw.append(f'tl.set("#{tid}-t",{{filter:"blur(0px)"}},{round(s + 2 / FPS, 4)});')
        if i == 0:
            tw.append(f'tl.fromTo("#{tid}-h .ch",{{x:function(i){{return (i-0.5)*{0.175 * 44:.2f};}}}},{{x:0,duration:{8 / FPS:.4f},ease:"power1.out"}},{s});')
            for k, bl in enumerate((8, 3, 0)):
                tw.append(f'tl.set("#{tid}-h",{{filter:"blur({bl}px)"}},{round(s + k / FPS, 4)});')
            tw.append(f'tl.fromTo("#{tid}-logo",{{scale:1.3,opacity:0}},{{scale:1,opacity:0.38,duration:{8 / FPS:.4f},ease:"power1.out"}},{s});')
        org = f"{'1410px' if onp else '50%'} {cy}px"
        tw.append(f'tl.set("#{tid}",{{scale:1,transformOrigin:"{org}"}},{s});')
        for j, b in enumerate(beats_in(s + 0.01, e)):
            tw.append(f'tl.set("#{tid}",{{scale:{TPUNCH if punch.get(b, j % 2 == 0) else 1}}},{b});')
        if shine:
            tw.append(f'tl.set("#{tid}-t .shine",{{opacity:0}},{s});')
            tw.append(f'tl.set("#{tid}-t .shine",{{opacity:1}},{round(s + 6 / FPS, 4)});')
            tw.append(f'tl.fromTo("#{tid}-t .shine",{{backgroundPosition:"81% 0"}},{{backgroundPosition:"16% 0",duration:{6 / FPS:.4f},ease:"none",immediateRender:false}},{round(s + 6 / FPS, 4)});')
            tw.append(f'tl.set("#{tid}-t .shine",{{opacity:0}},{round(s + 12 / FPS, 4)});')   # the band must not stay on the word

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
        font-size: 36px; font-weight: 700; color: {INK}; text-shadow: 0 0 14px rgba(255,70,80,0.55); }}
      .ttl .t .w {{ position: relative; display: inline-block; }}
      .ttl .t .ch, .ttl .hand .ch {{ display: inline-block; }}
      .ttl .t .shine {{ position: absolute; left: 0; top: -0.15em; right: 0; padding-top: 0.15em; padding-bottom: 0.1em; color: transparent;
        background-image: linear-gradient(100deg, rgba(235,225,228,0) 45.5%, rgba(235,225,228,0.85) 50%, rgba(235,225,228,0) 54.5%);
        background-size: 260% 100%; background-repeat: no-repeat; background-position: 130% 0;
        -webkit-background-clip: text; background-clip: text; white-space: nowrap; }}
      .ttl .logo {{ position: absolute; left: 50%; top: 50%; height: 760px; margin: -380px 0 0 -408px;
        opacity: 0.38; }}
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
