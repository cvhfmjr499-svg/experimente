"""Beat map of DARK ENLIGHTENMENT (slowed), KASHMYR, from the user's recording (mono float32 22050 Hz raw as argument) -> takt.json, taktkarte.png"""
import json, sys, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
a = np.fromfile(sys.argv[1], "<f4"); SR, P, DROP = 22050, 60 / 140, 14.607
def db(t0, t1, lo=0, hi=11000):
    x = a[int(t0 * SR):int(t1 * SR)]; F = np.abs(np.fft.rfft(x)) ** 2; q = np.fft.rfftfreq(len(x), 1 / SR)
    return float(10 * np.log10(F[(q >= lo) & (q < hi)].sum() * 2 / len(x) ** 2 + 1e-10))
STRONG, HOLD = {1, 3, 6, 7, 14}, {4, 5, 16}      # position in the 16-beat round, measured over both rounds
beats = []
for k in range(-32, 37):
    t = DROP + k * P; r = k % 16 + 1
    kind = ("stille" if k == -1 else "intro") if k < 0 else "halten" if r in HOLD else "stark" if r in STRONG else "schnitt"
    if k == 0: kind = "drop"
    beats.append(dict(schlag=k, zeit=round(t, 3), ab_drop=round(k * P, 3), bild24=round(k * P * 24), runde=None if k < 0 else k // 16 + 1, position=k % 4 + 1 if k < 0 else r, art=kind,
                      pegel=round(db(t, min(t + P, len(a) / SR)), 1), bass=round(float(db(t, min(t + P, len(a) / SR), 20, 120)), 1)))
json.dump(dict(song="DARK ENLIGHTENMENT (slowed), KASHMYR", bpm=140, schlag_s=round(P, 5), drop_s=DROP, schleife_schlaege=16, schleife_s=round(16 * P, 3), beats=beats), open("takt.json", "w"), indent=1, ensure_ascii=False)
C = dict(intro="#6b1420", stille="#111111", drop="#ffffff", stark="#ff2a3c", schnitt="#a8182a", halten="#333333")
fig, axs = plt.subplots(5, 1, figsize=(12, 10.5), facecolor="#0c0c0e"); rows = [(-32, -16), (-16, 0), (0, 16), (16, 32), (32, 48)]
names = ["Intro, Takt 1 bis 4", "Intro, Takt 5 bis 8", "Drop, Runde 1", "Drop, Runde 2", "Drop, Runde 3 (Aufnahme endet)"]
for ax, (k0, k1), nm in zip(axs, rows, names):
    ax.set_facecolor("#0c0c0e"); ax.set_xlim(0, 16); ax.set_ylim(0, 1.42); ax.axis("off"); ax.text(0, 1.3, nm, color="w", fontsize=13, weight="bold", va="center")
    for b in beats:
        k = b["schlag"]
        if k0 <= k < k1:
            x, h = k - k0, np.clip((b["pegel"] + 32) / 30, .06, 1) * .78
            ax.add_patch(Rectangle((x + .05, .2), .9, h, color=C[b["art"]], ec="#777", lw=.8 if b["art"] in ("stille", "halten") else 0))
            ax.text(x + .5, .11, f"{b['zeit']:.2f}", color="#bbb", fontsize=9, ha="center", va="center")
            ax.text(x + .5, .3, str(x + 1), color="k" if b["art"] == "drop" else "w", fontsize=11, ha="center", va="center", weight="bold")
    for g in range(0, 17, 4): ax.plot([g, g], [.18, 1.1], color="#888", lw=1)
fig.text(.5, .955, "DARK ENLIGHTENMENT (slowed)   140 BPM   1 Schlag = 0,429 s   Drop bei 14,61 s", color="w", ha="center", fontsize=15, weight="bold")
for i, (n, l) in enumerate((("drop", "Drop"), ("stark", "starker Schlag"), ("schnitt", "normaler Schlag"), ("halten", "Bass weg oder leiser"), ("intro", "ruhiges Intro"), ("stille", "Stille"))):
    fig.patches.append(Rectangle((.09 + i * .145, .02), .014, .016, transform=fig.transFigure, color=C[n], ec="#777", lw=.8)); fig.text(.109 + i * .145, .028, l, color="w", fontsize=10, va="center")
plt.subplots_adjust(left=.03, right=.97, top=.93, bottom=.05, hspace=.08); fig.savefig("taktkarte.png", dpi=150, facecolor=fig.get_facecolor())
