# Cool like the ocean

Mode- und Natur-Edit im Hochformat (19,2 s, 1080x1920, 30 Bilder/s) auf denselben Song mit 146 BPM wie „Heimkehr".
Nur echte Videoclips, keine Fotos.

Farbregel: Mode ist schwarz-weiß. Farbe haben nur das Meer (blau), Feuer und Sonne (orange) und der Name あ (rot).

| Liedzeile | Bild |
|---|---|
| Cool like the ocean | Model vor Wellen, Strand, unter Wasser, Segelboot |
| Burned like a summer home | Streichholz zündet genau auf „Burned", Feuer, Kamin auf „Home", Sonnenuntergang |
| Fooled by the notion | gespiegeltes Model, Wolken, Pinsel, dann der Name im Rauch |

1. `python3 clips_holen.py` holt die Clips nach `cl_/` (liegen nicht im Repo).
2. Den Sound als `song.wav` in diesen Ordner legen (liegt nicht im Repo).
3. Freisteller: `isnet-general-use.onnx` von https://github.com/danielgatis/rembg/releases als `mod/isnet.onnx` ablegen, `mkdir -p ma fr`, dann
   `python3 maske.py 765 $(seq 766 2 816; seq 1172 2 1210; seq 962 2 1016; seq 1218 2 1244)`
4. Effekte mit earshot nach `sfx/` rechnen (`klaenge.txt`, siehe `../heimkehr/README.md`), dazu `earshot make "campfire crackling, close, 4 seconds" -o feuer.wav`.
5. `python3 sfx.py` mischt den Ton. Ab 15,4 s werden Song und Effekte zusammen leiser (`ausklang`).
6. `python3 edit.py 0 576` rendert die Bilder, `bash enc.sh` macht das Video mit Ton.

In `edit.py`: `S` = Szenen, `U` = Übergänge, `OF` = Ein-Bild-Effekte, `ZEILEN` = Liedtext, `NAME` = wo あ aufblitzt. `A2.png` ist die Form des Namens aus dem eigenen Video.

## Quellen
- ISO Republic, isorepublic.com, CC0: Modefilm, Unterwasser, Strandpaar (Drohne und Abend), Bahnhof, Oldtimer, Rückenansicht, Holzfeuer, Kalligrafie
- Dareful, dareful.com, CC BY 4.0: Felsen, Brandung, Segelboot, Kamin, Mond, Wolkenflug
- Mário J.R. Matos, archive.org, CC BY 4.0: Glas und Krawatte, Hände mit Ringen
- Jeffrey Beach (Beachfront Productions), archive.org, CC BY 3.0: Streichholz, goldene Wellen, Rauch

Alle Clips wurden geschnitten, umgefärbt und mit Effekten bearbeitet.

Text für die Videobeschreibung:

> Clips: Dareful, Mário J.R. Matos (CC BY 4.0), Jeffrey Beach / Beachfront (CC BY 3.0), ISO Republic. Edited.
