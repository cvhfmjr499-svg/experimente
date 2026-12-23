"""Quant-Labor: sieben Verfahren aus der Forschung, je eine vorab festgelegte Einstellung.

Jede Funktion liefert Zielgewichte je Tag und Coin, berechnet nur aus Kursen bis zu diesem
Tagesschluss. NaN-Zeile = nichts handeln. `simuliere` handelt zur nächsten Eröffnung.
"""
import itertools
import math
from statistics import NormalDist

import numpy as np
import pandas as pd

JAHR = 365
LEIHE = 0.10  # Kosten pro Jahr für Leerverkäufe


def preise(daten, spalte="close"):
    return pd.DataFrame({c: d[spalte] for c, d in daten.items()}).ffill()


def _nur(w, tage):
    """Nur an diesen Tagen handeln, sonst NaN."""
    w = w.fillna(0).astype(float)
    w.loc[~np.asarray(tage)] = np.nan
    return w


def _woechentlich(w):
    """Nur montags umschichten, spart Gebühren."""
    return _nur(w, w.index.dayofweek == 0)


def _vola(p, tage=30):
    return p.pct_change(fill_method=None).rolling(tage).std() * JAHR ** 0.5


def zeitreihen_momentum(p):
    """Anteil positiver Renditen über 1, 3, 6 Monate, durch Volatilität geteilt (Ziel 40 % im Jahr)."""
    sig = sum((p.pct_change(n, fill_method=None) > 0).where(p.shift(n).notna()).astype(float) for n in (28, 91, 182)) / 3
    w = (sig * 0.40 / _vola(p)).clip(upper=1) / p.shape[1]
    return _woechentlich(w)


def querschnitt_momentum(p):
    """Jede Woche die zwei stärksten Coins der letzten 28 Tage."""
    rang = p.pct_change(28, fill_method=None).rank(axis=1, ascending=False)
    return _woechentlich((rang <= 2) * 0.5)


def rueckkehr_zum_mittel(p):
    """Kaufen, wenn der Kurs 2 Standardabweichungen unter dem 20-Tage-Mittel liegt, bis zurück zum Mittel."""
    x = np.log(p)
    z = ((x - x.rolling(20).mean()) / x.rolling(20).std()).to_numpy()
    an, out = np.zeros(z.shape[1], bool), np.zeros(z.shape)
    for t, zeile in enumerate(z):
        an = np.where(np.isnan(zeile), False, (an & (zeile < 0)) | (zeile < -2))
        out[t] = an / z.shape[1]
    return pd.DataFrame(out, p.index, p.columns)


def risikoparitaet(p):
    """Immer investiert, aber schwankungsarme Coins bekommen mehr Geld."""
    inv = 1 / _vola(p, 60)
    return _woechentlich(inv.div(inv.sum(axis=1), axis=0))


def halbes_kelly(p):
    """Anteil = 0,5 * Mittelwert / Varianz des Korbs (letzte 365 Tage), zwischen 0 und 100 %."""
    r = p.pct_change(fill_method=None)
    korb = r.mean(axis=1)
    f = (0.5 * korb.rolling(JAHR).mean() / korb.rolling(JAHR).var()).clip(0, 1)
    da = r.notna().astype(float)
    return _woechentlich(da.div(da.sum(axis=1), axis=0).mul(f, axis=0))


