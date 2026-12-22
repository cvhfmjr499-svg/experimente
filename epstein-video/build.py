"""Epstein video (~69 s). Grammar from the t4ctix references: beat cuts at 145 BPM, title behind the head,
split frame (photo left, title right), red light with soft shadows, small source lines.
Run: python3 prep.py && python3 build.py, then render in hf/ (see UEBERGABE.md)."""
import html, math
from PIL import Image

FPS = 24
BEAT_P, BEAT_0 = 60 / 145.0, 0.3388
VOICE = 67.24
END = math.floor(68.9 * FPS) / FPS
INK = "#100007"

# (word time, kind, source, title ("|" = new line), small line)
SHOTS = [
    (0.00, "cut", "63", "JEFFREY EPSTEIN", "@ck"),
    (1.60, "photo", "26", "MATH|TEACHER", ""),
    (2.88, "photo", "02", "NO COLLEGE|DEGREE", ""),
    (5.04, "full", "wallst", "WALL STREET", ""),
    (6.80, "photo", "10", "MILLIONS", ""),
    (7.92, "cut", "07", "HOW?", ""),
    (9.00, "photo", "70", "NOT FULLY|EXPLAINED", ""),
    (11.12, "photo", "41", "MANSION", "New York"),
    (12.04, "photo", "14", "MANHATTAN", ""),
    (13.24, "photo", "15", "PRIVATE JET", ""),
    (13.70, "photo", "12", "PRIVATE JET", ""),
    (14.80, "photo", "16", "HIS OWN|ISLAND", "Little St. James"),
    (15.40, "photo", "23", "HIS OWN|ISLAND", "Little St. James"),
    (15.80, "photo", "88", "HIS OWN|ISLAND", "Little St. James"),
    (16.20, "photo", "84", "PRESIDENTS", ""),
    (16.62, "photo", "91", "PRESIDENTS", ""),
    (17.04, "none", "", "PROFESSORS", ""),
    (17.88, "photo", "76", "KNEW HIM", ""),
    (18.70, "photo", "84", "A PHOTO|ALONE", ""),
    (19.52, "photo", "91", "PROVES|NO CRIME", ""),
    (20.35, "photo", "76", "PROVES|NO CRIME", ""),
    (21.12, "photo", "18", "BEHIND", ""),
    (21.88, "photo", "40", "CLOSED|DOORS", ""),
    (22.80, "photo", "74", "HE ABUSED", ""),
    (23.52, "none", "", "UNDERAGE GIRLS", ""),
    (25.04, "photo", "21", "SOME|JUST 14", "federal indictment, 2019"),
    (27.20, "none", "", "2008", ""),
    (28.36, "cut", "03", "SECRET DEAL", ""),
    (29.92, "none", "", "13 MONTHS", "in jail, 2008–2009"),
    (31.72, "photo", "08", "OUT FOR|WORK", ""),
    (33.20, "photo", "86", "6 DAYS|A WEEK", "up to 12 hours a day"),
    (34.64, "photo", "41", "2019", ""),
    (36.00, "photo", "51", "THE FBI", ""),
    (36.72, "photo", "59", "BROKE DOWN|HIS DOOR", ""),
    (38.32, "photo", "27", "SAWED OPEN", ""),
    (39.16, "photo", "50", "HIS SAFE", ""),
    (40.36, "none", "", "DIAMONDS", ""),
    (41.16, "none", "", "PASSPORTS", ""),
    (42.04, "photo", "52", "HARD|DRIVES", ""),
    (43.24, "photo", "53", "NOT IN THE|WARRANT", ""),
    (45.08, "photo", "22", "AGENTS|CAME BACK", ""),
    (46.80, "photo", "50", "SAFE|EMPTY", "contents gone"),
    (48.40, "photo", "54", "DAYS|LATER", ""),
    (49.40, "photo", "52", "IT ALL|CAME BACK", ""),
    (50.88, "none", "", "2 SUITCASES", ""),
    (52.56, "full", "courthouse", "5 WEEKS LATER", ""),
    (54.70, "photo", "60", "DEAD", "August 10, 2019"),
    (55.70, "none", "", "GUARDS SLEPT", "watchdog report, 2023"),
    (57.20, "none", "", "NOT RECORDING", "most cameras on his unit"),
    (59.20, "none", "", "SUICIDE", "official finding"),
    (61.12, "photo", "47", "3 MILLION|PAGES", "released by the Justice Department"),
    (61.95, "photo", "87", "3 MILLION|PAGES", "released by the Justice Department"),
    (62.60, "photo", "93", "3 MILLION|PAGES", "released by the Justice Department"),
    (63.44, "none", "", "1,000+ VICTIMS", "Justice Department / FBI, July 2025"),
    (65.52, "cut", "63", "NEVER STOOD TRIAL", ""),
    (67.50, "end", "", "", ""),
]


