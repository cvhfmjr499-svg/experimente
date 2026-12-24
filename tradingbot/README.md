# Krypto-Trendbot (nur Spielgeld)

Handelt Bitcoin und Ethereum mit echten Binance-Kursen und 10.000 USDT Spielgeld.
Er braucht kein Konto, keinen Schlüssel und keine Zusatzpakete, nur Python 3.9 oder neuer.
Code für echte Aufträge gibt es nicht.

```bash
python3 bot.py run       # einmal prüfen und ggf. handeln
python3 bot.py loop      # dauerhaft laufen lassen, handelt einmal am Tag
python3 bot.py status    # Kontostand der letzten Prüfung
python3 bot.py backtest  # Strategie an alten Kursen testen
python3 bot.py reset     # von vorn anfangen
python3 test_bot.py      # Tests
```

## Regeln

- **Kaufen**, wenn der Tagesschluss mehr als 2 % über dem Durchschnitt der letzten 100 Tage liegt.
- **Verkaufen**, wenn er mehr als 2 % darunter liegt.
- **Größe:** höchstens die Hälfte des Kontos je Coin, weniger bei starken Schwankungen. Kein Kredit.
- **Kosten:** je Auftrag 0,1 % Gebühr und 0,05 % schlechterer Kurs.
- **Notbremse:** 40 % unter dem Höchststand verkauft der Bot alles und stoppt bis zum `reset`.
  Geprüft wird nur einmal am Tag, der Verlust kann also auch größer werden.
- **Kein Handel** bei fehlenden, veralteten oder unplausiblen Kursen.

Alle Einstellungen stehen oben in `bot.py`. Der Spielstand liegt in `data/`.

## Backtest (Stand 23.12.2026)

| | Bot | Kaufen und Halten |
|---|---|---|
| 03/2018 bis 2023 | +619 %, größter Einbruch 34 % | +215 %, größter Einbruch 81 % |
| 2024 bis 12/2026 (Endprüfung) | +87 %, größter Einbruch 26 % | −11 %, größter Einbruch 68 % |

Schwächen:

- 2018, 2022 und 2026 waren Verlustjahre. 2020, 2021, 2023 und 2024 war Halten besser.
- Im ersten Zeitraum waren 23 von 31 Geschäften im Minus. Wenige große Gewinne tragen das Ergebnis.
- Von 15 getesteten Varianten löste bei 7 die Notbremse aus. Der Vorsprung hängt also auch an den Einstellungen.
- Zufällig verschobene Signale waren in der Endprüfung in 6 % der Fälle mindestens so gut (Sharpe). Glück ist nicht ausgeschlossen.
- Bitcoin und Ethereum sind im Rückblick die Gewinner. Das schönt jeden Test mit ihnen.
- Steuern sind nicht eingerechnet.

Keine Anlageberatung. Vergangene Ergebnisse sagen die Zukunft nicht voraus.
