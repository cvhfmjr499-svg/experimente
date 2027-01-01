# Ruhiger Edit, 81 BPM

Alle 1,48 s wechseln sich Kick und Snare ab, auf jedem Schlag kommt eine neue Szene in Zeitlupe (72 %). 1620x1080, 30 Bilder/s, 18,3 s.

- `plan.py`: gemessene Schläge und Bildbereiche der Clips
- `einzig.py`: sucht die echten Quellbilder und lässt doppelte aus
- `edit.py`: Farblook, Übergänge, rotes Zeichen über dem Wasser und am Ende auf Schwarz (`MODNET` = Pfad zum Freistell-Modell)
- `ton.py`: Sound mit Ausklang, Effekte rund 26 dB darunter, Kamera-Klick einzeln begrenzt (`SFX` = Ordner mit den Geräuschen)

Kein Text, weil der Sound rein instrumental ist. Der Kamera-Klick sitzt auf dem kleinen Kick vor dem Schlag. Die übrigen Bausteine (`fx.py`, `flow.py`, `sauber.py`, `schrift.py`) liegen in den anderen Ordnern von `takt-edit`. Clips und Sound sind nicht im Repo.

- `cover.py`: Cover in 9:16 und 3:2 aus einem hochgerechneten Einzelbild `gross.png` (`TITEL` = Text darunter)
