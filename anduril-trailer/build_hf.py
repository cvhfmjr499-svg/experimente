"""Generate hf/index.html for the ~53 s Anduril video from scenes.py (motion grammar of the earlier videos,
plus the newer reference: person with a logo beside them, a typed sign-off, black cold open).

Motion grammar measured frame by frame from the reference (24 fps):
- hard cuts between beats; nothing fades out
- a word lands whole: first frame ~24 px blur and ~1.2x wide, sharp after 4 frames,
  settled after ~7 frames, then dead still
- key words get a white light sweep through the glyphs ~5 frames after landing (~2 frames a glyph)
- a person is reframed on every new line (hard cut), creeps in slowly, and flips between
  lit and shadow in a single frame
- source cards land oversized, translucent and blurred in ~4 frames, then a diagonal glare crosses them

Run: python3 build_hf.py   then   cd hf && npx hyperframes render --fps 24
"""
import html, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scenes import SCENES, CHANNEL, HANDLE  # (start, kind, text, caption, person)

FPS = 24
VOICE = 51.23
END = math.floor(53.6 * FPS) / FPS
INK = "#14000a"
SHINE = {"ALL-SEEING", "MAVEN"}
ZOOM = [1.0, 1.045, 1.09, 1.13]  # per-beat punch levels inside a bar
# more pictures, as in the reference: photo on the left half with the line on the right
HALF = {}
ADD_PERSON = {}  # a person behind a key word, like FAILLITE / CRISE in the reference
BROLL_IMG = {2: "treasury_red.jpg", 39: "treasury_red.jpg"}
# person framing measured from the reference: head ~400 px wide, head top ~190 px at the base zoom
# eye close-up strips (newer t4ctix videos): one strip slams in on every beat until the frame is covered
# only on the longer person shots, so the full frame of eyes is held for a while before the cut
# placed where the voice names the person: "January 1989. Reagan ...", "January 2001. Clinton ...":
# strips start on the first beat after the spoken date ends and hold through the name card, up to the number.
# (person, mode, end of the spoken date in the voice track, scene index of the number that follows)
NOCUT = set()  # photos that keep their full framing (people at the edges)
EYES = []   # user: eye bands at the end did not fit; removed (refs use them mid-video)   # surveillance: eye bands; watching: face columns
# each person gets a different photo in each of their scenes (cycled per appearance)
VARIANTS = {"luckey": ["luckey", "luckey_b"]}  # user: a different photo on each new appearance
# transitions (reference): eye bands or face columns of the next person slide in over the last ~0.45 s before a cut
WIPES = []
FLAGBG = {}
STAIR = [1.00, 1.04, 1.08, 1.00, 1.04, 1.08, 1.12, 1.04]   # ms scan of all 13 refs: 686 jumps, median +4.0 % forward, -8.2 % back
FRAMES = [(0.84, 0), (0.86, -10), (0.83, 0), (0.87, -15), (0.85, -5)]  # person reframes: scale, x


# beat grid of the music (Matryoshka II, measured with librosa: 145.0 BPM, first beat 0.3388 s)
BEAT_P, BEAT_0 = 60 / 145.0, 0.3388


def fit_clip(name, dur):
    """Footage exactly as long as its slot: short source shots are slowed down with motion-interpolated
    in-between frames (user: clips froze on their last frame)."""
    import subprocess
    src = f"clips/{name}.mp4"
    out = f"{name}_{int(round(dur * 1000))}.mp4"
    path = f"hf/assets/clips/{out}"
    if not os.path.exists(path):
        n = int(subprocess.check_output(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                                         "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", src]).strip())
        k = max(1.0, dur / (n / FPS))
        vf = f"setpts={k:.4f}*PTS" + (",minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1" if k > 1 else "")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-vf", vf, "-t", f"{dur + 0.1:.3f}",
                        "-r", "24", "-an", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", path], check=True)
    return out


def beat_index(t):
    return math.floor((t - BEAT_0) / BEAT_P + 1e-6)


def beat_time(k):
    return BEAT_0 + k * BEAT_P


def snap_beat(t, tol=60 / 145.0 / 2 + 0.01):
    """Every cut on the nearest beat (reference: all cuts on the beat grid)."""
    k = round((t - BEAT_0) / BEAT_P)
    b = beat_time(k)
    return b if abs(b - t) <= tol else t


def fn(t):  # nearest frame (for beat-locked events)
    return round(t * FPS) / FPS


def fr(t):  # snap to the frame grid (round down: a rounded-up time lands a frame late)
    return math.floor(t * FPS + 1e-6) / FPS


def esc(s):
    return html.escape(s, quote=True)


def scene_start(i):
    return 0.0 if i == 0 else fn(snap_beat(SCENES[i][0]))


def scene_end(i):
    return scene_start(i + 1) if i + 1 < len(SCENES) else END


def font_size(kind, text, has_person, half=False):
    # Bebas + stroke: ~0.37 em per glyph; caps ~0.72 em (reference: 300-390 px caps next to a person, ~350 alone)
    longest = max(len(l) for l in text.split("\n"))
    if kind == "name":
        return min(205, int(820 / (longest * 0.37)))
    area = 700 if half else (640 if has_person else 1400)   # refs: a word alone ends at ~75 % of the width
    cap = 400 if has_person else 490
    if text.count("\n") and not has_person:
        cap = 360   # two lines alone on the stage must both fit inside the frame
    return min(cap, int(area / (longest * 0.37)))


def lcg(seed):
    x = seed
    while True:
        x = (x * 1103515245 + 12345) & 0x7FFFFFFF
        yield x / 0x7FFFFFFF


clips, tweens = [], []
shot_no = 0
seen = {}
p3d_clock = {}

