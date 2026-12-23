"""Prognosewolke: viele mögliche Verläufe der nächsten 14 Tage statt einer einzigen Vorhersage.

Schwankung: gefilterte historische Simulation (EWMA-Volatilität, gezogene echte Kursausschläge).
Richtung: eine logistische Regression wurde getestet (`pruefe`) und war nicht besser als eine Münze.
Die gezeigte Wolke macht darum keine Aussage über hoch oder runter.
"""
import numpy as np
import pandas as pd

TAGE, PFADE, LAMBDA = 14, 1024, 0.94
ZIELE = (-0.2, -0.1, 0.1, 0.2)


def merkmale(close):
    x = np.log(close)
    s = (x.diff() ** 2).ewm(alpha=1 - LAMBDA, adjust=False, ignore_na=True).mean() ** 0.5
    f = pd.DataFrame({f"r{n}": x.diff(n) / (s * n ** 0.5) for n in (7, 28, 91)})
    f["schnitt"] = np.log(close.rolling(20).mean() / close.rolling(50).mean()) / s
    f["unruhe"] = np.log(s / s.rolling(180).mean())
    return f


def lerne(closes, stichtag):
    """Gewichte aus allen Fällen, deren Ausgang vor dem Stichtag schon bekannt war."""
    X, y = [], []
    for c in closes.values():
        f, ziel = merkmale(c), np.log(c.shift(-TAGE) / c)
        ok = f.notna().all(axis=1) & ziel.notna() & (f.index + pd.Timedelta(days=TAGE) < pd.Timestamp(stichtag))
        X.append(f[ok].to_numpy())
        y.append((ziel[ok] > 0).to_numpy(float))
    X, y = np.vstack(X), np.concatenate(y)
    m, s = X.mean(axis=0), X.std(axis=0)
    A = np.column_stack([np.ones(len(X)), (X - m) / s])
    b, strafe = np.zeros(A.shape[1]), np.diag([0.0] + [0.01 * len(X)] * X.shape[1])
    for _ in range(12):
        p = 1 / (1 + np.exp(-A @ b))
        b += np.linalg.solve(A.T @ (A * (p * (1 - p))[:, None]) + strafe, A.T @ (y - p) - strafe @ b)
    return m, s, b


def p_hoch(f, modell):
    m, s, b = modell
    return float(1 / (1 + np.exp(-(b[0] + (np.asarray(f, float) - m) / s @ b[1:]))))


def wolke(close, p, seed=0):
    """PFADE x TAGE Log-Renditen ab dem letzten Schluss. Anteil steigender Pfade = p."""
    r = np.log(close).diff().dropna()
    var = (r ** 2).ewm(alpha=1 - LAMBDA, adjust=False).mean()
    z = (r / var.shift() ** 0.5).iloc[30:].iloc[-730:].to_numpy()
    zug = np.random.default_rng(seed).choice(z - z.mean(), (PFADE, TAGE))
    v, summe, out = np.full(PFADE, var.iloc[-1]), np.zeros(PFADE), np.zeros((PFADE, TAGE))
    for t in range(TAGE):
        x = np.sqrt(v) * zug[:, t]
        v = LAMBDA * v + (1 - LAMBDA) * x ** 2
        summe = summe + x
        out[:, t] = summe
    return out - np.quantile(summe, 1 - p) * np.arange(1, TAGE + 1) / TAGE


def heute(daten):
    """Wolke für jeden Coin. Ohne Richtung (50 %), denn das Richtungsmodell fiel im Test durch."""
    return {c: wolke(d.close, 0.5, int(d.index[-1].strftime("%Y%m%d"))) for c, d in daten.items()}


def pruefe(daten, start="2020-01-01", rater=10000):
    """Alle 14 Tage eine Vorhersage, nur mit damals bekannten Daten. Dann nachsehen, was kam."""
    closes = {c: d.close for c, d in daten.items()}
    f = {c: merkmale(k) for c, k in closes.items()}
    tage = pd.date_range(start, max(k.index[-1] for k in closes.values()) - pd.Timedelta(days=TAGE), freq=f"{TAGE}D")
    modelle, zeilen, beruehrt = {}, [], {z: [] for z in ZIELE}
    for t in tage:
        m = modelle.get(t.year) or modelle.setdefault(t.year, lerne(closes, f"{t.year}-01-01"))
        for c, k in closes.items():
            p = p_hoch(f[c].loc[t], m)
            w = wolke(k.loc[:t], 0.5, int(t.strftime("%Y%m%d")))
            weg = np.log(k.loc[t:].iloc[1:TAGE + 1] / k.loc[t]).to_numpy()
            zeilen.append((t, c, p, weg[-1] > 0, (w[:, -1] < weg[-1]).mean()))
            for z in ZIELE:
                g, seite = np.log(1 + z), np.sign(z)
                beruehrt[z].append((((w * seite).max(axis=1) >= g * seite).mean(), (weg * seite).max() >= g * seite))
    e = pd.DataFrame(zeilen, columns=["tag", "coin", "p", "hoch", "rang"])
    richtig = (e.p > 0.5) == e.hoch
    sicher = (e.p - 0.5).abs() > 0.1
    # Die Coins bewegen sich gemeinsam. Darum wirft jeder Rater pro Termin nur eine Münze für alle.
    hoch = e.groupby("tag").hoch.sum().to_numpy()
    n = len(closes)
    muenze = np.random.default_rng(0).random((rater, len(hoch))) < 0.5
    treffer = np.where(muenze, hoch, n - hoch).sum(axis=1)
    return {"vorhersagen": len(e), "termine": len(hoch), "richtig": int(richtig.sum()),
            "immer_hoch": int(e.hoch.sum()), "geschlagen": int((treffer < richtig.sum()).sum()),
            "sicher": int(sicher.sum()), "sicher_richtig": int(richtig[sicher].sum()),
            "band50": float(e.rang.between(0.25, 0.75).mean()), "band80": float(e.rang.between(0.1, 0.9).mean()),
            "ziele": [[z, *map(float, np.mean(v, axis=0))] for z, v in beruehrt.items()],
            "brier": float(((e.p - e.hoch) ** 2).mean()), "rater": (treffer / len(e)).round(4).tolist()}
