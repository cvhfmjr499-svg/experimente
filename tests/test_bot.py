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


@pytest.mark.parametrize("name", ["zeitreihe", "querschnitt", "mittel", "paare", "paritaet", "kelly", "markov"])
def test_strategie_kennt_die_zukunft_nicht(daten, name):
    from quantbot.strategien import STRATEGIEN, preise, simuliere
    f = STRATEGIEN[name][1]
    p = preise(daten)
    q = p.copy()
    q.iloc[500:] *= np.linspace(2, 5, 200)[:, None] * [1, 2, 3]
    a, b = f(p), f(q)
    pd.testing.assert_frame_equal(a.iloc[:500], b.iloc[:500])
    assert a.abs().sum(axis=1).max() <= 1 + 1e-9  # kein Kredit
    w, _ = simuliere(daten, a, 0.002, p.index[200])
    assert (w > 0).all() and len(w) == 500


def test_simulation_rechnet_richtig():
    from quantbot.strategien import simuliere
    tage = pd.date_range("2024-01-01", periods=3)
    d = {"A": pd.DataFrame({"open": [100., 100, 120], "close": [100., 110, 132]}, index=tage)}
    ziel = pd.DataFrame({"A": [1.0, np.nan, np.nan]}, index=tage)
    w, g = simuliere(d, ziel, 0.01, tage[0])
    assert w.tolist() == pytest.approx([1, 1.0 - 0.01 + 0.1, 1.0 - 0.01 + 0.32])


def test_prognose_kennt_die_zukunft_nicht(daten):
    from quantbot.prognose import heute
    kurz = {c: d.iloc[:600] for c, d in daten.items()}
    anders = {c: d.copy() for c, d in daten.items()}
    for d in anders.values():
        d.iloc[600:] *= 3
    a, b = heute(kurz), heute({c: d.iloc[:600] for c, d in anders.items()})
    for c in a:
        assert np.array_equal(a[c], b[c]) and a[c].shape == (1024, 14)
        assert (a[c][:, -1] > 0).mean() == pytest.approx(0.5, abs=0.002)


def test_lernen_benutzt_nur_bekannte_ausgaenge(daten):
    from quantbot.prognose import lerne
    a = {c: d.close for c, d in daten.items()}
    b = {c: k.where(k.index < "2021-06-01", k * 5) for c, k in a.items()}
    for x, y in zip(lerne(a, "2021-06-01"), lerne(b, "2021-06-01")):
        assert np.allclose(x, y)


def test_mischen_behaelt_anfang_und_ende(daten):
    from quantbot.muenztest import mische
    for c, d in mische(daten, 1).items():
        assert d.close.iloc[-1] == pytest.approx(daten[c].close.iloc[-1])
        assert (d.high >= d.close - 1e-9).all()


def test_verdoppler_gewinnt_klein_und_verliert_gross():
    from quantbot.falle import verdoppler
    zeit = pd.date_range("2024-01-06", periods=60, freq="h")
    kurs = np.r_[np.full(5, 100.0), np.linspace(101.1, 101.1, 1), np.linspace(101.1, 80, 54)]
    df = pd.DataFrame({"open": kurs, "high": kurs, "low": kurs, "close": kurs}, index=zeit)
    r = verdoppler(df, kosten=0)
    assert r["gewonnen"] >= 1 and r["verluste"]
    # Käufe bei 100, 97, 94, 91 mit 1, 2, 4, 8 Einheiten, Schluss bei höchstens 88
    menge = 1 / 100 + 2 / 97 + 4 / 94 + 8 / 91
    assert -r["verlust_max"] >= 10000 * 5 / 15 * (15 - menge * 88) * 0.99


def test_pbo_erkennt_glueck_und_koennen():
    from quantbot.gebirge import pbo
    z = np.random.default_rng(3).normal(0, 0.01, (1600, 60))
    assert 0.25 < (pbo(z) < 0.5).mean() < 0.75   # reiner Zufall: Sieger landet irgendwo
    z[:, 7] += 0.004
    assert (pbo(z) < 0.5).mean() < 0.01          # echter Vorteil: Sieger bleibt vorn


def test_gemischte_jahre():
    from quantbot.falle import jahre
    r = jahre(np.full(900, 0.001), n=200)
    assert r["verlustjahre"] == 0 and r["mitte"] == pytest.approx(1.001 ** 365 - 1)


def test_kalman_kennt_die_zukunft_nicht(daten):
    from quantbot.lernen import kalman
    c = next(iter(daten.values())).close
    assert np.allclose(kalman(c).iloc[:300], kalman(c.iloc[:300]))


def test_not_aus_macht_pause_und_zaehlt_neu():
    k, cfg = gekauft(not_aus_drawdown=0.005, not_aus_pause=5)
    for i in range(3, 9):
        tag(k, cfg, f"2020-01-0{i}", {"A": K(96, 97, 95, 96)})
        assert k["gestoppt"] == (i < 8) and not (i < 8 and i > 3 and k["positionen"])
    assert k["hoch"] == k["wert"] and k["auftraege"]["A"]["typ"] == "kauf"


def test_challenge():
    from quantbot.falle import challenge
    a = challenge([0.05, 0.05, -0.04, 0.0])
    # Start Tag 1: bestanden. Tag 2 und 3: Tagesverlust. Tag 4: noch offen.
    assert (a["bestanden"], a["tagesverlust"], a["einbruch"], a["offen"]) == (1, 2, 0, 1)


def test_leerverkauf_mit_stop():
    from quantbot.abtrend import ereignis
    tage = pd.date_range("2024-01-01", periods=4)
    k = pd.DataFrame({"open": [100, 100, 90, 95.], "high": [100, 101, 91, 130], "low": [100, 89, 89, 95],
                      "close": [100, 90, 90, 120.], "funding": 0.0}, tage)
    k.attrs["futures"] = True
    atr, ja, nein = pd.Series(5.0, tage), pd.Series(True, tage), pd.Series(False, tage)
    g = ereignis(k, atr, ja, nein, -1, 0.0)
    # Größe: 1 % Risiko bei Stop 15 % darüber. Erst 10 % Gewinn, dann Stop bei 115: zusammen genau -1 %.
    w = 0.01 / 0.15
    assert abs(g.iloc[1] - w * 0.1) < 1e-12 and abs(g.sum() + 0.01) < 1e-12
