"""Generate hf/index.html (HyperFrames composition) from the scene list in render2.py.

Run: python3 build_hf.py   then   cd hf && npx hyperframes render
"""
import html, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render2 import SCENES  # (start, kind, text, caption, person)

END = 79.6
INK = "#16000a"
PERSON_FLICKER_SEED = 11

# ---------------------------------------------------------------- helpers

def esc(s):
    return html.escape(s, quote=True)


def scene_end(i):
    return SCENES[i + 1][0] if i + 1 < len(SCENES) else END


def font_size(kind, text, has_person):
    longest = max(len(l) for l in text.split("\n"))
    if kind == "name":
        return min(150, int(820 / (longest * 0.43)))
    area = 1040 if has_person else 1560
    cap = 290 if has_person else 330
    return min(cap, int(area / (longest * 0.44)))


def lcg(seed):
    x = seed
    while True:
        x = (x * 1103515245 + 12345) & 0x7FFFFFFF
        yield x / 0x7FFFFFFF


# ---------------------------------------------------------------- person runs
runs = []  # (person, start, end)
for i, s in enumerate(SCENES):
    p = s[4]
    if not p:
        continue
    if runs and runs[-1][0] == p and abs(runs[-1][2] - s[0]) < 1e-6:
        runs[-1] = (p, runs[-1][1], scene_end(i))
    else:
        runs.append((p, s[0], scene_end(i)))

# ---------------------------------------------------------------- markup
clips, tweens = [], []
z = 10

for ri, (p, a, b) in enumerate(runs):
    pid = f"p{ri}"
    dur = round(b - a, 3)
    clips.append(f'''      <div id="{pid}" class="clip person" data-start="{a}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" style="z-index:2">
        <div class="cam" id="{pid}-cam">
          <img id="{pid}-dark" class="plate" src="assets/people/{p}_dark.png" alt="" />
          <img id="{pid}-lit" class="plate" src="assets/people/{p}_lit.png" alt="" />
        </div>
      </div>''')
    # entrance / drift / exit (camera: inOut, arrivals: expo.out)
    if a == 0:
        tweens.append(f'tl.set("#{pid}-cam",{{opacity:1,x:0}},0);')
    else:
        tweens.append(f'tl.fromTo("#{pid}-cam",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:0.7,ease:"expo.out"}},{a});')
    tweens.append(f'tl.fromTo("#{pid}-cam",{{scale:1.04}},{{scale:1.0,duration:{max(0.8, dur - 0.2):.3f},ease:"power2.inOut",immediateRender:false}},{a});')
    tweens.append(f'tl.to("#{pid}-cam",{{opacity:0,x:-24,duration:0.22,ease:"power3.in"}},{b - 0.24:.3f});')
    # soft lit <-> silhouette breathing: deterministic schedule
    rnd = lcg(PERSON_FLICKER_SEED + ri * 97)
    tweens.append(f'tl.set("#{pid}-lit",{{opacity:0}},{a});')
    t, lit = a + 0.35, False
    while t < b - 0.4:
        lit = not lit
        tweens.append(f'tl.to("#{pid}-lit",{{opacity:{0.95 if lit else 0},duration:0.18,ease:"sine.inOut"}},{t:.3f});')
        t += (0.35 + next(rnd) * 0.55) if lit else (0.45 + next(rnd) * 0.9)

