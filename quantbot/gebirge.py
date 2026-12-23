"""Viele Einstellungen ausprobieren und prüfen, ob die beste nur Glück hatte.

Nur zur Kontrolle: Der Bot übernimmt hieraus keine Einstellung.
PBO nach Bailey, Borwein, López de Prado und Zhu, "The Probability of Backtest Overfitting".
"""
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations

import numpy as np

from .analyse import _lauf

KURZ, LANG, STOPS, SCHNITT = range(4, 47, 2), range(50, 101, 2), (2.0, 3.0, 4.0), "2023-01-01"


def sharpe(r):
    s = r.std(axis=0)
    return np.where(s > 0, r.mean(axis=0) / np.where(s > 0, s, 1), 0) * 365 ** 0.5


def pbo(r, bloecke=16):
    """r: Tage x Varianten. Beste Variante auf der Hälfte der Blöcke wählen, Platz auf der anderen Hälfte ansehen.
    Ergebnis: Rang (0 = letzter, 1 = erster) für jede Aufteilung."""
    teile = np.array_split(r, bloecke)
    n = np.array([len(t) for t in teile], float)
    s, q = np.array([t.sum(axis=0) for t in teile]), np.array([(t ** 2).sum(axis=0) for t in teile])
    wahl = np.array([np.isin(range(bloecke), c) for c in combinations(range(bloecke), bloecke // 2)], float)

    def guete(w):
        m, v = w @ s / (w @ n)[:, None], w @ q / (w @ n)[:, None]
        return m / np.sqrt(np.maximum(v - m ** 2, 1e-18))

    beste = guete(wahl).argmax(axis=1)
    aus = guete(1 - wahl)
    wert = aus[np.arange(len(wahl)), beste][:, None]
    return ((aus < wert).sum(axis=1) + 0.5 * ((aus == wert).sum(axis=1) - 1)) / (r.shape[1] - 1)


def gebirge(daten, cfg):
    cfg = {**cfg, "not_aus_drawdown": 1.0}
    alle = [(k, l, s) for s in STOPS for k in KURZ for l in LANG]
    with ProcessPoolExecutor() as pool:
        laeufe = list(pool.map(_lauf, [(daten, {**cfg, "ma_schnell": k, "ma_langsam": l, "stop_atr": s}) for k, l, s in alle],
                               chunksize=20))
    r = np.column_stack([x.to_numpy() for x in laeufe])
    frueh = np.asarray(laeufe[0].index < SCHNITT)
    a, b = sharpe(r[frueh]), sharpe(r[~frueh])
    rang = pbo(r)
    sieger = int(a.argmax())
    meine = alle.index((cfg["ma_schnell"], cfg["ma_langsam"], cfg["stop_atr"]))
    ebene = [i for i, x in enumerate(alle) if x[2] == alle[sieger][2]]

    def platz(w, i):
        return int((w > w[i]).sum()) + 1

    return {"anzahl": len(alle), "schnitt": SCHNITT, "kurz": list(KURZ), "lang": list(LANG),
            "vorher": a[ebene].round(3).tolist(), "nachher": b[ebene].round(3).tolist(),
            "sieger": list(alle[sieger]), "sieger_vorher": float(a[sieger]), "sieger_nachher": float(b[sieger]),
            "sieger_platz": platz(b, sieger), "bot_platz_vorher": platz(a, meine), "bot_platz_nachher": platz(b, meine),
            "median_nachher": float(np.median(b)), "positiv_nachher": float((b > 0).mean()),
            "pbo": float((rang < 0.5).mean()), "aufteilungen": len(rang)}
