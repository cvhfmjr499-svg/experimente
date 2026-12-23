"""python -m quantbot daten | backtest | paper | status | extra"""
import argparse
import json
import os
from pathlib import Path

from .daten import lade_alle
from .engine import kerzen_pro_tag, neues_konto, tag

KONTO = Path("paper_konto.json")


def paper(cfg, daten, datei=KONTO):
    """Verarbeitet alle neuen Tage. Mehrfach starten am selben Tag ändert nichts."""
    if datei.exists():
        gespeichert = json.loads(datei.read_text())
        if gespeichert["cfg"] != cfg:
            raise SystemExit(f"config.json wurde geändert. Für einen neuen Test {datei} umbenennen oder löschen.")
        konto = gespeichert["konto"]
    else:
        konto = neues_konto(cfg)
    tage = kerzen_pro_tag(daten, cfg)
    neu = ([d for d in tage if str(d)[:10] > konto["letzter_tag"]] if konto["letzter_tag"]
           else [max(d for d, k in tage.items() if len(k) == len(daten))])
    vorher = len(konto["trades"])
    for d in neu:
        fehlt = set(daten) - set(tage[d])
        if fehlt:
            print(f"{d:%d.%m.%Y}: Kerze fehlt für {', '.join(sorted(fehlt))}. Später noch einmal starten.")
            break
        tag(konto, cfg, d, tage[d])
    tmp = datei.with_suffix(".tmp")  # erst fertig schreiben, dann tauschen: kein halbes Konto bei Absturz
    tmp.write_text(json.dumps({"cfg": cfg, "konto": konto}, indent=1))
    os.replace(tmp, datei)
    for t in konto["trades"][vorher:]:
        print(f"Verkauft: {t['coin']} ({t['grund']}) {t['rendite']:+.1%}")
    return konto


def status(konto, cfg):
    print(f"\nSpielgeld-Konto, Stand {konto['letzter_tag']}")
    print(f"Wert {konto['wert']:,.2f} $ ({konto['wert'] / cfg['startkapital'] - 1:+.2%}), "
          f"davon frei {konto['cash']:,.2f} $, Trades abgeschlossen: {len(konto['trades'])}")
    for c, p in konto["positionen"].items():
        print(f"  hält {c}: {p['menge']:.6g} Stück, Wert {p['menge'] * p['kurs']:,.2f} $, Stop {p['stop']:.6g} $")
    for c, a in konto["auftraege"].items():
        print(f"  Auftrag zur nächsten Eröffnung: {a['typ']} {c}")
    if not konto["positionen"] and not konto["auftraege"]:
        print("  keine Position, kein Auftrag (kein Aufwärtstrend)")
    if konto["gestoppt"]:
        print("  NOT-AUS aktiv: Verlustgrenze erreicht, keine Käufe" + (f" bis {konto['pause_bis']}." if konto.get("pause_bis") else "."))


def main():
    p = argparse.ArgumentParser(prog="quantbot")
    p.add_argument("befehl", choices=["daten", "backtest", "paper", "status", "extra"])
    p.add_argument("--config", default="config.json")
    a = p.parse_args()
    cfg = json.loads(Path(a.config).read_text())
    from . import analyse, app
    if a.befehl == "daten":
        for c, d in lade_alle([*cfg["coins"], *analyse.KONTROLLE]).items():
            print(f"{c}: {len(d)} Tage, {d.index[0]:%d.%m.%Y} bis {d.index[-1]:%d.%m.%Y}")
    elif a.befehl == "backtest":
        text, *kurven, trades = analyse.bericht(lade_alle(cfg["coins"], False), lade_alle(analyse.KONTROLLE, False), cfg)
        Path("ergebnisse").mkdir(exist_ok=True)
        Path("ergebnisse/backtest.md").write_text(text)
        trades.to_csv("ergebnisse/trades.csv", index=False)
        analyse.diagramm(*kurven, "ergebnisse/backtest.png")
        daten = lade_alle(cfg["coins"], False)
        app.schreibe_test(daten, cfg)
        app.schreibe_labor(daten, cfg)
        print(text)
    elif a.befehl == "extra":
        app.schreibe_extra(lade_alle(cfg["coins"], False), cfg)
    elif a.befehl == "paper":
        daten = lade_alle(cfg["coins"])
        konto = paper(cfg, daten)
        app.schreibe_markt(daten, cfg, konto)
        status(konto, cfg)
    elif KONTO.exists():
        g = json.loads(KONTO.read_text())
        status(g["konto"], g["cfg"])
    else:
        print("Noch kein Konto. Zuerst: python -m quantbot paper")


if __name__ == "__main__":
    main()
