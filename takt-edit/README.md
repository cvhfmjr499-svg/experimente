# Takt-Edit

Fashion-Edit, 3:2 (1620x1080, 30 Bilder/s, 14,8 s), jeder Schnitt liegt auf dem Schlag des Songs.

- `plan.py`: welche Szene auf welchem Schlag beginnt (Raster: 0,5322 s)
- `scharf.py`: Szenen hochrechnen
- `edit.py`: Bild, Farblook, Übergänge, rotes Zeichen (braucht `fx.py`, `uebergaenge.py` und `A2.png` aus `../mode-edit`)
- `cover.py`: Cover in 3:2 und 9:16 aus einem Bild des Edits
- `ref.py`: die sechs Übergänge nach den Referenzen (reissen, flick, flacker, stotter, leck, dunkel), rund 0,3 s lang und über beide Szenen, Bewegung immer gerade (links, rechts, hoch, runter), nie schräg
- `ton.py`: Song, leise Effekte und Ausklang
- `sync.py`: misst, ob jeder Klang auf Bild und Schlag sitzt
- `takt.py`: misst am fertigen Video, wie weit die Schnitte vom Schlag weg sind

Clips und Song liegen absichtlich nicht hier. Die Pfade in den Dateien zeigen auf den Arbeitsordner.