def paare(p, fenster=180):
    """Kointegration: laufen zwei Coins langfristig zusammen (Engle-Granger, 5 %), wird auf das
    Schließen der Lücke gewettet: rein bei |z| > 2, raus bei Nulldurchgang, |z| > 4 oder 30 Tagen."""
    x, namen = np.log(p.to_numpy()), list(p.columns)
    out = np.zeros(x.shape)
    for i, j in itertools.combinations(range(len(namen)), 2):
        pos = None
        for t in range(fenster - 1, len(x)):
            if pos is None:
                y, v = x[t - fenster + 1:t + 1, i], x[t - fenster + 1:t + 1, j]
                if np.isnan(y[0]) or np.isnan(v[0]):
                    continue
                b = np.cov(y, v)[0, 1] / v.var(ddof=1)
                e = y - b * v
                m, s = e.mean(), e.std(ddof=1)
                z = (e[-1] - m) / s
                if not (2 < abs(z) < 4 and b > 0):
                    continue
                # Dickey-Fuller auf den Abstand: de = k*e + c*de(-1); kritischer Wert -3,37
                e, de = e - m, np.diff(e)
                X, Y = np.column_stack([e[1:-1], de[:-1]]), de[1:]
                inv = np.linalg.inv(X.T @ X)
                k = inv @ X.T @ Y
                res = Y - X @ k
                if k[0] / math.sqrt(res @ res / (len(Y) - 2) * inv[0, 0]) > -3.37:
                    continue
                seite = -np.sign(z)
                pos = (b, m, s, seite, t, seite / (1 + b), -seite * b / (1 + b))
            else:
                b, m, s, seite, start, *_ = pos
                z = (x[t, i] - b * x[t, j] - m) / s
                if z * seite >= 0 or abs(z) > 4 or t - start >= 30:
                    pos = None
            if pos:
                out[t, i] += pos[5] / 3
                out[t, j] += pos[6] / 3
    brutto = np.abs(out).sum(axis=1, keepdims=True)
    return pd.DataFrame(out / np.maximum(brutto, 1), p.index, p.columns)


def _hmm_filter(r, par):
    """Vorwärtsfilter: Wahrscheinlichkeit je Zustand, nur mit Daten bis zum jeweiligen Tag."""
    mu, sd, A, pi = par
    dichte = np.exp(-0.5 * ((r[:, None] - mu) / sd) ** 2) / sd + 1e-300
    a, c = np.zeros((len(r), 2)), np.zeros(len(r))
    v = pi
    for t in range(len(r)):
        a[t] = v * dichte[t]
        c[t] = a[t].sum()
        a[t] /= c[t]
        v = a[t] @ A
    return a, c, dichte


def _hmm_schaetzen(r, runden=40):
    """Baum-Welch für zwei normalverteilte Zustände."""
    s = r.std()
    mu, sd = np.array([r.mean(), r.mean()]), np.array([0.6 * s, 1.6 * s])
    A, pi = np.array([[0.95, 0.05], [0.05, 0.95]]), np.array([0.5, 0.5])
    for _ in range(runden):
        a, c, d = _hmm_filter(r, (mu, sd, A, pi))
        b = np.ones((len(r), 2))
        for t in range(len(r) - 2, -1, -1):
            b[t] = A @ (d[t + 1] * b[t + 1]) / c[t + 1]
        g = a * b
        g /= g.sum(axis=1, keepdims=True)
        xi = A * (a[:-1].T @ (d[1:] * b[1:] / c[1:, None]))
        A, pi = xi / xi.sum(axis=1, keepdims=True), g[0]
        mu = (g * r[:, None]).sum(axis=0) / g.sum(axis=0)
        sd = np.sqrt((g * (r[:, None] - mu) ** 2).sum(axis=0) / g.sum(axis=0)) + 1e-5
    return mu, sd, A, pi


def markov_regime(p):
    """Verstecktes Markov-Modell auf Bitcoin, jedes Jahr nur mit der Vergangenheit neu geschätzt.
    Investiert, solange der Zustand mit dem höheren Mittelwert wahrscheinlicher ist."""
    leit = "BTC" if "BTC" in p else p.columns[0]
    r = np.log(p[leit]).diff()
    an = pd.Series(0.0, p.index)
    for jahr in sorted(set(p.index.year)):
        alt = r[r.index.year < jahr].dropna()
        if len(alt) < 300:
            continue
        par = _hmm_schaetzen(alt.to_numpy())
        bis = r[r.index.year <= jahr].dropna()
        a = pd.DataFrame(_hmm_filter(bis.to_numpy(), par)[0], bis.index)
        an[an.index.year == jahr] = (a[int(par[0].argmax())] > 0.5).astype(float)
    da = p.notna().astype(float)
    w = da.div(da.sum(axis=1), axis=0).mul(an, axis=0)
    return _nur(w, (an != an.shift()) | (w.index.dayofweek == 0))