prev_who = None
pstate = {"n": 0, "next_lit": True, "lv": 0}
for i, (s0, kind, text, caption, who) in enumerate(SCENES):
    s, e = scene_start(i), scene_end(i)
    dur = round(e - s, 4)
    sid = f"s{i:02d}"
    who = who or ADD_PERSON.get(i)
    photo = None
    if kind in ("pnum", "vnum"):   # the 5th field names the photo / clips, not a person
        photo, who = who, None
    if i == 0 and kind != "open":   # user: the channel name "ck" belongs on the first shot
        clips.append(f'''      <div id="{sid}-hd" class="clip" data-start="{s}" data-duration="{dur}" data-track-index="4" style="z-index:8"><div class="openhandle" style="top:800px">{esc("".join(CHANNEL))}</div></div>''')

    # ---- cold open: dark close-up, the person's name small in red (reference: first second)
    if kind == "closeup":
        clips.append(f'''      <div id="{sid}" class="clip closeup" data-start="{s}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" style="z-index:2">
        <img id="{sid}-img" src="assets/closeup/{who}.jpg" alt="" /><div class="cuname">{esc(text)}</div><div class="cuname sub">{esc("".join(CHANNEL).lower()) if i == 0 else ""}</div>
      </div>''')
        tweens.append(f'tl.fromTo("#{sid}-img",{{scale:1.0}},{{scale:1.035,duration:{dur},ease:"none"}},{s});')
        continue

    # ---- opening on the red stage: the OpenAI mark, the channel handle under it
    if kind == "open":
        clips.append(f'''      <div id="{sid}" class="clip stage" data-start="{s}" data-duration="{dur}" data-track-index="3" data-track-kind="graphics" style="z-index:5">
        <img class="openlogo" id="{sid}-logo" src="assets/logos/openai_logo.png" alt="OpenAI" />
        <div class="openhandle" id="{sid}-h">{esc("".join(CHANNEL))}</div>
      </div>''')
        tweens.append(f'tl.fromTo("#{sid}-logo",{{opacity:0.4,scale:1.12,filter:"blur(12px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.25,ease:"expo.out"}},{s});')
        tweens.append(f'tl.fromTo("#{sid}-logo",{{y:0}},{{y:-6,duration:{dur},ease:"none",immediateRender:false}},{s + 0.25:.4f});')
        tweens.append(f'tl.fromTo("#{sid}-h",{{opacity:0}},{{opacity:1,duration:0.12,ease:"none"}},{fr(s + 0.35):.4f});')
        continue

    # ---- typed sign-off on the red stage (reference: "youngmajority.us" typed letter by letter)
    if kind == "type":
        chars = "".join(f'<span class="tc" id="{sid}-c{j}">{esc(c)}</span>' for j, c in enumerate(text))
        clips.append(f'''      <div id="{sid}" class="clip stage endcard" data-start="{s}" data-duration="{dur}" data-track-index="3" data-track-kind="graphics" style="z-index:5">
        <div class="typed">{chars}</div>
      </div>''')
        for j in range(len(text)):
            tweens.append(f'tl.set("#{sid}-c{j}",{{opacity:1}},{fr(s + 0.12 + j * 0.125):.4f});')
        continue

    # ---- extreme close-up: the face huge on the right, cut by the frame, lit from one side; slow push
    if kind == "cu":
        clips.append(f'''      <div id="{sid}" class="clip cu" data-start="{s}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" style="z-index:2">
        <img id="{sid}-img" src="assets/people/{who}_cu.png" alt="" />
      </div>''')
        tweens.append(f'tl.fromTo("#{sid}-img",{{scale:1.0,x:0}},{{scale:1.06,x:-30,duration:{dur},ease:"none"}},{s});')
        continue

    # ---- black end card, the name small in red (reference: last seconds)
    if kind == "end":
        clips.append(f'''      <div id="{sid}" class="clip endcard" data-start="{s}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" style="z-index:9">
        <div class="typed" style="opacity:1">{esc(HANDLE)}</div>
      </div>''')
        continue

    # ---- two photos side by side (e.g. the two flags for "two countries")
    if kind == "pair":
        pa, pb = text.split("|")
        clips.append(f'''      <div id="{sid}" class="clip pair" data-start="{s}" data-duration="{dur}" data-track-index="0" data-track-kind="graphics" style="z-index:1">
        <div class="ph l"><img id="{sid}-a" src="assets/broll/{pa}.jpg" alt="" /></div><div class="ph r"><img id="{sid}-b" src="assets/broll/{pb}.jpg" alt="" /></div>
      </div>''')
        tweens.append(f'tl.fromTo("#{sid}-a",{{scale:1.04}},{{scale:1.08,duration:{dur},ease:"none"}},{s});')
        tweens.append(f'tl.fromTo("#{sid}-b",{{scale:1.04}},{{scale:1.08,duration:{dur},ease:"none"}},{s});')
        continue

    # ---- two people side by side (reference: two portraits next to each other, lit and dark together)
    if kind == "split":   # two portraits side by side, each with its own flag in the photo, held large
        a, b = who.split(",")
        clips.append(f'''      <div id="{sid}" class="clip split" data-start="{s}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" style="z-index:2">
        <div class="half l"><img id="{sid}-ca" src="assets/broll/{a}_half.jpg" alt="" /></div>
        <div class="half r"><img id="{sid}-cb" src="assets/broll/{b}_half.jpg" alt="" /></div>
        <div class="seam"></div>
      </div>''')
        tweens.append(f'tl.fromTo("#{sid}-ca",{{scale:1.02,y:0}},{{scale:1.07,y:-12,duration:{dur},ease:"none"}},{s});')
        tweens.append(f'tl.fromTo("#{sid}-cb",{{scale:1.02,y:0}},{{scale:1.07,y:-12,duration:{dur},ease:"none"}},{s});')
        continue

    # ---- two people (refs r01 F234-263, measured frame by frame): left person alone with a thin line in the middle,
    #      the second person appears hard on the next beat, on the beat after that both go dark together
    if kind == "duo":
        a, bb = who.split(",")
        t1 = fn(beat_time(beat_index(s) + 1))
        t2 = fn(beat_time(beat_index(s) + 2))
        clips.append(f'''      <div id="{sid}" class="clip duo" data-start="{s}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" style="z-index:2">
        <div class="dh l"><div class="cam" id="{sid}-ca"><img class="plate" src="assets/people/{a}_dark.png" alt="" /><img class="plate" id="{sid}-la" src="assets/people/{a}_lit.png" alt="" /></div></div>
        <div class="dh r" id="{sid}-rb"><div class="cam" id="{sid}-cb"><img class="plate" src="assets/people/{bb}_dark.png" alt="" /><img class="plate" id="{sid}-lb" src="assets/people/{bb}_lit.png" alt="" /></div></div>
        <div class="seam"></div>
      </div>''')
        tweens.append(f'tl.fromTo("#{sid}-ca",{{scale:1.0}},{{scale:{1 + 0.0015 * dur * FPS:.4f},duration:{dur},ease:"none"}},{s});')
        tweens.append(f'tl.fromTo("#{sid}-cb",{{scale:1.0}},{{scale:{1 + 0.0015 * (e - t1) * FPS:.4f},duration:{e - t1:.4f},ease:"none"}},{t1});')
        tweens.append(f'tl.set("#{sid}-rb",{{opacity:0}},{s});')
        tweens.append(f'tl.set("#{sid}-rb",{{opacity:1}},{t1});')
        if t2 < e - 0.5 / FPS:
            tweens.append(f'tl.set("#{sid}-la,#{sid}-lb",{{opacity:0}},{t2});')
        prev_who = None
        continue

    # ---- intro / watermark card (reference: "TAC [head] TIX" for ~1 s, person lit, no flicker, slow push-in)
    if kind == "intro":
        clips.append(f'''      <div id="{sid}" class="clip intro" data-start="{s}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" style="z-index:2">
        <div class="icam" id="{sid}-cam">
          <div class="iw t">WORLD ECONOMY</div>
          <div class="iw c">{esc("".join(CHANNEL))}</div>
        </div>
      </div>''')
        tweens.append(f'tl.fromTo("#{sid}-cam",{{scale:1}},{{scale:1.045,duration:{dur},ease:"none"}},{s});')
        continue

    # ---- person: its own clip per line, reframed each time (hard cut), slow creep, 1-frame lit flips
    if who:
        sc, dx = FRAMES[shot_no % len(FRAMES)]
        shot_no += 1
        if i in FLAGBG:   # the president in front of his country's flag
            clips.append(f'''      <div id="{sid}-fl" class="clip flagbg" data-start="{s}" data-duration="{dur}" data-track-index="0" data-track-kind="graphics" style="z-index:1">
        <img id="{sid}-fli" src="assets/broll/{FLAGBG[i]}.jpg" alt="" />
      </div>''')
            tweens.append(f'tl.fromTo("#{sid}-fli",{{scale:1.04,x:0}},{{scale:1.08,x:-18,duration:{dur},ease:"none"}},{s});')
        vs = VARIANTS.get(who, [who])
        if prev_who not in vs and kind != "card":   # a new appearance of this person -> the next photo; the same run keeps its photo
            seen[who] = seen.get(who, -1) + 1
        who = vs[seen[who] % len(vs)]
        pid = f"{sid}-p"
        if kind == "card":   # reference: the headline card sits next to a dark close-up of the face
            base = who.split("_")[0]
            clips.append(f'''      <div id="{pid}" class="clip cu" data-start="{s}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" style="z-index:2">
        <img id="{pid}-img" src="assets/people/{base}_cu.png" alt="" />
      </div>''')
            tweens.append(f'tl.fromTo("#{pid}-img",{{scale:1.0}},{{scale:1.04,duration:{dur},ease:"none"}},{s});')
            prev_who = None
        else:
            clips.append(f'''      <div id="{pid}" class="clip person" data-start="{s}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" style="z-index:2">
        <div class="cam" id="{pid}-cam"><img class="plate" id="{pid}-dk" src="assets/people/{who}_dark.png" alt="" /><img class="plate" id="{pid}-lit" src="assets/people/{who}_lit.png" alt="" /></div>
      </div>''')
            # measured on the references from the person's outline against the red (area per frame, r04 F36-F193,
            # r01 F105-F134 / F313-F343, r06 F186-F212): inside each beat the person creeps forward +0.15 % per frame;
            # on every beat the framing jumps hard, a staircase forward and back again (r04 Macron, sqrt area):
            # 1.00 1.07 1.10 1.18 | 1.00 1.07 1.01 1.03 1.07 1.12 | ... anchored at the bottom of the person.
            # The staircase runs on across words while the same person stays; lit and dark alternate on every beat.
            same = prev_who == who
            if not same:
                pstate["lv"] = 0
            k, t0 = beat_index(s), s
            lit = True if not same else pstate["next_lit"]
            first = True
            while t0 < e - 0.5 / FPS:
                t1 = min(e, fn(beat_time(k + 1)))
                z0 = STAIR[pstate["lv"] % len(STAIR)]
                z1 = z0 * (1 + 0.0015 * (t1 - t0) * FPS)
                ir = "" if first else ",immediateRender:false"
                tweens.append(f'tl.fromTo("#{pid}-cam",{{scale:{z0:.4f}}},{{scale:{z1:.4f},duration:{t1 - t0:.4f},ease:"none"{ir}}},{t0:.4f});')
                tweens.append(f'tl.set("#{pid}-lit",{{opacity:{1 if lit else 0}}},{t0:.4f});')
                if t1 - t0 > 0.5 * BEAT_P:   # a sliver before the next beat keeps its state (no 1-frame flash)
                    lit = not lit
                    pstate["lv"] += 1
                first = False
                k, t0 = k + 1, t1
            pstate["next_lit"] = lit
    prev_who = who if who else None

    # ---- giant word behind the person (refs r01 CNEWS F403-422, r07 "2026"): person in front, word cut by the frame
    if kind == "behind":
        clips.append(f'''      <div id="{sid}-bw" class="clip stage" data-start="{s}" data-duration="{dur}" data-track-index="0" data-track-kind="graphics" style="z-index:1">
        <div class="bigword" id="{sid}-bwt" style="font-size:{min(760, int(1350 / (len(text) * 0.40)))}px" data-layout-allow-overflow>{esc(text)}</div>
      </div>''')
        tweens.append(f'tl.fromTo("#{sid}-bwt",{{scale:1.0}},{{scale:{1 + 0.0008 * dur * FPS:.4f},duration:{dur},ease:"none"}},{s});')
        continue

    # ---- logo alone, centred, with one line under it (who pays / who uses it)
    if kind == "clogo":
        wide = text.endswith("_logo")
        clips.append(f'''      <div id="{sid}" class="clip stage" data-start="{s}" data-duration="{dur}" data-track-index="3" data-track-kind="graphics" style="z-index:5">
        <img class="clogo{' wide' if wide else ''}" id="{sid}-logo" src="assets/logos/{text}.png" alt="" />
        <div class="clcap" id="{sid}-c">{esc(caption)}</div>
      </div>''')
        tweens.append(f'tl.fromTo("#{sid}-logo",{{opacity:0,scale:1.1,filter:"blur(12px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.28,ease:"expo.out"}},{s});')
        tweens.append(f'tl.fromTo("#{sid}-logo",{{y:0}},{{y:-8,duration:{dur - 0.28:.4f},ease:"none",immediateRender:false}},{s + 0.28:.4f});')
        tweens.append(f'tl.fromTo("#{sid}-c",{{opacity:0,y:10}},{{opacity:1,y:0,duration:0.25,ease:"power2.out"}},{fr(s + 0.3):.4f});')
        continue

    # ---- logo beside the person (reference: VOA / Palantir / CIA marks next to the silhouette)
    if kind == "plogo":
        wide = text.endswith("_logo")
        clips.append(f'''      <div id="{sid}-lg" class="clip stage" data-start="{s}" data-duration="{dur}" data-track-index="3" data-track-kind="graphics" style="z-index:5">
        <img class="logo{' wide' if wide else ''}" id="{sid}-logo" src="assets/logos/{text}.png" alt="" />
      </div>''')
        c0 = fr(s + 2 / FPS)
        tweens.append(f'tl.fromTo("#{sid}-logo",{{opacity:0.4,scale:1.16,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.22,ease:"expo.out"}},{c0});')
        continue

    # ---- source card over a person shot (reference: small translucent card lands, glare crosses it)
    if kind == "card":
        src, head = text.split("|")
        clips.append(f'''      <div id="{sid}" class="clip stage" data-start="{s}" data-duration="{dur}" data-track-index="3" data-track-kind="graphics" style="z-index:5">
        <div class="card pc" id="{sid}-card"><div class="src">{esc(src)}</div><div class="head">{esc(head)}</div><div class="glare" id="{sid}-glare"></div></div>
      </div>''')
        c0 = fr(s + 2 / FPS)
        tweens.append(f'tl.fromTo("#{sid}-card",{{opacity:0.45,scale:1.18,rotation:-2.5,filter:"blur(6px)"}},{{opacity:1,scale:1,rotation:0,filter:"blur(0px)",duration:0.2,ease:"expo.out"}},{c0});')
        tweens.append(f'tl.fromTo("#{sid}-glare",{{xPercent:-160}},{{xPercent:260,duration:0.38,ease:"power1.inOut"}},{fr(s + 0.45):.4f});')
        continue

    # ---- topical photo, full frame (red duotone), optional source card: text = "photo|source|headline"
    if kind == "broll":
        parts = text.split("|")
        photo = parts[0]
        card = len(parts) == 3
        cut = fn(beat_time(beat_index(s + min(1.0, dur * 0.45)) + 1))
        if cut >= e - 0.2 or photo in NOCUT:
            cut = e
        card_html = (f'<div class="card" id="{sid}-card"><div class="src">{esc(parts[1])}</div><div class="head">{esc(parts[2])}</div><div class="glare" id="{sid}-glare"></div></div>') if card else ""
        clips.append(f'''      <div id="{sid}" class="clip broll" data-start="{s}" data-duration="{dur}" data-track-index="0" data-track-kind="graphics" style="z-index:1">
        <div class="kb" id="{sid}-kb"><img src="assets/broll/{photo}.jpg" alt="" /></div>
        {card_html}
      </div>''')
        tweens.append(f'tl.fromTo("#{sid}-kb",{{scale:1.06,x:0,y:0}},{{scale:1.09,x:-20,duration:{cut - s:.4f},ease:"none"}},{s});')
        if cut < e:  # intra-shot cut to a tighter framing (reference)
            tweens.append(f'tl.fromTo("#{sid}-kb",{{scale:1.28,x:90,y:-60}},{{scale:1.32,x:70,y:-60,duration:{e - cut:.4f},ease:"none",immediateRender:false}},{cut});')
        k = beat_index(s) + 1
        while beat_time(k) < e - 0.5 / FPS:
            tweens.append(f'tl.set("#{sid}-kb img",{{y:{20 if k % 2 else 0}}},{fn(beat_time(k)):.4f});')
            k += 1
        if card:
            c0 = fr(s + 2 / FPS)
            tweens.append(f'tl.fromTo("#{sid}-card",{{opacity:0.45,scale:1.18,rotation:-2.5,filter:"blur(6px)"}},{{opacity:1,scale:1,rotation:0,filter:"blur(0px)",duration:0.2,ease:"expo.out"}},{c0});')
            tweens.append(f'tl.fromTo("#{sid}-glare",{{xPercent:-160}},{{xPercent:260,duration:0.38,ease:"power1.inOut"}},{fr(s + 0.45):.4f});')
        continue

    # ---- key word over its photo (reference look): bright red photo, black word on top,
    #      camera punches in on every beat and the photo flips light/dark on the beat like the people
    onph = kind in ("pnum", "vnum")
    if kind == "vnum":   # footage behind the word: clips "a+b" play one after another, cut on beats
        parts = photo.split("+")
        cuts = [s] + [fn(beat_time(beat_index(s + dur * j / len(parts)))) for j in range(1, len(parts))] + [e]
        if any(b2 - a2 < 0.2 for a2, b2 in zip(cuts, cuts[1:])):   # beats too close: split evenly
            cuts = [s + dur * j / len(parts) for j in range(len(parts))] + [e]
        for j, c in enumerate(parts):
            t0, t1 = cuts[j], cuts[j + 1]
            clips.append(f'''      <div id="{sid}-v{j}" class="vwrap" style="z-index:1">
        <video id="{sid}-vid{j}" class="clip" src="assets/clips/{fit_clip(c, t1 - t0)}" data-start="{t0:.4f}" data-duration="{t1 - t0:.4f}" data-track-index="0" muted playsinline></video>
      </div>''')
            tweens.append(f'tl.fromTo("#{sid}-vid{j}",{{scale:1.03}},{{scale:1.08,duration:{t1 - t0:.4f},ease:"none"}},{t0:.4f});')
    elif onph:
        clips.append(f'''      <div id="{sid}-ph" class="clip broll pnum" data-start="{s}" data-duration="{dur}" data-track-index="0" data-track-kind="graphics" style="z-index:1">
        <div class="kb" id="{sid}-kb"><img src="assets/broll/{photo}_hi.jpg" alt="" /></div><div class="flick" id="{sid}-fk"></div>
      </div>''')
        # photo: one slow, smooth push (no flicker)
        tweens.append(f'tl.fromTo("#{sid}-kb",{{scale:1.03}},{{scale:1.08,duration:{dur},ease:"none"}},{s});')

    # ---- live counter
    if kind == "counter":
        clips.append(f'''      <div id="{sid}" class="clip stage" data-start="{s}" data-duration="{dur}" data-track-index="3" data-track-kind="graphics" style="z-index:5">
        <div class="block center" id="{sid}-b"><div class="ln" style="font-size:150px"><span id="counter">$338,417,630,552,000</span></div><div class="cap">{esc(caption)}</div></div>
      </div>''')
        tweens.append(f'tl.fromTo("#{sid}-b",{{scaleX:1.25,scaleY:1.15,filter:"blur(24px)"}},{{scaleX:1,scaleY:1,filter:"blur(0px)",duration:0.3,ease:"expo.out"}},{s});')
        tweens.append(f'''(function(){{var o={{v:338417630552000}};tl.to(o,{{v:338417630552000+{dur:.2f}*1300000,duration:{dur:.3f},ease:"none",onUpdate:function(){{document.getElementById("counter").textContent="$"+Math.round(o.v).toLocaleString("en-US");}}}},{s});}})();''')
        continue

    # ---- photo on the left half (hard cut in, slow creep, jumps on the beat)
    half = HALF.get(i)
    if half:
        clips.append(f'''      <div id="{sid}-ph" class="clip halfph" data-start="{s}" data-duration="{dur}" data-track-index="0" data-track-kind="graphics" style="z-index:1">
        <div class="kb" id="{sid}-ph-kb"><img src="assets/broll/{half}_half.jpg" alt="" /></div>
      </div>''')
        tweens.append(f'tl.fromTo("#{sid}-ph-kb",{{scale:1.08,x:0}},{{scale:1.13,x:-14,duration:{dur},ease:"none"}},{s});')
        k = beat_index(s) + 1
        while beat_time(k) < e - 0.5 / FPS:
            tweens.append(f'tl.set("#{sid}-ph-kb img",{{y:{20 if k % 2 else 0}}},{fn(beat_time(k)):.4f});')
            k += 1

    # ---- a line of type
    has_p = who is not None
    fs = font_size(kind, text.replace("|", "\n"), has_p, bool(half))
    cls = "name" if kind == "name" else ("half" if half else ("right" if has_p else "center"))
    if onph:
        cls += " onph"
    shine = dur >= 0.8  # refs (ms scan): a soft light band crosses the word in 6-7 frames, 5-8 frames after it lands
    lines = []
    strike = "|" in text   # refs r01 F224: the old number struck through (hard, no animation), the new one under it
    if strike:
        text = text.replace("|", "\n")
    for li, line in enumerate(text.split("\n")):
        chars = "".join(f'<span class="ch" data-layout-allow-occlusion>{"&nbsp;" if c == " " else esc(c)}</span>' for c in line)
        sh = f'<span class="shine" id="{sid}-sh{li}" aria-hidden="true" data-layout-allow-occlusion>{esc(line)}</span>' if shine else ""
        if strike and li == 0:
            lines.append(f'<div class="ln old" id="{sid}-l{li}"><span class="ink">{chars}</span><span class="bar"></span></div>')
            continue
        lines.append(f'<div class="ln" id="{sid}-l{li}"><span class="ink">{chars}</span>{sh}</div>')
    cap_html = f'<div class="cap" data-layout-allow-occlusion>{esc(caption)}</div>' if caption else ""
    clips.append(f'''      <div id="{sid}" class="clip stage" data-start="{s}" data-duration="{dur}" data-track-index="3" data-track-kind="graphics" style="z-index:5">
        <div class="block {cls}" id="{sid}-b" style="font-size:{fs}px">{"".join(lines)}{cap_html}</div>
      </div>''')
    # lands whole: wide + heavily blurred on frame 1, sharp in 4 frames, settled in ~7, then still
    # reference (frame by frame): only the big line moves. Frame 1 is ~23 % wider but only ~4.5 % taller:
    # the letters stand apart and track in over ~8 frames (expo out); blur for 2-3 frames; caption is static.
    nmax = max(len(l) for l in text.split("\n"))
    ls0 = 0.0875 * nmax / (nmax - 1) if nmax > 1 else 0   # frame 1 = 1.20x final width (r04 F451/F531/F630)
    # refs frame by frame (r04 F451/F630, r09 F312): the new word is blurred and spread for exactly ONE frame (41.7 ms)
    t1f = fr(s + 1 / FPS)
    if ls0:
        d = ls0 * fs  # px between neighbouring glyphs on frame 1
        for li, line in enumerate(text.split("\n")):
            n = len(line)
            c = 0 if kind == "name" else (n - 1) / 2
            for part in ("ink",):  # the sweep starts once the letters have (almost) settled
                tweens.append(f'tl.fromTo("#{sid}-l{li} .{part} .ch",{{x:function(i){{return (i-{c})*{d:.2f};}}}},{{x:0,duration:{8 / FPS:.4f},ease:"power1.out"}},{s});')   # 8 frames, quad-out: 1.20 1.16 1.11 1.07 1.045 1.025 1.01 1.005 1.00
    # blur: frame 1 strong, frame 2 about half, sharp from frame 3 (r04 F451-453, F531-533, F630-632)
    tweens.append(f'tl.set("#{sid}-b .ln",{{filter:"blur(16px)"}},{s});')
    tweens.append(f'tl.set("#{sid}-b .ln",{{filter:"blur(6px)"}},{fr(s + 1 / FPS):.4f});')
    tweens.append(f'tl.set("#{sid}-b .ln",{{filter:"blur(0px)"}},{fr(s + 2 / FPS):.4f});')
    if not has_p and not half and kind != "name":
        # text-only shots: the line steps ~21 px on every beat and back on the next
        d = 21 if i % 2 else -21
        k = beat_index(s) + 1
        while beat_time(k) < e - 0.5 / FPS:
            if beat_time(k) - s > 0.25:
                tweens.append(f'tl.set("#{sid}-b",{{y:{d if k % 2 else 0}}},{fn(beat_time(k)):.4f});')
            k += 1
    if shine:
        n = max(len(l) for l in text.split("\n"))
        sweep = 6 / FPS   # r04 F537-542, r09 F119-125, r08 F23-28
        tweens.append(f'tl.fromTo("#{sid} .shine",{{backgroundPosition:"81% 0"}},{{backgroundPosition:"16% 0",duration:{sweep:.3f},ease:"none",immediateRender:false}},{fr(s + 6 / FPS):.4f});')   # r04 F537-542: narrow soft band, on the first letter in frame 7, on the last in frame 12

