# Pashanim-Edit

Baukasten für einen Edit nach neun Referenz-Edits (16:9, 1920x1080), gemischt mit den Flow-Style-Übergängen.

- `plan_test.py`: Stilprobe. Für den echten Edit kopieren und `SONG`, `START`, `BPM`, `FPS` und `SZENEN` setzen (`ab` = Schlag)
- `plan_liegen_bleiben.py`: der Edit zu „liegen bleiben freestyle“, 8 Takte bei 102 bpm. `TEXTE` enthält jedes gesungene Wort mit Start und Ende in Sekunden, dazu Schrift, Breite, Höhe und ob es hinter der Person steht
- `grafik.py`: eigene Grafik-Szenen (Chat, Wecker, U-Bahn-Linie, Kontrollzettel, Player) und Text mit Zeiten. Schriften kommen aus dem Ordner in `SCHRIFTEN`
- `schnitt.py`: rendert einen Plan. `python3 schnitt.py plan.py vorschau.jpg` zeigt je Szene drei Bilder, mit `.mp4` kommt das Video. Fertige Szenen werden zwischengespeichert
- `looks.py`: Riesenschrift hinter der Person, Namensteppich, Farbplakat, Stempel, Fischauge, Super-8, Player-Kachel, breites Wort, Schlusszeichen
- `uebergaenge.py`: Übergänge aus den früheren Edits
- `klang.py`: Song und leise Effekte, 18 dB Abstand. `EFFEKTE=False` im Plan lässt nur den Song laufen
- `beat.py`: misst Tempo und ersten Schlag eines Songs

Clips, Song, gekaufte oder private Schriften und das Freistell-Modell (`u2net_human_seg.onnx` von rembg) liegen nicht hier. Schrift: Archivo (OFL, siehe `OFL.txt`).
Pakete: numpy, opencv-python-headless, pillow, onnxruntime, dazu ffmpeg.
