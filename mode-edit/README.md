# Cool like the ocean, Mode-Version

Mode-Edit im Format 3:2 (1620x1080, 19,2 s, 30 Bilder/s) auf denselben Song wie „Heimkehr" (146 BPM). Schnitte und Ton liegen auf demselben Raster wie in `../ozean-edit/`.

| Liedzeile | Bild |
|---|---|
| Drop | Lederschuh tritt auf |
| Cool like the ocean | brechende Wellen, Mann im Anzug, Balkon mit Bergen |
| Burned like a summer home | Streichholz, Paar im Laternenlicht, Wein und Kerzen, bei „Home" kommt der Mann in die Villa |
| Fooled by the notion | Mann vor dem Spiegel, Mantel und Schatten, die Aufzugtür geht zu und wird schwarz, darauf der Name |

Farben: ein warmer Filmlook für alle Clips (`natur` in `edit.py`), dunkle Schatten, cremig gelbe Lichter, Korn.

## Bildsprache
Das Bild steht fest, kein Zoom und kein Kreisel. Jeder Schnitt bekommt einen anderen kurzen Effekt von 0,1 bis 0,3 s (`U` in `edit.py`):
- `voraus`: die nächste Szene blitzt ein Bild lang auf, dann zurück, Schwarz, Schnitt
- `fremd`: Wischer, in dem vier andere Clips durchlaufen
- `neg`: weißes Bild, Wischer, Negativ
- `leck`: Lichtleck, rosa überbelichtet
- `schwarz2`, `licht`: Schwarzflackern, das neue Bild kommt mit den Lichtern zuerst
- `spur`: Lichtspuren, `schmier`: gezogene Randpixel, `grell`: knallige Farben und Feuer-Duoton

Nie zwei Szenen durchsichtig übereinander (keine Blenden, keine Doppelbelichtung). Dazu sechs kleine Akzente auf dem Beat mitten in längeren Szenen (`AK`). Alle Clips laufen in echtem Tempo, nicht beschleunigt. `einheit` bringt alle Clips in dieselbe Farbwelt.

## Flow-Stil (aus einem Tutorial gelernt)
- **Slow Shutter** (`schweif`): Bewegungsunschärfe wie bei 1/8 s Belichtung, berechnet entlang der gemessenen Bewegung.
- **Flick** (`flick` in `U`): weicher, schräger Kameraschwenk (`wisch`), die nächste Szene läuft in dieselbe Richtung aus. Dazu Schärfewechsel, Lichtleck, Vorausblitzen und Aufblenden aus Schwarz.
- **Time Remap** (`remap`): am Schnitt kurz schneller, in der Mitte langsamer, insgesamt nicht schneller als echt.
- **One Framers** (`OFR`): 1 bis 2 Bilder mitten in der Szene, schwarz-weiß oder warm überbelichtet. Kein Glitch.
- **Shakes** (`SHAKE`): klein, je nach Härte des Schlags, klingen in 0,2 s ab. Der Text wackelt nicht mit.
- **Optical Flares** (`FLARE`): nur noch ein weiches, ruhiges Leuchten, siehe unten.
- Ton: Whoosh auf jeden Flick, Schlag auf den Schnitt.

## Aus dem Referenzvideo gemessen
- **Licht** (`flare`): ruhiges Leuchten um helle Lichter, kein Stern und keine wandernden Strahlen. `strahl.py` nimmt die Linsenstreifen an den Laternen aus dem Clip GASSE und muss vor `edit.py` einmal laufen.
- **Richtung** (`GLEIT`): 2 bis 4 Szenen laufen hintereinander gleich, erst dann wechselt die Richtung.
- **Nachgleiten** (`gleit`): nach dem Schwenk läuft das Bild gut 0,5 s aus und treibt dann langsam weiter.
- **Ruhe**: Effekte sitzen fast nur am Schnitt, mitten in der Szene nur wenige.
- **Einstiege**: überbelichtet und schwarz-weiß, dann kommt Farbe (`farbein`), glühender Lichtrand (`saum`), Helles zuerst (`lichtrein`).
- **Ton**: tiefes Grollen schwillt an und bricht am Schnitt ab, kurze Wischer, Klicks auf Blitzbildern.
- **Farbe** (`einheit`): mehr Mitteltöne, olivgelb, weniger Rot.

`beweg.py` misst, wie viel sich in jeder Szene bewegt, damit keine wie ein Standbild wirkt.

## Bauen
1. Clips als `k/NAME.mp4` ablegen (Namen siehe `S` und `E` in `edit.py`). Sie liegen nicht im Repo, weil es öffentlich ist, sondern in der privaten Clip-Sammlung.
2. `MAT` und `RAU` mit `../ozean-edit/clips_holen.py` nach `cl_/` holen, dazu `WEL.mp4`: die ersten 10 s von dareful.com/ocean-sea-waves (`RAU` wird nur noch als Platzhalter gelesen).
3. `realesr-general-x4v3.pth` (Real-ESRGAN, github.com/xinntao/Real-ESRGAN, Release v0.2.5.0) nach `sr/`, `isnet-general-use.onnx` (github.com/danielgatis/rembg, Release v0.0.0) als `mod/isnet.onnx`. Dann `mkdir -p ma fr` und `python3 schaerfen.py`.
4. Song als `song.wav`, Effekte nach `sfx/` und `feuer.wav` wie in `../ozean-edit/README.md`, dann `python3 sfx.py`.
5. `python3 edit.py 0 576` und `bash enc.sh`.

Freie Zusatzclips: Wellen von Dareful (CC BY 4.0), Streichholz von Jeffrey Beach / Beachfront Productions (CC BY 3.0), bearbeitet.

## Cover
`cover.py` baut aus der Mantel-Szene zwei Cover: 1920x1280 und 1080x1920 (Name und Titel bleiben auch im 3:4-Ausschnitt des Profils sichtbar).

## Neue Übergänge für die nächsten Edits
`uebergaenge.py` ist ein eigener Baustein mit vier Übergängen, Bild für Bild aus drei Lernvideos gemessen: Gleiten, überbelichteter Einstieg, aus dem Schatten und Abblenden. In `edit.py` ist er noch nicht eingebaut. Selbsttest: `python3 uebergaenge.py`.

- Im Übergang sieht man nur die alte und die neue Szene. Keine Bilder aus anderen Szenen, kein Vorblitzen (gilt auch statt `fremd` und `voraus` oben).
- Nie zweimal hintereinander dieselbe Art, die Richtung wechselt.
- Beim Gleiten verwischt nur ein Bild der alten Szene, die neue ist fast sofort scharf.
- Den echten Rand des Clips nutzen, sonst sieht man Spiegelungen.
- Soundeffekte rund 17 bis 19 dB unter dem Song.
