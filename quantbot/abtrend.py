"""Suche nach Regeln, die auch im Abwärtstrend Geld verdienen. Aufruf: python -m quantbot.abtrend

Vorab festgelegt, bevor ein Ergebnis bekannt war:
- Acht Ideen, je EINE übliche Einstellung, nichts wird nachgestellt.
- Abwärtstrend = 20-Tage-Schnitt unter 50-Tage-Schnitt, also genau die Zeit, in der der Bot nichts tut.
- Signal am Tagesschluss, Handel zur nächsten Eröffnung, 0,2 % Kosten je Order.
- Leerverkäufe laufen über Futures mit echten Kursen und echten Haltekosten (Funding).
- Größe wie beim Bot: 1 % Risiko bis zum Stop (3 Tagesschwankungen), höchstens 25 % je Coin.
Bestanden ist nur, wenn ALLE Punkte stimmen:
  A  Gewinn in beiden Hälften (bis Ende 2022 und ab 2023)
  B  Gewinn in mehr als der Hälfte der Jahre
  C  Bot + Idee hat in beiden Hälften eine höhere Sharpe-Ratio als der Bot allein
     und der größte Rückgang wird höchstens 3 Punkte schlimmer
  D  auch bei doppelten Kosten noch Gewinn in beiden Hälften
  E  Zufallstest: Durchschnittsgewinn in mindestens 95 % der neu gemischten Verläufe über null
"""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from . import analyse
from .daten import ARCHIV, _get, _liste, lade_alle, lese_zip
from .engine import indikatoren

START, SCHNITT = "2020-03-01", "2023-01-01"
KOSTEN = 0.002


def _funding(roh):
    import io
    import zipfile
    with zipfile.ZipFile(io.BytesIO(roh)) as z:
        df = pd.read_csv(z.open(z.namelist()[0]), header=None)
    if not str(df.iloc[0, 0]).isdigit():
        df = df.iloc[1:]
    return pd.Series(df.iloc[:, 2].astype(float).to_numpy(), pd.to_datetime(df.iloc[:, 0].astype("int64"), unit="ms"))


def _lese(roh):
    """Futures-Dateien haben teils eine Kopfzeile."""
    import io
    import zipfile
    with zipfile.ZipFile(io.BytesIO(roh)) as z:
        t = z.read(z.namelist()[0])
        if t[:4] != b"open":
            return lese_zip(roh)
        b = io.BytesIO()
        with zipfile.ZipFile(b, "w") as n:
            n.writestr("a.csv", t.split(b"\n", 1)[1])
        return lese_zip(b.getvalue())


def lade_futures(coins):
    """Tageskerzen und Funding je Tag (Summe der Zahlungen nach der Eröffnung bis zur nächsten), ganze Monate."""
    basis, out = "data/futures/um/monthly/", {}
    with ThreadPoolExecutor(12) as pool:
        for c in coins:
            datei = Path(f"daten/{c}_futures.csv")
            if not datei.exists():
                k = pd.concat(pool.map(lambda x: _lese(_get(f"{ARCHIV}/{x}")), _liste(f"{basis}klines/{c}USDT/1d/")))
                f = pd.concat(pool.map(lambda x: _funding(_get(f"{ARCHIV}/{x}")), _liste(f"{basis}fundingRate/{c}USDT/")))
                k = k[~k.index.duplicated()].sort_index()
                k["funding"] = f.groupby((f.index - pd.Timedelta(minutes=1)).normalize()).sum()
                datei.parent.mkdir(exist_ok=True)
                k.to_csv(datei)
            out[c] = pd.read_csv(datei, index_col="datum", parse_dates=True)
    return out


