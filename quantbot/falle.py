"""Ideen aus Videos, mit echten Bitcoin-Kursen nachgerechnet."""
import numpy as np
import pandas as pd


def uhr(df, tage=50):
    """Durchschnittliche Bewegung je 5 Minuten nach deutscher Uhrzeit, in Prozent."""
    zeit = df.index.tz_localize("UTC").tz_convert("Europe/Berlin")
    weg = pd.Series((df.close / df.open - 1).abs().to_numpy() * 100, zeit)
    alle = sorted(set(zeit.date))[1:-1][-tage:]  # nur volle Tage
    weg = weg[(zeit.date >= alle[0]) & (zeit.date <= alle[-1])]
    g = weg.groupby(weg.index.strftime("%H:%M"))
    st = weg.groupby(weg.index.hour).mean()
    return {"von": str(alle[0]), "bis": str(alle[-1]), "tage": len(alle),
            "werte": g.mean().round(4).tolist(), "median": g.median().round(4).tolist(), "stunden": st.round(4).tolist()}


def verdoppler(df, hebel=5, schritt=0.03, ziel=0.01, stufen=4, kosten=0.002, start=10000.0):
    """Kauft, verdoppelt bei jedem Rückgang um 3 % und verkauft alles bei 1 % über dem Durchschnittspreis.
    Nach vier Käufen ist das Geld verbraucht. Fällt der Kurs noch eine Stufe, wird mit Verlust geschlossen."""
    konto, runden, kurve, erster = start, [], [], None
    for t, o, hoch, tief, c in zip(df.index, df.open, df.high, df.low, df.close):
        if erster is None:
            erster, n = o, 1
            einheit = konto * hebel / (2 ** stufen - 1)  # Dollar beim ersten Kauf
            menge, dollar = einheit / o, einheit
        nachkauf = False
        while n < stufen and tief <= erster * (1 - schritt * n):
            preis = erster * (1 - schritt * n)
            dollar += einheit * 2 ** n
            menge += einheit * 2 ** n / preis
            n, nachkauf = n + 1, True
        ende, schnitt = erster * (1 - schritt * stufen), dollar / menge
        raus = None
        if n == stufen and tief <= ende:
            raus = min(o, ende)
        elif (c if nachkauf else hoch) >= schnitt * (1 + ziel):
            raus = schnitt * (1 + ziel)
        if raus:
            gewinn = menge * raus - dollar - kosten * (dollar + menge * raus)
            konto = max(konto + gewinn, 0)
            runden.append((str(t)[:10], gewinn))
            erster = None
            if konto < 1:
                break
        if t.hour == 23 and t.dayofweek == 6:
            offen = menge * c - dollar if erster else 0
            kurve.append([str(t)[:10], round(max(konto + offen, 0), 2)])
    kurve.append([str(t)[:10] if str(t)[:10] != kurve[-1][0] else str(t + pd.Timedelta(days=1))[:10], round(konto, 2)])
    g = [x for _, x in runden]
    return {"runden": len(g), "gewonnen": sum(x > 0 for x in g), "ende": konto, "hoch": max(k[1] for k in kurve),
            "verlust_max": min(g), "gewinn_mittel": sum(x for x in g if x > 0) / max(sum(x > 0 for x in g), 1),
            "verluste": [[d, round(x, 2)] for d, x in runden if x < 0], "hebel": hebel, "kurve": kurve}


def jahre(r, n=10000, tage=365, block=20, seed=0):
    """Neue Jahre aus zufällig gezogenen 20-Tage-Stücken der alten Tagesrenditen."""
    r = np.asarray(r)
    zufall = np.random.default_rng(seed)
    start = zufall.integers(0, len(r), (n, -(-tage // block)))
    idx = ((start[:, :, None] + np.arange(block)) % len(r)).reshape(n, -1)[:, :tage]
    w = np.cumprod(1 + r[idx], axis=1)
    ende = w[:, -1] - 1
    return {"anzahl": n, "verlustjahre": float((ende < 0).mean()), "mitte": float(np.median(ende)),
            "p5": float(np.quantile(ende, 0.05)), "p95": float(np.quantile(ende, 0.95)),
            "pfade": np.column_stack([np.ones(150), w[:150, 6::7]]).round(3).tolist()}


def challenge(r, ziel=0.08, tagesverlust=0.03, einbruch=0.06):
    """Trading-Prüfung wie bei Prop-Firmen, an jedem Tag neu begonnen, gerechnet mit Tagesschlusskursen."""
    r = np.asarray(r)
    ergebnis, dauer = {"bestanden": 0, "tagesverlust": 0, "einbruch": 0, "offen": 0}, []
    for start in range(len(r)):
        wert = hoch = 1.0
        ende = "offen"
        for n, x in enumerate(r[start:], 1):
            vor, wert = wert, wert * (1 + x)
            hoch = max(hoch, wert)
            if wert - vor <= -tagesverlust:
                ende = "tagesverlust"
            elif wert <= hoch - einbruch:
                ende = "einbruch"
            elif wert >= 1 + ziel:
                ende = "bestanden"
                dauer.append(n)
            if ende != "offen":
                break
        ergebnis[ende] += 1
    fertig = len(r) - ergebnis["offen"]
    return {**ergebnis, "starts": len(r), "quote": ergebnis["bestanden"] / max(fertig, 1),
            "tage": float(np.median(dauer)) if dauer else None,
            "regeln": [ziel, tagesverlust, einbruch]}
