# Langsamer Edit aus einem einzigen Clip, 74 BPM

18 Szenen aus demselben Clip, jeder Schnitt auf Kick oder Snare (alle 0,81 s), Zeitlupe höchstens 78 %. 1620x1080, 30 Bilder/s, 18,2 s.

- `plan.py`: gemessene Schläge, Bildbereiche, Wortzeiten aus `worte.json` (`[[[Wort, Zeit], ...], Ende]` je Zeile, liegt nicht im Repo)
- `einzig.py`: sucht die echten Quellbilder und lässt doppelte aus
- `edit.py`: Farblook, Übergänge, Handschrift. `HALT` gleicht aus, wenn die Kamera im Clip zurückfährt (`MODNET` = Pfad zum Freistell-Modell)
- `ton.py`: Sound mit Ausklang, Effekte rund 25 dB darunter (`SFX` = Ordner mit den Geräuschen)

Clip und Sound sind nicht im Repo.
