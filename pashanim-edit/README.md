# Pashanim-Edit

Baukasten für einen Edit nach neun Referenz-Edits (16:9, 1920x1080), gemischt mit den Flow-Style-Übergängen.

- `plan_test.py`: Stilprobe. Für den echten Edit kopieren und `SONG`, `START`, `BPM`, `FPS` und `SZENEN` setzen (`ab` = Schlag)
- `schnitt.py`: rendert einen Plan. `python3 schnitt.py plan.py vorschau.jpg` zeigt je Szene drei Bilder, mit `.mp4` kommt das Video. Fertige Szenen werden zwischengespeichert
- `looks.py`: Riesenschrift hinter der Person, Namensteppich, Farbplakat, Stempel, Fischauge, Super-8, Player-Kachel, breites Wort, Schlusszeichen
- `uebergaenge.py`: Übergänge aus den früheren Edits
- `klang.py`: Song und leise Effekte, 18 dB Abstand
- `beat.py`: misst Tempo und ersten Schlag eines Songs

Clips, Song und das Freistell-Modell (`u2net_human_seg.onnx` von rembg) liegen nicht hier. Schrift: Archivo (OFL, siehe `OFL.txt`).
Pakete: numpy, opencv-python-headless, pillow, onnxruntime, dazu ffmpeg.