for i, (s, kind, text, caption, who) in enumerate(SCENES):
    e = scene_end(i)
    dur = round(e - s, 3)
    sid = f"s{i:02d}"
    if kind == "broll":
        src, head = text.split("|")
        clips.append(f'''      <div id="{sid}" class="clip broll" data-start="{s}" data-duration="{dur}" data-track-index="0" data-track-kind="graphics" style="z-index:1">
        <div class="kb" id="{sid}-kb"><img src="assets/broll/treasury_red.jpg" alt="U.S. Treasury building" /></div>
        <div class="card" id="{sid}-card"><div class="src">{esc(src)}</div><div class="head">{esc(head)}</div></div>
      </div>''')
        tweens.append(f'tl.fromTo("#{sid}-kb",{{opacity:0,scale:1.12,x:40}},{{opacity:1,scale:1.06,x:0,duration:0.6,ease:"expo.out"}},{s});')
        tweens.append(f'tl.to("#{sid}-kb",{{scale:1.0,x:-40,duration:{dur - 0.6:.3f},ease:"power1.inOut"}},{s + 0.6:.3f});')
        tweens.append(f'tl.fromTo("#{sid}-card",{{opacity:0,y:24,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.5,ease:"expo.out"}},{s + 0.35:.3f});')
        tweens.append(f'tl.to(["#{sid}-kb","#{sid}-card"],{{opacity:0,duration:0.2,ease:"power3.in"}},{e - 0.22:.3f});')
        continue
    if kind == "counter":
        clips.append(f'''      <div id="{sid}" class="clip stage" data-start="{s}" data-duration="{dur}" data-track-index="3" data-track-kind="graphics" style="z-index:5">
        <div class="block center" id="{sid}-b"><div class="big" id="counter" style="font-size:190px">$38,400,000,000,000</div><div class="cap" id="{sid}-cap">{esc(caption)}</div></div>
      </div>''')
        tweens.append(f'tl.fromTo("#{sid}-b",{{opacity:0,filter:"blur(10px)",scale:1.03}},{{opacity:1,filter:"blur(0px)",scale:1,duration:0.4,ease:"expo.out"}},{s});')
        tweens.append(f'''(function(){{var o={{v:38400000000000}};tl.to(o,{{v:38400000000000+{dur:.2f}*116000000*9,duration:{dur:.3f},ease:"none",onUpdate:function(){{document.getElementById("counter").textContent="$"+Math.round(o.v).toLocaleString("en-US");}}}},{s});}})();''')
        continue
    has_p = who is not None
    fs = font_size(kind, text, has_p)
    cls = "name" if kind == "name" else ("right" if has_p else "center")
    lines_html = []
    ci = 0
    for line in text.split("\n"):
        chars = "".join(
            f'<span class="ch" id="{sid}-c{ci + k}">{esc(c) if c != " " else "&nbsp;"}</span>' for k, c in enumerate(line))
        ci += len(line)
        lines_html.append(f'<div class="ln">{chars}</div>')
    cap_html = f'<div class="cap" id="{sid}-cap">{esc(caption)}</div>' if caption else ""
    clips.append(f'''      <div id="{sid}" class="clip stage" data-start="{s}" data-duration="{dur}" data-track-index="3" data-track-kind="graphics" style="z-index:5">
        <div class="block {cls}" id="{sid}-b" style="font-size:{fs}px">{"".join(lines_html)}{cap_html}</div>
      </div>''')
    n = ci
    stagger = 0.1 if kind == "name" else min(0.045, 0.34 / max(1, n))
    sel = f'"#{sid} .ch"'
    if kind == "name":
        # names: per letter, opacity .3 -> 1 with slight blur, 0.1 s apart (letters a beat apart)
        tweens.append(f'tl.fromTo({sel},{{opacity:0,filter:"blur(6px)"}},{{opacity:1,filter:"blur(0px)",duration:0.3,ease:"power4.out",stagger:{min(0.06, 0.5 / max(1, n)):.3f}}},{s});')
    else:
        # numbers/words: each glyph flashes white, blurred, then lands in ink
        tweens.append(f'tl.fromTo({sel},{{opacity:0,color:"#fff2f4",filter:"blur(10px)",y:10}},{{opacity:1,color:"{INK}",filter:"blur(0px)",y:0,duration:0.42,ease:"expo.out",stagger:{stagger:.3f}}},{s});')
    if caption:
        tweens.append(f'tl.fromTo("#{sid}-cap",{{opacity:0,filter:"blur(4px)"}},{{opacity:0.85,filter:"blur(0px)",duration:0.35,ease:"power2.out"}},{s + 0.22:.3f});')
    # blur-swap exit: whole block blurs out and fades just before the next beat
    out_d = min(0.18, max(0.1, dur * 0.25))
    tweens.append(f'tl.to("#{sid}-b",{{opacity:0,filter:"blur(10px)",scale:0.985,duration:{out_d:.3f},ease:"power3.in"}},{e - out_d - 0.02:.3f});')

# ---------------------------------------------------------------- document
doc = f'''<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Bebas Neue"; src: url("assets/fonts/BebasNeue.ttf"); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: #e2001f; }}
      #bg {{ position: absolute; inset: 0; z-index: 0;
        background: radial-gradient(ellipse 75% 70% at 50% 42%, #ea0626 0%, #d8001f 55%, #a40016 100%); }}
      .clip {{ position: absolute; inset: 0; }}
      .person .cam {{ position: absolute; inset: 0; transform-origin: 20% 100%; }}
      .plate {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; }}
      .broll .kb {{ position: absolute; inset: -60px; }}
      .broll .kb img {{ width: 100%; height: 100%; object-fit: cover; }}
      .card {{ position: absolute; left: 640px; top: 380px; width: 640px; padding: 24px 28px 28px;
        background: rgba(238, 78, 98, 0.86); color: {INK}; font-family: Inter, sans-serif; }}
      .card .src {{ font-size: 22px; letter-spacing: 0.06em; opacity: 0.7; margin-bottom: 10px; }}
      .card .head {{ font-size: 28px; font-weight: 700; line-height: 1.25; }}
      .block {{ position: absolute; font-family: "Bebas Neue", sans-serif; color: {INK}; line-height: 0.9; }}
      .block .ln {{ white-space: nowrap; }}
      .block .ch {{ display: inline-block; }}
      .block.center {{ left: 0; right: 0; top: 50%; transform: translateY(-55%); text-align: center; }}
      .block.right {{ left: 760px; right: 100px; top: 50%; transform: translateY(-55%); text-align: center; }}
      .block.name {{ left: 1000px; right: 120px; top: 50%; transform: translateY(-55%); text-align: left; }}
      .cap {{ font-family: Inter, sans-serif; font-size: 28px; font-weight: 400; line-height: 1.3;
        color: {INK}; opacity: 0.85; margin-top: 22px; letter-spacing: 0.01em; }}
      .big {{ font-family: "Bebas Neue", sans-serif; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1920" data-height="1080" data-motion-blur="on">
      <div id="bg"></div>
{chr(10).join(clips)}
      <audio id="voice" src="voice_lola.mp3" data-start="0" data-duration="78.76" data-track-index="5" data-volume="1"></audio>
      <audio id="music" src="assets/music/matryoshka.mp3" data-start="0" data-duration="{END}" data-track-index="7" data-volume="0.18" data-fade-in="0.6" data-fade-out="1.5"></audio>
      <audio id="bed" src="assets/bed.wav" data-start="0" data-duration="{END}" data-track-index="6" data-volume="0.8"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {(chr(10) + "      ").join(tweens)}
      tl.set({{}}, {{}}, {END});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hf", "index.html"), "w") as f:
    f.write(doc)
print(f"{len(clips)} clips, {len(tweens)} tweens")
