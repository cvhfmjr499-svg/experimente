# Film-Edit-Baukasten

Macht den Edit (551 Bilder, 20 fps, 27,55 s, 1920x810) mit allen Effekten: Weißblitze, Whip-Blur, Radial-Blur, Doppelbelichtung, Bild-im-Kopf, Pixel-Sorter, Tiefen-Blitz, Lichtmalerei, Optical Flares, Shakes auf den Schlag, Film-Korn, Farblook, Flacker-Text.

## So machst du dein eigenes Video

1. Clip oder Foto in `meine_clips/` legen und nach der Szene benennen, z. B. `D.mp4` oder `D.jpg`. Alles, was du nicht ersetzt, bleibt wie es ist.
2. Den Sound als `lied.mp3` in diesen Ordner legen (Schnitte passen auf die ersten 27,55 s des Original-Sounds).
3. `python3 machen.py` starten. Das Ergebnis heißt `fertig.mp4`.

Braucht `ffmpeg` und `pip install opencv-python-headless numpy pillow`. Oder du schickst Claude deine Clips und sagst „ersetze Szene D“.

Aus einem Foto wird automatisch eine bewegte Einstellung. Für echte Tiefe dabei: `pip install onnxruntime` und das Modell einmal laden: `curl -L -o modell.onnx https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx` (99 MB). Ohne Modell gibt es eine einfache Kamerafahrt.

Querformat filmen, 2 bis 3 Sekunden pro Szene reichen. Farblook und Korn kommen automatisch.

## Szenen

| Datei | Zeit | Was gut passt |
|---|---|---|
| A, A2 | 0,0 s / 27,0 s | Landschaft, Hügel, Wald (Anfang und Ende gleich) |
| B | 0,8 s | Gesicht ganz nah, Cap, ernster Blick |
| EY | 2,2 s | ein Auge ganz nah (blendet über D) |
| C | 1,7 s | Schienen oder Straße |
| D | 2,1 s | Person von hinten vor Landschaft (erscheint bei 11,9 s auch im Kopf von O) |
| E | 3,0 s | Felsen, Schlucht |
| F | 3,9 s | Ruine, altes Gebäude |
| G | 4,7 s | Porträt im Grünen |
| H | 5,3 s | Hände, Buch, Karte |
| I | 6,1 s | Silhouette gegen hellen Himmel |
| J | 6,8 s | einzelner Baum oder Palme vor hellem Himmel |
| K1, K2, K3 | 6,9 / 7,4 / 7,8 s | Personen für die Doppelbelichtung über J |
| L, L2 | 8,6 s / 25,7 s | Zug, Straße, Tal |
| m187 bis m194 | 9,3 s | acht Einzelbilder für das Schnellfeuer |
| M | 9,7 s | Person sitzt oder steht vor weitem Blick |
| N | 10,5 s | Person seitlich in Landschaft |
| O | 11,0 s | Kopf mit Cap vor hellem Himmel, Kopf füllt die Bildmitte |
| P, Q | 13,0 / 13,9 s | See, Boot, Berg |
| R | 15,1 s | Straße bei Nacht |
| S | 16,0 s | Tier oder Wald im Gegenlicht |
| T, U | 16,6 / 17,1 s | Person von hinten, danach Gesicht |
| V | 17,5 s | Tal oder Berge (Sonne kommt als Effekt dazu) |
| W | 18,4 s | weiter Blick über Wald oder Stadt |
| X | 19,2 s | zwei Freunde von hinten |
| Y | 19,9 s | Person auf einem Hügel |
| Z | 20,3 s | Bach, Steine |
| AA | 20,8 s | Füße im Laub |
| BB, BZ | 21,5 / 22,4 s | Person mit Rucksack |
| CC | 22,5 s | Park, Bäume |
| DD | 23,2 s | Kirche, altes Gebäude |
| EE | 24,1 s | Dorfweg |
| P1, P2, P3 | 24,5 / 24,9 / 25,2 s | drei Bäume oder Palmen, P3 bei Sonnenuntergang |

**Feineinstellung** in `szenen.json`: bei der Szene `"eigener": {"start": 2.5, "tempo": 1, "zoom": 1.2, "x": 0.5, "y": 0.4}` ergänzen. `start` ist die Sekunde im Clip, `x` und `y` sind die Bildmitte (0 bis 1).

## Die Effekte (`fx.py`) und ihr Name in After Effects

| Baustein | After Effects | Wofür |
|---|---|---|
| `dirblur` | Directional Blur | Kamera-Wischer am Anfang und Ende einer Szene („Flick“) |
| `radial` | Radial Blur / CC Radial Fast Blur | Zoom-Blitz, die Mitte bleibt scharf |
| `sortieren` | Pixel Sorter | Glitch für genau ein Bild |
| `zug` | CC Scale Wipe / Pixel Stretch | Motiv wird in Linien lang gezogen |
| `minimax` | Minimax | helle Flecken wachsen, für ein Bild |
| `tk` in `build.py` | Depth Scanner | grauer Tiefen-Blitz, Kopf freistellen |
| `flare` | Optical Flares | Sonne mit Strahlen und Linsenflecken |
| `lichtmalen` | langsamer Verschluss (1/8 s) | geschwungene Lichtspuren |
| `lf` in `build.py` | S_HotSpots + Blur | Aufblende, helle Stellen zuerst |
| `beben` | S_Shake | Wackeln auf den Schlag, Liste `HITS` in `build.py` |
| `raus`, `skurve` | Graph Editor | Tempo: schnell rein, weich ausrollen |

**Neues Lied:** `python3 ton.py lied.mp3 30` findet die Schläge und schlägt Schnitte vor. Die Regeln dazu stehen in `TON.md`. Die Schnittzeiten in `build.py` passen sich nicht von selbst an.

**Text ändern:** in `build.py` bei `T1`, `T2` und `T3`.
