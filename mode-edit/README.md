# Cool like the ocean, Mode-Version

Mode-Edit im Format 3:2 (1620x1080, 19,2 s, 30 Bilder/s) auf denselben Song wie „Heimkehr" (146 BPM). Schnitte und Ton liegen auf demselben Raster wie in `../ozean-edit/`.

| Liedzeile | Bild |
|---|---|
| Drop | Lederschuh tritt auf |
| Cool like the ocean | Fenster zum Meer, Mann im Anzug, Wellen, Balkon mit Bergen |
| Burned like a summer home | Streichholz, Paar im Laternenlicht, Wein und Kerzen, bei „Home" kommt der Mann in die Villa |
| Fooled by the notion | Mann vor dem Spiegel, Mantel und Schatten, die Aufzugtür geht zu, dann der Name im Rauch |

Farben: kühl beim Meer, golden beim Feuer, am Ende schwarz-weiß. Rot bleibt rot.

## Übergänge nach den Tutorials (in `edit.py`)
- `wirbel`: das neue Bild kommt durch kreisende Streifen, beide Bilder drehen sich mit
- `form`: eine Figur verbiegt sich in etwa vier Bildern in die nächste
- `geist`: die Person leuchtet kurz weiß und zieht Spuren
- `hinein`: Zoom in den hellsten Punkt, bis alles weiß ist, das nächste Bild kommt aus einem Licht heraus
- `drall`: Drehung und Linsenwölbung
- `zwischen`: weiche Zeitlupe durch gemessene Bewegung zwischen zwei Bildern

## Bauen
1. Clips als `k/NAME.mp4` ablegen (Namen siehe `S` und `E` in `edit.py`). Sie liegen nicht im Repo, weil es öffentlich ist, sondern in der privaten Clip-Sammlung.
2. `ROC`, `MAT` und `RAU` mit `../ozean-edit/clips_holen.py` nach `cl_/` holen.
3. `realesr-general-x4v3.pth` (Real-ESRGAN, github.com/xinntao/Real-ESRGAN, Release v0.2.5.0) nach `sr/`, `isnet-general-use.onnx` (github.com/danielgatis/rembg, Release v0.0.0) als `mod/isnet.onnx`. Dann `mkdir -p ma fr` und `python3 schaerfen.py`.
4. Song als `song.wav`, Effekte nach `sfx/` und `feuer.wav` wie in `../ozean-edit/README.md`, dann `python3 sfx.py`.
5. `python3 edit.py 0 576` und `bash enc.sh`.

Freie Zusatzclips: Wellen von Dareful (CC BY 4.0), Streichholz und Rauch von Jeffrey Beach / Beachfront Productions (CC BY 3.0), bearbeitet.
