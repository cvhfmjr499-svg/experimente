# DARK ENLIGHTENMENT (slowed), KASHMYR: Takt für Takt

Gemessen an der Bildschirmaufnahme des Nutzers (30,4 s). Der Song selbst liegt nicht im Repo. Alle Schläge stehen in `takt.json`.

- 140 BPM, 1 Schlag = 0,4286 s = 10,29 Bilder bei 24 fps. Schnittbild immer aus der Schlagnummer rechnen, nie 10 Bilder aufaddieren.
- Intro: 32 Schläge (8 Takte), der letzte Schlag davor (14,2 s bis 14,6 s) ist Stille. Im Intro ist kaum ein Schlag zu hören.
- Drop bei 14,607 s. Danach Schleife von 16 Schlägen (6,857 s).
- In jeder Runde: stark auf 1, 3, 6, 7, 14. Bass weg oder deutlich leiser auf 4, 5 und 16.

## t4ctix, gemessen an 11 Videos

- In 7 von 11 Videos 0,70 bis 0,90 Bildwechsel pro Schlag, der häufigste Abstand ist genau 1 Schlag.
- Der Bildwechsel liegt auf dem Kick: der Ton kommt 0 bis 30 ms danach. In 7 von 11 Videos kommt der erste Wechsel bei 0,42 s.
- Nach dem letzten Wechsel in allen 11 Videos rund 3,7 s Schluss mit leisem Ausklang.
- Ein Video mit unserem alten Song (Matryoshka II) startet bei 11,25 s im Lied.

## Altes Raster war falsch

Bei Matryoshka II liegt der Kick bei 0,101 s + k * 0,4138 s. `BEAT_0 = 0.3388` in `epstein-video/build.py` und `clavicular-video/build.py` schneidet rund 0,18 s zu früh.
Neue Videos nicht mit diesem Wert bauen. `clavicular-aura` (Version 1 bis 4) liegt richtig.
