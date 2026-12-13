#!/usr/bin/env python3
"""Baut timeline.json + Kasten-PNGs. Alle Frames/Positionen aus analysis/breakdown.json bzw. den Messungen."""
import json, textwrap
from PIL import Image, ImageDraw, ImageFont

FONT = '/root/.fonts/'
BEBAS = FONT + 'bebas-neue-latin-400-normal.ttf'
BEBAS_L = FONT + 'bebas-neue-latin-400-normal.ttf'
UB = FONT + 'ubuntu-latin-700-normal.ttf'
ROB = FONT + 'roboto-latin-400-normal.ttf'
INTER = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
END = 1041  # letzter Frame des Edits (danach nur TikTok-Abspann)

shots = {s['start']: s for s in json.load(open('analysis/shots_measured.json'))}
raw = json.load(open('analysis/text_boxes_raw.json'))


def ink_w(path, size, s):
    b = ImageFont.truetype(path, size).getbbox(s); return b[2] - b[0], b[3] - b[1]


def size_for_h(path, s, h):
    lo, hi = 5, 900
    for _ in range(40):
        mid = (lo + hi) / 2
        if ink_w(path, mid, s)[1] < h: lo = mid
        else: hi = mid
    return round(lo, 1)


def size_for_w(path, s, w):
    lo, hi = 5, 900
    for _ in range(40):
        mid = (lo + hi) / 2
        if ink_w(path, mid, s)[0] < w: lo = mid
        else: hi = mid
    return round(lo, 1)


# ---------------- Bild-Segmente (Start-Frames = gemessene Schnitte)
PLATES = [(0, 's000'), (20, 's020'), (30, 's030'), (40, 's040'), (50, 's050'), (60, 's060'), (70, 's070'), (71, 's071'),
          (80, 's080'), (90, 's090'), (110, 'red'), (120, 's120'), (130, 's130'), (140, 's140'), (150, 's150'), (155, 's155'),
          (160, 's160'), (165, 's165'), (170, 's170'), (189, 's189'), (209, 's209'), (229, 's229'), (239, 's239'), (259, 's259'),
          (279, 's279'), (289, 's289'), (318, 's318'), (338, 's338'), (358, 's358'), (378, 's378'), (393, 's393'), (418, 's418'),
          (438, 's438'), (458, 's458'), (468, 's468'), (477, 's477'), (497, 's497'), (517, 's517'), (537, 's537'), (557, 's557'),
          (577, 's577'), (596, 's596'), (616, 's616'), (636, 's636'), (656, 's656'), (676, 's676'), (696, 's696'), (716, 's716'),
          (726, 'red'), (736, 's736'), (741, 's741'), (756, 's756'), (775, 's775'), (785, 's785'), (805, 's805'), (825, 's825'),
          (845, 's845'), (855, 's855'), (875, 's875'), (894, 's894'), (904, 's904'), (924, 's924'),
          (944, 'red'), (949, 'red'), (954, 'red'), (959, 'red'), (964, 'red'), (969, 'red'), (974, 'red'), (979, 'red'),
          (994, 'black')]
segs = []
for i, (a, p) in enumerate(PLATES):
    b = (PLATES[i + 1][0] - 1) if i + 1 < len(PLATES) else END
    sg = {"start_frame": a, "end_frame": b, "source": {"type": "image", "path": f"plates/{p}.png"}, "fit": "cover",
          "transition_in": {"type": "cut"}}
    m = shots.get(a)
    if m and p not in ('red', 'black') and (abs(m['zoom_pct']) >= 0.5 or abs(m['dx']) >= 3 or abs(m['dy']) >= 3):
        z = m['zoom_pct'] / 100
        s0 = 1.0 + max(0.0, -z) + 0.004  # nie kleiner als bildfuellend
        sg["transform"] = [{"frame": a, "scale": s0, "x": 0, "y": 0},
                           {"frame": b, "scale": round(s0 * (1 + z), 5), "x": m['dx'], "y": m['dy'], "ease": "linear"}]
    segs.append(sg)

texts, overlays = [], []
C_TXT = '#030000'

