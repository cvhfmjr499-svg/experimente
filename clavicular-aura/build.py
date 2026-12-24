"""Clavicular aura edit (~30 s): no voice, no facts. Song from bar 92 (muffled part), drop at bar 96, one cut per beat after it."""
FPS, P = 24, 60 / 145
DROP = 159.387                         # measured: hats start on the offbeat right after this beat
def B(k): return round(round(k * P * FPS) / FPS, 4)
END = B(73.5)
SONG0 = DROP - B(16)                   # song time at video 0
# (beat, photo, plate): bg = dark, cut = plain red and brighter
SHOTS = [(0, "c31", "bg"), (4, "c29l", "bg"), (8, "c30", "bg"), (12, "c25", "bg")]
def flip(k, n): return [(k + j, n, "bg" if j % 2 else "cut") for j in range(4)]          # one photo, light flips on the beat
def run(k, *ns): return [(k + j, n, "bg" if j % 2 else "cut") for j, n in enumerate(ns)]   # new photo on every beat
SHOTS += (flip(16, "c27") + run(20, "c30", "c31", "c29l", "c26") + flip(24, "c28") + flip(28, "c32") + flip(32, "c25")
          + run(36, "c26", "c30", "c31", "c29l") + flip(40, "c30") + flip(44, "c26") + flip(48, "c31") + run(52, "c32", "c29l", "c25", "c30")
          + flip(56, "c29l") + flip(60, "c28") + run(64, "c31", "c26", "c30", "c32") + flip(68, "c27"))
WORDS = [(0, 4, "CLAVICULAR"), (4, 8, "SAY NOTHING"), (8, 12, "JUST"), (12, 15, "WATCH"), (16, 20, "AURA"), (20, 24, "+10,000"),
         (24, 28, "UNBOTHERED"), (28, 32, "ALWAYS"), (32, 36, "LOCKED IN"), (36, 40, "EVERY ANGLE"), (40, 44, "NO NOTES"),
         (44, 48, "THINKING"), (48, 52, "ABOUT WHAT"), (52, 56, "NOBODY KNOWS"), (56, 60, "STILL CALM"), (60, 64, "STILL FLYING"),
         (64, 68, "+100,000"), (68, 72, "INFINITE AURA")]
CY = 885
els, tw = [], []
for i, (k, n, tag) in enumerate(SHOTS):
    e = 15 if k == 12 else SHOTS[i + 1][0] if i + 1 < len(SHOTS) else 72
    s, d = B(k), round(B(e) - B(k), 4)
    els.append(f'<div id="s{i}" class="clip" data-start="{s}" data-duration="{d}" data-track-index="0" style="z-index:1"><img id="s{i}-i" src="assets/people/{n}_{tag}.jpg" alt="" /></div>')
    if k < 16:      # slow push while the song is muffled
        tw.append(f'tl.fromTo("#s{i}-i",{{scale:1}},{{scale:1.14,duration:{d},ease:"power1.in"}},{s});')
    else:           # every beat lands: hit, then settle
        z = 1.34 if k == 16 else 1.16
        tw.append(f'tl.fromTo("#s{i}-i",{{scale:{z}}},{{scale:1.02,duration:{d * 0.8:.4f},ease:"power3.out"}},{s});')
    if k in (16, 32, 48, 68):
        for j, (x, y) in enumerate(((22, -12), (-18, 10), (11, 7), (-6, -4), (0, 0))):
            tw.append(f'tl.set("#s{i}-i",{{x:{x},y:{y}}},{round(s + j / FPS, 4)});')
els.append(f'<div id="fl" class="clip" data-start="{B(16)}" data-duration="{round(1 / FPS, 4)}" data-track-index="6" style="z-index:7;background:#fff"></div>')
for i, (a, b, text) in enumerate(WORDS):
    s, d, n = B(a), round(B(b) - B(a), 4), len(text)
    size = min(330, int(1500 / (n * 0.4)))
    chars = "".join(f'<span class="ch" data-layout-allow-occlusion>{"&nbsp;" if c == " " else c}</span>' for c in text)
    hand = f'<div class="hand">ck</div>' if i == 0 else ""
    els.append(f'<div id="t{i}" class="clip ttl" data-start="{s}" data-duration="{d}" data-track-index="3" style="z-index:5"><div class="t" id="t{i}-t" style="font-size:{size}px">'
               f'<span class="w"><span>{chars}</span><span class="shine" aria-hidden="true" data-layout-allow-occlusion>{text}</span></span></div>{hand}</div>')
    gap = 0.0875 * n / (n - 1) * size
    tw.append(f'tl.fromTo("#t{i}-t .ch",{{x:function(i){{return (i-{(n - 1) / 2})*{gap:.2f};}}}},{{x:0,duration:{8 / FPS:.4f},ease:"power1.out"}},{s});')
    for j, bl in enumerate((16, 6, 0)):
        tw.append(f'tl.set("#t{i}-t",{{filter:"blur({bl}px)"}},{round(s + j / FPS, 4)});')
    if a >= 16:
        for j in range(a, b):
            tw.append(f'tl.set("#t{i}",{{scale:{1 if (j - a) % 2 == 0 else 1.1},transformOrigin:"50% {CY}px"}},{B(j)});')
    q = round(s + 6 / FPS, 4)
    tw += [f'tl.set("#t{i}-t .shine",{{opacity:1}},{q});',
           f'tl.fromTo("#t{i}-t .shine",{{backgroundPosition:"81% 0"}},{{backgroundPosition:"16% 0",duration:{6 / FPS},ease:"none",immediateRender:false}},{q});',
           f'tl.set("#t{i}-t .shine",{{opacity:0}},{round(s + 12 / FPS, 4)});']
els.append(f'<div id="end" class="clip" data-start="{B(72)}" data-duration="{round(END - B(72), 4)}" data-track-index="3" style="z-index:9;background:#000"><div class="typed">@ck</div></div>')
page = f'''<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Bebas Neue"; src: url("assets/fonts/BebasNeue.ttf"); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: #000; }}
      .clip {{ position: absolute; inset: 0; overflow: hidden; }}
      .clip img {{ position: absolute; inset: 0; width: 100%; height: 100%; transform-origin: 50% 12%; }}
      .t {{ position: absolute; left: 0; right: 0; top: {CY}px; transform: translateY(-50%); text-align: center; font-family: "Bebas Neue", sans-serif; color: #14000a; line-height: 0.9; white-space: nowrap; }}
      .w {{ position: relative; display: inline-block; }}
      .ch {{ display: inline-block; }}
      .shine {{ position: absolute; left: 0; top: -0.15em; right: 0; padding: 0.15em 0 0.1em; color: transparent; opacity: 0;
        background-image: linear-gradient(100deg, rgba(235,225,228,0) 45.5%, rgba(235,225,228,0.85) 50%, rgba(235,225,228,0) 54.5%);
        background-size: 260% 100%; background-repeat: no-repeat; background-position: 130% 0; -webkit-background-clip: text; background-clip: text; }}
      .hand {{ position: absolute; left: 0; right: 0; top: 1006px; text-align: center; font-family: Inter, sans-serif; font-size: 44px; font-weight: 800; color: #14000a; }}
      .typed {{ position: absolute; left: 0; right: 0; top: 505px; text-align: center; font-family: Inter, sans-serif; font-weight: 600; font-size: 44px; color: #d3002a; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1920" data-height="1080" data-fps="24">
      {(chr(10) + "      ").join(els)}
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
open("song.txt", "w").write(f"{SONG0:.4f} {END} {B(72)}\n"); print("song from", round(SONG0, 3), "drop at", B(16), "end", END)
