"""Peter Thiel video (~56 s), same grammar as the Anduril trailer: the motion grammar measured in the t4ctix 'Top 5 militaries' reference.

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
VOICE = 54.52
END = math.floor(56.4 * FPS) / FPS
INK = "#14000a"
PUNCH = 1.5
TPUNCH = 1.15
FLASH = []

# media: (word time, kind, source). kinds: 3d (pre-rendered clip), jet, video, img, person
MEDIA = [
    (0.00, "none", ""),
    (1.36, "person", "thiel_stage"),
    (3.68, "img", "frankfurt_hi.jpg"),
    (5.20, "img", "africa_hi.jpg"),
    (7.12, "person", "thiel_front"),
    (8.96, "img", "stanford_hi.jpg"),
    (10.08, "person", "thiel_point"),
    (12.24, "img", "paypal_hi.jpg"),
    (13.36, "img", "ebay_hi.jpg"),
    (15.52, "img", "usd100_hi.jpg"),
    (16.88, "person", "thiel"),
    (17.76, "img", "facebook_hi.jpg"),
    (20.24, "person", "thiel"),
    (23.12, "img", "servers_hi.jpg"),
    (25.20, "img", "pallogo_hi.jpg"),
    (26.32, "person", "karp_b"),
    (27.52, "img", "gawker_hi.jpg"),
    (28.64, "person", "thiel_talk"),
    (34.12, "img", "gawker_hi.jpg"),
    (34.88, "none", ""),
    (36.08, "person", "thiel_point"),
    (38.32, "img", "capitol_hi.jpg"),
    (41.04, "img", "college_hi.jpg"),
    (43.68, "person", "vance"),
    (46.88, "img", "usd100_hi.jpg"),
    (51.20, "person", "thiel_stage"),
    (53.20, "person", "thiel_front"),
    (54.80, "none", ""),
]
TITLES = [
    (0.00, "PETER THIEL", ""),
    (1.36, "THE MAN", ""),
    (1.84, "BEHIND", ""),
    (2.40, "PALANTIR", "co-founder & chairman"),
    (3.68, "BORN IN", ""),
    (4.16, "FRANKFURT", "1967"),
    (5.20, "RAISED IN", ""),
    (6.16, "AFRICA", "South Africa & Namibia"),
    (7.12, "STUDIED", ""),
    (7.68, "PHILOSOPHY", ""),
    (8.48, "AND LAW", ""),
    (8.96, "@NONE", ""),   # the Stanford seal is the title
    (10.08, "1998", ""),
    (11.60, "CO-FOUNDED", ""),
    (12.24, "@NONE", ""),
    (15.52, "$1.5 BILLION", "eBay deal, 2002"),
    (16.88, "THEN", ""),
    (17.76, "@NONE", ""),
    (20.24, "$500,000", "2004"),
    (21.84, "10 PERCENT", "of Facebook"),
    (23.12, "2003", ""),
    (24.56, "CO-FOUNDED", ""),
    (25.20, "@NONE", ""),
    (26.32, "ALEX KARP", "Palantir CEO"),
    (27.52, "@NONE", ""),
    (28.64, "OUTED HIM", "Valleywag, 2007"),
    (29.68, "YEARS LATER", ""),
    (30.88, "SECRETLY", ""),
    (31.68, "$10 MILLION", "his own figure"),
    (33.44, "TO SUE IT", ""),
    (34.12, "@NONE", ""),
    (34.88, "BANKRUPT", "Gawker, 2016"),
    (36.08, "HE WROTE", ""),
    (36.96, "I NO LONGER", ""),
    (37.64, "BELIEVE", ""),
    (38.32, "FREEDOM", ""),
    (39.00, "AND DEMOCRACY", ""),
    (39.84, "ARE COMPATIBLE", "Peter Thiel, 2009"),
    (41.04, "HE PAYS", ""),
    (41.52, "STUDENTS", ""),
    (42.24, "TO DROP OUT", "Thiel Fellowship"),
    (43.68, "BANKROLLED", ""),
    (44.56, "JD VANCE", "Senate run, 2022"),
    (46.88, "TODAY", ""),
    (48.40, "ESTIMATED", ""),
    (48.88, "$38 BILLION", "Forbes, 2026"),
    (51.20, "SOME MEN", ""),
    (51.84, "CHASE POWER", ""),
    (53.20, "HE", ""),
    (53.76, "FUNDS IT", ""),
    (54.80, "@TYPE", ""),
    (55.60, "@END", ""),
]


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

    pspans = [sp for m, sp in zip(MEDIA, spans(MEDIA)) if m[1] in ("person", "video")]
    for i, ((_, text, cap), (s, e)) in enumerate(zip(TITLES, spans(TITLES))):
        e = min([e] + [a for a, b in pspans if s < a < e])
        d = round(e - s, 4)
        tid = f"t{i:02d}"
        onp = any(a <= s < b for a, b in pspans)
        cy = 270 if text in ("GHOST SHARK", "ROBOT SUBMARINE") else 540   # reference: weapon name above the object   # person on the left: title centred in the free right half
        size = 200 if len(text) <= 12 else int(200 * 12 / len(text) * 1.05)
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
            inner = (f'<img class="logo" src="assets/logos/palantir_mark.png" alt="" />'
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
      .ttl .logo {{ position: absolute; left: 632px; top: 120px; height: 840px; opacity: 0.38; }}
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