def rsi(c, n=2):
    d = c.diff()
    auf, ab = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(), (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 * auf / (auf + ab)


def ereignis(k, atr, rein, raus, seite, kosten):
    """Ein Coin mit Einstieg, Ausstieg und Stop. Ergebnis: Tagesgewinn als Anteil am Konto."""
    o, h, l, c, f = (k[s].to_numpy() for s in ("open", "high", "low", "close", "funding"))
    atr, rein, raus = atr.to_numpy(), rein.to_numpy(), raus.to_numpy()
    g, w, kurs, stop, gesperrt = np.zeros(len(k)), 0.0, 0.0, 0.0, False
    for t in range(1, len(k)):
        vor = c[t - 1]
        gesperrt = gesperrt and rein[t - 1]
        if w and raus[t - 1]:  # Ausstieg zur Eröffnung
            g[t] += seite * w * (o[t] - vor) / kurs - kosten * w * o[t] / kurs
            w = 0.0
        elif not w and rein[t - 1] and not raus[t - 1] and not gesperrt and atr[t - 1] > 0:
            w, kurs, vor = min(0.01 * o[t] / (3 * atr[t - 1]), 0.25), o[t], o[t]
            stop = kurs - seite * 3 * atr[t - 1]
            g[t] -= kosten * w
        if w:
            if (l[t] <= stop) if seite > 0 else (h[t] >= stop):
                preis = min(o[t], stop) if seite > 0 else max(o[t], stop)
                g[t] += seite * w * (preis - vor) / kurs - kosten * w * preis / kurs
                w, gesperrt = 0.0, True
            else:
                g[t] += seite * w * (c[t] - vor) / kurs - (seite * w * c[t] / kurs * f[t] if k.attrs["futures"] else 0)
    return pd.Series(g, k.index)


def gewichte(w, futures, kosten):
    """Portfolio aus Zielgewichten (minus = leerverkauft), alles über Futures."""
    o = pd.DataFrame({c: d.open for c, d in futures.items()})
    f = pd.DataFrame({c: d.funding for c, d in futures.items()}).fillna(0)
    halt = w.shift().reindex(o.index).fillna(0)
    r = (o.shift(-1) / o - 1).fillna(0)
    return (halt * (r - f)).sum(axis=1) - kosten * halt.diff().abs().sum(axis=1)


def ideen(spot, futures, cfg, kosten):
    ind = {c: indikatoren(d, cfg) for c, d in spot.items()}
    unten = {c: i.schnell < i.langsam for c, i in ind.items()}
    c = pd.DataFrame({k: d.close for k, d in spot.items()})

    def alle(regel, seite):
        teile = []
        for coin, d in (futures if seite < 0 else spot).items():
            s, u = spot[coin], unten[coin]
            rein, raus = regel(s, u)
            k = d.copy()
            k["funding"] = k.funding.fillna(0) if seite < 0 else 0.0
            k.attrs["futures"] = seite < 0
            teile.append(ereignis(k, *(x.reindex(k.index).fillna(leer) for x, leer in
                                       ((ind[coin].atr, 0), (rein, False), (raus, True))), seite, kosten))
        return pd.concat(teile, axis=1).sum(axis=1)

    mo = c.index.dayofweek == 0
    btc = unten["BTC"].reindex(c.index).to_numpy()
    rang = c.pct_change(28, fill_method=None).rank(axis=1)
    neutral = ((rang >= 5) * 0.25 - (rang <= 2) * 0.25).where(pd.Series(btc, c.index), 0.0)
    neutral.loc[~mo] = np.nan
    gegen = pd.DataFrame(-0.1, c.index, c.columns)
    gegen["BTC"] = 0.5
    gegen = gegen.where(pd.Series(btc, c.index), 0.0)
    # Funding einsammeln: Coin kaufen, gleich viel Futures verkaufen. Der Kurs hebt sich auf.
    zins = []
    for coin, k in futures.items():
        f7 = k.funding.rolling(7).mean() * 365
        an, zustand = np.zeros(len(k)), False
        for t, x in enumerate(f7):
            zustand = x > 0 if zustand else x > 0.10
            an[t] = zustand
        halt = pd.Series(an, k.index).shift().fillna(0) / 6
        s = spot[coin].open.reindex(k.index)
        r = (s.shift(-1) / s - 1) - (k.open.shift(-1) / k.open - 1) + k.funding
        zins.append(halt * r.fillna(0) - 2 * kosten * halt.diff().abs().fillna(0))
    return {
        "Leerverkauf im Abwärtstrend": alle(lambda s, u: (u, ~u), -1),
        "Leerverkauf beim 20-Tage-Tief": alle(lambda s, u: (u & (s.close < s.low.rolling(20).min().shift()),
                                                             ~u | (s.close > s.high.rolling(10).max().shift())), -1),
        "Leerverkauf nach kurzem Anstieg": alle(lambda s, u: (u & (rsi(s.close) > 90), ~u | (s.close < s.close.rolling(5).mean())), -1),
        "Kauf nach kurzem Ausverkauf": alle(lambda s, u: (u & (rsi(s.close) < 10), s.close > s.close.rolling(5).mean()), 1),
        "Kauf nach Crash-Tag, 5 Tage": alle(_crash, 1),
        "Starke kaufen, schwache leerverkaufen": gewichte(neutral.ffill(), futures, kosten),
        "Bitcoin kaufen, andere leerverkaufen": gewichte(gegen, futures, kosten),
        "Funding einsammeln": pd.concat(zins, axis=1).sum(axis=1),
    }


def _crash(s, u):
    r = s.close.pct_change()
    rein = u & (r < -2.5 * r.rolling(30).std().shift())
    return rein, rein.astype(float).rolling(5).max().shift().fillna(0).astype(bool) & ~rein.astype(float).rolling(4).max().astype(bool)


def sharpe(r):
    return float(r.mean() / r.std() * 365 ** 0.5) if r.std() > 0 else 0.0


def rueckgang(r):
    w = (1 + r).cumprod()
    return float((w / w.cummax() - 1).min())


def zufall(r, n=5000, block=20):
    x, rng = r.to_numpy(), np.random.default_rng(0)
    i = (rng.integers(0, len(x), (n, len(x) // block + 1))[..., None] + np.arange(block)).reshape(n, -1) % len(x)
    return float((x[i].mean(axis=1) > 0).mean())


def pruefe(cfg):
    spot = lade_alle(cfg["coins"], False)
    futures = lade_futures(cfg["coins"])
    ende = min(d.index[-1] for d in futures.values()) - pd.Timedelta(days=1)
    bot = analyse._lauf((spot, {**cfg, "not_aus_drawdown": 1.0})).loc[START:ende]
    teuer = ideen(spot, futures, cfg, 2 * KOSTEN)
    halb = lambda r: (r.loc[:"2022"], r.loc[SCHNITT:])
    out = []
    for name, r in ideen(spot, futures, cfg, KOSTEN).items():
        r, t = (x.reindex(bot.index).fillna(0) for x in (r, teuer[name]))
        zus, jahre = bot + r, r.groupby(r.index.year).sum()
        z = zufall(r)
        punkte = {"A": all(x.sum() > 0 for x in halb(r)), "B": bool((jahre > 0).mean() > 0.5),
                  "C": all(sharpe(a) > sharpe(b) for a, b in zip(halb(zus), halb(bot))) and rueckgang(zus) >= rueckgang(bot) - 0.03,
                  "D": all(x.sum() > 0 for x in halb(t)), "E": z >= 0.95}
        out.append({"name": name, "jahre": {int(a): float(b) for a, b in jahre.items()}, "sharpe": [sharpe(x) for x in halb(r)],
                    "pro_jahr": float(r.mean() * 365), "teuer": float(t.mean() * 365), "rueckgang": rueckgang(r), "mit_bot": [sharpe(x) for x in halb(zus)],
                    "mit_rueckgang": rueckgang(zus), "mit_ende": float((1 + zus).prod()), "zufall": z, "punkte": punkte,
                    "bestanden": all(punkte.values())})
    return {"bot": {"sharpe": [sharpe(x) for x in halb(bot)], "rueckgang": rueckgang(bot), "ende": float((1 + bot).prod())},
            "von": START, "bis": f"{ende:%Y-%m-%d}", "ideen": out}


if __name__ == "__main__":
    e = pruefe(json.load(open("config.json")))
    b = e["bot"]
    print(e["von"], e["bis"], f"Bot: Sharpe {b['sharpe'][0]:.2f}/{b['sharpe'][1]:.2f}, Rückgang {b['rueckgang']:.0%}, x{b['ende']:.1f}")
    for i in e["ideen"]:
        print(f"{i['name']:38s} {i['pro_jahr']:+.1%}/J teuer {i['teuer']:+.1%} DD {i['rueckgang']:.0%} S {i['sharpe'][0]:.2f}/{i['sharpe'][1]:.2f}"
              f" mit Bot {i['mit_bot'][0]:.2f}/{i['mit_bot'][1]:.2f} DD {i['mit_rueckgang']:.0%} x{i['mit_ende']:.1f} Zufall {i['zufall']:.0%}",
              "".join(k if v else "-" for k, v in i["punkte"].items()), "BESTANDEN" if i["bestanden"] else "")
        print("   ", " ".join(f"{j}:{x:+.0%}" for j, x in i["jahre"].items()))
