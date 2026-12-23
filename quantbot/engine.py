"""Schritte 2-4: Strategie, Risiko-Check, (simulierte) Order.

Backtest und Paper-Trading benutzen dieselbe Funktion `tag()`. Was getestet
wurde, ist also genau das, was später läuft.

Kein Blick in die Zukunft: Das Signal entsteht am Tagesschluss, gehandelt wird
erst zur Eröffnung des nächsten Tages.
"""
import math

import pandas as pd


def indikatoren(df, cfg):
    """Alles hier benutzt nur Daten bis einschließlich zum jeweiligen Tag."""
    vor = df.close.shift()
    spanne = pd.concat([df.high - df.low, (df.high - vor).abs(), (df.low - vor).abs()], axis=1).max(axis=1)
    out = df[["open", "high", "low", "close"]].copy()
    out["schnell"] = df.close.rolling(cfg["ma_schnell"]).mean()
    out["langsam"] = df.close.rolling(cfg["ma_langsam"]).mean()
    out["atr"] = spanne.rolling(cfg["atr_tage"]).mean()
    return out


def kerzen_pro_tag(daten, cfg):
    """{Datum: {Coin: Kerze mit Indikatoren}}"""
    tage = {}
    for coin, df in daten.items():
        for k in indikatoren(df, cfg).itertuples():
            tage.setdefault(k.Index, {})[coin] = k
    return dict(sorted(tage.items()))


def neues_konto(cfg):
    k = float(cfg["startkapital"])
    return {"cash": k, "wert": k, "hoch": k, "gestoppt": False, "letzter_tag": None,
            "positionen": {}, "auftraege": {}, "gesperrt": [], "trades": [], "verlauf": []}


def _verkaufe(konto, cfg, coin, preis, datum, grund):
    p = konto["positionen"].pop(coin)
    erloes = p["menge"] * preis * (1 - cfg["slippage"]) * (1 - cfg["gebuehr"])
    konto["cash"] += erloes
    konto["trades"].append({"coin": coin, "kauf": p["datum"], "verkauf": datum, "grund": grund,
                            "gewinn": erloes - p["kosten"], "rendite": erloes / p["kosten"] - 1})


def _kaufe(konto, cfg, coin, k, datum, atr):
    preis = k.open * (1 + cfg["slippage"])
    abstand = cfg["stop_atr"] * atr
    if not 0 < abstand < preis:
        return
    # Risiko-Check: höchstens 1 % Verlust am Stop, Positionsdeckel, kein Kredit
    menge = min(konto["wert"] * cfg["risiko_pro_trade"] / abstand,
                konto["wert"] * cfg["max_position"] / preis,
                konto["cash"] / (preis * (1 + cfg["gebuehr"])))
    if menge * preis < 10:  # Mindestgröße einer Order
        return
    kosten = menge * preis * (1 + cfg["gebuehr"])
    konto["cash"] -= kosten
    tp = cfg.get("take_profit_r")
    konto["positionen"][coin] = {"menge": menge, "kosten": kosten, "datum": datum, "kurs": k.close,
                                 "stop": preis - abstand, "ziel": preis + tp * abstand if tp else None}


def tag(konto, cfg, datum, kerzen):
    """Verarbeitet eine abgeschlossene Tageskerze pro Coin."""
    datum = str(datum)[:10]
    pos = konto["positionen"]
    # Pause nach dem Not-Aus vorbei: Der Höchststand zählt ab jetzt neu
    if konto["gestoppt"] and not pos and konto.get("pause_bis") and datum >= konto["pause_bis"]:
        konto.update(gestoppt=False, pause_bis=None, hoch=konto["wert"])

    # 1. Aufträge von gestern zur heutigen Eröffnung ausführen, Verkäufe zuerst
    auftraege, konto["auftraege"] = konto["auftraege"], {}
    for coin, a in sorted(auftraege.items(), key=lambda x: x[1]["typ"] == "kauf"):
        if coin not in kerzen:
            konto["auftraege"][coin] = a if a["typ"] == "verkauf" else {"typ": "keiner"}
        elif a["typ"] == "verkauf" and coin in pos:
            _verkaufe(konto, cfg, coin, kerzen[coin].open, datum, a["grund"])
        elif a["typ"] == "kauf" and not konto["gestoppt"]:
            _kaufe(konto, cfg, coin, kerzen[coin], datum, a["atr"])

    # 2. Stop und Ziel im Tagesverlauf. Trifft beides zu, zählt der Stop (pessimistisch).
    for coin in list(pos):
        if coin not in kerzen:
            continue
        k, p = kerzen[coin], pos[coin]
        if k.low <= p["stop"]:
            _verkaufe(konto, cfg, coin, min(k.open, p["stop"]), datum, "stop")
            konto["gesperrt"].append(coin)
        elif p["ziel"] and k.high >= p["ziel"]:
            _verkaufe(konto, cfg, coin, p["ziel"], datum, "ziel")
            konto["gesperrt"].append(coin)
        else:
            p["kurs"] = k.close

    # 3. Konto bewerten, Not-Aus prüfen
    investiert = sum(p["menge"] * p["kurs"] for p in pos.values())
    konto["wert"] = konto["cash"] + investiert
    konto["hoch"] = max(konto["hoch"], konto["wert"])
    if konto["wert"] <= konto["hoch"] * (1 - cfg["not_aus_drawdown"]):
        if not konto["gestoppt"] and cfg.get("not_aus_pause"):
            konto["pause_bis"] = str(pd.Timestamp(datum) + pd.Timedelta(days=cfg["not_aus_pause"]))[:10]
        konto["gestoppt"] = True
    konto["verlauf"].append([datum, konto["wert"], investiert / konto["wert"]])
    konto["letzter_tag"] = datum

    # 4. Signale für morgen
    for coin, k in kerzen.items():
        if math.isnan(k.langsam) or math.isnan(k.schnell) or math.isnan(k.atr):
            continue
        trend = k.schnell > k.langsam
        if not trend and coin in konto["gesperrt"]:
            konto["gesperrt"].remove(coin)  # nach einem Stop erst beim nächsten neuen Trend wieder rein
        if coin in pos and (konto["gestoppt"] or not trend):
            konto["auftraege"][coin] = {"typ": "verkauf", "grund": "notaus" if konto["gestoppt"] else "signal"}
        elif coin not in pos and trend and coin not in konto["gesperrt"] and not konto["gestoppt"]:
            konto["auftraege"][coin] = {"typ": "kauf", "atr": k.atr}
    konto["auftraege"] = {c: a for c, a in konto["auftraege"].items() if a["typ"] != "keiner"}


def backtest(daten, cfg, start=None, ende=None):
    konto = neues_konto(cfg)
    for datum, kerzen in kerzen_pro_tag(daten, cfg).items():
        if (start is None or datum >= pd.Timestamp(start)) and (ende is None or datum <= pd.Timestamp(ende)):
            tag(konto, cfg, datum, kerzen)
    return konto
