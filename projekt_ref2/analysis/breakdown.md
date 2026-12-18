# Breakdown Referenzvideo (gemessen, Frame für Frame)

**Technik:** 768 × 576 (Querformat 4:3), 30 fps konstant, 630 Frames = 21,000 s. 1 Frame = 33,3 ms.
**Eigentlicher Edit:** 0 – 17,000 s (Frame 0–509). Danach 4 s TikTok-Abspann (kommt automatisch beim Speichern, nicht nachbauen).
**Stimme:** tiefe Männerstimme (Erzähler), Englisch, nennt 5 Eiskunstläufer. Die Schnitte folgen der Stimme.
**Musik:** ca. 157 BPM (1 Beat = 11,5 Frames = 383 ms), ruhig, wenige harte Einsätze. Musik endet bei ca. 17,85 s.
**Look:** komplett Schwarz-Weiß, harter Kontrast, Hintergrund schwarz, Bilder etwas weich (hochskaliert). Keine Texte.

## Ablauf

| # | Zeit (ms) | Frames | Dauer | Bild | Bewegung | Übergang danach |
|---|---|---|---|---|---|---|
| 1 | 0 – 2400 | 0–71 | 72 F = 2400 ms | Porträt 1, dunkle Haare, frontal, Nahaufnahme | Zoom-out 141 % → 100 % | Flash F72–73 (**2 Frames**, 2400–2467 ms) |
| 2 | 2467 – 4633 | 74–138 | 65 F = 2167 ms | Porträt 2, helle wilde Locken | Zoom-out 172 % → 100 % | Flash F139 (**1 Frame**, 4633–4667 ms) |
| 3 | 4667 – 6767 | 140–202 | 63 F = 2100 ms | Porträt 3, dunkle Locken | Zoom-out 131 % → 100 % | Flash F203 (**1 Frame**, 6767–6800 ms) |
| 4 | 6800 – 9033 | 204–270 | 67 F = 2233 ms | Porträt 4, Haare zurück, Strick/Kette | Zoom-out 155 % → 100 % | Flash F271 (**1 Frame**, 9033–9067 ms) |
| 5 | 9067 – 11200 | 272–335 | 64 F = 2133 ms | Porträt 5, helle Haare, Blick von unten | Zoom-out 146 % → 100 % | Flash F336–337 (**2 Frames**, 11200–11267 ms) |
| 6 | 11267 – 15367 | 338–460 | 123 F = 4100 ms | Gruppenbild, alle Typen nebeneinander | Zoom-out 134 % → 100 %, ruhig | Abblende ins Schwarz F421–456 (36 F = 1200 ms) |
| 7 | 15367 – 17000 | 461–509 | 49 F = 1633 ms | reines Schwarz, Musik läuft | – | Ende |
| (8) | 17000 – 21000 | 510–629 | 120 F | TikTok-Abspann (automatisch) | – | – |

Alle Bilder sind **Standfotos** (Kopf bewegt sich nicht). Die ganze Bewegung kommt vom Zoom im Schnittprogramm.

## Die Stimme
**Text (wortgenau):** „Yuzuru Hanyu, Ilya Malinin, Nathan Chen, Alexei Yagudin, and Evgeni Plushenko. Five legendary champions.“

**Sprecher:** 1 Mann, **sehr tief** (Grundton im Schnitt 84 Hz, Spanne 63–116 Hz), langsam, ruhig, dramatischer Erzähler-Ton, Englisch.

| Wort | Start–Ende (ms) | Frames | Bild dazu |
|---|---|---|---|
| Yuzuru | 300–1000 | F9–30 | Porträt 1 |
| Hanyu | 1340–1860 | F40–56 | Porträt 1 |
| Ilya | 2600–3100 | F78–93 | Porträt 2 |
| Malinin | 3420–3840 | F103–115 | Porträt 2 |
| Nathan | 4820–5200 | F145–156 | Porträt 3 |
| Chen | 5440–5800 | F163–174 | Porträt 3 |
| Alexei | 6900–7660 | F207–230 | Porträt 4 |
| Yagudin | 8060–8700 | F242–261 | Porträt 4 |
| and | 9120 | F274 | Porträt 5 |
| Evgeni | 9160–9800 | F275–294 | Porträt 5 |
| Plushenko | 9980–10840 | F299–325 | Porträt 5 |
| Five | 11400–11700 | F342–351 | Gruppenbild |
| legendary | 12340–13140 | F370–394 | Gruppenbild |
| champions | 13240–14240 | F397–427 | Gruppenbild |

**Timing-Regel (gemessen):**
- Jeder neue Name beginnt **3–6 Frames (100–200 ms) nach dem Blitz**: Blitz F72 → „Ilya“ F78 · F139 → „Nathan“ F145 · F203 → „Alexei“ F207 · F271 → „and Evgeni“ F274 · F336 → „Five“ F342.
- Zwischen Vor- und Nachname 300–600 ms Pause, zwischen zwei Personen ca. 1 s Pause. In dieser Pause kommt der Blitz.
- „champions“ endet bei F427 (14240 ms). Die Abblende beginnt bei F421, also fast genau mit dem letzten Wort.
- Danach nur noch Musik, sie wird leiser und ist bei ca. 16,9 s weg.

