# 145 BPM

Edit in 3:2 (2160x1440, 30 Bilder/s, 17,6 s) mit 22 Szenen aus 4K-Quellen. Die Schnitte liegen auf den Schlägen, kein Text, nur das rote Zeichen.

- `plan.py`: Szenen und Schläge
- `edit.py`: Bild, Farblook und Übergänge (braucht `sauber.py`, `flow.py`, `schrift.py` und `A2.png`)
- `fx.py`: Grundeffekte in der höheren Auflösung, feineres Korn
- `einzig.py`: lässt doppelte Quellbilder aus, damit nichts ruckelt
- `ton.py`: Sound und leise Effekte (`ARBEIT` = Arbeitsordner mit den Klängen)
- `sync.py`: misst, ob das neue Bild genau auf dem Schlag klar dasteht
- `pruef.py`: prüft Bildzahl, Standbilder, Bewegung, Blitze pro Sekunde und Tonversatz

Damit es scharf bleibt: Slow Shutter wirkt nur direkt an den Schnitten, danach wird leicht nachgeschärft.

Damit es auf dem Beat sitzt: Der Übergang beginnt vor dem Schlag (`FRUEH`), das Bild landet auf dem Schlag. Der Kameraklick liegt eine Achtel davor. Die Effekte werden an jedem Schnitt einzeln gegen den Song begrenzt, auch in den leisen Lücken.

Clips, Klänge und Sound liegen absichtlich nicht hier.
