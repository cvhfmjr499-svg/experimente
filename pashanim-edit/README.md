# Pashanim-Edit

Baukasten für einen Edit nach neun Referenz-Edits (16:9, 1920x1080), gemischt mit den Flow-Style-Übergängen.

- `plan_test.py`: Stilprobe. Für den echten Edit kopieren und `SONG`, `START`, `BPM`, `FPS` und `SZENEN` setzen (`ab` = Schlag)
- `plan_liegen_bleiben.py`: der Edit zu „liegen bleiben freestyle“, 8 Takte bei 102 bpm, nur harte Schnitte und nur der Song. Die Wortzeiten kommen aus `zeiten.json`, gemessen an der getrennten Stimme
- `grafik.py`: eigene Grafik-Szenen (Chat, Wecker, U-Bahn-Linie, Kontrollzettel, Player) und Text mit Zeiten. Schriften kommen aus dem Ordner in `SCHRIFTEN`
- `schnitt.py`: rendert einen Plan. `python3 schnitt.py plan.py vorschau.jpg` zeigt je Szene drei Bilder, mit `.mp4` kommt das Video. Fertige Szenen werden zwischengespeichert
- `looks.py`: Riesenschrift hinter der Person, Namensteppich, Farbplakat, Stempel, Fischauge, Super-8, Player-Kachel, breites Wort, Schlusszeichen
- `uebergaenge.py`: Übergänge aus den früheren Edits
- `klang.py`: Song und leise Effekte, 18 dB Abstand. `EFFEKTE=False` im Plan lässt nur den Song laufen
- `beat.py`: misst Tempo und ersten Schlag eines Songs

Clips, Song, gekaufte oder private Schriften und das Freistell-Modell (`u2net_human_seg.onnx` von rembg) liegen nicht hier. Schrift: Archivo (OFL, siehe `OFL.txt`).
Pakete: numpy, opencv-python-headless, pillow, onnxruntime, dazu ffmpeg.

## Cover

`python3 cover.py plan_liegen_bleiben.py ausgabe/cover_liegen_bleiben.png` baut das Cover aus einem Bild des Musikvideos. Mit `hoch` am Ende kommt das Cover für TikTok (1080x1920).

## Text, Schrift und Outro

- **Bewegungsunschärfe:** Neuer Text wird über die Belichtungszeit eines Bildes gemittelt (`grafik.text`, `lage`, `weich`). Hohe Wörter kommen von unten, flache von der Seite. Die Clips selbst bleiben unverändert.
- **Eine Hauptschrift:** Alles in `V`, nur anders gestreckt. `N` gibt es nur auf Karten und Schildern.
- **Outro:** Ab `SONG_ENDE` läuft der Song ohne Stimme weiter (`BEAT` = Datei ohne Gesang im Ordner `MATERIAL`, `BEAT_AB` = ihre Startzeit im Musikvideo).

## Zweiter Song: chanel charmant

**Fassung im Stil vom ersten Edit (die gewünschte):** große Wörter hinter der Person, Farbposter, alles aus dem Musikvideo. Einziges Bild ist der Anruf mit dem Namen (`obj/handy.png`).

- `plan_chanel_charmant_mix.py`: neueste Fassung. Mischung aus unserem Stil und Tricks aus seinen eigenen Musikvideos: `teile` (geteiltes Bild), `spiegel`, Text-Art `unscharf` (Wort-Stapel, Buchstaben einzeln aus der Unschärfe). Etwa jede zweite Szene aus dem neuen Musikvideo (MV), der Rest liegt in `MATERIAL/pv/`. Text startet 1 bis 2 Bilder vor dem Wort, damit er lesbar ist, wenn es gesprochen wird
- `plan_chanel_charmant_text.py`: `MATERIAL=ordner SCHRIFTEN=ordner NAME_IM_VIDEO=... python3 schnitt.py plan_chanel_charmant_text.py ausgabe/ziel.mp4` (Ziel `.jpg` = Vorschaubogen)
- Fotos als Szene: `clip='B:name'`. Hintergrund und Person zoomen verschieden schnell, das Wort steht dazwischen.

**Erste Fassung:** zu jedem Wort ein Bild, nur harte Schnitte, kein Text.

- `plan_chanel_charmant.py`: Wortzeit, Bild, Ausschnitt
- `grafik_chanel.js`: eigene Grafiken (Schalter, Anruf, Schild, Notiz). `F=schriftordner NAME_IM_VIDEO=... node grafik_chanel.js` im Ordner `eig/`
- `bilder_schnitt.py`: `MATERIAL=ordner python3 bilder_schnitt.py plan_chanel_charmant.py ausgabe/ziel.mp4 --blatt blatt.jpg`

Fotos, Song und Name liegen nicht im Repo.
