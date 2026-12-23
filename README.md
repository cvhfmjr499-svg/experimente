# Quant-Trading-Bot (mit Spielgeld)

Handelt sechs Kryptowährungen nach festen Regeln. Er benutzt echte Kurse, aber **nur Spielgeld**:
Es gibt keine Verbindung zu einer Börse und keinen API-Schlüssel.

## So läuft ein Tag ab

| Schritt | Was passiert |
|---|---|
| Marktdaten | Tageskurse aus dem öffentlichen Binance-Archiv laden |
| Strategie | Liegt der Durchschnitt der letzten 20 Tage über dem der letzten 50 Tage: kaufen, sonst verkaufen |
| Risiko-Check | Stop-Loss 3 ATR unter dem Kauf (ATR = übliche Tagesschwankung). Verlust am Stop: rund 1 % des Kontos. Beim Kauf höchstens 25 % je Coin, kein Kredit |
| Order | Wird zur nächsten Tageseröffnung simuliert, mit Gebühr und schlechterem Preis (Slippage) |

Der Not-Aus verkauft alles und kauft nichts mehr, wenn das Konto 25 % unter seinem Höchststand liegt.

## Benutzen

Python 3.12 oder neuer installieren, dann in diesem Ordner:

```
pip install -r requirements.txt
python -m quantbot daten      # Kurse laden
python -m quantbot backtest   # auf alten Daten testen, Bericht in ergebnisse/
python -m quantbot paper      # Spielgeld: einmal am Tag starten, am besten mittags
python -m quantbot status     # Konto ansehen
python -m pytest              # Tests
```

Verpasste Tage holt `paper` nach. Das Konto liegt in `paper_konto.json` und wird
nach jedem Lauf mit eingecheckt, damit es in der Cloud erhalten bleibt.
Einstellungen stehen in `config.json`. `take_profit_r` ist aus (`null`). Mit `3` würde bei
dreifachem Risiko Gewinn mitgenommen.

## Ergebnis und Grenzen

![Backtest](ergebnisse/backtest.png)

Alle Zahlen: [ergebnisse/backtest.md](ergebnisse/backtest.md)

- Der Bot hat etwas **weniger** verdient als einfaches Halten, aber mit etwa halb so großem Einbruch.
- Über die Hälfte des Gewinns stammt aus 5 von 185 Trades, vier davon aus dem Boom 2020/21.
- Die Coins sind aus heutiger Sicht gewählt, also bekannte Überlebende. Mit NEO und EOS blieb praktisch kein Gewinn.
- Der Not-Aus hätte im Mai 2021 ausgelöst und den Bot dauerhaft beendet. Die Hauptzahlen gelten ohne ihn.
- Die 25 % gelten nur beim Kauf. Steigt ein Coin stark, wird sein Anteil größer.
- Kurslücken können mehr als 1 % kosten.

Lernprojekt, keine Anlageberatung.
