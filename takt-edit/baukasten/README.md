# Baukasten für Takt-Edits

Alles, womit der Edit `takt-edit/mad/test21` gebaut ist, zum Weiterverwenden mit anderen Clips und anderem Song.

## Format

1620x1080 (3:2), 30 Bilder/s, rund 15 s. H.264 mit 13,5 Mbit/s (`-tune grain`, höchstens 19), bt709, AAC 256 kbit/s, `+faststart`. Ton bei -12,7 LUFS, Spitze unter -1 dBFS.

## Takt

- Zuerst die harten Schläge im Song messen. Bei 140 BPM liegen sie alle 0,857 s, ein Schlag dauert 0,4286 s.
- Bildnummer: `fr(j) = round((T0 + 0.42857 * j) * 30)`, T0 ist der erste harte Schlag. Aus dieser einen Funktion kommen alle Schnitte, Effekte und Töne.
- Auf jedem Schlag in den ersten 2 s passiert etwas. Das erste Bild zeigt sofort die Hauptperson, hell und in Bewegung.

## Übergänge

| Name | Was passiert | Wo |
|---|---|---|
| Grunge | 7 Bilder um den Schnitt schwarz-weiß, steile Kurve, Korn | `grunge.py` |
| Person in Farbe | die ersten Bilder der neuen Szene sind grau, nur die Person ist farbig (braucht eine Maske, `matte` in `mad/test22/edit.py`) | `flow.py`: `person` |
| Ruck | das Bild wackelt immer stärker und rastet auf dem Schlag ein | `flow.py`: `ruck` |
| Stottern | der Clip läuft schon, hängt auf einer Silbe kurz fest (zurück, vor, zurück, je 2 Bilder) und läuft weiter. `vor` 4 bis 9 Bilder nach `hier`, bei hellen Bildern weniger | `flow.py`: `stottern` |
| Negativ | 4 Bilder schwarz-weißes Negativ, zur Seite verwischt, höchstens einmal je Edit | `flow.py`: `invert` |
| Selbst schreibende Schrift | jeder Buchstabe wird entlang seiner Linie gezeichnet, raue rote Kanten springen 12-mal in der Sekunde, Start auf dem gesungenen Wort | `schrift.py`: `maske`, `zeichne` |
| Kamera | neues Bild blitzt 2 Bilder hart auf (4 bis 3 vor dem Schnitt), 2 Bilder altes Bild, dann Schnitt auf dem Schlag, dazu Klick | `mad/test21/edit.py`: `foto`, `SERIE` |
| Whip | alte und neue Szene hängen wie ein Filmstreifen aneinander, Bewegungsunschärfe, nur gerade | `mad/sauber.py`: `streifen` |
| Flick | wie Whip, nur kürzer | `mad/sauber.py` |
| Wischer | ein Gegenstand im Bild (Auto, Stange) fährt durch, dahinter liegt schon die neue Szene | `mad/test21/edit.py`: `auto`, `taxi`, `stange` |
| Kopf-Match | der Kopf sitzt über mehrere harte Schnitte an derselben Stelle und ist gleich groß | `KOPF` |
| Neustart | auf einem wiederholten Wort im Song fängt derselbe Clip jedes Mal neu an | `MAD` in `plan.py` |
| Licht aus | Person freistellen, nur der Hintergrund wird dunkler | `mann.py`, `lichtaus` |

Verteilung im Edit: Grunge, Whip (seitlich), Grunge, Kamera, Auto-Wischer, Neustart mit Grunge, Kamera, Whip (nach unten), Grunge, dreimal Kopf-Match, Flick, Taxi, Kamera, Grunge, Stange, Neustart, Türen zu.

## Effekte

- **Slow Shutter:** Unschärfe entlang der gemessenen Bewegung, nie durch Mischen von Einzelbildern.
- **Time Remap:** am Schnitt etwas schneller, in der Mitte ruhiger, insgesamt Echtzeit.
- **One Framers:** 1 bis 2 Bilder heller oder die nächste Szene.
- **Shakes:** Stärke .004 bis .007 der Bildbreite, nach 5 Bildern weg.
- **Optical Flares:** nur stilles, weiches Leuchten aus den hellen Stellen im Bild.
- **Look:** ein warmer, dunkler Filmlook für alle Clips (`farbe`), Korn .026, Vignette .24.

## Töne (`klang/`)

Mit earshot erzeugt, einzeln laut, also beim Mischen leiser ziehen.

| Datei | Wofür |
|---|---|
| `w_pass`, `w_cape`, `w_lang` | Whip, Flick, langer Übergang ins Dunkle |
| `i_deep`, `i_short` | Schlag auf dem Schnitt, tief und kurz |
| `korn` | Rauschen beim Grunge |
| `s_dslr` | Kamera-Klick, einmal auf dem Aufblitzen, einmal auf dem Schnitt |
| `s_cam` | anderer Kamera-Klick, 0,5 s, lautester Punkt bei 0,17 s |
| `licht`, `t2` | Licht aus, Tür knallt zu |
| `knopf`, `motor_k`, `taxi_k` | Startknopf, Motor, vorbeifahrendes Auto |
| `r_dark` | leiser Anlauf vor dem Schluss |

- Der lauteste Punkt der Datei gehört auf das Bild des Schnitts, der Whoosh fängt also schon vorher an.
- Dazu auf jedem harten Schlag ein selbst berechneter Bumm im Grundton des Songs (`bumm` in `mad/test21/ton.py`).
- Der Song geht kurz vor und nach dem Schnitt bis 3,5 dB zurück, auf dem Schlag selbst ist er voll da. Effekte im Mittel rund 10 dB unter dem Song.

## Regeln

- Nie zweimal derselbe Übergang hintereinander, Richtungen wechseln.
- Keine Zooms, keine runden Übergänge, kein Glitch, nichts Durchsichtiges, keine wandernden Lichter, kein Rauch.
- Kein beschleunigtes Material, jede Szene muss sich sichtbar bewegen.
- In Übergängen nur die beiden Nachbarszenen zeigen, nie eine fremde.
- Nur Videoclips, keine Fotos. Die Person ist in jeder Szene gut zu sehen.
- Schwarz-Weiß nur kurz im Grunge.

## Prüfen

Bildbogen mit jedem dritten Bild ansehen, höchstens 3 Blitze pro Sekunde, Lautheit und Spitze messen, Song gegen das Original auf 0 ms Versatz prüfen.