STRATEGIEN = {
    "zeitreihe": ("Trendstärke mit Risikosteuerung", zeitreihen_momentum),
    "querschnitt": ("Die zwei stärksten Coins", querschnitt_momentum),
    "mittel": ("Rückkehr zum Mittelwert", rueckkehr_zum_mittel),
    "paare": ("Paarhandel (Kointegration)", paare),
    "paritaet": ("Risikoparität", risikoparitaet),
    "kelly": ("Halbes Kelly-Kriterium", halbes_kelly),
    "markov": ("Markov-Marktphasen", markov_regime),
}


def simuliere(daten, ziel, kosten, start):
    """Kontoverlauf (Start = 1) und tatsächliche Gewichte. Auftrag vom Schluss wird zur nächsten Eröffnung ausgeführt."""
    o, c = preise(daten, "open"), preise(daten)
    auf, zu, z = o.to_numpy(), c.to_numpy(), ziel.reindex(c.index).to_numpy()
    n0 = int(c.index.searchsorted(pd.Timestamp(start)))
    wert, menge = 1.0, np.zeros(auf.shape[1])  # menge = Dollar je Coin, negativ = leerverkauft
    werte, gew = [], []
    letztes = next((z[t] for t in range(n0 - 1, -1, -1) if not np.isnan(z[t]).all()), None) if n0 else None
    for t in range(n0, len(auf)):
        if t > n0:
            neu = menge * np.nan_to_num(auf[t] / zu[t - 1], nan=1.0)
            wert += (neu - menge).sum()
            menge = neu
        auftrag = letztes if t == n0 else (z[t - 1] if not np.isnan(z[t - 1]).all() else None)
        if auftrag is not None:
            soll = np.nan_to_num(auftrag) * wert
            wert -= kosten * np.abs(soll - menge).sum()
            menge = soll
        neu = menge * np.nan_to_num(zu[t] / auf[t], nan=1.0)
        wert += (neu - menge).sum() + LEIHE / JAHR * np.minimum(menge, 0).sum()
        menge = neu
        werte.append(wert)
        gew.append(menge / wert)
    return pd.Series(werte, c.index[n0:]), pd.DataFrame(gew, c.index[n0:], c.columns)


def deflated_sharpe(r, alle_sharpes):
    """Wahrscheinlichkeit, dass die Sharpe-Ratio echt über dem liegt, was der Beste von N
    Zufallsversuchen erreicht hätte (Bailey & Lopez de Prado 2014)."""
    n, N = len(r), NormalDist()
    k = len(alle_sharpes)
    sr = r.mean() / r.std()
    g = 0.5772156649
    grenze = np.std(alle_sharpes, ddof=1) * ((1 - g) * N.inv_cdf(1 - 1 / k) + g * N.inv_cdf(1 - 1 / (k * math.e)))
    x = (r - r.mean()) / r.std()
    schiefe, woelb = (x ** 3).mean(), (x ** 4).mean()
    return N.cdf((sr - grenze) * math.sqrt(n - 1) / math.sqrt(1 - schiefe * sr + (woelb - 1) / 4 * sr ** 2))


def besser_als(r, basis, ziehungen=2000, block=30):
    """Block-Bootstrap: In wie viel Prozent neu gemischter Verläufe ist die Sharpe-Ratio höher als beim Halten?"""
    a = np.column_stack([r, basis])
    rng, n = np.random.default_rng(0), len(a)
    treffer = 0
    for _ in range(ziehungen):
        idx = (rng.integers(0, n, n // block + 1)[:, None] + np.arange(block)).ravel()[:n] % n
        s = a[idx]
        q = s.mean(axis=0) / s.std(axis=0)
        treffer += q[0] > q[1]
    return treffer / ziehungen