# Label oben + Schluss-Satz (Inter SemiBold, #D50014, Breite an Messung geeicht)
lab = size_for_w(INTER, 'Jeffrey Epstein', 157)
texts.append(dict(text='Wall Street', font=INTER, size=lab, color='#D50014', anchor='lt', x=208, y=282, start_frame=0, end_frame=19))
pres = size_for_w(INTER, 'Présumés innocents.', 215)
texts.append(dict(text='Keine Anlageberatung.', font=INTER, size=pres, color='#D50014', anchor='mm', x=511, y=291, start_frame=1003, end_frame=END))

# Namen (2 Zeilen, Bebas Neue, Zeile 1 Unterkante y=246, Zeile 2 Oberkante y=262, max. Breite 418 px)
NAMES = [  # (Zeile1, Zeile2, [(start,end,x)])
    ('LEHMAN', 'BROTHERS', [(189, 238, 515)]),
    ('WIRECARD', 'AG', [(318, 357, 518)]),
    ('FTX', 'TRADING', [(418, 437, 566), (438, 457, 546), (458, 467, 566)]),
    ('SILICON VALLEY', 'BANK', [(537, 576, 518)]),
    ('CREDIT', 'SUISSE', [(636, 675, 578)]),
    ('CHINA', 'EVERGRANDE', [(756, 784, 566), (785, 804, 586)]),
    ('SIGNA', 'HOLDING', [(875, 903, 568)]),
]
for l1, l2, spans in NAMES:
    sz = size_for_h(BEBAS, 'JEAN-LUC', 78)
    wmax = max(ink_w(BEBAS, sz, l1)[0], ink_w(BEBAS, sz, l2)[0])
    if wmax > 418: sz = round(sz * 418 / wmax, 1)
    for a, b, x in spans:
        texts.append(dict(text=l1, font=BEBAS, size=sz, color=C_TXT, anchor='lb', x=x, y=246, start_frame=a, end_frame=b, z=1))
        texts.append(dict(text=l2, font=BEBAS, size=sz, color=C_TXT, anchor='lt', x=x, y=262, start_frame=a, end_frame=b, z=1))

# Grosse Zahlen
s2008 = size_for_w(BEBAS, '2008', 884)
texts.append(dict(text='2008', font=BEBAS, size=s2008, color='#020000', anchor='lb', x=72, y=401, start_frame=90, end_frame=109, z=1))
overlays.append(dict(path='plates/s090_cut.png', x=512, y=288, start_frame=90, end_frame=109, z=2))
s8 = min(size_for_h(BEBAS, '8 MRD $', 362), size_for_w(BEBAS, '8 MRD $', 560))
texts.append(dict(text='8 MRD $', font=BEBAS, size=s8, color='#0A0000', anchor='rb', x=930, y=398, start_frame=468, end_frame=496, z=1))
overlays.append(dict(path='plates/s468_cut.png', x=512, y=288, start_frame=468, end_frame=496, z=2))
s300 = min(size_for_h(BEBAS, '25 M$', 200), size_for_w(BEBAS, '300 MRD $', 520))
texts.append(dict(text='300 MRD $', font=BEBAS, size=s300, color='#0A0000', anchor='lb', x=474, y=328, start_frame=805, end_frame=844, z=1))

# Kanal-Logo "@C ◉ K" (statt TAC ◉ TIX): Buchstaben 159 px hoch (gemessen y 197-355)
sl = size_for_h(BEBAS_L, 'TIX', 159)
texts.append(dict(text='@C', font=BEBAS_L, size=sl, color='#080000', anchor='rb', x=308, y=356, start_frame=110, end_frame=119, z=1))
texts.append(dict(text='K', font=BEBAS_L, size=sl, color='#080000', anchor='lb', x=712, y=356, start_frame=110, end_frame=119, z=1))

# Siegel (gemessene Mittelpunkte/Radien)
for a, b, cx, cy, d in [(110, 119, 511, 286, 333), (120, 129, 675, 269, 314), (726, 735, 511, 285, 369), (979, 993, 512, 289, 418)]:
    overlays.append(dict(path='plates/seal.png', w=d, x=cx, y=cy, start_frame=a, end_frame=b, z=2))

