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

Der Not-Aus verkauft alles, wenn das Konto 25 % unter seinem Höchststand liegt. Danach macht der Bot
30 Tage Pause (`not_aus_pause`). Der Höchststand zählt dann neu, es kann also mehrmals 25 % nach unten gehen.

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
Der Live-Modus im Chart holt Kurse direkt von Binance. Das geht auf GitHub Pages
(Settings, Pages, Branch `claude/zen-gates-nidui3`, Ordner `/ (root)`): https://cvhfmjr499-svg.github.io/experimente/app/
Die Wolke im Live-Chart rechnet der Browser. `python -m quantbot.prognose_live` prüft dieselbe Regel mit alten Kursen
(sechs Coins, 3.000 Fälle je Takt): In das 80-%-Band fielen 82 bis 84 %, die Chancen lagen meist 0 bis 7 Punkte daneben, eher zu hoch.
Der Bot selbst handelt weiter nur nach Tageskursen.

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
  die Uhrzeiten, zu denen Bitcoin am stärksten schwankt, 10.000 gemischte Jahre (17 % mit Verlust) und eine Trading-Prüfung wie bei Prop-Firmen.
- `quantbot/lernen.py`: Lasso, Random Forest, Gradient Boosting, K-Means und Kalman-Filter sagen die Richtung
  für 14 Tage voraus. 46 bis 51 % richtig, keines schlägt die Münze.

## Was der Bot übernommen hat (23.12.2026)

Kandidaten und Bedingungen standen vor dem Test fest. Die alten Kurse waren aber schon bekannt.

| Idee | Ergebnis | Entscheidung |
|---|---|---|
| Not-Aus: 30 Tage Pause statt für immer Schluss | Sharpe 1,14 statt 1,05, größter Einbruch 37 % statt 29 % | übernommen |
| Neun Einstellungen stimmen ab | Sharpe seit 2023 0,40 statt 0,78, größter Einbruch 51 % statt 37 % | abgelehnt |
| Lernverfahren für die Richtung | nicht besser als eine Münze | abgelehnt |
| Einsatz nach Verlust verdoppeln | Konto leer | abgelehnt |

## Ergebnis und Grenzen

![Backtest](ergebnisse/backtest.png)

Alle Zahlen: [ergebnisse/backtest.md](ergebnisse/backtest.md)

- Der Bot hat etwas **weniger** verdient als einfaches Halten, aber mit etwa halb so großem Einbruch.
- Über die Hälfte des Gewinns stammt aus 5 von 185 Trades, vier davon aus dem Boom 2020/21.
- Die Coins sind aus heutiger Sicht gewählt, also bekannte Überlebende. Mit NEO und EOS blieb praktisch kein Gewinn.
- Der Not-Aus löste im Backtest im Mai 2021 und im Juli 2023 aus. Die Hauptzahlen gelten ohne ihn.
- Die 25 % gelten nur beim Kauf. Steigt ein Coin stark, wird sein Anteil größer.
- Kurslücken können mehr als 1 % kosten.

Lernprojekt, keine Anlageberatung.

## Regeln für den Abwärtstrend (23.12.2026)

`python -m quantbot.abtrend` testet acht Ideen mit vorher festgelegten Prüfpunkten (März 2020 bis November 2026, nach Kosten,
Leerverkäufe mit echten Futures-Kursen und Funding). „Im Abtrend“ heißt: Bitcoins 20-Tage-Schnitt liegt unter dem 50-Tage-Schnitt.

| Idee | Pro Jahr | Im Abtrend, pro Jahr | Alle Prüfungen bestanden |
|---|---|---|---|
| Leerverkauf im Abwärtstrend | +3,3 % | +10,5 % | nein |
| Funding einsammeln | +9,4 % | +2,0 % | ja |
| Bitcoin kaufen, andere leerverkaufen | +2,2 % | +6,6 % | nein |
| Leerverkauf beim 20-Tage-Tief | −1,6 % | −1,8 % | nein |
| Leerverkauf nach kurzem Anstieg | −3,2 % | −5,8 % | nein |
| Kauf nach Crash-Tag, 5 Tage | −3,3 % | −6,8 % | nein |
| Kauf nach kurzem Ausverkauf | −4,1 % | −8,1 % | nein |
| Starke kaufen, schwache leerverkaufen | −9,9 % | −20,5 % | nein |

Funding verdient fast nur in guten Zeiten. Nur mit dem freien Geld des Bots bleiben etwa 2,6 % im Jahr. Der Leerverkauf gewann
2022 (+21 %) und 2026 (+18 %), verlor aber 2023 (−11 %) und 2024 (−5 %). Die Regeln des Bots wurden deshalb nicht geändert.
