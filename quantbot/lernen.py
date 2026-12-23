"""Bekannte Lernverfahren im Vergleich: Steht der Kurs in 14 Tagen höher?

Jedes Jahr nur mit der Vergangenheit gelernt, Einstellungen vorher festgelegt und nicht nachgebessert.
Nur zur Ansicht (python -m quantbot extra), der Bot handelt nicht danach.
"""
import numpy as np
import pandas as pd

from .prognose import TAGE, merkmale


def kalman(close, verhaeltnis=0.01):
    """Kalman-Filter mit Niveau und Steigung. Gibt die geschätzte Steigung je Tag, nur aus der Vergangenheit."""
    y = np.log(close.to_numpy())
    F, H = np.array([[1.0, 1.0], [0.0, 1.0]]), np.array([1.0, 0.0])
    Q, x, P, out = np.diag([1.0, verhaeltnis]), np.array([y[0], 0.0]), np.eye(2) * 10, np.zeros(len(y))
    for i, wert in enumerate(y):
        x, P = F @ x, F @ P @ F.T + Q
        K = P @ H / (H @ P @ H + 1.0)
        x, P = x + K * (wert - H @ x), P - np.outer(K, H @ P)
        out[i] = x[1]
    return pd.Series(out, close.index)


def verfahren():
    from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return {
        "Lasso": make_pipeline(StandardScaler(), LogisticRegression(solver="liblinear", l1_ratio=1, C=0.01)),
        "Random Forest": RandomForestClassifier(300, max_depth=5, min_samples_leaf=50, random_state=0, n_jobs=-1),
        "Gradient Boosting": HistGradientBoostingClassifier(max_iter=100, learning_rate=0.05, max_depth=3, random_state=0),
        "K-Means": None}


def _kmeans(X, y, neu):
    """Ähnliche Marktlagen in 8 Gruppen teilen und ansehen, was in der Gruppe danach meistens kam."""
    from sklearn.cluster import KMeans
    m, s = X.mean(axis=0), X.std(axis=0)
    k = KMeans(8, n_init=5, random_state=0).fit((X - m) / s)
    anteil = np.array([y[k.labels_ == g].mean() for g in range(8)])
    return anteil[k.predict((neu - m) / s)]


def vergleich(daten, start="2020-01-01", rater=10000):
    teile = []
    for c, d in daten.items():
        f = merkmale(d.close)
        f["kalman"], f["coin"] = kalman(d.close), c
        f["ziel"] = np.log(d.close.shift(-TAGE) / d.close)
        teile.append(f)
    alle = pd.concat(teile).dropna()
    spalten = [s for s in alle.columns if s not in ("kalman", "coin", "ziel")]
    ende = alle.index.max()
    termine = pd.date_range(start, ende, freq=f"{TAGE}D")
    test = alle[alle.index.isin(termine)].copy()
    test["hoch"] = test.ziel > 0
    modelle = verfahren()
    tipps = {n: np.zeros(len(test), bool) for n in modelle}
    for jahr in sorted(set(test.index.year)):
        lern = alle[alle.index + pd.Timedelta(days=TAGE) < pd.Timestamp(f"{jahr}-01-01")]
        X, y = lern[spalten].to_numpy(), (lern.ziel > 0).to_numpy()
        maske = test.index.year == jahr
        neu = test.loc[maske, spalten].to_numpy()
        for n, m in modelle.items():
            tipps[n][maske] = (_kmeans(X, y, neu) if m is None else m.fit(X, y).predict_proba(neu)[:, 1]) > 0.5
    tipps["Kalman-Filter"] = (test.kalman > 0).to_numpy()
    tipps["Immer „höher“"] = np.ones(len(test), bool)
    g = test.groupby(level=0).hoch
    hoch, n = g.sum().to_numpy(), g.size().to_numpy()
    muenze = np.random.default_rng(0).random((rater, len(hoch))) < 0.5
    treffer = np.where(muenze, hoch, n - hoch).sum(axis=1)
    out = []
    for name, t in tipps.items():
        ok = int((t == test.hoch.to_numpy()).sum())
        out.append([name, ok / len(test), float((treffer < ok).mean())])
    return {"vorhersagen": len(test), "liste": out}
