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

## App

`app/` ist die Trading-App (Charts, Märkte, Depot, Strategien). `paper` erneuert die Daten darin täglich.

## Weitere Verfahren

`quantbot/strategien.py` enthält sieben Verfahren aus der Forschung: Zeitreihen- und Querschnitts-Momentum,
Rückkehr zum Mittelwert, Paarhandel mit Kointegration, Risikoparität, halbes Kelly und Markov-Marktphasen.
Jedes hat genau eine Einstellung, die vor dem ersten Test feststand und danach nicht geändert wurde.
Keins verdiente im Backtest mehr als Halten. Gewinn pro Risiko war nur bei den zwei Trendverfahren deutlich besser,
und auch dort ist Zufall nicht ausgeschlossen (Deflated Sharpe Ratio unter 95 %).
Seit dem 23.12.2026 laufen alle zum Vergleich mit Spielgeld. Das Depot folgt weiter nur der Trendregel.

## Prognosewolke und Zufallstests

- `quantbot/prognose.py`: 1.024 mögliche Verläufe der nächsten 14 Tage. Im Test stimmte die Spannweite
  (80-%-Bereich traf in 79 %). Ein zusätzlich getestetes Modell für die Richtung lag nur in 47 % richtig
  und wird deshalb nicht benutzt.
- `quantbot/muenztest.py`: Die Trendregel läuft auf 400 Märkten mit zufällig gemischten Tagen.
  Mit den echten Kursen war sie besser als in allen 400.

`python -m quantbot extra` (knapp eine Minute) rechnet weitere Prüfungen, nur zur Ansicht:

- `quantbot/gebirge.py`: 1.716 Einstellungen der Trendregel. Der Sieger bis 2022 war danach Platz 18,
  die Wahrscheinlichkeit für Überanpassung (PBO) liegt bei 35 %. Der Bot übernimmt nichts daraus.
- `quantbot/falle.py`: ein Verdopplungs-Bot mit 98 % Trefferquote, der das Konto trotzdem verliert,
  die Uhrzeiten, zu denen Bitcoin am stärksten schwankt, und 10.000 gemischte Jahre (17 % mit Verlust).
- `quantbot/lernen.py`: Lasso, Random Forest, Gradient Boosting, K-Means und Kalman-Filter sagen die Richtung
  für 14 Tage voraus. 46 bis 51 % richtig, keines schlägt die Münze.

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