## Der Zoom (wichtigster Effekt)
Jedes Porträt startet reingezoomt und zoomt raus. Die Geschwindigkeit ist **nicht gleichmäßig**:
- erste ~6 Frames schnell,
- Mitte langsam und fast gleichmäßig,
- **letzte 6–10 Frames vor dem Flash stark beschleunigt** (Segment 1: in den letzten 5 Frames passiert ein Viertel des ganzen Zooms).

Gemessene Bildgröße (Ende = 100 %), Segment 1, alle 6 Frames:
141 → 136 → 131 → 128 → 126 → 124 → 122 → 121 → 119 → 117 → 114 → (F66) 110 → (F68) 106 → (F71) 100 %.
Die anderen Segmente haben dieselbe Kurvenform (Werte in breakdown.json).
Gruppenbild (Seg. 6): gleiche Richtung, aber ruhig auslaufend, ohne Beschleunigung am Ende.

## Der Flash
- Vollbild **rosa-weiß**, nicht reinweiß: Ränder #F8EDF4, Mitte etwas dunkler #E6D9E3 (weiches, abgerundetes Rechteck in der Mitte, wie eine umgekehrte Vignette).
- **Hart an, hart aus**: kein Ein- oder Ausblenden. Letzter Bild-Frame → Flash → sofort nächstes Bild.
- Längen: 2, 1, 1, 1, 2 Frames (66 / 33 / 33 / 33 / 66 ms).
- Abstand der Flashes: 67, 64, 68, 65 Frames (ca. 2,2 s). Sie sitzen **nicht auf dem Beat, sondern in der Pause vor dem nächsten Namen** (siehe Stimme).

## Das Flackern
Kein Helligkeits-Blinken des ganzen Bildes. Gemessen: **nur das Schwarz wird kurz angehoben** (Schatten werden grau), die hellen Stellen bleiben gleich.
- Grundschwarz: Wert 1–3 (von 255). Beim Flackern springt es auf 6–16.
- Jeder Flacker-Puls dauert **1–4 Frames** (33–133 ms), dann springt es hart zurück. Unregelmäßig, kein festes Muster.
- Gemessene Pulse (Startframe / Länge / Stärke):
  - Seg. 1: F8 (1 F, 11), F20 (1, 8), F36 (2, 11), F41 (1, 7), F48 (4, 12), F67 (1, 9)
  - Seg. 2: F81 (3, 11), F90 (2, 9), F106 (2, 10)
  - Seg. 3: F142 (1, 8), F152 (1, 13), F161 (2, 16), F165 (1, 9), F170 (1, 9), F197 (1, 6)
  - Seg. 4: F230 (1, 6), F232 (1, 12), F234 (1, 7), F247 (1, 9)
  - Seg. 5: F276 (1, 10), F285 (2, 16), F313 (3, 10)
  - Seg. 6: fast kein Flackern (F400, F403, F422, schwach 5–7)
- Daneben kleinere Schwankungen (Wert 4–5), z. B. Seg. 1 F30–34, F60–62.

## Abblende am Ende
- F421 bis F456: Bild wird fast gleichmäßig dunkler (Lichter 241 → 22, ca. 1200 ms).
- F456–460: fast schwarz, gehalten.
- F461: harter Schnitt auf reines Schwarz, bleibt so bis F509 (1633 ms).

## Was du mir lieferst
| Segment | Was | Hinweis |
|---|---|---|
| 1–5 | 5 Porträt-**Fotos** | Schwarz-Weiß oder farbig (mach ich S/W), Gesicht frontal, Nahaufnahme, dunkler Hintergrund, möglichst hohe Auflösung (wegen Reinzoomen bis 170 %) |
| 6 | 1 Gruppen-**Foto** | mehrere Personen nebeneinander, Querformat |
| Stimme | eigene Aufnahme oder KI-Stimme | Text und Timing siehe oben. Mit ElevenLabs kann ich eine tiefe Erzählerstimme erzeugen (kostet ElevenLabs-Credits) |
| Musik | – | legst du selbst in TikTok drüber |

Querformat 4:3 wie das Original, oder lieber Hochformat 9:16 für TikTok?

## Unsicher
- Absolute Zoomwerte: gemessen ist nur das Verhältnis Start/Ende. Dass das Ende genau 100 % ist, ist [unsicher].
- Ob das Flackern ein Effekt aus der App war oder schon in den Bildern steckte: [unsicher]. Unregelmäßigkeit spricht für einen Zufalls-Flicker-Effekt.
- Gruppenbild-Zoom ab F451 im Dunkeln nicht mehr messbar.
- Welcher Song im Hintergrund läuft: unbekannt.
- Wortzeiten kommen aus der Spracherkennung, Genauigkeit ca. ±2 Frames.