# ---- eye strips (after the scene loop: they span scene cuts)
for ei, (who_e, mode, after, nxt, until) in enumerate(EYES):
    # strips land on the half-beat grid (8th notes), so all three are in quickly and the full face holds
    half = BEAT_P / 2
    if after is None:  # over the scene's own length (Mullen's name card)
        s, e = scene_start(nxt), scene_start(until)
        t_first = s + 1 / FPS
    else:
        s, e = after, scene_start(nxt)
        t_first = after + 1 / FPS
    k = math.ceil((t_first - BEAT_0) / BEAT_P - 1e-6)
    dur = e - s
    order = [0, 1, 2]   # refs r01 F165-173 top band alone, F174-183 all three  # columns: one face, left side first, then middle, then right
    for j, slot in enumerate(order):
        t0 = fn(BEAT_0 + (k + min(j, 1)) * BEAT_P)
        if t0 > e - 3 / FPS:
            break
        bid = f"eye{ei}-{j}"
        if j == 0:   # user rule: once the eye bands come in, no word stays visible behind them
            for si in range(len(SCENES)):
                if scene_start(si) < e and scene_end(si) > t0:
                    tweens.append(f'tl.set("#s{si:02d}-b",{{opacity:0}},{max(t0, scene_start(si)):.4f});')
        if mode == "h":
            box = f"left:0;top:{slot * 360}px;width:1920px;height:360px"
            img = f"assets/eyes/{who_e}_h{slot}.jpg"
        else:
            box = f"left:{slot * 640}px;top:0;width:640px;height:1080px"
            img = f"assets/eyes/{who_e}_v{slot}.jpg"
        clips.append(f'''      <div id="{bid}" class="clip eyeband" data-start="{t0}" data-duration="{round(e - t0, 4)}" data-track-index="4" data-track-kind="graphics" style="z-index:7;{box}">
        <img id="{bid}-i" src="{img}" alt="" />
      </div>''')
        if mode == "h":
            d = 1 if j % 2 == 0 else -1
            tweens.append(f'tl.fromTo("#{bid}-i",{{scale:1.03,x:{-18 * d}}},{{scale:1.06,x:{18 * d},duration:{e - t0:.4f},ease:"none"}},{t0});')
        else:  # columns drift together on one clock, so the face stays joined at the seams
            x0 = -14 + 28 * (t0 - s) / dur
            tweens.append(f'tl.fromTo("#{bid}-i",{{x:{x0:.2f}}},{{x:14,duration:{e - t0:.4f},ease:"none"}},{t0});')

