# Was der Ton mit dem Bild macht

Gemessen am ersten Video und an den zwei Referenzen. „Zufall“ heißt: so viele Treffer gäbe es auch bei beliebig gesetzten Schnitten. Erst der Abstand dazu zählt.

## Messwerte

| | Video 1 | Referenz 2 | Referenz 3 |
|---|---|---|---|
| Lautheit im Mittel | -21,3 LUFS | -19,0 LUFS | -17,6 LUFS |
| Anteil Tiefen (unter 150 Hz) an der Energie | 59 % | 70 % | 72 % |
| Bildwechsel pro Sekunde (alle / große) | 2,7 / 1,7 | 3,1 / 2,3 | 3,7 / 2,7 |
| große Wechsel auf hellem Schlag (Zufall) | 56 % (37 %) | 63 % (37 %) | 71 % (27 %) |
| große Wechsel auf Bass-Schlag (Zufall) | 64 % (53 %) | 57 % (48 %) | 69 % (44 %) |
| große Wechsel auf starrem Halbschlag-Raster (Zufall) | 53 % (53 %) | 63 % (48 %) | 62 % (47 %) |

Treffer = höchstens 0,06 s Abstand. Referenz 2 und 3 enden mit ausklingendem Ton, die Lautheit enthält dieses Ende.

## Regeln daraus

1. **Nach dem Gehör schneiden, nicht nach starrem Takt.** Bei Video 1 passt das Taktraster nicht besser als Zufall. Entscheidend sind einzelne Schläge und Rauschstöße.
2. **Helle Geräusche ziehen Schnitte stärker an als der Bass.** In allen drei Videos ist der Abstand zum Zufall dort am größten.
3. **Schnitt auf den Schlag oder ganz kurz davor**, im Mittel 0 bis 0,02 s, nie deutlich danach. Bei 20 Bildern pro Sekunde: das Bild, in dem der Schlag beginnt.
4. **Vor dem Schnitt etwas Luft.** In Video 1 sind die tiefsten Bässe 0,05 bis 0,5 s vor großen Wechseln knapp 2 dB leiser. Dadurch wirkt der Schlag größer. In den anderen beiden ist das nicht messbar.
5. **Nicht jeden Schlag bedienen.** Auf 6 der 20 härtesten Bass-Schläge in Video 1 bleibt das Bild ruhig. Auf gut 6 von 10 Geräuschen passiert dort kein Schnitt.
6. **Stärke anpassen.** Harter Bass: Weißblitz oder starkes Wackeln (Bild 433). Heller Schlag: One-Framer oder Wischer.
7. **Das Bild darf zeigen, was gesungen wird.** In Video 1 kommt bei „head“ ein Gesicht ganz nah und bei „book“ ein Buch.
8. **Ende sauber ausblenden** (0,15 s). Bei aus TikTok gespeicherten Videos beginnt sonst der Endton.

## Was nicht sicher ist

Musik und eingebaute Geräusche liegen im selben Ton und sind nicht getrennt. Ob ein Rauschstoß zum Lied gehört oder als Effekt dazukam, lässt sich so nicht sagen. Die Textstellen hat eine Spracherkennung gefunden, sie können um ein paar Zehntel abweichen.

## Für ein neues Lied

`python3 ton.py lied.mp3 30` listet alle Schläge mit Bildnummer, Stärke und Vorschlag. Daraus die stärksten nehmen, nicht alle: 2 bis 3 pro Sekunde sind schon schnell.
