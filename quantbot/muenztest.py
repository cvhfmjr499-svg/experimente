"""Münztest: Verdient die Trendregel auch, wenn es gar keine Trends gibt?

Alle Handelstage werden gemischt (für jeden Coin gleich). Start- und Endkurs, Gewinn beim Halten und
Tagesschwankungen bleiben, nur die Reihenfolge ist Zufall. Was danach übrig bleibt, ist kein Können.
"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from .analyse import START, kennzahlen, kurve
from .engine import backtest


def mische(daten, seed):
    start = max(d.index[0] for d in daten.values())
    n = min(len(d.loc[start:]) for d in daten.values()) - 1
    reihe = np.random.default_rng(seed).permutation(n)
    out = {}
    for c, d in daten.items():
        d = d.loc[start:]
        vor = d.close.shift().iloc[1:].to_numpy()[:, None]
        rel = (d[["open", "high", "low", "close"]].iloc[1:].to_numpy() / vor)[reihe]
        ende = d.close.iloc[0] * np.cumprod(rel[:, 3])
        basis = np.r_[d.close.iloc[0], ende[:-1]][:, None]
        out[c] = pd.DataFrame(rel * basis, d.index[1:], ["open", "high", "low", "close"])
    return out


def _lauf(x):
    daten, cfg, seed = x
    return kennzahlen(kurve(backtest(mische(daten, seed), cfg, START)).wert)["sharpe"]


def muenztest(daten, cfg, laeufe=400):
    cfg = {**cfg, "not_aus_drawdown": 1.0}
    with ProcessPoolExecutor() as pool:
        zufall = list(pool.map(_lauf, [(daten, cfg, s) for s in range(laeufe)], chunksize=10))
    echt = kennzahlen(kurve(backtest(daten, cfg, START)).wert)["sharpe"]
    return {"echt": float(echt), "zufall": [round(float(x), 3) for x in zufall], "geschlagen": sum(bool(x < echt) for x in zufall)}