# ---- wipes into a cut: strips slide in from alternating sides, one every 3 frames, and stay until the cut
for wi, (ci, who_w, mode) in enumerate(WIPES):
    cut = scene_start(ci)
    for j in range(3):
        t0 = fr(cut - 0.45 + j * 0.15)
        bid = f"wipe{wi}-{j}"
        if mode == "h":
            slot = [1, 0, 2][j]
            box = f"left:0;top:{slot * 360}px;width:1920px;height:360px"
            img = f"assets/eyes/{who_w}_h{slot}.jpg"
            frm = -1920 if j % 2 == 0 else 1920
            tw = f'tl.fromTo("#{bid}",{{x:{frm}}},{{x:0,duration:0.16,ease:"expo.out"}},{t0});'
        else:
            slot = [2, 1, 0][j]
            box = f"left:{slot * 640}px;top:0;width:640px;height:1080px"
            img = f"assets/eyes/{who_w}_v{slot}.jpg"
            tw = f'tl.fromTo("#{bid}",{{x:{1920 - slot * 640}}},{{x:0,duration:0.16,ease:"expo.out"}},{t0});'
        clips.append(f'''      <div id="{bid}" class="clip eyeband" data-start="{t0}" data-duration="{round(cut - t0, 4)}" data-track-index="6" data-track-kind="graphics" style="z-index:8;{box}">
        <img src="{img}" alt="" />
      </div>''')
        tweens.append(tw)

