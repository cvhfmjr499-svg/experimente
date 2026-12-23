"""Prüft die Wolke des Live-Charts. Gerechnet wird sie im Browser (app/index.html, `liveWolke`), hier steht dieselbe Regel.

Aufruf: python -m quantbot.prognose_live
"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from .daten import lade_fein

PFADE, FENSTER = 1024, 999
# Takt: (Kerzen voraus, Ziele, Beginn der Prüfung)
TAKTE = {"1m": (60, (0.002, 0.005), "2026-11-01"), "5m": (48, (0.005, 0.01), "2026-06-01"), "1h": (48, (0.02, 0.05), "2024-01-01")}
LAMBDAS = (0.94, 0.97, 0.99)
COINS = ("BTC", "ETH", "BNB", "XRP", "ADA", "LTC")


def wolke(close, schritte, lam, rng, pfade=PFADE):
    r = np.diff(np.log(close))
    var = np.empty(len(r))
    var[0] = np.mean(r[:30] ** 2)
    for i in range(1, len(r)):
        var[i] = lam * var[i - 1] + (1 - lam) * r[i] ** 2
    z = r[30:] / np.sqrt(np.maximum(var[29:-1], 1e-12))
    zug = rng.choice(z - z.mean(), (pfade, schritte))
    v, summe, out = np.full(pfade, var[-1]), np.zeros(pfade), np.zeros((pfade, schritte))
    for t in range(schritte):
        x = np.sqrt(v) * zug[:, t]
        v = lam * v + (1 - lam) * x ** 2
        summe = summe + x
        out[:, t] = summe
    return out - np.median(summe) * np.arange(1, schritte + 1) / schritte


def _pruefe(auftrag):
    takt, coin = auftrag
    h, ziele, ab = TAKTE[takt]
    c = lade_fein(coin, takt, ab).close.to_numpy()
    rng, zeilen = np.random.default_rng(0), []
    stellen = np.arange(FENSTER, len(c) - h, h)
    stellen = stellen[np.linspace(0, len(stellen) - 1, min(len(stellen), 500)).astype(int)]
    for n, i in enumerate(stellen):
        weg = np.log(c[i + 1:i + h + 1] / c[i])
        for lam in LAMBDAS:
            w = wolke(c[i - FENSTER:i + 1], h, lam, rng)
            z = [(n >= len(stellen) / 2, lam, (w[:, -1] < weg[-1]).mean())]
            for q in ziele:
                for s in (1, -1):
                    g = abs(np.log(1 + s * q))
                    z += [((w * s).max(axis=1) >= g).mean(), (weg * s).max() >= g]
            zeilen.append([*z[0], *z[1:]])
    return takt, zeilen


def main():
    auftraege = [(t, c) for t in TAKTE for c in COINS]
    alle = {t: [] for t in TAKTE}
    with ProcessPoolExecutor() as pool:
        for t, z in pool.map(_pruefe, auftraege):
            alle[t] += z
    for t, z in alle.items():
        z = np.array(z, float)
        for spaet in (0, 1):
            for lam in LAMBDAS:
                a = z[(z[:, 0] == spaet) & (z[:, 1] == lam)]
                rang, rest = a[:, 2], a[:, 3:]
                print(t, "spät" if spaet else "früh", lam, len(a), f"80%-Band {((rang > .1) & (rang < .9)).mean():.0%}",
                      " ".join(f"{s}{q:.1%}: {rest[:, 2 * j].mean():.0%}/{rest[:, 2 * j + 1].mean():.0%}"
                               for j, (q, s) in enumerate((q, s) for q in TAKTE[t][1] for s in "+-")),
                      f"Brier {np.mean((rest[:, ::2] - rest[:, 1::2]) ** 2):.4f}")


if __name__ == "__main__":
    main()
