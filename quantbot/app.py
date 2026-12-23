"""Schreibt die Daten für die App-Ansicht (Ordner app/)."""
import base64
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import analyse, falle, gebirge, lernen, prognose
from .daten import lade_fein
from .engine import backtest, indikatoren
from .muenztest import muenztest
from .strategien import STRATEGIEN, besser_als, deflated_sharpe, preise, simuliere

ZIEL = Path("app/daten")
LIVE_START = "2026-12-23"  # ab hier ist alles neu: Regeln vorher festgelegt, Kurse noch unbekannt


def _json(name, inhalt):
    ZIEL.mkdir(parents=True, exist_ok=True)
    (ZIEL / name).write_text(json.dumps(inhalt, ensure_ascii=False, separators=(",", ":"), allow_nan=False))


def schreibe_markt(daten, cfg, konto):
    """Täglich: Kurse, Signale, Spielgeld-Konto und Live-Vergleich der Verfahren."""
    coins = []
    ZIEL.mkdir(parents=True, exist_ok=True)
    for c, df in daten.items():
        k = indikatoren(df, cfg).iloc[-1]
        coins.append({"coin": c, "datum": f"{df.index[-1]:%Y-%m-%d}", "kurs": k.close, "vortag": df.close.iloc[-2],
                      "schnell": k.schnell, "langsam": k.langsam, "atr": k.atr,
                      "verlauf": df.close.iloc[-60:].tolist()})
        df.loc["2018-10-01":].to_csv(ZIEL / f"{c}.csv", float_format="%.6g", date_format="%Y-%m-%d")
    # Log-Renditen * 10000 als Int16, sonst wäre die Datei zehnmal so groß
    _json("wolke.json", {"tage": prognose.TAGE, "pfade": prognose.PFADE, "coins": {
        c: base64.b64encode(np.clip(w * 1e4, -32000, 32000).round().astype("<i2").tobytes()).decode()
        for c, w in prognose.heute(daten).items()}})
    p, kosten, live = preise(daten), cfg["gebuehr"] + cfg["slippage"], {}
    for name, (_, f) in STRATEGIEN.items():
        ziel = f(p)
        w, _ = simuliere(daten, ziel, kosten, LIVE_START)
        g = ziel.dropna(how="all").iloc[-1]
        live[name] = {"rendite": float(w.iloc[-1] - 1) if len(w) else None,
                      "ziel": {c: round(float(x), 4) for c, x in g.items() if abs(x) > 0.001}}
    ab = [v for v in konto["verlauf"] if v[0] < LIVE_START]
    live["trend"] = {"rendite": konto["wert"] / (ab[-1][1] if ab else cfg["startkapital"]) - 1
                     if konto["letzter_tag"] >= LIVE_START else None,
                     "ziel": {c: q["menge"] * q["kurs"] / konto["wert"] for c, q in konto["positionen"].items()}}
    c = preise(daten).loc[LIVE_START:]
    halten = float((c.iloc[-1] / preise(daten, "open").loc[LIVE_START:].iloc[0]).mean() - 1) if len(c) else None
    _json("markt.json", {"cfg": cfg, "coins": coins, "konto": konto, "live": live, "live_halten": halten,
                         "live_start": LIVE_START})


def schreibe_test(daten, cfg):
    """Nur nach einem neuen Backtest."""
    ohne = backtest(daten, {**cfg, "not_aus_drawdown": 1.0}, analyse.START)
    trend = analyse.kurve(ohne)
    mit = analyse.kurve(backtest(daten, cfg, analyse.START)).wert
    halten = analyse.korb(daten, analyse.START)
    p, kosten = preise(daten), cfg["gebuehr"] + cfg["slippage"]
    laeufe = {"trend": (trend.wert / cfg["startkapital"], trend.quote.mean())}
    teuer = {}
    for name, (_, f) in STRATEGIEN.items():
        ziel = f(p)
        w, g = simuliere(daten, ziel, kosten, analyse.START)
        laeufe[name] = (w, g.abs().sum(axis=1).mean())
        teuer[name] = float(simuliere(daten, ziel, 3 * kosten, analyse.START)[0].iloc[-1])
    teuer["trend"] = backtest(daten, {**cfg, "not_aus_drawdown": 1.0, "gebuehr": 3 * cfg["gebuehr"],
                                      "slippage": 3 * cfg["slippage"]}, analyse.START)["wert"] / cfg["startkapital"]
    gitter = analyse.walk_forward(daten, {**cfg, "not_aus_drawdown": 1.0})[2]
    r = {n: w.pct_change().dropna() for n, (w, _) in laeufe.items()}
    rh = halten.pct_change().dropna()
    versuche = [x.mean() / x.std() for x in r.values()] + (gitter.mean() / gitter.std()).tolist()

    def reihe(w):
        w = w * cfg["startkapital"]
        j = w.groupby(w.index.year).last()
        return {"ende": w.iloc[-1], **{k: float(v) for k, v in analyse.kennzahlen(w).items()},
                "kurve": [[f"{d:%Y-%m-%d}", round(x, 1)] for d, x in w.iloc[::-7][::-1].items()],
                "jahre": {str(a): float(b / v - 1) for a, b, v in zip(j.index, j, [w.iloc[0], *j.iloc[:-1]])}}

    gewinne = sorted((t["gewinn"] for t in ohne["trades"]), reverse=True)
    _json("test.json", {
        "strategien": {n: {**reihe(w), "investiert": float(q), "teuer": teuer[n] * cfg["startkapital"],
                           "dsr": deflated_sharpe(r[n].to_numpy(), versuche),
                           "besser": besser_als(r[n].to_numpy(), rh.to_numpy())} for n, (w, q) in laeufe.items()},
        "halten": reihe(halten), "mit": reihe(mit / cfg["startkapital"]), "trades": ohne["trades"],
        "versuche": len(versuche), "top5": sum(gewinne[:5]) / sum(gewinne)})


def schreibe_labor(daten, cfg):
    """Nur nach einem neuen Backtest."""
    _json("labor.json", {"richtung": prognose.pruefe(daten), "muenze": muenztest(daten, cfg)})


def schreibe_extra(daten, cfg):
    """Nur auf Wunsch (python -m quantbot extra): Uhrzeiten, Verdopplungs-Bot und Einstellungs-Gebirge."""
    stunden = lade_fein("BTC", "1h", analyse.START)
    ab = stunden.index[-1].normalize() - pd.Timedelta(days=62)
    r = analyse._lauf((daten, {**cfg, "not_aus_drawdown": 1.0}))
    _json("extra.json", {"uhr": falle.uhr(lade_fein("BTC", "5m", f"{ab:%Y-%m-%d}")), "falle": falle.verdoppler(stunden),
                         "gebirge": gebirge.gebirge(daten, cfg), "lernen": lernen.vergleich(daten),
                         "jahr": falle.jahre(r), "challenge": falle.challenge(r)})