def fr(t): return round(math.floor(t * FPS + 0.5) / FPS, 4)
def snap(t): return 0.0 if t == 0 else fr(BEAT_0 + round((t - BEAT_0) / BEAT_P) * BEAT_P)


def beats_in(s, e):
    k = math.ceil((s - BEAT_0) / BEAT_P - 1e-6); out = []
    while BEAT_0 + k * BEAT_P < e - 0.05:
        out.append(fr(BEAT_0 + k * BEAT_P)); k += 1
    return out


def width(line, size):   # Bebas Neue: real advance widths
    from PIL import ImageFont
    return ImageFont.truetype("hf/assets/fonts/BebasNeue.ttf", 200).getlength(line) * size / 200


def fit(text, w, cap):
    return int(min(cap, *(cap * w / width(l, cap) for l in text.split("|"))))


def main():
    els, tw = [], []
    st = [snap(x[0]) for x in SHOTS]
    assert all(b > a for a, b in zip(st, st[1:])), [SHOTS[i] for i in range(len(st) - 1) if st[i + 1] <= st[i]]
    prev = None
    for i, (_, kind, src, text, cap) in enumerate(SHOTS):
        s, e = st[i], (st[i + 1] if i + 1 < len(st) else END)
        d, a = round(e - s, 4), f's{i:02d}'
        bts = beats_in(s + 0.01, e)
        clip = f'class="clip" data-start="{s}" data-duration="{d}"'
        if kind == "end":
            ch = "".join(f'<span class="tc" id="c{j}">{c}</span>' for j, c in enumerate("@ck"))
            els.append(f'<div id="{a}" {clip} data-track-index="1" style="background:#000"><div class="typed">{ch}</div></div>')
            tw += [f'tl.set("#c{j}",{{opacity:1}},{round(s + 0.12 + j * 0.125, 4)});' for j in range(3)]
            continue
        inner, tx, size, cy, side = "", 960, 0, 540, "center"
        if kind == "photo":
            w, h = Image.open(f"hf/assets/photos/{src}.jpg").size
            if w > h: k = 1140 / w
            else: k = min(1080 / h, 860 / w)
            w, h = round(w * k), round(h * k)
            top = (1080 - h) // 2
            inner = f'<img id="{a}-i" class="pic" src="assets/photos/{src}.jpg" alt="" style="left:0;top:{top}px;width:{w}px;height:{h}px" />'
            room = 1920 - w
            tx, size = w + room / 2, fit(text, room * 0.80, 300)
            org = f"0px {h // 2}px"
        elif kind == "full":
            inner = f'<img id="{a}-i" class="fullpic" src="assets/broll/{src}.jpg" alt="" />' if src else ""
            org, size = "50% 50%", fit(text, 1560, 330)
        elif kind == "cut":
            w, h = Image.open(f"hf/assets/cut/{src}.png").size
            H = {"63": 800, "07": 850, "03": 960}[src]
            w = round(w * H / h)
            size = fit(text, 1640, 400); cy = 60 + size * 0.42
            inner = f'<img id="{a}-i" class="cutp" src="assets/cut/{src}.png" alt="" style="left:{960 - w // 2}px;top:{1080 - H + (0 if src != "03" else 130)}px;width:{w}px;height:{H}px" />'
            org = "50% 100%"
        else:
            size = fit(text, 1500, 420)
        if inner:
            hi = {"photo": 1.0, "full": 1.18, "cut": 1.09}[kind]; lo = 0.93 if kind == "photo" else 1.0
            for j, t in enumerate([s] + bts):   # photos never grow past the frame: they stay whole
                tw.append(f'tl.set("#{a}-i",{{scale:{lo if j % 2 == 0 else hi},transformOrigin:"{org}"}},{t});')
        lines = text.split("|"); n = len(lines)
        spans = "".join('<div class="ln">' + "".join(f'<span class="ch" data-layout-allow-occlusion data-layout-allow-overflow>{"&nbsp;" if c == " " else html.escape(c)}</span>' for c in l) + "</div>" for l in lines)
        txt = f'<div class="t" id="{a}-t" style="left:{tx:.0f}px;top:{cy:.0f}px;font-size:{size}px">{spans}</div>'
        if cap:
            cl = "cap hand" if i == 0 else "cap"
            ct = cy + size * 0.45 * n + 26
            if kind == "cut": ct = 985; 
            txt += f'<div class="{cl}" style="left:{tx if kind != "cut" else 1640:.0f}px;top:{ct:.0f}px">{html.escape(cap)}</div>'
        if text != prev:   # letters track in, blur clears in two frames; the same title never re-enters
            for r, l in enumerate(lines):
                g = 0.0875 * size * len(l) / max(1, len(l) - 1)
                tw.append(f'tl.fromTo("#{a}-t .ln:nth-child({r + 1}) .ch",{{x:function(i){{return (i-{(len(l) - 1) / 2})*{g * (0.6 if kind == "photo" else 1):.2f};}}}},{{x:0,duration:0.3333,ease:"power1.out"}},{s});')
            for k, b in enumerate((14, 5, 0)):
                tw.append(f'tl.set("#{a}-t",{{filter:"blur({b}px)"}},{fr(s + k / FPS)});')
        for j, t in enumerate(bts):
            tw.append(f'tl.set("#{a}-t",{{scale:{(1.07 if kind == "photo" else 1.1) if j % 2 == 0 else 1}}},{t});')
        prev = text
        order = txt + inner if kind == "cut" else inner + txt   # cut-outs stand in front of the title
        els.append(f'<div id="{a}" {clip} data-track-index="1">{order}</div>')

    page = f'''<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Bebas Neue"; src: url("assets/fonts/BebasNeue.ttf"); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: #d8001c; }}
      #light {{ position: absolute; inset: 0; background: radial-gradient(ellipse 75% 85% at 58% 42%, #f5122f 0%, #e3001f 42%, #a80018 100%); }}
      .clip {{ position: absolute; inset: 0; overflow: hidden; }}
      .pic {{ position: absolute; box-shadow: 0 0 0 4px {INK}, 26px 30px 60px rgba(50,0,8,0.6); }}
      .fullpic {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
      .cutp {{ position: absolute; filter: drop-shadow(46px 14px 30px rgba(60,0,10,0.75)); }}
      .t {{ position: absolute; translate: -50% -50%; text-align: center; font-family: "Bebas Neue", sans-serif; color: {INK}; line-height: 0.92; white-space: nowrap; }}
      .t .ch {{ display: inline-block; }}
      .cap {{ position: absolute; translate: -50% 0; white-space: nowrap; font-family: Inter, sans-serif; font-size: 40px; font-weight: 700; color: #fff; }}
      .hand {{ font-size: 44px; font-weight: 800; }}
      .typed {{ position: absolute; left: 0; right: 0; top: 505px; text-align: center; font-family: Inter, sans-serif; font-weight: 700; font-size: 56px; color: #ff2a45; }}
      .tc {{ opacity: 0; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1920" data-height="1080" data-fps="24">
      <div id="light"></div>
      {(chr(10) + "      ").join(els)}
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
    print(len(els), "shots,", len(tw), "tweens, end", END)
    print(" ".join(f"{t:.2f}" for t in st))


if __name__ == "__main__":
    main()
