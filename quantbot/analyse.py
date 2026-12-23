"""Backtest-Auswertung: Vergleich mit Halten, Stresstests, Walk-Forward, Diagramm."""
import itertools
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from .engine import backtest

START = "2018-10-01"  # ab hier haben alle Coins genug Vorlauf, auch für den längsten Durchschnitt
KONTROLLE = ["NEO", "EOS"]  # frühere Lieblinge, die danach abgestürzt sind
GITTER = [dict(ma_schnell=a, ma_langsam=b, stop_atr=s)
          for a, b, s in itertools.product([10, 20, 30], [50, 100, 150], [2.0, 3.0, 4.0])]


def kurve(konto):
    v = pd.DataFrame(konto["verlauf"], columns=["datum", "wert", "quote"])
    return v.set_index(pd.to_datetime(v.datum))


def kennzahlen(wert):
    r = wert.pct_change().dropna()
    jahre = (wert.index[-1] - wert.index[0]).days / 365.25
    return {"gesamt": wert.iloc[-1] / wert.iloc[0] - 1,
            "pro_jahr": (wert.iloc[-1] / wert.iloc[0]) ** (1 / jahre) - 1,
            "drawdown": (wert / wert.cummax() - 1).min(),
            "sharpe": r.mean() / r.std() * 365 ** 0.5 if r.std() > 0 else 0.0}


def korb(daten, start):
    """Kaufen und Halten: gleich viel Geld in jeden Coin."""
    c = pd.DataFrame({k: d.close for k, d in daten.items()}).ffill().loc[start:]
    return (c / c.iloc[0]).mean(axis=1)


def _lauf(auftrag):
    daten, cfg = auftrag
    return kurve(backtest(daten, cfg, START)).wert.pct_change().dropna()


def walk_forward(daten, cfg):
    """Einstellung jedes Jahr nur mit den 3 Jahren davor wählen, dann im neuen Jahr testen."""
    with ProcessPoolExecutor() as pool:
        laeufe = list(pool.map(_lauf, [(daten, {**cfg, **g}) for g in GITTER]))
    r = pd.DataFrame(dict(enumerate(laeufe)))
    teile, wahl = [], []
    for jahr in range(r.index[0].year + 3, r.index[-1].year + 1):
        train = r[(r.index.year < jahr) & (r.index >= f"{jahr - 3}-01-01")]
        beste = (train.mean() / train.std()).idxmax()
        teile.append(r.loc[str(jahr), beste])
        wahl.append((jahr, GITTER[beste], (1 + teile[-1]).prod() - 1))
    alle = pd.concat(teile)
    return (1 + alle).cumprod(), wahl, r


def zeile(name, k):
    return (f"| {name} | {k['gesamt']:+.0%} | {k['pro_jahr']:+.1%} | {k['drawdown']:.0%} | {k['sharpe']:.2f} |")


