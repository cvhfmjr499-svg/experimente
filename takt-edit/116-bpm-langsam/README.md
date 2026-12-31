# 116 BPM, langsam

Ruhiger Edit in 3:2 (2160x1440, 30 Bilder/s, 21,3 s) mit nur 10 Szenen. Alle 2,08 s kommt ein kräftiger Schlag, und genau dort wechselt das Bild. Bausteine `fx.py`, `sync.py` und `pruef.py` liegen in `../145-bpm`.

- `TEMPO=.72`: alle Szenen laufen in Zeitlupe, Zwischenbilder kommen aus der gemessenen Bewegung. Am Schnitt etwas schneller, in der Mitte ruhig.
- Der gesungene Text als Handschrift, immer an derselben Stelle unten in der Mitte. Eine Zeile ist weg, bevor die nächste anfängt. Die gemessenen Einsätze der Wörter kommen aus `worte.json` (liegt wegen des Songtextes nicht hier, Aufbau steht in `plan.py`). Der Stift fängt früher an, damit das Wort fertig dasteht, wenn es gesungen wird. `wort_pruefen.py` misst das am fertigen Video nach.
- Dunklerer Look mit weniger Gelb als in den anderen Edits.
- `ton.py`: Effekte rund 19 dB unter dem Song, Ausklang mit Nachhall, bevor der Sound von vorne anfängt.

Clips, Klänge und Sound liegen absichtlich nicht hier.
- `cover.py`: Cover in 9:16 und 3:2 (`TITEL` = Schriftzug, `MODNET` = Pfad zum Freistell-Modell). Ein Straßenschild im Hintergrund wird mit der Wand aufgefüllt.
