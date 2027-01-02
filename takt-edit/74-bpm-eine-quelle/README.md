# Langsamer Edit aus einem einzigen Clip, 74 BPM

10 Szenen aus demselben Clip, ein Schnitt auf jedem zweiten Schlag (alle 1,6 s), Zeitlupe 34 bis 50 %, am Anfang nur ein sichtbarer Übergang. 1620x1080, 30 Bilder/s, 18,2 s.

- `plan.py`: gemessene Schläge, Bildbereiche, Wortzeiten aus `worte.json` (`[[[Wort, Zeit], ...], Ende]` je Zeile, liegt nicht im Repo)
- `einzig.py`: sucht die echten Quellbilder und lässt doppelte aus
- `hochrechnen.py 0..3`, dann `beruhigen.py 0..3`: Quelle (736x414) auf 2208x1242, danach gegen Flimmern geglättet. Modell 4xNomosWebPhoto_RealPLKSR von Philip Hofmann, CC BY 4.0
- `edit.py`: Farblook, Übergänge, Handschrift. `HALT` gleicht aus, wenn die Kamera im Clip zurückfährt (`MODNET` = Pfad zum Freistell-Modell)
- Zwischenbilder für die Zeitlupe kommen aus RIFE 4.9 (`rife49.onnx` neben `edit.py`, MIT). Eigenes Verzerren verbog Arme, sobald dahinter etwas schnell vorbeifuhr. `OHNE` = Szenen ohne zusätzliches Verwischen, `WEICH` = Szenen mit weniger Schärfe (Wellen, Gitter)
- `ton.py`: Sound mit Ausklang, Effekte rund 25 dB darunter (`SFX` = Ordner mit den Geräuschen)

Clip und Sound sind nicht im Repo.

Für ein klares Bild: kaum Korn (.006), keine Weichzeichnung im Filmlook, wenig Schein, Lichter nicht ausreißen lassen.