doc = f'''<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Bebas Neue"; src: url("assets/fonts/BebasNeue.ttf"); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: #e9001c; }}
      #bg {{ position: absolute; inset: 0; z-index: 0;
        background: radial-gradient(ellipse 80% 75% at 50% 40%, #ec0a2b 0%, #dc0022 55%, #b20019 100%); }}
      .clip {{ position: absolute; inset: 0; }}
      .person .cam {{ position: absolute; inset: 0; transform-origin: 0% 100%; }}
      .plate {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; }}
      .broll {{ overflow: hidden; }}
      .broll .kb {{ position: absolute; inset: 0; }}
      .broll .kb img {{ width: 100%; height: 100%; object-fit: cover; }}
      .vwrap {{ position: absolute; inset: 0; overflow: hidden; pointer-events: none; }}
      .vwrap video {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
      .card {{ position: absolute; left: 650px; top: 360px; width: 620px; padding: 22px 26px 26px; overflow: hidden;
        background: rgba(242, 84, 104, 0.88); border: 1px solid rgba(255, 190, 200, 0.55);
        color: {INK}; font-family: Inter, sans-serif; }}
      .card .src {{ font-size: 20px; letter-spacing: 0.04em; opacity: 0.65; margin-bottom: 10px; }}
      .card .head {{ font-size: 30px; font-weight: 700; line-height: 1.22; }}
      .card .glare {{ position: absolute; top: -40%; left: 0; width: 38%; height: 180%; transform: rotate(18deg);
        background: linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,235,240,0.45) 50%, rgba(255,255,255,0) 100%); }}
      .block {{ position: absolute; top: 0; bottom: 0; display: flex; flex-direction: column; justify-content: center;
        font-family: "Bebas Neue", sans-serif; color: {INK}; line-height: 0.86; transform-origin: 50% 45%; }}
      .block .ln {{ position: relative; white-space: nowrap; }}
      .block .ch {{ display: inline-block; }}
      .eyeband {{ overflow: hidden; background: #0a0003; }}
      .eyeband img {{ position: absolute; left: -16px; top: 0; width: calc(100% + 32px); height: 100%; object-fit: cover; }}
      .block {{ font-kerning: none; }}
      .block .shine {{ position: absolute; left: 0; top: -0.15em; right: 0; padding-top: 0.15em; padding-bottom: 0.1em; color: transparent;
        background-image: linear-gradient(100deg, rgba(235,225,228,0) 45.5%, rgba(235,225,228,0.85) 50%, rgba(235,225,228,0) 54.5%);
        background-size: 260% 100%; background-repeat: no-repeat; background-position: 130% 0;
        -webkit-background-clip: text; background-clip: text; -webkit-text-stroke: 0; }}
      .block.center {{ left: 0; right: 0; text-align: center; padding-bottom: 10px; }}
      .block.right {{ left: 990px; right: 230px; text-align: center; padding-bottom: 170px; }}
      .halfph {{ overflow: hidden; }}
      .halfph .kb {{ position: absolute; left: 0; top: 0; width: 960px; height: 1080px; overflow: hidden; }}
      .halfph .kb img {{ position: absolute; left: 0; top: -20px; width: 960px; height: 1120px; object-fit: cover; }}
      .block.half {{ left: 980px; right: 60px; text-align: center; }}
      .block.half .shine {{ text-align: center; }}
      .block.name .ln {{ transform-origin: 0% 50%; }}
      .block.name {{ left: 1200px; right: 30px; text-align: left; padding-bottom: 130px; transform-origin: 0% 45%; }}
      .block.center .shine, .block.right .shine {{ text-align: center; }}
      .intro .icam {{ position: absolute; inset: 0; transform-origin: 50% 60%; }}
      .intro .iw {{ position: absolute; top: 205px; font-family: "Bebas Neue", sans-serif; font-size: 400px; line-height: 1; color: {INK}; }}
      .intro .iw.l {{ right: 1285px; text-align: right; }}
      .intro .iw.r {{ left: 1285px; }}
      .intro .iw.t {{ left: 0; right: 0; top: 235px; font-size: 290px; text-align: center; }}
      .intro .iw.c {{ left: 0; right: 0; top: 545px; font-size: 330px; text-align: center; }}
      .intro .iperson {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; transform-origin: 470px 1080px;
        transform: translate(490px, 0px) scale(0.84);
        -webkit-mask-image: linear-gradient(90deg, transparent 40px, #000 150px, #000 790px, transparent 900px);
        mask-image: linear-gradient(90deg, transparent 40px, #000 150px, #000 790px, transparent 900px); }}
      .closeup {{ overflow: hidden; background: #34030c; }}
      .closeup img {{ position: absolute; inset: 0; width: 1920px; height: 1080px; transform-origin: 66% 50%; }}
      .cuname {{ position: absolute; left: 330px; top: 520px; font-family: Inter, sans-serif; font-weight: 700; font-size: 30px; color: #d3002a; }}
      .endcard {{ background: #000; }}
      .cuname.sub {{ top: 560px; font-size: 24px; }}
      .logo {{ position: absolute; left: 1120px; top: 250px; width: 520px; height: 520px; object-fit: contain; }}
      .logo.wide {{ left: 1130px; top: 340px; width: 720px; height: 174px; }}
      .person .cam {{ position: absolute; inset: 0; transform-origin: 23% 100%; }}
      .duo .dh {{ position: absolute; top: 0; width: 957px; height: 1080px; overflow: hidden; }}
      .duo .dh.l {{ left: 0; }}
      .duo .dh.r {{ left: 963px; }}
      .duo .cam {{ position: absolute; left: 38px; top: 0; width: 1920px; height: 1080px; transform-origin: 442px 1080px; }}
      .duo .seam {{ position: absolute; left: 957px; top: 0; width: 6px; height: 1080px; background: #120004; }}
      .bigword {{ position: absolute; left: 420px; right: 0; top: 50%; transform-origin: 50% 50%; margin-top: -330px; text-align: center;
        font-family: "Bebas Neue", sans-serif; font-size: 760px; line-height: 0.86; color: {INK}; white-space: nowrap; }}
      .block .ln.old {{ font-size: 0.55em; align-self: center; }}
      .block .ln.old .bar {{ position: absolute; left: -4%; right: -4%; top: 44%; height: 0.09em; background: {INK}; }}
      .person .plate {{ position: absolute; inset: 0; width: 1920px; height: 1080px; }}
      .cu {{ overflow: hidden; background: radial-gradient(ellipse 70% 80% at 32% 45%, #5c0012 0%, #33000a 60%, #1c0006 100%); }}
      .cu img {{ position: absolute; inset: 0; width: 1920px; height: 1080px; transform-origin: 80% 50%; }}
      .openlogo {{ position: absolute; left: 460px; top: 400px; width: 1000px; height: 241px; object-fit: contain; }}
      .openhandle {{ position: absolute; left: 0; right: 0; top: 700px; text-align: center; font-family: Inter, sans-serif; font-weight: 600; font-size: 40px; color: {INK}; }}
      .typed {{ position: absolute; left: 0; right: 0; top: 505px; text-align: center; font-family: Inter, sans-serif; font-weight: 600; font-size: 44px; color: #d3002a; }}
      .clogo {{ position: absolute; left: 660px; top: 230px; width: 600px; height: 480px; object-fit: contain; }}
      .clogo.wide {{ left: 410px; top: 330px; width: 1100px; height: 266px; }}
      .clcap {{ position: absolute; left: 260px; right: 260px; top: 770px; text-align: center; font-family: Inter, sans-serif; font-weight: 600; font-size: 38px; line-height: 1.25; color: #1e0006; }}
      .typed .tc {{ opacity: 0; }}
      .endcard .typed {{ color: #d3002a; }}
      .cuname.center {{ left: 0; right: 0; text-align: center; }}
      .split .half {{ position: absolute; top: 0; width: 960px; height: 1080px; overflow: hidden; }}
      .split .half.l {{ left: 0; }}
      .split .half.r {{ left: 963px; width: 957px; }}
      .split .half img {{ position: absolute; left: 0; top: -20px; width: 960px; height: 1120px; transform-origin: 50% 30%; }}
      .flagbg {{ overflow: hidden; }}
      .flagbg img {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; }}
      .pnum .flick {{ position: absolute; inset: 0; background: rgba(40, 0, 8, 0.22); opacity: 0; }}
      .block.onph {{ align-items: center; }}
      .block.onph .cap {{ display: inline-block; background: #e9001c; padding: 8px 18px 10px; }}
      .split .seam {{ position: absolute; left: 957px; top: 0; width: 6px; height: 1080px; background: #120004; }}
      .split .cam {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; transform-origin: 0px 1080px; }}
      .broll .card {{ top: 690px; }}
      .card.pc {{ left: 1040px; top: 360px; width: 640px; }}
      .pair .ph {{ position: absolute; top: 0; width: 954px; height: 1080px; overflow: hidden; }}
      .pair .ph.l {{ left: 0; }}
      .pair .ph.r {{ left: 966px; }}
      .pair {{ background: #000; }}
      .pair img {{ width: 100%; height: 100%; object-fit: cover; }}
      .cap {{ font-family: Inter, sans-serif; font-weight: 600; font-size: 34px; line-height: 1.25; color: #1e0006;
        -webkit-text-stroke: 0; margin-top: 70px; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1920" data-height="1080" data-fps="{FPS}">
      <div id="bg"></div>
{chr(10).join(clips)}
      <audio id="voice" src="voice_lola.mp3" data-start="0" data-duration="{VOICE}" data-track-index="5" data-volume="1"></audio>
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
print(f"{len(clips)} clips, {len(tweens)} tweens, end {END}")
