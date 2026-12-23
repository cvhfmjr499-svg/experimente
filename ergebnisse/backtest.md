# Backtest 01.10.2018 bis 22.12.2026

Coins: BTC, ETH, BNB, XRP, ADA, LTC. Gebühr 0.10% und Slippage 0.10% je Order. Zinsen auf ungenutztes Geld, Steuern: nicht enthalten.

| | Gesamt | Pro Jahr | Größter Einbruch | Sharpe |
|---|---|---|---|---|
| **Bot (Regel ohne Not-Aus)** | +876% | +31.9% | -37% | 1.10 |
| Bot mit Not-Aus | +873% | +31.9% | -37% | 1.14 |
| Alle Coins halten | +962% | +33.3% | -74% | 0.77 |
| Nur BTC halten | +627% | +27.3% | -77% | 0.70 |
| Halten, aber nur 27% investiert (wie Bot) | +189% | +13.8% | -28% | 0.77 |

Trades: 185, Trefferquote 38%, Ø Gewinn +88.3%, Ø Verlust -9.6%, Gewinn/Verlust-Verhältnis (Profit-Faktor) 3.01.
Not-Aus bei 25% Einbruch: verkauft am 2021-05-20, 2023-07-25. Danach 30 Tage Pause. Die 5 besten Trades machen 55% des Gesamtgewinns aus.

## Jahr für Jahr

| Jahr | Bot | Alle Coins halten |
|---|---|---|
| 2018 | -3.7% | -44.7% |
| 2019 | +32.3% | +33.4% |
| 2020 | +85.2% | +258.7% |
| 2021 | +167.8% | +488.4% |
| 2022 | -11.4% | -60.4% |
| 2023 | +22.7% | +53.5% |
| 2024 | +28.5% | +101.2% |
| 2025 | +13.3% | +6.0% |
| 2026 | -2.5% | -47.4% |

## Stresstests

| | Gesamt | Pro Jahr | Größter Einbruch | Sharpe |
|---|---|---|---|---|
| Kosten x2 | +819% | +31.0% | -38% | 1.08 |
| Kosten x4 | +721% | +29.2% | -40% | 1.03 |
| Nur Absturz-Coins (NEO, EOS) | +1% | +0.1% | -17% | 0.05 |

27 andere Einstellungen: Sharpe 0.63 bis 1.20 (Mitte 0.83), 27 von 27 mit Gewinn.

## Walk-Forward

Jedes Jahr wird die beste Einstellung nur aus den drei Kalenderjahren davor gewählt. So zeigt sich, ob Optimieren auf neuen Daten etwas bringt.

| Jahr | gewählt (schnell/langsam/Stop) | Ergebnis |
|---|---|---|
| 2021 | 10/50/2 | +239.3% |
| 2022 | 10/50/2 | -15.7% |
| 2023 | 10/50/2 | +28.0% |
| 2024 | 10/50/3 | +39.5% |
| 2025 | 10/50/3 | +11.4% |
| 2026 | 10/50/3 | -3.0% |

| | Gesamt | Pro Jahr | Größter Einbruch | Sharpe |
|---|---|---|---|---|
| Walk-Forward | +450% | +33.0% | -41% | 0.98 |
| Feste Regel, gleicher Zeitraum | +312% | +26.8% | -37% | 0.95 |
| Alle Coins halten, gleicher Zeitraum | +300% | +26.1% | -74% | 0.68 |
