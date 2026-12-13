# Messungen aus den 13 Referenzvideos (video-1zu1, Dezember 2026)

Gemessen mit probe.py / analyze_frames.py / audio.py / frames.py, Kontaktbögen Bild für Bild angesehen.

| Punkt | Gemessen | Quelle | Umsetzung in v9 |
|---|---|---|---|
| Format | 1024×576 bzw. 576×1024, 24 fps (eine 30 fps) | probe.py | 1920×1080, 24 fps |
| Takt | Schnitte im Abstand von 10/20/30/40 Bildern = ganze Beats (~144 BPM) | events.json cuts | Song 145 BPM (direkt am Song gemessen), alles auf Beats |
| Hintergrund | flaches Rot #E9001C | pick r01/r04/r06 | #E9001C |
| Person hell | Rot = Helligkeit^1,8, p90 R ≈ 100–125; Grün ≈ 0,52·R, Blau ≈ 0,78·R in den Lichtern, Schatten fast schwarz | Pixel-Mediane r01 F108/F204/F426 | prep_faces.py: gleiche Kurve, p90 R 101–130 |
| Person dunkel | p90 R ≈ 20, p99 ≈ 58: Kontur sichtbar, nicht flach schwarz | r01 F324/F444 | p90 R 17–26 |
| Komplett schwarzer Umriss | nur bei eigenen Profil-Schattenbildern oder Personen ohne Foto | r01 F155, r06 F180/F250 | nicht verwendet |
| Hell/dunkel-Wechsel | hart, ohne Blende, auf jedem Beat abwechselnd, solange die Person steht | p90-Verlauf r01 F100–560; r04/r06 Kontaktbögen | jeder Beat abwechselnd |
| Kamera innerhalb Beat | ca. +1 % Zoom pro Beat | ORB-Skalierung r01 F105→114, F313→322 | +1 % pro Beat |
| Wortwechsel bei gleicher Person | Bildausschnitt bleibt gleich (frühere Messung +17 % war ein Messfehler: zu wenige Vergleichspunkte zwischen hell und dunkel) | Kontaktbogen r01 F108–F132 | gleich |
| Personen-Ausschnitt | [geschätzt aus Kontaktbogen, nicht gemessen] Kopfmitte ~0,23 B, Kopfoberkante ~0,13 H, Kopfbreite ~0,22 B, Anzug fast schwarz | Vergleichsbogen r01/r04/r06 | prep_faces.py PEOPLE |
| Wort-Einblendung | 1–2 Bilder unscharf, dann scharf | r04 F104–105 | 2 Bilder |
| Wort neben Person | Mitte bei ca. 70–72 % der Breite, Versalhöhe ca. 18 % der Höhe | textbox r01 F120, r04 F100 | Textblock 990–1690 px |

[unsicher] Schriftart: Bebas Neue wirkt gleich, ist aber nicht sicher bestimmbar.
[unsicher] Musiklautstärke der Referenzen nicht getrennt messbar (Stimme und Musik gemischt).

## Millisekunden-Scan aller 13 Referenzen (19 448 Bilder, jedes einzeln gemessen)

| Was | Gemessen | Im Video umgesetzt |
|---|---|---|
| Schnittraster | 779 Abstände genau 10 Bilder = 417 ms (177× 9, 68× 11, 67× 20) | Takt 145 BPM = 414 ms |
| Zoomsprünge der Person | 686 Sprünge, Median +4,0 % vor, −8,2 % zurück | STAIR 1.00 1.04 1.08 1.00 1.04 1.08 1.12 1.04 |
| Wort-Einstieg | genau 1 Bild (41,7 ms) unscharf + gespreizt, ab Bild 2 scharf (r04 F451, F630; r09 F312) | 1 Bild Unschärfe/Spreizung |
| Lichtstreifen über Wort | Start 5–8 Bilder nach dem Wort, Dauer 6–7 Bilder (r04 F537–542, r09 F119–125, r08 F23–28), etwa jedes 4. Wort | Start nach 6 Bildern, 6,5 Bilder lang, Wörter ab 0,8 s |
| Schiebe-Übergang | 1 Bild (r02 F88) | noch nicht eingebaut |
| Überblendung | 2 Bilder halbtransparent (r02 F46–47) | noch nicht eingebaut |
| Zwei Personen | links allein mit Trennlinie, rechts kommt auf nächstem Takt, danach beide dunkel (r01 F234–263) | 7,54 s Thiel / Karp |
| Durchgestrichene Zahl | hart, ohne Animation (r01 F224) | 31,18 s $10 → $175 |
| Wort hinter Person | r01 CNEWS F403–422, r07 „2026“ | 25,10 s PALANTIR hinter Karp |
| Augenstreifen | 1 Streifen (F165–173), dann alle 3 (F174–183) | 41,92 s: oben auf Takt 1, Rest auf Takt 2 |

## Wort-Einstieg, nachgemessen (Tintenbreite pro Bild, r04 F451 / F531 / F630)

Breite relativ zur Endbreite: 1,20 · 1,16 · 1,11 · 1,07 · 1,045 · 1,025 · 1,01 · 1,005 · 1,00 (8 Bilder, quadratisch abbremsend).
Höhe bleibt gleich → nur der Buchstabenabstand ändert sich. Unschärfe: Bild 1 stark, Bild 2 halb, ab Bild 3 scharf.
Unser Nachbau (SOFTWARE, gleich gemessen): 1,204 · 1,164 · 1,124 · 1,087 · 1,056 · 1,031 · 1,014 · 1,004 · 1,00.
Lichtstreifen (r04 F537–542): schmal (~1 Buchstabe), weich, grauweiß; Bild 7 auf dem ersten, Bild 12 auf dem letzten Buchstaben.
Korrektur: Der Eintrag „Wort-Einstieg genau 1 Bild“ weiter oben war falsch. Nur die starke Unschärfe dauert 1 Bild, das Zusammenrücken dauert 8.