def bericht(daten, kontrolle, cfg):
    # Der Not-Aus legt das Konto für immer still. Danach gäbe es nichts mehr zu messen und ein
    # glücklicher Zeitpunkt würde das Ergebnis schönen. Bewertet wird darum die Regel ohne ihn.
    echt = kurve(backtest(daten, cfg, START))
    ab = (echt.wert <= echt.wert.cummax() * (1 - cfg["not_aus_drawdown"])).idxmax()
    ausgeloest = echt.wert[ab] <= echt.wert[:ab].max() * (1 - cfg["not_aus_drawdown"])
    grenze, cfg = cfg["not_aus_drawdown"], {**cfg, "not_aus_drawdown": 1.0}
    konto = backtest(daten, cfg, START)
    v = kurve(konto)
    halten = korb(daten, START)
    quote = v.quote.mean()
    misch = (1 + halten.pct_change().fillna(0) * quote).cumprod()
    btc = daten["BTC"].close.loc[START:] if "BTC" in daten else None
    t = pd.DataFrame(konto["trades"])
    gew, verl = t[t.rendite > 0], t[t.rendite <= 0]
    wf, wahl, gitter = walk_forward(daten, cfg)

    kopf = "| | Gesamt | Pro Jahr | Größter Einbruch | Sharpe |\n|---|---|---|---|---|"
    z = [f"# Backtest {v.index[0]:%d.%m.%Y} bis {v.index[-1]:%d.%m.%Y}", "",
         f"Coins: {', '.join(daten)}. Gebühr {cfg['gebuehr']:.2%} und Slippage {cfg['slippage']:.2%} je Order. "
         "Zinsen auf ungenutztes Geld, Steuern: nicht enthalten.", "", kopf,
         zeile("**Bot (Regel ohne Not-Aus)**", kennzahlen(v.wert)),
         zeile("Bot mit Not-Aus", kennzahlen(echt.wert)), zeile("Alle Coins halten", kennzahlen(halten))]
    if btc is not None:
        z.append(zeile("Nur BTC halten", kennzahlen(btc)))
    z += [zeile(f"Halten, aber nur {quote:.0%} investiert (wie Bot)", kennzahlen(misch)), "",
          f"Trades: {len(t)}, Trefferquote {len(gew) / len(t):.0%}, Ø Gewinn {gew.rendite.mean():+.1%}, "
          f"Ø Verlust {verl.rendite.mean():+.1%}, Gewinn/Verlust-Verhältnis (Profit-Faktor) "
          f"{gew.gewinn.sum() / -verl.gewinn.sum():.2f}.",
          f"Not-Aus bei {grenze:.0%} Einbruch: {f'ausgelöst am {ab:%d.%m.%Y}' if ausgeloest else 'nie ausgelöst'}. "
          f"Die 5 besten Trades machen {t.gewinn.nlargest(5).sum() / t.gewinn.sum():.0%} des Gesamtgewinns aus.",
          "", "## Jahr für Jahr", "", "| Jahr | Bot | Alle Coins halten |", "|---|---|---|"]
    rb, rh = v.wert.pct_change(), halten.pct_change()
    for j in sorted(set(v.index.year)):
        z.append(f"| {j} | {(1 + rb[rb.index.year == j].fillna(0)).prod() - 1:+.1%} | "
                 f"{(1 + rh[rh.index.year == j].fillna(0)).prod() - 1:+.1%} |")

    z += ["", "## Stresstests", "", kopf]
    for f in (2, 4):
        teuer = {**cfg, "gebuehr": cfg["gebuehr"] * f, "slippage": cfg["slippage"] * f}
        z.append(zeile(f"Kosten x{f}", kennzahlen(kurve(backtest(daten, teuer, START)).wert)))
    z.append(zeile(f"Nur Absturz-Coins ({', '.join(kontrolle)})",
                   kennzahlen(kurve(backtest(kontrolle, cfg, START)).wert)))
    sh = gitter.mean() / gitter.std() * 365 ** 0.5
    ges = (1 + gitter).prod() - 1
    z += ["", f"{len(GITTER)} andere Einstellungen: Sharpe {sh.min():.2f} bis {sh.max():.2f} "
          f"(Mitte {sh.median():.2f}), {(ges > 0).sum()} von {len(GITTER)} mit Gewinn.",
          "", "## Walk-Forward", "",
          "Jedes Jahr wird die beste Einstellung nur aus den drei Kalenderjahren davor gewählt. "
          "So zeigt sich, ob Optimieren auf neuen Daten etwas bringt.", "",
          "| Jahr | gewählt (schnell/langsam/Stop) | Ergebnis |", "|---|---|---|"]
    z += [f"| {j} | {g['ma_schnell']}/{g['ma_langsam']}/{g['stop_atr']:.0f} | {e:+.1%} |" for j, g, e in wahl]
    fest = v.wert.loc[wf.index[0]:]
    z += ["", kopf, zeile("Walk-Forward", kennzahlen(wf)), zeile("Feste Regel, gleicher Zeitraum", kennzahlen(fest)),
          zeile("Alle Coins halten, gleicher Zeitraum", kennzahlen(halten.loc[wf.index[0]:]))]
    return "\n".join(z) + "\n", v.wert, halten, misch, t


def diagramm(bot, halten, misch, datei):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.family"] = "DejaVu Sans"
    reihen = [("Bot (ohne Not-Aus)", bot / bot.iloc[0], "#2a78d6"), ("Alle Coins halten", halten, "#8a8984")]
    fig, (a, b) = plt.subplots(2, 1, figsize=(9, 8), sharex=True, height_ratios=[3, 2])
    for name, w, farbe in reihen:
        w = w * 10000
        a.plot(w, color=farbe, lw=1.8,
               label=f"{name}: am Ende {w.iloc[-1]:,.0f} $".replace(",", "."))
        b.plot((w / w.cummax() - 1) * 100, color=farbe, lw=1.8)
    a.set_yscale("log")
    a.yaxis.set_major_formatter(lambda x, _: f"{x:,.0f} $".replace(",", "."))
    a.yaxis.set_minor_formatter(lambda x, _: "")
    a.set_title("Aus 10.000 $ wurden (logarithmische Skala)", loc="left", fontsize=12)
    b.set_title("Einbruch vom letzten Höchststand", loc="left", fontsize=12)
    b.yaxis.set_major_formatter(lambda x, _: f"{x:.0f} %")
    a.legend(frameon=False, loc="upper left")
    for ax in (a, b):
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#e6e5e1", lw=.8)
        ax.set_axisbelow(True)
    fig.subplots_adjust(right=.97, left=.1, top=.95, bottom=.06, hspace=.15)
    fig.savefig(datei, dpi=160)
