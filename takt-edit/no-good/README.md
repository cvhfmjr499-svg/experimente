# No Good

Edit in 4:3 (1440x1080, 30 Bilder/s, 18,7 s) mit 19 Szenen, beim Export mit rotem Rand (40 Pixel, #CC0426) auf insgesamt 1520x1140, also wieder 4:3. In `fx.py` dafür `W,H=1440,1080` setzen. Die Schnitte liegen auf den Trommelschlägen, die gesungenen Wörter schreiben sich selbst.

- `plan.py`: Szenen, Schläge und Wortzeiten
- `schrift.py`: Handschrift, die sich selbst schreibt (auch im `../baukasten`)
- `edit.py`: Bild, Farblook und Übergänge (braucht `fx.py`, `sauber.py`, `flow.py` und `A2.png`)
- `ton.py`: Sound, leise Effekte, Stiftkratzen zu jedem Wort und Ausklang (`ARBEIT` = Arbeitsordner mit den Klängen)
- `einzig.py`: lässt doppelte Quellbilder aus, damit nichts ruckelt

Clips, Klänge und Sound liegen absichtlich nicht hier.
