import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from quantbot.__main__ import paper
from quantbot.engine import backtest, neues_konto, tag

CFG = json.loads((Path(__file__).parent.parent / "config.json").read_text())


def markt(seed, n=700):
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0.0005, 0.04, n)))
    open_ = np.r_[100, close[:-1]] * np.exp(rng.normal(0, 0.005, n))
    hoch = np.maximum(open_, close) * 1.02
    tief = np.minimum(open_, close) * 0.98
    return pd.DataFrame({"open": open_, "high": hoch, "low": tief, "close": close, "volume": 1.0},
                        index=pd.date_range("2020-01-01", periods=n))


@pytest.fixture
def daten():
    return {"A": markt(1), "B": markt(2), "C": markt(3)}


def test_kein_blick_in_die_zukunft(daten):
    """Andere Kurse ab Tag 400 dürfen am Ergebnis davor nichts ändern."""
    kaputt = {c: d.copy() for c, d in daten.items()}
    for d in kaputt.values():
        d.iloc[400:] *= 7
    a, b = backtest(daten, CFG), backtest(kaputt, CFG)
    assert a["verlauf"][:400] == b["verlauf"][:400]
    assert a["verlauf"][400:] != b["verlauf"][400:]


def test_buchhaltung_geht_auf(daten):
    k = backtest(daten, CFG)
    offen = sum(p["menge"] * p["kurs"] - p["kosten"] for p in k["positionen"].values())
    assert len(k["trades"]) > 5
    assert k["wert"] == pytest.approx(CFG["startkapital"] + sum(t["gewinn"] for t in k["trades"]) + offen)
    assert k["cash"] >= 0


class K:
    def __init__(s, o, h, l, c, schnell=2, langsam=1, atr=2):
        s.open, s.high, s.low, s.close, s.schnell, s.langsam, s.atr = o, h, l, c, schnell, langsam, atr


def gekauft(**extra):
    cfg = {**CFG, "gebuehr": 0, "slippage": 0, **extra}
    k = neues_konto(cfg)
    tag(k, cfg, "2020-01-01", {"A": K(100, 100, 100, 100)})
    assert not k["positionen"]  # erst am nächsten Tag
    tag(k, cfg, "2020-01-02", {"A": K(100, 101, 99, 100)})
    return k, cfg


def test_stop_kostet_ein_prozent_und_sperrt():
    k, cfg = gekauft()
    assert k["positionen"]["A"]["stop"] == 94
    tag(k, cfg, "2020-01-03", {"A": K(98, 99, 90, 91)})
    assert k["wert"] == pytest.approx(9900)
    assert not k["auftraege"]  # Trend noch da, aber gesperrt
    tag(k, cfg, "2020-01-04", {"A": K(91, 92, 90, 91, schnell=1, langsam=2)})
    tag(k, cfg, "2020-01-05", {"A": K(91, 92, 90, 91)})
    assert k["auftraege"]["A"]["typ"] == "kauf"


def test_kurssprung_unter_stop_wird_zum_schlechteren_preis_verkauft():
    k, cfg = gekauft()
    tag(k, cfg, "2020-01-03", {"A": K(80, 85, 79, 82)})
    assert k["trades"][0]["rendite"] == pytest.approx(-0.20)


def test_not_aus():
    k, cfg = gekauft(not_aus_drawdown=0.005)
    tag(k, cfg, "2020-01-03", {"A": K(96, 97, 95, 96)})
    assert k["gestoppt"] and k["auftraege"]["A"]["typ"] == "verkauf"
    for i in range(4, 8):
        tag(k, cfg, f"2020-01-0{i}", {"A": K(96, 97, 95, 96)})
    assert not k["positionen"] and not k["auftraege"]


def test_paper_ist_gleich_backtest_und_wiederholbar(daten, tmp_path):
    datei = tmp_path / "konto.json"
    for n in (300, 301, 301, 450, 700):  # mit Neustarts, doppeltem Lauf und Pause
        k = paper(CFG, {c: d.iloc[:n] for c, d in daten.items()}, datei)
    ref = backtest(daten, CFG, start=daten["A"].index[299])
    assert k["verlauf"] == [list(x) for x in ref["verlauf"]]
    assert k["trades"] == ref["trades"]
    with pytest.raises(SystemExit):
        paper({**CFG, "ma_schnell": 5}, daten, datei)