# Namens-Montage: alle 5 Frames ein Wort, Mitte x=512, Oberkante y=213, Hoehe 132
smont = size_for_h(BEBAS, 'BRUNEL', 131)
for k, w in enumerate(['LEHMAN', 'WIRECARD', 'FTX', 'SVB', 'CREDIT SUISSE', 'EVERGRANDE', 'SIGNA']):
    sz = smont
    ww = ink_w(BEBAS, sz, w)[0]
    if ww > 800: sz = round(sz * 800 / ww, 1)
    texts.append(dict(text=w, font=BEBAS, size=sz, color=C_TXT, anchor='mt', x=512, y=213, start_frame=944 + 5 * k, end_frame=948 + 5 * k, z=1))

# ---------------- Schlagzeilen-Kaesten (gemessen: #ED0D2D, Breite 342, Innenabstand 16/18, Titel Ubuntu Bold 18.5 px)
CARDS = {
    'card1': ('Chronik', 'September 2008', 'Finanzkrise: Banken geraten weltweit ins Wanken, die Börsen stürzen ab'),
    'card2': ('Chronik', '3. Oktober 2008', 'US-Kongress beschließt ein 700-Milliarden-Dollar-Rettungspaket für die Banken'),
    'card3': ('Chronik', '15. September 2008', 'Lehman Brothers beantragt Insolvenz – mit Schulden von 613 Milliarden Dollar'),
    'card4': ('Chronik', '25. Juni 2020', 'Wirecard meldet Insolvenz an: 1,9 Milliarden Euro sind nicht auffindbar'),
    'card5': ('Chronik', '11. November 2022', 'Kryptobörse FTX beantragt in den USA Insolvenz'),
    'card6': ('Chronik', '10. März 2023', 'US-Behörden schließen die Silicon Valley Bank nach einem Ansturm der Kunden'),
    'card7': ('Chronik', '19. März 2023', 'UBS übernimmt Credit Suisse für rund drei Milliarden Franken'),
    'card8': ('Chronik', '29. Januar 2024', 'Gericht in Hongkong ordnet die Liquidation von China Evergrande an'),
    'card9': ('Chronik', '29. November 2023', 'Signa Holding stellt in Wien einen Insolvenzantrag'),
}
ft = ImageFont.truetype(UB, 18.5); fh = ImageFont.truetype(ROB, 13)


def card_png(key):
    src, date, title = CARDS[key]
    wmax = 310
    words, lines, cur = title.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if ft.getlength(t) <= wmax: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur)
    width = 342 if max(ft.getlength(l) for l in lines) <= 310 else 374
    hgt = 103 if len(lines) == 2 else 124 if len(lines) == 3 else 82
    im = Image.new('RGBA', (width, hgt), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, width - 1, hgt - 1], fill=(237, 13, 45, 255))
    d.rectangle([0, 0, width - 1, hgt - 1], outline=(247, 44, 73, 255), width=1)
    d.line([(0, 0), (width - 1, 0)], fill=(210, 34, 59, 255))
    hdr = f'{src}  ·  {date}'
    hb = fh.getbbox(hdr)
    d.text((16 - hb[0], 18 - fh.getbbox('E')[1]), hdr, font=fh, fill=(123, 0, 0, 255))
    top = 46 - ft.getbbox('A')[1] - 1
    for i, l in enumerate(lines):
        d.text((16 - ft.getbbox(l)[0], top + i * 22), l, font=ft, fill=(32, 0, 0, 255))
    p = f'plates/{key}.png'; im.save(p)
    return p, width, hgt, len(lines)


card_info = {}
for r in raw:
    if not r['name'].startswith('card'): continue
    key = r['name']
    if key not in card_info: card_info[key] = card_png(key)
    p, w, h, n = card_info[key]
    tx, ty = r['boxes'][1][0], r['boxes'][1][1]
    x0, y0 = tx - 16, ty - 18  # gemessener Innenabstand
    if key == 'card2' and r['start'] == 130: y0 = ty - 18  # rote Variante
    overlays.append(dict(path=p, x=x0 + w / 2, y=y0 + h / 2, start_frame=r['start'], end_frame=r['end'], z=3))

tl = {"width": 1024, "height": 576, "fps": 24, "fps_fraction": "24/1", "frames": END + 1, "background": "#000000",
      "audio": "analysis/clicktrack.wav", "segments": segs, "texts": texts, "overlays": overlays}
json.dump(tl, open('timeline.json', 'w'), ensure_ascii=False, indent=1)
print('segments', len(segs), 'texts', len(texts), 'overlays', len(overlays), 'name size', sz, 's2008', s2008, 's8', s8, 's300', s300)
